#!/usr/bin/env python3
"""Pocket Rules — Automated Meta (Facebook Page + Instagram) Reels Publisher (`tools/meta_upload.py`).

Uses direct Meta Graph API resumable binary uploads (`rupload.facebook.com`) directly
from local `renders/<ep>.mp4` — zero external CDN or public video URL required.

Capabilities:
  - Facebook Page Reels (`/{fb_page_id}/video_reels`): immediate publish OR native
    scheduled (`video_state="SCHEDULED"`, `scheduled_publish_time`).
  - Instagram Reels (`/{ig_user_id}/media` `upload_type="resumable"` + `media_publish`):
    immediate publish when due, or queued cleanly in `data/meta_schedule.json` so
    `--run-due` publishes at the scheduled UTC/IST slot (since IG API has no native future schedule).
  - Enforces the mandatory 2-Step Verification Gate (`review/<ep>_sheet.jpg`,
    `advice_guard_matches == []`, non-empty captions, and `--verified-elements`).
  - Calls `tools/mark_published.py` automatically after live publish/schedule.
"""

from __future__ import annotations

import argparse
import json
import os
import subprocess
import sys
import time
from datetime import datetime, timedelta, timezone
from pathlib import Path
from typing import Any

import requests

ROOT = Path(__file__).resolve().parent.parent
PY = ROOT / "pipeline" / ".venv" / "Scripts" / "python.exe"
SECRETS_DIR = ROOT / ".secrets"
DEFAULT_RENDERS = ROOT / "renders"
DEFAULT_REVIEW = ROOT / "review"
DEFAULT_PUBLISHED = ROOT / "data" / "published.json"
DEFAULT_META_SCHEDULE = ROOT / "data" / "meta_schedule.json"
DEFAULT_ANALYTICS_CFG = ROOT / "pipeline" / "analytics" / "config" / "metrics.json"
MARK_PUBLISHED = ROOT / "tools" / "mark_published.py"
IST = timezone(timedelta(hours=5, minutes=30))


def _load_secret(env_var: str, filename: str, secrets_dir: Path = SECRETS_DIR) -> str | None:
    val = os.environ.get(env_var, "").strip()
    if val:
        return val
    p = secrets_dir / filename
    if p.exists():
        txt = p.read_text(encoding="utf-8").strip()
        if txt:
            return txt
    return None


def get_graph_version() -> str:
    if DEFAULT_ANALYTICS_CFG.exists():
        try:
            ver = (json.loads(DEFAULT_ANALYTICS_CFG.read_text(encoding="utf-8")).get("meta") or {}).get("graph_api_version")
            if ver:
                return str(ver)
        except Exception:
            pass
    return "v25.0"


def _parse_utc(raw: str | None) -> datetime | None:
    if not raw:
        return None
    dt = datetime.fromisoformat(str(raw).replace("Z", "+00:00"))
    return dt if dt.tzinfo else dt.replace(tzinfo=timezone.utc)


def verify_meta_two_step_gate(ep: str, mp4_path: Path, pkt: dict[str, Any], platform: str) -> tuple[bool, list[str], dict[str, Any]]:
    """Step 1 automated gate before Meta upload: verify sheet, advice guard, MP4, and IG/FB captions."""
    errs: list[str] = []
    sheet_path = DEFAULT_REVIEW / f"{ep}_sheet.jpg"
    sheet_bytes = sheet_path.stat().st_size if sheet_path.exists() else 0
    if not sheet_path.exists() or sheet_bytes < 30_000:
        errs.append(f"Step 1 missing/incomplete contact sheet: {sheet_path}")
    if not mp4_path.exists() or mp4_path.stat().st_size < 100_000:
        errs.append(f"Step 1 missing/small MP4: {mp4_path}")
    val_path = mp4_path.with_suffix(".validation.json")
    if val_path.exists():
        try:
            v = json.loads(val_path.read_text(encoding="utf-8"))
            if not v.get("ok", False) or not v.get("step1_automated_pass", True):
                errs.append(f"Step 1 validation failed in {val_path}")
        except Exception as exc:
            errs.append(f"Step 1 unreadable validation JSON {val_path}: {exc}")

    advice_hits = pkt.get("advice_guard_matches") or []
    if advice_hits:
        errs.append(f"Step 1 advice guard non-empty: {advice_hits}")

    ig_cap = str((pkt.get("instagram") or {}).get("caption") or "").strip()
    fb_cap = str((pkt.get("facebook") or {}).get("caption") or "").strip()
    if platform in ("ig", "all") and not ig_cap:
        errs.append("Step 1 missing instagram caption in publish packet")
    if platform in ("fb", "all") and not fb_cap:
        errs.append("Step 1 missing facebook caption in publish packet")

    return len(errs) == 0, errs, {
        "sheet": str(sheet_path),
        "sheet_bytes": sheet_bytes,
        "advice_hits": len(advice_hits),
        "ig_caption_len": len(ig_cap),
        "fb_caption_len": len(fb_cap),
    }


