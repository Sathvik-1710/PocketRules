import type {Tod} from '../../engine/look/look';
import {SHOT_REAL as R} from './timeline';

// Lighting temperature shifts across beats:
// Cool blue Night Diner hook -> Sunny curb & warm lounge rewind -> Night Diner/Vault tension -> Golden Sunset Brick Stoop -> Night Diner M5 loop!
export const TOD: [number, Tod][] = [
  [0, 'workshop'],
  [R.setup, 'day'],
  [R.fakeout, 'workshop'],
  [R.reveal, 'golden'],
  [R.payoff, 'workshop'],
];

export const PALETTE = {
  stone:    '#e4d8c2',
  brick:    '#8f4232',
  cream:    '#f2ead2',
  gold:     '#d4a017',
  goldPop:  '#FFD84D',
  burgundy: '#8b2932',
  teal:     '#2f6f73',
  green:    '#2e8b57',
  red:      '#c0392b',
  walnut:   '#5e4028',
  slate:    '#323c52',
  ink:      '#231c24',
  diner:    '#203048',
  curb:     '#969084',
} as const;

export const INTERIOR = {
  shots: [] as string[],
  centre: [0, 0] as [number, number],
  pool: [0, 0, 0] as [number, number, number],
  warm: [0, 2.8, 0] as [number, number, number],
  lamp: [0, 2.8, 0] as [number, number, number],
  lampPt: [0, 2.4, 0] as [number, number, number],
};

// Cool night mood tint strictly during Night Diner / Vault tension shots (`hook`, `fakeout`, `payoff`)
export const MOOD = (f: number) => {
  const t = f / 30;
  return (t < R.setup || (t >= R.fakeout && t < R.flip) || t >= R.payoff) ? 0.55 : 0;
};
