import type {GradeParams} from './ink';

export type PresetName = 'night_exterior' | 'day_exterior' | 'courtroom_dramatic' | 'data_stage';

export type StoryLightSpec = {
  kind: 'point' | 'spot';
  pos: [number, number, number];
  target?: [number, number, number];
  color?: string;
  intensity?: number;
  distance?: number;
  decay?: number;
  angle?: number;
  penumbra?: number;
  castShadow?: boolean;
  minMood?: number;
  maxMood?: number;
};

export type LightingPreset = {
  name: PresetName;
  bg: string;
  fog: {color: string; near: number; far: number};
  amb: {color: string; intensity: number};
  hemi: {sky: string; ground: string; intensity: number};
  sun: {color: string; intensity: number; off: [number, number, number]; shadowRadius: number};
  rim: {color: string; intensity: number};
  bounce: {color: string; intensity: number};
  charTint: string;
  halo: {color: string; opacity: number};
  bloomIntensity: number;
  bloomThreshold: number;
  grade: GradeParams;
};

export const LIGHT_PRESETS: Record<PresetName, LightingPreset> = {
  night_exterior: {
    name: 'night_exterior',
    bg: '#1c2a4a',
    fog: {color: '#203056', near: 26, far: 135},
    amb: {color: '#8e9ec0', intensity: 0.72},
    hemi: {sky: '#96aacc', ground: '#4a546c', intensity: 1.05},
    sun: {color: '#d8deea', intensity: 3.65, off: [9, 8.5, 6.5], shadowRadius: 10},
    rim: {color: '#8ca6dc', intensity: 1.08},
    bounce: {color: '#647496', intensity: 0.36},
    charTint: '#dce2f0',
    halo: {color: '#829cd6', opacity: 0.18},
    bloomIntensity: 0.18,
    bloomThreshold: 0.92,
    grade: {ky: [0.05, 0.14, 0.31, 0.56, 0.81, 0.94, 1.0], sat: [0.74, 0.82, 0.80], tintS: [0.008, -0.002], tintM: [0.004, 0.0], tintH: [0.0, 0.0], vig: [0.20, 0.25]},
  },
  day_exterior: {
    name: 'day_exterior',
    bg: '#8fa9cc',
    fog: {color: '#9db6d6', near: 24, far: 150},
    amb: {color: '#9aa4c2', intensity: 0.26},
    hemi: {sky: '#889cc8', ground: '#8c7a6b', intensity: 0.92},
    sun: {color: '#dcccb4', intensity: 4.4, off: [8, 8.4, 7.6], shadowRadius: 11},
    rim: {color: '#b4c2dc', intensity: 0.62},
    bounce: {color: '#c4a482', intensity: 0.22},
    charTint: '#d8d4cc',
    halo: {color: '#b8c8e0', opacity: 0.14},
    bloomIntensity: 0.20,
    bloomThreshold: 0.94,
    grade: {ky: [0.0, 0.06, 0.20, 0.48, 0.78, 0.95, 1.0], sat: [1.02, 1.08, 1.04], tintS: [0.012, 0.012], tintM: [0.004, 0.004], tintH: [0.0, 0.004], vig: [0.30, 0.38]},
  },
  courtroom_dramatic: {
    name: 'courtroom_dramatic',
    bg: '#232e42',
    fog: {color: '#263248', near: 20, far: 105},
    amb: {color: '#7e8ca6', intensity: 0.48},
    hemi: {sky: '#7a8cb0', ground: '#564438', intensity: 0.84},
    sun: {color: '#d4bc96', intensity: 3.3, off: [7, 7.5, 6.0], shadowRadius: 10},
    rim: {color: '#88a0d4', intensity: 0.82},
    bounce: {color: '#b28e66', intensity: 0.28},
    charTint: '#d6d2c8',
    halo: {color: '#c4b496', opacity: 0.14},
    bloomIntensity: 0.16,
    bloomThreshold: 0.94,
    grade: {ky: [0.03, 0.10, 0.25, 0.52, 0.80, 0.95, 1.0], sat: [0.94, 1.02, 0.98], tintS: [0.016, 0.004], tintM: [0.005, 0.003], tintH: [-0.003, 0.006], vig: [0.28, 0.34]},
  },
  data_stage: {
    name: 'data_stage',
    bg: '#1e2c40',
    fog: {color: '#22334a', near: 24, far: 120},
    amb: {color: '#8ea6be', intensity: 0.68},
    hemi: {sky: '#8eaac4', ground: '#425264', intensity: 1.00},
    sun: {color: '#d8e4ee', intensity: 3.55, off: [6, 9, 7], shadowRadius: 8},
    rim: {color: '#7ab8cc', intensity: 0.96},
    bounce: {color: '#587892', intensity: 0.34},
    charTint: '#dce4ec',
    halo: {color: '#78bcd0', opacity: 0.15},
    bloomIntensity: 0.18,
    bloomThreshold: 0.92,
    grade: {ky: [0.05, 0.14, 0.30, 0.56, 0.81, 0.95, 1.0], sat: [0.78, 0.88, 0.84], tintS: [0.008, -0.005], tintM: [0.004, -0.002], tintH: [-0.002, 0.003], vig: [0.20, 0.26]},
  },
};

export function presetAt(spec: PresetName | ((shot: string) => PresetName) | Record<string, PresetName> | undefined, shotName: string): LightingPreset | null {
  if (!spec) return null;
  let key: PresetName | undefined;
  if (typeof spec === 'string') key = spec;
  else if (typeof spec === 'function') key = spec(shotName);
  else key = spec[shotName];
  return key && LIGHT_PRESETS[key] ? LIGHT_PRESETS[key] : null;
}
