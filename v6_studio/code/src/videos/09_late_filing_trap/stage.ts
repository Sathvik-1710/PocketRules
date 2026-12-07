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

const MAYA = roleLook('youngwoman');
const CLERK = roleLook('waiter', {hat: 'cap', hatCol: '#244b7a', main: '#2e4a70', apron: false});
const GUARD = roleLook('guard', {hat: 'none'});

export function stage(f: number): Stage {
  const t = f / 30;
  const P: PersonP[] = [];

  if (f < 596) {
    // Zone 1: Midnight curb beside dropbox & sidewalk sign, holding Form 1040 envelope
    // Planted X in front view so stationary poses never flip into single-leg side silhouette
    P.push({
      who: MAYA.who,
      costume: MAYA.costume,
      p: [-0.35, 0, 2.1],
      view: 'front',
      prop: 'envelope',
      ...seq(f, [
        [0, 'idle', 'worried'],
        [45, 'shrug', 'surprised'],
        [185, 'talk', 'worried', 'blush'],
        [340, 'slump', 'sad'],
        [440, 'tired', 'worried', 'pale'],
      ], 7),
      gaze: [0.95, 1.1, 3.2],
      seed: 1.0,
    });
    // Postal worker clearly visible right beside dropbox (foreground z=2.15 so never behind dropbox & clear of right 15% SafeZone)
    P.push({
      who: CLERK.who,
      costume: CLERK.costume,
      p: [2.35, 0, 2.15],
      view: 'front',
      ...seq(f, [
        [0, 'point', 'neutral'],
        [240, 'idle', 'smug'],
      ], 6),
      gaze: [1.55, 1.1, 2.2],
      seed: 2.4,
    });
  } else if (f < 1018) {
    // Zone 2: Marble Courthouse Hall with Bronze Balance Scale
    P.push({
      who: MAYA.who,
      costume: MAYA.costume,
      p: [10.35, 0, -9.8],
      view: 'front',
      prop: 'envelope',
      ...seq(Math.max(0, f - 596), [
        [0, 'slump', 'worried', 'pale'],
        [180, 'idle', 'smirk'],
        [320, 'shrug', 'surprised', 'pale'],
      ], 7),
      gaze: [12.0, 1.4, -10.8],
      seed: 1.0,
    });
    P.push({
      who: GUARD.who,
      costume: GUARD.costume,
      p: [13.65, 0, -9.8],
      view: 'front',
      act: 'point',
      expr: 'smug',
      gaze: [12.0, 1.3, -10.8],
      seed: 4.1,
    });
  } else if (f < 1488) {
    // Zone 3: IRS Dual-Clock X-Ray Vault — Maya centered between twin bars & OUT of right 15% Shorts safe zone
    P.push({
      who: MAYA.who,
      costume: MAYA.costume,
      p: [-12.0, 0, -9.2],
      view: 'front',
      prop: 'envelope',
      ...seq(Math.max(0, f - 1018), [
        [0, 'cheer', 'surprised'],
        [120, 'talk', 'proud'],
        [250, 'point', 'smug'],
      ], 6),
      gaze: [-11.8, 2.2, -13.2],
      seed: 1.0,
    });
  } else {
    // Zone 4 -> Loop Seam back to Zone 1 Frame 0 exact pose & coords
    const endBlend = f >= TOTAL - 24;
    P.push({
      who: MAYA.who,
      costume: MAYA.costume,
      p: [-0.35, 0, 2.1],
      view: 'front',
      prop: 'envelope',
      ...(endBlend
        ? {act: 'idle' as const, expr: 'worried' as const}
        : seq(Math.max(0, f - 1488), [
            [0, 'cheer', 'happy'],
            [90, 'point', 'proud'],
            [170, 'idle', 'worried'],
          ], 7)),
      gaze: [0.95, 1.1, 3.2],
      seed: 1.0,
    });
    P.push({
      who: CLERK.who,
      costume: CLERK.costume,
      p: [2.35, 0, 2.15],
      view: 'front',
      act: 'point',
      expr: 'neutral',
      gaze: [1.55, 1.1, 2.2],
      seed: 2.4,
    });
  }

  // Living background pedestrians strictly clear of hero pedestals & facades
  const bgWalk1 = -3.2 + ((t * 0.45) % 6.4);
  const bgWalk2 = 3.2 - ((t * 0.38) % 6.4);
  P.push(
    {who: 'shopper', p: [bgWalk1, 0, -0.5], act: 'walk', expr: 'neutral', pace: 1.1, bg: true, seed: 3.1},
    {who: 'shopper2', p: [bgWalk2, 0, -1.0], act: 'walk', expr: 'neutral', pace: 1.0, bg: true, seed: 5.2},
    {who: 'youngman', p: [-14.8, 0, -12.6 + Math.cos(t * 0.4) * 0.6], act: 'idle', expr: 'neutral', bg: true, seed: 9.0}
  );

  return {
    people: P,
    carts: [],
    extra: [],
    cars: [],
    meters: [],
    things: {},
    clock: 23.6 + t * 0.008,
    nStoryCars: 3,
  };
}
