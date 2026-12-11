"""v7.2b Reference-Grounded Master Fix & Hard Non-Regression Suite (`tests/test_v72_polish.py`).

Supports staged workflow:
  python test_v72_polish.py --preview4   -> Clear set caches, synthesize audio, render 4 key proof frames
                                            into `v72b_preview4.png` + print color/clip/sync diagnostics.
  python test_v72_polish.py              -> Run Gate 1 check + full 144-frame live VoiceStudio build + Gate 3
                                            + strict v7.2b assertions -> `v72b_blocking_proof.png` & `final_short.mp4`.
"""
from __future__ import annotations

import argparse
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
import time
import urllib.request
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw, ImageFont

TESTS_DIR = os.path.dirname(os.path.abspath(__file__))
V7_ROOT = os.path.dirname(TESTS_DIR)
TOOLS_DIR = os.path.join(V7_ROOT, "tools")
CACHE_DIR = os.path.join(V7_ROOT, "sets", "cache")
POLISH_EP_DIR = os.path.join(V7_ROOT, "episodes", "_v72b_master")
RUN_PS1 = os.path.join(V7_ROOT, "run_v7.ps1")
OUT_PREVIEW4 = os.path.join(TESTS_DIR, "v72b_preview4.png")
OUT_PROOF = os.path.join(TESTS_DIR, "v72b_blocking_proof.png")
BLENDER_EXE = r"C:\Program Files\Blender Foundation\Blender 5.3\blender.exe"
VOICESTUDIO_HEALTH = "http://localhost:3900/health"


def _find_ffmpeg() -> str:
    found = shutil.which("ffmpeg")
    if found:
        return found
    return (
        r"C:\Users\sathv\AppData\Local\Microsoft\WinGet\Packages\Gyan.FFmpeg_Microsoft.Winget.Source_8wekyb3d8bbwe"
        r"\ffmpeg-8.1-full_build\bin\ffmpeg.exe"
    )


def _probe_voicestudio() -> bool:
    try:
        with urllib.request.urlopen(VOICESTUDIO_HEALTH, timeout=2.5) as resp:
            return 200 <= resp.status < 300
    except Exception:
        return False


def _clear_set_cache() -> int:
    removed = 0
    if os.path.isdir(CACHE_DIR):
        for fn in os.listdir(CACHE_DIR):
            if fn.endswith(".blend"):
                os.remove(os.path.join(CACHE_DIR, fn))
                removed += 1
    return removed


