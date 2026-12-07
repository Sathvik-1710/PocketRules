#!/usr/bin/env python3
"""Pocket Rules — T23 Private YouTube Uploader (`tools/youtube_upload.py`).

Uses ONLY YouTube Data API v3 resumable `videos.insert` via `requests` + OAuth2
(`https://www.googleapis.com/auth/youtube.upload`), zero third-party SDK installs.

- Always sets `status.privacyStatus = "private"` (never uploads public automatically).
- Sets `status.selfDeclaredMadeForKids = False` and `status.containsSyntheticMedia = True`.
- Enforces Title Lock (rejects/strips `#hashtags`, warns if > 50 chars) & optional `.srt` captions upload.
- Uses `.secrets/` exclusively for OAuth credentials & upload resume state.
- Checks `data/published.json` to block duplicate uploads unless `--force`.
- Calls `tools/mark_published.py` (T21) automatically after a successful real upload.
"""

from __future__ import annotations

import argparse
import hashlib
import http.server
import json
import os
import re
import shutil
import subprocess
import sys
import threading
import time
import urllib.parse
import webbrowser
from datetime import datetime, timedelta, timezone
from pathlib import Path

import requests

ROOT = Path(__file__).resolve().parent.parent
PY = ROOT / "pipeline" / ".venv" / "Scripts" / "python.exe"
SECRETS_DIR = ROOT / ".secrets"
LEGACY_UPLOAD_DIR = ROOT / "pipeline" / "upload"
CLIENT_SECRET = SECRETS_DIR / "client_secret.json"
UPLOAD_TOKEN = SECRETS_DIR / "yt_upload_token.json"
LEGACY_CLIENT_SECRET = LEGACY_UPLOAD_DIR / "client_secret.json"
LEGACY_TOKEN = LEGACY_UPLOAD_DIR / "token.json"

DEFAULT_RENDERS = ROOT / "renders"
DEFAULT_REVIEW = ROOT / "review"
DEFAULT_PUBLISHED = ROOT / "data" / "published.json"
DEFAULT_ANALYTICS_LATEST = ROOT / "data" / "analytics_latest.json"
MARK_PUBLISHED = ROOT / "tools" / "mark_published.py"

SCOPE_UPLOAD = "https://www.googleapis.com/auth/youtube.upload"
OAUTH_AUTH = "https://accounts.google.com/o/oauth2/v2/auth"
OAUTH_TOKEN = "https://oauth2.googleapis.com/token"
YT_UPLOAD_INIT = "https://www.googleapis.com/upload/youtube/v3/videos"
YT_CAPTIONS_UPLOAD = "https://www.googleapis.com/upload/youtube/v3/captions"

IST = timezone(timedelta(hours=5, minutes=30))
CHUNK_BYTES = 5 * 1024 * 1024  # 5 MiB (multiple of 256 KiB required by YouTube resumable upload)


def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(65536), b""):
            h.update(chunk)
    return h.hexdigest()


def ensure_secrets_migrated() -> None:
    """Ensure git-ignored .secrets/ reuses Rosh's existing OAuth credentials if present."""
    SECRETS_DIR.mkdir(parents=True, exist_ok=True)
    if not CLIENT_SECRET.exists() and LEGACY_CLIENT_SECRET.exists():
        shutil.copy2(LEGACY_CLIENT_SECRET, CLIENT_SECRET)
    if not UPLOAD_TOKEN.exists() and LEGACY_TOKEN.exists():
        try:
            legacy = json.loads(LEGACY_TOKEN.read_text(encoding="utf-8"))
            if isinstance(legacy, dict) and legacy.get("refresh_token") and SCOPE_UPLOAD in (legacy.get("scopes") or []):
                UPLOAD_TOKEN.write_text(json.dumps(legacy, indent=2), encoding="utf-8")
        except Exception:
            pass


