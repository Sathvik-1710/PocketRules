---
videomd: 1
part: remake
tokens: 2275
---

## Remake plan

### Step by step

This is a tabletop / unboxing / product. Do the steps in this order; the detail for each is in the matching subsection below.

1. **Write the content**: one picture of your own for each of the 36 shots in the shot list
2. **Shoot**: 6 scenes, shoot each scene in one go; phone held vertical, mostly medium close-up; light: soft frontal light (flat light) — a large source from the camera side, almost no shadow on the subject: facing a window, a ring light, or a big softbox behind the camera, one large soft light straight above the desk / behind the camera (or two, symmetrical at 45°); grade: natural (close to the original colours) (setups under “Shoot”)
3. **Fill in the prompts**: this run had no image reading, so the shot descriptions in the units are empty; have the agent read the shots first
4. **Generate**: 2 calls (6 s), several shots each. Each shot gets one source frame for composition (subtitles erased, in `remake/refs/`), the swapped-in people, animals and products get reference images, and the prompt lists the shots in order
5. **Adapt the prompts to your model**: each unit's draft is already laid out in MiniMax H3 / H3 Max's shot, tag and audio format; refine it against the model's prompt guide before generating, or have the agent rewrite it against the guide
6. **Voice**: the original is human recording; record it yourself or use TTS
7. **Edit**: follow the order and lengths in the shot list; the original has 36 shots at 1.6s each; 11 transitions under “Edit”
8. **Subtitles and styled text**: timing and style under “Packaging layer”
9. **Sound effects**: 18; place similar ones from a library at the times under “Sound”
10. **Put it together and compare**: hand the shots you made to the agent; it places them on the original timeline, keeps the original where yours are missing, and renders a side-by-side comparison with the original

**2 3D render shots → 2 generation units, 2 MiniMax H3 / H3 Max calls; live action 34 shots → 6 scenes, 12 camera setups**

### Generation units

- **How it is generated**: multi-shot from key frames

| Part | Shots | Time | Length | Prepare |
|---|---|---|---|---|
| G1 | #20 | 29.8–32.7s | generate 4s, trim to 2.9s | reference images |
| G2 | #23 | 34.8–37.6s | generate 4s, trim to 2.8s | reference images |

**Why it is split this way**

- Grouping: consecutive shots share a call where they fit, ≤10s per call, ≤4 shots; a long stretch is cut at a scene change first
- Inputs: the model also takes reference video, but key frames are used here: one key frame per shot fixes composition and look, swapped-in things get their own images
- Audio: the model can generate action sound effects and ambience along with the picture; the voice was recorded by a person: record it separately and mix it in rather than having the video model speak, so copy and timing stay editable
- Packaging: the text label, sticker on the generated shots is post-production packaging: keep it out of the prompts (erased from source references) and lay it back on from the packaging timeline after generation

**Frames to make first (2)**

When swapping people or products, or switching to shot-by-shot image-to-video, prepare each shot's first frame as below:

| Shot | Role | How | Reference images | Save as |
|---|---|---|---|---|
| #20 | first frame | text-to-image (or low-denoise I2I from source frame) | `shots/shot_020_first.jpg` (source first frame: composition and style reference) | `remake/redrawn/shot020.png` |
| #23 | first frame | text-to-image (or low-denoise I2I from source frame) | `shots/shot_023_first.jpg` (source first frame: composition and style reference) | `remake/redrawn/shot023.png` |

- **#20 first frame (text-to-image (or low-denoise I2I from source frame))**
  - Image prompt: Vertical 9:16. medium close-up, subject centred in frame, camera push-in
- **#23 first frame (text-to-image (or low-denoise I2I from source frame))**
  - Image prompt: Vertical 9:16. medium close-up, subject in the lower middle of the frame, camera push-in

**G1 · shots #20 · 2.9s**

- reference images: source frames of shots #20 (subtitles erased)

