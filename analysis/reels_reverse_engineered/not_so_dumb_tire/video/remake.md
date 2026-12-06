---
videomd: 1
part: remake
tokens: 6950
---

## Remake plan

### Step by step

This is a 3D / animation. Do the steps in this order; the detail for each is in the matching subsection below. 41% of the time is a AI story short; its steps are included.

1. **Write the content**: one picture of your own for each of the 36 shots in the shot list
2. **Collect material**: the real material in the picture (live footage) needs the original files, listed under “What to prepare”
3. **Fill in the prompts**: this run had no image reading, so the shot descriptions in the units are empty; have the agent read the shots first
4. **Generate**: 8 calls (55 s), several shots each. Each shot gets one source frame for composition (subtitles erased, in `remake/refs/`), the swapped-in people, animals and products get reference images, and the prompt lists the shots in order
5. **Adapt the prompts to your model**: each unit's draft is already laid out in MiniMax H3 / H3 Max's shot, tag and audio format; refine it against the model's prompt guide before generating, or have the agent rewrite it against the guide
6. **Live shots**: 1 shots to film yourself; camera and light under “Shoot” below
7. **Motion graphics**: have the agent make an editable first version and change the text and pictures on top of it rather than starting from scratch; the first version is only a start, where it differs from the original is under “Code build”
8. **Stills with moves**: swap in your images; the agent moves them the way the original does
9. **Voice**: the original is TTS voice-over; record it yourself or use TTS
10. **Edit**: follow the order and lengths in the shot list; the original has 36 shots at 1.8s each; 3 transitions under “Edit”
11. **Subtitles and styled text**: import `packaging/subtitles.srt` and replace the words; timing and style under “Packaging layer”
12. **Sound effects**: 29; place similar ones from a library at the times under “Sound”
13. **Put it together and compare**: hand the shots you made to the agent; it places them on the original timeline, keeps the original where yours are missing, and renders a side-by-side comparison with the original

**10 AI video shots + 19 3D render shots → 8 generation units, 8 MiniMax H3 / H3 Max calls; live action 1 shot → 1 scene, 1 camera setup; code render / screen capture 1 shot → 1 code project; still-image move / static frame 5 shots → rebuilt locally**

### Generation units

- **How it is generated**: multi-shot from key frames

| Part | Shots | Time | Length | Prepare |
|---|---|---|---|---|
| G1 | #1–#4 | 0.0–6.9s | 6.9s | reference images |
| G2 | #6, #7, #9, #10 | 8.4–10.4s, 11.0–13.7s | 4.6s | reference images |
| G3 | #11, #13, #16, #17 | 13.7–15.9s, 17.2–18.3s, 21.5–24.1s | 5.9s | reference images |
| G4 | #18–#21 | 24.1–32.9s | 8.8s | reference images |
| G5 | #22–#25 | 32.9–39.5s | 6.7s | reference images |
| G6 | #26 | 39.5–47.6s | generate 9s, trim to 8.1s | reference images |
| G7 | #27, #28, #30, #31 | 47.6–53.0s, 53.9–57.3s | 8.8s | reference images |
| G8 | #32, #34–#36 | 57.3–59.2s, 60.9–64.5s | 5.6s | reference images |

**Why it is split this way**

- Grouping: consecutive shots share a call where they fit, ≤10s per call, ≤4 shots; a long stretch is cut at a scene change first
- Inputs: the model also takes reference video, but key frames are used here: one key frame per shot fixes composition and look, swapped-in things get their own images
- Audio: the model can generate action sound effects and ambience along with the picture; voice-over is better done as separate TTS and mixed in, so copy and timing stay editable
- Packaging: the text label, sticker, subtitle, styled text, counter on the generated shots is post-production packaging: keep it out of the prompts (erased from source references) and lay it back on from the packaging timeline after generation

**Frames to make first (29)**

When swapping people or products, or switching to shot-by-shot image-to-video, prepare each shot's first frame as below:

| Shot | Role | How | Reference images | Save as |
|---|---|---|---|---|
| #1 | first frame | text-to-image (or low-denoise I2I from source frame) | `shots/shot_001_first.jpg` (source first frame: composition and style reference) | `remake/redrawn/shot001.png` |
| #2 | first frame | text-to-image (or low-denoise I2I from source frame) | `shots/shot_002_first.jpg` (source first frame: composition and style reference) | `remake/redrawn/shot002.png` |
| #3 | first frame | text-to-image (or low-denoise I2I from source frame) | `shots/shot_003_first.jpg` (source first frame: composition and style reference) | `remake/redrawn/shot003.png` |
| #4 | first frame | text-to-image (or low-denoise I2I from source frame) | `shots/shot_004_first.jpg` (source first frame: composition and style reference) | `remake/redrawn/shot004.png` |
| #6 | first frame | text-to-image (or low-denoise I2I from source frame) | `shots/shot_006_first.jpg` (source first frame: composition and style reference) | `remake/redrawn/shot006.png` |
| #7 | first frame | text-to-image (or low-denoise I2I from source frame) | `shots/shot_007_first.jpg` (source first frame: composition and style reference) | `remake/redrawn/shot007.png` |
| #9 | first frame | text-to-image (or low-denoise I2I from source frame) | `shots/shot_009_first.jpg` (source first frame: composition and style reference) | `remake/redrawn/shot009.png` |
| #10 | first frame | text-to-image (or low-denoise I2I from source frame) | `shots/shot_010_first.jpg` (source first frame: composition and style reference) | `remake/redrawn/shot010.png` |
| #11 | first frame | text-to-image (or low-denoise I2I from source frame) | `shots/shot_011_first.jpg` (source first frame: composition and style reference) | `remake/redrawn/shot011.png` |
| #13 | first frame | text-to-image (or low-denoise I2I from source frame) | `shots/shot_013_first.jpg` (source first frame: composition and style reference) | `remake/redrawn/shot013.png` |
| #16 | first frame | text-to-image (or low-denoise I2I from source frame) | `shots/shot_016_first.jpg` (source first frame: composition and style reference) | `remake/redrawn/shot016.png` |
| #17 | first frame | text-to-image (or low-denoise I2I from source frame) | `shots/shot_017_first.jpg` (source first frame: composition and style reference) | `remake/redrawn/shot017.png` |
| #18 | first frame | text-to-image (or low-denoise I2I from source frame) | `shots/shot_018_first.jpg` (source first frame: composition and style reference) | `remake/redrawn/shot018.png` |
| #19 | first frame | text-to-image (or low-denoise I2I from source frame) | `shots/shot_019_first.jpg` (source first frame: composition and style reference) | `remake/redrawn/shot019.png` |
| #20 | first frame | text-to-image (or low-denoise I2I from source frame) | `shots/shot_020_first.jpg` (source first frame: composition and style reference) | `remake/redrawn/shot020.png` |
| #21 | first frame | text-to-image (or low-denoise I2I from source frame) | `shots/shot_021_first.jpg` (source first frame: composition and style reference) | `remake/redrawn/shot021.png` |
| #22 | first frame | text-to-image (or low-denoise I2I from source frame) | `shots/shot_022_first.jpg` (source first frame: composition and style reference) | `remake/redrawn/shot022.png` |
| #23 | first frame | text-to-image (or low-denoise I2I from source frame) | `shots/shot_023_first.jpg` (source first frame: composition and style reference) | `remake/redrawn/shot023.png` |
| #24 | first frame | text-to-image (or low-denoise I2I from source frame) | `shots/shot_024_first.jpg` (source first frame: composition and style reference) | `remake/redrawn/shot024.png` |
| #25 | first frame | text-to-image (or low-denoise I2I from source frame) | `shots/shot_025_first.jpg` (source first frame: composition and style reference) | `remake/redrawn/shot025.png` |
| #26 | first frame | text-to-image (or low-denoise I2I from source frame) | `shots/shot_026_first.jpg` (source first frame: composition and style reference) | `remake/redrawn/shot026.png` |
| #27 | first frame | text-to-image (or low-denoise I2I from source frame) | `shots/shot_027_first.jpg` (source first frame: composition and style reference) | `remake/redrawn/shot027.png` |
| #28 | first frame | text-to-image (or low-denoise I2I from source frame) | `shots/shot_028_first.jpg` (source first frame: composition and style reference) | `remake/redrawn/shot028.png` |
| #30 | first frame | text-to-image (or low-denoise I2I from source frame) | `shots/shot_030_first.jpg` (source first frame: composition and style reference) | `remake/redrawn/shot030.png` |
| #31 | first frame | text-to-image (or low-denoise I2I from source frame) | `shots/shot_031_first.jpg` (source first frame: composition and style reference) | `remake/redrawn/shot031.png` |
| #32 | first frame | text-to-image (or low-denoise I2I from source frame) | `shots/shot_032_first.jpg` (source first frame: composition and style reference) | `remake/redrawn/shot032.png` |
| #34 | first frame | text-to-image (or low-denoise I2I from source frame) | `shots/shot_034_first.jpg` (source first frame: composition and style reference) | `remake/redrawn/shot034.png` |
| #35 | first frame | text-to-image (or low-denoise I2I from source frame) | `shots/shot_035_first.jpg` (source first frame: composition and style reference) | `remake/redrawn/shot035.png` |
| #36 | first frame | text-to-image (or low-denoise I2I from source frame) | `shots/shot_036_first.jpg` (source first frame: composition and style reference) | `remake/redrawn/shot036.png` |

