// Scene v3: Full-screen 2.5D illustrated environments for Stickman Bill stories
// (No floating colored circles on blank paper — real rooms, streets, close-ups, NPCs, and smooth camera).
import { W, H, ctx, clamp, lerp, seg, eo, eio, eob } from './lib.js';
import { T } from './timing.js';
import * as K from './kit.js';

const P = K.P;

function drawText(str, x, y, sz = 32, col = '#111111') {
  ctx.save();
  ctx.font = `900 ${sz}px Inter, sans-serif`;
  ctx.fillStyle = col;
  ctx.textAlign = 'center';
  ctx.textBaseline = 'middle';
  ctx.fillText(str, x, y);
  ctx.restore();
}

function fillGrad(x, y, w, h, c0, c1) {
  const g = ctx.createLinearGradient(x, y, x, y + h);
  g.addColorStop(0, c0);
  g.addColorStop(1, c1);
  ctx.fillStyle = g;
  ctx.fillRect(x, y, w, h);
}

function drawNpcStickman({ x = 760, y = 1230, s = 0.85, flip = true, shirt = '#2C3E50', tie = '#111111', hat = '', emotion = 'neutral', bob = 0, a = 1 }) {
  ctx.save();
  ctx.globalAlpha = a;
  ctx.translate(x, y + bob);
  ctx.scale((flip ? -1 : 1) * s, s);
  ctx.lineCap = 'round';
  ctx.lineJoin = 'round';

  // Ground shadow
  ctx.fillStyle = 'rgba(17,17,17,0.16)';
  ctx.beginPath();
  ctx.ellipse(0, 12, 58, 14, 0, 0, Math.PI * 2);
  ctx.fill();

  // Legs
  ctx.strokeStyle = '#111111';
  ctx.lineWidth = 10;
  ctx.beginPath();
  ctx.moveTo(-14, -95); ctx.lineTo(-28, 6);
  ctx.moveTo(14, -95); ctx.lineTo(28, 6);
  ctx.stroke();

  // Torso / jacket
  ctx.fillStyle = shirt;
  ctx.strokeStyle = '#111111';
  ctx.lineWidth = 8;
  ctx.beginPath();
  ctx.roundRect(-42, -230, 84, 140, 22);
  ctx.fill();
  ctx.stroke();

  // Tie
  if (tie) {
    ctx.fillStyle = tie;
    ctx.beginPath();
    ctx.moveTo(0, -218); ctx.lineTo(10, -165); ctx.lineTo(0, -125); ctx.lineTo(-10, -165);
    ctx.closePath();
    ctx.fill();
  }

  // Arms
  ctx.strokeStyle = '#111111';
  ctx.lineWidth = 9;
  ctx.beginPath();
  ctx.moveTo(-42, -205); ctx.lineTo(-76, -120);
  ctx.moveTo(42, -205); ctx.lineTo(76, -120);
  ctx.stroke();

  // Head
  ctx.fillStyle = '#FFFDF7';
  ctx.lineWidth = 8;
  ctx.beginPath();
  ctx.arc(0, -285, 52, 0, Math.PI * 2);
  ctx.fill();
  ctx.stroke();

  // Eyes & mouth
  ctx.fillStyle = '#111111';
  ctx.beginPath();
  ctx.arc(-16, -292, 6, 0, Math.PI * 2);
  ctx.arc(16, -292, 6, 0, Math.PI * 2);
  ctx.fill();

  ctx.lineWidth = 5;
  ctx.beginPath();
  if (emotion === 'rage' || emotion === 'shock') {
    ctx.moveTo(-26, -308); ctx.lineTo(-8, -300);
    ctx.moveTo(26, -308); ctx.lineTo(8, -300);
    ctx.moveTo(-16, -262); ctx.quadraticCurveTo(0, -274, 16, -262);
  } else if (emotion === 'smug') {
    ctx.moveTo(-16, -266); ctx.quadraticCurveTo(0, -252, 18, -268);
  } else {
    ctx.moveTo(-14, -266); ctx.lineTo(14, -266);
  }
  ctx.stroke();

  // Optional hat
  if (hat === 'cap') {
    ctx.fillStyle = '#1F4E78';
    ctx.beginPath();
    ctx.arc(0, -315, 44, Math.PI, 0);
    ctx.fill();
    ctx.stroke();
  }
  ctx.restore();
}

