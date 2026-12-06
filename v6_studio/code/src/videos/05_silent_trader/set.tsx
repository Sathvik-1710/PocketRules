import React, {useMemo} from 'react';
import * as THREE from 'three';
import type {Tod} from '../../engine/look/look';
import {shotAt, pop} from '../../engine/core/clock';
import {BespokeSet} from '../../engine/core/setBuilder';
import {CoinStack, MoneyBag, StockTicker, BankerLamp, DeskPhone, Inkwell, Blotter, OrderTicket, TickerTapeMachine, WallClock} from '../../engine/props/ActionProps';
import {ROOM_DEFS} from './solids';
import type {Stage} from './stage';

export const AUDIO: {voice: string | null; bed: string | null} = {
  voice: '05_silent_trader/voice.wav',
  bed: '05_silent_trader/bed.wav',
};
export const useSetData = () => ({});
type P = {d: any; f: number; st: Stage; cam: THREE.Vector3; vel: (THREE.Vector3 | null)[]; tod: Tod};

// ===== DESK PROP LAYOUT (reusable) =====
const DeskProps: React.FC<{pos: [number, number, number]; isHero?: boolean; isDave?: boolean; phoneCount?: number}> = ({
  pos, isHero = false, isDave = false, phoneCount = 1
}) => {
  const brass = useMemo(() => new THREE.MeshToonMaterial({color: '#b08423'}), []);
  const greenLamp = useMemo(() => new THREE.MeshToonMaterial({color: '#2a7b4f'}), []);
  const leather = useMemo(() => new THREE.MeshToonMaterial({color: '#3a2a20'}), []);
  const paper = useMemo(() => new THREE.MeshToonMaterial({color: '#cbbba0'}), []);
  const ink = useMemo(() => new THREE.MeshToonMaterial({color: '#2b2b2b'}), []);

  const [px, py, pz] = pos;
  return (
    <group position={pos}>
      {/* Banker lamp - LEFT side of desk */}
      <BankerLamp pos={[-0.65, 0.49, -0.25]} />
      {/* Blotter - center */}
      <Blotter pos={[0, 0.47, 0.1]} />
      {/* Inkwell - RIGHT side */}
      <Inkwell pos={[0.55, 0.47, 0.15]} />
      {/* Order tickets stack */}
      <group position={[-0.4, 0.48, 0.25]}>
        {[0, 1, 2, 3].map(i => (
          <OrderTicket key={i} pos={[0, i * 0.012, 0]} />
        ))}
      </group>
      {/* Phones - RIGHT side (Dave has 3, others 1) */}
      {Array.from({length: phoneCount}, (_, i) => (
        <DeskPhone key={i} pos={[0.6 + i * 0.25, 0.49, -0.2 - i * 0.05]} />
      ))}
      {/* Brass desk clock - back right */}
      {!isHero && !isDave && (
        <WallClock pos={[0.55, 0.49, -0.35]} sc={0.6} />
      )}
    </group>
  );
};

export const SetBefore: React.FC<P> = ({f}) => {
  const s = shotAt(f);
  const isRed = ['crash', 'mirror', 'climax', 'payoff'].includes(s.name);

  return (
    <group>
      {/* Full trading floor */}
      <BespokeSet defs={ROOM_DEFS} floorColor="#7a6f62" floorMat="marble" floorSize={[24, 24]} />

      {/* GIANT MULTI-ROW STOCK BOARD (6 panels) */}
      <group position={[0, 0, 0]}>
        <StockTicker pos={[-6.0, 3.8, -11.2]} sc={1.75} trend={isRed ? 'down' : 'up'} />
        <StockTicker pos={[-6.0, 2.6, -11.2]} sc={1.75} trend={isRed ? 'down' : 'up'} />
        <StockTicker pos={[-6.0, 1.4, -11.2]} sc={1.75} trend={isRed ? 'down' : 'up'} />
        <StockTicker pos={[2.5, 3.8, -11.2]} sc={1.75} trend={isRed ? 'down' : 'up'} />
        <StockTicker pos={[2.5, 2.6, -11.2]} sc={1.75} trend={isRed ? 'down' : 'up'} />
        <StockTicker pos={[2.5, 1.4, -11.2]} sc={1.75} trend={isRed ? 'down' : 'up'} />
      </group>

      {/* ===== ROW 1 (Back) - HERO & DAVE ===== */}
      {/* Hero desk (left) - Silent Trader */}
      <DeskProps pos={[-3.5, 0, -9.0]} isHero phoneCount={1} />
      {/* $5,000 GOLD STACK VISIBLE FRAME 0 on hero desk */}
      <CoinStack pos={[-3.5, 0.94, -8.6]} count={20} visible={5} sc={1.1} />

      {/* Dave desk (center) - Loud neighbor */}
      <DeskProps pos={[0.0, 0, -9.0]} isDave phoneCount={3} />
      {/* Dave's rising coin stack starts at 0 */}

      {/* Row 1 right desk */}
      <DeskProps pos={[3.5, 0, -9.0]} phoneCount={1} />

      {/* ===== ROW 2 ===== */}
      <DeskProps pos={[-3.5, 0, -5.5]} phoneCount={1} />
      <DeskProps pos={[0.0, 0, -5.5]} phoneCount={1} />
      <DeskProps pos={[3.5, 0, -5.5]} phoneCount={1} />

      {/* ===== ROW 3 ===== */}
      <DeskProps pos={[-3.5, 0, -2.0]} phoneCount={1} />
      <DeskProps pos={[0.0, 0, -2.0]} phoneCount={1} />
      <DeskProps pos={[3.5, 0, -2.0]} phoneCount={1} />

      {/* ===== ROW 4 (Front) ===== */}
      <DeskProps pos={[-3.5, 0, 1.5]} phoneCount={1} />
      <DeskProps pos={[0.0, 0, 1.5]} phoneCount={1} />
      <DeskProps pos={[3.5, 0, 1.5]} phoneCount={1} />

      {/* ===== SPECIALTY STATIONS ===== */}
      {/* Ticker tape machine (left wall) */}
      <TickerTapeMachine pos={[-9.0, 0, -7.0]} />
      {/* Chalkboard price board (right wall) - handled by solid */}
      {/* Wall clock on back wall */}
      <WallClock pos={[0, 4.8, -11.0]} sc={1.2} />
      {/* Runner station (front center) */}
      <group position={[0, 0, 5.0]}>
        <DeskProps pos={[0, 0, 0]} phoneCount={0} />
      </group>
    </group>
  );
};

