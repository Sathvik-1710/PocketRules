# PocketRules `v7_blender` Playbook (`SKILL.md`)

Authoritative storytelling, acting, camera, and audio production spec for both **`--format short`** (55–65s, 9:16 `1080x1920@24`) and **`--format long`** (5-min, 16:9 `1920x1080@24`). All episode scripts MUST pass `tools/01_check_script.py` before voice generation or Blender assembly.

---

## 1. Narrative Structure

### `--format short` (7-Beat Viral Narrative Arc, `150–230` words / ideal `165–215`)
1. **Beat 1 (`0–3s`) — `hook` (Mid-Weird-Action Hook):** Open in medias res with a character caught mid-strange physical act paired with concrete visual stakes. **ZERO generic intros** (`"Did you know"`, `"Have you ever"`, `"In this video"`, `"Today we'll learn"`, `"Here is why"`, `"Stop scrolling"`, `"Wait until the end"`). Shot 1 MUST carry a concrete physical `action_note`.
2. **Beat 2 (`3–15s`) — `contrast` (Contrast / Escalation):** Establish normal expectation vs. the character's baffling behavior and raise the stakes.
3. **Beat 3 (`15–30s`) — `rehook` + `fakehead`:** Introduce an apparent contradiction or false assumption where the character appears to be losing, wasting money, or looking foolish.
4. **Beat 4 (`30–42s`) — `pivot` (Reveal Pivot at `52–76%` of total words):** Flip the entire premise (`"You see,"`, `"Turns out,"`, `"Because in reality,"`) — reveal why the weird act was actually optimal.
5. **Beat 5 (`42–52s`) — `proof` (Mechanism / Proof):** Concrete math, comparison numbers, or a `MACRO_INSERT` prop inspection proving how it works.
6. **Beat 6 (`52–58s`) — `payoff` (Payoff / Rule):** One crisp, memorable pocket rule takeaway.
7. **Beat 7 (`58–62s`) — `loop_bridge` (Seamless Loop Bridge):** Final phrase grammatically feeds straight back into word 1 of the hook (so autoplay sounds continuous). **Zero spoken CTAs** (`subscribe`, `like and share`, `comment below`, `hit the bell`, `link in bio`, `follow for more`). Put engagement questions strictly in `pinned_comment_dilemma`.

### `--format long` (`700–1000` words, ~`4.0–5.8 min`)
- Uses the same Beat 1 mid-action `hook` + `contrast` + `pivot` + `payoff` + `loop_bridge`, chaining **3–4 mini-arcs** with **at least 3 explicit `rehook` beats** spaced roughly every `45–60s` so retention never flatlines.

---

## 2. Strict Lip-Sync Rule (`VO` vs. Character Dialogue)

- Every line in `episode.json` MUST declare `"speaker"` (`"narrator"` or a cast member ID/role from `pocket_cast.ROLES`) and `"is_dialogue": true | false`.
- **Narration lines (`speaker == "narrator"`):** MUST have `"is_dialogue": false`. Narrator VO NEVER drives a character's mouth (`toonrig.Toon.speak()` emits a warning if called with `is_dialogue=False` or `speaker_role="narrator"`). During narrator lines, characters act silently through body poses, gaze (`look`), brows, and closed-mouth `EXPR` states (`vis="M"`).
- **Dialogue lines (`is_dialogue: true`):** Reserved strictly for quoted/spoken character dialogue — typically **1–4 short punchy lines per Short** (`<= 35%` of total word count; ideal `<= 30%`). Drives discrete `M`/`A`/`E`/`O` visemes with `0.15s` pause-snap-to-closed hygiene and zero forced tooth grins.

---

## 3. Body-First Acting & `pocket_face` Expression Rules

- **No frozen statues:** Never hold an unmoving pose longer than `1.5s`. Pair subtle breathing/weight shifts (`lean`, `squash`, `hop`, `dir`) and intentional arm/prop actions on every beat.
- **Discrete Expressions (`pocket_face.EXPR`):** `neutral`, `happy`, `fake`, `sad`, `smirk`, `worried`, `surprised`, `closed`, `wink`, `angry`, `smug`, `tired`, `proud`, `rage`, `grin`, `shock`.
- **Peak-Only Teeth Rule:** Rest mouths stay compact (`10–15%` head width). Teeth (`rage`, `shock`, `fake`, `grin`) and color flushes (`red`, `purple`, `blush`, `pale`, `sick`) + `sweat` are reserved strictly for emotional peak beats.

---

## 4. 4-Shot Camera Grammar & Pacing

- Valid `cam_type` values on every shot:
  - `ESTABLISH`: wide environment framing + character spatial relationship
  - `MEDIUM_2SHOT`: two-character interaction / waist-up confrontation
  - `CLOSEUP_REACT`: tight face + shoulder reaction beat (brow/eye/flush clarity)
  - `MACRO_INSERT`: prop/object/sign/receipt close-up proving Beat 5 numbers or physical clues
