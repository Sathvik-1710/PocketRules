import {toSolids, type SolidDef, type Box} from '../../engine/core/setBuilder';
import {PALETTE as P} from './look';

// Compact 8-zone warehouse complex with capped floor albedos (<=0.65) and zero obstacles along continuous camera glides
export const ROOM_DEFS: SolidDef[] = [
  // Z1: EXECUTIVE OFFICE MEZZANINE (x=-2.7..2.7, z=-7.5..-3.5; glass edge overlooks Z2 counter just 4.5m south!)
  {id: 'z1_floor',        p: [0, 0.015, -5.5],      s: [5.4, 0.03, 4.2],    color: '#926e4d', mat: 'wood', repeat: [4, 4], solid: false},
  {id: 'z1_back_wall',    p: [0, 2.2, -7.40],       s: [5.6, 4.4, 0.24],    color: '#9a7452', mat: 'wood', repeat: [5, 2]},
  {id: 'z1_wall_L',       p: [-2.68, 2.2, -5.5],    s: [0.22, 4.4, 4.0],    color: '#9a7452', mat: 'wood', repeat: [3, 2]},
  {id: 'z1_wall_R',       p: [ 2.68, 2.2, -5.5],    s: [0.22, 4.4, 4.0],    color: '#9a7452', mat: 'wood', repeat: [3, 2]},
  {id: 'z1_exec_desk',    p: [0, 0.28, -4.80],      s: [2.40, 0.56, 0.88],  color: '#a87848', mat: 'wood', trimColor: P.amber},

  // Z2: WAREHOUSE CLUB FOOD COURT PAVILION (z=+1.2..+7.5: 4.5m clear of Z1 camera, continuous push over glass!)
  {id: 'z2_floor',        p: [0, 0.012, 4.4],       s: [9.2, 0.02, 7.6],    color: '#524d43', mat: 'checker', repeat: [7, 6], solid: false},
  {id: 'z2_pillar_L',     p: [-4.2, 2.0, 4.60],     s: [0.65, 4.0, 0.55],   color: '#854b3c', mat: 'brick', repeat: [2, 3], trimColor: P.cream},
  {id: 'z2_pillar_R',     p: [ 4.2, 2.0, 4.60],     s: [0.65, 4.0, 0.55],   color: '#854b3c', mat: 'brick', repeat: [2, 3], trimColor: P.cream},
  {id: 'z2_food_counter', p: [0, 0.31, 3.15],       s: [4.3, 0.62, 0.88],   color: P.red, mat: 'plaster', trimColor: P.amber},
  {id: 'z2_banner_beam',  p: [0, 3.05, 1.95],       s: [7.8, 1.0, 0.38],    color: P.burgundy, mat: 'brick', repeat: [6, 1], trimColor: P.goldPop, solid: false},

  // Z3: WAREHOUSE ENTRANCE FACADE & PACKED PARKING LOT (cars parked cleanly at z=12.6 & z=17.2!)
  {id: 'z3_lot_asphalt',  p: [11.0, 0.008, 9.2],    s: [10.4, 0.016, 18.0], color: '#5a606e', mat: 'flat', solid: false},
  {id: 'z3_wh_facade',    p: [10.8, 2.1, -0.8],     s: [8.8, 4.2, 0.45],    color: '#9e907c', mat: 'brick', repeat: [6, 3], trimColor: P.burgundy},
  {id: 'z3_entrance_pad', p: [10.8, 0.025, 0.8],    s: [8.6, 0.05, 3.2],    color: '#756f64', mat: 'checker', repeat: [6, 2], solid: false},
  {id: 'z3_year_plinth',  p: [ 9.9, 0.36, 3.4],     s: [1.5, 0.72, 0.72],   color: P.steel, mat: 'plaster', trimColor: P.orange},
  {id: 'z3_pallet_stack', p: [13.9, 0.42, 3.4],     s: [1.2, 0.84, 1.0],    color: '#8f6c46', mat: 'wood'},

  // Z4: RIVAL STORE ACROSS HIGHWAY (cleanly at z=3.6..10.8 so zero plane overlap w/ Z1!)
  {id: 'z4_lot_floor',    p: [22.2, 0.008, 7.2],    s: [8.4, 0.016, 8.4],   color: '#43444c', mat: 'flat', solid: false},
  {id: 'z4_rival_wall',   p: [22.0, 2.0, 3.8],      s: [6.8, 4.0, 0.40],    color: P.lilacWall, mat: 'brick', repeat: [5, 3], trimColor: P.lilac},
  {id: 'z4_rival_sideR',  p: [25.4, 2.0, 6.8],      s: [0.32, 4.0, 5.8],    color: '#5a5364', mat: 'brick', repeat: [4, 3]},
  {id: 'z4_rival_booth',  p: [22.0, 0.36, 5.2],     s: [2.8, 0.72, 0.82],   color: '#63586d', mat: 'plaster', trimColor: P.lilac},

  // Z5: SUPPLY-CHAIN CUTAWAY DIORAMA (x=16.2..25.4, z=-16.5..-7.5)
  {id: 'z5_studio_floor', p: [20.6, 0.012, -11.8],  s: [9.2, 0.02, 9.2],    color: '#234a52', mat: 'checker', repeat: [8, 8], solid: false},
  {id: 'z5_back_wall',    p: [20.6, 2.2, -15.8],    s: [9.2, 4.4, 0.30],    color: P.teal, mat: 'brick', repeat: [6, 3], trimColor: '#48a4c2'},
  {id: 'z5_side_wall_R',  p: [25.0, 2.2, -11.8],    s: [0.30, 4.4, 8.2],    color: '#1b424a', mat: 'plaster'},
  {id: 'z5_conveyor_bed', p: [20.4, 0.36, -11.2],   s: [4.8, 0.72, 1.15],   color: P.orange, mat: 'plaster', trimColor: P.steel},
  {id: 'z5_dumpster',     p: [17.1, 0.48, -11.2],   s: [1.05, 0.96, 1.05],  color: '#4c5662', mat: 'plaster', trimColor: P.ink},

  // Z6: WAREHOUSE AISLES HALL (x=-2.4..12.4, z=-21.8..-11.6)
  {id: 'z6_slab',         p: [4.8, 0.01, -16.6],    s: [15.4, 0.02, 11.2],  color: '#747a80', mat: 'checker', repeat: [12, 10], solid: false},
  {id: 'z6_back_wall',    p: [4.8, 2.4, -21.2],     s: [15.6, 4.8, 0.32],   color: '#5c6672', mat: 'brick', repeat: [10, 3], trimColor: P.orange},
  {id: 'z6_side_wall_R',  p: [12.3, 2.4, -16.6],    s: [0.32, 4.8, 9.4],    color: '#555e6a', mat: 'plaster'},
  {id: 'z6_rack_L',       p: [0.6, 1.4, -19.4],     s: [3.2, 2.8, 1.1],     color: '#3f4954', mat: 'plaster', solid: true},
  {id: 'z6_rack_C',       p: [5.2, 1.4, -19.4],     s: [3.4, 2.8, 1.1],     color: '#3f4954', mat: 'plaster', solid: true},
  {id: 'z6_rack_R',       p: [9.8, 1.4, -19.4],     s: [3.2, 2.8, 1.1],     color: '#3f4954', mat: 'plaster', solid: true},
  {id: 'z6_endcap_bulk',  p: [3.8, 0.62, -16.1],    s: [1.8, 1.24, 1.1],    color: '#8f6c46', mat: 'wood', trimColor: P.orange},

  // Z7: TOP-DOWN FLOOR-PLAN X-RAY CUTAWAY WAR-ROOM (x=-13.8..-5.0, z=-21.6..-13.0)
  {id: 'z7_floor',        p: [-9.4, 0.012, -17.2],  s: [8.8, 0.02, 9.0],    color: '#294978', mat: 'checker', repeat: [8, 8], solid: false},
  {id: 'z7_bp_wall',      p: [-9.4, 2.2, -20.8],    s: [8.6, 4.4, 0.28],    color: '#243b66', mat: 'plaster', trimColor: '#48a4c2'},
  {id: 'z7_bp_wall_L',    p: [-13.6, 2.2, -16.6],   s: [0.28, 4.4, 7.6],    color: '#142034', mat: 'plaster'},

  // Z8: CHECKOUT HALL & EXIT FOYER (x=-15.8..-5.0, z=-5.8..3.4) + continuous warehouse floor bridge from Z6
  {id: 'z6_z8_walkway',   p: [-2.0, 0.009, -8.5],   s: [16.0, 0.018, 9.0],  color: '#6e747a', mat: 'checker', repeat: [12, 8], solid: false},
  {id: 'z8_floor',        p: [-10.2, 0.015, -1.2],  s: [11.6, 0.025, 9.0],  color: '#484e54', mat: 'checker', repeat: [9, 7], solid: false},
  {id: 'z8_arch_header',  p: [-8.4, 3.85, -5.6],    s: [7.6, 0.9, 0.35],    color: '#46505c', mat: 'plaster', trimColor: P.teal, solid: false},
  {id: 'z8_wall_L',       p: [-16.0, 2.2, -4.0],    s: [0.32, 4.4, 15.0],   color: '#848d96', mat: 'brick', repeat: [10, 3]},
  {id: 'z8_checkout_1',   p: [-7.4, 0.34, -1.55],   s: [2.7, 0.68, 0.84],   color: '#a8a090', mat: 'plaster', trimColor: P.teal},
  {id: 'z8_exit_frame',   p: [-5.1, 2.0, 0.6],      s: [0.34, 4.0, 2.4],    color: '#7e8892', mat: 'plaster', solid: false},
];

export const SOLIDS: Box[] = toSolids(ROOM_DEFS);
export const LOGIC_SOLIDS: Box[] = toSolids(ROOM_DEFS);
export const GATE_WAIVERS: {key: string; kind: string; why: string}[] = [];
