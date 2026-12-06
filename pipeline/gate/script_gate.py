#!/usr/bin/env python3
"""Pocket Rules script gate. Offline, standard library only.

Usage:
    python script_gate.py script.json
    python script_gate.py script.json --record      # on PASS, append to data/history.json

Exit code 0 = PASS, 1 = hard rule failure, 2 = FLAGGED FOR ROSH (needs approval), 3 = bad input.
"""
import json
import re
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
LOCK = json.loads((HERE / "style.lock.json").read_text(encoding="utf-8"))
G = LOCK["gate"]
E = LOCK["enums"]
BEAT_ORDER = [
    "climax_hook", "context", "trigger", "internal_shift", "chain_reaction",
    "no_return", "peak_tension", "turning_point", "resolution", "punchline_loop",
]
LEGACY_BEAT_ORDER = ["hook", "stakes", "escalation", "payoff", "loop"]
DYNAMIC_BEAT_ORDER = ["hook", "micro_rehook", "escalate_1", "escalate_2", "head_fake", "payoff", "loop"]
WORD = re.compile(r"\$?\d+(?:,\d{3})+(?:\.\d+)?%?|[A-Za-z0-9$%'\u2019]+")
STOP = set("a an the and or but so to of in on at for with is are was were it its this that you your i me my we our they them he she his her as be by from not no".split())


def words(text):
    return WORD.findall(text)


def content_words(text):
    return {w.lower() for w in words(text) if w.lower() not in STOP and len(w) > 2}


def sentences(text):
    return [s.strip() for s in re.split(r"[.!?]+", text) if s.strip()]


def shingles(text, n=3):
    w = [x.lower() for x in words(text)]
    return {" ".join(w[i:i + n]) for i in range(max(0, len(w) - n + 1))}


def jaccard(a, b):
    if not a or not b:
        return 0.0
    return len(a & b) / len(a | b)


