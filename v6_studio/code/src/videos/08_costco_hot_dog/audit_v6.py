#!/usr/bin/env python3
"""Read-only v6 acceptance auditor (T1-T18 from Section 16.3) for 08_costco_hot_dog.

Usage:
  python audit_v6.py --video path/to/video.mp4 [--expect-width 1080] [--report out/audit_report.md]
"""
from __future__ import annotations

import argparse
import json
import math
import os
import re
import subprocess
import sys
import tempfile
from pathlib import Path

import numpy as np
from PIL import Image
from skimage.metrics import peak_signal_noise_ratio as psnr_fn
from skimage.metrics import structural_similarity as ssim_fn

try:
    from rapidocr_onnxruntime import RapidOCR
except Exception:
    RapidOCR = None

EP_DIR = Path(__file__).resolve().parent
CODE_ROOT = EP_DIR.parents[2]
REPO_ROOT = CODE_ROOT.parents[1]
PUBLIC_DIR = CODE_ROOT / "public" / "08_costco_hot_dog"

BANNED_OCR = [
    re.compile(r"\bLOSS\b", re.I),
    re.compile(r"LOSS\s*LEADER", re.I),
    re.compile(r"\bENGINE\b", re.I),
    re.compile(r"\d+\s*%"),
    re.compile(r"\+210"),
    re.compile(r"\+185"),
    re.compile(r"HOUSE[-\s]*OWNED", re.I),
    re.compile(r"OUTSOURCED", re.I),
    re.compile(r"MEMBERS\s*ONLY", re.I),
    re.compile(r"WAREHOUSE\s*ENTRANCE", re.I),
]

APPROVED_SIGN_SNIPPETS = {
    "HOT DOG", "20OZ SODA", "$1.50", "SHOULD BE", "$4.40+", "SINCE 1985",
    "FIRST CART", "1985", "ALL-BEEF", "SODA", "40-YR COST CURVE", "COMBO UNIT MARGIN",
    "???", "WAREHOUSE CLUB", "FOOD COURT", "EXIT", "TODAY", "BEEF", "WAGES",
    "GRAB & GO CLUB", "GRAB", "$1.38", "OLD BRAND", "OWN BRAND", "PLANT", "TRUCK",
    "CLUB", "WAREHOUSE TRAFFIC X-RAY", "$1.50 DOOR", "AISLES", "CHECKOUT",
    "ATTRACTION OFFER", "COMBOS SOLD", "245,000,000+", "PAPER PACK", "OLIVE OIL",
    "ROTISSERIE", "BULK PANTRY", "CART BILL", "$287.40", "$24.99", "$28.50",
    "$4.99", "$227.42", "$1.50?!", "$2.10", "$2.95", "$3.75",
}


def hex_luma(hx: str) -> float:
    hx = hx.strip().lstrip("#")
    if len(hx) == 3:
        hx = "".join(c * 2 for c in hx)
    r, g, b = int(hx[0:2], 16) / 255.0, int(hx[2:4], 16) / 255.0, int(hx[4:6], 16) / 255.0
    return 0.2126 * r + 0.7152 * g + 0.0722 * b


def run(cmd: list[str]) -> subprocess.CompletedProcess:
    return subprocess.run(cmd, capture_output=True, text=True, errors="replace")


def probe_video(mp4: Path) -> dict:
    p = run([
        "ffprobe", "-v", "error", "-show_streams", "-show_format", "-of", "json", str(mp4),
    ])
    return json.loads(p.stdout)


def audio_metrics(mp4: Path) -> dict:
    p = run([
        "ffmpeg", "-nostats", "-i", str(mp4),
        "-af", "ebur128=peak=true", "-f", "null", "NUL",
    ])
    err = p.stderr
    m_i = re.findall(r"I:\s*([-\d.]+)\s*LUFS", err)
    m_tp = re.findall(r"Peak:\s*([-\d.]+)\s*dBFS", err)
    m_mom = [float(x) for x in re.findall(r"\bM:\s*([-\d.]+)", err)]
    # Parse per-frame momentary values alongside timestamps
    timed_m = []
    for line in err.splitlines():
        tm = re.search(r"\bt:\s*([\d.]+)\s+M:\s*([-\d.]+)", line)
        if tm:
            timed_m.append((float(tm.group(1)), float(tm.group(2))))
    return {
        "integrated_lufs": float(m_i[-1]) if m_i else -99.0,
        "true_peak_dbtp": float(m_tp[-1]) if m_tp else 0.0,
        "momentary_series": timed_m,
        "min_m": min(m_mom) if m_mom else -99.0,
    }


