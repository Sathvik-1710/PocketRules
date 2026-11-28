#!/usr/bin/env python3
"""Pocket Rules — T19 Batch Queue Runner (`pipeline/queue_runner.py`).

Safely processes approved scripts from pipeline/gate/queue/ one at a time,
isolating and restoring root script.json + data/* in a strict finally block.
Never uploads, posts, or calls external publish/LLM APIs.
"""

from __future__ import annotations

import argparse
import ctypes
import hashlib
import json
import os
import re
import shutil
import signal
import subprocess
import sys
import time
from datetime import datetime, timedelta, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
PY = ROOT / "pipeline" / ".venv" / "Scripts" / "python.exe"
RUN_EPISODE_PS1 = ROOT / "run_episode.ps1"
SCRIPT_GATE = ROOT / "pipeline" / "gate" / "script_gate.py"
BUILD_SCRIPT = ROOT / "pipeline" / "build_script.py"
CHECK_PROPS = ROOT / "tools" / "check_props.py"
QA_CHECK = ROOT / "tools" / "qa_check.py"
MAKE_PACKET = ROOT / "tools" / "make_publish_packet.py"

DEFAULT_QUEUE_DIR = ROOT / "pipeline" / "gate" / "queue"
DEFAULT_RENDERS_DIR = ROOT / "renders"
DEFAULT_LOCK_FILE = ROOT / "queue.lock"
DEFAULT_BACKUP_DIR = ROOT / "state_backup"
DEFAULT_STATE_FILE = DEFAULT_RENDERS_DIR / "queue_state.json"

IST = timezone(timedelta(hours=5, minutes=30))
DEFAULT_TIMEOUT_SEC = 420  # ~2x headroom over normal ~150-210s CPU render; bounds hung Chrome/ffmpeg
MIN_FREE_GB_DEFAULT = 2.0


