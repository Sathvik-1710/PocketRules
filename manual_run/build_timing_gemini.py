"""Pocket Rules — Gemini Flash TTS (NotebookLM-style) narration + Whisper alignment.

Usage:
    pipeline\\.venv\\Scripts\\python.exe manual_run/build_timing_gemini.py
    pipeline\\.venv\\Scripts\\python.exe manual_run/build_timing_gemini.py --wav path/to/existing.wav

Reads script.json + .secrets/gemini_api_key.txt, generates:
    data/narration.wav   - full narration audio (44100 Hz, mono, 16-bit)
    data/lines.json      - per-line start/end timing
    data/words.json      - per-word start/end timing (Whisper-aligned)
"""

from __future__ import annotations

import argparse
import base64
import difflib
import hashlib
import json
import os
import pathlib
import re
import subprocess
import sys
import urllib.error
import urllib.request
import wave

import numpy as np

os.environ.setdefault("HF_HOME", r"D:\Roshan\PocketRules\models\hf_cache")
os.environ.setdefault("HF_HUB_DISABLE_SYMLINKS_WARNING", "1")

ROOT = pathlib.Path(__file__).resolve().parent.parent
KEY_PATH = ROOT / ".secrets" / "gemini_api_key.txt"
CACHE_DIR = ROOT / "manual_run" / "audio" / "gemini_cache"
MODEL_NAME = "gemini-2.5-flash-preview-tts"
DEFAULT_VOICE = "Charon"
SAMPLE_RATE = 44100
MIN_WORD_DUR = 0.05


def _norm(s: str) -> str:
    return re.sub(r"[^a-z0-9']+", "", s.lower())


def _build_adaptive_prompt(script: dict) -> str:
    """Build dynamic NotebookLM-style delivery directions from script.json lines."""
    lines = script.get("lines", [])
    n = len(lines)
    cues = []
    for idx, line in enumerate(lines):
        emo = (line.get("emotion") or "neutral").strip().lower()
        tell = bool(line.get("tell"))
        txt = line["text"].strip()
        if idx == 0:
            role = "intriguing opening hook, crisp emphasis on numbers"
        elif idx == 1:
            role = "slightly conspiratorial drop in tone, lean-in curiosity"
        elif idx == n - 1:
            role = "dry punchy wrap with an open-ended cliffhanger inflection at the end"
        elif idx == n - 2:
            role = "confident payoff insight"
        elif emo in ("shock", "rage"):
            role = "sharp surprised shift"
        elif emo in ("smug", "smirk_crooked", "amused"):
            role = "dry, knowing smirk in the voice"
        elif emo in ("sweat", "grief", "eyes_flat"):
            role = "deadpan realization"
        else:
            role = "natural conversational buildup"
        if tell:
            role += ", subtle 'trust me' aside"
        cues.append(f"[{role}] {txt}")

    return (
        "Speak as one sharp, warm, conversational podcast host (NotebookLM style) — "
        "natural human cadence, subtle breaths, dry wit, tight hooked storytelling flow with "
        "only brief 0.2s natural breaths between thoughts (never long dead pauses), engaging and curious. "
        "Follow the bracketed tone cues silently (do NOT read the brackets aloud):\n\n"
        + "\n".join(cues)
    )


