#!/usr/bin/env python3
"""
Pocket Rules – T11 Analytics: YouTube Collector (`pipeline/analytics/collect_youtube.py`)
==========================================================================================
Read-only collector for per-video YouTube Shorts analytics, official API retention
curves (elapsedVideoTimeRatio + audienceWatchRatio), and YouTube Data API v3
competitor outliers (>= 4 videos/channel, >= 2.0x median -> data/competitor_outliers.md).

Modes:
  --mock      (default) Use fixture JSON, no network.
  --dry-run   Print planned API URLs, send nothing.
  --live      Real API calls (reuses existing OAuth in .secrets/yt_token.json +
              .secrets/client_secret.json, or YOUTUBE_OAUTH_TOKEN env var).

Non-zero exit ONLY on fatal config errors (via common.load_config / load_published).
"""

from __future__ import annotations

import argparse
import json
import os
import statistics
import time
import urllib.parse
import urllib.request
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

from common import (
    DEFAULT_ANALYTICS_JSONL,
    DEFAULT_ANALYTICS_LATEST,
    DEFAULT_CONFIG_PATH,
    DEFAULT_FIXTURE_DIR,
    DEFAULT_LOG_DIR,
    DEFAULT_PUBLISHED_PATH,
    MOCK_ANALYTICS_JSONL,
    MOCK_ANALYTICS_LATEST,
    MOCK_OUTLIERS_MD,
    MOCK_PUBLISHED_PATH,
    ROOT,
    http_get_json,
    is_too_new,
    load_config,
    load_published,
    log_msg,
    make_metric_row,
    make_null_row,
    parse_api_error,
    save_jsonl_and_latest,
)

SECRETS_DIR = ROOT / ".secrets"
YT_TOKEN_JSON = SECRETS_DIR / "yt_token.json"
YT_CLIENT_SECRET = SECRETS_DIR / "client_secret.json"
YT_API_KEY_FILE = SECRETS_DIR / "yt_api_key.txt"
DEFAULT_COMPETITORS_PATH = ROOT / "data" / "competitors.json"
DEFAULT_OUTLIERS_MD = ROOT / "data" / "competitor_outliers.md"

YT_DATA_BASE = "https://www.googleapis.com/youtube/v3"
YT_ANALYTICS_URL = "https://youtubeanalytics.googleapis.com/v2/reports"
OAUTH_TOKEN_URL = "https://oauth2.googleapis.com/token"


def get_youtube_oauth_token(dry_run: bool = False) -> tuple[str | None, str | None]:
    """
    Reuse existing OAuth token from YOUTUBE_OAUTH_TOKEN env var,
    .secrets/youtube_token.txt, or .secrets/yt_token.json (auto-refreshing via
    .secrets/client_secret.json). Never prints token values; never opens browser.
    """
    env_tok = os.environ.get("YOUTUBE_OAUTH_TOKEN", "").strip()
    if env_tok:
        return env_tok, None

    txt_tok = SECRETS_DIR / "youtube_token.txt"
    if txt_tok.exists():
        val = txt_tok.read_text(encoding="utf-8").strip()
        if val:
            return val, None

    if not YT_TOKEN_JSON.exists():
        return None, "missing_token"

    try:
        tok = json.loads(YT_TOKEN_JSON.read_text(encoding="utf-8"))
    except Exception:
        return None, "expired_token"

    if time.time() < tok.get("expires_at", 0) and tok.get("access_token"):
        return tok["access_token"], None

    if dry_run:
        return tok.get("access_token") or "DRY_RUN_OAUTH_TOKEN", None

    refresh_tok = tok.get("refresh_token")
    if not refresh_tok or not YT_CLIENT_SECRET.exists():
        log_msg("[youtube] token expired, Rosh must refresh", level="WARN")
        return None, "expired_token"

    try:
        raw_cfg = json.loads(YT_CLIENT_SECRET.read_text(encoding="utf-8"))
        cfg = raw_cfg.get("installed") or raw_cfg.get("web") or {}
        body = urllib.parse.urlencode({
            "client_id": cfg["client_id"],
            "client_secret": cfg["client_secret"],
            "refresh_token": refresh_tok,
            "grant_type": "refresh_token",
        }).encode("utf-8")
        req = urllib.request.Request(OAUTH_TOKEN_URL, data=body, method="POST")
        with urllib.request.urlopen(req, timeout=20) as resp:
            upd = json.loads(resp.read().decode("utf-8"))
        tok["access_token"] = upd["access_token"]
        tok["expires_at"] = time.time() + upd.get("expires_in", 3600) - 60
        YT_TOKEN_JSON.write_text(json.dumps(tok, indent=2), encoding="utf-8")
        return tok["access_token"], None
    except Exception:
        log_msg("[youtube] token expired, Rosh must refresh", level="WARN")
        return None, "expired_token"


