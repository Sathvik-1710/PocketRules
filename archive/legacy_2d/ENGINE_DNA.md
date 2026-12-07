# Pocket Rules — ENGINE DNA v2.1 (19-Reel Multimodal Reverse-Engineered Standard)

> Synthesized from **all 19 reference Shorts/Reels** in `D:\Downloads\reels\` via Whisper word-level timing (`faster-whisper` base), `ffmpeg` signal analysis (`ebur128`, `silencedetect`, scene-cut & transient onset sweeps), and `gemini-2.5-flash` full video+audio inspection across **8 directorial pillars**.
>
> **Full Per-Reel Dossiers (19/19):**
> - Master JSON: `analysis/reels_reverse_engineered/all_19_deep_dna.json`
> - Quantitative table: `analysis/reels_reverse_engineered/all_19_metrics.json`
> - Per-reel folders (`deep_report.md`, `deep_dna.json`, `whisper_transcript.json`, `loop_seam.jpg`): `analysis/reels_reverse_engineered/<slug>/`

---

## 1. Master Numeric Envelope (17 Standard English Shorts, 46.6s–72.4s)

| Pillar | Parameter | Observed Range (n=17) | Observed Median | Pocket Rules v2 Target |
|---|---|---|---|---|
| **Duration** | Total runtime | 46.63 – 72.42 s | **59.54 s** | **55 – 64 s** |
| **Narration** | Word count | 131 – 254 words | **219 words** | **195 – 225 words** |
| **VO Timing** | Net WPM | 168.6 – 253.2 WPM | **212.0 WPM** | **195 – 215 WPM** |
| **VO Timing** | Active Speaking WPM | 206.0 – 305.0 WPM | **257.0 WPM** | **240 – 265 WPM inside clauses** |
| **VO Timing** | Words per sentence | 7.0 – 18.0 w/sent | **12.2 w/sent** | **8 – 13 words/sentence** |
| **VO Pauses** | Micro-pauses >250ms | 11 – 36 pauses | **23 pauses/Short** | **18 – 26 deliberate pauses** (0.26–0.45s before reveals & punchlines; never trim all gaps!) |
| **Camera** | Hard cuts/min (`0.20`) | 0.0 – 34.8 / min | **16.1 / min** | **2.1 – 2.8 s avg composition** OR continuous directional tour |
| **World** | In-world diagrams / X-rays | **17 / 19 reels (89%)** | Present | **Mandatory ≥1 3D cutaway / arrow diagram** explaining the hidden mechanism |
| **World** | Diegetic signs / boards | **17 / 19 reels (89%)** | Present | **Mandatory eye-level world signage** anchored to story turns |
| **Lighting** | Color-temp & light shifts | **16 / 19 reels (84%)** | **2–3 shifts** | **Daylight/warm setup → cool night/rain/lab tension → dawn/warm reveal** |
| **Audio** | Integrated Loudness | `-13.9` to `-16.8` LUFS | **`-14.1 LUFS`** | **`-14.2 LUFS` (±0.4)**, **LRA 2.0–2.8 LU**, Peak ≤ `-1.5 dBFS` |
| **Audio** | Music bed + SFX spikes | 0 – 41.0 spikes/min | **13.8–22 / min** | Escalating BGM (`0.17 -> 0.26`, `0.035` 0.42s twist drop) + **20–32 Foley cues/min** from `sfx_map.json` |
| **Captions** | Position & chunking | 65–75% height, 1–4 words | **~70–75% height** | **Strict 1–2 lowercase words**, beat- & sentence-clamped (`timeline.py`), word-by-word `#FFD84D` voice sync |

---

## 2. Scripting & Narration — Story-First Misdirection ("Worm, Lions & Ducks")

> **Why Scripts Fail:** Turning a book concept or business framework into a masked lecture (*"Outcome, Time, Effort, Math"*). Top reels hide the takeaway until the final 20% and hook viewers through **human predicament, unfairness, or paradox**.

