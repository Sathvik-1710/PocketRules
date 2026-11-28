# Shot Direction Spec: Beats and Sub-Shots

Canvas: 1080x1920, 30fps. Every Short = beats (story units, 3-6s) split into sub-shots (visual units, **1.5-2.2s**). Exception: one punch shot of 1.0-1.2s per Short.

## The six mandatory shot modes

| Mode | Camera | Bill | Hand action | Scene |
|---|---|---|---|---|
| `closeup_face` | Macro on face, fills 70-85% of frame height, slow push-in (scale 1.0 to 1.12) | Smirk, eyebrow raise, eye-flick, jaw set | Usually none (hands off on purpose) | Soft paper texture + one prop edge visible at frame side |
| `split_vs` | Vertical or diagonal split, two panels, snap-in transition | Visible in one or both panels, different states per side | Optional: points at a panel | Two contrasting scenes (Day 1 vs Day 7, Price vs Cost) |
| `pov_object` | Over-Bill's-shoulder or straight-on at the object, object fills 60%+ of frame | Shoulder/hand/lapel only, face off-screen | Taps, drags, flips the object | The object itself: phone, receipt, contract, cart |
| `desk_confrontation` | Eye-level wide of a desk, Bill leaning in, viewer sits opposite | Leaning, tie straighten, half-smirk | Slides an item across the desk, taps the line | Desk, lamp, ledger; visible (no blur) |
| `hand_override` | Tight on hands + prop, slight handheld jitter | Only hands and sleeve/cuff | Crosses out, stamps, slams, flicks away, circles in ink | The bait/prop (reminder, button, price tag) |
| `scale_contrast` | Extreme wide or extreme macro, large size difference | Tiny vs giant (or giant vs tiny prop) | Optional | Big number vs small person, one huge price against tiny coin |

## Mode rules
- No two consecutive sub-shots share a mode.
- 20-26s Short: use at least 4 modes. 28-36s Short: use all 6.
- Opening shot mode must differ from the last Short's opening mode.
- `closeup_face` at most 3 times per Short and never twice in a row.
- Cliff-break (4.4-4.8s) must be a mode change into `hand_override`, `split_vs`, or `scale_contrast`.

## Sub-shot JSON schema (for upgrading `makeShot(p, i, j, parts)`)

```json
{
  "id": "b2s1",
  "t0": 4.4,
  "t1": 6.0,
  "mode": "hand_override",
  "line": "You even set a reminder.",
  "camera": {
    "angle": "top_down | eye_level | low_angle | over_shoulder | macro",
    "move": "push_in | pull_out | snap_cut | handheld | static",
    "scale_from": 1.0,
    "scale_to": 1.12
  },
  "bill": {
    "visible": "face | hands_only | shoulder | full_body | none",
    "pose": "hip | tie_tug | lean_in | arms_crossed | shoulder_shrug | walk_off",
    "face": "smirk_crooked | brow_raise | eyes_flat | unbothered | amused | cold_stare",
    "y": 0.55
  },
  "hand": {
    "action": "cross_out | slide | stamp | slam | tap | flick | circle | none",
    "prop": "reminder_note",
    "anchor": "prop.corner_tl"
  },
  "setting": {
    "scene": "desk | phone_screen | checkout | street | split",
    "blur": 0.0,
    "props": ["phone", "ink_pen"]
  },
  "caption": { "text": "DAY 7", "style": "bold_ink", "position": "lower_third" },
  "sfx": ["paper_slap"],
  "transition_in": "hard_cut | snap_split | ink_wipe"
}
```

### Field rules
- `bill.y`: fraction of frame height for Bill's vertical anchor. Not 0.64 (old y=1230) for two shots in a row.
- `setting.blur`: default 0.0. Maximum 0.15. The old 4.5%-gray blurred backdrop is retired.
- `hand.action`: `none` is allowed but must be intentional; more than 3 `none` in a row fails lint.
- `caption.text` is never a duplicate of `line`.
- `transition_in` must vary: no more than 2 of the same in a row.

## Beat-level fields
```json
{
  "beat": 2,
  "purpose": "setup | turn | price | exit",
  "lines": ["..."],
  "sub_shots": ["b2s1", "b2s2"]
}
```
Every Short has exactly one `turn` beat and one `price` beat; `exit` is optional.

## Timing cadence
- Cut every 1.5-2.2s. Never let two cuts be the same length in a row (vary by at least 0.2s).
- Camera moves are slow and constant inside a sub-shot (no jitter except `hand_override`).
- Beat pause `[beat]` = 0.3-0.5s hold on a `closeup_face` or `hand_override`.

## Shot recipes for the cliff (4.4-4.8s)
1. closeup smirk to hand slams a stamp on the bait (paper slap)
2. desk wide to snap-in split with the price on the right
3. pov phone to scale_contrast: the number grows to fill the screen
