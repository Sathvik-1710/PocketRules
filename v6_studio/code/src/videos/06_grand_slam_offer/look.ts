import type {Tod} from '../../engine/look/look';

// Story-driven time of day: bright daylight for the work/scam contrast, shifting to
// warm golden-hour on climax + payoff (the earned 90-day win).
// Engine Tod = 'day' | 'golden' | 'workshop' | 'indoor' ONLY.
export const TOD: [number, Tod][] = [[0, 'day'], [53.86, 'golden']];

// ===== POCKET RULES SIGNATURE PALETTE =====
// Bright, clean storybook: warm cream walls + light oak + brass + forest-green + brick-red,
// with #FFD84D gold pop reserved for 2D caption numbers/power words. All matte, bloom-safe.
export const PALETTE = {
  paper:    '#e8dcc0',  // warm cream (walls / paper props)
  brass:    '#c9a227',  // bright brass trim / frames
  gold:     '#d4a017',  // hero gold (coins, trophy, compass)
  goldPop:  '#FFD84D',  // caption number pop (2D only)
  green:    '#2e8b57',  // sea-green accent (hero side / success / $20 bill)
  red:      '#c0392b',  // brick-red (rival / alert / loss)
  walnut:   '#6b4a2b',  // walnut wood (desks / shelves / trim)
  oak:      '#b8a888',  // light oak / warm stone (wainscoting / neutral)
  ink:      '#2b2b2b',  // ink / text
  cream:    '#f2ead2',  // soft highlight (matte, never pure white)
  night:    '#26304a',  // deep navy (screens / suits / night sky)
  floor:    '#c2a878',  // light wood floor
} as const;

// Keep INTERIOR.shots empty so full bright DAY_C2 / GOLDEN_C2 storybook light floods the open-rafter room
// instead of dimming the sun to 0.28. Zone practical pointLights in SetBefore add warm depth.
export const INTERIOR = {
  shots: [] as string[],
  centre: [0, -2] as [number, number],
  pool: [0, 0, -2] as [number, number, number],
  warm: [0, 2.8, -2] as [number, number, number],
  lamp: [0, 2.9, -2] as [number, number, number],
  lampPt: [0, 2.6, -2] as [number, number, number],
};

export const MOOD = (_f: number) => 0;