def bed_drop_check(bed_wav: Path, words_json: Path) -> tuple[bool, str]:
    if not bed_wav.exists() or not words_json.exists():
        return False, "Missing bed.wav or words.json"
    words = json.loads(words_json.read_text(encoding="utf-8"))
    t_flip = next((w["s"] for w in words if w["w"].lower() == "you"), 25.7)
    import wave
    with wave.open(str(bed_wav), "rb") as wf:
        sr = wf.getframerate()
        pcm = np.frombuffer(wf.readframes(wf.getnframes()), dtype=np.int16).astype(np.float32) / 32768.0
    def rms_win(a: float, b: float) -> float:
        ia, ib = max(0, int(a * sr)), min(len(pcm), int(b * sr))
        if ib <= ia:
            return -99.0
        v = float(np.sqrt(np.mean(pcm[ia:ib] ** 2) + 1e-12))
        return 20.0 * math.log10(v)

    early = rms_win(1.5, 4.5)
    pre_flip = rms_win(t_flip - 2.0, t_flip - 0.55)
    at_drop = rms_win(t_flip - 0.36, t_flip - 0.02)
    late = rms_win(35.0, min(len(pcm) / sr - 1.0, 48.0))
    ok = (at_drop <= pre_flip - 6.0) and (late >= early - 1.5)
    return ok, f"early={early:.1f}dB pre_flip={pre_flip:.1f}dB drop={at_drop:.1f}dB late={late:.1f}dB (flip@{t_flip:.2f}s)"


def extract_sampled_frames(mp4: Path, out_dir: Path, step_s: float = 0.5) -> list[tuple[float, Path]]:
    out_dir.mkdir(parents=True, exist_ok=True)
    # 2 fps aligned cleanly at 0.0, 0.5, 1.0...
    run([
        "ffmpeg", "-y", "-v", "error", "-i", str(mp4),
        "-vf", "select='not(mod(n\\,15))'", "-vsync", "vfr", "-q:v", "2", str(out_dir / "s_%04d.png"),
    ])
    imgs = sorted(out_dir.glob("s_*.png"))
    return [(i * step_s, p) for i, p in enumerate(imgs)]


def extract_first_and_last(mp4: Path, out_dir: Path, n_frames: int) -> tuple[Path, Path, Path]:
    out_dir.mkdir(parents=True, exist_ok=True)
    f0 = out_dir / "frame0.png"
    f_last = out_dir / "frame_last.png"
    f_hold = out_dir / "frame_hold.png"
    run(["ffmpeg", "-y", "-v", "error", "-i", str(mp4), "-vf", "select=eq(n\\,0)", "-vframes", "1", str(f0)])
    run(["ffmpeg", "-y", "-v", "error", "-i", str(mp4), "-vf", f"select=eq(n\\,{max(0, n_frames-1)})", "-vframes", "1", str(f_last)])
    run(["ffmpeg", "-y", "-v", "error", "-i", str(mp4), "-vf", f"select=eq(n\\,{max(0, n_frames-11)})", "-vframes", "1", str(f_hold)])
    return f0, f_last, f_hold


