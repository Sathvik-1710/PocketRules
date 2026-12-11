"""4-shot camera grammar wrapping camlib.EaseTurn for both short (9:16) and long (16:9)."""
from __future__ import annotations

import math
import os
import sys
from typing import Any, Dict, Optional, Tuple

CORE_DIR = os.path.dirname(os.path.abspath(__file__))
if CORE_DIR not in sys.path:
    sys.path.insert(0, CORE_DIR)

import camlib

VALID_CAM_TYPES = ("ESTABLISH", "MEDIUM_2SHOT", "CLOSEUP_REACT", "MACRO_INSERT")
VALID_MOVES = ("snap_zoom", "arc_drift", "drift", "push_in", "pull_out", "punch_in", "whip_pan", "static_punch")


def _anchor_loc(anchor: Any) -> Tuple[float, float, float]:
    if hasattr(anchor, "location"):
        return tuple(float(v) for v in anchor.location)
    if isinstance(anchor, dict) and "loc" in anchor:
        return tuple(float(v) for v in anchor["loc"])
    return tuple(float(v) for v in anchor)


def _anchor_forward_target(anchor: Any, fallback_target=(0.0, 0.2, 1.05)) -> Tuple[float, float, float]:
    from mathutils import Vector

    if hasattr(anchor, "matrix_world"):
        pos = anchor.matrix_world.translation.copy()
        fwd = (anchor.rotation_euler.to_quaternion() @ Vector((0.0, 0.0, -1.0))).normalized()
        tgt = pos + fwd * 2.5
        return (float(tgt.x), float(tgt.y), float(tgt.z))
    return tuple(float(v) for v in fallback_target)


def _pick_cam_anchor(cam_type: str, anchors: Dict[str, Any], target_actor: str = "A") -> Any:
    if cam_type == "ESTABLISH":
        return anchors["CAM_ESTABLISH"]
    if cam_type == "MEDIUM_2SHOT":
        return anchors["CAM_MEDIUM_2SHOT"]
    if cam_type == "CLOSEUP_REACT":
        key = f"CAM_CLOSEUP_{target_actor.upper()}"
        return anchors.get(key) or anchors["CAM_CLOSEUP_A"]
    if cam_type == "MACRO_INSERT":
        return anchors["CAM_MACRO"]
    raise ValueError(f"Unsupported cam_type {cam_type!r}; expected one of {VALID_CAM_TYPES}")


