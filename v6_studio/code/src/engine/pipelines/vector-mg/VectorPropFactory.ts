import type { Beat, GradePreset } from './types';

export interface VectorProp {
  type: 'character' | 'prop' | 'background';
  shape: string;
  x: number;
  y: number;
  scale: number;
  rotation: number;
  fill: string;
  stroke: string;
  strokeWidth: number;
}

export function VectorPropFactory({ beats, gradePreset }: { beats: Beat[]; gradePreset: GradePreset }): VectorProp[] {
  const props: VectorProp[] = [];
  const canvasWidth = 1080;
  const canvasHeight = 1920;

  for (const beat of beats) {
    for (const char of beat.characters) {
      const palette = gradePreset.characterPalette[char.id] || gradePreset.characterPalette.goldman;
      props.push({
        type: 'character',
        shape: getCharacterShape(char.view, char.expression),
        x: canvasWidth * 0.5 + (char.position.x * 100),
        y: canvasHeight * 0.6 + (char.position.y * 100),
        scale: 1.0,
        rotation: char.view === 'side' ? (char.position.x > 0 ? -15 : 15) : 0,
        fill: palette.fill,
        stroke: palette.stroke,
        strokeWidth: gradePreset.lineWeight.base,
      });
    }

    for (const prop of beat.props) {
      const palette = gradePreset.propPalette[prop.name] || gradePreset.propPalette.default;
      if (prop.type === 'held' && beat.characters.length > 0) {
        const holder = beat.characters[0];
        props.push({
          type: 'prop',
          shape: prop.shape || getPropShape(prop.name),
          x: canvasWidth * 0.5 + (holder.position.x * 100) + 80,
          y: canvasHeight * 0.55 + (holder.position.y * 100),
          scale: 0.6,
          rotation: -20,
          fill: palette.fill,
          stroke: palette.stroke,
          strokeWidth: gradePreset.lineWeight.base * 0.8,
        });
      } else if (prop.type === 'environment') {
        props.push({
          type: 'background',
          shape: prop.shape || getEnvironmentShape(prop.name),
          x: canvasWidth * 0.5,
          y: canvasHeight * 0.5,
          scale: 2.0,
          rotation: 0,
          fill: palette.fill,
          stroke: palette.stroke,
          strokeWidth: gradePreset.lineWeight.base * 0.5,
        });
      }
    }

    if (beat.location && beat.index === 0) {
      props.push({
        type: 'background',
        shape: getLocationShape(beat.location),
        x: canvasWidth * 0.5,
        y: canvasHeight * 0.5,
        scale: 2.5,
        rotation: 0,
        fill: gradePreset.background,
        stroke: 'transparent',
        strokeWidth: 0,
      });
    }
  }

  return props;
}

function getCharacterShape(view: 'front' | 'side' | 'back', expression: string): string {
  const headRadius = 0.45;
  const bodyHeight = 1.2;
  const bodyWidth = 0.6;

  if (view === 'front') {
    return `
      M 0 ${-headRadius}
      Q ${headRadius} ${-headRadius} ${headRadius} 0
      Q ${headRadius} ${headRadius} 0 ${headRadius}
      Q ${-headRadius} ${headRadius} ${-headRadius} 0
      Q ${-headRadius} ${-headRadius} 0 ${-headRadius}
      M ${-bodyWidth/2} ${headRadius}
      L ${-bodyWidth/2} ${headRadius + bodyHeight}
      L ${bodyWidth/2} ${headRadius + bodyHeight}
      L ${bodyWidth/2} ${headRadius}
      Z
    `.trim();
  } else if (view === 'side') {
    return `
      M 0 ${-headRadius}
      Q ${headRadius * 1.2} ${-headRadius} ${headRadius * 1.2} 0
      Q ${headRadius * 1.2} ${headRadius} 0 ${headRadius}
      Q ${-headRadius * 0.3} ${headRadius} ${-headRadius * 0.3} 0
      Q ${-headRadius * 0.3} ${-headRadius} 0 ${-headRadius}
      M ${-headRadius * 0.3} ${headRadius}
      L ${bodyWidth * 0.8} ${headRadius + bodyHeight * 0.9}
      L ${bodyWidth * 0.8} ${headRadius + bodyHeight}
      L ${-headRadius * 0.3} ${headRadius + bodyHeight}
      Z
    `.trim();
  } else {
    return `
      M 0 ${-headRadius}
      Q ${headRadius} ${-headRadius} ${headRadius} 0
      Q ${headRadius} ${headRadius} 0 ${headRadius}
      Q ${-headRadius} ${headRadius} ${-headRadius} 0
      Q ${-headRadius} ${-headRadius} 0 ${-headRadius}
      M ${-bodyWidth/2} ${headRadius}
      L ${-bodyWidth/2} ${headRadius + bodyHeight}
      L ${bodyWidth/2} ${headRadius + bodyHeight}
      L ${bodyWidth/2} ${headRadius}
      Z
    `.trim();
  }
}

