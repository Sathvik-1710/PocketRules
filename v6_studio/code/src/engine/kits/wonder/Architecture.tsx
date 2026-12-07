import React, {useMemo} from 'react';
import * as THREE from 'three';
import {getMaterial, type MatKind} from '../../look/materials';
import {clampMatteColor, makeSignTexture} from '../../props/signTexture';

function makeParchmentSign(
  title: string,
  subtitle?: string,
  opts: {bg?: string; border?: string; titleCol?: string; subCol?: string; w?: number; h?: number} = {}
): THREE.MeshBasicMaterial {
  const bg = opts.bg ?? '#eee4cf';
  const border = opts.border ?? '#2b241d';
  if (typeof document === 'undefined') return new THREE.MeshBasicMaterial({color: bg});
  const W = opts.w ?? 640, H = opts.h ?? 220;
  const c = document.createElement('canvas');
  c.width = W; c.height = H;
  const g = c.getContext('2d')!;
  g.fillStyle = bg;
  g.fillRect(0, 0, W, H);
  g.strokeStyle = border;
  g.lineWidth = Math.max(8, Math.round(W * 0.02));
  g.strokeRect(10, 10, W - 20, H - 20);
  g.strokeStyle = '#b08423';
  g.lineWidth = 4;
  g.strokeRect(22, 22, W - 44, H - 44);
  g.textAlign = 'center';
  g.textBaseline = 'middle';

  const fitText = (txt: string, maxPx: number, y: number, col: string) => {
    let px = maxPx;
    g.font = `900 ${px}px "Arial Black", Impact, sans-serif`;
    while (g.measureText(txt).width > W * 0.84 && px > 18) {
      px -= 2;
      g.font = `900 ${px}px "Arial Black", Impact, sans-serif`;
    }
    g.fillStyle = col;
    g.fillText(txt, W / 2, y);
  };

  if (subtitle) {
    fitText(title, Math.round(H * 0.24), H * 0.34, opts.titleCol ?? '#241726');
    fitText(subtitle, Math.round(H * 0.27), H * 0.69, opts.subCol ?? '#b82d24');
  } else {
    fitText(title, Math.round(H * 0.36), H * 0.52, opts.titleCol ?? '#241726');
  }

  const tex = new THREE.CanvasTexture(c);
  tex.colorSpace = THREE.SRGBColorSpace;
  return new THREE.MeshBasicMaterial({map: tex});
}

/**
 * Multi-part grounded architectural facade (plinth, cornice, recessed doors, upper mullion windows, canopy marquee).
 * Replaces flat 1-box walls and floating UI banners.
 */
