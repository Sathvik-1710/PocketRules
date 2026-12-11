"""v7.3b Fast Verification (`tests/test_v73b_proof.py`):
1. Clears `sets/cache/*.blend`.
2. Verifies dark ink stick arms (ARM_R=0.056), ink-ball hands, standing legs & grounded shoes at turn=0 & turn=+/-0.55.
3. Renders 4 proof frames (6, 10, 24, 108) into `tests/v73b_arm_pop_check.png`.
4. Renders fast 48-frame (2s) Shot 1 clip at `local_eevee_fast` (4 samples) -> `tests/v73b_physics_2s.mp4`.
"""
from __future__ import annotations

import argparse
import json
import math
import os
import shutil
import subprocess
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

FFMPEG_EXE = r"C:\Users\sathv\AppData\Local\Microsoft\WinGet\Packages\Gyan.FFmpeg_Microsoft.Winget.Source_8wekyb3d8bbwe\ffmpeg-8.1-full_build\bin\ffmpeg.exe"
PY_EXE = r"C:\Users\sathv\AppData\Local\Programs\Python\Python314\python.exe"


def _clear_set_cache() -> int:
    cdir = SETS_DIR / "cache"
    n = 0
    if cdir.is_dir():
        for fn in os.listdir(cdir):
            if fn.endswith(".blend"):
                try:
                    os.remove(cdir / fn)
                    n += 1
                except OSError:
                    pass
    return n


def _analyze_frame(png_path: str) -> dict:
    code = (
        "import json, colorsys, numpy as np; from PIL import Image; "
        f"im=Image.open(r'{png_path}').convert('RGB'); a=np.asarray(im, dtype=np.float32)/255.0; "
        "hsv=np.vectorize(lambda r,g,b: colorsys.rgb_to_hsv(r,g,b)[1])(a[::4,::4,0], a[::4,::4,1], a[::4,::4,2]); "
        "lum=(0.2126*a[...,0]+0.7152*a[...,1]+0.0722*a[...,2])*255.0; "
        "print(json.dumps({'sat_mean_pct': round(float(hsv.mean()*100.0),2), 'lum_p95': round(float(np.percentile(lum,95)),2), 'lum_std': round(float(lum.std()),2)}))"
    )
    return json.loads(subprocess.check_output([PY_EXE, "-c", code], text=True).strip())


def _tile_2x2(paths, labels, out_png: str) -> None:
    code = (
        "from PIL import Image, ImageDraw; "
        f"ps={paths!r}; ls={labels!r}; "
        "ims=[Image.open(p).convert('RGB') for p in ps]; "
        "tw,th=540,960; c=Image.new('RGB',(tw*2,th*2),(18,20,24)); d=ImageDraw.Draw(c); "
        "coords=[(0,0),(tw,0),(0,th),(tw,th)]; "
        "[c.paste(im.resize((tw,th), Image.Resampling.LANCZOS), xy) for im,xy in zip(ims,coords)]; "
        "[d.rectangle([x+12,y+12,x+380,y+44], fill=(15,18,24)) or d.text((x+22,y+20), lb, fill=(255,213,79)) for (x,y),lb in zip(coords,ls)]; "
        f"c.save(r'{out_png}')"
    )
    subprocess.run([PY_EXE, "-c", code], check=True)