### Proven Archetype Distribution Across All 19 Reels
- **`paradox_perspective_flip` (7/19):** *Fast Locksmiths*, *Flooded Submarine*, *Wiped Chalk Tire*, *Gentleman Thief*, *Leaking Pots*, *Spilled Tea Samurai*, *Ponytail Rule*
- **`historical_clever_hack` (7/19):** *Infinite Candle*, *Dragon Jar*, *Nobel Jar*, *Outrun a Fire*, *Weigh an Elephant*, *Castle Step*, *1,600-Mile Haircut*
- **`escalation_experiment` (4/19):** *How Do Buffets Work*, *Machine Gun in 1400*, *How Sharp Can a Sword Get*, *10,000 Peas Wall*
- **`underdog_vindication` (1/19):** *Why Physics Books Use This Kid's Name (Mpemba)*

### The 5-Beat Story-First Architecture
1. **0–4s Paradoxical Hook (`M1`):** Open mid-action on an absurd contradiction with concrete props (*"A locksmith got so good at locks people stopped paying him"* / *"He buried cracked leaking pots in a desert drought"* / *"A worm says he fears ducks, not lions"*). Never state the concept name.
2. **4–20s Relatable Judgment (`M2`):** Normal characters mock, rage, or doubt the hero (*"50 bucks for 10 seconds?!"* / *"Her cat could have done that"* / *"Even the guard doubled his peas to laugh at him"*). Lock in viewer curiosity using short 8–12 word sentences and 2nd-person `YOU` empathy where helpful (`How Do Buffets Work`, `Ponytail Rule`, `Castle Step`).
3. **20–38s Escalation & Fakeout (`M3`):** Stakes compound via physical counters (*100, 200, 300 wallets*; *WEEK 3 → DAY 93*; *5 tickets*) until conventional logic fails completely.
4. **38–54s Perspective Flip + Visual Cutaway (`M4`):** Reveal the hidden mechanism with an **in-world 3D diagram/X-ray** (*brass pin tumblers lifting*, *upside-down glass in bathwater*, *roots hugging clay*, *air valve like clock hands*, *hollow candle core*). Then deliver 1 punchy relatable takeaway without preachy phrasing.
5. **54–60s Syntactic + Visual Match-Cut Loop (`M5`):** Final line bridges grammatically back into Word 0 (*"...and for the second time..." → "...This man just spilled his hot tea..."*) while cutting visually to Frame 0's framing/pose.

---

## 3. World-Building, Props & Environmental Architecture

Every single top reel stages **3 distinct spatial depth planes** inside grounded, colorful environments — never empty rooms with one desk and blank walls:

1. **Multi-Zone Worlds:** Link 3–5 concrete locations (e.g., *Castle Spiral Tower + Exterior Gate + Bedroom*; *Porch in Rain + Van Interior + Living Room*; *Storefront Exterior + Buffet Line + Drink Station + Dining Tables*).
2. **Foreground / Midground / Background Stacking:**
   - **FG:** Door frames, porch railings, chocolate fountain rims, stacked textbooks, grass stalks, jail bars framing the lens edge.
   - **MG:** Interactive props actually grabbed, poured, measured, or knelt beside (`$50` paper receipt in handle, tea bowl whisked on tatami, water bucket on pulley, ruler on stone stair).
   - **BG:** Readable eye-level diegetic signage (`ALL YOU CAN EAT $15`, `UNIVERSAL PHYSICS → MPEMBA'S PHYSICS`, `THE LOUD DUKE → LORD THUNDER`, `2 HOUR PARKING`), windows with sky/rain outside, and secondary background actors.
3. **Mandatory In-World Diagrams (17/19 Reels):**
   - Draw mechanics physically inside the 3D frame: **pressure arrows** (*Submarine*), **cutaway earth/roots** (*Leaking Pots*, *Fire*), **swing radius arcs** (*Castle Steps*), **chalkboard equations** (*Nobel Jar*, *Mpemba*), **floating price bubbles** (*Buffets*), or **pocket clock dials** (*Tire*).
4. **Complex & Lively Ricks-Clips World Gate (`preflight.py` Enforced):** New episodes (`>= 07_`) are automatically blocked unless they combine real multi-zone worlds (`<Town />` or `>=8` architectural blocks), `>=16` grounded furniture/prop/lamp/window elements (zero floating ungrounded shapes), `>=4` readable diegetic signs/cutaways, `>=2` lighting mood shifts, and **`>=3` living ambient background actors (`bg: true` pedestrians/patrons/moving traffic)** continuously animated across frames.

