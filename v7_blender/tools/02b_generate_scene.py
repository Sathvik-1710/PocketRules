#!/usr/bin/env python3
"""02b_generate_scene.py - Automated per-video Blender scene code-gen + static validator + self-healing + Vision QA."""
from __future__ import annotations

import argparse
import base64
import json
import math
import os
import py_compile
import re
import shutil
import subprocess
import sys
import time
import wave
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple

import requests

TOOLS_DIR = Path(__file__).resolve().parent
V7_ROOT = TOOLS_DIR.parent
PR_ROOT = V7_ROOT.parent
SPEC_PATH = V7_ROOT / "core" / "kit_api_spec.md"
PREVIEW_SHEET_TOOL = TOOLS_DIR / "02_preview_sheet.py"
DEFAULT_GEMINI_KEY = PR_ROOT / ".secrets" / "gemini_api_key.txt"
DEFAULT_OPENROUTER_KEY = PR_ROOT / ".secrets" / "openrouter_api_key.txt"
DEFAULT_BLENDER = Path(r"C:\Program Files\Blender Foundation\Blender 5.3\blender.exe")

GEMINI_CODE_MODELS = ("gemini-2.5-pro", "gemini-2.5-flash")
GEMINI_VISION_MODELS = ("gemini-2.5-flash", "gemini-2.5-pro")

BOOTSTRAP_HEADER = """# --- PocketRules auto-injected Blender path bootstrap ---
import sys
import sys as _sys
from pathlib import Path as _Path
_v7_root = _Path(__file__).resolve().parents[2]
for _p in (
    _v7_root,
    _v7_root / "core",
    _Path.home() / "AppData" / "Roaming" / "Python" / f"Python{_sys.version_info.major}{_sys.version_info.minor}" / "site-packages",
):
    if _p.exists() and str(_p) not in _sys.path:
        _sys.path.insert(0, str(_p))
# --- end bootstrap ---
"""

FORBIDDEN_PROPS_LIB = (
    "M_wood", "M_canvas", "M_straw", "tex_mat", "iron_mat", "rope_mat",
    "place_asset", "box", "tube", "lathe", "sweep",
    "crate", "bench", "stool", "chest", "lantern",
)


def _read_key(env_name: str, path: Path) -> str:
    v = os.environ.get(env_name, "").strip()
    if v:
        return v
    if path.exists():
        return path.read_text(encoding="utf-8").strip()
    return ""


def _find_blender() -> str:
    env_b = os.environ.get("BLENDER_EXE", "").strip()
    if env_b and Path(env_b).exists():
        return env_b
    if DEFAULT_BLENDER.exists():
        return str(DEFAULT_BLENDER)
    w = shutil.which("blender")
    if w:
        return w
    raise FileNotFoundError("Blender executable not found. Set BLENDER_EXE.")


def _wav_duration(wav_path: Path) -> float:
    with wave.open(str(wav_path), "rb") as wf:
        return wf.getnframes() / float(wf.getframerate())


