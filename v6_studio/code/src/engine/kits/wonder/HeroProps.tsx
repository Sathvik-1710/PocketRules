import React, {useMemo} from 'react';
import * as THREE from 'three';
import {getMaterial, type MatKind} from '../../look/materials';

export type CargoKind = 'bulk_box' | 'drink_pack' | 'olive_jug' | 'paper_bundle' | 'produce_crate';

export type WonderCartProps = {
  pos: [number, number, number];
  ry?: number;
  scale?: number;
  accentColor?: string;
  itemsCount?: number;
  cargoPalette?: [string, string, string];
};

function makeProductTex(label: string, bg: string, band: string): THREE.CanvasTexture | null {
  if (typeof document === 'undefined') return null;
  const c = document.createElement('canvas');
  c.width = 256; c.height = 256;
  const g = c.getContext('2d');
  if (!g) return null;
  g.fillStyle = bg;
  g.fillRect(0, 0, 256, 256);
  g.fillStyle = band;
  g.fillRect(0, 96, 256, 68);
  g.strokeStyle = 'rgba(0,0,0,0.22)';
  g.lineWidth = 8;
  g.strokeRect(4, 4, 248, 248);
  g.fillStyle = '#fff';
  g.font = '900 34px "Arial Black", Impact, sans-serif';
  g.textAlign = 'center';
  g.textBaseline = 'middle';
  g.fillText(label, 128, 130);
  const t = new THREE.CanvasTexture(c);
  t.colorSpace = THREE.SRGBColorSpace;
  return t;
}

const MAT_SHARED = {
  chrome: new THREE.MeshToonMaterial({color: '#c2cad4'}),
  darkChrome: new THREE.MeshToonMaterial({color: '#6b7480'}),
  wheel: new THREE.MeshToonMaterial({color: '#20242a'}),
  wire: new THREE.MeshToonMaterial({color: '#8f9aa8', wireframe: true}),
  shadow: new THREE.MeshBasicMaterial({color: '#000', transparent: true, opacity: 0.25, depthWrite: false}),
};

