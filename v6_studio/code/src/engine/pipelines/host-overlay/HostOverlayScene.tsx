import { Canvas, useFrame, useVideoConfig } from 'remotion';
import { HostCamera } from './HostCamera';
import { OverlayEngine } from './OverlayEngine';
import { CodeRenderer } from './CodeRenderer';
import { HostGradePresets, type HostGradePreset } from './HostGradePresets';
import type { HostBeat, HostOverlaySceneProps } from './types';

export const HostOverlayScene: React.FC<HostOverlaySceneProps> = ({
  beats,
  durationInFrames,
  fps,
  width,
  height,
  grade = 'host_noir_grade',
  hostVideoPath,
  hostAudioPath,
}) => {
  const { durationInFrames: configDuration, fps: configFps, width: configWidth, height: configHeight } = useVideoConfig();
  const gradePreset = HostGradePresets[grade] || HostGradePresets.host_noir_grade;

  const camera = HostCamera({ beats, width: configWidth, height: configHeight });
  const overlays = OverlayEngine({ beats, fps: configFps, gradePreset });
  const codeBlocks = CodeRenderer({ beats, gradePreset });

  return (
    <Canvas
      width={configWidth}
      height={configHeight}
      style={{
        background: gradePreset.background,
        position: 'relative',
      }}
    >
      <video
        src={hostVideoPath}
        style={{
          width: '100%',
          height: '100%',
          objectFit: 'cover',
          filter: `contrast(${gradePreset.hostContrast}) brightness(${gradePreset.hostBrightness}) saturate(${gradePreset.hostSaturation})`,
          transform: `scale(${camera.scale}) translate(${camera.translateX}px, ${camera.translateY}px)`,
        }}
        autoPlay
        muted
        playsInline
      />

      <audio
        src={hostAudioPath}
        autoPlay
        volume={1.0}
      />

      <g style={{ transform: `scale(${camera.scale}) translate(${camera.translateX}px, ${camera.translateY}px)` }}>
        {overlays.map((overlay, i) => (
          <OverlayElement key={i} {...overlay} gradePreset={gradePreset} />
        ))}

        {codeBlocks.map((code, i) => (
          <CodeBlockElement key={i} {...code} gradePreset={gradePreset} width={configWidth} height={configHeight} />
        ))}
      </g>

      <LowerThirdEngine beats={beats} gradePreset={gradePreset} width={configWidth} height={configHeight} fps={configFps} />
    </Canvas>
  );
};

interface OverlayElementProps {
  type: 'arrow' | 'circle' | 'box' | 'text' | 'number' | 'line';
  x: number;
  y: number;
  width: number;
  height: number;
  rotation: number;
  color: string;
  strokeWidth: number;
  startFrame: number;
  endFrame: number;
  animation: 'fade' | 'slide' | 'draw' | 'pulse' | 'pop';
  label?: string;
  gradePreset: HostGradePreset;
}

const OverlayElement: React.FC<OverlayElementProps> = ({
  type,
  x,
  y,
  width,
  height,
  rotation,
  color,
  strokeWidth,
  startFrame,
  endFrame,
  animation,
  label,
  gradePreset,
}) => {
  const { currentFrame } = useFrame();
  const visible = currentFrame >= startFrame && currentFrame <= endFrame;
  const progress = visible ? Math.min(1, (currentFrame - startFrame) / Math.max(1, (endFrame - startFrame) / 2)) : 0;

  if (!visible) return null;

  const getAnimationTransform = () => {
    switch (animation) {
      case 'fade':
        return `opacity(${progress})`;
      case 'slide':
        return `translateX(${(1 - progress) * 50}px) opacity(${progress})`;
      case 'draw':
        return `stroke-dashoffset(${100 * (1 - progress)}%)`;
      case 'pulse':
        return `scale(${1 + Math.sin(currentFrame * 0.3) * 0.05 * progress})`;
      case 'pop':
        return `scale(${progress > 0.5 ? 1 : progress * 2}) opacity(${progress})`;
      default:
        return '';
    }
  };

  const shapes: Record<string, JSX.Element> = {
    arrow: (
      <path
        d="M 0 -10 L 20 0 L 0 10 L 5 0 Z"
        fill={color}
        stroke="none"
        transform={`translate(${width/2}, ${height/2}) rotate(${rotation})`}
      />
    ),
    circle: (
      <circle
        cx={width/2}
        cy={height/2}
        r={Math.min(width, height) / 2 - strokeWidth}
        fill="none"
        stroke={color}
        strokeWidth={strokeWidth}
        strokeDasharray={animation === 'draw' ? `${Math.PI * Math.min(width, height)} ${Math.PI * Math.min(width, height)}` : 'none'}
      />
    ),
    box: (
      <rect
        x={strokeWidth/2}
        y={strokeWidth/2}
        width={width - strokeWidth}
        height={height - strokeWidth}
        fill="none"
        stroke={color}
        strokeWidth={strokeWidth}
        rx={gradePreset.boxRadius}
        strokeDasharray={animation === 'draw' ? `${2*(width+height)} ${2*(width+height)}` : 'none'}
      />
    ),
    line: (
      <line
        x1={0}
        y1={height/2}
        x2={width}
        y2={height/2}
        stroke={color}
        strokeWidth={strokeWidth}
        strokeDasharray={animation === 'draw' ? `${width} ${width}` : 'none'}
      />
    ),
  };

  return (
    <g
      transform={`translate(${x}, ${y})`}
      style={{
        transform: getAnimationTransform(),
        transformOrigin: 'center center',
      }}
    >
      {shapes[type] || shapes.box}
      {label && (
        <text
          x={width/2}
          y={height/2}
          textAnchor="middle"
          dominantBaseline="central"
          fill={color}
          fontSize={Math.min(width, height) * 0.4}
          fontWeight="bold"
        >
          {label}
        </text>
      )}
    </g>
  );
};

