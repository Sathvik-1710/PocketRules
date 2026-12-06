# Pocket Rules — Engine Lock & Zero-Regression SOP (v3.0)

> Read [ENGINE_DNA.md](ENGINE_DNA.md) and [.agents/skills/pocketrules-director/SKILL.md](.agents/skills/pocketrules-director/SKILL.md) BEFORE writing any script, set, camera, or render command. All 19 reference breakdowns live in `analysis/reels_reverse_engineered/all_19_deep_dna.json`.

## 1. Single Locked Engine
- **Active Engine ONLY:** `D:\Roshan\PocketRules\v6_studio\code\` (Remotion v4 + Three.js + `@react-three/fiber`, TypeScript).
- **Archived / Do NOT use or mix:** `src/core/`, `style3d/`, `tall_tale_episodes/`.
- **Canonical Stage Order (from `D:\Roshan\PocketRules\v6_studio\code` in PowerShell 5.1):**
  1. `python src\engine\tools\script_gate.py <video_id>` (Story-First check — must PASS before audio)
  2. `python src\engine\tools\audio_engine.py <video_id>` (runs `build_voice.py` + `timeline.py` beat-clamped captions + mixes `assets/music/*.mp3` at `-18 dB` + per-episode `sfx_map.json` cues into `public/<video_id>/bed.wav`)
  3. `.\run_v6.ps1 -Video <video_id> -Mode gates -Look lite` (`gates.ts` + `preflight.py`)
  4. `.\run_v6.ps1 -Video <video_id> -Mode sheet -Look lite` (renders contact sheet + `loop_seam` Frame `END-1` vs `Frame 0`)
  5. `.\run_v6.ps1 -Video <video_id> -Mode preview -Look lite` (requires `--require-audio` via `preflight.py`)
  6. `.\run_v6.ps1 -Video <video_id> -Mode full -Look lite` (1080p render; Note: Remotion Chromium `image2pipe` requires normal desktop/unsandboxed execution)

## 2. Hard Visual, Lighting & Audio Rules
- **Always use `-Look lite`** (`src/engine/chars/`). Do NOT use `-Look full` (`chars_full/`).
- **Valid `LOOKS` IDs (13) & Dynamic Roles:** `goldman, woman, man, grandma, youngman, youngwoman, shopper, shopper2, kid, magee, preacher, rancher, cop`. Dynamically cast scripts with `roleLook(role, extra)` (`charparts.ts`) and per-script `costume` overrides (`hat: 'none'` removes hats cleanly).
- **Dynamic Faces & Full-Body Actions (`rig.tsx`):** Use `face: 'purple' | 'red' | 'pale' | 'blush'` (including `[f, act, expr, face]` in `seq()`) so humiliated/enraged characters turn purple/red on impact, paired with active body poses (`kneel`, `crouch`, `laugh`, `stomp`, `panic`, `shiver`, `push`, `pull`, `slump`, `eureka`). Clean expressions: `'neutral' | 'happy' | 'sad' | 'smirk' | 'worried' | 'surprised' | 'closed' | 'wink' | 'angry' | 'smug' | 'tired' | 'proud'` (reserve `'rage'` `><` for brief comic peak frames).
- **Complex & Lively Ricks-Clips World Gate:** Stage `<Town />` / 3-plane FG/MG/BG depth + `>=16` grounded furniture/prop/lamp elements (zero floating ungrounded shapes) + `>=4` readable signs/cards + `>=1` 3D X-ray diagram + **`>=3` living ambient background actors (`bg: true`) / moving street traffic**. Enforced automatically by `preflight.py` inside `-Mode gates` for `>= 07_`.
- **Lighting Shifts (`16/19` reference reels):** Never leave one flat brightness for 60s. Shift light temperature cleanly between warm/sunny setup, cool/night/rain tension, and warm dawn/reveal resolution with contact shadows.
- **Camera Grammar & Mandatory Visual Cadence Gate:** Pick directional dolly tour OR axis-locked `2.1–2.8s` cuts (never unmotivated orbital flips or >0.2s blur whips). Include >=1 POV/overhead/low-angle shot plus **`>=20` `K()` camera keys (`<=2.65s/key`) and `>=3` macro `prop:*` close-ups on readable proof/signs/checklists** (`check_visual_cadence()` enforced in `preflight.py` for `>= 07_`).
- **Save/Share & Readability Standard (`@RichieRook` + 20-Reel Competitor Sheets):** Frame `0` hook signs must never overlap character heads/poles, and `[flip]`/`[reveal]` takeaways must pair a named real mechanism/rule with concrete thresholds shown full-frame via a macro `prop:*` punch-in so mobile viewers can read and bookmark it without squinting.
- **Micro-Movie Action-Word Sync (`No Treadmill Walks / No Frantic Overhead Shaking`):** Treat every episode like a directed micro-movie — every spoken verb (`tip`, `tap`, `three upgrades`, `drain`) must execute physically in 3D on the exact spoken frame (`set.tsx` animated prop handoff/tap + `stage.ts` arm/gaze + translated `p` coordinates whenever `act: 'walk'`). Keep character `walk` pace `<= 1.4` and never leave manic overhead waving (`flex`/`cheer`/`panic`) running during calm/serious beats.
- **Audio & Captions:** Target **195–215 net WPM** (`~240–265 active WPM` inside 8–13w clauses + **18–26 intentional pauses >250ms** preserved before punchlines/reveals), escalating BGM (`0.17 -> 0.26` with a `0.42s` twist drop to `0.035`) + rising Foley SFX (`audio_engine.py`), `-14.2 LUFS` final mix, and **1–2 lowercase words synced word-for-word to voice** with zero beat-boundary leaks (`timeline.py` + `Video.tsx`).

## 3. Story-First Scripting & YouTube Monetization Rules
- **Worm / Lions / Ducks Rule:** NEVER start with textbook labels or quiz hooks. Open inside a bizarre, specific human paradox (0–4s <=22 words), lock in viewer judgment (4–22s), escalate (22–36s), flip perspective (`Wait, why? -> You see...`, 36–48s), and close on a syntactic + visual match-cut **M5 Loop** into Frame 0.
- **YPP Anti-Repetition Policy:** Every episode (`>= 07_`) MUST include `episode_meta.json` and pass `script_gate.py` (`archetype`, `outcome`, `setting`, `protagonist_look` never repeat back-to-back; 3-gram Jaccard overlap `<= 0.12`; `assets/music/` tracks must rotate rather than reusing 1 MP3 across every upload).
- **Safety & Publishing:** Educational dramatization only; zero financial advice ("buy this", "invest in", "you should"); never commit `.secrets/` or API keys; `containsSyntheticMedia=False` for 3D code animation; uploads in `tools/youtube_upload.py` start `private` unless explicitly instructed. Always create publish packets via JSON file + `make_publish_packet.py` (never shell `$VAR` interpolation).

## 4. Two-Piles Brand Rule
- **KEEP:** Paradoxical action hook, 18–26 micro-pauses, directional spatial camera + 3-layer depth + in-world diagrams, `-14.2 LUFS` Foley+BGM mix, beat-clamped lower-third stroked captions, M5 visual+syntactic loop.
- **MAKE OUR OWN:** Distinct Pocket Rules storytelling voice, behavioral/decision-making insights wrapped in fresh worlds, clean `-Look lite` cast styling.
