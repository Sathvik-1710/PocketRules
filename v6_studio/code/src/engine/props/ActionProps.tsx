import React, {useMemo} from 'react';
import * as THREE from 'three';

type BaseP = {pos?: [number, number, number]; ry?: number; sc?: number};

function useToon(color: string) {
  return useMemo(() => new THREE.MeshToonMaterial({color}), [color]);
}

export const CoinStack: React.FC<BaseP & {count: number; visible?: number}> = ({pos = [0, 0, 0], ry = 0, sc = 1, count, visible = count}) => {
  const gold = useToon('#c48e1a');
  const n = Math.max(0, Math.min(count, Math.floor(visible)));
  return (
    <group position={pos} rotation={[0, ry, 0]} scale={sc}>
      {Array.from({length: n}, (_, i) => (
        <mesh key={i} position={[0, 0.03 + i * 0.055, 0]} material={gold} castShadow>
          <cylinderGeometry args={[0.14, 0.14, 0.045, 16]} />
        </mesh>
      ))}
    </group>
  );
};

export const BlueprintBoard: React.FC<BaseP & {w?: number; h?: number}> = ({pos = [0, 1.3, 0], ry = 0, sc = 1, w = 1.4, h = 0.9}) => {
  const frame = useToon('#4a3525');
  const board = useToon('#1e4d6b');
  const line = useToon('#cbbba0');
  return (
    <group position={pos} rotation={[0, ry, 0]} scale={sc}>
      <mesh material={frame} castShadow><boxGeometry args={[w + 0.08, h + 0.08, 0.04]} /></mesh>
      <mesh position={[0, 0, 0.025]} material={board}><boxGeometry args={[w, h, 0.015]} /></mesh>
      <mesh position={[-w * 0.18, 0.08, 0.038]} material={line}><boxGeometry args={[w * 0.45, 0.03, 0.008]} /></mesh>
      <mesh position={[w * 0.12, -0.14, 0.038]} material={line}><boxGeometry args={[w * 0.52, 0.03, 0.008]} /></mesh>
    </group>
  );
};

export const PrintedReceipt: React.FC<BaseP & {progress?: number}> = ({pos = [0, 1.3, 0], ry = 0, sc = 1, progress = 1}) => {
  const paper = useToon('#cbbba0');
  const ink = useToon('#2b2b2b');
  const h = Math.max(0.15, Math.min(1.4, 0.15 + progress * 1.25));
  return (
    <group position={pos} rotation={[0, ry, 0]} scale={sc}>
      <mesh position={[0, -h / 2, 0]} material={paper} castShadow><boxGeometry args={[0.36, h, 0.018]} /></mesh>
      <mesh position={[0, -h * 0.3, 0.012]} material={ink}><boxGeometry args={[0.24, 0.025, 0.005]} /></mesh>
      <mesh position={[0, -h * 0.6, 0.012]} material={ink}><boxGeometry args={[0.20, 0.025, 0.005]} /></mesh>
    </group>
  );
};

export const MoneyBag: React.FC<BaseP> = ({pos = [0, 0, 0], ry = 0, sc = 1}) => {
  const sack = useToon('#a89068');
  const tie = useToon('#7a2b1d');
  return (
    <group position={pos} rotation={[0, ry, 0]} scale={sc}>
      <mesh position={[0, 0.22, 0]} scale={[1, 0.9, 0.9]} material={sack} castShadow><sphereGeometry args={[0.22, 14, 12]} /></mesh>
      <mesh position={[0, 0.42, 0]} material={tie}><cylinderGeometry args={[0.09, 0.11, 0.06, 12]} /></mesh>
      <mesh position={[0, 0.49, 0]} material={sack}><coneGeometry args={[0.13, 0.12, 12]} /></mesh>
    </group>
  );
};

export const BalanceScale: React.FC<BaseP & {tilt?: number}> = ({pos = [0, 0.9, 0], ry = 0, sc = 1, tilt = 0}) => {
  const brass = useToon('#b08423');
  const base = useToon('#3b2c20');
  return (
    <group position={pos} rotation={[0, ry, 0]} scale={sc}>
      <mesh position={[0, 0.04, 0]} material={base} castShadow><cylinderGeometry args={[0.18, 0.22, 0.08, 16]} /></mesh>
      <mesh position={[0, 0.34, 0]} material={brass} castShadow><cylinderGeometry args={[0.03, 0.035, 0.56, 12]} /></mesh>
      <group position={[0, 0.60, 0]} rotation={[0, 0, tilt]}>
        <mesh material={brass} castShadow><boxGeometry args={[0.72, 0.035, 0.035]} /></mesh>
        <mesh position={[-0.32, -0.18, 0]} material={brass}><cylinderGeometry args={[0.14, 0.10, 0.04, 14]} /></mesh>
        <mesh position={[0.32, -0.18, 0]} material={brass}><cylinderGeometry args={[0.14, 0.10, 0.04, 14]} /></mesh>
      </group>
    </group>
  );
};

