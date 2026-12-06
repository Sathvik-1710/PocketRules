#!/usr/bin/env python3
"""
Pocket Rules — build_script.py
Bridges the gate's beats[] format → the renderer's lines[] format.

Usage (two modes):

  MODE A — From gate queue (automated pipeline):
    python build_script.py queue/my-episode.json
    # Reads a gate-approved beats[] script, writes script.json for the renderer.

  MODE B — From manual script.json (manual pipeline, default):
    python build_script.py
    # Validates that script.json is in renderer format and prints a summary.
    # Does NOT overwrite; use to confirm the file is correct before running.
"""
import json
import pathlib
import re
import sys

ROOT = pathlib.Path(__file__).resolve().parent.parent
PIPE = pathlib.Path(__file__).resolve().parent
SCRIPT_OUT = ROOT / "script.json"

STOPWORDS = {
    "a", "an", "the", "to", "of", "in", "on", "at", "is", "it", "for",
    "and", "or", "but", "if", "so", "as", "by", "be", "are", "was", "that",
    "this", "with", "from", "your", "you", "its", "into", "about", "not", "no",
    "me", "my", "we", "our", "they", "them", "he", "she", "his", "her", "which"
}

# Maps gate beat id -> renderer caps emphasis hint (which word to bias toward red)
BEAT_DANGER_HINTS = {
    "hook": False,
    "stakes": False,
    "escalation": True,   # escalation often has twist/risk words → use ! for emphasis
    "payoff": False,
    "loop": False,
}


def make_caps(text: str, prefer_danger: bool = False) -> str:
    """
    Convert spoken text to caps markup:
      | = caption break (every 1-2 words for Shorts)
      * = kraft highlight chip
      ! = red danger chip

    Strategy:
    - Split into 1-2 word caption chunks (tight for Shorts readability)
    - Pick the most significant word per chunk to highlight
    - Numbers/currency get kraft (*); danger words get red (!)
    """
    DANGER_WORDS = {
        "trap", "risk", "lose", "loss", "losing", "broke", "debt", "panic",
        "miss", "missing", "fear", "wrong", "myth", "scam", "stop", "quit",
        "break", "breaks", "fail", "fails", "failed", "danger", "rush", "urgency"
    }

    # Split on sentence/ellipsis boundaries first so verdict pauses ("Cute.") become their own caption punch
    clauses = [c.strip() for c in re.split(r"(?:\.{2,}|(?<=[.!?]))\s+", text) if c.strip()]
    if not clauses:
        clauses = [text]
    chunks = []
    for clause in clauses:
        norm_text = re.sub(r"\.{2,}|[\u2013\u2014]+", " ", clause)
        norm_text = re.sub(r"(?<!\d),(?!\d)", " ", norm_text)
        clean = re.sub(r"[^\w\s'$%,.-]", " ", norm_text)
        words = [w for w in clean.split() if w]
        i = 0
        while i < len(words):
            # 2-3 word chunks (per SYNC.md Style B max 3 words) so captions stay steady and readable
            rem = len(words) - i
            size = 2 if rem == 4 else min(3, rem)
            chunk = words[i: i + size]
            i += size

            # Score each word in chunk
            best_idx, best_score = 0, -1
            for idx, w in enumerate(chunk):
                low = w.lower().strip("'.,")
                if any(ch.isdigit() or ch in "$%" for ch in w):
                    score = 100
                elif low in DANGER_WORDS:
                    score = 90
                elif low not in STOPWORDS and len(low) > 3:
                    score = 20 + len(low)
                else:
                    score = len(low)
                if score > best_score:
                    best_score = score
                    best_idx = idx

            formatted = []
            for idx, w in enumerate(chunk):
                upper = w.upper()
                if idx == best_idx:
                    low = w.lower().strip("'.,")
                    if prefer_danger and low in DANGER_WORDS:
                        formatted.append(f"!{upper}")
                    elif any(ch.isdigit() or ch in "$%" for ch in w):
                        formatted.append(f"*{upper}")
                    else:
                        formatted.append(f"*{upper}")
                else:
                    formatted.append(upper)
            chunks.append(" ".join(formatted))

    return " | ".join(chunks)


