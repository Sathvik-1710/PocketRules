#!/usr/bin/env python3
"""
Pocket Rules – T13 Weekly Loop (`pipeline/analytics/weekly_report.py`)
======================================================================
Plain Python, zero LLM/Claude calls, read-only reporting.
Reads merged analytics (`data/analytics_latest.json` or `data/mock/analytics_latest.json` in --mock)
and writes:
  - `weekly_report.md`: per-episode platform table, `too new` flags, retention + hook leaks,
    top & bottom 3 by shares/view and avg % viewed, and variable breakdown table
    (format, hook_type, setting, pacing, outro) with sample size n, mean, and median.
    Displays `n < 50 videos: directional only` banner when comparable n < 50.
  - `learnings.json`: candidate proposals with status="proposed" (never auto-applied).

Handles safely: zero data, 1 video, ties, viral outliers, division by zero (views=0),
missing platforms, and <48h `too_new` exclusion.

Usage:
  python weekly_report.py [--mock] [--input path] [--out-md path] [--out-learnings path]
"""

from __future__ import annotations

import argparse
import json
import statistics
from pathlib import Path
from typing import Any

from common import (
    DEFAULT_ANALYTICS_LATEST,
    DEFAULT_LOG_DIR,
    MOCK_ANALYTICS_LATEST,
    MOCK_OUTLIERS_MD,
    ROOT,
    SCHEMA_VERSION,
    format_timestamps,
    log_msg,
)

DEFAULT_WEEKLY_MD = ROOT / "data" / "weekly_report.md"
DEFAULT_LEARNINGS = ROOT / "data" / "learnings.json"
DEFAULT_OUTLIERS_MD = ROOT / "data" / "competitor_outliers.md"

MOCK_WEEKLY_MD = ROOT / "data" / "mock" / "weekly_report.md"
MOCK_LEARNINGS = ROOT / "data" / "mock" / "learnings.json"

VARIABLES = ("format", "hook_type", "setting", "pacing", "outro")


def _safe_div(num: float | int | None, den: float | int | None) -> float | None:
    if num is None or den is None or float(den) == 0.0:
        return None
    return float(num) / float(den)


def _fmt_num(val: float | int | None, digits: int = 1, suffix: str = "") -> str:
    if val is None:
        return "N/A"
    if isinstance(val, int) or digits == 0:
        return f"{int(round(val))}{suffix}"
    return f"{val:.{digits}f}{suffix}"


def _fmt_pct(val: float | None, digits: int = 2) -> str:
    if val is None:
        return "N/A"
    return f"{val * 100:.{digits}f}%"


def _extract_episode_stats(ep_id: str, ep: dict[str, Any]) -> dict[str, Any]:
    """Extract normalized per-episode metrics across available platforms safely."""
    plats = ep.get("platforms") or {}
    yt = (plats.get("youtube") or {}).get("metrics") or {}
    ig = (plats.get("instagram") or {}).get("metrics") or {}
    fb = (plats.get("facebook") or {}).get("metrics") or {}

    yt_views = yt.get("views")
    yt_shares = yt.get("shares")
    yt_avg_pct = yt.get("averageViewPercentage")
    yt_spv = _safe_div(yt_shares, yt_views)

    ig_views = ig.get("views")
    ig_shares = ig.get("shares")
    ig_skip = ig.get("reels_skip_rate")
    ig_spv = _safe_div(ig_shares, ig_views)

    fb_views = fb.get("blue_reels_play_count") or fb.get("total_video_views")

    # Best cross-platform shares_per_view for unified ranking (prefer YT when present, else IG)
    primary_spv = yt_spv if yt_spv is not None else ig_spv
    primary_views = yt_views if yt_views is not None else (ig_views if ig_views is not None else fb_views)

    ret = ep.get("retention") or yt.get("retention_summary") or {}

    return {
        "episode_id": ep_id,
        "title": ep.get("title") or ep_id,
        "excluded": bool(ep.get("excluded_from_comparisons") or ep.get("too_new")),
        "posted_at_ist": ep.get("posted_at_ist") or "unknown",
        "format": ep.get("format") or "(unset)",
        "hook_type": ep.get("hook_type") or "(unset)",
        "setting": ep.get("setting") or "(unset)",
        "pacing": ep.get("pacing") or "(unset)",
        "outro": ep.get("outro") or "(unset)",
        "yt_views": yt_views,
        "yt_avg_pct": yt_avg_pct,
        "yt_spv": yt_spv,
        "yt_null": (plats.get("youtube") or {}).get("null_reason"),
        "ig_views": ig_views,
        "ig_skip_rate": ig_skip,
        "ig_spv": ig_spv,
        "ig_null": (plats.get("instagram") or {}).get("null_reason"),
        "fb_views": fb_views,
        "fb_null": (plats.get("facebook") or {}).get("null_reason"),
        "primary_spv": primary_spv,
        "primary_views": primary_views,
        "retention": ret,
    }


