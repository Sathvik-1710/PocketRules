#!/usr/bin/env python3
"""Generate placeholder brand assets for Pocket Rules.
Run: pipeline\\.venv\\Scripts\\python.exe tools\\gen_brand_assets.py
Requires: Pillow (pip install pillow)
"""
import os
from PIL import Image, ImageDraw, ImageFont

def create_paper_grid(size=(1080, 1920), bg=(242, 242, 240), ink=(154, 160, 166)):
    """Create graph paper background"""
    img = Image.new('RGB', size, bg)
    draw = ImageDraw.Draw(img)
    grid_size = 52
    for x in range(46, size[0], grid_size):
        draw.line([(x, 0), (x, size[1])], fill=ink, width=1)
    for y in range(25, size[1], grid_size):
        draw.line([(0, y), (size[0], y)], fill=ink, width=1)
    return img

def create_stickman(size=(1080, 1000), ink=(17, 17, 17)):
    """Create dollar-bill stickman mascot"""
    img = Image.new('RGBA', size, (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)
    cx, cy = size[0] // 2, 150  # head center
    # Body (simple dollar bill shape for head)
    draw.rectangle([cx - 58, cy - 71, cx + 58, cy + 71], fill='#D9E4D6', outline=ink, width=6)
    draw.text((cx - 30, cy - 12), "$100", fill='#1E3A28', font=None)
    # Stick figure body
    draw.line([(cx, cy + 71), (cx, 550)], fill=ink, width=7)
    # Arms
    draw.line([(cx, 300), (cx - 40, 420)], fill=ink, width=7)
    draw.line([(cx, 300), (cx + 60, 380)], fill=ink, width=7)
    # Legs
    draw.line([(cx, 550), (cx - 36, 800)], fill=ink, width=7)
    draw.line([(cx, 550), (cx + 38, 800)], fill=ink, width=7)
    return img

def create_logo(size=(800, 300), bg=(242, 242, 240), ink=(17, 17, 17), green=(47, 107, 30)):
    """Create POCKET RULES logo card"""
    img = Image.new('RGB', size, bg)
    draw = ImageDraw.Draw(img)
    # POCKET RULES text
    try:
        font = ImageFont.truetype("fonts/ArchivoBlack-Regular.ttf", 120)
    except:
        font = ImageFont.load_default()
    bbox = draw.textbbox((0, 0), "POCKET RULES", font=font)
    tw, th = bbox[2] - bbox[0], bbox[3] - bbox[1]
    draw.text(((size[0] - tw) / 2, (size[1] - th) / 2), "POCKET RULES", fill=ink, font=font)
    # Green underline
    draw.rectangle([(size[0] - tw) / 2, (size[1] + th) / 2 + 20, (size[0] + tw) / 2, (size[1] + th) / 2 + 30], fill=green)
    return img

if __name__ == "__main__":
    root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    brand_dir = os.path.join(root, "assets", "brand")
    os.makedirs(brand_dir, exist_ok=True)

    print("Generating paper_grid.png...")
    create_paper_grid().save(os.path.join(brand_dir, "paper_grid.png"))

    print("Generating stickman.png...")
    create_stickman().save(os.path.join(brand_dir, "stickman.png"))

    print("Generating logo.png...")
    create_logo().save(os.path.join(brand_dir, "logo.png"))

    print("Brand assets generated in:", brand_dir)