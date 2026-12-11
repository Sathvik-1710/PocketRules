"""World-dressing, bespoke 3D hero props, shelf stockers, and atmospheric FX for v7_blender."""
from __future__ import annotations

import math
import os
import random
import sys
from typing import Any, Dict, List, Optional, Sequence, Tuple

SETS_DIR = os.path.dirname(os.path.abspath(__file__))
V7_ROOT = os.path.dirname(SETS_DIR)
for _p in (V7_ROOT, SETS_DIR, os.path.join(V7_ROOT, "core")):
    if _p not in sys.path:
        sys.path.insert(0, _p)

import asset_bridge


def _ensure_col(name: str, scene: Any = None):
    import bpy
    sc = scene or bpy.context.scene
    c = bpy.data.collections.get(name)
    if c is None:
        c = bpy.data.collections.new(name)
        sc.collection.children.link(c)
    return c


def _link(obj: Any, col: Any) -> None:
    if obj.name not in col.objects:
        col.objects.link(obj)
    for uc in list(obj.users_collection):
        if uc != col:
            try:
                uc.objects.unlink(obj)
            except RuntimeError:
                pass


def _solid_mat(name: str, color: Tuple[float, float, float], roughness: float = 0.65, metallic: float = 0.0):
    import bpy
    m = bpy.data.materials.get(name)
    if m is not None:
        return m
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    bsdf = m.node_tree.nodes.get("Principled BSDF")
    if bsdf:
        bsdf.inputs["Base Color"].default_value = (*color, 1.0)
        bsdf.inputs["Roughness"].default_value = float(roughness)
        if "Metallic" in bsdf.inputs:
            bsdf.inputs["Metallic"].default_value = float(metallic)
    return m


def _box_mesh(name: str, size: Tuple[float, float, float], loc: Tuple[float, float, float],
              mat: Any, col: Any, rot: Tuple[float, float, float] = (0.0, 0.0, 0.0),
              bevel: float = 0.008, parent: Any = None):
    import bpy
    bpy.ops.mesh.primitive_cube_add(size=1.0, location=loc)
    obj = bpy.context.active_object
    obj.name = name
    obj.scale = tuple(float(v) for v in size)
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    obj.rotation_euler = tuple(float(r) for r in rot)
    if bevel > 0.0:
        bv = obj.modifiers.new("Bevel", "BEVEL")
        bv.width = bevel
        bv.segments = 2
    if mat:
        obj.data.materials.append(mat)
    if parent is not None:
        obj.parent = parent
    _link(obj, col)
    return obj


def _build_styled_book(
    name: str,
    loc: Sequence[float],
    w: float,
    d: float,
    h: float,
    cover_mat: Any,
    band_mat: Any,
    pages_mat: Any,
    col: Any,
    rot: Tuple[float, float, float] = (0.0, 0.0, 0.0),
    parent: Any = None,
) -> Any:
    """Multi-part beveled hardcover shelf book: cover jacket + recessed ivory page block + spine band."""
    root = _box_mesh(name, (w, d, h), tuple(float(v) for v in loc), cover_mat, col, rot=rot, bevel=0.004, parent=parent)
    _box_mesh(f"{name}_pages", (w * 0.72, d * 0.88, h * 0.92), (0.0, 0.015, 0.0), pages_mat, col, bevel=0.002, parent=root)
    _box_mesh(f"{name}_band", (w * 1.04, 0.025, h * 0.16), (0.0, -d * 0.495, h * 0.22), band_mat, col, bevel=0.002, parent=root)
    _box_mesh(f"{name}_band2", (w * 1.04, 0.025, h * 0.09), (0.0, -d * 0.495, -h * 0.28), band_mat, col, bevel=0.002, parent=root)
    return root


def _build_styled_jar_or_can(
    name: str,
    loc: Sequence[float],
    radius: float,
    height: float,
    body_mat: Any,
    label_mat: Any,
    lid_mat: Any,
    col: Any,
    parent: Any = None,
) -> Any:
    """Multi-part pantry jar/can: ribbed container + contrast paper label band + metallic screw lid."""
    import bpy
    bpy.ops.mesh.primitive_cylinder_add(vertices=20, radius=float(radius), depth=float(height * 0.88),
                                       location=(float(loc[0]), float(loc[1]), float(loc[2]) + height * 0.44))
    body = bpy.context.active_object
    body.name = name
    body.data.materials.append(body_mat)
    if parent is not None:
        body.parent = parent
    _link(body, col)

    # Contrast label band
    bpy.ops.mesh.primitive_cylinder_add(vertices=20, radius=float(radius * 1.03), depth=float(height * 0.44),
                                       location=(0.0, 0.0, -height * 0.02))
    lbl = bpy.context.active_object
    lbl.name = f"{name}_label"
    lbl.data.materials.append(label_mat)
    lbl.parent = body
    _link(lbl, col)

    # Metallic stepped lid
    bpy.ops.mesh.primitive_cylinder_add(vertices=20, radius=float(radius * 0.92), depth=float(height * 0.14),
                                       location=(0.0, 0.0, height * 0.49))
    lid = bpy.context.active_object
    lid.name = f"{name}_lid"
    lid.data.materials.append(lid_mat)
    lid.parent = body
    _link(lid, col)
    return body


