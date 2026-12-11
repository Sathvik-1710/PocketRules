"""Phase 4.5 Verification Suite: analytic prop physics, hand sockets, acting macros, world dressing."""
from __future__ import annotations

import json
import math
import os
import shutil
import subprocess
import sys
import time

TESTS_DIR = os.path.dirname(os.path.abspath(__file__))
V7_ROOT = os.path.dirname(TESTS_DIR)
CORE_DIR = os.path.join(V7_ROOT, "core")
SETS_DIR = os.path.join(V7_ROOT, "sets")
for p in (V7_ROOT, CORE_DIR, SETS_DIR):
    if p not in sys.path:
        sys.path.insert(0, p)

OUT_ACTIONS_PROOF = os.path.join(TESTS_DIR, "phase45_actions_proof.png")
TMP_DIR = os.path.join(TESTS_DIR, "_tmp_phase45_frames")


def _compose_2x2(paths, labels, out_png: str) -> None:
    py = os.environ.get("POCKET_PYTHON") or shutil.which("python")
    if not py:
        raise RuntimeError("External Python with Pillow not found; set POCKET_PYTHON.")
    helper = os.path.join(TMP_DIR, "_tile_2x2.py")
    code = r'''
import json, sys
from PIL import Image, ImageDraw, ImageFont

cfg = json.load(open(sys.argv[1], encoding="utf-8"))
paths, labels, out_png = cfg["paths"], cfg["labels"], cfg["out_png"]
cw, ch = 540, 960
pad, hdr = 18, 48
W = 2 * cw + 3 * pad
H = 2 * (ch + hdr) + 3 * pad
sheet = Image.new("RGB", (W, H), (22, 24, 30))
draw = ImageDraw.Draw(sheet)
try:
    font = ImageFont.truetype("C:/Windows/Fonts/segoeuib.ttf", 20)
except Exception:
    font = ImageFont.load_default()

for idx, (fp, lbl) in enumerate(zip(paths, labels)):
    r, c = divmod(idx, 2)
    x0 = pad + c * (cw + pad)
    y0 = pad + r * (ch + hdr + pad)
    im = Image.open(fp).convert("RGB").resize((cw, ch), Image.Resampling.LANCZOS)
    sheet.paste(im, (x0, y0))
    draw.rectangle([x0, y0 + ch, x0 + cw, y0 + ch + hdr], fill=(38, 42, 52))
    draw.rectangle([x0, y0, x0 + cw - 1, y0 + ch + hdr - 1], outline=(82, 90, 110), width=2)
    draw.text((x0 + 12, y0 + ch + 11), lbl, fill=(242, 244, 248), font=font)

sheet.save(out_png)
print("Saved Phase 4.5 actions proof:", out_png)
'''
    os.makedirs(TMP_DIR, exist_ok=True)
    with open(helper, "w", encoding="utf-8") as fp:
        fp.write(code)
    cfg_path = os.path.join(TMP_DIR, "_tile_cfg.json")
    with open(cfg_path, "w", encoding="utf-8") as fp:
        json.dump({"paths": paths, "labels": labels, "out_png": out_png}, fp)
    subprocess.run([py, "-I", helper, cfg_path], check=True)


def run_unit_physics_checks() -> None:
    """Verify walk_to settle, toss floor-clamp, and cascade settle cleanly."""
    import bpy
    from mathutils import Vector
    import actions_kit
    import pocket_cast
    import prop_physics
    import render_profile
    import sets_core
    import toonrig

    res = sets_core.get_or_build_set("store_counter", mood="warm_day", use_cache=True, rebuild=False)
    sc = bpy.context.scene
    render_profile.apply_profile(sc, fmt="short", backend="local_eevee", quality="preview")
    cam = bpy.data.objects.new("UnitCam", bpy.data.cameras.new("UnitCam"))
    cam.location = (0.0, -3.5, 1.1)
    cam.rotation_euler = (Vector((0, 0, 1.0)) - cam.location).to_track_quat("-Z", "Y").to_euler()
    sc.collection.objects.link(cam)
    sc.camera = cam

    walker = toonrig.Toon("unit_walker", "everyday_man", pocket_cast.role_height("everyday_man"), res["mood"]["fire_key"], cam, seed=5)
    actions_kit.walk_to(walker, -0.8, 0.4, f_start=1, f_end=24)
    walker.solve(list(range(1, 25)))
    assert abs(walker.solved[24]["turn"]) < 0.05, f"walk_to failed to settle turn: {walker.solved[24]['turn']}"
    assert abs(walker.root_fn(24)[0] - 0.4) < 1e-4

    # Verify animate_toss never sinks below floor_z across flight & bounces
    bpy.ops.mesh.primitive_cube_add(size=0.1, location=(0.0, 0.0, 0.5))
    cube = bpy.context.active_object
    toss_fn = prop_physics.animate_toss(cube, (0.0, 0.0, 0.9), (0.8, 0.0, 0.2), f_start=1, f_end=18, floor_z=0.2, bounces=2, keyframe=False)
    for f in range(1, 35):
        loc, _, _ = toss_fn(float(f))
        assert loc[2] >= 0.2 - 1e-5, f"Toss sank below floor_z at f={f}: z={loc[2]}"
    print("[UNIT] walk_to settle & analytic toss floor-bounds PASSED.", flush=True)


