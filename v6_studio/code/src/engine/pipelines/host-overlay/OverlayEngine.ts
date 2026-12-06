import type { HostBeat, OverlayRequirement, HostGradePreset } from './types';

export interface OverlayElement {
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
}

export function OverlayEngine({ beats, fps, gradePreset }: { beats: HostBeat[]; fps: number; gradePreset: HostGradePreset }): OverlayElement[] {
  const elements: OverlayElement[] = [];

  for (const beat of beats) {
    for (const overlay of beat.overlays) {
      const color = resolveColor(overlay.color, gradePreset);
      elements.push({
        type: overlay.type,
        x: overlay.position.x,
        y: overlay.position.y,
        width: overlay.size.width,
        height: overlay.size.height,
        rotation: overlay.rotation,
        color,
        strokeWidth: overlay.strokeWidth,
        startFrame: overlay.startFrame,
        endFrame: overlay.endFrame,
        animation: overlay.animation,
        label: overlay.label,
      });
    }

    if (beat.hostExpression === 'pointing' && beat.overlays.length === 0) {
      elements.push({
        type: 'arrow',
        x: beat.hostPosition.x * 100 + width * 0.6,
        y: beat.hostPosition.y * 100 + height * 0.3,
        width: 80,
        height: 40,
        rotation: -30,
        color: gradePreset.overlayColors.accent,
        strokeWidth: gradePreset.lineWeight.highlight,
        startFrame: beat.startFrame,
        endFrame: beat.startFrame + Math.floor(fps * 1.5),
        animation: 'pop',
      });
    }

    if (beat.text.includes('STEP') || beat.text.includes('LEVEL') || beat.text.includes('RULE')) {
      const stepNum = extractNumber(beat.text) || beat.index + 1;
      elements.push({
        type: 'number',
        x: width * 0.05,
        y: height * 0.15 + beat.index * 60,
        width: 50,
        height: 50,
        rotation: 0,
        color: gradePreset.overlayColors.primary,
        strokeWidth: gradePreset.lineWeight.base,
        startFrame: beat.startFrame,
        endFrame: beats[beats.length - 1].endFrame,
        animation: 'fade',
        label: String(stepNum),
      });
    }
  }

  return elements;
}

function resolveColor(color: string, gradePreset: HostGradePreset): string {
  if (color.startsWith('#')) return color;
  const colorMap: Record<string, string> = {
    primary: gradePreset.overlayColors.primary,
    secondary: gradePreset.overlayColors.secondary,
    accent: gradePreset.overlayColors.accent,
    warning: gradePreset.overlayColors.warning,
    success: gradePreset.overlayColors.success,
    info: gradePreset.overlayColors.info,
  };
  return colorMap[color.toLowerCase()] || color;
}

function extractNumber(text: string): number | null {
  const match = text.match(/(\d+)/);
  return match ? parseInt(match[1], 10) : null;
}

export function generatePointerOverlays(beats: HostBeat[], gradePreset: HostGradePreset): OverlayElement[] {
  const elements: OverlayElement[] = [];

  for (const beat of beats) {
    if (beat.hostExpression === 'pointing') {
      elements.push({
        type: 'arrow',
        x: beat.hostPosition.x * 100 + 400,
        y: beat.hostPosition.y * 100 + 200,
        width: 100,
        height: 50,
        rotation: beat.hostPosition.x > 0 ? -45 : 45,
        color: gradePreset.overlayColors.accent,
        strokeWidth: gradePreset.lineWeight.highlight,
        startFrame: beat.startFrame,
        endFrame: beat.startFrame + Math.floor(30 * 1.2),
        animation: 'pop',
      });

      elements.push({
        type: 'circle',
        x: beat.hostPosition.x * 100 + (beat.hostPosition.x > 0 ? 350 : -350),
        y: beat.hostPosition.y * 100 + 150,
        width: 60,
        height: 60,
        rotation: 0,
        color: gradePreset.overlayColors.accent,
        strokeWidth: gradePreset.lineWeight.highlight,
        startFrame: beat.startFrame + Math.floor(30 * 0.3),
        endFrame: beat.startFrame + Math.floor(30 * 1.5),
        animation: 'draw',
      });
    }
  }

  return elements;
}

export function generateReactionOverlays(beats: HostBeat[], gradePreset: HostGradePreset): OverlayElement[] {
  const elements: OverlayElement[] = [];

  for (const beat of beats) {
    if (beat.hostExpression === 'reacting') {
      elements.push({
        type: 'box',
        x: width * 0.5 - 150,
        y: height * 0.2,
        width: 300,
        height: 80,
        rotation: 0,
        color: gradePreset.overlayColors.warning,
        strokeWidth: gradePreset.lineWeight.highlight,
        startFrame: beat.startFrame,
        endFrame: beat.startFrame + Math.floor(30 * 1.0),
        animation: 'pulse',
      });

      elements.push({
        type: 'text',
        x: width * 0.5,
        y: height * 0.24,
        width: 280,
        height: 60,
        rotation: 0,
        color: gradePreset.overlayColors.warning,
        strokeWidth: 0,
        startFrame: beat.startFrame + Math.floor(30 * 0.1),
        endFrame: beat.startFrame + Math.floor(30 * 1.0),
        animation: 'fade',
        label: 'IMPOSSIBLE',
      });
    }
  }

  return elements;
}

const width = 1080;
const height = 1920;