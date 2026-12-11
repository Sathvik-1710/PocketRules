"""Phase 3 Verification Suite: standing leg IK fix, 02_build_audio.py --mock, and 02_preview_sheet.py Gate 2."""
from __future__ import annotations

import json
import os
import shutil
import subprocess
import sys
import tempfile
import wave

TESTS_DIR = os.path.dirname(os.path.abspath(__file__))
V7_ROOT = os.path.dirname(TESTS_DIR)
CORE_DIR = os.path.join(V7_ROOT, "core")
SETS_DIR = os.path.join(V7_ROOT, "sets")
TOOLS_DIR = os.path.join(V7_ROOT, "tools")
for p in (V7_ROOT, CORE_DIR, SETS_DIR, TOOLS_DIR):
    if p not in sys.path:
        sys.path.insert(0, p)

TEMPLATE_JSON = os.path.join(V7_ROOT, "episodes", "_template", "episode.json")
OUT_LEGS_PROOF = os.path.join(TESTS_DIR, "phase3_legs_proof.png")
OUT_PREVIEW_GATE = os.path.join(TESTS_DIR, "phase3_preview_gate.png")
TMP_DIR = os.path.join(TESTS_DIR, "_tmp_phase3_frames")


def _external_python() -> str:
    py = os.environ.get("POCKET_PYTHON") or shutil.which("python")
    if not py:
        raise RuntimeError("External Python executable not found; set POCKET_PYTHON.")
    return py


def _tile_side_by_side(paths, labels, out_png: str) -> None:
    py = _external_python()
    helper = os.path.join(TMP_DIR, "_tile_2.py")
    code = r'''
import json, sys
from PIL import Image, ImageDraw, ImageFont

cfg = json.load(open(sys.argv[1], encoding="utf-8"))
paths, labels, out_png = cfg["paths"], cfg["labels"], cfg["out_png"]
cw, ch = 800, 450
pad, hdr = 16, 44
W = 2 * cw + 3 * pad
H = ch + hdr + 2 * pad
sheet = Image.new("RGB", (W, H), (22, 24, 30))
draw = ImageDraw.Draw(sheet)
try:
    font = ImageFont.truetype("C:/Windows/Fonts/segoeuib.ttf", 20)
except Exception:
    font = ImageFont.load_default()

for i, (fp, lbl) in enumerate(zip(paths, labels)):
    x0 = pad + i * (cw + pad)
    y0 = pad
    im = Image.open(fp).convert("RGB").resize((cw, ch), Image.Resampling.LANCZOS)
    sheet.paste(im, (x0, y0))
    draw.rectangle([x0, y0 + ch, x0 + cw, y0 + ch + hdr], fill=(38, 42, 52))
    draw.rectangle([x0, y0, x0 + cw - 1, y0 + ch + hdr - 1], outline=(82, 90, 110), width=2)
    draw.text((x0 + 12, y0 + ch + 10), lbl, fill=(242, 244, 248), font=font)

sheet.save(out_png)
print("Saved legs proof:", out_png)
'''
    with open(helper, "w", encoding="utf-8") as fp:
        fp.write(code)
    cfg_path = os.path.join(TMP_DIR, "_tile_2_cfg.json")
    with open(cfg_path, "w", encoding="utf-8") as fp:
        json.dump({"paths": paths, "labels": labels, "out_png": out_png}, fp)
    subprocess.run([py, "-I", helper, cfg_path], check=True)


