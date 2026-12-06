export interface HostBeat {
  index: number;
  startTime: number;
  endTime: number;
  startFrame: number;
  endFrame: number;
  text: string;
  words: HostWordTiming[];
  hostPosition: { x: number; y: number; z: number };
  hostExpression: 'neutral' | 'speaking' | 'thinking' | 'reacting' | 'pointing' | 'holding';
  overlays: OverlayRequirement[];
  codeBlocks: CodeBlockRequirement[];
  lowerThirds: LowerThirdRequirement[];
  camera: HostCameraSpec;
}

export interface HostWordTiming {
  word: string;
  startTime: number;
  endTime: number;
  startFrame: number;
  endFrame: number;
  emphasis: boolean;
}

export interface OverlayRequirement {
  id: string;
  type: 'arrow' | 'circle' | 'box' | 'text' | 'number' | 'line';
  target: 'screen' | 'host' | 'world';
  position: { x: number; y: number };
  size: { width: number; height: number };
  rotation: number;
  color: string;
  strokeWidth: number;
  startFrame: number;
  endFrame: number;
  animation: 'fade' | 'slide' | 'draw' | 'pulse' | 'pop';
  label?: string;
}

export interface CodeBlockRequirement {
  id: string;
  lines: string[];
  language: 'python' | 'javascript' | 'typescript' | 'rust' | 'cpp' | 'bash' | 'json' | 'sql';
  theme: 'dark' | 'light';
  position: { x: number; y: number };
  size: { width: number; height: number };
  startFrame: number;
  endFrame: number;
  highlightLines: number[];
  scrollSpeed?: number;
}

export interface LowerThirdRequirement {
  id: string;
  text: string;
  x: number;
  y: number;
  width: number;
  height: number;
  startFrame: number;
  endFrame: number;
  style: 'label' | 'counter' | 'progress' | 'caption';
}

export interface HostCameraSpec {
  move: 'push_in' | 'pull_out' | 'pan_left' | 'pan_right' | 'tilt_up' | 'tilt_down' | 'dolly' | 'static' | 'shake';
  intensity: number;
  durationFrames: number;
  startFrame: number;
  composition: 'WS' | 'MS' | 'CU' | 'ECU' | 'OVER_SHOULDER';
  focusTarget: 'host' | 'overlay' | 'code' | 'split';
}

export interface HostOverlaySceneProps {
  beats: HostBeat[];
  durationInFrames: number;
  fps: number;
  width: number;
  height: number;
  grade?: keyof typeof import('./HostGradePresets').HostGradePresets;
  hostVideoPath: string;
  hostAudioPath: string;
}

export interface HostCameraState {
  scale: number;
  translateX: number;
  translateY: number;
  rotation: number;
}

export interface HostGradePreset {
  background: string;
  hostContrast: number;
  hostBrightness: number;
  hostSaturation: number;
  overlayColors: {
    primary: string;
    secondary: string;
    accent: string;
    warning: string;
    success: string;
    info: string;
  };
  lineWeight: { base: number; highlight: number };
  boxRadius: number;
  codeFont: string;
  codeSize: number;
  codeLineHeight: number;
  codePadding: string;
  codeRadius: number;
  codeBgDark: string;
  codeBgLight: string;
  codeFgDark: string;
  codeFgLight: string;
  codeBorder: string;
  codeHighlight: string;
  codeShadow: string;
  lowerThirdBg: string;
  lowerThirdColor: string;
  lowerThirdFont: string;
  lowerThirdSize: number;
  lowerThirdRadius: number;
  lowerThirdShadow: string;
}