import {townSolids} from '../../engine/kits/downtown/townData';

type Box = [number, number, number, number, number, number, string];

// Store walls, aisle shelves, and checkout counter (matching kits/grocery/store.tsx)
const STORE_SOLIDS: Box[] = [
  [-4.1, -1.2, 0, 3.6, 3.9, 4.1, 'store front L'],
  [1.2, 4.1, 0, 3.6, 3.9, 4.1, 'store front R'],
  [-4.1, 4.1, 0, 3.6, -14.1, -13.9, 'store back'],
  [-4.1, -3.9, 0, 3.6, -14.1, 4.1, 'store wall L'],
  [3.9, 4.1, 0, 3.6, -14.1, 4.1, 'store wall R'],
  [-1.6, -1.05, 0, 2.2, -11.9, -2.2, 'aisle shelf L'],
  [1.05, 1.6, 0, 2.2, -11.9, -2.2, 'aisle shelf R'],
  [-3.26, -1.54, 0, 1.05, 1.18, 2.02, 'checkout counter'],
];

export const SOLIDS: Box[] = [...townSolids(), ...STORE_SOLIDS];
export const LOGIC_SOLIDS: Box[] = townSolids().filter((b) => b[2] < 1.0 && !b[6].startsWith('far car'));
export const GATE_WAIVERS: {key: string; kind: string; why: string}[] = [];
