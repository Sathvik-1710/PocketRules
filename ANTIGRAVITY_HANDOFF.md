# GOOGLE ANTIGRAVITY — CONSOLIDATED HANDOFF (SELF-CONTAINED)

> This document is the COMPLETE context. You need NO prior chat, NO external notes.
> Everything required to finish the job is inline below. If something is not written here,
> it is not assumed — read the file paths given and verify.

---

## 0. MISSION (one sentence)
Finish and visually polish episode `06_grand_slam_offer` of the Pocket Rules engine so it
renders a broadcast-quality 58–64s vertical (1080x1920) 3D micro-movie Short that passes all
gates AND a vision-model visual QA with zero critical defects, then produce the final 1080p MP4.

## 1. DEFINITION OF DONE (acceptance = all true)
1. `python src\engine\tools\script_gate.py 06_grand_slam_offer` → `PASS` (150–230 words, ≥9 beats, hook ≤18w).
2. `.\run_v6.ps1 -Video 06_grand_slam_offer -Mode gates -Look lite` → `hard=0`.
3. A vision model (you, Antigravity, are vision-capable — LOOK at the frames directly) returns
   **no critical defects** (no floating props, no head/face clipping, no edge-cropped faces,
   no camera blocked by a wall, no reused/static compositions) on the 11 beat frames.
4. Final file exists and is non-trivial size:
   `v6_studio\code\out\06_grand_slam_offer_lite_1080p_v*.mp4`.
5. The 5 viral mechanics (M1–M5, §4) are all present and the signature palette (§3) is intact.

## 2. ENVIRONMENT & HARD COMMANDS
- Repo root: `D:\Roshan\PocketRules`  (Windows 11, PowerShell 5.1, Node v24, Python 3.14).
- Engine root: `D:\Roshan\PocketRules\v6_studio\code`
- **ALWAYS run from the engine root** (`workdir = D:\Roshan\PocketRules\v6_studio\code`).
- Voice + word timings + `timeline.ts`:  `python src\engine\tools\build_voice.py 06_grand_slam_offer`
- Gates only:            `.\run_v6.ps1 -Video 06_grand_slam_offer -Mode gates -Look lite`
- Contact sheet (11 PNGs):`.\run_v6.ps1 -Video 06_grand_slam_offer -Mode sheet -Look lite`
- Single still:          `.\run_v6.ps1 -Video 06_grand_slam_offer -Mode still -Look lite -Frame <f>`
- Fast 540p preview:     `.\run_v6.ps1 -Video 06_grand_slam_offer -Mode preview -Look lite`
- Final 1080p:           `.\run_v6.ps1 -Video 06_grand_slam_offer -Mode full -Look lite`
- `run_v6.ps1` auto-versions outputs (`_v1/_v2/...`) and NEVER overwrites. Sheet frames are written to
  `out\_sheet_tmp\s00.png … s10.png` then the folder is DELETED after tiling — so QA the frames
  by extracting them from the MP4 or by running `-Mode still` per beat BEFORE the folder is cleaned.
- Full 1080p render ≈ 5–7 min on this GPU (~1986 frames). Sheet ≈ 1–2 min. Use a background/monitor
  process so it is not aborted mid-render.

### Extract the 11 beat frames from a finished MP4 (for vision QA)
Beat start frames (30fps) for the CURRENT timeline:
`hook 30, setup 105, act1 304, but1 534, act2 771, but2 1027, fakeout 1233, crash 1360, mirror 1543, climax 1646, payoff 1886`
```
$tmp="C:\Users\sathv\AppData\Local\Temp\kilo\qa_frames"; New-Item -ItemType Directory -Force -Path $tmp | Out-Null
$mp4="D:\Roshan\PocketRules\v6_studio\code\out\06_grand_slam_offer_lite_1080p_v1.mp4"
$frames=@(30,105,304,534,771,1027,1233,1360,1543,1646,1886); $i=0
foreach($fr in $frames){ $t=[math]::Round($fr/30.0,3); & ffmpeg -y -ss $t -i $mp4 -frames:v 1 -q:v 2 (Join-Path $tmp ("s{0:D2}.png" -f $i)) 2>$null; $i++ }
```

