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
  const P: PersonP[] = [], C: CartP[] = [], E: string[] = [], K: CarP[] = [], Mt: MeterP[] = [];
  K.push({p: [6.75, 0, 9.45], ry: Math.PI, col: '#2f4f6a'}, {p: [-6.75, 0, 9.45], ry: Math.PI, col: '#a8443a'});

  switch (s.name) {
    case 'hook': {
      // Wide open lobby: youngman pushes full cart left->right in crisp side profile while Goldman winks
      const x = lerp(-0.8, 1.5, t / 4.8);
      const cp: V3 = [x + 0.78, 0, 0.6];
      P.push({who: 'youngman', p: [x, 0, 0.6], ry: Math.PI / 2, act: 'push', expr: 'happy', hold: {p: cp, ry: 0, sc: 1.0, id: 0, k: 1}});
      P.push({who: 'goldman', p: [-0.45, 0, -0.7], ry: 0.2, ...seq(lf, [[0, 'talk', 'wink'], [65, 'cross', 'smirk']]), gaze: 'cam'});
      P.push({who: 'youngwoman', p: [1.65, 0, -0.8], ry: -0.2, act: 'walk', expr: 'happy'});
      C.push({p: cp, ry: 0, fill: 0.95, sc: 1.0, spin: t * 3.8});
      break;
    }
    case 'laugh': {
      // Wide open front lobby (z = -0.2): zero shelves anywhere nearby
      P.push({who: 'man', p: [-1.05, 0, -0.1], ry: 0.3, ...seq(lf, [[0, 'flex', 'smug'], [70, 'talk', 'happy']])});
      P.push({who: 'woman', p: [1.05, 0, -0.1], ry: -0.3, ...seq(lf, [[0, 'cross', 'angry'], [65, 'shrug', 'smirk']])});
      P.push({who: 'goldman', p: [0.0, 0, -1.1], ry: 0, ...seq(lf, [[0, 'idle', 'worried'], [85, 'slump', 'sad']])});
      C.push({p: [0.0, 0, -0.35], ry: 0.25, fill: 0, sc: 1.0});
      break;
    }
    case 'limit': {
      // Center open aisle (x = 0.0 strictly): shopper walks tired toward camera
      const z = lerp(-7.8, -4.4, t / 6.5);
      P.push({who: 'shopper', p: [0.0, 0, z], ry: 0.0, ...seq(lf, [[0, 'tiredWalk', 'tired'], [100, 'slump', 'sad']])});
      P.push({who: 'grandma', p: [-0.35, 0, -9.2], ry: 0.1, act: 'tired', expr: 'tired'});
      break;
    }
    case 'idea': {
      // Wide open right-lobby (x = 0.6, z = -0.3): zero counter, zero shelves!
      P.push({who: 'goldman', p: [0.55, 0, -0.3], ry: 0.15, ...seq(lf, [[0, 'idle', 'neutral'], [50, 'point', 'surprised'], [105, 'cheer', 'proud']]), gaze: 'cam'});
      break;
    }
    case 'reject': {
      // Wide open front lobby: row of 3 empty carts + Goldman + 2 glaring shoppers + tumbleweed
      P.push({who: 'goldman', p: [0.0, 0, -0.7], ry: 0.0, ...seq(lf, [[0, 'slump', 'worried'], [110, 'shrug', 'sad']])});
      P.push({who: 'shopper2', p: [-1.0, 0, -0.5], ry: 0.35, act: 'cross', expr: 'angry'});
      P.push({who: 'preacher', p: [1.0, 0, -0.5], ry: -0.35, act: 'cross', expr: 'smug'});
      C.push({p: [-0.85, 0, 0.85], ry: 0.1, fill: 0, sc: 1.0}, {p: [0.0, 0, 0.85], ry: 0.0, fill: 0, sc: 1.0}, {p: [0.85, 0, 0.85], ry: -0.1, fill: 0, sc: 1.0});
      E.push('weed', 'cal3');
      break;
    }
    case 'actors': {
      // Wide open lobby: clean 90-deg side-profile cart push by hired actor!
      const x = lerp(-0.9, 1.8, t / 6.3);
      const cp: V3 = [x + 0.78, 0, -0.55];
      P.push({who: 'goldman', p: [-0.85, 0, 0.65], ry: 0.35, ...seq(lf, [[0, 'talk', 'wink'], [75, 'cross', 'smirk']])});
      P.push({who: 'youngman', p: [x, 0, -0.55], ry: Math.PI / 2, act: 'push', expr: 'happy', hold: {p: cp, ry: 0, sc: 1.0, id: 0, k: 1}});
      P.push({who: 'youngwoman', p: [1.9, 0, -1.65], ry: -0.25, act: 'walk', expr: 'happy'});
      C.push({p: cp, ry: 0, fill: 0.9, sc: 1.0, spin: t * 3.5});
      break;
    }
    case 'greeter': {
      // Sunny exterior storefront sidewalk (z = 6.2): zero doors blocking anyone!
      P.push({who: 'youngwoman', p: [-1.0, 0, 6.2], ry: 0.45, ...seq(lf, [[0, 'talk', 'happy'], [70, 'point', 'proud']])});
      P.push({who: 'shopper2', p: [1.1, 0, 6.2], ry: -0.45, ...seq(lf, [[0, 'idle', 'surprised'], [80, 'bounce', 'happy']])});
      C.push({p: [0.05, 0, 6.1], ry: 0.2, fill: 0.0, sc: 1.0});
      break;
    }
    case 'flip': {
      // Open center aisle (strictly x = +-0.40): doubters flip and cheer with full carts
      P.push({who: 'man', p: [-0.42, 0, -5.2], ry: 0.15, ...seq(lf, [[0, 'idle', 'surprised'], [70, 'bounce', 'happy']])});
      P.push({who: 'grandma', p: [0.42, 0, -5.2], ry: -0.15, ...seq(lf, [[0, 'idle', 'surprised'], [80, 'cheer', 'proud']])});
      C.push({p: [-0.42, 0, -4.35], ry: -Math.PI / 2, fill: 0.8, sc: 1.0}, {p: [0.42, 0, -4.35], ry: -Math.PI / 2, fill: 0.85, sc: 1.0});
      break;
    }
    case 'boom': {
      // Wide lobby beside counter (z = 0.6): Goldman + Man + overflowing cart + 3X RECEIPTS sign (zero counter block!)
      P.push({who: 'goldman', p: [-0.85, 0, 0.2], ry: 0.2, ...seq(lf, [[0, 'talk', 'happy'], [75, 'cheer', 'proud']])});
      P.push({who: 'man', p: [0.85, 0, 0.3], ry: -0.2, act: 'bounce', expr: 'happy'});
      C.push({p: [0.0, 0, 0.7], ry: 0.2, fill: 1.0, sc: 1.0});
      break;
    }
    case 'aha': {
      // Wide open lobby finale: Goldman delivers rule while full cart glides left->right behind him
      const x = lerp(-1.1, 1.9, t / 7.5);
      const cp: V3 = [x + 0.78, 0, -1.1];
      P.push({who: 'goldman', p: [-0.55, 0, 0.2], ry: 0.15, ...seq(lf, [[0, 'talk', 'smirk'], [115, 'point', 'wink']]), gaze: 'cam'});
      P.push({who: 'youngman', p: [x, 0, -1.1], ry: Math.PI / 2, act: 'push', expr: 'happy', hold: {p: cp, ry: 0, sc: 1.0, id: 0, k: 1}});
      C.push({p: cp, ry: 0, fill: 1.0, sc: 1.0, spin: t * 3.2});
      break;
    }
  }
  autoGaze(P, Mt);
  return {people: P, carts: C, extra: E, cars: K, meters: Mt, things: {}, clock: 9 + f / 30 / 120, nStoryCars: K.length};
}