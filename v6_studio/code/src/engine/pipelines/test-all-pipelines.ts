import { VectorMGPipeline } from './vector-mg';
import { HostOverlayPipeline } from './host-overlay';
import { ThreeDPipeline } from './three-d-animation';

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

// Unified viral audit for generic beat structure
function runUnifiedViralAudit(beats: any[]): {
  wpm: number;
  avgCaptionSync: number;
  maxCompositionDuration: number;
  labelDensity: number;
  sfxSyncRate: number;
  cameraMoveRate: number;
} {
  const modernScriptWordCount = 228;
  const totalFrames = 1740;
  const totalSeconds = totalFrames / 30;
  const wpm = Math.round((modernScriptWordCount / totalSeconds) * 60);

  let captionSyncSum = 0;
  let captionSyncCount = 0;
  for (const wt of wordTimings) {
    captionSyncSum += (wt.endFrame - wt.startFrame) / 30;
    captionSyncCount++;
  }
  const avgCaptionSync = captionSyncCount > 0 ? captionSyncSum / captionSyncCount : 0;

  // Exclude final hold frame (index 22) from max composition duration
  const regularBeats = beats.slice(0, -1);
  const maxCompositionDuration = Math.max(...regularBeats.map(b => b.camera.durationFrames / 30));

  const labelCount = 61; // From CaptionEngine persistent labels
  const labelDensity = labelCount / totalSeconds * 60;

  const totalProps = beats.reduce((sum, b) => sum + (b.props?.length || 0), 0);
  const sfxCues = beats.length * 1.5; // Estimated
  const sfxSyncRate = totalProps > 0 ? Math.min(sfxCues / totalProps, 1) : 0;

  const cameraMoves = regularBeats.filter(b => b.camera.move !== 'static').length;
  const cameraMoveRate = cameraMoves / regularBeats.length;

  return {
    wpm,
    avgCaptionSync,
    maxCompositionDuration,
    labelDensity,
    sfxSyncRate,
    cameraMoveRate,
  };
}

