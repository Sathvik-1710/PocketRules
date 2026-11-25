#!/usr/bin/env python3
"""
Pocket Rules – Facebook Reels Upload (skeleton — activate after FB Page is live)
=================================================================================
Usage:
  python pipeline/upload/fb_upload.py --slug black_friday_price_lie --video renders/black_friday_price_lie.mp4

Prerequisites (do these manually first):
  1. Create your Facebook Page (facebook.com/pages/create)
  2. Go to developers.facebook.com → Create App → Consumer type
  3. Add "Pages API" and "Video" products
  4. Generate a long-lived Page Access Token (valid ~60 days)
  5. Fill in fb_config.json with your page_id and access_token
  6. pip install requests

FB Reels API flow (3 steps):
  Step 1 – Initialize upload session  → get upload_url + video_id
  Step 2 – Binary upload to upload_url
  Step 3 – Publish with caption
"""

import argparse
import json
import sys
from pathlib import Path

try:
    import requests
except ImportError:
    sys.exit("❌ Run: pip install requests")

UPLOAD_DIR = Path(__file__).resolve().parent
CONFIG_F   = UPLOAD_DIR / "fb_config.json"
AFFILIATE_F = UPLOAD_DIR / "affiliate.json"
QUEUE_DIR  = Path(__file__).resolve().parent.parent / "gate" / "queue"

GRAPH_API  = "https://graph.facebook.com/v19.0"


def load_config() -> dict:
    if not CONFIG_F.exists():
        sys.exit(
            f"❌ fb_config.json not found at {CONFIG_F}\n"
            "   Create it with your page_id and access_token.\n"
            "   See pipeline/upload/fb_config.example.json for format."
        )
    with open(CONFIG_F, encoding="utf-8") as f:
        return json.load(f)


def build_caption(queue_data: dict, affiliates: dict) -> str:
    desc_obj = queue_data.get("description", {})
    question = desc_obj.get("question", "")
    hashtags = " ".join(desc_obj.get("hashtags", []))

    keys = queue_data.get("affiliate_keys", [])
    catalog = affiliates.get("catalog", {})
    lines = []
    for k in keys:
        item = catalog.get(k)
        if item and item.get("url") and not item["url"].startswith("YOUR_"):
            lines.append(f"{item['short_cta']}: {item['url']}")
    aff_block = "\n".join(lines)

    parts = [p for p in [question, aff_block, hashtags] if p]
    return "\n\n".join(parts)


def upload_reel(page_id: str, token: str, video_path: Path, caption: str) -> str:
    """3-step Facebook Reels upload. Returns published video ID."""

    # Step 1: Initialize
    print("  Step 1/3 – Initializing upload session…")
    r = requests.post(
        f"{GRAPH_API}/{page_id}/video_reels",
        data={
            "upload_phase": "start",
            "access_token": token,
        }
    )
    r.raise_for_status()
    data      = r.json()
    upload_url = data["upload_url"]
    video_id   = data["video_id"]
    print(f"           video_id = {video_id}")

    # Step 2: Binary upload
    print("  Step 2/3 – Uploading binary…")
    with open(video_path, "rb") as fh:
        video_bytes = fh.read()

    r = requests.post(
        upload_url,
        headers={
            "Authorization":  f"OAuth {token}",
            "offset":         "0",
            "file_size":      str(len(video_bytes)),
        },
        data=video_bytes,
    )
    r.raise_for_status()
    print(f"           Upload status: {r.json()}")

    # Step 3: Publish
    print("  Step 3/3 – Publishing Reel…")
    r = requests.post(
        f"{GRAPH_API}/{page_id}/video_reels",
        data={
            "upload_phase":   "finish",
            "video_id":       video_id,
            "access_token":   token,
            "video_state":    "PUBLISHED",
            "description":    caption,
        }
    )
    r.raise_for_status()
    print(f"✅ FB Reel published → https://facebook.com/reel/{video_id}")
    return video_id


def main():
    parser = argparse.ArgumentParser(description="Upload a Pocket Rules Short to Facebook Reels")
    parser.add_argument("--slug",  required=True)
    parser.add_argument("--video", required=True)
    args = parser.parse_args()

    video_path = Path(args.video)
    if not video_path.exists():
        sys.exit(f"❌ Video not found: {video_path}")

    queue_file = QUEUE_DIR / f"{args.slug}.json"
    if not queue_file.exists():
        sys.exit(f"❌ Queue file not found: {queue_file}")

    with open(queue_file, encoding="utf-8") as f:
        queue_data = json.load(f)
    with open(AFFILIATE_F, encoding="utf-8") as f:
        affiliates = json.load(f)

    cfg     = load_config()
    page_id = cfg["page_id"]
    token   = cfg["access_token"]
    caption = build_caption(queue_data, affiliates)

    print(f"\n📘  Slug   : {args.slug}")
    print(f"    Page   : {page_id}")
    print(f"    Video  : {video_path}\n")

    upload_reel(page_id, token, video_path, caption)
    print("\n🎯  Done!")


if __name__ == "__main__":
    main()
