#!/usr/bin/env python3
"""
Pocket Rules – T11 Analytics: Merge + Retention + Report (`pipeline/analytics/merge.py`)
=========================================================================================
Merges data/analytics.jsonl + data/published.json + data/retention/<episode>.csv into
data/analytics_latest.json, excluding videos < 48h ('too_new') from cross-episode
comparisons/medians. Computes 1s / 3s / end retention, biggest drop point + timestamp,
and hook_leak flag against the channel's own median 3s retention.

Usage:
  python merge.py [--mock] [--report] [--import-retention data/retention/<episode>.csv]
"""

from __future__ import annotations

import argparse
import csv
import json
import statistics
from pathlib import Path
from typing import Any

from collect_youtube import compute_retention_stats
from common import (
    DEFAULT_ANALYTICS_JSONL,
    DEFAULT_ANALYTICS_LATEST,
    DEFAULT_FIXTURE_DIR,
    DEFAULT_LOG_DIR,
    DEFAULT_PUBLISHED_PATH,
    ROOT,
    SCHEMA_VERSION,
    format_timestamps,
    has_any_platform_id,
    load_jsonl_rows,
    load_published,
    log_msg,
    make_metric_row,
    save_jsonl_and_latest,
)

DEFAULT_RETENTION_DIR = ROOT / "data" / "retention"


def parse_retention_csv(csv_path: Path, duration_sec: float = 40.0) -> dict[str, Any] | None:
    """Parse Studio retention CSV (data/retention/<episode>.csv) and return stats dict."""
    if not csv_path.exists():
        return None
    pts: list[tuple[float, float]] = []
    try:
        with csv_path.open(encoding="utf-8-sig") as f:
            reader = csv.DictReader(f)
            for row in reader:
                norm = {k.strip().lower(): v for k, v in row.items() if k}
                r_val = norm.get("elapsed_video_time_ratio") or norm.get("time_ratio") or norm.get("ratio")
                w_val = norm.get("audience_watch_ratio") or norm.get("watch_ratio") or norm.get("retention")
                if r_val is not None and w_val is not None:
                    r_f = float(r_val)
                    w_f = float(w_val)
                    # Normalize 0-100 percentage exports to 0.0-1.0 ratio
                    if r_f > 1.0:
                        r_f /= 100.0
                    if w_f > 2.0:
                        w_f /= 100.0
                    pts.append((r_f, w_f))
    except Exception as exc:
        log_msg(f"[retention] Failed parsing {csv_path}: {exc}", level="WARN")
        return None

    if not pts:
        return None
    stats = compute_retention_stats(pts, duration_sec)
    stats["points_count"] = len(pts)
    stats["source_csv"] = csv_path.name
    return stats


def import_retention_dir(
    retention_dir: Path = DEFAULT_RETENTION_DIR,
    published_path: Path = DEFAULT_PUBLISHED_PATH,
    jsonl_path: Path = DEFAULT_ANALYTICS_JSONL,
    latest_path: Path = DEFAULT_ANALYTICS_LATEST,
) -> list[dict[str, Any]]:
    """Scan data/retention/<episode>.csv and upsert retention summaries into analytics.jsonl."""
    if not retention_dir.exists():
        return []
    published = load_published(published_path)
    rows: list[dict[str, Any]] = []
    for csv_path in sorted(retention_dir.glob("*.csv")):
        ep_id = csv_path.stem
        dur = float((published.get(ep_id) or {}).get("duration_sec") or 40.0)
        stats = parse_retention_csv(csv_path, duration_sec=dur)
        if stats:
            rows.append(make_metric_row(ep_id, "youtube_retention_csv", stats))
            log_msg(f"[retention] Imported {ep_id} from {csv_path.name}: 1s={stats['retention_1s']}, 3s={stats['retention_3s']}, end={stats['retention_end']}")
    if rows:
        save_jsonl_and_latest(rows, jsonl_path=jsonl_path, latest_path=latest_path)
    return rows


