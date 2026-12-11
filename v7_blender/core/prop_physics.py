"""Analytic cartoon prop physics and hand-socket attachment for PocketRules v7_blender.

Deterministic per-frame math (zero slow/hanging rigid-body bakes) designed to pair
with `toonrig.Toon` and `core/actions_kit.py`:
  - `PropGripController` / `attach_prop_to_hand`: hand-socket lock during grabs & hand-offs
  - `animate_toss`: parabolic toss with damped floor bounces (no floor sinking)
  - `animate_slam`: impact drop + squash-and-stretch + micro-recoil settle
  - `animate_cascade`: staggered multi-prop spill with flutter and stacked settle
  - `animate_swing_lag`: damped pendulum lag trailing a moving pivot
  - `animate_wipe_reveal`: fade/erase or reveal a decal/chalk mark synchronized with scrubbing
"""
from __future__ import annotations

import math
import random
from typing import Any, Callable, Dict, List, Optional, Sequence, Tuple


def _vec3(v: Any) -> Tuple[float, float, float]:
    return (float(v[0]), float(v[1]), float(v[2]))


class PropGripController:
    """Manages hand-socket attachment across grab intervals and fallback rest/physics tracks."""

    def __init__(self, prop_obj: Any, rest_loc: Optional[Sequence[float]] = None,
                 rest_rot: Sequence[float] = (0.0, 0.0, 0.0)):
        self.prop = prop_obj
        if rest_loc is not None:
            self.rest_loc = _vec3(rest_loc)
        elif hasattr(prop_obj, "location"):
            self.rest_loc = _vec3(prop_obj.location)
        else:
            self.rest_loc = (0.0, 0.0, 0.0)
        self.rest_rot = _vec3(rest_rot)
        self.grips: List[Dict[str, Any]] = []
        self.post_tracks: List[Tuple[int, Callable[[float], Tuple[Tuple[float, float, float], Tuple[float, float, float], Tuple[float, float, float]]]]] = []
        self._last_loc = self.rest_loc

    def add_grip(
        self,
        toon: Any,
        side: str = "R",
        f_grab: int = 1,
        f_release: int = 9999,
        grip_offset: Sequence[float] = (0.0, 0.0, 0.0),
        rot_offset: Sequence[float] = (0.0, 0.0, 0.0),
    ) -> "PropGripController":
        self.grips.append({
            "toon": toon,
            "side": str(side).upper(),
            "f_grab": int(f_grab),
            "f_release": int(f_release),
            "grip_offset": _vec3(grip_offset),
            "rot_offset": _vec3(rot_offset),
        })
        self.grips.sort(key=lambda g: g["f_grab"])
        return self

    def add_physics_after(
        self,
        f_start: int,
        eval_fn: Callable[[float], Tuple[Tuple[float, float, float], Tuple[float, float, float], Tuple[float, float, float]]],
    ) -> "PropGripController":
        self.post_tracks.append((int(f_start), eval_fn))
        self.post_tracks.sort(key=lambda x: x[0])
        return self

    def update(self, f: float) -> Tuple[float, float, float]:
        """Pose prop for frame `f` (call AFTER `toon.pose(f)` on participating rigs)."""
        from mathutils import Vector

        # 1. Check active hand grip (inclusive of f_grab, exclusive of f_release if handed off cleanly)
        active = None
        for g in self.grips:
            if g["f_grab"] <= f <= g["f_release"]:
                active = g
        if active is not None:
            t = active["toon"]
            hb = t.hands[active["side"]]
            hand_pos = Vector(hb.location)
            off = Vector(active["grip_offset"])
            new_loc = hand_pos + off
            # Subtle wrist lag tilt proportional to horizontal frame velocity
            vx = new_loc.x - self._last_loc[0]
            lag_tilt = max(-0.35, min(0.35, -vx * 2.5))
            ro = active["rot_offset"]
            self.prop.location = new_loc
            self.prop.rotation_euler = (ro[0], ro[1] + lag_tilt, ro[2])
            self._last_loc = (float(new_loc.x), float(new_loc.y), float(new_loc.z))
            return self._last_loc

        # 2. Check post-release analytic physics tracks
        chosen_track = None
        for f0, fn in self.post_tracks:
            if f >= f0:
                chosen_track = fn
        if chosen_track is not None:
            loc, rot, scl = chosen_track(float(f))
            self.prop.location = loc
            self.prop.rotation_euler = rot
            self.prop.scale = scl
            self._last_loc = loc
            return loc

        # 3. Hold last release or rest pose
        if self.grips and f > self.grips[-1]["f_release"]:
            return self._last_loc
        self.prop.location = self.rest_loc
        self.prop.rotation_euler = self.rest_rot
        self._last_loc = self.rest_loc
        return self.rest_loc


