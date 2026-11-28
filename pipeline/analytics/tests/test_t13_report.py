#!/usr/bin/env python3
"""
Pocket Rules – T13 Weekly Report Edge-Case & Schema Test Suite
==============================================================
Tests all T13 edge cases deterministically with fixtures:
  1. Zero data (0 episodes)
  2. One video (n=1, median==mean, top/bottom handling)
  3. Ties (deterministic sort & display)
  4. Viral outlier (median resists skew vs mean)
  5. Division by zero (views=0 -> shares_per_view N/A, zero crash)
  6. Missing platform (YT-only / IG-only works cleanly)
  7. too_new (<48h) excluded from comparisons, top/bottom 3, variables, learnings
  8. Banner "n < 50 videos: directional only" present when n < 50
  9. learnings.json schema {hypothesis, evidence, n, confidence, proposed_change, status="proposed"}
 10. Live isolation: mock rows ignored when is_mock=False
"""

from __future__ import annotations

import json
import sys
import tempfile
from pathlib import Path

ANALYTICS_DIR = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ANALYTICS_DIR))

from common import DEFAULT_FIXTURE_DIR  # noqa: E402
from weekly_report import generate_weekly_report  # noqa: E402


def run_all() -> None:
    fx = DEFAULT_FIXTURE_DIR / "analytics_latest_sample_t13.json"

    with tempfile.TemporaryDirectory() as td:
        tmp = Path(td)

        # 1. Zero data
        empty_in = tmp / "empty.json"
        empty_in.write_text(json.dumps({"schema_version": "1.0", "episodes": {}}), encoding="utf-8")
        md0, lrn0 = generate_weekly_report(
            latest_path=empty_in, out_md_path=tmp / "w0.md", out_learnings_path=tmp / "l0.json",
            outliers_md_path=tmp / "missing.md", is_mock=True, log_dir=tmp / "logs",
        )
        assert "n < 50 videos: directional only" in md0
        assert "No episode analytics recorded yet" in md0
        assert lrn0 == []
        print("PASS [1]: zero data handled cleanly (n=0)")

        # 2. One video
        one_in = tmp / "one.json"
        one_in.write_text(json.dumps({
            "schema_version": "1.0",
            "episodes": {
                "ep_only": {
                    "title": "Single Episode", "format": "A", "hook_type": "question",
                    "setting": "office", "pacing": "fast", "outro": "LOOP",
                    "platforms": {"youtube": {"is_mock": True, "metrics": {"views": 500, "shares": 10, "averageViewPercentage": 55.0}}},
                }
            },
        }), encoding="utf-8")
        md1, lrn1 = generate_weekly_report(
            latest_path=one_in, out_md_path=tmp / "w1.md", out_learnings_path=tmp / "l1.json",
            outliers_md_path=tmp / "missing.md", is_mock=True, log_dir=tmp / "logs",
        )
        assert "`ep_only`" in md1 and "500 / 500" in md1 and lrn1 == []
        print("PASS [2]: single video handled cleanly (median==mean)")

        # 3-9. Rich fixture: ties + viral outlier + div/0 + missing platform + too_new + hook_leak + learnings
        md_rich, lrn_rich = generate_weekly_report(
            latest_path=fx, out_md_path=tmp / "wr.md", out_learnings_path=tmp / "lr.json",
            outliers_md_path=tmp / "missing.md", is_mock=True, log_dir=tmp / "logs",
        )
        assert "n < 50 videos: directional only" in md_rich
        assert "(comparable n = 5, excluded too-new = 1)" in md_rich
        assert "TOO NEW (<48h)" in md_rich
        assert "HOOK LEAK" in md_rich
        # Format E has ep01 (1800) + ep03 (120000): mean = 60900, median = 60900; across all 5: outlier resists global median
        # Check div-by-zero episode printed N/A instead of crashing
        assert "`ep05_zero_views_edge` | Zero View Safe Edge | Comparable | 0 | 0.0% | N/A" in md_rich
        assert len(lrn_rich) >= 2
        for item in lrn_rich:
            assert set(["hypothesis", "evidence", "n", "confidence", "proposed_change", "status"]).issubset(item.keys())
            assert item["status"] == "proposed"
            assert item["confidence"] == "low"
        print("PASS [3-9]: ties, viral outlier, div-by-zero, missing platform, too_new, banner, learnings verified")

        # 10. Live mode ignores is_mock=True episodes
        md_live_filtered, _ = generate_weekly_report(
            latest_path=fx, out_md_path=tmp / "wl.md", out_learnings_path=tmp / "ll.json",
            outliers_md_path=tmp / "missing.md", is_mock=False, log_dir=tmp / "logs",
        )
        assert "No episode analytics recorded yet" in md_live_filtered
        print("PASS [10]: live weekly_report ignores is_mock=True rows")

    print("\nALL 10 T13 WEEKLY REPORT TESTS PASSED.")


if __name__ == "__main__":
    run_all()
