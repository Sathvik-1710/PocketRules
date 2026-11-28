// T9 Bill Face Expressions — deterministic canvas overlays anchored to Bill's 440x690 sprite head.
// Draws brows, mouth, and comic effects ONLY. Never redraws Franklin's eyes.
// Uses only style.lock v1.3.0 palette tokens (#111111 ink, #F2F2F0 paper, #C62828 red).

export const EMOTIONS = ['neutral', 'shock', 'smug', 'sweat', 'rage', 'grief'];

export const DEFAULT_FACE_ANCHOR = {
  rect: [125, 5, 190, 284],
  cx: 220,
  left_eye: [219, 115],
  right_eye: [257, 118],
  left_brow: [217, 92],
  right_brow: [257, 94],
  mouth: [238, 170],
  corner: [294, 38],
  sweat_x: 282,
  sweat_y: 66,
};

const PAL = {
  ink: '#111111',
  paper: '#F2F2F0',
  red: '#C62828',
};

function boilWobble(frame, seed, idx) {
  // Deterministic wobble <= 1.0 px in 440x690 space, re-seeded every 3 frames
  const bucket = Math.floor((frame || 0) / 3) + 1;
  const x = Math.sin(bucket * 12.9898 + ((seed || 0) + idx) * 78.233) * 43758.5453;
  return ((x - Math.floor(x)) - 0.5) * 2.0;
}

export function emotionMotion(emotion, frame = 0, seed = 0, shotFrame = null) {
  if (!emotion || emotion === 'neutral') return { dx: 0, dy: 0, rot: 0, scale: 1 };
  const ft = frame / 30;
  const sf = shotFrame !== null && shotFrame !== undefined ? shotFrame : (frame % 30);
  if (emotion === 'shock') {
    // Quick horizontal shake across 6..10 frames (~3 px)
    const active = sf >= 0 && sf <= 9;
    const damp = active ? (1 - sf / 10) : 0;
    return { dx: active ? Math.sin((sf + 1) * 2.35 + seed) * 3.2 * (0.65 + 0.35 * damp) : 0, dy: 0, rot: 0, scale: 1 };
  }
  if (emotion === 'smug') {
    // Slow tilt ~2 degrees
    return { dx: 0, dy: 0, rot: -0.035 + Math.sin(ft * 1.4 + seed * 0.3) * 0.006, scale: 1 };
  }
  if (emotion === 'sweat') {
    // Tiny tremble ~1 px
    return { dx: Math.sin(frame * 2.1 + seed) * 1.0, dy: Math.cos(frame * 1.8 + seed) * 0.5, rot: 0, scale: 1 };
  }
  if (emotion === 'rage') {
    // Tiny scale pulse 1.00 .. 1.03
    return { dx: 0, dy: 0, rot: 0, scale: 1 + 0.015 * (1 + Math.sin(ft * 9.0 + seed)) };
  }
  if (emotion === 'grief') {
    // Slow droop (~3 degrees tilt + ~6 px down)
    return { dx: 0, dy: 6.0, rot: 0.052, scale: 1 };
  }
  return { dx: 0, dy: 0, rot: 0, scale: 1 };
}

function makeMapper(anchor, spriteW, spriteH) {
  const cx = anchor.cx || 220;
  const ux = spriteW / 440;
  const uy = spriteH / 690;
  return {
    ux,
    uy,
    lw: 4.2 * ((ux + uy) * 0.5),
    x: (px) => (px - cx) * ux,
    y: (py) => -spriteH + py * uy,
  };
}

function setInk(ctx, lw) {
  ctx.strokeStyle = PAL.ink;
  ctx.lineWidth = lw;
  ctx.lineCap = 'round';
  ctx.lineJoin = 'round';
}

function drawNeutral() {
  // Byte-identical pass-through
}

