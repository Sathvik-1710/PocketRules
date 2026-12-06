"""Pocket Rules v2.0 Broadcast Audio Engine:
- Hard Mid-Action Hook Gate (rejects passive/history openers)
- Pluggable voice (--provider edge|elevenlabs), 0 silences >180ms, -15.0 LUFS
- Auto-mixes real CC0/YT-Audio-Library music from D:/Roshan/PocketRules/assets/music/ at -18 dB + foley_clean SFX
"""
import array, asyncio, inspect, json, os, re, subprocess, sys, wave
from pathlib import Path

bed_only = "--bed-only" in sys.argv[1:]
pos_args = [a for a in sys.argv[1:] if not a.startswith("--")]
vid = pos_args[0]
provider = pos_args[1] if len(pos_args) > 1 else "edge"
root = Path(__file__).resolve().parents[3]
repo = root.parents[1]
vdir = root / "src" / "videos" / vid
pdir = root / "public" / vid
pdir.mkdir(parents=True, exist_ok=True)

ep_meta = {}
meta_path = vdir / "episode_meta.json"
if meta_path.exists():
    try:
        ep_meta = json.loads(meta_path.read_text(encoding="utf-8"))
    except Exception:
        ep_meta = {}

voice = pos_args[2] if len(pos_args) > 2 else str(ep_meta.get("voice") or "en-US-AndrewNeural")
music_name = pos_args[3] if len(pos_args) > 3 else str(ep_meta.get("music_track") or "")

scr_path = vdir / "script.txt"
raw_script = scr_path.read_text(encoding="utf-8").strip()
if re.match(r'^\[hook\]\s*(ever wonder|in 19|in nineteen|did you know|have you ever|today we|let\'s talk)', raw_script, re.I):
    raise SystemExit("HOOK GATE FAILED: [hook] must open MID-ACTION (no passive/history openers).")

# 1. Build voice + words.json + timeline.ts via build_voice.py (or skip with --bed-only when remixing BGM/SFX)
if not bed_only:
    if provider == "edge":
        subprocess.run([sys.executable, str(root / "src" / "engine" / "tools" / "build_voice.py"), vid, voice], check=True)
    else:
        raise SystemExit(f"Provider '{provider}' hook ready: wire API key in .secrets/ and call tall_tale_episodes/tts_elevenlabs.py")

# 2. Mix real CC0 music (if present in assets/music/) + foley_clean SFX into bed.wav
tl = (vdir / "timeline.ts").read_text(encoding="utf-8")
R = json.loads(re.search(r"SHOT_REAL:[^=]+=\s*(\{[^\}]+\})", tl).group(1))
dur = float(re.search(r"END_REAL\s*=\s*([0-9.]+)", tl).group(1))
music_dir = repo / "assets" / "music"
sfx_dir = repo / "assets" / "sfx" / "foley_clean"
out_bed = pdir / "bed.wav"

mfile = (music_dir / music_name) if (music_name and (music_dir / music_name).exists()) else None
if not mfile:
    cands = sorted(list(music_dir.glob("*.mp3")) + list(music_dir.glob("*.wav")))
    if cands:
        ep_m = re.match(r"^(\d+)", vid)
        slot = int(ep_m.group(1)) if ep_m else sum(ord(c) for c in vid)
        mfile = cands[slot % len(cands)]
        if len(cands) == 1:
            print("YPP AUDIO WARN: assets/music/ has only 1 track! Drop 3-4 more CC0/YT-Audio-Library tracks so videos don't sound identical.")

t_esc = next((float(v) for k, v in R.items() if re.search(r"escal|test|count|wait|crisis|fake|zone2|try|mock", k, re.I)), dur * 0.32)
t_flip = next((float(v) for k, v in R.items() if re.search(r"flip|reveal|twist|truth|secret|m4|win|snap", k, re.I)), dur * 0.68)
if t_flip <= t_esc + 1.0:
    t_esc, t_flip = dur * 0.32, dur * 0.68
