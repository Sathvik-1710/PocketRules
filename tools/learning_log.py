#!/usr/bin/env python3
"""Pocket Rules Stage 6 Learning Loop (`tools/learning_log.py`).

Tracks 48-hour Short metrics + `psychology.json` manifest tags in
`data/learning_log.json` and renders `data/learning_log.md` with own-channel
median comparisons and single-variable next-episode recommendations.

Usage:
  python tools/learning_log.py --sync
  python tools/learning_log.py --log 08_costco_hot_dog --vvsa 64.5 --avd-pct 82.0 --ret-3s 71 --ret-10s 58 --ret-30s 44 --change "first macro blueprint dive"
"""
from __future__ import annotations

import argparse
import json
import statistics
import sys
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parent.parent
DEFAULT_LOG = ROOT / "data" / "learning_log.json"
DEFAULT_MD = ROOT / "data" / "learning_log.md"
DEFAULT_PUBLISHED = ROOT / "data" / "published.json"
DEFAULT_ANALYTICS = ROOT / "data" / "analytics_latest.json"
VIDEOS_DIR = ROOT / "v6_studio" / "code" / "src" / "videos"


def _load_json(path: Path, default: Any) -> Any:
    if not path.exists():
        return default
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except Exception:
        return default


def _num(v: Any) -> float | None:
    if v is None or v == "":
        return None
    try:
        return float(v)
    except (TypeError, ValueError):
        return None


def _per_1k(count: float | None, views: float | None) -> float | None:
    if count is None or views is None or views <= 0:
        return None
    return round((count * 1000.0) / views, 2)


def _median(vals: list[float | None]) -> float | None:
    clean = [float(v) for v in vals if v is not None]
    return round(statistics.median(clean), 2) if clean else None


def _manifest_tags(ep: str) -> dict[str, Any]:
    vdir = VIDEOS_DIR / ep
    psych = _load_json(vdir / "psychology.json", {})
    meta = _load_json(vdir / "episode_meta.json", {})
    scores = (psych.get("premise") or {}).get("scores") or {}
    pscore = sum(v for v in scores.values() if isinstance(v, int)) if scores else None
    return {
        "hook_type": (psych.get("hook") or {}).get("type") or meta.get("hook_type") or "",
        "peak_emotion": (psych.get("peak") or {}).get("emotion") or "",
        "premise_score": pscore,
        "archetype": (psych.get("distinctness") or {}).get("archetype") or meta.get("archetype") or "",
    }


def _recommend(row: dict[str, Any], med: dict[str, float | None]) -> str:
    vvsa = _num(row.get("viewed_vs_swiped_pct"))
    avp = _num(row.get("avg_view_pct"))
    sh1k = _num(row.get("shares_per_1k"))
    sb1k = _num(row.get("subs_per_1k"))
    if vvsa is not None and med["vvsa"] is not None and vvsa < med["vvsa"]:
        return "Below VVSA median -> Change next: hook & Frame 0 only"
    if avp is not None and med["avp"] is not None and avp < med["avp"]:
        return "VVSA OK, AVD% below median -> Change next: middle beat links & visual changes"
    if sh1k is not None and med["shares_1k"] is not None and sh1k < med["shares_1k"]:
        return "Retention OK, shares low -> Change next: payload & share line"
    if sb1k is not None and med["subs_1k"] is not None and sb1k < med["subs_1k"]:
        return "Shares OK, subs/1k low -> Review channel page & profile"
    if all(v is None for v in (vvsa, avp)):
        return "Awaiting 48h Studio metrics (log --vvsa / --avd-pct)"
    return "At or above channel median -> Keep pattern; test 1 controlled tweak"


def sync_from_analytics(log_data: dict[str, Any]) -> dict[str, Any]:
    rows = log_data.setdefault("episodes", {})
    pub = _load_json(DEFAULT_PUBLISHED, {})
    ana = _load_json(DEFAULT_ANALYTICS, {})
    eps_ana = ana.get("episodes") or {}

    for ep, pinfo in pub.items():
        if ep.startswith("_"):
            continue
        if not (pinfo.get("youtube_id") or pinfo.get("facebook_video_id") or pinfo.get("instagram_media_id")):
            continue
        row = rows.setdefault(ep, {"episode": ep})
        row["posted_at_ist"] = pinfo.get("posted_at_ist") or row.get("posted_at_ist") or ""
        tags = _manifest_tags(ep)
        for k, v in tags.items():
            if v not in (None, ""):
                row[k] = v

        ep_a = eps_ana.get(ep) or {}
        if ep_a.get("age_hours") is not None:
            row["age_hours"] = round(float(ep_a["age_hours"]), 1)
        yt = ((ep_a.get("platforms") or {}).get("youtube") or {}).get("metrics") or {}
        if yt:
            v = _num(yt.get("views"))
            row["views"] = int(v) if v is not None else row.get("views")
            if yt.get("engagedViews") is not None:
                row["engaged_views"] = int(yt["engagedViews"])
            if ep_a.get("viewed_vs_swiped_pct") is not None:
                row["viewed_vs_swiped_pct"] = _num(ep_a["viewed_vs_swiped_pct"])
            if yt.get("averageViewDuration") is not None:
                row["avg_view_duration_s"] = round(float(yt["averageViewDuration"]), 1)
            if yt.get("averageViewPercentage") is not None:
                row["avg_view_pct"] = round(float(yt["averageViewPercentage"]), 1)
            if yt.get("shares") is not None:
                row["shares"] = int(yt["shares"])
            if yt.get("subscribersGained") is not None:
                row["subs_gained"] = int(yt["subscribersGained"])
            if yt.get("comments") is not None:
                row["comments"] = int(yt["comments"])
            row["shares_per_1k"] = _per_1k(_num(row.get("shares")), _num(row.get("views")))
            row["subs_per_1k"] = _per_1k(_num(row.get("subs_gained")), _num(row.get("views")))
    log_data["updated_at_utc"] = datetime.now(timezone.utc).isoformat()
    return log_data


