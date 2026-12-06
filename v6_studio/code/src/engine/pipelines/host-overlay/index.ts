import { Composition, renderMedia, selectComposition, getCompositions } from 'remotion';
import { HostOverlayScene } from './HostOverlayScene';
import { HostCamera, getHostCameraKeyframes, generateHostParallax } from './HostCamera';
import { OverlayEngine, generatePointerOverlays, generateReactionOverlays } from './OverlayEngine';
import { CodeRenderer, generateCodeFromBeat, generateScrollingCode } from './CodeRenderer';
import { HostGradePresets } from './HostGradePresets';
import type { HostBeat, HostOverlaySceneProps, HostGradePresetKey } from './types';
import fs from 'fs';
import path from 'path';

export interface HostOverlayPipelineConfig {
  videoId: string;
  beats: HostBeat[];
  fps?: number;
  width?: number;
  height?: number;
  grade?: HostGradePresetKey;
  outputDir?: string;
  hostVideoPath: string;
  hostAudioPath: string;
}

export async function runHostOverlayPipeline(config: HostOverlayPipelineConfig): Promise<string> {
  const {
    videoId,
    beats,
    fps = 30,
    width = 1080,
    height = 1920,
    grade = 'host_noir_grade',
    outputDir = `D:/Roshan/PocketRules/out`,
    hostVideoPath,
    hostAudioPath,
  } = config;

  const durationInFrames = beats[beats.length - 1]?.endFrame || Math.ceil(beats[beats.length - 1]?.endTime * fps) || fps * 60;

  const sceneProps: HostOverlaySceneProps = {
    beats,
    durationInFrames,
    fps,
    width,
    height,
    grade,
    hostVideoPath,
    hostAudioPath,
  };

  const compositions = await getCompositions('HostOverlay', {
    inputProps: sceneProps,
  });

  const composition = selectComposition({
    compositions,
    id: 'HostOverlay',
    inputProps: sceneProps,
  });

  const outputPath = path.join(outputDir, `${videoId}_host_overlay_${grade}_1080p_v1.mp4`);

  await renderMedia({
    composition,
    serveUrl: new URL('file://' + path.resolve('./')).href,
    codec: 'h264',
    outputLocation: outputPath,
    inputProps: sceneProps,
    onProgress: (progress) => {
      if (progress.progress % 10 === 0) {
        console.log(`[Host+Overlay] Rendering: ${Math.round(progress.progress * 100)}%`);
      }
    },
  });

  console.log(`[Host+Overlay] Render complete: ${outputPath}`);
  return outputPath;
}

export function createHostBeatsFromScript(
  script: string,
  wordTimings: HostWordTiming[],
  hostPositions: { x: number; y: number; z: number }[],
  hostExpressions: HostBeat['hostExpression'][],
  overlays: OverlayRequirement[][],
  codeBlocks: CodeBlockRequirement[][],
  lowerThirds: LowerThirdRequirement[][],
  cameraSpecs: HostCameraSpec[]
): HostBeat[] {
  const beats: HostBeat[] = [];
  const wordsPerBeat = Math.ceil(wordTimings.length / hostPositions.length);

  for (let i = 0; i < hostPositions.length; i++) {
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
      hostPosition: hostPositions[i] || { x: 0, y: 0, z: 0 },
      hostExpression: hostExpressions[i] || 'speaking',
      overlays: overlays[i] || [],
      codeBlocks: codeBlocks[i] || [],
      lowerThirds: lowerThirds[i] || [],
      camera: cameraSpecs[i] || { move: 'static', intensity: 0, durationFrames: beatWords[beatWords.length - 1].endFrame - beatWords[0].startFrame, startFrame: beatWords[0].startFrame, composition: 'MS', focusTarget: 'host' },
    });
  }

  return beats;
}

export function generateHostSfxCues(beats: HostBeat[]): { frame: number; file: string; volume: number }[] {
  const cues: { frame: number; file: string; volume: number }[] = [];

  for (const beat of beats) {
    if (beat.hostExpression === 'pointing') {
      cues.push({
        frame: beat.startFrame,
        file: 'D:/Roshan/PocketRules/assets/sfx/foley_clean/whoosh_short.wav',
        volume: 0.4,
      });
    }
    if (beat.hostExpression === 'reacting') {
      cues.push({
        frame: beat.startFrame,
        file: 'D:/Roshan/PocketRules/assets/sfx/foley_clean/gasp.wav',
        volume: 0.6,
      });
    }
    if (beat.overlays.some(o => o.animation === 'pop')) {
      cues.push({
        frame: beat.startFrame,
        file: 'D:/Roshan/PocketRules/assets/sfx/foley_clean/pop.wav',
        volume: 0.5,
      });
    }
    if (beat.codeBlocks.length > 0) {
      cues.push({
        frame: beat.startFrame,
        file: 'D:/Roshan/PocketRules/assets/sfx/foley_clean/keyboard_type.wav',
        volume: 0.3,
      });
    }
  }

  return cues;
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

export const HostOverlayPipeline = {
  run: runHostOverlayPipeline,
  createHostBeatsFromScript,
  generateHostSfxCues,
  HostCamera,
  getHostCameraKeyframes,
  generateHostParallax,
  OverlayEngine,
  generatePointerOverlays,
  generateReactionOverlays,
  CodeRenderer,
  generateCodeFromBeat,
  generateScrollingCode,
  HostGradePresets,
};

export default HostOverlayPipeline;