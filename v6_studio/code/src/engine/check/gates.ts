// ENGINE GATES: a version may only be rendered / sent when every gate is 0 (or explicitly waived by the story with a reason).
//   npx tsx --tsconfig src/videos/<id>/tsconfig.json src/engine/check/gates.ts        (render.command runs it first)
// Gates
//   LOGIC     people through people / cars / buildings / meters / tables (check_logic: PP PCAR CC PS PM PT)
//   FLOOR     a standing person, cart or car not on the floor (sunk or floating); a carried basket below the floor
//   CAMIN     camera inside set geometry, a car or a cart, or under the floor (check_framing)
//   CAMFACE   camera closer than 0.5 m to any character's head that is in view (camera inside / grazing a face)
//   CROP      the subject's face cut by the frame (unless the setup is marked ecu)
//   OCCL      the subject hidden behind set geometry / a car / a person for >= 5 frames
//   FGBLOCK   a non-subject in the foreground covering the subject
// Soft warnings (printed, never block): EDGE, OFFC, SIZE, HANDS, FEET, HEADROOM, CAPT, SIGN, MISS
import * as THREE from 'three';
import {TOTAL, shotAt, type V3} from '../core/clock';
import {stage, velocities} from '../core/staging';
import type {Box, SolidDef, TaggedSign} from '../core/setBuilder';
import {toTaggedSigns} from '../core/setBuilder';
import {camAt, applyCam, oldF, charPts, inWhip, setupAt, viewOf, findPerson, ASPECT} from '../camera/camera';
import {check, segHits, inside, cartBoxOf} from './check_framing';
import {logic} from './check_logic';
import * as SolidsMod from '@story/solids';

const SOLIDS: Box[] = (SolidsMod as any).SOLIDS ?? [];
const ROOM_DEFS: SolidDef[] = (SolidsMod as any).ROOM_DEFS ?? [];
const TAGGED_SIGNS: TaggedSign[] = (SolidsMod as any).HERO_SIGNS ?? toTaggedSigns(ROOM_DEFS);
const GATE_WAIVERS: Record<string, {key: string; kind: string; why: string}> = (SolidsMod as any).GATE_WAIVERS ?? {};

const videoId =
  process.env.VIDEO ??
  (process.argv.find((a) => a.includes('src/videos/') || a.includes('src\\videos\\'))?.match(/videos[/\\]([^/\\]+)/)?.[1] ?? '');
// Legacy episodes (< 07_) keep newly added v2 multi-actor gates as warnings to preserve zero regression.
const isLegacy = /^0[1-6]_/.test(videoId);

const HARD = ['LOGIC', 'FLOOR', 'CAMIN', 'CAMFACE', 'CROP', 'OCCL', 'FGBLOCK', 'EDGE_CROP', 'F0_HOOK', 'F0_MOTION'];
type G = {kind: string; key: string; f: number; msg: string};
const out: G[] = [];

function signSamplePoints(s: TaggedSign): [string, THREE.Vector3][] {
  const hw = s.s[0] * 0.5, hh = s.s[1] * 0.5;
  const c = Math.cos(s.ry), sn = Math.sin(s.ry);
  const pt = (lx: number, ly: number) =>
    new THREE.Vector3(s.p[0] + lx * c, s.p[1] + ly, s.p[2] - lx * sn);
  return [
    ['center', pt(0, 0)],
    ['topLeft', pt(-hw, hh)],
    ['topRight', pt(hw, hh)],
    ['botLeft', pt(-hw, -hh)],
    ['botRight', pt(hw, -hh)],
  ];
}

function degDiff90(aYaw: number, bYaw: number): number {
  const d = Math.atan2(Math.sin(aYaw - bYaw), Math.cos(aYaw - bYaw));
  return (Math.abs(d) * 180) / Math.PI;
}

// ---- LOGIC ----
for (const i of logic()) out.push({kind: 'LOGIC', key: i.shot, f: i.f, msg: i.msg});

// ---- FLOOR + CAMFACE + CAMERA-SPACE GATES (every real frame) ----
const cam = new THREE.PerspectiveCamera(40, ASPECT, 0.05, 80);
type RunItem = {fr: number; key: string; shot: string; target: string; blocker: string};
const occlRuns = new Map<string, RunItem[]>();
const edgeRuns = new Map<string, {fr: number; key: string; who: string}[]>();
let prevCamPos: THREE.Vector3 | null = null;
let prevCamAnchor: THREE.Vector3 | null = null;
let prevCamFov = 0;
let staticCamStart = 0;
let staticCamCount = 0;
let staticCamKey = '';

