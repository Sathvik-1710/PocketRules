# How this video was made: He Walked 1,600 Miles for a Haircut 😮💇 #animation #history.mp4

**How it was made**: Mixed production: 3D render 89% + live action 6% + code / template render 4%

- 0:59 · vertical 9:16 · 21 shots, 2.9s each on average
- Confidence 37%, based on: tool measurements
- ⚠️ **No image model has looked at the picture yet**: live action / AI / 3D / code render come from pixel statistics only and are often wrong across the board after platform transcoding. Turn on a VLM or have an agent review the shots before remaking from this report
- ⚠️ 24 points are uncertain, see “Open questions”

![storyboard](storyboard.jpg)

# Part one · Breakdown: how this video is built

## Production pipeline at a glance

| Stage | What this video uses | Remake approach |
|---|---|---|
| **Base picture** | 3D render 18 shots (89%), live action 2 shots (6%), to confirm, code / template render 1 shot (4%); includes real material in 2 shots (6%) | filmed in 1 scene; AI in 7 generations; screen recording / motion graphics in code |
| **Packaging** | 2 subtitle lines (top, up to 1 rows): black text, black outline, line height 3.9%; entrance: hard in×2; styled text ×3 (large size, tilted, brown fill, blue fill, multi-colour / gradient): "ING", "111", "REVOLT"; title ×1: "DAY"; text label ×123 (1 of them follow an object): "tattoos", "asecret", "RE", "servant's", "head...", "then" …; counter ×3: "1,600", "1,600", "50"; SFX hits on: text label in ×20, cut ×2, subtitle in ×1 | export `packaging/subtitles.srt` for timeline alignment |
| **Sound** | voice（TTS voice-over）, music (78 BPM, to confirm), 20 distinct effects (30 hits) | voice: TTS voice-over; music: find a track with the same tempo and mood; effects: add from a library at the listed times |

## Content and structure

- The whole video's content was not analysed this time (needs AI image reading); subtitle text is under “Packaging layer”

- No narrative line this time (what each shot is doing in the story needs AI image reading); the “Picture” column of the shot list is a start

## Shot list