def upload_fb_reel(
    mp4_path: Path,
    caption: str,
    fb_page_id: str,
    page_token: str,
    graph_version: str,
    publish_at_utc: datetime | None = None,
) -> tuple[str, str]:
    """Upload & publish (or natively schedule) a local MP4 Reel to Facebook Page video_reels."""
    base = f"https://graph.facebook.com/{graph_version}/{fb_page_id}/video_reels"
    r1 = requests.post(base, json={"upload_phase": "start", "access_token": page_token}, timeout=30)
    if r1.status_code >= 400 or "error" in r1.json():
        raise RuntimeError(f"FB video_reels start failed ({r1.status_code}): {r1.text[:300]}")
    d1 = r1.json()
    vid = str(d1["video_id"])
    up_url = str(d1.get("upload_url") or f"https://rupload.facebook.com/video-upload/{vid}")

    raw_bytes = mp4_path.read_bytes()
    r2 = requests.post(
        up_url,
        headers={
            "Authorization": f"OAuth {page_token}",
            "offset": "0",
            "file_size": str(len(raw_bytes)),
            "Content-Type": "application/octet-stream",
        },
        data=raw_bytes,
        timeout=180,
    )
    if r2.status_code >= 400 or not r2.json().get("success", True):
        raise RuntimeError(f"FB rupload failed ({r2.status_code}): {r2.text[:300]}")

    finish_payload: dict[str, Any] = {
        "upload_phase": "finish",
        "video_id": vid,
        "description": caption,
        "access_token": page_token,
    }
    now = datetime.now(timezone.utc)
    if publish_at_utc and (publish_at_utc - now) >= timedelta(minutes=15):
        finish_payload["video_state"] = "SCHEDULED"
        finish_payload["scheduled_publish_time"] = int(publish_at_utc.timestamp())
        state = "SCHEDULED"
    else:
        finish_payload["video_state"] = "PUBLISHED"
        state = "PUBLISHED"

    r3 = requests.post(base, json=finish_payload, timeout=30)
    if r3.status_code >= 400 or "error" in r3.json():
        raise RuntimeError(f"FB video_reels finish failed ({r3.status_code}): {r3.text[:300]}")
    return vid, state


