import type {Tod} from '../../engine/look/look';

// Section 16.2: ONE locked exposure/light rig across all 8 zones; control mood with physical paint & hue, never exposure jumps!
export const TOD: [number, Tod][] = [
  [0, 'indoor'],
];

export const PALETTE = {
  walnut:    '#4f351f',
  cream:     '#c8bfa9',
  stone:     '#827a6c',
  burgundy:  '#6e2027',
  red:       '#b82d24',
  amber:     '#d48e24',
  goldPop:   '#ffd84d',
  teal:      '#1e565e',
  tealBright:'#28787a',
  navy:      '#152034',
  suitNavy:  '#1c2d4a',
  vestGreen: '#235a3f',
  lilac:     '#8c799c',
  lilacWall: '#6f667a',
  asphalt:   '#363b44',
  chrome:    '#a6aeb8',
  steel:     '#4f5966',
  orange:    '#c86222',
  yellow:    '#d9b032',
  ink:       '#1e1620',
} as const;

export const INTERIOR = {
  shots: [] as string[],
  centre: [0, -4.8] as [number, number],
  pool: [0, 0, -4.8] as [number, number, number],
  warm: [0, 2.5, -4.8] as [number, number, number],
  lamp: [-0.98, 1.05, -5.05] as [number, number, number],
  lampPt: [-0.98, 0.95, -5.05] as [number, number, number],
};

// Uniform subtle cool balance (0.35) pulls indoor sun/point lights into 85-100 target luma with zero 0.5s swings!
export const MOOD = (_f: number) => 0.35;
