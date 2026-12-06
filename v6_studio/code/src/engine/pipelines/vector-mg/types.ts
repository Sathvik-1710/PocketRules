export interface Beat {
  index: number;
  startTime: number;
  endTime: number;
  startFrame: number;
  endFrame: number;
  text: string;
  words: WordTiming[];
  characters: CharacterAssignment[];
  props: PropRequirement[];
  location: string;
  camera: CameraSpec;
  expressions: ExpressionAssignment[];
}

export interface WordTiming {
  word: string;
  startTime: number;
  endTime: number;
  startFrame: number;
  endFrame: number;
}

export interface CharacterAssignment {
  id: 'goldman' | 'woman' | 'man' | 'grandma' | 'youngman' | 'youngwoman' | 'shopper' | 'shopper2' | 'kid' | 'magee' | 'preacher' | 'rancher' | 'cop';
  position: { x: number; y: number; z: number };
  expression: 'neutral' | 'happy' | 'sad' | 'smirk' | 'worried' | 'surprised' | 'closed' | 'wink' | 'angry' | 'smug' | 'tired' | 'proud';
  hold?: { p: [number, number, number]; ry: number; sc: 1.0; id: 0; k: 1 };
  view: 'front' | 'side' | 'back';
}

export interface PropRequirement {
  name: string;
  type: 'held' | 'environment' | 'background';
  position?: { x: number; y: number; z: number };
  shape?: string;
}

export interface CameraSpec {
  move: 'push_in' | 'pull_out' | 'pan_left' | 'pan_right' | 'tilt_up' | 'tilt_down' | 'dolly' | 'static';
  intensity: number;
  parallax: number;
  durationFrames: number;
  startFrame: number;
  composition: 'WS' | 'MS' | 'CU' | 'ECU';
  side: 'left' | 'right' | 'center';
}

export interface ExpressionAssignment {
  characterId: string;
  expression: 'neutral' | 'happy' | 'sad' | 'smirk' | 'worried' | 'surprised' | 'closed' | 'wink' | 'angry' | 'smug' | 'tired' | 'proud';
  intensity: number;
  startFrame: number;
  endFrame: number;
}

export interface VectorSceneProps {
  beats: Beat[];
  durationInFrames: number;
  fps: number;
  width: number;
  height: number;
  grade?: keyof typeof import('./GradePresets').GradePresets;
}

export interface ProceduralCameraState {
  scale: number;
  translateX: number;
  translateY: number;
  rotation: number;
}

export interface GradePreset {
  background: string;
  celShadow: { dx: number; dy: number; color: string; opacity: number };
  captionFont: string;
  captionSize: number;
  captionFill: string;
  captionStroke: string;
  captionStrokeWidth: number;
  characterPalette: Record<string, { fill: string; stroke: string; accent: string }>;
  propPalette: Record<string, { fill: string; stroke: string }>;
  lineWeight: { base: number; variation: number };
  saturation: number;
  contrast: number;
}