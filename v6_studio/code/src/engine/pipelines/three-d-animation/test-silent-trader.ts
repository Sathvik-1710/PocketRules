import { ThreeDPipeline, createThreeDBeatsFromScript, runViralParametersAudit } from '../three-d-animation';

const silentTraderScript = `THE SILENT TRADER NEVER SPOKE BUT HIS LEDGER SCREAMED MILLIONS. WALL STREET 1929. GOLDMAN BOUGHT WHEN EVERYONE PANICKED. MAGEE LAUGHED. THE PREACHER PRAYED. THE MARKET CRASHED. GOLDMAN SOLD AT THE PEAK. MAGEE LOST EVERYTHING. THE PREACHER FOUND FAITH IN NUMBERS. COMPOUND INTEREST IS THE EIGHTH WONDER. TIME IN THE MARKET BEATS TIMING THE MARKET.`;

const wordTimings = [
  { word: 'THE', startTime: 0.00, endTime: 0.12, startFrame: 0, endFrame: 4 },
  { word: 'SILENT', startTime: 0.12, endTime: 0.38, startFrame: 4, endFrame: 11 },
  { word: 'TRADER', startTime: 0.38, endTime: 0.72, startFrame: 11, endFrame: 22 },
  { word: 'NEVER', startTime: 0.72, endTime: 0.98, startFrame: 22, endFrame: 29 },
  { word: 'SPOKE', startTime: 0.98, endTime: 1.25, startFrame: 29, endFrame: 38 },
  { word: 'BUT', startTime: 1.25, endTime: 1.42, startFrame: 38, endFrame: 43 },
  { word: 'HIS', startTime: 1.42, endTime: 1.58, startFrame: 43, endFrame: 47 },
  { word: 'LEDGER', startTime: 1.58, endTime: 2.05, startFrame: 47, endFrame: 62 },
  { word: 'SCREAMED', startTime: 2.05, endTime: 2.52, startFrame: 62, endFrame: 76 },
  { word: 'MILLIONS', startTime: 2.52, endTime: 3.05, startFrame: 76, endFrame: 92 },
  { word: 'WALL', startTime: 3.05, endTime: 3.32, startFrame: 92, endFrame: 100 },
  { word: 'STREET', startTime: 3.32, endTime: 3.65, startFrame: 100, endFrame: 110 },
  { word: '1929', startTime: 3.65, endTime: 4.05, startFrame: 110, endFrame: 122 },
  { word: 'GOLDMAN', startTime: 4.05, endTime: 4.45, startFrame: 122, endFrame: 134 },
  { word: 'BOUGHT', startTime: 4.45, endTime: 4.82, startFrame: 134, endFrame: 145 },
  { word: 'WHEN', startTime: 4.82, endTime: 5.00, startFrame: 145, endFrame: 150 },
  { word: 'EVERYONE', startTime: 5.00, endTime: 5.38, startFrame: 150, endFrame: 161 },
  { word: 'PANICKED', startTime: 5.38, endTime: 5.85, startFrame: 161, endFrame: 176 },
  { word: 'MAGEE', startTime: 5.85, endTime: 6.20, startFrame: 176, endFrame: 186 },
  { word: 'LAUGHED', startTime: 6.20, endTime: 6.60, startFrame: 186, endFrame: 198 },
  { word: 'THE', startTime: 6.60, endTime: 6.75, startFrame: 198, endFrame: 203 },
  { word: 'PREACHER', startTime: 6.75, endTime: 7.20, startFrame: 203, endFrame: 216 },
  { word: 'PRAYED', startTime: 7.20, endTime: 7.60, startFrame: 216, endFrame: 228 },
  { word: 'THE', startTime: 7.60, endTime: 7.75, startFrame: 228, endFrame: 233 },
  { word: 'MARKET', startTime: 7.75, endTime: 8.15, startFrame: 233, endFrame: 245 },
  { word: 'CRASHED', startTime: 8.15, endTime: 8.60, startFrame: 245, endFrame: 258 },
  { word: 'GOLDMAN', startTime: 8.60, endTime: 9.00, startFrame: 258, endFrame: 270 },
  { word: 'SOLD', startTime: 9.00, endTime: 9.35, startFrame: 270, endFrame: 281 },
  { word: 'AT', startTime: 9.35, endTime: 9.50, startFrame: 281, endFrame: 285 },
  { word: 'THE', startTime: 9.50, endTime: 9.65, startFrame: 285, endFrame: 290 },
  { word: 'PEAK', startTime: 9.65, endTime: 10.10, startFrame: 290, endFrame: 303 },
  { word: 'MAGEE', startTime: 10.10, endTime: 10.45, startFrame: 303, endFrame: 314 },
  { word: 'LOST', startTime: 10.45, endTime: 10.80, startFrame: 314, endFrame: 324 },
  { word: 'EVERYTHING', startTime: 10.80, endTime: 11.25, startFrame: 324, endFrame: 338 },
  { word: 'THE', startTime: 11.25, endTime: 11.40, startFrame: 338, endFrame: 342 },
  { word: 'PREACHER', startTime: 11.40, endTime: 11.85, startFrame: 342, endFrame: 356 },
  { word: 'FOUND', startTime: 11.85, endTime: 12.20, startFrame: 356, endFrame: 366 },
  { word: 'FAITH', startTime: 12.20, endTime: 12.60, startFrame: 366, endFrame: 378 },
  { word: 'IN', startTime: 12.60, endTime: 12.75, startFrame: 378, endFrame: 383 },
  { word: 'NUMBERS', startTime: 12.75, endTime: 13.20, startFrame: 383, endFrame: 396 },
  { word: 'COMPOUND', startTime: 13.20, endTime: 13.65, startFrame: 396, endFrame: 410 },
  { word: 'INTEREST', startTime: 13.65, endTime: 14.10, startFrame: 410, endFrame: 423 },
  { word: 'IS', startTime: 14.10, endTime: 14.25, startFrame: 423, endFrame: 428 },
  { word: 'THE', startTime: 14.25, endTime: 14.40, startFrame: 428, endFrame: 432 },
  { word: 'EIGHTH', startTime: 14.40, endTime: 14.80, startFrame: 432, endFrame: 444 },
  { word: 'WONDER', startTime: 14.80, endTime: 15.25, startFrame: 444, endFrame: 458 },
  { word: 'TIME', startTime: 15.25, endTime: 15.55, startFrame: 458, endFrame: 467 },
  { word: 'IN', startTime: 15.55, endTime: 15.70, startFrame: 467, endFrame: 471 },
  { word: 'THE', startTime: 15.70, endTime: 15.85, startFrame: 471, endFrame: 476 },
  { word: 'MARKET', startTime: 15.85, endTime: 16.25, startFrame: 476, endFrame: 488 },
  { word: 'BEATS', startTime: 16.25, endTime: 16.65, startFrame: 488, endFrame: 500 },
  { word: 'TIMING', startTime: 16.65, endTime: 17.10, startFrame: 500, endFrame: 513 },
  { word: 'THE', startTime: 17.10, endTime: 17.25, startFrame: 513, endFrame: 518 },
  { word: 'MARKET', startTime: 17.25, endTime: 17.70, startFrame: 518, endFrame: 531 },
];

