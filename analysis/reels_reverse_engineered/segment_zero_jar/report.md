# How this video was made: The Jar That Hid Two Nobel Prizes.mp4

**How it was made**: Mixed production: 3D render 75% + AI-generated video 20% + code / template render 5%

- 1:00 · vertical 9:16 · 36 shots, 1.7s each on average
- Confidence 46%, based on: tool measurements
- ⚠️ **No image model has looked at the picture yet**: live action / AI / 3D / code render come from pixel statistics only and are often wrong across the board after platform transcoding. Turn on a VLM or have an agent review the shots before remaking from this report
- ⚠️ 34 points are uncertain, see “Open questions”

![storyboard](storyboard.jpg)

# Part one · Breakdown: how this video is built

## Production pipeline at a glance

| Stage | What this video uses | Remake approach |
|---|---|---|
| **Base picture** | 3D render 27 shots (75%), AI-generated video 7 shots (20%), to confirm, code / template render 2 shots (5%) | AI in 9 generations; screen recording / motion graphics in code |
| **Packaging** | 5 subtitle lines (middle, up to 1 rows): yellow text, keywords highlighted in brown, line height 1.6%; entrance: hard in×5; keywords change colour as they are spoken; styled text ×4 (large size, tilted, yellow fill, multi-colour / gradient, orange fill): "LAB. 3", "HCI:HNO, 3:1", "1944", "pl06"; text label ×144 (7 of them follow an object): "the Nazis", "marched", "Copenhagen", "achemist", "TEORhia twSK F", "gold" …; counter ×2: "12", "11"; Stickers / GIFs: animated sticker / GIF ×2; SFX hits on: text label in ×13, cut ×2, sticker in ×1, styled text in ×1; Placed by spoken line ×1 (with new wording they follow the line, not the old second): styled text "1944" → 0.0s after "SVERIGE"; 2 persistent layers (unchanged across cuts: lay each on once for its span, not per shot): animated sticker / GIF 3.8–7.3s, animated sticker / GIF 56.0–60.0s | export `packaging/subtitles.srt` for timeline alignment |
| **Sound** | voice（TTS voice-over）, 18 distinct effects (21 hits) | voice: TTS voice-over; effects: add from a library at the listed times |

## Content and structure

- The whole video's content was not analysed this time (needs AI image reading); subtitle text is under “Packaging layer”

- No narrative line this time (what each shot is doing in the story needs AI image reading); the “Picture” column of the shot list is a start

## Shot list

