import React from 'react';
import * as THREE from 'three';
import type {Tod} from '../../engine/look/look';
import {BespokeSet} from '../../engine/core/setBuilder';
import {BankerLamp, CoinStack, LightShaft, MarbleColumn, MoneyBag} from '../../engine/props/ActionProps';
import {
  LabelledBalanceScale,
  ShrinkingCashStack,
  VaultGearMechanism,
  SplitWalletXRay,
} from '../../engine/props/Mechanisms';
import {makeSignTexture} from '../../engine/props/signTexture';
import {StreetClock} from '../../engine/kits/downtown/town';
import {
  ModernCar,
  TexturedArchitectureBlock,
  DriftingCloudShadows,
  FloatingDustMotes,
  StorefrontFacade,
  BoltedSidewalkSign,
  HallInteriorBay,
} from '../../engine/kits/wonder';
import {ROOM_DEFS, CAR_COUPE_POS, CAR_BG_POS} from './solids';
import type {Stage} from './stage';

export const AUDIO: {voice: string | null; bed: string | null} = {
  voice: '10_assets_liabilities/voice.wav',
  bed: '10_assets_liabilities/bed.wav',
};

export const useSetData = () => ({});

type Props = {d: any; f: number; st: Stage; cam: THREE.Vector3; vel: (THREE.Vector3 | null)[]; tod: Tod};

const matVaultBoard = () =>
  makeSignTexture({
    lines: [
      'CASH FLOW RULE',
      'ASSET: PUTS CASH IN (+$)',
      'LIABILITY: DRAINS CASH (-$)',
      'LOOK AT FLOW, NOT PRICE',
    ],
    bg: '#142436',
    border: '#349ab8',
    lineColors: ['#44b6d4', '#3ca870', '#cc483c', '#beb8aa'],
    width: 720,
    height: 320,
    padX: 0.12,
    padY: 0.14,
  });

const frameMat = new THREE.MeshToonMaterial({color: '#2c3846'});

export const SetBefore: React.FC<Props> = ({f, st}) => {
  const t = f / 30;
  // Smooth animation: tilts left toward DEBT (-$) during [flip], then flips right toward ASSET (+$) during [reveal]
  const scaleTilt = t < 4.86 ? Math.min(0.42, Math.max(-0.42, -0.15 - (t - 2.0) * 0.12)) : Math.min(0.38, -0.35 + (t - 4.86) * 0.34);
  const cashDrop = t < 2.0 ? 0.05 : Math.min(1.0, Math.max(0.05, (t - 2.0) / 2.6));
  const walletSpread = t < 2.0 ? 0.1 : Math.min(1.0, Math.max(0.1, (t - 2.0) / 2.2));

  return (
    <group>
      <BespokeSet defs={ROOM_DEFS.filter((d) => d.id !== 'facade_auto')} floorColor="#687280" floorMat="asphalt" floorSize={[70, 60]} />
      <DriftingCloudShadows f={f} center={[0, 2]} spanX={30} count={4} opacity={0.45} />
      <FloatingDustMotes f={f} origin={[-12.0, 1.6, -10.5]} spread={[4.5, 2.0, 3.5]} count={10} color="#cbb384" />

      {/* Neighboring skyline blocks across street for depth */}
      {[[-10, 4.8], [0, 5.2], [10, 4.5], [18, 5.0]].map(([bx, bh], i) => (
        <TexturedArchitectureBlock
          key={i}
          pos={[bx, bh / 2, 24.5]}
          size={[8.0, bh, 3.6]}
          matKind={i % 2 === 0 ? 'brick' : 'concrete'}
          color={i % 2 === 0 ? '#5c403c' : '#4a5462'}
        />
      ))}

      {/* Zone 1: Auto Finance Curb */}
      <StorefrontFacade pos={[0.0, 0.0, -3.2]} w={9.8} h={5.2} trimColor="#beb6a4" lintelText="CASHFLOW AUTO" />
      <BoltedSidewalkSign
        pos={[-2.15, 0, 2.1]}
        title="ASSETS VS DEBT"
        subtitle="INFLOW VS OUTFLOW"
        bg="#cfc6b4"
        subCol="#a82e24"
      />
      <group position={[-3.3, 0, 0.8]}>
        <StreetClock hours={st.clock} />
      </group>
      <CoinStack pos={[0.45, 0, 2.2]} count={8} visible={8} />
      <CoinStack pos={[0.85, 0, 2.1]} count={5} visible={5} />
      <CoinStack pos={[-10.4, 0.9, -10.9]} count={7} visible={7} />
      <CoinStack pos={[-13.5, 0.9, -10.95]} count={4} visible={4} />
      <MoneyBag pos={[-1.45, 0, 1.4]} />
      <LightShaft pos={[0.2, 3.0, 2.2]} w={1.1} len={2.6} opacity={0.14} color="#cbb384" />
      <ModernCar pos={CAR_COUPE_POS} ry={-0.32} color="#a83c36" variant="coupe" />
      <ModernCar pos={CAR_BG_POS} ry={0.08} color="#345a7e" variant="sedan" />

      {/* Zone 2: X-Ray Cash Flow Vault */}
      <HallInteriorBay pos={[-12.0, 0, -14.2]} w={10.8} h={5.4} />
      <MarbleColumn pos={[-14.2, 0, -12.4]} h={4.6} color="#bfb6a4" trim="#a87e22" />
      <MarbleColumn pos={[-9.8, 0, -12.4]} h={4.6} color="#bfb6a4" trim="#a87e22" />
      <BankerLamp pos={[-13.5, 0.9, -11.4]} />
      <BankerLamp pos={[-10.35, 0.9, -11.4]} />
      <CoinStack pos={[-13.15, 0.9, -10.9]} count={6} visible={6} />
      <MoneyBag pos={[-10.4, 0.9, -11.05]} />

      {/* Phase 5 X-Ray Animated Cutaway Mechanisms */}
      <LabelledBalanceScale
        pos={[-12.75, 0.9, -11.4]}
        sc={0.92}
        tilt={scaleTilt}
        leftTag="ASSET +$"
        rightTag="DEBT -$"
        leftColor="#2e7d5b"
        rightColor="#b84234"
      />
      <ShrinkingCashStack
        pos={[-10.85, 0.9, -11.35]}
        sc={0.9}
        progress={cashDrop}
        fromHeight={1.15}
        toHeight={0.14}
        valueLabel="-$850/MO"
      />
      <SplitWalletXRay pos={[-11.85, 1.04, -10.5]} sc={0.72} spread={walletSpread} cardLabel="LOAN BILL" />
      <VaultGearMechanism pos={[-14.55, 1.7, -12.8]} sc={0.72} phase={t * 1.6} />

      {/* Tagged X-Ray Rule Board */}
      <group position={[-12.0, 2.65, -13.14]}>
        <mesh material={frameMat}><boxGeometry args={[3.72, 1.72, 0.08]} /></mesh>
        <mesh position={[0, 0, 0.05]} material={matVaultBoard()}><planeGeometry args={[3.56, 1.56]} /></mesh>
      </group>
    </group>
  );
};

export const SetAfter: React.FC<Props> = () => null;
