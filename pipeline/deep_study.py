"""Download & locally reverse-engineer top competitor Tall-Tale Shorts (frames, cuts, verbatim script, hook)."""
from __future__ import annotations

import json
import os
import pathlib
import re
import subprocess
import sys

ROOT = pathlib.Path(r"D:\Roshan\PocketRules")
OUT_DIR = ROOT / "data" / "competitor_study"
VENV_YT = ROOT / "pipeline" / ".venv" / "Scripts" / "yt-dlp.exe"
BRIEF = ROOT / "data" / "research_brief.json"
WHISPER_SNAP = sorted((ROOT / "models" / "hf_cache" / "models--Systran--faster-whisper-base.en" / "snapshots").iterdir())[0]

TARGETS = [
    ("DanielShortClips_locksmiths", "https://www.youtube.com/shorts/5rYCB6AlVQY"),
    ("DanielShortClips_popcorn", "https://www.youtube.com/shorts/PTJPXvb8KRA"),
    ("MontraExplains_buffets", "https://www.youtube.com/shorts/pKzoGkTGgK4"),
    ("notsodumbtoons_chalk", "https://www.youtube.com/shorts/ISa-BQDzubg"),
    ("notsodumbtoons_minibar", "https://www.youtube.com/shorts/Gm8eSaST2Fg"),
    ("OddLoopClips1_mpemba", "https://www.youtube.com/shorts/b6v9ylM80oA"),
    ("WobbleWorks55_haircut", "https://www.youtube.com/shorts/BH923G_PuMw"),
    ("JohnnySlacks_sword", "https://www.youtube.com/shorts/pIe9VzSO_zE"),
    ("Celyxi_pickpocket", "https://www.youtube.com/shorts/7bkP_oiFCQ4"),
    ("UraStories_ponytail", "https://www.youtube.com/shorts/aI4ukjPXh2Q"),
]


def download_all():
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    for slug, url in TARGETS:
        mp4 = OUT_DIR / f"{slug}.mp4"
        if mp4.exists() and mp4.stat().st_size > 100_000:
            print(f"SKIP (exists): {slug}")
            continue
        print(f"DL: {slug} <- {url}")
        cmd = [
            str(VENV_YT),
            "--no-playlist",
            "--no-warnings",
            "-f", "bv*[height<=720][ext=mp4]+ba[ext=m4a]/b[ext=mp4]/b",
            "--merge-output-format", "mp4",
            "-o", str(mp4),
            url,
        ]
        r = subprocess.run(cmd, capture_output=True, text=True)
        if r.returncode != 0 or not mp4.exists():
            print(f"  WARN failed {slug}: {r.stderr.strip()[:200]}")
        else:
            print(f"  OK {mp4.name} ({mp4.stat().st_size // 1024} KB)")


def analyze_all():
    import numpy as np
    from faster_whisper import WhisperModel

    model = WhisperModel(str(WHISPER_SNAP), device="cpu", compute_type="int8", local_files_only=True)
    brief = json.loads(BRIEF.read_text(encoding="utf-8"))["competitor_research"]
    by_id = {o["video_id"]: o for o in brief.get("top_outliers", [])}

    results = []
    for slug, url in TARGETS:
        mp4 = OUT_DIR / f"{slug}.mp4"
        if not mp4.exists():
            print(f"MISSING {slug}")
            continue
        vid = url.rstrip("/").split("/")[-1]
        meta = by_id.get(vid, {})

        # 1. Exact duration
        dur = float(subprocess.run(
            ["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", str(mp4)],
            capture_output=True, text=True, check=True,
        ).stdout.strip())

        # 2. Extract mono 16k audio & transcribe verbatim
        raw = subprocess.run(
            ["ffmpeg", "-v", "error", "-i", str(mp4), "-ac", "1", "-ar", "16000", "-f", "f32le", "-"],
            capture_output=True, check=True,
        ).stdout
        segs, _ = model.transcribe(np.frombuffer(raw, dtype=np.float32), word_timestamps=True, vad_filter=False)
        segs_list = []
        all_words = []
        for s in segs:
            txt = s.text.strip()
            segs_list.append({"s": round(s.start, 2), "e": round(s.end, 2), "text": txt})
            for w in (s.words or []):
                all_words.append({"s": round(w.start, 2), "e": round(w.end, 2), "w": w.word.strip()})

        full_text = " ".join(x["text"] for x in segs_list).strip()
        w_count = len(full_text.split())
        wpm = round(w_count / max(0.1, dur / 60.0))

        # 3. Scene cuts via ffmpeg scdet / scene filter
        sc = subprocess.run(
            ["ffmpeg", "-i", str(mp4), "-vf", "select='gt(scene,0.22)',showinfo", "-f", "null", "-"],
            capture_output=True, text=True,
        )
        cut_times = [0.0]
        for m in re.finditer(r"pts_time:([\d.]+)", sc.stderr):
            t = round(float(m.group(1)), 2)
            if t - cut_times[-1] >= 0.4:
                cut_times.append(t)

        # 4. Timestamped 1.0s contact sheet (high-legibility 216x384 tiles, 9 cols)
        sheet = OUT_DIR / f"{slug}_sheet.jpg"
        vf = "fps=1,scale=216:384,drawtext=text='%{pts\\:hms}':x=6:y=6:fontsize=20:fontcolor=white:box=1:boxcolor=black@0.75,tile=9x8:padding=3:color=black"
        r = subprocess.run(
            ["ffmpeg", "-v", "error", "-y", "-i", str(mp4), "-vf", vf, "-frames:v", "1", "-q:v", "3", str(sheet)],
            capture_output=True, text=True,
        )
        if r.returncode != 0:
            # Fallback without drawtext if fontconfig issues
            vf2 = "fps=1,scale=216:384,tile=9x8:padding=3:color=black"
            subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(mp4), "-vf", vf2, "-frames:v", "1", "-q:v", "3", str(sheet)], check=True)

        hook_0_4 = " ".join(w["w"] for w in all_words if w["s"] <= 4.0).strip()
        beat_4_10 = " ".join(w["w"] for w in all_words if 4.0 < w["s"] <= 10.0).strip()
        last_4 = " ".join(w["w"] for w in all_words if w["s"] >= max(0, dur - 5.0)).strip()

        row = {
            "slug": slug,
            "url": url,
            "title": meta.get("title", slug),
            "channel": meta.get("channel", slug.split("_")[0]),
            "views": meta.get("views"),
            "views_to_subs": meta.get("views_to_subs"),
            "duration_sec": round(dur, 2),
            "word_count": w_count,
            "wpm": wpm,
            "estimated_cuts": len(cut_times),
            "avg_sec_per_cut": round(dur / max(1, len(cut_times)), 2),
            "cut_timestamps": cut_times,
            "hook_0_4s": hook_0_4,
            "beat_4_10s": beat_4_10,
            "ending_last_5s": last_4,
            "full_transcript_segments": segs_list,
            "full_text": full_text,
            "sheet_path": str(sheet),
        }
        results.append(row)
        print(f"OK {slug:28s} | {dur:5.1f}s | {w_count:3d}w ({wpm} WPM) | ~{len(cut_times):2d} cuts | HOOK: {hook_0_4}")

    out_json = OUT_DIR / "analysis.json"
    out_json.write_text(json.dumps(results, indent=2), encoding="utf-8")
    print(f"\nSAVED: {out_json}")


if __name__ == "__main__":
    mode = sys.argv[1] if len(sys.argv) > 1 else "download"
    if mode == "download":
        download_all()
    elif mode == "analyze":
        analyze_all()
    else:
        raise SystemExit(f"Unknown mode: {mode}")