// ─────────── FULL-SCREEN 2.5D ENVIRONMENTS ───────────

function envSuburbanMailbox(t) {
  // Sky & clouds
  fillGrad(0, 0, W, 1020, '#74B9FF', '#CFE9FF');
  ctx.fillStyle = 'rgba(255,255,255,0.85)';
  [[210 + Math.sin(t * 0.2) * 18, 220, 95], [760 - Math.sin(t * 0.18) * 14, 160, 110]].forEach(([cx, cy, r]) => {
    ctx.beginPath();
    ctx.arc(cx, cy, r * 0.65, 0, Math.PI * 2);
    ctx.arc(cx + r * 0.55, cy - 12, r * 0.5, 0, Math.PI * 2);
    ctx.arc(cx - r * 0.5, cy + 8, r * 0.45, 0, Math.PI * 2);
    ctx.fill();
  });

  // Suburban house in background
  ctx.fillStyle = '#E8DFCA';
  ctx.strokeStyle = '#111111';
  ctx.lineWidth = 7;
  ctx.beginPath(); ctx.rect(480, 520, 480, 380); ctx.fill(); ctx.stroke();
  ctx.fillStyle = '#C0392B';
  ctx.beginPath(); ctx.moveTo(440, 520); ctx.lineTo(720, 340); ctx.lineTo(1000, 520); ctx.closePath(); ctx.fill(); ctx.stroke();
  // Door & windows
  ctx.fillStyle = '#8E5A2B';
  ctx.beginPath(); ctx.rect(680, 690, 90, 210); ctx.fill(); ctx.stroke();
  ctx.fillStyle = '#AED6F1';
  ctx.beginPath(); ctx.rect(535, 620, 95, 95); ctx.rect(815, 620, 95, 95); ctx.fill(); ctx.stroke();

  // Green lawn & sidewalk
  fillGrad(0, 900, W, 1020, '#58B368', '#3B8C4B');
  ctx.fillStyle = '#D5D8DC';
  ctx.beginPath(); ctx.moveTo(0, 1260); ctx.lineTo(W, 1180); ctx.lineTo(W, 1920); ctx.lineTo(0, 1920); ctx.closePath(); ctx.fill();
  ctx.strokeStyle = '#111111'; ctx.lineWidth = 6; ctx.beginPath(); ctx.moveTo(0, 1260); ctx.lineTo(W, 1180); ctx.stroke();

  // Mailbox on post (right side)
  ctx.fillStyle = '#7F8C8D';
  ctx.beginPath(); ctx.rect(795, 860, 28, 390); ctx.fill(); ctx.stroke();
  ctx.fillStyle = '#2C3E50';
  ctx.beginPath(); ctx.roundRect(710, 760, 195, 115, 40); ctx.fill(); ctx.stroke();
  ctx.fillStyle = '#E74C3C';
  ctx.beginPath(); ctx.rect(875, 725, 16, 65); ctx.fill(); ctx.stroke();
}

