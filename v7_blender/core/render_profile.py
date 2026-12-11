"""Dual-format & dual-backend render profiles for PocketRules v7_blender."""
from __future__ import annotations

import os
from typing import Any, Dict, Tuple

FORMAT_SPECS: Dict[str, Tuple[int, int, int]] = {
    "short": (1080, 1920, 24),
    "long": (1920, 1080, 24),
}

EEVEE_SAMPLES = {"preview": 4, "final": 8}
EEVEE_FAST_SAMPLES = {"preview": 4, "final": 4}
CYCLES_SAMPLES = {"preview": 16, "final": 48}
DEFAULT_MIN_SKIP_BYTES = 20480  # > 20 KB


def _enum_ids(rna_prop: Any) -> Tuple[str, ...]:
    """Return valid enum identifiers for a Blender RNA EnumProperty, if inspectable."""
    try:
        return tuple(item.identifier for item in rna_prop.enum_items)
    except Exception:
        return ()


def _pick_eevee_engine(scene: Any) -> str:
    """Resolve the active Blender build's EEVEE engine ID (4.2+ vs 5.x)."""
    engine_prop = scene.render.bl_rna.properties.get("engine")
    valid = _enum_ids(engine_prop) if engine_prop else ()
    for cand in ("BLENDER_EEVEE_NEXT", "BLENDER_EEVEE"):
        if not valid or cand in valid:
            return cand
    return "BLENDER_EEVEE"


def _set_color_management(scene: Any) -> Tuple[str, str]:
    """Apply consistent AgX Medium High Contrast (or fallback) view settings for crisp #fdf9f6 whites & rich colors."""
    vs = scene.view_settings
    chosen = None
    # Blender 5.3 OCIO view_transform/look bl_rna enum_items statically return ('NONE',), so assign directly
    for cand in ("AgX", "Standard"):
        try:
            vs.view_transform = cand
            chosen = str(getattr(vs, "view_transform", cand)) or cand
            break
        except Exception:
            continue
    look_chosen = "None"
    if chosen == "AgX":
        for look_cand in (
            "AgX - Medium High Contrast",
            "AgX - High Contrast",
            "AgX - Medium Contrast",
            "AgX - Base Contrast",
            "None",
        ):
            try:
                vs.look = look_cand
                look_chosen = str(getattr(vs, "look", look_cand))
                break
            except Exception:
                continue
    vs.exposure = 0.16
    vs.gamma = 1.0
    return (chosen or str(getattr(vs, "view_transform", ""))), look_chosen


def _setup_rick_compositor(scene: Any) -> bool:
    """Build lightweight Blender 5.3 compositor grade: HSV vibrancy, cool-plum/warm-gold balance, radial vignette."""
    try:
        import bpy
    except Exception:
        return False
    if not hasattr(scene, "compositing_node_group"):
        return False

    try:
        scene.use_nodes = True
        for vl in scene.view_layers:
            if hasattr(vl, "use_pass_mist"):
                vl.use_pass_mist = True
    except Exception:
        pass

    ng = bpy.data.node_groups.get("V7_RickCompositor")
    if ng is not None:
        bpy.data.node_groups.remove(ng)
    ng = bpy.data.node_groups.new("V7_RickCompositor", "CompositorNodeTree")
    ng.interface.new_socket("Image", in_out="OUTPUT", socket_type="NodeSocketColor")
    scene.compositing_node_group = ng

    N = ng.nodes
    L = ng.links.new

    rl = N.new("CompositorNodeRLayers")

    # Subtle background depth haze from Mist pass (0 on foreground actors/props <3.6m)
    mist_fac = N.new("ShaderNodeMath")
    mist_fac.operation = "MULTIPLY"
    mist_fac.inputs[1].default_value = 0.14
    haze_mix = N.new("ShaderNodeMix")
    haze_mix.data_type = "RGBA"
    haze_mix.inputs[7].default_value = (0.14, 0.12, 0.18, 1.0)

    hsv = N.new("CompositorNodeHueSat")
    hsv.inputs["Hue"].default_value = 0.5
    hsv.inputs["Saturation"].default_value = 1.16
    hsv.inputs["Value"].default_value = 1.04
    hsv.inputs["Factor"].default_value = 1.0

    cb = N.new("CompositorNodeColorBalance")
    # Blender 5.3 uses socket input 'Type' (default 'Lift/Gamma/Gain') + indexed RGBA sockets (4=Lift, 6=Gamma, 8=Gain)
    if "Type" in cb.inputs:
        try:
            cb.inputs["Type"].default_value = "Lift/Gamma/Gain"
        except Exception:
            pass
    cb.inputs[4].default_value = (0.99, 0.97, 1.02, 1.0)   # Lift: subtle cool-plum shadows
    cb.inputs[6].default_value = (1.02, 1.01, 0.99, 1.0)   # Gamma
    cb.inputs[8].default_value = (1.03, 1.01, 0.97, 1.0)   # Gain: warm golden highlights

    # Soft radial vignette (center=1.0, corners~0.68 dark plum)
    em = N.new("CompositorNodeEllipseMask")
    em.inputs["Position"].default_value = (0.5, 0.5)
    em.inputs["Size"].default_value = (0.88, 0.92)
    bl = N.new("CompositorNodeBlur")
    bl.inputs["Size"].default_value = (220.0, 220.0)

    vig_ramp = N.new("ShaderNodeMix")
    vig_ramp.data_type = "RGBA"
    vig_ramp.inputs[6].default_value = (0.68, 0.64, 0.72, 1.0)  # corner tint
    vig_ramp.inputs[7].default_value = (1.00, 1.00, 1.00, 1.0)  # center clear

    vig_mul = N.new("ShaderNodeMix")
    vig_mul.data_type = "RGBA"
    vig_mul.blend_type = "MULTIPLY"
    vig_mul.inputs[0].default_value = 1.0

    # Gentle high-threshold FOG_GLOW bloom for bulbs/rims/props without washing out #fdf9f6 faces
    glare = N.new("CompositorNodeGlare")
    glare.name = "V7_FogGlow"
    glare.inputs["Type"].default_value = "Fog Glow"
    glare.inputs["Quality"].default_value = "Medium"
    glare.inputs["Threshold"].default_value = 1.1
    glare.inputs["Strength"].default_value = 0.10
    glare.inputs["Size"].default_value = 0.65

    out = N.new("NodeGroupOutput")

    if "Mist" in rl.outputs:
        L(rl.outputs["Mist"], mist_fac.inputs[0])
        L(mist_fac.outputs["Value"], haze_mix.inputs[0])
        L(rl.outputs["Image"], haze_mix.inputs[6])
        L(haze_mix.outputs[2], hsv.inputs["Image"])
    else:
        L(rl.outputs["Image"], hsv.inputs["Image"])
    L(hsv.outputs["Image"], cb.inputs["Image"])
    L(em.outputs["Mask"], bl.inputs["Image"])
    L(bl.outputs["Image"], vig_ramp.inputs[0])
    L(cb.outputs["Image"], vig_mul.inputs[6])
    L(vig_ramp.outputs[2], vig_mul.inputs[7])
    L(vig_mul.outputs[2], glare.inputs["Image"])
    L(glare.outputs["Image"], out.inputs[0])
    return True