def upload_ig_reel(
    mp4_path: Path,
    caption: str,
    ig_user_id: str,
    user_token: str,
    graph_version: str,
    poll_timeout_sec: int = 180,
) -> str:
    """Upload & publish a local MP4 Reel directly to Instagram via rupload.facebook.com."""
    init_url = f"https://graph.facebook.com/{graph_version}/{ig_user_id}/media"
    r1 = requests.post(
        init_url,
        json={
            "media_type": "REELS",
            "upload_type": "resumable",
            "caption": caption,
            "share_to_feed": True,
            "access_token": user_token,
        },
        timeout=30,
    )
    d1 = r1.json()
    if r1.status_code >= 400 or "error" in d1 or "id" not in d1:
        raise RuntimeError(f"IG media container init failed ({r1.status_code}): {r1.text[:300]}")
    cid = str(d1["id"])
    up_url = str(d1.get("uri") or f"https://rupload.facebook.com/ig-api-upload/{cid}")

    import subprocess
    import tempfile

    def _encode_ig_1080(src: Path, target_mb: float, tmp_out: Path) -> None:
        dur_r = subprocess.check_output(
            ["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", str(src)],
            text=True,
        ).strip()
        dur_s = max(float(dur_r or 60.0), 5.0)
        aud_kbps = 128
        vid_kbps = max(1200, min(4200, int((target_mb * 1_000_000 * 8) / dur_s / 1000) - aud_kbps))
        subprocess.run(
            [
                "ffmpeg", "-y", "-v", "error", "-i", str(src),
                "-vf", "scale=1080:1920:flags=lanczos,fps=30,format=yuv420p",
                "-c:v", "libx264", "-profile:v", "high", "-level", "4.1", "-preset", "slow",
                "-crf", "20", "-maxrate", f"{vid_kbps}k", "-bufsize", f"{vid_kbps * 2}k",
                "-g", "60", "-keyint_min", "60", "-sc_threshold", "0",
                "-c:a", "aac", "-ar", "44100", "-ac", "2", "-b:a", f"{aud_kbps}k",
                "-shortest", "-movflags", "+faststart", str(tmp_out),
            ],
            check=True,
        )

    pr = subprocess.run(
        ["ffprobe", "-v", "error", "-show_entries", "stream=codec_type,pix_fmt,width,height,sample_rate", "-of", "json", str(mp4_path)],
        capture_output=True, text=True,
    )
    already_clean_1080 = False
    if pr.returncode == 0:
        pj = json.loads(pr.stdout or "{}")
        vs = next((s for s in pj.get("streams", []) if s.get("codec_type") == "video"), {})
        as_ = next((s for s in pj.get("streams", []) if s.get("codec_type") == "audio"), {})
        if (
            vs.get("pix_fmt") == "yuv420p"
            and int(vs.get("width") or 0) == 1080
            and str(as_.get("sample_rate")) in ("44100", "48000")
            and mp4_path.stat().st_size <= 100_000_000
        ):
            already_clean_1080 = True

    def _rupload_once(container_uri: str, file_to_send: Path) -> None:
        sz = file_to_send.stat().st_size
        with file_to_send.open("rb") as fh:
            resp = requests.post(
                container_uri,
                headers={
                    "Authorization": f"OAuth {user_token}",
                    "offset": "0",
                    "file_size": str(sz),
                    "Content-Type": "application/octet-stream",
                },
                data=fh,
                timeout=180,
            )
        if resp.status_code >= 400 or (isinstance(resp.json(), dict) and "error" in resp.json()):
            raise RuntimeError(f"IG rupload failed ({resp.status_code}): {resp.text[:300]}")

    # Encode full 1080x1920 crisp master (~16 MB max) -> fallback to ~10 MB 1080p ONLY if uplink drops
    upload_path = mp4_path
    tmp_fast = None
    try:
        fd, tmp_name = tempfile.mkstemp(suffix=".mp4")
        os.close(fd)
        tmp_fast = Path(tmp_name)
        if already_clean_1080:
            subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", str(mp4_path), "-c", "copy", "-movflags", "+faststart", str(tmp_fast)], check=True)
        else:
            _encode_ig_1080(mp4_path, target_mb=16.0, tmp_out=tmp_fast)
        upload_path = tmp_fast
        try:
            _rupload_once(up_url, upload_path)
        except Exception as exc:
            # Retry with fresh IG container at 9.5 MB still keeping 1080x1920 High@L4.1
            if "timeout" in str(exc).lower() or "timed out" in str(exc).lower() or "connection" in str(exc).lower():
                r_retry = requests.post(
                    init_url,
                    json={"media_type": "REELS", "upload_type": "resumable", "caption": caption, "share_to_feed": True, "access_token": user_token},
                    timeout=30,
                )
                d_retry = r_retry.json()
                if r_retry.status_code < 400 and "id" in d_retry:
                    cid = str(d_retry["id"])
                    up_url = str(d_retry.get("uri") or f"https://rupload.facebook.com/ig-api-upload/{cid}")
                    _encode_ig_1080(mp4_path, target_mb=9.5, tmp_out=tmp_fast)
                    _rupload_once(up_url, tmp_fast)
                else:
                    raise
            else:
                raise
    finally:
        if tmp_fast is not None:
            tmp_fast.unlink(missing_ok=True)

    deadline = time.time() + poll_timeout_sec
    status_code = "IN_PROGRESS"
    while time.time() < deadline:
        r_chk = requests.get(
            f"https://graph.facebook.com/{graph_version}/{cid}",
            params={"fields": "status_code,status", "access_token": user_token},
            timeout=20,
        )
        dc = r_chk.json()
        status_code = str(dc.get("status_code") or "")
        if status_code in ("FINISHED", "PUBLISHED"):
            break
        if status_code in ("ERROR", "EXPIRED"):
            raise RuntimeError(f"IG container failed ({status_code}): {dc}")
        time.sleep(3)
    if status_code not in ("FINISHED", "PUBLISHED"):
        raise RuntimeError(f"IG container timed out after {poll_timeout_sec}s (last status={status_code})")

    r_pub = requests.post(
        f"https://graph.facebook.com/{graph_version}/{ig_user_id}/media_publish",
        json={"creation_id": cid, "access_token": user_token},
        timeout=30,
    )
    dp = r_pub.json()
    if r_pub.status_code >= 400 or "error" in dp or "id" not in dp:
        raise RuntimeError(f"IG media_publish failed ({r_pub.status_code}): {r_pub.text[:300]}")
    return str(dp["id"])


