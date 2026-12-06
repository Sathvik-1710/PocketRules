import React from 'react';
import * as THREE from 'three';
import type {Tod} from '../../engine/look/look';
import {shotAt, pop} from '../../engine/core/clock';
import {BespokeSet} from '../../engine/core/setBuilder';
import {CoinStack, MoneyBag} from '../../engine/props/ActionProps';
import {ROOM_DEFS} from './solids';
import {PALETTE as P} from './look';
import type {Stage} from './stage';

export const AUDIO: {voice: string | null; bed: string | null} = {
  voice: '06_grand_slam_offer/voice.wav',
  bed: '06_grand_slam_offer/bed.wav',
};

export const useSetData = () => ({});

type Props = {d: any; f: number; st: Stage; cam: THREE.Vector3; vel: (THREE.Vector3 | null)[]; tod: Tod};

// ---------- Shared matte, bloom-safe materials ----------
const brassMat    = new THREE.MeshToonMaterial({color: P.brass});
const goldMat     = new THREE.MeshToonMaterial({color: P.gold});
const walnutMat   = new THREE.MeshToonMaterial({color: P.walnut});
const oakMat      = new THREE.MeshToonMaterial({color: P.oak});
const paperMat    = new THREE.MeshToonMaterial({color: P.paper});
const creamMat    = new THREE.MeshToonMaterial({color: P.cream});
const inkMat      = new THREE.MeshToonMaterial({color: P.ink});
const greenMat    = new THREE.MeshToonMaterial({color: P.green});
const redMat      = new THREE.MeshToonMaterial({color: P.red});
const nightMat    = new THREE.MeshToonMaterial({color: P.night});
const gymMatTile  = new THREE.MeshToonMaterial({color: '#3a4254'});
const skyMat      = new THREE.MeshBasicMaterial({color: '#9fc4e8'});
const skylineMat  = new THREE.MeshBasicMaterial({color: '#6b7e96'});
const sheenMat    = new THREE.MeshBasicMaterial({color: P.cream, transparent: true, opacity: 0.22});
const unitBox     = new THREE.BoxGeometry(1, 1, 1);
const unitPlane   = new THREE.PlaneGeometry(1, 1);

// ---------- Cached CanvasTexture card/screen builder ----------
const TEX_CACHE = new Map<string, THREE.MeshBasicMaterial>();
function cardMat(key: string, w: number, h: number, draw: (g: CanvasRenderingContext2D, w: number, h: number) => void): THREE.MeshBasicMaterial {
  const hit = TEX_CACHE.get(key);
  if (hit) return hit;
  if (typeof document === 'undefined') {
    const m = new THREE.MeshBasicMaterial({color: P.cream});
    TEX_CACHE.set(key, m);
    return m;
  }
  const c = document.createElement('canvas');
  c.width = w; c.height = h;
  const g = c.getContext('2d')!;
  draw(g, w, h);
  const tex = new THREE.CanvasTexture(c);
  tex.colorSpace = THREE.SRGBColorSpace;
  tex.anisotropy = 4;
  const m = new THREE.MeshBasicMaterial({map: tex});
  TEX_CACHE.set(key, m);
  return m;
}

function drawLines(
  g: CanvasRenderingContext2D,
  w: number,
  h: number,
  bg: string,
  border: string,
  lines: {text: string; color?: string; size?: number; y?: number; bold?: boolean}[]
) {
  g.fillStyle = bg;
  g.fillRect(0, 0, w, h);
  g.strokeStyle = border;
  g.lineWidth = Math.max(8, Math.round(w * 0.025));
  g.strokeRect(g.lineWidth / 2, g.lineWidth / 2, w - g.lineWidth, h - g.lineWidth);
  g.textAlign = 'center';
  g.textBaseline = 'middle';
  const step = h / (lines.length + 1);
  lines.forEach((ln, i) => {
    const sz = ln.size ?? Math.round(h * 0.16);
    g.font = `${ln.bold === false ? '600' : '900'} ${sz}px "Arial Black", Impact, sans-serif`;
    g.fillStyle = ln.color ?? P.ink;
    g.fillText(ln.text, w / 2, ln.y ?? step * (i + 1));
  });
}

// ---------- Pre-built crisp diegetic textures ----------
const matRuleBoard = () => cardMat('rule_board', 640, 260, (g, w, h) =>
  drawLines(g, w, h, P.green, P.brass, [
    {text: 'VALUE EQUATION', color: P.cream, size: 32, y: 46},
    {text: 'OUTCOME  ·  TIME', color: P.goldPop, size: 42, y: 120},
    {text: 'EFFORT  ·  MATH', color: P.cream, size: 42, y: 192},
  ])
);

const matGrowthChart = () => cardMat('growth_chart', 512, 340, (g, w, h) => {
  drawLines(g, w, h, P.cream, P.brass, [{text: '90-DAY PROOF', color: P.ink, size: 32, y: 40}]);
  g.strokeStyle = P.oak; g.lineWidth = 3;
  for (let y = 90; y <= 290; y += 50) { g.beginPath(); g.moveTo(50, y); g.lineTo(460, y); g.stroke(); }
  g.strokeStyle = P.green; g.lineWidth = 12; g.lineCap = 'round';
  g.beginPath(); g.moveTo(60, 275); g.lineTo(160, 240); g.lineTo(260, 195); g.lineTo(360, 135); g.lineTo(445, 82); g.stroke();
  g.fillStyle = P.gold; g.beginPath(); g.arc(445, 82, 14, 0, Math.PI * 2); g.fill();
});

const matStudioSign = () => cardMat('studio_sign', 512, 192, (g, w, h) =>
  drawLines(g, w, h, P.night, P.gold, [
    {text: 'MARCO MEDIA', color: P.goldPop, size: 48, y: 66},
    {text: '10X RESULTS STUDIO', color: P.cream, size: 28, y: 132},
  ])
);

const matGymBanner = () => cardMat('gym_banner', 640, 180, (g, w, h) =>
  drawLines(g, w, h, P.night, P.brass, [
    {text: 'IRONWORKS GYM', color: P.goldPop, size: 44, y: 58},
    {text: 'DAY 45  ·  NO SHORTCUTS', color: P.cream, size: 28, y: 126},
  ])
);

const matGymPoster = () => cardMat('gym_poster', 384, 512, (g, w, h) =>
  drawLines(g, w, h, P.cream, P.red, [
    {text: 'WORKOUT LOG', color: P.ink, size: 34, y: 74},
    {text: 'DAY 1: 208', color: P.red, size: 42, y: 185},
    {text: 'DAY 45: 200', color: P.night, size: 42, y: 295},
    {text: 'KEEP GOING', color: P.green, size: 36, y: 410},
  ])
);

