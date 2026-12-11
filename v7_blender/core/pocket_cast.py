"""PocketRules v7_blender character cast, wardrobe, hair, hats, and body-proportion engine.

Reuses the Cartoon_Shorts_Kit vector painting primitives (`vec` + `rick10`) and
pairs directly with `core/pocket_face.py` + `core/toonparts.py` + `core/toonrig.py`:
  - Outfit styles: suit, jacket, casual_shirt, hoodie, dress, apron_worker,
    work_jacket, cardigan, overalls
  - Clean vector hair styles: short_part, slick_exec, grey_exec, bob, long_hair,
    ponytail, messy_kid, bald_sides, none
  - Hats: cap, beanie, flat, straw, cowboy, bowler, top, none
  - Proportions: man, woman, kid, heavy/boss (`scale`, `headk`, `bodyw`, `bodyh`)
  - 8 Starter Roles (`ROLES`) + `crowd_extra(seed, gender=...)`, `kit_extra(seed)`, `kit_trader(seed)`
"""
from __future__ import annotations

import math
import random
from typing import Any, Dict, List, Optional, Tuple


# ------------------------------------------------------------------ proportions & hair (pure Python, Blender-safe)
BASE_HEIGHT_M = 1.70

PROPORTIONS: Dict[str, Dict[str, float]] = {
    "man":   {"scale": 1.00, "headk": 1.00, "bodyw": 0.68, "bodyh": 2.05},
    "woman": {"scale": 0.95, "headk": 1.02, "bodyw": 0.62, "bodyh": 1.98},
    "kid":   {"scale": 0.70, "headk": 1.14, "bodyw": 0.58, "bodyh": 1.75},
    "heavy": {"scale": 1.06, "headk": 1.00, "bodyw": 0.90, "bodyh": 2.12},
    "boss":  {"scale": 1.06, "headk": 1.00, "bodyw": 0.90, "bodyh": 2.12},
}


def _arc_up(rx: float, ry: float, a0: float, a1: float, n: int = 24,
            cx: float = 0.0, cy: float = 0.0) -> List[Tuple[float, float]]:
    """Upper-hemisphere arc in y-down coordinates (y = cy - ry * sin(a) goes UP when sin(a) > 0)."""
    return [(cx + rx * math.cos(a0 + (a1 - a0) * i / n), cy - ry * math.sin(a0 + (a1 - a0) * i / n))
            for i in range(n + 1)]


def _smooth_curve(pts: List[Tuple[float, float]], subs: int = 6, closed: bool = False) -> List[Tuple[float, float]]:
    """Chaikin/Catmull-like quadratic smoothing for crisp hair silhouettes."""
    if len(pts) < 3:
        return list(pts)
    out: List[Tuple[float, float]] = []
    n = len(pts)
    for i in range(n if closed else n - 2):
        p0 = pts[i]
        p1 = pts[(i + 1) % n]
        p2 = pts[(i + 2) % n]
        m0 = ((p0[0] + p1[0]) * 0.5, (p0[1] + p1[1]) * 0.5)
        m1 = ((p1[0] + p2[0]) * 0.5, (p1[1] + p2[1]) * 0.5)
        if not closed and i == 0:
            out.append(p0)
        for s in range(subs):
            t = s / subs
            a, b, c = (1.0 - t) ** 2, 2.0 * t * (1.0 - t), t ** 2
            out.append((a * m0[0] + b * p1[0] + c * m1[0], a * m0[1] + b * p1[1] + c * m1[1]))
    if not closed:
        out.append(pts[-1])
    return out


