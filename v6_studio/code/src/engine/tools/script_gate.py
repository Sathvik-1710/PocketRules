#!/usr/bin/env python3
"""Pocket Rules v6 Story-First & YPP Anti-Repetition Script Gate (`src/engine/tools/script_gate.py`).

Enforces 19-reel DNA + YouTube YPP inauthentic/repetitious-content rules on `src/videos/<id>/`:
  - Total word count 165-228 words (~50-63s at 205 WPM) so viewers reach the payoff
  - Opening [hook] <= 22 words, active visual/paradoxical opener (zero lecture openers)
  - Zero textbook/framework jargon in the first 35% of beats (withhold thesis -> flip!)
  - Sentence rhythm <= 14.5 avg words/sentence, max single sentence <= 28 words
  - Zero banned CTA endings that break M5 infinite loops
  - Zero financial advice & advertiser-friendly compliance
  - Episode-to-episode YPP variety: enforces distinct archetype, outcome, setting, and cast
    via `episode_meta.json` plus 3-gram Jaccard novelty against all existing episodes.

Usage:
  python src/engine/tools/script_gate.py <video_id>
"""
from __future__ import annotations

import json
import re
import sys
from pathlib import Path

from psychology_gate import check_psychology

BANNED_OPENERS = re.compile(
    r"^\s*(did you know|have you ever|today we|in this video|welcome to|let'?s talk|"
    r"ever wonder|you should|here are|stop buying|lesson|rule number|what happens to your brain)",
    re.I,
)
TEXTBOOK_JARGON = re.compile(
    r"\b(value equation|grand slam offer|sunk cost|price anchoring|anchoring bias|"
    r"cognitive bias|dopamine|behavioral psychology|psychology trick|financial advice|"
    r"invest in|compound interest|secret formula|marketing trick)\b",
    re.I,
)
FINANCIAL_ADVICE = re.compile(
    r"\b(buy this|buy it now|sell your|invest in|put your money into|guaranteed return|financial advice)\b",
    re.I,
)
BANNED_ENDINGS = re.compile(
    r"\b(subscribe|follow for more|like and share|comment below|congratulations|link in bio)\b",
    re.I,
)
REUSED_CLICHES = re.compile(r"\b(marco|sarah|dave|lambo|rug pull)\b", re.I)
WORD_RE = re.compile(r"[A-Za-z0-9$%'\u2019-]+")

ALLOWED_ARCHETYPES = {"paradox_flip", "spatial_walkthrough", "historical_fable", "irony_backfire"}
ALLOWED_OUTCOMES = {"smart_win", "system_decoded", "contrarian_payoff", "unexpected_backfire"}


def _shingles(words: list[str], n: int = 3) -> set[str]:
    low = [w.lower() for w in words]
    return {" ".join(low[i : i + n]) for i in range(max(0, len(low) - n + 1))}


def _jaccard(a: set[str], b: set[str]) -> float:
    if not a or not b:
        return 0.0
    return len(a & b) / len(a | b)


