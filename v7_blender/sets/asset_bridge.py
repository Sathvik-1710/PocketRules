"""Read-only bridge to locally cached Poly Haven glTF models, PBR textures, and HDRIs.

Scans primary (`D:/v/rick-match/assets`) and secondary (`D:/Roshan/PR3_Blender/assets/polyhaven`)
caches without copying or modifying any source files, and provides graceful procedural PBR
fallbacks if a texture or model is absent.
"""
from __future__ import annotations

import math
import os
import re
from typing import Any, Dict, List, Optional, Sequence, Tuple

PRIMARY_CACHE = r"D:\v\rick-match\assets"
SECONDARY_CACHE = r"D:\Roshan\PR3_Blender\assets\polyhaven"

DEFAULT_ROOTS: Tuple[str, ...] = (PRIMARY_CACHE, SECONDARY_CACHE)

_INDEX_CACHE: Optional[Dict[str, Any]] = None
_GLTF_TEMPLATE_CACHE: Dict[str, List[str]] = {}


def _cache_roots(roots: Optional[Sequence[str]] = None) -> List[str]:
    if roots:
        return [os.path.abspath(r) for r in roots if r and os.path.isdir(r)]
    env = os.environ.get("POCKET_ASSET_ROOTS", "")
    cand = [p for p in env.split(os.pathsep) if p.strip()] if env else list(DEFAULT_ROOTS)
    return [os.path.abspath(r) for r in cand if os.path.isdir(r)]


def build_index(roots: Optional[Sequence[str]] = None, force: bool = False) -> Dict[str, Any]:
    """Walk local asset caches once and index textures, HDRIs, and .gltf files."""
    global _INDEX_CACHE
    if _INDEX_CACHE is not None and not force and roots is None:
        return _INDEX_CACHE

    tex_entries: List[Dict[str, Any]] = []
    hdris: List[Tuple[str, str]] = []
    gltfs: List[Tuple[str, str]] = []

    for root_idx, root in enumerate(_cache_roots(roots)):
        for dirpath, _dirnames, filenames in os.walk(root):
            fn_map = {fn.lower(): os.path.join(dirpath, fn) for fn in filenames}
            rel = os.path.relpath(dirpath, root).lower()

            for fn_low, full in sorted(fn_map.items()):
                if fn_low.endswith(".hdr"):
                    hdris.append((rel + "/" + fn_low, full))
                elif fn_low.endswith(".gltf"):
                    gltfs.append((rel + "/" + fn_low, full))

            # Detect standalone material folders (`Diffuse.jpg`, `Rough.jpg`, `nor_gl.jpg`)
            # OR named `*_diff*` texture files. Avoid mistaking glTF model subfolder textures
            # unless queried explicitly.
            diff_file = None
            rough_file = None
            nor_file = None
            ao_file = None
            for fn_low, full in sorted(fn_map.items()):
                if not fn_low.endswith((".jpg", ".jpeg", ".png")):
                    continue
                if fn_low.startswith("diffuse.") or "_diff_" in fn_low or fn_low.endswith("_diff.jpg") or fn_low.endswith("_diff.png"):
                    diff_file = diff_file or full
                elif fn_low.startswith("rough.") or "_rough_" in fn_low or fn_low.endswith("_rough.jpg"):
                    rough_file = rough_file or full
                elif fn_low.startswith("nor_gl.") or fn_low.startswith("nor_dx.") or "_nor_" in fn_low:
                    nor_file = nor_file or full
                elif fn_low.startswith("ao.") or "_ao_" in fn_low:
                    ao_file = ao_file or full

            if diff_file:
                is_model_tex = "textures" in rel.split(os.sep) or any(f.endswith(".gltf") for f in fn_map)
                tex_entries.append({
                    "key": rel.replace("\\", "/"),
                    "name": os.path.basename(dirpath).lower(),
                    "priority": (1 if is_model_tex else 0) * 10 + root_idx,
                    "diff": diff_file,
                    "rough": rough_file,
                    "nor": nor_file,
                    "ao": ao_file,
                    "folder": dirpath,
                })

    idx = {"textures": tex_entries, "hdris": hdris, "gltfs": gltfs}
    if roots is None:
        _INDEX_CACHE = idx
    return idx


def _match_score(keyword: str, candidate: str) -> int:
    kw = (keyword or "").strip().lower()
    if not kw:
        return 1
    tokens = [t for t in re.split(r"[\s_\-/]+", kw) if t]
    cand = candidate.lower()
    if kw == cand or f"/{kw}" in cand or cand.endswith(f"/{kw}"):
        return 100
    if kw in cand:
        return 70
    hits = sum(1 for t in tokens if t in cand)
    if hits == len(tokens):
        return 50 + hits
    return hits * 10 if hits > 0 else 0