def hair_points(style: str) -> Tuple[Optional[Any], Optional[Any]]:
    """Return `(hair_back, hair_front)` polygons in head units (`R=1`, y-down)."""
    s = (style or "none").lower()
    if s == "none":
        return None, None
    # Upper crown walking from right temple (a=0) over top (a=pi/2) to left temple (a=pi)
    crown_r_to_l = _arc_up(1.08, 0.96, -0.06, math.pi + 0.06, n=28, cy=-0.16)
    if s == "short_part":
        bangs = _smooth_curve([(-1.06, -0.34), (-0.68, -0.74), (-0.18, -0.58), (0.14, -0.76), (0.64, -0.58), (1.06, -0.36)], subs=5)
        return crown_r_to_l, bangs + crown_r_to_l
    if s == "slick_exec":
        crest = _arc_up(1.10, 1.04, -0.06, math.pi + 0.06, n=28, cy=-0.16)
        bangs = _smooth_curve([(-1.06, -0.32), (-0.62, -0.76), (0.04, -0.60), (0.62, -0.78), (1.06, -0.34)], subs=5)
        return crest, bangs + crest
    if s == "grey_exec":
        crest = _arc_up(1.09, 1.00, -0.05, math.pi + 0.05, n=28, cy=-0.16)
        bangs = _smooth_curve([(-1.06, -0.30), (-0.58, -0.74), (0.14, -0.58), (0.66, -0.76), (1.06, -0.28)], subs=5)
        return crest, bangs + crest
    if s == "bob":
        # Rounded crown + smooth chin-length curved lock wrapping cleanly behind cheeks
        crown_top = _arc_up(1.16, 1.06, math.pi + 0.04, -0.04, n=26, cy=-0.14)  # L -> R over top
        side_r = _smooth_curve([(1.16, -0.14), (1.24, 0.34), (1.10, 0.80), (0.62, 0.96)], subs=5)
        side_l = _smooth_curve([(-0.62, 0.96), (-1.10, 0.80), (-1.24, 0.34), (-1.16, -0.14)], subs=5)
        back = crown_top + side_r + side_l
        bangs = _smooth_curve([(-1.06, -0.26), (-0.64, -0.68), (-0.08, -0.52), (0.48, -0.74), (1.06, -0.30)], subs=5)
        return back, bangs + crown_r_to_l
    if s == "long_hair":
        crown_top = _arc_up(1.18, 1.08, math.pi + 0.04, -0.04, n=26, cy=-0.14)  # L -> R over top
        flow_r = _smooth_curve([(1.18, -0.14), (1.26, 0.42), (1.20, 0.98), (0.94, 1.32), (0.56, 0.94)], subs=5)
        flow_l = _smooth_curve([(-0.56, 0.94), (-0.94, 1.32), (-1.20, 0.98), (-1.26, 0.42), (-1.18, -0.14)], subs=5)
        back = crown_top + flow_r + [(0.0, 0.88)] + flow_l
        bangs = _smooth_curve([(-1.06, -0.22), (-0.56, -0.70), (-0.04, -0.54), (0.52, -0.74), (1.06, -0.26)], subs=5)
        return back, bangs + crown_r_to_l
    if s == "ponytail":
        crown = _arc_up(1.10, 1.02, math.pi + 0.05, -0.05, n=26, cy=-0.15)
        tail = _smooth_curve([
            (0.68, -0.66), (1.16, -0.72), (1.42, -0.24), (1.36, 0.46),
            (1.12, 0.86), (0.94, 0.40), (0.92, -0.16), (0.64, -0.46),
        ], subs=5, closed=True)
        bangs = _smooth_curve([(-1.06, -0.28), (-0.52, -0.72), (0.04, -0.56), (0.58, -0.72), (1.06, -0.28)], subs=5)
        return [crown, tail], bangs + crown_r_to_l
    if s == "messy_kid":
        back = _smooth_curve([
            (-1.12, -0.14), (-1.18, -0.64), (-0.82, -1.02), (-0.42, -0.96),
            (-0.14, -1.24), (0.20, -1.00), (0.62, -1.20), (0.96, -0.90), (1.16, -0.56), (1.12, -0.14),
        ], subs=4, closed=True)
        bangs = _smooth_curve([
            (-1.06, -0.34), (-0.70, -0.68), (-0.36, -0.44), (0.00, -0.72),
            (0.32, -0.44), (0.68, -0.68), (1.06, -0.34),
        ], subs=4)
        return back, bangs + crown_r_to_l
    if s == "bald_sides":
        left_tuft = [(-1.06, -0.35), (-0.84, -0.38), (-0.80, -0.02), (-1.04, 0.14)]
        right_tuft = [(1.06, -0.35), (0.84, -0.38), (0.80, -0.02), (1.04, 0.14)]
        return None, [left_tuft, right_tuft]
    return crown_r_to_l, None


def _make_spec(
    *,
    prop: str = "man",
    outfit: str = "casual_shirt",
    hair_style: str = "short_part",
    hair: str = "#221a18",
    hat: Optional[str] = None,
    hat_col: str = "#384868",
    glasses: bool = False,
    shirt: str = "#f4f2ec",
    coat: Optional[str] = None,
    tie: Optional[str] = None,
    bowtie: Optional[str] = None,
    vest: Optional[str] = None,
    dress_col: Optional[str] = None,
    polka: Optional[str] = None,
    apron_col: Optional[str] = None,
    belt_col: Optional[str] = None,
    plaid: Optional[str] = None,
    suspenders: Optional[str] = None,
    moustache: Optional[str] = None,
    beard: bool = False,
    seed: int = 1,
    **extra_kw: Any,
) -> Dict[str, Any]:
    pr = PROPORTIONS.get(prop, PROPORTIONS["man"])
    hb, hf = hair_points(hair_style)
    sp: Dict[str, Any] = dict(
        prop=prop,
        scale=pr["scale"],
        headk=pr["headk"],
        bodyw=pr["bodyw"],
        bodyh=pr["bodyh"],
        jaw=0.04,
        outfit=outfit,
        hair_style=hair_style,
        hair=hair,
        hair_back=hb,
        hair_front=hf,
        big_hair=hb is not None,
        hat=None if hat in (None, "", "none") else hat,
        hat_col=hat_col,
        glasses=glasses,
        shirt=shirt,
        coat=coat,
        tie=tie,
        bowtie=bowtie,
        vest=vest,
        dress_col=dress_col or shirt,
        polka=polka,
        apron_col=apron_col,
        belt_col=belt_col,
        plaid=plaid,
        suspenders=suspenders,
        moustache=moustache,
        beard=beard,
        base=extra_kw.pop("base", "#1c1a24"),
        seed=seed,
    )
    sp.update(extra_kw)
    return sp


ROLES: Dict[str, Dict[str, Any]] = {
    "everyday_man": _make_spec(
        prop="man", outfit="casual_shirt", hair_style="short_part", hair="#261d19",
        shirt="#4f8c66", belt=True, glasses=False, seed=101,
    ),
    "suit_exec": _make_spec(
        prop="man", outfit="suit", hair_style="slick_exec", hair="#1f181c",
        coat="#22366b", coat_kind="jacket", shirt="#fdf9f6", tie="#d98b26", glasses=False, seed=102,
    ),
    "woman_casual": _make_spec(
        prop="woman", outfit="dress", hair_style="bob", hair="#3b231b",
        dress_col="#237a78", polka="#f4eede", belt_col="#22242a", dress_flare=1.42,
        glasses=False, seed=103,
    ),
    "woman_exec": _make_spec(
        prop="woman", outfit="jacket", hair_style="long_hair", hair="#271918",
        coat="#7b2436", coat_kind="jacket", shirt="#fdf9f6",
        dress_flare=1.08, glasses=False, seed=104,
    ),
    "kid_boy": _make_spec(
        prop="kid", outfit="hoodie", hair_style="messy_kid", hair="#4b2e1b",
        hat="cap", hat_col="#d1493f", shirt="#d98526", belt_col="#f4f2ec",
        glasses=False, seed=105,
    ),
    "kid_girl": _make_spec(
        prop="kid", outfit="dress", hair_style="ponytail", hair="#3d2416",
        dress_col="#d65a7a", belt_col="#fdf9f6", polka=None, dress_flare=1.45,
        glasses=False, seed=106,
    ),
    "worker_tech": _make_spec(
        prop="man", outfit="work_jacket", hair_style="short_part", hair="#28201e",
        hat="beanie", hat_col="#3a4559", coat="#2d4c7a", shirt="#e8eef5",
        belt_col="#5c3820", glasses=False, seed=107,
    ),
    "senior_founder": _make_spec(
        prop="man", outfit="cardigan", hair_style="grey_exec", hair="#b8b5be",
        coat="#404654", shirt="#fdf9f6", tie="#8c2f39", glasses=True,
        moustache="trim", seed=108,
    ),
    "default": _make_spec(
        prop="man", outfit="casual_shirt", hair_style="short_part", hair="#221a18",
        shirt="#4f8c66", belt=True, glasses=False, seed=1,
    ),
}


