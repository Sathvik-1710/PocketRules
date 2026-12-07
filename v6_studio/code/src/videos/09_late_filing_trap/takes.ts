import {K, type Take, type Kick, type Whip, type Flash, type Props} from '../../engine/camera/takes_api';
import {SHOT_REAL as R, END_REAL} from './timeline';

export const PROPS: Props = {
  hook_curb_sign:    [[-1.95, 1.55, 2.25], [0.95, 0.45, 0.15]],
  z1_dropbox:        [[1.55, 0.95, 2.05], [0.45, 0.65, 0.45]],
  april_clock_face:  [[-2.8, 2.4, 0.85], [0.48, 0.48, 0.25]],
  street_vehicles:   [[-2.5, 1.1, 5.4], [5.8, 0.9, 1.6]],
  scale_balance:     [[12.0, 1.65, -10.8], [1.20, 0.85, 0.60]],
  xray_dual_clocks:  [[-12.0, 2.75, -13.14], [1.80, 0.95, 0.25]],
  xray_bars:         [[-12.0, 1.15, -11.4], [2.20, 1.10, 0.65]],
};

export const TAKES: Take[] = [
  {
    name: 'hook',
    why: 'Unobstructed Frame 0 & hook: Maya, Clerk, bolted curb tax sign & dropbox inside clean Post facade',
    keys: [
      K(R.hook, ['youngwoman', 'youngman', 'prop:hook_curb_sign', 'prop:z1_dropbox'], 'FS', 0, 8, 46, {arc: 0, smooth: 0, track: 0, push: 1.0}),
      K(R.hook + 2.0, 'prop:hook_curb_sign', 'MCU', -16, 4, 32, {arc: 0, smooth: 0, push: 1.05}),
      K(R.hook + 4.1, 'youngwoman', 'MS', 4, 6, 40, {push: 1.04}),
    ],
  },
  {
    name: 'setup',
    why: 'Establish architectural streetscape: Post Office doors, MAIL EXPRESS truck, coupe & curb cast',
    keys: [
      K(R.setup, ['youngwoman', 'youngman', 'prop:z1_dropbox', 'prop:hook_curb_sign'], 'FS', 6, 10, 46, {push: 1.0}),
      K(R.setup + 2.2, ['youngwoman', 'prop:street_vehicles'], 'WS', 12, 10, 48, {push: 1.02, sx: -0.04, sy: 0.06}),
      K(R.setup + 5.2, 'youngwoman', 'MS', -8, 6, 40, {push: 1.04}),
    ],
  },
  {
    name: 'mockery',
    why: 'Maya in clean front-3/4 view beside dropbox & midnight clock',
    keys: [
      K(R.mockery, 'youngwoman', 'MS', 8, 6, 40, {push: 1.03}),
      K(R.mockery + 2.4, ['youngman', 'prop:z1_dropbox'], 'MS', 0, 8, 42, {push: 1.02, sx: -0.14}),
      K(R.mockery + 4.4, ['youngwoman', 'prop:april_clock_face'], 'FS', 8, 8, 44, {push: 1.02}),
    ],
  },
  {
    name: 'escalate',
    why: 'Inside paneled marble hall: Maya & Guard cleanly inside frame beside 10x Bronze Scale',
    keys: [
      K(R.escalate, ['youngwoman', 'cop', 'prop:scale_balance'], 'FS', 0, 8, 46, {push: 1.03}),
      K(R.escalate + 2.4, 'prop:scale_balance', 'CU', 0, 5, 32, {push: 1.06, dur: 0.22, smooth: 1}),
      K(R.escalate + 4.8, 'youngwoman', 'MS', -8, 6, 40, {push: 1.05, dur: 0.22, smooth: 1}),
    ],
  },
  {
    name: 'fakeout',
    why: 'Maya confident before flip drops; both courthouse actors framed cleanly',
    keys: [
      K(R.fakeout, ['youngwoman', 'cop', 'prop:scale_balance'], 'FS', -6, 8, 46, {push: 1.02}),
      K(R.fakeout + 2.2, 'youngwoman', 'MCU', 8, 5, 38, {push: 1.05, sx: -0.06}),
      K(R.fakeout + 4.4, ['youngwoman', 'cop', 'prop:scale_balance'], 'FS', 4, 8, 46, {push: 1.03}),
    ],
  },
  {
    name: 'flip',
    why: 'PEAK: Unblocked IRS §6651 board high above twin comparison columns',
    keys: [
      K(R.flip, 'prop:xray_dual_clocks', 'MCU', 0, 4, 36, {push: 1.04}),
      K(R.flip + 2.4, ['youngwoman', 'prop:xray_dual_clocks', 'prop:xray_bars'], 'FS', 0, 10, 46, {push: 0.88, sx: -0.06, sy: 0.18}),
      K(R.flip + 4.8, 'youngwoman', 'MS', 6, 6, 40, {push: 1.04}),
    ],
  },
  {
    name: 'reveal',
    why: 'Maya centered cleanly clear of right 15% Shorts UI safe zone between 25% vs 2.5% towers',
    keys: [
      K(R.reveal, 'prop:xray_dual_clocks', 'MCU', 0, 4, 36, {push: 1.04, sy: 0.08}),
      K(R.reveal + 2.2, ['youngwoman', 'prop:xray_dual_clocks', 'prop:xray_bars'], 'FS', 0, 10, 46, {push: 0.88, sx: -0.06, sy: 0.18}),
      K(R.reveal + 5.2, 'youngwoman', 'MS', -6, 6, 40, {push: 1.03}),
    ],
  },
  {
    name: 'payoff',
    why: 'Return to curb match-cut onto Frame 0 exact pose, unobstructed view & framing',
    keys: [
      K(R.payoff, ['youngwoman', 'youngman', 'prop:hook_curb_sign', 'prop:z1_dropbox'], 'FS', 0, 8, 46, {push: 1.02}),
      K(R.payoff + 2.8, 'prop:hook_curb_sign', 'MCU', -16, 4, 32, {push: 1.04}),
      K(END_REAL - 0.8, ['youngwoman', 'youngman', 'prop:hook_curb_sign', 'prop:z1_dropbox'], 'FS', 0, 8, 46, {arc: 0, smooth: 0, track: 0, push: 1.0}),
    ],
  },
];

export const KICKS: Kick[] = [];
export const WHIPS: Whip[] = [];
export const FLASHES: Flash[] = [];
