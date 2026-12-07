# Pocket Rules — Project State (`STATE.md`)

- **Pipeline Version:** v2.0 Upgrade Phases 1–4 implemented (`v6_studio/code/` + `pipeline/` + `tools/`).
- **Completed:**
  - Phase 1: Decoupled `Video.tsx`, locked 4 bloom-safe lighting `presets.ts`, auto-fit `makeSignTexture`, acronym/dynamic captions.
  - Phase 2: Radial glow falloff (`<=0.80`), `gates.ts` raycast occlusion (`OCCL`) + persistent `EDGE_CROP` + `PROFILE_LEG`, `run_v6.ps1 -Mode sheet -SafeZone` (`360x640` + `f0` + beat mid-shots).
  - Phase 3: Killed billboard spam (`preflight.py` `>=1` sign + action cadence), `F0_HOOK`, `script_gate.py` (`150–185w`, `<=12w` hook, `<=16w` cap, Zero-CTA, fact linter), semantic `audio_engine.py` (`en-US-AndrewNeural`, `-18 dB` CC0 sidechain + `foley_clean` SFX + Audio QC), `-Mode build`.
  - Phase 4: Calibrated `night_exterior`/`data_stage` presets, `F0_MOTION` + `pixel_qc.py`, tightened Audio QC (`-14.1 ± 0.5 LUFS`, `silencedetect`) + `captions.srt` export, unified YouTube uploader (`upload_both.py` -> `tools/youtube_upload.py` with Title Lock & `containsSyntheticMedia=True`), `data/competitors.json` single source, `write_meta.py`, v6 `variation.py`, `weekly_report.py` (`stayed_to_watch` + `hook_swipe_file.json`), and clean root (`archive/legacy_2d/`).
- **Active Episode (`09_late_filing_trap`):**
  - Awaiting Rosh's approval to rewrite `script.txt` (currently flagged by `script_gate.py`: 16w `[hook]` > 12w, two >16w sentences, rhetorical `?` hook) and update Frame 0 staging/camera (`F0_HOOK` flagged `idle` pose + `9.9%` height < 35%).
- **Exact Resume Commands (`v6_studio/code/`):**
  - Tests: `..\..\pipeline\.venv\Scripts\python.exe tests\test_engine.py`
  - Check legacy episode: `.\run_v6.ps1 -Video 03_milk_trap -Mode gates -Look lite`
  - Pre-render build (once `09` script & Frame 0 approved): `.\run_v6.ps1 -Video 09_late_filing_trap -Mode build -Look lite`
  - Mock analytics (repo root): `.\pipeline\analytics\run_weekly.ps1 --mock`
- **Next Action:** Architect/Critic final review of Phase 4, then Git commit/tag once approved.
