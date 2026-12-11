"""Package a v7_blender episode .blend + assets into a portable cloud-render zip."""
from __future__ import annotations

import argparse
import json
import os
import shutil
import tempfile
import zipfile
from typing import Dict, Iterable, List, Optional


CLOUD_RUNNER_SOURCE = '''"""Headless cloud render entrypoint executed inside Colab/Kaggle Blender."""
import argparse
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
if HERE not in sys.path:
    sys.path.insert(0, HERE)

import bpy
from core.render_profile import apply_profile, should_skip_frame


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--fmt", default="short", choices=("short", "long"))
    ap.add_argument("--backend", default="cloud_cycles", choices=("local_eevee", "cloud_cycles"))
    ap.add_argument("--quality", default="final", choices=("preview", "final"))
    ap.add_argument("--out-dir", default=os.path.join(HERE, "frames"))
    ap.add_argument("--start", type=int, default=None)
    ap.add_argument("--end", type=int, default=None)
    args = ap.parse_args()

    sc = bpy.context.scene
    info = apply_profile(sc, fmt=args.fmt, backend=args.backend, quality=args.quality)
    print(f"[cloud_render] profile={info}")

    os.makedirs(args.out_dir, exist_ok=True)
    f0 = args.start if args.start is not None else sc.frame_start
    f1 = args.end if args.end is not None else sc.frame_end
    for f in range(f0, f1 + 1):
        out_png = os.path.join(args.out_dir, f"frame_{f:04d}.png")
        if should_skip_frame(out_png):
            continue
        sc.frame_set(f)
        sc.render.filepath = out_png
        bpy.ops.render.render(write_still=True)


if __name__ == "__main__":
    main()
'''


def _pack_inside_blender(blend_path: str, out_blend_path: str) -> None:
    """Open blend_path inside Blender, pack external files, make paths relative, and save."""
    import bpy

    bpy.ops.wm.open_mainfile(filepath=os.path.abspath(blend_path))
    try:
        bpy.ops.file.make_paths_relative()
    except Exception:
        pass
    try:
        bpy.ops.file.pack_all()
    except Exception as exc:
        print(f"[cloud_bundle] pack_all warning: {exc}")
    bpy.ops.wm.save_as_mainfile(filepath=os.path.abspath(out_blend_path), copy=True)


def _iter_tree_files(root: str) -> Iterable[str]:
    for dirpath, _dirnames, filenames in os.walk(root):
        if "__pycache__" in dirpath:
            continue
        for fn in filenames:
            if fn.endswith(".pyc"):
                continue
            yield os.path.join(dirpath, fn)


def pack_bundle(
    blend_path: str,
    out_zip_path: str,
    asset_dirs: Optional[List[str]] = None,
    extra_files: Optional[List[str]] = None,
    core_dir: Optional[str] = None,
    pack_in_blender: bool = False,
    metadata: Optional[Dict[str, object]] = None,
) -> str:
    """Create a portable zip with scene.blend, core/, external textures/assets, and runner."""
    blend_abs = os.path.abspath(blend_path)
    if not os.path.isfile(blend_abs):
        raise FileNotFoundError(f"Blend file not found: {blend_abs}")

    if core_dir is None:
        v7_root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
        core_dir = os.path.join(v7_root, "core")

    out_abs = os.path.abspath(out_zip_path)
    os.makedirs(os.path.dirname(out_abs), exist_ok=True)

    with tempfile.TemporaryDirectory(prefix="v7_bundle_") as tmp:
        stage_blend = os.path.join(tmp, "scene.blend")
        if pack_in_blender:
            _pack_inside_blender(blend_abs, stage_blend)
        else:
            shutil.copy2(blend_abs, stage_blend)

        manifest: Dict[str, object] = {
            "source_blend": os.path.basename(blend_abs),
            "packed_inside_blender": pack_in_blender,
            "assets": [],
            "extras": [],
        }
        if metadata:
            manifest.update(metadata)

        with zipfile.ZipFile(out_abs, "w", compression=zipfile.ZIP_DEFLATED) as zf:
            zf.write(stage_blend, "scene.blend")
            zf.writestr("render_cloud.py", CLOUD_RUNNER_SOURCE)

            # Include core/ package so cloud runner has render_profile + shaders
            if os.path.isdir(core_dir):
                for fp in _iter_tree_files(core_dir):
                    rel = os.path.relpath(fp, os.path.dirname(core_dir)).replace("\\", "/")
                    zf.write(fp, rel)

            # Include external asset/texture/face directories with clean relative paths
            for adir in asset_dirs or []:
                adir_abs = os.path.abspath(adir)
                if not os.path.isdir(adir_abs):
                    continue
                base_name = os.path.basename(adir_abs)
                for fp in _iter_tree_files(adir_abs):
                    rel = f"assets/{base_name}/" + os.path.relpath(fp, adir_abs).replace("\\", "/")
                    zf.write(fp, rel)
                manifest["assets"].append(base_name)

            for ef in extra_files or []:
                ef_abs = os.path.abspath(ef)
                if os.path.isfile(ef_abs):
                    bn = os.path.basename(ef_abs)
                    zf.write(ef_abs, bn)
                    manifest["extras"].append(bn)

            zf.writestr("bundle_manifest.json", json.dumps(manifest, indent=2))

    return out_abs


def main() -> None:
    ap = argparse.ArgumentParser(description="Package v7_blender scene into a cloud render zip")
    ap.add_argument("blend", help="Path to input .blend file")
    ap.add_argument("out_zip", help="Output bundle .zip path")
    ap.add_argument("--assets", nargs="*", default=[], help="External texture/faces/parts dirs")
    ap.add_argument("--extra", nargs="*", default=[], help="Extra files (e.g. episode.json)")
    ap.add_argument("--pack-in-blender", action="store_true", help="Run inside Blender bpy to pack_all()")
    args = ap.parse_args()

    out = pack_bundle(
        args.blend,
        args.out_zip,
        asset_dirs=args.assets,
        extra_files=args.extra,
        pack_in_blender=args.pack_in_blender,
    )
    print(f"Created cloud bundle: {out}")


if __name__ == "__main__":
    main()
