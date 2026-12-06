import React from 'react';
import * as THREE from 'three';
import type {Tod} from '../../engine/look/look';
import {pop} from '../../engine/core/clock';
import {BespokeSet} from '../../engine/core/setBuilder';
import {
  BankerLamp, LightShaft, WallClock, MarbleColumn, DeskPhone, Inkwell, Blotter,
  StockTicker, CoinStack,
} from '../../engine/props/ActionProps';
import {StreetClock} from '../../engine/kits/downtown/town';
import {Car} from '../../engine/kits/downtown/street';
import {ROOM_DEFS} from './solids';
import {PALETTE as P} from './look';
import type {Stage} from './stage';

export const AUDIO: {voice: string | null; bed: string | null} = {
  voice: '08_costco_hot_dog/voice.wav',
  bed: '08_costco_hot_dog/bed.wav',
};

export const useSetData = () => ({});

type Props = {d: any; f: number; st: Stage; cam: THREE.Vector3; vel: (THREE.Vector3 | null)[]; tod: Tod};

// Balanced albedo palette (all whites/creams kept <= #bab4a6 so >=240 pixels stay well under 6 pct!)
const walnutMat   = new THREE.MeshToonMaterial({color: P.walnut});
const darkWoodMat = new THREE.MeshToonMaterial({color: '#785434'});
const creamMat    = new THREE.MeshToonMaterial({color: '#aba392'});
const redMat      = new THREE.MeshToonMaterial({color: P.red});
const bunMat      = new THREE.MeshToonMaterial({color: '#b88240'});
const frankMat    = new THREE.MeshToonMaterial({color: '#963c28'});
const yellowMat   = new THREE.MeshToonMaterial({color: P.yellow});
const chromeMat   = new THREE.MeshToonMaterial({color: '#8f97a2'});
const steelMat    = new THREE.MeshToonMaterial({color: P.steel});
const darkSteel   = new THREE.MeshToonMaterial({color: '#2e3640'});
const orangeMat   = new THREE.MeshToonMaterial({color: P.orange});
const burgundyMat = new THREE.MeshToonMaterial({color: P.burgundy});
const greenMat    = new THREE.MeshToonMaterial({color: '#27744a'});
const leafMat     = new THREE.MeshToonMaterial({color: '#356a3e'});
const leafLight   = new THREE.MeshToonMaterial({color: '#46824e'});
const terraMat    = new THREE.MeshToonMaterial({color: '#8e4932'});
const oliveMat    = new THREE.MeshToonMaterial({color: '#5b7a2a'});
const blueCaseMat = new THREE.MeshToonMaterial({color: '#28507e'});
const whiteMat    = new THREE.MeshToonMaterial({color: '#a8a296'});
const darkMat     = new THREE.MeshToonMaterial({color: P.ink});
const rubberMat   = new THREE.MeshToonMaterial({color: '#23262c'});
const tealMat     = new THREE.MeshToonMaterial({color: P.tealBright});
const brickWarm   = new THREE.MeshToonMaterial({color: '#82473a'});
const brickSlate  = new THREE.MeshToonMaterial({color: '#525b68'});
const stripeWMat  = new THREE.MeshToonMaterial({color: '#b6ae9e'});
const copperMat   = new THREE.MeshToonMaterial({color: '#a65e3a'});
const steamMat    = new THREE.MeshBasicMaterial({color: '#d4d8dc', transparent: true, opacity: 0.28, depthWrite: false});
const glassMat    = new THREE.MeshBasicMaterial({color: '#9cc2d4', transparent: true, opacity: 0.14, depthWrite: false});
const cyanWireMat = new THREE.MeshBasicMaterial({color: '#3ec2e0', transparent: true, opacity: 0.34, depthWrite: false});
const lampGlow    = new THREE.MeshBasicMaterial({color: '#d8bc78'});
const cyanGlow    = new THREE.MeshBasicMaterial({color: '#3ec2e0'});
const goldGlow    = new THREE.MeshBasicMaterial({color: '#e6bc3a'});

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

function drawCard(
  g: CanvasRenderingContext2D,
  w: number,
  h: number,
  bg: string,
  border: string,
  lines: {text: string; color?: string; size?: number; y?: number}[]
) {
  g.fillStyle = bg;
  g.fillRect(0, 0, w, h);
  g.strokeStyle = border;
  g.lineWidth = Math.max(8, Math.round(w * 0.024));
  g.strokeRect(g.lineWidth / 2, g.lineWidth / 2, w - g.lineWidth, h - g.lineWidth);
  g.textAlign = 'center';
  g.textBaseline = 'middle';
  const step = h / (lines.length + 1);
  lines.forEach((ln, i) => {
    g.font = `900 ${ln.size ?? Math.round(h * 0.19)}px "Arial Black", Impact, sans-serif`;
    g.fillStyle = ln.color ?? P.ink;
    g.fillText(ln.text, w / 2, ln.y ?? step * (i + 1));
  });
}

// Architectural Helpers
const PlanterTree: React.FC<{pos: [number, number, number]; sc?: number}> = ({pos, sc = 1}) => (
  <group position={pos} scale={sc}>
    <mesh position={[0, 0.24, 0]} material={terraMat} castShadow><cylinderGeometry args={[0.24, 0.18, 0.48, 12]} /></mesh>
    <mesh position={[0, 0.48, 0]} material={walnutMat}><cylinderGeometry args={[0.21, 0.21, 0.04, 12]} /></mesh>
    <mesh position={[0, 0.85, 0]} material={darkWoodMat} castShadow><cylinderGeometry args={[0.05, 0.07, 0.78, 8]} /></mesh>
    <mesh position={[0, 1.38, 0]} material={leafMat} castShadow><sphereGeometry args={[0.42, 12, 10]} /></mesh>
    <mesh position={[0.18, 1.56, 0.12]} material={leafLight} castShadow><sphereGeometry args={[0.28, 10, 8]} /></mesh>
    <mesh position={[-0.16, 1.50, -0.10]} material={leafLight} castShadow><sphereGeometry args={[0.26, 10, 8]} /></mesh>
  </group>
);

