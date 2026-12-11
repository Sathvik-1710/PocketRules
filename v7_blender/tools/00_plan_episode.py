#!/usr/bin/env python3
"""Autonomous Dopamine-Loop Episode Planner for PocketRules v7_blender (`tools/00_plan_episode.py`).

Uses existing Gemini API key (`D:\\Roshan\\PocketRules\\.secrets\\gemini_api_key.txt`, $0 extra cost)
plus local `published.json`, `learning_log.json`, and `v7_blender/data/content_pillars.json`
to generate a validated v7.2b `episode.json` and full publish metadata, retrying up to 2x if Gate 1 fails.

Usage:
  python 00_plan_episode.py --format short|long --pillar 1 [--topic "..."] [--out episodes/<slug>/episode.json]
"""
from __future__ import annotations

import argparse
import importlib
import json
import os
import re
import subprocess
import sys
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple

import requests

TOOLS_DIR = Path(__file__).resolve().parent
V7_ROOT = TOOLS_DIR.parent
PR_ROOT = V7_ROOT.parent
DEFAULT_PILLARS = V7_ROOT / "data" / "content_pillars.json"
DEFAULT_PUBLISHED = PR_ROOT / "data" / "published.json"
DEFAULT_LEARNING = PR_ROOT / "data" / "learning_log.json"
DEFAULT_GEMINI_KEY = PR_ROOT / ".secrets" / "gemini_api_key.txt"
CHECK_SCRIPT = TOOLS_DIR / "01_check_script.py"
SKILL_MD = V7_ROOT / "SKILL.md"

sys.path.insert(0, str(TOOLS_DIR))
sys.path.insert(0, str(PR_ROOT / "tools"))
check_script_mod = importlib.import_module("01_check_script")
from make_publish_packet import build_amazon_links

GEMINI_MODELS = ("gemini-2.5-flash", "gemini-flash-latest")
VALID_SETS = ("store_counter", "office_desk", "street_storefront", "cutaway_studio")
VALID_THEMES = (
    "hardware_shop", "coffee_shop", "luxury_boutique",
    "bank_teller", "corporate_office", "home_study",
)
VALID_MACRO_KINDS = (
    "cash_stack", "credit_card_pos", "receipt", "fine_print_contract",
    "price_tag", "phone_screen", "luxury_watch", "padlock_key",
    "envelope", "ledger_chart", "briefcase", "hardcover_book",
    "comparison_board", "price_sign", "receipt_card",
)
VALID_ROLES = (
    "everyday_man", "suit_exec", "woman_casual", "woman_exec",
    "kid_boy", "kid_girl", "worker_tech", "senior_founder",
)
VALID_CAMS = ("ESTABLISH", "MEDIUM_2SHOT", "CLOSEUP_REACT", "MACRO_INSERT")
VALID_MOVES = ("arc_drift", "push_in", "pull_out", "snap_zoom", "punch_in", "whip_pan")
VALID_EXPRS = (
    "neutral", "happy", "fake", "sad", "smirk", "worried", "surprised",
    "closed", "wink", "angry", "smug", "tired", "proud", "rage", "grin", "shock",
)
VALID_ACTIONS = (
    "slam_on_surface", "hand_over", "walk_to", "crouch_and_work", "reach_and_grab",
    "hold_and_show", "point_at", "double_take", "shrug", "slump_defeat",
    "celebrate_hop", "wipe_reveal", "toss", "cascade",
)


def _slugify(text: str, max_len: int = 44) -> str:
    s = re.sub(r"[^a-z0-9]+", "_", text.lower()).strip("_")
    return (s[:max_len].strip("_") or "episode_v7")


def _load_published_context(pub_path: Path) -> Tuple[List[str], str, set]:
    """Return (blocked_topics_list, latest_related_slug, used_story_ids)."""
    if not pub_path.is_file():
        return [], "", set()
    data = json.loads(pub_path.read_text(encoding="utf-8"))
    blocked: List[str] = []
    latest_slug = ""
    latest_ts = ""
    used_stories: set = set()
    for slug, rec in data.items():
        if str(slug).startswith("_") or not isinstance(rec, dict):
            continue
        title = str(rec.get("title") or "").strip()
        if title:
            blocked.append(f"{slug}: {title}")
        else:
            blocked.append(str(slug))
        if rec.get("story_id"):
            used_stories.add(str(rec["story_id"]))
        ts = str(rec.get("posted_at_ist") or rec.get("posted_at_utc") or "")
        if rec.get("youtube_id") and ts >= latest_ts:
            latest_ts = ts
            latest_slug = str(slug)
    return blocked, latest_slug, used_stories


