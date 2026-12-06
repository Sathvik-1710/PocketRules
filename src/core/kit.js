// Pocket Rules kit: paper-collage + ink look. Everything is drawn in code except 3 brand images
// (assets/brand/paper_grid.png, stickman.png, logo.png). Missing images fall back to code, so a render never fails.
// All props are drawn at scale 1 around (0,0) and placed with x, y, s (and optional rot / alpha).
import { ctx, W, H, clamp, lerp, seg, eo, eio, eob, rnd, TAU } from './lib.js';
import { EMOTIONS, EMOTION_DRAWERS, DEFAULT_FACE_ANCHOR, drawEmotion, emotionMotion } from './emotions.js';
export { EMOTIONS, EMOTION_DRAWERS };

export const P = {
  paper: '#F2F2F0', grid: '#9AA0A6', ink: '#111111', kraft: '#D9A441', kraftDark: '#B8862F', kraftLight: '#EBC878',
  green: '#2F6B1E', teal: '#2E8B6A', tealLight: '#9ED3BC', red: '#C62828', greenDeep: '#0B4F2F', redDark: '#9E1B1B', redLight: '#E8837F',
  white: '#FFFFFF', pink: '#E9A5A8', bill: '#A8C79A', shadow: 'rgba(16,26,54,0.18)', shadowNavy: 'rgba(16,26,54,0.24)',
};

let _depthState = { cool: 0 };
export function setDepthState(o = {}) {
  _depthState = { cool: Math.max(0, Math.min(1, Number(o.cool) || 0)) };
}
export const FONT = { display: '"Archivo Black", Inter, sans-serif', serif: '"DM Serif Display", Georgia, serif', label: 'Inter, sans-serif' };
// kind: 'display' (Archivo Black: titles, stamps, banners) Â· 'label' (Inter Black: small labels, numbers, timers) Â· 'serif' (DM Serif: hook headline)
const F = (size, kind = 'display') => (kind === 'label' ? `900 ${size}px ${FONT.label}` : kind === 'serif' ? `400 ${size}px ${FONT.serif}` : `400 ${size}px ${FONT.display}`);

// â”€â”€â”€â”€â”€â”€â”€â”€â”€ assets â”€â”€â”€â”€â”€â”€â”€â”€â”€
export const POSES = ['hip', 'shrug', 'point_up', 'hands_up', 'rub_hands_side', 'arms_cross', 'think', 'facepalm'];
export const CREDDY_POSES = ['neutral', 'glasses_slid', 'shock'];
export const PENNY_POSES = ['neutral', 'worried', 'question', 'arms_cross', 'relieved'];
const A = { paper: null, man: null, logo: null, poses: {}, creddyPoses: {}, pennyPoses: {}, characters: null };
export const getCharacter = (id = 'bill') => (A.characters && A.characters.characters && A.characters.characters[id]) || null;
const load = (src) => new Promise((res) => { const im = new Image(); im.onload = () => res(im); im.onerror = () => { console.warn('asset missing: ' + src); res(null); }; im.src = src; });
export async function loadAssets() {
  try {
    const r = await fetch('data/characters.json', { cache: 'no-store' });
    if (r.ok) A.characters = await r.json();
  } catch (e) { /* full fallback to default Bill assets */ }
  const billCfg = getCharacter('bill');
  const poseMap = (billCfg && billCfg.poses) || {};
  const poseImgs = await Promise.all(POSES.map((id) => load(poseMap[id] || `assets/brand/poses/${id}.png`)));
  POSES.forEach((id, i) => { A.poses[id] = poseImgs[i]; });
  const creddyCfg = getCharacter('creddy');
  const creddyMap = (creddyCfg && creddyCfg.poses) || {};
  const creddyImgs = await Promise.all(CREDDY_POSES.map((id) => load(creddyMap[id] || `assets/brand/poses_creddy/${id}.png`)));
  CREDDY_POSES.forEach((id, i) => { A.creddyPoses[id] = creddyImgs[i]; });
  const pennyCfg = getCharacter('penny');
  const pennyMap = (pennyCfg && pennyCfg.poses) || {};
  const pennyImgs = await Promise.all(PENNY_POSES.map((id) => load(pennyMap[id] || `assets/brand/poses_penny/${id}.png`)));
  PENNY_POSES.forEach((id, i) => { A.pennyPoses[id] = pennyImgs[i]; });
  const fallbackMan = (billCfg && billCfg.fallback_sprite) || 'assets/brand/stickman.png';
  [A.paper, A.man, A.logo] = await Promise.all([load('assets/brand/paper_grid.png'), load(fallbackMan), load('assets/brand/logo.png')]);
  try { await Promise.all([document.fonts.load('400 60px "Archivo Black"'), document.fonts.load('400 60px "DM Serif Display"')]); } catch (e) { /* fonts fall back */ }
}

// â”€â”€â”€â”€â”€â”€â”€â”€â”€ helpers â”€â”€â”€â”€â”€â”€â”€â”€â”€
const ink = (w = 8) => { ctx.strokeStyle = P.ink; ctx.lineWidth = w; ctx.lineJoin = 'round'; ctx.lineCap = 'round'; };
const at = (x, y, s = 1, rot = 0, a = 1) => { ctx.save(); ctx.translate(x, y); if (rot) ctx.rotate(rot); if (s !== 1) ctx.scale(s, s); ctx.globalAlpha *= a; };
const end = () => ctx.restore();
const fillStroke = (fill, w = 8) => { ctx.fillStyle = fill; ctx.fill(); ink(w); ctx.stroke(); };
const text = (t, x, y, size, col = P.ink, kind = 'display', align = 'center') => {
  ctx.font = F(size, kind); ctx.textAlign = align; ctx.textBaseline = 'middle'; ctx.fillStyle = col; ctx.fillText(t, x, y);
};
export const textW = (t, size, kind = 'display') => { ctx.font = F(size, kind); return ctx.measureText(t).width; };
export const fmtTime = (sec) => { sec = Math.max(0, Math.floor(sec)); const h = Math.floor(sec / 3600), m = Math.floor(sec / 60) % 60, s = sec % 60; const p = (n) => String(n).padStart(2, '0'); return h ? `${p(h)}:${p(m)}:${p(s)}` : `${p(m)}:${p(s)}`; };

// â”€â”€â”€â”€â”€â”€â”€â”€â”€ background â”€â”€â”€â”€â”€â”€â”€â”€â”€
const MARKS = [[98, 181], [982, 181], [98, 1741], [982, 1741], [98, 961], [982, 961]];
export function paper() {
  ctx.fillStyle = P.paper; ctx.fillRect(-300, -300, W + 600, H + 600);
  if (A.paper) ctx.drawImage(A.paper, -40, -40, W + 80, H + 80);
  else {
    ctx.strokeStyle = P.grid; ctx.globalAlpha = 0.55; ctx.lineWidth = 1.5; ctx.beginPath();
    for (let x = 46; x < W; x += 52) { ctx.moveTo(x, 0); ctx.lineTo(x, H); }
    for (let y = 25; y < H; y += 52) { ctx.moveTo(0, y); ctx.lineTo(W, y); }
    ctx.stroke(); ctx.globalAlpha = 1;
  }
  ctx.strokeStyle = 'rgba(40,40,40,0.55)'; ctx.lineWidth = 3; ctx.lineCap = 'butt'; ctx.beginPath();
  for (const [x, y] of MARKS) { ctx.moveTo(x - 14, y); ctx.lineTo(x + 14, y); ctx.moveTo(x, y - 14); ctx.lineTo(x, y + 14); }
  ctx.stroke();
  // editorial paper-edge vignette
  const vg = ctx.createRadialGradient(W * 0.5, H * 0.48, W * 0.28, W * 0.5, H * 0.5, H * 0.68);
  vg.addColorStop(0, 'rgba(0,0,0,0)');
  vg.addColorStop(1, 'rgba(30,26,20,0.13)');
  ctx.fillStyle = vg; ctx.fillRect(-40, -40, W + 80, H + 80);
}

export function settingBg(setting = 'office', t = 0) {
  // Subtle editorial architectural backdrop (depth 0.25 parallax) so every episode setting looks distinct
  ctx.save();
  ctx.strokeStyle = 'rgba(17,17,17,0.09)';
  ctx.fillStyle = 'rgba(17,17,17,0.045)';
  ctx.lineWidth = 4;
  if (setting === 'supermarket') {
    for (let k = 0; k < 6; k++) { ctx.beginPath(); ctx.roundRect(-80 + k * 210, 80, 190, 90, [0, 0, 28, 28]); ctx.fill(); ctx.stroke(); }
    for (let y = 520; y <= 1120; y += 280) { ctx.beginPath(); ctx.moveTo(-100, y); ctx.lineTo(W + 100, y); ctx.stroke(); }
  } else if (setting === 'bank') {
    for (const x of [110, 260, 820, 970]) { ctx.fillRect(x - 24, 240, 48, 980); ctx.strokeRect(x - 24, 240, 48, 980); }
  } else if (setting === 'casino') {
    ctx.beginPath(); ctx.arc(540, 620, 420, 0, TAU); ctx.stroke();
    ctx.beginPath(); ctx.arc(540, 620, 310, 0, TAU); ctx.setLineDash([20, 18]); ctx.stroke(); ctx.setLineDash([]);
  } else if (setting === 'classroom') {
    ctx.beginPath(); ctx.roundRect(70, 260, 940, 640, 18); ctx.fill(); ctx.stroke();
  } else if (setting === 'phone_screen') {
    ctx.beginPath(); ctx.roundRect(140, 140, 800, 1340, 60); ctx.stroke();
  } else if (setting === 'street_market' || setting === 'desert_caravan') {
    for (let k = 0; k < 4; k++) { ctx.beginPath(); ctx.arc(140 + k * 270, 320, 120, Math.PI, 0); ctx.stroke(); }
  } else if (setting === 'ancient_court') {
    ctx.beginPath(); ctx.arc(540, 460, 360, Math.PI, 0); ctx.stroke();
    ctx.fillRect(180, 460, 44, 720); ctx.fillRect(856, 460, 44, 720);
  } else {
    ctx.beginPath(); ctx.roundRect(110, 220, 860, 720, 16); ctx.stroke();
    ctx.beginPath(); ctx.moveTo(540, 220); ctx.lineTo(540, 940); ctx.moveTo(110, 580); ctx.lineTo(970, 580); ctx.stroke();
  }
  ctx.restore();
}

// â”€â”€â”€â”€â”€â”€â”€â”€â”€ big shapes (one per shot gives the collage look) â”€â”€â”€â”€â”€â”€â”€â”€â”€
export function disc(x, y, r, col = P.teal, o = {}) {
  const { dots = true, dotCol = P.green, a = 1, dir = [-0.7, 0.7], step = 24, dotMax = 0.8 } = o;
  ctx.save(); ctx.globalAlpha *= a; ctx.fillStyle = col; ctx.beginPath(); ctx.arc(x, y, r, 0, TAU); ctx.fill();
  if (dots) {
    ctx.beginPath(); ctx.arc(x, y, r, 0, TAU); ctx.clip(); ctx.fillStyle = dotCol;
    for (let gy = y - r, row = 0; gy < y + r; gy += step * 0.866, row++) for (let gx = x - r + (row % 2) * step / 2; gx < x + r; gx += step) {
      const k = ((gx - x) * dir[0] + (gy - y) * dir[1]) / (r * 1.1) + 0.3, rad = step * 0.5 * clamp(k, 0, 1) * dotMax;
      if (rad > 0.8) { ctx.beginPath(); ctx.arc(gx, gy, rad, 0, TAU); ctx.fill(); }
    }
  }
  ctx.restore();
}
export function arch(x, y, r, o = {}) {
  const cols = o.cols || [P.kraft, P.kraftLight, P.tealLight]; ctx.save(); ctx.globalAlpha *= o.a ?? 1;
  cols.forEach((c, i) => { ctx.fillStyle = c; ctx.beginPath(); ctx.arc(x, y, r * (1 - i * 0.27), Math.PI, 0); ctx.closePath(); ctx.fill(); });
  ctx.restore();
}
export function slab(x, y, w, h = 46, rot = 0, col = P.kraft, a = 1) {
  at(x, y, 1, rot, a); ctx.fillStyle = col; ctx.beginPath(); ctx.moveTo(-w / 2, -h / 2); const n = 16;
  for (let i = 1; i <= n; i++) ctx.lineTo(-w / 2 + w * i / n, -h / 2 + (rnd(i * 2.3) - 0.5) * 9);
  ctx.lineTo(w / 2, h / 2 - 4);
  for (let i = n; i >= 0; i--) ctx.lineTo(-w / 2 + w * i / n, h / 2 + (rnd(i * 7.1 + 3) - 0.5) * 16);
  ctx.closePath(); ctx.fill(); end();
}
export function tape(x, y, w, rot = -0.08, col = P.red, label = '', size = 34, a = 1) {
  at(x, y, 1, rot, a); const h = size * 2.1; ctx.fillStyle = col; ctx.globalAlpha *= 0.94; ctx.beginPath();
  ctx.moveTo(-w / 2, -h / 2); ctx.lineTo(w / 2, -h / 2); ctx.lineTo(w / 2 - 8, -h / 4); ctx.lineTo(w / 2, 0); ctx.lineTo(w / 2 - 8, h / 4); ctx.lineTo(w / 2, h / 2);
  ctx.lineTo(-w / 2, h / 2); ctx.lineTo(-w / 2 + 8, h / 4); ctx.lineTo(-w / 2, 0); ctx.lineTo(-w / 2 + 8, -h / 4); ctx.closePath(); ctx.fill();
  if (label) text(label, 0, 3, size, '#FFFFFF', 'label'); end();
}
export function marker(x, y, w, h, rot = -0.02, col = P.kraft, a = 1) { at(x, y, 1, rot, a); ctx.fillStyle = col; ctx.beginPath(); ctx.roundRect(-w / 2, -h / 2, w, h, 6); ctx.fill(); end(); }

// â”€â”€â”€â”€â”€â”€â”€â”€â”€ marks, stamps, text â”€â”€â”€â”€â”€â”€â”€â”€â”€
export function stamp(label, x, y, o = {}) {
  const { rot = -0.1, col = P.red, size = 96, s = 1, a = 1 } = o;
  at(x, y, s, rot, a); ctx.font = F(size, 'display');
  const w = ctx.measureText(label).width + 80, h = size * 1.4;
  ctx.fillStyle = 'rgba(242,242,240,0.92)'; ctx.beginPath(); ctx.roundRect(-w / 2, -h / 2, w, h, 16); ctx.fill();
  ctx.strokeStyle = col; ctx.lineWidth = 12; ctx.beginPath(); ctx.roundRect(-w / 2, -h / 2, w, h, 16); ctx.stroke();
  ctx.lineWidth = 3; ctx.beginPath(); ctx.roundRect(-w / 2 + 15, -h / 2 + 15, w - 30, h - 30, 8); ctx.stroke();
  text(label, 0, 5, size, col); end();
}
export function redX(x, y, s = 1, a = 1, col = P.red) {
  at(x, y, s, 0, a); ctx.strokeStyle = col; ctx.lineWidth = 34; ctx.lineCap = 'round';
  ctx.beginPath(); ctx.moveTo(-120, -120); ctx.lineTo(120, 118); ctx.moveTo(122, -118); ctx.lineTo(-118, 122); ctx.stroke(); end();
}
export function check(x, y, s = 1, a = 1, col = P.green) {
  at(x, y, s, 0, a); ctx.strokeStyle = col; ctx.lineWidth = 36; ctx.lineCap = 'round'; ctx.lineJoin = 'round';
  ctx.beginPath(); ctx.moveTo(-110, 10); ctx.lineTo(-30, 90); ctx.lineTo(120, -90); ctx.stroke(); end();
}
export function arrow(x, y, len = 200, ang = 0, a = 1, col = P.ink) {
  at(x, y, 1, ang, a); ctx.strokeStyle = col; ctx.lineWidth = 12; ctx.lineCap = 'round'; ctx.lineJoin = 'round';
  ctx.beginPath(); ctx.moveTo(0, 0); ctx.quadraticCurveTo(len * 0.5, -len * 0.25, len, 0); ctx.stroke();
  ctx.beginPath(); ctx.moveTo(len - 42, -32); ctx.lineTo(len + 4, 0); ctx.lineTo(len - 36, 36); ctx.stroke(); end();
}
export function burst(x, y, s = 1, a = 1, col = P.ink) {
  at(x, y, s, 0, a); ctx.strokeStyle = col; ctx.lineWidth = 9; ctx.lineCap = 'round'; ctx.beginPath();
  for (let i = 0; i < 12; i++) { const an = i / 12 * TAU, r0 = 150 + (i % 2) * 20, r1 = r0 + 60 + (i % 3) * 18; ctx.moveTo(Math.cos(an) * r0, Math.sin(an) * r0); ctx.lineTo(Math.cos(an) * r1, Math.sin(an) * r1); }
  ctx.stroke(); end();
}
export function serif(label, x, y, size = 110, o = {}) {
  const { col = P.ink, a = 1, s = 1, bar = null, maxW = 900 } = o;
  ctx.save(); ctx.globalAlpha *= a; ctx.font = F(size, 'serif'); const w = ctx.measureText(label).width, fit = Math.min(1, maxW / w) * s;
  ctx.translate(x, y); ctx.scale(fit, fit); ctx.textAlign = 'center'; ctx.textBaseline = 'middle';
  if (bar) { ctx.fillStyle = bar; ctx.beginPath(); ctx.roundRect(-w / 2 - 12, size * 0.16, w + 24, size * 0.27, 6); ctx.fill(); }
  ctx.fillStyle = col; ctx.fillText(label, 0, 0); ctx.restore();
}
export function pill(label, x, y, size = 42, bg = P.ink, fg = '#FFFFFF', o = {}) {
  at(x, y, o.s ?? 1, o.rot ?? 0, o.a ?? 1); ctx.font = F(size, 'label'); const w = ctx.measureText(label).width + size * 1.4, h = size * 1.8;
  ctx.fillStyle = bg; ctx.beginPath(); ctx.roundRect(-w / 2, -h / 2, w, h, h / 2); ctx.fill(); text(label, 0, 3, size, fg, 'label'); end();
}

