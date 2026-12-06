---
videomd: 1
name: how-sharp-can-a-sword-get
description: 'Educational progression: ''How sharp can a sword get?'' → 6 levels of sharpness from kitchen knife to 3-nanometer tungsten edge. Each level: demo + metric + historical context. Classic Johnny Slacks str Made with (inferred): live action 93%, 3D render 7%'
source:
  file: How Sharp Can a Sword Get.mp4
  sha256: 753831facbfbced92503548a9b38acf7504c76f15f8e785e1ef3ea756da2f1fe
  duration: 60.9
  size: 1080x1920
  fps: 30.0
  aspect: '9:16'
shots: 13
lang: en
made_mix:
  live_action: 0.9278
  cg_3d: 0.0722
confidence: 0.618
readers:
- tools
- agent
open_questions: 7
generator:
  name: rea-video
  version: 0.1.0
---

# How Sharp Can a Sword Get.mp4

**Verdict** (inferred): Mixed production: live action 93% + 3D render 7%; overlays: styled text, text labels, subtitles, title (composited in code / an editor); real material used: live footage (56.5s); audio: voice + 24 sound effects; packaging: 4 subtitle lines, styled text ×1, text labels ×62, 16 sound effects land on text / sticker pops
**What it says**: Educational progression: 'How sharp can a sword get?' → 6 levels of sharpness from kitchen knife to 3-nanometer tungsten edge. Each level: demo + metric + historical context. Classic Johnny Slacks str
**Narrative**: #01 grab attention → #02 set the scene → #03 add information → #04 show evidence → #05-06 add information → #07 show evidence → #08 turn → #09 Mind-blowing met… → #10 Ultimate level: … → #11 Dramatic camera … → #12-13 deliver the conclusion
**Made with** (inferred, by duration): live action 93%, 3D render 7%
**Remake**: 1 3D render shot → 1 generation unit, 1 MiniMax H3 / H3 Max call; live action 12 shots → 5 scenes, 8 camera setups
**Real material to collect**: 12 shots (93% of the duration), list in `video/remake.md`

## Next steps

- Remake: Capsule Cinema does the generation, assembly and checks. `rea-video remake <this dir>` hands over to it, does what can be done automatically and keeps the original elsewhere; `remake/status.md` says per shot what is left. Add incoming clips to `remake/mine.json` and run it again
- AI shots: prompts are in the generation units of `video/remake.md`; for automatic generation use Capsule Cinema: `scripts/remake_reference.py prepare <this dir>`, then `run <jobs.json> --dry-run` (paid: ask the user first)

## Open questions

- Shot #3 (9.4–15.4s): live action at only 54% confidence, runner-up code / template render
- Shot #7 (26.7–33.9s): live action at only 59% confidence, runner-up code / template render
- Shot #8 (33.9–40.8s): live action at only 54% confidence, runner-up code / template render
- Shot #9 (40.8–45.2s): Tools say 3D render, the image review says live action; on the AI / live-action axis the fusion follows the tools (eval-calibrated): check…
- Shot #10 (45.2–49.3s): live action at only 54% confidence, runner-up code / template render
- Shot #11 (49.3–53.6s): live action at only 58% confidence, runner-up code / template render
- No AI listened to the soundtrack (the review covered the picture only): real voice versus TTS is inferred from the waveform; the effects were found on the separ…

## Map

Read this page first; for detail, open only the file you need. Each line is `path | ~tokens | what is in it · when to read it`; paths are relative to this directory.

```videomd-map
video/timeline.md | 1283 | Timeline: one line per shot · what a stretch says, which shots need review, how a shot was made
video/content.md | 370 | Content and structure · what it says, the narrative line, structure, the script
video/cast.md | 87 | Cast, scenes and props · reference images for characters, first-frame prompts
video/sound.md | 495 | Sound · voice, music, sound effects, beats and sources
video/rhythm.md | 345 | Rhythm and key frames · when cuts and transitions happen, shot lengths, the change curve, key frames of each shot
video/look.md | 940 | Camera, lighting and editing · for filmed shots: framing, camera, lighting, kit
video/packaging.md | 2452 | Packaging · subtitles, styled text, stickers, picture-in-picture: timing and style
video/remake.md | 1847 | Remake plan · generation units, shoots, code builds, real material to collect, acting and emotion
video/shots/*.md | 576 | Per-shot detail, tokens per file on average · checking one shot: what is seen, the inference and its basis, prompts, frames
breakdown.json | 99976 | Full raw data · for programs; a model rarely needs it
shots/ | - | contact sheet, first and last frame of each shot · checking by eye
storyboard.jpg | - | storyboard of the whole video · the whole video at a glance
stems/ | - | voice, music and effects stems · listening, remaking the sound
sfx/ | - | a clip of each sound effect · finding matching effects
packaging/ | - | subtitle files, packaging timeline, sticker frames · remaking subtitles and packaging
audio.png | - | waveform and beat chart · seeing the rhythm
```

## How to read

- One shot per line: `#<n> start-end (s) | key value | …`. A key ending in `~` is the tools' inference; keys without it are visible on screen or measured directly.
- `story` job in the story and the point · `seen` what is on screen · `act` acting (emotion, strength, face) · `camera` camera move · `overlay` overlays · `made~` how it was made (inferred) · `material~` where the material came from (inferred) · `remake` remake route · `flag` needs a second look
- Full detail for a shot is in `video/shots/<n>.md` (e.g. `video/shots/07.md`).
- What is “seen” can be checked against the frames; what is “inferred” is the tools' and image readers' judgement, with the basis in each shot file. When they disagree, trust the frames.
