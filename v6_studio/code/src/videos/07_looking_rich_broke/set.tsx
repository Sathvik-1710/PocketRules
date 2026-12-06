import React from 'react';
import * as THREE from 'three';
import type {Tod} from '../../engine/look/look';
import {shotAt, pop} from '../../engine/core/clock';
import {BespokeSet} from '../../engine/core/setBuilder';
import {CoinStack, MoneyBag, BalanceScale, BankerLamp, LightShaft, MarbleColumn} from '../../engine/props/ActionProps';
import {Town, StreetClock} from '../../engine/kits/downtown/town';
import {Car} from '../../engine/kits/downtown/street';
import {ROOM_DEFS} from './solids';
import {PALETTE as P} from './look';
import type {Stage} from './stage';

export const AUDIO: {voice: string | null; bed: string | null} = {
  voice: '07_looking_rich_broke/voice.wav',
  bed: '07_looking_rich_broke/bed.wav',
};

export const useSetData = () => ({});

type Props = {d: any; f: number; st: Stage; cam: THREE.Vector3; vel: (THREE.Vector3 | null)[]; tod: Tod};

const brassMat  = new THREE.MeshToonMaterial({color: '#c9a227'});
const goldMat   = new THREE.MeshToonMaterial({color: P.gold});
const greenMat  = new THREE.MeshToonMaterial({color: P.green});
const redMat    = new THREE.MeshToonMaterial({color: P.red});
const darkMat   = new THREE.MeshToonMaterial({color: P.ink});
const velvetMat = new THREE.MeshToonMaterial({color: P.burgundy});
const shrubMat  = new THREE.MeshToonMaterial({color: '#34683b'});
const woodMat   = new THREE.MeshToonMaterial({color: P.walnut});
const chromeMat = new THREE.MeshToonMaterial({color: '#c5ccd6'});
const crystalMat= new THREE.MeshToonMaterial({color: '#d8e4f0'});
const warmLamp  = new THREE.MeshBasicMaterial({color: '#ffe49e'});
const glassGlow = new THREE.MeshBasicMaterial({color: '#f7d996', transparent: true, opacity: 0.34});
const nightGlass= new THREE.MeshBasicMaterial({color: '#324e76'});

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
  g.lineWidth = Math.max(8, Math.round(w * 0.025));
  g.strokeRect(g.lineWidth / 2, g.lineWidth / 2, w - g.lineWidth, h - g.lineWidth);
  g.textAlign = 'center';
  g.textBaseline = 'middle';
  const step = h / (lines.length + 1);
  lines.forEach((ln, i) => {
    g.font = `900 ${ln.size ?? Math.round(h * 0.18)}px "Arial Black", Impact, sans-serif`;
    g.fillStyle = ln.color ?? P.ink;
    g.fillText(ln.text, w / 2, ln.y ?? step * (i + 1));
  });
}

const matHotelSign = () => cardMat('hotel_sign', 512, 160, (g, w, h) =>
  drawCard(g, w, h, P.burgundy, P.gold, [
    {text: 'HOTEL GRAND', color: P.cream, size: 46, y: 54},
    {text: 'VALET  $50', color: P.goldPop, size: 46, y: 114},
  ])
);

const matFiftyBill = () => cardMat('fifty_bill', 256, 128, (g, w, h) =>
  drawCard(g, w, h, '#2d7a47', '#1c4d2d', [
    {text: '$50  TIP', color: '#f2ead2', size: 46, y: 66},
  ])
);

