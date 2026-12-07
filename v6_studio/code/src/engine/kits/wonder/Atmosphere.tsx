import React, {useMemo} from 'react';
import * as THREE from 'three';

function makeCloudShadowTex(): THREE.CanvasTexture | null {
  if (typeof document === 'undefined') return null;
  const c = document.createElement('canvas');
  c.width = 256; c.height = 256;
  const g = c.getContext('2d');
  if (!g) return null;
  g.clearRect(0, 0, 256, 256);
  const grad = g.createRadialGradient(128, 128, 12, 128, 128, 102);
  grad.addColorStop(0, 'rgba(18, 22, 36, 0.22)');
  grad.addColorStop(0.55, 'rgba(18, 22, 36, 0.12)');
  grad.addColorStop(1, 'rgba(18, 22, 36, 0.0)');
  g.fillStyle = grad;
  g.fillRect(0, 0, 256, 256);
  const tex = new THREE.CanvasTexture(c);
  tex.colorSpace = THREE.SRGBColorSpace;
  return tex;
}

/**
 * Drifting soft cloud-shadow patches across ground zones (adds Rick-Clips living world motion).
 */
export const DriftingCloudShadows: React.FC<{
  f: number;
  center?: [number, number];
  spanX?: number;
  speed?: number;
  count?: number;
  opacity?: number;
}> = ({f, center = [0, 0], spanX = 28, speed = 0.045, count = 4, opacity = 0.85}) => {
  const mat = useMemo(() => {
    const tex = makeCloudShadowTex();
    return new THREE.MeshBasicMaterial({
      map: tex ?? undefined,
      color: '#1b2130',
      transparent: true,
      opacity: tex ? opacity : 0.10 * opacity,
      depthWrite: false,
    });
  }, [opacity]);

  return (
    <group>
      {Array.from({length: count}, (_, i) => {
        const half = spanX * 0.5;
        const x = center[0] + (((f * speed + i * (spanX / count)) % spanX) - half);
        const z = center[1] + ((i % 2 === 0 ? -1 : 1) * (1.5 + i * 2.2));
        const sx = 6.5 + (i % 3) * 2.2;
        const sz = 4.2 + (i % 2) * 1.6;
        return (
          <mesh key={i} position={[x, 0.025 + i * 0.001, z]} rotation={[-Math.PI / 2, 0, 0.25]} material={mat}>
            <planeGeometry args={[sx, sz]} />
          </mesh>
        );
      })}
    </group>
  );
};

function makeMoteTex(): THREE.CanvasTexture | null {
  if (typeof document === 'undefined') return null;
  const c = document.createElement('canvas');
  c.width = 64; c.height = 64;
  const g = c.getContext('2d')!;
  g.clearRect(0, 0, 64, 64);
  const grad = g.createRadialGradient(32, 32, 2, 32, 32, 25);
  grad.addColorStop(0, 'rgba(255, 240, 198, 0.75)');
  grad.addColorStop(0.5, 'rgba(255, 232, 180, 0.25)');
  grad.addColorStop(1, 'rgba(255, 232, 180, 0)');
  g.fillStyle = grad;
  g.fillRect(0, 0, 64, 64);
  const t = new THREE.CanvasTexture(c);
  t.colorSpace = THREE.SRGBColorSpace;
  return t;
}

/**
 * Subtle warm floating dust motes inside sunlight or practical spotlight beams.
 */
export const FloatingDustMotes: React.FC<{
  f: number;
  origin: [number, number, number];
  spread?: [number, number, number];
  count?: number;
  color?: string;
}> = ({f, origin, spread = [4, 2.5, 4], count = 12, color = '#ffe8b8'}) => {
  const mat = useMemo(() => {
    const tex = makeMoteTex();
    return new THREE.MeshBasicMaterial({
      map: tex ?? undefined,
      color,
      transparent: true,
      opacity: tex ? 0.35 : 0.18,
      depthWrite: false,
      blending: THREE.AdditiveBlending,
    });
  }, [color]);
  return (
    <group position={origin}>
      {Array.from({length: count}, (_, i) => {
        const rx = ((i * 73) % 100) / 100 - 0.5;
        const ry = ((i * 41) % 100) / 100;
        const rz = ((i * 59) % 100) / 100 - 0.5;
        const dx = Math.sin(f * 0.03 + i * 1.1) * 0.16;
        const dy = Math.cos(f * 0.025 + i * 0.7) * 0.12;
        return (
          <mesh key={i} position={[rx * spread[0] + dx, ry * spread[1] + dy, rz * spread[2]]} material={mat}>
            <planeGeometry args={[0.075, 0.075]} />
          </mesh>
        );
      })}
    </group>
  );
};
