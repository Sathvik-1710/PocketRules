import array, json, math, re, subprocess, sys, wave
from pathlib import Path

vid = sys.argv[1]
root = Path(__file__).resolve().parents[3]
sfx_dir = root.parents[1] / "assets" / "sfx" / "foley_clean"
tl = (root / "src" / "videos" / vid / "timeline.ts").read_text(encoding="utf-8")
R = json.loads(re.search(r"SHOT_REAL:[^=]+=\s*(\{[^\}]+\})", tl).group(1))
dur = float(re.search(r"END_REAL\s*=\s*([0-9.]+)", tl).group(1))
music_wav = root / "public" / vid / "_music.wav"
out_wav = root / "public" / vid / "bed.wav"

# Generate warm plucked pizzicato storytelling groove (116 BPM, C-Am-F-G playful bounce)
sr = 48000
n_tot = int(dur * sr)
buf = [0.0] * n_tot
step = 60.0 / 116.0 / 2.0  # eighth-note steps
bass_seq = [130.81, 0, 196.00, 0, 110.00, 0, 164.81, 0, 174.61, 0, 220.00, 0, 196.00, 0, 146.83, 0]
pizz_seq = [523.25, 659.25, 783.99, 659.25, 440.00, 523.25, 659.25, 523.25,
            349.23, 440.00, 523.25, 440.00, 392.00, 493.88, 587.33, 493.88]

def add_pluck(t0, freq, amp, decay):
    if freq <= 0: return
    i0 = int(t0 * sr)
    ln = min(int(0.45 * sr), n_tot - i0)
    if ln <= 0: return
    for k in range(ln):
        tt = k / sr
        env = math.exp(-tt * decay) * min(1.0, tt / 0.004)
        v = (math.sin(2 * math.pi * freq * tt) + 0.35 * math.sin(4 * math.pi * freq * tt)) * env * amp
        buf[i0 + k] += v

t = 0.0
si = 0
while t < dur - 0.1:
    add_pluck(t, bass_seq[si % 16], 0.085, 7.5)
    if si % 2 == 1 or si % 4 == 0:
        add_pluck(t, pizz_seq[si % 16], 0.048, 12.0)
    t += step
    si += 1

pcm = array.array("h", (max(-32000, min(32000, int(x * 32767))) for x in buf))
with wave.open(str(music_wav), "wb") as wf:
    wf.setnchannels(1); wf.setsampwidth(2); wf.setframerate(sr)
    wf.writeframes(pcm.tobytes())

cues = [
    (0.10, "pop_cork.wav", 0.32),
    (R.get("hook", 0) + 2.2, "whip_swish.wav", 0.38),
    (R.get("laugh", 5), "whoosh.wav", 0.34),
    (R.get("limit", 11) + 0.5, "stamp_thud.wav", 0.34),
    (R.get("idea", 18) + 1.2, "chime_reveal.wav", 0.42),
    (R.get("reject", 24) + 2.0, "buzz_wrong.wav", 0.34),
    (R.get("actors", 31), "finger_snap.wav", 0.36),
    (R.get("actors", 31) + 2.1, "whip_swish.wav", 0.38),
    (R.get("greeter", 38), "bell_shop.wav", 0.36),
    (R.get("flip", 43), "pop_cork.wav", 0.34),
    (R.get("boom", 49) + 0.15, "cash_slam.wav", 0.40),
    (R.get("boom", 49) + 0.65, "coins.wav", 0.40),
    (R.get("aha", 55), "whoosh_soft.wav", 0.34),
    (R.get("aha", 55) + 2.8, "bell_ding.wav", 0.30),
]

inputs = ["-i", str(music_wav)]
filters = ["[0:a]lowpass=f=2400,volume=0.95[m0]"]
labels = ["[m0]"]
idx = 1
for ct, name, vol in cues:
    p = sfx_dir / name
    if p.exists() and ct < dur:
        inputs += ["-i", str(p)]
        ms = int(ct * 1000)
        filters.append(f"[{idx}:a]aresample=48000,aformat=channel_layouts=mono,volume={vol},adelay={ms}|{ms}[s{idx}]")
        labels.append(f"[s{idx}]")
        idx += 1

fc = ";".join(filters) + f";{''.join(labels)}amix=inputs={len(labels)}:duration=first:normalize=0[out]"
subprocess.run(["ffmpeg", "-y", *inputs, "-filter_complex", fc, "-map", "[out]", "-ar", "48000", "-ac", "1", "-c:a", "pcm_s16le", str(out_wav)],
               check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
music_wav.unlink(missing_ok=True)
print(f"MUSIC + SFX BED READY: {out_wav.name} (116 BPM pizzicato + {idx-1} foley cues, {dur:.2f}s)")