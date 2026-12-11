"""Body-first acting macros (`anticipation -> action -> overshoot -> settle`) for v7_blender Toon rigs."""
from __future__ import annotations

import math
from typing import Any, Dict, Optional, Sequence, Tuple

from prop_physics import PropGripController, animate_slam, attach_prop_to_hand


def _lerp(a: float, b: float, u: float) -> float:
    return a + (b - a) * max(0.0, min(1.0, u))


def _rest_arm_x(toon: Any, side: str, out_offset: float = 0.42) -> float:
    """Return resting hand X outside the outer shoulder socket (never mid-torso)."""
    s = side.upper()
    sg = 1.0 if s == "R" else -1.0
    sh_map = getattr(toon, "sh", None)
    if isinstance(sh_map, dict) and s in sh_map:
        return float(sh_map[s].x) + sg * out_offset
    return sg * (0.64 + out_offset)


def counter_rest_pose(toon: Any, f_start: int = 1, surface_y_hu: float = 2.65) -> None:
    """Natural bent-elbow counter-rest pose so behind-counter ACTOR_B arms & ink-ball hands stay visible above counter."""
    f0 = int(f_start)
    # Place elbows outward and forearms bent upward slightly so hands rest right above counter level (~0.85-0.95m)
    toon.key(
        f0,
        aLx=_rest_arm_x(toon, "L", 0.32),
        aLy=float(surface_y_hu),
        aRx=_rest_arm_x(toon, "R", 0.32),
        aRy=float(surface_y_hu),
        eL=1.15,
        eR=1.15,
        fL=1.0,
        fR=1.0,
    )


def walk_to(
    toon: Any,
    x_start: float,
    x_end: float,
    f_start: int,
    f_end: int,
    stride_frames: int = 10,
    dir_: Optional[int] = None,
    base_y: float = 0.0,
    base_z: float = 0.0,
) -> None:
    """2-bone IK walk cycle with bob and clean settle back to turn=0 straight legs on arrival."""
    f0 = int(f_start)
    f1 = max(f0 + 4, int(f_end))
    d_sign = int(dir_) if dir_ is not None else (1 if x_end >= x_start else -1)

    def _root_at(f: float) -> Tuple[float, float, float]:
        if f <= f0:
            return (float(x_start), float(base_y), float(base_z))
        if f >= f1:
            return (float(x_end), float(base_y), float(base_z))
        u = (f - f0) / float(f1 - f0)
        us = u * u * (3.0 - 2.0 * u)
        return (_lerp(float(x_start), float(x_end), us), float(base_y), float(base_z))

    toon.root_fn = _root_at

    # Anticipation lean into step
    toon.key(f0, turn=0.0, dir=float(d_sign), squash=0.98, lean=0.0, lLx=-0.30, lLy=0.0, lRx=0.30, lRy=0.0)
    f_go = min(f1 - 2, f0 + 2)
    sf = max(6, int(stride_frames))

    for f in range(f_go, f1 - 2, 2):
        phase = ((f - f_go) / float(sf)) * math.tau
        s_wave = math.sin(phase)
        c_wave = math.cos(phase)
        lift_l = max(0.0, math.sin(phase)) * 0.22
        lift_r = max(0.0, -math.sin(phase)) * 0.22
        toon.key(
            f,
            turn=0.55,
            dir=float(d_sign),
            hop=abs(c_wave) * 0.05,
            squash=1.0 - 0.03 * abs(s_wave),
            lean=4.0 * d_sign,
            lLx=-0.12 + 0.42 * c_wave,
            lLy=lift_l,
            lRx=0.12 - 0.42 * c_wave,
            lRy=lift_r,
            aLx=-0.42 - 0.35 * c_wave,
            aLy=1.15 + max(0.0, -c_wave) * 0.18,
            aRx=0.42 + 0.35 * c_wave,
            aRy=1.15 + max(0.0, c_wave) * 0.18,
        )

    # Settle cleanly onto straight front-facing legs on arrival (abs(turn) < 0.05)
    f_arr = max(f_go + 1, f1 - 3)
    toon.key(f_arr, turn=0.12, lean=2.0 * d_sign, squash=0.97, hop=0.0, lLx=-0.28, lLy=0.0, lRx=0.28, lRy=0.0)
    toon.key(f1, turn=0.0, dir=float(d_sign), lean=0.0, squash=1.0, hop=0.0,
             lLx=-0.28, lLy=0.0, lRx=0.28, lRy=0.0, aLx=-0.65, aLy=1.15, aRx=0.65, aRy=1.15)


