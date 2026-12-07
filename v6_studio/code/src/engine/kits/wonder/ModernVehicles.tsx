import React, {useMemo} from 'react';
import * as THREE from 'three';
import {clampMatteColor, makeSignTexture} from '../../props/signTexture';

export type ModernCarProps = {
  pos: [number, number, number];
  ry?: number;
  color?: string;
  variant?: 'sedan' | 'suv' | 'coupe';
  spin?: number;
  headlights?: boolean;
  scale?: number;
};

export type ModernTruckProps = {
  pos: [number, number, number];
  ry?: number;
  cabColor?: string;
  cargoColor?: string;
  brandText?: string;
  brandAccent?: string;
  scale?: number;
};

const _matCache = new Map<string, THREE.Material>();
function toon(color: string): THREE.MeshToonMaterial {
  const k = `t_${color}`;
  const hit = _matCache.get(k) as THREE.MeshToonMaterial | undefined;
  if (hit) return hit;
  const m = new THREE.MeshToonMaterial({color});
  _matCache.set(k, m);
  return m;
}

const SHARED = (() => {
  const glass = new THREE.MeshToonMaterial({color: '#223344', transparent: true, opacity: 0.78});
  const glassSheen = new THREE.MeshBasicMaterial({color: '#7da5c4', transparent: true, opacity: 0.28});
  const tire = new THREE.MeshToonMaterial({color: '#1e2126'});
  const chrome = new THREE.MeshToonMaterial({color: '#b4bcc6'});
  const darkTrim = new THREE.MeshToonMaterial({color: '#292e36'});
  const headlight = new THREE.MeshBasicMaterial({color: '#fff6d6'});
  const taillight = new THREE.MeshBasicMaterial({color: '#e0362a'});
  const plate = new THREE.MeshBasicMaterial({color: '#d8d2c2'});
  const shadow = new THREE.MeshBasicMaterial({color: '#000', transparent: true, opacity: 0.28, depthWrite: false});

  const wheelTireGeo = new THREE.CylinderGeometry(0.35, 0.35, 0.22, 22);
  const wheelRimGeo = new THREE.CylinderGeometry(0.21, 0.21, 0.23, 18);
  const wheelCapGeo = new THREE.CylinderGeometry(0.08, 0.08, 0.24, 12);
  const spokeGeo = new THREE.BoxGeometry(0.045, 0.235, 0.34);

  const buildBodyGeo = (variant: 'sedan' | 'suv' | 'coupe') => {
    const sh = new THREE.Shape();
    if (variant === 'suv') {
      sh.moveTo(-2.12, 0.34);
      sh.bezierCurveTo(-2.22, 0.56, -2.18, 0.92, -2.02, 1.08);
      sh.lineTo(-1.35, 1.12);
      sh.quadraticCurveTo(-1.05, 1.66, -0.78, 1.72);
      sh.lineTo(0.88, 1.70);
      sh.quadraticCurveTo(1.25, 1.62, 1.48, 1.16);
      sh.lineTo(1.96, 1.06);
      sh.bezierCurveTo(2.14, 0.92, 2.16, 0.52, 2.04, 0.34);
      sh.closePath();
    } else if (variant === 'coupe') {
      sh.moveTo(-2.05, 0.28);
      sh.bezierCurveTo(-2.14, 0.48, -2.08, 0.78, -1.86, 0.92);
      sh.lineTo(-1.02, 0.98);
      sh.quadraticCurveTo(-0.55, 1.44, -0.10, 1.46);
      sh.quadraticCurveTo(0.55, 1.44, 1.28, 1.02);
      sh.lineTo(1.88, 0.90);
      sh.bezierCurveTo(2.06, 0.74, 2.08, 0.44, 1.98, 0.28);
      sh.closePath();
    } else {
      // smooth modern sedan silhouette
      sh.moveTo(-2.10, 0.30);
      sh.bezierCurveTo(-2.20, 0.52, -2.14, 0.84, -1.94, 0.98);
      sh.lineTo(-1.12, 1.04);
      sh.quadraticCurveTo(-0.78, 1.54, -0.46, 1.56);
      sh.lineTo(0.54, 1.55);
      sh.quadraticCurveTo(0.92, 1.50, 1.32, 1.06);
      sh.lineTo(1.86, 0.96);
      sh.bezierCurveTo(2.06, 0.80, 2.08, 0.46, 1.98, 0.30);
      sh.closePath();
    }
    const g = new THREE.ExtrudeGeometry(sh, {
      depth: 1.56,
      bevelEnabled: true,
      bevelThickness: 0.11,
      bevelSize: 0.09,
      bevelSegments: 4,
      curveSegments: 14,
    });
    g.translate(0, 0, -0.78);
    return g;
  };

  return {
    glass, glassSheen, tire, chrome, darkTrim, headlight, taillight, plate, shadow,
    wheelTireGeo, wheelRimGeo, wheelCapGeo, spokeGeo,
    bodies: {
      sedan: buildBodyGeo('sedan'),
      suv: buildBodyGeo('suv'),
      coupe: buildBodyGeo('coupe'),
    },
  };
})();