## 3. ENGINE LOCK — NON-NEGOTIABLE (violating any = broken output)
- **Active engine ONLY**: `v6_studio\code\` (Remotion v4 + Three.js + @react-three/fiber, TypeScript).
- **Archived / DO NOT touch or mix**: `src/core/` (2D), `style3d/` (Blender), `tall_tale_episodes/`.
- **ALWAYS `-Look lite`** (`src/engine/chars/`). NEVER `-Look full` (`chars_full/` = glowing hats,
  harsh faces, tie clipping).
- **Valid character IDs (13, from `charparts.ts`)**: `goldman, woman, man, grandma, youngman,
  youngwoman, shopper, shopper2, kid, magee, preacher, rancher, cop`. Do NOT use `baker`, `banker`, etc.
- **Clean expressions only**: `neutral | happy | sad | smirk | worried | surprised | closed | wink |
  angry | smug | tired | proud`. AVOID `shock | rage | grin` (peak-only giant teeth mouths).
- **2-bone cart grip**: `hold: {p:[x,y,z], ry, sc:1.0, id:0, k:1}` — `sc` MUST be 1.0 (larger folds
  elbows into chin). Shoot cart pushes from side / 3-4 profile, never dead-front.
- **Bloom-safe colors**: never `#ffffff`/`#fbf5e4` on meshes. Use the signature palette (§ below).
- **No financial advice** in VO ("buy this", "invest", "you should"). Educational dramatization only.
- **Never commit secrets** (`.secrets/`, API keys). Uploads start private.

### Signature palette (episode `look.ts` → `PALETTE`) — keep intact
`paper #e8dcc0, brass #c9a227, gold #d4a017, goldPop #FFD84D (2D captions only), green #2e8b57,
red #c0392b, walnut #6b4a2b, oak #b8a888, ink #2b2b2b, cream #f2ead2, night #26304a, floor #c2a878`.

## 4. THE 5 MANDATORY VIRAL MECHANICS (script + edit MUST contain all)
- **M1 Weird-Action Hook (0–3s, ≤18w)**: Frame 0 = a body doing a strange physical act with a prop
  + a `$`/number. SFX hit @0.12s. Test: "Wait—why is he doing that?!"
- **M2 Rehook (~5s cliff)**: a new question/reversal at ~5s + camera WHIP to a new angle by 4.8s.
- **M3 Fakeout (34–40s)**: the smart hero looks wrong/weak for 3–5s; rival seems to have won.
- **M4 Delayed Payoff**: the mechanism is withheld until the crash reveal, recontextualizing prior beats;
  payoff feels earned by the hero's quiet consistent work.
- **M5 Seamless Loop**: last line loops grammatically back to Frame 0; short, ironic, no CTA/"subscribe".

## 5. MEASURED DNA (targets — do not guess, these are from 6-channel reverse engineering)
Duration 58–64s · 205–220 words · ≥200 WPM · 3.5 wps · 24–30 shots · 1.8–2.2s/shot · ≥18 cuts/min ·
captions 0.3–0.5s, 1–3 words · 120–200 labels · 24–30 SFX on prop entrance · ≥95% moving camera ·
new composition ≤2.2s · -15 LUFS · peak ≤-1.5 dBFS · music bed -18 dB (vol 0.14).
Full table + sources: `D:\Roshan\PocketRules\ENGINE_DNA.md`. Per-channel studies:
`D:\Roshan\PocketRules\analysis\reels_reverse_engineered\*\report.md`.

## 6. CURRENT STATE (already done — DO NOT redo)
- **Script rewritten & gate PASS** (230 words, 11 beats). File:
  `src\videos\06_grand_slam_offer\script.txt`. It uses but/therefore loops, jagged rhythm,
  villain = "buying the dream instead of doing the work", loops back to taping a bill.
- **Voice + timeline FROZEN**: `build_voice.py` run → `dur=66.90s, words=230, pauses_trimmed=49`,
  `en-US-AndrewNeural`. `timeline.ts` `SHOT_REAL` and `END_REAL=66.90` regenerated.
- **Audio present**: `public\06_grand_slam_offer\voice.wav` + `bed.wav` (music bed exists).
- **CRITICAL BUG FIXED**: episode `look.ts` `TOD` used `'dusk'` which is NOT a valid engine `Tod`
  (`'day'|'golden'|'workshop'|'indoor'`, see `src\engine\look\look.ts:22`). That made
  `LOOK_LIGHT['dusk']` undefined → `Cannot read properties of undefined (reading 'sunOff')` at
  `src\engine\render\Video.tsx:51/58`. Fixed to `[[0,'day'],[60.7,'golden']]`. DO NOT reintroduce `dusk`.