def place_shot(
    scene: Any,
    cam_type: str,
    anchors: Dict[str, Any],
    fmt: str = "short",
    f_start: int = 1,
    f_end: int = 72,
    move: str = "arc_drift",
    target_actor: str = "A",
    midpoint_override: Optional[Tuple[float, float, float]] = None,
    lens_scale: float = 1.0,
    f_sync: Optional[int] = None,
) -> Dict[str, Any]:
    """Configure and keyframe scene.camera across `f_start..f_end` for shot grammar & aspect ratio."""
    import bpy
    from mathutils import Vector

    if cam_type not in VALID_CAM_TYPES:
        raise ValueError(f"Unknown cam_type {cam_type!r}; expected one of {VALID_CAM_TYPES}")
    if move not in VALID_MOVES:
        raise ValueError(f"Unknown move {move!r}; expected one of {VALID_MOVES}")
    if fmt not in ("short", "long"):
        raise ValueError(f"Unknown fmt {fmt!r}; expected 'short' or 'long'")

    cam_obj = scene.camera
    if cam_obj is None:
        cam_data = bpy.data.cameras.new("ShotCam")
        cam_obj = bpy.data.objects.new("ShotCam", cam_data)
        scene.collection.objects.link(cam_obj)
        scene.camera = cam_obj

    anc = _pick_cam_anchor(cam_type, anchors, target_actor=target_actor)
    base_loc = Vector(_anchor_loc(anc))
    base_lens = float(anc.get("lens", 48.0) if hasattr(anc, "get") else 48.0)

    # Resolve focus target cleanly from actor/prop anchor or camera forward vector
    if midpoint_override is not None:
        target = Vector(midpoint_override)
    elif cam_type == "MACRO_INSERT" and "PROP_HERO" in anchors:
        target = Vector(_anchor_loc(anchors["PROP_HERO"]))
    elif cam_type == "CLOSEUP_REACT":
        a_key = f"ACTOR_{target_actor.upper()}"
        if a_key in anchors:
            al = Vector(_anchor_loc(anchors[a_key]))
            target = Vector((al.x, al.y, al.z + 1.38))
        else:
            target = Vector(_anchor_forward_target(anc))
    elif cam_type == "MEDIUM_2SHOT" and "ACTOR_A" in anchors and "ACTOR_B" in anchors:
        a = Vector(_anchor_loc(anchors["ACTOR_A"]))
        b = Vector(_anchor_loc(anchors["ACTOR_B"]))
        mid = (a + b) * 0.5
        target = Vector((mid.x, mid.y, mid.z + 1.02))
    else:
        target = Vector(_anchor_forward_target(anc))

    # Format adaptation:
    # Blender 'AUTO' keeps 36mm along the longest frame edge:
    # - short (1080x1920): horizontal span = 20.25mm (narrow), vertical = 36mm
    # - long  (1920x1080): horizontal span = 36mm (wide),   vertical = 20.25mm (shorter)
    cam_obj.data.sensor_fit = "AUTO"
    cam_obj.data.sensor_width = 36.0
    if fmt == "short":
        if cam_type == "ESTABLISH":
            fmt_lens_factor = 0.84
        elif cam_type == "MEDIUM_2SHOT":
            fmt_lens_factor = 0.60
        elif cam_type == "MACRO_INSERT":
            fmt_lens_factor = 0.76
        else:
            fmt_lens_factor = 0.94
    else:
        fmt_lens_factor = 0.70 if cam_type in ("ESTABLISH", "MEDIUM_2SHOT", "MACRO_INSERT") else 0.78

    lens0 = max(18.0, min(110.0, base_lens * fmt_lens_factor * float(lens_scale)))
    view_vec = target - base_loc
    dist = max(0.35, view_vec.length)
    fwd = view_vec.normalized()

    # Ensure comfortable portrait distance & framing width for CLOSEUP_REACT so hair/shoulders never crop
    if cam_type == "CLOSEUP_REACT":
        min_dist = 2.05 if fmt == "short" else 1.75
        if dist < min_dist:
            base_loc = target - fwd * min_dist
            dist = min_dist
        if fmt == "short":
            # Target horizontal span ~1.22m (keeping 0.46m head+hair cleanly left of the right 16% UI rail)
            max_lens_short = max(24.0, (dist * 20.25) / 1.22)
            lens0 = min(lens0, max_lens_short)

    right = fwd.cross(Vector((0.0, 0.0, 1.0))).normalized() if abs(fwd.z) < 0.98 else Vector((1.0, 0.0, 0.0))

    # v7.1 Safe-Zone Framing Rules for 9:16 Vertical Shorts
    if fmt == "short":
        h_vis = dist * (36.0 / lens0)
        w_vis = dist * (20.25 / lens0)
        if cam_type == "MACRO_INSERT":
            # Frame hero prop cleanly in upper ~58% (bottom strictly above y=65% caption band)
            z_shift = -0.15 * h_vis
            base_loc = Vector((base_loc.x, base_loc.y, base_loc.z + z_shift))
            target = Vector((target.x, target.y, target.z + z_shift))
        elif cam_type == "CLOSEUP_REACT":
            # Bias subject left of center (~37% horizontal, well clear of right 16% rail) and lift above captions
            z_shift = -0.07 * h_vis
            shift = right * (0.13 * w_vis) + Vector((0.0, 0.0, z_shift))
            base_loc = base_loc + shift
            target = target + shift

    # Recompute forward/right after safe-zone adjustments
    view_vec = target - base_loc
    dist = max(0.35, view_vec.length)
    fwd = view_vec.normalized()
    right = fwd.cross(Vector((0.0, 0.0, 1.0))).normalized() if abs(fwd.z) < 0.98 else Vector((1.0, 0.0, 0.0))
    up_v = right.cross(fwd).normalized()

    f_a = int(f_start)
    f_b = max(f_a + 1, int(f_end))

    # Motion endpoints evaluated with camlib.EaseTurn (03_CAMERA_GRAMMAR: 15-22% travel, ~40% velocity peak)
    lat_amp = max(0.06, min(0.22, dist * 0.075))
    f_peak40 = f_a + max(2, int(round((f_b - f_a) * 0.40)))
    if move in ("arc_drift", "drift"):
        loc0 = base_loc - right * lat_amp
        loc_mid = base_loc + fwd * (dist * 0.08) + up_v * (lat_amp * 0.25)
        loc1 = base_loc + right * lat_amp + fwd * (dist * 0.16)
        ease = camlib.EaseTurn([
            (f_a, loc0, target, lens0),
            (f_peak40, loc_mid, target, min(115.0, lens0 * 1.07)),
            (f_b, loc1, target, min(118.0, lens0 * 1.15)),
        ])
        l0, l1 = lens0, min(118.0, lens0 * 1.15)
    elif move == "snap_zoom":
        # Snappy 4-frame +22% punch (+26% overshoot -> +22% settle + slow creep), synced to f_sync when provided
        f_trig = int(f_sync) if (f_sync is not None and f_a < int(f_sync) <= f_b) else (f_a + 4)
        f_peak = min(f_b - 1, max(f_a + 2, f_trig))
        f_kick = max(f_a, f_peak - 4)
        f_settle = min(f_b, f_peak + 3)
        loc_peak = base_loc + fwd * (dist * 0.12)
        loc_end = base_loc + fwd * (dist * 0.18)
        l_peak = min(122.0, lens0 * 1.26)
        l_settle = min(118.0, lens0 * 1.22)
        l_end = min(120.0, lens0 * 1.24)
        nodes = [(f_a, base_loc, target, lens0)]
        if f_kick > f_a:
            nodes.append((f_kick, base_loc + fwd * (dist * 0.02), target, lens0 * 1.02))
        nodes.append((f_peak, loc_peak, target, l_peak))
        if f_settle > f_peak:
            nodes.append((f_settle, loc_peak, target, l_settle))
        if f_b > f_settle:
            nodes.append((f_b, loc_end, target, l_end))
        ease = camlib.EaseTurn(nodes)
        l0, l1 = lens0, l_end
    elif move == "punch_in":
        f_punch = min(f_b - 1, f_a + max(3, int(round((f_b - f_a) * 0.16))))
        loc_p = base_loc + fwd * (dist * 0.12)
        loc_end = base_loc + fwd * (dist * 0.19)
        l_p = min(116.0, lens0 * 1.15)
        l_end = min(120.0, lens0 * 1.20)
        ease = camlib.EaseTurn([
            (f_a, base_loc, target, lens0),
            (f_punch, loc_p, target, l_p),
            (f_b, loc_end, target, l_end),
        ])
        l0, l1 = lens0, l_end
    elif move == "push_in":
        # 18% compound push-in peaking at ~40% of shot with slow settle creep
        loc0 = base_loc - right * (lat_amp * 0.45)
        loc_mid = base_loc + fwd * (dist * 0.12)
        loc1 = base_loc + fwd * (dist * 0.20) + right * (lat_amp * 0.35)
        l0, l1 = lens0, min(118.0, lens0 * 1.16)
        ease = camlib.EaseTurn([
            (f_a, loc0, target, l0),
            (f_peak40, loc_mid, target, min(115.0, lens0 * 1.10)),
            (f_b, loc1, target, l1),
        ])
    elif move == "pull_out":
        # 18% pull-back reveal peaking at ~40% of shot
        loc0 = base_loc + fwd * (dist * 0.14) + right * (lat_amp * 0.40)
        loc_mid = base_loc - fwd * (dist * 0.04)
        loc1 = base_loc - fwd * (dist * 0.18) - right * (lat_amp * 0.45)
        l0, l1 = min(116.0, lens0 * 1.12), max(24.0, lens0 * 0.92)
        ease = camlib.EaseTurn([
            (f_a, loc0, target, l0),
            (f_peak40, loc_mid, target, lens0),
            (f_b, loc1, target, l1),
        ])
    elif move == "whip_pan":
        # Tight 3-frame whip sweep landing on an exact 1-frame hard stop before subtle creep
        loc0 = base_loc - right * (dist * 0.36)
        loc1 = base_loc
        tgt0 = target - right * (dist * 0.54)
        tgt1 = target
        l0, l1 = lens0, min(118.0, lens0 * 1.05)
        f_land = min(f_b - 2, f_a + 3)
        f_stop = min(f_b - 1, f_land + 1)
        ease = camlib.EaseTurn([
            (f_a, loc0, tgt0, l0),
            (f_land, loc1, tgt1, lens0),
            (f_stop, loc1, tgt1, lens0),
            (f_b, loc1 + fwd * (dist * 0.06), tgt1, l1),
        ])
    else:  # static_punch (subtle continuous parallax)
        loc0 = base_loc
        loc1 = base_loc + fwd * (dist * 0.06)
        l0, l1 = lens0, lens0 * 1.04
        ease = camlib.EaseTurn([(f_a, loc0, target, l0), (f_b, loc1, target, l1)])

    # Depth of Field: f-stop ~3.6 on CLOSEUP_REACT, ~5.6 on ESTABLISH/MEDIUM_2SHOT (background depth separation), deep crisp on MACRO_INSERT
    dof = getattr(cam_obj.data, "dof", None)
    use_scene_dof = (cam_type in ("CLOSEUP_REACT", "ESTABLISH", "MEDIUM_2SHOT")) and (dof is not None)
    if dof is not None:
        dof.use_dof = bool(use_scene_dof)
        if cam_type == "CLOSEUP_REACT":
            dof.aperture_fstop = 3.6
        elif cam_type in ("ESTABLISH", "MEDIUM_2SHOT"):
            dof.aperture_fstop = 5.6
        else:
            dof.aperture_fstop = 16.0
        dof.focus_distance = float(dist)
        dof.keyframe_insert("use_dof", frame=f_a)
        dof.keyframe_insert("aperture_fstop", frame=f_a)
        dof.keyframe_insert("focus_distance", frame=f_a)

    # Keyframe every frame smoothly (step=1 around fast whip/snap/push frames)
    step = 1 if (f_b - f_a) <= 48 else 2
    frames_to_key = sorted(set(list(range(f_a, f_b + 1, step)) + [f_a, f_b]))
    cam_obj.rotation_mode = "QUATERNION"
    for f in frames_to_key:
        loc_f, tgt_f, lens_f = ease.at(f)
        cam_obj.location = loc_f
        cam_obj.rotation_quaternion = (tgt_f - loc_f).to_track_quat("-Z", "Y")
        cam_obj.data.lens = lens_f
        cam_obj.keyframe_insert("location", frame=f)
        cam_obj.keyframe_insert("rotation_quaternion", frame=f)
        cam_obj.data.keyframe_insert("lens", frame=f)
        if dof is not None and use_scene_dof:
            dof.focus_distance = max(0.35, float((tgt_f - loc_f).length))
            dof.keyframe_insert("focus_distance", frame=f)

    # Record 4 whip smear frames on scene so render loop toggles camera motion blur cleanly only during whips
    if move == "whip_pan":
        if hasattr(scene.render, "motion_blur_shutter"):
            scene.render.motion_blur_shutter = 0.45
        wfs = set(scene.get("_whip_frames", []))
        for wf in range(f_a, min(f_b, f_a + 4) + 1):
            wfs.add(int(wf))
        scene["_whip_frames"] = sorted(wfs)

    # Set initial frame cleanly
    loc_i, tgt_i, lens_i = ease.at(f_a)
    cam_obj.location = loc_i
    cam_obj.rotation_quaternion = (tgt_i - loc_i).to_track_quat("-Z", "Y")
    cam_obj.data.lens = lens_i

    return {
        "cam_type": cam_type,
        "fmt": fmt,
        "move": move,
        "lens0": round(l0, 2),
        "lens1": round(l1, 2),
        "frames": (f_a, f_b),
        "target": (round(target.x, 3), round(target.y, 3), round(target.z, 3)),
    }


