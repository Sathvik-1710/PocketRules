import {shotAt, W} from '../../engine/core/clock';
import {seq, type PersonP} from '../../engine/chars/rig';
import type {Look} from '../../engine/chars/charparts';

export type Stage = {
  people: PersonP[];
  carts: any[]; meters: any[]; things: any;
  cars: any[];
  clock: number;
  extra: string[];
};

const FLOOR_Y = 0.02;

// Dynamic story-specific costumes (eliminates 1930s grocery apron/fedora)
const HERO_OFFICE: Partial<Look> = {
  apron: false, hat: undefined, outfit: 'vest',
  main: '#2e8b57', second: '#f2ead2', accent: '#c9a227', pants: '#26304a',
  glasses: true, hairStyle: 'part', hair: '#3a2a22',
};
const HERO_GYM: Partial<Look> = {
  apron: false, hat: undefined, outfit: 'kid',
  main: '#26304a', second: '#2e8b57', accent: '#c9a227',
  glasses: true, hairStyle: 'part', hair: '#3a2a22',
};
const MARCO_GURU: Partial<Look> = {
  hat: undefined, outfit: 'suit',
  main: '#26304a', second: '#f2ead2', accent: '#c0392b', pants: '#1f2638',
  mustache: false, glasses: false, hairStyle: 'slick', hair: '#2b2b2b',
};
const MARCO_RATTLED: Partial<Look> = {
  hat: undefined, outfit: 'suit',
  main: '#4a4e5e', second: '#e8dcc0', accent: '#c0392b', pants: '#26304a',
  mustache: false, glasses: false, hairStyle: 'part', hair: '#2b2b2b',
};
const SARAH_HYPED: Partial<Look> = {
  hat: undefined, outfit: 'dress',
  main: '#c0392b', second: '#f2ead2', accent: '#d4a017', dots: '#f2ead2',
  hairStyle: 'wave', hair: '#c9822b',
};
const SARAH_DEFLATED: Partial<Look> = {
  hat: undefined, outfit: 'dress',
  main: '#6b7082', second: '#e8dcc0', accent: '#2b2b2b', dots: undefined,
  hairStyle: 'bob', hair: '#9a6828',
};
const WHISTLEBLOWER: Partial<Look> = {
  hat: undefined, outfit: 'vest',
  main: '#6b4a2b', second: '#f2ead2', accent: '#c0392b', pants: '#2b2b2b',
  glasses: true, hairStyle: 'part', hair: '#2b2b2b',
};

const HERO_HOOK_POS: [number, number, number] = [-2.25, FLOOR_Y, -1.25];
const HERO_POS: [number, number, number] = [-1.42, FLOOR_Y, -1.80];
const HERO_SIDE_POS: [number, number, number] = [-4.55, FLOOR_Y, -1.80];
const LAPTOP_PT: [number, number, number] = [-3.0, 0.96, -1.92];
const NOTEBOOK_PT: [number, number, number] = [-2.42, 0.80, -1.78];
const MARCO_POS: [number, number, number] = [2.45, FLOOR_Y, -5.05];
const SARAH_POS: [number, number, number] = [5.55, FLOOR_Y, -5.25];
const LEAKER_POS: [number, number, number] = [1.05, FLOOR_Y, -5.15];
const GYM_HERO_POS: [number, number, number] = [-2.45, FLOOR_Y, 3.85];
const SCALE_PT: [number, number, number] = [-2.05, 0.05, 4.68];
const MAP_PT: [number, number, number] = [-0.95, 0.48, 4.10];

