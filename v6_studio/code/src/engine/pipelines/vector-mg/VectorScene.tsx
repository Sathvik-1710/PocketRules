import { Canvas, useFrame } from 'remotion';
import { useVideoConfig } from 'remotion';
import { ProceduralCamera } from './ProceduralCamera';
import { CaptionEngine } from './CaptionEngine';
import { VectorPropFactory } from './VectorPropFactory';
import { GradePresets } from './GradePresets';
import type { Beat, VectorSceneProps } from './types';

export const VectorScene: React.FC<VectorSceneProps> = ({
  beats,
  durationInFrames,
  fps,
  width,
  height,
  grade = 'saturated_flat_vector_palette',
}) => {
  const { durationInFrames: configDuration, fps: configFps, width: configWidth, height: configHeight } = useVideoConfig();
  const gradePreset = GradePresets[grade] || GradePresets.saturated_flat_vector_palette;

  const camera = ProceduralCamera({ beats, width: configWidth, height: configHeight });
  const captions = CaptionEngine({ beats, fps: configFps });
  const props = VectorPropFactory({ beats, gradePreset });

  return (
    <Canvas
      width={configWidth}
      height={configHeight}
      style={{
        background: gradePreset.background,
        transformOrigin: 'center center',
        transform: `scale(${camera.scale}) translate(${camera.translateX}px, ${camera.translateY}px)`,
      }}
    >
      <defs>
        <filter id="cel-shadow" x="-50%" y="-50%" width="200%" height="200%">
          <feOffset dx={gradePreset.celShadow.dx} dy={gradePreset.celShadow.dy} />
          <feFlood flood-color={gradePreset.celShadow.color} flood-opacity={gradePreset.celShadow.opacity} />
          <feComposite in2="SourceAlpha" operator="in" />
          <feMerge>
            <feMergeNode />
            <feMergeNode in="SourceGraphic" />
          </feMerge>
        </filter>
        <filter id="caption-glow">
          <feDropShadow dx="0" dy="0" stdDeviation="3" flood-color={gradePreset.captionStroke} flood-opacity="0.8"/>
        </filter>
      </defs>

      <g filter="url(#cel-shadow)">
        {props.map((prop, i) => (
          <VectorProp key={i} {...prop} gradePreset={gradePreset} />
        ))}
      </g>

      {captions.map((cap, i) => (
        <Caption key={i} {...cap} gradePreset={gradePreset} width={configWidth} />
      ))}
    </Canvas>
  );
};

interface VectorPropProps {
  type: 'character' | 'prop' | 'background';
  shape: string;
  x: number;
  y: number;
  scale: number;
  rotation: number;
  fill: string;
  stroke: string;
  strokeWidth: number;
  gradePreset: ReturnType<typeof GradePresets.saturated_flat_vector_palette>;
}

const VectorProp: React.FC<VectorPropProps> = ({
  type,
  shape,
  x,
  y,
  scale,
  rotation,
  fill,
  stroke,
  strokeWidth,
  gradePreset,
}) => (
  <g
    transform={`translate(${x}, ${y}) scale(${scale}) rotate(${rotation})`}
    style={{
      filter: type === 'character' ? 'url(#cel-shadow)' : 'none',
    }}
  >
    <path
      d={shape}
      fill={fill}
      stroke={stroke}
      strokeWidth={strokeWidth}
      strokeLinejoin="round"
      strokeLinecap="round"
      vectorEffect="non-scaling-stroke"
    />
  </g>
);

interface CaptionProps {
  text: string;
  x: number;
  y: number;
  startFrame: number;
  endFrame: number;
  gradePreset: ReturnType<typeof GradePresets.saturated_flat_vector_palette>;
  width: number;
}

const Caption: React.FC<CaptionProps> = ({
  text,
  x,
  y,
  startFrame,
  endFrame,
  gradePreset,
  width,
}) => {
  const { currentFrame } = useFrame();
  const visible = currentFrame >= startFrame && currentFrame <= endFrame;

  if (!visible) return null;

  return (
    <text
      x={x}
      y={y}
      textAnchor="middle"
      dominantBaseline="central"
      fontFamily={gradePreset.captionFont}
      fontSize={gradePreset.captionSize}
      fontWeight="bold"
      fill={gradePreset.captionFill}
      stroke={gradePreset.captionStroke}
      strokeWidth={gradePreset.captionStrokeWidth}
      paintOrder="stroke"
      style={{
        filter: 'url(#caption-glow)',
      }}
    >
      {text}
    </text>
  );
};

export default VectorScene;