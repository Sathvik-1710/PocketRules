import { drawPaper, drawStickman } from './core/brand.js';
﻿// WHAT IF A COUNTDOWN MAKES YOU SPEND?: the shot list for the Inside Out urgency short.
import { ctx, C, W, H, TAU, clamp, lerp, seg, eo, eio, eob, rnd, rr, circle, ell, line, fillAll, bigText } from './core/lib.js';
import { L, Le, Wd, WdOr, T } from './core/timing.js';
import * as K from './core/kit.js';
import { dollarStickman, drawContextProp } from './core/props.js';

function phone(x, y, s, hasScreen) {
  ctx.save(); ctx.translate(x, y); ctx.scale(s, s);
  rr(-70, -130, 140, 260, 24); ctx.fillStyle = C.ink; ctx.fill();
  if (hasScreen) {
    rr(-60, -110, 120, 200, 18); ctx.fillStyle = C.white; ctx.fill();
  }
  rr(-30, -120, 60, 12, 6); ctx.fillStyle = C.white; ctx.fill(); // Top bar
  ctx.restore();
}

function drawCountdownBanner(x, y, s, text, alpha) {
  ctx.save(); ctx.translate(x, y); ctx.scale(s, s); ctx.globalAlpha = alpha;
  rr(-200, -40, 400, 80, 16); ctx.fillStyle = C.red; ctx.fill();
  bigText(text, 0, 0, 40, C.white);
  ctx.restore();
}

function drawCountdownClock(x, y, s, mins, secs) {
  ctx.save(); ctx.translate(x, y); ctx.scale(s, s);
  const w = 380, h = 260;
  rr(-w / 2, -h / 2, w, h, 30); ctx.fillStyle = C.ink; ctx.fill();
  bigText(`${mins}:${String(secs).padStart(2, '0')}`, 0, 0, 110, C.red);
  ctx.restore();
}

function brain(x, y, glow, pulse) {
  ctx.save(); ctx.translate(x, y);
  const r = 100;
  const alpha = 0.5 + glow * 0.5; // Controls overall visibility/brightness
  const emissive = pulse * 0.8; // Controls pulsating glow

  ctx.globalAlpha = alpha;
  circle(0, 0, r, C.cyan); // Base brain color
  // Add some brainy texture
  for (let i = 0; i < 5; i++) {
    const rx = r * (0.6 + rnd(i * 10) * 0.2);
    const ry = r * (0.6 + rnd(i * 11) * 0.2);
    const ex = x + Math.cos(rnd(i * 12) * TAU) * r * 0.3;
    const ey = y + Math.sin(rnd(i * 13) * TAU) * r * 0.3;
    ell(ex, ey, rx, ry, C.xnavy, rnd(i * 14) * TAU);
  }
  ctx.globalAlpha = 1;

  // Pulsating red warning
  if (emissive > 0.01) {
    ctx.save();
    ctx.globalAlpha = emissive;
    circle(0, 0, r * (1 + pulse * 0.1), `rgba(255, 0, 0, ${emissive})`); // Red pulsating glow
    ctx.restore();
  }
  ctx.restore();
}

function product(x, y, s) {
  ctx.save(); ctx.translate(x, y); ctx.scale(s, s);
  rr(-100, -150, 200, 300, 20); ctx.fillStyle = C.white; ctx.fill(); ctx.lineWidth = 8; ctx.strokeStyle = C.ink; ctx.stroke();
  rr(-80, -130, 160, 20, 8); ctx.fillStyle = C.ink; ctx.fill();
  bigText('LIMITED EDITION', 0, -120, 18, C.white);
  rr(-80, -100, 160, 200, 12); ctx.fillStyle = C.cyan; ctx.fill();
  bigText('AWESOME GADGET', 0, 0, 32, C.ink);
  ctx.restore();
}

