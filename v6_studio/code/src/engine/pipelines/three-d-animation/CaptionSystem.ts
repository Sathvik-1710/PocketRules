import type { ThreeDBeat, GradePreset3D, ThreeDWordTiming } from './types';

export interface CaptionSegment3D {
  text: string;
  position: [number, number, number];
  startFrame: number;
  endFrame: number;
  style: 'lower_third' | 'word_sync' | 'persistent_label' | 'reaction';
}

export function CaptionSystem({ beats, fps, gradePreset }: { beats: ThreeDBeat[]; fps: number; gradePreset: GradePreset3D }): CaptionSegment3D[] {
  const segments: CaptionSegment3D[] = [];
  const canvasWidth = 1080;
  const canvasHeight = 1920;

  for (const beat of beats) {
    const words = beat.words;
    let currentLine = '';
    let lineStartFrame = words[0]?.startFrame || beat.startFrame;
    let lineWords: ThreeDWordTiming[] = [];

    for (let i = 0; i < words.length; i++) {
      const word = words[i];
      const testLine = currentLine ? `${currentLine} ${word.word}` : word.word;

      if (testLine.length > 18 && currentLine) {
        segments.push({
          text: currentLine.trim(),
          position: [0, -2.5, -3],
          startFrame: lineStartFrame,
          endFrame: lineWords[lineWords.length - 1]?.endFrame || word.startFrame,
          style: 'word_sync',
        });

        currentLine = word.word;
        lineStartFrame = word.startFrame;
        lineWords = [word];
      } else {
        currentLine = testLine;
        lineWords.push(word);
      }
    }

    if (currentLine && lineWords.length > 0) {
      segments.push({
        text: currentLine.trim(),
        position: [0, -2.5, -3],
        startFrame: lineStartFrame,
        endFrame: lineWords[lineWords.length - 1]?.endFrame || beat.endFrame,
        style: 'word_sync',
      });
    }

    if (beat.camera.composition === 'CU' || beat.camera.composition === 'ECU') {
      const char = beat.characters[0];
      if (char) {
        segments.push({
          text: char.expression.toUpperCase(),
          position: [char.position[0] + (char.view === 'side' ? (char.position[0] > 0 ? -1.5 : 1.5) : 0), char.position[1] + 1.2, char.position[2] - 1],
          startFrame: beat.startFrame,
          endFrame: beat.startFrame + Math.floor(fps * 0.6),
          style: 'reaction',
        });
      }
    }

    if (beat.index % 3 === 0) {
      segments.push({
        text: `LEVEL ${Math.floor(beat.index / 3) + 1}`,
        position: [-4, 3.5, -3],
        startFrame: beat.startFrame,
        endFrame: beats[beats.length - 1].endFrame,
        style: 'persistent_label',
      });
    }
  }

  return segments;
}

export function generateWordPerfectCaptions3D(beats: ThreeDBeat[], fps: number): CaptionSegment3D[] {
  const segments: CaptionSegment3D[] = [];

  for (const beat of beats) {
    for (const word of beat.words) {
      segments.push({
        text: word.word,
        position: [0, -2.5, -3],
        startFrame: word.startFrame,
        endFrame: word.endFrame,
        style: 'word_sync',
      });
    }
  }

  return segments;
}

export function generatePersistentLabels3D(beats: ThreeDBeat[]): CaptionSegment3D[] {
  const labels: CaptionSegment3D[] = [];

  const levelBeats = beats.filter(b => b.text.includes('LEVEL') || b.text.includes('WEEK') || b.text.includes('DAY'));
  for (let i = 0; i < levelBeats.length; i++) {
    const beat = levelBeats[i];
    const labelText = extractLabel(beat.text);
    if (labelText) {
      labels.push({
        text: labelText,
        position: [-4, 3.5 - i * 0.6, -3],
        startFrame: beat.startFrame,
        endFrame: beats[beats.length - 1].endFrame,
        style: 'persistent_label',
      });
    }
  }

  return labels;
}

function extractLabel(text: string): string | null {
  const match = text.match(/(LEVEL\s*\d+|WEEK\s*\d+|DAY\s*\d+)/i);
  return match ? match[1] : null;
}

export function generateLowerThirds(beats: ThreeDBeat[], gradePreset: GradePreset3D): CaptionSegment3D[] {
  const lowerThirds: CaptionSegment3D[] = [];

  for (const beat of beats) {
    if (beat.camera.composition === 'WS' && beat.index % 2 === 0) {
      lowerThirds.push({
        text: beat.text.toUpperCase().slice(0, 40),
        position: [0, -3.2, -3],
        startFrame: beat.startFrame,
        endFrame: Math.min(beat.endFrame, beat.startFrame + Math.floor(30 * 2.5)),
        style: 'lower_third',
      });
    }
  }

  return lowerThirds;
}