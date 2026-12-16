#!/usr/bin/env python3
"""Produce a CuriousCub8 Short from productions/<slug>/storyboard.json.

Stages (each one is cached, so a rerun only does what is missing):
  voice     ElevenLabs: one German voice file per scene, with word timings for subtitles
  frames    Runway gen4_image: a start frame per scene (character reference for the kid)
  clips     Runway gen4_turbo image_to_video: one clip per scene
  assemble  ffmpeg: clips trimmed to their scene, scaled to 1080x1920, voice placed
            exactly, music bed ducked under the voice, subtitles burned in, exact 45.000 s

Costs money: voice, frames and clips. They run only with --approve, after the
estimate printed without it.

Keys (never printed, never written to files): if the environment variables
RUNWAY_API_KEY / ELEVENLABS_API_KEY are set in the cloud environment's settings,
they are sent; otherwise the network proxy adds its saved network secrets.

  python3 produce.py <slug> [--stages voice,frames,clips,assemble] [--approve] [--voice-id ID]
"""
import argparse, base64, json, os, subprocess, sys, time, urllib.request, urllib.error

ROOT = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(ROOT)
RUNWAY = 'https://api.dev.runwayml.com/v1'
EL = 'https://api.elevenlabs.io/v1'
W, H, FPS, DUR = 1080, 1920, 30, 45.0


def http(method, url, body=None, headers=None, raw=False, timeout=180):
    data = json.dumps(body).encode() if body is not None else None
    req = urllib.request.Request(url, data=data, method=method)
    req.add_header('Content-Type', 'application/json')
    for k, v in (headers or {}).items():
        req.add_header(k, v)
    try:
        with urllib.request.urlopen(req, timeout=timeout) as r:
            b = r.read()
            return b if raw else json.loads(b)
    except urllib.error.HTTPError as e:
        sys.exit(f'{e.code} {method} {url.split("?")[0]}: {e.read().decode()[:500]}')


from keys import runway_headers, elevenlabs_headers


def rw(method, path, body=None):
    return http(method, RUNWAY + path, body, runway_headers())


def rw_wait(task_id):
    while True:
        t = rw('GET', f'/tasks/{task_id}')
        if t['status'] == 'SUCCEEDED':
            return t['output'][0]
        if t['status'] in ('FAILED', 'CANCELLED'):
            sys.exit(f'Runway-Task {task_id} {t["status"]}: {t.get("failure")}')
        time.sleep(6)


def download(url, path):
    with urllib.request.urlopen(url, timeout=300) as r, open(path, 'wb') as f:
        f.write(r.read())


def data_uri(path):
    return 'data:image/jpeg;base64,' + base64.b64encode(open(path, 'rb').read()).decode()


def run(cmd):
    subprocess.run(cmd, check=True)


