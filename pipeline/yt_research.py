#!/usr/bin/env python3
"""Pocket Rules — YouTube Studio Analytics + Outlier Research tool.

Connects to official Google APIs BEFORE sourcing to analyze:
  1. Your channel's own Shorts stats & 0%-100% audience retention curves
     (pinpoints exact drop-off seconds like 12-14s via YouTube Analytics API v2).
  2. Competitor & niche Shorts outliers (2x-100x channel median) grouped by
     duration tier and title framework via YouTube Data API v3.

Writes: data/research_brief.json

Credentials (kept in .secrets/, gitignored):
  - Full mode (own analytics + outliers): .secrets/client_secret.json (OAuth Desktop JSON)
  - Outliers-only mode:                   .secrets/yt_api_key.txt or env YOUTUBE_API_KEY

Usage:
  python pipeline/yt_research.py --auth           # one-time Google OAuth login
  python pipeline/yt_research.py                  # full analytics + outliers report
  python pipeline/yt_research.py --outliers-only  # public competitor outliers only
  python pipeline/yt_research.py --channel-only   # your channel retention curves only
"""
import argparse
import datetime as dt
import http.server
import json
import os
import re
import statistics
import sys
import threading
import time
import urllib.parse
import webbrowser
from pathlib import Path

import requests

ROOT = Path(__file__).resolve().parent.parent
SECRETS = ROOT / ".secrets"
CLIENT_SECRET = SECRETS / "client_secret.json"
TOKEN_FILE = SECRETS / "yt_token.json"
API_KEY_FILE = SECRETS / "yt_api_key.txt"
COMPETITORS_FILE = ROOT / "data" / "competitors.json"
OUT_FILE = ROOT / "data" / "research_brief.json"

SCOPES = [
    "https://www.googleapis.com/auth/youtube.readonly",
    "https://www.googleapis.com/auth/yt-analytics.readonly",
]
YT_DATA = "https://www.googleapis.com/youtube/v3"
YT_ANALYTICS = "https://youtubeanalytics.googleapis.com/v2/reports"
OAUTH_AUTH = "https://accounts.google.com/o/oauth2/v2/auth"
OAUTH_TOKEN = "https://oauth2.googleapis.com/token"


def load_api_key() -> str | None:
    if os.environ.get("YOUTUBE_API_KEY"):
        return os.environ["YOUTUBE_API_KEY"].strip()
    if API_KEY_FILE.exists():
        return API_KEY_FILE.read_text(encoding="utf-8").strip() or None
    return None


def load_client_cfg(path: Path) -> dict:
    if not path.exists():
        raise SystemExit(
            f"Missing OAuth client secret at: {path}\n"
            "Setup:\n"
            "  1. Google Cloud Console -> Enable 'YouTube Data API v3' & 'YouTube Analytics API'\n"
            "  2. OAuth consent screen (External, add yourself as Test User)\n"
            "  3. Create Credentials -> OAuth Client ID -> Desktop app -> Download JSON\n"
            f"  4. Save it to: {path}\n"
            "  5. Run: python pipeline/yt_research.py --auth"
        )
    raw = json.loads(path.read_text(encoding="utf-8"))
    cfg = raw.get("installed") or raw.get("web")
    if not cfg:
        raise SystemExit(f"Invalid OAuth JSON format in {path}")
    return cfg