def _top_bottom_3(items: list[dict[str, Any]], key: str) -> tuple[list[dict[str, Any]], list[dict[str, Any]]]:
    valid = [it for it in items if not it["excluded"] and it.get(key) is not None]
    if not valid:
        return [], []
    # Deterministic stable ordering: metric descending, then episode_id ascending for ties
    desc = sorted(valid, key=lambda x: (-float(x[key]), x["episode_id"]))
    top3 = desc[:3]
    asc = sorted(valid, key=lambda x: (float(x[key]), x["episode_id"]))
    bottom3 = asc[:3]
    return top3, bottom3


def _mean_median(vals: list[float]) -> tuple[float | None, float | None]:
    if not vals:
        return None, None
    return statistics.mean(vals), statistics.median(vals)


def _confidence_for_n(n: int) -> str:
    if n >= 50:
        return "high"
    if n >= 15:
        return "medium"
    return "low"


def build_learnings(rows: list[dict[str, Any]], comparable_n: int) -> list[dict[str, Any]]:
    """
    Generate deterministic candidate learnings (status="proposed" only; never auto-applied).
    Evaluates one variable at a time across format/hook_type/setting/pacing/outro + hook leaks.
    """
    comp = [r for r in rows if not r["excluded"]]
    if len(comp) < 2:
        return []

    proposals: list[dict[str, Any]] = []

    # 1. Retention hook leak check
    hook_leaks = [r for r in comp if (r.get("retention") or {}).get("hook_leak")]
    if hook_leaks:
        leaked_names = ", ".join(r["episode_id"] for r in hook_leaks[:3])
        proposals.append({
            "hypothesis": "Episodes trailing channel 3s retention median have weaker Frame-0 visual/line hooks.",
            "evidence": f"{len(hook_leaks)}/{len(comp)} comparable episodes flagged hook_leak ({leaked_names}).",
            "n": len(comp),
            "confidence": _confidence_for_n(len(comp)),
            "proposed_change": "Review first-3s hook framing on next single script (do not batch-edit existing queue).",
            "status": "proposed",
        })

    # 2. One-variable comparisons using median primary_views or yt_avg_pct (outlier-resistant)
    for var in VARIABLES:
        groups: dict[str, list[dict[str, Any]]] = {}
        for r in comp:
            val = r.get(var)
            if val and val != "(unset)":
                groups.setdefault(val, []).append(r)
        # Need >= 2 groups with at least 1 numeric view count
        scored = []
        for gval, members in groups.items():
            views_list = [float(m["primary_views"]) for m in members if m.get("primary_views") is not None]
            avg_list = [float(m["yt_avg_pct"]) for m in members if m.get("yt_avg_pct") is not None]
            if views_list:
                _, med_v = _mean_median(views_list)
                scored.append((gval, len(members), med_v, statistics.median(avg_list) if avg_list else None))
        if len(scored) >= 2:
            scored.sort(key=lambda x: (-x[2], -x[1], x[0]))
            best = scored[0]
            worst = scored[-1]
            if best[2] > worst[2]:
                total_var_n = sum(x[1] for x in scored)
                proposals.append({
                    "hypothesis": f"Testing {var}='{best[0]}' outperforms '{worst[0]}' on median views ({best[2]:.0f} vs {worst[2]:.0f}).",
                    "evidence": f"{var} '{best[0]}' (n={best[1]}, median_views={best[2]:.0f}) vs '{worst[0]}' (n={worst[1]}, median_views={worst[2]:.0f}).",
                    "n": total_var_n,
                    "confidence": _confidence_for_n(total_var_n),
                    "proposed_change": f"One-variable test: prioritize {var}='{best[0]}' in next batch (Rosh approves in SYNC.md).",
                    "status": "proposed",
                })

    return proposals


