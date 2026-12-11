"""Gate 2 visual preview contact sheet with Shorts/Reels UI deadzones & Loop Seam Check.

Usage:
    python tools/02_preview_sheet.py <episode_dir> [--format short|long] [--non-interactive] [--out <png>]
"""
from __future__ import annotations

import argparse
import json
import math
import os
import re
import sys
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple

from PIL import Image, ImageDraw, ImageFont

FPS = 24


def _load_font(size: int, bold: bool = False):
    cands = (
        [r"C:\Windows\Fonts\segoeuib.ttf", r"C:\Windows\Fonts\arialbd.ttf"]
        if bold
        else [r"C:\Windows\Fonts\segoeui.ttf", r"C:\Windows\Fonts\arial.ttf"]
    )
    for fp in cands:
        if os.path.isfile(fp):
            try:
                return ImageFont.truetype(fp, size)
            except Exception:
                continue
    return ImageFont.load_default()


def _discover_frames(ep_dir: Path, frames_dir: Optional[str] = None) -> List[Path]:
    search_dirs: List[Path] = []
    if frames_dir:
        search_dirs.append(Path(frames_dir))
    else:
        for sub in ("frames_preview", "preview_frames", "frames", "."):
            p = ep_dir / sub
            if p.is_dir():
                search_dirs.append(p)

    def _num_key(p: Path):
        m = re.findall(r"\d+", p.stem)
        return (int(m[-1]) if m else 0, p.name)

    for d in search_dirs:
        pngs = sorted(
            [p for p in d.iterdir() if p.is_file() and p.suffix.lower() == ".png" and not p.name.startswith("preview_")],
            key=_num_key,
        )
        if pngs:
            return pngs
    return []


