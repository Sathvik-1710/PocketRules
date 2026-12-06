import { VectorMGPipeline, createBeatsFromScript } from './index';

const silentTraderScript = `If you pay five thousand dollars for a course, you better actually use it. Every morning your loud friend Dave opens ten charts at once. He hits buy on every green candle. He yells, We are all gonna make it. So you put a simple rule on your screen. No trade without a plan. You fold your hands. You wait for your setup. But five minutes later a green alert pops up. Dave just made one hundred times his money on a meme coin. He shows his wallet. Paper hands stay poor. By lunch he is up six figures. He posts pictures of a Lambo. He mocks your empty account. Nice nap buddy. You sip your coffee. You watch. You wait. By two PM the whole Discord is screaming. Red candles everywhere. Daves diamond hands just got wiped. His stack is gone. You check your own account. Zero trades today. One quiet rule. Maybe Dave really was the genius. Then at three PM the rug pulls. The coin Dave pushed goes to zero. Every holder gets wiped. The chat goes silent. You see, chasing fast money is like grabbing a hot pan with bare hands. You look like a genius right before it burns. Now Dave begs in the replies for someone to buy his bags. You finally click. One clean setup. Risk defined. You take the other side. Dave stares at your verified profit and loss. He deletes his tweet. Congratulations. You just got paid to do nothing while everyone else blew up.`;

// 228 words over 58 seconds = ~235 WPM. Each word ~0.25s average.
const words = silentTraderScript.split(' ');
const totalFrames = 1740; // 58s * 30fps
const framesPerWord = totalFrames / words.length;

const wordTimings = words.map((word, i) => {
  const startFrame = Math.floor(i * framesPerWord);
  const endFrame = Math.floor((i + 1) * framesPerWord);
  return {
    word: word.replace(/[.,]/g, ''),
    startTime: startFrame / 30,
    endTime: endFrame / 30,
    startFrame,
    endFrame,
  };
});
wordTimings[wordTimings.length - 1].endFrame = 1740;
wordTimings[wordTimings.length - 1].endTime = 58.0;