function envAtmLobby(t) {
  // Modern cool-lit bank vestibule
  fillGrad(0, 0, W, 1180, '#2B3A4A', '#435A70');
  // Tiled wall grid
  ctx.strokeStyle = 'rgba(255,255,255,0.08)';
  ctx.lineWidth = 3;
  for (let x = 0; x <= W; x += 180) { ctx.beginPath(); ctx.moveTo(x, 0); ctx.lineTo(x, 1180); ctx.stroke(); }
  for (let y = 0; y <= 1180; y += 180) { ctx.beginPath(); ctx.moveTo(0, y); ctx.lineTo(W, y); ctx.stroke(); }

  // Floor
  fillGrad(0, 1180, W, 740, '#85929E', '#5D6D7E');
  ctx.strokeStyle = '#111111'; ctx.lineWidth = 7; ctx.beginPath(); ctx.moveTo(0, 1180); ctx.lineTo(W, 1180); ctx.stroke();

  // ATM machine (right-center)
  ctx.fillStyle = '#1B2631';
  ctx.beginPath(); ctx.roundRect(490, 330, 480, 920, 24); ctx.fill(); ctx.stroke();
  // Header sign
  ctx.fillStyle = '#1F618D';
  ctx.beginPath(); ctx.roundRect(525, 360, 410, 96, 12); ctx.fill(); ctx.stroke();
  drawText('FIRST HARBOR ATM', 730, 408, 32, '#FFFFFF', 'label');
  // Glowing screen
  ctx.fillStyle = '#AED6F1';
  ctx.beginPath(); ctx.roundRect(540, 490, 310, 220, 12); ctx.fill(); ctx.stroke();
  drawText('INSERT CHECK', 695, 595, 28, '#111111', 'label');
  // Deposit slot with subtle pulse
  const pulse = 0.65 + 0.35 * Math.sin(t * 5);
  ctx.fillStyle = `rgba(46, 204, 113, ${pulse.toFixed(2)})`;
  ctx.beginPath(); ctx.roundRect(560, 770, 240, 28, 6); ctx.fill(); ctx.stroke();
  // Keypad
  ctx.fillStyle = '#BDC3C7';
  ctx.beginPath(); ctx.roundRect(560, 840, 200, 130, 10); ctx.fill(); ctx.stroke();
}

function envBankCounter(t) {
  fillGrad(0, 0, W, 1080, '#F5E6C8', '#DFC99B');
  // Pillars & bank sign
  ctx.fillStyle = '#C9B182';
  ctx.strokeStyle = '#111111'; ctx.lineWidth = 6;
  ctx.beginPath(); ctx.rect(50, 0, 100, 1080); ctx.rect(930, 0, 100, 1080); ctx.fill(); ctx.stroke();
  ctx.fillStyle = '#1B4F72';
  ctx.beginPath(); ctx.roundRect(220, 140, 640, 110, 12); ctx.fill(); ctx.stroke();
  drawText('FIRST HARBOR BANK', 540, 195, 40, '#F7DC6F', 'label');

  // Teller glass window
  ctx.fillStyle = 'rgba(214, 234, 248, 0.55)';
  ctx.beginPath(); ctx.rect(240, 320, 600, 500); ctx.fill(); ctx.stroke();

  // Floor
  fillGrad(0, 1080, W, 840, '#B7950B', '#7D6608');
  // Marble counter
  ctx.fillStyle = '#784212';
  ctx.beginPath(); ctx.rect(0, 820, W, 320); ctx.fill(); ctx.stroke();
  ctx.fillStyle = '#F8F9F9';
  ctx.beginPath(); ctx.rect(0, 795, W, 45); ctx.fill(); ctx.stroke();
}

function envLawOffice(t) {
  // Warm bright wood-paneled office (readable on mobile + passes luma check)
  fillGrad(0, 0, W, 1140, '#D4B483', '#B08968');
  // Bookshelf
  ctx.fillStyle = '#8D5B36';
  ctx.strokeStyle = '#111111'; ctx.lineWidth = 6;
  ctx.beginPath(); ctx.rect(90, 200, 900, 620); ctx.fill(); ctx.stroke();
  const bookCols = ['#E74C3C', '#3498DB', '#2ECC71', '#F1C40F', '#9B59B6'];
  for (let row = 0; row < 3; row++) {
    const ry = 220 + row * 195;
    ctx.fillStyle = '#6E3B1E';
    ctx.fillRect(100, ry + 150, 880, 26);
    for (let bx = 120; bx < 940; bx += 54) {
      ctx.fillStyle = bookCols[(bx + row * 7) % bookCols.length];
      ctx.beginPath(); ctx.rect(bx, ry + 15, 42, 135); ctx.fill(); ctx.stroke();
    }
  }
  // Floor & desk foreground
  fillGrad(0, 1140, W, 780, '#D5C4A1', '#A89984');
  ctx.fillStyle = '#9C6644';
  ctx.beginPath(); ctx.rect(0, 960, W, 240); ctx.fill(); ctx.stroke();
}

