---
videomd: 1
name: the-pickpocket-who-gave-everything-back
description: '“The Pickpocket Who Gave Everything Back”. Made with (inferred): live action 90% (to confirm), 3D render 10%'
source:
  file: The Pickpocket Who Gave Everything Back.mp4
  sha256: c59d858c69e26a20e58e410a3b546b17ea6f26756427323bd187599bf05b9609
  duration: 58.0
  size: 1080x1920
  fps: 30.0
  aspect: '9:16'
shots: 36
lang: en
made_mix:
  live_action: 0.9023
  cg_3d: 0.0977
confidence: 0.389
readers:
- tools
open_questions: 37
generator:
  name: rea-video
  version: 0.1.0
---

# The Pickpocket Who Gave Everything Back.mp4

**Verdict** (inferred): Mixed production: live action or AI, to confirm 90% + 3D render 10%; overlays: animated sticker / GIF, styled text, text labels, subtitles, title (composited in code / an editor); real material used: live footage (whether it is filmed at all, and own footage or a film / drama clip, confirm by looking) (52.3s); audio: voice + 18 sound effects; packaging: styled text ×5, text labels ×301, stickers / GIFs ×1, 15 sound effects land on text / sticker pops
**Made with** (inferred, by duration): live action 90% (to confirm), 3D render 10%
**Remake**: 2 3D render shots → 2 generation units, 2 MiniMax H3 / H3 Max calls; live action 34 shots → 6 scenes, 12 camera setups
**Real material to collect**: 34 shots (90% of the duration), list in `video/remake.md`

## Next steps

- No VLM ran: if you can see images, review first: `rea-video review <this dir>` → fill `review_answers.json` → `rea-video apply-review <this dir>`
- Remake: Capsule Cinema does the generation, assembly and checks. `rea-video remake <this dir>` hands over to it, does what can be done automatically and keeps the original elsewhere; `remake/status.md` says per shot what is left. Add incoming clips to `remake/mine.json` and run it again
- AI shots: prompts are in the generation units of `video/remake.md`; for automatic generation use Capsule Cinema: `scripts/remake_reference.py prepare <this dir>`, then `run <jobs.json> --dry-run` (paid: ask the user first)

## Open questions

- The VLM did not run (No VLM; live action / AI / 3D are told apart from pixel statistics only, so confidence is limited. An agent that can see images: run rea-vi…
- Shot #1 (0.0–0.7s): Live action or AI, to confirm by an image model: no VLM or image-reading agent has looked at the frames yet, and frame rate, noise and devic…
- Shot #2 (0.7–1.2s): Live action or AI, to confirm by an image model: no VLM or image-reading agent has looked at the frames yet, and frame rate, noise and devic…
- Shot #3 (1.2–2.5s): Live action or AI, to confirm by an image model: no VLM or image-reading agent has looked at the frames yet, and frame rate, noise and devic…
- Shot #4 (2.5–3.2s): Live action or AI, to confirm by an image model: no VLM or image-reading agent has looked at the frames yet, and frame rate, noise and devic…
- Shot #5 (3.2–4.2s): Live action or AI, to confirm by an image model: no VLM or image-reading agent has looked at the frames yet, and frame rate, noise and devic…
- Shot #6 (4.2–5.5s): Live action or AI, to confirm by an image model: no VLM or image-reading agent has looked at the frames yet, and frame rate, noise and devic…
- Shot #7 (5.5–7.9s): Live action or AI, to confirm by an image model: no VLM or image-reading agent has looked at the frames yet, and frame rate, noise and devic…
- 29 more, see the `flag` lines in `video/timeline.md`

## Map

Read this page first; for detail, open only the file you need. Each line is `path | ~tokens | what is in it · when to read it`; paths are relative to this directory.

```videomd-map
video/timeline.md | 2303 | Timeline: one line per shot · what a stretch says, which shots need review, how a shot was made
video/content.md | 87 | Content and structure · what it says, the narrative line, structure, the script
video/cast.md | 50 | Cast, scenes and props · reference images for characters, first-frame prompts
video/sound.md | 542 | Sound · voice, music, sound effects, beats and sources
video/rhythm.md | 1325 | Rhythm and key frames · when cuts and transitions happen, shot lengths, the change curve, key frames of each shot
video/look.md | 747 | Camera, lighting and editing · for filmed shots: framing, camera, lighting, kit
video/packaging.md | 4116 | Packaging · subtitles, styled text, stickers, picture-in-picture: timing and style
video/remake.md | 2287 | Remake plan · generation units, shoots, code builds, real material to collect, acting and emotion
video/shots/*.md | 761 | Per-shot detail, tokens per file on average · checking one shot: what is seen, the inference and its basis, prompts, frames
breakdown.json | 206976 | Full raw data · for programs; a model rarely needs it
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
