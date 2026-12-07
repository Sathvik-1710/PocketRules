import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
REPO = ROOT.parents[1]
sys.path.insert(0, str(ROOT / "src" / "engine" / "tools"))
from script_gate import validate_script, check_fact_red_flags
from audio_profiles import DEFAULT_VOICE, SEMANTIC_BEAT_ROLES, classify_beat_role, sfx_cue_for_beat, tone_for_beat, validate_voice_name
from preflight import check_lively_world, check_visual_cadence

def test_required_modules_exist():
    req = [
        "pipeline.ps1",
        "run_v6.ps1",
        "src/engine/look/materials.ts",
        "src/engine/core/setBuilder.tsx",
        "src/engine/props/ActionProps.tsx",
        "src/engine/prompts/director_prompt.md",
        "src/engine/tools/ingest_source.py",
        "src/engine/tools/audio_profiles.py",
        "src/engine/tools/audio_engine.py",
        "src/engine/tools/mix_sfx.py",
        "src/engine/tools/script_gate.py",
        "src/engine/tools/preflight.py",
        "src/engine/tools/auto_heal.py",
        "src/engine/tools/build_voice.py",
        "src/engine/tools/pixel_qc.py",
        "src/engine/tools/write_meta.py",
        "src/engine/props/Mechanisms.tsx",
        "src/engine/render/ProgressBadge.tsx",
    ]
    for r in req:
        assert (ROOT / r).exists(), f"Missing engine module: {r}"

def test_no_hardcoded_user_paths_in_code():
    for r in ["pipeline.ps1", "run_v6.ps1", "src/engine/look/materials.ts", "src/engine/core/setBuilder.tsx",
              "src/engine/props/ActionProps.tsx", "src/engine/props/Mechanisms.tsx",
              "src/engine/render/ProgressBadge.tsx", "src/engine/tools/ingest_source.py",
              "src/engine/tools/script_gate.py", "src/engine/tools/preflight.py",
              "src/engine/tools/audio_engine.py", "src/engine/tools/build_voice.py",
              "src/engine/tools/auto_heal.py", "src/engine/tools/pixel_qc.py",
              "src/engine/tools/write_meta.py"]:
        txt = (ROOT / r).read_text(encoding="utf-8")
        assert "D:\\Roshan" not in txt and "D:/Roshan" not in txt and "C:\\Users" not in txt, f"Hardcoded path in {r}"
    for r in ["AGENTS.md", "CLAUDE.md", "STATE.md", "pipeline/variation.py", "pipeline/score_draft_hooks.py"]:
        txt = (REPO / r).read_text(encoding="utf-8")
        assert "D:\\Roshan" not in txt and "D:/Roshan" not in txt and "C:\\Users" not in txt, f"Hardcoded path in {r}"
    assert len((REPO / "STATE.md").read_text(encoding="utf-8").splitlines()) < 80, "STATE.md must stay under 80 lines"

def test_materials_is_node_safe_for_gates():
    txt = (ROOT / "src/engine/look/materials.ts").read_text(encoding="utf-8")
    assert "typeof document === 'undefined'" in txt, "materials.ts must guard document for Node/gates.ts"
    for kind in ["brick", "wood", "marble", "brass", "velvet", "stone", "plaster", "slate"]:
        assert f"'{kind}'" in txt, f"Missing procedural material: {kind}"

def test_setbuilder_wires_materials():
    txt = (ROOT / "src/engine/core/setBuilder.tsx").read_text(encoding="utf-8")
    assert "getMaterial(" in txt and "toSolids(" in txt

def test_script_gate_rejects_passive_hook():
    bad = "[hook] In 1937, a man built a cart.\n" + "\n".join(f"[b{i}] " + " ".join(["word"] * 12) + "." for i in range(13))
    errs, _, _ = validate_script(bad)
    assert any("banned/passive/history" in e for e in errs), f"Expected passive hook fail, got {errs}"

