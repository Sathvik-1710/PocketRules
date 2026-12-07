#!/usr/bin/env python3
"""
Pocket Rules – v6 3D Controlled Variation Engine (`pipeline/variation.py`)
==========================================================================
Shuffle-bag picker per v6 3D lever with refill-when-empty and persistent log
at data/variation_log.json (zero legacy 2D stubs, zero spoken CTAs).

Usage:
  python pipeline/variation.py --preview
  python pipeline/variation.py --test-bag
"""

import argparse
import datetime as dt
import json
import random
import sys
from pathlib import Path

ROOT     = Path(__file__).resolve().parent.parent
LOG_FILE = ROOT / "data" / "variation_log.json"

FORMATS = {
    "A": "Paradox Flip: mid-action rule breach -> escalating cost -> 10x code flip -> loop",
    "B": "Spatial Walkthrough: physical space reveals hidden incentive trap -> mechanism cutaway -> loop",
    "C": "Historical Fable: real historical paradox -> crowd mocks -> physical proof wins -> loop",
    "D": "Irony Backfire: smart-looking shortcut triggers brutal opposite penalty -> ledger proof -> loop",
}

AXES = {
    "format":            ["A", "B", "C", "D"],
    "hook_type":         ["visual_contradiction", "number_vs_number", "you_stake"],
    "lighting_preset":   ["night_exterior", "day_exterior", "courtroom_dramatic", "data_stage"],
    "story_source_type": ["historical_fable", "everyday_rule", "price_paradox", "legal_loophole"],
    "twist_beat_sec":    [24, 28, 32, 36],
    "pacing":            ["fast", "medium", "slow-then-fast"],
}


def load_state() -> dict:
    if not LOG_FILE.exists():
        return {"bags": {}, "history": []}
    return json.loads(LOG_FILE.read_text(encoding="utf-8"))


def save_state(state: dict) -> None:
    LOG_FILE.parent.mkdir(parents=True, exist_ok=True)
    LOG_FILE.write_text(json.dumps(state, indent=2), encoding="utf-8")


def _draw_from_bag(bags: dict, axis: str, exclude: set | None = None):
    valid = set(AXES[axis])
    pool = [x for x in (bags.get(axis) or []) if x in valid]
    if not pool:
        pool = list(AXES[axis])
        random.shuffle(pool)

    idx = None
    if exclude:
        for i, item in enumerate(pool):
            if item not in exclude:
                idx = i
                break
    if idx is None:
        fresh = [x for x in AXES[axis] if not exclude or x not in exclude] or list(AXES[axis])
        random.shuffle(fresh)
        choice = fresh[0]
        if choice in pool:
            pool.remove(choice)
        bags[axis] = pool
        return choice

    choice = pool.pop(idx)
    bags[axis] = pool
    return choice


def pick_variation(slug: str = "", commit: bool = True) -> dict:
    state = load_state()
    bags = state.setdefault("bags", {})
    hist = state.setdefault("history", [])

    last2_formats = {h.get("format") for h in hist[-2:] if h.get("format")}
    last1_lighting = {h.get("lighting_preset") for h in hist[-1:] if h.get("lighting_preset")}

    fmt = _draw_from_bag(bags, "format", exclude=last2_formats)
    picked = {
        "format":            fmt,
        "format_desc":       FORMATS[fmt],
        "hook_type":         _draw_from_bag(bags, "hook_type"),
        "lighting_preset":   _draw_from_bag(bags, "lighting_preset", exclude=last1_lighting),
        "story_source_type": _draw_from_bag(bags, "story_source_type"),
        "twist_beat_sec":    _draw_from_bag(bags, "twist_beat_sec"),
        "pacing":            _draw_from_bag(bags, "pacing"),
        "ending_rule":       "M5 seamless syntactic + visual match-cut loop (zero spoken CTAs)",
    }

    if commit:
        hist.append({
            "timestamp": dt.datetime.now().isoformat(timespec="seconds"),
            "slug": slug,
            **{k: picked[k] for k in AXES},
        })
        save_state(state)

    return picked


def run_bag_test() -> int:
    state = {"bags": {}, "history": []}
    seen = []
    for _ in range(8):
        last2 = {h["format"] for h in state["history"][-2:]}
        fmt = _draw_from_bag(state["bags"], "format", exclude=last2)
        if fmt in last2:
            print(f"FAIL: Format {fmt} repeated within last 2: {seen[-2:]}")
            return 1
        seen.append(fmt)
        state["history"].append({"format": fmt})
    print(f"TEST PASS (8 format draws, zero repeats in last 2): {seen}")
    return 0


def main():
    ap = argparse.ArgumentParser(description="Pocket Rules v6 3D Shuffle-Bag Variation Engine")
    ap.add_argument("--preview", action="store_true", help="Preview a draw without committing")
    ap.add_argument("--test-bag", action="store_true", help="Verify non-repeat shuffle-bag rule")
    args = ap.parse_args()

    if args.test_bag:
        sys.exit(run_bag_test())
    if args.preview:
        print(json.dumps(pick_variation(slug="preview", commit=False), indent=2))
        sys.exit(0)
    ap.print_help()


if __name__ == "__main__":
    main()
