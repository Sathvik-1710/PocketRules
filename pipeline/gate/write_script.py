#!/usr/bin/env python3
"""Pocket Rules script writer.

Picks the next source and the variety settings, asks Claude to write a script,
runs the script gate, retries with the gate's complaints, then fact-checks.

Usage:
    python write_script.py --dry-run          # no API, uses a mock (free test)
    python write_script.py                    # real run, needs ANTHROPIC_API_KEY
    python write_script.py --source "Enchiridion by Epictetus"

Safety: a hard budget cap per run (--max-usd, default 0.40) and max 3 tries.
Output: queue/<slug>.json
"""
import argparse
import importlib.util
import json
import os
import random
import re
import sys
import urllib.error
import urllib.request
from pathlib import Path

HERE = Path(__file__).resolve().parent
_spec = importlib.util.spec_from_file_location("script_gate", HERE / "script_gate.py")
assert _spec and _spec.loader
gate = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(gate)

LOCK = gate.LOCK
E = LOCK["enums"]
G = LOCK["gate"]

MODELS = {
    "draft": os.environ.get("ANTHROPIC_DRAFT_MODEL", "claude-opus-5-5"),
    "check": os.environ.get("ANTHROPIC_CHECK_MODEL", "claude-sonnet-5-5"),
}
# USD per million tokens (input, output). Verify at claude.com/pricing before relying on it.
PRICE = {
    "claude-opus-5-5": (4.0, 20.0),
    "claude-sonnet-5-5": (2.0, 10.0),
    "claude-haiku-5-5": (0.10, 0.50),
    "claude-opus-4-6": (5.0, 25.0),
    "claude-sonnet-4-6": (3.0, 15.0),
}

SYSTEM = f"""You write scripts for Pocket Rules, a faceless YouTube Shorts channel about money and human psychology.
The narrator is Bill, a stickman with a $100-bill face: sarcastic, observant, slightly greedy, and an expert on human behavior.

OUTPUT: one JSON object only. No markdown fences, no commentary.

SCHEMA:
{{"title": str,
 "hook_title": str,
 "source": {{"name": str, "type": str, "culture": str}},
 "arc": str, "setting": str, "hook_formula": str,
 "persona_line": str, "rule_line": str,
 "beats": [{{"id": "climax_hook|context|trigger|internal_shift|chain_reaction|no_return|peak_tension|turning_point|resolution|punchline_loop", "text": str, "pose": str, "vis": str}}],
 "description": {{"question": str, "hashtags": [str], "label": str}}}}

BEATS (10-beat Nolan x Zach D. Films storytelling arc — story + open loops beat lectures):
1. climax_hook: open at the paradoxical climax/ending (0-3s Open Loop #1—impossible contrast, never explain why yet). 8-12 words.
2. context: rewind the clock to the ordinary starting moment.
3. trigger: the concrete choice or mistake that splits the path.
4. internal_shift: CRITICAL 10-14s anti-drop hook (Open Loop #2)—plant a surprising counterintuitive twist/sacrifice so viewers never swipe away at 12-14s.
5. chain_reaction: parallel escalation showing the trap tightening.
6. no_return: crisis strikes and standard effort/willpower fails.
7. peak_tension: maximum toll at the height of the trap.
8. turning_point: the Nolan "Prestige" twist (~75-80% mark) revealing what was quietly built or happening beneath.
9. resolution: show how that twist physically reverses the crisis.
10. punchline_loop: Ouroboros ending finishing mid-clause straight into beat 1's opening paradox so audio loops seamlessly. Zero outro fluff.

VISUAL RULES (critical — the renderer enforces these):
- hook_title: use one of 3 proven high-CTR framing patterns from YT Research—(A) Named Effect/Rule ("The Clock Trap", "The Above-Average Effect"), (B) Counterintuitive Reframe ("Why High Earners Stay Broke"), or (C) Sharp Contrast ("Looking Rich vs Being Rich")—while WITHHOLDING the ending. Also anchor the story with concrete numbers ($20/hr, 90 days, 3 AM) and ONE takeaway only.
- vis: ONE prop id only (not two, not a phrase). Choose the prop whose visual meaning silently echoes the spoken concept.
  Available props: wallet, brain, clock, timer, meter, tag, receipt, coin, bill, box, alert, heart, calendar, cart, phone, piggy, card, balance, hourglass, fire, house, handshake, lock, bulb, target, notepad, question, trap, key, anchor, chart, compass, eye, axe, chain, bed, wall, laptop, moon_coins, trash_can, speaker, bags, slash_tag.
  ALWAYS build/request dynamic story props when a scene needs a concrete visual not covered above — never reuse a vague icon if a story prop tells it better!
- kid_clear simplicity: although aimed at adults, write so simply and concretely that even a 10-year-old immediately pictures every scene (no corporate/abstract phrasing like "optimize output" or "asset equity"—show physical things like chopping wood, sick in bed, or building an app).
  If the script concept is NOT well-served by any of the above, write a NEW prop id (e.g. 'scale', 'envelope', 'mirror') — the agent building the video will create it. Describe what it should look like in an optional "vis_note" field (never add JS comments to JSON).
  Pick ONE. The agent will run check_props.py before rendering and build any missing props first.
- pose must be one of {LOCK['character']['poses']}. Vary it — never use the same pose two beats in a row.
- Prop guidance: brain=thinking/mental trap, clock=time passing/hours, notepad=writing it down, target=exact goal, question=vagueness/"more", bulb=aha insight, tag=specific dollar amount, receipt=purchase record, wallet=money/spending, alert=danger/warning, compass=scattered focus, eye=overlooked chance, chain=trapped by clock, wall=income limit, laptop=app/tool, moon_coins=earning while sleeping.

WRITING RULES:
- Total {G['words_min']}-{G['words_max']} words across all beats. Strictly ONE active present-tense sentence (8-12 words) per beat — never compound multi-clause sentences.
- Tone: dry, slightly sarcastic. Bill knows the viewer already fell for this. Show the mechanism, name the trap. No lectures.
- International audience: US English, dollars only. No regional terms: {G['banned_regional_terms']}.
- No jargon: {G.get('banned_jargon', [])}.
- persona_line: one sarcastic Bill line in his voice. Must appear word for word in the narration.
- rule_line: a fresh one-sentence insight in your own words. Must appear word for word in the narration.
- Describe the idea strictly from the verified Source notes and peer-reviewed psychology/text — NEVER invent unverified psychology claims, fake statistics, or arbitrary hooks outside research data. Never invent quotes from real people. Do not copy phrases from the source.
- The story is dramatized. description.label must say "Dramatized story based on <source name>."
- description.question is a question to the viewer. hashtags include #shorts.
- Never say subscribe, like, or comment.
- Use ONLY the arc, setting, hook_formula and source given in the task.
"""


