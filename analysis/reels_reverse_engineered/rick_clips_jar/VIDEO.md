---
videomd: 1
name: the-ancient-jar-that-warned-an-empire-1
description: 'Historical anecdote: Emperor laughs at ''dragon jar'' prophecy, weeks later the jar''s frog mouth releases 8 dragons simultaneously, causing panic and evacuation. Classic Ricks Clips structure: hook → ab Made with (inferred): code / template render 100%'
source:
  file: The Ancient Jar That Warned an Empire (1).mp4
  sha256: 2c63ac4883b3c88f28c0742a326ef9eb5889120e6b87736486ed3cb8eceb87ef
  duration: 64.833
  size: 1080x1920
  fps: 30.0
  aspect: '9:16'
shots: 21
lang: en
made_mix:
  code_render: 1.0
confidence: 0.747
readers:
- tools
- agent
open_questions: 3
generator:
  name: rea-video
  version: 0.1.0
---

# The Ancient Jar That Warned an Empire (1).mp4

**Verdict** (inferred): Mixed production: code / template render 100%; overlays: animated sticker / GIF (composited in code / an editor); audio: voice + music 139.7BPM (to confirm, leaning stock library music) + 25 sound effects; packaging: stickers / GIFs ×1
**What it says**: Historical anecdote: Emperor laughs at 'dragon jar' prophecy, weeks later the jar's frog mouth releases 8 dragons simultaneously, causing panic and evacuation. Classic Ricks Clips structure: hook → ab
**Narrative**: #01 grab attention → #02 set the scene → #03-04 add information → #05 set the scene → #06 add information → #07 set the mood → #08 add information → #09 turn → #10 Emperor's panic … → #11 City evacuation … → #12 Guards fleeing t… → #13 Entire city flee… → #14-21 deliver the conclusion
**Made with** (inferred, by duration): code / template render 100%
**Remake**: code render / screen capture 21 shots → 1 code project

## Next steps

- Remake: Capsule Cinema does the generation, assembly and checks. `rea-video remake <this dir>` hands over to it, does what can be done automatically and keeps the original elsewhere; `remake/status.md` says per shot what is left. Add incoming clips to `remake/mine.json` and run it again
- Code-rendered shots are best rebuilt in code by a strong coding model (such as Claude Opus 5.5 or later, or the Gemini 4 series), optionally on HyperFrames or Remotion, from the rhythm and key frames in `video/rhythm.md`; `rea-video code-remake <this dir>` only makes a quick draft for particles / data-visualisation pictures

## Open questions

- Shot #7 (13.5–17.8s): photo / image: real material or generated, to confirm
- No AI listened to the soundtrack (the review covered the picture only): real voice versus TTS is inferred from the waveform; the effects were found on the separ…
- music source to confirm: most likely stock library music (60%); how to check is under “Sound”

## Map

Read this page first; for detail, open only the file you need. Each line is `path | ~tokens | what is in it · when to read it`; paths are relative to this directory.

```videomd-map
video/timeline.md | 1849 | Timeline: one line per shot · what a stretch says, which shots need review, how a shot was made
video/content.md | 496 | Content and structure · what it says, the narrative line, structure, the script
video/cast.md | 87 | Cast, scenes and props · reference images for characters, first-frame prompts
video/sound.md | 774 | Sound · voice, music, sound effects, beats and sources
video/rhythm.md | 597 | Rhythm and key frames · when cuts and transitions happen, shot lengths, the change curve, key frames of each shot
video/packaging.md | 165 | Packaging · subtitles, styled text, stickers, picture-in-picture: timing and style
video/remake.md | 3251 | Remake plan · generation units, shoots, code builds, real material to collect, acting and emotion
video/shots/*.md | 500 | Per-shot detail, tokens per file on average · checking one shot: what is seen, the inference and its basis, prompts, frames
breakdown.json | 103598 | Full raw data · for programs; a model rarely needs it
shots/ | - | contact sheet, first and last frame of each shot · checking by eye
storyboard.jpg | - | storyboard of the whole video · the whole video at a glance
stems/ | - | voice, music and effects stems · listening, remaking the sound
sfx/ | - | a clip of each sound effect · finding matching effects
packaging/ | - | subtitle files, packaging timeline, sticker frames · remaking subtitles and packaging
frames/ | - | picture scenes: full-size frames, the drawn layer cut out and sampled, measurements · remaking rendered pictures
audio.png | - | waveform and beat chart · seeing the rhythm
```

## How to read

- One shot per line: `#<n> start-end (s) | key value | …`. A key ending in `~` is the tools' inference; keys without it are visible on screen or measured directly.
- `story` job in the story and the point · `seen` what is on screen · `act` acting (emotion, strength, face) · `camera` camera move · `overlay` overlays · `made~` how it was made (inferred) · `material~` where the material came from (inferred) · `remake` remake route · `flag` needs a second look
- Full detail for a shot is in `video/shots/<n>.md` (e.g. `video/shots/07.md`).
- What is “seen” can be checked against the frames; what is “inferred” is the tools' and image readers' judgement, with the basis in each shot file. When they disagree, trust the frames.
