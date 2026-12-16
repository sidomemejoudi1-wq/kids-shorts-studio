# Builds public/soundtrack.wav: an upbeat heroic score, sound effects on the
# cuts and the action, and the child narration, all synthesized here.
import json, subprocess, sys
import numpy as np
from scipy.signal import butter, sosfilt

SR = 44100
DUR = 20.0
N = int(SR * DUR)
rng = np.random.default_rng(7)
ROOT = sys.argv[1] if len(sys.argv) > 1 else '.'
VOICE_DIR = sys.argv[2] if len(sys.argv) > 2 else '../tts/out'

music = np.zeros((N, 2))
sfx = np.zeros((N, 2))
voice = np.zeros(N)

def t_(d): return np.arange(int(d * SR)) / SR
def hz(m): return 440.0 * 2 ** ((m - 69) / 12)
def lp(x, f, o=2): return sosfilt(butter(o, f, 'low', fs=SR, output='sos'), x, axis=0)
def hp(x, f, o=2): return sosfilt(butter(o, f, 'high', fs=SR, output='sos'), x, axis=0)
def bp(x, a, b, o=2): return sosfilt(butter(o, [a, b], 'band', fs=SR, output='sos'), x, axis=0)

def add(bus, start, sig, gain=1.0, pan=0.0):
    i = int(start * SR)
    if i >= N: return
    if sig.ndim == 1:
        l, r = np.sqrt(0.5 * (1 - pan)), np.sqrt(0.5 * (1 + pan))
        sig = np.stack([sig * l, sig * r], 1) * np.sqrt(2)
    j = min(N, i + len(sig))
    bus[i:j] += sig[: j - i] * gain

def env(n, a, d, s=0.0, r=0.0, total=None):
    a, d, r = int(a * SR), int(d * SR), int(r * SR)
    total = n if total is None else total
    e = np.full(total, float(s))
    e[:a] = np.linspace(0, 1, a, endpoint=False) if a else e[:a]
    e[a:a + d] = np.linspace(1, s, len(e[a:a + d]))
    if r: e[-r:] *= np.linspace(1, 0, r)
    return e

def saw(f, d, detune=(0,)):
    t = t_(d)
    return sum(2 * ((t * f * (1 + c)) % 1) - 1 for c in detune) / len(detune)

# ------------------------------------------------------------------ instruments
def pad(notes, d, gain=0.12):
    x = sum(saw(hz(m), d, (-0.004, 0, 0.005)) for m in notes)
    x = lp(x, 1800)
    return x * env(len(x), 0.35, 0.1, 1.0, 0.4) * gain

def stab(notes, d=0.32, gain=0.16, cutoff=2600):
    x = sum(saw(hz(m), d, (-0.006, 0.006)) for m in notes)
    x = lp(x, cutoff)
    return x * env(len(x), 0.005, d * 0.8, 0.25, 0.05) * gain

def bass(m, d=0.22, gain=0.32):
    t = t_(d)
    x = np.sign(np.sin(2 * np.pi * hz(m) * t)) * 0.6 + np.sin(2 * np.pi * hz(m) * t)
    return lp(x, 700) * env(len(t), 0.004, d * 0.7, 0.3, 0.03) * gain

def lead(m, d, gain=0.11):
    t = t_(d)
    vib = 1 + 0.006 * np.sin(2 * np.pi * 5.5 * t) * np.clip(t * 4, 0, 1)
    ph = np.cumsum(hz(m) * vib) / SR
    x = (np.where((ph % 1) < 0.3, 1.0, -1.0) * 0.5 + (2 * (ph % 1) - 1) * 0.5)
    return lp(x, 3200) * env(len(t), 0.01, 0.1, 0.75, 0.06) * gain

def bellnote(m, d=0.9, gain=0.12):
    t = t_(d)
    f = hz(m)
    x = np.sin(2 * np.pi * f * t) + 0.35 * np.sin(2 * np.pi * f * 2.01 * t) * np.exp(-t * 8) + 0.2 * np.sin(2 * np.pi * f * 3.0 * t) * np.exp(-t * 12)
    return x * np.exp(-t * 4.5) * gain