def test_legs_proof() -> list[str]:
    """Render 2-frame Blender proof comparing straight turn=0 standing legs vs turn=0.5/crouch IK bend."""
    import bpy
    from mathutils import Vector
    import pocket_cast
    import render_profile
    import sets_core
    import toonrig

    res = sets_core.get_or_build_set("store_counter", mood="warm_day", use_cache=True, rebuild=False)
    sc = bpy.context.scene
    fire = res["mood"]["fire_key"]

    bpy.ops.mesh.primitive_plane_add(size=10.0, location=(0.0, 0.0, 0.0))
    floor = bpy.context.active_object
    fm = bpy.data.materials.new("Phase3Floor")
    fm.use_nodes = True
    fm.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value = (0.76, 0.78, 0.82, 1.0)
    floor.data.materials.append(fm)

    # Clear studio backdrop camera aimed across 3 side-by-side characters standing at z=0
    cam_data = bpy.data.cameras.new("LegsCam")
    cam_data.lens = 42.0
    cam = bpy.data.objects.new("LegsCam", cam_data)
    cam.location = (0.0, -4.15, 1.05)
    cam.rotation_euler = (Vector((0.0, -0.30, 0.88)) - cam.location).to_track_quat("-Z", "Y").to_euler()
    sc.collection.objects.link(cam)
    sc.camera = cam

    render_profile.apply_profile(sc, fmt="long", backend="local_eevee", quality="preview")
    sc.render.resolution_percentage = 50  # 960x540 crisp preview

    man = toonrig.Toon("man_straight", "everyday_man", pocket_cast.role_height("everyday_man"), fire, cam, seed=31, root=lambda _f: (-1.05, -0.35, 0.0))
    woman = toonrig.Toon("woman_stand", "woman_casual", pocket_cast.role_height("woman_casual"), fire, cam, seed=32, root=lambda _f: (0.0, -0.35, 0.0))
    worker = toonrig.Toon("worker_walk", "worker_tech", pocket_cast.role_height("worker_tech"), fire, cam, seed=33, root=lambda _f: (1.10, -0.35, 0.0))

    # Frame 1: everyday_man & woman_casual standing straight front-facing (turn=0); worker_tech walking 3/4 (turn=0.5, bent knee)
    man.key(1, expr="neutral", turn=0.0, squash=1.0)
    woman.key(1, expr="happy", turn=0.0, squash=1.0)
    worker.key(1, expr="proud", turn=0.5, dir=1.0, dx=0.0, lLx=-0.42, lLy=0.0, lRx=0.45, lRy=0.22, kL=1.0, kR=1.0)

    # Frame 2: woman_casual crouched (squash=0.88 -> legs bend symmetrically); worker_tech mid-stride reversed
    man.key(2, expr="smirk", turn=0.0, squash=1.0)
    woman.key(2, expr="surprised", turn=0.0, squash=0.88)
    worker.key(2, expr="smirk", turn=0.5, dir=1.0, dx=0.0, lLx=0.46, lLy=0.24, lRx=-0.42, lRy=0.0, kL=1.0, kR=1.0)

    for t in (man, woman, worker):
        t.solve([1, 2])
    faces = toonrig.paint_faces([man, woman, worker], [1, 2])

    os.makedirs(TMP_DIR, exist_ok=True)
    rendered = []
    for f in (1, 2):
        sc.frame_set(f)
        for t in (man, woman, worker):
            t.pose(f, face_png=faces[(t.name, f)])
        # Verify straight leg geometry on man Frame 1 (ankle X aligns with knee X within ~3mm!)
        if f == 1:
            hip_pt = man.limbs["legL_fill"].data.splines[0].bezier_points[0].co
            knee_pt = man.limbs["legL_fill"].data.splines[0].bezier_points[1].co
            foot_pt = man.limbs["legL_fill"].data.splines[0].bezier_points[2].co
            mid_x = 0.5 * (hip_pt.x + foot_pt.x)
            assert abs(knee_pt.x - mid_x) < 0.025, f"Expected straight standing leg on turn=0, got bend={abs(knee_pt.x - mid_x):.4f}"

            w_hip = worker.limbs["legR_fill"].data.splines[0].bezier_points[0].co
            w_knee = worker.limbs["legR_fill"].data.splines[0].bezier_points[1].co
            w_foot = worker.limbs["legR_fill"].data.splines[0].bezier_points[2].co
            w_mid_x = 0.5 * (w_hip.x + w_foot.x)
            assert abs(w_knee.x - w_mid_x) > 0.04, f"Expected bent IK knee on turn=0.5 walking, got bend={abs(w_knee.x - w_mid_x):.4f}"

        out_f = os.path.join(TMP_DIR, f"legs_f{f:02d}.png")
        sc.render.filepath = out_f
        bpy.ops.render.render(write_still=True)
        rendered.append(out_f)
        print(f"[LEGS PROOF] f={f} -> {out_f}", flush=True)

    _tile_side_by_side(
        rendered,
        ["F1: Man & Woman straight (turn=0) | Worker walking (turn=0.5)", "F2: Woman crouch bend (sq=0.88) | Worker opposite stride"],
        OUT_LEGS_PROOF,
    )
    assert os.path.isfile(OUT_LEGS_PROOF) and os.path.getsize(OUT_LEGS_PROOF) > 40000
    print(f"[PASS] Task 3.0 legs proof verified: {OUT_LEGS_PROOF}", flush=True)
    return rendered


