#!/usr/bin/env python3
r"""
Pocket Rules - T9 Character & Emotion Verification (`tools/check_characters.py`)
================================================================================
Checks:
  1. data/characters.json schema, pose sprite existence, 440x690 dimensions,
     alpha transparency, spine alignment, and per-pose face_anchor presence.
  2. src/core/emotions.js defines a draw function for every allowed emotion:
     neutral, shock, smug, sweat, rage, grief.
  3. Live Chrome render check across every emotion x pose (6 x 8 = 48 combinations)
     plus right-side placement check:
       - verifies overlay pixels exist inside the projected face rectangle
       - verifies any diff pixels outside the face stay inside 1080x1920 and
         outside the Shorts caption/UI safe zones (bottom 300px, right 120px).
  4. Optional `--step3-sheet` renders the T9 Step 3a proof sheets:
       - review/t9_emotions_sheet.jpg (6 emotions x 3 poses at 1080x1920 w/ safe zones)
       - review/t9_emotions_2x_crops.png (2x face crop per emotion across the 3 poses)

Usage:
  pipeline\.venv\Scripts\python.exe tools\check_characters.py [--step3-sheet]
"""

from __future__ import annotations

import argparse
import base64
import io
import json
import re
import subprocess
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw

ROOT = Path(__file__).resolve().parent.parent
W, H = 1080, 1920
SAFE_BOTTOM_Y = H - 300   # y >= 1620 forbidden
SAFE_RIGHT_X = W - 120    # x >= 960 forbidden
ALLOWED_EMOTIONS = ["neutral", "shock", "smug", "sweat", "rage", "grief"]


NODE_DRIVER = r"""
import { spawn } from 'node:child_process';
import http from 'node:http';
import fs from 'node:fs';
import os from 'node:os';
import path from 'node:path';

const ROOT = process.cwd();
const CHROME = [
  process.env.CHROME,
  'C:/Program Files/Google/Chrome/Application/chrome.exe',
  'C:/Program Files (x86)/Google/Chrome/Application/chrome.exe',
  '/usr/bin/google-chrome',
  '/usr/bin/chromium'
].find((p) => p && fs.existsSync(p));
if (!CHROME) throw new Error('Chrome not found');

const MIME = { '.html': 'text/html', '.js': 'text/javascript', '.json': 'application/json', '.png': 'image/png', '.jpg': 'image/jpeg', '.ttf': 'font/ttf', '.wav': 'audio/wav' };
const sleep = (ms) => new Promise((r) => setTimeout(r, ms));
const req = JSON.parse(fs.readFileSync(0, 'utf8'));

const srv = http.createServer((q, s) => {
  const f = path.join(ROOT, decodeURIComponent(q.url.split('?')[0]).replace(/^\/+/, '') || 'index.html');
  if (!fs.existsSync(f) || fs.statSync(f).isDirectory()) { s.writeHead(404); s.end(); return; }
  s.writeHead(200, { 'Content-Type': MIME[path.extname(f)] || 'application/octet-stream' });
  fs.createReadStream(f).pipe(s);
});
await new Promise((r) => srv.listen(0, '127.0.0.1', r));
const port = srv.address().port;

const prof = fs.mkdtempSync(path.join(os.tmpdir(), 'pr-charchk-'));
const chrome = spawn(CHROME, ['--headless=new', '--remote-debugging-port=0', `--user-data-dir=${prof}`, '--no-first-run', '--no-default-browser-check', '--autoplay-policy=no-user-gesture-required'], { stdio: 'ignore' });
let dbg = null;
for (let i = 0; i < 200 && !dbg; i++) {
  try { dbg = fs.readFileSync(path.join(prof, 'DevToolsActivePort'), 'utf8').split('\n')[0].trim(); } catch { await sleep(100); }
}
if (!dbg) throw new Error('Chrome did not start');
const tabRes = await fetch(`http://127.0.0.1:${dbg}/json/new?${encodeURIComponent(`http://127.0.0.1:${port}/index.html?capture=1`)}`, { method: 'PUT' });
const tab = await tabRes.json();
const ws = new WebSocket(tab.webSocketDebuggerUrl);
await new Promise((r, j) => { ws.onopen = r; ws.onerror = j; });
let id = 0; const pend = new Map();
ws.onmessage = (e) => { const m = JSON.parse(e.data); if (m.id && pend.has(m.id)) { const p = pend.get(m.id); pend.delete(m.id); m.error ? p.rej(m.error) : p.res(m.result); } };
const send = (method, params = {}) => new Promise((res, rej) => { pend.set(++id, { res, rej }); ws.send(JSON.stringify({ id, method, params })); });
const ev = async (expr) => {
  const r = await send('Runtime.evaluate', { expression: expr, returnByValue: true, awaitPromise: true });
  if (r.exceptionDetails) throw new Error(r.exceptionDetails.exception?.description || r.exceptionDetails.text);
  return r.result.value;
};

try {
  await send('Runtime.enable');
  for (let i = 0; ; i++) {
    const st = await ev('window.OP ? (OP.bootError ? "ERR:" + OP.bootError : OP.ready) : false').catch(() => false);
    if (st === true) break;
    if (typeof st === 'string') throw new Error(st);
    if (i > 600) throw new Error('boot timeout');
    await sleep(50);
  }
  const drawerCheck = await ev(`(async () => {
    const k = await import('./src/core/kit.js');
    return { emotions: k.EMOTIONS, drawers: Object.keys(k.EMOTION_DRAWERS).filter((n) => typeof k.EMOTION_DRAWERS[n] === 'function') };
  })()`);
  const images = {};
  for (const c of req.cases) {
    const url = c.dual
      ? await ev(`OP.testDualBillPenny(${JSON.stringify(c)})`)
      : await ev(`OP.testCharacterFrame(${JSON.stringify(c)})`);
    images[c.key] = url.split(',')[1];
  }
  console.log(JSON.stringify({ drawerCheck, images }));
} finally {
  try { ws.close(); } catch {}
  chrome.kill('SIGKILL');
  srv.close();
  setTimeout(() => { try { fs.rmSync(prof, { recursive: true, force: true }); } catch {} }, 250);
}
"""


