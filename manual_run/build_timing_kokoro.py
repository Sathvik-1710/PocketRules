"""Pocket Rules — Kokoro-based local TTS. Zero network dependency.
Replaces manual_run/build_timing_v2.py (edge-tts version).

Usage:
    cd D:\\Roshan\\PocketRules
    python manual_run/build_timing_kokoro.py

Reads script.json, generates:
    data/narration.wav   — full narration audio (44100 Hz, mono, 16-bit)
    data/lines.json      — per-line start/end timing
    data/words.json      — per-word start/end timing (estimated from phoneme durations)
"""
import json, os, re, sys, wave, struct, time
import numpy as np

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
os.chdir(ROOT)

MODEL_PATH = os.path.join(ROOT, "models", "kokoro-v1.0.onnx")
VOICES_PATH = os.path.join(ROOT, "models", "voices-v1.0.bin")

if not os.path.exists(MODEL_PATH) or not os.path.exists(VOICES_PATH):
    print("ERROR: Kokoro model files not found in models/")
    print(f"  Expected: {MODEL_PATH}")
    print(f"  Expected: {VOICES_PATH}")
    print("  Download from: https://huggingface.co/fastrtc/kokoro-onnx/tree/main")
    sys.exit(1)

from kokoro_onnx import Kokoro

with open("script.json", "r", encoding="utf-8") as f:
    script = json.load(f)

# Voice mapping: script.json "voice" field → kokoro voice ID
# Kokoro voices: af_heart, af_bella, af_sarah, am_adam, am_michael, bf_emma, bm_george
VOICE_MAP = {
    "en-US-AndrewNeural": "am_adam",      # male US, closest to Andrew
    "en-US-BrianNeural": "am_adam",       # conversational US male fallback
    "en-US-ChristopherNeural": "am_onyx", # authoritative male US baritone
    "en-US-SteffanNeural": "am_michael",  # rational US male
    "en-US-AvaNeural": "af_heart",        # female US conversation partner for Penny
    "en-US-EmmaNeural": "af_bella",
    "en-US-JennyNeural": "af_heart",
    "am_michael": "am_michael",
    "am_adam": "am_adam",
    "af_heart": "af_heart",
    "af_bella": "af_bella",
    "af_sarah": "af_sarah",
    "bf_emma": "bf_emma",
    "bm_george": "bm_george",
}

voice_key = script.get("voice", "en-US-AndrewNeural")
voice = VOICE_MAP.get(voice_key, "am_adam")
penny_dialogue_on = False
speaker_kvoices = {"bill": voice}
if os.path.exists("data/characters.json"):
    try:
        with open("data/characters.json", "r", encoding="utf-8") as cf:
            _chars = json.load(cf).get("characters", {})
        penny_dialogue_on = bool(_chars.get("penny", {}).get("dialogue_enabled", False))
        _bv = _chars.get("bill", {}).get("voice_kokoro") or _chars.get("bill", {}).get("voice")
        if _bv:
            speaker_kvoices["bill"] = VOICE_MAP.get(_bv, _bv)
        if penny_dialogue_on:
            _pv = _chars.get("penny", {}).get("voice_kokoro") or _chars.get("penny", {}).get("voice")
            if _pv:
                speaker_kvoices["penny"] = VOICE_MAP.get(_pv, _pv)
    except Exception:
        pass
if penny_dialogue_on and isinstance(script.get("speaker_voices"), dict):
    for _k, _v in script["speaker_voices"].items():
        speaker_kvoices[_k] = VOICE_MAP.get(_v, _v)
speed = float(script.get("speed", 0.98))
lead = float(script.get("lead", 0.16))
outro = float(script.get("outro", 0.16))
gap = float(script.get("gap", 0.28))
SAMPLE_RATE = 24000  # Kokoro outputs 24kHz
TARGET_RATE = 24000  # Keep native 24kHz (mix.py ffmpeg resamples cleanly; avoids integer-index aliasing)

print(f"Loading Kokoro model (voice={voice}, speed={speed})...")
kokoro = Kokoro(MODEL_PATH, VOICES_PATH)
print("Model loaded.")

os.makedirs("manual_run/tmp", exist_ok=True)
os.makedirs("data", exist_ok=True)

lines_out = []
words_out = []
all_samples = []

# Lead silence
lead_samples = int(lead * TARGET_RATE)
all_samples.append(np.zeros(lead_samples, dtype=np.int16))
cursor = lead