function drawShock(ctx, m, anchor, jit) {
  const [lbx, lby] = anchor.left_brow || [217, 92];
  const [rbx, rby] = anchor.right_brow || [257, 94];
  const [mx, my] = anchor.mouth || [238, 170];
  const [cxMark, cyMark] = anchor.corner || [294, 38];

  setInk(ctx, m.lw * 1.1);
  // High arched brows cleanly above engraved eyes
  ctx.beginPath();
  ctx.moveTo(m.x(lbx - 16 + jit(1)), m.y(lby - 3 + jit(2)));
  ctx.quadraticCurveTo(m.x(lbx + jit(3)), m.y(lby - 20 + jit(4)), m.x(lbx + 15 + jit(5)), m.y(lby - 5 + jit(6)));
  ctx.moveTo(m.x(rbx - 15 + jit(7)), m.y(rby - 5 + jit(8)));
  ctx.quadraticCurveTo(m.x(rbx + jit(9)), m.y(rby - 20 + jit(10)), m.x(rbx + 16 + jit(11)), m.y(rby - 3 + jit(12)));
  ctx.stroke();

  // Open O mouth filled with paper (#F2F2F0) and ink border (#111111)
  ctx.beginPath();
  ctx.ellipse(m.x(mx + jit(13)), m.y(my + 3 + jit(14)), 13 * m.ux, 16 * m.uy, 0, 0, Math.PI * 2);
  ctx.fillStyle = PAL.paper;
  ctx.fill();
  setInk(ctx, m.lw);
  ctx.stroke();

  // Ink "!" mark + 3 short burst lines inside upper bill corner
  const bx = m.x(cxMark + jit(15)), by = m.y(cyMark + jit(16));
  setInk(ctx, m.lw * 1.05);
  ctx.beginPath();
  ctx.moveTo(bx, by - 16 * m.uy);
  ctx.lineTo(bx, by + 3 * m.uy);
  ctx.stroke();
  ctx.fillStyle = PAL.ink;
  ctx.beginPath();
  ctx.arc(bx, by + 11 * m.uy, 3.0 * m.ux, 0, Math.PI * 2);
  ctx.fill();

  setInk(ctx, m.lw * 0.75);
  ctx.beginPath();
  ctx.moveTo(bx - 13 * m.ux, by - 22 * m.uy); ctx.lineTo(bx - 21 * m.ux, by - 30 * m.uy);
  ctx.moveTo(bx + 1 * m.ux, by - 25 * m.uy); ctx.lineTo(bx + 2 * m.ux, by - 35 * m.uy);
  ctx.moveTo(bx + 14 * m.ux, by - 19 * m.uy); ctx.lineTo(bx + 23 * m.ux, by - 26 * m.uy);
  ctx.stroke();
}

function drawSmug(ctx, m, anchor, jit) {
  const [lbx, lby] = anchor.left_brow || [217, 92];
  const [rbx, rby] = anchor.right_brow || [257, 94];
  const [mx, my] = anchor.mouth || [238, 170];

  setInk(ctx, m.lw * 1.05);
  // One raised arched brow (left) + flat relaxed right brow
  ctx.beginPath();
  ctx.moveTo(m.x(lbx - 16 + jit(1)), m.y(lby - 4 + jit(2)));
  ctx.quadraticCurveTo(m.x(lbx + jit(3)), m.y(lby - 18 + jit(4)), m.x(lbx + 15 + jit(5)), m.y(lby - 5 + jit(6)));
  ctx.moveTo(m.x(rbx - 13 + jit(7)), m.y(rby + 2 + jit(8)));
  ctx.lineTo(m.x(rbx + 15 + jit(9)), m.y(rby + 3 + jit(10)));
  ctx.stroke();

  // Half-smile curve with crisp paper backing stroke underneath for legibility on crosshatch
  ctx.beginPath();
  ctx.moveTo(m.x(mx - 19 + jit(11)), m.y(my + 2 + jit(12)));
  ctx.quadraticCurveTo(m.x(mx + 4 + jit(13)), m.y(my + 4 + jit(14)), m.x(mx + 22 + jit(15)), m.y(my - 10 + jit(16)));
  ctx.strokeStyle = PAL.paper;
  ctx.lineWidth = m.lw * 1.5;
  ctx.stroke();
  setInk(ctx, m.lw * 1.05);
  ctx.stroke();

  // Tiny smirk crease tick
  ctx.beginPath();
  ctx.moveTo(m.x(mx + 20 + jit(17)), m.y(my - 14 + jit(18)));
  ctx.lineTo(m.x(mx + 25 + jit(17)), m.y(my - 7 + jit(18)));
  ctx.stroke();
}

