import {shotAt} from '../../engine/core/clock';
import type {PersonP, ActName} from '../../engine/chars/rig';

export type Stage = {
  people: PersonP[];
  carts: any[]; meters: any[]; things: any;
  cars: any[];
  clock: number;
  extra: string[];
};

const seq = (lf: number, steps: [number, ActName, string][]) => {
  let cur = steps[0];
  for (const s of steps) if (lf >= s[0]) cur = s;
  return {act: cur[1], expr: cur[2] as any};
};

export function stage(f: number): Stage {
  const s = shotAt(f), lf = s.lf;
  const P: PersonP[] = [];

  // Desk positions: Row 1 (back) at z=-9.0, Hero at x=-3.5, Dave at x=0.0
  // Floor at y=0, characters stand at y=0.02 (on floor)
  // Desk depth 0.85, so desk back at z=-9.425, front at z=-8.575
  // Character hip at z = -8.0 (well in front of desk)
  const FLOOR_Y = 0.02;
  const HERO_DESK = [-3.5, FLOOR_Y, -9.0];
  const DAVE_DESK = [0.0, FLOOR_Y, -9.0];
  const CHAR_Z_OFFSET = 1.0; // in front of desk front edge

  if (s.name === 'hook') {
    P.push({who: 'goldman', p: [HERO_DESK[0], FLOOR_Y, HERO_DESK[2] + CHAR_Z_OFFSET], ...seq(lf, [[0, 'point', 'proud'], [35, 'cross', 'smirk']]), gaze: 'cam', hold: {p: [-3.5, 0.94, -8.6], ry: 0, sc: 1.0, id: 0, k: 1}});
    P.push({who: 'magee', p: [DAVE_DESK[0], FLOOR_Y, DAVE_DESK[2] + CHAR_Z_OFFSET], act: 'talk', expr: 'angry'});
  } else if (s.name === 'setup') {
    const dx = Math.max(0.65, 2.4 - lf * 0.025);
    P.push({who: 'magee', p: [DAVE_DESK[0] + dx, FLOOR_Y, DAVE_DESK[2] + CHAR_Z_OFFSET], ...seq(lf, [[0, 'walk', 'angry'], [55, 'point', 'angry']]), gaze: 'cam'});
    P.push({who: 'goldman', p: [HERO_DESK[0], FLOOR_Y, HERO_DESK[2] + CHAR_Z_OFFSET], act: 'cross', expr: 'neutral', hold: {p: [-3.5, 0.94, -8.6], ry: 0, sc: 1.0, id: 0, k: 1}});
  } else if (s.name === 'act1') {
    P.push({who: 'goldman', p: [HERO_DESK[0], FLOOR_Y, HERO_DESK[2] + CHAR_Z_OFFSET], ...seq(lf, [[0, 'point', 'neutral'], [45, 'cross', 'smirk']]), gaze: 'cam', hold: {p: [-3.5, 0.94, -8.6], ry: 0, sc: 1.0, id: 0, k: 1}});
    P.push({who: 'magee', p: [DAVE_DESK[0], FLOOR_Y, DAVE_DESK[2] + CHAR_Z_OFFSET], act: 'talk', expr: 'smug'});
  } else if (s.name === 'but1') {
    P.push({who: 'magee', p: [DAVE_DESK[0] - 0.2, FLOOR_Y, DAVE_DESK[2] + CHAR_Z_OFFSET], ...seq(lf, [[0, 'bounce', 'happy'], [55, 'cheer', 'proud']]), gaze: 'cam'});
    P.push({who: 'goldman', p: [HERO_DESK[0], FLOOR_Y, HERO_DESK[2] + CHAR_Z_OFFSET], act: 'cross', expr: 'neutral', hold: {p: [-3.5, 0.94, -8.6], ry: 0, sc: 1.0, id: 0, k: 1}});
  } else if (s.name === 'act2') {
    P.push({who: 'magee', p: [DAVE_DESK[0] - 0.3, FLOOR_Y, DAVE_DESK[2] + CHAR_Z_OFFSET], ...seq(lf, [[0, 'flex', 'smug'], [60, 'point', 'happy']])});
    P.push({who: 'goldman', p: [HERO_DESK[0], FLOOR_Y, HERO_DESK[2] + CHAR_Z_OFFSET], ...seq(lf, [[0, 'idle', 'smirk'], [55, 'talk', 'wink']]), gaze: 'cam', hold: {p: [-3.5, 0.94, -8.6], ry: 0, sc: 1.0, id: 0, k: 1}});
  } else if (s.name === 'but2') {
    P.push({who: 'magee', p: [DAVE_DESK[0] - 0.4, FLOOR_Y, DAVE_DESK[2] + CHAR_Z_OFFSET], act: 'cheer', expr: 'proud'});
    // Preacher & woman further forward (front of floor) to avoid desk_r3c2 at z=-2.0
    P.push({who: 'preacher', p: [-3.0, FLOOR_Y, 3.0], act: 'bounce', expr: 'happy'});
    P.push({who: 'woman', p: [3.0, FLOOR_Y, 3.0], act: 'cheer', expr: 'happy'});
    P.push({who: 'goldman', p: [HERO_DESK[0], FLOOR_Y, HERO_DESK[2] + CHAR_Z_OFFSET], act: 'cross', expr: 'neutral', hold: {p: [-3.5, 0.94, -8.6], ry: 0, sc: 1.0, id: 0, k: 1}});
  } else if (s.name === 'fakeout') {
    P.push({who: 'goldman', p: [HERO_DESK[0] + 0.1, FLOOR_Y, HERO_DESK[2] + CHAR_Z_OFFSET], ...seq(lf, [[0, 'idle', 'worried'], [65, 'shrug', 'sad']]), gaze: 'cam', hold: {p: [-3.5, 0.94, -8.6], ry: 0, sc: 1.0, id: 0, k: 1}});
    P.push({who: 'magee', p: [DAVE_DESK[0] + 0.1, FLOOR_Y, DAVE_DESK[2] + CHAR_Z_OFFSET], act: 'flex', expr: 'smug'});
  } else if (s.name === 'crash') {
    P.push({who: 'magee', p: [DAVE_DESK[0] - 0.3, FLOOR_Y, DAVE_DESK[2] + CHAR_Z_OFFSET], ...seq(lf, [[0, 'idle', 'surprised'], [50, 'slump', 'sad']]), gaze: 'cam'});
    // Preacher further forward
    P.push({who: 'preacher', p: [-3.0, FLOOR_Y, 3.0], act: 'slump', expr: 'worried'});
    P.push({who: 'goldman', p: [HERO_DESK[0], FLOOR_Y, HERO_DESK[2] + CHAR_Z_OFFSET], act: 'idle', expr: 'neutral', hold: {p: [-3.5, 0.94, -8.6], ry: 0, sc: 1.0, id: 0, k: 1}});
  } else if (s.name === 'mirror') {
    // Goldman offset left to avoid col_c3 at (0, 3, 0)
    P.push({who: 'goldman', p: [-2.5, FLOOR_Y, 1.0], ...seq(lf, [[0, 'talk', 'neutral'], [65, 'point', 'smirk']]), gaze: 'cam', hold: {p: [-3.5, 0.94, -8.6], ry: 0, sc: 1.0, id: 0, k: 1}});
    P.push({who: 'magee', p: [1.75, FLOOR_Y, -0.85], act: 'slump', expr: 'sad'});
  } else if (s.name === 'climax') {
    const hx = Math.min(-1.5, -2.5 + lf * 0.018); // stay left of center column
    P.push({who: 'goldman', p: [hx, FLOOR_Y, 0.5], ...seq(lf, [[0, 'walk', 'proud'], [55, 'point', 'wink']]), gaze: 'cam', hold: {p: [-3.5, 0.94, -8.6], ry: 0, sc: 1.0, id: 0, k: 1}});
    P.push({who: 'magee', p: [1.35, FLOOR_Y, -0.45], act: 'slump', expr: 'worried'});
  } else {
    P.push({who: 'goldman', p: [-2.0, FLOOR_Y, 1.0], ...seq(lf, [[0, 'cheer', 'proud'], [60, 'cross', 'wink']]), gaze: 'cam', hold: {p: [-3.5, 0.94, -8.6], ry: 0, sc: 1.0, id: 0, k: 1}});
    P.push({who: 'magee', p: [1.35, FLOOR_Y, -0.45], act: 'slump', expr: 'sad'});
  }

  return {people: P, carts: [], meters: [], things: {}, cars: [], clock: 9.5 + (f / 1800) * 5.0, extra: []};
}