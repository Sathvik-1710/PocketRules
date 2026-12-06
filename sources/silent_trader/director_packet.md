# Director Compilation Packet: `silent_trader`

## Active Taste Bible
# Pocket Rules v2.0 — Master Taste Bible (Segment Zero + Shot-Director Standard)

## 1. The 6-Part Experience-First Micro-Movie Formula (150-230 words, 50-69s, >=9 beats)
1. **[hook] (0-3s, <=18 words):** Absurd physical action or impossible dilemma. Zero history/trivia openers.
2. **Immediate Stakes + Spoken Dialogue (3-12s):** Why the hero looks foolish/trapped + 1 sharp rival/mentor quote.
3. **Rule-of-Three Escalation (12-38s):** Three rising visual stages (never static talking). Beat 2 MUST twist by 5.0s.
4. **1-Sentence Physical Relatability Mirror:** Connects the concept to an everyday bodily sensation.
5. **Sensory Climax + Twist Reveal:** Physical prop transformation (`ActionProps.tsx` + custom meshes).
6. **2-Line Mic-Drop Callback (Last 3s):** Ironic or callback punchline. Zero lecturing, zero CTAs, zero financial advice.

## 2. Rich Storybook 3D Worlds (`setBuilder.tsx` + `materials.ts`)
- Every episode builds its own bespoke `SolidDef[]` world using procedural `MatKind`: `brick | wood | marble | brass | velvet | stone | plaster | slate`.
- Choose 1 sky/lighting preset from `SKIES`: `golden_hour | candle_vault | wall_street_dusk | auction_warm | overcast_tension | midnight_bunker`.
- Layer trim moldings (`trimColor`), matte signage (`label`), warm light pools, and foreground depth props. Bloom-safe matte colors ONLY (never `#ffffff`/`#fbf5e4`).
- Always `-Look lite`. Valid 13 `LOOKS`: goldman, woman, man, grandma, youngman, youngwoman, shopper, shopper2, kid, magee, preacher, rancher, cop. Valid 13 `ActName`: idle, walk, talk, push, point, cross, flex, shrug, slump, bounce, cheer, tired, tiredWalk. Ban `shock, rage, grin`. `PersonP` has NO `ry`.

## 3. Director Camera & Mute-Test Critic Rules
- Every camera move defines: start frame -> end frame -> what stays fixed (`<=2.2s` visual cadence).
- Never run 1080p before `pipeline.ps1` produces `gates hard=0` + 15s GPU 5x2 Contact Sheet AND passes the Mute-Test Critic (clear story on mute, UI safe zones clear, zero clipping/bloom).

## Weekend Analytics Learnings (`data/learnings.json`)
```json
[
  {
    "hypothesis": "Testing hook_type='bold claim' outperforms 'mini story' on median views (321 vs 42).",
    "evidence": "hook_type 'bold claim' (n=1, median_views=321) vs 'mini story' (n=1, median_views=42).",
    "n": 5,
    "confidence": "low",
    "proposed_change": "One-variable test: prioritize hook_type='bold claim' in next batch (Rosh approves in SYNC.md).",
    "status": "proposed"
  }
]

```

## Raw Source Material (`silent_trader.md`)
# Source: Asymmetric Leverage & Patient Capital (Buffett / Naval / Wall Street Floor Discipline)
Core principle: Activity is not leverage. On volatile trading floors, high-frequency noise burns capital on fake signals, while patient capital waits for forced-liquidation mispricing and captures asymmetric upside in a single decisive move.
