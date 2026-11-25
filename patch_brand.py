import pathlib, re
p = pathlib.Path("src/main.js"); s = p.read_text(encoding="utf-8")
if "loadBrand" not in s:
    s = s.replace("import { buildShots } from './shots.js';", "import { buildShots } from './shots.js';\nimport { loadBrand } from './core/brand.js';", 1)
    s = s.replace("await document.fonts.load('900 100px Inter');", "await document.fonts.load('900 100px Inter');\n    await loadBrand();", 1)
    p.write_text(s, encoding="utf-8")
print("main.js patched:", "await loadBrand();" in s and "import { loadBrand }" in s)

p = pathlib.Path("src/shots.js"); s = p.read_text(encoding="utf-8")
if "drawStickman" not in s:
    s = "import { drawPaper, drawStickman } from './core/brand.js';\n" + s
    i = s.index("id: 'S09'")
    head, tail = s[:i], s[i:]
    tail = tail.replace("ctx.fillStyle = C.bg; ctx.fillRect(-300, -300, W + 600, H + 600);", "drawPaper();", 1)
    tail = re.sub(r"dollarStickman\([^\n]*\n", "drawStickman(540, 1560, { s: enter, bob, t });\n", tail, count=1)
    tail = re.sub(r"[ ]*drawContextProp\('tag'[^\n]*\n", "", tail, count=1)
    tail = re.sub(r"[ ]*drawContextProp\('clock'[^\n]*\n", "", tail, count=1)
    s = head + tail
    p.write_text(s, encoding="utf-8")
print("shots.js patched:", "drawPaper();" in s and "drawStickman(540" in s)