def scale_of(role_or_spec: Any) -> float:
    sp = role_or_spec if isinstance(role_or_spec, dict) else spec_of(str(role_or_spec))
    return float(sp.get("scale", 1.0))


def role_height(role_or_spec: Any, base_h: float = BASE_HEIGHT_M) -> float:
    return round(float(base_h) * scale_of(role_or_spec), 4)


def crowd_extra(seed: int, gender: Optional[str] = None, age: Optional[str] = None) -> Dict[str, Any]:
    """Generate a varied modern Pocket Rules extra (man, woman, kid, worker, senior)."""
    r = random.Random(int(seed) * 197 + 19)
    if age == "kid":
        prop = "kid"
    elif gender == "woman":
        prop = "woman"
    elif gender == "man":
        prop = r.choice(["man", "man", "heavy"])
    else:
        prop = r.choice(["man", "woman", "woman", "kid", "heavy"])

    hair_cols = ["#1f181c", "#3b231b", "#6e4729", "#b56a2c", "#9fa3ad"]
    if prop == "kid":
        outfit = r.choice(["hoodie", "casual_shirt", "dress", "overalls"])
        hstyle = r.choice(["messy_kid", "ponytail", "bob"]) if outfit != "dress" else r.choice(["ponytail", "bob"])
        hat = r.choice([None, "cap", "beanie"])
        shirt = r.choice(["#e08238", "#3b7ec2", "#4aa370", "#d45379"])
        return _make_spec(
            prop="kid", outfit=outfit, hair_style=hstyle, hair=r.choice(hair_cols[:4]),
            hat=hat, hat_col=r.choice(["#c94038", "#2d609e", "#367350"]),
            shirt=shirt, dress_col=shirt, plaid=r.choice([None, "#f5e8d0"]),
            glasses=r.random() < 0.15, seed=seed,
        )
    if prop == "woman":
        outfit = r.choice(["dress", "jacket", "cardigan", "casual_shirt", "apron_worker"])
        hstyle = r.choice(["bob", "long_hair", "ponytail"])
        shirt = r.choice(["#fdf9f6", "#e6eef8", "#237a78", "#8f3458", "#c4623c"])
        return _make_spec(
            prop="woman", outfit=outfit, hair_style=hstyle, hair=r.choice(hair_cols),
            coat=r.choice(["#253759", "#6e2538", "#355e54"]), shirt=shirt,
            dress_col=r.choice(["#237a78", "#91384f", "#3e5fa3", "#c27036"]),
            polka="#f4eede" if (outfit == "dress" and r.random() < 0.5) else None,
            belt_col="#22242a", glasses=r.random() < 0.25, seed=seed,
        )
    outfit = r.choice(["casual_shirt", "suit", "jacket", "hoodie", "work_jacket", "apron_worker", "cardigan"])
    hstyle = r.choice(["short_part", "slick_exec", "grey_exec", "bald_sides"])
    hat = r.choice([None, None, "cap", "beanie", "flat"]) if outfit in ("casual_shirt", "hoodie", "work_jacket") else None
    return _make_spec(
        prop=prop, outfit=outfit, hair_style=hstyle, hair=r.choice(hair_cols),
        hat=hat, hat_col=r.choice(["#34435c", "#593b28", "#2b303a"]),
        coat=r.choice(["#22366b", "#2f4e78", "#424957", "#59362e"]),
        shirt=r.choice(["#fdf9f6", "#4f8c66", "#3e6b9c", "#b84a39", "#d6943a"]),
        tie=r.choice([None, "#d98b26", "#8c2f39", "#2a5d8a"]) if outfit in ("suit", "cardigan") else None,
        plaid=r.choice([None, "#efe4ce"]) if outfit == "casual_shirt" else None,
        glasses=r.random() < 0.3, seed=seed,
    )


def kit_extra(seed: int) -> Dict[str, Any]:
    """Wrapper matching the Cartoon_Shorts_Kit 1860s varied extra styles inside v7_blender."""
    r = random.Random(int(seed) * 101 + 7)
    hats = ["top", "bowler", "cap", "flat", "cowboy", "straw", None]
    coats = ["#3a3a4a", "#5a3a2a", "#2a4a5a", "#6a5a3a", "#4a2a3a"]
    has_coat = r.random() < 0.6
    return _make_spec(
        prop=r.choice(["man", "heavy"]),
        outfit="suit" if has_coat else "overalls",
        hair_style=r.choice(["short_part", "slick_exec", "bald_sides"]),
        hair=r.choice(["#2a2024", "#5a3a2a", "#8a8a8a", "#c8642a"]),
        hat=hats[seed % len(hats)],
        hat_col=r.choice(["#3a3040", "#5a4030", "#6a6a6a", "#8a6a3a"]),
        coat=coats[(seed * 3) % len(coats)] if has_coat else None,
        coat_kind="frock" if has_coat else None,
        shirt=r.choice(["#f4eee2", "#6a8ab0", "#b0864a", "#d8c8a8"]),
        suspenders=r.choice([None, "#3a2a1a", "#6a1a1a"]) if not has_coat else None,
        plaid=r.choice([None, "#f2dcc0"]) if not has_coat else None,
        bowtie=r.choice([None, "#101014", "#6a1a2a"]) if has_coat else None,
        belt=r.random() < 0.5,
        seed=seed,
    )