def cost_of(model, usage):
    pin, pout = PRICE.get(model, (4.0, 20.0))
    inp = usage.get("input_tokens", 0) or 0
    out = usage.get("output_tokens", 0) or 0
    cread = usage.get("cache_read_input_tokens", 0) or 0
    cwrite = usage.get("cache_creation_input_tokens", 0) or 0
    return (inp * pin + cread * pin * 0.1 + cwrite * pin * 1.25 + out * pout) / 1_000_000


def extract_json(text):
    text = text.strip()
    text = re.sub(r"^```(?:json)?|```$", "", text, flags=re.M).strip()
    start, end = text.find("{"), text.rfind("}")
    if start == -1 or end == -1:
        raise ValueError("no JSON object found")
    return json.loads(text[start:end + 1])


class Spend:
    def __init__(self, cap):
        self.total, self.cap = 0.0, cap

    def add(self, amount):
        self.total += amount
        if self.total > self.cap:
            raise RuntimeError(f"budget cap ${self.cap:.2f} reached (spent ${self.total:.3f}); stopping")


def call_claude(api_key, model, system, user, spend, max_tokens=1500):
    payload = json.dumps({
        "model": model,
        "max_tokens": max_tokens,
        "system": [{"type": "text", "text": system, "cache_control": {"type": "ephemeral"}}],
        "messages": [{"role": "user", "content": user}],
    }).encode("utf-8")
    req = urllib.request.Request(
        "https://api.anthropic.com/v1/messages",
        data=payload,
        headers={
            "x-api-key": api_key,
            "anthropic-version": "2023-06-01",
            "content-type": "application/json",
        },
        method="POST",
    )
    try:
        with urllib.request.urlopen(req, timeout=60) as resp:
            data = json.loads(resp.read().decode("utf-8"))
    except urllib.error.HTTPError as e:
        body = e.read().decode("utf-8", errors="replace")[:300]
        raise RuntimeError(f"Anthropic API {e.code} ({model}): {body}") from e
    spend.add(cost_of(model, data.get("usage", {})))
    return "".join(b.get("text", "") for b in data.get("content", []) if b.get("type") == "text")


def mock_script(task):
    """Offline stand-in: loads the sample and relabels it to the task's constraints."""
    s = json.loads((HERE / "sample_good.json").read_text(encoding="utf-8"))
    s["arc"], s["setting"], s["hook_formula"] = task["arc"], task["setting"], task["hook_formula"]
    s["source"] = {"name": task["source"]["name"], "type": task["source"]["type"], "culture": task["source"]["culture"]}
    s["description"]["label"] = f"Dramatized story based on {task['source']['name']}."
    return s