- **Framing fix A applied**: `stage.ts` `CHAR_Z_OFFSET = 1.6` (was 1.0). 1.0 put the cast ON the desk
  front edge (waist slice) and ON the studio recording-camera box at world z=-5.0 (a black `#1a1a1a`
  cube over the face). 1.6 clears both.
- **Framing fix B applied**: `takes.ts` `fakeout` & `mirror` cameras changed to az≈160–172 (shoot from
  the home-office side, on −z, looking +z at the mirror backdrop) so the WS radius stays INSIDE the room.
  Previously az≈−22 threw the camera to large +z, OUTSIDE the room behind the z=5.5 mirror wall → occlusion.
- **Last full 1080p MP4 in `out\` is from the OLD script** — it must be re-rendered.

## 7. FILE MAP (episode = `src\videos\06_grand_slam_offer\`)
- `script.txt` — VO script, `[beat]` tags. Gate-checked.
- `look.ts` — `TOD`, `PALETTE`, `INTERIOR`, `MOOD`, (dead `LOOK_*` blocks — engine uses its own).
- `solids.ts` — `ROOM_DEFS: SolidDef[]` (walls, desks, props) + `GATE_WAIVERS`.
- `set.tsx` — `SetBefore`/`SetAfter`: bespoke geometry, materials, per-beat dynamic props, coin stacks.
- `stage.ts` — per-beat cast placement (`people: PersonP[]`), `CHAR_Z_OFFSET`, holds.
- `takes.ts` — `TAKES: Take[]` camera keys per beat (`K(at, who, size, az, el, fov, opts)`).
- `timeline.ts` — GENERATED (`SHOT_REAL`, `SHOT_START`, `WORDS`, `END_REAL`). Do not hand-edit.
- `sfx_map.json` — per-beat SFX with `offset` (relative to beat start; survives retiming).
- `words.json` — GENERATED word timings.
- Engine camera convention: `az 0` = camera on +z looking −z; `+az` rotates toward +x. See
  `src\engine\camera\takes_api.ts`.

## 8. RESEARCH / VERIFICATION STYLE (how to "see" without guessing)
You ARE vision-capable. Use it as the QA loop — never ship blind:
1. Render sheet or extract frames (§2).
2. OPEN each PNG with your vision and critique against the checklist in §9.
3. Fix ONE knob at a time (position / height / color / material / camera az/el/size). Re-render. Re-QA.
4. Root-cause each defect; do not paper over it. Log the numbered defect → knob → result.
If you ever need an external model as a second opinion, a Gemini key can be supplied by the user
(set `GEMINI_API_KEY`); a working call pattern is `POST https://generativelanguage.googleapis.com/v1beta/models/gemini-flash-latest:generateContent?key=...`
with inline base64 PNG parts. (Do not assume a key exists — ask the user.)

### Vision QA prompt (use verbatim)
```
You are a read-only QA critic for a 3D animated YouTube Short (1080x1920, 30fps). The 11 frames are one per story beat, in order:
s00 hook (man tapes $20 to laptop, screams), s01 setup (Marco's studio), s02 act1 (writes plan),
s03 but1 (Marco+Sarah pizza), s04 act2 (Marco flexes, coins), s05 but2 (dead VIP chat, coins fall),
s06 fakeout (gym mirror, looks weak), s07 crash (whistleblower, coin avalanche),
s08 mirror (map+compass on bench), s09 climax (gold stack rising), s10 payoff (tapes bill, golden).
Report ONLY objective defects, most severe first, NUMBERED. Check: FLOATING PROPS (not on surface/hand,
no contact shadow), CLIPPING (hats/ties/limbs/props through walls/desks/bodies), EDGE-CROP (face cut by
frame), PALETTE (muddy/too dark; name 2 worst colors), LIGHTING (flat/blown/dark faces), STORYTELLING
(can you tell what happens without audio?), EYE-LEVEL DETAIL (background rich or bare?), STATIC (identical
to previous beat?). One line per defect: [#beat sNN.png] TYPE: problem + single knob to change.
End with "TOP 3 FIXES:". If a frame is acceptable, do not list it.
```

