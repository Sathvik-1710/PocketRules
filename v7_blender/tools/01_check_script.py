"""Gate 1 CLI validator for PocketRules v7_blender episode scripts.

Usage:
    python tools/01_check_script.py <path/to/episode.json> [--published <path/to/published.json>]

Exits 0 on PASS, 1 on FAIL.
"""
from __future__ import annotations

import argparse
import json
import os
import re
import sys
from typing import Any, Dict, List, Optional, Tuple

DEFAULT_PUBLISHED_JSON = r"D:\Roshan\PocketRules\data\published.json"

GENERIC_HOOK_PHRASES = (
    "did you know",
    "have you ever",
    "in this video",
    "today we",
    "today i",
    "here is why",
    "here's why",
    "stop scrolling",
    "wait until the end",
)

FORBIDDEN_CTA_PHRASES = (
    "subscribe",
    "like and share",
    "comment below",
    "hit the bell",
    "link in bio",
    "follow for more",
)

VALID_CAM_TYPES = frozenset({"ESTABLISH", "MEDIUM_2SHOT", "CLOSEUP_REACT", "MACRO_INSERT"})

TITLE_STOPWORDS = frozenset({
    "the", "a", "an", "why", "how", "you", "your", "for", "of", "to", "in",
    "is", "are", "was", "were", "on", "that", "this", "what", "and", "or",
    "it", "its", "made", "make", "him", "her", "his", "she", "he", "they",
    "with", "from", "into", "when", "who", "trick", "trap", "secret",
})


def _norm_text(s: str) -> str:
    return re.sub(r"\s+", " ", re.sub(r"[^\w\s']", " ", (s or "").lower())).strip()


def _words(s: str) -> List[str]:
    return re.findall(r"[A-Za-z0-9']+", s or "")


def _title_keywords(title: str) -> set[str]:
    toks = [t for t in re.findall(r"[a-z0-9]+", (title or "").lower()) if len(t) >= 3 or t.isdigit()]
    return {t for t in toks if t not in TITLE_STOPWORDS}


def _slug_core(raw: str) -> str:
    s = (raw or "").strip().lower()
    # Strip leading episode code prefix like q09_ or ep01_
    s = re.sub(r"^(q\d+|ep\d+)_+", "", s)
    return s.replace("_", "-")


def _check_published_duplicates(
    ep: Dict[str, Any],
    published_path: Optional[str],
    errors: List[str],
) -> None:
    if not published_path or not os.path.isfile(published_path):
        return
    try:
        with open(published_path, encoding="utf-8") as fp:
            pub = json.load(fp)
    except Exception as exc:
        errors.append(f"DUPLICATE: failed reading {published_path}: {exc}")
        return
    if not isinstance(pub, dict):
        return

    slug = _slug_core(str(ep.get("topic_slug", "")))
    title = str(ep.get("title", ""))
    t_kw = _title_keywords(title)

    for key, entry in pub.items():
        if not isinstance(entry, dict):
            continue
        pub_id = str(entry.get("episode_id") or key)
        pub_slug = _slug_core(pub_id)
        if slug and (slug == pub_slug or slug == key.lower()):
            errors.append(
                f"DUPLICATE TOPIC: topic_slug={ep.get('topic_slug')!r} matches already-published "
                f"{pub_id!r} ({entry.get('title', '')!r})."
            )
            return
        pub_title = str(entry.get("title", ""))
        p_kw = _title_keywords(pub_title)
        if t_kw and p_kw:
            common = t_kw & p_kw
            overlap = len(common) / max(1, min(len(t_kw), len(p_kw)))
            if (len(common) >= 3 and overlap >= 0.65) or _norm_text(title) == _norm_text(pub_title):
                errors.append(
                    f"DUPLICATE TITLE: {title!r} has high keyword overlap ({sorted(common)}) with "
                    f"published {pub_id!r} ({pub_title!r})."
                )
                return


