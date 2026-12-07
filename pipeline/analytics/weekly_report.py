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
DEFAULT_HOOK_SWIPE = ROOT / "data" / "hook_swipe_file.json"
DEFAULT_PUBLISHED = ROOT / "data" / "published.json"
DEFAULT_OUTLIERS_MD = ROOT / "data" / "competitor_outliers.md"
DEFAULT_EXPERIMENTS = Path(__file__).resolve().parent / "config" / "experiments.json"
DEFAULT_VERDICTS_DIR = Path(__file__).resolve().parent / "verdicts"

MOCK_WEEKLY_MD = ROOT / "data" / "mock" / "weekly_report.md"
MOCK_LEARNINGS = ROOT / "data" / "mock" / "learnings.json"
MOCK_HOOK_SWIPE = ROOT / "data" / "mock" / "hook_swipe_file.json"
MOCK_PUBLISHED = ROOT / "pipeline" / "analytics" / "tests" / "fixtures" / "published_mock.json"
MOCK_VERDICTS_DIR = ROOT / "data" / "mock" / "verdicts"

VARIABLES = ("format", "hook_type", "lighting_preset", "setting", "pacing")


def _load_v6_meta(ep_id: str) -> dict[str, Any]:
    meta_p = ROOT / "v6_studio" / "code" / "src" / "videos" / ep_id / "meta.json"
    if not meta_p.exists():
        return {}
    try:
        return json.loads(meta_p.read_text(encoding="utf-8"))
    except Exception:
        return {}


def _load_published_map(pub_path: Path) -> dict[str, Any]:
    if not pub_path.exists():
        return {}
    try:
        return json.loads(pub_path.read_text(encoding="utf-8"))
    except Exception:
        return {}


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


def _fmt_skip(val: float | None, digits: int = 1) -> str:
    if val is None:
        return "N/A"
    pct = float(val) * 100.0 if 0.0 <= float(val) <= 1.0 else float(val)
    return f"{pct:.{digits}f}%"


