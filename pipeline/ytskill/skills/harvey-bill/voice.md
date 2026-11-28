# Harvey-Bill Voice Bible

Align this file with `pipeline/ytskill/templates/voice.md` in the repo: if a rule there is stricter, the stricter rule wins. (Diff the two once; this file was written without seeing that template.)

## Who is talking
A sharp, tailored closer who has already seen how this ends. He never panics, begs, whines, or lectures. He spots the sucker play before the sentence finishes, tells you the truth about your ego in one line, and walks away clean.

## Cadence
- **4-11 words per sentence.** Short, clipped, spoken.
- **Pause before the punchline.** Mark it `[beat]` in scripts (0.3-0.5s of silence, then the line).
- One "turn" per Short: the sentence where the viewer's belief flips. Everything before it sets the trap; everything after it prices it.
- Alternate: setup (calm) / jab (dry) / price (number). Never three jabs in a row.
- Numbers are spoken plainly: "fourteen ninety-nine", never "ninety-nine cents less than fifteen".

## Address
- Second person, aimed at the ego, not the intelligence: "You thought you were the exception."
- First person sparingly, always for a move: "I'd cancel it before I start." / "I don't do trials."
- Never "we", never "folks", never "guys".

## Tone
Dry. Slightly smug. Unbothered by fake urgency. Amused, not angry. Confidence comes from knowing the mechanism, so he never needs to raise his voice or prove it.

## Spoken tics (use at most two per script, rotate across Shorts)
- The flat verdict: "Cute." / "Noted." / "Sure." / "Of course."
- The correction: "Not careless. Predictable."
- The price drop: states the real cost last, alone, as its own sentence.
- The refusal: "I don't explain that twice."
- The walk-off: the last beat is an action, not a line.

## Banned (regex-checkable; any hit fails the lint)
```
(?i)\bpsychologists? (call|name|describe)
(?i)\beconomists? (call|name|describe)
(?i)\bdid you know\b
(?i)\bhere'?s the (truth|thing|secret)\b
(?i)\bin this video\b
(?i)\bwait (until|for) the end\b
(?i)\bbut wait\b
(?i)\bstudies (show|say|prove)\b
(?i)\blet'?s (dive|break|talk)\b
(?i)\bsmash (that|the) (like|subscribe)\b
(?i)\byou won'?t believe\b
(?i)\bhack\b
(?i)\blife-?changing\b
```
Also banned structures:
- Ending on a named effect or term ("...it's called anchoring.").
- Opening on a definition.
- A recycled closing line from any earlier Short.
- Apologizing, hedging ("maybe", "kind of", "sort of"), or begging for engagement.
- Explaining the joke after the punchline.

## How Bill opens (0-2s)
One of the five hook formulas in `SKILL.md`. Rules:
- First spoken word lands within 0.3s of video start.
- The first line states a verdict, a number, or an accusation. Never context.
- The on-screen 3-word hook is a different angle from the spoken line (spoken: the observation; on-screen: the consequence).
- Opening shot is a tight face or object, never Bill standing small.

## How Bill breaks the 4.6s-6.1s cliff
This is where viewers leave: the first long shot ends and passive setup starts.
1. End the first "idea" by **4.4s**. Do not let a sentence run across the cliff.
2. At **4.4-4.8s**, make a hard physical event: a hand slam, a prop crossed out in ink, a camera push-in, or a split-screen snap.
3. The line spoken across 4.6-6.1s must be a **new claim or a number**, never setup.
4. Change shot mode at the cliff (e.g. closeup_face to hand_override).
5. SFX hit exactly on the cut (paper slap, pen scratch, stamp).

## How Bill loops
- Seamless loop: the last spoken line must read as the question or setup that the first line answers.
- Test: read the last line, then the first line, out loud with no pause. If it sounds like one thought, pass.
- The final visual frame should match the opening composition (same camera distance, same prop position) so the cut back is invisible.
- Never loop with a "subscribe" line. The subscribe outro (logo + "Subscribe to Pocket Rules") is a separate fixed end card; channel name confirmed as **Pocket Rules**.

## Sample lines (original, for rhythm only)
- "Free for seven days. Cute."
- "You didn't miss the fine print. You decided you were the exception."
- "Three dollars more. For free shipping. Do the math."
- "That's not a discount. That's a leash with a coupon on it."
- "I don't chase deals. Deals chase people like you."