def kick(gain=0.7):
    t = t_(0.35)
    f = 50 + 110 * np.exp(-t * 30)
    return np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t * 9) * gain

def snare(gain=0.35):
    t = t_(0.25)
    n = bp(rng.standard_normal(len(t)), 900, 7000)
    return (n * 0.8 + 0.5 * np.sin(2 * np.pi * 190 * t)) * np.exp(-t * 18) * gain

def hat(gain=0.09, d=0.06):
    t = t_(d)
    return hp(rng.standard_normal(len(t)), 7000) * np.exp(-t * 60) * gain

def crash(gain=0.25, d=2.2):
    t = t_(d)
    return hp(rng.standard_normal(len(t)), 4000) * np.exp(-t * 2.2) * gain

# ------------------------------------------------------------------ score
BEAT = 0.5
C, Dm, Em, F, G, Am = [48, 52, 55], [50, 53, 57], [52, 55, 59], [53, 57, 60], [55, 59, 62], [57, 60, 64]
up = lambda ch, k=12: [n + k for n in ch]

# 0-4 s: soft sunrise: warm pad and a music-box arpeggio, birds
for start, ch in [(0, C), (2, F), (3, G)]:
    add(music, start, pad(up(ch), 2.2 if start == 0 else 1.1, 0.07))
arp = [72, 76, 79, 84, 79, 76, 77, 81, 84, 89, 84, 81, 79, 83, 86, 91]
for i, m in enumerate(arp):
    add(music, i * 0.25, bellnote(m, 0.8, 0.07), pan=0.3 * np.sin(i))
for i in range(8):                      # light hats creeping in during the aerial
    add(music, 2 + i * 0.25, hat(0.03 + 0.004 * i))

# 4-6 s: the alarm: tense stabs, everything stops for the bell
for i, ch in enumerate([Am, Am, Am, Am]):
    add(music, 4 + i * BEAT, stab(up(ch), 0.22, 0.13, 1800))
for i in range(8):                      # snare roll into the wake-up
    add(music, 5.5 + i * 0.0625, snare(0.12 + i * 0.03))

# 6-16 s: full heroic groove
prog = [(6, Am), (7, F), (8, C), (9, G), (10, Am), (11, F), (12, C), (13, G), (14, F), (15, G)]
for start, ch in prog:
    for b in range(2):
        tb = start + b * BEAT
        add(music, tb, stab(up(ch), 0.3, 0.12))
        add(music, tb + 0.25, stab(up(ch), 0.15, 0.07))
    for k in range(4):
        add(music, start + k * 0.25, bass(ch[0] - 12 + (12 if k % 2 else 0)))
    add(music, start, pad(up(ch), 1.0, 0.045))
for k in range(int((16 - 6) / BEAT)):
    tb = 6 + k * BEAT
    add(music, tb, kick(0.65 if tb >= 8 else 0.45))
    if k % 2 == 1: add(music, tb, snare(0.3))
    add(music, tb + 0.25, hat(0.07), pan=0.25)
    add(music, tb, hat(0.045), pan=-0.25)
add(music, 8.0, crash(0.18))
add(music, 14.0, crash(0.14))
# heroic lead: a rising call and answer
melody = [
    (8.0, 72, 0.25), (8.25, 74, 0.25), (8.5, 76, 0.5), (9.0, 79, 0.75), (9.75, 76, 0.25),
    (10.0, 77, 0.25), (10.25, 76, 0.25), (10.5, 72, 0.5), (11.0, 77, 0.5), (11.5, 81, 0.5),
    (12.0, 79, 0.5), (12.5, 76, 0.25), (12.75, 79, 0.25), (13.0, 83, 0.5), (13.5, 79, 0.5),
    (14.0, 81, 0.5), (14.5, 84, 0.5), (15.0, 83, 0.25), (15.25, 84, 0.25), (15.5, 86, 0.5),
]
for s, m, d in melody:
    add(music, s, lead(m, d * 0.95), pan=0.1)

