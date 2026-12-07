# Pocket Rules — Session Handoff to Claude (2026-12-06 15:18 IST)

> **TL;DR:** New `v6_studio/code/` micro-movie pipeline (`-Look lite`) is locked and proven cleanly end-to-end. **`07_looking_rich_broke`** (`1080x1920`, `59.58s`, `69.5 MB`) is rendered, gate-verified (`hard=0`), visually audited, and ready to schedule at `06`'s winning **`04:45 AM IST` (`2026-12-06T23:15:00Z`)** YouTube slot. Live analytics (`06` + channel baseline + `@RichieRook`) and a **100% fresh 20-video breakdown** (`fresh_20_videos_breakdown.md` + 20 fresh sheets) are ready below.

---

## 1. How the New `v6` Flow Is Going (Shipped Engine & Quality Upgrades)

All permanent safeguards are now enforced in code inside `D:\Roshan\PocketRules\v6_studio\code\src\engine\` and documented in [CLAUDE.md](CLAUDE.md):

1. **Pre-Render Automated Gates (`script_gate.py` -> `audio_engine.py` -> `run_v6.ps1 -Mode gates/sheet/preview/full -Look lite`):**
   - `preflight.py`: Enforces `check_caption_leaks()` (`0` cross-beat leaks), `check_lively_world()` (`<Town />` or `>=8` zones, `>=16` props, `>=4` signs, `>=2` TOD/light shifts, `>=3` ambient `bg: true` actors + frame-driven motion), and **newly added `check_visual_cadence()`** (`>=20` `K()` camera keys or `<=2.65s/key`, plus `>=3` macro `prop:*` close-ups for `>= 07_`).
   - `charparts.ts` & `rig.tsx`: Removed odd side/back head ears, added `FACE_FLUSH` (`purple`/`red`/`pale`/`blush`), `hat: 'none'` NaN guard fixed in `camera.ts`, calmer grounded `stomp`/`panic` oscillations (eliminating manic overhead arm flailing).
   - `timeline.py` & `Video.tsx`: Strict `1–2` lowercase words synced word-for-word to voice (`#FFD84D` pop highlight).
   - `audio_engine.py`: Escalating BGM (`0.17 -> 0.26` with `0.42s` twist drop to `0.035`), `-14 LUFS` target, `sfx_map.json` Foley (`assets/sfx/foley_clean/`). **Note:** `assets/music/` currently still has `1` MP3 (`Kevin MacLeod - Hall of the Mountain King.mp3`) — add 3–4 more CC0/YT Audio Library tracks so uploads don't share one track.
   - `tools/meta_upload.py`: Upgraded Instagram upload encoding from crushed `720p ~5 MB` to **`1080x1920` `High@L4.1` `yuv420p` `-preset slow -crf 20`** (`~16 MB`, `9.5 MB` fallback).
   - **Sandbox Execution Rule (Windows):** `audio_engine.py` (`edge-tts` WS) and `run_v6.ps1 -Mode preview/full` (Remotion Chromium `image2pipe`) require unsandboxed / normal desktop PowerShell execution (`script_gate.py`, `gates`, `still`, and `sheet` work normally).

---

## 2. Episode `07_looking_rich_broke` — Ready for Scheduled Upload

- **Final Master (`v2`):** `v6_studio/code/out/07_looking_rich_broke_lite_1080p_v2.mp4` (`1080x1920`, `30 fps`, `h264`, `aac`, `59.584s`, `69,490,784` bytes / `69.5 MB`)
- **Preview & Audit Artifacts:** `07_looking_rich_broke_lite_preview_v2.mp4` (`27.9 MB`), `07_looking_rich_broke_lite_sheet_v6.png`, `07_looking_rich_broke_lite_loop_seam_v6.png`
- **All Gates (`PASS`):** `hard=0`, `PREFLIGHT script: PASS (167w, ~48.9s)`, `captions: PASS`, `lively_world: PASS (town=True props=78 signs=14 bg=11 tod=5)`, `visual_cadence: PASS (keys=26 avg=2.29s/key prop_cuts=14)`, `audio: PASS (59.56s)`.
- **Micro-Movie Cut Highlight:**
  - Opens in media res in Night Diner (`CHECK: $14.00` + flashing red `DECLINED!`) with Victor buffing his silver metal card on his yellow tie and slapping it onto the terminal (`[hook]`).
  - Rewinds to Downtown Curb (`FUEL GAUGE [E] EMPTY` unobstructed), pushing empty convertible + `$50 TIP` handoff (`[setup]`), forward-translating Leo (`-5.8 -> -2.9`) + brisk waiter (`pace: 1.25`) (`[mockery]`), popping lounge pedestals (`[escalate]`), hollow open hinged velvet boxes (`[fakeout]`), **`DIDEROT TRAP` (`1. WATCH $6,000`, `2. LOAFERS $900`, `3. VIP BOOTH $2,000` -> `-$40K / YEAR`) vs. `LEO'S 2X RULE` (`1. BANK 40% UNSEEN / 2. PAY 2X IN CASH`)** (`[flip]`), hidden-until-reveal `PROPERTY DEED: PAID IN FULL 12 BRICK UNITS` (`[reveal]`), and pixel-identical `M5` loop back into Frame `0` (`[payoff]`).

---

## 3. Latest Live Analytics & Competition Diagnosis (`2026-12-06`)

Pulled live via `pipeline/analytics/run_weekly.ps1 --live` (`data/analytics_latest.json`, `data/weekly_report.md`) plus direct YT Data / Analytics & Meta Graph API `v25.0` calls:

