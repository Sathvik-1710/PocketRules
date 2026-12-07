import type {Tod} from '../../engine/look/look';
import type {PresetName, StoryLightSpec} from '../../engine/look/presets';

export const TOD: [number, Tod][] = [[0, 'day']];

export const PRESET_AT = (shotName: string): PresetName => {
  switch (shotName) {
    case 'flip':
    case 'reveal':
      return 'data_stage';
    case 'hook':
    case 'loop':
    default:
      return 'day_exterior';
  }
};

export const LIGHTS: StoryLightSpec[] = [
  {kind: 'point', pos: [-0.2, 2.8, 2.4], color: '#d8c49a', intensity: 3.6, distance: 11, decay: 1.8},
  {kind: 'point', pos: [-12.0, 3.1, -10.8], color: '#72c2d8', intensity: 4.4, distance: 12, decay: 1.6},
];

export const LAMPS: [number, number, number][] = [];
export const SHAFTS: [number, number, number][] = [];
export const MOOD = (_f: number) => 0;