def beats_to_lines(script: dict) -> dict:
    """
    Convert gate-format beats[] script → renderer-format lines[] script.json.

    Gate format per beat:
      { "id": "hook|stakes|escalation|payoff|loop", "text": str, "pose": str, "prop": str }

    Renderer format per line:
      { "text": str, "caps": str, "vis": str, "pose": str }

    pose mapping: gate poses match style.lock.json exactly → pass through.
    prop → vis: convert prop description to known LEX ids where possible,
                otherwise use the prop text as a label overlay.
    """
    PROP_TO_VIS = {
        # direct 1-prop mappings across all story-specific & kit props
        "free cookie": "cookie", "cookie": "cookie", "cookie with price tag": "cookie",
        "price tag": "tag", "growing receipt": "receipt",
        "bakery counter": "bakery", "bakery": "bakery",
        "bread": "bakery_haul", "coffee": "bakery_haul", "cake": "bakery_haul",
        "receipt": "receipt", "wallet": "wallet", "coin": "coin", "meter": "meter",
        "clock": "clock", "timer": "timer", "countdown": "timer", "calendar": "calendar",
        "brain": "brain", "phone": "phone", "cart": "cart", "shopping cart": "cart",
        "alert": "alert", "heart": "heart", "bill": "bill", "box": "box", "tag": "tag",
        "piggy": "piggy", "card": "card", "balance": "balance", "hourglass": "hourglass",
        "fire": "fire", "house": "house", "handshake": "handshake", "lock": "lock",
        "bulb": "bulb", "target": "target", "notepad": "notepad", "question": "question",
        "trap": "trap", "key": "key", "anchor": "anchor", "chart": "chart",
        "compass": "compass", "eye": "eye", "bakery_haul": "bakery_haul",
    }

    beat_vis_defaults = {
        "climax_hook": "wallet", "context": "calendar", "trigger": "question",
        "internal_shift": "brain", "chain_reaction": "compass", "no_return": "clock",
        "peak_tension": "eye", "turning_point": "notepad", "resolution": "target",
        "punchline_loop": "bulb",
        # legacy 5-beat fallback (still single prop)
        "hook": "clock", "stakes": "wallet", "escalation": "alert", "payoff": "brain", "loop": "bulb",
    }

    penny_dialogue_on = False
    chars_path = ROOT / "data" / "characters.json"
    if chars_path.exists():
        try:
            penny_dialogue_on = bool(json.loads(chars_path.read_text(encoding="utf-8")).get("characters", {}).get("penny", {}).get("dialogue_enabled", False))
        except Exception:
            penny_dialogue_on = False

    lines = []
    beats = script.get("beats", [])
    for idx, beat in enumerate(beats):
        bid = beat.get("id", "climax_hook")
        text = beat.get("text", "").strip()
        pose = beat.get("pose", "hip")
        vis_raw = (beat.get("vis") or "").strip().lower()
        prop_raw = (beat.get("prop") or "").strip().lower()

        # Resolve single prop ID
        vis = None
        if vis_raw and "," not in vis_raw and " " not in vis_raw:
            vis = vis_raw
        if vis is None:
            for key, val in PROP_TO_VIS.items():
                if key in prop_raw:
                    vis = val
                    break
        if vis is None:
            vis = beat_vis_defaults.get(bid, "coin")

        caps = make_caps(text, prefer_danger=(bid in ("escalation", "chain_reaction", "no_return", "peak_tension")))
        # Dramatic pause before twist/tension; natural unhurried storytelling speed (0.95)
        beat_gap = 0.0 if idx == len(beats) - 1 else (0.36 if bid in ("turning_point", "peak_tension") else 0.20)
        line_default_speed = float(script.get("speed", 0.95))
        line_obj = {
            "id": bid,
            "text": text,
            "caps": caps,
            "vis": vis,
            "pose": pose,
            "speed": float(beat.get("speed", line_default_speed)),
            "gap": beat_gap,
        }
        if beat.get("vis_label") is not None and str(beat.get("vis_label")).strip() != "":
            line_obj["vis_label"] = str(beat["vis_label"]).strip()
        if beat.get("secondary_vis"):
            line_obj["secondary_vis"] = str(beat["secondary_vis"]).strip()
        if beat.get("secondary_label"):
            line_obj["secondary_label"] = str(beat["secondary_label"]).strip()
        if beat.get("tts_join") is not None and str(beat.get("tts_join")).strip() != "":
            line_obj["tts_join"] = str(beat["tts_join"]).strip()
        if beat.get("tell"):
            line_obj["tell"] = True
        if beat.get("emotion"):
            line_obj["emotion"] = beat["emotion"]
        if beat.get("character"):
            line_obj["character"] = beat["character"]
        if penny_dialogue_on and beat.get("speaker"):
            line_obj["speaker"] = beat["speaker"]
            if beat["speaker"] == "penny" and not beat.get("penny_pose"):
                line_obj["penny_pose"] = "question"
        if beat.get("penny_pose"):
            line_obj["penny_pose"] = beat["penny_pose"]
        if beat.get("penny_spin"):
            line_obj["penny_spin"] = True
        for extra_k in (
            "scene", "shot", "closeup", "amount", "signer",
            "num", "num_lab", "show_bill", "bill", "npc",
            "prop_x", "prop_y", "prop_s", "sfx",
        ):
            if extra_k in beat and beat[extra_k] is not None:
                line_obj[extra_k] = beat[extra_k]
        lines.append(line_obj)

    # Build renderer script
    var = script.get("variation") or {}
    spd_delta = float((var.get("noise") or {}).get("voice_speed_delta", 0.0))
    has_penny_spk = penny_dialogue_on and any(ln.get("speaker") == "penny" for ln in lines)
    out = {
        "title": script.get("title", "Untitled"),
        "hook_title": script.get("hook_title", "The trap nobody sees"),
        "voice": script.get("voice", "en-US-AndrewNeural"),
        **({"scene_mode": str(script["scene_mode"]).strip()} if script.get("scene_mode") else {}),
        **({"caption_style": str(script["caption_style"]).strip()} if script.get("caption_style") else {}),
        **({"gemini_voice": str(script["gemini_voice"]).strip()} if script.get("gemini_voice") else {}),
        **({"gemini_tempo": float(script["gemini_tempo"])} if script.get("gemini_tempo") else {}),
        **({"voice_style": str(script["voice_style"]).strip()} if script.get("voice_style") else {}),
        **({"pitch": str(script["pitch"]).strip()} if script.get("pitch") else {}),
        **({"speaker_voices": {"bill": "en-US-AndrewNeural", "penny": "en-US-AvaNeural"}} if has_penny_spk else {}),
        "speed": float(script["speed"]) if "speed" in script else round(1.0 + spd_delta, 3),
        "lead": 0.02,
        "outro": 0.02,
        "gap": 0.14,
        "loop": True,
        "music": "tension" if script.get("arc") in ("trap_exposed", "what_if") else "bed",
        "cta": var.get("outro_line") or "FOLLOW FOR THE NEXT RULE",
        **({"variation": var} if var else {}),
        **({"story": script["story"]} if isinstance(script.get("story"), dict) else {}),
        "sources": [
            f"{script['source']['name']} — {script['source'].get('type', 'book').replace('_', ' ').title()}"
        ] if script.get("source", {}).get("name") else [],
        "lines": lines,
        # keep gate metadata for traceability
        "_gate_meta": {
            "arc": script.get("arc"),
            "setting": script.get("setting"),
            "hook_formula": script.get("hook_formula"),
            "rule_line": script.get("rule_line"),
            "persona_line": script.get("persona_line"),
            "description": script.get("description", {}),
        }
    }
    return out


