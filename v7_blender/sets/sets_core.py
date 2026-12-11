"""3-layer reusable Blender world sets, anchor rig, mood lighting, and .blend cache."""
from __future__ import annotations

import math
import os
from typing import Any, Dict, List, Optional, Tuple

SETS_DIR = os.path.dirname(os.path.abspath(__file__))
V7_ROOT = os.path.dirname(SETS_DIR)
CACHE_DIR = os.path.join(SETS_DIR, "cache")

import sys
for _p in (V7_ROOT, SETS_DIR, os.path.join(V7_ROOT, "core")):
    if _p not in sys.path:
        sys.path.insert(0, _p)

import asset_bridge

ANCHOR_NAMES = (
    "KEY_LIGHT_ANCHOR",
    "ACTOR_A",
    "ACTOR_B",
    "ACTOR_C",
    "PROP_HERO",
    "CAM_ESTABLISH",
    "CAM_MEDIUM_2SHOT",
    "CAM_CLOSEUP_A",
    "CAM_CLOSEUP_B",
    "CAM_MACRO",
)

MOOD_SPECS: Dict[str, Dict[str, Any]] = {
    "warm_day": {
        "hdri": "kloofendal",
        "hdri_strength": 0.48,
        "bg_color": (0.48, 0.70, 0.96, 1.0),
        "sun_energy": 4.2,
        "sun_color": (1.0, 0.88, 0.68),       # Golden Sun outside window
        "sun_rot_deg": (46.0, -14.0, 32.0),
        "int_key_energy": 280.0,               # Indoor warm Key illuminating closed room & tabletop
        "int_key_color": (1.0, 0.92, 0.76),
        "fill_energy": 115.0,
        "fill_color": (0.70, 0.66, 0.98),      # Cool Plum/Periwinkle Fill (tinted shadows, not dark purple crush)
        "rim_energy": 220.0,
        "rim_color": (1.0, 0.86, 0.54),
        "ceiling_bounce": 42.0,
        "fire_loc": (1.8, -2.4, 2.3),
    },
    "golden_hour": {
        "hdri": "kloppenheim",
        "hdri_strength": 0.46,
        "bg_color": (0.88, 0.52, 0.26, 1.0),
        "sun_energy": 4.2,
        "sun_color": (1.0, 0.66, 0.32),
        "sun_rot_deg": (68.0, -10.0, 52.0),
        "fill_energy": 78.0,
        "fill_color": (0.58, 0.72, 1.0),
        "rim_energy": 220.0,
        "rim_color": (1.0, 0.62, 0.26),
        "ceiling_bounce": 14.0,
        "fire_loc": (2.1, -2.2, 1.9),
    },
    "cool_diner_night": {
        "hdri": "kloppenheim",
        "hdri_strength": 0.14,
        "bg_color": (0.07, 0.11, 0.24, 1.0),
        "sun_energy": 0.55,
        "sun_color": (0.42, 0.60, 0.98),
        "sun_rot_deg": (50.0, 10.0, -40.0),
        "fill_energy": 165.0,
        "fill_color": (1.0, 0.74, 0.42),
        "rim_energy": 185.0,
        "rim_color": (0.42, 0.74, 1.0),
        "ceiling_bounce": 12.0,
        "fire_loc": (1.6, -2.3, 2.2),
    },
    "dramatic_reveal": {
        "hdri": "kloofendal",
        "hdri_strength": 0.18,
        "bg_color": (0.08, 0.10, 0.16, 1.0),
        "sun_energy": 2.9,
        "sun_color": (1.0, 0.92, 0.80),
        "sun_rot_deg": (38.0, -24.0, 26.0),
        "fill_energy": 58.0,
        "fill_color": (0.58, 0.72, 0.98),
        "rim_energy": 260.0,
        "rim_color": (1.0, 0.82, 0.50),
        "ceiling_bounce": 10.0,
        "fire_loc": (1.6, -2.5, 2.2),
    },
    "rainy_porch": {
        "hdri": "kloofendal",
        "hdri_strength": 0.34,
        "bg_color": (0.28, 0.38, 0.52, 1.0),
        "sun_energy": 1.35,
        "sun_color": (0.72, 0.84, 1.0),
        "sun_rot_deg": (42.0, 12.0, 20.0),
        "fill_energy": 145.0,
        "fill_color": (1.0, 0.76, 0.44),
        "rim_energy": 150.0,
        "rim_color": (0.64, 0.82, 1.0),
        "ceiling_bounce": 14.0,
        "fire_loc": (1.7, -2.3, 2.1),
    },
    "morning_sun": {
        "hdri": "kloofendal",
        "hdri_strength": 0.52,
        "bg_color": (0.50, 0.74, 0.98, 1.0),
        "sun_energy": 4.4,
        "sun_color": (1.0, 0.90, 0.70),
        "sun_rot_deg": (40.0, -16.0, 28.0),
        "int_key_energy": 290.0,
        "int_key_color": (1.0, 0.93, 0.78),
        "fill_energy": 115.0,
        "fill_color": (0.62, 0.52, 0.76),      # #382734-inspired plum-violet shadow fill
        "rim_energy": 235.0,
        "rim_color": (1.0, 0.88, 0.56),
        "ceiling_bounce": 42.0,
        "fire_loc": (1.8, -2.4, 2.3),
    },
    "moody_night": {
        "hdri": "kloppenheim",
        "hdri_strength": 0.16,
        "bg_color": (0.06, 0.08, 0.20, 1.0),
        "sun_energy": 1.15,
        "sun_color": (0.48, 0.66, 1.0),
        "sun_rot_deg": (48.0, 14.0, -36.0),
        "int_key_energy": 240.0,
        "int_key_color": (1.0, 0.84, 0.58),
        "fill_energy": 145.0,
        "fill_color": (0.42, 0.36, 0.68),      # #201537 / #242547 indigo-violet fill
        "rim_energy": 250.0,
        "rim_color": (0.46, 0.78, 1.0),
        "ceiling_bounce": 18.0,
        "fire_loc": (1.6, -2.3, 2.2),
    },
    "rainy_street": {
        "hdri": "kloofendal",
        "hdri_strength": 0.24,
        "bg_color": (0.14, 0.20, 0.34, 1.0),
        "sun_energy": 1.35,
        "sun_color": (0.58, 0.76, 1.0),
        "sun_rot_deg": (44.0, 10.0, 22.0),
        "int_key_energy": 210.0,
        "int_key_color": (1.0, 0.82, 0.52),
        "fill_energy": 140.0,
        "fill_color": (0.44, 0.40, 0.72),      # #242547 slate-indigo shadow fill
        "rim_energy": 240.0,
        "rim_color": (0.56, 0.82, 1.0),
        "ceiling_bounce": 16.0,
        "fire_loc": (1.8, -2.3, 2.1),
        "rain_fx": True,
        "wet_ground": True,
    },
    "warm_interior": {
        "hdri": "kloofendal",
        "hdri_strength": 0.40,
        "bg_color": (0.64, 0.50, 0.36, 1.0),
        "sun_energy": 3.2,
        "sun_color": (1.0, 0.84, 0.58),
        "sun_rot_deg": (50.0, -14.0, 34.0),
        "int_key_energy": 295.0,
        "int_key_color": (1.0, 0.88, 0.66),
        "fill_energy": 110.0,
        "fill_color": (0.66, 0.52, 0.76),      # #382734-inspired warm plum shadow fill
        "rim_energy": 230.0,
        "rim_color": (1.0, 0.82, 0.48),
        "ceiling_bounce": 36.0,
        "fire_loc": (1.7, -2.4, 2.2),
    },
}


def _col(name: str, scene: Any = None):
    import bpy
    sc = scene or bpy.context.scene
    c = bpy.data.collections.get(name)
    if c is None:
        c = bpy.data.collections.new(name)
        sc.collection.children.link(c)
    return c


def _link_only(obj: Any, col: Any) -> None:
    if obj.name not in col.objects:
        col.objects.link(obj)
    for uc in list(obj.users_collection):
        if uc != col:
            try:
                uc.objects.unlink(obj)
            except RuntimeError:
                pass


def _box(
    name: str,
    size: Tuple[float, float, float],
    loc: Tuple[float, float, float],
    mat: Any = None,
    col: Any = None,
    rot: Tuple[float, float, float] = (0.0, 0.0, 0.0),
    bevel: float = 0.0,
):
    """Create a scaled box with scale baked cleanly into vertices so PBR UV tiling never stretches."""
    import bpy

    c = col or bpy.context.scene.collection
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
    if mat is not None:
        obj.data.materials.append(mat)
    _link_only(obj, c)
    return obj