// 11 story beats → 22 sub-beats (each ~2.2s = 66 frames) to hit ≤2.2s composition
// Each story beat split into 2: action + reaction
const beatStructure = [
  // Beat 0: Hook - Pay for course
  { chars: [{ id: 'goldman' as const, position: { x: 0, y: 0, z: 0 }, expression: 'smirk' as const, view: 'side' as const }], props: [{ name: 'phone', type: 'held' as const }], location: 'desk', camera: { move: 'push_in' as const, intensity: 0.3, parallax: 0.5, durationFrames: 66, startFrame: 0, composition: 'MS' as const, side: 'left' as const }, expr: [{ characterId: 'goldman', expression: 'smirk' as const, intensity: 1, startFrame: 0, endFrame: 66 }] },
  { chars: [{ id: 'goldman' as const, position: { x: 0, y: 0, z: 0 }, expression: 'neutral' as const, view: 'front' as const }], props: [{ name: 'course_cert', type: 'environment' as const }], location: 'desk', camera: { move: 'dolly' as const, intensity: 0.2, parallax: 0.3, durationFrames: 66, startFrame: 66, composition: 'CU' as const, side: 'right' as const }, expr: [{ characterId: 'goldman', expression: 'neutral' as const, intensity: 1, startFrame: 66, endFrame: 132 }] },
  
  // Beat 1: Setup - Dave opens charts
  { chars: [{ id: 'magee' as const, position: { x: 0.6, y: 0, z: 0 }, expression: 'happy' as const, view: 'front' as const }], props: [{ name: 'chart', type: 'environment' as const }, { name: 'phone', type: 'held' as const }], location: 'desk', camera: { move: 'pan_right' as const, intensity: 0.3, parallax: 0.4, durationFrames: 66, startFrame: 132, composition: 'WS' as const, side: 'center' as const }, expr: [{ characterId: 'magee', expression: 'happy' as const, intensity: 1, startFrame: 132, endFrame: 198 }] },
  { chars: [{ id: 'magee' as const, position: { x: 0.6, y: 0, z: 0 }, expression: 'surprised' as const, view: 'front' as const }], props: [{ name: 'green_candle', type: 'environment' as const }], location: 'desk', camera: { move: 'push_in' as const, intensity: 0.4, parallax: 0.5, durationFrames: 66, startFrame: 198, composition: 'CU' as const, side: 'left' as const }, expr: [{ characterId: 'magee', expression: 'surprised' as const, intensity: 1, startFrame: 198, endFrame: 264 }] },
  
  // Beat 2: Act1 - Your rule
  { chars: [{ id: 'goldman' as const, position: { x: 0, y: 0, z: 0 }, expression: 'neutral' as const, view: 'side' as const }], props: [{ name: 'rule_note', type: 'held' as const }], location: 'desk', camera: { move: 'static' as const, intensity: 0, parallax: 0, durationFrames: 66, startFrame: 264, composition: 'MS' as const, side: 'center' as const }, expr: [{ characterId: 'goldman', expression: 'neutral' as const, intensity: 1, startFrame: 264, endFrame: 330 }] },
  { chars: [{ id: 'goldman' as const, position: { x: 0, y: 0, z: 0 }, expression: 'smirk' as const, view: 'side' as const }], props: [], location: 'desk', camera: { move: 'dolly' as const, intensity: 0.2, parallax: 0.3, durationFrames: 66, startFrame: 330, composition: 'CU' as const, side: 'right' as const }, expr: [{ characterId: 'goldman', expression: 'smirk' as const, intensity: 1, startFrame: 330, endFrame: 396 }] },
  
  // Beat 3: But1 - Dave's alert
  { chars: [{ id: 'magee' as const, position: { x: 0.6, y: 0, z: 0 }, expression: 'surprised' as const, view: 'front' as const }], props: [{ name: 'phone', type: 'held' as const }, { name: 'alert_popup', type: 'environment' as const }], location: 'desk', camera: { move: 'push_in' as const, intensity: 0.5, parallax: 0.7, durationFrames: 66, startFrame: 396, composition: 'CU' as const, side: 'left' as const }, expr: [{ characterId: 'magee', expression: 'surprised' as const, intensity: 1, startFrame: 396, endFrame: 462 }] },
  { chars: [{ id: 'magee' as const, position: { x: 0.6, y: 0, z: 0 }, expression: 'proud' as const, view: 'front' as const }], props: [{ name: 'wallet', type: 'held' as const }, { name: 'meme_coin', type: 'environment' as const }], location: 'desk', camera: { move: 'crane' as const, intensity: 0.3, parallax: 0.4, durationFrames: 66, startFrame: 462, composition: 'MS' as const, side: 'center' as const }, expr: [{ characterId: 'magee', expression: 'proud' as const, intensity: 1, startFrame: 462, endFrame: 528 }] },
  
  // Beat 4: Act2 - Dave flexes
  { chars: [{ id: 'magee' as const, position: { x: 0.6, y: 0, z: 0 }, expression: 'proud' as const, view: 'front' as const }], props: [{ name: 'phone', type: 'held' as const }, { name: 'lambo_pic', type: 'environment' as const }], location: 'desk', camera: { move: 'pan_right' as const, intensity: 0.3, parallax: 0.5, durationFrames: 66, startFrame: 528, composition: 'WS' as const, side: 'right' as const }, expr: [{ characterId: 'magee', expression: 'proud' as const, intensity: 1, startFrame: 528, endFrame: 594 }] },
  { chars: [{ id: 'goldman' as const, position: { x: 0, y: 0, z: 0 }, expression: 'neutral' as const, view: 'side' as const }], props: [{ name: 'coffee', type: 'held' as const }], location: 'desk', camera: { move: 'pull_out' as const, intensity: 0.3, parallax: 0.4, durationFrames: 66, startFrame: 594, composition: 'MS' as const, side: 'left' as const }, expr: [{ characterId: 'goldman', expression: 'neutral' as const, intensity: 1, startFrame: 594, endFrame: 660 }] },
  
  // Beat 5: But2 - Crash
  { chars: [{ id: 'magee' as const, position: { x: 0.6, y: 0, z: 0 }, expression: 'worried' as const, view: 'front' as const }], props: [{ name: 'phone', type: 'held' as const }, { name: 'red_chart', type: 'environment' as const }], location: 'desk', camera: { move: 'push_in' as const, intensity: 0.5, parallax: 0.6, durationFrames: 66, startFrame: 660, composition: 'CU' as const, side: 'left' as const }, expr: [{ characterId: 'magee', expression: 'worried' as const, intensity: 1, startFrame: 660, endFrame: 726 }] },
  { chars: [{ id: 'magee' as const, position: { x: 0.6, y: 0, z: 0 }, expression: 'sad' as const, view: 'front' as const }], props: [{ name: 'liquidation_notice', type: 'environment' as const }], location: 'desk', camera: { move: 'static' as const, intensity: 0, parallax: 0, durationFrames: 66, startFrame: 726, composition: 'CU' as const, side: 'center' as const }, expr: [{ characterId: 'magee', expression: 'sad' as const, intensity: 1, startFrame: 726, endFrame: 792 }] },
  
  // Beat 6: Fakeout - Your empty account
  { chars: [{ id: 'goldman' as const, position: { x: 0, y: 0, z: 0 }, expression: 'neutral' as const, view: 'front' as const }], props: [{ name: 'phone', type: 'held' as const }], location: 'desk', camera: { move: 'dolly' as const, intensity: 0.2, parallax: 0.3, durationFrames: 66, startFrame: 792, composition: 'CU' as const, side: 'right' as const }, expr: [{ characterId: 'goldman', expression: 'neutral' as const, intensity: 1, startFrame: 792, endFrame: 858 }] },
  { chars: [{ id: 'goldman' as const, position: { x: 0, y: 0, z: 0 }, expression: 'worried' as const, view: 'front' as const }], props: [{ name: 'rule_note', type: 'held' as const }], location: 'desk', camera: { move: 'push_in' as const, intensity: 0.3, parallax: 0.4, durationFrames: 66, startFrame: 858, composition: 'ECU' as const, side: 'left' as const }, expr: [{ characterId: 'goldman', expression: 'worried' as const, intensity: 1, startFrame: 858, endFrame: 924 }] },
  
  // Beat 7: Crash - Rug pull
  { chars: [{ id: 'magee' as const, position: { x: 0.6, y: 0, z: 0 }, expression: 'surprised' as const, view: 'front' as const }], props: [{ name: 'phone', type: 'held' as const }, { name: 'zero_chart', type: 'environment' as const }], location: 'desk', camera: { move: 'crane' as const, intensity: 0.5, parallax: 0.6, durationFrames: 66, startFrame: 924, composition: 'MS' as const, side: 'center' as const }, expr: [{ characterId: 'magee', expression: 'surprised' as const, intensity: 1, startFrame: 924, endFrame: 990 }] },
  { chars: [{ id: 'magee' as const, position: { x: 0.6, y: 0, z: 0 }, expression: 'angry' as const, view: 'front' as const }], props: [{ name: 'chat_frozen', type: 'environment' as const }], location: 'desk', camera: { move: 'static' as const, intensity: 0, parallax: 0, durationFrames: 66, startFrame: 990, composition: 'CU' as const, side: 'right' as const }, expr: [{ characterId: 'magee', expression: 'angry' as const, intensity: 1, startFrame: 990, endFrame: 1056 }] },
  
  // Beat 8: Mirror - Hot pan analogy (LEVEL 1)
  { chars: [{ id: 'goldman' as const, position: { x: 0, y: 0, z: 0 }, expression: 'smug' as const, view: 'side' as const }], props: [{ name: 'hot_pan', type: 'held' as const }], location: 'desk', camera: { move: 'push_in' as const, intensity: 0.4, parallax: 0.5, durationFrames: 66, startFrame: 1056, composition: 'CU' as const, side: 'left' as const }, expr: [{ characterId: 'goldman', expression: 'smug' as const, intensity: 1, startFrame: 1056, endFrame: 1122 }] },
  { chars: [{ id: 'goldman' as const, position: { x: 0, y: 0, z: 0 }, expression: 'proud' as const, view: 'front' as const }], props: [], location: 'desk', camera: { move: 'dolly' as const, intensity: 0.3, parallax: 0.4, durationFrames: 66, startFrame: 1122, composition: 'MS' as const, side: 'center' as const }, expr: [{ characterId: 'goldman', expression: 'proud' as const, intensity: 1, startFrame: 1122, endFrame: 1188 }] },
  
  // Beat 9: Climax - Your trade (LEVEL 2)
  { chars: [{ id: 'magee' as const, position: { x: 0.6, y: 0, z: 0 }, expression: 'angry' as const, view: 'front' as const }], props: [{ name: 'phone', type: 'held' as const }, { name: 'beg_tweet', type: 'environment' as const }], location: 'desk', camera: { move: 'pan_right' as const, intensity: 0.3, parallax: 0.4, durationFrames: 66, startFrame: 1188, composition: 'WS' as const, side: 'right' as const }, expr: [{ characterId: 'magee', expression: 'angry' as const, intensity: 1, startFrame: 1188, endFrame: 1254 }] },
  { chars: [{ id: 'goldman' as const, position: { x: 0, y: 0, z: 0 }, expression: 'smug' as const, view: 'side' as const }], props: [{ name: 'phone', type: 'held' as const }, { name: 'trade_confirm', type: 'environment' as const }], location: 'desk', camera: { move: 'push_in' as const, intensity: 0.5, parallax: 0.6, durationFrames: 66, startFrame: 1254, composition: 'CU' as const, side: 'left' as const }, expr: [{ characterId: 'goldman', expression: 'smug' as const, intensity: 1, startFrame: 1254, endFrame: 1320 }] },
  
  // Beat 10: Payoff - Dave deletes tweet (LEVEL 3)
  { chars: [{ id: 'goldman' as const, position: { x: 0, y: 0, z: 0 }, expression: 'proud' as const, view: 'front' as const }], props: [{ name: 'pnl_screen', type: 'environment' as const }], location: 'desk', camera: { move: 'crane' as const, intensity: 0.3, parallax: 0.4, durationFrames: 66, startFrame: 1320, composition: 'MS' as const, side: 'center' as const }, expr: [{ characterId: 'goldman', expression: 'proud' as const, intensity: 1, startFrame: 1320, endFrame: 1386 }] },
  { chars: [{ id: 'magee' as const, position: { x: 0.6, y: 0, z: 0 }, expression: 'sad' as const, view: 'front' as const }], props: [{ name: 'deleted_tweet', type: 'environment' as const }], location: 'desk', camera: { move: 'static' as const, intensity: 0, parallax: 0, durationFrames: 66, startFrame: 1386, composition: 'CU' as const, side: 'right' as const }, expr: [{ characterId: 'magee', expression: 'sad' as const, intensity: 1, startFrame: 1386, endFrame: 1452 }] },
  
  // Extended payoff - hold on final frame
  { chars: [{ id: 'goldman' as const, position: { x: 0, y: 0, z: 0 }, expression: 'proud' as const, view: 'front' as const }], props: [], location: 'desk', camera: { move: 'static' as const, intensity: 0, parallax: 0, durationFrames: 288, startFrame: 1452, composition: 'MS' as const, side: 'center' as const }, expr: [{ characterId: 'goldman', expression: 'proud' as const, intensity: 1, startFrame: 1452, endFrame: 1740 }] },
];

