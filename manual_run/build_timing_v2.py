import json, os, re, subprocess, sys, time, wave

with open("script.json", "r", encoding="utf-8") as f:
    script = json.load(f)

voice = script.get("voice", "en-US-AndrewNeural")
base_speed = float(script.get("speed", 0.98))
lead = float(script.get("lead", 0.02))
outro = float(script.get("outro", 0.02))
gap = float(script.get("gap", 0.14))
SAMPLE_RATE = 44100

os.makedirs("manual_run/tmp", exist_ok=True)
os.makedirs("manual_run/audio", exist_ok=True)

mp3_out = "manual_run/audio/voice_patience_v2.mp3"
vtt_out = "manual_run/audio/voice_patience_v2.vtt"

for p in (mp3_out, vtt_out):
    if os.path.exists(p):
        os.remove(p)

def ts_to_sec(ts):
    parts = ts.replace(",", ".").split(":")
    if len(parts) == 3:
        return int(parts[0]) * 3600 + int(parts[1]) * 60 + float(parts[2])
    return int(parts[0]) * 60 + float(parts[1])

def parse_vtt_words(vtt_path):
    words = []
    if not os.path.exists(vtt_path) or os.path.getsize(vtt_path) == 0:
        return words
    with open(vtt_path, "r", encoding="utf-8-sig") as f:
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
            words.append({"w": tok, "s": cs + k * step, "e": cs + (k + 1) * step})
    return words

def synth_line_with_retry(text, out_mp3, out_vtt, rate_str="-2%", max_attempts=5):
    for p in (out_mp3, out_vtt):
        if os.path.exists(p):
            os.remove(p)
    last_err = ""
    for attempt in range(1, max_attempts + 1):
        res = subprocess.run(
            [sys.executable, "-m", "edge_tts", "--voice", voice, f"--rate={rate_str}", "--text", text, "--write-media", out_mp3, "--write-subtitles", out_vtt],
            capture_output=True, text=True
        )
        if res.returncode == 0 and os.path.exists(out_mp3) and os.path.getsize(out_mp3) > 0:
            return
        last_err = res.stderr or res.stdout or "NoAudioReceived"
        time.sleep(0.8 * attempt)
    raise RuntimeError(f"edge-tts failed after {max_attempts} attempts: {last_err}")

lines_out = []
words_out = []
narration_frames = bytearray()
narration_frames.extend(b"\x00\x00" * int(lead * SAMPLE_RATE))

mp3_chunks = bytearray()
vtt_chunks = ["WEBVTT\n"]
cursor = lead

for i, item in enumerate(script["lines"]):
    line_mp3 = f"manual_run/tmp/line_{i:02d}.mp3"
    line_vtt = f"manual_run/tmp/line_{i:02d}.vtt"
    line_wav = f"manual_run/tmp/line_{i:02d}.wav"
    if os.path.exists(line_wav):
        os.remove(line_wav)

    line_speed = float(item.get("speed", base_speed))
    rate_pct = max(-15, min(15, round((line_speed - 1.0) * 100)))
    rate_str = f"{rate_pct:+d}%"
    line_gap = float(item.get("gap", gap))

    try:
        synth_line_with_retry(item["text"], line_mp3, line_vtt, rate_str=rate_str)
    except RuntimeError as exc:
        print(f"ERROR on line {i}: {exc}")
        sys.exit(1)

    with open(line_mp3, "rb") as mf:
        mp3_chunks.extend(mf.read())

    subprocess.run(
        ["ffmpeg", "-y", "-i", line_mp3, "-ar", str(SAMPLE_RATE), "-ac", "1", "-c:a", "pcm_s16le", line_wav],
        stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, check=True
    )

    with wave.open(line_wav, "rb") as lw:
        l_dur = lw.getnframes() / float(lw.getframerate())
        l_frames = lw.readframes(lw.getnframes())

    toks = parse_vtt_words(line_vtt)
    if not toks:
        print(f"ERROR on line {i}: empty VTT subtitles")
        sys.exit(1)

    # Trim dead leading/trailing silence around VTT bounds so seamless loops have no pause
    trim_s = max(0.0, toks[0]["s"] - 0.02)
    trim_e = min(l_dur, toks[-1]["e"] + 0.03)
    if trim_e > trim_s + 0.1:
        f0 = int(trim_s * SAMPLE_RATE) * 2
        f1 = int(trim_e * SAMPLE_RATE) * 2
        l_frames = l_frames[f0:f1]
        l_dur = len(l_frames) / 2.0 / SAMPLE_RATE
        for w in toks:
            w["s"] = max(0.0, w["s"] - trim_s)
            w["e"] = min(l_dur, max(w["s"] + 0.02, w["e"] - trim_s))

    start_t = round(cursor + toks[0]["s"], 4)
    end_t = round(cursor + toks[-1]["e"], 4)
    lines_out.append({"i": i, "text": item["text"], "start": start_t, "end": end_t})

    for w in toks:
        ws = round(cursor + w["s"], 4)
        we = round(cursor + w["e"], 4)
        words_out.append({"w": w["w"], "line": i, "s": ws, "e": we})
        s_h = int(ws // 3600)
        s_m = int((ws % 3600) // 60)
        s_s = ws % 60
        e_h = int(we // 3600)
        e_m = int((we % 3600) // 60)
        e_s = we % 60
        vtt_chunks.append(f"{s_h:02d}:{s_m:02d}:{s_s:06.3f} --> {e_h:02d}:{e_m:02d}:{e_s:06.3f}\n{w['w']}\n")

    narration_frames.extend(l_frames)
    cursor += l_dur
    if i < len(script["lines"]) - 1 and line_gap > 0:
        narration_frames.extend(b"\x00\x00" * int(line_gap * SAMPLE_RATE))
        cursor += line_gap
        time.sleep(0.2)

narration_frames.extend(b"\x00\x00" * int(outro * SAMPLE_RATE))
total_dur = round(cursor + outro, 4)

with open(mp3_out, "wb") as mf:
    mf.write(mp3_chunks)
with open(vtt_out, "w", encoding="utf-8") as vf:
    vf.write("\n".join(vtt_chunks))

with wave.open("data/narration.wav", "wb") as out_w:
    out_w.setnchannels(1)
    out_w.setsampwidth(2)
    out_w.setframerate(SAMPLE_RATE)
    out_w.writeframes(narration_frames)

with open("data/lines.json", "w", encoding="utf-8") as f:
    json.dump({"duration": total_dur, "lines": lines_out}, f, indent=2)

with open("data/words.json", "w", encoding="utf-8") as f:
    json.dump(words_out, f, indent=2)

print(f"OK: mp3={os.path.getsize(mp3_out)}B, vtt={os.path.getsize(vtt_out)}B, dur={total_dur:.2f}s, lines={len(lines_out)}, words={len(words_out)}")