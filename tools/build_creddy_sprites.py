#!/usr/bin/env python3
r"""
Pocket Rules - T7 Creddy Sprite Builder (`tools/build_creddy_sprites.py`)
========================================================================
Builds 3 transparent 440x690 RGBA sprites in `assets/brand/poses_creddy/`
using the real blue gradient card photo texture, gold EMV chip, and
contactless waves from `assets/brand/creddy_src/creddy.png`:
  - neutral.png       (hand on hip, sunglasses, raised brow, smirk)
  - glasses_slid.png  (glasses slid down, expressive eyes peeking, knowing grin)
  - shock.png         (arms up, wide eyes, arched brows, open O mouth)

Follows CREDDY SPRITE SPEC v1 + v1.1 (blue Creddy confirmed by Rosh):
  - Does NOT recolor, tint, or flatten the card gradient.
  - Patches original face area cleanly from surrounding gradient.
  - Rebuilds outline (~5.5 px), limbs (~4.5 px), and faces cleanly at 440x690.
"""

from __future__ import annotations

import math
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw

ROOT = Path(__file__).resolve().parent.parent
SRC = ROOT / "assets" / "brand" / "creddy_src" / "creddy.png"
OUT_DIR = ROOT / "assets" / "brand" / "poses_creddy"

W_SPRITE, H_SPRITE = 440, 690
CARD_W, CARD_H = 294, 470
CARD_X0 = (W_SPRITE - CARD_W) // 2  # 73 -> centered on spine x=220
CARD_Y0 = 14
CARD_RAD = 14
INK = (17, 17, 17, 255)
PAPER = (242, 242, 240, 255)


def extract_clean_card() -> Image.Image:
    """Cut clean blue card (inset 3px to strip paper edge), patch face seamlessly, resize to CARD_W x CARD_H."""
    if not SRC.exists():
        raise FileNotFoundError(f"Missing Creddy source image: {SRC}")
    im = Image.open(SRC).convert("RGB")
    arr = np.array(im)

    # Detect exact blue card bounding box
    blue = (arr[..., 2].astype(int) - arr[..., 0].astype(int) > 35) & (arr[..., 2] > 110)
    ys, xs = np.where(blue)
    x0, x1, y0, y1 = int(xs.min()), int(xs.max()), int(ys.min()), int(ys.max())

    # Inset slightly to avoid any blended paper-grid border pixels around corners
    pad = 3
    card_np = arr[y0 + pad : y1 - pad + 1, x0 + pad : x1 - pad + 1].copy()
    ch, cw, _ = card_np.shape

    # Patch ONLY inside the actual face bbox + generous margin using a smooth 2D quadratic gradient fit
    # so zero horizontal streaks or JPEG fringes remain while preserving the natural diagonal blue gradient.
    upper_h = int(ch * 0.44)
    sub = card_np[:upper_h].astype(np.float64)
    ys_g, xs_g = np.mgrid[0:upper_h, 0:cw]
    # True black/dark-gray ink has low blue-minus-red difference AND low brightness
    ink_core = ((sub[..., 2] - sub[..., 0]) < 22) | (sub.max(axis=2) < 120)
    # Dilate ink mask by 6px vertically & horizontally to eat all JPEG ringing around black lines
    mask_patch = ink_core.copy()
    for dy in range(-6, 7):
        for dx in range(-6, 7):
            shifted = np.roll(np.roll(ink_core, dy, axis=0), dx, axis=1)
            mask_patch |= shifted
    # Only patch pixels inside central face region (keep clean borders intact)
    face_roi = (xs_g >= int(cw * 0.10)) & (xs_g <= int(cw * 0.90)) & (ys_g >= int(ch * 0.04)) & (ys_g <= int(ch * 0.34))
    dirty = mask_patch & face_roi
    clean = (~mask_patch) & (xs_g >= 4) & (xs_g <= cw - 5) & (ys_g >= 4)
    cx_n = xs_g[clean] / cw
    cy_n = ys_g[clean] / upper_h
    A_clean = np.column_stack([np.ones_like(cx_n), cx_n, cy_n, cx_n**2, cx_n * cy_n, cy_n**2])
    dx_n = xs_g[dirty] / cw
    dy_n = ys_g[dirty] / upper_h
    A_dirty = np.column_stack([np.ones_like(dx_n), dx_n, dy_n, dx_n**2, dx_n * dy_n, dy_n**2])
    for c in range(3):
        coef, *_ = np.linalg.lstsq(A_clean, sub[clean, c], rcond=None)
        pred = np.clip(A_dirty @ coef, 0, 255)
        card_np[:upper_h, :, c][dirty] = pred.astype(np.uint8)

    card_im = Image.fromarray(card_np, mode="RGB").resize((CARD_W, CARD_H), Image.Resampling.LANCZOS)

    # Rounded mask + transparent RGBA
    mask = Image.new("L", (CARD_W, CARD_H), 0)
    md = ImageDraw.Draw(mask)
    md.rounded_rectangle([0, 0, CARD_W - 1, CARD_H - 1], radius=CARD_RAD, fill=255)
    out = Image.new("RGBA", (CARD_W, CARD_H), (0, 0, 0, 0))
    out.paste(card_im.convert("RGBA"), (0, 0), mask)
    return out


