# How this video was made: The Driver Who Wiped Chalk Off His Own Tire.mp4

**How it was made**: Mixed production: 3D render 45% + AI-generated video 41% + still image + pan/zoom 11% + live action 2% + code / template render 1% (41% of the duration is live action or AI, to confirm: the platform transcode erased the noise evidence, needs a VLM pass or an agent review of the frames)

- 1:04 · vertical 9:16 · 36 shots, 1.8s each on average
- Confidence 49%, based on: tool measurements
- ⚠️ **No image model has looked at the picture yet**: live action / AI / 3D / code render come from pixel statistics only and are often wrong across the board after platform transcoding. Turn on a VLM or have an agent review the shots before remaking from this report
- ⚠️ 35 points are uncertain, see “Open questions”

![storyboard](storyboard.jpg)

# Part one · Breakdown: how this video is built

## Production pipeline at a glance

| Stage | What this video uses | Remake approach |
|---|---|---|
| **Base picture** | 3D render 19 shots (45%), AI-generated video 10 shots (41%), to confirm, still image + pan/zoom 5 shots (11%), live action 1 shot (2%), to confirm, code / template render 1 shot (<1%); includes real material in 1 shot (2%) | filmed in 1 scene; AI in 8 generations; screen recording / motion graphics in code; a single image held or moved |
| **Packaging** | 12 subtitle lines (middle/top, up to 4 rows): grey text, black outline, keywords highlighted in black, line height 2.8%; entrance: hard in×8, fade in×3, type-on×1; keywords change colour as they are spoken; styled text ×4 (tilted, pop-in entrance, large size, red fill, multi-colour / gradient, yellow fill, orange fill): "OFFICES", "222222222222", "FRONT", "FRONT"; text label ×204 (9 of them follow an object): "ICE", "OFFICES", "He wiped", "off", "car", "tire" …; counter ×2: "2222222222222", "22222222222222"; Stickers / GIFs: animated sticker / GIF ×5; SFX hits on: text label in ×22, cut ×1, subtitle in ×1, styled text in ×1, counter_in ×1; Placed by spoken line ×13 (with new wording they follow the line, not the old second): text label "LTR 482" → 0.5s before "LTR 482", on "ltr482", text label "LTR 482" → 0.4s after "LTR 482", on "ltr482", text label "10:00 12:00 2:" → 0.0s into "10:00 12:00 2:00 4", on "10001200200400" …; 4 persistent layers (unchanged across cuts: lay each on once for its span, not per shot): animated sticker / GIF 2.1–4.5s, animated sticker / GIF 12.1–15.8s, animated sticker / GIF 29.6–32.8s, animated sticker / GIF 62.0–64.4s | export `packaging/subtitles.srt` for timeline alignment |
| **Sound** | voice（TTS voice-over）, 15 distinct effects (29 hits) | voice: TTS voice-over; effects: add from a library at the listed times |

## Content and structure

- The whole video's content was not analysed this time (needs AI image reading); subtitle text is under “Packaging layer”

- No narrative line this time (what each shot is doing in the story needs AI image reading); the “Picture” column of the shot list is a start

## Shot list