const characters = [
  [
    { id: 'goldman' as const, position: [0, 0, 0] as [number, number, number], rotation: [0, -Math.PI/4, 0], expression: 'smirk' as const, hold: { p: [0.3, 0.1, 0.2], ry: -Math.PI/4, sc: 1.0, id: 0, k: 1 }, view: 'side' as const },
  ],
  [
    { id: 'magee' as const, position: [1.5, 0, 0] as [number, number, number], rotation: [0, Math.PI, 0], expression: 'worried' as const, view: 'front' as const },
    { id: 'goldman' as const, position: [0, 0, 0] as [number, number, number], rotation: [0, -Math.PI/4, 0], expression: 'smirk' as const, hold: { p: [0.3, 0.1, 0.2], ry: -Math.PI/4, sc: 1.0, id: 0, k: 1 }, view: 'side' as const },
  ],
  [
    { id: 'preacher' as const, position: [-1.5, 0, 0] as [number, number, number], rotation: [0, Math.PI/4, 0], expression: 'proud' as const, view: 'side' as const },
    { id: 'magee' as const, position: [1.5, 0, 0] as [number, number, number], rotation: [0, Math.PI, 0], expression: 'worried' as const, view: 'front' as const },
  ],
  [
    { id: 'goldman' as const, position: [0, 0, 0] as [number, number, number], rotation: [0, -Math.PI/4, 0], expression: 'smug' as const, hold: { p: [0.3, 0.1, 0.2], ry: -Math.PI/4, sc: 1.0, id: 0, k: 1 }, view: 'side' as const },
  ],
  [
    { id: 'magee' as const, position: [1.5, 0, 0] as [number, number, number], rotation: [0, Math.PI, 0], expression: 'sad' as const, view: 'front' as const },
    { id: 'goldman' as const, position: [0, 0, 0] as [number, number, number], rotation: [0, -Math.PI/4, 0], expression: 'smug' as const, hold: { p: [0.3, 0.1, 0.2], ry: -Math.PI/4, sc: 1.0, id: 0, k: 1 }, view: 'side' as const },
  ],
  [
    { id: 'preacher' as const, position: [-1.5, 0, 0] as [number, number, number], rotation: [0, Math.PI/4, 0], expression: 'happy' as const, view: 'side' as const },
    { id: 'goldman' as const, position: [0, 0, 0] as [number, number, number], rotation: [0, -Math.PI/4, 0], expression: 'proud' as const, hold: { p: [0.3, 0.1, 0.2], ry: -Math.PI/4, sc: 1.0, id: 0, k: 1 }, view: 'front' as const },
  ],
  [
    { id: 'goldman' as const, position: [0, 0, 0] as [number, number, number], rotation: [0, 0, 0], expression: 'proud' as const, hold: { p: [0.3, 0.1, 0.2], ry: 0, sc: 1.0, id: 0, k: 1 }, view: 'front' as const },
  ],
];

