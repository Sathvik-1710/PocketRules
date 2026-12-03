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
      const z = lerp(-3.6, -2.5, t / 5.5);
      const ry = 0.35, cp: V3 = [Math.sin(ry) * 0.78, 0, z + Math.cos(ry) * 0.78]; P.push({who: 'youngman', p: [0.0, 0, z], ry, ...seq(lf, [[0, 'push', 'worried'], [65, 'slump', 'worried']]), hold: {p: cp, ry: ry - Math.PI / 2, sc: 1.0, id: 0, k: lf < 65 ? 1 : 0}, gaze: 'cam'});
      P.push({who: 'goldman', p: [0.22, 0, -7.2], ry: -0.2, act: 'cross', expr: 'smug'});
      P.push({who: 'woman', p: [0.5, 0, -8.8], ry: -0.2, act: 'idle', expr: 'surprised'});
      C.push({p: cp, ry: ry - Math.PI / 2, fill: 1.0, sc: 1.0, spin: t * 3});
      break;
    }
    case 'loop': {
      const z = lerp(7.2, 5.4, t / 3.8);
      P.push({who: 'youngman', p: [-0.2, 0, z], ry: Math.PI, ...seq(lf, [[0, 'walk', 'happy'], [55, 'walk', 'neutral']])});
      P.push({who: 'grandma', p: [2.2, 0, 6.4], ry: -1.1, act: 'idle', expr: 'happy'});
      P.push({who: 'shopper', p: [-2.1, 0, 6.6], ry: 0.9, act: 'idle', expr: 'neutral'});
      break;
    }
    case 'doors': {
      const z = lerp(3.4, 1.8, t / 2.8);
      P.push({who: 'youngman', p: [0.0, 0, z], ry: Math.PI, ...seq(lf, [[0, 'walk', 'surprised'], [40, 'idle', 'happy']])});
      P.push({who: 'goldman', p: [-1.4, 0, 2.2], ry: 1.1, act: 'point', expr: 'smirk'});
      C.push({p: [1.3, 0, 2.0], ry: 0, fill: 0, sc: 1.2});
      break;
    }
    case 'cart': {
      const z = lerp(1.2, -0.4, t / 5.2);
      const sc = lerp(1.0, 1.28, t / 3.5);
      P.push({who: 'youngman', p: [0.1, 0, z], ry: Math.PI, ...seq(lf, [[0, 'push', 'surprised'], [70, 'push', 'worried']])});
      P.push({who: 'goldman', p: [-1.4, 0, 0.5], ry: 1.2, act: 'talk', expr: 'smug'});
      P.push({who: 'woman', p: [2.2, 0, -0.2], ry: -1.1, act: 'idle', expr: 'happy'});
      C.push({p: [0.1, 0, z - 0.78], ry: -Math.PI / 2, fill: 0.0, sc, spin: t * 3});
      break;
    }
    case 'empty': {
      const z = lerp(-2.6, -4.6, t / 3.9);
      P.push({who: 'youngman', p: [0.0, 0, z], ry: Math.PI, ...seq(lf, [[0, 'push', 'worried'], [55, 'push', 'smirk']])});
      P.push({who: 'shopper', p: [0.45, 0, -7.8], ry: -0.3, act: 'idle', expr: 'neutral'});
      P.push({who: 'grandma', p: [-0.45, 0, -9.6], ry: 0.4, act: 'idle', expr: 'happy'});
      C.push({p: [0.0, 0, z - 0.78], ry: -Math.PI / 2, fill: lerp(0.15, 0.45, t / 3.8), sc: 1.22, spin: t * 3});
      break;
    }
    case 'milk': {
      P.push({who: 'youngman', p: [-0.2, 0, -12.3], ry: Math.PI, ...seq(lf, [[0, 'point', 'surprised'], [55, 'tired', 'tired']])});
      P.push({who: 'shopper2', p: [1.6, 0, -12.2], ry: -1.2, act: 'idle', expr: 'neutral'});
      C.push({p: [0.65, 0, -12.0], ry: 0.3, fill: 0.55, sc: 1.2});
      break;
    }
    case 'aisle': {
      const z = lerp(-9.8, -6.2, t / 5.8);
      P.push({who: 'youngman', p: [0.0, 0, z], ry: 0, ...seq(lf, [[0, 'push', 'happy'], [80, 'push', 'happy']])});
      P.push({who: 'youngwoman', p: [-0.65, 0, -10.8], ry: 0.4, act: 'talk', expr: 'proud'});
      P.push({who: 'woman', p: [0.65, 0, -11.4], ry: -0.4, act: 'idle', expr: 'happy'});
      C.push({p: [0.0, 0, z + 0.78], ry: Math.PI / 2, fill: lerp(0.6, 0.82, t / 5.8), sc: 1.2, spin: t * 3});
      break;
    }
    case 'shelf': {
      P.push({who: 'youngman', p: [-0.55, 0, -5.6], ry: -Math.PI / 2, ...seq(lf, [[0, 'slump', 'worried'], [85, 'point', 'surprised'], [175, 'talk', 'angry']])});
      P.push({who: 'preacher', p: [0.6, 0, -5.6], ry: -0.5, act: 'cross', expr: 'smug'});
      C.push({p: [0.45, 0, -4.5], ry: 0.2, fill: 0.85, sc: 1.2});
      break;
    }
    case 'checkout': {
      P.push({who: 'youngman', p: [-2.2, 0, 2.55], ry: Math.PI, ...seq(lf, [[0, 'tired', 'tired'], [90, 'slump', 'sad']])});
      P.push({who: 'goldman', p: [-2.4, 0, 0.7], ry: 0, act: 'talk', expr: 'happy'});
      P.push({who: 'shopper2', p: [0.4, 0, 2.2], ry: -0.8, act: 'idle', expr: 'neutral'});
      C.push({p: [-1.1, 0, 2.4], ry: Math.PI / 2, fill: 1.0, sc: 1.2});
      break;
    }
    case 'aha': {
      P.push({who: 'youngman', p: [-0.3, 0, 6.3], ry: 0, ...seq(lf, [[0, 'shrug', 'sad'], [110, 'talk', 'neutral'], [240, 'point', 'proud'], [340, 'talk', 'wink']]), gaze: 'cam'});
      P.push({who: 'goldman', p: [0.85, 0, 5.2], ry: -0.3, act: 'cross', expr: 'smug'});
      P.push({who: 'grandma', p: [1.55, 0, 5.6], ry: -0.8, act: 'idle', expr: 'happy'});
      P.push({who: 'woman', p: [-1.65, 0, 5.6], ry: 0.8, act: 'idle', expr: 'surprised'});
      C.push({p: [0.75, 0, 6.5], ry: 0.4, fill: 1.0, sc: 1.2});
      break;
    }
  }
  autoGaze(P, Mt);
  return {people: P, carts: C, extra: [], cars: K, meters: Mt, things: {}, clock: 9 + f / 30 / 120, nStoryCars: K.length};
}