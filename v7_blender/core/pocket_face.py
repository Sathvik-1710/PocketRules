"""PocketRules v7_blender character head & face renderer ported from v6_studio/code/src/engine/chars/charparts.ts.

Preserves exact charparts.ts visual rules in rig head-unit coordinates (R = 1.0, origin at head centre, y-down):
  - Pure #fdf9f6 warm-white superellipse (sq=2.1, h:w ~0.977) with clean #2b2920 ink outline (~2.8% HW)
  - Zero lopsided HEAD_WOB distortion and zero baked brown crescent shadow (3D lights shade the card)
  - Optional flush tint presets: purple (#b96ad9), red (#e85a50), blush (#f7b8b4), pale (#dce8f6), sick (#c8dfb8)
  - 10 eye states (lid, dot, wide, half, tired, happy, closed, blink, wink, squeeze) + gaze look
  - 6 tapered wedge brow states (flat, up, high, worried, angry, smirk)
  - Compact rest mouths (10-15% HW asymmetric line/smile/smirk/frown/wavy/o/pant), peak-only teeth, clean visemes (M/A/E/O)
  - 16 EXPR presets + optional glasses, mustache (cleanly above mouth), and sweat teardrop
"""
from __future__ import annotations

import math
from typing import Any, Dict, List, Optional, Sequence, Tuple
import numpy as np
from PIL import Image, ImageDraw
from scipy import ndimage as nd

INK = "#2b2920"
FACE = "#fdf9f6"
FACE_FLUSH: Dict[str, str] = {
    "purple": "#b96ad9",
    "red": "#e85a50",
    "blush": "#f7b8b4",
    "pale": "#dce8f6",
    "sick": "#c8dfb8",
}

MOUTH_FILL = "#6a1e2a"
TONGUE_FILL = "#e8737a"
SWEAT_FILL = "#9fd8f0"

# Proportions in head units (RX = 1.0, total head width HW = 2.0): derived from charparts.ts / SK.RX=0.258
EX_HALF = 0.291          # 0.075 / 0.258 -> ~29% HW between eyes
EYE_Y = 0.015            # eye vertical center
BROW_Y = -0.275          # generous breathing room cleanly above eyes
MOUTH_Y = 0.425          # mouth vertical center
MUSTACHE_Y = MOUTH_Y - 0.165  # cleanly above upper lip

EXPR: Dict[str, Dict[str, str]] = {
    "neutral":   {"e": "lid",     "b": "flat",    "m": "line"},
    "happy":     {"e": "happy",   "b": "up",      "m": "smile"},
    "fake":      {"e": "wide",    "b": "high",    "m": "teeth"},
    "sad":       {"e": "dot",     "b": "worried", "m": "frown"},
    "smirk":     {"e": "half",    "b": "smirk",   "m": "smirk"},
    "worried":   {"e": "wide",    "b": "worried", "m": "wavy"},
    "surprised": {"e": "wide",    "b": "high",    "m": "o"},
    "closed":    {"e": "closed",  "b": "flat",    "m": "smile"},
    "wink":      {"e": "wink",    "b": "smirk",   "m": "smirk"},
    "angry":     {"e": "lid",     "b": "angry",   "m": "frown"},
    "smug":      {"e": "half",    "b": "smirk",   "m": "smile"},
    "tired":     {"e": "tired",   "b": "worried", "m": "pant"},
    "proud":     {"e": "lid",     "b": "up",      "m": "smirk"},
    "rage":      {"e": "squeeze", "b": "angry",   "m": "grit"},
    "grin":      {"e": "wide",    "b": "up",      "m": "grin"},
    "shock":     {"e": "wide",    "b": "high",    "m": "teeth"},
}

PEAK_MOUTHS = ("grin", "teeth", "grit")


def _rgba(c: Any, alpha: int = 255) -> Tuple[int, int, int, int]:
    if isinstance(c, (tuple, list)):
        if len(c) == 4:
            return tuple(int(v) for v in c)
        return (int(c[0]), int(c[1]), int(c[2]), int(alpha))
    s = str(c).lstrip("#")
    if len(s) == 3:
        s = "".join(ch * 2 for ch in s)
    return (int(s[0:2], 16), int(s[2:4], 16), int(s[4:6], 16), int(alpha))