def oauth_authorize(client_path: Path) -> dict:
    cfg = load_client_cfg(client_path)
    code_holder = {"code": None, "error": None}
    done = threading.Event()

    class Handler(http.server.BaseHTTPRequestHandler):
        def do_GET(self):
            q = urllib.parse.parse_qs(urllib.parse.urlparse(self.path).query)
            code_holder["code"] = (q.get("code") or [None])[0]
            code_holder["error"] = (q.get("error") or [None])[0]
            self.send_response(200)
            self.send_header("Content-Type", "text/html; charset=utf-8")
            self.end_headers()
            msg = "Pocket Rules OAuth connected. You may close this tab." if code_holder["code"] else "Auth cancelled."
            self.wfile.write(f"<h2>{msg}</h2>".encode("utf-8"))
            done.set()

        def log_message(self, *_):
            pass

    srv = http.server.HTTPServer(("127.0.0.1", 0), Handler)
    port = srv.server_address[1]
    redirect_uri = f"http://127.0.0.1:{port}"
    threading.Thread(target=srv.handle_request, daemon=True).start()

    params = urllib.parse.urlencode({
        "client_id": cfg["client_id"],
        "redirect_uri": redirect_uri,
        "response_type": "code",
        "scope": " ".join(SCOPES),
        "access_type": "offline",
        "prompt": "consent",
    })
    url = f"{OAUTH_AUTH}?{params}"
    print("Opening browser for Google OAuth consent...")
    webbrowser.open(url)
    print(f"If browser didn't open, visit:\n{url}\n")
    done.wait(timeout=180)
    srv.server_close()

    if code_holder["error"] or not code_holder["code"]:
        raise SystemExit(f"OAuth failed: {code_holder['error'] or 'timeout'}")

    resp = requests.post(OAUTH_TOKEN, data={
        "code": code_holder["code"],
        "client_id": cfg["client_id"],
        "client_secret": cfg["client_secret"],
        "redirect_uri": redirect_uri,
        "grant_type": "authorization_code",
    }, timeout=20)
    resp.raise_for_status()
    tok = resp.json()
    tok["expires_at"] = time.time() + tok.get("expires_in", 3600) - 60
    SECRETS.mkdir(parents=True, exist_ok=True)
    TOKEN_FILE.write_text(json.dumps(tok, indent=2), encoding="utf-8")
    print(f"Saved OAuth token to {TOKEN_FILE}")
    return tok


def get_access_token(client_path: Path) -> str:
    if not TOKEN_FILE.exists():
        return oauth_authorize(client_path)["access_token"]
    tok = json.loads(TOKEN_FILE.read_text(encoding="utf-8"))
    if time.time() < tok.get("expires_at", 0) and tok.get("access_token"):
        return tok["access_token"]
    if not tok.get("refresh_token"):
        return oauth_authorize(client_path)["access_token"]
    cfg = load_client_cfg(client_path)
    resp = requests.post(OAUTH_TOKEN, data={
        "client_id": cfg["client_id"],
        "client_secret": cfg["client_secret"],
        "refresh_token": tok["refresh_token"],
        "grant_type": "refresh_token",
    }, timeout=20)
    if resp.status_code != 200:
        return oauth_authorize(client_path)["access_token"]
    upd = resp.json()
    tok["access_token"] = upd["access_token"]
    tok["expires_at"] = time.time() + upd.get("expires_in", 3600) - 60
    TOKEN_FILE.write_text(json.dumps(tok, indent=2), encoding="utf-8")
    return tok["access_token"]


def api_get(url: str, params: dict, token: str | None = None, api_key: str | None = None) -> dict:
    headers = {}
    p = dict(params)
    if token:
        headers["Authorization"] = f"Bearer {token}"
    elif api_key:
        p["key"] = api_key
    else:
        raise RuntimeError("No OAuth token or API key provided")
    r = requests.get(url, params=p, headers=headers, timeout=25)
    if r.status_code >= 400:
        raise RuntimeError(f"GET {url} -> {r.status_code}: {r.text[:300]}")
    return r.json()


def parse_iso_duration(iso: str) -> int:
    m = re.match(r"PT(?:(\d+)H)?(?:(\d+)M)?(?:(\d+)S)?", iso or "")
    if not m:
        return 0
    return int(m.group(1) or 0) * 3600 + int(m.group(2) or 0) * 60 + int(m.group(3) or 0)


