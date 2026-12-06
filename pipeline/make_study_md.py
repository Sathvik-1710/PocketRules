"""Generate full competitor reverse-engineering dump & statistical framework metrics."""
import json
from pathlib import Path

ROOT = Path(r"D:\Roshan\PocketRules")
data = json.loads((ROOT / "data" / "competitor_study" / "analysis.json").read_text(encoding="utf-8"))
brief = json.loads((ROOT / "data" / "research_brief.json").read_text(encoding="utf-8"))["competitor_research"]

lines = ["# Competitor Frame-by-Frame & Verbatim Script Study (Raw Evidence)\n"]
lines.append("## 1. Quantitative Formula Benchmarks (10 Breakout Outliers Studied)\n")
lines.append("| Slug | Views | Views/Subs | Duration | Words | WPM | Scene Cuts | Avg s/Cut | 0-4s Hook |")
lines.append("|---|---:|---:|---:|---:|---:|---:|---:|---|")
for x in data:
    v = f"{x['views']:,d}" if x.get("views") else "—"
    v2s = f"{x['views_to_subs']}x" if x.get("views_to_subs") else "—"
    lines.append(
        f"| `{x['slug']}` | {v} | {v2s} | {x['duration_sec']}s | {x['word_count']} | {x['wpm']} | ~{x['estimated_cuts']} | {x['avg_sec_per_cut']}s | {x['hook_0_4s']} |"
    )

lines.append("\n## 2. Full Verbatim Scripts & Beat Timings\n")
for x in data:
    lines.append(f"### `{x['slug']}` ({x['duration_sec']}s · {x['word_count']}w · {x['wpm']} WPM)")
    lines.append(f"- **URL:** {x['url']}")
    lines.append(f"- **Hook (0-4s):** `{x['hook_0_4s']}`")
    lines.append(f"- **Twist / Anchor (4-10s):** `{x['beat_4_10s']}`")
    lines.append(f"- **Ending (last 5s):** `{x['ending_last_5s']}`")
    lines.append(f"- **Contact Sheet:** `{x['sheet_path']}`")
    lines.append("- **Transcript Segments:**")
    for s in x["full_transcript_segments"]:
        lines.append(f"  - `[{s['s']:5.2f}–{s['e']:5.2f}]` {s['text']}")
    lines.append("")

out = ROOT / "data" / "competitor_study" / "FULL_STUDY.md"
out.write_text("\n".join(lines), encoding="utf-8")
print(f"WROTE: {out} ({len(lines)} lines)")
