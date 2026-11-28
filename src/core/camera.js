// Virtual 2D Camera Rig (2d-camera-cinematography skill)
// Separates depth planes: background (0.25), shapes (0.6), hero stage (1.0), captions UI (0.0).
// Enforces 8-10% safe margins so subjects never clip at viewport edges.
import { ctx, W, H, clamp, lerp, eo, eio } from './lib.js';

export function evalCamera(sh, lt, d, t) {
  const p = clamp(lt / Math.max(0.1, d));
  if (sh.v2Cam) {
    const c = sh.v2Cam;
    const mv = c.move || 'push_in';
    const s0 = c.scale_from ?? 1.0;
    const s1 = c.scale_to ?? s0;
    let zoom = lerp(s0, s1, eio(p));
    let camX = 0, camY = 0, rot = 0;
    if (mv === 'handheld') {
      camX = Math.sin(lt * 19.0 + (sh.seed || 0)) * 3.5;
      camY = Math.cos(lt * 15.0 + (sh.seed || 0)) * 2.5;
      rot = Math.sin(lt * 11.0) * 0.002;
    } else if (mv === 'snap_cut') {
      zoom = lerp(Math.max(1.06, s0 + 0.04), s1, eo(clamp(lt / 0.14)));
    }
    return {
      camX: clamp(camX, -28, 28),
      camY: clamp(camY, -18, 18),
      zoom: clamp(zoom, 0.94, 1.22),
      rot,
    };
  }
  const move = sh.camMove || 'drift';

  let zoom = 1.0;
  let camX = 0;
  let camY = 0;
  let rot = 0;

  if (move === 'pull_out') {
    zoom = lerp(1.12, 1.0, eo(p));
    camX = lerp(sh.panX || 0, 0, eio(p));
    camY = lerp(sh.panY || 0, 0, eio(p));
  } else if (move === 'push_in') {
    zoom = lerp(1.0, 1.11, eio(p));
    camX = lerp(0, sh.panX || 0, eio(p));
    camY = lerp(0, sh.panY || 0, eio(p));
  } else if (move === 'shake') {
    const decay = lt < 0.35 ? Math.exp(-lt * 8) : 0;
    camX = Math.sin(lt * 72) * 11 * decay + (sh.panX || 0) * eio(p) * 0.5;
    camY = Math.cos(lt * 58) * 7 * decay;
    zoom = lerp(1.09, 1.02, eo(p));
    rot = Math.sin(lt * 40) * 0.012 * decay;
  } else if (move === 'hook') {
    // Instant crisp Frame-0 settle with zero edge clipping
    zoom = 1 + 0.04 * (1 - eo(clamp(lt / 0.25))) + 0.03 * eio(p);
    camX = Math.sin(t * 1.4) * 2.5;
    camY = Math.cos(t * 1.1) * 2.0;
  } else {
    // Ken Burns drift + subtle handheld micro-drift
    zoom = 1 + (sh.zoom ?? 0.07) * eio(p);
    camX = (sh.panX || 0) * eio(p) + Math.sin(t * 1.6) * 2.0;
    camY = (sh.panY || 0) * eio(p) + Math.cos(t * 1.3) * 1.8;
    rot = (sh.tilt || 0) * Math.sin(p * Math.PI) + Math.sin(t * 0.9) * 0.002;
  }

  // Clamp pan within 8-10% safe viewport margin at peak zoom
  const maxPanX = 32;
  const maxPanY = 20;
  camX = clamp(camX, -maxPanX, maxPanX);
  camY = clamp(camY, -maxPanY, maxPanY);
  zoom = clamp(zoom, 0.96, 1.13);

  return { camX, camY, zoom, rot };
}

export function applyParallax(cam, depth = 1.0) {
  const cx = W / 2;
  const cy = H * 0.42;
  const lx = -cam.camX * depth;
  const ly = -cam.camY * depth;
  const ls = 1 + (cam.zoom - 1) * depth;
  const lr = cam.rot * depth;
  ctx.translate(cx + lx, cy + ly);
  ctx.rotate(lr);
  ctx.scale(ls, ls);
  ctx.translate(-cx, -cy);
}