def crouch_and_work(
    toon: Any,
    target_pos: Sequence[float],
    side: str = "R",
    f_start: int = 1,
    f_end: int = 48,
    scrub_cycles: int = 4,
    reach_radius: float = 0.08,
    rise_at_end: bool = False,
) -> None:
    """Bend knees, crouch toward low target_pos, and drive cyclic scrubbing IK hand motion."""
    f0 = int(f_start)
    f1 = max(f0 + 8, int(f_end))
    tx, ty, tz = float(target_pos[0]), float(target_pos[1]), float(target_pos[2])
    s = side.upper()
    sg = 1.0 if s == "R" else -1.0
    toon.free_grab = True

    def _scrub_target(f: float) -> Tuple[float, float, float]:
        u = max(0.0, min(1.0, (f - (f0 + 3)) / max(1.0, float(f1 - f0 - 6))))
        ang = u * max(1, int(scrub_cycles)) * math.tau
        return (
            tx + reach_radius * math.cos(ang),
            ty - 0.04,
            tz + reach_radius * 0.6 * math.sin(ang * 2.0),
        )

    toon.grab[s] = _scrub_target

    # Anticipation lift -> crouched work -> optional rise
    toon.key(f0, squash=1.03, hop=0.02, turn=0.0, lean=0.0, look=-1.0, **{"g" + s: 0.0})
    f_dn = f0 + 4
    toon.key(f_dn, squash=0.78, hop=0.0, turn=0.35, dir=sg, lean=14.0 * sg, tilt=-8.0 * sg, look=-1.0, **{"g" + s: 1.0, "f" + s: 1.0})

    mid_step = max(2, (f1 - f_dn) // max(2, scrub_cycles * 2))
    for f in range(f_dn + mid_step, f1 - 2, mid_step):
        bob = 0.02 * math.sin((f - f_dn) * 0.7)
        toon.key(f, squash=0.78 + bob, lean=(14.0 + bob * 80.0) * sg, look=-1.0, **{"g" + s: 1.0})

    if rise_at_end:
        toon.key(f1 - 2, squash=0.86, lean=5.0 * sg, turn=0.15, **{"g" + s: 0.4})
        toon.key(f1, squash=1.0, lean=0.0, tilt=0.0, turn=0.0, look=0.0, **{"g" + s: 0.0})
    else:
        toon.key(f1, squash=0.80, lean=11.0 * sg, turn=0.32, **{"g" + s: 1.0})


def _prop_half_height(prop_obj: Any, default: float = 0.035) -> float:
    try:
        dims = getattr(prop_obj, "dimensions", None)
        if dims and float(dims[2]) > 0.002:
            return min(0.18, float(dims[2]) * 0.5)
    except Exception:
        pass
    return default


def _orient_toward(toon: Any, target_x: float, f_key: int, turn_amt: float = 0.55) -> float:
    ax = float(toon.root_fn(f_key)[0]) if toon.root_fn else 0.0
    dx = float(target_x) - ax
    d_sign = 1.0 if dx >= -0.02 else -1.0
    look_v = max(-1.6, min(1.6, dx * 2.5)) if abs(dx) >= 0.08 else 0.0
    toon.key(f_key, turn=abs(float(turn_amt)), dir=d_sign, look=round(look_v, 2))
    return d_sign


def reach_and_grab(
    toon: Any,
    prop_obj: Any,
    side: str = "R",
    f_start: int = 1,
    f_grab: int = 8,
    f_release: int = 9999,
    grip_offset: Sequence[float] = (0.0, 0.0, 0.0),
    rot_offset: Sequence[float] = (0.0, 0.0, 0.0),
    controller: Optional[PropGripController] = None,
) -> PropGripController:
    """Orient 3/4 toward prop with front-loaded 4-frame Snap reach -> crisp dead-still hold."""
    f0 = int(f_start)
    fg = max(f0 + 4, int(f_grab))
    f_snap = min(fg, f0 + 4)
    s = side.upper()
    toon.free_grab = True
    p_rest = tuple(float(v) for v in prop_obj.location)
    d_sign = _orient_toward(toon, p_rest[0], f0, turn_amt=0.55)
    toon.grab[s] = lambda _f, pt=p_rest: pt

    toon.key(f0, lean=-3.0 * d_sign, **{"g" + s: 0.0, "f" + s: 1.0})
    toon.key(f_snap, lean=5.0 * d_sign, **{"g" + s: 0.92, "f" + s: 1.0})
    if fg > f_snap:
        toon.key(fg, lean=5.0 * d_sign, **{"g" + s: 1.0, "f" + s: 1.0})
    return attach_prop_to_hand(
        prop_obj, toon, side=s, f_grab=fg, f_release=f_release,
        grip_offset=grip_offset, rot_offset=rot_offset, controller=controller,
    )


def hold_and_show(
    toon: Any,
    side: str = "R",
    f_start: int = 1,
    f_end: int = 24,
    lift_y: float = 3.2,
    expr: str = "proud",
) -> None:
    """Raise held item proudly toward camera/viewer with crisp torso accent."""
    f0 = int(f_start)
    f1 = max(f0 + 4, int(f_end))
    s = side.upper()
    sg = 1.0 if s == "R" else -1.0
    toon.key(f0, lean=-2.0 * sg, squash=0.98, **{"a" + s + "x": 0.8 * sg, "a" + s + "y": 1.6, "f" + s: 1.0})
    toon.key(f0 + 4, expr=expr, lean=-4.0 * sg, squash=1.03, tilt=5.0 * sg,
             **{"a" + s + "x": 1.05 * sg, "a" + s + "y": float(lift_y), "f" + s: 1.0})
    toon.key(f1, lean=-3.0 * sg, squash=1.0, tilt=3.0 * sg,
             **{"a" + s + "x": 1.0 * sg, "a" + s + "y": float(lift_y), "f" + s: 1.0})


def hand_over(
    giver: Any,
    receiver: Any,
    prop_obj: Any,
    f_start: int,
    f_transfer: int,
    f_end: int,
    giver_side: Optional[str] = None,
    receiver_side: Optional[str] = None,
    grip_offset: Sequence[float] = (0.0, 0.0, 0.0),
) -> PropGripController:
    """Reach giver & receiver hands smoothly to exact shared midpoint and transfer prop cleanly."""
    from mathutils import Vector

    f0 = int(f_start)
    ft = max(f0 + 3, int(f_transfer))
    f1 = max(ft + 3, int(f_end))

    gx0 = (giver.root_fn(f0)[0] if giver.root_fn else 0.0)
    rx0 = (receiver.root_fn(f0)[0] if receiver.root_fn else 0.0)
    # Screen-facing characters: L reaches left (-X), R reaches right (+X)
    gs = giver_side.upper() if giver_side else ("L" if gx0 >= rx0 else "R")
    rs = receiver_side.upper() if receiver_side else ("R" if gx0 >= rx0 else "L")

    _orient_toward(giver, rx0, f0, turn_amt=0.55)
    _orient_toward(receiver, gx0, f0, turn_amt=0.55)

    giver.free_grab = True
    receiver.free_grab = True

    def _midpoint(f: float):
        ga = Vector(giver.root_fn(f)) if giver.root_fn else Vector((0.0, 0.0, 0.0))
        ra = Vector(receiver.root_fn(f)) if receiver.root_fn else Vector((0.0, 0.0, 0.0))
        mid = (ga + ra) * 0.5
        return (float(mid.x), float(mid.y) - 0.08, float(mid.z) + 1.08)

    giver.grab[gs] = _midpoint
    receiver.grab[rs] = _midpoint

    # Rick 'The Snap': 85% front-loaded reach in 4 frames -> exact transfer at ft -> 4f crisp retract & dead-still hold
    f_g_snap = min(ft, f0 + 4)
    f_r_snap = min(f1, ft + 4)
    giver.key(f0, **{"g" + gs: 0.3, "f" + gs: 1.0})
    giver.key(f_g_snap, lean=6.0, **{"g" + gs: 0.94, "f" + gs: 1.0})
    giver.key(ft, lean=6.0, **{"g" + gs: 1.0, "f" + gs: 1.0})
    giver.key(f_r_snap, lean=0.0, **{"g" + gs: 0.0})
    if f1 > f_r_snap:
        giver.key(f1, lean=0.0, **{"g" + gs: 0.0})

    receiver.key(max(f0, ft - 4), lean=0.0, **{"g" + rs: 0.0, "f" + rs: 1.0})
    receiver.key(ft, lean=-5.0, **{"g" + rs: 1.0, "f" + rs: 1.0})
    receiver.key(f_r_snap, lean=0.0, **{"g" + rs: 0.35, "f" + rs: 1.0})
    if f1 > f_r_snap:
        receiver.key(f1, lean=0.0, **{"g" + rs: 0.35, "f" + rs: 1.0})

    ctrl = PropGripController(prop_obj)
    ctrl.add_grip(giver, side=gs, f_grab=f0, f_release=ft - 1, grip_offset=grip_offset)
    ctrl.add_grip(receiver, side=rs, f_grab=ft, f_release=f1, grip_offset=grip_offset)
    return ctrl


def slam_on_surface(
    toon: Any,
    prop_obj: Any,
    surface_z: float,
    side: str = "R",
    f_start: int = 1,
    f_impact: int = 10,
    drop_xy: Optional[Tuple[float, float]] = None,
) -> PropGripController:
    """Rick 'The Snap' slam: 3f wind-up -> 4f front-loaded Snap impact -> 4f recoil -> dead-still rest hold."""
    fi = max(4, int(f_impact))
    f_wind = max(1, fi - 3)
    f0 = max(1, min(int(f_start), fi - 6))
    s = side.upper()
    sg = 1.0 if s == "R" else -1.0
    ax0, ay0, az0 = (toon.root_fn(f0) if toon.root_fn else (0.0, 0.0, 0.0))
    px0, py0, _pz0 = (float(prop_obj.location[0]), float(prop_obj.location[1]), float(prop_obj.location[2]))
    tx, ty = drop_xy if drop_xy is not None else (px0, py0)
    half_h = _prop_half_height(prop_obj, default=0.028)
    contact_z = float(surface_z) + half_h

    d_sign = _orient_toward(toon, tx, f0, turn_amt=0.55)
    toon.free_grab = True

    # Max natural IK arm length from toonrig: ARM = (0.78, 0.72) -> 1.50 * toon.u; clamp strictly <= 0.92 * max
    u_unit = float(getattr(toon, "u", 0.28))
    max_arm_world = 0.92 * 1.50 * u_unit

    def _clamp_arm_world(px: float, py: float, pz: float, lean_deg: float, dx_hu: float) -> Tuple[float, float, float]:
        sh_x = ax0 + (dx_hu + math.sin(math.radians(lean_deg)) * 2.2) * u_unit * 0.70
        sh_y = ay0 + (dy_s := max(0.0, (ty - ay0) * 0.25)) * 0.55
        sh_z = az0 + 3.65 * u_unit
        vx, vy, vz = px - sh_x, py - sh_y, pz - sh_z
        dist = math.sqrt(vx * vx + vy * vy + vz * vz)
        if dist > max_arm_world and dist > 1e-6:
            k = max_arm_world / dist
            return (sh_x + vx * k, sh_y + vy * k, sh_z + vz * k)
        return (px, py, pz)

    def _slam_hand_world(f: float) -> Tuple[float, float, float]:
        if f <= f_wind:
            u = max(0.0, min(1.0, (f - f0) / max(1.0, float(f_wind - f0))))
            us = 1.0 - (1.0 - u) ** 2.2
            raw_x = _lerp(ax0 + 0.14 * d_sign, ax0 + 0.10 * d_sign, us)
            raw_y = _lerp(ay0 + 0.12, ty * 0.45 + ay0 * 0.55, us)
            raw_z = _lerp(az0 + 0.98, contact_z + 0.34, us)
            return _clamp_arm_world(raw_x, raw_y, raw_z, -4.0 * d_sign, 0.0)
        u = max(0.0, min(1.0, (f - f_wind) / max(1.0, float(fi - f_wind))))
        # Snap: 85% of downward strike covered early into impact; wrist lands cleanly at prop top (no overshoot)
        u_snap = min(1.0, 1.0 - (1.0 - u) ** 2.6)
        raw_x = _lerp(ax0 + 0.10 * d_sign, tx, u_snap)
        raw_y = _lerp(ty * 0.45 + ay0 * 0.55, ty, u_snap)
        raw_z = max(contact_z, _lerp(contact_z + 0.34, contact_z, u_snap))
        lean_now = _lerp(-4.0 * d_sign, 12.5 * d_sign, u_snap)
        dx_now = _lerp(0.0, 0.18 * d_sign, u_snap)
        return _clamp_arm_world(raw_x, raw_y, raw_z, lean_now, dx_now)

    toon.grab[s] = _slam_hand_world

    # Keep both feet planted flat on floor Z=0; squash >= 0.92 preserves upright standing legs
    plant_legs = dict(lLx=-0.22, lLy=0.0, lRx=0.22, lRy=0.0, hop=0.0)
    toon.key(f0, squash=1.0, lean=0.0, dx=0.0, turn=0.55, dir=d_sign, **plant_legs, **{"g" + s: 0.75, "f" + s: 1.0})
    toon.key(f_wind, squash=1.02, lean=-4.0 * d_sign, dx=-0.04 * d_sign, turn=0.55, dir=d_sign, **plant_legs, **{"g" + s: 1.0, "f" + s: 1.0})
    toon.key(fi, squash=0.92, lean=12.5 * d_sign, dx=0.18 * d_sign, turn=0.55, dir=d_sign, **plant_legs, **{"g" + s: 1.0, "f" + s: 1.0})
    # 4-frame front-loaded settle -> crisp dead-still rest hold (both hands cleanly outside torso)
    f_rest = fi + 4
    rest_pose = dict(squash=1.0, lean=0.0, dx=0.0, turn=0.55, dir=d_sign, **plant_legs,
                     **{"g" + s: 0.0, "a" + s + "x": _rest_arm_x(toon, s, 0.42), "a" + s + "y": 1.18, "f" + s: 1.0})
    toon.key(f_rest, **rest_pose)
    toon.key(f_rest + 10, **rest_pose)

    ctrl = attach_prop_to_hand(prop_obj, toon, side=s, f_grab=f0, f_release=fi - 1)
    slam_fn = animate_slam(prop_obj, surface_z=contact_z, f_impact=fi, drop_height=0.22, recoil_z=0.02, xy=(tx, ty), keyframe=False)
    ctrl.add_physics_after(fi, slam_fn)
    return ctrl


def point_at(toon: Any, target_pos: Sequence[float], side: str = "R", f_start: int = 1, f_end: int = 18) -> None:
    """Front-loaded 4-frame Snap point gesture -> dead-still hold -> crisp retract."""
    f0, f1 = int(f_start), max(int(f_start) + 6, int(f_end))
    f_snap = min(f1 - 2, f0 + 4)
    f_hold_end = max(f_snap, f1 - 4)
    s = side.upper()
    tp = (float(target_pos[0]), float(target_pos[1]), float(target_pos[2]))
    d_sign = _orient_toward(toon, tp[0], f0, turn_amt=0.55)
    toon.free_grab = True
    toon.grab[s] = lambda _f, p=tp: p
    toon.key(f0, lean=-2.0 * d_sign, **{"g" + s: 0.0, "f" + s: 1.0})
    toon.key(f_snap, lean=7.0 * d_sign, tilt=-4.0 * d_sign, **{"g" + s: 1.0, "f" + s: 1.0})
    if f_hold_end > f_snap:
        toon.key(f_hold_end, lean=7.0 * d_sign, tilt=-4.0 * d_sign, **{"g" + s: 1.0, "f" + s: 1.0})
    toon.key(f1, lean=0.0, tilt=0.0, **{"g" + s: 0.0})


def double_take(toon: Any, f_start: int = 1, f_peak: int = 6, f_end: int = 16, look_dir: float = 1.5, expr: str = "surprised") -> None:
    """Crisp 4-frame Snap double-take -> quick settle -> dead-still hold."""
    f0, f1 = int(f_start), max(int(f_start) + 8, int(f_end))
    f_snap = min(f1 - 4, f0 + 4)
    f_settle = min(f1, f_snap + 4)
    toon.key(f0, look=0.0, tilt=0.0, hop=0.0, squash=1.0)
    toon.key(f_snap, expr=expr, look=float(look_dir), tilt=-9.0, hop=0.14, squash=1.08, aLx=-0.88, aLy=2.15, aRx=0.88, aRy=2.15)
    settle_pose = dict(
        expr=expr, look=float(look_dir), tilt=-2.0, hop=0.0, squash=1.0,
        aLx=_rest_arm_x(toon, "L", 0.34), aLy=2.55, aRx=_rest_arm_x(toon, "R", 0.34), aRy=2.55,
    )
    toon.key(f_settle, **settle_pose)
    if f1 > f_settle:
        toon.key(f1, **settle_pose)


def shrug(toon: Any, f_start: int = 1, f_end: int = 18, expr: str = "worried") -> None:
    """4-frame Snap shrug -> brief hold -> dead-still rest."""
    f0, f1 = int(f_start), max(int(f_start) + 8, int(f_end))
    f_snap = min(f1 - 4, f0 + 4)
    f_settle = min(f1, f_snap + 5)
    toon.key(f0, squash=0.96, aLx=-0.52, aLy=1.12, aRx=0.52, aRy=1.12)
    toon.key(f_snap, expr=expr, squash=1.03, tilt=6.0, aLx=-1.05, aLy=2.05, aRx=1.05, aRy=2.05, fL=1.0, fR=1.0)
    rest = dict(squash=1.0, tilt=0.0, aLx=-0.52, aLy=1.15, aRx=0.52, aRy=1.15)
    toon.key(f_settle, **rest)
    if f1 > f_settle:
        toon.key(f1, **rest)


def slump_defeat(toon: Any, f_start: int = 1, f_end: int = 24, expr: str = "sad") -> None:
    f0, f1 = int(f_start), max(int(f_start) + 6, int(f_end))
    f_snap = min(f1, f0 + 5)
    toon.key(f0, squash=1.0, hdy=0.0, tilt=0.0)
    hold = dict(expr=expr, squash=0.92, hdy=-0.11, tilt=-11.0, lean=4.0, aLx=-0.52, aLy=0.80, aRx=0.52, aRy=0.80)
    toon.key(f_snap, **hold)
    if f1 > f_snap:
        toon.key(f1, **hold)


def celebrate_hop(toon: Any, f_start: int = 1, f_end: int = 18, expr: str = "happy") -> None:
    f0, f1 = int(f_start), max(int(f_start) + 6, int(f_end))
    fa = f0 + 3
    fp = min(f1 - 3, f0 + 7)
    toon.key(f0, squash=1.0, hop=0.0)
    toon.key(fa, squash=0.88, hop=0.0, aLx=-0.55, aLy=1.05, aRx=0.55, aRy=1.05)
    toon.key(fp, expr=expr, squash=1.06, hop=0.35, tilt=6.0, aLx=-1.00, aLy=3.4, aRx=1.00, aRy=3.4, fL=1.0, fR=1.0)
    toon.key(f1, expr=expr, squash=1.0, hop=0.0, tilt=0.0, aLx=-0.52, aLy=1.15, aRx=0.52, aRy=1.15)


def react_listen(
    toon: Any,
    f_start: int = 1,
    f_end: int = 24,
    look_dir: float = -1.2,
    expr: Optional[str] = None,
    jolt_deg: float = 3.0,
) -> None:
    """4-frame Snap listener beat (neutral -> 4f brow pop + 3-deg jolt -> dart & dead-still hold)."""
    f0 = int(f_start)
    f1 = max(f0 + 8, int(f_end))
    f_pop = f0 + 3
    f_dart = min(f1 - 2, f0 + 6)
    f_back = min(f1, f_dart + 3)

    base_kw: Dict[str, Any] = {"brow_lift": 0.0, "ew": 0.0, "tilt": 0.0, "squash": 1.0, "look": 0.0}
    pop_kw: Dict[str, Any] = {
        "brow_lift": 0.38,
        "ew": 0.22,
        "tilt": float(jolt_deg),
        "squash": 1.03,
        "look": round(float(look_dir), 2),
    }
    if expr:
        pop_kw["expr"] = expr
    toon.key(f0, **base_kw)
    toon.key(f_pop, **pop_kw)
    toon.key(f_dart, brow_lift=0.22, ew=0.14, tilt=float(jolt_deg) * 0.4, squash=1.01, look=round(float(look_dir), 2))
    rest = dict(brow_lift=0.0, ew=0.0, tilt=0.0, squash=1.0, look=0.0)
    toon.key(f_back, **rest)
    if f1 > f_back:
        toon.key(f1, **rest)