def _run_check(script, history):
    errs = []
    beats = script.get("beats", [])
    ids = [b.get("id") for b in beats]
    is_dynamic = (ids == DYNAMIC_BEAT_ORDER)
    if ids == BEAT_ORDER:
        hook_id, loop_id = "climax_hook", "punchline_loop"
        pre_payoff_ids = BEAT_ORDER[:7]
    elif is_dynamic:
        hook_id, loop_id = "hook", "loop"
        pre_payoff_ids = DYNAMIC_BEAT_ORDER[:5]
    elif ids == LEGACY_BEAT_ORDER:
        hook_id, loop_id = "hook", "loop"
        pre_payoff_ids = ["hook", "stakes", "escalation"]
    else:
        errs.append(f"beats must match {BEAT_ORDER} or {DYNAMIC_BEAT_ORDER}, got {ids}")
        return errs  # nothing else is reliable

    texts = {b["id"]: b.get("text", "").strip() for b in beats}
    narration = " ".join(texts[i] for i in ids)
    counts = {i: len(words(texts[i])) for i in ids}
    total = sum(counts.values())

    # 1. length
    v = LOCK["video"]
    dyn = v.get("dynamic_short_tier", {}) if is_dynamic else {}
    w_min = dyn.get("words_min", G["words_min"])
    w_max = dyn.get("words_max", G["words_max"])
    s_min = dyn.get("min_seconds", v["min_seconds"])
    s_max = dyn.get("max_seconds", v["max_seconds"])
    if not (w_min <= total <= w_max):
        errs.append(f"word count {total} outside {w_min}-{w_max}")
    est = total / G["words_per_second"]
    if not (s_min <= est <= s_max):
        errs.append(f"estimated {est:.0f}s outside {s_min}-{s_max}s")

    # 2. hook + hook_title
    hook_words = words(texts[hook_id])
    if len(hook_words) > G["hook_max_words"]:
        errs.append(f"hook has {len(hook_words)} words, max {G['hook_max_words']}")
    nums = [w for w in hook_words if any(c.isdigit() for c in w)]
    if len(nums) > G["hook_max_numbers"]:
        errs.append(f"hook has {len(nums)} numbers, max {G['hook_max_numbers']}")
    if script.get("hook_title") and script.get("hook_title").strip().lower() == script.get("title", "").strip().lower():
        errs.append("hook_title must withhold the answer (cannot equal title)")

    # 3/4. arc timing: turning_point/payoff must start inside the allowed fraction
    before = sum(counts[i] for i in pre_payoff_ids)
    frac = before / total if total else 0
    lo, hi = G["payoff_start_fraction"]
    if not (lo <= frac <= hi):
        errs.append(f"payoff starts at {frac:.0%} of the script, needs {lo:.0%}-{hi:.0%}")

    # 5. loop ending
    low = narration.lower()
    for phrase in LOCK["outro"]["forbidden_phrases"]:
        if phrase in low:
            errs.append(f"forbidden phrase in script: '{phrase}'")
    if ids == LEGACY_BEAT_ORDER and not (content_words(texts[hook_id]) & content_words(texts[loop_id])):
        errs.append("loop beat shares no content word with the hook")

    # 6. source (must be backed by verified psychology/text/transcript in sources.json or explicit research_citation)
    src = script.get("source", {})
    if not src.get("name"):
        errs.append("source.name missing")
    else:
        sources_path = HERE / "data" / "sources.json"
        if sources_path.exists():
            known = {s["name"].strip().lower() for s in json.loads(sources_path.read_text(encoding="utf-8"))}
            if src["name"].strip().lower() not in known and not script.get("research_citation"):
                errs.append(f"source '{src['name']}' is not in data/sources.json and has no research_citation (no ungrounded topics)")
    if src.get("type") not in E["source_type"]:
        errs.append(f"source.type must be one of {E['source_type']}")
    if src.get("culture") not in E["culture"]:
        errs.append(f"source.culture must be one of {E['culture']}")

    # 7. persona line and rule line must appear in narration
    pl = script.get("persona_line", "").strip()
    if not pl:
        errs.append("persona_line missing")
    elif pl.lower() not in low:
        errs.append("persona_line must appear word for word in the narration")
    rl = script.get("rule_line", "").strip()
    if not rl:
        errs.append("rule_line (the original insight) missing")
    elif rl.lower() not in low:
        errs.append("rule_line must appear word for word in the narration")

    # 8. description label
    desc = script.get("description", {})
    if G["required_label"] not in desc.get("label", "").lower():
        errs.append(f"description.label must contain '{G['required_label']}' and the source name")
    elif src.get("name") and src["name"].lower() not in desc.get("label", "").lower():
        errs.append("description.label must name the source")
    if not desc.get("question", "").strip().endswith("?"):
        errs.append("description.question must be a question")
    # Pre-render T20 metadata guard: reject banned openers in title/hook_title/question before wasting render time
    for meta_fld, meta_val in (("title", script.get("title", "")), ("hook_title", script.get("hook_title", "")), ("description.question", desc.get("question", ""))):
        for op in LOCK.get("script_style", {}).get("banned_openers", []):
            if op and re.search(r"\b" + re.escape(op) + r"\b", str(meta_val), re.I):
                errs.append(f"{meta_fld} contains banned opener '{op}' (caught pre-render)")

    # enums for variety fields
    for key in ("arc", "setting", "hook_formula"):
        if script.get(key) not in E[key]:
            errs.append(f"{key} must be one of {E[key]}")

    # beat tags (1 prop per beat + non-repeating pose) and T6/T7/T8B guards
    CREDDY_POSES = ("neutral", "glasses_slid", "shock")
    PENNY_POSES = ("neutral", "worried", "question", "arms_cross", "relieved")
    penny_dialogue_on = False
    chars_path = HERE.parent.parent / "data" / "characters.json"
    if chars_path.exists():
        try:
            _cp = json.loads(chars_path.read_text(encoding="utf-8")).get("characters", {}).get("penny", {})
            penny_dialogue_on = bool(_cp.get("dialogue_enabled", False))
        except Exception:
            penny_dialogue_on = False
    prev_pose = None
    tell_beats = []
    guest_chars = set()
    creddy_used = False
    penny_lines = 0
    for b in beats:
        ch = (b.get("character") or "bill").strip().lower()
        if ch not in ("bill", "creddy"):
            errs.append(f"beat '{b['id']}' unsupported character '{ch}' (no third-party characters)")
        elif ch != "bill":
            guest_chars.add(ch)
            if ch == "creddy":
                creddy_used = True
        spk = (b.get("speaker") or "bill").strip().lower()
        if spk not in ("bill", "penny"):
            errs.append(f"beat '{b['id']}' unsupported speaker '{spk}' (allowed: bill, penny)")
        elif spk == "penny":
            if not penny_dialogue_on:
                errs.append(f"beat '{b['id']}' speaker='penny' blocked: Penny dialogue is OFF by default (set characters.json penny.dialogue_enabled=true after Rosh confirms APPROVED T8B + second voice)")
            penny_lines += 1
        ppose = b.get("penny_pose")
        if ppose is not None and ppose not in PENNY_POSES:
            errs.append(f"beat '{b['id']}' unknown penny_pose '{ppose}' (allowed: {list(PENNY_POSES)})")
        pose = b.get("pose")
        valid_poses = CREDDY_POSES if ch == "creddy" else LOCK["character"]["poses"]
        if pose not in valid_poses:
            errs.append(f"beat '{b['id']}' ({ch}) pose must be one of {list(valid_poses)}")
        if prev_pose and pose == prev_pose:
            errs.append(f"beat '{b['id']}' repeats previous pose '{pose}'")
        prev_pose = pose
        vis = (b.get("vis") or b.get("prop") or "").strip()
        if not vis or "," in vis:
            errs.append(f"beat '{b['id']}' must specify exactly ONE single vis/prop id")
        if b.get("tell"):
            tell_beats.append(b["id"])
            if b["id"] in ("turning_point", "resolution", "punchline_loop", "payoff", "loop", "outro"):
                errs.append(f"beat '{b['id']}' cannot have tell=true on resolution/ending beat")
        emo = b.get("emotion")
        ALLOWED_EMOS = (
            "neutral", "shock", "smug", "sweat", "rage", "grief",
            "smirk_crooked", "brow_raise", "eyes_flat", "unbothered", "amused", "cold_stare",
        )
        if emo is not None and emo not in ALLOWED_EMOS:
            errs.append(f"beat '{b['id']}' unknown emotion '{emo}' (allowed: {', '.join(ALLOWED_EMOS)})")
    if penny_lines > 4:
        errs.append(f"Penny speaker lines allowed max 4 per video (found {penny_lines})")
    if len(guest_chars) > 1:
        errs.append(f"max 1 guest character per video (found {sorted(guest_chars)})")
    if len(tell_beats) > 1:
        errs.append(f"tell=true allowed max once per video (found {len(tell_beats)}: {tell_beats})")
    sig_count = low.count("i get what you want.")
    if sig_count > 1:
        errs.append(f"signature line 'I get what you want.' allowed max once per video (found {sig_count})")
    swipe_count = low.count("swipe now, think later.")
    if swipe_count > 1:
        errs.append(f"Creddy catchphrase 'Swipe now, think later.' allowed max once per video (found {swipe_count})")
    if creddy_used:
        credit_kw = re.search(r"\b(credit|debt|card|swipe|buy now|pay later|bnpl|apr|interest|installment)\b", low)
        if not credit_kw:
            errs.append("Creddy guest character only allowed on credit/debt/buy-now-pay-later scripts")
        bank_logo = re.search(r"\b(visa|mastercard|amex|american express|discover|chase|citibank|capital one|wells fargo|bank of america|rupay)\b", low)
        if bank_logo:
            errs.append(f"bank/card-network name not allowed with Creddy: '{bank_logo.group(1)}'")

    # international, banned jargon, financial advice guard, and readability
    flags = []
    for term in G["banned_regional_terms"] + G.get("banned_jargon", []):
        if re.search(r"\b" + re.escape(term.lower()) + r"\b", low) if term.isascii() else term.lower() in low:
            errs.append(f"banned term not allowed: '{term}'")
    adv = re.search(r"\b(you should|you need to|invest in|buy this|buy it now|sell your|put your money)\b", low)
    if adv and not script.get("advice_approved"):
        flags.append(f"FLAGGED FOR ROSH (viewer advice '{adv.group(1)}' found; do not auto-pass)")
    sents = sentences(narration)
    lens = [len(words(s)) for s in sents]
    if lens and max(lens) > G["max_sentence_words"]:
        errs.append(f"sentence of {max(lens)} words, max {G['max_sentence_words']}")
    if lens and sum(lens) / len(lens) > G["avg_sentence_words_max"]:
        errs.append(f"average sentence {sum(lens) / len(lens):.1f} words, max {G['avg_sentence_words_max']}")

    # variety against history (newest last)
    lb = G["variety_lookback"]
    recent = history[-lb:]
    for key in ("arc", "setting", "hook_formula"):
        if any(h.get(key) == script.get(key) for h in recent):
            errs.append(f"{key} '{script.get(key)}' used in the last {lb} videos")
    if any(h.get("culture") == src.get("culture") for h in recent):
        errs.append(f"source culture '{src.get('culture')}' used in the last {lb} videos")
    if any(h.get("source_name", "").lower() == src.get("name", "").lower()
           for h in history[-G["source_lookback"]:]):
        errs.append(f"source '{src.get('name')}' used in the last {G['source_lookback']} videos")
    mine = shingles(narration)
    for h in history[-G["similarity_lookback"]:]:
        sim = jaccard(mine, shingles(h.get("narration", "")))
        if sim >= G["similarity_max"]:
            errs.append(f"too similar to '{h.get('title')}' (similarity {sim:.2f})")

    return errs, flags, total, est


