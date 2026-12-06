import React from 'react';
import * as THREE from 'three';
import type {Tod} from '../../engine/look/look';
import {BespokeSet} from '../../engine/core/setBuilder';
import {BalanceScale, LightShaft, MarbleColumn} from '../../engine/props/ActionProps';
import {StreetClock} from '../../engine/kits/downtown/town';
import {
  ModernCar, ModernDeliveryTruck, TexturedArchitectureBlock,
  DriftingCloudShadows, FloatingDustMotes,
} from '../../engine/kits/wonder';
import {ROOM_DEFS} from './solids';
import type {Stage} from './stage';

export const AUDIO: {voice: string | null; bed: string | null} = {
  voice: '09_late_filing_trap/voice.wav',
  bed: '09_late_filing_trap/bed.wav',
};

export const useSetData = () => ({});

type Props = {d: any; f: number; st: Stage; cam: THREE.Vector3; vel: (THREE.Vector3 | null)[]; tod: Tod};

const CARD_CACHE = new Map<string, THREE.MeshBasicMaterial>();
function cardMat(key: string, w: number, h: number, draw: (g: CanvasRenderingContext2D, w: number, h: number) => void): THREE.MeshBasicMaterial {
  const hit = CARD_CACHE.get(key);
  if (hit) return hit;
  if (typeof document === 'undefined') {
    const m = new THREE.MeshBasicMaterial({color: '#d8d2c6'});
    CARD_CACHE.set(key, m);
    return m;
  }
  const c = document.createElement('canvas');
  c.width = w; c.height = h;
  draw(c.getContext('2d')!, w, h);
  const t = new THREE.CanvasTexture(c);
  t.colorSpace = THREE.SRGBColorSpace;
  const m = new THREE.MeshBasicMaterial({map: t});
  CARD_CACHE.set(key, m);
  return m;
}

const matPenaltyArch = () => cardMat('pen_arch', 640, 240, (g, w, h) => {
  g.fillStyle = '#141e2e'; g.fillRect(0, 0, w, h);
  g.strokeStyle = '#e6bc3a'; g.lineWidth = 10; g.strokeRect(10, 10, w - 20, h - 20);
  g.textAlign = 'center'; g.textBaseline = 'middle';
  g.fillStyle = '#dfd8ca'; g.font = '900 32px "Arial Black", sans-serif';
  g.fillText('APRIL 15 TAX CLOCK', w / 2, 54);
  g.fillStyle = '#d9483b'; g.font = '900 40px "Arial Black", sans-serif';
  g.textAlign = 'center'; g.textBaseline = 'middle';
  g.fillText('UNFILED 5%  VS  0.5%', w / 2, 150);
});

const matPostLogo = () => cardMat('post_logo', 512, 160, (g, w, h) => {
  g.fillStyle = '#1f3654'; g.fillRect(0, 0, w, h);
  g.strokeStyle = '#d4c8b4'; g.lineWidth = 8; g.strokeRect(8, 8, w - 16, h - 16);
  g.fillStyle = '#f2ead8'; g.font = '900 44px "Arial Black", sans-serif';
  g.textAlign = 'center'; g.textBaseline = 'middle';
  g.fillText('24H TAX DROP POST', w / 2, h / 2);
});

const matDualVaultBoard = (monthIdx: number) => cardMat(`vault_b_${monthIdx}`, 640, 380, (g, w, h) => {
  g.fillStyle = '#102133'; g.fillRect(0, 0, w, h);
  g.strokeStyle = '#3ec2e0'; g.lineWidth = 8; g.strokeRect(12, 12, w - 24, h - 24);
  g.textAlign = 'center'; g.textBaseline = 'middle';
  g.fillStyle = '#3ec2e0'; g.font = '900 32px "Arial Black", sans-serif';
  g.fillText('IRS CODE §6651 — TWO CLOCKS', w / 2, 54);
  const fPct = Math.min(25, (monthIdx + 1) * 5);
  const pPct = ((monthIdx + 1) * 0.5).toFixed(1);
  g.fillStyle = '#e0483a'; g.font = '900 46px "Arial Black", sans-serif';
  g.fillText(`NO RETURN: ${fPct}%`, w / 2, 152);
  g.fillStyle = '#e6bc3a'; g.font = '900 40px "Arial Black", sans-serif';
  g.fillText(`UNPAID ONLY: ${pPct}%`, w / 2, 238);
  g.fillStyle = '#d8d2c6'; g.font = '900 28px "Arial Black", sans-serif';
  g.fillText('10x PENALTY SPREAD', w / 2, 318);
});