def probe_dur(path):
    out = subprocess.run(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', path], capture_output=True, text=True, check=True)
    return float(out.stdout.strip())


def estimate(sb):
    clip_s = sum(r['clipSeconds'] for r in sb['runway'])
    chars = len(sb['voiceover'])
    return (f'Schätzung: {len(sb["runway"])} Runway-Startbilder (gen4_image 720p, je ca. 5 Credits) '
            f'+ {clip_s} s Runway-Video (gen4_turbo, ca. 5 Credits/s) = ca. {len(sb["runway"]) * 5 + clip_s * 5} Credits; '
            f'ElevenLabs ca. {chars} Zeichen. Preise vor dem Lauf auf runwayml.com und elevenlabs.io prüfen.')


def stage_voice(sb, d, voice_id):
    os.makedirs(f'{d}/audio', exist_ok=True)
    for i, s in enumerate(sb['scenes'], 1):
        mp3, js = f'{d}/audio/szene_{i:02d}.mp3', f'{d}/audio/szene_{i:02d}.json'
        if os.path.exists(mp3):
            continue
        r = http('POST', f'{EL}/text-to-speech/{voice_id}/with-timestamps?output_format=mp3_44100_128', headers=elevenlabs_headers(), body={
            'text': s['voiceover'], 'model_id': 'eleven_multilingual_v2', 'language_code': 'de',
            'voice_settings': {'stability': 0.5, 'similarity_boost': 0.75, 'style': 0.3, 'speed': 0.9},
        })
        open(mp3, 'wb').write(base64.b64decode(r['audio_base64']))
        json.dump(r.get('alignment'), open(js, 'w'))
        slot = s['end'] - s['start'] - 0.25
        got = probe_dur(mp3)
        flag = 'ZU LANG' if got > slot else 'ok'
        print(f'  Stimme Szene {i}: {got:.2f} s von {slot:.2f} s verfügbar -> {flag}')


def stage_frames(sb, d):
    os.makedirs(f'{d}/runway', exist_ok=True)
    ref = data_uri(f'{REPO}/brand/hauptfigur-referenz.jpg')
    for r in sb['runway']:
        out = f'{d}/runway/frame_{r["scene"]:02d}.png'
        if os.path.exists(out):
            continue
        body = {'model': 'gen4_image', 'ratio': '720:1280', 'promptText': r['keyframePrompt']}
        if r['useCharacterReference']:
            body['referenceImages'] = [{'uri': ref, 'tag': 'forscher'}]
            body['promptText'] = 'The kid scientist looks exactly like @forscher. ' + body['promptText']
        url = rw_wait(rw('POST', '/text_to_image', body)['id'])
        download(url, out)
        print(f'  Startbild Szene {r["scene"]} fertig')


def stage_clips(sb, d):
    for r in sb['runway']:
        out = f'{d}/runway/clip_{r["scene"]:02d}.mp4'
        if os.path.exists(out):
            continue
        img = f'{d}/runway/frame_{r["scene"]:02d}.png'
        body = {'model': 'gen4_turbo', 'ratio': '720:1280', 'duration': r['clipSeconds'],
                'promptImage': 'data:image/png;base64,' + base64.b64encode(open(img, 'rb').read()).decode(),
                'promptText': r['motionPrompt'][:1000]}
        url = rw_wait(rw('POST', '/image_to_video', body)['id'])
        download(url, out)
        print(f'  Clip Szene {r["scene"]} fertig')


def srt_time(t):
    ms = int(round(t * 1000))
    return f'{ms // 3600000:02d}:{ms // 60000 % 60:02d}:{ms // 1000 % 60:02d},{ms % 1000:03d}'


def stage_assemble(sb, d, slug, out_name):
    os.makedirs(f'{d}/build', exist_ok=True)
    scenes = sb['scenes']
    # 1. video: every clip trimmed to its scene, scaled and padded to exactly that many frames
    parts = []
    for i, s in enumerate(scenes, 1):
        n = round(s['end'] * FPS) - round(s['start'] * FPS)
        src = f'{d}/runway/clip_{i:02d}.mp4'
        part = f'{d}/build/v_{i:02d}.mp4'
        run(['ffmpeg', '-v', 'error', '-y', '-i', src, '-vf',
             f'scale={W}:{H}:force_original_aspect_ratio=increase:flags=lanczos,crop={W}:{H},fps={FPS},tpad=stop_mode=clone:stop_duration=10,trim=end_frame={n},setpts=PTS-STARTPTS',
             '-an', '-c:v', 'libx264', '-crf', '16', '-preset', 'medium', '-pix_fmt', 'yuv420p', part])
        parts.append(part)
    lst = f'{d}/build/list.txt'
    open(lst, 'w').write(''.join(f"file '{p}'\n" for p in parts))
    video = f'{d}/build/video.mp4'
    run(['ffmpeg', '-v', 'error', '-y', '-f', 'concat', '-safe', '0', '-i', lst, '-c', 'copy', video])

    # 2. voice: each scene's file placed 0.12 s after its scene starts
    inputs, filt = [], []
    for i, s in enumerate(scenes, 1):
        inputs += ['-i', f'{d}/audio/szene_{i:02d}.mp3']
        ms = int((s['start'] + 0.12) * 1000)
        filt.append(f'[{i - 1}:a]aresample=44100,adelay={ms}|{ms}[a{i}]')
    filt.append(''.join(f'[a{i}]' for i in range(1, len(scenes) + 1)) + f'amix=inputs={len(scenes)}:normalize=0,apad,atrim=0:{DUR}[v]')
    voice = f'{d}/build/voice.wav'
    run(['ffmpeg', '-v', 'error', '-y', *inputs, '-filter_complex', ';'.join(filt), '-map', '[v]', '-ac', '2', voice])

    # 3. music bed (scripts/music_bed.py) ducked under the voice
    music = f'{d}/build/music.wav'
    if not os.path.exists(music):
        run([sys.executable, f'{ROOT}/music_bed.py', music, sb.get('mood', 'warm')])
    mix = f'{d}/build/mix.wav'
    run(['ffmpeg', '-v', 'error', '-y', '-i', voice, '-i', music, '-filter_complex',
         '[1:a]volume=0.32[m];[m][0:a]sidechaincompress=threshold=0.03:ratio=8:attack=20:release=350[md];'
         f'[0:a][md]amix=inputs=2:normalize=0,atrim=0:{DUR},loudnorm=I=-14:TP=-1.0:LRA=9[out]',
         '-map', '[out]', '-ar', '44100', mix])

    # 4. subtitles from ElevenLabs word timings, max ~3 words a line, safe zone above the Shorts UI
    cues = []
    for i, s in enumerate(scenes, 1):
        al = json.load(open(f'{d}/audio/szene_{i:02d}.json'))
        chars, st, en = al['characters'], al['character_start_times_seconds'], al['character_end_times_seconds']
        words, cur, t0 = [], '', None
        for c, a, b in zip(chars, st, en):
            if c.isspace():
                if cur: words.append((cur, t0, b)); cur = ''
                continue
            if not cur: t0 = a
            cur += c; t1 = b
        if cur: words.append((cur, t0, t1))
        off = s['start'] + 0.12
        for k in range(0, len(words), 3):
            g = words[k:k + 3]
            cues.append((off + g[0][1], off + g[-1][2] + 0.15, ' '.join(w[0] for w in g)))
    srt = f'{d}/untertitel.srt'
    with open(srt, 'w') as f:
        for n, (a, b, t) in enumerate(cues, 1):
            f.write(f'{n}\n{srt_time(a)} --> {srt_time(min(b, DUR))}\n{t}\n\n')

    # 5. final: burn subtitles, mux, force exactly 45.000 s
    final = f'{REPO}/productions/{out_name}'
    style = 'FontName=DejaVu Sans,Bold=1,FontSize=17,PrimaryColour=&H00FFFFFF,OutlineColour=&H006B2A1D,BorderStyle=1,Outline=3,Shadow=1,Alignment=2,MarginV=150'
    run(['ffmpeg', '-v', 'error', '-y', '-i', video, '-i', mix, '-vf', f"subtitles={srt}:force_style='{style}'",
         '-c:v', 'libx264', '-crf', '17', '-preset', 'slow', '-pix_fmt', 'yuv420p', '-r', str(FPS),
         '-c:a', 'aac', '-b:a', '192k', '-t', f'{DUR}', '-movflags', '+faststart', final])
    print(f'  -> {final}: {probe_dur(final):.3f} s')


if __name__ == '__main__':
    ap = argparse.ArgumentParser()
    ap.add_argument('slug')
    ap.add_argument('--stages', default='voice,frames,clips,assemble')
    ap.add_argument('--approve', action='store_true')
    ap.add_argument('--voice-id', default=os.environ.get('CC8_VOICE_ID', ''))
    ap.add_argument('--out', default='')
    a = ap.parse_args()
    d = f'{ROOT}/{a.slug}'
    sb = json.load(open(f'{d}/storyboard.json'))
    stages = a.stages.split(',')
    paid = [s for s in stages if s in ('voice', 'frames', 'clips')]
    print(estimate(sb))
    if paid and not a.approve:
        sys.exit('Kostenpflichtige Stufen ' + ','.join(paid) + ' laufen nur mit --approve.')
    if 'voice' in stages:
        if not a.voice_id:
            sys.exit('Keine Stimme: --voice-id oder CC8_VOICE_ID setzen (siehe tts/voice.md).')
        stage_voice(sb, d, a.voice_id)
    if 'frames' in stages: stage_frames(sb, d)
    if 'clips' in stages: stage_clips(sb, d)
    if 'assemble' in stages: stage_assemble(sb, d, a.slug, a.out or f'CURIOUSCUB8_{a.slug}.mp4')
