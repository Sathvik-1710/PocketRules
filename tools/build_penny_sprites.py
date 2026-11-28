#!/usr/bin/env python3
r"""
Pocket Rules - T8A Penny Sprite Builder (`tools/build_penny_sprites.py`)
========================================================================
Generates 5 code-drawn transparent 440x690 RGBA PNG sprites in
`assets/brand/poses_penny/` matching T8A PENNY SPRITES spec:
  - Copper fill #C77D3A (distinct from Creddy & Bill)
  - Thin #111111 outline matched to Bill's rendered line weight (~4.4 px on canvas
    when Penny is drawn at 40% of Bill's height -> ~10 px inside 440x690 PNG)
  - Ink eyes & brows built in code, stick limbs + shoes at spine x=220, feet y=678
  - 5 poses: neutral, worried, question (tilt), arms_cross, relieved
"""

from __future__ import annotations

import math
from pathlib import Path

from PIL import Image, ImageDraw

ROOT = Path(__file__).resolve().parent.parent
OUT_DIR = ROOT / "assets" / "brand" / "poses_penny"

W, H = 440, 690
COPPER = (199, 125, 58, 255)       # #C77D3A
COPPER_RIM = (224, 158, 92, 255)   # subtle warm rim highlight
COPPER_REED = (146, 82, 30, 255)   # minted edge reeding
COPPER_SHINE = (238, 190, 140, 90) # subtle upper-left specular coin shine
CHEEK = (224, 108, 72, 140)
INK = (17, 17, 17, 255)            # #111111
PAPER = (242, 242, 240, 255)       # #F2F2F0
WHITE = (255, 255, 255, 255)
LW_CARD = 10   # 10 * (340/690) = ~4.9 px at 40% height (matches Bill's 4-5 px)
LW_LIMB = 10


def draw_shoe(ang_deg: float = 0.0) -> Image.Image:
    sw, sh = 64, 24
    tmp = Image.new("RGBA", (sw + 20, sh + 20), (0, 0, 0, 0))
    td = ImageDraw.Draw(tmp)
    td.ellipse([10, 10, 10 + sw, 10 + sh], fill=WHITE, outline=INK, width=8)
    return tmp.rotate(-ang_deg, resample=Image.Resampling.BICUBIC, expand=True)


