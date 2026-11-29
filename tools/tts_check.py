#!/usr/bin/env python3
"""Pocket Rules — T22 TTS Engine Check & Voice Change Tracker (`tools/tts_check.py`).

Checks edge-tts connectivity with a hard 3-second timeout (DNS + HTTPS connect),
decides 'edge' or 'kokoro' once per episode so voices/engines are never mixed inside
an episode, tracks engine/voice history, and prints WARNING "voice changed" when the
engine or voice differs from the previous rendered episode.

Does NOT modify any voice names or speeds (T17 is gated).
"""

from __future__ import annotations

import argparse
import http.client
import json
import socket
import sys
import time
from datetime import datetime, timedelta, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DEFAULT_CONFIG = ROOT / "data" / "tts_config.json"
DEFAULT_HISTORY = ROOT / "data" / "tts_last.json"
DEFAULT_SCRIPT = ROOT / "script.json"
DEFAULT_LOCK = ROOT / "pipeline" / "gate" / "style.lock.json"
IST = timezone(timedelta(hours=5, minutes=30))

KOKORO_VOICE_MAP = {
    "en-US-AndrewNeural": "am_adam",
    "en-US-BrianNeural": "am_adam",
    "en-US-ChristopherNeural": "am_onyx",
    "en-US-SteffanNeural": "am_michael",
    "en-US-AvaNeural": "af_heart",
    "en-US-EmmaNeural": "af_bella",
    "en-US-JennyNeural": "af_heart",
    "am_adam": "am_adam",
    "am_onyx": "am_onyx",
    "af_heart": "af_heart",
}


def load_tts_config(cfg_path: Path = DEFAULT_CONFIG) -> dict:
    base = {
        "default_tts": "auto",
        "edge_host": "speech.platform.bing.com",
        "edge_port": 443,
        "connect_timeout_sec": 3.0,
    }
    if cfg_path.exists():
        try:
            loaded = json.loads(cfg_path.read_text(encoding="utf-8"))
            if isinstance(loaded, dict):
                base.update(loaded)
        except Exception:
            pass
    return base


def probe_edge_host(host: str, port: int = 443, timeout_sec: float = 3.0) -> tuple[bool, float, str]:
    """Hard <= 3.0s DNS + short HTTPS connect probe against edge-tts host."""
    t0 = time.perf_counter()
    old_timeout = socket.getdefaulttimeout()
    socket.setdefaulttimeout(timeout_sec)
    try:
        # 1. DNS check bounded by timeout budget
        socket.getaddrinfo(host, port, type=socket.SOCK_STREAM)
        rem = max(0.2, timeout_sec - (time.perf_counter() - t0))
        # 2. Short TLS HTTPS connect check
        conn = http.client.HTTPSConnection(host, port, timeout=rem)
        try:
            conn.connect()
        finally:
            conn.close()
        elapsed = time.perf_counter() - t0
        return True, elapsed, "ok"
    except Exception as exc:
        elapsed = time.perf_counter() - t0
        return False, elapsed, f"{type(exc).__name__}: {exc}"
    finally:
        socket.setdefaulttimeout(old_timeout)


def resolve_voices(engine: str, script_path: Path = DEFAULT_SCRIPT) -> tuple[str, list[str]]:
    lock_voice = "en-US-AndrewNeural"
    if DEFAULT_LOCK.exists():
        try:
            lock_voice = json.loads(DEFAULT_LOCK.read_text(encoding="utf-8")).get("voice", {}).get("script_json_key", lock_voice)
        except Exception:
            pass
    base_v = lock_voice
    voices: list[str] = []
    if script_path.exists():
        try:
            sc = json.loads(script_path.read_text(encoding="utf-8"))
            base_v = sc.get("voice") or lock_voice
            spk_voices = sc.get("speaker_voices") or {}
            lines = sc.get("lines") or []
            seen = set()
            for ln in lines:
                spk = (ln.get("speaker") or "bill").strip().lower()
                raw_v = ln.get("voice") or spk_voices.get(spk) or base_v
                mapped = KOKORO_VOICE_MAP.get(raw_v, raw_v) if engine == "kokoro" else raw_v
                if mapped not in seen:
                    seen.add(mapped)
                    voices.append(mapped)
        except Exception:
            pass
    if not voices:
        voices = [KOKORO_VOICE_MAP.get(base_v, "am_adam") if engine == "kokoro" else base_v]
    return ", ".join(voices), voices


