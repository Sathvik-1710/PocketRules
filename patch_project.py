"""Idempotent project patcher for the Pocket Rules style pack. Run from the project root.
Edits: index.html (fonts), src/main.js (auto-director hook), tools/mix.py (optional real SFX). Prints one True/False per edit."""
import pathlib, re, sys
root = pathlib.Path('.')
def rd(p): return p.read_text(encoding='utf-8')

# 1. index.html: font faces
p = root / 'index.html'
if p.exists():
    s = rd(p); ch = False
    if "'Archivo Black'" not in s: s = s.replace("html, body {", "@font-face { font-family: 'Archivo Black'; font-weight: 400; src: url('fonts/ArchivoBlack-Regular.ttf') format('truetype'); }\nhtml, body {", 1); ch = True
    if "'DM Serif Display'" not in s: s = s.replace("html, body {", "@font-face { font-family: 'DM Serif Display'; font-weight: 400; src: url('fonts/DMSerifDisplay-Regular.ttf') format('truetype'); }\nhtml, body {", 1); ch = True
    if ch: p.write_text(s, encoding='utf-8')
    print('index.html fonts:', "'Archivo Black'" in s and "'DM Serif Display'" in s)
else: print('index.html fonts: False (index.html missing)')

# 2. src/main.js: the director needs the script, and the brand loader must run
p = root / 'src' / 'main.js'
if p.exists():
    s = rd(p)
    s = s.replace('buildShots()', 'buildShots(script)')
    if 'loadBrand' not in s and 'loadAssets' not in s:
        s = s.replace("import { buildShots } from './shots.js';", "import { buildShots } from './shots.js';\nimport { loadAssets } from './core/kit.js';", 1)
        s = s.replace("await document.fonts.load('900 100px Inter');", "await document.fonts.load('900 100px Inter');\n    await loadAssets();", 1)
    p.write_text(s, encoding='utf-8')
    print('main.js:', 'buildShots(script)' in s and ('loadBrand();' in s or 'loadAssets();' in s))
else: print('main.js: False (missing)')

# 3. tools/mix.py: real SFX from data/sfx_manifest.json, procedural fallback
p = root / 'tools' / 'mix.py'
if p.exists():
    s = rd(p)
    if 'sfx_sample' in s: print('mix.py sfx hook: True (already there)')
    else:
        helper = '''# ---------- optional real SFX (assets/sfx + data/sfx_manifest.json from pipeline/fetch_sfx.py); procedural fallback ----------
SFXM = {}
try: SFXM = json.loads((P / 'data/sfx_manifest.json').read_text(encoding='utf-8'))
except Exception: pass
SFX_MAXD = {'whoosh': 0.9, 'slide': 1.0, 'pop': 0.35, 'thud': 0.6, 'slam': 0.8, 'tock': 0.25, 'sparkle': 1.2}
def sfx_sample(c):
    e = SFXM.get(c['type'])
    if not e: return None
    f = P / e['file']
    if not f.exists(): return None
    try: a = load_audio(f).mean(1)
    except Exception as ex: print('sfx decode failed, procedural instead:', c['type'], ex); return None
    pk = np.abs(a).max() if len(a) else 0
    if len(a) < int(0.05 * SR) or pk < 1e-4: return None
    on = int(np.argmax(np.abs(a) > pk * 0.05)); a = a[max(0, on - int(0.004 * SR)):]      # start on the first audible sample: the hit lands on the cue time
    mx = SFX_MAXD.get(c['type'], 1.0); a = a[:int(min(c.get('dur') or mx, mx * 1.5) * SR)].copy()
    fo = min(len(a), int(0.08 * SR)); a[-fo:] *= np.linspace(1, 0, fo)
    return a


'''
        a1 = "\nmix = np.zeros((N, 2))\n"
        a2 = "    fn = FX.get(c['type'])\n    if not fn: print('unknown cue type, skipped:', c['type']); continue\n    x = fn(**({'d': c['dur']} if c.get('dur') else {}))\n"
        b2 = "    x = sfx_sample(c)\n    if x is None:\n        fn = FX.get(c['type'])\n        if not fn: print('unknown cue type, skipped:', c['type']); continue\n        x = fn(**({'d': c['dur']} if c.get('dur') else {}))\n"
        if a1 in s and a2 in s:
            s = s.replace(a1, "\n" + helper + "mix = np.zeros((N, 2))\n", 1).replace(a2, b2, 1)
            (root / 'tools' / 'mix.py.bak_sfx').write_text(rd(p), encoding='utf-8')
            p.write_text(s, encoding='utf-8'); print('mix.py sfx hook: True')
        else: print('mix.py sfx hook: False (your mix.py differs from the skill version; send me tools/mix.py and I will patch it by hand)')
else: print('mix.py sfx hook: False (missing)')