def _cyl(
    name: str,
    radius: float,
    depth: float,
    loc: Tuple[float, float, float],
    mat: Any = None,
    col: Any = None,
    rot: Tuple[float, float, float] = (0.0, 0.0, 0.0),
    verts: int = 24,
):
    import bpy

    c = col or bpy.context.scene.collection
    bpy.ops.mesh.primitive_cylinder_add(vertices=verts, radius=radius, depth=depth, location=loc)
    obj = bpy.context.active_object
    obj.name = name
    obj.rotation_euler = tuple(float(r) for r in rot)
    if mat is not None:
        obj.data.materials.append(mat)
    _link_only(obj, c)
    return obj


def _make_emissive(name: str, color: Tuple[float, float, float], strength: float = 4.0):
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


def _create_anchors(positions: Dict[str, Dict[str, Any]], col: Any) -> Dict[str, Any]:
    import bpy
    from mathutils import Vector

    anchors: Dict[str, Any] = {}
    for name in ANCHOR_NAMES:
        spec = positions[name]
        obj = bpy.data.objects.get(name)
        if obj is None:
            obj = bpy.data.objects.new(name, None)
        obj.empty_display_type = "PLAIN_AXES"
        obj.empty_display_size = 0.18
        obj.location = tuple(float(v) for v in spec["loc"])
        if "target" in spec:
            direction = Vector(spec["target"]) - Vector(spec["loc"])
            obj.rotation_euler = direction.to_track_quat("-Z", "Y").to_euler()
        elif "rot" in spec:
            obj.rotation_euler = tuple(float(r) for r in spec["rot"])
        # Store lens / framing hint right on the anchor custom properties
        if "lens" in spec:
            obj["lens"] = float(spec["lens"])
        _link_only(obj, col)
        anchors[name] = obj
    return anchors


def apply_mood(scene: Any, mood: str = "warm_day", anchors: Optional[Dict[str, Any]] = None) -> Dict[str, Any]:
    """Configure World HDRI, Sun key, Area fill, Rim, and flatshade fire_key for a given mood."""
    import bpy

    if mood not in MOOD_SPECS:
        mood = "warm_day"
    cfg = MOOD_SPECS[mood]
    lcol = _col("Set_Lights", scene)

    # World shader with cached Poly Haven HDRI fallback to solid sky tint
    w = scene.world or bpy.data.worlds.new("SetWorld")
    scene.world = w
    w.use_nodes = True
    nt = w.node_tree
    N = nt.nodes
    L = nt.links.new
    for n in list(N):
        N.remove(n)
    out = N.new("ShaderNodeOutputWorld")
    bg = N.new("ShaderNodeBackground")
    bg.inputs["Strength"].default_value = float(cfg["hdri_strength"])
    hdri_path = asset_bridge.find_hdri(cfg["hdri"])
    if hdri_path and os.path.isfile(hdri_path):
        env = N.new("ShaderNodeTexEnvironment")
        env.image = bpy.data.images.load(hdri_path, check_existing=True)
        L(env.outputs["Color"], bg.inputs["Color"])
    else:
        bg.inputs["Color"].default_value = cfg["bg_color"]
    L(bg.outputs["Background"], out.inputs["Surface"])

    def _light(nm: str, ltype: str, energy: float, color: Tuple[float, float, float],
               loc: Tuple[float, float, float], rot_deg: Tuple[float, float, float], size: float = 2.0):
        obj = bpy.data.objects.get(nm)
        if obj is None or obj.type != "LIGHT":
            ld = bpy.data.lights.new(nm, type=ltype)
            obj = bpy.data.objects.new(nm, ld)
        else:
            ld = obj.data
            ld.type = ltype
        ld.energy = float(energy)
        ld.color = color
        if hasattr(ld, "size") and ltype == "AREA":
            ld.size = size
        if ltype == "SUN" and hasattr(ld, "angle"):
            ld.angle = math.radians(6.0)
        obj.location = loc
        obj.rotation_euler = tuple(math.radians(a) for a in rot_deg)
        _link_only(obj, lcol)
        return obj

    _light("SetSunKey", "SUN", cfg["sun_energy"], cfg["sun_color"], (4.0, -4.0, 5.0), cfg["sun_rot_deg"])
    _light("SetInteriorKey", "AREA", float(cfg.get("int_key_energy", 180.0)), cfg.get("int_key_color", cfg["sun_color"]), (1.9, -1.75, 2.95), (52.0, 0.0, 32.0), size=2.4)
    _light("SetFillArea", "AREA", cfg["fill_energy"], cfg["fill_color"], (-2.6, -2.5, 2.3), (62.0, 0.0, -34.0), size=2.6)
    _light("SetRimArea", "AREA", float(cfg["rim_energy"]) * 1.15, cfg["rim_color"], (0.45, 1.55, 2.55), (122.0, 0.0, 180.0), size=2.0)
    _light("SetCeilingBounce", "AREA", float(cfg.get("ceiling_bounce", 28.0)) * 0.80, cfg["sun_color"], (0.0, -0.35, 3.88), (0.0, 0.0, 0.0), size=3.4)

    # Focused overhead HeroPropSpot pool light aimed onto PROP_HERO so tabletop props pop off darker wood surfaces
    if anchors and "PROP_HERO" in anchors:
        from mathutils import Vector
        h_loc = Vector(anchors["PROP_HERO"].location)
        sp_loc = h_loc + Vector((-0.22, -0.48, 1.42))
        sp_obj = bpy.data.objects.get("HeroPropSpot")
        if sp_obj is None or sp_obj.type != "LIGHT":
            sp_ld = bpy.data.lights.new("HeroPropSpot", type="SPOT")
            sp_obj = bpy.data.objects.new("HeroPropSpot", sp_ld)
        else:
            sp_ld = sp_obj.data
            sp_ld.type = "SPOT"
        sp_ld.energy = 125.0
        sp_ld.color = (1.0, 0.96, 0.86)
        sp_ld.spot_size = math.radians(36.0)
        sp_ld.spot_blend = 0.48
        sp_obj.location = tuple(sp_loc)
        sp_obj.rotation_euler = (h_loc - sp_loc).to_track_quat("-Z", "Y").to_euler()
        _link_only(sp_obj, lcol)

    # Gentle world mist / haze settings for subtle far-background depth separation
    if hasattr(w, "mist_settings"):
        w.mist_settings.use_mist = True
        w.mist_settings.start = 3.6
        w.mist_settings.depth = 8.5
        w.mist_settings.falloff = "QUADRATIC"

    # flatshade.card_material relies on `fire_key` to light 2D character/face cards cleanly
    fire = bpy.data.objects.get("fire_key")
    if fire is None:
        fire = bpy.data.objects.new("fire_key", None)
    fire_loc = cfg["fire_loc"]
    if anchors and "KEY_LIGHT_ANCHOR" in anchors:
        anchors["KEY_LIGHT_ANCHOR"].location = fire_loc
    fire.location = fire_loc
    _link_only(fire, lcol)

    scene["active_mood"] = mood
    if cfg.get("wet_ground"):
        for mat_nm in ("StreetPave", "StreetAsphalt", "YardGround", "YardPath"):
            mat = bpy.data.materials.get(mat_nm)
            if mat and mat.use_nodes:
                for n in mat.node_tree.nodes:
                    if n.type == "BSDF_PRINCIPLED":
                        n.inputs["Roughness"].default_value = 0.16
                        if "Specular IOR Level" in n.inputs:
                            n.inputs["Specular IOR Level"].default_value = 0.78
    return {"mood": mood, "hdri": hdri_path, "fire_key": fire}


def _fresh_scene(scene: Any = None):
    import bpy
    bpy.ops.wm.read_factory_settings(use_empty=True)
    return bpy.context.scene