def get_youtube_api_key() -> str | None:
    env_k = os.environ.get("YOUTUBE_API_KEY", "").strip()
    if env_k:
        return env_k
    if YT_API_KEY_FILE.exists():
        val = YT_API_KEY_FILE.read_text(encoding="utf-8").strip()
        if val:
            return val
    return None


def compute_retention_stats(points: list[tuple[float, float]], duration_sec: float) -> dict[str, Any]:
    """
    Compute retention at 1s, 3s, end, and biggest drop point with timestamp
    from [(elapsedVideoTimeRatio, audienceWatchRatio), ...].
    """
    if not points:
        return {}
    pts = sorted(points, key=lambda x: x[0])
    dur = duration_sec if duration_sec and duration_sec > 0 else 40.0

    def at_sec(sec: float) -> float:
        target = min(1.0, max(0.0, sec / dur))
        nearest = min(pts, key=lambda p: abs(p[0] - target))
        return round(float(nearest[1]), 4)

    max_drop_delta = 0.0
    max_drop_sec = None
    for i in range(1, len(pts)):
        delta = pts[i][1] - pts[i - 1][1]
        if delta < max_drop_delta:
            max_drop_delta = delta
            max_drop_sec = round(pts[i][0] * dur, 1)

    return {
        "retention_1s": at_sec(1.0),
        "retention_3s": at_sec(3.0),
        "retention_end": round(float(pts[-1][1]), 4),
        "biggest_drop_sec": max_drop_sec,
        "biggest_drop_pct": round(max_drop_delta * 100.0, 2) if max_drop_sec is not None else 0.0,
    }


def _parse_yt_rows(data: dict[str, Any], video_id: str, log_dir: Path = DEFAULT_LOG_DIR) -> tuple[dict[str, Any] | None, str | None]:
    if "error" in data:
        return None, parse_api_error(data["error"].get("code"), data, platform="youtube", log_dir=log_dir)
    headers = [h["name"] for h in data.get("columnHeaders", [])]
    rows = data.get("rows", [])
    if not rows:
        return None, "empty_data"
    metrics: dict[str, Any] = {}
    for row in rows:
        for i, h in enumerate(headers):
            if h != "video":
                metrics[h] = row[i]
    return metrics, None