def normal_map(alpha: np.ndarray, path: str, rad: float, depth: float = 1.0) -> None:
    """Smooth tangent-space OpenGL normal map derived from blurred silhouette alpha."""
    m = (alpha > 0.5).astype(float)
    sig = max(1.0, rad * 0.5)
    h = nd.gaussian_filter(m, sig) * (3.0 * sig * depth)
    gy, gx = np.gradient(h)
    n = np.dstack([-gx, gy, np.ones_like(h)])
    n /= np.linalg.norm(n, axis=2, keepdims=True) + 1e-9
    rgb = ((n * 0.5 + 0.5) * 255.0).clip(0, 255).astype(np.uint8)
    Image.fromarray(rgb, "RGB").save(path)


def head_points(rx: float = 1.0, ry: float = 0.977, sq: float = 2.1, n_pts: int = 96,
                jaw: float = 0.04, skew: float = 0.0) -> List[Tuple[float, float]]:
    """Clean superellipse head silhouette matching charparts.ts headPts (no lopsided wobble)."""
    out: List[Tuple[float, float]] = []
    for i in range(n_pts):
        a = (i / n_pts) * math.tau
        c, s = math.cos(a), math.sin(a)
        x = math.copysign(abs(c) ** (2.0 / sq), c)
        y = math.copysign(abs(s) ** (2.0 / sq), s)
        x *= rx * (1.0 + jaw * y)
        y *= ry
        x += skew * rx * (y / max(1e-6, ry))
        out.append((x, y))
    return out


class _SSDraw:
    """4x supersampled Pillow drawing helper operating in head units centered at (ox, oy)."""

    def __init__(self, width: int, height: int, ox: float, oy: float, r_px: float, ss: int = 4):
        self.w = int(round(width))
        self.h = int(round(height))
        self.ss = int(ss)
        self.ox = float(ox) * self.ss
        self.oy = float(oy) * self.ss
        self.R = float(r_px) * self.ss
        self.img = Image.new("RGBA", (self.w * self.ss, self.h * self.ss), (0, 0, 0, 0))
        self.d = ImageDraw.Draw(self.img, "RGBA")

    def px(self, x: float, y: float) -> Tuple[float, float]:
        return (self.ox + x * self.R, self.oy + y * self.R)

    def pts_px(self, pts: Sequence[Tuple[float, float]]) -> List[Tuple[float, float]]:
        return [self.px(x, y) for x, y in pts]

    def width_px(self, w_hu: float) -> int:
        return max(1, int(round(w_hu * self.R)))

    def fill_poly(self, pts: Sequence[Tuple[float, float]], col: Any, alpha: int = 255) -> None:
        self.d.polygon(self.pts_px(pts), fill=_rgba(col, alpha))

    def stroke_poly(self, pts: Sequence[Tuple[float, float]], lw_hu: float, col: Any = INK,
                    closed: bool = True, alpha: int = 255) -> None:
        p = self.pts_px(pts)
        if closed and p:
            p = p + [p[0]]
        if len(p) >= 2:
            self.d.line(p, fill=_rgba(col, alpha), width=self.width_px(lw_hu), joint="curve")

    def ellipse(self, cx: float, cy: float, rx: float, ry: float, fill: Any = None,
                outline: Any = None, lw_hu: float = 0.035, alpha: int = 255) -> None:
        x0, y0 = self.px(cx - rx, cy - ry)
        x1, y1 = self.px(cx + rx, cy + ry)
        kw: Dict[str, Any] = {}
        if fill is not None:
            kw["fill"] = _rgba(fill, alpha)
        if outline is not None:
            kw["outline"] = _rgba(outline, alpha)
            kw["width"] = self.width_px(lw_hu)
        self.d.ellipse([x0, y0, x1, y1], **kw)

    def qbez(self, p0: Tuple[float, float], c: Tuple[float, float], p1: Tuple[float, float],
             n: int = 20) -> List[Tuple[float, float]]:
        pts = []
        for i in range(n + 1):
            t = i / n
            a, b, d_ = (1.0 - t) ** 2, 2.0 * t * (1.0 - t), t ** 2
            pts.append((a * p0[0] + b * c[0] + d_ * p1[0], a * p0[1] + b * c[1] + d_ * p1[1]))
        return pts

    def brush(self, p0: Tuple[float, float], c: Tuple[float, float], p1: Tuple[float, float],
              w0: float, wm: float, w1: float, col: Any = INK, steps: int = 18) -> None:
        """Tapered quadratic brush stroke matching charparts.ts brush()."""
        left: List[Tuple[float, float]] = []
        right: List[Tuple[float, float]] = []
        for i in range(steps + 1):
            t = i / steps
            a, b, d_ = (1.0 - t) ** 2, 2.0 * t * (1.0 - t), t ** 2
            x = a * p0[0] + b * c[0] + d_ * p1[0]
            y = a * p0[1] + b * c[1] + d_ * p1[1]
            tx = 2.0 * (1.0 - t) * (c[0] - p0[0]) + 2.0 * t * (p1[0] - c[0])
            ty = 2.0 * (1.0 - t) * (c[1] - p0[1]) + 2.0 * t * (p1[1] - c[1])
            norm = math.hypot(tx, ty) or 1.0
            tp = (t / 0.42) * 0.5 if t < 0.42 else 0.5 + ((t - 0.42) / 0.58) * 0.5
            w = (w0 + (wm - w0) * math.sin(math.pi * tp) if tp < 0.5 else w1 + (wm - w1) * math.sin(math.pi * tp)) * 0.5
            nx, ny = -ty / norm, tx / norm
            left.append((x + nx * w, y + ny * w))
            right.append((x - nx * w, y - ny * w))
        self.fill_poly(left + list(reversed(right)), col)
        if w0 > 0.012:
            self.ellipse(p0[0], p0[1], w0 * 0.5, w0 * 0.5, fill=col)
        if w1 > 0.012:
            self.ellipse(p1[0], p1[1], w1 * 0.5, w1 * 0.5, fill=col)

    def out(self) -> Image.Image:
        return self.img.resize((self.w, self.h), Image.Resampling.LANCZOS)


