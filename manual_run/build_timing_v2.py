import difflib, json, os, re, subprocess, sys, time, wave
import numpy as np

os.environ.setdefault("HF_HOME", r"D:\Roshan\PocketRules\models\hf_cache")
os.environ.setdefault("HF_HUB_DISABLE_SYMLINKS_WARNING", "1")
try:
    from faster_whisper import WhisperModel
    try:
        _WHISPER = WhisperModel("base.en", device="cpu", compute_type="int8", download_root=r"D:\Roshan\PocketRules\models\hf_cache", local_files_only=True)
    except Exception:
        _WHISPER = WhisperModel("base.en", device="cpu", compute_type="int8", download_root=r"D:\Roshan\PocketRules\models\hf_cache")
except Exception as _werr:
    _WHISPER = None
    print(f"WARN: faster-whisper unavailable ({_werr}); falling back to VTT timing.")

with open("script.json", "r", encoding="utf-8") as f:
    script = json.load(f)

voice = script.get("voice", "en-US-AndrewNeural")
penny_dialogue_on = False
speaker_voices = {"bill": voice}
if os.path.exists("data/characters.json"):
    try:
        with open("data/characters.json", "r", encoding="utf-8") as cf:
            _chars = json.load(cf).get("characters", {})
        penny_dialogue_on = bool(_chars.get("penny", {}).get("dialogue_enabled", False))
        if _chars.get("bill", {}).get("voice"):
            speaker_voices["bill"] = _chars["bill"]["voice"]
        if penny_dialogue_on and _chars.get("penny", {}).get("voice"):
            speaker_voices["penny"] = _chars["penny"]["voice"]
    except Exception:
        pass
if penny_dialogue_on and isinstance(script.get("speaker_voices"), dict):
    speaker_voices.update(script["speaker_voices"])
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

_NUM_WORDS = {
    "zero": 0, "one": 1, "two": 2, "three": 3, "four": 4, "five": 5,
    "six": 6, "seven": 7, "eight": 8, "nine": 9, "ten": 10,
    "eleven": 11, "twelve": 12, "thirteen": 13, "fourteen": 14, "fifteen": 15,
    "sixteen": 16, "seventeen": 17, "eighteen": 18, "nineteen": 19,
    "twenty": 20, "thirty": 30, "forty": 40, "fifty": 50,
    "sixty": 60, "seventy": 70, "eighty": 80, "ninety": 90,
}


def _expand_whisper_tokens(w_words):
    """Expand digits/symbols like '24' -> ['twenty','four'], '3%' -> ['three','percent'] so 1:1 matching with script words works."""
    inv_ones = {str(v): k for k, v in _NUM_WORDS.items()}
    out = []
    for item in w_words:
        raw = item["w"].strip()
        s, e = item["s"], max(item["s"] + 0.04, item["e"])
        low = raw.lower().strip(".,!?;:\"'")
        parts = []
        if low.endswith("%") and low[:-1].isdigit():
            n = int(low[:-1])
            parts.extend(_num_to_words(n) + ["percent"])
        elif low.startswith("$") and low[1:].isdigit():
            n = int(low[1:])
            parts.extend(_num_to_words(n) + ["dollars"])
        elif low.isdigit():
            parts.extend(_num_to_words(int(low)))
        elif "-" in low:
            parts.extend([p for p in low.split("-") if p])
        else:
            parts.append(low)
        if len(parts) <= 1:
            out.append({"w": parts[0] if parts else low, "s": s, "e": e})
        else:
            step = (e - s) / len(parts)
            for idx, p in enumerate(parts):
                out.append({"w": p, "s": s + idx * step, "e": s + (idx + 1) * step})
    return out


