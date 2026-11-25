// Pocket Rules: the shot list is built AUTOMATICALLY from script.json + the narration timing (core/director.js).
// Nothing in this file changes per video. To steer a line, add "vis": "brain,tag" to it in script.json.
import { direct } from './core/director.js';
export function buildShots(script) { return direct(script); }