def _extract_episode_stats(ep_id: str, ep: dict[str, Any], pub_entry: dict[str, Any] | None = None) -> dict[str, Any]:
    """Extract normalized per-episode metrics across available platforms + v6 meta.json safely."""
    plats = ep.get("platforms") or {}
    yt = (plats.get("youtube") or {}).get("metrics") or {}
    ig = (plats.get("instagram") or {}).get("metrics") or {}
    fb = (plats.get("facebook") or {}).get("metrics") or {}
    v6_meta = _load_v6_meta(ep_id)
    pub = pub_entry or {}

    yt_views = yt.get("views")
    yt_likes = yt.get("likes")
    yt_comments = yt.get("comments")
    yt_shares = yt.get("shares")
    yt_avg_pct = yt.get("averageViewPercentage")
    yt_subs = yt.get("subscribersGained")
    yt_spv = _safe_div(yt_shares, yt_views)
    yt_like_pct = (_safe_div(yt_likes, yt_views) * 100.0) if (yt_likes is not None and yt_views) else None
    yt_cs_pct = (
        _safe_div((yt_comments or 0) + (yt_shares or 0), yt_views) * 100.0
        if (yt_views and (yt_comments is not None or yt_shares is not None))
        else None
    )
    yt_subs_per_1k = (_safe_div(yt_subs, yt_views) * 1000.0) if (yt_subs is not None and yt_views) else None

    ig_views = ig.get("views")
    ig_shares = ig.get("shares")
    ig_skip = ig.get("reels_skip_rate")
    ig_spv = _safe_div(ig_shares, ig_views)

    fb_views = fb.get("blue_reels_play_count") or fb.get("total_video_views")

    primary_spv = yt_spv if yt_spv is not None else ig_spv
    primary_views = yt_views if yt_views is not None else (ig_views if ig_views is not None else fb_views)

    ret = ep.get("retention") or yt.get("retention_summary") or {}
    stayed_to_watch = ep.get("viewed_vs_swiped_pct")
    if stayed_to_watch is None:
        stayed_to_watch = ret.get("viewed_vs_swiped_pct")
    if stayed_to_watch is None:
        stayed_to_watch = yt.get("viewed_vs_swiped_pct")
    if stayed_to_watch is None and ig_skip is not None:
        skip_pct = float(ig_skip) * 100.0 if 0.0 <= float(ig_skip) <= 1.0 else float(ig_skip)
        stayed_to_watch = round(max(0.0, 100.0 - skip_pct), 2)

    us_avg_sec = yt.get("us_avg_sec_per_view")
    if us_avg_sec is None:
        us_avg_sec = yt.get("averageViewDuration")

    return {
        "episode_id": ep_id,
        "title": v6_meta.get("title") or ep.get("title") or pub.get("title") or ep_id,
        "excluded": bool(ep.get("excluded_from_comparisons") or ep.get("too_new")),
        "posted_at_ist": ep.get("posted_at_ist") or pub.get("posted_at_ist") or "unknown",
        "duration_sec": v6_meta.get("duration_s") or ep.get("duration_sec"),
        "experiment_id": ep.get("experiment_id"),
        "variant": ep.get("variant"),
        "is_paid": bool(ep.get("is_paid", False)),
        "is_7d_mature": bool(ep.get("is_7d_mature", False)),
        "snapshots": ep.get("snapshots") or {},
        "viewed_vs_swiped_pct": ep.get("viewed_vs_swiped_pct"),
        "stayed_to_watch": stayed_to_watch,
        "us_avg_sec_per_view": us_avg_sec,
        "hook_text": v6_meta.get("hook_text") or ep.get("hook_text") or pub.get("hook") or "",
        "hook_type": v6_meta.get("hook_type") or ep.get("hook_type") or "(unset)",
        "lighting_preset": v6_meta.get("lighting_preset") or ep.get("lighting_preset") or "(unset)",
        "shot_cadence_s": v6_meta.get("shot_cadence_s"),
        "f0_hero_pct": v6_meta.get("f0_hero_pct"),
        "format": ep.get("format") or "(unset)",
        "setting": ep.get("setting") or "(unset)",
        "pacing": ep.get("pacing") or "(unset)",
        "outro": ep.get("outro") or "(unset)",
        "yt_views": yt_views,
        "yt_likes": yt_likes,
        "yt_comments": yt_comments,
        "yt_shares": yt_shares,
        "yt_like_pct": yt_like_pct,
        "yt_cs_pct": yt_cs_pct,
        "yt_avg_pct": yt_avg_pct,
        "yt_subs": yt_subs,
        "yt_subs_per_1k": yt_subs_per_1k,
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


def grade_viral_scorecard(row: dict[str, Any]) -> dict[str, Any]:
    """Grade an episode against Rosh's 6-Metric Viral Territory targets (GREEN / YELLOW / RED)."""
    stw = row.get("stayed_to_watch")
    apv = row.get("yt_avg_pct")
    dur = row.get("duration_sec")
    like_pct = row.get("yt_like_pct")
    cs_pct = row.get("yt_cs_pct")

    if stw is None:
        g_stw = "N/A"
    elif float(stw) >= 85.0:
        g_stw = "GREEN"
    elif float(stw) >= 75.0:
        g_stw = "YELLOW"
    else:
        g_stw = "RED"

    if dur is not None and float(dur) < 20.0:
        apv_green, apv_yellow, apv_tier = 100.0, 90.0, "<20s >=100%"
    elif dur is not None and float(dur) < 40.0:
        apv_green, apv_yellow, apv_tier = 90.0, 80.0, "20-40s >=90%"
    else:
        apv_green, apv_yellow, apv_tier = 80.0, 70.0, "40s+ >=80%"

    if apv is None:
        g_apv = "N/A"
    elif float(apv) >= apv_green:
        g_apv = "GREEN"
    elif float(apv) >= apv_yellow:
        g_apv = "YELLOW"
    else:
        g_apv = "RED"

    if like_pct is None:
        g_like = "N/A"
    elif float(like_pct) >= 5.0:
        g_like = "GREEN"
    elif float(like_pct) >= 3.0:
        g_like = "YELLOW"
    else:
        g_like = "RED"

    if cs_pct is None:
        g_cs = "N/A"
    elif float(cs_pct) >= 0.5:
        g_cs = "GREEN"
    elif float(cs_pct) >= 0.25:
        g_cs = "YELLOW"
    else:
        g_cs = "RED"

    checks = [
        ("Viewed vs. Swiped Away", g_stw, f"{float(stw):.1f}% vs >=85%" if stw is not None else "N/A", "Tighten Frame-0 visual hook & mid-action opener"),
        ("Duration-Tiered APV", g_apv, f"{float(apv):.1f}% vs {apv_tier}" if apv is not None else "N/A", "Speed beat cadence & sharpen X-ray cutaway reveal"),
        ("Like-to-View Ratio", g_like, f"{float(like_pct):.2f}% vs >=5.0%" if like_pct is not None else "N/A", "Strengthen emotional payoff & irony twist"),
        ("Comments+Shares Combined", g_cs, f"{float(cs_pct):.2f}% vs >=0.50%" if cs_pct is not None else "N/A", "Add stronger rule paradox / debate-worthy stakes"),
    ]
    grades_list = [g for _, g, _, _ in checks if g != "N/A"]
    if not grades_list:
        overall = "N/A"
    elif "RED" in grades_list:
        overall = "RED"
    elif "YELLOW" in grades_list:
        overall = "YELLOW"
    else:
        overall = "GREEN"

    first_fail = None
    next_lever = None
    for rank_target in ("RED", "YELLOW"):
        for label, g, detail, lever in checks:
            if g == rank_target:
                first_fail = f"{label} [{g}: {detail}]"
                next_lever = lever
                break
        if first_fail:
            break

    return {
        "overall": overall,
        "apv_tier": apv_tier,
        "grades": {
            "stayed_to_watch": g_stw,
            "apv_tiered": g_apv,
            "like_to_view": g_like,
            "comments_shares": g_cs,
        },
        "first_failing_metric": first_fail,
        "next_lever": next_lever,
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


def _load_experiments(experiments_path: Path = DEFAULT_EXPERIMENTS) -> dict[str, Any]:
    if not experiments_path.exists():
        return {}
    try:
        return json.loads(experiments_path.read_text(encoding="utf-8"))
    except Exception:
        return {}


def _median_or_none(vals: list[float | int | None]) -> float | None:
    clean = [float(v) for v in vals if v is not None]
    return statistics.median(clean) if clean else None


def evaluate_experiment(rows: list[dict[str, Any]], exp_cfg: dict[str, Any]) -> dict[str, Any]:
    """
    Apply Verify 1 (7d maturity, length band, no paid, outlier removal, n >= min_valid)
    and Verify 2 (A vs B median lift + <=10% guardrail drops across YT & Meta).
    """
    active_id = exp_cfg.get("active_experiment_id")
    exps = exp_cfg.get("experiments") or {}
    exp = exps.get(active_id) if active_id else None
    if not exp:
        return {"configured": False}

    rules = exp_cfg.get("verify_rules") or {}
    min_valid = int(rules.get("min_valid_per_variant", 7))
    outlier_mult = float(rules.get("outlier_median_multiplier", 5.0))
    max_drop_pct = float(rules.get("guardrail_max_drop_pct", 10.0))
    allow_paid = bool(rules.get("allow_paid_views", False))
    band = exp.get("length_band_sec") or [18, 40]
    target_metric = exp.get("target_metric") or "yt_avg_pct"
    win_thresh = float(exp.get("win_threshold_pct", 5.0))

    ep_set = set(exp.get("episode_ids") or [])
    scoped = [r for r in rows if r.get("experiment_id") == active_id or r["episode_id"] in ep_set]

    valid_by_var: dict[str, list[dict[str, Any]]] = {}
    verify1_rejected: list[dict[str, str]] = []
    outliers_removed: list[dict[str, Any]] = []

    for r in scoped:
        reasons: list[str] = []
        if r["excluded"]:
            reasons.append("too_new_<48h")
        elif not r.get("is_7d_mature"):
            reasons.append("pending_7d_maturity")
        if r.get("is_paid") and not allow_paid:
            reasons.append("paid_views")
        dur = r.get("duration_sec")
        if dur is not None and not (float(band[0]) <= float(dur) <= float(band[1])):
            reasons.append(f"length_{dur}s_outside_{band[0]}-{band[1]}s")
        var = r.get("variant")
        if not var:
            reasons.append("missing_variant")

        if reasons:
            verify1_rejected.append({"episode_id": r["episode_id"], "reasons": ", ".join(reasons)})
            continue
        valid_by_var.setdefault(str(var), []).append(r)

    # Remove extreme view outliers (>= 4 rows in variant & primary_views > outlier_mult * median)
    for var, members in list(valid_by_var.items()):
        med_v = _median_or_none([m.get("primary_views") for m in members])
        if med_v and med_v > 0 and len(members) >= 4:
            kept: list[dict[str, Any]] = []
            for m in members:
                pv = m.get("primary_views")
                if pv is not None and float(pv) > med_v * outlier_mult:
                    outliers_removed.append({"episode_id": m["episode_id"], "variant": var, "views": pv, "variant_median": round(med_v, 1)})
                else:
                    kept.append(m)
            valid_by_var[var] = kept

    variant_stats: dict[str, dict[str, Any]] = {}
    for var, members in sorted(valid_by_var.items()):
        variant_stats[var] = {
            "n": len(members),
            "yt_views": _median_or_none([m.get("yt_views") for m in members]),
            "yt_avg_pct": _median_or_none([m.get("yt_avg_pct") for m in members]),
            "yt_subs_per_1k": _median_or_none([m.get("yt_subs_per_1k") for m in members]),
            "yt_spv": _median_or_none([m.get("yt_spv") for m in members]),
            "viewed_vs_swiped_pct": _median_or_none([m.get("viewed_vs_swiped_pct") for m in members]),
            "ig_views": _median_or_none([m.get("ig_views") for m in members]),
            "ig_skip_rate": _median_or_none([m.get("ig_skip_rate") for m in members]),
            "ig_spv": _median_or_none([m.get("ig_spv") for m in members]),
        }

    # Verify 2 Verdict
    a_st, b_st = variant_stats.get("A"), variant_stats.get("B")
    guardrail_notes: list[str] = []
    if not b_st:
        a_n = a_st["n"] if a_st else 0
        if a_n < min_valid:
            verdict = "BASELINE_COLLECTING"
            reason = f"Baseline cohort collecting ({a_n}/{min_valid} valid 7d-matured episodes in A)."
        else:
            verdict = "BASELINE_READY"
            reason = f"Baseline complete ({a_n}/{min_valid} valid 7d episodes). Ready to propose 1 single-variable B change."
    else:
        a_n, b_n = (a_st["n"] if a_st else 0), b_st["n"]
        if a_n < min_valid or b_n < min_valid:
            verdict = "INCONCLUSIVE"
            reason = f"Verify 1 under minimum sample size (A={a_n}, B={b_n}; need >= {min_valid} valid 7d videos each)."
        else:
            metric_key_map = {
                "youtube_avg_pct": "yt_avg_pct",
                "yt_avg_pct": "yt_avg_pct",
                "youtube_views": "yt_views",
                "yt_views": "yt_views",
                "viewed_vs_swiped_pct": "viewed_vs_swiped_pct",
                "ig_views": "ig_views",
                "ig_spv": "ig_spv",
                "yt_spv": "yt_spv",
            }
            m_key = metric_key_map.get(target_metric, "yt_avg_pct")
            va, vb = a_st.get(m_key), b_st.get(m_key)
            if va is None or vb is None or va == 0:
                verdict = "INCONCLUSIVE"
                reason = f"Missing valid baseline for target metric `{target_metric}`."
            else:
                lift_pct = ((vb - va) / abs(va)) * 100.0
                for g_label, g_key in (("YT avg% viewed", "yt_avg_pct"), ("YT subs/1k", "yt_subs_per_1k"), ("IG shares/view", "ig_spv")):
                    ga, gb = a_st.get(g_key), b_st.get(g_key)
                    if ga and gb is not None:
                        drop_pct = ((ga - gb) / abs(ga)) * 100.0
                        if drop_pct > max_drop_pct:
                            guardrail_notes.append(f"{g_label} dropped {drop_pct:.1f}% (> {max_drop_pct:.0f}% limit)")
                if guardrail_notes:
                    verdict = "REVERT"
                    reason = f"Guardrail violated despite {lift_pct:+.1f}% on `{target_metric}`: " + "; ".join(guardrail_notes)
                elif lift_pct >= win_thresh:
                    verdict = "KEEP"
                    reason = f"B beat A by {lift_pct:+.1f}% on `{target_metric}` (>= {win_thresh:.1f}% threshold) with core guardrails intact."
                elif lift_pct > 0:
                    verdict = "EXTEND"
                    reason = f"B up {lift_pct:+.1f}% on `{target_metric}` (< {win_thresh:.1f}% win threshold); extend 1 week if clean."
                else:
                    verdict = "REVERT"
                    reason = f"B moved {lift_pct:+.1f}% vs A on `{target_metric}`."

    return {
        "configured": True,
        "experiment_id": active_id,
        "week_label": exp.get("week_label") or "week01",
        "name": exp.get("name") or active_id,
        "hypothesis": exp.get("hypothesis") or "",
        "variable_changed": exp.get("variable_changed") or "",
        "target_metric": target_metric,
        "win_threshold_pct": win_thresh,
        "min_valid_per_variant": min_valid,
        "scoped_count": len(scoped),
        "rejected": verify1_rejected,
        "outliers_removed": outliers_removed,
        "variants": variant_stats,
        "verdict": verdict,
        "verdict_reason": reason,
    }


def _compute_ypp_projections(comparable: list[dict[str, Any]], exp_cfg: dict[str, Any]) -> list[str]:
    ypp = exp_cfg.get("ypp_rules_2027") or {}
    sub_goal = int(ypp.get("subscribers", 1000))
    shorts_90d_goal = int(ypp.get("shorts_views_90d", 20_000_000))
    pool_90d_goal = int(ypp.get("shorts_pool_retention_90d", 10_000_000))
    wh_365_goal = int(ypp.get("watch_hours_365d", 8000))

    yt_views_vals = [float(r["yt_views"]) for r in comparable if r.get("yt_views") is not None]
    subs_1k_vals = [float(r["yt_subs_per_1k"]) for r in comparable if r.get("yt_subs_per_1k") is not None]
    avg_pct_vals = [float(r["yt_avg_pct"]) for r in comparable if r.get("yt_avg_pct") is not None]
    dur_vals = [float(r["duration_sec"]) for r in comparable if r.get("duration_sec") is not None]
    ig_views_vals = [float(r["ig_views"]) for r in comparable if r.get("ig_views") is not None]

    lines: list[str] = [
        "## 7. Monthly Projection Table (Low / Base / High) — Feb 1, 2027 YPP Rules",
        "",
        f"- **2027 YPP Gate:** `{sub_goal:,}` subs + (`{wh_365_goal:,}` valid watch hrs/365d OR `{shorts_90d_goal:,}` Shorts views/90d; `{pool_90d_goal:,}`/90d ongoing Shorts pool).",
    ]
    if not yt_views_vals:
        lines.append("- **Inputs (`[measured]`):** `N/A` (0 comparable YouTube episodes recorded yet — projections stay unpopulated until real data lands).")
        lines.append("")
        return lines

    med_yt_v = statistics.median(yt_views_vals)
    med_s1k = statistics.median(subs_1k_vals) if subs_1k_vals else 0.0
    med_pct = statistics.median(avg_pct_vals) if avg_pct_vals else 50.0
    med_dur = statistics.median(dur_vals) if dur_vals else 26.0
    med_ig_v = statistics.median(ig_views_vals) if ig_views_vals else None
    est_avg_watch_hr_per_view = (med_dur * (med_pct / 100.0)) / 3600.0

    lines.append(
        f"- **Inputs `[measured]` (medians across n={len(yt_views_vals)} comparable):** "
        f"YT views/video=`{med_yt_v:,.0f}`, YT avg%=`{med_pct:.1f}%`, Subs/1k=`{med_s1k:.2f}`, "
        f"Duration=`{med_dur:.0f}s`, IG views/reel=`{f'{med_ig_v:,.0f}' if med_ig_v is not None else 'N/A'}`."
    )
    lines.append("")
    lines.append("| Scenario (`[estimated]` @ 30 Shorts/mo) | 30d YT Views | 90d YT Views (vs 20M / 10M) | 30d Subs Added | 90d Watch Hrs | 30d IG Views |")
    lines.append("|---|---|---|---|---|---|")
    for label, mult in (("Low (0.5x)", 0.5), ("Base (1.0x)", 1.0), ("High (2.0x)", 2.0)):
        mo_views = med_yt_v * 30.0 * mult
        views_90d = mo_views * 3.0
        subs_mo = (mo_views / 1000.0) * med_s1k
        wh_90d = views_90d * est_avg_watch_hr_per_view
        ig_mo = f"{med_ig_v * 30.0 * mult:,.0f}" if med_ig_v is not None else "N/A"
        lines.append(
            f"| {label} | {mo_views:,.0f} | {views_90d:,.0f} ({views_90d / shorts_90d_goal * 100:.2f}% / {views_90d / pool_90d_goal * 100:.2f}%) | "
            f"{subs_mo:.1f} | {wh_90d:,.1f}h | {ig_mo} |"
        )
    lines.append("")
    return lines


def _format_experiment_section(exp_res: dict[str, Any]) -> tuple[list[str], str]:
    lines: list[str] = ["## 6. Weekly Experiment Loop — Verify 1 & Verify 2 (YouTube + Meta Unified)", ""]
    if not exp_res.get("configured"):
        lines.append("- _No active experiment configured in `pipeline/analytics/config/experiments.json`._")
        lines.append("")
        return lines, ""

    lines.extend([
        f"- **Experiment:** `{exp_res['experiment_id']}` (`{exp_res['week_label']}`) — {exp_res['name']}",
        f"- **Hypothesis:** {exp_res['hypothesis']}",
        f"- **Variable Changed:** `{exp_res['variable_changed']}` | **Target Metric:** `{exp_res['target_metric']}` (win threshold `>= {exp_res['win_threshold_pct']:.1f}%`)",
        f"- **Verdict (`{exp_res['verdict']}`):** {exp_res['verdict_reason']}",
        "",
        "| Variant | Valid 7d n `[measured]` | YT Views Med | YT Avg% Med | YT Subs/1k Med | YT Viewed/Swiped% | IG Views Med | IG Skip% Med | IG Shares/View Med |",
        "|---|---|---|---|---|---|---|---|---|",
    ])
    vmap = exp_res.get("variants") or {}
    if not vmap:
        lines.append("| (none) | 0 | N/A | N/A | N/A | not collected | N/A | N/A | N/A |")
    else:
        for var, st in sorted(vmap.items()):
            vvs = _fmt_num(st["viewed_vs_swiped_pct"], 1, "%") + " [measured]" if st["viewed_vs_swiped_pct"] is not None else "not collected"
            lines.append(
                f"| `{var}` | {st['n']}/{exp_res['min_valid_per_variant']} | "
                f"{_fmt_num(st['yt_views'], 0)} | {_fmt_num(st['yt_avg_pct'], 1, '%')} | "
                f"{_fmt_num(st['yt_subs_per_1k'], 2)} | {vvs} | "
                f"{_fmt_num(st['ig_views'], 0)} | {_fmt_skip(st['ig_skip_rate'], 1)} | {_fmt_pct(st['ig_spv'], 2)} |"
            )
    lines.append("")

    rej = exp_res.get("rejected") or []
    outl = exp_res.get("outliers_removed") or []
    if rej:
        lines.append(f"- **Verify 1 Pending / Excluded ({len(rej)}):** " + "; ".join(f"`{x['episode_id']}` ({x['reasons']})" for x in rej[:10]))
    if outl:
        lines.append(f"- **Verify 1 Outliers Removed ({len(outl)}):** " + "; ".join(f"`{x['episode_id']}` (variant `{x['variant']}`, views={x['views']} vs med={x['variant_median']})" for x in outl))
    if rej or outl:
        lines.append("")

    verdict_md = "\n".join([
        f"# Verdict: {exp_res['week_label']} (`{exp_res['experiment_id']}`)",
        "",
        f"- **Hypothesis:** {exp_res['hypothesis']}",
        f"- **Single Change:** `{exp_res['variable_changed']}`",
        f"- **Verdict:** `{exp_res['verdict']}` — {exp_res['verdict_reason']}",
        "",
        *lines[6:],
    ])
    return lines, verdict_md


def build_hook_swipe_file(rows: list[dict[str, Any]], ts_utc: str, is_mock: bool) -> dict[str, Any]:
    """Assemble closed-loop hook_swipe_file.json ranked by stayed_to_watch descending."""
    ranked = sorted(
        rows,
        key=lambda r: (
            r.get("stayed_to_watch") is None,
            -(float(r["stayed_to_watch"]) if r.get("stayed_to_watch") is not None else -1.0),
            -(float(r["primary_views"]) if r.get("primary_views") is not None else -1.0),
            r["episode_id"],
        ),
    )
    entries = [
        {
            "episode_id": r["episode_id"],
            "title": r["title"],
            "hook_text": r.get("hook_text") or "",
            "hook_type": r.get("hook_type"),
            "lighting_preset": r.get("lighting_preset"),
            "f0_hero_pct": r.get("f0_hero_pct"),
            "shot_cadence_s": r.get("shot_cadence_s"),
            "stayed_to_watch": r.get("stayed_to_watch"),
            "us_avg_sec_per_view": r.get("us_avg_sec_per_view"),
            "views": r.get("primary_views"),
            "excluded_too_new": r["excluded"],
        }
        for r in ranked
    ]
    return {"schema_version": SCHEMA_VERSION, "mode": "mock" if is_mock else "live", "generated_at_utc": ts_utc, "hooks": entries}


def generate_weekly_report(
    latest_path: Path = DEFAULT_ANALYTICS_LATEST,
    out_md_path: Path = DEFAULT_WEEKLY_MD,
    out_learnings_path: Path = DEFAULT_LEARNINGS,
    outliers_md_path: Path = DEFAULT_OUTLIERS_MD,
    is_mock: bool = False,
    log_dir: Path = DEFAULT_LOG_DIR,
    experiments_path: Path = DEFAULT_EXPERIMENTS,
    verdicts_dir: Path | None = None,
    out_hook_swipe_path: Path | None = None,
    published_path: Path | None = None,
) -> tuple[str, list[dict[str, Any]]]:
    """Build weekly_report.md + learnings.json + hook_swipe_file.json deterministically."""
    ts_utc, ts_ist = format_timestamps()
    if latest_path.exists():
        data = json.loads(latest_path.read_text(encoding="utf-8"))
    else:
        data = {"schema_version": SCHEMA_VERSION, "mode": "mock" if is_mock else "live", "episodes": {}}

    pub_p = published_path or (MOCK_PUBLISHED if is_mock else DEFAULT_PUBLISHED)
    pub_map = _load_published_map(pub_p)

    raw_episodes = data.get("episodes") or {}
    rows = [_extract_episode_stats(ep_id, ep, pub_map.get(ep_id)) for ep_id, ep in sorted(raw_episodes.items())]

    # Enforce mock isolation defensively if live mode encounters mock-tagged platform rows
    if not is_mock and raw_episodes:
        filtered_rows = []
        for r in rows:
            plats = (raw_episodes[r["episode_id"]].get("platforms") or {})
            if plats and all(p.get("is_mock") for p in plats.values()):
                continue
            filtered_rows.append(r)
        rows = filtered_rows

    # Sort primarily by stayed_to_watch descending (None values last, then episode_id)
    rows.sort(
        key=lambda r: (
            r.get("stayed_to_watch") is None,
            -(float(r["stayed_to_watch"]) if r.get("stayed_to_watch") is not None else -1.0),
            r["episode_id"],
        )
    )

    comparable = [r for r in rows if not r["excluded"]]
    too_new_list = [r for r in rows if r["excluded"]]
    n_comp = len(comparable)

    med_stw = _median_or_none([r.get("stayed_to_watch") for r in comparable])
    med_us_sec = _median_or_none([r.get("us_avg_sec_per_view") for r in comparable])

    lines: list[str] = [
        f"# Pocket Rules Weekly Report ({'MOCK' if is_mock else 'LIVE'})",
        "",
        f"> Generated: {ts_ist} IST (`{ts_utc}` UTC) | Schema v{data.get('schema_version', SCHEMA_VERSION)}",
        f"> **Top KPIs:** `stayed_to_watch` median = **{_fmt_num(med_stw, 1, '%')}** | `us_avg_sec_per_view` median = **{_fmt_num(med_us_sec, 1, 's')}**",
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
        lines.append("| Episode | Title | Stayed to Watch | US Avg s/View | Status | YT Views | YT Avg% | YT Shares/View | IG Views | IG Skip% | FB Plays | Retention (1s / 3s / End / Drop) |")
        lines.append("|---|---|---|---|---|---|---|---|---|---|---|---|")
        for r in rows:
            status = "TOO NEW (<48h)" if r["excluded"] else "Comparable"
            stw_s = _fmt_num(r.get("stayed_to_watch"), 1, "%")
            uss_s = _fmt_num(r.get("us_avg_sec_per_view"), 1, "s")
            yt_v = _fmt_num(r["yt_views"], 0) if r["yt_views"] is not None else (r["yt_null"] or "missing")
            yt_p = _fmt_num(r["yt_avg_pct"], 1, "%") if r["yt_avg_pct"] is not None else "N/A"
            yt_s = _fmt_pct(r["yt_spv"], 2) if r["yt_spv"] is not None else "N/A"

            ig_v = _fmt_num(r["ig_views"], 0) if r["ig_views"] is not None else (r["ig_null"] or "missing")
            ig_k = _fmt_skip(r["ig_skip_rate"], 1) if r["ig_skip_rate"] is not None else "N/A"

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
            lines.append(f"| `{r['episode_id']}` | {title_esc} | {stw_s} | {uss_s} | {status} | {yt_v} | {yt_p} | {yt_s} | {ig_v} | {ig_k} | {fb_v} | {ret_str} |")
        lines.append("")

    # 1b. 6-Metric Viral Territory Scorecard (comparable episodes)
    lines.append("## 1b. 6-Metric Viral Territory Scorecard")
    lines.append("")
    if not comparable:
        lines.append("_No comparable episodes yet (`n = 0`)._")
        lines.append("")
    else:
        lines.append("| Episode | Overall | Viewed vs Swiped (`>=85%`) | Duration-Tiered APV | Like/View (`>=5%`) | Comments+Shares (`>=0.5%`) | First Failing Metric (1 Lever to Tune) |")
        lines.append("|---|---|---|---|---|---|---|")
        for r in comparable:
            sc = grade_viral_scorecard(r)
            g = sc["grades"]
            stw_cell = f"{g['stayed_to_watch']} ({_fmt_num(r.get('stayed_to_watch'), 1, '%')})"
            apv_cell = f"{g['apv_tiered']} ({_fmt_num(r.get('yt_avg_pct'), 1, '%')} / {sc['apv_tier']})"
            like_cell = f"{g['like_to_view']} ({_fmt_num(r.get('yt_like_pct'), 2, '%')})"
            cs_cell = f"{g['comments_shares']} ({_fmt_num(r.get('yt_cs_pct'), 2, '%')})"
            fail_cell = sc["first_failing_metric"] or "ALL GREEN — scale winner"
            lines.append(f"| `{r['episode_id']}` | **{sc['overall']}** | {stw_cell} | {apv_cell} | {like_cell} | {cs_cell} | {fail_cell} |")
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

    # 7. Experiment Verify 1/2 (YT + Meta) + Monthly YPP 2027 Projections
    exp_cfg = _load_experiments(experiments_path)
    exp_res = evaluate_experiment(rows, exp_cfg)
    exp_lines, verdict_md = _format_experiment_section(exp_res)
    lines.extend(exp_lines)
    ypp_lines = _compute_ypp_projections(comparable, exp_cfg)
    lines.extend(ypp_lines)

    if verdicts_dir is not None and verdict_md and exp_res.get("configured"):
        verdicts_dir.mkdir(parents=True, exist_ok=True)
        v_path = verdicts_dir / f"{exp_res['week_label']}.md"
        v_path.write_text(verdict_md + "\n" + "\n".join(ypp_lines), encoding="utf-8")

    report_md = "\n".join(lines)
    out_md_path.parent.mkdir(parents=True, exist_ok=True)
    out_md_path.write_text(report_md, encoding="utf-8")

    out_learnings_path.parent.mkdir(parents=True, exist_ok=True)
    out_learnings_path.write_text(json.dumps(learnings, indent=2) + "\n", encoding="utf-8")

    swipe_path = out_hook_swipe_path or (MOCK_HOOK_SWIPE if is_mock else DEFAULT_HOOK_SWIPE)
    swipe_payload = build_hook_swipe_file(rows, ts_utc=ts_utc, is_mock=is_mock)
    swipe_path.parent.mkdir(parents=True, exist_ok=True)
    swipe_path.write_text(json.dumps(swipe_payload, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")

    log_msg(f"[weekly_report] Wrote {out_md_path}, {out_learnings_path}, and {swipe_path} (n={n_comp}, proposals={len(learnings)}).", log_dir=log_dir)
    return report_md, learnings


def main() -> int:
    ap = argparse.ArgumentParser(description="Pocket Rules T13 Weekly Report Generator (Plain Python, no LLM)")
    ap.add_argument("--mock", action="store_true", help="Read/write inside data/mock/ only")
    ap.add_argument("--input", type=Path, default=None)
    ap.add_argument("--out-md", type=Path, default=None)
    ap.add_argument("--out-learnings", type=Path, default=None)
    ap.add_argument("--out-hook-swipe", type=Path, default=None)
    ap.add_argument("--print", dest="print_stdout", action="store_true", help="Print generated markdown report")
    args = ap.parse_args()

    if args.mock:
        inp = args.input or MOCK_ANALYTICS_LATEST
        out_md = args.out_md or MOCK_WEEKLY_MD
        out_lrn = args.out_learnings or MOCK_LEARNINGS
        out_hs = args.out_hook_swipe or MOCK_HOOK_SWIPE
        outliers_md = MOCK_OUTLIERS_MD
        verdicts_dir = MOCK_VERDICTS_DIR
    else:
        inp = args.input or DEFAULT_ANALYTICS_LATEST
        out_md = args.out_md or DEFAULT_WEEKLY_MD
        out_lrn = args.out_learnings or DEFAULT_LEARNINGS
        out_hs = args.out_hook_swipe or DEFAULT_HOOK_SWIPE
        outliers_md = DEFAULT_OUTLIERS_MD
        verdicts_dir = DEFAULT_VERDICTS_DIR

    md_text, _ = generate_weekly_report(
        latest_path=inp,
        out_md_path=out_md,
        out_learnings_path=out_lrn,
        outliers_md_path=outliers_md,
        is_mock=args.mock,
        verdicts_dir=verdicts_dir,
        out_hook_swipe_path=out_hs,
    )
    if args.print_stdout:
        print(md_text)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
