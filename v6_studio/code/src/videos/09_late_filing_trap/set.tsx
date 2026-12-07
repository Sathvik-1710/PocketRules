import React from 'react';
import * as THREE from 'three';
import type {Tod} from '../../engine/look/look';
import {BespokeSet} from '../../engine/core/setBuilder';
import {BalanceScale, BankerLamp, LightShaft, MarbleColumn} from '../../engine/props/ActionProps';
import {makeSignTexture} from '../../engine/props/signTexture';
import {StreetClock} from '../../engine/kits/downtown/town';
import {
  ModernCar, ModernDeliveryTruck, TexturedArchitectureBlock,
  DriftingCloudShadows, FloatingDustMotes,
  StorefrontFacade, BoltedSidewalkSign, HallInteriorBay,
} from '../../engine/kits/wonder';
import {ROOM_DEFS, TRUCK_POS, CAR_RED_POS, CAR_BLUE_POS} from './solids';
import type {Stage} from './stage';

export const AUDIO: {voice: string | null; bed: string | null} = {
  voice: '09_late_filing_trap/voice.wav',
  bed: '09_late_filing_trap/bed.wav',
};

export const useSetData = () => ({});

type Props = {d: any; f: number; st: Stage; cam: THREE.Vector3; vel: (THREE.Vector3 | null)[]; tod: Tod};

const matDualVaultBoard = (monthIdx: number) => {
  const fPct = Math.min(25, (monthIdx + 1) * 5);
  const pPct = ((monthIdx + 1) * 0.5).toFixed(1);
  return makeSignTexture({
    lines: [
      'IRS CODE §6651 — TWO CLOCKS',
      `UNFILED FORM: ${fPct}%`,
      `UNPAID ONLY: ${pPct}%`,
      '10X MONTHLY PENALTY RATE',
    ],
    bg: '#142436',
    border: '#349ab8',
    lineColors: ['#44b6d4', '#cc483c', '#c8a232', '#beb8aa'],
    width: 720,
    height: 320,
    padX: 0.12,
    padY: 0.14,
  });
};

const matEnvelope = () =>
  makeSignTexture({
    lines: ['FORM 1040', 'DUE APR 15'],
    bg: '#cfc6b4',
    border: '#241726',
    lineColors: ['#a82e24', '#241726'],
    width: 256,
    height: 160,
    padX: 0.12,
    padY: 0.14,
  });

const brassMat = new THREE.MeshToonMaterial({color: '#a87e22'});
const goldMat  = new THREE.MeshToonMaterial({color: '#c8a232'});
const redMat   = new THREE.MeshToonMaterial({color: '#b83c2a'});
const blueMat  = new THREE.MeshToonMaterial({color: '#349ab8'});
const steelMat = new THREE.MeshToonMaterial({color: '#2c3846'});
const mailBlue = new THREE.MeshToonMaterial({color: '#244b7a'});
const lampGlow = new THREE.MeshBasicMaterial({color: '#cbb384'});