def add_impact_shake(
    cam_obj: Any,
    f_impact: int,
    intensity: float = 0.035,
    duration: int = 5,
) -> list:
    """Overlay decaying high-frequency impact shake onto `cam_obj` over [f_impact..f_impact+duration]."""
    import bpy
    from mathutils import Quaternion, Vector

    sc = bpy.context.scene
    cur_f = sc.frame_current
    f0 = max(1, int(f_impact))
    dur = max(2, int(duration))
    base_locs = {}
    base_rots = {}
    cam_obj.rotation_mode = "QUATERNION"
    for k in range(dur + 1):
        fk = f0 + k
        sc.frame_set(fk)
        base_locs[fk] = cam_obj.location.copy()
        base_rots[fk] = cam_obj.rotation_quaternion.copy()

    q0 = base_rots[f0]
    right_v = (q0 @ Vector((1.0, 0.0, 0.0))).normalized()
    up_v = (q0 @ Vector((0.0, 1.0, 0.0))).normalized()
    fwd_v = (q0 @ Vector((0.0, 0.0, -1.0))).normalized()

    keyed = []
    for k in range(dur + 1):
        fk = f0 + k
        decay = (1.0 - (k / float(dur + 1))) ** 1.35 if k < dur else 0.0
        sign = 1.0 if (k % 2 == 0) else -1.0
        dx = sign * float(intensity) * decay * 0.65
        dz = (-1.0 if k == 0 else sign) * float(intensity) * decay
        cam_obj.location = base_locs[fk] + right_v * dx + up_v * dz
        cam_obj.keyframe_insert("location", frame=fk)
        if k < dur:
            cam_obj.rotation_quaternion = Quaternion(fwd_v, sign * 0.012 * decay) @ base_rots[fk]
        else:
            cam_obj.rotation_quaternion = base_rots[fk]
        cam_obj.keyframe_insert("rotation_quaternion", frame=fk)
        keyed.append(fk)

    sc.frame_set(cur_f)
    return keyed
