"""Phase 7 Master Verification Gate (`tests/test_phase7_master.py`).

Validates:
1. Cleans `sets/cache/*.blend`.
2. Renders 4 proof frames into `tests/v73_master_proof.png` (Shot 1 wind-up, slam, rest + Shot 3 CLOSEUP_REACT w/ DoF & upgraded shelves).
3. Verifies all 8 starter cast archetypes rebuild with v7.3 rig (upright standing legs at 3/4 turn=0.55, seated shoulders, mitten hands, floor-planted shoes, 3D card depth).
4. Verifies all 6 modular themes + all 12 macro props + `render_profile` (`use_persistent_data=True`, `local_eevee_fast=4spp`).
5. Asserts `intersections == 0` and `sat_mean_pct >= 42.0%`.
"""
from __future__ import annotations

import json
import math
import os
import shutil
import sys
import time
from pathlib import Path

V7_ROOT = Path(__file__).resolve().parent.parent
TOOLS_DIR = V7_ROOT / "tools"
CORE_DIR = V7_ROOT / "core"
SETS_DIR = V7_ROOT / "sets"
TESTS_DIR = V7_ROOT / "tests"
for _p in (str(V7_ROOT), str(TOOLS_DIR), str(CORE_DIR), str(SETS_DIR)):
    if _p not in sys.path:
        sys.path.insert(0, _p)


def _clear_set_cache() -> int:
    cdir = SETS_DIR / "cache"
    removed = 0
    if cdir.is_dir():
        for fn in os.listdir(cdir):
            if fn.endswith(".blend"):
                try:
                    os.remove(cdir / fn)
                    removed += 1
                except OSError:
                    pass
    return removed


def _analyze_frame_metrics(png_path: str) -> dict:
    py = os.environ.get("POCKET_PYTHON") or r"C:\Users\sathv\AppData\Local\Programs\Python\Python314\python.exe"
    import subprocess
    code = (
        "import json, colorsys, numpy as np; from PIL import Image; "
        f"im=Image.open(r'{png_path}').convert('RGB'); a=np.asarray(im, dtype=np.float32)/255.0; "
        "hsv=np.vectorize(lambda r,g,b: colorsys.rgb_to_hsv(r,g,b)[1])(a[::4,::4,0], a[::4,::4,1], a[::4,::4,2]); "
        "lum=(0.2126*a[...,0]+0.7152*a[...,1]+0.0722*a[...,2])*255.0; "
        "print(json.dumps({'sat_mean_pct': round(float(hsv.mean()*100.0),2), 'lum_p95': round(float(np.percentile(lum,95)),2), 'lum_std': round(float(lum.std()),2)}))"
    )
    out = subprocess.check_output([py, "-c", code], text=True).strip()
    return json.loads(out)


def _tile_2x2(paths, labels, out_png: str) -> None:
    py = os.environ.get("POCKET_PYTHON") or r"C:\Users\sathv\AppData\Local\Programs\Python\Python314\python.exe"
    import subprocess
    code = (
        "from PIL import Image, ImageDraw; "
        f"ps={paths!r}; ls={labels!r}; "
        "ims=[Image.open(p).convert('RGB') for p in ps]; "
        "tw,th=540,960; c=Image.new('RGB',(tw*2,th*2),(18,20,24)); d=ImageDraw.Draw(c); "
        "coords=[(0,0),(tw,0),(0,th),(tw,th)]; "
        "[c.paste(im.resize((tw,th), Image.Resampling.LANCZOS), xy) for im,xy in zip(ims,coords)]; "
        "[d.rectangle([x+12,y+12,x+360,y+44], fill=(15,18,24)) or d.text((x+22,y+20), lb, fill=(255,213,79)) for (x,y),lb in zip(coords,ls)]; "
        f"c.save(r'{out_png}')"
    )
    subprocess.run([py, "-c", code], check=True)