def generate_weekly_report(
    latest_path: Path = DEFAULT_ANALYTICS_LATEST,
    out_md_path: Path = DEFAULT_WEEKLY_MD,
    out_learnings_path: Path = DEFAULT_LEARNINGS,
    outliers_md_path: Path = DEFAULT_OUTLIERS_MD,
    is_mock: bool = False,
    log_dir: Path = DEFAULT_LOG_DIR,
) -> tuple[str, list[dict[str, Any]]]:
    """Build weekly_report.md + learnings.json deterministically from analytics_latest.json."""
    ts_utc, ts_ist = format_timestamps()
    if latest_path.exists():
        data = json.loads(latest_path.read_text(encoding="utf-8"))
    else:
        data = {"schema_version": SCHEMA_VERSION, "mode": "mock" if is_mock else "live", "episodes": {}}

    raw_episodes = data.get("episodes") or {}
    rows = [_extract_episode_stats(ep_id, ep) for ep_id, ep in sorted(raw_episodes.items())]

    # Enforce mock isolation defensively if live mode encounters mock-tagged platform rows
    if not is_mock and raw_episodes:
        filtered_rows = []
        for r in rows:
            plats = (raw_episodes[r["episode_id"]].get("platforms") or {})
            if plats and all(p.get("is_mock") for p in plats.values()):
                continue
            filtered_rows.append(r)
        rows = filtered_rows

    comparable = [r for r in rows if not r["excluded"]]
    too_new_list = [r for r in rows if r["excluded"]]
    n_comp = len(comparable)

    lines: list[str] = [
        f"# Pocket Rules Weekly Report ({'MOCK' if is_mock else 'LIVE'})",
        "",
        f"> Generated: {ts_ist} IST (`{ts_utc}` UTC) | Schema v{data.get('schema_version', SCHEMA_VERSION)}",
    ]
    if n_comp < 50:
        lines.append(f"> **NOTICE: n < 50 videos: directional only** (comparable n = {n_comp}, excluded too-new = {len(too_new_list)})")
    else:
        lines.append(f"> Sample size: n = {n_comp} comparable episodes (excluded too-new = {len(too_new_list)})")
    lines.append("")

    # 1. Per-episode table per platform
    lines.append("## 1. Per-Episode Platform Summary")
    lines.append("")
    if not rows:
        lines.append("_No episode analytics recorded yet (`n = 0`). Publish & run weekly collector to populate._")
        lines.append("")
    else:
        lines.append("| Episode | Title | Status | YT Views | YT Avg% | YT Shares/View | IG Views | IG Shares/View | IG Skip% | FB Plays | Retention (1s / 3s / End / Drop) |")
        lines.append("|---|---|---|---|---|---|---|---|---|---|---|")
        for r in rows:
            status = "TOO NEW (<48h)" if r["excluded"] else "Comparable"
            yt_v = _fmt_num(r["yt_views"], 0) if r["yt_views"] is not None else (r["yt_null"] or "missing")
            yt_p = _fmt_num(r["yt_avg_pct"], 1, "%") if r["yt_avg_pct"] is not None else "N/A"
            yt_s = _fmt_pct(r["yt_spv"], 2) if r["yt_spv"] is not None else "N/A"

            ig_v = _fmt_num(r["ig_views"], 0) if r["ig_views"] is not None else (r["ig_null"] or "missing")
            ig_s = _fmt_pct(r["ig_spv"], 2) if r["ig_spv"] is not None else "N/A"
            ig_k = _fmt_pct(r["ig_skip_rate"], 1) if r["ig_skip_rate"] is not None else "N/A"

            fb_v = _fmt_num(r["fb_views"], 0) if r["fb_views"] is not None else (r["fb_null"] or "disabled/missing")

            ret = r["retention"] or {}
            if ret:
                leak_tag = " **HOOK LEAK**" if ret.get("hook_leak") else ""
                ret_str = (
                    f"{_fmt_pct(ret.get('retention_1s'), 0)} / "
                    f"{_fmt_pct(ret.get('retention_3s'), 0)} / "
                    f"{_fmt_pct(ret.get('retention_end'), 0)} / "
                    f"{_fmt_num(ret.get('biggest_drop_pct'), 1, '%')}@{_fmt_num(ret.get('biggest_drop_sec'), 1, 's')}{leak_tag}"
                )
            else:
                ret_str = "N/A"

            title_esc = str(r["title"]).replace("|", "\\|")
            lines.append(f"| `{r['episode_id']}` | {title_esc} | {status} | {yt_v} | {yt_p} | {yt_s} | {ig_v} | {ig_s} | {ig_k} | {fb_v} | {ret_str} |")
        lines.append("")

    # 2. Too-new notice
    if too_new_list:
        lines.append("### Videos Flagged `too new` (< 48h — excluded from comparisons)")
        for r in too_new_list:
            lines.append(f"- `{r['episode_id']}` ({r['title']}) — posted {r['posted_at_ist']}")
        lines.append("")

    # 3. Top and Bottom 3 rankings
    lines.append("## 2. Top & Bottom 3 Comparable Episodes")
    lines.append("")
    top_spv, bot_spv = _top_bottom_3(comparable, "primary_spv")
    lines.append("### By Shares per View")
    if not top_spv:
        lines.append("- _Insufficient non-zero view data (`N/A`)._")
    else:
        lines.append("- **Top 3:** " + "; ".join(f"`{r['episode_id']}` ({_fmt_pct(r['primary_spv'], 2)})" for r in top_spv))
        lines.append("- **Bottom 3:** " + "; ".join(f"`{r['episode_id']}` ({_fmt_pct(r['primary_spv'], 2)})" for r in bot_spv))
    lines.append("")

    top_avg, bot_avg = _top_bottom_3(comparable, "yt_avg_pct")
    lines.append("### By Average Percentage Viewed (YouTube)")
    if not top_avg:
        lines.append("- _No comparable YouTube percentage-viewed data yet (`N/A`)._")
    else:
        lines.append("- **Top 3:** " + "; ".join(f"`{r['episode_id']}` ({_fmt_num(r['yt_avg_pct'], 1, '%')})" for r in top_avg))
        lines.append("- **Bottom 3:** " + "; ".join(f"`{r['episode_id']}` ({_fmt_num(r['yt_avg_pct'], 1, '%')})" for r in bot_avg))
    lines.append("")

    # 4. Variable table (mean & median side-by-side + sample size n)
    lines.append("## 3. Performance by Variable (Mean & Median side-by-side)")
    lines.append("")
    if not comparable:
        lines.append("_No comparable episodes yet (`n = 0`)._")
        lines.append("")
    else:
        lines.append("| Variable | Value | n | Views (Mean / Median) | YT Avg% (Mean / Median) | Shares/View (Mean / Median) |")
        lines.append("|---|---|---|---|---|---|")
        for var in VARIABLES:
            groups: dict[str, list[dict[str, Any]]] = {}
            for r in comparable:
                groups.setdefault(r[var], []).append(r)
            for gval, members in sorted(groups.items(), key=lambda kv: (-len(kv[1]), kv[0])):
                n = len(members)
                v_mean, v_med = _mean_median([float(m["primary_views"]) for m in members if m.get("primary_views") is not None])
                a_mean, a_med = _mean_median([float(m["yt_avg_pct"]) for m in members if m.get("yt_avg_pct") is not None])
                s_mean, s_med = _mean_median([float(m["primary_spv"]) for m in members if m.get("primary_spv") is not None])
                gval_esc = str(gval).replace("|", "\\|")
                lines.append(
                    f"| `{var}` | {gval_esc} | n={n} | "
                    f"{_fmt_num(v_mean, 0)} / {_fmt_num(v_med, 0)} | "
                    f"{_fmt_num(a_mean, 1, '%')} / {_fmt_num(a_med, 1, '%')} | "
                    f"{_fmt_pct(s_mean, 2)} / {_fmt_pct(s_med, 2)} |"
                )
        lines.append("")

    # 5. Competitor outliers reference
    lines.append("## 4. Competitor Outliers Reference")
    if outliers_md_path.exists():
        outlier_rows = [l for l in outliers_md_path.read_text(encoding="utf-8").splitlines() if l.startswith("| ") and not l.startswith("| Multiple") and not l.startswith("| —")]
        lines.append(f"- Source: `{outliers_md_path.name}` ({len(outlier_rows)} outliers >= 2.0x)")
        for ol in outlier_rows[:5]:
            lines.append(f"  - {ol}")
    else:
        lines.append("- _No competitor outlier file generated yet._")
    lines.append("")

    # 6. Proposed learnings (human-approved only; never auto-applied)
    learnings = build_learnings(rows, n_comp)
    lines.append("## 5. Candidate Learnings (Status: `proposed` — human approval required)")
    if not learnings:
        lines.append("- _Not enough comparable data to propose variable changes (`n < 2`)._")
    else:
        for i, item in enumerate(learnings, 1):
            lines.append(f"{i}. **[{item['confidence']} | n={item['n']} | status={item['status']}]** {item['hypothesis']}")
            lines.append(f"   - Evidence: {item['evidence']}")
            lines.append(f"   - Proposed change: {item['proposed_change']}")
    lines.append("")

    report_md = "\n".join(lines)
    out_md_path.parent.mkdir(parents=True, exist_ok=True)
    out_md_path.write_text(report_md, encoding="utf-8")

    out_learnings_path.parent.mkdir(parents=True, exist_ok=True)
    out_learnings_path.write_text(json.dumps(learnings, indent=2) + "\n", encoding="utf-8")

    log_msg(f"[weekly_report] Wrote {out_md_path} and {out_learnings_path} (n={n_comp}, proposals={len(learnings)}).", log_dir=log_dir)
    return report_md, learnings


