#!/usr/bin/env python3
"""Pocket Rules — T20 Publish Packet Generator (`tools/make_publish_packet.py`).

Deterministic, offline, zero-LLM generator producing alongside a rendered MP4:
  - renders/<name>.publish.json
  - renders/<name>.publish.txt
  - renders/<name>.frame0.jpg  (frame 0 at 1080x1920 via ffmpeg)

Uses ONLY fields from script.json (plus optional data/sfx_credits.txt); missing fields
are recorded literally as "not found" and never invented.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import re
import subprocess
import sys
from datetime import datetime, timedelta, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DEFAULT_SCRIPT = ROOT / "script.json"
STYLE_LOCK_PATH = ROOT / "pipeline" / "gate" / "style.lock.json"
SFX_CREDITS_PATH = ROOT / "data" / "sfx_credits.txt"
IST = timezone(timedelta(hours=5, minutes=30))

ADVICE_PATTERNS = [
    re.compile(r"\b(you should|you need to|invest in|buy this|buy it now|sell your|put your money)\b", re.I),
    re.compile(r"\b(guaranteed return|get rich|make \$?\d+|financial advice)\b", re.I),
    re.compile(r"\b(did you know|have you ever|in this video|today we|let me tell you)\b", re.I),
]
LINK_RE = re.compile(r"(https?://\S+|www\.\S+|\b\S+\.(com|in|io|co|org|net|ly|gg)/\S*|\blink in bio\b)", re.I)


def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(65536), b""):
            h.update(chunk)
    return h.hexdigest()


def extract_frame0(mp4_path: Path, out_jpg: Path) -> tuple[int, int]:
    out_jpg.parent.mkdir(parents=True, exist_ok=True)
    cmd = [
        "ffmpeg", "-y", "-v", "error",
        "-i", str(mp4_path),
        "-vf", "select=eq(n\\,0)",
        "-vframes", "1",
        "-q:v", "2",
        str(out_jpg),
    ]
    res = subprocess.run(cmd, capture_output=True, text=True)
    if res.returncode != 0 or not out_jpg.exists():
        raise RuntimeError(f"ffmpeg frame0 extract failed: {res.stderr.strip()}")
    probe = subprocess.run(
        [
            "ffprobe", "-v", "error", "-select_streams", "v:0",
            "-show_entries", "stream=width,height", "-of", "csv=s=x:p=0",
            str(out_jpg),
        ],
        capture_output=True, text=True, check=True,
    )
    dims = probe.stdout.strip().split("x")
    return int(dims[0]), int(dims[1])


def clean_title(raw: str | None, max_len: int = 50) -> str:
    if not raw or not str(raw).strip():
        return "not found"
    s = re.sub(r"\s*#\S+", "", str(raw))
    s = re.sub(r"\s+", " ", s).strip()
    if s.upper() == s and any(c.isalpha() for c in s):
        s = s.title()
    if len(s) <= max_len:
        return s
    cut = s[: max_len + 1]
    sp = cut.rfind(" ")
    if sp >= 20:
        cut = cut[:sp]
    else:
        cut = s[:max_len]
    return cut.rstrip(" ,;:-")


def strip_links(text: str) -> str:
    cleaned = LINK_RE.sub("", text)
    cleaned = re.sub(r"\s{2,}", " ", cleaned).strip()
    return cleaned


def scan_advice_guard(texts: dict[str, str], lock_cfg: dict) -> list[dict]:
    patterns = list(ADVICE_PATTERNS)
    banned_openers = (lock_cfg.get("script_style") or {}).get("banned_openers") or []
    for op in banned_openers:
        if op:
            patterns.append(re.compile(r"\b" + re.escape(op) + r"\b", re.I))
    hits = []
    for field, val in texts.items():
        if not val or val == "not found":
            continue
        for pat in patterns:
            for m in pat.finditer(val):
                # Allow our required explicit disclaimer phrase
                ctx_slice = val[max(0, m.start() - 12): min(len(val), m.end() + 12)].lower()
                if m.group(0).lower() == "financial advice" and "not financial advice" in ctx_slice:
                    continue
                hits.append({"field": field, "match": m.group(0), "pattern": pat.pattern})
    return hits


def dedup_hashtags(raw_tags: list[str] | None, limit: int) -> list[str]:
    out = []
    seen = set()
    for t in (raw_tags or []):
        tag = str(t).strip()
        if not tag:
            continue
        if not tag.startswith("#"):
            tag = "#" + re.sub(r"[^A-Za-z0-9_]", "", tag)
        low = tag.lower()
        if len(tag) > 1 and low not in seen:
            seen.add(low)
            out.append(tag)
        if len(out) >= limit:
            break
    return out


def build_packet(mp4_path: Path, script_path: Path, out_prefix: Path | None = None, sfx_credits_path: Path = SFX_CREDITS_PATH) -> tuple[dict, Path, Path, Path]:
    if not mp4_path.exists():
        raise FileNotFoundError(f"MP4 not found: {mp4_path}")
    if not script_path.exists():
        raise FileNotFoundError(f"Script JSON not found: {script_path}")

    script = json.loads(script_path.read_text(encoding="utf-8"))
    lock_cfg = json.loads(STYLE_LOCK_PATH.read_text(encoding="utf-8")) if STYLE_LOCK_PATH.exists() else {}
    gate_meta = script.get("_gate_meta") if isinstance(script.get("_gate_meta"), dict) else {}
    desc_meta = (
        script.get("description")
        if isinstance(script.get("description"), dict)
        else (gate_meta.get("description") if isinstance(gate_meta.get("description"), dict) else {})
    )
    story_meta = (
        script.get("story")
        if isinstance(script.get("story"), dict)
        else (gate_meta.get("story") if isinstance(gate_meta.get("story"), dict) else {})
    )

    lines = script.get("lines") or script.get("beats") or []
    first_line = str(lines[0].get("text", "")).strip() if lines and isinstance(lines[0], dict) else ""
    hook_title = str(script.get("hook_title") or "").strip()
    raw_title = str(script.get("title") or "").strip()
    yt_title = clean_title(raw_title or hook_title or None, max_len=100)

    yt_hook_line = first_line or hook_title or "not found"
    sources = script.get("sources") or ([] if not (script.get("source") or {}).get("name") else [script["source"]["name"]])
    source_line = str(sources[0]).strip() if sources else ""

    sfx_credits = "None"
    if sfx_credits_path.exists():
        txt = sfx_credits_path.read_text(encoding="utf-8").strip()
        if txt:
            sfx_credits = strip_links(txt)

    raw_hashtags = desc_meta.get("hashtags") if isinstance(desc_meta.get("hashtags"), list) else []
    yt_tags = dedup_hashtags(["#shorts"] + list(raw_hashtags), limit=3)
    ig_tags = dedup_hashtags(list(raw_hashtags) + ["#moneypsychology", "#behavioralscience", "#pocketrules", "#shorts"], limit=5)
    if len(ig_tags) < 3:
        ig_tags = ["#psychology", "#moneyhabits", "#pocketrules"]

    edu_label = "Animated dramatization for education, not financial advice."
    seo_summary = str(desc_meta.get("seo_summary") or "").strip()
    yt_desc_parts = [yt_hook_line]
    if seo_summary:
        yt_desc_parts.append(seo_summary)
    yt_desc_parts.append(edu_label)
    if source_line:
        yt_desc_parts.append(f"Source reference: {source_line}")
    if sfx_credits != "None":
        yt_desc_parts.append(f"Audio credits: {sfx_credits}")
    if yt_tags:
        yt_desc_parts.append(" ".join(yt_tags))
    yt_description = strip_links("\n\n".join(yt_desc_parts))

    raw_seo_tags = desc_meta.get("seo_tags") if isinstance(desc_meta.get("seo_tags"), list) else []
    yt_api_tags = []
    seen_api_tags = set()
    for t in list(raw_seo_tags) + [h.lstrip("#") for h in yt_tags] + ["behavioral economics", "money psychology", "pocket rules", "personal finance psychology"]:
        clean_t = re.sub(r"\s+", " ", str(t).strip().lstrip("#"))
        if clean_t and clean_t.lower() not in seen_api_tags:
            seen_api_tags.add(clean_t.lower())
            yt_api_tags.append(clean_t)
        if len(yt_api_tags) >= 15:
            break

    big_q = str(story_meta.get("big_question") or "").strip()
    desc_q = str(desc_meta.get("question") or "").strip()
    pinned_q = big_q or desc_q or "not found"

    rule_line = str(gate_meta.get("rule_line") or script.get("rule_line") or "").strip()
    setting = str(gate_meta.get("setting") or script.get("setting") or "").strip()
    arc = str(gate_meta.get("arc") or script.get("arc") or "").strip()

    # Instagram caption: keyword-rich, strictly distinct from YouTube, 3..5 hashtags, no links
    custom_ig_hook = str(desc_meta.get("ig_caption_hook") or "").strip()
    ig_lead = custom_ig_hook or (
        f"{yt_title}: {rule_line}" if (yt_title != "not found" and rule_line) else (
            f"{yt_title} — why our brains fall into predictable everyday traps." if yt_title != "not found" else "not found"
        )
    )
    ig_body = (
        f"Visual breakdown in {setting.replace('_', ' ')} setting — {edu_label}"
        if setting else edu_label
    )
    ig_caption = strip_links(f"{ig_lead}\n\n{ig_body}\n\n{' '.join(ig_tags[:5])}")

    # Facebook caption: distinct wording again from both YouTube and Instagram
    custom_fb_hook = str(desc_meta.get("fb_caption_hook") or "").strip()
    fb_hook = custom_fb_hook or (
        f"Wait until the twist in '{yt_title}'." if yt_title != "not found" else "not found"
    )
    fb_mid = (
        f"Core behavior pattern: {rule_line} ({edu_label})"
        if rule_line else edu_label
    )
    fb_caption = strip_links(f"{fb_hook}\n{fb_mid}")
    fb_pinned = pinned_q if pinned_q == "not found" else f"Your take: {pinned_q}"

    # Guarantee non-identical platform texts
    if ig_caption == yt_description or fb_caption == yt_description or fb_caption == ig_caption:
        raise ValueError("Platform captions collided and became identical")

    mtime_utc = datetime.fromtimestamp(mp4_path.stat().st_mtime, tz=timezone.utc)
    mtime_ist = mtime_utc.astimezone(IST)
    mp4_hash = sha256_file(mp4_path)

    prefix = out_prefix if out_prefix is not None else (mp4_path.parent / mp4_path.stem)
    json_path = Path(str(prefix) + ".publish.json")
    txt_path = Path(str(prefix) + ".publish.txt")
    jpg_path = Path(str(prefix) + ".frame0.jpg")

    fw, fh = extract_frame0(mp4_path, jpg_path)

    all_texts = {
        "youtube.title": yt_title,
        "youtube.description": yt_description,
        "youtube.pinned_comment": pinned_q,
        "instagram.caption": ig_caption,
        "facebook.caption": fb_caption,
        "facebook.pinned_comment": fb_pinned,
    }
    advice_hits = scan_advice_guard(all_texts, lock_cfg)

    # Lookup previous episode's YouTube video from data/published.json for Shorts "Related Video" chaining
    related_yt = {"episode": "", "youtube_id": "", "title": "", "url": ""}
    pub_path = ROOT / "data" / "published.json"
    if pub_path.exists():
        try:
            pub_data = json.loads(pub_path.read_text(encoding="utf-8"))
            cur_m = re.match(r"^q(\d+)_", mp4_path.stem)
            cur_num = int(cur_m.group(1)) if cur_m else 999999
            best_num = -1
            for k, v in pub_data.items():
                if not isinstance(v, dict):
                    continue
                yt_id = str(v.get("youtube_id") or "").strip()
                if not yt_id:
                    continue
                km = re.match(r"^q(\d+)_", k)
                knum = int(km.group(1)) if km else 0
                if knum < cur_num and knum > best_num:
                    best_num = knum
                    related_yt = {
                        "episode": k,
                        "youtube_id": yt_id,
                        "title": str(v.get("title") or "").strip(),
                        "url": f"https://youtu.be/{yt_id}",
                    }
        except Exception:
            pass

    packet = {
        "episode": mp4_path.stem,
        "mp4_path": str(mp4_path),
        "mp4_sha256": mp4_hash,
        "frame0_path": str(jpg_path),
        "frame0_size": [fw, fh],
        "render_date_utc": mtime_utc.isoformat(),
        "render_date_ist": mtime_ist.isoformat(),
        "youtube": {
            "title": yt_title,
            "description": yt_description,
            "tags": yt_api_tags,
            "pinned_comment": pinned_q,
            "hashtags_count": len(yt_tags),
            "related_video": related_yt,
        },
        "instagram": {
            "caption": ig_caption,
            "hashtags_count": len(ig_tags[:5]),
        },
        "facebook": {
            "caption": fb_caption,
            "pinned_comment": fb_pinned,
        },
        "source_fields_used": {
            "title": raw_title or "not found",
            "hook_title": hook_title or "not found",
            "big_question": big_q or (desc_q or "not found"),
            "arc": arc or "not found",
            "setting": setting or "not found",
            "sfx_credits": sfx_credits,
        },
        "advice_guard_matches": advice_hits,
    }

    txt_lines = [
        f"EPISODE: {mp4_path.stem}",
        f"MP4 SHA256: {mp4_hash}",
        f"FRAME0 ({fw}x{fh}): {jpg_path}",
        f"RENDERED UTC: {mtime_utc.isoformat()}",
        f"RENDERED IST: {mtime_ist.isoformat()}",
        "",
        "=== YOUTUBE ===",
        f"TITLE ({len(yt_title)} chars): {yt_title}",
        "DESCRIPTION:",
        yt_description,
        "",
        f"PINNED COMMENT: {pinned_q}",
        f"RELATED VIDEO (YT Studio): {related_yt['title']} ({related_yt['url']})" if related_yt["youtube_id"] else "RELATED VIDEO (YT Studio): none logged yet",
        "",
        "=== INSTAGRAM ===",
        "CAPTION:",
        ig_caption,
        "",
        "=== FACEBOOK ===",
        "CAPTION:",
        fb_caption,
        f"PINNED COMMENT: {fb_pinned}",
        "",
        "=== ADVICE GUARD CHECK ===",
        f"Matches: {len(advice_hits)}" + (f" -> {advice_hits}" if advice_hits else " (clean)"),
        "",
        "=== ROSH REMINDERS (PUBLISH CHECKLIST) ===",
        "- YouTube 'Altered or synthetic content': No (frame-by-frame code-rendered cartoon; containsSyntheticMedia=False).",
        f"- Upload the clean MP4 directly from renders\\ with zero watermarks: {mp4_path}",
        "- Affiliate/hub links are OFF (T12 gated): do not add manual affiliate links.",
    ]

    json_path.parent.mkdir(parents=True, exist_ok=True)
    json_path.write_text(json.dumps(packet, indent=2, ensure_ascii=False), encoding="utf-8")
    txt_path.write_text("\n".join(txt_lines) + "\n", encoding="utf-8")
    return packet, json_path, txt_path, jpg_path


def main() -> int:
    ap = argparse.ArgumentParser(description="Pocket Rules T20 Publish Packet Generator")
    ap.add_argument("mp4", type=Path, help="Rendered MP4 path (e.g. renders/the_24_option_trap.mp4)")
    ap.add_argument("--script", type=Path, default=DEFAULT_SCRIPT, help="Source script JSON path")
    ap.add_argument("--out-prefix", type=Path, default=None, help="Optional output path prefix instead of renders/<stem>")
    args = ap.parse_args()

    packet, json_path, txt_path, jpg_path = build_packet(args.mp4, args.script, args.out_prefix)
    print(f"T20 PACKET OK: {json_path.name} | {txt_path.name} | {jpg_path.name} ({packet['frame0_size'][0]}x{packet['frame0_size'][1]})")
    print(f"  MP4 SHA256 : {packet['mp4_sha256']}")
    print(f"  YT title   : ({len(packet['youtube']['title'])}c) {packet['youtube']['title']}")
    print(f"  Advice hits: {len(packet['advice_guard_matches'])}")
    if packet["advice_guard_matches"]:
        print("FAIL: advice-guard pattern matched generated text!", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
