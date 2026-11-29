#!/usr/bin/env python3
"""Unified YT + Meta Weekly Experiment Loop Tests (`pipeline/analytics/tests/test_weekly_loop.py`)."""

from __future__ import annotations

import json
import sys
import tempfile
from datetime import datetime, timedelta, timezone
from pathlib import Path

from unittest import mock

ANALYTICS_DIR = Path(__file__).resolve().parent.parent
ROOT = ANALYTICS_DIR.parent.parent
sys.path.insert(0, str(ANALYTICS_DIR))

import collect_meta as cm  # noqa: E402
from collect_meta import check_meta_connection, setup_and_verify_meta  # noqa: E402
from common import DEFAULT_PUBLISHED_PATH, save_jsonl_and_latest  # noqa: E402
from merge import import_studio_shorts_csv, merge_latest  # noqa: E402
from weekly_report import DEFAULT_EXPERIMENTS, evaluate_experiment, generate_weekly_report  # noqa: E402


def _make_ep_row(ep_id: str, variant: str, dur: int, yt_v: int, yt_pct: float, yt_subs: int, ig_v: int, ig_sh: int, ig_skip: float, age_d: int = 8, is_paid: bool = False) -> tuple[dict, list[dict]]:
    posted = datetime.now(timezone.utc) - timedelta(days=age_d)
    pub_entry = {
        "episode_id": ep_id,
        "youtube_id": f"yt_{ep_id}"[:11].ljust(11, "x"),
        "instagram_media_id": f"178{abs(hash(ep_id)) % 10**9}",
        "posted_at_utc": posted.isoformat(),
        "posted_at_ist": posted.isoformat(),
        "title": ep_id,
        "duration_sec": dur,
        "experiment_id": "exp_ab_hook",
        "variant": variant,
        "is_paid": is_paid,
    }
    t48 = (posted + timedelta(hours=50)).isoformat()
    t7d = (posted + timedelta(hours=170)).isoformat()
    rows = [
        {
            "episode_id": ep_id, "platform": "youtube", "pull_date": t48[:10], "pull_time_utc": t48,
            "is_mock": True, "null_reason": None,
            "metrics": {"views": int(yt_v * 0.6), "averageViewPercentage": yt_pct, "shares": 5, "subscribersGained": yt_subs},
        },
        {
            "episode_id": ep_id, "platform": "youtube", "pull_date": t7d[:10], "pull_time_utc": t7d,
            "is_mock": True, "null_reason": None,
            "metrics": {"views": yt_v, "averageViewPercentage": yt_pct, "shares": 10, "subscribersGained": yt_subs},
        },
        {
            "episode_id": ep_id, "platform": "instagram", "pull_date": t48[:10], "pull_time_utc": t48,
            "is_mock": True, "null_reason": None,
            "metrics": {"views": int(ig_v * 0.6), "shares": max(1, ig_sh // 2), "reels_skip_rate": ig_skip},
        },
        {
            "episode_id": ep_id, "platform": "instagram", "pull_date": t7d[:10], "pull_time_utc": t7d,
            "is_mock": True, "null_reason": None,
            "metrics": {"views": ig_v, "shares": ig_sh, "reels_skip_rate": ig_skip},
        },
    ]
    return pub_entry, rows


def run_all() -> None:
    # 1. Live Week-1 Baseline Verification in data/published.json & experiments.json
    pub_live = json.loads(DEFAULT_PUBLISHED_PATH.read_text(encoding="utf-8"))
    exp_live = json.loads(DEFAULT_EXPERIMENTS.read_text(encoding="utf-8"))
    assert exp_live["active_experiment_id"] == "exp_w1_baseline"
    for ep in ("q09_free-shipping", "q10_decoy-pricing", "q11_free-trial-trap", "q12_left-digit-bias", "q13_pain-of-paying", "q14_default-tip-screen", "q15_anchoring-sale"):
        assert pub_live[ep]["experiment_id"] == "exp_w1_baseline"
        assert pub_live[ep]["variant"] == "A"
        assert pub_live[ep]["is_paid"] is False
        assert len(pub_live[ep]["youtube_id"]) == 11
    st = check_meta_connection()
    assert "meta_token_present" in st and "instagram_enabled" in st
    print("PASS [1]: Week 1 scheduled Shorts registered in baseline experiment + Meta check works")

    with tempfile.TemporaryDirectory() as td:
        tmp = Path(td)
        pub_p = tmp / "published.json"
        jsonl_p = tmp / "analytics.jsonl"
        latest_p = tmp / "analytics_latest.json"
        exp_p = tmp / "experiments.json"
        verdicts_d = tmp / "verdicts"

        # 2. Verify 48h + 7d snapshots, Studio CSV import, outlier removal, INCONCLUSIVE (<7), and KEEP (>=7)
        pub_dict = {"_note": "test"}
        all_rows: list[dict] = []
        # 7 valid A + 1 wrong-length A + 1 paid A
        for i in range(7):
            e, rs = _make_ep_row(f"a_{i}", "A", 25, 1000, 60.0, 4, 2000, 40, 0.35)
            pub_dict[f"a_{i}"] = e
            all_rows.extend(rs)
        e_len, rs_len = _make_ep_row("a_long", "A", 45, 5000, 70.0, 20, 4000, 80, 0.25)
        e_paid, rs_paid = _make_ep_row("a_paid", "A", 25, 9000, 70.0, 20, 4000, 80, 0.25, is_paid=True)
        pub_dict["a_long"] = e_len
        pub_dict["a_paid"] = e_paid
        all_rows.extend(rs_len + rs_paid)

        # Initially 6 valid B -> must say INCONCLUSIVE
        for i in range(6):
            e, rs = _make_ep_row(f"b_{i}", "B", 26, 1500, 72.0, 6, 3200, 70, 0.28)
            pub_dict[f"b_{i}"] = e
            all_rows.extend(rs)
        # 1 massive viral outlier in B -> removed -> B remains 6 -> STILL INCONCLUSIVE
        e_out, rs_out = _make_ep_row("b_outlier", "B", 26, 250000, 75.0, 500, 10000, 200, 0.20)
        pub_dict["b_outlier"] = e_out
        all_rows.extend(rs_out)

        pub_p.write_text(json.dumps(pub_dict, indent=2), encoding="utf-8")
        save_jsonl_and_latest(all_rows, jsonl_path=jsonl_p, latest_path=latest_p)

        # Studio Shorts viewed-vs-swiped CSV test
        scsv = tmp / "studio_shorts.csv"
        scsv.write_text(
            "Content,Stayed to watch (%)\n" + f"{pub_dict['b_0']['youtube_id']},68.5%\n",
            encoding="utf-8",
        )
        imp = import_studio_shorts_csv(scsv, published_path=pub_p, jsonl_path=jsonl_p, latest_path=latest_p)
        assert len(imp) == 1 and imp[0]["metrics"]["viewed_vs_swiped_pct"] == 68.5

        exp_data = json.loads(json.dumps(exp_live))
        exp_data["active_experiment_id"] = "exp_ab_hook"
        exp_data["experiments"]["exp_ab_hook"] = {
            "name": "Hook A vs B",
            "week_label": "week02",
            "hypothesis": "Bold open loop beats neutral question on YT + IG",
            "variable_changed": "hook_style",
            "target_metric": "youtube_avg_pct",
            "win_threshold_pct": 10.0,
            "length_band_sec": [18, 32],
        }
        exp_p.write_text(json.dumps(exp_data, indent=2), encoding="utf-8")

        latest = merge_latest(published_path=pub_p, jsonl_path=jsonl_p, latest_path=latest_p, include_mock=True)
        assert "48h" in latest["episodes"]["a_0"]["snapshots"]["youtube"]
        assert "7d" in latest["episodes"]["a_0"]["snapshots"]["youtube"]
        assert "48h" in latest["episodes"]["a_0"]["snapshots"]["instagram"]
        assert "7d" in latest["episodes"]["a_0"]["snapshots"]["instagram"]
        assert latest["episodes"]["b_0"]["viewed_vs_swiped_pct"] == 68.5

        md_inc, _ = generate_weekly_report(
            latest_path=latest_p, out_md_path=tmp / "w_inc.md", out_learnings_path=tmp / "l_inc.json",
            outliers_md_path=tmp / "missing.md", is_mock=True, experiments_path=exp_p, verdicts_dir=verdicts_d,
        )
        assert "Verdict (`INCONCLUSIVE`)" in md_inc
        assert "b_outlier" in md_inc
        assert "length_45s_outside_18-32s" in md_inc
        assert "paid_views" in md_inc
        assert "Monthly Projection Table (Low / Base / High)" in md_inc
        print("PASS [2]: 48h/7d YT+Meta snapshots, Studio CSV, Verify 1 outlier/length/paid filters, INCONCLUSIVE verified")

        # 3. Add 7th & 8th valid B -> outlier filtered leaving 7 valid B -> KEEP verdict + verdicts/week02.md
        e_b6, rs_b6 = _make_ep_row("b_6", "B", 26, 1600, 73.0, 7, 3400, 75, 0.27)
        pub_dict["b_6"] = e_b6
        pub_p.write_text(json.dumps(pub_dict, indent=2), encoding="utf-8")
        save_jsonl_and_latest(rs_b6, jsonl_path=jsonl_p, latest_path=latest_p)
        merge_latest(published_path=pub_p, jsonl_path=jsonl_p, latest_path=latest_p, include_mock=True)
        md_keep, _ = generate_weekly_report(
            latest_path=latest_p, out_md_path=tmp / "w_keep.md", out_learnings_path=tmp / "l_keep.json",
            outliers_md_path=tmp / "missing.md", is_mock=True, experiments_path=exp_p, verdicts_dir=verdicts_d,
        )
        assert "Verdict (`KEEP`)" in md_keep
        assert (verdicts_d / "week02.md").exists()

        # 4. Guardrail drop (> 10% drop in IG shares/view) triggers REVERT
        res_bad_ig = evaluate_experiment([
            *[{"episode_id": f"ga_{i}", "excluded": False, "is_7d_mature": True, "is_paid": False, "duration_sec": 25,
               "experiment_id": "exp_ab_hook", "variant": "A", "yt_views": 1000, "yt_avg_pct": 60.0, "yt_subs_per_1k": 4.0,
               "yt_spv": 0.01, "viewed_vs_swiped_pct": None, "ig_views": 2000, "ig_skip_rate": 0.3, "ig_spv": 0.02, "primary_views": 1000}
              for i in range(7)],
            *[{"episode_id": f"gb_{i}", "excluded": False, "is_7d_mature": True, "is_paid": False, "duration_sec": 25,
               "experiment_id": "exp_ab_hook", "variant": "B", "yt_views": 1100, "yt_avg_pct": 70.0, "yt_subs_per_1k": 4.0,
               "yt_spv": 0.01, "viewed_vs_swiped_pct": None, "ig_views": 2000, "ig_skip_rate": 0.3, "ig_spv": 0.01, "primary_views": 1100}
              for i in range(7)],
        ], exp_data)
        assert res_bad_ig["verdict"] == "REVERT"
        assert "IG shares/view dropped" in res_bad_ig["verdict_reason"]
        print("PASS [3]: Verify 2 KEEP + Meta guardrail REVERT + verdicts/week02.md + YPP table verified")

        # 5. Meta token sanity, --setup auto-discovery (IG+FB), and live FB auto-enablement
        sec_dir = tmp / "secrets"
        sec_dir.mkdir()
        (sec_dir / "meta_token.txt").write_text('"short"', encoding="utf-8")
        bad_chk = check_meta_connection(published_path=pub_p, secrets_dir=sec_dir)
        assert not bad_chk["meta_token_format_ok"] and bad_chk["meta_token_issues"]

        fake_tok = "EAA" + ("x" * 80)
        (sec_dir / "meta_token.txt").write_text(fake_tok, encoding="utf-8")

        def fake_graph(url: str, platform: str = "meta", **_kw):
            if "/me/permissions" in url:
                return {"data": [{"permission": p, "status": "granted"} for p in (
                    "instagram_basic", "instagram_manage_insights", "pages_show_list", "pages_read_engagement", "read_insights"
                )]}, None
            if "/me/accounts" in url:
                return {"data": [{
                    "id": "99887766", "name": "Pocket Rules Page", "access_token": "EAAPAGE" + ("y" * 80),
                    "instagram_business_account": {"id": "178414000011", "username": "pocketrules"},
                }]}, None
            if "/me?" in url:
                return {"id": "123", "name": "Roshan"}, None
            if "/media?" in url or "/videos?" in url:
                return {"data": [{"id": "1"}]}, None
            if "/insights?" in url:
                return {"data": [{"name": "views", "values": [{"value": 1200}]}]}, None
            if "/video_insights?" in url:
                return {"data": [{"name": "blue_reels_play_count", "values": [{"value": 900}]}]}, None
            return None, "unexpected"

        with mock.patch.object(cm, "http_get_json", side_effect=fake_graph):
            setup_res = setup_and_verify_meta(save=True, secrets_dir=sec_dir, log_dir=tmp / "logs")
            assert setup_res["ok"] and setup_res["ig_live_read_ok"] and setup_res["fb_live_read_ok"]
            assert (sec_dir / "ig_user_id.txt").read_text(encoding="utf-8").strip() == "178414000011"
            assert (sec_dir / "fb_page_id.txt").read_text(encoding="utf-8").strip() == "99887766"
            ready_chk = check_meta_connection(published_path=pub_p, secrets_dir=sec_dir)
            assert ready_chk["facebook_live_ready"] is True and ready_chk["facebook_enabled_default"] is False

            # Live collect_meta now collects BOTH Instagram AND auto-enabled Facebook into the same JSONL
            pub_meta = json.loads(pub_p.read_text(encoding="utf-8"))
            pub_meta["a_0"]["facebook_video_id"] = "555666777"
            pub_p.write_text(json.dumps(pub_meta), encoding="utf-8")
            ig_live, fb_live = cm.collect_meta(
                mode="live", published_path=pub_p, jsonl_path=tmp / "m_live.jsonl",
                latest_path=tmp / "m_latest.json", log_dir=tmp / "logs", secrets_dir=sec_dir,
            )
            assert len(ig_live) >= 1 and len(fb_live) == 1 and fb_live[0]["metrics"]["blue_reels_play_count"] == 900
        print("PASS [4]: Meta token check, --setup IG+FB discovery, and auto-enabled live FB verified")

    print("\nALL UNIFIED YT+META WEEKLY LOOP TESTS PASSED.")


if __name__ == "__main__":
    run_all()