def populate_shelf(
    shelf_loc: Sequence[float],
    width_m: float = 0.95,
    shelf_zs: Sequence[float] = (0.42, 0.84, 1.26),
    style: str = "grocery",
    rot_z: float = 0.0,
    seed: int = 11,
    collection: Any = None,
) -> Any:
    """Populate a shelf unit with multi-part styled books, lidded/labeled jars & Poly Haven ceramic vases."""
    import bpy

    col = collection or _ensure_col("World_Dressing")
    rng = random.Random(seed)
    root = bpy.data.objects.new(f"ShelfStock_{style}_{seed}", None)
    root.location = tuple(float(v) for v in shelf_loc)
    root.rotation_euler = (0.0, 0.0, float(rot_z))
    _link(root, col)

    # Muted heritage/cinema palette (zero bright primary flat cubes)
    palette = (
        [(0.42, 0.24, 0.16), (0.20, 0.30, 0.38), (0.56, 0.38, 0.18), (0.24, 0.36, 0.26), (0.64, 0.56, 0.44)]
        if style == "grocery"
        else [(0.16, 0.24, 0.38), (0.44, 0.18, 0.18), (0.18, 0.34, 0.24), (0.52, 0.38, 0.18), (0.28, 0.24, 0.22)]
    )
    mats = [_solid_mat(f"StockMutedMat_{style}_{i}", c, roughness=0.58) for i, c in enumerate(palette)]
    m_label = _solid_mat("StockLabelLinen", (0.84, 0.78, 0.66), roughness=0.65)
    m_pages = _solid_mat("BookPagesIvory", (0.86, 0.82, 0.72), roughness=0.84)
    m_lid = _solid_mat("StockLidBrass", (0.66, 0.62, 0.52), roughness=0.28, metallic=0.82)
    m_gold = _solid_mat("BookSpineMutedGold", (0.72, 0.56, 0.24), roughness=0.34, metallic=0.75)

    # Cached Poly Haven .gltf shelf props rotated cleanly across slots
    ph_cycle = ("ceramic_vase", "wooden_bucket", "cardboard_box", "wooden_crate", "watering_can_metal")

    half_w = width_m * 0.44
    for s_idx, sz in enumerate(shelf_zs):
        x = -half_w
        item_i = 0
        while x < half_w - 0.10:
            mat = mats[(item_i + s_idx) % len(mats)]
            if style == "grocery":
                slot_mod = (item_i + s_idx) % 3
                if slot_mod == 0:
                    kw = ph_cycle[(s_idx * 2 + item_i) % len(ph_cycle)]
                    if asset_bridge.find_gltf(kw):
                        prop = asset_bridge.import_gltf(
                            kw, location=(0.0, 0.0, 0.0),
                            rotation=(0.0, 0.0, rng.uniform(-0.35, 0.35)),
                            target_height_m=rng.uniform(0.16, 0.23),
                            name_prefix=f"ShelfPH_{seed}_{s_idx}_{item_i}",
                            collection=col,
                        )
                        if prop is not None:
                            prop.parent = root
                            prop.location = (x + 0.09, rng.uniform(-0.02, 0.02), sz)
                            x += 0.20
                            item_i += 1
                            continue
                if slot_mod == 1:
                    w = rng.uniform(0.08, 0.11)
                    h = rng.uniform(0.15, 0.22)
                    _build_styled_jar_or_can(
                        f"StockTin_{seed}_{s_idx}_{item_i}",
                        (x + w * 0.5, rng.uniform(-0.03, 0.03), sz),
                        w * 0.45, h, mat, m_label, m_lid, col, parent=root,
                    )
                    x += w + rng.uniform(0.03, 0.05)
                else:
                    # 2-book horizontal/tilted muted stack instead of plain bright cube
                    w = rng.uniform(0.04, 0.055)
                    d = rng.uniform(0.15, 0.19)
                    h = rng.uniform(0.18, 0.24)
                    _build_styled_book(
                        f"StockTome_{seed}_{s_idx}_{item_i}",
                        (x + w * 0.5, rng.uniform(-0.02, 0.02), sz + h * 0.5),
                        w, d, h, mat, m_gold, m_pages, col,
                        rot=(0.0, rng.uniform(-0.09, 0.09), 0.0), parent=root,
                    )
                    x += w + rng.uniform(0.02, 0.04)
            else:
                if item_i == 1 and s_idx == len(shelf_zs) - 1 and asset_bridge.find_gltf("ceramic_vase"):
                    vase = asset_bridge.import_gltf(
                        "ceramic_vase", location=(0.0, 0.0, 0.0), target_height_m=0.21,
                        name_prefix=f"OfficeShelfVase_{seed}_{s_idx}", collection=col,
                    )
                    if vase is not None:
                        vase.parent = root
                        vase.location = (x + 0.08, 0.0, sz)
                        x += 0.18
                        item_i += 1
                        continue
                w = rng.uniform(0.036, 0.056)
                d = rng.uniform(0.16, 0.21)
                h = rng.uniform(0.20, 0.27)
                tilt = rng.uniform(-0.11, 0.11) if item_i % 4 == 3 else 0.0
                _build_styled_book(
                    f"StockBook_{seed}_{s_idx}_{item_i}",
                    (x + w * 0.5, rng.uniform(-0.02, 0.02), sz + h * 0.5),
                    w, d, h, mat, m_gold if item_i % 2 == 0 else m_label, m_pages, col,
                    rot=(0.0, tilt, 0.0), parent=root,
                )
                x += w + 0.012
            item_i += 1
    return root


def build_hero_car_wheel(
    location: Sequence[float] = (0.0, 0.0, 0.0),
    with_chalk: bool = True,
    rotation: Sequence[float] = (0.0, 0.0, 0.0),
    collection: Any = None,
) -> Dict[str, Any]:
    """Bespoke 3D car fender corner + asphalt curb + chunky rubber tire + removable chalk mark."""
    import bpy

    col = collection or _ensure_col("Hero_Props")
    root = bpy.data.objects.new("Hero_CarWheelRoot", None)
    root.location = tuple(float(v) for v in location)
    root.rotation_euler = tuple(float(r) for r in rotation)
    _link(root, col)

    m_curb = asset_bridge.make_pbr_material("CurbConcrete", "concrete_pavement", (0.52, 0.53, 0.55, 1), uv_scale=(0.6, 0.6, 0.6), roughness=0.88)
    # Deep charcoal #1a1a1f linear rubber so white CHALK_MARK pops sharply
    m_rubber = _solid_mat("TireRubber", (0.011, 0.011, 0.015), roughness=0.84)
    m_rim = _solid_mat("WheelRim", (0.72, 0.75, 0.80), roughness=0.24, metallic=0.88)
    m_lug = _solid_mat("WheelLug", (0.14, 0.15, 0.18), roughness=0.35, metallic=0.85)
    m_car = _solid_mat("CarFenderPaint", (0.16, 0.28, 0.44), roughness=0.22, metallic=0.35)
    m_bumper = _solid_mat("CarTrimDark", (0.12, 0.13, 0.15), roughness=0.55)

    # Low concrete curb lip & parked car lower side-quarter panel
    _box_mesh("Hero_AsphaltCurb", (2.1, 0.45, 0.12), (0.0, 0.35, 0.06), m_curb, col, bevel=0.015, parent=root)
    _box_mesh("Hero_CarFender", (1.65, 0.55, 0.54), (0.05, 0.26, 0.66), m_car, col, bevel=0.03, parent=root)
    _box_mesh("Hero_CarBumper", (1.72, 0.58, 0.12), (0.05, 0.26, 0.36), m_bumper, col, bevel=0.015, parent=root)

    # Stylized chunky tire facing camera (-Y axis) at bottom-center z=0.34
    tire_z = 0.34
    bpy.ops.mesh.primitive_cylinder_add(vertices=32, radius=0.34, depth=0.24, location=(0.0, -0.02, tire_z))
    tire = bpy.context.active_object
    tire.name = "Hero_CarTire"
    tire.rotation_euler = (math.radians(90.0), 0.0, 0.0)
    tire.data.materials.append(m_rubber)
    tire.parent = root
    _link(tire, col)

    # Alloy rim & lug bolts
    bpy.ops.mesh.primitive_cylinder_add(vertices=24, radius=0.18, depth=0.26, location=(0.0, -0.02, tire_z))
    rim = bpy.context.active_object
    rim.name = "Hero_CarRim"
    rim.rotation_euler = (math.radians(90.0), 0.0, 0.0)
    rim.data.materials.append(m_rim)
    rim.parent = root
    _link(rim, col)

    for bi in range(5):
        ang = (bi / 5.0) * math.tau
        bx = 0.075 * math.cos(ang)
        bz = tire_z + 0.075 * math.sin(ang)
        bpy.ops.mesh.primitive_cylinder_add(vertices=10, radius=0.016, depth=0.03, location=(bx, -0.152, bz))
        lug = bpy.context.active_object
        lug.name = f"Hero_WheelLug_{bi}"
        lug.rotation_euler = (math.radians(90.0), 0.0, 0.0)
        lug.data.materials.append(m_lug)
        lug.parent = root
        _link(lug, col)

    chalk_obj = None
    mark_local = (0.0, -0.155, tire_z + 0.245)  # top tread-edge front face of tire, unmistakable in frame!
    if with_chalk:
        # Chalk mark with controllable MixShader/Alpha material driven cleanly by prop_physics.animate_wipe_reveal
        m_chalk = bpy.data.materials.new("ChalkMarkMat")
        m_chalk.use_nodes = True
        nt = m_chalk.node_tree
        N = nt.nodes
        L = nt.links.new
        for n in list(N):
            N.remove(n)
        em = N.new("ShaderNodeEmission")
        em.inputs["Color"].default_value = (0.98, 0.97, 0.90, 1.0)
        em.inputs["Strength"].default_value = 1.25
        tr = N.new("ShaderNodeBsdfTransparent")
        mx = N.new("ShaderNodeMixShader")
        mx.inputs["Fac"].default_value = 1.0
        L(tr.outputs["BSDF"], mx.inputs[1])
        L(em.outputs["Emission"], mx.inputs[2])
        out = N.new("ShaderNodeOutputMaterial")
        L(mx.outputs["Shader"], out.inputs["Surface"])

        chalk_obj = _box_mesh(
            "CHALK_MARK", (0.20, 0.036, 0.062), mark_local,
            m_chalk, col, rot=(0.0, math.radians(-14.0), 0.0), bevel=0.005, parent=root,
        )
        chalk_obj["wipe_alpha"] = 1.0

    bpy.context.view_layer.update()
    from mathutils import Vector
    mark_world = tuple(root.matrix_world @ Vector(mark_local))
    return {"root": root, "tire": tire, "chalk": chalk_obj, "mark_world_pos": mark_world}