def run_phase45_proofs() -> None:
    import bpy
    from mathutils import Vector
    import actions_kit
    import cam_grammar
    import pocket_cast
    import prop_physics
    import render_profile
    import sets_core
    import toonrig
    import world_dressing

    run_unit_physics_checks()
    os.makedirs(TMP_DIR, exist_ok=True)
    rendered = []
    labels = []
    timings = []

    # ======================================================================
    # TOP-LEFT & TOP-RIGHT: Chalk Tire Wipe Benchmark in street_storefront
    # ======================================================================
    res = sets_core.get_or_build_set("street_storefront", mood="rainy_porch", use_cache=True, rebuild=False)
    sc = bpy.context.scene
    render_profile.apply_profile(sc, fmt="short", backend="local_eevee", quality="preview")
    anc = res["anchors"]
    fire = res["mood"]["fire_key"]

    # Place camera framed cleanly on car wheel + worker_tech crouching beside tire
    cam_data = bpy.data.cameras.new("ChalkCam")
    cam = bpy.data.objects.new("ChalkCam", cam_data)
    cam.data.lens = 38.0
    cam.location = (0.02, -2.65, 1.04)
    cam.rotation_euler = (Vector((0.02, 0.0, 0.86)) - cam.location).to_track_quat("-Z", "Y").to_euler()
    sc.collection.objects.link(cam)
    sc.camera = cam

    wheel = world_dressing.build_hero_car_wheel(location=(0.34, 0.05, 0.0), with_chalk=True)
    chalk_obj = wheel["chalk"]
    mark_pos = wheel["mark_world_pos"]

    # Rag held cleanly in right hand while worker crouches left of chalk mark; sweep across mark f=6 -> f=18
    rag = world_dressing.build_rag_prop(location=(mark_pos[0] - 0.18, mark_pos[1] - 0.05, 0.72), color="#f2ead4")
    worker = toonrig.Toon(
        "chalk_worker", "worker_tech", pocket_cast.role_height("worker_tech"),
        fire, cam, seed=41,
        root=lambda _f, mx=mark_pos[0]: (mx - 0.42, -0.18, 0.0),
    )

    actions_kit.crouch_and_work(worker, (mark_pos[0] - 0.06, mark_pos[1], mark_pos[2] + 0.02), side="R", f_start=1, f_end=24, scrub_cycles=3, reach_radius=0.05, rise_at_end=False)
    # Before wipe hold expression (determined) -> After wipe expression (sly smirk looking toward camera)
    worker.key(1, expr="neutral", look=1.0)
    worker.key(8, expr="angry", look=1.0)
    worker.key(16, expr="smirk", look=-0.8)
    worker.key(24, expr="smirk", look=0.0)

    rag_ctrl = prop_physics.attach_prop_to_hand(rag, worker, side="R", f_grab=1, f_release=24, grip_offset=(-0.015, -0.015, -0.01))
    wipe_eval = prop_physics.animate_wipe_reveal(chalk_obj, f_start=9, f_end=18, mode="erase", keyframe=True)
    world_dressing.add_rain_fx(sc, center=(0.0, -0.2, 1.4), bounds=(3.2, 2.5, 2.8), count=85, f_start=1, f_end=24, wet_surfaces=True)

    frames_chalk = list(range(1, 25))
    sc.frame_start, sc.frame_end = 1, 24
    worker.solve(frames_chalk)
    faces_chalk = toonrig.paint_faces([worker], frames_chalk)

    # Assert wipe visibility & close rag-to-hand distance on sampled frames
    assert wipe_eval(7) == 1.0, f"Expected chalk full visibility before wipe, got {wipe_eval(7)}"
    assert wipe_eval(20) < 0.05, f"Expected chalk erased after wipe, got {wipe_eval(20)}"

    for f_render, tag, lbl in (
        (6, "tl_chalk_before", "1. CHALK TIRE BEFORE WIPE | crouch_and_work + rag grip"),
        (20, "tr_chalk_after", "2. CHALK WIPED + RAIN FX | wipe_reveal (<0.05) + smirk"),
    ):
        sc.frame_set(f_render)
        worker.pose(f_render, face_png=faces_chalk[(worker.name, f_render)])
        loc_rag = Vector(rag_ctrl.update(f_render))
        dist_hand = (loc_rag - Vector(worker.hands["R"].location)).length
        assert dist_hand < 0.03, f"Held rag drifted from hand at f={f_render}: dist={dist_hand:.4f}m"
        out_f = os.path.join(TMP_DIR, f"{tag}.png")
        sc.render.filepath = out_f
        t0 = time.perf_counter()
        bpy.ops.render.render(write_still=True)
        dt = time.perf_counter() - t0
        timings.append((tag, dt))
        rendered.append(out_f)
        labels.append(lbl)
        print(f"[{tag}] f={f_render} chalk_alpha={chalk_obj['wipe_alpha']:.3f} hand_dist={dist_hand:.3f}m ({dt:.2f}s)", flush=True)

    # ======================================================================
    # BOTTOM-LEFT: Dressed Store Counter + hand_over(everyday_man -> woman_casual)
    # ======================================================================
    res2 = sets_core.get_or_build_set("store_counter", mood="warm_day", use_cache=True, rebuild=False)
    sc = bpy.context.scene
    render_profile.apply_profile(sc, fmt="short", backend="local_eevee", quality="preview")
    anc2 = res2["anchors"]
    fire2 = res2["mood"]["fire_key"]

    # Populate a visible shelf right on the back wall inside 9:16 frame + outer side racks!
    import asset_bridge
    asset_bridge.import_gltf("wooden_display_shelves", location=(0.82, 2.02, 0.0), target_height_m=1.75, name_prefix="Store_VisibleShelf", collection=sc.collection)
    world_dressing.populate_shelf((0.82, 1.98, 0.0), width_m=0.88, shelf_zs=(0.45, 0.88, 1.32), style="grocery", seed=12)
    world_dressing.populate_shelf((-2.15, 1.82, 0.0), width_m=0.88, shelf_zs=(0.24, 0.68, 1.12, 1.50), style="office", rot_z=math.radians(15.0), seed=19)

    cam_grammar.place_shot(sc, "MEDIUM_2SHOT", anc2, fmt="short", f_start=1, f_end=24, move="drift")
    cam2 = sc.camera

    # Position giver (everyday_man, right) and receiver (woman_casual, left) within natural reach across counter
    man = toonrig.Toon("giver_man", "everyday_man", pocket_cast.role_height("everyday_man"), fire2, cam2, seed=42, root=lambda _f: (0.28, 0.48, 0.0))
    woman = toonrig.Toon("recv_woman", "woman_casual", pocket_cast.role_height("woman_casual"), fire2, cam2, seed=43, root=lambda _f: (-0.40, -0.18, 0.0))
    ticket = world_dressing.build_clipboard_or_ticket(location=(0.28, 0.42, 1.1), kind="ticket")

    ctrl_pass = actions_kit.hand_over(man, woman, ticket, f_start=1, f_transfer=12, f_end=22)
    man.key(1, expr="neutral")
    man.key(12, expr="smirk")
    woman.key(1, expr="neutral")
    woman.key(12, expr="happy")

    for t in (man, woman):
        t.solve(list(range(1, 25)))
    faces2 = toonrig.paint_faces([man, woman], list(range(1, 25)))

    # Assert giver's nearest hand (L) holds before transfer (f=6) and receiver's nearest hand (R) holds at/after transfer (f=15)
    sc.frame_set(6)
    man.pose(6, face_png=faces2[(man.name, 6)])
    woman.pose(6, face_png=faces2[(woman.name, 6)])
    p6 = Vector(ctrl_pass.update(6))
    assert (p6 - Vector(man.hands["L"].location)).length < 0.03

    sc.frame_set(15)
    man.pose(15, face_png=faces2[(man.name, 15)])
    woman.pose(15, face_png=faces2[(woman.name, 15)])
    p15 = Vector(ctrl_pass.update(15))
    assert (p15 - Vector(woman.hands["R"].location)).length < 0.03

    # Pose cleanly at f=12 exact handover contact for Bottom-Left image
    sc.frame_set(12)
    man.pose(12, face_png=faces2[(man.name, 12)])
    woman.pose(12, face_png=faces2[(woman.name, 12)])
    ctrl_pass.update(12)
    out_bl = os.path.join(TMP_DIR, "bl_counter_handover.png")
    sc.render.filepath = out_bl
    t0 = time.perf_counter()
    bpy.ops.render.render(write_still=True)
    dt_bl = time.perf_counter() - t0
    timings.append(("bl_counter_handover", dt_bl))
    rendered.append(out_bl)
    labels.append("3. STOCKED SHELVES + HAND_OVER | Exact IK hand transfer")
    print(f"[bl_counter_handover] f=12 ({dt_bl:.2f}s)", flush=True)

    # ======================================================================
    # BOTTOM-RIGHT: slam_on_surface + animate_cascade + double_take
    # ======================================================================
    # Reuse stocked store_counter scene, reset objects cleanly for Slam + Coin Cascade beat
    sc.frame_start, sc.frame_end = 1, 28
    cash = world_dressing.build_cash_stack(location=(0.25, 0.25, 1.3))
    coins = [world_dressing.build_gold_coin(location=(0.15, 0.25, 1.4), radius=0.062, name=f"CascCoin_{i}") for i in range(6)]
    counter_top_z = 0.805  # Store_CounterTop upper face at z=0.80

    man2 = toonrig.Toon("slam_man", "everyday_man", pocket_cast.role_height("everyday_man"), fire2, cam2, seed=44, root=lambda _f: (0.34, 0.72, 0.0))
    woman2 = toonrig.Toon("react_woman", "woman_casual", pocket_cast.role_height("woman_casual"), fire2, cam2, seed=45, root=lambda _f: (-0.52, -0.25, 0.0))

    # Hide previous pair cleanly
    for old in (man, woman, ticket):
        if hasattr(old, "o_body"):
            for o in [old.o_body, old.o_head, old.o_face, old.o_tails, old.o_hat,
                      *old.limbs.values(), *old.hands.values(), *old.feet.values()]:
                if o is not None:
                    o.hide_render = True
        else:
            old.hide_render = True
            for ch in old.children:
                ch.hide_render = True

    slam_ctrl = actions_kit.slam_on_surface(man2, cash, surface_z=counter_top_z, side="R", f_start=1, f_impact=10, drop_xy=(0.22, 0.16))
    casc_evals = prop_physics.animate_cascade(coins, origin=(-0.05, 0.15, 1.45), target_z=counter_top_z + 0.01, f_start=9, stagger=2, spread=0.16, flutter=True)
    world_dressing.add_impact_puff((0.22, 0.14, counter_top_z + 0.04), f_impact=10)
    actions_kit.double_take(woman2, f_start=8, f_peak=13, f_end=24, look_dir=1.6, expr="surprised")
    man2.key(1, expr="neutral")
    man2.key(10, expr="proud")

    frames_slam = list(range(1, 29))
    for t in (man2, woman2):
        t.solve(frames_slam)
    faces_slam = toonrig.paint_faces([man2, woman2], frames_slam)

    # Assert cascade coins settle cleanly above counter_top_z (no sinking)
    for fn in casc_evals:
        loc_end, _, _ = fn(28.0)
        assert loc_end[2] >= counter_top_z, f"Coin sank below counter: {loc_end}"

    # Render at f=12 (2 frames after impact: impact puff mid-burst + coins mid-cascade + woman2 shock jump!)
    sc.frame_set(12)
    man2.pose(12, face_png=faces_slam[(man2.name, 12)])
    woman2.pose(12, face_png=faces_slam[(woman2.name, 12)])
    slam_ctrl.update(12)
    out_br = os.path.join(TMP_DIR, "br_slam_cascade.png")
    sc.render.filepath = out_br
    t0 = time.perf_counter()
    bpy.ops.render.render(write_still=True)
    dt_br = time.perf_counter() - t0
    timings.append(("br_slam_cascade", dt_br))
    rendered.append(out_br)
    labels.append("4. SLAM + CASCADE + DOUBLE_TAKE | Puff + coins + reaction")
    print(f"[br_slam_cascade] f=12 ({dt_br:.2f}s)", flush=True)

    _compose_2x2(rendered, labels, OUT_ACTIONS_PROOF)
    assert os.path.isfile(OUT_ACTIONS_PROOF) and os.path.getsize(OUT_ACTIONS_PROOF) > 50000
    avg_s = sum(d for _, d in timings) / len(timings)
    print(f"[TIMING SUMMARY] avg={avg_s:.2f}s/frame | breakdown={[(k, round(v, 2)) for k, v in timings]}", flush=True)
    print(f"[PASS] Phase 4.5 actions & physics proof complete: {OUT_ACTIONS_PROOF}", flush=True)


if __name__ == "__main__":
    run_phase45_proofs()