def kit_trader(seed: int) -> Dict[str, Any]:
    """Wrapper matching the Cartoon_Shorts_Kit 1980s trading-floor jacket styles."""
    r = random.Random(int(seed) * 131 + 11)
    jacket = r.random() < 0.72
    coat = r.choice(["#d8282a", "#1f8a3c", "#2a4ad0", "#e2ae1a", "#e8661c"]) if jacket else r.choice(["#2a3048", "#3a3a40"])
    return _make_spec(
        prop="man",
        outfit="jacket",
        hair_style=r.choice(["slick_exec", "short_part"]),
        hair=r.choice(["#2a2024", "#5a3a2a", "#8a6a4a", "#c8642a"]),
        coat=coat, coat_kind="jacket",
        shirt=r.choice(["#f6f6f2", "#dce8f4", "#f4e8d0"]),
        tie=r.choice(["#b01a2a", "#1a3a8a", "#d8a82a", "#2a6a4a"]),
        badge=r.choice(["#f2e8c8", "#f8d020", "#ffffff"]),
        seed=seed,
    )


def extra(seed: int) -> Dict[str, Any]:
    return crowd_extra(seed)


def trader(seed: int) -> Dict[str, Any]:
    return kit_trader(seed)


def spec_of(role: str) -> Dict[str, Any]:
    if role in ROLES:
        return ROLES[role]
    if role.startswith("extra_"):
        try:
            return crowd_extra(int(role.split("_", 1)[1]))
        except Exception:
            pass
    if role.startswith("trader_") or (role.startswith("t") and role[1:].isdigit()):
        idx = int(role.split("_", 1)[1]) if "_" in role else int(role[1:])
        return kit_trader(idx)
    if role.startswith("kit_") and role[4:].isdigit():
        return kit_extra(int(role[4:]))
    if role[1:].isdigit():
        return crowd_extra(int(role[1:]))
    return ROLES["default"]


# ------------------------------------------------------------------ painting engine (lazy-imports PIL/vec/rick10)
EXPR = {
    "smirk": dict(expr="smirk", vis="M"),
    "neutral": dict(expr="neutral", vis="M"),
}


def _mods():
    import numpy as np
    import vec
    from vec import INK, mix, smooth
    import rick10
    from rick10 import part, underrobe, bow, noodle, hand, foot, GOLD, GOLD_L, GOLD_D
    return np, vec, INK, mix, smooth, rick10, part, underrobe, bow, noodle, hand, foot, GOLD, GOLD_L, GOLD_D


def _hband(pn, bow, clip, x0, x1, ya, yb, fill, a=0.04, opacity=1.0):
    pn.blob(bow(x0, x1, ya, a) + bow(x0, x1, yb, a, seed=1.3)[::-1], fill, clip=clip, n=0, opacity=opacity)


def _dress_body(pn, vec_ink, mix, smooth, x0, x1, y0, y1, sp):
    """A-line flared skirt + fitted waist silhouette replacing rectangular underrobe for dresses."""
    w = x1 - x0
    h = y1 - y0
    cx = (x0 + x1) * 0.5
    flare = float(sp.get("dress_flare", 1.40))
    hw_top = w * 0.44
    hw_waist = w * 0.36
    hw_hem = w * 0.5 * flare
    yb = y1 + 0.24
    pts = [
        (cx, y0 - 0.02),
        (cx + hw_top, y0 + h * 0.05),
        (cx + hw_waist, y0 + h * 0.38),
        (cx + hw_hem * 0.85, y0 + h * 0.72),
        (cx + hw_hem, yb - 0.04),
        (cx, yb + 0.04),
        (cx - hw_hem, yb - 0.04),
        (cx - hw_hem * 0.85, y0 + h * 0.72),
        (cx - hw_waist, y0 + h * 0.38),
        (cx - hw_top, y0 + h * 0.05),
    ]
    cy_mid = (y0 + yb) * 0.5
    pn.blob([(cx + (x - cx) * 1.03 - 0.08, cy_mid + (y - cy_mid) * 1.03 + 0.03) for x, y in pts], vec_ink, n=40)
    col = sp.get("dress_col", "#237a78")
    m = pn.shape(pts, pn.grad(mix(col, "#ffffff", 0.08), mix(col, "#000000", 0.14), (cx, y0), (cx, yb)), lw=0.055, n=40)
    pn.body_outline = smooth(pn.P(pts), closed=True, n=40)
    return m, yb


