import pathlib
p = pathlib.Path("src/core/director.js"); s = p.read_text(encoding="utf-8")
old = "if (p.neg.kind === 'x') K.redX(zx, 700, lerp(1.9, 1.15, eo(seg(lt, tn, tn + 0.2))), lt > tn ? 1 : 0);"
new = "if (p.neg.kind === 'x') K.redX(zx, 700, lerp(1.9, 1.15, eo(seg(lt, tn, tn + 0.2))), lt > tn ? 1 : 0, ['heart', 'alert', 'timer', 'phone'].includes(big) ? P.ink : P.red);"
print("X fix applied:", old in s or new in s)
p.write_text(s.replace(old, new), encoding="utf-8")