const props = [
  [
    { name: 'ledger', type: 'held' as const, position: [0.3, 0.1, 0.2] as [number, number, number], rotation: [0, -Math.PI/4, 0] as [number, number, number], scale: 0.8 },
  ],
  [
    { name: 'coin', type: 'held' as const, position: [0.3, 0.1, 0.2] as [number, number, number], rotation: [0, -Math.PI/4, 0] as [number, number, number], scale: 0.5 },
    { name: 'ticker_board', type: 'environment' as const, position: [0, 3, -5] as [number, number, number], rotation: [0, Math.PI, 0] as [number, number, number], scale: 2 },
  ],
  [
    { name: 'candle', type: 'environment' as const, position: [-1, 1, -1] as [number, number, number], rotation: [0, 0, 0] as [number, number, number], scale: 0.5 },
    { name: 'chalkboard', type: 'environment' as const, position: [0, 2, -6] as [number, number, number], rotation: [0, Math.PI, 0] as [number, number, number], scale: 1.5 },
  ],
  [
    { name: 'gold_stack', type: 'environment' as const, position: [2, 0, -1] as [number, number, number], rotation: [0, 0, 0] as [number, number, number], scale: 1 },
    { name: 'ledger', type: 'held' as const, position: [0.3, 0.1, 0.2] as [number, number, number], rotation: [0, -Math.PI/4, 0] as [number, number, number], scale: 0.8 },
  ],
  [
    { name: 'coin', type: 'held' as const, position: [0.3, 0.1, 0.2] as [number, number, number], rotation: [0, -Math.PI/4, 0] as [number, number, number], scale: 0.5 },
    { name: 'vault_door', type: 'environment' as const, position: [0, 1, -4] as [number, number, number], rotation: [0, Math.PI, 0] as [number, number, number], scale: 2 },
  ],
  [
    { name: 'scroll', type: 'held' as const, position: [0.3, 0.1, 0.2] as [number, number, number], rotation: [0, 0, 0] as [number, number, number], scale: 0.7 },
    { name: 'quill', type: 'held' as const, position: [0.5, 0.1, 0.1] as [number, number, number], rotation: [0, 0, 0] as [number, number, number], scale: 0.4 },
  ],
  [
    { name: 'ledger', type: 'held' as const, position: [0.3, 0.1, 0.2] as [number, number, number], rotation: [0, 0, 0] as [number, number, number], scale: 0.8 },
  ],
];