| # | Frame | Time | Picture | Camera | Made with |
|---|---|---|---|---|---|
| 1 | ![#1](shots/shot_001_first.jpg) | 0:00.0 · 1.7s | — | smooth move | 3D render |
| 2 | ![#2](shots/shot_002_first.jpg) | 0:01.7 · 1.3s | — | smooth move | 3D render |
| 3 | ![#3](shots/shot_003_first.jpg) | 0:03.0 · 0.7s | — | smooth move | 3D render |
| 4 | ![#4](shots/shot_004_first.jpg) | 0:03.7 · 2.0s | — | smooth move | 3D render |
| 5 | ![#5](shots/shot_005_first.jpg) | 0:05.7 · 1.7s | — | smooth move | 3D render |
| 6 | ![#6](shots/shot_006_first.jpg) | 0:07.4 · 0.8s | — | static | 3D render |
| 7 | ![#7](shots/shot_007_first.jpg) | 0:08.2 · 1.9s | — | smooth move | 3D render |
| 8 | ![#8](shots/shot_008_first.jpg) | 0:10.1 · 1.6s | — | smooth move | code / template render |
| 9 | ![#9](shots/shot_009_first.jpg) | 0:11.7 · 1.6s | — | smooth move | 3D render |
| 10 | ![#10](shots/shot_010_first.jpg) | 0:13.3 · 1.4s | — | smooth move | 3D render |
| 11 | ![#11](shots/shot_011_first.jpg) | 0:14.7 · 1.9s | — | smooth move | 3D render |
| 12 | ![#12](shots/shot_012_first.jpg) | 0:16.5 · 1.7s | — | smooth move | 3D render |
| 13 | ![#13](shots/shot_013_first.jpg) | 0:18.3 · 1.7s | — | smooth move | 3D render |
| 14 | ![#14](shots/shot_014_first.jpg) | 0:19.9 · 2.7s | — | smooth move | 3D render |
| 15 | ![#15](shots/shot_015_first.jpg) | 0:22.7 · 1.8s | — | smooth move | 3D render |
| 16 | ![#16](shots/shot_016_first.jpg) | 0:24.5 · 2.5s | — | smooth move | 3D render |
| 17 | ![#17](shots/shot_017_first.jpg) | 0:27.0 · 2.1s | — | static (subject moves) | 3D render |
| 18 | ![#18](shots/shot_018_first.jpg) | 0:29.1 · 1.2s | — | smooth move | AI-generated video |
| 19 | ![#19](shots/shot_019_first.jpg) | 0:30.3 · 0.9s | — | smooth move | 3D render |
| 20 | ![#20](shots/shot_020_first.jpg) | 0:31.2 · 1.3s | — | static (subject moves) | AI-generated video |
| 21 | ![#21](shots/shot_021_first.jpg) | 0:32.5 · 1.3s | — | smooth move | code / template render |
| 22 | ![#22](shots/shot_022_first.jpg) | 0:33.8 · 2.2s | — | smooth move | 3D render |
| 23 | ![#23](shots/shot_023_first.jpg) | 0:36.0 · 1.0s | — | smooth move | 3D render |
| 24 | ![#24](shots/shot_024_first.jpg) | 0:37.0 · 1.5s | — | static | 3D render |
| 25 | ![#25](shots/shot_025_first.jpg) | 0:38.5 · 3.0s | — | smooth move | 3D render |
| 26 | ![#26](shots/shot_026_first.jpg) | 0:41.5 · 2.0s | — | smooth move | AI-generated video |
| 27 | ![#27](shots/shot_027_first.jpg) | 0:43.5 · 2.5s | — | smooth move | AI-generated video |
| 28 | ![#28](shots/shot_028_first.jpg) | 0:45.9 · 0.6s | — | smooth move | AI-generated video |
| 29 | ![#29](shots/shot_029_first.jpg) | 0:46.5 · 1.8s | — | smooth move | AI-generated video |
| 30 | ![#30](shots/shot_030_first.jpg) | 0:48.3 · 1.6s | — | static | 3D render |
| 31 | ![#31](shots/shot_031_first.jpg) | 0:49.9 · 2.6s | — | static (subject moves) | 3D render |
| 32 | ![#32](shots/shot_032_first.jpg) | 0:52.5 · 0.9s | — | smooth move | 3D render |
| 33 | ![#33](shots/shot_033_first.jpg) | 0:53.4 · 1.0s | — | static (subject moves) | 3D render |
| 34 | ![#34](shots/shot_034_first.jpg) | 0:54.5 · 1.4s | — | smooth move | 3D render |
| 35 | ![#35](shots/shot_035_first.jpg) | 0:55.9 · 1.6s | — | smooth move | 3D render |
| 36 | ![#36](shots/shot_036_first.jpg) | 0:57.5 · 2.7s | — | smooth move | AI-generated video |

## Cast, scenes and props

- No cast extracted this time (needs AI image reading); shots where the face detector saw a face (person or character): #9, #10, #18, #20, #27, #29, #36

## Packaging layer (subtitles / styled text / stickers / sound-effect hits)

- 5 subtitle lines (middle, up to 1 rows): yellow text, keywords highlighted in brown, line height 1.6%; entrance: hard in×5; keywords change colour as they are spoken
- styled text ×4 (large size, tilted, yellow fill, multi-colour / gradient, orange fill): "LAB. 3", "HCI:HNO, 3:1", "1944", "pl06"
- text label ×144 (7 of them follow an object): "the Nazis", "marched", "Copenhagen", "achemist", "TEORhia twSK F", "gold" …
- counter ×2: "12", "11"
- Stickers / GIFs: animated sticker / GIF ×2
- SFX hits on: text label in ×13, cut ×2, sticker in ×1, styled text in ×1
- Placed by spoken line ×1 (with new wording they follow the line, not the old second): styled text "1944" → 0.0s after "SVERIGE"
- 2 persistent layers (unchanged across cuts: lay each on once for its span, not per shot): animated sticker / GIF 3.8–7.3s, animated sticker / GIF 56.0–60.0s

<details class="ref"><summary>text timeline (120 rows)</summary>

| Time | Kind | Text | Style | In / out | SFX |
|---|---|---|---|---|---|
| 0.00–0.10s | text label | the Nazis | white text, black outline, black box, line height 3.3% (about 63px) | hard out | — |
| 0.40–0.80s | text label | marched | white text, black outline, line height 3.0% (about 57px) | hard in / hard out | pop |
| 1.00–1.40s | text label | Copenhagen | white text, black outline, grey box, line height 3.4% (about 66px) | hard in / hard out | — |
| 1.50–1.60s | text label | achemist | white text, black outline, line height 3.0% (about 59px) | hard in / hard out | — |
| 1.90–2.10s | text label | TEORhia twSK FY | orange text, yellow outline, keywords highlighted in brown, line height 8.8% (about 170px) | fade in / hard out | — |
| 2.50–2.60s | text label | gold | white text, black outline, line height 4.5% (about 85px) | hard in / hard out | — |
| 3.50–3.60s | text label | M.VON | brown text, yellow outline, yellow box, line height 1.9% (about 36px) | hard in / hard out | pop |
| 4.00–5.10s | text label · follows an object | AQUAR | white text, black outline, keywords highlighted in white, line height 11.6% (about 223px) | type-on / fade out | — |
| 5.00–5.70s | text label | REGIA | black text, brown outline, orange box, line height 9.8% (about 189px) | hard in / hard out | — |
| 5.00–5.20s | text label | HCI: HNO3 3:1 | black text, line height 5.8% (about 111px) | hard in / hard out | — |
| 5.80–6.10s | text label | to two | white text, black outline, bold, line height 2.8% (about 54px) | hard in / hard out | ding |
| 6.50–6.70s | text label | physicists | white text, black outline, line height 3.8% (about 72px) | hard in | — |
| 7.00–7.80s | text label | who'd defied | white text, black outline, line height 3.0% (about 59px) | — | — |
| 7.80–8.10s | text label | Hitler, | white text, black outline, line height 4.5% (about 87px) | hard in / hard out | — |
| 8.50–9.30s | text label | were engraved | white text, black outline, line height 3.8% (about 72px) | hard out | — |
| 9.00–9.60s | text label | M. V. LAUE | yellow text, yellow outline, line height 4.3% (about 82px) | hard in / fade out | — |
| 9.00–9.60s | subtitle | MCMXIV | yellow text, line height 2.8% (about 53px) | hard in / fade out | — |
| 9.50–10.00s | text label | on them. | white text, black outline, line height 3.1% (about 60px) | hard in / hard out | — |
| 10.00–10.10s | text label | RMANY ⏎ PRISON | yellow text, line height 2.4% (about 46px) | hard in / hard out | — |
| 11.70–12.10s | text label | the soldiers | white text, black outline, line height 2.9% (about 55px) | hard out | ding |
| 11.80–12.60s | text label · follows an object | LAB. 3 | black text, orange box, line height 4.8% (about 92px) | fade in / fade out | — |
| 12.00–12.10s | text label | 120 | green text, yellow outline, line height 4.1% (about 79px) | hard in / hard out | — |
| 12.40–12.70s | text label | those | white text, black outline, line height 3.1% (about 60px) | hard in / hard out | — |
| 12.90–13.30s | styled text | LAB. 3 | black text, orange box, line height 5.4% (about 103px) | hard in / hard out | — |
| 12.90–13.30s | text label | medals, | white text, black outline, line height 3.8% (about 72px) | hard in / hard out | — |
| 13.30–13.70s | text label | men were | white text, black box, line height 2.6% (about 50px) | hard out | — |
| 13.50–14.10s | text label · follows an object | M.VON LAUE | brown text, yellow box, line height 1.4% (about 27px) | fade in / fade out | — |
| 13.90–14.10s | text label | finished | white text, black outline, line height 3.0% (about 59px) | hard in / hard out | — |
| 15.00–15.10s | text label | troops | white text, black outline, line height 3.2% (about 61px) | hard in / hard out | pop |
| 15.50–15.60s | text label | the streets | white text, black outline, line height 2.9% (about 55px) | hard in / hard out | — |
| 16.00–16.10s | text label | outside, | white text, black outline, line height 3.6% (about 69px) | hard in / hard out | — |
| 16.50–18.10s | text label · follows an object | APRIL | white text, red outline, red box, line height 1.7% (about 33px) | hard in / slide out (bounces / changes colour midway) | — |
| 16.50–16.70s | text label | M.VONI | yellow text, keywords highlighted in brown, line height 1.0% (about 20px) | hard in / fade out | — |
| 16.50–17.10s | text label | AQUA REGIA | brown text, black outline, line height 2.1% (about 41px) | hard in / hard out | — |
| 16.50–18.10s | styled text | HCI:HNO, 3:1 | yellow text, keywords highlighted in orange, line height 1.2% (about 24px) | hard in / shrink out (bounces / changes colour midway) | — |
| 16.50–16.90s | text label | he poured | white text, black outline, line height 3.9% (about 75px) | hard in | — |
| 17.00–18.60s | text label | and waited. | white text, black outline, line height 3.3% (about 63px) |  (bounces / changes colour midway) | — |
| 17.50–18.10s | text label | AQUA REGIA | black text, yellow outline, line height 2.2% (about 42px) | hard in / hard out | — |
| 18.50–18.70s | counter | 12 | black text, grey outline, line height 8.8% (about 170px) | hard in / hard out | — |
| 18.50–19.10s | counter · follows an object | 11 | black text, grey outline, line height 9.2% (about 177px) | fade in / fade out | — |
| 18.50–18.60s | text label | 10 | black text, grey outline, line height 8.4% (about 161px) | hard in / hard out | — |
| 19.00–19.10s | text label | Gold | white text, black outline, line height 3.5% (about 68px) | hard out | — |
| 19.10–19.80s | text label | is so | white text, black outline, line height 4.1% (about 78px) | hard out | — |
| 19.80–20.30s | text label | stubborn | white text, black outline, line height 3.4% (about 65px) | hard in | — |
| 20.50–20.90s | text label | hours | white text, black outline, line height 3.4% (about 65px) | hard in | — |
| 21.00–21.10s | text label | the last | white text, black outline, line height 3.6% (about 69px) | hard in / hard out | — |
| 21.50–21.80s | text label | bit of | white text, black outline, line height 4.0% (about 76px) | hard in | — |
| 21.80–22.10s | text label | vanished. | white text, black outline, line height 3.1% (about 60px) | hard in / hard out | — |
| 22.10–22.70s | text label | All that | white text, black outline, line height 3.6% (about 69px) | hard in / hard out | — |
| 22.50–23.10s | text label | AQUAREGIA | brown text, orange outline, line height 2.1% (about 41px) | type-on / hard out | — |
| 22.50–23.10s | text label | HCI:HNO, 3:1 | brown text, keywords highlighted in black, line height 1.3% (about 26px) | type-on / hard out | — |
| 22.90–23.30s | text label | was left | white text, black outline, line height 3.6% (about 69px) | hard in | — |
| 23.30–23.70s | text label | jar of | white text, black outline, line height 4.3% (about 83px) | fade out | — |
| 23.50–24.10s | text label · follows an object | AQUAREGIA | black text, orange outline, line height 2.9% (about 55px) | fade in / hard out | — |
| 23.90–24.30s | text label | liquid, | white text, black outline, line height 4.2% (about 81px) | hard in / slide out | — |
| 24.00–24.10s | text label | HCI: HNO: 3:1 | black text, line height 2.3% (about 45px) | hard in / hard out | — |
| 24.20–24.60s | text label | so he | white text, black outline, line height 3.4% (about 66px) | hard out | — |
| 24.50–25.60s | text label · follows an object | APR | white text, red outline, red box, line height 3.5% (about 68px) | hard in / hard out | — |
| 25.00–25.10s | text label | on a | white text, black outline, line height 2.9% (about 55px) | hard in / hard out | — |
| 25.50–26.10s | text label · follows an object | AQUAREGIA | black text, orange outline, line height 2.5% (about 49px) | fade in | ding |
| 25.50–25.80s | text label | between | white text, black outline, line height 3.5% (about 68px) | hard in / hard out | — |
| 26.00–26.60s | text label | 1940 | black text, line height 1.8% (about 34px) | — | — |
| 26.00–26.10s | text label | KCI:HNO, I:1 | brown text, yellow box, line height 1.1% (about 21px) | hard in / hard out | — |
| 26.00–26.10s | text label | of other | white text, black outline, line height 3.4% (about 65px) | hard in / hard out | — |
| 26.50–26.60s | text label | bottles. | white text, line height 3.2% (about 61px) | hard in / hard out | — |
| 27.00–27.70s | text label | LAB.3 | black text, yellow outline, line height 5.0% (about 96px) | hard in / hard out | — |
| 27.00–27.60s | text label | AU+HNO+4HCI | white text, line height 4.9% (about 94px) | hard in / hard out | — |
| 27.00–27.20s | text label | later, | white text, black outline, line height 3.8% (about 74px) | hard in / hard out | — |
| 27.00–27.60s | text label | Au | yellow text, line height 2.2% (about 42px) | hard in / hard out | — |
| 27.20–27.60s | text label | soldiers | white text, black outline, line height 3.6% (about 69px) | hard in / hard out | — |
| 28.00–28.10s | text label | .HCI | green text, white outline, line height 2.7% (about 52px) | hard in / hard out | — |
| 28.00–28.10s | text label | H20 | white text, line height 2.2% (about 42px) | hard in / hard out | — |
| 28.00–28.80s | text label | the entire | white text, black outline, line height 3.2% (about 61px) | fade in / hard out | — |
| 28.80–29.20s | text label | They | white text, black outline, line height 3.8% (about 74px) | fade out | — |
| 29.50–30.30s | text label | out drawers, | white text, black outline, line height 3.7% (about 71px) | fade in / hard out | — |
| 30.40–30.60s | text label | papers, | white text, black outline, line height 3.0% (about 59px) | fade in / hard out | — |
| 30.60–31.20s | text label | and walked | white text, black outline, green box, line height 3.1% (about 60px) | hard in / hard out | — |
| 31.00–32.30s | text label | APR | orange text, line height 1.1% (about 21px) | hard in / shrink out | — |
| 31.00–32.10s | subtitle | AQUA REGIA | yellow text, keywords highlighted in brown, line height 1.6% (about 31px) | hard in | — |
| 31.40–31.60s | text label | past | white text, black outline, line height 3.8% (about 72px) | fade in / hard out | — |
| 32.00–32.60s | text label | the jar. | white text, black outline, line height 3.7% (about 70px) | hard in / shrink out | — |
| 32.50–33.80s | subtitle | SVERIGE | blue text, line height 1.6% (about 30px) | hard in / hard out | — |
| 33.70–34.10s | text label | jar sat | white text, black outline, keywords highlighted in brown, line height 3.7% (about 70px) | hard out | — |
| 33.80–34.10s | text label | MAR | white text, red outline, red box, line height 3.4% (about 66px) | hard in / hard out | — |
| 33.80–34.60s | styled text | 1944 | orange text, line height 5.8% (about 112px) | hard in / fade out | — |
| 34.50–34.60s | text label | SEP | white text, red outline, red box, bold, line height 3.5% (about 68px) | hard in / hard out | — |
| 34.50–35.10s | text label | on the | white text, black outline, line height 3.3% (about 64px) | fade in / fade out | — |
| 35.00–35.90s | text label | 1945 | orange text, line height 7.8% (about 150px) | fade in / shrink out | — |
| 35.00–35.10s | text label | FEB | white text, red outline, red box, bold, line height 4.1% (about 79px) | hard in / hard out | — |
| 35.50–36.00s | text label | MAY | white text, red outline, bold, line height 4.3% (about 83px) | hard in / hard out | — |
| 35.50–35.70s | text label | war. | white text, black outline, bold, line height 2.7% (about 51px) | hard in / hard out | — |
| 36.00–36.30s | text label | LAB. 3 | black text, yellow box, line height 3.5% (about 68px) | hard in / hard out | — |
| 36.00–36.30s | text label | +HNO3+ 4 HCI | yellow text, line height 2.7% (about 52px) | hard in / fade out | — |
| 36.00–36.30s | text label | HAuCl4 +NO +2 H20 | white text, green outline, line height 2.4% (about 46px) | hard in / slide out | — |
| 36.00–36.30s | subtitle | 3:1 | green text, keywords highlighted in white, line height 1.6% (about 30px) | hard in / fade out | — |
| 36.00–36.10s | text label | he finally | white text, black outline, line height 3.8% (about 72px) | hard in / hard out | — |
| 36.50–36.70s | text label | back, | white text, black outline, line height 4.2% (about 81px) | hard in / hard out | pop |
| 37.00–38.20s | text label | MAY | orange text, red box, bold, line height 1.2% (about 22px) | hard in / hard out | — |
| 37.00–38.20s | text label | 1945 | yellow text, line height 1.8% (about 35px) | hard in / hard out | — |
| 37.00–37.30s | text label | it was | white text, black outline, line height 3.7% (about 70px) | hard in / hard out | — |
| 37.30–37.70s | text label | where | white text, black outline, line height 2.9% (about 55px) | hard in / hard out | ding |
| 38.00–38.20s | text label | left | white text, black outline, line height 3.9% (about 75px) | hard in / hard out | — |
| 38.50–39.60s | text label | HCI | white text, black outline, line height 3.1% (about 60px) | hard in / hard out | ding |
| 38.50–39.60s | text label | HNO3 | white text, brown outline, line height 3.5% (about 68px) | hard in / hard out | — |
| 38.50–38.80s | text label | You see, | white text, black outline, line height 3.7% (about 70px) | hard in / shrink out | — |
| 39.00–39.20s | text label | is so | white text, black outline, line height 4.1% (about 79px) | hard in / hard out | — |
| 39.30–39.80s | text label | lazy | white text, black outline, line height 4.2% (about 81px) | fade in / fade out | — |
| 39.90–40.20s | text label | almost | white text, black outline, line height 3.4% (about 66px) | hard in / hard out | — |
| 40.00–40.10s | text label | HCI | white text, black outline, line height 3.4% (about 65px) | hard in / hard out | — |
| 40.00–40.10s | text label | NOS | white text, bold, line height 3.7% (about 70px) | hard in / hard out | — |
| 40.20–40.80s | text label | nothing | white text, black outline, keywords highlighted in orange, line height 3.9% (about 75px) | hard out | — |
| 40.80–41.20s | text label | it. | white text, black outline, line height 3.8% (about 72px) | hard in / hard out | — |
| 41.50–41.90s | text label | But nitric | white text, black outline, line height 3.0% (about 59px) | hard in / hard out | pop |
| 41.90–42.20s | text label | can pry | white text, black outline, line height 3.7% (about 70px) | hard in / hard out | — |
| 42.20–42.60s | text label | a few | white text, black outline, line height 3.4% (about 66px) | hard out | — |
| 42.90–43.30s | text label | loose, | white text, black outline, line height 3.8% (about 72px) | hard in / fade out | — |
| 43.50–43.60s | text label | hydrochloric | white text, black outline, line height 3.3% (about 63px) | hard in / hard out | — |
| 43.60–44.10s | text label | acid | white text, black outline, line height 3.8% (about 72px) | hard in / hard out | — |
| 44.40–44.70s | text label | them | white text, black outline, line height 3.8% (about 74px) | hard in / hard out | ding |
| 44.80–45.10s | text label | can jump | white text, black outline, line height 3.7% (about 70px) | hard out | — |

</details>

**Stickers / GIFs / picture-in-picture**

| Time | Kind | Position | Motion | Confidence | Crop |
|---|---|---|---|---|---|
| 3.80–7.30s | animated sticker / GIF | x65% y89% w30% h6% | animated | medium (unchanged across a cut) | ![sticker_01](packaging/sticker_01.jpg) |
| 56.00–60.00s | animated sticker / GIF | x40% y83% w25% h6% | animated | medium (unchanged across a cut) | ![sticker_02](packaging/sticker_02.jpg) |

| Time | Layer | Spoken line |
|---|---|---|
| 33.80s | styled text "1944" | 0.0s after "SVERIGE" |

- Remake: import `packaging/subtitles.srt` into your editor and replace the words; styled version in `packaging/overlays.ass`; find matching stickers and GIFs in an asset library

## Sound

**Voice**

- male-leaning
- Source: TTS voice-over
- Remake: TTS voice-over: CapCut text-to-speech or another TTS tool, with a similar voice and pace

**Sound effects** (21 hits, 18 distinct sounds)

<details class="ref"><summary>all 18 distinct effects (with audio)</summary>

| Sound | Listen | Type | Times used | At | On screen |
|---|---|---|---|---|---|
| F1 | [listen](sfx/sfx_01.wav) | pop | 1 | 0.3s | text label "marched" appears |
| F2 | [listen](sfx/sfx_02.wav) | pop | 1 | 3.3s | text label "M.VON" appears |
| F3 | [listen](sfx/sfx_03.wav) | pop | 1 | 3.8s | animated sticker / GIF appears |
| F4 | [listen](sfx/sfx_04.wav) | ding | 1 | 4.7s | — |
| F5 | [listen](sfx/sfx_05.wav) | ding | 1 | 5.8s | text label "to two" appears |
| F6 | [listen](sfx/sfx_06.wav) | ding | 3 | 7.4s, 16.8s, 25.4s | cut; text label "AQUAREGIA" appears |
| F7 | [listen](sfx/sfx_07.wav) | ding | 1 | 11.7s | text label "the soldiers" appears |
| F8 | [listen](sfx/sfx_08.wav) | pop | 1 | 14.8s | text label "troops" appears |
| F9 | [listen](sfx/sfx_09.wav) | pop | 1 | 18.2s | cut |
| F10 | [listen](sfx/sfx_10.wav) | pop | 2 | 27.6s, 44.6s | text label "them" appears |
| F11 | [listen](sfx/sfx_11.wav) | pop | 1 | 36.4s | text label "back," appears |
| F12 | [listen](sfx/sfx_12.wav) | ding | 1 | 37.3s | text label "where" appears |
| F13 | [listen](sfx/sfx_13.wav) | ding | 1 | 38.5s | text label "HCI" appears |
| F14 | [listen](sfx/sfx_14.wav) | pop | 1 | 41.5s | text label "But nitric" appears |
| F15 | [listen](sfx/sfx_15.wav) | click | 1 | 49.9s | styled text "pl06" appears |
| F16 | [listen](sfx/sfx_16.wav) | click | 1 | 50.5s | text label "right" appears |
| F17 | [listen](sfx/sfx_17.wav) | click | 1 | 52.3s | — |
| F18 | [listen](sfx/sfx_18.wav) | ding | 1 | 59.3s | text label "AQUA REGIA" appears |

</details>

- Remake: play each sound, find a similar one in your editor's library and place it at the times under “At”

**Listen to the tracks**

- voice: [stems/vocals.wav](stems/vocals.wav)

<details class="ref"><summary>Sound measurements and evidence</summary>

![audio](audio.png)

- Loudness -17.1 dBFS, peak -2.4 dBFS
- sound runs across cuts, laid in post as one bed (background changes 6.0dB at cuts vs 5.5dB within shots)
- Voice on 54% of the duration, pitch about 142.3Hz
- Voice source: TTS voice-over (TTS voice-over 64%, human recording 27%, native dialogue from the AI video model 9%)
  - Voice and background sound run across cuts: the voice-over was laid on separately in post (TTS or a human voice-over)

</details>

## Open questions

- The VLM did not run (No VLM; live action / AI / 3D are told apart from pixel statistics only, so confidence is limited. An agent that can see images: run rea-video review, look at each shot and merge with apply-review; otherwise configure a VLM: set GEMINI_API_KEY to use Gemini directly; for another multimodal model (GPT-4o, Doubao, Qwen-VL...), set REA_VLM_BASE_URL, REA_VLM_API_KEY and REA_VLM_MODEL. Then rerun with --vlm): live action / AI / 3D is decided by signal forensics alone; configure a multimodal model and rerun with --vlm, or have an agent review the frames
- Shot #1 (0.0–1.7s): 3D render at only 49% confidence, runner-up code / template render
- Shot #3 (3.0–3.7s): 3D render at only 51% confidence, runner-up code / template render
- Shot #4 (3.7–5.7s): 3D render at only 51% confidence, runner-up code / template render
- Shot #5 (5.7–7.4s): 3D render at only 46% confidence, runner-up AI-generated video
- Shot #6 (7.4–8.2s): 3D render at only 42% confidence, runner-up code / template render
- Shot #7 (8.2–10.1s): 3D render at only 56% confidence, runner-up code / template render
- Shot #8 (10.1–11.7s): code / template render at only 50% confidence, runner-up 3D render
- Shot #9 (11.7–13.3s): 3D render at only 46% confidence, runner-up AI-generated video
- Shot #10 (13.3–14.7s): 3D render at only 60% confidence, runner-up code / template render
- Shot #11 (14.7–16.5s): 3D render at only 34% confidence, runner-up AI-generated video
- Shot #12 (16.5–18.3s): 3D render at only 49% confidence, runner-up code / template render
- Shot #13 (18.3–19.9s): 3D render at only 58% confidence, runner-up code / template render
- Shot #15 (22.7–24.5s): 3D render at only 44% confidence, runner-up AI-generated video
- Shot #16 (24.5–27.0s): 3D render at only 48% confidence, runner-up code / template render
- Shot #17 (27.0–29.1s): 3D render at only 47% confidence, runner-up AI-generated video
- Shot #18 (29.1–30.3s): Live action / stop motion or AI, to confirm: no AIGC label; 24fps-source marks appear in AI video, stop motion and cinema-camera footage alike
- Shot #19 (30.3–31.2s): 3D render at only 48% confidence, runner-up code / template render
- Shot #20 (31.2–32.5s): Live action / stop motion or AI, to confirm: no AIGC label; 24fps-source marks appear in AI video, stop motion and cinema-camera footage alike
- Shot #21 (32.5–33.8s): code / template render at only 40% confidence, runner-up 3D render
- Shot #22 (33.8–36.0s): 3D render at only 42% confidence, runner-up code / template render
- Shot #23 (36.0–37.0s): 3D render at only 44% confidence, runner-up AI-generated video
- Shot #24 (37.0–38.5s): 3D render at only 34% confidence, runner-up AI-generated video
- Shot #25 (38.5–41.5s): 3D render at only 33% confidence, runner-up AI-generated video
- Shot #26 (41.5–43.5s): Live action / stop motion or AI, to confirm: no AIGC label; 24fps-source marks appear in AI video, stop motion and cinema-camera footage alike
- Shot #27 (43.5–45.9s): Live action / stop motion or AI, to confirm: no AIGC label; 24fps-source marks appear in AI video, stop motion and cinema-camera footage alike
- Shot #28 (45.9–46.5s): Live action / stop motion or AI, to confirm: no AIGC label; 24fps-source marks appear in AI video, stop motion and cinema-camera footage alike
- Shot #29 (46.5–48.3s): Live action / stop motion or AI, to confirm: no AIGC label; 24fps-source marks appear in AI video, stop motion and cinema-camera footage alike
- Shot #30 (48.3–49.9s): 3D render at only 40% confidence, runner-up code / template render
- Shot #33 (53.4–54.5s): 3D render at only 51% confidence, runner-up code / template render
- Shot #34 (54.5–55.9s): 3D render at only 55% confidence, runner-up code / template render
- Shot #35 (55.9–57.5s): 3D render at only 46% confidence, runner-up AI-generated video
- Shot #36 (57.5–60.1s): Live action / stop motion or AI, to confirm: no AIGC label; 24fps-source marks appear in AI video, stop motion and cinema-camera footage alike
- No AI listened to the soundtrack: real voice versus TTS is inferred from the waveform; the effects were found on the separated effects track and their types are estimated from the sound. Play the stems and each effect under “Sound” to check

# Part two · Remake plan

Planned for **MiniMax H3 / H3 Max**: ≤15 s per call, several shots per call, takes reference video (3 clips, ≤15 s in all), ≤9 reference images, first / last frame, native sound. Name another model and the split, lengths and prompts are redone for it.

## Remake it yourself: do it in this order

Copy the method and the rhythm, not the pictures: keep what each part does and fill it with your own content and material.

This is a 3D / animation. Do the steps in this order; the detail for each is in the matching subsection below.

1. **Write the content**: one picture of your own for each of the 36 shots in the shot list
2. **Fill in the prompts**: this run had no image reading, so the shot descriptions in the units are empty; have the agent read the shots first
3. **Generate**: 9 calls (57 s), several shots each. Each shot gets one source frame for composition (subtitles erased, in `remake/refs/`), the swapped-in people, animals and products get reference images, and the prompt lists the shots in order
4. **Adapt the prompts to your model**: each unit's draft is already laid out in MiniMax H3 / H3 Max's shot, tag and audio format; refine it against the model's prompt guide before generating, or have the agent rewrite it against the guide
5. **Motion graphics**: have the agent make an editable first version and change the text and pictures on top of it rather than starting from scratch; the first version is only a start, where it differs from the original is under “Code build”
6. **Voice**: the original is TTS voice-over; record it yourself or use TTS
7. **Edit**: follow the order and lengths in the shot list; the original has 36 shots at 1.7s each; 8 transitions under “Edit”
8. **Subtitles and styled text**: import `packaging/subtitles.srt` and replace the words; timing and style under “Packaging layer”
9. **Sound effects**: 21; place similar ones from a library at the times under “Sound”
10. **Put it together and compare**: hand the shots you made to the agent; it places them on the original timeline, keeps the original where yours are missing, and renders a side-by-side comparison with the original

### AI generation

**9 generations, 57 s in total**

> ⚠️ G1, G2, G3, G4, G5, G6, G7, G8, G9: the prompts are the tool's drafts, already in MiniMax H3 / H3 Max's layout. Check them against the model's conventions and good prompts for similar shots, then put the finals into `remake/prompts.json` and have the agent check the format.

- **How it is generated**: multi-shot from key frames

| Part | Shots | Time | Length | Prepare |
|---|---|---|---|---|
| G1 | #1–#4 | 0.0–5.7s | 5.7s | reference images |
| G2 | #5–#7, #9 | 5.7–10.1s, 11.7–13.3s | generate 7s, trim to 6.0s | reference images |
| G3 | #10–#13 | 13.3–19.9s | 6.6s | reference images |
| G4 | #14–#17 | 19.9–29.1s | generate 10s, trim to 9.2s | reference images |
| G5 | #18–#20, #22 | 29.1–32.5s, 33.8–36.0s | 5.6s | reference images |
| G6 | #23–#26 | 36.0–43.5s | generate 8s, trim to 7.5s | reference images |
| G7 | #27–#30 | 43.5–49.9s | generate 7s, trim to 6.5s | reference images |
| G8 | #31–#34 | 49.9–55.9s | 5.9s | reference images |
| G9 | #35, #36 | 55.9–60.1s | generate 5s, trim to 4.3s | reference images |

<details class="ref"><summary>Why it is split this way</summary>

- Grouping: consecutive shots share a call where they fit, ≤10s per call, ≤4 shots; a long stretch is cut at a scene change first
- Inputs: the model also takes reference video, but key frames are used here: one key frame per shot fixes composition and look, swapped-in things get their own images
- Audio: the model can generate action sound effects and ambience along with the picture; voice-over is better done as separate TTS and mixed in, so copy and timing stay editable
- Packaging: the text label, sticker, subtitle, styled text, counter on the generated shots is post-production packaging: keep it out of the prompts (erased from source references) and lay it back on from the packaging timeline after generation

</details>

<details><summary>Frames to make first (34)</summary>

When swapping people or products, or switching to shot-by-shot image-to-video, prepare each shot's first frame as below:

| Shot | Role | How | Reference images | Save as |
|---|---|---|---|---|
| #1 | first frame | text-to-image (or low-denoise I2I from source frame) | `shots/shot_001_first.jpg` (source first frame: composition and style reference) | `remake/redrawn/shot001.png` |
| #2 | first frame | text-to-image (or low-denoise I2I from source frame) | `shots/shot_002_first.jpg` (source first frame: composition and style reference) | `remake/redrawn/shot002.png` |
| #3 | first frame | text-to-image (or low-denoise I2I from source frame) | `shots/shot_003_first.jpg` (source first frame: composition and style reference) | `remake/redrawn/shot003.png` |
| #4 | first frame | text-to-image (or low-denoise I2I from source frame) | `shots/shot_004_first.jpg` (source first frame: composition and style reference) | `remake/redrawn/shot004.png` |
| #5 | first frame | text-to-image (or low-denoise I2I from source frame) | `shots/shot_005_first.jpg` (source first frame: composition and style reference) | `remake/redrawn/shot005.png` |
| #6 | first frame | text-to-image (or low-denoise I2I from source frame) | `shots/shot_006_first.jpg` (source first frame: composition and style reference) | `remake/redrawn/shot006.png` |
| #7 | first frame | text-to-image (or low-denoise I2I from source frame) | `shots/shot_007_first.jpg` (source first frame: composition and style reference) | `remake/redrawn/shot007.png` |
| #9 | first frame | text-to-image (or low-denoise I2I from source frame) | `shots/shot_009_first.jpg` (source first frame: composition and style reference) | `remake/redrawn/shot009.png` |
| #10 | first frame | text-to-image (or low-denoise I2I from source frame) | `shots/shot_010_first.jpg` (source first frame: composition and style reference) | `remake/redrawn/shot010.png` |
| #11 | first frame | text-to-image (or low-denoise I2I from source frame) | `shots/shot_011_first.jpg` (source first frame: composition and style reference) | `remake/redrawn/shot011.png` |
| #12 | first frame | text-to-image (or low-denoise I2I from source frame) | `shots/shot_012_first.jpg` (source first frame: composition and style reference) | `remake/redrawn/shot012.png` |
| #13 | first frame | text-to-image (or low-denoise I2I from source frame) | `shots/shot_013_first.jpg` (source first frame: composition and style reference) | `remake/redrawn/shot013.png` |
| #14 | first frame | text-to-image (or low-denoise I2I from source frame) | `shots/shot_014_first.jpg` (source first frame: composition and style reference) | `remake/redrawn/shot014.png` |
| #15 | first frame | text-to-image (or low-denoise I2I from source frame) | `shots/shot_015_first.jpg` (source first frame: composition and style reference) | `remake/redrawn/shot015.png` |
| #16 | first frame | text-to-image (or low-denoise I2I from source frame) | `shots/shot_016_first.jpg` (source first frame: composition and style reference) | `remake/redrawn/shot016.png` |
| #17 | first frame | text-to-image (or low-denoise I2I from source frame) | `shots/shot_017_first.jpg` (source first frame: composition and style reference) | `remake/redrawn/shot017.png` |
| #18 | first frame | text-to-image (or low-denoise I2I from source frame) | `shots/shot_018_first.jpg` (source first frame: composition and style reference) | `remake/redrawn/shot018.png` |
| #19 | first frame | text-to-image (or low-denoise I2I from source frame) | `shots/shot_019_first.jpg` (source first frame: composition and style reference) | `remake/redrawn/shot019.png` |
| #20 | first frame | text-to-image (or low-denoise I2I from source frame) | `shots/shot_020_first.jpg` (source first frame: composition and style reference) | `remake/redrawn/shot020.png` |
| #22 | first frame | text-to-image (or low-denoise I2I from source frame) | `shots/shot_022_first.jpg` (source first frame: composition and style reference) | `remake/redrawn/shot022.png` |
| #23 | first frame | text-to-image (or low-denoise I2I from source frame) | `shots/shot_023_first.jpg` (source first frame: composition and style reference) | `remake/redrawn/shot023.png` |
| #24 | first frame | text-to-image (or low-denoise I2I from source frame) | `shots/shot_024_first.jpg` (source first frame: composition and style reference) | `remake/redrawn/shot024.png` |
| #25 | first frame | text-to-image (or low-denoise I2I from source frame) | `shots/shot_025_first.jpg` (source first frame: composition and style reference) | `remake/redrawn/shot025.png` |
| #26 | first frame | text-to-image (or low-denoise I2I from source frame) | `shots/shot_026_first.jpg` (source first frame: composition and style reference) | `remake/redrawn/shot026.png` |
| #27 | first frame | text-to-image (or low-denoise I2I from source frame) | `shots/shot_027_first.jpg` (source first frame: composition and style reference) | `remake/redrawn/shot027.png` |
| #28 | first frame | text-to-image (or low-denoise I2I from source frame) | `shots/shot_028_first.jpg` (source first frame: composition and style reference) | `remake/redrawn/shot028.png` |
| #29 | first frame | text-to-image (or low-denoise I2I from source frame) | `shots/shot_029_first.jpg` (source first frame: composition and style reference) | `remake/redrawn/shot029.png` |
| #30 | first frame | text-to-image (or low-denoise I2I from source frame) | `shots/shot_030_first.jpg` (source first frame: composition and style reference) | `remake/redrawn/shot030.png` |
| #31 | first frame | text-to-image (or low-denoise I2I from source frame) | `shots/shot_031_first.jpg` (source first frame: composition and style reference) | `remake/redrawn/shot031.png` |
| #32 | first frame | text-to-image (or low-denoise I2I from source frame) | `shots/shot_032_first.jpg` (source first frame: composition and style reference) | `remake/redrawn/shot032.png` |
| #33 | first frame | text-to-image (or low-denoise I2I from source frame) | `shots/shot_033_first.jpg` (source first frame: composition and style reference) | `remake/redrawn/shot033.png` |
| #34 | first frame | text-to-image (or low-denoise I2I from source frame) | `shots/shot_034_first.jpg` (source first frame: composition and style reference) | `remake/redrawn/shot034.png` |
| #35 | first frame | text-to-image (or low-denoise I2I from source frame) | `shots/shot_035_first.jpg` (source first frame: composition and style reference) | `remake/redrawn/shot035.png` |
| #36 | first frame | text-to-image (or low-denoise I2I from source frame) | `shots/shot_036_first.jpg` (source first frame: composition and style reference) | `remake/redrawn/shot036.png` |

- **#1 first frame (text-to-image (or low-denoise I2I from source frame))**
  - Image prompt: Vertical 9:16. medium close-up, subject in the right of the frame, camera push-in
- **#2 first frame (text-to-image (or low-denoise I2I from source frame))**
  - Image prompt: Vertical 9:16. medium shot, subject centred in frame, camera push-in
- **#3 first frame (text-to-image (or low-denoise I2I from source frame))**
  - Image prompt: Vertical 9:16. medium shot, subject in the lower middle of the frame, camera push-in
- **#4 first frame (text-to-image (or low-denoise I2I from source frame))**
  - Image prompt: Vertical 9:16. medium shot, subject in the lower middle of the frame, camera push-in
- **#5 first frame (text-to-image (or low-denoise I2I from source frame))**
  - Image prompt: Vertical 9:16. medium close-up, subject in the lower middle of the frame, camera push-in
- **#6 first frame (text-to-image (or low-denoise I2I from source frame))**
  - Image prompt: Vertical 9:16. medium close-up, subject in the lower middle of the frame
- **#7 first frame (text-to-image (or low-denoise I2I from source frame))**
  - Image prompt: Vertical 9:16. medium close-up, subject centred in frame, camera push-in
- **#9 first frame (text-to-image (or low-denoise I2I from source frame))**
  - Image prompt: Vertical 9:16. medium shot, subject centred in frame, camera push-in
- **#10 first frame (text-to-image (or low-denoise I2I from source frame))**
  - Image prompt: Vertical 9:16. medium close-up, subject in the upper right of the frame, camera push-in
- **#11 first frame (text-to-image (or low-denoise I2I from source frame))**
  - Image prompt: Vertical 9:16. medium shot, subject in the upper middle of the frame, camera push-in
- **#12 first frame (text-to-image (or low-denoise I2I from source frame))**
  - Image prompt: Vertical 9:16. medium close-up, subject centred in frame, camera push-in
- **#13 first frame (text-to-image (or low-denoise I2I from source frame))**
  - Image prompt: Vertical 9:16. medium close-up, subject centred in frame, camera push-in
- **#14 first frame (text-to-image (or low-denoise I2I from source frame))**
  - Image prompt: Vertical 9:16. medium close-up, subject in the lower middle of the frame, camera push-in
- **#15 first frame (text-to-image (or low-denoise I2I from source frame))**
  - Image prompt: Vertical 9:16. medium close-up, subject in the right of the frame, camera push-in
- **#16 first frame (text-to-image (or low-denoise I2I from source frame))**
  - Image prompt: Vertical 9:16. medium close-up, subject centred in frame, camera pull-out
- **#17 first frame (text-to-image (or low-denoise I2I from source frame))**
  - Image prompt: Vertical 9:16. medium close-up, subject in the upper middle of the frame
- **#18 first frame (text-to-image (or low-denoise I2I from source frame))**
  - Image prompt: Vertical 9:16. close-up, subject in the upper left of the frame, camera push-in
- **#19 first frame (text-to-image (or low-denoise I2I from source frame))**
  - Image prompt: Vertical 9:16. medium shot, subject in the lower middle of the frame, camera pan / track
- **#20 first frame (text-to-image (or low-denoise I2I from source frame))**
  - Image prompt: Vertical 9:16. close-up, subject in the lower middle of the frame
- **#22 first frame (text-to-image (or low-denoise I2I from source frame))**
  - Image prompt: Vertical 9:16. medium close-up, subject in the left of the frame, camera push-in
- **#23 first frame (text-to-image (or low-denoise I2I from source frame))**
  - Image prompt: Vertical 9:16. medium close-up, subject in the left of the frame, camera push-in
- **#24 first frame (text-to-image (or low-denoise I2I from source frame))**
  - Image prompt: Vertical 9:16. medium shot, subject in the lower right of the frame
- **#25 first frame (text-to-image (or low-denoise I2I from source frame))**
  - Image prompt: Vertical 9:16. medium close-up, subject in the upper middle of the frame, camera push-in
- **#26 first frame (text-to-image (or low-denoise I2I from source frame))**
  - Image prompt: Vertical 9:16. medium shot, subject in the lower middle of the frame, camera push-in
- **#27 first frame (text-to-image (or low-denoise I2I from source frame))**
  - Image prompt: Vertical 9:16. medium close-up, subject in the lower middle of the frame, camera pan / track
- **#28 first frame (text-to-image (or low-denoise I2I from source frame))**
  - Image prompt: Vertical 9:16. medium shot, subject in the lower right of the frame, camera push-in
- **#29 first frame (text-to-image (or low-denoise I2I from source frame))**
  - Image prompt: Vertical 9:16. medium shot, subject centred in frame, camera pull-out
- **#30 first frame (text-to-image (or low-denoise I2I from source frame))**
  - Image prompt: Vertical 9:16. medium close-up, subject centred in frame
- **#31 first frame (text-to-image (or low-denoise I2I from source frame))**
  - Image prompt: Vertical 9:16. full shot, subject in the lower middle of the frame
- **#32 first frame (text-to-image (or low-denoise I2I from source frame))**
  - Image prompt: Vertical 9:16. medium shot, subject in the lower middle of the frame, camera push-in
- **#33 first frame (text-to-image (or low-denoise I2I from source frame))**
  - Image prompt: Vertical 9:16. medium close-up, subject centred in frame
- **#34 first frame (text-to-image (or low-denoise I2I from source frame))**
  - Image prompt: Vertical 9:16. medium close-up, subject centred in frame, camera pan / track
- **#35 first frame (text-to-image (or low-denoise I2I from source frame))**
  - Image prompt: Vertical 9:16. medium shot, subject in the lower middle of the frame, camera push-in
- **#36 first frame (text-to-image (or low-denoise I2I from source frame))**
  - Image prompt: Vertical 9:16. medium shot, subject in the lower right of the frame, camera push-in

</details>

<details><summary>G1 · shots #1–#4 · 5.7s</summary>

- reference images: source frames of shots #1, #2, #3, #4 (subtitles erased)

Draft prompt (in MiniMax H3 / H3 Max's layout; check it and put the final into remake/prompts.json before generating):

```text
integrated_multimodal_description: Generate the shots below in order in one go, hard cuts between them; each shot takes composition, size and camera from its source frame image. Vertical 9:16; soft frontal light, warm tones, background clearly blurred.
[Shot 1] (no description: write one in the image review) (composition: <Picture 1>)
[Shot 2] At 00:01.667, the camera cuts to: (no description: write one in the image review) (composition: <Picture 2>)
[Shot 3] At 00:03.000, the camera cuts to: (no description: write one in the image review) (composition: <Picture 3>)
[Shot 4] At 00:03.700, the camera cuts to: (no description: write one in the image review) (composition: <Picture 4>)
overall_soundscape: Only the natural sounds of the actions on screen.
non_diegetic_music: N/A
```

</details>

<details><summary>G2 · shots #5–#7, #9 · 6.0s</summary>

- reference images: source frames of shots #5, #6, #7, #9 (subtitles erased)

- these shots are separated by inserts in the cut: generate them together and put the inserts back in the edit

Draft prompt (in MiniMax H3 / H3 Max's layout; check it and put the final into remake/prompts.json before generating):

```text
integrated_multimodal_description: Generate the shots below in order in one go, hard cuts between them; each shot takes composition, size and camera from its source frame image. Vertical 9:16; soft frontal light, warm tones, background clearly blurred.
[Shot 1] (no description: write one in the image review) (composition: <Picture 1>)
[Shot 2] At 00:01.667, the camera cuts to: (no description: write one in the image review) (composition: <Picture 2>)
[Shot 3] At 00:02.500, the camera cuts to: (no description: write one in the image review) (composition: <Picture 3>)
[Shot 4] At 00:04.400, the camera cuts to: (no description: write one in the image review) (composition: <Picture 4>)
overall_soundscape: Only the natural sounds of the actions on screen.
non_diegetic_music: N/A
```

</details>

<details><summary>G3 · shots #10–#13 · 6.6s</summary>

- reference images: source frames of shots #10, #11, #12, #13 (subtitles erased)

Draft prompt (in MiniMax H3 / H3 Max's layout; check it and put the final into remake/prompts.json before generating):

```text
integrated_multimodal_description: Generate the shots below in order in one go, hard cuts between them; each shot takes composition, size and camera from its source frame image. Vertical 9:16; soft frontal light, warm tones, background clearly blurred.
[Shot 1] (no description: write one in the image review) (composition: <Picture 1>)
[Shot 2] At 00:01.367, the camera cuts to: (no description: write one in the image review) (composition: <Picture 2>)
[Shot 3] At 00:03.234, the camera cuts to: (no description: write one in the image review) (composition: <Picture 3>)
[Shot 4] At 00:04.967, the camera cuts to: (no description: write one in the image review) (composition: <Picture 4>)
overall_soundscape: Only the natural sounds of the actions on screen.
non_diegetic_music: N/A
```

</details>

<details><summary>G4 · shots #14–#17 · 9.2s</summary>

- reference images: source frames of shots #14, #15, #16, #17 (subtitles erased)

Draft prompt (in MiniMax H3 / H3 Max's layout; check it and put the final into remake/prompts.json before generating):

```text
integrated_multimodal_description: Generate the shots below in order in one go, hard cuts between them; each shot takes composition, size and camera from its source frame image. Vertical 9:16; soft frontal light, warm tones, background clearly blurred.
[Shot 1] (no description: write one in the image review) (composition: <Picture 1>)
[Shot 2] At 00:02.733, the camera cuts to: (no description: write one in the image review) (composition: <Picture 2>)
[Shot 3] At 00:04.566, the camera cuts to: (no description: write one in the image review) (composition: <Picture 3>)
[Shot 4] At 00:07.033, the camera cuts to: (no description: write one in the image review) (composition: <Picture 4>)
overall_soundscape: Only the natural sounds of the actions on screen.
non_diegetic_music: N/A
```

</details>

<details><summary>G5 · shots #18–#20, #22 · 5.6s</summary>

- reference images: source frames of shots #18, #19, #20, #22 (subtitles erased)

- these shots are separated by inserts in the cut: generate them together and put the inserts back in the edit

Draft prompt (in MiniMax H3 / H3 Max's layout; check it and put the final into remake/prompts.json before generating):

```text
integrated_multimodal_description: Generate the shots below in order in one go, hard cuts between them; each shot takes composition, size and camera from its source frame image. Vertical 9:16; soft frontal light, warm tones, background clearly blurred.
[Shot 1] (no description: write one in the image review) (composition: <Picture 1>)
[Shot 2] At 00:01.167, the camera cuts to: (no description: write one in the image review) (composition: <Picture 2>)
[Shot 3] At 00:02.100, the camera cuts to: (no description: write one in the image review) (composition: <Picture 3>)
[Shot 4] At 00:03.367, the camera cuts to: (no description: write one in the image review) (composition: <Picture 4>)
overall_soundscape: Only the natural sounds of the actions on screen.
non_diegetic_music: N/A
```

</details>

<details><summary>G6 · shots #23–#26 · 7.5s</summary>

- reference images: source frames of shots #23, #24, #25, #26 (subtitles erased)

Draft prompt (in MiniMax H3 / H3 Max's layout; check it and put the final into remake/prompts.json before generating):

```text
integrated_multimodal_description: Generate the shots below in order in one go, hard cuts between them; each shot takes composition, size and camera from its source frame image. Vertical 9:16; soft frontal light, warm tones, background clearly blurred.
[Shot 1] (no description: write one in the image review) (composition: <Picture 1>)
[Shot 2] At 00:00.967, the camera cuts to: (no description: write one in the image review) (composition: <Picture 2>)
[Shot 3] At 00:02.467, the camera cuts to: (no description: write one in the image review) (composition: <Picture 3>)
[Shot 4] At 00:05.467, the camera cuts to: (no description: write one in the image review) (composition: <Picture 4>)
overall_soundscape: Only the natural sounds of the actions on screen.
non_diegetic_music: N/A
```

</details>

<details><summary>G7 · shots #27–#30 · 6.5s</summary>

- reference images: source frames of shots #27, #28, #29, #30 (subtitles erased)

Draft prompt (in MiniMax H3 / H3 Max's layout; check it and put the final into remake/prompts.json before generating):

```text
integrated_multimodal_description: Generate the shots below in order in one go, hard cuts between them; each shot takes composition, size and camera from its source frame image. Vertical 9:16; soft frontal light, warm tones, background clearly blurred.
[Shot 1] (no description: write one in the image review) (composition: <Picture 1>)
[Shot 2] At 00:02.467, the camera cuts to: (no description: write one in the image review) (composition: <Picture 2>)
[Shot 3] At 00:03.067, the camera cuts to: (no description: write one in the image review) (composition: <Picture 3>)
[Shot 4] At 00:04.867, the camera cuts to: (no description: write one in the image review) (composition: <Picture 4>)
overall_soundscape: Only the natural sounds of the actions on screen.
non_diegetic_music: N/A
```

</details>

<details><summary>G8 · shots #31–#34 · 5.9s</summary>

- reference images: source frames of shots #31, #32, #33, #34 (subtitles erased)

Draft prompt (in MiniMax H3 / H3 Max's layout; check it and put the final into remake/prompts.json before generating):

```text
integrated_multimodal_description: Generate the shots below in order in one go, hard cuts between them; each shot takes composition, size and camera from its source frame image. Vertical 9:16; soft frontal light, warm tones, background clearly blurred.
[Shot 1] (no description: write one in the image review) (composition: <Picture 1>)
[Shot 2] At 00:02.567, the camera cuts to: (no description: write one in the image review) (composition: <Picture 2>)
[Shot 3] At 00:03.500, the camera cuts to: (no description: write one in the image review) (composition: <Picture 3>)
[Shot 4] At 00:04.533, the camera cuts to: (no description: write one in the image review) (composition: <Picture 4>)
overall_soundscape: Only the natural sounds of the actions on screen.
non_diegetic_music: N/A
```

</details>

<details><summary>G9 · shots #35, #36 · 4.3s</summary>

- reference images: source frames of shots #35, #36 (subtitles erased)

Draft prompt (in MiniMax H3 / H3 Max's layout; check it and put the final into remake/prompts.json before generating):

```text
integrated_multimodal_description: Generate the shots below in order in one go, hard cuts between them; each shot takes composition, size and camera from its source frame image. Vertical 9:16; soft frontal light, warm tones, background clearly blurred.
[Shot 1] (no description: write one in the image review) (composition: <Picture 1>)
[Shot 2] At 00:01.600, the camera cuts to: (no description: write one in the image review) (composition: <Picture 2>)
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

- Part 1: shots #8 (10.1–11.7s)
- Part 2: shots #21 (32.5–33.8s)

Remake assets (all in the report folder; hand them over together with the data below to whoever writes the code, or to an LLM):
- `shots/shot_XXX_first.jpg` / `_last.jpg`: first / last frame of each shot at full size, for layout, type size and margins
- `shots/shot_XXX_strip.jpg`: key frames about every 0.5 s, to follow the animation
- `shots/shot_XXX_elements.jpg` and `_el_NN.jpg` / `_st_NN.jpg` / `_ly_NN.jpg`: full-size crop of every element once settled, numbered as in the motion timeline; redraw shapes from them, cut out icons, logos and illustrations that cannot be redrawn
- `packaging/overlays.ass`, `packaging/timeline.json`: timing, position and colour of the text

How to build the pictures (by the measured picture type):
- vector shapes: SVG shapes + interpolate() / spring() keyframes, positions and timing measured from the frame
- gradients / colour fields: CSS linear / radial gradients, or a few large circles with filter: blur() drifting slowly; glass cards with backdrop-filter

| Shot | Time | Build | Picture | Camera | Colours | On-screen text |
|---|---|---|---|---|---|---|
| #8 | 10.1–11.7s | vector shapes | (to fill from the images: what the elements form and how they move) | push in 42%/s, picture drifts right, rotates | ground #8cbce0 · #bbf26a #fdf2c7 #f4d499 #609662 · drawn #4e8c57 #594a24 #e2f4a3 #a88a60 | LEAVESGERMANY |
| #21 | 32.5–33.8s | gradients / colour fields | (to fill from the images: what the elements form and how they move) | picture drifts left | ground #3e5167 · #735b47 #a09aa3 #787887 #977764 · drawn #d9dceb #9da5c9 #8b7e83 #271c25 | — |

**Picture scenes** (a new scene whenever what is drawn moves or changes shape as a whole inside a shot. `frames/` holds first / middle / last full-size frames per scene, `scene_XX_layer.png` the drawn layer of the middle frame (background and text removed, alpha by how strongly it stands out), `frames/points/scene_XX.json` samples of that layer, one `x y r g b a` per row with x, y in 0–1. Place particles, trace lines or redraw shapes from these instead of guessing from a description. `track` in `frames/scenes.json` follows the layer's centre and spread over time)

| Scene | Shot | Time | Ground | Background glow | Drawn colours | Pieces | Area (x0 y0 x1 y1) | Motion |
|---|---|---|---|---|---|---|---|---|
| scene_01 | #8 | 10.1–11.7s | #bbd38e | #5b9b66, centre (0.44, 0.27), radius 0.24 | #4d814d #bbd96b #f8f4c2 | 72 | 0.04 0.13 0.98 0.75 | zoom in 6%/s, turns clockwise 1.1°/s, pans (+5.0%, +9.4%)/s |
| scene_02 | #21 | 32.5–33.8s | #452648 | #e9e8ec, centre (0.75, 0.81), radius 0.29 | #d1d9ed #8690b1 #050413 | 53 | 0.01 0.21 0.98 0.95 | near still |

Per-shot motion timeline (measured: positions in % of frame width / height, colours sampled once the element settles; read together with the key-frame strip)

<details class="ref"><summary>Motion #8 10.1–11.7s · 1 events</summary>

![#8 10.1–11.7s](shots/shot_008_strip.jpg)

- Ground #8cbce0; other main colours #bbf26a #fdf2c7 #f4d499 #609662; drawn layer #4e8c57 #594a24 #e2f4a3 #a88a60
Element crops (numbers match the motion list below; L = the continuously moving layer mid-shot and at the end, S = elements that never move), full-size files in `shots/`:

![#8 10.1–11.7s](shots/shot_008_elements.jpg)

- [crop L1](shots/shot_008_ly_01.jpg) [crop L2](shots/shot_008_ly_02.jpg) · Continuous layer: 95% of the frame moves through the whole shot (x 0%–100%, y 0%–100%), e.g. drifting gradients, particle flow, breathing glow
1. 11.37–11.63s · bottom right (x 78%–100%, y 74%–100%) · changes, moves rightward, ease-in · #d1c36e · [crop](shots/shot_008_el_01.jpg)

</details>

<details class="ref"><summary>Motion #21 32.5–33.8s · 4 events</summary>

![#21 32.5–33.8s](shots/shot_021_strip.jpg)

- Ground #3e5167; other main colours #735b47 #a09aa3 #787887 #977764; drawn layer #d9dceb #9da5c9 #8b7e83 #271c25
Element crops (numbers match the motion list below; L = the continuously moving layer mid-shot and at the end, S = elements that never move), full-size files in `shots/`:

![#21 32.5–33.8s](shots/shot_021_elements.jpg)

- [crop L1](shots/shot_021_ly_01.jpg) [crop L2](shots/shot_021_ly_02.jpg) · Continuous layer: 56% of the frame moves through the whole shot (x 0%–100%, y 6%–100%), e.g. drifting gradients, particle flow, breathing glow
1. 33.20–33.73s · middle (x 27%–98%, y 42%–70%) · changes, unfolds upward (draw-on / grow / wipe), ease-in · #9e766e · text “HCI: HNO3 3:1 / and that” · [crop](shots/shot_021_el_01.jpg)
2. 33.67–33.73s · top (x 0%–100%, y 0%–35%) · disappears, instant · #001449 · text “SVERIGE” · [crop](shots/shot_021_el_02.jpg)
3. 33.67–33.73s · bottom right (x 60%–100%, y 60%–92%) · changes, instant · #a3a8a0 · [crop](shots/shot_021_el_03.jpg)
4. 33.67–33.73s · bottom left (x 0%–49%, y 74%–100%) · changes, unfolds rightward (draw-on / grow / wipe), instant · #97906f · [crop](shots/shot_021_el_04.jpg)

</details>

### Edit

- Cut in the order and lengths of the shot list
- Rhythm: 1.7s per shot; transitions cut×27, dissolve×3, jump cut×3, whip pan×1, zoom transition×1

**Transitions**

| Time | Into shot | Transition |
|---|---|---|
| 8.2–8.3s | #7 | whip pan, leftwards, 0.1s |
| 26.9–27.0s | #17 | dissolve, 0.2s |
| 31.1–31.3s | #20 | dissolve, 0.2s |
| 36.0–36.0s | #23 | dissolve, a few frames |
| 38.5–38.5s | #25 | zoom transition |

## Appendix

### Shot by shot

Each shot has two parts: what is visible on screen, and how the tools infer it was made (with the basis); remake prompts last. Folded by default.

<details class="ref"><summary>#1 00:00.000–00:01.667 · 3D render + code / editor overlays (subtitles)</summary>

![shot_001](shots/shot_001.jpg)

**Visible on screen** (check against the frames)
- Framing / light: medium close-up; right of centre; camera push-in; key light frontal (from the camera side; both sides of the subject about equally bright); soft light (almost no lit / shadow edge); warm tone
- Text track (subtitle/middle): the Nazis / marched / Copenhagen / achemist

**How it was made, as inferred by the tools** (inferred, not seen)
- Inference: 3D render 49%, code / template render 18%, AI-generated video 15% (deterministic)
- Material: rendered by the creator
- Basis (tool measurements, not necessarily visible to the eye):
  - Rendered texture: 39% flat colour blocks, 95% of pixels use only 121 colours, 40% axis-aligned edges
  - Platform transcode (YouTube) has compressed the sensor noise away: noise cues no longer apply, live action vs AI rests on frame rate and picture content

- Remake: 3D render: a video model gives an approximation (see the generation units); for precise multiple angles, model in 3D and render in Blender

</details>

<details class="ref"><summary>#2 00:01.667–00:03.000 · 3D render + code / editor overlays (subtitles)</summary>

![shot_002](shots/shot_002.jpg)

**Visible on screen** (check against the frames)
- Framing / light: medium shot; centred; camera push-in; key light frontal (from the camera side; both sides of the subject about equally bright); soft light (almost no lit / shadow edge); warm tone
- Text track (subtitle/middle): TEORhia twSK FY / gold

**How it was made, as inferred by the tools** (inferred, not seen)
- Inference: 3D render 63%, code / template render 23%, AI-generated video 4% (deterministic)
- Material: rendered by the creator
- Basis (tool measurements, not necessarily visible to the eye):
  - Rendered texture: 57% flat colour blocks, 95% of pixels use only 56 colours, 70% axis-aligned edges
  - Platform transcode (YouTube) has compressed the sensor noise away: noise cues no longer apply, live action vs AI rests on frame rate and picture content

- Remake: 3D render: a video model gives an approximation (see the generation units); for precise multiple angles, model in 3D and render in Blender

</details>

<details class="ref"><summary>#3 00:03.000–00:03.700 · 3D render + code / editor overlays (subtitles, text labels)</summary>

![shot_003](shots/shot_003.jpg)

**Visible on screen** (check against the frames)
- Framing / light: medium shot; centred; camera push-in; key light frontal (from the camera side; both sides of the subject about equally bright); soft light (almost no lit / shadow edge); warm tone
- Text track (text/bottom): HCI:HNO3 3 :1
- Text track (subtitle/middle): Prize / AQUA REGIA / medals
- Text track (text/middle): M.VON

**How it was made, as inferred by the tools** (inferred, not seen)
- Inference: 3D render 51%, code / template render 36%, AI-generated video 3% (deterministic)
- Material: rendered by the creator
- Basis (tool measurements, not necessarily visible to the eye):
  - Rendered texture: 67% flat colour blocks, 95% of pixels use only 49 colours, 46% axis-aligned edges
  - Platform transcode (YouTube) has compressed the sensor noise away: noise cues no longer apply, live action vs AI rests on frame rate and picture content

- Remake: 3D render: a video model gives an approximation (see the generation units); for precise multiple angles, model in 3D and render in Blender

</details>

<details class="ref"><summary>#4 00:03.700–00:05.700 · 3D render + code / editor overlays (subtitles, text labels, animated sticker / GIF)</summary>

![shot_004](shots/shot_004.jpg)

**Visible on screen** (check against the frames)
- Framing / light: medium shot; centred; camera push-in; key light frontal (from the camera side; both sides of the subject about equally bright); soft light (almost no lit / shadow edge); warm tone
- Text track (subtitle/bottom): HCI: HNO3:1 / HCI: HNO3 3:1
- Text track (text/bottom): HCI: HNO3 3:1
- Text track (subtitle/middle): AQUA REGIA / by dropping / AQUA / REGIA

**How it was made, as inferred by the tools** (inferred, not seen)
- Inference: 3D render 51%, code / template render 20%, AI-generated video 13% (deterministic)
- Material: rendered by the creator
- Basis (tool measurements, not necessarily visible to the eye):
  - Rendered texture: 45% flat colour blocks, 95% of pixels use only 103 colours, 56% axis-aligned edges
  - Platform transcode (YouTube) has compressed the sensor noise away: noise cues no longer apply, live action vs AI rests on frame rate and picture content

- Remake: 3D render: a video model gives an approximation (see the generation units); for precise multiple angles, model in 3D and render in Blender

</details>

<details class="ref"><summary>#5 00:05.700–00:07.367 · 3D render + code / editor overlays (subtitles, animated sticker / GIF)</summary>

![shot_005](shots/shot_005.jpg)

**Visible on screen** (check against the frames)
- Framing / light: medium close-up; centred; camera push-in; key light frontal (from the camera side; both sides of the subject about equally bright); soft light (almost no lit / shadow edge); warm tone
- Text track (subtitle/middle): to two / physicists / who'd defied

**How it was made, as inferred by the tools** (inferred, not seen)
- Inference: 3D render 46%, AI-generated video 17%, code / template render 16% (deterministic)
- Material: rendered by the creator
- Basis (tool measurements, not necessarily visible to the eye):
  - Platform transcode (YouTube) has compressed the sensor noise away: noise cues no longer apply, live action vs AI rests on frame rate and picture content

- Remake: 3D render: a video model gives an approximation (see the generation units); for precise multiple angles, model in 3D and render in Blender

</details>

<details class="ref"><summary>#6 00:07.367–00:08.200 · 3D render + code / editor overlays (subtitles)</summary>

![shot_006](shots/shot_006.jpg)

**Visible on screen** (check against the frames)
- Framing / light: medium close-up; centred; key light frontal (from the camera side; both sides of the subject about equally bright); soft light (almost no lit / shadow edge); warm tone
- Text track (subtitle/middle): who'd defied / Hitler,

**How it was made, as inferred by the tools** (inferred, not seen)
- Inference: 3D render 42%, code / template render 19%, AI-generated video 18% (deterministic)
- Material: rendered by the creator
- Basis (tool measurements, not necessarily visible to the eye):
  - Platform transcode (YouTube) has compressed the sensor noise away: noise cues no longer apply, live action vs AI rests on frame rate and picture content

- Remake: 3D render: a video model gives an approximation (see the generation units); for precise multiple angles, model in 3D and render in Blender

</details>

<details class="ref"><summary>#7 00:08.200–00:10.100 · 3D render + code / editor overlays (subtitles, text labels)</summary>

![shot_007](shots/shot_007.jpg)

**Visible on screen** (check against the frames)
- Framing / light: medium close-up; centred; camera push-in; key light frame left, three-quarter front; medium-soft; warm tone
- Text on objects in the scene (not subtitles): J.FRANCK, MCMXXV, MCMXOXV
- Text track (subtitle/bottom): J.FRANCK / MCMXXV / MCMXOXV
- Text track (subtitle/middle): were engraved / on them. / Smuggling
- Text track (subtitle/middle): M. V. LAUE / MCMXIV
- Text track (subtitle/middle): OLD / RMANY

**How it was made, as inferred by the tools** (inferred, not seen)
- Inference: 3D render 56%, code / template render 16%, AI-generated video 12% (deterministic)
- Material: rendered by the creator
- Basis (tool measurements, not necessarily visible to the eye):
  - Rendered texture: 46% flat colour blocks, 95% of pixels use only 50 colours, 15% axis-aligned edges
  - Platform transcode (YouTube) has compressed the sensor noise away: noise cues no longer apply, live action vs AI rests on frame rate and picture content

- Remake: 3D render: a video model gives an approximation (see the generation units); for precise multiple angles, model in 3D and render in Blender

</details>

<details class="ref"><summary>#8 00:10.100–00:11.667 · code / template render</summary>

![shot_008](shots/shot_008.jpg)

**Visible on screen** (check against the frames)
- Text track (text in the picture/middle): out of / wasa / so if
- Text track (text in the picture/middle): NOGOLD
- Text track (text in the picture/middle): LEAVESGERMANY
- Text track (text in the picture/middle): PENALTY:PRISON

**How it was made, as inferred by the tools** (inferred, not seen)
- Inference: code / template render 50%, 3D render 37%, AI-generated video 5% (deterministic)
- Material: rendered by the creator
- Basis (tool measurements, not necessarily visible to the eye):
  - Rendered texture: 53% flat colour blocks, 95% of pixels use only 62 colours, 53% axis-aligned edges
  - Platform transcode (YouTube) has compressed the sensor noise away: noise cues no longer apply, live action vs AI rests on frame rate and picture content

- Remake: Code render: have a strong coding model (such as Claude Opus 5.5 or later, or the Gemini 4 series) rebuild it in code from the rhythm, key frames and layout, optionally on an HTML video framework such as HyperFrames or Remotion; 100% controllable, no video model needed

</details>

<details class="ref"><summary>#9 00:11.667–00:13.300 · 3D render + code / editor overlays (subtitles, styled text)</summary>

![shot_009](shots/shot_009.jpg)

**Visible on screen** (check against the frames)
- Framing / light: medium shot; centred; camera push-in; key light frontal (from the camera side; both sides of the subject about equally bright); soft light (wide lit-to-shadow ramp); warm tone
- Text track (text/middle): 120
- Text track (subtitle/middle): the soldiers / those / medals,
- Text track (title/top): LAB. 3
- Text track (title/top): LAB. 3

**How it was made, as inferred by the tools** (inferred, not seen)
- Inference: 3D render 46%, AI-generated video 19%, live action 16% (deterministic)
- Material: rendered by the creator
- Basis (tool measurements, not necessarily visible to the eye):
  - Platform transcode (YouTube) has compressed the sensor noise away: noise cues no longer apply, live action vs AI rests on frame rate and picture content

- Remake: 3D render: a video model gives an approximation (see the generation units); for precise multiple angles, model in 3D and render in Blender

</details>

<details class="ref"><summary>#10 00:13.300–00:14.667 · 3D render + code / editor overlays (subtitles)</summary>

![shot_010](shots/shot_010.jpg)

**Visible on screen** (check against the frames)
- Framing / light: medium close-up; right of centre; camera push-in; key light frontal (from the camera side; both sides of the subject about equally bright); soft light (almost no lit / shadow edge); warm tone
- Text track (subtitle/middle): M.VON LAUE / J.FRANCK / VON LAUE / J.FRANCH
- Text track (subtitle/middle): men were / finished

**How it was made, as inferred by the tools** (inferred, not seen)
- Inference: 3D render 60%, code / template render 15%, AI-generated video 10% (deterministic)
- Material: rendered by the creator
- Basis (tool measurements, not necessarily visible to the eye):
  - Rendered texture: 44% flat colour blocks, 95% of pixels use only 71 colours, 37% axis-aligned edges
  - Platform transcode (YouTube) has compressed the sensor noise away: noise cues no longer apply, live action vs AI rests on frame rate and picture content

- Remake: 3D render: a video model gives an approximation (see the generation units); for precise multiple angles, model in 3D and render in Blender

</details>

<details class="ref"><summary>#11 00:14.667–00:16.533 · 3D render + code / editor overlays (subtitles, text labels)</summary>

![shot_011](shots/shot_011.jpg)

**Visible on screen** (check against the frames)
- Framing / light: medium shot; centred; camera push-in; key light frontal (from the camera side; both sides of the subject about equally bright); soft light (almost no lit / shadow edge); warm tone
- Text track (subtitle/middle): troops / the streets / outside, / AQUAREGIA
- Text track (subtitle/middle): APRIL / 1940
- Text track (text/middle): M.VONI

**How it was made, as inferred by the tools** (inferred, not seen)
- Inference: 3D render 34%, AI-generated video 28%, live action 23% (deterministic)
- Material: rendered by the creator
- Basis (tool measurements, not necessarily visible to the eye):
  - Platform transcode (YouTube) has compressed the sensor noise away: noise cues no longer apply, live action vs AI rests on frame rate and picture content

- Remake: 3D render: a video model gives an approximation (see the generation units); for precise multiple angles, model in 3D and render in Blender

</details>

<details class="ref"><summary>#12 00:16.533–00:18.267 · 3D render + code / editor overlays (subtitles, styled text)</summary>

![shot_012](shots/shot_012.jpg)

**Visible on screen** (check against the frames)
- Framing / light: medium close-up; centred; camera push-in; key light frontal (from the camera side; both sides of the subject about equally bright); soft light (almost no lit / shadow edge); warm tone
- Text on objects in the scene (not subtitles): APRIL, 1940
- Text track (subtitle/middle): APRIL / 1940
- Text track (subtitle/middle): AQUA REGIA / HCI:HNO, 3:1 / acid / AQUAREGIA

**How it was made, as inferred by the tools** (inferred, not seen)
- Inference: 3D render 49%, code / template render 18%, AI-generated video 15% (deterministic)
- Material: rendered by the creator
- Basis (tool measurements, not necessarily visible to the eye):
  - Rendered texture: 39% flat colour blocks, 95% of pixels use only 158 colours, 48% axis-aligned edges
  - Platform transcode (YouTube) has compressed the sensor noise away: noise cues no longer apply, live action vs AI rests on frame rate and picture content

- Remake: 3D render: a video model gives an approximation (see the generation units); for precise multiple angles, model in 3D and render in Blender

</details>

<details class="ref"><summary>#13 00:18.267–00:19.933 · 3D render + code / editor overlays (text labels, subtitles)</summary>

![shot_013](shots/shot_013.jpg)

**Visible on screen** (check against the frames)
- Framing / light: medium close-up; centred; camera push-in; key light frontal (from the camera side; both sides of the subject about equally bright); soft light (almost no lit / shadow edge); warm tone
- Text track (text/middle): 11
- Text track (text/middle): 10
- Text track (subtitle/middle): And waited. / Gold / is so
- Text track (title/top): 12 / 11

**How it was made, as inferred by the tools** (inferred, not seen)
- Inference: 3D render 58%, code / template render 22%, AI-generated video 7% (deterministic)
- Material: rendered by the creator
- Basis (tool measurements, not necessarily visible to the eye):
  - Rendered texture: 73% flat colour blocks, 95% of pixels use only 19 colours, 30% axis-aligned edges
  - Platform transcode (YouTube) has compressed the sensor noise away: noise cues no longer apply, live action vs AI rests on frame rate and picture content

- Remake: 3D render: a video model gives an approximation (see the generation units); for precise multiple angles, model in 3D and render in Blender

</details>

<details class="ref"><summary>#14 00:19.933–00:22.667 · 3D render + code / editor overlays (subtitles)</summary>

![shot_014](shots/shot_014.jpg)

**Visible on screen** (check against the frames)
- Framing / light: medium close-up; centred; camera push-in; key light frontal (from the camera side; both sides of the subject about equally bright); soft light (almost no lit / shadow edge); warm tone
- Text track (subtitle/middle): stubborn / hours / the last / bit of
- Text track (subtitle/middle): AQUA REGIA / HC: HNO, 3:1

**How it was made, as inferred by the tools** (inferred, not seen)
- Inference: 3D render 66%, code / template render 25%, AI-generated video 2% (deterministic)
- Material: rendered by the creator
- Basis (tool measurements, not necessarily visible to the eye):
  - Rendered texture: 49% flat colour blocks, 95% of pixels use only 29 colours, 47% axis-aligned edges
  - Platform transcode (YouTube) has compressed the sensor noise away: noise cues no longer apply, live action vs AI rests on frame rate and picture content

- Remake: 3D render: a video model gives an approximation (see the generation units); for precise multiple angles, model in 3D and render in Blender

</details>

<details class="ref"><summary>#15 00:22.667–00:24.500 · 3D render + code / editor overlays (subtitles)</summary>

![shot_015](shots/shot_015.jpg)

**Visible on screen** (check against the frames)
- Framing / light: medium close-up; right of centre; camera push-in; key light frontal (from the camera side; both sides of the subject about equally bright); soft light (wide lit-to-shadow ramp); warm tone
- Text on objects in the scene (not subtitles): AQUAREGIA, HCI:HNO, 3:1, AQUA REGIA
- Text track (subtitle/middle): AQUAREGIA / HCI:HNO, 3:1 / AQUA REGIA
- Text track (subtitle/middle): was left / jar of / HCI: HNO: 3:1 / liquid,

**How it was made, as inferred by the tools** (inferred, not seen)
- Inference: 3D render 44%, AI-generated video 21%, live action 18% (deterministic)
- Material: rendered by the creator
- Basis (tool measurements, not necessarily visible to the eye):
  - Platform transcode (YouTube) has compressed the sensor noise away: noise cues no longer apply, live action vs AI rests on frame rate and picture content

- Remake: 3D render: a video model gives an approximation (see the generation units); for precise multiple angles, model in 3D and render in Blender

</details>

<details class="ref"><summary>#16 00:24.500–00:26.967 · 3D render + code / editor overlays (subtitles)</summary>

![shot_016](shots/shot_016.jpg)

**Visible on screen** (check against the frames)
- Framing / light: medium close-up; centred; camera pull-out; key light frontal (from the camera side; both sides of the subject about equally bright); soft light (almost no lit / shadow edge); warm tone
- Text on objects in the scene (not subtitles): APR, AQUA REGIA, 1940, 940, AQUAREGIA
- Text track (subtitle/middle): APR / AQUA REGIA
- Text track (subtitle/middle): 1940 / 940 / AQUAREGIA / KCI:HNO, I:1
- Text track (subtitle/middle): so he / on a / between / of other

**How it was made, as inferred by the tools** (inferred, not seen)
- Inference: 3D render 48%, code / template render 22%, AI-generated video 14% (deterministic)
- Material: rendered by the creator
- Basis (tool measurements, not necessarily visible to the eye):
  - Rendered texture: 44% flat colour blocks, 95% of pixels use only 114 colours, 62% axis-aligned edges
  - Platform transcode (YouTube) has compressed the sensor noise away: noise cues no longer apply, live action vs AI rests on frame rate and picture content

- Remake: 3D render: a video model gives an approximation (see the generation units); for precise multiple angles, model in 3D and render in Blender

</details>

<details class="ref"><summary>#17 00:26.967–00:29.100 · 3D render + code / editor overlays (subtitles, static graphics)</summary>

![shot_017](shots/shot_017.jpg)

**Visible on screen** (check against the frames)
- Framing / light: medium close-up; centred; key light frontal (from the camera side; both sides of the subject about equally bright); soft light (almost no lit / shadow edge); warm tone
- Text track (text/middle): LAB.3
- Text track (subtitle/middle): AU+HNO+4HCI / + HAuCl4 + NO + 2 H20 / +HAUCh +NO+2H2O / .HCI
- Text track (subtitle/middle): 3:1 / Au
- Text track (subtitle/middle): later, / soldiers / the entire / They

**How it was made, as inferred by the tools** (inferred, not seen)
- Inference: 3D render 47%, AI-generated video 19%, live action 16% (deterministic)
- Material: rendered by the creator
- Basis (tool measurements, not necessarily visible to the eye):
  - Platform transcode (YouTube) has compressed the sensor noise away: noise cues no longer apply, live action vs AI rests on frame rate and picture content

- Remake: 3D render: a video model gives an approximation (see the generation units); for precise multiple angles, model in 3D and render in Blender

</details>

<details class="ref"><summary>#18 00:29.100–00:30.267 · AI-generated video + code / editor overlays (text labels)</summary>

![shot_018](shots/shot_018.jpg)

**Visible on screen** (check against the frames)
- Framing / light: close-up; left of centre; camera push-in; key light frontal (from the camera side; both sides of the subject about equally bright); soft light (almost no lit / shadow edge); warm tone
- Text track (text/middle): out drawers,

**How it was made, as inferred by the tools** (inferred, not seen)
- Inference: AI-generated video 30%, 3D render 29%, live action 24% (deterministic)
- ⚠️ To confirm: Live action / stop motion or AI, to confirm: no AIGC label; 24fps-source marks appear in AI video, stop motion and cinema-camera footage alike
- Material: AI-generated
- Basis (tool measurements, not necessarily visible to the eye):
  - A face covers 14% of the frame and appears in 50% of sampled frames: a close-up of a person, flat colour blocks mostly come from walls / clothing, rendered-texture cues down-weighted
  - Photographic texture: noise σ=0.03, 70 colours, 50% flat blocks
  - Platform transcode (YouTube) has compressed the sensor noise away: noise cues no longer apply, live action vs AI rests on frame rate and picture content

- Remake: Source is AI-generated: remake it with a video model; which shots share a call and what it is fed (the source clip, keyframes or first / last frames) depend on the chosen model, see the generation units in the remake plan

</details>

<details class="ref"><summary>#19 00:30.267–00:31.200 · 3D render + code / editor overlays (subtitles)</summary>

![shot_019](shots/shot_019.jpg)

**Visible on screen** (check against the frames)
- Framing / light: medium shot; centred; camera pan / track; key light frontal (from the camera side; both sides of the subject about equally bright); hard light (sharp shadow edge); warm tone
- Text track (subtitle/middle): papers, / and walked
- Text track (subtitle/middle): APR / AQUAREGIA / 1940

**How it was made, as inferred by the tools** (inferred, not seen)
- Inference: 3D render 48%, code / template render 17%, AI-generated video 16% (deterministic)
- Material: rendered by the creator
- Basis (tool measurements, not necessarily visible to the eye):
  - Rendered texture: 33% flat colour blocks, 95% of pixels use only 180 colours, 47% axis-aligned edges
  - Platform transcode (YouTube) has compressed the sensor noise away: noise cues no longer apply, live action vs AI rests on frame rate and picture content

- Remake: 3D render: a video model gives an approximation (see the generation units); for precise multiple angles, model in 3D and render in Blender

</details>

<details class="ref"><summary>#20 00:31.200–00:32.467 · AI-generated video + code / editor overlays (subtitles, static graphics)</summary>

![shot_020](shots/shot_020.jpg)

**Visible on screen** (check against the frames)
- Framing / light: close-up; centred; key light frontal (from the camera side; both sides of the subject about equally bright); soft light (almost no lit / shadow edge); warm tone
- Text track (subtitle/middle): APR / AQUA REGIA / HC:HNO, 31 / 1940
- Text track (subtitle/middle): past / the jar.

**How it was made, as inferred by the tools** (inferred, not seen)
- Inference: AI-generated video 32%, live action 27%, 3D render 17% (deterministic)
- ⚠️ To confirm: Live action / stop motion or AI, to confirm: no AIGC label; 24fps-source marks appear in AI video, stop motion and cinema-camera footage alike
- Material: AI-generated
- Basis (tool measurements, not necessarily visible to the eye):
  - A face covers 14% of the frame and appears in 83% of sampled frames: a close-up of a person, flat colour blocks mostly come from walls / clothing, rendered-texture cues down-weighted
  - Photographic texture: noise σ=0.09, 174 colours, 24% flat blocks
  - Platform transcode (YouTube) has compressed the sensor noise away: noise cues no longer apply, live action vs AI rests on frame rate and picture content
  - 83% of sampled frames show a frontal face on a fixed camera, voice on the audio track

- Remake: Source is AI-generated: remake it with a video model; which shots share a call and what it is fed (the source clip, keyframes or first / last frames) depend on the chosen model, see the generation units in the remake plan

</details>

<details class="ref"><summary>#21 00:32.467–00:33.767 · code / template render</summary>

![shot_021](shots/shot_021.jpg)

**Visible on screen** (check against the frames)
- Text track (text in the picture/middle): SVERIGE
- Text track (text in the picture/middle): Then / fled / and that
- Text track (text in the picture/middle): OCT
- Text track (text in the picture/middle): AQUA REGIA / HCI: HNO3 3:1

**How it was made, as inferred by the tools** (inferred, not seen)
- Inference: code / template render 40%, 3D render 25%, AI-generated video 15% (deterministic)
- Material: rendered by the creator
- Basis (tool measurements, not necessarily visible to the eye):
  - The picture is large saturated colour fields with almost no material texture (11% fine-texture pixels; footage, AI and 3D renders keep fabric / skin / noise texture): vector / gradient graphics drawn by code
  - Rendered texture: 52% flat colour blocks, 95% of pixels use only 105 colours, 25% axis-aligned edges
  - Platform transcode (YouTube) has compressed the sensor noise away: noise cues no longer apply, live action vs AI rests on frame rate and picture content

- Remake: Code render: have a strong coding model (such as Claude Opus 5.5 or later, or the Gemini 4 series) rebuild it in code from the rhythm, key frames and layout, optionally on an HTML video framework such as HyperFrames or Remotion; 100% controllable, no video model needed

</details>

<details class="ref"><summary>#22 00:33.767–00:36.000 · 3D render + code / editor overlays (subtitles, styled text)</summary>

![shot_022](shots/shot_022.jpg)

**Visible on screen** (check against the frames)
- Framing / light: medium close-up; left of centre; camera push-in; key light frontal (from the camera side; both sides of the subject about equally bright); soft light (almost no lit / shadow edge); warm tone
- Text on objects in the scene (not subtitles): AQUA REGIA, 1944, HCI: HNO3 3:1
- Text track (subtitle/middle): MAR / SEP / FEB / MAY
- Text track (subtitle/middle): AQUA REGIA / 1944 / HCI: HNO3 3:1 / QUA REGIA
- Text track (subtitle/middle): jar sat / on the / for the / war.
- Text track (subtitle/middle): 1945 / HCI: HNO3 3:1

**How it was made, as inferred by the tools** (inferred, not seen)
- Inference: 3D render 42%, code / template render 33%, AI-generated video 10% (deterministic)
- Material: rendered by the creator
- Basis (tool measurements, not necessarily visible to the eye):
  - Rendered texture: 49% flat colour blocks, 95% of pixels use only 89 colours, 61% axis-aligned edges
  - Platform transcode (YouTube) has compressed the sensor noise away: noise cues no longer apply, live action vs AI rests on frame rate and picture content

- Remake: 3D render: a video model gives an approximation (see the generation units); for precise multiple angles, model in 3D and render in Blender

</details>

<details class="ref"><summary>#23 00:36.000–00:36.967 · 3D render + code / editor overlays (subtitles)</summary>

![shot_023](shots/shot_023.jpg)

**Visible on screen** (check against the frames)
- Framing / light: medium close-up; left of centre; camera push-in; key light frame right (side light); hard light (sharp shadow edge); warm tone
- Text track (subtitle/middle): +HNO3+ 4 HCI / HAuCl4 +NO +2 H20
- Text track (subtitle/middle): Au / 3:1
- Text track (subtitle/middle): he finally / back,
- Text track (title/top): LAB. 3

**How it was made, as inferred by the tools** (inferred, not seen)
- Inference: 3D render 44%, AI-generated video 21%, live action 17% (deterministic)
- Material: rendered by the creator
- Basis (tool measurements, not necessarily visible to the eye):
  - Platform transcode (YouTube) has compressed the sensor noise away: noise cues no longer apply, live action vs AI rests on frame rate and picture content

- Remake: 3D render: a video model gives an approximation (see the generation units); for precise multiple angles, model in 3D and render in Blender

</details>

<details class="ref"><summary>#24 00:36.967–00:38.467 · 3D render + code / editor overlays (subtitles)</summary>

![shot_024](shots/shot_024.jpg)

**Visible on screen** (check against the frames)
- Framing / light: medium shot; right of centre; key light frontal (from the camera side; both sides of the subject about equally bright); soft light (wide lit-to-shadow ramp); warm tone
- Text track (subtitle/middle): MAY / AQUA REGIA / HC:HSO, 3:1 / 1945
- Text track (subtitle/middle): it was / where / left

**How it was made, as inferred by the tools** (inferred, not seen)
- Inference: 3D render 33%, AI-generated video 22%, code / template render 20% (deterministic)
- Material: rendered by the creator
- Basis (tool measurements, not necessarily visible to the eye):
  - Platform transcode (YouTube) has compressed the sensor noise away: noise cues no longer apply, live action vs AI rests on frame rate and picture content

- Remake: 3D render: a video model gives an approximation (see the generation units); for precise multiple angles, model in 3D and render in Blender

</details>

<details class="ref"><summary>#25 00:38.467–00:41.467 · 3D render + code / editor overlays (subtitles, text labels)</summary>

![shot_025](shots/shot_025.jpg)

**Visible on screen** (check against the frames)
- Framing / light: medium close-up; centred; camera push-in; key light frontal (from the camera side; both sides of the subject about equally bright); soft light (almost no lit / shadow edge); warm tone
- Text on objects in the scene (not subtitles): HCI, HNO3
- Text track (subtitle/middle): You see, / is so / lazy / almost
- Text track (text/middle): NOS
- Text track (title/top): HCI / HNO3

**How it was made, as inferred by the tools** (inferred, not seen)
- Inference: 3D render 33%, AI-generated video 29%, live action 24% (deterministic)
- Material: rendered by the creator
- Basis (tool measurements, not necessarily visible to the eye):
  - Platform transcode (YouTube) has compressed the sensor noise away: noise cues no longer apply, live action vs AI rests on frame rate and picture content

- Remake: 3D render: a video model gives an approximation (see the generation units); for precise multiple angles, model in 3D and render in Blender

</details>

<details class="ref"><summary>#26 00:41.467–00:43.467 · AI-generated video + code / editor overlays (subtitles)</summary>

![shot_026](shots/shot_026.jpg)

**Visible on screen** (check against the frames)
- Framing / light: medium shot; centred; camera push-in; key light frontal (from the camera side; both sides of the subject about equally bright); soft light (almost no lit / shadow edge); warm tone
- Text track (subtitle/middle): But nitric / can pry / a few / loose,

**How it was made, as inferred by the tools** (inferred, not seen)
- Inference: AI-generated video 35%, live action 29%, 3D render 23% (deterministic)
- ⚠️ To confirm: Live action / stop motion or AI, to confirm: no AIGC label; 24fps-source marks appear in AI video, stop motion and cinema-camera footage alike
- Material: AI-generated
- Basis (tool measurements, not necessarily visible to the eye):
  - Photographic texture: noise σ=0.23, 65 colours, 8% flat blocks
  - Platform transcode (YouTube) has compressed the sensor noise away: noise cues no longer apply, live action vs AI rests on frame rate and picture content

- Remake: Source is AI-generated: remake it with a video model; which shots share a call and what it is fed (the source clip, keyframes or first / last frames) depend on the chosen model, see the generation units in the remake plan

</details>

<details class="ref"><summary>#27 00:43.467–00:45.933 · AI-generated video + code / editor overlays (subtitles)</summary>

![shot_027](shots/shot_027.jpg)

**Visible on screen** (check against the frames)
- Framing / light: medium close-up; centred; camera pan / track; key light frontal (from the camera side; both sides of the subject about equally bright); soft light (almost no lit / shadow edge); warm tone
- Text track (subtitle/middle): hydrochloric / acid / them / can jump

**How it was made, as inferred by the tools** (inferred, not seen)
- Inference: AI-generated video 34%, live action 28%, 3D render 22% (deterministic)
- ⚠️ To confirm: Live action / stop motion or AI, to confirm: no AIGC label; 24fps-source marks appear in AI video, stop motion and cinema-camera footage alike
- Material: AI-generated
- Basis (tool measurements, not necessarily visible to the eye):
  - Photographic texture: noise σ=0.22, 68 colours, 10% flat blocks
  - Platform transcode (YouTube) has compressed the sensor noise away: noise cues no longer apply, live action vs AI rests on frame rate and picture content

- Remake: Source is AI-generated: remake it with a video model; which shots share a call and what it is fed (the source clip, keyframes or first / last frames) depend on the chosen model, see the generation units in the remake plan

</details>

<details class="ref"><summary>#28 00:45.933–00:46.533 · AI-generated video + code / editor overlays (subtitles, text labels)</summary>

![shot_028](shots/shot_028.jpg)

**Visible on screen** (check against the frames)
- Framing / light: medium shot; right of centre; camera push-in; key light frontal (from the camera side; both sides of the subject about equally bright); soft light (almost no lit / shadow edge); warm tone
- Text track (text/middle): HNO3
- Text track (subtitle/middle): Together, / eat the
- Text track (text/middle): HNO3

**How it was made, as inferred by the tools** (inferred, not seen)
- Inference: AI-generated video 33%, live action 28%, 3D render 26% (deterministic)
- ⚠️ To confirm: Live action / stop motion or AI, to confirm: no AIGC label; 24fps-source marks appear in AI video, stop motion and cinema-camera footage alike
- Material: AI-generated
- Basis (tool measurements, not necessarily visible to the eye):
  - Photographic texture: noise σ=0.20, 66 colours, 12% flat blocks
  - Platform transcode (YouTube) has compressed the sensor noise away: noise cues no longer apply, live action vs AI rests on frame rate and picture content

- Remake: Source is AI-generated: remake it with a video model; which shots share a call and what it is fed (the source clip, keyframes or first / last frames) depend on the chosen model, see the generation units in the remake plan

</details>

<details class="ref"><summary>#29 00:46.533–00:48.333 · AI-generated video + code / editor overlays (subtitles)</summary>

![shot_029](shots/shot_029.jpg)

**Visible on screen** (check against the frames)
- Framing / light: medium shot; centred; camera pull-out; key light frontal (from the camera side; both sides of the subject about equally bright); soft light (almost no lit / shadow edge); warm tone
- Text track (text/middle): HNO3
- Text track (subtitle/middle): one atom / time.

**How it was made, as inferred by the tools** (inferred, not seen)
- Inference: AI-generated video 35%, live action 29%, 3D render 24% (deterministic)
- ⚠️ To confirm: Live action / stop motion or AI, to confirm: no AIGC label; 24fps-source marks appear in AI video, stop motion and cinema-camera footage alike
- Material: AI-generated
- Basis (tool measurements, not necessarily visible to the eye):
  - Photographic texture: noise σ=0.32, 63 colours, 8% flat blocks
  - Platform transcode (YouTube) has compressed the sensor noise away: noise cues no longer apply, live action vs AI rests on frame rate and picture content

- Remake: Source is AI-generated: remake it with a video model; which shots share a call and what it is fed (the source clip, keyframes or first / last frames) depend on the chosen model, see the generation units in the remake plan

</details>

<details class="ref"><summary>#30 00:48.333–00:49.933 · 3D render + code / editor overlays (subtitles, styled text)</summary>

![shot_030](shots/shot_030.jpg)

**Visible on screen** (check against the frames)
- Framing / light: medium close-up; centred; key light frontal (from the camera side; both sides of the subject about equally bright); soft light (almost no lit / shadow edge); warm tone
- Text track (subtitle/middle): AQUAREGIA / he added / HCI: HNO, 3:1 / one more

**How it was made, as inferred by the tools** (inferred, not seen)
- Inference: 3D render 40%, code / template render 25%, AI-generated video 16% (deterministic)
- Material: rendered by the creator
- Basis (tool measurements, not necessarily visible to the eye):
  - Rendered texture: 34% flat colour blocks, 95% of pixels use only 173 colours, 41% axis-aligned edges
  - Platform transcode (YouTube) has compressed the sensor noise away: noise cues no longer apply, live action vs AI rests on frame rate and picture content

- Remake: 3D render: a video model gives an approximation (see the generation units); for precise multiple angles, model in 3D and render in Blender

</details>

<details class="ref"><summary>#31 00:49.933–00:52.500 · 3D render + code / editor overlays (subtitles, styled text)</summary>

![shot_031](shots/shot_031.jpg)

**Visible on screen** (check against the frames)
- Framing / light: full shot; centred; key light frontal (from the camera side; both sides of the subject about equally bright); soft light (almost no lit / shadow edge); warm tone
- Text track (subtitle/middle): pl06 / right / the liquid / asa

**How it was made, as inferred by the tools** (inferred, not seen)
- Inference: 3D render 66%, code / template render 24%, AI-generated video 3% (deterministic)
- Material: rendered by the creator
- Basis (tool measurements, not necessarily visible to the eye):
  - Rendered texture: 46% flat colour blocks, 95% of pixels use only 44 colours, 46% axis-aligned edges
  - Platform transcode (YouTube) has compressed the sensor noise away: noise cues no longer apply, live action vs AI rests on frame rate and picture content

- Remake: 3D render: a video model gives an approximation (see the generation units); for precise multiple angles, model in 3D and render in Blender

</details>

<details class="ref"><summary>#32 00:52.500–00:53.433 · 3D render + code / editor overlays (subtitles)</summary>

![shot_032](shots/shot_032.jpg)

**Visible on screen** (check against the frames)
- Framing / light: medium shot; centred; camera push-in; key light frontal (from the camera side; both sides of the subject about equally bright); soft light (almost no lit / shadow edge); neutral tone
- Text track (subtitle/middle): NOBELSTIFTEI / CTOCKHOLM / NOBELSTIFT / EI CEN . cTOCKHOLM
- Text track (subtitle/middle): The Nobel / Foundation

**How it was made, as inferred by the tools** (inferred, not seen)
- Inference: 3D render 61%, code / template render 22%, AI-generated video 6% (deterministic)
- Material: rendered by the creator
- Basis (tool measurements, not necessarily visible to the eye):
  - Rendered texture: 40% flat colour blocks, 95% of pixels use only 64 colours, 62% axis-aligned edges
  - Platform transcode (YouTube) has compressed the sensor noise away: noise cues no longer apply, live action vs AI rests on frame rate and picture content

- Remake: 3D render: a video model gives an approximation (see the generation units); for precise multiple angles, model in 3D and render in Blender

</details>

<details class="ref"><summary>#33 00:53.433–00:54.467 · 3D render + code / editor overlays (subtitles)</summary>

![shot_033](shots/shot_033.jpg)

**Visible on screen** (check against the frames)
- Framing / light: medium close-up; centred; key light frame left, three-quarter front; hard light (sharp shadow edge); warm tone
- Text track (subtitle/middle): both / again

**How it was made, as inferred by the tools** (inferred, not seen)
- Inference: 3D render 51%, code / template render 18%, AI-generated video 14% (deterministic)
- Material: rendered by the creator
- Basis (tool measurements, not necessarily visible to the eye):
  - Rendered texture: 43% flat colour blocks, 95% of pixels use only 115 colours, 56% axis-aligned edges
  - Platform transcode (YouTube) has compressed the sensor noise away: noise cues no longer apply, live action vs AI rests on frame rate and picture content

- Remake: 3D render: a video model gives an approximation (see the generation units); for precise multiple angles, model in 3D and render in Blender

</details>

<details class="ref"><summary>#34 00:54.467–00:55.867 · 3D render + code / editor overlays (subtitles)</summary>

![shot_034](shots/shot_034.jpg)

**Visible on screen** (check against the frames)
- Framing / light: medium close-up; centred; camera pan / track; key light frontal (from the camera side; both sides of the subject about equally bright); soft light (wide lit-to-shadow ramp); warm tone
- Text track (subtitle/middle): that / same / gold.

**How it was made, as inferred by the tools** (inferred, not seen)
- Inference: 3D render 55%, code / template render 20%, AI-generated video 11% (deterministic)
- Material: rendered by the creator
- Basis (tool measurements, not necessarily visible to the eye):
  - Rendered texture: 44% flat colour blocks, 95% of pixels use only 87 colours, 64% axis-aligned edges
  - Platform transcode (YouTube) has compressed the sensor noise away: noise cues no longer apply, live action vs AI rests on frame rate and picture content

- Remake: 3D render: a video model gives an approximation (see the generation units); for precise multiple angles, model in 3D and render in Blender

</details>

<details class="ref"><summary>#35 00:55.867–00:57.467 · 3D render + code / editor overlays (subtitles, animated sticker / GIF)</summary>

![shot_035](shots/shot_035.jpg)

**Visible on screen** (check against the frames)
- Framing / light: medium shot; centred; camera push-in; key light frontal (from the camera side; both sides of the subject about equally bright); soft light (almost no lit / shadow edge); cool tone
- Text track (subtitle/middle): scientists / prizes / back,

**How it was made, as inferred by the tools** (inferred, not seen)
- Inference: 3D render 46%, AI-generated video 18%, code / template render 16% (deterministic)
- Material: rendered by the creator
- Basis (tool measurements, not necessarily visible to the eye):
  - Platform transcode (YouTube) has compressed the sensor noise away: noise cues no longer apply, live action vs AI rests on frame rate and picture content

- Remake: 3D render: a video model gives an approximation (see the generation units); for precise multiple angles, model in 3D and render in Blender

</details>

<details class="ref"><summary>#36 00:57.467–01:00.133 · AI-generated video + code / editor overlays (subtitles, animated sticker / GIF)</summary>

![shot_036](shots/shot_036.jpg)

**Visible on screen** (check against the frames)
- Framing / light: medium shot; right of centre; camera push-in; key light frontal (from the camera side; both sides of the subject about equally bright); soft light (almost no lit / shadow edge); neutral tone
- Text track (subtitle/middle): APR / AQUA REGIA / HCI:HNO, 3:1 / 1940
- Text track (subtitle/middle): the gold / the soldiers / had walked / right

**How it was made, as inferred by the tools** (inferred, not seen)
- Inference: AI-generated video 30%, 3D render 28%, live action 25% (deterministic)
- ⚠️ To confirm: Live action / stop motion or AI, to confirm: no AIGC label; 24fps-source marks appear in AI video, stop motion and cinema-camera footage alike
- Material: AI-generated
- Basis (tool measurements, not necessarily visible to the eye):
  - A face covers 19% of the frame and appears in 50% of sampled frames: a close-up of a person, flat colour blocks mostly come from walls / clothing, rendered-texture cues down-weighted
  - Photographic texture: noise σ=0.08, 50 colours, 25% flat blocks
  - Platform transcode (YouTube) has compressed the sensor noise away: noise cues no longer apply, live action vs AI rests on frame rate and picture content

- Remake: Source is AI-generated: remake it with a video model; which shots share a call and what it is fed (the source clip, keyframes or first / last frames) depend on the chosen model, see the generation units in the remake plan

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
