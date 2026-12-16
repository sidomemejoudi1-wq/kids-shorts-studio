# Kids Shorts Studio

Animierte YouTube Shorts für Kinder, gebaut mit Remotion und three.js. Dazu kommt eine tägliche automatische Kanalanalyse.

## Ordner
- `remotion/`: Video-Pipeline. Die 3D-Welt liegt in `src/world/`, Untertitel und Overlays in `src/Video.tsx`, die Tonspur erzeugt `scripts/soundtrack.py`.
- `tts/`: Kinderstimme. Kokoro TTS wird mit ffmpeg in der Tonhöhe angehoben, bisher nur Englisch.
- `kanal-automation/`: das Skript für die YouTube Analytics API (`yt_daily.py`) und der Tagesauftrag (`DAILY_PROMPT.md`).
- `reports/`: tägliche Storyboards und Berichte.

## Rendern
```bash
cd remotion && npm ci
npx remotion render src/index.ts TinyHeroes out/video.mp4 --gl=swangle --concurrency=4
```
Für Testbilder: `node scripts/stills.mjs TinyHeroes 30,90,150 test`. Es braucht Chromium mit WebGL. Der Pfad zum Browser steht im Skript.

## Stimme und Tonspur
```bash
tts/setup.sh && tts/venv/bin/python tts/make_voice.py
cd remotion && ../tts/venv/bin/python scripts/soundtrack.py . ../tts/out
ffmpeg -i public/soundtrack_raw.wav -af loudnorm=I=-14:TP=-1.0:LRA=9 public/soundtrack.wav
```

## Kanaldaten
`yt_daily.py` liest die Umgebungsvariablen `YT_CLIENT_ID`, `YT_CLIENT_SECRET` und `YT_REFRESH_TOKEN` (OAuth mit den Scopes `youtube.readonly` und `yt-analytics.readonly`). Der Zugriff ist rein lesend.
