import { HostOverlayPipeline, createHostBeatsFromScript } from '../host-overlay';

const silentTraderScript = `THE SILENT TRADER NEVER SPOKE BUT HIS LEDGER SCREAMED MILLIONS. WALL STREET 1929. GOLDMAN BOUGHT WHEN EVERYONE PANICKED. MAGEE LAUGHED. THE PREACHER PRAYED. THE MARKET CRASHED. GOLDMAN SOLD AT THE PEAK. MAGEE LOST EVERYTHING. THE PREACHER FOUND FAITH IN NUMBERS. COMPOUND INTEREST IS THE EIGHTH WONDER. TIME IN THE MARKET BEATS TIMING THE MARKET.`;

const wordTimings = [
  { word: 'THE', startTime: 0.00, endTime: 0.12, startFrame: 0, endFrame: 4, emphasis: false },
  { word: 'SILENT', startTime: 0.12, endTime: 0.38, startFrame: 4, endFrame: 11, emphasis: true },
  { word: 'TRADER', startTime: 0.38, endTime: 0.72, startFrame: 11, endFrame: 22, emphasis: true },
  { word: 'NEVER', startTime: 0.72, endTime: 0.98, startFrame: 22, endFrame: 29, emphasis: true },
  { word: 'SPOKE', startTime: 0.98, endTime: 1.25, startFrame: 29, endFrame: 38, emphasis: false },
  { word: 'BUT', startTime: 1.25, endTime: 1.42, startFrame: 38, endFrame: 43, emphasis: true },
  { word: 'HIS', startTime: 1.42, endTime: 1.58, startFrame: 43, endFrame: 47, emphasis: false },
  { word: 'LEDGER', startTime: 1.58, endTime: 2.05, startFrame: 47, endFrame: 62, emphasis: true },
  { word: 'SCREAMED', startTime: 2.05, endTime: 2.52, startFrame: 62, endFrame: 76, emphasis: true },
  { word: 'MILLIONS', startTime: 2.52, endTime: 3.05, startFrame: 76, endFrame: 92, emphasis: true },
  { word: 'WALL', startTime: 3.05, endTime: 3.32, startFrame: 92, endFrame: 100, emphasis: false },
  { word: 'STREET', startTime: 3.32, endTime: 3.65, startFrame: 100, endFrame: 110, emphasis: true },
  { word: '1929', startTime: 3.65, endTime: 4.05, startFrame: 110, endFrame: 122, emphasis: true },
  { word: 'GOLDMAN', startTime: 4.05, endTime: 4.45, startFrame: 122, endFrame: 134, emphasis: true },
  { word: 'BOUGHT', startTime: 4.45, endTime: 4.82, startFrame: 134, endFrame: 145, emphasis: false },
  { word: 'WHEN', startTime: 4.82, endTime: 5.00, startFrame: 145, endFrame: 150, emphasis: false },
  { word: 'EVERYONE', startTime: 5.00, endTime: 5.38, startFrame: 150, endFrame: 161, emphasis: false },
  { word: 'PANICKED', startTime: 5.38, endTime: 5.85, startFrame: 161, endFrame: 176, emphasis: true },
  { word: 'MAGEE', startTime: 5.85, endTime: 6.20, startFrame: 176, endFrame: 186, emphasis: true },
  { word: 'LAUGHED', startTime: 6.20, endTime: 6.60, startFrame: 186, endFrame: 198, emphasis: false },
  { word: 'THE', startTime: 6.60, endTime: 6.75, startFrame: 198, endFrame: 203, emphasis: false },
  { word: 'PREACHER', startTime: 6.75, endTime: 7.20, startFrame: 203, endFrame: 216, emphasis: true },
  { word: 'PRAYED', startTime: 7.20, endTime: 7.60, startFrame: 216, endFrame: 228, emphasis: false },
  { word: 'THE', startTime: 7.60, endTime: 7.75, startFrame: 228, endFrame: 233, emphasis: false },
  { word: 'MARKET', startTime: 7.75, endTime: 8.15, startFrame: 233, endFrame: 245, emphasis: true },
  { word: 'CRASHED', startTime: 8.15, endTime: 8.60, startFrame: 245, endFrame: 258, emphasis: true },
  { word: 'GOLDMAN', startTime: 8.60, endTime: 9.00, startFrame: 258, endFrame: 270, emphasis: true },
  { word: 'SOLD', startTime: 9.00, endTime: 9.35, startFrame: 270, endFrame: 281, emphasis: true },
  { word: 'AT', startTime: 9.35, endTime: 9.50, startFrame: 281, endFrame: 285, emphasis: false },
  { word: 'THE', startTime: 9.50, endTime: 9.65, startFrame: 285, endFrame: 290, emphasis: false },
  { word: 'PEAK', startTime: 9.65, endTime: 10.10, startFrame: 290, endFrame: 303, emphasis: true },
  { word: 'MAGEE', startTime: 10.10, endTime: 10.45, startFrame: 303, endFrame: 314, emphasis: true },
  { word: 'LOST', startTime: 10.45, endTime: 10.80, startFrame: 314, endFrame: 324, emphasis: true },
  { word: 'EVERYTHING', startTime: 10.80, endTime: 11.25, startFrame: 324, endFrame: 338, emphasis: true },
  { word: 'THE', startTime: 11.25, endTime: 11.40, startFrame: 338, endFrame: 342, emphasis: false },
  { word: 'PREACHER', startTime: 11.40, endTime: 11.85, startFrame: 342, endFrame: 356, emphasis: true },
  { word: 'FOUND', startTime: 11.85, endTime: 12.20, startFrame: 356, endFrame: 366, emphasis: false },
  { word: 'FAITH', startTime: 12.20, endTime: 12.60, startFrame: 366, endFrame: 378, emphasis: true },
  { word: 'IN', startTime: 12.60, endTime: 12.75, startFrame: 378, endFrame: 383, emphasis: false },
  { word: 'NUMBERS', startTime: 12.75, endTime: 13.20, startFrame: 383, endFrame: 396, emphasis: true },
  { word: 'COMPOUND', startTime: 13.20, endTime: 13.65, startFrame: 396, endFrame: 410, emphasis: true },
  { word: 'INTEREST', startTime: 13.65, endTime: 14.10, startFrame: 410, endFrame: 423, emphasis: true },
  { word: 'IS', startTime: 14.10, endTime: 14.25, startFrame: 423, endFrame: 428, emphasis: false },
  { word: 'THE', startTime: 14.25, endTime: 14.40, startFrame: 428, endFrame: 432, emphasis: false },
  { word: 'EIGHTH', startTime: 14.40, endTime: 14.80, startFrame: 432, endFrame: 444, emphasis: true },
  { word: 'WONDER', startTime: 14.80, endTime: 15.25, startFrame: 444, endFrame: 458, emphasis: true },
  { word: 'TIME', startTime: 15.25, endTime: 15.55, startFrame: 458, endFrame: 467, emphasis: true },
  { word: 'IN', startTime: 15.55, endTime: 15.70, startFrame: 467, endFrame: 471, emphasis: false },
  { word: 'THE', startTime: 15.70, endTime: 15.85, startFrame: 471, endFrame: 476, emphasis: false },
  { word: 'MARKET', startTime: 15.85, endTime: 16.25, startFrame: 476, endFrame: 488, emphasis: true },
  { word: 'BEATS', startTime: 16.25, endTime: 16.65, startFrame: 488, endFrame: 500, emphasis: true },
  { word: 'TIMING', startTime: 16.65, endTime: 17.10, startFrame: 500, endFrame: 513, emphasis: true },
  { word: 'THE', startTime: 17.10, endTime: 17.25, startFrame: 513, endFrame: 518, emphasis: false },
  { word: 'MARKET', startTime: 17.25, endTime: 17.70, startFrame: 518, endFrame: 531, emphasis: true },
];

