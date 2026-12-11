"""Fast 4-frame v7.2c visual micro-fix proof (`tests/test_phase6_v72c.py`)."""
from __future__ import annotations

import json
import os
import shutil
import subprocess
import sys
from pathlib import Path

TESTS_DIR = os.path.dirname(os.path.abspath(__file__))
V7_ROOT = os.path.dirname(TESTS_DIR)
TOOLS_DIR = os.path.join(V7_ROOT, "tools")
EP_DIR = Path(V7_ROOT) / "episodes" / "_v72b_master"
OUT_PNG = Path(TESTS_DIR) / "v72c_physics_check.png"
BLENDER_EXE = r"C:\Program Files\Blender Foundation\Blender 5.3\blender.exe"

sys.path.insert(0, TESTS_DIR)
import test_v72_polish  # noqa: E402


def main() -> None:
    if not (EP_DIR / "episode.json").is_file() or not (EP_DIR / "audio" / "words.json").is_file():
        raise FileNotFoundError(f"Expected existing v72b_master episode & audio in {EP_DIR}")

    frames = [6, 10, 14, 24]
    out_dir = EP_DIR / "v72c_frames"
    if out_dir.exists():
        shutil.rmtree(out_dir)

    subprocess.run(
        [
            BLENDER_EXE, "-b", "--factory-startup", "--python-exit-code", "1",
            "-P", os.path.join(TOOLS_DIR, "build_episode_v7.py"), "--",
            str(EP_DIR), "--format", "short", "--backend", "local_eevee",
            "--max-frames", "144",
            "--frames", ",".join(str(x) for x in frames),
            "--out-dir", str(out_dir),
        ],
        check=True,
    )

    build_rep = json.loads((EP_DIR / "_build_report.json").read_text(encoding="utf-8"))
    for sn, crep in build_rep["clip_reports"].items():
        assert crep.get("intersections") == 0, f"Clipping detected in {sn}: {crep}"

    imgs = [out_dir / f"frame_{f:04d}.png" for f in frames]
    metrics = test_v72_polish._measure_look_metrics(imgs)
    assert metrics["sat_mean_pct"] >= 42.0, f"Expected sat_mean_pct >= 42.0, got {metrics}"

    labels = [
        "f=06 | Shot 1: wind-up anticipation + planted feet",
        "f=10 | Shot 1: slam starburst rays + 12.5d lean + clamped arm",
        "f=14 | Shot 1: rays gone (4fr) + follow-through + bills flat",
        "f=24 | Shot 1: relaxed rest pose + planted feet",
    ]
    test_v72_polish._make_2x2_sheet(imgs, labels, OUT_PNG)
    print(f"[PASS] v72c physics check: intersections=0 | metrics={metrics} -> {OUT_PNG}")


if __name__ == "__main__":
    main()