def load_client_cfg() -> dict:
    ensure_secrets_migrated()
    if not CLIENT_SECRET.exists():
        raise RuntimeError(
            f"Missing OAuth client secret at {CLIENT_SECRET}. "
            "Place desktop OAuth JSON in .secrets/client_secret.json."
        )
    raw = json.loads(CLIENT_SECRET.read_text(encoding="utf-8"))
    cfg = raw.get("installed") or raw.get("web")
    if not cfg:
        raise RuntimeError(f"Invalid OAuth client JSON in {CLIENT_SECRET}")
    return cfg


def oauth_authorize(cfg: dict) -> dict:
    holder = {"code": None, "error": None}
    done = threading.Event()

    class Handler(http.server.BaseHTTPRequestHandler):
        def do_GET(self):
            q = urllib.parse.parse_qs(urllib.parse.urlparse(self.path).query)
            holder["code"] = (q.get("code") or [None])[0]
            holder["error"] = (q.get("error") or [None])[0]
            self.send_response(200)
            self.send_header("Content-Type", "text/html; charset=utf-8")
            self.end_headers()
            self.wfile.write(b"<h2>Pocket Rules YouTube Upload OAuth complete. You can close this tab.</h2>")
            done.set()

        def log_message(self, *_):
            pass

    srv = http.server.HTTPServer(("127.0.0.1", 0), Handler)
    port = srv.server_address[1]
    redirect_uri = f"http://127.0.0.1:{port}"
    threading.Thread(target=srv.handle_request, daemon=True).start()

    url = f"{OAUTH_AUTH}?" + urllib.parse.urlencode({
        "client_id": cfg["client_id"],
        "redirect_uri": redirect_uri,
        "response_type": "code",
        "scope": SCOPE_UPLOAD,
        "access_type": "offline",
        "prompt": "consent",
    })
    print("Opening browser for YouTube upload OAuth consent...")
    webbrowser.open(url)
    print(f"Consent URL:\n{url}")
    done.wait(timeout=180)
    srv.server_close()

    if holder["error"] or not holder["code"]:
        raise RuntimeError(f"OAuth authorization failed: {holder['error'] or 'timeout'}")

    r = requests.post(OAUTH_TOKEN, data={
        "code": holder["code"],
        "client_id": cfg["client_id"],
        "client_secret": cfg["client_secret"],
        "redirect_uri": redirect_uri,
        "grant_type": "authorization_code",
    }, timeout=20)
    r.raise_for_status()
    tok = r.json()
    tok["expires_at"] = time.time() + tok.get("expires_in", 3600) - 60
    tok["scopes"] = [SCOPE_UPLOAD]
    UPLOAD_TOKEN.write_text(json.dumps(tok, indent=2), encoding="utf-8")
    return tok


def refresh_access_token(cfg: dict, tok: dict) -> dict:
    cid = tok.get("client_id") or cfg["client_id"]
    csec = tok.get("client_secret") or cfg["client_secret"]
    r = requests.post(OAUTH_TOKEN, data={
        "client_id": cid,
        "client_secret": csec,
        "refresh_token": tok["refresh_token"],
        "grant_type": "refresh_token",
    }, timeout=20)
    if r.status_code != 200:
        raise RuntimeError(f"OAuth token refresh failed ({r.status_code}): {r.text[:250]}")
    upd = r.json()
    tok["token"] = upd["access_token"]
    tok["access_token"] = upd["access_token"]
    tok["expires_at"] = time.time() + upd.get("expires_in", 3600) - 60
    UPLOAD_TOKEN.write_text(json.dumps(tok, indent=2), encoding="utf-8")
    return tok


def get_valid_token(interactive_auth: bool = True) -> str:
    cfg = load_client_cfg()
    tok = None
    if UPLOAD_TOKEN.exists():
        try:
            tok = json.loads(UPLOAD_TOKEN.read_text(encoding="utf-8"))
        except Exception:
            tok = None
    if not tok:
        if not interactive_auth:
            raise RuntimeError("No cached upload OAuth token found in .secrets/yt_upload_token.json")
        return oauth_authorize(cfg)["access_token"]

    access = tok.get("access_token") or tok.get("token")
    exp = float(tok.get("expires_at") or 0)
    if not access or (exp and time.time() >= exp):
        if tok.get("refresh_token"):
            tok = refresh_access_token(cfg, tok)
            access = tok.get("access_token") or tok.get("token")
        elif interactive_auth:
            access = oauth_authorize(cfg)["access_token"]
        else:
            raise RuntimeError("Upload OAuth token expired and has no refresh_token")
    return access


