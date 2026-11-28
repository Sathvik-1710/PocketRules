#!/usr/bin/env python3
"""
Pocket Rules – T11 Analytics: Merge + Retention + Report (`pipeline/analytics/merge.py`)
=========================================================================================
Merges analytics.jsonl + published.json + retention CSVs -> analytics_latest.json.
Mock isolation:
  - `--mock` reads/writes strictly inside data/mock/ using published_mock.json.
  - Default / `--live` reads/writes live data/ and ALWAYS ignores any row tagged is_mock=True.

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
    DEFAULT_LOG_DIR,
    DEFAULT_PUBLISHED_PATH,
    MOCK_ANALYTICS_JSONL,
    MOCK_ANALYTICS_LATEST,
    MOCK_PUBLISHED_PATH,
    ROOT,
    SCHEMA_VERSION,
    format_timestamps,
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
            rows.append(make_metric_row(ep_id, "youtube_retention_csv", stats, is_mock=False))
            log_msg(f"[retention] Imported {ep_id} from {csv_path.name}: 1s={stats['retention_1s']}, 3s={stats['retention_3s']}, end={stats['retention_end']}")
    if rows:
        save_jsonl_and_latest(rows, jsonl_path=jsonl_path, latest_path=latest_path)
    return rows


def merge_latest(
    published_path: Path = DEFAULT_PUBLISHED_PATH,
    jsonl_path: Path = DEFAULT_ANALYTICS_JSONL,
    latest_path: Path = DEFAULT_ANALYTICS_LATEST,
    include_mock: bool = False,
    log_dir: Path = DEFAULT_LOG_DIR,
) -> dict[str, Any]:
    """
    Merge analytics.jsonl + published.json + retention summaries -> analytics_latest.json.
    When include_mock=False (live/default), rows tagged is_mock=True are strictly ignored.
    Excludes 'too_new' (<48h) episodes from medians and cross-episode comparisons.
    """
    published = load_published(published_path)
    raw_rows = load_jsonl_rows(jsonl_path)
    if include_mock:
        rows = raw_rows
    else:
        rows = [r for r in raw_rows if not r.get("is_mock")]
        skipped_mock = len(raw_rows) - len(rows)
        if skipped_mock:
            log_msg(f"[merge] Ignored {skipped_mock} is_mock=True rows in live mode.", level="WARN", log_dir=log_dir)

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

    for ep_id, ep in episodes.items():
        csv_stats = ep["platforms"].get("youtube_retention_csv", {}).get("metrics")
        yt_metrics = ep["platforms"].get("youtube", {}).get("metrics") or {}
        api_stats = yt_metrics.get("retention_summary")
        ret = csv_stats or api_stats
        if ret:
            ep["retention"] = dict(ret)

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
            ret["hook_leak"] = (ret["retention_3s"] < (median_3s - 0.05))
            ret["channel_median_3s"] = median_3s

    ts_utc, ts_ist = format_timestamps()
    latest = {
        "schema_version": SCHEMA_VERSION,
        "mode": "mock" if include_mock else "live",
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
    print(f"\n=== Pocket Rules Analytics Report (schema v{latest.get('schema_version')}, mode={latest.get('mode')}) ===")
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
    ap.add_argument("--mock", action="store_true", help="Read/write inside data/mock/ only")
    ap.add_argument("--report", action="store_true", help="Print report to stdout")
    ap.add_argument("--published", type=Path, default=None)
    ap.add_argument("--import-retention", type=Path, help="Import a specific retention CSV into live analytics")
    args = ap.parse_args()

    if args.mock:
        pub_p = args.published or MOCK_PUBLISHED_PATH
        jsonl_p = MOCK_ANALYTICS_JSONL
        latest_p = MOCK_ANALYTICS_LATEST
    else:
        pub_p = args.published or DEFAULT_PUBLISHED_PATH
        jsonl_p = DEFAULT_ANALYTICS_JSONL
        latest_p = DEFAULT_ANALYTICS_LATEST

    if args.import_retention and not args.mock:
        stats = parse_retention_csv(args.import_retention)
        if not stats:
            log_msg(f"[retention] Could not import {args.import_retention}", level="WARN")
            return 0
        row = make_metric_row(args.import_retention.stem, "youtube_retention_csv", stats, is_mock=False)
        save_jsonl_and_latest([row], jsonl_path=jsonl_p, latest_path=latest_p)
        log_msg(f"[retention] Imported {args.import_retention.stem}: {stats}")
    elif not args.mock:
        import_retention_dir(published_path=pub_p, jsonl_path=jsonl_p, latest_path=latest_p)

    latest = merge_latest(
        published_path=pub_p,
        jsonl_path=jsonl_p,
        latest_path=latest_p,
        include_mock=args.mock,
    )
    if args.report or not args.import_retention:
        print_report(latest)
    log_msg(f"[merge] Wrote {latest_p} ({len(latest.get('episodes', {}))} episodes).")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
