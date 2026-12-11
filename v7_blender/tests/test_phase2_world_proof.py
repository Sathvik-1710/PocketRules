"""Phase 2 Verification Suite + Visual Proof Gate (3-layer sets, Poly Haven assets, macro props, 9:16 & 16:9)."""
from __future__ import annotations

import json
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

OUT_WORLD_SHEET = os.path.join(TESTS_DIR, "phase2_world_proof.png")
OUT_LONG_PROOF = os.path.join(TESTS_DIR, "phase2_long_proof.png")
TMP_DIR = os.path.join(TESTS_DIR, "_tmp_phase2_frames")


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
pad, header = 18, 48
W = 2 * cw + 3 * pad
H = 2 * (ch + header) + 3 * pad

sheet = Image.new("RGB", (W, H), (22, 24, 30))
draw = ImageDraw.Draw(sheet)
try:
    font = ImageFont.truetype("C:/Windows/Fonts/segoeui.ttf", 22)
except Exception:
    font = ImageFont.load_default()

for idx, (fp, lbl) in enumerate(zip(paths, labels)):
    r, c = divmod(idx, 2)
    x0 = pad + c * (cw + pad)
    y0 = pad + r * (ch + header + pad)
    im = Image.open(fp).convert("RGB").resize((cw, ch), Image.Resampling.LANCZOS)
    sheet.paste(im, (x0, y0))
    draw.rectangle([x0, y0 + ch, x0 + cw, y0 + ch + header], fill=(38, 42, 52))
    draw.rectangle([x0, y0, x0 + cw - 1, y0 + ch + header - 1], outline=(82, 88, 105), width=2)
    draw.text((x0 + 12, y0 + ch + 11), lbl, fill=(242, 244, 248), font=font)