def recommend_publish_at_from_analytics(
    analytics_path: Path = DEFAULT_ANALYTICS_LATEST,
    published_path: Path = DEFAULT_PUBLISHED,
    tier1: bool = False,
) -> tuple[str, str]:
    """Pick optimal future IST publishAt slot (supports --tier1 03:30 IST / 22:00 UTC US/AU evening prime)."""
    if tier1:
        now_utc = datetime.now(timezone.utc).replace(second=0, microsecond=0)
        cand_utc = now_utc.replace(hour=22, minute=0)
        if cand_utc <= now_utc + timedelta(minutes=30):
            cand_utc += timedelta(days=1)
        return cand_utc.isoformat().replace("+00:00", "Z"), "Tier-1 US/AU prime slot (22:00 UTC / 03:30 IST)"

    best_hours: list[int] = []
    if analytics_path.exists() and published_path.exists():
        try:
            ana = json.loads(analytics_path.read_text(encoding="utf-8"))
            pub = json.loads(published_path.read_text(encoding="utf-8"))
            rows = ana.get("episodes") if isinstance(ana.get("episodes"), list) else []
            scored = []
            for row in rows:
                if row.get("is_mock") or row.get("too_new"):
                    continue
                ep = row.get("episode_id")
                yt_v = ((row.get("youtube") or {}).get("views")) or 0
                posted_ist = (pub.get(ep) or {}).get("posted_at_ist")
                if ep and yt_v > 0 and posted_ist:
                    hr = datetime.fromisoformat(posted_ist).astimezone(IST).hour
                    scored.append((yt_v, hr))
            scored.sort(reverse=True)
            best_hours = [hr for _, hr in scored[:3]]
        except Exception:
            pass

    if best_hours:
        target_hr = round(sum(best_hours) / len(best_hours))
        src_note = f"analytics top-performer median hour ({target_hr:02d}:30 IST)"
    else:
        target_hr = 19  # 19:30 IST default Shorts evening prime window when live analytics < 1 comparable
        src_note = "default IST evening slot (19:30 IST; insufficient comparable live analytics yet)"

    now_ist = datetime.now(IST).replace(second=0, microsecond=0)
    cand = now_ist.replace(hour=target_hr, minute=30)
    if cand <= now_ist + timedelta(minutes=30):
        cand += timedelta(days=1)
    return cand.astimezone(timezone.utc).isoformat().replace("+00:00", "Z"), src_note


def sanitize_yt_title(raw_title: str | None) -> tuple[str, list[str]]:
    """Strip #hashtags from YouTube titles cleanly and warn if > 50 chars or hashtags removed."""
    raw = str(raw_title or "").strip()
    warns: list[str] = []
    if re.search(r"#\S+", raw):
        warns.append(f"Title hashtags stripped (hashtags belong in description/tags only): {raw!r}")
    cleaned = re.sub(r"\s*#\S+", "", raw)
    cleaned = re.sub(r"\s{2,}", " ", cleaned).strip(" -|:,")
    if len(cleaned) > 50:
        warns.append(f"Title length {len(cleaned)} > 50 chars (trim for mobile Shorts readability): {cleaned!r}")
    return cleaned[:100], warns


def extract_tags_from_packet(pkt: dict) -> list[str]:
    yt = pkt.get("youtube") or {}
    explicit = yt.get("tags") if isinstance(yt.get("tags"), list) else []
    desc = yt.get("description") or ""
    hash_tags = [t.lstrip("#") for t in desc.split() if t.startswith("#") and len(t) > 1]
    out, seen, total_chars = [], set(), 0
    for raw in list(explicit) + hash_tags + ["shorts", "psychology", "moneyrules"]:
        clean = str(raw).strip().lstrip("#")
        low = clean.lower()
        if not clean or low in seen:
            continue
        if len(out) >= 15 or (total_chars + len(clean) + 2) > 460:
            break
        seen.add(low)
        out.append(clean)
        total_chars += len(clean) + 2
    return out


