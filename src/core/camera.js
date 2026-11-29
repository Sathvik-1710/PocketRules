// Virtual 2D Camera Rig (Fix A: Continuous single-scene camera glide)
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

  // Continuous global-time camera motion: zero snap/jump across beat boundaries
  const seed = sh.seed || 0;
  let zoom = 1.02 + Math.sin(t * 0.38 + seed * 0.1) * 0.025 + Math.min(0.035, t * 0.0009);
  let camX = Math.sin(t * 0.42 + seed * 0.2) * 14 + Math.sin(t * 1.35) * 2.0;
  let camY = Math.cos(t * 0.34 + seed * 0.15) * 8 + Math.cos(t * 1.1) * 1.5;
  let rot = Math.sin(t * 0.28) * 0.004;

  // Impact emphasis ONLY on head-fake twist or stamp slam (decays smoothly back to continuous glide)
  if ((sh.camMove || '') === 'shake' && lt < 0.40) {
    const decay = Math.exp(-lt * 7.5);
    camX += Math.sin(lt * 68) * 9 * decay;
    camY += Math.cos(lt * 54) * 6 * decay;
    zoom += 0.035 * decay;
    rot += Math.sin(lt * 38) * 0.010 * decay;
  }

  // Clamp pan within 8-10% safe viewport margin at peak zoom
  camX = clamp(camX, -30, 30);
  camY = clamp(camY, -18, 18);
  zoom = clamp(zoom, 0.98, 1.11);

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
