#!/usr/bin/env python3
"""Pocket Rules — T21 Publish Logger (`tools/mark_published.py`).

Safely upserts rendered/published episode records into data/published.json.
Exit codes:
  0 = success
  2 = invalid/missing user input or safety refusal (Rosh must fix input)
"""

from __future__ import annotations

import argparse
import json
import os
import re
import shutil
import subprocess
import sys
import urllib.request
from datetime import datetime, timedelta, timezone
from pathlib import Path
from urllib.parse import parse_qs, urlparse

ROOT = Path(__file__).resolve().parent.parent
DEFAULT_PUBLISHED = ROOT / "data" / "published.json"
DEFAULT_RENDERS = ROOT / "renders"
DEFAULT_QUEUE = ROOT / "pipeline" / "gate" / "queue"
DEFAULT_SCRIPT = ROOT / "script.json"
IST = timezone(timedelta(hours=5, minutes=30))

YT_ID_RE = re.compile(r"^[A-Za-z0-9_-]{11}$")
IG_NUM_RE = re.compile(r"^\d+$")
IG_SC_RE = re.compile(r"^[A-Za-z0-9_-]{5,32}$")
FB_ID_RE = re.compile(r"^\d+(?:_\d+)?$")
MOCK_EPISODES = {"ep_full_3platforms", "ep_yt_ig_only", "ep_too_new"}

IG_DOC_LOOKUP_NOTE = (
    "Instagram Graph API lookup (official docs): Reel/Post URLs contain a shortcode, not the numeric "
    "IG Media ID required by /{ig-media-id}/insights. Query GET https://graph.facebook.com/v21.0/"
    "{ig-user-id}/media?fields=id,shortcode,permalink&access_token=... and match shortcode/permalink to get the numeric id."
)


def parse_youtube(val: str) -> str:
    raw = val.strip()
    if YT_ID_RE.match(raw):
        return raw
    if raw.startswith(("http://", "https://", "www.", "youtu.be/", "youtube.com/", "m.youtube.com/")):
        u = urlparse(raw if "://" in raw else "https://" + raw)
        host = u.netloc.lower().lstrip("www.")
        parts = [p for p in u.path.split("/") if p]
        cand = None
        if host == "youtu.be" and parts:
            cand = parts[0]
        elif host in ("youtube.com", "m.youtube.com"):
            if parts[:1] == ["watch"]:
                cand = (parse_qs(u.query).get("v") or [None])[0]
            elif len(parts) >= 2 and parts[0] in ("shorts", "embed", "live", "v"):
                cand = parts[1]
        if cand and YT_ID_RE.match(cand):
            return cand
    raise ValueError(f"Invalid YouTube video ID or URL: '{val}' (expected 11-char [A-Za-z0-9_-] ID or watch/youtu.be/shorts URL)")


def parse_instagram(val: str) -> tuple[str | None, str | None]:
    """Return (numeric_media_id, shortcode)."""
    raw = val.strip()
    if IG_NUM_RE.match(raw):
        return raw, None
    if "instagram.com" in raw.lower():
        u = urlparse(raw if "://" in raw else "https://" + raw)
        parts = [p for p in u.path.split("/") if p]
        for idx, seg in enumerate(parts):
            if seg in ("reel", "reels", "p", "tv") and idx + 1 < len(parts):
                sc = parts[idx + 1]
                if IG_SC_RE.match(sc):
                    return None, sc
    raise ValueError(f"Invalid Instagram media ID or Reel URL: '{val}' (expected numeric media ID or instagram.com/reel/<shortcode>/)")


