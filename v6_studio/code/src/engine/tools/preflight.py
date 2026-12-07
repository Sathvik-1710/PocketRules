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


def check_loop_tod_parity(vdir: Path, tl_path: Path, vid: str) -> tuple[bool, list[str]]:
    """Ensures lighting ToD at END_REAL-0.5s matches Frame 0 ToD so loop seams never flash color/temp."""
    is_loop_enforced = bool(re.match(r"^(09|[1-9]\d)_", vid))
    look_p = vdir / "look.ts"
    if not look_p.exists():
        return True, []
    ltxt = look_p.read_text(encoding="utf-8")
    m = re.search(r"TOD\s*:[^=]*=\s*(\[[\s\S]*?\]);", ltxt)
    if not m:
        return True, []
    pairs = re.findall(r"\[\s*([0-9.]+)\s*,\s*['\"](day|golden|workshop|indoor)['\"]\s*\]", m.group(1))
    if len(pairs) < 2:
        return True, []
    dur = 60.0
    if tl_path.exists():
        md = re.search(r"END_REAL\s*=\s*([0-9.]+)", tl_path.read_text(encoding="utf-8"))
        if md:
            dur = float(md.group(1))
    t0_tod = pairs[0][1]
    end_tod = t0_tod
    for ts, td in pairs:
        if float(ts) <= max(0.0, dur - 0.5):
            end_tod = td
    if end_tod != t0_tod:
        msg = f"Loop ToD mismatch: Frame 0 uses {t0_tod!r} while END ({dur:.1f}s) finishes in {end_tod!r} — add final [~{max(0, dur-1.5):.1f}, '{t0_tod}'] transition"
        return (not is_loop_enforced), [msg]
    return True, []


def check_roles_and_craft(vdir: Path, root: Path, vid: str) -> tuple[bool, list[str]]:
    """Blocks invalid roleLook() names (silent fallbacks) and catches raw giant-brick / bare-wall craft issues (>= 09_)."""
    is_enforced = bool(re.match(r"^(09|[1-9]\d)_", vid))
    errs: list[str] = []
    cp_path = root / "src" / "engine" / "chars" / "charparts.ts"
    stg_p = vdir / "stage.ts"
    set_p = vdir / "set.tsx"

    if cp_path.exists() and stg_p.exists():
        cptxt = cp_path.read_text(encoding="utf-8")
        rm = re.search(r"export const ROLES:[^=]*=\s*\{([\s\S]*?)\n\};", cptxt)
        valid_roles = set(re.findall(r"^\s*([A-Za-z0-9_]+)\s*:\s*\{who:", rm.group(1), re.M)) if rm else set()
        stxt = stg_p.read_text(encoding="utf-8")
        for called in re.findall(r"roleLook\(\s*['\"]([A-Za-z0-9_]+)['\"]", stxt):
            if valid_roles and called not in valid_roles:
                errs.append(f"Unknown roleLook({called!r}) in stage.ts (not in ROLES: {sorted(valid_roles)})")

    if set_p.exists() and is_enforced:
        set_txt = set_p.read_text(encoding="utf-8")
        if not re.search(r"<(StorefrontFacade|HallInteriorBay|Town|Set)\b", set_txt):
            errs.append("Architectural craft check: use <StorefrontFacade>, <HallInteriorBay>, <Town>, or <Set> instead of bare 1-box slabs")
        if not re.search(r"<(BoltedSidewalkSign|MarbleColumn|BankerLamp|WonderCart|ModernCar|ModernDeliveryTruck)\b", set_txt):
            errs.append("Hero world craft check: include grounded Wonder World props/architecture cleanly")

    return (len(errs) == 0 or not is_enforced), errs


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
    mesh_props = len(re.findall(r"<(mesh|CoinStack|MoneyBag|BalanceScale|BankerLamp|PottedTree|Stanchion|Car|ModernCar|ModernDeliveryTruck|WonderCart|StorefrontFacade|BoltedSidewalkSign|HallInteriorBay|StreetClock|LightShaft|MarbleColumn)\b", set_txt))
    sign_cards = len(re.findall(r"(cardMat|makeSignMat|makeSignTexture|StorefrontFacade|BoltedSidewalkSign|BlueprintBoard|PrintedReceipt|matEnvelope|matDualVaultBoard)\b", set_txt))
    sign_cards += len(re.findall(r"\bprop\s*:\s*['\"](?:envelope|card|bill)['\"]", stg_txt))
    tod_m = re.search(r"TOD\s*:[^=]*=\s*(\[[\s\S]*?\]);", look_txt)
    tod_shifts = len(re.findall(r"\[[^\]]+['\"](?:day|golden|workshop|indoor)['\"][^\]]*\]", tod_m.group(1))) if tod_m else 0
    has_dynamic_look = bool(re.search(r"\bPRESET_AT\b|\bLIGHTS\s*:\s*StoryLightSpec\[\]\s*=\s*\[[^\]]+", look_txt))
    bg_actors = len(re.findall(r"\bbg:\s*true\b", stg_txt))
    live_motion = bool(re.search(r"(\(f\s*\*|\bf\s*/\s*30|Math\.sin|bgWalk|act:\s*['\"]walk)", stg_txt + "\n" + set_txt))

    if not has_town and solid_defs < 8:
        errs.append(f"World too bare: add <Town /> or >=8 architectural zones/solids in solids.ts (found {solid_defs})")
    if mesh_props < 16:
        errs.append(f"Sparse set dressing: need >=16 furniture/prop/lamp/window elements in set.tsx (found {mesh_props})")
    if sign_cards < 1:
        errs.append(f"Low diegetic detail: need >=1 natural diegetic prop/sign (awning, paper prop, or explainer screen) in set.tsx (found {sign_cards})")
    if tod_shifts < 2 and "<pointLight" not in set_txt and not has_dynamic_look:
        errs.append(f"Flat static lighting: need >=2 TOD lighting shifts or practical <pointLight> / PRESET_AT zones (found {tod_shifts})")
    if bg_actors < 3:
        errs.append(f"Lively world failed: need >=3 ambient background actors (bg: true) in stage.ts (found {bg_actors})")
    if not live_motion:
        errs.append("Lively world failed: need continuous background traffic/pedestrians/prop animation driven by frame f")

    stats = {"town": has_town, "props": mesh_props, "signs": sign_cards, "tod_shifts": tod_shifts, "bg_actors": bg_actors}
    return (len(errs) == 0 or not is_new_ep), errs, stats


