import { ctx, C, clamp, rr, circle, ell, line, bigText } from './lib.js';

const IMG_CACHE = new Map();

export function loadPropImg(src) {
  if (IMG_CACHE.has(src)) return IMG_CACHE.get(src);
  const img = new Image();
  img._loaded = false;
  img.onload = () => { img._loaded = true; };
  img.src = src;
  IMG_CACHE.set(src, img);
  return img;
}

export const dollarHeadImg = loadPropImg('assets/props/dollar-face.png');

export function dollarStickman(x, y, opts = {}) {
  const s = opts.s ?? 1.4;
  const bob = opts.bob ?? 0;
  const flip = opts.flip ? -1 : 1;

  ctx.save();
  ctx.translate(x, y + bob);
  ctx.scale(s * flip, s);
  ctx.lineCap = 'round';
  ctx.lineJoin = 'round';

  const ink = C.ink || '#0B1220';
  ctx.strokeStyle = ink;
  ctx.fillStyle = ink;
  ctx.lineWidth = 7;

  // Legs
  line(0, 115, -36, 235, ink, 7);
  line(0, 115, 38, 235, ink, 7);

  // Feet
  ell(-44, 240, 18, 7, '#FFFFFF', 0);
  ctx.lineWidth = 5; ctx.strokeStyle = ink; ctx.stroke();
  ell(46, 240, 18, 7, '#FFFFFF', 0);
  ctx.stroke();

  // Torso
  line(0, 10, 0, 118, ink, 7);

  // Black tie
  ctx.fillStyle = ink;
  ctx.beginPath();
  ctx.moveTo(-10, 10);
  ctx.lineTo(10, 10);
  ctx.lineTo(5, 22);
  ctx.lineTo(13, 76);
  ctx.lineTo(0, 92);
  ctx.lineTo(-13, 76);
  ctx.lineTo(-5, 22);
  ctx.closePath();
  ctx.fill();

  // Right arm (hand on hip)
  ctx.beginPath();
  ctx.moveTo(-2, 16);
  ctx.lineTo(-42, 68);
  ctx.lineTo(-6, 96);
  ctx.strokeStyle = ink;
  ctx.lineWidth = 7;
  ctx.stroke();
  ctx.beginPath();
  ctx.arc(-4, 102, 9, 0.3, Math.PI * 1.65);
  ctx.lineWidth = 5;
  ctx.stroke();

  // Left arm (gesturing outward)
  const wave = Math.sin((opts.t ?? 0) * 6) * 6;
  ctx.beginPath();
  ctx.moveTo(2, 16);
  ctx.lineTo(46, 62 + wave * 0.4);
  ctx.lineTo(96, 44 + wave);
  ctx.lineWidth = 7;
  ctx.stroke();
  ell(108, 42 + wave, 18, 8, '#FFFFFF', -0.15);
  ctx.lineWidth = 5; ctx.strokeStyle = ink; ctx.stroke();

  // Dollar bill head
  const hw = 116, hh = 142;
  const hx = -hw / 2, hy = -hh + 8;

  ctx.save();
  rr(hx, hy, hw, hh, 6);
  ctx.clip();

  if (dollarHeadImg && dollarHeadImg._loaded && dollarHeadImg.naturalWidth > 0) {
    const nw = dollarHeadImg.naturalWidth, nh = dollarHeadImg.naturalHeight;
    ctx.drawImage(
      dollarHeadImg,
      nw * 0.36, nh * 0.22,
      nw * 0.28, nh * 0.20,
      hx, hy, hw, hh
    );
  } else {
    rr(hx, hy, hw, hh, 6);
    ctx.fillStyle = '#D9E4D6';
    ctx.fill();
    circle(0, hy + hh * 0.48, 36, '#5A7A62');
    bigText('$100', 0, hy + 22, 22, '#1E3A28');
  }
  ctx.restore();

  rr(hx, hy, hw, hh, 6);
  ctx.lineWidth = 6;
  ctx.strokeStyle = ink;
  ctx.stroke();

  if (opts.label) {
    bigText(opts.label, 0, hy - 26, 28, C.yellow || '#FFD60A');
  }

  ctx.restore();
}

export function drawContextProp(kind, x, y, s = 1, p = 1, extra = '') {
  const k = clamp(p, 0, 1.3);
  if (k <= 0.01) return;

  ctx.save();
  ctx.translate(x, y);
  ctx.scale(s * k, s * k);
  ctx.lineCap = 'round';
  ctx.lineJoin = 'round';

  const ink = C.ink || '#0B1220';

  if (kind === 'clock') {
    rr(-110, -75, 220, 150, 22);
    ctx.fillStyle = ink; ctx.fill();
    bigText(extra || '02:59', 0, 4, 62, C.red || '#FF3B30');
  } else if (kind === 'tag') {
    ctx.rotate(-0.14);
    rr(-115, -52, 230, 104, 18);
    ctx.fillStyle = C.yellow || '#FFD60A'; ctx.fill();
    ctx.lineWidth = 7; ctx.strokeStyle = ink; ctx.stroke();
    circle(-82, 0, 10, ink);
    bigText(extra || '-$47', 14, 2, 46, ink);
  } else if (kind === 'cart') {
    ctx.strokeStyle = ink; ctx.lineWidth = 8;
    line(-85, -55, -55, -55, ink, 8);
    line(-55, -55, -35, 25, ink, 8);
    line(-35, 25, 65, 25, ink, 8);
    line(65, 25, 85, -35, ink, 8);
    line(-50, -25, 78, -25, ink, 7);
    circle(-25, 48, 14, ink);
    circle(50, 48, 14, ink);
  } else if (kind === 'wallet') {
    rr(-95, -60, 190, 120, 18);
    ctx.fillStyle = '#7C4D2B'; ctx.fill();
    ctx.lineWidth = 7; ctx.strokeStyle = ink; ctx.stroke();
    rr(25, -24, 72, 48, 10);
    ctx.fillStyle = C.yellow || '#FFD60A'; ctx.fill();
    ctx.stroke();
    circle(52, 0, 7, ink);
  } else {
    ctx.beginPath();
    ctx.moveTo(0, -80);
    ctx.lineTo(85, 65);
    ctx.lineTo(-85, 65);
    ctx.closePath();
    ctx.fillStyle = C.red || '#FF3B30'; ctx.fill();
    ctx.lineWidth = 7; ctx.strokeStyle = ink; ctx.stroke();
    bigText(extra || '!', 0, 14, 68, '#FFFFFF');
  }

  ctx.restore();
}