def _build_room_shell(
    name: str,
    width: float = 7.6,
    depth: float = 7.2,
    height: float = 4.2,
    back_y: float = 2.35,
    wall_mat: Any = None,
    floor_mat: Any = None,
    ceiling_mat: Any = None,
    trim_mat: Any = None,
    window_cutout: Optional[Tuple[float, float, float, float]] = None,
    col: Any = None,
) -> Dict[str, Any]:
    """Build a closed 4-wall + floor + ceiling architectural room shell with baseboards & optional framed window."""
    scol = col or _col("Set_Geometry")
    c_mat = ceiling_mat or wall_mat
    t_mat = trim_mat or wall_mat
    cy = back_y - depth * 0.5
    front_y = back_y - depth
    half_w = width * 0.5
    wt = 0.24  # wall thickness

    # 1. Floor slab & full closed ceiling slab extending 0.5m past all 4 walls (zero sky leaks)
    _box(f"{name}_Floor", (width + 1.0, depth + 1.0, 0.14), (0.0, cy, -0.07), floor_mat, scol)
    _box(f"{name}_Ceiling", (width + 1.2, depth + 1.2, 0.18), (0.0, cy, height + 0.09), c_mat, scol)

    # 2. Side walls + rear wall behind camera
    _box(f"{name}_WallL", (wt, depth + 0.4, height), (-half_w, cy, height * 0.5), wall_mat, scol)
    _box(f"{name}_WallR", (wt, depth + 0.4, height), (half_w, cy, height * 0.5), wall_mat, scol)
    _box(f"{name}_WallFront", (width + 0.4, wt, height), (0.0, front_y, height * 0.5), wall_mat, scol)

    # 3. Back wall (with optional framed exterior window cutout `(wx0, wx1, wz0, wz1)`)
    if window_cutout is not None:
        wx0, wx1, wz0, wz1 = (float(v) for v in window_cutout)
        ww = max(0.2, wx1 - wx0)
        wh = max(0.2, wz1 - wz0)
        wcx = 0.5 * (wx0 + wx1)
        wcz = 0.5 * (wz0 + wz1)
        lw = max(0.1, wx0 - (-half_w))
        rw = max(0.1, half_w - wx1)
        _box(f"{name}_BackWallL", (lw, wt, height), (-half_w + lw * 0.5, back_y, height * 0.5), wall_mat, scol)
        _box(f"{name}_BackWallR", (rw, wt, height), (wx1 + rw * 0.5, back_y, height * 0.5), wall_mat, scol)
        _box(f"{name}_BackWallUnderWin", (ww + 0.04, wt, max(0.05, wz0)), (wcx, back_y, wz0 * 0.5), wall_mat, scol)
        over_h = max(0.1, height - wz1)
        _box(f"{name}_BackWallOverWin", (ww + 0.04, wt, over_h), (wcx, back_y, wz1 + over_h * 0.5), wall_mat, scol)
        # Beveled window casing + mullions + sill + side jambs
        _box(f"{name}_WinSill", (ww + 0.20, wt + 0.12, 0.07), (wcx, back_y - 0.02, wz0 + 0.02), t_mat, scol, bevel=0.014)
        _box(f"{name}_WinHeader", (ww + 0.18, wt + 0.08, 0.08), (wcx, back_y - 0.01, wz1 - 0.02), t_mat, scol, bevel=0.014)
        _box(f"{name}_WinJambL", (0.07, wt + 0.08, wh), (wx0 + 0.02, back_y - 0.01, wcz), t_mat, scol, bevel=0.012)
        _box(f"{name}_WinJambR", (0.07, wt + 0.08, wh), (wx1 - 0.02, back_y - 0.01, wcz), t_mat, scol, bevel=0.012)
        _box(f"{name}_WinMullionV", (0.05, 0.08, wh), (wcx, back_y, wcz), t_mat, scol, bevel=0.008)
        _box(f"{name}_WinMullionH", (ww, 0.08, 0.05), (wcx, back_y, wcz), t_mat, scol, bevel=0.008)
    else:
        _box(f"{name}_BackWall", (width + 0.4, wt, height), (0.0, back_y, height * 0.5), wall_mat, scol)

    # 4. Baseboards & ceiling crown molding
    _box(f"{name}_BaseBack", (width, 0.06, 0.14), (0.0, back_y - wt * 0.5 - 0.02, 0.07), t_mat, scol)
    _box(f"{name}_BaseL", (0.06, depth, 0.14), (-half_w + wt * 0.5 + 0.02, cy, 0.07), t_mat, scol)
    _box(f"{name}_BaseR", (0.06, depth, 0.14), (half_w - wt * 0.5 - 0.02, cy, 0.07), t_mat, scol)
    _box(f"{name}_CrownBack", (width, 0.08, 0.12), (0.0, back_y - wt * 0.5 - 0.03, height - 0.06), t_mat, scol)
    _box(f"{name}_CrownL", (0.08, depth, 0.12), (-half_w + wt * 0.5 + 0.03, cy, height - 0.06), t_mat, scol)
    _box(f"{name}_CrownR", (0.08, depth, 0.12), (half_w - wt * 0.5 - 0.03, cy, height - 0.06), t_mat, scol)
    return {"height": height, "back_y": back_y, "width": width, "depth": depth}


def _add_wainscoting(name: str, width: float, depth: float, back_y: float, trim_mat: Any, col: Any) -> None:
    """3D beveled wood wainscoting + chair rail along back and side walls (skipping collision tokens cleanly)."""
    cy = back_y - depth * 0.5
    half_w = width * 0.5
    wt = 0.24
    # Back wall lower wood paneling + beveled chair rail
    _box(f"{name}_WainscotBack", (width - 0.1, 0.04, 0.88), (0.0, back_y - wt * 0.5 - 0.015, 0.44), trim_mat, col, bevel=0.008)
    _box(f"{name}_WainscotRailBack", (width - 0.08, 0.07, 0.06), (0.0, back_y - wt * 0.5 - 0.025, 0.90), trim_mat, col, bevel=0.012)
    # Side wall lower wood paneling + chair rails
    _box(f"{name}_WainscotL", (0.04, depth - 0.1, 0.88), (-half_w + wt * 0.5 + 0.015, cy, 0.44), trim_mat, col, bevel=0.008)
    _box(f"{name}_WainscotRailL", (0.07, depth - 0.08, 0.06), (-half_w + wt * 0.5 + 0.025, cy, 0.90), trim_mat, col, bevel=0.012)
    _box(f"{name}_WainscotR", (0.04, depth - 0.1, 0.88), (half_w - wt * 0.5 - 0.015, cy, 0.44), trim_mat, col, bevel=0.008)
    _box(f"{name}_WainscotRailR", (0.07, depth - 0.08, 0.06), (half_w - wt * 0.5 - 0.025, cy, 0.90), trim_mat, col, bevel=0.012)


