import {toSolids, type SolidDef, type Box} from '../../engine/core/setBuilder';
import {townSolids} from '../../engine/kits/downtown/townData';
import {PALETTE as P} from './look';

export const ROOM_DEFS: SolidDef[] = [
  // ===== ZONE 1 INTERIOR: HOTEL GRAND LUXURY LOUNGE (fits exact open Town lot x=-4.1..4.1, z=-3.6..4.12) =====
  {id: 'lounge_floor',  p: [0, 0.01, 0.3],      s: [8.1, 0.02, 7.6], color: '#cbb99e', mat: 'checker', repeat: [5, 5], solid: false},
  {id: 'lounge_back',   p: [0, 2.5, -3.5],      s: [8.2, 5.0, 0.3],  color: '#efe3cb', mat: 'plaster', trimColor: P.walnut},
  {id: 'lounge_left',   p: [-4.05, 2.5, 0.3],   s: [0.24, 5.0, 7.6], color: P.cream, mat: 'plaster'},
  {id: 'lounge_right',  p: [4.05, 2.5, 0.3],    s: [0.24, 5.0, 7.6], color: P.cream, mat: 'plaster'},
  // Hotel marble facade piers at z = 4.12 (central doorway x = -1.6..1.6 open!)
  {id: 'hotel_pier_L',  p: [-2.85, 2.4, 4.12],  s: [2.4, 4.8, 0.32], color: P.stone, mat: 'brick', trimColor: P.gold},
  {id: 'hotel_pier_R',  p: [2.85, 2.4, 4.12],   s: [2.4, 4.8, 0.32], color: P.stone, mat: 'brick', trimColor: P.gold},
  {id: 'hotel_lintel',  p: [0, 4.3, 4.12],      s: [8.2, 2.8, 0.36], color: P.stone, mat: 'plaster', trimColor: P.gold},
  {id: 'hotel_canopy',  p: [0, 3.05, 5.1],      s: [3.8, 0.28, 1.9], color: P.burgundy, mat: 'velvet', trimColor: P.gold, solid: false},
  {id: 'red_carpet',    p: [0, 0.015, 5.5],     s: [1.6, 0.03, 4.2], color: P.burgundy, mat: 'velvet', solid: false},
  // Grounded Valet Tip Podium on red carpet sidewalk + outdoor cafe patio & Leo's table
  {id: 'valet_podium',  p: [0.38, 0.41, 6.18],  s: [0.46, 0.82, 0.42], color: P.walnut, mat: 'wood', trimColor: P.gold},
  {id: 'lounge_ped',    p: [0, 0.48, -1.6],     s: [1.4, 0.96, 0.72],  color: P.walnut, mat: 'wood', trimColor: P.gold},
  {id: 'vip_booth_L',   p: [-2.6, 0.45, -1.3],  s: [1.4, 0.90, 0.95],  color: P.burgundy, mat: 'velvet', solid: false},
  {id: 'vip_booth_R',   p: [2.6, 0.45, -1.3],   s: [1.4, 0.90, 0.95],  color: P.burgundy, mat: 'velvet', solid: false},
  {id: 'vip_table_L',   p: [-2.6, 0.36, -0.35], s: [0.85, 0.72, 0.6],  color: P.walnut, mat: 'wood', trimColor: P.gold},
  {id: 'cafe_table',    p: [2.95, 0.38, 6.2],   s: [0.85, 0.76, 0.85], color: P.walnut, mat: 'wood', trimColor: P.gold},
  {id: 'leo_table',     p: [-4.3, 0.40, 5.4],   s: [1.15, 0.80, 0.65], color: P.walnut, mat: 'wood', trimColor: P.gold},

  // ===== ZONE 2 INTERIOR: RETRO NIGHT DINER (open corridor x=-16..-6.5, z=-20..-11) =====
  {id: 'diner_floor',   p: [-11.5, 0.01, -15.5], s: [9.2, 0.02, 8.2], color: '#273042', mat: 'checker', repeat: [6, 6], solid: false},
  {id: 'diner_back',    p: [-11.5, 2.7, -19.2],  s: [9.4, 5.4, 0.32], color: '#22334d', mat: 'brick', repeat: [4, 2]},
  {id: 'diner_left',    p: [-15.9, 2.7, -15.2],  s: [0.3, 5.4, 8.2],  color: '#1e2c44', mat: 'plaster'},
  {id: 'diner_right',   p: [-7.1, 2.7, -15.2],   s: [0.3, 5.4, 8.2],  color: '#1e2c44', mat: 'plaster'},
  {id: 'diner_counter', p: [-11.5, 0.36, -15.9], s: [3.6, 0.72, 0.86], color: P.walnut, mat: 'wood', trimColor: P.teal},
  {id: 'diner_booth_L', p: [-14.6, 0.44, -14.8], s: [1.4, 0.88, 1.2],  color: '#9e2a2b', mat: 'velvet'},
  {id: 'diner_booth_T', p: [-14.6, 0.36, -16.1], s: [1.1, 0.72, 0.7],  color: P.cream, mat: 'flat'},
  {id: 'diner_booth_R', p: [-8.3, 0.44, -14.8],  s: [1.4, 0.88, 1.2],  color: '#9e2a2b', mat: 'velvet'},

  // ===== ZONE 3 INTERIOR: 3D X-RAY VAULT CUTAWAY (open corridor x=7.0..15.2, z=-33..-22) =====
  {id: 'xray_floor',    p: [11.0, 0.01, -27.5], s: [8.2, 0.02, 9.2], color: '#1b2434', mat: 'flat', solid: false},
  {id: 'xray_back',     p: [11.0, 2.7, -31.8],  s: [8.4, 5.4, 0.32], color: '#141e2e', mat: 'plaster'},
  {id: 'xray_left',     p: [6.9, 2.7, -27.5],   s: [0.3, 5.4, 9.0],  color: '#182436', mat: 'plaster'},
  {id: 'xray_right',    p: [15.1, 2.7, -27.5],  s: [0.3, 5.4, 9.0],  color: '#182436', mat: 'plaster'},
  {id: 'xray_plinth',   p: [11.0, 0.32, -29.2], s: [4.0, 0.64, 0.9], color: P.slate, mat: 'flat', trimColor: P.gold},
];

export const SOLIDS: Box[] = [...townSolids(), ...toSolids(ROOM_DEFS)];
export const LOGIC_SOLIDS: Box[] = [...townSolids().filter((b) => b[2] < 1.0 && !b[6].startsWith('far car')), ...toSolids(ROOM_DEFS)];
export const GATE_WAIVERS: {key: string; kind: string; why: string}[] = [];
