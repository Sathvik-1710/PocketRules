import {toSolids, type Box, type SolidDef} from '../../engine/core/setBuilder';

export const CAR_COUPE_POS: [number, number, number] = [1.85, 0, 0.65];
export const CAR_BG_POS: [number, number, number] = [-7.8, 0, 5.6];

export const ROOM_DEFS: SolidDef[] = [
  // Zone 1: Showroom & Finance Curb
  {id: 'facade_auto', p: [0.0, 2.6, -3.6], s: [9.8, 5.2, 0.8], color: '#8a5244', mat: 'brick', trimColor: '#cfc6b4', solid: true},
  {id: 'curb_steps', p: [0.0, 0.14, -2.5], s: [5.4, 0.28, 1.4], color: '#b4afa4', mat: 'concrete', trimColor: '#666c78'},
  {id: 'z1_sidewalk', p: [0.0, 0.03, 0.8], s: [24.0, 0.06, 4.4], color: '#b2aea6', mat: 'concrete', solid: false},
  {id: 'z1_asphalt', p: [0.0, 0.015, 6.4], s: [30.0, 0.03, 7.6], color: '#5c6470', mat: 'asphalt', solid: false},

  // Grounded vehicles parked clear of Frame 0 hero line-of-sight
  {id: 'car_coupe', p: [CAR_COUPE_POS[0], 0.8, CAR_COUPE_POS[2]], s: [4.2, 1.6, 1.9], color: '#963430', solid: true, tag: 'vehicle'},
  {id: 'car_sedan_bg', p: [CAR_BG_POS[0], 0.8, CAR_BG_POS[2]], s: [4.2, 1.6, 1.9], color: '#345a7e', solid: true, tag: 'vehicle'},

  // Tagged hero signs verified against occlusion gate
  {id: 'sign_curb_topic', p: [-2.15, 1.65, 2.1], s: [1.86, 0.74, 0.10], color: '#cfc6b4', solid: false, tag: 'sign'},
  {id: 'sign_xray_board', p: [-12.0, 2.65, -13.14], s: [3.56, 1.56, 0.08], color: '#142436', solid: false, tag: 'sign'},

  // Zone 2: Cash-Flow X-Ray Cutaway Vault
  {id: 'z2_floor', p: [-12.0, 0.03, -10.5], s: [11.0, 0.06, 10.0], color: '#20334d', mat: 'slate', solid: false},
  {id: 'z2_pedestal', p: [-12.0, 0.45, -11.4], s: [3.6, 0.90, 1.2], color: '#4a3525', mat: 'wood', trimColor: '#a87e22'},
];

export const ROOM_SOLIDS: Box[] = toSolids(ROOM_DEFS);
export const SOLIDS: Box[] = ROOM_SOLIDS;
export const LOGIC_SOLIDS: Box[] = ROOM_SOLIDS;
export const GATE_WAIVERS: {key: string; kind: string; why: string}[] = [];
