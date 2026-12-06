import type { Beat, ProceduralCameraState } from './types';

export function ProceduralCamera({ beats, width, height }: { beats: Beat[]; width: number; height: number }): ProceduralCameraState {
  const currentBeat = beats.find(b => b.camera.startFrame <= 0 && b.camera.startFrame + b.camera.durationFrames >= 0) || beats[0];
  const cam = currentBeat.camera;

  const baseScale = 1;
  const maxParallax = Math.max(width, height) * 0.15;

  let scale = baseScale;
  let translateX = 0;
  let translateY = 0;
  let rotation = 0;

  const progress = Math.min(1, Math.max(0, 0 / cam.durationFrames));
  const easedProgress = easeInOutCubic(progress);

  switch (cam.move) {
    case 'push_in':
      scale = baseScale * (1 + cam.intensity * easedProgress);
      break;
    case 'pull_out':
      scale = baseScale * (1 - cam.intensity * 0.5 * easedProgress);
      break;
    case 'pan_left':
      translateX = -maxParallax * cam.parallax * easedProgress;
      break;
    case 'pan_right':
      translateX = maxParallax * cam.parallax * easedProgress;
      break;
    case 'tilt_up':
      translateY = -maxParallax * cam.parallax * easedProgress;
      break;
    case 'tilt_down':
      translateY = maxParallax * cam.parallax * easedProgress;
      break;
    case 'dolly':
      scale = baseScale * (1 + cam.intensity * 0.3 * easedProgress);
      translateX = (cam.side === 'left' ? -1 : 1) * maxParallax * 0.5 * cam.parallax * easedProgress;
      break;
    case 'static':
    default:
      break;
  }

  if (cam.side === 'left') {
    translateX -= width * 0.05;
  } else if (cam.side === 'right') {
    translateX += width * 0.05;
  }

  if (cam.composition === 'CU' || cam.composition === 'ECU') {
    scale *= 1.5;
  } else if (cam.composition === 'WS') {
    scale *= 0.7;
  }

  return { scale, translateX, translateY, rotation };
}

export function getCameraKeyframes(beats: Beat[]): ProceduralCameraState[] {
  return beats.map(beat => {
    const cam = beat.camera;
    const states: ProceduralCameraState[] = [];

    for (let frame = 0; frame <= cam.durationFrames; frame += Math.max(1, Math.floor(cam.durationFrames / 10))) {
      const progress = frame / cam.durationFrames;
      const easedProgress = easeInOutCubic(progress);

      let scale = 1;
      let translateX = 0;
      let translateY = 0;
      let rotation = 0;

      switch (cam.move) {
        case 'push_in':
          scale = 1 + cam.intensity * easedProgress;
          break;
        case 'pull_out':
          scale = 1 - cam.intensity * 0.5 * easedProgress;
          break;
        case 'pan_left':
          translateX = -100 * cam.parallax * easedProgress;
          break;
        case 'pan_right':
          translateX = 100 * cam.parallax * easedProgress;
          break;
        case 'tilt_up':
          translateY = -100 * cam.parallax * easedProgress;
          break;
        case 'tilt_down':
          translateY = 100 * cam.parallax * easedProgress;
          break;
        case 'dolly':
          scale = 1 + cam.intensity * 0.3 * easedProgress;
          translateX = (cam.side === 'left' ? -1 : 1) * 50 * cam.parallax * easedProgress;
          break;
      }

      if (cam.side === 'left') translateX -= 50;
      if (cam.side === 'right') translateX += 50;

      if (cam.composition === 'CU' || cam.composition === 'ECU') scale *= 1.5;
      if (cam.composition === 'WS') scale *= 0.7;

      states.push({ scale, translateX, translateY, rotation });
    }

    return states[Math.floor(states.length / 2)];
  });
}

function easeInOutCubic(t: number): number {
  return t < 0.5 ? 4 * t * t * t : 1 - Math.pow(-2 * t + 2, 3) / 2;
}

export function generateParallaxLayers(beats: Beat[], layerCount: number = 3) {
  return beats.map(beat => ({
    beatIndex: beat.index,
    layers: Array.from({ length: layerCount }, (_, i) => ({
      depth: i / (layerCount - 1),
      parallaxFactor: 0.2 + (i / (layerCount - 1)) * 0.8,
      move: beat.camera.move,
      intensity: beat.camera.intensity * (0.3 + i * 0.2),
    })),
  }));
}