"""Rig parts painter (runs outside Blender: python -I core/toonparts.py ...).

Supports PocketRules v7_blender (`FACE_STYLE = "pocket_v7"`, default) via `core/pocket_face.py`
and preserves full UV/bone compatibility with `core/toonrig.py`:
  body.png  torso (+ optional coat tails), pivot at hips
  head.png  head (+ optional hair), centred on head centre
  hat.png   hat, centred on head centre
  faces/    per-frame dynamic face cards (eyes/brows/mouth/viseme/flush/glasses/mustache/sweat)
"""
import os
import sys
import json
import hashlib
import math
import shutil
import subprocess
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
V7_ROOT = os.path.dirname(HERE)
for p in (HERE, V7_ROOT):
    if p not in sys.path:
        sys.path.insert(0, p)


def _paint_mods():
    """Lazy-load PIL/scipy-dependent drawing modules so Blender can import toonparts metadata cleanly."""
    import vec
    vec.SS = 2
    import rick10
    import pocket_face
    return vec, rick10, pocket_face

FACE_STYLE = os.environ.get("POCKET_FACE_STYLE", "pocket_v7")
R_DEF = 160
PARTS = os.environ.get("POCKET_PARTS_DIR") or os.path.join(HERE, "parts")
FACES = os.environ.get("POCKET_FACES_DIR") or os.path.join(HERE, "faces")
HEAD_C = 4.0
HAT_W, HAT_H, HAT_CY = 4.6, 5.4, 3.7
BODY_W, BODY_H, BODY_OY = 6.0, 5.0, -0.35

# Optional episode cast module override (e.g. stories/<ep>/chars/cast.py), else default to core/pocket_cast.py
_cast_mod = None
_cast_dir = os.environ.get("POCKET_CAST_DIR")
if _cast_dir and os.path.isdir(_cast_dir):
    if _cast_dir not in sys.path:
        sys.path.insert(0, _cast_dir)
    try:
        import cast as _cast_mod  # type: ignore
    except Exception:
        _cast_mod = None
if _cast_mod is None:
    try:
        import pocket_cast as _cast_mod  # type: ignore
    except Exception:
        _cast_mod = None


_SMOOTH_HAIR_BACK = [
    (1.06 * math.cos(a), -0.18 - 0.94 * math.sin(a))
    for a in (math.pi * i / 28.0 for i in range(29))
]
_SMOOTH_HAIR_FRONT = [
    (-1.05, -0.52), (-0.75, -0.78), (-0.30, -0.60), (0.05, -0.80), (0.52, -0.62), (1.05, -0.45),
    *_SMOOTH_HAIR_BACK,
]

DEFAULT_ROLES = {
    "default": dict(
        coat="#22366b", coat_kind="jacket", shirt="#fdf9f6", tie="#e69f24",
        hair="#1f181c",
        hair_front=_SMOOTH_HAIR_FRONT,
        hair_back=_SMOOTH_HAIR_BACK,
        base="#1b1822", bodyw=0.60, bodyh=1.95, headk=1.0, jaw=0.04, glasses=False, seed=1,
    ),
    "hero": dict(
        coat="#22366b", coat_kind="jacket", shirt="#fdf9f6", tie="#e69f24",
        hair="#1f181c",
        hair_front=_SMOOTH_HAIR_FRONT,
        hair_back=_SMOOTH_HAIR_BACK,
        base="#1b1822", bodyw=0.60, bodyh=1.95, headk=1.0, jaw=0.04, glasses=False, seed=11,
    ),
}


def spec_of(role):
    if _cast_mod is not None:
        if hasattr(_cast_mod, "spec_of"):
            return _cast_mod.spec_of(role)
        if role in getattr(_cast_mod, "ROLES", {}):
            return _cast_mod.ROLES[role]
        if role.startswith("t") and hasattr(_cast_mod, "trader"):
            return _cast_mod.trader(int(role[1:]))
        if hasattr(_cast_mod, "extra"):
            try:
                return _cast_mod.extra(int(role[1:]))
            except Exception:
                pass
    return DEFAULT_ROLES.get(role, DEFAULT_ROLES["default"])