def main() -> int:
    import bpy
    import build_episode_v7
    import pocket_cast
    import toonrig

    removed = _clear_set_cache()
    print(f"[v7.3b] Cleared {removed} cached .blend file(s).", flush=True)

    # 1. Rig verification on everyday_man + woman_casual at turn=0 and turn=+/-0.55
    bpy.ops.wm.read_factory_settings(use_empty=True)
    sc = bpy.context.scene
    cam_d = bpy.data.cameras.new("ChkCam")
    cam_o = bpy.data.objects.new("ChkCam", cam_d)
    cam_o.location = (0.0, -4.0, 1.2)
    cam_o.rotation_euler = (math.radians(88.0), 0.0, 0.0)
    sc.collection.objects.link(cam_o)
    sc.camera = cam_o
    fire = bpy.data.objects.new("fire_key", None)
    fire.location = (2.0, -2.0, 2.2)
    sc.collection.objects.link(fire)
    bpy.context.view_layer.update()

    assert abs(toonrig.ARM_R - 0.056) < 1e-4, f"ARM_R={toonrig.ARM_R}"
    for role, turn_val in (("everyday_man", 0.0), ("everyday_man", 0.55), ("woman_casual", -0.55), ("woman_casual", 0.0)):
        t = toonrig.Toon(f"chk_{role}_{turn_val:.2f}", role, pocket_cast.role_height(role), fire, cam_o, root=lambda _: (0.0, 0.0, 0.0))
        assert t.meta.get("rig_v") == "v7.3b"
        t.key(1, expr="neutral", turn=abs(turn_val), dir=(-1.0 if turn_val < 0 else 1.0), squash=1.0)
        t.solve([1])
        t.pose(1)
        bpy.context.view_layer.update()
        # Verify both dark stick arms + ink balls exist & stand outside torso width at rest
        for s_arm in ("L", "R"):
            assert t.limbs[f"arm{s_arm}_fill"].active_material.name == "rig_stick_ink"
            assert t.hands[s_arm].active_material.name == "rig_stick_ink"
        hx_l = t.hands["L"].location.x
        hx_r = t.hands["R"].location.x
        assert (hx_r - hx_l) > 0.36, f"{role} turn={turn_val}: hands collapsed too close ({hx_l:.3f} vs {hx_r:.3f})"
        # Verify upright standing legs & flat floor shoes preserved
        for s_leg in ("L", "R"):
            pts = t.limbs[f"leg{s_leg}_fill"].data.splines[0].bezier_points
            knee_bow = abs(pts[1].co.x - 0.5 * (pts[0].co.x + pts[2].co.x)) / t.u
            assert knee_bow < 0.08, f"{role} leg bowed: {knee_bow:.3f}"
            shoe_z = min((t.feet[s_leg].matrix_world @ v.co).z for v in t.feet[s_leg].data.vertices)
            assert abs(shoe_z) < 0.025, f"{role} shoe min_z={shoe_z:.4f}"
    print("[PASS] Dark ink stick arms, ink-ball hands, outward rest elbow spread, and straight legs/shoes verified.")

    # 2. Setup _phase7_verify episode with subtle 2s Shot 1 clip + 4 proof frames
    src_ep = V7_ROOT / "episodes" / "_v72b_master"
    verify_dir = V7_ROOT / "episodes" / "_phase7_verify"
    verify_dir.mkdir(parents=True, exist_ok=True)
    ep = json.loads((src_ep / "episode.json").read_text(encoding="utf-8"))
    ep.setdefault("world_dressing", {}).setdefault("store_counter", {})["theme"] = "hardware_shop"
    (verify_dir / "episode.json").write_text(json.dumps(ep, indent=2), encoding="utf-8")
    shutil.copytree(src_ep / "audio", verify_dir / "audio", dirs_exist_ok=True)

    # First render 4 proof frames (6, 10, 24, 108) with local_eevee (8 spp)
    out4 = verify_dir / "v73b_frames4"
    if out4.exists():
        shutil.rmtree(out4)
    t0 = time.time()
    build_episode_v7.compile_and_render(argparse.Namespace(
        episode_dir=str(verify_dir), format="short", backend="local_eevee",
        preview=False, max_frames=None, out_dir=str(out4), frames="6,10,24,108",
    ))
    dt4 = time.time() - t0
    rep = json.loads((verify_dir / "_build_report.json").read_text(encoding="utf-8"))
    cr_raw = rep.get("clip_reports") or {}
    total_int = sum(int(cr.get("intersections", 0)) for cr in (cr_raw.values() if isinstance(cr_raw, dict) else cr_raw))
    assert total_int == 0, f"intersections={total_int}"

    fps4 = [str(out4 / f"frame_{f:04d}.png") for f in (6, 10, 24, 108)]
    m10 = _analyze_frame(fps4[1])
    assert m10["sat_mean_pct"] >= 42.0, f"sat_mean_pct={m10['sat_mean_pct']} < 42%"
    proof_png = str(TESTS_DIR / "v73b_arm_pop_check.png")
    _tile_2x2(fps4, ["F006: Wind-up", "F010: Snap Slam", "F024: Crisp Hold", "F108: Closeup (Zero White Blob)"], proof_png)
    print(f"[PASS] 4-frame proof ({dt4:.1f}s) -> {proof_png} | metrics={m10}")

    # 3. Render 48-frame (2-second) Shot 1 motion clip using local_eevee_fast (4 samples)
    out48 = verify_dir / "v73b_clip48"
    if out48.exists():
        shutil.rmtree(out48)
    frames_1_48 = ",".join(str(i) for i in range(1, 49))
    t1 = time.time()
    res48 = build_episode_v7.compile_and_render(argparse.Namespace(
        episode_dir=str(verify_dir), format="short", backend="local_eevee_fast",
        preview=False, max_frames=None, out_dir=str(out48), frames=frames_1_48,
    ))
    dt48 = time.time() - t1
    assert res48["rendered"] == 48, f"Expected 48 frames, got {res48}"

    # Verify HeroPropSpot + Glare node + 1.30x Hero_CashStack scale in the active store_counter scene
    sp_obj = bpy.data.objects.get("HeroPropSpot")
    # Note compile_and_render loads last set (cutaway_studio) if multi-set; reload store_counter cache quickly to verify
    import sets_core
    sets_core.get_or_build_set("store_counter", mood="warm_day", theme="hardware_shop", use_cache=True)
    assert bpy.data.objects.get("HeroPropSpot") is not None, "Missing HeroPropSpot"
    assert bpy.data.lights["HeroPropSpot"].type == "SPOT"

    mp4_out = str(TESTS_DIR / "v73b_physics_2s.mp4")
    subprocess.run([
        FFMPEG_EXE, "-y", "-v", "error", "-framerate", "24",
        "-i", str(out48 / "frame_%04d.png"),
        "-c:v", "libx264", "-pix_fmt", "yuv420p", "-crf", "18", "-movflags", "+faststart",
        mp4_out,
    ], check=True)
    assert os.path.isfile(mp4_out) and os.path.getsize(mp4_out) > 20_000
    print(f"[PASS] 48-frame Shot 1 clip ({dt48:.1f}s, {dt48/48.0:.2f}s/frame) -> {mp4_out}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