const Wheel: React.FC<{pos: [number, number, number]; spin: number}> = ({pos, spin}) => (
  <group position={pos} rotation={[Math.PI / 2, spin, 0]}>
    <mesh geometry={SHARED.wheelTireGeo} material={SHARED.tire} castShadow />
    <mesh geometry={SHARED.wheelRimGeo} material={SHARED.chrome} />
    <mesh geometry={SHARED.spokeGeo} material={SHARED.darkTrim} />
    <mesh geometry={SHARED.spokeGeo} material={SHARED.darkTrim} rotation={[0, Math.PI / 2, 0]} />
    <mesh geometry={SHARED.wheelCapGeo} material={SHARED.chrome} />
  </group>
);

export const ModernCar: React.FC<ModernCarProps> = ({
  pos,
  ry = 0,
  color = '#3b648f',
  variant = 'sedan',
  spin = 0,
  headlights = true,
  scale = 1,
}) => {
  const bodyMat = useMemo(() => toon(color), [color]);
  const isSuv = variant === 'suv';
  const winY = isSuv ? 1.36 : variant === 'coupe' ? 1.22 : 1.28;
  const winH = isSuv ? 0.42 : 0.34;
  const winLen = isSuv ? 2.08 : variant === 'coupe' ? 1.48 : 1.66;
  const winX = isSuv ? 0.04 : 0.14;

  return (
    <group position={pos} rotation={[0, ry, 0]} scale={scale}>
      {/* Contact Shadow */}
      <mesh rotation={[-Math.PI / 2, 0, 0]} position={[0, 0.015, 0]} material={SHARED.shadow}>
        <circleGeometry args={[2.25, 24]} />
      </mesh>
      {/* Sculpted Beveled Body */}
      <mesh geometry={SHARED.bodies[variant]} material={bodyMat} castShadow receiveShadow />
      {/* Dark Wheel-Arch Wells + Rocker Skirt */}
      {[-1.32, 1.28].map((wx) =>
        [-0.86, 0.86].map((wz) => (
          <group key={`${wx}_${wz}`}>
            <mesh position={[wx, 0.44, wz * 0.94]} rotation={[Math.PI / 2, 0, 0]} material={SHARED.darkTrim}>
              <cylinderGeometry args={[0.43, 0.43, 0.12, 18]} />
            </mesh>
            <Wheel pos={[wx, 0.35, wz]} spin={spin} />
          </group>
        ))
      )}
      {/* Greenhouse Side Glass + Windshields */}
      <mesh position={[winX, winY, 0]} material={SHARED.glass}>
        <boxGeometry args={[winLen, winH, 1.77]} />
      </mesh>
      <mesh position={[-0.78, winY - 0.02, 0]} rotation={[0, 0, isSuv ? 0.52 : 0.68]} material={SHARED.glass}>
        <boxGeometry args={[0.08, 0.56, 1.44]} />
      </mesh>
      <mesh position={[isSuv ? 1.15 : 0.88, winY - 0.02, 0]} rotation={[0, 0, isSuv ? -0.35 : -0.62]} material={SHARED.glass}>
        <boxGeometry args={[0.08, 0.54, 1.42]} />
      </mesh>
      {/* Side Mirrors */}
      {[-0.94, 0.94].map((mz, i) => (
        <mesh key={i} position={[-0.86, 1.06, mz]} material={bodyMat} castShadow>
          <boxGeometry args={[0.16, 0.11, 0.14]} />
        </mesh>
      ))}
      {/* Front Grille + Headlights + Bumper Trim */}
      <mesh position={[-2.14, 0.52, 0]} material={SHARED.darkTrim} castShadow>
        <boxGeometry args={[0.12, 0.24, 1.15]} />
      </mesh>
      {[-0.56, 0.56].map((lz, i) => (
        <mesh key={i} position={[-2.15, 0.72, lz]} material={headlights ? SHARED.headlight : SHARED.chrome}>
          <boxGeometry args={[0.08, 0.14, 0.28]} />
        </mesh>
      ))}
      {/* Rear Taillights + Bumper + Plate */}
      {[-0.58, 0.58].map((tz, i) => (
        <mesh key={i} position={[2.06, 0.78, tz]} material={SHARED.taillight}>
          <boxGeometry args={[0.08, 0.13, 0.30]} />
        </mesh>
      ))}
      <mesh position={[2.06, 0.56, 0]} material={SHARED.plate}>
        <boxGeometry args={[0.04, 0.16, 0.36]} />
      </mesh>
    </group>
  );
};

