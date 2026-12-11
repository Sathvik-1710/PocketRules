"""Phase 5 End-to-End Factory Verification Suite (`run_v7.ps1` -> `final_short.mp4` & `cloud_bundle.zip`)."""
from __future__ import annotations

import copy
import json
import os
import shutil
import subprocess
import sys
import tempfile
import time
import zipfile
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

TESTS_DIR = os.path.dirname(os.path.abspath(__file__))
V7_ROOT = os.path.dirname(TESTS_DIR)
TOOLS_DIR = os.path.join(V7_ROOT, "tools")
E2E_EP_DIR = os.path.join(V7_ROOT, "episodes", "_e2e_smoke")
BLENDER_EXE = r"C:\Program Files\Blender Foundation\Blender 5.3\blender.exe"
OUT_E2E_PROOF = os.path.join(TESTS_DIR, "phase5_e2e_proof.png")


def _find_ffmpeg() -> str:
    found = shutil.which("ffmpeg")
    if found:
        return found
    return (
        r"C:\Users\sathv\AppData\Local\Microsoft\WinGet\Packages\Gyan.FFmpeg_Microsoft.Winget.Source_8wekyb3d8bbwe"
        r"\ffmpeg-8.1-full_build\bin\ffmpeg.exe"
    )


def _create_e2e_episode(ep_dir: Path) -> None:
    """Create a complete viral-structured short episode exercising shelves, hand_over, slam, cascade, and macro receipt."""
    if ep_dir.exists():
        shutil.rmtree(ep_dir)
    ep_dir.mkdir(parents=True, exist_ok=True)

    # Full 168-word short script passing Gate 1 cleanly, with 1 dialogue speaker (`clerk`) and narrator VO
    ep = {
        "episode_id": "ep_e2e_smoke",
        "title": "Why An Unsealed Locksmith Invoice Earned Triple Profit",
        "format": "short",
        "topic_slug": "unsealed-invoice-audit-smoke",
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
                    {"id": "cash_wad", "kind": "cash_stack", "anchor": "PROP_HERO", "params": {"offset": [-0.15, 0.0, 0.25]}},
                    {"id": "pass_ticket", "kind": "ticket", "anchor": "PROP_HERO", "params": {"offset": [0.16, 0.0, 0.14]}},
                    {"id": "payout_coins", "kind": "gold_coins", "anchor": "PROP_HERO", "params": {"count": 5}},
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
                            "lines": [["Service Callout", "$0.00"], ["18-Sec Lock Pick", "$50.00"]],
                            "total": "$50.00",
                            "accent_color": "#1b4d89",
                        },
                    }
                ],
            },
        },
        "beats": [
            {"id": "b1", "type": "hook", "summary": "Marcus slams $50 cash onto counter over an unsigned invoice."},
            {"id": "b2", "type": "contrast", "summary": "Clerk expects a discount fight over the quick repair."},
            {"id": "b3", "type": "rehook", "summary": "Clerk hands back the itemized slip expecting a signature dispute."},
            {"id": "b4", "type": "fakehead", "summary": "Shoppers think Marcus tipped triple by mistake."},
            {"id": "b5", "type": "pivot", "summary": "Turns out the $50 bought years of training instead of eighteen seconds."},
            {"id": "b6", "type": "proof", "summary": "Macro $50 invoice proves zero hardware replacement cost."},
            {"id": "b7", "type": "payoff", "summary": "Speed lowers friction only when expertise eliminates risk."},
            {"id": "b8", "type": "loop_bridge", "summary": "Flows cleanly back to word 1."},
        ],
        "lines": [
            {"id": "l01", "beat": "hook", "speaker": "narrator", "is_dialogue": False,
             "text": "Marcus slaps crisp green fifty-dollar bills onto the scarred hardware shop counter while every customer standing behind him freezes in complete disbelief.",
             "pause_after_s": 0.4, "sfx_cue": "cash_slap_wood"},
            {"id": "l02", "beat": "contrast", "speaker": "narrator", "is_dialogue": False,
             "text": "The quick emergency repair had taken less than eighteen seconds from start to finish with zero replaced cylinders and zero damaged paint left anywhere on the lock.",
             "pause_after_s": 0.3, "sfx_cue": "brass_bell"},
            {"id": "l03", "beat": "rehook", "speaker": "clerk", "is_dialogue": True,
             "text": "Wait—why are you happily paying fifty full dollars for just eighteen seconds of simple picking?",
             "pause_after_s": 0.45, "sfx_cue": "paper_slide"},
            {"id": "l04", "beat": "fakehead", "speaker": "narrator", "is_dialogue": False,
             "text": "Standing right beside the brass register it looks like the fastest polite overpayment in neighborhood service history today as customers stare silently.",
             "pause_after_s": 0.35, "sfx_cue": ""},
            {"id": "l05", "beat": "pivot", "speaker": "narrator", "is_dialogue": False,
             "text": "Turns out Marcus never paid fifty hard-earned bucks for eighteen brief seconds of casual hand motion on brass.",
             "pause_after_s": 0.45, "sfx_cue": "brass_bell"},
            {"id": "l06", "beat": "proof", "speaker": "narrator", "is_dialogue": False,
             "text": "Drilling the lock meant a two hundred twenty dollar custom cylinder replacement whereas silent mastery kept the original security door completely spotless today.",
             "pause_after_s": 0.35, "sfx_cue": "coin_drop"},
            {"id": "l07", "beat": "payoff", "speaker": "narrator", "is_dialogue": False,
             "text": "You always pay nervous amateurs for slow hours spent sweating while seasoned masters earn every dollar purely for the costly damage they prevent.",
             "pause_after_s": 0.3, "sfx_cue": ""},
            {"id": "l08", "beat": "loop_bridge", "speaker": "narrator", "is_dialogue": False,
             "text": "And understanding that hidden invoice math is literally the exact reason",
             "pause_after_s": 0.2, "sfx_cue": ""},
        ],
        "shots": [
            {
                "id": "s01", "set": "store_counter", "cam_type": "MEDIUM_2SHOT", "duration_s": 3.0,
                "actors": ["buyer", "clerk"],
                "action_note": "Marcus slams green cash stack onto wooden counter.",
                "expr_map": {"buyer": "proud", "clerk": "surprised"},
                "actions": [{"actor": "buyer", "type": "slam_on_surface", "target_prop": "cash_wad", "start_pct": 0.0, "end_pct": 0.85, "params": {"side": "R"}}],
                "line_ids": ["l01"],
            },
            {
                "id": "s02", "set": "store_counter", "cam_type": "MEDIUM_2SHOT", "duration_s": 3.0,
                "actors": ["buyer", "clerk"],
                "action_note": "Marcus passes itemized ticket across counter to clerk.",
                "expr_map": {"buyer": "smirk", "clerk": "worried"},
                "actions": [{"actor": "buyer", "type": "hand_over", "target_actor": "clerk", "target_prop": "pass_ticket", "start_pct": 0.05, "end_pct": 0.90}],
                "line_ids": ["l02", "l03"],
            },
            {
                "id": "s03", "set": "cutaway_studio", "cam_type": "MACRO_INSERT", "duration_s": 2.8,
                "actors": [],
                "action_note": "Macro closeup reveals crisp $50 Lock & Key receipt.",
                "expr_map": {},
                "actions": [],
                "macro_prop": {
                    "kind": "receipt",
                    "title": "LOCK & KEY SERVICES",
                    "lines": [["Service Callout", "$0.00"], ["18-Sec Lock Pick", "$50.00"], ["Drilled Cylinder", "$0.00"]],
                    "total": "$50.00",
                    "accent_color": "#1b4d89",
                },
                "line_ids": ["l05", "l06"],
            },
            {
                "id": "s04", "set": "store_counter", "cam_type": "MEDIUM_2SHOT", "duration_s": 3.2,
                "actors": ["buyer", "clerk"],
                "action_note": "Gold coins cascade across counter while clerk does surprised double_take.",
                "expr_map": {"buyer": "happy", "clerk": "surprised"},
                "actions": [
                    {"actor": "buyer", "type": "cascade", "target_prop": "payout_coins", "start_pct": 0.05, "end_pct": 0.85},
                    {"actor": "clerk", "type": "double_take", "start_pct": 0.25, "end_pct": 0.95},
                ],
                "line_ids": ["l07", "l08"],
            },
        ],
        "pinned_comment_dilemma": "Would you tip extra when an expert solves a mess in 18 seconds, or feel overcharged?",
    }
    (ep_dir / "episode.json").write_text(json.dumps(ep, indent=2), encoding="utf-8")