const matCalendarCard = () => cardMat('desk_cal', 256, 256, (g, w, h) =>
  drawLines(g, w, h, P.cream, P.red, [
    {text: 'DEADLINE', color: P.red, size: 30, y: 52},
    {text: '90', color: P.ink, size: 96, y: 145},
    {text: 'DAYS', color: P.green, size: 32, y: 215},
  ])
);

const matTwentyBill = () => cardMat('twenty_bill', 512, 240, (g, w, h) => {
  drawLines(g, w, h, P.green, '#1d5e3a', [
    {text: '$20', color: P.cream, size: 112, y: 112},
    {text: 'TWENTY BUCKS', color: P.goldPop, size: 28, y: 196},
  ]);
  g.strokeStyle = P.cream; g.lineWidth = 4; g.strokeRect(24, 24, w - 48, h - 48);
});

const matLaptopScreen = (mode: 'hook' | 'setup' | 'act1' | 'climax' | 'payoff') => {
  if (mode === 'hook') return cardMat('lap_hook', 512, 320, (g, w, h) =>
    drawLines(g, w, h, P.night, P.red, [
      {text: 'RECEIPT', color: P.cream, size: 34, y: 58},
      {text: '$97 COURSE', color: P.goldPop, size: 54, y: 145},
      {text: 'WAITING...', color: P.red, size: 40, y: 235},
    ])
  );
  if (mode === 'climax') return cardMat('lap_climax', 512, 320, (g, w, h) =>
    drawLines(g, w, h, P.night, P.green, [
      {text: 'DAY 90: -22 LBS', color: P.goldPop, size: 44, y: 66},
      {text: 'OUTCOME · TIME · EFFORT', color: P.cream, size: 28, y: 145},
      {text: '142 COMMENTS: TEMPLATE?!', color: P.green, size: 28, y: 232},
    ])
  );
  if (mode === 'payoff') return cardMat('lap_payoff', 512, 320, (g, w, h) =>
    drawLines(g, w, h, P.night, P.brass, [
      {text: 'MARCO: HOW?!', color: P.red, size: 40, y: 74},
      {text: 'YOU: I DID THE', color: P.cream, size: 36, y: 158},
      {text: 'WORK YOU SOLD.', color: P.goldPop, size: 40, y: 232},
    ])
  );
  return cardMat('lap_plan', 512, 320, (g, w, h) =>
    drawLines(g, w, h, P.night, P.green, [
      {text: 'MY 90-DAY PLAN', color: P.cream, size: 36, y: 80},
      {text: 'COOK · TRAIN · DAILY', color: P.goldPop, size: 36, y: 175},
    ])
  );
};

const matNotebook = () => cardMat('notebook_plan', 512, 640, (g, w, h) => {
  drawLines(g, w, h, P.paper, P.walnut, [
    {text: 'THE REAL MATH', color: P.red, size: 38, y: 72},
    {text: 'DREAM: -20 LBS', color: P.ink, size: 40, y: 190},
    {text: 'TIME: 90 DAYS', color: P.ink, size: 40, y: 310},
    {text: 'WORK: COOK +', color: P.green, size: 38, y: 430},
    {text: 'TRAIN DAILY', color: P.green, size: 38, y: 510},
  ]);
  g.strokeStyle = P.oak; g.lineWidth = 3;
  for (let y = 130; y < 580; y += 60) { g.beginPath(); g.moveTo(40, y); g.lineTo(472, y); g.stroke(); }
});

const matMarcoScreen = (mode: 'setup' | 'but1' | 'act2' | 'but2' | 'crash') => {
  if (mode === 'setup') return cardMat('marco_10k', 512, 320, (g, w, h) =>
    drawLines(g, w, h, P.night, P.gold, [
      {text: '$10K / MONTH!', color: P.goldPop, size: 52, y: 86},
      {text: 'DREAM OR SCAM?', color: P.cream, size: 36, y: 172},
      {text: 'JOIN FOR $97', color: P.green, size: 34, y: 248},
    ])
  );
  if (mode === 'act2') return cardMat('marco_stripe', 512, 320, (g, w, h) =>
    drawLines(g, w, h, P.night, P.gold, [
      {text: 'STRIPE BALANCE', color: P.cream, size: 30, y: 62},
      {text: '$50,000 / DAY', color: P.goldPop, size: 50, y: 150},
      {text: 'VIP TIER: $2,000', color: P.green, size: 36, y: 238},
    ])
  );
  if (mode === 'but2') return cardMat('marco_404', 512, 320, (g, w, h) =>
    drawLines(g, w, h, '#3a1414', P.red, [
      {text: 'POST DELETED', color: P.cream, size: 40, y: 80},
      {text: '404 DEAD LINK', color: P.goldPop, size: 44, y: 164},
      {text: 'VIP CHAT: SILENT', color: P.red, size: 34, y: 242},
    ])
  );
  return cardMat('marco_exposed', 512, 320, (g, w, h) =>
    drawLines(g, w, h, '#3a1414', P.red, [
      {text: 'EXPOSED!', color: P.goldPop, size: 52, y: 92},
      {text: 'REFUNDS: $0', color: P.cream, size: 42, y: 196},
    ])
  );
};

const matSarahCard = (gainedBack: boolean) => gainedBack
  ? cardMat('sarah_back', 420, 520, (g, w, h) =>
      drawLines(g, w, h, P.paper, P.red, [
        {text: 'MONTH 2', color: P.ink, size: 36, y: 78},
        {text: 'SARAH:', color: P.ink, size: 42, y: 165},
        {text: 'GAINED IT', color: P.red, size: 48, y: 265},
        {text: 'ALL BACK', color: P.red, size: 48, y: 345},
        {text: '[DELETED]', color: P.night, size: 32, y: 440},
      ])
    )
  : cardMat('sarah_win', 420, 520, (g, w, h) =>
      drawLines(g, w, h, P.cream, P.gold, [
        {text: 'CASE STUDY', color: P.green, size: 32, y: 68},
        {text: 'SARAH', color: P.ink, size: 46, y: 148},
        {text: '-30 LBS!', color: P.red, size: 62, y: 244},
        {text: 'IN 20 DAYS', color: P.ink, size: 36, y: 332},
        {text: '"ATE PIZZA!"', color: P.green, size: 38, y: 425},
      ])
    );

const matScaleDisplay = () => cardMat('gym_scale', 384, 256, (g, w, h) =>
  drawLines(g, w, h, P.night, P.brass, [
    {text: '200 LBS', color: P.cream, size: 60, y: 84},
    {text: 'DOWN 8 LBS', color: P.goldPop, size: 42, y: 174},
  ])
);

