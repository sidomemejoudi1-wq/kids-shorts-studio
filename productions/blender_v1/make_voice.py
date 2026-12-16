"""Local, free English narration with Kokoro TTS: one WAV per scene, timed to the brief.
Usage: <kokoro venv python> make_voice.py <model_dir> [voice] [speed]"""
import json, sys, os, subprocess
import numpy as np, soundfile as sf
from kokoro_onnx import Kokoro
D = sys.argv[1]; voice = sys.argv[2] if len(sys.argv) > 2 else 'af_heart'; speed = float(sys.argv[3]) if len(sys.argv) > 3 else 0.95
k = Kokoro(f'{D}/kokoro-v1.0.fp16.onnx', f'{D}/voices-v1.0.bin')
lines = json.load(open('voice_lines.json'))
report = {}
for vid, scenes in lines.items():
    os.makedirs(f'{vid}/audio', exist_ok=True)
    for i, (a, b, text) in enumerate(scenes, 1):
        sp = speed
        for _ in range(4):
            audio, sr = k.create(text, voice=voice, speed=sp, lang='en-us')
            dur = len(audio) / sr
            if dur <= (b - a) - 0.6: break
            sp *= dur / ((b - a) - 0.7)
        path = f'{vid}/audio/scene_{i}.wav'
        sf.write(path, audio, sr)
        report.setdefault(vid, []).append((i, a, b, round(dur, 2), round(sp, 3)))
        print(vid, i, f'{dur:.2f}s of {b-a}s window, speed {sp:.2f}')
json.dump(report, open('voice_report.json', 'w'), indent=1)
