import type { HostBeat, CodeBlockRequirement, HostGradePreset } from './types';

export interface CodeBlockElement {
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
}

export function CodeRenderer({ beats, gradePreset }: { beats: HostBeat[]; gradePreset: HostGradePreset }): CodeBlockElement[] {
  const elements: CodeBlockElement[] = [];

  for (const beat of beats) {
    for (const codeBlock of beat.codeBlocks) {
      const highlightedLines = applySyntaxHighlight(codeBlock.lines, codeBlock.language, codeBlock.highlightLines);
      elements.push({
        lines: highlightedLines,
        x: codeBlock.position.x,
        y: codeBlock.position.y,
        width: codeBlock.size.width,
        height: codeBlock.size.height,
        language: codeBlock.language,
        theme: codeBlock.theme,
        startFrame: codeBlock.startFrame,
        endFrame: codeBlock.endFrame,
        highlightLines: codeBlock.highlightLines,
      });
    }

    if (beat.text.includes('CODE') || beat.text.includes('SCRIPT') || beat.text.includes('FUNCTION')) {
      elements.push({
        lines: generatePlaceholderCode(beat.text, beat.index),
        x: width * 0.1,
        y: height * 0.6,
        width: width * 0.8,
        height: height * 0.3,
        language: 'python',
        theme: 'dark',
        startFrame: beat.startFrame,
        endFrame: beat.endFrame,
        highlightLines: [0, 2, 4],
      });
    }
  }

  return elements;
}

function applySyntaxHighlight(lines: string[], language: string, highlightLines: number[]): string[] {
  return lines.map((line, i) => {
    if (highlightLines.includes(i)) {
      return `<mark>${escapeHtml(line)}</mark>`;
    }
    return escapeHtml(line);
  });
}

function escapeHtml(text: string): string {
  return text
    .replace(/&/g, '&amp;')
    .replace(/</g, '&lt;')
    .replace(/>/g, '&gt;')
    .replace(/"/g, '&quot;')
    .replace(/'/g, '&#039;');
}

function generatePlaceholderCode(triggerText: string, beatIndex: number): string[] {
  const templates: Record<string, string[]> = {
    'python': [
      'def calculate_compound_interest(principal, rate, years):',
      '    return principal * (1 + rate) ** years',
      '',
      'result = calculate_compound_interest(1000, 0.07, 30)',
      'print(f"${result:,.2f}")  # $7,612.26',
    ],
    'javascript': [
      'function compoundInterest(principal, rate, years) {',
      '  return principal * Math.pow(1 + rate, years);',
      '}',
      '',
      'console.log($${compoundInterest(1000, 0.07, 30).toLocaleString()});',
    ],
    'default': [
      '// Pocket Rules Engine',
      'const result = principal * (1 + rate) ** years;',
      'console.log(result);',
    ],
  };

  if (triggerText.toLowerCase().includes('python')) return templates.python;
  if (triggerText.toLowerCase().includes('javascript') || triggerText.toLowerCase().includes('js')) return templates.javascript;
  return templates.default;
}

export function generateCodeFromBeat(beat: HostBeat, language: 'python' | 'javascript' | 'typescript' = 'python'): CodeBlockRequirement {
  const lines = generatePlaceholderCode(beat.text, beat.index);
  return {
    id: `code_${beat.index}`,
    lines,
    language,
    theme: 'dark',
    position: { x: width * 0.1, y: height * 0.55 },
    size: { width: width * 0.8, height: height * 0.3 },
    startFrame: beat.startFrame,
    endFrame: beat.endFrame,
    highlightLines: [0, Math.floor(lines.length / 2), lines.length - 1].filter(l => l < lines.length),
    scrollSpeed: 0,
  };
}

export function generateScrollingCode(beats: HostBeat[], totalLines: number, gradePreset: HostGradePreset): CodeBlockElement[] {
  const allLines: string[] = [];
  for (const beat of beats) {
    allLines.push(...generatePlaceholderCode(beat.text, beat.index));
  }

  const elements: CodeBlockElement[] = [];
  const chunkSize = 15;
  for (let i = 0; i < allLines.length; i += chunkSize) {
    const chunk = allLines.slice(i, i + chunkSize);
    const beatIndex = Math.floor(i / chunkSize) % beats.length;
    const beat = beats[beatIndex];

    elements.push({
      lines: chunk.map((line, idx) => escapeHtml(line)),
      x: width * 0.1,
      y: height * 0.55,
      width: width * 0.8,
      height: height * 0.3,
      language: 'python',
      theme: 'dark',
      startFrame: beat.startFrame + Math.floor(i / chunkSize) * 15,
      endFrame: beat.endFrame,
      highlightLines: [],
    });
  }

  return elements;
}

const width = 1080;
const height = 1920;