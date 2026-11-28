#!/usr/bin/env python3
"""
Pocket Rules – T16 End-to-End Bad Video Fixture Test (`tools/test_t16_fixtures.py`)
=====================================================================================
Generates real temporary MP4 + words.json fixtures with ffmpeg lavfi (no variable
overrides inside qa_check.py) and invokes `tools/qa_check.py` directly:
  1. Blank white video (5s, #F2F2F0 paper) + 0.5s leading silence + words.json first word at 0.9s
     -> expects T16a WARN (leading silence 0.5s), T16b WARN (0.9s), T16c WARN (static 0.0), T16d WARN (0 ink px)
  2. Text-only frame video (5s, dark headline at y=350 + caption at y=1450, zero character around spine)
     -> expects T16d WARN (no character ink in spine zones) while keeping exit code 0 (warnings only)
"""

from __future__ import annotations

import json
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
QA_SCRIPT = ROOT / "tools" / "qa_check.py"


def build_blank_silent_video(out_mp4: Path) -> None:
    """5s 1080x1920 30fps paper-white video with 0.5s leading silence + 440Hz tone."""
    subprocess.run(
        [
            "ffmpeg", "-y", "-hide_banner", "-loglevel", "error",
            "-f", "lavfi", "-i", "color=c=0xF2F2F0:s=1080x1920:r=30:d=5",
            "-f", "lavfi", "-i", "anullsrc=r=48000:cl=stereo:d=0.5",
            "-f", "lavfi", "-i", "sine=frequency=440:sample_rate=48000:duration=4.5",
            "-filter_complex", "[1:a][2:a]concat=n=2:v=0:a=1[aout]",
            "-map", "0:v", "-map", "[aout]",
            "-c:v", "libx264", "-pix_fmt", "yuv420p",
            "-c:a", "aac", "-b:a", "192k",
            str(out_mp4),
        ],
        check=True,
    )


def build_text_only_video(out_mp4: Path) -> None:
    """5s 1080x1920 paper video with headline text (y=350) + caption text (y=1450) but NO character."""
    vf = (
        "drawbox=x=80:y=300:w=920:h=160:color=black:t=fill,"
        "drawbox=x=180:y=1420:w=720:h=120:color=black:t=fill"
    )
    # Try drawtext if available, fallback cleanly to dark text-region bars outside character spine y=620..1250
    subprocess.run(
        [
            "ffmpeg", "-y", "-hide_banner", "-loglevel", "error",
            "-f", "lavfi", "-i", "color=c=0xF2F2F0:s=1080x1920:r=30:d=5",
            "-f", "lavfi", "-i", "sine=frequency=440:sample_rate=48000:duration=5",
            "-vf", vf,
            "-c:v", "libx264", "-pix_fmt", "yuv420p",
            "-c:a", "aac", "-b:a", "192k",
            str(out_mp4),
        ],
        check=True,
    )


def main() -> int:
    with tempfile.TemporaryDirectory() as td:
        tmp = Path(td)
        lines_5s = tmp / "lines_5s.json"
        lines_5s.write_text(json.dumps({"duration": 5.0}), encoding="utf-8")
        script_late = tmp / "script_late.json"
        script_late.write_text(json.dumps({"lines": [{"text": "Wait"}]}), encoding="utf-8")
        script_ok = tmp / "script_ok.json"
        script_ok.write_text(json.dumps({"lines": [{"text": "Now"}]}), encoding="utf-8")

        # Fixture 1: blank paper + 0.5s leading silence + 0.9s first word
        blank_mp4 = tmp / "bad_blank_silent.mp4"
        late_words = tmp / "words_late.json"
        late_words.write_text(json.dumps([{"w": "Wait", "s": 0.9, "e": 1.3}]), encoding="utf-8")
        build_blank_silent_video(blank_mp4)

        print("=== T16 End-to-End Fixture 1: blank white + 0.5s leading silence + 0.9s words.json ===")
        r1 = subprocess.run(
            [sys.executable, str(QA_SCRIPT), str(blank_mp4),
             "--words", str(late_words), "--lines", str(lines_5s), "--script", str(script_late)],
            capture_output=True, text=True,
        )
        print(r1.stdout)
        if r1.stderr:
            print(r1.stderr)
        assert r1.returncode == 0, f"T16 warns must be warnings-only (exit 0), got {r1.returncode}"
        assert "T16a WARN:" in r1.stdout, "Missing T16a WARN"
        assert "T16b WARN:" in r1.stdout, "Missing T16b WARN"
        assert "T16c WARN:" in r1.stdout, "Missing T16c WARN"
        assert "T16d WARN: frame 0" in r1.stdout and "T16d WARN: frame 30" in r1.stdout, "Missing T16d WARN"

        # Fixture 2: text-only (dark headline y=300..460 & dark caption y=1420..1540, no character)
        text_mp4 = tmp / "bad_text_only.mp4"
        ok_words = tmp / "words_ok.json"
        ok_words.write_text(json.dumps([{"w": "Now", "s": 0.05, "e": 0.4}]), encoding="utf-8")
        build_text_only_video(text_mp4)

        print("=== T16 End-to-End Fixture 2: text-only regions (no character ink in spine) ===")
        r2 = subprocess.run(
            [sys.executable, str(QA_SCRIPT), str(text_mp4),
             "--words", str(ok_words), "--lines", str(lines_5s), "--script", str(script_ok)],
            capture_output=True, text=True,
        )
        print(r2.stdout)
        assert r2.returncode == 0, f"T16 warns must be warnings-only (exit 0), got {r2.returncode}"
        assert "T16d WARN: frame 0" in r2.stdout and "T16d WARN: frame 30" in r2.stdout, "Text-only video should warn T16d!"

    print("ALL T16 END-TO-END LAVFI FIXTURE ASSERTIONS PASSED.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
