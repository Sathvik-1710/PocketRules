---
videomd: 1
name: the-driver-who-wiped-chalk-off-his-own-tire
description: '“The Driver Who Wiped Chalk Off His Own Tire”. Made with (inferred): 3D render 45%, AI-generated video 41% (to confirm), still image + pan/zoom 11%, live action 2% (to confirm), code / template render 1%'
source:
  file: The Driver Who Wiped Chalk Off His Own Tire.mp4
  sha256: 4f72847f41f0fea51a7411f0d4733c4765b91423d1ae04632bd8c62ca2b5117a
  duration: 64.5
  size: 1080x1920
  fps: 30.0
  aspect: '9:16'
shots: 36
lang: en
made_mix:
  cg_3d: 0.4486
  ai_video: 0.4083
  still_motion: 0.1096
  live_action: 0.0243
  code_render: 0.0093
confidence: 0.486
readers:
- tools
open_questions: 35
generator:
  name: rea-video
  version: 0.1.0
---

# The Driver Who Wiped Chalk Off His Own Tire.mp4

**Verdict** (inferred): Mixed production: 3D render 45% + AI-generated video 41% + still image + pan/zoom 11% + live action 2% + code / template render 1% (41% of the duration is live action or AI, to confirm: the platform transcode erased the noise evidence, needs a VLM pass or an agent review of the frames); overlays: animated sticker / GIF, styled text, text labels, static graphics, subtitles, title (composited in code / an editor); real material used: live footage (whether it is filmed at all, and own footage or a film / drama clip, confirm by looking) (1.6s); audio: voice + 29 sound effects; packaging: 12 subtitle lines, styled text ×4, text labels ×204, stickers / GIFs ×5, 25 sound effects land on text / sticker pops
**Made with** (inferred, by duration): 3D render 45%, AI-generated video 41% (to confirm), still image + pan/zoom 11%, live action 2% (to confirm), code / template render 1%
**Remake**: 10 AI video shots + 19 3D render shots → 8 generation units, 8 MiniMax H3 / H3 Max calls; live action 1 shot → 1 scene, 1 camera setup; code render / screen capture 1 shot → 1 code project; still-image move / static frame 5 shots → rebuilt locally
**Real material to collect**: 1 shots (2% of the duration), list in `video/remake.md`

## Next steps

- No VLM ran: if you can see images, review first: `rea-video review <this dir>` → fill `review_answers.json` → `rea-video apply-review <this dir>`
- Remake: Capsule Cinema does the generation, assembly and checks. `rea-video remake <this dir>` hands over to it, does what can be done automatically and keeps the original elsewhere; `remake/status.md` says per shot what is left. Add incoming clips to `remake/mine.json` and run it again
- Code-rendered shots are best rebuilt in code by a strong coding model (such as Claude Opus 5.5 or later, or the Gemini 4 series), optionally on HyperFrames or Remotion, from the rhythm and key frames in `video/rhythm.md`; `rea-video code-remake <this dir>` only makes a quick draft for particles / data-visualisation pictures
- AI shots: prompts are in the generation units of `video/remake.md`; for automatic generation use Capsule Cinema: `scripts/remake_reference.py prepare <this dir>`, then `run <jobs.json> --dry-run` (paid: ask the user first)

## Open questions

- The VLM did not run (No VLM; live action / AI / 3D are told apart from pixel statistics only, so confidence is limited. An agent that can see images: run rea-vi…
- Shot #1 (0.0–2.0s): Live action / stop motion or AI, to confirm: no AIGC label; 24fps-source marks appear in AI video, stop motion and cinema-camera footage ali…
- Shot #2 (2.0–2.8s): 3D render at only 49% confidence, runner-up code / template render
- Shot #3 (2.8–4.6s): 3D render at only 50% confidence, runner-up code / template render
- Shot #4 (4.6–6.9s): 3D render at only 43% confidence, runner-up AI-generated video
- Shot #5 (6.9–8.4s): Live action or AI, to confirm by an image model: no VLM or image-reading agent has looked at the frames yet, and frame rate, noise and devic…
- Shot #6 (8.4–9.3s): Live action / stop motion or AI, to confirm: no AIGC label; 24fps-source marks appear in AI video, stop motion and cinema-camera footage ali…
- Shot #7 (9.3–10.4s): 3D render at only 40% confidence, runner-up AI-generated video
- 27 more, see the `flag` lines in `video/timeline.md`

## Map

Read this page first; for detail, open only the file you need. Each line is `path | ~tokens | what is in it · when to read it`; paths are relative to this directory.

```videomd-map
video/timeline.md | 2173 | Timeline: one line per shot · what a stretch says, which shots need review, how a shot was made
video/content.md | 87 | Content and structure · what it says, the narrative line, structure, the script
video/cast.md | 56 | Cast, scenes and props · reference images for characters, first-frame prompts
video/sound.md | 634 | Sound · voice, music, sound effects, beats and sources
video/rhythm.md | 1380 | Rhythm and key frames · when cuts and transitions happen, shot lengths, the change curve, key frames of each shot
video/look.md | 727 | Camera, lighting and editing · for filmed shots: framing, camera, lighting, kit
video/packaging.md | 4627 | Packaging · subtitles, styled text, stickers, picture-in-picture: timing and style
video/remake.md | 6961 | Remake plan · generation units, shoots, code builds, real material to collect, acting and emotion
video/shots/*.md | 495 | Per-shot detail, tokens per file on average · checking one shot: what is seen, the inference and its basis, prompts, frames
breakdown.json | 173492 | Full raw data · for programs; a model rarely needs it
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
