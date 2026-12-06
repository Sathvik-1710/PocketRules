---
videomd: 1
part: remake
tokens: 1836
---

## Remake plan

### Step by step

This is a tabletop / unboxing / product. Do the steps in this order; the detail for each is in the matching subsection below.

1. **Write the content**: write yours in the same 11 steps as the original (narrative line under “Content and structure”)
2. **Shoot**: 5 scenes, shoot each scene in one go; phone held vertical, mostly MS, eye_level; light: soft frontal light (flat light) — a large source from the camera side, almost no shadow on the subject: facing a window, a ring light, or a big softbox behind the camera, one large soft light straight above the desk / behind the camera (or two, symmetrical at 45°); grade: natural (close to the original colours) (setups under “Shoot”)
3. **Generate**: 1 call (4 s), several shots each. Each shot gets one source frame for composition (subtitles erased, in `remake/refs/`), the swapped-in people, animals and products get reference images, and the prompt lists the shots in order
4. **Adapt the prompts to your model**: each unit's draft is already laid out in MiniMax H3 / H3 Max's shot, tag and audio format; refine it against the model's prompt guide before generating, or have the agent rewrite it against the guide
5. **Voice**: the original is human recording; record it yourself or use TTS
6. **Edit**: follow the order and lengths in the shot list; the original has 13 shots at 4.7s each; 5 transitions under “Edit”
7. **Subtitles and styled text**: import `packaging/subtitles.srt` and replace the words; timing and style under “Packaging layer”
8. **Sound effects**: 24; place similar ones from a library at the times under “Sound”
9. **Put it together and compare**: hand the shots you made to the agent; it places them on the original timeline, keeps the original where yours are missing, and renders a side-by-side comparison with the original

**1 3D render shot → 1 generation unit, 1 MiniMax H3 / H3 Max call; live action 12 shots → 5 scenes, 8 camera setups**

### Generation units

- **How it is generated**: multi-shot from key frames

| Part | Shots | Time | Length | Prepare |
|---|---|---|---|---|
| G1 | #9 | 40.8–45.2s | generate 5s, trim to 4.4s | reference images |

**Why it is split this way**

- Grouping: consecutive shots share a call where they fit, ≤10s per call, ≤4 shots; a long stretch is cut at a scene change first
- Inputs: the model also takes reference video, but key frames are used here: one key frame per shot fixes composition and look, swapped-in things get their own images
- Audio: the model can generate action sound effects and ambience along with the picture; the voice was recorded by a person: record it separately and mix it in rather than having the video model speak, so copy and timing stay editable
- Packaging: the text label, subtitle on the generated shots is post-production packaging: keep it out of the prompts (erased from source references) and lay it back on from the packaging timeline after generation

**Frames to make first (1)**

When swapping people or products, or switching to shot-by-shot image-to-video, prepare each shot's first frame as below:

| Shot | Role | How | Reference images | Save as |
|---|---|---|---|---|
| #9 | first frame | text-to-image (or low-denoise I2I from source frame) | `shots/shot_009_first.jpg` (source first frame: composition and style reference) | `remake/redrawn/shot009.png` |

- **#9 first frame (text-to-image (or low-denoise I2I from source frame))**
  - Image prompt: Vertical 9:16. ECU, eye_level, macro, camera push-in. Extreme close-up: 3 nanometer edge. Macro live action + maximum code_render overlay density

**G1 · shots #9 · 4.4s**

- reference images: source frames of shots #9 (subtitles erased)

Draft prompt (in MiniMax H3 / H3 Max's layout; check it and put the final into remake/prompts.json before generating):

```text
integrated_multimodal_description: Generate the shots below in order in one go, hard cuts between them; each shot takes composition, size and camera from its source frame image. Vertical 9:16; night / low-light ambient, no dedicated fill, soft light, cool tones, background clearly blurred.
[Shot 1] Extreme close-up: 3 nanometer edge. Macro live action + maximum code_render overlay density. (composition: <Picture 1>)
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

**S1**: shots #1, #4–#7, #13 (27.33s on screen); Hook: Johnny in workshop, 'keep sharpening a sword...' with word-perfect caption sync. Live action base + code_render captions.
- Lighting: three_point_workshop
- Setup MS · moving camera (gimbal / handheld pan) · pull-out/push-in/static: shots #1, #4, #7, 13.83s on screen, shoot about 19.8s
- Setup CU · fixed camera (tripod / mount / on the desk) · push-in: shots #5, 1.17s on screen, shoot about 3.2s
- Setup WS · moving camera (gimbal / handheld pan) · pull-out: shots #6, #13, 12.33s on screen, shoot about 16.3s

**S2**: shots #2 (5.13s on screen); Johnny introduces Level 1 - kitchen knife. Push-in on host. Live action + code_render overlays.
- Lighting: three_point_workshop
- Setup MS · moving camera (gimbal / handheld pan) · push-in: shots #2, 5.13s on screen, shoot about 7.1s

**S3**: shots #3, #11, #12 (13.1s on screen); Week 1 polisher demo. Johnny at workbench. Live action + heavy code_render overlays (WEEK 1, stone progression).
- Lighting: three_point_workshop
- Setup CU · moving camera (gimbal / handheld pan) · push-in/static: shots #3, #12, 8.73s on screen, shoot about 12.7s
- Setup MS · moving camera (gimbal / handheld pan) · pan / track: shots #11, 4.37s on screen, shoot about 6.4s

**S4**: shots #8 (6.87s on screen); Level 5: Obsidian edge (~3 nanometers). Johnny handling volcanic glass. Live action + heavy code_render overlays.
- Lighting: product_lighting
- Setup CU · fixed camera (tripod / mount / on the desk) · static: shots #8, 6.87s on screen, shoot about 8.9s

**S5**: shots #10 (4.07s on screen); Level 6 reveal: Tungsten — sharpest ever made. Johnny presenting final level.
- Lighting: three_point_workshop
- Setup MS · fixed camera (tripod / mount / on the desk) · static: shots #10, 4.07s on screen, shoot about 6.1s

### Real material in the picture (the original files are needed)

12 shots, 56.5s (93%) contain real material (screen recordings, screenshots, photos, embedded video); a model cannot stand in for them:

- **live footage** (whole frame): shots #1–#8, #10–#13, 56.5s in all
