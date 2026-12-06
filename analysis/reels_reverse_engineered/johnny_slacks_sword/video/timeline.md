---
videomd: 1
part: timeline
shots: 13
tokens: 1268
---

# Timeline

One shot per line: `#<n> start-end (s) | key value | …`. A key ending in `~` is the tools' inference; keys without it are visible on screen or measured directly.
`story` job in the story and the point · `seen` what is on screen · `act` acting (emotion, strength, face) · `camera` camera move · `overlay` overlays · `made~` how it was made (inferred) · `material~` where the material came from (inferred) · `remake` remake route · `flag` needs a second look
Full detail for a shot is in `video/shots/<n>.md` (e.g. `video/shots/07.md`).

```videomd-timeline
#01 0.0-4.2 | story grab attention, Counterintuitive hook + host cre… | seen Hook: Johnny in workshop, 'keep sharpening a sword...' with … | camera smooth move | overlay subtitle | made~ live action 74% · runner-up 3D render 7% | material~ the user's real material: live footage | remake reshoot · S1
#02 4.2-9.4 | story set the scene, Establish baseline (Level 1) + pr… | seen Johnny introduces Level 1 - kitchen knife. Push-in on host. … | camera smooth move | overlay subtitle, title | made~ live action 67% · runner-up code / template render 12% | material~ the user's real material: live footage | remake reshoot · S2
#03 9.4-15.4 | story add information, Process detail: 1 week on one b… | seen Week 1 polisher demo. Johnny at workbench. Live action + hea… | camera smooth move | transition dissolve 0.2s | overlay subtitle, styled text | made~ live action 54% · runner-up code / template render 24% | material~ the user's real material: live footage | remake reshoot · S3 | flag low confidence
#04 15.4-17.8 | story show evidence, Quantified result for Level 2 | seen Level 2 reveal: ~300g to cut thread + tomato in half. Johnny… | camera smooth move | overlay subtitle, title | made~ live action 69% · runner-up code / template render 9% | material~ the user's real material: live footage | remake reshoot · S1
#05 17.8-18.9 | story add information, Show the Level 2 blade (katana)… | seen Product shot: real katana on workbench. Live action insert s… | camera static (subject moves) | made~ live action 68% · runner-up code / template render 12% | material~ the user's real material: live footage | remake reshoot · S1
#06 18.9-26.7 | story add information, Transition to katana cutting de… | seen Johnny pulls back to show full katana demo. Live action + ca… | camera smooth move | overlay subtitle, title | made~ live action 69% · runner-up code / template render 11% | material~ the user's real material: live footage | remake reshoot · S1
#07 26.7-33.9 | story show evidence, Visual proof: razor cuts bamboo e… | seen Level 4: Razor sharpness demo cutting bamboo. Live action cu… | camera smooth move | transition dissolve 1.1s | overlay subtitle, title | made~ live action 59% · runner-up code / template render 20% | material~ the user's real material: live footage | remake reshoot · S1 | flag low confidence
#08 33.9-40.8 | story turn, Material shift: steel → volcanic glass → n… | seen Level 5: Obsidian edge (~3 nanometers). Johnny handling volc… | camera static (subject moves) | overlay subtitle, text, title | made~ live action 54% · runner-up code / template render 25% | material~ the user's real material: live footage | remake reshoot · S4 | flag low confidence
#09 40.8-45.2 | story Mind-blowing metric: 3 nanometers — atomic scale | seen Extreme close-up: 3 nanometer edge. Macro live action + maxi… | camera smooth move | overlay subtitle, title | made~ 3D render 57% · runner-up code / template render 29% | material~ rendered by the creator | remake AI generation / 3D render · G1 | flag low confidence,disputed
#10 45.2-49.3 | story Ultimate level: Tungsten edge | seen Level 6 reveal: Tungsten — sharpest ever made. Johnny presen… | camera static | transition jump cut | overlay subtitle, title | made~ live action 54% · runner-up code / template render 22% | material~ the user's real material: live footage | remake reshoot · S5 | flag low confidence
#11 49.3-53.6 | story Dramatic camera move for final level | seen Camera tilt up on Johnny with tungsten blade. Live action + … | camera smooth move | transition dissolve 0.3s | overlay subtitle | made~ live action 58% · runner-up code / template render 20% | material~ the user's real material: live footage | remake reshoot · S3 | flag low confidence
#12 53.6-56.4 | story deliver the conclusion, Final product beauty sho… | seen Static product shot: tungsten blade. Live action + label. | camera smooth move | overlay subtitle | made~ live action 65% · runner-up code / template render 14% | material~ the user's real material: live footage | remake reshoot · S3
#13 56.4-60.9 | story deliver the conclusion, Epic wide — host in his … | seen Final wide: Johnny in workshop, journey complete. Extreme pu… | camera smooth move | transition dissolve 0.3s | made~ live action 66% · runner-up code / template render 13% | material~ the user's real material: live footage | remake reshoot · S1
```