function makeTruckLogoTex(text: string, bg: string, accent: string): THREE.CanvasTexture | null {
  if (typeof document === 'undefined') return null;
  const safeBg = clampMatteColor(bg, 0.78);
  const safeAccent = clampMatteColor(accent, 0.78);
  const signMat = makeSignTexture({
    lines: [text],
    bg: safeBg,
    border: safeBg,
    textColor: '#1f2630',
    width: 512,
    height: 170,
    padX: 0.12,
    padY: 0.16,
  });
  const c = document.createElement('canvas');
  c.width = 512; c.height = 256;
  const g = c.getContext('2d');
  if (!g) return null;
  g.fillStyle = safeBg;
  g.fillRect(0, 0, 512, 256);
  const signImg = signMat.map?.image as CanvasImageSource | undefined;
  if (signImg) g.drawImage(signImg, 0, 14, 512, 170);
  g.fillStyle = safeAccent;
  g.fillRect(0, 186, 512, 34);
  g.strokeStyle = 'rgba(0,0,0,0.16)';
  g.lineWidth = 6;
  for (let x = 24; x < 512; x += 48) {
    g.beginPath(); g.moveTo(x, 12); g.lineTo(x, 244); g.stroke();
  }
  const t = new THREE.CanvasTexture(c);
  t.colorSpace = THREE.SRGBColorSpace;
  return t;
}

export const ModernDeliveryTruck: React.FC<ModernTruckProps> = ({
  pos,
  ry = 0,
  cabColor = '#28507e',
  cargoColor = '#d8d2c6',
  brandText = 'DIRECT SUPPLY',
  brandAccent = '#c8422c',
  scale = 1,
}) => {
  const cabMat = useMemo(() => toon(cabColor), [cabColor]);
  const sideMat = useMemo(() => {
    const tex = makeTruckLogoTex(brandText, cargoColor, brandAccent);
    return tex ? new THREE.MeshToonMaterial({map: tex}) : toon(cargoColor);
  }, [brandText, cargoColor, brandAccent]);

  return (
    <group position={pos} rotation={[0, ry, 0]} scale={scale}>
      <mesh rotation={[-Math.PI / 2, 0, 0]} position={[0.2, 0.015, 0]} material={SHARED.shadow}>
        <planeGeometry args={[5.4, 2.2]} />
      </mesh>
      {/* Chassis Rail */}
      <mesh position={[0.1, 0.38, 0]} material={SHARED.darkTrim} castShadow>
        <boxGeometry args={[4.8, 0.22, 1.56]} />
      </mesh>
      {/* Aerodynamic Cab */}
      <mesh position={[-1.65, 1.05, 0]} material={cabMat} castShadow receiveShadow>
        <boxGeometry args={[1.32, 1.25, 1.66]} />
      </mesh>
      <mesh position={[-2.35, 0.76, 0]} material={cabMat} castShadow>
        <boxGeometry args={[0.56, 0.68, 1.60]} />
      </mesh>
      <mesh position={[-2.28, 1.32, 0]} rotation={[0, 0, 0.24]} material={SHARED.glass}>
        <boxGeometry args={[0.14, 0.56, 1.48]} />
      </mesh>
      <mesh position={[-1.62, 1.32, 0]} material={SHARED.glass}>
        <boxGeometry args={[0.76, 0.48, 1.69]} />
      </mesh>
      {/* Headlights + Chrome Grille */}
      <mesh position={[-2.64, 0.72, 0]} material={SHARED.chrome}>
        <boxGeometry args={[0.06, 0.34, 0.88]} />
      </mesh>
      {[-0.56, 0.56].map((hz, i) => (
        <mesh key={i} position={[-2.64, 0.68, hz]} material={SHARED.headlight}>
          <boxGeometry args={[0.06, 0.16, 0.22]} />
        </mesh>
      ))}
      {/* Textured Ribbed Cargo Box */}
      <mesh position={[0.92, 1.46, 0]} material={sideMat} castShadow receiveShadow>
        <boxGeometry args={[3.45, 1.96, 1.82]} />
      </mesh>
      <mesh position={[0.92, 2.46, 0]} material={SHARED.chrome}>
        <boxGeometry args={[3.48, 0.08, 1.86]} />
      </mesh>
      {/* Axles */}
      {[-1.82, 0.45, 1.85].map((wx) =>
        [-0.88, 0.88].map((wz) => <Wheel key={`${wx}_${wz}`} pos={[wx, 0.35, wz]} spin={0} />)
      )}
    </group>
  );
};