// â”€â”€â”€â”€â”€â”€â”€â”€â”€ the hero (the user's own stickman art; code fallback so renders never fail) â”€â”€â”€â”€â”€â”€â”€â”€â”€
const MAN_H = 850, SP = { w: 267, h: 635, cx: 80.5, headW: 162, headH: 239, hand: [258, 296], face: [80.5, 120] };
export function man(o = {}) {
  const { x = 540, y = 1230, s = 1, flip = false, pose = 'hip', rot = 0, bob = 0, t = 0, shake = 0, a = 1, sway = 0.018 } = o;
  const h = MAN_H * s, u = h / SP.h, w = SP.w * u, hw = SP.headW * u, hh = SP.headH * u;
  const seed = o.seed ?? 0;
  const fnum = o.frame !== undefined ? o.frame : Math.round(t * 30);
  const ft = fnum / 30;
  const phase = ((seed % 997) * 0.61803398875) * TAU;
  const breath = 1 + 0.01 * Math.sin((ft * TAU) / 2.5 + phase);
  const shoulderBob = Math.sin((ft * TAU) / 1.25 + phase * 1.3) * 2.5;
  const cool = o.cool ?? _depthState.cool;
  const emotion = o.emotion || 'neutral';
  const shotFrame = o.shotFrame !== undefined ? o.shotFrame : null;
  const emMot = emotionMotion(emotion, fnum, seed, shotFrame);
  const tellP = Math.max(0, Math.min(1, Number(o.tellProgress) || 0));
  const tellFlick = tellP > 0 ? Math.sin(tellP * Math.PI * 3) : 0;
  const jx = (rnd(Math.floor(t * 8) * 3.1) - 0.5) * 2.2, jy = (rnd(Math.floor(t * 8) * 5.7) - 0.5) * 2.2;   // hand-drawn "boil"
  ctx.save(); ctx.globalAlpha *= a; ctx.translate(x + jx + shake + emMot.dx, y + bob + jy + emMot.dy - (tellP > 0 ? 5 * Math.sin(tellP * Math.PI) : 0));
  const shScale = Math.max(0.4, s);
  ctx.fillStyle = `rgba(14, 24, 56, ${(0.15 + cool * 0.08).toFixed(3)})`;
  ctx.beginPath(); ctx.ellipse(0, 9, hw * 0.68, 22 * shScale, 0, 0, TAU); ctx.fill();
  ctx.fillStyle = `rgba(14, 24, 56, ${(0.28 + cool * 0.12).toFixed(3)})`;
  ctx.beginPath(); ctx.ellipse(0, 8, hw * 0.48, 13 * shScale, 0, 0, TAU); ctx.fill();
  ctx.translate(0, shoulderBob * 0.45);
  ctx.rotate(rot + Math.sin(ft * 2.2 + phase * 0.25) * sway + emMot.rot + tellFlick * 0.025);
  ctx.scale((1 + (breath - 1) * 0.45) * emMot.scale, breath * emMot.scale);
  if (flip) ctx.scale(-1, 1);
  ctx.shadowColor = `rgba(14, 24, 56, ${(0.26 + cool * 0.16).toFixed(3)})`;
  ctx.shadowBlur = 22 + cool * 6;
  ctx.shadowOffsetX = 8 + cool * 3;
  ctx.shadowOffsetY = 14 + cool * 4;

  const isHarveyPose = false; // Phase 0 lock: original Bill only (Harvey-Bill lives on branch harvey-experiment)
  const poseImg = !isHarveyPose && A.poses && (A.poses[pose] || A.poses.hip);
  let spriteW = w;
  if (poseImg) {
    // All 8 sprites are 440x690 centered identically on spine (x=220, feet at bottom)
    const pw = h * (poseImg.width / poseImg.height);
    spriteW = pw;
    ctx.drawImage(poseImg, -pw / 2, -h, pw, h);
  } else if (!isHarveyPose && A.man && pose === 'hip') {
    ctx.drawImage(A.man, -SP.cx * u, -h, w, h);
  } else if (isHarveyPose) {
    // Tailored Harvey Specter Bill: dark ink suit jacket, sharp shoulders, white shirt V, lapels, pocket square, tie
    const neckY = -h + 236 * u, hipY = -h + 412 * u, footY = -8 * u;
    const stride = pose === 'walk_off' ? Math.sin(t * 7) * 26 * u : 0;
    const leanShift = pose === 'lean_in' ? 22 * u : 0;

    // Suit trousers (clean tapered charcoal ink legs + dress shoes)
    ink(16 * u);
    ctx.strokeStyle = '#181E2B';
    ctx.beginPath();
    ctx.moveTo(-22 * u, hipY - 12 * u); ctx.lineTo(-42 * u - stride * 0.4, footY - 8 * u);
    ctx.moveTo(22 * u, hipY - 12 * u); ctx.lineTo(38 * u + stride * 0.4, footY - 8 * u);
    ctx.stroke();
    for (const [fx, ang] of [[-48 * u - stride * 0.4, -0.08], [48 * u + stride * 0.4, 0.14]]) {
      ctx.save(); ctx.translate(fx, footY); ctx.rotate(ang);
      ctx.beginPath(); ctx.ellipse(0, 0, 22 * u, 8 * u, 0, 0, TAU);
      fillStroke('#111111', 3.5 * u); ctx.restore();
    }

    // Tailored suit jacket torso (broad shoulders tapering into sharp waist)
    ctx.save();
    ctx.translate(leanShift, 0);
    const sy = neckY + 12 * u;
    ctx.beginPath();
    ctx.moveTo(-88 * u, sy + 14 * u);
    ctx.quadraticCurveTo(-92 * u, sy - 6 * u, -42 * u, neckY);
    ctx.lineTo(42 * u, neckY);
    ctx.quadraticCurveTo(92 * u, sy - 6 * u, 88 * u, sy + 14 * u);
    ctx.lineTo(66 * u, hipY + 18 * u);
    ctx.lineTo(-66 * u, hipY + 18 * u);
    ctx.closePath();
    fillStroke('#1B2230', 5.2 * u);

    // Crisp white dress-shirt V
    ctx.beginPath();
    ctx.moveTo(-34 * u, neckY - 2 * u);
    ctx.lineTo(34 * u, neckY - 2 * u);
    ctx.lineTo(0, neckY + 118 * u);
    ctx.closePath();
    fillStroke('#FFFFFF', 3.6 * u);

    // Sharp notched lapels
    ctx.fillStyle = '#111622';
    ctx.beginPath();
    ctx.moveTo(-36 * u, neckY); ctx.lineTo(-56 * u, neckY + 42 * u); ctx.lineTo(-42 * u, neckY + 54 * u); ctx.lineTo(-54 * u, neckY + 68 * u); ctx.lineTo(0, neckY + 122 * u); ctx.closePath(); ctx.fill();
    ctx.beginPath();
    ctx.moveTo(36 * u, neckY); ctx.lineTo(56 * u, neckY + 42 * u); ctx.lineTo(42 * u, neckY + 54 * u); ctx.lineTo(54 * u, neckY + 68 * u); ctx.lineTo(0, neckY + 122 * u); ctx.closePath(); ctx.fill();

    // Crisp white folded pocket square
    ctx.beginPath();
    ctx.moveTo(28 * u, sy + 64 * u); ctx.lineTo(52 * u, sy + 60 * u); ctx.lineTo(50 * u, sy + 72 * u); ctx.lineTo(26 * u, sy + 74 * u); ctx.closePath();
    fillStroke('#F2F2F0', 2.8 * u);

    // Silk power tie
    const tieSw = pose === 'tie_tug' ? Math.sin(Math.min(1, Math.max(0, (o.shotFrame || 0) / 14)) * Math.PI) * 8 * u : 0;
    ctx.beginPath();
    ctx.moveTo(-11 * u, neckY + 4 * u); ctx.lineTo(11 * u, neckY + 4 * u);
    ctx.lineTo(6 * u, neckY + 22 * u); ctx.lineTo(14 * u + tieSw, hipY - 24 * u);
    ctx.lineTo(tieSw, hipY - 2 * u); ctx.lineTo(-14 * u + tieSw, hipY - 24 * u); ctx.lineTo(-6 * u, neckY + 22 * u);
    ctx.closePath();
    fillStroke('#0B0E14', 2.6 * u);

    // Arms & tailored sleeves with white cuff & hand
    const sleeve = (pts, handAng = 0) => {
      ctx.lineCap = 'round'; ctx.lineJoin = 'round';
      ctx.strokeStyle = '#1B2230'; ctx.lineWidth = 26 * u;
      ctx.beginPath(); ctx.moveTo(pts[0][0], pts[0][1]);
      for (let k = 1; k < pts.length; k++) ctx.lineTo(pts[k][0], pts[k][1]);
      ctx.stroke();
      ctx.strokeStyle = P.ink; ctx.lineWidth = 4.5 * u; ctx.stroke();
      const [hx, hy] = pts[pts.length - 1];
      const [px, py] = pts[pts.length - 2];
      const aC = Math.atan2(hy - py, hx - px);
      ctx.save(); ctx.translate(hx, hy); ctx.rotate(aC);
      ctx.fillStyle = '#FFFFFF'; ctx.fillRect(-10 * u, -10 * u, 12 * u, 20 * u);
      ctx.strokeStyle = P.ink; ctx.lineWidth = 3 * u; ctx.strokeRect(-10 * u, -10 * u, 12 * u, 20 * u);
      ctx.beginPath(); ctx.ellipse(11 * u, 0, 14 * u, 8.5 * u, handAng, 0, TAU);
      fillStroke('#F8F8F6', 3.6 * u); ctx.restore();
    };
    if (pose === 'arms_crossed') {
      sleeve([[-82 * u, sy + 18 * u], [-94 * u, sy + 94 * u], [32 * u, sy + 102 * u]], 0.1);
      sleeve([[82 * u, sy + 18 * u], [94 * u, sy + 88 * u], [-30 * u, sy + 96 * u]], -0.1);
    } else if (pose === 'tie_tug') {
      const lift = Math.sin(Math.min(1, Math.max(0, (o.shotFrame || 0) / 18)) * Math.PI) * 14 * u;
      sleeve([[-82 * u, sy + 18 * u], [-92 * u, sy + 96 * u], [-62 * u, hipY + 8 * u]], 0.2);
      sleeve([[82 * u, sy + 18 * u], [88 * u, sy + 64 * u], [18 * u, sy + 32 * u - lift]], -0.4);
    } else if (pose === 'lean_in') {
      sleeve([[-82 * u, sy + 18 * u], [-98 * u, sy + 86 * u], [-28 * u, sy + 116 * u]], 0.1);
      sleeve([[82 * u, sy + 18 * u], [108 * u, sy + 76 * u], [36 * u, sy + 114 * u]], -0.1);
    } else if (pose === 'shoulder_shrug') {
      const sh = Math.sin(t * 3.5) * 4 * u;
      sleeve([[-84 * u, sy + 12 * u], [-110 * u, sy + 74 * u], [-134 * u, sy + 44 * u + sh]], -0.35);
      sleeve([[84 * u, sy + 12 * u], [110 * u, sy + 74 * u], [134 * u, sy + 44 * u - sh]], 0.35);
    } else if (pose === 'walk_off') {
      sleeve([[-80 * u, sy + 18 * u], [-86 * u, sy + 92 * u], [-66 * u - stride * 0.5, hipY + 6 * u]], 0.15);
      sleeve([[80 * u, sy + 18 * u], [88 * u, sy + 88 * u], [66 * u + stride * 0.5, hipY + 4 * u]], -0.15);
    } else {
      sleeve([[-82 * u, sy + 18 * u], [-94 * u, sy + 88 * u], [-58 * u, hipY - 10 * u]], 0.2);
      sleeve([[82 * u, sy + 18 * u], [94 * u, sy + 96 * u], [64 * u, hipY + 12 * u]], -0.15);
    }

    // Engraved $100 head on tailored collar: crop from hip.png [115..325, 0..258] so eye/mouth landmarks align 1:1
    const hu = h / 690;
    const headBase = A.poses && A.poses.hip;
    if (headBase) {
      const pw = h * (headBase.width / headBase.height);
      spriteW = pw;
      ctx.drawImage(headBase, 115, 0, 210, 258, -pw / 2 + 115 * (pw / 440), -h, 210 * (pw / 440), 258 * hu);
    } else if (A.man) {
      ctx.drawImage(A.man, 0, 0, SP.headW, SP.headH, -hw / 2, -h, hw, hh);
    } else {
      ctx.fillStyle = P.bill; ctx.fillRect(-hw / 2, -h, hw, hh);
    }
    if (emotion && emotion !== 'neutral') {
      const billCfg = getCharacter('bill');
      const anchor = (billCfg && billCfg.face_anchor) || DEFAULT_FACE_ANCHOR;
      drawEmotion(ctx, emotion, anchor, fnum, seed, { w: spriteW, h, shotFrame, snap: !!o.snapEmotion });
    }
    ctx.restore();
  } else {
    // All code-drawn poses share the exact same (0,0) spine axis, proportions, and stroke weight as stickman.png
    const neckY = -h + 242 * u, hipY = -h + 378 * u, footY = -8 * u;
    const wave = Math.sin(t * 5.5) * 8 * u;

    // Legs & feet (matching stickman.png proportions)
    ink(4.8 * u);
    ctx.beginPath();
    ctx.moveTo(0, hipY); ctx.lineTo(-42 * u, footY);
    ctx.moveTo(0, hipY); ctx.lineTo(38 * u, footY);
    ctx.stroke();
    for (const [fx, ang] of [[-52 * u, -0.15], [48 * u, 0.22]]) {
      ctx.save(); ctx.translate(fx, footY + 1 * u); ctx.rotate(ang);
      ctx.beginPath(); ctx.ellipse(0, 0, 15 * u, 5.5 * u, 0, 0, TAU);
      fillStroke('#FFFFFF', 4.2 * u); ctx.restore();
    }

    // Black tie (acts as upper torso silhouette, matching stickman.png)
    ctx.fillStyle = P.ink;
    ctx.beginPath();
    ctx.moveTo(-11 * u, neckY); ctx.lineTo(11 * u, neckY);
    ctx.lineTo(4 * u, neckY + 14 * u); ctx.lineTo(16 * u, hipY - 22 * u);
    ctx.lineTo(0, hipY - 4 * u); ctx.lineTo(-16 * u, hipY - 22 * u);
    ctx.lineTo(-4 * u, neckY + 14 * u); ctx.closePath(); ctx.fill();

    const hand = (hx, hy, ang = 0) => {
      ctx.save(); ctx.translate(hx, hy); ctx.rotate(ang);
      ctx.beginPath(); ctx.ellipse(0, 0, 14 * u, 6.2 * u, 0, 0, TAU);
      fillStroke('#FFFFFF', 4.2 * u); ctx.restore();
    };
    const sy = neckY + 10 * u;
    ink(4.8 * u);
    if (pose === 'shrug') {
      ctx.beginPath();
      ctx.moveTo(-6 * u, sy); ctx.lineTo(-56 * u, sy + 52 * u); ctx.lineTo(-96 * u, sy + 10 * u + wave);
      ctx.moveTo(6 * u, sy); ctx.lineTo(56 * u, sy + 52 * u); ctx.lineTo(96 * u, sy + 10 * u + wave);
      ctx.stroke();
      hand(-104 * u, sy + 4 * u + wave, -0.4); hand(104 * u, sy + 4 * u + wave, 0.4);
    } else if (pose === 'point_up') {
      ctx.beginPath();
      ctx.moveTo(-6 * u, sy); ctx.lineTo(-48 * u, sy + 56 * u); ctx.lineTo(-12 * u, hipY - 12 * u);
      ctx.moveTo(6 * u, sy); ctx.lineTo(74 * u, sy + 12 * u); ctx.lineTo(92 * u, sy - 64 * u + wave * 0.5);
      ctx.stroke();
      hand(-8 * u, hipY - 8 * u, 0.3);
      ink(4.5 * u); ctx.beginPath(); ctx.moveTo(92 * u, sy - 64 * u + wave * 0.5); ctx.lineTo(92 * u, sy - 94 * u + wave * 0.5); ctx.stroke();
      hand(92 * u, sy - 64 * u + wave * 0.5, 1.57);
    } else if (pose === 'hands_up') {
      const hwv = Math.sin(t * 7) * 9 * u;
      ctx.beginPath();
      ctx.moveTo(-6 * u, sy); ctx.lineTo(-70 * u, sy + 20 * u); ctx.lineTo(-94 * u, sy - 68 * u + hwv);
      ctx.moveTo(6 * u, sy); ctx.lineTo(70 * u, sy + 20 * u); ctx.lineTo(94 * u, sy - 68 * u - hwv);
      ctx.stroke();
      hand(-96 * u, sy - 74 * u + hwv, 1.25); hand(96 * u, sy - 74 * u - hwv, -1.25);
    } else if (pose === 'rub_hands_side') {
      const rx = Math.sin(t * 10) * 7 * u;
      ctx.beginPath();
      ctx.moveTo(-6 * u, sy); ctx.lineTo(-46 * u, sy + 64 * u); ctx.lineTo(52 * u + rx, sy + 80 * u);
      ctx.moveTo(6 * u, sy); ctx.lineTo(62 * u, sy + 46 * u); ctx.lineTo(62 * u - rx, sy + 80 * u);
      ctx.stroke();
      hand(60 * u + rx * 0.4, sy + 82 * u, 0.1);
    } else if (pose === 'arms_cross') {
      ctx.beginPath();
      ctx.moveTo(-6 * u, sy); ctx.lineTo(-50 * u, sy + 54 * u); ctx.lineTo(36 * u, sy + 62 * u);
      ctx.moveTo(6 * u, sy); ctx.lineTo(50 * u, sy + 54 * u); ctx.lineTo(-36 * u, sy + 62 * u);
      ctx.stroke();
      hand(40 * u, sy + 62 * u, 0.15); hand(-40 * u, sy + 62 * u, -0.15);
    } else {
      ctx.beginPath();
      ctx.moveTo(-6 * u, sy); ctx.lineTo(-48 * u, sy + 56 * u); ctx.lineTo(-12 * u, hipY - 12 * u);
      ctx.moveTo(6 * u, sy); ctx.lineTo(56 * u, sy + 48 * u); ctx.lineTo(116 * u, sy + 24 * u + wave);
      ctx.stroke();
      hand(-8 * u, hipY - 8 * u, 0.3); hand(126 * u, sy + 22 * u + wave, -0.15);
    }

    // Head: crop ONLY the 162x239 $100 bill and center it cleanly over x=0 neck
    if (A.man) {
      ctx.drawImage(A.man, 0, 0, SP.headW, SP.headH, -hw / 2, -h, hw, hh);
    } else {
      ctx.fillStyle = P.bill; ctx.fillRect(-hw / 2, -h, hw, hh);
    }
  }
  if (!isHarveyPose && emotion && emotion !== 'neutral') {
    const billCfg = getCharacter('bill');
    const anchor = (billCfg && ((billCfg.pose_anchors && billCfg.pose_anchors[pose]) || billCfg.face_anchor)) || DEFAULT_FACE_ANCHOR;
    drawEmotion(ctx, emotion, anchor, fnum, seed, { w: spriteW, h, shotFrame, snap: !!o.snapEmotion });
  }
  if (tellP > 0) {
    // T6 tie-straighten quirk: cartoon hand tug + crisp comic ticks over Bill's tie knot (y=-0.56*h)
    const tieY = -h * 0.55 + tellFlick * 8 * u;
    ctx.save();
    ctx.shadowColor = 'transparent';
    ink(5.2 * u);
    ctx.beginPath();
    ctx.moveTo(46 * u, -h * 0.60);
    ctx.lineTo(28 * u, tieY + 6 * u);
    ctx.lineTo(6 * u, tieY);
    ctx.stroke();
    ctx.beginPath();
    ctx.ellipse(4 * u, tieY, 13 * u, 7.5 * u, -0.25 + tellFlick * 0.2, 0, TAU);
    fillStroke('#FFFFFF', 4.2 * u);
    ink(3.8 * u);
    for (const sx of [-1, 1]) {
      ctx.beginPath();
      ctx.moveTo(sx * 24 * u, tieY - 10 * u);
      ctx.lineTo(sx * 36 * u, tieY - 16 * u);
      ctx.moveTo(sx * 26 * u, tieY + 12 * u);
      ctx.lineTo(sx * 38 * u, tieY + 16 * u);
      ctx.stroke();
    }
    ctx.restore();
  }
  ctx.restore();
  if (tellP > 0.05) {
    // Upright "Trust me" speech callout cleanly ABOVE Bill's head (never covers face or mirrors on flip)
    const dir = flip ? -1 : 1;
    const headTop = y - h;
    const label = o.tellLabel || 'Trust me';
    ctx.save();
    ctx.globalAlpha *= a * Math.min(1, tellP * 2.2);
    ctx.font = F(30, 'display');
    const bw = Math.max(176, ctx.measureText(label).width + 48);
    const bh = 56;
    const bx = Math.max(bw / 2 + 40, Math.min(W - bw / 2 - 40, x + dir * 28));
    const by = Math.max(220, headTop - 52);
    ctx.shadowColor = 'rgba(14, 24, 56, 0.24)';
    ctx.shadowBlur = 14;
    ctx.shadowOffsetX = 4;
    ctx.shadowOffsetY = 6;
    ctx.beginPath();
    ctx.roundRect(bx - bw / 2, by - bh / 2, bw, bh, 18);
    fillStroke(P.white, 5);
    ctx.shadowColor = 'transparent';
    ctx.beginPath();
    ctx.moveTo(bx - dir * 16, by + bh / 2 - 2);
    ctx.lineTo(x + dir * 6, headTop + 6);
    ctx.lineTo(bx + dir * 12, by + bh / 2 - 2);
    ctx.closePath();
    ctx.fillStyle = P.white; ctx.fill();
    ink(4.5); ctx.stroke();
    text(label, bx, by + 2, 28, P.ink, 'display');
    ctx.restore();
  }
}
export const manHand = (o = {}) => { const { x = 540, y = 1230, s = 1, flip = false } = o, k = MAN_H * s / SP.h, dx = (SP.hand[0] - SP.w / 2) * k * (flip ? -1 : 1); return [x + dx, y - (SP.h - SP.hand[1]) * k]; };
export const manHead = (o = {}) => { const { x = 540, y = 1230, s = 1, flip = false } = o, k = MAN_H * s / SP.h, dx = (SP.face[0] - SP.w / 2) * k * (flip ? -1 : 1); return [x + dx, y - (SP.h - SP.face[1]) * k]; };

export function creddy(o = {}) {
  const { x = 540, y = 1230, s = 1, flip = false, pose = 'neutral', rot = 0, bob = 0, t = 0, shake = 0, a = 1, sway = 0.018 } = o;
  const h = MAN_H * s, u = h / 690, cw = 294 * u, cool = o.cool ?? _depthState.cool;
  const seed = o.seed ?? 0;
  const fnum = o.frame !== undefined ? o.frame : Math.round(t * 30);
  const ft = fnum / 30;
  const phase = ((seed % 997) * 0.61803398875) * TAU;
  const breath = 1 + 0.01 * Math.sin((ft * TAU) / 2.5 + phase);
  const shoulderBob = Math.sin((ft * TAU) / 1.25 + phase * 1.3) * 2.5;
  const jx = (rnd(Math.floor(t * 8) * 3.1) - 0.5) * 2.2, jy = (rnd(Math.floor(t * 8) * 5.7) - 0.5) * 2.2;
  ctx.save(); ctx.globalAlpha *= a; ctx.translate(x + jx + shake, y + bob + jy);
  const shScale = Math.max(0.4, s);
  ctx.fillStyle = `rgba(14, 24, 56, ${(0.15 + cool * 0.08).toFixed(3)})`;
  ctx.beginPath(); ctx.ellipse(0, 9, cw * 0.42, 22 * shScale, 0, 0, TAU); ctx.fill();
  ctx.fillStyle = `rgba(14, 24, 56, ${(0.28 + cool * 0.12).toFixed(3)})`;
  ctx.beginPath(); ctx.ellipse(0, 8, cw * 0.30, 13 * shScale, 0, 0, TAU); ctx.fill();
  ctx.translate(0, shoulderBob * 0.45);
  ctx.rotate(rot + Math.sin(ft * 2.2 + phase * 0.25) * sway);
  ctx.scale(1 + (breath - 1) * 0.45, breath);
  if (flip) ctx.scale(-1, 1);
  ctx.shadowColor = `rgba(14, 24, 56, ${(0.26 + cool * 0.16).toFixed(3)})`;
  ctx.shadowBlur = 22 + cool * 6;
  ctx.shadowOffsetX = 8 + cool * 3;
  ctx.shadowOffsetY = 14 + cool * 4;
  const img = A.creddyPoses && (A.creddyPoses[pose] || A.creddyPoses.neutral);
  if (img) {
    const pw = h * (img.width / img.height);
    ctx.drawImage(img, -pw / 2, -h, pw, h);
  } else {
    // Fallback code-drawn card body matching 440x690 Creddy proportions
    ctx.beginPath(); ctx.roundRect(-147 * u, -h + 14 * u, 294 * u, 470 * u, 14 * u);
    fillStroke('#3366BB', 6 * u);
    ink(5 * u);
    ctx.beginPath(); ctx.moveTo(-38 * u, -h + 482 * u); ctx.lineTo(-44 * u, -12 * u);
    ctx.moveTo(38 * u, -h + 482 * u); ctx.lineTo(44 * u, -12 * u); ctx.stroke();
  }
  ctx.restore();
}