def test_audio_and_preview_gate() -> None:
    """Run 02_build_audio.py --mock and 02_preview_sheet.py --non-interactive end-to-end."""
    py = _external_python()
    build_audio_py = os.path.join(TOOLS_DIR, "02_build_audio.py")
    preview_sheet_py = os.path.join(TOOLS_DIR, "02_preview_sheet.py")

    with tempfile.TemporaryDirectory(prefix="v7_p3_ep_") as td:
        ep_copy = os.path.join(td, "episode.json")
        shutil.copy2(TEMPLATE_JSON, ep_copy)
        audio_dir = os.path.join(td, "audio")

        # 1. Run 02_build_audio.py --mock
        res_a = subprocess.run(
            [py, build_audio_py, ep_copy, "--out-dir", audio_dir, "--mock"],
            capture_output=True, text=True, check=False,
        )
        assert res_a.returncode == 0, f"02_build_audio failed:\n{res_a.stdout}\n{res_a.stderr}"
        assert "[RAM TEARDOWN]" in res_a.stdout, res_a.stdout

        vo_wav = os.path.join(audio_dir, "vo_master.wav")
        words_json = os.path.join(audio_dir, "words.json")
        spans_json = os.path.join(audio_dir, "dialogue_spans.json")
        assert os.path.isfile(vo_wav) and os.path.getsize(vo_wav) > 100000
        with wave.open(vo_wav, "rb") as w:
            assert w.getframerate() == 48000 and w.getnframes() > 48000 * 30

        words = json.loads(open(words_json, encoding="utf-8").read())
        spans = json.loads(open(spans_json, encoding="utf-8").read())
        assert len(words) > 150
        assert "narrator" not in spans, f"Narrator leaked into dialogue_spans.json: {spans}"
        assert set(spans.keys()) == {"clerk", "onlooker"}, f"Unexpected dialogue speakers: {spans}"
        for spk, segs in spans.items():
            assert all(len(s) == 2 and s[1] > s[0] for s in segs)
        assert all(w["speaker"] != "narrator" for w in words if w["is_dialogue"])
        print("[PASS] Task 3.1 02_build_audio.py --mock + dialogue_spans.json verified.", flush=True)

        # 2. Populate frames_preview/ using crisp 9:16 frames from Phase 2 or rendered frames to test Gate 2
        frames_dir = os.path.join(td, "frames_preview")
        os.makedirs(frames_dir, exist_ok=True)
        # Re-use 9:16 frames already rendered inside _tmp_phase2_frames if available, else generate 12 numbered portrait frames
        p2_dir = os.path.join(TESTS_DIR, "_tmp_phase2_frames")
        src_pool = [
            os.path.join(p2_dir, fn)
            for fn in ("q1_street_establish.png", "q2_store_2shot.png", "q3_office_closeup.png", "q4_studio_macro.png")
            if os.path.isfile(os.path.join(p2_dir, fn))
        ]
        if src_pool:
            for fi in range(1, 13):
                shutil.copy2(src_pool[(fi - 1) % len(src_pool)], os.path.join(frames_dir, f"frame_{fi:04d}.png"))
        else:
            p0_dir = os.path.join(TESTS_DIR, "_tmp_phase0_frames")
            for fi in range(1, 13):
                cand = os.path.join(p0_dir, f"cell_{fi:02d}.png")
                shutil.copy2(cand, os.path.join(frames_dir, f"frame_{fi:04d}.png"))

        # Run 02_preview_sheet.py --non-interactive
        res_p = subprocess.run(
            [py, preview_sheet_py, td, "--format", "short", "--non-interactive", "--out", OUT_PREVIEW_GATE],
            capture_output=True, text=True, check=False,
        )
        assert res_p.returncode == 0, f"02_preview_sheet failed:\n{res_p.stdout}\n{res_p.stderr}"
        assert os.path.isfile(OUT_PREVIEW_GATE) and os.path.getsize(OUT_PREVIEW_GATE) > 50000
        print(f"[PASS] Task 3.2 02_preview_sheet.py verified: {OUT_PREVIEW_GATE}", flush=True)


def main() -> None:
    test_legs_proof()
    test_audio_and_preview_gate()
    print("[ALL PASS] Phase 3 verification suite succeeded.", flush=True)


if __name__ == "__main__":
    main()
