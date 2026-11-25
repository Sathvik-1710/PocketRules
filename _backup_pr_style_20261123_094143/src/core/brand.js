// Pocket Rules brand layer: paper background + stickman sprite. Never throws; falls back if files are missing.
import { ctx, W, H } from './lib.js';
const B = { paper: null, man: null };
const load = (src) => new Promise((res) => {
  const im = new Image();
  im.onload = () => res(im);
  im.onerror = () => { console.warn('brand asset missing: ' + src); res(null); };
  im.src = src;
});
export async function loadBrand() {
  [B.paper, B.man] = await Promise.all([load('assets/brand/paper_grid.png'), load('assets/brand/stickman.png')]);
}
export function drawPaper() {
  ctx.fillStyle = '#F2F2F0'; ctx.fillRect(-300, -300, W + 600, H + 600);
  if (B.paper) { ctx.drawImage(B.paper, 0, 0, W, H); return; }
  ctx.strokeStyle = '#9AA0A6'; ctx.lineWidth = 1.5; ctx.beginPath();
  for (let x = 46; x < W; x += 52) { ctx.moveTo(x, 0); ctx.lineTo(x, H); }
  for (let y = 25; y < H; y += 52) { ctx.moveTo(0, y); ctx.lineTo(W, y); }
  ctx.stroke();
}
// x = centre, footY = where the feet stand. s = scale (1 = about 1000 px tall), bob = vertical offset, t = film time
export function drawStickman(x, footY, o = {}) {
  if (!B.man) return;
  const s = o.s ?? 1, bob = o.bob ?? 0, t = o.t ?? 0;
  const h = 1000 * s, w = h * B.man.width / B.man.height;
  ctx.save(); ctx.translate(x, footY + bob); ctx.rotate(Math.sin(t * 2.2) * 0.02);
  ctx.drawImage(B.man, -w / 2, -h, w, h);
  ctx.restore();
}