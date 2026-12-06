import {K, type Take, type Kick, type Whip, type Flash, type Props} from '../../engine/camera/takes_api';
import {SHOT_REAL as R, T} from '../../engine/core/clock';

export const PROPS: Props = {
  z1_hook_stage:      [[  0.00, 1.25,  -5.20], [0.76, 0.56, 0.25]],
  spreadsheet_red:    [[  0.28, 0.79,  -4.68], [0.44, 0.34, 0.16]],
  hot_dog_tray:       [[ -0.46, 0.65,  -4.70], [0.32, 0.22, 0.24]],
  menu_board_150:     [[ -0.95, 1.85,   2.45], [0.95, 0.55, 0.22]],
  steam_tray:         [[ -0.60, 0.72,   3.15], [0.75, 0.32, 0.36]],
  ghost_tag:          [[  1.15, 1.85,   2.45], [0.80, 0.48, 0.22]],
  year_banner_pole:   [[  9.90, 2.75,   3.40], [0.90, 0.55, 0.25]],
  beef_price_signs:   [[ 12.10, 1.95,   3.40], [1.10, 0.55, 0.25]],
  rival_sign_138:     [[ 22.00, 2.45,   4.05], [1.60, 0.65, 0.22]],
  inflatable_hot_dog: [[ 19.60, 1.25,   6.20], [0.85, 1.05, 0.55]],
  conveyor:           [[ 20.40, 1.05, -11.20], [2.40, 0.80, 0.85]],
  crate_house_brand:  [[ 20.40, 1.12, -11.20], [0.95, 0.65, 0.65]],
  route_map:          [[ 20.60, 0.12, -14.20], [2.40, 0.25, 1.90]],
  xray_blueprint:     [[ -9.20, 0.12, -16.80], [3.20, 0.35, 3.20]],
  aisle_attraction:   [[  3.80, 3.05, -16.10], [1.45, 0.70, 0.25]],
  combo_odometer:     [[  5.20, 2.95, -18.75], [1.40, 0.72, 0.25]],
  receipt_long:       [[ -6.80, 1.28,  -0.95], [0.44, 0.58, 0.22]],
  exit_sign:          [[ -5.10, 2.40,   0.60], [0.95, 1.15, 0.50]],
};

