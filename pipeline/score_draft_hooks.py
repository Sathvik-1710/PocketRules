"""Score draft hooks using optional HOOKSCORE_PATH environment variable (graceful fallback if unset)."""
from __future__ import annotations

import json
import os
import pathlib
import subprocess
import sys


def main() -> int:
    draft_path = pathlib.Path("next_script_draft.json")
    if not draft_path.exists():
        print("HOOKSCORE: next_script_draft.json not found — skipping.")
        return 0

    raw_hookscore = os.environ.get("HOOKSCORE_PATH", "").strip()
    if not raw_hookscore:
        print("HOOKSCORE: set HOOKSCORE_PATH env var to path of hookscore.py to run external scorer (skipping).")
        return 0

    hookscore_path = pathlib.Path(raw_hookscore)
    if not hookscore_path.exists():
        print(f"HOOKSCORE: {hookscore_path} does not exist — skipping.")
        return 0

    draft = json.loads(draft_path.read_text(encoding="utf-8"))
    for i, item in enumerate(draft.get("scored_candidates", []), 1):
        print(f"--- CANDIDATE {i} ---")
        res = subprocess.run(
            [sys.executable, str(hookscore_path), "--hook", item["hook"]],
            capture_output=True, text=True, encoding="utf-8", errors="replace", timeout=30,
        )
        print((res.stdout or res.stderr).strip())
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
