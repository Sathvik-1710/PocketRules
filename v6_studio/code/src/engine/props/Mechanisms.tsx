import React, {useMemo} from 'react';
import * as THREE from 'three';
import {clampMatteColor, makeSignTexture} from './signTexture';

type BaseP = {pos?: [number, number, number]; ry?: number; sc?: number};

function useMatteToon(color: string, maxL = 0.78) {
  const safe = useMemo(() => clampMatteColor(color, maxL), [color, maxL]);
  return useMemo(() => new THREE.MeshToonMaterial({color: safe}), [safe]);
}

/**
 * 1. Animated tilting balance scale with makeSignTexture side labels (e.g. "5%" vs "0.5%").
 */
export const LabelledBalanceScale: React.FC<
  BaseP & {
    tilt?: number;
    leftTag?: string;
    rightTag?: string;
    leftColor?: string;
    rightColor?: string;
  }
> = ({
  pos = [0, 0, 0],
  ry = 0,
  sc = 1,
  tilt = 0.25,
  leftTag = '5%',
  rightTag = '0.5%',
  leftColor = '#b84234',
  rightColor = '#2e7d5b',
}) => {
  const brass = useMatteToon('#a88438');
  const base = useMatteToon('#3c3028');
  const panL = useMatteToon(leftColor);
  const panR = useMatteToon(rightColor);
  const clampedTilt = Math.max(-0.55, Math.min(0.55, tilt));
  const dropY = Math.sin(clampedTilt) * 0.62;

  const leftMat = useMemo(
    () =>
      makeSignTexture({
        lines: [leftTag],
        bg: '#cfc4ae',
        border: '#2c241e',
        textColor: leftColor,
        width: 256,
        height: 128,
      }),
    [leftTag, leftColor],
  );
  const rightMat = useMemo(
    () =>
      makeSignTexture({
        lines: [rightTag],
        bg: '#cfc4ae',
        border: '#2c241e',
        textColor: rightColor,
        width: 256,
        height: 128,
      }),
    [rightTag, rightColor],
  );

  return (
    <group position={pos} rotation={[0, ry, 0]} scale={sc}>
      <mesh position={[0, 0.06, 0]} material={base} castShadow>
        <boxGeometry args={[0.9, 0.12, 0.45]} />
      </mesh>
      <mesh position={[0, 0.58, 0]} material={brass} castShadow>
        <cylinderGeometry args={[0.045, 0.06, 1.0, 12]} />
      </mesh>
      <group position={[0, 1.06, 0]} rotation={[0, 0, -clampedTilt]}>
        <mesh material={brass} castShadow>
          <boxGeometry args={[1.36, 0.055, 0.055]} />
        </mesh>
      </group>
      <group position={[-0.62, 0.64 - dropY, 0]}>
        <mesh position={[0, 0.2, 0]} material={brass}>
          <cylinderGeometry args={[0.015, 0.015, 0.4, 8]} />
        </mesh>
        <mesh material={panL} castShadow>
          <cylinderGeometry args={[0.24, 0.2, 0.06, 16]} />
        </mesh>
        <mesh position={[0, 0.14, 0.14]} material={leftMat}>
          <planeGeometry args={[0.38, 0.18]} />
        </mesh>
      </group>
      <group position={[0.62, 0.64 + dropY, 0]}>
        <mesh position={[0, 0.2, 0]} material={brass}>
          <cylinderGeometry args={[0.015, 0.015, 0.4, 8]} />
        </mesh>
        <mesh material={panR} castShadow>
          <cylinderGeometry args={[0.24, 0.2, 0.06, 16]} />
        </mesh>
        <mesh position={[0, 0.14, 0.14]} material={rightMat}>
          <planeGeometry args={[0.38, 0.18]} />
        </mesh>
      </group>
    </group>
  );
};

/**
 * 2. Animated sweeping penalty clock dial with expanding crimson urgency wedge.
 */
export const ClockPenaltyDial: React.FC<
  BaseP & {progress?: number; urgencyLabel?: string}
> = ({pos = [0, 1.4, 0], ry = 0, sc = 1, progress = 0.5, urgencyLabel = 'PENALTY'}) => {
  const rim = useMatteToon('#2d3340');
  const face = useMatteToon('#cfc6b4');
  const wedge = useMatteToon('#b8382c');
  const hand = useMatteToon('#1e1c1a');
  const p = Math.max(0.02, Math.min(1, progress));
  const sweep = p * Math.PI * 2;
  const labelMat = useMemo(
    () =>
      makeSignTexture({
        lines: [urgencyLabel],
        bg: '#cfc6b4',
        border: '#b8382c',
        textColor: '#9c281e',
        width: 256,
        height: 96,
      }),
    [urgencyLabel],
  );

  return (
    <group position={pos} rotation={[0, ry, 0]} scale={sc}>
      <mesh rotation={[Math.PI / 2, 0, 0]} material={rim} castShadow>
        <cylinderGeometry args={[0.64, 0.64, 0.08, 28]} />
      </mesh>
      <mesh position={[0, 0, 0.045]} material={face}>
        <circleGeometry args={[0.56, 28]} />
      </mesh>
      <mesh position={[0, 0, 0.048]} rotation={[0, 0, Math.PI / 2 - sweep]}>
        <circleGeometry args={[0.5, 24, 0, sweep]} />
        <primitive object={wedge} attach="material" />
      </mesh>
      <group position={[0, 0, 0.056]} rotation={[0, 0, -sweep]}>
        <mesh position={[0, 0.21, 0]} material={hand}>
          <boxGeometry args={[0.045, 0.44, 0.02]} />
        </mesh>
      </group>
      <mesh position={[0, -0.78, 0.03]} material={labelMat}>
        <planeGeometry args={[0.88, 0.28]} />
      </mesh>
    </group>
  );
};