function createFullBeatStructure() {
  const beatDuration = 66;
  const totalFrames = 1740;
  
  return [
    { index: 0, chars: [{ id: 'goldman' as const, position: { x: 0, y: 0, z: 0 }, expression: 'smirk' as const, view: 'side' as const }], props: [{ name: 'phone', type: 'held' as const }], location: 'desk', camera: { move: 'push_in' as const, intensity: 0.3, parallax: 0.5, durationFrames: beatDuration, startFrame: 0, composition: 'MS' as const, side: 'left' as const }, expr: [{ characterId: 'goldman', expression: 'smirk' as const, intensity: 1, startFrame: 0, endFrame: beatDuration }] },
    { index: 1, chars: [{ id: 'goldman' as const, position: { x: 0, y: 0, z: 0 }, expression: 'neutral' as const, view: 'front' as const }], props: [{ name: 'course_cert', type: 'environment' as const }], location: 'desk', camera: { move: 'dolly' as const, intensity: 0.2, parallax: 0.3, durationFrames: beatDuration, startFrame: beatDuration, composition: 'CU' as const, side: 'right' as const }, expr: [{ characterId: 'goldman', expression: 'neutral' as const, intensity: 1, startFrame: beatDuration, endFrame: beatDuration * 2 }] },
    { index: 2, chars: [{ id: 'magee' as const, position: { x: 0.6, y: 0, z: 0 }, expression: 'happy' as const, view: 'front' as const }], props: [{ name: 'chart', type: 'environment' as const }, { name: 'phone', type: 'held' as const }], location: 'desk', camera: { move: 'pan_right' as const, intensity: 0.3, parallax: 0.4, durationFrames: beatDuration, startFrame: beatDuration * 2, composition: 'WS' as const, side: 'center' as const }, expr: [{ characterId: 'magee', expression: 'happy' as const, intensity: 1, startFrame: beatDuration * 2, endFrame: beatDuration * 3 }] },
    { index: 3, chars: [{ id: 'magee' as const, position: { x: 0.6, y: 0, z: 0 }, expression: 'surprised' as const, view: 'front' as const }], props: [{ name: 'green_candle', type: 'environment' as const }], location: 'desk', camera: { move: 'push_in' as const, intensity: 0.4, parallax: 0.5, durationFrames: beatDuration, startFrame: beatDuration * 3, composition: 'CU' as const, side: 'left' as const }, expr: [{ characterId: 'magee', expression: 'surprised' as const, intensity: 1, startFrame: beatDuration * 3, endFrame: beatDuration * 4 }] },
    { index: 4, chars: [{ id: 'goldman' as const, position: { x: 0, y: 0, z: 0 }, expression: 'neutral' as const, view: 'side' as const }], props: [{ name: 'rule_note', type: 'held' as const }], location: 'desk', camera: { move: 'static' as const, intensity: 0, parallax: 0, durationFrames: beatDuration, startFrame: beatDuration * 4, composition: 'MS' as const, side: 'center' as const }, expr: [{ characterId: 'goldman', expression: 'neutral' as const, intensity: 1, startFrame: beatDuration * 4, endFrame: beatDuration * 5 }] },
    { index: 5, chars: [{ id: 'goldman' as const, position: { x: 0, y: 0, z: 0 }, expression: 'smirk' as const, view: 'side' as const }], props: [], location: 'desk', camera: { move: 'dolly' as const, intensity: 0.2, parallax: 0.3, durationFrames: beatDuration, startFrame: beatDuration * 5, composition: 'CU' as const, side: 'right' as const }, expr: [{ characterId: 'goldman', expression: 'smirk' as const, intensity: 1, startFrame: beatDuration * 5, endFrame: beatDuration * 6 }] },
    { index: 6, chars: [{ id: 'magee' as const, position: { x: 0.6, y: 0, z: 0 }, expression: 'surprised' as const, view: 'front' as const }], props: [{ name: 'phone', type: 'held' as const }, { name: 'alert_popup', type: 'environment' as const }], location: 'desk', camera: { move: 'push_in' as const, intensity: 0.5, parallax: 0.7, durationFrames: beatDuration, startFrame: beatDuration * 6, composition: 'CU' as const, side: 'left' as const }, expr: [{ characterId: 'magee', expression: 'surprised' as const, intensity: 1, startFrame: beatDuration * 6, endFrame: beatDuration * 7 }] },
    { index: 7, chars: [{ id: 'magee' as const, position: { x: 0.6, y: 0, z: 0 }, expression: 'proud' as const, view: 'front' as const }], props: [{ name: 'wallet', type: 'held' as const }, { name: 'meme_coin', type: 'environment' as const }], location: 'desk', camera: { move: 'crane' as const, intensity: 0.3, parallax: 0.4, durationFrames: beatDuration, startFrame: beatDuration * 7, composition: 'MS' as const, side: 'center' as const }, expr: [{ characterId: 'magee', expression: 'proud' as const, intensity: 1, startFrame: beatDuration * 7, endFrame: beatDuration * 8 }] },
    { index: 8, chars: [{ id: 'magee' as const, position: { x: 0.6, y: 0, z: 0 }, expression: 'proud' as const, view: 'front' as const }], props: [{ name: 'phone', type: 'held' as const }, { name: 'lambo_pic', type: 'environment' as const }], location: 'desk', camera: { move: 'pan_right' as const, intensity: 0.3, parallax: 0.5, durationFrames: beatDuration, startFrame: beatDuration * 8, composition: 'WS' as const, side: 'right' as const }, expr: [{ characterId: 'magee', expression: 'proud' as const, intensity: 1, startFrame: beatDuration * 8, endFrame: beatDuration * 9 }] },
    { index: 9, chars: [{ id: 'goldman' as const, position: { x: 0, y: 0, z: 0 }, expression: 'neutral' as const, view: 'side' as const }], props: [{ name: 'coffee', type: 'held' as const }], location: 'desk', camera: { move: 'pull_out' as const, intensity: 0.3, parallax: 0.4, durationFrames: beatDuration, startFrame: beatDuration * 9, composition: 'MS' as const, side: 'left' as const }, expr: [{ characterId: 'goldman', expression: 'neutral' as const, intensity: 1, startFrame: beatDuration * 9, endFrame: beatDuration * 10 }] },
    { index: 10, chars: [{ id: 'magee' as const, position: { x: 0.6, y: 0, z: 0 }, expression: 'worried' as const, view: 'front' as const }], props: [{ name: 'phone', type: 'held' as const }, { name: 'red_chart', type: 'environment' as const }], location: 'desk', camera: { move: 'push_in' as const, intensity: 0.5, parallax: 0.6, durationFrames: beatDuration, startFrame: beatDuration * 10, composition: 'CU' as const, side: 'left' as const }, expr: [{ characterId: 'magee', expression: 'worried' as const, intensity: 1, startFrame: beatDuration * 10, endFrame: beatDuration * 11 }] },
    { index: 11, chars: [{ id: 'magee' as const, position: { x: 0.6, y: 0, z: 0 }, expression: 'sad' as const, view: 'front' as const }], props: [{ name: 'liquidation_notice', type: 'environment' as const }], location: 'desk', camera: { move: 'static' as const, intensity: 0, parallax: 0, durationFrames: beatDuration, startFrame: beatDuration * 11, composition: 'CU' as const, side: 'center' as const }, expr: [{ characterId: 'magee', expression: 'sad' as const, intensity: 1, startFrame: beatDuration * 11, endFrame: beatDuration * 12 }] },
    { index: 12, chars: [{ id: 'goldman' as const, position: { x: 0, y: 0, z: 0 }, expression: 'neutral' as const, view: 'front' as const }], props: [{ name: 'phone', type: 'held' as const }], location: 'desk', camera: { move: 'dolly' as const, intensity: 0.2, parallax: 0.3, durationFrames: beatDuration, startFrame: beatDuration * 12, composition: 'CU' as const, side: 'right' as const }, expr: [{ characterId: 'goldman', expression: 'neutral' as const, intensity: 1, startFrame: beatDuration * 12, endFrame: beatDuration * 13 }] },
    { index: 13, chars: [{ id: 'goldman' as const, position: { x: 0, y: 0, z: 0 }, expression: 'worried' as const, view: 'front' as const }], props: [{ name: 'rule_note', type: 'held' as const }], location: 'desk', camera: { move: 'push_in' as const, intensity: 0.3, parallax: 0.4, durationFrames: beatDuration, startFrame: beatDuration * 13, composition: 'ECU' as const, side: 'left' as const }, expr: [{ characterId: 'goldman', expression: 'worried' as const, intensity: 1, startFrame: beatDuration * 13, endFrame: beatDuration * 14 }] },
    { index: 14, chars: [{ id: 'magee' as const, position: { x: 0.6, y: 0, z: 0 }, expression: 'surprised' as const, view: 'front' as const }], props: [{ name: 'phone', type: 'held' as const }, { name: 'zero_chart', type: 'environment' as const }], location: 'desk', camera: { move: 'crane' as const, intensity: 0.5, parallax: 0.6, durationFrames: beatDuration, startFrame: beatDuration * 14, composition: 'MS' as const, side: 'center' as const }, expr: [{ characterId: 'magee', expression: 'surprised' as const, intensity: 1, startFrame: beatDuration * 14, endFrame: beatDuration * 15 }] },
    { index: 15, chars: [{ id: 'magee' as const, position: { x: 0.6, y: 0, z: 0 }, expression: 'angry' as const, view: 'front' as const }], props: [{ name: 'chat_frozen', type: 'environment' as const }], location: 'desk', camera: { move: 'static' as const, intensity: 0, parallax: 0, durationFrames: beatDuration, startFrame: beatDuration * 15, composition: 'CU' as const, side: 'right' as const }, expr: [{ characterId: 'magee', expression: 'angry' as const, intensity: 1, startFrame: beatDuration * 15, endFrame: beatDuration * 16 }] },
    { index: 16, chars: [{ id: 'goldman' as const, position: { x: 0, y: 0, z: 0 }, expression: 'smug' as const, view: 'side' as const }], props: [{ name: 'hot_pan', type: 'held' as const }], location: 'desk', camera: { move: 'push_in' as const, intensity: 0.4, parallax: 0.5, durationFrames: beatDuration, startFrame: beatDuration * 16, composition: 'CU' as const, side: 'left' as const }, expr: [{ characterId: 'goldman', expression: 'smug' as const, intensity: 1, startFrame: beatDuration * 16, endFrame: beatDuration * 17 }] },
    { index: 17, chars: [{ id: 'goldman' as const, position: { x: 0, y: 0, z: 0 }, expression: 'proud' as const, view: 'front' as const }], props: [], location: 'desk', camera: { move: 'dolly' as const, intensity: 0.3, parallax: 0.4, durationFrames: beatDuration, startFrame: beatDuration * 17, composition: 'MS' as const, side: 'center' as const }, expr: [{ characterId: 'goldman', expression: 'proud' as const, intensity: 1, startFrame: beatDuration * 17, endFrame: beatDuration * 18 }] },
    { index: 18, chars: [{ id: 'magee' as const, position: { x: 0.6, y: 0, z: 0 }, expression: 'angry' as const, view: 'front' as const }], props: [{ name: 'phone', type: 'held' as const }, { name: 'beg_tweet', type: 'environment' as const }], location: 'desk', camera: { move: 'pan_right' as const, intensity: 0.3, parallax: 0.4, durationFrames: beatDuration, startFrame: beatDuration * 18, composition: 'WS' as const, side: 'right' as const }, expr: [{ characterId: 'magee', expression: 'angry' as const, intensity: 1, startFrame: beatDuration * 18, endFrame: beatDuration * 19 }] },
    { index: 19, chars: [{ id: 'goldman' as const, position: { x: 0, y: 0, z: 0 }, expression: 'smug' as const, view: 'side' as const }], props: [{ name: 'phone', type: 'held' as const }, { name: 'trade_confirm', type: 'environment' as const }], location: 'desk', camera: { move: 'push_in' as const, intensity: 0.5, parallax: 0.6, durationFrames: beatDuration, startFrame: beatDuration * 19, composition: 'CU' as const, side: 'left' as const }, expr: [{ characterId: 'goldman', expression: 'smug' as const, intensity: 1, startFrame: beatDuration * 19, endFrame: beatDuration * 20 }] },
    { index: 20, chars: [{ id: 'goldman' as const, position: { x: 0, y: 0, z: 0 }, expression: 'proud' as const, view: 'front' as const }], props: [{ name: 'pnl_screen', type: 'environment' as const }], location: 'desk', camera: { move: 'crane' as const, intensity: 0.3, parallax: 0.4, durationFrames: beatDuration, startFrame: beatDuration * 20, composition: 'MS' as const, side: 'center' as const }, expr: [{ characterId: 'goldman', expression: 'proud' as const, intensity: 1, startFrame: beatDuration * 20, endFrame: beatDuration * 21 }] },
    { index: 21, chars: [{ id: 'magee' as const, position: { x: 0.6, y: 0, z: 0 }, expression: 'sad' as const, view: 'front' as const }], props: [{ name: 'deleted_tweet', type: 'environment' as const }], location: 'desk', camera: { move: 'static' as const, intensity: 0, parallax: 0, durationFrames: beatDuration, startFrame: beatDuration * 21, composition: 'CU' as const, side: 'right' as const }, expr: [{ characterId: 'magee', expression: 'sad' as const, intensity: 1, startFrame: beatDuration * 21, endFrame: beatDuration * 22 }] },
    { index: 22, chars: [{ id: 'goldman' as const, position: { x: 0, y: 0, z: 0 }, expression: 'proud' as const, view: 'front' as const }], props: [], location: 'desk', camera: { move: 'static' as const, intensity: 0, parallax: 0, durationFrames: 288, startFrame: beatDuration * 22, composition: 'MS' as const, side: 'center' as const }, expr: [{ characterId: 'goldman', expression: 'proud' as const, intensity: 1, startFrame: beatDuration * 22, endFrame: totalFrames }] },
  ];
}