def _create_v72b_episode(ep_dir: Path) -> None:
    if ep_dir.exists():
        shutil.rmtree(ep_dir)
    ep_dir.mkdir(parents=True, exist_ok=True)

    ep = {
        "episode_id": "ep_v72b_master",
        "title": "Why Paying Fifty Dollars For Eighteen Seconds Was A Bargain",
        "format": "short",
        "topic_slug": "v72b-master-lockpick-bargain",
        "mood": "warm_day",
        "bgm_cue": "sneaky",
        "voices": {
            "narrator": "The Documentarian",
            "character_a": "The Neighbor",
            "character_b": "The Storyteller",
        },
        "cast": [
            {"id": "buyer", "role": "everyday_man", "overrides": {}},
            {"id": "clerk", "role": "woman_casual", "overrides": {}},
        ],
        "world_dressing": {
            "store_counter": {
                "mood": "warm_day",
                "shelf_style": "grocery",
                "weather_fx": "none",
                "hero_props": [
                    # Bills sit cleanly on tabletop center between Marcus & Clerk after slam; ticket tucked far right clear of Clerk's chin
                    {"id": "cash_wad", "kind": "cash_stack", "anchor": "PROP_HERO", "params": {"offset": [0.0, 0.0, 0.025]}},
                    {"id": "pass_ticket", "kind": "ticket", "anchor": "PROP_HERO", "params": {"offset": [0.95, 0.05, 0.015]}},
                ],
            },
            "cutaway_studio": {
                "mood": "dramatic_reveal",
                "shelf_style": "office",
                "weather_fx": "none",
                "hero_props": [
                    {
                        "id": "lock_receipt",
                        "kind": "receipt_card",
                        "anchor": "PROP_HERO",
                        "params": {
                            "title": "LOCK & KEY SERVICES",
                            "lines": [["Service Callout", "$0.00"], ["18-Sec Lock Pick", "$50.00"], ["Drilled Cylinder", "$0.00"]],
                            "total": "$50.00",
                            "accent_color": "#1b4d89",
                        },
                    }
                ],
            },
        },
        "beats": [
            {"id": "b1", "type": "hook", "summary": "Marcus slams green $50 cash onto wooden counter on 'slaps' while clerk reacts."},
            {"id": "b2", "type": "contrast", "summary": "Clerk questions why he happily paid $50 for eighteen seconds."},
            {"id": "b3", "type": "fakehead", "summary": "Receipt breakdown looks bizarre until itemized lines reveal the twist."},
            {"id": "b4", "type": "pivot", "summary": "Turns out zero went to hardware and fifty went to spotless speed."},
            {"id": "b5", "type": "proof", "summary": "Drilling the core would have cost $220 for a new cylinder."},
            {"id": "b6", "type": "payoff", "summary": "Masters charge for disasters prevented, not slow hours spent."},
            {"id": "b7", "type": "loop_bridge", "summary": "Seamless grammatical return into opening word."},
        ],
        "lines": [
            {
                "id": "l01", "beat": "hook", "speaker": "narrator", "is_dialogue": False,
                "text": "Marcus slaps crisp green fifty-dollar bills onto the scarred walnut hardware counter while the stunned clerk standing across from him freezes completely still beside the warm register.",
                "pause_after_s": 0.35, "sfx_cue": "cash_slap_wood",
            },
            {
                "id": "l02", "beat": "contrast", "speaker": "clerk", "is_dialogue": True,
                "text": "Wait—you just slapped down fifty full dollars for eighteen quick seconds?",
                "pause_after_s": 0.4, "sfx_cue": "brass_bell",
            },
            {
                "id": "l03", "beat": "fakehead", "speaker": "narrator", "is_dialogue": False,
                "text": "Right across the polished counter sat the freshly stamped Lock and Key Services invoice showing service callout at zero dollars, drilled cylinder at zero dollars, and one clean eighteen-second pick at fifty.",
                "pause_after_s": 0.35, "sfx_cue": "paper_slide",
            },
            {
                "id": "l04", "beat": "pivot", "speaker": "narrator", "is_dialogue": False,
                "text": "Turns out that fifty-dollar invoice paid strictly for quiet skill preserving every original brass pin intact without tearing into the wooden frame.",
                "pause_after_s": 0.4, "sfx_cue": "brass_bell",
            },
            {
                "id": "l05", "beat": "proof", "speaker": "narrator", "is_dialogue": False,
                "text": "Drilling through the hardened deadbolt meant buying a two hundred twenty dollar custom replacement lockset plus ruined mahogany doorway woodwork.",
                "pause_after_s": 0.3, "sfx_cue": "coin_drop",
            },
            {
                "id": "l06", "beat": "payoff", "speaker": "narrator", "is_dialogue": False,
                "text": "Inexperienced amateurs always bill you for slow sweating hours while true seasoned craftspeople earn every cent purely for expensive disasters they silently help you prevent.",
                "pause_after_s": 0.3, "sfx_cue": "",
            },
            {
                "id": "l07", "beat": "loop_bridge", "speaker": "narrator", "is_dialogue": False,
                "text": "And spotting that hidden invoice value on sight is the reason",
                "pause_after_s": 0.2, "sfx_cue": "",
            },
        ],
        "shots": [
            {
                "id": "s01", "set": "store_counter", "cam_type": "ESTABLISH", "duration_s": 2.0,
                "move": "push_in",
                "actors": ["buyer", "clerk"],
                "action_note": "Marcus (left, 3/4 right) slams $50 bills forward onto walnut counter on 'slaps' while clerk watches.",
                "expr_map": {"buyer": "proud", "clerk": "surprised"},
                "actions": [
                    {
                        "actor": "buyer",
                        "type": "slam_on_surface",
                        "target_prop": "cash_wad",
                        "sync_word": "slaps",
                        "start_pct": 0.0,
                        "end_pct": 0.70,
                        "params": {"side": "R"},
                    }
                ],
                "line_ids": ["l01", "l02"],
            },
            {
                "id": "s02", "set": "cutaway_studio", "cam_type": "MACRO_INSERT", "duration_s": 2.0,
                "move": "snap_zoom",
                "actors": [],
                "action_note": "Macro snap_zoom punches onto exact Lock & Key Services $50.00 itemized receipt.",
                "expr_map": {},
                "actions": [],
                "macro_prop": {
                    "kind": "receipt",
                    "title": "LOCK & KEY SERVICES",
                    "lines": [["Service Callout", "$0.00"], ["18-Sec Lock Pick", "$50.00"], ["Drilled Cylinder", "$0.00"]],
                    "total": "$50.00",
                    "accent_color": "#1b4d89",
                },
                "line_ids": ["l03", "l04"],
            },
            {
                "id": "s03", "set": "store_counter", "cam_type": "CLOSEUP_REACT", "duration_s": 2.0,
                "move": "whip_pan",
                "actors": ["clerk", "buyer"],
                "action_note": "Whip-pan lands on clerk close-up reaction looking left toward Marcus & bills.",
                "expr_map": {"clerk": "surprised", "buyer": "smirk"},
                "actions": [
                    {"actor": "buyer", "type": "point_at", "target_prop": "cash_wad", "start_pct": 0.0, "end_pct": 0.95},
                    {"actor": "clerk", "type": "double_take", "start_pct": 0.15, "end_pct": 0.90},
                ],
                "line_ids": ["l05", "l06", "l07"],
            },
        ],
        "pinned_comment_dilemma": "Would you happily pay $50 for an 18-second pick, or complain about the time?",
    }
    (ep_dir / "episode.json").write_text(json.dumps(ep, indent=2), encoding="utf-8")


