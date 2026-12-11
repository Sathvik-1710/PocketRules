"""Script-driven v7_blender episode compiler (Gate 2 preview, local_eevee full, cloud_cycles bundle).

Usage (headless Blender 5.3):
    blender -b --factory-startup -P tools/build_episode_v7.py -- <episode_dir> \
        --format short|long --backend local_eevee|cloud_cycles [--preview] [--max-frames N]
"""
from __future__ import annotations

import argparse
import json
import math
import os
import sys
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple

TOOLS_DIR = os.path.dirname(os.path.abspath(__file__))
V7_ROOT = os.path.dirname(TOOLS_DIR)
CORE_DIR = os.path.join(V7_ROOT, "core")
SETS_DIR = os.path.join(V7_ROOT, "sets")
CLOUD_DIR = os.path.join(V7_ROOT, "cloud")
for _p in (V7_ROOT, CORE_DIR, SETS_DIR, CLOUD_DIR):
    if _p not in sys.path:
        sys.path.insert(0, _p)

import bpy
from mathutils import Vector

import actions_kit
import cam_grammar
import cloud_bundle
import macro_kit
import pocket_cast
import prop_physics
import render_profile
import sets_core
import toonparts
import toonrig
import world_dressing

FPS = 24
ACTOR_ANCHOR_SLOTS = ("ACTOR_A", "ACTOR_B", "ACTOR_C")


def _parse_args() -> argparse.Namespace:
    argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    ap = argparse.ArgumentParser(description="Compile and render a v7_blender episode from episode.json")
    ap.add_argument("episode_dir", help="Episode folder containing episode.json and audio/")
    ap.add_argument("--format", default="short", choices=("short", "long"))
    ap.add_argument("--backend", default="local_eevee", choices=("local_eevee", "local_eevee_fast", "cloud_cycles"))
    ap.add_argument("--preview", action="store_true", help="Render 50%% preview frames (1/shot + F1 + Final) for Gate 2")
    ap.add_argument("--max-frames", type=int, default=None, help="Condense/cap total frames for fast smoke renders")
    ap.add_argument("--out-dir", default=None, help="Override frame output directory")
    ap.add_argument("--frames", default=None, help="Optional comma-separated explicit frame list (e.g. 12,24,70,125)")
    return ap.parse_args(argv)


def _compute_shot_timeline(
    shots: List[Dict[str, Any]],
    max_frames: Optional[int],
    vo_frames: Optional[int] = None,
) -> Tuple[List[Tuple[int, int]], int]:
    """Compute inclusive `(f_start, f_end)` per shot, syncing to `vo_frames` when audio exists (or compressing if max_frames < total)."""
    raw_durs = [max(0.4, float(s.get("duration_s", 2.5))) for s in shots]
    total_raw_frames = max(len(shots), int(round(sum(raw_durs) * FPS)))
    base_total = max(len(shots), int(vo_frames)) if (vo_frames and vo_frames > 0) else total_raw_frames
    target_total = min(base_total, int(max_frames)) if (max_frames and max_frames > 0) else base_total
    scale = target_total / float(total_raw_frames)

    spans: List[Tuple[int, int]] = []
    cur = 1
    cum_t = 0.0
    for idx, dur in enumerate(raw_durs):
        cum_t += dur * scale * FPS
        if idx == len(raw_durs) - 1:
            f_end = max(cur, target_total)
        else:
            remaining_shots = len(raw_durs) - idx - 1
            f_end = min(target_total - remaining_shots, max(cur, int(round(cum_t))))
        spans.append((cur, f_end))
        cur = f_end + 1
    return spans, target_total


def _spawn_hero_props(
    set_cfg: Dict[str, Any],
    anchors: Dict[str, Any],
    sc: Any,
    macro_out_dir: Path,
    total_frames: int,
    bvb: Optional[Dict[str, Any]] = None,
    mood: str = "warm_day",
    set_name: str = "",
) -> Dict[str, Any]:
    """Instantiate declarative `world_dressing[set].hero_props`, `bespoke_visual_brief` signature prop, and optional `weather_fx`."""
    props: Dict[str, Any] = {}
    is_cutaway = (set_name == "cutaway_studio")
    base_prop = tuple(float(v) for v in anchors["PROP_HERO"].location) if "PROP_HERO" in anchors else (0.0, 0.0, 0.85)
    bvb_d = bvb if isinstance(bvb, dict) else {}
    sig_desc = "" if is_cutaway else str(bvb_d.get("signature_foreground_prop") or "").strip()
    if sig_desc:
        props["signature_prop"] = world_dressing.build_signature_prop(sig_desc, location=base_prop)

    if not is_cutaway:
        for hp in set_cfg.get("hero_props") or []:
            pid = str(hp.get("id") or f"prop_{len(props)}")
            kind = str(hp.get("kind") or "").lower()
            anc_name = str(hp.get("anchor") or "PROP_HERO")
            loc = tuple(float(v) for v in anchors[anc_name].location) if anc_name in anchors else base_prop
            prm = hp.get("params") or {}
            off = prm.get("offset") or (0.0, 0.0, 0.0)
            if sig_desc and anc_name == "PROP_HERO" and off == (0.0, 0.0, 0.0):
                off = (0.34, 0.06, 0.0)
            loc = (loc[0] + float(off[0]), loc[1] + float(off[1]), loc[2] + float(off[2]))

            if kind == "car_wheel":
                wheel = world_dressing.build_hero_car_wheel(location=loc, with_chalk=bool(prm.get("with_chalk", True)))
                props[pid] = wheel["root"]
                if wheel.get("chalk") is not None:
                    props[f"{pid}_chalk"] = wheel["chalk"]
                    props["chalk"] = wheel["chalk"]
            else:
                props[pid] = world_dressing.build_hero_prop_by_kind(
                    kind, pid, location=loc, params=prm, macro_out_dir=str(macro_out_dir),
                )

    weather = str(set_cfg.get("weather_fx") or "none").lower()
    if weather == "rain" or mood in ("rainy_street", "rainy_porch"):
        world_dressing.add_rain_fx(sc, center=(0.0, -0.2, 1.4), bounds=(3.6, 2.8, 3.0), count=80, f_start=1, f_end=max(2, total_frames))

    return props


