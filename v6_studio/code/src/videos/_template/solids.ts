import {townSolids} from '../../engine/kits/downtown/townData';
type Box = [number, number, number, number, number, number, string];

const GROCERY_SOLIDS: Box[] = [
  [-1.75, -0.92, 0, 2.3, -11.85, -2.25, 'left aisle shelf'],
  [0.92, 1.75, 0, 2.3, -11.85, -2.25, 'right aisle shelf'],
  [-3.25, -1.55, 0, 1.08, 1.2, 2.02, 'checkout counter'],
  [-4.1, -3.9, 0, 3.6, -14.1, 4.1, 'store left wall'],
  [3.9, 4.1, 0, 3.6, -14.1, 4.1, 'store right wall'],
  [-4.1, 4.1, 0, 3.6, -14.1, -13.6, 'store back wall'],
  [-4.1, -1.2, 0, 3.6, 3.9, 4.1, 'store front-left wall'],
  [1.2, 4.1, 0, 3.6, 3.9, 4.1, 'store front-right wall'],
];

export const SOLIDS: Box[] = [...townSolids(), ...GROCERY_SOLIDS];
export const LOGIC_SOLIDS: Box[] = [...townSolids().filter((b) => b[2] < 1.0 && !b[6].startsWith('far car')), ...GROCERY_SOLIDS];
export const GATE_WAIVERS: {key: string; kind: string; why: string}[] = [];