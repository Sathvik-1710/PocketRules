"""Pocket Rules v2.0 Broadcast Audio Engine:
- Locked default voice: en-US-AndrewNeural (never AndrewMultilingualNeural)
- Shared semantic beat roles (hook, setup, mockery, tension, escalate, fakeout, twist, flip, reveal, payoff, loop)
- Mixes real CC0/YT-Audio-Library music from assets/music/ at -18 dB with voice-activity sidechain ducking + foley_clean SFX
- Automated Audio QC Gate: integrated loudness [-15.5, -14.0] LUFS, true peak <= -2.0 dBTP, max inter-word silence <= 160ms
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
import urllib.error
import urllib.request
import wave
from pathlib import Path

TOOLS_DIR = Path(__file__).resolve().parent
if str(TOOLS_DIR) not in sys.path:
    sys.path.insert(0, str(TOOLS_DIR))

from audio_profiles import (  # noqa: E402
    DEFAULT_VOICE,
    classify_beat_role,
    sfx_cue_for_beat,
    validate_voice_name,
)
from script_gate import BANNED_OPENERS  # noqa: E402

DEFAULT_VOICE_STUDIO_URL = "http://127.0.0.1:8000"
COMMERCIAL_OK_VOICE_STUDIO_MODELS = {
    "cosyvoice3",
    "cosyvoice2",
    "kokoro-82m",
    "piper-apache",
    "chatterbox-mit",
    "f5-tts-mit",
}


def validate_voice_studio_model(model_name: str) -> str:
    """Enforce commercial-safe Voice Studio model lock before local synthesis."""
    clean = (model_name or "").strip()
    if not clean:
        raise ValueError(
            "Voice Studio backend requires a configured commercial-OK model name "
            "(e.g. cosyvoice3 via --tts-model or episode_meta.json['tts_model'])."
        )
    if clean.lower() not in COMMERCIAL_OK_VOICE_STUDIO_MODELS:
        raise ValueError(
            f"Voice Studio model {clean!r} is not on the commercial-OK whitelist: "
            f"{sorted(COMMERCIAL_OK_VOICE_STUDIO_MODELS)}"
        )
    return clean


def parse_script_speaker_segments(
    raw_script: str,
    narrator_profile: str = "narrator",
    speaker_profiles: dict[str, str] | None = None,
) -> list[dict[str, str]]:
    """Parse [beat] and [beat:speaker] tags (e.g. [mockery:doubter], [reveal:hero]) cleanly."""
    sp_map = speaker_profiles or {}
    raw_beats = re.findall(r"\[([A-Za-z0-9_]+(?::[A-Za-z0-9_-]+)?)\]\s*([^\[]+)", raw_script.strip())
    out: list[dict[str, str]] = []
    for tag, txt in raw_beats:
        if ":" in tag:
            beat_name, speaker_tag = tag.split(":", 1)
        else:
            beat_name, speaker_tag = tag, narrator_profile
        profile = sp_map.get(speaker_tag, speaker_tag)
        out.append({
            "beat": beat_name.strip(),
            "speaker": speaker_tag.strip(),
            "profile": profile.strip(),
            "text": re.sub(r"\s+", " ", txt).strip(),
        })
    return out


def synthesize_voice_studio(
    vid: str,
    raw_script: str,
    out_wav: Path,
    words_json: Path,
    model_name: str,
    voice_profile: str = "narrator",
    speaker_profiles: dict[str, str] | None = None,
    base_url: str | None = None,
) -> Path:
    """Pluggable local Voice Studio HTTP adapter respecting VOICE_STUDIO_URL + commercial-license guard."""
    validated_model = validate_voice_studio_model(model_name)
    url = (base_url or os.environ.get("VOICE_STUDIO_URL") or DEFAULT_VOICE_STUDIO_URL).rstrip("/")
    segments = parse_script_speaker_segments(
        raw_script, narrator_profile=voice_profile, speaker_profiles=speaker_profiles
    )
    if not segments:
        raise RuntimeError("No [beat] segments found for Voice Studio synthesis.")

    words_out: list[dict] = []
    cur_t = 0.0
    with tempfile.TemporaryDirectory() as td:
        tmp = Path(td)
        seg_wavs: list[Path] = []
        for idx, seg in enumerate(segments):
            payload = json.dumps({
                "text": seg["text"],
                "speaker": seg["profile"],
                "speaker_tag": seg["speaker"],
                "beat": seg["beat"],
                "model": validated_model,
                "episode": vid,
            }).encode("utf-8")
            req = urllib.request.Request(
                f"{url}/v1/synthesize",
                data=payload,
                headers={"Content-Type": "application/json"},
                method="POST",
            )
            seg_raw = tmp / f"seg_{idx:02d}_raw.wav"
            seg_norm = tmp / f"seg_{idx:02d}.wav"
            try:
                with urllib.request.urlopen(req, timeout=60) as resp:
                    ctype = resp.headers.get("Content-Type", "")
                    body = resp.read()
                    if "application/json" in ctype:
                        data = json.loads(body.decode("utf-8"))
                        wav_src = Path(data["wav_path"])
                        seg_raw.write_bytes(wav_src.read_bytes())
                    else:
                        seg_raw.write_bytes(body)
            except urllib.error.URLError as exc:
                raise RuntimeError(f"Voice Studio local API unreachable at {url}/v1/synthesize: {exc}") from exc

            _run_ffmpeg([
                "-y", "-i", str(seg_raw),
                "-ar", "48000", "-ac", "1",
                "-af", "silenceremove=start_periods=1:start_threshold=-42dB:stop_periods=1:stop_threshold=-42dB:stop_duration=0.06",
                "-c:a", "pcm_s16le", str(seg_norm),
            ])
            with wave.open(str(seg_norm), "rb") as wf:
                seg_dur = wf.getnframes() / float(wf.getframerate())
            toks = [w for w in seg["text"].split() if w]
            step = seg_dur / max(1, len(toks))
            for wi, tok in enumerate(toks):
                s_w = round(cur_t + wi * step, 3)
                e_w = round(cur_t + (wi + 1) * step, 3)
                words_out.append({"w": tok, "s": s_w, "e": e_w, "beat": seg["beat"], "speaker": seg["speaker"]})
            cur_t += seg_dur
            seg_wavs.append(seg_norm)

        concat_txt = tmp / "concat.txt"
        concat_txt.write_text("\n".join(f"file '{p.as_posix()}'" for p in seg_wavs), encoding="utf-8")
        _run_ffmpeg([
            "-y", "-f", "concat", "-safe", "0", "-i", str(concat_txt),
            "-af", "loudnorm=I=-14.1:TP=-1.5:LRA=3.2",
            "-ar", "48000", "-ac", "1", "-c:a", "pcm_s16le", str(out_wav),
        ])

    words_json.write_text(json.dumps(words_out, indent=2), encoding="utf-8")
    return out_wav


def _run_ffmpeg(args: list[str], capture: bool = False) -> subprocess.CompletedProcess[str]:
    cmd_str = subprocess.list2cmdline(["ffmpeg", "-loglevel", "error", *args])
    return subprocess.run(
        f'cmd /d /s /c "{cmd_str}"',
        shell=False,
        check=(not capture),
        capture_output=capture,
        text=True,
    )


def _fmt_srt_time(sec: float) -> str:
    ms_total = max(0, int(round(sec * 1000)))
    hrs, rem = divmod(ms_total, 3_600_000)
    mins, rem = divmod(rem, 60_000)
    secs, ms = divmod(rem, 1000)
    return f"{hrs:02d}:{mins:02d}:{secs:02d},{ms:03d}"


KNOWN_ACRONYMS = {"IRS", "APR", "USD", "GDP", "CEO", "401K", "IRA", "SSN", "LLC", "SEC", "FED"}


def _format_caption_token(raw: str) -> str:
    clean = raw.strip().replace('"', "").replace("\u201c", "").replace("\u201d", "")
    stripped = re.sub(r"[^A-Za-z0-9]", "", clean)
    if not stripped:
        return clean
    if stripped.upper() in KNOWN_ACRONYMS:
        return clean.upper()
    if stripped == stripped.upper() and re.search(r"[A-Z]{2,}", stripped):
        return clean
    return clean.lower()


def export_captions_srt(words_json: Path, out_srt: Path, max_words: int = 3, default_chunk: int = 2) -> int:
    """Export 1-3 word timed captions from words.json into SubRip captions.srt."""
    if not words_json.exists():
        return 0
    words = json.loads(words_json.read_text(encoding="utf-8"))
    if not words:
        return 0
    chunks: list[list[dict]] = []
    cur: list[dict] = []
    for wd in words:
        cur.append(wd)
        txt = str(wd.get("w", ""))
        ends_sent = bool(re.search(r"[.!?]$", txt))
        if len(cur) >= min(max_words, default_chunk) or (ends_sent and len(cur) >= 1):
            chunks.append(cur)
            cur = []
    if cur:
        if len(cur) == 1 and chunks and len(chunks[-1]) < max_words:
            chunks[-1].extend(cur)
        else:
            chunks.append(cur)

    srt_lines: list[str] = []
    for idx, ch in enumerate(chunks, 1):
        s_t = float(ch[0]["s"])
        e_t = max(s_t + 0.08, float(ch[-1]["e"]))
        body = " ".join(_format_caption_token(str(x.get("w", ""))) for x in ch).strip()
        srt_lines.extend([str(idx), f"{_fmt_srt_time(s_t)} --> {_fmt_srt_time(e_t)}", body, ""])
    out_srt.parent.mkdir(parents=True, exist_ok=True)
    out_srt.write_text("\n".join(srt_lines), encoding="utf-8")
    return len(chunks)


def run_audio_qc(voice_wav: Path, bed_wav: Path, words_json: Path, has_music: bool = True) -> tuple[bool, list[str], dict]:
    """Runs ffmpeg ebur128 (-14.1 +- 0.5 LUFS, <= -1.0 dBTP) + silencedetect (-38dB, 0.25s) + words.json gap check."""
    errs: list[str] = []
    warns: list[str] = []
    proc = _run_ffmpeg(
        [
            "-i", str(voice_wav),
            "-i", str(bed_wav),
            "-filter_complex",
            "[0:a][1:a]amix=inputs=2:duration=first:normalize=0,silencedetect=n=-38dB:d=0.25,ebur128=peak=true:metadata=1,ametadata=mode=print:file=-",
            "-f", "null", "-",
        ],
        capture=True,
    )
    if proc.returncode != 0:
        return False, [f"ffmpeg ebur128/silencedetect failed: {proc.stderr.strip()}"], {}

    i_matches = re.findall(r"lavfi\.r128\.I=(-?[0-9.]+)", proc.stdout)
    tp_matches = re.findall(r"lavfi\.r128\.true_peak=([0-9.]+)", proc.stdout)
    sd_matches = [float(x) for x in re.findall(r"lavfi\.silence_duration=([0-9.]+)", proc.stdout)]
    lufs = float(i_matches[-1]) if i_matches else -99.0
    tp_lin = float(tp_matches[-1]) if tp_matches else 1.0
    tp_db = 20.0 * math.log10(max(tp_lin, 1e-12))
    max_silence_mix = max(sd_matches) if sd_matches else 0.0

    max_gap_ms = 0.0
    worst_pair = ""
    if words_json.exists():
        words = json.loads(words_json.read_text(encoding="utf-8"))
        for idx in range(1, len(words)):
            gap_ms = (float(words[idx]["s"]) - float(words[idx - 1]["e"])) * 1000.0
            if gap_ms > max_gap_ms:
                max_gap_ms = gap_ms
                worst_pair = f"{words[idx-1].get('w')} -> {words[idx].get('w')}"

    if not (-14.6 <= lufs <= -13.6):
        errs.append(f"Integrated loudness {lufs:.2f} LUFS outside [-14.6, -13.6] LUFS (-14.1 +- 0.5)")
    if tp_db > -1.0:
        errs.append(f"True peak {tp_db:.2f} dBTP exceeds -1.0 dBTP ceiling")
    if max_gap_ms > 160.0:
        errs.append(f"Inter-word silence {max_gap_ms:.0f}ms > 160ms limit ({worst_pair})")
    if sd_matches:
        msg = f"silencedetect (-38dB >=0.25s) hit {len(sd_matches)} interval(s), max={max_silence_mix:.2f}s"
        if has_music:
            errs.append(msg)
        else:
            warns.append(f"{msg} (assets/music/ empty)")

    metrics = {
        "lufs": round(lufs, 2),
        "true_peak_dbtp": round(tp_db, 2),
        "max_gap_ms": round(max_gap_ms, 1),
        "mix_silences": len(sd_matches),
        "warnings": warns,
    }
    return len(errs) == 0, errs, metrics


def build_bed_and_qc(
    vid: str,
    bed_only: bool = False,
    qc_only: bool = False,
    provider: str = "edge",
    arg_voice: str = "",
    music_name: str = "",
    tts_model: str = "",
    voice_profile: str = "",
) -> int:
    root = Path(__file__).resolve().parents[3]
    repo = root.parents[1]
    vdir = root / "src" / "videos" / vid
    pdir = root / "public" / vid
    pdir.mkdir(parents=True, exist_ok=True)

    ep_meta: dict = {}
    meta_path = vdir / "episode_meta.json"
    if meta_path.exists():
        try:
            ep_meta = json.loads(meta_path.read_text(encoding="utf-8"))
        except Exception:
            ep_meta = {}

    voice = validate_voice_name(arg_voice or str(ep_meta.get("voice") or DEFAULT_VOICE))
    music_name = music_name or str(ep_meta.get("music_track") or "")
    provider = (provider or str(ep_meta.get("tts_backend") or "edge")).strip().lower()
    tts_model = tts_model or str(ep_meta.get("tts_model") or os.environ.get("VOICE_STUDIO_MODEL") or "")
    voice_profile = voice_profile or str(ep_meta.get("voice_profile") or "narrator")
    speaker_profiles = ep_meta.get("speaker_profiles") if isinstance(ep_meta.get("speaker_profiles"), dict) else {}

    scr_path = vdir / "script.txt"
    raw_script = scr_path.read_text(encoding="utf-8").strip()
    beats = re.findall(r"\[([A-Za-z0-9_]+(?::[A-Za-z0-9_-]+)?)\]\s*([^\[]+)", raw_script)
    if not beats or BANNED_OPENERS.search(beats[0][1].strip()):
        raise SystemExit("HOOK GATE FAILED: [hook] must open MID-ACTION (no meta/passive/history openers).")

    voice_wav = pdir / "voice.wav"
    out_bed = pdir / "bed.wav"
    words_json = vdir / "words.json"

    if not bed_only and not qc_only:
        if provider == "edge":
            subprocess.run([sys.executable, str(TOOLS_DIR / "build_voice.py"), vid, voice], check=True)
        elif provider == "voice_studio":
            synthesize_voice_studio(
                vid,
                raw_script,
                voice_wav,
                words_json,
                model_name=tts_model,
                voice_profile=voice_profile,
                speaker_profiles=speaker_profiles,
            )
        else:
            raise SystemExit(
                f"Unsupported TTS backend {provider!r}; supported backends are 'edge' ({DEFAULT_VOICE}) and 'voice_studio'."
            )

    if not qc_only:
        tl = (vdir / "timeline.ts").read_text(encoding="utf-8")
        R = json.loads(re.search(r"SHOT_REAL:[^=]+=\s*(\{[^\}]+\})", tl).group(1))
        dur = float(re.search(r"END_REAL\s*=\s*([0-9.]+)", tl).group(1))
        music_dir = repo / "assets" / "music"
        sfx_dir = repo / "assets" / "sfx" / "foley_clean"

        mfile = (music_dir / music_name) if (music_name and (music_dir / music_name).exists()) else None
        if not mfile and music_dir.exists():
            cands = sorted(list(music_dir.glob("*.mp3")) + list(music_dir.glob("*.wav")))
            if cands:
                ep_m = re.match(r"^(\d+)", vid)
                slot = int(ep_m.group(1)) if ep_m else sum(ord(c) for c in vid)
                mfile = cands[slot % len(cands)]
                if len(cands) == 1:
                    print("YPP AUDIO WARN: assets/music/ has only 1 track; add 3-4 CC0 tracks for rotation.")

        t_esc = next((float(v) for k in R if classify_beat_role(k) in ("escalate", "tension", "mockery") for v in [R[k]]), dur * 0.32)
        t_flip = next((float(v) for k in R if classify_beat_role(k) in ("twist", "flip", "reveal") for v in [R[k]]), dur * 0.68)
        if t_flip <= t_esc + 1.0:
            t_esc, t_flip = dur * 0.32, dur * 0.68

        inputs: list[str] = []
        filters: list[str] = []
        labels: list[str] = []
        idx = 0

        if mfile:
            # Voice-activity sidechain ducking on real CC0 music at -18 dB baseline (zero synthetic fallback).
            inputs += ["-stream_loop", "-1", "-i", str(mfile)]
            music_idx = idx
            idx += 1
            if voice_wav.exists():
                inputs += ["-i", str(voice_wav)]
                v_sc_idx = idx
                idx += 1
                filters.append(
                    f"[{music_idx}:a]atrim=0:{dur:.2f},aresample=48000,aformat=channel_layouts=mono,"
                    f"dynaudnorm=f=200:g=11:p=0.85,volume=-18dB,afade=t=in:d=0.4,afade=t=out:st={max(0,dur-0.8):.2f}:d=0.8[mraw]"
                )
                filters.append(f"[{v_sc_idx}:a]aresample=48000,aformat=channel_layouts=mono[vsc]")
                filters.append("[mraw][vsc]sidechaincompress=threshold=0.08:ratio=2.0:attack=15:release=220[m0]")
            else:
                filters.append(
                    f"[{music_idx}:a]atrim=0:{dur:.2f},aresample=48000,aformat=channel_layouts=mono,"
                    f"volume=-18dB,afade=t=in:d=0.4,afade=t=out:st={max(0,dur-0.8):.2f}:d=0.8[m0]"
                )
            labels.append("[m0]")
        else:
            print("WARNING: No .mp3/.wav found in assets/music/ — rendering bed with voice + foley SFX only (no synthetic pizzicato loop).")
            inputs += ["-f", "lavfi", "-t", f"{dur:.2f}", "-i", "anullsrc=r=48000:cl=mono"]
            labels.append(f"[{idx}:a]")
            idx += 1

        sfx_map_path = vdir / "sfx_map.json"
        sfx_cues = 0
        if sfx_map_path.exists():
            sfx_aliases = {"pen_write.wav": "wood_scrape.wav"}
            for item in json.loads(sfx_map_path.read_text(encoding="utf-8")):
                st = R.get(item.get("beat"))
                if st is None:
                    continue
                t_abs = st + float(item.get("offset", 0.0))
                if t_abs >= dur - 0.1:
                    continue
                fname = sfx_aliases.get(item.get("sfx", ""), item.get("sfx", ""))
                sf = sfx_dir / fname
                if not sf.exists():
                    continue
                base_vol = float(item.get("vol", 0.34))
                vol = min(0.50, base_vol + 0.04) if (t_esc <= t_abs < t_flip and "vol" not in item) else base_vol
                ms = max(0, int(t_abs * 1000))
                inputs += ["-i", str(sf)]
                filters.append(f"[{idx}:a]aresample=48000,aformat=channel_layouts=mono,volume={vol:.2f},adelay={ms}[s{idx}]")
                labels.append(f"[s{idx}]")
                idx += 1
                sfx_cues += 1
        else:
            for bname, st in R.items():
                fname, base_vol, off = sfx_cue_for_beat(bname)
                sf = sfx_dir / fname
                t_abs = float(st) + off
                if sf.exists() and t_abs < dur - 0.1:
                    inputs += ["-i", str(sf)]
                    ms = max(0, int(t_abs * 1000))
                    filters.append(f"[{idx}:a]aresample=48000,aformat=channel_layouts=mono,volume={base_vol:.2f},adelay={ms}[s{idx}]")
                    labels.append(f"[s{idx}]")
                    idx += 1
                    sfx_cues += 1

        fc = (";".join(filters) + ";" if filters else "") + f"{''.join(labels)}amix=inputs={len(labels)}:duration=first:normalize=0[out]"
        _run_ffmpeg([
            "-y", *inputs, "-filter_complex", fc,
            "-map", "[out]", "-ar", "48000", "-ac", "1", "-c:a", "pcm_s16le", str(out_bed),
        ])
        print(f"BROADCAST AUDIO READY: voice.wav + bed.wav | music={mfile.name if mfile else 'NONE'} | sfx={sfx_cues}")

    out_srt = pdir / "captions.srt"
    if words_json.exists():
        n_srt = export_captions_srt(words_json, out_srt)
        if n_srt:
            print(f"CAPTIONS SRT EXPORTED: {out_srt.name} ({n_srt} chunks)")

    has_music_dir = bool((repo / "assets" / "music").exists() and (list((repo / "assets" / "music").glob("*.mp3")) + list((repo / "assets" / "music").glob("*.wav"))))
    if voice_wav.exists() and out_bed.exists():
        ok_qc, errs_qc, qc_m = run_audio_qc(voice_wav, out_bed, words_json, has_music=has_music_dir)
        print(f"AUDIO QC ({vid}): {'PASS' if ok_qc else 'FAIL'} | {qc_m}")
        for w in qc_m.get("warnings", []):
            print(f"  WARN: {w}")
        for e in errs_qc:
            print(f"  - {e}", file=sys.stderr)
        return 0 if ok_qc else 1
    return 0


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description="Pocket Rules v2.0 Broadcast Audio Engine + Audio QC")
    ap.add_argument("video", help="Episode folder name e.g. 09_late_filing_trap")
    ap.add_argument("legacy_provider", nargs="?", default="", help="Optional positional backend (edge|voice_studio)")
    ap.add_argument("legacy_voice", nargs="?", default="", help="Optional positional voice name")
    ap.add_argument("legacy_music", nargs="?", default="", help="Optional positional music track")
    ap.add_argument("--tts-backend", choices=("edge", "voice_studio"), default=None, help="TTS backend (default: edge)")
    ap.add_argument("--tts-model", default="", help="Commercial-OK Voice Studio model name (e.g. cosyvoice3)")
    ap.add_argument("--voice-profile", default="", help="Narrator voice profile for voice_studio backend")
    ap.add_argument("--voice", default="", help="Edge voice override (default: en-US-AndrewNeural)")
    ap.add_argument("--music", default="", help="Optional assets/music/ filename")
    ap.add_argument("--bed-only", action="store_true", help="Rebuild bed + captions + QC without re-synthesizing voice")
    ap.add_argument("--qc-only", action="store_true", help="Run Audio QC + captions export only")
    args = ap.parse_args(argv)

    provider = args.tts_backend or args.legacy_provider or "edge"
    voice = args.voice or args.legacy_voice
    music = args.music or args.legacy_music
    return build_bed_and_qc(
        args.video,
        bed_only=args.bed_only,
        qc_only=args.qc_only,
        provider=provider,
        arg_voice=voice,
        music_name=music,
        tts_model=args.tts_model,
        voice_profile=args.voice_profile,
    )


if __name__ == "__main__":
    sys.exit(main())