export function buildShots() {
  const S = [], CUES = [];
  const add = (o) => (S.push(o), o);
  const cue = (t, type, o = {}) => CUES.push({ t: +t.toFixed(3), type, ...o });
  const cut = (i) => (i === 0 ? 0 : L(i) - 0.08);

  // â”€â”€ 0 Â· HOOK: hero stares at phone with countdown banner â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€
  {
    const st = cut(0), gulp = WdOr('buy', 0) - st, shock = WdOr('now', 0) - st;
    add({ id: 'S01', at: st, cam: [540, 820], note: 'room, phone with countdown, gulp, shock',
      draw(lt) {
        K.room();
        const arm = K.armPose(K.ARM.down, K.ARM.mouth, eio(seg(lt, 0.1, 0.4)));
        const shocked = lt > shock;
        const shake = shocked ? Math.sin(lt * 70) * 6 * Math.max(0, 1 - (lt - shock) * 2) : 0;
        K.man({ x: 540 + shake, y: 1180, s: 1.6, arm,
          holding: (x, y) => phone(x, y, 1, lt < gulp + 0.3),
          mouth: shocked ? 'o' : lt < 0.35 ? 'smile' : 'flat', eyes: shocked ? 'wide' : 'n', brow: shocked ? 1 : 0 });
        if (lt < gulp + 0.3) drawCountdownClock(540, 560, 1.2, 180, 0.6);
        if (lt > gulp && lt < gulp + 0.75) bigText('GULP!', 830, 560, 92, C.white, -0.18, eob(seg(lt, gulp, gulp + 0.15)));
        K.shockLines(540, 625, 300, shocked ? clamp((lt - shock) * 5) : 0);
      } });
    cue(st + 0.2, 'pop', { gain: 0.6 }); cue(st + gulp, 'gulp'); cue(st + shock, 'boing', { gain: 0.5 });
  }

  // â”€â”€ 1 Â· X-RAY HEAD: brain glows, red warning pulse â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€
  {
    const st = cut(1), pulse = WdOr('scarcity', 2) - st + 0.1;
    add({ id: 'S02', at: st, cam: [540, 1050], zoom: 0.3, note: 'x-ray head, brain glows cyan, red warning pulse on "scarcity"',
      draw(lt, d, t) {
        K.xray(t);
        const brainGlow = eo(seg(lt, 0.1, 0.8));
        const warnPulse = lt > pulse ? Math.sin(lt * 8) * 0.5 + 0.5 : 0;
        K.man({ x: 540, y: 1120, s: 1.5, xray: true, mouth: 'o', eyes: 'wide', brow: 1 });
        ctx.save(); ctx.translate(540, 680); ctx.scale(1.5, 1.5);
        brain(0, 0, brainGlow, warnPulse);
        ctx.restore();
      } });
    cue(st, 'whoosh'); cue(st + 0.2, 'slide', { dur: 1.5 }); cue(st + pulse, 'alarm', { dur: 1.0 });
  }

  // â”€â”€ 2 Â· COUNTDOWN CLOSE-UP: digits large, stopwatch spins â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€
  {
    const st = cut(2);
    add({ id: 'S03', at: st, cam: [540, 900], note: 'countdown digits large, stopwatch spins',
      draw(lt, d, t) {
        ctx.fillStyle = C.navy; ctx.fillRect(-300, -300, W + 600, H + 600);
        const mins = Math.max(0, 3 - Math.floor(lt / 1.5)), secs = Math.floor((lt % 1.5) * 40);
        drawCountdownClock(540, 720, 3.0, mins, secs);
        K.stopwatch(540, 1100, 1.2, lt * 14);
        K.pill('3 HOURS LEFT', 540, 300, 80, '#FFFFFF', '#C62828', eob(seg(lt, 0.1, 0.4)));
      } });
    cue(st, 'whoosh'); cue(st, 'tock', { gain: 0.7 }); cue(st + 1.5, 'tock', { gain: 0.7 });
  }

  // â”€â”€ 3 Â· PRODUCT RARITY: product with tags â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€
  {
    const st = cut(3), rare = WdOr('rare', 3) - st, expire = WdOr('expiring', 3) - st, val = WdOr('valuable', 3) - st;
    add({ id: 'S04', at: st, cam: [540, 820], note: 'product box, tags pulse on rare/expiring, red X on "change"',
      draw(lt, d, t) {
        ctx.fillStyle = C.bg; ctx.fillRect(-300, -300, W + 600, H + 600);
        product(540, 820, 1.5);
        if (lt > rare) {
          const p = eob(seg(lt, rare, rare + 0.3));
          K.tag('RARE', 540, 300, 540, 700, 80, p);
        }
        if (lt > expire) {
          const p = eob(seg(lt, expire, expire + 0.3));
          K.tag('EXPIRING', 540, 300, 540, 700, 80, p);
        }
        if (lt > val) K.redX(540, 700, 1.5, eo(seg(lt, val, val + 0.2)));
      } });
    cue(st, 'whoosh'); cue(st + rare, 'pop'); cue(st + expire, 'pop'); cue(st + val, 'slam');
  }

  // â”€â”€ 4 Â· RUSH vs DESIRE â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€
  {
    const st = cut(4), rush = WdOr('rush', 5) - st, desire = WdOr('desire', 5) - st, missing = WdOr('missing', 5) - st;
    add({ id: 'S05', at: st, cam: [540, 800], note: 'heart beats, red X on "desire", warning on "missing"',
      draw(lt, d, t) {
        ctx.fillStyle = C.navy; ctx.fillRect(-300, -300, W + 600, H + 600);
        const beat = Math.abs(Math.sin(lt * 4));
        K.heart(540, 700, 2.0, beat);
        K.pill('RUSH', 540, 300, 70, C.ink, C.red, lt > rush ? eob(seg(lt, rush, rush + 0.3)) : 0);
        if (lt > desire) {
          const p = eo(seg(lt, desire, desire + 0.25));
          K.redX(540, 700, lerp(1.5, 1, p), clamp(p * 2));
          K.pill('DESIRE', 540, 430, 60, C.ink, C.white, eob(seg(lt, desire, desire + 0.3)));
        }
        if (lt > missing) {
          K.warning(540, 1000, eob(seg(lt, missing, missing + 0.3)));
          K.pill('FEAR OF MISSING OUT', 540, 1200, 50, C.red, C.white, eob(seg(lt, missing, missing + 0.3)));
        }
      } });
    cue(st, 'whoosh'); cue(st + rush, 'thud'); cue(st + desire, 'slam'); cue(st + missing, 'alarm', { dur: 1.5 });
  }

  // â”€â”€ 5 Â· WAIT IT OUT â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€
  {
    const st = cut(5), wait = WdOr('wait', 6) - st, ten = WdOr('ten', 6) - st, minutes = WdOr('minutes', 6) - st;
    add({ id: 'S06', at: st, cam: [540, 760], note: 'calendar flips 10 MINUTES, stopwatch spins',
      draw(lt, d, t) {
        ctx.fillStyle = C.bg; ctx.fillRect(-300, -300, W + 600, H + 600);
        const drop = eob(seg(lt, 0, 0.5));
        K.calendar(540, lerp(-400, 600, drop), 1.2, '10', 'MINUTES', lerp(-0.3, -0.05, drop));
        K.stopwatch(800, 1100, 1.0, lt * 20);
        if (lt > wait) K.pill('WAIT', 540, 300, 80, C.ink, C.cyan, eob(seg(lt, wait, wait + 0.3)));
      } });
    cue(st, 'whoosh'); cue(st + 0.3, 'thud'); cue(st + 1.0, 'tock'); cue(st + 2.0, 'tock');
  }

  // â”€â”€ 6 Â· PUNCHLINE: hero wags finger, "you won't" â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€
  {
    const st = cut(6), most = WdOr('time', 7) - st, wont = WdOr('won', 7) - st;
    add({ id: 'S07', at: st, cam: [540, 760], note: 'hero wags finger, smirks at camera',
      draw(lt) {
        K.room();
        const p = eio(seg(lt, 0, 0.5));
        K.man({ x: 540, y: 1290, s: 2.0, arm: K.armPose(K.ARM.down, K.ARM.point, p),
          finger: lt > 0.35 ? Math.sin(lt * 11) * 0.35 : 0,
          mouth: lt > wont ? 'grin' : 'smirk', brow: 0.3, smirk: true });
        if (lt > most) K.pill('MOST OF THE TIME', 540, 300, 55, C.ink, C.white, eob(seg(lt, most, most + 0.4)));
        if (lt > wont) K.pill('YOU WON\'T', 540, 400, 65, C.ink, C.yellow, eob(seg(lt, wont, wont + 0.4)));
      } });
    cue(st, 'whoosh'); cue(st + wont, 'pop', { gain: 0.6 });
  }

  // ── 7 · OUTRO: Pocket Rules brand card ─────────────────────────────────
  if (T.lines.length > 8) {
    const st = cut(8);
    add({ id: 'S08', at: st, cam: [540, 820], note: 'Pocket Rules outro card',
      draw(lt) {
        ctx.fillStyle = C.navy; ctx.fillRect(-300, -300, W + 600, H + 600);
        // Ensure red background uses brand deep red for max contrast
        ctx.fillStyle = C.red || '#C62828'; ctx.fillRect(-350, 660, 700, 50); // background fill
        K.pill('POCKET RULES', 540, 680, 84, C.ink, C.yellow, eob(seg(lt, 0.05, 0.35)));
        K.pill('FOLLOW FOR THE NEXT RULE', 540, 820, 44, '#FFFFFF', '#C62828', eob(seg(lt, 0.25, 0.55)));
      } });
    cue(st, 'whoosh'); cue(st + 0.15, 'pop', { gain: 0.7 });
  }

  // ── 8 · DOLLAR STICKMAN: behavioral finance mascot & context props ───
  if (T.lines.length > 7) {
    const st = cut(7);
    add({ id: 'S09', at: st, cam: [540, 820], note: 'Dollar stickman with context props',
      draw(lt, d, t) {
        drawPaper();
        const enter = eob(seg(lt, 0, 0.4));
        const bob = Math.sin(t * 5) * 8;
        drawStickman(540, 1290, { s: 0.72 * enter, bob, t });
      } });
    cue(st, 'whoosh'); cue(st + 0.2, 'pop', { gain: 0.7 });
  }

  return { shots: S, cues: CUES };
}