def _draw_head_base(ss: _SSDraw, head_fill: str, sp: Optional[Dict[str, Any]] = None) -> List[Tuple[float, float]]:
    sp = sp or {}
    pts = head_points(rx=1.0, ry=0.977, sq=2.1, jaw=float(sp.get("jaw", 0.04)))
    # Subtle screen lower-right heavy outline drop matching charparts.ts (~2.8% HW base -> slightly thicker below/right)
    ang = math.radians(55.0)
    dx, dy = math.cos(ang) * 0.012, math.sin(ang) * 0.012
    ss.fill_poly([(x + dx, y + dy) for x, y in pts], INK)
    ss.stroke_poly([(x + dx, y + dy) for x, y in pts], 0.062, INK, closed=True)
    ss.fill_poly(pts, head_fill)
    ss.stroke_poly(pts, 0.056, INK, closed=True)
    return pts


def _poly_list(raw: Any) -> List[List[Tuple[float, float]]]:
    """Normalize either [(x, y), ...] or [[(x, y), ...], ...] into a list of point lists."""
    if not raw:
        return []
    first = raw[0]
    if isinstance(first, (list, tuple)) and first and isinstance(first[0], (list, tuple)):
        return [list(p) for p in raw if len(p) >= 3]
    return [list(raw)] if len(raw) >= 3 else []


def _draw_hair_clipped(ss: _SSDraw, head_pts: Sequence[Tuple[float, float]], hair_pts: Sequence[Any],
                       hair_col: str) -> None:
    """Clip hair_front (single or multi-polygon) inside head silhouette and stroke hairline."""
    polys = _poly_list(hair_pts)
    if not polys:
        return
    mask = Image.new("L", (ss.w * ss.ss, ss.h * ss.ss), 0)
    ImageDraw.Draw(mask).polygon(ss.pts_px(head_pts), fill=255)
    hair_layer = Image.new("RGBA", (ss.w * ss.ss, ss.h * ss.ss), (0, 0, 0, 0))
    hd = ImageDraw.Draw(hair_layer, "RGBA")
    for poly in polys:
        hp_px = ss.pts_px(poly)
        hd.polygon(hp_px, fill=_rgba(hair_col))
        hd.line(hp_px + [hp_px[0]], fill=_rgba(INK), width=ss.width_px(0.036), joint="curve")
    clipped = Image.new("RGBA", hair_layer.size, (0, 0, 0, 0))
    clipped.paste(hair_layer, (0, 0), mask)
    ss.img.alpha_composite(clipped)
    ss.d = ImageDraw.Draw(ss.img, "RGBA")
    # Crisp outer head outline on top of hair seam
    ss.stroke_poly(head_pts, 0.056, INK, closed=True)