export const SetAfter: React.FC<P> = ({f}) => {
  const s = shotAt(f), lf = s.lf, t = lf / 30;
  const gold = useMemo(() => new THREE.MeshToonMaterial({color: '#c48e1a'}), []);
  const paper = useMemo(() => new THREE.MeshToonMaterial({color: '#cbbba0'}), []);

  const daveCoins =
    s.name === 'but1' ? Math.min(8, 2 + Math.floor(t * 2.5)) :
    s.name === 'act2' ? 12 :
    s.name === 'but2' ? 18 :
    s.name === 'fakeout' ? 18 : 0;

  const heroCoins =
    s.name === 'hook' ? 5 :
    s.name === 'climax' ? Math.min(14, Math.floor(t * 4)) :
    s.name === 'payoff' ? 20 : 0;

  const isCrash = s.name === 'crash';
  const showPaper = s.name === 'but2' || s.name === 'crash';

  return (
    <group>
      {/* Dave's rising coin stack (or wobbling & collapsing on crash!) */}
      {daveCoins > 0 && <CoinStack pos={[0.0, 0.94, -8.6]} count={20} visible={daveCoins} sc={1.05} />}
      {isCrash && Array.from({length: 14}, (_, i) => {
        const drop = Math.max(0, t - 0.35 - i * 0.06);
        const y = Math.max(0.06, 1.85 - i * 0.06 - drop * drop * 3.2);
        const x = 0.0 + Math.sin(i * 2.3) * (0.15 + drop * 0.65);
        const z = -8.6 + Math.cos(i * 1.9) * (0.12 + drop * 0.55);
        return (
          <mesh key={'dc' + i} position={[x, y, z]} rotation={[drop * 5, i, drop * 4]} material={gold} castShadow>
            <cylinderGeometry args={[0.13, 0.13, 0.045, 14]} />
          </mesh>
        );
      })}

      {/* Hero's $5,000 stack on hook / giant winning tower on climax & payoff */}
      {heroCoins > 0 && <CoinStack pos={[-3.5, 0.94, -8.6]} count={20} visible={heroCoins} sc={1.1} />}
      {(s.name === 'climax' || s.name === 'payoff') && (
        <MoneyBag pos={[-2.9, 0.94, -8.6]} sc={pop(lf / 10) * 1.05} />
      )}

      {/* Flying paper order slips during noon frenzy and 2:00 crash - ACROSS FLOOR */}
      {showPaper && Array.from({length: 24}, (_, i) => {
        const cyc = (t * 0.8 + i * 0.05) % 1.0;
        const row = Math.floor(i / 6);
        const col = i % 6;
        return (
          <mesh key={'p' + i} position={[-7.0 + col * 2.5, 2.5 - cyc * 3.0, -10.0 + row * 3.0]} rotation={[cyc * 5, i, cyc * 3]} material={paper}>
            <boxGeometry args={[0.18, 0.24, 0.012]} />
          </mesh>
        );
      })}

      {/* Ticker tape streaming from machine during active beats */}
      {['setup', 'act1', 'but1', 'act2', 'but2', 'crash'].includes(s.name) && (
        <group position={[-9.0, 0.9, -7.0]}>
          {Array.from({length: 8}, (_, i) => (
            <mesh key={'tape' + i} position={[0, 1.05 - i * 0.12, 0.22 + Math.sin(t * 10 + i) * 0.02]} rotation={[0, 0, Math.sin(t * 8 + i) * 0.1]} material={paper}>
              <boxGeometry args={[0.03, 0.08, 0.002]} />
            </mesh>
          ))}
        </group>
      )}
    </group>
  );
};