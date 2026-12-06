#!/usr/bin/env python3
"""Pocket Rules Stage 4 Post-Render Psychology Audit (`audit_psychology.py`).

Checks rendered MP4 + `public/<vid>/bed.wav` + `psychology.json` + `timeline.ts`:
  1. First-second visual motion (`0.0s` vs `1.0s` SSIM < 0.995 -> frame 0 is in motion).
  2. Declared peak alignment (`|peak.time_s - SHOT_REAL['flip']| <= 0.30s`).
  3. BGM duck present within `0.30s` of declared `peak.time_s` (`>= 2.0 dB` RMS dip in `bed.wav`).

Usage:
  python src/engine/tools/audit_psychology.py <video_id> [--video path/to/master.mp4]
"""
from __future__ import annotations

import argparse
import array
import json
import math
import re
import subprocess
import sys
import wave
from pathlib import Path


def _rms_db_window(wav_path: Path, t0: float, t1: float) -> float:
    with wave.open(str(wav_path), "rb") as wf:
        sr = wf.getframerate()
        ch = wf.getnchannels()
        nframes = wf.getnframes()
        s0 = max(0, min(nframes, int(t0 * sr)))
        s1 = max(s0 + 1, min(nframes, int(t1 * sr)))
        wf.setpos(s0)
        pcm = array.array("h")
        pcm.frombytes(wf.readframes(s1 - s0))
    if not pcm:
        return -99.0
    step = ch if ch > 1 else 1
    samples = pcm[::step]
    mean_sq = sum(x * x for x in samples) / max(len(samples), 1)
    if mean_sq <= 0:
        return -99.0
    return round(20.0 * math.log10(math.sqrt(mean_sq) / 32768.0), 2)


def _measure_first_sec_ssim(mp4_path: Path) -> float | None:
    cmd = [
        "ffmpeg", "-v", "info", "-i", str(mp4_path),
        "-filter_complex",
        "[0:v]select='eq(n,0)',setpts=PTS-STARTPTS[f0];"
        "[0:v]select='eq(n,30)',setpts=PTS-STARTPTS[f30];"
        "[f0][f30]ssim",
        "-f", "null", "NUL",
    ]
    p = subprocess.run(cmd, capture_output=True, text=True, errors="replace")
    m = re.search(r"All:([0-9.]+)", p.stderr)
    return float(m.group(1)) if m else None


def audit_post_render(vid: str, mp4_path: Path) -> tuple[bool, list[str], dict]:
    root = Path(__file__).resolve().parents[3]
    vdir = root / "src" / "videos" / vid
    pdir = root / "public" / vid
    psych_path = vdir / "psychology.json"
    tl_path = vdir / "timeline.ts"
    bed_path = pdir / "bed.wav"
    errs: list[str] = []

    if not psych_path.exists():
        return False, [f"Missing {psych_path}"], {}
    if not mp4_path.exists():
        return False, [f"Missing MP4 {mp4_path}"], {}

    psych = json.loads(psych_path.read_text(encoding="utf-8"))
    peak_s = float((psych.get("peak") or {}).get("time_s") or 0.0)

    # 1. First-second motion check
    ssim_1s = _measure_first_sec_ssim(mp4_path)
    if ssim_1s is None:
        errs.append("Could not measure 0s->1s SSIM from MP4")
    elif ssim_1s >= 0.995:
        errs.append(f"First-second frozen frame risk: SSIM(f0, f30)={ssim_1s:.4f} >= 0.995")

    # 2. Declared peak alignment with SHOT_REAL['flip'] (<= 0.30s)
    flip_t = None
    if tl_path.exists():
        tl_txt = tl_path.read_text(encoding="utf-8")
        m_sr = re.search(r"SHOT_REAL:[^=]+=\s*(\{[^\}]+\})", tl_txt)
        if m_sr:
            sr_map = json.loads(m_sr.group(1))
            for key in ("flip", "reveal", "twist", "climax"):
                if key in sr_map:
                    flip_t = float(sr_map[key])
                    break
    peak_delta = abs(peak_s - flip_t) if flip_t is not None else None
    if peak_delta is not None and peak_delta > 0.30:
        errs.append(f"Declared peak.time_s={peak_s:.2f}s differs from SHOT_REAL flip={flip_t:.2f}s by {peak_delta:.2f}s (>0.30s)")

    # 3. BGM/bed duck check around peak_s in bed.wav
    pre_db = drop_db = dip_db = None
    if bed_path.exists() and peak_s > 2.5:
        pre_db = _rms_db_window(bed_path, max(0.0, peak_s - 2.6), max(0.5, peak_s - 0.6))
        # Find deepest 0.30s RMS dip within [peak_s - 0.30, peak_s + 0.45]
        cands = []
        for off in (-0.30, -0.15, 0.0, 0.15):
            w0 = max(0.0, peak_s + off)
            cands.append(_rms_db_window(bed_path, w0, w0 + 0.32))
        drop_db = min(cands)
        dip_db = round(pre_db - drop_db, 2)
        if dip_db < 2.0:
            errs.append(f"Weak/missing peak duck at {peak_s:.2f}s: pre={pre_db}dB min_peak={drop_db}dB (dip={dip_db}dB < 2.0dB)")
    elif not bed_path.exists():
        errs.append(f"Missing {bed_path} for peak duck verification")

    metrics = {
        "video": str(mp4_path),
        "first_sec_ssim": ssim_1s,
        "peak_s": peak_s,
        "shot_flip_s": flip_t,
        "peak_delta_s": round(peak_delta, 3) if peak_delta is not None else None,
        "bed_pre_db": pre_db,
        "bed_peak_min_db": drop_db,
        "bed_dip_db": dip_db,
    }
    return len(errs) == 0, errs, metrics


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("video")
    ap.add_argument("--mp4", default="")
    args = ap.parse_args()
    root = Path(__file__).resolve().parents[3]
    repo = root.parents[1]
    mp4 = Path(args.mp4) if args.mp4 else (repo / "renders" / f"{args.video}.mp4")
    ok, errs, m = audit_post_render(args.video, mp4)
    print(f"STAGE 4 PSYCHOLOGY AUDIT ({args.video}): {'PASS' if ok else 'FAIL'} | {json.dumps(m)}")
    for e in errs:
        print(f"  - {e}")
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