const matUpgrade1 = () => cardMat('upg_1', 256, 140, (g, w, h) =>
  drawCard(g, w, h, P.cream, P.gold, [
    {text: '1. WATCH', color: P.ink, size: 32, y: 46},
    {text: '$6,000', color: P.red, size: 44, y: 100},
  ])
);
const matUpgrade2 = () => cardMat('upg_2', 256, 140, (g, w, h) =>
  drawCard(g, w, h, P.cream, P.gold, [
    {text: '2. LOAFERS', color: P.ink, size: 30, y: 46},
    {text: '$900', color: P.red, size: 44, y: 100},
  ])
);
const matUpgrade3 = () => cardMat('upg_3', 256, 140, (g, w, h) =>
  drawCard(g, w, h, P.cream, P.gold, [
    {text: '3. VIP BOOTH', color: P.ink, size: 28, y: 46},
    {text: '$2,000', color: P.red, size: 44, y: 100},
  ])
);
const matDrain40k = () => cardMat('drain_40k', 320, 140, (g, w, h) =>
  drawCard(g, w, h, '#7a1118', P.goldPop, [
    {text: 'DRAINING CASH', color: P.cream, size: 26, y: 42},
    {text: '-$40K / YEAR', color: '#ffdf6b', size: 42, y: 98},
  ])
);

const matFuelEmpty = () => cardMat('fuel_empty', 360, 220, (g, w, h) =>
  drawCard(g, w, h, P.cream, P.red, [
    {text: 'FUEL GAUGE', color: P.ink, size: 28, y: 46},
    {text: '[ E ]  EMPTY', color: P.red, size: 52, y: 120},
    {text: '$0 GAS LEFT', color: P.ink, size: 26, y: 178},
  ])
);

const matPropPrices = () => cardMat('prop_prices_v2', 512, 320, (g, w, h) =>
  drawCard(g, w, h, P.cream, P.gold, [
    {text: 'STATUS UPGRADES', color: P.burgundy, size: 32, y: 48},
    {text: 'WATCH       $6K', color: P.ink, size: 36, y: 118},
    {text: 'LOAFERS    $900', color: P.ink, size: 36, y: 184},
    {text: 'VIP BOOTH $2,000', color: P.red, size: 38, y: 252},
  ])
);

const matDinerSign = () => cardMat('diner_sign', 512, 180, (g, w, h) =>
  drawCard(g, w, h, P.diner, P.teal, [
    {text: 'NIGHT DINER', color: P.cream, size: 42, y: 58},
    {text: 'CHECK: $14.00', color: P.goldPop, size: 48, y: 124},
  ])
);

const matDeclined = (declined: boolean) => cardMat(`pos_${declined ? 'no' : 'ok'}`, 320, 200, (g, w, h) =>
  drawCard(g, w, h, declined ? '#4a1212' : '#183a28', declined ? P.red : P.green, [
    {text: 'METAL CARD', color: P.cream, size: 28, y: 54},
    {text: declined ? 'DECLINED!' : 'TAP TO PAY', color: declined ? '#ff7070' : '#a8f0c6', size: 44, y: 126},
  ])
);

const matXrayDiagram = () => cardMat('xray_diag_v2', 800, 480, (g, w, h) => {
  drawCard(g, w, h, '#142030', P.gold, []);
  g.strokeStyle = '#334e68';
  g.lineWidth = 6;
  g.beginPath(); g.moveTo(w / 2, 24); g.lineTo(w / 2, h - 24); g.stroke();
  g.textAlign = 'center'; g.textBaseline = 'middle';
  g.font = '900 32px "Arial Black", sans-serif'; g.fillStyle = '#ff7070';
  g.fillText('DIDEROT TRAP', w * 0.25, 56);
  g.font = '900 24px "Arial Black", sans-serif'; g.fillStyle = P.cream;
  g.fillText('1 BUY = 3 UPGRADES', w * 0.25, 118);
  g.fillStyle = P.red;
  g.fillRect(w * 0.12, 165, w * 0.26, 200);
  g.fillStyle = '#fff'; g.font = '900 38px "Arial Black", sans-serif';
  g.fillText('-$40K', w * 0.25, 240);
  g.font = '900 24px "Arial Black", sans-serif';
  g.fillText('YEARLY DRAIN', w * 0.25, 310);
  g.font = '900 32px "Arial Black", sans-serif'; g.fillStyle = '#5ee89c';
  g.fillText("LEO'S 2X RULE", w * 0.75, 56);
  g.font = '900 22px "Arial Black", sans-serif'; g.fillStyle = P.cream;
  g.fillText('1. BANK 40% UNSEEN', w * 0.75, 114);
  g.fillText('2. PAY 2X IN CASH', w * 0.75, 148);
  g.fillStyle = P.green;
  g.fillRect(w * 0.62, 180, w * 0.26, 185);
  g.fillStyle = P.goldPop; g.font = '900 38px "Arial Black", sans-serif';
  g.fillText('+$180,000', w * 0.75, 250);
  g.font = '900 24px "Arial Black", sans-serif'; g.fillStyle = '#fff';
  g.fillText('KEPT ASSETS', w * 0.75, 315);
});

