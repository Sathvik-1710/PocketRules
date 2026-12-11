"""Automated verification suite for Phase 1 (`SKILL.md`, `episode.json`, `01_check_script.py`)."""
from __future__ import annotations

import copy
import json
import os
import subprocess
import sys
import tempfile

TESTS_DIR = os.path.dirname(os.path.abspath(__file__))
V7_ROOT = os.path.dirname(TESTS_DIR)
TOOLS_DIR = os.path.join(V7_ROOT, "tools")
TEMPLATE_JSON = os.path.join(V7_ROOT, "episodes", "_template", "episode.json")
CHECK_SCRIPT = os.path.join(TOOLS_DIR, "01_check_script.py")
REAL_PUBLISHED = r"D:\Roshan\PocketRules\data\published.json"


def _run_cli(ep: dict, tmpdir: str, name: str = "ep.json", published: str | None = REAL_PUBLISHED) -> subprocess.CompletedProcess:
    path = os.path.join(tmpdir, name)
    with open(path, "w", encoding="utf-8") as fp:
        json.dump(ep, fp, indent=2)
    cmd = [sys.executable, CHECK_SCRIPT, path]
    if published is not None:
        cmd.extend(["--published", published])
    return subprocess.run(cmd, capture_output=True, text=True, check=False)


def _make_valid_short() -> dict:
    with open(TEMPLATE_JSON, encoding="utf-8") as fp:
        return json.load(fp)


def _make_valid_long() -> dict:
    """Build a valid 5-minute (~810-word) long episode with 3+ spaced rehooks and pivot ~63%."""
    filler_ten = "carefully checking the invoice numbers beside the loading dock shelf today"  # 10 words
    def block(n_repeats: int) -> str:
        return " ".join([filler_ten] * n_repeats)

    lines = [
        {"id": "l01", "beat": "hook", "speaker": "narrator", "is_dialogue": False,
         "text": f"Clara tapes a bright red return sticker onto an unopened safe before anyone unlocks the lobby doors {block(4)}."},
        {"id": "l02", "beat": "contrast", "speaker": "narrator", "is_dialogue": False,
         "text": f"Standard managers rush deliveries onto display floors before breakfast while clerks scramble for shelf labels {block(12)}."},
        {"id": "l03", "beat": "rehook", "speaker": "narrator", "is_dialogue": False,
         "text": f"Yet halfway down hallway two she stops cold and locks every carton inside the back office {block(12)}."},
        {"id": "l04", "beat": "rehook", "speaker": "worker", "is_dialogue": True,
         "text": "Why are we stalling morning sales while competitors open early?", "pause_after_s": 0.4},
        {"id": "l05", "beat": "fakehead", "speaker": "narrator", "is_dialogue": False,
         "text": f"Every spreadsheet projection makes her look hesitant as morning foot traffic walks straight past empty racks {block(14)}."},
        {"id": "l06", "beat": "rehook", "speaker": "narrator", "is_dialogue": False,
         "text": f"Then at ten fifteen a regional courier rushes through the door asking about serial numbers {block(5)}."},
        {"id": "l07", "beat": "pivot", "speaker": "narrator", "is_dialogue": False,
         "text": f"Turns out the factory recalled batch four overnight and stores that kept seals intact collected a bounty {block(4)}."},
        {"id": "l08", "beat": "proof", "speaker": "narrator", "is_dialogue": False,
         "text": f"Every unboxed unit cost two hundred in penalties while sealed crates earned four hundred rebate credits {block(16)}."},
        {"id": "l09", "beat": "payoff", "speaker": "narrator", "is_dialogue": False,
         "text": f"Pausing a loud launch when the math is unverified turns hidden downside into asymmetric upside {block(6)}."},
        {"id": "l10", "beat": "loop_bridge", "speaker": "narrator", "is_dialogue": False,
         "text": "And catching that sealed recall before unboxing is exactly why", "pause_after_s": 0.2},
    ]

    cams = ["ESTABLISH", "MEDIUM_2SHOT", "CLOSEUP_REACT", "MACRO_INSERT"]
    shots = [
        {"id": f"s{i + 1:02d}", "set": "warehouse_floor", "cam_type": cams[i % len(cams)],
         "duration_s": 3.0, "actors": ["clara"],
         "action_note": "Clara inspects carton seal and slaps red return sticker onto crate corner.",
         "expr_map": {"clara": "neutral"},
         "actions": [{"actor": "clara", "type": "slam_on_surface", "target_prop": "bounty_cash", "start_pct": 0.1, "end_pct": 0.9}] if i == 0 else [],
         "line_ids": [lines[min(i, len(lines) - 1)]["id"]]}
        for i in range(95)
    ]

    return {
        "episode_id": "ep_long_recall_bounty",
        "title": "Why Locking Fresh Inventory Beat Opening Early",
        "format": "long",
        "topic_slug": "sealed-recall-bounty-timing",
        "voices": {"narrator": "The Documentarian", "character_a": "The Neighbor", "character_b": "The Storyteller"},
        "cast": [{"id": "clara", "role": "woman_exec", "overrides": {}}, {"id": "worker", "role": "worker_tech", "overrides": {}}],
        "world_dressing": {
            "store_counter": {
                "mood": "warm_day",
                "shelf_style": "office",
                "weather_fx": "none",
                "hero_props": [
                    {"id": "sealed_ticket", "kind": "ticket", "anchor": "PROP_HERO", "params": {}},
                    {"id": "bounty_cash", "kind": "cash_stack", "anchor": "PROP_HERO", "params": {}},
                ],
            }
        },
        "beats": [
            {"id": "b1", "type": "hook", "summary": "Tapes red sticker on unopened crate."},
            {"id": "b2", "type": "contrast", "summary": "Competitors rush displays."},
            {"id": "b3", "type": "rehook", "summary": "Locks lobby doors."},
            {"id": "b4", "type": "rehook", "summary": "Clerks push back."},
            {"id": "b5", "type": "rehook", "summary": "Regional courier arrives."},
            {"id": "b6", "type": "pivot", "summary": "Batch recall bounty revealed."},
            {"id": "b7", "type": "payoff", "summary": "Verify before unboxing."},
            {"id": "b8", "type": "loop_bridge", "summary": "Loops back to hook."},
        ],
        "lines": lines,
        "shots": shots,
        "pinned_comment_dilemma": "Would you pause opening day over a hunch, or push stock out fast?",
    }


