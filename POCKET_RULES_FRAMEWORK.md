# Pocket Rules — Master Script, Choreography & Verification Framework (v1.0, Dec 2026)

## 1. Strategic Reality (YT Studio Data + Competitor Studies)
- **Channel Baseline:** Avg. View % is already strong (66–72% once viewers stay). Primary bottleneck = **Stayed to Watch (0–2s)** (15–31%; target >=70%).
- **Two-Piles Brand Rule:** KEEP viral mechanics (48–60s story pacing, 150–185 words at ~3.3 WPS, `<= 12w` mid-action hook, `<= 16w` one-breath sentences, nonstop camera/action cadence `<= 2.2s`, 1–2w captions, natural diegetic props). OWN Pocket Rules' visual skin (palette, hero cast, yellow-accent captions) to avoid mass-produced clone risk.
- **Engine Lock:** `v6_studio/code/` (`-Look lite` ONLY). Never use `-Look full`, `style3d/`, `tall_tale_episodes/`, or 2D `src/core/`.

## 2. 48–60s Hybrid Script Blueprint (150–185 Words, ~3.3 WPS)
1. **0–3s (`<= 12 words`) — Mid-Action Prediction Error / Shocking Contrast:** Drop two extreme contrasting outcomes immediately (no meta/passive/history openers). Frame 0 hero MUST fill `>= 35%` vertical height in non-`idle` motion + hero prop.
2. **3–10s (25–30w) — Stacked Open Loop:** Protagonist facing 3/4 toward camera + raise the "How/Why?" question.
3. **10–24s (45–55w) — Smug Doubter + Trap 1:** 2-character contrast (hero vs doubter) + concrete numbers + animated prop reveal.
4. **24–38s (45–55w) — Escalation + Physical Cutaway:** Escalate stakes + mandatory 1 Top-Down / Cutaway Explainer Shot showing the mechanism.
5. **38–50s (40–45w) — Twist / Karma Reversal:** Concrete proof flips the doubter's logic; reaction punch-in (`KICK`).
6. **50–60s (30–35w) — Earned Aha + Takeaway:** Punchy 1-line psychology takeaway (educational dramatization only; zero financial advice) with dynamic walk-off/pull-back (never >4s static finale).

## 3. Seven Non-Negotiable Choreography & Visual Rules
1. **Props-Per-Noun (`set.tsx`):** Every concrete noun in the script MUST appear and animate in-world on that exact word. Zero invisible objects.
2. **Composition Cadence:** New camera key or clear action/prop state change every `<= 2.2s`.
3. **Zero Back-of-Head:** Never show the back of the hero's head for `> 0.5s` (`0s` allowed in `0–15s`).
4. **Rick's Camera Energy (`takes.ts`):** Mandatory `KICKS` on shock numbers, fast `WHIPS` (3–5 frames max — NEVER a 1s blurred wall/box hold), and 1 cutaway/overhead shot per Short.
5. **Clean Rig & IK (`stage.ts`):** `-Look lite` only; valid 13 `LOOKS` IDs (`goldman, woman, man, grandma, youngman, youngwoman, shopper, shopper2, kid, magee, preacher, rancher, cop`); ban `shock/rage/grin`; cart `hold` IK strictly `sc: 1.0` in side or 3/4 profile; minimum `1.1m` lateral spacing during `point`/`talk`.
6. **Pocket Rules Captions (`Video.tsx`):** 1–3 words, lower-middle (~70% height), bold white with heavy black stroke + dark drop shadow + yellow highlight (`#FFD84D`) on key numbers/power words.
7. **Zero-Dead-Air Audio (`audio_engine.py` / `build_voice.py`):** Default voice **`en-US-AndrewNeural`**; cap inter-word pauses `<= 160ms`; integrated loudness `-15.5` to `-14.0 LUFS`; true peak `<= -2.0 dBTP`; CC0 music bed `-18 dB` with voice-activity sidechain ducking; semantic `foley_clean` SFX.

## 4. Two-Step Verification & Weekly Self-Improving Loop
- **Step 1 (Builder):** Freeze Stage 1 audio -> pass `gates.ts` (`hard=0`) -> render contact sheet (`sheet.py`).
- **Step 2 (Read-Only Critic):** Audit contact sheet/proxy against all 7 rules. Output ONLY numbered `FAIL` items -> fix 1 knob at a time -> compare Before/After -> revert instantly if worse.
- **Weekly Loop:** Batch 3–4 Shorts/week (every 48h, `03:30 IST`, `--tier1`, `en-US`, private first). Run `pipeline\analytics\run_weekly.ps1` every Sunday -> update `data/learnings.json` -> improve 1 measured bottleneck next week.