def parse_facebook(val: str) -> str:
    raw = val.strip()
    if FB_ID_RE.match(raw):
        return raw
    if "facebook.com" in raw.lower() or "fb.watch" in raw.lower():
        u = urlparse(raw if "://" in raw else "https://" + raw)
        parts = [p for p in u.path.split("/") if p]
        for idx, seg in enumerate(parts):
            if seg in ("videos", "reel") and idx + 1 < len(parts):
                cand = parts[idx + 1]
                if FB_ID_RE.match(cand):
                    return cand
        v_qs = (parse_qs(u.query).get("v") or [None])[0]
        if v_qs and FB_ID_RE.match(v_qs):
            return v_qs
    raise ValueError(f"Invalid Facebook video ID or URL: '{val}' (expected numeric ID [with optional _subid] or facebook.com/.../videos/<id>)")


def parse_posted_at(raw: str | None) -> tuple[str, str]:
    if not raw:
        dt_ist = datetime.now(IST).replace(microsecond=0)
    else:
        s = raw.strip()
        try:
            dt_naive = datetime.strptime(s, "%Y-%m-%d %H:%M")
        except ValueError:
            try:
                dt_parsed = datetime.fromisoformat(s)
                dt_ist = dt_parsed.astimezone(IST) if dt_parsed.tzinfo else dt_parsed.replace(tzinfo=IST)
            except ValueError as exc:
                raise ValueError(f"Invalid --posted-at '{raw}' (expected 'YYYY-MM-DD HH:MM' in IST)") from exc
        else:
            dt_ist = dt_naive.replace(tzinfo=IST)
    dt_utc = dt_ist.astimezone(timezone.utc)
    return dt_utc.isoformat(), dt_ist.isoformat()


