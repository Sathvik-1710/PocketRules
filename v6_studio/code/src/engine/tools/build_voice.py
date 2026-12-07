"""Voice builder (en-US-AndrewNeural default, semantic beat prosody, <=160ms silence trimming)."""
from __future__ import annotations

import array
import asyncio
import inspect
import json
import re
import subprocess
import sys
import wave
from pathlib import Path

import edge_tts

TOOLS_DIR = Path(__file__).resolve().parent
if str(TOOLS_DIR) not in sys.path:
    sys.path.insert(0, str(TOOLS_DIR))

from audio_profiles import DEFAULT_VOICE, classify_beat_role, tone_for_beat, validate_voice_name  # noqa: E402
from script_gate import BANNED_OPENERS  # noqa: E402

ab_sample = "--ab-sample" in sys.argv[1:]
pos_args = [a for a in sys.argv[1:] if not a.startswith("--")]
vid = pos_args[0]
arg_voice = pos_args[1] if len(pos_args) > 1 else ""

root = Path(__file__).resolve().parents[3]
vdir = root / "src" / "videos" / vid
pdir = root / "public" / vid
pdir.mkdir(parents=True, exist_ok=True)

ep_meta: dict = {}
meta_path = vdir / "episode_meta.json"
if meta_path.exists():
    try:
        ep_meta = json.loads(meta_path.read_text(encoding="utf-8"))
    except Exception:
        ep_meta = {}

voice = validate_voice_name(arg_voice or str(ep_meta.get("voice") or DEFAULT_VOICE))
narration_style = str(ep_meta.get("narration_style") or "nolan_thriller")


def _shift_pct(val: str, delta: int) -> str:
    n = int(val.replace("%", "").replace("+", ""))
    r = n + delta
    return f"{'+' if r >= 0 else ''}{r}%"


def _shift_hz(val: str, delta: int) -> str:
    n = int(val.lower().replace("hz", "").replace("+", ""))
    r = n + delta
    return f"{'+' if r >= 0 else ''}{r}Hz"


def _split_clauses(text: str) -> list[str]:
    parts = [s.strip() for s in re.split(r"(?<=[.!?])\s+", text.strip()) if s.strip()]
    return parts if parts else [text.strip()]


def _clause_tone(base_rate: str, base_pitch: str, clause: str, idx: int) -> tuple[str, str]:
    """Varies prosody sentence-by-sentence inside a beat to avoid flat TTS monotony."""
    w_count = len(re.findall(r"[A-Za-z0-9$%'-]+", clause))
    has_num = bool(re.search(r"(\$\s*\d|\d+\s*%|\b\d+\s*times\b)", clause, re.I))
    r_del = 0
    p_del = 0
    if clause.endswith("?"):
        p_del += 3
        r_del += 1
    elif w_count <= 5:
        p_del += 2 if idx == 0 else -2
        r_del += 2
    elif has_num:
        r_del -= 2
        p_del += 1
    return _shift_pct(base_rate, r_del), _shift_hz(base_pitch, p_del)


scr_path = vdir / "script.txt"
raw_script = scr_path.read_text(encoding="utf-8").strip()
beats = re.findall(r"\[(\w+)\]\s*([^\[]+)", raw_script)
if not beats:
    raise SystemExit(f"SCRIPT ERROR: no [beat] markers found in {scr_path}")
if BANNED_OPENERS.search(beats[0][1].strip()):
    raise SystemExit("HOOK GATE FAILED: [hook] must open MID-ACTION (no meta/passive/history openers).")
if ab_sample:
    beats = beats[:2]

wav_path = pdir / ("voice_ab.wav" if ab_sample else "voice.wav")
words_path = vdir / "words.json"
timeline_path = vdir / "timeline.ts"

sig = inspect.signature(edge_tts.Communicate.__init__)
has_boundary = "boundary" in sig.parameters


def _ffmpeg_cmd(args: list[str]) -> None:
    subprocess.run(["cmd", "/c", "ffmpeg", "-loglevel", "error", *args], check=True)


async def _synth_clause(idx: int, c_idx: int, rate: str, pitch: str, text: str):
    kw = {"rate": rate, "pitch": pitch}
    if has_boundary:
        kw["boundary"] = "WordBoundary"
    comm = edge_tts.Communicate(text, voice, **kw)
    mp3 = pdir / f"_b{idx}_{c_idx}.mp3"
    cwav = pdir / f"_b{idx}_{c_idx}.wav"
    words = []
    with mp3.open("wb") as f:
        async for chunk in comm.stream():
            if chunk["type"] == "audio":
                f.write(chunk["data"])
            elif chunk["type"] == "WordBoundary":
                s = round(chunk["offset"] / 1e7, 3)
                e = round((chunk["offset"] + chunk["duration"]) / 1e7, 3)
                words.append({"w": chunk["text"], "s": s, "e": e})
    _ffmpeg_cmd(["-y", "-i", str(mp3), "-ar", "48000", "-ac", "1", "-c:a", "pcm_s16le", str(cwav)])
    mp3.unlink(missing_ok=True)
    return cwav, words


