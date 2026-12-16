# CuriousCub8 AI Studio: Status

Stand: Aufbau läuft. „Getestet“ steht nur dort, wo ein Test erfolgreich durchlief.

| Baustein | Status | Was fehlt |
|---|---|---|
| 7 Claude-Skills (`.claude/skills/`) | angelegt | Sie werden in jeder Sitzung mit diesem Repo geladen |
| Tägliche Aufgabe (Claude, 07:34 Uhr Berlin) | neu eingerichtet in der Umgebung `kids-shorts-studio`, in der das Repo eingetragen ist | erster Lauf mit Push noch ungetestet |
| YouTube Data + Analytics API (`kanal-automation/yt_daily.py`) | Skript fertig, nur lesend | `YT_CLIENT_ID`, `YT_CLIENT_SECRET`, `YT_REFRESH_TOKEN` |
| Web-Recherche | verfügbar (WebSearch) | – |
| Google Trends | keine offene offizielle API, Host im Netz gesperrt | Freigabe des Hosts oder Verzicht |
| ElevenLabs (deutsche Stimme) | **verbunden als Connector** (Free-Tarif, 10.000 Zeichen/Monat, deutsche Stimmen verfügbar) | REST-Schlüssel nicht nötig, solange der Connector genutzt wird |
| Runway (Video-KI) | **verbunden als Connector** (Workspace „Joudi“, Free-Plan, 500 Credits): nur Bilder | Video-Generierung erst ab Plan „Standard“ (15 USD/Monat), nur mit Zustimmung |
| Remotion/three.js-Pipeline (`remotion/`) | getestet (Tiny Heroes, 20 s) | Vorlage für 45 s |
| Produktions-Skript (`productions/produce.py`) | Schnitt mit Platzhaltern getestet: exakt 45,000 s, 1350 Frames, 1080×1920 | Runway- und ElevenLabs-Stufen ungetestet (Schlüssel 401) |
| n8n | nicht installiert | Siehe unten |

## Warum hier kein n8n
Diese Cloud-Umgebung ist ein kurzlebiger Container: Ein hier gestartetes n8n wäre nach der Sitzung weg. Die tägliche Steuerung übernimmt die geplante Aufgabe in Claude, die jeden Morgen eine frische Sitzung mit diesem Repo startet.

Wer n8n trotzdem will, hat zwei Wege:
- Selbst gehostet auf einem eigenen Rechner oder Server, z. B. per `docker run -p 5678:5678 n8nio/n8n`.
- n8n Cloud. Das ist kostenpflichtig und wird nur nach Zustimmung eingerichtet.

## Sicherheit
- Schlüssel liegen nur als Netzwerk-Secrets oder Umgebungsvariablen der Claude-Umgebung, nie in Dateien.
- Der YouTube-Zugang ist nur lesend. Nichts wird ohne ausdrückliche Freigabe veröffentlicht.