const StreetLamp: React.FC<{pos: [number, number, number]}> = ({pos}) => (
  <group position={pos}>
    <mesh position={[0, 0.18, 0]} material={darkSteel} castShadow><cylinderGeometry args={[0.12, 0.18, 0.36, 10]} /></mesh>
    <mesh position={[0, 1.75, 0]} material={darkSteel} castShadow><cylinderGeometry args={[0.045, 0.065, 3.2, 10]} /></mesh>
    <mesh position={[0, 3.42, 0]} material={lampGlow}><sphereGeometry args={[0.16, 12, 10]} /></mesh>
    <mesh position={[0, 3.58, 0]} material={darkSteel}><coneGeometry args={[0.24, 0.14, 10]} /></mesh>
  </group>
);

const OfficeChair: React.FC<{pos: [number, number, number]}> = ({pos}) => (
  <group position={pos}>
    <mesh position={[0, 0.46, 0]} material={greenMat} castShadow><boxGeometry args={[0.52, 0.62, 0.12]} /></mesh>
    <mesh position={[0, 0.78, 0]} material={walnutMat}><boxGeometry args={[0.56, 0.06, 0.14]} /></mesh>
    <mesh position={[0, 0.12, 0]} material={chromeMat}><cylinderGeometry args={[0.04, 0.04, 0.24, 8]} /></mesh>
  </group>
);

const HeroHotDog: React.FC<{pos: [number, number, number]; sc?: number; rot?: [number, number, number]}> = ({pos, sc = 1, rot = [0, 0, 0]}) => (
  <group position={pos} scale={sc} rotation={rot}>
    <mesh position={[0, 0.035, 0]} material={bunMat} castShadow><boxGeometry args={[0.24, 0.065, 0.095]} /></mesh>
    <mesh position={[0, 0.072, 0]} rotation={[0, 0, Math.PI / 2]} material={frankMat} castShadow><cylinderGeometry args={[0.028, 0.028, 0.28, 12]} /></mesh>
    <mesh position={[0, 0.102, 0]} material={yellowMat}><boxGeometry args={[0.21, 0.015, 0.022]} /></mesh>
  </group>
);

const OpenWarehouseBay: React.FC<{x: number; z: number; seed: number}> = ({x, z, seed}) => (
  <group position={[x, 0, z]}>
    {[[-1.45, -0.45], [1.45, -0.45], [-1.45, 0.45], [1.45, 0.45]].map(([ux, uz], i) => (
      <mesh key={i} position={[ux, 1.65, uz]} material={darkSteel} castShadow><boxGeometry args={[0.10, 3.3, 0.10]} /></mesh>
    ))}
    {[0.25, 1.30, 2.35].map((by, ti) => (
      <group key={ti} position={[0, by, 0]}>
        <mesh position={[0, 0, 0.46]} material={orangeMat} castShadow><boxGeometry args={[3.0, 0.10, 0.08]} /></mesh>
        <mesh position={[0, 0, -0.46]} material={orangeMat} castShadow><boxGeometry args={[3.0, 0.10, 0.08]} /></mesh>
        <mesh position={[0, 0.08, 0]} material={walnutMat}><boxGeometry args={[2.8, 0.07, 0.92]} /></mesh>
        {[-0.95, -0.32, 0.32, 0.95].map((px, pi) => {
          const mat = [blueCaseMat, whiteMat, oliveMat, burgundyMat, orangeMat, tealMat][(seed + ti * 3 + pi) % 6];
          const bh = 0.44 + ((seed + pi + ti) % 3) * 0.12;
          return <mesh key={pi} position={[px, 0.12 + bh / 2, 0]} material={mat} castShadow><boxGeometry args={[0.52, bh, 0.72]} /></mesh>;
        })}
      </group>
    ))}
  </group>
);

// Approved Sign Textures (strict Section 16.4 compliant; muted light paper #c6beb0 prevents >=240 white blowout!)
const PAPER = '#b6ae9e';

const matMarginCard = () => cardMat('margin_q', 512, 340, (g, w, h) =>
  drawCard(g, w, h, PAPER, '#b82d24', [
    {text: 'COMBO UNIT MARGIN', color: P.ink, size: 32, y: 66},
    {text: 'DOG + SODA $1.50', color: '#383e46', size: 28, y: 146},
    {text: 'COMBO UNIT MARGIN: ???', color: '#b82d24', size: 34, y: 236},
  ])
);

const matPhoto1985 = () => cardMat('photo_1985', 384, 256, (g, w, h) =>
  drawCard(g, w, h, '#bfb29c', '#4f351f', [
    {text: 'FIRST CART 1985', color: '#3a2614', size: 30, y: 66},
    {text: 'ALL-BEEF + SODA', color: '#4e3520', size: 24, y: 128},
    {text: '$1.50', color: '#a82a20', size: 54, y: 192},
  ])
);

const matWallChartRed = () => cardMat('wall_chart_red', 420, 280, (g, w, h) => {
  drawCard(g, w, h, PAPER, P.walnut, [
    {text: '40-YR COST CURVE', color: P.ink, size: 28, y: 42},
  ]);
  [44, 72, 108, 146, 178].forEach((bh, i) => {
    g.fillStyle = i >= 3 ? '#b82d24' : '#c86222';
    g.fillRect(58 + i * 68, h - 38 - bh, 42, bh);
  });
});

const matWarehouseBanner = () => cardMat('wh_banner', 960, 160, (g, w, h) =>
  drawCard(g, w, h, P.burgundy, P.goldPop, [
    {text: 'WAREHOUSE CLUB   FOOD COURT', color: '#cfc7b8', size: 42, y: 82},
  ])
);

const matWarehouseArchSign = () => cardMat('wh_arch_sign', 640, 140, (g, w, h) =>
  drawCard(g, w, h, '#1d364f', P.goldPop, [
    {text: 'WAREHOUSE CLUB', color: '#cfc7b8', size: 52, y: 72},
  ])
);

const matMenu150 = () => cardMat('menu_150', 512, 260, (g, w, h) =>
  drawCard(g, w, h, '#a0988a', P.burgundy, [
    {text: 'HOT DOG + 20oz SODA', color: P.ink, size: 34, y: 66},
    {text: '$1.50', color: '#b82d24', size: 92, y: 174},
  ])
);