def _draw_eyes(ss: _SSDraw, eye_k: str, look: float = 0.0, eye_dx: float = 0.0) -> None:
    q = max(-2.0, min(2.0, float(look)))
    px = q * 0.038
    for s in (-1, 1):
        cx = s * EX_HALF + eye_dx
        cy = EYE_Y
        kk = ("happy" if s > 0 else "dot") if eye_k == "wink" else eye_k
        if kk == "dot":
            ss.ellipse(cx + px * 0.55, cy, 0.078, 0.112, fill=INK)
            ss.ellipse(cx + px * 0.55 - 0.023, cy - 0.039, 0.023, 0.023, fill="#ffffff")
        elif kk == "wide":
            ss.ellipse(cx, cy, 0.138, 0.152, fill="#ffffff", outline=INK, lw_hu=0.034)
            ss.ellipse(cx + px, cy + 0.014, 0.058, 0.058, fill=INK)
            ss.ellipse(cx + px - 0.016, cy - 0.005, 0.018, 0.018, fill="#ffffff")
        elif kk == "lid":
            # Deadpan tall black oval, upper third trimmed by slanted lid bar tilted toward nose
            lv = -0.024
            pts = []
            for a in np.linspace(0.0, math.tau, 48, endpoint=False):
                ux, vy = 0.084 * math.cos(a), 0.120 * math.sin(a) + 0.015
                if vy >= lv + (ux * (-s * 0.04)):
                    pts.append((cx + ux + px * 0.35, cy + vy))
            if len(pts) >= 3:
                ss.fill_poly(pts, INK)
            ss.brush(
                (cx - s * 0.124 + px * 0.35, cy - 0.032),
                (cx + px * 0.35, cy - 0.029),
                (cx + s * 0.124 + px * 0.35, cy - 0.020),
                0.038, 0.041, 0.018, INK,
            )
        elif kk == "happy":
            ss.brush((cx - 0.104, cy + 0.030), (cx, cy - 0.124), (cx + 0.104, cy + 0.030), 0.018, 0.054, 0.018, INK)
        elif kk == "closed":
            ss.brush((cx - 0.090, cy - 0.012), (cx, cy + 0.108), (cx + 0.090, cy - 0.012), 0.018, 0.048, 0.018, INK)
        elif kk == "blink":
            pts = ss.qbez((cx - 0.088, cy + 0.015), (cx, cy + 0.042), (cx + 0.088, cy + 0.015), 14)
            ss.stroke_poly(pts, 0.042, INK, closed=False)
        elif kk in ("half", "tired"):
            pts = [(cx + 0.082 * math.cos(a) + px * 0.35, cy + 0.106 * math.sin(a)) for a in np.linspace(0.0, math.pi, 24)]
            ss.fill_poly(pts, INK)
            ss.stroke_poly([(cx - 0.120, cy - 0.004), (cx + 0.120, cy - 0.004)], 0.039, INK, closed=False)
            if kk == "tired":
                arc_pts = [(cx + 0.104 * math.cos(a), cy + 0.048 + 0.076 * math.sin(a)) for a in np.linspace(0.2 * math.pi, 0.8 * math.pi, 16)]
                ss.stroke_poly(arc_pts, 0.018, INK, closed=False, alpha=165)
        elif kk == "squeeze":
            mid, tip = cx - s * 0.088, cx + s * 0.096
            ss.stroke_poly([(tip, cy - 0.088), (mid, cy), (tip, cy + 0.088)], 0.044, INK, closed=False)