SET_THEMES: Dict[str, Dict[str, Any]] = {
    "hardware_shop": {
        "wall_tint": (0.82, 0.58, 0.34, 1.0),
        "trim_tint": (0.52, 0.24, 0.10, 1.0),
        "floor_tint": (0.76, 0.56, 0.34, 1.0),
        "sign_title": "SMITH HARDWARE",
        "sign_sub": "KEYS • LOCKS • TOOLS",
        "sign_bg": "#1e324a",
        "sign_accent": "#f0b43c",
        "shelf_style": "grocery",
        "centerpiece": "pos_terminal",
        "mug_color": "#d95d39",
    },
    "coffee_shop": {
        "wall_tint": (0.88, 0.76, 0.58, 1.0),
        "trim_tint": (0.34, 0.16, 0.08, 1.0),
        "floor_tint": (0.64, 0.44, 0.26, 1.0),
        "sign_title": "CORNER ROASTERY",
        "sign_sub": "ESPRESSO • PASTRIES",
        "sign_bg": "#3b2314",
        "sign_accent": "#f2c166",
        "shelf_style": "grocery",
        "centerpiece": "coffee_mug_register",
        "mug_color": "#2f6b58",
    },
    "luxury_boutique": {
        "wall_tint": (0.16, 0.24, 0.44, 1.0),
        "trim_tint": (0.40, 0.22, 0.12, 1.0),
        "floor_tint": (0.72, 0.62, 0.48, 1.0),
        "sign_title": "ATELIER FIFTH",
        "sign_sub": "CURATED TIMEPIECES",
        "sign_bg": "#111828",
        "sign_accent": "#e8c05a",
        "shelf_style": "office",
        "centerpiece": "luxury_display",
        "mug_color": "#1c2438",
    },
    "bank_teller": {
        "wall_tint": (0.14, 0.40, 0.36, 1.0),
        "trim_tint": (0.42, 0.16, 0.08, 1.0),
        "floor_tint": (0.62, 0.54, 0.42, 1.0),
        "sign_title": "FIRST TRUST BANK",
        "sign_sub": "TELLER DESK • LOANS",
        "sign_bg": "#12342c",
        "sign_accent": "#eab949",
        "shelf_style": "office",
        "centerpiece": "bank_plaque",
        "mug_color": "#164234",
    },
    "corporate_office": {
        "wall_tint": (0.14, 0.44, 0.42, 1.0),
        "trim_tint": (0.46, 0.14, 0.06, 1.0),
        "floor_tint": (0.44, 0.20, 0.08, 1.0),
        "sign_title": "Q4 STRATEGY",
        "sign_sub": "EXECUTIVE SUITE",
        "sign_bg": "#142e3c",
        "sign_accent": "#f0c24b",
        "shelf_style": "office",
        "centerpiece": "pos_terminal",
        "mug_color": "#24476e",
    },
    "home_study": {
        "wall_tint": (0.78, 0.56, 0.36, 1.0),
        "trim_tint": (0.48, 0.22, 0.10, 1.0),
        "floor_tint": (0.58, 0.34, 0.18, 1.0),
        "sign_title": "DAILY NOTES",
        "sign_sub": "COMPOUNDING PLANS",
        "sign_bg": "#2b3828",
        "sign_accent": "#f2bc52",
        "shelf_style": "office",
        "centerpiece": "coffee_mug_register",
        "mug_color": "#b8452e",
    },
    "grocery": {
        "wall_tint": (0.88, 0.78, 0.52, 1.0),
        "trim_tint": (0.18, 0.44, 0.26, 1.0),
        "floor_tint": (0.78, 0.70, 0.54, 1.0),
        "sign_title": "CORNER GROCER",
        "sign_sub": "FRESH • CANS • CASH",
        "sign_bg": "#1a4228",
        "sign_accent": "#f4c842",
        "shelf_style": "grocery",
        "centerpiece": "pos_terminal",
        "mug_color": "#2f6b58",
    },
    "diner": {
        "wall_tint": (0.86, 0.48, 0.36, 1.0),
        "trim_tint": (0.18, 0.36, 0.56, 1.0),
        "floor_tint": (0.72, 0.68, 0.62, 1.0),
        "sign_title": "STARLIGHT DINER",
        "sign_sub": "OPEN 24 HOURS",
        "sign_bg": "#521822",
        "sign_accent": "#f5cb5c",
        "shelf_style": "grocery",
        "centerpiece": "coffee_mug_register",
        "mug_color": "#c94a38",
    },
    "pawn_shop": {
        "wall_tint": (0.32, 0.24, 0.42, 1.0),
        "trim_tint": (0.44, 0.22, 0.10, 1.0),
        "floor_tint": (0.52, 0.36, 0.22, 1.0),
        "sign_title": "APEX PAWN",
        "sign_sub": "GOLD • WATCHES • CASH",
        "sign_bg": "#241938",
        "sign_accent": "#f0b840",
        "shelf_style": "office",
        "centerpiece": "luxury_display",
        "mug_color": "#4a2545",
    },
}

DEFAULT_THEME_FOR_SET = {
    "store_counter": "hardware_shop",
    "office_desk": "corporate_office",
    "street_storefront": "hardware_shop",
    "outdoor_yard": "home_study",
    "cutaway_studio": "corporate_office",
}


def _resolve_theme(set_name: str, theme: Optional[str]) -> Tuple[str, Dict[str, Any]]:
    tname = str(theme or "").strip().lower()
    if tname not in SET_THEMES and tname:
        if any(k in tname for k in ("groc", "super", "market", "produce", "bodega")):
            tname = "grocery"
        elif any(k in tname for k in ("diner", "restaur", "kitchen", "bistro", "burger", "food")):
            tname = "diner"
        elif any(k in tname for k in ("coffee", "cafe", "roast", "bakery", "espresso")):
            tname = "coffee_shop"
        elif any(k in tname for k in ("pawn", "thrift", "antique", "vintage", "salvage")):
            tname = "pawn_shop"
        elif any(k in tname for k in ("lux", "watch", "jewel", "boutique", "fashion", "designer")):
            tname = "luxury_boutique"
        elif any(k in tname for k in ("bank", "vault", "teller", "loan", "credit", "finance")):
            tname = "bank_teller"
        elif any(k in tname for k in ("hardw", "lock", "tool", "repair", "auto", "garage")):
            tname = "hardware_shop"
        elif any(k in tname for k in ("office", "corp", "exec", "law", "agency", "firm", "board")):
            tname = "corporate_office"
        elif any(k in tname for k in ("home", "study", "yard", "park", "alley", "libr")):
            tname = "home_study"
    if tname not in SET_THEMES:
        tname = DEFAULT_THEME_FOR_SET.get(set_name, "hardware_shop")
    return tname, SET_THEMES[tname]


def _sign_text_pair(th: Dict[str, Any], custom_sign_text: Optional[str]) -> Tuple[str, str]:
    txt = str(custom_sign_text or "").strip()
    if txt:
        return txt.upper()[:24], ""
    return th["sign_title"], th["sign_sub"]


