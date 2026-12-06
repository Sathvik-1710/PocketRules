import {K, type Take, type Kick, type Whip, type Flash, type Props} from '../../engine/camera/takes_api';
import {SHOT_REAL as R, T} from '../../engine/core/clock';

export const PROPS: Props = {
  laptop_20:     [[-3.00, 0.96, -1.92], [0.58, 0.38, 0.36]],
  notebook_plan: [[-2.42, 0.80, -1.78], [0.56, 0.30, 0.56]],
  marco_screen:  [[ 3.85, 1.14, -6.05], [0.90, 0.54, 0.24]],
  sarah_card:    [[ 4.75, 1.48, -5.65], [0.64, 0.72, 0.28]],
  stripe_screen: [[ 3.85, 1.14, -6.05], [0.90, 0.54, 0.24]],
  vip_alerts:    [[ 3.80, 1.32, -5.85], [1.45, 0.68, 0.32]],
  gym_scale:     [[-2.05, 0.06,  4.68], [0.50, 0.28, 0.50]],
  leak_board:    [[ 1.85, 1.43, -6.05], [0.95, 0.68, 0.24]],
  map_compass:   [[-0.95, 0.49,  4.10], [0.64, 0.30, 0.44]],
  result_board:  [[-2.95, 1.72, -2.28], [1.05, 0.65, 0.28]],
  payoff_desk:   [[-2.68, 1.18, -1.95], [1.22, 0.78, 0.48]],
};