def _mark_published(ep: str, published_path: Path, ig_id: str | None = None, fb_id: str | None = None, publish_at_utc: datetime | None = None) -> None:
    cmd = [str(PY if PY.exists() else sys.executable), str(MARK_PUBLISHED), "--episode", ep, "--published", str(published_path)]
    if ig_id:
        cmd += ["--instagram", ig_id]
    if fb_id:
        cmd += ["--facebook", fb_id]
    if publish_at_utc:
        cmd += ["--posted-at", publish_at_utc.astimezone(IST).strftime("%Y-%m-%d %H:%M")]
    res = subprocess.run(cmd, capture_output=True, text=True)
    if res.returncode != 0:
        raise RuntimeError(f"mark_published failed ({res.returncode}): {res.stderr or res.stdout}")


def _queue_ig_schedule(ep: str, publish_at_utc: datetime, schedule_path: Path = DEFAULT_META_SCHEDULE) -> None:
    data = json.loads(schedule_path.read_text(encoding="utf-8")) if schedule_path.exists() else {"items": {}}
    items = data.setdefault("items", {})
    items[ep] = {
        "episode": ep,
        "platform": "instagram",
        "publish_at_utc": publish_at_utc.isoformat().replace("+00:00", "Z"),
        "publish_at_ist": publish_at_utc.astimezone(IST).isoformat(),
        "verified_elements": True,
        "status": "queued",
    }
    schedule_path.parent.mkdir(parents=True, exist_ok=True)
    schedule_path.write_text(json.dumps(data, indent=2) + "\n", encoding="utf-8")