def classify_title(title: str) -> list[str]:
    tags = []
    t = title.strip()
    if re.search(r"\bthe\b.+\b(effect|rule|trap|law|paradox|bias)\b", t, re.I):
        tags.append("named_effect")
    if re.search(r"\b(vs\.?|versus)\b", t, re.I):
        tags.append("contrast")
    if re.search(r"^(why|don't|never|stop|how)\b", t, re.I) or re.search(r"\b(not|instead of)\b", t, re.I):
        tags.append("counterintuitive_or_rule")
    if re.search(r"(\$\d|\d+%|\b\d+\s*(seconds?|days?|years?|million|hours?))", t, re.I):
        tags.append("real_numbers")
    return tags or ["story_general"]


def duration_tier(sec: int) -> str:
    if sec <= 15:
        return "micro_dose_6_15s"
    if sec <= 50:
        return "single_concept_25_45s"
    return "extended_60s_plus"


def fetch_channel_analytics(token: str, max_videos: int = 20) -> dict:
    ch_res = api_get(f"{YT_DATA}/channels", {
        "part": "snippet,statistics,contentDetails",
        "mine": "true",
    }, token=token)
    items = ch_res.get("items") or []
    if not items:
        return {"error": "No channel found for authenticated account"}
    ch = items[0]
    uploads_pl = ch["contentDetails"]["relatedPlaylists"]["uploads"]

    pl_res = api_get(f"{YT_DATA}/playlistItems", {
        "part": "contentDetails",
        "playlistId": uploads_pl,
        "maxResults": min(50, max_videos),
    }, token=token)
    vids = [it["contentDetails"]["videoId"] for it in pl_res.get("items", [])]
    if not vids:
        return {"channel": ch["snippet"]["title"], "videos": []}

    v_res = api_get(f"{YT_DATA}/videos", {
        "part": "snippet,contentDetails,statistics",
        "id": ",".join(vids),
    }, token=token)

    end_d = dt.date.today().isoformat()
    start_d = (dt.date.today() - dt.timedelta(days=90)).isoformat()
    ana_res = api_get(YT_ANALYTICS, {
        "ids": "channel==MINE",
        "startDate": start_d,
        "endDate": end_d,
        "dimensions": "video",
        "metrics": "views,estimatedMinutesWatched,averageViewDuration,averageViewPercentage,subscribersGained,likes,comments",
        "sort": "-views",
        "maxResults": 50,
    }, token=token)
    col_names = [c["name"] for c in ana_res.get("columnHeaders", [])]
    ana_map = {row[0]: dict(zip(col_names, row)) for row in ana_res.get("rows", [])}

    out_videos = []
    for v in v_res.get("items", []):
        vid = v["id"]
        dur = parse_iso_duration(v["contentDetails"].get("duration", ""))
        stats = v.get("statistics", {})
        a = ana_map.get(vid, {})

        # Pull 0.01..1.00 retention curve for Shorts/recent videos
        drops = []
        hook_3s_hold = None
        if dur > 0:
            try:
                ret = api_get(YT_ANALYTICS, {
                    "ids": "channel==MINE",
                    "startDate": start_d,
                    "endDate": end_d,
                    "dimensions": "elapsedVideoTimeRatio",
                    "metrics": "audienceWatchRatio,relativeRetentionPerformance",
                    "filters": f"video=={vid}",
                    "sort": "elapsedVideoTimeRatio",
                }, token=token)
                rows = ret.get("rows", [])
                if len(rows) >= 5:
                    # Find ~3s retention hold
                    target_r = min(1.0, 3.0 / dur)
                    nearest = min(rows, key=lambda r: abs(r[0] - target_r))
                    hook_3s_hold = round(float(nearest[1]) * 100, 1)
                    # Find steepest drops between consecutive bins
                    step_drops = []
                    for k in range(1, len(rows)):
                        t0, w0 = rows[k - 1][0] * dur, rows[k - 1][1]
                        t1, w1 = rows[k][0] * dur, rows[k][1]
                        delta = (w1 - w0) * 100.0
                        if delta < -2.0:
                            step_drops.append({
                                "from_sec": round(t0, 1),
                                "to_sec": round(t1, 1),
                                "drop_pct": round(delta, 1),
                                "remaining_pct": round(w1 * 100, 1),
                            })
                    step_drops.sort(key=lambda d: d["drop_pct"])
                    drops = step_drops[:3]
            except Exception:
                pass

        out_videos.append({
            "video_id": vid,
            "title": v["snippet"]["title"],
            "published_at": v["snippet"]["publishedAt"],
            "duration_sec": dur,
            "duration_tier": duration_tier(dur),
            "views": int(stats.get("viewCount", a.get("views", 0))),
            "avg_view_duration_sec": a.get("averageViewDuration"),
            "avg_view_pct": a.get("averageViewPercentage"),
            "hook_3s_hold_pct": hook_3s_hold,
            "subs_gained": a.get("subscribersGained", 0),
            "steepest_retention_drops": drops,
        })

    return {
        "channel_title": ch["snippet"]["title"],
        "subscribers": int(ch["statistics"].get("subscriberCount", 0)),
        "total_views": int(ch["statistics"].get("viewCount", 0)),
        "videos": out_videos,
    }


