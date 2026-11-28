#!/usr/bin/env python3
"""
Pocket Rules — prop checker.

Run BEFORE every render. Reads script.json and checks that every 'vis' prop ID
actually exists as an exported function in src/core/kit.js.

If any prop is missing:
  - EXIT 1 and list what needs to be built
  - DO NOT proceed to render until all props are added to kit.js

Usage:
    python tools/check_props.py                  # checks script.json
    python tools/check_props.py path/to/script.json

RULE: If a script needs a visual that none of the existing props convey well,
      build a new prop in kit.js first. Never reuse a wrong-meaning prop just
      because it exists. The prop must SILENTLY and SUBTLY echo the spoken concept.
"""
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
KIT = ROOT / 'src' / 'core' / 'kit.js'
SCRIPT = Path(sys.argv[1]) if len(sys.argv) > 1 else ROOT / 'script.json'

# Extract all exported function names from kit.js
kit_text = KIT.read_text(encoding='utf-8')
exported_fns = set(re.findall(r'^export function (\w+)', kit_text, re.MULTILINE))

script = json.loads(SCRIPT.read_text(encoding='utf-8'))

missing = []
all_vis = []
KNOWN_PROPS = {'timer','clock','tag','cart','wallet','phone','alertSign','calendar','brain','heart','box','coin','bill','meter','receipt','piggy','card','balance','hourglass','fire','house','handshake','lock','bulb','target','notepad','question','trap','key','anchor','chart','compass','eye','axe','chain','bed','wall','laptop','moon_coins','trash_can','speaker','bags','slash_tag','store_24','tasting_table','jars_24','maze_brain','spoon_doubt','frozen_hands','exit_three','jars_6','sales_10x','focus_prism','cookie','bakery','bakery_haul','ticket','theater_seat','jacket','two_envelopes','hole_pocket','card_reader','two_bills','chipped_mug','sneakers','savings_jar'}
# In kit.js, snake_case prop IDs export as camelCase (moonCoins, trashCan, bakeryHaul)
# 'alert' maps to alertSign in kit.js (because alert() is a reserved JS global)
ALIASES = {'alert': 'alertSign'}
RELEVANCE_RULES = [
    (re.compile(r'\b(cookie|cookies|biscuit)\b', re.I), {'cookie', 'handshake'}, {'wallet', 'tag', 'cart'}, "spoken line mentions 'cookie' but uses generic prop '{pid}' instead of 'cookie'"),
    (re.compile(r'\b(bakery|pastry|croissant)\b', re.I), {'bakery', 'bakery_haul'}, {'wallet', 'tag'}, "spoken line mentions bakery but uses unrelated prop '{pid}' instead of 'bakery'"),
    (re.compile(r'\b(coffee|cake|bread)\b', re.I), {'bakery_haul'}, {'wallet', 'cart'}, "spoken line mentions coffee/cake/bread but uses '{pid}' instead of 'bakery_haul'"),
    (re.compile(r'\b(credit card|swipe|bnpl)\b', re.I), {'card', 'tag', 'timer', 'wallet', 'receipt', 'alert', 'bulb', 'lock', 'brain', 'calendar'}, {'coin'}, "credit/card line uses generic 'coin' instead of 'card'"),
]
exported_norm = exported_fns | {re.sub(r'_([a-z])', lambda m: m.group(1).upper(), fn) for fn in exported_fns}
rel_warns = []
for i, ln in enumerate(script.get('lines', [])):
    vis = ln.get('vis', '')
    if not vis:
        continue
    text_low = ln.get('text', '')
    ids = [v.strip() for v in str(vis).split(',') if v.strip()]
    for pid in ids:
        all_vis.append((i, pid))
        camel = re.sub(r'_([a-z0-9])', lambda m: m.group(1).upper(), pid)
        alias = ALIASES.get(pid, pid)
        alias_camel = re.sub(r'_([a-z0-9])', lambda m: m.group(1).upper(), alias)
        if pid not in exported_fns and camel not in exported_fns and alias not in exported_fns and alias_camel not in exported_fns:
            missing.append((i, pid))
        for pat, _preferred, bad_generic, msg in RELEVANCE_RULES:
            if pat.search(text_low) and pid in bad_generic:
                rel_warns.append(f"Line {i}: {msg.format(pid=pid)}")

print(f"Script: {SCRIPT.name}  |  {len(all_vis)} prop assignments across {len(script.get('lines', []))} lines")
print(f"Kit props available: {sum(1 for f in exported_fns if f not in ('prop','badge','paper','disc','arch','slab','tape','marker','stamp','redX','check','arrow','burst','serif','pill','man','manHand','manHead','coins') and f not in KNOWN_PROPS and f not in ('moonCoins','trashCan','bakeryHaul'))} helpers + {len(KNOWN_PROPS)} props")
if rel_warns:
    for w in rel_warns:
        print(f"WARN (prop relevance): {w}")

if missing:
    print(f"\n❌  MISSING PROPS — build these in kit.js before rendering:\n")
    for line_i, pid in missing:
        print(f"   Line {line_i}: '{pid}' — not found in kit.js exports")
    print(f"\n   Add export function {missing[0][1]}(x, y, s=1, o={{}}) {{ ... }} to kit.js")
    print("   Then add it to the prop() dispatcher switch statement.")
    print("   Then add it to the director LEX table and SIZE dict.")
    print("   Then update CODEBASE.md prop table.")
    sys.exit(1)
else:
    print(f"\n✅  All props verified. Safe to render.")
    sys.exit(0)