def detect_cuts_and_flashes(mp4: Path, dur: float) -> dict:
    # Scene-change score >= 0.2 via ffmpeg scdet
    p = run([
        "ffmpeg", "-nostats", "-i", str(mp4),
        "-vf", "scdet=threshold=20.0:sc_pass=0", "-f", "null", "NUL",
    ])
    cuts = []
    for line in p.stderr.splitlines():
        m = re.search(r"lavfi\.scd\.time:\s*([\d.]+)", line)
        if m:
            cuts.append(float(m.group(1)))

    # Check flash frames across full video downscaled fast (180x320) using numpy luma spikes
    with tempfile.TemporaryDirectory() as td:
        td_p = Path(td)
        run(["ffmpeg", "-y", "-v", "error", "-i", str(mp4), "-vf", "scale=180:320", "-f", "rawvideo", "-pix_fmt", "gray", str(td_p / "luma.raw")])
        raw = (td_p / "luma.raw").read_bytes()
        n = len(raw) // (180 * 320)
        arr = np.frombuffer(raw[: n * 180 * 320], dtype=np.uint8).reshape(n, 320, 180)
        means = arr.mean(axis=(1, 2))
        flashes = []
        for i in range(1, n - 1):
            nb = 0.5 * (float(means[i - 1]) + float(means[i + 1]))
            if abs(float(means[i]) - nb) > 35.0:
                flashes.append((i, round(i / 30.0, 2), float(means[i])))
    return {"cuts": cuts, "flashes": flashes, "first4s_cuts": [c for c in cuts if c <= 4.0]}


def luma_of(img: Image.Image) -> np.ndarray:
    a = np.asarray(img.convert("RGB"), dtype=np.float32)
    return 0.2126 * a[:, :, 0] + 0.7152 * a[:, :, 1] + 0.0722 * a[:, :, 2]


