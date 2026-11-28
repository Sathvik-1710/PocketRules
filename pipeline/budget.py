#!/usr/bin/env python3
"""
Pocket Rules – API Budget Guard & Ledger
========================================
Enforces the ₹1,000/month hard cap, 87% soft ceiling, degrade ladder,
per-episode caps, and append-only ledger (pipeline/data/api_ledger.json).

Usage:
  python pipeline/budget.py --report
  python pipeline/budget.py --test-block
"""

import argparse
import datetime as dt
import json
import sys
from pathlib import Path

PIPELINE_DIR = Path(__file__).resolve().parent
BUDGET_FILE  = PIPELINE_DIR / "budget.json"
LEDGER_FILE  = PIPELINE_DIR / "data" / "api_ledger.json"


class BudgetBlocked(RuntimeError):
    """Raised when a preflight check or ladder rule blocks a paid API call."""


def load_budget() -> dict:
    if not BUDGET_FILE.exists():
        raise BudgetBlocked(f"❌ Missing {BUDGET_FILE}. Create it before making paid API calls.")
    return json.loads(BUDGET_FILE.read_text(encoding="utf-8"))


def load_ledger() -> list:
    if not LEDGER_FILE.exists():
        return []
    return json.loads(LEDGER_FILE.read_text(encoding="utf-8"))


def save_ledger(entries: list) -> None:
    LEDGER_FILE.parent.mkdir(parents=True, exist_ok=True)
    LEDGER_FILE.write_text(json.dumps(entries, indent=2), encoding="utf-8")


def current_month_str(now: dt.datetime | None = None) -> str:
    return (now or dt.datetime.now()).strftime("%Y-%m")


def month_spend_usd(entries: list, month: str | None = None) -> float:
    m = month or current_month_str()
    return sum(float(e.get("cost_usd", 0.0)) for e in entries if e.get("month") == m)


def episode_spend_usd(entries: list, slug: str, month: str | None = None) -> float:
    m = month or current_month_str()
    return sum(
        float(e.get("cost_usd", 0.0))
        for e in entries
        if e.get("month") == m and e.get("slug") == slug
    )


def get_model_prices(cfg: dict, model: str) -> tuple[float, float]:
    prices = cfg.get("prices_usd_per_mtok", {}).get(model)
    if not prices or prices.get("input") is None or prices.get("output") is None:
        raise BudgetBlocked(
            f"❌ Price missing for '{model}' in {BUDGET_FILE}.\n"
            "   Fill in input/output $/1M tokens from the Anthropic Console pricing page before running paid calls."
        )
    return float(prices["input"]), float(prices["output"])


def compute_cost_usd(cfg: dict, model: str, usage: dict) -> float:
    pin, pout = get_model_prices(cfg, model)
    inp    = int(usage.get("input_tokens", 0) or 0)
    out    = int(usage.get("output_tokens", 0) or 0)
    cread  = int(usage.get("cache_read_input_tokens", 0) or 0)
    cwrite = int(usage.get("cache_creation_input_tokens", 0) or 0)
    return (inp * pin + cread * pin * 0.1 + cwrite * pin * 1.25 + out * pout) / 1_000_000.0


