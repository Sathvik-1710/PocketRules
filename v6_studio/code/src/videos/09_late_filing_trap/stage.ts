import {TOTAL, shotAt, type V3} from '../../engine/core/clock';
import {PersonP, seq} from '../../engine/chars/rig';
import {roleLook} from '../../engine/chars/charparts';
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

const MAYA = roleLook('youngwoman' as any, {hat: 'none', main: '#387d7a', accent: '#c48e1a'});
const CLERK = roleLook('waiter', {hat: 'cap', hatCol: '#244b7a', main: '#2e4a70', apron: false});
const GUARD = roleLook('guard', {hat: 'none'});

export function stage(f: number): Stage {
  const s = shotAt(f);
  const t = f / 30;
  const P: PersonP[] = [];

  // Protagonist Maya seamlessly loops from golden resolution back onto Frame 0 curb stance
  if (f < 596) {
    // Zone 1: Midnight curb beside dropbox, clutching tax envelope & worrying
    const mx = t < 6.0 ? -0.55 : -0.45 + Math.sin(t * 0.6) * 0.25;
    P.push({
      who: 'youngwoman',
      costume: MAYA.costume,
      p: [mx, 0, 2.0],
      ...seq(f, [
        [0, 'idle', 'worried', undefined],
        [45, 'think', 'surprised', undefined],
        [185, 'shrug', 'worried', 'blush'],
        [340, 'talk', 'sad', undefined],
        [440, 'slump', 'worried', 'pale'],
      ], 7),
      gaze: [1.55, 1.1, 2.05],
      seed: 1.0,
    });
    // Postal worker dropping late-night mail at steps behind (scale reference!)
    P.push({
      who: CLERK.who,
      costume: CLERK.costume,
      p: [2.4, 0, 0.2],
      ...seq(f, [
        [0, 'point', 'neutral'],
        [240, 'idle', 'smug'],
      ], 6),
      gaze: [-0.55, 1.0, 2.0],
      seed: 2.4,
    });
  } else if (f < 1018) {
    // Zone 2: Marble Ledger Hall (Maya realizing 5% vs 0.5% weight difference)
    P.push({
      who: 'youngwoman',
      costume: MAYA.costume,
      p: [10.4, 0, -9.2],
      ...seq(Math.max(0, f - 596), [
        [0, 'think', 'worried', 'pale'],
        [180, 'idle', 'smirk', undefined],
        [320, 'panic', 'surprised', 'pale'],
      ], 7),
      gaze: [12.0, 1.4, -10.8],
      seed: 1.0,
    });
    P.push({
      who: GUARD.who,
      costume: GUARD.costume,
      p: [13.8, 0, -9.5],
      act: 'point',
      expr: 'smug',
      gaze: [12.0, 1.3, -10.8],
      seed: 4.1,
    });
  } else if (f < 1488) {
    // Zone 3: Dual-Clock X-Ray Vault reveal (cold analytical realization)
    P.push({
      who: 'youngwoman',
      costume: MAYA.costume,
      p: [-10.2, 0, -9.4],
      ...seq(Math.max(0, f - 1018), [
        [0, 'eureka', 'surprised'],
        [120, 'present', 'proud'],
        [250, 'point', 'smug'],
      ], 6),
      gaze: [-12.0, 1.5, -12.0],
      seed: 1.0,
    });
  } else {
    // Zone 4 -> Loop Seam back to Zone 1 Frame 0 stance (same curb coords & neutral worried->thought transition)
    const endBlend = f >= TOTAL - 18;
    P.push({
      who: 'youngwoman',
      costume: MAYA.costume,
      p: [endBlend ? -0.55 : -0.45, 0, 2.0],
      ...(endBlend
        ? {act: 'idle' as const, expr: 'worried' as const}
        : seq(Math.max(0, f - 1488), [
            [0, 'eureka', 'happy'],
            [90, 'present', 'proud'],
            [170, 'idle', 'worried'],
          ], 7)),
      gaze: [1.55, 1.1, 2.05],
      seed: 1.0,
    });
    P.push({
      who: CLERK.who,
      costume: CLERK.costume,
      p: [2.4, 0, 0.2],
      act: 'point',
      expr: 'neutral',
      gaze: [-0.55, 1.0, 2.0],
      seed: 2.4,
    });
  }

  // Living background pedestrians (bg: true) strictly behind hero sightlines & clear of solids (Lively World Gate >= 3)
  const bgWalk1 = -4.0 + ((t * 0.45) % 8.0);
  const bgWalk2 = 4.0 - ((t * 0.38) % 8.0);
  P.push(
    {who: 'shopper', p: [bgWalk1, 0, -0.4], act: 'walk', expr: 'neutral', pace: 1.1, bg: true, seed: 3.1},
    {who: 'shopper2', p: [bgWalk2, 0, -0.9], act: 'walk', expr: 'neutral', pace: 1.0, bg: true, seed: 5.2},
    {who: 'grandma', p: [14.6, 0, -13.0 + Math.sin(t * 0.4) * 0.7], act: 'walk', expr: 'neutral', pace: 0.9, bg: true, seed: 7.4},
    {who: 'youngman', p: [-14.8, 0, -13.6 + Math.cos(t * 0.4) * 0.8], act: 'idle', expr: 'neutral', bg: true, seed: 9.0}
  );

  return {
    people: P,
    carts: [],
    extra: [],
    cars: [],
    meters: [],
    things: {},
    clock: 23.6 + t * 0.008,
    nStoryCars: 2,
  };
}