def build_rag_prop(location: Sequence[float] = (0.0, 0.0, 0.0), color: str = "#e8dfc8", collection: Any = None):
    """Shop cloth rag with folded corner & dark trim, origin at grip pivot."""
    col = collection or _ensure_col("Hero_Props")
    h = color.lstrip("#")
    rgb = tuple(int(h[i:i + 2], 16) / 255.0 for i in (0, 2, 4))
    m = _solid_mat("RagClothMat", rgb, roughness=0.92)
    return _box_mesh("Hero_ShopRag", (0.105, 0.040, 0.115), tuple(float(v) for v in location), m, col, bevel=0.010)


def build_cash_stack(location: Sequence[float] = (0.0, 0.0, 0.0), collection: Any = None):
    """Crisp green cash bill stack + white belly band around origin grip pivot."""
    import bpy
    col = collection or _ensure_col("Hero_Props")
    m_green = _solid_mat("CashGreen", (0.20, 0.56, 0.30), roughness=0.72)
    m_band = _solid_mat("CashBand", (0.96, 0.94, 0.88), roughness=0.65)
    root = _box_mesh("Hero_CashStack", (0.18, 0.09, 0.035), tuple(float(v) for v in location), m_green, col, bevel=0.004)
    _box_mesh("Hero_CashBand", (0.048, 0.094, 0.038), (0.0, 0.0, 0.0), m_band, col, bevel=0.002, parent=root)
    return root


def build_gold_coin(location: Sequence[float] = (0.0, 0.0, 0.0), radius: float = 0.048, collection: Any = None, name: str = "Hero_GoldCoin"):
    """Beveled gold coin prop standing vertically or resting cleanly."""
    import bpy
    col = collection or _ensure_col("Hero_Props")
    m_gold = _solid_mat("HeroGoldMat", (0.92, 0.72, 0.18), roughness=0.26, metallic=0.85)
    bpy.ops.mesh.primitive_cylinder_add(vertices=24, radius=float(radius), depth=0.016, location=tuple(float(v) for v in location))
    c = bpy.context.active_object
    c.name = name
    c.data.materials.append(m_gold)
    _link(c, col)
    return c


def build_clipboard_or_ticket(location: Sequence[float] = (0.0, 0.0, 0.0), kind: str = "ticket", collection: Any = None):
    """Handheld ticket/receipt or clipboard with bright header stripe cleanly centered at grip pivot."""
    col = collection or _ensure_col("Hero_Props")
    m_paper = _solid_mat("TicketPaper", (0.98, 0.96, 0.90), roughness=0.80)
    m_stripe = _solid_mat("TicketStripe", (0.82, 0.22, 0.18) if kind == "ticket" else (0.14, 0.32, 0.58), roughness=0.55)
    sz = (0.16, 0.020, 0.24) if kind == "ticket" else (0.24, 0.025, 0.34)
    root = _box_mesh(f"Hero_{kind}", sz, tuple(float(v) for v in location), m_paper, col, bevel=0.004)
    _box_mesh(f"Hero_{kind}_hdr", (sz[0] * 0.88, sz[1] * 1.15, sz[2] * 0.20), (0.0, 0.0, sz[2] * 0.32), m_stripe, col, bevel=0.002, parent=root)
    return root


