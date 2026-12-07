# Pocket Rules — Universal Agent Source of Truth (`AGENTS.md`)

Engine- and tool-agnostic rules for **Antigravity, Codex, Claude Code, and Kilo**. See [STATE.md](STATE.md) for current channel/episode status, [ENGINE_DNA.md](archive/legacy_2d/ENGINE_DNA.md) for empirical reel standards, [SESSION_HANDOFF.md](archive/legacy_2d/SESSION_HANDOFF.md) for analytics context, and [.agents/skills/pocketrules-director/SKILL.md](.agents/skills/pocketrules-director/SKILL.md) for shot direction.

## 1. Environment, Safety & Engine Locks
- **Active Engine ONLY:** `v6_studio/code/` (`-Look lite` ONLY). Never use or mix `src/core/`, `style3d/`, `tall_tale_episodes/`, or `archive/legacy_2d/`.
- **Shell & Encoding:** Windows PowerShell 5.1 only. Write files in UTF-8 without BOM (`[System.IO.File]::WriteAllText(..., (New-Object System.Text.UTF8Encoding $false))`). Wrap ffmpeg calls in `cmd /c "ffmpeg -loglevel error ..."`.
- **Portability:** Zero hardcoded local drive or user-home paths (never hardcode drive-letter or home-directory paths). Use `$PSScriptRoot` (PowerShell) and `Path(__file__).resolve()` (Python).
- **Protected Assets:** Never delete existing renders (`renders/`, `v6_studio/code/out/`). Never commit, print, or modify `.secrets/` outside OAuth refresh.
- **Educational Framing Only:** Animated dramatization persona only — zero financial/tax advice ("invest in", "buy this", "you should").

## 2. Rig, Material, Lighting, Pixel & Gate Locks
- **13 `LOOKS` IDs:** `goldman, woman, man, grandma, youngman, youngwoman, shopper, shopper2, kid, magee, preacher, rancher, cop`.
- **13 `ActName`s:** `idle, walk, talk, push, point, cross, flex, shrug, slump, bounce, cheer, tired, tiredWalk`. Ban `shock`, `rage`, `grin`. `PersonP` has NO `ry` prop. `Box` order is `[x0, x1, y0, y1, z0, z1, label]`.
- **Matte & Sign Safety:** Bloom-safe matte colors only (`luminance <= 0.82`; zero `#ffffff`/`#fbf5e4`). Use `makeSignTexture()` (`src/engine/props/signTexture.ts`) so text auto-fits cleanly.
- **Calibrated Presets (`src/engine/look/presets.ts`):** `night_exterior`, `day_exterior`, `courtroom_dramatic`, `data_stage` (`PRESET` / `PRESET_AT(shot)`).
- **Pixel QC (`src/engine/tools/pixel_qc.py`):** `Y_mean >= 75` (`95–150` day), `dark_pct (Y < 45) <= 35%`, `S_mean <= 145`, `Y_std >= 45`, `F0_PIXEL_MOTION (f0 vs f15) >= 12.0`.
- **Camera-Space Hard Gates (`src/engine/check/gates.ts`):** `LOGIC`, `FLOOR`, `CAMIN`, `CAMFACE`, `CROP`, `OCCL` (raycasts to `!bg` heroes + `tag: 'sign'` 4 corners+center), `EDGE_CROP` (`>=10` frames `!bg`), `F0_HOOK` (Frame 0 primary hero `>= 35%` height & non-`idle`), `F0_MOTION` (active hero/camera change `f0 -> f15`). Legacy `^0[1-6]_` episodes downgrade new v2 checks to `warn` for zero regression.
- **Audio & Captions:** Default `--tts-backend edge` (`en-US-AndrewNeural`, never `AndrewMultilingualNeural`); optional `--tts-backend voice_studio` (`VOICE_STUDIO_URL`, commercial-OK model lock e.g. `cosyvoice3`, `[beat:speaker]` tags). `audio_engine.py` mixes `assets/music/` at `-18 dB` with voice sidechain ducking + semantic `foley_clean` SFX, auto-exports `public/<video>/captions.srt`, and enforces Audio QC (`-14.1 ± 0.5 LUFS`, peak `<= -1.0 dBTP`, inter-word gaps `<= 160ms`, `silencedetect -38dB/0.25s`).
- **X-Ray Props & SafeZone Badges:** Reusable animated cutaway props live in `src/engine/props/Mechanisms.tsx` (`LabelledBalanceScale`, `ClockPenaltyDial`, `ShrinkingCashStack`, `VaultGearMechanism`, `SplitWalletXRay`); optional timeline `BADGES` render via `src/engine/render/ProgressBadge.tsx` (`top: 12%, left: 6%`).

## 3. Viral Story Checklist (`script_gate.py`)
- **5-Beat Structure:** `1. Mid-Action Hook` (`<= 12w` concrete action/numbers, zero rhetorical/meta/history openers) -> `2. Doubt / Setup` -> `3. Illusion of Novelty / Escalation` -> `4. X-Ray Cutaway Flip` (10x mechanism reveal) -> `5. Zero-Lecture Mic-Drop M5 Loop` (seamless loop back into Frame 0).
- **Length & Rhythm:** `150–185 words` (~48–60s @ ~3.3 wps), `<= 16w` one-breath sentences, zero spoken CTAs (`follow for`, `subscribe`, `save this`, `comment below`, `link in bio`), zero meta-audience phrasing (`viewers ask`, `people ask`) anywhere, `>= 1` natural diegetic prop/sign. Fact claims checked against red-flag linter (`--strict-facts` requires `sources.json`).

## 4. Exact One-Command Workflows (from `v6_studio/code/` unless noted)
- **Unit Tests:** `..\..\pipeline\.venv\Scripts\python.exe tests\test_engine.py`
- **Pre-Render Build (`script_gate -> audio_engine+QC -> gates -> preflight -> sheet -SafeZone -> pixel_qc -> write_meta`):**
  `.\run_v6.ps1 -Video <video_id> -Mode build -Look lite`
- **Gates Only / Contact Sheet Only / Full 1080p Render:**
  `.\run_v6.ps1 -Video <video_id> -Mode gates -Look lite`
  `.\run_v6.ps1 -Video <video_id> -Mode sheet -Look lite -SafeZone`
  `.\run_v6.ps1 -Video <video_id> -Mode full -Look lite`
- **Unified Private Upload (Title Lock `<=50c` / no `#hashtags`, `containsSyntheticMedia=True`, `--tier1` 03:30 IST, optional `.srt`, from repo root):**
  `pipeline\.venv\Scripts\python.exe pipeline\upload\upload_both.py --slug <video_id> --video v6_studio\code\out\<video_id>_lite_1080p_v1.mp4 --tier1`
- **Weekly Analytics Loop (from repo root):**
  `.\pipeline\analytics\run_weekly.ps1 --mock` (or live without `--mock`) -> writes `weekly_report.md`, `learnings.json`, and `hook_swipe_file.json`.
- **6-Metric Viral Territory Scorecard (`weekly_report.py`):**
  - Viewed vs. Swiped Away (`stayed_to_watch`): `>= 85%` GREEN (`>= 75%` YELLOW)
  - Duration-Tiered APV: `< 20s >= 100%` | `20–40s >= 90%` | `40s+ >= 80%` GREEN (`>= 70%` YELLOW on `40s+`)
  - Like-to-View Ratio: `>= 5.0%` GREEN (`>= 3.0%` YELLOW)
  - Comments + Shares Combined: `>= 0.5%` GREEN (`>= 0.25%` YELLOW)
  - Report flags the exact first failing metric per Short as the 1 lever to tune next week.