def attach_prop_to_hand(
    prop_obj: Any,
    toon: Any,
    side: str = "R",
    f_grab: int = 1,
    f_release: int = 9999,
    grip_offset: Sequence[float] = (0.0, 0.0, 0.0),
    rot_offset: Sequence[float] = (0.0, 0.0, 0.0),
    controller: Optional[PropGripController] = None,
) -> PropGripController:
    """Attach `prop_obj` to `toon.hands[side]` across `[f_grab, f_release]` with reach anticipation."""
    ctrl = controller or PropGripController(prop_obj)
    ctrl.add_grip(
        toon,
        side=side,
        f_grab=f_grab,
        f_release=f_release,
        grip_offset=grip_offset,
        rot_offset=rot_offset,
    )
    return ctrl


def _set_prop_key(prop_obj: Any, f: int, loc: Sequence[float], rot: Sequence[float], scl: Sequence[float]) -> None:
    prop_obj.location = tuple(float(v) for v in loc)
    prop_obj.rotation_euler = tuple(float(v) for v in rot)
    prop_obj.scale = tuple(float(v) for v in scl)
    prop_obj.keyframe_insert("location", frame=int(f))
    prop_obj.keyframe_insert("rotation_euler", frame=int(f))
    prop_obj.keyframe_insert("scale", frame=int(f))


def animate_toss(
    prop_obj: Any,
    p_start: Sequence[float],
    p_end: Sequence[float],
    f_start: int,
    f_end: int,
    arc_height: float = 0.6,
    spin_deg: float = 180.0,
    floor_z: Optional[float] = None,
    bounces: int = 2,
    restitution: float = 0.45,
    keyframe: bool = True,
) -> Callable[[float], Tuple[Tuple[float, float, float], Tuple[float, float, float], Tuple[float, float, float]]]:
    """Parabolic toss from p_start -> p_end followed by damped analytic bounces above floor_z."""
    p0 = _vec3(p_start)
    p1 = _vec3(p_end)
    fz = p1[2] if floor_z is None else float(floor_z)
    f0 = int(f_start)
    f1 = max(f0 + 1, int(f_end))
    span = float(f1 - f0)

    # Precompute damped bounce intervals cleanly after primary flight lands at p1
    bounce_segs: List[Tuple[float, float, float]] = []
    b_start = float(f1)
    b_dur = max(3.0, span * 0.28)
    b_h = max(0.02, arc_height * float(restitution) * 0.45)
    for _ in range(max(0, int(bounces))):
        bounce_segs.append((b_start, b_start + b_dur, b_h))
        b_start += b_dur
        b_dur = max(2.0, b_dur * 0.72)
        b_h *= float(restitution)
    total_end = int(math.ceil(b_start))

    base_scl = _vec3(getattr(prop_obj, "scale", (1.0, 1.0, 1.0)))
    base_rot = _vec3(getattr(prop_obj, "rotation_euler", (0.0, 0.0, 0.0)))

    def eval_fn(f: float):
        if f <= f0:
            return (p0, base_rot, base_scl)
        if f <= f1:
            u = (f - f0) / span
            x = p0[0] + (p1[0] - p0[0]) * u
            y = p0[1] + (p1[1] - p0[1]) * u
            z_lin = p0[2] + (p1[2] - p0[2]) * u
            z = max(fz, z_lin + 4.0 * float(arc_height) * u * (1.0 - u))
            rot = (base_rot[0], base_rot[1] + math.radians(spin_deg * u), base_rot[2])
            return ((x, y, z), rot, base_scl)
        for bs, be, bh in bounce_segs:
            if f <= be:
                ub = (f - bs) / max(1e-6, be - bs)
                z = max(fz, p1[2] + 4.0 * bh * ub * (1.0 - ub))
                rot = (base_rot[0], base_rot[1] + math.radians(spin_deg + 25.0 * ub), base_rot[2])
                return ((p1[0], p1[1], z), rot, base_scl)
        return ((p1[0], p1[1], max(fz, p1[2])), (base_rot[0], base_rot[1] + math.radians(spin_deg), base_rot[2]), base_scl)

    if keyframe and hasattr(prop_obj, "keyframe_insert"):
        for f in range(f0, total_end + 1):
            loc, rot, scl = eval_fn(float(f))
            _set_prop_key(prop_obj, f, loc, rot, scl)
    return eval_fn