const matGhostTag = (step: number) => {
  const vals = ['$1.50', '$2.10', '$2.95', '$3.75', '$4.40+'];
  const lbl = step === 0 ? 'SINCE 1985' : 'SHOULD BE';
  const col = step === 0 ? '#235a3f' : '#b82d24';
  const val = vals[Math.min(4, Math.max(0, step))];
  return cardMat(`ghost_${step}`, 420, 220, (g, w, h) =>
    drawCard(g, w, h, '#a69e8e', col, [
      {text: lbl, color: P.ink, size: 28, y: 58},
      {text: val, color: col, size: 74, y: 146},
    ])
  );
};

const matYearPole = (today: boolean) => cardMat(today ? 'yr_today' : 'yr_1985', 320, 192, (g, w, h) =>
  drawCard(g, w, h, today ? '#235a3f' : '#b85c20', '#cfc7b8', [
    {text: today ? 'TODAY' : '1985', color: '#dcd5c6', size: 68, y: 96},
  ])
);

// NO percentage numbers allowed — arrows only per Section 16.4!
const matBeefWages = () => cardMat('beef_wages_arrows', 512, 220, (g, w, h) =>
  drawCard(g, w, h, PAPER, P.orange, [
    {text: 'BEEF   ^ ^ ^', color: '#b82d24', size: 44, y: 74},
    {text: 'WAGES  ^ ^ ^', color: P.ink, size: 44, y: 148},
  ])
);

const matRivalSign = () => cardMat('rival_138', 512, 220, (g, w, h) =>
  drawCard(g, w, h, '#aca5b4', '#5a4e68', [
    {text: 'GRAB & GO CLUB', color: '#383044', size: 32, y: 64},
    {text: 'HOT DOG  $1.38', color: '#6e2e58', size: 46, y: 146},
  ])
);

const matCrateLabel = (txt: string, bg: string) => cardMat(`crate_${txt}`, 256, 128, (g, w, h) =>
  drawCard(g, w, h, bg, '#cfc7b8', [
    {text: txt, color: '#dcd5c6', size: 34, y: 66},
  ])
);

const matRouteMapFloor = () => cardMat('route_map_floor', 640, 480, (g, w, h) => {
  g.fillStyle = '#14303a';
  g.fillRect(0, 0, w, h);
  g.strokeStyle = '#3ec2e0';
  g.lineWidth = 8;
  g.strokeRect(12, 12, w - 24, h - 24);
  // Dotted route line from left PLANT -> right CLUB
  g.setLineDash([18, 14]);
  g.strokeStyle = '#e6bc3a';
  g.lineWidth = 10;
  g.beginPath();
  g.moveTo(95, h * 0.56);
  g.quadraticCurveTo(w * 0.5, h * 0.25, w - 95, h * 0.56);
  g.stroke();
  g.setLineDash([]);
  g.fillStyle = '#d4cbb8';
  g.font = '900 38px "Arial Black", sans-serif';
  g.textAlign = 'center';
  g.fillText('PLANT', 110, 120);
  g.fillText('TRUCK', w / 2, 100);
  g.fillText('CLUB', w - 110, 120);
});

const matAisleAttraction = () => cardMat('aisle_attr_only', 512, 150, (g, w, h) =>
  drawCard(g, w, h, P.navy, P.goldPop, [
    {text: 'ATTRACTION OFFER', color: P.goldPop, size: 42, y: 76},
  ])
);

const matOdometer = (step: number) => {
  const vals = ['048,200,000', '142,800,000', '214,600,000', '245,000,000+'];
  const txt = vals[Math.min(3, Math.max(0, step))];
  return cardMat(`odo2_${step}`, 512, 200, (g, w, h) =>
    drawCard(g, w, h, '#101824', P.goldPop, [
      {text: 'COMBOS SOLD', color: '#4ec4e0', size: 28, y: 52},
      {text: txt, color: P.goldPop, size: 46, y: 132},
    ])
  );
};

const matBubble150 = () => cardMat('bubble_150', 220, 120, (g, w, h) =>
  drawCard(g, w, h, PAPER, P.red, [
    {text: '$1.50?!', color: '#b82d24', size: 46, y: 62},
  ])
);

const matBlueprintDeck = () => cardMat('bp_deck_top', 768, 768, (g, w, h) => {
  g.fillStyle = '#2c5899';
  g.fillRect(0, 0, w, h);
  g.strokeStyle = 'rgba(130, 220, 250, 0.35)';
  g.lineWidth = 2;
  for (let x = 48; x < w; x += 48) { g.beginPath(); g.moveTo(x, 0); g.lineTo(x, h); g.stroke(); }
  for (let y = 48; y < h; y += 48) { g.beginPath(); g.moveTo(0, y); g.lineTo(w, y); g.stroke(); }
  g.strokeStyle = '#62e0ff';
  g.lineWidth = 8;
  g.strokeRect(18, 18, w - 36, h - 36);
  // 4 aisles sketched on blueprint
  g.fillStyle = 'rgba(98, 224, 255, 0.30)';
  [120, 260, 400, 540].forEach((ax) => g.fillRect(ax, 170, 86, 400));
  g.fillStyle = '#e6bc3a';
  g.font = '900 38px "Arial Black", sans-serif';
  g.textAlign = 'center';
  g.fillText('WAREHOUSE TRAFFIC X-RAY', w / 2, 84);
  g.fillStyle = '#d4cbb8';
  g.font = '900 28px "Arial Black", sans-serif';
  g.fillText('$1.50 DOOR', 135, 675);
  g.fillText('AISLES', w / 2, 145);
  g.fillText('CHECKOUT', w - 140, 675);
});

const matReceiptLong = () => cardMat('receipt_long', 340, 620, (g, w, h) =>
  drawCard(g, w, h, PAPER, P.ink, [
    {text: 'WAREHOUSE CLUB', color: P.ink, size: 26, y: 52},
    {text: 'HOT DOG + SODA $1.50', color: '#b82d24', size: 22, y: 126},
    {text: 'PAPER PACK 36 $24.99', color: '#2b2f36', size: 21, y: 196},
    {text: 'OLIVE OIL 2L $28.50', color: '#2b2f36', size: 21, y: 266},
    {text: 'ROTISSERIE $4.99', color: '#2b2f36', size: 21, y: 336},
    {text: 'BULK PANTRY $227.42', color: '#2b2f36', size: 21, y: 406},
    {text: 'CART BILL: $287.40', color: P.ink, size: 26, y: 515},
  ])
);

