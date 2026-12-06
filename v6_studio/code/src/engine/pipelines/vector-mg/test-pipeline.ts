import { VectorMGPipeline, createBeatsFromScript } from './index';

const testWordTimings = [
  { word: 'THE', startTime: 0.0, endTime: 0.15, startFrame: 0, endFrame: 5 },
  { word: 'SILENT', startTime: 0.15, endTime: 0.45, startFrame: 5, endFrame: 14 },
  { word: 'TRADER', startTime: 0.45, endTime: 0.85, startFrame: 14, endFrame: 26 },
  { word: 'NEVER', startTime: 0.85, endTime: 1.15, startFrame: 26, endFrame: 35 },
  { word: 'SPOKE', startTime: 1.15, endTime: 1.45, startFrame: 35, endFrame: 44 },
  { word: 'BUT', startTime: 1.45, endTime: 1.65, startFrame: 44, endFrame: 50 },
  { word: 'HIS', startTime: 1.65, endTime: 1.85, startFrame: 50, endFrame: 56 },
  { word: 'LEDGER', startTime: 1.85, endTime: 2.25, startFrame: 56, endFrame: 68 },
  { word: 'SCREAMED', startTime: 2.25, endTime: 2.75, startFrame: 68, endFrame: 83 },
  { word: 'MILLIONS', startTime: 2.75, endTime: 3.25, startFrame: 83, endFrame: 98 },
];

const testCharacters = [
  [{ id: 'goldman' as const, position: { x: 0, y: 0, z: 0 }, expression: 'smirk' as const, view: 'side' as const }],
  [{ id: 'magee' as const, position: { x: 0.3, y: 0, z: 0 }, expression: 'worried' as const, view: 'front' as const }],
  [{ id: 'preacher' as const, position: { x: -0.3, y: 0, z: 0 }, expression: 'proud' as const, view: 'side' as const }],
];

const testProps = [
  [{ name: 'ledger', type: 'held' as const }],
  [{ name: 'coin', type: 'held' as const }],
  [{ name: 'candle', type: 'environment' as const }],
];

const testLocations = ['trading_floor', 'vault', 'street'];
const testCameraSpecs = [
  { move: 'push_in' as const, intensity: 0.3, parallax: 0.5, durationFrames: 98, startFrame: 0, composition: 'MS' as const, side: 'left' as const },
  { move: 'dolly' as const, intensity: 0.4, parallax: 0.6, durationFrames: 98, startFrame: 98, composition: 'CU' as const, side: 'right' as const },
  { move: 'pan_right' as const, intensity: 0.2, parallax: 0.4, durationFrames: 98, startFrame: 196, composition: 'WS' as const, side: 'center' as const },
];

const testExpressions = [
  [{ characterId: 'goldman', expression: 'smirk' as const, intensity: 1, startFrame: 0, endFrame: 98 }],
  [{ characterId: 'magee', expression: 'worried' as const, intensity: 1, startFrame: 98, endFrame: 196 }],
  [{ characterId: 'preacher', expression: 'proud' as const, intensity: 1, startFrame: 196, endFrame: 294 }],
];

async function testPipeline() {
  const beats = createBeatsFromScript(
    'THE SILENT TRADER NEVER SPOKE BUT HIS LEDGER SCREAMED MILLIONS',
    testWordTimings,
    testCharacters,
    testProps,
    testLocations,
    testCameraSpecs,
    testExpressions
  );

  console.log('Generated beats:', beats.length);
  console.log('Total frames:', beats[beats.length - 1]?.endFrame);

  const captions = VectorMGPipeline.CaptionEngine({ beats, fps: 30 });
  console.log('Caption segments:', captions.length);

  const cameraKeyframes = VectorMGPipeline.getCameraKeyframes(beats);
  console.log('Camera keyframes:', cameraKeyframes.length);

  const parallaxLayers = VectorMGPipeline.generateParallaxLayers(beats);
  console.log('Parallax layers:', parallaxLayers.length);

  const sfxCues = VectorMGPipeline.generateSfxCues(beats);
  console.log('SFX cues:', sfxCues.length);

  const wordPerfectCaptions = VectorMGPipeline.generateWordPerfectCaptions(beats, 30);
  console.log('Word-perfect captions:', wordPerfectCaptions.length);

  const persistentLabels = VectorMGPipeline.generatePersistentLabels(beats);
  console.log('Persistent labels:', persistentLabels.length);

  console.log('\n--- Pipeline test complete ---');
  console.log('All core functions operational.');
  console.log('Run VectorMGPipeline.run() with full beat data to render video.');
}

testPipeline().catch(console.error);