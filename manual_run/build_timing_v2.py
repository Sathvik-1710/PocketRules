import asyncio, difflib, json, os, re, subprocess, sys, time, wave
import edge_tts
import numpy as np

os.environ.setdefault("HF_HOME", r"D:\Roshan\PocketRules\models\hf_cache")
os.environ.setdefault("HF_HUB_DISABLE_SYMLINKS_WARNING", "1")
_WHISPER = None


def _get_whisper():
    global _WHISPER
    if _WHISPER is not None:
        return _WHISPER
    try:
        from faster_whisper import WhisperModel
        try:
            _WHISPER = WhisperModel("base.en", device="cpu", compute_type="int8", download_root=r"D:\Roshan\PocketRules\models\hf_cache", local_files_only=True)
        except Exception:
            _WHISPER = WhisperModel("base.en", device="cpu", compute_type="int8", download_root=r"D:\Roshan\PocketRules\models\hf_cache")
    except Exception as _werr:
        print(f"WARN: faster-whisper unavailable ({_werr}); falling back to VTT/proportional timing.")
        _WHISPER = False
    return _WHISPER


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
        if not script.get("voice") and _chars.get("bill", {}).get("voice"):
            speaker_voices["bill"] = _chars["bill"]["voice"]
        if penny_dialogue_on and _chars.get("penny", {}).get("voice"):
            speaker_voices["penny"] = _chars["penny"]["voice"]
    except Exception:
        pass
if penny_dialogue_on and isinstance(script.get("speaker_voices"), dict):
    speaker_voices.update(script["speaker_voices"])

base_speed = float(script.get("speed", 0.98))
raw_pitch = script.get("pitch")
if not raw_pitch and str(script.get("voice_style", "")).strip().lower() == "harvey":
    raw_pitch = "-4Hz"
base_pitch = str(raw_pitch or "+0Hz").strip()
if not re.match(r"^[+-]\d+Hz$", base_pitch):
    base_pitch = "+0Hz"

lead = float(script.get("lead", 0.02))
outro = float(script.get("outro", 0.02))
gap = float(script.get("gap", 0.14))
SAMPLE_RATE = 44100
MIN_WORD_DUR = 0.05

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