const locations = ['trading_floor', 'trading_floor', 'trading_floor', 'trading_floor', 'vault', 'street', 'office'];

const cameraSpecs = [
  { move: 'orbit' as const, intensity: 0.3, durationFrames: 92, startFrame: 0, composition: 'MS' as const, side: 'left' as const, orbitCenter: [0, 1.6, 0] as [number, number, number], orbitRadius: 8, orbitSpeed: 0.15 },
  { move: 'push_in' as const, intensity: 0.4, durationFrames: 84, startFrame: 92, composition: 'CU' as const, side: 'right' as const, orbitCenter: [0, 1.6, 0] as [number, number, number], orbitRadius: 8, orbitSpeed: 0.1 },
  { move: 'dolly' as const, intensity: 0.2, durationFrames: 86, startFrame: 176, composition: 'WS' as const, side: 'center' as const, orbitCenter: [0, 1.6, 0] as [number, number, number], orbitRadius: 8, orbitSpeed: 0.2 },
  { move: 'orbit' as const, intensity: 0.3, durationFrames: 82, startFrame: 262, composition: 'MS' as const, side: 'left' as const, orbitCenter: [0, 1.6, 0] as [number, number, number], orbitRadius: 8, orbitSpeed: 0.15 },
  { move: 'crane' as const, intensity: 0.4, durationFrames: 76, startFrame: 344, composition: 'WS' as const, side: 'right' as const, orbitCenter: [0, 1.6, 0] as [number, number, number], orbitRadius: 8, orbitSpeed: 0.1 },
  { move: 'pull_out' as const, intensity: 0.3, durationFrames: 92, startFrame: 420, composition: 'CU' as const, side: 'center' as const, orbitCenter: [0, 1.6, 0] as [number, number, number], orbitRadius: 8, orbitSpeed: 0.15 },
  { move: 'static' as const, intensity: 0, durationFrames: 113, startFrame: 512, composition: 'MS' as const, side: 'center' as const, orbitCenter: [0, 1.6, 0] as [number, number, number], orbitRadius: 8, orbitSpeed: 0 },
];

const expressions = [
  [{ characterId: 'goldman', expression: 'smirk' as const, intensity: 1, startFrame: 0, endFrame: 92 }],
  [{ characterId: 'magee', expression: 'worried' as const, intensity: 1, startFrame: 92, endFrame: 176 }, { characterId: 'goldman', expression: 'smirk' as const, intensity: 0.8, startFrame: 92, endFrame: 176 }],
  [{ characterId: 'preacher', expression: 'proud' as const, intensity: 1, startFrame: 176, endFrame: 262 }, { characterId: 'magee', expression: 'worried' as const, intensity: 0.8, startFrame: 176, endFrame: 262 }],
  [{ characterId: 'goldman', expression: 'smug' as const, intensity: 1, startFrame: 262, endFrame: 344 }],
  [{ characterId: 'magee', expression: 'sad' as const, intensity: 1, startFrame: 344, endFrame: 420 }, { characterId: 'goldman', expression: 'smug' as const, intensity: 0.8, startFrame: 344, endFrame: 420 }],
  [{ characterId: 'preacher', expression: 'happy' as const, intensity: 1, startFrame: 420, endFrame: 512 }, { characterId: 'goldman', expression: 'proud' as const, intensity: 0.8, startFrame: 420, endFrame: 512 }],
  [{ characterId: 'goldman', expression: 'proud' as const, intensity: 1, startFrame: 512, endFrame: 625 }],
];