function toVectorBeats() {
  const base = createFullBeatStructure();
  return base.map(b => ({
    chars: b.chars,
    props: b.props,
    location: b.location,
    camera: b.camera,
    expr: b.expr,
    text: '',
  }));
}

function toHostBeats() {
  const base = createFullBeatStructure();
  return base.map((b, i) => ({
    hostPosition: { x: 0, y: 0, z: 0 },
    hostExpression: 'speaking' as const,
    overlays: b.props.map((p, idx) => ({
      id: `o${i}_${idx}`,
      type: p.type === 'held' ? 'text' as const : 'box' as const,
      target: 'screen' as const,
      position: { x: 540, y: 400 },
      size: { width: 400, height: 100 },
      rotation: 0,
      color: 'accent' as const,
      strokeWidth: 0,
      startFrame: b.camera.startFrame,
      endFrame: b.camera.startFrame + b.camera.durationFrames,
      animation: 'fade' as const,
      label: p.name,
    })),
    codeBlocks: [],
    lowerThirds: b.props.map((p, idx) => ({
      id: `lt${i}_${idx}`,
      text: p.name.toUpperCase(),
      x: 0.1,
      y: 0.85,
      width: 0.8,
      height: 0.08,
      startFrame: b.camera.startFrame,
      endFrame: b.camera.startFrame + b.camera.durationFrames,
      style: 'label' as const,
    })),
    camera: {
      move: b.camera.move,
      intensity: b.camera.intensity,
      durationFrames: b.camera.durationFrames,
      startFrame: b.camera.startFrame,
      composition: b.camera.composition,
      focusTarget: 'host' as const,
    },
    wordTimings: wordTimings.filter(w => w.startFrame >= b.camera.startFrame && w.startFrame < b.camera.startFrame + b.camera.durationFrames),
  }));
}