function envKitchenTable(t) {
  // Warm kitchen wall + hanging lamp
  fillGrad(0, 0, W, 1120, '#FDF2E9', '#F5CBA7');
  // Hanging lamp
  ctx.strokeStyle = '#111111'; ctx.lineWidth = 8;
  ctx.beginPath(); ctx.moveTo(540, 0); ctx.lineTo(540, 210); ctx.stroke();
  ctx.fillStyle = '#2C3E50';
  ctx.beginPath(); ctx.moveTo(390, 320); ctx.lineTo(480, 210); ctx.lineTo(600, 210); ctx.lineTo(690, 320); ctx.closePath(); ctx.fill(); ctx.stroke();
  // Warm cone glow
  const lg = ctx.createRadialGradient(540, 340, 20, 540, 680, 520);
  lg.addColorStop(0, 'rgba(255, 236, 179, 0.45)');
  lg.addColorStop(1, 'rgba(255, 236, 179, 0)');
  ctx.fillStyle = lg; ctx.fillRect(0, 280, W, 900);

  // Checkered floor
  fillGrad(0, 1120, W, 800, '#D5D8DC', '#ABB2B9');
  ctx.fillStyle = 'rgba(33, 47, 61, 0.25)';
  for (let r = 0; r < 6; r++) {
    for (let c = 0; c < 8; c++) {
      if ((r + c) % 2 === 0) ctx.fillRect(c * 140, 1120 + r * 140, 140, 140);
    }
  }
  // Wooden table
  ctx.fillStyle = '#A0522D';
  ctx.beginPath(); ctx.rect(80, 940, 920, 120); ctx.fill(); ctx.stroke();
}

function envVaultRoom(t) {
  fillGrad(0, 0, W, 1220, '#D5DBE0', '#AAB7B8');
  fillGrad(0, 1220, W, 700, '#BDC3C7', '#95A5A6');
  // Giant steel vault door
  ctx.strokeStyle = '#111111'; ctx.lineWidth = 10;
  ctx.fillStyle = '#E5E8E8';
  ctx.beginPath(); ctx.arc(540, 720, 340, 0, Math.PI * 2); ctx.fill(); ctx.stroke();
  ctx.fillStyle = '#BFC9CA';
  ctx.beginPath(); ctx.arc(540, 720, 270, 0, Math.PI * 2); ctx.fill(); ctx.stroke();
  // Spokes
  ctx.save(); ctx.translate(540, 720); ctx.rotate(t * 0.25);
  for (let i = 0; i < 6; i++) {
    ctx.rotate(Math.PI / 3);
    ctx.beginPath(); ctx.moveTo(0, 0); ctx.lineTo(0, -140); ctx.stroke();
  }
  ctx.fillStyle = '#D4AC0D';
  ctx.beginPath(); ctx.arc(0, 0, 42, 0, Math.PI * 2); ctx.fill(); ctx.stroke();
  ctx.restore();
}

function envWoodDeskCloseup(t) {
  fillGrad(0, 0, W, H, '#8E5A2B', '#5C3317');
  ctx.strokeStyle = 'rgba(17,17,17,0.16)';
  ctx.lineWidth = 4;
  for (let y = 120; y < H; y += 160) {
    ctx.beginPath(); ctx.moveTo(0, y); ctx.lineTo(W, y + 18); ctx.stroke();
  }
}

// ─────────── CLOSE-UP IN-WORLD OBJECTS ───────────