def _draw_brows(ss: _SSDraw, brow_k: str, brow_offset: float = 0.0, eye_dx: float = 0.0) -> None:
    by = BROW_Y - float(brow_offset) * 0.12
    w0, wm, w1 = 0.081, 0.075, 0.031
    for s in (-1, 1):
        i_x = s * 0.085 + eye_dx
        o_x = s * 0.519 + eye_dx
        mx = (i_x + o_x) * 0.5
        def B(y0: float, cy: float, y1: float, bw0: float = w0) -> None:
            ss.brush((i_x, by + y0), (mx, by + cy), (o_x, by + y1), bw0, wm, w1, INK)
        if brow_k == "flat":
            B(0.039, -0.015, -0.015)
        elif brow_k == "up":
            B(0.008, -0.101, -0.008)
        elif brow_k == "high":
            B(-0.062, -0.170, -0.070)
        elif brow_k == "worried":
            B(-0.093, -0.031, 0.046)
        elif brow_k == "angry":
            B(0.085, 0.008, -0.054, 0.108)
        elif brow_k == "smirk":
            if s > 0:
                B(-0.046, -0.163, -0.054)
            else:
                B(0.046, 0.031, 0.015)


def _draw_open_d(ss: _SSDraw, mx: float, my: float, hw: float, h: float, show_teeth: bool = False) -> None:
    top = ss.qbez((mx - hw, my - 0.046), (mx, my - 0.085), (mx + hw, my - 0.046), 14)
    bot_r = ss.qbez((mx + hw, my - 0.046), (mx + hw * 0.95, my + h), (mx, my + h), 14)
    bot_l = ss.qbez((mx, my + h), (mx - hw * 0.95, my + h), (mx - hw, my - 0.046), 14)
    pts = top + bot_r[1:] + bot_l[1:-1]
    # Clipped interior (tongue + optional top teeth bar)
    mask = Image.new("L", (ss.w * ss.ss, ss.h * ss.ss), 0)
    ImageDraw.Draw(mask).polygon(ss.pts_px(pts), fill=255)
    interior = Image.new("RGBA", mask.size, (0, 0, 0, 0))
    idraw = ImageDraw.Draw(interior)
    idraw.polygon(ss.pts_px(pts), fill=_rgba(MOUTH_FILL))
    tx0, ty0 = ss.px(mx - hw * 0.65, my + h * 0.50)
    tx1, ty1 = ss.px(mx + hw * 0.65, my + h * 1.50)
    idraw.ellipse([tx0, ty0, tx1, ty1], fill=_rgba(TONGUE_FILL))
    if show_teeth:
        rx0, ry0 = ss.px(mx - hw, my - 0.116)
        rx1, ry1 = ss.px(mx + hw, my - 0.015)
        idraw.rectangle([rx0, ry0, rx1, ry1], fill=_rgba("#ffffff"))
    clipped = Image.new("RGBA", mask.size, (0, 0, 0, 0))
    clipped.paste(interior, (0, 0), mask)
    ss.img.alpha_composite(clipped)
    ss.d = ImageDraw.Draw(ss.img, "RGBA")
    ss.stroke_poly(pts, 0.037, INK, closed=True)


def _draw_teeth_box(ss: _SSDraw, mx: float, my: float, hw: float, h: float, gap: float) -> None:
    pts = []
    rx, ry = hw, h * 0.5
    for i in range(40):
        a = (i / 40.0) * math.tau
        c, s = math.cos(a), math.sin(a)
        pts.append((mx + math.copysign(abs(c) ** 0.35, c) * rx, my + math.copysign(abs(s) ** 0.35, s) * ry))
    ss.fill_poly(pts, MOUTH_FILL if gap > 0 else "#ffffff")
    mask = Image.new("L", (ss.w * ss.ss, ss.h * ss.ss), 0)
    ImageDraw.Draw(mask).polygon(ss.pts_px(pts), fill=255)
    inner = Image.new("RGBA", mask.size, (0, 0, 0, 0))
    idraw = ImageDraw.Draw(inner)
    if gap > 0:
        r1 = ss.px(mx - hw, my - ry) + ss.px(mx + hw, my - gap * 0.5)
        r2 = ss.px(mx - hw, my + gap * 0.5) + ss.px(mx + hw, my + ry)
        idraw.rectangle(list(r1), fill=_rgba("#ffffff"))
        idraw.rectangle(list(r2), fill=_rgba("#ffffff"))
    else:
        r0 = ss.px(mx - hw, my - ry) + ss.px(mx + hw, my + ry)
        idraw.rectangle(list(r0), fill=_rgba("#ffffff"))
    n_div = max(2, int(round(hw / 0.074)))
    lw_t = ss.width_px(0.019)
    for i in range(-n_div + 1, n_div):
        vx = mx + i * (hw / n_div)
        idraw.line([ss.px(vx, my - ry), ss.px(vx, my + ry)], fill=_rgba(INK), width=lw_t)
    if gap > 0:
        idraw.line([ss.px(mx - hw, my - gap * 0.5), ss.px(mx + hw, my - gap * 0.5)], fill=_rgba(INK), width=lw_t)
        idraw.line([ss.px(mx - hw, my + gap * 0.5), ss.px(mx + hw, my + gap * 0.5)], fill=_rgba(INK), width=lw_t)
    else:
        idraw.line([ss.px(mx - hw, my), ss.px(mx + hw, my)], fill=_rgba(INK), width=lw_t)
    clipped = Image.new("RGBA", mask.size, (0, 0, 0, 0))
    clipped.paste(inner, (0, 0), mask)
    ss.img.alpha_composite(clipped)
    ss.d = ImageDraw.Draw(ss.img, "RGBA")
    ss.stroke_poly(pts, 0.037, INK, closed=True)