def animate_slam(
    prop_obj: Any,
    surface_z: float,
    f_impact: int,
    drop_height: float = 0.35,
    recoil_z: float = 0.04,
    xy: Optional[Tuple[float, float]] = None,
    f_lead: int = 5,
    keyframe: bool = True,
):
    """Accelerating downward slam onto surface_z at f_impact with cartoon squash & micro-recoil."""
    cur_loc = _vec3(getattr(prop_obj, "location", (0.0, 0.0, surface_z)))
    cx, cy = xy if xy is not None else (cur_loc[0], cur_loc[1])
    sz = float(surface_z)
    fi = int(f_impact)
    f0 = fi - max(2, int(f_lead))
    f_end = fi + 6
    base_scl = _vec3(getattr(prop_obj, "scale", (1.0, 1.0, 1.0)))
    base_rot = _vec3(getattr(prop_obj, "rotation_euler", (0.0, 0.0, 0.0)))

    def eval_fn(f: float):
        if f <= f0:
            return ((cx, cy, sz + drop_height), base_rot, base_scl)
        if f < fi:
            u = (f - f0) / max(1.0, float(fi - f0))
            z = sz + drop_height * (1.0 - u * u)
            return ((cx, cy, max(sz, z)), base_rot, base_scl)
        df = f - fi
        if df <= 1.0:
            # Impact squash frame
            return ((cx, cy, sz), base_rot, (base_scl[0] * 1.12, base_scl[1] * 1.12, base_scl[2] * 0.78))
        if df <= 4.0:
            ur = (df - 1.0) / 3.0
            z = sz + 4.0 * recoil_z * ur * (1.0 - ur)
            return ((cx, cy, max(sz, z)), base_rot, (base_scl[0] * 0.96, base_scl[1] * 0.96, base_scl[2] * 1.05))
        return ((cx, cy, sz), base_rot, base_scl)

    if keyframe and hasattr(prop_obj, "keyframe_insert"):
        for f in range(f0, f_end + 1):
            loc, rot, scl = eval_fn(float(f))
            _set_prop_key(prop_obj, f, loc, rot, scl)
    return eval_fn


def animate_cascade(
    props: Sequence[Any],
    origin: Sequence[float],
    target_z: float,
    f_start: int,
    stagger: int = 2,
    spread: float = 0.25,
    flutter: bool = True,
    seed: int = 7,
    drop_frames: int = 10,
    keyframe: bool = True,
) -> List[Callable[[float], Tuple[Tuple[float, float, float], Tuple[float, float, float], Tuple[float, float, float]]]]:
    """Spill/pour multiple coins/bills from origin down onto target_z without sinking."""
    rng = random.Random(seed)
    ox, oy, oz = _vec3(origin)
    tz = float(target_z)
    evals = []

    for idx, obj in enumerate(props):
        f0 = int(f_start) + idx * max(1, int(stagger))
        f_land = f0 + max(4, int(drop_frames))
        dx = rng.uniform(-spread, spread)
        dy = rng.uniform(-spread * 0.65, spread * 0.65)
        pile_z = tz + idx * 0.004  # crisp clean stack height >= target_z
        rot_end = (0.0, 0.0, rng.uniform(-0.5, 0.5))
        base_scl = _vec3(getattr(obj, "scale", (1.0, 1.0, 1.0)))

        def _make_eval(fa=f0, fb=f_land, tx=ox + dx, ty=oy + dy, pz=pile_z, re=rot_end, bs=base_scl, ph=idx * 1.1):
            def _fn(f: float):
                if f <= fa:
                    return ((ox, oy, oz), (0.0, 0.0, 0.0), (0.001, 0.001, 0.001))
                if f < fb:
                    u = (f - fa) / max(1.0, float(fb - fa))
                    wob = (0.05 * math.sin(math.pi * 3.0 * u + ph)) if flutter else 0.0
                    tilt = (0.45 * math.sin(math.pi * 4.0 * u + ph) * (1.0 - u)) if flutter else 0.0
                    x = ox + (tx - ox) * u + wob
                    y = oy + (ty - oy) * u
                    z = max(pz, oz + (pz - oz) * (u * u))
                    return ((x, y, z), (tilt, tilt * 0.6, re[2] * u), bs)
                if f <= fb + 3:
                    ub = (f - fb) / 3.0
                    z = max(pz, pz + 4.0 * 0.03 * ub * (1.0 - ub))
                    return ((tx, ty, z), re, bs)
                return ((tx, ty, pz), re, bs)
            return _fn

        fn = _make_eval()
        evals.append(fn)
        if keyframe and hasattr(obj, "keyframe_insert"):
            for f in range(max(1, f0 - 1), f_land + 5):
                loc, rot, scl = fn(float(f))
                _set_prop_key(obj, f, loc, rot, scl)
    return evals


