import {toSolids, type Box, type SolidDef} from '../../engine/core/setBuilder';

export const ROOM_DEFS: SolidDef[] = [
  // Z1: Post Office Facade + Sidewalk Curb (Maya stands at z = 2.0)
  {id: 'post_facade', p: [0.0, 2.6, -3.4], s: [9.6, 5.2, 0.8], color: '#7a4234', mat: 'brick', trimColor: '#262b34', repeat: [4, 2]},
  {id: 'post_steps', p: [0.0, 0.14, -2.3], s: [6.8, 0.28, 1.4], color: '#a8a296', mat: 'concrete', trimColor: '#5e6470', repeat: [3, 1]},
  {id: 'z1_sidewalk', p: [0.0, 0.03, 0.8], s: [18.0, 0.06, 4.4], color: '#9a968e', mat: 'concrete', repeat: [6, 2], solid: false},
  {id: 'z1_asphalt', p: [0.0, 0.015, 6.2], s: [24.0, 0.03, 7.2], color: '#3b414a', mat: 'asphalt', repeat: [6, 3], solid: false},
  // Mailbox pillar (curbside right)
  {id: 'z1_dropbox', p: [1.55, 0.68, 2.05], s: [0.64, 1.36, 0.64], color: '#244b7a', mat: 'ribbed_metal', trimColor: '#c43a2e', solid: false},

  // Z2: Towering Courthouse Marble Ledger Atrium (east, x = 8..16, z = -13..-5)
  {id: 'z2_floor', p: [12.0, 0.03, -9.0], s: [11.0, 0.06, 10.0], color: '#454e59', mat: 'slate', repeat: [4, 4], solid: false},
  {id: 'z2_backwall', p: [12.0, 2.8, -14.2], s: [11.0, 5.6, 0.6], color: '#2a333f', mat: 'marble', trimColor: '#c48e1a', repeat: [3, 2]},
  {id: 'z2_pedestal', p: [12.0, 0.55, -10.8], s: [2.6, 1.10, 1.2], color: '#4a3525', mat: 'wood', trimColor: '#c48e1a', repeat: [2, 1]},

  // Z3: IRS Dual-Clock X-Ray Vault (northwest, cleanly left of Z1 facade: x = -17..-7, z = -15..-6)
  {id: 'z3_floor', p: [-12.0, 0.03, -10.5], s: [10.0, 0.06, 9.5], color: '#20334d', mat: 'slate', repeat: [3, 3], solid: false},
  {id: 'z3_backwall', p: [-12.0, 2.8, -15.4], s: [10.0, 5.6, 0.6], color: '#1b2636', mat: 'ribbed_metal', trimColor: '#3ec2e0', repeat: [4, 2]},
];

export const ROOM_SOLIDS: Box[] = toSolids(ROOM_DEFS);
export const SOLIDS: Box[] = ROOM_SOLIDS;
export const LOGIC_SOLIDS: Box[] = ROOM_SOLIDS;
export const GATE_WAIVERS: {key: string; kind: string; why: string}[] = [];
