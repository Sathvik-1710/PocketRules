import {toSolids, type SolidDef} from '../../engine/core/setBuilder';
import {PALETTE as P} from './look';

export const ROOM_DEFS: SolidDef[] = [
  // ===== BRIGHT STORYBOOK ROOM ENVELOPE =====
  {id: 'back_wall',  p: [0, 2.75, -10.0], s: [20, 5.5, 0.3], color: P.paper, mat: 'plaster', repeat: [4, 2]},
  {id: 'left_wall',  p: [-10.0, 2.75, 0], s: [0.3, 5.5, 20], color: P.paper, mat: 'plaster', repeat: [2, 4]},
  {id: 'right_wall', p: [10.0, 2.75, 0],  s: [0.3, 5.5, 20], color: P.paper, mat: 'plaster', repeat: [2, 4]},

  // ===== PROTAGONIST HOME OFFICE DESK (left front, top surface = y 0.78) =====
  {id: 'hero_desk', p: [-3.0, 0.36, -2.0], s: [2.3, 0.72, 1.04], color: P.walnut, mat: 'wood', trimColor: P.oak},

  // ===== MARCO'S INFLUENCER STUDIO DESK (back right, top surface = y 0.78) =====
  {id: 'marco_desk', p: [3.75, 0.36, -6.0], s: [3.1, 0.72, 1.04], color: P.walnut, mat: 'wood', trimColor: P.brass},

  // ===== GYM ZONE (south enclosed gym corner z=2.5..6.2) =====
  {id: 'gym_wall',      p: [-1.8, 2.75, 6.2],  s: [10.4, 5.5, 0.24], color: '#cbb99e', mat: 'brick', repeat: [6, 3], solid: false},
  {id: 'gym_side_wall', p: [-6.8, 2.75, 4.2],  s: [0.24, 5.5, 5.0],  color: '#cbb99e', mat: 'brick', repeat: [3, 3], solid: false},
  {id: 'gym_mirror',    p: [-1.8, 2.45, 6.02], s: [5.6, 3.3, 0.08],  color: '#9bb3c7', mat: 'flat', solid: false},
  {id: 'gym_bench',     p: [-0.95, 0.225, 4.1], s: [1.35, 0.45, 0.48], color: P.night, mat: 'velvet', solid: false},
  {id: 'dumbbell_rack', p: [0.75, 0.48, 5.2],  s: [1.5, 0.96, 0.56], color: P.walnut, mat: 'wood', trimColor: P.brass, solid: false},
];

export const SOLIDS = toSolids(ROOM_DEFS);
export const LOGIC_SOLIDS = SOLIDS;
export const GATE_WAIVERS: Record<string, string> = {};