def fetch_competitor_outliers_raw(cfg: dict, token: str | None, api_key: str | None) -> tuple[list[dict], list[dict]]:
    min_mult = float(cfg.get("min_outlier_multiplier", 2.0))
    max_sec = int(cfg.get("max_duration_seconds", cfg.get("max_shorts_seconds", 90)))
    per_ch = int(cfg.get("max_videos_per_channel", cfg.get("videos_per_channel", 50)))

    handles = list(cfg.get("channel_handles", []))
    for item in cfg.get("channels", []):
        h = (item.get("handle") if isinstance(item, dict) else item) or ""
        if h and h not in handles:
            handles.append(h)

    outliers = []
    channels_scanned = []

    for handle in handles:
        try:
            c_res = api_get(f"{YT_DATA}/channels", {
                "part": "snippet,statistics,contentDetails",
                "forHandle": handle.lstrip("@"),
            }, token=token, api_key=api_key)
            c_items = c_res.get("items") or []
            if not c_items:
                channels_scanned.append({"handle": handle, "error": "Handle not found"})
                continue
            ch = c_items[0]
            ch_snip = ch.get("snippet", {})
            ch_stat = ch.get("statistics", {})
            subs = max(1, int(ch_stat.get("subscriberCount", 0)))
            tot_views = int(ch_stat.get("viewCount", 0))
            tot_vids = int(ch_stat.get("videoCount", 0))
            uploads_pl = ch["contentDetails"]["relatedPlaylists"]["uploads"]

            vids = []
            next_page = None
            while len(vids) < min(60, per_ch):
                pl_params = {"part": "contentDetails", "playlistId": uploads_pl, "maxResults": min(50, min(60, per_ch) - len(vids))}
                if next_page:
                    pl_params["pageToken"] = next_page
                pl_res = api_get(f"{YT_DATA}/playlistItems", pl_params, token=token, api_key=api_key)
                vids.extend(it["contentDetails"]["videoId"] for it in pl_res.get("items", []))
                next_page = pl_res.get("nextPageToken")
                if not next_page:
                    break
            if not vids:
                continue

            v_items = []
            for start in range(0, len(vids), 50):
                vr = api_get(f"{YT_DATA}/videos", {
                    "part": "snippet,contentDetails,statistics",
                    "id": ",".join(vids[start:start + 50]),
                }, token=token, api_key=api_key)
                v_items.extend(vr.get("items", []))

            shorts = []
            for v in v_items:
                dur = parse_iso_duration(v["contentDetails"].get("duration", ""))
                if 0 < dur <= max_sec:
                    st = v.get("statistics", {})
                    views = int(st.get("viewCount", 0))
                    likes = int(st.get("likeCount", 0))
                    comments = int(st.get("commentCount", 0))
                    shorts.append((v, dur, views, likes, comments))
            if not shorts:
                channels_scanned.append({"handle": handle, "title": ch_snip.get("title"), "error": "0 shorts found"})
                continue

            med = max(1, statistics.median(s[2] for s in shorts))
            avg_views = int(statistics.mean(s[2] for s in shorts))
            avg_v2s = round(statistics.mean(s[2] / subs for s in shorts), 2)
            all_rows = []
            for v, dur, views, likes, comments in shorts:
                mult = views / med
                v2s = views / subs
                title = v["snippet"]["title"]
                row = {
                    "channel": handle,
                    "channel_subs": subs,
                    "video_id": v["id"],
                    "url": f"https://www.youtube.com/shorts/{v['id']}",
                    "title": title,
                    "published_at": v["snippet"].get("publishedAt"),
                    "duration_sec": dur,
                    "duration_tier": duration_tier(dur),
                    "views": views,
                    "likes": likes,
                    "comments": comments,
                    "like_rate_pct": round((likes / max(1, views)) * 100, 2),
                    "views_to_subs": round(v2s, 2),
                    "channel_median_views": int(med),
                    "outlier_score": round(mult, 2),
                    "title_patterns": classify_title(title),
                }
                all_rows.append(row)
                if mult >= min_mult or v2s >= 5.0:
                    outliers.append(row)

            all_rows.sort(key=lambda r: r["views"], reverse=True)
            channels_scanned.append({
                "handle": handle,
                "channel_id": ch["id"],
                "title": ch_snip.get("title"),
                "country": ch_snip.get("country"),
                "joined": (ch_snip.get("publishedAt") or "")[:10],
                "subscribers": int(ch_stat.get("subscriberCount", 0)),
                "total_views": tot_views,
                "total_videos": tot_vids,
                "shorts_checked": len(shorts),
                "median_short_views": int(med),
                "avg_short_views": avg_views,
                "avg_views_to_subs": avg_v2s,
                "top_3_shorts": [{"title": r["title"], "url": r["url"], "views": r["views"], "likes": r["likes"], "dur": r["duration_sec"], "v2s": r["views_to_subs"]} for r in all_rows[:3]],
                "bottom_3_shorts": [{"title": r["title"], "views": r["views"], "dur": r["duration_sec"]} for r in all_rows[-3:]],
            })
        except Exception as ex:
            channels_scanned.append({"handle": handle, "error": str(ex)[:160]})

    outliers.sort(key=lambda x: (x["views_to_subs"], x["outlier_score"]), reverse=True)
    return outliers, channels_scanned


