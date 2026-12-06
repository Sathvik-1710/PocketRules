import type { ThreeDBeat } from './types';

export interface SFXCue {
  frame: number;
  file: string;
  volume: number;
  type: 'prop' | 'camera' | 'expression' | 'ambient' | 'transition';
}

export function SFXSync({ beats, fps }: { beats: ThreeDBeat[]; fps: number }): SFXCue[] {
  const cues: SFXCue[] = [];

  const propSfxMap: Record<string, string> = {
    'ledger': 'ledger_slam.wav',
    'coin': 'coin_drop.wav',
    'jar': 'jar_clink.wav',
    'quill': 'quill_scratch.wav',
    'candle': 'match_strike.wav',
    'scroll': 'paper_rustle.wav',
    'map': 'paper_rustle.wav',
    'door': 'door_creak.wav',
    'footstep': 'footstep_wood.wav',
    'gasp': 'gasp.wav',
    'scribble': 'pencil_scribble.wav',
    'stamp': 'stamp_thud.wav',
    'bell': 'shop_bell.wav',
    'typewriter': 'typewriter_keys.wav',
    'chalk': 'chalk_squeak.wav',
    'ticker': 'stock_ticker.wav',
    'shout': 'crowd_murmur.wav',
  };

  for (const beat of beats) {
    for (const prop of beat.props) {
      if (propSfxMap[prop.name]) {
        cues.push({
          frame: beat.startFrame,
          file: `D:/Roshan/PocketRules/assets/sfx/foley_clean/${propSfxMap[prop.name]}`,
          volume: 0.6,
          type: 'prop',
        });
      }
    }

    if (beat.camera.move !== 'static') {
      const moveSfx = getCameraMoveSfx(beat.camera.move);
      if (moveSfx) {
        cues.push({
          frame: beat.startFrame,
          file: `D:/Roshan/PocketRules/assets/sfx/foley_clean/${moveSfx}`,
          volume: 0.3,
          type: 'camera',
        });
      }
    }

    for (const expr of beat.expressions) {
      if (expr.intensity > 0.7) {
        cues.push({
          frame: expr.startFrame,
          file: `D:/Roshan/PocketRules/assets/sfx/foley_clean/${getExpressionSfx(expr.expression)}`,
          volume: 0.4,
          type: 'expression',
        });
      }
    }

    if (beat.index > 0) {
      const prevBeat = beats[beat.index - 1];
      if (beat.camera.composition !== prevBeat.camera.composition) {
        cues.push({
          frame: beat.startFrame,
          file: 'D:/Roshan/PocketRules/assets/sfx/foley_clean/whoosh_short.wav',
          volume: 0.25,
          type: 'transition',
        });
      }
    }
  }

  cues.push({
    frame: 0,
    file: 'D:/Roshan/PocketRules/assets/music/Hall of the Mountain King.mp3',
    volume: 0.14,
    type: 'ambient',
  });

  return cues.sort((a, b) => a.frame - b.frame);
}

function getCameraMoveSfx(move: string): string | null {
  const map: Record<string, string> = {
    'push_in': 'whoosh_in.wav',
    'pull_out': 'whoosh_out.wav',
    'orbit': 'whoosh_orbit.wav',
    'crane': 'whoosh_crane.wav',
    'dolly': 'whoosh_dolly.wav',
    'pan_left': 'whoosh_pan.wav',
    'pan_right': 'whoosh_pan.wav',
    'tilt_up': 'whoosh_tilt.wav',
    'tilt_down': 'whoosh_tilt.wav',
  };
  return map[move] || null;
}

function getExpressionSfx(expression: string): string {
  const map: Record<string, string> = {
    'surprised': 'gasp.wav',
    'shock': 'gasp.wav',
    'angry': 'grunt.wav',
    'happy': 'chuckle.wav',
    'sad': 'sigh.wav',
    'worried': 'gasp.wav',
    'smirk': 'chuckle.wav',
    'proud': 'chuckle.wav',
  };
  return map[expression] || 'pop.wav';
}

export function generateMusicCues(beats: ThreeDBeat[], musicPath: string): SFXCue[] {
  return [{
    frame: 0,
    file: musicPath,
    volume: 0.14,
    type: 'ambient',
  }];
}

export function applyAudioDucking(cues: SFXCue[], voiceFrames: { start: number; end: number }[]): SFXCue[] {
  return cues.map(cue => {
    const isDuringSpeech = voiceFrames.some(vf => cue.frame >= vf.start && cue.frame <= vf.end);
    if (isDuringSpeech && cue.type !== 'ambient') {
      return { ...cue, volume: cue.volume * 0.7 };
    }
    return cue;
  });
}