const matPaperCheck = () => cardMat('paper_check', 256, 320, (g, w, h) =>
  drawCard(g, w, h, P.cream, P.ink, [
    {text: 'DINER CHECK', color: P.ink, size: 28, y: 52},
    {text: 'BURGER $11', color: P.slate, size: 24, y: 120},
    {text: 'COFFEE  $3', color: P.slate, size: 24, y: 168},
    {text: 'DUE: $14.00', color: P.red, size: 34, y: 248},
  ])
);

const matDeedSign = () => cardMat('deed_sign', 512, 260, (g, w, h) =>
  drawCard(g, w, h, P.cream, P.green, [
    {text: 'PROPERTY DEED', color: P.ink, size: 34, y: 52},
    {text: 'PAID IN FULL', color: P.green, size: 48, y: 126},
    {text: '12 BRICK UNITS', color: P.brick, size: 36, y: 200},
  ])
);

const PottedTree: React.FC<{p: [number, number, number]}> = ({p}) => (
  <group position={p}>
    <mesh position={[0, 0.26, 0]} material={woodMat} castShadow><cylinderGeometry args={[0.24, 0.18, 0.52, 12]} /></mesh>
    <mesh position={[0, 0.78, 0]} material={shrubMat} castShadow><sphereGeometry args={[0.38, 12, 10]} /></mesh>
    <mesh position={[0, 1.15, 0]} material={shrubMat} castShadow><sphereGeometry args={[0.26, 12, 10]} /></mesh>
  </group>
);

const Stanchion: React.FC<{p: [number, number, number]}> = ({p}) => (
  <group position={p}>
    <mesh position={[0, 0.03, 0]} material={brassMat}><cylinderGeometry args={[0.14, 0.16, 0.06, 12]} /></mesh>
    <mesh position={[0, 0.45, 0]} material={brassMat}><cylinderGeometry args={[0.03, 0.03, 0.85, 10]} /></mesh>
    <mesh position={[0, 0.90, 0]} material={brassMat}><sphereGeometry args={[0.06, 10, 8]} /></mesh>
  </group>
);

