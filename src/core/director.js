// Auto-director for Pocket Rules. Reads ANY script.json (+ the narration timing) and builds the whole shot list:
// which props, which layout, which colours, which sound cues. Nothing is hand-placed per video.
// Optional per-line override in script.json:  "vis": "clock"  (single prop id)   ·   "pose": "left" | "right"
import { ctx, W, H, clamp, lerp, seg, eo, eio, eob, rnd } from './lib.js';
import { L, Le, T, lineWords } from './timing.js';
import * as K from './kit.js';
const P = K.P;

const NUMW = { one: 1, two: 2, three: 3, four: 4, five: 5, six: 6, seven: 7, eight: 8, nine: 9, ten: 10, eleven: 11, twelve: 12, fifteen: 15, twenty: 20, thirty: 30, forty: 40, fifty: 50, sixty: 60, seventy: 70, eighty: 80, ninety: 90 };
const LEX = [
  { id: 'brain', p: 8, re: /^(brain|mind|psycholog|think|thought|bias|habit|instinct|decid|decision|mental|rational|logic|memory|subconscious)/ },
  { id: 'timer', p: 9, re: /^(countdown|timer|deadline|ticking|expir|limited|flash|hurry|ends?$|ending)/ },
  { id: 'alert', p: 8, re: /^(fear|panic|danger|risk|warning|rush|urgent|scarc|trap|scam|lose|loss|losing|missing|anxiety|pressure|stress|regret|trick|manipulat|pressur|break|breaks|freeze|stuck|broke)/ },
  { id: 'cart', p: 7, re: /^(cart|checkout|shop|store|buy|bought|purchas|order|impulse|retail|mall|chase|chasing|extra)/ },
  { id: 'wallet', p: 7, re: /^(wallet|spend|spent|money|cash|save|saving|saved|budget|afford|bank|income|salary|pocket|broke|rich|wealth|paycheck|need)/ },
  { id: 'phone', p: 7, re: /^(phone|app$|apps|notification|scroll|online|banner|email|social|ads?$|website|screen|swipe|subscription|stream)/ },
  { id: 'tag', p: 6, re: /^(price|cost|sale|discount|deal|offer|cheap|expensive|pay|paid|bargain|anchor|coupon|premium|fee|charge|dollar|exact|specific|amount)/ },
  { id: 'box', p: 6, re: /^(product|item|thing|package|gadget|brand|stuff|goods|purchase$|more$|vague|wish)/ },
  { id: 'clock', p: 6, re: /^(minute|second|hour|wait|later|patience|pause|delay|overnight|sleep|time|stay|staying|quit|spot|same)/ },
  { id: 'heart', p: 5, re: /^(desire|want|love|craving|crave|emotion|feel|excit|joy|fomo|happy|happiness|envy|jealous)/ },
  { id: 'calendar', p: 5, re: /^(day|week|month|year|daily|monthly|weekly|tomorrow|yesterday|decade|season|date)/ },
  { id: 'coin', p: 5, re: /^(coin|cent|penny|pennies|dollar|buck|invest|profit|loan|return|enough|target|everything|change)/ },
  { id: 'meter', p: 4, re: /^(value|valuable|worth|rate|more$|less$|higher|lower|increase|rise|score|percent|bigger|smaller|boost|grow|growth|measure|plan|action|target)/ },
  { id: 'bill', p: 4, re: /^(bill$|bills|note$|notes|payment|salary)/ },
  // ── extended props ──
  { id: 'receipt', p: 6, re: /^(receipt|invoice|statement|track|record|total|subscript|monthly|annual|tracked|write|wrote|written|purpose|definiteness|fix)/ },
  { id: 'piggy', p: 7, re: /^(piggy|retire|retirement|nest|accumulate|hoard|stash|abundance|endgame)/ },
  { id: 'card', p: 9, re: /^(card|credit|debit|swipe|plastic|bnpl|debt|owe|borrow|minimum|instalment|installment|overdraft|interest)/ },
  // batch 8 — bakery & dynamic story props
  { id: 'cookie', p: 10, re: /^(cookie|cookies|biscuit|treat|sample)/ },
  { id: 'bakery', p: 10, re: /^(bakery|pastry|croissant|muffin)/ },
  { id: 'bakery_haul', p: 10, re: /^(coffee|cake|bread|latte|cupcake)/ },
  // batch 9 — Script Pack 1 story props
  { id: 'ticket', p: 10, re: /^(ticket|show|non-?refundable)/ },
  { id: 'theater_seat', p: 10, re: /^(theater|cinema|seat|auditorium)/ },
  { id: 'jacket', p: 9, re: /^(jacket|coat|apparel)/ },
  { id: 'two_envelopes', p: 10, re: /^(envelopes?)/ },
  { id: 'hole_pocket', p: 10, re: /^(hole)/ },
  { id: 'card_reader', p: 10, re: /^(tap|taps|tapped|reader|terminal|contactless)/ },
  { id: 'two_bills', p: 9, re: /^(identical|boxes)/ },
  { id: 'chipped_mug', p: 10, re: /^(mug|chipped|ceramic)/ },
  { id: 'sneakers', p: 10, re: /^(sneaker|sneakers|shoe|shoes)/ },
  { id: 'savings_jar', p: 9, re: /^(jar)/ },
  { id: 'balance', p: 6, re: /^(balance|weigh|compar|equal|fair|versus|tradeoff|choice|pick|option)/ },
  { id: 'hourglass', p: 6, re: /^(hourglass|draining|dwindl|slipping|running|sand|slipping)/ },
  { id: 'fire', p: 7, re: /^(fire|burn|burning|destroy|crash|collapse|blow|blown|melt|explod|scorched)/ },
  { id: 'house', p: 7, re: /^(house|home|mortgag|property|rent(ing)?|landlord|own(ing)?|apartment|flat|realt)/ },
  { id: 'handshake', p: 6, re: /^(handshake|reciproc|courtesy|goodwill|gesture|deal|agreement|favor|favour)/ },
  { id: 'lock', p: 6, re: /^(lock|vault|guard|protect|secur|hidden|secret|private|safety|safe)/ },
  // batch 2 — concept props
  { id: 'bulb', p: 8, re: /^(idea|insight|realiz|eureka|discover|understand|click|spark|solution|answer|think|concept|strategy|reveals?|found|knew|knows?|clarity|aha)/ },
  { id: 'target', p: 9, re: /^(target|goal|specific|exact|aim|focus|bullseye|hit|reach|achieve|definite|definiteness|purpose|precise|number|amount)/ },
  { id: 'notepad', p: 8, re: /^(write|written|wrote|note|notes?|list|record|commit|commitment|plan|paper|jot|down|track|deadline|fix)/ },
  { id: 'question', p: 7, re: /^(question|ask|wonder|unsure|vague|unclear|more$|what|freeze|froze|blank|nothing|hesitat|stuck|confused|dont|dont know)/ },
  { id: 'chart', p: 6, re: /^(chart|graph|rise|fall|up$|down$|increase|decrease|trend|performance|return|grow|growth|loss|gain|track)/ },
  { id: 'trap', p: 8, re: /^(trap|caught|snap|bait|hook|lure|scheme|trick|manipulat|psychological|psych|exploit|prey|prey|abuse)/ },
  { id: 'key', p: 6, re: /^(key|unlock|access|open|solve|master|essential|core|secret|hidden|crucial|critical)/ },
  { id: 'anchor', p: 6, re: /^(anchor|anchored|bias|reference|benchmark|compare|baseline|first|initial|prime|primed|original|start)/ },
  // batch 3 — story props
  { id: 'compass', p: 8, re: /^(compass|direction|scatter|scatters|drift|drifting|wandering|lost|focus|aimless)/ },
  { id: 'eye', p: 8, re: /^(eye|unseen|blind|overlook|missed|spot|spots|invisible|watch|see|saw)/ },
  // batch 4 — visual storytelling props
  { id: 'axe', p: 9, re: /^(axe|chop|chops|chopping|lumberjack|wood|swing|swings|manual|labor)/ },
  { id: 'chain', p: 8, re: /^(chain|chained|tied|trapped|stuck|slave|shackle|locked)/ },
  { id: 'bed', p: 8, re: /^(bed|sick|ill|rest|resting|sleep|sleeps|sleeping|nap|fever)/ },
  { id: 'wall', p: 8, re: /^(wall|ceiling|limit|cap|capped|barrier|blocked|brick)/ },
  { id: 'laptop', p: 9, re: /^(laptop|app|software|code|coder|program|computer|tool|website)/ },
  { id: 'moon_coins', p: 9, re: /^(overnight|sleep|sleeps|sleeping|night|asleep)/ },
  // batch 5 — $5,000/hr speaker story
  { id: 'trash_can', p: 9, re: /^(trash|trashing|trashed|garbage|bin|throw|throws|threw|dump)/ },
  { id: 'speaker', p: 9, re: /^(speaker|audio|broken|gadget|device|appliance)/ },
  // batch 6 — Black Friday story
  { id: 'bags', p: 9, re: /^(bag|bags|shopping|haul|pile|piling|carry|carrying|load|loaded)/ },
  { id: 'slash_tag', p: 10, re: /^(crossed|slash|markdown|marked|off$)/ },
  // batch 7 — Jam Choice Overload story props
  { id: 'store_24', p: 10, re: /^(flavors|store)/ },
  { id: 'tasting_table', p: 10, re: /^(tasting|wooden|crowd)/ },
  { id: 'jars_24', p: 10, re: /^(twenty|fancy|jars)/ },
  { id: 'maze_brain', p: 10, re: /^(overload|generous)/ },
  { id: 'spoon_doubt', p: 10, re: /^(spoons|doubt)/ },
  { id: 'frozen_hands', p: 10, re: /^(paralysis|locks)/ },
  { id: 'exit_three', p: 10, re: /^(percent|empty|handed)/ },
  { id: 'jars_6', p: 10, re: /^(six|instead)/ },
  { id: 'sales_10x', p: 10, re: /^(simpler|times|higher)/ },
  { id: 'focus_prism', p: 10, re: /^(endless|focus)/ },
];
const NEG_STAMP = { myth: 'MYTH', wrong: 'WRONG', false: 'FALSE', nope: 'NOPE', stop: 'STOP', scam: 'SCAM' };
const NEG_X = /^(not|no|never|isn't|didn't|won't|don't|doesn't|can't|wasn't|aren't|nobody|without|nor)$/;
const TWIST = /^(but|however|yet|except|unless|instead|otherwise)$/;
const DANGER = /^(fear|panic|danger|risk|warning|rush|urgent|scarc|trap|scam|lose|loss|losing|missing|anxiety|pressure|stress|regret|trick|expir|myth|wrong|false)/;
const norm = (w) => String(w).toLowerCase().replace(/[^a-z0-9'%$]+/g, '');

function analyze(ln, i, N, script, prev) {
  const ws = lineWords(i).map((w) => ({ w: w.w, n: norm(w.w), s: w.s, e: w.e }));
  const text = ln.text || '', t0 = L(i);
  const tOf = (re) => { const h = ws.find((w) => re.test(w.n)); return h ? h.s : null; };
  const out = { i, text, pose: ln.pose || 'hip', ws, character: ln.character || 'bill', tell: !!ln.tell, emotion: ln.emotion || 'neutral', beatId: ln.id || '', line: ln, kind: 'focus', concepts: [], amount: null, time: null, neg: null, twist: false, danger: false };

  const seen = new Set(), hits = [];
  for (const w of ws) for (const c of LEX) if (!seen.has(c.id) && c.re.test(w.n)) { seen.add(c.id); hits.push({ id: c.id, p: c.p, t: w.s, word: w.w.replace(/[^A-Za-z0-9$%']/g, '') }); }

  const amounts = [...text.matchAll(/\$\s?\d[\d,.]*/g)].map((m) => m[0].replace(/\s/g, ''));
  const money = amounts.length ? [amounts[0]] : text.match(/\b(\d[\d,.]*)\s?(dollars|rupees|bucks|usd|inr)\b/i);
  let spoken = null;
  {
    const dec = text.match(/\b(\d+|one|two|three|four|five|six|seven|eight|nine|ten|eleven|twelve|fourteen|fifteen|nineteen|twenty|thirty|forty|fifty|sixty|seventy|eighty|ninety)[\s-]+(ninety[- ]nine|ninety[- ]five|forty[- ]nine|twenty[- ]five|fifty)\b/i);
    if (dec) {
      const f = (x) => (/^\d+$/.test(x) ? +x : NUMW[x.toLowerCase()]);
      const dMap = { 'ninety-nine': '99', 'ninety nine': '99', 'ninety-five': '95', 'ninety five': '95', 'forty-nine': '49', 'forty nine': '49', 'twenty-five': '25', 'twenty five': '25', 'fifty': '50' };
      const whole = f(dec[1]);
      const cents = dMap[dec[2].toLowerCase()];
      if (whole !== undefined && cents) spoken = `$${whole}.${cents}`;
    }
    const m = !spoken && text.match(/\b(\d+|one|two|three|four|five|six|seven|eight|nine|ten|eleven|twelve|fifteen|twenty|thirty|forty|fifty|sixty|seventy|eighty|ninety)(?:\s+(hundred|thousand))?(?:\s+(?:and\s+)?(\d+|one|two|three|four|five|six|seven|eight|nine|ten|twenty|thirty|forty|fifty))?[\s-]+(?:dollars?|bucks)\b/i);
    if (m) {
      const f = (x) => (/^\d+$/.test(x) ? +x : NUMW[x.toLowerCase()]);
      let n = f(m[1]);
      if (m[2]) n *= m[2].toLowerCase() === 'hundred' ? 100 : 1000;
      if (m[3]) n += f(m[3]);
      spoken = '$' + n.toLocaleString('en-US');
    }
  }
  out.amounts = amounts.length ? amounts : (spoken ? [spoken] : []);
  const pct = text.match(/(\d+)\s?%/) || text.match(/\b(\d+)\s?percent\b/i);
  if (!money && spoken) {
    out.amount = spoken;
    if (!seen.has('tag')) { seen.add('tag'); hits.push({ id: 'tag', p: 9, t: tOf(/^dollar|^buck/) ?? t0 + 0.3, word: spoken }); }
    else { hits.find((x) => x.id === 'tag').p = 9; }
  } else if (money) {
    out.amount = money[0].startsWith('$') ? money[0].replace(/\s/g, '') : '$' + money[1];
    if (!seen.has('tag')) { seen.add('tag'); hits.push({ id: 'tag', p: 9, t: tOf(/^\$?\d/) ?? t0 + 0.3, word: out.amount }); }
    else { const h = hits.find((x) => x.id === 'tag'); h.p = 9; }
  } else if (pct) {
    out.amount = /\b(off|discount|sale|markdown|save)\b/i.test(text) ? `${pct[1]}% OFF` : `${pct[1]}%`;
    if (!seen.has('tag')) { seen.add('tag'); hits.push({ id: 'tag', p: 8, t: tOf(/^\d/) ?? t0 + 0.3, word: out.amount }); }
  }

  const tms = [...text.matchAll(/\b(\d+|one|two|three|four|five|six|seven|eight|nine|ten|twelve|fifteen|twenty|thirty|sixty)[\s-]+(hour|minute|second|day|week|month|year)s?\b/gi)];
  const tm = (/countdown|timer|deadline|expire|left/i.test(text) && tms.find((m) => /hour|minute/i.test(m[2]))) || tms[0] || null;
  if (tm) {
    const n = /^\d/.test(tm[1]) ? +tm[1] : NUMW[tm[1].toLowerCase()], unit = tm[2].toLowerCase();
    out.time = { n, unit };
    const id = unit === 'day' || unit === 'week' || unit === 'month' || unit === 'year' ? 'calendar' : (unit === 'hour' || unit === 'second') && /countdown|timer|left|ends?|expire|deadline/i.test(text) ? 'timer' : 'clock';
    const old = hits.find((x) => x.id === id);
    if (old) old.p = Math.max(old.p, 9);
    else { hits.push({ id, p: 9, t: tOf(new RegExp('^' + tm[2].toLowerCase())) ?? t0 + 0.3, word: tm[0] }); seen.add(id); }
  }

  hits.sort((a, b) => b.p - a.p || a.t - b.t);
  out.concepts = hits.slice(0, 2);

  // ── SINGLE PROP per line from "vis" override (the new default) ──
  if (ln.vis) {
    const ids = Array.isArray(ln.vis) ? ln.vis : String(ln.vis).split(',');
    out.concepts = ids.slice(0, 1).map((s, k) => ({ id: s.trim(), p: 9, t: t0 + 0.25, word: '' }));
  }
  if (!out.concepts.length) {
    out.weak = true;
    out.concepts = prev ? prev.concepts.slice(0, 1).map((c) => ({ ...c, t: t0 + 0.3, word: '' })) : [{ id: 'clock', p: 1, t: t0 + 0.3, word: '' }];
  }

  for (let k = 0; k < ws.length; k++) {
    const w = ws[k];
    if (NEG_STAMP[w.n]) { out.neg = { kind: 'stamp', label: NEG_STAMP[w.n], t: w.s }; break; }
    if (w.n === 'no' && ws[k + 1] && /^[a-z]{3,10}$/.test(ws[k + 1].n)) { out.neg = { kind: 'stamp', label: 'NO ' + ws[k + 1].n.toUpperCase(), t: ws[k + 1].s }; break; }
    if (NEG_X.test(w.n)) { out.neg = { kind: 'x', t: w.s }; break; }
  }
  if (out.neg && out.neg.kind === 'x') {
    const target = out.concepts.find((c) => c.t >= out.neg.t - 0.05) || out.concepts[0];
    out.concepts = [target, ...out.concepts.filter((c) => c !== target)];
  }
  out.contrast = ws.length > 0 && (TWIST.test(ws[0].n) || /^(but|however)\b/i.test(text));
  const hasDanger = ws.some((w) => DANGER.test(w.n));
  const headFakeBeat = (script.story && Number.isInteger(script.story.head_fake_beat))
    ? script.story.head_fake_beat
    : Math.max(Math.floor(N * 0.5), N - 3);
  out.twist = out.contrast && (hasDanger || i === headFakeBeat);
  out.danger = hasDanger || out.twist || !!(out.neg && out.neg.kind === 'stamp');

  const last = i === N - 1, cta = /subscribe|follow|channel|comment|share|next (money )?rule|see you/i.test(text);
  if (i === 0) out.kind = 'hook';
  else if (last && (cta || /pocket rules/i.test(text))) out.kind = 'outro';
  else if (out.twist) out.kind = 'twist';
  else if (out.neg && !last && out.concepts[0]?.id !== 'slash_tag') out.kind = 'slam';
  else if (out.amount || out.time) out.kind = 'number';
  else out.kind = i % 2 === 0 ? 'center' : 'focus';
  return out;
}

const SIZE = {
  timer: 0.82, clock: 1.15, tag: 1.0, cart: 0.9, wallet: 0.95, phone: 0.92,
  alert: 1.2, calendar: 1.05, brain: 1.0, heart: 0.85, box: 1.1,
  coin: 1.25, bill: 1.15, meter: 1.05,
  receipt: 0.88, piggy: 0.95, card: 0.92, balance: 0.78, hourglass: 0.90,
  fire: 1.05, house: 0.80, handshake: 0.85, lock: 1.0,
  // batch 2
  bulb: 1.1, target: 1.0, notepad: 1.05, question: 1.0,
  trap: 0.95, key: 1.0, anchor: 0.90, chart: 0.85,
  // batch 3
  compass: 1.05, eye: 1.05,
  // batch 4
  axe: 1.05, chain: 1.05, bed: 1.0, wall: 1.0, laptop: 1.0, moon_coins: 1.05,
  // batch 5
  trash_can: 1.05, speaker: 1.0,
  // batch 6
  bags: 1.0, slash_tag: 1.0,
  // batch 7
  store_24: 1.0, tasting_table: 1.0, jars_24: 1.0, maze_brain: 1.0, spoon_doubt: 1.0,
  frozen_hands: 1.0, exit_three: 1.0, jars_6: 1.0, sales_10x: 1.0, focus_prism: 1.0,
  // batch 8
  cookie: 1.05, bakery: 1.0, bakery_haul: 0.95,
  // batch 9
  ticket: 1.0, theater_seat: 0.95, jacket: 1.0, two_envelopes: 1.0, hole_pocket: 1.0,
  card_reader: 0.98, two_bills: 1.0, chipped_mug: 1.0, sneakers: 1.0, savings_jar: 0.95,
};
const THEMES = [{ fill: P.teal, dots: P.green }, { fill: P.kraft, dots: P.kraftDark }, { fill: P.tealLight, dots: P.teal }, { fill: P.green, dots: P.greenDeep }];
const SHAPES = ['disc', 'arch', 'disc', 'slab', 'arch', 'disc'];
const sz = (id, m = 1) => (SIZE[id] ?? 1) * m;

function labelFor(id, p, lt) {
  if (p.line && p.line.vis_label && id !== 'timer') return String(p.line.vis_label);
  if (id === 'cookie') return /free/i.test(p.text) ? 'FREE' : '';
  if (id === 'ticket') return p.amount || '$200';
  if (id === 'card_reader') return p.amount ? `TAP ${p.amount}` : 'TAP';
  if (id === 'chipped_mug') return p.amount || '$12';
  if (id === 'sneakers') return p.amount || '$90';
  if (id === 'slash_tag') {
    if (p.amounts && p.amounts.length >= 2) return `${p.amounts[0]}|${p.amounts[1]}`;
    if (p.amount) return `${p.amount}|COST`;
    if (p.scriptAmounts && p.scriptAmounts.length >= 2) return `${p.scriptAmounts[0]}|${p.scriptAmounts[1]}`;
    if (p.scriptAmounts && p.scriptAmounts.length === 1) return `${p.scriptAmounts[0]}|COST`;
    return 'BEFORE|COST';
  }
  if (id === 'notepad') return /goal|target|plan/i.test(p.text) ? 'GOAL' : 'NOTES';
  if (id === 'tag') return p.amount || (p.scriptAmounts && p.scriptAmounts[0]) || '';
  if (id === 'timer') {
    const tm = p.time, base = tm ? (tm.unit === 'hour' ? tm.n * 3600 : tm.unit === 'minute' ? tm.n * 60 : tm.unit === 'second' ? tm.n : 3599) : 3599;
    return K.fmtTime(base - 1 - Math.floor(Math.max(0, lt) * 3));
  }
  if (id === 'phone') return /free|trial/i.test(p.text) ? 'FREE' : (/sale|deal|off/i.test(p.text) ? 'ALERT' : (p.amount || 'ALERT'));
  if (id === 'box') return '?';
  if (id === 'card') return p.amount || 'DEBT';
  if (id === 'receipt') return p.amount || '';
  if (id === 'lock') return /secur|safe|protect/i.test(p.text) ? 'SAFE' : '';
  if (id === 'calendar') return calLab(p);
  return '';
}
const calNum = (p) => {
  if (p.time && ['day', 'week', 'month', 'year'].includes(p.time.unit)) return String(p.time.n);
  if (/\b(next|every|this)\s+month\b/i.test(p.text || '')) return '1';
  if (/\b(next|every|this)\s+week\b/i.test(p.text || '')) return '1';
  if (/\b(tomorrow|today|tonight|every\s+day)\b/i.test(p.text || '')) return '1';
  return '10';
};
const calLab = (p) => {
  if (p.time && ['day', 'week', 'month', 'year'].includes(p.time.unit)) return p.time.unit.toUpperCase() + (p.time.n === 1 ? '' : 'S');
  if (/\b(next|every|this)\s+month\b/i.test(p.text || '')) return 'MONTH';
  if (/\b(next|every|this)\s+week\b/i.test(p.text || '')) return 'WEEK';
  if (/\b(tomorrow|today|tonight|every\s+day)\b/i.test(p.text || '')) return 'DAY';
  return 'YEARS';
};

export function direct(script) {
  if (script && (script.director_version === 2 || (Array.isArray(script.sub_shots) && script.sub_shots.length))) {
    throw new Error('director_version 2 (Harvey-Bill) is disabled on main. Use legacy director_version 1 or switch to branch harvey-experiment.');
  }
  const S = [], CUES = [], N = script.lines.length;
  const V = script.variation || {};
  const layoutSet = V.layout_set ?? 0;
  const zoomStyle = V.zoom_style ?? 0;
  const propZone = V.prop_zone || 'opposite';
  const pacing = V.pacing || 'medium';
  const noise = V.noise || {};
  const cueDelta = noise.cue_timing_delta || 0;
  const propPx = noise.prop_offset_px || 0;
  const cue = (t, type, o = {}) => CUES.push({ t: +Math.max(0, t * (1 + cueDelta)).toFixed(3), type, ...o });
  const seed = (script.title || '').length + layoutSet * 7;
  const plan = [];
  script.lines.forEach((ln, i) => {
    const a = analyze(ln, i, N, script, plan[i - 1]);
    if (a.kind === 'slam' && plan[i - 1] && plan[i - 1].kind === 'slam') a.kind = 'focus';
    plan.push(a);
  });
  const allAmounts = [];
  for (const p of plan) for (const am of (p.amounts || [])) if (!allAmounts.includes(am)) allAmounts.push(am);
  for (const p of plan) p.scriptAmounts = allAmounts;
  const cutT = (i) => (i === 0 ? 0 : L(i) - 0.08);
  let shotNo = 0;

  plan.forEach((p, i) => {
    const st = cutT(i), en = i < N - 1 ? cutT(i + 1) : T.dur, len = en - st;
    shotNo++;
    S.push(makeShot(p, i, 0, 1, st, seed + shotNo, S[S.length - 1] || null));

    const first = st;
    const prim = p.concepts[0];
    const sidePan = (i % 2 === 0) ? 0.22 : -0.22;
    const samePrevProp = i > 0 && plan[i - 1]?.concepts?.[0]?.id === prim.id;
    // ── varied transition SFX (skip jarring cut whoosh when continuing same prop smoothly) ──
    const transSfx = ['inhale', 'whoosh', 'zip', 'slide', 'whoosh', 'inhale', 'zip', 'slide'];
    const transFx = p.kind === 'hook' ? 'inhale' : p.kind === 'twist' ? 'zip' : p.kind === 'outro' ? 'slide' : transSfx[i % transSfx.length];
    if (!samePrevProp || p.kind === 'twist') {
      cue(first, transFx, { gain: p.kind === 'twist' ? 0.35 : 0.14 });
    }

    // ── varied prop SFX: each prop type maps to a unique sound ──
    const propFx = (id) => {
      if (id === 'fire') return 'sizzle';
      if (id === 'coin' || id === 'bill' || id === 'piggy') return 'plop';
      if (id === 'wallet') return 'gulp';
      if (id === 'heart' || id === 'brain') return p.danger ? 'heartbeat' : 'boing';
      if (id === 'timer' || id === 'clock' || id === 'hourglass' || id === 'calendar') return 'tock';
      if (id === 'meter' || id === 'balance') return 'sparkle';
      if (id === 'alert') return 'alarm';
      if (id === 'receipt') return 'slide';
      if (id === 'tag') return 'thud';
      if (id === 'lock') return 'tock';
      if (id === 'box') return 'boing';
      if (id === 'cart') return 'pop';
      if (id === 'phone') return 'bubbles';
      if (id === 'handshake') return 'plop';
      if (id === 'house') return 'slam';
      if (id === 'card') return 'zip';
      // batch 2
      if (id === 'bulb') return 'sparkle';
      if (id === 'target') return 'thud';
      if (id === 'notepad') return 'slide';
      if (id === 'question') return 'boing';
      if (id === 'trap') return 'slam';
      if (id === 'key') return 'tock';
      if (id === 'anchor') return 'thud';
      if (id === 'chart') return 'sparkle';
      // batch 3
      if (id === 'compass') return 'tock';
      if (id === 'eye') return 'sparkle';
      // batch 4
      if (id === 'axe') return 'slam';
      if (id === 'chain') return 'thud';
      if (id === 'bed') return 'gulp';
      if (id === 'wall') return 'slam';
      if (id === 'laptop') return 'pop';
      if (id === 'moon_coins') return 'sparkle';
      // batch 5
      if (id === 'trash_can') return 'slam';
      if (id === 'speaker') return 'boing';
      // batch 6
      if (id === 'bags') return 'plop';
      if (id === 'slash_tag') return 'thud';
      // batch 7 — distinct SFX per story beat
      if (id === 'store_24') return 'thud';
      if (id === 'tasting_table') return 'slide';
      if (id === 'jars_24') return 'bubbles';
      if (id === 'maze_brain') return 'heartbeat';
      if (id === 'spoon_doubt') return 'boing';
      if (id === 'frozen_hands') return 'tock';
      if (id === 'exit_three') return 'alarm';
      if (id === 'jars_6') return 'pop';
      if (id === 'sales_10x') return 'sparkle';
      if (id === 'focus_prism') return 'zip';
      if (id === 'cookie') return 'plop';
      if (id === 'bakery') return 'slide';
      if (id === 'bakery_haul') return 'pop';
      if (id === 'ticket' || id === 'two_envelopes' || id === 'two_bills') return 'slide';
      if (id === 'card_reader') return 'zip';
      if (id === 'hole_pocket' || id === 'chipped_mug') return 'thud';
      if (id === 'sneakers' || id === 'jacket' || id === 'theater_seat') return 'pop';
      if (id === 'savings_jar') return 'plop';
      return 'pop';
    };
    const isTell = !!p.line?.tell && p.kind !== 'outro' && !['resolution', 'punchline_loop', 'payoff', 'loop'].includes(p.line?.id || '');
    if (isTell) cue(first + 0.14, 'tock', { gain: 0.34, pan: sidePan });
    if (p.kind === 'outro') {
      cue(first + 0.4, 'slide', { dur: 0.5, gain: 0.7 });
      cue(first + 1.1, 'sparkle', { dur: 0.7, gain: 0.5 });
    } else {
      let fx1 = propFx(prim.id);
      if (samePrevProp && fx1 === 'bubbles') fx1 = 'tock';
      if (fx1 === direct._lastPropFx) {
        const alt = ['pop', 'slide', 'tock', 'boing', 'sparkle', 'thud'];
        fx1 = alt[(i + 1) % alt.length];
      }
      direct._lastPropFx = fx1;
      cue(Math.max(first + 0.32, prim.t), fx1, { gain: fx1 === 'heartbeat' ? 0.50 : 0.40, pan: sidePan, ...(fx1 === 'sizzle' || fx1 === 'sparkle' || fx1 === 'slide' ? { dur: 0.55 } : {}), ...(fx1 === 'alarm' ? { dur: 0.35 } : {}) });
      if (p.neg) cue(p.neg.t, p.neg.kind === 'stamp' ? 'slam' : 'thud', { gain: 0.55 });
      if (p.twist) cue(first + 0.25, 'alarm', { dur: 0.45, gain: 0.35 });
      if (p.amount) cue((p.concepts.find((c) => c.id === 'tag') || prim).t + 0.12, 'thud', { gain: 0.40 });
    }
  });
  return { shots: S, cues: CUES };

  function makeShot(p, i, j, parts, st, k, prevBuiltSh = null) {
    // Fix A (Continuity): one steady episode palette (red only on danger/twist) & one continuous stage layout
    const baseTheme = THEMES[seed % THEMES.length];
    const theme = (p.danger || p.kind === 'twist') ? { fill: P.red, dots: P.redDark } : baseTheme;
    const shape = 'disc';
    const side = 'L';
    const flip = false;
    const hx = 300;
    const zx = 760 + propPx;
    const zy = 700 + propPx;
    const pri = p.concepts[0];
    const tp = Math.max(0.2, pri.t - st);
    const tpop = Math.min(tp, pacing === 'fast' ? 0.25 : pacing === 'slow-then-fast' && i < 4 ? 0.52 : 0.4);
    const tn = p.neg ? Math.max(0.25, p.neg.t - st) : 0.8;
    const zBase = zoomStyle === 1 ? 0.09 : zoomStyle === 2 ? 0.04 : 0.06;
    const panDir = side === 'L' ? 1 : -1;
    const camMove = p.kind === 'hook' ? 'hook' : i === 1 ? 'pull_out' : (i === 3 || i === 8) ? 'push_in' : 'drift';
    const setting = (script._gate_meta && script._gate_meta.setting) || 'office';
    const pivotBeat = Math.floor(N * 0.5);
    const headFakeBeat = (script.story && Number.isInteger(script.story.head_fake_beat))
      ? script.story.head_fake_beat
      : Math.max(pivotBeat, N - 3);
    const propAnchor = (kind) => {
      if (kind === 'hook') return { x: zx, y: 840 + propPx, ps: 0.95 };
      if (kind === 'slam') return { x: zx, y: 700, ps: 1.4 };
      if (kind === 'twist') return { x: zx, y: 700, ps: 1.3 };
      if (kind === 'number') return { x: zx, y: 785, ps: 1.08 };
      if (kind === 'center') return { x: zx, y: 690, ps: 1.25 };
      return { x: zx, y: zy, ps: 1.2 };
    };
    const anchor = propAnchor(p.kind);
    const propChainAt = (prevBuiltSh && prevBuiltSh.propId === pri.id) ? prevBuiltSh.propChainAt : st;
    return {
      id: 'S' + String(k - seed).padStart(2, '0'),
      at: st,
      beatIdx: i,
      totalBeats: N,
      pivotBeat,
      headFakeBeat,
      seed,
      camMove,
      zoom: p.kind === 'hook' ? 0.04 : zBase * 0.65,
      panX: p.kind === 'hook' ? 0 : panDir * (i % 2 === 0 ? 8 : -6),
      panY: p.kind === 'hook' ? 0 : (i % 2 === 0 ? -4 : 4),
      tilt: 0,
      note: `${p.kind}: ${pri.id}${p.neg ? ' !' + (p.neg.label || 'x') : ''}`,
      drawPaper() {
        K.paper();
      },
      drawBg(lt, d, t) {
        K.settingBg(setting, t);
      },
      drawMid(lt, d, t) {
        const isHook = p.kind === 'hook';
        // Keep backdrop disc continuously present after Beat 0 + smooth 0.24s palette crossfade
        const bgIn = isHook ? (0.88 + 0.12 * eo(seg(lt, 0, 0.22))) : 1.0;
        const breathe = 1 + Math.sin(t * 1.4) * 0.015;
        const prevTheme = prevBuiltSh?.theme;
        const mix = !isHook && prevTheme && prevTheme.fill !== theme.fill && lt < 0.24 ? eo(lt / 0.24) : 1;
        const drawBgShape = (th, alphaMul) => {
          if (shape === 'disc') K.disc(zx, 700, 380 * bgIn * breathe, th.fill, { dotCol: th.dots, dir: [0.7, 0.7], dotMax: 0.6, a: 0.65 * alphaMul });
          else if (shape === 'arch') K.arch(zx, 1060, 400 * bgIn, { cols: th.fill === P.red ? [P.red, P.redLight, P.paper] : [th.fill, P.kraftLight, P.tealLight], a: 0.55 * alphaMul });
          else K.slab(540, 1010, 960 * bgIn, 65, side === 'L' ? -0.03 : 0.03, th.fill === P.red ? P.red : P.kraft, 0.55 * alphaMul);
        };
        if (mix < 1) drawBgShape(prevTheme, 1 - mix);
        drawBgShape(theme, mix);
      },
      theme,
      poseId: p.pose || 'hip',
      emotionId: p.emotion || 'neutral',
      propId: pri.id,
      propAnchor: anchor,
      propChainAt,
      drawPropOut(u, t) {
        // Smoothly fade & glide outgoing prop out over 0.22s so the stage never flashes empty
        const aOut = 1 - eo(u);
        if (aOut <= 0.01) return;
        const propTOut = Math.max(0, (t ?? st) - propChainAt);
        K.prop(pri.id, { x: anchor.x, y: anchor.y + eo(u) * 34, s: sz(pri.id, anchor.ps) * (1 - 0.14 * eo(u)), a: aOut, t: propTOut, label: labelFor(pri.id, p, propTOut), num: calNum(p), numLab: calLab(p), ang: propTOut * 2.4, v: 0.9 });
      },
      draw(lt, d, t, prevSh = null) {
        const isHook = p.kind === 'hook';
        const pc = (a, b = 0.24) => eob(seg(lt, a, a + b));

        const hero = (o = {}) => {
          // Fix A (Continuity): keep Bill continuously anchored on screen after Beat 0 (zero off-screen slide-in resets)
          const enter = isHook ? (0.92 + 0.08 * eob(seg(lt, 0, 0.22))) : 1.0;
          const slideX = 0;
          const hop = 0;
          const shk = 0;
          const frame = Math.round(t * 30);
          const idlePhase = ((seed % 997) * 0.61803398875) * 6.28318530718;
          const idleBob = Math.sin((frame / 30) * 3.1 + idlePhase) * 2.5;
          const isTell = !!p.line?.tell && kind !== 'outro' && !['resolution', 'punchline_loop', 'payoff', 'loop'].includes(p.line?.id || '');
          const tellProgress = isTell ? eo(seg(lt, 0.04, 0.22)) * (1 - eo(seg(lt, 0.90, 1.18))) : 0;
          const tellLabel = (K.getCharacter && K.getCharacter('bill')?.quirk?.tell_phrase) || 'Trust me';
          const pennyDlgOn = !!(K.getCharacter && K.getCharacter('penny')?.dialogue_enabled);
          const pennySpeaking = pennyDlgOn && p.line?.speaker === 'penny';
          const charOpts = { x: (o.x ?? hx) + slideX, y: 1230, s: (o.s ?? 0.9) * (pennySpeaking ? 0.94 : 1) * Math.min(1, 0.7 + 0.3 * enter), flip, pose: p.pose || 'hip', emotion: p.emotion || 'neutral', bob: (pennySpeaking ? idleBob * 0.4 : hop + idleBob), t, frame, shotFrame: Math.round(lt * 30), seed, shake: shk, tellProgress, tellLabel, a: o.a ?? 1 };
          if (p.character === 'creddy') {
            const cp = ['neutral', 'glasses_slid', 'shock'].includes(p.pose) ? p.pose : (p.danger ? 'shock' : 'neutral');
            K.creddy({ ...charOpts, pose: cp });
          } else if (prevSh && prevSh.poseId && prevSh.poseId !== (p.pose || 'hip') && lt < 0.14) {
            // Smooth 0.14s pose crossfade so Bill's arms never snap in 1 frame
            const blend = eo(lt / 0.14);
            K.man({ ...charOpts, pose: prevSh.poseId, emotion: prevSh.emotionId || charOpts.emotion, a: (o.a ?? 1) * (1 - blend) });
            K.man({ ...charOpts, a: (o.a ?? 1) * blend });
          } else {
            K.man(charOpts);
          }
          if (p.line?.penny_pose || pennySpeaking) {
            const px = kind === 'center' ? (side === 'L' ? 890 : 180) : Math.max(170, Math.min(900, hx + (side === 'L' ? 185 : -185)));
            const pSpin = p.line.penny_spin && lt >= 0.35 ? Math.floor((lt - 0.35) * 30) : null;
            const pBob = pennySpeaking ? Math.abs(Math.sin(lt * 13)) * -7 : 0;
            K.penny({ x: px, y: 1230, s: pennySpeaking ? 0.96 : 0.9, flip: side === 'R', pose: p.line.penny_pose || 'question', bob: pBob, speaking: pennySpeaking, t, frame, spinFrame: pSpin, seed });
          }
        };
        const kind = p.kind;
        const curveVal = lerp(0.15, 0.9, eio(seg(lt, tp, tp + 1.3)));
        // Persistent prop continuity: keep same prop anchored across beat boundaries (zero scale-0 pop)
        const sameProp = !!(prevSh && prevSh.propId === pri.id);
        const propMove = sameProp ? eo(seg(lt, 0, 0.28)) : 1;
        const propX = (sameProp && prevSh.propAnchor) ? lerp(prevSh.propAnchor.x, anchor.x, propMove) : anchor.x;
        const propY = (sameProp && prevSh.propAnchor) ? lerp(prevSh.propAnchor.y, anchor.y, propMove) : anchor.y;
        const propPs = (sameProp && prevSh.propAnchor) ? lerp(prevSh.propAnchor.ps, anchor.ps, propMove) : anchor.ps;
        const propPop = sameProp ? 1 : (isHook ? (0.85 + 0.15 * eob(seg(lt, 0, 0.24))) : pc(0, 0.24));
        const propT = sameProp ? Math.max(0, t - propChainAt) : lt;
        const baseProp = {
          x: propX,
          y: propY,
          s: sz(pri.id, propPs) * propPop,
          t: propT,
          label: labelFor(pri.id, p, propT),
          num: calNum(p),
          numLab: calLab(p),
          ang: propT * 2.4,
          v: curveVal,
        };
        const drawSec = () => {
          const secId = p.line?.secondary_vis;
          if (!secId || secId === pri.id) return;
          const secX = side === 'L' ? Math.min(910, propX + 195) : Math.max(170, propX - 195);
          const secY = Math.max(540, propY - 190);
          K.prop(secId, {
            x: secX,
            y: secY,
            s: sz(secId, 0.56) * propPop,
            a: 0.78,
            t: propT,
            label: p.line?.secondary_label || '',
            num: calNum(p),
            numLab: calLab(p),
            ang: propT * 1.6,
            v: curveVal,
          });
        };

        if (kind === 'hook') {
          // Hook: headline + Bill + hero prop ALL visible at t=0.00s across 4 layout_sets
          const words = (script.hook_title || p.text).split(' '); let best = 1, bd = 1e9;
          for (let q = 1; q < words.length; q++) { const dd = Math.abs(words.slice(0, q).join(' ').length - words.slice(q).join(' ').length); if (dd < bd) { bd = dd; best = q; } }
          const l1 = words.slice(0, best).join(' '), l2 = words.slice(best).join(' ');
          const hookPop = 0.92 + 0.08 * eob(seg(lt, 0, 0.2));
          const hookOut = eo(seg(lt, Math.max(0.4, d - 0.22), d));
          const hA = 1 - hookOut;
          const hDy = -hookOut * 48;
          if (hA > 0.01) {
            K.slab(540, 392 + hDy, 1010 * (0.90 + 0.10 * eo(seg(lt, 0, 0.18))), 250, -0.012, '#FFFFFF', 0.94 * hA);
            K.serif(l1, 540, 330 + hDy, 96, { a: hA, s: hookPop });
            K.serif(l2, 540, 450 + hDy, 120, { a: hA, s: hookPop, bar: P.kraft });
          }
          hero({ s: 0.85 });
          drawSec();
          K.prop(pri.id, { ...baseProp, glow: 0 });
        } else if (kind === 'outro') {
          // No CTA pill or logo takeover (prevents end-of-video swipe-away drop; loops seamlessly into Beat 0)
          drawSec();
          K.prop(pri.id, baseProp);
          hero({ s: 0.85 });
        } else if (kind === 'slam') {
          // Single prop, big, with X or stamp
          drawSec();
          K.prop(pri.id, baseProp);
          hero({ s: 0.85 });
          if (p.neg.kind === 'x') K.redX(propX, propY, lerp(1.9, 1.15, eo(seg(lt, tn, tn + 0.2))), lt > tn ? 1 : 0, ['heart', 'alert', 'timer', 'phone'].includes(pri.id) ? P.ink : P.red);
          else K.stamp(p.neg.label, propX, propY, { rot: -0.12, s: lt > tn ? lerp(2.0, 1, eo(seg(lt, tn, tn + 0.18))) : 0, a: lt > tn ? 1 : 0 });
          if (lt > tn && lt < tn + 0.3) K.burst(propX, propY, 1.1, 1 - (lt - tn) / 0.3, P.red);
        } else if (kind === 'twist') {
          K.tape(540, 300, 560, -0.04, P.red, 'BUT WAIT…', 52, eo(seg(lt, 0.05, 0.25)));
          K.prop(pri.id, { ...baseProp, ang: propT * 3, glow: eo(seg(lt, tp, tp + 0.4)), shake: lt > tp ? lt : 0, pulse: 1 });
          hero({ s: 0.85 });
          K.alertSign(side === 'L' ? 520 : 560, 560, 0.55 * pc(0.1), { shake: lt > 0.3 ? lt : 0 });
        } else if (kind === 'number') {
          const rawBig = p.amount || (p.time ? `${p.time.n} ${p.time.unit}${p.time.n === 1 ? '' : 's'}` : '');
          const big = String(rawBig).replace(/[,.;:!?]+$/, '');
          const numOut = 1 - eo(seg(lt, Math.max(0.3, d - 0.20), d));
          K.serif(big, 540, 345, 172, { a: eo(seg(lt, 0, 0.22)) * numOut, s: lerp(1.14, 1, eo(seg(lt, 0, 0.24))), bar: P.kraft });
          drawSec();
          K.prop(pri.id, baseProp);
          hero({ s: 0.85 });
        } else if (kind === 'center') {
          // Continuous stage: prop prominently on right stage while Bill stays smoothly anchored
          drawSec();
          K.prop(pri.id, { ...baseProp, glow: p.danger ? eo(seg(lt, tp, tp + 0.4)) : 0 });
          hero({ s: 0.85 });
        } else {
          // Focus: hero prop at side zone (+ optional secondary scene prop), Bill on opposite side
          drawSec();
          K.prop(pri.id, { ...baseProp, glow: p.danger ? eo(seg(lt, tp, tp + 0.4)) : 0 });
          hero({ s: 0.85 });
        }
      },
    };
  }
}

// ═══════════ ENGINE v2 DIRECTOR (Harvey-Bill Sub-Shot Dispatcher) ═══════════
const V2_MODES = new Set(['closeup_face', 'split_vs', 'pov_object', 'desk_confrontation', 'hand_override', 'scale_contrast']);
const SFX_MAP = {
  paper_slap: 'slam', paper_rustle: 'slide', card_slide: 'slide', slide: 'slide',
  tap: 'tock', swipe_whoosh: 'whoosh', snap: 'pop', drag: 'slide',
  thud: 'thud', ledger_thud: 'thud', pen_scratch: 'zip', stamp: 'thud',
  low_tone: 'gulp', whoosh: 'whoosh', slam: 'slam', pop: 'pop', tock: 'tock', zip: 'zip',
};

function directV2(script) {
  const subShots = script.sub_shots || [];
  const N = subShots.length;
  const S = [], CUES = [];

  for (let k = 0; k < N; k++) {
    const sh = subShots[k];
    const mode = sh.mode || '';
    if (!V2_MODES.has(mode)) throw new Error(`v2 lint error (${sh.id || k}): invalid mode '${mode}'`);
    if (k > 0 && subShots[k - 1].mode === mode) throw new Error(`v2 lint error (${sh.id || k}): consecutive mode '${mode}'`);
    if (((sh.setting || {}).blur || 0) > 0.15) throw new Error(`v2 lint error (${sh.id || k}): setting.blur > 0.15`);
  }

  const useAudioTiming = Array.isArray(T.lines) && T.lines.length === N && T.dur > 5;
  const snapF = (sec) => Math.round(Math.max(0, sec) * 30) / 30;
  const cutAt = subShots.map((sh, k) => {
    if (k === 0) return 0;
    if (useAudioTiming) return snapF(Math.max(0, L(k) - 0.04));
    return snapF(sh.t0 ?? (k * 1.8));
  });

  subShots.forEach((sh, k) => {
    const st = cutAt[k];
    const en = k < N - 1 ? cutAt[k + 1] : (useAudioTiming ? T.dur : snapF(sh.t1 ?? (st + 1.8)));
    const mode = sh.mode;
    const camCfg = sh.camera || {};
    const billCfg = sh.bill || {};
    const handCfg = sh.hand || {};
    const setCfg = sh.setting || {};
    const sceneName = setCfg.scene || (mode === 'closeup_face' ? 'macro' : mode === 'split_vs' ? 'split' : 'desk');
    const blurPx = Math.min(0.15, Number(setCfg.blur || 0)) * 8;
    const transIn = sh.transition_in || 'hard_cut';

    // Exact cut-frame SFX cues mapped to tools/mix.py
    const sfxList = Array.isArray(sh.sfx) ? sh.sfx : (sh.sfx ? [sh.sfx] : []);
    sfxList.forEach((rawFx, j) => {
      const low = String(rawFx || '').toLowerCase().trim();
      if (!low || low === 'none') return;
      const mapped = SFX_MAP[low] || 'pop';
      CUES.push({ t: +(st + j * 0.12).toFixed(3), type: mapped, gain: mapped === 'slam' ? 0.58 : 0.42 });
    });

    S.push({
      id: sh.id || ('V2_' + String(k + 1).padStart(2, '0')),
      at: st,
      beatIdx: k,
      totalBeats: N,
      seed: 101 + k * 13,
      v2Mode: mode,
      bgBlurPx: blurPx,
      v2Cam: {
        angle: camCfg.angle || 'eye_level',
        move: camCfg.move || 'push_in',
        scale_from: camCfg.scale_from ?? 1.0,
        scale_to: camCfg.scale_to ?? (camCfg.move === 'push_in' ? 1.08 : 1.0),
      },
      note: `${mode} | ${billCfg.face || 'smirk_crooked'} | ${handCfg.action || 'none'}`,
      drawPaper() {
        K.paper();
      },
      drawBg(lt, dur, t) {
        K.harveyScene(sceneName, lt, dur);
      },
      draw(lt, dur, t) {
        const p = clamp(lt / Math.max(0.1, dur));
        const shotFrame = Math.round(lt * 30);
        const frame = Math.round(t * 30);
        const face = billCfg.face || 'smirk_crooked';
        const pose = billCfg.pose || 'lean_in';
        const action = handCfg.action || 'none';
        const propName = handCfg.prop || '';
        const snapEm = st >= 4.2 && st <= 5.0;

        if (mode === 'closeup_face') {
          if (k === 0) {
            K.prop('phone', { x: 960, y: 690, s: 0.72, label: '7-DAY FREE', rot: 0.14, contactShadow: false });
          }
          K.drawFaceMacro({
            x: 540,
            y: 1275,
            s: 0.96,
            emotion: face,
            pose,
            frame,
            shotFrame,
            seed: 17 + k,
            t,
            snapEmotion: snapEm,
          });
          if (k === 0 && script.opening_screen_hook) {
            const hkPop = 0.92 + 0.08 * eob(seg(lt, 0, 0.18));
            K.pill(script.opening_screen_hook.toUpperCase(), 540, 175, 42, K.P.ink, '#FFFFFF', { s: hkPop, rot: -0.015 });
          }
        } else if (mode === 'desk_confrontation') {
          const slideX = propName === 'trial_card' ? lerp(920, 690, eo(seg(lt, 0.05, 0.65))) : 720;
          K.man({
            x: 330,
            y: 1125,
            s: 0.88,
            harvey: true,
            pose,
            emotion: face,
            frame,
            shotFrame,
            seed: 31 + k,
            t,
            snapEmotion: snapEm,
          });
          if (propName === 'ledger') {
            K.harveyProp('ledger', { x: 700, y: 845, s: 0.78, lt });
          } else {
            K.harveyProp('trial_card', { x: slideX, y: 920, s: 0.76, lt });
            if (action === 'slide') K.handAction('slide', { x: slideX + 205, y: 960, s: 0.72, p, rot: -0.18 });
          }
        } else if (mode === 'hand_override') {
          if (propName === 'trial_card') {
            const circ = action === 'circle' ? clamp(seg(lt, 0.2, 0.85)) : 0;
            K.harveyProp('trial_card', { x: 520, y: 740, s: 1.32, lt, circleWord: circ });
            K.handAction(action, { x: 645, y: 830, s: 1.05, p, rot: -0.24 });
          } else {
            const tapped = p > 0.42;
            K.harveyProp('phone_reminder', { x: 540, y: 710, s: 1.24, lt, tapped, urgent: true });
            K.handAction(action === 'none' ? 'tap' : action, { x: 650, y: 810, s: 1.0, p, rot: -0.22 });
          }
        } else if (mode === 'pov_object') {
          if (propName === 'phone_reminder' || propName === 'reminder_note') {
            const flyX = lerp(0, 780, eo(seg(lt, 0.25, 0.85)));
            K.harveyProp('phone_reminder', { x: 540, y: 560, s: 0.96, lt, flyX, tapped: true });
            K.handAction('flick', { x: 660, y: 690, s: 0.95, p, rot: -0.35 });
          } else if (propName === 'calendar_day') {
            K.harveyProp('calendar_split', { x: 540, y: 700, s: 1.38, day7: true, dropProgress: p });
            K.handAction(action === 'none' ? 'slide' : action, { x: 760, y: 860, s: 0.9, p, rot: -0.2 });
          } else {
            const slideY = lerp(790, 720, eo(seg(lt, 0, 0.6)));
            K.harveyProp('receipt_year', { x: 540, y: slideY, s: 1.22, strike: true, lt });
            K.handAction('slide', { x: 740, y: 980, s: 0.95, p, rot: -0.15 });
          }
        } else if (mode === 'split_vs') {
          K.harveyProp('calendar_split', { x: 270, y: 600, s: 0.92, day7: false, lt });
          K.man({
            x: 270,
            y: 1220,
            s: 0.56,
            harvey: true,
            pose,
            emotion: face,
            frame,
            shotFrame,
            seed: 43 + k,
            t,
          });
          const popR = eo(seg(lt, 0.08, 0.35));
          K.harveyProp('calendar_split', { x: 810, y: 660, s: 0.96 * (0.85 + 0.15 * popR), day7: true, dropProgress: p, lt });
        } else if (mode === 'scale_contrast') {
          K.harveyProp('stamp_stack', { x: 640, y: 660, s: 1.05, stampCount: Math.max(2, Math.floor(2 + p * 10)), lt });
          K.man({
            x: 205,
            y: 1210,
            s: 0.44,
            harvey: true,
            pose,
            emotion: face,
            frame,
            shotFrame,
            seed: 59 + k,
            t,
          });
        }
      },
      drawTransition(lt) {
        if (k === 0) return;
        if (transIn === 'snap_split' && lt < 0.14) {
          const w = 540 * (1 - eo(lt / 0.14));
          ctx.fillStyle = K.P.ink;
          ctx.fillRect(0, 0, w, H);
          ctx.fillRect(W - w, 0, w, H);
        } else if (transIn === 'ink_wipe' && lt < 0.11) {
          const x = lerp(-W, W, eo(lt / 0.11));
          ctx.fillStyle = '#1B2230';
          ctx.fillRect(x, 0, W * 0.42, H);
        }
      },
    });
  });

  return { shots: S, cues: CUES };
}
