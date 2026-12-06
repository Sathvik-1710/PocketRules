// Captions, Pocket Rules style B: 1-3 words, Archivo Black, ink text with a paper outline,
// keyword on a tilted kraft chip, danger words on a red chip (white text).
// Each script line has "caps": "WHAT IF *YOU | SWALLOW !GUM?"  ("|" = next caption, "*" = chip word, "!" = red chip word).
// Danger words (DANGER below) always get the red chip. Without "caps", the line is chunked automatically.
import { ctx, clamp, lerp, seg, eob } from './lib.js';
import { T, lineWords } from './timing.js';

// safe zone: nothing in the bottom 300 px or the right 140 px (Shorts buttons); chips add ~24 px each side
export const CAP = { y: 1400, size: 132, maxW: 800 };
export const PAL = { ink: '#111111', paper: '#F2F2F0', kraft: '#D9A441', red: '#C62828' };
const DANGER = /^(SCARCITY|EXPIRING|MISSING|FEAR|ACCIDENT|RUSH|TRICK|LOSE|LOSS|WASTE|BROKE|TRAP|DEBT|PANIC|MYTH|SCAM|RISK|DANGER)$/;
let caps = [];
let cleanMode = false;

function autoChunks(text) {
  const ws = text.toUpperCase().split(/\s+/).filter(Boolean), out = [];
  for (let i = 0; i < ws.length;) { const n = ws.length - i === 4 ? 2 : Math.min(3, ws.length - i); out.push(ws.slice(i, i + n)); i += n; }
  return out.map((c) => { const k = c.reduce((b, w, j) => (w.replace(/[^A-Z]/g, '').length > c[b].replace(/[^A-Z]/g, '').length ? j : b), 0); return c.map((w, j) => (j === k ? '*' + w : w)).join(' '); });
}

export function buildCaptions(script) {
  caps = [];
  cleanMode = script?.caption_style === 'clean';
  script.lines.forEach((ln, i) => {
    const chunks = (ln.caps ? ln.caps.split('|') : autoChunks(ln.text)).map((s) => s.trim()).filter(Boolean);
    const ws = lineWords(i); if (!ws.length) return;
    const counts = chunks.map((c) => c.split(/\s+/).length), N = counts.reduce((a, b) => a + b, 0);
    const nm = (w) => String(w).toLowerCase().replace(/[^a-z0-9']+/g, '');
    let acc = 0, from = 0;
    chunks.forEach((c, j) => {
      const first = nm(c.split(/\s+/)[0].replace(/[*!]/g, ''));
      let idx = j === 0 ? 0 : ws.findIndex((w, k) => k > from && first && (nm(w.w) === first || (first.length > 2 && nm(w.w).startsWith(first))));
      if (idx < 0) idx = Math.max(from + (j ? 1 : 0), Math.min(ws.length - 1, Math.round(acc * ws.length / N)));
      acc += counts[j]; from = idx;
      const chunkWords = c.split(/\s+/);
      caps.push({
        line: i, s: Math.max(0, ws[idx].s),
        words: chunkWords.map((w) => {
          const txt = w.replace(/[*!]/g, '');
          const danger = w.startsWith('!') || DANGER.test(txt.toUpperCase().replace(/[^A-Z]/g, ''));
          return { txt, hi: w.startsWith('*') || danger, danger };
        }),
      });
    });
  });
  caps.forEach((c, k) => {
    const next = caps[k + 1], lineEnd = T.lines[c.line].end;
    const rawEnd = next ? (next.s - lineEnd > 0.7 && next.line !== c.line ? lineEnd + 0.35 : next.s) : T.dur;
    c.e = Math.max(c.s + 0.08, rawEnd);
  });
  return caps;
}
export const captionList = () => caps;

export function drawCaption(t) {
  const c = caps.find((c) => t >= c.s && t < c.e); if (!c) return;
  const lt = t - c.s, size = cleanMode ? 88 : CAP.size;
  ctx.font = `400 ${size}px "Archivo Black", Inter, sans-serif`; ctx.letterSpacing = '-1px';
  const sp = size * 0.3;
  c.words.forEach((w) => (w.w = ctx.measureText(w.txt).width));
  const width = (ws) => ws.reduce((a, w) => a + w.w, 0) + sp * (ws.length - 1);
  let lines = [c.words];
  if (width(c.words) > CAP.maxW && c.words.length > 1) {
    let best = null;
    for (let i = 1; i < c.words.length; i++) { const a = c.words.slice(0, i), b = c.words.slice(i), m = Math.max(width(a), width(b)); if (!best || m < best.m) best = { m, l: [a, b] }; }
    lines = best.l;
  }
  const fit = Math.min(1, CAP.maxW / (Math.max(...lines.map(width)) + 48));
  const sc = (lt < 0.18 ? lerp(cleanMode ? 0.88 : 0.7, 1, eob(seg(lt, 0, 0.18))) : 1) * fit;
  ctx.save(); ctx.translate(540, cleanMode ? 1470 : CAP.y); ctx.scale(sc, sc);
  ctx.textBaseline = 'middle'; ctx.textAlign = 'left'; ctx.lineJoin = 'round';
  const lh = size * 1.12, y0 = -(lines.length - 1) * lh / 2;
  lines.forEach((ln, li) => {
    let x = -width(ln) / 2; const y = y0 + li * lh;
    for (const w of ln) {
      if (cleanMode) {
        ctx.shadowColor = 'rgba(0,0,0,0.65)'; ctx.shadowBlur = 12; ctx.shadowOffsetY = 5;
        ctx.lineWidth = 14; ctx.strokeStyle = '#111111'; ctx.strokeText(w.txt, x, y);
        ctx.fillStyle = w.danger ? '#FF6B6B' : (w.hi ? '#FFE066' : '#FFFFFF');
        ctx.fillText(w.txt, x, y);
        ctx.shadowColor = 'transparent';
      } else if (w.hi) {
        const cw = w.w + 44, ch = size * 1.0;
        ctx.save(); ctx.translate(x + w.w / 2, y + 4); ctx.rotate(li % 2 ? 0.035 : -0.035);
        ctx.fillStyle = w.danger ? PAL.red : PAL.kraft; ctx.beginPath(); ctx.roundRect(-cw / 2, -ch / 2, cw, ch, 12); ctx.fill(); ctx.restore();
        ctx.fillStyle = w.danger ? '#FFFFFF' : PAL.ink; ctx.fillText(w.txt, x, y);
      } else {
        ctx.lineWidth = 22; ctx.strokeStyle = PAL.paper; ctx.strokeText(w.txt, x, y);
        ctx.fillStyle = PAL.ink; ctx.fillText(w.txt, x, y);
      }
      x += w.w + sp;
    }
  });
  ctx.letterSpacing = '0px'; ctx.restore();
}
