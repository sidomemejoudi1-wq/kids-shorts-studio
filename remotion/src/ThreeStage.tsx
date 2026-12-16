import React, { useLayoutEffect, useRef } from 'react';
import { AbsoluteFill, useCurrentFrame, useVideoConfig } from 'remotion';
import { Stage, Director } from './world/stage';

// Draws the 3D world for the current frame onto a canvas. The stage and the
// world are built once per browser tab and reused for every frame.
export const ThreeStage: React.FC<{ makeDirector: (stage: Stage) => Director }> = ({ makeDirector }) => {
  const frame = useCurrentFrame();
  const { width, height } = useVideoConfig();
  const canvasRef = useRef<HTMLCanvasElement>(null);
  const state = useRef<{ stage: Stage; director: Director } | null>(null);

  useLayoutEffect(() => {
    if (!state.current) {
      const stage = new Stage(canvasRef.current!, width, height);
      state.current = { stage, director: makeDirector(stage) };
    }
    const { stage, director } = state.current;
    director.apply(frame, stage);
    stage.render();
  }, [frame, width, height, makeDirector]);

  return (
    <AbsoluteFill>
      <canvas ref={canvasRef} width={width} height={height} style={{ width: '100%', height: '100%' }} />
    </AbsoluteFill>
  );
};