def sub_shots_to_lines(script: dict) -> dict:
    """Convert Harvey-Bill v2 sub_shots[] script -> renderer-format script.json."""
    sub_shots = script.get("sub_shots") or []
    lines = []
    for idx, sh in enumerate(sub_shots):
        raw_line = (sh.get("line") or "").strip()
        has_beat = bool(re.search(r"\[\s*beat\s*\]", raw_line, flags=re.I))
        spoken = re.sub(r"\[\s*beat\s*\]", "", raw_line, flags=re.I).strip()
        # Strip punctuation only inside clean caption generation; keep spoken text natural for TTS
        # Respect per-shot explicit gap if set, otherwise [beat]=0.26s, normal=0.22s
        default_gap = 0.26 if has_beat else 0.22
        line_gap = 0.0 if idx == len(sub_shots) - 1 else float(sh.get("gap", default_gap))
        caps = (sh.get("caps_override") or make_caps(spoken, prefer_danger=False))
        lines.append({
            "id": sh.get("id") or f"s{idx+1}",
            "text": spoken,
            "caps": caps,
            "vis": ((sh.get("hand") or {}).get("prop") or "trial_card"),
            "pose": ((sh.get("bill") or {}).get("pose") or "lean_in"),
            "emotion": ((sh.get("bill") or {}).get("face") or "smirk_crooked"),
            "speed": float(sh.get("speed", script.get("speed", 1.04))),
            "gap": line_gap,
        })

    return {
        "director_version": 2,
        "title": script.get("title", "Untitled"),
        "hook_title": script.get("opening_screen_hook") or script.get("hook_title") or "",
        "opening_screen_hook": script.get("opening_screen_hook") or "",
        "duration_tier": script.get("duration_tier", "A"),
        "axes": script.get("axes") or {},
        "hero_prop": script.get("hero_prop") or "",
        "voice": script.get("voice", "en-US-AndrewNeural"),
        **({"scene_mode": str(script["scene_mode"]).strip()} if script.get("scene_mode") else {}),
        **({"caption_style": str(script["caption_style"]).strip()} if script.get("caption_style") else {}),
        **({"gemini_voice": str(script["gemini_voice"]).strip()} if script.get("gemini_voice") else {}),
        **({"gemini_tempo": float(script["gemini_tempo"])} if script.get("gemini_tempo") else {}),
        "speed": float(script.get("speed", 1.04)),
        "lead": float(script.get("lead", 0.02)),
        "outro": float(script.get("outro", 0.06)),
        "gap": 0.08,
        "loop": True,
        "music": script.get("music", "tension"),
        "sub_shots": sub_shots,
        "lines": lines,
        "_gate_meta": {
            "arc": (script.get("axes") or {}).get("structure", "paradox"),
            "setting": ((sub_shots[0].get("setting") or {}).get("scene") if sub_shots else "desk"),
            "hook_formula": (script.get("axes") or {}).get("hook_formula", "verdict"),
            "description": script.get("description", {}),
        },
    }


