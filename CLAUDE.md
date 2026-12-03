# Pocket Rules — Engine Lock & Zero-Regression SOP (v2.0, Dec 2026)

## 1. Single Locked Engine
- **Active Engine:** `D:\Roshan\PocketRules\v6_studio\code\` (Remotion v4 + Three.js + `@react-three/fiber`, TypeScript).
- **Archived / Do NOT use or mix:** `src/core/` (2D Canvas, archived on branch `archive-2d-engine`, tag `pre-talltale-lock`), `style3d/` (Blender), `tall_tale_episodes/`.
- **Windows Runners (PowerShell 5.1 only, `D:\Roshan\PocketRules` only):**
  - Stage 1 Voice + Word Timings + `timeline.ts`: `python v6_studio\code\src\engine\tools\build_voice.py <video_id>`
  - Gates / Stills / Preview / 1080p: `.\run_v6.ps1 -Video <video_id> -Mode <gates|still|preview|full> -Look lite [-Frame 0]`

## 2. Hard Visual & Engine Rules (Verified Dec 2026)
- **Always use `-Look lite`** (`src/engine/chars/`). Do NOT use `-Look full` (`chars_full/` causes glowing hats, harsh face contrast, and tie clipping).
- **Valid `LOOKS` character IDs (13):** `goldman, woman, man, grandma, youngman, youngwoman, shopper, shopper2, kid, magee, preacher, rancher, cop`. (Do NOT use `baker`, `banker`, etc. unless added to `charparts.ts`.)
- **Clean Expressions Only:** Use `'neutral' | 'happy' | 'sad' | 'smirk' | 'worried' | 'surprised' | 'closed' | 'wink' | 'angry' | 'smug' | 'tired' | 'proud'`. Avoid `'shock'`, `'rage'`, `'grin'` (peak-only giant teeth-grid mouths).
- **2-Bone Cart Grip (`hold`):** Always pass `hold: {p: cartPos, ry: cartRy, sc: 1.0, id: 0, k: 1}` with `sc: 1.0` (larger `sc` raises the bar to neck height and folds elbows into the chin). Shoot cart pushes from a **side or 3/4 profile**, never dead-front.
- **No Unverified Guessing:** Inspect helper signatures and room bounds before writing `stage.ts`/`takes.ts`.

## 3. Five-Stage Zero-Regression Flow
1. **Stage 1 (Freeze Script & Audio):** 200–220 words (~58–62s, ~3.5 wps), hybrid story format (Shocking Contrast / Experiment Hook in 0–3s → protagonist + smug doubter → 1–2 twists → earned psychology/math payoff). Run `build_voice.py`, listen to `voice.wav` with human ears (never stretch/distort audio), then FREEZE audio.
2. **Stage 2 (Gates & 6-Second Stills):** Run `.\run_v6.ps1 -Video <id> -Mode gates` until `hard=0`. Render Frame 0 + key beat stills (`-Mode still -Look lite`). Never render video while `gates` fails.
3. **Stage 3 (Self-Grading Contact Sheet + Read-Only Critic):** Render contact sheet via `sheet.py`. Run a read-only critic pass listing ONLY clipping, floating props, missing hand grips, edge-cropped faces, or static frames. Fix ONLY that numbered list—one knob at a time.
4. **Stage 4 (Fast 540p Preview):** Render `-Mode preview -Look lite` (`_v1/_v2/_v3` auto-versioned, never overwrite). Review pacing, audio sync, and motion.
5. **Stage 5 (Final 1080p + Weekly Schedule):** Render `-Mode full -Look lite`, schedule private (`--tier1`, `03:30 IST`, `en-US`, `containsSyntheticMedia=true`) across YT Shorts, IG Reels, and FB Reels every 48h (3–4 Shorts/week).

## 4. Two-Piles Brand Rule & Monetization Safety
- **KEEP (Viral Mechanics):** 200+ WPM zero-dead-air pacing, mid-action Frame 0, shocking contrast hook, continuous camera movement (`<=2.2s` new composition), 1–3 word lower-center captions, diegetic in-world signs.
- **MAKE OUR OWN (Pocket Rules Signature):** Develop Pocket Rules' own color grade, recurring hero cast, and caption font so we never look like a Rick's Clips clone.
- **Safety:** Educational dramatization only; zero financial advice ("buy this", "invest in", "you should"); never commit `.secrets/` or API keys; uploads always start private.