#!/usr/bin/env python3
"""
Pocket Rules – YouTube Upload + Topic-Matched Affiliate Injection + Comment
===========================================================================
Usage:
  1) Upload new Short (private by default):
     python pipeline/upload/yt_upload.py --slug black_friday_price_lie --video renders/black_friday_price_lie.mp4

  2) Post affiliate comment after video goes Public/Unlisted:
     python pipeline/upload/yt_upload.py --comment-only --video-id THp761VXvE4 --slug black_friday_price_lie
"""

import argparse
import json
import sys
from pathlib import Path

try:
    from google.oauth2.credentials import Credentials
    from google_auth_oauthlib.flow import InstalledAppFlow
    from google.auth.transport.requests import Request
    from googleapiclient.discovery import build
    from googleapiclient.errors import HttpError
    from googleapiclient.http import MediaFileUpload
except ImportError:
    sys.exit(
        "❌ Missing packages. Run:\n"
        "   pip install google-api-python-client google-auth-oauthlib google-auth-httplib2"
    )

ROOT        = Path(__file__).resolve().parent.parent.parent
QUEUE_DIR   = ROOT / "pipeline" / "gate" / "queue"
UPLOAD_DIR  = Path(__file__).resolve().parent
AFFILIATE_F = UPLOAD_DIR / "affiliate.json"
CLIENT_SEC  = UPLOAD_DIR / "client_secret.json"
TOKEN_F     = UPLOAD_DIR / "token.json"

SCOPES = [
    "https://www.googleapis.com/auth/youtube.upload",
    "https://www.googleapis.com/auth/youtube.force-ssl",
]


def get_credentials():
    creds = None
    if TOKEN_F.exists():
        creds = Credentials.from_authorized_user_file(str(TOKEN_F), SCOPES)
    if not creds or not creds.valid:
        if creds and creds.expired and creds.refresh_token:
            creds.refresh(Request())
        else:
            if not CLIENT_SEC.exists():
                sys.exit(
                    f"❌ client_secret.json not found at {CLIENT_SEC}\n"
                    "   Download it from Google Cloud Console → APIs & Services → Credentials"
                )
            flow = InstalledAppFlow.from_client_secrets_file(str(CLIENT_SEC), SCOPES)
            creds = flow.run_local_server(port=0)
        with open(TOKEN_F, "w", encoding="utf-8") as f:
            f.write(creds.to_json())
    return creds


def get_matched_affiliates(queue_data: dict, affiliates: dict) -> list:
    """Return only affiliate items explicitly matched to this episode (never forced)."""
    keys = queue_data.get("affiliate_keys", [])
    catalog = affiliates.get("catalog", {})
    matched = []
    for k in keys:
        item = catalog.get(k)
        if not item:
            continue
        url = item.get("url", "")
        if not url or url.startswith("YOUR_"):
            # Skip unconfigured placeholders instead of posting broken links
            continue
        matched.append(item)
    return matched


def build_description(queue_data: dict, affiliates: dict) -> str:
    desc_obj = queue_data.get("description", {})
    question = desc_obj.get("question", "")
    label    = desc_obj.get("label", "")
    hashtags = " ".join(desc_obj.get("hashtags", []))

    matched = get_matched_affiliates(queue_data, affiliates)
    aff_block = ""
    if matched:
        lines = [f"{item['short_cta']}: {item['url']}" for item in matched]
        disclosure = affiliates.get("disclosure", "")
        if disclosure:
            lines.append(disclosure)
        aff_block = "\n".join(lines)

    parts = [p for p in [question, label, aff_block, hashtags] if p]
    return "\n\n".join(parts)


def build_comment(queue_data: dict, affiliates: dict) -> str:
    matched = get_matched_affiliates(queue_data, affiliates)
    if not matched:
        return ""
    lines = [f"{item['short_cta']}: {item['url']}" for item in matched]
    return "\n".join(lines)


def build_yt_title(queue_data: dict) -> str:
    upload_meta = queue_data.get("upload", {})
    if upload_meta.get("yt_title"):
        return upload_meta["yt_title"]
    hook = queue_data.get("hook_title", queue_data.get("title", "Untitled"))
    return f"{hook} #shorts #moneyrules"


