# Pocket Rules — Read-Only Pipeline Audit (`audit/pipeline_report.md`)
> **Date:** 2026-11-26 IST | **Mode:** Read-only (no pipeline code modified)

---

## 1. Fixed vs. Varied Elements (Templated Risk Audit)

| Axis | Current State | File / Line | Risk Level |
|---|---|---|---|
| **Script Structure** | Strictly 10-beat `BEAT_ORDER` (`climax_hook` → `punchline_loop`) | `pipeline/gate/script_gate.py:19-22` | **HIGH** — every video shares identical beat cadence |
| **Opening Hook Visual** | Identical white tilted slab + 2-line serif (`bar: P.kraft`) + Bill at `hx`, prop at `zx` | `src/core/director.js:313-323` | **HIGH** — every Frame 0 looks nearly identical |
| **Background Shapes** | Cycles 6-item `SHAPES = ['disc', 'arch', 'disc', 'slab', 'arch', 'disc']` by `(i*5 + j*3 + seed)` | `src/core/director.js:170, 277` | **MEDIUM** — deterministic, no shuffle bag |
| **Color Themes** | Cycles 4 `THEMES` (`teal`, `kraft`, `tealLight`, `green`) by `(i + seed) % 4` | `src/core/director.js:169, 276` | **LOW** — brand palette (keep fixed) |
| **Bill Placement & Side** | Alternates `side = L / R` strictly every beat (`i % 2 === 0`) | `src/core/director.js:278-280` | **HIGH** — ping-pong L/R/L/R pattern every video |
| **Camera Punch & Zoom** | Fixed `punch = 1 + 0.13*(1-eo(lt/0.32))` and `zoom = 0.1` (hook) or `0.06` (all others) | `src/main.js:20-21`, `director.js:289` | **MEDIUM** — identical zoom curve on every shot |
| **SFX Transitions** | Fixed array `['inhale', 'whoosh', 'zip', 'slide', ...]` by `i % 8` | `src/core/director.js:210-211` | **LOW** |
| **Captions** | Style B (`Archivo Black`, `y=1400`, `size=132`, tilted kraft/red chips) | `src/core/captions.js:9-11` | **FIXED BRAND** (keep) |
| **Outro Line / Visual** | Fixed `FOLLOW FOR THE NEXT RULE` pill + arrow + badge | `src/core/director.js:324-330`, `style.lock.json:132` | **MEDIUM** — identical outro visual every video |
| **Voice & Speed** | Locked `en-US-AndrewNeural` at `speed: 1.0`, `lead: 0.02`, `outro: 0.02`, `gap: 0.14` | `style.lock.json:16-21` | **MEDIUM** — zero micro-variation (`±3%` speed) |

---

## 2. Repeated / Templated Phrases & Guard Gaps
- **Outro CTA:** Single static string (`"FOLLOW FOR THE NEXT RULE"` in `style.lock.json:132`, `director.js:329`).
- **Twist Tape:** Hardcoded `"BUT WAIT…"` on every `kind === 'twist'` shot (`director.js:338`).
- **Financial Advice Guard:** `script_gate.py` checks `banned_openers` (`"You should"`) and `banned_regional_terms`, **not** standalone advice words (`buy`, `invest`, `sell`).
- **Source Escape Hatch:** `script_gate.py:111` allows bypassing `data/sources.json` if `research_citation` is set.

---

## 3. Known Technical Issues Observed (Read-Only)
1. **Legacy `dollarStickman` / `line()`:** `dollarStickman` is defined in `src/core/props.js:17` calling `line()` (`src/core/lib.js:35`). Active `kit.js` uses `man()` with PNG pose sprites instead.
2. **Word Timing / Whisper:** Active primary (`manual_run/build_timing_v2.py`) uses Edge-TTS VTT boundaries; offline fallback (`build_timing_kokoro.py`) uses WAV RMS-valley heuristics rather than Whisper word timestamps.
3. **No Variation Log:** `data/variation_log.json` does not exist yet; no shuffle-bag state persists across episodes.

---

## 4. Recommended Next Step (Phase 2)
Implement **Variation Spec v1** (`pipeline/variation.py` + `data/variation_log.json` + advice guard in `script_gate.py` + `director.js` layout/zoom/pacing/noise hooks) **without** modifying `style.lock.json` (`v1.3.0`) or `voice`. Wait for Rosh go-ahead.