def fetch_search_outliers(cfg: dict, token: str | None, api_key: str | None) -> list[dict]:
    max_sec = int(cfg.get("max_shorts_seconds", 90))
    found = []
    for q in cfg.get("search_queries", []):
        try:
            s_res = api_get(f"{YT_DATA}/search", {
                "part": "snippet", "q": q, "type": "video", "videoDuration": "short",
                "order": "viewCount", "maxResults": 10,
            }, token=token, api_key=api_key)
            vids = [it["id"]["videoId"] for it in s_res.get("items", []) if it.get("id", {}).get("videoId")]
            if not vids:
                continue
            v_res = api_get(f"{YT_DATA}/videos", {
                "part": "snippet,contentDetails,statistics", "id": ",".join(vids),
            }, token=token, api_key=api_key)
            for v in v_res.get("items", []):
                dur = parse_iso_duration(v["contentDetails"].get("duration", ""))
                if 0 < dur <= max_sec:
                    views = int(v.get("statistics", {}).get("viewCount", 0))
                    title = v["snippet"]["title"]
                    found.append({
                        "query": q, "channel": v["snippet"]["channelTitle"], "video_id": v["id"],
                        "url": f"https://www.youtube.com/watch?v={v['id']}", "title": title,
                        "duration_sec": dur, "duration_tier": duration_tier(dur),
                        "views": views, "title_patterns": classify_title(title),
                    })
        except Exception:
            pass
    found.sort(key=lambda x: x["views"], reverse=True)
    return found[:15]