# ------------------------------------------------------------------ 4 Reusable 3-Layer Sets
def build_store_counter(mood: str = "warm_day", scene: Any = None, theme: Optional[str] = None, custom_sign_text: Optional[str] = None) -> Dict[str, Any]:
    """3-layer closed neighborhood shop: ceiling shell, themed counter centerpiece, wall sign/clock & stocked shelves."""
    sc = scene or _fresh_scene()
    scol = _col("Set_Geometry", sc)
    acol = _col("Set_Anchors", sc)
    theme_name, th = _resolve_theme("store_counter", theme)

    m_floor = asset_bridge.make_pbr_material("StoreFloor", "floor_tiles", th["floor_tint"], uv_scale=(0.7, 0.7, 0.7), roughness=0.44, tint=th["floor_tint"], tint_fac=0.52)
    m_wall = asset_bridge.make_pbr_material("StoreWall", "white_plaster", th["wall_tint"], uv_scale=(0.5, 0.5, 0.5), roughness=0.76, tint=th["wall_tint"], tint_fac=0.64)
    m_ceil = asset_bridge.make_pbr_material("StoreCeiling", "white_plaster", (0.90, 0.84, 0.72, 1), uv_scale=(0.4, 0.4, 0.4), roughness=0.84, tint=(0.88, 0.82, 0.68, 1.0), tint_fac=0.50)
    m_wood = asset_bridge.make_pbr_material("StoreWood", "lacquered_cherry_wood", th["trim_tint"], uv_scale=(0.8, 0.8, 0.8), roughness=0.35, tint=th["trim_tint"], tint_fac=0.60)
    m_plank = asset_bridge.make_pbr_material("StorePlank", "weathered_planks", th["trim_tint"], uv_scale=(0.9, 0.9, 0.9), roughness=0.64, tint=th["trim_tint"], tint_fac=0.56)
    m_brass = asset_bridge.make_pbr_material("StoreBrass", None, (0.90, 0.66, 0.16, 1), roughness=0.24, metallic=0.88)
    m_bulb = _make_emissive("StorePendantGlow", (1.0, 0.84, 0.48), strength=5.8)

    _build_room_shell(
        "Store", width=7.6, depth=7.2, height=4.2, back_y=2.35,
        wall_mat=m_wall, floor_mat=m_floor, ceiling_mat=m_ceil, trim_mat=m_wood,
        window_cutout=(-1.15, 0.30, 1.05, 2.38), col=scol,
    )
    _add_wainscoting("Store", width=7.6, depth=7.2, back_y=2.35, trim_mat=m_wood, col=scol)

    # Counter at y = +0.28, top height z = 0.80 so actor behind counter shows full torso & face cleanly
    _box("Store_CounterBody", (2.5, 0.72, 0.74), (0.35, 0.28, 0.37), m_plank, scol, bevel=0.015)
    _box("Store_CounterTop", (2.62, 0.82, 0.06), (0.35, 0.28, 0.77), m_wood, scol, bevel=0.015)

    # Detailed themed counter centerpiece + framed back-wall signage + clock (zero untextured boxes!)
    import world_dressing
    world_dressing.build_counter_centerpiece(th["centerpiece"], location=(1.15, 0.30, 0.80), collection=scol)
    sign_title, sign_sub = _sign_text_pair(th, custom_sign_text)
    world_dressing.build_wall_sign(
        sign_title, sign_sub, location=(0.88, 2.20, 2.22),
        bg=th["sign_bg"], accent=th["sign_accent"], width_m=1.08, height_m=0.46,
        collection=scol, name=f"Store_WallSign_{theme_name}",
    )
    world_dressing.build_wall_clock(location=(-1.72, 2.20, 2.08), collection=scol, name="Store_WallClock")
    world_dressing.build_coffee_mug(location=(-0.58, 0.46, 0.80), color=th["mug_color"], collection=scol, name="Store_CounterMug")

    # Foreground timber arch posts anchoring cleanly from floor to ceiling z=4.2
    _box("Store_FgPostL", (0.18, 0.18, 4.2), (-2.35, -2.05, 2.1), m_wood, scol)
    _box("Store_FgPostR", (0.18, 0.18, 4.2), (2.35, -2.05, 2.1), m_wood, scol)
    _box("Store_FgBeam", (5.2, 0.20, 0.28), (0.0, -2.05, 3.25), m_wood, scol)

    # Pendant shop lights anchored straight into closed ceiling slab (z=4.2)
    for px in (-0.35, 0.75):
        _cyl(f"Store_Cord_{px:.1f}", 0.012, 1.86, (px, 0.25, 3.27), m_brass, scol)
        _cyl(f"Store_Shade_{px:.1f}", 0.16, 0.14, (px, 0.25, 2.34), m_brass, scol)
        _cyl(f"Store_Bulb_{px:.1f}", 0.06, 0.06, (px, 0.25, 2.26), m_bulb, scol)

    # Visible back-wall shelf unit directly inside 9:16 framing beside the window, rotated 90 deg so open front faces camera
    asset_bridge.import_gltf("wooden_display_shelves", location=(0.86, 2.04, 0.0), rotation=(0.0, 0.0, math.radians(-90.0)), target_height_m=1.75, name_prefix="Store_WallShelf916", collection=scol)
    world_dressing.populate_shelf((0.86, 1.98, 0.0), width_m=0.88, shelf_zs=(0.45, 0.88, 1.32), style=th["shelf_style"], seed=31, collection=scol)

    # Real Poly Haven .gltf furniture & stocked props (height-normalized cleanly to world meters)
    asset_bridge.import_gltf("wooden_display_shelves", location=(1.85, 1.95, 0.0), target_height_m=1.75, name_prefix="Store_ShelvesR", collection=scol)
    world_dressing.populate_shelf((1.85, 1.95, 0.0), width_m=0.88, shelf_zs=(0.45, 0.88, 1.32), style=th["shelf_style"], seed=37, collection=scol)
    asset_bridge.import_gltf("steel_frame_shelves", location=(-2.15, 1.85, 0.0), rotation=(0.0, 0.0, math.radians(15.0)), target_height_m=1.75, name_prefix="Store_ShelvesL", collection=scol)
    world_dressing.populate_shelf((-2.15, 1.85, 0.0), width_m=0.88, shelf_zs=(0.45, 0.90, 1.35), rot_z=math.radians(15.0), style=th["shelf_style"], seed=33, collection=scol)
    asset_bridge.import_gltf("wooden_bucket", location=(0.76, 0.40, 0.80), target_height_m=0.26, name_prefix="Store_CounterBucket", collection=scol)
    asset_bridge.import_gltf("cardboard_box", location=(-1.45, 1.55, 0.0), target_height_m=0.38, name_prefix="Store_CrateFloor", collection=scol)
    asset_bridge.import_gltf("potted_plant", location=(-2.55, -0.25, 0.0), target_height_m=1.25, name_prefix="Store_Plant", collection=scol)
    asset_bridge.import_gltf("island_tree", location=(-1.2, 5.2, -0.1), target_height_m=3.2, name_prefix="Store_OutsideTree", collection=scol)

    anchors = _create_anchors({
        "KEY_LIGHT_ANCHOR": {"loc": (1.8, -2.4, 2.3)},
        # 3/4 cross-counter staging: ACTOR_A left foreground (>=0.50m front clear), ACTOR_B right behind (>=0.38m clear)
        "ACTOR_A": {"loc": (-0.12, -0.66, 0.0)},
        "ACTOR_B": {"loc": (0.32, 1.09, 0.0)},
        "ACTOR_C": {"loc": (-1.65, -0.45, 0.0)},
        "PROP_HERO": {"loc": (0.10, 0.26, 0.805)},
        # ~42 deg 3/4 side-angle strictly inside walls/arch posts so counter surface & both faces stay well-framed during push_in
        "CAM_ESTABLISH": {"loc": (2.10, -1.92, 1.54), "target": (-0.06, 0.12, 1.05), "lens": 25.5},
        "CAM_MEDIUM_2SHOT": {"loc": (1.92, -1.72, 1.44), "target": (-0.04, 0.14, 1.08), "lens": 28.5},
        "CAM_CLOSEUP_A": {"loc": (-0.12, -2.65, 1.44), "target": (-0.12, -0.66, 1.32), "lens": 52.0},
        "CAM_CLOSEUP_B": {"loc": (0.32, -0.85, 1.48), "target": (0.32, 1.09, 1.26), "lens": 52.0},
        "CAM_MACRO": {"loc": (0.10, -0.85, 1.08), "target": (0.10, 0.26, 0.90), "lens": 68.0},
    }, acol)

    mood_info = apply_mood(sc, mood=mood, anchors=anchors)
    sc["set_name"] = "store_counter"
    sc["set_theme"] = theme_name
    return {"set_name": "store_counter", "theme": theme_name, "anchors": anchors, "mood": mood_info}


