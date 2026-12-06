import { Canvas } from '@react-three/fiber';
import { useFrame } from '@react-three/fiber';
import { useVideoConfig } from 'remotion';
import { EnhancedCamera } from './EnhancedCamera';
import { CaptionSystem } from './CaptionSystem';
import { SFXSync } from './SFXSync';
import { GradePresets3D } from './GradePresets3D';
import { CharacterRig } from './CharacterRig';
import { PropSystem } from './PropSystem';
import type { ThreeDBeat, ThreeDPipelineProps } from './types';

export const ThreeDPipelineScene: React.FC<ThreeDPipelineProps> = ({
  beats,
  durationInFrames,
  fps,
  width,
  height,
  grade = 'cinematic_lite',
  look = 'lite',
}) => {
  const { durationInFrames: configDuration, fps: configFps, width: configWidth, height: configHeight } = useVideoConfig();
  const gradePreset = GradePresets3D[grade] || GradePresets3D.cinematic_lite;

  const camera = EnhancedCamera({ beats, width: configWidth, height: configHeight });
  const captions = CaptionSystem({ beats, fps: configFps, gradePreset });
  const sfx = SFXSync({ beats, fps: configFps });
  const characters = CharacterRig({ beats, look, gradePreset });
  const props = PropSystem({ beats, gradePreset });

  return (
    <Canvas
      camera={{ position: camera.position, rotation: camera.rotation, fov: camera.fov }}
      style={{ width: configWidth, height: configHeight }}
      gl={{ preserveDrawingBuffer: true, antialias: true, alpha: false }}
    >
      <color attach="background" args={[gradePreset.background]} />
      <fog attach="fog" args={[gradePreset.fogColor, gradePreset.fogNear, gradePreset.fogFar]} />

      <directionalLight
        position={gradePreset.keyLight.position}
        intensity={gradePreset.keyLight.intensity}
        color={gradePreset.keyLight.color}
        castShadow
      >
        <orthographicCamera
          attach="shadowCamera"
          left={-gradePreset.shadowSize}
          right={gradePreset.shadowSize}
          top={gradePreset.shadowSize}
          bottom={-gradePreset.shadowSize}
          near={0.1}
          far={gradePreset.shadowFar}
        />
      </directionalLight>

      {gradePreset.fillLights.map((light, i) => (
        <directionalLight
          key={i}
          position={light.position}
          intensity={light.intensity}
          color={light.color}
        />
      ))}

      <ambientLight intensity={gradePreset.ambientIntensity} color={gradePreset.ambientColor} />

      <group>
        {props.map((prop, i) => (
          <PropElement key={i} {...prop} gradePreset={gradePreset} />
        ))}

        {characters.map((char, i) => (
          <CharacterElement key={i} {...char} gradePreset={gradePreset} look={look} />
        ))}
      </group>

      {captions.map((cap, i) => (
        <Caption3D key={i} {...cap} gradePreset={gradePreset} width={configWidth} />
      ))}
    </Canvas>
  );
};

interface PropElementProps {
  name: string;
  type: 'held' | 'environment' | 'background';
  position: [number, number, number];
  rotation: [number, number, number];
  scale: number;
  modelPath?: string;
  shape?: string;
  gradePreset: ReturnType<typeof GradePresets3D.cinematic_lite>;
}

const PropElement: React.FC<PropElementProps> = ({
  name,
  type,
  position,
  rotation,
  scale,
  modelPath,
  shape,
  gradePreset,
}) => {
  const { currentFrame } = useFrame();
  const beat = gradePreset.beats?.find(b => b.props.some(p => p.name === name));
  const visible = beat ? currentFrame >= beat.startFrame && currentFrame <= beat.endFrame : true;

  if (!visible) return null;

  return (
    <group position={position} rotation={rotation} scale={scale}>
      {modelPath ? (
        <primitive object={null} /> // Placeholder for GLTF loader
      ) : shape ? (
        <mesh>
          <boxGeometry args={[1, 1, 1]} />
          <meshStandardMaterial color={gradePreset.propColors[name] || gradePreset.propColors.default} />
        </mesh>
      ) : (
        <mesh>
          <boxGeometry args={[1, 1, 1]} />
          <meshStandardMaterial color={gradePreset.propColors.default} />
        </mesh>
      )}
    </group>
  );
};

interface CharacterElementProps {
  id: string;
  position: [number, number, number];
  rotation: [number, number, number];
  expression: string;
  hold?: { p: [number, number, number]; ry: number; sc: 1.0; id: 0; k: 1 };
  view: 'front' | 'side' | 'back';
  gradePreset: ReturnType<typeof GradePresets3D.cinematic_lite>;
  look: 'lite' | 'full';
}

const CharacterElement: React.FC<CharacterElementProps> = ({
  id,
  position,
  rotation,
  expression,
  hold,
  view,
  gradePreset,
  look,
}) => {
  const { currentFrame } = useFrame();
  const beat = gradePreset.beats?.find(b => b.characters.some(c => c.id === id));
  const visible = beat ? currentFrame >= beat.startFrame && currentFrame <= beat.endFrame : true;

  if (!visible) return null;

  return (
    <group position={position} rotation={rotation}>
      {/* Character mesh would be loaded from charparts.ts based on look */}
      <mesh>
        <sphereGeometry args={[0.5, 16, 16]} />
        <meshStandardMaterial color={gradePreset.characterColors[id] || gradePreset.characterColors.default} />
      </mesh>
      {hold && (
        <group position={hold.p} rotation={[0, hold.ry, 0]} scale={hold.sc}>
          <mesh>
            <cylinderGeometry args={[0.02, 0.02, 0.5, 8]} />
            <meshStandardMaterial color="#8B4513" />
          </mesh>
        </group>
      )}
    </group>
  );
};

interface Caption3DProps {
  text: string;
  position: [number, number, number];
  startFrame: number;
  endFrame: number;
  style: 'lower_third' | 'word_sync' | 'persistent_label' | 'reaction';
  gradePreset: ReturnType<typeof GradePresets3D.cinematic_lite>;
  width: number;
}

const Caption3D: React.FC<Caption3DProps> = ({
  text,
  position,
  startFrame,
  endFrame,
  style,
  gradePreset,
  width,
}) => {
  const { currentFrame } = useFrame();
  const visible = currentFrame >= startFrame && currentFrame <= endFrame;
  const progress = visible ? Math.min(1, (currentFrame - startFrame) / (30 * 0.3)) : 0;

  if (!visible) return null;

  return (
    <html
      position={position}
      rotation={[-Math.PI / 2, 0, 0]}
      scale={0.01}
      style={{ transform: `scale(${progress})`, transformOrigin: 'center center' }}
    >
      <div
        style={{
          background: gradePreset.captionBg,
          color: gradePreset.captionColor,
          padding: '8px 16px',
          borderRadius: '6px',
          fontFamily: gradePreset.captionFont,
          fontSize: gradePreset.captionSize,
          fontWeight: 'bold',
          whiteSpace: 'nowrap',
          boxShadow: gradePreset.captionShadow,
          textAlign: 'center',
        }}
      >
        {text}
      </div>
    </html>
  );
};

export default ThreeDPipelineScene;