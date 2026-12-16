// The finished Short: the 3D world, plus captions, comic text, speed lines,
// an alarm flash, the end title and the soundtrack.
import React from 'react';
import { AbsoluteFill, Audio, continueRender, delayRender, interpolate, spring, staticFile, useCurrentFrame, useVideoConfig } from 'remotion';
import { ThreeStage } from './ThreeStage';
import { makeTinyHeroes } from './world/director';

// fonts are served from public/, so rendering needs no network
const fredoka = 'Fredoka';
const baloo = 'Baloo 2';
if (typeof document !== 'undefined') {
  const handle = delayRender('fonts');
  Promise.all([
    new FontFace(fredoka, `url(${staticFile('fonts/fredoka.woff2')})`, { weight: '300 700' }).load(),
    new FontFace(baloo, `url(${staticFile('fonts/baloo2.woff2')})`, { weight: '400 800' }).load(),
  ]).then((faces) => {
    faces.forEach((f) => document.fonts.add(f));
    continueRender(handle);
  });
}

// narration lines, with start times in seconds (the soundtrack uses the same)
export const LINES: { text: string; start: number; dur: number }[] = [
  { text: "The city's bravest heroes are still toddlers!", start: 0.3, dur: 2.38 },
  { text: 'When the alarm rings, they never hesitate!', start: 4.25, dur: 2.04 },
  { text: 'Sirens roar as the little crew races downtown!', start: 8.2, dur: 2.61 },
  { text: 'Courage was never about being big.', start: 12.2, dur: 1.79 },
  { text: 'Together, they turn fear into cheers!', start: 14.15, dur: 1.91 },
  { text: 'Because even the smallest hands can save the day!', start: 16.6, dur: 2.27 },
];
const HIGHLIGHT = new Set(['heroes', 'toddlers!', 'alarm', 'hesitate!', 'Sirens', 'roar', 'Courage', 'big.', 'Together,', 'cheers!', 'smallest', 'save', 'day!']);

const Captions: React.FC = () => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  const sec = frame / fps;
  const line = LINES.find((l) => sec >= l.start - 0.05 && sec < l.start + l.dur + 0.35);
  if (!line) return null;
  const words = line.text.split(' ');
  // words appear in step with the voice, weighted by length
  const weights = words.map((w) => 0.6 + w.length);
  const total = weights.reduce((a, b) => a + b, 0);
  let acc = 0;
  const starts = weights.map((w) => {
    const s = line.start + (acc / total) * line.dur * 0.92;
    acc += w;
    return s;
  });
  const out = interpolate(sec, [line.start + line.dur + 0.2, line.start + line.dur + 0.35], [1, 0], { extrapolateLeft: 'clamp', extrapolateRight: 'clamp' });
  return (
    <AbsoluteFill style={{ justifyContent: 'flex-start', alignItems: 'center', top: 1180 }}>
      <div style={{ width: 940, display: 'flex', flexWrap: 'wrap', justifyContent: 'center', gap: '6px 28px', opacity: out }}>
        {words.map((w, i) => {
          const local = (sec - starts[i]) * fps;
          if (local < 0) return <span key={i} style={{ visibility: 'hidden', fontSize: 84 }}>{w}</span>;
          const pop = spring({ frame: local, fps, config: { damping: 9, stiffness: 220, mass: 0.6 } });
          const hot = HIGHLIGHT.has(w);
          return (
            <span key={i} style={{
              fontFamily: fredoka, fontWeight: 700, fontSize: 84, lineHeight: 1.12,
              color: hot ? '#ffe14d' : '#ffffff',
              WebkitTextStroke: '14px #1d2a6b', paintOrder: 'stroke fill',
              textShadow: '0 8px 0 rgba(20,30,90,0.55)',
              transform: `scale(${0.4 + 0.6 * pop}) translateY(${(1 - pop) * 30}px)`,
              display: 'inline-block',
            }}>{w}</span>
          );
        })}
      </div>
    </AbsoluteFill>
  );
};