### A. Live Performance — `06_grand_slam_offer` (`3CcWllmvvxM`, `66.9s`, posted `2026-12-04T23:18:29Z` / `04:48 AM IST`)
- **YouTube (`3CcWllmvvxM`):** **`1,327` views**, `22` likes (`1.66%`), `1` comment (`0` organic viewer comments; pinned creator comment only). YT Analytics v2 still `0` due to `<48h` API lag (check YT Studio `Shown in feed vs Viewed` after `2026-12-07 05:00 IST`). Earlier 13h Studio check showed `71.6%` stay, `41s` AVD.
- **Instagram (`18057692174596579`):** `137` views, `116` reach, `0` likes, `0` comments, **`0` saves**, **`0` shares**, **`18.87s` avg watch time (`28.2%` of `66.9s`)** (also suffered old `720p ~500 kbps` encoder crush before our fix).
- **Facebook (`2379228135948367`):** `144` plays (`149` total, `5` replays), **`6.67s` avg watch time (`10.0%` of `66.9s`)**.
- **Channel Baseline (`n = 5` comparable pre-v6 episodes in `data/weekly_report.md`):**
  - Medians: YT `239` views, `48.6%` avg view %, `0.00` subs/1k, **`0.00%` shares (`4/5`)**; IG `117.5` views, `44.6%` skip rate. All comparable uploads show an early drop between **`4.8s – 9.4s`** (`-5.97%` to `-15.0%`).
- **Root Cause of `06` `1.3K` Ceiling:** Mid-video drift at `~6.7s–18.9s` inside a `66.9s` fictional SaaS/guru story + `0` saves/shares/viewer comments prevented expansion past the initial `~1.3K` Shorts seed wave.

### B. Direct Competitor Benchmark — `@RichieRook` (Live YT Data API + Whisper + Visual Strips)
- **Channel:** `1,010` subs, `731,516` views across `21` uploads, recent median `5,720` views (`11–12m` long-form got `32–119` views while `45–79s` Shorts exploded):
  1. `LrFgcQQRFKs` (*Why billionaires borrow money they don't need?*, `78.75s`, `241w`, `183.6 WPM`, `22.1` cuts/min) — **`516,819` views, `74` comments** (real *Buy-Borrow-Die* mechanism + **Jeff Bezos** tax comparison).
  2. `QkbBIC_Lv0k` (*Never Pay Your Hospital Bill Before Doing This*, **`48.45s`**, `186w`, **`230.3 WPM`**, smooth continuous cam) — **`118,516` views, `28` comments** in ~48h (actionable *240-day non-profit hospital charity care* rule + *"So save this video..."*).
  3. `V7vGY0AhhfY` (*He bought $3 million in coins and flew free*, **`45.45s`**, `177w`, **`233.6 WPM`**, `26.4` cuts/min) — **`27,724` views, `2` comments** (**Brad Wilson** + **U.S. Mint `$1` Coin** loophole).
- **Takeaway for Episode `08`+:** Stay tightly `46–52s` (~165–185w at brisk pacing), keep unobstructed `0–2s` bold dollar signs, and anchor every script in a **real-world consumer loophole, law, company practice, or named billionaire/economic mechanic** so viewers hit **Save, Share, and debate in Comments**.

---

## 4. Fresh 20-Video Research Artifacts (Generated From Raw MP4s)

- Full 7-Factor Breakdown Report (Script/Hook, Voice/Audio, Visual/Captions, World, Action, Props/Diagrams, Camera across all 20 MP4s): `C:\Users\sathv\.gemini\antigravity\brain\dc7b419a-2679-4116-90e3-65c618fa851e\fresh_20_videos_breakdown.md`
- Visual Carousel & Link Index of All 20 Fresh Contact Sheets + 20 Hook/Loop Strips: `C:\Users\sathv\.gemini\antigravity\brain\dc7b419a-2679-4116-90e3-65c618fa851e\fresh_20_sheets_gallery.md`
- Raw fresh telemetry & transcripts: `C:\Users\sathv\.gemini\antigravity\brain\dc7b419a-2679-4116-90e3-65c618fa851e\scratch\fresh20\fresh_20_telemetry.json`

---

## 5. Immediate Next Actions for Claude

1. **Schedule `07_looking_rich_broke` (`v2` 1080p MP4):**
   - Build SEO/publish packet via JSON + `tools/make_publish_packet.py`, run `youtube_upload.py` `--dry-run`, and schedule **`private` -> publish at `2026-12-06T23:15:00Z` (`04:45 AM IST` tomorrow `2026-12-07`, matching `06`'s winning `04:48 AM IST` US-evening window + ~48h spacing)**.
   - Cross-post **Instagram Reels (`1080p` via upgraded `tools/meta_upload.py`) & Facebook Reels** around **`12:00 IST` or `19:30 IST`** tomorrow (stronger historical IG/FB reach than `04:48 AM IST`).
2. **Pull Finalized `06` 48h YouTube Retention (`2026-12-07`):**
   - Run `.\pipeline\analytics\run_weekly.ps1 --live` to capture `06_grand_slam_offer` YouTube Analytics API retention (`engagedViews`, `averageViewPercentage`, drop seconds) once the 48h window closes.
3. **Add 3–4 CC0 / YouTube Audio Library BGM Tracks to `v6_studio/code/assets/music/`:**
   - Resolves `YPP AUDIO WARN` so `08_` rotates music instead of repeating `Hall of the Mountain King.mp3`.
4. **Build Episode `08` in Pure `@RichieRook` Save/Share Format:**
   - Ensure distinct YPP rotation (`archetype != irony_backfire`, `outcome != unexpected_backfire`, distinct world/cast from `07`), real-world named law/loophole/company hook (`46–52s`), `>=20` camera keys + `>=3` macro prop cutaways (`check_visual_cadence` PASS).
