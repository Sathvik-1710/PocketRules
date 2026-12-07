# Pocket Rules — Project State (`STATE.md`)

- **Pipeline Version:** `v6-engine-v2` tagged at commit `e5b3e4c`; Phase 5 implemented (pending final Critic review before commit).
- **Completed:**
  - `v6-engine-v2` (Phases 1–4): Decoupled `Video.tsx`, locked calibrated bloom-safe lighting `presets.ts`, `makeSignTexture`, `OCCL`/`EDGE_CROP`/`PROFILE_LEG`/`F0_HOOK`/`F0_MOTION` gates, `run_v6.ps1 -Mode build` + `-Mode sheet -SafeZone` + `pixel_qc.py`, `script_gate.py`, `-14.1 ± 0.5 LUFS` Audio QC + `.srt` export, unified private uploader (`tools/youtube_upload.py`), `write_meta.py`, v6 `variation.py`.
  - Phase 5: 6-Metric Viral Territory Scorecard (`pipeline/analytics/weekly_report.py`), 5 X-Ray cutaway props (`src/engine/props/Mechanisms.tsx`), SafeZone `<ProgressBadge>` (`src/engine/render/ProgressBadge.tsx` + `Video.tsx`), pluggable `--tts-backend edge|voice_studio` (`audio_engine.py` + commercial-OK model guard), and root handoff/backup hygiene (`archive/legacy_2d/`).
- **Active Episode (`09_late_filing_trap`):**
  - Awaiting Rosh's approval to rewrite `script.txt` (`16w` hook > `12w`, two >16w sentences, rhetorical `?` hook) and update Frame 0 staging/camera (`F0_HOOK` `idle` pose + `9.9%` height < 35%).
- **Exact Resume Commands (`v6_studio/code/`):**
  - Tests: `..\..\pipeline\.venv\Scripts\python.exe tests\test_engine.py`
  - Check legacy episode: `.\run_v6.ps1 -Video 03_milk_trap -Mode gates -Look lite`
  - Pre-render build (once `09` approved): `.\run_v6.ps1 -Video 09_late_filing_trap -Mode build -Look lite`
  - Mock analytics (repo root): `.\pipeline\analytics\run_weekly.ps1 --mock`
- **Next Action:** Architect/Critic final review of Phase 5 before committing Phase 5.
