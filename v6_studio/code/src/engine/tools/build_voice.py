import array, asyncio, inspect, json, re, subprocess, sys, wave
from pathlib import Path
import edge_tts

vid = sys.argv[1]
voice = sys.argv[2] if len(sys.argv) > 2 else "en-US-AndrewMultilingualNeural"

TONES = {
    "hook": ("+14%", "+4Hz"),
    "laugh": ("+10%", "+1Hz"),
    "limit": ("+6%", "-2Hz"),
    "idea": ("+8%", "+3Hz"),
    "reject": ("+8%", "-2Hz"),
    "actors": ("+10%", "-3Hz"),
    "greeter": ("+12%", "+3Hz"),
    "flip": ("+13%", "+4Hz"),
    "boom": ("+15%", "+5Hz"),
    "aha": ("+7%", "-1Hz"),
}

root = Path(__file__).resolve().parents[3]
vdir = root / "src" / "videos" / vid
pdir = root / "public" / vid
pdir.mkdir(parents=True, exist_ok=True)

scr_path = vdir / "script.txt"
raw_script = scr_path.read_text(encoding="utf-8").strip()
if re.match(r'^\[hook\]\s*(ever wonder|in 19|in nineteen|did you know|have you ever|today we|let\'s talk)', raw_script, re.I):
    raise SystemExit("HOOK GATE FAILED: [hook] must open MID-ACTION (no passive/history openers).")

beats = re.findall(r"\[(\w+)\]\s*([^\[]+)", raw_script)
wav_path = pdir / "voice.wav"
words_path = vdir / "words.json"
timeline_path = vdir / "timeline.ts"

sig = inspect.signature(edge_tts.Communicate.__init__)
has_boundary = "boundary" in sig.parameters

async def synth_beat(idx, name, text):
    rate, pitch = TONES.get(name, ("+10%", "+0Hz"))
    kw = {"rate": rate, "pitch": pitch}
    if has_boundary:
        kw["boundary"] = "WordBoundary"
    comm = edge_tts.Communicate(text.strip(), voice, **kw)
    mp3 = pdir / f"_b{idx}.mp3"
    bwav = pdir / f"_b{idx}.wav"
    words = []
    with mp3.open("wb") as f:
        async for chunk in comm.stream():
            if chunk["type"] == "audio":
                f.write(chunk["data"])
            elif chunk["type"] == "WordBoundary":
                s = round(chunk["offset"] / 1e7, 3)
                e = round((chunk["offset"] + chunk["duration"]) / 1e7, 3)
                words.append({"w": chunk["text"], "s": s, "e": e})
    subprocess.run(["ffmpeg", "-y", "-i", str(mp3), "-ar", "48000", "-ac", "1", "-c:a", "pcm_s16le", str(bwav)],
                   check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    mp3.unlink(missing_ok=True)
    return bwav, words

async def run_all():
    res = []
    for i, (name, txt) in enumerate(beats):
        res.append(await synth_beat(i, name, txt))
    return res

beat_data = asyncio.run(run_all())

sr = 48000
fade = int(sr * 0.0025)
out_pcm = array.array("h")
all_words = []
cuts = 0

def append_seg(dst, seg):
    if len(dst) >= fade and len(seg) >= fade:
        for k in range(fade):
            w = k / fade
            dst[len(dst) - fade + k] = int(dst[len(dst) - fade + k] * (1.0 - w) + seg[k] * w)
        dst.extend(seg[fade:])
    else:
        dst.extend(seg)

for bwav, words in beat_data:
    with wave.open(str(bwav), "rb") as wf:
        pcm = array.array("h")
        pcm.frombytes(wf.readframes(wf.getnframes()))
    bwav.unlink(missing_ok=True)
    if not words:
        continue
    base_t = len(out_pcm) / sr
    n = len(pcm)
    lead = max(0, int((words[0]["s"] - 0.035) * sr))
    cursor = lead
    cum_cut = lead / sr
    for i, wd in enumerate(words):
        ws = max(cursor, int(wd["s"] * sr))
        if i > 0:
            prev_end = int(words[i - 1]["e"] * sr)
            if (ws - prev_end) / sr > 0.15:
                ka = min(ws, prev_end + int(0.06 * sr))
                kb = max(ka, ws - int(0.05 * sr))
                if kb > ka:
                    append_seg(out_pcm, pcm[cursor:ka])
                    cum_cut += (kb - ka) / sr
                    cuts += 1
                    cursor = kb
        all_words.append({
            "w": wd["w"],
            "s": round(base_t + max(0.0, wd["s"] - cum_cut), 3),
            "e": round(base_t + max(0.0, wd["e"] - cum_cut), 3),
        })
    tail = min(n, int((words[-1]["e"] + 0.09) * sr))
    append_seg(out_pcm, pcm[cursor:tail])

raw_wav = pdir / "voice_stitched.wav"
with wave.open(str(raw_wav), "wb") as wf:
    wf.setnchannels(1); wf.setsampwidth(2); wf.setframerate(sr)
    wf.writeframes(out_pcm.tobytes())

subprocess.run(["ffmpeg", "-y", "-i", str(raw_wav), "-af", "loudnorm=I=-14.5:TP=-2.0:LRA=2.5",
                "-ar", "48000", "-ac", "1", "-c:a", "pcm_s16le", str(wav_path)],
               check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
raw_wav.unlink(missing_ok=True)
words_path.write_text(json.dumps(all_words, indent=2), encoding="utf-8")

subprocess.run([sys.executable, str(root / "src" / "engine" / "tools" / "timeline.py"),
                str(scr_path), str(words_path), str(wav_path), str(timeline_path)], check=True)
print(f"EXPRESSIVE STAGE 1 FROZEN: {voice} | dur={len(out_pcm)/sr:.2f}s | words={len(all_words)} | pauses_trimmed={cuts}")