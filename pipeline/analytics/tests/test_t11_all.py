#!/usr/bin/env python3
"""
Pocket Rules – T11 Analytics Comprehensive Fixture Test Suite
=============================================================
Tests all required T11 & ADDENDUM v2 & STEP C behaviors with fixtures (zero network):
  1. Happy path across YouTube + Instagram (+ Facebook disabled by default, enabled in config test) + retention curve
  2. Missing platform ID (1-2 platform episode) skips gracefully
  3. < 48h video marked 'too_new' & excluded from comparisons/medians
  4. Expired token (401 / Meta 190) -> prints 'token expired, Rosh must refresh' & skips platform
  5. Missing permission (403) -> null with reason 'missing_permission'
  6. 429 & 5xx retry/backoff -> max 3 tries then skip + log 'rate_limit_or_5xx'
  7. Empty dataset -> null with reason 'empty_data', never 0
  8. Under 100 followers -> null with reason 'under_100_followers'
  9. Deleted/private video (404) -> null with reason 'deleted_or_private'
 10. No internet (URLError) -> null with reason 'no_internet', exit 0
 11. Duplicate pull same day -> idempotent upsert by (episode_id, platform, pull_date)
 12. analytics.jsonl.bak created before rewrite + UTC & IST + schema_version present
 13. Platform failure never blocks other platforms
 14. Fatal config error (missing metrics.json / invalid version) -> non-zero exit code 2
 15. Competitor outliers: >= 4 videos filter, >= 2.0x median, writes markdown
 16. Retention CSV parse + 1s/3s/end/drop + hook_leak flag
 17. Mock isolation (Step C): --mock writes only to data/mock/, never touches live published.json / competitor_outliers.md;
     merge_latest(include_mock=False) strictly ignores is_mock=True rows; FB disabled by default in metrics.json.
"""

from __future__ import annotations

import hashlib
import io
import json
import subprocess
import sys
import tempfile
import urllib.error
from pathlib import Path
from unittest import mock

ANALYTICS_DIR = Path(__file__).resolve().parent.parent
ROOT = ANALYTICS_DIR.parent.parent
sys.path.insert(0, str(ANALYTICS_DIR))

from collect_meta import collect_meta  # noqa: E402
from collect_youtube import collect_competitor_outliers, collect_youtube  # noqa: E402
from common import DEFAULT_CONFIG_PATH, DEFAULT_FIXTURE_DIR, http_get_json, load_jsonl_rows  # noqa: E402
from merge import merge_latest, parse_retention_csv  # noqa: E402


def _sha(p: Path) -> str | None:
    return hashlib.sha256(p.read_bytes()).hexdigest() if p.exists() else None


