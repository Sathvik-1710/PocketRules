import * as THREE from 'three';

export type SignSpec = {
  lines: string[];
  bg?: string;
  border?: string;
  textColor?: string;
  lineColors?: string[];
  width?: number;
  height?: number;
  padX?: number;
  padY?: number;
  fontFamily?: string;
};

const SIGN_CACHE = new Map<string, THREE.MeshBasicMaterial>();

function srgbToLinear(c: number): number {
  return c <= 0.04045 ? c / 12.92 : Math.pow((c + 0.055) / 1.055, 2.4);
}

/**
 * Clamps hex color to bloom-safe matte luminance (default maxL = 0.82; bans bright blown whites).
 */
export function clampMatteColor(hex: string, maxL = 0.82): string {
  const m = /^#?([0-9a-f]{6})$/i.exec(hex.trim());
  if (!m) return '#c8c0b0';
  const raw = m[1];
  const r = parseInt(raw.slice(0, 2), 16) / 255;
  const g = parseInt(raw.slice(2, 4), 16) / 255;
  const b = parseInt(raw.slice(4, 6), 16) / 255;
  const lum = 0.2126 * srgbToLinear(r) + 0.7152 * srgbToLinear(g) + 0.0722 * srgbToLinear(b);
  if (lum <= maxL || lum <= 0) return `#${raw.toLowerCase()}`;
  const scale = Math.pow(maxL / lum, 1 / 2.2);
  const toHex = (v: number) => Math.max(0, Math.min(255, Math.round(v * scale * 255))).toString(16).padStart(2, '0');
  return `#${toHex(r)}${toHex(g)}${toHex(b)}`;
}

/**
 * Auto-fits multi-line signage onto a CanvasTexture inside width*(1-2*padX) x height*(1-2*padY)
 * using ctx.measureText(), enforcing bloom-safe matte colors.
 */
export function makeSignTexture(spec: SignSpec): THREE.MeshBasicMaterial {
  const lines = spec.lines.length ? spec.lines : [''];
  const bg = clampMatteColor(spec.bg ?? '#d2c8b4', 0.78);
  const border = clampMatteColor(spec.border ?? '#241f1c', 0.78);
  const baseText = clampMatteColor(spec.textColor ?? '#1c1816', 0.80);
  const lineCols = (spec.lineColors ?? []).map((c) => clampMatteColor(c, 0.80));
  const width = spec.width ?? 640;
  const height = spec.height ?? 240;
  const padX = spec.padX ?? 0.12;
  const padY = spec.padY ?? 0.14;
  const font = spec.fontFamily ?? '"Archivo Black", "Arial Black", Impact, sans-serif';

  const key = JSON.stringify({lines, bg, border, baseText, lineCols, width, height, padX, padY, font});
  const hit = SIGN_CACHE.get(key);
  if (hit) return hit;

  if (typeof document === 'undefined') {
    const m = new THREE.MeshBasicMaterial({color: bg});
    SIGN_CACHE.set(key, m);
    return m;
  }

  const c = document.createElement('canvas');
  c.width = width;
  c.height = height;
  const g = c.getContext('2d')!;

  g.fillStyle = bg;
  g.fillRect(0, 0, width, height);

  const bw = Math.max(6, Math.round(Math.min(width, height) * 0.032));
  g.strokeStyle = border;
  g.lineWidth = bw;
  g.strokeRect(bw / 2, bw / 2, width - bw, height - bw);

  const usableW = width * (1 - 2 * padX);
  const usableH = height * (1 - 2 * padY);
  const n = lines.length;
  const maxPerLineH = (usableH / n) * 0.78;

  g.textAlign = 'center';
  g.textBaseline = 'middle';

  const stepY = usableH / n;
  const startY = height * padY + stepY / 2;

  lines.forEach((line, idx) => {
    let px = Math.floor(maxPerLineH);
    g.font = `900 ${px}px ${font}`;
    while (px > 12 && g.measureText(line).width > usableW) {
      px -= 2;
      g.font = `900 ${px}px ${font}`;
    }
    g.fillStyle = lineCols[idx] ?? baseText;
    g.fillText(line, width / 2, startY + idx * stepY);
  });

  const tex = new THREE.CanvasTexture(c);
  tex.colorSpace = THREE.SRGBColorSpace;
  tex.anisotropy = 4;
  const mat = new THREE.MeshBasicMaterial({map: tex});
  SIGN_CACHE.set(key, mat);
  return mat;
}