---

## 4. Lighting, Color Palette & Emotional Atmosphere ("Feel")

Measured across **16 of 19 reels**: top channels actively shift lighting & color temperature across story beats to steer viewer emotion:

1. **Cozy / Storybook-Satirical Base Lighting:** Crisp soft sunlight or warm overhead practicals (porch sconces, lantern flames, warm classroom sunbeams) + **clear contact shadows** under every foot and prop + subtle shoulder/head **rim lights** separating characters from colorful midtone walls.
2. **Color-Temperature Arcs (2–3 Distinct Moods Per 60s):**
   - **Daylight Warm / High-Saturation Setup:** Inviting teal/pink/gold/terracotta worlds (*Buffets* pink walls + checkerboard; *Mpemba* sunny schoolyard; *Locksmith* golden house siding).
   - **Cool Blue Night / Storm / Lab Tension Shift:** When danger, doubt, or experimentation hits, flip ambient temperature cool navy/teal (*Locksmith* pouring rain night porch; *Castle* midnight torchlight invasion; *Mpemba* cool moonlit lab freezer; *Nobel Jar* blue border night).
   - **Dawn / Amber Triumph Reveal:** Resolve back to rich warm sunrise/gold (*Samurai* orange sunrise bridge; *Elephant* sunset path with gold ingots; *Castle King* dawn realization).
3. **Clean Contrast Discipline:** Bold saturated props/badges (`#FFD84D` gold coins, red banners, glowing neon signs) against slightly muted midtone walls/floors — never washed-out white bloom walls.

---

## 5. Characters, Wardrobes, Body Acting & Facial Expressions

1. **Silhouette-First Dynamic Casting & Costumes:** Every role is cast dynamically per script via `roleLook(role, extra)` + `costume` overrides in `charparts.ts` (`founder`, `scientist`, `locksmith`, `chef`, `waiter`, `king`, `guard`, `monk`, `beggar`, `student`, plus custom colors/hats/aprons/glasses/scale). Use `hat: 'none'` cleanly on bareheaded characters; swap wardrobes only on clear time/role transitions.
2. **Script-Driven Full-Body Actions (`rig.tsx`):** Characters physically act every beat — `kneel`, `crouch`, `laugh` (double-over knee slap), `stomp`, `panic`, `shiver`, `push`, `pull`, `slump`, `tiredWalk`, `eureka`, `think`, `point`, `shrug`, `flex`. Never leave static talking heads standing vertically.
3. **Unmistakable Comic Expression Peaks & Dynamic Face Flush (`face` + `seq`):**
   - Confident / clever: **half-lid smug smirk** (`smug`).
   - Furious / embarrassed authority: **flushed purple or crimson puffed head** (`face: 'purple' | 'red'` passed directly or via `seq(..., [f, 'stomp', 'angry', 'purple'])` + `rage` `><` squeeze + clenched teeth).
   - Panicked / freezing / shocked: **sweat drops + `face: 'pale' | 'blush'` + `panic` / `shiver` / `worried`**.

---

## 6. Voice-Over Timing, Captions & Sound Design

1. **Delivery Cadence (Fast Inside Clauses, Spacious Between Reveals):**
   - Speak cleanly inside clauses (**240–265 active WPM**), keep sentences crisp (**8–13 words**), and preserve **18–26 intentional pauses (`0.26–0.45s`)** before surprise nouns, quotes, numbers, and perspective-flip reveals (*"...for ten seconds?"*, *"...Nobody was laughing anymore."*).
   - Never strip all silence down to `0` (`build_voice.py` must retain natural beat/reveal breaths while only trimming awkward stumbles).
2. **Captions & Diegetic Displays:**
   - Bold sans-serif, **70–75% vertical height**, **1–3 lowercase (or clean Title) words**, thick dark stroke/shadow, dynamic yellow/orange highlight on numbers & power words.
   - **Strict cut clamping:** `timeline.py` hard-breaks `CAPS` at every `[shotname]` beat start and punctuation boundary — **zero captions bleed across scene cuts**.
   - Layer selective in-world badges (`DAY 40`, `LEVEL 1–6`, `0:10`, `$50` receipts) synced to VO hits.
