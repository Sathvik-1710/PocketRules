// Boot: fonts → script + timing → captions → shots. Then draw(t) renders film time t (pure function of t).
// window.OP is the API tools/capture.mjs drives: ready, bootError, duration(), draw(t), frame(t, q), cues(), shots().
import { W, H, setCtx, ctx, clamp, eo } from './core/lib.js';
import { T, loadTiming } from './core/timing.js';
import { buildCaptions, drawCaption, captionList } from './core/captions.js';
import { buildShots } from './shots.js';
import { loadBrand } from './core/brand.js';
import { evalCamera, applyParallax } from './core/camera.js';
import * as K from './core/kit.js';

const cv = document.getElementById('cv');
setCtx(cv.getContext('2d'));
const OP = (window.OP = { ready: false });

function applyDepthGrade(warmKey, navyCool) {
  if (warmKey > 0) {
    const g = ctx.createRadialGradient(W * 0.22, H * 0.18, 40, W * 0.28, H * 0.28, H * 0.80);
    g.addColorStop(0, `rgba(255, 214, 132, ${(0.15 * warmKey).toFixed(3)})`);
    g.addColorStop(0.45, `rgba(255, 218, 148, ${(0.06 * warmKey).toFixed(3)})`);
    g.addColorStop(1, 'rgba(255, 218, 148, 0)');
    ctx.fillStyle = g;
    ctx.fillRect(0, 0, W, H);
  }
  if (navyCool > 0) {
    // Deep navy perimeter shadows from head-fake beat onward while keeping paper center bright
    const g = ctx.createRadialGradient(W * 0.50, H * 0.45, W * 0.48, W * 0.50, H * 0.45, H * 0.78);
    g.addColorStop(0, 'rgba(14, 24, 56, 0)');
    g.addColorStop(0.65, `rgba(14, 24, 56, ${(0.05 * navyCool).toFixed(3)})`);
    g.addColorStop(1, `rgba(14, 24, 56, ${(0.20 * navyCool).toFixed(3)})`);
    ctx.fillStyle = g;
    ctx.fillRect(0, 0, W, H);
  }
  // Subtle corner vignette only (paper center stays bright crisp #F2F2F0; never pure #000000)
  const vig = ctx.createRadialGradient(W * 0.5, H * 0.46, W * 0.50, W * 0.5, H * 0.46, H * 0.78);
  vig.addColorStop(0, 'rgba(16, 24, 52, 0)');
  vig.addColorStop(1, 'rgba(16, 24, 52, 0.10)');
  ctx.fillStyle = vig;
  ctx.fillRect(0, 0, W, H);
}

function draw(t) {
  t = clamp(t, 0, T.dur - 1e-4);
  ctx.setTransform(1, 0, 0, 1, 0, 0); ctx.globalAlpha = 1; ctx.letterSpacing = '0px'; ctx.filter = 'none';
  ctx.fillStyle = '#F2F2F0'; ctx.fillRect(0, 0, W, H);
  const S = OP._shots; let i = S.length - 1; while (i > 0 && S[i].at > t) i--;
  const sh = S[i], end = i < S.length - 1 ? S[i + 1].at : T.dur, d = end - sh.at, lt = t - sh.at;
  // First-principles continuity: smooth continuous lighting ramp across film time t (zero beat-boundary snap)
  const prog = clamp(t / Math.max(0.1, T.dur));
  const warmKey = clamp(1 - prog * 1.8, 0, 1);
  const navyCool = clamp((prog - 0.45) * 2.0, 0, 1);
  K.setDepthState({ cool: navyCool });
  // 4-layer Depth Stack: crisp paper 0.25 -> blurred setting backdrop 0.25 -> shadowed mid 0.60 -> crisp hero 1.00 -> captions 0.00
  const cam = evalCamera(sh, lt, d, t);
  if (sh.drawPaper) {
    ctx.save(); applyParallax(cam, 0.25); sh.drawPaper(); ctx.restore();
  }
  if (sh.drawBg) {
    ctx.save(); applyParallax(cam, 0.25);
    const bgBlur = sh.bgBlurPx !== undefined ? sh.bgBlurPx : (sh.drawPaper ? 3.2 : 1.5);
    ctx.filter = bgBlur > 0.05 ? `blur(${bgBlur.toFixed(1)}px)` : 'none';
    sh.drawBg(lt, d, t); ctx.restore();
  }
  if (sh.drawMid) {
    ctx.save();
    applyParallax(cam, sh.v2Mode ? 0.85 : 0.60);
    ctx.shadowColor = `rgba(14, 24, 56, ${(0.18 + navyCool * 0.16).toFixed(3)})`;
    ctx.shadowBlur = 30;
    ctx.shadowOffsetX = 9;
    ctx.shadowOffsetY = 17;
    sh.drawMid(lt, d, t);
    ctx.restore();
  }
  ctx.save(); applyParallax(cam, 1.0);
  const prevSh = i > 0 ? S[i - 1] : null;
  const sameProp = !!(prevSh && prevSh.propId && sh.propId && prevSh.propId === sh.propId);
  if (!sameProp && prevSh && prevSh.drawPropOut && lt < 0.22) {
    prevSh.drawPropOut(lt / 0.22, t);
  }
  sh.draw(lt, d, t, prevSh);
  ctx.restore();
  K.setDepthState({ cool: 0 });
  ctx.filter = 'none';
  ctx.globalAlpha = 1; ctx.letterSpacing = '0px';
  applyDepthGrade(sh.v2Mode ? 0 : warmKey, sh.v2Mode ? 0 : navyCool * 0.5);
  if (sh.drawTransition) {
    sh.drawTransition(lt, d, t);
  }
  // White flash cut removed for true single-scene continuity
  // No black fade-in at t=0 so Shorts loop seamlessly from last frame back to frame 0
  drawCaption(t);
}

