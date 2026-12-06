export { VectorMGPipeline } from './vector-mg';
export { HostOverlayPipeline } from './host-overlay';
export { ThreeDPipeline } from './three-d-animation';

export type PipelineType = 'vector-mg' | 'host-overlay' | 'three-d-animation';

export interface UnifiedPipelineConfig {
  pipeline: PipelineType;
  videoId: string;
  beats: any[];
  fps?: number;
  width?: number;
  height?: number;
  grade?: string;
  look?: 'lite' | 'full';
  outputDir?: string;
  hostVideoPath?: string;
  hostAudioPath?: string;
}

export async function runUnifiedPipeline(config: UnifiedPipelineConfig): Promise<string> {
  switch (config.pipeline) {
    case 'vector-mg': {
      const { VectorMGPipeline } = await import('./vector-mg');
      return VectorMGPipeline.run({
        videoId: config.videoId,
        beats: config.beats,
        fps: config.fps,
        width: config.width,
        height: config.height,
        grade: config.grade as any,
        outputDir: config.outputDir,
      });
    }
    case 'host-overlay': {
      const { HostOverlayPipeline } = await import('./host-overlay');
      return HostOverlayPipeline.run({
        videoId: config.videoId,
        beats: config.beats,
        fps: config.fps,
        width: config.width,
        height: config.height,
        grade: config.grade as any,
        outputDir: config.outputDir,
        hostVideoPath: config.hostVideoPath!,
        hostAudioPath: config.hostAudioPath!,
      });
    }
    case 'three-d-animation': {
      const { ThreeDPipeline } = await import('./three-d-animation');
      return ThreeDPipeline.run({
        videoId: config.videoId,
        beats: config.beats,
        fps: config.fps,
        width: config.width,
        height: config.height,
        grade: config.grade as any,
        look: config.look,
        outputDir: config.outputDir,
      });
    }
    default:
      throw new Error(`Unknown pipeline: ${config.pipeline}`);
  }
}

export const PipelineFactory = {
  vectorMG: () => import('./vector-mg').then(m => m.VectorMGPipeline),
  hostOverlay: () => import('./host-overlay').then(m => m.HostOverlayPipeline),
  threeDAnimation: () => import('./three-d-animation').then(m => m.ThreeDPipeline),
};

export default {
  run: runUnifiedPipeline,
  factory: PipelineFactory,
};