3. **BGM & SFX Balance:**
   - **Playful pizzicato strings / inquisitive acoustic plucks** during setup → swelling suspense or light percussion during escalation → brief **music duck or 0.3s mute drop** right on the twist punchline!
   - **20–32 Foley SFX hits/min** triggered from `sfx_map.json` by exact visual/noun events (lock click, rain ambiance, chisel strike, ceramic clink, chalk scratch, receipt snap, cash sting).

---

## 7. Clean Directional Camera Direction

1. **Pick Clear Spatial Continuity Over Random Orbiting:**
   - **Directional Dolly Tour** (*Buffets*, *Leaking Pots*): Glide smoothly down one logical spatial axis (`exterior → cashier → buffet stations`).
   - **Axis-Locked Rhythmic Cuts** (*Locksmith*, *Castles*, *Mpemba*): `2.1–2.8s` holds moving WS → MS → Macro Prop CU / Diagram → Reaction MS without crossing the 180° axis.
2. **Mandatory Angle Variety:** Include ≥1 **first-person / inside-object POV** (*freezer interior*, *overhead shaking tea bowl*, *tools on porch*), ≥1 **low-angle detail insert** (*boot on tall step*), and ≥1 **high/overhead spatial reveal** (*spiral stair top-down*, *fire line aerial*).
3. **No >0.25s Blur Whips:** Keep whip pans ≤2–4 frames (`0.07–0.13s`) and strictly motivated between zone hops.

---

## 8. Implemented Engine Safeguards (`v6_studio/code`) & Next Upgrades

* **Already Fixed & Compiled:**
  - `src/engine/tools/timeline.py` — `CAPS` strictly clamped on `[shotname]` boundaries and punctuation indices (`0` cross-beat leaks).
  - `src/engine/tools/audio_engine.py` — Reads per-episode `sfx_map.json` + fallback aliases and mixes real CC0 BGM at `-18 dB`.
  - `src/engine/tools/build_voice.py` — Warns loudly if `bed.wav` duration mismatches `voice.wav`.
* **Next One-Try Upgrades for Video #2:**
  1. Preserve `0.26–0.38s` beat/punchline pauses in `build_voice.py` (relaxing `+14%` relentless rate to `+4%..+8%`).
  2. Add pre-1080p checks to `run_v6.ps1` verifying `bed.wav` non-silence/duration, `CAPS` zero boundary leaks, and a **Frame `0` vs Frame `END-1` `loop_seam` side-by-side** alongside the review contact sheet.
  3. Enforce the **Story-First Script Gate** (no textbook topic names in 0–8s; explicit Paradox → Flip → Mirror → M5 Loop check) before generating audio or 3D code.

---

## 9. YPP Anti-Repetition Architecture & 4-Episode Rotation Plan

> YouTube's inauthentic/repetitious content policy rejects channels whose uploads feel like *"an interchangeable storyline template where characters are put into the same situation with the same outcome over and over."* Every episode must feel genuinely distinct in **premise, world, outcome, and sound**.

### Enforced Per-Episode Rotation Rule (`episode_meta.json` + `script_gate.py`)
### Adaptive Setup + Narration Matrix (Fixed Framework, Flexible Execution)
While **M1–M5 backbone** stays invariant (`0–4s paradox hook` → `tension/ridicule` → `perspective flip + in-world diagram` → `syntactic+visual M5 loop`), **both the physical setup and narrator persona adapt cleanly to the script** via `episode_meta.json` (`narration_style`, `camera_style`, `setting`, `palette_mood`, `voice`) so no two videos feel templated:

