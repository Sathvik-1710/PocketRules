import React, {useMemo} from 'react';
import * as THREE from 'three';
import {getMaterial, type MatKind} from '../look/materials';

export type Box = [number, number, number, number, number, number, string];
export type SolidDef = {
  id: string;
  p: [number, number, number];
  s: [number, number, number];
  color: string;
  mat?: MatKind;
  repeat?: [number, number];
  trimColor?: string;
  label?: string;
  ry?: number;
  solid?: boolean;
  shape?: 'box' | 'cyl';
  tag?: 'sign' | 'vehicle' | 'prop' | string;
  render?: boolean;
};

export type TaggedSign = {
  id: string;
  p: [number, number, number];
  s: [number, number, number];
  ry: number;
};

export function toTaggedSigns(defs: SolidDef[]): TaggedSign[] {
  return defs
    .filter((d) => d.tag === 'sign')
    .map((d) => ({id: d.id, p: d.p, s: d.s, ry: d.ry ?? 0}));
}

export function toSolids(defs: SolidDef[]): Box[] {
  return defs
    .filter((d) => d.solid !== false)
    .map((d) => [
      d.p[0] - d.s[0] / 2,
      d.p[0] + d.s[0] / 2,
      d.p[1] - d.s[1] / 2,
      d.p[1] + d.s[1] / 2,
      d.p[2] - d.s[2] / 2,
      d.p[2] + d.s[2] / 2,
      d.id,
    ]);
}

function makeSignMat(text: string, bg: string): THREE.MeshBasicMaterial {
  if (typeof document === 'undefined') return new THREE.MeshBasicMaterial({color: bg});
  const c = document.createElement('canvas');
  c.width = 512; c.height = 192;
  const g = c.getContext('2d')!;
  g.fillStyle = bg; g.fillRect(0, 0, 512, 192);
  g.strokeStyle = '#c48e1a'; g.lineWidth = 10; g.strokeRect(10, 10, 492, 172);
  g.fillStyle = '#cbbba0'; g.font = 'bold 54px Georgia, serif';
  g.textAlign = 'center'; g.textBaseline = 'middle';
  g.fillText(text, 256, 98);
  const tex = new THREE.CanvasTexture(c);
  tex.colorSpace = THREE.SRGBColorSpace;
  return new THREE.MeshBasicMaterial({map: tex});
}

export const BespokeSet: React.FC<{
  defs: SolidDef[];
  floorColor?: string;
  floorMat?: MatKind;
  floorSize?: [number, number];
}> = ({defs, floorColor = '#5a534a', floorMat = 'wood', floorSize = [24, 24]}) => {
  const {floorM, itemM, trimM, signs} = useMemo(() => {
    const flRep: [number, number] = [
      Math.max(4, Math.round(floorSize[0] / 3.2)),
      Math.max(4, Math.round(floorSize[1] / 3.2)),
    ];
    const fm = getMaterial(floorMat, floorColor, flRep);
    const im = new Map<string, THREE.MeshToonMaterial>();
    const tm = new Map<string, THREE.MeshToonMaterial>();
    const sg = new Map<string, THREE.MeshBasicMaterial>();
    for (const d of defs) {
      const autoRep: [number, number] = [
        Math.max(1, Math.round(d.s[0] / 1.35)),
        Math.max(1, Math.round(d.s[1] / 1.15)),
      ];
      im.set(d.id, getMaterial(d.mat ?? 'flat', d.color, d.repeat ?? autoRep));
      if (d.trimColor) tm.set(d.id, getMaterial('wood', d.trimColor, [Math.max(1, Math.round(d.s[0] / 1.6)), 1]));
      if (d.label) sg.set(d.id, makeSignMat(d.label, d.color));
    }
    return {floorM: fm, itemM: im, trimM: tm, signs: sg};
  }, [defs, floorColor, floorMat, floorSize[0], floorSize[1]]);

  return (
    <group>
      <mesh rotation={[-Math.PI / 2, 0, 0]} position={[0, 0, 0]} material={floorM} receiveShadow>
        <planeGeometry args={floorSize} />
      </mesh>
      {defs.filter((d) => d.render !== false && !d.tag).map((d) => (
        <group key={d.id} position={d.p} rotation={[0, d.ry ?? 0, 0]}>
          <mesh material={itemM.get(d.id)} castShadow receiveShadow>
            {d.shape === 'cyl' ? (
              <cylinderGeometry args={[d.s[0] / 2, d.s[0] / 2, d.s[1], 18]} />
            ) : (
              <boxGeometry args={d.s} />
            )}
          </mesh>
          {d.trimColor && d.shape !== 'cyl' && (
            <mesh position={[0, d.s[1] / 2 + 0.03, 0]} material={trimM.get(d.id)} castShadow>
              <boxGeometry args={[d.s[0] + 0.06, 0.06, d.s[2] + 0.06]} />
            </mesh>
          )}
          {d.label && (
            <mesh position={[0, 0, d.s[2] / 2 + 0.015]} material={signs.get(d.id)}>
              <planeGeometry args={[d.s[0] * 0.92, d.s[1] * 0.88]} />
            </mesh>
          )}
        </group>
      ))}
    </group>
  );
};