def evaluate_ladder(cfg: dict, entries: list, kind: str = "short", now: dt.datetime | None = None) -> dict:
    """
    Degrade ladder:
      - >= 100% hard cap         -> hard stop
      - > 90% hard cap           -> stop all paid calls; use queued scripts; tell Rosh
      - > 80% hard cap           -> Shorts only, max 1 rewrite, downgrade Opus -> Sonnet
      - > 60% before day 15      -> pause long-form, downgrade Opus -> Sonnet
    """
    now = now or dt.datetime.now()
    hard_cap     = float(cfg["hard_cap_usd"])
    soft_ceiling = hard_cap * float(cfg.get("soft_ceiling_pct", 0.87))
    spent        = month_spend_usd(entries, current_month_str(now))
    pct          = (spent / hard_cap) if hard_cap > 0 else 1.0

    state = {
        "spent_usd": spent,
        "hard_cap_usd": hard_cap,
        "soft_ceiling_usd": soft_ceiling,
        "pct": pct,
        "max_rewrites": 2,
        "downgrade_opus": False,
        "allow_long_form": True,
        "allow_paid": True,
        "reason": "ok",
    }

    if spent >= hard_cap:
        state.update(allow_paid=False, allow_long_form=False, max_rewrites=0,
                     reason=f"Hard cap reached (${spent:.4f} / ${hard_cap:.2f}).")
    elif pct > 0.90:
        state.update(allow_paid=False, allow_long_form=False, max_rewrites=0,
                     reason=f"Month spend >90% (${spent:.4f} / ${hard_cap:.2f}). Stop paid calls; use queued scripts and tell Rosh.")
    elif pct > 0.80:
        state.update(allow_long_form=False, max_rewrites=1, downgrade_opus=True,
                     reason="Month spend >80%: Shorts only, max 1 rewrite, Opus downgraded to Sonnet.")
    elif pct > 0.60 and now.day < 15:
        state.update(allow_long_form=False, downgrade_opus=True,
                     reason="Month spend >60% before day 15: long-form paused, Opus downgraded to Sonnet.")

    if not state["allow_paid"]:
        raise BudgetBlocked(f"🛑 BLOCKED by budget ladder: {state['reason']}")
    if kind == "long_form" and not state["allow_long_form"]:
        raise BudgetBlocked(f"🛑 BLOCKED long-form by budget ladder: {state['reason']}")

    return state


def resolve_model(cfg: dict, role: str, ladder_state: dict) -> str:
    model = cfg["models"][role]
    if ladder_state.get("downgrade_opus") and "opus" in model:
        downgraded = cfg["models"].get("downgrade_opus_to", "claude-sonnet-5-5")
        print(f"⚠  Budget ladder downgrade: {model} → {downgraded}")
        return downgraded
    return model


def preflight(
    slug: str,
    purpose: str,
    model: str,
    input_tokens_est: int,
    max_tokens: int,
    kind: str = "short",
    cfg: dict | None = None,
    entries: list | None = None,
    now: dt.datetime | None = None,
) -> float:
    """Estimate worst-case cost and block BEFORE calling the API if any cap would be crossed."""
    cfg     = cfg or load_budget()
    entries = entries if entries is not None else load_ledger()
    ladder  = evaluate_ladder(cfg, entries, kind=kind, now=now)

    pin, pout = get_model_prices(cfg, model)
    worst_case = (input_tokens_est * pin + max_tokens * pout) / 1_000_000.0

    soft_ceiling = ladder["soft_ceiling_usd"]
    m_spent      = ladder["spent_usd"]
    if m_spent + worst_case > soft_ceiling:
        raise BudgetBlocked(
            f"🛑 BLOCKED preflight ({purpose}): month spend ${m_spent:.4f} + worst-case ${worst_case:.4f} "
            f"exceeds 87% soft ceiling (${soft_ceiling:.4f})."
        )

    ep_cap   = float(cfg["episode_caps_usd"][kind])
    ep_spent = episode_spend_usd(entries, slug, current_month_str(now))
    if ep_spent + worst_case > ep_cap:
        raise BudgetBlocked(
            f"🛑 BLOCKED preflight ({purpose}): episode '{slug}' spend ${ep_spent:.4f} + worst-case ${worst_case:.4f} "
            f"exceeds {kind} cap (${ep_cap:.2f})."
        )

    return worst_case


def record_call(
    slug: str,
    purpose: str,
    model: str,
    usage: dict,
    status: str = "ok",
    cfg: dict | None = None,
) -> dict:
    cfg     = cfg or load_budget()
    entries = load_ledger()
    now     = dt.datetime.now()
    month   = current_month_str(now)

    try:
        cost = compute_cost_usd(cfg, model, usage)
    except BudgetBlocked:
        cost = 0.0

    prev_total = month_spend_usd(entries, month)
    new_total  = round(prev_total + cost, 6)

    entry = {
        "timestamp": now.isoformat(timespec="seconds"),
        "month": month,
        "slug": slug,
        "purpose": purpose,
        "model": model,
        "input_tokens": int(usage.get("input_tokens", 0) or 0),
        "output_tokens": int(usage.get("output_tokens", 0) or 0),
        "cost_usd": round(cost, 6),
        "month_total_usd": new_total,
        "status": status,
    }
    entries.append(entry)
    save_ledger(entries)
    return entry