def _draw_deadzones(tile: Image.Image) -> Image.Image:
    """Overlay semi-transparent YT Shorts / IG Reels UI deadzones onto a 9:16 portrait tile."""
    ov = Image.new("RGBA", tile.size, (0, 0, 0, 0))
    d = ImageDraw.Draw(ov, "RGBA")
    w, h = tile.size
    font_sm = _load_font(15, bold=True)

    # Top 12% header bar
    top_h = int(round(h * 0.12))
    d.rectangle([0, 0, w, top_h], fill=(215, 55, 55, 52))
    d.line([(0, top_h), (w, top_h)], fill=(255, 110, 110, 190), width=2)
    d.text((10, max(4, top_h - 22)), "TOP UI SAFE (12%)", fill=(255, 230, 230, 220), font=font_sm)

    # Bottom 24% caption / title bar
    bot_y = int(round(h * 0.76))
    d.rectangle([0, bot_y, w, h], fill=(215, 55, 55, 58))
    d.line([(0, bot_y), (w, bot_y)], fill=(255, 110, 110, 190), width=2)
    d.text((10, bot_y + 6), "CAPTION / TITLE ZONE (24%)", fill=(255, 230, 230, 220), font=font_sm)

    # Right 16% action icons rail
    rail_x = int(round(w * 0.84))
    d.rectangle([rail_x, top_h, w, bot_y], fill=(235, 165, 45, 54))
    d.line([(rail_x, top_h), (rail_x, bot_y)], fill=(255, 200, 80, 190), width=2)
    d.text((rail_x + 4, (top_h + bot_y) // 2 - 8), "UI 16%", fill=(255, 240, 200, 220), font=font_sm)

    return Image.alpha_composite(tile.convert("RGBA"), ov).convert("RGB")


def _sample_shot_tiles(frames: List[Path], ep: Optional[Dict[str, Any]], max_shots: int = 6) -> List[Dict[str, Any]]:
    n_frames = len(frames)
    if ep and ep.get("shots"):
        shots = ep["shots"]
        line_map = {str(ln.get("id")): ln for ln in (ep.get("lines") or []) if ln.get("id")}
        # Select evenly spaced shots up to max_shots
        if len(shots) > max_shots:
            idxs = [int(round(i * (len(shots) - 1) / (max_shots - 1))) for i in range(max_shots)]
        else:
            idxs = list(range(len(shots)))

        total_dur = sum(float(s.get("duration_s", 2.5)) for s in shots) or 1.0
        # Precompute cumulative shot start/mid times
        shot_spans: List[Tuple[float, float]] = []
        t_cur = 0.0
        for s in shots:
            dur = float(s.get("duration_s", 2.5))
            shot_spans.append((t_cur, t_cur + dur))
            t_cur += dur

        tiles: List[Dict[str, Any]] = []
        for idx in idxs:
            sh = shots[idx]
            t0, t1 = shot_spans[idx]
            t_mid = (t0 + t1) * 0.5
            f_idx = min(n_frames - 1, max(0, int(round((t_mid / total_dur) * (n_frames - 1)))))
            lids = [str(x) for x in (sh.get("line_ids") or [])]
            has_dialogue = any(bool(line_map.get(lid, {}).get("is_dialogue")) for lid in lids)
            speakers = []
            for lid in lids:
                spk = str(line_map.get(lid, {}).get("speaker") or "")
                if spk and spk not in speakers:
                    speakers.append(spk)
            spk_str = ",".join(speakers) if speakers else "silent"
            tiles.append({
                "path": frames[f_idx],
                "shot_id": str(sh.get("id") or f"s{idx + 1:02d}"),
                "ts": f"{t_mid:.1f}s",
                "cam_type": str(sh.get("cam_type") or "SHOT"),
                "speaker": spk_str,
                "is_dialogue": has_dialogue,
            })
        return tiles

    # Fallback: evenly sample across available rendered frames
    k = min(max_shots, n_frames)
    idxs = [0] if k == 1 else [int(round(i * (n_frames - 1) / (k - 1))) for i in range(k)]
    return [
        {
            "path": frames[idx],
            "shot_id": f"f{idx + 1:02d}",
            "ts": f"{idx / FPS:.2f}s",
            "cam_type": "FRAME",
            "speaker": "auto",
            "is_dialogue": False,
        }
        for idx in idxs
    ]


def build_preview_sheet(
    episode_dir: str,
    fmt: Optional[str] = None,
    out_path: Optional[str] = None,
    frames_dir: Optional[str] = None,
) -> Path:
    ep_dir = Path(episode_dir).resolve()
    ep_json = ep_dir / "episode.json"
    ep = json.loads(ep_json.read_text(encoding="utf-8")) if ep_json.is_file() else None
    use_fmt = (fmt or (ep.get("format") if ep else None) or "short").lower()
    if use_fmt not in ("short", "long"):
        raise ValueError(f"Unsupported format {use_fmt!r}; expected 'short' or 'long'")

    frames = _discover_frames(ep_dir, frames_dir=frames_dir)
    if not frames:
        raise FileNotFoundError(f"No rendered preview PNG frames found inside {ep_dir}")

    tiles = _sample_shot_tiles(frames, ep, max_shots=6)
    cw, ch = (360, 640) if use_fmt == "short" else (640, 360)
    cols = 3
    rows = max(1, math.ceil(len(tiles) / cols))
    pad = 18
    hdr = 54
    seam_banner_h = 44
    seam_w = cw * 2 + pad
    grid_w = cols * cw + (cols + 1) * pad
    W = max(grid_w, seam_w + 2 * pad)
    H = (rows * (ch + hdr + pad)) + pad + seam_banner_h + ch + hdr + pad

    sheet = Image.new("RGB", (W, H), (20, 22, 28))
    draw = ImageDraw.Draw(sheet)
    f_lbl = _load_font(17, bold=True)
    f_sub = _load_font(15, bold=False)
    f_badge = _load_font(14, bold=True)

    for idx, info in enumerate(tiles):
        r, c = divmod(idx, cols)
        x0 = pad + c * (cw + pad)
        y0 = pad + r * (ch + hdr + pad)
        im = Image.open(info["path"]).convert("RGB").resize((cw, ch), Image.Resampling.LANCZOS)
        if use_fmt == "short":
            im = _draw_deadzones(im)
        sheet.paste(im, (x0, y0))

        draw.rectangle([x0, y0 + ch, x0 + cw, y0 + ch + hdr], fill=(34, 38, 48))
        draw.rectangle([x0, y0, x0 + cw - 1, y0 + ch + hdr - 1], outline=(82, 90, 110), width=2)
        draw.text((x0 + 10, y0 + ch + 6), f"{info['shot_id']} @ {info['ts']} | {info['cam_type']}", fill=(242, 244, 248), font=f_lbl)
        draw.text((x0 + 10, y0 + ch + 28), f"spk: {info['speaker']}", fill=(176, 186, 206), font=f_sub)
        if info["is_dialogue"]:
            bx1 = x0 + cw - 10
            bx0 = bx1 - 92
            by0 = y0 + ch + 26
            draw.rounded_rectangle([bx0, by0, bx1, by0 + 22], radius=6, fill=(214, 72, 54))
            draw.text((bx0 + 8, by0 + 3), "DIALOGUE", fill=(255, 255, 255), font=f_badge)

    # Loop Seam Check panel at bottom: Frame 1 vs Final Frame side-by-side
    seam_y0 = rows * (ch + hdr + pad) + pad
    draw.rectangle([pad, seam_y0, W - pad, seam_y0 + seam_banner_h - 6], fill=(42, 52, 72))
    draw.text((pad + 14, seam_y0 + 9), "LOOP SEAM CHECK: FRAME 1 (HOOK START) vs FINAL FRAME (LOOP BRIDGE)", fill=(245, 246, 250), font=f_lbl)

    fy0 = seam_y0 + seam_banner_h
    seam_cw = (W - 3 * pad) // 2
    seam_ch = int(round(seam_cw * (ch / cw)))
    # Adjust height cleanly if sheet height exceeds exact margin
    seam_cw = min(cw, (W - 3 * pad) // 2)
    seam_ch = ch

    pair = [("FRAME 1 (HOOK START)", frames[0]), ("FINAL FRAME (LOOP END)", frames[-1])]
    start_x = (W - (2 * seam_cw + pad)) // 2
    for pi, (plbl, fp) in enumerate(pair):
        px = start_x + pi * (seam_cw + pad)
        im = Image.open(fp).convert("RGB").resize((seam_cw, seam_ch), Image.Resampling.LANCZOS)
        if use_fmt == "short":
            im = _draw_deadzones(im)
        sheet.paste(im, (px, fy0))
        draw.rectangle([px, fy0 + seam_ch, px + seam_cw, fy0 + seam_ch + hdr], fill=(34, 38, 48))
        draw.rectangle([px, fy0, px + seam_cw - 1, fy0 + seam_ch + hdr - 1], outline=(105, 135, 195), width=2)
        draw.text((px + 12, fy0 + seam_ch + 14), f"{plbl} ({fp.name})", fill=(242, 244, 248), font=f_lbl)

    dest = Path(out_path).resolve() if out_path else (ep_dir / "preview_sheet.png")
    dest.parent.mkdir(parents=True, exist_ok=True)
    sheet.save(str(dest))
    return dest


def main(argv: Optional[List[str]] = None) -> int:
    ap = argparse.ArgumentParser(description="Gate 2 preview contact sheet with UI deadzones & loop seam check")
    ap.add_argument("episode_dir", help="Episode folder containing frames/ and optional episode.json")
    ap.add_argument("--format", default=None, choices=("short", "long"))
    ap.add_argument("--frames-dir", default=None, help="Explicit frames folder override")
    ap.add_argument("--out", default=None, help="Output preview_sheet.png path override")
    ap.add_argument("--non-interactive", action="store_true", help="Exit 0 immediately without prompting [Y/N]")
    args = ap.parse_args(argv)

    out_png = build_preview_sheet(
        args.episode_dir,
        fmt=args.format,
        out_path=args.out,
        frames_dir=args.frames_dir,
    )
    print(f"[Gate 2] Preview sheet saved: {out_png}", flush=True)
    if args.non_interactive:
        return 0
    ans = input("[Y/N] Approve preview sheet for full render? ").strip().lower()
    return 0 if ans in ("y", "yes") else 1


if __name__ == "__main__":
    sys.exit(main())