for (let fr = 0; fr < TOTAL; fr++) {
  const rt = fr / 30, f = oldF(rt), st = stage(f), vel = velocities(f, st), c = camAt(rt);
  applyCam(cam, c);
  const whip = fr > 0 && inWhip(rt);
  const {s} = setupAt(rt);
  const subjChars = new Set<number>();
  for (const sub of s.sub) {
    const [sk, sarg] = sub.includes(':') ? sub.split(':') : ['char', sub];
    if (sk === 'char' || sk === 'arms' || sk === 'hand') {
      const idx = findPerson(st, sarg);
      if (idx >= 0) subjChars.add(idx);
    }
  }

  const fw = new THREE.Vector3();
  cam.getWorldDirection(fw);
  const subjD = Math.max(0.5, c.anchor.clone().sub(c.p).dot(fw));
  const P = (v: THREE.Vector3) => v.clone().project(cam);
  const inFrustum = (n: THREE.Vector3, m = 0.02) => n.z < 1 && Math.abs(n.x) <= 1 + m && Math.abs(n.y) <= 1 + m;

  const CARS: Box[] = st.cars.map((k, j) => {
    const r = k.ry ?? 0;
    const hx = Math.abs(2.16 * Math.cos(r)) + Math.abs(0.95 * Math.sin(r));
    const hz = Math.abs(2.16 * Math.sin(r)) + Math.abs(0.95 * Math.cos(r));
    return [k.p[0] - hx, k.p[0] + hx, 0, 1.6, k.p[2] - hz, k.p[2] + hz, 'car ' + j] as Box;
  });
  const CARTS: Box[] = st.carts.map((ct, j) => {
    const b = cartBoxOf(ct);
    return [b[0], b[1], b[2], b[3], b[4], b[5], 'cart ' + j];
  });
  const MET: Box[] = st.meters.map((m, j) => [m.p[0] - 0.12, m.p[0] + 0.12, 0, 1.45, m.p[2] - 0.1, m.p[2] + 0.1, 'meter ' + j] as Box);
  const PEOPLE_BOXES: (Box & {idx?: number})[] = [];

  st.people.forEach((p, i) => {
    if (!p.inCar && !p.sit && Math.abs(p.p[1]) > 0.02) out.push({kind: 'FLOOR', key: c.key, f: fr, msg: `${p.who} ${p.p[1] > 0 ? 'floating' : 'sunk'} y=${p.p[1].toFixed(2)}`});
    if (p.bg && Math.abs(p.p[0] - c.p.x) > 32) return;
    const q = charPts(p, f, c.p, vel[i]);
    if (q.basket && q.basket.y < -0.04) out.push({kind: 'FLOOR', key: c.key, f: fr, msg: `${p.who} basket sinks into the floor (bottom y=${q.basket.y.toFixed(2)})`});
    const d = q.head.distanceTo(c.p), n = P(q.head);
    if (d < 0.5 && n.z < 1 && Math.abs(n.x) < 1.3 && Math.abs(n.y) < 1.3) out.push({kind: 'CAMFACE', key: c.key, f: fr, msg: `camera ${d.toFixed(2)} m from ${p.who}'s head`});
    PEOPLE_BOXES.push([p.p[0] - 0.18, p.p[0] + 0.18, p.p[1], q.top.y, p.p[2] - 0.18, p.p[2] + 0.18, p.who]);
  });

  if (!whip) {
    const shotName = shotAt(f).name;
    const occluders: Box[] = [...SOLIDS, ...CARS, ...CARTS, ...MET];

    // Frame-0 Viral Hook Gate: primary !bg hero must fill >=35% vertical frame height and not be flat 'idle'
    if (fr === 0) {
      let heroIdx = -1;
      for (const idx of subjChars) {
        if (st.people[idx] && !st.people[idx].bg) { heroIdx = idx; break; }
      }
      if (heroIdx < 0) heroIdx = st.people.findIndex((p) => !p.bg);
      if (heroIdx >= 0) {
        const hero = st.people[heroIdx];
        const hq = charPts(hero, f, c.p, vel[heroIdx]);
        const topN = P(hq.top), feetN = P(hq.feet);
        const yMax = Math.min(1, Math.max(-1, topN.y));
        const yMin = Math.min(1, Math.max(-1, feetN.y));
        const vFrac = topN.z < 1 && feetN.z < 1 ? Math.max(0, yMax - yMin) / 2 : 0;
        const f0Kind = isLegacy ? 'F0_HOOK_LEGACY' : 'F0_HOOK';
        if (vFrac < 0.35) {
          out.push({
            kind: f0Kind,
            key: `${c.key}:size`,
            f: 0,
            msg: `Frame 0 primary hero ${hero.who} fills ${(vFrac * 100).toFixed(1)}% of vertical frame (< 35% minimum)`,
          });
        }
        if ((hero.act ?? 'idle') === 'idle') {
          out.push({
            kind: f0Kind,
            key: `${c.key}:pose`,
            f: 0,
            msg: `Frame 0 primary hero ${hero.who} uses flat 'idle' pose (must show active motion/expression/prop action)`,
          });
        }
        // F0_MOTION: compare Frame 0 vs Frame 15 (0.0s -> 0.5s) primary hero pos/pose/FK OR camera travel
        const f15Fr = Math.min(15, TOTAL - 1);
        const rt15 = f15Fr / 30, f15 = oldF(rt15), st15 = stage(f15), vel15 = velocities(f15, st15), c15 = camAt(rt15);
        const hero15Idx = st15.people.findIndex((p) => !p.bg && p.who === hero.who);
        const hero15 = hero15Idx >= 0 ? st15.people[hero15Idx] : st15.people.find((p) => !p.bg);
        let heroDelta = 0;
        if (hero15) {
          heroDelta = Math.hypot(hero15.p[0] - hero.p[0], hero15.p[1] - hero.p[1], hero15.p[2] - hero.p[2]);
          const hq15 = charPts(hero15, f15, c15.p, vel15[hero15Idx >= 0 ? hero15Idx : 0]);
          heroDelta += hq15.handR.distanceTo(hq.handR) + hq15.head.distanceTo(hq.head);
        }
        const camDelta = c15.p.distanceTo(c.p) + c15.anchor.distanceTo(c.anchor) + Math.abs(c15.fov - c.fov) * 0.05;
        const poseSame = !hero15 || ((hero.act ?? 'idle') === (hero15.act ?? 'idle'));
        if (heroDelta < 0.025 && camDelta < 0.035 && poseSame) {
          out.push({
            kind: isLegacy ? 'F0_MOTION_LEGACY' : 'F0_MOTION',
            key: `${c.key}:f0_motion`,
            f: 0,
            msg: `Frame 0->15 static: heroDelta=${heroDelta.toFixed(3)}m camDelta=${camDelta.toFixed(3)}m (need active motion or camera move in first 0.5s)`,
          });
        }
      }
    }

    // Track static camera holds > 2.5s (> 75 consecutive frames) -> soft warn
    const camStill =
      prevCamPos !== null &&
      prevCamAnchor !== null &&
      c.p.distanceTo(prevCamPos) < 0.002 &&
      c.anchor.distanceTo(prevCamAnchor) < 0.002 &&
      Math.abs(c.fov - prevCamFov) < 0.02;
    if (camStill && c.key === staticCamKey) {
      staticCamCount++;
    } else {
      if (staticCamCount > 75) {
        out.push({
          kind: 'STATIC_CAM',
          key: staticCamKey,
          f: staticCamStart,
          msg: `Camera static for ${(staticCamCount / 30).toFixed(2)}s (${staticCamCount}f > 2.5s cap)`,
        });
      }
      staticCamStart = fr;
      staticCamCount = 1;
      staticCamKey = c.key;
    }
    prevCamPos = c.p.clone();
    prevCamAnchor = c.anchor.clone();
    prevCamFov = c.fov;

    // Gate 1A & Gate 2 & Gate 3 across every non-background character
    st.people.forEach((p, i) => {
      if (p.bg) return;
      const q = charPts(p, f, c.p, vel[i]);
      const headN = P(q.head);
      const torsoPt = q.hips.clone().lerp(q.shoulders, 0.55);
      const torsoN = P(torsoPt);
      const dz = q.head.clone().sub(c.p).dot(fw);
      const visible = (inFrustum(headN, 0.02) || inFrustum(torsoN, 0.02)) && dz > 0.25;

      // Gate 1A: Foreground occlusion of non-bg hero head/torso
      if (visible && (subjChars.has(i) || dz < Math.max(subjD * 1.8, 12))) {
        const hitTests: [string, THREE.Vector3][] = [
          [`${p.who}#${i} (head)`, q.head],
          [`${p.who}#${i} (torso)`, torsoPt],
        ];
        for (const [partLabel, pt] of hitTests) {
          for (const b of occluders) {
            if (p.hold?.id !== undefined && b[6] === `cart ${p.hold.id}` && partLabel.includes('torso')) continue;
            if (inside(pt, b, 0.04)) continue;
            if (segHits(c.p, pt, b, 0.10)) {
              const rKey = `${c.key}|${p.who}#${i}|${b[6]}`;
              if (!occlRuns.has(rKey)) occlRuns.set(rKey, []);
              const arr = occlRuns.get(rKey)!;
              if (arr.length === 0 || arr[arr.length - 1].fr !== fr) {
                arr.push({fr, key: c.key, shot: shotName, target: partLabel, blocker: b[6]});
              }
              break;
            }
          }
        }
      }

      // Gate 2: Persistent EDGE face-crop for non-subject !bg characters (>= 10 consecutive frames)
      if (!subjChars.has(i) && !s.ecu && dz > 0.1 && dz < subjD * 1.8) {
        const facePts = [q.top, q.chin, q.cheekL, q.cheekR].map(P);
        const nin = facePts.filter((pn) => pn.z < 1 && Math.abs(pn.x) <= 1 && Math.abs(pn.y) <= 1).length;
        if (nin > 0 && nin < 4) {
          const eKey = `${c.key}|${p.who}#${i}`;
          if (!edgeRuns.has(eKey)) edgeRuns.set(eKey, []);
          edgeRuns.get(eKey)!.push({fr, key: c.key, who: p.who});
        }
      }

      // Gate 3: Profile leg-overlap warning on CU / MS shots within +-12 deg of pure 90 deg side profile
      if ((s.size === 'CU' || s.size === 'MS') && visible && dz < Math.max(subjD * 1.8, 12)) {
        const camYaw = Math.atan2(c.p.x - p.p[0], c.p.z - p.p[2]);
        const vInfo = viewOf(p, c.p, vel[i]);
        let relDeg: number | null = null;
        if (p.view === 'side' || vInfo.view === 'side') {
          relDeg = 90;
        } else if (vel[i] && Math.hypot(vel[i]!.x, vel[i]!.z) > 0.0015) {
          relDeg = degDiff90(Math.atan2(vel[i]!.x, vel[i]!.z), camYaw);
        } else if (Array.isArray(p.gaze)) {
          relDeg = degDiff90(Math.atan2(p.gaze[0] - p.p[0], p.gaze[2] - p.p[2]), camYaw);
        }
        if (relDeg !== null && Math.abs(relDeg - 90) <= 12) {
          out.push({
            kind: 'PROFILE_LEG',
            key: c.key,
            f: fr,
            msg: `${p.who} yaw ${relDeg.toFixed(0)}° relative to camera (risk of fused single-post legs)`,
          });
        }
      }
    });

    // Gate 1B: Foreground occlusion of 4 corners + center of every tagged hero sign (tag: 'sign')
    for (const sign of TAGGED_SIGNS) {
      const pts = signSamplePoints(sign);
      const projs = pts.map(([name, pt]) => ({name, pt, n: P(pt)}));
      const inViewCount = projs.filter((x) => inFrustum(x.n, 0.03)).length;
      const dist = pts[0][1].distanceTo(c.p);
      if (!inFrustum(projs[0].n, 0.03) && inViewCount < 2) continue;
      if (dist > 28) continue;

      const blockers: Box[] = [...occluders, ...PEOPLE_BOXES];
      for (const {name, pt} of projs) {
        let hitLabel: string | null = null;
        for (const b of blockers) {
          if (b[6] === sign.id || inside(pt, b, 0.05)) continue;
          if (segHits(c.p, pt, b, 0.08)) {
            hitLabel = b[6];
            break;
          }
        }
        if (hitLabel) {
          const rKey = `${c.key}|sign:${sign.id}|${hitLabel}`;
          if (!occlRuns.has(rKey)) occlRuns.set(rKey, []);
          const arr = occlRuns.get(rKey)!;
          if (arr.length === 0 || arr[arr.length - 1].fr !== fr) {
            arr.push({fr, key: c.key, shot: shotName, target: `sign ${sign.id} (${name})`, blocker: hitLabel});
          }
          break;
        }
      }
    }
  }

  st.carts.forEach((k, j) => { if (Math.abs(k.p[1]) > 0.02) out.push({kind: 'FLOOR', key: c.key, f: fr, msg: `cart ${j} y=${k.p[1].toFixed(2)}`}); });
  st.cars.forEach((k, j) => { if (Math.abs(k.p[1]) > 0.02) out.push({kind: 'FLOOR', key: c.key, f: fr, msg: `car ${j} y=${k.p[1].toFixed(2)}`}); });
}