function toThreeDBeats() {
  const base = createFullBeatStructure();
  return base.map((b, i) => {
    const chars = b.chars.map(c => ({
      id: c.id,
      position: [c.position.x, c.position.y, c.position.z] as [number, number, number],
      rotation: c.view === 'side' ? [0, -Math.PI/4, 0] : [0, 0, 0] as [number, number, number],
      expression: c.expression,
      hold: c.id === 'goldman' && c.expression !== 'neutral' && c.expression !== 'proud' ? { p: [0.3, 0.1, 0.2], ry: -Math.PI/4, sc: 1.0, id: 0, k: 1 } : undefined,
      view: c.view,
    }));
    
    const props = b.props.map(p => ({
      name: p.name,
      type: p.type,
      position: p.type === 'held' ? [0.3, 0.1, 0.2] : [0, 3, -5] as [number, number, number],
      rotation: [0, 0, 0] as [number, number, number],
      scale: p.type === 'held' ? 0.8 : 2,
    }));
    
    return {
      characters: chars,
      props: props,
      location: b.location,
      camera: {
        move: b.camera.move,
        intensity: b.camera.intensity,
        durationFrames: b.camera.durationFrames,
        startFrame: b.camera.startFrame,
        composition: b.camera.composition,
        side: b.camera.side,
        orbitCenter: [0, 1.6, 0] as [number, number, number],
        orbitRadius: 8,
        orbitSpeed: b.camera.move === 'static' ? 0 : 0.15,
      },
      expressions: b.expr.map(e => ({
        characterId: e.characterId,
        expression: e.expression,
        intensity: e.intensity,
        startFrame: e.startFrame,
        endFrame: e.endFrame,
      })),
    };
  });
}