async function generateAndTest() {
  const beats = createThreeDBeatsFromScript(
    silentTraderScript,
    wordTimings,
    characters,
    props,
    locations,
    cameraSpecs,
    expressions
  );

  console.log('Generated 3D beats:', beats.length);
  console.log('Total duration (frames):', beats[beats.length - 1]?.endFrame);
  console.log('Total duration (seconds):', (beats[beats.length - 1]?.endFrame || 0) / 30);

  const captions = ThreeDPipeline.CaptionSystem({ beats, fps: 30, gradePreset: ThreeDPipeline.GradePresets3D.cinematic_lite });
  console.log('Caption segments:', captions.length);

  const wordPerfect = ThreeDPipeline.generateWordPerfectCaptions3D(beats, 30);
  console.log('Word-perfect captions:', wordPerfect.length);

  const persistentLabels = ThreeDPipeline.generatePersistentLabels3D(beats);
  console.log('Persistent labels:', persistentLabels.length);

  const lowerThirds = ThreeDPipeline.generateLowerThirds(beats, ThreeDPipeline.GradePresets3D.cinematic_lite);
  console.log('Lower thirds:', lowerThirds.length);

  const cameraKeyframes = ThreeDPipeline.getEnhancedCameraKeyframes(beats);
  console.log('Camera keyframes:', cameraKeyframes.length);

  const compositionChanges = ThreeDPipeline.generateCompositionChanges(beats);
  console.log('Composition changes:', compositionChanges.length);

  const sfxCues = ThreeDPipeline.generateThreeDSfxCues(beats);
  console.log('SFX cues:', sfxCues.length);

  const characterRigs = ThreeDPipeline.CharacterRig({ beats, look: 'lite', gradePreset: ThreeDPipeline.GradePresets3D.cinematic_lite });
  console.log('Character rigs:', characterRigs.length);

  const charAnimKeys = ThreeDPipeline.generateCharacterAnimationKeys(beats);
  console.log('Character animation keys:', Object.keys(charAnimKeys).length, 'characters');

  const propElements = ThreeDPipeline.PropSystem({ beats, gradePreset: ThreeDPipeline.GradePresets3D.cinematic_lite });
  console.log('Prop elements:', propElements.length);

  const propValidation = ThreeDPipeline.validatePropPlacement(propElements);
  console.log('Prop validation:', propValidation.valid ? 'PASS' : 'FAIL', propValidation.issues);

  const viralAudit = runViralParametersAudit(beats);
  console.log('\n=== VIRAL PARAMETERS AUDIT ===');
  console.log('WPM:', viralAudit.wpm, '(target: 200+)');
  console.log('Avg caption sync (s):', viralAudit.avgCaptionSync.toFixed(2), '(target: 0.3-0.7)');
  console.log('Max composition duration (s):', viralAudit.maxCompositionDuration.toFixed(1), '(target: ≤2.2)');
  console.log('Labels per minute:', viralAudit.labelDensity.toFixed(1), '(target: 60-300)');
  console.log('SFX sync rate:', (viralAudit.sfxSyncRate * 100).toFixed(0) + '%', '(target: 100%)');
  console.log('Camera move rate:', (viralAudit.cameraMoveRate * 100).toFixed(0) + '%', '(target: >80%)');

  return { beats, viralAudit };
}

generateAndTest().catch(console.error);