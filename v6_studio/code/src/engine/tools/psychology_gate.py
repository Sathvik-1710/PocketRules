#!/usr/bin/env python3
"""Pocket Rules Psychology Engine Stage 0-3 Validator (`psychology_gate.py`).

Enforces structured psychology planning & timing checks from `psychology.json`
alongside `script.txt` (empirical Loewenstein gap, open loops via BUT/THEREFORE,
Peak-End alignment, Bergeron high-arousal peak + trigger, and YPP safety).
"""
from __future__ import annotations

import json
import re
from pathlib import Path

WORD_RE = re.compile(r"[A-Za-z0-9$%'\u2019-]+")
NUM_TOKEN_RE = re.compile(r"(?:\$\s*)?\d[\d,]*(?:\.\d+)?%?(?:\s*[KMBkmb+])?")
YOU_STAKE_RE = re.compile(r"\b(you|your|you're|you'll|you've)\b", re.I)
# Detects hollow or explicit "X isn't Y, it's Z" negative-parallelism AI phrasing.
NEGATIVE_PARALLELISM_RE = re.compile(
    r"\b(?:is\s+not|isn't|are\s+not|aren't|wasn't|weren't)\s+[^.!?]{2,48}[.!?]\s*(?:it'?s|it\s+is|they'?re|they\s+are)\b",
    re.I,
)
WEAK_OPENER_PERSON_RE = re.compile(
    r"\b(founder|ceo|director|manager|executive)\b",
    re.I,
)

ALLOWED_HOOK_TYPES = {"visual_contradiction", "number_vs_number", "you_stake"}
ALLOWED_BEAT_LINKS = {"but", "therefore", "so"}
ALLOWED_PEAK_EMOTIONS = {"awe", "amusement", "indignation_at_system", "surprise"}
REQUIRED_PREMISE_KEYS = ("P1", "P2", "P3", "P4", "P5", "P6", "P7", "P8")
NONZERO_PREMISE_KEYS = ("P1", "P4", "P6", "P7")


def _norm_words(text: str) -> list[str]:
    return [w.lower().strip("'") for w in WORD_RE.findall(text)]


def _load_recent_psych(videos_root: Path, vid: str, limit: int = 5) -> list[tuple[str, dict]]:
    if not videos_root or not videos_root.exists():
        return []
    candidates = sorted(
        d for d in videos_root.iterdir()
        if d.is_dir() and d.name < vid and d.name not in ("_template", "01_example", "02_milk_truck_test")
        and (d / "psychology.json").exists()
    )
    out: list[tuple[str, dict]] = []
    for d in candidates[-limit:]:
        try:
            out.append((d.name, json.loads((d / "psychology.json").read_text(encoding="utf-8"))))
        except Exception:
            continue
    return out