def merge_latest(
    published_path: Path = DEFAULT_PUBLISHED_PATH,
    jsonl_path: Path = DEFAULT_ANALYTICS_JSONL,
    latest_path: Path = DEFAULT_ANALYTICS_LATEST,
    retention_dir: Path = DEFAULT_RETENTION_DIR,
    fixture_dir: Path = DEFAULT_FIXTURE_DIR,
    use_mock_published_if_empty: bool = False,
) -> dict[str, Any]:
    """
    Merge analytics.jsonl + published.json + retention summaries -> data/analytics_latest.json.
    Excludes 'too_new' (<48h) episodes from medians and cross-episode comparisons.
    Flags hook_leak when retention_3s is >0.05 below channel median (or bottom half).
    """
    published = load_published(published_path)
    if use_mock_published_if_empty and not (
        has_any_platform_id(published, "youtube_id")
        or has_any_platform_id(published, "instagram_media_id")
        or has_any_platform_id(published, "facebook_video_id")
    ):
        mock_pub = fixture_dir / "published_mock.json"
        if mock_pub.exists():
            published = load_published(mock_pub)

    rows = load_jsonl_rows(jsonl_path)
    episodes: dict[str, dict[str, Any]] = {}

    for ep_id, ep in published.items():
        episodes[ep_id] = {
            "title": ep.get("title"),
            "format": ep.get("format"),
            "hook_type": ep.get("hook_type"),
            "setting": ep.get("setting"),
            "pacing": ep.get("pacing"),
            "outro": ep.get("outro"),
            "posted_at_utc": ep.get("posted_at_utc"),
            "posted_at_ist": ep.get("posted_at_ist"),
            "too_new": False,
            "excluded_from_comparisons": False,
            "platforms": {},
            "retention": None,
        }

    for row in rows:
        ep_id = row.get("episode_id")
        platform = row.get("platform")
        if not ep_id or not platform:
            continue
        if ep_id not in episodes:
            episodes[ep_id] = {
                "title": ep_id,
                "too_new": False,
                "excluded_from_comparisons": False,
                "platforms": {},
                "retention": None,
            }

        existing = episodes[ep_id]["platforms"].get(platform)
        if existing is None or (row.get("pull_date", "") >= existing.get("pull_date", "")):
            episodes[ep_id]["platforms"][platform] = {
                "pull_date": row.get("pull_date"),
                "pull_time_utc": row.get("pull_time_utc"),
                "pull_time_ist": row.get("pull_time_ist"),
                "is_mock": bool(row.get("is_mock", False)),
                "metrics": row.get("metrics"),
                "null_reason": row.get("null_reason"),
            }
            if row.get("null_reason") == "too_new":
                episodes[ep_id]["too_new"] = True
                episodes[ep_id]["excluded_from_comparisons"] = True

    # Attach best available retention summary (CSV takes precedence over API curve)
    for ep_id, ep in episodes.items():
        csv_stats = ep["platforms"].get("youtube_retention_csv", {}).get("metrics")
        yt_metrics = ep["platforms"].get("youtube", {}).get("metrics") or {}
        api_stats = yt_metrics.get("retention_summary")
        ret = csv_stats or api_stats
        if ret:
            ep["retention"] = dict(ret)

    # Channel medians across comparable (non-too_new) episodes
    ret3_vals = [
        ep["retention"]["retention_3s"]
        for ep in episodes.values()
        if not ep.get("excluded_from_comparisons")
        and ep.get("retention")
        and ep["retention"].get("retention_3s") is not None
    ]
    yt_views = [
        ep["platforms"]["youtube"]["metrics"]["views"]
        for ep in episodes.values()
        if not ep.get("excluded_from_comparisons")
        and (ep["platforms"].get("youtube") or {}).get("metrics")
        and ep["platforms"]["youtube"]["metrics"].get("views") is not None
    ]
    median_3s = round(statistics.median(ret3_vals), 4) if ret3_vals else None
    median_yt_views = round(statistics.median(yt_views), 1) if yt_views else None

    for ep in episodes.values():
        ret = ep.get("retention")
        if ret and median_3s is not None and ret.get("retention_3s") is not None and not ep.get("excluded_from_comparisons"):
            # Flag hook leak if 3s retention trails channel median by >= 5 percentage points (0.05)
            ret["hook_leak"] = (ret["retention_3s"] < (median_3s - 0.05))
            ret["channel_median_3s"] = median_3s

    ts_utc, ts_ist = format_timestamps()
    latest = {
        "schema_version": SCHEMA_VERSION,
        "generated_at_utc": ts_utc,
        "generated_at_ist": ts_ist,
        "comparable_episode_count": sum(1 for ep in episodes.values() if not ep.get("excluded_from_comparisons")),
        "channel_medians": {
            "youtube_views": median_yt_views,
            "retention_3s": median_3s,
        },
        "episodes": episodes,
    }
    latest_path.parent.mkdir(parents=True, exist_ok=True)
    latest_path.write_text(json.dumps(latest, indent=2), encoding="utf-8")
    return latest


