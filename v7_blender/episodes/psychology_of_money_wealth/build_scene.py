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
import argparse
import bisect
import json
import math
import sys
import wave
from pathlib import Path

import bpy
from mathutils import Vector
from PIL import Image, ImageDraw, ImageFont

from core import pocket_cast, toonparts, props_lib
from core.render_profile import apply_profile, should_skip_frame
from core.toonrig import Toon, paint_faces

FPS = 24

# ==========================================
# 1. CUSTOM STORY COSTUMES (Ronald / Neighbor / Fuscone / Jesse)
# ==========================================
_CUSTOM_SPECS = {}
_orig_spec_of = pocket_cast.spec_of


def _custom_spec_of(role):
    if isinstance(role, dict):
        return role
    return _CUSTOM_SPECS.get(role, _orig_spec_of(role))


pocket_cast.spec_of = _custom_spec_of
toonparts.spec_of = _custom_spec_of

_CUSTOM_SPECS["ronald_janitor"] = pocket_cast._make_spec(
    prop="man", outfit="work_jacket", hair_style="short_part", hair="#9a958c",
    shirt="#5a6b52", coat="#6b5842", plaid="#3a4a35", moustache="walrus",
    hat="cap", hat_col="#4a4238", seed=11,
)
_CUSTOM_SPECS["neighbor_woman"] = pocket_cast._make_spec(
    prop="woman", outfit="cardigan", hair_style="bob", hair="#332211",
    shirt="#a26b6b", coat="#8b4a4a", seed=22,
)
_CUSTOM_SPECS["fuscone_exec"] = pocket_cast._make_spec(
    prop="man", outfit="suit", hair_style="slick_exec", hair="#1f181c",
    coat="#22366b", shirt="#fdf9f6", tie="#d98b26", seed=33,
)
_CUSTOM_SPECS["jesse_machinist"] = pocket_cast._make_spec(
    prop="man", outfit="work_jacket", hair_style="short_part", hair="#4b2e1b",
    shirt="#d8cfc0", coat="#2d4c7a", hat="cap", hat_col="#7a3b2e", seed=44,
)

# ==========================================
# 2. PIL CHARTS / SIGNS (real numbers straight from the script)
# ==========================================


def _font(size, bold=True):
    path = "C:/Windows/Fonts/arialbd.ttf" if bold else "C:/Windows/Fonts/arial.ttf"
    try:
        return ImageFont.truetype(path, size)
    except Exception:
        return ImageFont.load_default()


def make_chart(cards_dir, filename, title, rows, total, accent="#1b4d89", total_label="TOTAL:"):
    img_path = cards_dir / filename
    img = Image.new("RGB", (1280, 720), color="#f5f6fa")
    draw = ImageDraw.Draw(img)
    draw.rectangle([0, 0, 1280, 138], fill=accent)
    draw.text((48, 36), title.upper()[:42], fill="#ffffff", font=_font(60))
    y = 176
    for label, val in rows:
        draw.text((48, y), str(label), fill="#2c3e50", font=_font(50))
        draw.text((760, y), str(val), fill=accent, font=_font(50))
        draw.rectangle([48, y + 68, 1232, y + 71], fill="#dcdde1")
        y += 92
    draw.rectangle([0, 596, 1280, 720], fill="#23232e")
    draw.text((48, 628), total_label, fill="#fbc531", font=_font(52))
    draw.text((560, 618), str(total), fill="#4cd137", font=_font(66))
    img.save(str(img_path))
    return str(img_path)


def make_sign(cards_dir, filename, title, lines, bg="#20303c", accent="#e67e22"):
    img_path = cards_dir / filename
    img = Image.new("RGB", (1280, 512), color=bg)
    draw = ImageDraw.Draw(img)
    draw.rectangle([36, 36, 1244, 476], outline=accent, width=10)
    draw.rectangle([36, 36, 1244, 150], fill=accent)
    draw.text((64, 62), title.upper()[:36], fill="#ffffff", font=_font(62))
    y = 196
    for line in lines:
        draw.text((64, y), str(line), fill="#ffffff", font=_font(54))
        y += 84
    img.save(str(img_path))
    return str(img_path)


