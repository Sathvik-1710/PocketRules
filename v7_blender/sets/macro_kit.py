"""Crisp 4x-supersampled macro insert prop cards & Blender 3D card mounter for PocketRules v7_blender."""
from __future__ import annotations

import json
import os
import shutil
import subprocess
import tempfile
from typing import Any, Dict, List, Optional, Sequence, Tuple

SETS_DIR = os.path.dirname(os.path.abspath(__file__))
V7_ROOT = os.path.dirname(SETS_DIR)

FONT_CANDIDATES = (
    r"D:\Roshan\PocketRules\fonts\ArchivoBlack-Regular.ttf",
    r"D:\Roshan\PocketRules\fonts\Inter-Black.otf",
    r"D:\Roshan\PocketRules\fonts\DMSerifDisplay-Regular.ttf",
    r"C:\Windows\Fonts\segoeuib.ttf",
    r"C:\Windows\Fonts\arialbd.ttf",
)

MONO_FONT_CANDIDATES = (
    r"D:\Roshan\PocketRules\fonts\Inter-Black.otf",
    r"C:\Windows\Fonts\consolab.ttf",
    r"C:\Windows\Fonts\segoeuib.ttf",
)


def _run_pil_worker(payload: Dict[str, Any]) -> str:
    """Execute card painting directly if Pillow is installed, else via external Python."""
    try:
        import PIL  # noqa: F401
        return _paint_card_impl(payload)
    except ImportError:
        py = os.environ.get("POCKET_PYTHON") or shutil.which("python")
        if not py:
            raise RuntimeError("External Python with Pillow not found; set POCKET_PYTHON.")
        with tempfile.NamedTemporaryFile("w", suffix=".json", delete=False, encoding="utf-8") as fp:
            json.dump(payload, fp)
            cfg_path = fp.name
        try:
            subprocess.run([py, "-I", os.path.abspath(__file__), cfg_path], check=True)
        finally:
            try:
                os.remove(cfg_path)
            except OSError:
                pass
        return str(payload["out_png"])


def _load_font(size_px: int, candidates: Sequence[str] = FONT_CANDIDATES):
    from PIL import ImageFont
    for fp in candidates:
        if fp and os.path.isfile(fp):
            try:
                return ImageFont.truetype(fp, size_px)
            except Exception:
                continue
    return ImageFont.load_default()


