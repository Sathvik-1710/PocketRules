#!/usr/bin/env python3
"""Pocket Rules Calibrated Pixel & Frame-0 Motion QC (`src/engine/tools/pixel_qc.py`).

Uses pure Python stdlib + `cmd /c "ffmpeg -loglevel error ..."` RGB24 streams (zero external deps):
  - Y_mean >= 75.0 (prevents crushed dark voids; ideal matte band 75-165)
  - dark_pct (Y < 45) <= 35.0%
  - S_mean (HSV saturation 0..255) <= 145.0
  - Y_std >= 45.0
  - f0_pixel_motion (mean abs RGB diff f0 vs f15) >= 12.0 (hard fail on v2, warn with --legacy)

Usage:
  python src/engine/tools/pixel_qc.py <f0.png> <f15.png> [--legacy]
"""
from __future__ import annotations

import argparse
import math
import subprocess
import sys
from pathlib import Path

Y_MEAN_MIN = 75.0
DARK_PCT_MAX = 35.0
S_MEAN_MAX = 145.0
Y_STD_MIN = 45.0
F0_PIXEL_MOTION_MIN = 12.0


def _decode_rgb24(img_path: Path, size: tuple[int, int] = (180, 320)) -> bytes:
    w, h = size
    proc = subprocess.run(
        [
            "cmd", "/c", "ffmpeg", "-loglevel", "error",
            "-i", str(img_path),
            "-vf", f"scale={w}:{h}",
            "-f", "rawvideo", "-pix_fmt", "rgb24", "-",
        ],
        capture_output=True,
    )
    if proc.returncode != 0 or not proc.stdout:
        raise RuntimeError(f"ffmpeg decode failed for {img_path}: {proc.stderr.decode('utf-8', 'replace')}")
    return proc.stdout


def analyze_rgb_bytes(rgb0: bytes, rgb15: bytes | None = None) -> dict[str, float]:
    n_pix = len(rgb0) // 3
    if n_pix == 0:
        raise ValueError("Empty RGB frame")
    sum_y = 0.0
    sum_y2 = 0.0
    sum_s = 0.0
    dark_cnt = 0

    for i in range(0, n_pix * 3, 3):
        r = rgb0[i]
        g = rgb0[i + 1]
        b = rgb0[i + 2]
        y = 0.299 * r + 0.587 * g + 0.114 * b
        sum_y += y
        sum_y2 += y * y
        if y < 45.0:
            dark_cnt += 1
        mx = max(r, g, b)
        mn = min(r, g, b)
        if mx > 0:
            sum_s += ((mx - mn) / mx) * 255.0

    y_mean = sum_y / n_pix
    var_y = max(0.0, (sum_y2 / n_pix) - (y_mean * y_mean))
    y_std = math.sqrt(var_y)
    dark_pct = (dark_cnt * 100.0) / n_pix
    s_mean = sum_s / n_pix

    motion = 0.0
    if rgb15 is not None and len(rgb15) == len(rgb0):
        diff_sum = sum(abs(rgb0[k] - rgb15[k]) for k in range(len(rgb0)))
        motion = diff_sum / len(rgb0)

    return {
        "y_mean": round(y_mean, 2),
        "dark_pct": round(dark_pct, 2),
        "s_mean": round(s_mean, 2),
        "y_std": round(y_std, 2),
        "f0_pixel_motion": round(motion, 2),
    }


def check_pixel_metrics(metrics: dict[str, float], legacy: bool = False) -> tuple[bool, list[str], list[str]]:
    errs: list[str] = []
    warns: list[str] = []

    def _flag(msg: str) -> None:
        if legacy:
            warns.append(msg)
        else:
            errs.append(msg)

    if metrics["y_mean"] < Y_MEAN_MIN:
        _flag(f"Y_mean {metrics['y_mean']:.1f} < {Y_MEAN_MIN:.1f} (crushed exposure)")
    if metrics["dark_pct"] > DARK_PCT_MAX:
        _flag(f"dark_pct {metrics['dark_pct']:.1f}% > {DARK_PCT_MAX:.1f}% (dark void risk)")
    if metrics["s_mean"] > S_MEAN_MAX:
        _flag(f"S_mean {metrics['s_mean']:.1f} > {S_MEAN_MAX:.1f} (oversaturated cast)")
    if metrics["y_std"] < Y_STD_MIN:
        _flag(f"Y_std {metrics['y_std']:.1f} < {Y_STD_MIN:.1f} (flat low contrast)")
    if metrics["f0_pixel_motion"] < F0_PIXEL_MOTION_MIN:
        _flag(f"F0_PIXEL_MOTION {metrics['f0_pixel_motion']:.1f} < {F0_PIXEL_MOTION_MIN:.1f} (static Frame 0->15)")

    return len(errs) == 0, errs, warns


def check_pixel_pair(f0_path: Path, f15_path: Path, legacy: bool = False) -> tuple[bool, list[str], list[str], dict[str, float]]:
    rgb0 = _decode_rgb24(f0_path)
    rgb15 = _decode_rgb24(f15_path)
    metrics = analyze_rgb_bytes(rgb0, rgb15)
    ok, errs, warns = check_pixel_metrics(metrics, legacy=legacy)
    return ok, errs, warns, metrics


def main() -> int:
    ap = argparse.ArgumentParser(description="Pocket Rules Pixel & F0 Motion QC")
    ap.add_argument("f0", type=Path)
    ap.add_argument("f15", type=Path)
    ap.add_argument("--legacy", action="store_true", help="Report threshold failures as warnings only")
    args = ap.parse_args()

    ok, errs, warns, m = check_pixel_pair(args.f0, args.f15, legacy=args.legacy)
    print(
        f"PIXEL QC: {'PASS' if ok else 'FAIL'} | "
        f"Y_mean={m['y_mean']} dark_pct={m['dark_pct']}% S_mean={m['s_mean']} "
        f"Y_std={m['y_std']} F0_motion={m['f0_pixel_motion']}"
    )
    for w in warns:
        print(f"  WARN (legacy): {w}")
    for e in errs:
        print(f"  FAIL: {e}", file=sys.stderr)
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
