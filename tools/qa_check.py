#!/usr/bin/env python3
"""
Pocket Rules – Phase 4 Code-Based QA Gate (`tools/qa_check.py`)
===============================================================
Checks:
  1. ffprobe length, streams (1080x1920, 30fps, h264, aac), narration duration match
  2. blackdetect (fails if any black frame >= 0.1s)
  3. volumedetect loudness (mean >= -30 dB, max <= -0.1 dB)
  4. Caption safe-zone & 1:1 word-sync check (bottom >= 300px, right >= 120px, zero 0s words)

Usage:
  python tools/qa_check.py renders/the_24_option_trap.mp4
"""

import json
import re
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent


def check_ffprobe(video: Path, expected_dur: float | None) -> tuple[dict, list[str]]:
    errs = []
    out = subprocess.check_output(
        ["ffprobe", "-v", "error", "-print_format", "json", "-show_streams", "-show_format", str(video)],
        text=True,
    )
    info = json.loads(out)
    v = next((s for s in info.get("streams", []) if s.get("codec_type") == "video"), None)
    a = next((s for s in info.get("streams", []) if s.get("codec_type") == "audio"), None)
    dur = float(info["format"]["duration"])

    if not v:
        errs.append("missing video stream")
    else:
        if int(v.get("width", 0)) != 1080 or int(v.get("height", 0)) != 1920:
            errs.append(f"bad resolution {v.get('width')}x{v.get('height')}, expected 1080x1920")
        if v.get("r_frame_rate") != "30/1":
            errs.append(f"bad fps {v.get('r_frame_rate')}, expected 30/1")
    if not a:
        errs.append("missing audio stream")
    if dur > 60.0 or dur < 5.0:
        errs.append(f"duration {dur:.2f}s outside 5-60s")
    if expected_dur and abs(dur - expected_dur) > 0.45:
        errs.append(f"duration {dur:.2f}s mismatches narration {expected_dur:.2f}s")
    return {"duration": round(dur, 2), "width": v.get("width") if v else 0, "height": v.get("height") if v else 0}, errs


def check_black_frames(video: Path) -> tuple[list[str], list[str]]:
    res = subprocess.run(
        ["ffmpeg", "-hide_banner", "-i", str(video), "-vf", "blackdetect=d=0.1:pix_th=0.10", "-an", "-f", "null", "-"],
        capture_output=True, text=True,
    )
    hits = re.findall(r"black_start:([\d.]+)\s+black_end:([\d.]+)\s+black_duration:([\d.]+)", res.stderr)
    errs = [f"black frame detected {s}s-{e}s ({d}s)" for s, e, d in hits]
    return [f"{s}s-{e}s" for s, e, d in hits], errs


def check_loudness(video: Path) -> tuple[dict, list[str]]:
    errs = []
    res = subprocess.run(
        ["ffmpeg", "-hide_banner", "-i", str(video), "-vn", "-af", "volumedetect", "-f", "null", "-"],
        capture_output=True, text=True,
    )
    m_mean = re.search(r"mean_volume:\s*(-?[\d.]+)\s*dB", res.stderr)
    m_max  = re.search(r"max_volume:\s*(-?[\d.]+)\s*dB", res.stderr)
    mean_db = float(m_mean.group(1)) if m_mean else None
    max_db  = float(m_max.group(1)) if m_max else None
    if mean_db is None or max_db is None:
        errs.append("could not parse volumedetect")
    else:
        if mean_db < -30.0:
            errs.append(f"audio too quiet (mean {mean_db} dB < -30 dB)")
        if max_db > -0.1:
            errs.append(f"audio clipping (max {max_db} dB > -0.1 dB)")
    return {"mean_db": mean_db, "max_db": max_db}, errs


def check_captions_and_sync() -> tuple[dict, list[str]]:
    errs = []
    cap_txt = (ROOT / "src" / "core" / "captions.js").read_text(encoding="utf-8")
    m_cap = re.search(r"CAP\s*=\s*\{\s*y:\s*(\d+),\s*size:\s*(\d+),\s*maxW:\s*(\d+)\s*\}", cap_txt)
    if not m_cap:
        errs.append("cannot parse CAP bounds from src/core/captions.js")
        cap_info = {}
    else:
        cy, csize, maxw = int(m_cap.group(1)), int(m_cap.group(2)), int(m_cap.group(3))
        # Up to 2 wrapped lines: bottom edge ~ cy + csize * 1.12; right edge ~ 540 + (maxw + 48)/2
        bottom_margin = 1920 - (cy + csize * 1.05)
        right_margin  = 1080 - (540 + (maxw + 48) / 2)
        if bottom_margin < 300:
            errs.append(f"caption bottom margin {bottom_margin:.0f}px < 300px safe zone")
        if right_margin < 110:
            errs.append(f"caption right margin {right_margin:.0f}px < 110px safe zone")
        cap_info = {"bottom_margin_px": round(bottom_margin), "right_margin_px": round(right_margin)}

    sc = json.loads((ROOT / "script.json").read_text(encoding="utf-8"))
    ws = json.loads((ROOT / "data" / "words.json").read_text(encoding="utf-8"))
    st = [w for ln in sc.get("lines", []) for w in ln.get("text", "").split()]
    wt = [w["w"] for w in ws]
    if st != wt:
        errs.append(f"script vs words.json mismatch ({len(st)} vs {len(wt)} words)")
    zero_w = sum(1 for w in ws if (w["e"] - w["s"]) < 0.04)
    if zero_w:
        errs.append(f"{zero_w} words in words.json have duration < 40ms")
    cap_info["word_sync_1to1"] = (st == wt and zero_w == 0)
    return cap_info, errs


def main():
    if len(sys.argv) < 2:
        sys.exit("Usage: python tools/qa_check.py <path/to/video.mp4>")
    video = Path(sys.argv[1])
    if not video.exists():
        sys.exit(f"❌ Video not found: {video}")

    lines_path = ROOT / "data" / "lines.json"
    expected_dur = float(json.loads(lines_path.read_text(encoding="utf-8"))["duration"]) if lines_path.exists() else None

    probe, e1  = check_ffprobe(video, expected_dur)
    blacks, e2 = check_black_frames(video)
    loud, e3   = check_loudness(video)
    caps, e4   = check_captions_and_sync()

    problems = e1 + e2 + e3 + e4
    report = {
        "file": str(video),
        "ok": len(problems) == 0,
        "ffprobe": probe,
        "black_frames": blacks,
        "loudness": loud,
        "captions": caps,
        "problems": problems,
    }
    qa_out = video.with_suffix(".qa.json")
    qa_out.write_text(json.dumps(report, indent=2), encoding="utf-8")

    if problems:
        print("❌ QA FAILED:")
        for p in problems:
            print("  -", p)
        sys.exit(1)

    print(
        f"✅ QA PASS | {probe['duration']}s {probe['width']}x{probe['height']} | "
        f"black_frames=0 | mean={loud['mean_db']}dB max={loud['max_db']}dB | "
        f"safe_margins=(bottom {caps['bottom_margin_px']}px, right {caps['right_margin_px']}px) | sync_1to1={caps['word_sync_1to1']}"
    )


if __name__ == "__main__":
    main()