def _draw_mouth(ss: _SSDraw, mouth_k: str, vis: str = "M", eye_dx: float = 0.0) -> None:
    mx, my = 0.02 + eye_dx, MOUTH_Y
    vis = (vis or "M").upper()
    if mouth_k in ("teeth", "grit"):
        hw = 0.232 if mouth_k == "teeth" else 0.186
        h_map = {"A": 0.232, "O": 0.213, "E": 0.163, "M": 0.163}
        g_map = {"A": 0.085, "O": 0.062, "E": 0.031, "M": 0.0}
        _draw_teeth_box(ss, mx, my, hw, h_map.get(vis, 0.163), g_map.get(vis, 0.0))
        if mouth_k == "teeth":
            for sd in (-1, 1):
                pts = ss.qbez((mx + sd * (hw + 0.046), my - 0.062), (mx + sd * (hw + 0.015), my - 0.015), (mx + sd * hw, my), 8)
                ss.stroke_poly(pts, 0.027, INK, closed=False)
        return

    if vis != "M":
        # Talking shapes stay compact (~14-22% HW); NO forced tooth grid unless explicitly grin
        is_grin = mouth_k == "grin"
        if vis == "A":
            _draw_open_d(ss, mx, my, 0.225 if is_grin else 0.140, 0.252 if is_grin else 0.174, show_teeth=is_grin)
        elif vis == "E":
            _draw_open_d(ss, mx, my, 0.232 if is_grin else 0.147, 0.101, show_teeth=is_grin)
        else:  # 'O'
            ss.ellipse(mx + 0.012, my + 0.039, 0.074, 0.097, fill=MOUTH_FILL, outline=INK, lw_hu=0.037)
        return

    # Rest mouths (compact 10-15% HW and asymmetric)
    if mouth_k == "line":
        ss.brush((mx - 0.093, my + 0.019), (mx + 0.015, my + 0.031), (mx + 0.116, my - 0.019), 0.016, 0.041, 0.019, INK)
    elif mouth_k == "smile":
        ss.brush((mx - 0.116, my - 0.008), (mx, my + 0.093), (mx + 0.140, my - 0.062), 0.016, 0.045, 0.019, INK)
    elif mouth_k == "grin":
        _draw_open_d(ss, mx, my, 0.225, 0.252, show_teeth=True)
    elif mouth_k == "frown":
        ss.brush((mx - 0.116, my + 0.039), (mx - 0.015, my - 0.046), (mx + 0.108, my + 0.070), 0.019, 0.043, 0.016, INK)
    elif mouth_k == "smirk":
        ss.brush((mx - 0.101, my + 0.031), (mx + 0.031, my + 0.054), (mx + 0.140, my - 0.046), 0.016, 0.041, 0.023, INK)
        tick = ss.qbez((mx + 0.124, my - 0.078), (mx + 0.167, my - 0.043), (mx + 0.147, my - 0.012), 8)
        ss.stroke_poly(tick, 0.021, INK, closed=False)
    elif mouth_k == "o":
        ss.ellipse(mx + 0.015, my + 0.031, 0.062, 0.081, fill=MOUTH_FILL, outline=INK, lw_hu=0.037)
    elif mouth_k == "wavy":
        pts = [(mx - 0.116, my + 0.023)]
        for i in range(1, 6):
            pts.append((mx - 0.116 + i * 0.048, my + (-0.019 if i % 2 else 0.019) - i * 0.006))
        ss.stroke_poly(pts, 0.036, INK, closed=False)
    elif mouth_k == "pant":
        pts_outer = [(mx + 0.116 * math.cos(a), my + 0.046 + 0.101 * math.sin(a)) for a in np.linspace(0, math.tau, 32, endpoint=False)]
        mask = Image.new("L", (ss.w * ss.ss, ss.h * ss.ss), 0)
        ImageDraw.Draw(mask).polygon(ss.pts_px(pts_outer), fill=255)
        inn = Image.new("RGBA", mask.size, (0, 0, 0, 0))
        idraw = ImageDraw.Draw(inn)
        idraw.polygon(ss.pts_px(pts_outer), fill=_rgba(MOUTH_FILL))
        tx0, ty0 = ss.px(mx - 0.078, my + 0.078)
        tx1, ty1 = ss.px(mx + 0.078, my + 0.186)
        idraw.ellipse([tx0, ty0, tx1, ty1], fill=_rgba(TONGUE_FILL))
        clipped = Image.new("RGBA", mask.size, (0, 0, 0, 0))
        clipped.paste(inn, (0, 0), mask)
        ss.img.alpha_composite(clipped)
        ss.d = ImageDraw.Draw(ss.img, "RGBA")
        ss.stroke_poly(pts_outer, 0.037, INK, closed=True)