def collect_youtube(
    mode: str = "mock",
    published_path: Path | None = None,
    config_path: Path = DEFAULT_CONFIG_PATH,
    jsonl_path: Path | None = None,
    latest_path: Path | None = None,
    fixture_dir: Path = DEFAULT_FIXTURE_DIR,
    log_dir: Path = DEFAULT_LOG_DIR,
    fixture_override: str | None = None,
    pull_date: str | None = None,
) -> list[dict[str, Any]]:
    """Collect YouTube video metrics & retention curves. Never raises on platform failure."""
    cfg = load_config(config_path)
    # Mock isolation: --mock uses data/mock/ & published_mock.json, never live data/ files
    if mode == "mock":
        published_path = published_path or MOCK_PUBLISHED_PATH
        jsonl_path = jsonl_path or MOCK_ANALYTICS_JSONL
        latest_path = latest_path or MOCK_ANALYTICS_LATEST
    else:
        published_path = published_path or DEFAULT_PUBLISHED_PATH
        jsonl_path = jsonl_path or DEFAULT_ANALYTICS_JSONL
        latest_path = latest_path or DEFAULT_ANALYTICS_LATEST

    published = load_published(published_path)
    yt_cfg = cfg["youtube"]
    metric_list: list[str] = yt_cfg["video_metrics"]
    ret_dims: list[str] = yt_cfg["retention_dimensions"]
    ret_metrics: list[str] = yt_cfg["retention_metrics"]

    if not published:
        log_msg("[youtube] No published episodes to collect.", log_dir=log_dir)
        return []

    token = None
    token_err = None
    if mode in ("live", "dry-run"):
        token, token_err = get_youtube_oauth_token(dry_run=(mode == "dry-run"))
        if mode == "live" and not token:
            reason = token_err or "missing_token"
            if reason == "missing_token":
                log_msg("[youtube] No OAuth token found (.secrets/yt_token.json or YOUTUBE_OAUTH_TOKEN); skipping YouTube.", level="WARN", log_dir=log_dir)
            rows = [
                make_null_row(ep_id, "youtube", reason, pull_date=pull_date)
                for ep_id, ep in published.items() if ep.get("youtube_id")
            ]
            if rows:
                save_jsonl_and_latest(rows, jsonl_path=jsonl_path, latest_path=latest_path)
            return rows

    is_mock = (mode == "mock")
    collected: list[dict[str, Any]] = []
    headers_auth = {"Authorization": f"Bearer {token}"} if token else {}

    # Optional channel subscriber check in live mode for <100 follower guard
    sub_count: int | None = None
    if mode == "live" and token:
        ch_url = f"{YT_DATA_BASE}/channels?part=statistics&mine=true"
        ch_data, _ = http_get_json(ch_url, headers=headers_auth, platform="youtube")
        items = (ch_data or {}).get("items") or []
        if items:
            sub_count = int(items[0].get("statistics", {}).get("subscriberCount", 0))

    for ep_id, ep in published.items():
        yt_id = (ep.get("youtube_id") or "").strip()
        if not yt_id:
            log_msg(f"[youtube] {ep_id}: no youtube_id (not on YouTube), skipping.", log_dir=log_dir)
            continue

        if is_too_new(ep.get("posted_at_utc")):
            log_msg(f"[youtube] {ep_id}: younger than 48h -> marked 'too_new', excluded from comparisons.", log_dir=log_dir)
            if mode != "dry-run":
                collected.append(make_null_row(ep_id, "youtube", "too_new", pull_date=pull_date, is_mock=is_mock))
            continue

        q_metrics = ",".join(metric_list)
        rep_url = (
            f"{YT_ANALYTICS_URL}?ids=channel%3D%3DMINE&startDate=2020-01-01&endDate=2099-12-31"
            f"&metrics={urllib.parse.quote(q_metrics)}&filters=video%3D%3D{yt_id}&dimensions=video"
        )
        ret_url = (
            f"{YT_ANALYTICS_URL}?ids=channel%3D%3DMINE&startDate=2020-01-01&endDate=2099-12-31"
            f"&dimensions={urllib.parse.quote(','.join(ret_dims))}"
            f"&metrics={urllib.parse.quote(','.join(ret_metrics))}"
            f"&filters=video%3D%3D{yt_id}&sort={urllib.parse.quote(','.join(ret_dims))}"
        )

        if mode == "dry-run":
            log_msg(f"[youtube] {ep_id} [DRY-RUN] metrics GET: {rep_url}", log_dir=log_dir)
            log_msg(f"[youtube] {ep_id} [DRY-RUN] retention GET: {ret_url}", log_dir=log_dir)
            continue

        if mode == "mock":
            fname = fixture_override or "youtube_mock.json"
            data = json.loads((fixture_dir / fname).read_text(encoding="utf-8"))
        else:
            data, err_reason = http_get_json(rep_url, headers=headers_auth, platform="youtube")
            if data is None:
                collected.append(make_null_row(ep_id, "youtube", err_reason or "api_error", pull_date=pull_date, is_mock=False))
                continue

        metrics, parse_err = _parse_yt_rows(data, yt_id, log_dir=log_dir)
        if parse_err:
            if parse_err == "empty_data" and sub_count is not None and sub_count < 100:
                parse_err = "under_100_followers"
            log_msg(f"[youtube] {ep_id}: null metrics ({parse_err})", level="WARN", log_dir=log_dir)
            collected.append(make_null_row(ep_id, "youtube", parse_err, pull_date=pull_date, is_mock=is_mock))
            continue

        # Retention curve (official elapsedVideoTimeRatio endpoint)
        ret_data = None
        if mode == "mock" and not fixture_override:
            ret_fx = fixture_dir / "youtube_retention_mock.json"
            if ret_fx.exists():
                ret_data = json.loads(ret_fx.read_text(encoding="utf-8"))
        elif mode == "live":
            ret_data, _ = http_get_json(ret_url, headers=headers_auth, platform="youtube")

        if ret_data and ret_data.get("rows"):
            pts = [(float(r[0]), float(r[1])) for r in ret_data["rows"]]
            dur = float(ep.get("duration_sec") or metrics.get("averageViewDuration") or 40.0)
            metrics["retention_summary"] = compute_retention_stats(pts, dur)

        collected.append(make_metric_row(ep_id, "youtube", metrics, pull_date=pull_date, is_mock=is_mock))
        log_msg(f"[youtube] {ep_id}: OK (views={metrics.get('views')}, avg_pct={metrics.get('averageViewPercentage')}%)", log_dir=log_dir)

    if collected and mode != "dry-run":
        save_jsonl_and_latest(collected, jsonl_path=jsonl_path, latest_path=latest_path)

    return collected


