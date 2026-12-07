import pathlib, re
# 1. red X is invisible on red props: use ink there
p = pathlib.Path("src/core/director.js"); s = p.read_text(encoding="utf-8")
old = "if (p.neg.kind === 'x') K.redX(zx, 700, lerp(1.9, 1.15, eo(seg(lt, tn, tn + 0.2))), lt > tn ? 1 : 0);"
new = "if (p.neg.kind === 'x') K.redX(zx, 700, lerp(1.9, 1.15, eo(seg(lt, tn, tn + 0.2))), lt > tn ? 1 : 0, ['heart', 'alert', 'timer', 'phone'].includes(big) ? P.ink : P.red);"
p.write_text(s.replace(old, new), encoding="utf-8"); print("X fix applied:", old in s or new in s)
# 2. force limited-range yuv420p (ffmpeg 8 labels JPEG input yuvj420p)
p = pathlib.Path("tools/capture.mjs"); s = p.read_text(encoding="utf-8")
NEW = "'-vf', 'scale=in_range=pc:out_range=tv,format=yuv420p', '-pix_fmt', 'yuv420p', '-color_range', 'tv', '-colorspace', 'bt709', '-color_primaries', 'bt709', '-color_trc', 'bt709',"
if "in_range=pc" in s: print("capture.mjs patched: True (already)")
else:
    pat = re.compile(r"'-pix_fmt', 'yuv420p',(\s*)'-c:a'")
    n = len(pat.findall(s))
    if n == 1: p.write_text(pat.sub(lambda m: NEW + m.group(1) + "'-c:a'", s, count=1), encoding="utf-8"); print("capture.mjs patched: True")
    else: print("capture.mjs patched: False (", n, "matches: send me the lines of tools/capture.mjs that contain -pix_fmt )")
# 3. readable console output (arrows) in PowerShell 5.1
p = pathlib.Path("run_episode.ps1"); s = p.read_text(encoding="utf-8")
if "OutputEncoding" not in s: p.write_text(s.replace('$env:PYTHONUTF8 = "1"', '$env:PYTHONUTF8 = "1"\n[Console]::OutputEncoding = [System.Text.Encoding]::UTF8', 1), encoding="utf-8")
print("run_episode.ps1 encoding line:", "OutputEncoding" in p.read_text(encoding="utf-8"))
