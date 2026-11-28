#!/usr/bin/env python3
"""Pocket Rules — Harvey-Bill Anti-Template & Script Spec Lint (`pipeline/gate/harvey_lint.py`).

Enforces SKILL.md, voice.md, and shot-spec.md rules before rendering v2 Shorts:
  Exit 0 = PASS (all rules satisfied)
  Exit 1 = FAIL (actionable rule violation)
  Exit 3 = bad input
"""
from __future__ import annotations

import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent.parent
DEFAULT_HISTORY = ROOT / "data" / "harvey_history.json"

MODES = {
    "closeup_face",
    "split_vs",
    "pov_object",
    "desk_confrontation",
    "hand_override",
    "scale_contrast",
}

ALLOWED_POSES = {
    "hip", "tie_tug", "lean_in", "arms_crossed", "shoulder_shrug", "walk_off",
}

ALLOWED_FACES = {
    "smirk_crooked", "brow_raise", "eyes_flat", "unbothered", "amused", "cold_stare", "neutral",
}

BANNED_PATTERNS = [
    r"(?i)\bpsychologists? (call|name|describe)\b",
    r"(?i)\beconomists? (call|name|describe)\b",
    r"(?i)\bdid you know\b",
    r"(?i)\bhere'?s the (truth|thing|secret)\b",
    r"(?i)\bin this video\b",
    r"(?i)\bwait (until|for) the end\b",
    r"(?i)\bbut wait\b",
    r"(?i)\bstudies (show|say|prove)\b",
    r"(?i)\blet'?s (dive|break|talk)\b",
    r"(?i)\bsmash (that|the) (like|subscribe)\b",
    r"(?i)\byou won'?t believe\b",
    r"(?i)\bhack\b",
    r"(?i)\blife-?changing\b",
    r"(?i)\b(called|known as) [a-z -]+ (effect|bias|trap|fallacy)\b",
    r"(?i)\b(we|folks|guys)\b",
    r"(?i)\b(maybe|kind of|sort of)\b",
]

BAD_STARTERS = re.compile(r"^(psychologists|economists|studies show|experts)\b", re.I)
YOU_OR_I_RE = re.compile(r"\b(you|your|you're|you'll|you've|i|i'm|i'd|i'll|i've)\b", re.I)
FIRST_PERSON_MOVE_RE = re.compile(r"\b(i|i'm|i'd|i'll|i've)\b", re.I)
WORD_RE = re.compile(r"[A-Za-z0-9$%'\u2019.\-]+")


def _clean_line_text(text: str) -> str:
    return re.sub(r"\[\s*beat\s*\]", "", text or "", flags=re.I).strip()


def _count_words(text: str) -> list[str]:
    return [w for w in WORD_RE.findall(_clean_line_text(text)) if re.search(r"[A-Za-z0-9]", w)]