function drawCheckCloseup(stampText = 'NON-NEGOTIABLE', amount = '$95,000.00', signer = 'PATRICK COMBS', lt = 0) {
  ctx.save();
  ctx.translate(540, 760);
  ctx.rotate(-0.04);
  ctx.shadowColor = 'rgba(0,0,0,0.32)';
  ctx.shadowBlur = 28;
  ctx.shadowOffsetY = 16;
  ctx.fillStyle = '#F7F5EA';
  ctx.strokeStyle = '#111111';
  ctx.lineWidth = 8;
  ctx.beginPath(); ctx.roundRect(-450, -230, 900, 460, 18); ctx.fill(); ctx.stroke();
  ctx.shadowColor = 'transparent';

  drawText('PRIZE CENTRAL', -240, -160, 34, '#1F4E78', 'label');
  drawText('NO. 1047', 310, -160, 26, '#555555', 'label');
  ctx.strokeStyle = '#333333'; ctx.lineWidth = 3;
  ctx.beginPath(); ctx.moveTo(-400, -45); ctx.lineTo(140, -45); ctx.moveTo(-400, 80); ctx.lineTo(400, 80); ctx.stroke();
  drawText(`PAY TO: ${signer}`, -140, -72, 26, '#111111', 'label');

  // Amount box
  ctx.fillStyle = '#FFFFFF';
  ctx.beginPath(); ctx.rect(175, -95, 235, 76); ctx.fill(); ctx.stroke();
  drawText(amount, 292, -57, 34, '#111111', 'label');

  // Red stamp animation
  const stampSc = lt < 0.25 ? lerp(1.5, 1.0, eo(lt / 0.25)) : 1.0;
  ctx.save();
  ctx.translate(150, 125);
  ctx.rotate(-0.14);
  ctx.scale(stampSc, stampSc);
  ctx.strokeStyle = P.red;
  ctx.lineWidth = 7;
  ctx.beginPath(); ctx.roundRect(-210, -42, 420, 84, 8); ctx.stroke();
  drawText(stampText, 0, 2, 34, P.red, 'label');
  ctx.restore();
  ctx.restore();
}

function drawPhoneBalance(amount = '+$95,000.00', status = 'DEPOSIT CLEARED') {
  ctx.save();
  ctx.translate(600, 730);
  ctx.fillStyle = '#34495E';
  ctx.strokeStyle = '#111111'; ctx.lineWidth = 10;
  ctx.beginPath(); ctx.roundRect(-210, -370, 420, 740, 44); ctx.fill(); ctx.stroke();
  ctx.fillStyle = '#FFFFFF';
  ctx.beginPath(); ctx.roundRect(-186, -330, 372, 660, 30); ctx.fill(); ctx.stroke();

  // Green checkmark
  ctx.fillStyle = '#27AE60';
  ctx.beginPath(); ctx.arc(0, -115, 68, 0, Math.PI * 2); ctx.fill();
  ctx.strokeStyle = '#FFFFFF'; ctx.lineWidth = 13;
  ctx.beginPath(); ctx.moveTo(-30, -112); ctx.lineTo(-6, -88); ctx.lineTo(32, -136); ctx.stroke();

  drawText('FIRST HARBOR BANK', 0, -245, 24, '#5D6D7E');
  drawText(status, 0, 14, 30, '#111111');
  drawText(amount, 0, 92, 52, '#27AE60');
  ctx.restore();
}

const ENVIRONMENTS = {
  suburban_mailbox: envSuburbanMailbox,
  atm_lobby: envAtmLobby,
  bank_counter: envBankCounter,
  law_office: envLawOffice,
  kitchen_table: envKitchenTable,
  vault_room: envVaultRoom,
  wood_desk: envWoodDeskCloseup,
};

