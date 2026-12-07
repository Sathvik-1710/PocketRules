"""Semantic bed/SFX wrapper delegating directly to audio_engine.py (zero synthetic pizzicato fallback)."""
from __future__ import annotations

import sys
from pathlib import Path

TOOLS_DIR = Path(__file__).resolve().parent
if str(TOOLS_DIR) not in sys.path:
    sys.path.insert(0, str(TOOLS_DIR))

from audio_engine import build_bed_and_qc  # noqa: E402


def main() -> int:
    if len(sys.argv) < 2:
        print("Usage: python mix_sfx.py <video_id>", file=sys.stderr)
        return 2
    return build_bed_and_qc(sys.argv[1], bed_only=True)


if __name__ == "__main__":
    sys.exit(main())
