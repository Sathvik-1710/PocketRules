#!/usr/bin/env python3
"""Tests for automated YouTube Tier-1 & Meta (FB + IG) Reels publishing (`tools/youtube_upload.py`, `tools/meta_upload.py`)."""

from __future__ import annotations

import json
import subprocess
import sys
import tempfile
from datetime import datetime, timedelta, timezone
from pathlib import Path
from unittest import mock

ROOT = Path(__file__).resolve().parents[3]
TOOLS_DIR = ROOT / "tools"
ANALYTICS_DIR = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(TOOLS_DIR))
sys.path.insert(0, str(ANALYTICS_DIR))

import meta_upload as mu  # noqa: E402
import youtube_upload as yu  # noqa: E402
import collect_meta as cm  # noqa: E402


class _FakeResp:
    def __init__(self, status_code: int, payload: dict):
        self.status_code = status_code
        self._payload = payload
        self.text = json.dumps(payload)

    def json(self) -> dict:
        return self._payload


def run_all() -> None:
    # 1. YouTube Tier-1 schedule (22:00 UTC / 03:30 IST) + en-US audio metadata
    slot, note = yu.recommend_publish_at_from_analytics(tier1=True)
    assert slot.endswith("T22:00:00Z") and "22:00 UTC" in note, (slot, note)
    pkt_sample = {
        "episode": "test_ep",
        "youtube": {"title": "Test Title", "description": "Summary #shorts #moneyrules", "tags": ["money rules", "shorts"]},
        "instagram": {"caption": "IG test caption #reels"},
        "facebook": {"caption": "FB test caption #reels"},
        "advice_guard_matches": [],
    }
    body = yu.build_insert_body(pkt_sample, publish_at_utc=slot, audio_language="en-US")
    assert body["snippet"]["defaultAudioLanguage"] == "en-US"
    assert body["snippet"]["defaultLanguage"] == "en"
    assert body["status"]["privacyStatus"] == "private"
    assert body["status"]["publishAt"] == slot
    print("PASS [1]: YouTube Tier-1 (22:00 UTC / 03:30 IST) + en-US language metadata verified")

    # 2. Meta 2-Step Gate + mocked Facebook scheduled upload + mocked IG resumable upload & --run-due
    with tempfile.TemporaryDirectory() as td:
        tmp = Path(td)
        ep = "q_test_ep"
        mp4 = tmp / f"{ep}.mp4"
        mp4.write_bytes(b"\x00" * 150_000)
        sheet = tmp / f"{ep}_sheet.jpg"
        sheet.write_bytes(b"\xff" * 40_000)

        with mock.patch.object(mu, "DEFAULT_REVIEW", tmp):
            ok1, errs1, _ = mu.verify_meta_two_step_gate(ep, mp4, pkt_sample, "all")
            assert ok1 and not errs1, errs1

            bad_pkt = {**pkt_sample, "advice_guard_matches": ["invest now"]}
            ok_bad, errs_bad, _ = mu.verify_meta_two_step_gate(ep, mp4, bad_pkt, "all")
            assert not ok_bad and "advice guard" in errs_bad[0]

        posts: list[tuple[str, dict | None, bytes | None]] = []

        def fake_post(url: str, json=None, data=None, headers=None, timeout=None):
            posts.append((url, json, data))
            if "/video_reels" in url and (json or {}).get("upload_phase") == "start":
                return _FakeResp(200, {"video_id": "fb_vid_999", "upload_url": "https://rupload.facebook.com/video-upload/fb_vid_999"})
            if "rupload.facebook.com/video-upload" in url:
                return _FakeResp(200, {"success": True})
            if "/video_reels" in url and (json or {}).get("upload_phase") == "finish":
                return _FakeResp(200, {"success": True})
            if "/media_publish" in url:
                return _FakeResp(200, {"id": "17999888777"})
            if "/media" in url:
                return _FakeResp(200, {"id": "ig_cont_111", "uri": "https://rupload.facebook.com/ig-api-upload/ig_cont_111"})
            if "rupload.facebook.com/ig-api-upload" in url:
                return _FakeResp(200, {"success": True})
            return _FakeResp(400, {"error": {"message": "unexpected url"}})

        def fake_get(url: str, params=None, timeout=None):
            return _FakeResp(200, {"status_code": "FINISHED"})

        future_dt = datetime.now(timezone.utc) + timedelta(days=2)
        with mock.patch.object(mu.requests, "post", side_effect=fake_post), mock.patch.object(mu.requests, "get", side_effect=fake_get):
            fb_id, fb_state = mu.upload_fb_reel(mp4, pkt_sample["facebook"]["caption"], "1520258221161635", "tok", "v25.0", publish_at_utc=future_dt)
            assert fb_id == "fb_vid_999" and fb_state == "SCHEDULED"
            finish_call = [c for c in posts if "/video_reels" in c[0] and (c[1] or {}).get("upload_phase") == "finish"][0]
            assert finish_call[1]["video_state"] == "SCHEDULED"
            assert finish_call[1]["scheduled_publish_time"] == int(future_dt.timestamp())

            # Test IG upload directly + queue --run-due
            ig_mid = mu.upload_ig_reel(mp4, pkt_sample["instagram"]["caption"], "17841475849228511", "tok", "v25.0")
            assert ig_mid == "17999888777"

            # Test --run-due queue processing with mocked _mark_published
            renders_d = tmp / "renders"
            renders_d.mkdir()
            (renders_d / f"{ep}.mp4").write_bytes(b"\x00" * 150_000)
            (renders_d / f"{ep}.publish.json").write_text(json.dumps(pkt_sample), encoding="utf-8")
            sec_d = tmp / "sec"
            sec_d.mkdir()
            (sec_d / "meta_token.txt").write_text("EAA" + ("x" * 80), encoding="utf-8")
            (sec_d / "ig_user_id.txt").write_text("17841475849228511", encoding="utf-8")
            sched_p = tmp / "meta_schedule.json"
            pub_p = tmp / "published.json"
            pub_p.write_text("{}", encoding="utf-8")
            due_past = datetime.now(timezone.utc) - timedelta(minutes=5)
            mu._queue_ig_schedule(ep, due_past, schedule_path=sched_p)
            with mock.patch.object(mu, "DEFAULT_REVIEW", tmp), mock.patch.object(mu, "_mark_published") as mk:
                rc = mu.run_due_ig_queue(schedule_path=sched_p, published_path=pub_p, renders_dir=renders_d, secrets_dir=sec_d)
                assert rc == 0 and mk.called
                sched_after = json.loads(sched_p.read_text(encoding="utf-8"))
                assert sched_after["items"][ep]["status"] == "published"
                assert sched_after["items"][ep]["instagram_media_id"] == "17999888777"
        print("PASS [2]: Meta 2-step gate, FB scheduled upload, IG resumable rupload, and --run-due queue verified")

        # 3. Real CLI dry-run + live Step 2 block on existing rendered q09_free-shipping
        r_dry = subprocess.run([sys.executable, str(TOOLS_DIR / "meta_upload.py"), "--episode", "q09_free-shipping", "--dry-run"], capture_output=True, text=True)
        assert r_dry.returncode == 0 and "Step1Gate: PASS" in r_dry.stdout
        r_blk = subprocess.run([sys.executable, str(TOOLS_DIR / "meta_upload.py"), "--episode", "q09_free-shipping"], capture_output=True, text=True)
        assert r_blk.returncode == 2 and "2-STEP GATE BLOCKED (Step 2 required)" in r_blk.stderr
        print("PASS [3]: meta_upload.py CLI --dry-run PASS and Step-2 block (exit 2) verified")

        # 4. collect_meta auto-matcher links unlinked IG & FB posts cleanly by title
        pub_sync = tmp / "pub_sync.json"
        pub_sync.write_text(json.dumps({
            "q09_free-shipping": {"title": "Why Free Shipping Costs You $18", "instagram_media_id": "", "facebook_video_id": ""}
        }), encoding="utf-8")
        sec_s = tmp / "sec_s"
        sec_s.mkdir()
        (sec_s / "ig_user_id.txt").write_text("17841475849228511", encoding="utf-8")
        (sec_s / "fb_page_id.txt").write_text("1520258221161635", encoding="utf-8")

        def fake_sync_get(url: str, platform: str = "meta", **_k):
            if "/media?" in url:
                return {"data": [{"id": "1789000111", "caption": "Why Free Shipping Costs You $18 #shorts", "shortcode": "ABC"}]}, None
            if "/videos?" in url:
                return {"data": [{"id": "2211000222", "title": "Why Free Shipping Costs You $18", "description": ""}]}, None
            return None, "err"

        loaded = json.loads(pub_sync.read_text(encoding="utf-8"))
        with mock.patch.object(cm, "http_get_json", side_effect=fake_sync_get):
            synced = cm._sync_unlinked_meta_posts(pub_sync, loaded, "v25.0", "tok", tmp, secrets_dir=sec_s)
        assert synced["q09_free-shipping"]["instagram_media_id"] == "1789000111"
        assert synced["q09_free-shipping"]["facebook_video_id"] == "2211000222"
        print("PASS [4]: collect_meta auto-matcher links IG + FB posts by title cleanly")

    print("\nALL YOUTUBE TIER-1 + META AUTOMATED PUBLISHING TESTS PASSED.")


if __name__ == "__main__":
    run_all()