def test_script_gate_accepts_segment_zero_arc():
    good = "\n".join([
        "[hook] He poured sand straight into a brand-new train engine.",
        "[setup] Engineers get paid by weight here, not speed or cleverness.",
        "[setup2] Hauling dead grit costs him fuel every single mountain mile.",
        "[mockery] The rival driver leaned out laughing at his sand pipes.",
        "[mockery2] Wait, why drag cat litter up this steep ridge today?",
        "[escalate] All summer the sleek coal giant beat him up the grade.",
        "[escalate2] Forty loaded cars rattled hard through dry dust behind him.",
        "[fakeout] Then cold autumn drizzle soaked the bare steel tracks.",
        "[tension] Smooth iron wheels spun blind like socks on wet tile.",
        "[flip] So the quiet driver pulled one brass lever from his cab.",
        "[reveal] Grit hit the iron rails and gripped every wet inch tight.",
        "[reveal2] His forty freight cars climbed smoothly past the stalled giant.",
        "[payoff] The laughing driver yelled throw me dry sand from your heavy front hopper right now!",
        "[loop] He smiled gently back and whispered this sand stays ready for the lazy house cat.",
    ])
    errs, nb, nw = validate_script(good)
    assert not errs, f"Expected valid micro-movie script to pass, got {errs}"
    assert nb == 14 and 150 <= nw <= 185

def test_phase2_glow_gates_and_safezone_sheet():
    v_txt = (ROOT / "src/engine/render/Video.tsx").read_text(encoding="utf-8")
    assert "clearRect(0, 0, 128, 128)" in v_txt and "createRadialGradient(64, 64, 0, 64, 64, 50)" in v_txt
    g_txt = (ROOT / "src/engine/check/gates.ts").read_text(encoding="utf-8")
    for tok in ("EDGE_CROP", "PROFILE_LEG", "toTaggedSigns", "signSamplePoints"):
        assert tok in g_txt, f"Missing Phase 2 gate symbol: {tok}"
    ps_txt = (ROOT / "run_v6.ps1").read_text(encoding="utf-8")
    for tok in ("[switch]$SafeZone", "scale=360:640", "drawtext=", "Frame = 0"):
        assert tok in ps_txt, f"Missing Phase 2 sheet feature in run_v6.ps1: {tok}"

def test_script_gate_phase3_rules():
    tail = "\n".join(f"[b{i}] " + "Short punchy words land well here. Keep rhythm crisp." for i in range(16))
    # 1. "viewers ask" hook rejection
    errs_h, _, _ = validate_script("[hook] Viewers ask why late filers pay more.\n" + tail)
    assert any("banned/passive/history" in e for e in errs_h), f"Expected viewers ask fail, got {errs_h}"
    # 2. CTA rejection (anywhere in script)
    errs_c, _, _ = validate_script("[hook] He dropped one form at midnight.\n" + tail + "\n[payoff] Save this and subscribe for more.")
    assert any("Zero-CTA" in e for e in errs_c), f"Expected CTA fail, got {errs_c}"
    # 3. One-breath (>16w) sentence cap
    long_sent = "[b1] " + " ".join(["word"] * 18) + "."
    errs_l, _, _ = validate_script("[hook] He dropped one form at midnight.\n" + long_sent + "\n" + tail)
    assert any("One-breath" in e for e in errs_l), f"Expected >16w fail, got {errs_l}"
    # 4. Red-flag fact linter warnings
    fw = check_fact_red_flags("90% of people miss this. It is the first ever vault worth $4 million today.")
    assert len(fw) >= 3, f"Expected >=3 fact red-flag warnings, got {fw}"

def test_semantic_audio_profiles_and_voice_lock():
    assert DEFAULT_VOICE == "en-US-AndrewNeural"
    try:
        validate_voice_name("en-US-AndrewMultilingualNeural")
        raise AssertionError("Expected ValueError for AndrewMultilingualNeural")
    except ValueError:
        pass
    sfx_dir = REPO / "assets" / "sfx" / "foley_clean"
    for role in ("hook", "setup", "mockery", "tension", "escalate", "fakeout", "twist", "flip", "reveal", "payoff", "loop"):
        assert role in SEMANTIC_BEAT_ROLES
        assert classify_beat_role(role) == role
        r, p = tone_for_beat(role, "nolan_thriller")
        assert r.endswith("%") and p.lower().endswith("hz")
        sfx_name, vol, _ = sfx_cue_for_beat(role)
        assert (sfx_dir / sfx_name).exists(), f"Missing foley SFX for role {role}: {sfx_name}"
        assert 0.0 < vol <= 1.0

