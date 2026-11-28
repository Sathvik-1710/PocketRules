#!/usr/bin/env python3
r"""
Pocket Rules - T15 Stopframe Pre-Flight Check (`tools/stopframe.py`)
===================================================================
Before any full render, captures 3 snapshots per shot (post-cut start, mid, end)
and flags:
  - black frames (mean_luma < 25.0)
  - blank frames (low stage contrast + virtually zero dark ink)
  - over-bright frames (mean_luma > 246.0)
  - camera inside a wall / viewport occlusion (flat non-paper center or border takeover)

Usage:
  pipeline\.venv\Scripts\python.exe tools\stopframe.py [--keep-frames] [--selftest]
"""

from __future__ import annotations

import argparse
import array
import json
import math
import re
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
W_DS, H_DS = 270, 480

BLACK_LUMA_MAX = 25.0
OVER_BRIGHT_LUMA_MIN = 246.0
BLANK_CONTRAST_MAX = 9.0
BLANK_INK_MIN = 0.002
WALL_CENTER_STD_MAX = 5.5
WALL_PAPER_MAX = 0.15
WALL_DARK_INK_MIN = 0.72


def get_shots() -> list[dict]:
    """Query live shot boundaries from capture.mjs check."""
    res = subprocess.run(
        ["node", "tools/capture.mjs", "check"],
        cwd=str(ROOT),
        capture_output=True,
        text=True,
        encoding="utf-8",
        errors="replace",
    )
    if res.returncode != 0 or "CHECK OK" not in res.stdout:
        raise RuntimeError(f"capture.mjs check failed (exit {res.returncode}):\n{res.stdout}\n{res.stderr}")
    shots: list[dict] = []
    pat = re.compile(r"^(S\d+)\s+([\d.]+)\s+.*?([\d.]+)\s+\(([\d.]+)\s+s\)\s+(.*)$")
    for line in res.stdout.splitlines():
        m = pat.match(line.strip())
        if m:
            shots.append({
                "id": m.group(1),
                "start": float(m.group(2)),
                "end": float(m.group(3)),
                "dur": float(m.group(4)),
                "note": m.group(5).strip(),
            })
    if not shots:
        raise RuntimeError("No shots parsed from capture.mjs check output")
    return shots


def snapshot_times(shots: list[dict]) -> list[tuple[str, str, float]]:
    """Return 3 snapshot timestamps (start, mid, end) per shot."""
    pts: list[tuple[str, str, float]] = []
    for idx, sh in enumerate(shots):
        st, en, dur = sh["start"], sh["end"], sh["dur"]
        # Skip the 0.12s intentional transition white flash on shots > 0
        t_start = st + (0.05 if idx == 0 else min(0.16, max(0.02, dur * 0.2)))
        t_mid = st + dur * 0.5
        t_end = max(t_start, en - 0.08)
        pts.append((sh["id"], "start", round(t_start, 3)))
        pts.append((sh["id"], "mid", round(t_mid, 3)))
        pts.append((sh["id"], "end", round(t_end, 3)))
    return pts


def decode_rgb24(image_path: Path, w: int = W_DS, h: int = H_DS) -> array.array:
    """Decode an image to downscaled RGB24 bytes via ffmpeg."""
    res = subprocess.run(
        [
            "ffmpeg", "-v", "error", "-i", str(image_path),
            "-vf", f"scale={w}:{h}",
            "-f", "rawvideo", "-pix_fmt", "rgb24", "-",
        ],
        capture_output=True,
    )
    if res.returncode != 0 or len(res.stdout) < w * h * 3:
        raise RuntimeError(f"ffmpeg decode failed for {image_path}: {res.stderr.decode('utf-8', 'replace')}")
    arr = array.array("B")
    arr.frombytes(res.stdout[: w * h * 3])
    return arr