def sha256_file(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def is_pid_alive(pid: int) -> bool:
    if pid <= 0:
        return False
    if os.name == "nt":
        PROCESS_QUERY_LIMITED_INFORMATION = 0x1000
        STILL_ACTIVE = 259
        k32 = ctypes.windll.kernel32
        h = k32.OpenProcess(PROCESS_QUERY_LIMITED_INFORMATION, False, pid)
        if not h:
            return False
        try:
            code = ctypes.c_ulong()
            if k32.GetExitCodeProcess(h, ctypes.byref(code)):
                return code.value == STILL_ACTIVE
            return True
        finally:
            k32.CloseHandle(h)
    try:
        os.kill(pid, 0)
        return True
    except OSError:
        return False


def acquire_lock(lock_path: Path) -> None:
    if lock_path.exists():
        old_pid = None
        try:
            info = json.loads(lock_path.read_text(encoding="utf-8"))
            old_pid = int(info.get("pid", 0))
        except Exception:
            old_pid = 0
        if old_pid and is_pid_alive(old_pid):
            raise RuntimeError(f"Another queue runner is active (PID {old_pid}, lock={lock_path}). Exiting cleanly.")
        print(f"Removed stale {lock_path.name} (dead PID {old_pid}).")
        lock_path.unlink(missing_ok=True)

    now_utc = datetime.now(timezone.utc)
    now_ist = now_utc.astimezone(IST)
    lock_payload = {
        "pid": os.getpid(),
        "started_at_utc": now_utc.isoformat(),
        "started_at_ist": now_ist.isoformat(),
    }
    lock_path.write_text(json.dumps(lock_payload, indent=2) + "\n", encoding="utf-8")


def backup_root_state(backup_root: Path, episode: str) -> Path:
    stamp = datetime.now(IST).strftime("%Y%m%d_%H%M%S")
    dest = backup_root / f"{stamp}_{episode}"
    dest.mkdir(parents=True, exist_ok=True)
    root_script = ROOT / "script.json"
    if root_script.exists():
        shutil.copy2(root_script, dest / "script.json")
    data_dir = ROOT / "data"
    if data_dir.exists():
        data_bak = dest / "data"
        data_bak.mkdir(parents=True, exist_ok=True)
        for item in data_dir.iterdir():
            if item.is_file():
                shutil.copy2(item, data_bak / item.name)
    return dest


def restore_root_state(backup_dir: Path) -> None:
    if not backup_dir.exists():
        return
    bak_script = backup_dir / "script.json"
    if bak_script.exists():
        shutil.copy2(bak_script, ROOT / "script.json")
    data_bak = backup_dir / "data"
    if data_bak.exists():
        (ROOT / "data").mkdir(parents=True, exist_ok=True)
        for item in data_bak.iterdir():
            if item.is_file():
                shutil.copy2(item, ROOT / "data" / item.name)


def clean_temp_artifacts(ep: str, renders_dir: Path) -> None:
    tmp_dir = ROOT / "manual_run" / "tmp"
    if tmp_dir.exists():
        for f in tmp_dir.iterdir():
            if f.is_file():
                try:
                    f.unlink()
                except OSError:
                    pass
    sf_dir = ROOT / "review" / "stopframe"
    if sf_dir.exists():
        for f in sf_dir.iterdir():
            if f.is_file() and f.suffix.lower() in (".jpg", ".png"):
                try:
                    f.unlink()
                except OSError:
                    pass
    part = renders_dir / f"{ep}.part.mp4"
    if part.exists():
        try:
            part.unlink()
        except OSError:
            pass


def check_disk_free_gb(path: Path, min_gb: float) -> tuple[bool, float]:
    usage = shutil.disk_usage(path)
    free_gb = usage.free / (1024 ** 3)
    return free_gb >= min_gb, free_gb


def probe_duration_str(mp4_path: Path) -> str:
    if not mp4_path.exists():
        return "-"
    try:
        res = subprocess.run(
            ["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "default=noprint_wrappers=1:nokey=1", str(mp4_path)],
            capture_output=True, text=True, timeout=10,
        )
        if res.returncode == 0 and res.stdout.strip():
            return f"{float(res.stdout.strip()):.2f}s"
    except Exception:
        pass
    return "-"


def looks_like_chrome_crash(out: str) -> bool:
    return bool(re.search(r"(Chrome did not start|boot timeout|boot failed|Target closed|ECONNRESET|DevToolsActivePort)", out, re.I))


def load_queue_state(state_path: Path) -> dict:
    if state_path.exists():
        try:
            d = json.loads(state_path.read_text(encoding="utf-8"))
            if isinstance(d, dict):
                return d
        except Exception:
            pass
    return {"episodes": {}}


def save_queue_state(state_path: Path, state: dict) -> None:
    state_path.parent.mkdir(parents=True, exist_ok=True)
    state_path.write_text(json.dumps(state, indent=2) + "\n", encoding="utf-8")


def write_summary(summary_path: Path, rows: list[dict], counts: dict) -> None:
    summary_path.parent.mkdir(parents=True, exist_ok=True)
    lines = [
        f"# Pocket Rules Queue Summary ({datetime.now(IST).strftime('%Y-%m-%d %H:%M IST')})",
        "",
        "| Episode | Status | Reason | Duration | QA | TTS Engine | Outputs |",
        "|---|---|---|---|---|---|---|",
    ]
    for r in rows:
        outs = ", ".join(r.get("outputs") or []) or "-"
        qa_cell = str(r.get("qa", "-")).replace("|", ";")
        reason_cell = str(r.get("reason", "-")).replace("|", ";")
        lines.append(
            f"| `{r['episode']}` | **{r['status']}** | {reason_cell} | {r.get('duration','-')} | "
            f"{qa_cell} | {r.get('tts','-')} | {outs} |"
        )
    lines.append("")
    lines.append(
        f"{counts['rendered']} rendered, {counts['skipped']} skipped, "
        f"{counts['flagged']} flagged, {counts['failed']} failed"
    )
    summary_path.write_text("\n".join(lines) + "\n", encoding="utf-8")


def main() -> int:
    ap = argparse.ArgumentParser(description="Pocket Rules T19 Batch Queue Runner")
    ap.add_argument("--queue-dir", type=Path, default=DEFAULT_QUEUE_DIR)
    ap.add_argument("--renders-dir", type=Path, default=DEFAULT_RENDERS_DIR)
    ap.add_argument("--state-file", type=Path, default=DEFAULT_STATE_FILE)
    ap.add_argument("--lock-file", type=Path, default=DEFAULT_LOCK_FILE)
    ap.add_argument("--backup-dir", type=Path, default=DEFAULT_BACKUP_DIR)
    ap.add_argument("--tts", choices=("auto", "edge", "kokoro"), default=None)
    ap.add_argument("--timeout-sec", type=int, default=DEFAULT_TIMEOUT_SEC, help=f"Per-episode timeout in seconds (default {DEFAULT_TIMEOUT_SEC}s)")
    ap.add_argument("--min-free-gb", type=float, default=MIN_FREE_GB_DEFAULT)
    ap.add_argument("--continue-on-fail", action="store_true")
    ap.add_argument("--episode-cmd", default=None, help="Optional test override executable/script replacing run_episode.ps1")
    args = ap.parse_args()

    try:
        acquire_lock(args.lock_file)
    except RuntimeError as exc:
        print(str(exc), file=sys.stderr)
        return 1

    active_backup: Path | None = None
    interrupted = False

    def _sig_handler(signum, _frame):
        nonlocal interrupted
        interrupted = True
        if active_backup is not None:
            restore_root_state(active_backup)
        args.lock_file.unlink(missing_ok=True)
        sys.exit(130)

    signal.signal(signal.SIGINT, _sig_handler)
    signal.signal(signal.SIGTERM, _sig_handler)
    if hasattr(signal, "SIGBREAK"):
        signal.signal(signal.SIGBREAK, _sig_handler)

    rows: list[dict] = []
    counts = {"rendered": 0, "skipped": 0, "flagged": 0, "failed": 0}
    state = load_queue_state(args.state_file)
    episodes_state = state.setdefault("episodes", {})

    try:
        qfiles = sorted(args.queue_dir.glob("*.json")) if args.queue_dir.exists() else []
        stop_batch = False
        for qf in qfiles:
            if stop_batch or interrupted:
                break
            name = qf.name
            stem = qf.stem
            if name.endswith(".DRYRUN.json") or name.startswith("test_") or name.startswith("sample_"):
                continue

            try:
                qdata = json.loads(qf.read_text(encoding="utf-8"))
            except Exception as exc:
                counts["skipped"] += 1
                rows.append({"episode": stem, "status": "skipped", "reason": f"invalid JSON ({exc})"})
                continue

            if qdata.get("approved_by_rosh") is not True:
                counts["skipped"] += 1
                rows.append({"episode": stem, "status": "skipped", "reason": "approved_by_rosh not true"})
                continue

            q_hash = sha256_file(qf)
            prev_rec = episodes_state.get(stem) or {}
            out_mp4 = args.renders_dir / f"{stem}.mp4"
            if prev_rec.get("status") == "rendered" and prev_rec.get("script_sha256") == q_hash and out_mp4.exists():
                counts["skipped"] += 1
                rows.append({
                    "episode": stem,
                    "status": "skipped",
                    "reason": "already rendered (unchanged script hash)",
                    "duration": prev_rec.get("duration", "-"),
                    "qa": prev_rec.get("qa", "-"),
                    "tts": prev_rec.get("tts", "-"),
                    "outputs": [str(out_mp4)],
                })
                continue

            ok_disk, free_gb = check_disk_free_gb(ROOT, args.min_free_gb)
            if not ok_disk:
                counts["failed"] += 1
                rows.append({"episode": stem, "status": "failed", "reason": f"low disk space ({free_gb:.2f} GB < {args.min_free_gb:.2f} GB)"})
                if not args.continue_on_fail:
                    stop_batch = True
                continue

            # 1. Script Gate before mutating root state
            g_res = subprocess.run([str(PY), str(SCRIPT_GATE), str(qf)], capture_output=True, text=True, cwd=str(ROOT))
            if g_res.returncode == 2:
                counts["flagged"] += 1
                rows.append({"episode": stem, "status": "flagged", "reason": "script_gate FLAGGED FOR ROSH (exit 2)"})
                print(f"[{stem}] FLAGGED FOR ROSH -> stopping batch for review.")
                stop_batch = True
                continue
            if g_res.returncode != 0:
                first_err = next((l.strip() for l in (g_res.stdout + "\n" + g_res.stderr).splitlines() if l.strip().startswith("-")), "script_gate failed")
                counts["skipped"] += 1
                rows.append({"episode": stem, "status": "skipped", "reason": f"script_gate exit {g_res.returncode}: {first_err}"})
                continue

            # 2. Isolated execution with guaranteed backup restore
            active_backup = backup_root_state(args.backup_dir, stem)
            try:
                b_res = subprocess.run([str(PY), str(BUILD_SCRIPT), str(qf)], capture_output=True, text=True, cwd=str(ROOT))
                if b_res.returncode != 0:
                    counts["failed"] += 1
                    rows.append({"episode": stem, "status": "failed", "reason": f"build_script failed (exit {b_res.returncode})"})
                    if not args.continue_on_fail:
                        stop_batch = True
                    continue

                p_res = subprocess.run([str(PY), str(CHECK_PROPS)], capture_output=True, text=True, cwd=str(ROOT))
                if p_res.returncode != 0:
                    counts["failed"] += 1
                    rows.append({"episode": stem, "status": "failed", "reason": "check_props failed"})
                    if not args.continue_on_fail:
                        stop_batch = True
                    continue

                if args.episode_cmd:
                    ep_cmd = [str(PY), args.episode_cmd, "--name", stem, "--renders-dir", str(args.renders_dir)]
                else:
                    ep_cmd = ["powershell", "-NoProfile", "-ExecutionPolicy", "Bypass", "-File", str(RUN_EPISODE_PS1), "-Name", stem]
                    if args.tts:
                        ep_cmd += ["-Tts", args.tts]

                max_tries = 2
                ep_ok = False
                ep_out = ""
                for attempt in range(1, max_tries + 1):
                    try:
                        r_ep = subprocess.run(ep_cmd, capture_output=True, text=True, cwd=str(ROOT), timeout=args.timeout_sec)
                        ep_out = (r_ep.stdout or "") + "\n" + (r_ep.stderr or "")
                        if r_ep.returncode == 0 and out_mp4.exists():
                            ep_ok = True
                            break
                        if attempt < max_tries and looks_like_chrome_crash(ep_out):
                            print(f"[{stem}] Chrome crash detected on attempt {attempt}; retrying once...")
                            continue
                        break
                    except subprocess.TimeoutExpired:
                        ep_out = f"timeout after {args.timeout_sec}s"
                        break

                if not ep_ok:
                    tail = next((l.strip() for l in reversed(ep_out.splitlines()) if l.strip()), "render/QA failed")
                    counts["failed"] += 1
                    rows.append({"episode": stem, "status": "failed", "reason": tail[:140]})
                    if not args.continue_on_fail:
                        stop_batch = True
                    continue

                # Run T20 Publish Packet generation alongside renders\<stem>.mp4
                pkt_res = subprocess.run(
                    [str(PY), str(MAKE_PACKET), str(out_mp4), "--script", str(ROOT / "script.json")],
                    capture_output=True, text=True, cwd=str(ROOT),
                )
                if pkt_res.returncode != 0:
                    counts["failed"] += 1
                    rows.append({"episode": stem, "status": "failed", "reason": "T20 publish packet failed"})
                    if not args.continue_on_fail:
                        stop_batch = True
                    continue

                qa_line = "QA PASS"
                m_qa = re.search(r"QA PASS[^\r\n]*", ep_out)
                if m_qa:
                    qa_line = m_qa.group(0).strip()
                tts_info = "-"
                tts_file = args.renders_dir / f"{stem}.tts.json"
                if tts_file.exists():
                    try:
                        td = json.loads(tts_file.read_text(encoding="utf-8"))
                        tts_info = f"{td.get('tts_engine','?')} ({td.get('tts_voice','?')})"
                    except Exception:
                        pass
                dur_s = probe_duration_str(out_mp4)
                clean_temp_artifacts(stem, args.renders_dir)

                outs = [
                    str(out_mp4),
                    str(args.renders_dir / f"{stem}.publish.json"),
                    str(args.renders_dir / f"{stem}.publish.txt"),
                    str(args.renders_dir / f"{stem}.frame0.jpg"),
                ]
                episodes_state[stem] = {
                    "status": "rendered",
                    "script_sha256": q_hash,
                    "duration": dur_s,
                    "qa": qa_line,
                    "tts": tts_info,
                    "rendered_at_ist": datetime.now(IST).isoformat(),
                }
                save_queue_state(args.state_file, state)
                counts["rendered"] += 1
                rows.append({"episode": stem, "status": "rendered", "reason": "ok", "duration": dur_s, "qa": qa_line, "tts": tts_info, "outputs": outs})
            finally:
                restore_root_state(active_backup)
                active_backup = None
    finally:
        args.lock_file.unlink(missing_ok=True)

    today = datetime.now(IST).strftime("%Y-%m-%d")
    summary_path = args.renders_dir / f"queue_summary_{today}.md"
    write_summary(summary_path, rows, counts)
    print(f"Summary written -> {summary_path}")
    print(f"{counts['rendered']} rendered, {counts['skipped']} skipped, {counts['flagged']} flagged, {counts['failed']} failed")
    return 1 if counts["failed"] > 0 else 0


if __name__ == "__main__":
    sys.exit(main())