def _validate_dopamine_loop(
    ep: Dict[str, Any],
    fmt: str,
    lines: List[Dict[str, Any]],
    shots: List[Dict[str, Any]],
    errors: List[str],
) -> None:
    """Validate 4-Step Dopamine Loop, Planted Callback, and Affiliate FTC rules (when active)."""
    dl = ep.get("dopamine_loop")
    if not isinstance(dl, dict):
        errors.append("DOPAMINE LOOP: missing 'dopamine_loop' object (stakes, big_question, planted_callback, head_fake, cascading_rehook).")
        return

    for key in ("stakes", "big_question", "planted_callback", "head_fake", "cascading_rehook"):
        if not str(dl.get(key) or "").strip():
            errors.append(f"DOPAMINE LOOP: missing or empty dopamine_loop.{key!r}.")

    # Ensure >= 1 MACRO_INSERT payoff exists for planted visual prop callback
    has_macro = any(str(sh.get("cam_type") or "").upper() == "MACRO_INSERT" and sh.get("macro_prop") for sh in shots)
    if not has_macro:
        errors.append("PLANTED CALLBACK: dopamine_loop scripts require at least one MACRO_INSERT shot with 'macro_prop'.")

    # Reject abstract percentage tips ("18% more", "42% likely") and brand trivia
    abstract_pct_re = re.compile(
        r"\b\d+(?:\.\d+)?%\s*(?:more|less|better|worse|higher|lower|faster|slower|likely|chance|of\s+(?:people|buyers|studies))\b",
        re.I,
    )
    trivia_re = re.compile(r"\b(?:fun fact|brand trivia|trivia question|founded in \d{4})\b", re.I)
    for ln in lines:
        txt = str(ln.get("text") or "")
        lid = ln.get("id", "?")
        m_pct = abstract_pct_re.search(txt)
        if m_pct:
            errors.append(f"ABSTRACT STAT: line {lid!r} uses abstract % tip {m_pct.group(0)!r}; use concrete character dollar stakes instead.")
        m_triv = trivia_re.search(txt)
        if m_triv:
            errors.append(f"TRIVIA BANNED: line {lid!r} uses banned trivia phrase {m_triv.group(0)!r}.")

    # Opening line: NO question openers ("Why", "How", "What", "Did", "Have") or trailing "?"
    if lines:
        l0_raw = str(lines[0].get("text") or "").strip()
        first_word = re.split(r"\s+", l0_raw.lower())[0].strip("\"'“”‘’.,!?") if l0_raw else ""
        if first_word in {"why", "how", "what", "did", "have"} or l0_raw.endswith("?"):
            errors.append(
                f"HOOK QUESTION OPENER: opening line {lines[0].get('id', 'l01')!r} must open with a third-person physical act, not a question ({l0_raw!r})."
            )

    # Short estimated runtime strictly <= 59.0s (45-58s target at 175 WPM; VoiceStudio ~175 WPM)
    total_words = sum(len(_words(str(ln.get("text") or ""))) for ln in lines)
    est_sec = (total_words / 175.0) * 60.0
    if fmt == "short" and est_sec > 59.0:
        errors.append(
            f"SHORT RUNTIME CAP: estimated {est_sec:.1f}s ({total_words} words at 175 WPM) exceeds strict 59.0s limit (target <= 165 words / <= 58s)."
        )

    # Full shot-to-script coverage: shot_total_s must cover >= 80% of est_sec_175wpm
    shot_total_s = sum(float(sh.get("duration_s") or 0.0) for sh in shots)
    if est_sec > 0 and shot_total_s < 0.80 * est_sec:
        errors.append(
            f"SHOT COVERAGE: shot_total_s={shot_total_s:.1f}s covers < 80% of est_sec_175wpm={est_sec:.1f}s (must cover >= 80%)."
        )

    # Pivot bridge phrase in second half of script + zero CTA/outro filler in final line
    pivot_bridge_re = re.compile(r"\b(?:you see|here's why|here is why|the trick|the truth|turns out)\b", re.I)
    cum_w = 0
    second_half_text = []
    for ln in lines:
        txt = str(ln.get("text") or "")
        wc = len(_words(txt))
        if (cum_w + wc) / max(1, total_words) >= 0.48 or str(ln.get("beat") or "").strip().lower() == "pivot":
            second_half_text.append(txt)
        cum_w += wc
    if not pivot_bridge_re.search(" ".join(second_half_text)):
        errors.append(
            "PIVOT BRIDGE: second half of script must include a tight twist bridge ('You see,' / 'Here's why' / 'The trick' / 'The truth')."
        )

    if lines:
        last_txt = str(lines[-1].get("text") or "")
        outro_re = re.compile(
            r"\b(?:subscribe|like and share|comment below|follow for more|link in bio|thanks for watching|don't forget to|check out our)\b",
            re.I,
        )
        m_outro = outro_re.search(last_txt)
        if m_outro:
            errors.append(
                f"FINAL LINE OUTRO/CTA: final line {lines[-1].get('id', '?')!r} contains banned CTA/outro filler {m_outro.group(0)!r}."
            )

    # Bespoke visual brief required for Step 3 set/prop generation
    bvb = ep.get("bespoke_visual_brief")
    if not isinstance(bvb, dict):
        errors.append("BESPOKE BRIEF: missing 'bespoke_visual_brief' object (setting_type, theme, time_of_day, signature_foreground_prop, custom_sign_text).")
    else:
        for bkey in ("signature_foreground_prop", "time_of_day"):
            if not str(bvb.get(bkey) or "").strip():
                errors.append(f"BESPOKE BRIEF: missing or empty bespoke_visual_brief.{bkey!r}.")

    # Check long-form FTC disclosure inside publish_metadata
    if fmt == "long":
        pm = ep.get("publish_metadata") or {}
        desc = str(pm.get("description") or "")
        ftc = "As an Amazon Associate I earn from qualifying purchases."
        if ftc not in desc:
            errors.append(f"AFFILIATE FTC: long format publish_metadata.description must include exact FTC disclosure {ftc!r}.")