def add_rain_fx(
    scene: Any,
    center: Sequence[float] = (0.0, 0.0, 1.5),
    bounds: Sequence[float] = (4.0, 4.0, 4.0),
    count: int = 80,
    f_start: int = 1,
    f_end: int = 48,
    wet_surfaces: bool = True,
) -> List[Any]:
    """Add animated lightweight falling rain streaks + optional damp glossy surface boost."""
    import bpy

    rcol = _ensure_col("Rain_FX", scene)
    rng = random.Random(42)
    cx, cy, cz = float(center[0]), float(center[1]), float(center[2])
    bx, by, bz = float(bounds[0]), float(bounds[1]), float(bounds[2])

    m_rain = bpy.data.materials.get("RainStreakMat")
    if m_rain is None:
        m_rain = bpy.data.materials.new("RainStreakMat")
        m_rain.use_nodes = True
        nt = m_rain.node_tree
        N = nt.nodes
        for n in list(N):
            N.remove(n)
        em = N.new("ShaderNodeEmission")
        em.inputs["Color"].default_value = (0.78, 0.88, 0.98, 1.0)
        em.inputs["Strength"].default_value = 1.65
        tr = N.new("ShaderNodeBsdfTransparent")
        mx = N.new("ShaderNodeMixShader")
        mx.inputs["Fac"].default_value = 0.35
        nt.links.new(tr.outputs[0], mx.inputs[1])
        nt.links.new(em.outputs[0], mx.inputs[2])
        out = N.new("ShaderNodeOutputMaterial")
        nt.links.new(mx.outputs[0], out.inputs[0])

    # Shared slender streak mesh angled subtly for wind-blown rain readability
    me = bpy.data.meshes.new("RainStreakMesh")
    me.from_pydata([(-0.0022, 0.0, -0.075), (0.0022, 0.0, -0.075), (0.0022, 0.0, 0.075), (-0.0022, 0.0, 0.075)], [], [(0, 1, 2, 3)])
    me.materials.append(m_rain)

    drops = []
    f0, f1 = int(f_start), max(int(f_start) + 1, int(f_end))
    for i in range(int(count)):
        o = bpy.data.objects.new(f"RainDrop_{i:03d}", me)
        x0 = cx + rng.uniform(-bx * 0.5, bx * 0.5)
        y0 = cy + rng.uniform(-by * 0.5, by * 0.5)
        z_off = rng.uniform(0.0, bz)
        speed = rng.uniform(0.24, 0.36)
        o.rotation_euler = (0.0, math.radians(-8.0), 0.0)
        rcol.objects.link(o)
        drops.append(o)
        for f in range(f0, f1 + 1):
            z = (cz - bz * 0.3) + ((z_off - (f - f0) * speed) % bz)
            o.location = (x0 + (f - f0) * 0.018, y0, z)
            o.keyframe_insert("location", frame=f)

    if wet_surfaces:
        for mat in bpy.data.materials:
            if any(k in mat.name.lower() for k in ("pave", "road", "floor", "curb")) and mat.use_nodes and mat.node_tree:
                bsdf = mat.node_tree.nodes.get("Principled BSDF")
                if bsdf and "Roughness" in bsdf.inputs:
                    bsdf.inputs["Roughness"].default_value = min(0.32, bsdf.inputs["Roughness"].default_value * 0.45)

    return drops


def add_impact_puff(
    location: Sequence[float],
    f_impact: int,
    collection: Any = None,
) -> List[Any]:
    """4 thin flat 2D comic impact starburst lines (warm cream/gold, shadeless) scaling out cleanly in 4 frames."""
    import bpy

    col = collection or _ensure_col("Impact_FX")
    m_star = bpy.data.materials.get("ImpactStarburstMat")
    if m_star is None:
        m_star = bpy.data.materials.new("ImpactStarburstMat")
        m_star.use_nodes = True
        nt = m_star.node_tree
        N = nt.nodes
        for n in list(N):
            N.remove(n)
        em = N.new("ShaderNodeEmission")
        em.inputs["Color"].default_value = (1.0, 0.93, 0.72, 1.0)
        em.inputs["Strength"].default_value = 1.65
        out = N.new("ShaderNodeOutputMaterial")
        nt.links.new(em.outputs[0], out.inputs[0])

    lx, ly, lz = float(location[0]), float(location[1]), float(location[2])
    fi = int(f_impact)

    # Shared flat 2D tapered ray mesh facing 3/4 camera (+X, -Y) cleanly + crossed perpendicular strip
    me = bpy.data.meshes.get("ImpactStarRayMeshV2")
    if me is None:
        me = bpy.data.meshes.new("ImpactStarRayMeshV2")
        verts = [
            (-0.014, 0.0, 0.0), (0.014, 0.0, 0.0), (0.003, 0.0, 0.17), (-0.003, 0.0, 0.17),
            (0.0, -0.014, 0.0), (0.0, 0.014, 0.0), (0.0, 0.003, 0.17), (0.0, -0.003, 0.17),
        ]
        me.from_pydata(verts, [], [(0, 1, 2, 3), (4, 5, 6, 7)])
        me.materials.append(m_star)

    rays = []
    # 4 crisp fan angles spreading along screen-horizontal (+43 deg yaw facing 3/4 counter cam)
    ray_angles_deg = (-68.0, -24.0, 24.0, 68.0)
    cam_yaw = math.radians(43.0)
    right_x = math.cos(cam_yaw)
    right_y = math.sin(cam_yaw)
    for idx, ang_d in enumerate(ray_angles_deg):
        o = bpy.data.objects.new(f"ImpactStarRay_{fi}_{idx}", me)
        ang = math.radians(ang_d)
        o.rotation_euler = (0.0, ang, cam_yaw)
        _link(o, col)
        rays.append(o)

        dx_l = math.sin(ang) * right_x
        dy_l = math.sin(ang) * right_y - 0.04
        dz_l = math.cos(ang)

        for f in range(max(1, fi - 1), fi + 6):
            if f < fi or f > fi + 3:
                o.location = (lx, ly, lz)
                o.scale = (0.001, 0.001, 0.001)
                o.hide_render = True
            else:
                u = (f - fi) / 3.0
                off = 0.05 + 0.10 * u
                sx = 1.0 - 0.30 * u
                sz = 0.80 + 0.60 * u
                o.location = (lx + dx_l * off, ly + dy_l * off, lz + dz_l * off)
                o.scale = (sx, sx, sz)
                o.hide_render = False
            o.keyframe_insert("location", frame=f)
            o.keyframe_insert("scale", frame=f)
            o.keyframe_insert("hide_render", frame=f)

    return rays


# ------------------------------------------------------------------ Set Dressing Fixtures & 12-Prop Suite
def build_coffee_mug(location: Sequence[float] = (0.0, 0.0, 0.0), color: str = "#d95d39", collection: Any = None, name: str = "Hero_CoffeeMug"):
    """Detailed ceramic coffee mug with dark coffee top & side handle resting flush at location Z."""
    import bpy
    col = collection or _ensure_col("World_Dressing")
    h_hex = color.lstrip("#")
    rgb = tuple(int(h_hex[i:i + 2], 16) / 255.0 for i in (0, 2, 4))
    m_cup = _solid_mat(f"MugMat_{h_hex}", rgb, roughness=0.28)
    m_coffee = _solid_mat("CoffeeFillMat", (0.09, 0.04, 0.02), roughness=0.14)

    lx, ly, lz = float(location[0]), float(location[1]), float(location[2])
    bpy.ops.mesh.primitive_cylinder_add(vertices=20, radius=0.046, depth=0.105, location=(lx, ly, lz + 0.0525))
    cup = bpy.context.active_object
    cup.name = name
    cup.data.materials.append(m_cup)
    _link(cup, col)

    bpy.ops.mesh.primitive_cylinder_add(vertices=18, radius=0.040, depth=0.012, location=(0.0, 0.0, 0.048))
    brew = bpy.context.active_object
    brew.name = f"{name}_coffee"
    brew.data.materials.append(m_coffee)
    brew.parent = cup
    _link(brew, col)

    bpy.ops.mesh.primitive_torus_add(major_radius=0.032, minor_radius=0.009, location=(0.046, 0.0, 0.005), rotation=(math.radians(90.0), 0.0, 0.0))
    hdl = bpy.context.active_object
    hdl.name = f"{name}_handle"
    hdl.data.materials.append(m_cup)
    hdl.parent = cup
    _link(hdl, col)
    return cup


