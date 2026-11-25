import pathlib
p = pathlib.Path("index.html"); s = p.read_text(encoding="utf-8")
if "Archivo Black" not in s:
    s = s.replace("html, body {", "@font-face { font-family: 'Archivo Black'; font-weight: 400; src: url('fonts/ArchivoBlack-Regular.ttf') format('truetype'); }\nhtml, body {", 1)
    p.write_text(s, encoding="utf-8")
print("index.html:", "Archivo Black" in s)
p = pathlib.Path("src/main.js"); s = p.read_text(encoding="utf-8")
if "Archivo Black" not in s:
    s = s.replace("await loadBrand();", "await loadBrand();\n    await document.fonts.load('400 100px \"Archivo Black\"');", 1)
    p.write_text(s, encoding="utf-8")
print("main.js:", "Archivo Black" in s)
p = pathlib.Path("src/shots.js"); s = p.read_text(encoding="utf-8")
s = s.replace("drawStickman(540, 1560, { s: enter, bob, t });", "drawStickman(540, 1290, { s: 0.72 * enter, bob, t });")
p.write_text(s, encoding="utf-8")
print("shots.js:", "0.72 * enter" in s)