(async () => {
  try {
    await document.fonts.load('900 100px Inter');
    await loadBrand();
    await document.fonts.load('400 100px "Archivo Black"');
    const script = await (await fetch('script.json', { cache: 'no-store' })).json();
    await loadTiming();
    buildCaptions(script);
    const { shots, cues } = buildShots(script);
    shots.sort((a, b) => a.at - b.at);
    OP._shots = shots; OP.script = script;
    OP.duration = () => T.dur;
    OP.draw = draw;
    OP.frame = (t, q = 0.92) => { draw(t); return cv.toDataURL('image/jpeg', q); };
    OP.shots = () => shots.map((s, i) => ({ id: s.id, at: +s.at.toFixed(3), end: +(i < shots.length - 1 ? shots[i + 1].at : T.dur).toFixed(3), note: s.note || '' }));
    OP.captions = () => captionList().map((c) => ({ s: +c.s.toFixed(3), e: +c.e.toFixed(3), text: c.words.map((w) => (w.hi ? '*' : '') + w.txt).join(' ') }));
    OP.cues = () => cues.slice().sort((a, b) => a.t - b.t);
    OP.testCharacterFrame = (opts = {}) => {
      const { character = 'bill', pose = 'hip', emotion = 'neutral', x = 540, y = 1230, s = 0.9, flip = false, frame = 15, shotFrame = 3, spinFrame = null, seed = 42, q = 0.95 } = opts;
      ctx.setTransform(1, 0, 0, 1, 0, 0); ctx.globalAlpha = 1; ctx.filter = 'none';
      K.paper();
      if (character === 'creddy') {
        K.creddy({ x, y, s, flip, pose, t: frame / 30, frame, seed, bob: 0, sway: 0, rot: 0, a: 1 });
      } else if (character === 'penny') {
        K.penny({ x, y, s, flip, pose, t: frame / 30, frame, spinFrame, seed, bob: 0, sway: 0, rot: 0, a: 1 });
      } else {
        K.man({ x, y, s, flip, pose, emotion, t: frame / 30, frame, shotFrame, seed, bob: 0, sway: 0, rot: 0, a: 1 });
      }
      return cv.toDataURL('image/png', q);
    };
    OP.testDualBillPenny = (opts = {}) => {
      const { billPose = 'hip', pennyPose = 'neutral', pennySpinFrame = null, billX = 310, pennyX = 760, y = 1230, s = 0.9, frame = 15, seed = 42, q = 0.95 } = opts;
      ctx.setTransform(1, 0, 0, 1, 0, 0); ctx.globalAlpha = 1; ctx.filter = 'none';
      K.paper();
      K.man({ x: billX, y, s, flip: false, pose: billPose, emotion: 'neutral', t: frame / 30, frame, seed, bob: 0, sway: 0, rot: 0, a: 1 });
      K.penny({ x: pennyX, y, s, flip: true, pose: pennyPose, t: frame / 30, frame, spinFrame: pennySpinFrame, seed, bob: 0, sway: 0, rot: 0, a: 1 });
      return cv.toDataURL('image/png', q);
    };
    OP.ready = true;
    // preview mode (not capture): play in real time, ?t=12.3 to hold a frame
    const q = new URLSearchParams(location.search);
    if (!q.has('capture')) {
      if (q.has('t')) draw(+q.get('t'));
      else {
        const audio = new Audio('data/mix.wav'); let t0 = null;
        const btn = document.getElementById('play'); btn.hidden = false;
        btn.onclick = () => { btn.hidden = true; t0 = performance.now(); audio.currentTime = 0; audio.play().catch(() => {}); };
        const loop = (now) => { const t = t0 == null ? 0 : (now - t0) / 1000; draw(t0 == null ? 0 : t); if (t0 != null && t > T.dur) { t0 = null; btn.hidden = false; } requestAnimationFrame(loop); };
        requestAnimationFrame(loop);
      }
    }
  } catch (e) { OP.bootError = String(e && e.stack || e); console.error(e); }
})();