export function buildShotsV3(script) {
  const N = script.lines.length;
  const L = (i) => (T.lines[i] ? T.lines[i].start : (i / N) * T.dur);
  const cues = [];
  const cue = (t, type, opts = {}) => cues.push({ t: +Math.max(0, t).toFixed(3), type, ...opts });
  const transCycle = ['whoosh', 'slide', 'pop', 'zip'];

  const shots = [];
  for (let i = 0; i < N; i++) {
    const ln = script.lines[i];
    const st = i === 0 ? 0 : L(i);
    const en = i < N - 1 ? L(i + 1) : T.dur;
    const d = Math.max(0.4, en - st);
    const sceneName = ln.scene || 'atm_lobby';
    const shotType = ln.shot || 'medium'; // 'wide' | 'medium' | 'closeup'
    const envFn = ENVIRONMENTS[sceneName] || envAtmLobby;
    const trans = transCycle[i % transCycle.length];

    // Guaranteed SFX on every beat + prop hit
    if (i > 0) cue(st, trans, { gain: 0.42 });
    const propSfx = ln.sfx || (shotType === 'closeup' ? 'pop' : 'thud');
    cue(st + Math.min(0.25, d * 0.15), propSfx, { gain: 0.55 });

    // Smooth camera (zero jerks)
    const camMove = i === 0 ? 'push_in' : i % 2 === 0 ? 'drift' : 'push_in';
    const bx = ln.bill?.x ?? (shotType === 'wide' ? 280 : 320);
    const by = ln.bill?.y ?? 1230;
    const bs = ln.bill?.s ?? (shotType === 'wide' ? 0.72 : 0.88);
    const bFlip = ln.bill?.flip ?? false;

    shots.push({
      id: 'S' + String(i + 1).padStart(2, '0'),
      at: st,
      beatIdx: i,
      totalBeats: N,
      v2Mode: true,
      bgBlurPx: 0,
      camMove,
      zoom: shotType === 'closeup' ? 0.05 : 0.035,
      panX: i % 2 === 0 ? 8 : -8,
      panY: i % 3 === 0 ? -4 : 4,
      tilt: 0,
      note: `v3 ${sceneName} (${shotType}): ${ln.vis || ''}`,
      drawPaper() {},
      drawBg(lt, _d, t) {
        envFn(t);
      },
      drawMid() {},
      draw(lt, _d, t) {
        const frame = Math.round(t * 30);
        const idleBob = Math.sin((frame / 30) * 3.0) * 2.5;

        if (shotType === 'closeup') {
          if (ln.closeup === 'check') {
            drawCheckCloseup(ln.vis_label || 'NON-NEGOTIABLE', ln.amount || '$95,000.00', ln.signer || 'PATRICK COMBS', lt);
          } else if (ln.closeup === 'phone_balance') {
            drawPhoneBalance(ln.amount || '+$95,000.00', ln.vis_label || 'DEPOSIT CLEARED');
          } else if (ln.vis) {
            K.prop(ln.vis, { x: 580, y: 740, s: 1.35, t: lt, label: ln.num_lab || ln.vis_label || '', num: ln.num || '28', numLab: ln.num_lab || 'DEADLINE', v: 0.8 });
          }
          // Keep subtle Bill reaction in corner if requested
          if (ln.show_bill) {
            K.man({ x: 200, y: 1250, s: 0.65, flip: false, pose: ln.pose || 'think', emotion: ln.emotion || 'neutral', bob: idleBob, t, frame, shotFrame: Math.round(lt * 30), seed: i + 1, a: 1 });
          }
        } else {
          // Characters inside the world
          K.man({
            x: bx, y: by, s: bs, flip: bFlip,
            pose: ln.pose || 'hip', emotion: ln.emotion || 'neutral',
            bob: idleBob, t, frame, shotFrame: Math.round(lt * 30), seed: i + 1,
            tellProgress: ln.tell ? eo(seg(lt, 0.05, 0.25)) * (1 - eo(seg(lt, 0.9, 1.2))) : 0,
            tellLabel: 'Trust me',
            a: 1,
          });
          if (ln.npc) {
            drawNpcStickman({ ...ln.npc, bob: idleBob * 0.7 });
          }
          if (ln.vis && ln.vis !== 'none') {
            const px = ln.prop_x ?? 720;
            const py = ln.prop_y ?? 780;
            const ps = ln.prop_s ?? (shotType === 'wide' ? 0.85 : 1.05);
            K.prop(ln.vis, { x: px, y: py, s: ps, t: lt, label: ln.vis_label || '', num: ln.num || '28', numLab: ln.num_lab || 'NOVEMBER', v: 0.8 });
          }
        }

        // Bold Frame-0 visual curiosity banner (Beat 0 only)
        if (i === 0 && script.hook_title) {
          const hookOut = eo(seg(lt, Math.max(0.5, d - 0.22), d));
          const hA = 1 - hookOut;
          if (hA > 0.01) {
            K.slab(540, 290, 960, 170, -0.015, '#FFFFFF', 0.94 * hA);
            K.serif(script.hook_title, 540, 290, 74, { a: hA, bar: P.kraft });
          }
        }
      },
    });
  }

  return { shots, cues };
}