def build_wall_clock(location: Sequence[float], rotation: Sequence[float] = (0.0, 0.0, 0.0), collection: Any = None, name: str = "WallClock"):
    """Multi-part circular wall clock facing -Y in local space (bezel, dial, tick marks, hands)."""
    import bpy
    col = collection or _ensure_col("World_Dressing")
    m_rim = _solid_mat("ClockRim", (0.14, 0.13, 0.16), roughness=0.35, metallic=0.45)
    m_face = _solid_mat("ClockFace", (0.96, 0.94, 0.88), roughness=0.55)
    m_hand = _solid_mat("ClockHand", (0.10, 0.10, 0.12), roughness=0.40)

    bpy.ops.mesh.primitive_cylinder_add(vertices=28, radius=0.22, depth=0.05, location=tuple(float(v) for v in location))
    clock = bpy.context.active_object
    clock.name = name
    clock.rotation_euler = tuple(float(r) for r in rotation)
    clock.data.materials.append(m_rim)
    _link(clock, col)

    bpy.ops.mesh.primitive_cylinder_add(vertices=28, radius=0.19, depth=0.02, location=(0.0, -0.022, 0.0), rotation=(math.radians(90.0), 0.0, 0.0))
    dial = bpy.context.active_object
    dial.name = f"{name}_dial"
    dial.data.materials.append(m_face)
    dial.parent = clock
    _link(dial, col)
    # Orient cylinder shell onto wall plane (-Y front) by rotating base clock 90 deg on X if vertical
    clock.rotation_euler = (math.radians(90.0) + float(rotation[0]), float(rotation[1]), float(rotation[2]))
    dial.location = (0.0, 0.0, 0.022)
    dial.rotation_euler = (0.0, 0.0, 0.0)
    _box_mesh(f"{name}_hr", (0.016, 0.10, 0.012), (0.0, 0.04, 0.036), m_hand, col, rot=(0.0, 0.0, math.radians(-35.0)), bevel=0.002, parent=clock)
    _box_mesh(f"{name}_min", (0.012, 0.14, 0.012), (-0.04, 0.03, 0.038), m_hand, col, rot=(0.0, 0.0, math.radians(52.0)), bevel=0.002, parent=clock)
    return clock


def build_wall_sign(
    title: str,
    subtitle: str,
    location: Sequence[float],
    rotation: Sequence[float] = (0.0, 0.0, 0.0),
    bg: str = "#1c2d42",
    accent: str = "#eab042",
    width_m: float = 1.10,
    height_m: float = 0.48,
    collection: Any = None,
    name: str = "WallSign",
    out_dir: Optional[str] = None,
):
    """Framed wall sign with crisp PIL typography."""
    import macro_kit
    cdir = out_dir or os.path.join(SETS_DIR, "cache")
    os.makedirs(cdir, exist_ok=True)
    png_p = os.path.join(cdir, f"{name}.png")
    macro_kit.make_wall_sign(title, subtitle, bg=bg, accent=accent, out_png=png_p)
    return macro_kit.mount_card_prop(
        name, png_p, width_m, height_m,
        location=tuple(float(v) for v in location),
        rotation=tuple(float(r) for r in rotation),
        backing_color=(0.24, 0.14, 0.07, 1.0),
        thickness_m=0.035,
        collection=collection,
    )


def build_credit_card_pos(location: Sequence[float] = (0.0, 0.0, 0.0), collection: Any = None, name: str = "Hero_POS"):
    """Detailed POS contactless card terminal + EMV chipped card."""
    col = collection or _ensure_col("World_Dressing")
    m_body = _solid_mat("POSDark", (0.14, 0.15, 0.19), roughness=0.38)
    m_scr = _make_emissive_box_mat("POSScreen", (0.18, 0.56, 0.92), strength=1.2)
    m_key = _solid_mat("POSKeys", (0.82, 0.84, 0.88), roughness=0.45)
    m_card = _solid_mat("CreditCardBlue", (0.10, 0.36, 0.78), roughness=0.28)
    m_gold = _solid_mat("EMVGold", (0.92, 0.72, 0.22), roughness=0.25, metallic=0.85)

    lx, ly, lz = float(location[0]), float(location[1]), float(location[2])
    root = _box_mesh(name, (0.14, 0.20, 0.065), (lx, ly, lz + 0.032), m_body, col, bevel=0.006)
    _box_mesh(f"{name}_stand", (0.12, 0.12, 0.07), (0.0, 0.02, 0.04), m_body, col, rot=(math.radians(-28.0), 0.0, 0.0), bevel=0.005, parent=root)
    _box_mesh(f"{name}_scr", (0.10, 0.07, 0.012), (0.0, 0.01, 0.078), m_scr, col, rot=(math.radians(-28.0), 0.0, 0.0), bevel=0.002, parent=root)
    _box_mesh(f"{name}_keys", (0.10, 0.06, 0.014), (0.0, -0.055, 0.042), m_key, col, bevel=0.002, parent=root)
    _box_mesh(f"{name}_card", (0.086, 0.11, 0.005), (0.0, -0.105, 0.015), m_card, col, bevel=0.001, parent=root)
    _box_mesh(f"{name}_chip", (0.018, 0.016, 0.006), (-0.022, -0.085, 0.016), m_gold, col, bevel=0.001, parent=root)
    return root


def _make_emissive_box_mat(name: str, color: Tuple[float, float, float], strength: float = 1.4):
    import bpy
    m = bpy.data.materials.get(name)
    if m is not None:
        return m
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    N = m.node_tree.nodes
    for n in list(N):
        N.remove(n)
    em = N.new("ShaderNodeEmission")
    em.inputs["Color"].default_value = (*color, 1.0)
    em.inputs["Strength"].default_value = float(strength)
    out = N.new("ShaderNodeOutputMaterial")
    m.node_tree.links.new(em.outputs[0], out.inputs[0])
    return m