def test_preflight_allows_single_sign_without_billboard_spam():
    with tempfile.TemporaryDirectory() as td:
        vdir = Path(td)
        (vdir / "solids.ts").write_text("\n".join(f"{{id: 's{i}', p:[0,0,0], s:[1,1,1]}}" for i in range(8)), encoding="utf-8")
        (vdir / "look.ts").write_text("export const PRESET_AT = () => 'day_exterior';", encoding="utf-8")
        (vdir / "set.tsx").write_text(
            "<StorefrontFacade pos={[0,0,0]} lintelText='BANK' />\n" + "<mesh />\n" * 15,
            encoding="utf-8",
        )
        (vdir / "stage.ts").write_text(
            "const a = {who:'man', hold:{p:[0,0,0],ry:0}, ...seq(f, [" + ",".join(f"[{i*40},'talk']" for i in range(14)) + "])};\n"
            + "const bg1={bg:true}, bg2={bg:true}, bg3={bg:true}; // (f * 0.1)",
            encoding="utf-8",
        )
        (vdir / "takes.ts").write_text("\n".join(f"K({i*3}, 'man', 'MS', 0, 8, 42)," for i in range(18)), encoding="utf-8")
        (vdir / "timeline.ts").write_text("export const END_REAL = 54.0;", encoding="utf-8")

        ok_w, err_w, stats_w = check_lively_world(vdir, "10_test_ep")
        assert ok_w, f"Expected natural 1-sign set to pass check_lively_world, got {err_w}"
        assert stats_w["signs"] == 1, f"Expected signs==1, got {stats_w}"
        ok_c, err_c, _ = check_visual_cadence(vdir, "10_test_ep")
        assert ok_c, f"Expected action+angle cadence (0 prop:* closeups) to pass, got {err_c}"

def test_f0_hook_gate_and_build_mode():
    g_txt = (ROOT / "src/engine/check/gates.ts").read_text(encoding="utf-8")
    assert "'F0_HOOK'" in g_txt and "'F0_HOOK_LEGACY'" in g_txt and "vFrac < 0.35" in g_txt and "=== 'idle'" in g_txt
    ps_txt = (ROOT / "run_v6.ps1").read_text(encoding="utf-8")
    for tok in ('"build"', "script_gate.py", "audio_engine.py", '$Mode -eq "build"'):
        assert tok in ps_txt, f"Missing build pipeline token in run_v6.ps1: {tok}"

def test_phase4_script_meta_audience_and_pixel_qc():
    import json
    from pixel_qc import analyze_rgb_bytes, check_pixel_metrics
    from audio_engine import export_captions_srt
    from write_meta import write_episode_meta

    # 1. Meta-audience rejection anywhere in script (including payoff/loop)
    filler = "\n".join(f"[b{i}] " + "Short crisp lines keep pace tight. Every beat counts." for i in range(15))
    errs_m, _, _ = validate_script("[hook] He dropped one envelope at midnight.\n" + filler + "\n[payoff] Viewers ask how the penalty vanished.")
    assert any("Meta-audience" in e for e in errs_m), f"Expected full-script meta-audience fail, got {errs_m}"

    # 2. Pixel QC thresholds + motion check
    bright_a = bytes([195, 190, 180] * 25 + [75, 80, 85] * 25)
    bright_b = bytes([110, 105, 95] * 25 + [165, 170, 175] * 25)
    m_ok = analyze_rgb_bytes(bright_a, bright_b)
    ok_p, errs_p, _ = check_pixel_metrics(m_ok, legacy=False)
    assert ok_p and not errs_p, f"Expected calibrated pixel pass, got {m_ok} / {errs_p}"
    dark_same = bytes([20, 22, 60] * 50)
    m_bad = analyze_rgb_bytes(dark_same, dark_same)
    ok_b, errs_b, _ = check_pixel_metrics(m_bad, legacy=False)
    assert not ok_b and len(errs_b) >= 4, f"Expected dark+static frame to fail pixel_qc, got {m_bad} / {errs_b}"

    # 3. SRT export from words.json
    with tempfile.TemporaryDirectory() as td:
        tp = Path(td)
        wj = tp / "words.json"
        srt = tp / "captions.srt"
        wj.write_text(json.dumps([
            {"w": "The", "s": 0.0, "e": 0.15},
            {"w": "IRS", "s": 0.15, "e": 0.45},
            {"w": "charges", "s": 0.45, "e": 0.80},
        ]), encoding="utf-8")
        cnt = export_captions_srt(wj, srt)
        assert cnt >= 1 and srt.exists()
        srt_txt = srt.read_text(encoding="utf-8")
        assert "00:00:00,000 -->" in srt_txt and "IRS" in srt_txt

    # 4. write_meta.py produces required manifest schema
    meta_path = write_episode_meta("09_late_filing_trap")
    meta = json.loads(meta_path.read_text(encoding="utf-8"))
    for key in ("slug", "word_count", "duration_s", "hook_text", "hook_type", "lighting_preset",
                "shot_cadence_s", "f0_hero_pct", "title", "srt_path", "affiliate_keys"):
        assert key in meta, f"Missing key {key} in meta.json"

