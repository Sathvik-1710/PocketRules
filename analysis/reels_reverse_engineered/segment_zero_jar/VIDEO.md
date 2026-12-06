---
videomd: 1
name: the-jar-that-hid-two-nobel-prizes
description: '“The Jar That Hid Two Nobel Prizes”. Made with (inferred): 3D render 75%, AI-generated video 20% (to confirm), code / template render 5%'
source:
  file: The Jar That Hid Two Nobel Prizes.mp4
  sha256: 889ad7fb37d6ca68664e8fa573c129985dc270964c039dfd8c6497076bdc39bf
  duration: 60.133
  size: 1080x1920
  fps: 30.0
  aspect: '9:16'
shots: 36
lang: en
made_mix:
  cg_3d: 0.7533
  ai_video: 0.199
  code_render: 0.0477
confidence: 0.457
readers:
- tools
open_questions: 34
generator:
  name: rea-video
  version: 0.1.0
---

# The Jar That Hid Two Nobel Prizes.mp4

**Verdict** (inferred): Mixed production: 3D render 75% + AI-generated video 20% + code / template render 5%; overlays: animated sticker / GIF, styled text, text labels, static graphics, subtitles (composited in code / an editor); audio: voice + 21 sound effects; packaging: 5 subtitle lines, styled text ×4, text labels ×144, stickers / GIFs ×2, 15 sound effects land on text / sticker pops
**Made with** (inferred, by duration): 3D render 75%, AI-generated video 20% (to confirm), code / template render 5%
**Remake**: 27 3D render shots + 7 AI video shots → 9 generation units, 9 MiniMax H3 / H3 Max calls; code render / screen capture 2 shots → 1 code project (2 parts)

## Next steps

- No VLM ran: if you can see images, review first: `rea-video review <this dir>` → fill `review_answers.json` → `rea-video apply-review <this dir>`
- Remake: Capsule Cinema does the generation, assembly and checks. `rea-video remake <this dir>` hands over to it, does what can be done automatically and keeps the original elsewhere; `remake/status.md` says per shot what is left. Add incoming clips to `remake/mine.json` and run it again
- Code-rendered shots are best rebuilt in code by a strong coding model (such as Claude Opus 5.5 or later, or the Gemini 4 series), optionally on HyperFrames or Remotion, from the rhythm and key frames in `video/rhythm.md`; `rea-video code-remake <this dir>` only makes a quick draft for particles / data-visualisation pictures
- AI shots: prompts are in the generation units of `video/remake.md`; for automatic generation use Capsule Cinema: `scripts/remake_reference.py prepare <this dir>`, then `run <jobs.json> --dry-run` (paid: ask the user first)

## Open questions

- The VLM did not run (No VLM; live action / AI / 3D are told apart from pixel statistics only, so confidence is limited. An agent that can see images: run rea-vi…
- Shot #1 (0.0–1.7s): 3D render at only 49% confidence, runner-up code / template render
- Shot #3 (3.0–3.7s): 3D render at only 51% confidence, runner-up code / template render
- Shot #4 (3.7–5.7s): 3D render at only 51% confidence, runner-up code / template render
- Shot #5 (5.7–7.4s): 3D render at only 46% confidence, runner-up AI-generated video
- Shot #6 (7.4–8.2s): 3D render at only 42% confidence, runner-up code / template render
- Shot #7 (8.2–10.1s): 3D render at only 56% confidence, runner-up code / template render
- Shot #8 (10.1–11.7s): code / template render at only 50% confidence, runner-up 3D render
- 26 more, see the `flag` lines in `video/timeline.md`

## Map

Read this page first; for detail, open only the file you need. Each line is `path | ~tokens | what is in it · when to read it`; paths are relative to this directory.

```videomd-map
video/timeline.md | 2150 | Timeline: one line per shot · what a stretch says, which shots need review, how a shot was made
video/content.md | 87 | Content and structure · what it says, the narrative line, structure, the script
video/cast.md | 56 | Cast, scenes and props · reference images for characters, first-frame prompts
video/sound.md | 624 | Sound · voice, music, sound effects, beats and sources
video/rhythm.md | 1341 | Rhythm and key frames · when cuts and transitions happen, shot lengths, the change curve, key frames of each shot
video/packaging.md | 4310 | Packaging · subtitles, styled text, stickers, picture-in-picture: timing and style
video/remake.md | 7822 | Remake plan · generation units, shoots, code builds, real material to collect, acting and emotion
video/shots/*.md | 491 | Per-shot detail, tokens per file on average · checking one shot: what is seen, the inference and its basis, prompts, frames
breakdown.json | 158584 | Full raw data · for programs; a model rarely needs it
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
