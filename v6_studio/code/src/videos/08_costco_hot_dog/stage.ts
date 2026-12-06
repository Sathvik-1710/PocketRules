import {TOTAL, shotAt} from '../../engine/core/clock';
import {PersonP, seq} from '../../engine/chars/rig';
import type {CarP, MeterP, Things} from '../../engine/kits/downtown/street';
import type {CartP} from '../../engine/kits/grocery/store';
export {TOTAL, shotAt};

export type Stage = {
  people: PersonP[];
  carts: CartP[];
  extra: string[];
  cars: CarP[];
  meters: MeterP[];
  things: Things;
  clock: number;
  nStoryCars: number;
};

// All hero cast mapped to clean oval/round shapes (magee, preacher, youngman, youngwoman, shopper2)
const FOUNDER_COSTUME = {
  hat: 'none' as const,
  hairStyle: 'part' as const,
  hair: '#c8cbd2',
  glasses: false,
  apron: false,
  outfit: 'vest' as const,
  main: '#235a3f',
  second: '#e8e2d2',
  accent: '#d4a017',
  pants: '#2c3642',
  shoe: '#2a1d1a',
  mustache: false,
};

const CEO_COSTUME = {
  hat: 'none' as const,
  hairStyle: 'slick' as const,
  hair: '#1e1612',
  glasses: false,
  outfit: 'suit' as const,
  main: '#1c2d4a',
  second: '#e8e4da',
  accent: '#c83228',
  pants: '#142038',
  shoe: '#1a1618',
  mustache: false,
};

const GUS_COSTUME = {
  hat: 'cap' as const,
  hatCol: '#e8e4da',
  hairStyle: 'part' as const,
  hair: '#4a3222',
  outfit: 'suit' as const,
  main: '#b82d24',
  second: '#e8e4da',
  accent: '#d9b032',
  apron: true,
  mustache: true,
};

const MAYA_COSTUME = {
  hat: 'none' as const,
  hairStyle: 'wave' as const,
  hair: '#4a2a1e',
  outfit: 'dress' as const,
  main: '#228b8d',
  second: '#e8dec8',
  accent: '#d98a24',
  shoe: '#2a1d1a',
};

const RIVAL_COSTUME = {
  hat: 'none' as const,
  hairStyle: 'part' as const,
  hair: '#2a2220',
  outfit: 'vest' as const,
  main: '#8c799c',
  second: '#dcd4e2',
  accent: '#5a4e68',
  pants: '#3a3846',
  mustache: false,
};

const lerp = (a: number, b: number, t: number) => a + (b - a) * Math.min(1, Math.max(0, t));

