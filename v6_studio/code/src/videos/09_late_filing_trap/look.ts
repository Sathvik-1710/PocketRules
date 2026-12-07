import type {Tod} from '../../engine/look/look';
import type {PresetName, StoryLightSpec} from '../../engine/look/presets';

export const TOD: [number, Tod][] = [[0, 'day']];

export const PRESET_AT = (shotName: string): PresetName => {
  switch (shotName) {
    case 'escalate':
    case 'fakeout':
      return 'courtroom_dramatic';
    case 'flip':
    case 'reveal':
      return 'data_stage';
    case 'hook':
    case 'setup':
    case 'mockery':
    case 'payoff':
    default:
      return 'night_exterior';
  }
};

export const LIGHTS: StoryLightSpec[] = [
  {kind: 'point', pos: [1.55, 2.5, 2.4], color: '#d4b27c', intensity: 4.5, distance: 9, decay: 1.8},
  {kind: 'point', pos: [12.0, 3.2, -9.2], color: '#c8b48e', intensity: 4.2, distance: 12, decay: 1.6},
  {kind: 'point', pos: [-12.0, 2.9, -11.2], color: '#58b4d0', intensity: 4.0, distance: 12, decay: 1.6},
];

export const LAMPS: [number, number, number][] = [];
export const SHAFTS: [number, number, number][] = [];
export const MOOD = (_f: number) => 0;