const hostPositions = [
  { x: 0, y: 0, z: 0 },
  { x: 0, y: 0, z: 0 },
  { x: 0, y: 0, z: 0 },
  { x: 0, y: 0, z: 0 },
  { x: 0, y: 0, z: 0 },
  { x: 0, y: 0, z: 0 },
  { x: 0, y: 0, z: 0 },
];

const hostExpressions: HostBeat['hostExpression'][] = [
  'speaking',
  'thinking',
  'reacting',
  'pointing',
  'speaking',
  'reacting',
  'holding',
];

const overlays = [
  [
    { id: 'o1', type: 'text' as const, target: 'screen' as const, position: { x: 540, y: 200 }, size: { width: 400, height: 80 }, rotation: 0, color: 'accent', strokeWidth: 0, startFrame: 0, endFrame: 92, animation: 'fade' as const, label: '1929' },
  ],
  [
    { id: 'o2', type: 'arrow' as const, target: 'screen' as const, position: { x: 540, y: 600 }, size: { width: 100, height: 50 }, rotation: -45, color: 'primary', strokeWidth: 4, startFrame: 92, endFrame: 176, animation: 'draw' as const },
    { id: 'o3', type: 'number' as const, target: 'screen' as const, position: { x: 100, y: 300 }, size: { width: 60, height: 60 }, rotation: 0, color: 'primary', strokeWidth: 3, startFrame: 92, endFrame: 625, animation: 'pop' as const, label: '1' },
  ],
  [
    { id: 'o4', type: 'circle' as const, target: 'host' as const, position: { x: 540, y: 400 }, size: { width: 80, height: 80 }, rotation: 0, color: 'warning', strokeWidth: 4, startFrame: 176, endFrame: 262, animation: 'pulse' as const },
  ],
  [
    { id: 'o5', type: 'box' as const, target: 'screen' as const, position: { x: 340, y: 800 }, size: { width: 400, height: 120 }, rotation: 0, color: 'success', strokeWidth: 3, startFrame: 262, endFrame: 344, animation: 'draw' as const },
    { id: 'o6', type: 'text' as const, target: 'screen' as const, position: { x: 540, y: 860 }, size: { width: 380, height: 60 }, rotation: 0, color: 'success', strokeWidth: 0, startFrame: 262, endFrame: 344, animation: 'fade' as const, label: 'SOLD AT PEAK' },
  ],
  [
    { id: 'o7', type: 'arrow' as const, target: 'screen' as const, position: { x: 540, y: 1000 }, size: { width: 120, height: 60 }, rotation: 90, color: 'warning', strokeWidth: 4, startFrame: 344, endFrame: 420, animation: 'pop' as const },
  ],
  [
    { id: 'o8', type: 'number' as const, target: 'screen' as const, position: { x: 100, y: 400 }, size: { width: 60, height: 60 }, rotation: 0, color: 'primary', strokeWidth: 3, startFrame: 420, endFrame: 625, animation: 'fade' as const, label: '2' },
  ],
];