def lint_script(script: dict, history: list[dict] | None = None) -> list[str]:
    errs: list[str] = []
    sub_shots = script.get("sub_shots") or []
    if not isinstance(sub_shots, list) or len(sub_shots) < 8:
        return ["Missing or too-short 'sub_shots' array (expected >= 8 sub-shots of 1.5-2.2s)."]

    title = (script.get("title") or "").strip()
    if not title:
        errs.append("Missing 'title'.")
    else:
        if len(title) > 40:
            errs.append(f"Title '{title}' is {len(title)} chars (max 40).")
        if "#" in title:
            errs.append(f"Title '{title}' contains '#' (no hashtags allowed).")
        if not re.search(r"\d", title):
            errs.append(f"Title '{title}' must contain at least one concrete number.")

    hook_screen = (script.get("opening_screen_hook") or "").strip()
    hook_words = _count_words(hook_screen)
    if not hook_words or len(hook_words) > 3:
        errs.append(f"opening_screen_hook '{hook_screen}' must be 1-3 words (got {len(hook_words)}).")

    first_spoken = _clean_line_text(sub_shots[0].get("line") or "")
    if hook_words and first_spoken:
        overlap = {w.lower().strip(".,!?") for w in hook_words} & {w.lower().strip(".,!?") for w in _count_words(first_spoken)}
        if overlap:
            errs.append(f"Spoken hook and 3-word on-screen hook share word(s): {sorted(overlap)}.")

    # Duration & tier checks
    tier = (script.get("duration_tier") or "A").upper()
    total_dur = max(float(s.get("t1", 0)) for s in sub_shots)
    if tier == "A" and not (19.0 <= total_dur <= 26.5):
        errs.append(f"Tier A total duration {total_dur:.2f}s outside 20-26s window.")
    elif tier == "B" and not (27.5 <= total_dur <= 36.5):
        errs.append(f"Tier B total duration {total_dur:.2f}s outside 28-36s window.")

    # Sub-shot timing, mode transitions, cliff-break, face/hand checks
    punches_short = 0
    punch_shot_count = 0
    prev_was_short = False
    prev_mode = None
    prev_dur = None
    prev_trans = None
    trans_streak = 0
    none_hand_streak = 0
    small_bottom_streak = 0
    neutral_sec = 0.0
    closeup_count = 0
    used_modes = set()
    cliff_ok = False
    you_or_i_lines = 0
    first_person_moves = 0
    all_lines_clean: list[str] = []

    for idx, sh in enumerate(sub_shots):
        sid = sh.get("id") or f"shot_{idx+1}"
        t0 = float(sh.get("t0", 0))
        t1 = float(sh.get("t1", 0))
        dur = round(t1 - t0, 3)
        mode = (sh.get("mode") or "").strip()
        line_raw = sh.get("line") or ""
        line = _clean_line_text(line_raw)
        all_lines_clean.append(line)

        if mode not in MODES:
            errs.append(f"{sid}: invalid mode '{mode}'.")
        if idx > 0 and mode == prev_mode:
            errs.append(f"{sid}: consecutive sub-shots share mode '{mode}'.")
        used_modes.add(mode)
        if mode == "closeup_face":
            closeup_count += 1
        prev_mode = mode

        # Duration rules: 1.5-2.2s, or 1 punch shot 1.0-1.2s
        if 0.99 <= dur <= 1.21:
            punch_shot_count += 1
            if punch_shot_count > 1:
                errs.append(f"{sid}: {dur:.2f}s punch shot exceeds limit of 1 punch shot per Short.")
        elif not (1.49 <= dur <= 2.25):
            errs.append(f"{sid}: duration {dur:.2f}s outside 1.5-2.2s (or single 1.0-1.2s punch shot).")

        if prev_dur is not None and abs(dur - prev_dur) < 0.09:
            errs.append(f"{sid}: cut length {dur:.2f}s too close to previous {prev_dur:.2f}s (vary >= 0.1s; aim >= 0.2s).")
        prev_dur = dur

        # 4.4s-4.8s cliff break
        if 4.35 <= t0 <= 4.85 and mode in ("hand_override", "split_vs", "scale_contrast"):
            cliff_ok = True

        # Language & persona checks on unique spoken lines
        if idx == 0 or line != _clean_line_text(sub_shots[idx - 1].get("line") or ""):
            ws = _count_words(line)
            if not ws and line_raw.strip():
                errs.append(f"{sid}: spoken line '{line_raw}' has 0 words.")
            if BAD_STARTERS.search(line):
                errs.append(f"{sid}: lecture opener in '{line}'.")
            for pat in BANNED_PATTERNS:
                if re.search(pat, line):
                    errs.append(f"{sid}: matches banned pattern '{pat}' in '{line}'.")
            if 1 <= len(ws) <= 3:
                punches_short += 1
                if prev_was_short:
                    errs.append(f"{sid}: consecutive short punch line '{line}' ({len(ws)}w).")
                prev_was_short = True
            elif 4 <= len(ws) <= 11:
                prev_was_short = False
            elif ws:
                errs.append(f"{sid}: line '{line}' has {len(ws)} words (max 11).")
                prev_was_short = False

            if YOU_OR_I_RE.search(line):
                you_or_i_lines += 1
            if FIRST_PERSON_MOVE_RE.search(line):
                first_person_moves += 1

        # Caption != line check
        cap_txt = ((sh.get("caption") or {}).get("text") or "").strip()
        if cap_txt and line and cap_txt.lower().strip(".!?") == line.lower().strip(".!?"):
            errs.append(f"{sid}: caption.text duplicates spoken line.")

        # Bill pose/face/y checks
        bill = sh.get("bill") or {}
        pose = bill.get("pose", "hip")
        face = bill.get("face", "neutral")
        vis = bill.get("visible", "face")
        by = float(bill.get("y", 0.55))
        if pose not in ALLOWED_POSES:
            errs.append(f"{sid}: unsupported bill.pose '{pose}'.")
        if face not in ALLOWED_FACES:
            errs.append(f"{sid}: unsupported bill.face '{face}'.")
        if face == "neutral" and vis in ("face", "full_body", "shoulder"):
            neutral_sec += dur
        if vis == "full_body" and by >= 0.62:
            small_bottom_streak += 1
            if small_bottom_streak > 1:
                errs.append(f"{sid}: Bill standing small low in frame ({by}) for >1 sub-shot.")
        else:
            small_bottom_streak = 0

        # Hand action & transitions
        hand_act = (sh.get("hand") or {}).get("action", "none")
        if hand_act == "none":
            none_hand_streak += 1
            if none_hand_streak > 3:
                errs.append(f"{sid}: >3 consecutive 'none' hand actions.")
        else:
            none_hand_streak = 0

        trans = sh.get("transition_in") or "hard_cut"
        if trans == prev_trans:
            trans_streak += 1
            if trans_streak > 2:
                errs.append(f"{sid}: transition '{trans}' repeated >2 times in a row.")
        else:
            trans_streak = 1
        prev_trans = trans

        # Setting blur check
        blur = float(((sh.get("setting") or {}).get("blur")) or 0.0)
        if blur > 0.15:
            errs.append(f"{sid}: setting.blur {blur} > 0.15 max.")

    if punches_short > 3:
        errs.append(f"Short 1-3 word punches count={punches_short} (max 3 per Short).")
    if closeup_count > 3:
        errs.append(f"closeup_face used {closeup_count} times (max 3 per Short).")
    min_modes = 4 if tier == "A" else 6
    if len(used_modes) < min_modes:
        errs.append(f"Tier {tier} uses only {len(used_modes)}/{min_modes} required shot modes ({sorted(used_modes)}).")
    if not cliff_ok:
        errs.append("Missing required cliff-break cut at 4.4-4.8s into hand_override, split_vs, or scale_contrast.")
    if total_dur > 0 and (neutral_sec / total_dur) > 0.20:
        errs.append(f"Neutral face runtime {neutral_sec/total_dur:.0%} exceeds 20% cap.")

    unique_count = len([l for l in all_lines_clean if l])
    if unique_count and (you_or_i_lines / unique_count) < 0.60:
        errs.append(f"Only {you_or_i_lines}/{unique_count} lines use 'you/your' or 'I' (requires >= 60%).")
    if first_person_moves < 1:
        errs.append("Bill must make at least 1 first-person move ('I' / 'I don't' / 'I'd').")

    # History diversity check against last 3 Harvey Shorts (if present)
    hist = history if history is not None else (_load_history() if DEFAULT_HISTORY.exists() else [])
    if hist:
        axes = script.get("axes") or {}
        hero_prop = script.get("hero_prop")
        for prev in hist[-3:]:
            p_axes = prev.get("axes") or {}
            diff = sum(1 for k in ("structure", "duration_tier", "hook_formula", "ending_style", "opening_mode") if axes.get(k) != p_axes.get(k))
            if diff < 3:
                errs.append(f"Axes differ from '{prev.get('episode')}' on only {diff}/5 axes (need >= 3).")
        if hero_prop and hist[-1].get("hero_prop") == hero_prop:
            errs.append(f"hero_prop '{hero_prop}' matches immediately preceding Short '{hist[-1].get('episode')}'.")

    return errs


def _load_history() -> list[dict]:
    try:
        return json.loads(DEFAULT_HISTORY.read_text(encoding="utf-8"))
    except Exception:
        return []


def main() -> int:
    if len(sys.argv) < 2:
        print("Usage: python pipeline/gate/harvey_lint.py <script.json>", file=sys.stderr)
        return 3
    path = Path(sys.argv[1])
    if not path.exists():
        print(f"File not found: {path}", file=sys.stderr)
        return 3
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
    except Exception as exc:
        print(f"Invalid JSON ({exc})", file=sys.stderr)
        return 3

    errs = lint_script(data)
    if errs:
        print(f"HARVEY LINT FAIL ({len(errs)} issues) — {path.name}:")
        for e in errs:
            print(f"  - {e}")
        return 1
    print(f"HARVEY LINT PASS — {path.name} ({len(data.get('sub_shots', []))} sub-shots, title={data.get('title')!r})")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
