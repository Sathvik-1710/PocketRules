import {toSolids, type SolidDef} from '../../engine/core/setBuilder';

export const ROOM_DEFS: SolidDef[] = [
  // ===== BACK WALL (North) - Giant Stock Board Wall =====
  // Marble back wall
  {id: 'back_wall',  p: [0, 3.0, -11.5], s: [22.0, 6.0, 0.5], color: '#8f8476', mat: 'marble', repeat: [8, 3]},
  // "WALL ST. FLOOR" brass plaque
  {id: 'sign_board', p: [0, 5.2, -11.3], s: [4.0, 0.9, 0.15], color: '#24303c', mat: 'slate', label: 'WALL ST. FLOOR', solid: false},
  // GIANT MULTI-ROW LED STOCK BOARD (centerpiece) - 3 rows visible
  {id: 'stock_board_row1', p: [-6.0, 3.8, -11.2], s: [3.5, 1.1, 0.15], color: '#0d1b2a', mat: 'slate', label: 'STOCKS', solid: false},
  {id: 'stock_board_row2', p: [-6.0, 2.6, -11.2], s: [3.5, 1.1, 0.15], color: '#0d1b2a', mat: 'slate', label: 'STOCKS', solid: false},
  {id: 'stock_board_row3', p: [-6.0, 1.4, -11.2], s: [3.5, 1.1, 0.15], color: '#0d1b2a', mat: 'slate', label: 'STOCKS', solid: false},
  {id: 'stock_board_row4', p: [2.5, 3.8, -11.2], s: [3.5, 1.1, 0.15], color: '#0d1b2a', mat: 'slate', label: 'STOCKS', solid: false},
  {id: 'stock_board_row5', p: [2.5, 2.6, -11.2], s: [3.5, 1.1, 0.15], color: '#0d1b2a', mat: 'slate', label: 'STOCKS', solid: false},
  {id: 'stock_board_row6', p: [2.5, 1.4, -11.2], s: [3.5, 1.1, 0.15], color: '#0d1b2a', mat: 'slate', label: 'STOCKS', solid: false},
  // Brass railings along the board (full width)
  {id: 'rail_l', p: [-9.5, 2.0, -11.0], s: [0.1, 4.0, 0.1], color: '#b08423', mat: 'metal', shape: 'cyl'},
  {id: 'rail_r', p: [9.5, 2.0, -11.0], s: [0.1, 4.0, 0.1], color: '#b08423', mat: 'metal', shape: 'cyl'},
  {id: 'rail_top', p: [0, 4.5, -11.0], s: [19.0, 0.1, 0.1], color: '#b08423', mat: 'metal', shape: 'box'},
  {id: 'rail_bot', p: [0, 0.5, -11.0], s: [19.0, 0.1, 0.1], color: '#b08423', mat: 'metal', shape: 'box'},

  // ===== SIDE WALLS (East/West) - Wood paneling with blueprint boards =====
  {id: 'left_wall',  p: [-11.5, 3.0, 0], s: [0.5, 6.0, 22.0], color: '#5c402c', mat: 'wood', repeat: [3, 8]},
  {id: 'right_wall', p: [11.5, 3.0, 0],  s: [0.5, 6.0, 22.0], color: '#5c402c', mat: 'wood', repeat: [3, 8]},
  // Blueprint/chart boards on side walls (multiple)
  {id: 'blueprint_l1', p: [-11.3, 3.5, -6.0], s: [0.12, 2.2, 2.0], color: '#1a2a3a', mat: 'slate', label: 'CHARTS', solid: false},
  {id: 'blueprint_l2', p: [-11.3, 3.5, -2.0], s: [0.12, 2.2, 2.0], color: '#1a2a3a', mat: 'slate', label: 'CHARTS', solid: false},
  {id: 'blueprint_l3', p: [-11.3, 3.5, 2.0], s: [0.12, 2.2, 2.0], color: '#1a2a3a', mat: 'slate', label: 'CHARTS', solid: false},
  {id: 'blueprint_r1', p: [11.3, 3.5, -6.0], s: [0.12, 2.2, 2.0], color: '#1a2a3a', mat: 'slate', label: 'CHARTS', solid: false},
  {id: 'blueprint_r2', p: [11.3, 3.5, -2.0], s: [0.12, 2.2, 2.0], color: '#1a2a3a', mat: 'slate', label: 'CHARTS', solid: false},
  {id: 'blueprint_r3', p: [11.3, 3.5, 2.0], s: [0.12, 2.2, 2.0], color: '#1a2a3a', mat: 'slate', label: 'CHARTS', solid: false},

  // ===== MARBLE COLUMNS (4 rows deep) =====
  // Row 1 (near back wall)
  {id: 'col_l1', p: [-7.0, 3.0, -9.0], s: [0.7, 6.0, 0.7], color: '#9c9182', mat: 'marble', shape: 'cyl'},
  {id: 'col_r1', p: [7.0, 3.0, -9.0],  s: [0.7, 6.0, 0.7], color: '#9c9182', mat: 'marble', shape: 'cyl'},
  {id: 'col_c1', p: [0.0, 3.0, -9.0],  s: [0.7, 6.0, 0.7], color: '#9c9182', mat: 'marble', shape: 'cyl'},
  // Row 2
  {id: 'col_l2', p: [-7.0, 3.0, -4.5], s: [0.7, 6.0, 0.7], color: '#9c9182', mat: 'marble', shape: 'cyl'},
  {id: 'col_r2', p: [7.0, 3.0, -4.5],  s: [0.7, 6.0, 0.7], color: '#9c9182', mat: 'marble', shape: 'cyl'},
  {id: 'col_c2', p: [0.0, 3.0, -4.5],  s: [0.7, 6.0, 0.7], color: '#9c9182', mat: 'marble', shape: 'cyl'},
  // Row 3
  {id: 'col_l3', p: [-7.0, 3.0, 0.0], s: [0.7, 6.0, 0.7], color: '#9c9182', mat: 'marble', shape: 'cyl'},
  {id: 'col_r3', p: [7.0, 3.0, 0.0],  s: [0.7, 6.0, 0.7], color: '#9c9182', mat: 'marble', shape: 'cyl'},
  {id: 'col_c3', p: [0.0, 3.0, 0.0],  s: [0.7, 6.0, 0.7], color: '#9c9182', mat: 'marble', shape: 'cyl'},
  // Row 4 (front)
  {id: 'col_l4', p: [-7.0, 3.0, 4.5], s: [0.7, 6.0, 0.7], color: '#9c9182', mat: 'marble', shape: 'cyl'},
  {id: 'col_r4', p: [7.0, 3.0, 4.5],  s: [0.7, 6.0, 0.7], color: '#9c9182', mat: 'marble', shape: 'cyl'},
  {id: 'col_c4', p: [0.0, 3.0, 4.5],  s: [0.7, 6.0, 0.7], color: '#9c9182', mat: 'marble', shape: 'cyl'},

  // ===== TRADER DESKS - 4 ROWS DEEP, 3 ACROSS = 12 DESKS =====
  // Row 1 (back - near stock board) - Hero & Dave + 1 bg
  {id: 'hero_desk', p: [-3.5, 0.45, -9.0], s: [1.6, 0.9, 0.85], color: '#4f3220', mat: 'wood', trimColor: '#b08423'},
  {id: 'dave_desk', p: [0.0, 0.45, -9.0],  s: [1.6, 0.9, 0.85], color: '#4f3220', mat: 'wood', trimColor: '#b08423'},
  {id: 'desk_r1c3', p: [3.5, 0.45, -9.0],  s: [1.6, 0.9, 0.85], color: '#4f3220', mat: 'wood', trimColor: '#b08423'},
  // Row 2
  {id: 'desk_r2c1', p: [-3.5, 0.45, -5.5], s: [1.6, 0.9, 0.85], color: '#4f3220', mat: 'wood', trimColor: '#b08423'},
  {id: 'desk_r2c2', p: [0.0, 0.45, -5.5],  s: [1.6, 0.9, 0.85], color: '#4f3220', mat: 'wood', trimColor: '#b08423'},
  {id: 'desk_r2c3', p: [3.5, 0.45, -5.5],  s: [1.6, 0.9, 0.85], color: '#4f3220', mat: 'wood', trimColor: '#b08423'},
  // Row 3
  {id: 'desk_r3c1', p: [-3.5, 0.45, -2.0], s: [1.6, 0.9, 0.85], color: '#4f3220', mat: 'wood', trimColor: '#b08423'},
  {id: 'desk_r3c2', p: [0.0, 0.45, -2.0],  s: [1.6, 0.9, 0.85], color: '#4f3220', mat: 'wood', trimColor: '#b08423'},
  {id: 'desk_r3c3', p: [3.5, 0.45, -2.0],  s: [1.6, 0.9, 0.85], color: '#4f3220', mat: 'wood', trimColor: '#b08423'},
  // Row 4 (front)
  {id: 'desk_r4c1', p: [-3.5, 0.45, 1.5], s: [1.6, 0.9, 0.85], color: '#4f3220', mat: 'wood', trimColor: '#b08423'},
  {id: 'desk_r4c2', p: [0.0, 0.45, 1.5],  s: [1.6, 0.9, 0.85], color: '#4f3220', mat: 'wood', trimColor: '#b08423'},
  {id: 'desk_r4c3', p: [3.5, 0.45, 1.5],  s: [1.6, 0.9, 0.85], color: '#4f3220', mat: 'wood', trimColor: '#b08423'},

  // ===== SPECIALTY STATIONS =====
  // Ticker tape machine station (left side)
  {id: 'ticker_station', p: [-9.0, 1.0, -7.0], s: [1.2, 2.0, 1.0], color: '#3a2a20', mat: 'wood', trimColor: '#b08423'},
  // Chalkboard price board (right side)
  {id: 'chalkboard', p: [9.0, 2.5, -7.0], s: [2.0, 3.0, 0.15], color: '#1a1a2e', mat: 'slate', label: 'PRICES', solid: false},
  // Runner boy station (front center)
  {id: 'runner_station', p: [0.0, 0.45, 5.0], s: [1.0, 0.9, 1.0], color: '#4f3220', mat: 'wood', trimColor: '#b08423'},

  // ===== OVERHEAD =====
  // Skylight / ceiling grid (implied by floor size)
  {id: 'ceiling_grid', p: [0, 6.5, 0], s: [24, 0.2, 24], color: '#3a3a3a', mat: 'metal', repeat: [8, 8], solid: false},
];

export const SOLIDS = toSolids(ROOM_DEFS);
export const LOGIC_SOLIDS = SOLIDS;
export const GATE_WAIVERS: Record<string, string> = {};