def geom(sp):
    """Rest skeleton in painter head units (head centre 0,0; y-down)."""
    bw = sp.get("bodyw", 0.62)
    bh = sp.get("bodyh", 2.05)
    bx = sp.get("bodyx", 0.0)
    y0 = 0.78
    y1 = y0 + bh
    x0, x1 = bx - bw, bx + bw
    # Seat shoulder sockets right on the outer upper-torso edges so both arms stay visible
    sh_in = max(0.04, bw * 0.06)
    return dict(
        bw=bw, bh=bh, bx=bx, y0=y0, y1=y1, x0=x0, x1=x1, feet=y1 + 2.05,
        hips=(bx, y1 - 0.2), neck=(bx * 0.5, y0),
        shL=(x0 + sh_in, y0 + 0.42), shR=(x1 - sh_in, y0 + 0.42),
        hipL=(bx - 0.26, y1 - 0.2), hipR=(bx + 0.26, y1 - 0.2),
        headk=sp.get("headk", 1.0),
    )


def _save(cv, path, R, nrm=True):
    _vec, _rick10, pocket_face = _paint_mods()
    im = cv.out()
    im.save(path)
    if nrm:
        pocket_face.normal_map(np.asarray(im, float)[..., 3] / 255.0, path[:-4] + "_n.png", rad=0.08 * R)


def head_pen(cv, sp, R, cx, cy):
    _vec, rick10, _pf = _paint_mods()
    return rick10.Pen(cv, cx, cy, R * sp.get("headk", 1.0))


def _draw_fallback_body(cv, ox, oy, R, sp):
    vec, rick10, _pf = _paint_mods()
    pn = rick10.Pen(cv, ox, oy, R)
    bw = sp.get("bodyw", 0.60)
    bh = sp.get("bodyh", 1.95)
    bx = sp.get("bodyx", 0.0)
    y0, y1 = 0.78, 0.78 + bh
    x0, x1 = bx - bw, bx + bw
    rick10.part(pn, "body")
    col = sp.get("coat") or sp.get("shirt", "#22366b")
    mb = rick10.underrobe(pn, x0, x1, y0, y1, col=col, back=(-0.05, 0.02, 1.02))
    cx = (x0 + x1) * 0.5
    vy = y0 + 0.52
    inner = sp.get("shirt", "#fdf9f6")
    pn.blob([(cx - 0.26, y0 - 0.05), (cx + 0.26, y0 - 0.05), (cx + 0.04, vy), (cx, vy + 0.02), (cx - 0.04, vy)],
            inner, clip=mb, n=0)
    if sp.get("tie"):
        tcol = sp["tie"]
        pn.shape([(cx - 0.06, y0 + 0.02), (cx + 0.07, y0 + 0.02), (cx + 0.04, y0 + 0.14), (cx - 0.04, y0 + 0.14)],
                 tcol, lw=0.025, clip=mb, n=6)
        pn.shape([(cx - 0.04, y0 + 0.14), (cx + 0.04, y0 + 0.14), (cx + 0.09, vy + 0.22), (cx, vy + 0.34), (cx - 0.09, vy + 0.22)],
                 tcol, lw=0.025, clip=mb, n=6)
    pn.cv.stroke(pn.body_outline + [pn.body_outline[0]], vec.INK, pn.w(0.055))


def paint_head(sp, R, path):
    vec, rick10, pocket_face = _paint_mods()
    if FACE_STYLE == "pocket_v7":
        pocket_face.render_head(
            sp, R, path, head_c=HEAD_C, nrm_path=path[:-4] + "_n.png",
        )
        return
    S = HEAD_C * R
    cv = vec.Canvas(S, S)
    hp = head_pen(cv, sp, R, S / 2, S / 2)
    if (sp.get("hat") in ("top", "bowler", "cowboy", "straw", "flat", "cap") or sp.get("big_hair")) and sp.get("hair_back"):
        hp.blob(sp["hair_back"], sp.get("hair", "#2a2024"))
    m = rick10.head(hp)
    if sp.get("hair_front"):
        hp.blob(sp["hair_front"], sp.get("hair", "#2a2024"), clip=m, n=10)
    _save(cv, path, R)


def paint_face(sp, R, fp, path):
    vec, rick10, pocket_face = _paint_mods()
    if FACE_STYLE == "pocket_v7":
        pocket_face.render_face(sp, R, fp, path, head_c=HEAD_C)
        return
    S = HEAD_C * R
    cv = vec.Canvas(S, S)
    hp = head_pen(cv, sp, R, S / 2, S / 2)
    cv.on = False
    m = rick10.head(hp)
    cv.on = True
    if _cast_mod is not None:
        _cast_mod.face(hp, m, sp, fp)
    cv.out().save(path)


def paint_hat(sp, R, path):
    vec, _rick10, _pf = _paint_mods()
    if not sp.get("hat") or sp.get("hat") == "none" or _cast_mod is None:
        return False
    cv = vec.Canvas(HAT_W * R, HAT_H * R)
    hp = head_pen(cv, sp, R, HAT_W * R / 2, HAT_CY * R)
    _cast_mod.hat(hp, sp, 0.0)
    _save(cv, path, R)
    return True