export const SetBefore: React.FC<Props> = ({f, st}) => {
  const t = f / 30;
  const monthStep = t < 20 ? 0 : t < 23 ? 1 : t < 26 ? 2 : t < 29 ? 3 : 4;
  const tiltScale = Math.min(0.42, Math.max(0, (t - 19.8) * 0.14));
  const colH = 0.25 + (monthStep + 1) * 0.30;

  return (
    <group>
      <BespokeSet defs={ROOM_DEFS.filter((d) => d.id !== 'post_facade')} floorColor="#4e5662" floorMat="asphalt" floorSize={[70, 60]} />
      <DriftingCloudShadows f={f} center={[1, 2]} spanX={32} count={4} opacity={0.55} />
      <LightShaft pos={[3.35, 2.86, 2.1]} w={1.1} len={2.8} opacity={0.14} color="#cbb384" />
      <FloatingDustMotes f={f} origin={[12.0, 1.5, -9.8]} spread={[4.5, 2.0, 3.5]} count={10} color="#cbb384" />

      {[[-10, 4.8], [0, 5.4], [10, 4.4], [20, 5.2]].map(([bx, bh], i) => (
        <TexturedArchitectureBlock
          key={i}
          pos={[bx, bh / 2, 26.5]}
          size={[8.2, bh, 3.8]}
          matKind={i % 2 === 0 ? 'brick' : 'concrete'}
          color={i % 2 === 0 ? '#5c403c' : '#4a5462'}
        />
      ))}

      {/* Z1 Post Office Exterior */}
      <StorefrontFacade pos={[0.0, 0.0, -3.2]} w={9.8} h={5.2} trimColor="#beb6a4" lintelText="24H POST OFFICE" />
      <BoltedSidewalkSign
        pos={[-1.95, 0, 2.25]}
        title="APRIL 15 TAX CLOCK"
        subtitle="UNFILED 5% VS 0.5%"
        bg="#cfc6b4"
        subCol="#a82e24"
      />
      <group position={[1.55, 0, 2.05]}>
        <mesh position={[0, 0.68, 0]} material={mailBlue} castShadow><boxGeometry args={[0.64, 1.36, 0.64]} /></mesh>
        <mesh position={[0, 1.40, 0]} material={goldMat}><boxGeometry args={[0.68, 0.08, 0.68]} /></mesh>
        <mesh position={[0, 1.50 + Math.abs(Math.sin(t * 2.1)) * 0.14, 0.30]} rotation={[-0.18, 0, 0.08]} material={matEnvelope()} castShadow>
          <boxGeometry args={[0.42, 0.26, 0.03]} />
        </mesh>
      </group>
      <group position={[-2.8, 0, 0.8]}>
        <StreetClock hours={st.clock} />
      </group>
      <ModernCar pos={CAR_RED_POS} ry={Math.PI * 0.92} color="#963430" variant="coupe" />
      <ModernCar pos={CAR_BLUE_POS} ry={0.12} color="#345a7e" variant="suv" />
      <ModernDeliveryTruck
        pos={TRUCK_POS}
        ry={0}
        cabColor="#244b7a"
        cargoColor="#c8c2b6"
        brandText="MAIL EXPRESS"
        brandAccent="#a82e24"
      />

      {/* Z2 Courthouse Ledger Atrium */}
      <HallInteriorBay pos={[12.0, 0, -14.2]} w={10.8} h={5.4} />
      <MarbleColumn pos={[10.3, 0, -12.4]} h={4.6} color="#bfb6a4" trim="#a87e22" />
      <MarbleColumn pos={[13.7, 0, -12.4]} h={4.6} color="#bfb6a4" trim="#a87e22" />
      <MarbleColumn pos={[8.2, 0, -6.2]} h={4.6} color="#bfb6a4" trim="#a87e22" />
      <MarbleColumn pos={[15.8, 0, -6.2]} h={4.6} color="#bfb6a4" trim="#a87e22" />
      <BankerLamp pos={[10.95, 1.12, -10.8]} sc={1.2} />
      <group position={[12.0, 1.12, -10.8]}>
        <BalanceScale pos={[0, 0, 0]} sc={2.2} tilt={tiltScale} />
        <mesh position={[-0.72, 0.85 - tiltScale * 0.7, 0]} material={redMat} castShadow>
          <cylinderGeometry args={[0.26, 0.28, 0.65, 16]} />
        </mesh>
        <mesh position={[0.72, 0.95 + tiltScale * 0.7, 0]} material={goldMat} castShadow>
          <cylinderGeometry args={[0.16, 0.18, 0.14, 16]} />
        </mesh>
      </group>

      {/* Z3 IRS Dual-Clock Data Stage */}
      <HallInteriorBay pos={[-12.0, 0, -15.2]} w={10.8} h={5.4} upperColor="#142336" woodColor="#243140" />
      <group position={[-12.0, 0, 0]}>
        <mesh position={[0, 2.75, -13.2]} material={brassMat} castShadow>
          <boxGeometry args={[3.72, 1.72, 0.10]} />
        </mesh>
        <mesh position={[0, 2.75, -13.14]} material={matDualVaultBoard(monthStep)}>
          <planeGeometry args={[3.56, 1.56]} />
        </mesh>
        <mesh position={[0, 0.12, -11.4]} material={steelMat} receiveShadow>
          <boxGeometry args={[4.4, 0.24, 1.8]} />
        </mesh>
        <mesh position={[-1.2, 0.24 + colH / 2, -11.4]} material={redMat} castShadow>
          <boxGeometry args={[0.85, colH, 0.85]} />
        </mesh>
        <mesh position={[1.2, 0.36, -11.4]} material={blueMat} castShadow>
          <boxGeometry args={[0.85, 0.24, 0.85]} />
        </mesh>
      </group>
    </group>
  );
};

export const SetAfter: React.FC<Props> = () => (
  <group>
    {/* Grounded iron streetlamp post right of curb (replaces floating mid-air sphere) */}
    <group position={[3.35, 0, 2.1]}>
      <mesh position={[0, 0.14, 0]} material={steelMat} castShadow><cylinderGeometry args={[0.14, 0.18, 0.28, 12]} /></mesh>
      <mesh position={[0, 1.55, 0]} material={steelMat} castShadow><cylinderGeometry args={[0.045, 0.06, 2.75, 10]} /></mesh>
      <mesh position={[0, 2.95, 0]} material={brassMat}><cylinderGeometry args={[0.16, 0.12, 0.10, 12]} /></mesh>
      <mesh position={[0, 2.86, 0]} material={lampGlow}><sphereGeometry args={[0.11, 10, 8]} /></mesh>
    </group>
    <mesh position={[12.0, 4.2, -10.8]} material={brassMat}>
      <cylinderGeometry args={[0.25, 0.35, 0.12, 12]} />
    </mesh>
  </group>
);
