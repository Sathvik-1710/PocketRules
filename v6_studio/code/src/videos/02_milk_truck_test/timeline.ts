// 20s pipeline test: "The Leak That Saved Millions" (daylight -> sunset, city shadows, moving cars, center-line stripe).
export const FPS = 30;
export const OLD_TOTAL = 600;

const RAW: [string, number, number][] = [
  // hook (0.0 - 4.0s)
  ['He', 0.1, 0.3], ['followed', 0.3, 0.7], ['a', 0.7, 0.8], ['leaky', 0.8, 1.2], ['milk', 1.2, 1.5], ['truck', 1.5, 1.9],
  ['and', 2.0, 2.2], ['got', 2.2, 2.4], ['an', 2.4, 2.5], ['idea', 2.5, 2.9], ['that', 2.9, 3.1], ['saved', 3.1, 3.5], ['lives.', 3.5, 3.9],
  // chaos (4.0 - 8.0s)
  ['Roads', 4.1, 4.5], ['had', 4.5, 4.7], ['no', 4.7, 4.9], ['lines', 4.9, 5.3], ['at', 5.3, 5.5], ['all.', 5.5, 5.8],
  ['Cars', 6.0, 6.4], ['swerved', 6.4, 6.9], ['down', 6.9, 7.2], ['the', 7.2, 7.4], ['middle.', 7.4, 7.9],
  // paint (8.0 - 12.0s)
  ['So', 8.1, 8.3], ['he', 8.3, 8.5], ['painted', 8.5, 9.0], ['one', 9.0, 9.3], ['white', 9.3, 9.7], ['stripe', 9.7, 10.2],
  ['straight', 10.3, 10.8], ['down', 10.8, 11.1], ['the', 11.1, 11.3], ['street.', 11.3, 11.9],
  // laugh (12.0 - 16.0s)
  ['A', 12.1, 12.2], ['banker', 12.2, 12.7], ['laughed:', 12.7, 13.2],
  ['"Paint', 13.3, 13.8], ["won't", 13.8, 14.2], ['stop', 14.2, 14.6], ['a', 14.6, 14.8], ['steel', 14.8, 15.2], ['bumper!"', 15.2, 15.9],
  // payoff (16.0 - 20.0s)
  ['Yet', 16.1, 16.4], ['every', 16.4, 16.8], ['driver', 16.8, 17.3], ['stayed', 17.3, 17.8], ['in', 17.8, 18.0],
  ['their', 18.0, 18.3], ['own', 18.3, 18.6], ['lane', 18.6, 19.0], ['from', 19.0, 19.3], ['then', 19.3, 19.6], ['on.', 19.6, 19.9],
];

export const WORDS: [string, number, number][] = RAW;
export const CAPS: [number, number][] = [
  [0, 2], [3, 5], [6, 9], [10, 12],
  [13, 15], [16, 18], [19, 21], [22, 23],
  [24, 26], [27, 29], [30, 31], [32, 33],
  [34, 36], [37, 39], [40, 42],
  [43, 45], [46, 48], [49, 51], [52, 53],
];

export const SHOT_START: Record<string, number> = {
  hook: 0,
  chaos: 120,
  paint: 240,
  laugh: 360,
  payoff: 480,
};
export const SHOT_REAL: Record<string, number> = {
  hook: 0.0,
  chaos: 4.0,
  paint: 8.0,
  laugh: 12.0,
  payoff: 16.0,
};
export const WORDS_REAL = WORDS;
export const END_REAL = 20.0;
export const VOICE_END = 20.0;
export const WARP: [number, number][] = [[0, 0], [20, 20]];
export const warp = (t: number) => t;
