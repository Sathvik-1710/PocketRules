"""Analyze data/research_brief.json across all 17 competitor channels."""
import json
from pathlib import Path

b = json.loads(Path(r"D:\Roshan\PocketRules\data\research_brief.json").read_text(encoding="utf-8"))
cr = b["competitor_research"]

print("=== ALL CHANNELS SCANNED ===")
for c in cr["channels_scanned"]:
    if c.get("error"):
        print(f"{c.get('handle'):20s} | ERR: {c.get('error')}")
        continue
    print(
        f"{c['handle']:20s} | joined:{c['joined']} | subs:{c['subscribers']:>9,d} | "
        f"vids:{c['total_videos']:>4d} | totV:{c['total_views']:>11,d} | "
        f"med:{c['median_short_views']:>9,d} | avgV2S:{c['avg_views_to_subs']:>6.1f}x | ctry:{c.get('country') or '-'}"
    )

print("\n=== TOP 25 OUTLIERS (SORTED BY VIEWS/SUBS) ===")
for i, o in enumerate(cr["top_outliers"][:25], 1):
    print(
        f"{i:2d}. v2s:{o['views_to_subs']:>6.1f}x | med:{o['outlier_score']:>6.1f}x | "
        f"{o['duration_sec']:2d}s | {o['views']:>10,d}v | {o['likes']:>7,d}L ({o['like_rate_pct']:>4.1f}%) | "
        f"{o['channel']:19s} | {o['title']} | {o['url']}"
    )

print("\n=== YOUNGEST HIGH-VELOCITY CHANNELS (<12 MONTHS OLD) ===")
young = [c for c in cr["channels_scanned"] if not c.get("error") and (c.get("joined") or "") >= "2025-12-01"]
for c in sorted(young, key=lambda x: x["total_views"], reverse=True):
    print(f"* {c['handle']} (joined {c['joined']}): {c['subscribers']:,d} subs, {c['total_videos']} vids, {c['total_views']:,d} views, avgV2S={c['avg_views_to_subs']}x")
    for s in c.get("top_3_shorts", []):
        print(f"    TOP: {s['views']:>9,d}v ({s['v2s']}x sub) | {s['dur']}s | {s['title']} | {s['url']}")
    for s in c.get("bottom_3_shorts", []):
        print(f"    BOT: {s['views']:>9,d}v | {s['dur']}s | {s['title']}")