function drawSweat(ctx, m, anchor, jit, frame) {
  const [lbx, lby] = anchor.left_brow || [217, 92];
  const [rbx, rby] = anchor.right_brow || [257, 94];
  const [mx, my] = anchor.mouth || [238, 170];
  const sx = anchor.sweat_x || 282;
  const syBase = anchor.sweat_y || 66;

  // Worried brows (inner ends raised)
  setInk(ctx, m.lw * 1.05);
  ctx.beginPath();
  ctx.moveTo(m.x(lbx - 16 + jit(1)), m.y(lby + 4 + jit(2)));
  ctx.lineTo(m.x(lbx + 14 + jit(3)), m.y(lby - 10 + jit(4)));
  ctx.moveTo(m.x(rbx - 14 + jit(5)), m.y(rby - 10 + jit(6)));
  ctx.lineTo(m.x(rbx + 16 + jit(7)), m.y(rby + 4 + jit(8)));
  ctx.stroke();

  // Wavy tense mouth
  ctx.beginPath();
  ctx.moveTo(m.x(mx - 22 + jit(9)), m.y(my + 2 + jit(10)));
  ctx.quadraticCurveTo(m.x(mx - 11), m.y(my - 5), m.x(mx + jit(11)), m.y(my + 2));
  ctx.quadraticCurveTo(m.x(mx + 11), m.y(my + 9), m.x(mx + 22 + jit(12)), m.y(my + 1));
  ctx.strokeStyle = PAL.paper;
  ctx.lineWidth = m.lw * 1.45;
  ctx.stroke();
  setInk(ctx, m.lw);
  ctx.stroke();

  // 2 ink-outlined paper-filled drops sliding down forehead edge
  const slide1 = ((frame || 0) * 1.1) % 36;
  const slide2 = (((frame || 0) + 18) * 1.1) % 30;
  const drawDrop = (px, py, rad) => {
    const cx = m.x(px), cy = m.y(py), r = rad * m.ux;
    ctx.beginPath();
    ctx.moveTo(cx, cy - r * 1.65);
    ctx.bezierCurveTo(cx + r * 1.25, cy - r * 0.2, cx + r, cy + r, cx, cy + r);
    ctx.bezierCurveTo(cx - r, cy + r, cx - r * 1.25, cy - r * 0.2, cx, cy - r * 1.65);
    ctx.closePath();
    ctx.fillStyle = PAL.paper;
    ctx.fill();
    setInk(ctx, m.lw * 0.85);
    ctx.stroke();
  };
  drawDrop(sx + jit(13), syBase + slide1, 7.5);
  drawDrop(sx - 13 + jit(14), syBase - 14 + slide2, 5.2);
}

function drawRage(ctx, m, anchor, jit) {
  const [rx, ry, rw, rh] = anchor.rect || [125, 5, 190, 284];
  const [lbx, lby] = anchor.left_brow || [217, 92];
  const [rbx, rby] = anchor.right_brow || [257, 94];
  const [mx, my] = anchor.mouth || [238, 170];
  const [cxMark, cyMark] = anchor.corner || [294, 38];

  // Faint red (#C62828) tint clipped strictly to the face rectangle (alpha 0.15)
  ctx.save();
  ctx.beginPath();
  ctx.rect(m.x(rx), m.y(ry), rw * m.ux, rh * m.uy);
  ctx.clip();
  ctx.fillStyle = 'rgba(198, 40, 40, 0.15)';
  ctx.fillRect(m.x(rx), m.y(ry), rw * m.ux, rh * m.uy);
  ctx.restore();

  // Sharp V brows
  setInk(ctx, m.lw * 1.15);
  ctx.beginPath();
  ctx.moveTo(m.x(lbx - 16 + jit(1)), m.y(lby - 12 + jit(2)));
  ctx.lineTo(m.x(lbx + 15 + jit(3)), m.y(lby + 7 + jit(4)));
  ctx.moveTo(m.x(rbx - 15 + jit(5)), m.y(rby + 7 + jit(6)));
  ctx.lineTo(m.x(rbx + 16 + jit(7)), m.y(rby - 12 + jit(8)));
  ctx.stroke();

  // Clenched-teeth zigzag mouth (paper fill + ink teeth lines)
  const mw = 46 * m.ux, mh = 18 * m.uy;
  const x0 = m.x(mx) - mw / 2, y0 = m.y(my + 2) - mh / 2;
  ctx.beginPath();
  ctx.roundRect(x0, y0, mw, mh, 5 * m.ux);
  ctx.fillStyle = PAL.paper;
  ctx.fill();
  setInk(ctx, m.lw * 0.95);
  ctx.stroke();
  ctx.beginPath();
  ctx.moveTo(x0 + 4 * m.ux, m.y(my + 2));
  ctx.lineTo(x0 + mw - 4 * m.ux, m.y(my + 2));
  for (let k = 1; k <= 3; k++) {
    const tx = x0 + (mw * k) / 4;
    ctx.moveTo(tx, y0 + 1 * m.uy);
    ctx.lineTo(tx, y0 + mh - 1 * m.uy);
  }
  setInk(ctx, m.lw * 0.65);
  ctx.stroke();

  // Ink anger mark at head corner (4 opposed curves)
  const ax = m.x(cxMark + jit(9)), ay = m.y(cyMark + jit(10));
  const r = 10 * m.ux;
  setInk(ctx, m.lw * 0.85);
  ctx.beginPath();
  ctx.moveTo(ax - r, ay - r * 0.25); ctx.quadraticCurveTo(ax - r * 0.2, ay - r * 0.2, ax - r * 0.25, ay - r);
  ctx.moveTo(ax + r, ay - r * 0.25); ctx.quadraticCurveTo(ax + r * 0.2, ay - r * 0.2, ax + r * 0.25, ay - r);
  ctx.moveTo(ax - r, ay + r * 0.25); ctx.quadraticCurveTo(ax - r * 0.2, ay + r * 0.2, ax - r * 0.25, ay + r);
  ctx.moveTo(ax + r, ay + r * 0.25); ctx.quadraticCurveTo(ax + r * 0.2, ay + r * 0.2, ax + r * 0.25, ay + r);
  ctx.stroke();
}