export const WonderCart: React.FC<WonderCartProps> = ({
  pos,
  ry = 0,
  scale = 1.15,
  accentColor = '#b82d24',
  itemsCount = 6,
  cargoPalette = ['#29588f', '#c85828', '#3c7a48'],
}) => {
  const accentMat = useMemo(() => new THREE.MeshToonMaterial({color: accentColor}), [accentColor]);
  const itemMats = useMemo(() => {
    const specs: [string, string, string][] = [
      ['BULK PACK', cargoPalette[0], '#d49a2a'],
      ['36-ROLLS', '#d6cfc2', accentColor],
      ['OLIVE OIL', cargoPalette[2], '#d4a638'],
      ['SNACKS', cargoPalette[1], '#242b38'],
      ['CLUB BOX', '#243a58', '#d64538'],
    ];
    return specs.map(([lbl, bg, bd]) => {
      const tex = makeProductTex(lbl, bg, bd);
      return tex ? new THREE.MeshToonMaterial({map: tex}) : new THREE.MeshToonMaterial({color: bg});
    });
  }, [accentColor, cargoPalette]);

  return (
    <group position={pos} rotation={[0, ry, 0]} scale={scale}>
      {/* Contact Shadow */}
      <mesh rotation={[-Math.PI / 2, 0, 0]} position={[0, 0.015, 0]} material={MAT_SHARED.shadow}>
        <circleGeometry args={[0.62, 20]} />
      </mesh>
      {/* Heavy Tubular Base Chassis + 4 Casters */}
      {[-0.24, 0.24].map((x) =>
        [-0.36, 0.36].map((z) => (
          <group key={`${x}_${z}`} position={[x, 0.08, z]}>
            <mesh rotation={[0, 0, Math.PI / 2]} material={MAT_SHARED.wheel} castShadow>
              <cylinderGeometry args={[0.075, 0.075, 0.045, 14]} />
            </mesh>
            <mesh position={[0, 0.07, 0]} material={MAT_SHARED.darkChrome}>
              <boxGeometry args={[0.04, 0.08, 0.05]} />
            </mesh>
          </group>
        ))
      )}
      {[-0.24, 0.24].map((x, i) => (
        <mesh key={i} position={[x, 0.16, 0]} material={MAT_SHARED.chrome} castShadow>
          <boxGeometry args={[0.036, 0.036, 0.82]} />
        </mesh>
      ))}
      <mesh position={[0, 0.16, 0.38]} material={MAT_SHARED.chrome}>
        <boxGeometry args={[0.50, 0.036, 0.036]} />
      </mesh>
      {/* Angled Rear Upright Frame + Push Handle */}
      {[-0.25, 0.25].map((x, i) => (
        <mesh key={i} position={[x, 0.56, -0.34]} rotation={[-0.24, 0, 0]} material={MAT_SHARED.chrome} castShadow>
          <cylinderGeometry args={[0.022, 0.024, 0.86, 10]} />
        </mesh>
      ))}
      <mesh position={[0, 0.98, -0.44]} rotation={[0, 0, Math.PI / 2]} material={accentMat} castShadow>
        <cylinderGeometry args={[0.034, 0.034, 0.56, 14]} />
      </mesh>
      {/* Deep Tapered Wire-Frame Basket */}
      <mesh position={[0, 0.66, 0.06]} material={MAT_SHARED.darkChrome} castShadow>
        <boxGeometry args={[0.56, 0.03, 0.74]} />
      </mesh>
      {/* Corner Frame Rails + Outer Wire Grid */}
      <mesh position={[0, 0.88, 0.06]} material={MAT_SHARED.wire}>
        <boxGeometry args={[0.58, 0.42, 0.76]} />
      </mesh>
      {[-0.28, 0.28].map((rx) =>
        [-0.31, 0.43].map((rz) => (
          <mesh key={`${rx}_${rz}`} position={[rx, 0.88, rz]} material={MAT_SHARED.chrome} castShadow>
            <cylinderGeometry args={[0.016, 0.016, 0.44, 8]} />
          </mesh>
        ))
      )}
      {/* Top Rim + Branded Nose Bumper */}
      <mesh position={[0, 1.09, 0.44]} material={accentMat}>
        <boxGeometry args={[0.60, 0.055, 0.06]} />
      </mesh>
      <mesh position={[0, 1.09, -0.31]} material={MAT_SHARED.chrome}>
        <boxGeometry args={[0.58, 0.035, 0.035]} />
      </mesh>
      {[-0.29, 0.29].map((x, i) => (
        <mesh key={i} position={[x, 1.09, 0.06]} material={MAT_SHARED.chrome}>
          <boxGeometry args={[0.035, 0.035, 0.76]} />
        </mesh>
      ))}

      {/* Towering Recognizable Bulk Merchandise Stack */}
      {itemsCount >= 1 && (
        <mesh position={[-0.12, 0.82, 0.14]} material={itemMats[0]} castShadow>
          <boxGeometry args={[0.26, 0.28, 0.28]} />
        </mesh>
      )}
      {itemsCount >= 2 && (
        <mesh position={[0.13, 0.84, 0.02]} material={itemMats[2]} castShadow>
          <cylinderGeometry args={[0.10, 0.11, 0.30, 14]} />
        </mesh>
      )}
      {itemsCount >= 3 && (
        <mesh position={[0.02, 0.86, -0.16]} material={itemMats[3]} castShadow>
          <boxGeometry args={[0.38, 0.30, 0.22]} />
        </mesh>
      )}
      {itemsCount >= 4 && (
        <mesh position={[0.11, 1.12, 0.18]} material={itemMats[1]} castShadow>
          <boxGeometry args={[0.30, 0.26, 0.30]} />
        </mesh>
      )}
      {itemsCount >= 5 && (
        <mesh position={[-0.11, 1.16, -0.08]} material={itemMats[4]} castShadow>
          <boxGeometry args={[0.28, 0.34, 0.32]} />
        </mesh>
      )}
      {itemsCount >= 6 && (
        <mesh position={[0.02, 1.38, 0.06]} material={itemMats[1]} castShadow>
          <boxGeometry args={[0.36, 0.22, 0.34]} />
        </mesh>
      )}
    </group>
  );
};

export const TexturedArchitectureBlock: React.FC<{
  pos: [number, number, number];
  size: [number, number, number];
  matKind: MatKind;
  color: string;
  trimColor?: string;
  repeat?: [number, number];
}> = ({pos, size, matKind, color, trimColor = '#28303a', repeat = [2, 2]}) => {
  const mat = useMemo(() => getMaterial(matKind, color, repeat), [matKind, color, repeat[0], repeat[1]]);
  const trim = useMemo(() => new THREE.MeshToonMaterial({color: trimColor}), [trimColor]);
  return (
    <group position={pos}>
      <mesh material={mat} castShadow receiveShadow>
        <boxGeometry args={size} />
      </mesh>
      <mesh position={[0, size[1] / 2 + 0.08, 0]} material={trim} castShadow>
        <boxGeometry args={[size[0] + 0.16, 0.16, size[2] + 0.16]} />
      </mesh>
    </group>
  );
};
