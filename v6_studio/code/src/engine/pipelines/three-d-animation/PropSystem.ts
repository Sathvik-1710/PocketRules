import type { ThreeDBeat, GradePreset3D } from './types';

export interface PropElement {
  name: string;
  type: 'held' | 'environment' | 'background';
  position: [number, number, number];
  rotation: [number, number, number];
  scale: number;
  modelPath?: string;
  shape?: string;
}

export function PropSystem({ beats, gradePreset }: { beats: ThreeDBeat[]; gradePreset: GradePreset3D }): PropElement[] {
  const props: PropElement[] = [];

  for (const beat of beats) {
    for (const prop of beat.props) {
      const position = prop.position || [0, 0, 0];
      const rotation = prop.rotation || [0, 0, 0];
      const scale = prop.scale || 1.0;

      if (prop.type === 'held' && beat.characters.length > 0) {
        const holder = beat.characters[0];
        const holdOffset = getHoldOffset(holder.view, holder.id);
        props.push({
          name: prop.name,
          type: 'held',
          position: [
            holder.position[0] + holdOffset[0],
            holder.position[1] + holdOffset[1],
            holder.position[2] + holdOffset[2],
          ],
          rotation: [0, holder.rotation[1] - Math.PI / 2, 0],
          scale: scale * 0.8,
          modelPath: prop.modelPath,
          shape: prop.shape,
        });
      } else if (prop.type === 'environment') {
        props.push({
          name: prop.name,
          type: 'environment',
          position,
          rotation,
          scale,
          modelPath: prop.modelPath,
          shape: prop.shape,
        });
      } else if (prop.type === 'background') {
        props.push({
          name: prop.name,
          type: 'background',
          position,
          rotation,
          scale: scale * 2,
          modelPath: prop.modelPath,
          shape: prop.shape,
        });
      }
    }

    if (beat.location && beat.index === 0) {
      const locationProps = getLocationProps(beat.location);
      props.push(...locationProps);
    }
  }

  return props;
}

function getHoldOffset(view: 'front' | 'side' | 'back', characterId: string): [number, number, number] {
  const offsets: Record<string, [number, number, number]> = {
    'front': [0.3, 0.1, 0.2],
    'side': [0.4, 0.15, 0.1],
    'back': [-0.3, 0.1, -0.2],
  };
  return offsets[view] || offsets.front;
}

function getLocationProps(location: string): PropElement[] {
  const locations: Record<string, PropElement[]> = {
    'trading_floor': [
      { name: 'desk_1', type: 'environment', position: [-3, 0, -2], rotation: [0, 0, 0], scale: 1 },
      { name: 'desk_2', type: 'environment', position: [3, 0, -2], rotation: [0, 0, 0], scale: 1 },
      { name: 'ticker_board', type: 'environment', position: [0, 3, -5], rotation: [0, Math.PI, 0], scale: 2 },
      { name: 'column_1', type: 'environment', position: [-5, 2, -3], rotation: [0, 0, 0], scale: 1.5 },
      { name: 'column_2', type: 'environment', position: [5, 2, -3], rotation: [0, 0, 0], scale: 1.5 },
      { name: 'chalkboard', type: 'environment', position: [0, 2, -6], rotation: [0, Math.PI, 0], scale: 1.5 },
      { name: 'clock', type: 'environment', position: [0, 4, -5], rotation: [0, Math.PI, 0], scale: 0.8 },
      { name: 'gold_stack', type: 'environment', position: [4, 0, -1], rotation: [0, 0, 0], scale: 1 },
    ],
    'vault': [
      { name: 'vault_door', type: 'environment', position: [0, 1, -4], rotation: [0, Math.PI, 0], scale: 2 },
      { name: 'gold_bars_1', type: 'environment', position: [-2, 0, -2], rotation: [0, 0, 0], scale: 1 },
      { name: 'gold_bars_2', type: 'environment', position: [2, 0, -2], rotation: [0, 0, 0], scale: 1 },
      { name: 'deposit_boxes', type: 'environment', position: [0, 1, -3], rotation: [0, 0, 0], scale: 1.5 },
    ],
    'street': [
      { name: 'building_1', type: 'environment', position: [-6, 3, -8], rotation: [0, 0.3, 0], scale: 2 },
      { name: 'building_2', type: 'environment', position: [6, 3, -8], rotation: [0, -0.3, 0], scale: 2 },
      { name: 'streetlight_1', type: 'environment', position: [-4, 2, -3], rotation: [0, 0, 0], scale: 1 },
      { name: 'streetlight_2', type: 'environment', position: [4, 2, -3], rotation: [0, 0, 0], scale: 1 },
      { name: 'cobblestones', type: 'background', position: [0, -0.5, 0], rotation: [-Math.PI / 2, 0, 0], scale: 20 },
    ],
    'office': [
      { name: 'desk', type: 'environment', position: [0, 0, -2], rotation: [0, 0, 0], scale: 1.2 },
      { name: 'bookshelf_1', type: 'environment', position: [-4, 2, -4], rotation: [0, 0, 0], scale: 1.5 },
      { name: 'bookshelf_2', type: 'environment', position: [4, 2, -4], rotation: [0, 0, 0], scale: 1.5 },
      { name: 'window', type: 'environment', position: [0, 2, -5], rotation: [0, Math.PI, 0], scale: 2 },
    ],
    'default': [
      { name: 'floor', type: 'background', position: [0, -0.5, 0], rotation: [-Math.PI / 2, 0, 0], scale: 20 },
      { name: 'backdrop', type: 'background', position: [0, 2, -10], rotation: [0, Math.PI, 0], scale: 15 },
    ],
  };
  return locations[location.toLowerCase()] || locations.default;
}

export function getPropModelPath(name: string): string {
  const modelMap: Record<string, string> = {
    'ledger': 'props/ledger.glb',
    'coin': 'props/coin.glb',
    'jar': 'props/jar.glb',
    'quill': 'props/quill.glb',
    'candle': 'props/candle.glb',
    'scroll': 'props/scroll.glb',
    'map': 'props/map.glb',
    'desk': 'props/desk.glb',
    'vault_door': 'props/vault_door.glb',
    'gold_bars': 'props/gold_bars.glb',
    'ticker_board': 'props/ticker_board.glb',
    'chalkboard': 'props/chalkboard.glb',
    'clock': 'props/clock.glb',
  };
  return `D:/Roshan/PocketRules/v6_studio/code/public/${modelMap[name] || 'props/default.glb'}`;
}

export function validatePropPlacement(props: PropElement[]): { valid: boolean; issues: string[] } {
  const issues: string[] = [];

  for (const prop of props) {
    if (prop.type === 'held' && prop.scale > 1.2) {
      issues.push(`Prop ${prop.name} scale ${prop.scale} too large for held prop (may clip through character)`);
    }
    if (prop.position[1] < -1 && prop.type !== 'background') {
      issues.push(`Prop ${prop.name} below floor level: y=${prop.position[1]}`);
    }
    if (Math.abs(prop.position[0]) > 15 || Math.abs(prop.position[2]) > 15) {
      issues.push(`Prop ${prop.name} outside room bounds: ${prop.position}`);
    }
  }

  return { valid: issues.length === 0, issues };
}