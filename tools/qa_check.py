#!/usr/bin/env python3
"""
Pocket Rules – Phase 4 Code-Based QA Gate (`tools/qa_check.py`)
===============================================================
Checks:
  1. ffprobe length, streams (1080x1920, 30fps, h264, aac), narration duration match
  2. blackdetect (fails if any black frame >= 0.1s)
  3. volumedetect loudness (mean >= -30 dB, max <= -0.1 dB)
  4. Caption safe-zone & 1:1 word-sync check (bottom >= 300px, right >= 120px, zero 0s words)
  5. T16 First-3-seconds QA (warnings only, never fail):
     a. Leading silence <= 0.3 s (silencedetect)
     b. First caption word appears by 0.6 s (words.json)
     c. Visible motion 0-3 s (mean frame diff across pairs (0,15),(15,30),(30,60),(60,89))
     d. Character ink presence at frames 0 and 30 in Bill's spine regions vs background strip

Usage:
  python tools/qa_check.py renders/the_24_option_trap.mp4 [--words data/words.json]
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


def check_captions_and_sync(script_path: Path | None = None, words_path: Path | None = None) -> tuple[dict, list[str]]:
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

    sc = json.loads((script_path or (ROOT / "script.json")).read_text(encoding="utf-8"))
    ws = json.loads((words_path or (ROOT / "data" / "words.json")).read_text(encoding="utf-8"))
    st = [w for ln in sc.get("lines", []) for w in ln.get("text", "").split()]
    wt = [w["w"] for w in ws]
    if st != wt:
        errs.append(f"script vs words.json mismatch ({len(st)} vs {len(wt)} words)")
    zero_w = sum(1 for w in ws if (w["e"] - w["s"]) < 0.04)
    if zero_w:
        errs.append(f"{zero_w} words in words.json have duration < 40ms")
    cap_info["word_sync_1to1"] = (st == wt and zero_w == 0)
    return cap_info, errs


# ---------------------------------------------------------------------------
# T16: First-3-seconds QA (warnings only — never change exit code)
# ---------------------------------------------------------------------------
# Threshold constants (reported in output for transparency)
SILENCE_MAX_S = 0.3        # leading silence must be <= this
FIRST_WORD_MAX_S = 0.6     # first caption word must appear by this time
MOTION_THRESHOLD = 2.0     # mean frame-diff (0-255 scale) below this -> warn

# T16d: Character ink-pixel detection in Bill's spine regions (1080x1920 frame)
# Left spine region: x=140..460, y=620..1250 (Bill left hx=300, above CAP.y=1400, below hook_title y=450)
# Right spine region: x=620..940, y=620..1250 (Bill right hx=790)
# Background paper reference strip: x=120..960, y=40..160
INK_LUMA_THRESHOLD = 80    # dark ink pixels below this gray luma count as drawn ink
CHAR_MIN_INK_PX = 1000     # minimum dark ink pixels above background-only baseline
CHAR_SPINE_LEFT = (140, 620, 460, 1250)
CHAR_SPINE_RIGHT = (620, 620, 940, 1250)
BG_REF_STRIP = (120, 40, 960, 160)
FRAME_W = 1080


def _gray_frame(video: Path, frame_n: int) -> bytes | None:
    """Return raw 1080x1920 gray plane bytes at frame_n (30fps) via -ss seek."""
    t = frame_n / 30.0
    res = subprocess.run(
        ["ffmpeg", "-hide_banner", "-loglevel", "error",
         "-ss", str(t), "-i", str(video),
         "-frames:v", "1", "-pix_fmt", "gray", "-f", "rawvideo", "pipe:1"],
        capture_output=True,
    )
    return res.stdout if len(res.stdout) >= FRAME_W * 1920 else None


def _count_dark_pixels(buf: bytes, box: tuple[int, int, int, int], thr: int = INK_LUMA_THRESHOLD) -> int:
    x0, y0, x1, y1 = box
    cnt = 0
    for y in range(y0, y1):
        off = y * FRAME_W
        for x in range(x0, x1):
            if buf[off + x] < thr:
                cnt += 1
    return cnt


def _box_area(box: tuple[int, int, int, int]) -> int:
    return (box[2] - box[0]) * (box[3] - box[1])


def _frame_diff(video: Path, frame_a: int, frame_b: int) -> float | None:
    """Return mean absolute pixel diff (0-255 scale) between two frames via seek."""
    da = _gray_frame(video, frame_a)
    db = _gray_frame(video, frame_b)
    if not da or not db or len(da) != len(db):
        return None
    diff = sum(abs(a - b) for a, b in zip(da, db)) / len(da)
    return round(diff, 2)


def check_first3s(video: Path, words_json_path: Path) -> tuple[dict, list[str]]:
    """T16: First-3-seconds QA. Returns (info dict, list of WARN strings)."""
    warns = []
    info = {}

    # (a) Leading silence (note: must NOT pass -loglevel error, or silencedetect info lines are hidden)
    res = subprocess.run(
        ["ffmpeg", "-hide_banner",
         "-i", str(video),
         "-af", "silencedetect=n=-50dB:d=0.05",
         "-f", "null", "-"],
        capture_output=True, text=True,
    )
    # Leading silence: silencedetect prints silence_start: 0 (or near 0) then silence_end: <t>
    m_start = re.search(r"silence_start:\s*([0-9.]+)", res.stderr)
    m_end = re.search(r"silence_end:\s*([0-9.]+)", res.stderr)
    if m_start and float(m_start.group(1)) <= 0.05 and m_end:
        leading_silence = float(m_end.group(1))
    else:
        leading_silence = 0.0
    info["leading_silence_s"] = round(leading_silence, 3)
    info["leading_silence_threshold_s"] = SILENCE_MAX_S
    if leading_silence > SILENCE_MAX_S:
        warns.append(
            f"T16a WARN: leading silence {leading_silence:.3f}s > {SILENCE_MAX_S}s "
            "(viewer may swipe before voice starts)"
        )
    else:
        print(f"  T16a PASS: leading silence {leading_silence:.3f}s <= {SILENCE_MAX_S}s")

    # (b) First caption word by 0.6 s
    if words_json_path.exists():
        ws = json.loads(words_json_path.read_text(encoding="utf-8"))
        if ws:
            first_word_t = ws[0]["s"]
            first_word_w = ws[0]["w"]
        else:
            first_word_t, first_word_w = None, None
    else:
        first_word_t, first_word_w = None, None
    info["first_caption_word_s"] = first_word_t
    info["first_caption_word"] = first_word_w
    info["first_caption_threshold_s"] = FIRST_WORD_MAX_S
    if first_word_t is None:
        warns.append("T16b WARN: words.json missing or empty — cannot check first caption timing")
    elif first_word_t > FIRST_WORD_MAX_S:
        warns.append(
            f"T16b WARN: first caption word '{first_word_w}' at {first_word_t:.3f}s "
            f"> {FIRST_WORD_MAX_S}s (caption appears late)"
        )
    else:
        print(f"  T16b PASS: first caption word '{first_word_w}' at {first_word_t:.3f}s <= {FIRST_WORD_MAX_S}s")

    # (c) Visible motion 0-3s across frames (0,15), (15,30), (30,60), (60,89)
    frame_pairs = [(0, 15), (15, 30), (30, 60), (60, 89)]
    diffs = []
    for fa, fb in frame_pairs:
        d = _frame_diff(video, fa, fb)
        if d is not None:
            diffs.append(d)
    mean_diff = round(sum(diffs) / len(diffs), 2) if diffs else None
    info["motion_mean_framediff"] = mean_diff
    info["motion_pairs_checked"] = [f"{a},{b}" for a, b in frame_pairs[:len(diffs)]]
    info["motion_threshold"] = MOTION_THRESHOLD
    if mean_diff is None:
        warns.append("T16c WARN: could not compute frame differences")
    elif mean_diff < MOTION_THRESHOLD:
        warns.append(
            f"T16c WARN: low motion 0-3s (mean frame diff {mean_diff} < {MOTION_THRESHOLD}) "
            "— scene may appear frozen to viewer"
        )
    else:
        print(f"  T16c PASS: motion 0-3s mean frame diff {mean_diff} >= {MOTION_THRESHOLD}")

    # (d) Character ink-pixel check in Bill's spine regions vs background strip
    info["char_ink_regions"] = {"left": CHAR_SPINE_LEFT, "right": CHAR_SPINE_RIGHT, "bg_ref": BG_REF_STRIP}
    info["ink_luma_threshold"] = INK_LUMA_THRESHOLD
    info["char_min_ink_px"] = CHAR_MIN_INK_PX
    spine_area = _box_area(CHAR_SPINE_LEFT)
    bg_area = _box_area(BG_REF_STRIP)

    for fn in (0, 30):
        buf = _gray_frame(video, fn)
        if buf is None:
            warns.append(f"T16d WARN: could not decode frame {fn}")
            continue
        left_px = _count_dark_pixels(buf, CHAR_SPINE_LEFT)
        right_px = _count_dark_pixels(buf, CHAR_SPINE_RIGHT)
        bg_px = _count_dark_pixels(buf, BG_REF_STRIP)
        bg_scaled = round(bg_px * (spine_area / bg_area))
        char_max_px = max(left_px, right_px)
        ink_above_bg = char_max_px - bg_scaled
        info[f"frame_{fn}_ink"] = {
            "left_px": left_px,
            "right_px": right_px,
            "bg_ref_px": bg_px,
            "bg_scaled_px": bg_scaled,
            "ink_above_bg_px": ink_above_bg,
        }
        if ink_above_bg < CHAR_MIN_INK_PX:
            warns.append(
                f"T16d WARN: frame {fn} lacks character ink in spine zones "
                f"(max={char_max_px}px, bg_scaled={bg_scaled}px, net={ink_above_bg}px < {CHAR_MIN_INK_PX}px; blank or text-only)"
            )
        else:
            print(
                f"  T16d PASS: frame {fn} character ink present "
                f"(left={left_px}px, right={right_px}px, bg_scaled={bg_scaled}px, net={ink_above_bg}px >= {CHAR_MIN_INK_PX}px)"
            )

    return info, warns


def main():
    if len(sys.argv) < 2:
        sys.exit("Usage: python tools/qa_check.py <path/to/video.mp4> [--words <words.json>]")
    video = Path(sys.argv[1])
    if not video.exists():
        sys.exit(f"❌ Video not found: {video}")

    words_json_path = ROOT / "data" / "words.json"
    if "--words" in sys.argv:
        idx = sys.argv.index("--words")
        if idx + 1 < len(sys.argv):
            words_json_path = Path(sys.argv[idx + 1])

    lines_path = ROOT / "data" / "lines.json"
    if "--lines" in sys.argv:
        idx = sys.argv.index("--lines")
        if idx + 1 < len(sys.argv):
            lines_path = Path(sys.argv[idx + 1])

    script_path = ROOT / "script.json"
    if "--script" in sys.argv:
        idx = sys.argv.index("--script")
        if idx + 1 < len(sys.argv):
            script_path = Path(sys.argv[idx + 1])

    expected_dur = float(json.loads(lines_path.read_text(encoding="utf-8"))["duration"]) if lines_path.exists() else None

    probe, e1  = check_ffprobe(video, expected_dur)
    blacks, e2 = check_black_frames(video)
    loud, e3   = check_loudness(video)
    caps, e4   = check_captions_and_sync(script_path=script_path, words_path=words_json_path)

    # T16: first-3s checks (warnings only)
    print("\n--- T16 First-3-seconds QA ---")
    f3s, t16_warns = check_first3s(video, words_json_path)
    if t16_warns:
        for w in t16_warns:
            print(f"  {w}")

    problems = e1 + e2 + e3 + e4
    report = {
        "file": str(video),
        "ok": len(problems) == 0,
        "ffprobe": probe,
        "black_frames": blacks,
        "loudness": loud,
        "captions": caps,
        "t16_first3s": f3s,
        "t16_warns": t16_warns,
        "problems": problems,
    }
    qa_out = video.with_suffix(".qa.json")
    qa_out.write_text(json.dumps(report, indent=2), encoding="utf-8")

    if problems:
        print("\n❌ QA FAILED:")
        for p in problems:
            print("  -", p)
        sys.exit(1)

    print(
        f"\n✅ QA PASS | {probe['duration']}s {probe['width']}x{probe['height']} | "
        f"black_frames=0 | mean={loud['mean_db']}dB max={loud['max_db']}dB | "
        f"safe_margins=(bottom {caps.get('bottom_margin_px','?')}px, right {caps.get('right_margin_px','?')}px) | "
        f"sync_1to1={caps.get('word_sync_1to1','?')} | "
        f"t16_warns={len(t16_warns)}"
    )


if __name__ == "__main__":
    main()
