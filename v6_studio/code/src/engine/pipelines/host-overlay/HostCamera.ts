import type { HostBeat, HostCameraState } from './types';

export function HostCamera({ beats, width, height }: { beats: HostBeat[]; width: number; height: number }): HostCameraState {
  const currentBeat = beats.find(b => b.camera.startFrame <= 0 && b.camera.startFrame + b.camera.durationFrames >= 0) || beats[0];
  const cam = currentBeat.camera;

  const baseScale = 1;
  const maxParallax = Math.max(width, height) * 0.08;

  let scale = baseScale;
  let translateX = 0;
  let translateY = 0;
  let rotation = 0;

  const progress = Math.min(1, Math.max(0, 0 / cam.durationFrames));
  const easedProgress = easeInOutCubic(progress);

  switch (cam.move) {
    case 'push_in':
      scale = baseScale * (1 + cam.intensity * 0.4 * easedProgress);
      break;
    case 'pull_out':
      scale = baseScale * (1 - cam.intensity * 0.3 * easedProgress);
      break;
    case 'pan_left':
      translateX = -maxParallax * cam.intensity * easedProgress;
      break;
    case 'pan_right':
      translateX = maxParallax * cam.intensity * easedProgress;
      break;
    case 'tilt_up':
      translateY = -maxParallax * cam.intensity * easedProgress;
      break;
    case 'tilt_down':
      translateY = maxParallax * cam.intensity * easedProgress;
      break;
    case 'dolly':
      scale = baseScale * (1 + cam.intensity * 0.2 * easedProgress);
      translateX = maxParallax * 0.5 * cam.intensity * easedProgress;
      break;
    case 'shake':
      rotation = Math.sin(progress * Math.PI * 8) * cam.intensity * 2;
      break;
    case 'static':
    default:
      break;
  }

  if (cam.composition === 'CU' || cam.composition === 'ECU') {
    scale *= 1.4;
  } else if (cam.composition === 'OVER_SHOULDER') {
    scale *= 1.2;
    translateX += width * 0.1;
  } else if (cam.composition === 'WS') {
    scale *= 0.8;
  }

  if (cam.focusTarget === 'overlay') {
    translateX += width * 0.05;
  } else if (cam.focusTarget === 'code') {
    translateX -= width * 0.05;
  } else if (cam.focusTarget === 'split') {
    scale *= 0.9;
  }

  return { scale, translateX, translateY, rotation };
}

export function getHostCameraKeyframes(beats: HostBeat[]): HostCameraState[] {
  return beats.map(beat => {
    const cam = beat.camera;
    const states: HostCameraState[] = [];

    for (let frame = 0; frame <= cam.durationFrames; frame += Math.max(1, Math.floor(cam.durationFrames / 15))) {
      const progress = frame / cam.durationFrames;
      const easedProgress = easeInOutCubic(progress);

      let scale = 1;
      let translateX = 0;
      let translateY = 0;
      let rotation = 0;

      switch (cam.move) {
        case 'push_in':
          scale = 1 + cam.intensity * 0.4 * easedProgress;
          break;
        case 'pull_out':
          scale = 1 - cam.intensity * 0.3 * easedProgress;
          break;
        case 'pan_left':
          translateX = -80 * cam.intensity * easedProgress;
          break;
        case 'pan_right':
          translateX = 80 * cam.intensity * easedProgress;
          break;
        case 'tilt_up':
          translateY = -80 * cam.intensity * easedProgress;
          break;
        case 'tilt_down':
          translateY = 80 * cam.intensity * easedProgress;
          break;
        case 'dolly':
          scale = 1 + cam.intensity * 0.2 * easedProgress;
          translateX = 40 * cam.intensity * easedProgress;
          break;
        case 'shake':
          rotation = Math.sin(progress * Math.PI * 8) * cam.intensity * 2;
          break;
      }

      if (cam.composition === 'CU' || cam.composition === 'ECU') scale *= 1.4;
      if (cam.composition === 'OVER_SHOULDER') { scale *= 1.2; translateX += 50; }
      if (cam.composition === 'WS') scale *= 0.8;

      if (cam.focusTarget === 'overlay') translateX += 40;
      if (cam.focusTarget === 'code') translateX -= 40;
      if (cam.focusTarget === 'split') scale *= 0.9;

      states.push({ scale, translateX, translateY, rotation });
    }

    return states[Math.floor(states.length / 2)];
  });
}

function easeInOutCubic(t: number): number {
  return t < 0.5 ? 4 * t * t * t : 1 - Math.pow(-2 * t + 2, 3) / 2;
}

export function generateHostParallax(beats: HostBeat[], layerCount: number = 2) {
  return beats.map(beat => ({
    beatIndex: beat.index,
    layers: Array.from({ length: layerCount }, (_, i) => ({
      depth: i / Math.max(1, layerCount - 1),
      parallaxFactor: 0.1 + (i / Math.max(1, layerCount - 1)) * 0.3,
      move: beat.camera.move,
      intensity: beat.camera.intensity * (0.2 + i * 0.15),
    })),
  }));
}