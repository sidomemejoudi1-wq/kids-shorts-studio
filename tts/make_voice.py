import sys, json, subprocess
import numpy as np, soundfile as sf
from kokoro_onnx import Kokoro

import os
D = os.path.dirname(os.path.abspath(__file__))
LINES = [
    "The city's bravest heroes are still toddlers!",
    "When the alarm rings, they never hesitate!",
    "Sirens roar as the little crew races downtown!",
    "Courage was never about being big.",
    "Together, they turn fear into cheers!",
    "Because even the smallest hands can save the day!",
]
voice = sys.argv[1] if len(sys.argv) > 1 else 'af_heart'
k = Kokoro(f'{D}/kokoro-v1.0.fp16.onnx', f'{D}/voices-v1.0.bin')

def f0_median(x, sr):
    # simple autocorrelation pitch track over voiced 40 ms windows
    win, hop = int(0.04 * sr), int(0.01 * sr)
    out = []
    for i in range(0, len(x) - win, hop):
        w = x[i:i + win] * np.hanning(win)
        if np.sqrt(np.mean(w ** 2)) < 0.02:
            continue
        ac = np.correlate(w, w, 'full')[win - 1:]
        lo, hi = int(sr / 600), int(sr / 80)
        lag = lo + np.argmax(ac[lo:hi])
        if ac[lag] > 0.35 * ac[0]:
            out.append(sr / lag)
    return float(np.median(out)) if out else 0.0

info = []
for i, text in enumerate(LINES):
    samples, sr = k.create(text, voice=voice, speed=1.0, lang='en-us')
    raw = f'{D}/out/raw_{i}.wav'
    sf.write(raw, samples, sr)
    kid = f'{D}/out/kid_{i}.wav'
    # formants up 15 % (smaller vocal tract), pitch up a further 17 % with formants kept,
    # then a touch faster than the adult read
    subprocess.run(['ffmpeg', '-loglevel', 'error', '-y', '-i', raw, '-af',
                    f'asetrate={sr}*1.18,aresample={sr},rubberband=pitch=1.21:formant=preserved,atempo=0.95,'
                    'highpass=f=90,loudnorm=I=-16:TP=-1.5:LRA=7',
                    '-ar', '44100', '-ac', '1', kid], check=True)
    a, _ = sf.read(raw)
    b, sr2 = sf.read(kid)
    info.append({'i': i, 'text': text, 'raw_s': round(len(a) / sr, 2), 'kid_s': round(len(b) / sr2, 2),
                 'f0_raw': round(f0_median(a, sr)), 'f0_kid': round(f0_median(b, sr2))})
print(json.dumps(info, indent=1))
json.dump(info, open(f'{D}/out/lines.json', 'w'), indent=1)