def paint_body(sp, R, path):
    vec, _rick10, _pf = _paint_mods()
    cv = vec.Canvas(BODY_W * R, BODY_H * R)
    cv.want = {"body"}
    if _cast_mod is not None:
        _cast_mod.person(cv, BODY_W * R / 2, BODY_OY * R, R, sp, dict(face=_cast_mod.EXPR["smirk"]))
    else:
        _draw_fallback_body(cv, BODY_W * R / 2, BODY_OY * R, R, sp)
    _save(cv, path, R)


def paint_tails(sp, R, path):
    vec, _rick10, _pf = _paint_mods()
    if _cast_mod is None or sp.get("coat_kind") not in ("duster", "frock"):
        return False
    cv = vec.Canvas(BODY_W * R, BODY_H * R)
    cv.want = {"tails"}
    _cast_mod.person(cv, BODY_W * R / 2, BODY_OY * R, R, sp, dict(face=_cast_mod.EXPR["smirk"]))
    _save(cv, path, R)
    return True


def parts(role, R=R_DEF, parts_dir=None):
    pdir = parts_dir or PARTS
    d = os.path.join(pdir, role)
    meta_path = os.path.join(d, "meta.json")
    try:
        import PIL  # noqa: F401
    except ImportError:
        py = os.environ.get("POCKET_PYTHON") or shutil.which("python") or sys.executable
        env = dict(os.environ)
        env["POCKET_PARTS_DIR"] = pdir
        subprocess.run([py, "-I", os.path.abspath(__file__), "parts", role], check=True, env=env)
        return json.load(open(meta_path, encoding="utf-8"))
    sp = spec_of(role)
    os.makedirs(d, exist_ok=True)
    paint_body(sp, R, os.path.join(d, "body.png"))
    paint_head(sp, R, os.path.join(d, "head.png"))
    has_hat = paint_hat(sp, R, os.path.join(d, "hat.png"))
    has_tails = paint_tails(sp, R, os.path.join(d, "tails.png"))
    g = geom(sp)
    meta = dict(
        role=role, rig_v="v7.3b", R=R, geom=g, has_hat=has_hat, has_tails=has_tails,
        colors=dict(sleeve=sp.get("coat") or sp.get("shirt", "#c8b89a"), legs=sp.get("base", "#3a3240")),
        head_c=HEAD_C, hat=dict(w=HAT_W, h=HAT_H, cy=HAT_CY),
        body=dict(w=BODY_W, h=BODY_H, oy=BODY_OY), coat_kind=sp.get("coat_kind"),
    )
    json.dump(meta, open(meta_path, "w"), indent=1)
    print("parts", role, flush=True)
    return meta


def face_key(fp):
    """Quantised face controls -> deterministic MD5 key."""
    q = {
        k: (round(v / 0.02) * 0.02 if isinstance(v, float) and not isinstance(v, bool) else v)
        for k, v in sorted(fp.items())
    }
    q["_style"] = FACE_STYLE
    return hashlib.md5(json.dumps(q, sort_keys=True).encode()).hexdigest()[:14], q


def _face_job(job):
    role, key, fp, R, faces_dir = job
    fdir = faces_dir or FACES
    p = os.path.join(fdir, role, key + ".png")
    if os.path.exists(p):
        return 0
    os.makedirs(os.path.dirname(p), exist_ok=True)
    paint_face(spec_of(role), R, fp, p + ".tmp.png")
    os.replace(p + ".tmp.png", p)
    return 1


if __name__ == "__main__":
    a = sys.argv[1:]
    if a[0] == "parts":
        for r in a[1:]:
            parts(r)
    elif a[0] == "faces":
        jobs = json.load(open(a[1]))
        nj = int(a[a.index("-j") + 1]) if "-j" in a else 8
        todo = []
        seen = set()
        for j in jobs:
            fdir = j.get("faces_dir") or FACES
            k = (j["role"], j["key"], fdir)
            if k in seen or os.path.exists(os.path.join(fdir, j["role"], j["key"] + ".png")):
                continue
            seen.add(k)
            todo.append((j["role"], j["key"], j["fp"], j.get("R", R_DEF), fdir))
        print("faces to paint", len(todo), flush=True)
        from multiprocessing import Pool
        with Pool(nj) as pool:
            n = 0
            for i, r in enumerate(pool.imap_unordered(_face_job, todo)):
                n += r
                if i % 25 == 0:
                    print("  faces", i, "/", len(todo), flush=True)
        print("faces done", n, flush=True)