def build_tags(queue_data: dict) -> list:
    upload_meta = queue_data.get("upload", {})
    if upload_meta.get("tags"):
        return upload_meta["tags"]
    desc_obj = queue_data.get("description", {})
    return [h.lstrip("#") for h in desc_obj.get("hashtags", [])]


def upload_video(youtube, video_path: Path, title: str, description: str, tags: list, privacy: str) -> str:
    body = {
        "snippet": {
            "title":           title,
            "description":     description,
            "tags":            tags,
            "categoryId":      "27",
            "defaultLanguage": "en",
        },
        "status": {
            "privacyStatus":           privacy,
            "selfDeclaredMadeForKids": False,
        },
    }

    media = MediaFileUpload(str(video_path), chunksize=-1, resumable=True, mimetype="video/mp4")
    request = youtube.videos().insert(part=",".join(body.keys()), body=body, media_body=media)

    response = None
    while response is None:
        status, response = request.next_chunk()
        if status:
            pct = int(status.progress() * 100)
            print(f"\r  ⬆  Uploading… {pct}%", end="", flush=True)

    print()
    video_id = response["id"]
    print(f"✅ Uploaded ({privacy}) → https://youtube.com/shorts/{video_id}")
    return video_id


def post_comment(youtube, video_id: str, comment_text: str, slug: str) -> None:
    if not comment_text.strip():
        print("ℹ  No ready/matched affiliate comment for this episode — skipping comment.")
        return

    try:
        response = youtube.commentThreads().insert(
            part="snippet",
            body={
                "snippet": {
                    "videoId": video_id,
                    "topLevelComment": {"snippet": {"textOriginal": comment_text}},
                }
            },
        ).execute()
        comment_id = response["snippet"]["topLevelComment"]["id"]
        print(f"✅ Comment posted → {comment_id} (pin it in YouTube Studio if desired)")
    except HttpError as e:
        if e.resp.status == 403:
            print("⚠  Skipped comment: YouTube blocks API comments while a video is Private/Scheduled.")
            print(f"   Run this once the Short is Public/Unlisted:")
            print(f"   python pipeline/upload/yt_upload.py --comment-only --video-id {video_id} --slug {slug}")
        else:
            raise


def main():
    parser = argparse.ArgumentParser(description="Upload a Pocket Rules Short to YouTube")
    parser.add_argument("--slug",         required=True, help="Episode slug (queue/<slug>.json)")
    parser.add_argument("--video",        help="Path to rendered .mp4 (required unless --comment-only)")
    parser.add_argument("--privacy",      default="private", choices=["private", "unlisted", "public"])
    parser.add_argument("--comment-only", action="store_true", help="Only post comment on an existing video")
    parser.add_argument("--video-id",     help="Existing YouTube video ID (for --comment-only)")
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

    creds   = get_credentials()
    youtube = build("youtube", "v3", credentials=creds)

    comment_text = build_comment(queue_data, affiliates)

    if args.comment_only:
        if not args.video_id:
            sys.exit("❌ --video-id is required with --comment-only")
        post_comment(youtube, args.video_id, comment_text, args.slug)
        return

    if not args.video:
        sys.exit("❌ --video is required when uploading")

    video_path = Path(args.video)
    if not video_path.exists():
        sys.exit(f"❌ Video not found: {video_path}")

    title       = build_yt_title(queue_data)
    description = build_description(queue_data, affiliates)
    tags        = build_tags(queue_data)

    print(f"\n📺  Slug    : {args.slug}")
    print(f"    Title   : {title}")
    print(f"    Privacy : {args.privacy}")
    print(f"    Video   : {video_path}\n")

    video_id = upload_video(youtube, video_path, title, description, tags, args.privacy)
    if args.privacy == "private":
        print("ℹ  Video is Private — skipping API comment (YouTube only allows comments on Public/Unlisted videos).")
        if comment_text:
            print(f"   Once published, run: python pipeline/upload/yt_upload.py --comment-only --video-id {video_id} --slug {args.slug}")
    else:
        post_comment(youtube, video_id, comment_text, args.slug)

    print(f"\n🎯  Studio link: https://studio.youtube.com/video/{video_id}/edit")


if __name__ == "__main__":
    main()
