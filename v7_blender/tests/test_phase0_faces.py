"""Phase 0 Verification Suite + 4x4 Blender 3D Card-Rig Visual Proof Gate."""
from __future__ import annotations

import json
import math
import os
import random
import shutil
import subprocess
import sys
import tempfile
import time
import warnings

TESTS_DIR = os.path.dirname(os.path.abspath(__file__))
V7_ROOT = os.path.dirname(TESTS_DIR)
CORE_DIR = os.path.join(V7_ROOT, "core")
CLOUD_DIR = os.path.join(V7_ROOT, "cloud")
for p in (V7_ROOT, CORE_DIR, CLOUD_DIR):
    if p not in sys.path:
        sys.path.insert(0, p)

OUT_CONTACT_SHEET = os.path.join(TESTS_DIR, "phase0_face_proof.png")
OUT_CAST_SHEET = os.path.join(TESTS_DIR, "phase0_cast_proof.png")
FRAMES_DIR = os.path.join(TESTS_DIR, "_tmp_phase0_frames")

CELLS = [
    # Row 1 (default glasses=False, explicit glasses=True ONLY on 03 smirk and 04 worried)
    ("neutral", dict(expr="neutral", vis="M", flush="", sweat=0.0, glasses=False)),
    ("happy", dict(expr="happy", vis="M", flush="", sweat=0.0, glasses=False)),
    ("smirk (+glasses)", dict(expr="smirk", vis="M", flush="", sweat=0.0, glasses=True)),
    ("worried (+glasses)", dict(expr="worried", vis="M", flush="", sweat=0.0, glasses=True)),
    # Row 2
    ("surprised", dict(expr="surprised", vis="M", flush="", sweat=0.0, glasses=False)),
    ("angry", dict(expr="angry", vis="M", flush="", sweat=0.0, glasses=False)),
    ("sad", dict(expr="sad", vis="M", flush="", sweat=0.0, glasses=False)),
    ("tired", dict(expr="tired", vis="M", flush="", sweat=0.0, glasses=False)),
    # Row 3
    ("proud", dict(expr="proud", vis="M", flush="", sweat=0.0, glasses=False)),
    ("wink", dict(expr="wink", vis="M", flush="", sweat=0.0, glasses=False)),
    ("rage + red", dict(expr="rage", vis="M", flush="red", sweat=0.0, glasses=False)),
    ("shock + purple + sweat", dict(expr="shock", vis="M", flush="purple", sweat=1.0, glasses=False)),
    # Row 4
    ("neutral vis=M", dict(expr="neutral", vis="M", flush="", sweat=0.0, glasses=False)),
    ("neutral vis=A", dict(expr="neutral", vis="A", flush="", sweat=0.0, glasses=False)),
    ("neutral vis=E", dict(expr="neutral", vis="E", flush="", sweat=0.0, glasses=False)),
    ("neutral vis=O", dict(expr="neutral", vis="O", flush="", sweat=0.0, glasses=False)),
]

CAST_ROLES = [
    ("everyday_man", dict(expr="neutral", vis="M")),
    ("suit_exec", dict(expr="smirk", vis="M")),
    ("woman_casual", dict(expr="happy", vis="M")),
    ("woman_exec", dict(expr="proud", vis="M")),
    ("kid_boy", dict(expr="surprised", vis="M")),
    ("kid_girl", dict(expr="happy", vis="M")),
    ("worker_tech", dict(expr="neutral", vis="M")),
    ("senior_founder", dict(expr="smirk", vis="M")),
]


def _pick_non_blinking_seed(min_first_blink: float = 24.0) -> int:
    for seed in range(1, 200):
        t0 = random.Random(seed * 977 + 5).uniform(8, 40)
        if t0 >= min_first_blink:
            return seed
    return 1