def validate_episode(
    ep: Dict[str, Any],
    published_path: Optional[str] = DEFAULT_PUBLISHED_JSON,
    check_dopamine: Optional[bool] = None,
) -> Tuple[List[str], List[str], Dict[str, Any]]:
    """Validate an episode dict against v7_blender Gate 1 rules.

    Returns `(errors, warnings, stats)`. Empty `errors` indicates PASS.
    """
    errors: List[str] = []
    warnings: List[str] = []

    fmt = str(ep.get("format", "")).strip().lower()
    if fmt not in ("short", "long"):
        errors.append(f"FORMAT: expected 'short' or 'long', got {ep.get('format')!r}.")
        return errors, warnings, {}

    lines = ep.get("lines") or []
    shots = ep.get("shots") or []
    beats_meta = ep.get("beats") or []

    if not lines:
        errors.append("LINES: episode has no spoken/VO lines.")
        return errors, warnings, {}
    if not shots:
        errors.append("SHOTS: episode has no shots.")
        return errors, warnings, {}

    # 1. Word count & runtime budget (175 WPM matches real VoiceStudio speed=1.10 pacing)
    line_word_counts = [len(_words(str(ln.get("text", "")))) for ln in lines]
    total_words = sum(line_word_counts)
    est_sec_175 = (total_words / 175.0) * 60.0

    if fmt == "short":
        if not (135 <= total_words <= 185):
            errors.append(
                f"WORD BUDGET (short): got {total_words} words (expected 135-185, target <= 165; "
                f"~{est_sec_175:.1f}s at 175 WPM)."
            )
        elif not (140 <= total_words <= 170):
            warnings.append(
                f"WORD BUDGET (short): {total_words} words (~{est_sec_175:.1f}s) is outside ideal 140-170 window."
            )
    else:
        if not (700 <= total_words <= 1000):
            errors.append(
                f"WORD BUDGET (long): got {total_words} words (expected 700-1000; ~{est_sec_175 / 60.0:.2f} min at 175 WPM)."
            )

    # 2. Hook & Anti-Slop Check
    first_text = _norm_text(str(lines[0].get("text", "")))
    opener_combo = _norm_text(" ".join(str(ln.get("text", "")) for ln in lines[:2]))
    for bad in GENERIC_HOOK_PHRASES:
        if bad in first_text or opener_combo.startswith(bad):
            errors.append(
                f"HOOK SLOP: line {lines[0].get('id', 'l01')!r} uses forbidden generic opener {bad!r}."
            )

    line_by_id = {str(ln.get("id")): ln for ln in lines if ln.get("id")}
    shot0 = shots[0]
    shot0_beats = {
        str(line_by_id[lid].get("beat", "")).lower()
        for lid in (shot0.get("line_ids") or [])
        if str(lid) in line_by_id
    }
    first_line_beat = str(lines[0].get("beat", "")).lower()
    if "hook" not in shot0_beats and first_line_beat != "hook":
        errors.append("HOOK BEAT: Shot 1 / Line 1 must belong to beat 'hook'.")
    action0 = str(shot0.get("action_note", "")).strip()
    if len(_words(action0)) < 3:
        errors.append(
            f"HOOK ACTION: Shot 1 ({shot0.get('id', 's01')}) must specify a concrete physical action_note at t=0."
        )
    active_hook_actions = {
        "crouch_and_work", "slam_on_surface", "toss", "wipe_reveal",
        "hand_over", "walk_to", "reach_and_grab", "celebrate_hop",
    }
    shot0_action_types = {str(a.get("type", "")).strip().lower() for a in (shot0.get("actions") or [])}
    if not (shot0_action_types & active_hook_actions):
        errors.append(
            f"HOOK PHYSICAL ACTION: Shot 1 ({shot0.get('id', 's01')}) must declare at least one physical action "
            f"({sorted(active_hook_actions)}); passive standing hooks are rejected."
        )

    # 3. Required Narrative Beats & Pivot Position
    line_beats = [str(ln.get("beat", "")).strip().lower() for ln in lines]
    meta_beats = [str(b.get("type", "")).strip().lower() for b in beats_meta]
    all_beats = set(line_beats) | set(meta_beats)

    for req in ("hook", "contrast", "pivot", "payoff", "loop_bridge"):
        if req not in all_beats:
            errors.append(f"MISSING BEAT: required narrative beat {req!r} not found.")
    if "rehook" not in all_beats and "fakehead" not in all_beats:
        errors.append("MISSING BEAT: script must include at least one 'rehook' or 'fakehead' beat.")

    # Compute pivot word-offset fraction
    if "pivot" in line_beats:
        cum = 0
        pivot_ranges: List[Tuple[float, float]] = []
        for ln, wc in zip(lines, line_word_counts):
            start_f = cum / max(1, total_words)
            cum += wc
            end_f = cum / max(1, total_words)
            if str(ln.get("beat", "")).strip().lower() == "pivot":
                pivot_ranges.append((start_f, end_f))
        p_mid = (pivot_ranges[0][0] + pivot_ranges[-1][1]) * 0.5
        if not (0.52 <= p_mid <= 0.76):
            errors.append(
                f"PIVOT TIMING: pivot midpoint is at {p_mid * 100:.1f}% of words (required 52%-76%)."
            )
    elif "pivot" in all_beats:
        errors.append("PIVOT TIMING: 'pivot' beat exists in beats[] metadata but has no lines tagged beat='pivot'.")

    if fmt == "long":
        # Count contiguous rehook blocks in lines + distinct rehook entries in beats[]
        rehook_runs = 0
        prev_b = None
        for b in line_beats:
            if b == "rehook" and prev_b != "rehook":
                rehook_runs += 1
            prev_b = b
        rehook_meta = sum(1 for b in meta_beats if b == "rehook")
        if max(rehook_runs, rehook_meta) < 3:
            errors.append(
                f"LONG RETENTION: long format requires >= 3 spaced 'rehook' beats "
                f"(found {rehook_runs} in lines, {rehook_meta} in beats)."
            )

    # 4. Zero Spoken CTA Check
    for ln in lines:
        norm = _norm_text(str(ln.get("text", "")))
        for cta in FORBIDDEN_CTA_PHRASES:
            if cta in norm:
                errors.append(
                    f"FORBIDDEN CTA: line {ln.get('id', '?')!r} contains spoken CTA {cta!r}; move prompts to pinned_comment_dilemma."
                )

    # 5. Lip-Sync Hygiene Check
    dialogue_words = 0
    for ln, wc in zip(lines, line_word_counts):
        lid = ln.get("id", "?")
        spk = str(ln.get("speaker", "")).strip()
        if not spk:
            errors.append(f"SPEAKER: line {lid!r} is missing 'speaker'.")
        if "is_dialogue" not in ln or not isinstance(ln["is_dialogue"], bool):
            errors.append(f"LIPSYNC: line {lid!r} must declare boolean 'is_dialogue'.")
            continue
        is_dlg = ln["is_dialogue"]
        if spk.lower() == "narrator" and is_dlg:
            errors.append(
                f"LIPSYNC VIOLATION: line {lid!r} has speaker='narrator' with is_dialogue=true (narrator VO must never drive character mouths)."
            )
        if is_dlg:
            dialogue_words += wc

    dlg_frac = dialogue_words / max(1, total_words)
    if dlg_frac > 0.35:
        errors.append(
            f"DIALOGUE RATIO: is_dialogue=true covers {dlg_frac * 100:.1f}% of words ({dialogue_words}/{total_words} > 35%)."
        )

    # 6. Camera & Pacing Check + Zero Dead Shots
    durations: List[float] = []
    state_change_beats = 0
    state_action_types = {"wipe_reveal", "cascade", "slam_on_surface", "toss", "hand_over"}
    for sh in shots:
        sid = sh.get("id", "?")
        cam_type = str(sh.get("cam_type", "")).strip()
        if cam_type not in VALID_CAM_TYPES:
            errors.append(
                f"CAMERA: shot {sid!r} has invalid cam_type={cam_type!r}; valid: {sorted(VALID_CAM_TYPES)}."
            )
        dur = sh.get("duration_s")
        if dur is None or float(dur) <= 0.0:
            errors.append(f"PACING: shot {sid!r} has non-positive duration_s={dur!r}.")
        else:
            fdur = float(dur)
            durations.append(fdur)
            if fdur > 6.0:
                errors.append(f"STATIC SHOT: shot {sid!r} duration_s={fdur:.2f}s exceeds 6.0s maximum.")

        has_actions = bool(sh.get("actions"))
        has_expr = bool(sh.get("expr_map"))
        has_macro = bool(sh.get("macro_prop"))
        if not (has_actions or has_expr or has_macro):
            errors.append(f"DEAD SHOT: shot {sid!r} must specify at least one actions, expr_map, or macro_prop entry.")
        if has_macro:
            state_change_beats += 1
        for act in (sh.get("actions") or []):
            if str(act.get("type", "")).strip() in state_action_types:
                state_change_beats += 1

    asl = sum(durations) / len(durations) if durations else 0.0
    if durations and not (2.0 <= asl <= 4.2):
        errors.append(f"PACING ASL: Average Shot Length is {asl:.2f}s (required 2.0s-4.2s).")

    # Anti-Monotony: disallow 3+ consecutive shots sharing exact (set, cam_type) without move/angle variation
    diff_moves = {"punch_in", "push_in", "whip_pan", "pull_out", "snap_zoom"}
    for i in range(len(shots) - 2):
        sa, sb, sc_ = shots[i], shots[i + 1], shots[i + 2]
        ka = (str(sa.get("set", "")).strip(), str(sa.get("cam_type", "")).strip())
        kb = (str(sb.get("set", "")).strip(), str(sb.get("cam_type", "")).strip())
        kc = (str(sc_.get("set", "")).strip(), str(sc_.get("cam_type", "")).strip())
        if ka == kb == kc:
            angles = {str(sa.get("angle", "")).strip(), str(sb.get("angle", "")).strip(), str(sc_.get("angle", "")).strip()}
            moves = [str(sa.get("move", "")).strip().lower(), str(sb.get("move", "")).strip().lower(), str(sc_.get("move", "")).strip().lower()]
            has_angle_var = len({a for a in angles if a}) >= 2 or ("" in angles and len(angles) >= 2)
            has_move_var = any(m in diff_moves for m in moves) and len(set(moves)) >= 2
            if not (has_angle_var or has_move_var):
                errors.append(
                    f"CONSECUTIVE STATIC FRAMING: shots {sa.get('id','?')}, {sb.get('id','?')}, {sc_.get('id','?')} "
                    f"repeat {ka} consecutively without a differentiating move (punch_in/push_in/whip_pan/pull_out) or angle."
                )

    # 7. World Density & Hero Prop Rule (`world_dressing` >= 2 hero props + >= 1 state-change/macro)
    wd = ep.get("world_dressing") or {}
    hero_prop_count = 0
    if isinstance(wd, dict):
        for _set_k, set_cfg in wd.items():
            if isinstance(set_cfg, dict):
                hero_prop_count += len(set_cfg.get("hero_props") or [])
    if hero_prop_count < 2:
        errors.append(
            f"WORLD DRESSING: world_dressing must declare >= 2 hero_props (found {hero_prop_count})."
        )
    if state_change_beats < 1:
        errors.append(
            "STATE CHANGE: script must include >= 1 state-change/macro/physics beat "
            "(wipe_reveal, macro_prop, cascade, slam_on_surface, toss, or hand_over)."
        )

    # 8. Topic Burn / Duplicate Check
    _check_published_duplicates(ep, published_path, errors)

    # 9. Optional 4-Step Dopamine Loop & Affiliate Check (active on --check-dopamine or when dopamine_loop present)
    run_dopamine = check_dopamine if check_dopamine is not None else ("dopamine_loop" in ep)
    if run_dopamine:
        _validate_dopamine_loop(ep, fmt, lines, shots, errors)

    stats = {
        "format": fmt,
        "words": total_words,
        "est_sec_175wpm": round(est_sec_175, 1),
        "dialogue_pct": round(dlg_frac * 100.0, 1),
        "shots": len(shots),
        "asl_s": round(asl, 2),
        "shot_total_s": round(sum(durations), 2),
        "hero_props": hero_prop_count,
        "state_change_beats": state_change_beats,
    }
    return errors, warnings, stats


def main(argv: Optional[List[str]] = None) -> int:
    ap = argparse.ArgumentParser(description="Gate 1 PocketRules v7_blender script validator")
    ap.add_argument("episode_json", help="Path to episode.json")
    ap.add_argument("--published", default=DEFAULT_PUBLISHED_JSON, help="Path to published.json for duplicate check")
    ap.add_argument("--check-dopamine", action="store_true", help="Enforce 4-Step Dopamine Loop, Planted Callback, and long-form FTC checks")
    args = ap.parse_args(argv)

    with open(args.episode_json, encoding="utf-8") as fp:
        ep = json.load(fp)

    errors, warnings, stats = validate_episode(
        ep,
        published_path=args.published,
        check_dopamine=(True if args.check_dopamine else None),
    )
    print(f"[Gate 1] {args.episode_json} | stats={json.dumps(stats)}")
    for w in warnings:
        print(f"  WARN: {w}")
    if errors:
        for e in errors:
            print(f"  ERROR: {e}")
        print(f"[Gate 1] FAIL ({len(errors)} error(s))")
        return 1
    print("[Gate 1] PASS")
    return 0


if __name__ == "__main__":
    sys.exit(main())