def check(script, history):
    """Backward-compatible wrapper returning errs list (on structural fail) or (errs, total, est)."""
    res = check_full(script, history)
    if isinstance(res, list):
        return res
    errs, _flags, total, est = res
    return errs, total, est


def check_full(script, history):
    """Return structural errs list OR (errs, flags, total, est)."""
    return _run_check(script, history)


# ---------------------------------------------------------------------------
# T14: Story-block gate (FLAGGED FOR ROSH only — never auto-fail or auto-fix)
# ---------------------------------------------------------------------------
# Confirmed 0-based beat mapping (A1):
#   big_question   -> beat 0 (climax_hook)
#   stakes         -> beat 1 (context; valid range beats 0..1)
#   head_fake_beat -> beat 7 (turning_point; valid second-half range beats 5..8)
#   rehook_beat    -> beat 9 (punchline_loop; last beat len(beats)-1)
# Schema:
#   "story": {"stakes": "...", "big_question": "...", "head_fake_beat": n, "rehook_beat": n}
# ---------------------------------------------------------------------------
def check_story(script):
    """Return (present: bool, list of FLAGGED FOR ROSH strings)."""
    flags = []
    story = script.get("story")
    if not story:
        return False, flags

    beats = script.get("beats", [])
    n_beats = len(beats)
    last_idx = max(0, n_beats - 1)

    stakes = story.get("stakes")
    bq = story.get("big_question")
    hf_beat = story.get("head_fake_beat")
    rh_beat = story.get("rehook_beat")
    stakes_beat = story.get("stakes_beat")

    if not isinstance(stakes, str) or not stakes.strip():
        flags.append("FLAGGED FOR ROSH: story.stakes is missing or empty")
    if not isinstance(bq, str) or not bq.strip():
        flags.append("FLAGGED FOR ROSH: story.big_question is missing or empty")
    elif not bq.strip().endswith("?"):
        flags.append("FLAGGED FOR ROSH: story.big_question should end with '?'")

    if stakes_beat is not None:
        if not isinstance(stakes_beat, int) or isinstance(stakes_beat, bool) or not (0 <= stakes_beat <= 1):
            flags.append(f"FLAGGED FOR ROSH: story.stakes_beat={stakes_beat!r} must be in first two beats (0..1)")

    if not isinstance(hf_beat, int) or isinstance(hf_beat, bool):
        flags.append("FLAGGED FOR ROSH: story.head_fake_beat is missing or not an integer beat index")
    elif not ((n_beats // 2) <= hf_beat < last_idx):
        flags.append(f"FLAGGED FOR ROSH: story.head_fake_beat={hf_beat} must be in second half (beats {n_beats // 2}..{last_idx - 1})")

    if not isinstance(rh_beat, int) or isinstance(rh_beat, bool):
        flags.append("FLAGGED FOR ROSH: story.rehook_beat is missing or not an integer beat index")
    elif rh_beat != last_idx:
        flags.append(f"FLAGGED FOR ROSH: story.rehook_beat={rh_beat} must equal the last beat ({last_idx})")

    return True, flags


# ---------------------------------------------------------------------------
# T14: Hook heuristic (warnings only, max 12 words locked; score 0-5)
# ---------------------------------------------------------------------------
CHARACTER_WORDS = {
    "bill", "creddy", "penny", "you", "your", "i", "me", "my", "we", "our",
    "he", "she", "they", "them", "someone", "anyone", "nobody", "everybody",
    "person", "people", "man", "woman", "guy", "girl", "kid", "child",
    "shopper", "buyer", "customer", "client", "worker", "boss", "manager",
    "clerk", "cashier", "investor", "saver", "spender", "friend", "neighbor",
    "doctor", "teacher", "student", "parent", "founder", "leo",
}
NUMBER_WORDS = {
    "zero", "one", "two", "three", "four", "five", "six", "seven", "eight",
    "nine", "ten", "eleven", "twelve", "twenty", "thirty", "forty", "fifty",
    "hundred", "thousand", "million", "half", "double", "triple", "once", "twice",
}
TIME_BEFORE_AFTER_WORDS = {
    "today", "yesterday", "tomorrow", "now", "later", "before", "after",
    "used", "ago", "minute", "minutes", "hour", "hours", "day", "days",
    "week", "weeks", "month", "months", "year", "years", "morning", "night",
    "am", "pm", "instant", "instantly", "forever", "first", "last",
}
CAST_LIST = {"bill", "creddy", "penny"}
ALLOWED_PROPER_NON_PEOPLE = {
    "i", "monday", "tuesday", "wednesday", "thursday", "friday", "saturday", "sunday",
    "january", "february", "march", "april", "may", "june", "july", "august",
    "september", "october", "november", "december", "black", "amazon", "us", "usa",
}


def hook_heuristic(script):
    """Return (score int 0-5, checklist list of str, hook_word_count int, max_words int)."""
    beats = {b["id"]: b.get("text", "") for b in script.get("beats", [])}
    hook_text = (beats.get("climax_hook") or beats.get("hook") or "").strip()
    hook_words_list = words(hook_text)
    low_words = {w.lower() for w in hook_words_list}
    max_w = G["hook_max_words"]  # locked at 12

    score = 0
    checklist = []

    # 1. Person or character present
    has_char = bool(low_words & CHARACTER_WORDS)
    if has_char:
        score += 1
        hits = sorted(low_words & CHARACTER_WORDS)[:2]
        checklist.append(f"[PASS] +1 person or character present ({', '.join(hits)})")
    else:
        checklist.append("[WARN]  0 no person or character in hook")

    # 2. Specific number, time, or clear before/after
    has_digit = any(any(c.isdigit() for c in w) for w in hook_words_list)
    has_num_or_time = has_digit or bool(low_words & NUMBER_WORDS) or bool(low_words & TIME_BEFORE_AFTER_WORDS)
    if has_num_or_time:
        score += 1
        checklist.append("[PASS] +1 specific number, time, or clear before/after")
    else:
        checklist.append("[WARN]  0 no specific number, time, or before/after")

    # 3. The how is hidden (hook_title differs from title)
    ht = (script.get("hook_title") or "").strip().lower()
    t = (script.get("title") or "").strip().lower()
    if ht and t and ht != t:
        score += 1
        checklist.append("[PASS] +1 how is hidden (hook_title differs from title)")
    else:
        checklist.append("[WARN]  0 hook_title missing or identical to title")

    # 4. No promise of a money outcome with a time frame
    low_hook = hook_text.lower()
    has_money_outcome = bool(re.search(
        r"(\$\d|\d[\d,.]*\s*(?:dollars?|bucks|%)|double\s+your|triple\s+your|make\s+\$?\d|earn\s+\$?\d|get\s+rich|retire\s+in)",
        low_hook,
    ))
    has_timeframe = bool(re.search(r"\bin\s+\d+\s+(?:second|minute|hour|day|week|month|year)s?\b", low_hook))
    if not (has_money_outcome and has_timeframe):
        score += 1
        checklist.append("[PASS] +1 no money-outcome + timeframe promise")
    else:
        checklist.append("[WARN]  0 promises money outcome with a timeframe")

    # 5. No invented statistic and no invented named person presented as real
    has_source = bool((script.get("source") or {}).get("name", "").strip())
    has_unbacked_stat = (not has_source) and bool(
        re.search(r"(\d+\s*%|studies\s+show|research\s+(?:proves|shows)|scientists\s+found)", low_hook)
    )
    # Non-sentence-start capitalised tokens in hook not in cast list or source name
    src_words = {w.lower() for w in words((script.get("source") or {}).get("name", ""))}
    hook_tokens = re.findall(r"\b[A-Z][a-z]{2,}\b", hook_text)
    invented_names = [
        tok for idx_tok, tok in enumerate(hook_tokens)
        if not hook_text.startswith(tok)
        and tok.lower() not in CAST_LIST
        and tok.lower() not in ALLOWED_PROPER_NON_PEOPLE
        and tok.lower() not in src_words
    ]
    if not has_unbacked_stat and not invented_names:
        score += 1
        checklist.append("[PASS] +1 no unbacked statistic or invented real-person name")
    else:
        reasons = []
        if has_unbacked_stat:
            reasons.append("stat claim without source")
        if invented_names:
            reasons.append(f"name {invented_names} not in cast/source")
        checklist.append(f"[WARN]  0 {'; '.join(reasons)}")

    # Informational locked word limit (12 max; non-questions NOT penalized)
    if len(hook_words_list) <= max_w:
        checklist.append(f"[INFO]    hook length {len(hook_words_list)}/{max_w} words (max locked at {max_w})")
    else:
        checklist.append(f"[WARN]    hook length {len(hook_words_list)}/{max_w} words exceeds max {max_w}")

    return score, checklist


def check_emotions_warn(script):
    """T9 emotion warnings (WARN only, exit 0): >4 non-neutral beats or same emotion on adjacent beats."""
    warns = []
    beats = script.get("beats", [])
    non_neutral = 0
    prev_emo = "neutral"
    for b in beats:
        emo = b.get("emotion") or "neutral"
        if emo != "neutral":
            non_neutral += 1
            if emo == prev_emo:
                warns.append(f"WARN: same emotion '{emo}' appears on adjacent beats (before/at '{b.get('id')}')")
        prev_emo = emo
    if non_neutral > 4:
        warns.append(f"WARN: {non_neutral} beats use a non-neutral emotion (recommended max 4)")
    return warns


def main():
    if len(sys.argv) < 2:
        print(__doc__)
        return 3
    path = Path(sys.argv[1])
    try:
        script = json.loads(path.read_text(encoding="utf-8"))
    except Exception as e:  # noqa: BLE001
        print(f"cannot read {path}: {e}")
        return 3
    hist_path = HERE / "data" / "history.json"
    history = json.loads(hist_path.read_text(encoding="utf-8")) if hist_path.exists() else []

    result = check_full(script, history)
    if isinstance(result, list):  # structural failure
        print("FAIL")
        for e in result:
            print(" -", e)
        return 1
    errs, adv_flags, total, est = result

    story_present, story_flags = check_story(script)
    emo_warns = check_emotions_warn(script)
    all_flags = list(adv_flags) + list(story_flags)
    h_score, h_checklist = hook_heuristic(script)

    if not story_present:
        print("story: not provided")
    for w_msg in emo_warns:
        print(w_msg)

    if errs:
        print(f"FAIL ({total} words, ~{est:.0f}s)")
        for e in errs:
            print(" -", e)
        if all_flags:
            print("FLAGGED FOR ROSH (needs Rosh approval):")
            for f_msg in all_flags:
                print(f"  ! {f_msg}")
        print(f"HOOK HEURISTIC: {h_score}/5  (heuristic, not a predictor)")
        for item in h_checklist:
            print(f"  {item}")
        return 1

    print(f"HOOK HEURISTIC: {h_score}/5  (heuristic, not a predictor)")
    for item in h_checklist:
        print(f"  {item}")

    if all_flags:
        print("FLAGGED FOR ROSH (needs Rosh approval — exit 2, never auto-pass):")
        for f_msg in all_flags:
            print(f"  ! {f_msg}")
        print(f"NEEDS APPROVAL ({total} words, ~{est:.0f}s)")
        return 2

    print(f"PASS ({total} words, ~{est:.0f}s)")
    if "--record" in sys.argv:
        narration = " ".join(b["text"].strip() for b in script["beats"])
        history.append({
            "title": script.get("title"),
            "arc": script["arc"], "setting": script["setting"],
            "hook_formula": script["hook_formula"],
            "culture": script["source"]["culture"],
            "source_name": script["source"]["name"],
            "narration": narration,
        })
        hist_path.parent.mkdir(exist_ok=True)
        hist_path.write_text(json.dumps(history, indent=2), encoding="utf-8")
        print("recorded to data/history.json")
    return 0


if __name__ == "__main__":
    sys.exit(main())