def check_static_assets() -> tuple[dict, list[str]]:
    errs: list[str] = []
    cfg_path = ROOT / "data" / "characters.json"
    if not cfg_path.exists():
        return {}, [f"Missing {cfg_path}"]
    cfg = json.loads(cfg_path.read_text(encoding="utf-8"))
    bill = (cfg.get("characters") or {}).get("bill")
    if not bill:
        return {}, ["Missing characters.bill entry in data/characters.json"]

    poses = bill.get("poses") or {}
    pose_anchors = bill.get("pose_anchors") or {}
    if not poses:
        errs.append("bill.poses is empty")
    if not bill.get("face_anchor"):
        errs.append("bill.face_anchor missing")

    for pose_id, rel in poses.items():
        fp = ROOT / rel
        if not fp.exists():
            errs.append(f"pose '{pose_id}' missing sprite: {rel}")
            continue
        im = Image.open(fp)
        if im.size != (440, 690):
            errs.append(f"pose '{pose_id}' size {im.size}, expected (440, 690)")
        if im.mode != "RGBA":
            errs.append(f"pose '{pose_id}' mode {im.mode}, expected RGBA transparent")
        else:
            alpha = np.array(im)[..., 3]
            if int(alpha[0, 0]) != 0 or int(alpha[-1, -1]) != 0:
                errs.append(f"pose '{pose_id}' corners not transparent")
        anc = pose_anchors.get(pose_id)
        if not anc or not anc.get("rect"):
            errs.append(f"pose '{pose_id}' missing pose_anchors.{pose_id}")

    # Verify Creddy guest character sprites & schema (T7)
    creddy = (cfg.get("characters") or {}).get("creddy")
    if not creddy:
        errs.append("Missing characters.creddy entry in data/characters.json")
    else:
        cposes = creddy.get("poses") or {}
        for req_p in ("neutral", "glasses_slid", "shock"):
            if req_p not in cposes:
                errs.append(f"creddy missing required pose '{req_p}'")
                continue
            fp = ROOT / cposes[req_p]
            if not fp.exists():
                errs.append(f"creddy pose '{req_p}' missing sprite: {cposes[req_p]}")
                continue
            im = Image.open(fp)
            if im.size != (440, 690):
                errs.append(f"creddy pose '{req_p}' size {im.size}, expected (440, 690)")
            if im.mode != "RGBA":
                errs.append(f"creddy pose '{req_p}' mode {im.mode}, expected RGBA transparent")
            else:
                alpha = np.array(im)[..., 3]
                if int(alpha[0, 0]) != 0 or int(alpha[-1, -1]) != 0:
                    errs.append(f"creddy pose '{req_p}' corners not transparent")
                # Verify spine x=220 centering (card spans ~73..366 around x=220)
                opaque_x = np.where(alpha[100:400, :] > 128)[1]
                if len(opaque_x) == 0 or abs(((opaque_x.min() + opaque_x.max()) / 2.0) - 220.0) > 15.0:
                    errs.append(f"creddy pose '{req_p}' card not centered on spine x=220")

    # Verify Penny partner sprites & schema (T8A)
    penny = (cfg.get("characters") or {}).get("penny")
    if not penny:
        errs.append("Missing characters.penny entry in data/characters.json")
    else:
        pposes = penny.get("poses") or {}
        for req_p in ("neutral", "worried", "question", "arms_cross", "relieved"):
            if req_p not in pposes:
                errs.append(f"penny missing required pose '{req_p}'")
                continue
            fp = ROOT / pposes[req_p]
            if not fp.exists():
                errs.append(f"penny pose '{req_p}' missing sprite: {pposes[req_p]}")
                continue
            im = Image.open(fp)
            if im.size != (440, 690):
                errs.append(f"penny pose '{req_p}' size {im.size}, expected (440, 690)")
            if im.mode != "RGBA":
                errs.append(f"penny pose '{req_p}' mode {im.mode}, expected RGBA transparent")
            else:
                arr = np.array(im)
                alpha = arr[..., 3]
                if int(alpha[0, 0]) != 0 or int(alpha[-1, -1]) != 0:
                    errs.append(f"penny pose '{req_p}' corners not transparent")
                opaque_x = np.where(alpha[100:400, :] > 128)[1]
                if len(opaque_x) == 0 or abs(((opaque_x.min() + opaque_x.max()) / 2.0) - 220.0) > 15.0:
                    errs.append(f"penny pose '{req_p}' coin not centered on spine x=220")
                # Verify #C77D3A copper pixels present (R~199, G~125, B~58)
                copper_px = int(((arr[..., 0] >= 180) & (arr[..., 1] >= 110) & (arr[..., 1] <= 145) & (arr[..., 2] <= 75) & (alpha > 200)).sum())
                if copper_px < 10000:
                    errs.append(f"penny pose '{req_p}' missing expected #C77D3A copper fill (found {copper_px}px)")

    # Verify src/core/emotions.js defines every allowed emotion
    em_path = ROOT / "src" / "core" / "emotions.js"
    if not em_path.exists():
        errs.append("Missing src/core/emotions.js")
    else:
        txt = em_path.read_text(encoding="utf-8")
        for em in ALLOWED_EMOTIONS:
            if not re.search(rf"\b{em}\s*:", txt):
                errs.append(f"src/core/emotions.js missing drawer entry for '{em}'")

    return bill, errs