# 16-18 s: the rescue: tender, half-time, chimes
for start, ch in [(16, Am), (17, F)]:
    add(music, start, pad(up(ch), 1.1, 0.09))
    add(music, start, bass(ch[0] - 12, 0.9, 0.22))
    add(music, start, kick(0.4))
    add(music, start + 0.5, snare(0.12))
for i, m in enumerate([84, 88, 91, 96, 91, 88, 89, 93]):
    add(music, 16 + i * 0.25, bellnote(m, 0.7, 0.05), pan=-0.3 + 0.08 * i)

# 18-20 s: triumphant finish on the title
add(music, 18.0, kick(0.8))
add(music, 18.0, crash(0.26, 2.0))
add(music, 18.0, stab(up(C) + up(C, 24), 0.5, 0.16, 3500))
add(music, 18.0, pad(up(C) + up(C, 24), 2.0, 0.08))
add(music, 18.0, bass(36, 1.8, 0.3))
for i, m in enumerate([72, 76, 79, 84]):
    add(music, 18.0 + i * 0.09, lead(m, 1.6 - i * 0.09, 0.07))
fade = np.ones(N)
fade[int(19.2 * SR):] = np.linspace(1, 0, N - int(19.2 * SR))
music *= fade[:, None]

# ------------------------------------------------------------------ effects
def whoosh(d=0.4, gain=0.12, rise=True):
    t = t_(d)
    n = rng.standard_normal(len(t))
    out = np.zeros_like(n)
    seg = 8
    for k in range(seg):            # sweep a band upward across the whoosh
        a, b = k * len(t) // seg, (k + 1) * len(t) // seg
        f = 400 * (2 ** (k * 3.5 / seg)) if rise else 3000 / (2 ** (k * 2 / seg))
        out[a:b] = bp(n, f, min(f * 2.5, 18000))[a:b]
    e = np.sin(np.pi * np.clip(t / d, 0, 1)) ** 2
    return out * e * gain

for cut in [2, 4, 6, 8, 10, 12, 14, 16, 18]:
    add(sfx, cut - 0.3, whoosh(0.42, 0.10 if cut != 4 else 0.05), pan=np.sin(cut))

def chirp(f0, f1, d=0.09):
    t = t_(d)
    f = np.linspace(f0, f1, len(t))
    return np.sin(2 * np.pi * np.cumsum(f) / SR) * np.sin(np.pi * t / d) ** 2

for k in range(14):                     # birdsong at sunrise
    s = 0.2 + k * 0.27 + rng.random() * 0.1
    for j in range(2 + k % 3):
        add(sfx, s + j * 0.075, chirp(2600 + rng.random() * 900, 4200 + rng.random() * 800) * 0.05, pan=-0.6 + (k % 5) * 0.3)

def alarm_bell(d, gain=0.16):
    t = t_(d)
    tone = sum(a * np.sin(2 * np.pi * 1180 * r * t) for a, r in [(1, 1), (0.6, 2.76), (0.35, 5.4), (0.25, 8.9)])
    strike = np.exp(-((t * 17) % 1) * 6)      # the clapper, 17 hits a second
    return tone * strike * gain

add(sfx, 4.0, alarm_bell(2.6) * env(int(2.6 * SR), 0.01, 0.1, 1, 0.5))
add(sfx, 6.6, alarm_bell(1.3, 0.06) * np.linspace(1, 0, int(1.3 * SR)))

def siren(d, gain=0.07):
    t = t_(d)
    sel = (np.floor(t / 0.42) % 2)
    target = np.where(sel > 0, 960, 720)
    f = lp(target.astype(float), 6)
    x = np.sin(2 * np.pi * np.cumsum(f) / SR)
    x = x + 0.3 * np.sin(4 * np.pi * np.cumsum(f) / SR)
    return x * gain