export const StorefrontFacade: React.FC<{
  pos: [number, number, number];
  w?: number;
  h?: number;
  wallColor?: string;
  trimColor?: string;
  matKind?: MatKind;
  lintelText: string;
}> = ({pos, w = 9.6, h = 5.2, wallColor = '#7d4436', trimColor = '#dcd3c2', matKind = 'brick', lintelText}) => {
  const wallM = useMemo(
    () => getMaterial(matKind, wallColor, [Math.max(4, Math.round(w * 0.9)), Math.max(2, Math.round(h * 0.75))]),
    [matKind, wallColor, w, h]
  );
  const stoneM = useMemo(() => getMaterial('stone', trimColor, [2, 2]), [trimColor]);
  const darkM = useMemo(() => new THREE.MeshToonMaterial({color: '#262b34'}), []);
  const brassM = useMemo(() => new THREE.MeshToonMaterial({color: '#b08423'}), []);
  const glassM = useMemo(() => new THREE.MeshToonMaterial({color: '#2b3d4f', transparent: true, opacity: 0.58}), []);
  const warmInside = useMemo(() => new THREE.MeshBasicMaterial({color: '#cbb384'}), []);
  const lintelMat = useMemo(
    () => makeSignTexture({
      lines: [lintelText],
      bg: '#202a38',
      border: '#b88c2e',
      textColor: '#cfc6b4',
      width: 640,
      height: 180,
      padX: 0.12,
      padY: 0.16,
    }),
    [lintelText]
  );
  const warmHex = clampMatteColor('#d6bd8e', 0.78);
  const warmMat = useMemo(() => new THREE.MeshBasicMaterial({color: warmHex}), [warmHex]);
  void warmMat;

  return (
    <group position={pos}>
      {/* Main Masonry Wall */}
      <mesh position={[0, h / 2, -0.4]} material={wallM} castShadow receiveShadow>
        <boxGeometry args={[w, h, 0.8]} />
      </mesh>
      {/* Stone Plinth Base & Roof Cornice */}
      <mesh position={[0, 0.30, -0.35]} material={stoneM} castShadow receiveShadow>
        <boxGeometry args={[w + 0.16, 0.60, 0.92]} />
      </mesh>
      <mesh position={[0, h - 0.16, -0.25]} material={stoneM} castShadow>
        <boxGeometry args={[w + 0.32, 0.36, 1.15]} />
      </mesh>
      {/* Vertical Stone Corner Pilasters */}
      {[-w / 2 + 0.35, -2.15, 2.15, w / 2 - 0.35].map((px, i) => (
        <mesh key={i} position={[px, h / 2, 0.04]} material={stoneM} castShadow>
          <boxGeometry args={[0.42, h - 0.5, 0.18]} />
        </mesh>
      ))}
      {/* Warm Lit Recessed Vestibule + Double Glass Doors */}
      <mesh position={[0, 1.35, 0.01]} material={warmInside}>
        <planeGeometry args={[2.1, 2.35]} />
      </mesh>
      <mesh position={[0, 1.35, 0.05]} material={glassM}>
        <boxGeometry args={[2.15, 2.38, 0.06]} />
      </mesh>
      <mesh position={[0, 1.35, 0.09]} material={darkM}>
        <boxGeometry args={[0.07, 2.38, 0.08]} />
      </mesh>
      {[-0.14, 0.14].map((hx, i) => (
        <mesh key={i} position={[hx, 1.15, 0.14]} material={brassM}>
          <boxGeometry args={[0.05, 0.38, 0.05]} />
        </mesh>
      ))}
      {/* Projecting Portico Canopy + Physically Mounted Entrance Marquee */}
      <mesh position={[0, 2.68, 0.52]} material={darkM} castShadow>
        <boxGeometry args={[3.4, 0.22, 1.05]} />
      </mesh>
      <mesh position={[0, 2.98, 0.92]} material={lintelMat} castShadow>
        <boxGeometry args={[3.2, 0.66, 0.10]} />
      </mesh>
      {/* Framed Side Windows (Ground + Upper Story) */}
      {[-3.35, 3.35].map((wx) =>
        [1.55, 3.72].map((wy) => (
          <group key={`${wx}_${wy}`} position={[wx, wy, 0.05]}>
            <mesh material={stoneM} castShadow><boxGeometry args={[1.36, 1.16, 0.10]} /></mesh>
            <mesh position={[0, 0, 0.03]} material={wy > 2 ? warmInside : glassM}><planeGeometry args={[1.12, 0.92]} /></mesh>
            <mesh position={[0, 0, 0.06]} material={darkM}><boxGeometry args={[0.05, 0.94, 0.04]} /></mesh>
            <mesh position={[0, 0, 0.06]} material={darkM}><boxGeometry args={[1.14, 0.05, 0.04]} /></mesh>
          </group>
        ))
      )}
    </group>
  );
};

/**
 * Physical bolted sidewalk kiosk / placard stand with weighted footings (zero floating boxes).
 */
