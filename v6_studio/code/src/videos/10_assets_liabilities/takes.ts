import {K, type Take, type Kick, type Whip, type Flash, type Props} from '../../engine/camera/takes_api';
import {SHOT_REAL as R, END_REAL} from './timeline';

export const PROPS: Props = {
  curb_sign:  [[-2.15, 1.65, 2.1], [0.95, 0.45, 0.15]],
  car_coupe:  [[1.85, 0.8, 0.65], [2.1, 0.8, 0.95]],
  xray_scale: [[-12.75, 1.55, -11.4], [1.1, 0.75, 0.5]],
  xray_cash:  [[-10.85, 1.35, -11.35], [0.6, 0.65, 0.4]],
  xray_board: [[-12.0, 2.65, -13.14], [1.75, 0.85, 0.2]],
};

export const TAKES: Take[] = [
  {
    name: 'hook',
    why: 'Frame 0 close hero presence (>=45% height, non-idle flex) + smooth reveal onto shiny coupe',
    keys: [
      K(R.hook, 'youngman', 'MS', -6, 5.2, 38, {arc: 0, smooth: 0, push: 1.06, sx: -0.04}),
      K(R.hook + 1.0, ['youngman', 'prop:car_coupe'], 'FS', -8, 7.6, 44, {push: 1.04}),
    ],
  },
  {
    name: 'flip',
    why: 'Animated balance scale & shrinking cash stack showing -$850/mo outflow with hero inside SafeZone',
    keys: [
      K(R.flip, ['youngman', 'prop:xray_scale', 'prop:xray_cash'], 'FS', 0, 9.6, 46, {push: 1.02, sx: -0.08}),
      K(R.flip + 1.4, 'prop:xray_scale', 'CU', -6, 3.8, 30, {push: 1.06}),
    ],
  },
  {
    name: 'reveal',
    why: 'Crisp CASH FLOW RULE board + tipping balance scale contrasting Asset vs Liability',
    keys: [
      K(R.reveal, ['prop:xray_board', 'prop:xray_scale'], 'CU', -4, 4.4, 32, {push: 1.04}),
      K(R.reveal + 1.3, ['youngman', 'prop:xray_board', 'prop:xray_scale'], 'FS', 4, 9.6, 46, {push: 0.94, sx: -0.08, sy: 0.08}),
    ],
  },
  {
    name: 'loop',
    why: 'Return to curb hero + bolted topic sign, locking seamlessly onto Frame 0 before seam',
    keys: [
      K(R.loop, ['youngman', 'prop:curb_sign'], 'MS', 4, 6.2, 40, {push: 1.03}),
      K(END_REAL - 0.35, 'youngman', 'MS', -6, 5.2, 38, {arc: 0, smooth: 0, push: 1.0, sx: -0.04}),
    ],
  },
];

export const WHIPS: Whip[] = [];
export const KICKS: Kick[] = [];
export const FLASHES: Flash[] = [];
