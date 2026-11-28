---
name: harvey-bill
description: Write, vary, and lint Pocket Rules YouTube Shorts scripts where Bill (an animated $100-bill stick-character) behaves as Harvey Specter in every line, cut, and gesture. Use whenever the user asks for a Pocket Rules script, hook, title, episode idea, shot list, sub-shot table, or anything starring Bill, even if they don't say "Harvey". Also use to check a finished script against the anti-template lint before it is rendered.
---

# Harvey-Bill: Character and Script Skill

Bill IS Harvey Specter: tailored, unshakeable, dry, always ten steps ahead. He is not a mascot doing a skit. Every second is in character: the words, the cut, the hand, the eyebrow.

Companion files (read as needed):
- `voice.md`: the voice bible (cadence, tics, banned words, openings, cliff-break, loops)
- `shot-spec.md`: the six shot modes and the beat/sub-shot JSON schema
- `engine-delta.md`: what `director.js` / `kit.js` / `emotions.js` must change
- `flagship-01.md`: the first script written with this skill (reference example)

Note: Harvey's traits are used as a character style. Never copy or paraphrase actual dialogue from the show.

## Why this skill exists
Seven rendered Shorts were pulled before publication because they read as mass-produced templates (YouTube "inauthentic content" risk): one static frame per sentence, Bill frozen low in frame, floating sticker-in-circle icons, lecture-style narration, identical "BUT WAIT" banners. Retention data says the 0-3s hook already works; the leak is at 4.6s-6.1s. This skill fixes both: character-driven voice and a shot language that never repeats mechanically.

## The 15 / 85 rule
- **15% constant brand DNA:** Bill, cream paper + bold ink world, foley SFX, bold captions, Harvey voice.
- **85% bespoke per episode:** structure, length tier, hook formula, ending style, shot order, props, setting, camera moves.

## Workflow (do these in order, every script)
1. **Pick the trap.** A daily behavior people notice happening to themselves and still fall for. Needs a concrete number ($14.99, $47, 3 more dollars). No number, no script.
2. **Read the last 3 shipped Shorts** (ask the user, or read the repo's `data/` log). Record their five axes (below).
3. **Choose the five axes** so the new Short differs from each of the last 3 on at least 3 of the 5:
   | Axis | Options |
   |---|---|
   | Structure | Paradox (20-26s) / Takedown (28-36s) / Autopsy (replay the moment in slow motion) / Two-Door (two choices, same trap) / Cross-Exam (Bill questions the viewer) |
   | Duration tier | A: 20-26s / B: 28-36s |
   | Hook formula | Verdict / Number-first / Accusation / Reverse-ask / Cold-open object |
   | Ending style | Loop-question / Verdict-and-walk / Price-tag / Silent smirk / Reverse of the hook |
   | Opening shot mode | any of the six modes, never the same as the last Short |
4. **Write the spoken script** per `voice.md` (4-11 words per sentence, banned list, 1st/2nd person).
5. **Write the 3-word on-screen hook** that is different from the spoken words.
6. **Build the sub-shot table** per `shot-spec.md`: every sub-shot 1.5-2.2s with camera, Bill state, hand action, setting.
7. **Run the lint** below. Fix, re-run. Only a passing script goes to render.
8. **Package:** title (40 chars or less, no hashtags, one concrete number), loop check, SFX cue list.

## Hook formulas (spoken, 0-2s)
- **Verdict:** a flat judgment on the viewer's behavior ("Seven days free. Cute.")
- **Number-first:** the money figure leads ("Fourteen ninety-nine. You'll never notice.")
- **Accusation:** names the viewer's ego ("You think you're the exception.")
- **Reverse-ask:** Bill declines to explain, so the viewer leans in ("I won't tell you the trick. Watch your hands.")
- **Cold-open object:** starts on a prop and a single line ("That's a free trial. Watch what it costs.")

## Ending styles
- **Loop-question:** last line is a question the first line answers (seamless loop).
- **Verdict-and-walk:** one lethal line, Bill straightens his tie, leaves frame.
- **Price-tag:** the final frame is the real cost as a number stamped in ink.
- **Silent smirk:** no last line; 1.2s macro smirk, then cut to loop.
- **Reverse of the hook:** the closing line flips the opening claim.

## Anti-template lint (a script must pass ALL before rendering)
**Language**
- [ ] Every sentence is 4-11 words. Up to 3 short punches (1-3 words) are allowed per script, never back to back.
- [ ] Zero banned phrases/structures from `voice.md` (run the regex list).
- [ ] No sentence starts with "Psychologists", "Economists", "Studies show", "Experts".
- [ ] No lecture-voice: at least 60% of sentences use "you/your" or Bill's own "I".
- [ ] Bill makes at least one first-person move (a refusal, a bet, a dismissal).
- [ ] Spoken hook and on-screen 3-word hook share no words.

**Structure**
- [ ] Axes differ from each of the last 3 Shorts on at least 3 of 5.
- [ ] No fixed "Beat 7 banner" and no recycled closing line from any previous Short.
- [ ] Loop works: last line flows into first line out loud (read it twice back to back).

**Visual**
- [ ] No sub-shot over 2.2s. One "punch shot" of 1.0-1.2s is allowed per Short.
- [ ] No two consecutive sub-shots share the same mode.
- [ ] 20-26s Shorts use at least 4 of the 6 modes; 28-36s Shorts use all 6.
- [ ] A hard cut or camera move lands between 4.4s and 4.8s (the cliff-break).
- [ ] Neutral face is at most 20% of total screen time.
- [ ] Bill is NOT standing small at the bottom of frame for more than one sub-shot.
- [ ] Every sub-shot names a hand action or states "hands off" on purpose.
- [ ] Zero floating-icon-in-circle shots. Scenes are visible (no heavy blur).
- [ ] The same prop is not the hero of two Shorts in a row.

**Packaging**
- [ ] Title is 40 chars or less, no hashtags, contains one number.
- [ ] Duration is inside the chosen tier.