def _num_to_words(n):
    inv = {v: k for k, v in _NUM_WORDS.items()}
    if n in inv:
        return [inv[n]]
    if 20 < n < 100:
        return [inv[(n // 10) * 10], inv[n % 10]]
    return [str(n)]


def align_whisper_words(wav_path, expected_text):
    """Extract real acoustic word timestamps via faster-whisper and align to script tokens."""
    if _WHISPER is None:
        return []
    exp_toks = expected_text.split()
    if not exp_toks:
        return []
    raw = subprocess.check_output(
        ["ffmpeg", "-v", "error", "-i", wav_path, "-ar", "16000", "-ac", "1", "-f", "s16le", "-"],
        stderr=subprocess.DEVNULL,
    )
    audio = np.frombuffer(raw, dtype=np.int16).astype(np.float32) / 32768.0
    segs, _ = _WHISPER.transcribe(audio, language="en", word_timestamps=True, initial_prompt=expected_text, vad_filter=False)
    raw_words = []
    for seg in segs:
        for w in (seg.words or []):
            txt = (w.word or "").strip()
            if txt:
                raw_words.append({"w": txt, "s": float(w.start), "e": float(w.end)})
    w_words = _expand_whisper_tokens(raw_words)
    if not w_words:
        return []
    if len(w_words) == len(exp_toks):
        return [{"w": exp_toks[k], "s": w_words[k]["s"], "e": max(w_words[k]["s"] + 0.05, w_words[k]["e"])} for k in range(len(exp_toks))]

    nm = lambda s: re.sub(r"[^a-z0-9']+", "", s.lower())
    exp_nm = [nm(t) for t in exp_toks]
    w_nm   = [nm(w["w"]) for w in w_words]
    sm = difflib.SequenceMatcher(None, exp_nm, w_nm)
    mapped = [None] * len(exp_toks)
    for tag, i1, i2, j1, j2 in sm.get_opcodes():
        if tag == "equal":
            for off in range(i2 - i1):
                ww = w_words[j1 + off]
                mapped[i1 + off] = (ww["s"], max(ww["s"] + 0.05, ww["e"]))

    # Interpolate unmatched tokens with guaranteed positive duration & monotonic order
    t_min, t_max = w_words[0]["s"], max(w_words[-1]["e"], w_words[0]["s"] + 0.08 * len(exp_toks))
    for idx in range(len(mapped)):
        if mapped[idx] is not None:
            continue
        prev_i = next((p for p in range(idx - 1, -1, -1) if mapped[p] is not None), None)
        next_i = next((n for n in range(idx + 1, len(mapped)) if mapped[n] is not None), None)
        lo = mapped[prev_i][1] if prev_i is not None else t_min
        hi = mapped[next_i][0] if next_i is not None else t_max
        cnt = (next_i if next_i is not None else len(mapped)) - (prev_i + 1 if prev_i is not None else 0)
        span = max(0.06 * cnt, hi - lo)
        pos = idx - (prev_i + 1 if prev_i is not None else 0)
        s_t = lo + span * (pos / max(1, cnt))
        e_t = lo + span * ((pos + 1) / max(1, cnt))
        mapped[idx] = (s_t, max(s_t + 0.05, e_t))

    # Enforce strict monotonic non-overlapping progression
    out = []
    prev_end = 0.0
    for k in range(len(exp_toks)):
        s_t = max(prev_end, mapped[k][0])
        e_t = max(s_t + 0.05, mapped[k][1])
        prev_end = e_t
        out.append({"w": exp_toks[k], "s": s_t, "e": e_t})
    return out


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

def synth_line_with_retry(text, out_mp3, out_vtt, rate_str="-2%", max_attempts=5, line_voice=None):
    for p in (out_mp3, out_vtt):
        if os.path.exists(p):
            os.remove(p)
    use_voice = line_voice or voice
    last_err = ""
    for attempt in range(1, max_attempts + 1):
        try:
            res = subprocess.run(
                [sys.executable, "-m", "edge_tts", "--voice", use_voice, f"--rate={rate_str}", "--text", text, "--write-media", out_mp3, "--write-subtitles", out_vtt],
                capture_output=True, text=True, timeout=25
            )
            if res.returncode == 0 and os.path.exists(out_mp3) and os.path.getsize(out_mp3) > 0:
                return
            last_err = res.stderr or res.stdout or "NoAudioReceived"
        except subprocess.TimeoutExpired:
            last_err = "edge-tts timeout (25s)"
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

    line_speaker = (item.get("speaker") or "bill").strip().lower()
    line_voice = item.get("voice") or speaker_voices.get(line_speaker, voice)

    try:
        synth_line_with_retry(item["text"], line_mp3, line_vtt, rate_str=rate_str, line_voice=line_voice)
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

    toks = align_whisper_words(line_wav, item["text"])
    if not toks:
        toks = parse_vtt_words(line_vtt)
    if not toks:
        print(f"ERROR on line {i}: empty Whisper and VTT subtitles")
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