def main() -> int:
    ap = argparse.ArgumentParser(description="Pocket Rules T22 TTS Engine Connectivity Check")
    ap.add_argument("--tts", choices=("auto", "edge", "kokoro"), default=None, help="TTS mode override (default from data/tts_config.json)")
    ap.add_argument("--config", type=Path, default=DEFAULT_CONFIG, help="TTS config JSON path")
    ap.add_argument("--script", type=Path, default=DEFAULT_SCRIPT, help="Script JSON path")
    ap.add_argument("--history", type=Path, default=DEFAULT_HISTORY, help="Previous TTS state JSON")
    ap.add_argument("--record-out", type=Path, default=None, help="Optional per-episode TTS metadata output JSON")
    ap.add_argument("--no-update-history", action="store_true", help="Do not overwrite data/tts_last.json (for dry probes)")
    args = ap.parse_args()

    cfg = load_tts_config(args.config)
    mode = args.tts or cfg.get("default_tts", "auto")
    if mode not in ("auto", "edge", "kokoro"):
        mode = "auto"
    host = str(cfg.get("edge_host", "speech.platform.bing.com"))
    port = int(cfg.get("edge_port", 443))
    timeout_sec = min(3.0, float(cfg.get("connect_timeout_sec", 3.0)))

    print(f"TTS config default={cfg.get('default_tts', 'auto')} | requested={mode} | edge_host={host} | timeout={timeout_sec:.1f}s")

    reason = ""
    elapsed = 0.0
    if mode == "kokoro":
        engine = "kokoro"
        reason = "forced --tts kokoro"
    elif mode == "edge":
        ok, elapsed, err = probe_edge_host(host, port, timeout_sec)
        if not ok:
            print(f"ERROR: --tts edge requested but {host} probe failed in {elapsed:.2f}s ({err})", file=sys.stderr)
            return 2
        engine = "edge-tts"
        reason = f"edge probe ok ({elapsed:.2f}s)"
    else:
        ok, elapsed, err = probe_edge_host(host, port, timeout_sec)
        if ok:
            engine = "edge-tts"
            reason = f"auto probe ok ({elapsed:.2f}s)"
        else:
            engine = "kokoro"
            reason = f"auto fallback to kokoro in {elapsed:.2f}s ({err})"

    voice_str, voice_list = resolve_voices(engine, args.script)

    prev = None
    if args.history.exists():
        try:
            prev = json.loads(args.history.read_text(encoding="utf-8"))
        except Exception:
            prev = None

    changed = False
    if isinstance(prev, dict) and prev.get("tts_engine"):
        if prev.get("tts_engine") != engine or prev.get("tts_voice") != voice_str:
            changed = True
            print(
                f'WARNING "voice changed": previous=({prev.get("tts_engine")}, {prev.get("tts_voice")}) '
                f'-> current=({engine}, {voice_str})'
            )

    now_ist = datetime.now(IST).replace(microsecond=0)
    payload = {
        "tts_engine": engine,
        "tts_voice": voice_str,
        "voices": voice_list,
        "mode": mode,
        "default_mode": cfg.get("default_tts", "auto"),
        "reason": reason,
        "probe_sec": round(elapsed, 3),
        "voice_changed": changed,
        "checked_at_ist": now_ist.isoformat(),
    }

    if not args.no_update_history:
        args.history.parent.mkdir(parents=True, exist_ok=True)
        args.history.write_text(json.dumps(payload, indent=2) + "\n", encoding="utf-8")
    if args.record_out is not None:
        args.record_out.parent.mkdir(parents=True, exist_ok=True)
        args.record_out.write_text(json.dumps(payload, indent=2) + "\n", encoding="utf-8")

    print(f"TTS_ENGINE={engine} | TTS_VOICE={voice_str} | {reason}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