def _select_next_pillar(pillars_data: Dict[str, Any], pub_path: Path) -> int:
    """Auto-rotate to the least-recently-used pillar (1 -> 2 -> 3 -> 4) in data/published.json."""
    order = [int(x) for x in (pillars_data.get("rotation_order") or [1, 2, 3, 4])]
    counts: Dict[int, int] = {pid: 0 for pid in order}
    last_ts: Dict[int, str] = {pid: "" for pid in order}
    if pub_path.is_file():
        try:
            data = json.loads(pub_path.read_text(encoding="utf-8"))
            for slug, rec in data.items():
                if str(slug).startswith("_") or not isinstance(rec, dict):
                    continue
                pid = rec.get("pillar_id")
                if pid in counts:
                    counts[pid] += 1
                    ts = str(rec.get("posted_at_ist") or rec.get("posted_at_utc") or "")
                    if ts > last_ts[pid]:
                        last_ts[pid] = ts
        except Exception:
            pass
    # Prefer oldest/least-used pillar in round-robin order
    return min(order, key=lambda pid: (counts[pid], last_ts[pid], order.index(pid)))


def _load_learning_context(learn_path: Path) -> str:
    """Summarize top-performing hook metrics from learning_log.json for prompt conditioning."""
    if not learn_path.is_file():
        return "No prior analytics logged yet; prioritize immediate physical action hooks ($ amounts) and high-contrast visual reveals."
    data = json.loads(learn_path.read_text(encoding="utf-8"))
    eps = list((data.get("episodes") or {}).values())
    with_views = [r for r in eps if isinstance(r, dict) and (r.get("views") or 0) > 0]
    if not with_views:
        return "Insufficient view data yet."
    top_views = sorted(with_views, key=lambda r: float(r.get("views") or 0), reverse=True)[:3]
    top_ret = sorted(
        [r for r in with_views if r.get("avg_view_pct") is not None],
        key=lambda r: float(r.get("avg_view_pct") or 0),
        reverse=True,
    )[:3]
    parts = ["Top viewed episodes:"]
    for r in top_views:
        parts.append(
            f"  - {r.get('episode')}: views={r.get('views')}, AVD%={r.get('avg_view_pct')}, hook={r.get('hook_type') or 'unknown'}"
        )
    parts.append("Highest retention % episodes:")
    for r in top_ret:
        parts.append(
            f"  - {r.get('episode')}: AVD%={r.get('avg_view_pct')}%, avg_dur={r.get('avg_view_duration_s')}s, views={r.get('views')}"
        )
    return "\n".join(parts)


def _load_gemini_key(key_path: Path) -> str:
    env_k = os.environ.get("GEMINI_API_KEY", "").strip()
    if env_k:
        return env_k
    if not key_path.is_file():
        raise FileNotFoundError(f"Missing Gemini API key at {key_path}")
    return key_path.read_text(encoding="utf-8").strip()


def _call_gemini_json(api_key: str, prompt: str, temperature: float = 0.75) -> Dict[str, Any]:
    import time as _time

    errs: List[str] = []
    for model in GEMINI_MODELS:
        url = f"https://generativelanguage.googleapis.com/v1beta/models/{model}:generateContent"
        payload = {
            "contents": [{"role": "user", "parts": [{"text": prompt}]}],
            "generationConfig": {
                "temperature": temperature,
                "responseMimeType": "application/json",
            },
        }
        for sub_try in range(2):
            try:
                resp = requests.post(url, params={"key": api_key}, json=payload, timeout=180)
                if resp.status_code in (429, 503):
                    errs.append(f"{model} try{sub_try+1}: HTTP {resp.status_code} {resp.text[:160]}")
                    _time.sleep(2.5)
                    continue
                if resp.status_code >= 400:
                    errs.append(f"{model}: HTTP {resp.status_code} {resp.text[:220]}")
                    break
                data = resp.json()
                cands = data.get("candidates") or []
                if not cands:
                    errs.append(f"{model}: Empty candidates {data}")
                    break
                parts = cands[0].get("content", {}).get("parts", [])
                txt = "".join(str(p.get("text") or "") for p in parts if isinstance(p, dict) and not p.get("thought"))
                if not txt.strip():
                    txt = str(parts[0].get("text") or "")
                txt_clean = txt.strip()
                if txt_clean.startswith("```"):
                    txt_clean = re.sub(r"^```(?:json)?\s*|\s*```$", "", txt_clean, flags=re.S).strip()
                txt_clean = re.sub(r",\s*([}\]])", r"\1", txt_clean)
                return json.loads(txt_clean)
            except json.JSONDecodeError as exc:
                errs.append(f"{model} try{sub_try+1} json: {exc}")
                continue
            except Exception as exc:
                errs.append(f"{model} exc: {exc}")
                break
    raise RuntimeError(f"All Gemini calls failed: {' | '.join(errs)}")