def _summarize_words(words_path: Path, max_items: int = 80) -> str:
    if not words_path.exists():
        return "[]"
    raw = json.loads(words_path.read_text(encoding="utf-8"))
    words = raw if isinstance(raw, list) else raw.get("words", [])
    if not words:
        return "[]"
    step = max(1, len(words) // max_items)
    lines = []
    for i in range(0, len(words), step):
        w = words[i]
        t = float(w.get("s", w.get("start", 0.0)))
        txt = str(w.get("w", w.get("word", "")))
        lines.append(f"f{int(round(t * 24)) + 1} ({t:.2f}s): {txt}")
    return "\n".join(lines)


def _call_gemini(prompt: str, api_key: str, models: Tuple[str, ...], image_b64: Optional[str] = None) -> str:
    errs: List[str] = []
    parts: List[Dict[str, Any]] = [{"text": prompt}]
    if image_b64:
        parts.append({"inline_data": {"mime_type": "image/png", "data": image_b64}})
    payload = {
        "contents": [{"role": "user", "parts": parts}],
        "generationConfig": {"temperature": 0.25, "maxOutputTokens": 16384},
    }
    for model in models:
        url = f"https://generativelanguage.googleapis.com/v1beta/models/{model}:generateContent"
        for attempt in range(2):
            try:
                r = requests.post(url, params={"key": api_key}, json=payload, timeout=240)
                if r.status_code in (429, 503):
                    errs.append(f"{model} try{attempt + 1}: HTTP {r.status_code}")
                    time.sleep(4.0)
                    continue
                if r.status_code != 200:
                    errs.append(f"{model}: HTTP {r.status_code} {r.text[:200]}")
                    break
                data = r.json()
                cands = data.get("candidates") or []
                if not cands:
                    errs.append(f"{model}: empty candidates")
                    break
                text_parts = [p.get("text", "") for p in cands[0].get("content", {}).get("parts", [])]
                out = "".join(text_parts).strip()
                if out:
                    print(f"[02b] Used {model} ({len(out)} chars)")
                    return out
            except Exception as exc:
                errs.append(f"{model}: {exc}")
                break
    raise RuntimeError("Gemini call failed: " + " | ".join(errs))


def _call_openrouter(prompt: str, api_key: str, model: str) -> str:
    url = "https://openrouter.ai/api/v1/chat/completions"
    headers = {"Authorization": f"Bearer {api_key}", "Content-Type": "application/json"}
    payload = {
        "model": model,
        "temperature": 0.2,
        "messages": [{"role": "user", "content": prompt}],
    }
    r = requests.post(url, headers=headers, json=payload, timeout=240)
    if r.status_code != 200:
        raise RuntimeError(f"OpenRouter HTTP {r.status_code}: {r.text[:240]}")
    out = r.json()["choices"][0]["message"]["content"].strip()
    print(f"[02b] Used OpenRouter/{model} ({len(out)} chars)")
    return out


def _call_coder(prompt: str, provider: str, model_override: Optional[str]) -> str:
    gkey = _read_key("GEMINI_API_KEY", DEFAULT_GEMINI_KEY)
    okey = _read_key("OPENROUTER_API_KEY", DEFAULT_OPENROUTER_KEY)
    if provider == "openrouter":
        if not okey:
            raise RuntimeError("OpenRouter key missing (.secrets/openrouter_api_key.txt or OPENROUTER_API_KEY)")
        return _call_openrouter(prompt, okey, model_override or "qwen/qwen3-coder:free")
    if not gkey:
        raise RuntimeError("Gemini key missing (.secrets/gemini_api_key.txt or GEMINI_API_KEY)")
    models = (model_override,) if model_override else GEMINI_CODE_MODELS
    return _call_gemini(prompt, gkey, models)


def _extract_python(text: str) -> str:
    m = re.search(r"```(?:python)?\s*\n(.*?)```", text, re.DOTALL | re.IGNORECASE)
    body = (m.group(1) if m else text).strip() + "\n"
    if "# --- PocketRules auto-injected Blender path bootstrap ---" in body:
        return body
    lines = body.splitlines(keepends=True)
    insert_at = 0
    for i, ln in enumerate(lines[:10]):
        if ln.startswith("#!") or ln.strip().startswith("from __future__"):
            insert_at = i + 1
    return "".join(lines[:insert_at]) + BOOTSTRAP_HEADER + "".join(lines[insert_at:])


def _validate_generated_code(code: str) -> List[str]:
    """Fast pre-Blender static audit catching known API/runtime footguns before launching Blender."""
    errs: List[str] = []
    for fn in FORBIDDEN_PROPS_LIB:
        if re.search(rf"\bprops_lib\.{fn}\s*\(", code):
            errs.append(
                f"Forbidden call `props_lib.{fn}(...)` (requires external textures or MB arg). "
                "Use `bpy.ops.mesh.primitive_*` + `props_lib.solid_mat(...)` instead."
            )
    if re.search(r"\b\w+\.root\.(location|rotation_euler|scale)\b", code):
        errs.append("Invalid attribute `.root.location/rotation`: `Toon` has NO `.root` object; pass `root=lambda f: (x, y, z)` to `Toon(...)`.")
    if re.search(r"\.(fcurves|curves)\b", code):
        errs.append("Blender 5.3 removed `Action.fcurves`/`Action.curves`. Do NOT use action fcurves; set `cam_obj.location`/`rotation_euler`/`lens` directly in Python inside the per-frame render loop.")
    if re.search(r"\bpip\b.{0,25}\binstall\b", code, re.IGNORECASE):
        errs.append("Do NOT run `pip install` inside `build_scene.py`; PIL and scipy are already on sys.path.")
    for m in re.finditer(r"\.lens\s*=\s*([0-9]+(?:\.[0-9]+)?)", code):
        if float(m.group(1)) < 30.0:
            errs.append(f"Fish-eye lens `{m.group(0)}` (< 30mm). Use 35mm-55mm only.")
    for req in ("apply_profile(", "paint_faces(", "frame_set(", ".pose("):
        if req not in code:
            errs.append(f"Missing required kit call `{req}`.")
    return errs


def _build_prompt(
    ep_json: Dict[str, Any],
    words_summary: str,
    total_frames: int,
    vo_dur: float,
    fmt: str,
    spec_text: str,
) -> str:
    return f"""You are a senior Blender 5.3 Python technical director building ONE bespoke, story-accurate animated episode script (`build_scene.py`) for Pocket Rules.

STRICT GOAL:
- Output ONLY a complete, self-contained Python script (inside a single ```python ... ``` block) that builds rich, story-specific 3D worlds, exact story-accurate character outfits, bold readable PIL-painted signs/charts/documents with REAL numbers from the script, Rick-style 4-5 frame snap animations, and clean {fmt.upper()} framing.
- ZERO generic recycled rooms. ZERO blank whiteboards. ZERO edge-on cards. ZERO fish-eye lenses (< 35mm). ZERO `action.fcurves` (set camera location/rotation/lens directly in Python per frame).
- For `short` (9:16), keep all character heads strictly inside horizontal [12% .. 76%] so nothing enters the right 16% YouTube Shorts UI rail.

AUDIO & TIMING LOCK:
- Exact audio duration: {vo_dur:.3f}s -> exact `total_frames = {total_frames}` at 24 fps.
- Format: `{fmt}`

KIT API SPEC (follow these exact function signatures):
{spec_text}

EPISODE JSON (story, script, beats, visual brief):
{json.dumps(ep_json, indent=2)[:12000]}

WORD TIMING ANCHORS (sync visual cuts, prop reveals, and charts to these exact frames):
{words_summary}

Write the complete, runnable `build_scene.py` now. `sys`, `PIL`, `scipy`, `v7_blender`, and `v7_blender/core` are already imported/on `sys.path` via an injected header (do NOT run pip inside the script)."""


def _run_blender_preview(blender: str, scene_py: Path, ep_dir: Path, fmt: str, backend: str) -> Tuple[bool, str]:
    cmd = [
        blender, "-b", "--factory-startup", "--python-use-system-env", "--python-exit-code", "1",
        "-P", str(scene_py), "--",
        str(ep_dir), "--format", fmt, "--backend", backend, "--preview",
    ]
    print("[02b] Running Blender preview:", " ".join(cmd))
    p = subprocess.run(cmd, capture_output=True, text=True)
    log = (p.stdout or "") + "\n" + (p.stderr or "")
    return p.returncode == 0, log


def _vision_qa(preview_png: Path, ep_json: Dict[str, Any], fmt: str) -> Tuple[bool, str]:
    gkey = _read_key("GEMINI_API_KEY", DEFAULT_GEMINI_KEY)
    if not gkey or not preview_png.exists():
        return True, "SKIPPED (no key or preview png)"
    b64 = base64.b64encode(preview_png.read_bytes()).decode("ascii")
    title = ep_json.get("title", "")
    prompt = f"""Inspect this {fmt.upper()} animation preview contact sheet for "{title}".
Audit strictly for 5 dealbreakers:
1. Any blank whiteboard, empty chart, or edge-on/unreadable card?
2. Any character face cut off by frame edges or overlapping the right 16% UI rail (for short)?
3. Wrong/generic costume or world that contradicts the story?
4. Floating/colliding props or stray floating limbs?
5. Severe wide-angle/fish-eye room warping?

Reply starting with either `PASS` or `FAIL` on line 1, followed by concise bullet points listing exact frame/panel issues to fix."""
    verdict = _call_gemini(prompt, gkey, GEMINI_VISION_MODELS, image_b64=b64)
    passed = verdict.strip().upper().startswith("PASS")
    return passed, verdict


def main(argv: Optional[List[str]] = None) -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("episode_dir", help="Episode folder with episode.json and audio/vo_master.wav")
    ap.add_argument("--format", default="short", choices=("short", "long"))
    ap.add_argument("--backend", default="local_eevee_fast", choices=("local_eevee_fast", "local_eevee", "cloud_cycles"))
    ap.add_argument("--provider", default="gemini", choices=("gemini", "openrouter"))
    ap.add_argument("--model", default=None, help="Optional explicit model override")
    ap.add_argument("--max-retries", type=int, default=4)
    ap.add_argument("--skip-vision-qa", action="store_true")
    args = ap.parse_args(argv)

    ep_dir = Path(args.episode_dir).resolve()
    ep_json_path = ep_dir / "episode.json"
    wav_path = ep_dir / "audio" / "vo_master.wav"
    words_path = ep_dir / "audio" / "words.json"
    scene_py = ep_dir / "build_scene.py"

    if not ep_json_path.exists():
        raise FileNotFoundError(ep_json_path)
    if not wav_path.exists():
        raise FileNotFoundError(f"Run 02_build_audio.py first: missing {wav_path}")

    ep_json = json.loads(ep_json_path.read_text(encoding="utf-8"))
    vo_dur = _wav_duration(wav_path)
    total_frames = max(24, int(math.ceil(vo_dur * 24.0)))
    words_summary = _summarize_words(words_path)
    spec_text = SPEC_PATH.read_text(encoding="utf-8")
    blender = _find_blender()

    prompt = _build_prompt(ep_json, words_summary, total_frames, vo_dur, args.format, spec_text)
    code = ""
    ok = False
    last_err = ""

    for attempt in range(1, args.max_retries + 1):
        print(f"[02b] Generating build_scene.py (attempt {attempt}/{args.max_retries})...")
        if attempt == 1:
            raw = _call_coder(prompt, args.provider, args.model)
        else:
            fix_prompt = f"""The previous `build_scene.py` failed validation or Blender execution with:
```
{last_err[-3500:]}
```
Fix EVERY issue above and return the COMPLETE corrected Python script in a single ```python ... ``` block.

Previous script:
```python
{code}
```"""
            raw = _call_coder(fix_prompt, args.provider, args.model)

        code = _extract_python(raw)
        scene_py.write_text(code, encoding="utf-8")
        try:
            py_compile.compile(str(scene_py), doraise=True)
        except Exception as exc:
            last_err = f"SyntaxError: {exc}"
            print(f"[02b] {last_err}")
            continue

        lint_errs = _validate_generated_code(code)
        if lint_errs:
            last_err = "Pre-Blender Static Validator FAILED:\n- " + "\n- ".join(lint_errs)
            print(f"[02b] {last_err}")
            continue

        prev_dir = ep_dir / "preview_frames"
        if prev_dir.exists():
            shutil.rmtree(prev_dir)
        prev_dir.mkdir(parents=True, exist_ok=True)

        ok, log = _run_blender_preview(blender, scene_py, ep_dir, args.format, args.backend)
        if ok and any(prev_dir.glob("frame_*.png")):
            print(f"[02b] Preview frames rendered cleanly -> {prev_dir}")
            break
        last_err = log
        print(f"[02b] Blender preview failed (attempt {attempt}). Tail:\n{log[-800:]}")

    if not ok:
        print("[02b] FAILED after max retries.")
        return 1

    subprocess.run(
        [sys.executable, str(PREVIEW_SHEET_TOOL), str(ep_dir), "--format", args.format, "--non-interactive"],
        check=True,
    )
    sheet_png = ep_dir / "preview_sheet.png"

    if not args.skip_vision_qa and sheet_png.exists():
        passed, verdict = _vision_qa(sheet_png, ep_json, args.format)
        (ep_dir / "vision_qa.txt").write_text(verdict, encoding="utf-8")
        print(f"\n=== VISION QA (Pass 1) ===\n{verdict}\n")
        if not passed:
            print("[02b] Vision QA flagged visual defects -> running 1 automatic visual fix...")
            vfix_prompt = f"""Your Blender preview rendered without crashing, but visual QA on `preview_sheet.png` flagged these defects:
{verdict}

Fix EVERY listed visual defect in `build_scene.py` (keep all working imports/audio sync intact and follow kit_api_spec.md) and return the COMPLETE updated Python script in a single ```python ... ``` block.

Current script:
```python
{code}
```"""
            raw2 = _call_coder(vfix_prompt, args.provider, args.model)
            code2 = _extract_python(raw2)
            lint2 = _validate_generated_code(code2)
            if lint2:
                print("[02b] Visual fix failed static validator; restoring previous working build_scene.py.")
                scene_py.write_text(code, encoding="utf-8")
            else:
                scene_py.write_text(code2, encoding="utf-8")
                prev_dir = ep_dir / "preview_frames"
                if prev_dir.exists():
                    shutil.rmtree(prev_dir)
                prev_dir.mkdir(parents=True, exist_ok=True)
                ok2, log2 = _run_blender_preview(blender, scene_py, ep_dir, args.format, args.backend)
                if ok2 and any(prev_dir.glob("frame_*.png")):
                    subprocess.run(
                        [sys.executable, str(PREVIEW_SHEET_TOOL), str(ep_dir), "--format", args.format, "--non-interactive"],
                        check=True,
                    )
                    _, verdict2 = _vision_qa(sheet_png, ep_json, args.format)
                    (ep_dir / "vision_qa.txt").write_text(verdict2, encoding="utf-8")
                    print(f"\n=== VISION QA (Pass 2) ===\n{verdict2}\n")
                else:
                    print(f"[02b] Visual fix broke compile; restoring previous working build_scene.py.\n{log2[-600:]}")
                    scene_py.write_text(code, encoding="utf-8")

    print(f"[02b] DONE -> {scene_py} | {sheet_png}")
    return 0


if __name__ == "__main__":
    sys.exit(main())