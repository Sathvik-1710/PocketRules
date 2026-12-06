#!/usr/bin/env python3
"""Pocket Rules v6 Pre-Flight Gate (`src/engine/tools/preflight.py`).

Fast automated expert checks before preview or 1080p render:
  1. Checks `script_gate.py` (when --strict-script is passed, or warns clearly)
  2. Checks `timeline.ts` CAPS for cross-beat boundary leaks
  3. Checks `public/<vid>/voice.wav` & `bed.wav` exist, durations align (<=0.35s), and bed.wav has real audio (mean_volume > -32 dB)

Usage:
  python src/engine/tools/preflight.py <video_id> [--require-audio] [--strict-script]
"""
from __future__ import annotations

import argparse
import json
import re
import subprocess
import sys
from pathlib import Path

from script_gate import check_script


def check_caption_leaks(tl_path: Path) -> list[str]:
    txt = tl_path.read_text(encoding="utf-8")
    caps = json.loads(re.search(r"CAPS[^=]*=\s*(\[[^\n]+\])", txt).group(1))
    words = json.loads(re.search(r"WORDS:[^=]*=\s*(\[[^\n]+\])", txt).group(1))
    sr = json.loads(re.search(r"SHOT_REAL:[^=]*=\s*(\{[^\}]+\})", txt).group(1))
    starts = [i for i, w in enumerate(words) if any(abs(w[1] - t) < 0.02 for t in sr.values() if t > 0)]
    leaks = []
    for a, b in caps:
        for s in starts:
            if a < s <= b:
                leaks.append(f"CAPS [{a},{b}] ({' '.join(words[k][0] for k in range(a, b + 1))!r}) crosses beat word {s}")
    return leaks


def ffprobe_dur(path: Path) -> float:
    out = subprocess.check_output(
        ["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", str(path)],
        text=True,
    )
    return float(out.strip())


def mean_volume_db(path: Path) -> float:
    p = subprocess.run(
        ["ffmpeg", "-v", "info", "-i", str(path), "-af", "volumedetect", "-f", "null", "NUL"],
        capture_output=True, text=True, errors="replace",
    )
    m = re.search(r"mean_volume:\s*([-\d.]+)\s*dB", p.stderr)
    return float(m.group(1)) if m else -99.0


def check_lively_world(vdir: Path, vid: str) -> tuple[bool, list[str], dict]:
    """Lively Ricks-Clips World Gate: rejects empty white-wall / sterile single-room scenes for >= 07_."""
    is_new_ep = bool(re.match(r"^(0[7-9]|[1-9]\d)_", vid))
    set_p = vdir / "set.tsx"
    stg_p = vdir / "stage.ts"
    look_p = vdir / "look.ts"
    sol_p = vdir / "solids.ts"
    errs: list[str] = []

    set_txt = set_p.read_text(encoding="utf-8") if set_p.exists() else ""
    stg_txt = stg_p.read_text(encoding="utf-8") if stg_p.exists() else ""
    look_txt = look_p.read_text(encoding="utf-8") if look_p.exists() else ""
    sol_txt = sol_p.read_text(encoding="utf-8") if sol_p.exists() else ""

    has_town = bool(re.search(r"<Town\b", set_txt))
    solid_defs = len(re.findall(r"\{id:\s*['\"]", sol_txt))
    mesh_props = len(re.findall(r"<(mesh|CoinStack|MoneyBag|BalanceScale|BankerLamp|PottedTree|Stanchion|Car|StreetClock|LightShaft|MarbleColumn)\b", set_txt))
    sign_cards = len(re.findall(r"(cardMat|makeSignMat)\(", set_txt))
    tod_m = re.search(r"TOD\s*:[^=]*=\s*(\[[\s\S]*?\]);", look_txt)
    tod_shifts = len(re.findall(r"\[[^\]]+['\"](?:day|golden|workshop|indoor)['\"][^\]]*\]", tod_m.group(1))) if tod_m else 0
    bg_actors = len(re.findall(r"\bbg:\s*true\b", stg_txt))
    live_motion = bool(re.search(r"(\(f\s*\*|\bf\s*/\s*30|Math\.sin|bgWalk|act:\s*['\"]walk)", stg_txt + "\n" + set_txt))

    if not has_town and solid_defs < 8:
        errs.append(f"World too bare: add <Town /> or >=8 architectural zones/solids in solids.ts (found {solid_defs})")
    if mesh_props < 16:
        errs.append(f"Sparse set dressing: need >=16 furniture/prop/lamp/window elements in set.tsx (found {mesh_props})")
    if sign_cards < 4:
        errs.append(f"Low signage/diagram detail: need >=4 diegetic cards/signs in set.tsx (found {sign_cards})")
    if tod_shifts < 2 and "<pointLight" not in set_txt:
        errs.append(f"Flat static lighting: need >=2 TOD lighting shifts or practical <pointLight> zones (found {tod_shifts})")
    if bg_actors < 3:
        errs.append(f"Lively world failed: need >=3 ambient background actors (bg: true) in stage.ts (found {bg_actors})")
    if not live_motion:
        errs.append("Lively world failed: need continuous background traffic/pedestrians/prop animation driven by frame f")

    stats = {"town": has_town, "props": mesh_props, "signs": sign_cards, "tod_shifts": tod_shifts, "bg_actors": bg_actors}
    return (len(errs) == 0 or not is_new_ep), errs, stats


