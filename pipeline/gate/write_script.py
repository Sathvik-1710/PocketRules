#!/usr/bin/env python3
"""Pocket Rules script writer.

Picks the next source and the variety settings, asks Claude to write a script,
runs the free local gate (rewriting only failing beats), then runs a fresh fact-check.

Usage:
    python write_script.py --dry-run          # no API, uses a mock (free test)
    python write_script.py --report           # print monthly budget report
    python write_script.py                    # real run, needs ANTHROPIC_API_KEY + budget.json prices
    python write_script.py --source "Enchiridion by Epictetus"

Safety: pipeline/budget.py enforces ₹1,000/mo cap, 87% soft ceiling, degrade ladder,
        per-episode caps ($0.30 Short / $1.50 Long-Form), and api_ledger.json.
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
PIPE_DIR = HERE.parent

_spec = importlib.util.spec_from_file_location("script_gate", HERE / "script_gate.py")
assert _spec and _spec.loader
gate = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(gate)

_bspec = importlib.util.spec_from_file_location("budget", PIPE_DIR / "budget.py")
assert _bspec and _bspec.loader
budget = importlib.util.module_from_spec(_bspec)
_bspec.loader.exec_module(budget)

_vspec = importlib.util.spec_from_file_location("variation", PIPE_DIR / "variation.py")
assert _vspec and _vspec.loader
variation = importlib.util.module_from_spec(_vspec)
_vspec.loader.exec_module(variation)

LOCK = gate.LOCK
E = LOCK["enums"]
G = LOCK["gate"]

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


def extract_json(text):
    text = text.strip()
    text = re.sub(r"^```(?:json)?|```$", "", text, flags=re.M).strip()
    start, end = text.find("{"), text.rfind("}")
    if start == -1 or end == -1:
        raise ValueError("no JSON object found")
    return json.loads(text[start:end + 1])


def call_claude(api_key, model, system, user, slug, purpose, max_tokens=1200, kind="short"):
    est_input_tokens = max(1, (len(system) + len(user)) // 4)
    budget.preflight(slug, purpose, model, est_input_tokens, max_tokens, kind=kind)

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
        budget.record_call(slug, purpose, model, {}, status=f"http_{e.code}")
        raise RuntimeError(f"Anthropic API {e.code} ({model}): {body}") from e
    except Exception as e:
        budget.record_call(slug, purpose, model, {}, status="network_error")
        raise

    entry = budget.record_call(slug, purpose, model, data.get("usage", {}), status="ok")
    text = "".join(b.get("text", "") for b in data.get("content", []) if b.get("type") == "text")
    return text, entry["cost_usd"]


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


def task_prompt(task, errors, var=None):
    s = task["source"]
    var_block = ""
    if var:
        var_block = (
            f"narrative_format: {var['format']} ({var['format_desc']})\n"
            f"hook_type: {var['hook_type']}\n"
        )
    msg = (
        f"Source: {s['name']} (type: {s['type']}, culture: {s['culture']})\n"
        f"Source notes (stay faithful to these): {s['notes']}\n"
        f"arc: {task['arc']}\nsetting: {task['setting']}\nhook_formula: {task['hook_formula']}\n"
        f"{var_block}"
        "Write the script JSON now."
    )
    if errors:
        msg += "\n\nYour previous attempt failed the gate. Fix every item and return the full JSON again:\n- " + "\n- ".join(errors)
    return msg


def rewrite_prompt(candidate, errors):
    """Ask Claude to rewrite ONLY the failing beats, not the whole script."""
    return (
        "Fix ONLY the failing items below. Return JSON with ONLY changed beats or top-level fields:\n"
        '{"beats": [{"id": "...", "text": "...", "pose": "...", "vis": "..."}]}\n'
        f"Current script JSON:\n{json.dumps(candidate)}\n\nGate errors:\n- " + "\n- ".join(errors)
    )


def patch_script(candidate, patch_obj):
    if "beats" in patch_obj and isinstance(patch_obj["beats"], list):
        by_id = {b["id"]: b for b in patch_obj["beats"] if isinstance(b, dict) and "id" in b}
        for i, orig in enumerate(candidate.get("beats", [])):
            if orig.get("id") in by_id:
                candidate["beats"][i] = by_id[orig["id"]]
    for k in ("title", "hook_title", "persona_line", "rule_line", "description"):
        if k in patch_obj:
            candidate[k] = patch_obj[k]
    return candidate


def critic_review(api_key, model, script, task, slug):
    """LLM critic: scores hook tension, originality, kid-clarity, monetization safety (max 2 retries)."""
    prompt = (
        f"Source: {task['source']['name']}\nFormat: {script.get('variation', {}).get('format', 'A')}\n"
        f"Script JSON:\n{json.dumps({'hook_title': script.get('hook_title'), 'beats': script.get('beats')})}\n\n"
        "Critique strictly on: (1) 0-3s hook tension without spoiling payoff, "
        "(2) distinct non-templated angle, (3) concrete kid-clear visuals, "
        "(4) zero financial advice (no buy/invest/sell). "
        'Output JSON only: {"ok": true|false, "score": 1-10, "issues": ["beat_id: fix"]}'
    )
    out, cost = call_claude(api_key, model, "You are a strict YouTube Shorts retention & policy critic. Output JSON only.", prompt, slug, "critic", max_tokens=500)
    return extract_json(out), cost


def fact_check(api_key, model, script, task, slug):
    """Fresh call: send ONLY final narration + source excerpt, no draft history."""
    if not (api_key and api_key.strip()) or not os.environ.get("ANTHROPIC_API_KEY", "").strip():
        raise SystemExit("ANTHROPIC_API_KEY not set for fact_check; exiting cleanly.")
    narration = " ".join(b["text"] for b in script["beats"])
    prompt = (
        f"Source: {task['source']['name']}\nSource excerpt/notes: {task['source']['notes']}\n\n"
        f"Final narration:\n{narration}\n\n"
        "Check every factual claim in the narration against the source excerpt. "
        "The anecdote is dramatized; only real-world claims and source attribution must be accurate. "
        'Output JSON only: {"ok": true|false, "claims": [{"claim": "...", "pass": true|false, "reason": "..."}]}'
    )
    out, cost = call_claude(api_key, model, "You are a strict fact-checker. Output JSON only.", prompt, slug, "fact_check", max_tokens=600)
    return extract_json(out), cost


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--dry-run", action="store_true")
    ap.add_argument("--report", action="store_true", help="Print budget report and exit")
    ap.add_argument("--source")
    args = ap.parse_args()

    if args.report:
        budget.print_report()
        return 0

    hist_path = HERE / "data" / "history.json"
    history = json.loads(hist_path.read_text(encoding="utf-8")) if hist_path.exists() else []
    sources = json.loads((HERE / "data" / "sources.json").read_text(encoding="utf-8"))
    task = choose_task(history, sources, args.source)
    slug = re.sub(r"[^a-z0-9]+", "-", task["source"]["name"].lower()).strip("-")[:50] or "episode"
    var = variation.pick_variation(slug=slug, commit=not args.dry_run)
    print(f"source={task['source']['name']} arc={task['arc']} fmt={var['format']} hook={var['hook_type']} layout={var['layout_set']} pacing={var['pacing']}")

    api_key = os.environ.get("ANTHROPIC_API_KEY", "").strip()
    if not args.dry_run and not api_key:
        raise SystemExit("ANTHROPIC_API_KEY is not set. Run setx, then open a NEW PowerShell window.")

    run_cost = 0.0
    max_rewrites = 2
    draft_model = "dry-run"
    check_model = "dry-run"
    critic_model = "dry-run"
    cfg = budget.load_budget()
    critic_enabled = bool(cfg.get("critic_enabled", False))
    fact_check_enabled = bool(cfg.get("fact_check_enabled", False))
    if not args.dry_run:
        ladder = budget.evaluate_ladder(cfg, budget.load_ledger(), kind="short")
        max_rewrites = ladder["max_rewrites"]
        draft_model = budget.resolve_model(cfg, "draft", ladder)
        check_model = budget.resolve_model(cfg, "fact_check", ladder)
        critic_model = budget.resolve_model(cfg, "critic", ladder)

    errors, script, candidate = [], None, None
    for attempt in range(1, max_rewrites + 2):
        try:
            if args.dry_run:
                candidate = mock_script(task)
            elif attempt == 1 or candidate is None:
                out, c = call_claude(api_key, draft_model, SYSTEM, task_prompt(task, errors, var), slug, "draft", max_tokens=1200)
                run_cost += c
                candidate = extract_json(out)
            else:
                out, c = call_claude(api_key, draft_model, SYSTEM, rewrite_prompt(candidate, errors), slug, f"rewrite_{attempt - 1}", max_tokens=700)
                run_cost += c
                candidate = patch_script(candidate, extract_json(out))
        except budget.BudgetBlocked as e:
            print(str(e))
            budget.print_report(run_cost)
            return 1
        except RuntimeError as e:
            raise SystemExit(str(e))
        except Exception as e:  # noqa: BLE001
            errors = [f"output was not valid JSON ({e})"]
            print(f"try {attempt}: bad JSON")
            continue
        result = gate.check_full(candidate, history)
        if isinstance(result, list):
            errs, flags = result, []
        else:
            errs, flags, _tot, _est = result
        _, story_flags = gate.check_story(candidate) if hasattr(gate, "check_story") else (False, [])
        all_flags = list(flags) + list(story_flags)
        if errs:
            errors = errs
            print(f"try {attempt}: gate FAIL ({len(errs)} issues)")
            for e in errs:
                print("   -", e)
            continue
        if all_flags:
            print("STOPPED (exit 2): FLAGGED FOR ROSH — needs Rosh approval; never auto-pass or auto-fix.")
            for fl in all_flags:
                print("   !", fl)
            budget.print_report(run_cost)
            return 2
        print(f"try {attempt}: gate PASS")
        script = candidate
        break

    if not script:
        print(f"SKIPPED after {max_rewrites + 1} tries. Nothing queued.")
        budget.print_report(run_cost)
        return 1

    # Phase 5: LLM critic loop (max 2 retries) — dormant when critic_enabled=false
    if not critic_enabled:
        print("critic disabled")
    else:
        max_critic = min(2, max_rewrites)
        for c_try in range(1, max_critic + 2):
            if args.dry_run:
                cr = {"ok": True, "score": 8, "issues": []}
            else:
                try:
                    cr, c = critic_review(api_key, critic_model, script, task, slug)
                    run_cost += c
                except budget.BudgetBlocked as e:
                    print(str(e))
                    budget.print_report(run_cost)
                    return 1
                except Exception as e:  # noqa: BLE001
                    print(f"critic failed ({e}); continuing to fact-check.")
                    break
            if cr.get("ok"):
                print(f"critic PASS (score={cr.get('score', '?')}, try={c_try})")
                break
            issues = cr.get("issues", ["improve hook tension and originality"])
            print(f"critic try {c_try}: FAIL -> {issues}")
            if c_try > max_critic:
                print(f"SKIPPED after max {max_critic} critic retries. Nothing queued.")
                budget.print_report(run_cost)
                return 1
            try:
                out, c = call_claude(api_key, draft_model, SYSTEM, rewrite_prompt(script, issues), slug, f"critic_rewrite_{c_try}", max_tokens=700)
                run_cost += c
                patched = patch_script(script, extract_json(out))
                g_res = gate.check(patched, history)
                g_errs = g_res if isinstance(g_res, list) else g_res[0]
                if not g_errs:
                    script = patched
            except budget.BudgetBlocked as e:
                print(str(e))
                budget.print_report(run_cost)
                return 1
            except Exception as e:  # noqa: BLE001
                print(f"critic rewrite failed ({e})")

    if not fact_check_enabled:
        print("fact-check disabled")
    elif not args.dry_run:
        try:
            fc, c = fact_check(api_key, check_model, script, task, slug)
            run_cost += c
        except budget.BudgetBlocked as e:
            print(str(e))
            budget.print_report(run_cost)
            return 1
        except Exception as e:  # noqa: BLE001
            print(f"fact-check failed to run ({e}); NOT queued.")
            budget.print_report(run_cost)
            return 1
        if not fc.get("ok"):
            print("fact-check FAIL, not queued:")
            for cl in fc.get("claims", []):
                if not cl.get("pass"):
                    print("   -", cl.get("claim"), "->", cl.get("reason"))
            budget.print_report(run_cost)
            return 1
        print("fact-check PASS")

    ep_slug = re.sub(r"[^a-z0-9]+", "-", script["title"].lower()).strip("-")[:50] or "episode"
    out_dir = HERE / "queue"
    out_dir.mkdir(exist_ok=True)
    out = out_dir / f"{ep_slug}{'.DRYRUN' if args.dry_run else ''}.json"
    script["variation"] = var
    script["meta"] = {"cost_usd": round(run_cost, 4), "dry_run": args.dry_run, "style_lock": LOCK["version"]}
    out.write_text(json.dumps(script, indent=2), encoding="utf-8")
    print(f"queued: {out}")
    budget.print_report(run_cost)
    print("After you approve it, record it for variety checks:  python script_gate.py <file> --record")
    return 0


if __name__ == "__main__":
    sys.exit(main())