const characters = beatStructure.map(b => b.chars);
const props = beatStructure.map(b => b.props);
const locations = beatStructure.map(b => b.location);
const cameraSpecs = beatStructure.map(b => b.camera);
const expressions = beatStructure.map(b => b.expr);

async function main() {
  const beats = createBeatsFromScript(
    silentTraderScript,
    wordTimings,
    characters,
    props,
    locations,
    cameraSpecs,
    expressions
  );

  console.log('[Vector MG] Generated beats:', beats.length);
  console.log('[Vector MG] Total frames:', beats[beats.length - 1]?.endFrame);
  console.log('[Vector MG] Total seconds:', (beats[beats.length - 1]?.endFrame || 0) / 30);

  const wordPerfect = VectorMGPipeline.generateWordPerfectCaptions(beats, 30);
  const persistentLabels = VectorMGPipeline.generatePersistentLabels(beats);
  const sfxCues = VectorMGPipeline.generateSfxCues(beats);

  console.log('[Vector MG] Word-perfect captions:', wordPerfect.length);
  console.log('[Vector MG] Persistent labels:', persistentLabels.length);
  console.log('[Vector MG] SFX cues:', sfxCues.length);
  console.log('[Vector MG] SFX details:', sfxCues.map(c => `${c.frame}: ${c.file} (${c.type})`));

  const viralAudit = {
    wpm: Math.round((wordTimings.length / ((beats[beats.length - 1]?.endFrame || 1) / 30)) * 60),
    avgCaptionSync: wordPerfect.reduce((sum, c) => sum + (c.endFrame - c.startFrame) / 30, 0) / wordPerfect.length,
    maxCompositionDuration: Math.max(...beats.map(b => b.camera.durationFrames / 30)),
    labelDensity: persistentLabels.length / ((beats[beats.length - 1]?.endFrame || 1) / 30) * 60,
    sfxSyncRate: sfxCues.filter(c => c.type === 'prop').length / props.flat().length,
    cameraMoveRate: beats.filter(b => b.camera.move !== 'static').length / beats.length,
  };

  console.log('\n=== VIRAL PARAMETERS AUDIT ===');
  console.log('WPM:', viralAudit.wpm, '(target: 200+)');
  console.log('Avg caption sync (s):', viralAudit.avgCaptionSync.toFixed(2), '(target: 0.3-0.7)');
  console.log('Max composition duration (s):', viralAudit.maxCompositionDuration.toFixed(1), '(target: ≤2.2)');
  console.log('Labels per minute:', viralAudit.labelDensity.toFixed(1), '(target: 60-300)');
  console.log('SFX sync rate:', (viralAudit.sfxSyncRate * 100).toFixed(0) + '%', '(target: 100%)');
  console.log('Camera move rate:', (viralAudit.cameraMoveRate * 100).toFixed(0) + '%', '(target: >80%)');

  return { beats, viralAudit };
}

main().catch(console.error);