const codeBlocks = [
  [],
  [
    { id: 'cb1', lines: ['principal = 1000', 'rate = 0.07', 'years = 30', '', 'result = principal * (1 + rate) ** years', 'print(f"${result:,.2f}")'], language: 'python' as const, theme: 'dark' as const, position: { x: 108, y: 1056 }, size: { width: 864, height: 576 }, startFrame: 92, endFrame: 176, highlightLines: [0, 4, 5], scrollSpeed: 0 },
  ],
  [],
  [
    { id: 'cb2', lines: ['# COMPOUND INTEREST FORMULA', 'A = P(1 + r)^t', '', 'P = 1000  # Principal', 'r = 0.07  # 7% annual', 't = 30    # 30 years', '', 'A = 1000 * 1.07**30', 'print(A)  # 7612.26'], language: 'python' as const, theme: 'dark' as const, position: { x: 108, y: 1056 }, size: { width: 864, height: 576 }, startFrame: 420, endFrame: 512, highlightLines: [1, 3, 4, 7], scrollSpeed: 0 },
  ],
  [],
  [],
  [],
];

const lowerThirds = [
  [{ id: 'lt1', text: 'WALL STREET 1929', x: 0.1, y: 0.85, width: 0.8, height: 0.08, startFrame: 0, endFrame: 92, style: 'label' as const }],
  [{ id: 'lt2', text: 'RULE #1: BUY PANIC', x: 0.1, y: 0.85, width: 0.8, height: 0.08, startFrame: 92, endFrame: 176, style: 'label' as const }],
  [{ id: 'lt3', text: 'THE CRASH', x: 0.1, y: 0.85, width: 0.8, height: 0.08, startFrame: 176, endFrame: 262, style: 'label' as const }],
  [{ id: 'lt4', text: 'RULE #2: SELL PEAK', x: 0.1, y: 0.85, width: 0.8, height: 0.08, startFrame: 262, endFrame: 344, style: 'label' as const }],
  [{ id: 'lt5', text: 'MAGEE LOST IT ALL', x: 0.1, y: 0.85, width: 0.8, height: 0.08, startFrame: 344, endFrame: 420, style: 'label' as const }],
  [{ id: 'lt6', text: 'RULE #3: COMPOUND', x: 0.1, y: 0.85, width: 0.8, height: 0.08, startFrame: 420, endFrame: 512, style: 'label' as const }],
  [{ id: 'lt7', text: 'TIME > TIMING', x: 0.1, y: 0.85, width: 0.8, height: 0.08, startFrame: 512, endFrame: 625, style: 'label' as const }],
];