export function penny(o = {}) {
  const { x = 540, y = 1230, s = 1, flip = false, pose = 'neutral', rot = 0, bob = 0, t = 0, shake = 0, a = 1, sway = 0.018 } = o;
  // T8A: small copper coin about 40% of Bill's height (850 * 0.4 = 340)
  const pennyH = ((getCharacter('penny') && getCharacter('penny').height_px) || 340) * s;
  const u = pennyH / 690, rCoin = 176 * u;
  const cool = o.cool ?? _depthState.cool;
  const seed = o.seed ?? 0;
  const fnum = o.frame !== undefined ? o.frame : Math.round(t * 30);
  const ft = fnum / 30;
  const phase = ((seed % 997) * 0.61803398875) * TAU;
  const breath = 1 + 0.01 * Math.sin((ft * TAU) / 2.5 + phase * 1.1);
  const shoulderBob = Math.sin((ft * TAU) / 1.25 + phase * 1.4) * 1.6;
  const jx = (rnd(Math.floor(t * 8) * 3.7) - 0.5) * 1.5, jy = (rnd(Math.floor(t * 8) * 6.1) - 0.5) * 1.5;

  // Spin gag: scaleX = cos(angle) over 12..18 frames (15 frames total)
  const spinTotal = 15;
  let spinScaleX = 1;
  let backFace = false;
  let edgeOnly = false;
  if (o.spinFrame !== null && o.spinFrame !== undefined && o.spinFrame >= 0 && o.spinFrame < spinTotal) {
    const angle = (o.spinFrame / spinTotal) * TAU;
    const rawCos = Math.cos(angle);
    backFace = rawCos < 0;
    spinScaleX = Math.max(0.08, Math.abs(rawCos));
    edgeOnly = Math.abs(rawCos) < 0.16;
  }

  ctx.save(); ctx.globalAlpha *= a; ctx.translate(x + jx + shake, y + bob + jy);
  const shScale = Math.max(0.4, s);
  const shW = Math.max(rCoin * 0.35, rCoin * 0.92 * spinScaleX);
  ctx.fillStyle = `rgba(14, 24, 56, ${(0.15 + cool * 0.08).toFixed(3)})`;
  ctx.beginPath(); ctx.ellipse(0, 7, shW * 1.18, 16 * shScale, 0, 0, TAU); ctx.fill();
  ctx.fillStyle = `rgba(14, 24, 56, ${(0.28 + cool * 0.12).toFixed(3)})`;
  ctx.beginPath(); ctx.ellipse(0, 6, shW * 0.85, 9 * shScale, 0, 0, TAU); ctx.fill();

  ctx.translate(0, shoulderBob * 0.4);
  ctx.rotate(rot + Math.sin(ft * 2.2 + phase * 0.25) * sway);
  ctx.scale((1 + (breath - 1) * 0.45) * spinScaleX, breath);
  if (flip && !backFace) ctx.scale(-1, 1);
  ctx.shadowColor = `rgba(14, 24, 56, ${(0.26 + cool * 0.16).toFixed(3)})`;
  ctx.shadowBlur = 18 + cool * 5;
  ctx.shadowOffsetX = 6 + cool * 2;
  ctx.shadowOffsetY = 10 + cool * 3;

  const drawFallbackBody = (isBack = false, isEdge = false) => {
    const cy = -pennyH + 232 * u;
    if (isEdge) {
      ctx.beginPath();
      ctx.roundRect(-24 * u, cy - rCoin, 48 * u, rCoin * 2, 16 * u);
      fillStroke('#C77D3A', 10 * u);
      ink(10 * u);
      ctx.beginPath(); ctx.moveTo(0, -pennyH + 404 * u); ctx.lineTo(0, -14 * u); ctx.stroke();
      return;
    }
    ink(10 * u);
    ctx.beginPath();
    ctx.moveTo(-42 * u, -pennyH + 404 * u); ctx.lineTo(-54 * u, -16 * u);
    ctx.moveTo(42 * u, -pennyH + 404 * u); ctx.lineTo(54 * u, -16 * u);
    ctx.stroke();
    ctx.beginPath(); ctx.arc(0, cy, rCoin, 0, TAU);
    fillStroke('#C77D3A', 10 * u);
    ctx.beginPath(); ctx.arc(0, cy, rCoin - 20 * u, 0, TAU);
    ctx.strokeStyle = '#E09E5C'; ctx.lineWidth = 5 * u; ctx.stroke();
    if (isBack) {
      ctx.beginPath(); ctx.arc(0, cy, rCoin - 12 * u, 0, TAU);
      ctx.setLineDash([8 * u, 8 * u]); ctx.strokeStyle = '#9E5920'; ctx.lineWidth = 4 * u; ctx.stroke(); ctx.setLineDash([]);
      ctx.font = F(120 * u, 'display'); ctx.textAlign = 'center'; ctx.textBaseline = 'middle';
      ctx.fillStyle = P.ink; ctx.fillText('1¢', 0, cy + 4 * u);
    } else {
      ink(8 * u);
      for (const ex of [-44 * u, 44 * u]) {
        ctx.beginPath(); ctx.ellipse(ex, cy - 22 * u, 21 * u, 23 * u, 0, 0, TAU);
        fillStroke(P.paper, 7 * u);
        ctx.beginPath(); ctx.arc(ex, cy - 22 * u, 8 * u, 0, TAU); ctx.fillStyle = P.ink; ctx.fill();
      }
      ctx.beginPath(); ctx.arc(0, cy + 44 * u, 32 * u, 0.15 * Math.PI, 0.85 * Math.PI); ink(9 * u); ctx.stroke();
    }
  };

  const img = A.pennyPoses && (A.pennyPoses[pose] || A.pennyPoses.neutral);
  if (edgeOnly || backFace) {
    drawFallbackBody(backFace, edgeOnly);
  } else if (img) {
    const pw = pennyH * (img.width / img.height);
    ctx.drawImage(img, -pw / 2, -pennyH, pw, pennyH);
    if (o.speaking) {
      // Animated talking mouth overlay while Penny speaks a line in T8B dialogue
      const cy = -pennyH + 232 * u;
      const openH = (5 + Math.abs(Math.sin(t * 17)) * 16) * u;
      ctx.beginPath(); ctx.ellipse(0, cy + 58 * u, 21 * u, openH, 0, 0, TAU);
      ctx.fillStyle = P.ink; ctx.fill();
      ctx.lineWidth = Math.max(1.5, 4 * u); ctx.strokeStyle = P.paper; ctx.stroke();
    }
  } else {
    drawFallbackBody(false, false);
  }
  ctx.restore();
}

// â”€â”€â”€â”€â”€â”€â”€â”€â”€ props (ink outline + flat fills) â”€â”€â”€â”€â”€â”€â”€â”€â”€
export function timer(x, y, s = 1, label = '02:59:59', o = {}) {
  const { pulse = 0, a = 1, rot = 0, cap = 'TIME LEFT' } = o; at(x, y, s, rot, a);
  ctx.beginPath(); ctx.roundRect(-250, -125, 500, 250, 28); fillStroke(P.white, 10);
  if (pulse > 0) { ctx.strokeStyle = P.red; ctx.globalAlpha *= pulse; ctx.lineWidth = 16; ctx.beginPath(); ctx.roundRect(-262, -137, 524, 274, 34); ctx.stroke(); ctx.globalAlpha /= (pulse || 1); }
  text(cap, 0, -80, 32, P.ink, 'label'); const tw = textW(label, 120, 'label'); text(label, 0, 26, 120 * Math.min(1, 400 / Math.max(1, tw)), P.red, 'label'); end();
}
export function clock(x, y, s = 1, ang = 0, o = {}) {
  const { a = 1, rot = 0, ring = P.white } = o; at(x, y, s, rot, a);
  ink(10); ctx.fillStyle = P.ink; ctx.beginPath(); ctx.arc(-95, -150, 38, 0, TAU); ctx.arc(95, -150, 38, 0, TAU); ctx.fill();
  ctx.beginPath(); ctx.arc(0, 0, 150, 0, TAU); fillStroke(ring, 12);
  ctx.beginPath(); ctx.arc(0, 0, 118, 0, TAU); ctx.fillStyle = P.paper; ctx.fill();
  ink(7); ctx.beginPath(); for (let i = 0; i < 12; i++) { const an = i / 12 * TAU; ctx.moveTo(Math.cos(an) * 96, Math.sin(an) * 96); ctx.lineTo(Math.cos(an) * 112, Math.sin(an) * 112); } ctx.stroke();
  const hand = (an, len, w, col) => { ctx.strokeStyle = col; ctx.lineWidth = w; ctx.lineCap = 'round'; ctx.beginPath(); ctx.moveTo(0, 0); ctx.lineTo(Math.sin(an) * len, -Math.cos(an) * len); ctx.stroke(); };
  hand(ang / 12, 62, 12, P.ink); hand(ang, 96, 8, P.ink); ctx.fillStyle = P.red; ctx.beginPath(); ctx.arc(0, 0, 12, 0, TAU); ctx.fill();
  ink(10); ctx.beginPath(); ctx.moveTo(-100, 140); ctx.lineTo(-125, 178); ctx.moveTo(100, 140); ctx.lineTo(125, 178); ctx.stroke(); end();
}
export function tag(x, y, s = 1, label = '$47', o = {}) {
  const { rot = -0.12, strike = 0, a = 1, col = P.kraft, size = 92 } = o; at(x, y, s, rot, a);
  ink(8); ctx.beginPath(); ctx.moveTo(-170, 0); ctx.lineTo(-115, -100); ctx.lineTo(170, -100); ctx.lineTo(170, 100); ctx.lineTo(-115, 100); ctx.closePath(); fillStroke(col, 9);
  ctx.beginPath(); ctx.arc(-112, 0, 15, 0, TAU); ctx.fillStyle = P.paper; ctx.fill(); ink(7); ctx.stroke();
  ctx.beginPath(); ctx.moveTo(-112, 0); ctx.bezierCurveTo(-190, -60, -230, -40, -250, -120); ink(5); ctx.stroke();
  const fit = Math.min(1, 200 / Math.max(1, textW(label, size, 'label'))); text(label, 36, 8, size * fit, P.ink, 'label');
  if (strike > 0) { ctx.strokeStyle = P.red; ctx.lineWidth = 16; ctx.lineCap = 'round'; ctx.beginPath(); ctx.moveTo(-90, 56 - 100 * 0 + 10); ctx.lineTo(-90 + 280 * strike, -40 + 10 - 90 * 0); ctx.stroke(); }
  end();
}
export function cart(x, y, s = 1, o = {}) {
  const { a = 1, rot = 0, items = 2, bounce = 0, label = '' } = o; at(x, y, s, rot, a); ink(11);
  ctx.beginPath(); ctx.moveTo(-210, -150); ctx.lineTo(-150, -150); ctx.lineTo(-100, 70); ctx.lineTo(150, 70); ctx.stroke();
  for (let i = 0; i < items; i++) { const ix = -50 + i * 95, iy = -108 - Math.abs(Math.sin(bounce * 5 + i * 1.3)) * 18 * (bounce ? 1 : 0); ctx.beginPath(); ctx.roundRect(ix - 40, iy - 52, 80, 70, 8); fillStroke([P.red, P.kraft, P.teal][i % 3], 8); }
  ctx.beginPath(); ctx.moveTo(-130, -60); ctx.lineTo(210, -60); ctx.lineTo(160, 40); ctx.lineTo(-100, 40); ctx.closePath(); fillStroke(P.white, 10);
  ink(5); ctx.beginPath(); for (let i = 1; i < 4; i++) { ctx.moveTo(-130 + i * 85 + 10, -60 + 6); ctx.lineTo(-100 + i * 64 + 10, 40 - 4); } ctx.stroke();
  if (label) {
    const labTxt = String(label).trim();
    const isAdd = /\+|free|50|ship/i.test(labTxt);
    const lFit = Math.min(1, 180 / Math.max(1, textW(labTxt, 34, 'label')));
    ctx.beginPath(); ctx.roundRect(-72, -36, 204, 54, 12); fillStroke(isAdd ? P.red : P.kraft, 6);
    text(labTxt, 30, -8, 34 * lFit, isAdd ? '#FFFFFF' : P.ink, 'label');
  }
  ctx.fillStyle = P.ink; for (const wx of [-50, 110]) { ctx.beginPath(); ctx.arc(wx, 112, 24, 0, TAU); ctx.fill(); } end();
}
export function bill(x, y, s = 1, rot = 0, a = 1) {
  at(x, y, s, rot, a); ctx.beginPath(); ctx.roundRect(-150, -80, 300, 160, 12); fillStroke(P.bill, 8);
  ctx.beginPath(); ctx.arc(0, 0, 46, 0, TAU); ctx.fillStyle = P.paper; ctx.fill(); ink(5); ctx.stroke(); text('$', 0, 5, 66, P.ink, 'label');
  ink(4); ctx.beginPath(); ctx.roundRect(-128, -60, 256, 120, 8); ctx.stroke(); end();
}
export function coin(x, y, s = 1, rot = 0, a = 1) { at(x, y, s, rot, a); ctx.beginPath(); ctx.arc(0, 0, 80, 0, TAU); fillStroke(P.kraft, 9); ctx.beginPath(); ctx.arc(0, 0, 58, 0, TAU); ink(4); ctx.stroke(); text('$', 0, 6, 84, P.ink, 'label'); end(); }
export function wallet(x, y, s = 1, o = {}) {
  const { a = 1, rot = 0, bills = 2, open = 1 } = o; at(x, y, s, rot, a);
  for (let i = 0; i < bills; i++) bill(-60 + i * 70, -150 * open - i * 14, 0.6, -0.2 + i * 0.25);
  ctx.beginPath(); ctx.roundRect(-190, -110, 380, 250, 30); fillStroke(P.green, 10);
  ctx.beginPath(); ctx.roundRect(-190, -110, 380, 74, 30); fillStroke(P.teal, 10);
  ctx.beginPath(); ctx.roundRect(90, -10, 120, 90, 22); fillStroke(P.kraft, 10); ctx.beginPath(); ctx.arc(140, 35, 14, 0, TAU); ctx.fillStyle = P.ink; ctx.fill(); end();
}
export function phone(x, y, s = 1, label = 'SALE!', o = {}) {
  const { a = 1, rot = 0, buzz = 0, t = 0 } = o;
  const low = String(label || '').toLowerCase();
  const isBilled = /bill|charged|auto-paid|-\$\d/.test(low);
  const isTip = /\btip\b|tipping|20%|25%|30%/.test(low);
  const isReminder = /reminder|protect|scheduled/.test(low);
  const isAlarm = !isReminder && /alarm|snooze|cancel/.test(low);
  const isCard = /card|saved/.test(low);
  const isFree = /free|start|trial/.test(low);
  const shk = isBilled ? Math.sin(t * 28) * 3.5 : (buzz ? Math.sin(buzz * 60) * 6 : 0);
  at(x + shk, y, s, rot, a);
  ctx.beginPath(); ctx.roundRect(-130, -260, 260, 520, 38); fillStroke(P.white, 11);
  ctx.beginPath(); ctx.roundRect(-104, -220, 208, 440, 14); ctx.fillStyle = isBilled ? '#FFF3F2' : P.paper; ctx.fill();
  const phFit = Math.min(1, 172 / Math.max(1, textW(label, 50, 'label')));
  ctx.beginPath(); ctx.roundRect(-96, -180, 192, 92, 14); fillStroke(isCard || isReminder || isTip ? P.teal : P.red, 7); text(label, 0, -132, 50 * phFit, '#FFFFFF', 'label');
  if (isFree) {
    text('$0', 0, -18, 92, P.green, 'label');
    text('TODAY ONLY', 0, 34, 24, P.ink, 'label');
    text('then auto-renews*', 0, 68, 20, '#666666', 'label');
    ctx.beginPath(); ctx.roundRect(-78, 112, 156, 66, 14); fillStroke(P.kraft, 7);
    text('CONTINUE', 0, 147, 26, P.ink, 'label');
  } else if (isTip) {
    text('ADD A TIP?', 0, -48, 26, P.ink, 'label');
    const tips = ['20%', '25%', '30%'];
    for (let k = 0; k < 3; k++) {
      const bx = -62 + k * 62, hi = k === 1;
      const pulseY = hi ? Math.sin(t * 6) * 2.5 : 0;
      ctx.beginPath(); ctx.roundRect(bx - 26, -8 + pulseY, 52, 64, 10); fillStroke(hi ? P.red : P.kraftLight, hi ? 7 : 5);
      text(tips[k], bx, 26 + pulseY, 22, hi ? '#FFFFFF' : P.ink, 'label');
    }
    text('SKIP / NO TIP', 0, 134, 21, '#666666', 'label');
  } else if (isReminder) {
    ctx.beginPath(); ctx.arc(0, -18, 40, 0, TAU); fillStroke(P.kraft, 7);
    ink(5); ctx.beginPath(); ctx.moveTo(0, -18); ctx.lineTo(0, -40); ctx.moveTo(0, -18); ctx.lineTo(18, -10); ctx.stroke();
    text('FRIDAY 6:00 PM', 0, 54, 23, P.ink, 'label');
    ctx.beginPath(); ctx.roundRect(-74, 112, 148, 64, 14); fillStroke(P.green, 7);
    text('ARMED', 0, 146, 28, '#FFFFFF', 'label');
  } else if (isCard) {
    ctx.beginPath(); ctx.roundRect(-78, -50, 156, 98, 14); fillStroke(P.teal, 7);
    ctx.beginPath(); ctx.roundRect(-58, -18, 34, 24, 5); fillStroke(P.kraft, 4);
    text('•••• 4829', 8, 24, 22, '#FFFFFF', 'label');
    ctx.beginPath(); ctx.roundRect(-74, 112, 148, 64, 14); fillStroke(P.green, 7);
    text('SAVED', 0, 146, 30, '#FFFFFF', 'label');
  } else if (isAlarm) {
    const ring = Math.sin(t * 16) * 0.14;
    ctx.save(); ctx.translate(0, -16); ctx.rotate(ring);
    ctx.beginPath(); ctx.arc(0, 0, 42, 0, TAU); fillStroke(P.kraft, 7);
    ink(5); ctx.beginPath(); ctx.moveTo(0, 0); ctx.lineTo(0, -24); ctx.moveTo(0, 0); ctx.lineTo(18, 10); ctx.stroke();
    ctx.restore();
    text('CANCEL NOW?', 0, 56, 26, P.ink, 'label');
    ctx.beginPath(); ctx.roundRect(-74, 112, 148, 64, 14); fillStroke(P.red, 7);
    text('SNOOZE', 0, 146, 28, '#FFFFFF', 'label');
  } else if (isBilled) {
    const billedAmt = (String(label).match(/\$\d[\d,.]*/) || ['$$'])[0];
    text('-' + billedAmt, 0, -14, 72, P.red, 'label');
    text('AUTO-RENEWED', 0, 52, 22, P.ink, 'label');
    ctx.beginPath(); ctx.roundRect(-74, 112, 148, 64, 14); fillStroke(P.ink, 7);
    text('CHARGED', 0, 146, 28, '#FFFFFF', 'label');
  } else {
    ink(8); ctx.beginPath(); ctx.moveTo(-90, -40); ctx.lineTo(90, -40); ctx.moveTo(-90, 10); ctx.lineTo(50, 10); ctx.moveTo(-90, 60); ctx.lineTo(70, 60); ctx.stroke(); ctx.beginPath(); ctx.roundRect(-70, 120, 140, 60, 12); fillStroke(P.kraft, 7);
  }
  end();
}
export function alertSign(x, y, s = 1, o = {}) {
  const { a = 1, rot = 0, shake = 0 } = o; at(x + Math.sin(shake * 50) * 5 * (shake ? 1 : 0), y, s, rot, a);
  ctx.beginPath(); ctx.moveTo(0, -130); ctx.lineTo(130, 100); ctx.lineTo(-130, 100); ctx.closePath(); ctx.lineJoin = 'round'; fillStroke(P.red, 14);
  text('!', 0, 28, 150, '#FFFFFF'); end();
}
export function calendar(x, y, s = 1, num = '10', label = 'DAYS', o = {}) {
  const { a = 1, rot = -0.05 } = o; at(x, y, s, rot, a);
  ink(9); ctx.beginPath(); ctx.moveTo(-70, -190); ctx.lineTo(-70, -150); ctx.moveTo(70, -190); ctx.lineTo(70, -150); ctx.stroke();
  ctx.beginPath(); ctx.roundRect(-165, -165, 330, 330, 22); fillStroke(P.white, 10);
  ctx.beginPath(); ctx.roundRect(-165, -165, 330, 96, 22); fillStroke(P.red, 10);
  text(String(num), 0, 22, String(num).length > 2 ? 120 : 170, P.ink, 'label'); text(label, 0, 120, 42, P.ink, 'label'); end();
}
export function brain(x, y, s = 1, o = {}) {
  const { a = 1, rot = 0, glow = 0, t = 0 } = o; at(x, y, s, rot, a);
  const C = [[-95, -25, 88], [0, -68, 96], [95, -25, 88], [-62, 52, 80], [58, 56, 84], [0, 4, 100]];
  if (glow > 0) for (let i = 0; i < 3; i++) { ctx.strokeStyle = P.red; ctx.globalAlpha = glow * (0.6 - i * 0.18); ctx.lineWidth = 12; ctx.beginPath(); ctx.arc(0, 0, 190 + i * 34 + Math.sin(t * 6) * 8, 0, TAU); ctx.stroke(); ctx.globalAlpha = 1; }
  ctx.fillStyle = P.ink; for (const [cx, cy, r] of C) { ctx.beginPath(); ctx.arc(cx, cy, r + 9, 0, TAU); ctx.fill(); }
  ctx.beginPath(); ctx.roundRect(-26, 110, 52, 70, 12); ctx.fill();
  ctx.fillStyle = P.pink; for (const [cx, cy, r] of C) { ctx.beginPath(); ctx.arc(cx, cy, r, 0, TAU); ctx.fill(); }
  ink(7); ctx.beginPath(); ctx.moveTo(0, -128); ctx.bezierCurveTo(-24, -70, 24, -20, 0, 40); ctx.bezierCurveTo(-18, 80, 12, 100, 0, 120);
  ctx.moveTo(-130, -30); ctx.bezierCurveTo(-90, -50, -70, 0, -30, -14); ctx.moveTo(130, -30); ctx.bezierCurveTo(90, -50, 70, 0, 30, -14);
  ctx.moveTo(-100, 60); ctx.bezierCurveTo(-70, 40, -50, 90, -20, 66); ctx.moveTo(100, 60); ctx.bezierCurveTo(70, 40, 50, 90, 20, 66); ctx.stroke(); end();
}
export function heart(x, y, s = 1, o = {}) {
  const { a = 1, rot = 0, beat = 0 } = o, k = 1 + 0.08 * Math.max(0, Math.sin(beat * 7)); at(x, y, s * k, rot, a);
  ctx.beginPath(); ctx.moveTo(0, 140); ctx.bezierCurveTo(-210, 10, -150, -150, 0, -60); ctx.bezierCurveTo(150, -150, 210, 10, 0, 140); ctx.closePath(); fillStroke(P.red, 12); end();
}
export function box(x, y, s = 1, label = '?', o = {}) {
  const { a = 1, rot = 0 } = o; at(x, y, s, rot, a);
  ctx.beginPath(); ctx.moveTo(-130, -40); ctx.lineTo(-60, -110); ctx.lineTo(140, -110); ctx.lineTo(70, -40); ctx.closePath(); fillStroke(P.kraftLight, 9);
  ctx.beginPath(); ctx.moveTo(70, -40); ctx.lineTo(140, -110); ctx.lineTo(140, 90); ctx.lineTo(70, 160); ctx.closePath(); fillStroke(P.kraftDark, 9);
  ctx.beginPath(); ctx.rect(-130, -40, 200, 200); fillStroke(P.kraft, 9);
  if (/\$|BOX|OZ|LESS|SHRINK/i.test(label)) {
    // Visual hook: show empty upper space + red dashed actual fill line inside the box
    ctx.save();
    ctx.fillStyle = 'rgba(242, 242, 240, 0.52)';
    ctx.fillRect(-124, -34, 188, 66);
    ctx.strokeStyle = P.red;
    ctx.lineWidth = 5;
    ctx.setLineDash([12, 8]);
    ctx.beginPath();
    ctx.moveTo(-124, 32);
    ctx.lineTo(64, 32);
    ctx.stroke();
    ctx.restore();
  }
  ctx.beginPath(); ctx.roundRect(-100, 42, 140, 82, 10); ctx.fillStyle = P.white; ctx.fill(); ink(5); ctx.stroke();
  const baseSz = label.length > 2 ? 36 : 60;
  const fit = Math.min(1, 124 / Math.max(1, textW(label, baseSz, 'label')));
  text(label, -30, 85, baseSz * fit, P.ink, 'label'); end();
}
export function banner(label, x, y, w = 860, o = {}) {
  const { rot = -0.05, a = 1, s = 1, col = P.red } = o; at(x, y, s, rot, a); const h = 130;
  ctx.beginPath(); ctx.moveTo(-w / 2, -h / 2); ctx.lineTo(w / 2, -h / 2); ctx.lineTo(w / 2 - 36, 0); ctx.lineTo(w / 2, h / 2); ctx.lineTo(-w / 2, h / 2); ctx.lineTo(-w / 2 + 36, 0); ctx.closePath(); fillStroke(col, 9);
  const fit = Math.min(1, (w - 150) / Math.max(1, textW(label, 74, 'display'))); text(label, 0, 6, 74 * fit, '#FFFFFF', 'display'); end();
}
export function meter(x, y, w = 420, h = 60, v = 0.5, o = {}) {
  const { a = 1, col = P.green, label = 'GROWTH' } = o;
  const isDown = /SMALL|DROP|DOWN|LESS|SHRINK|LOWER|FEWER/i.test(label);
  const cw = 420, ch = 260, p = clamp(v, 0.05, 1);
  at(x, y, 1, 0, a);
  ctx.beginPath(); ctx.roundRect(-cw / 2, -ch / 2, cw, ch, 22); fillStroke(P.white, 9);
  const x0 = -cw / 2 + 44, x1 = cw / 2 - 44, y0 = ch / 2 - 46, y1 = -ch / 2 + 54;
  ink(6); ctx.beginPath(); ctx.moveTo(x0, y1); ctx.lineTo(x0, y0); ctx.lineTo(x1, y0); ctx.stroke();
  const yAt = (u) => isDown ? (y1 + 14 + (y0 - y1 - 24) * Math.pow(u, 0.75)) : (y0 - (y0 - y1) * Math.pow(u, 2.2));
  ctx.beginPath();
  const steps = 24;
  for (let s = 0; s <= steps; s++) {
    const u = s / steps;
    const px = x0 + (x1 - x0) * u;
    const py = yAt(u);
    if (s === 0) ctx.moveTo(px, py); else ctx.lineTo(px, py);
  }
  ctx.strokeStyle = 'rgba(17,17,17,0.22)'; ctx.lineWidth = 7; ctx.stroke();

  ctx.beginPath();
  const activeSteps = Math.max(1, Math.round(steps * p));
  for (let s = 0; s <= activeSteps; s++) {
    const u = (s / steps) * p;
    const px = x0 + (x1 - x0) * u;
    const py = yAt(u);
    if (s === 0) ctx.moveTo(px, py); else ctx.lineTo(px, py);
  }
  ctx.strokeStyle = isDown ? P.red : (p < 0.25 ? P.kraft : col); ctx.lineWidth = 12; ctx.stroke();

  const dotX = x0 + (x1 - x0) * p;
  const dotY = yAt(p);
  ctx.beginPath(); ctx.arc(dotX, dotY, 14, 0, TAU); fillStroke(isDown ? P.kraft : (p < 0.25 ? P.kraft : P.red), 6);
  if (label) text(label, 0, -ch / 2 + 26, 26, P.ink, 'label');
  end();
}
export function coins(x, y, s = 1, n = 3, a = 1) { for (let i = 0; i < n; i++) coin(x + (i % 2) * 36, y - i * 34 * s, s * 0.7, 0, a); }

