"""PocketRules v7_blender Final Assembler & Gate 3 Verifier (`tools/assemble_v7.py`).

Usage:
    python tools/assemble_v7.py <episode_dir> --format short|long [--bgm <path>] [--out <mp4_path>]
"""
from __future__ import annotations

import argparse
import json
import math
import os
import re
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple

FONTS_DIR = r"D:\Roshan\PocketRules\fonts"
MUSIC_DIRS = (
    r"D:\Roshan\PocketRules\assets\music",
    r"D:\v\sfx_library\music",
)
SFX_DIRS = (
    r"D:\Roshan\PocketRules\assets\sfx",
    r"D:\v\sfx_library\foley",
)

FPS = 24
FORMAT_DIMS = {"short": (1080, 1920), "long": (1920, 1080)}


def _find_tool(name: str) -> str:
    found = shutil.which(name)
    if found:
        return found
    winget_bin = Path(
        r"C:\Users\sathv\AppData\Local\Microsoft\WinGet\Packages\Gyan.FFmpeg_Microsoft.Winget.Source_8wekyb3d8bbwe"
        r"\ffmpeg-8.1-full_build\bin"
    ) / f"{name}.exe"
    if winget_bin.is_file():
        return str(winget_bin)
    raise FileNotFoundError(f"Required CLI tool {name!r} not found in PATH or WinGet bin.")


def _discover_frames(ep_dir: Path, frames_dir: Optional[str] = None) -> List[Path]:
    fdir = Path(frames_dir) if frames_dir else (ep_dir / "frames")
    if not fdir.is_dir():
        raise FileNotFoundError(f"Frames directory not found: {fdir}")

    def _num_key(p: Path):
        nums = re.findall(r"\d+", p.stem)
        return (int(nums[-1]) if nums else 0, p.name)

    pngs = sorted(
        [p for p in fdir.iterdir() if p.is_file() and p.suffix.lower() == ".png"],
        key=_num_key,
    )
    if not pngs:
        raise FileNotFoundError(f"No .png frames found inside {fdir}")
    return pngs


def _scan_audio_files(dirs: Tuple[str, ...]) -> List[Path]:
    out: List[Path] = []
    for d in dirs:
        p = Path(d)
        if not p.is_dir():
            continue
        for fp in sorted(p.rglob("*")):
            if fp.is_file() and fp.suffix.lower() in (".wav", ".mp3", ".flac", ".ogg", ".m4a"):
                out.append(fp)
    return out


def _pick_bgm(explicit_bgm: Optional[str], ep: Dict[str, Any]) -> Optional[Path]:
    if explicit_bgm:
        p = Path(explicit_bgm)
        if not p.is_file():
            raise FileNotFoundError(f"Requested --bgm not found: {p}")
        return p
    tracks = _scan_audio_files(MUSIC_DIRS)
    if not tracks:
        return None
    hint = str(ep.get("bgm_cue") or ep.get("mood") or "sneaky").lower()
    tokens = [t for t in re.split(r"[\s_\-]+", hint) if t]
    for tr in tracks:
        nm = tr.stem.lower()
        if any(t in nm for t in tokens):
            return tr
    return tracks[0]


def _match_sfx(cue: str, pool: List[Path]) -> Optional[Path]:
    if not cue or not pool:
        return None
    tokens = [t for t in re.split(r"[\s_\-,]+", cue.lower()) if len(t) >= 2]
    if not tokens:
        return None
    # Alias common cues cleanly to local foley/sfx names
    aliases = {
        "cash": ("coin", "drop", "register", "paper"),
        "slap": ("hit", "stamp", "heavy", "knock", "wood"),
        "wood": ("wood", "knock", "tap", "stamp"),
        "clink": ("coin", "bell", "metal"),
        "creak": ("door", "open", "hinge", "squeak"),
        "crowd": ("crowd", "murmur", "chatter"),
        "chime": ("chime", "bell", "ding"),
        "dust": ("brush", "paper", "slide", "rustle"),
        "ding": ("bell", "ding", "register", "coin"),
        "thud": ("thud", "stamp", "slam", "punch"),
        "pop": ("pop", "cork", "chime", "click"),
        "whoosh": ("whoosh", "whip", "swish", "swoosh"),
    }
    expanded = list(tokens)
    for t in tokens:
        expanded.extend(aliases.get(t, ()))

    best: Optional[Tuple[int, Path]] = None
    for p in pool:
        nm = (p.parent.name + "/" + p.stem).lower()
        score = sum(3 if t in p.stem.lower() else (1 if t in nm else 0) for t in set(expanded))
        if score > 0 and (best is None or score > best[0]):
            best = (score, p)
    return best[1] if best else None


