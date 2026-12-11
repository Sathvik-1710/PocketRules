"""Lip sync for PocketRules v7_blender (`M` / `A` / `E` / `O` discrete visemes, zero forced teeth).

Reads word timings ([{w, s, e}] seconds) and optional VO WAV/MP3 loudness:
  - Splits words into syllable vowel groups and onset consonants (`m/b/p` -> `M`, `f/v` -> `E`,
    `a` -> `A`, `e/i/y` -> `E`, `o/u` -> `O`).
  - Uses a 0.15s pause-bridging threshold so mouths snap shut cleanly (`vis="M"`) on pauses.
  - Enforces a 2-frame hold minimum on open visemes (`A`/`E`/`O`) to prevent 1-frame mouth jitter.
  - Never emits `t` (`mo_teeth`) > 0 on speech; teeth stay purely peak-expression controlled.
"""
import json
import math
import subprocess
import numpy as np

VOW = "aeiouy"
PAUSE_BRIDGE_S = 0.15

SHAPE = {
    "a": (0.88, 1.05, 0.0),
    "o": (0.70, 0.60, 0.0),
    "u": (0.46, 0.48, 0.0),
    "e": (0.56, 1.15, 0.0),
    "i": (0.44, 1.10, 0.0),
    "y": (0.44, 1.10, 0.0),
}

VIS_MAP = {"a": "A", "e": "E", "i": "E", "y": "E", "o": "O", "u": "O"}


def syllables(word):
    """Split word into [(onset, vowels), ...]; drops silent trailing 'e'."""
    w = "".join(c for c in word.lower() if c.isalpha())
    groups, on, i = [], "", 0
    while i < len(w):
        if w[i] in VOW and not (w[i] == "y" and i == 0):
            j = i
            while j < len(w) and w[j] in VOW:
                j += 1
            groups.append((on, w[i:j]))
            on = ""
            i = j
        else:
            on += w[i]
            i += 1
    if len(groups) > 1 and groups[-1][1] == "e" and w.endswith("e"):
        groups.pop()
    return groups or [(on, "a")]


def loudness(audio, fps, t_offset, nf):
    """RMS energy around each frame (2-frame window), frames 1..nf."""
    raw = subprocess.run(
        ["ffmpeg", "-loglevel", "error", "-i", audio, "-ac", "1", "-ar", "8000", "-f", "s16le", "-"],
        capture_output=True,
        check=True,
    ).stdout
    x = np.frombuffer(raw, np.int16).astype(np.float32) / 32768.0
    out = np.zeros(nf + 2, np.float32)
    for f in range(1, nf + 2):
        t = t_offset + (f - 1) / fps
        a = int(max(0, (t - 1.0 / fps) * 8000))
        b = int(max(a + 1, (t + 1.0 / fps) * 8000))
        seg = x[a:b]
        out[f] = float(np.sqrt(np.mean(seg * seg))) if len(seg) else 0.0
    return out


def _viseme_at(mine, t):
    """Compute raw discrete viseme ('M'|'A'|'E'|'O') at VO time `t`."""
    for wd in mine:
        if wd["s"] <= t <= wd["e"]:
            sy = syllables(wd["w"])
            dur = max(0.05, (wd["e"] - wd["s"])) / len(sy)
            k = min(len(sy) - 1, max(0, int((t - wd["s"]) / dur)))
            on, v = sy[k]
            ts = wd["s"] + k * dur
            u = (t - ts) / dur
            if u < 0.22:
                if any(c in on for c in "mbp"):
                    return "M"
                if any(c in on for c in "fv"):
                    return "E"
            if u > 0.88:
                return "M"
            return VIS_MAP.get(v[0], "A")
    return "M"


def _apply_min_hold(vis_seq, min_hold=2):
    """Enforce >= 2-frame hold on non-'M' visemes while preserving 'M' pauses."""
    if min_hold <= 1 or len(vis_seq) < 3:
        return vis_seq
    frames = sorted(vis_seq)
    out = dict(vis_seq)
    i = 0
    while i < len(frames):
        f0 = frames[i]
        v = out[f0]
        j = i + 1
        while j < len(frames) and frames[j] == frames[j - 1] + 1 and out[frames[j]] == v:
            j += 1
        run_len = j - i
        if v != "M" and run_len < min_hold:
            if i + 1 < len(frames) and frames[i + 1] == f0 + 1 and out[frames[i + 1]] != "M":
                out[frames[i + 1]] = v
            elif i > 0 and frames[i - 1] == f0 - 1:
                out[f0] = out[frames[i - 1]]
        i = j
    return out