def print_report(latest: dict[str, Any]) -> None:
    print(f"\n=== Pocket Rules Analytics Report (schema v{latest.get('schema_version')}) ===")
    print(f"Generated: {latest.get('generated_at_ist')} IST")
    medians = latest.get("channel_medians") or {}
    print(f"Comparable episodes: {latest.get('comparable_episode_count')} | Medians: yt_views={medians.get('youtube_views')}, ret_3s={medians.get('retention_3s')}\n")
    for ep_id, ep in sorted((latest.get("episodes") or {}).items()):
        tag = " [TOO NEW <48h - excluded]" if ep.get("excluded_from_comparisons") else ""
        print(f"[{ep_id}] {ep.get('title')}{tag}")
        for plat, pdata in (ep.get("platforms") or {}).items():
            if plat == "youtube_retention_csv":
                continue
            if pdata.get("null_reason"):
                print(f"  {plat}: null ({pdata['null_reason']})")
            else:
                m = pdata.get("metrics") or {}
                brief = ", ".join(f"{k}={v}" for k, v in list(m.items())[:4] if k != "retention_summary")
                print(f"  {plat}: {brief}")
        ret = ep.get("retention")
        if ret:
            leak = " [HOOK LEAK]" if ret.get("hook_leak") else ""
            print(f"  retention: 1s={ret.get('retention_1s')} | 3s={ret.get('retention_3s')} | end={ret.get('retention_end')} | drop={ret.get('biggest_drop_pct')}% @ {ret.get('biggest_drop_sec')}s{leak}")
        print()


def main() -> int:
    ap = argparse.ArgumentParser(description="Pocket Rules Analytics Merge + Retention Report")
    ap.add_argument("--mock", action="store_true", help="Allow mock fallback for published.json")
    ap.add_argument("--report", action="store_true", help="Print report to stdout")
    ap.add_argument("--published", type=Path, default=DEFAULT_PUBLISHED_PATH)
    ap.add_argument("--import-retention", type=Path, help="Import a specific retention CSV")
    args = ap.parse_args()

    if args.import_retention:
        stats = parse_retention_csv(args.import_retention)
        if not stats:
            log_msg(f"[retention] Could not import {args.import_retention}", level="WARN")
            return 0
        row = make_metric_row(args.import_retention.stem, "youtube_retention_csv", stats)
        save_jsonl_and_latest([row])
        log_msg(f"[retention] Imported {args.import_retention.stem}: {stats}")
    else:
        import_retention_dir(published_path=args.published)

    latest = merge_latest(published_path=args.published, use_mock_published_if_empty=args.mock)
    if args.report or not args.import_retention:
        print_report(latest)
    log_msg(f"[merge] Wrote {DEFAULT_ANALYTICS_LATEST} ({len(latest.get('episodes', {}))} episodes).")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