def run_unit_assertions(sc) -> None:
    """Verify render_profile, lipsync, toonrig, pocket_cast, and cloud_bundle."""
    import lipsync
    import pocket_cast
    import render_profile
    import toonparts
    import cloud_bundle

    # 0. pocket_cast + default glasses check
    assert toonparts.spec_of("default").get("glasses") is False
    for rname in ("everyday_man", "suit_exec", "woman_casual", "woman_exec",
                  "kid_boy", "kid_girl", "worker_tech", "senior_founder"):
        assert rname in pocket_cast.ROLES
        assert pocket_cast.role_height(rname) > 1.0
    assert pocket_cast.crowd_extra(1, gender="woman")["prop"] == "woman"
    assert pocket_cast.crowd_extra(2, age="kid")["prop"] == "kid"
    assert "coat" in pocket_cast.kit_trader(5) and "outfit" in pocket_cast.kit_extra(5)

    # 1. render_profile: short vs long, local_eevee vs cloud_cycles
    s_info = render_profile.apply_profile(sc, fmt="short", backend="local_eevee", quality="final")
    assert (sc.render.resolution_x, sc.render.resolution_y, sc.render.fps) == (1080, 1920, 24), s_info
    assert sc.render.engine in ("BLENDER_EEVEE_NEXT", "BLENDER_EEVEE"), sc.render.engine
    assert sc.render.use_persistent_data is False
    assert sc.eevee.taa_render_samples == 8
    if hasattr(sc.eevee, "use_raytracing"):
        assert sc.eevee.use_raytracing is False

    p_info = render_profile.apply_profile(sc, fmt="long", backend="local_eevee", quality="preview")
    assert (sc.render.resolution_x, sc.render.resolution_y, sc.render.fps) == (1920, 1080, 24), p_info
    assert sc.eevee.taa_render_samples == 4

    c_info = render_profile.apply_profile(sc, fmt="short", backend="cloud_cycles", quality="final")
    assert sc.render.engine == "CYCLES"
    assert (sc.render.resolution_x, sc.render.resolution_y, sc.render.fps) == (1080, 1920, 24), c_info
    assert sc.cycles.samples == 48
    assert sc.cycles.use_denoising is True
    assert c_info["device"] in ("OPTIX", "CUDA", "HIP", "ONEAPI", "CPU")

    cp_info = render_profile.apply_profile(sc, fmt="long", backend="cloud_cycles", quality="preview")
    assert sc.cycles.samples == 16 and cp_info["width"] == 1920

    # 2. lipsync: 0.20s pause snaps cleanly to vis="M", zero mo_teeth > 0
    words = [
        {"word": "Save", "start": 0.10, "end": 0.42},
        # 0.20s exact pause between 0.42 and 0.62 (> 0.15s threshold)
        {"word": "now", "start": 0.62, "end": 0.96},
    ]
    trk = lipsync.mouth_track(words, spans=[(0.0, 1.2)], t_offset=0.0, fps=24, nf=36)
    pause_frames = [f for f in range(11, 15)]  # 0.458s .. 0.583s
    for pf in pause_frames:
        assert trk[pf]["vis"] == "M", f"Frame {pf} during 0.20s pause had vis={trk[pf]}"
    for f, v in trk.items():
        assert float(v.get("t", 0.0)) == 0.0, f"Unexpected teeth > 0 at frame {f}: {v}"
        assert v["vis"] in ("M", "A", "E", "O"), v

    # 3. should_skip_frame helper
    with tempfile.TemporaryDirectory(prefix="v7_u_") as td:
        small = os.path.join(td, "small.png")
        big = os.path.join(td, "big.png")
        with open(small, "wb") as fp:
            fp.write(b"0" * 1024)
        with open(big, "wb") as fp:
            fp.write(b"0" * 25000)
        assert not render_profile.should_skip_frame(small)
        assert render_profile.should_skip_frame(big)

        # 4. cloud_bundle dry smoke check
        b_path = os.path.join(td, "dummy.blend")
        z_path = os.path.join(td, "bundle.zip")
        with open(b_path, "wb") as fp:
            fp.write(b"BLENDER-dummy")
        cloud_bundle.pack_bundle(b_path, z_path, pack_in_blender=False)
        import zipfile
        with zipfile.ZipFile(z_path, "r") as zf:
            names = set(zf.namelist())
            assert {"scene.blend", "render_cloud.py", "bundle_manifest.json"}.issubset(names), names
            assert "core/render_profile.py" in names, names

    print("[UNIT] All Phase 0 assertions PASSED.", flush=True)


