import type {Tod} from '../../engine/look/look';
import type {V3} from '../../engine/core/clock';
import type {StoryLightSpec} from '../../engine/look/presets';

export const TOD: [number, Tod][] = [[0, 'day']];
export const INTERIOR = {
  shots: ['hook', 'doors', 'cart', 'empty', 'milk', 'aisle', 'shelf', 'checkout'],
  centre: [0, -4] as [number, number],
  pool: [0, 0, -4] as [number, number, number],
  lamp: [0, 2.9, -4] as [number, number, number],
  lampPt: [0, 2.8, -4] as [number, number, number],
  cool: [0, 2.4, 2] as [number, number, number],
  warm: [0, 2.8, -6] as [number, number, number],
};
export const LAMPS: V3[] = [[0, 2.95, -10], [0, 2.95, -6], [0, 2.95, -2], [0, 2.95, 1.5]];
export const SHAFTS: [number, number][] = [[-0.9, -3], [0.7, -7], [0.2, 0]];
export const LIGHTS: StoryLightSpec[] = [
  {kind: 'spot', pos: [2.6, 3.0, 2.3], target: [2.6, 0, 2.7], angle: 0.62, penumbra: 1, decay: 1.6, distance: 9, intensity: 22, color: '#d89b52', minMood: 0.02},
  {kind: 'point', pos: [2.6, 2.6, 4.6], intensity: 4, distance: 7, color: '#7892d8', minMood: 0.02},
  {kind: 'point', pos: [0, 2.8, 1.5], intensity: 5, distance: 9, color: '#d8b47c', maxMood: 0.98},
];
export const MOOD = (_f: number) => 0;