def main() -> int:
    ap = argparse.ArgumentParser(description="Pocket Rules T13 Weekly Report Generator (Plain Python, no LLM)")
    ap.add_argument("--mock", action="store_true", help="Read/write inside data/mock/ only")
    ap.add_argument("--input", type=Path, default=None)
    ap.add_argument("--out-md", type=Path, default=None)
    ap.add_argument("--out-learnings", type=Path, default=None)
    ap.add_argument("--print", dest="print_stdout", action="store_true", help="Print generated markdown report")
    args = ap.parse_args()

    if args.mock:
        inp = args.input or MOCK_ANALYTICS_LATEST
        out_md = args.out_md or MOCK_WEEKLY_MD
        out_lrn = args.out_learnings or MOCK_LEARNINGS
        outliers_md = MOCK_OUTLIERS_MD
    else:
        inp = args.input or DEFAULT_ANALYTICS_LATEST
        out_md = args.out_md or DEFAULT_WEEKLY_MD
        out_lrn = args.out_learnings or DEFAULT_LEARNINGS
        outliers_md = DEFAULT_OUTLIERS_MD

    md_text, _ = generate_weekly_report(
        latest_path=inp,
        out_md_path=out_md,
        out_learnings_path=out_lrn,
        outliers_md_path=outliers_md,
        is_mock=args.mock,
    )
    if args.print_stdout:
        print(md_text)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