def find_texture(keyword: str) -> Optional[Dict[str, Optional[str]]]:
    """Return `{diff, rough, nor, ao, folder}` for the best matching cached texture, or None."""
    idx = build_index()
    best: Optional[Tuple[int, int, Dict[str, Any]]] = None
    for entry in idx["textures"]:
        score = max(_match_score(keyword, entry["name"]), _match_score(keyword, entry["key"]))
        if score <= 0:
            continue
        rank = (score, -entry["priority"], entry)
        if best is None or (rank[0], rank[1]) > (best[0], best[1]):
            best = rank
    if best is None:
        return None
    e = best[2]
    return {
        "diff": e["diff"],
        "rough": e["rough"],
        "nor": e["nor"],
        "ao": e["ao"],
        "folder": e["folder"],
    }


def find_hdri(keyword: str = "") -> Optional[str]:
    """Return path to matching cached .hdr file (or primary sky HDRI if keyword empty)."""
    idx = build_index()
    hdris = idx["hdris"]
    if not hdris:
        return None
    if not keyword:
        # Prefer 2k/4k sky HDRI
        for key, path in hdris:
            if "puresky" in key or "kloofendal" in key:
                return path
        return hdris[0][1]
    scored = sorted(
        ((_match_score(keyword, k), -i, p) for i, (k, p) in enumerate(hdris)),
        reverse=True,
    )
    if scored and scored[0][0] > 0:
        return scored[0][2]
    return hdris[0][1]


def find_gltf(keyword: str) -> Optional[str]:
    """Return path to matching cached .gltf model, or None."""
    idx = build_index()
    scored = sorted(
        ((_match_score(keyword, k), -i, p) for i, (k, p) in enumerate(idx["gltfs"])),
        reverse=True,
    )
    if scored and scored[0][0] > 0:
        return scored[0][2]
    return None


def make_pbr_material(
    name: str,
    keyword: Optional[str] = None,
    fallback_color: Tuple[float, float, float, float] = (0.45, 0.42, 0.38, 1.0),
    uv_scale: Tuple[float, float, float] = (1.0, 1.0, 1.0),
    roughness: float = 0.72,
    metallic: float = 0.0,
    box_blend: float = 0.2,
    tint: Optional[Tuple[float, float, float, float]] = None,
    tint_fac: float = 0.25,
):
    """Build a Blender Principled BSDF using cached Poly Haven maps or a stylized procedural fallback."""
    import bpy

    existing = bpy.data.materials.get(name)
    if existing is not None:
        return existing

    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    N = nt.nodes
    L = nt.links.new
    bsdf = N.get("Principled BSDF") or N.new("ShaderNodeBsdfPrincipled")
    bsdf.inputs["Roughness"].default_value = float(roughness)
    if "Metallic" in bsdf.inputs:
        bsdf.inputs["Metallic"].default_value = float(metallic)

    tex_maps = find_texture(keyword) if keyword else None
    tc = N.new("ShaderNodeTexCoord")
    mp = N.new("ShaderNodeMapping")
    mp.inputs["Scale"].default_value = tuple(float(v) for v in uv_scale)

    if tex_maps and tex_maps.get("diff") and os.path.isfile(str(tex_maps["diff"])):
        L(tc.outputs["Object"], mp.inputs["Vector"])
        td = N.new("ShaderNodeTexImage")
        td.image = bpy.data.images.load(tex_maps["diff"], check_existing=True)
        td.projection = "BOX"
        td.projection_blend = float(box_blend)
        L(mp.outputs["Vector"], td.inputs["Vector"])
        col_out = td.outputs["Color"]

        if tint is not None and tint_fac > 0.0:
            mix_n = N.new("ShaderNodeMix")
            mix_n.data_type = "RGBA"
            mix_n.blend_type = "MULTIPLY"
            mix_n.inputs["Factor"].default_value = float(tint_fac)
            L(col_out, mix_n.inputs["A"])
            mix_n.inputs["B"].default_value = tuple(tint) if len(tint) == 4 else tuple(tint) + (1.0,)
            col_out = mix_n.outputs["Result"]
        L(col_out, bsdf.inputs["Base Color"])

        if tex_maps.get("rough") and os.path.isfile(str(tex_maps["rough"])):
            tr = N.new("ShaderNodeTexImage")
            tr.image = bpy.data.images.load(tex_maps["rough"], check_existing=True)
            tr.image.colorspace_settings.name = "Non-Color"
            tr.projection = "BOX"
            tr.projection_blend = float(box_blend)
            L(mp.outputs["Vector"], tr.inputs["Vector"])
            L(tr.outputs["Color"], bsdf.inputs["Roughness"])

        if tex_maps.get("nor") and os.path.isfile(str(tex_maps["nor"])):
            tn = N.new("ShaderNodeTexImage")
            tn.image = bpy.data.images.load(tex_maps["nor"], check_existing=True)
            tn.image.colorspace_settings.name = "Non-Color"
            tn.projection = "BOX"
            tn.projection_blend = float(box_blend)
            L(mp.outputs["Vector"], tn.inputs["Vector"])
            nm = N.new("ShaderNodeNormalMap")
            nm.inputs["Strength"].default_value = 0.65
            L(tn.outputs["Color"], nm.inputs["Color"])
            L(nm.outputs["Normal"], bsdf.inputs["Normal"])
    else:
        # Graceful stylized procedural noise variation around fallback_color
        L(tc.outputs["Object"], mp.inputs["Vector"])
        noise = N.new("ShaderNodeTexNoise")
        noise.inputs["Scale"].default_value = 6.5
        noise.inputs["Detail"].default_value = 3.0
        L(mp.outputs["Vector"], noise.inputs["Vector"])
        c_dark = tuple(max(0.0, c * 0.84) for c in fallback_color[:3]) + (1.0,)
        c_lit = tuple(min(1.0, c * 1.12) for c in fallback_color[:3]) + (1.0,)
        mix_n = N.new("ShaderNodeMix")
        mix_n.data_type = "RGBA"
        L(noise.outputs["Fac"], mix_n.inputs["Factor"])
        mix_n.inputs["A"].default_value = c_dark
        mix_n.inputs["B"].default_value = c_lit
        L(mix_n.outputs["Result"], bsdf.inputs["Base Color"])

    return m