def _measure_look_metrics(img_paths: list[Path]) -> dict[str, float]:
    sats = []
    lums = []
    for p in img_paths:
        arr = np.asarray(Image.open(p).convert("RGB"), dtype=np.float32) / 255.0
        h = arr.shape[0]
        top = arr[:int(h * 0.62)]
        bot = arr[int(h * 0.78):]
        region = np.concatenate([top, bot], axis=0)
        mx = region.max(axis=2)
        mn = region.min(axis=2)
        sat = np.divide(mx - mn, mx, out=np.zeros_like(mx), where=mx > 1e-6)
        lum = (0.2126 * region[..., 0] + 0.7152 * region[..., 1] + 0.0722 * region[..., 2]) * 255.0
        sats.append(float(sat.mean() * 100.0))
        lums.append(lum.ravel())
    all_lum = np.concatenate(lums)
    return {
        "sat_mean_pct": round(float(np.mean(sats)), 2),
        "lum_p01": round(float(np.percentile(all_lum, 1)), 2),
        "lum_p95": round(float(np.percentile(all_lum, 95)), 2),
        "lum_std": round(float(np.std(all_lum)), 2),
    }


def _make_2x2_sheet(img_paths: list[Path], labels: list[str], out_png: Path) -> None:
    cw, ch = 540, 960
    pad, hdr = 18, 46
    sheet = Image.new("RGB", (2 * cw + 3 * pad, 2 * (ch + hdr) + 3 * pad), (18, 20, 26))
    draw = ImageDraw.Draw(sheet)
    try:
        font = ImageFont.truetype(r"C:\Windows\Fonts\segoeuib.ttf", 19)
    except Exception:
        font = ImageFont.load_default()
    for idx, (sp, lbl) in enumerate(zip(img_paths, labels)):
        r, c = divmod(idx, 2)
        x0 = pad + c * (cw + pad)
        y0 = pad + r * (ch + hdr + pad)
        im = Image.open(sp).convert("RGB").resize((cw, ch), Image.Resampling.LANCZOS)
        sheet.paste(im, (x0, y0))
        draw.rectangle([x0, y0 + ch, x0 + cw, y0 + ch + hdr], fill=(34, 38, 48))
        draw.rectangle([x0, y0, x0 + cw - 1, y0 + ch + hdr - 1], outline=(82, 92, 114), width=2)
        draw.text((x0 + 12, y0 + ch + 11), lbl, fill=(244, 246, 250), font=font)
    sheet.save(str(out_png))


def _check_sync_alignment(ep_dir: Path, build_rep: dict) -> None:
    words = json.loads((ep_dir / "audio" / "words.json").read_text(encoding="utf-8"))
    slaps = [w for w in words if re.sub(r"[^a-z0-9']+", "", str(w.get("w") or "").lower()) == "slaps"]
    assert slaps, "Word 'slaps' missing in words.json!"
    t_slaps = float(slaps[0]["s"])
    sync_evs = build_rep.get("sync_events") or []
    assert sync_evs, f"No sync_events recorded in _build_report.json: {build_rep}"
    ev = sync_evs[0]
    impact_frame = int(ev["impact_frame"])
    impact_t = (impact_frame - 1) / 24.0
    frame_diff = abs(impact_t - t_slaps) * 24.0
    assert frame_diff <= 1.0 + 1e-6, (
        f"sync_word 'slaps' frame drift too large: word={t_slaps:.4f}s vs impact_frame={impact_frame} ({impact_t:.4f}s, {frame_diff:.2f} frames)"
    )
    print(f"[PASS] sync_word='slaps' t={t_slaps:.3f}s -> impact_frame={impact_frame} (delta={frame_diff:.2f} frames <= 1.0)")


