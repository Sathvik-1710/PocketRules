import { Composition } from 'remotion';
import { VectorScene } from './VectorScene';

export const VectorMGCore = () => (
  <>
    <Composition
      id="VectorMG"
      component={VectorScene}
      durationInFrames={1740}
      fps={30}
      width={1080}
      height={1920}
      defaultProps={{
        beats: [],
        durationInFrames: 1740,
        fps: 30,
        width: 1080,
        height: 1920,
        grade: 'saturated_flat_vector_palette',
      }}
    />
    <Composition
      id="VectorMGPreview"
      component={VectorScene}
      durationInFrames={1740}
      fps={30}
      width={540}
      height={960}
      defaultProps={{
        beats: [],
        durationInFrames: 1740,
        fps: 30,
        width: 540,
        height: 960,
        grade: 'saturated_flat_vector_palette',
      }}
    />
  </>
);