def run_due_ig_queue(
    schedule_path: Path = DEFAULT_META_SCHEDULE,
    published_path: Path = DEFAULT_PUBLISHED,
    renders_dir: Path = DEFAULT_RENDERS,
    dry_run: bool = False,
    secrets_dir: Path = SECRETS_DIR,
) -> int:
    if not schedule_path.exists():
        print("[meta_upload] No IG schedule queue found.")
        return 0
    sched = json.loads(schedule_path.read_text(encoding="utf-8"))
    items = sched.get("items") or {}
    pub = json.loads(published_path.read_text(encoding="utf-8")) if published_path.exists() else {}
    now = datetime.now(timezone.utc)
    ver = get_graph_version()
    tok = _load_secret("META_ACCESS_TOKEN", "meta_token.txt", secrets_dir=secrets_dir)
    ig_uid = _load_secret("IG_USER_ID", "ig_user_id.txt", secrets_dir=secrets_dir)

    ran = 0
    for ep, rec in sorted(items.items(), key=lambda kv: kv[1].get("publish_at_utc", "")):
        if rec.get("status") != "queued" or not rec.get("verified_elements"):
            continue
        due_dt = _parse_utc(rec.get("publish_at_utc"))
        if not due_dt or due_dt > now:
            continue
        if str((pub.get(ep) or {}).get("instagram_media_id") or "").isdigit():
            rec["status"] = "published"
            continue

        mp4_path = renders_dir / f"{ep}.mp4"
        pkt_path = renders_dir / f"{ep}.publish.json"
        if not mp4_path.exists() or not pkt_path.exists():
            print(f"[meta_upload] Skipping due {ep}: missing render/packet", file=sys.stderr)
            continue
        pkt = json.loads(pkt_path.read_text(encoding="utf-8"))
        ok1, errs1, _ = verify_meta_two_step_gate(ep, mp4_path, pkt, "ig")
        if not ok1:
            print(f"[meta_upload] Blocked due {ep}: {errs1}", file=sys.stderr)
            continue
        if dry_run:
            print(f"[DRY-RUN DUE IG] would publish {ep} (due {rec['publish_at_ist']})")
            ran += 1
            continue
        if not tok or not ig_uid:
            raise RuntimeError("Missing META_ACCESS_TOKEN / IG_USER_ID in .secrets/")
        mid = upload_ig_reel(mp4_path, pkt["instagram"]["caption"], ig_uid, tok, ver)
        _mark_published(ep, published_path, ig_id=mid)
        rec["status"] = "published"
        rec["instagram_media_id"] = mid
        rec["published_at_utc"] = now.isoformat().replace("+00:00", "Z")
        print(f"[IG PUBLISHED DUE] {ep} -> media_id={mid}")
        ran += 1

    schedule_path.write_text(json.dumps(sched, indent=2) + "\n", encoding="utf-8")
    print(f"[meta_upload] --run-due finished (processed={ran}).")
    return 0


