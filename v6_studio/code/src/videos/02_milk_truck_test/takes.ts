import {K, type Take, type Kick, type Whip, type Flash, type Props} from '../../engine/camera/takes_api';
import {SHOT_REAL as R} from './timeline';

export const PROPS: Props = {
  stripe: [[0, 0.05, 13.05], [5.0, 0.3, 1.5]],
};

export const TAKES: Take[] = [
  {
    name: 'hook',
    why: 'follow leaky milk truck past magee on sidewalk, push into his idea',
    keys: [
      K(R.hook, 'magee', 'MS', 18, 6, 40, {push: 1.08, settle: [0.06, 0.4]}),
      K(R.hook + 2.2, 'magee', 'MCU', -10, 4, 38, {move: 'arc', dur: 1.0, push: 1.06}),
    ],
  },
  {
    name: 'chaos',
    why: 'two cars heading toward each other on unmarked street',
    keys: [
      K(R.chaos, ['woman', 'cop'], 'WS', 14, 16, 48, {push: 1.06, settle: [0.05, 0.35]}),
    ],
  },
  {
    name: 'paint',
    why: 'reveal white center stripe down the street',
    keys: [
      K(R.paint, ['magee', 'kid'], 'FS', -20, 10, 44, {push: 1.08}),
    ],
  },
  {
    name: 'laugh',
    why: 'goldman & cop mock the painted line at golden hour',
    keys: [
      K(R.laugh, ['goldman', 'magee'], 'MS', 14, 5, 52, {push: 1.06}),
      K(R.laugh + 2.0, 'goldman', 'MCU', -8, 4, 38, {move: 'pan', dur: 0.7, push: 1.06}),
    ],
  },
  {
    name: 'payoff',
    why: 'cars pass cleanly on either side of the center line',
    keys: [
      K(R.payoff, 'magee', 'WS', 12, 34, 48, {push: 1.06, crane: 0.3}),
    ],
  },
];

export const KICKS: Kick[] = [];
export const WHIPS: Whip[] = [
  {t: R.chaos, s: 0.16},
  {t: R.laugh, s: 0.16},
];
export const FLASHES: Flash[] = [];