// ─────────── NEW PROPS (9 additions) ───────────

export function receipt(x, y, s = 1, o = {}) {
  const { a = 1, rot = 0.03, label = '' } = o;
  at(x, y, s, rot, a);
  // body
  ctx.beginPath(); ctx.moveTo(-110, -200); ctx.lineTo(110, -200); ctx.lineTo(110, 155);
  for (let i = -110; i < 110; i += 22) { ctx.lineTo(i + 11, 175); ctx.lineTo(i + 22, 155); }
  ctx.closePath(); ctx.fillStyle = P.paper; ctx.fill(); ink(8); ctx.stroke();
  // header stripe
  ctx.beginPath(); ctx.moveTo(-110, -200); ctx.lineTo(110, -200); ctx.lineTo(110, -148); ctx.lineTo(-110, -148); ctx.closePath();
  ctx.fillStyle = P.green; ctx.fill();
  text('RECEIPT', 0, -172, 36, '#FFFFFF', 'label');
  // item lines
  ink(5);
  for (let i = 0; i < 4; i++) {
    const ly = -100 + i * 48;
    ctx.beginPath(); ctx.moveTo(-80, ly); ctx.lineTo(30 - (i % 2) * 20, ly); ctx.stroke();
    ctx.beginPath(); ctx.moveTo(50, ly); ctx.lineTo(88, ly); ctx.stroke();
  }
  // total
  ctx.beginPath(); ctx.moveTo(-80, 100); ctx.lineTo(90, 100); ink(7); ctx.stroke();
  text(label || 'TOTAL', -20, 128, 30, P.ink, 'label');
  end();
}

export function piggy(x, y, s = 1, o = {}) {
  const { a = 1, t = 0 } = o;
  at(x, y, s, 0, a);
  // legs
  for (const lx of [-70, -22, 24, 72]) {
    ink(10); ctx.beginPath(); ctx.moveTo(lx, 125); ctx.lineTo(lx - 6, 180); ctx.stroke();
    ctx.beginPath(); ctx.ellipse(lx - 3, 184, 20, 9, 0, 0, TAU);
    ctx.fillStyle = P.pink; ctx.fill(); ink(6); ctx.stroke();
  }
  // tail
  ink(9); ctx.beginPath(); ctx.moveTo(-130, 50); ctx.bezierCurveTo(-175, 10, -165, -30, -145, -50); ctx.stroke();
  // body
  ctx.beginPath(); ctx.arc(0, 10, 128, 0, TAU);
  ctx.fillStyle = P.pink; ctx.fill(); ink(10); ctx.stroke();
  // ear
  ctx.beginPath(); ctx.ellipse(-55, -125, 30, 42, -0.25, 0, TAU);
  ctx.fillStyle = P.pink; ctx.fill(); ink(8); ctx.stroke();
  ctx.beginPath(); ctx.ellipse(-55, -125, 18, 26, -0.25, 0, TAU);
  ctx.fillStyle = P.redLight; ctx.fill();
  // snout
  ctx.beginPath(); ctx.ellipse(108, 25, 44, 34, 0.18, 0, TAU);
  ctx.fillStyle = P.pink; ctx.fill(); ink(8); ctx.stroke();
  ctx.fillStyle = P.ink;
  ctx.beginPath(); ctx.arc(96, 20, 8, 0, TAU); ctx.fill();
  ctx.beginPath(); ctx.arc(118, 28, 8, 0, TAU); ctx.fill();
  // eye
  ctx.fillStyle = P.ink; ctx.beginPath(); ctx.arc(44, -38, 12, 0, TAU); ctx.fill();
  ctx.fillStyle = '#FFFFFF'; ctx.beginPath(); ctx.arc(48, -42, 5, 0, TAU); ctx.fill();
  // coin slot
  ctx.beginPath(); ctx.roundRect(-28, -150, 56, 16, 7); ctx.fillStyle = P.ink; ctx.fill();
  // animated coin drop
  if (t > 0) {
    const cy = -180 + (Math.sin(t * 5) * 0.5 + 0.5) * 18;
    at(0, cy, 0.42, t * 1.8, 1);
    ctx.beginPath(); ctx.arc(0, 0, 80, 0, TAU); ctx.fillStyle = P.kraft; ctx.fill(); ink(6); ctx.stroke();
    text('$', 0, 6, 72, P.ink, 'label'); end();
  }
  end();
}

export function card(x, y, s = 1, label = 'DEBT', o = {}) {
  const { a = 1, rot = -0.07, col = P.teal } = o;
  at(x, y, s, rot, a);
  ctx.beginPath(); ctx.roundRect(-195, -118, 390, 236, 24);
  ctx.fillStyle = col; ctx.fill(); ink(10); ctx.stroke();
  // magnetic stripe
  ctx.beginPath(); ctx.roundRect(-195, -78, 390, 44, [0, 0, 0, 0]);
  ctx.fillStyle = 'rgba(17,17,17,0.6)'; ctx.fill();
  // chip
  ctx.beginPath(); ctx.roundRect(-130, -44, 68, 54, 9);
  ctx.fillStyle = P.kraft; ctx.fill(); ink(6); ctx.stroke();
  ink(4);
  ctx.beginPath(); ctx.moveTo(-96, -44); ctx.lineTo(-96, 10); ctx.stroke();
  ctx.beginPath(); ctx.moveTo(-130, -17); ctx.lineTo(-62, -17); ctx.stroke();
  // number dots
  for (let g = 0; g < 4; g++) {
    for (let d = 0; d < 4; d++) {
      const dx = -120 + g * 82 + d * 14, dy = 42;
      ctx.fillStyle = g === 3 ? 'rgba(255,255,255,0.9)' : 'rgba(255,255,255,0.45)';
      ctx.beginPath(); ctx.arc(dx, dy, g === 3 ? 5 : 4, 0, TAU); ctx.fill();
    }
  }
  // label (debt amount or type)
  const cardFit = Math.min(1, 175 / Math.max(1, textW(label, 30, 'label')));
  text(label, 86, -96, 30 * cardFit, '#FFFFFF', 'label');
  // name bar
  ctx.beginPath(); ctx.roundRect(-148, 76, 165, 18, 6); ctx.fillStyle = 'rgba(255,255,255,0.3)'; ctx.fill();
  end();
}

export function balance(x, y, s = 1, tilt = 0, o = {}) {
  const { a = 1 } = o;
  at(x, y, s, 0, a);
  // base
  ctx.beginPath(); ctx.moveTo(-90, 230); ctx.lineTo(90, 230); ctx.lineTo(70, 205); ctx.lineTo(-70, 205); ctx.closePath();
  ctx.fillStyle = P.ink; ctx.fill();
  // pole
  ink(12); ctx.beginPath(); ctx.moveTo(0, 205); ctx.lineTo(0, -120); ctx.stroke();
  // pivot
  ctx.fillStyle = P.ink; ctx.beginPath(); ctx.arc(0, -120, 16, 0, TAU); ctx.fill();
  // animated beam (tilt driven by v-0.5)
  const bt = tilt * 44;
  ink(11);
  ctx.beginPath(); ctx.moveTo(-210, -120 + bt); ctx.lineTo(210, -120 - bt); ctx.stroke();
  // left chain + pan
  const ly = -120 + bt + 90;
  ink(5);
  ctx.beginPath(); ctx.moveTo(-210, -120 + bt); ctx.lineTo(-210, ly); ctx.stroke();
  ctx.beginPath(); ctx.ellipse(-210, ly + 18, 72, 22, 0, 0, TAU);
  ctx.fillStyle = P.kraft; ctx.fill(); ink(7); ctx.stroke();
  text('WANT', -210, ly + 18, 26, P.ink, 'label');
  // right chain + pan
  const ry = -120 - bt + 90;
  ctx.beginPath(); ctx.moveTo(210, -120 - bt); ctx.lineTo(210, ry); ink(5); ctx.stroke();
  ctx.beginPath(); ctx.ellipse(210, ry + 18, 72, 22, 0, 0, TAU);
  ctx.fillStyle = P.teal; ctx.fill(); ink(7); ctx.stroke();
  text('NEED', 210, ry + 18, 26, '#FFFFFF', 'label');
  end();
}

export function hourglass(x, y, s = 1, v = 0.5, o = {}) {
  const { a = 1, rot = 0, t = 0 } = o;
  at(x, y, s, rot, a);
  // frame border
  ctx.beginPath(); ctx.roundRect(-125, -225, 250, 450, 20);
  ctx.fillStyle = P.paper; ctx.fill(); ink(10); ctx.stroke();
  // top glass (remaining sand = 1-v)
  const topFill = Math.max(0.02, 1 - v);
  ctx.save();
  ctx.beginPath(); ctx.moveTo(-96, -196); ctx.lineTo(96, -196); ctx.lineTo(0, -16); ctx.closePath(); ctx.clip();
  ctx.fillStyle = P.kraft; ctx.globalAlpha *= topFill * a;
  ctx.fillRect(-96, -196, 192, 180);
  ctx.restore();
  ink(8); ctx.beginPath(); ctx.moveTo(-96, -196); ctx.lineTo(96, -196); ctx.lineTo(0, -16); ctx.closePath(); ctx.stroke();
  // bottom glass (accumulated sand = v)
  ctx.save();
  ctx.beginPath(); ctx.moveTo(0, 16); ctx.lineTo(-96, 196); ctx.lineTo(96, 196); ctx.closePath(); ctx.clip();
  ctx.fillStyle = P.kraft; ctx.globalAlpha *= Math.max(0.05, v) * a;
  ctx.fillRect(-96, 196 - 180 * Math.max(0.05, v), 192, 180 * Math.max(0.05, v));
  ctx.restore();
  ink(8); ctx.beginPath(); ctx.moveTo(0, 16); ctx.lineTo(-96, 196); ctx.lineTo(96, 196); ctx.closePath(); ctx.stroke();
  // falling sand particle
  if (v < 0.97) {
    const py = -16 + (Math.sin(t * 9) * 0.5 + 0.5) * 32;
    ctx.fillStyle = P.kraftDark; ctx.beginPath(); ctx.arc(0, py, 6, 0, TAU); ctx.fill();
  }
  end();
}

export function fire(x, y, s = 1, o = {}) {
  const { a = 1, t = 0 } = o;
  at(x, y, s, 0, a);
  const f1 = Math.sin(t * 11.3) * 16, f2 = Math.sin(t * 7.1 + 1.2) * 11, f3 = Math.sin(t * 13.7 + 2.4) * 8;
  // outer flame — red
  ctx.beginPath();
  ctx.moveTo(0, 185);
  ctx.bezierCurveTo(-145, 70, -105 + f1, -70, -18 + f2, -185 + f3);
  ctx.bezierCurveTo(0, -225 + f1, 0, -225 + f1, 18 - f2, -185 + f3);
  ctx.bezierCurveTo(105 - f1, -70, 145, 70, 0, 185);
  ctx.fillStyle = P.red; ctx.fill(); ink(10); ctx.stroke();
  // mid flame — kraft/orange
  ctx.beginPath();
  ctx.moveTo(0, 160);
  ctx.bezierCurveTo(-85, 55, -65 + f2 * 0.5, -40, -4 + f3, -128 + f2 * 0.5);
  ctx.bezierCurveTo(4 - f3, -128 + f2 * 0.5, 65 - f2 * 0.5, -40, 0, 160);
  ctx.fillStyle = P.kraft; ctx.fill();
  // inner flame — yellow core
  ctx.beginPath();
  ctx.moveTo(0, 110);
  ctx.bezierCurveTo(-38, 24, -22 + f3 * 0.4, -18, 0, -58 + f3 * 0.4);
  ctx.bezierCurveTo(22 - f3 * 0.4, -18, 38, 24, 0, 110);
  ctx.fillStyle = '#FFE066'; ctx.fill();
  end();
}

export function house(x, y, s = 1, o = {}) {
  const { a = 1, rot = 0 } = o;
  at(x, y, s, rot, a);
  // chimney
  ctx.beginPath(); ctx.rect(84, -236, 44, 100); ctx.fillStyle = P.kraftDark; ctx.fill(); ink(8); ctx.stroke();
  // roof
  ctx.beginPath(); ctx.moveTo(0, -218); ctx.lineTo(-210, -32); ctx.lineTo(210, -32); ctx.closePath();
  ctx.fillStyle = P.red; ctx.fill(); ink(10); ctx.stroke();
  // walls
  ctx.beginPath(); ctx.rect(-168, -32, 336, 248); ctx.fillStyle = P.paper; ctx.fill(); ink(10); ctx.stroke();
  // door
  ctx.beginPath(); ctx.roundRect(-38, 110, 76, 106, [12, 12, 0, 0]);
  ctx.fillStyle = P.green; ctx.fill(); ink(7); ctx.stroke();
  ctx.fillStyle = P.kraft; ctx.beginPath(); ctx.arc(26, 165, 8, 0, TAU); ctx.fill();
  // windows
  for (const wx of [-118, 70]) {
    ctx.beginPath(); ctx.roundRect(wx, 10, 72, 72, 8);
    ctx.fillStyle = P.tealLight; ctx.fill(); ink(7); ctx.stroke();
    ink(4);
    ctx.beginPath(); ctx.moveTo(wx + 36, 10); ctx.lineTo(wx + 36, 82); ctx.stroke();
    ctx.beginPath(); ctx.moveTo(wx, 46); ctx.lineTo(wx + 72, 46); ctx.stroke();
  }
  end();
}

export function handshake(x, y, s = 1, o = {}) {
  const { a = 1, t = 0 } = o;
  at(x, y, s, 0, a);
  const shk = Math.sin(t * 7) * 6;
  // Two crisp cuffed sleeves entering from left & right
  ctx.beginPath(); ctx.roundRect(-245, -24 + shk * 0.6, 95, 76, 14); fillStroke(P.teal, 9);
  ctx.beginPath(); ctx.roundRect(150, -34 - shk * 0.6, 95, 76, 14); fillStroke(P.kraft, 9);
  // Crisp white shirt cuffs
  ctx.beginPath(); ctx.roundRect(-162, -18 + shk * 0.5, 28, 64, 6); fillStroke(P.white, 7);
  ctx.beginPath(); ctx.roundRect(134, -28 - shk * 0.5, 28, 64, 6); fillStroke(P.white, 7);
  // Warm cupped hands clasp center
  ctx.save(); ctx.translate(0, shk * 0.35);
  ctx.beginPath(); ctx.roundRect(-135, -36, 175, 92, 34); fillStroke(P.paper, 9);
  ctx.beginPath(); ctx.roundRect(-30, -44, 165, 92, 34); fillStroke('#F3CFA4', 9);
  // Overlapping thumb & 3 curved interlocking knuckles
  ctx.beginPath(); ctx.ellipse(-18, -42, 46, 20, -0.35, 0, TAU); fillStroke(P.paper, 8);
  ink(7);
  for (let k = 0; k < 3; k++) {
    ctx.beginPath(); ctx.roundRect(-38 + k * 28, 22, 22, 36, 10); fillStroke('#F3CFA4', 6);
  }
  // Happy agreement sparkles above clasp
  ink(6);
  for (const sx of [-55, 0, 55]) {
    ctx.beginPath(); ctx.moveTo(sx, -68); ctx.lineTo(sx * 1.15, -92); ctx.stroke();
  }
  ctx.restore();
  end();
}

export function lock(x, y, s = 1, o = {}) {
  const { a = 1, rot = 0, open = false, t = 0 } = o;
  at(x, y, s, rot, a);
  // shackle (open = rotated away)
  const shackleRot = open ? (-0.65 + Math.sin(t * 2.5) * 0.06) : 0;
  ctx.save();
  ctx.translate(0, -88); ctx.rotate(shackleRot);
  ink(16); ctx.beginPath(); ctx.arc(0, 0, 92, Math.PI, 0); ctx.stroke();
  ctx.restore();
  // body
  ctx.beginPath(); ctx.roundRect(-124, -78, 248, 228, 22);
  ctx.fillStyle = open ? P.teal : P.ink; ctx.fill(); ink(10); ctx.stroke();
  // keyhole
  ctx.fillStyle = open ? P.ink : P.paper;
  ctx.beginPath(); ctx.arc(0, 48, 36, 0, TAU); ctx.fill();
  ctx.beginPath(); ctx.moveTo(-18, 48); ctx.lineTo(-13, 118); ctx.lineTo(13, 118); ctx.lineTo(18, 48); ctx.closePath(); ctx.fill();
  // open state: green checkmark
  if (open) {
    ctx.strokeStyle = '#FFFFFF'; ctx.lineWidth = 11; ctx.lineCap = 'round'; ctx.lineJoin = 'round';
    ctx.beginPath(); ctx.moveTo(-32, 52); ctx.lineTo(-8, 82); ctx.lineTo(36, 26); ctx.stroke();
  }
  end();
}

// ─────────── NEW PROPS batch 2: concept-driven visuals ───────────

