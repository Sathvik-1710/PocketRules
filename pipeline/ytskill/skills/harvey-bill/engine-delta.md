# Engine Spec Delta (for the coding agent)

Scope: `src/core/director.js`, `kit.js`, `emotions.js`, `tools/capture.mjs` in `D:\Roshan\PocketRules`. This was written from the described behavior, not from reading the code, so map names to the actual functions and keep the existing 30fps 1080x1920 Chrome Canvas renderer.

## 1. director.js
**Current behavior to remove**
- One static frame per sentence (3.5-4.0s).
- Bill frozen at y=1230, `hip` pose, `neutral` ~70% of the time.
- Floating halftone circle with a spinning sticker from the `LEX` keyword lookup.
- `settingBg()` blurring settings to 4.5% gray lines.

**Required changes**
1. Accept the sub-shot JSON from `shot-spec.md`. `makeShot(p, i, j, parts)` becomes `makeShot(subShot)`, where each sub-shot is 1.5-2.2s.
2. Add `mode` dispatch: `closeup_face`, `split_vs`, `pov_object`, `desk_confrontation`, `hand_override`, `scale_contrast`, each with its own layout function.
3. Add a camera layer: `scale_from/scale_to`, `move`, `angle`; implement as a canvas transform applied before all draws (push_in, pull_out, snap_cut, handheld).
4. Retire the `LEX` sticker-in-circle path. Props are drawn as part of the scene (phone, receipt, note, contract) and handled by hands.
5. `settingBg()`: render scenes visible by default (`blur` 0.0, hard max 0.15).
6. Add `snap_split` and `ink_wipe` transitions; `hard_cut` is the default.
7. Add a lint step before render: a function that validates the JSON against the rules in `SKILL.md` and aborts with a readable error.

## 2. kit.js (Bill's drawing)
- **Silhouette:** tailored suit jacket with sharp shoulders and a lapel, pocket square optional, tie with a clean knot. Keep the engraved Franklin head and $100 bill texture.
- **Poses (new):** `lean_in`, `arms_crossed`, `tie_tug` (as calm composure, slower easing, no glitch jitter), `shoulder_shrug`, `walk_off`.
- **Hands:** keep `manHand()` and add named prop anchors (`prop.corner_tl`, `prop.center`, `prop.edge_r`) so a hand can cross out, stamp, slam, slide, tap, flick, circle on a given prop.
- **Props library:** phone (with a notification), receipt, contract with tappable lines, shopping cart, price tag, desk lamp, ledger, sticky note.
- **Framing helpers:** `bill.drawFaceMacro()` renders the face at 70-85% frame height with enough linework detail to read at that size.

## 3. emotions.js
- Add `smirk_crooked` (one corner up, asymmetrical), `brow_raise` (single eyebrow), `eyes_flat`, `unbothered`, `amused`, `cold_stare`.
- Eye-flick animation (looks at viewer, then at prop, then back).
- Rule: `neutral` capped at 20% of any Short's runtime (the director must reject scripts above it).
- Expression transitions ease over 4-6 frames, never snap except on the cliff-break.

## 4. tools/capture.mjs
- No change in resolution/frame rate. Ensure camera transforms and sub-shot cuts at non-integer second boundaries round to the nearest frame.
- Output SFX cue timestamps as a JSON sidecar so audio is placed on the cut frame.

## 5. Acceptance tests
- Render the flagship script (`flagship-01.md`) and confirm: 13 sub-shots, all between 1.5-2.2s (except one punch shot), 5+ modes, a visible change at 4.4-4.8s, zero floating-icon circles, neutral face under 20%.
- Run the lint against a deliberately bad script (one banned phrase, two same-mode consecutive shots) and confirm it fails with a clear message.
