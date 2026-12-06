---
videomd: 1
part: remake
tokens: 3239
---

## Remake plan

### Step by step

This is a motion-graphics explainer. Do the steps in this order; the detail for each is in the matching subsection below.

1. **Write the content**: write yours in the same 13 steps as the original (narrative line under “Content and structure”)
2. **Voice**: the original is TTS voice-over; record it yourself or use TTS
3. **Motion graphics**: have the agent make an editable first version and change the text and pictures on top of it rather than starting from scratch; the first version is only a start, where it differs from the original is under “Code build”
4. **Subtitles and styled text**: timing and style under “Packaging layer”
5. **Music**: find a track at the same tempo and mood (source: to confirm, about 140 BPM, F major)
6. **Sound effects**: 25; place similar ones from a library at the times under “Sound”
7. **Put it together and compare**: hand the shots you made to the agent; it places them on the original timeline, keeps the original where yours are missing, and renders a side-by-side comparison with the original

**code render / screen capture 21 shots → 1 code project**

### Code composition

Have a strong coding model (such as Claude Opus 5.5 or later, or the Gemini 4 series) rebuild it in code as one project, optionally on an HTML video framework such as HyperFrames or Remotion: cuts, transitions and each shot's key frames from "Rhythm and key frames", layout, colours and elements from the scenes below. Text and UI are 100% controllable, changing copy is a data change.

- Part 1: shots #1–#21 (0.0–64.8s)

How to build the pictures (by the measured picture type):
- vector shapes: SVG shapes + interpolate() / spring() keyframes, positions and timing measured from the frame

| Shot | Time | Build | Picture | Camera | Colours | On-screen text |
|---|---|---|---|---|---|---|
| #1 | 0.0–0.8s | vector shapes | Opening hook: Emperor on throne, court background. Procedural camera push-in on vector illustration. | push in 11%/s, picture drifts up | white, red | — |
| #2 | 0.8–3.1s | vector shapes | Court scene: Emperor and officials. Vector character rig animation with procedural camera. | picture drifts left | white, orange, red | — |
| #3 | 3.1–3.4s | vector shapes | Quick push-in on jar illustration — procedural scale animation. | push in 3%/s, picture drifts up | white | the emperor, |
| #4 | 3.4–4.0s | vector shapes | Continued push-in on jar with subtle parallax on background layers. | push in 18%/s, picture drifts up | white, blue | this ever |
| #5 | 4.0–7.4s | vector shapes | Wide court scene with pan revealing emperor addressing court. Vector character rigs. | static frame, elements move inside it | white, red, blue | — |
| #6 | 7.4–13.5s | vector shapes | Pull-out from emperor to show court + jar in context. Layered vector parallax. | pull out 2%/s, picture drifts up | white, blue, red | — |
| #7 | 13.5–17.8s | vector shapes | Court laughing at emperor again — push-in on vector group. | push in 2%/s | white, blue | — |
| #8 | 17.8–19.0s | vector shapes | Close push-in on jar with frog mouth detail. High parallax on vector layers. | push in 4%/s, picture drifts up | white, blue | — |
| #9 | 19.0–22.6s | vector shapes | Night scene: jar outside city walls. Vector environment with character. | static frame, elements move inside it | white, red, orange | — |
| #10 | 22.6–24.0s | vector shapes | Emperor fleeing city — pull-out reveals scale. Vector character run cycle. | pull out 6%/s, picture drifts right | orange, white, red | — |
| #11 | 24.0–26.8s | vector shapes | Push-in on city gates as emperor escapes. Vector architecture. | push in 6%/s, picture drifts up | red, orange | — |
| #12 | 26.8–29.7s | vector shapes | Extreme push-in on city gate details — vector architectural illustration. | push in 7%/s, picture drifts up | orange, red, white | — |
| #13 | 29.7–31.8s | vector shapes | Pull-out showing mass evacuation — vector crowd simulation. | pull out 9%/s, picture drifts down, rotates | red, orange | — |
| #14 | 31.8–33.1s | vector shapes | Return to jar — frog mouth detail. Static vector with procedural camera. | push in 8%/s, picture drifts up | red, orange | — |
| #15 | 33.1–37.2s | vector shapes | Massive pull-out from jar to reveal toy merchant stall — vector environment. | pull out 30%/s, picture drifts right | blue | — |
| #16 | 37.2–40.5s | vector shapes | Continued pull-out showing market context. Vector environment. | pull out 12%/s, picture drifts down | blue, purple | — |
| #17 | 40.5–43.6s | vector shapes | Push-in on merchant holding jar — vector character + prop. | push in 4%/s, picture drifts up | blue, purple | — |
| #18 | 43.6–48.7s | vector shapes | Pull-out to show market activity continuing — life goes on. | pull out 1%/s | orange, blue | — |
| #19 | 48.7–55.4s | vector shapes | Final jar close-up — frog mouth mechanism revealed. Vector mechanical detail. | push in 4%/s, picture drifts left, rotates | orange, white | — |
| #20 | 55.4–58.4s | vector shapes | Pull-out from mechanism to show toy construction. Vector exploded view. | pull out 14%/s, picture drifts right | white, orange, red | — |
| #21 | 58.4–64.8s | vector shapes | Final wide: merchant at stall, jar as product. Vector environment + character. | pull out 4%/s, picture drifts up | orange, red, purple | — |