| Story Archetype | Best Beat Flow (Flexible Tags!) | `narration_style` (`build_voice.py`) | `camera_style` (`takes.ts`) |
|---|---|---|---|
| **`paradox_flip`** (*Locksmith*, *Submarine*, *\$90 Water*) | `[hook] -> [mockery] -> [escalate] -> [fakeout] -> [flip] -> [payoff]` | `story_dry` (dry ironic wit, slight `-2Hz` drop on `[payoff]`) | `axis_cuts` + 1 macro prop cutaway |
| **`spatial_walkthrough`** (*Buffets*, *Free Chips*) | `[hook] -> [zone1] -> [zone2] -> [zone3] -> [flip] -> [payoff]` | `you_insider` (brisk `+7%..+8%`, crisp punchline drops) | `continuous_tour` gliding zone-to-zone |
| **`historical_fable`** (*Seneca*, *Fan Li*, *Elephant*) | `[hook] -> [ridicule] -> [test] -> [crisis] -> [flip] -> [payoff]` | `fable_cinematic` (unhurried `+2%..+6%`, warm authority) | Wide marble/outdoor establishes + dramatic CU |
| **`irony_backfire`** (*Pickpocket*, *Chanakya/Saadi*) | `[hook] -> [trust] -> [count] -> [snap] -> [flip] -> [payoff]` | `conspiratorial_tense` (hushed `-2Hz..-3Hz` dread + sharp `[flip]`) | Tighter shadows, night/rain lighting + POV inserts |

No two consecutive episodes (`>= 07_`) may share the same `archetype`, `outcome`, `setting`, or `protagonist_look`, and 3-gram phrasing overlap across ALL episodes must stay `<= 0.12`:

| Slot | Archetype | Outcome Type | Setting & Lighting Arc | POV & Voice | Source Seed (`sources.json` / Outlier) |
|---|---|---|---|---|---|
| **`06` (Live)** | `paradox_flip` | `smart_win` | Modern office → dark studio → golden gym | `2nd_person` / `Andrew` | Value Equation (Hormozi) |
| **`07` (Next)** | `spatial_walkthrough` | `system_decoded` | Upscale cafe → rainy slump → cozy dinner | `2nd_person` / `Brian` | *Mental Accounting / Predictably Irrational* (\$90 Water / Decoy Menu) |
| **`08`** | `historical_fable` | `contrarian_payoff` | Roman marble villa → rough cot & bread → market hall | `3rd_person` / `Guy` | *Letters from a Stoic — Seneca* (Senator dressed like a beggar) |
| **`09`** | `irony_backfire` | `unexpected_backfire` | Quiet rainy porch / artisan shop → twilight crowd | `3rd_person` / `Andrew` | *Arthashastra / Panchatantra* or *Saadi* (clever shortcut backfires cleanly) |
| **`10`** | `paradox_flip` | `smart_win` | Summer street market → dusty storage → winter freeze | `3rd_person` / `Brian` | *Fan Li (Sima Qian)* (Buying winter coats in summer heat) |

### Audio Asset Rotation Requirement & 4-Pillar 30-Video Roadmap
- `assets/music/` currently holds only **1** track (`Kevin MacLeod - Hall of the Mountain King.mp3`). Download **3–4 more CC0 / YouTube Audio Library** tracks into `assets/music/` so `audio_engine.py` rotates music per episode cleanly and escalates dynamically (`0.11 -> 0.18` build, `0.025` 0.42s punchline duck).
- **30-Video Channel Pillar Mix (aligned with YT Studio strategy):**
  1. **Behavioral Economics Books (8–10 videos):** *Predictably Irrational*, *Psychology of Money*, *Thinking, Fast and Slow*, *Influence* (Anchoring menus, Sunk Cost, Loss Aversion, Decoy Pricing, Social Proof).
  2. **Everyday Consumer & Retail Tricks (8–10 videos):** Store layout studies, FTC alerts, supermarket endcaps, auto-renewal small print, shrinkflation, BNPL, loyalty expiration, dynamic surge pricing.
  3. **Cautionary Stories & "Shortcut" Traps (6–8 videos):** Fake free seminars / high-ticket upsells, MLMs disguised as mentorships, fake exclusivity drops, pump-and-dump / lottery traps.
  4. **Counterintuitive Wealth Rules (6–8 videos):** Looking rich vs being rich, Diderot Effect upgrade chain, Sam Vimes Boots Theory, lifestyle creep after a raise.