def _paint_suit_or_jacket(pn, mb, sp, x0, x1, y0, y1, np, INK, mix, bow, GOLD_L, GOLD_D):
    col = sp.get("coat") or "#22366b"
    cx = (x0 + x1) * 0.5 + sp.get("open_dx", 0.06)
    pn.blob([(x0 - 0.3, y0 - 0.2), (x1 + 0.3, y0 - 0.2), (x1 + 0.3, y1 + 0.3), (x0 - 0.3, y1 + 0.3)],
            pn.grad(mix(col, "#ffffff", 0.12), mix(col, "#000000", 0.18), (0, y0), (0, y1)), clip=mb, n=0)
    vy = y0 + (0.68 if sp.get("deepv") else 0.54)
    inner = sp.get("shirt", "#fdf9f6")
    pn.blob([(cx - 0.30, y0 - 0.05), (cx + 0.30, y0 - 0.05), (cx + 0.04, vy), (cx, vy + 0.02), (cx - 0.04, vy)],
            pn.grad(inner, mix(inner, "#000000", 0.12), (0, y0), (0, vy)), clip=mb, n=0)
    if sp.get("tie"):
        t = sp["tie"]
        pn.shape([(cx - 0.06, y0 + 0.02), (cx + 0.07, y0 + 0.02), (cx + 0.04, y0 + 0.14), (cx - 0.04, y0 + 0.14)],
                 mix(t, "#000000", 0.14), lw=0.022, clip=mb, n=6)
        pn.shape([(cx - 0.04, y0 + 0.14), (cx + 0.04, y0 + 0.14), (cx + 0.09, vy + 0.24), (cx, vy + 0.35), (cx - 0.09, vy + 0.24)],
                 pn.grad(mix(t, "#ffffff", 0.12), mix(t, "#000000", 0.18), (0, y0), (0, vy + 0.36)), lw=0.022, clip=mb, n=6)
    for sd in (-1, 1):
        lap = [(cx + sd * 0.30, y0 - 0.05), (cx + sd * 0.05, vy + 0.04), (cx + sd * 0.07, vy + 0.11),
               (cx + sd * 0.40, y0 + 0.36), (cx + sd * 0.45, y0 + 0.05)]
        pn.shape(lap, mix(col, "#ffffff" if sd < 0 else "#000000", 0.10), lw=0.028, clip=mb, n=8)
    pn.line([(cx + 0.04, vy + 0.06), (cx + 0.05, (vy + y1) * 0.5), (cx + 0.03, y1 + 0.2)], 0.032, INK, clip=mb, opacity=0.85)
    if sp.get("badge"):
        bx_, by_ = cx - 0.34, y0 + 0.42
        pn.shape([(bx_ - 0.10, by_ - 0.06), (bx_ + 0.10, by_ - 0.07), (bx_ + 0.10, by_ + 0.06), (bx_ - 0.10, by_ + 0.07)],
                 sp["badge"], lw=0.022, clip=mb, n=0)
    for sd in (-1, 1):
        px = cx + sd * 0.48
        pn.line(bow(px - 0.16, px + 0.16, y1 - 0.72, 0.02), 0.024, INK, clip=mb, opacity=0.55)


def _paint_dress(pn, mb, sp, x0, x1, y0, yb, np, INK, mix, bow):
    cx = (x0 + x1) * 0.5
    col = sp.get("dress_col", "#237a78")
    # Scooped neckline + gentle collar accent
    pn.shape([(cx - 0.24, y0 - 0.04), (cx + 0.24, y0 - 0.04), (cx + 0.16, y0 + 0.18), (cx, y0 + 0.24), (cx - 0.16, y0 + 0.18)],
             "#fdf9f6", lw=0.026, clip=mb, n=10)
    if sp.get("polka"):
        pcol = sp["polka"]
        for row_i, yy in enumerate(np.arange(y0 + 0.34, yb - 0.12, 0.34)):
            off = 0.14 if row_i % 2 else 0.0
            for xx in np.arange(x0 - 0.45 + off, x1 + 0.50, 0.32):
                pn.ell(xx, yy, 0.046, 0.046, pcol, lw=0.0, clip=mb)
    # Slim waist sash belt
    bc = sp.get("belt_col") or mix(col, "#000000", 0.55)
    wy = y0 + (yb - y0) * 0.36
    _hband(pn, bow, mb, x0 - 0.4, x1 + 0.4, wy - 0.055, wy + 0.055, bc, a=0.04)


def _paint_casual_or_overalls(pn, mb, sp, x0, x1, y0, y1, np, INK, mix, bow, GOLD_L, GOLD_D):
    col = sp.get("shirt", "#4f8c66")
    cx = (x0 + x1) * 0.5 + 0.03
    pn.blob([(x0 - 0.3, y0 - 0.2), (x1 + 0.3, y0 - 0.2), (x1 + 0.3, y1 + 0.3), (x0 - 0.3, y1 + 0.3)],
            pn.grad(mix(col, "#ffffff", 0.10), mix(col, "#000000", 0.14), (0, y0), (0, y1)), clip=mb, n=0)
    if sp.get("plaid"):
        c2 = sp["plaid"]
        for xx in np.arange(x0 - 0.2, x1 + 0.2, 0.22):
            pn.line([(xx, y0 - 0.1), (xx + 0.02, y1 + 0.2)], 0.07, c2, clip=mb, opacity=0.50)
        for yy in np.arange(y0, y1 + 0.2, 0.22):
            pn.line(bow(x0 - 0.3, x1 + 0.3, yy, 0.04), 0.07, c2, clip=mb, opacity=0.50)
    # Crisp collar + button placket
    for sd in (-1, 1):
        pn.shape([(cx + sd * 0.26, y0 - 0.04), (cx + sd * 0.02, y0 + 0.18), (cx + sd * 0.24, y0 + 0.22)],
                 mix(col, "#ffffff", 0.18), lw=0.024, clip=mb, n=4)
    pn.line([(cx, y0 + 0.16), (cx + 0.02, y1 - 0.32)], 0.024, INK, clip=mb, opacity=0.55)
    for yy in np.arange(y0 + 0.38, y1 - 0.40, 0.28):
        pn.ell(cx + 0.05, yy, 0.028, 0.028, "#f4f0e4", lw=0.012)
    if sp.get("suspenders"):
        for sd in (-1, 1):
            pts = [(cx + sd * 0.42, y0 - 0.08), (cx + sd * 0.35, (y0 + y1) * 0.5), (cx + sd * 0.30, y1 + 0.2)]
            pn.line(pts, 0.10, INK, clip=mb)
            pn.line(pts, 0.068, sp["suspenders"], clip=mb)
    if sp.get("belt") or sp.get("belt_col"):
        _hband(pn, bow, mb, x0 - 0.3, x1 + 0.3, y1 - 0.34, y1 - 0.20, sp.get("belt_col") or "#3d2a1b", a=0.05)
        pn.shape([(cx - 0.10, y1 - 0.36), (cx + 0.10, y1 - 0.36), (cx + 0.10, y1 - 0.18), (cx - 0.10, y1 - 0.18)],
                 pn.grad(GOLD_L, GOLD_D, (cx, y1 - 0.36), (cx, y1 - 0.18)), lw=0.022, n=0, clip=mb)


