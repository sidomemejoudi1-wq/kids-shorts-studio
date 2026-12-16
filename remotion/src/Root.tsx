import React from 'react';
import { Composition } from 'remotion';
import { Probe } from './Probe';
import { TinyHeroes } from './Video';
import { TOTAL_FRAMES, FPS } from './world/layout';

export const RemotionRoot: React.FC = () => (
  <>
    <Composition id="TinyHeroes" component={TinyHeroes} durationInFrames={TOTAL_FRAMES} fps={FPS} width={1080} height={1920} />
    <Composition id="Probe" component={Probe} durationInFrames={30} fps={30} width={1080} height={1920} />
  </>
);