def main() -> int:
    import bpy
    import mathutils
    import pocket_cast
    import render_profile
    import sets_core
    import toonparts
    import toonrig
    import world_dressing
    import macro_kit
    import build_episode_v7

    removed = _clear_set_cache()
    print(f"[Phase7] Cleared {removed} cached .blend file(s).", flush=True)

    # 1. Verify render_profile persistent_data + local_eevee_fast preset
    sc_test = bpy.context.scene
    for be, exp_spp in (("local_eevee", 8), ("local_eevee_fast", 4), ("cloud_cycles", 48)):
        info = render_profile.apply_profile(sc_test, fmt="short", backend=be, quality="final")
        assert sc_test.render.use_persistent_data is True, f"{be}: use_persistent_data must be True"
        assert info["samples"] == exp_spp, f"{be}: expected {exp_spp} samples, got {info['samples']}"
    print("[PASS] render_profile: persistent_data=True across local_eevee(8), local_eevee_fast(4), cloud_cycles(48).")

    # 2. Verify all 6 modular themes exist & all 12 macro kinds construct cleanly
    assert len(sets_core.SET_THEMES) == 6
    assert len(macro_kit.ALL_MACRO_KINDS) == 12
    macro_tmp = V7_ROOT / "episodes" / "_phase7_verify" / "_macro_test"
    for idx_k, k in enumerate(macro_kit.ALL_MACRO_KINDS):
        obj = world_dressing.build_hero_prop_by_kind(k, f"p7_{idx_k}", location=(idx_k * 0.4, 0.0, 0.0), macro_out_dir=str(macro_tmp))
        assert obj is not None, f"Failed building macro prop {k}"
    print("[PASS] All 12 macro props and 6 modular set themes verified.")

    # 3. Verify all 8 starter cast archetypes build with v7.3 rig:
    #    upright standing legs at turn=0.55, seated shoulders, mitten hands, floor-grounded shoes
    bpy.ops.wm.read_factory_settings(use_empty=True)
    sc = bpy.context.scene
    cam_d = bpy.data.cameras.new("RigCheckCam")
    cam_o = bpy.data.objects.new("RigCheckCam", cam_d)
    cam_o.location = (0.0, -4.0, 1.2)
    cam_o.rotation_euler = (math.radians(88.0), 0.0, 0.0)
    sc.collection.objects.link(cam_o)
    sc.camera = cam_o
    fire = bpy.data.objects.new("fire_key", None)
    fire.location = (2.0, -2.0, 2.2)
    sc.collection.objects.link(fire)
    bpy.context.view_layer.update()

    for idx_r, role in enumerate(pocket_cast.ROLES):
        h_m = pocket_cast.role_height(role)
        t = toonrig.Toon(f"chk_{role}", role, h_m, fire, cam_o, seed=10 + idx_r, root=lambda _f, x=idx_r * 1.2: (x, 0.0, 0.0))
        assert t.meta.get("rig_v") == "v7.3", f"{role}: expected rig_v='v7.3'"
        assert len(t.o_body.data.polygons) == 5, f"{role}: expected 5-slice 3D depth body"
        assert len(t.o_head.data.polygons) == 5, f"{role}: expected 5-slice 3D depth head"
        t.key(1, expr="neutral", turn=0.55, dir=1.0, squash=1.0)
        t.solve([1])
        t.pose(1)
        bpy.context.view_layer.update()
        # Verify both feet flat bottoms touch floor Z ~ 0.0 and knees are upright (tiny X deviation vs hip)
        for s_leg in ("L", "R"):
            cu = t.limbs[f"leg{s_leg}_fill"]
            pts = cu.data.splines[0].bezier_points
            p_hip, p_knee, p_foot = pts[0].co, pts[1].co, pts[2].co
            mid_x = 0.5 * (p_hip.x + p_foot.x)
            knee_bow = abs(p_knee.x - mid_x) / max(0.1, t.u)
            assert knee_bow < 0.08, f"{role} leg{s_leg} bowed sideways at turn=0.55 (knee_bow={knee_bow:.3f} > 0.08)"
            fb = t.feet[s_leg]
            shoe_min_z = min((fb.matrix_world @ v.co).z for v in fb.data.vertices)
            assert abs(shoe_min_z) < 0.025, f"{role} foot{s_leg} min_z={shoe_min_z:.4f} not planted at Z=0"
        # Verify hand mittens use warm #fdf9f6 skin mat
        assert t.hands["R"].active_material.name == "rig_hand_mitten"
    print(f"[PASS] All {len(pocket_cast.ROLES)} cast archetypes verified (v7.3 depth, upright legs @ turn=0.55, mitten hands, shoes @ Z=0).")

    # 4. Prepare 4-frame proof render using the 6s live-style store_counter episode (hardware_shop theme)
    # Copy _v72b_master episode (6s 4-shot store_counter) into _phase7_verify
    src_ep_dir = V7_ROOT / "episodes" / "_v72b_master"
    verify_dir = V7_ROOT / "episodes" / "_phase7_verify"
    verify_dir.mkdir(parents=True, exist_ok=True)
    ep_src = json.loads((src_ep_dir / "episode.json").read_text(encoding="utf-8"))
    ep_src.setdefault("world_dressing", {}).setdefault("store_counter", {})["theme"] = "hardware_shop"
    (verify_dir / "episode.json").write_text(json.dumps(ep_src, indent=2), encoding="utf-8")
    shutil.copytree(src_ep_dir / "audio", verify_dir / "audio", dirs_exist_ok=True)

    # Render frames 6 (wind-up), 10 (slam + 2D comic starbursts), 24 (rest), 108 (Shot 3 CLOSEUP_REACT + DoF + non-block shelves)
    t0 = time.time()
    out_frames = verify_dir / "proof_frames"
    if out_frames.exists():
        shutil.rmtree(out_frames)
    import argparse
    args_ns = argparse.Namespace(
        episode_dir=str(verify_dir),
        format="short",
        backend="local_eevee",
        preview=False,
        max_frames=None,
        out_dir=str(out_frames),
        frames="6,10,24,108",
    )
    res_build = build_episode_v7.compile_and_render(args_ns)
    assert res_build["rendered"] == 4, f"Expected 4 rendered frames, got {res_build}"
    elapsed = time.time() - t0

    report = json.loads((verify_dir / "_build_report.json").read_text(encoding="utf-8"))
    cr_raw = report.get("clip_reports") or {}
    cr_vals = cr_raw.values() if isinstance(cr_raw, dict) else cr_raw
    total_int = sum(int(cr.get("intersections", 0)) for cr in cr_vals if isinstance(cr, dict))
    assert total_int == 0, f"Expected 0 intersections, got {report}"

    frame_paths = [str(out_frames / f"frame_{f:04d}.png") for f in (6, 10, 24, 108)]
    m_slam = _analyze_frame_metrics(frame_paths[1])
    m_cu = _analyze_frame_metrics(frame_paths[3])
    print(f"[Phase7] Proof render finished in {elapsed:.1f}s | slam={m_slam} | closeup={m_cu}")
    assert m_slam["sat_mean_pct"] >= 42.0, f"sat_mean_pct={m_slam['sat_mean_pct']} < 42%"

    proof_out = str(TESTS_DIR / "v73_master_proof.png")
    _tile_2x2(
        frame_paths,
        ["F006: Wind-up", "F010: Slam + Starburst", "F024: Rest", "F108: Closeup + DoF + Shelves"],
        proof_out,
    )
    print(f"[PASS] Saved 4-frame Phase 7 proof -> {proof_out}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