def _setup_studio_scene():
    import bpy
    from mathutils import Vector

    bpy.ops.wm.read_factory_settings(use_empty=True)
    sc = bpy.context.scene

    # World background: soft warm-off-white studio gray-cream so #fdf9f6 white skin pops with crisp ink outline
    w = bpy.data.worlds.new("StudioWorld")
    sc.world = w
    w.use_nodes = True
    bg = w.node_tree.nodes.get("Background")
    if bg:
        bg.inputs["Color"].default_value = (0.86, 0.87, 0.90, 1.0)
        bg.inputs["Strength"].default_value = 1.10

    # Clean light-gray/warm-slate backdrop plane behind character
    bpy.ops.mesh.primitive_plane_add(size=12.0, location=(0.0, 2.5, 1.0))
    wall = bpy.context.active_object
    wall.rotation_euler = (math.radians(90.0), 0.0, 0.0)
    wm = bpy.data.materials.new("BackdropMat")
    wm.use_nodes = True
    bsdf = wm.node_tree.nodes.get("Principled BSDF")
    if bsdf:
        bsdf.inputs["Base Color"].default_value = (0.84, 0.85, 0.88, 1.0)
        bsdf.inputs["Roughness"].default_value = 0.95
    wall.data.materials.append(wm)

    # Fire/key locator used by flatshade.card_material
    fire = bpy.data.objects.new("fire_key", None)
    fire.location = (1.6, -2.2, 2.2)
    sc.collection.objects.link(fire)

    # Soft studio sun + fill light
    ld = bpy.data.lights.new("KeySun", type="SUN")
    ld.energy = 2.6
    ld.angle = math.radians(8.0)
    sun = bpy.data.objects.new("KeySun", ld)
    sun.rotation_euler = (math.radians(48.0), math.radians(-18.0), math.radians(28.0))
    sc.collection.objects.link(sun)

    # Close-up camera aimed straight at hero's head + shoulders (hero height=1.34m -> head center z~1.12)
    cam_data = bpy.data.cameras.new("ProofCam")
    cam_data.lens = 58.0
    cam = bpy.data.objects.new("ProofCam", cam_data)
    cam.location = (0.0, -2.55, 1.03)
    direction = Vector((0.0, 0.0, 1.03)) - cam.location
    cam.rotation_euler = direction.to_track_quat("-Z", "Y").to_euler()
    sc.collection.objects.link(cam)
    sc.camera = cam

    return sc, fire, cam


def _compose_contact_sheet(
    frame_paths,
    labels,
    out_png: str,
    cols: int = 4,
    rows: int = 4,
    cw: int = 450,
    ch: int = 540,
    top_frac: float = 0.08,
    crop_h_ratio: float | None = None,
) -> None:
    """Shell out to external Python (with Pillow) to build a crisp labeled contact sheet PNG."""
    py = os.environ.get("POCKET_PYTHON") or shutil.which("python")
    if not py:
        raise RuntimeError("External Python executable with Pillow not found")

    helper = os.path.join(FRAMES_DIR, "_tile_sheet.py")
    code = r'''
import json, sys
from PIL import Image, ImageDraw, ImageFont

cfg = json.load(open(sys.argv[1], encoding="utf-8"))
paths = cfg["paths"]
labels = cfg["labels"]
out_png = cfg["out_png"]
cols = cfg["cols"]
rows = cfg["rows"]
cw = cfg["cw"]
ch = cfg["ch"]
top_frac = cfg["top_frac"]
crop_h_ratio = cfg["crop_h_ratio"]

pad = 16
header = 42
W = cols * cw + (cols + 1) * pad
H = rows * (ch + header) + (rows + 1) * pad

sheet = Image.new("RGB", (W, H), (24, 26, 32))
draw = ImageDraw.Draw(sheet)
try:
    font = ImageFont.truetype("C:/Windows/Fonts/segoeui.ttf", 22)
except Exception:
    font = ImageFont.load_default()

for idx, (fp, lbl) in enumerate(zip(paths, labels)):
    r, c = divmod(idx, cols)
    x0 = pad + c * (cw + pad)
    y0 = pad + r * (ch + header + pad)
    im = Image.open(fp).convert("RGB")
    iw, ih = im.size
    if crop_h_ratio is not None:
        crop_h = min(ih, int(round(iw * crop_h_ratio)))
    else:
        crop_h = min(ih, int(round(iw * (ch / cw))))
    top = max(0, int(round(ih * top_frac)))
    if top + crop_h > ih:
        top = max(0, ih - crop_h)
    im = im.crop((0, top, iw, top + crop_h)).resize((cw, ch), Image.Resampling.LANCZOS)
    sheet.paste(im, (x0, y0))
    draw.rectangle([x0, y0 + ch, x0 + cw, y0 + ch + header], fill=(38, 42, 52))
    draw.rectangle([x0, y0, x0 + cw - 1, y0 + ch + header - 1], outline=(82, 88, 105), width=2)
    draw.text((x0 + 12, y0 + ch + 9), f"{idx + 1:02d}. {lbl}", fill=(242, 244, 248), font=font)

sheet.save(out_png)
print("Saved contact sheet:", out_png)
'''
    os.makedirs(FRAMES_DIR, exist_ok=True)
    with open(helper, "w", encoding="utf-8") as fp:
        fp.write(code)
    cfg_path = os.path.join(FRAMES_DIR, "_tile_cfg.json")
    with open(cfg_path, "w", encoding="utf-8") as fp:
        json.dump(
            {
                "paths": frame_paths,
                "labels": labels,
                "out_png": out_png,
                "cols": cols,
                "rows": rows,
                "cw": cw,
                "ch": ch,
                "top_frac": top_frac,
                "crop_h_ratio": crop_h_ratio,
            },
            fp,
        )
    subprocess.run([py, "-I", helper, cfg_path], check=True)


