"""Phase 4 Verification Suite: assemble_v7.py (short + long), Gate 3, caption frame proof, run_v7.ps1 DryRun."""
from __future__ import annotations

import json
import os
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path
from PIL import Image

TESTS_DIR = os.path.dirname(os.path.abspath(__file__))
V7_ROOT = os.path.dirname(TESTS_DIR)
TOOLS_DIR = os.path.join(V7_ROOT, "tools")
for p in (V7_ROOT, TOOLS_DIR):
    if p not in sys.path:
        sys.path.insert(0, p)

OUT_CAPTION_PROOF = os.path.join(TESTS_DIR, "phase4_caption_proof.png")
TEMPLATE_EP = os.path.join(V7_ROOT, "episodes", "_template")


def _make_animated_frames(src_img_path: str, out_dir: Path, fmt: str, n_frames: int = 96) -> None:
    """Create 96 smooth panning/zooming frames from a Phase 2 render so freezedetect stays clean."""
    out_dir.mkdir(parents=True, exist_ok=True)
    tw, th = (1080, 1920) if fmt == "short" else (1920, 1080)
    if os.path.isfile(src_img_path):
        base = Image.open(src_img_path).convert("RGB").resize((int(tw * 1.12), int(th * 1.12)), Image.Resampling.LANCZOS)
    else:
        base = Image.new("RGB", (int(tw * 1.12), int(th * 1.12)), (68, 86, 112))
    bw, bh = base.size
    dx_max = max(1, bw - tw)
    dy_max = max(1, bh - th)
    for i in range(n_frames):
        u = i / max(1, n_frames - 1)
        x0 = int(round(dx_max * u))
        y0 = int(round(dy_max * (0.2 + 0.6 * u)))
        frame = base.crop((x0, y0, x0 + tw, y0 + th))
        frame.save(out_dir / f"frame_{i + 1:04d}.png")


def _build_4s_episode(ep_dir: Path, fmt: str) -> None:
    import importlib
    ep = {
        "episode_id": f"ep_phase4_{fmt}",
        "title": "Why He Paid Triple For Brass",
        "format": fmt,
        "topic_slug": f"phase4-test-{fmt}",
        "mood": "warm_day",
        "bgm_cue": "sneaky",
        "voices": {"narrator": "The Documentarian", "character_a": "The Neighbor", "character_b": "The Storyteller"},
        "cast": [{"id": "buyer", "role": "everyday_man", "overrides": {}}],
        "beats": [{"id": "b1", "type": "hook", "summary": "Test hook"}],
        "lines": [
            {
                "id": "l01",
                "beat": "hook",
                "speaker": "narrator",
                "is_dialogue": False,
                "text": "Marcus drops crisp cash on the counter.",
                "pause_after_s": 0.45,
                "sfx_cue": "coin_drop",
            },
            {
                "id": "l02",
                "beat": "contrast",
                "speaker": "buyer",
                "is_dialogue": True,
                "text": "Wrap the brass bucket now.",
                "pause_after_s": 0.35,
                "sfx_cue": "brass_bell",
            },
        ],
        "shots": [],
    }
    (ep_dir / "episode.json").write_text(json.dumps(ep, indent=2), encoding="utf-8")

    build_audio = importlib.import_module("02_build_audio")
    res_a = build_audio.build_audio(str(ep_dir / "episode.json"), out_dir=str(ep_dir / "audio"), mock=True)
    assert os.path.isfile(res_a["vo_master"])

    src_short = os.path.join(TESTS_DIR, "_tmp_phase2_frames", "q2_store_2shot.png")
    src_long = os.path.join(TESTS_DIR, "phase2_long_proof.png")
    src = src_short if (fmt == "short" and os.path.isfile(src_short)) else (src_long if os.path.isfile(src_long) else src_short)
    _make_animated_frames(src, ep_dir / "frames", fmt=fmt, n_frames=96)


def test_assemble_short_and_long() -> None:
    import importlib
    asm = importlib.import_module("assemble_v7")
    ffmpeg_bin = asm._find_tool("ffmpeg")

    with tempfile.TemporaryDirectory(prefix="v7_p4_s_") as td_s:
        ep_s = Path(td_s)
        _build_4s_episode(ep_s, "short")
        rep_s = asm.assemble_episode(str(ep_s), fmt="short")
        print(f"[SHORT REPORT] {json.dumps(rep_s)}", flush=True)
        assert rep_s["gate3_status"] == "PASS", f"Short Gate 3 failed: {rep_s}"
        assert rep_s["resolution"] == "1080x1920"
        assert rep_s["av_diff_s"] <= 0.25
        assert -15.5 <= rep_s["integrated_lufs"] <= -12.8
        assert rep_s["true_peak_dbtp"] <= -1.0
        assert rep_s["freeze_events_gt_2_5s"] == []
        assert rep_s["bgm_used"] and os.path.isfile(rep_s["bgm_used"])
        assert rep_s["sfx_count"] >= 2

        # Extract frame at t=0.9s (during active highlighted caption chunk) for visual verification
        subprocess.run(
            [ffmpeg_bin, "-v", "error", "-y", "-ss", "0.9", "-i", rep_s["mp4"], "-vframes", "1", OUT_CAPTION_PROOF],
            check=True,
        )
        assert os.path.isfile(OUT_CAPTION_PROOF) and os.path.getsize(OUT_CAPTION_PROOF) > 50000

    with tempfile.TemporaryDirectory(prefix="v7_p4_l_") as td_l:
        ep_l = Path(td_l)
        _build_4s_episode(ep_l, "long")
        rep_l = asm.assemble_episode(str(ep_l), fmt="long")
        print(f"[LONG REPORT] {json.dumps(rep_l)}", flush=True)
        assert rep_l["gate3_status"] == "PASS", f"Long Gate 3 failed: {rep_l}"
        assert rep_l["resolution"] == "1920x1080"
        assert rep_l["av_diff_s"] <= 0.25
        assert -15.5 <= rep_l["integrated_lufs"] <= -12.8
        assert rep_l["true_peak_dbtp"] <= -1.0
        assert rep_l["freeze_events_gt_2_5s"] == []

    print("[PASS] assemble_v7 short + long & Gate 3 verified.", flush=True)


def test_run_v7_dryrun() -> None:
    ps1 = os.path.join(V7_ROOT, "run_v7.ps1")
    for backend in ("local_eevee", "cloud_cycles"):
        cmd = [
            "powershell.exe", "-NoProfile", "-ExecutionPolicy", "Bypass", "-File", ps1,
            "-EpisodeDir", TEMPLATE_EP,
            "-Format", "short",
            "-Backend", backend,
            "-MockAudio",
            "-SkipPreviewConfirm",
            "-DryRun",
        ]
        res = subprocess.run(cmd, capture_output=True, text=True, check=False)
        assert res.returncode == 0, f"run_v7.ps1 -DryRun failed ({backend}):\n{res.stdout}\n{res.stderr}"
        assert "[GATE 1: Script Check]" in res.stdout
        assert "=== PUBLISHING HANDOFF" in res.stdout or backend == "cloud_cycles"
    print("[PASS] run_v7.ps1 PowerShell 5.1 DryRun (local_eevee & cloud_cycles) exited 0.", flush=True)


def main() -> None:
    test_assemble_short_and_long()
    test_run_v7_dryrun()
    print("[ALL PASS] Phase 4 verification suite succeeded.", flush=True)


if __name__ == "__main__":
    main()
