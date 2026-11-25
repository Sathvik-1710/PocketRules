#!/usr/bin/env python3
"""
One-off / reusable helper to inject matched affiliate links into the 5 existing Pocket Rules Shorts
and post matching comments on the public ones.
"""

import json
from pathlib import Path
from google.oauth2.credentials import Credentials
from googleapiclient.discovery import build

UPLOAD_DIR  = Path(__file__).resolve().parent
TOKEN_F     = UPLOAD_DIR / "token.json"
AFFILIATE_F = UPLOAD_DIR / "affiliate.json"

# Explicit, topic-matched mapping (skipping test duplicate THp761VXvE4)
VIDEO_MAP = {
    "gZ4c_lAlEoo": "book_predictably_irrational",  # She "Saved" $300 on Black Friday
    "3bWg7C3PXKY": "book_psychology_of_money",     # $5,000/Hr Rule
    "WnY6B4akqNk": "book_thinking_fast_slow",      # Why "I Want More Money" Keeps You Broke
    "CUnqKmywnlQ": "book_psychology_of_money",     # Patience Feels Like Losing
    "1oEU5Z884K0": "book_predictably_irrational",  # The $47 Countdown Timer Trick
}


def main():
    creds = Credentials.from_authorized_user_file(str(TOKEN_F))
    yt = build("youtube", "v3", credentials=creds)

    with open(AFFILIATE_F, encoding="utf-8") as f:
        aff = json.load(f)
    catalog = aff["catalog"]
    disclosure = aff.get("disclosure", "")

    resp = yt.videos().list(
        part="snippet,status",
        id=",".join(VIDEO_MAP.keys()),
    ).execute()

    for item in resp.get("items", []):
        vid = item["id"]
        snippet = item["snippet"]
        status = item["status"]["privacyStatus"]
        key = VIDEO_MAP[vid]
        book = catalog[key]
        line = f"{book['short_cta']}: {book['url']}"

        desc = snippet.get("description", "")
        if book["url"] in desc:
            print(f"⏭  {vid} already has {key} in description.")
        else:
            block = f"{line}\n{disclosure}".strip()
            snippet["description"] = f"{desc.rstrip()}\n\n{block}".strip() if desc.strip() else block
            yt.videos().update(
                part="snippet",
                body={
                    "id": vid,
                    "snippet": {
                        "title": snippet["title"],
                        "description": snippet["description"],
                        "categoryId": snippet.get("categoryId", "27"),
                        **({"tags": snippet["tags"]} if "tags" in snippet else {}),
                        **({"defaultLanguage": snippet["defaultLanguage"]} if "defaultLanguage" in snippet else {}),
                    },
                },
            ).execute()
            print(f"✅ Updated description: {vid} ({snippet['title'][:45]}…) → {key}")

        if status == "public":
            yt.commentThreads().insert(
                part="snippet",
                body={
                    "snippet": {
                        "videoId": vid,
                        "topLevelComment": {"snippet": {"textOriginal": line}},
                    }
                },
            ).execute()
            print(f"   💬 Posted comment on public video {vid}")


if __name__ == "__main__":
    main()
