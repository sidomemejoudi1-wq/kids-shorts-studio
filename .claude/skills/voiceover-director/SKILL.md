---
name: voiceover-director
description: Erzeugt das deutsche Voice-over für CuriousCub8-Shorts, bevorzugt mit der ElevenLabs-API, steuert Tempo, Betonung und Aussprache und passt es exakt in das 45-Sekunden-Raster. Nutze den Skill, sobald ein freigegebenes Skript vorliegt.
---

# Voiceover Director

## Stimme
- Freundliche, warme Erzählerstimme. Eine Erwachsenenstimme, die mit Kindern spricht, ist für 4- bis 7-Jährige meist am verständlichsten.
- Eine echte Kinderstimme nur aus der offiziellen ElevenLabs-Stimmenbibliothek mit passender Lizenz. Niemals die Stimme einer realen Person ohne deren Einwilligung klonen.
- Die gewählte `voice_id` steht in `tts/voice.md` und bleibt über alle Videos gleich.

## Schlüssel
Führe vor jedem bezahlten Schritt `python3 productions/check_keys.py` aus. Die Schlüssel kommen aus der Umgebung „kids-shorts-studio“ (Variablen `RUNWAY_API_KEY` / `ELEVENLABS_API_KEY` oder Network secrets, geladen von `productions/keys.py`). Frage den Nutzer **nie** nach Schlüsseln und öffne keine Eingabeformulare. Bei „NICHT VERBUNDEN“ verweise auf `SCHLUESSEL.md` und brich nur den betroffenen Schritt ab.

## ElevenLabs (braucht Schlüssel und Freigabe der Kosten)
- `POST https://api.elevenlabs.io/v1/text-to-speech/{voice_id}?output_format=mp3_44100_128`
- Modell: `eleven_multilingual_v2`, `language_code: "de"`
- Einstellungen zu Beginn: stability 0,5, similarity_boost 0,75, style 0,3, speed 0,9 (ruhiger für Kinder)
- Der Header `xi-api-key` wird vom Proxy eingesetzt. Den Schlüssel nie in Dateien oder Logs schreiben.
- Erzeuge eine Datei pro Abschnitt des Rasters (6 Dateien). So lässt sich jede genau an ihren Platz legen.

## Ohne ElevenLabs
Kokoro (`tts/`) hat keine deutsche Stimme. Ohne Schlüssel gibt es deshalb kein deutsches Voice-over. Melde das, statt eine englische Stimme Deutsch sprechen zu lassen.

## Prüfung
- Miss die Länge jeder Datei mit `ffprobe`. Passt ein Abschnitt nicht in sein Zeitfenster:
  - zuerst `speed` anpassen (0,85–1,05)
  - danach den Text kürzen, und nie über 1,05 beschleunigen
- Aussprache: Fremdwörter und Zahlen im Text ausschreiben („zweihundert“ statt „200“).
- Lautheit der Endmischung: -14 LUFS, True Peak -1 dB.
- Speichere alles unter `productions/<datum>-<slug>/audio/`.