def summarize_outliers(outliers: list[dict], channels_scanned: list[dict], search_hits: list[dict]) -> dict:
    tier_counts = {}
    pattern_counts = {}
    for o in outliers[:30]:
        tier_counts[o["duration_tier"]] = tier_counts.get(o["duration_tier"], 0) + 1
        for p in o["title_patterns"]:
            pattern_counts[p] = pattern_counts.get(p, 0) + 1

    return {
        "channels_scanned": channels_scanned,
        "outlier_count": len(outliers),
        "top_outliers": outliers[:25],
        "search_top_shorts": search_hits,
        "winning_duration_tiers": dict(sorted(tier_counts.items(), key=lambda x: -x[1])),
        "winning_title_patterns": dict(sorted(pattern_counts.items(), key=lambda x: -x[1])),
    }


def main() -> int:
    ap = argparse.ArgumentParser(description="Pocket Rules YouTube Analytics & Outlier Researcher")
    ap.add_argument("--auth", action="store_true", help="Run interactive Google OAuth login and exit")
    ap.add_argument("--channel-only", action="store_true", help="Analyze only your own channel & retention")
    ap.add_argument("--outliers-only", action="store_true", help="Scan only public competitor Shorts outliers")
    ap.add_argument("--search", action="store_true", help="Also run YouTube search_queries (100 quota units/query)")
    ap.add_argument("--client-secret", type=Path, default=CLIENT_SECRET)
    args = ap.parse_args()

    if args.auth:
        oauth_authorize(args.client_secret)
        return 0

    token = None
    api_key = load_api_key()
    if not args.outliers_only:
        token = get_access_token(args.client_secret)
    elif not api_key and TOKEN_FILE.exists():
        token = get_access_token(args.client_secret)

    brief = {"generated_at": dt.datetime.now(dt.timezone.utc).isoformat()}

    if not args.outliers_only:
        print("Fetching your channel analytics & retention curves...")
        brief["my_channel"] = fetch_channel_analytics(token)

    if not args.channel_only:
        if not token and not api_key:
            raise SystemExit("Need either OAuth (.secrets/client_secret.json) or YOUTUBE_API_KEY / .secrets/yt_api_key.txt")
        comp_cfg = json.loads(COMPETITORS_FILE.read_text(encoding="utf-8"))
        print("Scanning competitor Shorts for outliers...")
        cr_raw = fetch_competitor_outliers_raw(comp_cfg, token, api_key)
        search_hits = fetch_search_outliers(comp_cfg, token, api_key) if args.search else []
        brief["competitor_research"] = summarize_outliers(cr_raw[0], cr_raw[1], search_hits)

    OUT_FILE.parent.mkdir(parents=True, exist_ok=True)
    OUT_FILE.write_text(json.dumps(brief, indent=2), encoding="utf-8")
    print(f"\nSaved brief -> {OUT_FILE}")

    if "my_channel" in brief and "videos" in brief["my_channel"]:
        mc = brief["my_channel"]
        print(f"\nChannel: {mc.get('channel_title')} ({mc.get('subscribers')} subs)")
        for v in mc["videos"][:5]:
            drops = ", ".join(f"{d['from_sec']}-{d['to_sec']}s ({d['drop_pct']}%)" for d in v["steepest_retention_drops"]) or "pending/no curve yet"
            print(f"  - {v['title'][:42]:42s} | {v['views']:6d} views | avg {v['avg_view_pct']}% | drops: {drops}")

    if "competitor_research" in brief:
        cr = brief["competitor_research"]
        print(f"\nOutliers found (>=2x baseline): {cr['outlier_count']}")
        print(f"Winning tiers:    {cr['winning_duration_tiers']}")
        print(f"Winning patterns: {cr['winning_title_patterns']}")
        for o in cr["top_outliers"][:8]:
            print(f"  - [{o['outlier_score']:5.1f}x] {o['channel']:15s} ({o['duration_sec']:2d}s) {o['title'][:52]}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
