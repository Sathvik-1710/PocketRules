#!/usr/bin/env python3
"""
Pocket Rules – Unified Multi-Platform Uploader (`pipeline/upload/upload_both.py`)
=================================================================================
Delegates YouTube uploads directly to `tools/youtube_upload.py` (T23 unified uploader:
private draft, selfDeclaredMadeForKids=False, containsSyntheticMedia=True,
--tier1 03:30 IST scheduling, Title Lock, optional .srt captions, and .secrets/ auth).

Usage:
  python pipeline/upload/upload_both.py --slug 09_late_filing_trap --video v6_studio/code/out/09_late_filing_trap.mp4 --tier1 --dry-run
"""

import argparse
import subprocess
import sys
from pathlib import Path

UPLOAD_DIR = Path(__file__).resolve().parent
ROOT = UPLOAD_DIR.parents[1]
YT_UPLOADER = ROOT / "tools" / "youtube_upload.py"


def run(script_path: Path, extra_args: list[str]) -> bool:
    result = subprocess.run(
        [sys.executable, str(script_path), *extra_args],
        capture_output=False,
    )
    return result.returncode == 0


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--slug",      required=True)
    parser.add_argument("--video",     required=True)
    parser.add_argument("--packet",    help="Optional .publish.json path forwarded to tools/youtube_upload.py")
    parser.add_argument("--srt",       help="Optional captions .srt path forwarded to tools/youtube_upload.py")
    parser.add_argument("--tier1",     action="store_true", help="Schedule YouTube slot at 03:30 IST (22:00 UTC)")
    parser.add_argument("--dry-run",   action="store_true")
    parser.add_argument("--verified-elements", action="store_true")
    parser.add_argument("--video-url", help="Public HTTPS URL of the .mp4 (required for Instagram API)")
    parser.add_argument("--yt-only",   action="store_true")
    parser.add_argument("--fb-only",   action="store_true")
    parser.add_argument("--ig-only",   action="store_true")
    args = parser.parse_args()

    video_path = Path(args.video)
    if not video_path.exists():
        sys.exit(f"Video not found: {video_path}")

    only_flag = args.yt_only or args.fb_only or args.ig_only

    if not only_flag or args.yt_only:
        print("\n-- YouTube Upload (via tools/youtube_upload.py) --")
        yt_args = ["--episode", args.slug, "--mp4", str(video_path)]
        if args.packet:
            yt_args += ["--packet", args.packet]
        if args.srt:
            yt_args += ["--srt", args.srt]
        if args.tier1:
            yt_args.append("--tier1")
        if args.dry_run:
            yt_args.append("--dry-run")
        if args.verified_elements:
            yt_args.append("--verified-elements")
        if not run(YT_UPLOADER, yt_args):
            print("WARNING: YouTube upload failed.", file=sys.stderr)
            if args.yt_only:
                return 1

    if not only_flag or args.fb_only:
        fb_config = UPLOAD_DIR / "fb_config.json"
        if not fb_config.exists():
            print("\nSkipping Facebook -- fb_config.json not set up yet.")
        else:
            print("\n-- Facebook Reels Upload --")
            if not run(UPLOAD_DIR / "fb_upload.py", ["--slug", args.slug, "--video", args.video]):
                print("WARNING: Facebook upload failed.", file=sys.stderr)

    if not only_flag or args.ig_only:
        ig_config = UPLOAD_DIR / "ig_config.json"
        if not ig_config.exists():
            print("\nSkipping Instagram -- ig_config.json not set up yet.")
        elif not args.video_url:
            print("\nSkipping Instagram -- pass --video-url (IG Graph API requires a public HTTPS .mp4 URL).")
        else:
            print("\n-- Instagram Reels Upload --")
            if not run(UPLOAD_DIR / "ig_upload.py", ["--slug", args.slug, "--video-url", args.video_url]):
                print("WARNING: Instagram upload failed.", file=sys.stderr)

    print("\nupload_both.py complete.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
