#!/usr/bin/env python3
"""
Pocket Rules – Upload to YouTube + Facebook Reels (+ optional Instagram Reels)
==============================================================================
Usage:
  python pipeline/upload/upload_both.py --slug black_friday_price_lie --video renders/black_friday_price_lie.mp4
"""

import argparse
import subprocess
import sys
from pathlib import Path

UPLOAD_DIR = Path(__file__).resolve().parent


def run(script: str, extra_args: list) -> bool:
    result = subprocess.run(
        [sys.executable, str(UPLOAD_DIR / script), *extra_args],
        capture_output=False,
    )
    return result.returncode == 0


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--slug",      required=True)
    parser.add_argument("--video",     required=True)
    parser.add_argument("--video-url", help="Public HTTPS URL of the .mp4 (required for Instagram API)")
    parser.add_argument("--yt-only",   action="store_true")
    parser.add_argument("--fb-only",   action="store_true")
    parser.add_argument("--ig-only",   action="store_true")
    args = parser.parse_args()

    video_path = Path(args.video)
    if not video_path.exists():
        sys.exit(f"❌ Video not found: {video_path}")

    only_flag = args.yt_only or args.fb_only or args.ig_only

    if not only_flag or args.yt_only:
        print("\n── YouTube Upload ──────────────────────────────")
        if not run("yt_upload.py", ["--slug", args.slug, "--video", args.video]):
            print("⚠  YouTube upload failed.")

    if not only_flag or args.fb_only:
        fb_config = UPLOAD_DIR / "fb_config.json"
        if not fb_config.exists():
            print("\n⏭  Skipping Facebook — fb_config.json not set up yet.")
        else:
            print("\n── Facebook Reels Upload ───────────────────────")
            if not run("fb_upload.py", ["--slug", args.slug, "--video", args.video]):
                print("⚠  Facebook upload failed.")

    if not only_flag or args.ig_only:
        ig_config = UPLOAD_DIR / "ig_config.json"
        if not ig_config.exists():
            print("\n⏭  Skipping Instagram — ig_config.json not set up yet.")
        elif not args.video_url:
            print("\n⏭  Skipping Instagram — pass --video-url (IG Graph API requires a public HTTPS .mp4 URL).")
        else:
            print("\n── Instagram Reels Upload ──────────────────────")
            if not run("ig_upload.py", ["--slug", args.slug, "--video-url", args.video_url]):
                print("⚠  Instagram upload failed.")

    print("\n✅ upload_both.py complete.")


if __name__ == "__main__":
    main()
