import asyncio, json, pathlib, re, shutil, subprocess, tempfile, wave
import edge_tts

ROOT = pathlib.Path(r"D:\Roshan\PocketRules")
PIPE = ROOT / "pipeline"
DATA = ROOT / "data"
PREVIEW_SCRIPT = PIPE / "script_preview.json"
TARGET_SCRIPT = ROOT / "script.json"

VOICE = "en-US-AndrewNeural"
SR = 24000

def sanitize_for_tts(text: str) -> str:
    t = text.replace("\u2014", ", ").replace("\u2013", ", ")
    t = t.replace("\u2018", "'").replace("\u2019", "'")
    t = t.replace("\u201c", '"').replace("\u201d", '"')
    t = re.sub(r"\$(\d+(?:\.\d+)?)", r"\1 dollars", t)
    t = re.sub(r"\s+", " ", t).strip()
    return t

async def synth_line(idx: int, text: str, mp3_path: pathlib.Path) -> list[dict]:
    clean_text = sanitize_for_tts(text)
    last_err = None
    for attempt in range(1, 4):
        try:
            comm = edge_tts.Communicate(clean_text, VOICE, boundary="WordBoundary")
            words = []
            audio_bytes = bytearray()
            async for chunk in comm.stream():
                ctype = chunk.get("type")
                if ctype == "audio":
                    audio_bytes.extend(chunk["data"])
                elif ctype == "WordBoundary":
                    words.append({
                        "w": chunk["text"],
                        "s_rel": chunk["offset"] / 10_000_000.0,
                        "e_rel": (chunk["offset"] + chunk["duration"]) / 10_000_000.0,
                    })
            if not audio_bytes:
                raise RuntimeError("Empty audio buffer")
            mp3_path.write_bytes(audio_bytes)
            return words
        except Exception as e:
            last_err = e
            print(f"  [line {idx}] attempt {attempt} failed: {e}")
            await asyncio.sleep(0.8 * attempt)
    raise RuntimeError(f"Line {idx} failed after 3 attempts: {last_err}")

def mp3_to_pcm_wav(mp3_path: pathlib.Path, wav_path: pathlib.Path) -> tuple[bytes, float]:
    subprocess.run(
        ["ffmpeg", "-y", "-v", "error", "-i", str(mp3_path),
         "-ar", str(SR), "-ac", "1", "-c:a", "pcm_s16le", str(wav_path)],
        check=True
    )
    with wave.open(str(wav_path), "rb") as wf:
        frames = wf.readframes(wf.getnframes())
        dur = wf.getnframes() / float(wf.getframerate())
    return frames, dur

def silence_bytes(seconds: float) -> bytes:
    n_samples = max(0, int(round(seconds * SR)))
    return b"\x00\x00" * n_samples

def backup_once(path: pathlib.Path):
    bak = path.with_suffix(path.suffix + ".bak")
    if path.exists() and not bak.exists():
        shutil.copy2(path, bak)

async def main():
    script = json.loads(PREVIEW_SCRIPT.read_text(encoding="utf-8"))
    script["voice"] = VOICE

    backup_once(TARGET_SCRIPT)
    TARGET_SCRIPT.write_text(json.dumps(script, indent=2, ensure_ascii=False), encoding="utf-8")

    lead = float(script.get("lead", 0.45))
    gap = float(script.get("gap", 0.32))
    outro = float(script.get("outro", 0.9))

    pcm_chunks = [silence_bytes(lead)]
    cursor = lead
    lines_out = []
    words_out = []

    with tempfile.TemporaryDirectory() as tmp:
        tmp_dir = pathlib.Path(tmp)
        for idx, item in enumerate(script["lines"]):
            mp3_p = tmp_dir / f"line_{idx}.mp3"
            wav_p = tmp_dir / f"line_{idx}.wav"

            raw_words = await synth_line(idx, item["text"], mp3_p)
            frames, dur = mp3_to_pcm_wav(mp3_p, wav_p)
            print(f"  [line {idx}] {dur:.2f}s | {len(raw_words)} words")

            l_start = round(cursor, 3)
            l_end = round(cursor + dur, 3)
            lines_out.append({
                "i": idx,
                "text": item["text"],
                "start": l_start,
                "end": l_end,
            })

            for w in raw_words:
                clean_w = w["w"].strip('.,?!"\u201c\u201d()')
                if not clean_w:
                    continue
                ws = round(cursor + w["s_rel"], 3)
                we = round(max(ws + 0.05, cursor + w["e_rel"]), 3)
                words_out.append({"w": clean_w, "line": idx, "s": ws, "e": we})

            pcm_chunks.append(frames)
            cursor += dur

            if idx < len(script["lines"]) - 1:
                line_gap = float(item.get("gap", gap))
                pcm_chunks.append(silence_bytes(line_gap))
                cursor += line_gap
                await asyncio.sleep(0.35)

    pcm_chunks.append(silence_bytes(outro))
    total_dur = round(cursor + outro, 3)

    DATA.mkdir(parents=True, exist_ok=True)
    narration_wav = DATA / "narration.wav"
    lines_json = DATA / "lines.json"
    words_json = DATA / "words.json"

    for p in (narration_wav, lines_json, words_json):
        backup_once(p)

    with wave.open(str(narration_wav), "wb") as wf:
        wf.setnchannels(1)
        wf.setsampwidth(2)
        wf.setframerate(SR)
        wf.writeframes(b"".join(pcm_chunks))

    lines_payload = {
        "duration": total_dur,
        "voice": VOICE,
        "speed": script.get("speed", 1.0),
        "lines": lines_out,
    }
    lines_json.write_text(json.dumps(lines_payload, indent=1, ensure_ascii=False), encoding="utf-8")
    words_json.write_text(json.dumps(words_out, indent=1, ensure_ascii=False), encoding="utf-8")

    print(f"narration.wav: {total_dur}s | {len(lines_out)} lines | {len(words_out)} words ({VOICE})")

if __name__ == "__main__":
    asyncio.run(main())
