import {TOTAL, shotAt} from '../../engine/core/clock';
import {autoGaze} from '../../engine/core/staging';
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

const VICTOR_COSTUME = {
  hat: 'none' as const,
  hairStyle: 'slick' as const,
  hair: '#1e1612',
  glasses: true,
  outfit: 'suit' as const,
  main: '#1e3358',     // tailored royal-navy designer suit (distinct from burgundy valet & grey Leo)
  second: '#f8f6f0',   // crisp French-cuff shirt
  accent: '#f2b234',   // gold watch/tie/pocket-square pop
  pants: '#15223b',
  shoe: '#7a3b22',     // Italian cognac leather loafers
  mustache: false,
};

const LEO_ROLE = roleLook('beggar', {main: '#7a7066', second: '#b6aa9c', accent: '#5a5046'});
const VALET_ROLE = roleLook('waiter', {hat: 'cap', hatCol: '#8b2932', main: '#8b2932', second: '#f8f6f0', accent: '#d4a017', apron: true});

export function stage(f: number): Stage {
  const s = shotAt(f), lf = s.lf, P: PersonP[] = [], K: CarP[] = [], Mt: MeterP[] = [];

  // Parked vintage street cars + cruising Town traffic
  const carE = 14 + ((f * 0.14) % 52);
  const carW = 28 - ((f * 0.12) % 56);
  // In setup (lf 0..96), Victor pushes red convertible smoothly forward from x=1.6 -> x=3.0 along left-center curb (never crosses valet at x=1.25!)
  const car0X = s.name === 'setup' ? 1.6 + Math.min(1, lf / 96) * 1.4 : 4.6;
  K.push(
    {p: [car0X, 0, 9.45], ry: Math.PI, col: '#c0392b'},     // Victor's flashy red convertible on empty fuel
    {p: [-11.25, 0, 9.45], ry: Math.PI, col: '#2f4f6a'},  // neighboring parked sedan
    {p: [carE > 40 ? carE - 66 : carE, 0, 12.1], ry: 0, col: '#d4a017'},
    {p: [carW, 0, 14.8], ry: Math.PI, col: '#2e6b5e'},
  );

  const bgWalk = (x0: number, z: number, sp: number, who: 'woman' | 'man' | 'grandma' | 'rancher', dir: 1 | -1) => {
    const x = x0 + dir * ((f * sp / 30) % 18);
    P.push({who, p: [x, 0, z], act: 'walk', expr: 'neutral', view: 'side', dir, bg: true, pace: 0.9});
  };

  switch (s.name) {
    case 'hook': {
      // M1 IN-MEDIA-RES CARD DECLINED + WEIRD ACTION: Victor sweats over $14 check, buffs metal card on silk tie, slaps it down again!
      const slapReach = lf >= 136;
      const vx = lf >= 102 ? -10.65 : -10.45;
      const vz = lf >= 102 ? -15.10 : -14.85;
      P.push({
        who: 'youngman', costume: VICTOR_COSTUME, p: [vx, 0, vz],
        view: slapReach ? 'side' : 'front',
        dir: slapReach ? -1 : undefined,
        ...seq(lf, [
          [0, 'shrug', 'surprised', 'pale'],
          [42, 'slump', 'worried', 'purple'],
          [102, 'think', 'angry', 'purple'],   // hand raises to buff metal card on tie!
          [138, 'point', 'angry', 'purple'],   // slaps card back onto terminal!
        ]),
        sweat: lf >= 36,
        gaze: [-11.4, 0.95, -15.65],
      });
      P.push({
        who: 'cop', costume: VALET_ROLE.costume, p: [-12.2, 0, -17.2],
        ...seq(lf, [[0, 'idle', 'surprised'], [120, 'cross', 'smirk']]),
        gaze: [vx, 1.25, vz],
      });
      P.push({who: 'man', p: [-14.6, 0, -13.6], sit: true, act: 'idle', expr: 'surprised', bg: true, gaze: [vx, 1.25, vz]});
      P.push({who: 'grandma', p: [-8.3, 0, -13.6], sit: true, act: 'idle', expr: 'worried', bg: true, gaze: [vx, 1.25, vz]});
      break;
    }

    case 'setup': {
      // REWIND HOURS EARLIER: Victor pushes empty red convertible along curb -> walks onto carpet -> hands $50 TIP to Valet!
      const pushing = lf < 96;
      const walkT = (lf - 96) / 28;
      const vx = pushing ? car0X - 2.65 : lerpPos(0.35, -0.35, walkT);
      const vz = pushing ? 9.45 : lerpPos(9.45, 6.2, walkT);
      const handingTip = lf >= 124 && lf < 164;
      P.push({
        who: 'youngman', costume: VICTOR_COSTUME, p: [vx, 0, vz],
        act: pushing ? 'push' : (lf < 124 ? 'walk' : (handingTip ? 'point' : 'proud')),
        expr: pushing ? 'tired' : 'proud',
        sweat: pushing,
        view: pushing || handingTip ? 'side' : 'front',
        dir: pushing || handingTip ? 1 : undefined,
        gaze: pushing ? [car0X, 1.1, 9.45] : [1.25, 1.35, 6.1],
      });
      P.push({
        who: 'cop', costume: VALET_ROLE.costume, p: [1.25, 0, 6.1],
        ...seq(lf, [[0, 'idle', 'surprised'], [120, 'shrug', 'happy']]),
        gaze: [vx, 1.35, vz],
      });
      bgWalk(-10, 19.2, 1.1, 'woman', 1);
      bgWalk(10, 21.0, 0.95, 'man', -1);
      bgWalk(5.8, 6.4, 0.85, 'grandma', 1);
      break;
    }

    case 'mockery': {
      // Street contrast: quiet Leo ACTUALLY walks forward (-5.8 -> -2.9) then stops; Victor smirks ($6K watch); waiter dashes calmly (pace 1.25)
      const leoWalk = lf < 105;
      const lx = leoWalk ? lerpPos(-5.8, -2.9, lf / 105) : -2.9;
      P.push({
        who: 'shopper2', costume: LEO_ROLE.costume, p: [lx, 0, 6.5],
        act: leoWalk ? 'walk' : 'cross', expr: 'neutral',
        view: leoWalk ? 'side' : 'front', dir: leoWalk ? 1 : undefined, pace: 0.9,
        gaze: [-0.55, 1.25, 6.1],
      });
      P.push({
        who: 'youngman', costume: VICTOR_COSTUME, p: [-0.55, 0, 6.1],
        ...seq(lf, [[0, 'proud', 'smirk'], [115, 'laugh', 'happy'], [165, 'point', 'smug']]),
        gaze: [lx, 1.25, 6.5],
      });
      const wx = 2.25 - Math.min(1.0, Math.max(0, (lf - 220) / 42)) * 0.95;
      P.push({
        who: 'cop', costume: VALET_ROLE.costume, p: [wx, 0, 6.15],
        act: lf >= 220 && lf < 262 ? 'walk' : 'idle', pace: 1.25, expr: 'happy', gaze: [-0.55, 1.3, 6.1],
      });
      P.push({who: 'woman', p: [3.65, 0, 6.2], sit: true, act: 'idle', expr: 'neutral', bg: true, gaze: [-0.55, 1.2, 6.1]});
      bgWalk(-10, 19.6, 1.1, 'man', 1);
      break;
    }

    case 'escalate': {
      // Inside Hotel Grand Luxury Lounge: calm proud Victor admiring status pedestals + quiet patron chatter (zero manic hands-up waving!)
      P.push({
        who: 'youngman', costume: VICTOR_COSTUME, p: [0.0, 0, 0.25],
        ...seq(lf, [[0, 'proud', 'smug'], [80, 'point', 'proud'], [166, 'proud', 'happy']]),
        gaze: 'cam',
      });
      P.push({
        who: 'cop', costume: VALET_ROLE.costume, p: [1.45, 0, -0.35],
        act: 'idle', expr: 'happy', gaze: [0.0, 1.3, 0.25],
      });
      P.push({who: 'youngwoman', p: [-2.6, 0, -0.95], sit: true, act: 'idle', expr: 'happy', bg: true, gaze: [0.0, 1.3, 0.25]});
      P.push({who: 'shopper', p: [2.6, 0, -0.95], sit: true, act: 'idle', expr: 'smirk', bg: true, gaze: [0.0, 1.3, 0.25]});
      break;
    }

    case 'fakeout': {
      // Back at Tuesday Diner: bright purple flush on "Declined!" -> controlled shrug & slump over open empty velvet boxes
      P.push({
        who: 'youngman', costume: VICTOR_COSTUME, p: [-10.2, 0, -14.2],
        ...seq(lf, [
          [0, 'idle', 'surprised', 'pale'],
          [38, 'stomp', 'angry', 'purple'],
          [115, 'shrug', 'worried', 'purple'],
          [185, 'slump', 'sad', 'red'],
        ]),
        sweat: true,
        gaze: [-12.2, 1.25, -17.2],
      });
      P.push({
        who: 'cop', costume: VALET_ROLE.costume, p: [-12.2, 0, -17.2],
        act: 'cross', expr: 'smug', gaze: [-10.2, 1.25, -14.2],
      });
      P.push({who: 'man', p: [-14.6, 0, -13.6], sit: true, act: 'idle', expr: 'worried', bg: true, gaze: [-10.2, 1.25, -14.2]});
      P.push({who: 'grandma', p: [-8.3, 0, -13.6], sit: true, act: 'idle', expr: 'surprised', bg: true, gaze: [-10.2, 1.25, -14.2]});
      break;
    }

    case 'flip': {
      // Zone 3 Vault Cutaway: X-Ray Diderot Trap (3 upgrades pop 1-2-3 -> -$40K drain) vs Leo's 2X Rule
      P.push({
        who: 'youngman', costume: VICTOR_COSTUME, p: [9.3, 0, -26.5],
        ...seq(lf, [[0, 'slump', 'sad', 'pale'], [115, 'kneel', 'worried', 'pale']]),
        gaze: [11.0, 1.5, -29.8],
      });
      P.push({
        who: 'shopper2', costume: LEO_ROLE.costume, p: [12.7, 0, -26.5],
        act: 'proud', expr: 'smirk', gaze: [11.0, 1.5, -29.8],
      });
      break;
    }

    case 'reveal': {
      // Golden Sunset Brick Stoop beside Leo's Paid-In-Full Deed & 12 Brick Units
      P.push({
        who: 'shopper2', costume: LEO_ROLE.costume, p: [-5.65, 0, 5.8],
        ...seq(lf, [[0, 'proud', 'smug'], [120, 'wink', 'happy']]),
        gaze: 'cam',
      });
      bgWalk(-11, 19.2, 0.9, 'woman', 1);
      bgWalk(4, 21.0, 1.0, 'man', -1);
      P.push({who: 'woman', p: [3.65, 0, 6.2], sit: true, act: 'idle', expr: 'happy', bg: true});
      break;
    }

    case 'payoff': {
      // M5 seamless match-cut right back to Victor at Night Diner counter matching Frame 0!
      const settleK = Math.min(1, lf / 35);
      const vx = lerpPos(-10.2, -10.45, settleK);
      const vz = lerpPos(-14.2, -14.85, settleK);
      P.push({
        who: 'youngman', costume: VICTOR_COSTUME, p: [vx, 0, vz],
        view: 'front',
        ...seq(lf, [[0, 'proud', 'smug'], [45, 'shrug', 'surprised', 'pale']]),
        gaze: [-11.4, 0.95, -15.65],
      });
      P.push({
        who: 'cop', costume: VALET_ROLE.costume, p: [-12.2, 0, -17.2],
        act: 'idle', expr: 'surprised', gaze: [vx, 1.25, vz],
      });
      P.push({who: 'man', p: [-14.6, 0, -13.6], sit: true, act: 'idle', expr: 'surprised', bg: true, gaze: [vx, 1.25, vz]});
      P.push({who: 'grandma', p: [-8.3, 0, -13.6], sit: true, act: 'idle', expr: 'worried', bg: true, gaze: [vx, 1.25, vz]});
      break;
    }
  }

  autoGaze(P, Mt);
  return {people: P, carts: [], extra: [], cars: K, meters: Mt, things: {}, clock: 10 + f / 30 / 120, nStoryCars: 2};
}

function lerpPos(a: number, b: number, t: number): number {
  const k = Math.min(1, Math.max(0, t));
  return a + (b - a) * k;
}