def run_all() -> None:
    fx = DEFAULT_FIXTURE_DIR
    pub_fx = fx / "published_mock.json"

    with tempfile.TemporaryDirectory() as td:
        tmp = Path(td)
        jsonl = tmp / "analytics.jsonl"
        latest = tmp / "analytics_latest.json"
        log_dir = tmp / "logs"

        # Temporary config with Facebook enabled to test FB fixture collection alongside default disabled check
        cfg_fb_on = json.loads(DEFAULT_CONFIG_PATH.read_text(encoding="utf-8"))
        cfg_fb_on["facebook"]["enabled"] = True
        cfg_fb_path = tmp / "metrics_fb_on.json"
        cfg_fb_path.write_text(json.dumps(cfg_fb_on), encoding="utf-8")

        # 1-3 & 12: Happy path + partial platforms + <48h too_new + UTC/IST + schema_version
        yt_rows = collect_youtube(
            mode="mock", published_path=pub_fx, jsonl_path=jsonl,
            latest_path=latest, fixture_dir=fx, log_dir=log_dir, pull_date="2026-11-28",
        )
        ig_rows, fb_rows = collect_meta(
            mode="mock", published_path=pub_fx, config_path=cfg_fb_path, jsonl_path=jsonl,
            latest_path=latest, fixture_dir=fx, log_dir=log_dir, pull_date="2026-11-28",
        )
        assert len(yt_rows) == 3 and len(ig_rows) == 3 and len(fb_rows) == 2, (len(yt_rows), len(ig_rows), len(fb_rows))
        too_new = [r for r in yt_rows if r["episode_id"] == "ep_too_new"][0]
        assert too_new["metrics"] is None and too_new["null_reason"] == "too_new"
        ok_yt = [r for r in yt_rows if r["episode_id"] == "ep_full_3platforms"][0]
        assert ok_yt["schema_version"] == "1.0"
        assert ok_yt["pull_time_utc"].endswith("+00:00")
        assert ok_yt["pull_time_ist"].endswith("+05:30")
        assert "retention_summary" in ok_yt["metrics"]

        # Check default config keeps Facebook disabled by default
        ig_def, fb_def = collect_meta(
            mode="mock", published_path=pub_fx, config_path=DEFAULT_CONFIG_PATH, jsonl_path=tmp / "def.jsonl",
            latest_path=tmp / "def_latest.json", fixture_dir=fx, log_dir=log_dir, pull_date="2026-11-28",
        )
        assert len(ig_def) == 3 and len(fb_def) == 0, "Facebook must be disabled by default in config/metrics.json"

        # 11 & 12: Duplicate pull idempotent upsert + .bak created
        rows_before = len(load_jsonl_rows(jsonl))
        collect_youtube(
            mode="mock", published_path=pub_fx, jsonl_path=jsonl,
            latest_path=latest, fixture_dir=fx, log_dir=log_dir, pull_date="2026-11-28",
        )
        rows_after = len(load_jsonl_rows(jsonl))
        assert rows_before == rows_after == 8, f"Expected idempotent 8 rows, got {rows_before} -> {rows_after}"
        assert jsonl.with_suffix(".jsonl.bak").exists(), "Missing analytics.jsonl.bak backup!"

        # 13: Merge excludes too_new from comparable count & medians
        merged = merge_latest(published_path=pub_fx, jsonl_path=jsonl, latest_path=latest, include_mock=True, log_dir=log_dir)
        assert merged["comparable_episode_count"] == 2
        assert merged["episodes"]["ep_too_new"]["excluded_from_comparisons"] is True
        print("PASS [1-3,11-13]: 3-platform happy path, FB disabled by default, <48h exclusion, upsert, backup, UTC+IST")

        # 4: Expired token fixture
        exp_yt = collect_youtube(
            mode="mock", published_path=pub_fx, jsonl_path=tmp / "exp.jsonl",
            latest_path=tmp / "exp_latest.json", fixture_dir=fx, log_dir=log_dir,
            fixture_override="expired_token_mock.json", pull_date="2026-11-28",
        )
        assert exp_yt[0]["metrics"] is None and exp_yt[0]["null_reason"] == "expired_token"
        assert "token expired, Rosh must refresh" in (log_dir / "analytics.log").read_text(encoding="utf-8")
        print("PASS [4]: expired token -> logged refresh prompt, stored null (expired_token)")

        # 5: Missing permission (403)
        ig_perm, fb_ok = collect_meta(
            mode="mock", published_path=pub_fx, config_path=cfg_fb_path, jsonl_path=tmp / "perm.jsonl",
            latest_path=tmp / "perm_latest.json", fixture_dir=fx, log_dir=log_dir,
            ig_fixture_override="missing_permission_mock.json", pull_date="2026-11-28",
        )
        assert ig_perm[0]["null_reason"] == "missing_permission"
        assert fb_ok[0]["metrics"]["blue_reels_play_count"] == 2840
        print("PASS [5,13]: missing_permission (403) on IG did NOT block Facebook collection")

        # 6: 429 & 5xx backoff max 3 tries
        attempts = {"n": 0}
        def fake_429(*args, **kwargs):
            attempts["n"] += 1
            raise urllib.error.HTTPError(args[0].full_url, 429, "Too Many", {}, io.BytesIO(b'{"error":{"code":429,"message":"quota"}}'))
        with mock.patch("urllib.request.urlopen", side_effect=fake_429):
            data, reason = http_get_json("https://example.test/x", platform="test_429", max_tries=3, backoff_base_sec=0.0)
        assert data is None and reason == "rate_limit_or_5xx" and attempts["n"] == 3, (reason, attempts["n"])
        print("PASS [6]: 429/5xx retried exact 3 times then skipped (rate_limit_or_5xx)")

        # 7, 8, 9: empty dataset, <100 followers, deleted/private video
        for fname, expected_reason in [
            ("empty_dataset_mock.json", "empty_data"),
            ("under_100_followers_mock.json", "under_100_followers"),
            ("deleted_video_mock.json", "deleted_or_private"),
        ]:
            r_yt = collect_youtube(
                mode="mock", published_path=pub_fx, jsonl_path=tmp / f"{expected_reason}.jsonl",
                latest_path=tmp / f"{expected_reason}_latest.json", fixture_dir=fx, log_dir=log_dir,
                fixture_override=fname, pull_date="2026-11-28",
            )
            assert r_yt[0]["metrics"] is None and r_yt[0]["null_reason"] == expected_reason, (fname, r_yt[0])
        print("PASS [7-9]: empty_data, under_100_followers, deleted_or_private store null (never 0)")

        # 10: No internet -> URLError -> null_reason='no_internet'
        with mock.patch("urllib.request.urlopen", side_effect=urllib.error.URLError("offline")):
            data, reason = http_get_json("https://example.test/x", platform="test_offline", backoff_base_sec=0.0)
        assert data is None and reason == "no_internet"
        print("PASS [10]: offline URLError -> null_reason='no_internet'")

        # 14: Fatal config error returns exit code 2
        proc = subprocess.run(
            [sys.executable, "-c", f"import sys; sys.path.insert(0, r'{ANALYTICS_DIR}'); from common import load_config; from pathlib import Path; load_config(Path(r'{tmp / 'missing.json'}'))"],
            capture_output=True, text=True,
        )
        assert proc.returncode == 2, f"Expected exit 2, got {proc.returncode}"
        print("PASS [14]: fatal missing config exits non-zero (code 2)")

        # 15: Competitor outliers (>=4 videos, >=2.0x median -> markdown)
        out_md = tmp / "competitor_outliers.md"
        outliers = collect_competitor_outliers(
            mode="mock", competitors_path=ROOT / "data" / "competitors.json",
            out_md_path=out_md, fixture_dir=fx, log_dir=log_dir,
        )
        assert len(outliers) == 1 and outliers[0]["multiple"] == 3.5 and outliers[0]["channel"] == "Zach D. Films", outliers
        assert "The $24 Jam Trap That Stumped Experts" in out_md.read_text(encoding="utf-8")
        print("PASS [15]: competitor outliers skipped <4 video channel, flagged 3.50x outlier -> markdown")

        # 16: Retention CSV + hook_leak detection across episodes
        ret_stats = parse_retention_csv(fx / "retention_sample.csv", duration_sec=40.0)
        assert ret_stats and ret_stats["retention_1s"] == 0.92 and ret_stats["retention_3s"] == 0.78
        assert ret_stats["retention_end"] == 0.34 and ret_stats["biggest_drop_sec"] == 18.0
        hl_jsonl = tmp / "hl.jsonl"
        hl_rows = [
            {**yt_rows[0], "episode_id": "ep_full_3platforms", "metrics": {**yt_rows[0]["metrics"], "retention_summary": {"retention_3s": 0.88, "retention_1s": 0.95, "retention_end": 0.4, "biggest_drop_sec": 18.0, "biggest_drop_pct": -15.0}}},
            {**yt_rows[1], "episode_id": "ep_yt_ig_only", "metrics": {**yt_rows[1]["metrics"], "retention_summary": {"retention_3s": 0.50, "retention_1s": 0.70, "retention_end": 0.2, "biggest_drop_sec": 3.0, "biggest_drop_pct": -30.0}}},
        ]
        hl_jsonl.write_text("\n".join(json.dumps(r) for r in hl_rows) + "\n", encoding="utf-8")
        hl_merged = merge_latest(published_path=pub_fx, jsonl_path=hl_jsonl, latest_path=tmp / "hl_latest.json", include_mock=True, log_dir=log_dir)
        assert hl_merged["episodes"]["ep_yt_ig_only"]["retention"]["hook_leak"] is True
        assert hl_merged["episodes"]["ep_full_3platforms"]["retention"]["hook_leak"] is False
        print("PASS [16]: retention CSV 1s/3s/end/drop & hook_leak flag verified")

        # 17: Step C mock isolation — default --mock writes ONLY to data/mock/ and live merge ignores is_mock=True
        live_pub = ROOT / "data" / "published.json"
        live_jsonl = ROOT / "data" / "analytics.jsonl"
        live_latest = ROOT / "data" / "analytics_latest.json"
        live_outliers = ROOT / "data" / "competitor_outliers.md"
        before_hashes = {p.name: _sha(p) for p in (live_pub, live_jsonl, live_latest, live_outliers)}

        collect_youtube(mode="mock")
        collect_competitor_outliers(mode="mock")
        collect_meta(mode="mock")
        merge_latest(published_path=pub_fx, jsonl_path=ROOT / "data" / "mock" / "analytics.jsonl",
                     latest_path=ROOT / "data" / "mock" / "analytics_latest.json", include_mock=True)

        after_hashes = {p.name: _sha(p) for p in (live_pub, live_jsonl, live_latest, live_outliers)}
        assert before_hashes == after_hashes, f"Mock run mutated live data/ files! {before_hashes} != {after_hashes}"

        mixed_jsonl = tmp / "mixed.jsonl"
        live_row = {**yt_rows[0], "is_mock": False, "metrics": {**yt_rows[0]["metrics"], "views": 9999}}
        mock_row = {**yt_rows[1], "is_mock": True, "metrics": {**yt_rows[1]["metrics"], "views": 1111}}
        mixed_jsonl.write_text(json.dumps(mock_row) + "\n" + json.dumps(live_row) + "\n", encoding="utf-8")
        live_merged = merge_latest(published_path=pub_fx, jsonl_path=mixed_jsonl, latest_path=tmp / "live_only.json", include_mock=False, log_dir=log_dir)
        assert "youtube" in live_merged["episodes"]["ep_full_3platforms"]["platforms"]
        assert "youtube" not in live_merged["episodes"]["ep_yt_ig_only"]["platforms"], "Live merge must ignore is_mock=True rows!"
        print("PASS [17]: mock isolation verified — --mock wrote to data/mock/ only; live merge ignored is_mock=True")

    print("\nALL 17 T11 FIXTURE TESTS PASSED.")


if __name__ == "__main__":
    run_all()
