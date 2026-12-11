# --- PocketRules auto-injected Blender path bootstrap ---
import sys
import sys as _sys
from pathlib import Path as _Path
_v7_root = _Path(__file__).resolve().parents[2]
for _p in (
    _v7_root,
    _v7_root / "core",
    _Path.home() / "AppData" / "Roaming" / "Python" / f"Python{_sys.version_info.major}{_sys.version_info.minor}" / "site-packages",
):
    if _p.exists() and str(_p) not in _sys.path:
        _sys.path.insert(0, str(_p))
# --- end bootstrap ---
import sys
import bpy
import math
import json
import wave
import argparse
from pathlib import Path
from mathutils import Vector
from PIL import Image, ImageDraw, ImageFont

from core.toonrig import Toon, paint_faces
from core import pocket_cast, toonparts, props_lib
from core.render_profile import apply_profile, should_skip_frame

# ==========================================
# 1. CUSTOM STORY COSTUMES & SPEC OVERRIDES
# ==========================================
_CUSTOM_SPECS = {}
_orig_spec_of = pocket_cast.spec_of

def _custom_spec_of(role):
    if isinstance(role, dict):
        return role
    return _CUSTOM_SPECS.get(role, _orig_spec_of(role))

pocket_cast.spec_of = _custom_spec_of
toonparts.spec_of = _custom_spec_of

# Ronald (lead): Work jacket, cap, walrus moustache, modest working-class color palette
_CUSTOM_SPECS["senior_founder"] = pocket_cast._make_spec(
    prop="senior",
    outfit="work_jacket",
    hair_style="short_part",
    hair="#888888",
    shirt="#5a6b52",
    coat="#6b5842",
    plaid="#3a4a35",
    moustache="walrus",
    hat="cap",
    hat_col="#4a4238",
    seed=11
)

# Rival: Casual woman, cardigan, neat hair
_CUSTOM_SPECS["woman_casual"] = pocket_cast._make_spec(
    prop="woman",
    outfit="cardigan",
    hair_style="bob",
    hair="#332211",
    shirt="#a26b6b",
    coat="#8b4a4a",
    seed=22
)

# ==========================================
# 2. PIL TEXTURED CARDS & CHARTS GENERATOR
# ==========================================
def make_text_card(cards_dir: Path, filename: str, title: str, subtitle: str, bg_color="#1a1a24", text_color="#ffffff", accent_color="#3498db") -> str:
    img_path = cards_dir / filename
    img = Image.new("RGB", (1024, 1024), color=bg_color)
    draw = ImageDraw.Draw(img)
    
    # Try loading Arial Black / Bold, fallback to default
    try:
        font_title = ImageFont.truetype("C:/Windows/Fonts/arialbd.ttf", 64)
        font_sub = ImageFont.truetype("C:/Windows/Fonts/arial.ttf", 42)
    except:
        font_title = ImageFont.load_default()
        font_sub = ImageFont.load_default()

    # Decorative frame / header bar
    draw.rectangle([60, 60, 964, 964], outline=accent_color, width=8)
    draw.rectangle([60, 60, 964, 180], fill=accent_color)
    
    draw.text((100, 95), title.upper(), fill="#ffffff", font=font_title)
    
    # Multi-line subtitle wrapping
    y = 260
    for line in subtitle.split("\n"):
        draw.text((100, y), line, fill=text_color, font=font_sub)
        y += 70

    img.save(str(img_path))
    return str(img_path)

def make_chart_card(cards_dir: Path, filename: str, title: str, lines: list, total: str, accent_color="#1b4d89") -> str:
    img_path = cards_dir / filename
    img = Image.new("RGB", (1024, 1024), color="#f5f6fa")
    draw = ImageDraw.Draw(img)
    
    try:
        font_title = ImageFont.truetype("C:/Windows/Fonts/arialbd.ttf", 56)
        font_row = ImageFont.truetype("C:/Windows/Fonts/arial.ttf", 44)
        font_total = ImageFont.truetype("C:/Windows/Fonts/arialbd.ttf", 68)
    except:
        font_title = ImageFont.load_default()
        font_row = ImageFont.load_default()
        font_total = ImageFont.load_default()

    # Header
    draw.rectangle([0, 0, 1024, 160], fill=accent_color)
    draw.text((60, 45), title.upper(), fill="#ffffff", font=font_title)

    # Rows
    y = 240
    for label, val in lines:
        draw.text((60, y), label, fill="#2c3e50", font=font_row)
        draw.text((700, y), val, fill=accent_color, font=font_row)
        draw.rectangle([60, y + 65, 964, y + 68], fill="#dcdde1")
        y += 110

    # Total Footer
    draw.rectangle([0, 800, 1024, 1024], fill="#2f3640")
    draw.text((60, 840), "FINAL ESTATE:", fill="#fbc531", font=font_row)
    draw.text((500, 830), total, fill="#4cd137", font=font_total)

    img.save(str(img_path))
    return str(img_path)