def apply_card_texture(obj, image_path, mat_name):
    mat = bpy.data.materials.new(name=mat_name)
    mat.use_nodes = True
    nodes = mat.node_tree.nodes
    links = mat.node_tree.links
    nodes.clear()
    out_node = nodes.new(type="ShaderNodeOutputMaterial")
    bsdf = nodes.new(type="ShaderNodeBsdfPrincipled")
    bsdf.inputs["Roughness"].default_value = 0.38
    tex_node = nodes.new(type="ShaderNodeTexImage")
    tex_node.image = bpy.data.images.load(image_path)
    links.new(tex_node.outputs["Color"], bsdf.inputs["Base Color"])
    links.new(bsdf.outputs["BSDF"], out_node.inputs["Surface"])
    obj.data.materials.append(mat)
    return tex_node


# ==========================================
# 3. WORLD (100% procedural solid_mat, primitive geometry only)
# ==========================================


def box(name, loc, dims, mat):
    bpy.ops.mesh.primitive_cube_add(size=1.0, location=loc)
    obj = bpy.context.active_object
    obj.name = name
    obj.scale = dims
    if mat is not None:
        obj.data.materials.append(mat)
    return obj


def cyl(name, loc, radius, depth, mat, rot=(0.0, 0.0, 0.0)):
    bpy.ops.mesh.primitive_cylinder_add(radius=radius, depth=depth, location=loc)
    obj = bpy.context.active_object
    obj.name = name
    obj.rotation_euler = rot
    if mat is not None:
        obj.data.materials.append(mat)
    return obj