def run_tests() -> None:
    assert os.path.isfile(os.path.join(V7_ROOT, "SKILL.md"))
    assert os.path.isfile(TEMPLATE_JSON)
    assert os.path.isfile(CHECK_SCRIPT)

    with tempfile.TemporaryDirectory(prefix="v7_p1_") as td:
        # 1. Valid short episode PASSES
        short_ep = _make_valid_short()
        res = _run_cli(short_ep, td, "valid_short.json")
        assert res.returncode == 0, f"Expected valid short PASS, got rc={res.returncode}\n{res.stdout}\n{res.stderr}"
        assert "[Gate 1] PASS" in res.stdout
        print("[PASS] 1. Valid short episode exited 0")

        # 2. Valid long episode PASSES
        long_ep = _make_valid_long()
        res = _run_cli(long_ep, td, "valid_long.json")
        assert res.returncode == 0, f"Expected valid long PASS, got rc={res.returncode}\n{res.stdout}\n{res.stderr}"
        assert "[Gate 1] PASS" in res.stdout
        print("[PASS] 2. Valid long episode exited 0")

        # 3a. Generic hook opener FAILS
        bad_hook = copy.deepcopy(short_ep)
        bad_hook["lines"][0]["text"] = "Did you know Marcus drops three crisp hundred-dollar bills onto a hardware counter today?"
        res = _run_cli(bad_hook, td, "bad_hook.json")
        assert res.returncode == 1 and "HOOK SLOP" in res.stdout, res.stdout
        print("[PASS] 3a. Generic hook opener rejected cleanly")

        # 3b. Narrator marked is_dialogue=True FAILS
        bad_lipsync = copy.deepcopy(short_ep)
        bad_lipsync["lines"][0]["is_dialogue"] = True
        res = _run_cli(bad_lipsync, td, "bad_lipsync.json")
        assert res.returncode == 1 and "LIPSYNC VIOLATION" in res.stdout, res.stdout
        print("[PASS] 3b. Narrator is_dialogue=True rejected cleanly")

        # 3c. Spoken CTA ("subscribe") FAILS
        bad_cta = copy.deepcopy(short_ep)
        bad_cta["lines"][-1]["text"] = "And subscribe for more smart buyer tricks before asking why"
        res = _run_cli(bad_cta, td, "bad_cta.json")
        assert res.returncode == 1 and "FORBIDDEN CTA" in res.stdout, res.stdout
        print("[PASS] 3c. Spoken CTA rejected cleanly")

        # 3d. Missing pivot FAILS
        bad_no_pivot = copy.deepcopy(short_ep)
        bad_no_pivot["beats"] = [b for b in bad_no_pivot["beats"] if b["type"] != "pivot"]
        for ln in bad_no_pivot["lines"]:
            if ln["beat"] == "pivot":
                ln["beat"] = "proof"
        res = _run_cli(bad_no_pivot, td, "bad_no_pivot.json")
        assert res.returncode == 1 and "MISSING BEAT" in res.stdout and "pivot" in res.stdout, res.stdout
        print("[PASS] 3d-i. Missing pivot rejected cleanly")

        # 3d-ii. Pivot too early FAILS
        bad_early_pivot = copy.deepcopy(short_ep)
        for ln in bad_early_pivot["lines"]:
            if ln["beat"] == "pivot":
                ln["beat"] = "proof"
        bad_early_pivot["lines"][1]["beat"] = "pivot"  # ~20% mark
        res = _run_cli(bad_early_pivot, td, "bad_early_pivot.json")
        assert res.returncode == 1 and "PIVOT TIMING" in res.stdout, res.stdout
        print("[PASS] 3d-ii. Too-early pivot rejected cleanly")

        # 3e. Static 8.0s shot FAILS
        bad_static = copy.deepcopy(short_ep)
        bad_static["shots"][2]["duration_s"] = 8.0
        res = _run_cli(bad_static, td, "bad_static.json")
        assert res.returncode == 1 and "STATIC SHOT" in res.stdout, res.stdout
        print("[PASS] 3e. Static 8.0s shot rejected cleanly")

        # 3f. Duplicate topic / title from published.json FAILS
        if os.path.isfile(REAL_PUBLISHED):
            bad_dup_slug = copy.deepcopy(short_ep)
            bad_dup_slug["topic_slug"] = "free-shipping"
            res = _run_cli(bad_dup_slug, td, "bad_dup_slug.json", published=REAL_PUBLISHED)
            assert res.returncode == 1 and "DUPLICATE TOPIC" in res.stdout, res.stdout

            bad_dup_title = copy.deepcopy(short_ep)
            bad_dup_title["title"] = "Why Free Shipping Costs You $18 Every Time"
            res = _run_cli(bad_dup_title, td, "bad_dup_title.json", published=REAL_PUBLISHED)
            assert res.returncode == 1 and "DUPLICATE TITLE" in res.stdout, res.stdout
            print("[PASS] 3f. Duplicate topic & title against D:\\Roshan\\PocketRules\\data\\published.json rejected cleanly")
        else:
            pub_tmp = os.path.join(td, "published.json")
            json.dump({"q09_free-shipping": {"episode_id": "q09_free-shipping", "title": "Why Free Shipping Costs You $18"}}, open(pub_tmp, "w"))
            bad_dup = copy.deepcopy(short_ep)
            bad_dup["topic_slug"] = "free-shipping"
            res = _run_cli(bad_dup, td, "bad_dup.json", published=pub_tmp)
            assert res.returncode == 1 and "DUPLICATE" in res.stdout, res.stdout
            print("[PASS] 3f. Duplicate topic rejected cleanly")

        # 3g. Passive Shot 1 (no physical hook action) FAILS
        bad_passive_hook = copy.deepcopy(short_ep)
        bad_passive_hook["shots"][0]["actions"] = [{"actor": "buyer", "type": "shrug", "start_pct": 0.1, "end_pct": 0.8}]
        res = _run_cli(bad_passive_hook, td, "bad_passive_hook.json")
        assert res.returncode == 1 and "HOOK PHYSICAL ACTION" in res.stdout, res.stdout
        print("[PASS] 3g. Passive Shot 1 without physical action rejected cleanly")

        # 3h. 3+ consecutive identical (set, cam_type) without move/angle change FAILS
        bad_monotony = copy.deepcopy(short_ep)
        for idx in (1, 2, 3):
            bad_monotony["shots"][idx]["set"] = "store_counter"
            bad_monotony["shots"][idx]["cam_type"] = "MEDIUM_2SHOT"
            bad_monotony["shots"][idx].pop("move", None)
            bad_monotony["shots"][idx].pop("angle", None)
        res = _run_cli(bad_monotony, td, "bad_monotony.json")
        assert res.returncode == 1 and "CONSECUTIVE STATIC FRAMING" in res.stdout, res.stdout
        print("[PASS] 3h. Consecutive static framing rejected cleanly")

    print("[ALL PASS] Phase 1 Gate 1 suite succeeded.")


if __name__ == "__main__":
    run_tests()