def draw_shoe(d: ImageDraw.ImageDraw, cx: int, cy: int, ang_deg: float = 0.0) -> None:
    """Draw a white-filled ink-outlined oval foot matching Bill's stickman shoes."""
    sw, sh = 38, 15
    tmp = Image.new("RGBA", (sw + 12, sh + 12), (0, 0, 0, 0))
    td = ImageDraw.Draw(tmp)
    td.ellipse([6, 6, 6 + sw, 6 + sh], fill=(255, 255, 255, 255), outline=INK, width=4)
    rot = tmp.rotate(-ang_deg, resample=Image.Resampling.BICUBIC, expand=True)
    return rot


def draw_limbs_and_base(canvas: Image.Image, card: Image.Image, pose: str) -> None:
    d = ImageDraw.Draw(canvas)
    cx = W_SPRITE // 2  # 220
    card_bot = CARD_Y0 + CARD_H  # 484
    hip_y = card_bot - 2
    foot_y = 678
    lw = 5

    # Legs (drawn behind card bottom border so outline covers seam crisply)
    if pose == "shock":
        lx, rx = cx - 58, cx + 58
        d.line([(cx - 42, hip_y), (lx, foot_y)], fill=INK, width=lw)
        d.line([(cx + 42, hip_y), (rx, foot_y)], fill=INK, width=lw)
    else:
        lx, rx = cx - 44, cx + 44
        d.line([(cx - 38, hip_y), (lx, foot_y)], fill=INK, width=lw)
        d.line([(cx + 38, hip_y), (rx, foot_y)], fill=INK, width=lw)

    for fx, ang in [(lx - 8, -8.0), (rx + 8, 10.0)]:
        shoe = draw_shoe(d, fx, foot_y, ang)
        canvas.alpha_composite(shoe, (int(fx - shoe.width // 2), int(foot_y - shoe.height // 2)))

    # Card photo body + crisp #111111 hand-drawn outline (~5.5 px -> width=6)
    canvas.alpha_composite(card, (CARD_X0, CARD_Y0))
    d = ImageDraw.Draw(canvas)
    d.rounded_rectangle([CARD_X0, CARD_Y0, CARD_X0 + CARD_W - 1, CARD_Y0 + CARD_H - 1], radius=CARD_RAD, outline=INK, width=6)

    # Stick arms + crisp oval hands matching Bill's stroke weight (~4-5 px)
    sy = CARD_Y0 + int(CARD_H * 0.56)  # ~277
    left_edge = CARD_X0 + 2
    right_edge = CARD_X0 + CARD_W - 2

    def hand_oval(hx: int, hy: int, rx: int = 12, ry: int = 7) -> None:
        d.ellipse([hx - rx, hy - ry, hx + rx, hy + ry], fill=(255, 255, 255, 255), outline=INK, width=4)

    if pose == "neutral":
        # Left arm hand-on-hip, right arm casually angled out (clamped safely inside 440px width)
        d.line([(left_edge, sy), (left_edge - 42, sy + 54), (left_edge + 6, sy + 108)], fill=INK, width=lw, joint="curve")
        hand_oval(left_edge + 8, sy + 110)
        d.line([(right_edge, sy), (right_edge + 36, sy + 24), (right_edge + 50, sy - 10)], fill=INK, width=lw, joint="curve")
        hand_oval(right_edge + 50, sy - 18)
    elif pose == "glasses_slid":
        # Left hand on hip, right hand raised toward sunglasses edge
        d.line([(left_edge, sy), (left_edge - 40, sy + 52), (left_edge + 4, sy + 106)], fill=INK, width=lw, joint="curve")
        hand_oval(left_edge + 6, sy + 108)
        d.line([(right_edge, sy - 18), (right_edge + 56, sy - 42), (right_edge + 12, CARD_Y0 + 132)], fill=INK, width=lw, joint="curve")
        hand_oval(right_edge + 8, CARD_Y0 + 130, 11, 7)
    elif pose == "shock":
        # Both arms thrown up + short shock motion ticks
        d.line([(left_edge, sy - 10), (left_edge - 48, sy - 38), (left_edge - 44, sy - 108)], fill=INK, width=lw, joint="curve")
        hand_oval(left_edge - 44, sy - 116, 10, 9)
        d.line([(right_edge, sy - 10), (right_edge + 48, sy - 38), (right_edge + 44, sy - 108)], fill=INK, width=lw, joint="curve")
        hand_oval(right_edge + 44, sy - 116, 10, 9)
        for sx, hx in [(-1, left_edge - 44), (1, right_edge + 44)]:
            for dy in (-136, -124, -112):
                d.line([(hx + sx * 18, sy + dy), (hx + sx * 28, sy + dy - 4)], fill=INK, width=3)


def draw_sunglasses(d: ImageDraw.ImageDraw, cx: int, cy: int, tilt: float = 0.0) -> None:
    """Draw Creddy's dark #111111 shades centered at (cx, cy)."""
    # Bridge bar
    d.line([(cx - 72, cy - 10), (cx + 72, cy - 10)], fill=INK, width=7)
    for lx in (-38, 38):
        # Lens rounded trapezoid/pill
        box = [cx + lx - 30, cy - 12, cx + lx + 30, cy + 20]
        d.rounded_rectangle(box, radius=12, fill=INK)
        # Subtle gloss highlight tick in paper color
        d.line([(cx + lx - 16, cy - 3), (cx + lx - 4, cy - 6)], fill=PAPER, width=3)


def draw_face(canvas: Image.Image, pose: str) -> None:
    d = ImageDraw.Draw(canvas)
    cx = W_SPRITE // 2  # 220
    eye_y = CARD_Y0 + 106  # 120

    if pose == "neutral":
        # Raised eyebrow (right), relaxed brow (left), dark shades, cool smirk
        d.line([(cx - 56, eye_y - 34), (cx - 24, eye_y - 34)], fill=INK, width=6)
        d.line([(cx + 22, eye_y - 44), (cx + 56, eye_y - 30)], fill=INK, width=6)
        draw_sunglasses(d, cx, eye_y + 2)
        # Smirk curve
        pts = []
        for k in range(13):
            u = k / 12.0
            px = (cx - 12) + u * 36
            py = (eye_y + 34) + 8 * math.sin(u * math.pi * 0.72) - u * 8
            pts.append((px, py))
        d.line(pts, fill=INK, width=6, joint="curve")

    elif pose == "glasses_slid":
        # Expressive eyes peeking above lowered shades + knowing arched brow + sly grin
        for ex, px_off in [(-34, 4), (34, 4)]:
            d.ellipse([cx + ex - 16, eye_y - 22, cx + ex + 16, eye_y + 6], fill=PAPER, outline=INK, width=5)
            d.ellipse([cx + ex + px_off - 5, eye_y - 12, cx + ex + px_off + 5, eye_y - 2], fill=INK)
        # Brows
        d.line([(cx - 54, eye_y - 34), (cx - 18, eye_y - 42)], fill=INK, width=6)
        d.line([(cx + 18, eye_y - 46), (cx + 54, eye_y - 34)], fill=INK, width=6)
        # Slid sunglasses lower on nose bridge
        draw_sunglasses(d, cx, eye_y + 22)
        # Sly grin below glasses
        pts = []
        for k in range(13):
            u = k / 12.0
            px = (cx - 20) + u * 44
            py = (eye_y + 52) + 9 * math.sin(u * math.pi) - u * 4
            pts.append((px, py))
        d.line(pts, fill=INK, width=6, joint="curve")

    elif pose == "shock":
        # High arched surprised brows + wide open eyes + shades dropped down + open O mouth
        for ex in (-36, 36):
            d.ellipse([cx + ex - 20, eye_y - 32, cx + ex + 20, eye_y + 6], fill=PAPER, outline=INK, width=5)
            d.ellipse([cx + ex - 5, eye_y - 18, cx + ex + 5, eye_y - 8], fill=INK)
            # High curved brow
            pts = []
            for k in range(9):
                u = k / 8.0
                px = cx + ex - 20 + u * 40
                py = (eye_y - 42) - 12 * math.sin(u * math.pi)
                pts.append((px, py))
            d.line(pts, fill=INK, width=6, joint="curve")
        # Open O mouth
        d.ellipse([cx - 18, eye_y + 24, cx + 18, eye_y + 66], fill=PAPER, outline=INK, width=6)
        # Shades slipped crooked near collar below mouth
        draw_sunglasses(d, cx + 4, eye_y + 92)


def main() -> int:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    card = extract_clean_card()
    for pose in ("neutral", "glasses_slid", "shock"):
        canvas = Image.new("RGBA", (W_SPRITE, H_SPRITE), (0, 0, 0, 0))
        draw_limbs_and_base(canvas, card, pose)
        draw_face(canvas, pose)
        out_path = OUT_DIR / f"{pose}.png"
        canvas.save(out_path, format="PNG")
        print(f"Built {out_path} ({canvas.size}, mode={canvas.mode}, bytes={out_path.stat().st_size})")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