def build_luxury_watch(location: Sequence[float] = (0.0, 0.0, 0.0), collection: Any = None, name: str = "Hero_Watch"):
    """Beveled gold luxury watch on dark display cushion."""
    import bpy
    col = collection or _ensure_col("Hero_Props")
    m_velvet = _solid_mat("WatchVelvet", (0.12, 0.11, 0.16), roughness=0.85)
    m_gold = _solid_mat("WatchGold", (0.92, 0.74, 0.24), roughness=0.22, metallic=0.88)
    m_dial = _solid_mat("WatchDial", (0.08, 0.12, 0.22), roughness=0.18)

    lx, ly, lz = float(location[0]), float(location[1]), float(location[2])
    root = _box_mesh(name, (0.14, 0.14, 0.05), (lx, ly, lz + 0.025), m_velvet, col, bevel=0.012)
    bpy.ops.mesh.primitive_cylinder_add(vertices=28, radius=0.044, depth=0.024, location=(0.0, 0.0, 0.036))
    case = bpy.context.active_object
    case.name = f"{name}_case"
    case.data.materials.append(m_gold)
    case.parent = root
    _link(case, col)
    bpy.ops.mesh.primitive_cylinder_add(vertices=24, radius=0.035, depth=0.026, location=(0.0, 0.0, 0.037))
    dial = bpy.context.active_object
    dial.name = f"{name}_dial"
    dial.data.materials.append(m_dial)
    dial.parent = root
    _link(dial, col)
    _box_mesh(f"{name}_strap", (0.042, 0.15, 0.022), (0.0, 0.0, 0.024), m_gold, col, bevel=0.004, parent=root)
    return root


def build_padlock_key(location: Sequence[float] = (0.0, 0.0, 0.0), collection: Any = None, name: str = "Hero_PadlockKey"):
    """Brass padlock + U-shackle + adjacent brass key."""
    import bpy
    col = collection or _ensure_col("Hero_Props")
    m_brass = _solid_mat("LockBrass", (0.88, 0.68, 0.18), roughness=0.28, metallic=0.86)
    m_steel = _solid_mat("LockSteel", (0.72, 0.74, 0.78), roughness=0.24, metallic=0.90)

    lx, ly, lz = float(location[0]), float(location[1]), float(location[2])
    root = _box_mesh(name, (0.10, 0.042, 0.11), (lx, ly, lz + 0.055), m_brass, col, bevel=0.006)
    bpy.ops.mesh.primitive_torus_add(major_radius=0.034, minor_radius=0.009, location=(0.0, 0.0, 0.058), rotation=(math.radians(90.0), 0.0, 0.0))
    shackle = bpy.context.active_object
    shackle.name = f"{name}_shackle"
    shackle.data.materials.append(m_steel)
    shackle.parent = root
    _link(shackle, col)
    _box_mesh(f"{name}_keyshaft", (0.095, 0.014, 0.012), (0.12, -0.02, -0.04), m_brass, col, bevel=0.002, parent=root)
    bpy.ops.mesh.primitive_cylinder_add(vertices=16, radius=0.024, depth=0.010, location=(0.075, -0.02, -0.04))
    bow = bpy.context.active_object
    bow.name = f"{name}_keybow"
    bow.data.materials.append(m_brass)
    bow.parent = root
    _link(bow, col)
    return root


def build_envelope(location: Sequence[float] = (0.0, 0.0, 0.0), collection: Any = None, name: str = "Hero_Envelope"):
    """Cream paper envelope with triangular seam flap & crimson wax seal."""
    import bpy
    col = collection or _ensure_col("Hero_Props")
    m_env = _solid_mat("EnvelopePaper", (0.97, 0.94, 0.85), roughness=0.72)
    m_seal = _solid_mat("WaxSealRed", (0.78, 0.14, 0.14), roughness=0.38)
    lx, ly, lz = float(location[0]), float(location[1]), float(location[2])
    root = _box_mesh(name, (0.22, 0.13, 0.014), (lx, ly, lz + 0.008), m_env, col, bevel=0.003)
    _box_mesh(f"{name}_flap", (0.14, 0.08, 0.006), (0.0, 0.01, 0.009), m_env, col, rot=(0.0, 0.0, math.radians(45.0)), bevel=0.002, parent=root)
    bpy.ops.mesh.primitive_cylinder_add(vertices=18, radius=0.020, depth=0.008, location=(0.0, -0.01, 0.012))
    seal = bpy.context.active_object
    seal.name = f"{name}_seal"
    seal.data.materials.append(m_seal)
    seal.parent = root
    _link(seal, col)
    return root


def build_briefcase(location: Sequence[float] = (0.0, 0.0, 0.0), collection: Any = None, name: str = "Hero_Briefcase"):
    """Mahogany leather briefcase with brass latches & curved handle."""
    col = collection or _ensure_col("Hero_Props")
    m_lth = _solid_mat("BriefcaseLeather", (0.36, 0.16, 0.08), roughness=0.52)
    m_br = _solid_mat("BriefcaseBrass", (0.88, 0.68, 0.20), roughness=0.26, metallic=0.86)
    lx, ly, lz = float(location[0]), float(location[1]), float(location[2])
    root = _box_mesh(name, (0.42, 0.13, 0.30), (lx, ly, lz + 0.15), m_lth, col, bevel=0.012)
    _box_mesh(f"{name}_handle", (0.13, 0.03, 0.045), (0.0, 0.0, 0.17), m_lth, col, bevel=0.006, parent=root)
    _box_mesh(f"{name}_claspL", (0.036, 0.02, 0.036), (-0.11, -0.068, 0.04), m_br, col, bevel=0.003, parent=root)
    _box_mesh(f"{name}_claspR", (0.036, 0.02, 0.036), (0.11, -0.068, 0.04), m_br, col, bevel=0.003, parent=root)
    return root


def build_hardcover_book(
    location: Sequence[float] = (0.0, 0.0, 0.0),
    title: str = "THE PSYCHOLOGY OF MONEY",
    author: str = "MORGAN HOUSEL",
    cover_color: str = "#1b3b6f",
    accent_color: str = "#e5a93c",
    collection: Any = None,
    name: str = "Hero_HardcoverBook",
    out_dir: Optional[str] = None,
):
    """3D beveled hardcover book dynamically textured with title & author cover art."""
    import macro_kit
    col = collection or _ensure_col("Hero_Props")
    cdir = out_dir or os.path.join(SETS_DIR, "cache")
    os.makedirs(cdir, exist_ok=True)
    png_p = os.path.join(cdir, f"{name}.png")
    macro_kit.make_book_cover(
        title=title, author=author, cover_color=cover_color, accent_color=accent_color, out_png=png_p,
    )
    h_hex = cover_color.lstrip("#")
    c_rgb = tuple(int(h_hex[i:i + 2], 16) / 255.0 for i in (0, 2, 4))
    m_pages = _solid_mat("HardcoverPages", (0.94, 0.90, 0.80), roughness=0.80)
    slab = macro_kit.mount_card_prop(
        name, png_p, 0.24, 0.32,
        location=(float(location[0]), float(location[1]), float(location[2]) + 0.16),
        backing_color=(*c_rgb, 1.0),
        thickness_m=0.046,
        collection=col,
    )
    _box_mesh(f"{name}_pages", (0.215, 0.038, 0.305), (0.01, 0.0, 0.0), m_pages, col, bevel=0.002, parent=slab)
    return slab