def _paint_hoodie(pn, mb, sp, x0, x1, y0, y1, INK, mix, bow):
    col = sp.get("shirt", "#d98526")
    cx = (x0 + x1) * 0.5
    pn.blob([(x0 - 0.3, y0 - 0.2), (x1 + 0.3, y0 - 0.2), (x1 + 0.3, y1 + 0.3), (x0 - 0.3, y1 + 0.3)],
            pn.grad(mix(col, "#ffffff", 0.12), mix(col, "#000000", 0.16), (0, y0), (0, y1)), clip=mb, n=0)
    # Hood rim around neck + drawstrings + kangaroo pocket
    pn.shape([(cx - 0.38, y0 - 0.06), (cx + 0.38, y0 - 0.06), (cx + 0.28, y0 + 0.24), (cx, y0 + 0.32), (cx - 0.28, y0 + 0.24)],
             mix(col, "#000000", 0.18), lw=0.030, clip=mb, n=12)
    draw_col = sp.get("belt_col") or "#f4f2ec"
    for sd in (-1, 1):
        pn.line([(cx + sd * 0.10, y0 + 0.22), (cx + sd * 0.11, y0 + 0.62)], 0.032, INK, clip=mb)
        pn.line([(cx + sd * 0.10, y0 + 0.22), (cx + sd * 0.11, y0 + 0.62)], 0.018, draw_col, clip=mb)
    py0, py1 = y1 - 0.72, y1 - 0.22
    pn.shape([(cx - 0.38, py0), (cx + 0.38, py0), (cx + 0.46, py1), (cx - 0.46, py1)],
             mix(col, "#000000", 0.10), lw=0.028, clip=mb, n=8)
    _hband(pn, bow, mb, x0 - 0.3, x1 + 0.3, y1 - 0.16, y1 + 0.12, mix(col, "#000000", 0.22), a=0.04)


def _paint_apron_worker(pn, mb, sp, x0, x1, y0, y1, INK, mix, bow):
    col = sp.get("shirt", "#f4f2ec")
    apron = sp.get("apron_col") or "#2c5a46"
    cx = (x0 + x1) * 0.5
    pn.blob([(x0 - 0.3, y0 - 0.2), (x1 + 0.3, y0 - 0.2), (x1 + 0.3, y1 + 0.3), (x0 - 0.3, y1 + 0.3)],
            pn.grad(mix(col, "#ffffff", 0.08), mix(col, "#000000", 0.10), (0, y0), (0, y1)), clip=mb, n=0)
    pn.shape([(cx - 0.34, y0 + 0.34), (cx + 0.34, y0 + 0.34), (cx + 0.48, y1 + 0.15), (cx - 0.48, y1 + 0.15)],
             apron, lw=0.030, clip=mb, n=8)
    for sd in (-1, 1):
        pn.line([(cx + sd * 0.26, y0 - 0.05), (cx + sd * 0.28, y0 + 0.35)], 0.055, INK, clip=mb)
        pn.line([(cx + sd * 0.26, y0 - 0.05), (cx + sd * 0.28, y0 + 0.35)], 0.036, apron, clip=mb)
    _hband(pn, bow, mb, x0 - 0.3, x1 + 0.3, y0 + (y1 - y0) * 0.45, y0 + (y1 - y0) * 0.51, mix(apron, "#000000", 0.25), a=0.04)
    pn.shape([(cx - 0.22, y1 - 0.65), (cx + 0.22, y1 - 0.65), (cx + 0.22, y1 - 0.34), (cx - 0.22, y1 - 0.34)],
             mix(apron, "#ffffff", 0.08), lw=0.024, clip=mb, n=0)


def _paint_work_jacket(pn, mb, sp, x0, x1, y0, y1, INK, mix, bow, GOLD_L, GOLD_D):
    col = sp.get("coat") or "#2d4c7a"
    cx = (x0 + x1) * 0.5
    pn.blob([(x0 - 0.3, y0 - 0.2), (x1 + 0.3, y0 - 0.2), (x1 + 0.3, y1 + 0.3), (x0 - 0.3, y1 + 0.3)],
            pn.grad(mix(col, "#ffffff", 0.10), mix(col, "#000000", 0.20), (0, y0), (0, y1)), clip=mb, n=0)
    inner = sp.get("shirt", "#e8eef5")
    pn.shape([(cx - 0.20, y0 - 0.05), (cx + 0.20, y0 - 0.05), (cx, y0 + 0.30)], inner, lw=0.025, clip=mb, n=4)
    pn.line([(cx, y0 + 0.30), (cx, y1 - 0.32)], 0.032, INK, clip=mb)
    # Chest utility pocket + leather tool belt + brass buckle
    pn.shape([(cx + 0.14, y0 + 0.46), (cx + 0.44, y0 + 0.46), (cx + 0.44, y0 + 0.72), (cx + 0.14, y0 + 0.72)],
             mix(col, "#000000", 0.14), lw=0.024, clip=mb, n=0)
    bcol = sp.get("belt_col") or "#5c3820"
    _hband(pn, bow, mb, x0 - 0.3, x1 + 0.3, y1 - 0.44, y1 - 0.24, bcol, a=0.05)
    pn.shape([(cx - 0.12, y1 - 0.46), (cx + 0.12, y1 - 0.46), (cx + 0.12, y1 - 0.22), (cx - 0.12, y1 - 0.22)],
             pn.grad(GOLD_L, GOLD_D, (cx, y1 - 0.46), (cx, y1 - 0.22)), lw=0.024, n=0, clip=mb)