- **#1 first frame (text-to-image (or low-denoise I2I from source frame))**
  - Image prompt: Vertical 9:16. medium close-up, subject in the upper middle of the frame, camera push-in
- **#2 first frame (text-to-image (or low-denoise I2I from source frame))**
  - Image prompt: Vertical 9:16. medium close-up, subject centred in frame, camera push-in
- **#3 first frame (text-to-image (or low-denoise I2I from source frame))**
  - Image prompt: Vertical 9:16. medium close-up, subject in the lower right of the frame, camera push-in
- **#4 first frame (text-to-image (or low-denoise I2I from source frame))**
  - Image prompt: Vertical 9:16. medium shot, subject in the upper middle of the frame, camera push-in
- **#6 first frame (text-to-image (or low-denoise I2I from source frame))**
  - Image prompt: Vertical 9:16. medium shot, subject in the lower middle of the frame, camera push-in
- **#7 first frame (text-to-image (or low-denoise I2I from source frame))**
  - Image prompt: Vertical 9:16. medium close-up, subject in the lower middle of the frame, camera push-in
- **#9 first frame (text-to-image (or low-denoise I2I from source frame))**
  - Image prompt: Vertical 9:16. medium shot, subject in the upper right of the frame, camera push-in
- **#10 first frame (text-to-image (or low-denoise I2I from source frame))**
  - Image prompt: Vertical 9:16. medium shot, subject in the upper middle of the frame, camera push-in
- **#11 first frame (text-to-image (or low-denoise I2I from source frame))**
  - Image prompt: Vertical 9:16. medium close-up, subject centred in frame, camera push-in
- **#13 first frame (text-to-image (or low-denoise I2I from source frame))**
  - Image prompt: Vertical 9:16. medium shot, subject in the lower middle of the frame, camera push-in
- **#16 first frame (text-to-image (or low-denoise I2I from source frame))**
  - Image prompt: Vertical 9:16. medium close-up, subject in the upper middle of the frame, camera push-in
- **#17 first frame (text-to-image (or low-denoise I2I from source frame))**
  - Image prompt: Vertical 9:16. medium shot, subject centred in frame, camera push-in
- **#18 first frame (text-to-image (or low-denoise I2I from source frame))**
  - Image prompt: Vertical 9:16. medium shot, subject in the upper middle of the frame, camera push-in
