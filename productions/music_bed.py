#!/usr/bin/env python3
"""A gentle 45 s music bed (numpy only): soft pad chords, music-box notes and a light pulse.
Usage: python3 music_bed.py out.wav [warm|sparkle]"""
import sys, wave
import numpy as np

SR, DUR = 44100, 45.0
out, mood = sys.argv[1], (sys.argv[2] if len(sys.argv) > 2 else 'warm')
N = int(SR * DUR)
t = np.arange(N) / SR
mix = np.zeros(N)
hz = lambda m: 440 * 2 ** ((m - 69) / 12)
# I-vi-IV-V in F (warm) or D (sparkle), two seconds per chord
root = 53 if mood == 'warm' else 50
prog = [[0, 4, 7], [9, 12, 16], [5, 9, 12], [7, 11, 14]]
bar = 3.0
for k in range(int(DUR / bar) + 1):
    ch = prog[k % 4]
    a, b = int(k * bar * SR), min(N, int((k + 1) * bar * SR + 0.4 * SR))
    tt = np.arange(b - a) / SR
    env = np.minimum(1, tt / 0.5) * np.minimum(1, (len(tt) / SR - tt) / 0.5)
    for n in ch:
        f = hz(root + 12 + n)
        mix[a:b] += 0.05 * env * (np.sin(2 * np.pi * f * tt) + 0.3 * np.sin(2 * np.pi * 2 * f * tt + 0.5) + 0.15 * np.sin(2 * np.pi * 1.003 * f * tt))
    mix[a:b] += 0.06 * env * np.sin(2 * np.pi * hz(root - 12 + ch[0]) * tt)
    # music box arpeggio
    for j, n in enumerate(ch * 2):
        s = a + int(j * bar / 6 * SR)
        L = min(int(1.2 * SR), N - s)
        if L <= 0: continue
        tb = np.arange(L) / SR
        f = hz(root + 24 + n + (12 if mood == 'sparkle' and j >= 3 else 0))
        mix[s:s + L] += 0.035 * np.exp(-tb * 4) * (np.sin(2 * np.pi * f * tb) + 0.3 * np.sin(2 * np.pi * 3 * f * tb) * np.exp(-tb * 10))
# soft pulse (light shaker) on the beat
beat = 0.5
for k in range(int(DUR / beat)):
    s = int(k * beat * SR); L = int(0.05 * SR)
    noise = np.random.default_rng(k).standard_normal(L)
    mix[s:s + L] += 0.012 * noise * np.exp(-np.arange(L) / SR * 80)
fade = np.ones(N); fade[:int(SR)] = np.linspace(0, 1, int(SR)); fade[-int(2 * SR):] = np.linspace(1, 0, int(2 * SR))
mix *= fade
mix /= np.abs(mix).max() / 0.7
st = np.stack([mix, np.roll(mix, 300)], 1)
with wave.open(out, 'wb') as w:
    w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR)
    w.writeframes((st * 32767).astype('<i2').tobytes())