def build_office_desk(mood: str = "warm_day", scene: Any = None, theme: Optional[str] = None, custom_sign_text: Optional[str] = None) -> Dict[str, Any]:
    """3-layer closed executive office/study: ceiling shell, themed desk + lamp + mugs, stocked bookcase & clock."""
    sc = scene or _fresh_scene()
    scol = _col("Set_Geometry", sc)
    acol = _col("Set_Anchors", sc)
    theme_name, th = _resolve_theme("office_desk", theme)

    m_floor = asset_bridge.make_pbr_material("OfficeFloor", "rough_wood", th["floor_tint"], uv_scale=(0.6, 0.6, 0.6), roughness=0.44, tint=th["floor_tint"], tint_fac=0.68)
    m_wall = asset_bridge.make_pbr_material("OfficeWall", "white_plaster", th["wall_tint"], uv_scale=(0.5, 0.5, 0.5), roughness=0.76, tint=th["wall_tint"], tint_fac=0.76)
    m_ceil = asset_bridge.make_pbr_material("OfficeCeiling", "white_plaster", (0.82, 0.72, 0.54, 1), uv_scale=(0.4, 0.4, 0.4), roughness=0.84, tint=(0.76, 0.64, 0.46, 1.0), tint_fac=0.58)
    m_trim = asset_bridge.make_pbr_material("OfficeTrim", "lacquered_cherry_wood", th["trim_tint"], uv_scale=(0.7, 0.7, 0.7), roughness=0.35, tint=th["trim_tint"], tint_fac=0.72)
    m_slate = asset_bridge.make_pbr_material("OfficeSlate", None, (0.12, 0.24, 0.62, 1), roughness=0.68)
    m_panel_glow = _make_emissive("OfficeCeilingLamp", (1.0, 0.92, 0.78), strength=2.8)

    _build_room_shell(
        "Office", width=7.6, depth=7.2, height=4.2, back_y=2.45,
        wall_mat=m_wall, floor_mat=m_floor, ceiling_mat=m_ceil, trim_mat=m_trim,
        window_cutout=(-0.55, 1.25, 0.95, 2.45), col=scol,
    )
    _add_wainscoting("Office", width=7.6, depth=7.2, back_y=2.45, trim_mat=m_trim, col=scol)
    _box("Office_CeilingFixture", (1.6, 0.55, 0.06), (0.0, 0.15, 4.16), m_panel_glow, scol)
    _box("Office_Rug", (3.6, 2.8, 0.02), (0.0, 0.1, 0.01), m_slate, scol, bevel=0.01)

    # Desk + beveled apron + wainscoting + themed wall sign & clock
    _box("Office_DeskTop", (2.15, 0.96, 0.07), (0.0, 0.22, 0.78), m_trim, scol, bevel=0.015)
    _box("Office_DeskModesty", (1.92, 0.08, 0.72), (0.0, -0.18, 0.37), m_trim, scol)
    _box("Office_DeskSideL", (0.45, 0.88, 0.74), (-0.82, 0.22, 0.37), m_trim, scol)
    _box("Office_DeskSideR", (0.45, 0.88, 0.74), (0.82, 0.22, 0.37), m_trim, scol)
    _box("Office_FgColL", (0.20, 0.20, 4.2), (-2.25, -2.05, 2.1), m_trim, scol)
    _box("Office_FgColR", (0.20, 0.20, 4.2), (2.25, -2.05, 2.1), m_trim, scol)
    _box("Office_WainscotL", (2.8, 0.08, 0.95), (-1.9, 2.31, 0.48), m_trim, scol)

    import world_dressing
    sign_title, sign_sub = _sign_text_pair(th, custom_sign_text)
    world_dressing.build_wall_sign(
        sign_title, sign_sub, location=(-1.55, 2.28, 1.78),
        bg=th["sign_bg"], accent=th["sign_accent"], width_m=1.22, height_m=0.58,
        collection=scol, name=f"Office_ChartSign_{theme_name}",
    )
    world_dressing.build_wall_clock(location=(1.85, 2.28, 2.12), collection=scol, name="Office_WallClock")
    world_dressing.build_coffee_mug(location=(0.56, 0.32, 0.815), color=th["mug_color"], collection=scol, name="Office_DeskMug")

    asset_bridge.import_gltf("desk_lamp_arm", location=(-0.82, 0.38, 0.82), rotation=(0.0, 0.0, math.radians(-35.0)), target_height_m=0.44, name_prefix="Office_Lamp", collection=scol)
    asset_bridge.import_gltf("WoodenChair", location=(-0.88, 1.48, 0.0), rotation=(0.0, 0.0, math.radians(170.0)), target_height_m=1.02, name_prefix="Office_ExecChair", collection=scol)
    asset_bridge.import_gltf("wooden_display_shelves", location=(1.15, 2.12, 0.0), rotation=(0.0, 0.0, math.radians(-90.0)), target_height_m=1.75, name_prefix="Office_Bookcase", collection=scol)
    world_dressing.populate_shelf((1.15, 2.06, 0.0), width_m=0.88, shelf_zs=(0.45, 0.88, 1.32), style="office", seed=51, collection=scol)
    asset_bridge.import_gltf("ceramic_vase", location=(-0.62, 0.46, 0.815), target_height_m=0.22, name_prefix="Office_DeskVase", collection=scol)
    asset_bridge.import_gltf("potted_plant", location=(-1.85, 1.35, 0.0), target_height_m=1.25, name_prefix="Office_PlantBack", collection=scol)
    asset_bridge.import_gltf("potted_plant", location=(1.82, -1.35, 0.0), target_height_m=1.15, name_prefix="Office_PlantFg", collection=scol)

    anchors = _create_anchors({
        "KEY_LIGHT_ANCHOR": {"loc": (1.6, -2.5, 2.2)},
        # 3/4 cross-desk staging: ACTOR_A left foreground (>=0.50m front clear), ACTOR_B right behind (>=0.38m clear)
        "ACTOR_A": {"loc": (-0.12, -0.78, 0.0)},
        "ACTOR_B": {"loc": (0.32, 1.12, 0.0)},
        "ACTOR_C": {"loc": (1.55, 0.45, 0.0)},
        "PROP_HERO": {"loc": (0.05, 0.22, 0.82)},
        "CAM_ESTABLISH": {"loc": (2.00, -1.95, 1.54), "target": (0.02, 0.22, 1.05), "lens": 30.0},
        "CAM_MEDIUM_2SHOT": {"loc": (1.85, -1.70, 1.44), "target": (0.02, 0.22, 1.08), "lens": 34.0},
        "CAM_CLOSEUP_A": {"loc": (-0.12, -2.75, 1.44), "target": (-0.12, -0.78, 1.32), "lens": 52.0},
        "CAM_CLOSEUP_B": {"loc": (0.32, -0.85, 1.48), "target": (0.32, 1.12, 1.26), "lens": 52.0},
        "CAM_MACRO": {"loc": (0.05, -0.78, 1.05), "target": (0.05, 0.22, 0.92), "lens": 64.0},
    }, acol)

    mood_info = apply_mood(sc, mood=mood, anchors=anchors)
    sc["set_name"] = "office_desk"
    sc["set_theme"] = theme_name
    return {"set_name": "office_desk", "theme": theme_name, "anchors": anchors, "mood": mood_info}


def build_street_storefront(mood: str = "golden_hour", scene: Any = None, theme: Optional[str] = None, custom_sign_text: Optional[str] = None) -> Dict[str, Any]:
    """3-layer exterior street corner: foreground streetlamp/curb, themed brick storefront & awning, trees/HDRI sky."""
    sc = scene or _fresh_scene()
    scol = _col("Set_Geometry", sc)
    acol = _col("Set_Anchors", sc)
    theme_name, th = _resolve_theme("street_storefront", theme)

    m_pave = asset_bridge.make_pbr_material("StreetPave", "concrete_pavement", (0.54, 0.54, 0.56, 1), uv_scale=(0.5, 0.5, 0.5), roughness=0.85)
    m_road = asset_bridge.make_pbr_material("StreetAsphalt", "gravel_road", (0.22, 0.23, 0.26, 1), uv_scale=(0.5, 0.5, 0.5), roughness=0.90)
    m_brick = asset_bridge.make_pbr_material("ShopBrick", "castle_brick", (0.68, 0.24, 0.16, 1), uv_scale=(0.6, 0.6, 0.6), roughness=0.78, tint=(0.68, 0.24, 0.16, 1.0), tint_fac=0.45)
    m_trim = asset_bridge.make_pbr_material("ShopTrim", "lacquered_cherry_wood", th["trim_tint"], uv_scale=(0.7, 0.7, 0.7), roughness=0.45, tint=th["trim_tint"], tint_fac=0.60)
    m_awning = asset_bridge.make_pbr_material("ShopAwning", None, (0.84, 0.16, 0.16, 1), roughness=0.70)
    m_win_glow = _make_emissive("ShopWindowGlow", (1.0, 0.88, 0.66), strength=1.6)

    # Layer 2 (Sidewalk + Road + Brick Storefront Facade)
    _box("Street_Sidewalk", (12.0, 4.6, 0.16), (0.0, 1.2, -0.08), m_pave, scol, bevel=0.015)
    _box("Street_Road", (12.0, 6.0, 0.10), (0.0, -4.1, -0.14), m_road, scol)
    _box("Shop_FacadeMain", (6.2, 0.45, 3.8), (-0.4, 2.25, 1.9), m_brick, scol)
    _box("Shop_DoorFrame", (1.15, 0.52, 2.35), (-1.45, 2.18, 1.18), m_trim, scol, bevel=0.01)
    _box("Shop_DoorGlass", (0.86, 0.08, 2.05), (-1.45, 1.95, 1.08), m_win_glow, scol)
    _box("Shop_WindowFrame", (2.4, 0.52, 1.65), (0.75, 2.18, 1.48), m_trim, scol, bevel=0.01)
    _box("Shop_WindowGlass", (2.15, 0.08, 1.42), (0.75, 1.94, 1.48), m_win_glow, scol)
    _box("Shop_Awning", (4.8, 1.25, 0.14), (-0.25, 1.65, 2.48), m_awning, scol, rot=(math.radians(18.0), 0.0, 0.0), bevel=0.02)

    import world_dressing
    sign_title, sign_sub = _sign_text_pair(th, custom_sign_text)
    world_dressing.build_wall_sign(
        sign_title, sign_sub, location=(-0.25, 1.92, 2.95),
        bg=th["sign_bg"], accent=th["sign_accent"], width_m=3.4, height_m=0.62,
        collection=scol, name=f"Shop_Signboard_{theme_name}",
    )

    # Layer 1 (Foreground curb framing & streetlamp)
    asset_bridge.import_gltf("street_lamp", location=(-2.05, -0.85, 0.0), target_height_m=3.6, name_prefix="Street_Lamp", collection=scol)
    asset_bridge.import_gltf("wooden_crate", location=(1.45, 1.35, 0.0), rotation=(0.0, 0.0, math.radians(18.0)), target_height_m=0.36, name_prefix="Street_Crate", collection=scol)
    asset_bridge.import_gltf("barrel", location=(2.25, 1.15, 0.0), target_height_m=0.92, name_prefix="Street_Barrel", collection=scol)

    # Layer 3 (Background neighbor block + trees against HDRI sky)
    _box("Street_NeighborWall", (5.5, 2.5, 4.4), (-5.8, 3.5, 2.2), m_brick, scol)
    asset_bridge.import_gltf("island_tree", location=(3.9, 3.6, -0.1), target_height_m=3.4, name_prefix="Street_TreeR", collection=scol)
    asset_bridge.import_gltf("island_tree", location=(-4.2, 5.4, -0.1), target_height_m=3.6, name_prefix="Street_TreeL", collection=scol)

    anchors = _create_anchors({
        "KEY_LIGHT_ANCHOR": {"loc": (2.1, -2.2, 1.9)},
        "ACTOR_A": {"loc": (0.0, 0.35, 0.0)},
        "ACTOR_B": {"loc": (-1.10, 0.55, 0.0)},
        "ACTOR_C": {"loc": (1.15, 0.45, 0.0)},
        "PROP_HERO": {"loc": (0.45, 0.30, 0.95)},
        "CAM_ESTABLISH": {"loc": (0.15, -4.15, 1.25), "target": (0.0, 0.55, 1.15), "lens": 36.0},
        "CAM_MEDIUM_2SHOT": {"loc": (-0.25, -2.65, 1.10), "target": (-0.25, 0.45, 1.05), "lens": 48.0},
        "CAM_CLOSEUP_A": {"loc": (0.0, -1.65, 1.48), "target": (0.0, 0.35, 1.45), "lens": 64.0},
        "CAM_CLOSEUP_B": {"loc": (-1.10, -1.45, 1.46), "target": (-1.10, 0.55, 1.44), "lens": 64.0},
        "CAM_MACRO": {"loc": (0.45, -0.75, 1.04), "target": (0.45, 0.30, 0.95), "lens": 68.0},
    }, acol)

    mood_info = apply_mood(sc, mood=mood, anchors=anchors)
    sc["set_name"] = "street_storefront"
    sc["set_theme"] = theme_name
    return {"set_name": "street_storefront", "theme": theme_name, "anchors": anchors, "mood": mood_info}


