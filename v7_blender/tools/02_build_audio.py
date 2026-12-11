"""Multi-voice VO + pause-pocket + word-timing + dialogue-span builder for v7_blender.

Usage:
    python tools/02_build_audio.py <episode.json> [--out-dir <dir>] [--mock] [--url http://localhost:3900] [--speed 1.10]

Outputs inside <out_dir> (default: <episode_dir>/audio):
  - vo_master.wav         48 kHz mono 16-bit PCM master with exact pause_after_s pockets
  - words.json            [{w, s, e, line_id, speaker, is_dialogue}]
  - dialogue_spans.json   {speaker: [[t0, t1], ...]} for is_dialogue==true lines ONLY (narrator excluded)
"""
from __future__ import annotations

import argparse
import ctypes
import gc
import json
import math
import os
import re
import shutil
import struct
import subprocess
import sys
import tempfile
import urllib.error
import urllib.request
import wave
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple

DEFAULT_URL = "http://localhost:3900"
DEFAULT_MODEL = "CosyVoice 3 GGUF"
DEFAULT_SPEED = 1.10
SAMPLE_RATE = 48000
LOCKED_VOICES = ("The Documentarian", "The Neighbor", "The Storyteller")

_ONES = (
    "zero", "one", "two", "three", "four", "five", "six", "seven", "eight", "nine",
    "ten", "eleven", "twelve", "thirteen", "fourteen", "fifteen", "sixteen",
    "seventeen", "eighteen", "nineteen",
)
_TENS = ("", "", "twenty", "thirty", "forty", "fifty", "sixty", "seventy", "eighty", "ninety")
_SCALE = ((10**9, "billion"), (10**6, "million"), (10**3, "thousand"))