export function bulb(x, y, s = 1, o = {}) {
  // Lightbulb — idea, insight, realisation, aha moment
  const { a = 1, t = 0, glow = 0.4 } = o;
  at(x, y, s, 0, a);
  const gl = glow + 0.5 + 0.5 * Math.sin(t * 6.5);
  if (gl > 0.3) {
    ctx.save();
    for (let i = 0; i < 3; i++) {
      ctx.strokeStyle = P.kraft; ctx.globalAlpha = gl * (0.24 - i * 0.06); ctx.lineWidth = 10;
      ctx.beginPath(); ctx.arc(0, -58, 130 + i * 28, 0, TAU); ctx.stroke();
    }
    ctx.restore();
  }
  // Upper glass dome tapering into base neck
  ctx.beginPath();
  ctx.arc(0, -65, 108, Math.PI * 0.72, Math.PI * 0.28, false);
  ctx.lineTo(54, 58); ctx.lineTo(-54, 58); ctx.closePath();
  ctx.fillStyle = gl > 0.5 ? '#FFF7B8' : P.paper; ctx.fill(); ink(10); ctx.stroke();
  // Filament + support wires
  ctx.strokeStyle = gl > 0.4 ? P.kraftDark : P.ink; ctx.lineWidth = 6; ctx.lineCap = 'round'; ctx.lineJoin = 'round';
  ctx.beginPath();
  ctx.moveTo(-22, 54); ctx.lineTo(-28, -32);
  ctx.lineTo(-14, -48); ctx.lineTo(0, -30); ctx.lineTo(14, -48); ctx.lineTo(28, -32);
  ctx.lineTo(22, 54); ctx.stroke();
  // Screw base + contact tip
  for (let i = 0; i < 3; i++) {
    ctx.beginPath(); ctx.roundRect(-54 + i * 4, 58 + i * 20, 108 - i * 8, 18, 5);
    ctx.fillStyle = i % 2 === 0 ? P.kraftLight : P.kraft; ctx.fill(); ink(7); ctx.stroke();
  }
  ctx.beginPath(); ctx.arc(0, 122, 18, 0, Math.PI); ctx.fillStyle = P.ink; ctx.fill();
  end();
}

export function target(x, y, s = 1, o = {}) {
  // Bullseye — specific goal, definiteness of purpose, exact number
  const { a = 1, rot = 0, t = 0 } = o;
  at(x, y, s, rot, a);
  for (const [r, col] of [[162, P.red], [112, P.paper], [66, P.kraft], [28, P.red]]) {
    ctx.beginPath(); ctx.arc(0, 0, r, 0, TAU);
    ctx.fillStyle = col; ctx.fill(); ink(8); ctx.stroke();
  }
  // Arrow embedded dead-center from top-right
  ctx.save(); ctx.rotate(-Math.PI / 4);
  ink(10); ctx.beginPath(); ctx.moveTo(18, 0); ctx.lineTo(245, 0); ctx.stroke();
  ctx.beginPath(); ctx.moveTo(2, 0); ctx.lineTo(38, -16); ctx.lineTo(38, 16); ctx.closePath();
  ctx.fillStyle = P.ink; ctx.fill();
  for (const sy of [-1, 1]) {
    ctx.beginPath(); ctx.moveTo(205, 0); ctx.lineTo(232, sy * 26); ctx.lineTo(256, sy * 26); ctx.lineTo(232, 0); ctx.closePath();
    ctx.fillStyle = P.teal; ctx.fill(); ink(6); ctx.stroke();
  }
  ctx.restore();
  end();
}

export function notepad(x, y, s = 1, o = {}) {
  // Notepad — write it down, commitment, planning, definiteness of purpose
  const { a = 1, rot = 0.03, label = '' } = o;
  at(x, y, s, rot, a);
  ctx.beginPath(); ctx.roundRect(-148, -195, 296, 390, 14);
  ctx.fillStyle = P.paper; ctx.fill(); ink(10); ctx.stroke();
  ctx.fillStyle = P.ink;
  for (let i = -100; i <= 100; i += 28) {
    ctx.beginPath(); ctx.arc(i, -195, 11, Math.PI, 0); ctx.fill();
    ctx.beginPath(); ctx.arc(i, -185, 7, 0, TAU); ctx.fillStyle = P.paper; ctx.fill(); ctx.fillStyle = P.ink;
  }
  ctx.beginPath(); ctx.roundRect(-148, -170, 296, 50, [0, 0, 0, 0]);
  ctx.fillStyle = P.green; ctx.fill();
  text(label || 'NOTES', 0, -144, 36, '#FFFFFF', 'label');
  const lineY = [-90, -44, 2, 48, 94, 140];
  ink(5);
  for (let i = 0; i < lineY.length; i++) {
    ctx.beginPath(); ctx.moveTo(-110, lineY[i]); ctx.lineTo(110, lineY[i]); ctx.stroke();
    if (i < 3) {
      ctx.strokeStyle = P.ink; ctx.lineWidth = 3; ctx.lineCap = 'round';
      ctx.beginPath();
      const len = i === 0 ? 160 : i === 1 ? 120 : 80;
      ctx.moveTo(-100, lineY[i] - 14);
      for (let xp = -100; xp < -100 + len; xp += 18) ctx.lineTo(xp + 18, lineY[i] - 14 + (rnd(xp * 3.7 + i * 11) - 0.5) * 10);
      ctx.stroke();
    }
  }
  ctx.strokeStyle = P.kraft; ctx.lineWidth = 7; ctx.lineCap = 'butt';
  ctx.beginPath(); ctx.moveTo(-100, -84); ctx.lineTo(60, -84); ctx.stroke();
  at(72, 158, 0.9, 0.3, 1);
  ctx.beginPath(); ctx.roundRect(-8, -68, 16, 136, 6);
  ctx.fillStyle = P.ink; ctx.fill();
  ctx.beginPath(); ctx.moveTo(-8, 68); ctx.lineTo(0, 90); ctx.lineTo(8, 68); ctx.closePath();
  ctx.fillStyle = P.kraftDark; ctx.fill();
  end(); end();
}

export function question(x, y, s = 1, o = {}) {
  // Giant question mark — vague desire, uncertainty, freeze
  const { a = 1, t = 0 } = o;
  at(x, y, s, Math.sin(t * 3.8) * 0.04, a);
  ctx.beginPath(); ctx.roundRect(-130, -170, 260, 330, 24);
  ctx.fillStyle = P.kraftLight; ctx.fill(); ink(9); ctx.stroke();
  ctx.font = '400 280px "Archivo Black", Inter, sans-serif';
  ctx.textAlign = 'center'; ctx.textBaseline = 'middle'; ctx.fillStyle = P.ink; ctx.fillText('?', 0, 4);
  end();
}

export function trap(x, y, s = 1, o = {}) {
  // Editorial jaw snap-trap with $ bait — psychological pricing trap
  const { a = 1, t = 0, sprung = false } = o;
  at(x, y, s, 0, a);
  // solid base plate centered vertically
  ctx.beginPath(); ctx.roundRect(-155, 28, 310, 68, 14);
  ctx.fillStyle = P.kraftDark; ctx.fill(); ink(10); ctx.stroke();
  // left & right toothed jaws angled open (or snapped shut)
  const jawAng = sprung ? 0.12 : (0.58 + Math.sin(t * 2.6) * 0.05);
  for (const dir of [-1, 1]) {
    ctx.save(); ctx.translate(dir * 26, 28); ctx.rotate(dir * -jawAng);
    ctx.beginPath(); ctx.roundRect(dir < 0 ? -130 : 0, -24, 130, 32, 10);
    ctx.fillStyle = P.paper; ctx.fill(); ink(9); ctx.stroke();
    // jaw teeth
    for (let k = 0; k < 3; k++) {
      const tx = dir * (28 + k * 34);
      ctx.beginPath(); ctx.moveTo(tx - 8, -24); ctx.lineTo(tx, -46); ctx.lineTo(tx + 8, -24); ctx.closePath();
      ctx.fillStyle = P.ink; ctx.fill();
    }
    ctx.restore();
  }
  // glowing gold $ bait coin right in the center
  const by = -42 + Math.sin(t * 3.5) * 6;
  ctx.beginPath(); ctx.arc(0, by, 44, 0, TAU);
  ctx.fillStyle = P.kraft; ctx.fill(); ink(8); ctx.stroke();
  text('$', 0, by + 3, 52, P.ink, 'label');
  end();
}

export function key(x, y, s = 1, o = {}) {
  // Skeleton key — unlock, hidden insight, the secret rule
  const { a = 1, rot = -0.2, t = 0 } = o;
  at(x, y, s, rot + Math.sin(t * 2.2) * 0.08, a);
  ctx.beginPath(); ctx.arc(0, -120, 70, 0, TAU);
  ctx.fillStyle = P.kraft; ctx.fill(); ink(12); ctx.stroke();
  ctx.beginPath(); ctx.arc(0, -120, 36, 0, TAU);
  ctx.fillStyle = P.paper; ctx.fill(); ink(8); ctx.stroke();
  ctx.beginPath(); ctx.roundRect(-14, -50, 28, 240, 8);
  ctx.fillStyle = P.kraft; ctx.fill(); ink(10); ctx.stroke();
  for (const [ty, tw, th] of [[60, 36, 28], [110, 28, 22], [152, 42, 24]]) {
    ctx.beginPath(); ctx.roundRect(14, ty, tw, th, 5);
    ctx.fillStyle = P.kraftDark; ctx.fill(); ink(7); ctx.stroke();
  }
  end();
}

export function anchor(x, y, s = 1, o = {}) {
  // Anchor — anchoring bias, being anchored to a reference number
  const { a = 1, t = 0 } = o;
  at(x, y, s, Math.sin(t * 1.8) * 0.04, a);
  ctx.beginPath(); ctx.arc(0, -170, 36, 0, TAU);
  ctx.fillStyle = P.paper; ctx.fill(); ink(10); ctx.stroke();
  ink(14); ctx.beginPath(); ctx.moveTo(0, -134); ctx.lineTo(0, 90); ctx.stroke();
  ctx.beginPath(); ctx.moveTo(-110, -60); ctx.lineTo(110, -60); ctx.stroke();
  for (const ex of [-110, 110]) {
    ctx.beginPath(); ctx.arc(ex, -60, 18, 0, TAU);
    ctx.fillStyle = P.kraft; ctx.fill(); ink(8); ctx.stroke();
  }
  ink(13);
  ctx.beginPath(); ctx.moveTo(0, 90); ctx.bezierCurveTo(-60, 90, -130, 130, -150, 160); ctx.stroke();
  ctx.beginPath(); ctx.moveTo(0, 90); ctx.bezierCurveTo(60, 90, 130, 130, 150, 160); ctx.stroke();
  for (const fx of [-150, 150]) { ctx.beginPath(); ctx.arc(fx, 160, 20, 0, TAU); ctx.fillStyle = P.ink; ctx.fill(); }
  ink(7); for (let ci = 0; ci < 3; ci++) { ctx.beginPath(); ctx.arc(0, -170 - ci * 24, 14, 0, TAU); ctx.stroke(); }
  end();
}

export function chart(x, y, s = 1, o = {}) {
  // Bar chart — tracking numbers, rising/falling trend
  const { a = 1, t = 0, v = 0.6 } = o;
  at(x, y, s, 0, a);
  ctx.beginPath(); ctx.roundRect(-210, -200, 420, 350, 18);
  ctx.fillStyle = P.paper; ctx.fill(); ink(9); ctx.stroke();
  ink(7); ctx.beginPath(); ctx.moveTo(-160, -155); ctx.lineTo(-160, 110); ctx.lineTo(170, 110); ctx.stroke();
  const barData = [0.38, 0.52, 0.44, 0.68, v];
  const barCols = [P.tealLight, P.teal, P.tealLight, P.green, v > 0.5 ? P.green : P.red];
  const barW = 48, gap = 20, bx0 = -130;
  for (let i = 0; i < barData.length; i++) {
    const bh = barData[i] * 220, bx = bx0 + i * (barW + gap);
    ctx.beginPath(); ctx.roundRect(bx, 110 - bh, barW, bh, [6, 6, 0, 0]);
    ctx.fillStyle = barCols[i]; ctx.fill(); ink(6); ctx.stroke();
  }
  if (v > 0.65) {
    ctx.strokeStyle = P.green; ctx.lineWidth = 8; ctx.globalAlpha = 0.5 + 0.5 * Math.sin(t * 7);
    const bh = v * 220, bx = bx0 + 4 * (barW + gap);
    ctx.beginPath(); ctx.roundRect(bx - 4, 110 - bh - 4, barW + 8, bh + 8, 10); ctx.stroke(); ctx.globalAlpha = 1;
  }
  end();
}

export function compass(x, y, s = 1, o = {}) {
  // Compass with wandering needle — scattered focus, lack of direction
  const { a = 1, rot = 0, t = 0 } = o;
  at(x, y, s, rot, a);
  ctx.beginPath(); ctx.arc(0, -165, 28, 0, TAU); ink(9); ctx.stroke();
  ctx.beginPath(); ctx.arc(0, 0, 148, 0, TAU); ctx.fillStyle = P.paper; ctx.fill(); ink(11); ctx.stroke();
  ctx.beginPath(); ctx.arc(0, 0, 124, 0, TAU); ctx.fillStyle = '#FFFFFF'; ctx.fill(); ink(5); ctx.stroke();
  for (const [lx, ly, ch] of [[0, -96, 'N'], [96, 2, 'E'], [0, 100, 'S'], [-96, 2, 'W']]) {
    text(ch, lx, ly, 30, ch === 'N' ? P.red : P.ink, 'label');
  }
  const nAng = Math.sin(t * 4.7) * 1.15 + Math.cos(t * 2.3) * 0.55;
  ctx.save(); ctx.rotate(nAng);
  ctx.beginPath(); ctx.moveTo(0, -82); ctx.lineTo(18, 0); ctx.lineTo(-18, 0); ctx.closePath();
  ctx.fillStyle = P.red; ctx.fill(); ink(5); ctx.stroke();
  ctx.beginPath(); ctx.moveTo(0, 82); ctx.lineTo(18, 0); ctx.lineTo(-18, 0); ctx.closePath();
  ctx.fillStyle = P.ink; ctx.fill();
  ctx.beginPath(); ctx.arc(0, 0, 14, 0, TAU); ctx.fillStyle = P.kraft; ctx.fill(); ink(5); ctx.stroke();
  ctx.restore();
  end();
}

export function eye(x, y, s = 1, o = {}) {
  // Unblinking / blind-spot eye — overlooked chance, unseen reality
  const { a = 1, rot = 0, t = 0 } = o;
  at(x, y, s, rot, a);
  ctx.beginPath();
  ctx.moveTo(-185, 0); ctx.quadraticCurveTo(0, -138, 185, 0);
  ctx.quadraticCurveTo(0, 138, -185, 0); ctx.closePath();
  ctx.fillStyle = '#FFFFFF'; ctx.fill(); ink(11); ctx.stroke();
  const px = Math.sin(t * 2.4) * 18;
  ctx.save();
  ctx.beginPath(); ctx.moveTo(-185, 0); ctx.quadraticCurveTo(0, -138, 185, 0);
  ctx.quadraticCurveTo(0, 138, -185, 0); ctx.closePath(); ctx.clip();
  ctx.beginPath(); ctx.arc(px, 0, 68, 0, TAU); ctx.fillStyle = P.teal; ctx.fill(); ink(8); ctx.stroke();
  ctx.beginPath(); ctx.arc(px, 0, 32, 0, TAU); ctx.fillStyle = P.ink; ctx.fill();
  ctx.beginPath(); ctx.arc(px - 18, -18, 13, 0, TAU); ctx.fillStyle = '#FFFFFF'; ctx.fill();
  ctx.restore();
  end();
}

// ─────────── NEW PROPS batch 4: visual storytelling props ───────────

export function axe(x, y, s = 1, o = {}) {
  // Woodcutter axe + log — physical hourly labor, manual grind
  const { a = 1, rot = -0.22, t = 0 } = o;
  at(x, y, s, rot + Math.sin(t * 4.5) * 0.08, a);
  // wooden handle
  ctx.beginPath(); ctx.roundRect(-18, -90, 36, 270, 14);
  ctx.fillStyle = P.kraftDark; ctx.fill(); ink(9); ctx.stroke();
  // handle grip stripe
  ctx.beginPath(); ctx.roundRect(-18, 120, 36, 48, [0, 0, 14, 14]);
  ctx.fillStyle = P.red; ctx.fill(); ink(7); ctx.stroke();
  // steel axe head
  ctx.beginPath();
  ctx.moveTo(-25, -135); ctx.lineTo(120, -175);
  ctx.quadraticCurveTo(155, -80, 118, 10);
  ctx.lineTo(-25, -35); ctx.closePath();
  ctx.fillStyle = P.paper; ctx.fill(); ink(10); ctx.stroke();
  // sharp blade edge
  ctx.beginPath();
  ctx.moveTo(96, -168); ctx.lineTo(120, -175);
  ctx.quadraticCurveTo(155, -80, 118, 10);
  ctx.lineTo(94, 2); ctx.quadraticCurveTo(122, -80, 96, -168);
  ctx.fillStyle = P.tealLight; ctx.fill();
  end();
}

export function chain(x, y, s = 1, o = {}) {
  // Heavy chain links — trapped, tied to hours/paycheck
  const { a = 1, rot = -0.15, t = 0 } = o;
  at(x, y, s, rot + Math.sin(t * 2.5) * 0.04, a);
  for (let i = -1; i <= 1; i++) {
    ctx.save(); ctx.translate(i * 92, (i % 2) * 8); ctx.rotate(i === 0 ? 0.3 : -0.15);
    ctx.beginPath(); ctx.roundRect(-72, -44, 144, 88, 44);
    ctx.lineWidth = 24; ctx.strokeStyle = P.ink; ctx.stroke();
    ctx.lineWidth = 10; ctx.strokeStyle = i === 0 ? P.kraft : P.paper; ctx.stroke();
    ctx.restore();
  }
  end();
}

export function bed(x, y, s = 1, o = {}) {
  // Bed with pillow & sleeping/sick crescent moon — resting, sick day, off the clock
  const { a = 1, t = 0 } = o;
  at(x, y, s, 0, a);
  // headboard & footboard legs
  ink(11);
  ctx.beginPath(); ctx.moveTo(-185, -110); ctx.lineTo(-185, 130); ctx.moveTo(185, -30); ctx.lineTo(185, 130); ctx.stroke();
  // mattress
  ctx.beginPath(); ctx.roundRect(-185, 10, 370, 74, 14);
  ctx.fillStyle = P.paper; ctx.fill(); ink(9); ctx.stroke();
  // blanket
  ctx.beginPath(); ctx.roundRect(-75, -10, 260, 94, [18, 18, 14, 14]);
  ctx.fillStyle = P.teal; ctx.fill(); ink(9); ctx.stroke();
  // pillow
  ctx.beginPath(); ctx.roundRect(-170, -26, 86, 44, 16);
  ctx.fillStyle = '#FFFFFF'; ctx.fill(); ink(7); ctx.stroke();
  // floating Zzz
  const zy = Math.sin(t * 3.5) * 10;
  text('Z', -40, -90 + zy, 44, P.ink);
  text('z', 15, -132 + zy * 0.7, 34, P.kraftDark);
  text('z', 55, -162 + zy * 0.4, 24, P.kraftDark);
  end();
}

export function wall(x, y, s = 1, o = {}) {
  // Brick wall + blocked arrow — hard limit, income ceiling
  const { a = 1, rot = 0 } = o;
  at(x, y, s, rot, a);
  ctx.beginPath(); ctx.roundRect(-190, -140, 380, 280, 14);
  ctx.fillStyle = P.red; ctx.fill(); ink(10); ctx.stroke();
  // mortar lines
  ctx.strokeStyle = P.paper; ctx.lineWidth = 6;
  for (let row = 0; row < 4; row++) {
    const ry = -140 + (row + 1) * 56;
    if (row < 3) { ctx.beginPath(); ctx.moveTo(-186, ry); ctx.lineTo(186, ry); ctx.stroke(); }
    const off = (row % 2) * 48;
    for (let bx = -130 + off; bx < 160; bx += 96) {
      ctx.beginPath(); ctx.moveTo(bx, -140 + row * 56); ctx.lineTo(bx, -140 + (row + 1) * 56); ctx.stroke();
    }
  }
  ctx.beginPath(); ctx.roundRect(-190, -140, 380, 280, 14); ink(10); ctx.stroke();
  end();
}

export function laptop(x, y, s = 1, o = {}) {
  // Open laptop with glowing code bars — software/app built once
  const { a = 1, rot = -0.04, t = 0 } = o;
  at(x, y, s, rot, a);
  // screen lid
  ctx.beginPath(); ctx.roundRect(-180, -170, 360, 230, 18);
  ctx.fillStyle = P.ink; ctx.fill(); ink(9); ctx.stroke();
  ctx.beginPath(); ctx.roundRect(-156, -146, 312, 182, 8);
  ctx.fillStyle = P.paper; ctx.fill();
  // code / UI bars
  const cols = [P.teal, P.kraft, P.green, P.tealLight];
  const widths = [170, 220, 140, 195];
  for (let i = 0; i < 4; i++) {
    const pulse = i === 2 ? Math.sin(t * 6) * 14 : 0;
    ctx.beginPath(); ctx.roundRect(-130, -118 + i * 38, widths[i] + pulse, 20, 6);
    ctx.fillStyle = cols[i]; ctx.fill();
  }
  // keyboard base
  ctx.beginPath(); ctx.moveTo(-180, 60); ctx.lineTo(180, 60); ctx.lineTo(225, 130); ctx.lineTo(-225, 130); ctx.closePath();
  ctx.fillStyle = P.white; ctx.fill(); ink(10); ctx.stroke();
  ctx.beginPath(); ctx.roundRect(-55, 92, 110, 22, 6); ctx.fillStyle = P.kraftLight; ctx.fill(); ink(5); ctx.stroke();
  end();
}

export function moonCoins(x, y, s = 1, o = {}) {
  // Crescent moon + floating gold coins — earning while sleeping
  const { a = 1, t = 0 } = o;
  at(x, y, s, 0, a);
  // dark night badge disc behind moon
  ctx.beginPath(); ctx.arc(0, -10, 175, 0, TAU);
  ctx.fillStyle = P.ink; ctx.fill(); ink(9); ctx.stroke();
  // glowing crescent moon
  ctx.save();
  ctx.beginPath(); ctx.arc(-18, -22, 92, 0.45, Math.PI * 1.65);
  ctx.arc(28, -42, 74, Math.PI * 1.55, 0.55, true);
  ctx.closePath();
  ctx.fillStyle = P.kraftLight; ctx.fill();
  ctx.restore();
  // floating animated $ coins
  for (let i = 0; i < 3; i++) {
    const cx = 42 + i * 44, cy = 48 - i * 48 + Math.sin(t * 4.5 + i * 1.4) * 10;
    at(cx, cy, 0.44, 0, 1);
    ctx.beginPath(); ctx.arc(0, 0, 74, 0, TAU); ctx.fillStyle = P.kraft; ctx.fill(); ink(7); ctx.stroke();
    text('$', 0, 5, 72, P.ink, 'label');
    end();
  }
  end();
}

// ─────────── NEW PROPS batch 5: $5,000/hr speaker story ───────────