def test_phase4_variation_uploader_and_weekly_mock():
    sys.path.insert(0, str(REPO))
    from pipeline.variation import AXES, pick_variation
    from tools.youtube_upload import sanitize_yt_title, build_insert_body

    for banned in ("outro_line", "layout_set", "pose_set", "zoom_style", "prop_zone"):
        assert banned not in AXES, f"Legacy 2D axis {banned} still in pipeline/variation.py"
    sample = pick_variation("test_ep", commit=False)
    assert "zero spoken CTAs" in sample["ending_rule"]
    assert sample["lighting_preset"] in AXES["lighting_preset"]

    clean_t, warns_t = sanitize_yt_title("#TaxTrap Why Late Filers Pay Ten Times Less Than Non-Filers #Shorts")
    assert "#" not in clean_t and len(warns_t) >= 1, f"Expected hashtag strip + >50 char warn, got {clean_t!r}, {warns_t}"
    body = build_insert_body({"episode": "09_late_filing_trap", "youtube": {"title": "Late Filing #Shorts"}})
    assert body["status"]["privacyStatus"] == "private"
    assert body["status"]["selfDeclaredMadeForKids"] is False
    assert body["status"]["containsSyntheticMedia"] is True
    assert "#" not in body["snippet"]["title"]

def test_phase5_viral_scorecard_grading():
    sys.path.insert(0, str(REPO))
    sys.path.insert(0, str(REPO / "pipeline" / "analytics"))
    from pipeline.analytics.weekly_report import grade_viral_scorecard

    green = grade_viral_scorecard({
        "stayed_to_watch": 87.2,
        "duration_sec": 52.0,
        "yt_avg_pct": 82.4,
        "yt_like_pct": 5.4,
        "yt_cs_pct": 0.65,
    })
    assert green["overall"] == "GREEN" and green["first_failing_metric"] is None, f"Expected GREEN, got {green}"

    tier_mid = grade_viral_scorecard({
        "stayed_to_watch": 86.0,
        "duration_sec": 30.0,
        "yt_avg_pct": 85.0,
        "yt_like_pct": 5.5,
        "yt_cs_pct": 0.7,
    })
    assert tier_mid["grades"]["apv_tiered"] == "YELLOW" and tier_mid["overall"] == "YELLOW", f"Expected YELLOW on 20-40s APV=85%, got {tier_mid}"

    tier_40_red = grade_viral_scorecard({
        "stayed_to_watch": 70.0,
        "duration_sec": 48.0,
        "yt_avg_pct": 72.0,
        "yt_like_pct": 2.5,
        "yt_cs_pct": 0.2,
    })
    assert tier_40_red["overall"] == "RED"
    assert tier_40_red["grades"]["apv_tiered"] == "YELLOW"
    assert "Viewed vs. Swiped Away" in (tier_40_red["first_failing_metric"] or ""), f"Unexpected failing metric: {tier_40_red}"