def build_counter_centerpiece(theme_kind: str = "pos_terminal", location: Sequence[float] = (1.15, 0.28, 0.80), collection: Any = None):
    """Build detailed counter centerpiece suited to the active modular set theme."""
    tk = (theme_kind or "pos_terminal").lower()
    if tk == "coffee_mug_register":
        pos = build_credit_card_pos(location=location, collection=collection, name="Store_CafePOS")
        build_coffee_mug(location=(float(location[0]) - 0.32, float(location[1]) - 0.06, float(location[2])), color="#c94a38", collection=collection, name="Store_CafeMug")
        return pos
    if tk == "luxury_display":
        return build_luxury_watch(location=location, collection=collection, name="Store_BoutiqueWatch")
    if tk == "bank_plaque":
        pos = build_credit_card_pos(location=location, collection=collection, name="Store_TellerPOS")
        build_padlock_key(location=(float(location[0]) - 0.32, float(location[1]) - 0.04, float(location[2])), collection=collection, name="Store_TellerLock")
        return pos
    return build_credit_card_pos(location=location, collection=collection, name="Store_CounterPOS")


def build_hero_prop_by_kind(
    kind: str,
    pid: str,
    location: Sequence[float],
    params: Optional[Dict[str, Any]] = None,
    macro_out_dir: Optional[str] = None,
    collection: Any = None,
    hero_scale: float = 1.30,
) -> Any:
    """Unified builder covering all 12 Phase 7 hero/macro prop kinds cleanly (~1.30x tabletop readability boost)."""
    import macro_kit

    k = str(kind or "cash_stack").lower()
    prm = params or {}
    cdir = macro_out_dir or os.path.join(SETS_DIR, "cache")
    os.makedirs(cdir, exist_ok=True)
    col = collection or _ensure_col("Hero_Props")
    sc_val = float(prm.get("scale", hero_scale))

    def _scaled(obj_or_list):
        if abs(sc_val - 1.0) < 1e-4:
            return obj_or_list
        items = obj_or_list if isinstance(obj_or_list, list) else [obj_or_list]
        for ob in items:
            if ob is not None:
                ob.scale = (ob.scale[0] * sc_val, ob.scale[1] * sc_val, ob.scale[2] * sc_val)
        return obj_or_list

    if k == "car_wheel":
        return build_hero_car_wheel(location=location, with_chalk=bool(prm.get("with_chalk", True)), collection=col)
    if k == "rag":
        return _scaled(build_rag_prop(location=location, color=str(prm.get("color", "#e8dfc8")), collection=col))
    if k == "cash_stack":
        return _scaled(build_cash_stack(location=location, collection=col))
    if k == "gold_coins":
        cnt = int(prm.get("count", 5))
        return _scaled([
            build_gold_coin(location=(location[0], location[1], location[2] + 0.4), radius=float(prm.get("radius", 0.055)), collection=col, name=f"{pid}_{i}")
            for i in range(cnt)
        ])
    if k in ("ticket", "clipboard"):
        return _scaled(build_clipboard_or_ticket(location=location, kind=k, collection=col))
    if k == "credit_card_pos":
        return _scaled(build_credit_card_pos(location=location, collection=col, name=f"Hero_{pid}"))
    if k == "luxury_watch":
        return _scaled(build_luxury_watch(location=location, collection=col, name=f"Hero_{pid}"))
    if k == "padlock_key":
        return _scaled(build_padlock_key(location=location, collection=col, name=f"Hero_{pid}"))
    if k == "envelope":
        return _scaled(build_envelope(location=location, collection=col, name=f"Hero_{pid}"))
    if k == "briefcase":
        return _scaled(build_briefcase(location=location, collection=col, name=f"Hero_{pid}"))
    if k == "hardcover_book":
        return _scaled(build_hardcover_book(
            location=location,
            title=str(prm.get("title", "THE PSYCHOLOGY OF MONEY")),
            author=str(prm.get("author", "MORGAN HOUSEL")),
            cover_color=str(prm.get("cover_color", "#1b3b6f")),
            accent_color=str(prm.get("accent_color", "#e5a93c")),
            collection=col,
            name=f"Hero_{pid}",
            out_dir=cdir,
        ))

    png_p = os.path.join(cdir, f"hero_{pid}.png")
    if k in ("receipt", "receipt_card"):
        macro_kit.make_receipt_card(
            str(prm.get("title", "RECEIPT")),
            prm.get("lines", [["Item", "$10.00"]]),
            str(prm.get("total", "$10.00")),
            accent_color=str(prm.get("accent_color", "#1b4d89")),
            out_png=png_p,
        )
        return macro_kit.mount_card_prop(pid, png_p, 0.52, 0.693, location=tuple(float(v) for v in location), collection=col)
    if k in ("price_tag", "price_sign"):
        macro_kit.make_price_sign(
            str(prm.get("header", "SPECIAL")),
            str(prm.get("price", "$12")),
            str(prm.get("subtext", "")),
            out_png=png_p,
        )
        return macro_kit.mount_card_prop(pid, png_p, 0.56, 0.47, location=tuple(float(v) for v in location), collection=col)
    if k == "fine_print_contract":
        macro_kit.make_fine_print_contract(
            title=str(prm.get("title", "SERVICE AGREEMENT")),
            clauses=prm.get("clauses", ["Zero upfront fee today.", "Instant approval."]),
            fine_print=str(prm.get("fine_print", "Auto-renews at 3x rate unless cancelled in writing.")),
            out_png=png_p,
        )
        return macro_kit.mount_card_prop(pid, png_p, 0.54, 0.68, location=tuple(float(v) for v in location), collection=col)
    if k == "phone_screen":
        macro_kit.make_phone_screen(
            app=str(prm.get("app", "BANK ALERT")),
            amount=str(prm.get("amount", "-$149.00")),
            headline=str(prm.get("headline", "Recurring Charge")),
            detail=str(prm.get("detail", "Auto-Debit Active")),
            out_png=png_p,
        )
        return macro_kit.mount_card_prop(pid, png_p, 0.36, 0.61, location=tuple(float(v) for v in location), collection=col)

    # ledger_chart / comparison_board / comparison
    macro_kit.make_comparison_board(
        str(prm.get("left_title", "BEFORE")),
        prm.get("left_items", []),
        str(prm.get("right_title", "AFTER")),
        prm.get("right_items", []),
        out_png=png_p,
    )
    return macro_kit.mount_card_prop(pid, png_p, 0.72, 0.50, location=tuple(float(v) for v in location), collection=col)


