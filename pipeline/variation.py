#!/usr/bin/env python3
"""
Pocket Rules – Controlled Variation Engine (VARIATION SPEC v1)
==============================================================
Shuffle-bag picker per axis with refill-when-empty and persistent log
at data/variation_log.json.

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
    "A": "Story: tiny character scene -> what happened -> brain trick behind it -> takeaway",
    "B": "Myth-bust: common belief -> why people believe -> what really happens -> takeaway",
    "C": "What-if: 'what if X' -> step by step result -> why brain does it -> takeaway",
    "D": "Caught-in-act: show everyday moment -> freeze -> name the bias -> how it works",
    "E": "Question-answer: big question -> wrong guess -> real answer -> twist",
    "F": "Before-after: two versions of same moment -> what changed -> why",
}

AXES = {
    "format":      ["A", "B", "C", "D", "E", "F"],
    "hook_type":   ["shock fact", "question", "you do this daily", "mini story", "bold claim"],
    "layout_set":  [0],
    "pose_set":    [0],
    "zoom_style":  [0],
    "prop_zone":   ["opposite"],
    "pacing":      ["fast", "medium", "slow-then-fast"],
    "signature_beat": [1, 2, 3, 4],
    "tell_beat":      [2, 3, 4],
    "outro_line":  [
        "FOLLOW FOR THE NEXT RULE",
        "NEXT RULE DROPS TOMORROW",
        "SAVE THIS FOR LATER",
        "WATCH HOW THIS PLAYS OUT",
    ],
}


def load_state() -> dict:
    if not LOG_FILE.exists():
        return {"bags": {}, "history": []}
    return json.loads(LOG_FILE.read_text(encoding="utf-8"))


def save_state(state: dict) -> None:
    LOG_FILE.parent.mkdir(parents=True, exist_ok=True)
    LOG_FILE.write_text(json.dumps(state, indent=2), encoding="utf-8")


def _draw_from_bag(bags: dict, axis: str, exclude: set | None = None):
    pool = list(bags.get(axis) or [])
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
        # Refill fresh bag excluding banned recent items if all remaining in bag collide
        fresh = [x for x in AXES[axis] if not exclude or x not in exclude] or list(AXES[axis])
        random.shuffle(fresh)
        choice = fresh[0]
        # Remove one occurrence from pool if present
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

    last3_formats = {h.get("format") for h in hist[-3:] if h.get("format")}

    fmt = _draw_from_bag(bags, "format", exclude=last3_formats)
    picked = {
        "format":      fmt,
        "format_desc": FORMATS[fmt],
        "hook_type":   _draw_from_bag(bags, "hook_type"),
        "layout_set":  _draw_from_bag(bags, "layout_set"),
        "pose_set":    _draw_from_bag(bags, "pose_set"),
        "zoom_style":  _draw_from_bag(bags, "zoom_style"),
        "prop_zone":   _draw_from_bag(bags, "prop_zone"),
        "pacing":      _draw_from_bag(bags, "pacing"),
        "signature_beat": _draw_from_bag(bags, "signature_beat"),
        "tell_beat":      _draw_from_bag(bags, "tell_beat"),
        "signature_line": "I get what you want.",
        "outro_line":  _draw_from_bag(bags, "outro_line"),
        "noise": {
            "voice_speed_delta": round(random.uniform(-0.03, 0.03), 3),
            "cue_timing_delta":  round(random.uniform(-0.05, 0.05), 3),
            "prop_offset_px":    random.randint(-8, 8),
        },
    }

    if commit:
        hist.append({
            "timestamp": dt.datetime.now().isoformat(timespec="seconds"),
            "slug": slug,
            **{k: picked[k] for k in AXES},
            "signature_line": picked["signature_line"],
            "noise": picked["noise"],
        })
        save_state(state)

    return picked


def run_bag_test() -> int:
    # Simulate 8 draws without touching real log file to verify last-3 format constraint
    state = {"bags": {}, "history": []}
    seen = []
    for _ in range(8):
        last3 = {h["format"] for h in state["history"][-3:]}
        fmt = _draw_from_bag(state["bags"], "format", exclude=last3)
        if fmt in last3:
            print(f"❌ Format {fmt} repeated within last 3: {seen[-3:]}")
            return 1
        seen.append(fmt)
        state["history"].append({"format": fmt})
    print(f"✅ TEST PASS (8 format draws, zero repeats in last 3): {seen}")
    return 0


def main():
    ap = argparse.ArgumentParser(description="Pocket Rules Shuffle-Bag Variation Engine")
    ap.add_argument("--preview", action="store_true", help="Preview a draw without committing")
    ap.add_argument("--test-bag", action="store_true", help="Verify last-3 format non-repeat rule")
    args = ap.parse_args()

    if args.test_bag:
        sys.exit(run_bag_test())
    if args.preview:
        print(json.dumps(pick_variation(slug="preview", commit=False), indent=2))
        sys.exit(0)
    ap.print_help()


if __name__ == "__main__":
    main()
