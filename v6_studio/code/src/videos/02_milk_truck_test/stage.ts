import {TOTAL, shotAt} from '../../engine/core/clock';
import {autoGaze} from '../../engine/core/staging';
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

export function stage(f: number): Stage {
  const s = shotAt(f);
  const lf = s.lf;
  const P: PersonP[] = [];
  const K: CarP[] = [];
  const Mt: MeterP[] = [];
  const things: Things = {};

  switch (s.name) {
    case 'hook': {
      // Milk truck (white) rolling east on LANE_W (z=14.4) while Magee watches from sidewalk (z=7.2)
      const carX = -10 + (lf / 120) * 14;
      K.push({p: [carX, 0, 14.4], ry: Math.PI / 2, col: '#f2ead6', spin: lf * 0.25, driver: '#2a4a6a'});
      P.push({
        who: 'magee',
        p: [-2.0, 0, 7.2],
        ...seq(lf, [[0, 'idle', 'surprised'], [55, 'think', 'happy'], [85, 'present', 'proud']]),
        gaze: 'cam',
      });
      if (lf >= 65) things.bulb = {p: [-2.0, 2.35, 7.2], k: Math.min(1, (lf - 65) / 12)};
      break;
    }
    case 'chaos': {
      // Two cars swerving toward center (z=12.6 and z=13.5)
      const t = lf / 120;
      K.push({p: [-10 + t * 8, 0, 12.6], ry: Math.PI / 2, col: '#b2391f', spin: lf * 0.3, driver: '#5a3a2a'});
      K.push({p: [10 - t * 8, 0, 13.6], ry: -Math.PI / 2, col: '#2f5f7a', spin: lf * 0.3, driver: '#8a5a32'});
      P.push({who: 'woman', p: [-1.8, 0, 7.3], act: 'shrug', expr: 'shock', gaze: 'cam'});
      P.push({who: 'cop', p: [1.2, 0, 7.4], act: 'cross', expr: 'worried', gaze: 'cam'});
      break;
    }
    case 'paint': {
      // Magee on sidewalk edge pointing/presenting the fresh white center stripe
      K.push({p: [8.5, 0, 9.45], ry: Math.PI, col: '#3f6a4a'});
      P.push({
        who: 'magee',
        p: [0.0, 0, 7.6],
        ...seq(lf, [[0, 'present', 'proud'], [60, 'cheer', 'grin']]),
        gaze: 'cam',
      });
      P.push({who: 'kid', p: [-2.2, 0, 7.1], act: 'idle', expr: 'happy', gaze: 'cam'});
      break;
    }
    case 'laugh': {
      // Sunset: goldman & cop laughing at Magee on sidewalk
      K.push({p: [-7.5, 0, 9.45], ry: Math.PI, col: '#241726'});
      P.push({who: 'goldman', p: [0.4, 0, 7.3], ...seq(lf, [[0, 'talk', 'smug'], [60, 'point', 'grin']]), gaze: 'cam'});
      P.push({who: 'cop', p: [2.0, 0, 7.4], act: 'idle', expr: 'smirk', gaze: 'cam'});
      P.push({who: 'magee', p: [-1.4, 0, 7.3], act: 'idle', expr: 'sad', gaze: 'cam'});
      break;
    }
    case 'payoff': {
      // Two cars passing cleanly on opposite sides of the white center line (z=10.8 and z=15.6)
      const t = lf / 120;
      K.push({p: [-11 + t * 22, 0, 10.8], ry: Math.PI / 2, col: '#d0532f', spin: lf * 0.32, driver: '#8a5a32'});
      K.push({p: [11 - t * 22, 0, 15.6], ry: -Math.PI / 2, col: '#2a5f9a', spin: lf * 0.32, driver: '#5a3a2a'});
      P.push({who: 'magee', p: [0.0, 0, 7.3], act: 'cheer', expr: 'proud', gaze: 'cam'});
      break;
    }
  }

  autoGaze(P, Mt);
  return {
    people: P,
    carts: [],
    extra: [],
    cars: K,
    meters: Mt,
    things,
    clock: 9 + (f / 30) * 0.5,
    nStoryCars: K.length,
  };
}
