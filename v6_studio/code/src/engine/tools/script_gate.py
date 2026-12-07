#!/usr/bin/env python3
"""Pocket Rules v6 Story-First & YPP Anti-Repetition Script Gate (`src/engine/tools/script_gate.py`).

Enforces empirical channel DNA + YouTube YPP rules on `src/videos/<id>/`:
  - Total word count 150-185 words (~48-60s at ~3.3 wps) so viewers reach the payoff
  - Opening [hook] <= 12 words, active mid-action opener (zero meta/passive/history openers)
  - One-breath sentence cap: zero sentences > 16 words (`en-US-AndrewNeural` punchy phrasing)
  - Zero spoken CTAs anywhere in script (`follow for`, `subscribe`, `save this`, `comment below`, `link in bio`)
  - Fact-Check Red-Flag Linter (`warnings`) + optional `--strict-facts` verifying `sources.json`
  - Zero financial advice & episode-to-episode YPP variety (`episode_meta.json` + 3-gram Jaccard)

Usage:
  python src/engine/tools/script_gate.py <video_id> [--strict-psychology] [--strict-facts]
"""
from __future__ import annotations

import json
import re
import sys
from pathlib import Path

from psychology_gate import check_psychology

BANNED_OPENERS = re.compile(
    r"(?:^|\b)(?:viewers\s+ask|people\s+ask|most\s+people\s+don['\u2019]?t\s+know|"
    r"here['\u2019]?s\s+why|here\s+is\s+why|let\s+me\s+explain|"
    r"did\s+you\s+know|have\s+you\s+ever|today\s+we|in\s+this\s+video|welcome\s+to|let['\u2019]?s\s+talk|"
    r"ever\s+wonder|you\s+should|here\s+are|stop\s+buying|lesson\b|rule\s+number|what\s+happens\s+to\s+your\s+brain|"
    r"in\s+19\d{2}\b|in\s+\d{4}\b|back\s+in\s+\d{4}\b|once\s+upon)",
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
    r"\b(follow\s+for(?:\s+more)?|subscribe|save\s+this|comment\s+below|link\s+in\s+bio|"
    r"like\s+and\s+share|follow\s+me|share\s+this|congratulations)\b",
    re.I,
)
FACT_STAT_RE = re.compile(r"\b\d{1,3}%\s+of\s+(?:people|americans|drivers|taxpayers|folks|everyone|users)\b", re.I)
FACT_SUPERLATIVE_RE = re.compile(r"\b(?:first\s+ever|world['\u2019]?s\s+first|the\s+only(?:\s+\w+){0,2})\b", re.I)
FACT_VALUATION_RE = re.compile(r"\bworth\s+\$\s*[\d,.]+(?:\s*(?:k|m|b|thousand|million|billion|trillion))?\b", re.I)
META_AUDIENCE_RE = re.compile(r"\b(?:viewers\s+ask|people\s+(?:always\s+)?ask|commenters\s+ask|most\s+people\s+ask)\b", re.I)
QUESTION_HOOK_RE = re.compile(r"(?:\?$|\b(?:think|did\s+you|do\s+you|have\s+you|ever|would\s+you|could\s+you|can\s+you|why\s+do)\b[^.?!]*\?)", re.I)
YEAR_RE = re.compile(r"\b(?:19|20)\d{2}\b")
REUSED_CLICHES = re.compile(r"\b(marco|sarah|dave|lambo|rug pull)\b", re.I)
WORD_RE = re.compile(r"[A-Za-z0-9$%'\u2019-]+")

ALLOWED_ARCHETYPES = {"paradox_flip", "spatial_walkthrough", "historical_fable", "irony_backfire"}
ALLOWED_OUTCOMES = {"smart_win", "system_decoded", "contrarian_payoff", "unexpected_backfire"}


def check_fact_red_flags(full_text: str) -> list[str]:
    """Lints risky unverified/undated claims and returns warning strings."""
    warns: list[str] = []
    for sent in [s.strip() for s in re.split(r"[.!?]+", full_text) if s.strip()]:
        for m in FACT_STAT_RE.finditer(sent):
            warns.append(f"FACT RED-FLAG (unverified % stat): {m.group(0)!r} — cite source or verify in sources.json")
        for m in FACT_SUPERLATIVE_RE.finditer(sent):
            warns.append(f"FACT RED-FLAG (superlative claim): {m.group(0)!r} — verify in sources.json")
        for m in FACT_VALUATION_RE.finditer(sent):
            if not YEAR_RE.search(sent):
                warns.append(f"FACT RED-FLAG (undated valuation): {m.group(0)!r} has no 4-digit year")
    return warns