// Flush contiguous occlusion runs (>= 6 consecutive frames OR Frame 0)
for (const arr of occlRuns.values()) {
  let a = 0;
  for (let b = 1; b <= arr.length; b++) {
    if (b === arr.length || arr[b].fr - arr[b - 1].fr > 1) {
      const seg = arr.slice(a, b);
      const len = seg[seg.length - 1].fr - seg[0].fr + 1;
      if (seg[0].fr === 0 || len >= 6) {
        const occKind = isLegacy ? 'OCCL_LEGACY' : 'OCCL';
        for (const item of seg) {
          out.push({
            kind: occKind,
            key: `${item.key}:${item.blocker}`,
            f: item.fr,
            msg: `${item.target} occluded by ${item.blocker} in shot ${item.shot} (f${seg[0].fr}-${seg[seg.length - 1].fr})`,
          });
        }
      }
      a = b;
    }
  }
}

// Flush contiguous non-bg EDGE face-crop runs (>= 10 consecutive frames)
for (const arr of edgeRuns.values()) {
  let a = 0;
  for (let b = 1; b <= arr.length; b++) {
    if (b === arr.length || arr[b].fr - arr[b - 1].fr > 1) {
      const seg = arr.slice(a, b);
      const len = seg[seg.length - 1].fr - seg[0].fr + 1;
      if (len >= 10) {
        const edgeKind = isLegacy ? 'EDGE_LEGACY' : 'EDGE_CROP';
        for (const item of seg) {
          out.push({
            kind: edgeKind,
            key: `${item.key}:${item.who}`,
            f: item.fr,
            msg: `${item.who} non-bg face cut by frame edge for ${len} frames (f${seg[0].fr}-${seg[seg.length - 1].fr})`,
          });
        }
      } else if (!isLegacy) {
        for (const item of seg) {
          out.push({kind: 'EDGE', key: item.key, f: item.fr, msg: `${item.who} brief edge cut (${len}f)`});
        }
      }
      a = b;
    }
  }
}