def check_psychology(
    vdir: Path,
    script_path: Path,
    videos_root: Path | None = None,
    vid: str = "",
    strict: bool = False,
) -> tuple[bool, list[str], list[str], dict]:
    """Validate `psychology.json` + Stage 0-3 structure against `script.txt`.

    For episodes `>= 09_` (or when `strict=True`), missing or failing checks return errors.
    For legacy episodes (`01..08`) without `--strict`, missing manifest returns warnings only.
    """
    is_enforced = strict or bool(re.match(r"^(09|[1-9]\d)_", vid))
    psych_path = vdir / "psychology.json"
    errors: list[str] = []
    warnings: list[str] = []

    if not psych_path.exists():
        msg = f"Missing psychology.json in {vdir} (required for Stage 0-3 psychology gate)"
        if is_enforced:
            errors.append(msg)
        else:
            warnings.append(msg)
        return len(errors) == 0, errors, warnings, {"present": False}

    try:
        p = json.loads(psych_path.read_text(encoding="utf-8"))
    except Exception as exc:
        return False, [f"Invalid psychology.json: {exc}"], [], {"present": True}

    raw_script = script_path.read_text(encoding="utf-8").strip() if script_path.exists() else ""
    beats_parsed = re.findall(r"\[(\w+)\]\s*([^\[]+)", raw_script)
    full_text = " ".join(txt.strip() for _, txt in beats_parsed)

    # --- Stage 0: Premise Scorecard (P1-P8, >=13/16, no zero on P1/P4/P6/P7) ---
    premise = p.get("premise") or {}
    scores = premise.get("scores") or {}
    missing_p = [k for k in REQUIRED_PREMISE_KEYS if k not in scores]
    if missing_p:
        errors.append(f"Stage 0 missing premise scores: {missing_p}")
    else:
        bad_vals = {k: scores[k] for k in REQUIRED_PREMISE_KEYS if not isinstance(scores[k], int) or scores[k] not in (0, 1, 2)}
        if bad_vals:
            errors.append(f"Stage 0 scores must be int 0|1|2, got: {bad_vals}")
        else:
            total_score = sum(scores[k] for k in REQUIRED_PREMISE_KEYS)
            if total_score < 13:
                errors.append(f"Stage 0 premise score {total_score}/16 < 13 minimum")
            zeros = [k for k in NONZERO_PREMISE_KEYS if scores[k] == 0]
            if zeros:
                errors.append(f"Stage 0 cannot score 0 on mandatory checks {zeros}")

    sources = premise.get("sources") or []
    valid_urls = [u for u in sources if isinstance(u, str) and re.match(r"^https?://\S+", u.strip())]
    if len(valid_urls) < 2:
        errors.append(f"Stage 0 P1 requires >= 2 valid source URLs in premise.sources (found {len(valid_urls)})")

    if len(_norm_words(str(p.get("half_known") or ""))) < 3:
        errors.append("Stage 0 missing `half_known` (what viewers already think they know)")
    if len(_norm_words(str(p.get("contradiction") or ""))) < 3:
        errors.append("Stage 0 missing `contradiction` (what is missing or wrong)")
    if not str(p.get("trigger_object") or "").strip():
        errors.append("Stage 0 missing `trigger_object` (everyday object viewer sees again)")

    # --- Stage 1: Hook (0-4s) ---
    hook_meta = p.get("hook") or {}
    htype = str(hook_meta.get("type") or "")
    if htype not in ALLOWED_HOOK_TYPES:
        errors.append(f"Stage 1 hook.type {htype!r} not in {sorted(ALLOWED_HOOK_TYPES)}")
    if len(_norm_words(str(hook_meta.get("frame0_description") or ""))) < 4:
        errors.append("Stage 1 missing `hook.frame0_description` showing visual contradiction on frame 0")

    if beats_parsed:
        hook_text = beats_parsed[0][1].strip()
        hook_words = _norm_words(hook_text)
        if len(hook_words) > 16:
            errors.append(f"Stage 1 [hook] has {len(hook_words)} words (> 16 word maximum)")
        has_you = bool(YOU_STAKE_RE.search(hook_text))
        num_hits = NUM_TOKEN_RE.findall(hook_text)
        has_num_contrast = len(num_hits) >= 2
        if not (has_you or has_num_contrast):
            errors.append(
                "Stage 1 [hook] lacks viewer stake (`you`/`your`) or concrete `number-vs-number` contradiction (>=2 numbers)"
            )
        if WEAK_OPENER_PERSON_RE.search(hook_text) and not has_you:
            errors.append("Stage 1 [hook] opens on corporate title (founder/CEO) without viewer stake — start from the half-known")

    # --- Stage 2: Middle (But / Therefore + Open Loop <= 28s + Plain wording) ---
    p_beats = p.get("beats") or []
    if len(p_beats) < 6:
        errors.append(f"Stage 2 `beats` in psychology.json needs >= 6 entries (found {len(p_beats)})")
    else:
        for idx, b in enumerate(p_beats):
            bid = str(b.get("id") or "")
            if idx > 0:
                link = str(b.get("link") or "").lower().strip()
                if link not in ALLOWED_BEAT_LINKS:
                    errors.append(f"Stage 2 beat [{bid}] link {link!r} invalid (must be but | therefore | so, never 'and then')")
            vis_s = b.get("visible_change_every_s")
            if not isinstance(vis_s, (int, float)) or vis_s <= 0 or vis_s > 2.5:
                errors.append(f"Stage 2 beat [{bid}] visible_change_every_s={vis_s!r} must be in (0, 2.5]")
        if beats_parsed and [str(b.get("id")) for b in p_beats] != [name for name, _ in beats_parsed]:
            errors.append("Stage 2 psychology.beats IDs do not match script.txt [beat] tags in order")

    np_hits = NEGATIVE_PARALLELISM_RE.findall(full_text)
    if np_hits:
        errors.append(f"Stage 2 AI-cliche 'X isn't Y, it's Z' construction detected: {np_hits}")

    loop = p.get("loop") or {}
    opened_at = loop.get("opened_at_s")
    closed_at = loop.get("closed_at_s")
    if not isinstance(opened_at, (int, float)) or opened_at > 4.0:
        errors.append(f"Stage 2 loop.opened_at_s={opened_at!r} must be <= 4.0s")
    if not isinstance(closed_at, (int, float)) or closed_at <= opened_at or closed_at > 28.0:
        errors.append(f"Stage 2 loop.closed_at_s={closed_at!r} must close by <= 28.0s (and > opened_at_s)")

    # --- Stage 3: Peak & Share Line ---
    peak = p.get("peak") or {}
    if not isinstance(peak.get("time_s"), (int, float)) or peak["time_s"] <= 4.0:
        errors.append(f"Stage 3 peak.time_s={peak.get('time_s')!r} invalid")
    if str(peak.get("emotion") or "") not in ALLOWED_PEAK_EMOTIONS:
        errors.append(f"Stage 3 peak.emotion={peak.get('emotion')!r} not in {sorted(ALLOWED_PEAK_EMOTIONS)}")
    if not str(peak.get("carrier_event") or "").strip():
        errors.append("Stage 3 missing `peak.carrier_event` (e.g. 'bgm_drop + blueprint_dive')")

    share = p.get("share_line") or {}
    share_txt = str(share.get("text") or "").strip()
    share_words = _norm_words(share_txt)
    if not share_words or len(share_words) > 12:
        errors.append(f"Stage 3 share_line.text has {len(share_words)} words (must be 1-12 words)")
    elif beats_parsed:
        tail_txt = " ".join(txt for _, txt in beats_parsed[-2:]).lower()
        tail_norm = " ".join(_norm_words(tail_txt))
        share_norm = " ".join(share_words)
        if share_norm not in tail_norm:
            errors.append(f"Stage 3 share_line.text {share_txt!r} not spoken cleanly in final beats of script.txt")

    # --- Distinctness vs Last 5 Episodes + Forbidden Check ---
    distinct = p.get("distinctness") or {}
    for k in ("world", "cast", "archetype", "hook_type", "ending_type"):
        if not str(distinct.get(k) or "").strip():
            errors.append(f"Distinctness missing `{k}`")

    if videos_root:
        recent = _load_recent_psych(videos_root, vid, limit=5)
        if recent:
            last_ep, last_p = recent[-1]
            last_dist = last_p.get("distinctness") or {}
            for k in ("world", "cast", "archetype", "hook_type", "ending_type"):
                if distinct.get(k) and distinct.get(k) == last_dist.get(k):
                    errors.append(f"Back-to-back psychology distinctness repeat `{k}`={distinct[k]!r} matches {last_ep}")

    fchk = p.get("forbidden_check") or {}
    for k in ("no_distress_engine", "no_invented_number", "no_unconfirmed_claim"):
        if fchk.get(k) is not True:
            errors.append(f"Forbidden safety check `forbidden_check.{k}` must be explicitly true")

    # --- Illusion of Novelty (4-step reveal/contrast/clock/proof) + Bespoke World Props (>= 09_) ---
    nov = p.get("novelty_arc") or {}
    missing_nov = [k for k in ("new_reveal", "belief_contrast", "urgency_clock", "bullseye_proof") if not str(nov.get(k) or "").strip()]
    if missing_nov:
        msg = f"Illusion of Novelty missing steps {missing_nov}"
        if is_enforced:
            errors.append(msg)
        else:
            warnings.append(msg)

    sig_props = [str(x).strip().lower() for x in (distinct.get("signature_props") or []) if str(x).strip()]
    if len(sig_props) < 3:
        msg = f"Bespoke world check requires >= 3 unique `distinctness.signature_props` (found {len(sig_props)})"
        if is_enforced:
            errors.append(msg)
        else:
            warnings.append(msg)
    elif videos_root:
        recent = _load_recent_psych(videos_root, vid, limit=5)
        if recent:
            last_ep, last_p = recent[-1]
            last_sig = {str(x).strip().lower() for x in ((last_p.get("distinctness") or {}).get("signature_props") or [])}
            overlap = sorted(set(sig_props) & last_sig)
            if overlap:
                errors.append(f"Bespoke world rule: signature_props {overlap} repeat previous episode {last_ep}")

    stats = {
        "present": True,
        "premise_score": sum(scores.get(k, 0) for k in REQUIRED_PREMISE_KEYS if isinstance(scores.get(k), int)),
        "hook_type": htype,
        "peak_emotion": peak.get("emotion"),
        "loop_closed_s": closed_at,
        "signature_props": len(sig_props),
    }
    if not is_enforced and errors:
        warnings.extend(errors)
        errors = []
    return len(errors) == 0, errors, warnings, stats