def check_visual_cadence(vdir: Path, vid: str) -> tuple[bool, list[str], dict]:
    """Action & Angle Cadence Gate (>= 07_): scores hero action, camera angle changes (<= 2.2s), and prop interaction."""
    is_new_ep = bool(re.match(r"^(0[7-9]|[1-9]\d)_", vid))
    takes_p = vdir / "takes.ts"
    stg_p = vdir / "stage.ts"
    set_p = vdir / "set.tsx"
    tl_p = vdir / "timeline.ts"
    errs: list[str] = []
    t_txt = takes_p.read_text(encoding="utf-8") if takes_p.exists() else ""
    stg_txt = stg_p.read_text(encoding="utf-8") if stg_p.exists() else ""
    set_txt = set_p.read_text(encoding="utf-8") if set_p.exists() else ""
    tl_txt = tl_p.read_text(encoding="utf-8") if tl_p.exists() else ""

    n_keys = len(re.findall(r"\bK\(", t_txt))
    n_actions = len(re.findall(r"\[\s*\d+\s*,\s*'[a-zA-Z]+'", stg_txt))
    prop_hits = len(re.findall(r"\b(?:prop\s*:|hold\s*:|basket\s*:|tiltScale|colH|progress=|spin=)", stg_txt + "\n" + t_txt + "\n" + set_txt))
    m_dur = re.search(r"END_REAL\s*=\s*([\d.]+)", tl_txt)
    dur = float(m_dur.group(1)) if m_dur else 60.0
    avg_sec = round(dur / max(n_keys, 1), 2)
    eff_sec = round(dur / max(n_keys + n_actions, 1), 2)

    if eff_sec > 2.2 and avg_sec > 2.2:
        errs.append(f"Visual cadence too slow: {n_keys} camera keys + {n_actions} hero action changes / {dur:.1f}s = {eff_sec}s/event (need <= 2.2s)")
    if prop_hits < 1:
        errs.append("Missing prop interaction: need >=1 physical hero/world prop interaction (held prop, grip, or animated mechanism)")

    stats = {"keys": n_keys, "avg_sec": avg_sec, "actions": n_actions, "eff_sec": eff_sec, "prop_hits": prop_hits}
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
        print(f"PREFLIGHT script: PASS ({stats_s.get('words')}w, ~{stats_s.get('est_sec_198wpm')}s)")

    tl_path = vdir / "timeline.ts"
    if tl_path.exists():
        leaks = check_caption_leaks(tl_path)
        if leaks:
            fails.append(f"Cross-beat caption leaks ({len(leaks)}): {leaks[:3]}")
        else:
            print("PREFLIGHT captions: PASS (0 cross-beat leaks)")

    ok_tod, errs_tod = check_loop_tod_parity(vdir, tl_path, args.video)
    if errs_tod:
        if ok_tod:
            print(f"WARN (legacy): {errs_tod}")
        else:
            fails.extend(errs_tod)
    else:
        print("PREFLIGHT loop_tod: PASS")

    ok_rc, errs_rc = check_roles_and_craft(vdir, root, args.video)
    if errs_rc:
        if ok_rc:
            print(f"WARN (legacy): {errs_rc}")
        else:
            fails.extend(errs_rc)
    else:
        print("PREFLIGHT roles_and_craft: PASS")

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
        print(f"PREFLIGHT visual_cadence: PASS (keys={stats_c['keys']} cam_avg={stats_c['avg_sec']}s actions={stats_c['actions']} cadence={stats_c['eff_sec']}s prop_hits={stats_c['prop_hits']})")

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
