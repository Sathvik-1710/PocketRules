import type { ThreeDBeat, GradePreset3D } from './types';

export interface CharacterRigElement {
  id: string;
  position: [number, number, number];
  rotation: [number, number, number];
  expression: string;
  hold?: { p: [number, number, number]; ry: number; sc: 1.0; id: 0; k: 1 };
  view: 'front' | 'side' | 'back';
}

export function CharacterRig({ beats, look, gradePreset }: { beats: ThreeDBeat[]; look: 'lite' | 'full'; gradePreset: GradePreset3D }): CharacterRigElement[] {
  const characters: CharacterRigElement[] = [];

  for (const beat of beats) {
    for (const char of beat.characters) {
      if (look === 'full' && !isValidFullCharacter(char.id)) {
        console.warn(`Character ${char.id} not available in full look, falling back to lite`);
        continue;
      }

      characters.push({
        id: char.id,
        position: char.position,
        rotation: char.rotation,
        expression: char.expression,
        hold: char.hold,
        view: char.view,
      });
    }
  }

  return characters;
}

function isValidFullCharacter(id: string): boolean {
  const fullCharacters = ['goldman', 'woman', 'man', 'magee'];
  return fullCharacters.includes(id);
}

export function getCharacterModelPath(id: string, look: 'lite' | 'full'): string {
  const basePath = `D:/Roshan/PocketRules/v6_studio/code/src/engine/chars/${look === 'full' ? 'chars_full' : 'chars'}`;
  return `${basePath}/${id}.glb`;
}

export function getCharacterExpressionMorphTargets(expression: string): Record<string, number> {
  const morphTargets: Record<string, Record<string, number>> = {
    'neutral': { mouthOpen: 0, browInnerUp: 0, browOuterUp: 0, eyeSquint: 0, cheekPuff: 0 },
    'happy': { mouthOpen: 0.2, browInnerUp: 0, browOuterUp: 0.3, eyeSquint: 0.4, cheekPuff: 0.3, mouthSmile: 0.8 },
    'sad': { mouthOpen: 0.1, browInnerUp: 0.6, browOuterUp: 0, eyeSquint: 0.2, cheekPuff: 0, mouthFrown: 0.6 },
    'smirk': { mouthOpen: 0.1, browInnerUp: 0.2, browOuterUp: 0.4, eyeSquint: 0.3, cheekPuff: 0.2, mouthSmile: 0.5, mouthCorner: 0.6 },
    'worried': { mouthOpen: 0.15, browInnerUp: 0.7, browOuterUp: 0.3, eyeSquint: 0.3, cheekPuff: 0 },
    'surprised': { mouthOpen: 0.8, browInnerUp: 0.8, browOuterUp: 0.8, eyeSquint: 0, cheekPuff: 0 },
    'closed': { mouthOpen: 0, browInnerUp: 0, browOuterUp: 0, eyeSquint: 1, cheekPuff: 0 },
    'wink': { mouthOpen: 0, browInnerUp: 0, browOuterUp: 0, eyeSquint: 0.8, cheekPuff: 0, winkLeft: 1 },
    'angry': { mouthOpen: 0.2, browInnerUp: 0.9, browOuterUp: 0.2, eyeSquint: 0.6, cheekPuff: 0.2, mouthFrown: 0.4 },
    'smug': { mouthOpen: 0.1, browInnerUp: 0.1, browOuterUp: 0.5, eyeSquint: 0.4, cheekPuff: 0.3, mouthSmile: 0.6 },
    'tired': { mouthOpen: 0.2, browInnerUp: 0.2, browOuterUp: 0, eyeSquint: 0.7, cheekPuff: 0 },
    'proud': { mouthOpen: 0.1, browInnerUp: 0, browOuterUp: 0.4, eyeSquint: 0.2, cheekPuff: 0.2, mouthSmile: 0.5, chinUp: 0.3 },
  };
  return morphTargets[expression] || morphTargets.neutral;
}

export function generateCharacterAnimationKeys(beats: ThreeDBeat[]): Record<string, { frame: number; expression: string; position: [number, number, number]; rotation: [number, number, number] }[]> {
  const keys: Record<string, { frame: number; expression: string; position: [number, number, number]; rotation: [number, number, number] }[]> = {};

  for (const beat of beats) {
    for (const char of beat.characters) {
      if (!keys[char.id]) keys[char.id] = [];

      keys[char.id].push({
        frame: beat.startFrame,
        expression: char.expression,
        position: char.position,
        rotation: char.rotation,
      });

      keys[char.id].push({
        frame: beat.endFrame,
        expression: char.expression,
        position: char.position,
        rotation: char.rotation,
      });
    }
  }

  return keys;
}

export function validateCharacterGrip(hold: { p: [number, number, number]; ry: number; sc: 1.0; id: 0; k: 1 } | undefined): boolean {
  if (!hold) return true;
  if (hold.sc !== 1.0) {
    console.warn(`Invalid grip scale: ${hold.sc}. Must be 1.0 to prevent neck-height bar and chin-folded elbows.`);
    return false;
  }
  return true;
}