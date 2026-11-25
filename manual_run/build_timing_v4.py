import json, math, os, re, subprocess, wave

with open("script.json", "r", encoding="utf-8") as f:
    script = json.load(f)

voice = script.get("voice", "en-US-AndrewNeural")
lead = float(script.get("lead", 0.12))
outro = float(script.get("outro", 0.12))
SAMPLE_RATE = 44100

os.makedirs("manual_run/tmp", exist_ok=True)
os.makedirs("manual_run/audio", exist_ok=True)

full_spoken = " ".join(l["text"] for l in script["lines"])
mp3_out = "manual_run/audio/voice_house_trap_v4.mp3"
vtt_out = "manual_run/audio/voice_house_trap_v4.vtt"

res = subprocess.run(
    ["edge-tts", "--voice", voice, "--rate=-2%", "--text", full_spoken, "--write-media", mp3_out, "--write-subtitles", vtt_out],
    capture_output=True, text=True
)

wav_tmp = "manual_run/tmp/voice_v4_raw.wav"
if res.returncode == 0 and os.path.exists(mp3_out) and os.path.getsize(mp3_out) > 0:
    subprocess.run(
        ["ffmpeg", "-y", "-i", mp3_out, "-ar", str(SAMPLE_RATE), "-ac", "1", "-c:a", "pcm_s16le", wav_tmp],
        stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, check=True
    )
    with wave.open(wav_tmp, "rb") as w:
        audio_dur = w.getnframes() / float(w.getframerate())
        audio_frames = w.readframes(w.getnframes())
else:
    print("edge-tts CLI unavailable/throttled; generating timed placeholder WAV...")
    est_dur = max(17.0, sum(len(l["text"].split()) for l in script["lines"]) / 2.25)
    n_samples = int(est_dur * SAMPLE_RATE)
    buf = bytearray()
    for n in range(n_samples):
        t = n / SAMPLE_RATE
        val = int(100 * math.sin(2 * math.pi * 110 * t) * (0.5 + 0.5 * math.sin(2 * math.pi * 0.65 * t)))
        buf.extend(val.to_bytes(2, "little", signed=True))
    audio_dur = est_dur
    audio_frames = bytes(buf)

def ts_to_sec(ts):
    parts = ts.replace(",", ".").split(":")
    if len(parts) == 3:
        return int(parts[0]) * 3600 + int(parts[1]) * 60 + float(parts[2])
    return int(parts[0]) * 60 + float(parts[1])

raw_words = []
if os.path.exists(vtt_out) and os.path.getsize(vtt_out) > 0:
    with open(vtt_out, "r", encoding="utf-8-sig") as f:
        blocks = re.split(r"\r?\n\r?\n", f.read().strip())
    for b in blocks:
        m = re.search(r"(\d{2}:\d{2}:\d{2}[.,]\d{3})\s*-->\s*(\d{2}:\d{2}:\d{2}[.,]\d{3})", b)
        if not m:
            continue
        cs, ce = ts_to_sec(m.group(1)), ts_to_sec(m.group(2))
        txt_lines = [ln.strip() for ln in b.splitlines() if ln.strip() and "-->" not in ln and not ln.strip().isdigit() and ln.strip() != "WEBVTT"]
        toks = " ".join(txt_lines).split()
        if not toks:
            continue
        step = max(0.01, (ce - cs) / len(toks))
        for k, tok in enumerate(toks):
            raw_words.append({"w": tok, "s": cs + k * step, "e": cs + (k + 1) * step})

if not raw_words:
    all_toks = full_spoken.split()
    step = audio_dur / max(1, len(all_toks))
    raw_words = [{"w": t, "s": i * step, "e": (i + 1) * step} for i, t in enumerate(all_toks)]

lines_out = []
words_out = []
idx = 0
total_raw = len(raw_words)

for i, item in enumerate(script["lines"]):
    count = max(1, len(item["text"].split()))
    slice_w = raw_words[idx : min(total_raw, idx + count)] if i < len(script["lines"]) - 1 else raw_words[idx:]
    idx += len(slice_w)
    if not slice_w:
        prev_e = lines_out[-1]["end"] - lead if lines_out else 0.0
        slice_w = [{"w": t, "s": prev_e, "e": prev_e + 0.12} for t in item["text"].split()]
    start_t = round(lead + slice_w[0]["s"], 4)
    end_t = round(lead + slice_w[-1]["e"], 4)
    lines_out.append({"i": i, "text": item["text"], "start": start_t, "end": end_t})
    for w in slice_w:
        words_out.append({"w": w["w"], "line": i, "s": round(lead + w["s"], 4), "e": round(lead + w["e"], 4)})

total_dur = round(lead + audio_dur + outro, 4)
all_frames = bytearray()
all_frames.extend(b"\x00\x00" * int(lead * SAMPLE_RATE))
all_frames.extend(audio_frames)
all_frames.extend(b"\x00\x00" * int(outro * SAMPLE_RATE))

with wave.open("data/narration.wav", "wb") as out_w:
    out_w.setnchannels(1)
    out_w.setsampwidth(2)
    out_w.setframerate(SAMPLE_RATE)
    out_w.writeframes(all_frames)

with open("data/lines.json", "w", encoding="utf-8") as f:
    json.dump({"duration": total_dur, "lines": lines_out}, f, indent=2)

with open("data/words.json", "w", encoding="utf-8") as f:
    json.dump(words_out, f, indent=2)

print(f"Built v4 narration.wav ({total_dur:.2f}s), lines.json ({len(lines_out)} lines), words.json ({len(words_out)} words)")