for i, item in enumerate(script["lines"]):
    text = item["text"]
    line_speed = float(item.get("speed", speed))
    line_gap = float(item.get("gap", gap))
    line_speaker = (item.get("speaker") or "bill").strip().lower()
    raw_lv = item.get("voice")
    line_voice = VOICE_MAP.get(raw_lv, raw_lv) if raw_lv else speaker_kvoices.get(line_speaker, voice)
    print(f"  Line {i} ({line_speaker}:{line_voice}, speed={line_speed:.2f}): {text[:60]}...")

    # Generate audio with Kokoro
    samples, sr = kokoro.create(text, voice=line_voice, speed=line_speed)

    # Trim dead leading/trailing silence Kokoro adds so loop & line pacing stay tight
    peak_raw = float(np.max(np.abs(samples))) if len(samples) else 0.0
    if peak_raw > 0:
        nz = np.where(np.abs(samples) > peak_raw * 0.015)[0]
        if len(nz) > 0:
            pad_pre = int(0.015 * sr)
            pad_post = int(0.015 * sr)
            s_idx = max(0, int(nz[0]) - pad_pre)
            e_idx = min(len(samples), int(nz[-1]) + pad_post)
            samples = samples[s_idx:e_idx]

    # Resample smoothly with linear interpolation only if sample rate differs (no nearest-neighbor aliasing)
    if sr != TARGET_RATE:
        duration_sec = len(samples) / sr
        target_len = int(duration_sec * TARGET_RATE)
        samples = np.interp(np.linspace(0, len(samples) - 1, target_len), np.arange(len(samples)), samples).astype(np.float32)
        sr = TARGET_RATE

    # Normalize to int16
    peak = np.max(np.abs(samples))
    if peak > 0:
        samples = (samples / peak * 32000).astype(np.int16)
    else:
        samples = np.zeros(len(samples), dtype=np.int16)

    l_dur = len(samples) / TARGET_RATE

    # Estimate per-word timing using actual audio clause-pause detection + punctuation/syllable weights
    words_in_line = text.split()
    n_words = len(words_in_line)
    if n_words > 0:
        # Helper: distribute words [wi0..wi1) inside audio window [t_a..t_b]
        def alloc_segment(wi0, wi1, t_a, t_b):
            seg_w = words_in_line[wi0:wi1]
            # Weight by letters + vowel clusters (rough syllable proxy) + punctuation tail weight
            weights = []
            for k_idx, w in enumerate(seg_w):
                core = w.strip(".,!?;:\"'-")
                syl = max(1, len(re.findall(r"[aeiouy]+", core.lower())))
                base_w = max(1.5, len(core) * 0.65 + syl * 1.4)
                punc_w = 1.8 if (k_idx < len(seg_w) - 1 and w.endswith((",", ";", ":"))) else (2.4 if (k_idx < len(seg_w) - 1 and w.endswith((".", "!", "?"))) else 0.0)
                weights.append(base_w + punc_w)
            tot_w = sum(weights) or 1.0
            span = max(0.05, t_b - t_a)
            acc = 0.0
            for k_idx, w in enumerate(seg_w):
                ws = t_a + (acc / tot_w) * span
                acc += weights[k_idx]
                we = t_a + (acc / tot_w) * span
                words_out.append({
                    "w": w,
                    "line": i,
                    "s": round(cursor + ws, 4),
                    "e": round(cursor + we, 4),
                })

        # Split line into clauses at internal punctuation (comma/period/semicolon) and snap to silent gaps in WAV
        clause_ends = [idx + 1 for idx, w in enumerate(words_in_line[:-1]) if w[-1] in ",.;:!?"]
        snapped = False
        if clause_ends and len(samples) > int(0.4 * TARGET_RATE):
            win = max(1, int(0.02 * TARGET_RATE))  # 20ms RMS envelope
            abs_s = np.abs(samples.astype(np.float32))
            env_s = np.convolve(abs_s, np.ones(win) / win, mode="same")
            thresh = max(120.0, float(np.percentile(env_s, 75)) * 0.09)
            low = env_s < thresh
            # Find contiguous low-energy runs inside the interior [10%..90%] of the clip
            pauses = []
            min_len = int(0.07 * TARGET_RATE)  # >=70ms quiet valley = real speech pause
            edge_pad = int(0.12 * TARGET_RATE)
            in_run, r0 = False, 0
            for idx_s in range(edge_pad, len(low) - edge_pad):
                if low[idx_s] and not in_run:
                    in_run, r0 = True, idx_s
                elif not low[idx_s] and in_run:
                    in_run = False
                    if idx_s - r0 >= min_len:
                        pauses.append((r0, idx_s, (r0 + idx_s) / 2.0 / TARGET_RATE))
            if len(pauses) == len(clause_ends):
                bounds = [0.0] + [p[2] for p in pauses] + [l_dur]
                w_bounds = [0] + clause_ends + [n_words]
                for ci in range(len(w_bounds) - 1):
                    alloc_segment(w_bounds[ci], w_bounds[ci + 1], bounds[ci], bounds[ci + 1])
                snapped = True

        if not snapped:
            alloc_segment(0, n_words, 0.0, l_dur)

    start_t = round(cursor, 4)
    end_t = round(cursor + l_dur, 4)
    lines_out.append({"i": i, "text": text, "start": start_t, "end": end_t})

    all_samples.append(samples)
    cursor += l_dur

    # Gap silence between lines (not after last)
    if i < len(script["lines"]) - 1:
        gap_samples = int(line_gap * TARGET_RATE)
        all_samples.append(np.zeros(gap_samples, dtype=np.int16))
        cursor += line_gap

# Outro silence
outro_samples = int(outro * TARGET_RATE)
all_samples.append(np.zeros(outro_samples, dtype=np.int16))
total_dur = round(cursor + outro, 4)

# Concatenate all audio
narration = np.concatenate(all_samples)

# Write narration.wav
with wave.open("data/narration.wav", "wb") as out_w:
    out_w.setnchannels(1)
    out_w.setsampwidth(2)
    out_w.setframerate(TARGET_RATE)
    out_w.writeframes(narration.tobytes())

# Write lines.json
with open("data/lines.json", "w", encoding="utf-8") as f:
    json.dump({"duration": total_dur, "lines": lines_out}, f, indent=2)

# Write words.json
with open("data/words.json", "w", encoding="utf-8") as f:
    json.dump(words_out, f, indent=2)

print(f"OK: dur={total_dur:.2f}s, lines={len(lines_out)}, words={len(words_out)}")
print(f"    narration.wav = {os.path.getsize('data/narration.wav')} bytes")
print(f"    Voice: {voice} (Kokoro local, offline, permanent)")