def draw_coin_head(pose: str, tilt_deg: float = 0.0) -> Image.Image:
    """Draw Penny's copper coin head/body (centered around (220, 232), r=176) with minted rim & shine."""
    layer = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(layer)
    cx, cy, r = 220, 232, 176

    # Coin circle body
    d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=COPPER, outline=INK, width=LW_CARD)

    # Diagonal coin specular shine (clipped cleanly inside coin interior)
    shine = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    sd = ImageDraw.Draw(shine)
    sd.polygon([(cx - 160, cy - 20), (cx - 18, cy - 175), (cx + 42, cy - 175), (cx - 140, cy + 45)], fill=COPPER_SHINE)
    coin_mask = Image.new("L", (W, H), 0)
    ImageDraw.Draw(coin_mask).ellipse([cx - r + 10, cy - r + 10, cx + r - 10, cy + r - 10], fill=255)
    shine_clipped = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    shine_clipped.paste(shine, (0, 0), coin_mask)
    layer = Image.alpha_composite(layer, shine_clipped)
    d = ImageDraw.Draw(layer)

    # Inner minted coin rim + reeding dashes
    r_in = r - 20
    d.ellipse([cx - r_in, cy - r_in, cx + r_in, cy + r_in], outline=COPPER_RIM, width=6)
    for k in range(24):
        a0 = (k / 24.0) * math.tau
        a1 = ((k + 0.45) / 24.0) * math.tau
        rr = r - 12
        d.line([
            (cx + math.cos(a0) * rr, cy + math.sin(a0) * rr),
            (cx + math.cos(a1) * rr, cy + math.sin(a1) * rr),
        ], fill=COPPER_REED, width=5)

    # Subtle minted "1c" coin mark near bottom rim (unmistakably a penny at phone size)
    mx, my = cx, cy + 114
    d.ellipse([mx - 24, my - 20, mx + 24, my + 20], outline=COPPER_REED, width=4)
    # Minimal geometric "1c" stroke
    d.line([(mx - 10, my - 8), (mx - 4, my - 12), (mx - 4, my + 10)], fill=COPPER_REED, width=4)
    d.arc([mx + 2, my - 9, mx + 18, my + 9], start=40, end=320, fill=COPPER_REED, width=4)
    d.line([(mx + 10, my - 13), (mx + 10, my + 13)], fill=COPPER_REED, width=3)

    # Ink eyes & brows built in code (positions relative to coin center cx, cy)
    eye_y = cy - 24
    lx, rx = cx - 44, cx + 44

    def draw_cheeks() -> None:
        for chx in (lx - 34, rx + 34):
            d.ellipse([chx - 16, cy + 12, chx + 16, cy + 28], fill=CHEEK)

    def draw_eyes_open(look_dy: int = 0, big: bool = False) -> None:
        erx, ery = (24, 26) if big else (21, 23)
        for ex in (lx, rx):
            d.ellipse([ex - erx, eye_y - ery, ex + erx, eye_y + ery], fill=PAPER, outline=INK, width=7)
            d.ellipse([ex - 9, eye_y - 9 + look_dy, ex + 9, eye_y + 9 + look_dy], fill=INK)
            # Crisp eye catchlight highlight
            d.ellipse([ex - 5, eye_y - 6 + look_dy, ex - 1, eye_y - 2 + look_dy], fill=WHITE)

    if pose == "neutral":
        draw_cheeks()
        draw_eyes_open()
        # Gently arched relaxed brows
        d.line([(lx - 26, eye_y - 36), (lx + 22, eye_y - 40)], fill=INK, width=9)
        d.line([(rx - 22, eye_y - 40), (rx + 26, eye_y - 36)], fill=INK, width=9)
        # Warm subtle smile arc
        pts = [(cx - 34 + k * 6.8, cy + 44 + 14 * math.sin((k / 10.0) * math.pi)) for k in range(11)]
        d.line(pts, fill=INK, width=9, joint="curve")

    elif pose == "worried":
        draw_cheeks()
        draw_eyes_open(look_dy=2)
        # Inner corners raised worried brows
        d.line([(lx - 28, eye_y - 30), (lx + 24, eye_y - 48)], fill=INK, width=9)
        d.line([(rx - 24, eye_y - 48), (rx + 28, eye_y - 30)], fill=INK, width=9)
        # Wavy nervous mouth
        pts = []
        for k in range(13):
            u = k / 12.0
            pts.append((cx - 38 + u * 76, cy + 52 + 8 * math.sin(u * math.pi * 2.5)))
        d.line(pts, fill=INK, width=8, joint="curve")

    elif pose == "question":
        draw_eyes_open(look_dy=-4, big=True)
        # One brow high & arched, other lower
        pts_b = [(lx - 26 + k * 6.5, eye_y - 44 - 12 * math.sin((k / 8.0) * math.pi)) for k in range(9)]
        d.line(pts_b, fill=INK, width=9, joint="curve")
        d.line([(rx - 22, eye_y - 34), (rx + 26, eye_y - 36)], fill=INK, width=9)
        # Small curious "o" mouth off-center
        d.ellipse([cx - 6, cy + 42, cx + 22, cy + 68], fill=PAPER, outline=INK, width=8)

    elif pose == "arms_cross":
        # Half-lidded / focused determined eyes
        draw_eyes_open()
        d.line([(lx - 26, eye_y - 26), (lx + 24, eye_y - 22)], fill=INK, width=9)
        d.line([(rx - 24, eye_y - 22), (rx + 26, eye_y - 26)], fill=INK, width=9)
        # Flat skeptical smirk
        pts = [(cx - 32 + k * 6.4, cy + 52 - (k * 1.2 if k > 5 else 0)) for k in range(11)]
        d.line(pts, fill=INK, width=9, joint="curve")

    elif pose == "relieved":
        draw_cheeks()
        # Happy curved "^ ^" eyes
        for ex in (lx, rx):
            pts_e = [(ex - 24 + k * 6.0, eye_y + 4 - 16 * math.sin((k / 8.0) * math.pi)) for k in range(9)]
            d.line(pts_e, fill=INK, width=9, joint="curve")
        # Soft lifted brows
        d.line([(lx - 26, eye_y - 34), (lx + 20, eye_y - 42)], fill=INK, width=8)
        d.line([(rx - 20, eye_y - 42), (rx + 26, eye_y - 34)], fill=INK, width=8)
        # Relaxed smile
        pts = [(cx - 34 + k * 6.8, cy + 44 + 16 * math.sin((k / 10.0) * math.pi)) for k in range(11)]
        d.line(pts, fill=INK, width=9, joint="curve")

    if tilt_deg:
        layer = layer.rotate(tilt_deg, resample=Image.Resampling.BICUBIC, center=(cx, cy))
    return layer