export function stage(f: number): Stage {
  const s = shotAt(f), lf = s.lf;
  const P: PersonP[] = [];

  if (s.name === 'hook') {
    P.push({
      who: 'goldman', p: HERO_HOOK_POS, costume: HERO_OFFICE,
      ...seq(lf, [[0, 'point', 'surprised'], [W('hook', 'screams'), 'eureka', 'angry']]),
      talk: true,
      gaze: LAPTOP_PT,
    });
    P.push({who: 'magee', p: MARCO_POS, costume: MARCO_GURU, act: 'present', expr: 'smug', gaze: 'cam'});
  } else if (s.name === 'setup') {
    P.push({
      who: 'magee', p: MARCO_POS, costume: MARCO_GURU,
      ...seq(lf, [[0, 'present', 'happy'], [W('setup', 'Dream'), 'point', 'smug'], [W('setup', 'ninety-seven'), 'talk', 'happy']]),
      gaze: 'cam',
    });
    P.push({
      who: 'goldman', p: HERO_SIDE_POS, costume: HERO_OFFICE,
      ...seq(lf, [[0, 'think', 'worried'], [W('setup', 'wait'), 'cross', 'neutral']]),
      gaze: MARCO_POS,
    });
  } else if (s.name === 'act1') {
    P.push({
      who: 'goldman', p: HERO_POS, costume: HERO_OFFICE,
      ...seq(lf, [[0, 'point', 'neutral'], [W('act1', 'Deadline'), 'think', 'neutral'], [W('act1', 'math'), 'slump', 'worried']]),
      gaze: NOTEBOOK_PT,
    });
    P.push({who: 'magee', p: MARCO_POS, costume: MARCO_GURU, act: 'talk', expr: 'smug'});
  } else if (s.name === 'but1') {
    P.push({
      who: 'magee', p: MARCO_POS, costume: MARCO_GURU,
      ...seq(lf, [[0, 'present', 'happy'], [W('but1', 'Comments'), 'cheer', 'proud']]),
      gaze: SARAH_POS,
    });
    P.push({
      who: 'youngwoman', p: SARAH_POS, costume: SARAH_HYPED,
      ...seq(lf, [[0, 'cheer', 'happy'], [W('but1', 'ate'), 'wave', 'happy']]),
      gaze: 'cam',
    });
    P.push({who: 'goldman', p: HERO_SIDE_POS, costume: HERO_OFFICE, act: 'cross', expr: 'surprised', gaze: MARCO_POS});
  } else if (s.name === 'act2') {
    P.push({
      who: 'magee', p: MARCO_POS, costume: MARCO_GURU,
      ...seq(lf, [[0, 'flex', 'smug'], [W('act2', 'flashes'), 'present', 'happy']]),
      gaze: 'cam',
    });
    P.push({
      who: 'goldman', p: HERO_SIDE_POS, costume: HERO_OFFICE,
      ...seq(lf, [[0, 'think', 'worried'], [W('act2', 'slow'), 'slump', 'sad']]),
      gaze: LAPTOP_PT,
    });
  } else if (s.name === 'but2') {
    P.push({
      who: 'magee', p: MARCO_POS, costume: MARCO_RATTLED, sweat: true,
      ...seq(lf, [[0, 'lookSide', 'worried'], [W('but2', 'deleted'), 'shrug', 'worried']]),
      gaze: 'cam',
    });
    P.push({who: 'youngwoman', p: SARAH_POS, costume: SARAH_DEFLATED, act: 'slump', expr: 'sad', gaze: 'cam'});
    P.push({who: 'goldman', p: HERO_SIDE_POS, costume: HERO_OFFICE, act: 'cross', expr: 'neutral', gaze: MARCO_POS});
  } else if (s.name === 'fakeout') {
    P.push({
      who: 'goldman', p: GYM_HERO_POS, costume: HERO_GYM, sweat: true,
      ...seq(lf, [[0, 'think', 'worried'], [W('fakeout', 'Maybe'), 'shrug', 'sad']]),
      gaze: SCALE_PT,
    });
    P.push({who: 'magee', p: MARCO_POS, costume: MARCO_GURU, act: 'flex', expr: 'smug'});
  } else if (s.name === 'crash') {
    P.push({
      who: 'preacher', p: LEAKER_POS, costume: WHISTLEBLOWER,
      ...seq(lf, [[0, 'point', 'angry'], [W('crash', 'bot'), 'present', 'smirk']]),
      gaze: MARCO_POS,
    });
    P.push({
      who: 'magee', p: MARCO_POS, costume: MARCO_RATTLED, sweat: true,
      ...seq(lf, [[0, 'idle', 'surprised'], [W('crash', 'copy'), 'slump', 'sad']]),
      gaze: 'cam',
    });
    P.push({who: 'goldman', p: GYM_HERO_POS, costume: HERO_GYM, act: 'cross', expr: 'smirk'});
  } else if (s.name === 'mirror') {
    P.push({
      who: 'goldman', p: GYM_HERO_POS, costume: HERO_GYM,
      ...seq(lf, [[0, 'present', 'neutral'], [W('mirror', 'map'), 'point', 'smirk']]),
      gaze: MAP_PT,
    });
    P.push({who: 'magee', p: MARCO_POS, costume: MARCO_RATTLED, act: 'slump', expr: 'sad'});
  } else if (s.name === 'climax') {
    P.push({
      who: 'goldman', p: HERO_POS, costume: HERO_OFFICE,
      ...seq(lf, [[0, 'eureka', 'proud'], [W('climax', 'Outcome'), 'present', 'happy'], [W('climax', 'Comments'), 'wink', 'wink']]),
      gaze: 'cam',
    });
    P.push({who: 'magee', p: MARCO_POS, costume: MARCO_RATTLED, act: 'slump', expr: 'worried'});
  } else {
    P.push({
      who: 'goldman', p: HERO_POS, costume: HERO_OFFICE,
      ...seq(lf, [[0, 'cheer', 'proud'], [W('payoff', 'did'), 'point', 'smirk'], [W('payoff', 'tape'), 'wink', 'wink']]),
      gaze: LAPTOP_PT,
    });
    P.push({who: 'magee', p: MARCO_POS, costume: MARCO_RATTLED, act: 'slump', expr: 'sad'});
  }

  return {people: P, carts: [], meters: [], things: {}, cars: [], clock: 9.5 + (f / 1800) * 5.0, extra: []};
}
