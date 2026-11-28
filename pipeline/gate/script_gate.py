#!/usr/bin/env python3
"""Pocket Rules script gate. Offline, standard library only.

Usage:
    python script_gate.py script.json
    python script_gate.py script.json --record      # on PASS, append to data/history.json

Exit code 0 = PASS, 1 = FAIL (reasons printed), 2 = bad input.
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
WORD = re.compile(r"[A-Za-z0-9$%'\u2019]+")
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


def check(script, history):
    errs = []
    beats = script.get("beats", [])
    ids = [b.get("id") for b in beats]
    if ids == BEAT_ORDER:
        hook_id, loop_id = "climax_hook", "punchline_loop"
        pre_payoff_ids = BEAT_ORDER[:7]
    elif ids == LEGACY_BEAT_ORDER:
        hook_id, loop_id = "hook", "loop"
        pre_payoff_ids = ["hook", "stakes", "escalation"]
    else:
        errs.append(f"beats must match {BEAT_ORDER}, got {ids}")
        return errs  # nothing else is reliable

    texts = {b["id"]: b.get("text", "").strip() for b in beats}
    narration = " ".join(texts[i] for i in ids)
    counts = {i: len(words(texts[i])) for i in ids}
    total = sum(counts.values())

    # 1. length
    if not (G["words_min"] <= total <= G["words_max"]):
        errs.append(f"word count {total} outside {G['words_min']}-{G['words_max']}")
    est = total / G["words_per_second"]
    v = LOCK["video"]
    if not (v["min_seconds"] <= est <= v["max_seconds"]):
        errs.append(f"estimated {est:.0f}s outside {v['min_seconds']}-{v['max_seconds']}s")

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

    # enums for variety fields
    for key in ("arc", "setting", "hook_formula"):
        if script.get(key) not in E[key]:
            errs.append(f"{key} must be one of {E[key]}")

    # beat tags (1 prop per beat + non-repeating pose)
    prev_pose = None
    for b in beats:
        pose = b.get("pose")
        if pose not in LOCK["character"]["poses"]:
            errs.append(f"beat '{b['id']}' pose must be one of {LOCK['character']['poses']}")
        if prev_pose and pose == prev_pose:
            errs.append(f"beat '{b['id']}' repeats previous pose '{pose}'")
        prev_pose = pose
        vis = (b.get("vis") or b.get("prop") or "").strip()
        if not vis or "," in vis:
            errs.append(f"beat '{b['id']}' must specify exactly ONE single vis/prop id")

    # international, banned jargon, financial advice guard, and readability
    for term in G["banned_regional_terms"] + G.get("banned_jargon", []):
        if re.search(r"\b" + re.escape(term.lower()) + r"\b", low) if term.isascii() else term.lower() in low:
            errs.append(f"banned term not allowed: '{term}'")
    adv = re.search(r"\b(you should|you need to|invest in|buy this|buy it now|sell your|put your money)\b", low)
    if adv and not script.get("advice_approved"):
        errs.append(f"FLAGGED FOR ROSH (viewer advice '{adv.group(1)}' found; do not auto-pass)")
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

    return errs, total, est


# ---------------------------------------------------------------------------
# T14: Story-block gate (FLAGGED FOR ROSH only — never hard fail)
# ---------------------------------------------------------------------------
# Beat mapping:
#   big_question -> climax_hook  (the curiosity gap the hook opens)
#   stakes       -> context + trigger  (what is at stake early on)
#   head_fake    -> internal_shift + chain_reaction  (wrong path / false belief)
#   rehook       -> punchline_loop  (loop back to opening)
# ---------------------------------------------------------------------------
def check_story(script):
    """Return list of soft flag strings (FLAGGED FOR ROSH). Empty = nothing to flag."""
    flags = []
    story = script.get("story")
    if not story:
        return flags  # block is optional; absence is never a flag

    bq = (story.get("big_question") or "").strip()
    stakes = (story.get("stakes") or "").strip()
    head_fake = (story.get("head_fake") or "").strip()
    rehook = (story.get("rehook") or "").strip()

    if bq and not bq.endswith("?"):
        flags.append("story.big_question should be a question (ends with '?')")
    if not bq:
        flags.append("story.big_question is empty; consider what curiosity gap the hook opens")
    if not stakes:
        flags.append("story.stakes is empty; consider what the viewer stands to lose or gain")
    if not head_fake:
        flags.append("story.head_fake is empty; consider the false belief the viewer carries in")
    if not rehook:
        flags.append("story.rehook is empty; consider how the ending loops back to the opening")

    # Cross-check: rehook should echo words from the hook beat text
    beats = {b["id"]: b.get("text", "") for b in script.get("beats", [])}
    hook_text = beats.get("climax_hook", "")
    loop_text = beats.get("punchline_loop", "")
    if rehook and hook_text and loop_text:
        shared = content_words(hook_text) & content_words(rehook)
        if not shared:
            flags.append(
                "story.rehook shares no content words with the hook beat text "
                "(check that punchline_loop echoes the climax_hook)"
            )

    return flags


# ---------------------------------------------------------------------------
# T14: Hook heuristic (0-5 score; informational only)
# ---------------------------------------------------------------------------
SURPRISE_WORDS = {
    "never", "always", "every", "most", "worst", "best", "only", "zero",
    "secret", "trap", "real", "true", "actually", "yet", "despite", "though",
    "shocking", "wrong", "lie", "myth", "trick", "hidden", "almost", "barely",
    "except", "but", "still", "exact",
}


def hook_heuristic(script):
    """Return (score int 0-5, detail list of str)."""
    beats = {b["id"]: b.get("text", "") for b in script.get("beats", [])}
    hook_text = beats.get("climax_hook", "")
    hook_words_list = words(hook_text)
    score = 0
    detail = []

    # +1 number in hook
    if any(any(c.isdigit() for c in w) for w in hook_words_list):
        score += 1
        detail.append("+1 number in hook")
    else:
        detail.append(" 0 no number in hook")

    # +1 hook is a question
    if hook_text.strip().endswith("?"):
        score += 1
        detail.append("+1 hook is a question")
    else:
        detail.append(" 0 hook is not a question")

    # +1 surprise/contrast word
    low_hook = {w.lower() for w in hook_words_list}
    hits = low_hook & SURPRISE_WORDS
    if hits:
        score += 1
        detail.append(f"+1 surprise word ({', '.join(sorted(hits)[:3])})")
    else:
        detail.append(" 0 no surprise/contrast word")

    # +1 hook within word limit
    lock = json.loads((HERE / "style.lock.json").read_text(encoding="utf-8"))
    max_w = lock["gate"]["hook_max_words"]
    if len(hook_words_list) <= max_w:
        score += 1
        detail.append(f"+1 hook length ok ({len(hook_words_list)}/{max_w} words)")
    else:
        detail.append(f" 0 hook too long ({len(hook_words_list)}/{max_w} words)")

    # +1 hook_title withholds the answer (differs from title)
    ht = (script.get("hook_title") or "").strip().lower()
    t = (script.get("title") or "").strip().lower()
    if ht and t and ht != t:
        score += 1
        detail.append("+1 hook_title withholds answer (differs from title)")
    else:
        detail.append(" 0 hook_title missing or same as title")

    return score, detail


def main():
    if len(sys.argv) < 2:
        print(__doc__)
        return 2
    path = Path(sys.argv[1])
    try:
        script = json.loads(path.read_text(encoding="utf-8"))
    except Exception as e:  # noqa: BLE001
        print(f"cannot read {path}: {e}")
        return 2
    hist_path = HERE / "data" / "history.json"
    history = json.loads(hist_path.read_text(encoding="utf-8")) if hist_path.exists() else []

    result = check(script, history)
    if isinstance(result, list):  # structural failure
        print("FAIL")
        for e in result:
            print(" -", e)
        return 1
    errs, total, est = result
    # T14: story + hook always run regardless of PASS/FAIL
    story_flags = check_story(script)
    h_score, h_detail = hook_heuristic(script)
    if errs:
        print(f"FAIL ({total} words, ~{est:.0f}s)")
        for e in errs:
            print(" -", e)
        if story_flags:
            print("FLAGGED FOR ROSH (story block issues):")
            for sf in story_flags:
                print(f"  ! {sf}")
        print(f"HOOK HEURISTIC: {h_score}/5  (heuristic, not a predictor)")
        for d in h_detail:
            print(f"  {d}")
        return 1

    # T14: story gate soft flags (PASS path)
    if story_flags:
        print("FLAGGED FOR ROSH (story block issues — review before posting):")
        for sf in story_flags:
            print(f"  ! {sf}")

    # T14: hook heuristic (informational, never changes exit code)
    print(f"HOOK HEURISTIC: {h_score}/5  (heuristic, not a predictor)")
    for d in h_detail:
        print(f"  {d}")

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