def validate_script(raw_text: str) -> tuple[list[str], int, int]:
    """In-memory validator for unit tests: hook lock (<=12w & mid-action), 150-185w, <=16w one-breath cap, zero CTAs."""
    beats = re.findall(r"\[(\w+)\]\s*([^\[]+)", raw_text.strip())
    errs: list[str] = []
    if not beats:
        return ["No [beat] tags found"], 0, 0
    hook_txt = beats[0][1].strip()
    hook_w = len(WORD_RE.findall(hook_txt))
    if hook_w > 12:
        errs.append(f"[hook] has {hook_w} words (must be <= 12 words)")
    if BANNED_OPENERS.search(hook_txt):
        errs.append(f"[hook] uses banned/passive/history opener: {hook_txt[:60]!r}")
    full_txt = " ".join(t.strip() for _, t in beats)
    words = WORD_RE.findall(full_txt)
    nw = len(words)
    if not (150 <= nw <= 185):
        errs.append(f"Word count {nw} outside 150-185 bounds")
    for s in [x.strip() for x in re.split(r"[.!?]+", full_txt) if x.strip()]:
        sw = len(WORD_RE.findall(s))
        if sw > 16:
            errs.append(f"One-breath cap failed: sentence has {sw} words (> 16w limit): {s[:55]!r}")
    if BANNED_ENDINGS.search(full_txt):
        errs.append(f"Zero-CTA lock failed: contains banned CTA {BANNED_ENDINGS.findall(full_txt)}")
    meta_hits = META_AUDIENCE_RE.findall(full_txt)
    if meta_hits:
        errs.append(f"Meta-audience phrase banned anywhere in script (incl. [loop]): {meta_hits}")
    return errs, len(beats), nw


def _shingles(words: list[str], n: int = 3) -> set[str]:
    low = [w.lower() for w in words]
    return {" ".join(low[i : i + n]) for i in range(max(0, len(low) - n + 1))}


def _jaccard(a: set[str], b: set[str]) -> float:
    if not a or not b:
        return 0.0
    return len(a & b) / len(a | b)


def check_script(script_path: Path, videos_root: Path | None = None, vid: str = "", strict_psychology: bool = False, strict_facts: bool = False) -> tuple[bool, list[str], dict]:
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
    if not (150 <= total_words <= 185):
        errors.append(f"Word count {total_words} outside 150-185 target (~48-60s @ ~3.3 wps)")

    hook_text = beats[0][1].strip()
    hook_words = beat_counts[0][1]
    if hook_words > 12:
        errors.append(f"[hook] has {hook_words} words (must be <= 12 words for crisp 0-3s capture)")
    if BANNED_OPENERS.search(hook_text):
        errors.append(f"[hook] uses banned meta/passive/history opener: {hook_text[:70]!r}")
    if QUESTION_HOOK_RE.search(hook_text):
        warnings.append(f"HOOK QUESTION WARN: rhetorical-question [hook] {hook_text[:65]!r} — prefer concrete mid-action statement")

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
        errors.append(f"Average sentence length {avg_wps} w/sent > 14.5 (break into punchier clauses)")
    for s in sents:
        sw = len(WORD_RE.findall(s))
        if sw > 16:
            errors.append(f"One-breath cap failed: sentence has {sw} words (> 16w limit): {s[:60]!r}")

    cta_hits = BANNED_ENDINGS.findall(full_text)
    if cta_hits:
        errors.append(f"Zero-CTA lock failed (breaks seamless M5 loop): {cta_hits}")
    meta_hits = META_AUDIENCE_RE.findall(full_text)
    if meta_hits:
        errors.append(f"Meta-audience phrase banned anywhere in script (incl. [loop]): {meta_hits}")

    fact_warns = check_fact_red_flags(full_text)
    warnings.extend(fact_warns)
    if strict_facts:
        src_path = script_path.parent / "sources.json"
        if not src_path.exists():
            errors.append(f"--strict-facts: missing sources.json in {script_path.parent}")
        else:
            try:
                src_data = json.loads(src_path.read_text(encoding="utf-8"))
                claims = src_data.get("claims") or src_data.get("sources")
                if not isinstance(claims, list) or len(claims) == 0:
                    errors.append("--strict-facts: sources.json must contain a non-empty 'claims' or 'sources' list")
            except Exception as exc:
                errors.append(f"--strict-facts: invalid sources.json ({exc})")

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
        "est_sec_198wpm": round(total_words / 3.3, 1),
        "hook_words": hook_words,
        "avg_words_per_sent": avg_wps,
        "max_sent_words": max_sent,
        "fact_warnings": len(fact_warns),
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
        print("Usage: python script_gate.py <video_id> [--strict-psychology] [--strict-facts]", file=sys.stderr)
        return 2
    vid = pos[0]
    strict_p = "--strict-psychology" in sys.argv[1:]
    strict_f = "--strict-facts" in sys.argv[1:]
    root = Path(__file__).resolve().parents[3]
    videos_root = root / "src" / "videos"
    script_path = videos_root / vid / "script.txt"
    ok, errs, stats = check_script(script_path, videos_root=videos_root, vid=vid, strict_psychology=strict_p, strict_facts=strict_f)
    print(f"SCRIPT GATE ({vid}): {'PASS' if ok else 'FAIL'} | {stats}")
    for e in errs:
        print(f"  - {e}")
    for w in stats.get("warnings", []):
        print(f"  WARN: {w}")
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