def _build_prompt(
    fmt: str,
    pillar: Dict[str, Any],
    book: Dict[str, Any],
    blocked_topics: List[str],
    learning_summary: str,
    related_slug: str,
    topic_hint: Optional[str],
    story: Optional[Dict[str, Any]] = None,
    prev_errors: Optional[List[str]] = None,
) -> str:
    skill_excerpt = SKILL_MD.read_text(encoding="utf-8")[:3500] if SKILL_MD.is_file() else ""
    if fmt == "short":
        word_rule = (
            "STRICTLY 160-185 TOTAL spoken words across 13-15 lines (`l01` through `l14`, ~49-57s at 195 WPM; NEVER >60s / NEVER >190 words). "
            "IMPORTANT: Do NOT write only 1 line per beat (9-10 lines is too short!). Write 2 lines (12-14 words EACH) "
            "for contrast, rehook, fakehead, pivot, proof, and payoff so the total hits 160-185 words. Hard-cut immediately on the final punchline (<=0.7s tail, zero trailing lesson, zero spoken CTA)."
        )
        shot_rule = (
            "15-22 shots covering 100% of narration lines (every line l01..lN referenced in shots[].line_ids), each 2.2-3.6s long "
            "(total shot duration MUST cover >= 85% of est_sec_195wpm, i.e. 45-58s total, Average Shot Length STRICTLY 2.2-3.5s, NO shot > 5.0s). "
            "EVERY shot MUST include non-empty 'expr_map' AND/OR 'actions' AND/OR 'macro_prop'. Every MACRO_INSERT shot MUST include 'macro_prop'."
        )
        loop_rule = (
            "Short Cascading Loop: zero slow exposition after second 4 (escalating stake or planted macro prop tease before second 12); "
            "include 2 stacked mini-loops (rehook + fakehead); pivot cleanly on 'You see,' at 55-70% of words; "
            "hard-cut immediately on the final punchline (<=0.7s tail, zero trailing lesson, zero spoken CTA)."
        )
    else:
        word_rule = (
            "STRICTLY 760-920 TOTAL spoken words across 54-60 lines (`l01` through `l56`, ~3.9-4.7 minutes at 195 WPM). "
            "IMPORTANT: Write 13-15 lines (~14-16 words each) for EACH of the 4 book stories (54-60 lines total = 760-920 words). "
            "You MUST include 4 separate 'rehook' objects in beats[] AND tag 4 spaced lines with beat='rehook'. "
            "Put beat='pivot' at line l32-l36 (58-64% of words, NEVER after l38!)."
        )
        shot_rule = (
            "30-36 shots (group 2 lines per shot via line_ids; Average Shot Length STRICTLY 2.2-3.9s; NO shot > 5.5s). "
            "EVERY shot MUST include non-empty 'expr_map' AND/OR 'actions' AND/OR 'macro_prop'. Every MACRO_INSERT shot MUST include 'macro_prop'."
        )
        loop_rule = (
            "5-Min Long-Form Pacing: 4-5 cascading Dopamine Loops (each anchored to one of the book's 4 true stories, ~45-60s each, zero dead transitions), "
            "with at least 3-4 spaced beat='rehook' lines across the script. CRITICAL: Put beat='pivot' during Story 3 (around 58-66% of total words, e.g. line 28-34 out of 52 — NEVER in Story 4!), starting with 'You see,'. "
            "Include a natural book callout near the close referencing the US/UK/CA/AU/IN Amazon links + FTC disclosure in the description."
        )

    retry_block = ""
    if prev_errors:
        retry_block = (
            "\nCRITICAL — YOUR PREVIOUS JSON FAILED GATE 1 VALIDATION WITH THESE EXACT ERRORS:\n"
            + "\n".join(f"  - {e}" for e in prev_errors)
            + "\nFIX EVERY ONE OF THOSE ERRORS CLEANLY NOW.\n"
        )

    if topic_hint:
        topic_line = f'Specific topic angle requested by user: "{topic_hint}"'
    else:
        examples = "\n".join(f"  - {ex}" for ex in (pillar.get("example_angles") or []))
        if fmt == "long":
            topic_line = (
                f"OPEN-ENDED PILLAR {pillar['id']} ({pillar['name']}) — 5-MINUTE BREAKDOWN:\n"
                f"Guidance: {pillar.get('theme_guidance', pillar['description'])}\n"
                f"Example angles (inspiration ONLY — pick ANY fresh, non-duplicate true story/concept + best matching Amazon book):\n{examples}"
            )
        else:
            topic_line = (
                f"OPEN-ENDED PILLAR {pillar['id']} ({pillar['name']}):\n"
                f"Guidance: {pillar.get('theme_guidance', pillar['description'])}\n"
                f"Example angles (inspiration ONLY — pick ANY fresh, non-duplicate true story/concept + best matching Amazon book):\n{examples}"
            )

    return f"""You are the Head Writer & Showrunner for PocketRules (3D Cartoon Shorts/Long-Form in the style of Ricks Clips).
Output ONE valid JSON object conforming strictly to our `v7_blender` episode.json schema.
{retry_block}
=== CHANNEL STYLE & RULES (EXCERPT) ===
{skill_excerpt}

=== SELECTED PILLAR (OPEN-ENDED, ZERO HARDCODED BOOK CAP) ===
Pillar {pillar['id']}: {pillar['name']} — {pillar['description']}
{topic_line}
You MUST choose the best matching real Amazon companion book (title, author, and optional 10-char ASIN if certain) for your chosen story and output it in `"companion_book"`!

=== LEARNING LOOP ANALYTICS (FEED INTO HOOK & PACING) ===
{learning_summary}

=== DO NOT DUPLICATE THESE ALREADY-PUBLISHED EPISODES ===
{chr(10).join('- ' + x for x in blocked_topics[:35])}

=== MANDATORY 4-STEP DOPAMINE ADDICTION LOOP + PLANTED CALLBACK ===
1. TRUE STORY & CHARACTER FIRST (0-3s, beat="hook"): Real/specific person doing ONE strange physical act in Frame 1 with a concrete dollar/number + PHYSICAL Shot 1 action in `actions[]` (must be one of `slam_on_surface`, `toss`, `crouch_and_work`, `hand_over`, `walk_to`, `reach_and_grab`, `wipe_reveal`, `celebrate_hop`) with `"sync_word"` set to the exact verb in Line 1.
   - NO QUESTION OPENERS: First sentence MUST open with a third-person physical act ("He...", "She...", "A man...", "In 1956, a...", or named character) — NEVER "Why do...", "How...", "What...", "Have you ever...", or "Did you know...", and NEVER end Line 1 with "?".
2. KILL THE 0:05-0:14 DROP-OFF (4-12s, beat="contrast"): Zero slow exposition after second 4; introduce an escalating stake or Planted Visual Prop tease before second 12 (paid off visually via `MACRO_INSERT` receipt/sign/comparison_board after the pivot).
3. "YOU SEE," PIVOT (55-70%): Lead viewer to assume Explanation A (`fakehead`), hold the real explanation back until 55-70% of total word count, then pivot cleanly on `"You see,"` (or `"Here's why,"` / `"The truth is,"`) at the `pivot` beat to reveal the rule late!
4. CASCADING REHOOK & TIGHT END: {loop_rule}

BANNED CONTENT (ZERO TOLERANCE):
- NO question openers ("Why", "How", "What", "Did", "Have") or `?` in Line 1.
- NO abstract `%` statistics like "18% more" or "40% of people" — use concrete dollar figures ($47, $1,200, $0.00).
- NO generic intros ("Did you know", "Have you ever", "In this video", "Today we", "Here is why", "Fun fact", "Trivia").
- NO spoken CTAs or outro filler ("subscribe", "like and share", "comment below", "follow for more", "link in bio", "thanks for watching").
- Narrator lines MUST have `"speaker": "narrator"` and `"is_dialogue": false`. Only 1-3 short cocky/reactive character lines may have `"is_dialogue": true` (`<= 25%` of total words).

=== VALID v7_blender ENGINE ENUMS (USE ONLY THESE EXACT STRINGS) ===
- `sets`: {list(VALID_SETS)} (optional `"theme"` per set: {list(VALID_THEMES)})
- `cast[].role`: {list(VALID_ROLES)}
- `cam_type`: {list(VALID_CAMS)}
- `move`: {list(VALID_MOVES)}
- `expr_map` values: {list(VALID_EXPRS)}
- `actions[].type`: {list(VALID_ACTIONS)}
- `macro_prop.kind` & `hero_props[].kind`: {list(VALID_MACRO_KINDS)} (for 5-min long-form videos, also include `"hardcover_book"` with book `title` & `author`)
- Declare at least 3 hero_props across `world_dressing`.
- NEVER repeat the exact same `(set, cam_type)` 3 times in a row unless `move` varies with `push_in`/`snap_zoom`/`whip_pan`/`pull_out`.
- `{word_rule}`
- `{shot_rule}`

=== REQUIRED OUTPUT JSON SHAPE ===
{{
  "episode_id": "short_snake_case_id",
  "title": "Punchy <= 50 char Title With No Hashtags",
  "format": "{fmt}",
  "topic_slug": "unique-kebab-case-slug",
  "mood": "{pillar.get('preferred_mood', 'warm_day')}",
  "bgm_cue": "sneaky",
  "voices": {{
    "narrator": "The Documentarian",
    "character_a": "The Neighbor",
    "character_b": "The Storyteller"
  }},
  "pillar_id": {pillar['id']},
  "companion_book": {{"title": "Best Matching Amazon Book Title", "author": "Author Name", "asin": ""}},
  "affiliate_book": "Best Matching Amazon Book Title — Author Name",
  "related_video_slug": "{related_slug}",
  "dopamine_loop": {{
    "stakes": "...",
    "big_question": "...",
    "planted_callback": "...",
    "head_fake": "...",
    "cascading_rehook": "..."
  }},
  "bespoke_visual_brief": {{
    "setting_type": "store_counter|office_desk|street_storefront|outdoor_yard",
    "theme": "coffee_shop|hardware_shop|luxury_boutique|bank_teller|corporate_office|home_study",
    "time_of_day": "morning_sun|golden_hour|moody_night|rainy_street|warm_interior",
    "signature_foreground_prop": "1 bizarre story-specific visual object for Frame 1",
    "custom_sign_text": "2-4 word unique sign"
  }},
  "cast": [
    {{"id": "lead", "role": "everyday_man", "overrides": {{}}}},
    {{"id": "rival", "role": "woman_casual", "overrides": {{}}}}
  ],
  "world_dressing": {{
    "store_counter": {{
      "mood": "warm_day",
      "shelf_style": "grocery",
      "weather_fx": "none",
      "hero_props": [
        {{"id": "prop_a", "kind": "cash_stack", "anchor": "PROP_HERO", "params": {{"offset": [0.0, 0.0, 0.025]}}}},
        {{"id": "prop_b", "kind": "ticket", "anchor": "PROP_HERO", "params": {{"offset": [0.85, 0.05, 0.015]}}}}
      ]
    }},
    "cutaway_studio": {{
      "mood": "dramatic_reveal",
      "shelf_style": "office",
      "weather_fx": "none",
      "hero_props": [
        {{"id": "proof_card", "kind": "receipt_card", "anchor": "PROP_HERO", "params": {{"title": "SUMMARY", "lines": [["Item A", "$0.00"], ["Item B", "$50.00"]], "total": "$50.00", "accent_color": "#1b4d89"}}}}
      ]
    }}
  }},
  "beats": [
    {{"id": "b1", "type": "hook", "summary": "..."}},
    {{"id": "b2", "type": "contrast", "summary": "..."}},
    {{"id": "b3", "type": "rehook", "summary": "..."}},
    {{"id": "b4", "type": "fakehead", "summary": "..."}},
    {{"id": "b5", "type": "rehook", "summary": "Second story escalation (required for long)"}},
    {{"id": "b6", "type": "pivot", "summary": "Placed at ~60% of words (line l29-l32)"}},
    {{"id": "b7", "type": "rehook", "summary": "Third story escalation (required for long)"}},
    {{"id": "b8", "type": "proof", "summary": "..."}},
    {{"id": "b9", "type": "payoff", "summary": "..."}},
    {{"id": "b10", "type": "loop_bridge", "summary": "..."}}
  ],
  "lines": [
    {{"id": "l01", "beat": "hook", "speaker": "narrator", "is_dialogue": false, "text": "...", "pause_after_s": 0.35, "sfx_cue": "cash_slap_wood"}},
    {{"id": "l02", "beat": "contrast", "speaker": "narrator", "is_dialogue": false, "text": "...", "pause_after_s": 0.25, "sfx_cue": "none"}},
    {{"id": "l03", "beat": "contrast", "speaker": "character_a", "is_dialogue": true, "text": "...", "pause_after_s": 0.25, "sfx_cue": "none"}}
  ],
  "shots": [
    {{
      "id": "s01", "set": "store_counter", "cam_type": "ESTABLISH", "duration_s": 3.0, "move": "push_in",
      "actors": ["lead", "rival"],
      "action_note": "...",
      "expr_map": {{"lead": "proud", "rival": "surprised"}},
      "actions": [{{"actor": "lead", "type": "slam_on_surface", "target_prop": "prop_a", "sync_word": "slams", "start_pct": 0.0, "end_pct": 0.75, "params": {{"side": "R"}}}}],
      "line_ids": ["l01"]
    }},
    {{
      "id": "s06", "set": "cutaway_studio", "cam_type": "MACRO_INSERT", "duration_s": 2.6, "move": "snap_zoom",
      "actors": [],
      "action_note": "Close-up of the planted receipt comparison board proving the hidden cost.",
      "expr_map": {{}},
      "actions": [],
      "macro_prop": {{"kind": "comparison_board", "title": "TRUE COST", "lines": [["Sticker", "$1,200"], ["Lost Growth", "$20,000"]], "total": "-$20,000"}},
      "line_ids": ["l06"]
    }}
  ],
  "pinned_comment_dilemma": "Thought-provoking human choice question (no CTA)",
  "publish_metadata": {{
    "seo_summary": "1-2 sentence educational summary citing the book rule cleanly",
    "hashtags": ["#moneypsychology", "#behavioralscience", "#pocketrules"],
    "ig_caption_hook": "Distinct Instagram hook",
    "fb_caption_hook": "Distinct Facebook hook"
  }}
}}
"""


