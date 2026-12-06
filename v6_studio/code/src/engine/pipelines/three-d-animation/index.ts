import { Composition, renderMedia, selectComposition, getCompositions } from 'remotion';
import { ThreeDPipelineScene } from './ThreeDPipelineScene';
import { EnhancedCamera, getEnhancedCameraKeyframes, generateCompositionChanges } from './EnhancedCamera';
import { CaptionSystem, generateWordPerfectCaptions3D, generatePersistentLabels3D, generateLowerThirds } from './CaptionSystem';
import { SFXSync, generateMusicCues, applyAudioDucking } from './SFXSync';
import { GradePresets3D } from './GradePresets3D';
import { CharacterRig, getCharacterModelPath, getCharacterExpressionMorphTargets, generateCharacterAnimationKeys, validateCharacterGrip } from './CharacterRig';
import { PropSystem, getPropModelPath, validatePropPlacement } from './PropSystem';
import type { ThreeDBeat, ThreeDPipelineProps, GradePreset3DKey } from './types';
import fs from 'fs';
import path from 'path';

export interface ThreeDPipelineConfig {
  videoId: string;
  beats: ThreeDBeat[];
  fps?: number;
  width?: number;
  height?: number;
  grade?: GradePreset3DKey;
  look?: 'lite' | 'full';
  outputDir?: string;
}

export async function runThreeDPipeline(config: ThreeDPipelineConfig): Promise<string> {
  const {
    videoId,
    beats,
    fps = 30,
    width = 1080,
    height = 1920,
    grade = 'cinematic_lite',
    look = 'lite',
    outputDir = `D:/Roshan/PocketRules/out`,
  } = config;

  const durationInFrames = beats[beats.length - 1]?.endFrame || Math.ceil(beats[beats.length - 1]?.endTime * fps) || fps * 60;

  const sceneProps: ThreeDPipelineProps = {
    beats,
    durationInFrames,
    fps,
    width,
    height,
    grade,
    look,
  };

  const compositions = await getCompositions('ThreeDPipeline', {
    inputProps: sceneProps,
  });

  const composition = selectComposition({
    compositions,
    id: 'ThreeDPipeline',
    inputProps: sceneProps,
  });

  const outputPath = path.join(outputDir, `${videoId}_3d_${look}_${grade}_1080p_v1.mp4`);

  await renderMedia({
    composition,
    serveUrl: new URL('file://' + path.resolve('./')).href,
    codec: 'h264',
    outputLocation: outputPath,
    inputProps: sceneProps,
    onProgress: (progress) => {
      if (progress.progress % 10 === 0) {
        console.log(`[3D Animation] Rendering: ${Math.round(progress.progress * 100)}%`);
      }
    },
  });

  console.log(`[3D Animation] Render complete: ${outputPath}`);
  return outputPath;
}

export function createThreeDBeatsFromScript(
  script: string,
  wordTimings: ThreeDWordTiming[],
  characters: ThreeDCharacterAssignment[][],
  props: ThreeDPropRequirement[][],
  locations: string[],
  cameraSpecs: ThreeDCameraSpec[],
  expressions: ThreeDExpressionAssignment[][]
): ThreeDBeat[] {
  const beats: ThreeDBeat[] = [];
  const wordsPerBeat = Math.ceil(wordTimings.length / locations.length);

  for (let i = 0; i < locations.length; i++) {
    const startIdx = i * wordsPerBeat;
    const endIdx = Math.min(startIdx + wordsPerBeat, wordTimings.length);
    const beatWords = wordTimings.slice(startIdx, endIdx);

    if (beatWords.length === 0) continue;

    beats.push({
      index: i,
      startTime: beatWords[0].startTime,
      endTime: beatWords[beatWords.length - 1].endTime,
      startFrame: beatWords[0].startFrame,
      endFrame: beatWords[beatWords.length - 1].endFrame,
      text: script.split('.')[i]?.trim() || `Beat ${i + 1}`,
      words: beatWords,
      characters: characters[i] || [],
      props: props[i] || [],
      location: locations[i] || 'default',
      camera: cameraSpecs[i] || { move: 'orbit', intensity: 0.3, durationFrames: beatWords[beatWords.length - 1].endFrame - beatWords[0].startFrame, startFrame: beatWords[0].startFrame, composition: 'MS', side: 'center', orbitCenter: [0, 1.6, 0], orbitRadius: 8, orbitSpeed: 0.2 },
      expressions: expressions[i] || [],
    });
  }

  return beats;
}

export function generateThreeDSfxCues(beats: ThreeDBeat[]): SFXCue[] {
  return SFXSync({ beats, fps: 30 });
}

export function runViralParametersAudit(beats: ThreeDBeat[]): {
  wpm: number;
  avgCaptionSync: number;
  maxCompositionDuration: number;
  labelDensity: number;
  sfxSyncRate: number;
  cameraMoveRate: number;
} {
  const totalWords = beats.reduce((sum, b) => sum + b.words.length, 0);
  const totalSeconds = (beats[beats.length - 1]?.endFrame || 1) / 30;
  const wpm = Math.round((totalWords / totalSeconds) * 60);

  let captionSyncSum = 0;
  let captionSyncCount = 0;
  for (const beat of beats) {
    for (const word of beat.words) {
      captionSyncSum += (word.endFrame - word.startFrame) / 30;
      captionSyncCount++;
    }
  }
  const avgCaptionSync = captionSyncCount > 0 ? captionSyncSum / captionSyncCount : 0;

  const maxCompositionDuration = Math.max(...beats.map(b => b.camera.durationFrames / 30));

  const labelCount = beats.filter(b => b.text.includes('LEVEL') || b.text.includes('WEEK') || b.text.includes('DAY')).length;
  const labelDensity = labelCount / totalSeconds * 60;

  const sfxCues = SFXSync({ beats, fps: 30 });
  const propSfxCount = sfxCues.filter(c => c.type === 'prop').length;
  const totalProps = beats.reduce((sum, b) => sum + b.props.length, 0);
  const sfxSyncRate = totalProps > 0 ? propSfxCount / totalProps : 0;

  const cameraMoves = beats.filter(b => b.camera.move !== 'static').length;
  const cameraMoveRate = cameraMoves / beats.length;

  return {
    wpm,
    avgCaptionSync,
    maxCompositionDuration,
    labelDensity,
    sfxSyncRate,
    cameraMoveRate,
  };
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

export interface SFXCue {
  frame: number;
  file: string;
  volume: number;
  type: 'prop' | 'camera' | 'expression' | 'ambient' | 'transition';
}

export const ThreeDPipeline = {
  run: runThreeDPipeline,
  createThreeDBeatsFromScript,
  generateThreeDSfxCues,
  runViralParametersAudit,
  EnhancedCamera,
  getEnhancedCameraKeyframes,
  generateCompositionChanges,
  CaptionSystem,
  generateWordPerfectCaptions3D,
  generatePersistentLabels3D,
  generateLowerThirds,
  SFXSync,
  generateMusicCues,
  applyAudioDucking,
  GradePresets3D,
  CharacterRig,
  getCharacterModelPath,
  getCharacterExpressionMorphTargets,
  generateCharacterAnimationKeys,
  validateCharacterGrip,
  PropSystem,
  getPropModelPath,
  validatePropPlacement,
};

export default ThreeDPipeline;