def apply_card_texture(obj, image_path: str):
    mat = bpy.data.materials.new(name=f"CardMat_{obj.name}")
    mat.use_nodes = True
    nodes = mat.node_tree.nodes
    links = mat.node_tree.links
    nodes.clear()

    # Principled BSDF & Output
    out_node = nodes.new(type="ShaderNodeOutputMaterial")
    bsdf = nodes.new(type="ShaderNodeBsdfPrincipled")
    bsdf.inputs['Roughness'].default_value = 0.4
    
    # Image Texture
    tex_node = nodes.new(type="ShaderNodeTexImage")
    tex_node.image = bpy.data.images.load(image_path)
    
    links.new(tex_node.outputs['Color'], bsdf.inputs['Base Color'])
    links.new(bsdf.outputs['BSDF'], out_node.inputs['Surface'])
    
    obj.data.materials.append(mat)

# ==========================================
# 3. SCENE & PROP BUILDERS
# ==========================================
def build_world(ep_dir: Path):
    cards_dir = ep_dir / "_cards"
    cards_dir.mkdir(exist_ok=True)

    # Generate Card Asset Textures
    pin_card = make_text_card(cards_dir, "pin_card.png", "READ REPAIRS", "Safety Pin & Chore Coat\nEst. 1950", bg_color="#2c3e50", accent_color="#e67e22")
    envelope_card = make_text_card(cards_dir, "envelope_card.png", "LEGAL TRUST", "Last Will & Testament\n$6,000,000 Bequest", bg_color="#1e272c", accent_color="#2980b9")
    chart_img = make_chart_card(cards_dir, "chart.png", "COMPOUND WEALTH", [
        ("Lifetime Wages", "$380,000"),
        ("Final Portfolio", "$8,000,000")
    ], "$8,000,000", accent_color="#1b4d89")

    # Materials (100% procedural solid_mat)
    m_ground = props_lib.solid_mat(name="ground_asphalt", color="#2f3542", rough=0.85, metal=0.0)
    m_wall = props_lib.solid_mat(name="wall_brick", color="#718093", rough=0.7, metal=0.0)
    m_wood = props_lib.solid_mat(name="wood_shelf", color="#a0522d", rough=0.6, metal=0.0)
    m_metal = props_lib.solid_mat(name="metal_pump", color="#353b48", rough=0.3, metal=0.8)

    # Environment Ground & Walls
    bpy.ops.mesh.primitive_plane_add(size=30.0, location=(0, 0, 0))
    ground = bpy.context.active_object
    ground.data.materials.append(m_ground)

    bpy.ops.mesh.primitive_cube_add(size=1.0, location=(0, 8, 4))
    wall = bpy.context.active_object
    wall.scale = (20.0, 1.0, 8.0)
    wall.data.materials.append(m_wall)

    # Storefront Counter / Desk
    bpy.ops.mesh.primitive_cube_add(size=1.0, location=(0.0, 2.5, 0.75))
    counter = bpy.context.active_object
    counter.scale = (2.2, 0.9, 1.5)
    counter.data.materials.append(m_wood)

    # Hero Props (Upright Planes mapped with PIL cards)
    props = {}
    
    # 1. prop_pin (Storefront sign/badge)
    bpy.ops.mesh.primitive_plane_add(size=1.0, location=(-0.45, 2.0, 1.6))
    p1 = bpy.context.active_object
    p1.scale = (0.5, 0.5, 0.5)
    p1.rotation_euler = (math.pi / 2, 0, 0)
    apply_card_texture(p1, pin_card)
    props["prop_pin"] = p1

    # 2. prop_can / cash stack box
    bpy.ops.mesh.primitive_cube_add(size=1.0, location=(0.4, 2.3, 1.6))
    p2 = bpy.context.active_object
    p2.scale = (0.3, 0.3, 0.3)
    p2.data.materials.append(m_metal)
    props["prop_can"] = p2

    # 3. prop_envelope (Legal trust)
    bpy.ops.mesh.primitive_plane_add(size=1.0, location=(0.0, 2.4, 1.55))
    p3 = bpy.context.active_object
    p3.scale = (0.6, 0.6, 0.6)
    p3.rotation_euler = (math.pi / 2, 0, 0)
    apply_card_texture(p3, envelope_card)
    props["prop_envelope"] = p3

    # 4. proof_chart (Comparison board)
    bpy.ops.mesh.primitive_plane_add(size=1.0, location=(0.0, 3.5, 2.2))
    p4 = bpy.context.active_object
    p4.scale = (1.8, 1.8, 1.8)
    p4.rotation_euler = (math.pi / 2, 0, 0)
    apply_card_texture(p4, chart_img)
    props["proof_chart"] = p4

    return props