def _call_gemini_tts(prompt: str, voice_name: str, api_key: str, out_raw_wav: pathlib.Path) -> None:
    url = f"https://generativelanguage.googleapis.com/v1beta/models/{MODEL_NAME}:generateContent?key={api_key}"
    payload = json.dumps({
        "contents": [{"parts": [{"text": prompt}]}],
        "generationConfig": {
            "responseModalities": ["AUDIO"],
            "speechConfig": {
                "voiceConfig": {
                    "prebuiltVoiceConfig": {
                        "voiceName": voice_name,
                    }
                }
            },
        },
    }).encode("utf-8")

    req = urllib.request.Request(url, data=payload, headers={"Content-Type": "application/json"}, method="POST")
    try:
        with urllib.request.urlopen(req, timeout=90) as resp:
            data = json.loads(resp.read().decode("utf-8"))
    except urllib.error.HTTPError as e:
        body = e.read().decode("utf-8", errors="replace")
        raise RuntimeError(f"Gemini TTS HTTP {e.code}: {body[:500]}") from e

    part = data["candidates"][0]["content"]["parts"][0]["inlineData"]
    audio_bytes = base64.b64decode(part["data"])
    out_raw_wav.parent.mkdir(parents=True, exist_ok=True)
    with wave.open(str(out_raw_wav), "wb") as wf:
        wf.setnchannels(1)
        wf.setsampwidth(2)
        wf.setframerate(24000)
        wf.writeframes(audio_bytes)


def _trim_long_silences(in_wav: pathlib.Path, out_wav: pathlib.Path, max_pause_s: float = 0.22) -> None:
    """Cap any inter-beat silence longer than max_pause_s down to max_pause_s with smooth crossfade."""
    with wave.open(str(in_wav), "rb") as wf:
        sr = wf.getframerate()
        pcm = np.frombuffer(wf.readframes(wf.getnframes()), dtype=np.int16).astype(np.float32)
    if len(pcm) == 0:
        out_wav.write_bytes(in_wav.read_bytes())
        return
    win = max(1, int(0.02 * sr))
    n_win = len(pcm) // win
    if n_win == 0:
        out_wav.write_bytes(in_wav.read_bytes())
        return
    frames = pcm[: n_win * win].reshape(n_win, win)
    rms = np.sqrt(np.mean(frames ** 2, axis=1))
    pk = float(np.max(rms)) if len(rms) else 1.0
    thresh = max(120.0, pk * 0.025)
    silent = rms < thresh
    keep_wins = max(1, int(round(max_pause_s / 0.02)))

    out_chunks = []
    i = 0
    while i < n_win:
        if not silent[i]:
            j = i
            while j < n_win and not silent[j]:
                j += 1
            out_chunks.append(pcm[i * win: j * win])
            i = j
        else:
            j = i
            while j < n_win and silent[j]:
                j += 1
            # Drop leading/trailing silence; cap internal pauses to keep_wins
            if i > 0 and j < n_win:
                run = j - i
                if run <= keep_wins:
                    out_chunks.append(pcm[i * win: j * win])
                else:
                    half = keep_wins // 2
                    rem = keep_wins - half
                    out_chunks.append(pcm[i * win: (i + half) * win])
                    out_chunks.append(pcm[(j - rem) * win: j * win])
            i = j

    trimmed = np.concatenate(out_chunks) if out_chunks else pcm
    trimmed = np.clip(trimmed, -32768, 32767).astype(np.int16)
    with wave.open(str(out_wav), "wb") as wf:
        wf.setnchannels(1)
        wf.setsampwidth(2)
        wf.setframerate(sr)
        wf.writeframes(trimmed.tobytes())


def _transcribe_words(wav_path: pathlib.Path, expected_text: str) -> list[dict]:
    from faster_whisper import WhisperModel

    try:
        wh = WhisperModel(
            "base.en",
            device="cpu",
            compute_type="int8",
            download_root=str(ROOT / "models" / "hf_cache"),
            local_files_only=True,
        )
    except Exception:
        wh = WhisperModel(
            "base.en",
            device="cpu",
            compute_type="int8",
            download_root=str(ROOT / "models" / "hf_cache"),
        )

    raw = subprocess.check_output(
        ["ffmpeg", "-v", "error", "-i", str(wav_path), "-ar", "16000", "-ac", "1", "-f", "s16le", "-"],
        stderr=subprocess.DEVNULL,
    )
    audio = np.frombuffer(raw, dtype=np.int16).astype(np.float32) / 32768.0
    segs, _ = wh.transcribe(audio, language="en", word_timestamps=True, vad_filter=False)
    words = []
    for seg in segs:
        for w in (seg.words or []):
            txt = (w.word or "").strip()
            if txt:
                words.append({"w": txt, "s": float(w.start), "e": float(w.end)})
    return words


