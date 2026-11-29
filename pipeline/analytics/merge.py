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
from datetime import datetime, timezone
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


def _parse_iso_utc(raw: str | None) -> datetime | None:
    if not raw:
        return None
    try:
        dt = datetime.fromisoformat(str(raw).replace("Z", "+00:00"))
        return dt if dt.tzinfo else dt.replace(tzinfo=timezone.utc)
    except Exception:
        return None


def _row_age_hours(posted_at_utc: str | None, row: dict[str, Any]) -> float | None:
    p_dt = _parse_iso_utc(posted_at_utc)
    if p_dt is None:
        return None
    r_dt = _parse_iso_utc(row.get("pull_time_utc"))
    if r_dt is None and row.get("pull_date"):
        r_dt = _parse_iso_utc(f"{row['pull_date']}T23:59:59+00:00")
    if r_dt is None:
        return None
    return round((r_dt - p_dt).total_seconds() / 3600.0, 2)


def _parse_pct_val(raw: Any) -> float | None:
    if raw is None:
        return None
    s = str(raw).strip().rstrip("%")
    if not s:
        return None
    try:
        val = float(s)
        if 0.0 <= val <= 1.0:
            val *= 100.0
        return round(val, 2)
    except Exception:
        return None


def parse_retention_csv(csv_path: Path, duration_sec: float = 40.0) -> dict[str, Any] | None:
    """Parse Studio retention CSV (data/retention/<episode>.csv) and optional viewed-vs-swiped column."""
    if not csv_path.exists():
        return None
    pts: list[tuple[float, float]] = []
    vvs_val: float | None = None
    try:
        with csv_path.open(encoding="utf-8-sig") as f:
            reader = csv.DictReader(f)
            for row in reader:
                norm = {k.strip().lower(): v for k, v in row.items() if k}
                for vvs_key in ("viewed_vs_swiped", "viewed vs swiped", "viewed (vs. swiped away)", "stayed to watch", "stayed to watch (%)"):
                    if vvs_key in norm and vvs_val is None:
                        vvs_val = _parse_pct_val(norm[vvs_key])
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

    if not pts and vvs_val is None:
        return None
    stats = compute_retention_stats(pts, duration_sec) if pts else {}
    if vvs_val is not None:
        stats["viewed_vs_swiped_pct"] = vvs_val
        stats["viewed_vs_swiped_source"] = "studio_csv"
    stats["points_count"] = len(pts)
    stats["source_csv"] = csv_path.name
    return stats


def import_studio_shorts_csv(
    csv_path: Path,
    published_path: Path = DEFAULT_PUBLISHED_PATH,
    jsonl_path: Path = DEFAULT_ANALYTICS_JSONL,
    latest_path: Path = DEFAULT_ANALYTICS_LATEST,
) -> list[dict[str, Any]]:
    """Parse YouTube Studio table CSV (mapping Video ID/Content -> Stayed to watch %) into analytics.jsonl."""
    if not csv_path.exists():
        return []
    published = load_published(published_path)
    yt_to_ep = {str(ep.get("youtube_id") or "").strip(): ep_id for ep_id, ep in published.items() if ep.get("youtube_id")}
    rows: list[dict[str, Any]] = []
    try:
        with csv_path.open(encoding="utf-8-sig") as f:
            for raw_row in csv.DictReader(f):
                norm = {k.strip().lower(): v for k, v in raw_row.items() if k}
                vid = (norm.get("content") or norm.get("video id") or norm.get("youtube_id") or "").strip()
                ep_id = norm.get("episode_id", "").strip() or yt_to_ep.get(vid, "")
                if not ep_id or ep_id not in published:
                    continue
                vvs = None
                for k in ("stayed to watch", "stayed to watch (%)", "viewed (vs. swiped away)", "viewed vs swiped", "viewed_vs_swiped"):
                    if k in norm:
                        vvs = _parse_pct_val(norm[k])
                        if vvs is not None:
                            break
                if vvs is not None:
                    rows.append(make_metric_row(
                        ep_id,
                        "youtube_studio_csv",
                        {"viewed_vs_swiped_pct": vvs, "source": csv_path.name, "measurement_status": "measured"},
                        is_mock=False,
                    ))
    except Exception as exc:
        log_msg(f"[studio_csv] Failed parsing {csv_path}: {exc}", level="WARN")
        return []
    if rows:
        save_jsonl_and_latest(rows, jsonl_path=jsonl_path, latest_path=latest_path)
        log_msg(f"[studio_csv] Imported {len(rows)} viewed_vs_swiped rows from {csv_path.name}.")
    return rows