/**
 * 3. Animated cash/bill stack height drop or grow with crisp value badge.
 */
export const ShrinkingCashStack: React.FC<
  BaseP & {progress?: number; fromHeight?: number; toHeight?: number; valueLabel?: string}
> = ({pos = [0, 0, 0], ry = 0, sc = 1, progress = 0.5, fromHeight = 1.2, toHeight = 0.16, valueLabel = '$1,000'}) => {
  const billGreen = useMatteToon('#487c4e');
  const strap = useMatteToon('#c2a44c');
  const t = Math.max(0, Math.min(1, progress));
  const h = Math.max(0.08, fromHeight + (toHeight - fromHeight) * t);
  const badgeMat = useMemo(
    () =>
      makeSignTexture({
        lines: [valueLabel],
        bg: '#cfc6b4',
        border: '#2c241e',
        textColor: '#2c5c34',
        width: 256,
        height: 112,
      }),
    [valueLabel],
  );

  return (
    <group position={pos} rotation={[0, ry, 0]} scale={sc}>
      <mesh position={[0, h / 2, 0]} material={billGreen} castShadow>
        <boxGeometry args={[0.62, h, 0.34]} />
      </mesh>
      <mesh position={[0, h / 2, 0]} material={strap}>
        <boxGeometry args={[0.16, h + 0.015, 0.355]} />
      </mesh>
      <mesh position={[0, h + 0.22, 0.05]} material={badgeMat}>
        <planeGeometry args={[0.56, 0.24]} />
      </mesh>
    </group>
  );
};

/**
 * 4. Interlocking rotating toon gears for rule/system loophole cutaways.
 */
export const VaultGearMechanism: React.FC<
  BaseP & {phase?: number; primaryColor?: string; secondaryColor?: string}
> = ({pos = [0, 1.2, 0], ry = 0, sc = 1, phase = 0, primaryColor = '#8c7238', secondaryColor = '#466282'}) => {
  const m1 = useMatteToon(primaryColor);
  const m2 = useMatteToon(secondaryColor);
  const teeth = 8;

  const renderGear = (radius: number, mat: THREE.MeshToonMaterial, rotZ: number) => (
    <group rotation={[0, 0, rotZ]}>
      <mesh rotation={[Math.PI / 2, 0, 0]} material={mat} castShadow>
        <cylinderGeometry args={[radius, radius, 0.1, 20]} />
      </mesh>
      {Array.from({length: teeth}, (_, idx) => {
        const a = (idx / teeth) * Math.PI * 2;
        return (
          <mesh
            key={idx}
            position={[Math.cos(a) * (radius + 0.06), Math.sin(a) * (radius + 0.06), 0]}
            rotation={[0, 0, a]}
            material={mat}
            castShadow
          >
            <boxGeometry args={[0.14, 0.09, 0.1]} />
          </mesh>
        );
      })}
    </group>
  );

  return (
    <group position={pos} rotation={[0, ry, 0]} scale={sc}>
      <group position={[-0.38, 0, 0]}>{renderGear(0.36, m1, phase)}</group>
      <group position={[0.38, 0.14, 0]}>{renderGear(0.28, m2, -phase * 1.28 + Math.PI / 8)}</group>
    </group>
  );
};

/**
 * 5. Top-down / tilted open wallet X-ray revealing ID/key/receipt card layers.
 */
export const SplitWalletXRay: React.FC<
  BaseP & {spread?: number; cardLabel?: string}
> = ({pos = [0, 1.0, 0], ry = 0, sc = 1, spread = 0.6, cardLabel = 'PAID FEE'}) => {
  const leather = useMatteToon('#4b3224');
  const lining = useMatteToon('#6b4d3b');
  const receipt = useMatteToon('#c9bfab');
  const accent = useMatteToon('#b64234');
  const s = Math.max(0, Math.min(1, spread));
  const fold = 0.25 + s * 0.7;
  const cardMat = useMemo(
    () =>
      makeSignTexture({
        lines: [cardLabel],
        bg: '#cfc6b4',
        border: '#2d3b52',
        textColor: '#233146',
        width: 256,
        height: 128,
      }),
    [cardLabel],
  );

  return (
    <group position={pos} rotation={[0.45, ry, 0]} scale={sc}>
      <group position={[-0.24, 0, 0]} rotation={[0, fold * 0.35, 0]}>
        <mesh position={[-0.22, 0, 0]} material={leather} castShadow>
          <boxGeometry args={[0.46, 0.56, 0.04]} />
        </mesh>
        <mesh position={[-0.22, 0.06 + s * 0.18, 0.04]} material={cardMat}>
          <planeGeometry args={[0.36, 0.18]} />
        </mesh>
      </group>
      <group position={[0.24, 0, 0]} rotation={[0, -fold * 0.35, 0]}>
        <mesh position={[0.22, 0, 0]} material={lining} castShadow>
          <boxGeometry args={[0.46, 0.56, 0.04]} />
        </mesh>
        <mesh position={[0.22, 0.1 + s * 0.24, 0.04]} material={receipt}>
          <boxGeometry args={[0.32, 0.28, 0.015]} />
        </mesh>
        <mesh position={[0.22, -0.04, 0.05]} material={accent}>
          <boxGeometry args={[0.28, 0.08, 0.012]} />
        </mesh>
      </group>
    </group>
  );
};