- **Pacing Target:** Overall **Average Shot Length (ASL) `2.0–4.2s`** (sweet spot `2.5–3.5s`). Allow `0.5–0.8s` rapid-cut montage/escalation flurries; avoid static shots `> 6.0s`.

---

## 5. Audio & Pause-Pocket Rules

- **VO Master:** `-14.0 LUFS` integrated loudness (`-1.0 dBTP` true peak).
- **BGM Bed:** Ducked cleanly to `-28 to -32 LUFS` under speech so dialogue/narrator transients cut cleanly.
- **Pause Pockets (`pause_after_s`):** Leave intentional `0.3–0.6s` silent pockets after surprise/joke/pivot lines so Foley SFX (`sfx_cue`) and deadpan expression holds land cleanly.

---

## 6. Dual-Format & Render Backends (`core/render_profile.py`)

- **Local Rapid Iteration:** `--format short|long --backend local_eevee --quality preview|final` (`BLENDER_EEVEE`, raytracing OFF, `use_persistent_data=False`, `AgX`).
- **Cloud Final Cycles:** `--backend cloud_cycles --quality final` (`CYCLES`, `OPTIX -> CUDA -> HIP -> ONEAPI`, 48 spp + OpenImageDenoise) packaged via `cloud/cloud_bundle.py` and rendered with `cloud/cloud_render.ipynb`.

---

## 7. World Density & Hero Prop Rule (`sets/world_dressing.py`, `core/prop_physics.py`)

- **Zero Empty Shelves or Bare Walls:** Any shelving unit inside camera view MUST be populated via `populate_shelf(..., style="grocery"|"office")` or equivalent dense props; every set must maintain foreground/midground/background depth.
- **2–4 Bespoke Hero Props per Episode:** Every episode MUST craft or stage 2–4 bespoke focal Hero Props (e.g., `build_hero_car_wheel`, `build_rag_prop`, `build_cash_stack`, `build_gold_coin`, `build_clipboard_or_ticket`, or `macro_kit` receipts/signs) attached cleanly via `PropGripController` / `actions_kit.py`.
- **Mandatory Prop State-Change or Cutaway:** Include at least **1** visible prop state-change, physical transfer, or cutaway per episode (`animate_wipe_reveal`, `hand_over`, `slam_on_surface`, `animate_toss`, `animate_cascade`) rather than static furniture.

---

## 8. Measured Ricks Clips & Premium Light Specs (`v7.2` Baseline)

Borrowed directly from `RICKS_STYLE_BIBLE.md`, `look_summary.json`, `03_CAMERA_GRAMMAR.md`, `08_PREMIUM_LIGHT.md`, and `RICKS_SCRIPT_FRAMEWORK.md`:

- **Color & Contrast Targets:**
  - **HSV Saturation (`sat_mean_pct`):** `42.28% – 65.28%` (rich saturated walls, brick, wood, props; zero washed-out grey-tan).
  - **Black Level & Dynamic Spread:** `lum_p01 = 1.71–21.47`, `lum_p95 = 189.12–244.97`, `lum_std = 55.14–68.94`, `p95 - p05 = 183.19–229.28`. Keep `~23%` shadow area with warm/cool tinted shadows (`#382734`, `#242547`, `#120D0E`), `AgX - Medium High Contrast`, dedicated actor Rim Light, and vignette corner/center ratio `0.396–0.835`.
  - **Face Readability:** Off-white `#fdf9f6` faces (`#F7F5EE–#FFFFFF` rendered highlights) stay crisp against darker/richer backgrounds with zero milky haze.
- **Camera Movement & Pacing (`03_CAMERA_GRAMMAR.md`):**
  - Camera moves continuously in **`88.0% – 100.0%`** of frames (`77% > 10%/s`, `97% > 2%/s`). Default move priority: `push_in` (`53%`, landing on noun/verb), `pull_out` (`22%`), tilt/crane (`13%`), arc/pan (`12%`). Velocity peaks at `~40%` of move with soft ease-out settle.
  - Accent transitions: 4-frame `snap_zoom` (`+18%` focal punch with overshoot/settle), 4-frame `whip_pan`, and 5-frame `add_impact_shake` on `slam_on_surface`/`toss` impacts.
- **Ricks Language & Audio Mix Targets (`RICKS_SCRIPT_FRAMEWORK.md`):**
  - Concrete camera-ready verbs + 5th–6th grade nouns (`0` textbook years/dates, `0` generic `"Did you know"` openers), `"You see..."` pivot bridge, short `5–9` word cocky doubter quoted line, callback final line with hard cut (`0` outros/CTAs).
  - Mix targets: `-14.0 LUFS` (`LRA 1.8–3.2 LU`), `-2.1 to -3.1 dBTP` headroom (`<= -1.5 dBTP`), music bed `16–23 dB` below VO, `0.99–2.48` synced SFX onsets/s (`tonal_ding`, `high_swoosh`, `mid_pop_or_accent`).


