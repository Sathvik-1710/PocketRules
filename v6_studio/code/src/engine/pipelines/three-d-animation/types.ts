export interface ThreeDBeat {
  index: number;
  startTime: number;
  endTime: number;
  startFrame: number;
  endFrame: number;
  text: string;
  words: ThreeDWordTiming[];
  characters: ThreeDCharacterAssignment[];
  props: ThreeDPropRequirement[];
  location: string;
  camera: ThreeDCameraSpec;
  expressions: ThreeDExpressionAssignment[];
}

export interface ThreeDWordTiming {
  word: string;
  startTime: number;
  endTime: number;
  startFrame: number;
  endFrame: number;
}

export interface ThreeDCharacterAssignment {
  id: 'goldman' | 'woman' | 'man' | 'grandma' | 'youngman' | 'youngwoman' | 'shopper' | 'shopper2' | 'kid' | 'magee' | 'preacher' | 'rancher' | 'cop';
  position: [number, number, number];
  rotation: [number, number, number];
  expression: 'neutral' | 'happy' | 'sad' | 'smirk' | 'worried' | 'surprised' | 'closed' | 'wink' | 'angry' | 'smug' | 'tired' | 'proud';
  hold?: { p: [number, number, number]; ry: number; sc: 1.0; id: 0; k: 1 };
  view: 'front' | 'side' | 'back';
}

export interface ThreeDPropRequirement {
  name: string;
  type: 'held' | 'environment' | 'background';
  position?: [number, number, number];
  rotation?: [number, number, number];
  scale?: number;
  modelPath?: string;
  shape?: string;
}

export interface ThreeDCameraSpec {
  move: 'push_in' | 'pull_out' | 'pan_left' | 'pan_right' | 'tilt_up' | 'tilt_down' | 'dolly' | 'orbit' | 'crane' | 'static';
  intensity: number;
  durationFrames: number;
  startFrame: number;
  composition: 'WS' | 'MS' | 'CU' | 'ECU' | 'OVER_SHOULDER';
  side: 'left' | 'right' | 'center';
  orbitCenter?: [number, number, number];
  orbitRadius?: number;
  orbitSpeed?: number;
}

export interface ThreeDExpressionAssignment {
  characterId: string;
  expression: 'neutral' | 'happy' | 'sad' | 'smirk' | 'worried' | 'surprised' | 'closed' | 'wink' | 'angry' | 'smug' | 'tired' | 'proud';
  intensity: number;
  startFrame: number;
  endFrame: number;
}

export interface ThreeDPipelineProps {
  beats: ThreeDBeat[];
  durationInFrames: number;
  fps: number;
  width: number;
  height: number;
  grade?: keyof typeof import('./GradePresets3D').GradePresets3D;
  look?: 'lite' | 'full';
}

export interface CameraState {
  position: [number, number, number];
  rotation: [number, number, number];
  fov: number;
}

export interface GradePreset3D {
  background: string;
  fogColor: string;
  fogNear: number;
  fogFar: number;
  keyLight: { position: [number, number, number]; intensity: number; color: string };
  ambientIntensity: number;
  ambientColor: string;
  fillLights: { position: [number, number, number]; intensity: number; color: string }[];
  shadowSize: number;
  shadowFar: number;
  characterColors: Record<string, string>;
  propColors: Record<string, string>;
  captionBg: string;
  captionColor: string;
  captionFont: string;
  captionSize: string;
  captionShadow: string;
  saturation: number;
  contrast: number;
  exposure: number;
  beats?: ThreeDBeat[];
}