| # | Frame | Time | Picture | Camera | Made with |
|---|---|---|---|---|---|
| 1 | ![#1](shots/shot_001_first.jpg) | 0:00.0 · 2.0s | — | smooth move | AI-generated video |
| 2 | ![#2](shots/shot_002_first.jpg) | 0:02.0 · 0.7s | — | smooth move | 3D render |
| 3 | ![#3](shots/shot_003_first.jpg) | 0:02.8 · 1.9s | — | smooth move | 3D render |
| 4 | ![#4](shots/shot_004_first.jpg) | 0:04.6 · 2.2s | — | smooth move | 3D render |
| 5 | ![#5](shots/shot_005_first.jpg) | 0:06.9 · 1.6s | — | smooth move | live action |
| 6 | ![#6](shots/shot_006_first.jpg) | 0:08.4 · 0.9s | — | smooth move | AI-generated video |
| 7 | ![#7](shots/shot_007_first.jpg) | 0:09.3 · 1.0s | — | smooth move | 3D render |
| 8 | ![#8](shots/shot_008_first.jpg) | 0:10.4 · 0.6s | — | static | code / template render |
| 9 | ![#9](shots/shot_009_first.jpg) | 0:11.0 · 1.1s | — | smooth move | 3D render |
| 10 | ![#10](shots/shot_010_first.jpg) | 0:12.0 · 1.6s | — | smooth move | 3D render |
| 11 | ![#11](shots/shot_011_first.jpg) | 0:13.7 · 2.3s | — | smooth move | AI-generated video |
| 12 | ![#12](shots/shot_012_first.jpg) | 0:15.9 · 1.3s | — | whole-frame zoom / pan | still image + pan/zoom |
| 13 | ![#13](shots/shot_013_first.jpg) | 0:17.2 · 1.0s | — | smooth move | 3D render |
| 14 | ![#14](shots/shot_014_first.jpg) | 0:18.3 · 2.0s | — | whole-frame zoom / pan | still image + pan/zoom |
| 15 | ![#15](shots/shot_015_first.jpg) | 0:20.2 · 1.3s | — | smooth move | still image + pan/zoom |
| 16 | ![#16](shots/shot_016_first.jpg) | 0:21.5 · 0.6s | — | smooth move | AI-generated video |
| 17 | ![#17](shots/shot_017_first.jpg) | 0:22.1 · 2.0s | — | smooth move | AI-generated video |
| 18 | ![#18](shots/shot_018_first.jpg) | 0:24.1 · 4.7s | — | smooth move | AI-generated video |
| 19 | ![#19](shots/shot_019_first.jpg) | 0:28.8 · 0.7s | — | smooth move | 3D render |
| 20 | ![#20](shots/shot_020_first.jpg) | 0:29.5 · 0.6s | — | smooth move | AI-generated video |
| 21 | ![#21](shots/shot_021_first.jpg) | 0:30.1 · 2.7s | — | smooth move | AI-generated video |
| 22 | ![#22](shots/shot_022_first.jpg) | 0:32.9 · 0.8s | — | smooth move | 3D render |
| 23 | ![#23](shots/shot_023_first.jpg) | 0:33.6 · 2.8s | — | smooth move | 3D render |
| 24 | ![#24](shots/shot_024_first.jpg) | 0:36.4 · 0.7s | — | smooth move | 3D render |
| 25 | ![#25](shots/shot_025_first.jpg) | 0:37.2 · 2.4s | — | smooth move | AI-generated video |
| 26 | ![#26](shots/shot_026_first.jpg) | 0:39.5 · 8.1s | — | smooth move | AI-generated video |
| 27 | ![#27](shots/shot_027_first.jpg) | 0:47.6 · 3.2s | — | smooth move | 3D render |
| 28 | ![#28](shots/shot_028_first.jpg) | 0:50.9 · 2.2s | — | smooth move | 3D render |
| 29 | ![#29](shots/shot_029_first.jpg) | 0:53.0 · 0.9s | — | whole-frame zoom / pan | still image + pan/zoom |
| 30 | ![#30](shots/shot_030_first.jpg) | 0:53.9 · 1.3s | — | smooth move | 3D render |
| 31 | ![#31](shots/shot_031_first.jpg) | 0:55.2 · 2.1s | — | smooth move | 3D render |
| 32 | ![#32](shots/shot_032_first.jpg) | 0:57.3 · 1.9s | — | smooth move | 3D render |
| 33 | ![#33](shots/shot_033_first.jpg) | 0:59.2 · 1.6s | — | whole-frame zoom / pan | still image + pan/zoom |
| 34 | ![#34](shots/shot_034_first.jpg) | 1:00.9 · 1.0s | — | smooth move | 3D render |
| 35 | ![#35](shots/shot_035_first.jpg) | 1:01.9 · 0.6s | — | smooth move | 3D render |
| 36 | ![#36](shots/shot_036_first.jpg) | 1:02.5 · 2.0s | — | smooth move | 3D render |

## Cast, scenes and props

- No cast extracted this time (needs AI image reading); shots where the face detector saw a face (person or character): #1, #6, #16, #18, #25, #26, #33

## Camera and lighting

- Framing: shot size medium close-up 100%; subject is the in-focus region (no face; shot size is an estimate)
- Camera: moving camera (gimbal / handheld pan) 100%; typical move push-in
- Lighting: three-quarter key + fill (standard set-up). Key light frame right, three-quarter front, from below (screen / desk bounce / low source); lighting ratio about 1.8:1 (0.9 stops); soft light (wide lit-to-shadow ramp); colour temperature neutral (about 5000K); lower half of the subject is brighter: likely light from below (screen, desk bounce); subject and background differ in colour temperature: mixed sources (e.g. warm lamp + cool window light / screen); background slightly soft
- Grade: natural (close to the original colours); normal saturation, normal contrast, normal blacks, overall cool

<details class="ref"><summary>Per-item measurements and image readings (5)</summary>

| Aspect | Item | Verdict | Sources |
|---|---|---|---|
| Framing | shot size | medium close-up | measured |
| Camera | camera support | moving camera (gimbal / handheld pan) | measured |
| Lighting | soft / hard | soft light (wide lit-to-shadow ramp) | measured |
| Lighting | colour temperature | neutral (about 5000K) | measured |
| Grade | colour grade | natural (close to the original colours) | measured |

- Note: lighting ratio, soft / hard, colour temperature and shot size are measured on the subject's pixels (the face when there is one, otherwise the in-focus region, which is an estimate); platform transcodes crush the shadows, so hardness and fill read conservative; camera angle, light source, catchlight and rim light follow the image readers. Where measurement and readers disagree, both are listed.

</details>

## Packaging layer (subtitles / styled text / stickers / sound-effect hits)

- 12 subtitle lines (middle/top, up to 4 rows): grey text, black outline, keywords highlighted in black, line height 2.8%; entrance: hard in×8, fade in×3, type-on×1; keywords change colour as they are spoken
- styled text ×4 (tilted, pop-in entrance, large size, red fill, multi-colour / gradient, yellow fill, orange fill): "OFFICES", "222222222222", "FRONT", "FRONT"
- text label ×204 (9 of them follow an object): "ICE", "OFFICES", "He wiped", "off", "car", "tire" …
- counter ×2: "2222222222222", "22222222222222"
- Stickers / GIFs: animated sticker / GIF ×5
- SFX hits on: text label in ×22, cut ×1, subtitle in ×1, styled text in ×1, counter_in ×1
- Placed by spoken line ×13 (with new wording they follow the line, not the old second): text label "LTR 482" → 0.5s before "LTR 482", on "ltr482", text label "LTR 482" → 0.4s after "LTR 482", on "ltr482", text label "10:00 12:00 2:" → 0.0s into "10:00 12:00 2:00 4", on "10001200200400" …
- 4 persistent layers (unchanged across cuts: lay each on once for its span, not per shot): animated sticker / GIF 2.1–4.5s, animated sticker / GIF 12.1–15.8s, animated sticker / GIF 29.6–32.8s, animated sticker / GIF 62.0–64.4s

<details class="ref"><summary>text timeline (120 rows)</summary>

| Time | Kind | Text | Style | In / out | SFX |
|---|---|---|---|---|---|
| 0.00–1.60s | text label | ICE | grey text, line height 1.2% (about 24px) | shrink out | ding |
| 0.00–1.70s | text label | OFFICES | grey text, line height 2.1% (about 40px) | shrink out | — |
| 0.00–0.30s | text label | He wiped | white text, black outline, line height 4.8% (about 93px) | hard out | — |
| 0.30–0.60s | text label | off | white text, black outline, line height 4.3% (about 83px) | hard in / hard out | — |
| 1.00–1.20s | text label | car | white text, black outline, line height 3.1% (about 60px) | hard in / hard out | — |
| 1.30–1.80s | text label | tire | white text, black outline, line height 3.8% (about 74px) | slide in / hard out | pop |
| 2.00–2.10s | text label | 12 | black text, line height 5.7% (about 109px) | hard in / hard out | — |
| 2.00–2.10s | text label | 11 | black text, line height 4.7% (about 90px) | hard in / hard out | — |
| 2.00–2.10s | text label | two | white text, black outline, line height 3.7% (about 70px) | hard in / hard out | — |
| 2.20–2.80s | text label | 10 | black text, line height 4.8% (about 92px) | hard in / hard out | — |
| 2.30–2.60s | text label | then | white text, black outline, line height 3.7% (about 70px) | hard in / hard out | click |
| 3.00–3.10s | text label | OFFCES | black text, bold, line height 2.3% (about 45px) | hard in / hard out | pop |
| 3.00–4.10s | text label | office. | white text, black outline, line height 4.3% (about 83px) | fade in / fade out | — |
| 4.50–5.10s | text label | 2HOUR | green text, line height 4.3% (about 83px) | fade in / hard out | — |
| 4.50–5.10s | text label | PARKING | green text, line height 3.2% (about 62px) | fade in / hard out | — |
| 4.50–5.10s | text label | 8AM-6PM ⏎ MON - FRI | black text, line height 2.2% (about 43px) | type-on / hard out | — |
| 4.50–4.80s | text label | Onhis | white text, black outline, line height 3.9% (about 75px) | hard in | — |
| 5.00–5.20s | text label | youcan | white text, black outline, line height 3.1% (about 60px) | hard in / hard out | — |
| 5.50–6.80s | text label · follows an object | 2HOUR | orange text, yellow outline, green box, line height 11.6% (about 222px) | hard in / hard out (bounces / changes colour midway) | — |
| 5.50–5.60s | text label | PARKING | green text, line height 5.6% (about 108px) | hard in / hard out | — |
| 5.50–6.60s | text label | park | black text, black outline, keywords highlighted in white, line height 6.8% (about 131px) | hard in / fade out (bounces / changes colour midway) | — |
| 6.00–6.90s | text label | 8 AM - 6 PM | black text, grey outline, line height 5.0% (about 96px) | hard in | — |
| 6.90–8.00s | text label | MUSIC | grey text, line height 1.6% (about 31px) | hard in / shrink out | — |
| 6.90–7.10s | text label | the parking | white text, black outline, line height 4.3% (about 83px) | hard out | — |
| 7.00–8.30s | text label | URANCE | grey text, black outline, line height 2.6% (about 50px) | pop / slide out | — |
| 7.20–7.60s | text label | warden | white text, black outline, line height 4.0% (about 76px) | fade in / hard out | — |
| 7.90–8.30s | text label | chalks | white text, black outline, line height 3.7% (about 70px) | hard in / hard out | — |
| 8.50–9.30s | text label | tire. | white text, black outline, line height 4.1% (about 79px) | fade in / hard out | click |
| 9.50–9.60s | text label | is | white text, black outline, line height 3.9% (about 75px) | hard in / hard out | — |
| 10.00–10.60s | text label | the car | white text, black outline, line height 4.0% (about 76px) | fade in / shrink out | — |
| 11.00–11.10s | text label | OVERSTAY | red text, white outline, bold, line height 1.6% (about 30px) | hard in / hard out | pop |
| 11.00–11.10s | text label | 2 HOUR ZONE | grey text, keywords highlighted in brown, line height 1.2% (about 22px) | hard in / hard out | — |
| 11.00–11.90s | text label | aticket. | white text, black outline, line height 3.9% (about 74px) | hard in / slide out | — |
| 11.50–11.60s | text label | OVERSTAY | white text, orange outline, line height 2.3% (about 44px) | hard in / hard out | pop |
| 11.50–11.60s | text label | ·2HOURZONE | grey text, keywords highlighted in black, line height 1.8% (about 35px) | hard in / hard out | — |
| 12.00–12.10s | text label | 2HOUR | grey text, line height 2.2% (about 42px) | hard in / hard out | — |
| 12.00–12.20s | text label | PARKING | grey text, keywords highlighted in green, line height 1.5% (about 28px) | hard in / hard out | — |
| 12.00–12.20s | text label | 8AM-6PM | green text, line height 1.1% (about 21px) | hard in / hard out | — |
| 12.00–12.20s | text label | MON-FRI | black text, line height 1.5% (about 28px) | hard in / hard out | — |
| 12.00–12.30s | text label | he never | white text, black outline, line height 4.1% (about 78px) | hard in / hard out | — |
| 12.50–12.60s | text label | 2HOUR ⏎ PARKING | green text, white outline, line height 2.4% (about 47px) | hard in / hard out | — |
| 12.50–12.60s | text label | 8AM-6PM | green text, keywords highlighted in black, line height 1.6% (about 30px) | hard in / hard out | — |
| 12.50–12.60s | text label | MON-FRI | grey text, keywords highlighted in black, line height 1.1% (about 21px) | hard in / hard out | — |
| 12.50–12.70s | text label | his | white text, black outline, line height 4.0% (about 76px) | hard in / hard out | — |
| 12.90–13.50s | text label | car. | white text, black outline, bold, line height 2.7% (about 51px) | hard in / hard out | — |
| 13.00–13.10s | text label | 2HOUR | green text, line height 3.5% (about 68px) | hard in / hard out | — |
| 13.00–13.10s | text label | PARKING | green text, line height 2.7% (about 51px) | hard in / hard out | — |
| 13.00–13.10s | text label | 8AM-6PM ⏎ MON -FRI | black text, green box, line height 1.6% (about 31px) | hard in / hard out | — |
| 13.50–13.60s | text label | mark, | white text, black outline, orange box, line height 3.8% (about 74px) | hard in / hard out | — |
| 13.90–14.20s | text label | no | white text, black outline, bold, line height 2.9% (about 55px) | hard in / hard out | — |
| 14.30–14.60s | text label | ticket, | white text, black outline, black box, line height 4.1% (about 78px) | hard out | — |
| 14.50–15.90s | text label | DELI | grey text, line height 1.5% (about 28px) | pop / hard out (bounces / changes colour midway) | pop |
| 15.00–15.80s | text label | he thinks. | white text, black outline, line height 3.4% (about 66px) | hard in / hard out | — |
| 16.00–16.40s | text label | colleague | white text, black outline, line height 4.7% (about 90px) | hard in / fade out | — |
| 16.40–16.90s | text label | watches | white text, black outline, line height 3.9% (about 75px) | fade in / hard out | — |
| 16.90–17.20s | text label | the window | white text, black outline, line height 4.1% (about 78px) | hard out | — |
| 17.50–18.30s | text label | above. | white text, black outline, line height 4.1% (about 78px) | hard in / hard out | pop |
| 18.50–18.70s | text label | just | white text, black outline, line height 4.2% (about 81px) | hard in / hard out | — |
| 18.90–19.70s | text label | the car?" | white text, black outline, line height 4.7% (about 90px) | fade out | — |
| 19.80–20.20s | text label | Heonly | white text, black outline, line height 4.1% (about 78px) | hard in / hard out | — |
| 21.00–21.60s | text label | nose: | white text, black outline, bold, line height 2.9% (about 55px) | hard in / fade out | — |
| 22.00–22.10s | text label | time | white text, black outline, line height 4.1% (about 79px) | hard in / hard out | — |
| 22.30–22.70s | text label | passes, | white text, black outline, line height 3.4% (about 65px) | hard in / hard out | — |
| 23.00–23.40s | text label | she | white text, black outline, line height 4.5% (about 85px) | hard in | — |
| 23.40–23.90s | text label | crouches | white text, black outline, line height 3.8% (about 74px) | hard out | — |
| 23.90–24.10s | text label | wheels, | white text, black outline, line height 4.6% (about 89px) | hard out | — |
| 24.70–25.10s | text label | no | white text, black outline, line height 3.1% (about 60px) | hard in / hard out | — |
| 25.50–25.80s | text label | chalk, | white text, black outline, line height 4.5% (about 87px) | hard in / fade out | — |
| 25.90–26.40s | text label | scribbles | white text, black outline, line height 3.8% (about 74px) | hard in / hard out | — |
| 26.50–27.50s | text label | notebook. | white text, black outline, line height 3.3% (about 64px) | hard out | ding |
| 27.50–27.60s | text label | Then | white text, black outline, line height 4.0% (about 76px) | hard in / hard out | pop |
| 27.90–28.10s | text label | walks | white text, black outline, line height 3.4% (about 66px) | hard in / hard out | — |
| 28.30–28.70s | text label | and | white text, black outline, line height 4.2% (about 81px) | shrink out | — |
| 29.00–29.10s | text label | no | white text, black outline, line height 3.1% (about 60px) | hard in / hard out | pop |
| 29.50–29.80s | text label | FFICES | yellow text, black outline, black box, line height 5.2% (about 99px) | hard in / fade out | — |
| 29.50–29.80s | text label | 214 | yellow text, black outline, line height 2.6% (about 50px) | hard in / fade out | — |
| 29.50–30.00s | text label | ticket. | white text, black outline, line height 4.1% (about 79px) | hard in | — |
| 29.90–30.10s | text label | HARDWARE | grey text, black outline, line height 3.0% (about 57px) | fade in / hard out | ding |
| 30.00–30.10s | text label | He even | white text, black outline, line height 4.3% (about 83px) | hard in / hard out | — |
| 30.50–30.60s | text label | scrubs | white text, black outline, line height 3.0% (about 59px) | hard in / hard out | — |
| 30.80–31.40s | text label | the wheels | white text, black outline, line height 3.6% (about 69px) | hard in / hard out | — |
| 31.50–32.10s | text label | shine. | white text, black outline, line height 3.6% (about 68px) | fade in / hard out | — |
| 32.30–32.60s | text label | Buton | white text, black outline, line height 4.1% (about 78px) | pop / hard out | — |
| 32.90–33.40s | text label | Friday, | white text, black outline, line height 5.3% (about 102px) | hard in / hard out | — |
| 33.00–33.10s | text label | FRIDAY | grey text, bold, line height 4.7% (about 90px) | hard in / hard out | — |
| 33.40–33.60s | text label | tucks | white text, black outline, line height 3.4% (about 65px) | hard in / hard out | — |
| 33.80–34.20s | text label | five | white text, black outline, line height 4.1% (about 79px) | fade in / hard out | — |
| 34.50–34.70s | text label | under | white text, black outline, line height 4.1% (about 78px) | hard in | — |
| 35.00–35.60s | text label · follows an object | FRIRSTAY | grey text, grey box, line height 9.6% (about 184px) | fade in / hard out | pop |
| 35.00–35.60s | text label · follows an object | WED | grey text, black outline, line height 2.7% (about 52px) | hard in / fade out | — |
| 35.00–35.60s | text label · follows an object | THU | black text, grey outline, line height 2.1% (about 41px) | slide in / fade out | — |
| 35.00–35.60s | text label | TUE | grey text, black outline, line height 3.2% (about 61px) | hard in | — |
| 35.00–35.60s | text label | MON | grey text, black outline, blue box, keywords highlighted in grey, line height 4.4% (about 85px) | hard in | — |
| 35.00–35.10s | text label | wiper, | white text, black outline, line height 4.7% (about 90px) | hard in / hard out | — |
| 35.10–35.60s | text label | one | white text, black outline, line height 3.2% (about 61px) | fade in / hard out | — |
| 35.50–35.80s | text label | -2H | black text, line height 2.0% (about 39px) | hard in | — |
| 35.50–35.80s | text label | -2H | black text, line height 2.7% (about 51px) | hard in / slide out | — |
| 35.50–36.40s | subtitle | 40.00 | grey text, keywords highlighted in black, line height 1.9% (about 37px) | hard in / hard out | — |
| 35.80–36.40s | text label | forevery | white text, black outline, line height 4.5% (about 85px) | hard in / hard out | ding |
| 36.00–36.40s | text label | 2 HOUR ZONE | black text, line height 7.1% (about 137px) | hard in / hard out | — |
| 36.00–36.10s | text label | PLATE | grey text, line height 1.6% (about 30px) | hard in | — |
| 36.00–36.10s | text label | PLATE | black text, line height 0.7% (about 13px) | hard in | — |
| 36.40–36.60s | text label | day. | white text, black outline, line height 5.1% (about 98px) | hard out | — |
| 37.00–39.50s | subtitle | HARDWARE | grey text, black outline, line height 2.7% (about 52px) | fade in / hard out | pop |
| 37.00–39.10s | styled text | OFFICES | grey text, line height 1.2% (about 24px) | pop / slide out | — |
| 37.00–37.20s | text label | "There's | white text, black outline, line height 4.5% (about 85px) | hard in | — |
| 37.40–37.90s | text label | chalk | white text, black outline, line height 3.7% (about 70px) | hard in / hard out | — |
| 37.90–38.50s | text label | onit!" | white text, black outline, line height 3.9% (about 75px) | hard in | — |
| 38.50–39.50s | text label | he shouts. | white text, black outline, line height 3.5% (about 67px) | hard in | — |
| 39.50–39.70s | text label | know, | white text, black outline, line height 4.1% (about 79px) | hard in / hard out | — |
| 39.70–40.20s | text label | says | white text, black outline, line height 3.8% (about 72px) | hard out | — |
| 40.40–40.70s | text label | the warden | white text, black outline, line height 3.8% (about 74px) | hard in / hard out | click |
| 41.00–41.10s | text label | turns | white text, black outline, line height 3.7% (about 70px) | hard in / hard out | ding |
| 41.30–41.90s | text label | notebook | white text, black outline, line height 3.8% (about 74px) | slide in / hard out | — |
| 41.90–42.30s | text label | around. | white text, black outline, line height 4.0% (about 76px) | hard in / hard out | — |
| 42.50–42.60s | text label | LTR | grey text, black outline, line height 1.9% (about 37px) | hard in / hard out | — |
| 42.50–42.60s | text label | LTR 482 | grey text, line height 1.3% (about 26px) | hard in / hard out | — |
| 42.50–42.60s | text label | BACK | white text, red outline, bold, line height 2.1% (about 41px) | hard in / hard out | — |
| 42.50–42.60s | text label | FRONT | grey text, keywords highlighted in black, line height 1.3% (about 26px) | hard in / hard out | — |
| 42.50–42.60s | text label | 10:00 | white text, line height 1.6% (about 30px) | hard in / hard out | — |

</details>

**Stickers / GIFs / picture-in-picture**

| Time | Kind | Position | Motion | Confidence | Crop |
|---|---|---|---|---|---|
| 2.10–4.50s | animated sticker / GIF | x65% y14% w25% h6% | animated | medium (unchanged across a cut) | ![sticker_01](packaging/sticker_01.jpg) |
| 12.10–15.80s | animated sticker / GIF | x30% y71% w25% h6% | animated | medium (unchanged across a cut) | ![sticker_02](packaging/sticker_02.jpg) |
| 20.30–22.00s | animated sticker / GIF | x45% y74% w20% h6% | animated | medium (unchanged across a cut) | ![sticker_03](packaging/sticker_03.jpg) |
| 29.60–32.80s | animated sticker / GIF | x30% y86% w20% h9% | animated | medium (unchanged across a cut) | ![sticker_04](packaging/sticker_04.jpg) |
| 62.00–64.40s | animated sticker / GIF | x30% y34% w15% h11% | animated | medium (unchanged across a cut) | ![sticker_05](packaging/sticker_05.jpg) |

<details class="ref"><summary>placed by spoken line (13; with new wording place each on its line, not the old second)</summary>

| Time | Layer | Spoken line |
|---|---|---|
| 37.00s | styled text "OFFICES" | 0.0s into "HARDWARE" |
| 42.50s | text label "LTR 482" | 0.5s before "LTR 482", on "ltr482" |
| 42.50s | styled text "222222222222" | 0.5s before "LTR 482" |
| 43.50s | text label "LTR 482" | 0.4s after "LTR 482", on "ltr482" |
| 45.00s | styled text "FRONT" | 0.0s into "10:00 12:00 2:00 4" |
| 45.00s | text label "10:00 12:00 2:" | 0.0s into "10:00 12:00 2:00 4", on "10001200200400" |
| 45.10s | text label "10:00 12:0Q 2:" | 0.0s after "10:00 12:00 2:00 4", on "1000120" |
| 45.10s | text label "12:00" | 0.0s after "10:00 12:00 2:00 4", on "1200" |
| 45.20s | text label "10:00" | 0.1s after "10:00 12:00 2:00 4", on "1000" |
| 45.50s | counter "2222222222222" | 0.4s after "10:00 12:00 2:00 4" |
| 46.00s | styled text "FRONT" | 0.9s after "10:00 12:00 2:00 4" |
| 46.00s | counter "22222222222222" | 0.9s after "10:00 12:00 2:00 4" |
| 62.00s | animated sticker / GIF | 0.4s after "CAFE" |

</details>

- Remake: import `packaging/subtitles.srt` into your editor and replace the words; styled version in `packaging/overlays.ass`; find matching stickers and GIFs in an asset library

## Sound

**Voice**

- male-leaning
- Source: TTS voice-over
- Remake: TTS voice-over: CapCut text-to-speech or another TTS tool, with a similar voice and pace

**Sound effects** (29 hits, 15 distinct sounds)

<details class="ref"><summary>all 15 distinct effects (with audio)</summary>

| Sound | Listen | Type | Times used | At | On screen |
|---|---|---|---|---|---|
| F1 | [listen](sfx/sfx_01.wav) | ding | 1 | 0.1s | text label "ICE" appears |
| F2 | [listen](sfx/sfx_02.wav) | pop | 1 | 1.5s | text label "tire" appears |
| F3 | [listen](sfx/sfx_03.wav) | pop | 6 | 2.4s, 11.7s, 14.5s, 27.7s, 44.9s, 58.1s | text label "then" appears; text label "OVERSTAY" appears; text label "DELI" appears |
| F4 | [listen](sfx/sfx_04.wav) | pop | 6 | 2.9s, 11.2s, 29.1s, 31.9s, 37.1s, 48.5s | text label "OFFCES" appears; text label "OVERSTAY" appears; text label "no" appears |
| F5 | [listen](sfx/sfx_05.wav) | pop | 1 | 4.0s | — |
| F6 | [listen](sfx/sfx_06.wav) | click | 2 | 8.4s, 40.3s | text label "tire." appears; text label "the warden" appears |
| F7 | [listen](sfx/sfx_07.wav) | ding | 2 | 10.4s, 45.4s | cut; counter "2222222222222" appears |
| F8 | [listen](sfx/sfx_08.wav) | pop | 1 | 17.4s | text label "above." appears |
| F9 | [listen](sfx/sfx_09.wav) | ding | 1 | 26.4s | text label "notebook." appears |
| F10 | [listen](sfx/sfx_10.wav) | ding | 2 | 29.8s, 40.9s | text label "HARDWARE" appears; text label "turns" appears |
| F11 | [listen](sfx/sfx_11.wav) | pop | 1 | 35.0s | text label "FRIRSTAY" appears |
| F12 | [listen](sfx/sfx_12.wav) | ding | 1 | 35.7s | text label "forevery" appears |
| F13 | [listen](sfx/sfx_13.wav) | click | 2 | 43.8s, 44.4s | text label "BACK" appears |
| F14 | [listen](sfx/sfx_14.wav) | pop | 1 | 58.7s | text label "instead" appears |
| F15 | [listen](sfx/sfx_15.wav) | pop | 1 | 63.2s | text label "wheel" appears |

</details>

- Remake: play each sound, find a similar one in your editor's library and place it at the times under “At”

**Listen to the tracks**

- voice: [stems/vocals.wav](stems/vocals.wav)

<details class="ref"><summary>Sound measurements and evidence</summary>

![audio](audio.png)

- Loudness -17.1 dBFS, peak -2.4 dBFS
- sound runs across cuts, laid in post as one bed (background changes 5.7dB at cuts vs 4.6dB within shots)
- Voice on 65% of the duration, pitch about 139.6Hz
- Voice source: TTS voice-over (TTS voice-over 64%, human recording 27%, native dialogue from the AI video model 9%)
  - Voice and background sound run across cuts: the voice-over was laid on separately in post (TTS or a human voice-over)

</details>

## Open questions

- The VLM did not run (No VLM; live action / AI / 3D are told apart from pixel statistics only, so confidence is limited. An agent that can see images: run rea-video review, look at each shot and merge with apply-review; otherwise configure a VLM: set GEMINI_API_KEY to use Gemini directly; for another multimodal model (GPT-4o, Doubao, Qwen-VL...), set REA_VLM_BASE_URL, REA_VLM_API_KEY and REA_VLM_MODEL. Then rerun with --vlm): live action / AI / 3D is decided by signal forensics alone; configure a multimodal model and rerun with --vlm, or have an agent review the frames
- Shot #1 (0.0–2.0s): Live action / stop motion or AI, to confirm: no AIGC label; 24fps-source marks appear in AI video, stop motion and cinema-camera footage alike
- Shot #2 (2.0–2.8s): 3D render at only 49% confidence, runner-up code / template render
- Shot #3 (2.8–4.6s): 3D render at only 50% confidence, runner-up code / template render
- Shot #4 (4.6–6.9s): 3D render at only 43% confidence, runner-up AI-generated video
- Shot #5 (6.9–8.4s): Live action or AI, to confirm by an image model: no VLM or image-reading agent has looked at the frames yet, and frame rate, noise and device tags can all be changed by frame interpolation, re-encodes or a phone export
- Shot #6 (8.4–9.3s): Live action / stop motion or AI, to confirm: no AIGC label; 24fps-source marks appear in AI video, stop motion and cinema-camera footage alike
- Shot #7 (9.3–10.4s): 3D render at only 40% confidence, runner-up AI-generated video
- Shot #8 (10.4–11.0s): code / template render at only 52% confidence, runner-up 3D render
- Shot #9 (11.0–12.0s): 3D render at only 49% confidence, runner-up code / template render
- Shot #10 (12.0–13.7s): 3D render at only 35% confidence, runner-up AI-generated video
- Shot #11 (13.7–15.9s): Live action / stop motion or AI, to confirm: no AIGC label; 24fps-source marks appear in AI video, stop motion and cinema-camera footage alike
- Shot #12 (15.9–17.2s): photo / image: real material or generated, to confirm
- Shot #13 (17.2–18.3s): 3D render at only 48% confidence, runner-up AI-generated video
- Shot #15 (20.2–21.5s): photo / image: real material or generated, to confirm
- Shot #16 (21.5–22.1s): Live action / stop motion or AI, to confirm: no AIGC label; 24fps-source marks appear in AI video, stop motion and cinema-camera footage alike
- Shot #17 (22.1–24.1s): Live action / stop motion or AI, to confirm: no AIGC label; 24fps-source marks appear in AI video, stop motion and cinema-camera footage alike
- Shot #18 (24.1–28.8s): Live action / stop motion or AI, to confirm: no AIGC label; 24fps-source marks appear in AI video, stop motion and cinema-camera footage alike
- Shot #19 (28.8–29.5s): 3D render at only 48% confidence, runner-up AI-generated video
- Shot #20 (29.5–30.1s): Live action / stop motion or AI, to confirm: no AIGC label; 24fps-source marks appear in AI video, stop motion and cinema-camera footage alike
- Shot #21 (30.1–32.9s): Live action / stop motion or AI, to confirm: no AIGC label; 24fps-source marks appear in AI video, stop motion and cinema-camera footage alike
- Shot #23 (33.6–36.4s): 3D render at only 56% confidence, runner-up code / template render
- Shot #25 (37.2–39.5s): Live action / stop motion or AI, to confirm: no AIGC label; 24fps-source marks appear in AI video, stop motion and cinema-camera footage alike
- Shot #26 (39.5–47.6s): Live action / stop motion or AI, to confirm: no AIGC label; 24fps-source marks appear in AI video, stop motion and cinema-camera footage alike
- Shot #27 (47.6–50.9s): 3D render at only 57% confidence, runner-up code / template render
- Shot #28 (50.9–53.0s): 3D render at only 52% confidence, runner-up AI-generated video
- Shot #29 (53.0–53.9s): photo / image: real material or generated, to confirm
- Shot #30 (53.9–55.2s): 3D render at only 53% confidence, runner-up AI-generated video
- Shot #31 (55.2–57.3s): 3D render at only 41% confidence, runner-up AI-generated video
- Shot #32 (57.3–59.2s): 3D render at only 49% confidence, runner-up code / template render
- Shot #33 (59.2–60.9s): photo / image: real material or generated, to confirm
- Shot #34 (60.9–61.9s): 3D render at only 40% confidence, runner-up AI-generated video
- Shot #35 (61.9–62.5s): 3D render at only 51% confidence, runner-up code / template render
- Shot #36 (62.5–64.5s): 3D render at only 45% confidence, runner-up AI-generated video
- No AI listened to the soundtrack: real voice versus TTS is inferred from the waveform; the effects were found on the separated effects track and their types are estimated from the sound. Play the stems and each effect under “Sound” to check

# Part two · Remake plan

Planned for **MiniMax H3 / H3 Max**: ≤15 s per call, several shots per call, takes reference video (3 clips, ≤15 s in all), ≤9 reference images, first / last frame, native sound. Name another model and the split, lengths and prompts are redone for it.

## Remake it yourself: do it in this order

Copy the method and the rhythm, not the pictures: keep what each part does and fill it with your own content and material.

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

### Shoot

Shoot every shot of one scene before moving to the next; within a scene, shoot the wider sizes first and the close-ups last so the lighting is set only once. Leave about 1s of handle at both ends of every take.

**S1**: shots #5 (1.57s on screen)
- Lighting: three-quarter key + fill (standard set-up), key light frame right, three-quarter front, neutral (about 5000K)
- Setup medium close-up · moving camera (gimbal / handheld pan) · push-in: shots #5, 1.57s on screen, shoot about 3.6s

Gear (inferred from the measured light):
- key: LED + softbox from 45° high on one side of the desk
- white card / bounce board as fill on the other side
- optional: a rim light from behind for edge

### AI generation

**8 generations, 55 s in total**

> ⚠️ G1, G2, G3, G4, G5, G6, G7, G8: the prompts are the tool's drafts, already in MiniMax H3 / H3 Max's layout. Check them against the model's conventions and good prompts for similar shots, then put the finals into `remake/prompts.json` and have the agent check the format.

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

<details class="ref"><summary>Why it is split this way</summary>

- Grouping: consecutive shots share a call where they fit, ≤10s per call, ≤4 shots; a long stretch is cut at a scene change first
- Inputs: the model also takes reference video, but key frames are used here: one key frame per shot fixes composition and look, swapped-in things get their own images
- Audio: the model can generate action sound effects and ambience along with the picture; voice-over is better done as separate TTS and mixed in, so copy and timing stay editable
- Packaging: the text label, sticker, subtitle, styled text, counter on the generated shots is post-production packaging: keep it out of the prompts (erased from source references) and lay it back on from the packaging timeline after generation

</details>

<details><summary>Frames to make first (29)</summary>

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

</details>

<details><summary>G1 · shots #1–#4 · 6.9s</summary>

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

</details>

<details><summary>G2 · shots #6, #7, #9, #10 · 4.6s</summary>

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

</details>

<details><summary>G3 · shots #11, #13, #16, #17 · 5.9s</summary>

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

</details>

<details><summary>G4 · shots #18–#21 · 8.8s</summary>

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

</details>

<details><summary>G5 · shots #22–#25 · 6.7s</summary>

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

</details>

<details><summary>G6 · shots #26 · 8.1s</summary>

- reference images: source frames of shots #26 (subtitles erased)

Draft prompt (in MiniMax H3 / H3 Max's layout; check it and put the final into remake/prompts.json before generating):

```text
integrated_multimodal_description: Generate the shots below in order in one go, hard cuts between them; each shot takes composition, size and camera from its source frame image. Vertical 9:16; soft frontal light, cool tones, background slightly soft.
[Shot 1] (no description: write one in the image review) (composition: <Picture 1>)
overall_soundscape: Only the natural sounds of the actions on screen.
non_diegetic_music: N/A
```

</details>

<details><summary>G7 · shots #27, #28, #30, #31 · 8.8s</summary>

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

</details>

<details><summary>G8 · shots #32, #34–#36 · 5.6s</summary>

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

</details>

<details><summary>Prompt guides for MiniMax H3 / H3 Max</summary>

- https://huggingface.co/MiniMaxAI/MiniMax-H3/raw/main/docs/VIDEO_PROMPT_WRITING_GUIDE_base_en.md
- https://huggingface.co/MiniMaxAI/MiniMax-H3/raw/main/docs/VIDEO_PROMPT_WRITING_GUIDE_ref_en.md
- https://platform.minimax.io/docs/api-reference/video-generation-v2-create
- https://docs.comfy.org/tutorials/video/minimax/minimax-h3-prompt-guide.md
- https://github.com/MiniMax-AI/MiniMax-H3/blob/main/skills/h3-prompt-writing/SKILL.md
- https://fuser.studio/articles/minimax-h3-prompt-guide
- https://fal.ai/learn/devs/minimax-h3-prompting-guide

</details>

### Code build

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

<details class="ref"><summary>Motion #8 10.4–11.0s · 0 events</summary>

![#8 10.4–11.0s](shots/shot_008_strip.jpg)

- Ground #b7afa0; other main colours #804433 #642f22 #977c6b #836050; drawn layer #cdc7b9 #bdb4a2 #aa907d #23191f
- Continuous layer: 1% of the frame moves through the whole shot (x 24%–51%, y 36%–64%), e.g. drifting gradients, particle flow, breathing glow

</details>

### Local rebuild

- #12 still image + pan/zoom 1.3s; #14 still image + pan/zoom 2.0s; #15 still image + pan/zoom 1.3s; #29 still image + pan/zoom 0.9s; #33 still image + pan/zoom 1.6s: one image + the measured zoom / pan parameters, rendered straight from ffmpeg

### Edit

- Cut in the order and lengths of the shot list
- Rhythm: 32.6 cuts per minute, 1.57s average live-action shot; 1 camera set-up(s) / location(s); 0 jump cut(s) and 0 punch-in(s) within the same set-up; inserts (screenshots / screen recordings / cards / stock) take 98%; transitions cut×32, dissolve×3

**Transitions**

| Time | Into shot | Transition |
|---|---|---|
| 9.3–9.6s | #7 | dissolve, 0.3s |
| 53.9–54.5s | #30 | dissolve, 0.6s |
| 55.2–55.4s | #31 | dissolve, 0.2s |

## Appendix

### Shot by shot

Each shot has two parts: what is visible on screen, and how the tools infer it was made (with the basis); remake prompts last. Folded by default.

<details class="ref"><summary>#1 00:00.000–00:02.033 · AI-generated video + code / editor overlays (subtitles, static graphics)</summary>

![shot_001](shots/shot_001.jpg)

**Visible on screen** (check against the frames)
- Framing / light: medium close-up; centred; camera push-in; key light frontal (from the camera side; both sides of the subject about equally bright); hard light (sharp shadow edge); cool tone
- Text track (subtitle/bottom): He wiped / off / car / tire
- Text track (subtitle/middle): 12 / 11
- Text track (title/top): CE / OFFICES / ICE

**How it was made, as inferred by the tools** (inferred, not seen)
- Inference: AI-generated video 33%, live action 27%, 3D render 26% (deterministic)
- ⚠️ To confirm: Live action / stop motion or AI, to confirm: no AIGC label; 24fps-source marks appear in AI video, stop motion and cinema-camera footage alike
- Material: AI-generated
- Basis (tool measurements, not necessarily visible to the eye):
  - Photographic texture: noise σ=0.27, 191 colours, 22% flat blocks
  - Platform transcode (YouTube) has compressed the sensor noise away: noise cues no longer apply, live action vs AI rests on frame rate and picture content

- Remake: Source is AI-generated: remake it with a video model; which shots share a call and what it is fed (the source clip, keyframes or first / last frames) depend on the chosen model, see the generation units in the remake plan

</details>

<details class="ref"><summary>#2 00:02.033–00:02.767 · 3D render + code / editor overlays (text labels, animated sticker / GIF)</summary>

![shot_002](shots/shot_002.jpg)

**Visible on screen** (check against the frames)
- Framing / light: medium close-up; centred; camera push-in; key light frontal (from the camera side; both sides of the subject about equally bright); soft light (almost no lit / shadow edge); warm tone
- Text track (text/bottom): then
- Text track (text/middle): 10

**How it was made, as inferred by the tools** (inferred, not seen)
- Inference: 3D render 49%, code / template render 17%, AI-generated video 15% (deterministic)
- Material: rendered by the creator
- Basis (tool measurements, not necessarily visible to the eye):
  - Rendered texture: 20% flat colour blocks, 95% of pixels use only 65 colours, 61% axis-aligned edges
  - Platform transcode (YouTube) has compressed the sensor noise away: noise cues no longer apply, live action vs AI rests on frame rate and picture content

- Remake: 3D render: a video model gives an approximation (see the generation units); for precise multiple angles, model in 3D and render in Blender

</details>

<details class="ref"><summary>#3 00:02.767–00:04.633 · 3D render + code / editor overlays (subtitles, title, animated sticker / GIF)</summary>

![shot_003](shots/shot_003.jpg)

**Visible on screen** (check against the frames)
- Framing / light: medium close-up; right of centre; camera push-in; key light frontal (from the camera side; both sides of the subject about equally bright); soft light (almost no lit / shadow edge); neutral tone
- Text track (subtitle/bottom): ran / office. / Onhis
- Text track (subtitle/middle): 2HOUR / PARKING
- Text track (subtitle/middle): 8AM-6PM / MON - FRI
- Text track (title/top): OFFCES

**How it was made, as inferred by the tools** (inferred, not seen)
- Inference: 3D render 50%, code / template render 17%, AI-generated video 15% (deterministic)
- Material: rendered by the creator
- Basis (tool measurements, not necessarily visible to the eye):
  - Rendered texture: 23% flat colour blocks, 95% of pixels use only 76 colours, 54% axis-aligned edges
  - Platform transcode (YouTube) has compressed the sensor noise away: noise cues no longer apply, live action vs AI rests on frame rate and picture content

- Remake: 3D render: a video model gives an approximation (see the generation units); for precise multiple angles, model in 3D and render in Blender

</details>

<details class="ref"><summary>#4 00:04.633–00:06.867 · 3D render + code / editor overlays (subtitles, text labels)</summary>

![shot_004](shots/shot_004.jpg)

**Visible on screen** (check against the frames)
- Framing / light: medium shot; centred; camera push-in; key light frontal (from the camera side; both sides of the subject about equally bright); soft light (almost no lit / shadow edge); cool tone
- Text on objects in the scene (not subtitles): 8 AM - 6 PM, MON - FRI, 2HOUR
- Text track (subtitle/bottom): youcan / park / MofortwFRI / MOourSsFRI
- Text track (subtitle/middle): 2HOUR / PARKING
- Text track (subtitle/middle): 8 AM - 6 PM / MON - FRI / 2HOUR
- Text track (text/middle): PARKING

**How it was made, as inferred by the tools** (inferred, not seen)
- Inference: 3D render 43%, AI-generated video 19%, live action 16% (deterministic)
- Material: rendered by the creator
- Basis (tool measurements, not necessarily visible to the eye):
  - Platform transcode (YouTube) has compressed the sensor noise away: noise cues no longer apply, live action vs AI rests on frame rate and picture content

- Remake: 3D render: a video model gives an approximation (see the generation units); for precise multiple angles, model in 3D and render in Blender

</details>

<details class="ref"><summary>#5 00:06.867–00:08.433 · live action + code / editor overlays (subtitles, static graphics); brings in real material (live footage (whether it is filmed at all, and own footage or a film / drama clip, confirm by looking))</summary>

![shot_005](shots/shot_005.jpg)

**Visible on screen** (check against the frames)
- Camera / lighting: medium close-up; moving camera (gimbal / handheld pan); three-quarter key + fill (standard set-up); key light frame right, three-quarter front; lighting ratio about 1.8:1 (0.9 stops); soft light (wide lit-to-shadow ramp)
- Text track (subtitle/bottom): the parking / warden / chalks
- Text track (subtitle/middle): URANCE / MUSIC / JRANCE

**How it was made, as inferred by the tools** (inferred, not seen)
- Inference: live action 43%, AI-generated video 39%, 3D render 7% (deterministic)
- ⚠️ To confirm: Live action or AI, to confirm by an image model: no VLM or image-reading agent has looked at the frames yet, and frame rate, noise and device tags can all be changed by frame interpolation, re-encodes or a phone export
- Material: the user's real material (whether it is filmed at all, and own footage or a film / drama clip, confirm by looking): live footage (whether it is filmed at all, and own footage or a film / drama clip, confirm by looking)
- Basis (tool measurements, not necessarily visible to the eye):
  - Photographic texture: noise σ=0.96, 163 colours, 9% flat blocks

- Remake: Source is live action: reshoot per the shooting plan (shot size / camera setup / lighting); it can also be remade with AI instead; real material the user must supply: live footage (whether it is filmed at all, and own footage or a film / drama clip, confirm by looking) (whole frame)

</details>

<details class="ref"><summary>#6 00:08.433–00:09.333 · AI-generated video + code / editor overlays (text labels, static graphics)</summary>

![shot_006](shots/shot_006.jpg)

**Visible on screen** (check against the frames)
- Framing / light: medium shot; centred; camera push-in; key light frontal (from the camera side; both sides of the subject about equally bright); soft light (almost no lit / shadow edge); cool tone
- Text track (text/bottom): tire.

**How it was made, as inferred by the tools** (inferred, not seen)
- Inference: AI-generated video 41%, live action 34%, 3D render 13% (deterministic)
- ⚠️ To confirm: Live action / stop motion or AI, to confirm: no AIGC label; 24fps-source marks appear in AI video, stop motion and cinema-camera footage alike
- Material: AI-generated
- Basis (tool measurements, not necessarily visible to the eye):
  - Photographic texture: noise σ=0.41, 171 colours, 15% flat blocks
  - Platform transcode (YouTube) has compressed the sensor noise away: noise cues no longer apply, live action vs AI rests on frame rate and picture content

- Remake: Source is AI-generated: remake it with a video model; which shots share a call and what it is fed (the source clip, keyframes or first / last frames) depend on the chosen model, see the generation units in the remake plan

</details>

<details class="ref"><summary>#7 00:09.333–00:10.367 · 3D render + code / editor overlays (subtitles)</summary>

![shot_007](shots/shot_007.jpg)

**Visible on screen** (check against the frames)
- Framing / light: medium close-up; centred; camera push-in; key light frontal (from the camera side; both sides of the subject about equally bright); soft light (almost no lit / shadow edge); neutral tone
- Text track (subtitle/bottom): is / there

**How it was made, as inferred by the tools** (inferred, not seen)
- Inference: 3D render 40%, AI-generated video 22%, live action 18% (deterministic)
- Material: rendered by the creator
- Basis (tool measurements, not necessarily visible to the eye):
  - Platform transcode (YouTube) has compressed the sensor noise away: noise cues no longer apply, live action vs AI rests on frame rate and picture content

- Remake: 3D render: a video model gives an approximation (see the generation units); for precise multiple angles, model in 3D and render in Blender

</details>

<details class="ref"><summary>#8 00:10.367–00:10.967 · code / template render</summary>

![shot_008](shots/shot_008.jpg)

**Visible on screen** (check against the frames)
- Text track (text in the picture/bottom): the car

**How it was made, as inferred by the tools** (inferred, not seen)
- Inference: code / template render 52%, 3D render 16%, AI-generated video 14% (deterministic)
- Material: rendered by the creator
- Basis (tool measurements, not necessarily visible to the eye):
  - Rendered texture: 19% flat colour blocks, 95% of pixels use only 65 colours, 61% axis-aligned edges
  - 96% of background pixels never change frame to frame while local elements move: 2D compositing / code-driven motion graphics
  - Platform transcode (YouTube) has compressed the sensor noise away: noise cues no longer apply, live action vs AI rests on frame rate and picture content

- Remake: Code render: have a strong coding model (such as Claude Opus 5.5 or later, or the Gemini 4 series) rebuild it in code from the rhythm, key frames and layout, optionally on an HTML video framework such as HyperFrames or Remotion; 100% controllable, no video model needed

</details>

<details class="ref"><summary>#9 00:10.967–00:12.033 · 3D render + code / editor overlays (subtitles)</summary>

![shot_009](shots/shot_009.jpg)

**Visible on screen** (check against the frames)
- Framing / light: medium shot; right of centre; camera push-in; key light frontal (from the camera side; both sides of the subject about equally bright); soft light (wide lit-to-shadow ramp); cool tone
- Text track (subtitle/bottom): aticket. / he never
- Text track (subtitle/middle): OVERSTAY / 2 HOUR ZONE / 2HOUR / PARKING
- Text track (subtitle/middle): OVERSTAY / ·2HOURZONE

**How it was made, as inferred by the tools** (inferred, not seen)
- Inference: 3D render 49%, code / template render 18%, AI-generated video 15% (deterministic)
- Material: rendered by the creator
- Basis (tool measurements, not necessarily visible to the eye):
  - Rendered texture: 40% flat colour blocks, 95% of pixels use only 164 colours, 44% axis-aligned edges
  - Platform transcode (YouTube) has compressed the sensor noise away: noise cues no longer apply, live action vs AI rests on frame rate and picture content

- Remake: 3D render: a video model gives an approximation (see the generation units); for precise multiple angles, model in 3D and render in Blender

</details>

<details class="ref"><summary>#10 00:12.033–00:13.667 · 3D render + code / editor overlays (subtitles, text labels, title, animated sticker / GIF)</summary>

![shot_010](shots/shot_010.jpg)

**Visible on screen** (check against the frames)
- Framing / light: medium shot; centred; camera push-in; key light frontal (from the camera side; both sides of the subject about equally bright); soft light (wide lit-to-shadow ramp); cool tone
- Text track (subtitle/bottom): his / car. / mark,
- Text track (subtitle/middle): 2HOUR / PARKING / 8AM-6PM
- Text track (text/middle): MON-FRI
- Text track (title/top): 2HOUR / PARKING

**How it was made, as inferred by the tools** (inferred, not seen)
- Inference: 3D render 35%, AI-generated video 25%, live action 20% (deterministic)
- Material: rendered by the creator
- Basis (tool measurements, not necessarily visible to the eye):
  - Platform transcode (YouTube) has compressed the sensor noise away: noise cues no longer apply, live action vs AI rests on frame rate and picture content

- Remake: 3D render: a video model gives an approximation (see the generation units); for precise multiple angles, model in 3D and render in Blender

</details>

<details class="ref"><summary>#11 00:13.667–00:15.933 · AI-generated video + code / editor overlays (subtitles, text labels, animated sticker / GIF)</summary>

![shot_011](shots/shot_011.jpg)

**Visible on screen** (check against the frames)
- Framing / light: medium close-up; centred; camera push-in; key light frame left, three-quarter front; medium-soft; cool tone
- Text track (subtitle/bottom): no / ticket, / he thinks.
- Text track (text/middle): DELI

**How it was made, as inferred by the tools** (inferred, not seen)
- Inference: AI-generated video 43%, live action 35%, 3D render 11% (deterministic)
- ⚠️ To confirm: Live action / stop motion or AI, to confirm: no AIGC label; 24fps-source marks appear in AI video, stop motion and cinema-camera footage alike
- Material: AI-generated
- Basis (tool measurements, not necessarily visible to the eye):
  - Photographic texture: noise σ=0.63, 189 colours, 14% flat blocks
  - Platform transcode (YouTube) has compressed the sensor noise away: noise cues no longer apply, live action vs AI rests on frame rate and picture content

- Remake: Source is AI-generated: remake it with a video model; which shots share a call and what it is fed (the source clip, keyframes or first / last frames) depend on the chosen model, see the generation units in the remake plan

</details>

<details class="ref"><summary>#12 00:15.933–00:17.233 · still image + pan/zoom + code / editor overlays (subtitles, static graphics)</summary>

![shot_012](shots/shot_012.jpg)

**Visible on screen** (check against the frames)
- Text track (subtitle/bottom): colleague / watches / the window

**How it was made, as inferred by the tools** (inferred, not seen)
- Inference: still image + pan/zoom 81%, AI-generated video 11%, screen recording / screenshot 3% (deterministic)
- Still source: unknown
- Material: to confirm; real or not, to confirm: photo / image
- Basis (tool measurements, not necessarily visible to the eye):
  - Whole frame moves as one rigid transform (100% inliers, 0.06px residual, no local motion) → pan/zoom on a still image: zoom +4.8%/s, pan 24px/s
  - Platform transcode (YouTube) has compressed the sensor noise away: noise cues no longer apply, live action vs AI rests on frame rate and picture content

- Remake: Still-image move: one image + the measured zoom / pan parameters, reproduced exactly with local ffmpeg

</details>

<details class="ref"><summary>#13 00:17.233–00:18.267 · 3D render + code / editor overlays (text labels, static graphics)</summary>

![shot_013](shots/shot_013.jpg)

**Visible on screen** (check against the frames)
- Framing / light: medium shot; centred; camera push-in; key light frame left, three-quarter front; hard light (sharp shadow edge); cool tone
- Text track (text/bottom): above.

**How it was made, as inferred by the tools** (inferred, not seen)
- Inference: 3D render 48%, AI-generated video 19%, live action 15% (deterministic)
- Material: rendered by the creator
- Basis (tool measurements, not necessarily visible to the eye):
  - Platform transcode (YouTube) has compressed the sensor noise away: noise cues no longer apply, live action vs AI rests on frame rate and picture content

- Remake: 3D render: a video model gives an approximation (see the generation units); for precise multiple angles, model in 3D and render in Blender

</details>

<details class="ref"><summary>#14 00:18.267–00:20.233 · still image + pan/zoom (designed / rendered graphic) + code / editor overlays (subtitles)</summary>

![shot_014](shots/shot_014.jpg)

**Visible on screen** (check against the frames)
- Text track (subtitle/bottom): just / the car?" / Heonly

**How it was made, as inferred by the tools** (inferred, not seen)
- Inference: still image + pan/zoom 74%, AI-generated video 15%, screen recording / screenshot 4% (deterministic)
- Still source: graphic
- Material: rendered by the creator
- Basis (tool measurements, not necessarily visible to the eye):
  - Whole frame moves as one rigid transform (97% inliers, 0.06px residual, no local motion) → pan/zoom on a still image: zoom +5.1%/s, pan 25px/s
  - Rendered texture: 39% flat colour blocks, 95% of pixels use only 86 colours, 58% axis-aligned edges
  - Platform transcode (YouTube) has compressed the sensor noise away: noise cues no longer apply, live action vs AI rests on frame rate and picture content

- Remake: Still-image move: one image + the measured zoom / pan parameters, reproduced exactly with local ffmpeg

</details>

<details class="ref"><summary>#15 00:20.233–00:21.500 · still image + pan/zoom + code / editor overlays (text labels, animated sticker / GIF)</summary>

![shot_015](shots/shot_015.jpg)

**Visible on screen** (check against the frames)
- Text track (text/bottom): nose:

**How it was made, as inferred by the tools** (inferred, not seen)
- Inference: still image + pan/zoom 74%, AI-generated video 16%, screen recording / screenshot 3% (deterministic)
- Still source: unknown
- Material: to confirm; real or not, to confirm: photo / image
- Basis (tool measurements, not necessarily visible to the eye):
  - Whole frame moves as one rigid transform (99% inliers, 0.05px residual, no local motion) → pan/zoom on a still image: zoom +3.8%/s, pan 18px/s
  - Platform transcode (YouTube) has compressed the sensor noise away: noise cues no longer apply, live action vs AI rests on frame rate and picture content

- Remake: Still-image move: one image + the measured zoom / pan parameters, reproduced exactly with local ffmpeg

</details>

<details class="ref"><summary>#16 00:21.500–00:22.067 · AI-generated video + code / editor overlays (subtitles, animated sticker / GIF)</summary>

![shot_016](shots/shot_016.jpg)

**Visible on screen** (check against the frames)
- Framing / light: medium close-up; centred; camera push-in; key light frontal (from the camera side; both sides of the subject about equally bright); soft light (almost no lit / shadow edge); neutral tone
- Text track (subtitle/bottom): nose. / time

**How it was made, as inferred by the tools** (inferred, not seen)
- Inference: AI-generated video 33%, live action 27%, 3D render 24% (deterministic)
- ⚠️ To confirm: Live action / stop motion or AI, to confirm: no AIGC label; 24fps-source marks appear in AI video, stop motion and cinema-camera footage alike
- Material: AI-generated
- Basis (tool measurements, not necessarily visible to the eye):
  - A face covers 11% of the frame and appears in 67% of sampled frames: a close-up of a person, flat colour blocks mostly come from walls / clothing, rendered-texture cues down-weighted
  - Photographic texture: noise σ=0.04, 85 colours, 42% flat blocks
  - Platform transcode (YouTube) has compressed the sensor noise away: noise cues no longer apply, live action vs AI rests on frame rate and picture content

- Remake: Source is AI-generated: remake it with a video model; which shots share a call and what it is fed (the source clip, keyframes or first / last frames) depend on the chosen model, see the generation units in the remake plan

</details>

<details class="ref"><summary>#17 00:22.067–00:24.100 · AI-generated video + code / editor overlays (subtitles, static graphics)</summary>

![shot_017](shots/shot_017.jpg)

**Visible on screen** (check against the frames)
- Framing / light: medium shot; centred; camera push-in; key light frontal (from the camera side; both sides of the subject about equally bright); soft light (almost no lit / shadow edge); cool tone
- Text track (subtitle/bottom): passes, / she / crouches / wheels,

**How it was made, as inferred by the tools** (inferred, not seen)
- Inference: AI-generated video 42%, live action 35%, 3D render 12% (deterministic)
- ⚠️ To confirm: Live action / stop motion or AI, to confirm: no AIGC label; 24fps-source marks appear in AI video, stop motion and cinema-camera footage alike
- Material: AI-generated
- Basis (tool measurements, not necessarily visible to the eye):
  - Photographic texture: noise σ=0.64, 199 colours, 14% flat blocks
  - Platform transcode (YouTube) has compressed the sensor noise away: noise cues no longer apply, live action vs AI rests on frame rate and picture content

- Remake: Source is AI-generated: remake it with a video model; which shots share a call and what it is fed (the source clip, keyframes or first / last frames) depend on the chosen model, see the generation units in the remake plan

</details>

<details class="ref"><summary>#18 00:24.100–00:28.800 · AI-generated video + code / editor overlays (subtitles)</summary>

![shot_018](shots/shot_018.jpg)

**Visible on screen** (check against the frames)
- Framing / light: medium shot; centred; camera push-in; key light frontal (from the camera side; both sides of the subject about equally bright); medium-soft; cool tone
- Text track (subtitle/bottom): no / chalk, / scribbles / notebook.

**How it was made, as inferred by the tools** (inferred, not seen)
- Inference: AI-generated video 42%, live action 34%, 3D render 13% (deterministic)
- ⚠️ To confirm: Live action / stop motion or AI, to confirm: no AIGC label; 24fps-source marks appear in AI video, stop motion and cinema-camera footage alike
- Material: AI-generated
- Basis (tool measurements, not necessarily visible to the eye):
  - Photographic texture: noise σ=0.39, 207 colours, 15% flat blocks
  - Platform transcode (YouTube) has compressed the sensor noise away: noise cues no longer apply, live action vs AI rests on frame rate and picture content

- Remake: Source is AI-generated: remake it with a video model; which shots share a call and what it is fed (the source clip, keyframes or first / last frames) depend on the chosen model, see the generation units in the remake plan

</details>

<details class="ref"><summary>#19 00:28.800–00:29.500 · 3D render + code / editor overlays (text labels)</summary>

![shot_019](shots/shot_019.jpg)

**Visible on screen** (check against the frames)
- Framing / light: medium shot; right of centre; camera push-in; key light frame left, three-quarter front; soft light (wide lit-to-shadow ramp); cool tone
- Text track (text/bottom): no

**How it was made, as inferred by the tools** (inferred, not seen)
- Inference: 3D render 48%, AI-generated video 18%, live action 15% (deterministic)
- Material: rendered by the creator
- Basis (tool measurements, not necessarily visible to the eye):
  - Platform transcode (YouTube) has compressed the sensor noise away: noise cues no longer apply, live action vs AI rests on frame rate and picture content

- Remake: 3D render: a video model gives an approximation (see the generation units); for precise multiple angles, model in 3D and render in Blender

</details>

<details class="ref"><summary>#20 00:29.500–00:30.133 · AI-generated video + code / editor overlays (subtitles, animated sticker / GIF)</summary>

![shot_020](shots/shot_020.jpg)

**Visible on screen** (check against the frames)
- Framing / light: medium close-up; centred; camera push-in; key light frame left, three-quarter front; hard light (sharp shadow edge); neutral tone
- Text track (subtitle/bottom): ticket. / He even
- Text track (subtitle/middle): 214 / HARDWARE
- Text track (title/top): FFICES

**How it was made, as inferred by the tools** (inferred, not seen)
- Inference: AI-generated video 36%, live action 30%, 3D render 21% (deterministic)
- ⚠️ To confirm: Live action / stop motion or AI, to confirm: no AIGC label; 24fps-source marks appear in AI video, stop motion and cinema-camera footage alike
- Material: AI-generated
- Basis (tool measurements, not necessarily visible to the eye):
  - Photographic texture: noise σ=0.55, 114 colours, 15% flat blocks
  - Platform transcode (YouTube) has compressed the sensor noise away: noise cues no longer apply, live action vs AI rests on frame rate and picture content

- Remake: Source is AI-generated: remake it with a video model; which shots share a call and what it is fed (the source clip, keyframes or first / last frames) depend on the chosen model, see the generation units in the remake plan

</details>

<details class="ref"><summary>#21 00:30.133–00:32.867 · AI-generated video + code / editor overlays (subtitles, animated sticker / GIF)</summary>

![shot_021](shots/shot_021.jpg)

**Visible on screen** (check against the frames)
- Framing / light: medium close-up; centred; camera pan / track; key light frame left, three-quarter front; soft light (wide lit-to-shadow ramp); cool tone
- Text track (subtitle/bottom): scrubs / the wheels / shine. / Buton

**How it was made, as inferred by the tools** (inferred, not seen)
- Inference: AI-generated video 37%, live action 30%, 3D render 20% (deterministic)
- ⚠️ To confirm: Live action / stop motion or AI, to confirm: no AIGC label; 24fps-source marks appear in AI video, stop motion and cinema-camera footage alike
- Material: AI-generated
- Basis (tool measurements, not necessarily visible to the eye):
  - Photographic texture: noise σ=0.48, 148 colours, 19% flat blocks
  - Platform transcode (YouTube) has compressed the sensor noise away: noise cues no longer apply, live action vs AI rests on frame rate and picture content

- Remake: Source is AI-generated: remake it with a video model; which shots share a call and what it is fed (the source clip, keyframes or first / last frames) depend on the chosen model, see the generation units in the remake plan

</details>

<details class="ref"><summary>#22 00:32.867–00:33.633 · 3D render + code / editor overlays (subtitles, text labels)</summary>

![shot_022](shots/shot_022.jpg)

**Visible on screen** (check against the frames)
- Framing / light: medium shot; centred; camera push-in; key light frontal (from the camera side; both sides of the subject about equally bright); soft light (almost no lit / shadow edge); neutral tone
- Text track (subtitle/bottom): Friday, / tucks
- Text track (text/middle): FRIDAY

**How it was made, as inferred by the tools** (inferred, not seen)
- Inference: 3D render 65%, code / template render 25%, AI-generated video 2% (deterministic)
- Material: rendered by the creator
- Basis (tool measurements, not necessarily visible to the eye):
  - Rendered texture: 51% flat colour blocks, 95% of pixels use only 41 colours, 66% axis-aligned edges
  - Platform transcode (YouTube) has compressed the sensor noise away: noise cues no longer apply, live action vs AI rests on frame rate and picture content

- Remake: 3D render: a video model gives an approximation (see the generation units); for precise multiple angles, model in 3D and render in Blender

</details>

<details class="ref"><summary>#23 00:33.633–00:36.433 · 3D render + code / editor overlays (subtitles)</summary>

![shot_023](shots/shot_023.jpg)

**Visible on screen** (check against the frames)
- Framing / light: medium shot; right of centre; camera push-in; key light frame right, three-quarter front; medium-soft; cool tone
- Text on objects in the scene (not subtitles): THU, FRIRSTAY, WED
- Text track (subtitle/bottom): five / under / wiper, / one
- Text track (subtitle/middle): THU / FRIRSTAY / WED / TUE
- Text track (subtitle/middle): -2HOURZONE / PLATE / PLAT / 2H
- Text track (text/middle): 40.00

**How it was made, as inferred by the tools** (inferred, not seen)
- Inference: 3D render 56%, code / template render 19%, AI-generated video 10% (deterministic)
- Material: rendered by the creator
- Basis (tool measurements, not necessarily visible to the eye):
  - Rendered texture: 62% flat colour blocks, 95% of pixels use only 38 colours, 24% axis-aligned edges
  - Platform transcode (YouTube) has compressed the sensor noise away: noise cues no longer apply, live action vs AI rests on frame rate and picture content

- Remake: 3D render: a video model gives an approximation (see the generation units); for precise multiple angles, model in 3D and render in Blender

</details>

<details class="ref"><summary>#24 00:36.433–00:37.167 · 3D render + code / editor overlays (subtitles, styled text)</summary>

![shot_024](shots/shot_024.jpg)

**Visible on screen** (check against the frames)
- Framing / light: medium shot; right of centre; camera push-in; key light frontal (from the camera side; both sides of the subject about equally bright); soft light (wide lit-to-shadow ramp); neutral tone
- Text track (subtitle/bottom): day. / "There's
- Text track (text/middle): OFFICES
- Text track (title/top): HARDWARE

**How it was made, as inferred by the tools** (inferred, not seen)
- Inference: 3D render 64%, code / template render 24%, AI-generated video 4% (deterministic)
- Material: rendered by the creator
- Basis (tool measurements, not necessarily visible to the eye):
  - Rendered texture: 48% flat colour blocks, 95% of pixels use only 52 colours, 53% axis-aligned edges
  - Platform transcode (YouTube) has compressed the sensor noise away: noise cues no longer apply, live action vs AI rests on frame rate and picture content

- Remake: 3D render: a video model gives an approximation (see the generation units); for precise multiple angles, model in 3D and render in Blender

</details>

<details class="ref"><summary>#25 00:37.167–00:39.533 · AI-generated video + code / editor overlays (subtitles, static graphics, styled text)</summary>

![shot_025](shots/shot_025.jpg)

**Visible on screen** (check against the frames)
- Framing / light: medium close-up; centred; camera push-in; key light frontal (from the camera side; both sides of the subject about equally bright); soft light (almost no lit / shadow edge); cool tone
- Text track (subtitle/bottom): chalk / onit!" / he shouts. / know,
- Text track (text/middle): OFFICES
- Text track (title/top): HARDWARE
- Motion beats within the shot: 38.47s

**How it was made, as inferred by the tools** (inferred, not seen)
- Inference: AI-generated video 43%, live action 35%, 3D render 11% (deterministic)
- ⚠️ To confirm: Live action / stop motion or AI, to confirm: no AIGC label; 24fps-source marks appear in AI video, stop motion and cinema-camera footage alike
- Material: AI-generated
- Basis (tool measurements, not necessarily visible to the eye):
  - Photographic texture: noise σ=0.43, 194 colours, 13% flat blocks
  - Platform transcode (YouTube) has compressed the sensor noise away: noise cues no longer apply, live action vs AI rests on frame rate and picture content

- Remake: Source is AI-generated: remake it with a video model; which shots share a call and what it is fed (the source clip, keyframes or first / last frames) depend on the chosen model, see the generation units in the remake plan

</details>

<details class="ref"><summary>#26 00:39.533–00:47.633 · AI-generated video + code / editor overlays (text labels, subtitles, styled text)</summary>

![shot_026](shots/shot_026.jpg)

**Visible on screen** (check against the frames)
- Framing / light: medium close-up; centred; camera push-in; key light frontal (from the camera side; both sides of the subject about equally bright); soft light (wide lit-to-shadow ramp); neutral tone
- Text on objects in the scene (not subtitles): says, the warden, turns, FRI, 10:00, 12:00
- Text track (subtitle/bottom): says / the warden / turns / notebook
- Text track (subtitle/bottom): FRI / 10:00 / 12:00 / 2:00
- Text track (subtitle/bottom): 4:00 / FRI / 10:00 / 12:00
- Text track (text/bottom): 4:00

**How it was made, as inferred by the tools** (inferred, not seen)
- Inference: AI-generated video 42%, live action 34%, 3D render 13% (deterministic)
- ⚠️ To confirm: Live action / stop motion or AI, to confirm: no AIGC label; 24fps-source marks appear in AI video, stop motion and cinema-camera footage alike
- Material: AI-generated
- Basis (tool measurements, not necessarily visible to the eye):
  - Photographic texture: noise σ=0.34, 136 colours, 12% flat blocks
  - Platform transcode (YouTube) has compressed the sensor noise away: noise cues no longer apply, live action vs AI rests on frame rate and picture content

- Remake: Source is AI-generated: remake it with a video model; which shots share a call and what it is fed (the source clip, keyframes or first / last frames) depend on the chosen model, see the generation units in the remake plan

</details>

<details class="ref"><summary>#27 00:47.633–00:50.867 · 3D render + code / editor overlays (subtitles, title)</summary>

![shot_027](shots/shot_027.jpg)

**Visible on screen** (check against the frames)
- Framing / light: medium close-up; centred; camera push-in; key light frontal (from the camera side; both sides of the subject about equally bright); soft light (almost no lit / shadow edge); cool tone
- Text track (subtitle/bottom): the little / you / air / into sits
- Text track (title/top): ALL DAY / LL DAY / LLDAY / DAY
- Motion beats within the shot: 49.97s

**How it was made, as inferred by the tools** (inferred, not seen)
- Inference: 3D render 57%, code / template render 13%, AI-generated video 13% (deterministic)
- Material: rendered by the creator
- Basis (tool measurements, not necessarily visible to the eye):
  - Rendered texture: 30% flat colour blocks, 95% of pixels use only 62 colours, 32% axis-aligned edges
  - Platform transcode (YouTube) has compressed the sensor noise away: noise cues no longer apply, live action vs AI rests on frame rate and picture content

- Remake: 3D render: a video model gives an approximation (see the generation units); for precise multiple angles, model in 3D and render in Blender

</details>

<details class="ref"><summary>#28 00:50.867–00:53.033 · 3D render + code / editor overlays (subtitles)</summary>

![shot_028](shots/shot_028.jpg)

**Visible on screen** (check against the frames)
- Framing / light: medium close-up; centred; camera pan / track; key light frontal (from the camera side; both sides of the subject about equally bright); soft light (almost no lit / shadow edge); neutral tone
- Text track (subtitle/bottom): moves / thecar / rolls. / Ona parked
- Text track (title/top): BAKERY

**How it was made, as inferred by the tools** (inferred, not seen)
- Inference: 3D render 52%, AI-generated video 16%, live action 14% (deterministic)
- Material: rendered by the creator
- Basis (tool measurements, not necessarily visible to the eye):
  - Rendered texture: 28% flat colour blocks, 95% of pixels use only 79 colours, 35% axis-aligned edges
  - Platform transcode (YouTube) has compressed the sensor noise away: noise cues no longer apply, live action vs AI rests on frame rate and picture content

- Remake: 3D render: a video model gives an approximation (see the generation units); for precise multiple angles, model in 3D and render in Blender

</details>

<details class="ref"><summary>#29 00:53.033–00:53.933 · still image + pan/zoom + code / editor overlays (text labels, static graphics)</summary>

![shot_029](shots/shot_029.jpg)

**Visible on screen** (check against the frames)
- Text track (text/bottom): itpoints
- Text track (title/top): BAKERY

**How it was made, as inferred by the tools** (inferred, not seen)
- Inference: still image + pan/zoom 85%, AI-generated video 10%, screen recording / screenshot 1% (deterministic)
- Still source: unknown
- Material: to confirm; real or not, to confirm: photo / image
- Basis (tool measurements, not necessarily visible to the eye):
  - Whole frame moves as one rigid transform (100% inliers, 0.07px residual, no local motion) → pan/zoom on a still image: zoom +2.0%/s, pan 9px/s
  - Photographic texture: noise σ=0.60, 94 colours, 13% flat blocks
  - Platform transcode (YouTube) has compressed the sensor noise away: noise cues no longer apply, live action vs AI rests on frame rate and picture content

- Remake: Still-image move: one image + the measured zoom / pan parameters, reproduced exactly with local ffmpeg

</details>

<details class="ref"><summary>#30 00:53.933–00:55.233 · 3D render + code / editor overlays (subtitles, title)</summary>

![shot_030](shots/shot_030.jpg)

**Visible on screen** (check against the frames)
- Framing / light: medium close-up; centred; camera pull-out; key light frontal (from the camera side; both sides of the subject about equally bright); soft light (almost no lit / shadow edge); cool tone
- Text track (subtitle/bottom): atthesame / hour
- Text track (title/top): LL DAY / ALL DAY

**How it was made, as inferred by the tools** (inferred, not seen)
- Inference: 3D render 53%, AI-generated video 15%, code / template render 13% (deterministic)
- Material: rendered by the creator
- Basis (tool measurements, not necessarily visible to the eye):
  - Rendered texture: 28% flat colour blocks, 95% of pixels use only 69 colours, 33% axis-aligned edges
  - Platform transcode (YouTube) has compressed the sensor noise away: noise cues no longer apply, live action vs AI rests on frame rate and picture content

- Remake: 3D render: a video model gives an approximation (see the generation units); for precise multiple angles, model in 3D and render in Blender

</details>

<details class="ref"><summary>#31 00:55.233–00:57.300 · 3D render + code / editor overlays (subtitles, text labels, title)</summary>

![shot_031](shots/shot_031.jpg)

**Visible on screen** (check against the frames)
- Framing / light: medium close-up; centred; camera push-in; key light frontal (from the camera side; both sides of the subject about equally bright); soft light (almost no lit / shadow edge); cool tone
- Text on objects in the scene (not subtitles): FRONT, BACK, MON
- Text track (subtitle/bottom): like / astopped / clock. / And
- Text track (text/middle): LTR 482
- Text track (subtitle/middle): FRONT / BACK / MON / 10:00
- Text track (text/middle): 12:00

**How it was made, as inferred by the tools** (inferred, not seen)
- Inference: 3D render 41%, AI-generated video 21%, live action 18% (deterministic)
- Material: rendered by the creator
- Basis (tool measurements, not necessarily visible to the eye):
  - Platform transcode (YouTube) has compressed the sensor noise away: noise cues no longer apply, live action vs AI rests on frame rate and picture content

- Remake: 3D render: a video model gives an approximation (see the generation units); for precise multiple angles, model in 3D and render in Blender

</details>

<details class="ref"><summary>#32 00:57.300–00:59.233 · 3D render + code / editor overlays (subtitles)</summary>

![shot_032](shots/shot_032.jpg)

**Visible on screen** (check against the frames)
- Framing / light: medium shot; left of centre; camera push-in; key light frontal (from the camera side; both sides of the subject about equally bright); soft light (wide lit-to-shadow ramp); neutral tone
- Text track (subtitle/bottom): wardens / that / cumop / instead
- Text track (subtitle/middle): FRONT / BACK

**How it was made, as inferred by the tools** (inferred, not seen)
- Inference: 3D render 49%, code / template render 17%, AI-generated video 15% (deterministic)
- Material: rendered by the creator
- Basis (tool measurements, not necessarily visible to the eye):
  - Rendered texture: 24% flat colour blocks, 95% of pixels use only 78 colours, 42% axis-aligned edges
  - Platform transcode (YouTube) has compressed the sensor noise away: noise cues no longer apply, live action vs AI rests on frame rate and picture content

- Remake: 3D render: a video model gives an approximation (see the generation units); for precise multiple angles, model in 3D and render in Blender

</details>

<details class="ref"><summary>#33 00:59.233–01:00.867 · still image + pan/zoom + code / editor overlays (subtitles, static graphics)</summary>

![shot_033](shots/shot_033.jpg)

**Visible on screen** (check against the frames)
- Text track (subtitle/bottom): of trusting / chalk.
- Text track (subtitle/middle): ARDWARE / HARDWARE
- Text track (title/top): PARK

**How it was made, as inferred by the tools** (inferred, not seen)
- Inference: still image + pan/zoom 76%, AI-generated video 15%, screen recording / screenshot 2% (deterministic)
- Still source: unknown
- Material: to confirm; real or not, to confirm: photo / image
- Basis (tool measurements, not necessarily visible to the eye):
  - Whole frame moves as one rigid transform (97% inliers, 0.11px residual, no local motion) → pan/zoom on a still image: zoom +1.6%/s, pan 6px/s
  - Photographic texture: noise σ=0.44, 149 colours, 16% flat blocks
  - Platform transcode (YouTube) has compressed the sensor noise away: noise cues no longer apply, live action vs AI rests on frame rate and picture content

- Remake: Still-image move: one image + the measured zoom / pan parameters, reproduced exactly with local ffmpeg

</details>

<details class="ref"><summary>#34 01:00.867–01:01.867 · 3D render + code / editor overlays (subtitles, title)</summary>

![shot_034](shots/shot_034.jpg)

**Visible on screen** (check against the frames)
- Framing / light: medium close-up; centred; camera push-in; key light frontal (from the camera side; both sides of the subject about equally bright); soft light (almost no lit / shadow edge); cool tone
- Text track (subtitle/bottom): wiping / for nothing,
- Text track (subtitle/middle): OVERSTAY / 'STAY / 2HOUR / OVERST
- Text track (title/top): CAFE
- Text track (title/top): PA

**How it was made, as inferred by the tools** (inferred, not seen)
- Inference: 3D render 40%, AI-generated video 24%, live action 19% (deterministic)
- Material: rendered by the creator
- Basis (tool measurements, not necessarily visible to the eye):
  - Platform transcode (YouTube) has compressed the sensor noise away: noise cues no longer apply, live action vs AI rests on frame rate and picture content

- Remake: 3D render: a video model gives an approximation (see the generation units); for precise multiple angles, model in 3D and render in Blender

</details>

<details class="ref"><summary>#35 01:01.867–01:02.467 · 3D render + code / editor overlays (text labels, static graphics, animated sticker / GIF)</summary>

![shot_035](shots/shot_035.jpg)

**Visible on screen** (check against the frames)
- Framing / light: medium close-up; centred; camera push-in; key light frontal (from the camera side; both sides of the subject about equally bright); soft light (almost no lit / shadow edge); warm tone
- Text track (text/bottom): because

**How it was made, as inferred by the tools** (inferred, not seen)
- Inference: 3D render 51%, code / template render 19%, AI-generated video 13% (deterministic)
- Material: rendered by the creator
- Basis (tool measurements, not necessarily visible to the eye):
  - Rendered texture: 40% flat colour blocks, 95% of pixels use only 101 colours, 59% axis-aligned edges
  - Platform transcode (YouTube) has compressed the sensor noise away: noise cues no longer apply, live action vs AI rests on frame rate and picture content

- Remake: 3D render: a video model gives an approximation (see the generation units); for precise multiple angles, model in 3D and render in Blender

</details>

<details class="ref"><summary>#36 01:02.467–01:04.500 · 3D render + code / editor overlays (subtitles, title, animated sticker / GIF)</summary>

![shot_036](shots/shot_036.jpg)

**Visible on screen** (check against the frames)
- Framing / light: medium shot; left of centre; camera push-in; key light frontal (from the camera side; both sides of the subject about equally bright); soft light (almost no lit / shadow edge); cool tone
- Text track (subtitle/bottom): his / wheel / onhim.
- Text track (subtitle/middle): OVERST / STAY / ZHOUR / ONE
- Text track (title/top): PARKING GARAGE
- Text track (title/top): ALLDAY / ALL DAY

**How it was made, as inferred by the tools** (inferred, not seen)
- Inference: 3D render 45%, AI-generated video 18%, code / template render 16% (deterministic)
- Material: rendered by the creator
- Basis (tool measurements, not necessarily visible to the eye):
  - Platform transcode (YouTube) has compressed the sensor noise away: noise cues no longer apply, live action vs AI rests on frame rate and picture content

- Remake: 3D render: a video model gives an approximation (see the generation units); for precise multiple angles, model in 3D and render in Blender

</details>

### Metadata clues

- Encoder: `Lavf60.16.100`
- platform: YouTube

### Notes

- Deterministic forensics is reliable on motion, whole-frame pan/zoom, rendered texture and 24→30 fps conversion; telling live action from AI from 3D needs image reading (a VLM or an AI assistant's review), and a look at the frames yourself.
- Platform transcoding usually strips metadata; missing metadata proves nothing.
- The full data is in `breakdown.json`; the package for models starts at `VIDEO.md`.

---

Made with [REA-VIDEO](https://github.com/JuneYaooo/rea-video) · https://github.com/JuneYaooo/rea-video