def _find_sync_word_sec(
    words_data: List[Dict[str, Any]],
    line_ids: Sequence[str],
    sync_word: str,
) -> Optional[float]:
    """Return exact start timestamp (seconds) of `sync_word` in words.json (preferring shot's line_ids)."""
    import re
    norm = lambda s: re.sub(r"[^a-z0-9']+", "", str(s or "").lower())
    target = norm(sync_word)
    if not target or not words_data:
        return None
    lid_set = {str(x) for x in (line_ids or []) if x}
    if lid_set:
        for w in words_data:
            if str(w.get("line_id") or "") in lid_set and norm(w.get("w") or w.get("word")) == target:
                return float(w.get("s", 0.0))
    for w in words_data:
        if norm(w.get("w") or w.get("word")) == target:
            return float(w.get("s", 0.0))
    return None


def _apply_shot_macro_prop(
    sh: Dict[str, Any],
    anchors: Dict[str, Any],
    macro_out_dir: Path,
    f_start: int,
    f_end: int,
    total_frames: int,
) -> Optional[Any]:
    mp = sh.get("macro_prop")
    if not isinstance(mp, dict):
        return None
    macro_out_dir.mkdir(parents=True, exist_ok=True)
    sid = str(sh.get("id") or f"s_{f_start}")
    kind = str(mp.get("kind") or "receipt").lower()
    loc = tuple(float(v) for v in anchors["PROP_HERO"].location) if "PROP_HERO" in anchors else (0.0, 0.0, 1.15)
    slab = world_dressing.build_hero_prop_by_kind(
        kind, f"Macro_{sid}", location=loc, params=mp, macro_out_dir=str(macro_out_dir),
    )

    # Isolate shot visibility so shot macros appear strictly during [f_start, f_end]
    objs = [slab] if not isinstance(slab, list) else list(slab)
    targets = []
    for ob in objs:
        targets.append(ob)
        targets.extend(list(ob.children))
    for f in range(1, total_frames + 1):
        vis = (f_start <= f <= f_end)
        for obj in targets:
            obj.hide_render = not vis
            obj.hide_viewport = not vis
            obj.keyframe_insert("hide_render", frame=f)
    return slab


def _collect_furniture_aabbs(scene: Any) -> List[Dict[str, Any]]:
    """Collect world-space XY/Z AABBs for solid midground furniture inside Set_Geometry."""
    from mathutils import Vector

    bpy.context.view_layer.update()
    skip_tokens = ("wall", "floor", "ceiling", "base", "crown", "wainscot", "rug", "outside", "win", "fgpost", "fgcol", "fgpillar", "rib", "cord", "shade", "bulb", "halo", "clock", "mug", "pos", "sign", "vase")
    col = bpy.data.collections.get("Set_Geometry")
    objs = list(col.objects) if col is not None else list(scene.objects)
    boxes: List[Dict[str, Any]] = []
    for obj in objs:
        if getattr(obj, "type", None) != "MESH" or not getattr(obj, "bound_box", None):
            continue
        nl = obj.name.lower()
        if any(tok in nl for tok in skip_tokens):
            continue
        pts = [obj.matrix_world @ Vector(c) for c in obj.bound_box]
        xs = [p.x for p in pts]
        ys = [p.y for p in pts]
        zs = [p.z for p in pts]
        x0, x1 = min(xs), max(xs)
        y0, y1 = min(ys), max(ys)
        z0, z1 = min(zs), max(zs)
        if z0 >= 1.15 or z1 <= 0.14:
            continue
        if (x1 - x0) >= 4.5 or (y1 - y0) >= 4.5:
            continue
        boxes.append({
            "name": obj.name,
            "x0": x0, "x1": x1,
            "y0": y0, "y1": y1,
            "z0": z0, "z1": z1,
            "is_surface": ("counter" in nl or "desk" in nl or "lectern" in nl),
        })
    return boxes