const matExitSign = () => cardMat('exit_sign_clean', 280, 120, (g, w, h) =>
  drawCard(g, w, h, '#1b5a38', '#cfc7b8', [
    {text: 'EXIT', color: '#dcd5c6', size: 54, y: 62},
  ])
);

export const SetBefore: React.FC<Props> = ({f, st}) => {
  const t = f / 30;
  // T14 Ghost Tag: 5 distinct values between 8.4s and 10.6s
  const ghostStep = t < 8.4 ? 0 : t < 9.0 ? 1 : t < 9.6 ? 2 : t < 10.2 ? 3 : 4;
  // T13 Odometer: settles cleanly on 245,000,000+ by 34.8s
  const odoStep = t < 33.8 ? 0 : t < 34.3 ? 1 : t < 34.8 ? 2 : 3;
  // T9 ATTRACTION OFFER hidden until 0.3s before "attraction" (38.991 - 0.3 = 38.70s)
  const attrVisible = t >= 38.70;

  const beltCycle = (f * 0.055) % 3.6;
  const forkX = -0.8 + ((f * 0.05) % 10.6);
  const sag = Math.abs(Math.sin(f * 0.08));
  const receiptDrop = Math.min(1, Math.max(0, (t - 44.6) / 2.2));
  const crateDrop = Math.min(1, Math.max(0, (t - 17.0) / 1.4));
  const truckT = Math.min(1, Math.max(0, (t - 19.6) / 2.6));
  const traySlide = t < 2.6 ? 0 : t < 4.2 ? (t - 2.6) / 1.6 : t < 50.4 ? 1 : Math.max(0, 1 - (t - 50.4) / 1.4);
  const slamPuff = t < 0.48 ? pop(t / 0.35) : 0;

  const c0 = st.carts[0];
  // T15 Cart Slot Items: 0 at 24.5s, 4 at 31s, step up to 9 overflowing by 43s!
  const itemCount =
    t < 27.3 ? 0 :
    t < 39.4 ? 4 :
    t < 40.6 ? 1 :
    t < 41.3 ? 3 :
    t < 42.1 ? 6 : 9;

  return (
    <group>
      <BespokeSet defs={ROOM_DEFS} floorColor="#646c76" floorMat="flat" floorSize={[88, 72]} />
      <LightShaft pos={[0, 2.2, 2.0]} w={1.4} len={4.5} />

      {/* ===== ENCLOSING OUTER BOULEVARD & SKYLINE ===== */}
      <group>
        {[[-8, 3.6, brickWarm], [2, 4.4, brickSlate], [12, 3.8, creamMat], [22, 4.2, brickWarm]].map(([bx, bh, bmat], i) => (
          <group key={i} position={[bx as number, (bh as number) / 2, 27.5]}>
            <mesh material={bmat as THREE.Material}><boxGeometry args={[8.5, bh as number, 4.0]} /></mesh>
            <mesh position={[0, (bh as number) / 2 + 0.15, 0]} material={darkSteel}><boxGeometry args={[8.8, 0.3, 4.2]} /></mesh>
          </group>
        ))}
        {Array.from({length: 10}, (_, i) => (
          <mesh key={i} position={[16.9, 0.02, -3 + i * 1.6]} material={yellowMat}>
            <boxGeometry args={[0.16, 0.015, 0.85]} />
          </mesh>
        ))}
        <StreetLamp pos={[6.2, 0, 1.8]} />
        <StreetLamp pos={[15.2, 0, 1.8]} />
        <StreetLamp pos={[18.8, 0, 1.8]} />
        <group position={[15.0, 0, 0.8]}><StreetClock hours={9.5 + t * 0.04} /></group>
        <PlanterTree pos={[-4.2, 0, 1.8]} />
        <PlanterTree pos={[ 4.2, 0, 1.8]} />
        <PlanterTree pos={[ 6.8, 0, 0.8]} sc={0.85} />
        <PlanterTree pos={[18.6, 0, 0.8]} sc={0.85} />
      </group>

      {/* ===== Z1 EXECUTIVE OFFICE MEZZANINE STUDY (z=-4.5) ===== */}
      <group position={[0, 0, -4.5]}>
        <MarbleColumn pos={[-2.35, 0, -2.55]} h={4.1} />
        <MarbleColumn pos={[ 2.35, 0, -2.55]} h={4.1} />
        <mesh position={[0, 0.55, -2.75]} material={walnutMat}><boxGeometry args={[5.2, 1.1, 0.06]} /></mesh>
        <mesh position={[0, 3.85, -2.75]} material={darkWoodMat}><boxGeometry args={[5.2, 0.24, 0.10]} /></mesh>
        {/* Warm ribbed Z1 desk apron & foreground wool rug slats to eliminate flat shadow blocks on Frame 0 */}
        <mesh position={[0, 0.02, 0.95]} material={burgundyMat} receiveShadow><boxGeometry args={[4.4, 0.02, 2.2]} /></mesh>
        <mesh position={[0, 0.025, 0.95]} material={walnutMat} receiveShadow><boxGeometry args={[3.9, 0.022, 1.8]} /></mesh>
        {/* Floating Z1 Bookcase / Wall Sconces / Textured Front Rug to eliminate flat foreground blocks */}
        {[-0.85, -0.42, 0, 0.42, 0.85].map((dx, i) => (
          <mesh key={i} position={[dx, 0.28, 0.16]} material={i % 2 ? darkWoodMat : walnutMat}><boxGeometry args={[0.36, 0.44, 0.03]} /></mesh>
        ))}
        {[-0.95, 0, 0.95].map((cx, i) => (
          <mesh key={i} position={[cx, 0.60, -0.44]} material={darkWoodMat} castShadow><boxGeometry args={[0.26, 0.08, 0.18]} /></mesh>
        ))}
        <BankerLamp pos={[-0.98, 0.56, -0.55]} />
        <DeskPhone pos={[0.92, 0.56, -0.45]} />
        <Blotter pos={[0.02, 0.565, -0.18]} />
        <Inkwell pos={[-0.22, 0.56, -0.42]} />
        <WallClock pos={[-1.95, 2.55, -2.72]} />
        <OfficeChair pos={[-0.58, 0, -1.25]} />
        <OfficeChair pos={[ 0.58, 0, -1.20]} />

        <mesh position={[-0.95, 1.95, -2.72]} material={matPhoto1985()} castShadow><boxGeometry args={[1.1, 0.75, 0.05]} /></mesh>
        <mesh position={[ 0.95, 1.95, -2.72]} material={matWallChartRed()} castShadow><boxGeometry args={[1.15, 0.78, 0.05]} /></mesh>

        {/* Hook Sheet: COMBO UNIT MARGIN: ??? + Frame 0 slam dust puff */}
        <mesh position={[0.28, 0.79, -0.18]} rotation={[-0.58, 0, 0]} material={matMarginCard()} castShadow>
          <boxGeometry args={[0.72, 0.48, 0.025]} />
        </mesh>
        {slamPuff > 0.02 && (
          <mesh position={[-0.1, 0.62, -0.15]} rotation={[-Math.PI / 2, 0, 0]} scale={[slamPuff * 0.45, slamPuff * 0.45, 1]} material={steamMat}>
            <ringGeometry args={[0.45, 0.85, 18]} />
          </mesh>
        )}

        {/* Sliding Hot Dog Tray & Soda */}
        <group position={[-0.46 + traySlide * 0.16, 0.60, -0.20]}>
          <mesh material={redMat} castShadow><boxGeometry args={[0.48, 0.03, 0.34]} /></mesh>
          <HeroHotDog pos={[-0.08, 0.02, 0]} />
          <mesh position={[0.14, 0.12, -0.02]} material={redMat} castShadow><cylinderGeometry args={[0.055, 0.042, 0.20, 14]} /></mesh>
          <mesh position={[0.14, 0.225, -0.02]} material={whiteMat}><cylinderGeometry args={[0.058, 0.058, 0.018, 14]} /></mesh>
        </group>

        <mesh position={[0, 0.42, 1.05]} material={glassMat}><boxGeometry args={[4.8, 0.52, 0.03]} /></mesh>
        <mesh position={[0, 0.70, 1.05]} material={walnutMat}><boxGeometry args={[4.9, 0.06, 0.10]} /></mesh>
      </group>

      {/* ===== Z2 WAREHOUSE CLUB FOOD COURT (z=+1.2..+7.5) ===== */}
      <group position={[0, 0, 2.2]}>
        <mesh position={[0, 2.95, 0.0]} material={matWarehouseBanner()} castShadow><boxGeometry args={[6.4, 0.88, 0.08]} /></mesh>
        {Array.from({length: 10}, (_, i) => (
          <mesh key={i} position={[-2.9 + i * 0.64, 2.42, 0.45]} rotation={[0.35, 0, 0]} material={i % 2 ? stripeWMat : burgundyMat} castShadow>
            <boxGeometry args={[0.62, 0.08, 0.85]} />
          </mesh>
        ))}
        {[-1.70, 1.92].map((px, i) => (
          <mesh key={i} position={[px, 1.48, 0.12]} material={chromeMat}><cylinderGeometry args={[0.04, 0.04, 2.95, 10]} /></mesh>
        ))}
        <mesh position={[-0.95, 1.85, 0.25]} material={matMenu150()} castShadow><boxGeometry args={[1.52, 0.82, 0.06]} /></mesh>
        <mesh position={[ 1.15, 1.85, 0.25]} material={matGhostTag(ghostStep)} scale={pop(t > 8.4 ? (t - 8.4) * 3 : 1)} castShadow>
          <boxGeometry args={[1.32, 0.72, 0.06]} />
        </mesh>

        {/* Steam Roller Grill + Rotating Dogs + Delicate Rising Steam Wisps (no sphere bubbles!) */}
        <group position={[-0.6, 0.66, 0.95]}>
          <mesh material={chromeMat} castShadow><boxGeometry args={[1.25, 0.14, 0.56]} /></mesh>
          {[-0.4, -0.2, 0, 0.2, 0.4].map((dx, i) => (
            <group key={i} position={[dx, 0.10, 0]} rotation={[0, f * 0.08 + i, Math.PI / 2]}>
              <mesh material={frankMat} castShadow><cylinderGeometry args={[0.032, 0.032, 0.36, 12]} /></mesh>
            </group>
          ))}
          {[-0.3, 0.0, 0.3].map((wx, i) => {
            const stC = ((f * 0.025 + i * 0.33) % 1);
            return (
              <mesh key={i} position={[wx + Math.sin(f * 0.12 + i) * 0.04, 0.28 + stC * 0.48, 0]} rotation={[0, 0, Math.sin(f * 0.1 + i) * 0.22]} material={steamMat}>
                <planeGeometry args={[0.07, 0.28 * (1 - stC * 0.4)]} />
              </mesh>
            );
          })}
        </group>
        <group position={[0.75, 0.80, 0.95]}>
          <mesh material={yellowMat} castShadow><cylinderGeometry args={[0.10, 0.11, 0.34, 14]} /></mesh>
          <mesh position={[0, 0.22, 0]} material={chromeMat}><cylinderGeometry args={[0.025, 0.025, 0.14, 10]} /></mesh>
        </group>
        <mesh position={[1.45, 0.74, 0.95]} material={chromeMat} castShadow><boxGeometry args={[0.24, 0.22, 0.20]} /></mesh>
        <mesh position={[1.75, 0.76, 0.95]} material={redMat} castShadow><cylinderGeometry args={[0.07, 0.055, 0.26, 12]} /></mesh>
        {/* Hero hot dog on Maya's hand/tray at Food Court */}
        {t >= 5.5 && t < 11.5 && <HeroHotDog pos={[-1.05, 0.72, 1.55]} />}

        {/* Outdoor Umbrella Tables + Chrome Stanchions (set back to z=5.6 so Z2->Z3 camera path stays completely clear) */}
        {[-3.85, 3.85].map((ux, i) => (
          <group key={i} position={[ux, 0, 5.6]}>
            <mesh position={[0, 0.36, 0]} material={walnutMat} castShadow><cylinderGeometry args={[0.48, 0.48, 0.05, 14]} /></mesh>
            <mesh position={[0, 0.95, 0]} material={chromeMat}><cylinderGeometry args={[0.03, 0.03, 1.9, 8]} /></mesh>
            <mesh position={[0, 1.95, 0]} material={burgundyMat} castShadow><coneGeometry args={[0.92, 0.38, 12]} /></mesh>
          </group>
        ))}
        {[-2.4, -1.6, 2.8].map((sx, i) => (
          <group key={i} position={[sx, 0, 2.75]}>
            <mesh position={[0, 0.45, 0]} material={chromeMat} castShadow><cylinderGeometry args={[0.03, 0.03, 0.9, 10]} /></mesh>
            <mesh position={[0, 0.03, 0]} material={chromeMat}><cylinderGeometry args={[0.14, 0.16, 0.06, 14]} /></mesh>
          </group>
        ))}
        <mesh position={[-2.0, 0.78, 2.75]} material={burgundyMat}><boxGeometry args={[0.9, 0.05, 0.04]} /></mesh>
      </group>

      {/* ===== Z3 WAREHOUSE GRAND ENTRANCE & PACKED PARKING LOT ===== */}
      <group>
        <mesh position={[10.8, 3.15, -0.5]} material={matWarehouseArchSign()} castShadow><boxGeometry args={[4.4, 0.92, 0.12]} /></mesh>
        <mesh position={[10.8, 1.35, -0.56]} material={glassMat}><boxGeometry args={[3.4, 2.5, 0.08]} /></mesh>
        <mesh position={[10.8, 2.45, -0.1]} material={burgundyMat} castShadow><boxGeometry args={[5.2, 0.24, 1.2]} /></mesh>

        {[5.8, 8.6, 11.4, 14.2].map((px, i) => (
          <group key={i}>
            <mesh position={[px, 0.018, 12.6]} material={whiteMat}><boxGeometry args={[0.10, 0.01, 4.2]} /></mesh>
            <mesh position={[px, 0.018, 17.2]} material={whiteMat}><boxGeometry args={[0.10, 0.01, 4.2]} /></mesh>
          </group>
        ))}

        <mesh position={[9.9, 2.35, 3.3]} material={chromeMat} castShadow><cylinderGeometry args={[0.08, 0.08, 3.0, 12]} /></mesh>
        <mesh position={[9.9, 2.85, 3.40]} material={matYearPole(t >= 11.4)} scale={pop(t >= 11.4 ? (t - 11.4) * 3 : 1)} castShadow>
          <boxGeometry args={[1.45, 0.85, 0.12]} />
        </mesh>
        <mesh position={[12.1, 0.98, 3.32]} material={chromeMat} castShadow><cylinderGeometry args={[0.06, 0.06, 1.95, 10]} /></mesh>
        <mesh position={[12.1, 1.95, 3.40]} material={matBeefWages()} castShadow><boxGeometry args={[1.85, 0.82, 0.08]} /></mesh>
        {st.cars.map((c, i) => <Car key={i} c={c} />)}
      </group>

      {/* ===== Z4 RIVAL STOREFRONT ACROSS BOULEVARD (z=3.8..8) ===== */}
      <group>
        <mesh position={[22.0, 2.45, 4.05]} material={matRivalSign()} castShadow><boxGeometry args={[3.2, 1.2, 0.10]} /></mesh>
        <mesh position={[22.0, 1.75, 4.45]} material={darkSteel} castShadow><boxGeometry args={[4.4, 0.18, 0.85]} /></mesh>
        <mesh position={[23.8, 1.15, 4.04]} material={glassMat}><boxGeometry args={[1.4, 1.9, 0.06]} /></mesh>
        <mesh position={[19.6, 0.20, 6.2]} material={darkSteel} castShadow><boxGeometry args={[0.68, 0.36, 0.68]} /></mesh>
        <group position={[19.6, 1.15, 6.2]} rotation={[0, 0, -0.15 - sag * 0.28]} scale={[1, 0.92 - sag * 0.18, 1]}>
          <mesh material={bunMat} castShadow><cylinderGeometry args={[0.38, 0.42, 1.85, 14]} /></mesh>
          <mesh position={[0, 0.1, 0.12]} material={frankMat} castShadow><cylinderGeometry args={[0.22, 0.24, 2.05, 14]} /></mesh>
          <mesh position={[0, 0.1, 0.32]} material={yellowMat}><boxGeometry args={[0.10, 1.75, 0.06]} /></mesh>
        </group>
      </group>

      {/* ===== Z5 SUPPLY-CHAIN FULL-SCREEN CUTAWAY & TOP-DOWN ROUTE MAP ===== */}
      <group>
        {/* Translucent Cyan Cutaway Box Frame */}
        <mesh position={[20.4, 1.55, -11.2]} material={cyanWireMat}><boxGeometry args={[5.4, 2.6, 2.6]} /></mesh>
        <mesh position={[23.8, 1.5, -14.8]} material={chromeMat} castShadow><cylinderGeometry args={[0.65, 0.65, 2.9, 16]} /></mesh>
        <mesh position={[23.8, 3.1, -14.8]} material={steelMat}><coneGeometry args={[0.68, 0.5, 16]} /></mesh>
        <mesh position={[20.8, 1.6, -15.5]} rotation={[0, 0, Math.PI / 2]} material={copperMat}><cylinderGeometry args={[0.07, 0.07, 6.4, 12]} /></mesh>

        {/* OLD BRAND dumpster + crate swap + stamping press */}
        <mesh position={[17.1, 0.65, -10.65]} material={matCrateLabel('OLD BRAND', '#444b54')}><boxGeometry args={[0.92, 0.44, 0.04]} /></mesh>
        <mesh position={[20.4, 0.78, -10.56]} material={steelMat}><boxGeometry args={[4.8, 0.14, 0.06]} /></mesh>
        <mesh position={[20.4, 0.78, -11.84]} material={steelMat}><boxGeometry args={[4.8, 0.14, 0.06]} /></mesh>
        {[-1.8, -0.9, 0, 0.9, 1.8].map((rx, i) => (
          <mesh key={i} position={[20.4 + rx, 0.78, -11.2]} rotation={[Math.PI / 2, f * 0.15, 0]} material={chromeMat}>
            <cylinderGeometry args={[0.07, 0.07, 1.14, 12]} />
          </mesh>
        ))}
        {/* Crates with labeled faces */}
        <group position={[18.2 - crateDrop * 0.95, 1.15 - crateDrop * 0.35, -11.2]} rotation={[0, 0, crateDrop * 0.6]}>
          <mesh material={steelMat} castShadow><boxGeometry args={[0.58, 0.48, 0.58]} /></mesh>
          <mesh position={[0, 0, 0.30]} material={matCrateLabel('OLD BRAND', '#4c5662')}><planeGeometry args={[0.50, 0.28]} /></mesh>
        </group>
        <group position={[19.2 + beltCycle, 1.12, -11.2]}>
          <mesh material={greenMat} castShadow><boxGeometry args={[0.68, 0.52, 0.64]} /></mesh>
          <mesh position={[0, 0, 0.33]} material={matCrateLabel('OWN BRAND', '#235a3f')}><planeGeometry args={[0.58, 0.30]} /></mesh>
        </group>

        {/* FULL-SCREEN TOP-DOWN ROUTE MAP TABLETOP (20.2 - 22.3s dive) */}
        <mesh position={[20.6, 0.05, -14.2]} rotation={[-Math.PI / 2, 0, 0]} material={matRouteMapFloor()} receiveShadow>
          <planeGeometry args={[5.2, 4.0]} />
        </mesh>
        <group position={[18.4 + truckT * 4.2, 0.32, -14.2 - Math.sin(truckT * Math.PI) * 0.6]}>
          <mesh position={[0, 0.20, 0]} material={orangeMat} castShadow><boxGeometry args={[0.85, 0.42, 0.44]} /></mesh>
          <mesh position={[0.52, 0.14, 0]} material={redMat} castShadow><boxGeometry args={[0.28, 0.30, 0.42]} /></mesh>
        </group>
      </group>

      {/* ===== Z6 WAREHOUSE AISLES HALL ===== */}
      <group>
        {[-1.0, 4.5, 10.0].map((tx, i) => (
          <group key={i} position={[tx, 3.85, -16.5]}>
            <mesh material={darkSteel}><boxGeometry args={[0.16, 0.22, 8.8]} /></mesh>
            <mesh position={[0, -0.35, 1.2]} material={chromeMat}><coneGeometry args={[0.28, 0.22, 12]} /></mesh>
            <mesh position={[0, -0.45, 1.2]} material={lampGlow}><sphereGeometry args={[0.10, 10, 8]} /></mesh>
          </group>
        ))}
        <OpenWarehouseBay x={0.6} z={-19.4} seed={1} />
        <OpenWarehouseBay x={5.2} z={-19.4} seed={3} />
        <OpenWarehouseBay x={9.8} z={-19.4} seed={5} />

        {/* T9 Compliance: ATTRACTION OFFER mounts ONLY on VO word attraction (>= 38.70s)! */}
        {attrVisible && (
          <group scale={pop((t - 38.70) * 3)}>
            {[-0.95, 0.95].map((dx, i) => (
              <mesh key={i} position={[3.8 + dx, 2.05, -16.1]} material={chromeMat}><cylinderGeometry args={[0.04, 0.04, 1.9, 10]} /></mesh>
            ))}
            <mesh position={[3.8, 3.05, -16.1]} material={matAisleAttraction()} castShadow><boxGeometry args={[2.5, 0.85, 0.10]} /></mesh>
          </group>
        )}

        <mesh position={[5.2, 2.95, -18.75]} material={matOdometer(odoStep)} castShadow><boxGeometry args={[2.4, 0.95, 0.14]} /></mesh>
        {[0, 1, 2].map((y) => (
          <mesh key={y} position={[3.8, 1.46 + y * 0.40, -16.1]} material={whiteMat} castShadow><boxGeometry args={[1.18, 0.36, 0.85]} /></mesh>
        ))}
        {[7.4, 8.2, 9.0].map((jx, i) => (
          <mesh key={i} position={[jx, 0.38, -17.9]} material={oliveMat} castShadow><cylinderGeometry args={[0.24, 0.24, 0.72, 14]} /></mesh>
        ))}

        {/* Detailed Industrial Forklift */}
        <group position={[forkX, 0, -17.6]}>
          <mesh position={[0, 0.42, 0]} material={yellowMat} castShadow><boxGeometry args={[1.15, 0.62, 0.74]} /></mesh>
          <mesh position={[-0.1, 1.05, 0]} material={darkSteel}><boxGeometry args={[0.75, 0.68, 0.66]} /></mesh>
          <mesh position={[-0.1, 1.44, 0]} material={orangeMat}><cylinderGeometry args={[0.08, 0.08, 0.12, 10]} /></mesh>
          <mesh position={[0.72, 0.95, 0]} material={steelMat}><boxGeometry args={[0.08, 1.85, 0.62]} /></mesh>
          <mesh position={[1.05, 0.42, 0]} material={walnutMat} castShadow><boxGeometry args={[0.64, 0.52, 0.64]} /></mesh>
        </group>

        {/* $1.50?! Bubbles + Dark Phone Slabs over 5 Z6 Extras (29.5 - 33.2s) */}
        {t >= 29.5 && t < 33.2 && [1.4, 2.4, 5.8, 7.8, 10.2].map((bx, i) => (
          <group key={i} position={[bx, 0, -16.4]}>
            <mesh position={[0, 1.85, 0]} material={matBubble150()} scale={pop((t - 29.5 - i * 0.12) * 3)}><boxGeometry args={[0.62, 0.34, 0.04]} /></mesh>
            <mesh position={[0.22, 0.95, 0.25]} material={darkMat}><boxGeometry args={[0.10, 0.18, 0.03]} /></mesh>
          </group>
        ))}

        {/* T15 Progressive 3D Cart Slot Items inside Maya's cart[0] */}
        {c0 && itemCount > 0 && (
          <group position={[c0.p[0], 0.44, c0.p[2]]}>
            {itemCount >= 1 && <mesh position={[-0.14, 0.06, -0.06]} material={redMat}><boxGeometry args={[0.16, 0.14, 0.14]} /></mesh>}
            {itemCount >= 2 && <mesh position={[ 0.10, 0.08,  0.04]} material={bunMat}><boxGeometry args={[0.16, 0.18, 0.12]} /></mesh>}
            {itemCount >= 3 && <mesh position={[-0.02, 0.10, -0.10]} material={oliveMat}><cylinderGeometry args={[0.06, 0.06, 0.22, 8]} /></mesh>}
            {itemCount >= 4 && <mesh position={[ 0.14, 0.10, -0.08]} material={blueCaseMat}><boxGeometry args={[0.18, 0.18, 0.14]} /></mesh>}
            {itemCount >= 5 && <mesh position={[-0.12, 0.14,  0.10]} material={greenMat}><boxGeometry args={[0.18, 0.16, 0.16]} /></mesh>}
            {itemCount >= 6 && <mesh position={[ 0.02, 0.18,  0.02]} material={orangeMat}><boxGeometry args={[0.22, 0.18, 0.18]} /></mesh>}
            {itemCount >= 7 && <mesh position={[ 0.00, 0.30,  0.00]} material={whiteMat}><boxGeometry args={[0.38, 0.22, 0.26]} /></mesh>}
            {itemCount >= 8 && <mesh position={[-0.08, 0.44, -0.04]} material={yellowMat}><boxGeometry args={[0.24, 0.16, 0.20]} /></mesh>}
            {itemCount >= 9 && <mesh position={[ 0.10, 0.46,  0.04]} material={burgundyMat}><boxGeometry args={[0.20, 0.18, 0.18]} /></mesh>}
          </group>
        )}
      </group>

      {/* ===== Z7 FULL-SCREEN TOP-DOWN FLOOR-PLAN X-RAY CUTAWAY ===== */}
      <group>
        <StockTicker pos={[-6.2, 2.9, -20.5]} trend="up" />
        <mesh position={[-9.2, 0.04, -16.8]} rotation={[-Math.PI / 2, 0, 0]} material={matBlueprintDeck()} receiveShadow>
          <planeGeometry args={[6.8, 6.8]} />
        </mesh>
        {/* Wireframe 3D translucent aisle blocks rising from the blueprint floor */}
        {[-11.2, -9.8, -8.4, -7.0].map((ax, i) => (
          <mesh key={i} position={[ax, 0.30, -16.8]} material={cyanWireMat}><boxGeometry args={[0.72, 0.50, 3.4]} /></mesh>
        ))}
        {/* Pulsing gold footprint_trail running through all 4 aisles + cart icon boxes */}
        {Array.from({length: 12}, (_, i) => {
          const lit = ((Math.floor(f * 0.3) + 12 - i) % 12) < 5;
          const fx = -11.6 + i * 0.46;
          const fz = -15.2 - Math.abs(Math.sin(i * 0.65)) * 2.8;
          return <mesh key={i} position={[fx, 0.14, fz]} material={lit ? goldGlow : cyanGlow}><sphereGeometry args={[0.11, 10, 8]} /></mesh>;
        })}
      </group>

      {/* ===== Z8 CHECKOUT HALL & EXIT FOYER ===== */}
      <group>
        <PlanterTree pos={[-14.2, 0, -4.6]} />
        <PlanterTree pos={[-14.2, 0,  2.2]} />
        <CoinStack pos={[-8.6, 0.68, -1.65]} count={6} />
        <mesh position={[-7.6, 0.70, -1.55]} material={rubberMat}><boxGeometry args={[1.65, 0.04, 0.44]} /></mesh>
        <mesh position={[-6.8, 0.84, -1.55]} material={steelMat} castShadow><boxGeometry args={[0.36, 0.28, 0.30]} /></mesh>
        <mesh position={[-8.0, 0.84, -1.53]} material={darkMat} castShadow><boxGeometry args={[0.26, 0.24, 0.18]} /></mesh>
        <mesh position={[-8.6, 0.80, -1.35]} material={chromeMat}><cylinderGeometry args={[0.03, 0.03, 0.24, 8]} /></mesh>
        {/* Receipt elevated so CART BILL: $287.40 NEVER sits behind bottom captions! */}
        <mesh
          position={[-6.8, 1.38 - receiptDrop * 0.12, -0.95]}
          scale={[1, 0.25 + receiptDrop * 0.75, 1]}
          material={matReceiptLong()}
          castShadow
        >
          <boxGeometry args={[0.56, 1.02, 0.025]} />
        </mesh>
        <mesh position={[-5.1, 2.85, 0.6]} material={matExitSign()} castShadow><boxGeometry args={[1.15, 0.50, 0.12]} /></mesh>
        <mesh position={[-5.1, 1.4, 0.6]} material={glassMat}><boxGeometry args={[0.04, 2.6, 1.9]} /></mesh>
      </group>
    </group>
  );
};