export function trashCan(x, y, s = 1, o = {}) {
  // Editorial trash bin with popped lid — discarding low-value hassle
  const { a = 1, rot = -0.04, t = 0 } = o;
  at(x, y, s, rot, a);
  // bin body (tapered trapezoid)
  ctx.beginPath();
  ctx.moveTo(-128, -95); ctx.lineTo(128, -95);
  ctx.lineTo(104, 175); ctx.lineTo(-104, 175); ctx.closePath();
  ctx.fillStyle = P.teal; ctx.fill(); ink(10); ctx.stroke();
  // vertical ribs
  ink(6);
  for (const rx of [-52, 0, 52]) {
    ctx.beginPath(); ctx.moveTo(rx, -60); ctx.lineTo(rx * 0.85, 145); ctx.stroke();
  }
  // rim band
  ctx.beginPath(); ctx.roundRect(-142, -118, 284, 34, 10);
  ctx.fillStyle = P.paper; ctx.fill(); ink(9); ctx.stroke();
  // tilted popped lid
  ctx.save(); ctx.translate(-14, -152); ctx.rotate(-0.24 + Math.sin(t * 3.2) * 0.04);
  ctx.beginPath(); ctx.roundRect(-138, -16, 276, 30, 10);
  ctx.fillStyle = P.kraft; ctx.fill(); ink(9); ctx.stroke();
  ctx.beginPath(); ctx.roundRect(-34, -44, 68, 28, 8);
  ctx.fillStyle = P.paper; ctx.fill(); ink(8); ctx.stroke();
  ctx.restore();
  end();
}

export function speaker(x, y, s = 1, o = {}) {
  // Broken speaker with red crack & buzz sparks — defective item
  const { a = 1, rot = 0.04, t = 0 } = o;
  at(x + Math.sin(t * 28) * 1.5, y, s, rot, a);
  // cabinet
  ctx.beginPath(); ctx.roundRect(-140, -195, 280, 390, 22);
  ctx.fillStyle = P.ink; ctx.fill(); ink(10); ctx.stroke();
  ctx.beginPath(); ctx.roundRect(-118, -173, 236, 346, 14);
  ctx.fillStyle = P.paper; ctx.fill(); ink(7); ctx.stroke();
  // tweeter (top)
  ctx.beginPath(); ctx.arc(0, -104, 36, 0, TAU);
  ctx.fillStyle = P.tealLight; ctx.fill(); ink(7); ctx.stroke();
  ctx.beginPath(); ctx.arc(0, -104, 14, 0, TAU);
  ctx.fillStyle = P.ink; ctx.fill();
  // woofer (bottom)
  ctx.beginPath(); ctx.arc(0, 46, 86, 0, TAU);
  ctx.fillStyle = P.kraftLight; ctx.fill(); ink(8); ctx.stroke();
  ctx.beginPath(); ctx.arc(0, 46, 46, 0, TAU);
  ctx.fillStyle = P.ink; ctx.fill();
  // jagged red crack + buzz marks to show broken
  ctx.strokeStyle = P.red; ctx.lineWidth = 10; ctx.lineCap = 'round'; ctx.lineJoin = 'round';
  ctx.beginPath();
  ctx.moveTo(-42, -18); ctx.lineTo(8, 24); ctx.lineTo(-18, 56); ctx.lineTo(44, 108);
  ctx.stroke();
  ctx.lineWidth = 7;
  ctx.beginPath();
  ctx.moveTo(156, -90); ctx.lineTo(186, -110);
  ctx.moveTo(162, -55); ctx.lineTo(198, -55);
  ctx.moveTo(156, -20); ctx.lineTo(186, 0);
  ctx.stroke();
  end();
}

// ─────────── NEW PROPS batch 6: Black Friday story ───────────

export function bags(x, y, s = 1, o = {}) {
  // Pile of shopping bags — Black Friday overspend, impulse buys
  const { a = 1, rot = -0.03, t = 0, label = '' } = o;
  at(x, y, s, rot, a);
  // back bag (green)
  ctx.save(); ctx.translate(-60, 10); ctx.rotate(-0.08);
  ctx.beginPath(); ctx.roundRect(-75, -100, 150, 200, 14);
  ctx.fillStyle = P.green; ctx.fill(); ink(9); ctx.stroke();
  // handle
  ctx.beginPath(); ctx.arc(0, -100, 42, Math.PI, 0); ctx.lineWidth = 10; ctx.strokeStyle = P.ink; ctx.stroke();
  ctx.restore();
  // front bag (kraft/gold)
  ctx.save(); ctx.translate(50, 30); ctx.rotate(0.06);
  ctx.beginPath(); ctx.roundRect(-82, -110, 164, 215, 14);
  ctx.fillStyle = P.kraft; ctx.fill(); ink(9); ctx.stroke();
  if (label) {
    const bagTxt = String(label).trim();
    const bFit = Math.min(1, 136 / Math.max(1, textW(bagTxt, 40, 'label')));
    ctx.beginPath(); ctx.roundRect(-68, -28, 136, 58, 10); fillStroke(P.paper, 5);
    text(bagTxt, 0, 2, 40 * bFit, P.red, 'label');
  } else {
    text('$', 0, 0, 90, P.ink, 'label');
  }
  // handle
  ctx.beginPath(); ctx.arc(0, -110, 48, Math.PI, 0); ctx.lineWidth = 10; ctx.strokeStyle = P.ink; ctx.stroke();
  ctx.restore();
  // small side bag (red)
  ctx.save(); ctx.translate(-130, 55); ctx.rotate(0.12);
  ctx.beginPath(); ctx.roundRect(-45, -68, 90, 130, 10);
  ctx.fillStyle = P.red; ctx.fill(); ink(7); ctx.stroke();
  ctx.beginPath(); ctx.arc(0, -68, 28, Math.PI, 0); ctx.lineWidth = 8; ctx.strokeStyle = P.ink; ctx.stroke();
  ctx.restore();
  // floating price tags (animated)
  const ty = Math.sin(t * 3.8) * 8;
  ctx.save(); ctx.translate(120, -80 + ty); ctx.rotate(0.3);
  ctx.beginPath(); ctx.roundRect(-28, -18, 56, 36, 8);
  ctx.fillStyle = P.paper; ctx.fill(); ink(5); ctx.stroke();
  text('%', 0, 1, 28, P.red, 'label');
  ctx.restore();
  end();
}

export function slashTag(x, y, s = 1, o = {}) {
  // Dynamic crossed-out price tag: pass "OLD|NEW" in label (e.g. "$300|$120"), or "50% OFF"
  const { a = 1, rot = -0.08, t = 0, label = '' } = o;
  at(x, y, s, rot, a);
  let oldTxt = 'BEFORE', newTxt = 'COST';
  if (label && label.includes('|')) {
    const parts = label.split('|');
    oldTxt = parts[0].trim() || 'WAS';
    newTxt = parts[1].trim() || 'NOW';
  } else if (label) {
    oldTxt = 'PRICE';
    newTxt = label.trim();
  }
  // hanging string + tag body
  ctx.beginPath(); ctx.moveTo(-132, 0); ctx.bezierCurveTo(-205, -55, -240, -35, -260, -110); ink(6); ctx.stroke();
  ctx.beginPath();
  ctx.moveTo(-185, 0); ctx.lineTo(-125, -135); ctx.lineTo(185, -135); ctx.lineTo(185, 135); ctx.lineTo(-125, 135);
  ctx.closePath();
  fillStroke(P.kraft, 10);
  // eyelet hole
  ctx.beginPath(); ctx.arc(-125, 0, 16, 0, TAU); ctx.fillStyle = P.paper; ctx.fill(); ink(7); ctx.stroke();
  // top inflated price + bold red slash across it
  const oldFit = Math.min(1, 170 / Math.max(1, textW(oldTxt, 68, 'label')));
  text(oldTxt, 38, -56, 68 * oldFit, P.ink, 'label');
  const slashP = clamp(t * 3.5, 0.35, 1);
  ctx.strokeStyle = P.red; ctx.lineWidth = 14; ctx.lineCap = 'round';
  ctx.beginPath(); ctx.moveTo(-48, -24); ctx.lineTo(lerp(-48, 124, slashP), lerp(-24, -88, slashP)); ctx.stroke();
  // bottom red discount/price badge
  ctx.beginPath(); ctx.roundRect(-80, 14, 240, 88, 14);
  ctx.fillStyle = P.red; ctx.fill(); ink(7); ctx.stroke();
  const newFit = Math.min(1, 210 / Math.max(1, textW(newTxt, 50, 'label')));
  text(newTxt, 40, 60, 50 * newFit, P.white, 'label');
  end();
}

// ── Batch 7: Abstract-Modernist Jam Choice Overload Props ──────────────────────
export function store24(x, y, s = 1, o = {}) {
  const { a = 1, rot = -0.03, t = 0 } = o;
  at(x, y, s, rot, a);
  ctx.beginPath(); ctx.roundRect(-165, -135, 330, 270, 26); fillStroke(P.paper, 9);
  // modernist awning stripe
  ctx.beginPath(); ctx.roundRect(-165, -135, 330, 64, [26, 26, 0, 0]); fillStroke(P.teal, 8);
  text('24 FLAVORS', 0, -101, 36, P.white, 'label');
  // 24 tiny geometric flavor dots
  for (let r = 0; r < 3; r++) for (let c = 0; c < 8; c++) {
    ctx.beginPath(); ctx.arc(-112 + c * 32, -26 + r * 30, 9, 0, TAU);
    ctx.fillStyle = (r + c) % 3 === 0 ? P.kraft : (r + c) % 3 === 1 ? P.tealLight : P.red;
    ctx.fill();
  }
  // flat "$0 SALES" counter bar
  ctx.beginPath(); ctx.roundRect(-120, 62, 240, 52, 12); fillStroke(P.red, 6);
  text('$0 SALES', 0, 90, 34, P.white, 'label');
  end();
}

export function tastingTable(x, y, s = 1, o = {}) {
  const { a = 1, rot = 0.04, t = 0 } = o;
  at(x, y, s, rot, a);
  // modernist angled counter + 3 miniature tasting cups
  ctx.beginPath(); ctx.roundRect(-175, -10, 350, 48, 12); fillStroke(P.kraft, 8);
  ctx.beginPath(); ctx.moveTo(-135, 38); ctx.lineTo(-135, 130); ctx.moveTo(135, 38); ctx.lineTo(135, 130); ink(10); ctx.stroke();
  for (let k = -1; k <= 1; k++) {
    const bob = Math.sin(t * 3 + k) * 5;
    ctx.beginPath(); ctx.roundRect(k * 95 - 26, -75 + bob, 52, 62, 10); fillStroke(k === 0 ? P.red : P.tealLight, 6);
    ctx.beginPath(); ctx.roundRect(k * 95 - 30, -86 + bob, 60, 16, 6); fillStroke(P.kraftLight, 5);
  }
  end();
}

export function jars24(x, y, s = 1, o = {}) {
  const { a = 1, rot = -0.02, t = 0 } = o;
  at(x, y, s, rot, a);
  ctx.beginPath(); ctx.roundRect(-175, -145, 350, 290, 20); fillStroke(P.paper, 8);
  const cols = [P.red, P.kraft, P.teal, P.green];
  for (let r = 0; r < 4; r++) for (let c = 0; c < 6; c++) {
    const px = -125 + c * 50, py = -96 + r * 62;
    const pulse = Math.sin(t * 4 + r * 0.7 + c) * 2;
    ctx.beginPath(); ctx.roundRect(px - 16, py - 20 + pulse, 32, 42, 7);
    ctx.fillStyle = cols[(r + c) % cols.length]; ctx.fill(); ink(4); ctx.stroke();
    ctx.beginPath(); ctx.roundRect(px - 12, py - 26 + pulse, 24, 8, 3);
    ctx.fillStyle = P.kraftLight; ctx.fill(); ctx.stroke();
  }
  end();
}

export function mazeBrain(x, y, s = 1, o = {}) {
  const { a = 1, rot = 0.03, t = 0 } = o;
  at(x, y, s, rot, a);
  ctx.beginPath(); ctx.arc(0, 0, 145, 0, TAU); fillStroke(P.tealLight, 9);
  // modernist tangled geometric maze lines
  ctx.strokeStyle = P.ink; ctx.lineWidth = 7; ctx.lineCap = 'round';
  for (let k = 0; k < 6; k++) {
    const ang = k * (TAU / 6) + Math.sin(t * 2.5 + k) * 0.15;
    ctx.beginPath(); ctx.moveTo(Math.cos(ang) * 32, Math.sin(ang) * 32);
    ctx.lineTo(Math.cos(ang + 0.5) * 115, Math.sin(ang + 0.5) * 115); ctx.stroke();
  }
  ctx.beginPath(); ctx.arc(0, 0, 44, 0, TAU); fillStroke(P.red, 7);
  text('?', 0, 3, 52, P.white, 'label');
  end();
}

export function spoonDoubt(x, y, s = 1, o = {}) {
  const { a = 1, rot = 0, t = 0 } = o;
  const tilt = Math.sin(t * 3.4) * 0.18;
  at(x, y, s, rot + tilt, a);
  // modernist balance beam + tasting spoon
  ctx.beginPath(); ctx.moveTo(-150, 0); ctx.lineTo(150, 0); ink(10); ctx.stroke();
  ctx.beginPath(); ctx.moveTo(0, 0); ctx.lineTo(-24, 110); ctx.lineTo(24, 110); ctx.closePath(); fillStroke(P.ink, 6);
  ctx.beginPath(); ctx.arc(-130, -34, 34, 0, TAU); fillStroke(P.kraft, 7);
  ctx.beginPath(); ctx.arc(130, -34, 34, 0, TAU); fillStroke(P.red, 7);
  text('VS', 0, -48, 34, P.ink, 'label');
  end();
}

export function frozenHands(x, y, s = 1, o = {}) {
  const { a = 1, rot = -0.04, t = 0 } = o;
  at(x, y, s, rot, a);
  ctx.beginPath(); ctx.arc(0, 0, 140, 0, TAU); fillStroke(P.paper, 9);
  ctx.beginPath(); ctx.arc(0, 0, 114, 0, TAU); ctx.strokeStyle = P.red; ctx.lineWidth = 10; ctx.setLineDash([18, 12]); ctx.stroke(); ctx.setLineDash([]);
  // clock hands locked at 12 & 3
  const ang = t * 4;
  ctx.beginPath(); ctx.moveTo(0, 0); ctx.lineTo(0, -82); ctx.moveTo(0, 0); ctx.lineTo(Math.cos(ang) * 65, Math.sin(ang) * 65); ink(9); ctx.stroke();
  ctx.beginPath(); ctx.roundRect(-78, 36, 156, 54, 12); fillStroke(P.ink, 6);
  text('LOCKED', 0, 64, 30, P.kraft, 'label');
  end();
}

export function exitThree(x, y, s = 1, o = {}) {
  const { a = 1, rot = 0.02, t = 0 } = o;
  at(x, y, s, rot, a);
  ctx.beginPath(); ctx.roundRect(-155, -135, 310, 270, 24); fillStroke(P.paper, 9);
  // red 3% crisis arc
  ctx.beginPath(); ctx.arc(0, -15, 92, 0, TAU); ctx.strokeStyle = '#DDDCD8'; ctx.lineWidth = 22; ctx.stroke();
  ctx.beginPath(); ctx.arc(0, -15, 92, -Math.PI / 2, -Math.PI / 2 + 0.35); ctx.strokeStyle = P.red; ctx.lineWidth = 22; ctx.stroke();
  text('3%', 0, -12, 74, P.red, 'label');
  ctx.beginPath(); ctx.roundRect(-105, 76, 210, 42, 10); fillStroke(P.ink, 5);
  text('WALKED OUT', 0, 98, 24, P.white, 'label');
  end();
}

export function jars6(x, y, s = 1, o = {}) {
  const { a = 1, rot = -0.02, t = 0 } = o;
  at(x, y, s, rot, a);
  ctx.beginPath(); ctx.roundRect(-170, -135, 340, 270, 24); fillStroke(P.paper, 9);
  for (let r = 0; r < 2; r++) for (let c = 0; c < 3; c++) {
    const px = -92 + c * 92, py = -42 + r * 92;
    const pop = 1 + Math.sin(t * 3 + c) * 0.04;
    ctx.save(); ctx.translate(px, py); ctx.scale(pop, pop);
    ctx.beginPath(); ctx.roundRect(-28, -32, 56, 66, 12); fillStroke(P.kraft, 7);
    ctx.beginPath(); ctx.roundRect(-22, -42, 44, 14, 5); fillStroke(P.green, 5);
    ctx.restore();
  }
  end();
}

export function sales10x(x, y, s = 1, o = {}) {
  const { a = 1, rot = -0.03, t = 0 } = o;
  at(x, y, s, rot, a);
  ctx.beginPath(); ctx.roundRect(-165, -140, 330, 280, 24); fillStroke(P.paper, 9);
  // small 1x bar vs tall 10x bar
  ctx.beginPath(); ctx.roundRect(-110, 62, 64, 48, 8); fillStroke(P.red, 6);
  const h10 = lerp(90, 195, clamp(t * 2, 0.3, 1));
  ctx.beginPath(); ctx.roundRect(22, 110 - h10, 82, h10, 10); fillStroke(P.green, 7);
  text('10X', 63, 110 - h10 - 28, 46, P.greenDeep, 'label');
  end();
}

export function focusPrism(x, y, s = 1, o = {}) {
  const { a = 1, rot = 0, t = 0 } = o;
  at(x, y, s, rot, a);
  // modernist triangle prism concentrating noisy lines into 1 beam
  ctx.beginPath(); ctx.moveTo(-20, -125); ctx.lineTo(120, 110); ctx.lineTo(-140, 110); ctx.closePath();
  fillStroke(P.tealLight, 9);
  ctx.strokeStyle = P.kraft; ctx.lineWidth = 10; ctx.lineCap = 'round';
  ctx.beginPath(); ctx.moveTo(45, 0); ctx.lineTo(175, 0); ctx.stroke();
  const pulse = 18 + Math.sin(t * 5) * 4;
  ctx.beginPath(); ctx.arc(175, 0, pulse, 0, TAU); fillStroke(P.kraft, 6);
  end();
}

export function cookie(x, y, s = 1, o = {}) {
  const { a = 1, rot = 0, t = 0, label = '' } = o;
  at(x, y, s, rot, a);
  const b = Math.sin(t * 3.5) * 3;
  // Golden baked chocolate-chip cookie with scalloped organic rim and FREE badge option
  ctx.beginPath();
  for (let i = 0; i <= 20; i++) {
    const ang = (i / 20) * TAU;
    const rad = 112 + Math.sin(ang * 5) * 5 + Math.cos(ang * 3) * 3;
    const px = Math.cos(ang) * rad;
    const py = Math.sin(ang) * rad + b;
    i === 0 ? ctx.moveTo(px, py) : ctx.lineTo(px, py);
  }
  ctx.closePath();
  fillStroke(P.kraft, 9);
  // Inner warm crumb highlight arc
  ctx.strokeStyle = P.kraftLight; ctx.lineWidth = 6; ctx.lineCap = 'round';
  ctx.beginPath(); ctx.arc(0, b, 84, -2.5, -0.7); ctx.stroke();
  // Chocolate chips
  const chips = [[-42, -38, 15], [32, -46, 13], [-10, -4, 17], [50, 16, 14], [-52, 34, 14], [14, 52, 16], [6, -68, 11]];
  ctx.fillStyle = P.ink;
  for (const [cx, cy, cr] of chips) {
    ctx.beginPath(); ctx.ellipse(cx, cy + b, cr, cr * 0.82, 0.3, 0, TAU); ctx.fill();
  }
  if (label) {
    ctx.save(); ctx.translate(64, -76 + b); ctx.rotate(0.18);
    ctx.beginPath(); ctx.roundRect(-56, -24, 112, 48, 12); fillStroke(P.red, 6);
    text(label, 0, 2, 30, P.paper, 'label');
    ctx.restore();
  }
  end();
}

export function bakery(x, y, s = 1, o = {}) {
  const { a = 1, rot = 0, t = 0 } = o;
  at(x, y, s, rot, a);
  const w = Math.sin(t * 2.5) * 2;
  // Kraft bakery pastry bag + striped awning banner + protruding baguette
  ctx.save(); ctx.translate(-38, -78); ctx.rotate(-0.26);
  ctx.beginPath(); ctx.roundRect(-22, -62, 44, 108, 20); fillStroke(P.kraft, 8);
  ctx.strokeStyle = P.ink; ctx.lineWidth = 5;
  for (const sy of [-34, -14, 6]) {
    ctx.beginPath(); ctx.moveTo(-12, sy - 4); ctx.lineTo(12, sy + 6); ctx.stroke();
  }
  ctx.restore();
  // Croissant peeking out right side
  ctx.save(); ctx.translate(46, -66 + w); ctx.rotate(0.32);
  ctx.beginPath(); ctx.ellipse(0, 0, 34, 20, 0, 0, TAU); fillStroke(P.kraftDark, 7);
  ctx.restore();
  // Folded paper bag body
  ctx.beginPath();
  ctx.moveTo(-88, -56); ctx.lineTo(88, -56); ctx.lineTo(98, 116); ctx.lineTo(-98, 116); ctx.closePath();
  fillStroke(P.kraftLight, 9);
  // Zigzag bag top cuff
  ctx.beginPath();
  ctx.moveTo(-88, -56);
  for (let i = 0; i < 6; i++) {
    const sx = -88 + (i + 0.5) * (176 / 6);
    const ex = -88 + (i + 1) * (176 / 6);
    ctx.lineTo(sx, -38); ctx.lineTo(ex, -56);
  }
  ctx.strokeStyle = P.ink; ctx.lineWidth = 7; ctx.lineJoin = 'round'; ctx.stroke();
  // Center bakery emblem
  ctx.beginPath(); ctx.roundRect(-56, 2, 112, 46, 10); fillStroke(P.red, 6);
  text('BAKERY', 0, 26, 24, P.paper, 'label');
  end();
}