def build_signature_prop(
    desc: str,
    location: Sequence[float] = (0.0, 0.0, 0.0),
    collection: Any = None,
    name: str = "Signature_Prop",
) -> Any:
    """Build a distinct, spotlighted multi-part foreground prop at PROP_HERO from bespoke_visual_brief.signature_foreground_prop."""
    import bpy
    import asset_bridge

    col = collection or _ensure_col("Hero_Props")
    d = str(desc or "").lower()
    x, y, z = float(location[0]), float(location[1]), float(location[2])
    root = bpy.data.objects.new(name, None)
    root.empty_display_size = 0.06
    root.location = (x, y, z)
    _link(root, col)

    def _cyl_part(pname: str, r: float, h: float, loc: Tuple[float, float, float], mat: Any, rot=(0.0, 0.0, 0.0)):
        bpy.ops.mesh.primitive_cylinder_add(vertices=20, radius=r, depth=h, location=loc, rotation=rot)
        ob = bpy.context.active_object
        ob.name = pname
        ob.data.materials.append(mat)
        ob.parent = root
        _link(ob, col)
        return ob

    if any(k in d for k in ("comic", "trash", "bin", "garbage")):
        m_bin = _solid_mat(f"{name}_BinMetal", (0.24, 0.28, 0.34), roughness=0.42, metallic=0.65)
        m_rim = _solid_mat(f"{name}_BinRim", (0.14, 0.16, 0.20), roughness=0.35, metallic=0.80)
        _cyl_part(f"{name}_BinBody", 0.20, 0.44, (0.0, 0.0, 0.22), m_bin)
        _cyl_part(f"{name}_BinRim", 0.215, 0.035, (0.0, 0.0, 0.44), m_rim)
        comic_cols = (
            (0.90, 0.22, 0.26),
            (0.96, 0.64, 0.24),
            (0.16, 0.62, 0.56),
            (0.24, 0.48, 0.78),
        )
        for idx, c_rgb in enumerate(comic_cols):
            m_cov = _solid_mat(f"{name}_Comic_{idx}", c_rgb, roughness=0.48)
            _box_mesh(
                f"{name}_ComicBook_{idx}",
                (0.20, 0.018, 0.28),
                (-0.06 + idx * 0.04, -0.02 + (idx % 2) * 0.04, 0.48 + (idx % 2) * 0.03),
                m_cov, col, rot=(math.radians(14 - idx * 7), math.radians(-18 + idx * 12), math.radians(12 * idx)),
                bevel=0.003, parent=root,
            )
        return root

    if any(k in d for k in ("can", "tin", "soup", "grocery")):
        m_crate = _solid_mat(f"{name}_CrateWood", (0.58, 0.38, 0.20), roughness=0.68)
        _box_mesh(f"{name}_CrateTray", (0.42, 0.28, 0.04), (0.0, 0.0, 0.02), m_crate, col, bevel=0.006, parent=root)
        can_specs = (
            ((-0.11, 0.0, 0.11), (0.86, 0.18, 0.16)),
            ((0.0, 0.0, 0.11), (0.94, 0.68, 0.16)),
            ((0.11, 0.0, 0.11), (0.18, 0.58, 0.34)),
            ((-0.055, 0.0, 0.25), (0.20, 0.46, 0.80)),
            ((0.055, 0.0, 0.25), (0.88, 0.36, 0.16)),
        )
        m_tin = _solid_mat(f"{name}_TinRim", (0.76, 0.78, 0.82), roughness=0.28, metallic=0.85)
        for ci, (cloc, crgb) in enumerate(can_specs):
            m_lbl = _solid_mat(f"{name}_CanLbl_{ci}", crgb, roughness=0.42)
            _cyl_part(f"{name}_CanBody_{ci}", 0.046, 0.13, cloc, m_lbl)
            _cyl_part(f"{name}_CanCap_{ci}", 0.048, 0.012, (cloc[0], cloc[1], cloc[2] + 0.068), m_tin)
        return root

    if any(k in d for k in ("card", "declined", "diner", "check", "bill", "pos")):
        pos = build_credit_card_pos(location=(x - 0.08, y, z), collection=col, name=f"{name}_POS")
        pos.scale = (1.25, 1.25, 1.25)
        m_blk = _solid_mat(f"{name}_BlackCard", (0.08, 0.09, 0.12), roughness=0.22, metallic=0.75)
        _box_mesh(f"{name}_MetalCard", (0.14, 0.09, 0.008), (0.14, -0.04, 0.01), m_blk, col, rot=(0.0, 0.0, math.radians(-18)), bevel=0.002, parent=root)
        return root

    if any(k in d for k in ("hot dog", "hotdog", "cart", "tray", "food")):
        m_tray = _solid_mat(f"{name}_Tray", (0.74, 0.76, 0.80), roughness=0.30, metallic=0.80)
        m_bun = _solid_mat(f"{name}_Bun", (0.86, 0.62, 0.30), roughness=0.68)
        m_dog = _solid_mat(f"{name}_Dog", (0.68, 0.22, 0.14), roughness=0.52)
        _box_mesh(f"{name}_VendorTray", (0.44, 0.28, 0.025), (0.0, 0.0, 0.015), m_tray, col, bevel=0.005, parent=root)
        _box_mesh(f"{name}_Bun", (0.28, 0.09, 0.055), (0.0, 0.0, 0.055), m_bun, col, bevel=0.018, parent=root)
        _cyl_part(f"{name}_Sausage", 0.026, 0.30, (0.0, 0.0, 0.075), m_dog, rot=(0.0, math.radians(90.0), 0.0))
        return root

    if any(k in d for k in ("watch", "rolex", "timepiece")):
        w = build_luxury_watch(location=(x, y, z), collection=col, name=f"{name}_Watch")
        w.scale = (1.35, 1.35, 1.35)
        return w

    if any(k in d for k in ("book", "hardcover", "novel", "journal")):
        b1 = build_hardcover_book(title="RICH DAD", author="", location=(x - 0.04, y, z + 0.03), collection=col, name=f"{name}_Book1")
        b1.rotation_euler = (math.radians(82.0), 0.0, math.radians(-12.0))
        b1.scale = (1.15, 1.15, 1.15)
        b2 = build_hardcover_book(title="ASSETS", author="", location=(x + 0.08, y + 0.03, z + 0.16), collection=col, name=f"{name}_Book2")
        b2.rotation_euler = (math.radians(78.0), 0.0, math.radians(16.0))
        b2.scale = (1.05, 1.05, 1.05)
        return b1

    if any(k in d for k in ("contract", "briefcase", "paper", "folder", "document")):
        bc = build_briefcase(location=(x - 0.06, y + 0.02, z), collection=col, name=f"{name}_Briefcase")
        bc.scale = (1.15, 1.15, 1.15)
        build_clipboard_or_ticket(location=(x + 0.16, y - 0.05, z + 0.02), kind="clipboard", collection=col)
        return bc

    # Default multi-part foreground prop (cash + gold coins + crate)
    asset_bridge.import_gltf("wooden_crate", location=(x, y, z), target_height_m=0.22, name_prefix=f"{name}_Base", collection=col)
    build_cash_stack(location=(x - 0.04, y, z + 0.22), collection=col)
    build_gold_coin(location=(x + 0.12, y - 0.04, z + 0.24), radius=0.052, collection=col, name=f"{name}_Coin")
    return root