def build_world(ep_dir):
    cards_dir = ep_dir / "_cards"
    cards_dir.mkdir(parents=True, exist_ok=True)

    boards = {
        "janitor": make_chart(cards_dir, "chart_janitor.png", "THE JANITOR",
                              [("Wage", "Minimum"), ("Left Behind", "$8,000,000")],
                              "$8,000,000", accent="#8c5a1d", total_label="ESTATE:"),
        "dividend": make_chart(cards_dir, "chart_dividend.png", "BLUE CHIP DIVIDENDS",
                               [("Stocks", "Blue Chip"), ("Checks", "Monthly")],
                               "DECADES", accent="#1e6b4a", total_label="TIME:"),
        "inheritance": make_chart(cards_dir, "chart_inheritance.png", "INHERITANCE MYTH",
                                  [("Assumed", "Trust Fund"), ("Actual", "Frugal Savings")],
                                  "$0 INHERITED", accent="#6b2d4a", total_label="INHERITED:"),
        "fuscone": make_chart(cards_dir, "chart_fuscone.png", "FUSCONE - MERRILL LYNCH",
                              [("Mansion", "11,000 sq ft"), ("Lifestyle", "$90,000/mo")],
                              "FORECLOSED", accent="#8c2f26", total_label="2008:"),
        "jesse": make_chart(cards_dir, "chart_jesse.png", "JESSE - 1956 MACHINIST",
                            [("Wage", "$3.00/hr"), ("Retired With", "$2,000,000")],
                            "$2,000,000", accent="#2d4c7a", total_label="RETIRED:"),
        "lottery": make_chart(cards_dir, "chart_lottery.png", "LOTTERY WINNER",
                              [("Received", "$1,000,000"), ("Bankrupt", "Within 5 Years")],
                              "$0 LEFT", accent="#7b2436", total_label="AFTER 5Y:"),
        "staying": make_chart(cards_dir, "chart_staying.png", "STAYING RICH",
                              [("Getting", "Risk + Optimism"), ("Staying", "Frugal + Patient")],
                              "KEEP IT", accent="#384868", total_label="RULE:"),
        "pivot": make_chart(cards_dir, "chart_pivot.png", "THE PIVOT - YOU SEE,",
                            [("Spent", "$0"), ("Unspent", "Freedom")],
                            "FREEDOM", accent="#1b4d89", total_label="WEALTH:"),
        "compound": make_chart(cards_dir, "chart_compound.png", "COMPOUND CURVE",
                               [("Year 1", "$3,600"), ("Year 40", "$600,000")],
                               "$600,000", accent="#1e6b4a", total_label="$10/DAY AT 8%:"),
        "buffett": make_chart(cards_dir, "chart_buffett.png", "BUFFETT'S SECRET",
                              [("Fortune After 50", "99%"), ("Rule", "Do Not Go Broke")],
                              "SURVIVE", accent="#8c5a1d", total_label="KEY:"),
    }
    gas_sign = make_sign(cards_dir, "sign_gas.png", "READ'S GARAGE",
                         ["Vermont Gas Station", "$8,000,000 Left Behind"])
    book_card = make_sign(cards_dir, "sign_book.png", "THE PSYCHOLOGY OF MONEY",
                          ["Morgan Housel", "Pocket Rule: Keep It"],
                          bg="#23232e", accent="#1b4d89")

    m_ground = props_lib.solid_mat(name="ground_warm", color="#4a4038", rough=0.9, metal=0.0, bumpn=0.2, bscale=30.0)
    m_wall = props_lib.solid_mat(name="wall_brickwarm", color="#8a5f47", rough=0.75, metal=0.0, bumpn=0.25, bscale=25.0)
    m_wood = props_lib.solid_mat(name="wood_counter", color="#7a4a2a", rough=0.65, metal=0.0, bumpn=0.2, bscale=20.0)
    m_desk = props_lib.solid_mat(name="wood_deskdark", color="#6b4a2f", rough=0.6, metal=0.0, bumpn=0.2, bscale=20.0)
    m_metal = props_lib.solid_mat(name="metal_dark", color="#353b48", rough=0.35, metal=0.8)
    m_red = props_lib.solid_mat(name="pump_red", color="#9c2b23", rough=0.4, metal=0.3)
    m_cash = props_lib.solid_mat(name="cash_green", color="#3d7a44", rough=0.7, metal=0.0)
    m_gold = props_lib.solid_mat(name="coin_gold", color="#d9a441", rough=0.3, metal=0.65)
    m_house = props_lib.solid_mat(name="house_tan", color="#9c7b57", rough=0.8, metal=0.0, bumpn=0.2, bscale=25.0)
    m_roof = props_lib.solid_mat(name="roof_rust", color="#5d3a34", rough=0.85, metal=0.0)
    m_car = props_lib.solid_mat(name="car_rustred", color="#7b2436", rough=0.4, metal=0.3)
    m_tire = props_lib.solid_mat(name="tire_dark", color="#26232e", rough=0.9, metal=0.0)
    m_paper = props_lib.solid_mat(name="paper_cream", color="#e8e2d4", rough=0.85, metal=0.0)
    m_shelf = props_lib.solid_mat(name="shelf_steel", color="#4a4238", rough=0.5, metal=0.5)
    shelf_cols = ["#a0522d", "#237a78", "#d9a441", "#718093", "#8b4a4a", "#3d7a44"]
    shelf_mats = [props_lib.solid_mat(name=f"shelf_box_{i}", color=c, rough=0.7, metal=0.0) for i, c in enumerate(shelf_cols)]

    bpy.ops.mesh.primitive_plane_add(size=30.0, location=(0, 0, 0))
    ground = bpy.context.active_object
    ground.name = "ground"
    ground.data.materials.append(m_ground)

    box("back_wall", (0, 3.4, 2.25), (17.0, 0.6, 4.5), m_wall)
    box("left_wall", (-4.6, 1.4, 2.0), (0.5, 4.4, 4.0), m_wall)

    # Hero board (swappable chart texture, one big readable board on the back wall)
    bpy.ops.mesh.primitive_plane_add(size=1.0, location=(0, 3.05, 2.45))
    board = bpy.context.active_object
    board.name = "hero_board"
    board.scale = (3.4, 1.9, 1.0)
    board.rotation_euler = (math.pi / 2, 0, 0)
    board_tex = apply_card_texture(board, boards["janitor"], "HeroBoardMat")
    board_images = {k: bpy.data.images[k] if False else None for k in boards}
    board_images = {}
    for key, path in boards.items():
        img = board.data.materials[0].node_tree.nodes["Image Texture"].image if key == "janitor" else bpy.data.images.load(path)
        board_images[key] = img

    # Gas sign (static, left wall above counter)
    bpy.ops.mesh.primitive_plane_add(size=1.0, location=(-2.9, 3.05, 3.55))
    sign = bpy.context.active_object
    sign.name = "gas_sign"
    sign.scale = (2.0, 0.8, 1.0)
    sign.rotation_euler = (math.pi / 2, 0, 0)
    apply_card_texture(sign, gas_sign, "GasSignMat")

    # Counters / desk / bench
    box("counter_body", (-2.05, 1.9, 0.55), (2.5, 0.95, 1.1), m_wood)
    box("counter_top", (-2.05, 1.9, 1.13), (2.7, 1.1, 0.08), m_desk)
    box("desk_body", (0.1, 1.95, 0.5), (2.1, 0.95, 1.0), m_desk)
    box("desk_top", (0.1, 1.95, 1.03), (2.3, 1.1, 0.08), m_wood)
    box("bench_body", (2.35, 1.9, 0.45), (2.3, 0.85, 0.9), m_shelf)
    box("bench_top", (2.35, 1.9, 0.93), (2.5, 1.0, 0.08), m_metal)

    # Gas pump (left)
    cyl("gas_pump", (-3.45, 1.75, 0.6), 0.19, 1.2, m_red)
    box("gas_pump_top", (-3.45, 1.75, 1.32), (0.44, 0.4, 0.26), m_paper)
    cyl("gas_pump_globe", (-3.45, 1.75, 1.58), 0.13, 0.24, m_gold)

    # Safety pin hero prop on the counter (silver torus, oversized for readability)
    bpy.ops.mesh.primitive_torus_add(major_radius=0.1, minor_radius=0.018, location=(-2.85, 1.45, 1.24))
    pin = bpy.context.active_object
    pin.name = "safety_pin"
    pin.scale = (1.0, 1.5, 1.0)
    pin.rotation_euler = (math.radians(65), 0, math.radians(20))
    pin.data.materials.append(props_lib.solid_mat(name="pin_silver", color="#c8ccd4", rough=0.25, metal=0.9))

    # Cash stacks + gold coins on counter and desk
    for i, (cx, cy, cz) in enumerate([(-1.55, 1.8, 1.24), (0.55, 1.85, 1.14)]):
        for lvl in range(3):
            box(f"cash_{i}_{lvl}", (cx + (0.06 if lvl == 1 else 0.0), cy, cz + lvl * 0.09), (0.34, 0.18, 0.08), m_cash)
        cyl(f"coins_{i}", (cx + 0.32, cy + 0.15, cz + 0.03), 0.09, 0.05, m_gold)
        cyl(f"coins_{i}b", (cx + 0.32, cy + 0.15, cz + 0.09), 0.09, 0.05, m_gold)

    # Dividend checks (paper slips) on Ronald's counter
    for i in range(3):
        box(f"check_{i}", (-2.45 + i * 0.28, 1.62, 1.18 + i * 0.012), (0.24, 0.13, 0.015), m_paper)

    # Book prop standing on the center desk
    bpy.ops.mesh.primitive_plane_add(size=1.0, location=(0.85, 1.58, 1.38))
    book = bpy.context.active_object
    book.name = "book_card_prop"
    book.scale = (0.52, 0.4, 1.0)
    book.rotation_euler = (math.pi / 2, 0, 0)
    apply_card_texture(book, book_card, "BookCardMat")
    box("book_block", (0.85, 1.66, 1.36), (0.54, 0.07, 0.62), props_lib.solid_mat(name="book_cloth", color="#23232e", rough=0.6, metal=0.0))

    # Mansion behind Fuscone (center-right backdrop)
    box("mansion_body", (1.35, 2.7, 0.85), (2.1, 0.7, 1.7), m_house)
    roof = box("mansion_roof", (1.35, 2.7, 1.98), (2.3, 0.85, 0.85), m_roof)
    roof.rotation_euler = (0, 0, math.radians(45))
    roof.scale = (1.62, 0.62, 0.62)
    for i, wx in enumerate((0.75, 1.35, 1.95)):
        box(f"mansion_win_{i}", (wx, 2.33, 1.15), (0.32, 0.06, 0.45), m_gold)
    box("mansion_door", (1.35, 2.33, 0.45), (0.42, 0.06, 0.9), m_desk)

    # Jesse's rusty sedan (right background, side profile)
    box("sedan_body", (3.35, 2.3, 0.5), (1.9, 0.65, 0.45), m_car)
    box("sedan_cabin", (3.3, 2.3, 0.88), (0.95, 0.58, 0.38), m_car)
    for i, (wx, wy) in enumerate(((2.75, 1.95), (3.95, 1.95), (2.75, 2.65), (3.95, 2.65))):
        cyl(f"sedan_wheel_{i}", (wx, wy, 0.28), 0.28, 0.14, m_tire, rot=(math.pi / 2, 0, 0))

    # Shelf dressing on back wall (dense, deterministic)
    for sx, sz, rows in ((-3.9, 2.2, 3), (3.9, 2.0, 3)):
        for r in range(rows):
            box(f"shelf_{sx}_{r}", (sx, 2.95, sz + r * 0.42), (1.1, 0.28, 0.06), m_shelf)
            for c in range(4):
                box(f"shelfbox_{sx}_{r}_{c}", (sx - 0.4 + c * 0.27, 2.9, sz + r * 0.42 + 0.19), (0.2, 0.2, 0.32), shelf_mats[(r + c) % len(shelf_mats)])

    # Crates + barrels (foreground depth)
    box("crate_1", (-3.6, 0.8, 0.3), (0.6, 0.6, 0.6), m_wood)
    box("crate_2", (-3.55, 0.82, 0.88), (0.5, 0.5, 0.5), m_desk)
    cyl("barrel_1", (3.85, 1.1, 0.45), 0.3, 0.9, m_red)
    cyl("barrel_2", (4.35, 1.5, 0.4), 0.26, 0.8, m_metal)
    # Bench tools: small clipboard + wrench block
    box("clipboard", (2.0, 1.62, 1.12), (0.42, 0.3, 0.03), m_paper)
    box("toolbox", (2.75, 1.7, 1.08), (0.55, 0.28, 0.22), m_red)

    return {"board_images": board_images, "board_tex": board_tex["Image Texture"] if False else board_tex}