def _attach_affiliate_metadata(
    ep: Dict[str, Any],
    fmt: str,
    pillar: Dict[str, Any],
    book: Dict[str, Any],
    ftc_disclosure: str,
    related_slug: str,
) -> None:
    """Ensure publish_metadata has clean title, Amazon International links + FTC for long-form, pinned comment, and related_video_slug."""
    pm = ep.get("publish_metadata") if isinstance(ep.get("publish_metadata"), dict) else {}
    raw_title = str(pm.get("title") or ep.get("title") or "").strip()
    raw_title = re.sub(r"\s*#\S+", "", raw_title).strip()
    if len(raw_title) > 50:
        cut = raw_title[:51]
        sp = cut.rfind(" ")
        raw_title = (cut[:sp] if sp >= 20 else raw_title[:50]).rstrip(" ,;:-")
    ep["title"] = raw_title
    pm["title"] = raw_title
    cb = ep.get("companion_book") if isinstance(ep.get("companion_book"), dict) else {}
    b_title = str(cb.get("title") or book.get("title") or "").strip()
    b_author = str(cb.get("author") or book.get("author") or "").strip()
    b_asin = str(cb.get("asin") or book.get("asin") or "").strip() or None
    if not b_title:
        b_title = str(book.get("title") or "The Psychology of Money")
        b_author = str(book.get("author") or "Morgan Housel")
    ep["companion_book"] = {"title": b_title, "author": b_author, "asin": b_asin or ""}
    ep["affiliate_book"] = f"{b_title} — {b_author}" if b_author else b_title

    pm["pillar_id"] = pillar["id"]
    pm["pillar_name"] = pillar["name"]
    pm["book_title"] = b_title
    pm["book_author"] = b_author
    pm["related_video_slug"] = related_slug or str(ep.get("related_video_slug") or "")
    pm["pinned_comment_dilemma"] = str(ep.get("pinned_comment_dilemma") or "").strip()

    first_line = ""
    if ep.get("lines"):
        first_line = str(ep["lines"][0].get("text") or "").strip()
    seo_sum = str(pm.get("seo_summary") or "").strip()
    edu_note = "Animated dramatization for education, not financial advice."

    dyn_links = build_amazon_links(b_title, b_author, asin=b_asin)
    if fmt == "long":
        link_lines = [f"Featured Book: {b_title}" + (f" by {b_author}" if b_author else "")]
        if dyn_links.get("global"):
            link_lines.append(f"  Amazon (OneLink Global): {dyn_links['global']}")
        for reg in ("US", "UK", "CA", "AU", "IN"):
            if dyn_links.get(reg) and dyn_links[reg] != dyn_links.get("global"):
                link_lines.append(f"  Amazon {reg}: {dyn_links[reg]}")
        link_lines.extend(["", ftc_disclosure])
        book_block = "\n".join(link_lines)
        desc_parts = [first_line, seo_sum, book_block, edu_note]
        pm["affiliate_links"] = dyn_links
        pm["ftc_disclosure"] = ftc_disclosure
    else:
        desc_parts = [first_line, seo_sum, f"Inspired by: {b_title}" + (f" by {b_author}" if b_author else ""), edu_note]
        pm["affiliate_links"] = {}
        pm["ftc_disclosure"] = ""
    pm["description"] = "\n\n".join(p for p in desc_parts if p)
    ep["publish_metadata"] = pm
    ep["related_video_slug"] = pm["related_video_slug"]


