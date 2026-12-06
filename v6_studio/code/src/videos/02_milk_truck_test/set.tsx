import React, {useMemo} from 'react';
import * as THREE from 'three';
import type {Tod} from '../../engine/look/look';
import {useMats, type Mats} from '../../engine/kits/grocery/store';
import {Town, StreetClock} from '../../engine/kits/downtown/town';
import {Car, ThingsView} from '../../engine/kits/downtown/street';
import type {Stage} from './stage';

export const AUDIO: {voice: string | null; bed: string | null} = {voice: null, bed: null};
export const useSetData = () => useMats();
type P = {d: Mats; f: number; st: Stage; cam: THREE.Vector3; vel: (THREE.Vector3 | null)[]; tod: Tod};

export const SetBefore: React.FC<P> = ({f, st, cam, tod}) => {
  const stripeMat = useMemo(() => new THREE.MeshBasicMaterial({color: '#f4efe2'}), []);
  const dripMat = useMemo(() => new THREE.MeshBasicMaterial({color: '#f7f3ea'}), []);
  const showDrip = f < 120;
  const showStripe = f >= 240;

  return (
    <>
      <Town tod={tod} />
      <StreetClock hours={st.clock} />
      {st.cars.map((c, i) => (
        <Car key={i} c={c} />
      ))}
      <ThingsView t={st.things} f={f} cam={cam} />
      {showDrip && (
        <group position={[0, 0.025, 11.7]}>
          {[-8, -6, -4, -2, 0, 2, 4].map((x, idx) => (
            <mesh key={idx} position={[x, 0, (idx % 2) * 0.06]} rotation={[-Math.PI / 2, 0, 0]} material={dripMat}>
              <circleGeometry args={[0.14, 12]} />
            </mesh>
          ))}
        </group>
      )}
      {showStripe && (
        <mesh position={[0, 0.025, 13.05]} rotation={[-Math.PI / 2, 0, 0]} material={stripeMat}>
          <planeGeometry args={[72, 0.24]} />
        </mesh>
      )}
    </>
  );
};

export const SetAfter: React.FC<P> = () => null;