def run_cast_proof() -> None:
    """Render 4x2 standing full-body contact sheet of all 8 pocket_cast archetypes."""
    import bpy
    from mathutils import Vector
    import pocket_cast
    import render_profile
    import toonrig

    sc, fire, cam = _setup_studio_scene()
    # Add ground plane at z=0 and back up camera cleanly for standing full-body proportions
    bpy.ops.mesh.primitive_plane_add(size=12.0, location=(0.0, 0.0, 0.0))
    floor = bpy.context.active_object
    fm = bpy.data.materials.new("FloorMat")
    fm.use_nodes = True
    fbsdf = fm.node_tree.nodes.get("Principled BSDF")
    if fbsdf:
        fbsdf.inputs["Base Color"].default_value = (0.72, 0.74, 0.78, 1.0)
        fbsdf.inputs["Roughness"].default_value = 0.92
    floor.data.materials.append(fm)

    cam.data.lens = 50.0
    cam.location = (0.0, -3.50, 0.96)
    direction = Vector((0.0, 0.0, 0.96)) - cam.location
    cam.rotation_euler = direction.to_track_quat("-Z", "Y").to_euler()

    prof = render_profile.apply_profile(sc, fmt="short", backend="local_eevee", quality="preview")
    print(f"[CAST PROOF] Active profile: {prof}", flush=True)

    seed = _pick_non_blinking_seed(24.0)
    os.makedirs(FRAMES_DIR, exist_ok=True)
    rendered_paths = []
    labels = []
    timings = []

    toons = []
    for role, fp_opts in CAST_ROLES:
        h_m = pocket_cast.role_height(role)
        assert abs(h_m - (pocket_cast.BASE_HEIGHT_M * pocket_cast.scale_of(role))) < 1e-3
        t = toonrig.Toon(f"cast_{role}", role, h_m, fire, cam, seed=seed)
        t.key(1, **fp_opts)
        t.solve([1])
        toons.append((role, h_m, t))

    faces = toonrig.paint_faces([t for _, _, t in toons], [1])
    # Hide non-active cast members per solo shot frame
    for _r, _h, t in toons:
        _set_toon_visible(t, False)

    for idx, (role, h_m, t) in enumerate(toons, start=1):
        _set_toon_visible(t, True)
        sc.frame_set(1)
        t.pose(1, face_png=faces[(t.name, 1)])
        out_f = os.path.join(FRAMES_DIR, f"cast_{idx:02d}_{role}.png")
        sc.render.filepath = out_f
        t0 = time.perf_counter()
        bpy.ops.render.render(write_still=True)
        dt = time.perf_counter() - t0
        timings.append(dt)
        rendered_paths.append(out_f)
        lbl = f"{role} ({h_m:.2f}m)"
        labels.append(lbl)
        print(f"[CAST RENDER] {idx}/8 {lbl}: {dt:.2f}s -> {os.path.getsize(out_f)} bytes", flush=True)
        _set_toon_visible(t, False)

    avg_s = sum(timings) / len(timings)
    print(f"[CAST TIMING] local_eevee preview: avg={avg_s:.2f}s/frame (total={sum(timings):.2f}s)", flush=True)
    _compose_contact_sheet(
        rendered_paths,
        labels,
        OUT_CAST_SHEET,
        cols=4,
        rows=2,
        cw=450,
        ch=800,
        top_frac=0.0,
        crop_h_ratio=1920.0 / 1080.0,
    )
    assert os.path.isfile(OUT_CAST_SHEET) and os.path.getsize(OUT_CAST_SHEET) > 50000
    print(f"[PASS] Phase 0 cast proof complete: {OUT_CAST_SHEET}", flush=True)