const matEnvelope = () => cardMat('tax_env', 256, 160, (g, w, h) => {
  g.fillStyle = '#e8dfd0'; g.fillRect(0, 0, w, h);
  g.strokeStyle = '#241726'; g.lineWidth = 6; g.strokeRect(6, 6, w - 12, h - 12);
  g.fillStyle = '#b82d24'; g.font = '900 36px "Arial Black", sans-serif';
  g.textAlign = 'center'; g.textBaseline = 'middle';
  g.fillText('FORM 1040', w / 2, 56);
  g.fillStyle = '#241726'; g.font = '900 26px "Arial Black", sans-serif';
  g.fillText('DUE APR 15', w / 2, 112);
});

const brassMat = new THREE.MeshToonMaterial({color: '#b08423'});
const goldMat  = new THREE.MeshToonMaterial({color: '#e6bc3a'});
const redMat   = new THREE.MeshToonMaterial({color: '#c8422c'});
const blueMat  = new THREE.MeshToonMaterial({color: '#3ec2e0'});
const steelMat = new THREE.MeshToonMaterial({color: '#34404e'});
const lampGlow = new THREE.MeshBasicMaterial({color: '#ffe5a8'});
const wireBlue = new THREE.MeshBasicMaterial({color: '#3ec2e0', transparent: true, opacity: 0.34, depthWrite: false});

