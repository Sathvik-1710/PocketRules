import type {Tod} from '../../engine/look/look';

export const TOD: [number, Tod][] = [
  [0, 'day'],
  [21.0, 'workshop'],
  [41.0, 'golden'],
];

export const INTERIOR = {
  shots: ['fakeout', 'flip', 'reveal'] as string[],
  centre: [12.0, -9.0] as [number, number],
  pool: [12.0, 2.8, -9.0] as [number, number, number],
  lamp: [12.0, 3.6, -8.5] as [number, number, number],
  lampPt: [12.0, 3.4, -8.5] as [number, number, number],
  cool: [12.0, 3.2, -11.5] as [number, number, number],
  warm: [12.0, 2.4, -7.2] as [number, number, number],
};

export const MOOD = (f: number) => {
  const t = f / 30;
  if (t >= 18.0 && t < 38.5) return Math.min(1, (t - 18.0) / 1.5);
  if (t >= 38.5 && t < 41.5) return Math.max(0, 1 - (t - 38.5) / 1.5);
  return 0;
};