def _resolve_sfx_events(
    ep: Dict[str, Any],
    words: List[Dict[str, Any]],
    pool: List[Path],
    total_dur_s: float = 0.0,
) -> List[Tuple[Path, float]]:
    if not pool:
        return []
    line_times: Dict[str, Tuple[float, float]] = {}
    for w in words:
        lid = str(w.get("line_id") or "")
        if not lid:
            continue
        s, e = float(w.get("s", 0.0)), float(w.get("e", 0.0))
        if lid not in line_times:
            line_times[lid] = (s, e)
        else:
            prev_s, prev_e = line_times[lid]
            line_times[lid] = (min(prev_s, s), max(prev_e, e))

    events: List[Tuple[Path, float]] = []
    for ln in ep.get("lines") or []:
        cue = str(ln.get("sfx_cue") or "").strip()
        lid = str(ln.get("id") or "")
        if not cue or lid not in line_times:
            continue
        sfx_path = _match_sfx(cue, pool)
        if sfx_path is None:
            continue
        t_start, t_end = line_times[lid]
        # Place punchy SFX right at line onset (or onset of pause pocket if end-weighted cue)
        pause_after = float(ln.get("pause_after_s", 0.0))
        t_sfx = t_end + 0.04 if (pause_after >= 0.35 and any(k in cue.lower() for k in ("ding", "chime", "murmur"))) else t_start
        events.append((sfx_path, max(0.0, t_sfx)))

    # v7.2 Auto-SFX: inject synced Foley from shot actions & camera transitions
    shots = ep.get("shots") or []
    raw_shot_total = sum(float(s.get("duration_s", 2.5)) for s in shots)
    t_scale = (total_dur_s / raw_shot_total) if (total_dur_s > 0.0 and raw_shot_total > 0.0) else 1.0
    cur_t = 0.0

    def _add_auto(cue_str: str, t_sec: float) -> None:
        if any(abs(existing_t - t_sec) < 0.22 for _, existing_t in events):
            return
        sp = _match_sfx(cue_str, pool)
        if sp is not None:
            events.append((sp, max(0.0, t_sec)))

    for sh in shots:
        sdur = float(sh.get("duration_s", 2.5)) * t_scale
        cam_type = str(sh.get("cam_type") or "").upper()
        move = str(sh.get("move") or "").lower()
        if move == "whip_pan":
            _add_auto("whip_swish whoosh", cur_t)
        elif move == "snap_zoom":
            _add_auto("pop_cork toonpop", cur_t)
        if cam_type == "MACRO_INSERT":
            _add_auto("pop chime_reveal", cur_t + 0.04)
        for act in sh.get("actions") or []:
            atype = str(act.get("type") or "").lower()
            sa = float(act.get("start_pct", 0.0))
            sb = float(act.get("end_pct", 0.9))
            sw = str(act.get("sync_word") or "").strip().lower()
            t_sync = None
            if sw:
                sw_clean = re.sub(r"[^a-z0-9']+", "", sw)
                for w in words:
                    if str(w.get("line_id") or "") in set(sh.get("line_ids") or []) and re.sub(r"[^a-z0-9']+", "", str(w.get("w") or "").lower()) == sw_clean:
                        t_sync = float(w.get("s", 0.0)) * t_scale
                        break
            if atype == "slam_on_surface":
                _add_auto("stamp_heavy thud slam", t_sync if t_sync is not None else (cur_t + 0.5 * (sa + sb) * sdur))
            elif atype == "toss":
                _add_auto("stamp_thud pop", t_sync if t_sync is not None else (cur_t + sb * sdur))
            elif atype == "cascade":
                _add_auto("coins coin_drop", t_sync if t_sync is not None else (cur_t + sa * sdur))
        cur_t += sdur

    events.sort(key=lambda item: item[1])
    return events