export function stage(f: number): Stage {
  const s = shotAt(f), lf = s.lf;
  const t = f / 30;
  const P: PersonP[] = [];
  const carts: CartP[] = [];
  const K: CarP[] = [];

  // Parked customer cars in Z3 lot at z=11.4 & z=16.0 + highway car at x=16.8
  const hwyN = 0 + ((f * 0.24) % 16);
  K.push(
    {p: [ 7.2, 0, 12.6], ry: Math.PI / 2, col: '#2f5d80'},
    {p: [10.0, 0, 12.6], ry: Math.PI / 2, col: '#a83e30'},
    {p: [12.8, 0, 12.6], ry: Math.PI / 2, col: '#4a6e54'},
    {p: [ 7.2, 0, 17.2], ry: Math.PI / 2, col: '#c49422'},
    {p: [10.0, 0, 17.2], ry: Math.PI / 2, col: '#5c6674'},
    {p: [12.8, 0, 17.2], ry: Math.PI / 2, col: '#52627a'},
    {p: [16.8, 0, hwyN], ry: 0,           col: '#c29828'},
  );

  // =========================================================================
  // 1. Z1 EXEC OFFICE: FOUNDER (magee) & CEO (preacher)
  // Section 16.2 loop override: final 0.5s holds IDENTICAL pose to Frame 0 (palm raised, CEO worried pale)!
  // =========================================================================
  const LOOP_SEEDS: Record<number, number> = {
    1600: 239.86, 1601: 239.84, 1602: 239.82, 1603: 43.76, 1604: 43.74,
    1605: 232.22, 1606: 232.20, 1607: 106.52, 1608: 187.86, 1609: 125.00,
    1610: 124.98, 1611: 124.96, 1612: 124.94, 1613: 187.76, 1614: 187.74,
    1615: 62.06,  1616: 250.54,
  };
  const loopHold = t >= 52.00;
  const hookFrame0 = t < 0.72;
  const matchPose = f <= 1 || loopHold;
  const matchSeed = f <= 1 ? 1.0 : LOOP_SEEDS[f] ?? (loopHold ? 62.06 : undefined);

  const founderAct = (hookFrame0 || loopHold)
    ? {act: (matchPose ? 'shrug' : 'point') as 'shrug' | 'point', expr: 'smirk' as const, talk: (f >= 2 && hookFrame0), lf: matchPose ? 12 : undefined, seed: matchSeed}
    : (t < 4.6)
      ? {act: 'present' as const, expr: 'smirk' as const, talk: false}
      : {act: ((Math.floor(f / 26) % 2) ? 'think' : 'idle') as 'think' | 'idle', expr: 'smirk' as const, talk: false};

  P.push({
    who: 'magee',
    costume: FOUNDER_COSTUME,
    p: [-0.58, 0, -5.45],
    view: 'front',
    ...founderAct,
    gaze: [0.58, 1.15, -5.40],
  });

  const ceoState = (t < 0.72 || loopHold)
    ? {act: 'shrug' as const, expr: 'worried' as const, face: 'pale', sweat: false, lf: matchPose ? 12 : undefined, seed: matchSeed}
    : (t < 4.8)
      ? {act: 'panic' as const, expr: 'angry' as const, face: 'purple', sweat: true}
      : (t >= 22.0 && t < 24.2)
        ? seq(lf, [[0, 'slump', 'worried', 'purple'], [28, 'tired', 'worried', 'pale']])
        : {act: ((Math.floor(f / 28) % 2) ? 'think' : 'shrug') as 'think' | 'shrug', expr: 'worried' as const, face: undefined, sweat: false};

  P.push({
    who: 'preacher',
    costume: CEO_COSTUME,
    p: [0.58, 0, -5.40],
    view: 'front',
    ...ceoState,
    gaze: [-0.58, 1.15, -5.45],
  });

  // =========================================================================
  // 2. Z2 FOOD COURT: GUS (youngman) + QUEUE EXTRAS (on Z2 z=+1.8..+6.8)
  // =========================================================================
  P.push({
    who: 'youngman',
    costume: GUS_COSTUME,
    p: [0.0, 0, 2.50],
    view: 'front',
    act: (Math.floor(f / 24) % 2) ? 'present' : 'idle',
    expr: 'happy',
    gaze: [0, 1.1, 4.7],
  });
  const qBob = Math.sin(f * 0.08) * 0.16;
  P.push({who: 'woman',   p: [-2.45, 0, 4.45 + qBob], view: 'front', act: 'walk',   expr: 'happy',   bg: true, gaze: [0, 1.1, 3.15]});
  P.push({who: 'grandma', p: [-3.15, 0, 5.35 - qBob], view: 'front', act: 'bounce', expr: 'neutral', bg: true, gaze: [0, 1.1, 3.15]});
  P.push({who: 'kid',     p: [ 2.85, 0, 4.70 + qBob], view: 'front', act: 'bounce', expr: 'happy',   bg: true, gaze: [0, 1.1, 3.15]});

  // =========================================================================
  // 3. Z3 ENTRANCE QUEUE & WHISPERING STAFF (well clear of parked cars z=7.6!)
  // =========================================================================
  const staffX = 7.4 + Math.sin(f * 0.05) * 0.5;
  P.push({who: 'goldman', costume: {hat: 'none', main: '#385270', second: '#dcd6c6', apron: false}, p: [staffX, 0, 5.2], view: 'front', act: 'walk', expr: 'neutral', bg: true, gaze: [9.4, 1.5, 3.4]});
  // Packed line outside Z3 warehouse door for K21 aerial shot (cleanly south at z=1.6..2.1 -> never straddles Z1 near plane!)
  [7.2, 8.2, 10.6, 11.4, 12.2].forEach((lx, i) => {
    P.push({
      who: (['woman', 'grandma', 'kid', 'rancher', 'shopper'][i % 5]) as any,
      p: [lx, 0, 1.6 + (i % 2) * 0.5 + Math.sin(f * 0.06 + i) * 0.08],
      view: 'front',
      act: (Math.floor((f + i * 7) / 22) % 2) ? 'bounce' : 'walk',
      expr: 'happy',
      bg: true,
      gaze: [10.8, 1.2, -0.8],
    });
  });

  // =========================================================================
  // 4. Z4 RIVAL STOREFRONT: RIVAL MANAGER + WALKING SHOPPERS
  // =========================================================================
  P.push({
    who: 'shopper2',
    costume: RIVAL_COSTUME,
    p: [22.0, 0, 6.2],
    view: 'front',
    act: (Math.floor(f / 20) % 2) ? 'wave' : 'shrug',
    expr: 'smirk',
    sweat: true,
    gaze: [19.6, 1.1, 6.2],
  });
  // Shoppers walking past Rival Store cleanly at x=20.0 & 24.4, z=4.6..5.4 (clear of booth 20.6..23.4!)
  P.push({who: 'woman',   p: [24.4, 0, 4.6 + ((f * 0.018) % 0.7)], view: 'front', act: 'walk', expr: 'neutral', bg: true, gaze: [24.4, 1.1, 7.5]});
  P.push({who: 'rancher', p: [20.0, 0, 4.7 + ((f * 0.016) % 0.7)], view: 'front', act: 'walk', expr: 'neutral', bg: true, gaze: [20.0, 1.1, 7.5]});

  // =========================================================================
  // 5. MAYA ('youngwoman') + CART ('carts[0]') CONTINUOUS STORY ARC (visible from 5.2s!)
  // =========================================================================
  let mayaX = -1.15;
  let mayaZ = 2.05;
  let mayaDir: 1 | -1 = 1;
  let mayaView: 'side' | 'front' | 'back' = 'front';
  let mayaAct: PersonP['act'] = 'present';
  let mayaExpr: PersonP['expr'] = 'happy';
  let cartX = -2.05;
  let cartZ = 2.15;
  let cartRot = 0;
  let holdingCart = false;
  let walking = false;
  let cartFill = 0;

  if (t < 11.5) {
    // Stage mayaZ2 (5.2s - 11.5s): Maya at Food Court queue paying coins, taking hot dog with empty cart beside her
    mayaX = -1.15; mayaZ = 4.25;
    mayaAct = t < 7.2 ? 'present' : (Math.floor(f / 24) % 2 ? 'idle' : 'bounce');
    cartX = -2.05; cartZ = 4.35; cartFill = 0;
  } else if (t < 22.8) {
    mayaX = -1.15; mayaZ = 4.25;
    mayaAct = (Math.floor(f / 24) % 2 ? 'idle' : 'bounce');
    cartX = -2.05; cartZ = 4.35; cartFill = 0;
  } else if (t < 26.2) {
    // Stage Z3 Fakeout (23.5 - 25.6s): Maya walks toward Z3 entrance pushing EMPTY cart (cleanly in front of plinths z=3.4)
    mayaX = lerp(8.6, 11.4, (t - 23.2) / 2.6);
    mayaZ = 4.60;
    mayaView = 'side'; mayaDir = 1; mayaAct = 'push'; walking = true;
    cartX = mayaX + 0.78; cartZ = mayaZ; cartRot = 0; holdingCart = true; cartFill = 0;
  } else if (t < 39.2) {
    // Stage Z6 Flip (27.3 - 39.2s): Maya walks into Z6 aisle, cart grows to 3-5 items by 31s!
    mayaX = lerp(0.5, 5.2, (t - 27.3) / 10.5);
    mayaZ = -14.6;
    mayaView = 'side'; mayaDir = 1; mayaAct = t < 35.0 ? 'push' : 'bounce'; walking = t < 35.0;
    cartX = mayaX + 0.78; cartZ = mayaZ; cartRot = 0; holdingCart = true;
    cartFill = t < 29.5 ? 0.15 : t < 31.0 ? 0.55 : 0.72;
  } else if (t < 43.12) {
    // Stage Z6 Reveal Cart Fill (39.5 - 43.12s): Maya pushes west along Z6 as items drop in -> overflowing!
    mayaX = lerp(2.2, 0.6, (t - 39.5) / 3.6);
    mayaZ = -14.6;
    mayaView = 'side'; mayaDir = -1; mayaAct = 'push'; walking = true;
    cartX = mayaX - 0.78; cartZ = mayaZ; cartRot = Math.PI; holdingCart = true;
    cartFill = 1.0;
  } else if (t < 49.0) {
    // Stage Z8 Checkout (43.12 - 49.0s): Maya shocked at receipt (45.5s) -> smug (47.5s)
    mayaX = -9.4;
    mayaZ = lerp(-3.8, -0.2, Math.min(1, (t - 43.12) / 1.4));
    walking = t < 44.4;
    mayaView = 'front'; mayaDir = 1;
    mayaAct = walking ? 'push' : (t < 47.0 ? 'shrug' : 'proud');
    mayaExpr = t < 45.2 ? 'happy' : (t < 47.2 ? 'surprised' : 'wink');
    cartX = -8.45; cartZ = -0.55; cartRot = 0; holdingCart = false; cartFill = 1.0;
  } else {
    // Stage Z8 Exit (49.0 - 53.5s): Maya walks out EXIT holding her hot dog cleanly clear of cart0!
    mayaX = lerp(-9.4, -5.8, Math.min(1, (t - 49.0) / 2.2));
    mayaZ = lerp(-0.2, 0.8, Math.min(1, (t - 49.0) / 2.2));
    walking = t < 51.4;
    mayaView = 'side'; mayaDir = 1;
    mayaAct = walking ? 'walk' : 'proud';
    mayaExpr = 'happy';
    cartX = -8.45; cartZ = -0.55; cartRot = 0; holdingCart = false; cartFill = 1.0;
  }

  carts.push({
    p: [cartX, 0, cartZ],
    ry: cartRot,
    fill: cartFill,
    spin: f * (walking ? 0.14 : 0),
    sc: 1.0,
  });

  P.push({
    who: 'youngwoman',
    costume: MAYA_COSTUME,
    p: [mayaX, 0, mayaZ],
    view: mayaView,
    dir: mayaDir,
    act: mayaAct,
    expr: mayaExpr,
    hold: holdingCart ? {p: [cartX, 0, cartZ], ry: cartRot, sc: 1.0, id: 0, k: 1} : undefined,
    gaze: [cartX, 0.9, cartZ],
  });

  // =========================================================================
  // 6. Z6 AISLE CROWD EXTRAS (>=5 holding phones during "$1.50?!") + Z8 CASHIER
  // =========================================================================
  const aisWalk = -0.5 + ((f * 0.04) % 9.5);
  P.push({who: 'shopper', p: [aisWalk, 0, -18.2], view: 'side', dir: 1, act: 'walk', expr: 'happy', bg: true, gaze: [5.2, 1.8, -18.8]});
  [
    [1.4, -16.4], [2.4, -16.4], [5.8, -16.4], [7.8, -16.4], [10.2, -16.4],
  ].forEach(([cx, cz], i) => {
    P.push({
      who: (['man', 'woman', 'rancher', 'shopper', 'grandma'][i]) as any,
      costume: {hat: 'none', apron: false},
      p: [cx + Math.sin(f * 0.04 + i) * 0.12, 0, cz],
      view: 'front',
      act: (Math.floor((f + i * 5) / 22) % 2) ? 'present' : 'talk',
      expr: 'surprised',
      bg: true,
      gaze: [mayaX, 1.1, mayaZ],
    });
  });

  // Z8 Cashier
  P.push({
    who: 'cop',
    costume: {hat: 'cap', hatCol: '#235a3f', main: '#235a3f', second: '#e2dcca', apron: true},
    p: [-8.8, 0, -2.35],
    view: 'front',
    act: (Math.floor(f / 26) % 2) ? 'present' : 'idle',
    expr: 'happy',
    bg: true,
    gaze: [-7.4, 0.9, -1.55],
  });

  return {
    people: P,
    carts,
    extra: [],
    cars: K,
    meters: [],
    things: {} as Things,
    clock: f / 30,
    nStoryCars: 2,
  };
}
