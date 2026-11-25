#!/usr/bin/env python3
"""
Pocket Rules – Instagram Reels Upload (skeleton — activate after IG Professional + FB Page link)
=================================================================================================
Note: Instagram Graph API requires a publicly reachable HTTPS `video_url` (unlike YT/FB binary upload).
For "Comment <KEYWORD> to get the link in DM", pair with ManyChat (free tier) or a Meta Messaging webhook.

Usage:
  python pipeline/upload/ig_upload.py --slug black_friday_price_lie --video-url https://your-host/black_friday_price_lie.mp4
"""

import argparse
import json
import sys
import time
from pathlib import Path

try:
    import requests
except ImportError:
    sys.exit("❌ Run: pip install requests")

UPLOAD_DIR  = Path(__file__).resolve().parent
CONFIG_F    = UPLOAD_DIR / "ig_config.json"
AFFILIATE_F = UPLOAD_DIR / "affiliate.json"
QUEUE_DIR   = Path(__file__).resolve().parent.parent / "gate" / "queue"

GRAPH_API = "https://graph.facebook.com/v19.0"


def load_config() -> dict:
    if not CONFIG_F.exists():
        sys.exit(
            f"❌ ig_config.json not found at {CONFIG_F}\n"
            "   Copy ig_config.example.json → ig_config.json and fill in ig_user_id and access_token."
        )
    with open(CONFIG_F, encoding="utf-8") as f:
        return json.load(f)


def build_caption(queue_data: dict, affiliates: dict, keyword: str = "RULE") -> str:
    desc_obj = queue_data.get("description", {})
    question = desc_obj.get("question", "")
    hashtags = " ".join(desc_obj.get("hashtags", []))

    keys = queue_data.get("affiliate_keys", [])
    catalog = affiliates.get("catalog", {})
    has_match = any(
        catalog.get(k) and catalog[k].get("url") and not catalog[k]["url"].startswith("YOUR_")
        for k in keys
    )

    # IG comments/captions don't allow clickable links — prompt keyword DM trigger instead
    cta = ""
    if has_match or keys:
        cta = f'💬 Comment "{keyword}" and I\'ll DM you the exact resource link.'

    parts = [p for p in [question, cta, hashtags] if p]
    return "\n\n".join(parts)


def upload_reel(ig_user_id: str, token: str, video_url: str, caption: str) -> str:
    print("  Step 1/3 – Creating IG Reels container…")
    r = requests.post(
        f"{GRAPH_API}/{ig_user_id}/media",
        data={
            "media_type":    "REELS",
            "video_url":     video_url,
            "caption":       caption,
            "share_to_feed": "true",
            "access_token":  token,
        },
        timeout=30,
    )
    r.raise_for_status()
    creation_id = r.json()["id"]
    print(f"           container_id = {creation_id}")

    print("  Step 2/3 – Waiting for IG video processing…")
    for _ in range(30):
        status_r = requests.get(
            f"{GRAPH_API}/{creation_id}",
            params={"fields": "status_code", "access_token": token},
            timeout=15,
        )
        status_r.raise_for_status()
        status = status_r.json().get("status_code")
        if status == "FINISHED":
            break
        if status == "ERROR":
            sys.exit(f"❌ Instagram processing failed: {status_r.json()}")
        time.sleep(5)
    else:
        sys.exit("❌ Timed out waiting for Instagram to process the Reel.")

    print("  Step 3/3 – Publishing IG Reel…")
    pub_r = requests.post(
        f"{GRAPH_API}/{ig_user_id}/media_publish",
        data={"creation_id": creation_id, "access_token": token},
        timeout=30,
    )
    pub_r.raise_for_status()
    media_id = pub_r.json()["id"]
    print(f"✅ IG Reel published → media_id={media_id}")
    return media_id


def main():
    parser = argparse.ArgumentParser(description="Upload a Pocket Rules Short to Instagram Reels")
    parser.add_argument("--slug",      required=True)
    parser.add_argument("--video-url", required=True, help="Public HTTPS URL to the rendered .mp4")
    parser.add_argument("--keyword",   default="RULE", help="Comment-to-DM trigger keyword")
    args = parser.parse_args()

    queue_file = QUEUE_DIR / f"{args.slug}.json"
    if not queue_file.exists():
        sys.exit(f"❌ Queue file not found: {queue_file}")

    with open(queue_file, encoding="utf-8") as f:
        queue_data = json.load(f)

    affiliates = {}
    if AFFILIATE_F.exists():
        with open(AFFILIATE_F, encoding="utf-8") as f:
            affiliates = json.load(f)

    cfg        = load_config()
    ig_user_id = cfg["ig_user_id"]
    token      = cfg["access_token"]
    caption    = build_caption(queue_data, affiliates, keyword=args.keyword)

    print(f"\n📸  Slug      : {args.slug}")
    print(f"    IG User   : {ig_user_id}")
    print(f"    Video URL : {args.video_url}\n")

    upload_reel(ig_user_id, token, args.video_url, caption)
    print("\n🎯  Done!")


if __name__ == "__main__":
    main()
