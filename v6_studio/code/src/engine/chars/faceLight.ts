// engine v2 LITE+ tier: tracks scene sun/lamp direction & ToD for lightweight Canvas directional shading + rim highlights.
// Matches sunOffset signature with chars_full/faceLight.ts so all scenes share the same call contract.
import * as THREE from 'three';
import {XV, type Tod} from '../look/look';

type M3 = [number, number, number];

export const LITE_FACE_U = {
  sun: new THREE.Vector3(0.57, 0.59, 0.56).normalize(),
  tod: 'day' as Tod,
  moodK: 0,
};

export const sunOffset = (sunOff: M3, sw = 0) =>
  new THREE.Vector3((sunOff[0] + sw * 9) * XV('fsx', 1), (sunOff[1] - Math.abs(sw) * 3) * XV('fsy', 1), sunOff[2] * XV('fsz', 1));

export function setFaceLight(tod: Tod, k = 0, sun?: THREE.Vector3) {
  LITE_FACE_U.tod = tod;
  LITE_FACE_U.moodK = k;
  if (sun && sun.lengthSq() > 1e-6) {
    LITE_FACE_U.sun.copy(sun).normalize();
  }
}

/**
 * Projects current scene key light direction into the character card's XY plane (+x = right on card, +y = up).
 */
export function lightInCard(charPos: M3 | THREE.Vector3, cam: THREE.Vector3, dir = 1, roll = 0): THREE.Vector3 {
  const p = Array.isArray(charPos) ? new THREE.Vector3(...charPos) : charPos;
  const yaw = Math.atan2(cam.x - p.x, cam.z - p.z);
  const lw = LITE_FACE_U.sun;
  let x = dir * (lw.x * Math.cos(yaw) - lw.z * Math.sin(yaw));
  let y = lw.y;
  const z = lw.x * Math.sin(yaw) + lw.z * Math.cos(yaw);
  if (roll) {
    const c = Math.cos(-roll), s = Math.sin(-roll);
    [x, y] = [x * c - y * s, x * s + y * c];
  }
  return new THREE.Vector3(x, y, z);
}

const _lightCache = new Map<string, THREE.CanvasTexture>();

/**
 * Generates an oval directional cel-shadow + thin sunlit edge rim overlay centered on the head.
 * Quantized across 8 radial angles so cache size stays <= 16 textures per ToD.
 */
export function faceShadeOverlayTex(lx: number, ly: number, tod: Tod, moodK: number): THREE.CanvasTexture {
  const ang = Math.atan2(ly, lx);
  const qAng = Math.round((ang / Math.PI) * 4);
  const qNight = moodK > 0.4 ? 1 : 0;
  const key = `fsh:${tod}:${qNight}:${qAng}`;
  const hit = _lightCache.get(key);
  if (hit) return hit;

  if (typeof document === 'undefined') {
    const t = new THREE.DataTexture(new Uint8Array([0, 0, 0, 0]), 1, 1);
    t.needsUpdate = true;
    return t;
  }
  const S = 256;
  const c = document.createElement('canvas');
  c.width = S; c.height = S;
  const g = c.getContext('2d')!;
  const cx = S / 2, cy = S / 2, r = S * 0.41;
  const a = (qAng / 4) * Math.PI;
  const dx = Math.cos(a), dy = -Math.sin(a); // canvas y-down

  // Clip strictly inside oval head region
  g.save();
  g.beginPath();
  g.ellipse(cx, cy, r, r * 0.96, 0, 0, Math.PI * 2);
  g.clip();

  // Soft shadow falloff on far side opposite the light
  const shadeCol = qNight || tod === 'workshop' ? 'rgba(54, 42, 86, 0.22)' : tod === 'golden' ? 'rgba(92, 48, 72, 0.20)' : 'rgba(66, 56, 94, 0.18)';
  const grad = g.createLinearGradient(
    cx + dx * r * 0.6, cy + dy * r * 0.6,
    cx - dx * r * 1.05, cy - dy * r * 1.05
  );
  grad.addColorStop(0.0, 'rgba(0,0,0,0)');
  grad.addColorStop(0.55, 'rgba(0,0,0,0)');
  grad.addColorStop(1.0, shadeCol);
  g.fillStyle = grad;
  g.fillRect(0, 0, S, S);

  // Subtle crisp highlight rim along the edge facing the light source
  const rimCol = tod === 'golden' ? 'rgba(255, 232, 188, 0.42)' : 'rgba(255, 252, 245, 0.36)';
  g.beginPath();
  g.ellipse(cx, cy, r * 0.94, r * 0.90, 0, -Math.atan2(-dy, dx) - 0.85, -Math.atan2(-dy, dx) + 0.85);
  g.lineWidth = 7;
  g.lineCap = 'round';
  g.strokeStyle = rimCol;
  g.stroke();

  g.restore();

  const tex = new THREE.CanvasTexture(c);
  tex.colorSpace = THREE.SRGBColorSpace;
  _lightCache.set(key, tex);
  return tex;
}