export const SetBefore: React.FC<Props> = ({f, st, tod}) => {
  const s = shotAt(f);
  const lf = s.lf;
  const clamp01 = (x: number) => Math.min(1, Math.max(0, x));
  const declined =
    (s.name === 'hook' && (lf < 106 || lf >= 156)) ||
    (s.name === 'fakeout' && lf >= 38) ||
    (s.name === 'payoff' && lf >= 45);
  // Setup: $50 TIP travels smoothly from Victor's hand into Valet's podium dish (lf 124..168)
  const billK = s.name === 'setup' ? clamp01((lf - 124) / 38) : 1;
  const billPos: [number, number, number] = s.name === 'setup'
    ? [-0.15 + 0.53 * billK, 1.12 - 0.24 * Math.pow(billK, 2), 6.20 - 0.02 * billK]
    : [0.38, 0.88, 6.18];
  const billVis = s.name === 'setup' ? lf >= 124 : s.name === 'mockery';
  // Hook: silver METAL CARD pulls from counter, rubs against Victor's yellow tie (lf 105..144), and SLAPS terminal (lf 145..174)
  const buffT = s.name === 'hook' && lf >= 102 && lf < 146 ? Math.sin(Math.PI * clamp01((lf - 102) / 44)) : 0;
  const slapT = s.name === 'hook' && lf >= 146 && lf < 176 ? Math.sin(Math.PI * clamp01((lf - 146) / 28)) : 0;
  const cardTapX = -11.18 + 0.55 * buffT + 0.14 * buffT * Math.sin(lf * 0.7) - 0.22 * slapT;
  const cardTapY = 0.74 + 0.42 * buffT + 0.26 * slapT;
  const cardTapZ = -15.62 + 0.36 * buffT + 0.14 * slapT;
  // Flip: 3 unnecessary upgrades pop 1-2-3 (lf 130, 152, 170) then drop into -$40K drain (lf >= 188)
  const drainT = s.name === 'flip' ? clamp01((lf - 188) / 36) : 0;
  const dripY = 1.65 - ((f * 0.035) % 0.9);

  return (
    <>
      {/* Real 1930s Downtown city block + painted sky + clouds + streetlamps + skyline */}
      <Town tod={tod} />
      <StreetClock hours={st.clock} />
      {st.cars.map((c, i) => <Car key={i} c={c} />)}

      {/* Architectural room shells + grounded podiums/counters */}
      <BespokeSet defs={ROOM_DEFS} floorColor={P.curb} floorMat="concrete" floorSize={[1, 1]} />

      {/* === ZONE 1: HOTEL GRAND MARQUEE, OPEN FOYER ARCHWAY, VALET PODIUM, PLANTERS & CAFE PATIO === */}
      <mesh position={[0, 3.6, 4.32]} material={matHotelSign()}>
        <planeGeometry args={[3.1, 0.92]} />
      </mesh>
      <mesh position={[-1.58, 1.55, 4.14]} material={brassMat}><boxGeometry args={[0.14, 3.1, 0.24]} /></mesh>
      <mesh position={[1.58, 1.55, 4.14]} material={brassMat}><boxGeometry args={[0.14, 3.1, 0.24]} /></mesh>
      <mesh position={[-2.85, 1.75, 4.30]} material={glassGlow}><planeGeometry args={[1.4, 2.2]} /></mesh>
      <mesh position={[2.85, 1.75, 4.30]} material={glassGlow}><planeGeometry args={[1.4, 2.2]} /></mesh>
      <PottedTree p={[-1.95, 0, 4.65]} />
      <PottedTree p={[1.95, 0, 4.65]} />
      {/* Side VIP runway stanchions along left & right edges of red carpet */}
      <Stanchion p={[-1.05, 0, 5.2]} />
      <Stanchion p={[-1.05, 0, 7.2]} />
      <Stanchion p={[1.05, 0, 5.2]} />
      <Stanchion p={[1.05, 0, 7.2]} />
      <mesh position={[-1.05, 0.78, 6.2]} rotation={[Math.PI / 2, 0, 0]} material={velvetMat}>
        <cylinderGeometry args={[0.026, 0.026, 2.0, 10]} />
      </mesh>
      <mesh position={[1.05, 0.78, 6.2]} rotation={[Math.PI / 2, 0, 0]} material={velvetMat}>
        <cylinderGeometry args={[0.026, 0.026, 2.0, 10]} />
      </mesh>
      {/* Grounded Valet Tip Podium + brass dish + animated $50 TIP handoff */}
      <mesh position={[0.38, 0.85, 6.18]} material={brassMat}><cylinderGeometry args={[0.14, 0.12, 0.04, 12]} /></mesh>
      {billVis && (
        <mesh position={billPos} rotation={[s.name === 'setup' && lf < 156 ? -0.35 : -Math.PI / 2, 0, 0.22]} material={matFiftyBill()}>
          <planeGeometry args={[0.38, 0.19]} />
        </mesh>
      )}

      {/* Cafe patio cups on cafe_table + wooden chair + lamp */}
      <mesh position={[2.82, 0.81, 6.2]} material={crystalMat}><cylinderGeometry args={[0.065, 0.05, 0.1, 10]} /></mesh>
      <mesh position={[3.08, 0.81, 6.2]} material={warmLamp}><cylinderGeometry args={[0.06, 0.05, 0.09, 10]} /></mesh>
      <mesh position={[3.65, 0.25, 6.2]} material={woodMat} castShadow><boxGeometry args={[0.45, 0.5, 0.45]} /></mesh>

      {/* Fuel-empty sign mounted higher/right on curb pole beside coupe so Frame 0 stays 100% readable */}
      <mesh position={[3.05, 0.92, 7.60]} material={darkMat}><cylinderGeometry args={[0.035, 0.045, 1.84, 10]} /></mesh>
      <mesh position={[3.05, 2.18, 7.66]} rotation={[0, -0.35, 0]} material={matFuelEmpty()}>
        <planeGeometry args={[1.15, 0.7]} />
      </mesh>

      {/* === HOTEL INTERIOR DRESSING (`escalate` lounge: columns, light shaft, loafers, watch, VIP booth) === */}
      <MarbleColumn pos={[-2.35, 0, -2.8]} h={4.4} />
      <MarbleColumn pos={[2.35, 0, -2.8]} h={4.4} />
      <LightShaft pos={[0, 3.8, -1.6]} color="#ffe59e" w={2.1} len={3.0} opacity={0.22} />
      <mesh position={[0, 1.9, -1.55]} material={matPropPrices()} scale={s.name === 'escalate' ? pop(lf, 0, 10) : 0}>
        <planeGeometry args={[1.55, 0.96]} />
      </mesh>
      {/* Oversize Gold Watch, Leather Loafers & Gold Cufflink Box synced on lounge_ped (y=0.96) */}
      <mesh position={[-0.45, 1.03, -1.55]} rotation={[0.4, 0, 0]} material={goldMat} castShadow><cylinderGeometry args={[0.14, 0.14, 0.06, 16]} /></mesh>
      <mesh position={[-0.08, 1.00, -1.52]} scale={s.name === 'escalate' ? pop(lf, 78, 8) : 1} material={woodMat} castShadow><boxGeometry args={[0.20, 0.08, 0.11]} /></mesh>
      <mesh position={[0.16, 1.00, -1.52]} scale={s.name === 'escalate' ? pop(lf, 78, 8) : 1} material={woodMat} castShadow><boxGeometry args={[0.20, 0.08, 0.11]} /></mesh>
      <mesh position={[0.46, 1.01, -1.48]} scale={s.name === 'escalate' ? pop(lf, 138, 8) : 1} material={goldMat} castShadow><boxGeometry args={[0.16, 0.08, 0.14]} /></mesh>
      <BankerLamp pos={[0.56, 0.96, -1.64]} />
      {/* Glowing VIP Booth neon sign above booth + champagne bucket */}
      <mesh position={[-2.6, 1.55, -1.72]} material={warmLamp}><boxGeometry args={[1.05, 0.24, 0.06]} /></mesh>
      <mesh position={[-2.6, 0.88, -0.35]} material={chromeMat} castShadow><cylinderGeometry args={[0.14, 0.11, 0.28, 12]} /></mesh>
      <mesh position={[-2.6, 1.04, -0.35]} material={greenMat}><cylinderGeometry args={[0.05, 0.06, 0.28, 10]} /></mesh>
      <mesh position={[0, 3.6, -0.4]} material={warmLamp}><sphereGeometry args={[0.22, 12, 10]} /></mesh>
      <mesh position={[-2.4, 3.4, -0.8]} material={warmLamp}><sphereGeometry args={[0.14, 10, 8]} /></mesh>
      <mesh position={[2.4, 3.4, -0.8]} material={warmLamp}><sphereGeometry args={[0.14, 10, 8]} /></mesh>

      {/* === ZONE 2: RETRO NIGHT DINER INTERIOR ($14 paper check + metal card + open empty velvet boxes + pie dome) === */}
      <mesh position={[-11.5, 2.65, -18.95]} material={matDinerSign()}>
        <planeGeometry args={[2.5, 0.88]} />
      </mesh>
      <mesh position={[-14.3, 2.4, -18.98]} material={nightGlass}><planeGeometry args={[2.1, 1.4]} /></mesh>
      <mesh position={[-8.7, 2.4, -18.98]} material={nightGlass}><planeGeometry args={[2.1, 1.4]} /></mesh>
      <mesh position={[-13.0, 2.6, -18.9]} material={warmLamp}><sphereGeometry args={[0.13, 10, 8]} /></mesh>
      <mesh position={[-10.0, 2.6, -18.9]} material={warmLamp}><sphereGeometry args={[0.13, 10, 8]} /></mesh>
      <mesh position={[-13.0, 0.96, -15.9]} material={chromeMat} castShadow><cylinderGeometry args={[0.15, 0.17, 0.45, 12]} /></mesh>
      <mesh position={[-12.2, 0.88, -15.9]} material={crystalMat}><cylinderGeometry args={[0.18, 0.18, 0.22, 14]} /></mesh>
      {/* Crisp $14 printed diner check & animated silver metal card */}
      <mesh position={[-10.95, 0.74, -15.72]} rotation={[-Math.PI / 2, 0, 0.18]} material={matPaperCheck()}><planeGeometry args={[0.30, 0.38]} /></mesh>
      <mesh position={[cardTapX, cardTapY, cardTapZ]} rotation={[(buffT + slapT) * 0.65, -0.25, 0]} material={chromeMat}><boxGeometry args={[0.20, 0.02, 0.13]} /></mesh>
      <mesh position={[-11.4, 0.92, -15.65]} rotation={[-0.25, 0.15, 0]} material={matDeclined(declined)}>
        <planeGeometry args={[0.78, 0.48]} />
      </mesh>
      {s.name === 'fakeout' && (
        <>
          {/* Two open hinged luxury velvet boxes — hollow dark interiors proving zero real cash! */}
          <group position={[-10.58, 0.74, -15.68]}>
            <mesh position={[0, 0.04, 0]} material={velvetMat} castShadow><boxGeometry args={[0.26, 0.08, 0.24]} /></mesh>
            <mesh position={[0, 0.085, 0]} material={darkMat}><boxGeometry args={[0.20, 0.015, 0.18]} /></mesh>
            <mesh position={[0, 0.15, -0.10]} rotation={[-1.15, 0, 0]} material={velvetMat} castShadow><boxGeometry args={[0.26, 0.03, 0.22]} /></mesh>
          </group>
          <group position={[-10.18, 0.74, -15.62]} rotation={[0, -0.35, 0]}>
            <mesh position={[0, 0.04, 0]} material={velvetMat} castShadow><boxGeometry args={[0.24, 0.08, 0.22]} /></mesh>
            <mesh position={[0, 0.085, 0]} material={darkMat}><boxGeometry args={[0.18, 0.015, 0.16]} /></mesh>
            <mesh position={[0, 0.14, -0.09]} rotation={[-1.15, 0, 0]} material={velvetMat} castShadow><boxGeometry args={[0.24, 0.03, 0.20]} /></mesh>
          </group>
        </>
      )}

      {/* === ZONE 3A: 3D X-RAY VAULT CUTAWAY (columns, light shaft, animated falling red drain vs rising coin tower) === */}
      <MarbleColumn pos={[8.2, 0, -30.5]} h={4.5} color="#28384e" trim={P.gold} />
      <MarbleColumn pos={[13.8, 0, -30.5]} h={4.5} color="#28384e" trim={P.gold} />
      <LightShaft pos={[12.5, 3.9, -29.2]} color="#9ff7b8" w={1.9} len={3.2} opacity={0.20} />
      <LightShaft pos={[9.4, 3.9, -29.2]} color="#ff8585" w={1.6} len={3.2} opacity={0.18} />
      <mesh position={[11.0, 2.35, -31.55]} material={matXrayDiagram()}>
        <planeGeometry args={[4.1, 2.46]} />
      </mesh>
      <BalanceScale pos={[11.0, 0.64, -29.2]} tilt={0.32} />
      <mesh position={[9.4, dripY, -29.2]} material={redMat} castShadow><boxGeometry args={[0.38, 0.22, 0.32]} /></mesh>
      <mesh position={[9.4, 0.68, -29.2]} material={redMat} castShadow><boxGeometry args={[0.6, 0.09, 0.42]} /></mesh>
      {/* Animated 3 Unnecessary Upgrades + -$40K / YEAR Drain Signifier — ONLY appear on exact spoken trigger frames! */}
      {s.name === 'flip' && lf >= 126 && (
        <mesh position={[9.85, 1.24 - 0.32 * drainT, -29.0]} scale={pop(lf, 126, 8)} material={matUpgrade1()}>
          <planeGeometry args={[0.76, 0.42]} />
        </mesh>
      )}
      {s.name === 'flip' && lf >= 150 && (
        <mesh position={[10.68, 1.38 - 0.38 * drainT, -29.0]} scale={pop(lf, 150, 8)} material={matUpgrade2()}>
          <planeGeometry args={[0.76, 0.42]} />
        </mesh>
      )}
      {s.name === 'flip' && lf >= 168 && (
        <mesh position={[11.50, 1.24 - 0.32 * drainT, -29.0]} scale={pop(lf, 168, 8)} material={matUpgrade3()}>
          <planeGeometry args={[0.76, 0.42]} />
        </mesh>
      )}
      {s.name === 'flip' && lf >= 186 && (
        <mesh position={[10.68, 1.88 - 0.22 * drainT, -28.88]} scale={pop(lf, 186, 8)} material={matDrain40k()}>
          <planeGeometry args={[1.18, 0.50]} />
        </mesh>
      )}
      <CoinStack pos={[12.5, 0.64, -29.2]} count={9} visible={s.name === 'flip' ? Math.min(9, Math.floor(lf / 16) + 2) : 9} />
      <MoneyBag pos={[13.1, 0.64, -29.2]} />

      {/* === ZONE 3B: LEO'S BRICK STOOP AT GOLDEN SUNSET (only revealed in reveal beat so early sidewalk shots stay spoiler-free!) === */}
      {s.name === 'reveal' && (
        <>
          <mesh position={[-4.3, 1.48, 5.45]} material={matDeedSign()}>
            <planeGeometry args={[1.55, 0.78]} />
          </mesh>
          <CoinStack pos={[-4.65, 0.80, 5.4]} count={6} visible={6} />
          <MoneyBag pos={[-4.05, 0.80, 5.4]} sc={0.85} />
        </>
      )}
      <BankerLamp pos={[-4.35, 0.80, 5.15]} />
      <PottedTree p={[-7.2, 0, 4.75]} />
    </>
  );
};

export const SetAfter: React.FC<Props> = ({f}) => {
  const s = shotAt(f);
  if (s.name === 'hook' || s.name === 'fakeout' || s.name === 'payoff') {
    return <pointLight position={[-11.4, 2.6, -15.2]} color="#88b8ff" intensity={2.4} distance={9} />;
  }
  if (s.name === 'escalate') {
    return <pointLight position={[0.0, 2.8, 0.2]} color="#ffd588" intensity={2.4} distance={8} />;
  }
  if (s.name === 'reveal') {
    return <pointLight position={[-5.4, 2.8, 5.8]} color="#ffb868" intensity={2.4} distance={8} />;
  }
  return null;
};
