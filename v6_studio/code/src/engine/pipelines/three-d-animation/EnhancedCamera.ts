import type { ThreeDBeat, CameraState } from './types';

export function EnhancedCamera({ beats, width, height }: { beats: ThreeDBeat[]; width: number; height: number }): CameraState {
  const currentBeat = beats.find(b => b.camera.startFrame <= 0 && b.camera.startFrame + b.camera.durationFrames >= 0) || beats[0];
  const cam = currentBeat.camera;

  const aspect = width / height;
  const baseFov = 50;
  const baseDistance = 8;

  let position: [number, number, number] = [0, 1.6, baseDistance];
  let rotation: [number, number, number] = [0, 0, 0];
  let fov = baseFov;

  const progress = Math.min(1, Math.max(0, 0 / cam.durationFrames));
  const easedProgress = easeInOutCubic(progress);

  const orbitCenter = cam.orbitCenter || [0, 1.6, 0];
  const orbitRadius = cam.orbitRadius || baseDistance;
  const orbitAngle = (cam.orbitSpeed || 0.5) * Math.PI * 2 * progress;

  switch (cam.move) {
    case 'push_in':
      position = [
        orbitCenter[0] + Math.sin(orbitAngle) * orbitRadius * (1 - cam.intensity * 0.5 * easedProgress),
        orbitCenter[1],
        orbitCenter[2] + Math.cos(orbitAngle) * orbitRadius * (1 - cam.intensity * 0.5 * easedProgress),
      ];
      rotation = [0, -orbitAngle + Math.PI, 0];
      break;
    case 'pull_out':
      position = [
        orbitCenter[0] + Math.sin(orbitAngle) * orbitRadius * (1 + cam.intensity * 0.3 * easedProgress),
        orbitCenter[1],
        orbitCenter[2] + Math.cos(orbitAngle) * orbitRadius * (1 + cam.intensity * 0.3 * easedProgress),
      ];
      rotation = [0, -orbitAngle + Math.PI, 0];
      break;
    case 'orbit':
      position = [
        orbitCenter[0] + Math.sin(orbitAngle) * orbitRadius,
        orbitCenter[1] + cam.intensity * 0.5 * Math.sin(progress * Math.PI),
        orbitCenter[2] + Math.cos(orbitAngle) * orbitRadius,
      ];
      rotation = [-cam.intensity * 0.1 * Math.sin(progress * Math.PI), -orbitAngle + Math.PI, 0];
      break;
    case 'crane':
      position = [
        orbitCenter[0] + Math.sin(orbitAngle) * orbitRadius,
        orbitCenter[1] + cam.intensity * 3 * easedProgress,
        orbitCenter[2] + Math.cos(orbitAngle) * orbitRadius,
      ];
      rotation = [-cam.intensity * 0.2 * easedProgress, -orbitAngle + Math.PI, 0];
      break;
    case 'dolly':
      position = [
        orbitCenter[0] + Math.sin(orbitAngle) * orbitRadius + (cam.side === 'left' ? -1 : 1) * cam.intensity * 2 * easedProgress,
        orbitCenter[1],
        orbitCenter[2] + Math.cos(orbitAngle) * orbitRadius,
      ];
      rotation = [0, -orbitAngle + Math.PI, 0];
      break;
    case 'pan_left':
      rotation = [0, -orbitAngle + Math.PI + cam.intensity * 0.3 * easedProgress, 0];
      break;
    case 'pan_right':
      rotation = [0, -orbitAngle + Math.PI - cam.intensity * 0.3 * easedProgress, 0];
      break;
    case 'tilt_up':
      rotation = [-cam.intensity * 0.2 * easedProgress, -orbitAngle + Math.PI, 0];
      break;
    case 'tilt_down':
      rotation = [cam.intensity * 0.2 * easedProgress, -orbitAngle + Math.PI, 0];
      break;
    case 'static':
    default:
      position = [
        orbitCenter[0] + Math.sin(orbitAngle) * orbitRadius,
        orbitCenter[1],
        orbitCenter[2] + Math.cos(orbitAngle) * orbitRadius,
      ];
      rotation = [0, -orbitAngle + Math.PI, 0];
      break;
  }

  if (cam.composition === 'CU' || cam.composition === 'ECU') {
    fov = baseFov * 0.6;
  } else if (cam.composition === 'WS') {
    fov = baseFov * 1.3;
  } else if (cam.composition === 'OVER_SHOULDER') {
    position = [
      position[0] + 1.5,
      position[1] - 0.3,
      position[2],
    ];
    rotation = [rotation[0], rotation[1] - 0.3, rotation[2]];
  }

  if (cam.side === 'left') {
    position[0] -= 1;
  } else if (cam.side === 'right') {
    position[0] += 1;
  }

  return { position, rotation, fov };
}