def check_visual_cadence(vdir: Path, vid: str) -> tuple[bool, list[str], dict]:
    """Competitor-Sheet Macro & Cut Cadence Gate (>= 07_): bans long passive wide shots without prop inserts."""
    is_new_ep = bool(re.match(r"^(0[7-9]|[1-9]\d)_", vid))
    takes_p = vdir / "takes.ts"
    tl_p = vdir / "timeline.ts"
    errs: list[str] = []
    t_txt = takes_p.read_text(encoding="utf-8") if takes_p.exists() else ""
    tl_txt = tl_p.read_text(encoding="utf-8") if tl_p.exists() else ""

    n_keys = len(re.findall(r"\bK\(", t_txt))
    n_prop_cuts = len(re.findall(r"prop:[A-Za-z0-9_]+", t_txt))
    m_dur = re.search(r"END_REAL\s*=\s*([\d.]+)", tl_txt)
    dur = float(m_dur.group(1)) if m_dur else 60.0
    avg_sec = round(dur / max(n_keys, 1), 2)

    if n_keys < 20 and avg_sec > 2.65:
        errs.append(f"Visual cadence too slow: {n_keys} K() keys / {dur:.1f}s = {avg_sec}s/key (need <=2.65s/key or >=20 keys)")
    if n_prop_cuts < 3:
        errs.append(f"Missing macro prop inserts: found {n_prop_cuts} prop:* focuses in takes.ts (need >=3 close-ups on readable proof/signs)")

    stats = {"keys": n_keys, "avg_sec": avg_sec, "prop_cuts": n_prop_cuts}
    return (len(errs) == 0 or not is_new_ep), errs, stats


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("video")
    ap.add_argument("--require-audio", action="store_true")
    ap.add_argument("--strict-script", action="store_true")
    args = ap.parse_args()

    root = Path(__file__).resolve().parents[3]
    vdir = root / "src" / "videos" / args.video
    pdir = root / "public" / args.video
    fails: list[str] = []

    ok_s, errs_s, stats_s = check_script(vdir / "script.txt", videos_root=root / "src" / "videos", vid=args.video)
    if not ok_s:
        msg = f"Script gate warnings/errors: {errs_s}"
        if args.strict_script:
            fails.append(msg)
        else:
            print(f"WARN: {msg}")
    else:
        print(f"PREFLIGHT script: PASS ({stats_s.get('words')}w, ~{stats_s.get('est_sec_205wpm')}s)")

    tl_path = vdir / "timeline.ts"
    if tl_path.exists():
        leaks = check_caption_leaks(tl_path)
        if leaks:
            fails.append(f"Cross-beat caption leaks ({len(leaks)}): {leaks[:3]}")
        else:
            print("PREFLIGHT captions: PASS (0 cross-beat leaks)")

    ok_w, errs_w, stats_w = check_lively_world(vdir, args.video)
    if errs_w:
        msg = f"Lively World Gate: {errs_w}"
        if ok_w:
            print(f"WARN (legacy): {msg}")
        else:
            fails.append(msg)
    else:
        print(f"PREFLIGHT lively_world: PASS (town={stats_w['town']} props={stats_w['props']} signs={stats_w['signs']} bg={stats_w['bg_actors']} tod={stats_w['tod_shifts']})")

    ok_c, errs_c, stats_c = check_visual_cadence(vdir, args.video)
    if errs_c:
        msg = f"Visual Cadence Gate: {errs_c}"
        if ok_c:
            print(f"WARN (legacy): {msg}")
        else:
            fails.append(msg)
    else:
        print(f"PREFLIGHT visual_cadence: PASS (keys={stats_c['keys']} avg={stats_c['avg_sec']}s/key prop_cuts={stats_c['prop_cuts']})")

    if args.require_audio:
        vwav = pdir / "voice.wav"
        bwav = pdir / "bed.wav"
        if not vwav.exists() or not bwav.exists():
            fails.append(f"Missing voice.wav or bed.wav in {pdir} — run audio_engine.py first")
        else:
            vd, bd = ffprobe_dur(vwav), ffprobe_dur(bwav)
            if abs(vd - bd) > 0.35:
                fails.append(f"Stale bed.wav ({bd:.2f}s vs voice {vd:.2f}s) — run audio_engine.py before rendering")
            bvol = mean_volume_db(bwav)
            if bvol <= -32.0:
                fails.append(f"bed.wav too quiet/empty (mean_volume={bvol:.1f} dB) — verify music + sfx_map.json")
            else:
                print(f"PREFLIGHT audio: PASS (voice={vd:.2f}s bed={bd:.2f}s mean={bvol:.1f}dB)")

    if fails:
        for f in fails:
            print(f"FAIL: {f}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