def build_outdoor_yard(mood: str = "golden_hour", scene: Any = None, theme: Optional[str] = None, custom_sign_text: Optional[str] = None) -> Dict[str, Any]:
    """3-layer outdoor park/alley/yard: textured grass+path, wooden picket fence, foliage trees, bench & sign post."""
    sc = scene or _fresh_scene()
    scol = _col("Set_Geometry", sc)
    acol = _col("Set_Anchors", sc)
    theme_name, th = _resolve_theme("outdoor_yard", theme)

    m_grass = asset_bridge.make_pbr_material("YardGround", "leafy_grass", (0.28, 0.50, 0.20, 1), uv_scale=(0.45, 0.45, 0.45), roughness=0.84, tint=(0.30, 0.56, 0.22, 1.0), tint_fac=0.55)
    m_path = asset_bridge.make_pbr_material("YardPath", "concrete_pavement", (0.62, 0.58, 0.52, 1), uv_scale=(0.6, 0.6, 0.6), roughness=0.78, tint=(0.68, 0.62, 0.54, 1.0), tint_fac=0.35)
    m_fence = asset_bridge.make_pbr_material("YardFence", "weathered_planks", (0.56, 0.36, 0.20, 1), uv_scale=(0.8, 0.8, 0.8), roughness=0.68, tint=(0.60, 0.38, 0.22, 1.0), tint_fac=0.45)
    m_wood = asset_bridge.make_pbr_material("YardBenchWood", "lacquered_cherry_wood", th["trim_tint"], uv_scale=(0.8, 0.8, 0.8), roughness=0.46, tint=th["trim_tint"], tint_fac=0.55)
    m_iron = asset_bridge.make_pbr_material("YardIron", None, (0.16, 0.17, 0.20, 1), roughness=0.42, metallic=0.82)

    # Layer 2: Grass ground + stone/wood stepping path
    _box("Yard_Ground", (14.0, 12.0, 0.18), (0.0, 1.2, -0.09), m_grass, scol)
    _box("Yard_MainPath", (2.4, 7.6, 0.04), (0.10, -0.4, 0.02), m_path, scol, bevel=0.01)
    for si, sy in enumerate((-2.0, -1.35, -0.7, 0.85, 1.55)):
        _box(f"Yard_SteppingStone_{si}", (1.15, 0.48, 0.03), (0.10, sy, 0.025), m_path, scol, bevel=0.012)

    # Wooden picket/slat fence along back y=2.35 + side returns
    _box("Yard_FenceRailBot", (9.0, 0.06, 0.09), (0.0, 2.35, 0.36), m_fence, scol)
    _box("Yard_FenceRailTop", (9.0, 0.06, 0.09), (0.0, 2.35, 1.10), m_fence, scol)
    for pi in range(-14, 15):
        px = pi * 0.30
        _box(f"Yard_Picket_{pi+14}", (0.14, 0.04, 1.32), (px, 2.31, 0.66), m_fence, scol, bevel=0.008)
    for post_x in (-4.2, -2.1, 0.0, 2.1, 4.2):
        _box(f"Yard_FencePost_{post_x:.1f}", (0.14, 0.14, 1.46), (post_x, 2.35, 0.73), m_fence, scol, bevel=0.01)

    # Wooden park bench on left-back beside path (clear of ACTOR_A/B & PROP_HERO)
    _box("Yard_BenchSeat", (1.35, 0.44, 0.05), (-1.55, 1.48, 0.44), m_wood, scol, bevel=0.01)
    _box("Yard_BenchBack", (1.35, 0.05, 0.36), (-1.55, 1.68, 0.72), m_wood, scol, rot=(math.radians(-10.0), 0.0, 0.0), bevel=0.01)
    _box("Yard_BenchLegL", (0.07, 0.40, 0.44), (-2.10, 1.48, 0.22), m_iron, scol)
    _box("Yard_BenchLegR", (0.07, 0.40, 0.44), (-1.00, 1.48, 0.22), m_iron, scol)

    # Wooden sign post on right-back with dynamic custom_sign_text
    _box("Yard_SignPost", (0.12, 0.12, 2.15), (1.35, 1.55, 1.075), m_fence, scol, bevel=0.01)
    _box("Yard_SignCrossbar", (1.10, 0.08, 0.08), (1.35, 1.53, 1.98), m_fence, scol, bevel=0.008)
    import world_dressing
    sign_title, sign_sub = _sign_text_pair(th, custom_sign_text)
    world_dressing.build_wall_sign(
        sign_title, sign_sub, location=(1.35, 1.48, 1.82),
        bg=th["sign_bg"], accent=th["sign_accent"], width_m=1.08, height_m=0.46,
        collection=scol, name=f"Yard_SignPost_{theme_name}",
    )

    # Layer 1 & 3: Stylized 3D trees casting dappled shadows + outdoor Poly Haven props
    asset_bridge.import_gltf("island_tree", location=(-3.0, 3.3, 0.0), target_height_m=3.8, name_prefix="Yard_TreeL", collection=scol)
    asset_bridge.import_gltf("island_tree", location=(3.1, 3.1, 0.0), rotation=(0.0, 0.0, math.radians(55.0)), target_height_m=3.6, name_prefix="Yard_TreeR", collection=scol)
    asset_bridge.import_gltf("island_tree", location=(0.4, 5.2, 0.0), rotation=(0.0, 0.0, math.radians(120.0)), target_height_m=4.2, name_prefix="Yard_TreeBack", collection=scol)
    asset_bridge.import_gltf("street_lamp", location=(-2.35, -0.55, 0.0), target_height_m=3.4, name_prefix="Yard_Lamp", collection=scol)
    asset_bridge.import_gltf("wooden_crate", location=(1.75, 0.95, 0.0), rotation=(0.0, 0.0, math.radians(-22.0)), target_height_m=0.40, name_prefix="Yard_Crate", collection=scol)
    asset_bridge.import_gltf("rock_07", location=(-2.15, 1.95, 0.0), target_height_m=0.42, name_prefix="Yard_Rock", collection=scol)
    asset_bridge.import_gltf("grass_medium", location=(-1.35, 0.85, 0.0), target_height_m=0.35, name_prefix="Yard_GrassL", collection=scol)
    asset_bridge.import_gltf("grass_medium", location=(1.55, 1.85, 0.0), target_height_m=0.38, name_prefix="Yard_GrassR", collection=scol)

    anchors = _create_anchors({
        "KEY_LIGHT_ANCHOR": {"loc": (2.0, -2.3, 2.2)},
        "ACTOR_A": {"loc": (-0.42, -0.45, 0.025)},
        "ACTOR_B": {"loc": (0.68, 0.35, 0.025)},
        "ACTOR_C": {"loc": (-1.55, 0.35, 0.025)},
        "PROP_HERO": {"loc": (0.14, -0.05, 0.04)},
        "CAM_ESTABLISH": {"loc": (1.85, -2.55, 1.46), "target": (0.08, 0.12, 0.92), "lens": 27.0},
        "CAM_MEDIUM_2SHOT": {"loc": (1.65, -2.15, 1.38), "target": (0.08, 0.08, 0.96), "lens": 30.0},
        "CAM_CLOSEUP_A": {"loc": (-0.42, -2.25, 1.44), "target": (-0.42, -0.45, 1.32), "lens": 52.0},
        "CAM_CLOSEUP_B": {"loc": (0.68, -1.45, 1.46), "target": (0.68, 0.35, 1.32), "lens": 52.0},
        "CAM_MACRO": {"loc": (0.14, -1.05, 0.78), "target": (0.14, -0.05, 0.24), "lens": 60.0},
    }, acol)

    mood_info = apply_mood(sc, mood=mood, anchors=anchors)
    sc["set_name"] = "outdoor_yard"
    sc["set_theme"] = theme_name
    return {"set_name": "outdoor_yard", "theme": theme_name, "anchors": anchors, "mood": mood_info}