def project_face_rect(anchor: dict, x: float, y: float, s: float) -> tuple[int, int, int, int]:
    """Map 440x690 face rect to 1080x1920 canvas bounds (unflipped upright pose)."""
    h_canv = 850.0 * s
    u = h_canv / 690.0
    rx, ry, rw, rh = anchor["rect"]
    cx = anchor.get("cx", 220.0)
    x0 = int(x + (rx - cx) * u - 8)
    x1 = int(x + (rx + rw - cx) * u + 8)
    y0 = int(y - h_canv + ry * u - 10)
    y1 = int(y - h_canv + (ry + rh) * u + 10)
    return max(0, x0), max(0, y0), min(W, x1), min(H, y1)


def decode_b64_png(b64: str) -> np.ndarray:
    return np.array(Image.open(io.BytesIO(base64.b64decode(b64))).convert("RGB"))


def invoke_node_render(cases: list[dict]) -> dict:
    script = f"const REQ_DATA = {json.dumps({'cases': cases})};\n" + NODE_DRIVER.replace(
        "const req = JSON.parse(fs.readFileSync(0, 'utf8'));",
        "const req = REQ_DATA;",
    )
    proc = subprocess.run(
        ["node", "--input-type=module", "-"],
        input=script,
        cwd=str(ROOT),
        capture_output=True,
        text=True,
        encoding="utf-8",
    )
    if proc.returncode != 0:
        raise RuntimeError(f"Node render failed (exit {proc.returncode}):\n{proc.stderr}\n{proc.stdout}")
    return json.loads(proc.stdout)