// red pulse at the edges while the alarm rings
const AlarmFlash: React.FC = () => {
  const frame = useCurrentFrame();
  if (frame < 120 || frame >= 180 + 30) return null;
  const pulse = 0.5 + 0.5 * Math.sin(frame * 0.95);
  const fade = frame >= 180 ? interpolate(frame, [180, 210], [1, 0]) : 1;
  return <AbsoluteFill style={{ background: `radial-gradient(ellipse at center, rgba(255,0,0,0) 45%, rgba(255,30,30,${0.55 * pulse * fade}) 100%)`, mixBlendMode: 'screen' }} />;
};

const RingRing: React.FC = () => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  const f = frame - 122;
  if (f < 0 || frame >= 180) return null;
  const words = [{ t: 'RING!', x: 120, y: 330, r: -12, d: 0 }, { t: 'RING!', x: 520, y: 520, r: 9, d: 12 }];
  return (
    <AbsoluteFill>
      {words.map((w, i) => {
        const p = spring({ frame: f - w.d, fps, config: { damping: 7, stiffness: 260, mass: 0.5 } });
        if (f < w.d) return null;
        const jitter = Math.sin(frame * 2.3 + i) * 6;
        return (
          <div key={i} style={{
            position: 'absolute', left: w.x, top: w.y, transform: `rotate(${w.r + jitter * 0.4}deg) scale(${p})`,
            fontFamily: baloo, fontWeight: 800, fontSize: 190, color: '#ffe14d',
            WebkitTextStroke: '20px #d1121b', paintOrder: 'stroke fill', textShadow: '0 14px 0 #7a0a10',
          }}>{w.t}</div>
        );
      })}
    </AbsoluteFill>
  );
};

// streaks rushing past during the tracking shot
const SpeedLines: React.FC = () => {
  const frame = useCurrentFrame();
  if (frame < 300 || frame >= 360) return null;
  const lines = Array.from({ length: 16 }, (_, i) => {
    const y = ((i * 397) % 1700) + 80;
    const len = 260 + ((i * 131) % 300);
    const x = 1080 - (((frame - 300) * (70 + (i % 5) * 18) + i * 211) % (1080 + len + 400));
    return <div key={i} style={{ position: 'absolute', top: y, left: x, width: len, height: 6 + (i % 3) * 3, borderRadius: 6, background: 'rgba(255,255,255,0.55)' }} />;
  });
  return <AbsoluteFill style={{ mixBlendMode: 'screen' }}>{lines}</AbsoluteFill>;
};

const EndTitle: React.FC = () => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  const f = frame - 548;
  if (f < 0) return null;
  const p = spring({ frame: f, fps, config: { damping: 8, stiffness: 160, mass: 0.7 } });
  const letters = 'TINY HEROES'.split('');
  const cols = ['#ff4d4d', '#ff9a3c', '#ffe14d', '#5fd17a', '', '#4db8ff', '#a77bff', '#ff6b8b', '#ffe14d', '#5fd17a', '#ff9a3c'];
  return (
    <AbsoluteFill style={{ alignItems: 'center', top: 300 }}>
      <div style={{ transform: `scale(${p}) rotate(${(1 - p) * -8}deg)`, display: 'flex' }}>
        {letters.map((c, i) => (
          <span key={i} style={{
            fontFamily: baloo, fontWeight: 800, fontSize: 150, color: cols[i] || '#fff', width: c === ' ' ? 40 : undefined,
            WebkitTextStroke: '18px #ffffff', paintOrder: 'stroke fill', textShadow: '0 12px 0 rgba(40,30,90,0.45)',
            display: 'inline-block', transform: `translateY(${Math.sin(frame * 0.25 + i * 0.7) * 8}px)`,
          }}>{c}</span>
        ))}
      </div>
    </AbsoluteFill>
  );
};

// a quick white blink on the cut into each new shot
const CutFlash: React.FC = () => {
  const frame = useCurrentFrame();
  const f = frame % 60;
  if (frame < 60 || f > 3) return null;
  return <AbsoluteFill style={{ background: '#ffffff', opacity: interpolate(f, [0, 3], [0.35, 0]) }} />;
};

export const TinyHeroes: React.FC = () => (
  <AbsoluteFill style={{ backgroundColor: '#000' }}>
    <ThreeStage makeDirector={makeTinyHeroes} />
    <AlarmFlash />
    <SpeedLines />
    <CutFlash />
    <RingRing />
    <EndTitle />
    <Captions />
    <Audio src={staticFile('soundtrack.wav')} />
  </AbsoluteFill>
);