const cameraSpecs = [
  { move: 'push_in' as const, intensity: 0.3, durationFrames: 92, startFrame: 0, composition: 'MS' as const, focusTarget: 'host' as const },
  { move: 'dolly' as const, intensity: 0.4, durationFrames: 84, startFrame: 92, composition: 'OVER_SHOULDER' as const, focusTarget: 'code' as const },
  { move: 'static' as const, intensity: 0, durationFrames: 86, startFrame: 176, composition: 'CU' as const, focusTarget: 'host' as const },
  { move: 'pan_right' as const, intensity: 0.2, durationFrames: 82, startFrame: 262, composition: 'MS' as const, focusTarget: 'overlay' as const },
  { move: 'pull_out' as const, intensity: 0.3, durationFrames: 76, startFrame: 344, composition: 'WS' as const, focusTarget: 'host' as const },
  { move: 'static' as const, intensity: 0, durationFrames: 92, startFrame: 420, composition: 'OVER_SHOULDER' as const, focusTarget: 'code' as const },
  { move: 'static' as const, intensity: 0, durationFrames: 113, startFrame: 512, composition: 'MS' as const, focusTarget: 'host' as const },
];

async function generateAndTest() {
  const beats = createHostBeatsFromScript(
    silentTraderScript,
    wordTimings,
    hostPositions,
    hostExpressions,
    overlays,
    codeBlocks,
    lowerThirds,
    cameraSpecs
  );

  console.log('Generated host beats:', beats.length);
  console.log('Total duration (frames):', beats[beats.length - 1]?.endFrame);
  console.log('Total duration (seconds):', (beats[beats.length - 1]?.endFrame || 0) / 30);

  const overlayElements = HostOverlayPipeline.OverlayEngine({ beats, fps: 30, gradePreset: HostOverlayPipeline.HostGradePresets.host_noir_grade });
  console.log('Overlay elements:', overlayElements.length);

  const pointerOverlays = HostOverlayPipeline.generatePointerOverlays(beats, HostOverlayPipeline.HostGradePresets.host_noir_grade);
  console.log('Pointer overlays:', pointerOverlays.length);

  const reactionOverlays = HostOverlayPipeline.generateReactionOverlays(beats, HostOverlayPipeline.HostGradePresets.host_noir_grade);
  console.log('Reaction overlays:', reactionOverlays.length);

  const codeElements = HostOverlayPipeline.CodeRenderer({ beats, gradePreset: HostOverlayPipeline.HostGradePresets.host_noir_grade });
  console.log('Code elements:', codeElements.length);

  const cameraKeyframes = HostOverlayPipeline.getHostCameraKeyframes(beats);
  console.log('Camera keyframes:', cameraKeyframes.length);

  const parallax = HostOverlayPipeline.generateHostParallax(beats);
  console.log('Parallax layers:', parallax.length);

  const sfxCues = HostOverlayPipeline.generateHostSfxCues(beats);
  console.log('SFX cues:', sfxCues.length);

  const viralAudit = {
    wpm: Math.round((wordTimings.length / ((beats[beats.length - 1]?.endFrame || 1) / 30)) * 60),
    avgCaptionSync: wordTimings.reduce((sum, w) => sum + (w.endFrame - w.startFrame) / 30, 0) / wordTimings.length,
    maxCompositionDuration: Math.max(...beats.map(b => b.camera.durationFrames / 30)),
    labelDensity: lowerThirds.flat().length / ((beats[beats.length - 1]?.endFrame || 1) / 30) * 60,
    sfxSyncRate: sfxCues.filter(c => c.type === 'prop').length / overlays.flat().length,
    cameraMoveRate: beats.filter(b => b.camera.move !== 'static').length / beats.length,
  };

  console.log('\n=== VIRAL PARAMETERS AUDIT ===');
  console.log('WPM:', viralAudit.wpm, '(target: 200+)');
  console.log('Avg caption sync (s):', viralAudit.avgCaptionSync.toFixed(2), '(target: 0.3-0.7)');
  console.log('Max composition duration (s):', viralAudit.maxCompositionDuration.toFixed(1), '(target: ≤2.2)');
  console.log('Labels per minute:', viralAudit.labelDensity.toFixed(1), '(target: 60-300)');
  console.log('Camera move rate:', (viralAudit.cameraMoveRate * 100).toFixed(0) + '%', '(target: >80%)');

  return { beats, viralAudit };
}

generateAndTest().catch(console.error);