def build_insert_body(
    pkt: dict,
    publish_at_utc: str | None = None,
    title_override: str | None = None,
    audio_language: str = "en-US",
) -> dict:
    yt = pkt.get("youtube") or {}
    raw_title = title_override or yt.get("title") or pkt.get("episode") or "Pocket Rules Short"
    title, title_warns = sanitize_yt_title(raw_title)
    for tw in title_warns:
        print(f"TITLE LOCK WARN: {tw}", file=sys.stderr)
    if not title:
        title = str(pkt.get("episode") or "Pocket Rules Short")[:50]
    desc = yt.get("description") or "Animated dramatization for education, not financial advice."
    snippet = {
        "title": title,
        "description": desc,
        "tags": extract_tags_from_packet(pkt),
        "categoryId": "27",  # Education
    }
    if audio_language:
        snippet["defaultAudioLanguage"] = audio_language
        snippet["defaultLanguage"] = audio_language.split("-")[0]
    body = {
        "snippet": snippet,
        "status": {
            "privacyStatus": "private",  # HARD RULE: never public automatically
            "selfDeclaredMadeForKids": False,
            "containsSyntheticMedia": True,
        },
    }
    if publish_at_utc:
        body["status"]["publishAt"] = publish_at_utc
    return body


def upload_caption_srt(video_id: str, srt_path: Path, token: str, language: str = "en-US") -> bool:
    """Upload timed .srt transcript via YouTube Captions API v3."""
    if not srt_path.exists():
        return False
    meta = json.dumps({
        "snippet": {
            "videoId": video_id,
            "language": language,
            "name": "English Captions",
            "isDraft": False,
        }
    }).encode("utf-8")
    srt_bytes = srt_path.read_bytes()
    boundary = "pocketrules_srt_boundary"
    payload = (
        f"--{boundary}\r\nContent-Type: application/json; charset=UTF-8\r\n\r\n".encode("utf-8")
        + meta
        + f"\r\n--{boundary}\r\nContent-Type: application/octet-stream\r\n\r\n".encode("utf-8")
        + srt_bytes
        + f"\r\n--{boundary}--\r\n".encode("utf-8")
    )
    r = requests.post(
        YT_CAPTIONS_UPLOAD,
        params={"uploadType": "multipart", "part": "snippet"},
        headers={"Authorization": f"Bearer {token}", "Content-Type": f"multipart/related; boundary={boundary}"},
        data=payload,
        timeout=60,
    )
    if r.status_code >= 400:
        print(f"CAPTION UPLOAD WARN ({r.status_code}): {r.text[:220]}", file=sys.stderr)
        return False
    return True