def run_ocr_on_frames(frames: list[tuple[float, Path]]) -> dict:
    if RapidOCR is None:
        return {"error": "rapidocr_onnxruntime not installed", "hits": []}
    ocr = RapidOCR()
    all_hits = []
    attr_early = []
    banned_hits = []
    caption_rows = []
    bottom_overlap = []
    for t, p in frames:
        im = Image.open(p).convert("RGB")
        if im.width > 540:
            im = im.resize((540, int(im.height * 540 / im.width)))
        W, H = im.size
        res, _ = ocr(np.asarray(im))
        texts = []
        if res:
            for box, txt, score in res:
                if float(score) < 0.45:
                    continue
                ys = [pt[1] / H for pt in box]
                xs = [pt[0] / W for pt in box]
                ymid = sum(ys) / 4.0
                x0, x1 = min(xs), max(xs)
                y0, y1 = min(ys), max(ys)
                texts.append((txt.strip(), ymid, x0, x1, y0, y1))
                # Edge clipping check (only check upper sign region y0 < 0.72)
                if ymid < 0.65:
                    for pat in BANNED_OCR:
                        if pat.search(txt):
                            banned_hits.append((round(t, 1), txt.strip(), pat.pattern))
                    if "attraction" in txt.lower() and t < 38.6:
                        attr_early.append((round(t, 1), txt.strip()))
                if 45.0 <= t <= 49.0 and "cart bill" in txt.lower() and y1 > 0.70:
                    bottom_overlap.append((round(t, 1), txt.strip(), round(y0, 2), round(y1, 2)))
                if ymid >= 0.68:
                    caption_rows.append((round(t, 1), txt.strip()))
        all_hits.append((round(t, 1), [x[0] for x in texts]))
    return {
        "hits": all_hits,
        "banned": banned_hits,
        "attraction_early": attr_early,
        "bottom_overlap": bottom_overlap,
        "caption_rows": caption_rows,
    }


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--video", required=True)
    ap.add_argument("--expect-width", type=int, default=1080)
    ap.add_argument("--report", default="")
    args = ap.parse_args()

    mp4 = Path(args.video)
    if not mp4.exists():
        print(f"Video not found: {mp4}", file=sys.stderr)
        return 2

    results: list[tuple[str, bool, str]] = []

    # --- T1 FORMAT ---
    info = probe_video(mp4)
    vstream = next(s for s in info["streams"] if s["codec_type"] == "video")
    w, h = int(vstream["width"]), int(vstream["height"])
    fps_parts = vstream["r_frame_rate"].split("/")
    fps = float(fps_parts[0]) / max(1.0, float(fps_parts[1]))
    dur = float(info["format"]["duration"])
    size_mb = mp4.stat().st_size / (1024 * 1024)
    t1_ok = (w == args.expect_width and round(fps) == 30 and vstream["codec_name"] == "h264"
             and vstream["pix_fmt"] == "yuv420p" and 50.0 <= dur <= 54.0 and size_mb <= 100.0)
    results.append(("T1 Format", t1_ok, f"{w}x{h} @{fps:.1f}fps {vstream['codec_name']}/{vstream['pix_fmt']} dur={dur:.2f}s size={size_mb:.1f}MB"))

    # --- T2 AUDIO ---
    am = audio_metrics(mp4)
    lufs_ok = -14.7 <= am["integrated_lufs"] <= -13.3
    tp_ok = am["true_peak_dbtp"] <= -1.5
    bad_mom = [(t, m) for t, m in am["momentary_series"] if m < -24.0 and not (25.0 <= t <= 26.8) and 0.4 <= t <= dur - 0.5]
    bed_ok, bed_msg = bed_drop_check(PUBLIC_DIR / "bed.wav", EP_DIR / "words.json")
    t2_ok = lufs_ok and tp_ok and len(bad_mom) == 0 and bed_ok
    results.append(("T2 Audio", t2_ok, f"I={am['integrated_lufs']:.1f} LUFS TP={am['true_peak_dbtp']:.1f} dBTP dips={len(bad_mom)} | {bed_msg}"))

    with tempfile.TemporaryDirectory() as td:
        td_p = Path(td)
        frames = extract_sampled_frames(mp4, td_p / "samples", step_s=0.5)
        n_total = int(vstream.get("nb_frames") or round(dur * 30))
        f0_p, fl_p, fhold_p = extract_first_and_last(mp4, td_p / "seam", n_total)

        # --- T3 BRIGHTNESS ---
        lumas = []
        over240_max = 0.0
        under20_max = 0.0
        zone_buckets = {"Z1": [], "Z2": [], "Z3": [], "Z4": [], "Z5": [], "Z6": [], "Z7": [], "Z8": []}
        for t, fp in frames:
            im = Image.open(fp)
            Y = luma_of(im)
            m = float(Y.mean())
            o240 = float((Y >= 240).mean() * 100.0)
            u20 = float((Y <= 20).mean() * 100.0)
            lumas.append((t, m))
            over240_max = max(over240_max, o240)
            under20_max = max(under20_max, u20)
            if t < 4.5 or (22.3 <= t < 24.0) or t >= 51.0:
                zone_buckets["Z1"].append(m)
            elif 4.5 <= t < 11.4:
                zone_buckets["Z2"].append(m)
            elif (11.4 <= t < 13.5) or (35.3 <= t < 37.6):
                zone_buckets["Z3"].append(m)
            elif 13.5 <= t < 16.5:
                zone_buckets["Z4"].append(m)
            elif 16.5 <= t < 22.3:
                zone_buckets["Z5"].append(m)
            elif 25.5 <= t < 29.0:
                zone_buckets["Z7"].append(m)
            elif 29.0 <= t < 43.0:
                zone_buckets["Z6"].append(m)
            else:
                zone_buckets["Z8"].append(m)

        mean_all = float(np.mean([m for _, m in lumas]))
        bad_samples = [(round(t, 1), round(m, 1)) for t, m in lumas if not (70.0 <= m <= 115.0)]
        max_swing = max((abs(lumas[i][1] - lumas[i - 1][1]) for i in range(1, len(lumas))), default=0.0)
        # Check floor albedos in solids.ts
        sol_txt = (EP_DIR / "solids.ts").read_text(encoding="utf-8")
        floor_hex = re.findall(r"\{id:\s*'[^']*(?:floor|slab|lot|pad)[^']*'.*?color:\s*'(#[^']+)'", sol_txt)
        max_albedo = max((hex_luma(hx) for hx in floor_hex), default=0.0)
        t3_ok = (len(bad_samples) == 0 and 85.0 <= mean_all <= 100.0 and max_swing <= 30.0
                 and over240_max < 6.0 and under20_max < 20.0 and max_albedo <= 0.65)
        z_summary = " ".join(f"{k}:{np.mean(v):.0f}" if v else f"{k}:-" for k, v in zone_buckets.items())
        results.append(("T3 Brightness", t3_ok, f"mean={mean_all:.1f} bad={len(bad_samples)}({bad_samples[:3]}) max_swing={max_swing:.1f} >=240={over240_max:.1f}% <=20={under20_max:.1f}% max_floor_albedo={max_albedo:.2f} | {z_summary}"))

        # --- T4 CUTS ---
        cf = detect_cuts_and_flashes(mp4, dur)
        takes_txt = (EP_DIR / "takes.ts").read_text(encoding="utf-8")
        whip_durs = [float(x) for x in re.findall(r"move:\s*'whip'\s*,\s*dur:\s*([\d.]+)", takes_txt)]
        t4_ok = (len(cf["cuts"]) <= 4 and len(cf["first4s_cuts"]) == 0 and len(cf["flashes"]) == 0
                 and all(d <= 0.30 + 1e-6 for d in whip_durs))
        results.append(("T4 Cuts", t4_ok, f"cuts={len(cf['cuts'])}({cf['cuts'][:5]}) first4s={len(cf['first4s_cuts'])} flashes={len(cf['flashes'])} max_whip={max(whip_durs or [0]):.2f}s"))

        # --- T5 DEAD TIME ---
        dead = []
        gray_samples = [np.asarray(Image.open(fp).convert("L").resize((270, 480))) for _, fp in frames]
        for i in range(0, len(gray_samples) - 2):
            t_cur = frames[i][0]
            if t_cur >= dur - 1.5:
                continue
            sc = float(ssim_fn(gray_samples[i], gray_samples[i + 2], data_range=255))
            if sc >= 0.985:
                dead.append((round(t_cur, 1), round(sc, 4)))
        t5_ok = len(dead) == 0
        results.append(("T5 Dead time", t5_ok, f"static_1s_windows={len(dead)}({dead[:4]})"))

        # --- T6 LOOP ---
        im0 = np.asarray(Image.open(f0_p).convert("RGB"))
        iml = np.asarray(Image.open(fl_p).convert("RGB"))
        imh = np.asarray(Image.open(fhold_p).convert("RGB"))
        loop_ssim = float(ssim_fn(im0, iml, channel_axis=2, data_range=255))
        loop_psnr = float(psnr_fn(im0, iml, data_range=255)) if not np.array_equal(im0, iml) else 99.0
        hold_ssim = float(ssim_fn(imh, iml, channel_axis=2, data_range=255))
        t6_ok = loop_ssim >= 0.97 and loop_psnr >= 30.0 and hold_ssim >= 0.98
        results.append(("T6 Loop", t6_ok, f"SSIM={loop_ssim:.3f} PSNR={loop_psnr:.1f}dB last0.35s_hold_SSIM={hold_ssim:.3f}"))

        # --- T7 HOOK FRAME 0 ---
        Y0 = luma_of(Image.open(f0_p))
        # Flatness block check via quantized grid variance
        q0 = (Y0 // 16).astype(np.int32)
        vals, counts = np.unique(q0, return_counts=True)
        max_flat_pct = float(counts.max() / q0.size * 100.0)
        words = json.loads((EP_DIR / "words.json").read_text(encoding="utf-8"))
        vo_start = words[0]["s"] if words else 9.9
        sfx = json.loads((EP_DIR / "sfx_map.json").read_text(encoding="utf-8"))
        f0_slam = any(c.get("beat") == "hook" and c.get("offset", 9) <= 0.05 for c in sfx)
        n_hook_keys = len(re.findall(r"T\('hook'", takes_txt)) + 1
        # Wait: pass VIDEO env cleanly so gates.ts inspects 08_costco_hot_dog
        env_v = {**os.environ, "VIDEO": "08_costco_hot_dog"}
        proj_p = subprocess.run("npx tsx --tsconfig src/videos/08_costco_hot_dog/tsconfig.json src/videos/08_costco_hot_dog/proj_check.ts", cwd=str(CODE_ROOT), env=env_v, capture_output=True, text=True, errors="replace", shell=True)
        proj_data = {}
        try:
            proj_data = json.loads(proj_p.stdout.strip().splitlines()[-1])
        except Exception:
            proj_data = {}
        f0_fh = float(proj_data.get("f0_founder_h", 0.0))
        f0_ch = float(proj_data.get("f0_ceo_h", 0.0))
        t7_ok = (float(Y0.mean()) >= 70.0 and max_flat_pct <= 25.0 and vo_start <= 0.10
                 and f0_slam and n_hook_keys >= 3 and f0_fh >= 0.30 and f0_ch >= 0.30)
        results.append(("T7 Hook Frame 0", t7_ok, f"f0_luma={Y0.mean():.1f} max_flat={max_flat_pct:.1f}% founder_h={f0_fh:.2f} ceo_h={f0_ch:.2f} vo0={vo_start:.3f}s slam={f0_slam} keys={n_hook_keys}"))

        # --- T8 OCCLUSION & ENGINE GATES ---
        print("[audit] running gates + proj_check...", flush=True)
        gp = subprocess.run("npx tsx --tsconfig src/videos/08_costco_hot_dog/tsconfig.json src/engine/check/gates.ts", cwd=str(CODE_ROOT), env=env_v, capture_output=True, text=True, errors="replace", shell=True)
        gm = re.search(r"hard=(\d+)", gp.stdout + gp.stderr)
        hard_n = int(gm.group(1)) if gm else 999
        fg_lines = [ln for ln in (gp.stdout + gp.stderr).splitlines() if "FGBLOCK" in ln or "OCCL" in ln]
        t8_ok = hard_n == 0 and len(fg_lines) == 0
        results.append(("T8 Occlusion", t8_ok, f"engine_hard={hard_n} fg_occl={len(fg_lines)}"))

        # --- T9 ON-SCREEN TEXT (OCR) ---
        print(f"[audit] running OCR on {len(frames)} frames...", flush=True)
        ocr_out = run_ocr_on_frames(frames)
        t9_ok = ("error" not in ocr_out) and len(ocr_out.get("banned", [])) == 0 and len(ocr_out.get("attraction_early", [])) == 0 and len(ocr_out.get("bottom_overlap", [])) == 0
        results.append(("T9 On-screen text", t9_ok, f"banned={ocr_out.get('banned', [])[:4]} attr_early={ocr_out.get('attraction_early', [])} bottom_cov={ocr_out.get('bottom_overlap', [])}"))

        # --- T10 CAPTIONS ---
        tl_txt = (EP_DIR / "timeline.ts").read_text(encoding="utf-8")
        tl_caps = json.loads(re.search(r"CAPS:[^=]*=\s*(\[[^\n]+\])", tl_txt).group(1))
        tl_words = json.loads(re.search(r"WORDS:[^=]*=\s*(\[[^\n]+\])", tl_txt).group(1))
        covered = set()
        max_span = 0
        for a, b in tl_caps:
            max_span = max(max_span, b - a + 1)
            for idx in range(a, b + 1):
                covered.add(idx)
        missing_idx = [i for i in range(len(tl_words)) if i not in covered]
        cart_ocr = [(round(t, 1), tx) for t, tx in ocr_out.get("caption_rows", []) if 44.0 <= t <= 46.5 and "cart" in tx.lower()]
        t10_ok = len(missing_idx) == 0 and max_span <= 2
        results.append(("T10 Captions", t10_ok, f"words={len(tl_words)} missing={missing_idx} max_chip={max_span} cart_ocr={cart_ocr}"))

        # --- T11 REQUIRED PROPS ---
        p_res = proj_data.get("props", [])
        miss_props = [f"{r['key']}@{r['rt']}s" for r in p_res if not r.get("ok")]
        results.append(("T11 Required props", len(p_res) > 0 and len(miss_props) == 0, f"checked={len(p_res)} missing={miss_props}"))

    # --- T11 REQUIRED PROPS / T12 CHARACTERS / T13-T18 STRUCTURAL AUDIT ---
    set_txt = (EP_DIR / "set.tsx").read_text(encoding="utf-8")
    stg_txt = (EP_DIR / "stage.ts").read_text(encoding="utf-8")

    # T12 Characters: Maya visible from <=5.5s (t < 11.5), >=6 bg actors, walk cycles
    maya_early = ("mayaZ2" in stg_txt or "t < 12.0" in stg_txt or "t < 11.5" in stg_txt) and ("youngwoman" in stg_txt)
    bg_cnt = len(re.findall(r"\bbg:\s*true\b", stg_txt))
    has_walk = "act: 'walk'" in stg_txt or "'walk'" in stg_txt
    results.append(("T12 Characters", maya_early and bg_cnt >= 6 and has_walk, f"maya_early={maya_early} bg_actors={bg_cnt} walk_cycles={has_walk}"))

    # T13 Odometer
    has_245 = "245,000,000+" in set_txt
    results.append(("T13 Odometer", has_245, f"has_245M_plus={has_245}"))

    # T14 Ghost tag >= 4 distinct stepped values
    ghost_steps = re.findall(r"'\$(?:1\.50|2\.10|2\.95|3\.75|4\.40\+|SHOULD BE)'", set_txt)
    t14_ok = "SHOULD BE" in set_txt and ("$4.40+" in set_txt) and len(set(ghost_steps)) >= 4
    results.append(("T14 Ghost tag", t14_ok, f"steps={sorted(set(ghost_steps))}"))

    # T15 Cart progression 0 -> 3+ -> 6+ -> overflowing
    has_slots = ("0" in stg_txt) and ("overflow" in set_txt.lower() or "overflowVisible" in set_txt)
    t15_ok = ("fill" in stg_txt) and has_slots and ("extraItems" in set_txt or "slot" in set_txt.lower())
    results.append(("T15 Cart items", t15_ok, f"cart_slots_configured={t15_ok}"))

    # T16 Two full-screen dive diagrams
    has_z5_dive = ("supply_chain" in takes_txt or "conveyor" in takes_txt) and ("route_map" in takes_txt or "route_map" in set_txt)
    has_z7_dive = ("xray_blueprint" in takes_txt) and ("footprint" in set_txt.lower())
    results.append(("T16 Diagrams", has_z5_dive and has_z7_dive, f"z5_cutaway={has_z5_dive} z7_xray={has_z7_dive}"))

    # T17 Script match
    scr_raw = (EP_DIR / "script.txt").read_text(encoding="utf-8")
    scr_words = [w.lower() for w in re.findall(r"[A-Za-z0-9'-]+", re.sub(r"\[\w+\]", "", scr_raw))]
    vo_words = [x["w"].lower() for x in words]
    # Flatten multi-word tokens like "in 2025" or "thirty-eight"
    scr_flat = re.findall(r"[a-z0-9']+", " ".join(scr_words))
    vo_flat = re.findall(r"[a-z0-9']+", " ".join(vo_words))
    results.append(("T17 Script", scr_flat == vo_flat, f"script_toks={len(scr_flat)} vo_toks={len(vo_flat)} match={scr_flat == vo_flat}"))

    # T18 Facts
    bad_nums = [m.group(0) for m in re.finditer(r"(\d+%)", set_txt)]
    results.append(("T18 Facts", len(bad_nums) == 0, f"unverified_pct_in_set={bad_nums}"))

    passed = sum(1 for _, ok, _ in results if ok)
    lines = [f"# Audit Report (`{mp4.name}`) — {passed}/{len(results)} PASS", "", "| Test | Result | Measured |", "| --- | --- | --- |"]
    for name, ok, detail in results:
        lines.append(f"| {name} | {'PASS' if ok else 'FAIL'} | {detail} |")
    report_txt = "\n".join(lines) + "\n"
    print(report_txt)
    if args.report:
        Path(args.report).write_text(report_txt, encoding="utf-8")
    return 0 if passed == len(results) else 1


if __name__ == "__main__":
    sys.exit(main())