def probe_duration_sec(mp4_path: Path) -> int | None:
    try:
        res = subprocess.run(
            ["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "default=noprint_wrappers=1:nokey=1", str(mp4_path)],
            capture_output=True, text=True, timeout=10,
        )
        if res.returncode == 0 and res.stdout.strip():
            return round(float(res.stdout.strip()))
    except Exception:
        pass
    return None


def find_episode_meta(episode: str, renders_dir: Path, queue_dir: Path, root_script: Path) -> dict:
    meta: dict = {}
    q_path = queue_dir / f"{episode}.json"
    pub_pkt = renders_dir / f"{episode}.publish.json"
    tts_meta = renders_dir / f"{episode}.tts.json"

    if q_path.exists():
        q = json.loads(q_path.read_text(encoding="utf-8"))
        var = q.get("variation") or {}
        meta = {
            "has_script": True,
            "title": q.get("title") or "",
            "format": var.get("format") or "",
            "hook_type": var.get("hook_type") or q.get("hook_formula") or "",
            "setting": q.get("setting") or "",
            "pacing": var.get("pacing") or "",
            "outro": var.get("outro_line") or "",
        }
    elif pub_pkt.exists():
        pkt = json.loads(pub_pkt.read_text(encoding="utf-8"))
        sf = pkt.get("source_fields_used") or {}
        meta = {
            "has_script": True,
            "title": (pkt.get("youtube") or {}).get("title") or sf.get("title") or "",
            "setting": sf.get("setting") or "",
        }

    if not meta.get("has_script") and root_script.exists():
        rs = json.loads(root_script.read_text(encoding="utf-8"))
        rs_slug = re.sub(r"[^a-z0-9]+", "_", str(rs.get("title", "")).lower()).strip("_")
        ep_norm = re.sub(r"[^a-z0-9]+", "_", episode.lower()).strip("_")
        if ep_norm == rs_slug or ep_norm.startswith(rs_slug) or rs.get("_episode") == episode:
            var = rs.get("variation") or {}
            gm = rs.get("_gate_meta") or {}
            meta = {
                "has_script": True,
                "title": rs.get("title") or "",
                "format": var.get("format") or "",
                "hook_type": var.get("hook_type") or gm.get("hook_formula") or "",
                "setting": gm.get("setting") or "",
                "pacing": var.get("pacing") or "",
                "outro": var.get("outro_line") or rs.get("cta") or "",
                "tts_voice": rs.get("voice") or "",
            }

    if tts_meta.exists():
        tm = json.loads(tts_meta.read_text(encoding="utf-8"))
        meta["tts_engine"] = tm.get("tts_engine") or ""
        meta["tts_voice"] = tm.get("tts_voice") or meta.get("tts_voice") or ""
    return meta


def resolve_ig_shortcode(shortcode: str) -> str | None:
    """Resolve an Instagram Reel shortcode to its numeric IG Media ID when Meta credentials exist."""
    sec_dir = ROOT / ".secrets"
    tok = os.environ.get("META_ACCESS_TOKEN", "").strip()
    if not tok and (sec_dir / "meta_token.txt").exists():
        tok = (sec_dir / "meta_token.txt").read_text(encoding="utf-8").strip()
    ig_uid = os.environ.get("IG_USER_ID", "").strip()
    if not ig_uid and (sec_dir / "ig_user_id.txt").exists():
        ig_uid = (sec_dir / "ig_user_id.txt").read_text(encoding="utf-8").strip()
    if not tok or not ig_uid or not shortcode:
        return None
    ver = "v25.0"
    cfg_p = ROOT / "pipeline" / "analytics" / "config" / "metrics.json"
    if cfg_p.exists():
        try:
            ver = (json.loads(cfg_p.read_text(encoding="utf-8")).get("meta") or {}).get("graph_api_version") or ver
        except Exception:
            pass
    url = f"https://graph.facebook.com/{ver}/{ig_uid}/media?fields=id,shortcode,permalink&limit=50&access_token={tok}"
    try:
        with urllib.request.urlopen(url, timeout=15) as resp:
            data = json.loads(resp.read().decode("utf-8"))
        for item in data.get("data") or []:
            if item.get("shortcode") == shortcode or f"/{shortcode}" in str(item.get("permalink") or ""):
                mid = str(item.get("id") or "").strip()
                if IG_NUM_RE.match(mid):
                    return mid
    except Exception:
        return None
    return None


def main() -> int:
    ap = argparse.ArgumentParser(description="Pocket Rules T21 Publish Logger")
    ap.add_argument("--episode", required=True, help="Episode ID / stem (matches renders/<episode>.mp4)")
    ap.add_argument("--youtube", help="YouTube 11-char ID or watch/youtu.be/shorts URL")
    ap.add_argument("--instagram", help="Instagram numeric media ID or Reel URL")
    ap.add_argument("--facebook", help="Facebook numeric video ID or video/reel URL")
    ap.add_argument("--posted-at", dest="posted_at", help='Posted time in IST: "YYYY-MM-DD HH:MM"')
    ap.add_argument("--tts-engine", dest="tts_engine", help="Optional TTS engine override (edge-tts|kokoro)")
    ap.add_argument("--tts-voice", dest="tts_voice", help="Optional TTS voice override")
    ap.add_argument("--experiment-id", dest="experiment_id", help="Optional experiment ID e.g. exp_w1_baseline")
    ap.add_argument("--variant", choices=("A", "B"), help="Optional experiment variant (A or B)")
    ap.add_argument("--paid", action="store_true", help="Mark episode as paid/promoted (excluded from organic Verify 1)")
    ap.add_argument("--published", type=Path, default=DEFAULT_PUBLISHED, help="Path to published.json")
    ap.add_argument("--renders-dir", type=Path, default=DEFAULT_RENDERS)
    ap.add_argument("--queue-dir", type=Path, default=DEFAULT_QUEUE)
    args = ap.parse_args()

    ep = args.episode.strip()
    if not ep or ep in MOCK_EPISODES or ep.startswith("mock_") or "fixture" in ep.lower():
        print(f"ERROR (exit 2): refusing mock/fixture episode id '{ep}' in real published log.", file=sys.stderr)
        return 2

    if not any([args.youtube, args.instagram, args.facebook]):
        print("ERROR (exit 2): pass at least one platform (--youtube, --instagram, or --facebook).", file=sys.stderr)
        return 2

    mp4_path = args.renders_dir / f"{ep}.mp4"
    if not mp4_path.exists():
        print(f"ERROR (exit 2): rendered MP4 missing at {mp4_path}", file=sys.stderr)
        return 2

    meta = find_episode_meta(ep, args.renders_dir, args.queue_dir, DEFAULT_SCRIPT)
    if not meta.get("has_script"):
        print(f"ERROR (exit 2): no script record found for episode '{ep}' in {args.queue_dir} or publish packet.", file=sys.stderr)
        return 2

    try:
        yt_id = parse_youtube(args.youtube) if args.youtube else None
        ig_num, ig_sc = parse_instagram(args.instagram) if args.instagram else (None, None)
        if ig_sc and not ig_num:
            ig_num = resolve_ig_shortcode(ig_sc)
        fb_id = parse_facebook(args.facebook) if args.facebook else None
        posted_utc, posted_ist = parse_posted_at(args.posted_at)
    except ValueError as exc:
        print(f"ERROR (exit 2): {exc}", file=sys.stderr)
        return 2

    pub_path = args.published
    if pub_path.exists():
        data = json.loads(pub_path.read_text(encoding="utf-8"))
        bak_path = Path(str(pub_path) + ".bak")
        shutil.copy2(pub_path, bak_path)
    else:
        data = {"_note": "episode_id -> platform IDs and metadata. Add an entry here before running analytics."}

    existing = data.get(ep) if isinstance(data.get(ep), dict) else {}
    dur = existing.get("duration_sec") or probe_duration_sec(mp4_path)

    entry = {
        "episode_id": ep,
        "youtube_id": yt_id if yt_id is not None else existing.get("youtube_id", ""),
        "instagram_media_id": (
            ig_num if ig_num is not None
            else ("numeric id not found" if ig_sc is not None else existing.get("instagram_media_id", ""))
        ),
        "facebook_video_id": fb_id if fb_id is not None else existing.get("facebook_video_id", ""),
        "posted_at_utc": posted_utc if args.posted_at or not existing.get("posted_at_utc") else existing["posted_at_utc"],
        "posted_at_ist": posted_ist if args.posted_at or not existing.get("posted_at_ist") else existing["posted_at_ist"],
        "title": existing.get("title") or meta.get("title") or "",
        "format": existing.get("format") or meta.get("format") or "",
        "hook_type": existing.get("hook_type") or meta.get("hook_type") or "",
        "setting": existing.get("setting") or meta.get("setting") or "",
        "pacing": existing.get("pacing") or meta.get("pacing") or "",
        "outro": existing.get("outro") or meta.get("outro") or "",
        "tts_engine": args.tts_engine or existing.get("tts_engine") or meta.get("tts_engine") or "not found",
        "tts_voice": args.tts_voice or existing.get("tts_voice") or meta.get("tts_voice") or "not found",
    }
    if dur:
        entry["duration_sec"] = dur
    if args.experiment_id or existing.get("experiment_id"):
        entry["experiment_id"] = args.experiment_id or existing.get("experiment_id")
    if args.variant or existing.get("variant"):
        entry["variant"] = args.variant or existing.get("variant")
    if args.paid or ("is_paid" in existing):
        entry["is_paid"] = bool(args.paid or existing.get("is_paid", False))
    if ig_sc is not None:
        entry["instagram_shortcode"] = ig_sc
    elif existing.get("instagram_shortcode"):
        entry["instagram_shortcode"] = existing["instagram_shortcode"]

    data[ep] = entry
    pub_path.parent.mkdir(parents=True, exist_ok=True)
    pub_path.write_text(json.dumps(data, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")

    print(f"T21 PUBLISHED LOGGED: {ep} -> {pub_path}")
    print(f"  youtube_id={entry['youtube_id']!r} instagram_media_id={entry['instagram_media_id']!r} facebook_video_id={entry['facebook_video_id']!r}")
    if ig_sc is not None:
        print(f"  instagram_shortcode={ig_sc!r} (stored separately; numeric id not found)")
        print(f"  NOTE: {IG_DOC_LOOKUP_NOTE}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