def run_preview4(reuse_audio: bool = False) -> None:
    cleared = _clear_set_cache()
    print(f"[INFO] Cleared {cleared} cached .blend set(s) in {CACHE_DIR}")
    ep_dir = Path(POLISH_EP_DIR)
    saved_audio = None
    if reuse_audio and (ep_dir / "audio" / "vo_master.wav").is_file() and (ep_dir / "audio" / "words.json").is_file():
        import tempfile as _tf
        saved_audio = Path(_tf.mkdtemp(prefix="v72b_aud_"))
        shutil.copytree(ep_dir / "audio", saved_audio / "audio")
    _create_v72b_episode(ep_dir)
    if saved_audio is not None:
        shutil.copytree(saved_audio / "audio", ep_dir / "audio")
        shutil.rmtree(saved_audio, ignore_errors=True)

    voicestudio_live = _probe_voicestudio()
    print(f"[INFO] VoiceStudio={'LIVE' if voicestudio_live else 'OFFLINE (--mock)'}")

    # 1. Gate 1
    subprocess.run([sys.executable, os.path.join(TOOLS_DIR, "01_check_script.py"), str(ep_dir / "episode.json")], check=True)
    # 2. Audio build (unless reusing fresh live audio)
    if not (reuse_audio and (ep_dir / "audio" / "vo_master.wav").is_file()):
        aud_cmd = [sys.executable, os.path.join(TOOLS_DIR, "02_build_audio.py"), str(ep_dir / "episode.json")]
        if not voicestudio_live:
            aud_cmd.append("--mock")
        subprocess.run(aud_cmd, check=True)

    # Determine exact 'slaps' frame + key proof frames
    words = json.loads((ep_dir / "audio" / "words.json").read_text(encoding="utf-8"))
    slaps = [w for w in words if re.sub(r"[^a-z0-9']+", "", str(w.get("w") or "").lower()) == "slaps"]
    f_slap = max(5, min(46, int(round(float(slaps[0]["s"]) * 24.0)) + 1)) if slaps else 10
    key_frames = [f_slap, 26, 70, 128]
    p4_dir = ep_dir / "preview4_frames"
    if p4_dir.exists():
        shutil.rmtree(p4_dir)

    t0 = time.perf_counter()
    subprocess.run(
        [
            BLENDER_EXE, "-b", "--factory-startup", "--python-exit-code", "1",
            "-P", os.path.join(TOOLS_DIR, "build_episode_v7.py"), "--",
            str(ep_dir), "--format", "short", "--backend", "local_eevee",
            "--max-frames", "144",
            "--frames", ",".join(str(x) for x in key_frames),
            "--out-dir", str(p4_dir),
        ],
        check=True,
    )
    elapsed = time.perf_counter() - t0
    build_rep = json.loads((ep_dir / "_build_report.json").read_text(encoding="utf-8"))
    _check_sync_alignment(ep_dir, build_rep)

    imgs = [p4_dir / f"frame_{f:04d}.png" for f in key_frames]
    labels = [
        f"f={f_slap} | Shot 1: slam on 'slaps' + 3/4 cross-counter",
        "f=26 | Shot 1: bills settled on wood + faces readable",
        "f=70 | Shot 2: MACRO_INSERT snap_zoom + vibrant blue",
        "f=128 | Shot 3: CLOSEUP_REACT clean chin + rim pop",
    ]
    _make_2x2_sheet(imgs, labels, Path(OUT_PREVIEW4))
    metrics = _measure_look_metrics(imgs)
    print(f"[PASS] Preview4 ({elapsed:.1f}s): metrics={metrics} | look={build_rep['view_settings']} -> {OUT_PREVIEW4}")