- **#19 first frame (text-to-image (or low-denoise I2I from source frame))**
  - Image prompt: Vertical 9:16. medium shot, subject in the lower right of the frame, camera push-in
- **#20 first frame (text-to-image (or low-denoise I2I from source frame))**
  - Image prompt: Vertical 9:16. medium close-up, subject centred in frame, camera push-in
- **#21 first frame (text-to-image (or low-denoise I2I from source frame))**
  - Image prompt: Vertical 9:16. medium close-up, subject in the upper middle of the frame, camera pan / track
- **#22 first frame (text-to-image (or low-denoise I2I from source frame))**
  - Image prompt: Vertical 9:16. medium shot, subject centred in frame, camera push-in
- **#23 first frame (text-to-image (or low-denoise I2I from source frame))**
  - Image prompt: Vertical 9:16. medium shot, subject in the upper right of the frame, camera push-in
- **#24 first frame (text-to-image (or low-denoise I2I from source frame))**
  - Image prompt: Vertical 9:16. medium shot, subject in the upper right of the frame, camera push-in
- **#25 first frame (text-to-image (or low-denoise I2I from source frame))**
  - Image prompt: Vertical 9:16. medium close-up, subject in the upper middle of the frame, camera push-in
- **#26 first frame (text-to-image (or low-denoise I2I from source frame))**
  - Image prompt: Vertical 9:16. medium close-up, subject centred in frame, camera push-in
- **#27 first frame (text-to-image (or low-denoise I2I from source frame))**
  - Image prompt: Vertical 9:16. medium close-up, subject centred in frame, camera push-in
- **#28 first frame (text-to-image (or low-denoise I2I from source frame))**
  - Image prompt: Vertical 9:16. medium close-up, subject in the lower middle of the frame, camera pan / track
- **#30 first frame (text-to-image (or low-denoise I2I from source frame))**
  - Image prompt: Vertical 9:16. medium close-up, subject centred in frame, camera pull-out
- **#31 first frame (text-to-image (or low-denoise I2I from source frame))**
  - Image prompt: Vertical 9:16. medium close-up, subject centred in frame, camera push-in
- **#32 first frame (text-to-image (or low-denoise I2I from source frame))**
  - Image prompt: Vertical 9:16. medium shot, subject in the left of the frame, camera push-in
- **#34 first frame (text-to-image (or low-denoise I2I from source frame))**
  - Image prompt: Vertical 9:16. medium close-up, subject in the upper middle of the frame, camera push-in
- **#35 first frame (text-to-image (or low-denoise I2I from source frame))**
  - Image prompt: Vertical 9:16. medium close-up, subject centred in frame, camera push-in
- **#36 first frame (text-to-image (or low-denoise I2I from source frame))**
  - Image prompt: Vertical 9:16. medium shot, subject in the left of the frame, camera push-in

**G1 · shots #1–#4 · 6.9s**

- reference images: source frames of shots #1, #2, #3, #4 (subtitles erased)