def _align_tokens(w_words: list[dict], exp_toks: list[str], dur: float) -> list[dict]:
    """Align Whisper words to exact script tokens, preserving every expected token."""
    n = len(exp_toks)
    if n == 0:
        return []
    if len(w_words) == n:
        out = []
        prev_e = 0.0
        for tok, w in zip(exp_toks, w_words):
            s = max(prev_e, float(w["s"]))
            e = max(s + MIN_WORD_DUR, float(w["e"]))
            out.append({"w": tok, "s": round(s, 4), "e": round(e, 4)})
            prev_e = e
        return out
    exp_nm = [_norm(t) for t in exp_toks]
    w_nm = [_norm(w["w"]) for w in w_words]
    sm = difflib.SequenceMatcher(None, exp_nm, w_nm)

    matched: list[tuple[float, float] | None] = [None] * n
    for tag, i1, i2, j1, j2 in sm.get_opcodes():
        if tag == "equal":
            for off in range(i2 - i1):
                matched[i1 + off] = (w_words[j1 + off]["s"], w_words[j1 + off]["e"])
        elif tag == "replace":
            w_s = w_words[j1]["s"]
            w_e = w_words[j2 - 1]["e"]
            cnt = i2 - i1
            weights = [max(1, len(exp_nm[i1 + k])) for k in range(cnt)]
            tot = sum(weights)
            cur = w_s
            span = max(MIN_WORD_DUR * cnt, w_e - w_s)
            for k in range(cnt):
                d = span * (weights[k] / tot)
                matched[i1 + k] = (cur, cur + d)
                cur += d

    # Fill any unmatched spans by interpolating between neighbors
    i = 0
    while i < n:
        if matched[i] is not None:
            i += 1
            continue
        j = i
        while j < n and matched[j] is None:
            j += 1
        t0 = matched[i - 1][1] if i > 0 and matched[i - 1] else 0.04
        t1 = matched[j][0] if j < n and matched[j] else max(t0 + MIN_WORD_DUR * (j - i), dur - 0.15)
        cnt = j - i
        weights = [max(1, len(exp_nm[k])) for k in range(i, j)]
        tot = sum(weights)
        cur = t0
        span = max(MIN_WORD_DUR * cnt, t1 - t0)
        for idx_k, k in enumerate(range(i, j)):
            d = span * (weights[idx_k] / tot)
            matched[k] = (cur, cur + d)
            cur += d
        i = j

    out = []
    prev_e = 0.0
    for tok, span in zip(exp_toks, matched):
        s = max(prev_e, float(span[0]))
        e = max(s + MIN_WORD_DUR, float(span[1]))
        out.append({"w": tok, "s": round(s, 4), "e": round(e, 4)})
        prev_e = e
    return out