def _fmt_ass_time(sec: float) -> str:
    sec = max(0.0, float(sec))
    h = int(sec // 3600)
    m = int((sec % 3600) // 60)
    s = int(sec % 60)
    cs = int(round((sec - math.floor(sec)) * 100.0))
    if cs >= 100:
        s += 1
        cs = 0
    return f"{h}:{m:02d}:{s:02d}.{cs:02d}"


def build_ass_captions(words: List[Dict[str, Any]], fmt: str, out_ass: Path, total_dur_s: float) -> Path:
    """Build 1-2 word bold ASS captions positioned cleanly above YT Shorts UI deadzones."""
    w_px, h_px = FORMAT_DIMS[fmt]
    if fmt == "short":
        font_size = 76
        outline_w = 6
        margin_v = 560  # ~29% from bottom (safely above 24% Shorts caption zone)
        margin_lr = 110
    else:
        font_size = 62
        outline_w = 5
        margin_v = 108  # ~10% from bottom
        margin_lr = 140

    font_name = "Archivo Black" if os.path.isfile(os.path.join(FONTS_DIR, "ArchivoBlack-Regular.ttf")) else "Arial Black"

    header = (
        "[Script Info]\n"
        "ScriptType: v4.00+\n"
        f"PlayResX: {w_px}\n"
        f"PlayResY: {h_px}\n"
        "WrapStyle: 2\n"
        "ScaledBorderAndShadow: yes\n\n"
        "[V4+ Styles]\n"
        "Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, "
        "Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, "
        "Alignment, MarginL, MarginR, MarginV, Encoding\n"
        f"Style: Default,{font_name},{font_size},&H00FFFFFF,&H004FD5FF,&H00111111,&H64000000,"
        f"-1,0,0,0,100,100,0,0,1,{outline_w},2,2,{margin_lr},{margin_lr},{margin_v},1\n\n"
        "[Events]\n"
        "Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text\n"
    )

    # Group words into crisp 1-2 word visual chunks (never crossing line boundaries or pauses > 0.25s)
    chunks: List[List[Dict[str, Any]]] = []
    i = 0
    while i < len(words):
        w0 = words[i]
        t0_txt = str(w0.get("w") or w0.get("word") or "").strip()
        if not t0_txt:
            i += 1
            continue
        if i + 1 < len(words):
            w1 = words[i + 1]
            t1_txt = str(w1.get("w") or w1.get("word") or "").strip()
            same_line = w0.get("line_id") == w1.get("line_id")
            gap = float(w1.get("s", 0.0)) - float(w0.get("e", 0.0))
            if same_line and gap <= 0.22 and len(t0_txt) + 1 + len(t1_txt) <= 13:
                chunks.append([w0, w1])
                i += 2
                continue
        chunks.append([w0])
        i += 1

    events: List[str] = []
    for c_idx, ch in enumerate(chunks):
        t_chunk_start = float(ch[0].get("s", 0.0))
        t_chunk_end = float(ch[-1].get("e", t_chunk_start + 0.15))
        if t_chunk_start >= total_dur_s:
            continue
        t_chunk_end = min(total_dur_s, max(t_chunk_start + 0.08, t_chunk_end))

        if len(ch) == 1:
            txt = str(ch[0].get("w") or "").replace("{", "").replace("}", "")
            events.append(
                f"Dialogue: 0,{_fmt_ass_time(t_chunk_start)},{_fmt_ass_time(t_chunk_end)},Default,,0,0,0,,"
                f"{{\\c&H004FD5FF&}}{txt}"
            )
        else:
            w_a, w_b = ch
            txt_a = str(w_a.get("w") or "").replace("{", "").replace("}", "")
            txt_b = str(w_b.get("w") or "").replace("{", "").replace("}", "")
            t_mid = min(t_chunk_end, max(t_chunk_start + 0.04, float(w_b.get("s", (t_chunk_start + t_chunk_end) * 0.5))))
            # Highlight word 1 first, then switch yellow highlight (#FFD54F = &H004FD5FF&) to word 2
            events.append(
                f"Dialogue: 0,{_fmt_ass_time(t_chunk_start)},{_fmt_ass_time(t_mid)},Default,,0,0,0,,"
                f"{{\\c&H004FD5FF&}}{txt_a} {{\\c&H00FFFFFF&}}{txt_b}"
            )
            if t_chunk_end - t_mid >= 0.02:
                events.append(
                    f"Dialogue: 0,{_fmt_ass_time(t_mid)},{_fmt_ass_time(t_chunk_end)},Default,,0,0,0,,"
                    f"{{\\c&H00FFFFFF&}}{txt_a} {{\\c&H004FD5FF&}}{txt_b}"
                )

    out_ass.write_text(header + "\n".join(events) + "\n", encoding="utf-8")
    return out_ass


def _measure_loudnorm_stats(ffmpeg_bin: str, wav_path: Path, i_tgt: float = -14.0, lra_tgt: float = 3.0, tp_tgt: float = -1.5) -> Optional[Dict[str, str]]:
    proc = subprocess.run(
        [ffmpeg_bin, "-v", "info", "-i", str(wav_path),
         "-af", f"loudnorm=I={i_tgt}:LRA={lra_tgt}:TP={tp_tgt}:print_format=json",
         "-f", "null", "-"],
        capture_output=True, text=True, errors="replace",
    )
    m = re.search(r"\{\s*\"input_i\"\s*:.*?\}", proc.stderr, re.S)
    if not m:
        return None
    try:
        data = json.loads(m.group(0))
        if any(str(v).lower() in ("-inf", "inf", "nan") for v in data.values()):
            return None
        return {k: str(v) for k, v in data.items()}
    except Exception:
        return None


def _build_audio_mix(
    ffmpeg_bin: str,
    vo_wav: Path,
    bgm_path: Optional[Path],
    sfx_events: List[Tuple[Path, float]],
    total_dur_s: float,
    out_wav: Path,
    tmp_dir: Path,
) -> Path:
    # Step 1: Conform VO to exact video duration + normalize VO cleanly toward -14.0 LUFS
    vo_pre = tmp_dir / "vo_pre.wav"
    subprocess.run(
        [ffmpeg_bin, "-v", "error", "-y", "-i", str(vo_wav),
         "-af", f"apad=whole_dur={total_dur_s:.3f},atrim=0:{total_dur_s:.3f},aresample=48000",
         "-ac", "2", "-c:a", "pcm_s16le", str(vo_pre)],
        check=True,
    )
    vo_stats = _measure_loudnorm_stats(ffmpeg_bin, vo_pre, i_tgt=-14.0, lra_tgt=4.0, tp_tgt=-1.5)
    vo_norm = tmp_dir / "vo_norm.wav"
    if vo_stats:
        af_vo = (
            f"loudnorm=I=-14.0:LRA=4.0:TP=-1.5:"
            f"measured_I={vo_stats['input_i']}:measured_LRA={vo_stats['input_lra']}:"
            f"measured_TP={vo_stats['input_tp']}:measured_thresh={vo_stats['input_thresh']}:"
            f"offset={vo_stats['target_offset']}:linear=true"
        )
        subprocess.run([ffmpeg_bin, "-v", "error", "-y", "-i", str(vo_pre), "-af", af_vo, "-ar", "48000", "-ac", "2", str(vo_norm)], check=True)
    else:
        shutil.copy2(vo_pre, vo_norm)

    # Step 2: Combine VO + sidechain-ducked BGM + timestamped Foley SFX
    pre_mix = tmp_dir / "pre_mix.wav"
    inputs: List[str] = ["-i", str(vo_norm)]
    filter_parts: List[str] = ["[0:a]aformat=sample_rates=48000:channel_layouts=stereo,asplit=2[vo_mix][vo_sc]"]
    mix_labels: List[str] = ["[vo_mix]"]

    in_idx = 1
    if bgm_path and bgm_path.is_file():
        inputs.extend(["-stream_loop", "-1", "-i", str(bgm_path)])
        # Set BGM bed ~ -24 dB during silence pockets; sidechaincompress ducks -6 dB under VO down to ~ -30 LUFS
        filter_parts.append(
            f"[{in_idx}:a]atrim=0:{total_dur_s:.3f},asetpts=PTS-STARTPTS,"
            f"aformat=sample_rates=48000:channel_layouts=stereo,volume=-22dB[bgm_bed]"
        )
        filter_parts.append(
            "[bgm_bed][vo_sc]sidechaincompress=threshold=0.015:ratio=6:attack=35:release=260:makeup=1[bgm_ducked]"
        )
        mix_labels.append("[bgm_ducked]")
        in_idx += 1

    for sfx_path, ts in sfx_events:
        if ts >= total_dur_s:
            continue
        delay_ms = max(0, int(round(ts * 1000.0)))
        inputs.extend(["-i", str(sfx_path)])
        lbl = f"sfx{in_idx}"
        filter_parts.append(
            f"[{in_idx}:a]aformat=sample_rates=48000:channel_layouts=stereo,"
            f"volume=-27dB,adelay={delay_ms}|{delay_ms},apad=whole_dur={total_dur_s:.3f},atrim=0:{total_dur_s:.3f}[{lbl}]"
        )
        mix_labels.append(f"[{lbl}]")
        in_idx += 1

    if len(mix_labels) == 1:
        filter_parts.append("[vo_mix]anull[amix_out]")
    else:
        n_in = len(mix_labels)
        filter_parts.append(
            f"{''.join(mix_labels)}amix=inputs={n_in}:duration=first:normalize=0,atrim=0:{total_dur_s:.3f}[amix_out]"
        )

    subprocess.run(
        [ffmpeg_bin, "-v", "error", "-y", *inputs,
         "-filter_complex", ";".join(filter_parts),
         "-map", "[amix_out]", "-ar", "48000", "-ac", "2", "-c:a", "pcm_s16le", str(pre_mix)],
        check=True,
    )

    # Step 3: Final 2-pass loudnorm targeting I=-14.0:LRA=3.0:TP=-1.5
    fin_stats = _measure_loudnorm_stats(ffmpeg_bin, pre_mix, i_tgt=-14.0, lra_tgt=3.0, tp_tgt=-1.5)
    if fin_stats:
        af_fin = (
            f"loudnorm=I=-14.0:LRA=3.0:TP=-1.5:"
            f"measured_I={fin_stats['input_i']}:measured_LRA={fin_stats['input_lra']}:"
            f"measured_TP={fin_stats['input_tp']}:measured_thresh={fin_stats['input_thresh']}:"
            f"offset={fin_stats['target_offset']}:linear=true"
        )
        subprocess.run([ffmpeg_bin, "-v", "error", "-y", "-i", str(pre_mix), "-af", af_fin, "-ar", "48000", "-ac", "2", str(out_wav)], check=True)
    else:
        shutil.copy2(pre_mix, out_wav)
    return out_wav


def run_gate3(mp4_path: Path, fmt: str, report_path: Path) -> Dict[str, Any]:
    """Verify resolution, FPS, pix_fmt, A/V sync, EBU R128 loudness, and freeze runs."""
    ffmpeg_bin = _find_tool("ffmpeg")
    ffprobe_bin = _find_tool("ffprobe")
    exp_w, exp_h = FORMAT_DIMS[fmt]

    # 1. ffprobe check
    probe = json.loads(
        subprocess.check_output(
            [ffprobe_bin, "-v", "error", "-show_streams", "-show_format", "-of", "json", str(mp4_path)],
            text=True,
        )
    )
    v_stream = next((s for s in probe["streams"] if s.get("codec_type") == "video"), None)
    a_stream = next((s for s in probe["streams"] if s.get("codec_type") == "audio"), None)
    failures: List[str] = []
    if not v_stream:
        failures.append("Missing video stream.")
    if not a_stream:
        failures.append("Missing audio stream.")

    vid_w = int(v_stream["width"]) if v_stream else 0
    vid_h = int(v_stream["height"]) if v_stream else 0
    pix_fmt = str(v_stream.get("pix_fmt", "")) if v_stream else ""
    rfr = str(v_stream.get("r_frame_rate", "0/1")) if v_stream else "0/1"
    num, den = (float(x) for x in rfr.split("/"))
    fps_val = num / max(1.0, den)
    vid_dur = float(v_stream.get("duration") or probe["format"].get("duration") or 0.0)
    aud_dur = float(a_stream.get("duration") or probe["format"].get("duration") or 0.0) if a_stream else 0.0
    av_diff = abs(vid_dur - aud_dur)

    if (vid_w, vid_h) != (exp_w, exp_h):
        failures.append(f"Resolution mismatch: got {vid_w}x{vid_h}, expected {exp_w}x{exp_h}.")
    if abs(fps_val - FPS) > 0.1:
        failures.append(f"FPS mismatch: got {fps_val:.2f}, expected {FPS}.")
    if pix_fmt != "yuv420p":
        failures.append(f"Pixel format mismatch: got {pix_fmt!r}, expected 'yuv420p'.")
    if av_diff > 0.25:
        failures.append(f"A/V duration delta {av_diff:.3f}s exceeds 0.25s.")

    # 2. ebur128 integrated loudness + true peak
    eb_proc = subprocess.run(
        [ffmpeg_bin, "-v", "info", "-i", str(mp4_path), "-af", "ebur128=peak=true", "-f", "null", "-"],
        capture_output=True, text=True, errors="replace",
    )
    i_matches = re.findall(r"Integrated loudness:\s*\r?\n?\s*I:\s*(-?[0-9.]+)\s*LUFS", eb_proc.stderr)
    tp_matches = re.findall(r"True peak:\s*\r?\n?\s*Peak:\s*(-?[0-9.]+)\s*dBFS", eb_proc.stderr)
    lufs = float(i_matches[-1]) if i_matches else -99.0
    tp_dbtp = float(tp_matches[-1]) if tp_matches else 0.0
    if not (-15.5 <= lufs <= -12.8):
        failures.append(f"EBU R128 integrated loudness {lufs:.2f} LUFS out of [-15.5, -12.8].")
    if tp_dbtp > -1.0:
        failures.append(f"True peak {tp_dbtp:.2f} dBTP exceeds -1.0 dBTP.")

    # 3. freezedetect > 2.5s
    fr_proc = subprocess.run(
        [ffmpeg_bin, "-v", "info", "-i", str(mp4_path), "-vf", "freezedetect=n=-50dB:d=2.5", "-f", "null", "-"],
        capture_output=True, text=True, errors="replace",
    )
    freeze_durs = [float(x) for x in re.findall(r"freeze_duration:\s*([0-9.]+)", fr_proc.stderr)]
    bad_freezes = [d for d in freeze_durs if d > 2.5]
    if bad_freezes:
        failures.append(f"Frozen video runs > 2.5s detected: {bad_freezes}")

    report = {
        "mp4": str(mp4_path),
        "format": fmt,
        "resolution": f"{vid_w}x{vid_h}",
        "fps": round(fps_val, 3),
        "pix_fmt": pix_fmt,
        "video_duration_s": round(vid_dur, 3),
        "audio_duration_s": round(aud_dur, 3),
        "av_diff_s": round(av_diff, 3),
        "integrated_lufs": round(lufs, 2),
        "true_peak_dbtp": round(tp_dbtp, 2),
        "freeze_events_gt_2_5s": bad_freezes,
        "gate3_status": "PASS" if not failures else "FAIL",
        "failures": failures,
    }
    report_path.write_text(json.dumps(report, indent=2), encoding="utf-8")
    return report


def assemble_episode(
    episode_dir: str,
    fmt: str = "short",
    bgm: Optional[str] = None,
    out_mp4: Optional[str] = None,
    frames_dir: Optional[str] = None,
) -> Dict[str, Any]:
    if fmt not in FORMAT_DIMS:
        raise ValueError(f"Unsupported format {fmt!r}; expected 'short' or 'long'")
    ep_dir = Path(episode_dir).resolve()
    ep_json = ep_dir / "episode.json"
    vo_wav = ep_dir / "audio" / "vo_master.wav"
    words_json = ep_dir / "audio" / "words.json"
    for req in (ep_json, vo_wav, words_json):
        if not req.is_file():
            raise FileNotFoundError(f"Missing required input: {req}")

    ep = json.loads(ep_json.read_text(encoding="utf-8"))
    words = json.loads(words_json.read_text(encoding="utf-8"))
    frames = _discover_frames(ep_dir, frames_dir=frames_dir)
    total_dur_s = len(frames) / float(FPS)

    ffmpeg_bin = _find_tool("ffmpeg")
    bgm_path = _pick_bgm(bgm, ep)
    sfx_pool = _scan_audio_files(SFX_DIRS)
    sfx_events = _resolve_sfx_events(ep, words, sfx_pool, total_dur_s=total_dur_s)

    dest_mp4 = Path(out_mp4).resolve() if out_mp4 else (ep_dir / f"final_{fmt}.mp4")
    dest_mp4.parent.mkdir(parents=True, exist_ok=True)
    report_path = ep_dir / "_assembly_report.json"

    with tempfile.TemporaryDirectory(prefix="v7_asm_") as td:
        td_path = Path(td)
        # 1. Concat frame list so any naming pattern works identically at constant 24 fps
        concat_txt = td_path / "frames.txt"
        step_s = 1.0 / float(FPS)
        lines_txt = []
        for f_p in frames:
            safe_p = str(f_p).replace("'", "'\\''")
            lines_txt.append(f"file '{safe_p}'")
            lines_txt.append(f"duration {step_s:.6f}")
        # FFmpeg concat demuxer needs the final file repeated without duration for exact last frame length
        last_safe = str(frames[-1]).replace("'", "'\\''")
        lines_txt.append(f"file '{last_safe}'")
        concat_txt.write_text("\n".join(lines_txt) + "\n", encoding="utf-8")

        # 2. Mix audio & captions
        mixed_wav = _build_audio_mix(ffmpeg_bin, vo_wav, bgm_path, sfx_events, total_dur_s, td_path / "mix_final.wav", td_path)
        ass_file = build_ass_captions(words, fmt, td_path / "captions.ass", total_dur_s)

        w_px, h_px = FORMAT_DIMS[fmt]
        fonts_escaped = FONTS_DIR.replace("\\", "/").replace(":", "\\:")
        vf_chain = (
            f"scale={w_px}:{h_px}:flags=lanczos,"
            f"ass=captions.ass:fontsdir='{fonts_escaped}',"
            f"format=yuv420p"
        )
        subprocess.run(
            [
                ffmpeg_bin, "-v", "error", "-y",
                "-f", "concat", "-safe", "0", "-i", str(concat_txt),
                "-i", str(mixed_wav),
                "-vf", vf_chain,
                "-r", str(FPS),
                "-c:v", "libx264", "-crf", "18", "-pix_fmt", "yuv420p",
                "-c:a", "aac", "-ar", "48000", "-ac", "2", "-b:a", "192k",
                "-movflags", "+faststart",
                "-shortest",
                str(dest_mp4),
            ],
            cwd=str(td_path),
            check=True,
        )

    report = run_gate3(dest_mp4, fmt, report_path)
    report["bgm_used"] = str(bgm_path) if bgm_path else None
    report["sfx_count"] = len(sfx_events)
    report_path.write_text(json.dumps(report, indent=2), encoding="utf-8")
    return report


def main(argv: Optional[List[str]] = None) -> int:
    ap = argparse.ArgumentParser(description="Assemble frames + multi-voice VO + BGM + SFX + captions and run Gate 3.")
    ap.add_argument("episode_dir", help="Episode folder with episode.json, frames/, audio/")
    ap.add_argument("--format", required=True, choices=("short", "long"))
    ap.add_argument("--bgm", default=None, help="Optional explicit BGM audio file")
    ap.add_argument("--out", default=None, help="Optional output MP4 path")
    ap.add_argument("--frames-dir", default=None, help="Optional override frames directory")
    args = ap.parse_args(argv)

    rep = assemble_episode(
        args.episode_dir,
        fmt=args.format,
        bgm=args.bgm,
        out_mp4=args.out,
        frames_dir=args.frames_dir,
    )
    print(f"[Gate 3] {json.dumps(rep)}", flush=True)
    return 0 if rep["gate3_status"] == "PASS" else 1


if __name__ == "__main__":
    sys.exit(main())