Draft prompt (in MiniMax H3 / H3 Max's layout; check it and put the final into remake/prompts.json before generating):

```text
integrated_multimodal_description: Generate the shots below in order in one go, hard cuts between them; each shot takes composition, size and camera from its source frame image. Vertical 9:16; soft frontal light, cool tones, background slightly soft.
[Shot 1] (no description: write one in the image review) (composition: <Picture 1>)
overall_soundscape: Only the natural sounds of the actions on screen.
non_diegetic_music: N/A
```

**G2 · shots #23 · 2.8s**

- reference images: source frames of shots #23 (subtitles erased)

Draft prompt (in MiniMax H3 / H3 Max's layout; check it and put the final into remake/prompts.json before generating):

```text
integrated_multimodal_description: Generate the shots below in order in one go, hard cuts between them; each shot takes composition, size and camera from its source frame image. Vertical 9:16; soft frontal light, cool tones, background slightly soft.
[Shot 1] (no description: write one in the image review) (composition: <Picture 1>)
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

**S1**: shots #1, #3, #4, #11–#19, #36 (23.2s on screen)
- Lighting: three-quarter key + fill (standard set-up), key light frame right, three-quarter front, neutral (about 5000K)
- Setup medium shot · moving camera (gimbal / handheld pan) · push-in: shots #11, #13, #14, #19, 10.47s on screen, shoot about 18.5s
- Setup medium close-up · moving camera (gimbal / handheld pan) · pull-out/push-in: shots #3, #4, #12, #15–#18, #36, 12.07s on screen, shoot about 28.1s
- Setup close-up · moving camera (gimbal / handheld pan) · push-in: shots #1, 0.67s on screen, shoot about 2.7s

**S2**: shots #2 (0.5s on screen)
- Lighting: soft frontal light (flat light), key light frontal, warm (about 3000–4000K)
- Setup medium shot · moving camera (gimbal / handheld pan) · push-in: shots #2, 0.5s on screen, shoot about 2.5s

**S3**: shots #5, #6 (2.3s on screen)
- Lighting: three-quarter key + fill (standard set-up), key light frame left, three-quarter front, warm (about 3000–4000K)
- Setup medium close-up · moving camera (gimbal / handheld pan) · push-in: shots #5, #6, 2.3s on screen, shoot about 6.3s

**S4**: shots #7–#10 (6.67s on screen)
- Lighting: three-quarter key + fill (standard set-up), key light frame right, three-quarter front, warm (about 3000–4000K)
- Setup medium shot · moving camera (gimbal / handheld pan) · push-in: shots #10, 0.63s on screen, shoot about 2.6s
- Setup medium close-up · moving camera (gimbal / handheld pan) · push-in: shots #7–#9, 6.03s on screen, shoot about 12.0s

**S5**: shots #21, #22, #24, #26–#35 (17.9s on screen)
- Lighting: three-quarter key + fill (standard set-up), key light frame left, three-quarter front, cool (daylight / cool-white LED)
- Setup medium shot · moving camera (gimbal / handheld pan) · push-in: shots #22, #27, 3.0s on screen, shoot about 7.0s
- Setup medium close-up · moving camera (gimbal / handheld pan) · push-in: shots #21, #24, #26, #28, #30–#32, #34, #35, 12.2s on screen, shoot about 30.2s
- Setup medium close-up · handheld · pull-out: shots #29, 0.67s on screen, shoot about 2.7s
- Setup close-up · moving camera (gimbal / handheld pan) · push-in: shots #33, 2.03s on screen, shoot about 4.0s

**S6**: shots #25 (1.77s on screen)
- Lighting: soft frontal light (flat light), key light frontal, cool (daylight / cool-white LED)
- Setup medium close-up · moving camera (gimbal / handheld pan) · push-in: shots #25, 1.77s on screen, shoot about 3.8s

### Real material in the picture (the original files are needed)

34 shots, 52.33s (90%) contain real material (screen recordings, screenshots, photos, embedded video); a model cannot stand in for them:

- **live footage (whether it is filmed at all, and own footage or a film / drama clip, confirm by looking)** (whole frame): shots #1–#19, #21, #22, #24–#36, 52.3s in all