def _configure_cycles_device(scene: Any, prefs: Any) -> str:
    """Auto-detect Cycles GPU backend (OPTIX -> CUDA -> HIP -> ONEAPI -> CPU fallback)."""
    cprefs = prefs.addons["cycles"].preferences
    chosen_type = "CPU"
    for backend_type in ("OPTIX", "CUDA", "HIP", "ONEAPI"):
        try:
            cprefs.compute_device_type = backend_type
            cprefs.get_devices()
            devs = [d for d in cprefs.devices if d.type == backend_type]
            if devs:
                for d in cprefs.devices:
                    d.use = (d.type == backend_type)
                chosen_type = backend_type
                break
        except Exception:
            continue
    if chosen_type == "CPU":
        try:
            cprefs.compute_device_type = "NONE"
            cprefs.get_devices()
        except Exception:
            pass
    scene.cycles.device = "CPU" if chosen_type == "CPU" else "GPU"
    return chosen_type


def apply_profile(
    scene: Any,
    fmt: str = "short",
    backend: str = "local_eevee",
    quality: str = "final",
    prefs: Any = None,
) -> Dict[str, Any]:
    """Configure resolution, FPS, render engine, samples, and color management."""
    if fmt not in FORMAT_SPECS:
        raise ValueError(f"Unknown format {fmt!r}; expected one of {tuple(FORMAT_SPECS)}")
    if backend not in ("local_eevee", "local_eevee_fast", "cloud_cycles"):
        raise ValueError(f"Unknown backend {backend!r}; expected 'local_eevee', 'local_eevee_fast', or 'cloud_cycles'")
    if quality not in ("preview", "final"):
        raise ValueError(f"Unknown quality {quality!r}; expected 'preview' or 'final'")

    w, h, fps = FORMAT_SPECS[fmt]
    r = scene.render
    r.resolution_x = w
    r.resolution_y = h
    r.resolution_percentage = 100
    r.fps = fps
    r.fps_base = 1.0
    r.use_persistent_data = True  # Keep shaders/BVH/textures hot across multi-frame sequences (+15-30% speedup)

    # PNG RGBA output for clean compositing and frame caching
    r.image_settings.file_format = "PNG"
    r.image_settings.color_mode = "RGBA"
    r.image_settings.color_depth = "8"

    view_transform, view_look = _set_color_management(scene)
    compositor_ok = _setup_rick_compositor(scene)
    info: Dict[str, Any] = {
        "fmt": fmt,
        "width": w,
        "height": h,
        "fps": fps,
        "backend": backend,
        "quality": quality,
        "persistent_data": True,
        "view_transform": view_transform,
        "look": view_look,
        "compositor": compositor_ok,
    }

    if backend in ("local_eevee", "local_eevee_fast"):
        engine_id = _pick_eevee_engine(scene)
        r.engine = engine_id
        r.use_persistent_data = True
        samples = EEVEE_FAST_SAMPLES[quality] if backend == "local_eevee_fast" else EEVEE_SAMPLES[quality]
        ee = scene.eevee
        ee.taa_render_samples = samples
        if hasattr(ee, "use_raytracing"):
            ee.use_raytracing = False
        if hasattr(ee, "use_shadows"):
            ee.use_shadows = True
        info.update({"engine": engine_id, "samples": samples, "device": "LOCAL_GPU"})
    else:
        r.engine = "CYCLES"
        r.use_persistent_data = True
        samples = CYCLES_SAMPLES[quality]
        cy = scene.cycles
        cy.samples = samples
        cy.use_denoising = True
        if hasattr(cy, "denoiser"):
            cy.denoiser = "OPENIMAGEDENOISE"
        if prefs is None:
            import bpy
            prefs = bpy.context.preferences
        device = _configure_cycles_device(scene, prefs)
        info.update({"engine": "CYCLES", "samples": samples, "device": device})

    return info


def should_skip_frame(path: str, min_bytes: int = DEFAULT_MIN_SKIP_BYTES) -> bool:
    """Return True if rendered frame PNG already exists and exceeds min_bytes (> 20 KB)."""
    try:
        return os.path.isfile(path) and os.path.getsize(path) > min_bytes
    except OSError:
        return False