def write_markdown(log_data: dict[str, Any], out_md: Path) -> None:
    eps = list((log_data.get("episodes") or {}).values())
    med = {
        "vvsa": _median([_num(r.get("viewed_vs_swiped_pct")) for r in eps]),
        "avp": _median([_num(r.get("avg_view_pct")) for r in eps]),
        "ret_3s": _median([_num(r.get("ret_3s")) for r in eps]),
        "ret_10s": _median([_num(r.get("ret_10s")) for r in eps]),
        "ret_30s": _median([_num(r.get("ret_30s")) for r in eps]),
        "shares_1k": _median([_num(r.get("shares_per_1k")) for r in eps]),
        "subs_1k": _median([_num(r.get("subs_per_1k")) for r in eps]),
    }
    n_vvsa = sum(1 for r in eps if _num(r.get("viewed_vs_swiped_pct")) is not None)
    lines = [
        "# Pocket Rules — 48h Psychology Learning Log",
        "",
        f"Updated: `{log_data.get('updated_at_utc', '')}` | Logged episodes: `{len(eps)}` | Episodes w/ VVSA: `{n_vvsa}`",
        "",
    ]
    if n_vvsa < 3:
        lines += [
            "> **Sample-size guard:** Fewer than 3 uploads have full VVSA/48h data. Observe only; wait for a pattern across >= 3 uploads before changing strategy, and change ONE variable per video.",
            "",
        ]
    lines += [
        f"**Channel Medians:** VVSA=`{med['vvsa']}%` | AVD%=`{med['avp']}%` | 3s=`{med['ret_3s']}%` | 10s=`{med['ret_10s']}%` | 30s=`{med['ret_30s']}%` | Shares/1k=`{med['shares_1k']}` | Subs/1k=`{med['subs_1k']}`",
        "",
        "| Episode | Views | VVSA% | AVD% | 3s / 10s / 30s | Shares/1k | Subs/1k | Comments | Hook / Peak | Premise | One Change | Decision |",
        "| --- | ---: | ---: | ---: | --- | ---: | ---: | ---: | --- | ---: | --- | --- |",
    ]
    for r in sorted(eps, key=lambda x: str(x.get("posted_at_ist") or x.get("episode"))):
        ret_str = f"{r.get('ret_3s', '-')}/{r.get('ret_10s', '-')}/{r.get('ret_30s', '-')}"
        tag_str = f"{r.get('hook_type', '-')} / {r.get('peak_emotion', '-')}"
        dec = _recommend(r, med)
        lines.append(
            f"| {r['episode']} | {r.get('views', '-')} | {r.get('viewed_vs_swiped_pct', '-')} | "
            f"{r.get('avg_view_pct', '-')} | {ret_str} | {r.get('shares_per_1k', '-')} | "
            f"{r.get('subs_per_1k', '-')} | {r.get('comments', '-')} | {tag_str} | "
            f"{r.get('premise_score', '-')} | {r.get('one_change_tested', '-')} | {dec} |"
        )
    out_md.write_text("\n".join(lines) + "\n", encoding="utf-8")


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--sync", action="store_true")
    ap.add_argument("--log", default="", help="Episode ID to update")
    ap.add_argument("--views", type=int)
    ap.add_argument("--engaged-views", type=int)
    ap.add_argument("--vvsa", type=float)
    ap.add_argument("--avd-pct", type=float)
    ap.add_argument("--avd-sec", type=float)
    ap.add_argument("--ret-3s", type=float)
    ap.add_argument("--ret-10s", type=float)
    ap.add_argument("--ret-30s", type=float)
    ap.add_argument("--shares", type=int)
    ap.add_argument("--subs", type=int)
    ap.add_argument("--comments", type=int)
    ap.add_argument("--change", default="")
    args = ap.parse_args()

    data = _load_json(DEFAULT_LOG, {"schema_version": "1.0", "episodes": {}})
    if args.sync or not DEFAULT_LOG.exists():
        data = sync_from_analytics(data)

    if args.log:
        ep = args.log.strip()
        row = data.setdefault("episodes", {}).setdefault(ep, {"episode": ep})
        for k, v in _manifest_tags(ep).items():
            if v not in (None, ""):
                row[k] = v
        updates = {
            "views": args.views,
            "engaged_views": args.engaged_views,
            "viewed_vs_swiped_pct": args.vvsa,
            "avg_view_pct": args.avd_pct,
            "avg_view_duration_s": args.avd_sec,
            "ret_3s": args.ret_3s,
            "ret_10s": args.ret_10s,
            "ret_30s": args.ret_30s,
            "shares": args.shares,
            "subs_gained": args.subs,
            "comments": args.comments,
        }
        for k, v in updates.items():
            if v is not None:
                row[k] = v
        if args.change:
            row["one_change_tested"] = args.change
        row["shares_per_1k"] = _per_1k(_num(row.get("shares")), _num(row.get("views")))
        row["subs_per_1k"] = _per_1k(_num(row.get("subs_gained")), _num(row.get("views")))
        data["updated_at_utc"] = datetime.now(timezone.utc).isoformat()

    DEFAULT_LOG.write_text(json.dumps(data, indent=2), encoding="utf-8")
    write_markdown(data, DEFAULT_MD)
    print(f"LEARNING LOG UPDATED: {DEFAULT_LOG} | {DEFAULT_MD} (episodes={len(data.get('episodes') or {})})")
    return 0


if __name__ == "__main__":
    sys.exit(main())