export const StockTicker: React.FC<BaseP & {trend?: 'up' | 'down'}> = ({pos = [0, 1.9, 0], ry = 0, sc = 1, trend = 'up'}) => {
  const frame = useToon('#1f2428');
  const bar = useToon(trend === 'up' ? '#2a7b4f' : '#9e2a2b');
  return (
    <group position={pos} rotation={[0, ry, 0]} scale={sc}>
      <mesh material={frame} castShadow><boxGeometry args={[2.0, 0.34, 0.08]} /></mesh>
      <mesh position={[0, 0, 0.045]} material={bar}><boxGeometry args={[1.82, 0.16, 0.02]} /></mesh>
    </group>
  );
};

export const BankerLamp: React.FC<BaseP> = ({pos = [0, 0, 0], ry = 0, sc = 1}) => {
  const brass = useToon('#b08423');
  const green = useToon('#2a7b4f');
  return (
    <group position={pos} rotation={[0, ry, 0]} scale={sc}>
      <mesh position={[0, 0.14, 0]} material={brass} castShadow><cylinderGeometry args={[0.04, 0.08, 0.28, 12]} /></mesh>
      <mesh position={[0, 0.30, 0]} material={green} castShadow><boxGeometry args={[0.28, 0.11, 0.16]} /></mesh>
    </group>
  );
};

export const DeskPhone: React.FC<BaseP> = ({pos = [0, 0, 0], ry = 0, sc = 1}) => {
  const dark = useToon('#22262b');
  const brass = useToon('#b08423');
  return (
    <group position={pos} rotation={[0, ry, 0]} scale={sc}>
      <mesh position={[0, 0.055, 0]} material={dark} castShadow><boxGeometry args={[0.18, 0.11, 0.16]} /></mesh>
      <mesh position={[0.14, 0.14, 0.02]} material={brass}><cylinderGeometry args={[0.025, 0.025, 0.12, 8]} /></mesh>
      <mesh position={[-0.06, 0.18, 0.08]} material={dark}><cylinderGeometry args={[0.035, 0.035, 0.08, 8]} /></mesh>
    </group>
  );
};

export const Inkwell: React.FC<BaseP> = ({pos = [0, 0, 0], ry = 0, sc = 1}) => {
  const glass = useToon('#0d1b2a');
  const brass = useToon('#b08423');
  return (
    <group position={pos} rotation={[0, ry, 0]} scale={sc}>
      <mesh position={[0, 0.035, 0]} material={glass} castShadow><cylinderGeometry args={[0.045, 0.045, 0.07, 12]} /></mesh>
      <mesh position={[0, 0.07, 0]} material={brass}><cylinderGeometry args={[0.055, 0.055, 0.01, 12]} /></mesh>
    </group>
  );
};

export const Blotter: React.FC<BaseP> = ({pos = [0, 0, 0], ry = 0, sc = 1}) => {
  const paper = useToon('#cbbba0');
  const leather = useToon('#3a2a20');
  return (
    <group position={pos} rotation={[0, ry, 0]} scale={sc}>
      <mesh position={[0, 0.006, 0]} material={leather}><boxGeometry args={[0.35, 0.012, 0.25]} /></mesh>
      <mesh position={[0, 0.012, 0]} material={paper}><boxGeometry args={[0.33, 0.01, 0.23]} /></mesh>
    </group>
  );
};

export const OrderTicket: React.FC<BaseP> = ({pos = [0, 0, 0], ry = 0, sc = 1}) => {
  const paper = useToon('#cbbba0');
  const ink = useToon('#2b2b2b');
  return (
    <group position={pos} rotation={[0, ry, 0]} scale={sc}>
      <mesh position={[0, 0.005, 0]} material={paper} castShadow><boxGeometry args={[0.12, 0.01, 0.08]} /></mesh>
      <mesh position={[0, 0.007, 0.02]} material={ink}><boxGeometry args={[0.08, 0.003, 0.002]} /></mesh>
      <mesh position={[0, 0.007, 0]} material={ink}><boxGeometry args={[0.06, 0.003, 0.002]} /></mesh>
      <mesh position={[0, 0.007, -0.02]} material={ink}><boxGeometry args={[0.1, 0.003, 0.002]} /></mesh>
    </group>
  );
};