export const SetAfter: React.FC<Props> = ({f}) => {
  const t = f / 30;
  // Balanced warm practical fill across Z1 / Z3 / Z7 / Z8 while keeping ONE locked 'indoor' exposure
  if (t < 5.0 || (t >= 21.8 && t < 24.2) || t >= 51.0) {
    return (
      <>
        <pointLight position={[0, 2.9, -4.0]} color="#fff0d8" intensity={2.4} distance={11} />
        <pointLight position={[-0.98, 1.4, -4.95]} color="#ffce88" intensity={1.5} distance={7} />
        {t >= 23.0 && <pointLight position={[5.0, 3.4, 0.5]} color="#ffeed8" intensity={2.2} distance={14} />}
      </>
    );
  }
  if (t >= 10.7 && t < 13.5) {
    return <pointLight position={[11.0, 4.2, 6.0]} color="#fff5e4" intensity={1.5} distance={14} />;
  }
  if (t >= 24.2 && t < 25.6) {
    return <pointLight position={[9.0, 3.8, 4.8]} color="#ffeed8" intensity={2.4} distance={14} />;
  }
  if (t >= 25.6 && t < 29.5) {
    return <pointLight position={[-9.2, 3.8, -16.8]} color="#9be8ff" intensity={2.0} distance={10} />;
  }
  if (t >= 43.0 && t < 51.0) {
    return (
      <>
        <pointLight position={[-7.2, 2.8, -0.5]} color="#fff2dc" intensity={1.6} distance={9} />
        <pointLight position={[-6.8, 1.9, 0.4]} color="#fff6e6" intensity={2.4} distance={6} />
      </>
    );
  }
  return null;
};