Draft prompt (in MiniMax H3 / H3 Max's layout; check it and put the final into remake/prompts.json before generating):

```text
integrated_multimodal_description: Generate the shots below in order in one go, hard cuts between them; each shot takes composition, size and camera from its source frame image. Vertical 9:16; soft frontal light, cool tones, background slightly soft.
[Shot 1] (no description: write one in the image review) (composition: <Picture 1>)
[Shot 2] At 00:02.033, the camera cuts to: (no description: write one in the image review) (composition: <Picture 2>)
[Shot 3] At 00:02.766, the camera cuts to: (no description: write one in the image review) (composition: <Picture 3>)
[Shot 4] At 00:04.633, the camera cuts to: (no description: write one in the image review) (composition: <Picture 4>)
overall_soundscape: Only the natural sounds of the actions on screen.
non_diegetic_music: N/A
```

**G2 · shots #6, #7, #9, #10 · 4.6s**

- reference images: source frames of shots #6, #7, #9, #10 (subtitles erased)

- these shots are separated by inserts in the cut: generate them together and put the inserts back in the edit

Draft prompt (in MiniMax H3 / H3 Max's layout; check it and put the final into remake/prompts.json before generating):

```text
integrated_multimodal_description: Generate the shots below in order in one go, hard cuts between them; each shot takes composition, size and camera from its source frame image. Vertical 9:16; soft frontal light, cool tones, background slightly soft.
[Shot 1] (no description: write one in the image review) (composition: <Picture 1>)
[Shot 2] At 00:00.900, the camera cuts to: (no description: write one in the image review) (composition: <Picture 2>)
[Shot 3] At 00:01.933, the camera cuts to: (no description: write one in the image review) (composition: <Picture 3>)
[Shot 4] At 00:03.000, the camera cuts to: (no description: write one in the image review) (composition: <Picture 4>)
overall_soundscape: Only the natural sounds of the actions on screen.
non_diegetic_music: N/A
```

**G3 · shots #11, #13, #16, #17 · 5.9s**

- reference images: source frames of shots #11, #13, #16, #17 (subtitles erased)

- these shots are separated by inserts in the cut: generate them together and put the inserts back in the edit

Draft prompt (in MiniMax H3 / H3 Max's layout; check it and put the final into remake/prompts.json before generating):

```text
integrated_multimodal_description: Generate the shots below in order in one go, hard cuts between them; each shot takes composition, size and camera from its source frame image. Vertical 9:16; soft frontal light, cool tones, background slightly soft.
[Shot 1] (no description: write one in the image review) (composition: <Picture 1>)
[Shot 2] At 00:02.267, the camera cuts to: (no description: write one in the image review) (composition: <Picture 2>)
[Shot 3] At 00:03.300, the camera cuts to: (no description: write one in the image review) (composition: <Picture 3>)
[Shot 4] At 00:03.867, the camera cuts to: (no description: write one in the image review) (composition: <Picture 4>)
overall_soundscape: Only the natural sounds of the actions on screen.
non_diegetic_music: N/A
```

**G4 · shots #18–#21 · 8.8s**

- reference images: source frames of shots #18, #19, #20, #21 (subtitles erased)

Draft prompt (in MiniMax H3 / H3 Max's layout; check it and put the final into remake/prompts.json before generating):

```text
integrated_multimodal_description: Generate the shots below in order in one go, hard cuts between them; each shot takes composition, size and camera from its source frame image. Vertical 9:16; soft frontal light, cool tones, background slightly soft.
[Shot 1] (no description: write one in the image review) (composition: <Picture 1>)
[Shot 2] At 00:04.700, the camera cuts to: (no description: write one in the image review) (composition: <Picture 2>)
[Shot 3] At 00:05.400, the camera cuts to: (no description: write one in the image review) (composition: <Picture 3>)
[Shot 4] At 00:06.033, the camera cuts to: (no description: write one in the image review) (composition: <Picture 4>)
overall_soundscape: Only the natural sounds of the actions on screen.
non_diegetic_music: N/A
```

**G5 · shots #22–#25 · 6.7s**

- reference images: source frames of shots #22, #23, #24, #25 (subtitles erased)

Draft prompt (in MiniMax H3 / H3 Max's layout; check it and put the final into remake/prompts.json before generating):

```text
integrated_multimodal_description: Generate the shots below in order in one go, hard cuts between them; each shot takes composition, size and camera from its source frame image. Vertical 9:16; soft frontal light, cool tones, background slightly soft.
[Shot 1] (no description: write one in the image review) (composition: <Picture 1>)
[Shot 2] At 00:00.767, the camera cuts to: (no description: write one in the image review) (composition: <Picture 2>)
[Shot 3] At 00:03.567, the camera cuts to: (no description: write one in the image review) (composition: <Picture 3>)
[Shot 4] At 00:04.300, the camera cuts to: (no description: write one in the image review) (composition: <Picture 4>)
overall_soundscape: Only the natural sounds of the actions on screen.
non_diegetic_music: N/A
```

**G6 · shots #26 · 8.1s**

- reference images: source frames of shots #26 (subtitles erased)

Draft prompt (in MiniMax H3 / H3 Max's layout; check it and put the final into remake/prompts.json before generating):

```text
integrated_multimodal_description: Generate the shots below in order in one go, hard cuts between them; each shot takes composition, size and camera from its source frame image. Vertical 9:16; soft frontal light, cool tones, background slightly soft.
[Shot 1] (no description: write one in the image review) (composition: <Picture 1>)
overall_soundscape: Only the natural sounds of the actions on screen.
non_diegetic_music: N/A
```

**G7 · shots #27, #28, #30, #31 · 8.8s**

- reference images: source frames of shots #27, #28, #30, #31 (subtitles erased)

- these shots are separated by inserts in the cut: generate them together and put the inserts back in the edit

Draft prompt (in MiniMax H3 / H3 Max's layout; check it and put the final into remake/prompts.json before generating):

```text
integrated_multimodal_description: Generate the shots below in order in one go, hard cuts between them; each shot takes composition, size and camera from its source frame image. Vertical 9:16; soft frontal light, cool tones, background slightly soft.
[Shot 1] (no description: write one in the image review) (composition: <Picture 1>)
[Shot 2] At 00:03.233, the camera cuts to: (no description: write one in the image review) (composition: <Picture 2>)
[Shot 3] At 00:05.400, the camera cuts to: (no description: write one in the image review) (composition: <Picture 3>)
[Shot 4] At 00:06.700, the camera cuts to: (no description: write one in the image review) (composition: <Picture 4>)
overall_soundscape: Only the natural sounds of the actions on screen.
non_diegetic_music: N/A
```

**G8 · shots #32, #34–#36 · 5.6s**

- reference images: source frames of shots #32, #34, #35, #36 (subtitles erased)

- these shots are separated by inserts in the cut: generate them together and put the inserts back in the edit

Draft prompt (in MiniMax H3 / H3 Max's layout; check it and put the final into remake/prompts.json before generating):

```text
integrated_multimodal_description: Generate the shots below in order in one go, hard cuts between them; each shot takes composition, size and camera from its source frame image. Vertical 9:16; soft frontal light, cool tones, background slightly soft.
[Shot 1] (no description: write one in the image review) (composition: <Picture 1>)
[Shot 2] At 00:01.933, the camera cuts to: (no description: write one in the image review) (composition: <Picture 2>)
[Shot 3] At 00:02.933, the camera cuts to: (no description: write one in the image review) (composition: <Picture 3>)
[Shot 4] At 00:03.533, the camera cuts to: (no description: write one in the image review) (composition: <Picture 4>)
overall_soundscape: Only the natural sounds of the actions on screen.
non_diegetic_music: N/A
```

**Prompt guides for MiniMax H3 / H3 Max**

- https://huggingface.co/MiniMaxAI/MiniMax-H3/raw/main/docs/VIDEO_PROMPT_WRITING_GUIDE_base_en.md
- https://huggingface.co/MiniMaxAI/MiniMax-H3/raw/main/docs/VIDEO_PROMPT_WRITING_GUIDE_ref_en.md
- https://platform.minimax.io/docs/api-reference/video-generation-v2-create
- https://docs.comfy.org/tutorials/video/minimax/minimax-h3-prompt-guide.md
- https://github.com/MiniMax-AI/MiniMax-H3/blob/main/skills/h3-prompt-writing/SKILL.md
- https://fuser.studio/articles/minimax-h3-prompt-guide
- https://fal.ai/learn/devs/minimax-h3-prompting-guide

### Shooting scenes

Shoot every shot of one scene before moving to the next; within a scene, shoot the wider sizes first and the close-ups last so the lighting is set only once. Leave about 1s of handle at both ends of every take.

**S1**: shots #5 (1.57s on screen)
- Lighting: three-quarter key + fill (standard set-up), key light frame right, three-quarter front, neutral (about 5000K)
- Setup medium close-up · moving camera (gimbal / handheld pan) · push-in: shots #5, 1.57s on screen, shoot about 3.6s

### Code composition

Have a strong coding model (such as Claude Opus 5.5 or later, or the Gemini 4 series) rebuild it in code as one project, optionally on an HTML video framework such as HyperFrames or Remotion: cuts, transitions and each shot's key frames from "Rhythm and key frames", layout, colours and elements from the scenes below. Text and UI are 100% controllable, changing copy is a data change.

- Part 1: shots #8 (10.4–11.0s)

Remake assets (all in the report folder; hand them over together with the data below to whoever writes the code, or to an LLM):
- `shots/shot_XXX_first.jpg` / `_last.jpg`: first / last frame of each shot at full size, for layout, type size and margins
- `shots/shot_XXX_strip.jpg`: key frames about every 0.5 s, to follow the animation
- `shots/shot_XXX_elements.jpg` and `_el_NN.jpg` / `_st_NN.jpg` / `_ly_NN.jpg`: full-size crop of every element once settled, numbered as in the motion timeline; redraw shapes from them, cut out icons, logos and illustrations that cannot be redrawn
- `packaging/overlays.ass`, `packaging/timeline.json`: timing, position and colour of the text

How to build the pictures (by the measured picture type):
- vector shapes: SVG shapes + interpolate() / spring() keyframes, positions and timing measured from the frame

| Shot | Time | Build | Picture | Camera | Colours | On-screen text |
|---|---|---|---|---|---|---|
| #8 | 10.4–11.0s | vector shapes | (to fill from the images: what the elements form and how they move) | static | ground #b7afa0 · #804433 #642f22 #977c6b #836050 · drawn #cdc7b9 #bdb4a2 #aa907d #23191f | — |

**Picture scenes** (a new scene whenever what is drawn moves or changes shape as a whole inside a shot. `frames/` holds first / middle / last full-size frames per scene, `scene_XX_layer.png` the drawn layer of the middle frame (background and text removed, alpha by how strongly it stands out), `frames/points/scene_XX.json` samples of that layer, one `x y r g b a` per row with x, y in 0–1. Place particles, trace lines or redraw shapes from these instead of guessing from a description. `track` in `frames/scenes.json` follows the layer's centre and spread over time)

| Scene | Shot | Time | Ground | Background glow | Drawn colours | Pieces | Area (x0 y0 x1 y1) | Motion |
|---|---|---|---|---|---|---|---|---|
| scene_01 | #8 | 10.4–11.0s | #703b32 | #b2b09f, centre (0.43, 0.51), radius 0.36 | #c4c0ad #a9947f #20191e | 109 | 0.03 0.01 0.98 0.99 | zoom in 7%/s |

Per-shot motion timeline (measured: positions in % of frame width / height, colours sampled once the element settles; read together with the key-frame strip)

**Motion #8 10.4–11.0s · 0 events**

- Ground #b7afa0; other main colours #804433 #642f22 #977c6b #836050; drawn layer #cdc7b9 #bdb4a2 #aa907d #23191f
- Continuous layer: 1% of the frame moves through the whole shot (x 24%–51%, y 36%–64%), e.g. drifting gradients, particle flow, breathing glow

### Local rebuild

- #12 still image + pan/zoom 1.3s; #14 still image + pan/zoom 2.0s; #15 still image + pan/zoom 1.3s; #29 still image + pan/zoom 0.9s; #33 still image + pan/zoom 1.6s: one image + the measured zoom / pan parameters, rendered straight from ffmpeg

### Real material in the picture (the original files are needed)

1 shots, 1.57s (2%) contain real material (screen recordings, screenshots, photos, embedded video); a model cannot stand in for them:

- **live footage (whether it is filmed at all, and own footage or a film / drama clip, confirm by looking)** (whole frame): shots #5, 1.6s in all