export function bakeryHaul(x, y, s = 1, o = {}) {
  const { a = 1, rot = 0, t = 0 } = o;
  at(x, y, s, rot, a);
  const st = Math.sin(t * 4) * 5;
  // Takeout tray with tall coffee cup + frosted cake slice + bread loaf
  // Tall coffee cup on left
  ctx.beginPath();
  ctx.moveTo(-102, -48); ctx.lineTo(-34, -48); ctx.lineTo(-42, 74); ctx.lineTo(-94, 74); ctx.closePath();
  fillStroke(P.paper, 8);
  ctx.beginPath(); ctx.roundRect(-97, -14, 58, 36, 6); fillStroke(P.kraft, 6);
  ctx.beginPath(); ctx.roundRect(-108, -66, 80, 20, 8); fillStroke(P.ink, 6);
  // Steam curls above cup
  ctx.strokeStyle = P.ink; ctx.lineWidth = 5; ctx.lineCap = 'round';
  ctx.beginPath(); ctx.moveTo(-78, -78); ctx.quadraticCurveTo(-88 + st, -98, -74, -116); ctx.stroke();
  ctx.beginPath(); ctx.moveTo(-54, -78); ctx.quadraticCurveTo(-44 + st, -96, -58, -112); ctx.stroke();
  // Layered cake wedge on right
  ctx.beginPath();
  ctx.moveTo(4, 18); ctx.lineTo(106, -18); ctx.lineTo(106, 74); ctx.lineTo(4, 74); ctx.closePath();
  fillStroke(P.kraft, 8);
  ctx.beginPath(); ctx.moveTo(4, 42); ctx.lineTo(106, 22); ctx.strokeStyle = P.red; ctx.lineWidth = 9; ctx.stroke();
  // Icing top wedge
  ctx.beginPath();
  ctx.moveTo(4, 18); ctx.lineTo(106, -18); ctx.lineTo(74, -52); ctx.closePath();
  fillStroke(P.kraftLight, 7);
  // Cherry on cake
  ctx.beginPath(); ctx.arc(62, -44, 12, 0, TAU); fillStroke(P.red, 5);
  // Serving tray base
  ctx.beginPath(); ctx.roundRect(-120, 74, 240, 26, 12); fillStroke(P.ink, 7);
  end();
}

export function ticket(x, y, s = 1, o = {}) {
  const { a = 1, rot = -0.08, t = 0, label = '$200' } = o;
  at(x, y, s, rot + Math.sin(t * 2.5) * 0.03, a);
  ctx.beginPath(); ctx.roundRect(-145, -72, 290, 144, 14); fillStroke(P.kraft, 9);
  for (const sx of [-145, 145]) {
    ctx.beginPath(); ctx.arc(sx, 0, 22, 0, TAU); ctx.fillStyle = P.paper; ctx.fill(); ink(7); ctx.stroke();
  }
  ctx.setLineDash([10, 10]); ctx.strokeStyle = P.ink; ctx.lineWidth = 5;
  ctx.beginPath(); ctx.moveTo(54, -64); ctx.lineTo(54, 64); ctx.stroke(); ctx.setLineDash([]);
  text('ADMIT ONE', -44, -28, 22, P.ink, 'label');
  text(label || '$200', -44, 24, 52, P.red, 'display');
  text('NO REFUND', 98, 0, 16, P.ink, 'label');
  end();
}

export function theaterSeat(x, y, s = 1, o = {}) {
  const { a = 1, rot = 0, t = 0 } = o;
  at(x, y, s, rot, a);
  const w = Math.sin(t * 3) * 3;
  ctx.beginPath(); ctx.roundRect(-92, -118 + w, 184, 134, 24); fillStroke(P.red, 9);
  ctx.beginPath(); ctx.roundRect(-72, -98 + w, 144, 88, 14); fillStroke(P.redDark, 5);
  ctx.beginPath(); ctx.roundRect(-104, 14, 208, 48, 16); fillStroke(P.red, 9);
  for (const ax of [-122, 92]) {
    ctx.beginPath(); ctx.roundRect(ax, -16, 30, 88, 10); fillStroke(P.ink, 7);
  }
  ctx.beginPath(); ctx.roundRect(-64, 62, 26, 52, 6); fillStroke(P.ink, 7);
  ctx.beginPath(); ctx.roundRect(38, 62, 26, 52, 6); fillStroke(P.ink, 7);
  end();
}

export function jacket(x, y, s = 1, o = {}) {
  const { a = 1, rot = 0, t = 0, label = '' } = o;
  at(x, y, s, rot + Math.sin(t * 2.4) * 0.03, a);
  // Hanger hook + jacket body + lapels + pockets
  ink(8); ctx.beginPath(); ctx.arc(0, -118, 18, Math.PI, 0); ctx.lineTo(18, -96); ctx.stroke();
  ctx.beginPath(); ctx.moveTo(-88, -76); ctx.lineTo(0, -104); ctx.lineTo(88, -76); ctx.stroke();
  ctx.beginPath();
  ctx.moveTo(-78, -76); ctx.lineTo(-124, 52); ctx.lineTo(-86, 62); ctx.lineTo(-68, -14);
  ctx.lineTo(-68, 118); ctx.lineTo(68, 118); ctx.lineTo(68, -14); ctx.lineTo(86, 62);
  ctx.lineTo(124, 52); ctx.lineTo(78, -76); ctx.closePath();
  fillStroke(P.teal, 9);
  ctx.beginPath(); ctx.moveTo(-28, -76); ctx.lineTo(0, -14); ctx.lineTo(28, -76); ctx.closePath(); fillStroke(P.paper, 6);
  ctx.beginPath(); ctx.roundRect(-52, 42, 34, 40, 6); fillStroke(P.tealLight, 5);
  ctx.beginPath(); ctx.roundRect(18, 42, 34, 40, 6); fillStroke(P.tealLight, 5);
  if (label) {
    const jFit = Math.min(1, 102 / Math.max(1, textW(label, 28, 'label')));
    ctx.save(); ctx.translate(64, 4); ctx.rotate(0.14);
    ctx.beginPath(); ctx.roundRect(-56, -24, 112, 48, 10); fillStroke(P.red, 6);
    text(label, 0, 2, 28 * jFit, '#FFFFFF', 'label');
    ctx.restore();
  }
  end();
}

export function twoEnvelopes(x, y, s = 1, o = {}) {
  const { a = 1, rot = 0, t = 0 } = o;
  at(x, y, s, rot, a);
  const b = Math.sin(t * 3.5) * 4;
  // Left envelope (+$50 green/kraft)
  ctx.save(); ctx.translate(-74, -8 + b); ctx.rotate(-0.08);
  ctx.beginPath(); ctx.roundRect(-72, -52, 144, 104, 12); fillStroke(P.kraftLight, 8);
  ink(6); ctx.beginPath(); ctx.moveTo(-68, -46); ctx.lineTo(0, 8); ctx.lineTo(68, -46); ctx.stroke();
  text('+$50', 0, 26, 28, P.green, 'label');
  ctx.restore();
  // Right envelope (-$50 red)
  ctx.save(); ctx.translate(74, 12 - b); ctx.rotate(0.08);
  ctx.beginPath(); ctx.roundRect(-72, -52, 144, 104, 12); fillStroke(P.paper, 8);
  ink(6); ctx.beginPath(); ctx.moveTo(-68, -46); ctx.lineTo(0, 8); ctx.lineTo(68, -46); ctx.stroke();
  text('-$50', 0, 26, 28, P.red, 'label');
  ctx.restore();
  end();
}

export function holePocket(x, y, s = 1, o = {}) {
  const { a = 1, rot = 0, t = 0 } = o;
  at(x, y, s, rot, a);
  const drop = (t * 28) % 28;
  // Denim/suit pocket with torn bottom gap
  ctx.beginPath();
  ctx.moveTo(-92, -104); ctx.lineTo(92, -104); ctx.lineTo(84, 16);
  ctx.lineTo(24, 34); ctx.lineTo(6, 12); ctx.lineTo(-18, 36); ctx.lineTo(-84, 16); ctx.closePath();
  fillStroke(P.teal, 9);
  ctx.setLineDash([8, 8]); ctx.strokeStyle = P.paper; ctx.lineWidth = 4;
  ctx.beginPath(); ctx.moveTo(-76, -86); ctx.lineTo(76, -86); ctx.stroke(); ctx.setLineDash([]);
  // Falling $50 bill escaping through hole
  ctx.save(); ctx.translate(8, 64 + drop); ctx.rotate(0.16);
  ctx.beginPath(); ctx.roundRect(-58, -30, 116, 60, 8); fillStroke(P.bill, 7);
  text('$50', 0, 2, 30, P.greenDeep, 'display');
  ctx.restore();
  end();
}

export function cardReader(x, y, s = 1, o = {}) {
  const { a = 1, rot = 0, t = 0, label = 'TAP' } = o;
  at(x, y, s, rot, a);
  ctx.beginPath(); ctx.roundRect(-84, -124, 168, 248, 22); fillStroke(P.ink, 9);
  ctx.beginPath(); ctx.roundRect(-62, -100, 124, 88, 12); fillStroke(P.tealLight, 6);
  const crTxt = label || 'TAP';
  const crFit = Math.min(1, 108 / Math.max(1, textW(crTxt, 34, 'display')));
  text(crTxt, 0, -56, 34 * crFit, P.ink, 'display');
  // Contactless tap waves
  const wave = Math.sin(t * 5) * 0.15 + 0.85;
  ink(5);
  for (const r of [14, 26, 38]) {
    ctx.beginPath(); ctx.arc(78, -96, r * wave, -0.8, 0.8); ctx.stroke();
  }
  // Keypad grid
  for (let row = 0; row < 3; row++) {
    for (let col = 0; col < 3; col++) {
      ctx.beginPath(); ctx.roundRect(-48 + col * 36, 8 + row * 32, 24, 20, 4);
      ctx.fillStyle = row === 2 && col === 2 ? P.green : P.paper; ctx.fill();
    }
  }
  end();
}

export function twoBills(x, y, s = 1, o = {}) {
  const { a = 1, rot = 0, t = 0 } = o;
  at(x, y, s, rot, a);
  const w = Math.sin(t * 3) * 3;
  // Earned $100 bill (top-left, crisp)
  ctx.save(); ctx.translate(-24, -46 + w); ctx.rotate(-0.08);
  ctx.beginPath(); ctx.roundRect(-124, -52, 248, 104, 10); fillStroke(P.bill, 8);
  text('$100', -44, -4, 34, P.greenDeep, 'display');
  text('EARNED', 58, 0, 20, P.ink, 'label');
  ctx.restore();
  // Found $100 bill (bottom-right, kraft accent)
  ctx.save(); ctx.translate(28, 52 - w); ctx.rotate(0.08);
  ctx.beginPath(); ctx.roundRect(-124, -52, 248, 104, 10); fillStroke(P.kraftLight, 8);
  text('$100', -44, -4, 34, P.red, 'display');
  text('FOUND', 58, 0, 20, P.ink, 'label');
  ctx.restore();
  end();
}

export function chippedMug(x, y, s = 1, o = {}) {
  const { a = 1, rot = 0, t = 0, label = '$12' } = o;
  at(x, y, s, rot, a);
  const st = Math.sin(t * 4) * 5;
  // Handle on right with visible chip gap
  ink(9); ctx.beginPath(); ctx.arc(84, -8, 42, -1.3, 1.3); ctx.stroke();
  ctx.fillStyle = P.paper; ctx.beginPath(); ctx.arc(118, 8, 14, 0, TAU); ctx.fill();
  // Mug body
  ctx.beginPath(); ctx.roundRect(-84, -76, 168, 168, [12, 12, 34, 34]); fillStroke(P.kraftLight, 9);
  // Zigzag crack on mug
  ink(5); ctx.beginPath(); ctx.moveTo(28, -56); ctx.lineTo(14, -26); ctx.lineTo(34, -4); ctx.lineTo(18, 22); ctx.stroke();
  // Steam curls
  ctx.beginPath(); ctx.moveTo(-26, -92); ctx.quadraticCurveTo(-36 + st, -114, -22, -132); ctx.stroke();
  ctx.beginPath(); ctx.moveTo(20, -92); ctx.quadraticCurveTo(30 + st, -114, 16, -132); ctx.stroke();
  // Price badge
  ctx.beginPath(); ctx.roundRect(-52, -14, 104, 52, 10); fillStroke(P.red, 6);
  text(label || '$12', 0, 14, 32, P.paper, 'display');
  end();
}

export function sneakers(x, y, s = 1, o = {}) {
  const { a = 1, rot = -0.05, t = 0, label = '$90' } = o;
  at(x, y, s, rot + Math.sin(t * 3.5) * 0.03, a);
  // Crisp high-top sneaker silhouette + rubber sole + SALE tag
  ctx.beginPath();
  ctx.moveTo(-124, 48); ctx.lineTo(-104, -56); ctx.lineTo(-28, -72);
  ctx.lineTo(28, -14); ctx.lineTo(118, 8); ctx.lineTo(128, 48); ctx.closePath();
  fillStroke(P.red, 9);
  ctx.beginPath(); ctx.roundRect(-128, 48, 260, 34, 12); fillStroke(P.paper, 8);
  ink(6);
  for (let i = 0; i < 3; i++) {
    ctx.beginPath(); ctx.moveTo(-20 + i * 16, -34 + i * 12); ctx.lineTo(6 + i * 16, -42 + i * 12); ctx.stroke();
  }
  ctx.save(); ctx.translate(78, -68); ctx.rotate(0.16);
  ctx.beginPath(); ctx.roundRect(-48, -24, 96, 48, 10); fillStroke(P.kraft, 6);
  text(label || '$90', 0, 2, 28, P.ink, 'label');
  ctx.restore();
  end();
}

export function savingsJar(x, y, s = 1, o = {}) {
  const { a = 1, rot = 0, t = 0 } = o;
  at(x, y, s, rot, a);
  const pulse = Math.sin(t * 3) * 3;
  // Clear glass jar + kraft screw lid + coins settled low
  ctx.beginPath(); ctx.roundRect(-84, -68, 168, 184, 28); fillStroke(P.paper, 9);
  ctx.beginPath(); ctx.roundRect(-62, -104, 124, 38, 10); fillStroke(P.kraftDark, 8);
  for (const [cx, cy] of [[-38, 82], [0, 84], [38, 80], [-18, 58], [22, 60]]) {
    ctx.beginPath(); ctx.arc(cx, cy, 18, 0, TAU); fillStroke(P.kraft, 5);
  }
  text('SAVE', 0, -4 + pulse * 0.4, 34, P.green, 'display');
  end();
}

// ─────────── prop dispatcher: the director only ever calls K.prop(id, {...}) ───────────
// FULL PROP LIST — add new props here AND in director.js LEX + SIZE + style.lock.json:
// timer clock tag cart wallet phone alert calendar brain heart box coin bill meter
// receipt piggy card balance hourglass fire house handshake lock
// bulb target notepad question trap key anchor chart compass eye axe chain bed wall laptop moon_coins trash_can speaker bags slash_tag
export function prop(id, o = {}) {
  const { x = 540, y = 600, s = 1, a = 1, rot = 0, t = 0, label = '', v = 0.5, glow = 0, pulse = 0, strike = 0 } = o;
  const cool = o.cool ?? _depthState.cool;
  ctx.save();
  if (s >= 0.7 && o.contactShadow !== false) {
    const rx = 145 * s, ry = 20 * s, sy = y + 150 * s;
    ctx.save();
    ctx.globalAlpha *= a;
    ctx.fillStyle = `rgba(14, 24, 56, ${(0.14 + cool * 0.07).toFixed(3)})`;
    ctx.beginPath(); ctx.ellipse(x, sy, rx * 1.22, ry * 1.30, 0, 0, TAU); ctx.fill();
    ctx.fillStyle = `rgba(14, 24, 56, ${(0.25 + cool * 0.11).toFixed(3)})`;
    ctx.beginPath(); ctx.ellipse(x, sy, rx * 0.88, ry * 0.88, 0, 0, TAU); ctx.fill();
    ctx.restore();
  }
  ctx.shadowColor = `rgba(14, 24, 56, ${(0.28 + cool * 0.14).toFixed(3)})`;
  ctx.shadowBlur = 30 + cool * 6;
  ctx.shadowOffsetX = 12 + cool * 3;
  ctx.shadowOffsetY = 18 + cool * 4;
  switch (id) {
    case 'timer': timer(x, y, s, label || '00:59:59', { a, rot, pulse, cap: o.cap || 'TIME LEFT' }); break;
    case 'clock': clock(x, y, s, o.ang ?? t * 3, { a, rot }); break;
    case 'tag': tag(x, y, s, label || '', { a, rot: rot || -0.12, strike }); break;
    case 'cart': cart(x, y, s, { a, rot, items: o.items ?? 2, bounce: t, label }); break;
    case 'wallet': wallet(x, y, s, { a, rot, bills: 2 }); break;
    case 'phone': phone(x, y, s, label || 'ALERT', { a, rot, buzz: o.buzz || 0, t }); break;
    case 'alert': alertSign(x, y, s, { a, rot, shake: o.shake || 0 }); break;
    case 'calendar': calendar(x, y, s, o.num ?? '10', label || 'YEARS', { a, rot: rot || -0.05 }); break;
    case 'brain': brain(x, y, s, { a, rot, glow, t }); break;
    case 'heart': heart(x, y, s, { a, rot, beat: t }); break;
    case 'box': box(x, y, s, label || '?', { a, rot }); break;
    case 'coin': coins(x, y, s, 3, a); break;
    case 'bill': bill(x, y, s, rot || -0.1, a); break;
    case 'meter': meter(x, y, 420 * s, 64 * s, v, { a, label }); break;
    case 'receipt': receipt(x, y, s, { a, rot, label }); break;
    case 'piggy': piggy(x, y, s, { a, t }); break;
    case 'card': card(x, y, s, label || 'DEBT', { a, rot, col: P.teal }); break;
    case 'balance': balance(x, y, s, v - 0.5, { a }); break;
    case 'hourglass': hourglass(x, y, s, v, { a, rot, t }); break;
    case 'fire': fire(x, y, s, { a, t }); break;
    case 'house': house(x, y, s, { a, rot }); break;
    case 'handshake': handshake(x, y, s, { a, t }); break;
    case 'lock': lock(x, y, s, { a, rot, open: strike > 0, t }); break;
    case 'bulb': bulb(x, y, s, { a, t, glow: glow || (pulse > 0 ? pulse : 0.4) }); break;
    case 'target': target(x, y, s, { a, rot, t }); break;
    case 'notepad': notepad(x, y, s, { a, rot, label }); break;
    case 'question': question(x, y, s, { a, t }); break;
    case 'trap': trap(x, y, s, { a, t, sprung: strike > 0 }); break;
    case 'key': key(x, y, s, { a, rot, t }); break;
    case 'anchor': anchor(x, y, s, { a, t }); break;
    case 'chart': chart(x, y, s, { a, t, v }); break;
    case 'compass': compass(x, y, s, { a, rot, t }); break;
    case 'eye': eye(x, y, s, { a, rot, t }); break;
    case 'axe': axe(x, y, s, { a, rot, t }); break;
    case 'chain': chain(x, y, s, { a, rot, t }); break;
    case 'bed': bed(x, y, s, { a, t }); break;
    case 'wall': wall(x, y, s, { a, rot }); break;
    case 'laptop': laptop(x, y, s, { a, rot, t }); break;
    case 'moon_coins': moonCoins(x, y, s, { a, t }); break;
    case 'trash_can': trashCan(x, y, s, { a, rot, t }); break;
    case 'speaker': speaker(x, y, s, { a, rot, t }); break;
    case 'bags': bags(x, y, s, { a, rot, t, label }); break;
    case 'slash_tag': slashTag(x, y, s, { a, rot, t, label }); break;
    case 'store_24': store24(x, y, s, { a, rot, t }); break;
    case 'tasting_table': tastingTable(x, y, s, { a, rot, t }); break;
    case 'jars_24': jars24(x, y, s, { a, rot, t }); break;
    case 'maze_brain': mazeBrain(x, y, s, { a, rot, t }); break;
    case 'spoon_doubt': spoonDoubt(x, y, s, { a, rot, t }); break;
    case 'frozen_hands': frozenHands(x, y, s, { a, rot, t }); break;
    case 'exit_three': exitThree(x, y, s, { a, rot, t }); break;
    case 'jars_6': jars6(x, y, s, { a, rot, t }); break;
    case 'sales_10x': sales10x(x, y, s, { a, rot, t }); break;
    case 'focus_prism': focusPrism(x, y, s, { a, rot, t }); break;
    case 'cookie': cookie(x, y, s, { a, rot, t, label: label || '' }); break;
    case 'bakery': bakery(x, y, s, { a, rot, t }); break;
    case 'bakery_haul': bakeryHaul(x, y, s, { a, rot, t }); break;
    case 'ticket': ticket(x, y, s, { a, rot, t, label: label || '$200' }); break;
    case 'theater_seat': theaterSeat(x, y, s, { a, rot, t }); break;
    case 'jacket': jacket(x, y, s, { a, rot, t, label }); break;
    case 'two_envelopes': twoEnvelopes(x, y, s, { a, rot, t }); break;
    case 'hole_pocket': holePocket(x, y, s, { a, rot, t }); break;
    case 'card_reader': cardReader(x, y, s, { a, rot, t, label: label || 'TAP' }); break;
    case 'two_bills': twoBills(x, y, s, { a, rot, t }); break;
    case 'chipped_mug': chippedMug(x, y, s, { a, rot, t, label: label || '$12' }); break;
    case 'sneakers': sneakers(x, y, s, { a, rot, t, label: label || '$90' }); break;
    case 'savings_jar': savingsJar(x, y, s, { a, rot, t }); break;
    default: coin(x, y, s, rot, a); break;
  }
  ctx.restore();
}

// â”€â”€â”€â”€â”€â”€â”€â”€â”€ outro badge: the user's logo as a small taped card â”€â”€â”€â”€â”€â”€â”€â”€â”€
export function badge(x, y, s = 1, rot = -0.05, a = 1) {
  if (!A.logo) { at(x, y, s, rot, a); ctx.beginPath(); ctx.roundRect(-190, -150, 380, 300, 10); fillStroke(P.kraft, 8); text('POCKET', 0, -20, 90, P.green); text('RULES', 0, 70, 70, P.teal); end(); return; }
  const w = 400, h = w * A.logo.height / A.logo.width; at(x, y, s, rot, a);
  ctx.fillStyle = P.shadow; ctx.fillRect(-w / 2 + 12, -h / 2 + 16, w, h);
  ctx.fillStyle = '#FFFFFF'; ctx.fillRect(-w / 2 - 14, -h / 2 - 14, w + 28, h + 28);
  ctx.drawImage(A.logo, -w / 2, -h / 2, w, h); end();
  tape(x - 150 * s, y - h / 2 * s - 6, 130 * s, -0.5 + rot, P.kraftLight, '', 30, a * 0.9); tape(x + 150 * s, y - h / 2 * s - 6, 130 * s, 0.5 + rot, P.kraftLight, '', 30, a * 0.9);
}

