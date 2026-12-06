import * as THREE from 'three';
import {camAt, applyCam, oldF, charPts, propBox, ASPECT} from '../../engine/camera/camera';
import {stage, velocities} from '../../engine/core/staging';

const cam = new THREE.PerspectiveCamera(40, ASPECT, 0.05, 100);
const proj = (v: THREE.Vector3) => v.clone().project(cam);

function charHeightFrac(who: string, rt: number): number {
  const f = oldF(rt), st = stage(f), vel = velocities(f, st), c = camAt(rt);
  applyCam(cam, c);
  const idx = st.people.findIndex((p) => p.who === who);
  if (idx < 0) return 0;
  const cp = charPts(st.people[idx], f, c.p, vel[idx]);
  const top = proj(cp.top).y, bot = proj(cp.feet).y;
  return Math.abs(top - bot) / 2.0;
}

function propInFrame(key: string, rt: number): {ok: boolean; x: number; y: number; inFront: boolean} {
  const c = camAt(rt);
  applyCam(cam, c);
  const [kind, arg] = key.split(':');
  const [p] = propBox(kind, arg);
  const ndc = proj(new THREE.Vector3(...p));
  const fw = new THREE.Vector3();
  cam.getWorldDirection(fw);
  const dz = new THREE.Vector3(...p).sub(c.p).dot(fw);
  const inFront = dz > 0.25;
  const ok = inFront && Math.abs(ndc.x) <= 0.95 && Math.abs(ndc.y) <= 0.95;
  return {ok, x: +ndc.x.toFixed(2), y: +ndc.y.toFixed(2), inFront};
}

const f0_founder = charHeightFrac('magee', 0);
const f0_ceo = charHeightFrac('preacher', 0);

const checks: [string, number][] = [
  ['prop:spreadsheet_red', 0.2],
  ['prop:hot_dog_tray', 3.4],
  ['prop:menu_board_150', 7.6],
  ['prop:ghost_tag', 9.6],
  ['prop:beef_price_signs', 12.1],
  ['prop:rival_sign_138', 15.2],
  ['prop:conveyor', 16.5],
  ['prop:crate_house_brand', 18.4],
  ['prop:route_map', 21.0],
  ['prop:xray_blueprint', 26.2],
  ['prop:combo_odometer', 34.5],
  ['prop:aisle_attraction', 39.2],
  ['prop:receipt_long', 45.2],
  ['prop:exit_sign', 50.0],
];

const propResults = checks.map(([k, rt]) => ({key: k, rt, ...propInFrame(k, rt)}));
console.log(JSON.stringify({
  f0_founder_h: +f0_founder.toFixed(3),
  f0_ceo_h: +f0_ceo.toFixed(3),
  props: propResults,
}));