export const TAKES: Take[] = [
  // 1. HOOK (0.00 - 2.51s): Weird-action opener ($20 taped to laptop + hero) -> uncropped $20 CU -> scream MCU
  {name: 'hook', why: 'M1 weird-action FS -> crisp uncropped CU on $20 bill', keys: [
    K(R.hook,                  ['goldman', 'prop:laptop_20'], 'FS',   18, 12, 48, {settle: [0.08, 0.28], push: 1.06}),
    K(T('hook', 'laptop'),     'prop:laptop_20',              'MS',  -22, 16, 48, {move: 'whip', dur: 0.22, lead: 0.20, smooth: 0, push: 1.08}),
    K(T('hook', 'screams'),    'goldman',                     'MCU',  18,  8, 46, {move: 'arc',  dur: 0.28, lead: 0.24, smooth: 2, push: 1.06}),
  ]},

  // 2. SETUP (2.51 - 9.14s): Marco studio FS -> $10K monitor MS -> M2 whip at ~4.8s -> Hero reaction
  {name: 'setup', why: 'M2 rehook whip by 4.8s + clean uncropped $10K monitor', keys: [
    K(R.setup,                 'magee',             'FS',  -16, 12, 48, {settle: [0.06, 0.25], push: 1.06}),
    K(T('setup', 'Ten'),       'prop:marco_screen', 'MS',   16,  8, 48, {move: 'dolly', dur: 0.38, lead: 0.34, smooth: 0, push: 1.08}),
    K(T('setup', 'Dream'),     'magee',             'MCU', -12,  6, 42, {move: 'whip',  dur: 0.22, lead: 0.20, smooth: 0, push: 1.08}),
    K(T('setup', 'You', 1),    'goldman',           'MS',   22, 10, 44, {move: 'whip',  dur: 0.22, lead: 0.20, smooth: 0, push: 1.06}),
  ]},

  // 3. ACT1 (9.14 - 16.79s): Hero at desk -> uncropped desk+notebook cutaway -> Work FS -> math stomach-drop MCU
  {name: 'act1', why: 'Uncropped top-down notebook cutaway with zero edge clip on goldman', keys: [
    K(R.act1,                  'goldman',            'MS',  -18, 12, 46, {settle: [0.06, 0.25], push: 1.06}),
    K(T('act1', 'Write'),      ['goldman', 'prop:notebook_plan'], 'FS',  22, 34, 50, {move: 'dolly', dur: 0.42, lead: 0.36, smooth: 0, push: 1.06}),
    K(T('act1', 'Work'),       'goldman',            'FS',   26, 16, 48, {move: 'arc',   dur: 0.42, lead: 0.36, smooth: 2, push: 1.06}),
    K(T('act1', 'math'),       'goldman',            'MCU',  12,  6, 42, {move: 'whip',  dur: 0.22, lead: 0.20, smooth: 0, push: 1.08}),
  ]},

  // 4. BUT1 (16.79 - 24.70s): Marco + Sarah group FS -> Sarah + pizza card MS -> Sarah MCU -> Hero shocked
  {name: 'but1', why: 'Marco + Sarah + studio world cleanly framed', keys: [
    K(R.but1,                  ['magee', 'youngwoman'],         'FS', -10, 12, 50, {settle: [0.06, 0.25], push: 1.05}),
    K(T('but1', 'Sarah'),      ['youngwoman', 'prop:sarah_card'],'MS',  12, 10, 48, {move: 'dolly', dur: 0.38, lead: 0.34, smooth: 0, push: 1.06}),
    K(T('but1', 'pizza'),      'youngwoman',                    'MCU', -8,  6, 42, {move: 'whip',  dur: 0.24, lead: 0.22, smooth: 0, push: 1.08}),
    K(T('but1', 'wait'),       'goldman',                       'MS',  20, 10, 44, {move: 'whip',  dur: 0.24, lead: 0.22, smooth: 0, push: 1.06}),
  ]},

  // 5. ACT2 (24.70 - 33.23s): Marco VIP flex -> Stripe $50K MS -> Marco Fifty K MCU -> Hero defeated MCU
  {name: 'act2', why: 'Uncropped Stripe $50K + high-contrast bragging vs doubt', keys: [
    K(R.act2,                  'magee',              'MS',   22, 12, 46, {settle: [0.06, 0.25], push: 1.08}),
    K(T('act2', 'Two'),        'prop:stripe_screen', 'MS',   14,  8, 48, {move: 'dolly', dur: 0.40, lead: 0.36, smooth: 0, push: 1.08}),
    K(T('act2', 'Fifty'),      'magee',              'MCU', -18,  4, 42, {move: 'whip',  dur: 0.22, lead: 0.20, smooth: 0, push: 1.08}),
    K(T('act2', 'slow'),       'goldman',            'MCU',  20,  8, 42, {move: 'whip',  dur: 0.24, lead: 0.22, smooth: 0, push: 1.06}),
  ]},

  // 6. BUT2 (33.23 - 40.10s): Marco + Sarah + 404/refund cards FS -> Sarah deflated MCU -> wide collapse
  {name: 'but2', why: 'Both characters + all red 404/refund cards cleanly in frame', keys: [
    K(R.but2,                  ['magee', 'youngwoman', 'prop:vip_alerts'], 'FS',   6, 12, 54, {settle: [0.06, 0.25], smooth: 0, push: 1.04}),
    K(T('but2', 'Sarah'),      'youngwoman',                               'MCU', -12,  8, 42, {move: 'arc', dur: 0.40, lead: 0.36, smooth: 0, push: 1.06}),
    K(T('but2', 'guarantee'),  ['magee', 'youngwoman'],                    'FS',  14, 12, 50, {move: 'arc', dur: 0.45, lead: 0.40, smooth: 2, push: 1.05}),
  ]},

  // 7. FAKEOUT (40.10 - 44.32s): Full gym world + goldman + scale -> self-doubt MCU
  {name: 'fakeout', why: 'Show full enclosed gym + goldman + scale cleanly in frame', keys: [
    K(R.fakeout,               ['goldman', 'prop:gym_scale'], 'FS',  162, 12, 50, {settle: [0.06, 0.25], push: 1.06}),
    K(T('fakeout', 'Down'),    ['goldman', 'prop:gym_scale'], 'FS',  174, 18, 50, {move: 'dolly', dur: 0.38, lead: 0.34, smooth: 0, push: 1.08}),
    K(T('fakeout', 'Maybe'),   'goldman',                     'MCU', 152,  6, 42, {move: 'arc',   dur: 0.38, lead: 0.34, smooth: 2, push: 1.08}),
  ]},

  // 8. CRASH (44.32 - 50.44s): Whistleblower + Marco 2-shot -> Leaked screen + Preacher MS -> Marco crushed + fallen coins
  {name: 'crash', why: 'Preacher + leak_board + Marco + grounded fallen coins', keys: [
    K(R.crash,                 ['preacher', 'magee'],          'FS', -10, 14, 50, {settle: [0.06, 0.25], push: 1.06}),
    K(T('crash', 'macros'),    ['preacher', 'magee', 'prop:leak_board'],'FS', -10, 12, 52, {move: 'dolly', dur: 0.38, lead: 0.34, smooth: 0, push: 1.06}),
    K(T('crash', 'guarantee'), 'magee',                        'MS',  20, 18, 46, {move: 'arc',   dur: 0.40, lead: 0.36, smooth: 2, push: 1.08}),
  ]},

  // 9. MIRROR (50.44 - 53.87s): Gym mirror metaphor — Hero + Map/Compass in full gym world (az~156 inside room!)
  {name: 'mirror', why: 'Hero + gym mirror/rack + bench map/compass together', keys: [
    K(R.mirror,                ['goldman', 'prop:map_compass'], 'FS', 156, 14, 48, {settle: [0.06, 0.25], push: 1.06}),
    K(T('mirror', 'map'),      'prop:map_compass',              'MS', 168, 34, 46, {move: 'dolly', dur: 0.40, lead: 0.36, smooth: 0, push: 1.10}),
  ]},

  // 10. CLIMAX (53.87 - 61.88s): Golden hour shift! Hero + Result board + Coin tower FS -> Hero wink MCU
  {name: 'climax', why: 'Hero + 90-day result board + rising gold stack in golden hour', keys: [
    K(R.climax,                ['goldman', 'prop:result_board'], 'FS', -18,  8, 48, {settle: [0.06, 0.25], push: 1.08}),
    K(T('climax', 'Down'),     ['goldman', 'prop:result_board'], 'MS', -14, 10, 48, {move: 'dolly', dur: 0.40, lead: 0.36, smooth: 0, push: 1.06}),
    K(T('climax', 'Outcome'),  'goldman',                        'MCU', 22,  3, 40, {move: 'arc',   dur: 0.40, lead: 0.36, smooth: 0, push: 1.08}),
    K(T('climax', 'Comments'), ['goldman', 'prop:payoff_desk'],  'MS', -24, 14, 48, {move: 'arc',   dur: 0.35, lead: 0.30, smooth: 0, push: 1.06}),
  ]},

  // 11. PAYOFF (61.88 - 66.90s): Hero + full payoff desk FS -> Hero wink MCU -> Taped $20 loop MS
  {name: 'payoff', why: 'M5 seamless loop back to taped $20 bill on laptop lid', keys: [
    K(R.payoff,                ['goldman', 'prop:payoff_desk'], 'FS',  20, 12, 50, {settle: [0.06, 0.25], push: 1.06}),
    K(T('payoff', 'did'),      'goldman',                       'MCU',-16,  5, 42, {move: 'arc',  dur: 0.38, lead: 0.34, smooth: 0, push: 1.06}),
    K(T('payoff', 'tape'),     'prop:laptop_20',                'MS', -18, 16, 48, {move: 'whip', dur: 0.22, lead: 0.20, smooth: 0, push: 1.08}),
  ]},
];

export const KICKS: Kick[] = [
  {t: R.hook + 0.12,            a: 2.2, z: 0.04},
  {t: T('setup', 'Ten'),        a: 1.8, z: 0.03},
  {t: T('act2', 'Fifty'),       a: 2.0, z: 0.03},
  {t: T('crash', 'bot'),        a: 2.2, z: 0.04},
  {t: T('climax', 'twenty-two'),a: 2.0, z: 0.04},
];
export const WHIPS: Whip[] = [];
export const FLASHES: Flash[] = [];
