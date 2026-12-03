import asyncio, inspect, json, re, subprocess, sys
from pathlib import Path
import edge_tts

vid = sys.argv[1]
voice = sys.argv[2] if len(sys.argv) > 2 else "en-US-BrianNeural"
rate = sys.argv[3] if len(sys.argv) > 3 else "+10%"

root = Path(__file__).resolve().parents[3]
vdir = root / "src" / "videos" / vid
pdir = root / "public" / vid
pdir.mkdir(parents=True, exist_ok=True)

scr_path = vdir / "script.txt"
raw_script = scr_path.read_text(encoding="utf-8").strip()
clean_text = re.sub(r"\[(\w+)\]\s*", "", raw_script)
clean_text = re.sub(r"\s+", " ", clean_text).strip()

mp3_path = pdir / "voice_raw.mp3"
wav_path = pdir / "voice.wav"
words_path = vdir / "words.json"
timeline_path = vdir / "timeline.ts"

async def synth():
    sig = inspect.signature(edge_tts.Communicate.__init__)
    kw = {"rate": rate}
    if "boundary" in sig.parameters:
        kw["boundary"] = "WordBoundary"
    comm = edge_tts.Communicate(clean_text, voice, **kw)
    words = []
    with mp3_path.open("wb") as f:
        async for chunk in comm.stream():
            if chunk["type"] == "audio":
                f.write(chunk["data"])
            elif chunk["type"] == "WordBoundary":
                s = round(chunk["offset"] / 1e7, 3)
                e = round((chunk["offset"] + chunk["duration"]) / 1e7, 3)
                words.append({"w": chunk["text"], "s": s, "e": e})
    return words

words = asyncio.run(synth())
words_path.write_text(json.dumps(words, indent=2), encoding="utf-8")

subprocess.run([
    "ffmpeg", "-y", "-i", str(mp3_path),
    "-af", "loudnorm=I=-14:TP=-2.0:LRA=2.5",
    "-ar", "48000", "-ac", "1", str(wav_path)
], check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)

subprocess.run([
    sys.executable, str(root / "src" / "engine" / "tools" / "timeline.py"),
    str(scr_path), str(words_path), str(wav_path), str(timeline_path)
], check=True)

print(f"STAGE 1 FROZEN: {wav_path.name} | words={len(words)} | timeline.ts ready")