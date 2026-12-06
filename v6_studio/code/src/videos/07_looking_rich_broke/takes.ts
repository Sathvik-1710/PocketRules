import {K, type Take, type Kick, type Whip, type Flash, type Props} from '../../engine/camera/takes_api';
import {SHOT_REAL as R, T} from '../../engine/core/clock';

export const PROPS: Props = {
  fuel_gauge:    [[  3.05, 2.18,   7.66], [1.15, 0.70, 0.25]],
  upgrade_board: [[  0.00, 1.90,  -1.55], [1.55, 0.96, 0.30]],
  card_terminal: [[-11.40, 0.92, -15.65], [0.78, 0.48, 0.30]],
  velvet_boxes:  [[-10.38, 0.80, -15.68], [0.62, 0.26, 0.34]],
  xray_board:    [[ 10.85, 2.15, -31.55], [2.40, 1.65, 0.40]],
  deed_board:    [[ -4.30, 1.48,   5.45], [1.55, 0.78, 0.30]],
};

export const TAKES: Take[] = [
  // 1. HOOK (0.00 - 6.22s): Night Diner Frame 0 -> DECLINED! -> buffing card on silk tie -> slapping down again!
  {name: 'hook', why: 'In-media-res $14 declined card in designer suit + tie-buff & slap weird action hook', keys: [
    K(R.hook,                  ['youngman', 'prop:card_terminal'], 'FS',  -4, 12, 48, {settle: [0.06, 0.25], smooth: 0, track: 0, push: 1.0}),
    K(T('hook', 'declined'),   ['youngman', 'prop:card_terminal'], 'MS',   0, 10, 44, {move: 'whip', dur: 0.18, lead: 0.16, smooth: 0, push: 1.08}),
    K(T('hook', 'buffed'),     ['youngman', 'prop:card_terminal'], 'MS', -6,  8, 42, {move: 'dolly', dur: 0.28, lead: 0.24, smooth: 2, push: 1.06}),
    K(T('hook', 'slapped'),    ['youngman', 'prop:card_terminal'], 'MS',  -6, 12, 46, {move: 'whip', dur: 0.18, lead: 0.16, smooth: 0, push: 1.10}),
  ]},

  // 2. SETUP (6.22 - 12.66s): Rewind outside -> shoving empty convertible past FUEL GAUGE -> handing $50 TIP to Valet
  {name: 'setup', why: 'Rewind curb paradox: pushing empty convertible down block to tip valet $50', keys: [
    K(R.setup,                    'youngman',           'FS', -42, 12, 58, {settle: [0.06, 0.25], smooth: 0, track: 0, push: 1.0}),
    K(T('setup', 'down'),         ['youngman', 'cop'],  'FS', -14, 10, 56, {move: 'dolly', dur: 0.30, lead: 0.24, smooth: 0, track: 0, push: 1.0}),
    K(T('setup', 'tip'),          ['youngman', 'cop'],  'FS', -14, 10, 52, {move: 'arc', dur: 0.34, lead: 0.28, smooth: 2, track: 0, push: 1.04}),
  ]},

  // 3. MOCKERY (12.66 - 21.67s): Leo walks forward along sidewalk -> Victor smirks flashing $6K watch -> waiter sprint
  {name: 'mockery', why: 'Street contrast: moving Leo in wool coat vs smirking Victor & brisk waiter', keys: [
    K(R.mockery,               ['shopper2', 'youngman'], 'FS',  -12, 10, 48, {settle: [0.06, 0.25], push: 1.04}),
    K(T('mockery', 'coat'),    'shopper2',               'MS',   14,  8, 42, {move: 'dolly', dur: 0.30, lead: 0.24, smooth: 2, push: 1.06}),
    K(T('mockery', 'flashing'),'youngman',               'MCU', -14,  8, 42, {move: 'whip', dur: 0.18, lead: 0.16, smooth: 0, push: 1.08}),
    K(T('mockery', 'waiters'), ['youngman', 'cop'],      'FS',  -12, 10, 46, {move: 'dolly', dur: 0.32, lead: 0.26, smooth: 0, push: 1.06}),
  ]},

  // 4. ESCALATE (21.67 - 30.82s): Hotel Lounge establish (cop unclipped!) -> macro STATUS UPGRADES -> proud VIP Victor
  {name: 'escalate', why: 'Marble luxury lounge with popping physical upgrade pedestals & price board', keys: [
    K(R.escalate,              ['youngman', 'cop', 'prop:upgrade_board'], 'FS',  -6, 12, 58, {settle: [0.06, 0.25], push: 1.04}),
    K(T('escalate', 'First'),  'prop:upgrade_board',                      'MS',   2,  4, 42, {move: 'dolly', dur: 0.30, lead: 0.24, smooth: 0, push: 1.10}),
    K(T('escalate', 'booths'), 'youngman',                                'MCU', 14,  6, 42, {move: 'whip', dur: 0.20, lead: 0.18, smooth: 0, push: 1.08}),
  ]},

  // 5. FAKEOUT (30.82 - 39.21s): Return to Diner -> "Declined!" purple rage -> macro open hollow velvet boxes
  {name: 'fakeout', why: 'Diner decline purple rage -> close-up open empty velvet jewelry boxes', keys: [
    K(R.fakeout,               ['youngman', 'cop'],                  'FS',  -6, 10, 50, {settle: [0.06, 0.25], push: 1.04}),
    K(T('fakeout', 'purple'),  'youngman',                           'MCU', 12,  6, 40, {move: 'whip', dur: 0.18, lead: 0.16, smooth: 0, push: 1.08}),
    K(T('fakeout', 'box'),     ['prop:velvet_boxes', 'youngman'],    'MS',  -6, 18, 44, {move: 'dolly', dur: 0.28, lead: 0.22, smooth: 0, push: 1.08}),
    K(T('fakeout', 'zero'),    ['youngman', 'prop:card_terminal', 'cop'], 'FS', -4, 12, 50, {move: 'arc', dur: 0.34, lead: 0.28, smooth: 2, push: 1.04}),
  ]},

  // 6. FLIP (39.21 - 47.47s): X-Ray Vault -> FULL-SCREEN DIDEROT TRAP / LEO'S 2X RULE + 3 upgrades & -$40K drain -> Victor slump
  {name: 'flip', why: 'Full-screen Diderot Trap 3 upgrades -$40K drop vs Leo 2X Rule', keys: [
    K(R.flip,                  ['youngman', 'shopper2', 'prop:xray_board'], 'FS',  0, 10, 48, {settle: [0.06, 0.25], push: 1.04}),
    K(T('flip', 'Diderot'),    'prop:xray_board',                           'CU',  0,  4, 48, {move: 'dolly', dur: 0.30, lead: 0.26, smooth: 0, push: 1.06}),
    K(T('flip', 'year'),       'youngman',                                  'MCU',-10, 6, 40, {move: 'whip', dur: 0.20, lead: 0.18, smooth: 0, push: 1.06}),
  ]},

  // 7. REVEAL (47.47 - 55.82s): Golden Sunset Brick Stoop -> macro PAID IN FULL deed -> proud Leo wink
  {name: 'reveal', why: 'Golden brick stoop + macro paid-in-full 12 units deed + Leo wink', keys: [
    K(R.reveal,                ['shopper2', 'prop:deed_board'], 'FS',  20, 10, 48, {settle: [0.06, 0.25], push: 1.04}),
    K(T('reveal', 'twice'),    'prop:deed_board',               'MS',   6,  8, 38, {move: 'dolly', dur: 0.30, lead: 0.26, smooth: 0, push: 1.08}),
    K(T('reveal', 'twelve'),   'shopper2',                      'MCU',-14,  5, 42, {move: 'arc', dur: 0.32, lead: 0.28, smooth: 2, push: 1.08}),
  ]},

  // 8. PAYOFF (55.82 - 59.56s): Seamless Night Diner match-cut into Frame 0!
  {name: 'payoff', why: 'M5 syntactic+visual loop landing back into Frame 0 diner card decline', keys: [
    K(R.payoff,                ['youngman', 'prop:card_terminal'], 'FS', -6, 12, 50, {settle: [0.06, 0.25], smooth: 0, track: 0, push: 1.0}),
    K(T('payoff', 'Friday'),   ['youngman', 'prop:card_terminal'], 'FS', -4, 12, 48, {move: 'dolly', dur: 0.32, lead: 0.28, smooth: 0, track: 0, push: 1.0}),
  ]},
];

export const KICKS: Kick[] = [];
export const WHIPS: Whip[] = [];
export const FLASHES: Flash[] = [];