// ---- framing (every 2nd real frame) ----
for (const i of check(2, 0, TOTAL)) {
  if (i.kind === 'EDGE' && !isLegacy && !i.msg.includes('(bg)')) continue; // non-bg persistent EDGE is handled at exact 1-frame resolution above
  out.push({kind: i.kind, key: i.key, f: i.f, msg: i.msg});
}

// ---- report ----
if (staticCamCount > 75) {
  out.push({
    kind: 'STATIC_CAM',
    key: staticCamKey,
    f: staticCamStart,
    msg: `Camera static for ${(staticCamCount / 30).toFixed(2)}s (${staticCamCount}f > 2.5s cap)`,
  });
}
const waived = (g: G) => Object.values(GATE_WAIVERS).some((w) => (w.key === g.key || w.key === g.key.split(':')[0]) && w.kind === g.kind);
const groups = new Map<string, G[]>();
for (const g of out) { const k = `${g.kind} ${g.key}`; if (!groups.has(k)) groups.set(k, []); groups.get(k)!.push(g); }
let hard = 0, soft = 0, wv = 0;
const lines: string[] = [];
for (const [k, l] of groups) {
  const g = l[0], isHard = HARD.includes(g.kind), w = isHard && waived(g);
  if (isHard && !w) hard += l.length; else if (w) wv += l.length; else soft += l.length;
  lines.push(`${isHard ? (w ? 'WAIVED' : 'FAIL  ') : 'warn  '} ${k.padEnd(28)} x${String(l.length).padStart(3)}  f${l[0].f}-${l[l.length - 1].f}  ${g.msg}`);
}
lines.sort();
console.log(lines.join('\n'));
console.log(`\nGATES: ${hard === 0 ? 'PASS' : 'FAIL'}  hard=${hard}  waived=${wv}  warnings=${soft}`);
process.exit(hard === 0 ? 0 : 1);