def build_pose(pose: str) -> Image.Image:
    canvas = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(canvas)
    cx = W // 2  # 220
    hip_y = 404
    foot_y = 674

    # Stick legs + oval shoes centered on spine x=220
    lx, rx = cx - 54, cx + 54
    d.line([(cx - 42, hip_y), (lx, foot_y)], fill=INK, width=LW_LIMB)
    d.line([(cx + 42, hip_y), (rx, foot_y)], fill=INK, width=LW_LIMB)
    for fx, ang in [(lx - 14, -8.0), (rx + 14, 10.0)]:
        shoe = draw_shoe(ang)
        canvas.alpha_composite(shoe, (int(fx - shoe.width // 2), int(foot_y - shoe.height // 2)))

    # Composite tilted or upright copper coin head
    tilt = 12.0 if pose == "question" else 0.0
    head = draw_coin_head(pose, tilt_deg=tilt)
    canvas.alpha_composite(head, (0, 0))

    # Draw arms cleanly after coin rim
    d = ImageDraw.Draw(canvas)
    sy = 270
    l_edge, r_edge = cx - 172, cx + 172

    def hand(hx: int, hy: int, rx_h: int = 18, ry_h: int = 12) -> None:
        d.ellipse([hx - rx_h, hy - ry_h, hx + rx_h, hy + ry_h], fill=WHITE, outline=INK, width=7)

    if pose == "neutral":
        # Left hand on hip, right arm relaxed out
        d.line([(l_edge, sy), (l_edge - 34, sy + 52), (l_edge + 12, sy + 102)], fill=INK, width=LW_LIMB, joint="curve")
        hand(l_edge + 14, sy + 104)
        d.line([(r_edge, sy), (r_edge + 30, sy + 42), (r_edge + 18, sy + 92)], fill=INK, width=LW_LIMB, joint="curve")
        hand(r_edge + 18, sy + 98)

    elif pose == "worried":
        # Both arms bent up nervously clutching near lower edge
        d.line([(l_edge + 4, sy + 16), (l_edge - 26, sy + 72), (cx - 34, sy + 106)], fill=INK, width=LW_LIMB, joint="curve")
        d.line([(r_edge - 4, sy + 16), (r_edge + 26, sy + 72), (cx + 34, sy + 106)], fill=INK, width=LW_LIMB, joint="curve")
        hand(cx - 32, sy + 108, 17, 11)
        hand(cx + 32, sy + 108, 17, 11)

    elif pose == "question":
        # Left hand on hip, right hand raised toward chin in questioning pose
        d.line([(l_edge, sy), (l_edge - 32, sy + 52), (l_edge + 10, sy + 102)], fill=INK, width=LW_LIMB, joint="curve")
        hand(l_edge + 12, sy + 104)
        d.line([(r_edge - 4, sy + 10), (r_edge + 36, sy + 32), (cx + 46, sy + 96)], fill=INK, width=LW_LIMB, joint="curve")
        hand(cx + 44, sy + 96, 17, 12)

    elif pose == "arms_cross":
        # Crisp crossed arms resting in front of lower copper coin torso
        d.line([(l_edge + 8, sy + 18), (l_edge - 22, sy + 78), (cx + 46, sy + 92)], fill=INK, width=LW_LIMB, joint="curve")
        d.line([(r_edge - 8, sy + 18), (r_edge + 22, sy + 78), (cx - 46, sy + 92)], fill=INK, width=LW_LIMB, joint="curve")
        hand(cx + 48, sy + 92, 16, 10)
        hand(cx - 48, sy + 92, 16, 10)

    elif pose == "relieved":
        # Relaxed open palms slightly out & calm
        d.line([(l_edge, sy + 10), (l_edge - 34, sy + 64), (l_edge - 24, sy + 114)], fill=INK, width=LW_LIMB, joint="curve")
        hand(l_edge - 24, sy + 120)
        d.line([(r_edge, sy + 10), (r_edge + 34, sy + 64), (r_edge + 24, sy + 114)], fill=INK, width=LW_LIMB, joint="curve")
        hand(r_edge + 24, sy + 120)

    return canvas


def main() -> int:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    for pose in ("neutral", "worried", "question", "arms_cross", "relieved"):
        im = build_pose(pose)
        out_path = OUT_DIR / f"{pose}.png"
        im.save(out_path, format="PNG")
        print(f"Built {out_path} ({im.size}, mode={im.mode}, bytes={out_path.stat().st_size})")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