def import_retention_dir(
    retention_dir: Path = DEFAULT_RETENTION_DIR,
    published_path: Path = DEFAULT_PUBLISHED_PATH,
    jsonl_path: Path = DEFAULT_ANALYTICS_JSONL,
    latest_path: Path = DEFAULT_ANALYTICS_LATEST,
) -> list[dict[str, Any]]:
    """Scan data/retention/*.csv (per-episode retention & Studio shorts exports) into analytics.jsonl."""
    if not retention_dir.exists():
        return []
    published = load_published(published_path)
    rows: list[dict[str, Any]] = []
    for csv_path in sorted(retention_dir.glob("*.csv")):
        if "studio" in csv_path.stem.lower():
            rows.extend(import_studio_shorts_csv(csv_path, published_path=published_path, jsonl_path=jsonl_path, latest_path=latest_path))
            continue
        ep_id = csv_path.stem
        dur = float((published.get(ep_id) or {}).get("duration_sec") or 40.0)
        stats = parse_retention_csv(csv_path, duration_sec=dur)
        if stats:
            rows.append(make_metric_row(ep_id, "youtube_retention_csv", stats, is_mock=False))
            log_msg(f"[retention] Imported {ep_id} from {csv_path.name}: 1s={stats.get('retention_1s')}, 3s={stats.get('retention_3s')}, end={stats.get('retention_end')}")
    if rows:
        ret_only = [r for r in rows if r.get("platform") == "youtube_retention_csv"]
        if ret_only:
            save_jsonl_and_latest(ret_only, jsonl_path=jsonl_path, latest_path=latest_path)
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
        posted_dt = _parse_iso_utc(ep.get("posted_at_utc"))
        age_now_h = round((datetime.now(timezone.utc) - posted_dt).total_seconds() / 3600.0, 2) if posted_dt else None
        episodes[ep_id] = {
            "title": ep.get("title"),
            "format": ep.get("format"),
            "hook_type": ep.get("hook_type"),
            "setting": ep.get("setting"),
            "pacing": ep.get("pacing"),
            "outro": ep.get("outro"),
            "duration_sec": ep.get("duration_sec"),
            "experiment_id": ep.get("experiment_id"),
            "variant": ep.get("variant"),
            "is_paid": bool(ep.get("is_paid", False)),
            "posted_at_utc": ep.get("posted_at_utc"),
            "posted_at_ist": ep.get("posted_at_ist"),
            "age_hours": age_now_h,
            "is_7d_mature": bool(age_now_h is not None and age_now_h >= 168.0),
            "too_new": False,
            "excluded_from_comparisons": False,
            "platforms": {},
            "snapshots": {},
            "retention": None,
            "viewed_vs_swiped_pct": None,
        }

    for row in rows:
        ep_id = row.get("episode_id")
        platform = row.get("platform")
        if not ep_id or not platform:
            continue
        if ep_id not in episodes:
            episodes[ep_id] = {
                "title": ep_id,
                "is_paid": False,
                "is_7d_mature": False,
                "too_new": False,
                "excluded_from_comparisons": False,
                "platforms": {},
                "snapshots": {},
                "retention": None,
                "viewed_vs_swiped_pct": None,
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

        # Track 48h and 7d window snapshots across YT + Meta using pull timestamps vs posted_at_utc
        age_h = _row_age_hours(episodes[ep_id].get("posted_at_utc"), row)
        if age_h is not None and row.get("metrics") and not row.get("null_reason"):
            snaps = episodes[ep_id].setdefault("snapshots", {}).setdefault(platform, {})
            if age_h >= 48.0:
                prev_48 = snaps.get("48h")
                if prev_48 is None or age_h < prev_48["age_hours"]:
                    snaps["48h"] = {"age_hours": age_h, "pull_date": row.get("pull_date"), "metrics": row.get("metrics")}
            if age_h >= 168.0:
                prev_7d = snaps.get("7d")
                if prev_7d is None or age_h >= prev_7d["age_hours"]:
                    snaps["7d"] = {"age_hours": age_h, "pull_date": row.get("pull_date"), "metrics": row.get("metrics")}
                episodes[ep_id]["is_7d_mature"] = True

    for ep_id, ep in episodes.items():
        csv_stats = ep["platforms"].get("youtube_retention_csv", {}).get("metrics") or {}
        studio_stats = ep["platforms"].get("youtube_studio_csv", {}).get("metrics") or {}
        yt_metrics = ep["platforms"].get("youtube", {}).get("metrics") or {}
        api_stats = yt_metrics.get("retention_summary")
        ret = csv_stats or api_stats
        if ret:
            ep["retention"] = dict(ret)
        vvs = studio_stats.get("viewed_vs_swiped_pct") or csv_stats.get("viewed_vs_swiped_pct")
        if vvs is not None:
            ep["viewed_vs_swiped_pct"] = vvs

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
    ig_views = [
        ep["platforms"]["instagram"]["metrics"]["views"]
        for ep in episodes.values()
        if not ep.get("excluded_from_comparisons")
        and (ep["platforms"].get("instagram") or {}).get("metrics")
        and ep["platforms"]["instagram"]["metrics"].get("views") is not None
    ]
    ig_skips = [
        ep["platforms"]["instagram"]["metrics"]["reels_skip_rate"]
        for ep in episodes.values()
        if not ep.get("excluded_from_comparisons")
        and (ep["platforms"].get("instagram") or {}).get("metrics")
        and ep["platforms"]["instagram"]["metrics"].get("reels_skip_rate") is not None
    ]
    median_3s = round(statistics.median(ret3_vals), 4) if ret3_vals else None
    median_yt_views = round(statistics.median(yt_views), 1) if yt_views else None
    median_ig_views = round(statistics.median(ig_views), 1) if ig_views else None
    median_ig_skip = round(statistics.median(ig_skips), 4) if ig_skips else None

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
            "instagram_views": median_ig_views,
            "instagram_skip_rate": median_ig_skip,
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
        if ep.get("is_7d_mature"):
            tag += " [7d-mature]"
        elif ep.get("age_hours") is not None and not ep.get("excluded_from_comparisons"):
            tag += f" [{ep['age_hours']:.0f}h]"
        print(f"[{ep_id}] {ep.get('title')}{tag}")
        for plat, pdata in (ep.get("platforms") or {}).items():
            if plat in ("youtube_retention_csv", "youtube_studio_csv"):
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
    ap.add_argument("--import-studio-csv", type=Path, help="Import YouTube Studio Shorts CSV (viewed_vs_swiped / Stayed to watch)")
    args = ap.parse_args()

    if args.mock:
        pub_p = args.published or MOCK_PUBLISHED_PATH
        jsonl_p = MOCK_ANALYTICS_JSONL
        latest_p = MOCK_ANALYTICS_LATEST
    else:
        pub_p = args.published or DEFAULT_PUBLISHED_PATH
        jsonl_p = DEFAULT_ANALYTICS_JSONL
        latest_p = DEFAULT_ANALYTICS_LATEST

    if args.import_studio_csv and not args.mock:
        import_studio_shorts_csv(args.import_studio_csv, published_path=pub_p, jsonl_path=jsonl_p, latest_path=latest_p)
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