def _set_toon_visible(t, vis: bool) -> None:
    hide = not vis
    for o in [t.o_body, t.o_head, t.o_face, t.o_tails, t.o_hat,
              *t.limbs.values(), *t.hands.values(), *t.feet.values()]:
        if o is not None:
            o.hide_render = hide
            o.hide_viewport = hide


def run_phase0_proof() -> None:
    import bpy
    import render_profile
    import toonrig

    sc, fire, cam = _setup_studio_scene()
    run_unit_assertions(sc)

    # Apply local_eevee preview profile cleanly (short 1080x1920, 4 samples)
    prof = render_profile.apply_profile(sc, fmt="short", backend="local_eevee", quality="preview")
    print(f"[PROOF] Active profile: {prof}", flush=True)

    # Verify Toon.speak() docstring/dialogue guardrails on synthetic timing
    seed = _pick_non_blinking_seed(24.0)
    hero = toonrig.Toon("hero", "suit_exec", 1.34, fire, cam, seed=seed)

    with tempfile.TemporaryDirectory(prefix="v7_spk_") as td:
        wp = os.path.join(td, "words.json")
        json.dump([{"word": "wait", "start": 0.05, "end": 0.45}], open(wp, "w"))
        with warnings.catch_warnings(record=True) as wrec:
            warnings.simplefilter("always")
            hero.speak([(0.0, 0.8)], 0.0, wp, nf=24, speaker_role="narrator", is_dialogue=False)
            assert any(issubclass(w.category, RuntimeWarning) for w in wrec), "Expected narrator warning"
        hero.talk.clear()  # clear synthetic talk before keying explicit proof expressions

    for idx, (_lbl, params) in enumerate(CELLS, start=1):
        hero.key(idx, **params)

    frames = list(range(1, len(CELLS) + 1))
    sc.frame_start = 1
    sc.frame_end = len(CELLS)
    hero.solve(frames)

    # Assert zero forced teeth anywhere in neutral/talking cells
    for f in frames:
        assert hero.solved[f]["mo_teeth"] == 0.0, f"mo_teeth leaked at f={f}: {hero.solved[f]}"

    # Paint and verify face cards + render all 16 frames
    faces = toonrig.paint_faces([hero], frames)
    os.makedirs(FRAMES_DIR, exist_ok=True)
    rendered_paths = []
    timings = []

    for idx, (lbl, _params) in enumerate(CELLS, start=1):
        sc.frame_set(idx)
        hero.pose(idx, face_png=faces[(hero.name, idx)])
        out_f = os.path.join(FRAMES_DIR, f"cell_{idx:02d}.png")
        sc.render.filepath = out_f
        t0 = time.perf_counter()
        bpy.ops.render.render(write_still=True)
        dt = time.perf_counter() - t0
        timings.append(dt)
        rendered_paths.append(out_f)
        print(f"[RENDER] f={idx:02d} ({lbl}): {dt:.2f}s -> {os.path.getsize(out_f)} bytes", flush=True)

    avg_s = sum(timings) / len(timings)
    min_s = min(timings)
    max_s = max(timings)
    print(f"[TIMING] local_eevee preview (1080x1920, 4 samples): avg={avg_s:.2f}s/frame "
          f"(min={min_s:.2f}s, max={max_s:.2f}s, total={sum(timings):.2f}s)", flush=True)

    _compose_contact_sheet(rendered_paths, [lbl for lbl, _ in CELLS], OUT_CONTACT_SHEET, cols=4, rows=4)
    assert os.path.isfile(OUT_CONTACT_SHEET) and os.path.getsize(OUT_CONTACT_SHEET) > 50000
    print(f"[PASS] Phase 0 face proof complete: {OUT_CONTACT_SHEET}", flush=True)

    run_cast_proof()


if __name__ == "__main__":
    run_phase0_proof()
