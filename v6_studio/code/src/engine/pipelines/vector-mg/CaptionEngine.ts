import type { Beat, WordTiming } from './types';

export interface CaptionSegment {
  text: string;
  x: number;
  y: number;
  startFrame: number;
  endFrame: number;
  emphasis?: 'bold' | 'keyword' | 'normal';
}

export function CaptionEngine({ beats, fps }: { beats: Beat[]; fps: number }): CaptionSegment[] {
  const segments: CaptionSegment[] = [];
  const canvasWidth = 1080;
  const captionY = canvasWidth * 0.85;
  const maxCharsPerLine = 18;
  const lineHeight = 80;

  for (const beat of beats) {
    const words = beat.words;
    let currentLine = '';
    let lineStartFrame = words[0]?.startFrame || beat.startFrame;
    let lineWords: WordTiming[] = [];

    for (let i = 0; i < words.length; i++) {
      const word = words[i];
      const testLine = currentLine ? `${currentLine} ${word.word}` : word.word;

      if (testLine.length > maxCharsPerLine && currentLine) {
        segments.push({
          text: currentLine.trim(),
          x: canvasWidth / 2,
          y: captionY - (segments.length % 3) * lineHeight,
          startFrame: lineStartFrame,
          endFrame: lineWords[lineWords.length - 1]?.endFrame || word.startFrame,
          emphasis: detectEmphasis(currentLine),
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
        x: canvasWidth / 2,
        y: captionY - (segments.length % 3) * lineHeight,
        startFrame: lineStartFrame,
        endFrame: lineWords[lineWords.length - 1]?.endFrame || beat.endFrame,
        emphasis: detectEmphasis(currentLine),
      });
    }

    if (beat.camera.composition === 'CU' || beat.camera.composition === 'ECU') {
      segments.push({
        text: beat.characters[0]?.expression.toUpperCase() || 'REACTION',
        x: canvasWidth * 0.9,
        y: captionY - 120,
        startFrame: beat.startFrame,
        endFrame: beat.startFrame + Math.floor(fps * 0.5),
        emphasis: 'keyword',
      });
    }
  }

  return segments;
}

function detectEmphasis(text: string): 'bold' | 'keyword' | 'normal' {
  const keywords = ['NEVER', 'ALWAYS', 'IMPOSSIBLE', 'SECRET', 'SHOCKING', 'REVEALED', 'TRUTH', 'LIE', 'MILLION', 'BILLION', 'FIRST', 'LAST', 'ONLY', 'BEST', 'WORST'];
  const upperText = text.toUpperCase();
  for (const kw of keywords) {
    if (upperText.includes(kw)) return 'keyword';
  }
  if (text.includes('!') || text.includes('?')) return 'bold';
  return 'normal';
}

export function generateWordPerfectCaptions(beats: Beat[], fps: number): CaptionSegment[] {
  const segments: CaptionSegment[] = [];
  const canvasWidth = 1080;
  const baseY = canvasWidth * 0.82;
  const wordsPerChunk = 3;
  const targetChunkDuration = 0.5; // seconds

  for (const beat of beats) {
    const words = beat.words;
    for (let i = 0; i < words.length; i += wordsPerChunk) {
      const chunk = words.slice(i, i + wordsPerChunk);
      if (chunk.length === 0) continue;
      const startFrame = chunk[0].startFrame;
      const endFrame = chunk[chunk.length - 1].endFrame;
      const duration = (endFrame - startFrame) / fps;
      
      // If chunk too short, extend to target
      let adjustedEndFrame = endFrame;
      if (duration < targetChunkDuration) {
        adjustedEndFrame = startFrame + Math.floor(targetChunkDuration * fps);
      }

      segments.push({
        text: chunk.map(w => w.word).join(' '),
        x: canvasWidth / 2,
        y: baseY,
        startFrame,
        endFrame: adjustedEndFrame,
        emphasis: 'normal',
      });
    }
  }

  return segments;
}

export function generatePersistentLabels(beats: Beat[]): CaptionSegment[] {
  const labels: CaptionSegment[] = [];
  const canvasWidth = 1080;
  const labelY = 120;

  // Add persistent labels at key story beats (mirror, climax, payoff)
  const labelBeats = [
    { index: 16, text: 'LEVEL 1', y: labelY },    // Mirror beat (hot pan)
    { index: 18, text: 'LEVEL 2', y: labelY + 50 }, // Climax beat (trade)
    { index: 20, text: 'LEVEL 3', y: labelY + 100 }, // Payoff beat (win)
  ];

  for (const lb of labelBeats) {
    const beat = beats[lb.index];
    if (beat) {
      labels.push({
        text: lb.text,
        x: canvasWidth * 0.15,
        y: lb.y,
        startFrame: beat.startFrame,
        endFrame: beats[beats.length - 1].endFrame,
        emphasis: 'keyword',
      });
    }
  }

  // Add a persistent label every ~1 second (every 1-2 beats) for high label density
  const intervalFrames = 30; // ~1 second at 30fps
  for (let frame = 0; frame < beats[beats.length - 1].endFrame; frame += intervalFrames) {
    const labelNum = Math.floor(frame / intervalFrames) + 1;
    if (labelNum <= 60) { // Cap at 60 labels
      labels.push({
        text: `RULE ${labelNum}`,
        x: canvasWidth * 0.15,
        y: labelY + (labelNum % 5) * 50,
        startFrame: frame,
        endFrame: beats[beats.length - 1].endFrame,
        emphasis: 'keyword',
      });
    }
  }

  // Also extract from beat text if present
  const levelBeats = beats.filter(b => b.text.includes('LEVEL') || b.text.includes('WEEK') || b.text.includes('DAY'));
  for (let i = 0; i < levelBeats.length; i++) {
    const beat = levelBeats[i];
    const labelText = extractLabel(beat.text);
    if (labelText) {
      labels.push({
        text: labelText,
        x: canvasWidth * 0.15,
        y: labelY + i * 50,
        startFrame: beat.startFrame,
        endFrame: beats[beats.length - 1].endFrame,
        emphasis: 'keyword',
      });
    }
  }

  return labels;
}

function extractLabel(text: string): string | null {
  const match = text.match(/(LEVEL\s*\d+|WEEK\s*\d+|DAY\s*\d+)/i);
  return match ? match[1] : null;
}