def run_full() -> None:
    # 1. Re-verify Gate 1 unit suite
    subprocess.run([sys.executable, os.path.join(TESTS_DIR, "test_phase1_script_gate.py")], check=True)

    cleared = _clear_set_cache()
    print(f"[INFO] Cleared {cleared} cached .blend set(s) in {CACHE_DIR}")
    ep_dir = Path(POLISH_EP_DIR)
    _create_v72b_episode(ep_dir)

    voicestudio_live = _probe_voicestudio()
    print(f"[INFO] VoiceStudio={'LIVE' if voicestudio_live else 'OFFLINE (--mock)'}")

    t0 = time.perf_counter()
    cmd = [
        "powershell", "-ExecutionPolicy", "Bypass", "-File", RUN_PS1,
        "-EpisodeDir", str(ep_dir),
        "-Format", "short",
        "-Backend", "local_eevee",
        "-SkipPreviewConfirm",
        "-MaxFrames", "144",
    ]
    if not voicestudio_live:
        cmd.append("-MockAudio")

    proc = subprocess.run(cmd, capture_output=True, text=True, check=False)
    elapsed = time.perf_counter() - t0
    if proc.returncode != 0:
        print(proc.stdout)
        print(proc.stderr)
        raise RuntimeError(f"v7.2b pipeline failed with rc={proc.returncode}")

    build_rep = json.loads((ep_dir / "_build_report.json").read_text(encoding="utf-8"))
    for sn, crep in build_rep["clip_reports"].items():
        assert crep.get("intersections") == 0, f"Clipping in {sn}: {crep}"
    assert build_rep["view_settings"].get("view_transform") == "AgX", build_rep["view_settings"]
    assert build_rep["view_settings"].get("look") == "AgX - Medium High Contrast", build_rep["view_settings"]
    assert len(build_rep.get("impact_shakes") or []) >= 1, "Missing impact_shake frames"
    _check_sync_alignment(ep_dir, build_rep)

    asm_rep = json.loads((ep_dir / "_assembly_report.json").read_text(encoding="utf-8"))
    assert asm_rep["gate3_status"] == "PASS", f"Gate 3 FAIL: {asm_rep}"
    assert asm_rep["av_diff_s"] == 0.0, f"Unexpected av_diff_s: {asm_rep['av_diff_s']}"
    assert -15.0 <= asm_rep["integrated_lufs"] <= -13.0, f"LUFS out of range: {asm_rep['integrated_lufs']}"
    assert asm_rep["freeze_events_gt_2_5s"] == [], f"Freeze detected: {asm_rep['freeze_events_gt_2_5s']}"
    assert asm_rep["sfx_count"] >= 6, f"Expected sfx_count >= 6, got {asm_rep['sfx_count']}"

    mp4_path = ep_dir / "final_short.mp4"
    assert mp4_path.is_file()

    ffmpeg_bin = _find_ffmpeg()
    with tempfile.TemporaryDirectory(prefix="v72b_snap_") as td:
        words = json.loads((ep_dir / "audio" / "words.json").read_text(encoding="utf-8"))
        slaps = [w for w in words if re.sub(r"[^a-z0-9']+", "", str(w.get("w") or "").lower()) == "slaps"]
        t_slap = float(slaps[0]["s"]) if slaps else 0.38
        ts_points = [t_slap, 1.15, 2.90, 5.45]
        snaps: list[Path] = []
        for idx, t_s in enumerate(ts_points):
            sp = Path(td) / f"snap_{idx + 1}.png"
            subprocess.run(
                [ffmpeg_bin, "-v", "error", "-y", "-ss", f"{t_s:.2f}", "-i", str(mp4_path), "-vframes", "1", str(sp)],
                check=True,
            )
            snaps.append(sp)

        metrics = _measure_look_metrics(snaps)
        assert 42.0 <= metrics["sat_mean_pct"] <= 65.0, f"Saturation outside Rick range [42, 65]: {metrics}"
        assert 189.0 <= metrics["lum_p95"] <= 245.0, f"lum_p95 outside [189, 245]: {metrics}"
        assert metrics["lum_std"] >= 52.0, f"lum_std < 52.0: {metrics}"

        labels = [
            f"t={t_slap:.2f}s | Shot 1: slam on 'slaps' + 3/4 cross-counter",
            "t=1.15s | Shot 1: bills on counter + both faces clear",
            "t=2.90s | Shot 2: MACRO_INSERT snap_zoom + $50 receipt",
            "t=5.45s | Shot 3: CLOSEUP_REACT gaze + whip_pan settle",
        ]
        _make_2x2_sheet(snaps, labels, Path(OUT_PROOF))

    print(
        f"[PASS] v7.2b Master Suite ({elapsed:.1f}s) | VoiceStudio={'LIVE' if voicestudio_live else 'OFFLINE'} | "
        f"Look={build_rep['view_settings']['look']} | Shakes={build_rep['impact_shakes']} | "
        f"LUFS={asm_rep['integrated_lufs']} | av_diff={asm_rep['av_diff_s']}s | SFX={asm_rep['sfx_count']} | "
        f"Measured={metrics}"
    )
    print(f"[PASS] Blocking proof sheet -> {OUT_PROOF}")


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--preview4", action="store_true", help="Render fast 4-frame visual check before full 144f run")
    ap.add_argument("--reuse-audio", action="store_true", help="Reuse cached live audio during preview4 iterations")
    a = ap.parse_args()
    if a.preview4:
        run_preview4(reuse_audio=a.reuse_audio)
    else:
        run_full()
