import {toSolids, type Box, type SolidDef} from '../../engine/core/setBuilder';

export const TRUCK_POS: [number, number, number] = [-7.2, 0, 6.4];
export const CAR_RED_POS: [number, number, number] = [5.6, 0, 5.2];
export const CAR_BLUE_POS: [number, number, number] = [10.4, 0, 5.4];

export const ROOM_DEFS: SolidDef[] = [
  // Z1: Post Office Curb & Street (facade rendered cleanly via StorefrontFacade architectural kit)
  {id: 'post_facade', p: [0.0, 2.6, -3.6], s: [9.8, 5.2, 0.8], color: '#7d4436', mat: 'brick', trimColor: '#dcd3c2', solid: true},
  {id: 'post_steps', p: [0.0, 0.14, -2.5], s: [5.4, 0.28, 1.4], color: '#b4afa4', mat: 'concrete', trimColor: '#666c78'},
  {id: 'z1_sidewalk', p: [0.0, 0.03, 0.8], s: [20.0, 0.06, 4.4], color: '#a29e96', mat: 'concrete', solid: false},
  {id: 'z1_asphalt', p: [0.0, 0.015, 6.4], s: [28.0, 0.03, 7.6], color: '#3b414a', mat: 'asphalt', solid: false},
  {id: 'z1_dropbox', p: [1.55, 0.68, 2.05], s: [0.64, 1.36, 0.64], color: '#244b7a', mat: 'ribbed_metal', trimColor: '#c43a2e', solid: true},

  // Vehicles parked clear of Frame 0, hook, and payoff hero lines of sight
  {id: 'z1_delivery_truck', p: [TRUCK_POS[0] + 0.1, 1.25, TRUCK_POS[2]], s: [5.2, 2.5, 1.9], color: '#c8c2b6', solid: true, tag: 'vehicle'},
  {id: 'z1_car_red', p: [CAR_RED_POS[0], 0.8, CAR_RED_POS[2]], s: [4.2, 1.6, 1.9], color: '#963430', solid: true, tag: 'vehicle'},
  {id: 'z1_car_blue', p: [CAR_BLUE_POS[0], 0.8, CAR_BLUE_POS[2]], s: [4.2, 1.6, 1.9], color: '#345a7e', solid: true, tag: 'vehicle'},

  // Tagged Hero Signs (4 corners + center raycast-verified by Gate 1)
  {id: 'sign_hook_curb', p: [-1.95, 1.65, 2.25], s: [1.86, 0.74, 0.10], color: '#cfc6b4', solid: false, tag: 'sign'},
  {id: 'sign_post_marquee', p: [0.0, 2.98, -2.28], s: [3.2, 0.66, 0.10], color: '#202a38', solid: false, tag: 'sign'},
  {id: 'sign_irs_board', p: [-12.0, 2.75, -13.14], s: [3.56, 1.56, 0.08], color: '#142436', solid: false, tag: 'sign'},

  // Z2: Marble Courthouse Ledger Atrium (east, x = 8..16, z = -14..-5)
  {id: 'z2_floor', p: [12.0, 0.03, -9.0], s: [11.0, 0.06, 10.5], color: '#454e59', mat: 'slate', solid: false},
  {id: 'z2_pedestal', p: [12.0, 0.55, -10.8], s: [2.4, 1.10, 1.15], color: '#4a3525', mat: 'wood', trimColor: '#c48e1a'},

  // Z3: IRS Dual-Clock X-Ray Vault (northwest, x = -17..-7, z = -15..-6)
  {id: 'z3_floor', p: [-12.0, 0.03, -10.5], s: [11.0, 0.06, 10.0], color: '#20334d', mat: 'slate', solid: false},
];

export const ROOM_SOLIDS: Box[] = toSolids(ROOM_DEFS);
export const SOLIDS: Box[] = ROOM_SOLIDS;
export const LOGIC_SOLIDS: Box[] = ROOM_SOLIDS;
export const GATE_WAIVERS: {key: string; kind: string; why: string}[] = [];