# ==========================================
# 4. SEGMENTS, CAMERA CUTS (pure Python per frame, zero fcurves)
# ==========================================

# preset: (location, target, lens_deg_mm)
PRESETS = {
    "gas_wide": ((-1.9, -4.4, 1.9), (-1.9, 1.2, 1.25), 42.0),
    "neighbor_cu": ((-1.5, -3.0, 1.72), (-1.15, 1.3, 1.45), 52.0),
    "ronald_desk": ((-2.2, -3.6, 1.8), (-2.3, 1.5, 1.2), 45.0),
    "board_macro": ((0.0, -1.7, 2.3), (0.0, 3.05, 2.4), 45.0),
    "fuscone_wide": ((0.1, -4.4, 1.9), (0.1, 1.2, 1.3), 42.0),
    "jesse_wide": ((2.3, -4.4, 1.9), (2.3, 1.2, 1.3), 42.0),
    "ronald_cu": ((-2.0, -3.0, 1.78), (-2.3, 1.2, 1.5), 52.0),
    "wide_all": ((0.0, -6.4, 2.2), (0.0, 1.2, 1.3), 38.0),
}

# (first_line, last_line, preset, board, visible_toon_names)
SEGMENTS = [
    (1, 2, "gas_wide", "janitor", ("ronald", "neighbor")),
    (3, 3, "neighbor_cu", "janitor", ("ronald", "neighbor")),
    (4, 4, "ronald_desk", "dividend", ("ronald",)),
    (5, 6, "board_macro", "dividend", ("ronald",)),
    (7, 9, "board_macro", "inheritance", ("ronald",)),
    (10, 15, "fuscone_wide", "fuscone", ("fuscone",)),
    (16, 20, "jesse_wide", "jesse", ("jesse",)),
    (21, 24, "board_macro", "lottery", ("fuscone",)),
    (25, 26, "wide_all", "staying", ("ronald", "fuscone", "jesse")),
    (27, 28, "board_macro", "compound", ("ronald",)),
    (29, 31, "ronald_desk", "compound", ("ronald",)),
    (32, 34, "ronald_cu", "pivot", ("ronald",)),
    (35, 40, "board_macro", "compound", ("ronald",)),
    (41, 43, "board_macro", "buffett", ("ronald",)),
    (44, 45, "wide_all", "pivot", ("ronald", "neighbor", "fuscone", "jesse")),
    (46, 46, "gas_wide", "janitor", ("ronald", "neighbor")),
]