// ═══════════ ENGINE v2 (Harvey-Bill Visual Staging, Macro Face, Props & Hand Acting) ═══════════

export function drawFaceMacro(o = {}) {
  const { x = 540, y = 1280, s = 1.0, emotion = 'smirk_crooked', pose = 'lean_in', frame = 0, shotFrame = 0, seed = 11, t = 0, a = 1, snapEmotion = false } = o;
  // Head spans ~785*s px vertically inside upper-middle frame; suit shoulders anchor cleanly below chin
  const macroH = 2100 * s;
  const hu = macroH / 690;
  const headBase = A.poses && A.poses.hip;
  const pw = headBase ? macroH * (headBase.width / headBase.height) : macroH * (440 / 690);
  const fnum = o.frame !== undefined ? o.frame : Math.round(t * 30);
  const emMot = emotionMotion(emotion, fnum, seed, shotFrame);
  const breath = 1 + 0.004 * Math.sin(t * 2.1);

  ctx.save();
  ctx.globalAlpha *= a;
  ctx.translate(x + emMot.dx, y + emMot.dy);
  ctx.rotate((emMot.rot || 0) * 0.5);
  ctx.scale(breath * (emMot.scale || 1), breath * (emMot.scale || 1));

  // Tailored suit collar & broad shoulders below chin (local sy=-255*s .. bottom=+95*s)
  const sy = -255 * s;
  ctx.save();
  ctx.shadowColor = 'rgba(14, 24, 56, 0.25)';
  ctx.shadowBlur = 26;
  ctx.shadowOffsetY = 12;
  ctx.beginPath();
  ctx.moveTo(-540, 110 * s);
  ctx.lineTo(-420 * s, sy + 72 * s);
  ctx.quadraticCurveTo(-235 * s, sy - 10 * s, -95 * s, sy);
  ctx.lineTo(95 * s, sy);
  ctx.quadraticCurveTo(235 * s, sy - 10 * s, 420 * s, sy + 72 * s);
  ctx.lineTo(540, 110 * s);
  ctx.closePath();
  fillStroke('#1B2230', 7);

  // Crisp white collar V + notched black lapels + silk power tie
  ctx.shadowColor = 'transparent';
  ctx.beginPath();
  ctx.moveTo(-78 * s, sy);
  ctx.lineTo(78 * s, sy);
  ctx.lineTo(0, sy + 245 * s);
  ctx.closePath();
  fillStroke('#FFFFFF', 5);

  ctx.fillStyle = '#0F141E';
  ctx.beginPath();
  ctx.moveTo(-82 * s, sy); ctx.lineTo(-148 * s, sy + 76 * s); ctx.lineTo(-108 * s, sy + 98 * s); ctx.lineTo(-136 * s, sy + 128 * s); ctx.lineTo(0, sy + 250 * s); ctx.closePath(); ctx.fill();
  ctx.beginPath();
  ctx.moveTo(82 * s, sy); ctx.lineTo(148 * s, sy + 76 * s); ctx.lineTo(108 * s, sy + 98 * s); ctx.lineTo(136 * s, sy + 128 * s); ctx.lineTo(0, sy + 250 * s); ctx.closePath(); ctx.fill();

  // White folded pocket square on left lapel chest
  ctx.beginPath();
  ctx.moveTo(190 * s, sy + 150 * s); ctx.lineTo(275 * s, sy + 136 * s); ctx.lineTo(265 * s, sy + 178 * s); ctx.lineTo(182 * s, sy + 184 * s); ctx.closePath();
  fillStroke('#F2F2F0', 4.5);

  const tieLift = pose === 'tie_tug' ? Math.sin(Math.min(1, shotFrame / 20) * Math.PI) * 14 * s : 0;
  ctx.beginPath();
  ctx.moveTo(-24 * s, sy + 12 * s); ctx.lineTo(24 * s, sy + 12 * s);
  ctx.lineTo(14 * s, sy + 54 * s); ctx.lineTo(36 * s, sy + 245 * s);
  ctx.lineTo(-36 * s, sy + 245 * s); ctx.lineTo(-14 * s, sy + 54 * s);
  ctx.closePath();
  fillStroke('#0A0D12', 4.5);

  if (pose === 'tie_tug') {
    const enterH = eo(seg(shotFrame / 30, 0.04, 0.40));
    ctx.save();
    ctx.translate(lerp(240 * s, 14 * s, enterH), lerp(sy + 210 * s, sy + 28 * s - tieLift, enterH));
    ctx.rotate(-0.22);
    ctx.fillStyle = '#1B2230'; ctx.fillRect(14 * s, -22 * s, 260 * s, 56 * s);
    ctx.strokeStyle = P.ink; ctx.lineWidth = 6; ctx.strokeRect(14 * s, -22 * s, 260 * s, 56 * s);
    ctx.fillStyle = '#FFFFFF'; ctx.fillRect(0, -24 * s, 24 * s, 60 * s); ctx.strokeRect(0, -24 * s, 24 * s, 60 * s);
    ctx.beginPath(); ctx.ellipse(-20 * s, 6 * s, 34 * s, 22 * s, 0.1, 0, TAU);
    fillStroke('#F8F8F6', 5.5);
    ctx.restore();
  }
  ctx.restore();

  // Translate sprite origin so chin (-macroH + 252*hu) sits flush on collar sy (-255*s)
  const headOriginShift = sy - (-macroH + 252 * hu);
  ctx.translate(0, headOriginShift);

  // Sharp engraved $100 head at macro resolution (crop from hip.png [115..325, 0..258])
  ctx.save();
  ctx.shadowColor = 'rgba(14, 24, 56, 0.24)';
  ctx.shadowBlur = 24;
  ctx.shadowOffsetX = 10;
  ctx.shadowOffsetY = 14;
  if (headBase) {
    ctx.drawImage(headBase, 115, 0, 210, 258, -pw / 2 + 115 * (pw / 440), -macroH, 210 * (pw / 440), 258 * hu);
  } else if (A.man) {
    ctx.drawImage(A.man, 0, 0, SP.headW, SP.headH, -310 * s, -macroH, 620 * s, 915 * s);
  }
  ctx.restore();

  if (emotion && emotion !== 'neutral') {
    const billCfg = getCharacter('bill');
    const anchor = (billCfg && billCfg.face_anchor) || DEFAULT_FACE_ANCHOR;
    drawEmotion(ctx, emotion, anchor, fnum, seed, { w: pw, h: macroH, shotFrame, snap: snapEmotion });
  }
  ctx.restore();
}

export function harveyScene(scene = 'desk', lt = 0, d = 1.8, opts = {}) {
  ctx.save();
  if (scene === 'desk') {
    // Rich visible executive environment: wall wainscot + banker lamp glow + mahogany desk & dark leather blotter
    ctx.fillStyle = '#E8E2D5'; ctx.fillRect(-120, -120, W + 240, 1140);
    ctx.strokeStyle = 'rgba(17,17,17,0.16)'; ctx.lineWidth = 4;
    ctx.strokeRect(80, 140, 920, 740);
    const lg = ctx.createRadialGradient(220, 280, 20, 220, 340, 560);
    lg.addColorStop(0, 'rgba(235, 200, 120, 0.36)');
    lg.addColorStop(1, 'rgba(235, 200, 120, 0)');
    ctx.fillStyle = lg; ctx.fillRect(-60, 0, W + 120, 1120);
    // Desk lamp silhouette upper-left
    ctx.fillStyle = P.greenDeep;
    ctx.beginPath(); ctx.moveTo(90, 260); ctx.lineTo(290, 260); ctx.lineTo(250, 190); ctx.lineTo(130, 190); ctx.closePath();
    fillStroke(P.green, 6);
    ink(10); ctx.beginPath(); ctx.moveTo(190, 260); ctx.lineTo(190, 420); ctx.stroke();

    // Executive oak desk top across mid-lower canvas (stops above captions)
    ctx.fillStyle = '#C79347'; ctx.fillRect(-120, 980, W + 240, 340);
    ctx.fillStyle = '#9D6D29'; ctx.fillRect(-120, 980, W + 240, 16);
    ink(7); ctx.beginPath(); ctx.moveTo(-120, 980); ctx.lineTo(W + 120, 980); ctx.stroke();
    // Dark navy leather desk blotter mat
    ctx.fillStyle = '#192130';
    ctx.beginPath(); ctx.roundRect(100, 1020, 880, 235, 16); fillStroke('#1C2536', 6);
  } else if (scene === 'phone_screen') {
    // High-contrast desk surface under crisp matte slate mobile screen
    ctx.fillStyle = '#EAE4D8'; ctx.fillRect(-120, -120, W + 240, H + 240);
    ctx.fillStyle = 'rgba(17,17,17,0.10)';
    for (let gx = 60; gx < W; gx += 180) ctx.fillRect(gx, 0, 2, H);
    ctx.save();
    ctx.shadowColor = 'rgba(14, 24, 56, 0.32)'; ctx.shadowBlur = 34; ctx.shadowOffsetY = 18;
    ctx.beginPath(); ctx.roundRect(175, 165, 730, 1105, 58);
    fillStroke('#181E2B', 10);
    ctx.restore();
    // Bright high-contrast display glass
    ctx.beginPath(); ctx.roundRect(202, 200, 676, 1035, 42);
    fillStroke('#FFFFFF', 5);
    // Dynamic island pill
    ctx.fillStyle = '#111111';
    ctx.beginPath(); ctx.roundRect(450, 224, 180, 36, 18); ctx.fill();
  } else if (scene === 'split') {
    // Two distinct vertical/subtle opposing panels
    ctx.fillStyle = '#F5F2EA'; ctx.fillRect(-80, -80, 620, H + 160);
    ctx.fillStyle = '#DFE4EA'; ctx.fillRect(540, -80, 620, H + 160);
    ctx.fillStyle = P.ink; ctx.fillRect(533, -80, 14, H + 160);
  } else if (scene === 'checkout') {
    ctx.fillStyle = '#EBE6DA'; ctx.fillRect(-120, -120, W + 240, H + 240);
    ctx.strokeStyle = 'rgba(17,17,17,0.12)'; ctx.lineWidth = 3;
    ctx.strokeRect(70, 130, 940, 1160);
  } else {
    // Macro editorial paper + subtle crisp studio vignette edge
    const rg = ctx.createRadialGradient(540, 680, 260, 540, 680, 920);
    rg.addColorStop(0, 'rgba(255,255,255,0)');
    rg.addColorStop(1, 'rgba(27,34,48,0.14)');
    ctx.fillStyle = rg; ctx.fillRect(-80, -80, W + 160, H + 160);
  }
  ctx.restore();
}

export function harveyProp(kind, o = {}) {
  const { x = 540, y = 720, s = 1, lt = 0, highlightWord = '', strike = false, circleWord = 0, label = '' } = o;
  ctx.save();
  ctx.translate(x, y);
  ctx.scale(s, s);
  ctx.shadowColor = 'rgba(14, 24, 56, 0.24)'; ctx.shadowBlur = 24; ctx.shadowOffsetY = 12;

  if (kind === 'trial_card') {
    ctx.beginPath(); ctx.roundRect(-270, -180, 540, 360, 22);
    fillStroke('#FFFFFF', 8);
    ctx.shadowColor = 'transparent';
    ctx.fillStyle = P.kraft; ctx.beginPath(); ctx.roundRect(-270, -180, 540, 88, [22, 22, 0, 0]); ctx.fill();
    ink(7); ctx.beginPath(); ctx.moveTo(-270, -92); ctx.lineTo(270, -92); ctx.stroke();
    text('7-DAY FREE TRIAL', 0, -135, 34, P.ink, 'label');
    text('START TODAY · $0 DUE', 0, -24, 34, P.ink, 'display');
    ctx.fillStyle = 'rgba(17,17,17,0.12)'; ctx.fillRect(-220, 18, 440, 3);
    text('No risk. Just a BET you forget.', 0, 62, 25, P.ink, 'label');
    text('Auto-renews at $14.99/mo on Day 7', 0, 114, 22, '#555555', 'label');
    if (circleWord > 0) {
      ctx.save(); ctx.strokeStyle = P.red; ctx.lineWidth = 8; ctx.lineCap = 'round';
      ctx.beginPath();
      ctx.ellipse(50, 60, 52, 26, -0.06, -Math.PI * 0.9, -Math.PI * 0.9 + TAU * Math.min(1, circleWord));
      ctx.stroke(); ctx.restore();
    }
  } else if (kind === 'phone_reminder') {
    // Crisp iOS/Android style reminder notification banner inside phone screen
    const fly = o.flyX || 0;
    ctx.save(); ctx.translate(fly, 0); ctx.rotate((fly / 900) * 0.28);
    ctx.beginPath(); ctx.roundRect(-290, -108, 580, 216, 28);
    fillStroke('#F8F7F3', 7);
    ctx.shadowColor = 'transparent';
    ctx.fillStyle = o.urgent ? P.red : P.teal;
    ctx.beginPath(); ctx.roundRect(-256, -72, 74, 74, 18); ctx.fill(); ink(4); ctx.stroke();
    text('!', -219, -35, 44, '#FFFFFF', 'display');
    text('REMINDER · 6:00 PM', -160, -54, 24, '#666666', 'label', 'left');
    text('CANCEL TRIAL', -160, -8, 38, P.ink, 'display', 'left');
    ctx.beginPath(); ctx.roundRect(-160, 34, 390, 44, 12);
    fillStroke(o.tapped ? P.kraftLight : '#FFFFFF', 4);
    text(o.tapped ? 'DISMISSED ✓' : 'Swipe or Mark Done', 35, 56, 22, P.ink, 'label');
    ctx.restore();
  } else if (kind === 'calendar_split') {
    // Day 1 (clean calm) vs Day 7 (buried)
    ctx.beginPath(); ctx.roundRect(-195, -230, 390, 460, 20);
    fillStroke('#FFFFFF', 8);
    ctx.shadowColor = 'transparent';
    ctx.fillStyle = o.day7 ? P.red : P.teal;
    ctx.beginPath(); ctx.roundRect(-195, -230, 390, 96, [20, 20, 0, 0]); ctx.fill();
    text(o.day7 ? 'DAY 7' : 'DAY 1', 0, -182, 42, '#FFFFFF', 'display');
    if (o.day7) {
      const blocks = ['9AM CLIENT CALL', '11AM URGENT', '2PM FLIGHT', '6PM OVERRUN'];
      const visN = Math.min(blocks.length, Math.floor(Math.max(1, (o.dropProgress ?? 1) * blocks.length + 0.5)));
      for (let k = 0; k < visN; k++) {
        const by = -90 + k * 78;
        ctx.beginPath(); ctx.roundRect(-165, by, 330, 62, 12);
        fillStroke(k === visN - 1 ? P.redLight : P.kraftLight, 4);
        text(blocks[k], 0, by + 31, 24, P.ink, 'label');
      }
    } else {
      ctx.beginPath(); ctx.roundRect(-150, -65, 300, 90, 14); fillStroke('#E9F4EF', 4);
      text('I WILL CANCEL', 0, -32, 24, P.greenDeep, 'label');
      text('DAY 6 · FOR SURE', 0, 4, 22, P.teal, 'label');
      ctx.strokeStyle = P.teal; ctx.lineWidth = 10; ctx.beginPath(); ctx.moveTo(-40, 90); ctx.lineTo(-10, 120); ctx.lineTo(50, 55); ctx.stroke();
    }
  } else if (kind === 'ledger') {
    ctx.beginPath(); ctx.roundRect(-280, -185, 560, 370, 18);
    fillStroke('#222B3C', 8);
    ctx.shadowColor = 'transparent';
    ctx.beginPath(); ctx.roundRect(-252, -162, 504, 324, 10); fillStroke('#FAF7EE', 5);
    text('IGNORED REMINDERS', 0, -112, 32, P.redDark, 'display');
    ink(3);
    for (let r = 0; r < 4; r++) {
      const ry = -50 + r * 54;
      ctx.beginPath(); ctx.moveTo(-210, ry); ctx.lineTo(210, ry); ctx.stroke();
    }
    text('Day 6 Alarm  —  Snoozed', -195, -72, 23, P.ink, 'label', 'left');
    text('6:00 PM Alert —  Swiped', -195, -18, 23, P.ink, 'label', 'left');
    text('Card Charge   —  $14.99', -195, 36, 23, P.red, 'label', 'left');
    text('Month 2..12   —  ACTIVE', -195, 90, 23, P.redDark, 'display', 'left');
  } else if (kind === 'stamp_stack') {
    const count = Math.min(12, Math.max(1, Math.floor(1 + (o.stampCount ?? lt * 7))));
    for (let k = 0; k < count; k++) {
      const sy = -420 + k * 76;
      const sx = ((k % 3) - 1) * 32;
      const ang = ((k % 2 === 0 ? -1 : 1) * 0.05);
      ctx.save(); ctx.translate(sx, sy); ctx.rotate(ang);
      ctx.beginPath(); ctx.roundRect(-220, -32, 440, 64, 10);
      fillStroke(k >= 9 ? P.red : '#FAF7EE', 5);
      text('$14.99 / MO', 0, 2, 34, k >= 9 ? '#FFFFFF' : P.ink, 'display');
      ctx.restore();
    }
  } else if (kind === 'receipt_year') {
    // Crisp itemized receipt showing hidden annual cost
    ctx.beginPath();
    ctx.moveTo(-235, -270); ctx.lineTo(235, -270); ctx.lineTo(235, 250);
    for (let wx = 235; wx > -235; wx -= 30) { ctx.lineTo(wx - 15, 276); ctx.lineTo(wx - 30, 250); }
    ctx.closePath();
    fillStroke('#FFFFFF', 7);
    ctx.shadowColor = 'transparent';
    text('STATEMENT SUMMARY', 0, -210, 28, P.ink, 'display');
    ctx.fillStyle = 'rgba(17,17,17,0.14)'; ctx.fillRect(-195, -172, 390, 3);
    text('7-Day "Free" Trial', -190, -125, 26, '#555555', 'label', 'left');
    text('$0.00', 190, -125, 26, '#555555', 'label', 'right');
    if (strike) {
      ctx.strokeStyle = P.red; ctx.lineWidth = 7;
      ctx.beginPath(); ctx.moveTo(-200, -125); ctx.lineTo(200, -125); ctx.stroke();
    }
    text('12 Auto-Renewals', -195, -45, 22, P.ink, 'label', 'left');
    text('$14.99 × 12', 195, -45, 24, P.ink, 'label', 'right');
    ctx.fillStyle = P.ink; ctx.fillRect(-195, 16, 390, 5);
    text('ACTUAL COST', -190, 74, 28, P.redDark, 'display', 'left');
    text('$179.88 / YR', 0, 162, 54, P.red, 'display');
  }
  ctx.restore();
}

export function handAction(action = 'slide', o = {}) {
  const { x = 540, y = 760, s = 1, p = 0.5, rot = -0.25 } = o;
  if (!action || action === 'none') return;
  ctx.save();
  ctx.translate(x, y);
  ctx.rotate(rot);
  ctx.scale(s, s);
  ctx.shadowColor = 'rgba(14, 24, 56, 0.26)'; ctx.shadowBlur = 18; ctx.shadowOffsetY = 10;

  const drawSleeveHand = (withPen = false, withStamp = false) => {
    // Dark suit sleeve + white shirt cuff + tailored hand entering from right-bottom
    ctx.fillStyle = '#1B2230';
    ctx.beginPath(); ctx.roundRect(10, -34, 380, 68, 12); ctx.fill();
    ink(6); ctx.stroke();
    ctx.fillStyle = '#FFFFFF';
    ctx.fillRect(-18, -36, 34, 72); ctx.strokeRect(-18, -36, 34, 72);
    ctx.beginPath(); ctx.ellipse(-52, 0, 44, 28, 0.08, 0, TAU);
    fillStroke('#FAF9F5', 5.5);
    // Crisp pointing/acting fingers
    ctx.beginPath(); ctx.roundRect(-114, -14, 64, 22, 11);
    fillStroke('#FAF9F5', 5);
    if (withPen) {
      ctx.save(); ctx.translate(-108, -6); ctx.rotate(-0.65);
      ctx.beginPath(); ctx.roundRect(-60, -9, 96, 18, 5); fillStroke('#111111', 4);
      ctx.fillStyle = P.red; ctx.beginPath(); ctx.moveTo(-60, -6); ctx.lineTo(-82, 0); ctx.lineTo(-60, 6); ctx.closePath(); ctx.fill();
      ctx.restore();
    }
    if (withStamp) {
      ctx.save(); ctx.translate(-92, -32);
      ctx.beginPath(); ctx.roundRect(-24, -46, 48, 56, 14); fillStroke(P.kraftDark, 5);
      ctx.beginPath(); ctx.roundRect(-78, 8, 156, 32, 6); fillStroke(P.red, 5);
      ctx.restore();
    }
  };

  if (action === 'tap') {
    const press = Math.sin(Math.min(1, p * 2.2) * Math.PI);
    ctx.translate(0, press * 24);
    drawSleeveHand(false, false);
    if (p > 0.25 && p < 0.75) {
      ctx.shadowColor = 'transparent';
      ctx.strokeStyle = P.red; ctx.lineWidth = 5;
      ctx.beginPath(); ctx.arc(-114, -4, lerp(18, 72, (p - 0.25) / 0.5), 0, TAU); ctx.stroke();
    }
  } else if (action === 'circle') {
    const ang = p * TAU;
    ctx.translate(Math.cos(ang) * 44, Math.sin(ang) * 22);
    drawSleeveHand(true, false);
  } else if (action === 'stamp' || action === 'slam') {
    const drop = eo(seg(p, 0, 0.45));
    ctx.translate(0, lerp(-180, 0, drop));
    drawSleeveHand(false, action === 'stamp');
  } else if (action === 'flick') {
    const sw = eo(seg(p, 0.1, 0.7));
    ctx.translate(lerp(-40, 260, sw), lerp(30, -90, sw));
    drawSleeveHand(false, false);
  } else {
    // slide / cross_out
    const mv = eo(seg(p, 0, 0.65));
    ctx.translate(lerp(180, 0, mv), 0);
    drawSleeveHand(action === 'cross_out', false);
  }
  ctx.restore();
}