def enforce_no_clipping(
    scene: Any,
    toons: Dict[str, toonrig.Toon],
    base_locs: Dict[str, Tuple[float, float, float]],
    cast_defs: List[Dict[str, Any]],
) -> Dict[str, Any]:
    """Push any overlapping actor root cleanly out of furniture bounds and assert 0 intersections."""
    furniture = _collect_furniture_aabbs(scene)
    half_map: Dict[str, float] = {}
    for cdef in cast_defs:
        cid = str(cdef.get("id") or "")
        role = str(cdef.get("role") or "everyday_man")
        sp = toonparts.spec_of(role) if hasattr(toonparts, "spec_of") else {}
        h_m = pocket_cast.role_height(role)
        u = h_m / 6.3
        bw = float(sp.get("bodyw", 0.65))
        half_map[cid] = max(0.30, u * bw * 0.56)

    adjustments: List[Dict[str, Any]] = []
    for cid, t in toons.items():
        ax, ay, az = base_locs[cid]
        req_x = half_map.get(cid, 0.32)
        for _pass in range(4):
            moved = False
            for fb in furniture:
                req_yf = 0.50 if fb["is_surface"] else 0.34
                req_yb = 0.38 if fb["is_surface"] else 0.34
                in_x = (fb["x0"] - req_x) < ax < (fb["x1"] + req_x)
                in_y = (fb["y0"] - req_yf) < ay < (fb["y1"] + req_yb)
                if in_x and in_y:
                    cy = 0.5 * (fb["y0"] + fb["y1"])
                    target_y_front = fb["y0"] - req_yf - 0.02
                    target_y_back = fb["y1"] + req_yb + 0.02
                    old_y = ay
                    ay = target_y_front if ay <= cy else target_y_back
                    adjustments.append({"actor": cid, "furniture": fb["name"], "y_from": round(old_y, 3), "y_to": round(ay, 3)})
                    moved = True
            if not moved:
                break
        new_loc = (ax, ay, az)
        base_locs[cid] = new_loc
        t.root_fn = (lambda _f, p=new_loc: p)

    # Strict final verification pass asserting 0 remaining intersections
    intersections = 0
    for cid in toons:
        ax, ay, _az = base_locs[cid]
        req_x = half_map.get(cid, 0.32)
        for fb in furniture:
            req_yf = 0.50 if fb["is_surface"] else 0.34
            req_yb = 0.38 if fb["is_surface"] else 0.34
            if (fb["x0"] - req_x) < ax < (fb["x1"] + req_x) and (fb["y0"] - req_yf) < ay < (fb["y1"] + req_yb):
                intersections += 1
    assert intersections == 0, f"enforce_no_clipping failed: {intersections} remaining collisions in {base_locs}"
    print(f"[Zero-Clip] Verified 0 actor-furniture intersections ({len(toons)} actors, {len(furniture)} furniture bounds, adjusted={len(adjustments)}).", flush=True)
    return {"intersections": intersections, "furniture_count": len(furniture), "adjustments": adjustments}


