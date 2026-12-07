import {TOTAL, shotAt} from '../../engine/core/clock';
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

const HERO = roleLook('founder');

export function stage(f: number): Stage {
  const t = f / 30;
  const P: PersonP[] = [];

  if (f < 60) {
    // Hook: proud buyer flexing beside his shiny coupe on curb
    P.push({
      who: HERO.who,
      costume: HERO.costume,
      p: [-0.55, 0, 2.15],
      view: 'front',
      prop: 'bill',
      ...seq(f, [
        [0, 'flex', 'smug'],
        [14, 'point', 'proud'],
        [36, 'talk', 'proud'],
      ], 6),
      gaze: [0.5, 1.2, 3.0],
      seed: 1.0,
    });
  } else if (f < 224) {
    // Flip & Reveal: X-Ray vault showing cash outflow vs inflow on scale
    P.push({
      who: HERO.who,
      costume: HERO.costume,
      p: [-9.9, 0, -9.4],
      view: 'front',
      ...seq(Math.max(0, f - 60), [
        [0, 'shrug', 'worried'],
        [44, 'slump', 'sad', 'pale'],
        [86, 'point', 'surprised'],
        [124, 'cheer', 'proud'],
      ], 6),
      gaze: [-12.0, 1.5, -11.4],
      seed: 1.0,
    });
  } else {
    // Loop back into Frame 0 exact pose & framing
    const endBlend = f >= TOTAL - 16;
    P.push({
      who: HERO.who,
      costume: HERO.costume,
      p: [-0.55, 0, 2.15],
      view: 'front',
      prop: 'bill',
      ...(endBlend
        ? {act: 'flex' as const, expr: 'smug' as const}
        : seq(Math.max(0, f - 224), [
            [0, 'talk', 'proud'],
            [24, 'flex', 'smug'],
          ], 6)),
      gaze: [0.5, 1.2, 3.0],
      seed: 1.0,
    });
  }

  // Living background pedestrians clear of hero pedestals & vehicles
  const bgWalk1 = -3.4 + ((t * 0.75) % 6.8);
  const bgWalk2 = 3.4 - ((t * 0.65) % 6.8);
  P.push(
    {who: 'shopper', p: [bgWalk1, 0, -0.7], act: 'walk', expr: 'neutral', pace: 1.1, bg: true, seed: 2.1},
    {who: 'shopper2', p: [bgWalk2, 0, -1.2], act: 'walk', expr: 'neutral', pace: 1.0, bg: true, seed: 4.3},
    {who: 'woman', p: [-14.8, 0, -12.4 + Math.cos(t * 0.8) * 0.5], act: 'idle', expr: 'neutral', bg: true, seed: 7.7},
  );

  return {
    people: P,
    carts: [],
    extra: [],
    cars: [],
    meters: [],
    things: {},
    clock: 11.4 + t * 0.02,
    nStoryCars: 2,
  };
}