def segment_for_line(n):
    for seg in SEGMENTS:
        if seg[0] <= n <= seg[1]:
            return seg
    return SEGMENTS[-1]


def toon_objects(t):
    objs = [t.o_body, t.o_head, t.o_face]
    if getattr(t, "o_tails", None) is not None:
        objs.append(t.o_tails)
    if getattr(t, "o_hat", None) is not None:
        objs.append(t.o_hat)
    objs.extend(t.limbs.values())
    objs.extend(t.hands.values())
    objs.extend(t.feet.values())
    return [o for o in objs if o is not None]


def set_camera_and_props_for_frame(f, cam_obj, ctx):
    t_sec = (f - 1) / FPS
    idx = bisect.bisect_right(ctx["line_starts"], t_sec) - 1
    idx = max(0, min(idx, len(ctx["line_starts"]) - 1))
    line_no = ctx["line_nos"][idx]
    seg = segment_for_line(line_no)
    preset_name, board_name, visible = seg[2], seg[3], seg[4]

    loc, target, lens = PRESETS[preset_name]
    # segment progress for a gentle Rick push-in (pure Python)
    seg_start_line, seg_end_line = seg[0], seg[1]
    t0 = ctx["line_time"].get(seg_start_line, 0.0)
    t1 = ctx["line_time"].get(seg_end_line + 1, ctx["duration_s"])
    prog = 0.0
    if t1 > t0:
        prog = max(0.0, min(1.0, (t_sec - t0) / (t1 - t0)))
    base = Vector(loc)
    tgt = Vector(target)
    cam_pos = base.lerp(tgt, 0.10 * prog)
    cam_obj.location = cam_pos
    direction = tgt - cam_pos
    cam_obj.rotation_euler = direction.to_track_quat("-Z", "Y").to_euler()
    cam_obj.data.lens = lens

    if ctx["board_tex"].image != ctx["board_images"].get(board_name):
        ctx["board_tex"].image = ctx["board_images"][board_name]

    for name, toon in ctx["toons_by_name"].items():
        hide = name not in visible
        for obj in toon_objects(toon):
            obj.hide_render = hide
            obj.hide_viewport = hide