def analyze_rgb24(buf: array.array, w: int = W_DS, h: int = H_DS) -> dict:
    """Compute luma, contrast, stage ink, paper %, and wall occlusion metrics."""
    n = w * h
    sum_luma = 0.0
    sum_sq = 0.0
    paper_cnt = 0

    # Stage interior (avoid top title edge + bottom 300px caption safe zone)
    y_top, y_bot = int(h * 0.08), int(h * 0.80)
    x_left, x_right = int(w * 0.06), int(w * 0.94)
    stage_cnt = 0
    dark_ink_cnt = 0

    # Center 50% crop for camera-inside-wall detection
    cx0, cx1 = int(w * 0.25), int(w * 0.75)
    cy0, cy1 = int(h * 0.20), int(h * 0.70)
    c_cnt = 0
    c_sum = 0.0
    c_sq = 0.0

    # Border margin strip (top/bottom/left/right 4%)
    bx0, bx1 = int(w * 0.04), int(w * 0.96)
    by0, by1 = int(h * 0.04), int(h * 0.96)
    b_cnt = 0
    b_sum = 0.0
    b_sq = 0.0

    for y in range(h):
        row = y * w * 3
        in_stage_y = y_top <= y < y_bot
        in_center_y = cy0 <= y < cy1
        in_border_y = y < by0 or y >= by1
        for x in range(w):
            p = row + x * 3
            r, g, b = buf[p], buf[p + 1], buf[p + 2]
            luma = 0.299 * r + 0.587 * g + 0.114 * b
            sum_luma += luma
            sum_sq += luma * luma
            if 212.0 <= luma <= 253.0 and (max(r, g, b) - min(r, g, b)) < 26:
                paper_cnt += 1
            if in_stage_y and x_left <= x < x_right:
                stage_cnt += 1
                if luma < 90.0:
                    dark_ink_cnt += 1
            if in_center_y and cx0 <= x < cx1:
                c_cnt += 1
                c_sum += luma
                c_sq += luma * luma
            if in_border_y or x < bx0 or x >= bx1:
                b_cnt += 1
                b_sum += luma
                b_sq += luma * luma

    mean_luma = sum_luma / n
    contrast = math.sqrt(max(0.0, (sum_sq / n) - mean_luma * mean_luma))
    c_mean = c_sum / max(1, c_cnt)
    center_std = math.sqrt(max(0.0, (c_sq / max(1, c_cnt)) - c_mean * c_mean))
    b_mean = b_sum / max(1, b_cnt)
    border_std = math.sqrt(max(0.0, (b_sq / max(1, b_cnt)) - b_mean * b_mean))
    dark_ink_pct = dark_ink_cnt / max(1, stage_cnt)
    paper_pct = paper_cnt / n

    flags: list[str] = []
    if mean_luma < BLACK_LUMA_MAX:
        flags.append(f"BLACK(mean_luma={mean_luma:.1f})")
    if mean_luma > OVER_BRIGHT_LUMA_MIN:
        flags.append(f"OVER_BRIGHT(mean_luma={mean_luma:.1f})")
    if contrast < BLANK_CONTRAST_MAX and dark_ink_pct < BLANK_INK_MIN and paper_pct > 0.70:
        flags.append(f"BLANK(contrast={contrast:.1f},ink={dark_ink_pct:.4f})")
    if (center_std < WALL_CENTER_STD_MAX and paper_pct < WALL_PAPER_MAX) or dark_ink_pct > WALL_DARK_INK_MIN or (border_std < 3.0 and paper_pct < 0.20):
        if not any(f.startswith(("BLACK(", "OVER_BRIGHT(")) for f in flags):
            flags.append(f"CAMERA_IN_WALL(center_std={center_std:.1f},paper={paper_pct:.2f},dark={dark_ink_pct:.2f})")

    return {
        "mean_luma": round(mean_luma, 2),
        "contrast": round(contrast, 2),
        "center_std": round(center_std, 2),
        "border_std": round(border_std, 2),
        "paper_pct": round(paper_pct, 4),
        "dark_ink_pct": round(dark_ink_pct, 4),
        "flags": flags,
    }