def _extract_2x2_from_mp4(mp4_path: Path, out_png: Path) -> None:
    ffmpeg_bin = _find_ffmpeg()
    with tempfile.TemporaryDirectory(prefix="v7_e2e_snap_") as td:
        ts_points = [0.55, 1.45, 2.50, 3.55]
        snaps = []
        for idx, t_s in enumerate(ts_points):
            sp = Path(td) / f"snap_{idx + 1}.png"
            subprocess.run(
                [ffmpeg_bin, "-v", "error", "-y", "-ss", f"{t_s:.2f}", "-i", str(mp4_path), "-vframes", "1", str(sp)],
                check=True,
            )
            snaps.append(sp)

        cw, ch = 540, 960
        pad, hdr = 18, 46
        sheet = Image.new("RGB", (2 * cw + 3 * pad, 2 * (ch + hdr) + 3 * pad), (20, 22, 28))
        draw = ImageDraw.Draw(sheet)
        try:
            font = ImageFont.truetype(r"C:\Windows\Fonts\segoeuib.ttf", 20)
        except Exception:
            font = ImageFont.load_default()

        titles = [
            "t=0.55s | Shot 1: slam + shelves + captions",
            "t=1.45s | Shot 2: hand_over + dialogue lip-sync",
            "t=2.50s | Shot 3: cutaway_studio MACRO $50 receipt",
            "t=3.55s | Shot 4: cascade coins + double_take",
        ]
        for idx, (sp, lbl) in enumerate(zip(snaps, titles)):
            r, c = divmod(idx, 2)
            x0 = pad + c * (cw + pad)
            y0 = pad + r * (ch + hdr + pad)
            im = Image.open(sp).convert("RGB").resize((cw, ch), Image.Resampling.LANCZOS)
            sheet.paste(im, (x0, y0))
            draw.rectangle([x0, y0 + ch, x0 + cw, y0 + ch + hdr], fill=(36, 40, 50))
            draw.rectangle([x0, y0, x0 + cw - 1, y0 + ch + hdr - 1], outline=(82, 90, 110), width=2)
            draw.text((x0 + 12, y0 + ch + 11), lbl, fill=(242, 244, 248), font=font)
        sheet.save(str(out_png))