def resumable_upload(mp4_path: Path, body: dict, token: str, resume_path: Path) -> tuple[dict, str]:
    file_size = mp4_path.stat().st_size
    file_hash = sha256_file(mp4_path)
    session_uri = None
    offset = 0

    if resume_path.exists():
        try:
            rstate = json.loads(resume_path.read_text(encoding="utf-8"))
            if rstate.get("file_sha256") == file_hash and rstate.get("session_uri"):
                session_uri = rstate["session_uri"]
                offset = int(rstate.get("bytes_sent", 0))
                print(f"Resuming interrupted upload at offset {offset}/{file_size} bytes...")
        except Exception:
            session_uri = None
            offset = 0

    if not session_uri:
        init_headers = {
            "Authorization": f"Bearer {token}",
            "Content-Type": "application/json; charset=UTF-8",
            "X-Upload-Content-Length": str(file_size),
            "X-Upload-Content-Type": "video/mp4",
        }
        r_init = requests.post(
            YT_UPLOAD_INIT,
            params={"uploadType": "resumable", "part": "snippet,status"},
            headers=init_headers,
            json=body,
            timeout=30,
        )
        if r_init.status_code == 401:
            raise PermissionError(f"401 Unauthorized (token expired/revoked): {r_init.text[:250]}")
        if r_init.status_code == 403 and any(k in r_init.text for k in ("quotaExceeded", "uploadLimitExceeded")):
            raise RuntimeError(f"403 Quota/Upload Limit Exceeded: {r_init.text[:300]}")
        if r_init.status_code >= 400:
            raise RuntimeError(f"Init failed ({r_init.status_code}): {r_init.text[:300]}")
        session_uri = r_init.headers.get("Location")
        if not session_uri:
            raise RuntimeError("YouTube resumable init returned 200 without Location header")
        resume_path.write_text(json.dumps({
            "session_uri": session_uri,
            "file_sha256": file_hash,
            "bytes_sent": 0,
        }, indent=2), encoding="utf-8")

    # Probe exact server offset if resuming
    if offset > 0:
        r_stat = requests.put(
            session_uri,
            headers={"Authorization": f"Bearer {token}", "Content-Range": f"bytes */{file_size}", "Content-Length": "0"},
            timeout=20,
        )
        if r_stat.status_code in (200, 201):
            resume_path.unlink(missing_ok=True)
            return r_stat.json(), file_hash
        if r_stat.status_code == 308 and r_stat.headers.get("Range"):
            offset = int(r_stat.headers["Range"].split("-")[-1]) + 1

    with mp4_path.open("rb") as f:
        f.seek(offset)
        while offset < file_size:
            chunk = f.read(CHUNK_BYTES)
            if not chunk:
                break
            end_byte = offset + len(chunk) - 1
            r_put = requests.put(
                session_uri,
                headers={
                    "Authorization": f"Bearer {token}",
                    "Content-Length": str(len(chunk)),
                    "Content-Type": "video/mp4",
                    "Content-Range": f"bytes {offset}-{end_byte}/{file_size}",
                },
                data=chunk,
                timeout=120,
            )
            if r_put.status_code in (200, 201):
                resume_path.unlink(missing_ok=True)
                return r_put.json(), file_hash
            if r_put.status_code == 308:
                offset = end_byte + 1
                resume_path.write_text(json.dumps({
                    "session_uri": session_uri,
                    "file_sha256": file_hash,
                    "bytes_sent": offset,
                }, indent=2), encoding="utf-8")
                continue
            if r_put.status_code == 401:
                raise PermissionError(f"401 during chunk upload: {r_put.text[:250]}")
            if r_put.status_code == 403 and any(k in r_put.text for k in ("quotaExceeded", "uploadLimitExceeded")):
                raise RuntimeError(f"403 Quota Exceeded: {r_put.text[:300]}")
            raise RuntimeError(f"Chunk upload failed ({r_put.status_code}): {r_put.text[:300]}")

    raise RuntimeError("Upload loop ended without 200/201 response")


def verify_two_step_gate(ep: str, mp4_path: Path, pkt: dict, body: dict) -> tuple[bool, list[str], dict]:
    """Step 1 automated gate before upload: verify sheet, validation record (if present), advice guard, and SEO fields."""
    errs: list[str] = []
    sheet_path = DEFAULT_REVIEW / f"{ep}_sheet.jpg"
    sheet_bytes = sheet_path.stat().st_size if sheet_path.exists() else 0
    if not sheet_path.exists() or sheet_bytes < 30_000:
        errs.append(f"Step 1 missing/incomplete contact sheet: {sheet_path}")

    val_path = mp4_path.with_suffix(".validation.json")
    if val_path.exists():
        try:
            v = json.loads(val_path.read_text(encoding="utf-8"))
            if not v.get("ok", False) or not v.get("step1_automated_pass", True):
                errs.append(f"Step 1 validation failed in {val_path}")
        except Exception as exc:
            errs.append(f"Step 1 unreadable validation file {val_path}: {exc}")

    advice_hits = pkt.get("advice_guard_matches") or []
    if advice_hits:
        errs.append(f"Step 1 advice guard non-empty: {advice_hits}")

    snip = body.get("snippet") or {}
    tags = snip.get("tags") or []
    if not str(snip.get("title") or "").strip():
        errs.append("Step 1 missing youtube title")
    if not str(snip.get("description") or "").strip():
        errs.append("Step 1 missing youtube description")
    if not tags:
        errs.append("Step 1 missing youtube tags")

    return len(errs) == 0, errs, {
        "sheet": str(sheet_path),
        "sheet_bytes": sheet_bytes,
        "tags": len(tags),
        "advice_hits": len(advice_hits),
    }