def _paint_cardigan(pn, mb, sp, x0, x1, y0, y1, np, INK, mix):
    col = sp.get("coat") or "#404654"
    cx = (x0 + x1) * 0.5 + 0.03
    pn.blob([(x0 - 0.3, y0 - 0.2), (x1 + 0.3, y0 - 0.2), (x1 + 0.3, y1 + 0.3), (x0 - 0.3, y1 + 0.3)],
            pn.grad(mix(col, "#ffffff", 0.08), mix(col, "#000000", 0.16), (0, y0), (0, y1)), clip=mb, n=0)
    inner = sp.get("shirt", "#fdf9f6")
    vy = y0 + 0.58
    pn.blob([(cx - 0.28, y0 - 0.05), (cx + 0.28, y0 - 0.05), (cx + 0.05, vy), (cx, vy + 0.02), (cx - 0.05, vy)],
            inner, clip=mb, n=0)
    if sp.get("tie"):
        t = sp["tie"]
        pn.shape([(cx - 0.05, y0 + 0.02), (cx + 0.06, y0 + 0.02), (cx + 0.03, y0 + 0.13), (cx - 0.03, y0 + 0.13)],
                 mix(t, "#000000", 0.14), lw=0.020, clip=mb, n=4)
        pn.shape([(cx - 0.03, y0 + 0.13), (cx + 0.03, y0 + 0.13), (cx + 0.08, vy + 0.18), (cx, vy + 0.28), (cx - 0.08, vy + 0.18)],
                 t, lw=0.020, clip=mb, n=4)
    pn.line([(cx - 0.28, y0 - 0.05), (cx - 0.04, vy), (cx - 0.02, y1 + 0.2)], 0.030, INK, clip=mb, opacity=0.75)
    pn.line([(cx + 0.28, y0 - 0.05), (cx + 0.04, vy)], 0.030, INK, clip=mb, opacity=0.75)
    for yy in np.arange(vy + 0.14, y1 - 0.25, 0.26):
        pn.ell(cx + 0.02, yy, 0.030, 0.030, "#242228", lw=0.012)


def hat(pn, sp, tilt: float = 0.0) -> None:
    np, _vec, INK, mix, _sm, _r10, _p, _ur, _bow, _nd, _hd, _ft, _g, _gl, _gd = _mods()
    k = sp.get("hat")
    if not k or k == "none":
        return
    c = sp.get("hat_col", "#4a5a7a")
    ca, sa = math.cos(tilt), math.sin(tilt)
    def T(x, y):
        return (x * ca - y * sa, x * sa + y * ca)

    if k == "beanie":
        by = -0.56
        crown = [
            T(-0.98, by + 0.06), T(-0.96, by - 0.34), T(-0.66, by - 0.66),
            T(0.0, by - 0.78), T(0.66, by - 0.66), T(0.96, by - 0.34), T(0.98, by + 0.06),
        ]
        bm = pn.shape(crown, pn.grad(mix(c, "#ffffff", 0.12), mix(c, "#000000", 0.24), T(0, by - 0.78), T(0, by + 0.08)), lw=0.045, n=16)
        for u in (-0.42, 0.0, 0.42):
            pn.line([T(u * 0.4, by - 0.72), T(u, by - 0.06)], 0.018, mix(c, "#000000", 0.32), clip=bm, opacity=0.7)
        cuff = [T(-1.02, by - 0.08), T(0.0, by - 0.12), T(1.02, by - 0.08),
                T(1.00, by + 0.14), T(0.0, by + 0.10), T(-1.00, by + 0.14)]
        cm = pn.shape(cuff, pn.grad(mix(c, "#ffffff", 0.06), mix(c, "#000000", 0.18), T(0, by - 0.12), T(0, by + 0.14)), lw=0.042, n=10)
        for rx in np.linspace(-0.85, 0.85, 9):
            pn.line([T(rx, by - 0.08), T(rx, by + 0.11)], 0.015, mix(c, "#000000", 0.35), clip=cm, opacity=0.65)
        return

    if k == "cap":
        by = -0.68
        pn.shape([T(-0.98, by + 0.05), T(-0.90, by - 0.42), T(-0.20, by - 0.64),
                  T(0.60, by - 0.52), T(1.00, by - 0.12), T(0.98, by + 0.05)],
                 pn.grad(mix(c, "#ffffff", 0.15), mix(c, "#000000", 0.25), T(0, by - 0.64), T(0, by)), lw=0.045, n=16)
        pn.shape([T(0.28, by + 0.02), T(1.36, by - 0.02), T(1.38, by + 0.14), T(0.28, by + 0.14)],
                 mix(c, "#000000", 0.35), lw=0.04, n=8)
        pn.ell(*T(-0.18, by - 0.62), 0.07, 0.05, mix(c, "#000000", 0.3), lw=0.02)
        return

    if k in ("cowboy", "straw", "flat"):
        wide = {"cowboy": 1.58, "straw": 1.70, "flat": 1.38}[k]
        by = -0.70
        brim = [T(wide * math.cos(a), by + 0.25 * math.sin(a)) for a in np.linspace(0, 2 * math.pi, 44, endpoint=False)]
        pn.shape(brim, pn.grad(mix(c, "#ffffff", 0.12), mix(c, "#000000", 0.22), T(0, by - 0.22), T(0, by + 0.22)), lw=0.048, n=0)
        crown_h = {"cowboy": 0.60, "straw": 0.48, "flat": 0.34}[k]
        cw = 0.80
        cm = pn.shape([T(-cw, by), T(-cw * 0.92, by - crown_h), T(0, by - crown_h * 0.86), T(cw * 0.92, by - crown_h), T(cw, by),
                       T(0, by + 0.08)],
                      pn.grad(mix(c, "#ffffff", 0.14), mix(c, "#000000", 0.24), T(-0.5, by - crown_h), T(0.5, by)), lw=0.048, n=14)
        bc = sp.get("band", mix(c, "#000000", 0.5))
        pn.blob([T(-cw * 1.01, by - 0.04), T(cw * 1.01, by - 0.04), T(cw * 1.01, by - 0.18), T(-cw * 1.01, by - 0.18)], bc, clip=cm, n=0)
        return

    if k == "bowler":
        by = -0.68
        pn.shape([T(1.04 * math.cos(a), by + 0.16 * math.sin(a)) for a in np.linspace(0, 2 * math.pi, 36, endpoint=False)],
                 mix(c, "#000000", 0.15), lw=0.045, n=0)
        pn.shape([T(-0.76, by), T(-0.70, by - 0.50), T(0, by - 0.86), T(0.70, by - 0.50), T(0.76, by), T(0, by + 0.06)],
                 pn.radial(mix(c, "#ffffff", 0.22), mix(c, "#000000", 0.28), T(-0.3, by - 0.55), 0.95), lw=0.048, n=18)
        return

    if k == "top":
        by = -0.68
        th = float(sp.get("top_h", 1.38))
        pn.shape([T(1.10 * math.cos(a), by + 0.18 * math.sin(a)) for a in np.linspace(0, 2 * math.pi, 36, endpoint=False)],
                 "#2a2630", lw=0.045, n=0)
        tm = pn.shape([T(-0.70, by), T(-0.78, by - th), T(0.78, by - th), T(0.70, by), T(0, by + 0.05)],
                      pn.grad("#3e3a46", "#121016", T(-0.7, 0), T(0.8, 0)), lw=0.048, n=0)
        pn.blob([T(-0.8, by - 0.04), T(0.8, by - 0.04), T(0.8, by - 0.22), T(-0.8, by - 0.22)],
                sp.get("band", "#5a1a24"), clip=tm, n=0)