# ==========================================
# 5. MAIN
# ==========================================


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("episode_dir")
    parser.add_argument("--format", default="long", choices=("short", "long"))
    parser.add_argument("--backend", default="cloud_cycles")
    parser.add_argument("--preview", action="store_true")
    parser.add_argument("--start-frame", type=int, default=1)
    parser.add_argument("--end-frame", type=int, default=None)
    argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else sys.argv[1:]
    args = parser.parse_args(argv)

    ep_dir = Path(args.episode_dir).resolve()
    audio_path = ep_dir / "audio" / "vo_master.wav"
    words_path = ep_dir / "audio" / "words.json"
    spans_path = ep_dir / "audio" / "dialogue_spans.json"

    if audio_path.exists():
        with wave.open(str(audio_path), "rb") as wf:
            duration_s = wf.getnframes() / float(wf.getframerate())
    else:
        duration_s = 278.3
    total_frames = math.ceil(duration_s * FPS)
    end_frame = args.end_frame if args.end_frame is not None else total_frames

    print(f"Building {ep_dir.name} | frames={total_frames} dur={duration_s:.2f}s fmt={args.format} backend={args.backend} preview={args.preview}", flush=True)

    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene = bpy.context.scene
    scene.render.fps = FPS
    scene.frame_start = 1
    scene.frame_end = total_frames
    apply_profile(scene, fmt=args.format, backend=args.backend,
                  quality="preview" if args.preview else "final")

    # Rick plum world (warm highlights, tinted shadows)
    world = bpy.data.worlds.new("RickPlumWorld")
    world.use_nodes = True
    bg = world.node_tree.nodes.get("Background")
    if bg is not None:
        bg.inputs[0].default_value = (0.10, 0.07, 0.11, 1.0)
        bg.inputs[1].default_value = 0.55
    scene.world = world

    cam_data = bpy.data.cameras.new("MainCam")
    cam_obj = bpy.data.objects.new("MainCamObj", cam_data)
    scene.collection.objects.link(cam_obj)
    scene.camera = cam_obj
    cam_obj.location = (-1.9, -4.4, 1.9)
    cam_obj.data.lens = 42.0

    # Rick 3-point lighting: warm SUN key + fill point + rim spot
    key_data = bpy.data.lights.new(name="KeyLight", type="SUN")
    key_data.energy = 3.4
    key_data.color = (1.0, 0.93, 0.82)
    key_light = bpy.data.objects.new(name="KeyLightObj", object_data=key_data)
    key_light.location = (3.0, -4.0, 5.0)
    key_light.rotation_euler = (math.radians(45), math.radians(25), math.radians(35))
    scene.collection.objects.link(key_light)

    fill_data = bpy.data.lights.new(name="FillLight", type="POINT")
    fill_data.energy = 220.0
    fill_data.color = (0.9, 0.85, 1.0)
    fill_obj = bpy.data.objects.new(name="FillLightObj", object_data=fill_data)
    fill_obj.location = (-4.0, -3.0, 3.0)
    scene.collection.objects.link(fill_obj)

    rim_data = bpy.data.lights.new(name="RimLight", type="SPOT")
    rim_data.energy = 420.0
    rim_data.spot_size = math.radians(55)
    rim_data.color = (1.0, 0.85, 0.65)
    rim_obj = bpy.data.objects.new(name="RimLightObj", object_data=rim_data)
    rim_obj.location = (0.0, 3.2, 4.2)
    rim_obj.rotation_euler = (Vector((0.0, 1.2, 1.2)) - rim_obj.location).to_track_quat("-Z", "Y").to_euler()
    scene.collection.objects.link(rim_obj)

    world_ctx = build_world(ep_dir)

    t_ronald = Toon(name="ronald", role="ronald_janitor", h=1.72, key=key_light, cam=cam_obj,
                    seed=11, root=lambda f: (-2.3, 1.2, 0.0), parts_dir=str(ep_dir / "parts"))
    t_neighbor = Toon(name="neighbor", role="neighbor_woman", h=1.66, key=key_light, cam=cam_obj,
                      seed=22, root=lambda f: (-1.15, 1.35, 0.0), parts_dir=str(ep_dir / "parts"))
    t_fuscone = Toon(name="fuscone", role="fuscone_exec", h=1.78, key=key_light, cam=cam_obj,
                     seed=33, root=lambda f: (0.1, 1.2, 0.0), parts_dir=str(ep_dir / "parts"))
    t_jesse = Toon(name="jesse", role="jesse_machinist", h=1.74, key=key_light, cam=cam_obj,
                   seed=44, root=lambda f: (2.3, 1.2, 0.0), parts_dir=str(ep_dir / "parts"))
    toons = [t_ronald, t_neighbor, t_fuscone, t_jesse]
    toons_by_name = {t.name: t for t in toons}

    # Word timings -> line spans (words.json keys: w/s/e/line_id)
    words = json.loads(words_path.read_text(encoding="utf-8")) if words_path.exists() else []
    line_time = {}
    for w in words:
        lid = str(w.get("line_id") or "")
        if lid.startswith("l"):
            try:
                n = int(lid[1:])
            except ValueError:
                continue
            if n not in line_time:
                line_time[n] = float(w.get("s", 0.0))
    if not line_time:
        for n in range(1, 47):
            line_time[n] = duration_s * (n - 1) / 46.0
    line_time[max(line_time) + 1] = duration_s
    line_starts = [line_time[n] for n in sorted(line_time) if n <= max(line_time) - 0 or True]
    # ordered line numbers present in words (exclude sentinel end key)
    line_nos_sorted = sorted(n for n in line_time if n <= 46)
    line_starts = [line_time[n] for n in line_nos_sorted]

    # Lip-sync: ONLY the neighbor (character_a) owns the single dialogue span.
    dialogue_spans = {}
    if spans_path.exists():
        dialogue_spans = json.loads(spans_path.read_text(encoding="utf-8"))
    neighbor_spans = dialogue_spans.get("character_a", []) if isinstance(dialogue_spans, dict) else dialogue_spans
    if words_path.exists() and audio_path.exists() and neighbor_spans:
        t_neighbor.speak(neighbor_spans, 0.0, str(words_path), audio_path=str(audio_path),
                         fps=FPS, gain=1.0, nf=total_frames)

    def frame_at_line(n):
        return max(1, min(total_frames, int(round(line_time.get(n, 0.0) * FPS)) + 1))

    def key_range(toon, f0, f1, expr, active=True):
        toon.key(f0, expr=expr, lean=0.0, squash=1.0, hop=0.0, turn=0.0, tilt=0.0)
        if not active:
            return
        f = f0
        i = 0
        while f < f1:
            sgn = 1.0 if i % 2 == 0 else -1.0
            toon.key(f, expr=expr, lean=0.05 * sgn, squash=0.97 if i % 2 else 1.03,
                     hop=0.03 if i % 3 == 0 else 0.0, turn=4.0 * sgn, tilt=2.0 * sgn,
                     dx=0.04 * sgn)
            f += 36
            i += 1
        toon.key(f1, expr=expr, lean=0.0, squash=1.0, hop=0.0, turn=0.0, tilt=0.0)

    # Expression + body keys per story segment (narrator never drives mouths)
    plan = [
        (t_ronald, 1, 2, "proud", True), (t_ronald, 4, 6, "smirk", True),
        (t_ronald, 7, 9, "worried", True), (t_ronald, 25, 26, "neutral", True),
        (t_ronald, 27, 31, "neutral", True), (t_ronald, 32, 34, "proud", True),
        (t_ronald, 35, 40, "happy", True), (t_ronald, 41, 43, "smirk", True),
        (t_ronald, 44, 46, "proud", True),
        (t_neighbor, 1, 2, "smirk", True), (t_neighbor, 3, 3, "smirk", True),
        (t_neighbor, 44, 45, "surprised", True),
        (t_fuscone, 10, 12, "smug", True), (t_fuscone, 13, 14, "worried", True),
        (t_fuscone, 15, 15, "sad", True), (t_fuscone, 21, 22, "happy", True),
        (t_fuscone, 23, 24, "worried", True), (t_fuscone, 25, 26, "neutral", True),
        (t_fuscone, 44, 45, "surprised", True),
        (t_jesse, 16, 18, "proud", True), (t_jesse, 19, 20, "smirk", True),
        (t_jesse, 25, 26, "neutral", True), (t_jesse, 44, 45, "proud", True),
    ]
    for toon in toons:
        toon.key(1, expr="neutral", lean=0.0, squash=1.0, hop=0.0, turn=0.0, tilt=0.0)
    for toon, l0, l1, expr, active in plan:
        key_range(toon, frame_at_line(l0), frame_at_line(l1 + 1) if l1 < 46 else total_frames, expr, active)
    for toon in toons:
        toon.key(total_frames, expr="proud" if toon is t_ronald else "neutral",
                 lean=0.0, squash=1.0, hop=0.0, turn=0.0, tilt=0.0)

    ctx = {
        "line_starts": line_starts,
        "line_nos": line_nos_sorted,
        "line_time": line_time,
        "duration_s": duration_s,
        "board_tex": world_ctx["board_tex"],
        "board_images": world_ctx["board_images"],
        "toons_by_name": toons_by_name,
    }

    if args.preview:
        frames_to_render = []
        for i in range(12):
            fr = int(round(1 + i * (total_frames - 1) / 11.0))
            fr = max(1, min(total_frames, fr))
            if fr not in frames_to_render:
                frames_to_render.append(fr)
        out_dir = ep_dir / "preview_frames"
    else:
        frames_to_render = list(range(args.start_frame, end_frame + 1))
        out_dir = ep_dir / "frames"
    out_dir.mkdir(parents=True, exist_ok=True)

    for t in toons:
        t.solve(frames_to_render)
    face_map = paint_faces(toons, frames_to_render, faces_dir=str(ep_dir / "faces"))

    try:
        bpy.ops.wm.save_as_mainfile(filepath=str(ep_dir / "scene.blend"), copy=True)
    except Exception as exc:
        print(f"[build_scene] scene.blend save skipped: {exc}", flush=True)

    print(f"Rendering {len(frames_to_render)} frames to {out_dir}", flush=True)
    for f in frames_to_render:
        out_png = out_dir / f"frame_{f:04d}.png"
        if not args.preview and should_skip_frame(str(out_png)):
            continue
        scene.frame_set(f)
        set_camera_and_props_for_frame(f, cam_obj, ctx)
        bpy.context.view_layer.update()
        for t in toons:
            t.pose(f, face_png=face_map.get((t.name, f)))
        bpy.context.view_layer.update()
        scene.render.filepath = str(out_png)
        bpy.ops.render.render(write_still=True)
        print(f"[render] frame {f} -> {out_png.name}", flush=True)
    print("Episode build completed.", flush=True)


if __name__ == "__main__":
    main()