## 9. KNOWN DEFECT LIST (from the last full vision QA — verify each is resolved)
1. Black prop cube over the face — s01/s03/s04/s07 (studio recording-camera box). → FIXED by CHAR_Z_OFFSET 1.6. VERIFY.
2. Desk slices character waist — s00/s02/s09/s10. → FIXED by CHAR_Z_OFFSET 1.6. VERIFY.
3. Camera blocked by wall in gym — s06/s08. → FIXED by takes.ts az≈165. VERIFY.
4. Reused/static compositions — s02≈s00, s09≈s02. → LIKELY STILL OPEN. Differentiate camera size/angle
   per beat in `takes.ts` (e.g., make act1 a true top-down notebook CU, climax a low hero-angle, payoff a
   distinct wide) and vary `stage.ts` poses.
5. Floating coins, no contact — s07 (crash coin avalanche). → OPEN. Coins use a physics drop; ensure they
   land on the floor (y≈0.06) with `castShadow` and settle, not hover mid-air at frame time.
6. Edge-crop youngwoman — `but10` (f504–522), gate warning (soft, not hard). → OPEN (soft). Adjust the
   but2 `youngwoman` MS camera (takes.ts) or her x so the face clears the frame edge.

## 10. STEP-BY-STEP IMPLEMENTATION GUIDE
**Phase 0 — Sync.** Read §0–§9. Confirm `git status` clean-ish. Do not touch archived dirs.
**Phase 1 — Verify script/voice.** Run script_gate (expect PASS 230w). If you change the script, re-run
`build_voice.py` and re-freeze. Keep ≤230 words, 11 beats, M1–M5.
**Phase 2 — Gates.** `.\run_v6.ps1 -Video 06_grand_slam_offer -Mode gates -Look lite` → require `hard=0`.
Fix any hard gate before rendering. (Soft EDGE warnings are acceptable but note them.)
**Phase 3 — Render sheet** (background, do not abort). Extract/keep the 11 PNGs.
**Phase 4 — Vision QA** (§8 prompt). Produce the numbered defect list.
**Phase 5 — Fix loop.** For each defect, change ONE knob in the right file (§7), re-render sheet, re-QA.
Prioritize order: clipping/floating (realism) → camera-block → palette/lighting → static/storytelling → edge-crop.
Stop when no critical defects remain.
**Phase 6 — Preview (optional but recommended).** `-Mode preview -Look lite`; check pacing/audio sync/motion.
**Phase 7 — Final 1080p.** `-Mode full -Look lite` (background). Confirm `SAVED: out\06_grand_slam_offer_lite_1080p_v*.mp4`.
**Phase 8 — Final QA on the MP4 frames** (§2 extract). If clean → DONE (§1). If not → back to Phase 5.
**Phase 9 — Report.** Output path, gates result, QA result, and any remaining soft warnings.

## 11. GLOSSARY / PITFALLS (out-of-context traps)
- `Tod` = `'day'|'golden'|'workshop'|'indoor'` ONLY. `'dusk'/'dawn'/'night'` are episode-local dead code → crash.
- Characters are unlit painted billboards; a dark prop at the same z as the cast reads as a "cube on the face".
- `CHAR_Z_OFFSET` shifts ALL non-gym cast; gym beats use `GYM_AREA` directly (no offset).
- `az 0` = camera +z; gym at z=4 with mirror at z=5.5 → front cameras must use az≈180 to stay in-room.
- Sheet mode deletes `out\_sheet_tmp` after tiling — QA via MP4 extraction or `-Mode still`.
- SFX `offset` is per-beat relative; retiming the VO does not break it.
- `timeline.ts`/`words.json` are generated — edit the script + run `build_voice.py`, never hand-edit them.
- Full render is slow; always background it. Never `-Look full`.

## 12. KEY SOURCE REFERENCES
- Engine `Tod`/look: `src\engine\look\look.ts` (type at :22, `todAt` at :236, `LOOK_LIGHT` at :83).
- Render light use: `src\engine\render\Video.tsx:51,58,185`.
- Camera API: `src\engine\camera\takes_api.ts`.
- DNA: `D:\Roshan\PocketRules\ENGINE_DNA.md`.
- Project SOP: `D:\Roshan\PocketRules\CLAUDE.md`.
- Channel studies: `D:\Roshan\PocketRules\analysis\reels_reverse_engineered\*\report.md`.
```
```