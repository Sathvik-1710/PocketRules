import React, {useMemo} from 'react';
import * as THREE from 'three';
import type {Tod} from '../../engine/look/look';
import {useMats, Set, Cart, Extras, type Mats} from '../../engine/kits/grocery/store';
import {Town, StreetClock} from '../../engine/kits/downtown/town';
import {Car} from '../../engine/kits/downtown/street';
import {shotAt, pop} from '../../engine/core/clock';
import type {Stage} from './stage';

export const AUDIO: {voice: string | null; bed: string | null} = {
  voice: '04_cart_experiment/voice.wav',
  bed: '04_cart_experiment/bed.wav',
};
export const useSetData = () => useMats();
type P = {d: Mats; f: number; st: Stage; cam: THREE.Vector3; vel: (THREE.Vector3 | null)[]; tod: Tod};

export const SetBefore: React.FC<P> = ({d, f, st, tod}) => (
  <>
    <Set m={d} f={f} />
    <Town tod={tod} />
    <StreetClock hours={st.clock} />
    {st.cars.map((c, i) => <Car key={i} c={c} />)}
    {st.carts.map((c, i) => <Cart key={i} m={d} c={c} f={f} />)}
    <Extras m={d} f={f} x={st.extra} />
  </>
);

export const SetAfter: React.FC<P> = ({f, st}) => {
  const s = shotAt(f), lf = s.lf, t = lf / 30;
  const goldMat = useMemo(() => new THREE.MeshToonMaterial({color: '#c48e1a'}), []);
  const boxRed = useMemo(() => new THREE.MeshToonMaterial({color: '#d0462e'}), []);
  const boxTeal = useMemo(() => new THREE.MeshToonMaterial({color: '#2f8a86'}), []);
  const paperMat = useMemo(() => new THREE.MeshToonMaterial({color: '#cbbba0'}), []);
  const bulbMat = useMemo(() => new THREE.MeshBasicMaterial({color: '#d9b83c'}), []);

  const shopper = st.people.find((p) => p.who === 'shopper');

  return (
    <>
      {/* LIMIT: overflowing stack of boxes wobbling & tumbling out of tired shopper's arms */}
      {s.name === 'limit' && shopper && (
        <group position={[shopper.p[0] + 0.24, 0.50, shopper.p[2] + 0.28]}>
          {[0, 1, 2, 3].map((i) => {
            const drop = Math.max(0, t - 2.6 - i * 0.22);
            const y = Math.max(-0.72, i * 0.13 - drop * drop * 2.4);
            const x = (i % 2 ? 0.08 : -0.08) + drop * (i % 2 ? 0.35 : -0.35);
            return (
              <mesh key={i} position={[x, y, 0]} rotation={[0, 0, Math.sin(lf * 0.25 + i) * 0.12 + drop * 1.5]} material={i % 2 ? boxRed : boxTeal} castShadow>
                <boxGeometry args={[0.22, 0.11, 0.16]} />
              </mesh>
            );
          })}
        </group>
      )}

      {/* IDEA: glowing lightbulb + rising gold-coin tower comparison (3 coins vs 12 coins!) */}
      {s.name === 'idea' && (
        <group position={[0.55, 0, -0.3]}>
          <mesh position={[0, 1.92 + Math.sin(lf * 0.3) * 0.03, 0.1]} scale={pop((lf - 45) / 10) * 0.18} material={bulbMat}>
            <sphereGeometry args={[1, 14, 12]} />
          </mesh>
          {/* Small stack (3 coins) left vs Giant rising stack (12 coins) right */}
          {[0, 1, 2].map((i) => (
            <mesh key={'l' + i} position={[-0.72, 0.15 + i * 0.08, 0.25]} material={goldMat} castShadow>
              <cylinderGeometry args={[0.14, 0.14, 0.055, 16]} />
            </mesh>
          ))}
          {Array.from({length: 12}, (_, i) => {
            const sc = pop((lf - 55 - i * 4) / 6);
            return (
              <mesh key={'r' + i} position={[0.72, 0.15 + i * 0.08, 0.25]} scale={[sc, sc, sc]} material={goldMat} castShadow>
                <cylinderGeometry args={[0.14, 0.14, 0.055, 16]} />
              </mesh>
            );
          })}
        </group>
      )}

      {/* BOOM: giant paper receipt unrolling to floor + showering gold coins! */}
      {s.name === 'boom' && (
        <group position={[0.0, 0, 0.7]}>
          <mesh position={[0, 1.45 - Math.min(0.65, t * 0.22), 0.25]} material={paperMat} castShadow>
            <boxGeometry args={[0.38, Math.min(1.4, 0.25 + t * 0.45), 0.02]} />
          </mesh>
          {Array.from({length: 10}, (_, i) => {
            const cyc = ((t * 1.1 + i * 0.13) % 1.0);
            return (
              <mesh key={'c' + i} position={[-0.5 + (i % 5) * 0.25, 2.0 - cyc * 1.7, 0.15 + (i % 2) * 0.2]} rotation={[cyc * 6, cyc * 4, 0]} material={goldMat}>
                <cylinderGeometry args={[0.08, 0.08, 0.025, 12]} />
              </mesh>
            );
          })}
        </group>
      )}
    </>
  );
};