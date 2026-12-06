import type {Tod} from '../../engine/look/look';
export const TOD: [number, Tod][] = [[0, 'day']];
export const INTERIOR = {
  shots: ['hook', 'laugh', 'limit', 'idea', 'reject', 'actors', 'greeter', 'flip', 'boom', 'aha'],
  centre: [0, -4] as [number, number],
  pool: [0, 0, -4] as [number, number, number],
  lamp: [0, 2.9, -4] as [number, number, number],
  lampPt: [0, 2.8, -4] as [number, number, number],
  cool: [0, 2.4, 2] as [number, number, number],
  warm: [0, 2.8, -6] as [number, number, number],
};
export const MOOD = (_f: number) => 0;