export function getEnhancedCameraKeyframes(beats: ThreeDBeat[]): CameraState[] {
  return beats.map(beat => {
    const cam = beat.camera;
    const states: CameraState[] = [];

    for (let frame = 0; frame <= cam.durationFrames; frame += Math.max(1, Math.floor(cam.durationFrames / 20))) {
      const progress = frame / cam.durationFrames;
      const easedProgress = easeInOutCubic(progress);

      const orbitCenter = cam.orbitCenter || [0, 1.6, 0];
      const orbitRadius = cam.orbitRadius || 8;
      const orbitAngle = (cam.orbitSpeed || 0.5) * Math.PI * 2 * progress;

      let position: [number, number, number] = [0, 1.6, 8];
      let rotation: [number, number, number] = [0, 0, 0];
      let fov = 50;

      switch (cam.move) {
        case 'push_in':
          position = [
            orbitCenter[0] + Math.sin(orbitAngle) * orbitRadius * (1 - cam.intensity * 0.5 * easedProgress),
            orbitCenter[1],
            orbitCenter[2] + Math.cos(orbitAngle) * orbitRadius * (1 - cam.intensity * 0.5 * easedProgress),
          ];
          rotation = [0, -orbitAngle + Math.PI, 0];
          break;
        case 'pull_out':
          position = [
            orbitCenter[0] + Math.sin(orbitAngle) * orbitRadius * (1 + cam.intensity * 0.3 * easedProgress),
            orbitCenter[1],
            orbitCenter[2] + Math.cos(orbitAngle) * orbitRadius * (1 + cam.intensity * 0.3 * easedProgress),
          ];
          rotation = [0, -orbitAngle + Math.PI, 0];
          break;
        case 'orbit':
          position = [
            orbitCenter[0] + Math.sin(orbitAngle) * orbitRadius,
            orbitCenter[1] + cam.intensity * 0.5 * Math.sin(progress * Math.PI),
            orbitCenter[2] + Math.cos(orbitAngle) * orbitRadius,
          ];
          rotation = [-cam.intensity * 0.1 * Math.sin(progress * Math.PI), -orbitAngle + Math.PI, 0];
          break;
        case 'crane':
          position = [
            orbitCenter[0] + Math.sin(orbitAngle) * orbitRadius,
            orbitCenter[1] + cam.intensity * 3 * easedProgress,
            orbitCenter[2] + Math.cos(orbitAngle) * orbitRadius,
          ];
          rotation = [-cam.intensity * 0.2 * easedProgress, -orbitAngle + Math.PI, 0];
          break;
        case 'dolly':
          position = [
            orbitCenter[0] + Math.sin(orbitAngle) * orbitRadius + (cam.side === 'left' ? -1 : 1) * cam.intensity * 2 * easedProgress,
            orbitCenter[1],
            orbitCenter[2] + Math.cos(orbitAngle) * orbitRadius,
          ];
          rotation = [0, -orbitAngle + Math.PI, 0];
          break;
        default:
          position = [
            orbitCenter[0] + Math.sin(orbitAngle) * orbitRadius,
            orbitCenter[1],
            orbitCenter[2] + Math.cos(orbitAngle) * orbitRadius,
          ];
          rotation = [0, -orbitAngle + Math.PI, 0];
      }

      if (cam.composition === 'CU' || cam.composition === 'ECU') fov = 30;
      if (cam.composition === 'WS') fov = 65;
      if (cam.composition === 'OVER_SHOULDER') { position[0] += 1.5; position[1] -= 0.3; rotation[1] -= 0.3; }

      if (cam.side === 'left') position[0] -= 1;
      if (cam.side === 'right') position[0] += 1;

      states.push({ position, rotation, fov });
    }

    return states[Math.floor(states.length / 2)];
  });
}

function easeInOutCubic(t: number): number {
  return t < 0.5 ? 4 * t * t * t : 1 - Math.pow(-2 * t + 2, 3) / 2;
}

export function generateCompositionChanges(beats: ThreeDBeat[]): { beatIndex: number; composition: string; duration: number }[] {
  return beats.map(beat => ({
    beatIndex: beat.index,
    composition: beat.camera.composition,
    duration: beat.camera.durationFrames,
  }));
}