def _compile_set_batch(
    ep_dir: Path,
    ep: Dict[str, Any],
    set_name: str,
    shot_indices: List[int],
    shot_spans: List[Tuple[int, int]],
    total_frames: int,
    fmt: str,
    backend: str,
    quality: str,
    dialogue_spans: Dict[str, List[List[float]]],
    words_path: Optional[Path],
    vo_wav_path: Optional[Path],
    preview_mode: bool = False,
    explicit_frames: Optional[List[int]] = None,
) -> Dict[str, Any]:
    """Build/load `set_name`, compile characters/actions/cameras/props, and return scene handles."""
    wd_all = ep.get("world_dressing") or {}
    set_cfg = wd_all.get(set_name) or {}
    bvb = ep.get("bespoke_visual_brief") if isinstance(ep.get("bespoke_visual_brief"), dict) else {}
    mood = str(bvb.get("time_of_day") or set_cfg.get("mood") or ep.get("mood") or "warm_day")
    theme = str(bvb.get("theme") or set_cfg.get("theme") or ep.get("theme") or "").strip() or None
    custom_sign_text = str(bvb.get("custom_sign_text") or "").strip() or None

    # Never load stale baked hero props into set cache; build fresh or load base architectural set
    res = sets_core.get_or_build_set(
        set_name, mood=mood, theme=theme, use_cache=True, rebuild=False, custom_sign_text=custom_sign_text,
    )
    sc = bpy.context.scene
    render_profile.apply_profile(sc, fmt=fmt, backend=backend, quality=quality)
    if preview_mode:
        sc.render.resolution_percentage = 50  # 540x960 short or 960x540 long
    else:
        sc.render.resolution_percentage = 100

    sc.frame_start = 1
    sc.frame_end = total_frames
    anchors = res["anchors"]
    fire = res["mood"]["fire_key"]

    # Ensure a camera exists before spawning Toon rigs
    cam = sc.camera
    if cam is None:
        cam_d = bpy.data.cameras.new("EpisodeCam")
        cam = bpy.data.objects.new("EpisodeCam", cam_d)
        sc.collection.objects.link(cam)
        sc.camera = cam

    # Spawn hero props + weather FX declared in episode.json / bespoke_visual_brief
    macro_dir = ep_dir / "_macro_cache"
    props = _spawn_hero_props(set_cfg, anchors, sc, macro_dir, total_frames, bvb=bvb, mood=mood, set_name=set_name)

    # Ensure all cast actors mapped cleanly to ACTOR_A/B/C
    cast_defs = ep.get("cast") or [{"id": "hero", "role": "everyday_man"}]
    toons: Dict[str, toonrig.Toon] = {}
    base_locs: Dict[str, Tuple[float, float, float]] = {}

    # Compute sensible standing base locations directly from verified set anchors
    counter_top_z = 0.805 if set_name == "store_counter" else (0.82 if set_name == "office_desk" else 0.0)
    words_data = json.loads(words_path.read_text(encoding="utf-8")) if (words_path and words_path.is_file()) else []
    is_cross_table = set_name in ("store_counter", "office_desk") and len(cast_defs) >= 2
    for idx, cdef in enumerate(cast_defs):
        cid = str(cdef.get("id") or f"actor_{idx}")
        role = str(cdef.get("role") or "everyday_man")
        slot = ACTOR_ANCHOR_SLOTS[min(idx, len(ACTOR_ANCHOR_SLOTS) - 1)]
        anc = anchors.get(slot)
        loc = tuple(float(v) for v in anc.location) if anc is not None else (idx * 0.7 - 0.35, -0.70, 0.0)
        base_locs[cid] = loc
        h_m = pocket_cast.role_height(role)
        t = toonrig.Toon(cid, role, h_m, fire, cam, seed=70 + idx, root=lambda _f, p=loc: p)
        # 3/4 cross-counter / cross-desk baseline: ACTOR_A (left) faces right (+1), ACTOR_B (right) faces left (-1)
        if is_cross_table and idx == 0:
            t.key(1, expr="neutral", vis="M", turn=0.55, dir=1.0, look=0.9, squash=1.0)
        elif is_cross_table and idx == 1:
            t.key(1, expr="neutral", vis="M", turn=0.55, dir=-1.0, look=-0.9, squash=1.0)
            actions_kit.counter_rest_pose(t, f_start=1, surface_y_hu=2.75)
        else:
            t.key(1, expr="neutral", vis="M", turn=0.0, dir=1.0, squash=1.0)
        # Auto-wire dialogue lip-sync ONLY for non-narrator speakers in dialogue_spans.json
        if cid in dialogue_spans and words_path and words_path.is_file():
            dspans = [(float(a), float(b)) for a, b in dialogue_spans[cid]]
            scale_t = (total_frames / float(FPS)) / max(1e-6, sum(float(s.get("duration_s", 2.5)) for s in ep.get("shots") or []))
            if scale_t < 0.85:
                # When condensed for --max-frames smoke render, compress speaking spans proportionally so lip-sync stays visible
                dspans = [(max(0.0, a * scale_t), min(total_frames / float(FPS), b * scale_t)) for a, b in dspans]
            audio_arg = str(vo_wav_path) if (vo_wav_path and vo_wav_path.is_file()) else None
            t.speak(dspans, 0.0, str(words_path), audio_path=audio_arg, fps=FPS, nf=total_frames, speaker_role=cid, is_dialogue=True)
        toons[cid] = t

    clip_report = enforce_no_clipping(sc, toons, base_locs, cast_defs)

    controllers: List[prop_physics.PropGripController] = []
    macro_slabs: List[Any] = []
    batch_frames: List[int] = []
    batch_shot_mids: List[int] = []
    gaze_events: List[Tuple[str, int, int, float]] = []  # (actor_id, f_start, f_end, target_x)
    impact_shakes: List[int] = []
    sync_events: List[Dict[str, Any]] = []

    shots = ep.get("shots") or []
    total_script_sec = max(1e-6, sum(float(s.get("duration_s", 2.5)) for s in shots))
    scale_t = (total_frames / float(FPS)) / total_script_sec

    # Schedule automatic eye-gaze whenever a character speaks dialogue
    for spk_id, spans in dialogue_spans.items():
        if spk_id not in base_locs:
            continue
        spk_x = base_locs[spk_id][0]
        for t0_s, t1_s in spans:
            a_s = float(t0_s) * scale_t if scale_t < 0.85 else float(t0_s)
            b_s = float(t1_s) * scale_t if scale_t < 0.85 else float(t1_s)
            fa = max(1, int(round(a_s * FPS)) + 1)
            fb = max(fa + 2, min(total_frames, int(round(b_s * FPS)) + 1))
            for other_id in toons:
                if other_id != spk_id:
                    gaze_events.append((other_id, fa, fb, spk_x))

    default_moves = ("arc_drift", "push_in", "snap_zoom", "pull_out")
    gaze_action_types = {
        "slam_on_surface", "hand_over", "point_at", "crouch_and_work",
        "cascade", "wipe_reveal", "toss", "reach_and_grab", "hold_and_show",
    }

    for s_idx in shot_indices:
        sh = shots[s_idx]
        f0, f1 = shot_spans[s_idx]
        batch_frames.extend(range(f0, f1 + 1))
        batch_shot_mids.append((f0 + f1) // 2)

        # Camera placement for this shot (auto-varied parallax moves when omitted)
        cam_type = str(sh.get("cam_type") or "MEDIUM_2SHOT")
        if sh.get("move"):
            move = str(sh.get("move"))
        elif cam_type == "MACRO_INSERT":
            move = "push_in"
        else:
            move = default_moves[s_idx % len(default_moves)]
        mid_ov = None
        targ_actor_slot = "A"
        if cam_type == "CLOSEUP_REACT" and sh.get("actors"):
            first_id = str(sh["actors"][0])
            cast_ids = [str(c.get("id") or "") for c in cast_defs]
            if first_id in cast_ids and cast_ids.index(first_id) == 1:
                targ_actor_slot = "B"
            if first_id in base_locs:
                bl = base_locs[first_id]
                mid_ov = (bl[0], bl[1], bl[2] + 1.26)

        shot_sync_f: Optional[int] = None
        shot_sw = str(sh.get("sync_word") or "").strip()
        if not shot_sw:
            for a_cand in sh.get("actions") or []:
                if a_cand.get("sync_word"):
                    shot_sw = str(a_cand["sync_word"]).strip()
                    break
        if shot_sw:
            ts_w = _find_sync_word_sec(words_data, sh.get("line_ids") or [], shot_sw)
            if ts_w is not None:
                ts_scaled = ts_w * scale_t if scale_t < 0.85 else ts_w
                shot_sync_f = max(f0 + 4, min(f1 - 2, int(round(ts_scaled * FPS)) + 1))

        # Hide signature/held hero props (including imported glTF meshes in Hero_Props) during CLOSEUP_REACT
        if set_name != "cutaway_studio":
            hide_cu = (cam_type == "CLOSEUP_REACT")
            hero_col = bpy.data.collections.get("Hero_Props")
            seen_h = set()
            cand_objs = list(hero_col.objects) if hero_col is not None else []
            for p_obj in props.values():
                cand_objs.extend(p_obj if isinstance(p_obj, list) else [p_obj])
            for ob_h in cand_objs:
                if ob_h is None:
                    continue
                for ch_h in [ob_h] + list(getattr(ob_h, "children_recursive", [])):
                    if ch_h.name in seen_h:
                        continue
                    seen_h.add(ch_h.name)
                    ch_h.hide_render = hide_cu
                    ch_h.keyframe_insert("hide_render", frame=f0)
                    ch_h.keyframe_insert("hide_render", frame=f1)

        cam_grammar.place_shot(
            sc, cam_type, anchors, fmt=fmt, f_start=f0, f_end=f1,
            move=move, target_actor=targ_actor_slot, midpoint_override=mid_ov, f_sync=shot_sync_f,
        )

        # Shot macro card (if MACRO_INSERT specifies macro_prop)
        slab = _apply_shot_macro_prop(sh, anchors, macro_dir, f0, f1, total_frames)
        if slab is not None:
            macro_slabs.append(slab)

        # Expressions
        for aid, expr_name in (sh.get("expr_map") or {}).items():
            if aid in toons:
                toons[aid].key(f0, expr=str(expr_name))

        # Dynamic 4-frame listener reaction beat on CLOSEUP_REACT whenever no explicit body action overrides it
        if cam_type == "CLOSEUP_REACT" and not (sh.get("actions") or []) and sh.get("actors"):
            lead_listener = str(sh["actors"][0])
            if lead_listener in toons:
                prop_x = float(anchors["PROP_HERO"].location[0]) if "PROP_HERO" in anchors else 0.0
                ax_l = base_locs.get(lead_listener, (0.0, 0.0, 0.0))[0]
                ld = math.copysign(max(0.85, min(1.5, abs(prop_x - ax_l) * 3.2)), prop_x - ax_l) if abs(prop_x - ax_l) >= 0.05 else -1.1
                f_react = min(f1 - 8, max(f0 + 3, (shot_sync_f if shot_sync_f is not None else f0 + 4)))
                actions_kit.react_listen(
                    toons[lead_listener], f_start=f_react, f_end=f1, look_dir=ld, jolt_deg=3.0,
                )

        # Actions
        span_len = max(1, f1 - f0)
        for act in sh.get("actions") or []:
            aid = str(act.get("actor") or "")
            atype = str(act.get("type") or "").strip().lower()
            prm = act.get("params") or {}
            fa = f0 + int(round(float(act.get("start_pct", 0.0)) * span_len))
            fb = max(fa + 2, f0 + int(round(float(act.get("end_pct", 0.9)) * span_len)))
            fb = min(fb, f1)
            act_sw = str(act.get("sync_word") or "").strip()
            act_sync_f: Optional[int] = None
            act_sync_t: Optional[float] = None
            if act_sw:
                ts_w = _find_sync_word_sec(words_data, sh.get("line_ids") or [], act_sw)
                if ts_w is not None:
                    act_sync_t = ts_w * scale_t if scale_t < 0.85 else ts_w
                    act_sync_f = max(f0 + 4, min(f1 - 2, int(round(act_sync_t * FPS)) + 1))
            t_actor = toons.get(aid)
            tprop_key = str(act.get("target_prop") or "")
            prop_obj = props.get(tprop_key)

            if atype in gaze_action_types and aid in base_locs:
                if prop_obj is not None and not isinstance(prop_obj, list):
                    targ_x = float(prop_obj.location[0])
                elif isinstance(prop_obj, list) and prop_obj:
                    targ_x = float(prop_obj[0].location[0])
                else:
                    targ_x = base_locs[aid][0]
                for other_id in toons:
                    if other_id != aid:
                        gaze_events.append((other_id, fa, fb, targ_x))
                if abs(targ_x - base_locs[aid][0]) > 0.10:
                    gaze_events.append((aid, fa, fb, targ_x))

            if atype == "walk_to" and t_actor is not None:
                cur_loc = base_locs[aid]
                dx = float(prm.get("dx", 0.35))
                actions_kit.walk_to(t_actor, cur_loc[0], cur_loc[0] + dx, fa, fb, base_y=cur_loc[1], base_z=cur_loc[2])
            elif atype == "crouch_and_work" and t_actor is not None:
                targ = prm.get("target_pos")
                if targ is None and prop_obj is not None and not isinstance(prop_obj, list):
                    targ = tuple(float(v) for v in prop_obj.location)
                elif targ is None:
                    targ = (0.0, 0.0, 0.55)
                actions_kit.crouch_and_work(t_actor, targ, side=str(prm.get("side", "R")), f_start=fa, f_end=fb)
            elif atype == "reach_and_grab" and t_actor is not None and prop_obj is not None and not isinstance(prop_obj, list):
                controllers.append(actions_kit.reach_and_grab(t_actor, prop_obj, side=str(prm.get("side", "R")), f_start=fa, f_grab=fb))
            elif atype == "hold_and_show" and t_actor is not None:
                actions_kit.hold_and_show(t_actor, side=str(prm.get("side", "R")), f_start=fa, f_end=fb)
            elif atype == "hand_over" and t_actor is not None and prop_obj is not None and not isinstance(prop_obj, list):
                recv_id = str(act.get("target_actor") or "")
                recv_actor = toons.get(recv_id)
                if recv_actor is not None:
                    f_mid = (fa + fb) // 2
                    controllers.append(actions_kit.hand_over(t_actor, recv_actor, prop_obj, fa, f_mid, fb))
            elif atype == "slam_on_surface" and t_actor is not None and prop_obj is not None and not isinstance(prop_obj, list):
                sz = float(prm.get("surface_z", counter_top_z or 0.805))
                fi = act_sync_f if act_sync_f is not None else ((fa + fb) // 2)
                fa_s = max(f0, min(fa, fi - 6))
                hero_pt = tuple(float(v) for v in anchors["PROP_HERO"].location) if "PROP_HERO" in anchors else (float(prop_obj.location[0]), float(prop_obj.location[1]), sz)
                # Land onto the actor's near-center half of PROP_SURFACE so reach stays natural without arm over-stretch
                ax_cur, ay_cur, _ = base_locs.get(aid, (0.0, -0.66, 0.0))
                default_drop = (hero_pt[0] * 0.7 + ax_cur * 0.3, ay_cur * 0.32 + hero_pt[1] * 0.68)
                drop_xy = tuple(float(v) for v in prm.get("drop_xy", default_drop))
                controllers.append(actions_kit.slam_on_surface(t_actor, prop_obj, surface_z=sz, side=str(prm.get("side", "R")), f_start=fa_s, f_impact=fi, drop_xy=drop_xy))
                world_dressing.add_impact_puff((drop_xy[0], drop_xy[1], sz + 0.03), f_impact=fi)
                impact_shakes.append(fi)
                if act_sw and act_sync_t is not None:
                    sync_events.append({
                        "shot_id": str(sh.get("id") or ""),
                        "action": atype,
                        "word": act_sw,
                        "word_time_s": round(float(act_sync_t), 4),
                        "impact_frame": int(fi),
                    })
            elif atype == "cascade" and isinstance(prop_obj, list):
                sz = float(prm.get("target_z", (counter_top_z or 0.805) + 0.01))
                orig = tuple(anchors["PROP_HERO"].location) if "PROP_HERO" in anchors else (0.0, 0.15, sz + 0.55)
                prop_physics.animate_cascade(prop_obj, origin=(orig[0], orig[1], sz + 0.55), target_z=sz, f_start=fa, stagger=2, spread=0.16, flutter=True)
            elif atype == "wipe_reveal" and prop_obj is not None and not isinstance(prop_obj, list):
                prop_physics.animate_wipe_reveal(prop_obj, fa, fb, mode=str(prm.get("mode", "erase")))
            elif atype == "toss" and prop_obj is not None and not isinstance(prop_obj, list):
                p0 = tuple(float(v) for v in prop_obj.location)
                p1 = tuple(prm.get("p_end", (p0[0] + 0.4, p0[1], p0[2])))
                prop_physics.animate_toss(prop_obj, p0, p1, fa, fb)
                impact_shakes.append(fb)
            elif atype == "point_at" and t_actor is not None:
                tp = prm.get("target_pos") or tuple(float(v) for v in anchors["PROP_HERO"].location)
                actions_kit.point_at(t_actor, tp, side=str(prm.get("side", "R")), f_start=fa, f_end=fb)
            elif atype == "double_take" and t_actor is not None:
                prop_x = float(anchors["PROP_HERO"].location[0]) if "PROP_HERO" in anchors else 0.0
                dx_dt = prop_x - base_locs.get(aid, (0.0, 0.0, 0.0))[0]
                ld = math.copysign(max(1.15, min(1.65, abs(dx_dt) * 3.8)), dx_dt) if abs(dx_dt) >= 0.08 else 1.4
                actions_kit.double_take(t_actor, f_start=fa, f_peak=(fa + fb) // 2, f_end=fb, look_dir=round(ld, 2))
            elif atype == "shrug" and t_actor is not None:
                actions_kit.shrug(t_actor, f_start=fa, f_end=fb)
            elif atype == "slump_defeat" and t_actor is not None:
                actions_kit.slump_defeat(t_actor, f_start=fa, f_end=fb)
            elif atype == "celebrate_hop" and t_actor is not None:
                actions_kit.celebrate_hop(t_actor, f_start=fa, f_end=fb)

    # Apply automatic pupil gaze keys (`look` -1.8..1.8) across dialogue & action targets
    by_actor_gaze: Dict[str, List[Tuple[int, int, float]]] = {}
    for g_aid, g_fa, g_fb, g_tx in gaze_events:
        if g_aid in toons and g_aid in base_locs:
            by_actor_gaze.setdefault(g_aid, []).append((g_fa, g_fb, g_tx))
    for g_aid, evs in by_actor_gaze.items():
        evs.sort(key=lambda item: item[0])
        ax = base_locs[g_aid][0]
        for idx_g, (g_fa, g_fb, g_tx) in enumerate(evs):
            dx = g_tx - ax
            if abs(dx) >= 0.08:
                look_mag = max(0.95, min(1.75, abs(dx) * 3.8))
                look_val = math.copysign(look_mag, dx)
            else:
                look_val = 0.0
            toons[g_aid].key(g_fa, look=round(look_val, 2))
            if idx_g + 1 < len(evs) and evs[idx_g + 1][0] <= g_fb + 6:
                continue
            f_ret = min(total_frames, g_fb + 4)
            if f_ret > g_fa:
                toons[g_aid].key(f_ret, look=0.0)

    # Apply camera impact shakes after all shot camera curves are keyed
    for f_imp in sorted(set(impact_shakes)):
        cam_grammar.add_impact_shake(sc.camera, f_imp, intensity=0.035, duration=5)

    # Solve rig curves & pre-paint needed unique face PNGs for frames in this set batch
    all_frames = list(range(1, total_frames + 1))
    toon_list = list(toons.values())
    for t in toon_list:
        t.solve(all_frames)

    if explicit_frames:
        frames_to_render = sorted(f for f in set(explicit_frames) if f in set(batch_frames) and 1 <= f <= total_frames)
    else:
        frames_to_render = sorted(set(([1, total_frames] + batch_shot_mids) if preview_mode else batch_frames))
        frames_to_render = [f for f in frames_to_render if 1 <= f <= total_frames]
    faces = toonrig.paint_faces(toon_list, frames_to_render)

    return {
        "scene": sc,
        "toons": toon_list,
        "faces": faces,
        "controllers": controllers,
        "frames_to_render": frames_to_render,
        "batch_shot_mids": batch_shot_mids,
        "clip_report": clip_report,
        "impact_shakes": sorted(set(impact_shakes)),
        "sync_events": sync_events,
    }


def _bake_keyframed_poses(toon_list: List[toonrig.Toon], frames: List[int], faces: Dict[Tuple[str, int], str], controllers: List[prop_physics.PropGripController]) -> None:
    """Pose frame 1 cleanly before saving .blend scene for cloud inspection/rendering."""
    if not frames:
        return
    f0 = frames[0]
    for t in toon_list:
        t.pose(f0, face_png=faces.get((t.name, f0)))
    for ctrl in controllers:
        ctrl.update(f0)


def compile_and_render(args: argparse.Namespace) -> Dict[str, Any]:
    ep_dir = Path(args.episode_dir).resolve()
    ep_json = ep_dir / "episode.json"
    if not ep_json.is_file():
        raise FileNotFoundError(f"Missing episode.json inside {ep_dir}")

    ep = json.loads(ep_json.read_text(encoding="utf-8"))
    words_path = ep_dir / "audio" / "words.json"
    spans_path = ep_dir / "audio" / "dialogue_spans.json"
    vo_wav_path = ep_dir / "audio" / "vo_master.wav"
    dialogue_spans = json.loads(spans_path.read_text(encoding="utf-8")) if spans_path.is_file() else {}

    shots = ep.get("shots") or []
    if not shots:
        raise ValueError("episode.json has no shots[]")

    vo_frames: Optional[int] = None
    if vo_wav_path.is_file():
        import wave as _wave
        with _wave.open(str(vo_wav_path), "rb") as _w:
            vo_dur_s = _w.getnframes() / float(_w.getframerate() or 48000)
        if vo_dur_s > 0.1:
            vo_frames = int(math.ceil(vo_dur_s * FPS))
            print(f"[build_episode_v7] Synced timeline to VO duration {vo_dur_s:.2f}s ({vo_frames} frames)", flush=True)

    shot_spans, total_frames = _compute_shot_timeline(shots, args.max_frames, vo_frames=vo_frames)
    quality = "preview" if args.preview else "final"

    if args.out_dir:
        out_dir = Path(args.out_dir).resolve()
    elif args.preview:
        out_dir = ep_dir / "preview_frames"
    else:
        out_dir = ep_dir / "frames"
    out_dir.mkdir(parents=True, exist_ok=True)

    # Group shot indices by set name so each set loads once
    sets_order: List[str] = []
    by_set: Dict[str, List[int]] = {}
    for idx, sh in enumerate(shots):
        sn = str(sh.get("set") or (ep.get("bespoke_visual_brief") or {}).get("setting_type") or "store_counter")
        if sn not in sets_core.SET_BUILDERS:
            sn = "store_counter"
        if sn not in by_set:
            sets_order.append(sn)
            by_set[sn] = []
        by_set[sn].append(idx)

    if args.backend == "cloud_cycles" and not args.preview:
        # Compile primary set batch, pack external textures/parts/faces into cloud_bundle.zip
        primary_set = sets_order[0]
        ctx = _compile_set_batch(
            ep_dir, ep, primary_set, by_set[primary_set], shot_spans, total_frames,
            args.format, "cloud_cycles", "final", dialogue_spans, words_path, vo_wav_path, preview_mode=False,
        )
        _bake_keyframed_poses(ctx["toons"], ctx["frames_to_render"], ctx["faces"], ctx["controllers"])
        cloud_blend = ep_dir / "cloud_scene.blend"
        bpy.ops.wm.save_as_mainfile(filepath=str(cloud_blend), copy=True)

        bundle_zip = ep_dir / "cloud_bundle.zip"
        asset_dirs = [str(toonparts.PARTS), str(toonparts.FACES)]
        macro_dir = ep_dir / "_macro_cache"
        if macro_dir.is_dir():
            asset_dirs.append(str(macro_dir))
        cloud_bundle.pack_bundle(
            str(cloud_blend),
            str(bundle_zip),
            asset_dirs=asset_dirs,
            extra_files=[str(ep_json)],
            pack_in_blender=True,
            metadata={"format": args.format, "total_frames": total_frames, "sets": sets_order},
        )
        print(f"[build_episode_v7] Cloud bundle written: {bundle_zip}", flush=True)
        return {"mode": "cloud_bundle", "bundle": str(bundle_zip), "total_frames": total_frames}

    # Preview OR Full local_eevee render across all referenced sets
    rendered_count = 0
    skipped_count = 0
    clip_reports: Dict[str, Any] = {}
    all_impact_shakes: List[int] = []
    all_sync_events: List[Dict[str, Any]] = []
    view_settings_info: Dict[str, Any] = {}
    explicit_frames = None
    if getattr(args, "frames", None):
        explicit_frames = [int(x.strip()) for x in str(args.frames).split(",") if x.strip()]

    for sn in sets_order:
        ctx = _compile_set_batch(
            ep_dir, ep, sn, by_set[sn], shot_spans, total_frames,
            args.format, "local_eevee", quality, dialogue_spans, words_path, vo_wav_path,
            preview_mode=args.preview, explicit_frames=explicit_frames,
        )
        sc = ctx["scene"]
        clip_reports[sn] = ctx.get("clip_report") or {}
        all_impact_shakes.extend(ctx.get("impact_shakes") or [])
        all_sync_events.extend(ctx.get("sync_events") or [])
        view_settings_info = {
            "view_transform": str(sc.view_settings.view_transform),
            "look": str(sc.view_settings.look),
            "exposure": float(sc.view_settings.exposure),
        }
        whip_set = set(int(wf) for wf in (sc.get("_whip_frames") or []))
        for f in ctx["frames_to_render"]:
            # If two sets share Frame 1 / Final during --preview, avoid duplicating unless on that set's span
            if args.preview:
                in_my_shots = any(shot_spans[i][0] <= f <= shot_spans[i][1] for i in by_set[sn])
                if not in_my_shots:
                    continue
            out_png = str(out_dir / f"frame_{f:04d}.png")
            if (not args.preview) and (not explicit_frames) and render_profile.should_skip_frame(out_png):
                skipped_count += 1
                continue
            sc.render.use_motion_blur = (int(f) in whip_set)
            sc.frame_set(f)
            for t in ctx["toons"]:
                t.pose(f, face_png=ctx["faces"].get((t.name, f)))
            for ctrl in ctx["controllers"]:
                ctrl.update(f)
            sc.render.filepath = out_png
            bpy.ops.render.render(write_still=True)
            rendered_count += 1

    if not args.preview:
        build_rep = {
            "mode": "local_eevee",
            "total_frames": total_frames,
            "rendered": rendered_count,
            "skipped": skipped_count,
            "view_settings": view_settings_info,
            "clip_reports": clip_reports,
            "impact_shakes": sorted(set(all_impact_shakes)),
            "sync_events": all_sync_events,
        }
        (ep_dir / "_build_report.json").write_text(json.dumps(build_rep, indent=2), encoding="utf-8")

    print(f"[build_episode_v7] DONE out_dir={out_dir} rendered={rendered_count} skipped={skipped_count} total_frames={total_frames}", flush=True)
    return {
        "mode": "preview" if args.preview else "local_eevee",
        "out_dir": str(out_dir),
        "rendered": rendered_count,
        "skipped": skipped_count,
        "total_frames": total_frames,
    }


if __name__ == "__main__":
    compile_and_render(_parse_args())