def import_gltf(
    keyword: str,
    location: Tuple[float, float, float] = (0.0, 0.0, 0.0),
    rotation: Tuple[float, float, float] = (0.0, 0.0, 0.0),
    scale: float | Tuple[float, float, float] = 1.0,
    target_height_m: Optional[float] = None,
    name_prefix: Optional[str] = None,
    collection: Any = None,
) -> Optional[Any]:
    """Import a cached Poly Haven .gltf asset under a single transform Empty root."""
    import bpy
    from mathutils import Vector

    gltf_path = find_gltf(keyword)
    if not gltf_path or not os.path.isfile(gltf_path):
        print(f"[asset_bridge] WARN: gltf not found for {keyword!r}; skipping.", flush=True)
        return None

    col = collection or bpy.context.scene.collection
    scl = (scale, scale, scale) if isinstance(scale, (int, float)) else tuple(scale)

    before = set(bpy.data.objects)
    bpy.ops.import_scene.gltf(filepath=gltf_path)
    added = [o for o in bpy.data.objects if o not in before]
    if not added:
        return None

    root_name = name_prefix or f"prop_{re.sub(r'[^A-Za-z0-9_]+', '_', keyword)}"
    root = bpy.data.objects.new(root_name, None)
    root.empty_display_type = "PLAIN_AXES"
    root.empty_display_size = 0.15
    col.objects.link(root)

    top_added = [o for o in added if o.parent is None]
    for obj in top_added:
        obj.parent = root
    for obj in added:
        if obj.name not in col.objects:
            try:
                col.objects.link(obj)
            except RuntimeError:
                pass
        for scene_col in list(obj.users_collection):
            if scene_col != col:
                try:
                    scene_col.objects.unlink(obj)
                except RuntimeError:
                    pass

    if target_height_m is not None and target_height_m > 0.0:
        bpy.context.view_layer.update()
        zs = [
            (o.matrix_world @ Vector(corner)).z
            for o in added if o.type == "MESH"
            for corner in o.bound_box
        ]
        if zs:
            raw_h = max(zs) - min(zs)
            if raw_h > 1e-4:
                norm_s = float(target_height_m) / raw_h
                scl = (scl[0] * norm_s, scl[1] * norm_s, scl[2] * norm_s)

    root.location = tuple(float(v) for v in location)
    root.rotation_euler = tuple(float(v) for v in rotation)
    root.scale = tuple(float(v) for v in scl)
    _GLTF_TEMPLATE_CACHE[keyword] = [o.name for o in added]
    return root