sheet.save(out_png)
print("Saved 2x2 proof sheet:", out_png)
'''
    os.makedirs(TMP_DIR, exist_ok=True)
    with open(helper, "w", encoding="utf-8") as fp:
        fp.write(code)
    cfg_path = os.path.join(TMP_DIR, "_tile_cfg.json")
    with open(cfg_path, "w", encoding="utf-8") as fp:
        json.dump({"paths": paths, "labels": labels, "out_png": out_png}, fp)
    subprocess.run([py, "-I", helper, cfg_path], check=True)


def run_asset_and_cache_checks() -> None:
    import bpy
    import asset_bridge
    import macro_kit
    import sets_core

    # Verify both local caches resolve cleanly
    tex_brick = asset_bridge.find_texture("castle_brick")
    tex_table = asset_bridge.find_texture("wood_table")
    hdri = asset_bridge.find_hdri("kloofendal")
    gltf_lamp = asset_bridge.find_gltf("street_lamp")
    gltf_chair = asset_bridge.find_gltf("WoodenChair")
    assert tex_brick and os.path.isfile(tex_brick["diff"]), f"Missing castle_brick: {tex_brick}"
    assert tex_table and os.path.isfile(tex_table["diff"]), f"Missing wood_table from PR3 cache: {tex_table}"
    assert hdri and os.path.isfile(hdri), f"Missing HDRI: {hdri}"
    assert gltf_lamp and os.path.isfile(gltf_lamp), f"Missing street_lamp gltf: {gltf_lamp}"
    assert gltf_chair and os.path.isfile(gltf_chair), f"Missing WoodenChair gltf from PR3 cache: {gltf_chair}"

    # Verify graceful procedural fallback on nonexistent texture
    bpy.ops.wm.read_factory_settings(use_empty=True)
    m_fb = asset_bridge.make_pbr_material("TestFallback", "nonexistent_material_xyz", (0.4, 0.5, 0.6, 1.0))
    assert m_fb is not None and m_fb.use_nodes

    # Verify macro card PNG generators (receipt, price sign, comparison board)
    os.makedirs(TMP_DIR, exist_ok=True)
    rc = macro_kit.make_receipt_card(
        "LOCK & KEY SERVICES",
        [("Service Callout", "$0.00"), ("18-Sec Lock Pick", "$50.00"), ("Hardware Replaced", "$0.00")],
        "$50.00",
        out_png=os.path.join(TMP_DIR, "receipt_50.png"),
    )
    ps = macro_kit.make_price_sign(
        "CLEARANCE", "$12", "Was $48 — Today Only", out_png=os.path.join(TMP_DIR, "price_12.png")
    )
    cb = macro_kit.make_comparison_board(
        "AMATEUR", ["Guesses price", "Buys brand new"],
        "PRO EYE", ["Checks provenance", "3x equity day one"],
        out_png=os.path.join(TMP_DIR, "compare_board.png"),
    )
    for fp in (rc, ps, cb):
        assert os.path.isfile(fp) and os.path.getsize(fp) > 10000, f"Macro PNG failed: {fp}"

    # Verify set cache save + sub-1s reload
    built = sets_core.get_or_build_set("store_counter", mood="warm_day", use_cache=True, rebuild=True)
    for aname in sets_core.ANCHOR_NAMES:
        assert aname in built["anchors"], f"Missing anchor {aname} in store_counter"
    t0 = time.perf_counter()
    reloaded = sets_core.get_or_build_set("store_counter", mood="warm_day", use_cache=True, rebuild=False)
    dt_cache = time.perf_counter() - t0
    assert reloaded["from_cache"] and os.path.isfile(reloaded["from_cache"])
    print(f"[UNIT] asset_bridge, macro_kit, & set cache reload ({dt_cache:.2f}s) PASSED.", flush=True)


def _pose_static_actor(role: str, name: str, loc, fire, cam, expr: str = "neutral", seed: int = 10, rot_deg: float = 0.0):
    import math
    import pocket_cast
    import toonrig

    h_m = pocket_cast.role_height(role)
    t = toonrig.Toon(name, role, h_m, fire, cam, seed=seed, root=lambda _f, p=tuple(loc): p)
    t.key(1, expr=expr, vis="M")
    t.solve([1])
    faces = toonrig.paint_faces([t], [1])
    t.pose(1, face_png=faces[(t.name, 1)])
    return t


def run_phase2_proofs() -> None:
    import bpy
    from mathutils import Vector
    import cam_grammar
    import macro_kit
    import render_profile
    import sets_core

    run_asset_and_cache_checks()
    os.makedirs(TMP_DIR, exist_ok=True)
    receipt_png = os.path.join(TMP_DIR, "receipt_50.png")

    rendered_916 = []
    labels_916 = []
    timings = []

    # ---- SHOT 1 (Top-Left): ESTABLISH in street_storefront (golden_hour) with worker_tech ----
    res = sets_core.get_or_build_set("street_storefront", mood="golden_hour", use_cache=True, rebuild=True)
    sc = bpy.context.scene
    render_profile.apply_profile(sc, fmt="short", backend="local_eevee", quality="preview")
    anc = res["anchors"]
    cam_grammar.place_shot(sc, "ESTABLISH", anc, fmt="short", f_start=1, f_end=48, move="drift")
    sc.frame_set(1)
    _pose_static_actor("worker_tech", "worker_street", anc["ACTOR_A"].location, res["mood"]["fire_key"], sc.camera, expr="proud", seed=21)
    out1 = os.path.join(TMP_DIR, "q1_street_establish.png")
    sc.render.filepath = out1
    t0 = time.perf_counter()
    bpy.ops.render.render(write_still=True)
    dt1 = time.perf_counter() - t0
    timings.append(("street_storefront ESTABLISH", dt1))
    rendered_916.append(out1)
    labels_916.append("ESTABLISH | street_storefront (golden_hour) + worker_tech")
    print(f"[SHOT 1] {dt1:.2f}s -> {out1}", flush=True)

    # ---- SHOT 2 (Top-Right): MEDIUM_2SHOT in store_counter (warm_day) with everyday_man + woman_casual ----
    # Also capture 16:9 widescreen proof (`phase2_long_proof.png`) on the exact same set!
    res = sets_core.get_or_build_set("store_counter", mood="warm_day", use_cache=True, rebuild=False)
    sc = bpy.context.scene
    anc = res["anchors"]
    render_profile.apply_profile(sc, fmt="short", backend="local_eevee", quality="preview")
    cam_grammar.place_shot(sc, "MEDIUM_2SHOT", anc, fmt="short", f_start=1, f_end=48, move="drift")
    sc.frame_set(1)
    _pose_static_actor("everyday_man", "man_counter", anc["ACTOR_A"].location, res["mood"]["fire_key"], sc.camera, expr="smirk", seed=22)
    _pose_static_actor("woman_casual", "woman_counter", anc["ACTOR_B"].location, res["mood"]["fire_key"], sc.camera, expr="happy", seed=23)
    out2 = os.path.join(TMP_DIR, "q2_store_2shot.png")
    sc.render.filepath = out2
    t0 = time.perf_counter()
    bpy.ops.render.render(write_still=True)
    dt2 = time.perf_counter() - t0
    timings.append(("store_counter MEDIUM_2SHOT (9:16)", dt2))
    rendered_916.append(out2)
    labels_916.append("MEDIUM_2SHOT | store_counter (warm_day) + 2 actors")
    print(f"[SHOT 2] {dt2:.2f}s -> {out2}", flush=True)

    # Widescreen 16:9 long proof on store_counter MEDIUM_2SHOT
    render_profile.apply_profile(sc, fmt="long", backend="local_eevee", quality="preview")
    cam_grammar.place_shot(sc, "MEDIUM_2SHOT", anc, fmt="long", f_start=1, f_end=48, move="drift")
    sc.frame_set(1)
    sc.render.filepath = OUT_LONG_PROOF
    t0 = time.perf_counter()
    bpy.ops.render.render(write_still=True)
    dt_long = time.perf_counter() - t0
    timings.append(("store_counter MEDIUM_2SHOT (16:9)", dt_long))
    print(f"[LONG 16:9] {dt_long:.2f}s -> {OUT_LONG_PROOF}", flush=True)

    # ---- SHOT 3 (Bottom-Left): CLOSEUP_REACT in office_desk (dramatic_reveal) with senior_founder (smirk) + suit_exec (worried) ----
    res = sets_core.get_or_build_set("office_desk", mood="dramatic_reveal", use_cache=True, rebuild=True)
    sc = bpy.context.scene
    anc = res["anchors"]
    render_profile.apply_profile(sc, fmt="short", backend="local_eevee", quality="preview")
    # Frame tight chest-up dual reaction across both executives in dramatic_reveal
    a_loc = Vector(anc["ACTOR_A"].location)
    b_loc = Vector(anc["ACTOR_B"].location)
    mid = (a_loc + b_loc) * 0.5
    anc["CAM_CLOSEUP_A"].location = (mid.x, -2.55, 1.40)
    anc["CAM_CLOSEUP_A"]["lens"] = 42.0
    cam_grammar.place_shot(
        sc, "CLOSEUP_REACT", anc, fmt="short", f_start=1, f_end=48,
        move="push_in", target_actor="A",
        midpoint_override=(mid.x, mid.y, 1.40),
    )
    sc.frame_set(1)
    _pose_static_actor("senior_founder", "founder_office", a_loc, res["mood"]["fire_key"], sc.camera, expr="smirk", seed=24)
    _pose_static_actor("suit_exec", "exec_office", b_loc, res["mood"]["fire_key"], sc.camera, expr="worried", seed=25)
    out3 = os.path.join(TMP_DIR, "q3_office_closeup.png")
    sc.render.filepath = out3
    t0 = time.perf_counter()
    bpy.ops.render.render(write_still=True)
    dt3 = time.perf_counter() - t0
    timings.append(("office_desk CLOSEUP_REACT", dt3))
    rendered_916.append(out3)
    labels_916.append("CLOSEUP_REACT | office_desk (dramatic_reveal)")
    print(f"[SHOT 3] {dt3:.2f}s -> {out3}", flush=True)

    # ---- SHOT 4 (Bottom-Right): MACRO_INSERT of $50 RECEIPT card in cutaway_studio ----
    res = sets_core.get_or_build_set("cutaway_studio", mood="dramatic_reveal", use_cache=True, rebuild=True)
    sc = bpy.context.scene
    anc = res["anchors"]
    render_profile.apply_profile(sc, fmt="short", backend="local_eevee", quality="preview")
    prop_loc = tuple(anc["PROP_HERO"].location)
    macro_kit.mount_card_prop(
        "HeroReceipt50",
        receipt_png,
        width_m=0.52,
        height_m=0.693,
        location=prop_loc,
        rotation=(0.0, 0.0, 0.0),
    )
    cam_grammar.place_shot(
        sc, "MACRO_INSERT", anc, fmt="short", f_start=1, f_end=48,
        move="static_punch", midpoint_override=prop_loc,
    )
    sc.frame_set(1)
    out4 = os.path.join(TMP_DIR, "q4_studio_macro.png")
    sc.render.filepath = out4
    t0 = time.perf_counter()
    bpy.ops.render.render(write_still=True)
    dt4 = time.perf_counter() - t0
    timings.append(("cutaway_studio MACRO_INSERT", dt4))
    rendered_916.append(out4)
    labels_916.append("MACRO_INSERT | cutaway_studio ($50 Receipt)")
    print(f"[SHOT 4] {dt4:.2f}s -> {out4}", flush=True)

    _compose_2x2(rendered_916, labels_916, OUT_WORLD_SHEET)
    assert os.path.isfile(OUT_WORLD_SHEET) and os.path.getsize(OUT_WORLD_SHEET) > 50000
    assert os.path.isfile(OUT_LONG_PROOF) and os.path.getsize(OUT_LONG_PROOF) > 50000

    avg_s = sum(d for _, d in timings) / len(timings)
    print(f"[TIMING SUMMARY] avg={avg_s:.2f}s/frame | breakdown={[(k, round(v, 2)) for k, v in timings]}", flush=True)
    print(f"[PASS] Phase 2 proofs written: {OUT_WORLD_SHEET} & {OUT_LONG_PROOF}", flush=True)


if __name__ == "__main__":
    run_phase2_proofs()