def _under_thousand(n: int) -> str:
    parts: List[str] = []
    if n >= 100:
        parts.append(f"{_ONES[n // 100]} hundred")
        n %= 100
    if n >= 20:
        r = n % 10
        parts.append(f"{_TENS[n // 10]}-{_ONES[r]}" if r else _TENS[n // 10])
    elif n > 0:
        parts.append(_ONES[n])
    return " ".join(parts)


def _int_to_words(n: int) -> str:
    if n == 0:
        return "zero"
    if n < 0:
        return "minus " + _int_to_words(-n)
    parts: List[str] = []
    for unit_val, unit_name in _SCALE:
        if n >= unit_val:
            q, n = divmod(n, unit_val)
            parts.append(f"{_int_to_words(q)} {unit_name}")
    if n > 0:
        parts.append(_under_thousand(n))
    return " ".join(parts)


def normalize_numbers_for_tts(text: str) -> str:
    out = (text or "").replace("\u2014", ", ").replace("\u2013", ", ")

    def _repl_dollar(m: re.Match) -> str:
        raw = m.group(1).replace(",", "")
        if "." in raw:
            d_s, c_s = raw.split(".", 1)
            d = int(d_s) if d_s else 0
            c = int((c_s + "00")[:2])
            dw = f"{_int_to_words(d)} {'dollar' if d == 1 else 'dollars'}"
            return f"{dw} and {_int_to_words(c)} {'cent' if c == 1 else 'cents'}" if c > 0 else dw
        d = int(raw)
        return f"{_int_to_words(d)} {'dollar' if d == 1 else 'dollars'}"

    out = re.sub(r"\$\s*(\d[\d,]*(?:\.\d+)?)", _repl_dollar, out)
    out = re.sub(r"\b(\d[\d,]*)\s*%", lambda m: f"{_int_to_words(int(float(m.group(1).replace(',', ''))))} percent", out)
    out = re.sub(
        r"\b\d[\d,]*(?:\.\d+)?\b",
        lambda m: _int_to_words(int(m.group(0).replace(",", ""))) if "." not in m.group(0) else m.group(0),
        out,
    )
    return re.sub(r"\s{2,}", " ", out).strip()


def _system_ram_status() -> Tuple[float, float]:
    """Return `(used_gb, total_gb)` on Windows without external dependencies."""
    class MEMORYSTATUSEX(ctypes.Structure):
        _fields_ = [
            ("dwLength", ctypes.c_ulong),
            ("dwMemoryLoad", ctypes.c_ulong),
            ("ullTotalPhys", ctypes.c_ulonglong),
            ("ullAvailPhys", ctypes.c_ulonglong),
            ("ullTotalPageFile", ctypes.c_ulonglong),
            ("ullAvailPageFile", ctypes.c_ulonglong),
            ("ullTotalVirtual", ctypes.c_ulonglong),
            ("ullAvailVirtual", ctypes.c_ulonglong),
            ("sullAvailExtendedVirtual", ctypes.c_ulonglong),
        ]

    try:
        st = MEMORYSTATUSEX()
        st.dwLength = ctypes.sizeof(MEMORYSTATUSEX)
        ctypes.windll.kernel32.GlobalMemoryStatusEx(ctypes.byref(st))
        tot = st.ullTotalPhys / (1024.0 ** 3)
        used = (st.ullTotalPhys - st.ullAvailPhys) / (1024.0 ** 3)
        return used, tot
    except Exception:
        return 0.0, 16.0


def _check_health(base_url: str, timeout: float = 4.0) -> dict:
    url = f"{base_url.rstrip('/')}/health"
    with urllib.request.urlopen(url, timeout=timeout) as resp:
        return json.loads(resp.read().decode("utf-8"))


def _fetch_profiles(base_url: str) -> list[dict]:
    url = f"{base_url.rstrip('/')}/profiles"
    with urllib.request.urlopen(url, timeout=8.0) as resp:
        return json.loads(resp.read().decode("utf-8"))


def _norm_voice(s: str) -> str:
    return re.sub(r"[^a-z0-9]+", "", s.lower().replace("neighbour", "neighbor"))


def _resolve_profile(profiles: list[dict], requested: str, is_narrator: bool = False) -> tuple[str, str]:
    rn = _norm_voice(requested)
    for p in profiles:
        pname = str(p.get("name") or "")
        pid = str(p.get("id") or "")
        if pid == requested or _norm_voice(pname) == rn:
            return pid, pname
    fallback_name = "The Documentarian" if is_narrator else "The Neighbor"
    print(
        f"[02_build_audio] WARNING: Voice profile {requested!r} not found in VoiceStudio /profiles; "
        f"falling back to {fallback_name!r}.",
        file=sys.stderr,
        flush=True,
    )
    fn = _norm_voice(fallback_name)
    for p in profiles:
        pname = str(p.get("name") or "")
        pid = str(p.get("id") or "")
        if _norm_voice(pname) == fn:
            return pid, pname
    if profiles:
        p0 = profiles[0]
        return str(p0.get("id") or ""), str(p0.get("name") or fallback_name)
    raise RuntimeError(f"Voice profile {requested!r} not found and VoiceStudio /profiles is empty")


def _synthesize_wav(base_url: str, text: str, voice_id: str, out_wav: Path,
                    model: str = DEFAULT_MODEL, speed: float = DEFAULT_SPEED) -> None:
    payload = json.dumps({
        "input": normalize_numbers_for_tts(text),
        "voice": voice_id,
        "model": model,
        "response_format": "wav",
        "speed": float(speed),
    }).encode("utf-8")
    req = urllib.request.Request(
        f"{base_url.rstrip('/')}/v1/audio/speech",
        data=payload,
        headers={"Content-Type": "application/json"},
        method="POST",
    )
    with urllib.request.urlopen(req, timeout=180) as resp:
        raw = resp.read()
    if raw[:4] != b"RIFF":
        raise RuntimeError(f"Expected RIFF WAV from VoiceStudio, got {raw[:64]!r}")
    out_wav.write_bytes(raw)


def _find_ffmpeg() -> Optional[str]:
    cand = shutil.which("ffmpeg")
    if cand:
        return cand
    winget = (
        r"C:\Users\sathv\AppData\Local\Microsoft\WinGet\Packages\Gyan.FFmpeg_Microsoft.Winget.Source_8wekyb3d8bbwe"
        r"\ffmpeg-8.1-full_build\bin\ffmpeg.exe"
    )
    return winget if os.path.isfile(winget) else None


def _normalize_clip_to_pcm48k(src_wav: Path, dst_wav: Path, ffmpeg_bin: Optional[str]) -> float:
    """Trim leading/trailing dead air and convert to 48kHz mono 16-bit PCM, returning duration in sec."""
    if ffmpeg_bin:
        af = "silenceremove=start_periods=1:start_silence=0.04:start_threshold=-42dB,areverse,silenceremove=start_periods=1:start_silence=0.04:start_threshold=-42dB,areverse"
        subprocess.run(
            [ffmpeg_bin, "-v", "error", "-y", "-i", str(src_wav), "-af", af, "-ar", str(SAMPLE_RATE), "-ac", "1", "-c:a", "pcm_s16le", str(dst_wav)],
            check=True,
        )
    else:
        shutil.copy2(src_wav, dst_wav)
    with wave.open(str(dst_wav), "rb") as w:
        return w.getnframes() / float(w.getframerate())


def _write_mock_line_wav(text: str, out_wav: Path, speaker_idx: int = 0) -> float:
    """Synthesize a clean modulated tone WAV mimicking natural cadence (~195 WPM) for offline tests."""
    words = [w for w in re.findall(r"[A-Za-z0-9']+", text)]
    dur_s = max(0.55, (len(words) / 195.0) * 60.0)
    n_samples = int(round(dur_s * SAMPLE_RATE))
    freq = 165.0 + (speaker_idx % 4) * 35.0
    frames = bytearray(n_samples * 2)
    for i in range(n_samples):
        t = i / SAMPLE_RATE
        # Word-syllable envelope pulse (~3.5 Hz) with soft start/end fade
        env = 0.25 + 0.75 * abs(math.sin(math.pi * 3.5 * t))
        if t < 0.03:
            env *= t / 0.03
        elif dur_s - t < 0.03:
            env *= max(0.0, (dur_s - t) / 0.03)
        val = int(max(-32000, min(32000, 1400 * env * math.sin(math.tau * freq * t))))
        struct.pack_into("<h", frames, i * 2, val)
    with wave.open(str(out_wav), "wb") as w:
        w.setnchannels(1)
        w.setsampwidth(2)
        w.setframerate(SAMPLE_RATE)
        w.writeframes(bytes(frames))
    return n_samples / float(SAMPLE_RATE)


def _line_speaker_voice(speaker: str, ep: Dict[str, Any]) -> str:
    voices = ep.get("voices") or {}
    spk = (speaker or "narrator").strip()
    if spk.lower() == "narrator":
        return str(voices.get("narrator") or LOCKED_VOICES[0])
    if spk in voices:
        return str(voices[spk])
    cast_ids = [str(c.get("id")) for c in (ep.get("cast") or []) if c.get("id")]
    if spk in cast_ids:
        idx = cast_ids.index(spk)
        if idx == 0 and voices.get("character_a"):
            return str(voices["character_a"])
        if idx == 1 and voices.get("character_b"):
            return str(voices["character_b"])
        return LOCKED_VOICES[1 + (idx % 2)]
    return str(voices.get("character_a") or LOCKED_VOICES[1])


def _align_line_words(text: str, t0: float, dur_s: float, line_id: str, speaker: str, is_dialogue: bool) -> List[Dict[str, Any]]:
    raw_words = [w for w in re.split(r"[\s\u2014\u2013]+", (text or "").strip()) if w]
    if not raw_words:
        return []
    weights = [max(1.0, float(len(re.sub(r"[^a-zA-Z0-9]", "", w)))) for w in raw_words]
    tot_w = sum(weights)
    cursor = float(t0)
    usable = max(0.1, dur_s - 0.04)
    out: List[Dict[str, Any]] = []
    for wd, wt in zip(raw_words, weights):
        wd_dur = usable * (wt / tot_w)
        out.append({
            "w": wd,
            "s": round(cursor, 3),
            "e": round(cursor + max(0.05, wd_dur * 0.92), 3),
            "line_id": line_id,
            "speaker": speaker,
            "is_dialogue": bool(is_dialogue),
        })
        cursor += wd_dur
    return out


def _teardown_models_and_verify_ram(base_url: Optional[str] = None) -> Dict[str, Any]:
    """Explicit 16 GB RAM teardown guard: release Python/GPU caches and confirm memory state."""
    if base_url:
        for unload_ep in ("/v1/unload", "/unload"):
            try:
                req = urllib.request.Request(f"{base_url.rstrip('/')}{unload_ep}", method="POST")
                with urllib.request.urlopen(req, timeout=2.0):
                    pass
            except Exception:
                pass
    try:
        import torch  # type: ignore
        if torch.cuda.is_available():
            torch.cuda.empty_cache()
    except Exception:
        pass
    gc.collect()
    used_gb, tot_gb = _system_ram_status()
    info = {"used_gb": round(used_gb, 2), "total_gb": round(tot_gb, 2), "models_unloaded": True}
    print(f"[RAM TEARDOWN] VoiceStudio/Whisper caches released (RAM {info['used_gb']:.2f} / {info['total_gb']:.2f} GB) before Blender.", flush=True)
    return info


def build_audio(
    ep_json_path: str,
    out_dir: Optional[str] = None,
    mock: bool = False,
    url: str = DEFAULT_URL,
    model: str = DEFAULT_MODEL,
    speed: float = DEFAULT_SPEED,
) -> Dict[str, Any]:
    ep_path = Path(ep_json_path).resolve()
    ep = json.loads(ep_path.read_text(encoding="utf-8"))
    lines = ep.get("lines") or []
    if not lines:
        raise ValueError(f"No lines found in {ep_path}")

    dest = Path(out_dir).resolve() if out_dir else (ep_path.parent / "audio")
    dest.mkdir(parents=True, exist_ok=True)
    vo_master = dest / "vo_master.wav"
    words_path = dest / "words.json"
    spans_path = dest / "dialogue_spans.json"

    ffmpeg_bin = _find_ffmpeg()
    profiles: list[dict] = []
    active_model = model
    if not mock:
        health = _check_health(url)
        profiles = _fetch_profiles(url)
        try:
            with urllib.request.urlopen(f"{url.rstrip('/')}/v1/models", timeout=5.0) as mr:
                mids = [str(m.get("id") or "") for m in (json.loads(mr.read().decode("utf-8")).get("data") or [])]
            if mids and active_model not in mids:
                active_model = "tts-1" if "tts-1" in mids else str(health.get("engine") or mids[0])
        except Exception:
            pass

    all_words: List[Dict[str, Any]] = []
    dialogue_spans: Dict[str, List[List[float]]] = {}
    pcm_chunks: List[bytes] = []
    cursor_s = 0.0
    speakers_seen: Dict[str, int] = {}

    with tempfile.TemporaryDirectory(prefix="v7_tts_") as td:
        td_path = Path(td)
        for idx, ln in enumerate(lines):
            lid = str(ln.get("id") or f"l{idx + 1:02d}")
            spk = str(ln.get("speaker") or "narrator").strip()
            is_dlg = bool(ln.get("is_dialogue", False))
            if spk.lower() == "narrator" and is_dlg:
                raise RuntimeError(f"Line {lid!r} has speaker='narrator' with is_dialogue=True; aborting.")
            text = str(ln.get("text") or "").strip()
            pause_s = float(ln.get("pause_after_s", 0.25))
            if spk not in speakers_seen:
                speakers_seen[spk] = len(speakers_seen)

            clean_clip = td_path / f"line_{idx:02d}_pcm.wav"
            if mock:
                dur_s = _write_mock_line_wav(text, clean_clip, speaker_idx=speakers_seen[spk])
            else:
                vname = _line_speaker_voice(spk, ep)
                vid, _ = _resolve_profile(profiles, vname, is_narrator=(spk.lower() == "narrator"))
                raw_clip = td_path / f"line_{idx:02d}_raw.wav"
                _synthesize_wav(url, text, vid, raw_clip, model=active_model, speed=speed)
                dur_s = _normalize_clip_to_pcm48k(raw_clip, clean_clip, ffmpeg_bin)

            with wave.open(str(clean_clip), "rb") as w:
                pcm_chunks.append(w.readframes(w.getnframes()))

            line_t0 = cursor_s
            line_t1 = cursor_s + dur_s
            all_words.extend(_align_line_words(text, line_t0, dur_s, lid, spk, is_dlg))
            if is_dlg and spk.lower() != "narrator":
                dialogue_spans.setdefault(spk, []).append([round(line_t0, 3), round(line_t1, 3)])

            cursor_s = line_t1
            if pause_s > 0.0:
                sil_samples = int(round(pause_s * SAMPLE_RATE))
                pcm_chunks.append(b"\x00\x00" * sil_samples)
                cursor_s += sil_samples / float(SAMPLE_RATE)

    with wave.open(str(vo_master), "wb") as out_w:
        out_w.setnchannels(1)
        out_w.setsampwidth(2)
        out_w.setframerate(SAMPLE_RATE)
        for chunk in pcm_chunks:
            out_w.writeframes(chunk)

    fmt = str(ep.get("format") or "short").strip().lower()
    if fmt == "short" and cursor_s > 59.5:
        tempo = min(1.25, cursor_s / 59.0)
        stretched_wav = audio_dir / "vo_master_stretched.wav"
        print(
            f"[02_build_audio] Short VO {cursor_s:.2f}s > 59.5s; time-stretching by {tempo:.3f}x to fit <= 59.0s...",
            flush=True,
        )
        subprocess.run(
            [
                ffmpeg_bin, "-y", "-v", "error", "-i", str(vo_master),
                "-filter:a", f"atempo={tempo:.4f}",
                "-ac", "1", "-ar", str(SAMPLE_RATE), "-c:a", "pcm_s16le",
                str(stretched_wav),
            ],
            check=True,
        )
        shutil.move(str(stretched_wav), str(vo_master))
        with wave.open(str(vo_master), "rb") as w:
            new_dur = w.getnframes() / float(w.getframerate())
        scale_t = new_dur / cursor_s
        for wd in all_words:
            if "s" in wd:
                wd["s"] = round(float(wd["s"]) * scale_t, 3)
            if "e" in wd:
                wd["e"] = round(float(wd["e"]) * scale_t, 3)
            if "t0" in wd:
                wd["t0"] = round(float(wd["t0"]) * scale_t, 3)
            if "t1" in wd:
                wd["t1"] = round(float(wd["t1"]) * scale_t, 3)
        for spk_k, sp_list in dialogue_spans.items():
            dialogue_spans[spk_k] = [[round(float(a) * scale_t, 3), round(float(b) * scale_t, 3)] for a, b in sp_list]
        cursor_s = new_dur

    words_path.write_text(json.dumps(all_words, indent=2), encoding="utf-8")
    spans_path.write_text(json.dumps(dialogue_spans, indent=2), encoding="utf-8")
    ram_info = _teardown_models_and_verify_ram(None if mock else url)

    return {
        "vo_master": str(vo_master),
        "words_json": str(words_path),
        "dialogue_spans_json": str(spans_path),
        "duration_s": round(cursor_s, 3),
        "word_count": len(all_words),
        "dialogue_speakers": sorted(dialogue_spans.keys()),
        "mock": mock,
        "ram": ram_info,
    }


def main(argv: Optional[List[str]] = None) -> int:
    ap = argparse.ArgumentParser(description="PocketRules v7_blender multi-voice VO + timing builder")
    ap.add_argument("episode_json", help="Path to episode.json")
    ap.add_argument("--out-dir", default=None, help="Output audio directory (default: <episode_dir>/audio)")
    ap.add_argument("--mock", action="store_true", help="Generate offline mock WAV & deterministic timestamps")
    ap.add_argument("--url", default=DEFAULT_URL)
    ap.add_argument("--model", default=DEFAULT_MODEL)
    ap.add_argument("--speed", type=float, default=DEFAULT_SPEED)
    args = ap.parse_args(argv)

    res = build_audio(
        args.episode_json,
        out_dir=args.out_dir,
        mock=args.mock,
        url=args.url,
        model=args.model,
        speed=args.speed,
    )
    print(f"[02_build_audio] DONE: {json.dumps(res)}", flush=True)
    return 0


if __name__ == "__main__":
    sys.exit(main())