# ==========================================
# 4. CAMERA & PROP ANIMATION PER FRAME
# ==========================================
def set_camera_and_props_for_frame(f: int, cam_obj, props: dict):
    # Dynamic camera cuts synced to narrative beats and word spans
    if f < 120:
        # Establish storefront / Ronald pinning coat
        cam_obj.location = Vector((0.0, -4.5, 1.8))
        cam_obj.rotation_euler = (math.radians(82), 0, math.radians(0))
        cam_obj.data.lens = 45.0
    elif f < 340:
        # Close-up reaction / sweep
        cam_obj.location = Vector((0.6, -2.8, 1.5))
        cam_obj.rotation_euler = (math.radians(85), 0, math.radians(12))
        cam_obj.data.lens = 50.0
    elif f < 600:
        # Rival skepticism & legal trust envelope
        cam_obj.location = Vector((-0.5, -3.2, 1.7))
        cam_obj.rotation_euler = (math.radians(80), 0, math.radians(-15))
        cam_obj.data.lens = 40.0
    elif f < 1000:
        # Pivot: compound interest & blue chips
        cam_obj.location = Vector((0.0, -5.0, 2.0))
        cam_obj.rotation_euler = (math.radians(78), 0, math.radians(0))
        cam_obj.data.lens = 35.0
    else:
        # Proof chart & loop payoff
        cam_obj.location = Vector((0.0, -4.0, 1.9))
        cam_obj.rotation_euler = (math.radians(80), 0, math.radians(0))
        cam_obj.data.lens = 45.0

    # Prop visibility toggles for storytelling
    props["prop_pin"].hide_render = (f >= 340)
    props["prop_can"].hide_render = (f < 200 or f >= 500)
    props["prop_envelope"].hide_render = (f < 420 or f >= 800)
    props["proof_chart"].hide_render = (f < 1000)

    for k, p in props.items():
        p.hide_viewport = p.hide_render