// Style B: 1 continuous take, 27 keys choreographed to exact WORDS_REAL timestamps
// Actor mapping: 'magee' = THE FOUNDER, 'preacher' = THE CEO, 'youngman' = GUS, 'shopper2' = RIVAL MANAGER, 'youngwoman' = MAYA
// Note whip durs <= 0.28s per T4, and K27 settles by 52.35s for static loop hold!
export const TAKES: Take[] = [
  {
    name: 'hook',
    why: 'Continuous-glide 8-zone warehouse tour with zero hard cuts and pixel-matched K1<->K27 loop hold',
    keys: [
      K(R.hook,                    'prop:z1_hook_stage',                          'MCU',  0,  6, 46, {settle: [0, 0.01], smooth: 0, track: 0, push: 1.0, arc: 0}),
      K(T('hook', 'CEO'),          ['preacher', 'prop:spreadsheet_red'],          'MCU',  8, 12, 42, {move: 'dolly', dur: 0.48, lead: 0.18, smooth: 2, push: 1.05}),
      K(T('hook', 'hot'),          ['magee', 'preacher', 'prop:hot_dog_tray'],    'MS', -10, 12, 44, {move: 'arc',   dur: 0.45, lead: 0.18, smooth: 2, push: 1.04}),

      K(R.setup,                   ['youngman', 'youngwoman', 'prop:steam_tray'], 'FS',   0, 12, 48, {move: 'dolly', dur: 0.72, lead: 0.22, smooth: 2, push: 1.03}),
      K(T('setup', 'dollar'),      ['youngwoman', 'prop:menu_board_150'],         'MS',  -6,  8, 46, {move: 'dolly', dur: 0.50, lead: 0.20, smooth: 2, push: 1.05}),
      K(T('setup', 'Same'),        ['prop:menu_board_150', 'prop:ghost_tag'],     'MS',   4,  4, 44, {move: 'arc',   dur: 0.48, lead: 0.20, smooth: 2, push: 1.04}),
      K(T('setup', 'inflation'),   'prop:ghost_tag',                              'MCU',  2,  2, 42, {move: 'dolly', dur: 0.42, lead: 0.18, smooth: 2, push: 1.04}),

      K(R.mockery,                 ['prop:year_banner_pole', 'prop:beef_price_signs'], 'MCU', 4, 8, 44, {move: 'dolly', dur: 0.55, lead: 0.22, smooth: 2, push: 1.05}),
      K(T('mockery', 'rival'),     ['shopper2', 'prop:inflatable_hot_dog'],       'FS',  -8, 10, 50, {move: 'arc',   dur: 0.55, lead: 0.20, smooth: 2, push: 1.04}),
      K(T('mockery', 'thirty-eight'), 'prop:rival_sign_138',                      'MCU',  2,  6, 42, {move: 'dolly', dur: 0.40, lead: 0.16, smooth: 2, push: 1.06}),

      K(R.escalate,                'prop:conveyor',                               'FS',  18, 20, 48, {move: 'whip',  dur: 0.28, lead: 0.16, smooth: 1, push: 1.04}),
      K(T('escalate', 'brand'),    'prop:crate_house_brand',                      'MCU', -8, 16, 42, {move: 'dolly', dur: 0.45, lead: 0.18, smooth: 2, push: 1.06}),
      K(T('escalate', 'supply'),   'prop:route_map',                              'MS',   0, 68, 46, {move: 'arc',   dur: 0.55, lead: 0.20, smooth: 2, push: 1.05}),

      K(R.fakeout,                 ['preacher', 'magee'],                         'MS',  10, 10, 44, {move: 'whip',  dur: 0.28, lead: 0.16, smooth: 1, push: 1.04}),
      K(T('fakeout', 'Why'),       ['youngwoman', 'cart:0'],                      'MS',   4, 12, 46, {move: 'dolly', dur: 0.45, lead: 0.18, smooth: 2, push: 1.04}),

      K(R.flip,                    'prop:xray_blueprint',                         'FS',   0, 72, 48, {move: 'whip',  dur: 0.28, lead: 0.16, smooth: 1, push: 1.06}),
      K(T('flip', 'product'),      ['youngwoman', 'cart:0'],                      'FS',   8, 12, 48, {move: 'dolly', dur: 0.62, lead: 0.20, smooth: 2, push: 1.04}),
      K(T('flip', 'Nobody'),       ['youngwoman', 'cart:0'],                      'FS', -18, 12, 48, {move: 'arc',   dur: 0.65, lead: 0.22, smooth: 2, push: 1.04}),
      K(T('flip', 'everybody'),    'prop:combo_odometer',                         'MS',   6, 12, 44, {move: 'dolly', dur: 0.50, lead: 0.18, smooth: 2, push: 1.04}),

      K(T('flip', 'In 2025'),      'prop:combo_odometer',                         'MCU',  2,  4, 42, {move: 'dolly', dur: 0.45, lead: 0.18, smooth: 2, push: 1.06}),
      K(T('reveal', 'over'),       ['car:0', 'car:1', 'car:2'],                   'WS',  24, 34, 52, {move: 'arc',   dur: 0.65, lead: 0.22, smooth: 2, push: 1.04}),
      K(T('reveal', 'attraction'), 'prop:aisle_attraction',                       'MS',   4,  4, 44, {move: 'dolly', dur: 0.50, lead: 0.18, smooth: 2, push: 1.06}),
      K(T('reveal', 'Sell'),       ['youngwoman', 'cart:0'],                      'MS', -28, 10, 50, {move: 'dolly', dur: 0.50, lead: 0.14, smooth: 1, track: 1, push: 1.04}),

      K(R.payoff,                  ['youngwoman', 'cart:0'],                      'MS', -10, 10, 46, {move: 'dolly', dur: 0.42, lead: 0.16, smooth: 1, push: 1.04}),
      K(T('payoff', 'cart'),       'prop:receipt_long',                           'MCU',  4,  8, 44, {move: 'dolly', dur: 0.45, lead: 0.18, smooth: 2, sy: -0.08, push: 1.05}),
      K(T('payoff', 'dollar'),     ['youngwoman', 'prop:exit_sign'],              'FS', -12, 10, 48, {move: 'arc',   dur: 0.55, lead: 0.20, smooth: 2, push: 1.04}),
      K(T('payoff', 'answer'),     'prop:z1_hook_stage',                          'MCU',  0,  6, 46, {move: 'dolly', dur: 0.48, lead: 0.18, smooth: 0, track: 0, push: 1.0, arc: 0, sx: -0.0023, sy: -0.0016}),
    ],
  },
];

export const KICKS: Kick[] = [];
export const WHIPS: Whip[] = [];
export const FLASHES: Flash[] = [];
