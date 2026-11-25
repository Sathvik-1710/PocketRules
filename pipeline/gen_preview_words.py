import asyncio, json, pathlib
import edge_tts

VOICE = "en-US-AndrewNeural"

async def get_line_word_events(text):
    clean_text = text.replace('\u2014', ' - ')
    c = edge_tts.Communicate(clean_text, VOICE, boundary="WordBoundary")
    words = []
    async for item in c.stream():
        if item.get("type") == "WordBoundary":
            words.append({
                "w": item["text"],
                "offset": item["offset"],
                "duration": item["duration"]
            })
    return words

async def main():
    lines_path = pathlib.Path(r"D:\Roshan\PocketRules\data\lines.json")
    out_path = pathlib.Path(r"D:\Roshan\PocketRules\pipeline\words_preview.json")
    
    with open(lines_path, "r", encoding="utf-8") as f:
        data = json.load(f)
    
    lines = data.get("lines", [])
    all_words = []
    
    for line in lines:
        line_idx = line["i"]
        line_text = line["text"]
        l_start = float(line["start"])
        l_end = float(line["end"])
        l_dur = l_end - l_start
        
        raw_words = await get_line_word_events(line_text)
        
        if not raw_words:
            # Fallback split if empty
            tokens = [t.strip('.,?!"') for t in line_text.split() if t.strip('.,?!"')]
            step = l_dur / max(1, len(tokens))
            for k, token in enumerate(tokens):
                all_words.append({
                    "w": token,
                    "line": line_idx,
                    "s": round(l_start + k * step, 3),
                    "e": round(l_start + (k + 1) * step, 3)
                })
            continue

        tts_first_offset = raw_words[0]["offset"]
        tts_last_end = raw_words[-1]["offset"] + raw_words[-1]["duration"]
        tts_span = max(1, tts_last_end - tts_first_offset)
        
        for w in raw_words:
            norm_start = (w["offset"] - tts_first_offset) / tts_span
            norm_end = ((w["offset"] + w["duration"]) - tts_first_offset) / tts_span
            
            w_start = round(l_start + norm_start * l_dur, 3)
            w_end = round(l_start + norm_end * l_dur, 3)
            
            clean_word = w["w"].strip('.,?!"“”()')
            if clean_word:
                all_words.append({
                    "w": clean_word,
                    "line": line_idx,
                    "s": w_start,
                    "e": max(w_end, round(w_start + 0.05, 3))
                })

    with open(out_path, "w", encoding="utf-8") as f:
        json.dump(all_words, f, indent=1)

    print(f"Generated {len(all_words)} word timings in words_preview.json across {len(lines)} lines.")

asyncio.run(main())