def draw_safe_zone_overlay(im: Image.Image) -> Image.Image:
    out = im.copy().convert("RGBA")
    overlay = Image.new("RGBA", out.size, (0, 0, 0, 0))
    d = ImageDraw.Draw(overlay)
    # Bottom 300px caption/UI zone & right 120px Shorts UI zone
    d.rectangle([0, SAFE_BOTTOM_Y, W - 1, H - 1], fill=(198, 40, 40, 48))
    d.line([(0, SAFE_BOTTOM_Y), (W - 1, SAFE_BOTTOM_Y)], fill=(198, 40, 40, 220), width=4)
    d.rectangle([SAFE_RIGHT_X, 0, W - 1, H - 1], fill=(217, 164, 65, 48))
    d.line([(SAFE_RIGHT_X, 0), (SAFE_RIGHT_X, H - 1)], fill=(217, 164, 65, 220), width=4)
    return Image.alpha_composite(out, overlay).convert("RGB")


def main() -> int:
    ap = argparse.ArgumentParser(description="Verify Pocket Rules character assets, T9 emotions, and T7 Creddy.")
    ap.add_argument("--step3-sheet", action="store_true", help="Generate T9 6x3 contact sheet and 2x face crops.")
    ap.add_argument("--creddy-sheet", action="store_true", help="Generate T7 Creddy 3-pose sheet on graph-paper background.")
    ap.add_argument("--penny-sheet", action="store_true", help="Generate T8A Bill-left & Penny-right sheet w/ spin gag & safe zones.")
    args = ap.parse_args()

    bill, errs = check_static_assets()
    if errs:
        for e in errs:
            print(f"FAIL: {e}", file=sys.stderr)
        return 1

    cfg = json.loads((ROOT / "data" / "characters.json").read_text(encoding="utf-8"))
    creddy = cfg["characters"]["creddy"]
    creddy_poses = list(creddy["poses"].keys())
    penny = cfg["characters"]["penny"]
    penny_poses = list(penny["poses"].keys())
    poses = list(bill["poses"].keys())
    print(f"Static character check PASS: {len(poses)} Bill + {len(creddy_poses)} Creddy + {len(penny_poses)} Penny poses (440x690 RGBA, spine=220, transparent ok).")

    # Test all 6 emotions x 8 poses centered (x=540, s=0.9), plus right-edge placement check at x=790
    cases = []
    for p in poses:
        for em in ALLOWED_EMOTIONS:
            cases.append({
                "key": f"{p}:{em}:c",
                "pose": p,
                "emotion": em,
                "x": 540,
                "y": 1230,
                "s": 0.9,
                "flip": False,
                "frame": 15,
                "shotFrame": 3,
                "seed": 42,
            })
    # Also verify right-side placement (hx=790, flip=True) for all 6 emotions on hip
    for em in ALLOWED_EMOTIONS:
        cases.append({
            "key": f"hip:{em}:r",
            "pose": "hip",
            "emotion": em,
            "x": 790,
            "y": 1230,
            "s": 0.9,
            "flip": True,
            "frame": 15,
            "shotFrame": 3,
            "seed": 42,
        })
    for cp in creddy_poses:
        cases.append({
            "key": f"creddy:{cp}:c",
            "character": "creddy",
            "pose": cp,
            "x": 540,
            "y": 1230,
            "s": 0.9,
            "flip": False,
            "frame": 15,
            "seed": 42,
        })
    for pp in penny_poses:
        cases.append({
            "key": f"dual:{pp}",
            "dual": True,
            "billPose": "hip",
            "pennyPose": pp,
            "billX": 310,
            "pennyX": 760,
            "y": 1230,
            "s": 0.9,
            "frame": 15,
            "seed": 42,
        })
    # Spin gag keyframes across 15 frames (scaleX = cos(angle))
    for sf in (0, 4, 7, 11, 14):
        cases.append({
            "key": f"dual_spin:{sf}",
            "dual": True,
            "billPose": "point_up",
            "pennyPose": "neutral",
            "pennySpinFrame": sf,
            "billX": 310,
            "pennyX": 760,
            "y": 1230,
            "s": 0.9,
            "frame": 15,
            "seed": 42,
        })

    data = invoke_node_render(cases)
    drawers = set(data["drawerCheck"]["drawers"])
    missing_drawers = [em for em in ALLOWED_EMOTIONS if em not in drawers]
    if missing_drawers:
        print(f"FAIL: missing browser draw functions for {missing_drawers}", file=sys.stderr)
        return 1
    print(f"Emotion draw functions verified in browser: {sorted(drawers)}")

    decoded = {k: decode_b64_png(v) for k, v in data["images"].items()}

    # Evaluate every pose x emotion
    fail_cnt = 0
    for p in poses:
        base = decoded[f"{p}:neutral:c"]
        anchor = bill["pose_anchors"][p]
        fx0, fy0, fx1, fy1 = project_face_rect(anchor, 540, 1230, 0.9)
        for em in ALLOWED_EMOTIONS:
            if em == "neutral":
                continue
            cur = decoded[f"{p}:{em}:c"]
            diff = np.abs(cur.astype(int) - base.astype(int)).max(axis=2) > 8
            face_px = int(diff[fy0:fy1, fx0:fx1].sum())
            bottom_ui_px = int(diff[SAFE_BOTTOM_Y:, :].sum())
            right_ui_px = int(diff[:, SAFE_RIGHT_X:].sum())
            total_px = int(diff.sum())
            outside_px = total_px - face_px
            if face_px <= 0 or bottom_ui_px > 0 or right_ui_px > 0:
                print(
                    f"FAIL ({p} x {em}): face_px={face_px}, outside_px={outside_px}, "
                    f"bottom_ui_px={bottom_ui_px}, right_ui_px={right_ui_px}",
                    file=sys.stderr,
                )
                fail_cnt += 1

    # Also verify right-side placement (x=790, flip=True) stays clear of right_px=120 UI strip
    r_base = decoded["hip:neutral:r"]
    for em in ALLOWED_EMOTIONS:
        if em == "neutral":
            continue
        cur = decoded[f"hip:{em}:r"]
        diff = np.abs(cur.astype(int) - r_base.astype(int)).max(axis=2) > 8
        bottom_ui_px = int(diff[SAFE_BOTTOM_Y:, :].sum())
        right_ui_px = int(diff[:, SAFE_RIGHT_X:].sum())
        if bottom_ui_px > 0 or right_ui_px > 0:
            print(f"FAIL right-side (hip x {em} @ x=790): bottom_ui={bottom_ui_px} right_ui={right_ui_px}", file=sys.stderr)
            fail_cnt += 1

    if fail_cnt:
        return 1

    print(f"CHARACTER EMOTION MATRIX PASS: 6 emotions x {len(poses)} poses = {6 * len(poses)} combinations + right-side x=790 + {len(creddy_poses)} Creddy + {len(penny_poses)} Penny poses verified.")

    if args.penny_sheet:
        tw, th = 270, 480
        pad = 8
        cols, rows = 5, 2
        sheet = Image.new("RGB", (cols * tw + (cols + 1) * pad, rows * th + (rows + 1) * pad + 44), (17, 17, 17))
        sd = ImageDraw.Draw(sheet)
        sd.text((pad, 12), "T8A PENNY SPRITES — BILL LEFT + PENNY RIGHT (40% HEIGHT, 5 POSES + 15-FRAME SPIN GAG) + SAFE ZONES", fill=(242, 242, 240))
        for idx, pp in enumerate(penny_poses):
            raw_im = Image.fromarray(decoded[f"dual:{pp}"])
            z_im = draw_safe_zone_overlay(raw_im).resize((tw, th), Image.Resampling.LANCZOS)
            ox = pad + idx * (tw + pad)
            oy = 44 + pad
            sheet.paste(z_im, (ox, oy))
            sd.text((ox + 8, oy + 8), f"pose: {pp}", fill=(17, 17, 17))
        for idx, sf in enumerate((0, 4, 7, 11, 14)):
            raw_im = Image.fromarray(decoded[f"dual_spin:{sf}"])
            z_im = draw_safe_zone_overlay(raw_im).resize((tw, th), Image.Resampling.LANCZOS)
            ox = pad + idx * (tw + pad)
            oy = 44 + pad + th + pad
            sheet.paste(z_im, (ox, oy))
            sd.text((ox + 8, oy + 8), f"spin f={sf}/15", fill=(17, 17, 17))
        out_ps = ROOT / "review" / "t8a_penny_sheet.jpg"
        sheet.save(out_ps, quality=94)
        print(f"Saved T8A Penny contact sheet: {out_ps}")

    if args.creddy_sheet:
        tw, th = 360, 640
        pad = 12
        sheet = Image.new("RGB", (3 * tw + 4 * pad, th + 2 * pad + 42), (17, 17, 17))
        sd = ImageDraw.Draw(sheet)
        sd.text((pad, 10), "T7 CREDDY v1.1 (BLUE PHOTO CARD + CODE FACE) — 3 POSES ON GRAPH PAPER + SHORTS SAFE ZONES", fill=(242, 242, 240))
        for idx, cp in enumerate(creddy_poses):
            raw_im = Image.fromarray(decoded[f"creddy:{cp}:c"])
            z_im = draw_safe_zone_overlay(raw_im).resize((tw, th), Image.Resampling.LANCZOS)
            ox = pad + idx * (tw + pad)
            oy = 42 + pad
            sheet.paste(z_im, (ox, oy))
            sd.text((ox + 10, oy + 10), f"CREDDY: {cp}", fill=(17, 17, 17))
        out_cs = ROOT / "review" / "t7_creddy_sheet.jpg"
        sheet.save(out_cs, quality=94)
        print(f"Saved T7 Creddy 3-pose sheet: {out_cs}")

    if args.step3_sheet:
        sheet_poses = ["hip", "hands_up", "shrug"]
        # 1) 6 emotions x 3 poses at real 1080x1920 framing (scaled 1:4 -> 270x480 tiles) with Shorts UI safe zones marked
        tw, th = 270, 480
        pad = 6
        cols, rows = len(ALLOWED_EMOTIONS), len(sheet_poses)
        grid = Image.new("RGB", (cols * tw + (cols + 1) * pad, rows * th + (rows + 1) * pad + 34), (17, 17, 17))
        gd = ImageDraw.Draw(grid)
        for ci, em in enumerate(ALLOWED_EMOTIONS):
            gd.text((pad + ci * (tw + pad) + 10, 10), em.upper(), fill=(242, 242, 240))
            for ri, p in enumerate(sheet_poses):
                raw_im = Image.fromarray(decoded[f"{p}:{em}:c"])
                z_im = draw_safe_zone_overlay(raw_im).resize((tw, th), Image.Resampling.LANCZOS)
                x = pad + ci * (tw + pad)
                y = 34 + pad + ri * (th + pad)
                grid.paste(z_im, (x, y))
                d_tile = ImageDraw.Draw(grid)
                d_tile.text((x + 8, y + 8), f"{p} / {em}", fill=(17, 17, 17))
        out_sheet = ROOT / "review" / "t9_emotions_sheet.jpg"
        grid.save(out_sheet, quality=92)
        print(f"Saved Step 3a 6x3 contact sheet: {out_sheet}")

        # 2) 2x face crop sheet for all 6 emotions (showing hip face zoomed 2x side-by-side)
        anchor = bill["face_anchor"]
        fx0, fy0, fx1, fy1 = project_face_rect(anchor, 540, 1230, 0.9)
        cw, ch = (fx1 - fx0), (fy1 - fy0)
        zw, zh = cw * 2, ch * 2
        crop_sheet = Image.new("RGB", (cols * (zw + pad) + pad, zh + 44), (242, 242, 240))
        cd = ImageDraw.Draw(crop_sheet)
        for ci, em in enumerate(ALLOWED_EMOTIONS):
            face_im = Image.fromarray(decoded[f"hip:{em}:c"][fy0:fy1, fx0:fx1]).resize((zw, zh), Image.Resampling.NEAREST)
            px = pad + ci * (zw + pad)
            crop_sheet.paste(face_im, (px, 38))
            cd.rectangle([px, 4, px + zw - 1, 34], fill=(17, 17, 17))
            cd.text((px + 10, 12), f"2x: {em}", fill=(242, 242, 240))
        out_crops = ROOT / "review" / "t9_emotions_2x_crops.png"
        crop_sheet.save(out_crops)
        print(f"Saved Step 3a 2x face crops: {out_crops}")

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
