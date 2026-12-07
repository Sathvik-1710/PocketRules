#!/usr/bin/env python3
"""Emit closed-loop `meta.json` manifest for a v6 episode (`v6_studio/code/src/videos/<vid>/meta.json`)."""
from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path

WORD_RE = re.compile(r"[A-Za-z0-9$%'\u2019-]+")


def _clean_title(raw: str) -> str:
    s = re.sub(r"\s*#\S+", "", raw or "")
    return re.sub(r"\s+", " ", s).strip(" -|:,")[:100]


def write_episode_meta(vid: str, f0_hero_pct: float | None = None) -> Path:
    root = Path(__file__).resolve().parents[3]
    repo = root.parents[1]
    vdir = root / "src" / "videos" / vid
    pdir = root / "public" / vid
    if not vdir.exists():
        raise FileNotFoundError(f"Episode folder not found: {vdir}")

    scr_path = vdir / "script.txt"
    scr_txt = scr_path.read_text(encoding="utf-8").strip() if scr_path.exists() else ""
    beats = re.findall(r"\[(\w+)\]\s*([^\[]+)", scr_txt)
    hook_text = beats[0][1].strip() if beats else ""
    full_txt = " ".join(txt.strip() for _, txt in beats)
    word_count = len(WORD_RE.findall(full_txt))

    tl_path = vdir / "timeline.ts"
    tl_txt = tl_path.read_text(encoding="utf-8") if tl_path.exists() else ""
    m_dur = re.search(r"END_REAL\s*=\s*([0-9.]+)", tl_txt)
    duration_s = round(float(m_dur.group(1)), 2) if m_dur else round(word_count / 3.3, 2)

    takes_path = vdir / "takes.ts"
    takes_txt = takes_path.read_text(encoding="utf-8") if takes_path.exists() else ""
    n_keys = max(1, len(re.findall(r"\bK\(", takes_txt)))
    shot_cadence_s = round(duration_s / n_keys, 2)

    look_path = vdir / "look.ts"
    look_txt = look_path.read_text(encoding="utf-8") if look_path.exists() else ""
    presets_found = re.findall(r"'(night_exterior|day_exterior|courtroom_dramatic|data_stage)'", look_txt)
    lighting_preset = presets_found[0] if presets_found else "default"

    ep_meta_path = vdir / "episode_meta.json"
    ep_meta = json.loads(ep_meta_path.read_text(encoding="utf-8")) if ep_meta_path.exists() else {}
    psych_path = vdir / "psychology.json"
    psych = json.loads(psych_path.read_text(encoding="utf-8")) if psych_path.exists() else {}

    hook_type = (
        str((psych.get("hook") or {}).get("type") or "")
        or str(ep_meta.get("hook_type") or "")
        or "visual_contradiction"
    )
    raw_title = str(ep_meta.get("title") or ep_meta.get("working_title") or vid.replace("_", " ").title())
    title = _clean_title(raw_title)

    srt_file = pdir / "captions.srt"
    srt_rel = str(srt_file.relative_to(repo)).replace("\\", "/") if srt_file.exists() else ""

    affiliate_keys = ep_meta.get("affiliate_keys")
    if not isinstance(affiliate_keys, list):
        affiliate_keys = []

    manifest = {
        "slug": vid,
        "word_count": word_count,
        "duration_s": duration_s,
        "hook_text": hook_text,
        "hook_type": hook_type,
        "lighting_preset": lighting_preset,
        "shot_cadence_s": shot_cadence_s,
        "f0_hero_pct": round(float(f0_hero_pct), 1) if f0_hero_pct is not None else None,
        "title": title,
        "srt_path": srt_rel,
        "affiliate_keys": affiliate_keys,
    }
    out_path = vdir / "meta.json"
    out_path.write_text(json.dumps(manifest, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    return out_path


def main() -> int:
    ap = argparse.ArgumentParser(description="Write v6 episode closed-loop meta.json manifest")
    ap.add_argument("video", help="Episode folder name e.g. 09_late_filing_trap")
    ap.add_argument("--f0-hero-pct", type=float, default=None, help="Optional measured Frame 0 vertical hero %%")
    args = ap.parse_args()
    out = write_episode_meta(args.video, f0_hero_pct=args.f0_hero_pct)
    print(f"META SAVED: {out}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
