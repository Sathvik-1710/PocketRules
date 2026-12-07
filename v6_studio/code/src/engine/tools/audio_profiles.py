"""Shared semantic beat-role prosody, SFX, and voice defaults for Pocket Rules v6 audio engine."""
from __future__ import annotations

import re

DEFAULT_VOICE = "en-US-AndrewNeural"

NARRATION_STYLES: dict[str, dict[str, tuple[str, str]]] = {
    "story_dry":            {"hook": ("+7%", "+2Hz"), "mid": ("+5%", "+0Hz"), "tense": ("+4%", "-1Hz"), "flip": ("+6%", "+2Hz"), "payoff": ("+3%", "-2Hz")},
    "you_insider":          {"hook": ("+8%", "+3Hz"), "mid": ("+7%", "+2Hz"), "tense": ("+6%", "+0Hz"), "flip": ("+7%", "+3Hz"), "payoff": ("+4%", "-1Hz")},
    "fable_cinematic":      {"hook": ("+6%", "+1Hz"), "mid": ("+4%", "+0Hz"), "tense": ("+3%", "-2Hz"), "flip": ("+5%", "+1Hz"), "payoff": ("+2%", "-2Hz")},
    "conspiratorial_tense": {"hook": ("+6%", "-1Hz"), "mid": ("+4%", "-2Hz"), "tense": ("+2%", "-3Hz"), "flip": ("+7%", "+2Hz"), "payoff": ("+3%", "-2Hz")},
    "nolan_thriller":       {"hook": ("+7%", "+2Hz"), "mid": ("+5%", "+0Hz"), "tense": ("+2%", "-3Hz"), "flip": ("+8%", "+3Hz"), "payoff": ("+4%", "-2Hz")},
}

# Single source of truth for semantic beat roles across prosody & foley_clean SFX (zero episode-specific terms).
SEMANTIC_BEAT_ROLES: dict[str, dict[str, object]] = {
    "hook":     {"tone_slot": "hook",   "sfx": "pop_cork.wav",     "vol": 0.34, "offset": 0.08},
    "setup":    {"tone_slot": "mid",    "sfx": "whoosh_soft.wav",  "vol": 0.30, "offset": 0.08},
    "mockery":  {"tone_slot": "mid",    "sfx": "paper_flip.wav",   "vol": 0.32, "offset": 0.08},
    "tension":  {"tone_slot": "tense",  "sfx": "heart.wav",        "vol": 0.34, "offset": 0.08},
    "escalate": {"tone_slot": "tense",  "sfx": "riser.wav",        "vol": 0.36, "offset": 0.08},
    "fakeout":  {"tone_slot": "tense",  "sfx": "buzz_wrong.wav",   "vol": 0.32, "offset": 0.12},
    "twist":    {"tone_slot": "flip",   "sfx": "finger_snap.wav",  "vol": 0.38, "offset": 0.06},
    "flip":     {"tone_slot": "flip",   "sfx": "whip_swish.wav",   "vol": 0.38, "offset": 0.06},
    "reveal":   {"tone_slot": "flip",   "sfx": "chime_reveal.wav", "vol": 0.40, "offset": 0.08},
    "payoff":   {"tone_slot": "payoff", "sfx": "success.wav",      "vol": 0.36, "offset": 0.10},
    "loop":     {"tone_slot": "payoff", "sfx": "bell_ding.wav",    "vol": 0.30, "offset": 0.08},
}

_ROLE_PATTERNS: list[tuple[str, str]] = [
    ("hook",     r"hook|open|start"),
    ("mockery",  r"mock|scoff|doubt|laugh|smug"),
    ("fakeout",  r"fake|trap|decoy|wrong|fail|myth"),
    ("escalate", r"escal|stack|spiral|mount|rise|climb"),
    ("tension",  r"tens|crisis|warn|risk|dark|fear|stall|clock"),
    ("twist",    r"twist|pivot|wait|turn|snap"),
    ("flip",     r"flip|counter|crack|break"),
    ("reveal",   r"reveal|truth|proof|ledger|code|data|aha"),
    ("loop",     r"loop|seam|repeat"),
    ("payoff",   r"payoff|win|end|final|close|resolve"),
    ("setup",    r"setup|intro|scene|world"),
]


def validate_voice_name(voice: str | None) -> str:
    v = (voice or DEFAULT_VOICE).strip() or DEFAULT_VOICE
    if "andrewmultilingual" in v.lower():
        raise ValueError(f"Forbidden voice {v!r}: locked to non-multilingual '{DEFAULT_VOICE}'")
    return v


def classify_beat_role(beat_name: str) -> str:
    low = beat_name.strip().lower()
    if low in SEMANTIC_BEAT_ROLES:
        return low
    for role, pat in _ROLE_PATTERNS:
        if re.search(pat, low):
            return role
    return "setup"


def tone_for_beat(beat_name: str, style: str = "nolan_thriller") -> tuple[str, str]:
    role = classify_beat_role(beat_name)
    slot = str(SEMANTIC_BEAT_ROLES[role]["tone_slot"])
    prof = NARRATION_STYLES.get(style, NARRATION_STYLES["nolan_thriller"])
    return prof[slot]


def sfx_cue_for_beat(beat_name: str) -> tuple[str, float, float]:
    role = classify_beat_role(beat_name)
    spec = SEMANTIC_BEAT_ROLES[role]
    return str(spec["sfx"]), float(spec["vol"]), float(spec["offset"])