async def synth_beat(idx: int, name: str, text: str):
    base_rate, base_pitch = tone_for_beat(name, narration_style)
    clauses = _split_clauses(text)
    sr_local = 48000
    beat_pcm = array.array("h")
    beat_words = []
    offset_s = 0.0
    for c_idx, clause in enumerate(clauses):
        rate, pitch = _clause_tone(base_rate, base_pitch, clause, c_idx)
        cwav, cwords = await _synth_clause(idx, c_idx, rate, pitch, clause)
        with wave.open(str(cwav), "rb") as wf:
            cpcm = array.array("h")
            cpcm.frombytes(wf.readframes(wf.getnframes()))
        cwav.unlink(missing_ok=True)
        if not cwords:
            continue
        lead = max(0, int((cwords[0]["s"] - 0.020) * sr_local))
        pad_tail = 0.095 if c_idx + 1 < len(clauses) else 0.105
        tail = min(len(cpcm), int((cwords[-1]["e"] + pad_tail) * sr_local))
        seg = cpcm[lead:tail]
        t_shift = offset_s - (lead / sr_local)
        for wd in cwords:
            beat_words.append({
                "w": wd["w"],
                "s": round(max(0.0, wd["s"] + t_shift), 3),
                "e": round(max(0.0, wd["e"] + t_shift), 3),
            })
        beat_pcm.extend(seg)
        offset_s += len(seg) / sr_local
    bwav = pdir / f"_b{idx}.wav"
    with wave.open(str(bwav), "wb") as wf:
        wf.setnchannels(1); wf.setsampwidth(2); wf.setframerate(sr_local)
        wf.writeframes(beat_pcm.tobytes())
    return bwav, beat_words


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


for b_idx, (bwav, words) in enumerate(beat_data):
    role = classify_beat_role(beats[b_idx][0])
    # Cap every inter-word & inter-beat silence <= 145ms so automated Audio QC (<= 160ms) passes cleanly
    max_gap = 0.145
    with wave.open(str(bwav), "rb") as wf:
        pcm = array.array("h")
        pcm.frombytes(wf.readframes(wf.getnframes()))
    bwav.unlink(missing_ok=True)
    if not words:
        continue
    base_t = len(out_pcm) / sr
    n = len(pcm)
    lead = max(0, int((words[0]["s"] - 0.020) * sr))
    cursor = lead
    cum_cut = lead / sr
    for i, wd in enumerate(words):
        ws = max(cursor, int(wd["s"] * sr))
        if i > 0:
            prev_end = int(words[i - 1]["e"] * sr)
            if (ws - prev_end) / sr > max_gap:
                ka = min(ws, prev_end + int(0.075 * sr))
                kb = max(ka, ws - int(0.045 * sr))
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
    tail = min(n, int((words[-1]["e"] + (0.105 if role in ("fakeout", "tension", "escalate") else 0.095)) * sr))
    append_seg(out_pcm, pcm[cursor:tail])

raw_wav = pdir / "voice_stitched.wav"
with wave.open(str(raw_wav), "wb") as wf:
    wf.setnchannels(1); wf.setsampwidth(2); wf.setframerate(sr)
    wf.writeframes(out_pcm.tobytes())

vocal_af = (
    "highpass=f=85,"
    "equalizer=f=180:width_type=o:width=1.2:g=2.0,"
    "equalizer=f=3400:width_type=o:width=1.4:g=2.5,"
    "acompressor=threshold=-18dB:ratio=2.8:attack=12:release=110,"
    "loudnorm=I=-14.1:TP=-1.5:LRA=3.2"
)
_ffmpeg_cmd(["-y", "-i", str(raw_wav), "-af", vocal_af, "-ar", "48000", "-ac", "1", "-c:a", "pcm_s16le", str(wav_path)])
raw_wav.unlink(missing_ok=True)

if ab_sample:
    print(f"AB VOICE SAMPLE READY: {wav_path} | style={narration_style} | dur={len(out_pcm)/sr:.2f}s | words={len(all_words)}")
    sys.exit(0)

words_path.write_text(json.dumps(all_words, indent=2), encoding="utf-8")
from audio_engine import export_captions_srt  # noqa: E402
export_captions_srt(words_path, pdir / "captions.srt")
subprocess.run(
    [sys.executable, str(TOOLS_DIR / "timeline.py"),
     str(scr_path), str(words_path), str(wav_path), str(timeline_path)],
    check=True,
)
print(f"STAGE 1 VOICE FROZEN: {voice} ({narration_style}) | dur={len(out_pcm)/sr:.2f}s | words={len(all_words)} | pauses_trimmed={cuts}")