def test_gate1_world_dressing_rejections() -> None:
    import importlib
    sys.path.insert(0, TOOLS_DIR)
    chk = importlib.import_module("01_check_script")
    ep = json.loads((Path(E2E_EP_DIR) / "episode.json").read_text(encoding="utf-8"))

    bad_wd = copy.deepcopy(ep)
    bad_wd["world_dressing"] = {"store_counter": {"hero_props": [{"id": "only_one", "kind": "ticket"}]}}
    errs, _, _ = chk.validate_episode(bad_wd, published_path=None)
    assert any("WORLD DRESSING" in e for e in errs), errs

    bad_dead = copy.deepcopy(ep)
    bad_dead["shots"][0]["actions"] = []
    bad_dead["shots"][0]["expr_map"] = {}
    errs, _, _ = chk.validate_episode(bad_dead, published_path=None)
    assert any("DEAD SHOT" in e for e in errs), errs
    print("[PASS] Upgraded Gate 1 rejects <2 hero_props and dead shots.", flush=True)


def main() -> None:
    ep_dir = Path(E2E_EP_DIR)
    _create_e2e_episode(ep_dir)
    test_gate1_world_dressing_rejections()

    # Clear store_counter cache once so Task 5.0 back-wall stocked shelf bakes into fresh cache
    stale_cache = Path(V7_ROOT) / "sets" / "cache" / "store_counter_warm_day.blend"
    if stale_cache.is_file():
        stale_cache.unlink()

    ps1 = os.path.join(V7_ROOT, "run_v7.ps1")
    t0 = time.perf_counter()
    res = subprocess.run(
        [
            "powershell.exe", "-NoProfile", "-ExecutionPolicy", "Bypass", "-File", ps1,
            "-EpisodeDir", str(ep_dir),
            "-Format", "short",
            "-Backend", "local_eevee",
            "-MockAudio",
            "-SkipPreviewConfirm",
            "-MaxFrames", "96",
        ],
        capture_output=True, text=True, check=False,
    )
    dt_e2e = time.perf_counter() - t0
    assert res.returncode == 0, f"run_v7.ps1 failed (rc={res.returncode}):\n{res.stdout}\n{res.stderr}"

    # Verify all artifacts & Gate outputs
    spans = json.loads((ep_dir / "audio" / "dialogue_spans.json").read_text(encoding="utf-8"))
    assert "narrator" not in spans and "clerk" in spans, f"Unexpected dialogue_spans: {spans}"
    assert (ep_dir / "preview_sheet.png").is_file() and (ep_dir / "preview_sheet.png").stat().st_size > 50000

    frames = sorted((ep_dir / "frames").glob("frame_*.png"))
    assert len(frames) == 96, f"Expected 96 rendered frames, got {len(frames)}"
    assert all(fp.stat().st_size > 20480 for fp in frames), "Some frame <= 20 KB"

    report = json.loads((ep_dir / "_assembly_report.json").read_text(encoding="utf-8"))
    assert report["gate3_status"] == "PASS", f"Gate 3 failed: {report}"
    assert report["resolution"] == "1080x1920"
    assert report["freeze_events_gt_2_5s"] == []

    final_mp4 = ep_dir / "final_short.mp4"
    assert final_mp4.is_file() and final_mp4.stat().st_size > 100000
    _extract_2x2_from_mp4(final_mp4, Path(OUT_E2E_PROOF))
    assert os.path.isfile(OUT_E2E_PROOF) and os.path.getsize(OUT_E2E_PROOF) > 50000
    print(f"[PASS] run_v7.ps1 short E2E succeeded in {dt_e2e:.1f}s -> {final_mp4}", flush=True)
    print(f"[GATE 3 REPORT] {json.dumps(report)}", flush=True)

    # Verify 16:9 cloud_cycles bundle export
    build_ep_py = os.path.join(TOOLS_DIR, "build_episode_v7.py")
    res_c = subprocess.run(
        [
            BLENDER_EXE, "-b", "--factory-startup", "-P", build_ep_py, "--",
            str(ep_dir), "--format", "long", "--backend", "cloud_cycles", "--max-frames", "96",
        ],
        capture_output=True, text=True, check=False,
    )
    assert res_c.returncode == 0, f"cloud_cycles build failed:\n{res_c.stdout}\n{res_c.stderr}"
    bundle_zip = ep_dir / "cloud_bundle.zip"
    assert bundle_zip.is_file() and bundle_zip.stat().st_size > 50000
    with zipfile.ZipFile(bundle_zip, "r") as zf:
        names = set(zf.namelist())
        assert {"scene.blend", "render_cloud.py", "episode.json", "bundle_manifest.json", "core/render_profile.py"}.issubset(names), names
        manifest = json.loads(zf.read("bundle_manifest.json").decode("utf-8"))
        assert manifest.get("format") == "long"
    print(f"[PASS] 16:9 cloud_cycles bundle verified: {bundle_zip} ({bundle_zip.stat().st_size // 1024} KB)", flush=True)
    print(f"[ALL PASS] Phase 5 Factory E2E proof complete: {OUT_E2E_PROOF}", flush=True)


if __name__ == "__main__":
    main()