def main() -> int:
    ap = argparse.ArgumentParser(description="Pocket Rules Automated Meta (FB + IG) Reels Publisher")
    ap.add_argument("--episode", help="Episode stem (expects renders/<ep>.mp4 and <ep>.publish.json)")
    ap.add_argument("--platform", choices=("all", "fb", "ig"), default="all")
    ap.add_argument("--publish-at", dest="publish_at", default=None, help="UTC ISO schedule e.g. 2026-12-01T14:00:00Z")
    ap.add_argument("--publish-ig-now", action="store_true", help="Publish Instagram immediately instead of queuing future --publish-at")
    ap.add_argument("--run-due", action="store_true", help="Publish all due verified Instagram Reels from data/meta_schedule.json")
    ap.add_argument("--dry-run", action="store_true", help="Print plan and run Step 1 checks without calling Graph API")
    ap.add_argument("--verified-elements", action="store_true", help="Step 2 sign-off: confirm element inspection before live publish/queue")
    ap.add_argument("--force", action="store_true", help="Overwrite existing IG/FB IDs in published.json")
    ap.add_argument("--published", type=Path, default=DEFAULT_PUBLISHED)
    ap.add_argument("--schedule-file", type=Path, default=DEFAULT_META_SCHEDULE)
    args = ap.parse_args()

    if args.run_due:
        return run_due_ig_queue(schedule_path=args.schedule_file, published_path=args.published, dry_run=args.dry_run)

    if not args.episode:
        print("ERROR: pass --episode <name> or --run-due", file=sys.stderr)
        return 2

    ep = args.episode.strip()
    mp4_path = DEFAULT_RENDERS / f"{ep}.mp4"
    pkt_path = DEFAULT_RENDERS / f"{ep}.publish.json"
    if not mp4_path.exists() or not pkt_path.exists():
        print(f"ERROR: missing {mp4_path} or {pkt_path}", file=sys.stderr)
        return 2

    pkt = json.loads(pkt_path.read_text(encoding="utf-8"))
    pub_at = _parse_utc(args.publish_at)
    ok1, errs1, info1 = verify_meta_two_step_gate(ep, mp4_path, pkt, args.platform)

    tok = _load_secret("META_ACCESS_TOKEN", "meta_token.txt")
    ig_uid = _load_secret("IG_USER_ID", "ig_user_id.txt")
    fb_uid = _load_secret("FB_PAGE_ID", "fb_page_id.txt")
    fb_tok = _load_secret("META_PAGE_ACCESS_TOKEN", "meta_page_token.txt")
    ver = get_graph_version()

    pub = json.loads(args.published.read_text(encoding="utf-8")) if args.published.exists() else {}
    existing = pub.get(ep) or {}

    if args.dry_run:
        print("META DRY-RUN ONLY (nothing sent):")
        print(f"  Episode  : {ep} | Graph={ver} | Platform={args.platform}")
        print(f"  MP4      : {mp4_path} ({mp4_path.stat().st_size} bytes)")
        print(f"  Secrets  : IG_Token={bool(tok)} IG_UID={bool(ig_uid)} FB_Token={bool(fb_tok)} FB_PID={bool(fb_uid)}")
        print(f"  Step1Gate: {'PASS' if ok1 else 'FAIL'} | Sheet={info1['sheet']} ({info1['sheet_bytes']} B) | AdviceHits={info1['advice_hits']}")
        for e in errs1:
            print(f"    - {e}")
        print(f"  Step2Gate: {'CONFIRMED (--verified-elements)' if args.verified_elements else 'PENDING (pass --verified-elements for live upload/queue)'}")
        if args.platform in ("fb", "all"):
            fb_mode = "SCHEDULED" if (pub_at and (pub_at - datetime.now(timezone.utc)) >= timedelta(minutes=15)) else "PUBLISHED"
            print(f"  FB Plan  : video_reels ({fb_mode}) -> desc ({info1['fb_caption_len']} chars)")
        if args.platform in ("ig", "all"):
            ig_mode = "QUEUE -> meta_schedule.json" if (pub_at and pub_at > datetime.now(timezone.utc) and not args.publish_ig_now) else "PUBLISH NOW (rupload -> media_publish)"
            print(f"  IG Plan  : {ig_mode} -> caption ({info1['ig_caption_len']} chars)")
        return 0 if ok1 else 2

    if not ok1:
        for e in errs1:
            print(f"2-STEP GATE BLOCKED (Step 1): {e}", file=sys.stderr)
        return 2
    if not args.verified_elements:
        print(
            f"2-STEP GATE BLOCKED (Step 2 required): inspect {info1['sheet']} element-by-element "
            f"and --dry-run captions, then re-run with --verified-elements.",
            file=sys.stderr,
        )
        return 2

    if args.platform in ("fb", "all"):
        if (existing.get("facebook_video_id") or "").strip() and not args.force:
            print(f"[FB] DUPLICATE BLOCKED: {ep} already has facebook_video_id={existing['facebook_video_id']!r}", file=sys.stderr)
            return 2
        if not fb_uid or not fb_tok:
            print("ERROR: missing .secrets/fb_page_id.txt or .secrets/meta_page_token.txt", file=sys.stderr)
            return 2
        fb_vid, fb_state = upload_fb_reel(mp4_path, pkt["facebook"]["caption"], fb_uid, fb_tok, ver, publish_at_utc=pub_at)
        _mark_published(ep, args.published, fb_id=fb_vid, publish_at_utc=pub_at)
        print(f"[FB {fb_state}] {ep} -> facebook_video_id={fb_vid}")

    if args.platform in ("ig", "all"):
        if str(existing.get("instagram_media_id") or "").isdigit() and not args.force:
            print(f"[IG] DUPLICATE BLOCKED: {ep} already has instagram_media_id={existing['instagram_media_id']!r}", file=sys.stderr)
            return 2
        if pub_at and pub_at > datetime.now(timezone.utc) and not args.publish_ig_now:
            _queue_ig_schedule(ep, pub_at, schedule_path=args.schedule_file)
            print(f"[IG QUEUED] {ep} -> {args.schedule_file} (due {pub_at.astimezone(IST).isoformat()}; run --run-due on schedule)")
        else:
            if not ig_uid or not tok:
                print("ERROR: missing .secrets/ig_user_id.txt or .secrets/meta_token.txt", file=sys.stderr)
                return 2
            ig_mid = upload_ig_reel(mp4_path, pkt["instagram"]["caption"], ig_uid, tok, ver)
            _mark_published(ep, args.published, ig_id=ig_mid)
            print(f"[IG PUBLISHED] {ep} -> instagram_media_id={ig_mid}")

    return 0


if __name__ == "__main__":
    sys.exit(main())