def _draw_accessories(ss: _SSDraw, sp: Dict[str, Any], fp: Dict[str, Any], eye_dx: float = 0.0) -> None:
    if sp.get("blush") or fp.get("blush"):
        for s in (-1, 1):
            ss.ellipse(s * 0.496 + eye_dx, 0.225, 0.116, 0.070, fill="#e86e64", alpha=38)

    if sp.get("mustache") or sp.get("moustache"):
        hcol = sp.get("hair", "#2a1f1a")
        if hcol.lower() == "#dedbe4":
            hcol = "#bfbac6"
        # Positioned strictly at MUSTACHE_Y (~mouth - 0.165) so it never overlaps open mouths
        y0 = MUSTACHE_Y
        pts = [
            (eye_dx, y0),
            (eye_dx - 0.08, y0 - 0.055), (eye_dx - 0.25, y0 - 0.055), (eye_dx - 0.27, y0 + 0.075),
            (eye_dx - 0.135, y0 + 0.065), (eye_dx, y0 + 0.095),
            (eye_dx + 0.135, y0 + 0.065), (eye_dx + 0.27, y0 + 0.075),
            (eye_dx + 0.25, y0 - 0.055), (eye_dx + 0.08, y0 - 0.055),
        ]
        ss.fill_poly(pts, hcol)
        ss.stroke_poly(pts, 0.027, INK, closed=True)

    # Glasses can come from per-frame face params (`fp["glasses"]`) OR character spec (`sp["glasses"]`)
    show_glasses = fp.get("glasses") if ("glasses" in fp and fp.get("glasses") is not None) else sp.get("glasses", False)
    if show_glasses:
        gy = EYE_Y - 0.004
        gr = 0.178
        for s in (-1, 1):
            ss.ellipse(s * EX_HALF + eye_dx, gy, gr, gr,
                       fill=None, outline=INK, lw_hu=0.030)
        bridge = ss.qbez((-EX_HALF + gr + eye_dx, gy - 0.012), (eye_dx, gy - 0.050),
                         (EX_HALF - gr + eye_dx, gy - 0.012), 10)
        ss.stroke_poly(bridge, 0.028, INK, closed=False)

    if float(fp.get("sweat", 0.0)) > 0.5:
        sx, sy = 0.88, -0.42
        drop = [(sx, sy - 0.03), (sx + 0.11, sy + 0.13), (sx + 0.07, sy + 0.21),
                (sx, sy + 0.25), (sx - 0.07, sy + 0.21), (sx - 0.11, sy + 0.13)]
        ss.fill_poly(drop, SWEAT_FILL)
        ss.stroke_poly(drop, 0.028, INK, closed=True)
        ss.ellipse(sx - 0.027, sy + 0.145, 0.020, 0.036, fill="#ffffff")


