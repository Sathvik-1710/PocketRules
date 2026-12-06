import * as THREE from 'three';

export type MatKind = 'flat' | 'brick' | 'wood' | 'marble' | 'brass' | 'velvet' | 'stone' | 'plaster' | 'slate' | 'checker' | 'asphalt' | 'ribbed_metal' | 'concrete';

export const SKIES = {
  golden_hour:     {bg: '#d9b589', fog: '#d4ae80', key: '#ffd9a0', rim: '#7fa0ff', amb: 0.65},
  candle_vault:    {bg: '#2b211a', fog: '#261d17', key: '#ffb35e', rim: '#6b7fa3', amb: 0.45},
  wall_street_dusk:{bg: '#3a4659', fog: '#333e4f', key: '#f2c185', rim: '#7898d4', amb: 0.55},
  auction_warm:    {bg: '#3d2824', fog: '#36231f', key: '#ffcf8a', rim: '#9ca8c9', amb: 0.52},
  overcast_tension:{bg: '#7d8a96', fog: '#74818d', key: '#d9e0e6', rim: '#52657a', amb: 0.62},
  midnight_bunker: {bg: '#1c242b', fog: '#182026', key: '#8ec4b8', rim: '#c48e1a', amb: 0.42},
} as const;

const CACHE = new Map<string, THREE.MeshToonMaterial>();

function buildProceduralCanvas(kind: MatKind, baseHex: string): THREE.CanvasTexture | null {
  if (typeof document === 'undefined') return null;
  const c = document.createElement('canvas');
  c.width = 256; c.height = 256;
  const g = c.getContext('2d');
  if (!g) return null;

  g.fillStyle = baseHex;
  g.fillRect(0, 0, 256, 256);

  if (kind === 'brick') {
    g.fillStyle = 'rgba(0,0,0,0.22)';
    for (let row = 0; row < 8; row++) {
      const y = row * 32;
      g.fillRect(0, y, 256, 4);
      const off = (row % 2) * 32;
      for (let x = off; x < 256; x += 64) g.fillRect(x, y, 4, 32);
    }
    for (let i = 0; i < 40; i++) {
      g.fillStyle = i % 2 ? 'rgba(255,255,255,0.05)' : 'rgba(0,0,0,0.07)';
      g.fillRect((i * 53) % 240, (i * 37) % 240, 28, 22);
    }
  } else if (kind === 'wood') {
    for (let y = 0; y < 256; y += 32) {
      g.fillStyle = 'rgba(0,0,0,0.20)';
      g.fillRect(0, y, 256, 3);
      g.fillStyle = 'rgba(255,255,255,0.05)';
      g.fillRect(0, y + 6, 256, 4);
      g.fillStyle = 'rgba(0,0,0,0.07)';
      g.fillRect(0, y + 16, 256, 2);
    }
  } else if (kind === 'stone') {
    g.strokeStyle = 'rgba(0,0,0,0.28)'; g.lineWidth = 4;
    for (let row = 0; row < 4; row++) {
      const y = row * 64, off = (row % 2) * 42;
      for (let col = -1; col < 4; col++) {
        g.fillStyle = (row + col) % 2 ? 'rgba(255,255,255,0.05)' : 'rgba(0,0,0,0.06)';
        g.fillRect(col * 84 + off, y, 84, 64);
        g.strokeRect(col * 84 + off, y, 84, 64);
      }
    }
  } else if (kind === 'marble') {
    g.strokeStyle = 'rgba(0,0,0,0.12)'; g.lineWidth = 3;
    for (let i = 0; i < 6; i++) {
      g.beginPath(); g.moveTo(0, i * 44);
      g.bezierCurveTo(85, i * 44 + 24, 170, i * 44 - 20, 256, i * 44 + 12);
      g.stroke();
    }
  } else if (kind === 'brass') {
    for (let y = 0; y < 256; y += 6) {
      g.fillStyle = y % 12 === 0 ? 'rgba(255,235,180,0.10)' : 'rgba(0,0,0,0.08)';
      g.fillRect(0, y, 256, 3);
    }
  } else if (kind === 'velvet' || kind === 'plaster' || kind === 'slate') {
    const step = kind === 'slate' ? 32 : 8;
    for (let y = 0; y < 256; y += step) {
      for (let x = 0; x < 256; x += step) {
        const v = ((x * 17 + y * 31) % 11) / 11;
        g.fillStyle = v > 0.5 ? 'rgba(255,255,255,0.04)' : 'rgba(0,0,0,0.06)';
        g.fillRect(x, y, step - 1, step - 1);
      }
    }
  } else if (kind === 'checker') {
    const n = 4, s = 256 / n, gap = 5;
    g.fillStyle = 'rgba(0,0,0,0.22)';
    g.fillRect(0, 0, 256, 256);
    for (let row = 0; row < n; row++) {
      for (let col = 0; col < n; col++) {
        g.fillStyle = (row + col) % 2 === 0 ? baseHex : 'rgba(255,255,255,0.82)';
        g.fillRect(col * s + gap / 2, row * s + gap / 2, s - gap, s - gap);
        g.fillStyle = 'rgba(255,255,255,0.14)';
        g.fillRect(col * s + gap, row * s + gap / 2 + 1, s - gap * 2, 4);
      }
    }
  } else if (kind === 'asphalt') {
    for (let i = 0; i < 420; i++) {
      g.fillStyle = i % 3 === 0 ? 'rgba(255,255,255,0.06)' : 'rgba(0,0,0,0.14)';
      g.fillRect((i * 73) % 254, (i * 47) % 254, 3, 3);
    }
  } else if (kind === 'ribbed_metal') {
    for (let x = 0; x < 256; x += 16) {
      g.fillStyle = 'rgba(255,255,255,0.09)';
      g.fillRect(x, 0, 4, 256);
      g.fillStyle = 'rgba(0,0,0,0.16)';
      g.fillRect(x + 6, 0, 5, 256);
    }
  } else if (kind === 'concrete') {
    g.strokeStyle = 'rgba(0,0,0,0.18)'; g.lineWidth = 3;
    g.strokeRect(1.5, 1.5, 253, 253);
    for (let i = 0; i < 120; i++) {
      g.fillStyle = i % 2 === 0 ? 'rgba(255,255,255,0.04)' : 'rgba(0,0,0,0.06)';
      g.fillRect((i * 59) % 248, (i * 83) % 248, 8, 6);
    }
  }

  const tex = new THREE.CanvasTexture(c);
  tex.wrapS = THREE.RepeatWrapping;
  tex.wrapT = THREE.RepeatWrapping;
  tex.colorSpace = THREE.SRGBColorSpace;
  return tex;
}

export function getMaterial(kind: MatKind = 'flat', color: string = '#7a6f64', repeat: [number, number] = [2, 2]): THREE.MeshToonMaterial {
  const key = `${kind}_${color}_${repeat[0]}x${repeat[1]}`;
  const hit = CACHE.get(key);
  if (hit) return hit;
  if (kind === 'flat') {
    const m = new THREE.MeshToonMaterial({color});
    CACHE.set(key, m);
    return m;
  }
  const tex = buildProceduralCanvas(kind, color);
  if (tex) tex.repeat.set(repeat[0], repeat[1]);
  const m = tex ? new THREE.MeshToonMaterial({map: tex}) : new THREE.MeshToonMaterial({color});
  CACHE.set(key, m);
  return m;
}