def choose_task(history, sources, forced_source):
    recent = history[-G["variety_lookback"]:]
    used_sources = {h.get("source_name", "").lower() for h in history[-G["source_lookback"]:]}
    used_cultures = {h.get("culture") for h in recent}
    pool = [s for s in sources if s["name"].lower() not in used_sources and s["culture"] not in used_cultures]
    if forced_source:
        pool = [s for s in sources if forced_source.lower() in s["name"].lower()]
    if not pool:
        raise SystemExit("No eligible source: add more entries to data/sources.json (variety rules block repeats).")

    def pick(key):
        banned = {h.get(key) for h in recent}
        options = [x for x in E[key] if x not in banned] or E[key]
        return random.choice(options)

    return {"source": random.choice(pool), "arc": pick("arc"), "setting": pick("setting"), "hook_formula": pick("hook_formula")}


def task_prompt(task, errors):
    s = task["source"]
    msg = (
        f"Source: {s['name']} (type: {s['type']}, culture: {s['culture']})\n"
        f"Source notes (stay faithful to these): {s['notes']}\n"
        f"arc: {task['arc']}\nsetting: {task['setting']}\nhook_formula: {task['hook_formula']}\n"
        "Write the script JSON now."
    )
    if errors:
        msg += "\n\nYour previous attempt failed the gate. Fix every item and return the full JSON again:\n- " + "\n- ".join(errors)
    return msg


def fact_check(api_key, script, task, spend):
    narration = " ".join(b["text"] for b in script["beats"])
    prompt = (
        f"Source: {task['source']['name']}\nNotes: {task['source']['notes']}\n\nNarration:\n{narration}\n\n"
        "List any factual claims in the narration that the notes or well-established knowledge do not support, "
        "or that misstate the source. The anecdote is dramatized and may be invented; only the real-world idea, "
        "science, and source attribution must be accurate. Reply with JSON only: "
        '{"ok": true|false, "problems": ["..."]}'
    )
    out = call_claude(api_key, MODELS["check"], "You are a strict fact-checker. Output JSON only.", prompt, spend, 600)
    return extract_json(out)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--dry-run", action="store_true")
    ap.add_argument("--source")
    ap.add_argument("--max-tries", type=int, default=3)
    ap.add_argument("--max-usd", type=float, default=0.40)
    args = ap.parse_args()

    hist_path = HERE / "data" / "history.json"
    history = json.loads(hist_path.read_text(encoding="utf-8")) if hist_path.exists() else []
    sources = json.loads((HERE / "data" / "sources.json").read_text(encoding="utf-8"))
    task = choose_task(history, sources, args.source)
    print(f"source={task['source']['name']} arc={task['arc']} setting={task['setting']} hook={task['hook_formula']}")

    spend = Spend(args.max_usd)
    api_key = os.environ.get("ANTHROPIC_API_KEY", "").strip()
    if not args.dry_run and not api_key:
        raise SystemExit("ANTHROPIC_API_KEY is not set. Run setx, then open a NEW PowerShell window.")

    errors, script = [], None
    for attempt in range(1, args.max_tries + 1):
        try:
            if args.dry_run:
                candidate = mock_script(task)
            else:
                candidate = extract_json(call_claude(api_key, MODELS["draft"], SYSTEM, task_prompt(task, errors), spend))
        except RuntimeError as e:
            raise SystemExit(str(e))
        except Exception as e:  # noqa: BLE001
            errors = [f"output was not valid JSON ({e})"]
            print(f"try {attempt}: bad JSON")
            continue
        result = gate.check(candidate, history)
        errs = result if isinstance(result, list) else result[0]
        if errs:
            errors = errs
            print(f"try {attempt}: gate FAIL ({len(errs)} issues)")
            for e in errs:
                print("   -", e)
            continue
        print(f"try {attempt}: gate PASS")
        script = candidate
        break

    if not script:
        print(f"SKIPPED after {args.max_tries} tries. Spent ${spend.total:.3f}. Nothing queued.")
        return 1

    if not args.dry_run:
        try:
            fc = fact_check(api_key, script, task, spend)
        except Exception as e:  # noqa: BLE001
            print(f"fact-check failed to run ({e}); NOT queued.")
            return 1
        if not fc.get("ok"):
            print("fact-check FAIL, not queued:")
            for p in fc.get("problems", []):
                print("   -", p)
            print(f"Spent ${spend.total:.3f}.")
            return 1
        print("fact-check PASS")

    slug = re.sub(r"[^a-z0-9]+", "-", script["title"].lower()).strip("-")[:50] or "episode"
    out_dir = HERE / "queue"
    out_dir.mkdir(exist_ok=True)
    out = out_dir / f"{slug}{'.DRYRUN' if args.dry_run else ''}.json"
    script["meta"] = {"cost_usd": round(spend.total, 4), "dry_run": args.dry_run, "style_lock": LOCK["version"]}
    out.write_text(json.dumps(script, indent=2), encoding="utf-8")
    print(f"queued: {out}  (spent ${spend.total:.3f})")
    print("After you approve it, record it for variety checks:  python script_gate.py <file> --record")
    return 0


if __name__ == "__main__":
    sys.exit(main())