def _num_to_words(n):
    inv = {v: k for k, v in _NUM_WORDS.items()}
    if n in inv:
        return [inv[n]]
    if 20 < n < 100:
        return [inv[(n // 10) * 10], inv[n % 10]]
    if 100 <= n < 1000:
        head = [inv[n // 100], "hundred"]
        return head + (_num_to_words(n % 100) if n % 100 else [])
    return [str(n)]


def _expand_whisper_tokens(w_words):
    """Expand digits/symbols like '24' -> ['twenty','four'], '3%' -> ['three','percent'] for 1:1 matching."""
    out = []
    for item in w_words:
        raw = item["w"].strip()
        s, e = item["s"], max(item["s"] + 0.04, item["e"])
        low = raw.lower().strip(".,!?;:\"'").replace(",", "")
        parts = []
        if low.endswith("%") and low[:-1].isdigit():
            parts.extend(_num_to_words(int(low[:-1])) + ["percent"])
        elif low.startswith("$") and low[1:].isdigit():
            parts.extend(_num_to_words(int(low[1:])) + ["dollars"])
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


def _syllable_weights(toks):
    weights = []
    for k_idx, w in enumerate(toks):
        core = w.strip(".,!?;:\"'()-")
        syl = max(1, len(re.findall(r"[aeiouy]+", core.lower())))
        base_w = max(1.5, len(core) * 0.65 + syl * 1.4)
        punc_w = (
            1.8 if (k_idx < len(toks) - 1 and w.endswith((",", ";", ":")))
            else (2.4 if (k_idx < len(toks) - 1 and w.endswith((".", "!", "?"))) else 0.0)
        )
        weights.append(base_w + punc_w)
    return weights


def _alloc_weighted(exp_toks, start_s, end_s):
    if not exp_toks:
        return []
    weights = _syllable_weights(exp_toks)
    tot_w = sum(weights) or 1.0
    span = max(MIN_WORD_DUR * len(exp_toks), float(end_s) - float(start_s))
    acc = 0.0
    out = []
    for k_idx, tok in enumerate(exp_toks):
        s_t = float(start_s) + (acc / tot_w) * span
        acc += weights[k_idx]
        e_t = float(start_s) + (acc / tot_w) * span
        out.append({"w": tok, "s": s_t, "e": max(s_t + MIN_WORD_DUR, e_t)})
    return out


def _enforce_monotonic_min_dur(toks, max_end, min_dur=MIN_WORD_DUR):
    if not toks:
        return toks
    prev_e = 0.0
    for t in toks:
        s_t = max(prev_e, float(t["s"]))
        e_t = max(s_t + min_dur, float(t["e"]))
        t["s"], t["e"] = s_t, e_t
        prev_e = e_t
    limit = max(float(max_end), len(toks) * min_dur + 0.02)
    if toks[-1]["e"] > limit:
        toks[-1]["e"] = limit
        for idx in range(len(toks) - 1, -1, -1):
            if toks[idx]["e"] - toks[idx]["s"] < min_dur:
                toks[idx]["s"] = max(0.0, toks[idx]["e"] - min_dur)
            if idx > 0 and toks[idx - 1]["e"] > toks[idx]["s"]:
                toks[idx - 1]["e"] = toks[idx]["s"]
    return toks


def _merge_wb_decimals(wb_toks):
    """Merge split decimal tokens like ['14', '.', '99'] into ['1499'] cleanly before matching."""
    merged = []
    i = 0
    while i < len(wb_toks):
        cur = wb_toks[i]
        if (
            i + 2 < len(wb_toks)
            and wb_toks[i + 1]["w"].strip() == "."
            and re.search(r"\d$", cur["w"])
            and re.match(r"^\d+$", wb_toks[i + 2]["w"].strip())
        ):
            merged.append({"w": cur["w"] + wb_toks[i + 2]["w"].strip(), "s": cur["s"], "e": wb_toks[i + 2]["e"]})
            i += 3
            continue
        if re.sub(r"[^a-zA-Z0-9']+", "", cur["w"]):
            merged.append(cur)
        i += 1
    return merged


def _align_source_tokens(src_toks, exp_toks, start_s, end_s, fallback_toks=None):
    """Map source timing tokens 1:1 onto exp_toks with weighted interpolation for gaps."""
    if not exp_toks:
        return [], 0.0
    if not src_toks:
        fb = fallback_toks if fallback_toks else _alloc_weighted(exp_toks, start_s, end_s)
        return fb, 0.0

    nm = lambda s: re.sub(r"[^a-z0-9']+", "", s.lower())
    exp_nm = [nm(t) for t in exp_toks]
    src_nm = [nm(w["w"]) for w in src_toks]
    sm = difflib.SequenceMatcher(None, exp_nm, src_nm)
    mapped = [None] * len(exp_toks)
    matched_cnt = 0
    for tag, i1, i2, j1, j2 in sm.get_opcodes():
        if tag == "equal":
            for off in range(i2 - i1):
                ww = src_toks[j1 + off]
                mapped[i1 + off] = (ww["s"], max(ww["s"] + MIN_WORD_DUR, ww["e"]))
                matched_cnt += 1

    cov = matched_cnt / max(1, len(exp_toks))
    if len(src_toks) == len(exp_toks) and cov >= 0.85:
        out = [
            {"w": exp_toks[k], "s": src_toks[k]["s"], "e": max(src_toks[k]["s"] + MIN_WORD_DUR, src_toks[k]["e"])}
            for k in range(len(exp_toks))
        ]
        return _enforce_monotonic_min_dur(out, end_s), 1.0

    t_min = float(start_s)
    t_max = max(float(end_s), t_min + MIN_WORD_DUR * len(exp_toks))
    idx = 0
    while idx < len(mapped):
        if mapped[idx] is not None:
            idx += 1
            continue
        r0 = idx
        while idx < len(mapped) and mapped[idx] is None:
            idx += 1
        r1 = idx
        lo = mapped[r0 - 1][1] if r0 > 0 else t_min
        hi = mapped[r1][0] if r1 < len(mapped) else t_max
        if fallback_toks and len(fallback_toks) == len(exp_toks):
            fb_slice = fallback_toks[r0:r1]
            if fb_slice[0]["s"] >= lo - 0.05 and fb_slice[-1]["e"] <= hi + 0.05:
                for off, ft in enumerate(fb_slice):
                    mapped[r0 + off] = (max(lo, ft["s"]), max(lo + MIN_WORD_DUR, ft["e"]))
                continue
        alloc = _alloc_weighted(exp_toks[r0:r1], lo, max(lo + MIN_WORD_DUR * (r1 - r0), hi))
        for off, at in enumerate(alloc):
            mapped[r0 + off] = (at["s"], at["e"])

    out = [{"w": exp_toks[k], "s": mapped[k][0], "e": mapped[k][1]} for k in range(len(exp_toks))]
    return _enforce_monotonic_min_dur(out, end_s), cov


def measure_and_trim_wav(raw_wav, out_wav, min_release_tail=0.20, max_lead_trim=0.15, silence_db=-45.0, fade_ms=15.0):
    """Trim only true acoustic silence (< -45 dB, capped at 0.15s), preserve +0.20s tail, apply 15ms cosine fades."""
    with wave.open(raw_wav, "rb") as lw:
        sr = lw.getframerate()
        n_frames = lw.getnframes()
        raw_bytes = lw.readframes(n_frames)
    samples = np.frombuffer(raw_bytes, dtype=np.int16).astype(np.float32) / 32768.0
    l_dur = len(samples) / float(sr)
    amp_thr = 10.0 ** (silence_db / 20.0)
    nz = np.where(np.abs(samples) > amp_thr)[0]
    if len(nz) > 0:
        first_active_s = float(nz[0]) / sr
        last_active_s = float(nz[-1]) / sr
        # CRITICAL BUG GUARD: never trim start from Whisper timestamps; trim only true acoustic silence <= 0.15s
        trim_s = min(max_lead_trim, max(0.0, first_active_s - 0.02))
        trim_e = min(l_dur, last_active_s + min_release_tail)
    else:
        first_active_s, last_active_s = 0.0, l_dur
        trim_s, trim_e = 0.0, l_dur

    if trim_e <= trim_s + 0.1:
        trim_s, trim_e = 0.0, l_dur

    f0 = int(round(trim_s * sr))
    f1 = min(len(samples), max(f0 + 1, int(round(trim_e * sr))))
    seg = samples[f0:f1].copy()

    cur_tail = (f1 / float(sr)) - last_active_s if len(nz) > 0 else min_release_tail
    extra_tail_n = max(0, int(round((min_release_tail - cur_tail) * sr)))
    if extra_tail_n > 0:
        seg = np.concatenate([seg, np.zeros(extra_tail_n, dtype=np.float32)])

    fade_n = min(int(round((fade_ms / 1000.0) * sr)), len(seg) // 4)
    if fade_n > 0:
        t_fade = np.linspace(0.0, np.pi, fade_n, endpoint=False, dtype=np.float32)
        seg[:fade_n] *= 0.5 * (1.0 - np.cos(t_fade))
        seg[-fade_n:] *= 0.5 * (1.0 + np.cos(t_fade))

    pcm_i16 = np.clip(np.round(seg * 32767.0), -32768, 32767).astype(np.int16)
    l_frames = pcm_i16.tobytes()
    t_dur = len(pcm_i16) / float(sr)
    with wave.open(out_wav, "wb") as ow:
        ow.setnchannels(1)
        ow.setsampwidth(2)
        ow.setframerate(sr)
        ow.writeframes(l_frames)

    speech_on = max(0.0, first_active_s - trim_s)
    speech_off = min(t_dur, max(speech_on + 0.1, last_active_s - trim_s))
    return l_frames, t_dur, trim_s, trim_e, speech_on, speech_off


def parse_vtt_words(vtt_path, shift_s=0.0, max_dur=None):
    words = []
    if not os.path.exists(vtt_path) or os.path.getsize(vtt_path) == 0:
        return words
    with open(vtt_path, "r", encoding="utf-8-sig") as f:
        blocks = re.split(r"\r?\n\r?\n", f.read().strip())
    for b in blocks:
        lines = b.splitlines()
        ts_idx = next((idx for idx, ln in enumerate(lines) if "-->" in ln), None)
        if ts_idx is None:
            continue
        m = re.search(r"(\d{2}:\d{2}:\d{2}[.,]\d{3})\s*-->\s*(\d{2}:\d{2}:\d{2}[.,]\d{3})", lines[ts_idx])
        if not m:
            continue
        cs = max(0.0, ts_to_sec(m.group(1)) - shift_s)
        ce = max(cs + MIN_WORD_DUR, ts_to_sec(m.group(2)) - shift_s)
        if max_dur is not None:
            cs = min(cs, max(0.0, max_dur - MIN_WORD_DUR))
            ce = min(ce, max_dur)
        txt_lines = [ln.strip() for ln in lines[ts_idx + 1:] if ln.strip() and ln.strip() != "WEBVTT"]
        toks = " ".join(txt_lines).split()
        if not toks:
            continue
        words.extend(_alloc_weighted(toks, cs, ce))
    return words


def align_whisper_words(wav_path, expected_text, speech_on=0.0, speech_off=None, vtt_fallback=None):
    """Extract acoustic word timestamps via faster-whisper; fall back safely if Whisper misses early words."""
    exp_toks = expected_text.split()
    if not exp_toks:
        return [], "empty"
    end_bound = speech_off if speech_off is not None else max(0.1, len(exp_toks) * 0.35)
    wh = _get_whisper()
    if not wh:
        if vtt_fallback:
            return vtt_fallback, "vtt"
        return _alloc_weighted(exp_toks, speech_on, end_bound), "proportional"

    raw = subprocess.check_output(
        ["ffmpeg", "-v", "error", "-i", wav_path, "-ar", "16000", "-ac", "1", "-f", "s16le", "-"],
        stderr=subprocess.DEVNULL,
    )
    audio = np.frombuffer(raw, dtype=np.int16).astype(np.float32) / 32768.0
    segs, _ = wh.transcribe(audio, language="en", word_timestamps=True, initial_prompt=expected_text, vad_filter=False)
    raw_words = []
    for seg in segs:
        for w in (seg.words or []):
            txt = (w.word or "").strip()
            if txt:
                raw_words.append({"w": txt, "s": float(w.start), "e": float(w.end)})
    w_words = _expand_whisper_tokens(raw_words)
    if not w_words:
        if vtt_fallback:
            return vtt_fallback, "vtt (whisper empty)"
        return _alloc_weighted(exp_toks, speech_on, end_bound), "proportional (whisper empty)"

    aligned, coverage = _align_source_tokens(w_words, exp_toks, speech_on, end_bound, fallback_toks=vtt_fallback)
    nm = lambda s: re.sub(r"[^a-z0-9']+", "", s.lower())
    exp_nm = [nm(t) for t in exp_toks]
    w_nm = [nm(w["w"]) for w in w_words]
    sm = difflib.SequenceMatcher(None, exp_nm, w_nm)
    matched = [None] * len(exp_toks)
    for tag, i1, i2, j1, j2 in sm.get_opcodes():
        if tag == "equal":
            for off in range(i2 - i1):
                matched[i1 + off] = (w_words[j1 + off]["s"], w_words[j1 + off]["e"])
    first_matched = next((idx for idx, val in enumerate(matched) if val is not None), None)
    last_matched = next((idx for idx in range(len(matched) - 1, -1, -1) if matched[idx] is not None), None)
    missed_opening = (
        first_matched is None
        or first_matched > 3
        or w_words[0]["s"] > speech_on + 0.70
        or matched[first_matched][0] > speech_on + 0.90
    )
    missed_ending = (
        last_matched is None
        or last_matched < len(exp_toks) - 4
        or matched[last_matched][1] < end_bound - 1.50
    )
    if missed_opening or missed_ending or coverage < 0.55:
        print(
            f"WARN: Whisper alignment guarded (first={first_matched}, last={last_matched}/{len(exp_toks)}, "
            f"w0_s={w_words[0]['s']:.2f}s vs onset={speech_on:.2f}s, cov={coverage:.0%}); "
            f"falling back to {'VTT' if vtt_fallback else 'proportional'}."
        )
        if vtt_fallback:
            return vtt_fallback, "vtt (whisper-guard)"
        return _alloc_weighted(exp_toks, speech_on, end_bound), "proportional (whisper-guard)"

    return aligned, f"whisper (cov={coverage:.0%})"


async def _synth_once_async(text, out_mp3, out_vtt, use_voice, rate_str, pitch_str, boundary="WordBoundary"):
    comm = edge_tts.Communicate(text, use_voice, rate=rate_str, pitch=pitch_str, boundary=boundary)
    submaker = edge_tts.SubMaker()
    with open(out_mp3, "wb") as mf:
        async for ch in comm.stream():
            if ch["type"] == "audio":
                mf.write(ch["data"])
            elif ch["type"] in ("WordBoundary", "SentenceBoundary"):
                submaker.feed(ch)
    with open(out_vtt, "w", encoding="utf-8") as vf:
        vf.write(submaker.get_srt())
    return submaker.type or "SentenceBoundary"


def synth_line_with_retry(text, out_mp3, out_vtt, rate_str="-2%", pitch_str="+0Hz", max_attempts=5, line_voice=None, timeout_sec=60):
    for p in (out_mp3, out_vtt):
        if os.path.exists(p):
            os.remove(p)
    use_voice = line_voice or voice
    last_err = ""
    for attempt in range(1, max_attempts + 1):
        try:
            sub_type = asyncio.run(
                asyncio.wait_for(
                    _synth_once_async(text, out_mp3, out_vtt, use_voice, rate_str, pitch_str, boundary="WordBoundary"),
                    timeout=timeout_sec,
                )
            )
            if os.path.exists(out_mp3) and os.path.getsize(out_mp3) > 0:
                return sub_type
            last_err = "NoAudioReceived"
        except Exception as exc:
            last_err = f"{type(exc).__name__}: {exc}"
        time.sleep(0.8 * attempt)
    raise RuntimeError(f"edge-tts failed after {max_attempts} attempts: {last_err}")


def append_vtt_words(vtt_chunks, line_toks, base_cursor):
    for w in line_toks:
        ws = round(base_cursor + w["s"], 4)
        we = round(base_cursor + w["e"], 4)
        s_h, s_m, s_s = int(ws // 3600), int((ws % 3600) // 60), ws % 60
        e_h, e_m, e_s = int(we // 3600), int((we % 3600) // 60), we % 60
        vtt_chunks.append(f"{s_h:02d}:{s_m:02d}:{s_s:06.3f} --> {e_h:02d}:{e_m:02d}:{e_s:06.3f}\n{w['w']}\n")


def align_best(sub_type, vtt_path, wav_trim_path, expected_text, trim_s, t_dur, speech_on, speech_off):
    exp_toks = expected_text.split()
    raw_vtt_toks = parse_vtt_words(vtt_path, shift_s=trim_s, max_dur=t_dur)
    if sub_type == "WordBoundary" and raw_vtt_toks:
        wb_toks = _merge_wb_decimals(raw_vtt_toks)
        wb_aligned, wb_cov = _align_source_tokens(wb_toks, exp_toks, speech_on, speech_off)
        if wb_cov >= 0.70 and wb_toks and wb_toks[0]["s"] <= speech_on + 0.70:
            return wb_aligned, f"edge-wb (cov={wb_cov:.0%})"
    vtt_fallback, _ = (
        _align_source_tokens(raw_vtt_toks, exp_toks, speech_on, speech_off)
        if raw_vtt_toks
        else (_alloc_weighted(exp_toks, speech_on, speech_off), 0.0)
    )
    return align_whisper_words(wav_trim_path, expected_text, speech_on=speech_on, speech_off=speech_off, vtt_fallback=vtt_fallback)


line_entries = []
for item in script["lines"]:
    ls = float(item.get("speed", base_speed))
    lpitch = str(item.get("pitch", base_pitch)).strip()
    if not re.match(r"^[+-]\d+Hz$", lpitch):
        lpitch = base_pitch
    lspk = (item.get("speaker") or "bill").strip().lower()
    lv = item.get("voice") or speaker_voices.get(lspk, voice)
    line_entries.append((item, lv, ls, lpitch))

distinct_voices = {lv for _, lv, _, _ in line_entries}
distinct_speeds = {round(ls, 3) for _, _, ls, _ in line_entries}
distinct_pitches = {lp for _, _, _, lp in line_entries}

lines_out = []
words_out = []
narration_frames = bytearray()
narration_frames.extend(b"\x00\x00" * int(lead * SAMPLE_RATE))

mp3_chunks = bytearray()
vtt_chunks = ["WEBVTT\n"]
cursor = lead
mode_used = "single-pass"

if len(distinct_voices) == 1 and len(distinct_pitches) == 1 and len(line_entries) > 0:
    single_voice = next(iter(distinct_voices))
    single_speed = line_entries[0][2] if len(distinct_speeds) == 1 else base_speed
    single_pitch = next(iter(distinct_pitches))
    rate_pct = max(-15, min(15, round((single_speed - 1.0) * 100)))
    rate_str = f"{rate_pct:+d}%"

    full_text = " ".join(item["text"].strip() for item, _, _, _ in line_entries)
    tts_parts = []
    _cap_keep = {"I", "I'm", "I'll", "I'd", "I've", "Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday", "Bill", "Creddy", "Penny"}
    for idx, (item, _, _, _) in enumerate(line_entries):
        part = str(item.get("tts_text") or item["text"]).strip()
        if idx > 0 and line_entries[idx - 1][0].get("tts_join"):
            m_first = re.match(r"^([A-Za-z'][A-Za-z']*)\b(.*)$", part)
            if m_first and m_first.group(1) not in _cap_keep and not m_first.group(1).isupper():
                part = m_first.group(1).lower() + m_first.group(2)
        if idx < len(line_entries) - 1 and item.get("tts_join"):
            join_tok = str(item["tts_join"]).strip()
            part = re.sub(r"[.!;:]+$", "", part) + join_tok
        tts_parts.append(part)
    tts_full_text = " ".join(tts_parts)
    full_mp3 = "manual_run/tmp/full.mp3"
    full_vtt = "manual_run/tmp/full.vtt"
    full_wav_raw = "manual_run/tmp/full_raw.wav"
    full_wav_trim = "manual_run/tmp/full_trim.wav"
    for fp in (full_wav_raw, full_wav_trim):
        if os.path.exists(fp):
            os.remove(fp)

    try:
        sub_type = synth_line_with_retry(
            tts_full_text, full_mp3, full_vtt, rate_str=rate_str, pitch_str=single_pitch, line_voice=single_voice, timeout_sec=60
        )
    except RuntimeError as exc:
        print(f"ERROR single-pass edge-tts: {exc}")
        sys.exit(1)

    with open(full_mp3, "rb") as mf:
        mp3_chunks.extend(mf.read())

    subprocess.run(
        ["ffmpeg", "-y", "-i", full_mp3, "-ar", str(SAMPLE_RATE), "-ac", "1", "-c:a", "pcm_s16le", full_wav_raw],
        stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, check=True,
    )

    l_frames, t_dur, trim_s, trim_e, speech_on, speech_off = measure_and_trim_wav(
        full_wav_raw, full_wav_trim, min_release_tail=0.20, max_lead_trim=0.15, silence_db=-45.0, fade_ms=15.0
    )

    all_toks, align_src = align_best(sub_type, full_vtt, full_wav_trim, full_text, trim_s, t_dur, speech_on, speech_off)
    all_toks = _enforce_monotonic_min_dur(all_toks, speech_off)

    tok_pos = 0
    for i, (item, _, _, _) in enumerate(line_entries):
        expected_words = item["text"].split()
        n_w = len(expected_words)
        line_toks = all_toks[tok_pos : tok_pos + n_w]
        tok_pos += n_w
        for k, w_txt in enumerate(expected_words):
            line_toks[k]["w"] = w_txt
        start_t = round(cursor + line_toks[0]["s"], 4) if line_toks else round(cursor, 4)
        end_t = round(cursor + line_toks[-1]["e"], 4) if line_toks else round(cursor, 4)
        lines_out.append({"i": i, "text": item["text"], "start": start_t, "end": end_t})
        for w in line_toks:
            words_out.append({"w": w["w"], "line": i, "s": round(cursor + w["s"], 4), "e": round(cursor + w["e"], 4)})
        append_vtt_words(vtt_chunks, line_toks, cursor)

    narration_frames.extend(l_frames)
    cursor += t_dur
    mode_used = f"single-pass ({align_src}, voice={single_voice}, pitch={single_pitch}, rate={rate_str}, trim_s={trim_s:.3f}s, tail={(t_dur - speech_off):.3f}s)"
else:
    mode_used = "per-line"
    for i, (item, line_voice, line_speed, line_pitch) in enumerate(line_entries):
        line_mp3 = f"manual_run/tmp/line_{i:02d}.mp3"
        line_vtt = f"manual_run/tmp/line_{i:02d}.vtt"
        line_wav_raw = f"manual_run/tmp/line_{i:02d}_raw.wav"
        line_wav_trim = f"manual_run/tmp/line_{i:02d}.wav"
        for fp in (line_wav_raw, line_wav_trim):
            if os.path.exists(fp):
                os.remove(fp)

        rate_pct = max(-15, min(15, round((line_speed - 1.0) * 100)))
        rate_str = f"{rate_pct:+d}%"
        line_gap = float(item.get("gap", gap))

        try:
            sub_type = synth_line_with_retry(
                item["text"], line_mp3, line_vtt, rate_str=rate_str, pitch_str=line_pitch, line_voice=line_voice
            )
        except RuntimeError as exc:
            print(f"ERROR on line {i}: {exc}")
            sys.exit(1)

        with open(line_mp3, "rb") as mf:
            mp3_chunks.extend(mf.read())

        subprocess.run(
            ["ffmpeg", "-y", "-i", line_mp3, "-ar", str(SAMPLE_RATE), "-ac", "1", "-c:a", "pcm_s16le", line_wav_raw],
            stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, check=True,
        )

        l_frames, t_dur, trim_s, trim_e, speech_on, speech_off = measure_and_trim_wav(
            line_wav_raw, line_wav_trim, min_release_tail=0.20, max_lead_trim=0.15, silence_db=-45.0, fade_ms=15.0
        )

        toks, _ = align_best(sub_type, line_vtt, line_wav_trim, item["text"], trim_s, t_dur, speech_on, speech_off)
        toks = _enforce_monotonic_min_dur(toks, speech_off)

        start_t = round(cursor + toks[0]["s"], 4) if toks else round(cursor, 4)
        end_t = round(cursor + toks[-1]["e"], 4) if toks else round(cursor, 4)
        lines_out.append({"i": i, "text": item["text"], "start": start_t, "end": end_t})
        for w in toks:
            words_out.append({"w": w["w"], "line": i, "s": round(cursor + w["s"], 4), "e": round(cursor + w["e"], 4)})
        append_vtt_words(vtt_chunks, toks, cursor)

        narration_frames.extend(l_frames)
        cursor += t_dur
        if i < len(line_entries) - 1 and line_gap > 0:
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

print(f"OK [{mode_used}]: mp3={os.path.getsize(mp3_out)}B, vtt={os.path.getsize(vtt_out)}B, dur={total_dur:.2f}s, lines={len(lines_out)}, words={len(words_out)}")