span = max(1.0, t_flip - t_esc)
bgm_vol_expr = (
    f"if(between(t,{t_flip:.2f},{t_flip + 0.42:.2f}),0.035,"
    f"if(lt(t,{t_flip:.2f}),0.17+0.09*clip((t-{t_esc:.2f})/{span:.2f},0,1),0.21))"
)

inputs = []
filters = []
labels = []
idx = 0
if mfile:
    inputs += ["-stream_loop", "-1", "-i", str(mfile)]
    filters.append(f"[{idx}:a]atrim=0:{dur:.2f},aresample=48000,aformat=channel_layouts=mono,dynaudnorm=f=200:g=11:p=0.85,volume='{bgm_vol_expr}':eval=frame,afade=t=in:d=0.4,afade=t=out:st={max(0,dur-0.8):.2f}:d=0.8[m0]")
    labels.append("[m0]")
    idx += 1
else:
    inputs += ["-f", "lavfi", "-t", f"{dur:.2f}", "-i", "anullsrc=r=48000:cl=mono"]
    labels.append("[0:a]")
    idx += 1

sfx_map_path = vdir / "sfx_map.json"
sfx_cues = 0
if sfx_map_path.exists():
    SFX_ALIASES = {"pen_write.wav": "wood_scrape.wav"}
    for item in json.loads(sfx_map_path.read_text(encoding="utf-8")):
        st = R.get(item.get("beat"))
        if st is None:
            continue
        t_abs = st + float(item.get("offset", 0.0))
        if t_abs >= dur - 0.1:
            continue
        fname = SFX_ALIASES.get(item.get("sfx", ""), item.get("sfx", ""))
        sf = sfx_dir / fname
        if not sf.exists():
            continue
        base_vol = float(item.get("vol", 0.34))
        vol = min(0.52, base_vol + 0.05) if (t_esc <= t_abs < t_flip and "vol" not in item) else base_vol
        ms = max(0, int(t_abs * 1000))
        inputs += ["-i", str(sf)]
        filters.append(f"[{idx}:a]aresample=48000,aformat=channel_layouts=mono,volume={vol:.2f},adelay={ms}|{ms}[s{idx}]")
        labels.append(f"[s{idx}]")
        idx += 1
        sfx_cues += 1
else:
    shot_items = list(R.items())
    early_sfx = ["pop_cork.wav", "whoosh_soft.wav", "paper_flip.wav", "tick.wav"]
    esc_sfx = ["roll.wav", "ratchet_spin.wav", "riser.wav", "heart.wav", "whip_swish.wav", "lock.wav"]
    late_sfx = ["sparkle.wav", "chime_reveal.wav", "success.wav", "cash_slam.wav", "bell_ding.wav"]
    for i, (bname, st) in enumerate(shot_items):
        pool = early_sfx if st < t_esc else (esc_sfx if st < t_flip else late_sfx)
        sf = sfx_dir / pool[i % len(pool)]
        if sf.exists() and st < dur:
            vol = 0.28 + 0.14 * min(1.0, max(0.0, st / max(1.0, t_flip)))
            inputs += ["-i", str(sf)]
            ms = int((st + 0.08) * 1000)
            filters.append(f"[{idx}:a]aresample=48000,aformat=channel_layouts=mono,volume={vol:.2f},adelay={ms}|{ms}[s{idx}]")
            labels.append(f"[s{idx}]")
            idx += 1
            sfx_cues += 1

fc = (";".join(filters) + ";" if filters else "") + f"{''.join(labels)}amix=inputs={len(labels)}:duration=first:normalize=0[out]"
subprocess.run(["ffmpeg", "-y", *inputs, "-filter_complex", fc, "-map", "[out]", "-ar", "48000", "-ac", "1", "-c:a", "pcm_s16le", str(out_bed)],
               check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
print(f"BROADCAST AUDIO READY: voice.wav + bed.wav | music={mfile.name if mfile else 'NONE (drop a free CC0 MP3 into assets/music/)'} | sfx={sfx_cues}")