def validate_renderer_format(script: dict) -> list:
    """Check that a script is already in renderer lines[] format."""
    errs = []
    if "lines" not in script:
        errs.append("Missing 'lines' array — not in renderer format")
        return errs
    for i, ln in enumerate(script["lines"]):
        if "text" not in ln:
            errs.append(f"Line {i}: missing 'text'")
        if "caps" not in ln:
            errs.append(f"Line {i}: missing 'caps' — run make_caps() to generate")
        if "vis" not in ln:
            errs.append(f"Line {i}: missing 'vis' — add vis tags (e.g. 'coin,clock')")
    return errs


def main():
    if len(sys.argv) >= 2:
        # MODE A: convert gate queue file → script.json
        src = pathlib.Path(sys.argv[1])
        if not src.exists():
            print(f"ERROR: {src} not found")
            return 1

        raw = json.loads(src.read_text(encoding="utf-8"))

        if raw.get("director_version") == 2 or "sub_shots" in raw:
            print(f"ERROR: {src.name} uses director_version 2 (Harvey-Bill), which is disabled on main. Use a legacy 10-beat script or branch 'harvey-experiment'.")
            return 1
        elif "beats" not in raw:
            print(f"ERROR: {src} has no 'beats' or 'sub_shots' key — is it a gate-format script?")
            return 1
        else:
            out = beats_to_lines(raw)
        SCRIPT_OUT.write_text(json.dumps(out, indent=2, ensure_ascii=False), encoding="utf-8")
        print(f"✓ Converted {src.name} → script.json")
        print(f"  Title : {out['title']}")
        print(f"  Lines : {len(out['lines'])}")
        for i, ln in enumerate(out["lines"]):
            print(f"  [{i}] {ln['text'][:60]}...")
            print(f"       caps: {ln['caps']}")
            print(f"       vis:  {ln['vis']}  pose: {ln['pose']}")
        print(f"\nNext: python tools/check_props.py ; python manual_run/build_timing_kokoro.py")
        return 0

    else:
        # MODE B: validate existing script.json
        if not SCRIPT_OUT.exists():
            print("ERROR: script.json not found at project root")
            return 1

        raw = json.loads(SCRIPT_OUT.read_text(encoding="utf-8"))

        if "beats" in raw and "lines" not in raw:
            print("script.json is in gate format (beats[]), not renderer format.")
            print("Run:  python pipeline/build_script.py <path-to-beats-file.json>")
            print("  to convert it to renderer format and write script.json.")
            return 1

        errs = validate_renderer_format(raw)
        if errs:
            print("FAIL — script.json has issues:")
            for e in errs:
                print(f"  - {e}")
            return 1

        print(f"OK — script.json is in renderer format")
        print(f"  Title : {raw.get('title', '?')}")
        print(f"  Lines : {len(raw.get('lines', []))}")
        total_words = sum(len(ln['text'].split()) for ln in raw.get('lines', []))
        print(f"  Words : ~{total_words} (~{total_words / 2.8:.0f}s estimated)")
        return 0


if __name__ == "__main__":
    sys.exit(main())
