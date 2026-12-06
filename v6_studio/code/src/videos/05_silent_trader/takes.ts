import {K, type Take, type Kick, type Whip, type Flash, type Props} from '../../engine/camera/takes_api';
import {SHOT_REAL as R} from './timeline';

export const PROPS: Props = {};
export const TAKES: Take[] = [
  // hook (0.0–3.14s): WS floor → 3/4 hero reaction → prop cutaway (gold clock thud)
  // Camera on LEFT side of goldman (x negative) to avoid magee in foreground
  {name: 'hook', keys: [
    K(R.hook,    'goldman', 'WS',  -28, 14, 46, {settle: [0.08, 0.28], push: 1.08}),
    K(R.hook+0.8,'goldman', 'MS',  -22, 10, 44, {move: 'arc', dur: 0.55, push: 1.06}),
    K(R.hook+1.6,'goldman', 'CU',  -15, 7, 48, {move: 'whip', dur: 0.18, push: 1.10}), // clock thud
  ]},
  // setup (3.14–9.28s): WS floor → 3/4 Dave reaction → phone slam cutaway
  // Camera on RIGHT side of magee (x positive), higher to clear col_c2 at z=-4.5
  {name: 'setup', keys: [
    K(R.setup,   'magee',   'WS',  30, 16, 46, {move: 'whip', dur: 0.18, push: 1.07}),
    K(R.setup+1.2,'magee',   'MS',  25, 12, 44, {move: 'arc', dur: 0.50, push: 1.06}),
    K(R.setup+2.4,'magee',   'CU',  28, 8, 48, {move: 'whip', dur: 0.16, push: 1.10}), // phone slam
  ]},
  // act1 (9.28–13.75s): WS → 3/4 goldman → stack build cutaway
  // Camera on LEFT of goldman
  {name: 'act1', keys: [
    K(R.act1,    'goldman', 'WS',  -25, 14, 44, {move: 'arc', dur: 0.55, push: 1.06}),
    K(R.act1+1.0,'goldman', 'MS',  -25, 10, 42, {move: 'arc', dur: 0.50, push: 1.06}),
    K(R.act1+2.0,'goldman', 'CU',  -18, 7, 48, {move: 'whip', dur: 0.18, push: 1.08}), // coin stack
  ]},
  // but1 (13.75–18.85s): WS → 3/4 Dave → cash grab cutaway
  // Camera on RIGHT of magee
  {name: 'but1', keys: [
    K(R.but1,    'magee',   'WS',  25, 14, 48, {move: 'whip', dur: 0.18, push: 1.08}),
    K(R.but1+1.0,'magee',   'MS',  28, 10, 44, {move: 'arc', dur: 0.50, push: 1.06}),
    K(R.but1+2.0,'magee',   'CU',  30, 7, 48, {move: 'whip', dur: 0.16, push: 1.10}), // giant cash stack
  ]},
  // act2 (18.85–23.95s): WS → 3/4 goldman → green screen flash cutaway
  // Camera on LEFT of goldman
  {name: 'act2', keys: [
    K(R.act2,    'goldman', 'WS',  -28, 14, 44, {move: 'arc', dur: 0.50, push: 1.06}),
    K(R.act2+1.0,'goldman', 'MS',  -25, 10, 42, {move: 'arc', dur: 0.50, push: 1.06}),
    K(R.act2+2.0,'goldman', 'CU',  -18, 7, 48, {move: 'whip', dur: 0.18, push: 1.10}), // ticker flash
  ]},
  // but2 (23.95–28.64s): WS floor crowd → 3/4 reactions → WS paper slips wide
  // Camera on RIGHT of magee, wide to avoid col_c2 at (0,3,-4.5) and col_c3 at (0,3,0)
  {name: 'but2', keys: [
    K(R.but2,    'magee',   'WS',  28, 16, 52, {move: 'whip', dur: 0.20, push: 1.05}),
    K(R.but2+1.2,'preacher', 'MS',  -28, 12, 44, {move: 'arc', dur: 0.50, push: 1.06}),
    K(R.but2+2.4,'magee',   'WS',  28, 16, 52, {move: 'arc', dur: 0.60, push: 1.06}), // flying papers wide
  ]},
  // fakeout (28.64–33.89s): WS → 3/4 goldman worry → ticker red cutaway
  // Camera on LEFT of goldman
  {name: 'fakeout', keys: [
    K(R.fakeout, 'goldman', 'WS',  -22, 14, 42, {move: 'arc', dur: 0.60, push: 1.09}),
    K(R.fakeout+1.2,'goldman', 'MS',  -25, 10, 42, {move: 'arc', dur: 0.50, push: 1.06}),
    K(R.fakeout+2.4,'goldman', 'CU',  -15, 7, 48, {move: 'whip', dur: 0.16, push: 1.10}), // blood-red ticker
  ]},
  // crash (33.89–40.92s): WS collapse → 3/4 Dave slump → coin avalanche cutaway
  // Camera on RIGHT of magee
  {name: 'crash', keys: [
    K(R.crash,   'magee',   'WS',  25, 14, 48, {move: 'whip', dur: 0.16, push: 1.10}),
    K(R.crash+1.0,'magee',   'MS',  28, 10, 44, {move: 'arc', dur: 0.50, push: 1.06}),
    K(R.crash+2.0,'magee',   'CU',  30, 7, 48, {move: 'whip', dur: 0.16, push: 1.10}), // coins collapsing
  ]},
  // mirror (40.92–46.40s): WS → 3/4 goldman mirror → gold bag pop cutaway
  // Camera on LEFT of goldman (who is at x=-2.5)
  {name: 'mirror', keys: [
    K(R.mirror,  'goldman', 'WS',  -25, 14, 44, {move: 'arc', dur: 0.50, push: 1.06}),
    K(R.mirror+1.0,'goldman', 'MS',  -25, 10, 42, {move: 'arc', dur: 0.50, push: 1.06}),
    K(R.mirror+2.0,'goldman', 'CU',  -18, 7, 48, {move: 'whip', dur: 0.18, push: 1.08}), // money bag
  ]},
  // climax (46.40–52.21s): WS walk → 3/4 point → tower reveal cutaway
  // Camera on LEFT of goldman (who stays left of center)
  {name: 'climax', keys: [
    K(R.climax,  'goldman', 'WS',  -22, 14, 48, {move: 'whip', dur: 0.18, push: 1.08}),
    K(R.climax+1.0,'goldman', 'MS',  -25, 10, 44, {move: 'arc', dur: 0.50, push: 1.06}),
    K(R.climax+2.0,'goldman', 'CU',  -18, 7, 48, {move: 'whip', dur: 0.16, push: 1.10}), // winning tower
  ]},
  // payoff (52.21–57.98s): WS cheer → 3/4 wink → final wide
  // Camera on LEFT of goldman
  {name: 'payoff', keys: [
    K(R.payoff,  'goldman', 'WS',  -25, 14, 50, {move: 'arc', dur: 0.60, push: 1.06}),
    K(R.payoff+1.2,'goldman', 'MS',  -25, 10, 44, {move: 'arc', dur: 0.50, push: 1.06}),
    K(R.payoff+2.4,'goldman', 'WS',  -25, 14, 50, {move: 'arc', dur: 0.60, push: 1.06}),
  ]},
];

export const KICKS: any[] = [];
export const WHIPS: any[] = [];
export const FLASHES: any[] = [];