def _paint_card_impl(cfg: Dict[str, Any]) -> str:
    from PIL import Image, ImageDraw

    kind = cfg["kind"]
    out_png = os.path.abspath(cfg["out_png"])
    os.makedirs(os.path.dirname(out_png), exist_ok=True)
    ink = "#2b2920"

    if kind == "receipt":
        W, H = 720, 960
        ss = 2
        im = Image.new("RGBA", (W * ss, H * ss), (0, 0, 0, 0))
        d = ImageDraw.Draw(im, "RGBA")
        accent = cfg.get("accent_color", "#1b4d89")
        pad = 24 * ss
        d.rounded_rectangle(
            [pad, pad, W * ss - pad, H * ss - pad],
            radius=28 * ss,
            fill="#fdf9f2",
            outline=ink,
            width=10 * ss,
        )
        # Top header bar
        hdr_h = 152 * ss
        d.rounded_rectangle(
            [pad + 18 * ss, pad + 18 * ss, W * ss - pad - 18 * ss, pad + hdr_h],
            radius=16 * ss,
            fill=accent,
        )
        f_title = _load_font(44 * ss)
        f_sub = _load_font(24 * ss)
        f_row = _load_font(28 * ss, MONO_FONT_CANDIDATES)
        f_tot = _load_font(56 * ss)

        d.text((pad + 46 * ss, pad + 40 * ss), str(cfg["title"]).upper(), fill="#fdf9f6", font=f_title)
        d.text((pad + 46 * ss, pad + 100 * ss), "OFFICIAL ITEMIZED RECEIPT", fill="#dce8f8", font=f_sub)

        y = pad + hdr_h + 44 * ss
        # Subtle perforated divider line
        for dx in range(pad + 36 * ss, W * ss - pad - 36 * ss, 26 * ss):
            d.line([(dx, y), (dx + 14 * ss, y)], fill="#b8b0a0", width=4 * ss)
        y += 38 * ss

        for item in cfg.get("lines", []):
            if isinstance(item, (list, tuple)) and len(item) >= 2:
                left, right = str(item[0]), str(item[1])
            else:
                left, right = str(item), ""
            d.text((pad + 40 * ss, y), left, fill=ink, font=f_row)
            if right:
                bb = d.textbbox((0, 0), right, font=f_row)
                rw = bb[2] - bb[0]
                d.text((W * ss - pad - 44 * ss - rw, y), right, fill=ink, font=f_row)
            y += 72 * ss

        # Bold total box at bottom
        tot_y0 = H * ss - pad - 210 * ss
        d.line([(pad + 36 * ss, tot_y0), (W * ss - pad - 36 * ss, tot_y0)], fill=ink, width=6 * ss)
        d.rounded_rectangle(
            [pad + 32 * ss, tot_y0 + 26 * ss, W * ss - pad - 32 * ss, H * ss - pad - 28 * ss],
            radius=18 * ss,
            fill="#eef3fa",
            outline=accent,
            width=6 * ss,
        )
        d.text((pad + 56 * ss, tot_y0 + 70 * ss), "TOTAL", fill=ink, font=f_title)
        tot_txt = str(cfg["total"])
        bb = d.textbbox((0, 0), tot_txt, font=f_tot)
        tw = bb[2] - bb[0]
        d.text((W * ss - pad - 56 * ss - tw, tot_y0 + 58 * ss), tot_txt, fill=accent, font=f_tot)
        im.resize((W, H), Image.Resampling.LANCZOS).save(out_png)
        return out_png

    if kind == "price_sign":
        W, H = 760, 640
        ss = 2
        im = Image.new("RGBA", (W * ss, H * ss), (0, 0, 0, 0))
        d = ImageDraw.Draw(im, "RGBA")
        bg = cfg.get("bg", "#fdf9f6")
        accent = cfg.get("accent", "#c62828")
        pad = 22 * ss
        d.rounded_rectangle([pad, pad, W * ss - pad, H * ss - pad], radius=24 * ss, fill=bg, outline=ink, width=10 * ss)
        d.rounded_rectangle([pad + 18 * ss, pad + 18 * ss, W * ss - pad - 18 * ss, pad + 128 * ss], radius=14 * ss, fill=accent)
        f_hdr = _load_font(48 * ss)
        f_prc = _load_font(132 * ss)
        f_sub = _load_font(34 * ss)

        hdr = str(cfg["header"]).upper()
        bb = d.textbbox((0, 0), hdr, font=f_hdr)
        d.text(((W * ss - (bb[2] - bb[0])) // 2, pad + 42 * ss), hdr, fill="#fdf9f6", font=f_hdr)

        prc = str(cfg["price"])
        bb = d.textbbox((0, 0), prc, font=f_prc)
        d.text(((W * ss - (bb[2] - bb[0])) // 2, pad + 190 * ss), prc, fill=ink, font=f_prc)

        sub = str(cfg["subtext"])
        bb = d.textbbox((0, 0), sub, font=f_sub)
        d.text(((W * ss - (bb[2] - bb[0])) // 2, H * ss - pad - 115 * ss), sub, fill="#4d483c", font=f_sub)
        im.resize((W, H), Image.Resampling.LANCZOS).save(out_png)
        return out_png

    if kind == "comparison":
        W, H = 1040, 720
        ss = 2
        im = Image.new("RGBA", (W * ss, H * ss), (0, 0, 0, 0))
        d = ImageDraw.Draw(im, "RGBA")
        pad = 20 * ss
        d.rounded_rectangle([pad, pad, W * ss - pad, H * ss - pad], radius=24 * ss, fill="#fdf9f6", outline=ink, width=10 * ss)
        mid_x = W * ss // 2
        d.line([(mid_x, pad + 24 * ss), (mid_x, H * ss - pad - 24 * ss)], fill=ink, width=6 * ss)

        f_hdr = _load_font(40 * ss)
        f_it = _load_font(30 * ss)
        # Left column (normal / muted) vs Right column (reveal / highlight)
        d.rounded_rectangle([pad + 22 * ss, pad + 22 * ss, mid_x - 22 * ss, pad + 114 * ss], radius=12 * ss, fill="#c62828")
        d.rounded_rectangle([mid_x + 22 * ss, pad + 22 * ss, W * ss - pad - 22 * ss, pad + 114 * ss], radius=12 * ss, fill="#1b6b45")

        lt = str(cfg["left_title"]).upper()
        rt = str(cfg["right_title"]).upper()
        d.text((pad + 44 * ss, pad + 42 * ss), lt, fill="#fdf9f6", font=f_hdr)
        d.text((mid_x + 44 * ss, pad + 42 * ss), rt, fill="#fdf9f6", font=f_hdr)

        for col_idx, items in enumerate((cfg.get("left_items", []), cfg.get("right_items", []))):
            x0 = (pad + 42 * ss) if col_idx == 0 else (mid_x + 42 * ss)
            y = pad + 160 * ss
            for line in items:
                d.text((x0, y), f"• {line}", fill=ink, font=f_it)
                y += 88 * ss

        im.resize((W, H), Image.Resampling.LANCZOS).save(out_png)
        return out_png

    if kind == "fine_print_contract":
        W, H = 760, 960
        ss = 2
        im = Image.new("RGBA", (W * ss, H * ss), (0, 0, 0, 0))
        d = ImageDraw.Draw(im, "RGBA")
        pad = 24 * ss
        accent = cfg.get("accent_color", "#b83227")
        d.rounded_rectangle([pad, pad, W * ss - pad, H * ss - pad], radius=16 * ss, fill="#fcfaf2", outline=ink, width=9 * ss)
        d.rectangle([pad + 20 * ss, pad + 20 * ss, W * ss - pad - 20 * ss, pad + 116 * ss], fill="#1d2b44")
        f_hdr = _load_font(38 * ss)
        f_txt = _load_font(24 * ss)
        f_sm = _load_font(19 * ss, MONO_FONT_CANDIDATES)
        title = str(cfg.get("title", "SERVICE AGREEMENT")).upper()
        d.text((pad + 40 * ss, pad + 46 * ss), title, fill="#fdf9f6", font=f_hdr)

        y = pad + 150 * ss
        for ln in (cfg.get("clauses") or ["Standard rate applies on signing.", "Early termination fee waived after 12 mo."])[:3]:
            d.text((pad + 42 * ss, y), f"• {ln}", fill=ink, font=f_txt)
            y += 66 * ss

        # Highlighted sneaky fine-print clause box
        box_y0 = y + 30 * ss
        box_y1 = box_y0 + 185 * ss
        d.rounded_rectangle([pad + 34 * ss, box_y0, W * ss - pad - 34 * ss, box_y1], radius=12 * ss, fill="#fff2b2", outline=accent, width=6 * ss)
        d.text((pad + 54 * ss, box_y0 + 18 * ss), "SECTION 9(c) — FINE PRINT:", fill=accent, font=f_txt)
        fp_txt = str(cfg.get("fine_print", "Auto-renews at 3x standard rate unless cancelled in writing."))
        d.text((pad + 54 * ss, box_y0 + 70 * ss), fp_txt[:42], fill=ink, font=f_sm)
        if len(fp_txt) > 42:
            d.text((pad + 54 * ss, box_y0 + 108 * ss), fp_txt[42:84], fill=ink, font=f_sm)

        sig_y = H * ss - pad - 110 * ss
        d.line([(pad + 50 * ss, sig_y), (W * ss // 2 + 80 * ss, sig_y)], fill=ink, width=5 * ss)
        d.text((pad + 50 * ss, sig_y + 14 * ss), "SIGN HERE (NO REFUNDS)", fill="#5e594c", font=f_sm)
        im.resize((W, H), Image.Resampling.LANCZOS).save(out_png)
        return out_png

    if kind == "phone_screen":
        W, H = 640, 1080
        ss = 2
        im = Image.new("RGBA", (W * ss, H * ss), (0, 0, 0, 0))
        d = ImageDraw.Draw(im, "RGBA")
        accent = cfg.get("accent_color", "#1a73e8")
        d.rounded_rectangle([12 * ss, 12 * ss, W * ss - 12 * ss, H * ss - 12 * ss], radius=48 * ss, fill="#111622", outline="#2d3344", width=8 * ss)
        d.rounded_rectangle([30 * ss, 38 * ss, W * ss - 30 * ss, H * ss - 38 * ss], radius=36 * ss, fill="#f5f7fb")
        # Dynamic notification banner
        d.rounded_rectangle([48 * ss, 110 * ss, W * ss - 48 * ss, 360 * ss], radius=24 * ss, fill="#ffffff", outline="#d4dce8", width=4 * ss)
        f_app = _load_font(26 * ss)
        f_big = _load_font(62 * ss)
        f_sub = _load_font(28 * ss)
        d.text((76 * ss, 136 * ss), str(cfg.get("app", "BANK ALERT")).upper(), fill=accent, font=f_app)
        d.text((76 * ss, 198 * ss), str(cfg.get("amount", "-$149.00")), fill="#c62828", font=f_big)
        d.text((76 * ss, 290 * ss), str(cfg.get("headline", "Recurring Charge Processed")), fill=ink, font=f_sub)
        # Body rows
        d.rounded_rectangle([48 * ss, 400 * ss, W * ss - 48 * ss, 860 * ss], radius=24 * ss, fill="#ffffff", outline="#e1e7f0", width=4 * ss)
        d.text((76 * ss, 440 * ss), str(cfg.get("detail", "Auto-Debit Active")), fill="#464d5e", font=f_sub)
        d.rounded_rectangle([76 * ss, 730 * ss, W * ss - 76 * ss, 822 * ss], radius=16 * ss, fill=accent)
        d.text((140 * ss, 756 * ss), str(cfg.get("cta", "VIEW STATEMENT")), fill="#ffffff", font=f_app)
        im.resize((W, H), Image.Resampling.LANCZOS).save(out_png)
        return out_png

    if kind == "hardcover_book":
        W, H = 720, 960
        ss = 2
        im = Image.new("RGBA", (W * ss, H * ss), (0, 0, 0, 0))
        d = ImageDraw.Draw(im, "RGBA")
        cover_col = cfg.get("cover_color", "#1b3b6f")
        accent = cfg.get("accent_color", "#e5a93c")
        d.rectangle([0, 0, W * ss, H * ss], fill=cover_col)
        # Spine crease & gold accent rule
        d.rectangle([0, 0, 56 * ss, H * ss], fill="#12274a")
        d.line([(68 * ss, 40 * ss), (68 * ss, H * ss - 40 * ss)], fill=accent, width=6 * ss)
        d.rounded_rectangle([96 * ss, 64 * ss, W * ss - 48 * ss, H * ss - 64 * ss], radius=14 * ss, outline=accent, width=6 * ss)
        f_title = _load_font(56 * ss)
        f_auth = _load_font(34 * ss)
        f_badge = _load_font(24 * ss)
        d.rounded_rectangle([128 * ss, 110 * ss, W * ss - 80 * ss, 180 * ss], radius=10 * ss, fill=accent)
        d.text((156 * ss, 128 * ss), str(cfg.get("badge", "RECOMMENDED READING")).upper(), fill="#151820", font=f_badge)

        words = str(cfg.get("title", "THE PSYCHOLOGY OF MONEY")).upper().split()
        lines_out = []
        cur = ""
        for w in words:
            if len(cur) + len(w) + 1 <= 14:
                cur = (cur + " " + w).strip()
            else:
                if cur:
                    lines_out.append(cur)
                cur = w
        if cur:
            lines_out.append(cur)
        y = 260 * ss
        for ln in lines_out[:5]:
            d.text((130 * ss, y), ln, fill="#fdf9f6", font=f_title)
            y += 76 * ss

        d.line([(130 * ss, H * ss - 220 * ss), (W * ss - 84 * ss, H * ss - 220 * ss)], fill=accent, width=5 * ss)
        d.text((130 * ss, H * ss - 185 * ss), str(cfg.get("author", "MORGAN HOUSEL")).upper(), fill="#eef2f8", font=f_auth)
        im.resize((W, H), Image.Resampling.LANCZOS).save(out_png)
        return out_png

    if kind == "wall_sign":
        W, H = 960, 420
        ss = 2
        im = Image.new("RGBA", (W * ss, H * ss), (0, 0, 0, 0))
        d = ImageDraw.Draw(im, "RGBA")
        bg = cfg.get("bg", "#1c2d42")
        accent = cfg.get("accent", "#eab042")
        pad = 14 * ss
        d.rounded_rectangle([pad, pad, W * ss - pad, H * ss - pad], radius=18 * ss, fill=bg, outline=accent, width=10 * ss)
        f_hdr = _load_font(58 * ss)
        f_sub = _load_font(30 * ss)
        hdr = str(cfg.get("title", "SMITH HARDWARE")).upper()
        sub = str(cfg.get("subtitle", "EST. 1984 • FAIR PRICES"))
        bb = d.textbbox((0, 0), hdr, font=f_hdr)
        d.text(((W * ss - (bb[2] - bb[0])) // 2, 95 * ss), hdr, fill="#fdf9f6", font=f_hdr)
        bb2 = d.textbbox((0, 0), sub, font=f_sub)
        d.text(((W * ss - (bb2[2] - bb2[0])) // 2, 235 * ss), sub, fill=accent, font=f_sub)
        im.resize((W, H), Image.Resampling.LANCZOS).save(out_png)
        return out_png

    raise ValueError(f"Unknown macro card kind: {kind!r}")


def make_receipt_card(
    title: str,
    lines: Sequence[Tuple[str, str] | str],
    total: str,
    accent_color: str = "#1b4d89",
    out_png: Optional[str] = None,
) -> str:
    out_png = out_png or os.path.join(SETS_DIR, "cache", "macro_receipt.png")
    return _run_pil_worker({
        "kind": "receipt",
        "title": title,
        "lines": [list(x) if isinstance(x, tuple) else x for x in lines],
        "total": total,
        "accent_color": accent_color,
        "out_png": out_png,
    })


def make_price_sign(
    header: str,
    price: str,
    subtext: str,
    bg: str = "#fdf9f6",
    accent: str = "#c62828",
    out_png: Optional[str] = None,
) -> str:
    out_png = out_png or os.path.join(SETS_DIR, "cache", "macro_price_sign.png")
    return _run_pil_worker({
        "kind": "price_sign",
        "header": header,
        "price": price,
        "subtext": subtext,
        "bg": bg,
        "accent": accent,
        "out_png": out_png,
    })


def make_comparison_board(
    left_title: str,
    left_items: Sequence[str],
    right_title: str,
    right_items: Sequence[str],
    out_png: Optional[str] = None,
) -> str:
    out_png = out_png or os.path.join(SETS_DIR, "cache", "macro_comparison.png")
    return _run_pil_worker({
        "kind": "comparison",
        "left_title": left_title,
        "left_items": list(left_items),
        "right_title": right_title,
        "right_items": list(right_items),
        "out_png": out_png,
    })


def make_fine_print_contract(
    title: str = "SERVICE AGREEMENT",
    clauses: Sequence[str] = ("Zero upfront cost today.", "Guaranteed coverage for 30 days."),
    fine_print: str = "Auto-renews at $49/mo unless cancelled 14 days prior.",
    accent_color: str = "#b83227",
    out_png: Optional[str] = None,
) -> str:
    out_png = out_png or os.path.join(SETS_DIR, "cache", "macro_contract.png")
    return _run_pil_worker({
        "kind": "fine_print_contract",
        "title": title,
        "clauses": list(clauses),
        "fine_print": fine_print,
        "accent_color": accent_color,
        "out_png": out_png,
    })


def make_phone_screen(
    app: str = "BANK ALERT",
    amount: str = "-$149.00",
    headline: str = "Recurring Charge",
    detail: str = "Auto-Debit Active",
    cta: str = "VIEW STATEMENT",
    accent_color: str = "#1a73e8",
    out_png: Optional[str] = None,
) -> str:
    out_png = out_png or os.path.join(SETS_DIR, "cache", "macro_phone.png")
    return _run_pil_worker({
        "kind": "phone_screen",
        "app": app,
        "amount": amount,
        "headline": headline,
        "detail": detail,
        "cta": cta,
        "accent_color": accent_color,
        "out_png": out_png,
    })


def make_book_cover(
    title: str = "THE PSYCHOLOGY OF MONEY",
    author: str = "MORGAN HOUSEL",
    cover_color: str = "#1b3b6f",
    accent_color: str = "#e5a93c",
    badge: str = "FEATURED BOOK",
    out_png: Optional[str] = None,
) -> str:
    out_png = out_png or os.path.join(SETS_DIR, "cache", "macro_book.png")
    return _run_pil_worker({
        "kind": "hardcover_book",
        "title": title,
        "author": author,
        "cover_color": cover_color,
        "accent_color": accent_color,
        "badge": badge,
        "out_png": out_png,
    })


def make_wall_sign(
    title: str,
    subtitle: str = "",
    bg: str = "#1c2d42",
    accent: str = "#eab042",
    out_png: Optional[str] = None,
) -> str:
    out_png = out_png or os.path.join(SETS_DIR, "cache", "macro_wall_sign.png")
    return _run_pil_worker({
        "kind": "wall_sign",
        "title": title,
        "subtitle": subtitle,
        "bg": bg,
        "accent": accent,
        "out_png": out_png,
    })


ALL_MACRO_KINDS = (
    "cash_stack",
    "credit_card_pos",
    "receipt",
    "fine_print_contract",
    "price_tag",
    "phone_screen",
    "luxury_watch",
    "padlock_key",
    "envelope",
    "ledger_chart",
    "briefcase",
    "hardcover_book",
)


def mount_card_prop(
    name: str,
    png_path: str,
    width_m: float,
    height_m: float,
    location: Tuple[float, float, float] = (0.0, 0.0, 0.0),
    rotation: Tuple[float, float, float] = (0.0, 0.0, 0.0),
    backing_color: Tuple[float, float, float, float] = (0.14, 0.15, 0.19, 1.0),
    thickness_m: float = 0.016,
    collection: Any = None,
):
    """Mount PNG onto a beveled 3D prop card with unwashed Emission+Principled shader so text stays crisp."""
    import bpy

    col = collection or bpy.context.scene.collection

    # Backing slab centered at `location`
    bpy.ops.mesh.primitive_cube_add(size=1.0, location=location)
    slab = bpy.context.active_object
    slab.name = f"{name}_backing"
    slab.scale = (width_m, thickness_m, height_m)
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    slab.rotation_euler = tuple(float(r) for r in rotation)
    bv = slab.modifiers.new("Bevel", "BEVEL")
    bv.width = min(0.008, thickness_m * 0.35)
    bv.segments = 2

    bm = bpy.data.materials.new(f"{name}_back_mat")
    bm.use_nodes = True
    bsdf = bm.node_tree.nodes.get("Principled BSDF")
    if bsdf:
        bsdf.inputs["Base Color"].default_value = backing_color
        bsdf.inputs["Roughness"].default_value = 0.55
    slab.data.materials.append(bm)

    # Front printed face (offset slightly toward -Y in slab local space so text faces camera cleanly)
    hw, hh = width_m * 0.48, height_m * 0.48
    dy = -(thickness_m * 0.5 + 0.002)
    me = bpy.data.meshes.new(f"{name}_face_mesh")
    me.from_pydata([(-hw, dy, -hh), (hw, dy, -hh), (hw, dy, hh), (-hw, dy, hh)], [], [(0, 1, 2, 3)])
    uv = me.uv_layers.new()
    for i, c in enumerate(((0.0, 0.0), (1.0, 0.0), (1.0, 1.0), (0.0, 1.0))):
        uv.data[i].uv = c

    mat = bpy.data.materials.new(f"{name}_face_mat")
    mat.use_nodes = True
    nt = mat.node_tree
    N = nt.nodes
    L = nt.links.new
    for n in list(N):
        N.remove(n)

    img = bpy.data.images.load(os.path.abspath(png_path), check_existing=True)
    tex = N.new("ShaderNodeTexImage")
    tex.image = img
    tex.interpolation = "Cubic"
    tex.extension = "CLIP"

    # Unwashed balanced shader: subtle diffuse tint + clean controlled emission so white paper never blows out or turns grey
    princ = N.new("ShaderNodeBsdfPrincipled")
    L(tex.outputs["Color"], princ.inputs["Base Color"])
    princ.inputs["Roughness"].default_value = 0.85
    if "Specular IOR Level" in princ.inputs:
        princ.inputs["Specular IOR Level"].default_value = 0.08

    em = N.new("ShaderNodeEmission")
    L(tex.outputs["Color"], em.inputs["Color"])
    em.inputs["Strength"].default_value = 0.88

    mix_sh = N.new("ShaderNodeMixShader")
    mix_sh.inputs["Fac"].default_value = 0.82
    L(princ.outputs["BSDF"], mix_sh.inputs[1])
    L(em.outputs["Emission"], mix_sh.inputs[2])

    tr = N.new("ShaderNodeBsdfTransparent")
    alpha_mix = N.new("ShaderNodeMixShader")
    L(tex.outputs["Alpha"], alpha_mix.inputs["Fac"])
    L(tr.outputs["BSDF"], alpha_mix.inputs[1])
    L(mix_sh.outputs["Shader"], alpha_mix.inputs[2])

    out = N.new("ShaderNodeOutputMaterial")
    L(alpha_mix.outputs["Shader"], out.inputs["Surface"])
    me.materials.append(mat)

    face = bpy.data.objects.new(name, me)
    face.parent = slab
    if slab.name not in col.objects:
        col.objects.link(slab)
    if face.name not in col.objects:
        col.objects.link(face)
    for uc in list(slab.users_collection):
        if uc != col:
            uc.objects.unlink(slab)
    return slab


if __name__ == "__main__":
    import sys
    if len(sys.argv) >= 2:
        cfg = json.load(open(sys.argv[1], encoding="utf-8"))
        print("Painted macro card:", _paint_card_impl(cfg), flush=True)