const matLeakBoard = () => cardMat('leak_board', 512, 384, (g, w, h) =>
  drawLines(g, w, h, P.night, P.red, [
    {text: 'LEAKED VIP VIDEO', color: P.goldPop, size: 36, y: 58},
    {text: 'MACROS = COPY PASTE', color: P.cream, size: 30, y: 148},
    {text: 'COACH = A BOT', color: P.red, size: 36, y: 230},
    {text: 'GUARANTEE = $0', color: P.cream, size: 32, y: 312},
  ])
);

const matMap = () => cardMat('map_prop', 512, 512, (g, w, h) => {
  drawLines(g, w, h, P.paper, P.walnut, [
    {text: 'THE MAP', color: P.ink, size: 44, y: 74},
    {text: 'NO WALK =', color: P.red, size: 42, y: 388},
    {text: '0 MILES', color: P.red, size: 46, y: 446},
  ]);
  g.strokeStyle = P.red; g.lineWidth = 10; g.setLineDash([18, 12]);
  g.beginPath(); g.moveTo(85, 310); g.bezierCurveTo(160, 140, 320, 320, 415, 165); g.stroke();
  g.setLineDash([]);
  g.fillStyle = P.green; g.beginPath(); g.arc(85, 310, 18, 0, Math.PI * 2); g.fill();
  g.fillStyle = P.gold; g.beginPath(); g.arc(415, 165, 18, 0, Math.PI * 2); g.fill();
});

const matResultBoard = () => cardMat('result_board', 560, 340, (g, w, h) =>
  drawLines(g, w, h, P.green, P.gold, [
    {text: '90 DAYS: -22 LBS', color: P.goldPop, size: 42, y: 66},
    {text: 'OUTCOME · TIME · EFFORT', color: P.cream, size: 30, y: 162},
    {text: 'COMMENTS: TEMPLATE?!', color: P.goldPop, size: 32, y: 258},
  ])
);

const matAlertCard = (text: string, key: string) => cardMat(key, 384, 128, (g, w, h) =>
  drawLines(g, w, h, P.red, P.cream, [{text, color: P.cream, size: 34, y: 64}])
);

// ---------- Reusable 3D Architectural Dressing ----------
const PizzaSlice: React.FC<{pos: [number, number, number]; ry?: number; sc?: number}> = ({pos, ry = 0, sc = 1}) => (
  <group position={pos} rotation={[0, ry, 0]} scale={sc}>
    <mesh position={[0, 0.01, 0]} material={creamMat} castShadow><cylinderGeometry args={[0.2, 0.16, 0.02, 16]} /></mesh>
    <mesh position={[0, 0.032, 0]} material={goldMat} castShadow><cylinderGeometry args={[0.14, 0.14, 0.02, 3]} /></mesh>
    <mesh position={[0, 0.04, -0.11]} rotation={[0, 0, Math.PI / 2]} material={oakMat}><cylinderGeometry args={[0.022, 0.022, 0.22, 8]} /></mesh>
    {[[-0.03, -0.02], [0.04, -0.01], [0.0, 0.05]].map(([x, z], i) => (
      <mesh key={i} position={[x, 0.045, z]} material={redMat}><cylinderGeometry args={[0.022, 0.022, 0.008, 10]} /></mesh>
    ))}
  </group>
);

const PottedPlant: React.FC<{pos: [number, number, number]; sc?: number}> = ({pos, sc = 1}) => (
  <group position={pos} scale={sc}>
    <mesh position={[0, 0.2, 0]} material={redMat} castShadow><cylinderGeometry args={[0.18, 0.13, 0.4, 12]} /></mesh>
    <mesh position={[0, 0.42, 0]} material={walnutMat}><cylinderGeometry args={[0.16, 0.16, 0.04, 12]} /></mesh>
    <mesh position={[0, 0.68, 0]} material={greenMat} castShadow><dodecahedronGeometry args={[0.28, 0]} /></mesh>
    <mesh position={[-0.14, 0.58, 0.1]} material={greenMat} castShadow><dodecahedronGeometry args={[0.18, 0]} /></mesh>
    <mesh position={[0.15, 0.62, -0.08]} material={greenMat} castShadow><dodecahedronGeometry args={[0.17, 0]} /></mesh>
  </group>
);

const OfficeChair: React.FC<{pos: [number, number, number]; ry?: number; seatCol?: THREE.Material}> = ({pos, ry = 0, seatCol = nightMat}) => (
  <group position={pos} rotation={[0, ry, 0]}>
    <mesh position={[0, 0.04, 0]} scale={[0.48, 0.05, 0.48]} geometry={unitBox} material={inkMat} />
    <mesh position={[0, 0.24, 0]} material={inkMat}><cylinderGeometry args={[0.035, 0.035, 0.4, 8]} /></mesh>
    <mesh position={[0, 0.46, 0]} scale={[0.52, 0.08, 0.5]} geometry={unitBox} material={seatCol} castShadow />
    <mesh position={[0, 0.82, -0.22]} scale={[0.48, 0.64, 0.07]} geometry={unitBox} material={seatCol} castShadow />
  </group>
);

const StudioSoftbox: React.FC<{pos: [number, number, number]; ry?: number}> = ({pos, ry = 0}) => (
  <group position={pos} rotation={[0, ry, 0]}>
    <mesh position={[0, 0.85, 0]} material={inkMat}><cylinderGeometry args={[0.025, 0.04, 1.7, 8]} /></mesh>
    <mesh position={[0, 0.15, -0.15]} rotation={[0.4, 0, 0]} material={inkMat}><cylinderGeometry args={[0.015, 0.015, 0.4, 6]} /></mesh>
    <mesh position={[0, 0.15,  0.15]} rotation={[-0.4, 0, 0]} material={inkMat}><cylinderGeometry args={[0.015, 0.015, 0.4, 6]} /></mesh>
    <mesh position={[0, 1.82, 0]} rotation={[0.15, 0, 0]} scale={[0.56, 0.44, 0.18]} geometry={unitBox} material={inkMat} castShadow />
    <mesh position={[0, 1.82, 0.1]} rotation={[0.15, 0, 0]} scale={[0.50, 0.38, 1]} geometry={unitPlane} material={creamMat} />
  </group>
);