def _sanitize_enums(ep: Dict[str, Any]) -> None:
    """Normalize minor Gemini enum casing slips without altering story semantics."""
    valid_sets = set(VALID_SETS)
    valid_roles = set(VALID_ROLES)
    valid_exprs = set(VALID_EXPRS)
    valid_actions = set(VALID_ACTIONS)
    valid_moves = set(VALID_MOVES)
    valid_cams = set(VALID_CAMS)

    # Strictly clamp every entry in episode["voices"] to our 3 real VoiceStudio profiles
    raw_voices = ep.get("voices") if isinstance(ep.get("voices"), dict) else {}
    clamped_voices: Dict[str, str] = {"narrator": "The Documentarian"}
    other_keys = [k for k in raw_voices.keys() if str(k).lower() != "narrator"]
    for idx, k in enumerate(other_keys):
        clamped_voices[str(k)] = "The Neighbor" if idx == 0 else "The Storyteller"
    clamped_voices.setdefault("character_a", "The Neighbor")
    clamped_voices.setdefault("character_b", "The Storyteller")
    ep["voices"] = clamped_voices

    for c in ep.get("cast") or []:
        if c.get("role") not in valid_roles:
            c["role"] = "everyday_man"

    # Collect fallback macro spec from world_dressing hero_props if Gemini omitted shot.macro_prop
    wd = ep.get("world_dressing") if isinstance(ep.get("world_dressing"), dict) else {}
    fallback_macro: Optional[Dict[str, Any]] = None
    for set_cfg in wd.values():
        if not isinstance(set_cfg, dict):
            continue
        for hp in set_cfg.get("hero_props") or []:
            k = str(hp.get("kind") or "")
            if k in ("receipt_card", "price_sign", "comparison_board", "receipt"):
                mp = dict(hp.get("params") or {})
                mp["kind"] = "receipt" if k == "receipt_card" else k
                mp.pop("offset", None)
                fallback_macro = mp
                break
        if fallback_macro:
            break

    for sh in ep.get("shots") or []:
        if sh.get("set") not in valid_sets:
            sh["set"] = "store_counter"
        if sh.get("cam_type") not in valid_cams:
            sh["cam_type"] = "MEDIUM_2SHOT"
        if sh.get("move") and sh["move"] not in valid_moves:
            sh["move"] = "push_in"
        emap = sh.get("expr_map")
        if not isinstance(emap, dict):
            emap = {}
            sh["expr_map"] = emap
        for k, v in list(emap.items()):
            if v not in valid_exprs:
                emap[k] = "neutral"
        for a in sh.get("actions") or []:
            if a.get("type") not in valid_actions:
                a["type"] = "double_take"
        if sh.get("cam_type") == "MACRO_INSERT" and not sh.get("macro_prop"):
            sh["macro_prop"] = dict(fallback_macro) if fallback_macro else {
                "kind": "comparison_board",
                "title": str(ep.get("title") or "PROOF")[:24],
                "lines": [["Before", "$0"], ["After", "$100"]],
                "total": "$100",
            }
        elif not sh.get("actions") and not emap and not sh.get("macro_prop"):
            actors = sh.get("actors") or []
            if actors:
                sh["expr_map"] = {str(actors[0]): "neutral"}