# ==========================================
# 5. MAIN EXECUTION PIPELINE
# ==========================================
def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("episode_dir")
    parser.add_argument("--format", default="short")
    parser.add_argument("--backend", default="local_eevee_fast")
    parser.add_argument("--preview", action="store_true")
    parser.add_argument("--start-frame", type=int, default=1)
    parser.add_argument("--end-frame", type=int, default=1416)
    
    # Parse args strictly after '--'
    argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else sys.argv[1:]
    args = parser.parse_args(argv)

    ep_dir = Path(args.episode_dir).resolve()
    audio_path = ep_dir / "audio" / "vo_master.wav"
    
    # Compute exact total frames from audio duration via wave
    if audio_path.exists():
        with wave.open(str(audio_path), 'rb') as wf:
            frames_count = wf.getnframes()
            rate = wf.getframerate()
            duration_s = frames_count / float(rate)
            total_frames = math.ceil(duration_s * 24)
    else:
        total_frames = 1416

    print(f"🎬 Building Episode: {ep_dir.name} | Total Frames: {total_frames} | Format: {args.format}")

    # Blender Scene Initialization
    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene = bpy.context.scene
    scene.render.fps = 24
    scene.frame_start = 1
    scene.frame_end = total_frames

    # Apply Render Profile
    apply_profile(scene, fmt=args.format, backend=args.backend, quality="preview" if args.preview else "final")

    # Camera Setup
    cam_data = bpy.data.cameras.new("MainCam")
    cam_obj = bpy.data.objects.new("MainCamObj", cam_data)
    scene.collection.objects.link(cam_obj)
    scene.camera = cam_obj

    # Lighting Setup (Rick-style 3-point studio warmth)
    light_data = bpy.data.lights.new(name="KeyLight", type='SUN')
    light_data.energy = 3.5
    key_light = bpy.data.objects.new(name="KeyLightObj", object_data=light_data)
    key_light.location = (3.0, -4.0, 5.0)
    key_light.rotation_euler = (math.radians(45), math.radians(25), math.radians(35))
    scene.collection.objects.link(key_light)

    fill_data = bpy.data.lights.new(name="FillLight", type='POINT')
    fill_data.energy = 250.0
    fill_obj = bpy.data.objects.new(name="FillLightObj", object_data=fill_data)
    fill_obj.location = (-4.0, -3.0, 3.0)
    scene.collection.objects.link(fill_obj)

    # Build 3D World & Props
    props = build_world(ep_dir)

    # Create Toon Characters (with safe lambda root positioning)
    t_lead = Toon(
        name="lead",
        role="senior_founder",
        h=1.72,
        key=key_light,
        cam=cam_obj,
        seed=11,
        root=lambda f: (-0.35, 1.8, 0.0),
        parts_dir=str(ep_dir / "parts"),
    )

    t_rival = Toon(
        name="rival",
        role="woman_casual",
        h=1.68,
        key=key_light,
        cam=cam_obj,
        seed=22,
        root=lambda f: (0.55, 1.9, 0.0),
        parts_dir=str(ep_dir / "parts"),
    )

    toons = [t_lead, t_rival]

    # Load dialogue spans & word timing if available
    dialogue_spans = []
    spans_path = ep_dir / "audio" / "dialogue_spans.json"
    if spans_path.exists():
        with open(spans_path, "r") as sf:
            dialogue_spans = json.load(sf)

    words_json_path = ep_dir / "audio" / "words.json"

    # Setup lip-sync for speaking characters
    if words_json_path.exists() and audio_path.exists():
        t_lead.speak(dialogue_spans, 0.0, str(words_json_path), audio_path=str(audio_path), fps=24, gain=1.0, nf=total_frames)

    # Keyframe Rick-style snappy poses & holds
    # Frame 1: Initial neutral / task pose
    t_lead.key(1, lean=0.0, squash=1.0, hop=0.0, dx=0.0, turn=0.0, tilt=0.0)
    t_rival.key(1, lean=0.0, squash=1.0, hop=0.0, dx=0.0, turn=0.0, tilt=0.0)

    # Snap pose adjustments across timeline
    t_lead.key(350, lean=0.05, squash=0.95, hop=0.0, dx=0.0, turn=5.0, tilt=2.0)
    t_rival.key(350, lean=-0.05, squash=1.0, hop=0.0, dx=0.0, turn=-5.0, tilt=-2.0)

    t_lead.key(700, lean=-0.05, squash=1.05, hop=0.0, dx=0.0, turn=-3.0, tilt=0.0)
    t_rival.key(700, lean=0.0, squash=1.0, hop=0.0, dx=0.0, turn=0.0, tilt=0.0)

    t_lead.key(1100, lean=0.0, squash=1.0, hop=0.0, dx=0.0, turn=0.0, tilt=0.0)

    # Seamless loop closing frame pose echo
    t_lead.key(total_frames, lean=0.0, squash=1.0, hop=0.0, dx=0.0, turn=0.0, tilt=0.0)
    t_rival.key(total_frames, lean=0.0, squash=1.0, hop=0.0, dx=0.0, turn=0.0, tilt=0.0)

    # Solve rigs & bake faces
    frames_to_render = list(range(1, total_frames + 1))
    for t in toons:
        t.solve(frames_to_render)
    
    face_map = paint_faces(toons, frames_to_render, faces_dir=str(ep_dir / "faces"))

    # Determine render frame targets
    if args.preview:
        step = max(1, total_frames // 12)
        render_frames = list(range(1, total_frames + 1, step))
        if total_frames not in render_frames:
            render_frames.append(total_frames)
        out_dir = ep_dir / "preview_frames"
    else:
        render_frames = list(range(args.start_frame, args.end_frame + 1))
        out_dir = ep_dir / "frames"

    out_dir.mkdir(parents=True, exist_ok=True)

    print(f"🚀 Rendering {len(render_frames)} frames to {out_dir}")

    # PER-FRAME RENDER LOOP (Blender 5.3 Safe - Zero action.fcurves)
    for f in render_frames:
        out_png = out_dir / f"frame_{f:04d}.png"
        if not args.preview and should_skip_frame(str(out_png)):
            continue

        scene.frame_set(f)
        
        # Set pure Python camera framing and prop visibility
        set_camera_and_props_for_frame(f, cam_obj, props)
        
        bpy.context.view_layer.update()  # CRITICAL: update matrix_world before posing toons

        for t in toons:
            t.pose(f, face_png=face_map.get((t.name, f)))

        bpy.context.view_layer.update()

        scene.render.filepath = str(out_png)
        bpy.ops.render.render(write_still=True)

    print("✨ Episode build completed successfully!")

if __name__ == "__main__":
    main()
