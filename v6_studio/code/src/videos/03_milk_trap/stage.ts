import {TOTAL, shotAt, type V3} from '../../engine/core/clock';
import {autoGaze} from '../../engine/core/staging';
import {PersonP, seq} from '../../engine/chars/rig';
import type {CarP, MeterP, Things} from '../../engine/kits/downtown/street';
import type {CartP} from '../../engine/kits/grocery/store';
export {TOTAL, shotAt};
export type Stage = {people: PersonP[]; carts: CartP[]; extra: string[]; cars: CarP[]; meters: MeterP[]; things: Things; clock: number; nStoryCars: number};

const lerp = (a: number, b: number, t: number) => a + (b - a) * Math.max(0, Math.min(1, t));

export function stage(f: number): Stage {
  const s = shotAt(f), lf = s.lf, t = lf / 30;
  const P: PersonP[] = [], C: CartP[] = [], K: CarP[] = [], Mt: MeterP[] = [];
  K.push({p: [6.75, 0, 9.45], ry: Math.PI, col: '#2f4f6a'}, {p: [-6.75, 0, 9.45], ry: Math.PI, col: '#a8443a'});

  switch (s.name) {
    case 'hook': {
      // Mid-action pushing overflowing cart across open center lobby toward exit (+x/+z 3/4 profile)
      const x = lerp(-0.5, 0.25, t / 5.5), z = lerp(-1.2, 0.4, t / 5.5);
      const cp: V3 = [x + 0.1, 0, z + 0.78];
      P.push({
        who: 'youngman', p: [x, 0, z],
        ...seq(lf, [[0, 'push', 'worried'], [110, 'push', 'surprised']]),
        hold: {p: cp, ry: Math.PI / 2, sc: 1.0, id: 0, k: 1}, gaze: 'cam',
      });
      P.push({who: 'goldman', p: [-1.1, 0, -0.8], act: 'cross', expr: 'smug'});
      P.push({who: 'woman', p: [0.5, 0, -5.8], act: 'idle', expr: 'surprised'});
      C.push({p: cp, ry: Math.PI / 2, fill: 1.0, sc: 1.0, spin: t * 3});
      break;
    }
    case 'loop': {
      const z = lerp(7.2, 5.4, t / 3.8);
      P.push({who: 'youngman', p: [-0.2, 0, z], ...seq(lf, [[0, 'walk', 'happy'], [55, 'walk', 'neutral']])});
      P.push({who: 'grandma', p: [1.5, 0, 6.4], act: 'idle', expr: 'happy'});
      P.push({who: 'shopper', p: [-1.5, 0, 6.6], act: 'idle', expr: 'neutral'});
      break;
    }
    case 'doors': {
      const z = lerp(3.4, 1.8, t / 2.8);
      P.push({who: 'youngman', p: [0.25, 0, z], ...seq(lf, [[0, 'walk', 'surprised'], [40, 'idle', 'happy']])});
      P.push({who: 'goldman', p: [-0.65, 0, 2.0], act: 'point', expr: 'smirk'});
      C.push({p: [1.05, 0, 1.8], ry: 0, fill: 0, sc: 1.0});
      break;
    }
    case 'cart': {
      // Open front lobby: goldman on left (-x) presents monster cart while youngman grips bar
      const z = lerp(-0.4, -1.3, t / 5.2);
      const cp: V3 = [0.25, 0, z - 0.78];
      P.push({
        who: 'youngman', p: [0.25, 0, z],
        ...seq(lf, [[0, 'push', 'surprised'], [70, 'push', 'worried']]),
        hold: {p: cp, ry: -Math.PI / 2, sc: 1.0, id: 0, k: 1}, gaze: cp,
      });
      P.push({who: 'goldman', p: [-0.85, 0, -0.8], act: 'talk', expr: 'smug'});
      P.push({who: 'woman', p: [-2.4, 0, -0.4], act: 'idle', expr: 'happy'});
      C.push({p: cp, ry: -Math.PI / 2, fill: 0.0, sc: 1.0, spin: t * 3});
      break;
    }
    case 'empty': {
      // Center aisle walking north (-z), camera ahead looking from z=-9 so face + empty cart show cleanly
      const z = lerp(-2.8, -5.2, t / 3.9);
      const cp: V3 = [0.0, 0, z - 0.78];
      P.push({
        who: 'youngman', p: [0.0, 0, z],
        ...seq(lf, [[0, 'push', 'worried'], [55, 'push', 'smirk']]),
        hold: {p: cp, ry: -Math.PI / 2, sc: 1.0, id: 0, k: 1}, gaze: 'cam',
      });
      P.push({who: 'shopper', p: [0.55, 0, -8.2], act: 'idle', expr: 'neutral'});
      P.push({who: 'grandma', p: [-0.55, 0, -9.8], act: 'idle', expr: 'happy'});
      C.push({p: cp, ry: -Math.PI / 2, fill: lerp(0.15, 0.45, t / 3.8), sc: 1.0, spin: t * 3});
      break;
    }
    case 'milk': {
      // Open back corridor behind center shelves (z=-13.0), shopper2 slightly closer in z so neither hides behind the other
      P.push({who: 'youngman', p: [0.0, 0, -13.0], ...seq(lf, [[0, 'point', 'surprised'], [55, 'tired', 'tired']]), gaze: [-2.0, 1.0, -13.5]});
      P.push({who: 'shopper2', p: [-1.1, 0, -12.3], act: 'idle', expr: 'neutral'});
      C.push({p: [0.55, 0, -12.5], ry: Math.PI, fill: 0.55, sc: 1.0});
      break;
    }
    case 'aisle': {
      // Center aisle walking south (+z) with both hands locked to cart bar
      const z = lerp(-9.4, -5.6, t / 5.8);
      const cp: V3 = [0.0, 0, z + 0.78];
      P.push({
        who: 'youngman', p: [0.0, 0, z],
        ...seq(lf, [[0, 'push', 'happy'], [80, 'push', 'happy']]),
        hold: {p: cp, ry: Math.PI / 2, sc: 1.0, id: 0, k: 1}, gaze: 'cam',
      });
      P.push({who: 'youngwoman', p: [-0.55, 0, -10.8], act: 'talk', expr: 'proud'});
      P.push({who: 'woman', p: [0.55, 0, -11.2], act: 'idle', expr: 'happy'});
      C.push({p: cp, ry: Math.PI / 2, fill: lerp(0.6, 0.82, t / 5.8), sc: 1.0, spin: t * 3});
      break;
    }
    case 'shelf': {
      P.push({who: 'youngman', p: [-0.35, 0, -6.2], ...seq(lf, [[0, 'slump', 'worried'], [85, 'point', 'surprised'], [175, 'talk', 'angry']])});
      P.push({who: 'preacher', p: [0.35, 0, -6.2], act: 'cross', expr: 'smug'});
      C.push({p: [0.2, 0, -4.9], ry: 0.2, fill: 0.85, sc: 1.0});
      break;
    }
    case 'checkout': {
      // Inside open lobby looking west across counter [-2.4, 1.6]; shopper2 moved behind ray so no FGBLOCK
      P.push({who: 'youngman', p: [-1.1, 0, 1.8], ...seq(lf, [[0, 'tired', 'tired'], [90, 'slump', 'sad']])});
      P.push({who: 'goldman', p: [-2.4, 0, 0.7], act: 'talk', expr: 'happy'});
      P.push({who: 'shopper2', p: [2.2, 0, 2.5], act: 'idle', expr: 'neutral'});
      C.push({p: [-0.8, 0, 2.5], ry: Math.PI / 2, fill: 1.0, sc: 1.0});
      break;
    }
    case 'aha': {
      // Tighter outdoor sidewalk group so nobody clips the frame edge
      P.push({who: 'youngman', p: [-0.25, 0, 6.2], ...seq(lf, [[0, 'shrug', 'sad'], [110, 'talk', 'neutral'], [240, 'point', 'proud'], [340, 'talk', 'wink']]), gaze: 'cam'});
      P.push({who: 'goldman', p: [0.55, 0, 5.5], act: 'cross', expr: 'smug'});
      P.push({who: 'grandma', p: [1.05, 0, 5.9], act: 'idle', expr: 'happy'});
      P.push({who: 'woman', p: [-1.0, 0, 5.9], act: 'idle', expr: 'surprised'});
      C.push({p: [0.65, 0, 6.5], ry: 0.4, fill: 1.0, sc: 1.0});
      break;
    }
  }
  autoGaze(P, Mt);
  return {people: P, carts: C, extra: [], cars: K, meters: Mt, things: {}, clock: 9 + f / 30 / 120, nStoryCars: K.length};
}