**Picture scenes** (a new scene whenever what is drawn moves or changes shape as a whole inside a shot. `frames/` holds first / middle / last full-size frames per scene, `scene_XX_layer.png` the drawn layer of the middle frame (background and text removed, alpha by how strongly it stands out), `frames/points/scene_XX.json` samples of that layer, one `x y r g b a` per row with x, y in 0–1. Place particles, trace lines or redraw shapes from these instead of guessing from a description. `track` in `frames/scenes.json` follows the layer's centre and spread over time)

| Scene | Shot | Time | Ground | Background glow | Drawn colours | Pieces | Area (x0 y0 x1 y1) | Motion |
|---|---|---|---|---|---|---|---|---|
| scene_01 | #1 | 0.0–0.8s | #6d6575 | #d7d5d4, centre (0.27, 0.53), radius 0.24 | #bca885 #3e2f3a #f4f5f0 | 317 | 0.01 0.19 0.95 0.99 | zoom in 10%/s, pans (+0.9%, +0.9%)/s |
| scene_02 | #2 | 0.8–3.1s | #847d7f | #e1d282, centre (0.41, 0.44), radius 0.30 | #f2e390 #513c33 #d7b571 | 405 | 0.05 0.04 0.95 0.92 | zoom in 4%/s, pans (+0.7%, -0.1%)/s |
| scene_03 | #3 | 3.1–3.4s | #655c69 | #cdcbc6, centre (0.37, 0.58), radius 0.22 | #b19d88 #342c38 #f4f4e9 | 326 | 0.03 0.12 0.95 0.91 | — |
| scene_04 | #4 | 3.4–4.0s | #473d4a | #9f9c97, centre (0.50, 0.52), radius 0.30 | #cdc9bb #8b796c #1e1724 | 260 | 0.08 0.12 0.82 0.92 | — |
| scene_05 | #5 | 4.0–7.4s | #4b222e | #d2ccc5, centre (0.51, 0.42), radius 0.28 | #c79c6b #f4f4eb #954f38 | 477 | 0.01 0.02 0.97 0.86 | zoom in 2%/s |
| scene_06 | #6 | 7.4–13.5s | #3d323a | #aa9a81, centre (0.37, 0.39), radius 0.37 | #92785a #d5be85 #1f1118 | 1089 | 0.01 0.10 0.97 0.85 | zoom in 9%/s, pans (+0.1%, -2.1%)/s, points wander |
| scene_07 | #7 | 13.5–17.8s | #a4a8b0 | #6a6073, centre (0.46, 0.43), radius 0.53 | #593f43 #88565d #dfdbd5 | 2057 | 0.02 0.21 0.98 0.97 | pans (-0.1%, -1.6%)/s |
| scene_08 | #8 | 17.8–19.0s | #483b4a | #a19ea1, centre (0.48, 0.51), radius 0.43 | #927e7f #d4c9b6 #2a1a25 | 1268 | 0.03 0.03 0.98 0.86 | zoom in 5%/s, pans (-1.9%, -1.3%)/s, points wander |
| scene_09 | #9 | 19.0–22.6s | #3e2532 | #9a6c4a, centre (0.37, 0.36), radius 0.47 | #b3756e #995c37 #d5bead | 95 | 0.02 0.08 0.95 0.78 | zoom out 3%/s |
| scene_10 | #10 | 22.6–24.0s | #3e3341 | #d1ab72, centre (0.63, 0.51), radius 0.42 | #ecd9aa #997d66 #231618 | 742 | 0.03 0.02 0.97 0.88 | zoom out 6%/s, turns clockwise 1.3°/s, pans (+4.5%, +0.5%)/s, points wander |
| scene_11 | #11 | 24.0–26.8s | #542a2b | #c0b3a1, centre (0.47, 0.44), radius 0.19 | #ae7f53 #f2eed6 #251115 | 620 | 0.01 0.03 0.97 0.95 | zoom in 10%/s, pans (+1.9%, +0.5%)/s |
| scene_12 | #12 | 26.8–29.7s | #8f8067 | #d4c3a3, centre (0.47, 0.51), radius 0.43 | #d1c0a4 #633f3b #f0e5cf | 1003 | 0.01 0.04 0.96 0.73 | zoom out 1%/s, pans (-0.6%, -2.3%)/s |
| scene_13 | #13 | 29.7–31.8s | #da657b | #18061d, centre (0.55, 0.69), radius 0.54 | #5a2a36 #fcc6a7 #fef4c9 | 241 | 0.02 0.11 0.96 0.73 | turns clockwise 0.7°/s, pans (-0.7%, +9.5%)/s |
| scene_14 | #14 | 31.8–33.1s | #885b3a | #f8dcb2, centre (0.37, 0.13), radius 0.29 | #d99263 #fcd7b3 #4e353e | 1696 | 0.05 0.01 0.98 0.86 | zoom in 7%/s, pans (-0.1%, -0.6%)/s, points wander |
| scene_15 | #15 | 33.1–37.2s | #1e3f87 | #a692b9, centre (0.41, 0.41), radius 0.22 | #837bb6 #231d3c #e6d3f2 | 639 | 0.03 0.02 0.97 0.83 | zoom out 9%/s, pans (+3.6%, +0.4%)/s, points wander |
| scene_16 | #16 | 37.2–40.5s | #584f79 | #b291a6, centre (0.41, 0.48), radius 0.23 | #9c95cf #322035 #b27866 | 719 | 0.04 0.07 0.94 0.98 | zoom out 9%/s, pans (-4.2%, -1.6%)/s |
| scene_17 | #17 | 40.5–43.6s | #4c57a8 | #ae918e, centre (0.34, 0.56), radius 0.23 | #292249 #9a89c5 #dec1c8 | 370 | 0.03 0.06 0.96 0.97 | zoom in 6%/s, pans (+0.8%, +0.5%)/s |
| scene_18 | #18 | 43.6–45.6s | #2f4389 | #9f7e98, centre (0.43, 0.57), radius 0.38 | #8a7dae #e5bcd2 #392234 | 955 | 0.07 0.11 0.97 0.81 | zoom out 1%/s |
| scene_19 | #18 | 45.6–48.7s | #a29258 | #f9f5db, centre (0.26, 0.24), radius 0.31 | #f4cca2 #504435 #816260 | 1068 | 0.06 0.06 0.98 0.94 | morphs in from the last scene, zoom in 2%/s, pans (+0.6%, +1.6%)/s |
| scene_20 | #19 | 48.7–55.4s | #73605a | #caab95, centre (0.30, 0.23), radius 0.22 | #352c2e #c7996d #f3e6cb | 478 | 0.03 0.03 0.94 0.92 | zoom in 2%/s, turns anticlockwise 1.1°/s |
| scene_21 | #20 | 55.4–58.4s | #83645a | #f7e5b6, centre (0.13, 0.45), radius 0.21 | #412722 #da9c50 #fce2bd | 507 | 0.02 0.06 0.85 0.95 | zoom out 18%/s, pans (+0.1%, -9.3%)/s |
| scene_22 | #21 | 58.4–59.9s | #eb9a74 | #a78099, centre (0.55, 0.55), radius 0.48 | #9d7389 #f8dccd #140f12 | 101 | 0.23 0.27 0.74 0.72 | turns clockwise 2.7°/s, points wander |
| scene_23 | #21 | 59.9–64.8s | #b57a7f | #fae5c3, centre (0.39, 0.51), radius 0.38 | #66405d #e8a682 #fce2bd | 1259 | 0.03 0.32 0.98 0.98 | morphs in from the last scene, pans (-0.1%, -4.3%)/s |

Per-shot motion timeline (measured: positions in % of frame width / height, colours sampled once the element settles; read together with the key-frame strip)

**Motion #1 0.0–0.8s · 0 events**

- No element motion measured (still picture or only slight changes)

**Motion #2 0.8–3.1s · 0 events**

- No element motion measured (still picture or only slight changes)

**Motion #3 3.1–3.4s · 0 events**

- No element motion measured (still picture or only slight changes)

**Motion #4 3.4–4.0s (dissolve in) · 0 events**

- No element motion measured (still picture or only slight changes)

**Motion #5 4.0–7.4s (wipe in) · 0 events**

- No element motion measured (still picture or only slight changes)

**Motion #6 7.4–13.5s (dissolve in) · 0 events**

- No element motion measured (still picture or only slight changes)

**Motion #7 13.5–17.8s · 0 events**

- No element motion measured (still picture or only slight changes)

**Motion #8 17.8–19.0s (dissolve in) · 0 events**

- No element motion measured (still picture or only slight changes)

**Motion #9 19.0–22.6s · 0 events**

- No element motion measured (still picture or only slight changes)

**Motion #10 22.6–24.0s · 0 events**

- No element motion measured (still picture or only slight changes)

**Motion #11 24.0–26.8s (dissolve in) · 0 events**

- No element motion measured (still picture or only slight changes)

**Motion #12 26.8–29.7s · 0 events**

- No element motion measured (still picture or only slight changes)

**Motion #13 29.7–31.8s · 0 events**

- No element motion measured (still picture or only slight changes)

**Motion #14 31.8–33.1s (dissolve in) · 0 events**

- No element motion measured (still picture or only slight changes)

**Motion #15 33.1–37.2s (dissolve in) · 0 events**

- No element motion measured (still picture or only slight changes)

**Motion #16 37.2–40.5s · 0 events**

- No element motion measured (still picture or only slight changes)

**Motion #17 40.5–43.6s (dissolve in) · 0 events**

- No element motion measured (still picture or only slight changes)

**Motion #18 43.6–48.7s (dissolve in) · 0 events**

- No element motion measured (still picture or only slight changes)

**Motion #19 48.7–55.4s (zoom in) · 0 events**

- No element motion measured (still picture or only slight changes)

**Motion #20 55.4–58.4s (zoom in) · 0 events**

- No element motion measured (still picture or only slight changes)

**Motion #21 58.4–64.8s · 0 events**

- No element motion measured (still picture or only slight changes)