export const SetBefore: React.FC<Props> = ({f, st}) => {
  const t = f / 30;
  const monthStep = t < 20 ? 0 : t < 23 ? 1 : t < 26 ? 2 : t < 29 ? 3 : 4;
  const tiltScale = Math.min(0.42, Math.max(0, (t - 19.5) * 0.14));

  return (
    <group>
      <BespokeSet defs={ROOM_DEFS} floorColor="#555e6a" floorMat="asphalt" floorSize={[70, 60]} />
      <DriftingCloudShadows f={f} center={[2, 3]} spanX={32} count={4} />
      <LightShaft pos={[1.55, 3.0, 2.05]} w={1.4} len={3.4} opacity={0.22} />
      <FloatingDustMotes f={f} origin={[12.0, 1.4, -9.5]} spread={[5, 2.2, 4]} count={16} />

      {/* Outer skyline depth silhouettes (cleanly >26m back, never blocking cameras) */}
      {[[-10, 4.8], [0, 5.4], [10, 4.4], [20, 5.2]].map(([bx, bh], i) => (
        <TexturedArchitectureBlock
          key={i}
          pos={[bx, bh / 2, 26.5]}
          size={[8.2, bh, 3.8]}
          matKind={i % 2 === 0 ? 'brick' : 'concrete'}
          color={i % 2 === 0 ? '#5c403c' : '#4a5462'}
        />
      ))}

      {/* ===== Z1 MIDNIGHT POST OFFICE CURB + MODERN VEHICLES ===== */}
      <mesh position={[0.0, 3.95, -2.95]} material={matPostLogo()} castShadow>
        <boxGeometry args={[3.4, 0.85, 0.12]} />
      </mesh>
      <mesh position={[-0.25, 2.15, 0.9]} material={matPenaltyArch()} castShadow>
        <boxGeometry args={[2.5, 0.92, 0.10]} />
      </mesh>
      <mesh position={[1.55, 1.40, 2.05]} material={goldMat}>
        <boxGeometry args={[0.52, 0.08, 0.54]} />
      </mesh>
      {/* Animated glowing envelope dropping in */}
      <mesh position={[1.55, 1.48 + Math.abs(Math.sin(t * 2.1)) * 0.16, 2.38]} rotation={[-0.2, 0, 0.1]} material={matEnvelope()} castShadow>
        <boxGeometry args={[0.42, 0.26, 0.03]} />
      </mesh>
      <group position={[-2.4, 0, 1.4]}>
        <StreetClock hours={st.clock} />
      </group>
      {/* Upgraded Modern Coupe & Delivery Truck */}
      <ModernCar pos={[3.5, 0, 5.1]} ry={Math.PI * 0.92} color="#9e3430" variant="coupe" />
      <ModernCar pos={[-4.2, 0, 5.6]} ry={0.12} color="#345a7e" variant="suv" />
      <ModernDeliveryTruck
        pos={[-4.4, 0, 9.2]}
        ry={Math.PI}
        cabColor="#244b7a"
        cargoColor="#d8d2c6"
        brandText="US MAIL EXPRESS"
        brandAccent="#b82d24"
      />

      {/* ===== Z2 MARBLE COURT LEDGER ATRIUM ===== */}
      <MarbleColumn pos={[10.3, 0, -12.4]} h={4.6} />
      <MarbleColumn pos={[13.7, 0, -12.4]} h={4.6} />
      <MarbleColumn pos={[8.2, 0, -6.2]} h={4.6} />
      <MarbleColumn pos={[15.8, 0, -6.2]} h={4.6} />
      <group position={[12.0, 1.12, -10.8]}>
        <BalanceScale pos={[0, 0, 0]} sc={2.2} tilt={tiltScale} />
        <mesh position={[-0.72, 0.85 - tiltScale * 0.7, 0]} material={redMat} castShadow>
          <cylinderGeometry args={[0.26, 0.28, 0.65, 16]} />
        </mesh>
        <mesh position={[0.72, 0.95 + tiltScale * 0.7, 0]} material={goldMat} castShadow>
          <cylinderGeometry args={[0.16, 0.18, 0.14, 16]} />
        </mesh>
      </group>

      {/* ===== Z3 IRS DUAL-CLOCK X-RAY VAULT ===== */}
      <group position={[-12.0, 0, -12.0]}>
        <mesh position={[0, 2.25, -2.5]} material={matDualVaultBoard(monthStep)} castShadow>
          <boxGeometry args={[3.4, 1.95, 0.12]} />
        </mesh>
        {/* 5% compounding crimson tower vs 0.5% flat sliver */}
        <mesh position={[-1.0, 0.1 + (monthStep + 1) * 0.28, 0.4]} material={redMat} castShadow>
          <boxGeometry args={[0.75, 0.2 + (monthStep + 1) * 0.56, 0.75]} />
        </mesh>
        <mesh position={[1.0, 0.16, 0.4]} material={blueMat} castShadow>
          <boxGeometry args={[0.75, 0.24, 0.75]} />
        </mesh>
        <mesh position={[0, 1.2, 0.4]} material={wireBlue}>
          <boxGeometry args={[3.6, 2.4, 1.6]} />
        </mesh>
        <mesh position={[0, 0.04, 0.4]} material={steelMat}>
          <boxGeometry args={[4.0, 0.08, 2.0]} />
        </mesh>
      </group>
    </group>
  );
};

export const SetAfter: React.FC<Props> = ({f}) => {
  const t = f / 30;
  return (
    <group>
      <pointLight position={[1.55, 2.6, 2.4]} color="#ffd594" intensity={2.0} distance={9} decay={2} />
      {t >= 18.0 && t < 34.5 && (
        <pointLight position={[12.0, 3.2, -9.2]} color="#9ec8f0" intensity={2.2} distance={14} decay={2} />
      )}
      {t >= 32.0 && t < 50.0 && (
        <pointLight position={[-12.0, 2.8, -10.5]} color="#68d2f0" intensity={2.2} distance={13} decay={2} />
      )}
      <mesh position={[1.55, 2.8, 2.05]} material={lampGlow}>
        <sphereGeometry args={[0.09, 10, 8]} />
      </mesh>
      <mesh position={[12.0, 4.2, -10.8]} material={brassMat}>
        <cylinderGeometry args={[0.25, 0.35, 0.12, 12]} />
      </mesh>
    </group>
  );
};
