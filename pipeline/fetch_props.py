import json, pathlib, re
from PIL import Image, ImageDraw

ROOT = pathlib.Path(r"D:\Roshan\PocketRules")
PIPE = ROOT / "pipeline"
OUT_DIR = ROOT / "assets" / "props"
DRAFT_FILE = PIPE / "next_script_draft.json"
MANIFEST_FILE = ROOT / "data" / "prop_manifest.json"

CONTEXT_MAP = {
    "countdown clock": "clock",
    "shopping cart": "cart",
    "price tag": "tag",
    "smartphone": "alert",
    "wallet": "wallet",
}

def slugify(name: str) -> str:
    s = re.sub(r"[^a-z0-9]+", "-", name.lower()).strip("-")
    return s or "prop"

def make_fallback_png(label: str, out_path: pathlib.Path):
    img = Image.new("RGBA", (512, 512), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)
    draw.rounded_rectangle([64, 64, 448, 448], radius=48, fill=(24, 32, 56, 255), outline=(255, 214, 10, 255), width=8)
    draw.text((110, 235), label[:18].upper(), fill=(255, 255, 255, 255))
    img.save(out_path, "PNG")

def main():
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    MANIFEST_FILE.parent.mkdir(parents=True, exist_ok=True)
    draft = json.loads(DRAFT_FILE.read_text(encoding="utf-8"))
    props = draft.get("props") or ["countdown clock", "shopping cart", "price tag", "smartphone"]

    manifest = {
        "topic_id": draft.get("topic_id", "default"),
        "mascot": "dollar_stickman",
        "props": []
    }

    for prop in props:
        slug = slugify(prop)
        out_png = OUT_DIR / f"{slug}.png"
        if not out_png.exists():
            make_fallback_png(prop, out_png)
        kind = CONTEXT_MAP.get(prop.lower(), "tag")
        manifest["props"].append({"name": prop, "slug": slug, "kind": kind, "file": f"assets/props/{out_png.name}"})
        print(f"[ready] {prop} -> kind={kind} ({out_png.name})")

    MANIFEST_FILE.write_text(json.dumps(manifest, indent=2), encoding="utf-8")
    print(f"Wrote {MANIFEST_FILE} with {len(manifest['props'])} context props.")

if __name__ == "__main__":
    main()