export const BoltedSidewalkSign: React.FC<{
  pos: [number, number, number];
  ry?: number;
  title: string;
  subtitle?: string;
  bg?: string;
  subCol?: string;
}> = ({pos, ry = 0, title, subtitle, bg = '#eee4cf', subCol = '#b82d24'}) => {
  const ironM = useMemo(() => new THREE.MeshToonMaterial({color: '#283038'}), []);
  const brassM = useMemo(() => new THREE.MeshToonMaterial({color: '#b08423'}), []);
  const faceM = useMemo(
    () => makeSignTexture({
      lines: subtitle ? [title, subtitle] : [title],
      bg: clampMatteColor(bg, 0.76),
      border: '#283038',
      textColor: '#1f242c',
      lineColors: subtitle ? ['#1f242c', clampMatteColor(subCol, 0.78)] : ['#1f242c'],
      width: 640,
      height: 240,
      padX: 0.12,
      padY: 0.14,
    }),
    [title, subtitle, bg, subCol]
  );

  return (
    <group position={pos} rotation={[0, ry, 0]}>
      {[-0.86, 0.86].map((lx, i) => (
        <group key={i} position={[lx, 0, 0]}>
          <mesh position={[0, 0.06, 0]} material={ironM} castShadow><cylinderGeometry args={[0.14, 0.18, 0.12, 12]} /></mesh>
          <mesh position={[0, 1.02, 0]} material={ironM} castShadow><cylinderGeometry args={[0.042, 0.048, 1.92, 10]} /></mesh>
        </group>
      ))}
      <mesh position={[0, 1.65, 0]} material={brassM} castShadow><boxGeometry args={[1.98, 0.86, 0.08]} /></mesh>
      <mesh position={[0, 1.65, 0.045]} material={faceM}><planeGeometry args={[1.86, 0.74]} /></mesh>
      <mesh position={[0, 1.65, -0.045]} rotation={[0, Math.PI, 0]} material={faceM}><planeGeometry args={[1.86, 0.74]} /></mesh>
    </group>
  );
};

/**
 * Interior courthouse / bank wall bay with wood wainscoting, brass dado rail & warm lit mullion window.
 */
export const HallInteriorBay: React.FC<{
  pos: [number, number, number];
  ry?: number;
  w?: number;
  h?: number;
  upperColor?: string;
  woodColor?: string;
}> = ({pos, ry = 0, w = 10.6, h = 5.4, upperColor = '#2a3748', woodColor = '#4e3522'}) => {
  const upperM = useMemo(() => getMaterial('plaster', upperColor, [4, 2]), [upperColor]);
  const woodM = useMemo(() => getMaterial('wood', woodColor, [5, 1]), [woodColor]);
  const brassM = useMemo(() => new THREE.MeshToonMaterial({color: '#b08423'}), []);
  const warmWin = useMemo(() => new THREE.MeshBasicMaterial({color: '#cbb488'}), []);

  return (
    <group position={pos} rotation={[0, ry, 0]}>
      <mesh position={[0, h / 2, 0]} material={upperM} receiveShadow><boxGeometry args={[w, h, 0.35]} /></mesh>
      <mesh position={[0, 0.72, 0.12]} material={woodM} receiveShadow><boxGeometry args={[w, 1.44, 0.22]} /></mesh>
      <mesh position={[0, 1.46, 0.22]} material={brassM} castShadow><boxGeometry args={[w, 0.08, 0.10]} /></mesh>
      {[-3.2, 3.2].map((wx, i) => (
        <group key={i} position={[wx, 3.1, 0.19]}>
          <mesh material={woodM}><boxGeometry args={[1.5, 2.0, 0.10]} /></mesh>
          <mesh position={[0, 0, 0.06]} material={warmWin}><planeGeometry args={[1.22, 1.72]} /></mesh>
          <mesh position={[0, 0, 0.08]} material={woodM}><boxGeometry args={[0.06, 1.76, 0.04]} /></mesh>
          <mesh position={[0, 0, 0.08]} material={woodM}><boxGeometry args={[1.26, 0.06, 0.04]} /></mesh>
        </group>
      ))}
    </group>
  );
};