export const TickerTapeMachine: React.FC<BaseP> = ({pos = [0, 0, 0], ry = 0, sc = 1}) => {
  const frame = useToon('#3a2a20');
  const brass = useToon('#b08423');
  const tape = useToon('#f4ead6');
  return (
    <group position={pos} rotation={[0, ry, 0]} scale={sc}>
      <mesh position={[0, 0.5, 0]} material={frame} castShadow><boxGeometry args={[0.5, 1.0, 0.4]} /></mesh>
      <mesh position={[0, 1.05, 0]} material={brass}><cylinderGeometry args={[0.04, 0.04, 0.3, 8]} /></mesh>
      <mesh position={[0, 0.5, 0.22]} material={tape}><boxGeometry args={[0.35, 0.8, 0.01]} /></mesh>
    </group>
  );
};

export const WallClock: React.FC<BaseP> = ({pos = [0, 0, 0], ry = 0, sc = 1}) => {
  const brass = useToon('#b08423');
  const face = useToon('#f4ead6');
  const hand = useToon('#241726');
  return (
    <group position={pos} rotation={[0, ry, 0]} scale={sc}>
      <mesh position={[0, 0, 0.02]} material={brass} castShadow><cylinderGeometry args={[0.3, 0.3, 0.05, 24]} /></mesh>
      <mesh position={[0, 0, 0.05]} material={face}><cylinderGeometry args={[0.26, 0.26, 0.02, 24]} /></mesh>
      <mesh position={[0, 0, 0.06]} material={hand}><boxGeometry args={[0.008, 0.18, 0.01]} /></mesh>
      <mesh position={[0, 0, 0.06]} material={hand}><boxGeometry args={[0.008, 0.12, 0.01]} /></mesh>
    </group>
  );
};

let _shaftTex: THREE.CanvasTexture | null = null;
function getShaftTex(): THREE.CanvasTexture | null {
  if (_shaftTex || typeof document === 'undefined') return _shaftTex;
  const c = document.createElement('canvas'); c.width = 64; c.height = 256;
  const g = c.getContext('2d')!;
  const gr = g.createLinearGradient(0, 0, 0, 256);
  gr.addColorStop(0, 'rgba(255,255,255,0.85)');
  gr.addColorStop(1, 'rgba(255,255,255,0)');
  g.fillStyle = gr; g.fillRect(0, 0, 64, 256);
  const gx = g.createLinearGradient(0, 0, 64, 0);
  gx.addColorStop(0, 'rgba(0,0,0,1)'); gx.addColorStop(0.22, 'rgba(0,0,0,0)');
  gx.addColorStop(0.78, 'rgba(0,0,0,0)'); gx.addColorStop(1, 'rgba(0,0,0,1)');
  g.globalCompositeOperation = 'destination-out';
  g.fillStyle = gx; g.fillRect(0, 0, 64, 256);
  _shaftTex = new THREE.CanvasTexture(c);
  _shaftTex.colorSpace = THREE.SRGBColorSpace;
  return _shaftTex;
}

export const LightShaft: React.FC<BaseP & {color?: string; w?: number; len?: number; opacity?: number}> = ({
  pos = [0, 3.6, 0], ry = 0, sc = 1, color = '#ffe59e', w = 1.6, len = 3.2, opacity = 0.22,
}) => {
  const mat = useMemo(() => new THREE.MeshBasicMaterial({
    map: getShaftTex(), color, blending: THREE.AdditiveBlending, depthWrite: false, transparent: true, opacity, side: THREE.DoubleSide,
  }), [color, opacity]);
  return (
    <group position={pos} rotation={[0, ry, 0]} scale={sc}>
      {[0, Math.PI / 2].map((r, i) => (
        <mesh key={i} position={[0, -len / 2, 0]} rotation={[0, r, 0]} material={mat}>
          <planeGeometry args={[w, len]} />
        </mesh>
      ))}
    </group>
  );
};

export const MarbleColumn: React.FC<BaseP & {h?: number; color?: string; trim?: string}> = ({
  pos = [0, 0, 0], ry = 0, sc = 1, h = 4.2, color = '#dfd5c3', trim = '#c9a227',
}) => {
  const shaftM = useToon(color);
  const trimM = useToon(trim);
  return (
    <group position={pos} rotation={[0, ry, 0]} scale={sc}>
      <mesh position={[0, 0.14, 0]} material={trimM} castShadow><boxGeometry args={[0.56, 0.28, 0.56]} /></mesh>
      <mesh position={[0, h / 2, 0]} material={shaftM} castShadow><cylinderGeometry args={[0.19, 0.22, h - 0.52, 16]} /></mesh>
      <mesh position={[0, h - 0.14, 0]} material={trimM} castShadow><boxGeometry args={[0.58, 0.28, 0.58]} /></mesh>
    </group>
  );
};