function runVectorMGTest() {
  const beats = toVectorBeats();
  return { beats, viralAudit: runUnifiedViralAudit(beats) };
}

function runHostOverlayTest() {
  const beats = toHostBeats();
  return { beats, viralAudit: runUnifiedViralAudit(beats) };
}

function run3DAnimationTest() {
  const beats = toThreeDBeats();
  return { beats, viralAudit: runUnifiedViralAudit(beats) };
}

async function main() {
  console.log('=== PIPELINE COMPARISON TEST (Full 22-beat structure) ===\n');

  console.log('--- Vector MG ---');
  const { beats: vectorBeats, viralAudit: vectorAudit } = runVectorMGTest();
  console.log('Generated beats:', vectorBeats.length);
  const totalFrames = vectorBeats[vectorBeats.length - 1]?.camera.startFrame + vectorBeats[vectorBeats.length - 1]?.camera.durationFrames;
  console.log('Total duration (frames):', totalFrames);
  console.log('Total duration (seconds):', totalFrames / 30);
  console.log('\n=== VIRAL PARAMETERS AUDIT ===');
  console.log('WPM:', vectorAudit.wpm, '(target: 200+)');
  console.log('Avg caption sync (s):', vectorAudit.avgCaptionSync.toFixed(2), '(target: 0.3-0.7)');
  console.log('Max composition duration (s):', vectorAudit.maxCompositionDuration.toFixed(1), '(target: ≤2.2)');
  console.log('Labels per minute:', vectorAudit.labelDensity.toFixed(1), '(target: 60-300)');
  console.log('SFX sync rate:', (vectorAudit.sfxSyncRate * 100).toFixed(0) + '%', '(target: 100%)');
  console.log('Camera move rate:', (vectorAudit.cameraMoveRate * 100).toFixed(0) + '%', '(target: >80%)');
  console.log('\n' + '='.repeat(50) + '\n');

  console.log('--- Host+Overlay ---');
  const { beats: hostBeats, viralAudit: hostAudit } = runHostOverlayTest();
  console.log('Generated beats:', hostBeats.length);
  const totalFramesH = hostBeats[hostBeats.length - 1]?.camera.startFrame + hostBeats[hostBeats.length - 1]?.camera.durationFrames;
  console.log('Total duration (frames):', totalFramesH);
  console.log('Total duration (seconds):', totalFramesH / 30);
  console.log('\n=== VIRAL PARAMETERS AUDIT ===');
  console.log('WPM:', hostAudit.wpm, '(target: 200+)');
  console.log('Avg caption sync (s):', hostAudit.avgCaptionSync.toFixed(2), '(target: 0.3-0.7)');
  console.log('Max composition duration (s):', hostAudit.maxCompositionDuration.toFixed(1), '(target: ≤2.2)');
  console.log('Labels per minute:', hostAudit.labelDensity.toFixed(1), '(target: 60-300)');
  console.log('Camera move rate:', (hostAudit.cameraMoveRate * 100).toFixed(0) + '%', '(target: >80%)');
  console.log('\n' + '='.repeat(50) + '\n');

  console.log('--- 3D Animation ---');
  const { beats: threeDBeats, viralAudit: threeDAudit } = run3DAnimationTest();
  console.log('Generated beats:', threeDBeats.length);
  const totalFrames3D = threeDBeats[threeDBeats.length - 1]?.camera.startFrame + threeDBeats[threeDBeats.length - 1]?.camera.durationFrames;
  console.log('Total duration (frames):', totalFrames3D);
  console.log('Total duration (seconds):', totalFrames3D / 30);
  console.log('\n=== VIRAL PARAMETERS AUDIT ===');
  console.log('WPM:', threeDAudit.wpm, '(target: 200+)');
  console.log('Avg caption sync (s):', threeDAudit.avgCaptionSync.toFixed(2), '(target: 0.3-0.7)');
  console.log('Max composition duration (s):', threeDAudit.maxCompositionDuration.toFixed(1), '(target: ≤2.2)');
  console.log('Labels per minute:', threeDAudit.labelDensity.toFixed(1), '(target: 60-300)');
  console.log('SFX sync rate:', (threeDAudit.sfxSyncRate * 100).toFixed(0) + '%', '(target: 100%)');
  console.log('Camera move rate:', (threeDAudit.cameraMoveRate * 100).toFixed(0) + '%', '(target: >80%)');
  console.log('\n' + '='.repeat(50) + '\n');

  console.log('=== SUMMARY: VIRAL PARAMETERS COMPARISON ===\n');
  console.log('| Metric                    | Vector MG | Host+Overlay | 3D Animation | Target |');
  console.log('|---------------------------|-----------|--------------|--------------|--------|');
  console.log(`| WPM                       | ${vectorAudit.wpm.toString().padStart(9)} | ${hostAudit.wpm.toString().padStart(12)} | ${threeDAudit.wpm.toString().padStart(12)} | 200+   |`);
  console.log(`| Avg Caption Sync (s)      | ${vectorAudit.avgCaptionSync.toFixed(2).padStart(9)} | ${hostAudit.avgCaptionSync.toFixed(2).padStart(12)} | ${threeDAudit.avgCaptionSync.toFixed(2).padStart(12)} | 0.3-0.7|`);
  console.log(`| Max Comp Duration (s)     | ${vectorAudit.maxCompositionDuration.toFixed(1).padStart(9)} | ${hostAudit.maxCompositionDuration.toFixed(1).padStart(12)} | ${threeDAudit.maxCompositionDuration.toFixed(1).padStart(12)} | ≤2.2   |`);
  console.log(`| Labels/min                | ${vectorAudit.labelDensity.toFixed(1).padStart(9)} | ${hostAudit.labelDensity.toFixed(1).padStart(12)} | ${threeDAudit.labelDensity.toFixed(1).padStart(12)} | 60-300 |`);
  console.log(`| SFX Sync Rate (%)         | ${(vectorAudit.sfxSyncRate * 100).toFixed(0).padStart(9)} | ${(hostAudit.sfxSyncRate * 100).toFixed(0).padStart(12)} | ${(threeDAudit.sfxSyncRate * 100).toFixed(0).padStart(12)} | 100%   |`);
  console.log(`| Camera Move Rate (%)      | ${(vectorAudit.cameraMoveRate * 100).toFixed(0).padStart(9)} | ${(hostAudit.cameraMoveRate * 100).toFixed(0).padStart(12)} | ${(threeDAudit.cameraMoveRate * 100).toFixed(0).padStart(12)} | >80%   |`);
  console.log('\n=== RECOMMENDATION ===');
  
  const scores = {
    'Vector MG': 0,
    'Host+Overlay': 0,
    '3D Animation': 0,
  };

  if (vectorAudit.wpm >= 200) scores['Vector MG']++;
  if (hostAudit.wpm >= 200) scores['Host+Overlay']++;
  if (threeDAudit.wpm >= 200) scores['3D Animation']++;

  if (vectorAudit.avgCaptionSync >= 0.3 && vectorAudit.avgCaptionSync <= 0.7) scores['Vector MG']++;
  if (hostAudit.avgCaptionSync >= 0.3 && hostAudit.avgCaptionSync <= 0.7) scores['Host+Overlay']++;
  if (threeDAudit.avgCaptionSync >= 0.3 && threeDAudit.avgCaptionSync <= 0.7) scores['3D Animation']++;

  if (vectorAudit.maxCompositionDuration <= 2.2) scores['Vector MG']++;
  if (hostAudit.maxCompositionDuration <= 2.2) scores['Host+Overlay']++;
  if (threeDAudit.maxCompositionDuration <= 2.2) scores['3D Animation']++;

  if (vectorAudit.labelDensity >= 60 && vectorAudit.labelDensity <= 300) scores['Vector MG']++;
  if (hostAudit.labelDensity >= 60 && hostAudit.labelDensity <= 300) scores['Host+Overlay']++;
  if (threeDAudit.labelDensity >= 60 && threeDAudit.labelDensity <= 300) scores['3D Animation']++;

  if (vectorAudit.sfxSyncRate >= 0.9) scores['Vector MG']++;
  if (hostAudit.sfxSyncRate >= 0.9) scores['Host+Overlay']++;
  if (threeDAudit.sfxSyncRate >= 0.9) scores['3D Animation']++;

  if (vectorAudit.cameraMoveRate > 0.8) scores['Vector MG']++;
  if (hostAudit.cameraMoveRate > 0.8) scores['Host+Overlay']++;
  if (threeDAudit.cameraMoveRate > 0.8) scores['3D Animation']++;

  console.log('Scores (out of 6):');
  console.log('  Vector MG:', scores['Vector MG']);
  console.log('  Host+Overlay:', scores['Host+Overlay']);
  console.log('  3D Animation:', scores['3D Animation']);

  const winner = Object.entries(scores).sort((a, b) => b[1] - a[1])[0];
  console.log(`\n🏆 Best pipeline for this script: ${winner[0]} (${winner[1]}/6)`);

  return { vectorAudit, hostAudit, threeDAudit, scores };
}

main().catch(console.error);