def main() -> int:
    ap = argparse.ArgumentParser(description="Pocket Rules T23 Private YouTube Uploader")
    ap.add_argument("--episode", required=True, help="Episode stem (expects renders/<ep>.mp4 and <ep>.publish.json)")
    ap.add_argument("--mp4", type=Path, default=None, help="Optional override MP4 path")
    ap.add_argument("--packet", type=Path, default=None, help="Optional override T20 publish.json path")
    ap.add_argument("--published", type=Path, default=DEFAULT_PUBLISHED, help="Path to published.json")
    ap.add_argument("--publish-at", dest="publish_at", default=None, help="Optional UTC ISO schedule time e.g. 2026-11-29T14:00:00Z")
    ap.add_argument("--schedule-from-analytics", action="store_true", help="Compute publishAt slot from analytics_latest.json")
    ap.add_argument("--tier1", action="store_true", help="Target Tier-1 US/UK/CA/AU prime window (22:00 UTC / 03:30 IST)")
    ap.add_argument("--audio-language", default="en-US", help="Default audio language tag (default: en-US)")
    ap.add_argument("--title-override", default=None, help="Optional title override (hashtags stripped; warns > 50 chars)")
    ap.add_argument("--srt", type=Path, default=None, help="Optional captions .srt file path to attach after upload")
    ap.add_argument("--dry-run", action="store_true", help="Print exact upload request without sending")
    ap.add_argument("--verified-elements", action="store_true", help="Step 2 sign-off: confirm element-by-element inspection of review/<ep>_sheet.jpg and --dry-run SEO payload")
    ap.add_argument("--force", action="store_true", help="Upload even if youtube_id already exists in published.json")
    ap.add_argument("--no-mark-published", action="store_true", help="Skip calling T21 mark_published.py (e.g. disposable smoke test)")
    args = ap.parse_args()

    ep = args.episode.strip()
    mp4_path = args.mp4 or (DEFAULT_RENDERS / f"{ep}.mp4")
    pkt_path = args.packet or (DEFAULT_RENDERS / f"{ep}.publish.json")

    if not mp4_path.exists():
        print(f"ERROR: MP4 not found: {mp4_path}", file=sys.stderr)
        return 2
    if not pkt_path.exists():
        print(f"ERROR: T20 publish packet not found: {pkt_path} (run tools/make_publish_packet.py first)", file=sys.stderr)
        return 2

    if args.published.exists() and not args.force:
        pub = json.loads(args.published.read_text(encoding="utf-8"))
        existing_yt = (pub.get(ep) or {}).get("youtube_id")
        if existing_yt:
            print(f"DUPLICATE BLOCKED: '{ep}' already has youtube_id={existing_yt!r} in {args.published}. Pass --force to override.", file=sys.stderr)
            return 2

    pkt = json.loads(pkt_path.read_text(encoding="utf-8"))
    default_v6_srt = ROOT / "v6_studio" / "code" / "public" / ep / "captions.srt"
    srt_path = args.srt if args.srt is not None else (default_v6_srt if default_v6_srt.exists() else None)
    pub_at = args.publish_at
    sched_note = "none (immediate private draft)"
    if (args.schedule_from_analytics or args.tier1) and not pub_at:
        pub_at, sched_note = recommend_publish_at_from_analytics(DEFAULT_ANALYTICS_LATEST, args.published, tier1=args.tier1)

    body = build_insert_body(pkt, publish_at_utc=pub_at, title_override=args.title_override, audio_language=args.audio_language)
    step1_ok, step1_errs, step1_info = verify_two_step_gate(ep, mp4_path, pkt, body)

    if args.dry_run:
        ensure_secrets_migrated()
        print("DRY-RUN ONLY (nothing sent):")
        print(f"  Endpoint : {YT_UPLOAD_INIT}?uploadType=resumable&part=snippet,status")
        print(f"  Scope    : {SCOPE_UPLOAD}")
        print(f"  MP4      : {mp4_path} ({mp4_path.stat().st_size} bytes)")
        print(f"  SRT      : {srt_path if srt_path and srt_path.exists() else 'none'}")
        print(f"  ClientOK : {CLIENT_SECRET.exists()} | TokenOK : {UPLOAD_TOKEN.exists()}")
        print(f"  Schedule : {sched_note}")
        print(f"  Step1Gate: {'PASS' if step1_ok else 'FAIL'} | Sheet: {step1_info['sheet']} ({step1_info['sheet_bytes']} B) | Tags: {step1_info['tags']} | AdviceHits: {step1_info['advice_hits']}")
        for e in step1_errs:
            print(f"    - {e}")
        print(f"  Step2Gate: {'CONFIRMED (--verified-elements)' if args.verified_elements else 'PENDING (inspect sheet & SEO payload above element-by-element, then pass --verified-elements)'}")
        print("  Body JSON:")
        print(json.dumps(body, indent=2, ensure_ascii=False))
        return 0 if step1_ok else 2

    if not step1_ok:
        for e in step1_errs:
            print(f"2-STEP GATE BLOCKED (Step 1): {e}", file=sys.stderr)
        return 2
    if not args.verified_elements:
        print(
            f"2-STEP GATE BLOCKED (Step 2 required): inspect {step1_info['sheet']} element-by-element "
            f"(props, badges/%, eyelet/card text, red-X, safe zones) and --dry-run SEO payload, "
            f"then re-run with --verified-elements.",
            file=sys.stderr,
        )
        return 2

    try:
        token = get_valid_token(interactive_auth=True)
        resume_path = SECRETS_DIR / f"yt_resume_{ep}.json"
        try:
            resp, _ = resumable_upload(mp4_path, body, token, resume_path)
        except PermissionError:
            # Retry once after explicit refresh_token swap on 401
            cfg = load_client_cfg()
            tok = json.loads(UPLOAD_TOKEN.read_text(encoding="utf-8"))
            tok = refresh_access_token(cfg, tok)
            token = tok.get("access_token") or tok.get("token")
            resp, _ = resumable_upload(mp4_path, body, token, resume_path)
    except Exception as exc:
        print(f"UPLOAD ERROR (resume state kept if started): {exc}", file=sys.stderr)
        return 1

    vid = resp.get("id", "")
    ret_status = resp.get("status") or {}
    print(f"UPLOAD COMPLETE (PRIVATE): video_id={vid}")
    print(f"  API returned status: {json.dumps(ret_status)}")
    if vid and srt_path and srt_path.exists():
        if upload_caption_srt(vid, srt_path, token, language=args.audio_language):
            print(f"  CAPTIONS ATTACHED: {srt_path}")

    if vid and not args.no_mark_published:
        mark_cmd = [str(PY), str(MARK_PUBLISHED), "--episode", ep, f"--youtube={vid}", "--published", str(args.published)]
        eff_pub_at = ret_status.get("publishAt") or pub_at
        if eff_pub_at:
            try:
                dt_pub = datetime.fromisoformat(eff_pub_at.replace("Z", "+00:00"))
                dt_ist = dt_pub.astimezone(timezone(timedelta(hours=5, minutes=30)))
                mark_cmd += ["--posted-at", dt_ist.strftime("%Y-%m-%d %H:%M")]
            except ValueError:
                pass
        r_mark = subprocess.run(
            mark_cmd,
            capture_output=True, text=True,
        )
        print(r_mark.stdout.strip())
        if r_mark.returncode != 0:
            print(f"WARNING: upload succeeded ({vid}) but mark_published exited {r_mark.returncode}: {r_mark.stderr}", file=sys.stderr)
            return r_mark.returncode
    return 0


if __name__ == "__main__":
    sys.exit(main())