def resolve_expr(fp: Dict[str, Any]) -> Tuple[str, str, str]:
    """Resolve (eye_k, brow_k, mouth_k) cleanly from EXPR preset + optional direct overrides."""
    expr = str(fp.get("expr", "neutral") or "neutral")
    preset = EXPR.get(expr, EXPR["neutral"])
    eye_k = str(fp.get("eye_k") or preset["e"])
    brow_k = str(fp.get("brow_k") or preset["b"])
    mouth_k = str(fp.get("mouth_k") or preset["m"])

    # Backward-compatible numeric blink / brow overrides from toonrig
    eo = fp.get("eo")
    if eo is not None and float(eo) <= 0.15 and "eye_k" not in fp:
        arc = float(fp.get("arc", 0.0))
        eye_k = "happy" if arc > 0.2 else "blink"
    return eye_k, brow_k, mouth_k


def render_head(sp: Dict[str, Any], r_px: int, out_path: str, head_c: float = 4.0,
                nrm_path: Optional[str] = None, hair_back_pts: Optional[Sequence[Any]] = None,
                hair_front_pts: Optional[Sequence[Any]] = None) -> Image.Image:
    """Render static #fdf9f6 superellipse head card (+ optional hair + optional _n.png normal map)."""
    size = int(round(head_c * r_px))
    hk = float(sp.get("headk", 1.0))
    ss = _SSDraw(size, size, size / 2.0, size / 2.0, r_px * hk, ss=4)
    hb = hair_back_pts if hair_back_pts is not None else sp.get("hair_back")
    for poly in _poly_list(hb):
        ss.fill_poly(poly, sp.get("hair", "#3a2a22"))
        ss.stroke_poly(poly, 0.045, INK, closed=True)
    pts = _draw_head_base(ss, FACE, sp)
    hf = hair_front_pts if hair_front_pts is not None else sp.get("hair_front")
    if hf:
        _draw_hair_clipped(ss, pts, hf, sp.get("hair", "#3a2a22"))
    im = ss.out()
    im.save(out_path)
    if nrm_path:
        normal_map(np.asarray(im, float)[..., 3] / 255.0, nrm_path, rad=0.08 * r_px)
    return im


def render_face(sp: Dict[str, Any], r_px: int, fp: Dict[str, Any], out_path: str,
                head_c: float = 4.0) -> Image.Image:
    """Render dynamic transparent face card (or flushed head base + features when flush is active)."""
    size = int(round(head_c * r_px))
    hk = float(sp.get("headk", 1.0))
    ss = _SSDraw(size, size, size / 2.0, size / 2.0, r_px * hk, ss=4)

    flush_key = str(fp.get("flush", "") or "").strip().lower()
    if not flush_key and float(fp.get("red", 0.0)) > 0.3:
        flush_key = "red"
    if flush_key:
        fcol = FACE_FLUSH.get(flush_key, flush_key if flush_key.startswith("#") else FACE)
        pts = _draw_head_base(ss, fcol, sp)
        hf = sp.get("hair_front")
        if hf:
            _draw_hair_clipped(ss, pts, hf, sp.get("hair", "#3a2a22"))

    eye_k, brow_k, mouth_k = resolve_expr(fp)
    look = float(fp.get("look", 0.0))
    eye_dx = float(sp.get("eye_dx", 0.0))
    vis = str(fp.get("vis", "M") or "M").upper()
    brow_off = float(fp.get("brow_lift", 0.0))

    _draw_eyes(ss, eye_k, look=look, eye_dx=eye_dx)
    _draw_brows(ss, brow_k, brow_offset=brow_off, eye_dx=eye_dx)
    _draw_mouth(ss, mouth_k, vis=vis, eye_dx=eye_dx)
    _draw_accessories(ss, sp, fp, eye_dx=eye_dx)

    im = ss.out()
    im.save(out_path)
    return im