def _iso_duration_sec(iso: str) -> int:
    import re
    m = re.match(r"PT(?:(\d+)H)?(?:(\d+)M)?(?:(\d+)S)?", iso or "")
    if not m:
        return 0
    return int(m.group(1) or 0) * 3600 + int(m.group(2) or 0) * 60 + int(m.group(3) or 0)


def collect_competitor_outliers(
    mode: str = "mock",
    competitors_path: Path = DEFAULT_COMPETITORS_PATH,
    out_md_path: Path | None = None,
    fixture_dir: Path = DEFAULT_FIXTURE_DIR,
    log_dir: Path = DEFAULT_LOG_DIR,
) -> list[dict[str, Any]]:
    """
    T11 ADDITIONS (a): Official YouTube Data API v3 competitor outlier scanner.
    No scraping, no yt-dlp. Requires >= 4 videos per channel, keeps >= 2.0x median,
    outputs data/competitor_outliers.md (or data/mock/competitor_outliers.md in --mock).
    """
    if out_md_path is None:
        out_md_path = MOCK_OUTLIERS_MD if mode == "mock" else DEFAULT_OUTLIERS_MD
    if not competitors_path.exists():
        log_msg(f"[competitors] {competitors_path} not found; skipping outlier scan.", level="WARN", log_dir=log_dir)
        return []

    cfg = json.loads(competitors_path.read_text(encoding="utf-8"))
    min_videos = int(cfg.get("min_videos_per_channel", 4))
    min_mult = float(cfg.get("min_outlier_multiplier", 2.0))
    max_sec = int(cfg.get("max_duration_seconds", 90))
    per_ch = int(cfg.get("max_videos_per_channel", 30))

    api_key = get_youtube_api_key()
    oauth_tok, _ = get_youtube_oauth_token(dry_run=True) if mode != "mock" else (None, None)

    outliers: list[dict[str, Any]] = []

    if mode == "mock":
        fx = json.loads((fixture_dir / "youtube_competitors_mock.json").read_text(encoding="utf-8"))
        channels_data = fx.get("channels", [])
    elif mode == "dry-run":
        for ch in cfg.get("channels", []):
            cid = ch.get("channel_id") or ch.get("handle") or ""
            log_msg(f"[competitors] [DRY-RUN] would query Data API v3 channels/playlistItems/videos for '{cid}'", log_dir=log_dir)
        return []
    else:
        if not api_key and not oauth_tok:
            log_msg("[competitors] No YOUTUBE_API_KEY or OAuth token; skipping outlier scan.", level="WARN", log_dir=log_dir)
            return []
        hdrs = {"Authorization": f"Bearer {oauth_tok}"} if (oauth_tok and not api_key) else {}
        key_q = f"&key={api_key}" if api_key else ""
        channels_data = []
        for ch in cfg.get("channels", []):
            cid = (ch.get("channel_id") or "").strip()
            handle = (ch.get("handle") or "").strip().lstrip("@")
            if cid:
                c_url = f"{YT_DATA_BASE}/channels?part=snippet,contentDetails&id={urllib.parse.quote(cid)}{key_q}"
            elif handle:
                c_url = f"{YT_DATA_BASE}/channels?part=snippet,contentDetails&forHandle={urllib.parse.quote(handle)}{key_q}"
            else:
                continue
            c_res, _ = http_get_json(c_url, headers=hdrs, platform="competitors")
            items = (c_res or {}).get("items") or []
            if not items:
                continue
            item = items[0]
            uploads_pl = item["contentDetails"]["relatedPlaylists"]["uploads"]
            pl_url = f"{YT_DATA_BASE}/playlistItems?part=contentDetails&playlistId={urllib.parse.quote(uploads_pl)}&maxResults={min(50, per_ch)}{key_q}"
            pl_res, _ = http_get_json(pl_url, headers=hdrs, platform="competitors")
            vids = [it["contentDetails"]["videoId"] for it in (pl_res or {}).get("items", [])]
            if not vids:
                continue
            v_url = f"{YT_DATA_BASE}/videos?part=snippet,contentDetails,statistics&id={','.join(vids)}{key_q}"
            v_res, _ = http_get_json(v_url, headers=hdrs, platform="competitors")
            ch_videos = []
            for v in (v_res or {}).get("items", []):
                dur = _iso_duration_sec(v["contentDetails"].get("duration", ""))
                if 0 < dur <= max_sec:
                    ch_videos.append({
                        "title": v["snippet"]["title"],
                        "views": int(v.get("statistics", {}).get("viewCount", 0)),
                        "published_at": v["snippet"].get("publishedAt", ""),
                        "video_id": v["id"],
                    })
            channels_data.append({
                "name": ch.get("name") or item["snippet"]["title"],
                "channel_id": item["id"],
                "videos": ch_videos,
            })

    for ch in channels_data:
        vids = ch.get("videos", [])
        if len(vids) < min_videos:
            log_msg(f"[competitors] {ch.get('name')}: only {len(vids)} videos (< {min_videos} required), skipping.", log_dir=log_dir)
            continue
        med = statistics.median(v["views"] for v in vids)
        if med <= 0:
            continue
        for v in vids:
            mult = v["views"] / med
            if mult >= min_mult:
                pub_day = (v.get("published_at") or "")[:10]
                if pub_day:
                    try:
                        weekday = datetime.strptime(pub_day, "%Y-%m-%d").strftime("%Y-%m-%d (%a)")
                    except ValueError:
                        weekday = pub_day
                else:
                    weekday = "unknown"
                outliers.append({
                    "channel": ch.get("name"),
                    "title": v["title"],
                    "multiple": round(mult, 2),
                    "title_length": len(v["title"]),
                    "publish_day": weekday,
                    "views": v["views"],
                    "channel_median": int(med),
                })

    outliers.sort(key=lambda x: x["multiple"], reverse=True)
    lines = [
        f"# Competitor Outliers — YouTube ({'MOCK' if mode == 'mock' else 'LIVE'})",
        "",
        f"> Official YouTube Data API v3 only. Channels require `>= {min_videos}` videos; showing `>= {min_mult:.1f}x` channel median.",
        "> Hook and structure tagging is done manually by Rosh and Claude (not by code).",
        "",
        "| Multiple | Channel | Title | Title Length | Publish Day |",
        "|---|---|---|---|---|",
    ]
    if not outliers:
        lines.append("| — | — | No >= 2.0x outliers found | — | — |")
    else:
        for o in outliers:
            title_esc = o["title"].replace("|", "\\|")
            lines.append(f"| {o['multiple']:.2f}x | {o['channel']} | {title_esc} | {o['title_length']} | {o['publish_day']} |")

    out_md_path.parent.mkdir(parents=True, exist_ok=True)
    out_md_path.write_text("\n".join(lines) + "\n", encoding="utf-8")
    log_msg(f"[competitors] Wrote {len(outliers)} outliers (>= {min_mult:.1f}x) -> {out_md_path}", log_dir=log_dir)
    return outliers


def main() -> int:
    ap = argparse.ArgumentParser(description="Pocket Rules YouTube Analytics & Outlier Collector")
    ap.add_argument("--mock", action="store_true", help="Use fixture data (default)")
    ap.add_argument("--dry-run", action="store_true", help="Print planned requests, send nothing")
    ap.add_argument("--live", action="store_true", help="Call live Google APIs")
    ap.add_argument("--published", type=Path, default=None)
    ap.add_argument("--competitors", type=Path, default=DEFAULT_COMPETITORS_PATH)
    ap.add_argument("--skip-competitors", action="store_true")
    args = ap.parse_args()

    mode = "live" if args.live else ("dry-run" if args.dry_run else "mock")
    rows = collect_youtube(mode=mode, published_path=args.published)
    outliers = []
    if not args.skip_competitors:
        outliers = collect_competitor_outliers(mode=mode, competitors_path=args.competitors)
    log_msg(f"[youtube] Summary: {len(rows)} episode records, {len(outliers)} competitor outliers.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