def _norm_words(words):
    """Normalize word dicts across {'s','e','w'}, {'start','end','word'}, or {'start_s','end_s','text'}."""
    norm = []
    for item in words:
        s = item.get("s", item.get("start", item.get("start_s", 0.0)))
        e = item.get("e", item.get("end", item.get("end_s", s)))
        w = item.get("w", item.get("word", item.get("text", "")))
        norm.append({"s": float(s), "e": float(e), "w": str(w)})
    return norm


def mouth_track(words, spans, t_offset, fps=24, audio=None, nf=400, gain=1.0, pause_bridge_s=PAUSE_BRIDGE_S):
    """Compute per-frame mouth dictionary `{f: {'vis': 'M'|'A'|'E'|'O', 'o': float, 'w': float, 't': 0.0, 'acc': float}}`."""
    words_n = _norm_words(words)
    mine = [w for w in words_n if any(a - 0.05 <= w["s"] < b for a, b in spans)]
    if not mine:
        return {}
    keys, peaks = [], []
    for wd in mine:
        sy = syllables(wd["w"])
        dur = max(0.05, (wd["e"] - wd["s"])) / len(sy)
        for k, (on, v) in enumerate(sy):
            ts = wd["s"] + k * dur
            o, wi, _ = SHAPE[v[0]]
            if any(c in on for c in "mbp"):
                keys.append((ts, 0.0, 0.85, 0.0))
            elif any(c in on for c in "fv"):
                keys.append((ts, 0.1, 1.0, 0.0))
            else:
                keys.append((ts, 0.22 * o, wi, 0.0))
            keys.append((ts + 0.42 * dur, o, wi, 0.0))
            keys.append((ts + 0.90 * dur, 0.28 * o, wi * 0.95, 0.0))
            if k == 0:
                peaks.append(ts + 0.42 * dur)
        keys.append((wd["e"] + 0.03, 0.0, 0.95, 0.0))
    keys.sort()

    env = loudness(audio, fps, t_offset, nf) if audio else None
    if env is not None:
        fr_in = [f for f in range(1, nf + 1) if any(w["s"] <= t_offset + (f - 1) / fps <= w["e"] for w in mine)]
        ref = float(np.percentile(env[fr_in], 85)) if fr_in else 1.0

    ts_ = np.array([k[0] for k in keys])
    cols = np.array([k[1:] for k in keys])
    out = {}
    raw_vis = {}

    for f in range(1, nf + 1):
        t = t_offset + (f - 1) / fps
        # Determine if `t` lies inside an active word vs. a pause gap
        active = next((w for w in mine if w["s"] <= t <= w["e"]), None)
        if active is None:
            near = min(min(abs(t - w["s"]), abs(t - w["e"])) for w in mine)
            prev_w = max((w for w in mine if w["e"] < t), key=lambda w: w["e"], default=None)
            next_w = min((w for w in mine if w["s"] > t), key=lambda w: w["s"], default=None)
            gap = (next_w["s"] - prev_w["e"]) if (prev_w and next_w) else 999.0
            if near > pause_bridge_s or gap >= pause_bridge_s:
                raw_vis[f] = "M"
                out[f] = dict(vis="M", o=0.0, w=0.95, t=0.0, acc=0.0)
                continue

        v = _viseme_at(mine, t)
        if v == "M" and active is None:
            raw_vis[f] = "M"
            out[f] = dict(vis="M", o=0.0, w=0.95, t=0.0, acc=0.0)
            continue

        ss = np.linspace(t - 0.3 / fps, t + 0.3 / fps, 3)
        o, wi, _ = [float(np.mean(np.interp(ss, ts_, cols[:, j]))) for j in range(3)]
        if env is not None:
            wd_ = min(mine, key=lambda w: 0 if w["s"] <= t <= w["e"] else min(abs(t - w["s"]), abs(t - w["e"])))
            wf = [g for g in range(max(1, int((wd_["s"] - t_offset) * fps)), min(nf, int((wd_["e"] - t_offset) * fps) + 2) + 1)]
            pk = max(float(env[g]) for g in wf) if wf else ref
            o *= 0.45 + 0.75 * min(1.0, env[f] / max(1e-6, pk))
        o = max(0.0, min(1.0, o * gain))
        if o < 0.08:
            v = "M"
        acc = sum(math.exp(-((t - p) / 0.07) ** 2) for p in peaks)
        raw_vis[f] = v
        out[f] = dict(vis=v, o=float(o), w=float(wi), t=0.0, acc=float(min(1.0, acc)))

    held_vis = _apply_min_hold(raw_vis, min_hold=2)
    for f, v in held_vis.items():
        if f in out:
            out[f]["vis"] = v
            out[f]["t"] = 0.0
    return out