sir = siren(6.0) * env(int(6 * SR), 0.25, 0.1, 1, 0.6)
add(sfx, 8.0, sir)
rumble = lp(rng.standard_normal(int(6 * SR)), 110, 4) * 0.5
add(sfx, 8.0, rumble * env(len(rumble), 0.1, 0.1, 1, 0.8))

def honk(d=0.16):
    t = t_(d)
    x = np.sign(np.sin(2 * np.pi * 349 * t)) + np.sign(np.sin(2 * np.pi * 440 * t))
    return lp(x, 2200) * env(len(t), 0.01, 0.05, 0.8, 0.03) * 0.06

add(sfx, 8.15, honk())
add(sfx, 8.38, honk(0.22))

for k in range(26):                     # friendly crackle on the roof
    s = 12.0 + rng.random() * 4.0
    t = t_(0.02)
    add(sfx, s, hp(rng.standard_normal(len(t)), 2500) * np.exp(-t * 200) * (0.05 if s < 14 else 0.025), pan=rng.random() - 0.5)

spray_d = 2.1
sp = bp(rng.standard_normal(int(spray_d * SR)), 900, 7000)
sp *= (1 + 0.25 * np.sin(2 * np.pi * 9 * t_(spray_d)))
add(sfx, 14.05, sp * env(len(sp), 0.12, 0.1, 1, 0.5) * 0.11)
for k in range(10):                     # bubble bloops
    t = t_(0.08)
    f = np.linspace(500 + k * 60, 1400 + k * 80, len(t))
    add(sfx, 14.4 + k * 0.15, np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t * 30) * 0.05, pan=np.sin(k))

def meow(d=0.55, gain=0.12):
    t = t_(d)
    f0 = 520 + 380 * np.sin(np.pi * np.clip(t / d, 0, 1) ** 0.8)
    ph = np.cumsum(f0) / SR
    x = sum(np.sin(2 * np.pi * k * ph) / k for k in range(1, 8))
    x = bp(x, 700, 3200)
    return x * env(len(t), 0.06, 0.2, 0.6, 0.15) * gain

add(sfx, 16.12, meow())
for i, m in enumerate([96, 100, 103, 108, 103, 108]):
    add(sfx, 16.4 + i * 0.12, bellnote(m, 0.5, 0.04), pan=0.4 - 0.15 * i)
for i, m in enumerate([96, 100, 103, 108, 112]):
    add(sfx, 18.27 + i * 0.07, bellnote(m, 0.9, 0.05), pan=-0.4 + 0.2 * i)

# ------------------------------------------------------------------ voice
lines = json.load(open(f'{VOICE_DIR}/lines.json'))
STARTS = [0.3, 4.25, 8.2, 12.2, 14.15, 16.6]
for i, st in enumerate(STARTS):
    raw = subprocess.run(['ffmpeg', '-v', 'error', '-i', f'{VOICE_DIR}/kid_{i}.wav', '-f', 'f32le', '-ac', '1', '-ar', str(SR), '-'], capture_output=True, check=True).stdout
    v = np.frombuffer(raw, dtype=np.float32).astype(float)
    a = int(st * SR)
    voice[a:a + len(v)] += v[: N - a]

# duck the music and effects under the voice
lvl = np.abs(voice)
win = int(0.08 * SR)
lvl = np.convolve(lvl, np.ones(win) / win, 'same')
duck = 1 - 0.62 * np.clip(lvl / 0.04, 0, 1)
duck = np.convolve(duck, np.ones(int(0.12 * SR)) / int(0.12 * SR), 'same')
mix = music * duck[:, None] * 0.75 + sfx * (0.55 + 0.45 * duck[:, None]) + np.stack([voice, voice], 1) * 1.15
mix /= max(1e-6, np.abs(mix).max()) / 0.9
out = f'{ROOT}/public/soundtrack_raw.wav'
pcm = (np.clip(mix, -1, 1) * 32767).astype('<i2')
import wave
with wave.open(out, 'wb') as w:
    w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes(pcm.tobytes())
print('wrote', out)