def person(cv, ox, oy, R, sp, pose=None):
    """Paint body / tails / hat parts onto Canvas matching toonparts.py + toonrig.py layout."""
    np, _vec, INK, mix, smooth, rick10, part, underrobe, bow, noodle, hand, foot, _g, GOLD_L, GOLD_D = _mods()
    pose = pose or {}
    pn = rick10.Pen(cv, ox, oy, R)
    bw = sp.get("bodyw", 0.64)
    y0 = 0.78
    y1 = y0 + sp.get("bodyh", 2.02)
    bx = sp.get("bodyx", 0.0)
    x0, x1 = bx - bw, bx + bw
    cx = (x0 + x1) * 0.5

    part(pn, "tails")
    if sp.get("coat_kind") in ("duster", "frock") and sp.get("coat"):
        L = 1.05 if sp["coat_kind"] == "duster" else 0.62
        c = sp["coat"]
        xl, xr = bx - bw * 0.92, bx + bw * 0.92
        yb = y1 + L
        pts = [(xl, y1 - 0.6), (xr, y1 - 0.6), (xr + 0.12, yb - 0.04), (bx + 0.1, yb),
               (bx, yb - 0.30), (bx - 0.06, yb + 0.01), (xl - 0.12, yb - 0.03)]
        pn.shape(pts, pn.grad(mix(c, "#000000", 0.18), mix(c, "#000000", 0.40), (0, y1 - 0.4), (0, yb)), lw=0.05, n=0)

    part(pn, "body")
    outfit = sp.get("outfit") or ("suit" if sp.get("coat") else "casual_shirt")
    if outfit == "dress":
        mb, yb = _dress_body(pn, INK, mix, smooth, x0, x1, y0, y1, sp)
        _paint_dress(pn, mb, sp, x0, x1, y0, yb, np, INK, mix, bow)
    else:
        mb = underrobe(pn, x0, x1, y0, y1, col=sp.get("base", "#1c1a24"), back=(-0.06, 0.02, 1.02))
        if outfit in ("suit", "jacket"):
            _paint_suit_or_jacket(pn, mb, sp, x0, x1, y0, y1, np, INK, mix, bow, GOLD_L, GOLD_D)
        elif outfit == "hoodie":
            _paint_hoodie(pn, mb, sp, x0, x1, y0, y1, INK, mix, bow)
        elif outfit == "apron_worker":
            _paint_apron_worker(pn, mb, sp, x0, x1, y0, y1, INK, mix, bow)
        elif outfit == "work_jacket":
            _paint_work_jacket(pn, mb, sp, x0, x1, y0, y1, INK, mix, bow, GOLD_L, GOLD_D)
        elif outfit == "cardigan":
            _paint_cardigan(pn, mb, sp, x0, x1, y0, y1, np, INK, mix)
        else:
            _paint_casual_or_overalls(pn, mb, sp, x0, x1, y0, y1, np, INK, mix, bow, GOLD_L, GOLD_D)

    pn.eblob(x0 + 0.05, (y0 + y1) * 0.5, 0.22, 1.1, "#000000", clip=mb, opacity=0.22, blur=0.14)
    pn.cv.stroke(pn.body_outline + [pn.body_outline[0]], INK, pn.w(0.055))
    if sp.get("bowtie"):
        bt = sp["bowtie"]
        pn.shape([(cx, y0 + 0.07), (cx - 0.22, y0 - 0.04), (cx - 0.24, y0 + 0.16)], bt, lw=0.024, n=8)
        pn.shape([(cx, y0 + 0.07), (cx + 0.22, y0 - 0.04), (cx + 0.24, y0 + 0.16)], bt, lw=0.024, n=8)
        pn.ell(cx, y0 + 0.07, 0.045, 0.045, bt, lw=0.02)
    return pn