def build_cutaway_studio(mood: str = "dramatic_reveal", scene: Any = None, theme: Optional[str] = None, custom_sign_text: Optional[str] = None) -> Dict[str, Any]:
    """3-layer completely enclosed architectural explainer stage with plinth, lectern, brass ribs & ceiling wash."""
    sc = scene or _fresh_scene()
    scol = _col("Set_Geometry", sc)
    acol = _col("Set_Anchors", sc)
    theme_name, _th = _resolve_theme("cutaway_studio", theme)

    m_floor = asset_bridge.make_pbr_material("StudioFloor", "concrete_pavement", (0.14, 0.18, 0.34, 1), uv_scale=(0.5, 0.5, 0.5), roughness=0.46, tint=(0.14, 0.22, 0.48, 1.0), tint_fac=0.76)
    m_wall = asset_bridge.make_pbr_material("StudioBackdrop", "white_plaster", (0.10, 0.20, 0.52, 1), uv_scale=(0.4, 0.4, 0.4), roughness=0.74, tint=(0.10, 0.22, 0.56, 1.0), tint_fac=0.86)
    m_plinth = asset_bridge.make_pbr_material("StudioPlinth", "wood_table", (0.42, 0.18, 0.07, 1), uv_scale=(0.8, 0.8, 0.8), roughness=0.36, tint=(0.44, 0.18, 0.06, 1.0), tint_fac=0.68)
    m_brass = asset_bridge.make_pbr_material("StudioBrass", None, (0.85, 0.67, 0.28, 1), roughness=0.25, metallic=0.88)
    m_ring = _make_emissive("StudioCeilingHalo", (0.88, 0.92, 1.0), strength=2.2)

    _build_room_shell(
        "Studio", width=8.0, depth=7.2, height=4.2, back_y=2.35,
        wall_mat=m_wall, floor_mat=m_floor, ceiling_mat=m_wall, trim_mat=m_brass,
        window_cutout=None, col=scol,
    )
    _cyl("Studio_CeilingHalo", 0.85, 0.05, (0.0, 0.15, 4.16), m_ring, scol, verts=36)

    # Raised hero plinth + Prop lectern + Stanchions + Floor-to-ceiling brass ribs
    _cyl("Studio_StageDisc", 1.85, 0.08, (0.0, 0.25, 0.04), m_plinth, scol, verts=48)
    _box("Studio_Lectern", (0.68, 0.42, 0.92), (0.0, 0.12, 0.48), m_plinth, scol, bevel=0.015)
    _cyl("Studio_FgPillarL", 0.06, 4.2, (-1.95, -1.95, 2.1), m_brass, scol)
    _cyl("Studio_FgPillarR", 0.06, 4.2, (1.95, -1.95, 2.1), m_brass, scol)
    for rx in (-2.0, -1.2, -0.4, 0.4, 1.2, 2.0):
        _box(f"Studio_Rib_{rx:.1f}", (0.05, 0.08, 4.15), (rx, 2.20, 2.075), m_brass, scol)

    anchors = _create_anchors({
        "KEY_LIGHT_ANCHOR": {"loc": (1.6, -2.5, 2.2)},
        "ACTOR_A": {"loc": (-0.82, 0.22, 0.08)},
        "ACTOR_B": {"loc": (0.82, 0.22, 0.08)},
        "ACTOR_C": {"loc": (0.0, 0.65, 0.08)},
        "PROP_HERO": {"loc": (0.0, -0.08, 1.30)},
        "CAM_ESTABLISH": {"loc": (0.0, -3.50, 1.28), "target": (0.0, 0.20, 1.05), "lens": 40.0},
        "CAM_MEDIUM_2SHOT": {"loc": (0.0, -2.55, 1.18), "target": (0.0, 0.20, 1.08), "lens": 48.0},
        "CAM_CLOSEUP_A": {"loc": (-0.82, -1.55, 1.48), "target": (-0.82, 0.22, 1.44), "lens": 64.0},
        "CAM_CLOSEUP_B": {"loc": (0.82, -1.55, 1.48), "target": (0.82, 0.22, 1.44), "lens": 64.0},
        "CAM_MACRO": {"loc": (0.0, -1.55, 1.24), "target": (0.0, -0.08, 1.22), "lens": 40.0},
    }, acol)

    mood_info = apply_mood(sc, mood=mood, anchors=anchors)
    sc["set_name"] = "cutaway_studio"
    sc["set_theme"] = theme_name
    return {"set_name": "cutaway_studio", "theme": theme_name, "anchors": anchors, "mood": mood_info}


SET_BUILDERS = {
    "store_counter": build_store_counter,
    "office_desk": build_office_desk,
    "street_storefront": build_street_storefront,
    "outdoor_yard": build_outdoor_yard,
    "cutaway_studio": build_cutaway_studio,
}


def get_or_build_set(
    set_name: str,
    mood: str = "warm_day",
    theme: Optional[str] = None,
    use_cache: bool = True,
    rebuild: bool = False,
    custom_sign_text: Optional[str] = None,
) -> Dict[str, Any]:
    """Load pre-built set from v7_blender/sets/cache/<set>_<mood>_<theme>.blend or build & cache it."""
    import bpy
    import hashlib

    if set_name not in SET_BUILDERS:
        raise ValueError(f"Unknown set {set_name!r}; expected one of {tuple(SET_BUILDERS)}")

    theme_name, _ = _resolve_theme(set_name, theme)
    sign_clean = str(custom_sign_text or "").strip()
    sign_suffix = ("_" + hashlib.sha1(sign_clean.encode("utf-8")).hexdigest()[:6]) if sign_clean else ""
    cache_blend = os.path.join(CACHE_DIR, f"{set_name}_{mood}_{theme_name}{sign_suffix}.blend")
    if use_cache and not rebuild and os.path.isfile(cache_blend):
        bpy.ops.wm.open_mainfile(filepath=cache_blend)
        sc = bpy.context.scene
        anchors = {nm: bpy.data.objects.get(nm) for nm in ANCHOR_NAMES if bpy.data.objects.get(nm) is not None}
        mood_info = apply_mood(sc, mood=mood, anchors=anchors)
        return {"set_name": set_name, "theme": theme_name, "anchors": anchors, "mood": mood_info, "from_cache": cache_blend}

    res = SET_BUILDERS[set_name](mood=mood, theme=theme_name, custom_sign_text=sign_clean or None)
    if use_cache:
        os.makedirs(CACHE_DIR, exist_ok=True)
        try:
            bpy.ops.wm.save_as_mainfile(filepath=cache_blend, copy=True)
        except Exception as exc:
            print(f"[sets_core] cache save warning: {exc}", flush=True)
    res["from_cache"] = False
    return res
