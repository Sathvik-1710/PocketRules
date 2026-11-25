"""Openverse SFX fetcher for Pocket Rules.  Standard library only.

  python pipeline/fetch_sfx.py [--force] [--types whoosh,pop,...]

Reads the cue types a video uses (data/cues.json), asks the Openverse audio API (/v1/audio/) for a short,
commercially usable sound for each one, caches it in assets/sfx/ and records licence + credit in
data/sfx_manifest.json (and data/sfx_credits.txt for anything that needs attribution).

Safe by design:
  * only CC0 / Public Domain / CC-BY results are used (never NC or ND), CC0 and PDM first
  * anything already cached is reused, so re-rendering costs no API calls
  * offline, rate-limited (429), blocked, or nothing suitable -> that cue simply stays procedural (tools/mix.py
    falls back to its own soft sounds). This script ALWAYS exits 0 so it can never break a render.
"""
import datetime, json, subprocess, sys, time, urllib.error, urllib.parse, urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DATA, SFX = ROOT / 'data', ROOT / 'assets' / 'sfx'
API = 'https://api.openverse.org/v1/audio/'
UA = 'PocketRules-SFX/1.0 (personal YouTube Shorts pipeline)'
OK_LICENSES = ['cc0', 'pdm', 'by']                      # preference order
# cue type -> search phrases, max length (ms). 'alarm' and anything not listed stays procedural (harsh risk).
QUERIES = {
    'whoosh': (['whoosh', 'swoosh', 'air swish'], 2500),
    'slide': (['paper slide', 'swipe', 'sliding'], 2500),
    'pop': (['pop', 'bubble pop', 'mouth pop'], 1200),
    'thud': (['soft thud', 'thud', 'bump'], 1800),
    'slam': (['impact', 'stamp', 'hit'], 2000),
    'tock': (['clock tick', 'tick tock', 'wood block'], 1200),
    'sparkle': (['sparkle', 'magic chime', 'shimmer'], 3000),
}
IDEAL_MS = {'whoosh': 700, 'slide': 900, 'pop': 250, 'thud': 500, 'slam': 700, 'tock': 300, 'sparkle': 1200}


def log(*a): print('[sfx]', *a, flush=True)


def get_json(url, tries=2):
    for k in range(tries):
        try:
            req = urllib.request.Request(url, headers={'User-Agent': UA, 'Accept': 'application/json'})
            with urllib.request.urlopen(req, timeout=20) as r: return json.loads(r.read().decode('utf-8'))
        except urllib.error.HTTPError as e:
            if e.code in (401, 403): raise PermissionError(f'HTTP {e.code}')
            if e.code == 429: raise PermissionError('rate limited (429)')
            if k == tries - 1: raise
            time.sleep(2)
        except Exception:
            if k == tries - 1: raise
            time.sleep(2)


def download(url, dest):
    req = urllib.request.Request(url, headers={'User-Agent': UA})
    with urllib.request.urlopen(req, timeout=30) as r: data = r.read(4_000_000)
    if len(data) < 1500: raise ValueError('file too small')
    dest.write_bytes(data)
    out = subprocess.run(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'default=nw=1:nk=1', str(dest)], capture_output=True, text=True)
    dur = float(out.stdout.strip() or 0)
    if dur < 0.1: raise ValueError('not decodable')
    return dur


def pick(results, ctype):
    tmax = QUERIES[ctype][1]; cand = []
    for r in results:
        lic = (r.get('license') or '').lower()
        if lic not in OK_LICENSES or not r.get('url'): continue
        dur = r.get('duration') or 0
        if not (120 <= dur <= tmax): continue
        cand.append((OK_LICENSES.index(lic), abs(dur - IDEAL_MS[ctype]), r))
    cand.sort(key=lambda c: (c[0], c[1]))
    return [c[2] for c in cand]


def main():
    force = '--force' in sys.argv
    types = None
    if '--types' in sys.argv: types = sys.argv[sys.argv.index('--types') + 1].split(',')
    if types is None:
        try: types = sorted({c['type'] for c in json.loads((DATA / 'cues.json').read_text(encoding='utf-8'))['cues']})
        except Exception: types = list(QUERIES)
    types = [t for t in types if t in QUERIES]
    SFX.mkdir(parents=True, exist_ok=True); DATA.mkdir(exist_ok=True)
    mf = DATA / 'sfx_manifest.json'
    try: man = json.loads(mf.read_text(encoding='utf-8'))
    except Exception: man = {}
    blocked = False; got = 0
    for t in types:
        e = man.get(t)
        if e and (ROOT / e['file']).exists() and not force: got += 1; continue
        if blocked: continue
        done = False
        for q in QUERIES[t][0]:
            url = API + '?' + urllib.parse.urlencode({'q': q, 'category': 'sound_effect', 'license_type': 'commercial', 'page_size': 20, 'mature': 'false'})
            try: res = get_json(url).get('results', [])
            except PermissionError as ex: log('Openverse refused the request (', ex, ') -> using procedural sounds for the rest'); blocked = True; break
            except Exception as ex: log('Openverse not reachable (', type(ex).__name__, ') -> procedural fallback for', t); blocked = True; break
            for r in pick(res, t)[:4]:
                ext = '.' + (r.get('filetype') or Path(urllib.parse.urlparse(r['url']).path).suffix.lstrip('.') or 'mp3').lower().lstrip('.')
                dest = SFX / f'{t}{ext}'
                try: dur = download(r['url'], dest)
                except Exception:
                    if dest.exists(): dest.unlink()
                    continue
                lic = (r.get('license') or '').lower(); ver = r.get('license_version') or ''
                who = r.get('creator') or 'unknown'
                man[t] = {'file': f'assets/sfx/{dest.name}', 'title': r.get('title') or '', 'creator': who, 'license': f'{lic} {ver}'.strip(),
                          'source_url': r.get('foreign_landing_url') or r.get('url'), 'openverse_id': r.get('id'), 'query': q, 'duration_s': round(dur, 2),
                          'attribution': '' if lic in ('cc0', 'pdm') else f"\"{r.get('title') or 'sound'}\" by {who}, CC BY {ver}, via Openverse",
                          'fetched': datetime.date.today().isoformat()}
                log(f'{t}: {dest.name} ({lic}, {dur:.2f}s)'); got += 1; done = True; break
            if done: break
            time.sleep(1.0)
        if not done and not blocked: log(f'{t}: nothing suitable found -> procedural')
        time.sleep(1.0)
    mf.write_text(json.dumps(man, indent=2, ensure_ascii=False), encoding='utf-8')
    credits = [e['attribution'] for e in man.values() if e.get('attribution')]
    (DATA / 'sfx_credits.txt').write_text('\n'.join(credits) + ('\n' if credits else ''), encoding='utf-8')
    log(f'{got}/{len(types)} cue types have a real sample; the rest use procedural sounds.' + (f' Add data/sfx_credits.txt to the video description ({len(credits)} credit line(s)).' if credits else ''))


if __name__ == '__main__':
    try: main()
    except Exception as ex: log('skipped (', type(ex).__name__, ex, ') -> procedural sounds')
    sys.exit(0)