def check_script(script_path: Path, videos_root: Path | None = None, vid: str = "", strict_psychology: bool = False) -> tuple[bool, list[str], dict]:
    if not script_path.exists():
        return False, [f"Missing script.txt: {script_path}"], {}

    raw = script_path.read_text(encoding="utf-8").strip()
    beats = re.findall(r"\[(\w+)\]\s*([^\[]+)", raw)
    if len(beats) < 6:
        return False, [f"Need at least 6 [beat] markers (found {len(beats)})"], {}

    errors: list[str] = []
    warnings: list[str] = []
    if beats[0][0].lower() != "hook":
        errors.append(f"First beat must be [hook], got [{beats[0][0]}]")

    all_words: list[str] = []
    beat_counts: list[tuple[str, int]] = []
    for name, txt in beats:
        w = WORD_RE.findall(txt)
        all_words.extend(w)
        beat_counts.append((name, len(w)))

    total_words = len(all_words)
    if not (165 <= total_words <= 228):
        errors.append(f"Word count {total_words} outside 165-228 target (~50-63s @ ~205 WPM)")

    hook_text = beats[0][1].strip()
    hook_words = beat_counts[0][1]
    if hook_words > 22:
        errors.append(f"[hook] has {hook_words} words (must be <= 22 for crisp 0-4s capture)")
    if BANNED_OPENERS.search(hook_text):
        errors.append(f"[hook] uses banned lecture/quiz opener: {hook_text[:70]!r}")

    early_n = max(2, len(beats) // 3)
    early_text = " ".join(txt for _, txt in beats[:early_n])
    jargon_hits = TEXTBOOK_JARGON.findall(early_text)
    if jargon_hits:
        errors.append(f"Textbook/framework terms in first 35% of beats (withhold until flip!): {jargon_hits}")

    full_text = " ".join(txt.strip() for _, txt in beats)
    adv_hits = FINANCIAL_ADVICE.findall(full_text)
    if adv_hits:
        errors.append(f"Financial-advice phrase blocked by YPP policy: {adv_hits}")

    sents = [s.strip() for s in re.split(r"[.!?]+", full_text) if s.strip()]
    avg_wps = round(total_words / max(len(sents), 1), 1)
    max_sent = max((len(WORD_RE.findall(s)) for s in sents), default=0)
    if avg_wps > 14.5:
        errors.append(f"Average sentence length {avg_wps} w/sent > 14.5 (break into punchier 8-13w clauses)")
    if max_sent > 28:
        errors.append(f"Longest sentence is {max_sent} words (limit <= 28 for clean captions & breaths)")

    last_text = beats[-1][1].strip()
    if BANNED_ENDINGS.search(last_text):
        errors.append(f"Final beat [{beats[-1][0]}] contains banned CTA/congrats filler: {last_text!r}")

    # YPP anti-repetition & metadata check
    is_new_ep = bool(re.match(r"^(0[7-9]|[1-9]\d)_", vid))
    if is_new_ep and REUSED_CLICHES.search(full_text):
        errors.append(f"Reused cast/cliche term from old episodes: {REUSED_CLICHES.findall(full_text)}")

    meta_path = script_path.parent / "episode_meta.json"
    meta: dict = {}
    if meta_path.exists():
        try:
            meta = json.loads(meta_path.read_text(encoding="utf-8"))
        except Exception as exc:
            errors.append(f"Invalid episode_meta.json: {exc}")
    elif is_new_ep:
        errors.append("Missing episode_meta.json (required for episodes >= 07_ to prove YPP variety)")

    if meta:
        arch = meta.get("archetype", "")
        outc = meta.get("outcome", "")
        if arch not in ALLOWED_ARCHETYPES:
            errors.append(f"episode_meta.archetype {arch!r} not in {sorted(ALLOWED_ARCHETYPES)}")
        if outc not in ALLOWED_OUTCOMES:
            errors.append(f"episode_meta.outcome {outc!r} not in {sorted(ALLOWED_OUTCOMES)}")

    if videos_root and videos_root.exists():
        my_sh = _shingles(all_words, 3)
        other_dirs = sorted(
            d for d in videos_root.iterdir()
            if d.is_dir() and d.name not in ("_template", "01_example", "02_milk_truck_test", vid)
            and (d / "script.txt").exists()
        )
        for od in other_dirs:
            ow = WORD_RE.findall((od / "script.txt").read_text(encoding="utf-8"))
            sim = _jaccard(my_sh, _shingles(ow, 3))
            if sim > 0.12:
                errors.append(f"Too similar to {od.name} (3-gram overlap={sim:.2f} > 0.12) — YPP repetition risk")

        prev_dirs = [d for d in other_dirs if d.name < vid and (d / "episode_meta.json").exists()]
        if prev_dirs and meta:
            prev_meta = json.loads((prev_dirs[-1] / "episode_meta.json").read_text(encoding="utf-8"))
            for field in ("archetype", "outcome", "setting", "protagonist_look"):
                if meta.get(field) and meta.get(field) == prev_meta.get(field):
                    msg = f"Back-to-back {field}={meta.get(field)!r} repeats previous episode {prev_dirs[-1].name}"
                    if is_new_ep:
                        errors.append(msg)
                    else:
                        warnings.append(msg)
            if meta.get("music_track") and meta.get("music_track") == prev_meta.get("music_track"):
                warnings.append(f"Music track repeats {prev_dirs[-1].name} — add/rotate CC0 track in assets/music/")

    ok_p, errs_p, warns_p, stats_p = check_psychology(
        script_path.parent, script_path, videos_root=videos_root, vid=vid, strict=strict_psychology
    )
    errors.extend(errs_p)
    warnings.extend(warns_p)

    stats = {
        "beats": len(beats),
        "words": total_words,
        "est_sec_205wpm": round(total_words / (205 / 60), 1),
        "hook_words": hook_words,
        "avg_words_per_sent": avg_wps,
        "max_sent_words": max_sent,
        "archetype": meta.get("archetype", "unset"),
        "outcome": meta.get("outcome", "unset"),
        "setting": meta.get("setting", "unset"),
        "psychology": stats_p,
        "loop_bridge": f"...{' '.join(all_words[-5:])} -> {' '.join(all_words[:5])}...",
    }
    if warnings:
        stats["warnings"] = warnings
    return len(errors) == 0, errors, stats


def main() -> int:
    pos = [a for a in sys.argv[1:] if not a.startswith("--")]
    if not pos:
        print("Usage: python script_gate.py <video_id> [--strict-psychology]", file=sys.stderr)
        return 2
    vid = pos[0]
    strict_p = "--strict-psychology" in sys.argv[1:]
    root = Path(__file__).resolve().parents[3]
    videos_root = root / "src" / "videos"
    script_path = videos_root / vid / "script.txt"
    ok, errs, stats = check_script(script_path, videos_root=videos_root, vid=vid, strict_psychology=strict_p)
    print(f"SCRIPT GATE ({vid}): {'PASS' if ok else 'FAIL'} | {stats}")
    for e in errs:
        print(f"  - {e}")
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