| # | Frame | Time | Picture | Camera | Made with |
|---|---|---|---|---|---|
| 1 | ![#1](shots/shot_001_first.jpg) | 0:00.0 · 3.7s | — | smooth move | 3D render |
| 2 | ![#2](shots/shot_002_first.jpg) | 0:03.7 · 3.0s | — | smooth move | 3D render |
| 3 | ![#3](shots/shot_003_first.jpg) | 0:06.7 · 5.4s | — | smooth move | 3D render |
| 4 | ![#4](shots/shot_004_first.jpg) | 0:12.1 · 2.3s | — | smooth move | live action |
| 5 | ![#5](shots/shot_005_first.jpg) | 0:14.4 · 1.6s | — | smooth move | live action |
| 6 | ![#6](shots/shot_006_first.jpg) | 0:16.0 · 3.2s | — | smooth move | 3D render |
| 7 | ![#7](shots/shot_007_first.jpg) | 0:19.2 · 2.4s | — | smooth move | 3D render |
| 8 | ![#8](shots/shot_008_first.jpg) | 0:21.5 · 5.7s | — | smooth move | 3D render |
| 9 | ![#9](shots/shot_009_first.jpg) | 0:27.3 · 2.3s | — | smooth move | 3D render |
| 10 | ![#10](shots/shot_010_first.jpg) | 0:29.6 · 3.4s | — | smooth move | 3D render |
| 11 | ![#11](shots/shot_011_first.jpg) | 0:33.0 · 1.4s | — | smooth move | 3D render |
| 12 | ![#12](shots/shot_012_first.jpg) | 0:34.4 · 2.4s | — | smooth move | 3D render |
| 13 | ![#13](shots/shot_013_first.jpg) | 0:36.8 · 0.9s | — | smooth move | 3D render |
| 14 | ![#14](shots/shot_014_first.jpg) | 0:37.7 · 6.6s | — | smooth move | 3D render |
| 15 | ![#15](shots/shot_015_first.jpg) | 0:44.3 · 1.0s | — | smooth move | 3D render |
| 16 | ![#16](shots/shot_016_first.jpg) | 0:45.3 · 2.0s | — | smooth move | 3D render |
| 17 | ![#17](shots/shot_017_first.jpg) | 0:47.3 · 2.3s | — | smooth move | 3D render |
| 18 | ![#18](shots/shot_018_first.jpg) | 0:49.7 · 5.1s | — | smooth move | 3D render |
| 19 | ![#19](shots/shot_019_first.jpg) | 0:54.8 · 2.6s | — | smooth move | code / template render |
| 20 | ![#20](shots/shot_020_first.jpg) | 0:57.4 · 1.8s | — | smooth move | 3D render |
| 21 | ![#21](shots/shot_021_first.jpg) | 0:59.3 · 0.6s | — | smooth move | 3D render |

## Cast, scenes and props

- No cast extracted this time (needs AI image reading); shots where the face detector saw a face (person or character): #4

## Camera and lighting

- Framing: shot size close-up 60%, medium shot 40%; subject is a face (shot size from face height)
- Camera: moving camera (gimbal / handheld pan) 100%; typical move push-in
- Lighting: soft frontal light (flat light). Key light frontal (from the camera side; both sides of the subject about equally bright), at subject height; lighting ratio about 1.1:1 (0.1 stops); soft light (wide lit-to-shadow ramp); colour temperature cool (daylight / cool-white LED); subject and background differ in colour temperature: mixed sources (e.g. warm lamp + cool window light / screen); background sharp
- Grade: vivid, high saturation; high saturation, high contrast, normal blacks, overall neutral

<details class="ref"><summary>Per-item measurements and image readings (5)</summary>

| Aspect | Item | Verdict | Sources |
|---|---|---|---|
| Framing | shot size | close-up | measured |
| Camera | camera support | moving camera (gimbal / handheld pan) | measured |
| Lighting | soft / hard | soft light (wide lit-to-shadow ramp) | measured |
| Lighting | colour temperature | cool (daylight / cool-white LED) | measured |
| Grade | colour grade | vivid, high saturation | measured |

- Note: lighting ratio, soft / hard, colour temperature and shot size are measured on the subject's pixels (the face when there is one, otherwise the in-focus region, which is an estimate); platform transcodes crush the shadows, so hardness and fill read conservative; camera angle, light source, catchlight and rim light follow the image readers. Where measurement and readers disagree, both are listed.

</details>

## Packaging layer (subtitles / styled text / stickers / sound-effect hits)

- 2 subtitle lines (top, up to 1 rows): black text, black outline, line height 3.9%; entrance: hard in×2
- styled text ×3 (large size, tilted, brown fill, blue fill, multi-colour / gradient): "ING", "111", "REVOLT"
- title ×1: "DAY"
- text label ×123 (1 of them follow an object): "tattoos", "asecret", "RE", "servant's", "head...", "then" …
- counter ×3: "1,600", "1,600", "50"
- SFX hits on: text label in ×20, cut ×2, subtitle in ×1

<details class="ref"><summary>text timeline (120 rows)</summary>

| Time | Kind | Text | Style | In / out | SFX |
|---|---|---|---|---|---|
| 0.00–0.20s | text label | tattoos | white text, black outline, line height 2.9% (about 55px) | hard out | — |
| 0.20–0.70s | text label | asecret | black text, white outline, line height 3.0% (about 57px) | fade out | — |
| 0.80–1.60s | text label | RE | blue text, keywords highlighted in orange, line height 6.0% (about 115px) | hard in / hard out | — |
| 0.90–1.20s | text label | servant's | white text, black outline, line height 3.6% (about 69px) | fade in / hard out | — |
| 1.50–1.80s | text label | head... | black text, white outline, line height 3.7% (about 70px) | hard in / hard out | click |
| 1.60–2.10s | text label | then | black text, white outline, line height 3.7% (about 70px) | hard in / hard out | — |
| 2.50–2.60s | text label | hair | white text, black outline, line height 3.3% (about 63px) | hard in / hard out | — |
| 3.00–3.10s | text label | back. | white text, black outline, line height 2.9% (about 55px) | hard in / hard out | ding |
| 3.50–3.60s | text label | You see. | white text, black outline, line height 3.4% (about 66px) | hard in / hard out | — |
| 4.00–5.30s | text label | guest. | white text, black outline, line height 3.6% (about 69px) | fade in (bounces / changes colour midway) | — |
| 5.00–6.40s | text label | A$ YOLD BY HERODOTUS | black text, white box, line height 3.6% (about 69px) | fade in / fade out | — |
| 5.30–5.60s | text label | never | white text, black outline, line height 2.7% (about 52px) | hard out | — |
| 6.30–6.70s | text label | And | white text, black outline, line height 3.6% (about 69px) | hard in / hard out | click |
| 6.90–7.10s | text label | road | white text, black outline, line height 3.5% (about 68px) | hard in / hard out | — |
| 7.80–8.30s | text label | watched. | white text, black outline, line height 3.3% (about 63px) | hard in / slide out | — |
| 8.50–8.70s | text label | get | white text, black outline, line height 4.5% (about 85px) | hard in / hard out | — |
| 8.90–9.30s | text label | read. | white text, black outline, line height 3.2% (about 61px) | hard in / hard out | ding |
| 9.00–10.10s | text label | READI | yellow text, red outline, keywords highlighted in orange, line height 6.3% (about 122px) | type-on / fade out (bounces / changes colour midway) | — |
| 9.30–9.60s | text label | get | white text, black outline, line height 4.1% (about 79px) | hard out | — |
| 10.00–10.10s | text label | searched. | white text, line height 3.0% (about 59px) | hard in / hard out | — |
| 10.50–10.60s | text label | nobody | white text, black outline, orange box, line height 3.8% (about 72px) | hard in / hard out | — |
| 11.00–11.10s | text label | searches | white text, line height 2.3% (about 44px) | hard in / hard out | — |
| 11.50–11.60s | text label | ahaircut. | white text, black outline, line height 2.8% (about 54px) | hard in / hard out | — |
| 12.00–12.10s | subtitle | WEEK | black text, line height 3.4% (about 65px) | hard in / hard out | pop |
| 12.00–12.10s | text label | So | white text, black outline, line height 2.9% (about 55px) | hard in / hard out | — |
| 12.50–12.70s | text label | waits. | white text, black outline, line height 3.3% (about 63px) | hard in / hard out | — |
| 12.80–13.10s | text label | grows | white text, black outline, line height 2.9% (about 55px) | hard in / hard out | — |
| 13.30–13.70s | text label | inch ⏎ a month | yellow text, black outline, line height 8.4% (about 162px) | hard in / hard out | — |
| 13.50–13.70s | text label | aninch | white text, black outline, line height 2.9% (about 55px) | hard in / hard out | — |
| 13.70–14.30s | text label | inch | yellow text, black outline, keywords highlighted in blue, line height 10.3% (about 198px) | hard out | — |
| 13.80–14.30s | text label | amonth | yellow text, black outline, line height 7.9% (about 151px) | hard out | — |
| 13.90–14.20s | text label | amonth, | white text, black outline, line height 3.3% (about 63px) | hard in / hard out | pop |
| 14.50–14.60s | text label | hechecks | white text, black outline, line height 2.8% (about 54px) | hard in / hard out | — |
| 15.00–15.60s | text label · follows an object | HA! | yellow text, black outline, line height 4.7% (about 91px) | hard in / fade out | — |
| 15.00–15.30s | text label | every | white text, black outline, line height 4.2% (about 81px) | hard in | — |
| 15.30–15.80s | text label | morning. | white text, black outline, line height 4.5% (about 87px) | fade in / hard out | — |
| 16.00–16.10s | text label | hesends | white text, black outline, line height 2.6% (about 50px) | hard in / hard out | — |
| 16.50–16.60s | text label | with | white text, black outline, line height 3.3% (about 63px) | hard in / hard out | — |
| 17.00–17.10s | subtitle | WEST | yellow text, black outline, line height 4.5% (about 85px) | hard in / hard out | — |
| 17.00–17.10s | text label | order8 | white text, black outline, line height 3.9% (about 75px) | hard in / hard out | — |
| 17.40–17.60s | text label | there, | white text, black outline, line height 3.7% (about 70px) | fade in / hard out | — |
| 18.00–18.60s | text label | ashave, | white text, black outline, line height 3.3% (about 63px) | type-on | pop |
| 19.00–19.10s | text label | Theservant | white text, black outline, line height 3.3% (about 63px) | hard in / hard out | pop |
| 19.50–19.60s | text label | even | white text, black outline, line height 2.3% (about 44px) | hard in / hard out | — |
| 20.00–20.10s | text label | peek | white text, black outline, line height 3.3% (about 63px) | hard in / hard out | click |
| 20.50–20.60s | text label | ofhis | white text, black outline, line height 3.3% (about 63px) | hard in / hard out | — |
| 21.00–21.60s | text label | Ahead: | white text, black outline, line height 3.3% (about 63px) | fade in | — |
| 21.50–21.60s | text label | ING | brown text, line height 5.7% (about 109px) | hard in / hard out | whoosh |
| 22.00–24.70s | counter | 1,600 | red text, keywords highlighted in white, line height 6.4% (about 123px) | fade in / hard out | — |
| 22.00–24.70s | text label | MILES | black text, line height 2.6% (about 50px) | hard in / hard out | — |
| 22.00–22.50s | text label | sixteen | white text, black outline, line height 3.2% (about 61px) | hard in | — |
| 22.00–22.10s | styled text | ING | brown text, line height 5.6% (about 108px) | hard in / hard out | — |
| 22.40–22.60s | text label | IOME | yellow text, bold, line height 1.7% (about 33px) | hard in / hard out | — |
| 22.50–22.80s | text label | hundred | white text, black outline, line height 3.0% (about 59px) | hard in / hard out | — |
| 22.50–23.10s | text label | EKING | brown text, line height 4.1% (about 79px) | slide in / hard out | — |
| 22.80–24.70s | text label | STATIONS | black text, line height 2.3% (about 44px) | hard in / hard out | — |
| 22.90–23.10s | text label | 106 | blue text, keywords highlighted in white, line height 5.5% (about 107px) | hard in / hard out | — |
| 23.00–24.70s | text label | 90 | green text, keywords highlighted in white, line height 5.5% (about 107px) | hard in / hard out | — |
| 23.00–24.70s | text label | DAYS | black text, line height 2.6% (about 50px) | type-on / hard out | — |
| 23.20–23.70s | text label | guards | black text, white outline, line height 4.1% (about 79px) | hard in / hard out | — |
| 23.50–24.10s | styled text | 111 | blue text, line height 5.4% (about 104px) | slide in / hard out | — |
| 23.50–26.60s | text label | KING | yellow text, line height 3.8% (about 72px) | fade in / hard out (bounces / changes colour midway) | — |
| 24.00–24.10s | text label | every | white text, black outline, line height 3.9% (about 75px) | hard in / hard out | — |
| 24.40–24.80s | text label | gate. | white text, black outline, line height 4.5% (about 87px) | hard in / hard out | — |
| 25.00–25.20s | text label | ofthem | white text, black outline, line height 3.7% (about 70px) | hard in / hard out | ding |
| 25.90–26.20s | text label | men | white text, black outline, line height 2.7% (about 51px) | hard in / hard out | — |
| 26.50–26.60s | text label | heads. | white text, black outline, line height 3.6% (about 69px) | hard in / hard out | — |
| 26.60–27.20s | text label | At | white text, black outline, line height 4.0% (about 76px) | hard in / hard out | — |
| 27.30–27.60s | text label | post, | white text, black outline, grey box, line height 4.3% (about 83px) | hard in / hard out | — |
| 27.50–36.80s | title | DAY | black text, line height 3.4% (about 66px) | hard in / hard out (bounces / changes colour midway) | — |
| 27.70–28.30s | text label | dump | white text, black outline, line height 4.1% (about 78px) | slide in / hard out | — |
| 28.40–28.80s | text label | and | white text, black outline, line height 3.3% (about 63px) | hard out | pop |
| 28.90–29.20s | text label | headed. | white text, black outline, line height 3.5% (about 68px) | hard in / fade out | — |
| 29.40–29.60s | text label | Toget | white text, black outline, line height 3.8% (about 72px) | slide in / hard out | — |
| 29.80–30.20s | text label | a haircut. | white text, black box, line height 3.0% (about 57px) | hard in / hard out | — |
| 30.50–30.60s | text label | 米米米米米米米米米米米米 | yellow text, blue box, line height 3.0% (about 57px) | hard in / hard out | — |
| 30.50–30.60s | text label | Amonth | white text, black outline, line height 3.0% (about 57px) | hard in / hard out | — |
| 30.90–37.10s | text label | 30 | red text, keywords highlighted in white, line height 6.9% (about 133px) | hard in / shrink out (bounces / changes colour midway) | — |
| 31.00–31.10s | text label | thedouble | white text, black outline, line height 2.8% (about 54px) | hard in / hard out | — |
| 31.40–31.80s | text label | gates, | white text, black outline, line height 3.7% (about 70px) | hard in | — |
| 32.00–32.80s | text label | sandals... | white text, black outline, keywords highlighted in yellow, line height 3.0% (about 57px) | fade in / hard out | ding |
| 33.00–33.10s | text label | tear | white text, black outline, line height 3.3% (about 63px) | hard in / hard out | ding |
| 33.90–34.20s | text label | Nothing | white text, black outline, line height 4.0% (about 76px) | hard in / hard out | — |
| 34.50–35.30s | text label | sixteen | white text, black outline, yellow box, line height 3.1% (about 59px) | hard in | — |
| 35.00–36.60s | counter | 1,600 | red text, keywords highlighted in white, line height 7.7% (about 148px) | hard in / hard out | — |
| 35.00–36.60s | text label | MILES | black text, line height 3.1% (about 60px) | hard in / hard out | — |
| 35.40–35.70s | text label | miles... | white text, black outline, yellow box, line height 3.5% (about 68px) | hard in / fade out | — |
| 36.90–37.20s | text label | HA! ⏎ HA! | orange text, brown outline, line height 5.2% (about 100px) | hard in / hard out | pop |
| 36.90–37.50s | text label | haircut? | white text, black outline, keywords highlighted in yellow, line height 3.6% (about 69px) | hard in | — |
| 37.00–37.10s | text label | HA! | yellow text, black outline, line height 5.5% (about 105px) | hard in / hard out | — |
| 37.50–38.10s | text label | Atthe | white text, black outline, orange box, line height 3.6% (about 69px) | fade out | — |
| 38.00–43.80s | text label | DAY | black text, line height 3.5% (about 68px) | hard out | — |
| 38.00–43.90s | text label | 60 | red text, keywords highlighted in white, line height 7.0% (about 133px) | fade in / fade out | — |
| 38.30–39.20s | text label | HA! | orange text, black outline, line height 5.3% (about 103px) | hard in / hard out | pop |
| 38.50–38.70s | text label | upside | white text, black outline, line height 3.8% (about 74px) | hard in / hard out | — |
| 38.90–39.30s | text label | down | white text, black outline, line height 3.0% (about 59px) | type-on / hard out | — |
| 39.50–40.10s | text label | HA! | yellow text, black outline, line height 4.5% (about 86px) | hard in / slide out | — |
| 39.50–39.60s | text label | him like | white text, black outline, line height 3.0% (about 57px) | hard in / hard out | — |
| 40.00–40.80s | text label | purse. | white text, black outline, line height 3.2% (about 61px) | type-on / hard out | — |
| 41.00–41.10s | text label | guard | white text, black outline, line height 3.8% (about 72px) | hard in / hard out | — |
| 41.30–41.60s | text label | his | white text, black outline, line height 3.1% (about 60px) | hard in / hard out | pop |
| 41.80–42.20s | text label | leans | white text, black outline, line height 3.0% (about 59px) | hard in / hard out | — |
| 43.50–44.40s | text label | Empty. | white text, black outline, line height 4.1% (about 79px) | slide in / slide out | — |
| 43.90–44.10s | text label | HA! | orange text, orange outline, line height 6.3% (about 122px) | fade in / hard out | — |
| 44.50–44.70s | text label | Iater. | white text, black outline, line height 3.7% (about 70px) | hard in / hard out | — |
| 44.50–45.60s | text label | 93 | red text, keywords highlighted in white, line height 6.1% (about 117px) | hard in / slide out (bounces / changes colour midway) | — |
| 45.00–46.90s | text label | DAY | black text, line height 2.7% (about 52px) | pop / hard out (bounces / changes colour midway) | — |
| 45.00–45.10s | text label | walks | white text, black outline, line height 3.0% (about 59px) | hard in / hard out | — |
| 45.50–45.60s | text label | thegovernor's | white text, black outline, line height 3.6% (about 69px) | hard in / hard out | — |
| 46.00–46.40s | text label | hall, | white text, black outline, line height 3.4% (about 65px) | hard in | — |
| 46.40–46.90s | text label | kneels, | white text, black outline, line height 3.6% (about 69px) | hard in / slide out | click |
| 46.80–47.10s | text label | and says | white text, black outline, line height 4.1% (about 78px) | slide in / hard out | — |
| 47.50–47.80s | text label | only | white text, black outline, line height 4.1% (about 79px) | hard in | — |
| 47.90–48.10s | text label | hewas | white text, black outline, line height 2.8% (about 54px) | fade in / hard out | — |
| 48.30–48.80s | text label | given. | white text, black outline, line height 4.0% (about 76px) | hard in / fade out | — |
| 48.80–49.10s | text label | me. | white text, black outline, bold, line height 2.2% (about 42px) | hard in / hard out | — |
| 49.40–49.60s | text label | The razor | white text, black outline, line height 3.0% (about 59px) | hard in / hard out | ding |
| 49.90–50.30s | text label | passes. | white text, black outline, line height 2.8% (about 54px) | slide in / hard out | — |
| 50.30–50.70s | text label | And | white text, black outline, line height 3.0% (about 59px) | type-on / hard out | — |
| 51.00–51.80s | text label | the stubble | white text, black outline, line height 2.9% (about 56px) | hard in | ding |

</details>

- Remake: import `packaging/subtitles.srt` into your editor and replace the words; styled version in `packaging/overlays.ass`

## Sound

**Voice**

- male-leaning
- Source: TTS voice-over
- Remake: TTS voice-over: CapCut text-to-speech or another TTS tool, with a similar voice and pace

**Music**

- Tempo: 78 BPM; F major; ending: cut off hard
- Source: to confirm
- Remake: The original track leans stock library music: search a library by BPM / mood / key for a similar track, or generate a royalty-free track in a similar style with AI

**Sound effects** (30 hits, 20 distinct sounds)

<details class="ref"><summary>all 20 distinct effects (with audio)</summary>

| Sound | Listen | Type | Times used | At | On screen |
|---|---|---|---|---|---|
| F1 | [listen](sfx/sfx_01.wav) | click | 1 | 1.4s | text label "head..." appears |
| F2 | [listen](sfx/sfx_02.wav) | ding | 7 | 2.1s, 6.7s, 11.9s, 21.5s, 25.1s, 41.4s, 50.8s | cut; subtitle "WEEK" appears; text label "ING" appears |
| F3 | [listen](sfx/sfx_03.wav) | ding | 1 | 3.1s | text label "back." appears |
| F4 | [listen](sfx/sfx_04.wav) | pop | 1 | 4.6s | — |
| F5 | [listen](sfx/sfx_05.wav) | click | 1 | 6.3s | text label "And" appears |
| F6 | [listen](sfx/sfx_06.wav) | ding | 1 | 8.9s | text label "read." appears |
| F7 | [listen](sfx/sfx_07.wav) | ding | 2 | 13.9s, 51.6s | text label "amonth," appears |
| F8 | [listen](sfx/sfx_08.wav) | pop | 1 | 18.2s | text label "ashave," appears |
| F9 | [listen](sfx/sfx_09.wav) | pop | 2 | 19.1s, 42.2s | text label "Theservant" appears |
| F10 | [listen](sfx/sfx_10.wav) | click | 1 | 20.2s | text label "peek" appears |
| F11 | [listen](sfx/sfx_11.wav) | pop | 1 | 28.4s | text label "and" appears |
| F12 | [listen](sfx/sfx_12.wav) | ding | 2 | 30.3s, 36.9s | text label "HA! HA!" appears |
| F13 | [listen](sfx/sfx_13.wav) | ding | 2 | 32.0s, 33.0s | text label "sandals..." appears; text label "tear" appears |
| F14 | [listen](sfx/sfx_14.wav) | pop | 1 | 38.3s | text label "HA!" appears |
| F15 | [listen](sfx/sfx_15.wav) | click | 1 | 46.6s | text label "kneels," appears |
| F16 | [listen](sfx/sfx_16.wav) | pop | 1 | 47.2s | cut |
| F17 | [listen](sfx/sfx_17.wav) | ding | 1 | 49.3s | text label "The razor" appears |
| F18 | [listen](sfx/sfx_18.wav) | pop | 1 | 55.1s | — |
| F19 | [listen](sfx/sfx_19.wav) | ding | 1 | 56.4s | — |
| F20 | [listen](sfx/sfx_20.wav) | ding | 1 | 59.5s | text label "war." appears |

</details>

- Remake: play each sound, find a similar one in your editor's library and place it at the times under “At”

**Listen to the tracks**

- voice: [stems/vocals.wav](stems/vocals.wav)
- music: [stems/music.wav](stems/music.wav)

<details class="ref"><summary>Sound measurements and evidence</summary>

![audio](audio.png)

- Loudness -16.8 dBFS, peak -1.2 dBFS
- sound runs across cuts, laid in post as one bed (background changes 9.3dB at cuts vs 6.7dB within shots)
- Voice on 28% of the duration, pitch about 114.3Hz
- Voice source: TTS voice-over (TTS voice-over 64%, human recording 27%, native dialogue from the AI video model 9%)
  - Voice and background sound run across cuts: the voice-over was laid on separately in post (TTS or a human voice-over)
- tempo may also be 39.2/156.6 BPM; music on 52% of the duration (2.0–59.41s); section changes at 10.5s, 47.0s, 51.0s; 25% of cuts land on a beat (chance: about 9%)
- Music source: to confirm (stock library music 63%, well-known song 23%, AI-generated music 13%)
  - The music is a bed under the picture: in a regular video the bed usually comes from a stock library (prior)
  - The voice is speech / narration, not singing (sustained-pitch ratio 0.07): a regular "voice-over + music bed" video
  - The music is hard-cut at the end (still at full level when the video stops): typical of a trimmed existing track
  - Nothing about this track beyond the format prior and weak cues like the ending (no source heard, no platform music tag): source to confirm; an AI-generated bed cannot be told from a library bed here
  - How to confirm: Check the music tag on the original Douyin / Xiaohongshu / TikTok post: a song title → existing track; "original sound - @creator" → uploaded by the creator (for music videos, usually an AI song)
  - How to confirm: Run it through Shazam / ACRCloud or another song-ID service: a hit means an existing song

</details>

## Open questions

- The VLM did not run (No VLM; live action / AI / 3D are told apart from pixel statistics only, so confidence is limited. An agent that can see images: run rea-video review, look at each shot and merge with apply-review; otherwise configure a VLM: set GEMINI_API_KEY to use Gemini directly; for another multimodal model (GPT-4o, Doubao, Qwen-VL...), set REA_VLM_BASE_URL, REA_VLM_API_KEY and REA_VLM_MODEL. Then rerun with --vlm): live action / AI / 3D is decided by signal forensics alone; configure a multimodal model and rerun with --vlm, or have an agent review the frames
- Shot #1 (0.0–3.7s): 3D render at only 37% confidence, runner-up live action
- Shot #2 (3.7–6.7s): 3D render at only 44% confidence, runner-up live action
- Shot #3 (6.7–12.1s): 3D render at only 40% confidence, runner-up live action
- Shot #4 (12.1–14.4s): Live action or AI, to confirm by an image model: no VLM or image-reading agent has looked at the frames yet, and frame rate, noise and device tags can all be changed by frame interpolation, re-encodes or a phone export
- Shot #5 (14.4–16.0s): Live action or AI, to confirm by an image model: no VLM or image-reading agent has looked at the frames yet, and frame rate, noise and device tags can all be changed by frame interpolation, re-encodes or a phone export
- Shot #6 (16.0–19.2s): 3D render at only 34% confidence, runner-up live action
- Shot #7 (19.2–21.5s): 3D render at only 30% confidence, runner-up live action
- Shot #8 (21.5–27.3s): 3D render at only 32% confidence, runner-up live action
- Shot #9 (27.3–29.6s): 3D render at only 39% confidence, runner-up live action
- Shot #10 (29.6–33.0s): 3D render at only 33% confidence, runner-up live action
- Shot #11 (33.0–34.4s): 3D render at only 36% confidence, runner-up live action
- Shot #12 (34.4–36.8s): 3D render at only 36% confidence, runner-up live action
- Shot #13 (36.8–37.7s): 3D render at only 30% confidence, runner-up live action
- Shot #14 (37.7–44.3s): 3D render at only 42% confidence, runner-up live action
- Shot #15 (44.3–45.3s): 3D render at only 29% confidence, runner-up live action
- Shot #16 (45.3–47.3s): 3D render at only 44% confidence, runner-up live action
- Shot #17 (47.3–49.7s): 3D render at only 49% confidence, runner-up live action
- Shot #18 (49.7–54.8s): 3D render at only 34% confidence, runner-up live action
- Shot #19 (54.8–57.4s): code / template render at only 42% confidence, runner-up 3D render
- Shot #20 (57.4–59.3s): 3D render at only 36% confidence, runner-up live action
- Shot #21 (59.3–59.9s): 3D render at only 37% confidence, runner-up live action
- No AI listened to the soundtrack: real voice versus TTS is inferred from the waveform; the effects were found on the separated effects track and their types are estimated from the sound. Play the stems and each effect under “Sound” to check
- music source to confirm: most likely stock library music (63%); how to check is under “Sound”

# Part two · Remake plan

Planned for **MiniMax H3 / H3 Max**: ≤15 s per call, several shots per call, takes reference video (3 clips, ≤15 s in all), ≤9 reference images, first / last frame, native sound. Name another model and the split, lengths and prompts are redone for it.

## Remake it yourself: do it in this order

Copy the method and the rhythm, not the pictures: keep what each part does and fill it with your own content and material.

This is a 3D / animation. Do the steps in this order; the detail for each is in the matching subsection below.

1. **Write the content**: one picture of your own for each of the 21 shots in the shot list
2. **Collect material**: the real material in the picture (live footage) needs the original files, listed under “What to prepare”
3. **Fill in the prompts**: this run had no image reading, so the shot descriptions in the units are empty; have the agent read the shots first
4. **Generate**: 7 calls (53 s), several shots each. Each shot gets one source frame for composition (subtitles erased, in `remake/refs/`), the swapped-in people, animals and products get reference images, and the prompt lists the shots in order
5. **Adapt the prompts to your model**: each unit's draft is already laid out in MiniMax H3 / H3 Max's shot, tag and audio format; refine it against the model's prompt guide before generating, or have the agent rewrite it against the guide
6. **Live shots**: 2 shots to film yourself; camera and light under “Shoot” below
7. **Motion graphics**: have the agent make an editable first version and change the text and pictures on top of it rather than starting from scratch; the first version is only a start, where it differs from the original is under “Code build”
8. **Voice**: the original is TTS voice-over; record it yourself or use TTS
9. **Edit**: follow the order and lengths in the shot list; the original has 21 shots at 2.9s each; 15 transitions under “Edit”
10. **Subtitles and styled text**: import `packaging/subtitles.srt` and replace the words; timing and style under “Packaging layer”
11. **Music**: find a track at the same tempo and mood (source: to confirm, about 78 BPM, F major)
12. **Sound effects**: 30; place similar ones from a library at the times under “Sound”
13. **Put it together and compare**: hand the shots you made to the agent; it places them on the original timeline, keeps the original where yours are missing, and renders a side-by-side comparison with the original

### Shoot

Shoot every shot of one scene before moving to the next; within a scene, shoot the wider sizes first and the close-ups last so the lighting is set only once. Leave about 1s of handle at both ends of every take.

**S1**: shots #4, #5 (3.87s on screen)
- Lighting: soft frontal light (flat light), key light frontal, cool (daylight / cool-white LED)
- Setup medium shot · moving camera (gimbal / handheld pan) · push-in: shots #5, 1.57s on screen, shoot about 3.6s
- Setup close-up · moving camera (gimbal / handheld pan) · push-in: shots #4, 2.3s on screen, shoot about 4.3s

Gear (inferred from the measured light):
- 18-inch ring light or a diffused LED panel just behind and above the phone
- or face a window by day, window behind the camera

### AI generation

**7 generations, 53 s in total**

> ⚠️ G1, G2, G3, G4, G5, G6, G7: the prompts are the tool's drafts, already in MiniMax H3 / H3 Max's layout. Check them against the model's conventions and good prompts for similar shots, then put the finals into `remake/prompts.json` and have the agent check the format.

- **How it is generated**: multi-shot from key frames

| Part | Shots | Time | Length | Prepare |
|---|---|---|---|---|
| G1 | #1, #2 | 0.0–6.7s | 6.7s | reference images |
| G2 | #3 | 6.7–12.1s | generate 6s, trim to 5.4s | reference images |
| G3 | #6, #7 | 16.0–21.5s | 5.6s | reference images |
| G4 | #8, #9 | 21.5–29.6s | generate 9s, trim to 8.0s | reference images |
| G5 | #10–#13 | 29.6–37.7s | generate 9s, trim to 8.1s | reference images |
| G6 | #14–#16 | 37.7–47.3s | 9.7s | reference images |
| G7 | #17, #18, #20, #21 | 47.3–54.8s, 57.4–59.9s | 9.9s | reference images |

<details class="ref"><summary>Why it is split this way</summary>

- Grouping: consecutive shots share a call where they fit, ≤10s per call, ≤4 shots; a long stretch is cut at a scene change first
- Inputs: the model also takes reference video, but key frames are used here: one key frame per shot fixes composition and look, swapped-in things get their own images
- Audio: the model can generate action sound effects and ambience along with the picture; voice-over is better done as separate TTS and mixed in, so copy and timing stay editable
- Packaging: the text label, subtitle, counter, styled text, title on the generated shots is post-production packaging: keep it out of the prompts (erased from source references) and lay it back on from the packaging timeline after generation

</details>

<details><summary>Frames to make first (18)</summary>

When swapping people or products, or switching to shot-by-shot image-to-video, prepare each shot's first frame as below:

| Shot | Role | How | Reference images | Save as |
|---|---|---|---|---|
| #1 | first frame | text-to-image (or low-denoise I2I from source frame) | `shots/shot_001_first.jpg` (source first frame: composition and style reference) | `remake/redrawn/shot001.png` |
| #2 | first frame | text-to-image (or low-denoise I2I from source frame) | `shots/shot_002_first.jpg` (source first frame: composition and style reference) | `remake/redrawn/shot002.png` |
| #3 | first frame | text-to-image (or low-denoise I2I from source frame) | `shots/shot_003_first.jpg` (source first frame: composition and style reference) | `remake/redrawn/shot003.png` |
| #6 | first frame | text-to-image (or low-denoise I2I from source frame) | `shots/shot_006_first.jpg` (source first frame: composition and style reference) | `remake/redrawn/shot006.png` |
| #7 | first frame | text-to-image (or low-denoise I2I from source frame) | `shots/shot_007_first.jpg` (source first frame: composition and style reference) | `remake/redrawn/shot007.png` |
| #8 | first frame | text-to-image (or low-denoise I2I from source frame) | `shots/shot_008_first.jpg` (source first frame: composition and style reference) | `remake/redrawn/shot008.png` |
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
| #20 | first frame | text-to-image (or low-denoise I2I from source frame) | `shots/shot_020_first.jpg` (source first frame: composition and style reference) | `remake/redrawn/shot020.png` |
| #21 | first frame | text-to-image (or low-denoise I2I from source frame) | `shots/shot_021_first.jpg` (source first frame: composition and style reference) | `remake/redrawn/shot021.png` |

- **#1 first frame (text-to-image (or low-denoise I2I from source frame))**
  - Image prompt: Vertical 9:16. medium close-up, subject in the upper middle of the frame, camera push-in
- **#2 first frame (text-to-image (or low-denoise I2I from source frame))**
  - Image prompt: Vertical 9:16. medium close-up, subject in the lower middle of the frame, camera push-in
- **#3 first frame (text-to-image (or low-denoise I2I from source frame))**
  - Image prompt: Vertical 9:16. medium shot, subject in the left of the frame, camera push-in
- **#6 first frame (text-to-image (or low-denoise I2I from source frame))**
  - Image prompt: Vertical 9:16. medium shot, subject in the upper middle of the frame, camera push-in
- **#7 first frame (text-to-image (or low-denoise I2I from source frame))**
  - Image prompt: Vertical 9:16. medium shot, subject in the upper right of the frame, camera push-in
- **#8 first frame (text-to-image (or low-denoise I2I from source frame))**
  - Image prompt: Vertical 9:16. medium close-up, subject in the upper middle of the frame, camera push-in
- **#9 first frame (text-to-image (or low-denoise I2I from source frame))**
  - Image prompt: Vertical 9:16. medium close-up, subject centred in frame, camera push-in
- **#10 first frame (text-to-image (or low-denoise I2I from source frame))**
  - Image prompt: Vertical 9:16. medium close-up, subject centred in frame, camera push-in
- **#11 first frame (text-to-image (or low-denoise I2I from source frame))**
  - Image prompt: Vertical 9:16. medium close-up, subject centred in frame, camera push-in
- **#12 first frame (text-to-image (or low-denoise I2I from source frame))**
  - Image prompt: Vertical 9:16. medium close-up, subject in the lower middle of the frame, camera push-in
- **#13 first frame (text-to-image (or low-denoise I2I from source frame))**
  - Image prompt: Vertical 9:16. medium close-up, subject centred in frame, camera pull-out
- **#14 first frame (text-to-image (or low-denoise I2I from source frame))**
  - Image prompt: Vertical 9:16. medium close-up, subject in the upper right of the frame, camera push-in
- **#15 first frame (text-to-image (or low-denoise I2I from source frame))**
  - Image prompt: Vertical 9:16. medium shot, subject in the lower middle of the frame, camera push-in
- **#16 first frame (text-to-image (or low-denoise I2I from source frame))**
  - Image prompt: Vertical 9:16. close-up, subject in the upper middle of the frame, camera pan / track
- **#17 first frame (text-to-image (or low-denoise I2I from source frame))**
  - Image prompt: Vertical 9:16. medium shot, subject in the upper right of the frame, camera push-in
- **#18 first frame (text-to-image (or low-denoise I2I from source frame))**
  - Image prompt: Vertical 9:16. medium shot, subject centred in frame, camera push-in
- **#20 first frame (text-to-image (or low-denoise I2I from source frame))**
  - Image prompt: Vertical 9:16. full shot, subject in the upper middle of the frame, camera push-in
- **#21 first frame (text-to-image (or low-denoise I2I from source frame))**
  - Image prompt: Vertical 9:16. medium shot, subject in the upper middle of the frame, camera push-in

</details>

<details><summary>G1 · shots #1, #2 · 6.7s</summary>

- reference images: source frames of shots #1, #2 (subtitles erased)

Draft prompt (in MiniMax H3 / H3 Max's layout; check it and put the final into remake/prompts.json before generating):

```text
integrated_multimodal_description: Generate the shots below in order in one go, hard cuts between them; each shot takes composition, size and camera from its source frame image. Vertical 9:16; backlit / background brighter than subject, medium-soft, warm tones, background clearly blurred.
[Shot 1] (no description: write one in the image review) (composition: <Picture 1>)
[Shot 2] At 00:03.667, the camera cuts to: (no description: write one in the image review) (composition: <Picture 2>)
overall_soundscape: Only the natural sounds of the actions on screen.
non_diegetic_music: N/A
```

</details>

<details><summary>G2 · shots #3 · 5.4s</summary>

- reference images: source frames of shots #3 (subtitles erased)

Draft prompt (in MiniMax H3 / H3 Max's layout; check it and put the final into remake/prompts.json before generating):

```text
integrated_multimodal_description: Generate the shots below in order in one go, hard cuts between them; each shot takes composition, size and camera from its source frame image. Vertical 9:16; backlit / background brighter than subject, medium-soft, warm tones, background clearly blurred.
[Shot 1] (no description: write one in the image review) (composition: <Picture 1>)
overall_soundscape: Only the natural sounds of the actions on screen.
non_diegetic_music: N/A
```

</details>

<details><summary>G3 · shots #6, #7 · 5.6s</summary>

- reference images: source frames of shots #6, #7 (subtitles erased)

Draft prompt (in MiniMax H3 / H3 Max's layout; check it and put the final into remake/prompts.json before generating):

```text
integrated_multimodal_description: Generate the shots below in order in one go, hard cuts between them; each shot takes composition, size and camera from its source frame image. Vertical 9:16; backlit / background brighter than subject, medium-soft, warm tones, background clearly blurred.
[Shot 1] (no description: write one in the image review) (composition: <Picture 1>)
[Shot 2] At 00:03.200, the camera cuts to: (no description: write one in the image review) (composition: <Picture 2>)
overall_soundscape: Only the natural sounds of the actions on screen.
non_diegetic_music: N/A
```

</details>

<details><summary>G4 · shots #8, #9 · 8.0s</summary>

- reference images: source frames of shots #8, #9 (subtitles erased)

Draft prompt (in MiniMax H3 / H3 Max's layout; check it and put the final into remake/prompts.json before generating):

```text
integrated_multimodal_description: Generate the shots below in order in one go, hard cuts between them; each shot takes composition, size and camera from its source frame image. Vertical 9:16; backlit / background brighter than subject, medium-soft, warm tones, background clearly blurred.
[Shot 1] (no description: write one in the image review) (composition: <Picture 1>)
[Shot 2] At 00:05.733, the camera cuts to: (no description: write one in the image review) (composition: <Picture 2>)
overall_soundscape: Only the natural sounds of the actions on screen.
non_diegetic_music: N/A
```

</details>

<details><summary>G5 · shots #10–#13 · 8.1s</summary>

- reference images: source frames of shots #10, #11, #12, #13 (subtitles erased)

Draft prompt (in MiniMax H3 / H3 Max's layout; check it and put the final into remake/prompts.json before generating):

```text
integrated_multimodal_description: Generate the shots below in order in one go, hard cuts between them; each shot takes composition, size and camera from its source frame image. Vertical 9:16; backlit / background brighter than subject, medium-soft, warm tones, background clearly blurred.
[Shot 1] (no description: write one in the image review) (composition: <Picture 1>)
[Shot 2] At 00:03.433, the camera cuts to: (no description: write one in the image review) (composition: <Picture 2>)
[Shot 3] At 00:04.866, the camera cuts to: (no description: write one in the image review) (composition: <Picture 3>)
[Shot 4] At 00:07.233, the camera cuts to: (no description: write one in the image review) (composition: <Picture 4>)
overall_soundscape: Only the natural sounds of the actions on screen.
non_diegetic_music: N/A
```

</details>

<details><summary>G6 · shots #14–#16 · 9.7s</summary>

- reference images: source frames of shots #14, #15, #16 (subtitles erased)

Draft prompt (in MiniMax H3 / H3 Max's layout; check it and put the final into remake/prompts.json before generating):

```text
integrated_multimodal_description: Generate the shots below in order in one go, hard cuts between them; each shot takes composition, size and camera from its source frame image. Vertical 9:16; backlit / background brighter than subject, medium-soft, warm tones, background clearly blurred.
[Shot 1] (no description: write one in the image review) (composition: <Picture 1>)
[Shot 2] At 00:06.633, the camera cuts to: (no description: write one in the image review) (composition: <Picture 2>)
[Shot 3] At 00:07.666, the camera cuts to: (no description: write one in the image review) (composition: <Picture 3>)
overall_soundscape: Only the natural sounds of the actions on screen.
non_diegetic_music: N/A
```

</details>

<details><summary>G7 · shots #17, #18, #20, #21 · 9.9s</summary>

- reference images: source frames of shots #17, #18, #20, #21 (subtitles erased)

- these shots are separated by inserts in the cut: generate them together and put the inserts back in the edit

Draft prompt (in MiniMax H3 / H3 Max's layout; check it and put the final into remake/prompts.json before generating):

```text
integrated_multimodal_description: Generate the shots below in order in one go, hard cuts between them; each shot takes composition, size and camera from its source frame image. Vertical 9:16; backlit / background brighter than subject, medium-soft, warm tones, background clearly blurred.
[Shot 1] (no description: write one in the image review) (composition: <Picture 1>)
[Shot 2] At 00:02.333, the camera cuts to: (no description: write one in the image review) (composition: <Picture 2>)
[Shot 3] At 00:07.466, the camera cuts to: (no description: write one in the image review) (composition: <Picture 3>)
[Shot 4] At 00:09.299, the camera cuts to: (no description: write one in the image review) (composition: <Picture 4>)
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

- Part 1: shots #19 (54.8–57.4s)

Remake assets (all in the report folder; hand them over together with the data below to whoever writes the code, or to an LLM):
- `shots/shot_XXX_first.jpg` / `_last.jpg`: first / last frame of each shot at full size, for layout, type size and margins
- `shots/shot_XXX_strip.jpg`: key frames about every 0.5 s, to follow the animation
- `shots/shot_XXX_elements.jpg` and `_el_NN.jpg` / `_st_NN.jpg` / `_ly_NN.jpg`: full-size crop of every element once settled, numbered as in the motion timeline; redraw shapes from them, cut out icons, logos and illustrations that cannot be redrawn
- `packaging/overlays.ass`, `packaging/timeline.json`: timing, position and colour of the text

How to build the pictures (by the measured picture type):
- vector shapes: SVG shapes + interpolate() / spring() keyframes, positions and timing measured from the frame

| Shot | Time | Build | Picture | Camera | Colours | On-screen text |
|---|---|---|---|---|---|---|
| #19 | 54.8–57.4s | vector shapes | (to fill from the images: what the elements form and how they move) | push in 69%/s, picture drifts up | ground #db9d7b · #fab58c #ef7f2b #f9b14c #b86c42 · drawn #d68524 #205f97 #e2d4b3 #3b1817 | — |

**Picture scenes** (a new scene whenever what is drawn moves or changes shape as a whole inside a shot. `frames/` holds first / middle / last full-size frames per scene, `scene_XX_layer.png` the drawn layer of the middle frame (background and text removed, alpha by how strongly it stands out), `frames/points/scene_XX.json` samples of that layer, one `x y r g b a` per row with x, y in 0–1. Place particles, trace lines or redraw shapes from these instead of guessing from a description. `track` in `frames/scenes.json` follows the layer's centre and spread over time)

| Scene | Shot | Time | Ground | Background glow | Drawn colours | Pieces | Area (x0 y0 x1 y1) | Motion |
|---|---|---|---|---|---|---|---|---|
| scene_01 | #19 | 54.8–57.4s | #c8bca7 | #a39b55, centre (0.52, 0.13), radius 0.24 | #b79e27 #1f4869 #60a3b8 | 31 | 0.02 0.01 0.97 0.97 | zoom in 103%/s, pans (-14.0%, -5.2%)/s, points wander |

Per-shot motion timeline (measured: positions in % of frame width / height, colours sampled once the element settles; read together with the key-frame strip)

<details class="ref"><summary>Motion #19 54.8–57.4s (whip pan in) · 0 events</summary>

![#19 54.8–57.4s (whip pan in)](shots/shot_019_strip.jpg)

- Ground #db9d7b; other main colours #fab58c #ef7f2b #f9b14c #b86c42; drawn layer #d68524 #205f97 #e2d4b3 #3b1817
Element crops (numbers match the motion list below; L = the continuously moving layer mid-shot and at the end, S = elements that never move), full-size files in `shots/`:

![#19 54.8–57.4s (whip pan in)](shots/shot_019_elements.jpg)

- [crop L1](shots/shot_019_ly_01.jpg) [crop L2](shots/shot_019_ly_02.jpg) · Continuous layer: 100% of the frame moves through the whole shot (x 0%–100%, y 0%–100%), e.g. drifting gradients, particle flow, breathing glow

</details>

### Edit

- Cut in the order and lengths of the shot list
- Rhythm: 20.0 cuts per minute, 1.93s average live-action shot; 2 camera set-up(s) / location(s); 0 jump cut(s) and 0 punch-in(s) within the same set-up; inserts (screenshots / screen recordings / cards / stock) take 94%; transitions blur transition×2, cut×5, flash cut×1, whip pan×7, zoom transition×5

**Transitions**

<details class="ref"><summary>all 15</summary>

| Time | Into shot | Transition |
|---|---|---|
| 3.5–3.9s | #2 | flash cut, 0.4s |
| 6.7–6.9s | #3 | whip pan, rightwards, 0.2s |
| 11.9–12.4s | #4 | whip pan, leftwards, 0.5s |
| 14.4–14.4s | #5 | zoom transition, a few frames |
| 16.0–16.1s | #6 | whip pan, rightwards, 0.2s |
| 18.9–19.2s | #7 | whip pan, rightwards, 0.2s |
| 21.4–22.0s | #8 | blur transition, 0.6s |
| 27.2–27.8s | #9 | zoom transition, 0.6s |
| 33.0–33.0s | #11 | whip pan, leftwards, a few frames |
| 36.8–36.8s | #13 | zoom transition |
| 37.4–38.1s | #14 | zoom transition, 0.7s |
| 47.3–47.3s | #17 | zoom transition |
| 49.6–49.8s | #18 | blur transition, 0.3s |
| 54.8–54.8s | #19 | whip pan, leftwards |
| 57.3–57.5s | #20 | whip pan, rightwards, 0.2s |

</details>

## Appendix

### Shot by shot

Each shot has two parts: what is visible on screen, and how the tools infer it was made (with the basis); remake prompts last. Folded by default.

<details class="ref"><summary>#1 00:00.000–00:03.667 · 3D render + code / editor overlays (subtitles)</summary>

![shot_001](shots/shot_001.jpg)

**Visible on screen** (check against the frames)
- Framing / light: medium close-up; centred; camera push-in; key light frontal (from the camera side; both sides of the subject about equally bright); soft light (wide lit-to-shadow ramp); neutral tone
- Text track (subtitle/bottom): tattoos / asecret / servant's / then
- Text track (text/middle): RE
- Text track (subtitle/middle): head... / hair

**How it was made, as inferred by the tools** (inferred, not seen)
- Inference: 3D render 37%, live action 22%, AI-generated video 21% (deterministic)
- Material: rendered by the creator
- Basis (tool measurements, not necessarily visible to the eye):
  - The whole file is native 30fps and photographic shots carry no 24fps-source duplicate frames (93% of the duration): common in straight-from-phone footage, but generators can output 30fps and frame interpolation leaves no duplicates, so this is weak evidence
  - Platform transcode (YouTube) has compressed the sensor noise away, but the file and this shot are native 30fps with no 24fps-source duplicate frames: a slight lean to phone footage (generators can output 30fps too, and frame interpolation leaves no duplicates)

- Remake: 3D render: a video model gives an approximation (see the generation units); for precise multiple angles, model in 3D and render in Blender

</details>

<details class="ref"><summary>#2 00:03.667–00:06.700 · 3D render + code / editor overlays (subtitles)</summary>

![shot_002](shots/shot_002.jpg)

**Visible on screen** (check against the frames)
- Framing / light: medium close-up; centred; camera push-in; key light frame right, three-quarter front; medium-soft; neutral tone
- Text track (subtitle/bottom): guest. / never
- Text track (subtitle/bottom): AS TQLP BY HERODOTUS / A$ YOLD BY HERODOTUS / A TOLD BY HERbDOTUS
- Text track (subtitle/middle): he's / And

**How it was made, as inferred by the tools** (inferred, not seen)
- Inference: 3D render 44%, live action 18%, AI-generated video 16% (deterministic)
- Material: rendered by the creator
- Basis (tool measurements, not necessarily visible to the eye):
  - The whole file is native 30fps and photographic shots carry no 24fps-source duplicate frames (93% of the duration): common in straight-from-phone footage, but generators can output 30fps and frame interpolation leaves no duplicates, so this is weak evidence
  - Platform transcode (YouTube) has compressed the sensor noise away, but the file and this shot are native 30fps with no 24fps-source duplicate frames: a slight lean to phone footage (generators can output 30fps too, and frame interpolation leaves no duplicates)

- Remake: 3D render: a video model gives an approximation (see the generation units); for precise multiple angles, model in 3D and render in Blender

</details>

<details class="ref"><summary>#3 00:06.700–00:12.100 · 3D render + code / editor overlays (subtitles, title)</summary>

![shot_003](shots/shot_003.jpg)

**Visible on screen** (check against the frames)
- Framing / light: medium shot; left of centre; camera push-in; key light frontal (from the camera side; both sides of the subject about equally bright); medium-soft; warm tone
- Text track (subtitle/bottom): get / nobody / searches / ahaircut.
- Text track (subtitle/middle): road / watched. / read. / searched.
- Text track (subtitle/middle): READ / READI
- Text track (title/top): WEEK

**How it was made, as inferred by the tools** (inferred, not seen)
- Inference: 3D render 40%, live action 21%, AI-generated video 19% (deterministic)
- Material: rendered by the creator
- Basis (tool measurements, not necessarily visible to the eye):
  - The whole file is native 30fps and photographic shots carry no 24fps-source duplicate frames (93% of the duration): common in straight-from-phone footage, but generators can output 30fps and frame interpolation leaves no duplicates, so this is weak evidence
  - Platform transcode (YouTube) has compressed the sensor noise away, but the file and this shot are native 30fps with no 24fps-source duplicate frames: a slight lean to phone footage (generators can output 30fps too, and frame interpolation leaves no duplicates)

- Remake: 3D render: a video model gives an approximation (see the generation units); for precise multiple angles, model in 3D and render in Blender

</details>

<details class="ref"><summary>#4 00:12.100–00:14.400 · live action + code / editor overlays (subtitles, text labels, title); brings in real material (live footage (whether it is filmed at all, and own footage or a film / drama clip, confirm by looking))</summary>

![shot_004](shots/shot_004.jpg)

**Visible on screen** (check against the frames)
- Camera / lighting: close-up; moving camera (gimbal / handheld pan); soft frontal light (flat light); key light frontal (from the camera side; both sides of the subject about equally bright); lighting ratio about 1.1:1 (0.1 stops); soft light (almost no lit / shadow edge)
- Text track (subtitle/bottom): grows / aninch / amonth,
- Text track (text/middle): waits.
- Text track (subtitle/middle): a month / amonth
- Text track (title/top): WEEK / inch

**How it was made, as inferred by the tools** (inferred, not seen)
- Inference: live action 36%, AI-generated video 33%, 3D render 15% (deterministic)
- ⚠️ To confirm: Live action or AI, to confirm by an image model: no VLM or image-reading agent has looked at the frames yet, and frame rate, noise and device tags can all be changed by frame interpolation, re-encodes or a phone export
- Material: the user's real material (whether it is filmed at all, and own footage or a film / drama clip, confirm by looking): live footage (whether it is filmed at all, and own footage or a film / drama clip, confirm by looking)
- Basis (tool measurements, not necessarily visible to the eye):
  - A face covers 14% of the frame and appears in 83% of sampled frames: a close-up of a person, flat colour blocks mostly come from walls / clothing, rendered-texture cues down-weighted
  - Photographic texture: noise σ=0.15, 241 colours, 19% flat blocks
  - The whole file is native 30fps and photographic shots carry no 24fps-source duplicate frames (93% of the duration): common in straight-from-phone footage, but generators can output 30fps and frame interpolation leaves no duplicates, so this is weak evidence
  - Platform transcode (YouTube) has compressed the sensor noise away, but the file and this shot are native 30fps with no 24fps-source duplicate frames: a slight lean to phone footage (generators can output 30fps too, and frame interpolation leaves no duplicates)

- Remake: Source is live action: reshoot per the shooting plan (shot size / camera setup / lighting); it can also be remade with AI instead; real material the user must supply: live footage (whether it is filmed at all, and own footage or a film / drama clip, confirm by looking) (whole frame)

</details>

<details class="ref"><summary>#5 00:14.400–00:15.967 · live action + code / editor overlays (subtitles, text labels); brings in real material (live footage (whether it is filmed at all, and own footage or a film / drama clip, confirm by looking))</summary>

![shot_005](shots/shot_005.jpg)

**Visible on screen** (check against the frames)
- Camera / lighting: medium shot; moving camera (gimbal / handheld pan); soft frontal light (flat light); key light frontal (from the camera side; both sides of the subject about equally bright); lighting ratio about 1.3:1 (0.3 stops); soft light (wide lit-to-shadow ramp)
- Text on objects in the scene (not subtitles): WEEK
- Text track (subtitle/bottom): every / morning.
- Text track (text/middle): hechecks
- Text track (text/middle): HA!
- Text track (title/top): WEEK

**How it was made, as inferred by the tools** (inferred, not seen)
- Inference: live action 30%, AI-generated video 28%, 3D render 26% (deterministic)
- ⚠️ To confirm: Live action or AI, to confirm by an image model: no VLM or image-reading agent has looked at the frames yet, and frame rate, noise and device tags can all be changed by frame interpolation, re-encodes or a phone export
- Material: the user's real material (whether it is filmed at all, and own footage or a film / drama clip, confirm by looking): live footage (whether it is filmed at all, and own footage or a film / drama clip, confirm by looking)
- Basis (tool measurements, not necessarily visible to the eye):
  - Photographic texture: noise σ=0.22, 297 colours, 14% flat blocks
  - The whole file is native 30fps and photographic shots carry no 24fps-source duplicate frames (93% of the duration): common in straight-from-phone footage, but generators can output 30fps and frame interpolation leaves no duplicates, so this is weak evidence
  - Platform transcode (YouTube) has compressed the sensor noise away, but the file and this shot are native 30fps with no 24fps-source duplicate frames: a slight lean to phone footage (generators can output 30fps too, and frame interpolation leaves no duplicates)

- Remake: Source is live action: reshoot per the shooting plan (shot size / camera setup / lighting); it can also be remade with AI instead; real material the user must supply: live footage (whether it is filmed at all, and own footage or a film / drama clip, confirm by looking) (whole frame)

</details>

<details class="ref"><summary>#6 00:15.967–00:19.167 · 3D render + code / editor overlays (subtitles, title)</summary>

![shot_006](shots/shot_006.jpg)

**Visible on screen** (check against the frames)
- Framing / light: medium shot; centred; camera push-in; key light frontal (from the camera side; both sides of the subject about equally bright); hard light (sharp shadow edge); neutral tone
- Text track (subtitle/bottom): hesends / order8 / there, / ashave,
- Text track (subtitle/middle): with / ask / Theservant
- Text track (title/top): WEST

**How it was made, as inferred by the tools** (inferred, not seen)
- Inference: 3D render 34%, live action 24%, AI-generated video 23% (deterministic)
- Material: rendered by the creator
- Basis (tool measurements, not necessarily visible to the eye):
  - The whole file is native 30fps and photographic shots carry no 24fps-source duplicate frames (93% of the duration): common in straight-from-phone footage, but generators can output 30fps and frame interpolation leaves no duplicates, so this is weak evidence
  - Platform transcode (YouTube) has compressed the sensor noise away, but the file and this shot are native 30fps with no 24fps-source duplicate frames: a slight lean to phone footage (generators can output 30fps too, and frame interpolation leaves no duplicates)

- Remake: 3D render: a video model gives an approximation (see the generation units); for precise multiple angles, model in 3D and render in Blender

</details>

<details class="ref"><summary>#7 00:19.167–00:21.533 · 3D render + code / editor overlays (subtitles)</summary>

![shot_007](shots/shot_007.jpg)

**Visible on screen** (check against the frames)
- Framing / light: medium shot; right of centre; camera push-in; key light frontal (from the camera side; both sides of the subject about equally bright); medium-soft; warm tone
- Text track (subtitle/bottom): even / peek / head,
- Text track (subtitle/middle): ofhis / Ahead:
- Text track (text/middle): ING

**How it was made, as inferred by the tools** (inferred, not seen)
- Inference: 3D render 30%, live action 29%, AI-generated video 27% (deterministic)
- Material: rendered by the creator
- Basis (tool measurements, not necessarily visible to the eye):
  - Photographic texture: noise σ=0.17, 267 colours, 20% flat blocks
  - The whole file is native 30fps and photographic shots carry no 24fps-source duplicate frames (93% of the duration): common in straight-from-phone footage, but generators can output 30fps and frame interpolation leaves no duplicates, so this is weak evidence
  - Platform transcode (YouTube) has compressed the sensor noise away, but the file and this shot are native 30fps with no 24fps-source duplicate frames: a slight lean to phone footage (generators can output 30fps too, and frame interpolation leaves no duplicates)

- Remake: 3D render: a video model gives an approximation (see the generation units); for precise multiple angles, model in 3D and render in Blender

</details>

<details class="ref"><summary>#8 00:21.533–00:27.267 · 3D render + code / editor overlays (subtitles, styled text)</summary>

![shot_008](shots/shot_008.jpg)

**Visible on screen** (check against the frames)
- Framing / light: medium close-up; centred; camera push-in; key light frontal (from the camera side; both sides of the subject about equally bright); soft light (almost no lit / shadow edge); warm tone
- Text track (subtitle/bottom): sixteen / guards / every / gate.
- Text track (text/bottom): ING
- Text track (subtitle/bottom): KING / EKING / IEKING / ING
- Text track (subtitle/bottom): E KING / KING

**How it was made, as inferred by the tools** (inferred, not seen)
- Inference: 3D render 32%, live action 27%, AI-generated video 25% (deterministic)
- Material: rendered by the creator
- Basis (tool measurements, not necessarily visible to the eye):
  - The whole file is native 30fps and photographic shots carry no 24fps-source duplicate frames (93% of the duration): common in straight-from-phone footage, but generators can output 30fps and frame interpolation leaves no duplicates, so this is weak evidence
  - Platform transcode (YouTube) has compressed the sensor noise away, but the file and this shot are native 30fps with no 24fps-source duplicate frames: a slight lean to phone footage (generators can output 30fps too, and frame interpolation leaves no duplicates)

- Remake: 3D render: a video model gives an approximation (see the generation units); for precise multiple angles, model in 3D and render in Blender

</details>

<details class="ref"><summary>#9 00:27.267–00:29.567 · 3D render + code / editor overlays (subtitles, title)</summary>

![shot_009](shots/shot_009.jpg)

**Visible on screen** (check against the frames)
- Framing / light: medium close-up; centred; camera push-in; key light frame left, three-quarter front; soft light (wide lit-to-shadow ramp); warm tone
- Text track (subtitle/bottom): post, / dump / Toget
- Text track (subtitle/middle): and / headed.
- Text track (title/top): DAY

**How it was made, as inferred by the tools** (inferred, not seen)
- Inference: 3D render 39%, live action 21%, AI-generated video 20% (deterministic)
- Material: rendered by the creator
- Basis (tool measurements, not necessarily visible to the eye):
  - The whole file is native 30fps and photographic shots carry no 24fps-source duplicate frames (93% of the duration): common in straight-from-phone footage, but generators can output 30fps and frame interpolation leaves no duplicates, so this is weak evidence
  - Platform transcode (YouTube) has compressed the sensor noise away, but the file and this shot are native 30fps with no 24fps-source duplicate frames: a slight lean to phone footage (generators can output 30fps too, and frame interpolation leaves no duplicates)

- Remake: 3D render: a video model gives an approximation (see the generation units); for precise multiple angles, model in 3D and render in Blender

</details>

<details class="ref"><summary>#10 00:29.567–00:33.000 · 3D render + code / editor overlays (subtitles, title)</summary>

![shot_010](shots/shot_010.jpg)

**Visible on screen** (check against the frames)
- Framing / light: medium close-up; centred; camera push-in; key light frame left, three-quarter front; soft light (wide lit-to-shadow ramp); warm tone
- Text track (subtitle/bottom): gates, / sandals..
- Text track (subtitle/middle): a haircut. / Amonth / thedouble / sandals...
- Text track (title/top): DAY / 米米米米米米米米米米米米
- Text track (title/top): 30

**How it was made, as inferred by the tools** (inferred, not seen)
- Inference: 3D render 33%, live action 25%, AI-generated video 24% (deterministic)
- Material: rendered by the creator
- Basis (tool measurements, not necessarily visible to the eye):
  - The whole file is native 30fps and photographic shots carry no 24fps-source duplicate frames (93% of the duration): common in straight-from-phone footage, but generators can output 30fps and frame interpolation leaves no duplicates, so this is weak evidence
  - Platform transcode (YouTube) has compressed the sensor noise away, but the file and this shot are native 30fps with no 24fps-source duplicate frames: a slight lean to phone footage (generators can output 30fps too, and frame interpolation leaves no duplicates)

- Remake: 3D render: a video model gives an approximation (see the generation units); for precise multiple angles, model in 3D and render in Blender

</details>

<details class="ref"><summary>#11 00:33.000–00:34.433 · 3D render + code / editor overlays (text labels, title)</summary>

![shot_011](shots/shot_011.jpg)

**Visible on screen** (check against the frames)
- Framing / light: medium close-up; centred; camera push-in; key light frontal (from the camera side; both sides of the subject about equally bright); soft light (almost no lit / shadow edge); warm tone
- Text track (text/bottom): Nothing
- Text track (text/middle): tear
- Text track (title/top): DAY
- Text track (title/top): 30

**How it was made, as inferred by the tools** (inferred, not seen)
- Inference: 3D render 36%, live action 23%, AI-generated video 22% (deterministic)
- Material: rendered by the creator
- Basis (tool measurements, not necessarily visible to the eye):
  - The whole file is native 30fps and photographic shots carry no 24fps-source duplicate frames (93% of the duration): common in straight-from-phone footage, but generators can output 30fps and frame interpolation leaves no duplicates, so this is weak evidence
  - Platform transcode (YouTube) has compressed the sensor noise away, but the file and this shot are native 30fps with no 24fps-source duplicate frames: a slight lean to phone footage (generators can output 30fps too, and frame interpolation leaves no duplicates)

- Remake: 3D render: a video model gives an approximation (see the generation units); for precise multiple angles, model in 3D and render in Blender

</details>

<details class="ref"><summary>#12 00:34.433–00:36.800 · 3D render + code / editor overlays (subtitles, title)</summary>

![shot_012](shots/shot_012.jpg)

**Visible on screen** (check against the frames)
- Framing / light: medium close-up; centred; camera push-in; key light frontal (from the camera side; both sides of the subject about equally bright); medium-soft; warm tone
- Text track (subtitle/bottom): sixteen / miles...
- Text track (title/top): DAY / 1,600
- Text track (title/top): 30 / MILES

**How it was made, as inferred by the tools** (inferred, not seen)
- Inference: 3D render 36%, live action 23%, AI-generated video 21% (deterministic)
- Material: rendered by the creator
- Basis (tool measurements, not necessarily visible to the eye):
  - The whole file is native 30fps and photographic shots carry no 24fps-source duplicate frames (93% of the duration): common in straight-from-phone footage, but generators can output 30fps and frame interpolation leaves no duplicates, so this is weak evidence
  - Platform transcode (YouTube) has compressed the sensor noise away, but the file and this shot are native 30fps with no 24fps-source duplicate frames: a slight lean to phone footage (generators can output 30fps too, and frame interpolation leaves no duplicates)

- Remake: 3D render: a video model gives an approximation (see the generation units); for precise multiple angles, model in 3D and render in Blender

</details>

<details class="ref"><summary>#13 00:36.800–00:37.667 · 3D render + code / editor overlays (subtitles, title, static graphics)</summary>

![shot_013](shots/shot_013.jpg)

**Visible on screen** (check against the frames)
- Framing / light: medium close-up; centred; camera pull-out; key light frontal (from the camera side; both sides of the subject about equally bright); soft light (almost no lit / shadow edge); neutral tone
- Text track (text/middle): HA!
- Text track (text/middle): HA!
- Text track (subtitle/middle): haircut? / Atthe
- Text track (title/top): 30

**How it was made, as inferred by the tools** (inferred, not seen)
- Inference: 3D render 30%, live action 29%, AI-generated video 27% (deterministic)
- Material: rendered by the creator
- Basis (tool measurements, not necessarily visible to the eye):
  - Photographic texture: noise σ=0.24, 282 colours, 18% flat blocks
  - The whole file is native 30fps and photographic shots carry no 24fps-source duplicate frames (93% of the duration): common in straight-from-phone footage, but generators can output 30fps and frame interpolation leaves no duplicates, so this is weak evidence
  - Platform transcode (YouTube) has compressed the sensor noise away, but the file and this shot are native 30fps with no 24fps-source duplicate frames: a slight lean to phone footage (generators can output 30fps too, and frame interpolation leaves no duplicates)

- Remake: 3D render: a video model gives an approximation (see the generation units); for precise multiple angles, model in 3D and render in Blender

</details>

<details class="ref"><summary>#14 00:37.667–00:44.300 · 3D render + code / editor overlays (subtitles, title)</summary>

![shot_014](shots/shot_014.jpg)

**Visible on screen** (check against the frames)
- Framing / light: medium close-up; right of centre; camera push-in; key light frontal (from the camera side; both sides of the subject about equally bright); medium-soft; warm tone
- Text on objects in the scene (not subtitles): CHA!, HA!
- Text track (subtitle/bottom): gate, / upside / down / purse.
- Text track (subtitle/middle): CHA! / HA!
- Text track (subtitle/middle): him like / his / leans
- Text track (text/middle): HA!

**How it was made, as inferred by the tools** (inferred, not seen)
- Inference: 3D render 42%, live action 19%, AI-generated video 18% (deterministic)
- Material: rendered by the creator
- Basis (tool measurements, not necessarily visible to the eye):
  - The whole file is native 30fps and photographic shots carry no 24fps-source duplicate frames (93% of the duration): common in straight-from-phone footage, but generators can output 30fps and frame interpolation leaves no duplicates, so this is weak evidence
  - Platform transcode (YouTube) has compressed the sensor noise away, but the file and this shot are native 30fps with no 24fps-source duplicate frames: a slight lean to phone footage (generators can output 30fps too, and frame interpolation leaves no duplicates)

- Remake: 3D render: a video model gives an approximation (see the generation units); for precise multiple angles, model in 3D and render in Blender

</details>

<details class="ref"><summary>#15 00:44.300–00:45.333 · 3D render + code / editor overlays (text labels, title)</summary>

![shot_015](shots/shot_015.jpg)

**Visible on screen** (check against the frames)
- Framing / light: medium shot; centred; camera push-in; key light frontal (from the camera side; both sides of the subject about equally bright); soft light (almost no lit / shadow edge); warm tone
- Text track (text/bottom): Iater.
- Text track (text/middle): walks
- Text track (title/top): 93 / DAY

**How it was made, as inferred by the tools** (inferred, not seen)
- Inference: 3D render 29%, live action 28%, AI-generated video 26% (deterministic)
- Material: rendered by the creator
- Basis (tool measurements, not necessarily visible to the eye):
  - Photographic texture: noise σ=0.22, 300 colours, 15% flat blocks
  - The whole file is native 30fps and photographic shots carry no 24fps-source duplicate frames (93% of the duration): common in straight-from-phone footage, but generators can output 30fps and frame interpolation leaves no duplicates, so this is weak evidence
  - Platform transcode (YouTube) has compressed the sensor noise away, but the file and this shot are native 30fps with no 24fps-source duplicate frames: a slight lean to phone footage (generators can output 30fps too, and frame interpolation leaves no duplicates)

- Remake: 3D render: a video model gives an approximation (see the generation units); for precise multiple angles, model in 3D and render in Blender

</details>

<details class="ref"><summary>#16 00:45.333–00:47.333 · 3D render + code / editor overlays (text labels, subtitles, title)</summary>

![shot_016](shots/shot_016.jpg)

**Visible on screen** (check against the frames)
- Framing / light: close-up; centred; camera pan / track; key light frontal (from the camera side; both sides of the subject about equally bright); soft light (almost no lit / shadow edge); warm tone
- Text track (text/bottom): and says
- Text track (subtitle/middle): thegovernor's / hall, / kneels,
- Text track (title/top): DAY / 93

**How it was made, as inferred by the tools** (inferred, not seen)
- Inference: 3D render 44%, live action 18%, AI-generated video 17% (deterministic)
- Material: rendered by the creator
- Basis (tool measurements, not necessarily visible to the eye):
  - The whole file is native 30fps and photographic shots carry no 24fps-source duplicate frames (93% of the duration): common in straight-from-phone footage, but generators can output 30fps and frame interpolation leaves no duplicates, so this is weak evidence
  - Platform transcode (YouTube) has compressed the sensor noise away, but the file and this shot are native 30fps with no 24fps-source duplicate frames: a slight lean to phone footage (generators can output 30fps too, and frame interpolation leaves no duplicates)

- Remake: 3D render: a video model gives an approximation (see the generation units); for precise multiple angles, model in 3D and render in Blender

</details>

<details class="ref"><summary>#17 00:47.333–00:49.667 · 3D render + code / editor overlays (subtitles)</summary>

![shot_017](shots/shot_017.jpg)

**Visible on screen** (check against the frames)
- Framing / light: medium shot; right of centre; camera push-in; key light frontal (from the camera side; both sides of the subject about equally bright); hard light (sharp shadow edge); warm tone
- Text track (subtitle/bottom): only / hewas / given. / me.

**How it was made, as inferred by the tools** (inferred, not seen)
- Inference: 3D render 49%, live action 17%, AI-generated video 16% (deterministic)
- Material: rendered by the creator
- Basis (tool measurements, not necessarily visible to the eye):
  - The whole file is native 30fps and photographic shots carry no 24fps-source duplicate frames (93% of the duration): common in straight-from-phone footage, but generators can output 30fps and frame interpolation leaves no duplicates, so this is weak evidence
  - Platform transcode (YouTube) has compressed the sensor noise away, but the file and this shot are native 30fps with no 24fps-source duplicate frames: a slight lean to phone footage (generators can output 30fps too, and frame interpolation leaves no duplicates)

- Remake: 3D render: a video model gives an approximation (see the generation units); for precise multiple angles, model in 3D and render in Blender

</details>

<details class="ref"><summary>#18 00:49.667–00:54.800 · 3D render + code / editor overlays (subtitles, styled text)</summary>

![shot_018](shots/shot_018.jpg)

**Visible on screen** (check against the frames)
- Framing / light: medium shot; centred; camera push-in; key light frontal (from the camera side; both sides of the subject about equally bright); soft light (wide lit-to-shadow ramp); neutral tone
- Text track (subtitle/bottom): passes. / And / Ietter. / comes
- Text track (subtitle/middle): RE / REVO / REVOL
- Text track (subtitle/middle): the stubble / word.
- Text track (text/middle): REVOLT

**How it was made, as inferred by the tools** (inferred, not seen)
- Inference: 3D render 34%, live action 26%, AI-generated video 25% (deterministic)
- Material: rendered by the creator
- Basis (tool measurements, not necessarily visible to the eye):
  - The whole file is native 30fps and photographic shots carry no 24fps-source duplicate frames (93% of the duration): common in straight-from-phone footage, but generators can output 30fps and frame interpolation leaves no duplicates, so this is weak evidence
  - Platform transcode (YouTube) has compressed the sensor noise away, but the file and this shot are native 30fps with no 24fps-source duplicate frames: a slight lean to phone footage (generators can output 30fps too, and frame interpolation leaves no duplicates)

- Remake: 3D render: a video model gives an approximation (see the generation units); for precise multiple angles, model in 3D and render in Blender

</details>

<details class="ref"><summary>#19 00:54.800–00:57.433 · code / template render</summary>

![shot_019](shots/shot_019.jpg)

**Visible on screen** (check against the frames)
- Text track (text in the picture/bottom): ayear. / king's / capita / burning.

**How it was made, as inferred by the tools** (inferred, not seen)
- Inference: code / template render 42%, 3D render 30%, live action 12% (deterministic)
- Material: rendered by the creator
- Basis (tool measurements, not necessarily visible to the eye):
  - Rendered texture: 47% flat colour blocks, 95% of pixels use only 127 colours, 50% axis-aligned edges
  - The whole file is native 30fps and photographic shots carry no 24fps-source duplicate frames (93% of the duration): common in straight-from-phone footage, but generators can output 30fps and frame interpolation leaves no duplicates, so this is weak evidence
  - Platform transcode (YouTube) has compressed the sensor noise away, but the file and this shot are native 30fps with no 24fps-source duplicate frames: a slight lean to phone footage (generators can output 30fps too, and frame interpolation leaves no duplicates)

- Remake: Code render: have a strong coding model (such as Claude Opus 5.5 or later, or the Gemini 4 series) rebuild it in code from the rhythm, key frames and layout, optionally on an HTML video framework such as HyperFrames or Remotion; 100% controllable, no video model needed

</details>

<details class="ref"><summary>#20 00:57.433–00:59.267 · 3D render + code / editor overlays (subtitles, text labels, title)</summary>

![shot_020](shots/shot_020.jpg)

**Visible on screen** (check against the frames)
- Framing / light: full shot; centred; camera push-in; key light frontal (from the camera side; both sides of the subject about equally bright); soft light (almost no lit / shadow edge); warm tone
- Text track (subtitle/bottom): years / of
- Text track (text/middle): REVOLT
- Text track (subtitle/middle): haircut.. / haircut.
- Text track (title/top): YEARS

**How it was made, as inferred by the tools** (inferred, not seen)
- Inference: 3D render 36%, live action 23%, AI-generated video 22% (deterministic)
- Material: rendered by the creator
- Basis (tool measurements, not necessarily visible to the eye):
  - The whole file is native 30fps and photographic shots carry no 24fps-source duplicate frames (93% of the duration): common in straight-from-phone footage, but generators can output 30fps and frame interpolation leaves no duplicates, so this is weak evidence
  - Platform transcode (YouTube) has compressed the sensor noise away, but the file and this shot are native 30fps with no 24fps-source duplicate frames: a slight lean to phone footage (generators can output 30fps too, and frame interpolation leaves no duplicates)

- Remake: 3D render: a video model gives an approximation (see the generation units); for precise multiple angles, model in 3D and render in Blender

</details>

<details class="ref"><summary>#21 00:59.267–00:59.900 · 3D render + code / editor overlays (text labels, title)</summary>

![shot_021](shots/shot_021.jpg)

**Visible on screen** (check against the frames)
- Framing / light: medium shot; centred; camera push-in; key light frontal (from the camera side; both sides of the subject about equally bright); soft light (almost no lit / shadow edge); warm tone
- Text track (text/bottom): war.
- Text track (text/middle): REVOLT
- Text track (title/top): 50
- Text track (title/top): YEARS

**How it was made, as inferred by the tools** (inferred, not seen)
- Inference: 3D render 37%, live action 22%, AI-generated video 21% (deterministic)
- Material: rendered by the creator
- Basis (tool measurements, not necessarily visible to the eye):
  - The whole file is native 30fps and photographic shots carry no 24fps-source duplicate frames (93% of the duration): common in straight-from-phone footage, but generators can output 30fps and frame interpolation leaves no duplicates, so this is weak evidence
  - Platform transcode (YouTube) has compressed the sensor noise away, but the file and this shot are native 30fps with no 24fps-source duplicate frames: a slight lean to phone footage (generators can output 30fps too, and frame interpolation leaves no duplicates)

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