def test_phase5_voice_studio_backend_and_guard():
    import io
    import json
    import math
    import struct
    import wave
    from unittest import mock
    import audio_engine

    segs = audio_engine.parse_script_speaker_segments(
        "[hook] Envelope waits.\n[mockery:doubter] Nobody notices.\n[reveal:hero] Code charges five percent.",
        narrator_profile="narrator_main",
        speaker_profiles={"doubter": "doubter_voice", "hero": "hero_voice"},
    )
    assert [s["speaker"] for s in segs] == ["narrator_main", "doubter", "hero"]
    assert [s["profile"] for s in segs] == ["narrator_main", "doubter_voice", "hero_voice"]

    # Commercial-license guard blocks empty and non-commercial models
    for bad_model in ("", "xtts-v2", "unapproved-demo"):
        try:
            audio_engine.validate_voice_studio_model(bad_model)
            raise AssertionError(f"Expected ValueError for model {bad_model!r}")
        except ValueError:
            pass
    assert audio_engine.validate_voice_studio_model("cosyvoice3") == "cosyvoice3"

    # End-to-end Voice Studio HTTP adapter routing + loudnorm + words.json generation
    buf = io.BytesIO()
    with wave.open(buf, "wb") as wf:
        wf.setnchannels(1)
        wf.setsampwidth(2)
        wf.setframerate(24000)
        samples = [int(6000 * math.sin(2 * math.pi * 440 * i / 24000)) for i in range(6000)]
        wf.writeframes(struct.pack("<" + "h" * len(samples), *samples))
    wav_bytes = buf.getvalue()
    seen_urls: list[str] = []

    class _FakeResp:
        def __init__(self, data: bytes):
            self._data = data
            self.headers = {"Content-Type": "audio/wav"}
        def read(self) -> bytes:
            return self._data
        def __enter__(self):
            return self
        def __exit__(self, *args):
            return False

    def _fake_urlopen(req, timeout=60):
        seen_urls.append(req.full_url)
        return _FakeResp(wav_bytes)

    with tempfile.TemporaryDirectory() as td:
        tp = Path(td)
        out_w = tp / "voice.wav"
        w_json = tp / "words.json"
        with mock.patch("urllib.request.urlopen", side_effect=_fake_urlopen):
            audio_engine.synthesize_voice_studio(
                "test_ep",
                "[hook] Five percent penalty.\n[reveal:hero] Zero dollars works.",
                out_w,
                w_json,
                model_name="cosyvoice3",
                base_url="http://127.0.0.1:8123",
            )
        assert len(seen_urls) == 2 and all(u == "http://127.0.0.1:8123/v1/synthesize" for u in seen_urls)
        assert out_w.exists() and w_json.exists()
        w_data = json.loads(w_json.read_text(encoding="utf-8"))
        assert len(w_data) == 6 and any(w["speaker"] == "hero" for w in w_data)

    # Confirm CLI exposes --tts-backend without breaking edge default
    ae_txt = (ROOT / "src/engine/tools/audio_engine.py").read_text(encoding="utf-8")
    assert "--tts-backend" in ae_txt and "VOICE_STUDIO_URL" in ae_txt

def test_phase5_mechanisms_and_progress_badge():
    mech_txt = (ROOT / "src/engine/props/Mechanisms.tsx").read_text(encoding="utf-8")
    for comp in ("LabelledBalanceScale", "ClockPenaltyDial", "ShrinkingCashStack", "VaultGearMechanism", "SplitWalletXRay"):
        assert f"export const {comp}" in mech_txt, f"Missing cutaway prop component: {comp}"
    assert "clampMatteColor" in mech_txt and "makeSignTexture" in mech_txt

    pb_txt = (ROOT / "src/engine/render/ProgressBadge.tsx").read_text(encoding="utf-8")
    assert "export const ProgressBadge" in pb_txt and "0.12" in pb_txt and "0.06" in pb_txt
    v_txt = (ROOT / "src/engine/render/Video.tsx").read_text(encoding="utf-8")
    assert "ProgressBadge" in v_txt and "STORY_BADGES" in v_txt

if __name__ == "__main__":
    test_required_modules_exist()
    test_no_hardcoded_user_paths_in_code()
    test_materials_is_node_safe_for_gates()
    test_setbuilder_wires_materials()
    test_script_gate_rejects_passive_hook()
    test_script_gate_accepts_segment_zero_arc()
    test_phase2_glow_gates_and_safezone_sheet()
    test_script_gate_phase3_rules()
    test_semantic_audio_profiles_and_voice_lock()
    test_preflight_allows_single_sign_without_billboard_spam()
    test_f0_hook_gate_and_build_mode()
    test_phase4_script_meta_audience_and_pixel_qc()
    test_phase4_variation_uploader_and_weekly_mock()
    test_phase5_viral_scorecard_grading()
    test_phase5_voice_studio_backend_and_guard()
    test_phase5_mechanisms_and_progress_badge()
    print("ALL ENGINE TESTS PASSED (16/16)")