def plan_episode(
    fmt: str,
    pillar_id: Optional[int] = None,
    topic_hint: Optional[str] = None,
    out_path: Optional[Path] = None,
    max_retries: int = 2,
) -> Path:
    pillars_data = json.loads(DEFAULT_PILLARS.read_text(encoding="utf-8"))
    if pillar_id is None:
        pillar_id = _select_next_pillar(pillars_data, DEFAULT_PUBLISHED)
        print(f"[00_plan_episode] Auto-rotated to Pillar {pillar_id}", flush=True)
    pillar = (pillars_data.get("pillars") or {}).get(str(pillar_id))
    if not pillar:
        raise ValueError(f"Invalid --pillar {pillar_id}; expected 1-4")
    book = pillar.get("default_companion_book") or {"title": "The Psychology of Money", "author": "Morgan Housel", "asin": "0857197681"}
    ftc_disclosure = str(pillars_data.get("ftc_disclosure") or "As an Amazon Associate I earn from qualifying purchases.")
    blocked_topics, latest_slug, used_stories = _load_published_context(DEFAULT_PUBLISHED)
    learning_summary = _load_learning_context(DEFAULT_LEARNING)
    api_key = _load_gemini_key(DEFAULT_GEMINI_KEY)

    selected_story: Optional[Dict[str, Any]] = None

    prev_errors: Optional[List[str]] = None
    ep: Optional[Dict[str, Any]] = None
    for attempt in range(1, max_retries + 2):
        prompt = _build_prompt(
            fmt=fmt,
            pillar=pillar,
            book=book,
            blocked_topics=blocked_topics,
            learning_summary=learning_summary,
            related_slug=latest_slug,
            topic_hint=topic_hint,
            story=selected_story,
            prev_errors=prev_errors,
        )
        print(f"[00_plan_episode] Calling Gemini (attempt {attempt}/{max_retries + 1})...", flush=True)
        cand = _call_gemini_json(api_key, prompt)
        if selected_story and not topic_hint:
            cand["story_id"] = selected_story.get("id")
        _sanitize_enums(cand)
        _attach_affiliate_metadata(cand, fmt, pillar, book, ftc_disclosure, latest_slug)

        errs, warns, stats = check_script_mod.validate_episode(
            cand,
            published_path=str(DEFAULT_PUBLISHED),
            check_dopamine=True,
        )
        print(f"[00_plan_episode] Attempt {attempt} Gate 1 stats={stats} errors={len(errs)}", flush=True)
        if (
            errs
            and fmt == "long"
            and all(("WORD BUDGET (long)" in e or "PIVOT TIMING" in e) for e in errs)
            and (stats.get("words") or 0) >= 400
        ):
            cur_w = int(stats.get("words") or 0)
            exp_prompt = (
                f"Refine ONLY the 'lines' array below so it passes Gate 1:\n"
                f"1. Expand each line's 'text' so total spoken words increase from {cur_w} to STRICTLY 760-880 words (~18-22 words per line).\n"
                f"2. Ensure the line(s) tagged beat='pivot' sit STRICTLY between 56% and 68% of total words (re-tag beats if needed, keeping 'hook' at l01, 3+ spaced 'rehook' lines, 'payoff', and 'loop_bridge' at the end).\n"
                f"3. Keep the EXACT same number of lines and exact same 'id', 'speaker', 'is_dialogue', 'pause_after_s', 'sfx_cue'.\n"
                f"Return ONLY valid JSON: {{\"lines\": [...]}}.\n\n"
                + json.dumps({"lines": cand.get("lines") or []}, ensure_ascii=False)
            )
            print("[00_plan_episode] Refining long-form lines (word budget / pivot timing)...", flush=True)
            exp_res = _call_gemini_json(api_key, exp_prompt, temperature=0.4)
            if isinstance(exp_res, dict) and isinstance(exp_res.get("lines"), list) and len(exp_res["lines"]) == len(cand.get("lines") or []):
                cand["lines"] = exp_res["lines"]
                errs, warns, stats = check_script_mod.validate_episode(
                    cand,
                    published_path=str(DEFAULT_PUBLISHED),
                    check_dopamine=True,
                )
                print(f"[00_plan_episode] After expansion Gate 1 stats={stats} errors={len(errs)}", flush=True)
        if not errs:
            ep = cand
            break
        prev_errors = errs
        ep = cand

    assert ep is not None
    slug = _slugify(str(ep.get("episode_id") or ep.get("topic_slug") or f"pillar{pillar_id}_{fmt}"))
    dest = out_path.resolve() if out_path else (V7_ROOT / "episodes" / slug / "episode.json")
    dest.parent.mkdir(parents=True, exist_ok=True)
    dest.write_text(json.dumps(ep, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")

    # Run official CLI Gate 1 check for hard exit code confirmation
    proc = subprocess.run(
        [sys.executable, str(CHECK_SCRIPT), str(dest), "--check-dopamine"],
        capture_output=True, text=True, check=False,
    )
    print(proc.stdout.strip())
    if proc.returncode != 0:
        print(proc.stderr.strip(), file=sys.stderr)
        raise RuntimeError(f"Generated episode at {dest} still failed Gate 1 after {max_retries + 1} attempts.")

    print(f"[00_plan_episode] SAVED & VERIFIED -> {dest}")
    return dest


def main(argv: Optional[List[str]] = None) -> int:
    ap = argparse.ArgumentParser(description="PocketRules v7_blender Dopamine-Loop Gemini Script Planner")
    ap.add_argument("--format", required=True, choices=("short", "long"))
    ap.add_argument("--pillar", required=False, default=None, type=int, choices=(1, 2, 3, 4), help="Optional pillar 1-4 (auto-rotates if omitted)")
    ap.add_argument("--topic", default=None, help="Optional topic seed or book reference")
    ap.add_argument("--out", default=None, help="Output episode.json path (default: v7_blender/episodes/<slug>/episode.json)")
    args = ap.parse_args(argv)

    out_p = Path(args.out) if args.out else None
    plan_episode(args.format, args.pillar, topic_hint=args.topic, out_path=out_p)
    return 0


if __name__ == "__main__":
    sys.exit(main())