const LaptopFrame: React.FC<{pos: [number, number, number]; ry?: number; screenMat: THREE.Material}> = ({pos, ry = 0, screenMat}) => (
  <group position={pos} rotation={[0, ry, 0]}>
    <mesh position={[0, 0.016, 0]} scale={[0.58, 0.032, 0.38]} geometry={unitBox} material={inkMat} castShadow />
    <mesh position={[0, 0.034, 0.02]} scale={[0.48, 0.006, 0.22]} geometry={unitBox} material={oakMat} />
    <group position={[0, 0.03, -0.18]} rotation={[-0.2, 0, 0]}>
      <mesh position={[0, 0.19, 0]} scale={[0.58, 0.38, 0.026]} geometry={unitBox} material={nightMat} castShadow />
      <mesh position={[0, 0.19, 0.016]} scale={[0.52, 0.32, 1]} geometry={unitPlane} material={screenMat} />
    </group>
  </group>
);

export const SetBefore: React.FC<Props> = ({f}) => {
  const s = shotAt(f);
  const clockHandRot = -(f / 1800) * Math.PI * 2;
  const bookColors = [redMat, greenMat, nightMat, brassMat, walnutMat];

  return (
    <group>
      {/* Room walls + light oak floor + solid desks + enclosed gym */}
      <BespokeSet defs={ROOM_DEFS} floorColor={P.floor} floorMat="wood" floorSize={[20, 20]} />

      {/* ===== WAINSCOTING + BRASS CHAIR RAIL ===== */}
      <mesh position={[0, 0.58, -9.82]} scale={[19.8, 1.16, 0.06]} geometry={unitBox} material={oakMat} receiveShadow />
      <mesh position={[0, 1.18, -9.80]} scale={[19.8, 0.07, 0.08]} geometry={unitBox} material={brassMat} />
      <mesh position={[-9.82, 0.58, 0]} scale={[0.06, 1.16, 19.8]} geometry={unitBox} material={oakMat} receiveShadow />
      <mesh position={[-9.80, 1.18, 0]} scale={[0.08, 0.07, 19.8]} geometry={unitBox} material={brassMat} />
      <mesh position={[9.82, 0.58, 0]} scale={[0.06, 1.16, 19.8]} geometry={unitBox} material={oakMat} receiveShadow />
      <mesh position={[9.80, 1.18, 0]} scale={[0.08, 0.07, 19.8]} geometry={unitBox} material={brassMat} />

      {/* ===== OPEN ARCHITECTURAL CEILING RAFTERS ===== */}
      {[-7.5, -3.5, 0.5, 4.5].map((z, i) => (
        <mesh key={'beam' + i} position={[0, 5.38, z]} scale={[19.6, 0.18, 0.26]} geometry={unitBox} material={walnutMat} castShadow />
      ))}

      {/* ===== SUNLIT EXTERIOR WINDOWS (Home Office & Studio) ===== */}
      <group position={[-9.82, 2.7, -2.2]}>
        <mesh scale={[0.08, 2.3, 3.2]} geometry={unitBox} material={brassMat} />
        <mesh position={[0.05, 0, 0]} rotation={[0, Math.PI / 2, 0]} scale={[3.0, 2.1, 1]} geometry={unitPlane} material={skyMat} />
        <mesh position={[0.06, -0.55, -0.7]} rotation={[0, Math.PI / 2, 0]} scale={[0.6, 0.9, 1]} geometry={unitPlane} material={skylineMat} />
        <mesh position={[0.06, -0.45, 0.1]} rotation={[0, Math.PI / 2, 0]} scale={[0.7, 1.1, 1]} geometry={unitPlane} material={skylineMat} />
        <mesh position={[0.06, -0.6, 0.9]} rotation={[0, Math.PI / 2, 0]} scale={[0.55, 0.8, 1]} geometry={unitPlane} material={skylineMat} />
        <mesh position={[0.07, 0, 0]} scale={[0.04, 2.1, 0.07]} geometry={unitBox} material={walnutMat} />
        <mesh position={[0.07, 0.15, 0]} scale={[0.04, 0.07, 3.0]} geometry={unitBox} material={walnutMat} />
      </group>
      <group position={[-6.8, 2.7, -9.82]}>
        <mesh scale={[2.8, 2.2, 0.08]} geometry={unitBox} material={brassMat} />
        <mesh position={[0, 0, 0.05]} scale={[2.6, 2.0, 1]} geometry={unitPlane} material={skyMat} />
        <mesh position={[-0.6, -0.5, 0.06]} scale={[0.6, 0.9, 1]} geometry={unitPlane} material={skylineMat} />
        <mesh position={[0.5, -0.45, 0.06]} scale={[0.7, 1.05, 1]} geometry={unitPlane} material={skylineMat} />
        <mesh position={[0, 0, 0.07]} scale={[0.07, 2.0, 0.04]} geometry={unitBox} material={walnutMat} />
        <mesh position={[0, 0.1, 0.07]} scale={[2.6, 0.07, 0.04]} geometry={unitBox} material={walnutMat} />
      </group>

      {/* ===== HOME OFFICE ARCHITECTURAL WORLD-BUILDING ===== */}
      {/* Full framed office divider + pillar separating Home Office from Studio (zero floating edges) */}
      <group position={[-0.1, 0, -4.0]}>
        <mesh position={[0, 1.2, 0]} scale={[0.18, 2.4, 4.4]} geometry={unitBox} material={oakMat} castShadow receiveShadow />
        <mesh position={[0, 2.42, 0]} scale={[0.24, 0.1, 4.48]} geometry={unitBox} material={brassMat} />
        <mesh position={[0, 2.7, -2.1]} scale={[0.3, 5.4, 0.3]} geometry={unitBox} material={walnutMat} castShadow />
        <mesh position={[0, 2.7,  2.1]} scale={[0.3, 5.4, 0.3]} geometry={unitBox} material={walnutMat} castShadow />
      </group>
      {/* Bookshelf + storage boxes + floor lamp behind Hero Desk */}
      <group position={[-4.85, 0, -3.9]}>
        <mesh position={[0, 1.15, 0]} scale={[1.6, 2.3, 0.44]} geometry={unitBox} material={walnutMat} castShadow />
        {[0.55, 1.1, 1.65].map((y, r) => (
          <group key={'sh' + r} position={[0, y, 0.06]}>
            <mesh scale={[1.46, 0.05, 0.38]} geometry={unitBox} material={oakMat} />
            {[-0.5, -0.28, -0.06, 0.16, 0.38].map((x, b) => (
              <mesh key={'bk' + b} position={[x, 0.18, 0]} scale={[0.12, 0.32, 0.26]} geometry={unitBox} material={bookColors[(r + b) % bookColors.length]} castShadow />
            ))}
          </group>
        ))}
      </group>
      {/* Tall Brass Floor Lamp beside bookshelf */}
      <group position={[-5.95, 0, -2.4]}>
        <mesh position={[0, 0.04, 0]} material={brassMat}><cylinderGeometry args={[0.18, 0.22, 0.08, 14]} /></mesh>
        <mesh position={[0, 0.95, 0]} material={brassMat}><cylinderGeometry args={[0.025, 0.025, 1.85, 10]} /></mesh>
        <mesh position={[0, 1.92, 0]} material={creamMat} castShadow><cylinderGeometry args={[0.2, 0.3, 0.34, 16]} /></mesh>
      </group>
      <PottedPlant pos={[-5.4, 0, -1.5]} sc={1.15} />
      <OfficeChair pos={[-3.0, 0, -2.92]} ry={0} seatCol={greenMat} />

      {/* Eye-level Back Wall Boards (Home Office side) */}
      <mesh position={[-3.1, 2.25, -9.78]} scale={[2.5, 1.05, 0.05]} geometry={unitBox} material={brassMat} />
      <mesh position={[-3.1, 2.25, -9.74]} scale={[2.35, 0.92, 1]} geometry={unitPlane} material={matRuleBoard()} />
      <mesh position={[-3.1, 3.55, -9.78]} scale={[1.8, 1.2, 0.05]} geometry={unitBox} material={walnutMat} />
      <mesh position={[-3.1, 3.55, -9.74]} scale={[1.68, 1.1, 1]} geometry={unitPlane} material={matGrowthChart()} />
      {/* Animated Brass Wall Clock */}
      <group position={[-0.85, 3.45, -9.78]}>
        <mesh rotation={[Math.PI / 2, 0, 0]} material={brassMat}><cylinderGeometry args={[0.42, 0.42, 0.06, 24]} /></mesh>
        <mesh position={[0, 0, 0.035]} rotation={[Math.PI / 2, 0, 0]} material={creamMat}><cylinderGeometry args={[0.35, 0.35, 0.02, 24]} /></mesh>
        <mesh position={[0, 0.1, 0.05]} scale={[0.025, 0.22, 0.02]} geometry={unitBox} material={inkMat} />
        <group position={[0, 0, 0.055]} rotation={[0, 0, clockHandRot]}>
          <mesh position={[0, 0.12, 0]} scale={[0.02, 0.24, 0.02]} geometry={unitBox} material={redMat} />
        </group>
      </group>

      {/* ===== MARCO STUDIO ENCLOSED BACKDROP (extends all the way from x=0 to x=10 right wall) ===== */}
      <group position={[5.0, 0, -8.2]}>
        <mesh position={[0, 2.2, 0]} scale={[10.0, 4.4, 0.14]} geometry={unitBox} material={nightMat} receiveShadow />
        {[-4.5, -3.7, -2.9, -2.1, -1.3, -0.5, 0.3, 1.1, 1.9, 2.7, 3.5, 4.3].map((x, i) => (
          <mesh key={'slat' + i} position={[x, 2.2, 0.09]} scale={[0.1, 4.2, 0.05]} geometry={unitBox} material={walnutMat} />
        ))}
        {/* Studio neon-brass header strip */}
        <mesh position={[0, 4.25, 0.1]} scale={[9.8, 0.08, 0.08]} geometry={unitBox} material={brassMat} />
        {/* Studio sign at eye level */}
        <mesh position={[-1.2, 2.85, 0.1]} scale={[2.4, 0.9, 0.06]} geometry={unitBox} material={brassMat} />
        <mesh position={[-1.2, 2.85, 0.14]} scale={[2.28, 0.78, 1]} geometry={unitPlane} material={matStudioSign()} />
        {/* Trophy shelf behind Marco */}
        <mesh position={[-1.2, 1.85, 0.28]} scale={[4.6, 0.08, 0.44]} geometry={unitBox} material={walnutMat} castShadow />
        {[-2.8, -1.8, -0.8, 0.2].map((x, i) => (
          <group key={'tr' + i} position={[x, 1.89, 0.28]}>
            <mesh position={[0, 0.05, 0]} material={inkMat}><boxGeometry args={[0.18, 0.1, 0.18]} /></mesh>
            <mesh position={[0, 0.24, 0]} material={goldMat} castShadow><cylinderGeometry args={[0.11, 0.05, 0.28, 12]} /></mesh>
          </group>
        ))}
      </group>
      {/* Flanking Studio Softboxes + Plant + Chair */}
      <StudioSoftbox pos={[1.55, 0, -6.9]} ry={0.35} />
      <StudioSoftbox pos={[6.25, 0, -6.8]} ry={-0.35} />
      <PottedPlant pos={[6.75, 0, -5.6]} sc={1.2} />
      <OfficeChair pos={[3.75, 0, -6.9]} ry={0} seatCol={redMat} />

      {/* ===== ZONE RUGS (y=0.008, cleanly below cast FLOOR_Y=0.02) ===== */}
      <mesh position={[-3.0, 0.008, -1.5]} rotation={[-Math.PI / 2, 0, 0]} scale={[4.4, 3.2, 1]} geometry={unitPlane} material={greenMat} receiveShadow />
      <mesh position={[3.75, 0.008, -5.4]} rotation={[-Math.PI / 2, 0, 0]} scale={[6.0, 3.4, 1]} geometry={unitPlane} material={nightMat} receiveShadow />
      <mesh position={[-1.8, 0.008, 4.4]} rotation={[-Math.PI / 2, 0, 0]} scale={[7.8, 3.8, 1]} geometry={unitPlane} material={gymMatTile} receiveShadow />

      {/* ===== PROTAGONIST DESK LAYERED TACTILE PROPS (desk top = y 0.78) ===== */}
      <group position={[-3.0, 0.78, -2.0]}>
        {/* Dark desk blotter mat */}
        <mesh position={[0, 0.005, 0.06]} scale={[1.3, 0.01, 0.62]} geometry={unitBox} material={nightMat} />
        {/* Coffee mug + saucer */}
        <mesh position={[-0.78, 0.01, 0.28]} material={creamMat}><cylinderGeometry args={[0.09, 0.08, 0.016, 14]} /></mesh>
        <mesh position={[-0.78, 0.08, 0.28]} material={redMat} castShadow><cylinderGeometry args={[0.06, 0.055, 0.14, 14]} /></mesh>
        {/* Banker lamp */}
        <group position={[-0.92, 0, -0.24]}>
          <mesh position={[0, 0.02, 0]} material={brassMat}><cylinderGeometry args={[0.1, 0.12, 0.04, 14]} /></mesh>
          <mesh position={[0, 0.22, 0]} material={brassMat}><cylinderGeometry args={[0.02, 0.02, 0.4, 10]} /></mesh>
          <mesh position={[0, 0.42, 0.04]} material={greenMat} castShadow><boxGeometry args={[0.24, 0.1, 0.16]} /></mesh>
        </group>
        {/* Desktop 90-day calendar tent */}
        <group position={[-0.58, 0, -0.26]} rotation={[0, 0.22, 0]}>
          <mesh position={[0, 0.11, 0]} rotation={[-0.22, 0, 0]} scale={[0.22, 0.22, 0.02]} geometry={unitBox} material={walnutMat} castShadow />
          <mesh position={[0, 0.11, 0.012]} rotation={[-0.22, 0, 0]} scale={[0.20, 0.20, 1]} geometry={unitPlane} material={matCalendarCard()} />
        </group>
        {/* Phone */}
        <mesh position={[-0.56, 0.012, 0.28]} scale={[0.09, 0.02, 0.16]} geometry={unitBox} material={nightMat} />
        {/* Tape roll */}
        <mesh position={[0.42, 0.025, 0.30]} material={oakMat} castShadow><cylinderGeometry args={[0.065, 0.065, 0.045, 16]} /></mesh>
        <mesh position={[0.42, 0.026, 0.30]} material={walnutMat}><cylinderGeometry args={[0.032, 0.032, 0.048, 14]} /></mesh>
        {/* Pen */}
        <mesh position={[0.84, 0.012, 0.22]} rotation={[Math.PI / 2, 0, 0.3]} material={inkMat}><cylinderGeometry args={[0.01, 0.01, 0.18, 8]} /></mesh>
      </group>

      {/* ===== MARCO STUDIO DESK LAYERED PROPS (desk top = y 0.78) ===== */}
      <group position={[3.75, 0.78, -6.0]}>
        <mesh position={[0.1, 0.02, -0.1]} scale={[0.32, 0.03, 0.2]} geometry={unitBox} material={inkMat} />
        <mesh position={[0.1, 0.16, -0.12]} scale={[0.08, 0.28, 0.06]} geometry={unitBox} material={inkMat} />
        <mesh position={[0.1, 0.36, -0.08]} scale={[1.1, 0.64, 0.05]} geometry={unitBox} material={inkMat} castShadow />
        <group position={[1.1, 0, 0.05]} rotation={[0, -0.24, 0]}>
          <mesh position={[0, 0.16, -0.08]} scale={[0.07, 0.28, 0.05]} geometry={unitBox} material={inkMat} />
          <mesh position={[0, 0.34, -0.05]} scale={[0.92, 0.56, 0.05]} geometry={unitBox} material={inkMat} castShadow />
        </group>
        {/* Ring light */}
        <mesh position={[0.2, 0.55, -0.35]} material={inkMat}><cylinderGeometry args={[0.025, 0.025, 1.1, 10]} /></mesh>
        <mesh position={[0.2, 1.25, -0.35]} material={creamMat}><torusGeometry args={[0.28, 0.035, 10, 28]} /></mesh>
        {/* Microphone moved slightly right (local x=-0.35 -> world x=3.40) so it never blocks leak_board */}
        <mesh position={[-0.35, 0.16, 0.22]} material={inkMat}><cylinderGeometry args={[0.02, 0.05, 0.32, 10]} /></mesh>
        <mesh position={[-0.35, 0.35, 0.22]} material={brassMat}><sphereGeometry args={[0.055, 12, 10]} /></mesh>
      </group>

      {/* ===== ENCLOSED GYM INTERIOR WORLD-BUILDING ===== */}
      <group position={[0, 0, 0]}>
        {/* Mirror brass frame + glass diagonal reflection sheen */}
        <mesh position={[-4.65, 2.45, 5.98]} scale={[0.14, 3.4, 0.14]} geometry={unitBox} material={brassMat} />
        <mesh position={[ 1.05, 2.45, 5.98]} scale={[0.14, 3.4, 0.14]} geometry={unitBox} material={brassMat} />
        <mesh position={[-1.80, 4.15, 5.98]} scale={[5.8, 0.14, 0.14]} geometry={unitBox} material={brassMat} />
        <mesh position={[-1.80, 0.78, 5.98]} scale={[5.8, 0.14, 0.14]} geometry={unitBox} material={brassMat} />
        {/* Specular reflection bands on mirror */}
        <mesh position={[-3.2, 2.45, 5.96]} rotation={[0, Math.PI, 0.35]} scale={[0.42, 3.1, 1]} geometry={unitPlane} material={sheenMat} />
        <mesh position={[-1.1, 2.45, 5.96]} rotation={[0, Math.PI, 0.35]} scale={[0.24, 3.1, 1]} geometry={unitPlane} material={sheenMat} />
        {/* Gym Banner */}
        <mesh position={[-1.80, 4.72, 6.02]} scale={[3.4, 0.95, 0.06]} geometry={unitBox} material={brassMat} />
        <mesh position={[-1.80, 4.72, 5.98]} rotation={[0, Math.PI, 0]} scale={[3.26, 0.84, 1]} geometry={unitPlane} material={matGymBanner()} />
        {/* Gym side-wall sunny window + workout poster */}
        <group position={[-6.64, 2.75, 4.2]}>
          <mesh scale={[0.08, 2.1, 2.8]} geometry={unitBox} material={brassMat} />
          <mesh position={[0.05, 0, 0]} rotation={[0, Math.PI / 2, 0]} scale={[2.6, 1.9, 1]} geometry={unitPlane} material={skyMat} />
          <mesh position={[0.07, 0, 0]} scale={[0.04, 1.9, 0.06]} geometry={unitBox} material={walnutMat} />
          <mesh position={[0.07, 0, 0]} scale={[0.04, 0.06, 2.6]} geometry={unitBox} material={walnutMat} />
        </group>
        <mesh position={[-5.45, 2.45, 6.02]} scale={[1.1, 1.45, 0.05]} geometry={unitBox} material={walnutMat} />
        <mesh position={[-5.45, 2.45, 5.98]} rotation={[0, Math.PI, 0]} scale={[1.0, 1.35, 1]} geometry={unitPlane} material={matGymPoster()} />
        {/* Squat rack + barbell with red plates (x=-4.05, z=5.2) */}
        <group position={[-4.05, 0, 5.2]}>
          <mesh position={[-0.65, 1.15, 0]} scale={[0.1, 2.3, 0.1]} geometry={unitBox} material={inkMat} castShadow />
          <mesh position={[ 0.65, 1.15, 0]} scale={[0.1, 2.3, 0.1]} geometry={unitBox} material={inkMat} castShadow />
          <mesh position={[0, 2.25, 0]} scale={[1.4, 0.08, 0.1]} geometry={unitBox} material={brassMat} />
          <mesh position={[0, 1.45, 0]} rotation={[0, 0, Math.PI / 2]} material={oakMat}><cylinderGeometry args={[0.028, 0.028, 2.0, 10]} /></mesh>
          <mesh position={[-0.86, 1.45, 0]} rotation={[0, 0, Math.PI / 2]} material={redMat} castShadow><cylinderGeometry args={[0.24, 0.24, 0.08, 16]} /></mesh>
          <mesh position={[ 0.86, 1.45, 0]} rotation={[0, 0, Math.PI / 2]} material={redMat} castShadow><cylinderGeometry args={[0.24, 0.24, 0.08, 16]} /></mesh>
        </group>
        {/* Dumbbells seated cleanly on dumbbell_rack top (x=0.75, y=0.96, z=5.2) */}
        {[0.3, 0.75, 1.2].map((x, i) => (
          <group key={'db' + i} position={[x, 1.03, 5.2]}>
            <mesh rotation={[0, 0, Math.PI / 2]} material={inkMat}><cylinderGeometry args={[0.025, 0.025, 0.26, 8]} /></mesh>
            <mesh position={[-0.12, 0, 0]} rotation={[0, 0, Math.PI / 2]} material={redMat}><cylinderGeometry args={[0.07, 0.07, 0.05, 12]} /></mesh>
            <mesh position={[0.12, 0, 0]} rotation={[0, 0, Math.PI / 2]} material={redMat}><cylinderGeometry args={[0.07, 0.07, 0.05, 12]} /></mesh>
          </group>
        ))}
        {/* Kettlebell + Gym Duffel Bag + Rolled Yoga Mat + Shaker Bottle */}
        <group position={[-0.05, 0.02, 4.7]}>
          <mesh position={[0, 0.12, 0]} material={greenMat} castShadow><sphereGeometry args={[0.14, 14, 12]} /></mesh>
          <mesh position={[0, 0.26, 0]} material={inkMat}><torusGeometry args={[0.075, 0.02, 8, 16]} /></mesh>
        </group>
        <group position={[-0.5, 0.02, 4.95]} rotation={[0, 0.4, 0]}>
          <mesh position={[0, 0.14, 0]} scale={[0.52, 0.26, 0.28]} geometry={unitBox} material={redMat} castShadow />
          <mesh position={[0.32, 0.08, 0]} rotation={[0, 0, Math.PI / 2]} material={greenMat} castShadow><cylinderGeometry args={[0.07, 0.07, 0.56, 12]} /></mesh>
        </group>
        <mesh position={[-0.4, 0.55, 4.1]} material={brassMat} castShadow><cylinderGeometry args={[0.045, 0.04, 0.2, 10]} /></mesh>
      </group>

      {/* ===== ZONE PRACTICAL LIGHTS ===== */}
      <pointLight position={[-3.0, 2.7, -1.3]} intensity={10} distance={9} decay={1.5} color="#ffdfb0" />
      <pointLight position={[3.6, 2.8, -4.9]} intensity={12} distance={10} decay={1.5} color="#ffe4bc" />
      <pointLight position={[-2.0, 3.0, 3.4]} intensity={12} distance={10} decay={1.5} color="#fff0d8" />

      {void s}
    </group>
  );
};