def run_selftest() -> int:
    """Verify detectors flag black, blank paper, over-bright, and camera-inside-wall frames."""
    def make_solid(r: int, g: int, b: int) -> array.array:
        arr = array.array("B", [r, g, b] * (W_DS * H_DS))
        return arr

    cases = [
        ("black", make_solid(4, 4, 4), "BLACK("),
        ("over_bright", make_solid(252, 252, 252), "OVER_BRIGHT("),
        ("blank_paper", make_solid(242, 242, 240), "BLANK("),
        ("wall_occlusion", make_solid(120, 40, 40), "CAMERA_IN_WALL("),
    ]
    for name, buf, expected in cases:
        m = analyze_rgb24(buf)
        if not any(f.startswith(expected) for f in m["flags"]):
            print(f"SELFTEST FAIL {name}: expected {expected}, got {m}", file=sys.stderr)
            return 1
        print(f"SELFTEST PASS {name}: {m['flags']}")
    print("STOPFRAME SELFTEST PASSED (4/4 detectors verified).")
    return 0


def main() -> int:
    ap = argparse.ArgumentParser(description="T15 Stopframe pre-flight snapshot checker (3 per shot).")
    ap.add_argument("--keep-frames", action="store_true", help="Keep captured frames in review/stopframe_frames")
    ap.add_argument("--json-out", default="", help="Optional path to write JSON metrics report")
    ap.add_argument("--selftest", action="store_true", help="Run synthetic detector self-tests and exit")
    args = ap.parse_args()

    if args.selftest:
        return run_selftest()

    shots = get_shots()
    pts = snapshot_times(shots)
    t_arg = ",".join(f"{t:.3f}" for _, _, t in pts)

    if args.keep_frames:
        out_dir = ROOT / "review" / "stopframe_frames"
        shutil.rmtree(out_dir, ignore_errors=True)
        out_dir.mkdir(parents=True, exist_ok=True)
        cleanup = False
    else:
        tmp_obj = tempfile.TemporaryDirectory(prefix="pr_stopframe_")
        out_dir = Path(tmp_obj.name)
        cleanup = True

    try:
        res = subprocess.run(
            ["node", "tools/capture.mjs", "frames", str(out_dir), t_arg],
            cwd=str(ROOT),
            capture_output=True,
            text=True,
            encoding="utf-8",
            errors="replace",
        )
        if res.returncode != 0:
            print(res.stdout)
            print(res.stderr, file=sys.stderr)
            return 1

        frames = sorted(out_dir.glob("*.jpg"))
        if len(frames) != len(pts):
            print(f"ERROR: expected {len(pts)} stopframes, found {len(frames)}", file=sys.stderr)
            return 1

        report = []
        flagged = []
        for (shot_id, slot, t_val), fp in zip(pts, frames):
            m = analyze_rgb24(decode_rgb24(fp))
            entry = {"shot": shot_id, "slot": slot, "t": t_val, "file": fp.name, **m}
            report.append(entry)
            if m["flags"]:
                flagged.append(entry)

        if args.json_out:
            Path(args.json_out).write_text(json.dumps(report, indent=2), encoding="utf-8")

        lumas = [r["mean_luma"] for r in report]
        contrasts = [r["contrast"] for r in report]
        print(
            f"STOPFRAME CHECK: {len(shots)} shots x 3 = {len(report)} frames | "
            f"luma={min(lumas):.1f}..{max(lumas):.1f} | contrast={min(contrasts):.1f}..{max(contrasts):.1f} | "
            f"flagged={len(flagged)}"
        )
        for r in flagged:
            print(f"  FLAG {r['shot']} {r['slot']} t={r['t']}s: {', '.join(r['flags'])}")

        if flagged:
            return 1
        print("STOPFRAME PASS: 0 black/blank/over-bright/wall-occlusion anomalies.")
        return 0
    finally:
        if cleanup:
            tmp_obj.cleanup()


if __name__ == "__main__":
    raise SystemExit(main())
