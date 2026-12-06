import {K, type Take, type Kick, type Whip, type Flash, type Props} from '../../engine/camera/takes_api';
import {SHOT_REAL as R, END_REAL} from './timeline';

export const PROPS: Props = {
  hook_penalty_arch: [[0.0, 2.35, 0.9], [1.45, 0.55, 0.25]],
  z1_dropbox:        [[1.55, 0.95, 2.05], [0.45, 0.65, 0.45]],
  april_clock_face:  [[-2.4, 2.2, 1.4], [0.55, 0.55, 0.35]],
  scale_balance:     [[12.0, 1.55, -10.8], [1.15, 0.80, 0.60]],
  xray_dual_clocks:  [[-12.0, 1.65, -12.0], [1.75, 1.15, 0.85]],
};

export const TAKES: Take[] = [
  {
    name: 'hook',
    why: 'Curb midnight contradiction: 5% vs 0.5% sign + Maya staring at dropbox',
    keys: [
      K(R.hook, ['youngwoman', 'prop:z1_dropbox'], 'FS', 0, 8, 42, {arc: 0, smooth: 0, track: 0, push: 1.0}),
      K(R.hook + 1.8, 'prop:hook_penalty_arch', 'MCU', 0, 4, 38, {arc: 0, smooth: 0, push: 1.06}),
      K(R.hook + 4.0, 'youngwoman', 'MS', -14, 6, 40, {push: 1.04}),
    ],
  },
  {
    name: 'setup',
    why: 'Establish geography: sidewalk scale, glowing post office, neighbors rushing packets',
    keys: [
      K(R.setup, ['youngwoman', 'prop:z1_dropbox'], 'WS', 14, 10, 46, {push: 1.0}),
      K(R.setup + 2.6, 'prop:april_clock_face', 'MCU', 8, 6, 38, {push: 1.05}),
      K(R.setup + 5.2, 'youngwoman', 'MS', -10, 5, 40, {push: 1.04}),
    ],
  },
  {
    name: 'mockery',
    why: 'Maya tosses packet near coupe dashboard while clock approaches midnight',
    keys: [
      K(R.mockery, 'youngwoman', 'MS', 18, 6, 42, {push: 1.03}),
      K(R.mockery + 2.5, 'prop:z1_dropbox', 'MCU', -12, 8, 38, {push: 1.05}),
      K(R.mockery + 4.4, ['youngwoman', 'prop:april_clock_face'], 'FS', 12, 8, 44, {push: 1.02}),
    ],
  },
  {
    name: 'escalate',
    why: 'Inside marble hall: 5% -> 25% weight slams Bronze Balance Scale down',
    keys: [
      K(R.escalate, 'prop:scale_balance', 'FS', 12, 10, 44, {push: 1.04}),
      K(R.escalate + 2.4, 'prop:scale_balance', 'MCU', 0, 6, 38, {push: 1.08}),
      K(R.escalate + 4.8, 'youngwoman', 'MS', -16, 6, 40, {push: 1.06}),
    ],
  },
  {
    name: 'fakeout',
    why: 'Cool workshop light tense beat before peak: sealed envelope illusion',
    keys: [
      K(R.fakeout, ['youngwoman', 'prop:scale_balance'], 'FS', -14, 8, 42, {push: 1.02}),
      K(R.fakeout + 2.2, 'youngwoman', 'MCU', 12, 5, 38, {push: 1.05}),
      K(R.fakeout + 4.4, 'prop:scale_balance', 'MS', 6, 8, 40, {push: 1.04}),
    ],
  },
  {
    name: 'flip',
    why: 'PEAK: IRS §6651 X-ray dual clocks showing 10x divergence',
    keys: [
      K(R.flip, 'prop:xray_dual_clocks', 'FS', 0, 14, 44, {push: 1.05}),
      K(R.flip + 2.2, 'prop:xray_dual_clocks', 'MCU', -6, 10, 38, {push: 1.08}),
      K(R.flip + 4.8, 'youngwoman', 'MS', 14, 6, 40, {push: 1.04}),
    ],
  },
  {
    name: 'reveal',
    why: '90% of penalty freezes when the return is mailed even empty',
    keys: [
      K(R.reveal, ['youngwoman', 'prop:xray_dual_clocks'], 'FS', 10, 10, 42, {push: 1.04}),
      K(R.reveal + 2.6, 'prop:xray_dual_clocks', 'MCU', 4, 8, 38, {push: 1.06}),
      K(R.reveal + 5.2, 'youngwoman', 'MS', -10, 6, 40, {push: 1.03}),
    ],
  },
  {
    name: 'payoff',
    why: 'Golden hour resolution back at dropbox, seamless match cut into Frame 0',
    keys: [
      K(R.payoff, ['youngwoman', 'prop:z1_dropbox'], 'FS', 8, 8, 42, {push: 1.03}),
      K(R.payoff + 2.8, 'prop:hook_penalty_arch', 'MCU', 0, 5, 38, {push: 1.04}),
      K(END_REAL - 0.8, ['youngwoman', 'prop:z1_dropbox'], 'FS', 0, 8, 42, {arc: 0, smooth: 0, track: 0, push: 1.0}),
    ],
  },
];

export const KICKS: Kick[] = [];
export const WHIPS: Whip[] = [];
export const FLASHES: Flash[] = [];