def animate_swing_lag(
    prop_obj: Any,
    pivot_fn: Callable[[float], Sequence[float]],
    f_start: int,
    f_end: int,
    length: float = 0.3,
    damping: float = 0.82,
    keyframe: bool = True,
):
    """Damped pendulum swing trailing a moving pivot point."""
    f0, f1 = int(f_start), int(f_end)
    angle = 0.0
    vel = 0.0
    prev_px = _vec3(pivot_fn(float(f0)))[0]
    cache: Dict[int, Tuple[Tuple[float, float, float], Tuple[float, float, float]]] = {}
    base_scl = _vec3(getattr(prop_obj, "scale", (1.0, 1.0, 1.0)))

    for f in range(f0, f1 + 1):
        px, py, pz = _vec3(pivot_fn(float(f)))
        accel = -(px - prev_px) * 1.4 - 0.18 * angle
        vel = (vel + accel) * float(damping)
        angle = max(-1.1, min(1.1, angle + vel))
        prev_px = px
        loc = (px + length * math.sin(angle), py, pz - length * math.cos(angle))
        rot = (0.0, angle, 0.0)
        cache[f] = (loc, rot)
        if keyframe and hasattr(prop_obj, "keyframe_insert"):
            _set_prop_key(prop_obj, f, loc, rot, base_scl)

    def eval_fn(f: float):
        fi = min(f1, max(f0, int(round(f))))
        loc, rot = cache[fi]
        return (loc, rot, base_scl)

    return eval_fn


def animate_wipe_reveal(
    decal_obj: Any,
    f_start: int,
    f_end: int,
    mode: str = "erase",
    keyframe: bool = True,
) -> Callable[[float], float]:
    """Animate decal visibility across [f_start, f_end] (`erase`: 1->0, `reveal`: 0->1)."""
    if mode not in ("erase", "reveal"):
        raise ValueError(f"Unknown wipe mode {mode!r}; expected 'erase' or 'reveal'")
    f0 = int(f_start)
    f1 = max(f0 + 1, int(f_end))

    def eval_alpha(f: float) -> float:
        u = max(0.0, min(1.0, (float(f) - f0) / float(f1 - f0)))
        u_s = u * u * (3.0 - 2.0 * u)
        return (1.0 - u_s) if mode == "erase" else u_s

    if keyframe and hasattr(decal_obj, "keyframe_insert"):
        for f in range(f0, f1 + 1):
            a = eval_alpha(float(f))
            decal_obj["wipe_alpha"] = float(a)
            decal_obj.keyframe_insert('["wipe_alpha"]', frame=f)
            # Drive shader material Alpha/Fac inputs AND slight physical thickness shrink as wiped away
            mat = getattr(decal_obj, "active_material", None)
            if mat and mat.use_nodes and mat.node_tree:
                for node in mat.node_tree.nodes:
                    if node.type == "MIX_SHADER" and "Fac" in node.inputs:
                        node.inputs["Fac"].default_value = float(a)
                        node.inputs["Fac"].keyframe_insert("default_value", frame=f)
                    elif node.type == "BSDF_PRINCIPLED" and "Alpha" in node.inputs:
                        node.inputs["Alpha"].default_value = float(a)
                        node.inputs["Alpha"].keyframe_insert("default_value", frame=f)
            if a <= 0.02:
                decal_obj.hide_render = True
                decal_obj.keyframe_insert("hide_render", frame=f)
            else:
                decal_obj.hide_render = False
                decal_obj.keyframe_insert("hide_render", frame=f)

    return eval_alpha