export const SetAfter: React.FC<Props> = ({f}) => {
  const s = shotAt(f), lf = s.lf, t = lf / 30;

  const lapMode: 'hook' | 'setup' | 'act1' | 'climax' | 'payoff' =
    s.name === 'climax' ? 'climax' :
    s.name === 'payoff' ? 'payoff' :
    s.name === 'act1' ? 'act1' : 'hook';

  const marcoMode: 'setup' | 'but1' | 'act2' | 'but2' | 'crash' =
    s.name === 'act2' ? 'act2' :
    s.name === 'but2' ? 'but2' :
    s.name === 'crash' || s.name === 'mirror' || s.name === 'climax' || s.name === 'payoff' ? 'crash' : 'setup';

  const hookTapeScale = s.name === 'hook' ? pop(Math.max(0.25, lf / 8)) : 0;
  const payoffTapeScale = s.name === 'payoff' && t > 2.8 ? pop((t - 2.8) * 3.5) : 0;
  const billScale = Math.max(hookTapeScale, payoffTapeScale);

  const marcoCoins =
    s.name === 'setup' ? 4 :
    s.name === 'act1' ? 6 :
    s.name === 'but1' ? 12 :
    s.name === 'act2' ? 18 :
    s.name === 'but2' ? 7 : 0;

  return (
    <group>
      {/* ===== ALWAYS-GROUNDED HERO LAPTOP ON HERO_DESK (y=0.78) ===== */}
      <LaptopFrame pos={[-3.0, 0.78, -1.92]} ry={0.18} screenMat={matLaptopScreen(lapMode)} />

      {/* ===== TAPED $20 BILL ON LAPTOP LID (hook M1 & payoff M5 loop) ===== */}
      {billScale > 0.01 && (
        <group position={[-3.0, 1.03, -1.96]} rotation={[-0.2, 0.18, 0.04]} scale={billScale * 1.28}>
          <mesh position={[0, 0, 0.032]} scale={[0.42, 0.20, 1]} geometry={unitPlane} material={matTwentyBill()} />
          <mesh position={[-0.16, 0.08, 0.04]} rotation={[0, 0, 0.65]} scale={[0.14, 0.042, 0.01]} geometry={unitBox} material={paperMat} />
          <mesh position={[0.16, -0.07, 0.04]} rotation={[0, 0, 0.65]} scale={[0.14, 0.042, 0.01]} geometry={unitBox} material={paperMat} />
        </group>
      )}

      {/* ===== NOTEBOOK ON HERO_DESK ===== */}
      <group position={[-2.42, 0.785, -1.78]} rotation={[0, -0.15, 0]}>
        <mesh scale={[0.36, 0.02, 0.46]} geometry={unitBox} material={paperMat} castShadow />
        <mesh position={[0, 0.012, 0]} rotation={[-Math.PI / 2, 0, 0]} scale={[0.34, 0.44, 1]} geometry={unitPlane} material={matNotebook()} />
      </group>

      {/* ===== MARCO STUDIO SCREENS ===== */}
      <mesh position={[3.85, 1.14, -6.05]} scale={[1.02, 0.56, 1]} geometry={unitPlane} material={matMarcoScreen(marcoMode)} />
      <group position={[4.85, 1.12, -5.95]} rotation={[0, -0.24, 0]}>
        <mesh position={[0, 0, 0.03]} scale={[0.84, 0.48, 1]} geometry={unitPlane}
          material={s.name === 'but2' ? matAlertCard('VIP CHAT: DEAD', 'vip_dead') : matMarcoScreen(marcoMode)} />
      </group>

      {/* ===== MARCO COIN STACK (grounded at y=0.78) ===== */}
      {marcoCoins > 0 && (
        <CoinStack pos={[3.10, 0.78, -5.85]} count={20} visible={marcoCoins} sc={1.0} />
      )}
      {s.name === 'act2' && (
        <MoneyBag pos={[2.75, 0.78, -5.85]} sc={pop(lf / 10) * 0.95} />
      )}

      {/* ===== BUT1 & BUT2: SARAH CASE STUDY CARD + 3D PIZZA SLICE ===== */}
      {(s.name === 'but1' || s.name === 'but2') && (
        <group position={[4.75, 1.48, -5.65]} rotation={[0, -0.2, 0]}>
          <mesh scale={[0.72, 0.88, 0.04]} geometry={unitBox} material={s.name === 'but2' ? redMat : brassMat} castShadow />
          <mesh position={[0, 0, 0.025]} scale={[0.66, 0.82, 1]} geometry={unitPlane} material={matSarahCard(s.name === 'but2')} />
        </group>
      )}
      {s.name === 'but1' && (
        <PizzaSlice pos={[4.68, 0.78, -5.62]} ry={0.4} sc={1.35} />
      )}

      {/* ===== BUT2: CRISP REFUND / 404 ALERT PLACARDS ===== */}
      {s.name === 'but2' && (
        <group>
          <mesh position={[3.75, 1.62, -5.85]} scale={[0.92, 0.3, 1]} geometry={unitPlane} material={matAlertCard('404 GUARANTEE', 'alert_404')} />
          <mesh position={[2.95, 1.38, -5.75]} rotation={[0, 0.15, 0]} scale={[0.82, 0.27, 1]} geometry={unitPlane} material={matAlertCard('REFUND DENIED', 'alert_ref')} />
        </group>
      )}

      {/* ===== FAKEOUT / MIRROR: DIGITAL SCALE ON GYM FLOOR (y=0.02) ===== */}
      {(s.name === 'fakeout' || s.name === 'mirror') && (
        <group position={[-2.05, 0.02, 4.68]} rotation={[0, Math.PI, 0]}>
          <mesh position={[0, 0.02, 0]} scale={[0.52, 0.04, 0.52]} geometry={unitBox} material={oakMat} castShadow />
          <mesh position={[0, 0.044, -0.06]} rotation={[-Math.PI / 2, 0, 0]} scale={[0.4, 0.26, 1]} geometry={unitPlane} material={matScaleDisplay()} />
        </group>
      )}

      {/* ===== CRASH: WHISTLEBLOWER LEAK BOARD + GROUNDED FALLEN COINS ON FLOOR (y=0.04) ===== */}
      {s.name === 'crash' && (
        <group>
          <group position={[1.85, 0.78, -6.05]} rotation={[0, 0.14, 0]}>
            <mesh position={[0, 0.25, 0]} scale={[0.08, 0.5, 0.08]} geometry={unitBox} material={inkMat} />
            <mesh position={[0, 0.65, 0]} scale={[1.28, 0.96, 0.05]} geometry={unitBox} material={redMat} castShadow />
            <mesh position={[0, 0.65, 0.03]} scale={[1.2, 0.88, 1]} geometry={unitPlane} material={matLeakBoard()} />
          </group>
          {Array.from({length: 14}, (_, i) => {
            const drop = Math.min(1, Math.max(0, (t - i * 0.02) / 0.35));
            const y = 0.04 + (1 - drop) * (1 - drop) * 0.55;
            const ang = i * 0.95;
            const rad = 0.35 + (i % 4) * 0.22;
            const x = 3.55 + Math.cos(ang) * rad;
            const z = -4.95 + Math.sin(ang) * (rad * 0.65);
            return (
              <mesh key={'fc' + i} position={[x, y, z]} rotation={[(1 - drop) * 1.4, i * 0.6, (1 - drop) * 0.8]} material={goldMat} castShadow>
                <cylinderGeometry args={[0.11, 0.11, 0.038, 14]} />
              </mesh>
            );
          })}
        </group>
      )}

      {/* ===== MIRROR: UNFOLDED MAP + BRASS COMPASS ON GYM BENCH (y=0.45) ===== */}
      {s.name === 'mirror' && (
        <group position={[-0.95, 0.45, 4.1]} rotation={[0, Math.PI, 0]}>
          <mesh position={[-0.08, 0.012, 0]} scale={[0.52, 0.02, 0.44]} geometry={unitBox} material={paperMat} castShadow />
          <mesh position={[-0.08, 0.024, 0]} rotation={[-Math.PI / 2, 0, 0]} scale={[0.50, 0.42, 1]} geometry={unitPlane} material={matMap()} />
          <group position={[0.3, 0.022, 0.04]}>
            <mesh material={goldMat} castShadow><cylinderGeometry args={[0.09, 0.09, 0.036, 18]} /></mesh>
            <mesh position={[0, 0.021, 0]} material={creamMat}><cylinderGeometry args={[0.072, 0.072, 0.006, 18]} /></mesh>
            <mesh position={[0, 0.027, 0]} rotation={[0, 0.6, 0]} scale={[0.018, 0.008, 0.11]} geometry={unitBox} material={redMat} />
          </group>
        </group>
      )}

      {/* ===== CLIMAX & PAYOFF: HERO RESULT POST BOARD + EARNED GOLD STACK + MONEY BAG (y=0.78) ===== */}
      {(s.name === 'climax' || s.name === 'payoff') && (
        <group>
          <group position={[-2.95, 1.72, -2.28]} rotation={[0, 0.12, 0]}>
            <mesh scale={[1.44, 0.88, 0.05]} geometry={unitBox} material={brassMat} castShadow />
            <mesh position={[0, 0, 0.03]} scale={[1.36, 0.8, 1]} geometry={unitPlane} material={matResultBoard()} />
          </group>
          <CoinStack
            pos={[-2.18, 0.78, -1.78]}
            count={20}
            visible={s.name === 'climax' ? Math.max(2, Math.min(20, Math.floor(t * 2.8) + 2)) : 20}
            sc={0.95}
          />
          {s.name === 'payoff' && (
            <MoneyBag pos={[-2.52, 0.78, -2.02]} sc={pop(lf / 10) * 0.88} />
          )}
        </group>
      )}
    </group>
  );
};