def main() -> int:
    os.chdir(ROOT)
    ap = argparse.ArgumentParser()
    ap.add_argument("--wav", default="", help="Optional existing WAV to align instead of calling Gemini API")
    ap.add_argument("--voice", default="", help="Override Gemini prebuilt voice name (default: Charon)")
    args = ap.parse_args()

    with open("script.json", "r", encoding="utf-8") as f:
        script = json.load(f)

    lines = script.get("lines", [])
    if not lines:
        raise SystemExit("script.json has no lines[]")

    voice_name = args.voice or script.get("gemini_voice") or DEFAULT_VOICE
    prompt = _build_adaptive_prompt(script)

    wav_override = args.wav or os.environ.get("GEMINI_WAV", "").strip()
    if wav_override:
        raw_wav = pathlib.Path(wav_override)
        if not raw_wav.exists():
            raise SystemExit(f"WAV not found: {raw_wav}")
        source_mode = f"reuse:{raw_wav.name}"
    else:
        key_hash = hashlib.sha256(f"{MODEL_NAME}|{voice_name}|{prompt}".encode("utf-8")).hexdigest()[:16]
        raw_wav = CACHE_DIR / f"gemini_{voice_name.lower()}_{key_hash}.wav"
        if raw_wav.exists() and raw_wav.stat().st_size > 10000:
            source_mode = f"cache:{raw_wav.name}"
        else:
            if not KEY_PATH.exists():
                raise SystemExit(f"Missing API key file: {KEY_PATH}")
            api_key = KEY_PATH.read_text(encoding="utf-8").strip().splitlines()[0].strip()
            if not api_key:
                raise SystemExit(f"Empty API key file: {KEY_PATH}")
            _call_gemini_tts(prompt, voice_name, api_key, raw_wav)
            source_mode = f"api:{MODEL_NAME}"

    # Cap long silences (>0.22s -> 0.22s) so natural breaths remain without dead air
    os.makedirs("data", exist_ok=True)
    tight_wav = ROOT / "manual_run" / "tmp" / "gemini_tight.wav"
    tight_wav.parent.mkdir(parents=True, exist_ok=True)
    _trim_long_silences(raw_wav, tight_wav, max_pause_s=0.22)

    # Resample to 44100Hz mono s16le with optional tempo + 0.04s lead + 0.16s tail -> data/narration.wav
    tempo = float(script.get("gemini_tempo") or 1.0)
    af_parts = []
    if abs(tempo - 1.0) > 0.01:
        af_parts.append(f"atempo={min(1.5, max(0.7, tempo)):.3f}")
    af_parts.append("adelay=40|40,apad=pad_dur=0.16")
    narration_wav = ROOT / "data" / "narration.wav"
    subprocess.run(
        [
            "ffmpeg", "-y", "-v", "error",
            "-i", str(tight_wav),
            "-af", ",".join(af_parts),
            "-ar", str(SAMPLE_RATE), "-ac", "1", "-sample_fmt", "s16",
            str(narration_wav),
        ],
        check=True,
    )

    with wave.open(str(narration_wav), "rb") as wf:
        total_dur = round(wf.getnframes() / float(wf.getframerate()), 4)

    # Tokenize expected words per line
    line_tokens: list[list[str]] = []
    flat_tokens: list[str] = []
    for item in lines:
        toks = [t for t in item["text"].strip().split() if t]
        line_tokens.append(toks)
        flat_tokens.extend(toks)

    expected_text = " ".join(item["text"].strip() for item in lines)
    w_words = _transcribe_words(narration_wav, expected_text)
    aligned = _align_tokens(w_words, flat_tokens, total_dur)

    lines_out = []
    words_out = []
    cursor = 0
    for i, (item, toks) in enumerate(zip(lines, line_tokens)):
        cnt = len(toks)
        seg = aligned[cursor: cursor + cnt]
        cursor += cnt
        for w in seg:
            words_out.append({"w": w["w"], "line": i, "s": w["s"], "e": w["e"]})
        start_t = 0.0 if i == 0 else (lines_out[-1]["end"])
        end_t = total_dur if i == len(lines) - 1 else round(seg[-1]["e"] + 0.04, 4)
        end_t = min(total_dur, max(start_t + 0.2, end_t))
        lines_out.append({"i": i, "text": item["text"], "start": round(start_t, 4), "end": round(end_t, 4)})

    with open("data/lines.json", "w", encoding="utf-8") as f:
        json.dump({"duration": total_dur, "lines": lines_out}, f, indent=2)
    with open("data/words.json", "w", encoding="utf-8") as f:
        json.dump(words_out, f, indent=2)

    print(
        f"OK [gemini-tts ({source_mode}, voice={voice_name})]: "
        f"dur={total_dur:.2f}s, lines={len(lines_out)}, words={len(words_out)}"
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