function drawGrief(ctx, m, anchor, jit, frame) {
  const [lbx, lby] = anchor.left_brow || [217, 92];
  const [rbx, rby] = anchor.right_brow || [257, 94];
  const [mx, my] = anchor.mouth || [238, 170];
  const [lex, ley] = anchor.left_eye || [219, 115];

  // Tilted sad brows (outer ends slumped down)
  setInk(ctx, m.lw * 1.05);
  ctx.beginPath();
  ctx.moveTo(m.x(lbx - 16 + jit(1)), m.y(lby + 4 + jit(2)));
  ctx.lineTo(m.x(lbx + 13 + jit(3)), m.y(lby - 10 + jit(4)));
  ctx.moveTo(m.x(rbx - 13 + jit(5)), m.y(rby - 10 + jit(6)));
  ctx.lineTo(m.x(rbx + 16 + jit(7)), m.y(rby + 4 + jit(8)));
  ctx.stroke();

  // Frown curve
  ctx.beginPath();
  ctx.moveTo(m.x(mx - 20 + jit(9)), m.y(my + 8 + jit(10)));
  ctx.quadraticCurveTo(m.x(mx + jit(11)), m.y(my - 7 + jit(12)), m.x(mx + 20 + jit(13)), m.y(my + 8 + jit(14)));
  ctx.strokeStyle = PAL.paper;
  ctx.lineWidth = m.lw * 1.45;
  ctx.stroke();
  setInk(ctx, m.lw);
  ctx.stroke();

  // One teardrop cleanly below left eye (never over the eye at y=110..120)
  const tDrop = ((frame || 0) * 0.8) % 24;
  const tx = m.x(lex - 2 + jit(15));
  const ty = m.y(ley + 15 + tDrop);
  const tr = 6.2 * m.ux;
  ctx.beginPath();
  ctx.moveTo(tx, ty - tr * 1.6);
  ctx.bezierCurveTo(tx + tr * 1.2, ty - tr * 0.2, tx + tr, ty + tr, tx, ty + tr);
  ctx.bezierCurveTo(tx - tr, ty + tr, tx - tr * 1.2, ty - tr * 0.2, tx, ty - tr * 1.6);
  ctx.closePath();
  ctx.fillStyle = PAL.paper;
  ctx.fill();
  setInk(ctx, m.lw * 0.8);
  ctx.stroke();
}

export const EMOTION_DRAWERS = {
  neutral: drawNeutral,
  shock: drawShock,
  smug: drawSmug,
  sweat: drawSweat,
  rage: drawRage,
  grief: drawGrief,
};

export function drawEmotion(ctx, emotion, anchor = DEFAULT_FACE_ANCHOR, frame = 0, seed = 0, opts = {}) {
  if (!emotion || emotion === 'neutral') return;
  const fn = EMOTION_DRAWERS[emotion];
  if (!fn) return;
  const spriteW = opts.w || 542;
  const spriteH = opts.h || 850;
  const a = anchor || DEFAULT_FACE_ANCHOR;
  const m = makeMapper(a, spriteW, spriteH);
  const jit = (idx) => boilWobble(frame, seed, idx);

  ctx.save();
  ctx.shadowColor = 'transparent';
  ctx.shadowBlur = 0;
  ctx.shadowOffsetX = 0;
  ctx.shadowOffsetY = 0;
  fn(ctx, m, a, jit, frame);
  ctx.restore();
}