function getPropShape(name: string): string {
  const shapes: Record<string, string> = {
    'jar': `
      M -0.3 -0.8
      Q -0.5 -0.6 -0.5 0
      Q -0.5 0.6 -0.3 0.8
      L 0.3 0.8
      Q 0.5 0.6 0.5 0
      Q 0.5 -0.6 0.3 -0.8
      Z
      M -0.15 -0.8
      L -0.15 -1.0
      L 0.15 -1.0
      L 0.15 -0.8
    `,
    'dragon': `
      M -0.4 0
      Q -0.6 -0.2 -0.4 -0.4
      Q -0.2 -0.6 0 -0.4
      Q 0.2 -0.6 0.4 -0.4
      Q 0.6 -0.2 0.4 0
      Q 0.2 0.2 0 0
      Q -0.2 0.2 -0.4 0
      Z
    `,
    'map': `
      M -0.6 -0.4
      L 0.6 -0.4
      L 0.6 0.4
      L -0.6 0.4
      Z
      M -0.4 -0.2
      L 0.4 -0.2
      M -0.4 0
      L 0.4 0
      M -0.4 0.2
      L 0.4 0.2
    `,
    'coin': `
      M 0 -0.3
      Q 0.3 -0.3 0.3 0
      Q 0.3 0.3 0 0.3
      Q -0.3 0.3 -0.3 0
      Q -0.3 -0.3 0 -0.3
      Z
      M -0.15 -0.15
      L 0.15 0.15
      M 0.15 -0.15
      L -0.15 0.15
    `,
    'scroll': `
      M -0.4 -0.5
      Q -0.5 -0.5 -0.5 -0.3
      L -0.5 0.3
      Q -0.5 0.5 -0.4 0.5
      L 0.4 0.5
      Q 0.5 0.5 0.5 0.3
      L 0.5 -0.3
      Q 0.5 -0.5 0.4 -0.5
      Z
      M -0.3 -0.4
      L 0.3 -0.4
      M -0.3 -0.1
      L 0.3 -0.1
      M -0.3 0.2
      L 0.3 0.2
    `,
    'default': `
      M -0.3 -0.3
      L 0.3 -0.3
      L 0.3 0.3
      L -0.3 0.3
      Z
    `,
  };
  return shapes[name] || shapes.default;
}

function getEnvironmentShape(name: string): string {
  const shapes: Record<string, string> = {
    'court': `
      M -1 -1
      L 1 -1
      L 1 0
      Q 0.8 0.2 0 0.3
      Q -0.8 0.2 -1 0
      Z
      M -0.8 -0.8
      L -0.8 -0.2
      M 0.8 -0.8
      L 0.8 -0.2
    `,
    'street': `
      M -1 0
      L 1 0
      L 1 1
      L -1 1
      Z
      M -1 0.1
      L -1 0.3
      M -0.5 0.1
      L -0.5 0.3
      M 0 0.1
      L 0 0.3
      M 0.5 0.1
      L 0.5 0.3
      M 1 0.1
      L 1 0.3
    `,
    'market': `
      M -1 -0.2
      L 1 -0.2
      Q 0.8 0.1 0 0.3
      Q -0.8 0.1 -1 0
      Z
      M -0.6 -0.5
      L -0.6 -0.2
      M 0.6 -0.5
      L 0.6 -0.2
    `,
    'workshop': `
      M -1 -0.3
      L 1 -0.3
      L 1 1
      L -1 1
      Z
      M -0.8 -0.3
      L -0.8 -0.8
      M 0.8 -0.3
      L 0.8 -0.8
      M -0.4 -0.3
      L 0.4 -0.3
      M -0.4 -0.6
      L 0.4 -0.6
    `,
    'default': `
      M -1 -1
      L 1 -1
      L 1 1
      L -1 1
      Z
    `,
  };
  return shapes[name] || shapes.default;
}

function getLocationShape(location: string): string {
  return getEnvironmentShape(location.toLowerCase());
}