interface CodeBlockElementProps {
  lines: string[];
  x: number;
  y: number;
  width: number;
  height: number;
  language: string;
  theme: 'dark' | 'light';
  startFrame: number;
  endFrame: number;
  highlightLines: number[];
  gradePreset: HostGradePreset;
}

const CodeBlockElement: React.FC<CodeBlockElementProps> = ({
  lines,
  x,
  y,
  width: blockWidth,
  height: blockHeight,
  language,
  theme,
  startFrame,
  endFrame,
  highlightLines,
  gradePreset,
}) => {
  const { currentFrame } = useFrame();
  const visible = currentFrame >= startFrame && currentFrame <= endFrame;
  const progress = visible ? Math.min(1, (currentFrame - startFrame) / Math.max(1, (endFrame - startFrame) / 3)) : 0;

  if (!visible) return null;

  const visibleLines = Math.max(1, Math.floor(lines.length * progress));

  return (
    <foreignObject
      x={x}
      y={y}
      width={blockWidth}
      height={blockHeight}
      style={{
        opacity: progress,
        transform: `translateX(${(1 - progress) * 30}px)`,
      }}
    >
      <div
        style={{
          width: '100%',
          height: '100%',
          background: theme === 'dark' ? gradePreset.codeBgDark : gradePreset.codeBgLight,
          borderRadius: gradePreset.codeRadius,
          padding: gradePreset.codePadding,
          fontFamily: gradePreset.codeFont,
          fontSize: gradePreset.codeSize,
          lineHeight: gradePreset.codeLineHeight,
          color: theme === 'dark' ? gradePreset.codeFgDark : gradePreset.codeFgLight,
          overflow: 'hidden',
          border: `1px solid ${gradePreset.codeBorder}`,
          boxShadow: gradePreset.codeShadow,
        }}
      >
        {lines.slice(0, visibleLines).map((line, i) => (
          <div
            key={i}
            style={{
              opacity: highlightLines.includes(i) ? 1 : 0.7,
              background: highlightLines.includes(i) ? gradePreset.codeHighlight : 'transparent',
              borderRadius: 3,
              padding: '0 4px',
            }}
          >
            {line}
          </div>
        ))}
      </div>
    </foreignObject>
  );
};

interface LowerThirdEngineProps {
  beats: HostBeat[];
  gradePreset: HostGradePreset;
  width: number;
  height: number;
  fps: number;
}

const LowerThirdEngine: React.FC<LowerThirdEngineProps> = ({
  beats,
  gradePreset,
  width,
  height,
  fps,
}) => {
  const { currentFrame } = useFrame();

  const activeBeat = beats.find(b => b.startFrame <= currentFrame && b.endFrame >= currentFrame);
  if (!activeBeat) return null;

  return (
    <g>
      {activeBeat.lowerThirds.map((lt, i) => (
        <LowerThird
          key={i}
          text={lt.text}
          x={width * lt.x}
          y={height * lt.y}
          width={width * lt.width}
          height={height * lt.height}
          startFrame={lt.startFrame}
          endFrame={lt.endFrame}
          currentFrame={currentFrame}
          fps={fps}
          gradePreset={gradePreset}
        />
      ))}
    </g>
  );
};

interface LowerThirdProps {
  text: string;
  x: number;
  y: number;
  width: number;
  height: number;
  startFrame: number;
  endFrame: number;
  currentFrame: number;
  fps: number;
  gradePreset: HostGradePreset;
}

const LowerThird: React.FC<LowerThirdProps> = ({
  text,
  x,
  y,
  width,
  height,
  startFrame,
  endFrame,
  currentFrame,
  fps,
  gradePreset,
}) => {
  const visible = currentFrame >= startFrame && currentFrame <= endFrame;
  const progress = visible ? Math.min(1, (currentFrame - startFrame) / (fps * 0.3)) : 0;

  if (!visible) return null;

  return (
    <foreignObject
      x={x}
      y={y}
      width={width}
      height={height}
      style={{ opacity: progress, transform: `translateY(${(1 - progress) * 20}px)` }}
    >
      <div
        style={{
          width: '100%',
          height: '100%',
          background: gradePreset.lowerThirdBg,
          borderRadius: gradePreset.lowerThirdRadius,
          padding: '8px 16px',
          fontFamily: gradePreset.lowerThirdFont,
          fontSize: gradePreset.lowerThirdSize,
          fontWeight: 'bold',
          color: gradePreset.lowerThirdColor,
          display: 'flex',
          alignItems: 'center',
          justifyContent: 'center',
          textAlign: 'center',
          boxShadow: gradePreset.lowerThirdShadow,
        }}
      >
        {text}
      </div>
    </foreignObject>
  );
};

export default HostOverlayScene;