def estimate_episode_cost_usd(cfg: dict) -> float | None:
    """Estimate 1 Short episode cost (Opus draft ~3k in / 900 out; Sonnet fact_check if enabled)."""
    try:
        d_in, d_out = get_model_prices(cfg, cfg["models"]["draft"])
        est = (3000 * d_in + 900 * d_out) / 1_000_000.0
        if cfg.get("fact_check_enabled"):
            f_in, f_out = get_model_prices(cfg, cfg["models"]["fact_check"])
            est += (800 * f_in + 300 * f_out) / 1_000_000.0
        return est
    except BudgetBlocked:
        return None


def print_report(call_cost_usd: float = 0.0, cfg: dict | None = None, entries: list | None = None) -> None:
    cfg     = cfg or load_budget()
    entries = entries if entries is not None else load_ledger()
    rate    = float(cfg.get("inr_per_usd", 86.0))
    cap_usd = float(cfg["hard_cap_usd"])
    cap_inr = float(cfg["inr_cap"])
    soft    = cap_usd * float(cfg.get("soft_ceiling_pct", 0.87))

    m_usd = month_spend_usd(entries)
    m_inr = m_usd * rate
    pct   = (m_usd / cap_usd * 100.0) if cap_usd > 0 else 0.0
    rem_usd = max(0.0, soft - m_usd)
    rem_inr = rem_usd * rate
    ep_est  = estimate_episode_cost_usd(cfg)
    ep_str  = f"${ep_est:.4f} (₹{ep_est * rate:.2f})" if ep_est is not None else "N/A (prices null in budget.json)"

    print(
        f"💰 Budget Report | Call: ${call_cost_usd:.4f} (₹{call_cost_usd * rate:.2f}) | "
        f"Est/episode: {ep_str} | "
        f"Month: ₹{m_inr:.2f} / ₹{cap_inr:.0f} ({pct:.1f}%) | "
        f"Remaining to 87% soft ceiling: ${rem_usd:.4f} (₹{rem_inr:.2f})"
    )
    if pct >= 70.0:
        print(f"⚠  WARNING: Month spend is at {pct:.1f}% (>= 70% of ${cap_usd:.2f} hard cap)!")


def run_block_test() -> int:
    """Offline proof that preflight blocks a call when the 87% soft ceiling would be crossed."""
    sample_cfg = {
        "inr_cap": 1000,
        "inr_per_usd": 86.0,
        "hard_cap_usd": 11.62,
        "soft_ceiling_pct": 0.87,
        "episode_caps_usd": {"short": 0.30, "long_form": 1.50},
        "models": {"draft": "claude-opus-5-5", "downgrade_opus_to": "claude-sonnet-5-5"},
        "prices_usd_per_mtok": {
            "claude-opus-5-5": {"input": 4.0, "output": 20.0},
            "claude-sonnet-5-5": {"input": 2.0, "output": 10.0},
        },
    }
    now = dt.datetime.now()
    m = current_month_str(now)
    # 86% spent -> soft ceiling is 87% ($10.1094); a call needing ~$0.05+ must be blocked
    near_cap_entries = [{"month": m, "slug": "prev", "cost_usd": 10.09}]
    try:
        preflight(
            slug="test_ep",
            purpose="draft",
            model="claude-opus-5-5",
            input_tokens_est=4000,
            max_tokens=1200,
            kind="short",
            cfg=sample_cfg,
            entries=near_cap_entries,
            now=now,
        )
        print("❌ TEST FAILED: preflight did not block over-ceiling call!")
        return 1
    except BudgetBlocked as e:
        print(f"✅ TEST PASS (blocked as expected): {e}")
        return 0


def main():
    ap = argparse.ArgumentParser(description="Pocket Rules API Budget Guard & Report")
    ap.add_argument("--report", action="store_true", help="Print current month spend vs cap")
    ap.add_argument("--test-block", action="store_true", help="Run dry-run cap-blocking proof")
    args = ap.parse_args()

    if args.test_block:
        sys.exit(run_block_test())
    if args.report:
        print_report()
        sys.exit(0)
    ap.print_help()


if __name__ == "__main__":
    main()
