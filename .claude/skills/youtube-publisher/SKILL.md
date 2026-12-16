---
name: youtube-publisher
description: Bereitet fertige CuriousCub8-Videos für YouTube vor (Titel, Beschreibung, Tags, Kinder-Einstellung „made for kids“, Thumbnail-Frame) und prüft die Technik. Veröffentlicht nur nach ausdrücklicher Freigabe. Nutze den Skill, wenn ein Video fertig ist oder hochgeladen werden soll.
---

# YouTube Publisher

## Technische Prüfung (alle Punkte müssen erfüllt sein)
`ffprobe` prüft:
- Dauer 45,000 s (±0,02)
- 1080×1920
- 30 fps
- H.264 + AAC
- Lautheit −14 LUFS ±1

Zusätzlich:
- Untertitel lesbar und innerhalb der sicheren Zone (oberhalb von 1450 px, wegen der Shorts-Bedienelemente)
- keine Rechtschreibfehler

## Metadaten
- Titel: eine Frage, höchstens 60 Zeichen, deutsch, kein Clickbait.
- Beschreibung: 2–3 Sätze, was das Kind lernt, dazu die Quellen aus dem Fact-Check.
- Inhalte für Kinder: **„Ja, made for kids“** (COPPA). Damit sind Kommentare und personalisierte Werbung automatisch aus.
- Kennzeichnung synthetischer Inhalte: Setze den YouTube-Hinweis auf KI-erzeugte, realistisch wirkende Inhalte, wenn er zutrifft.

## Veröffentlichen
- **Nur nach ausdrücklicher Freigabe durch den Nutzer**, und zwar für genau dieses Video.
- Der Upload braucht den Scope `youtube.upload`. Der aktuelle Zugang ist nur lesend. Für Uploads muss der Nutzer bewusst einen zweiten Token mit diesem Scope ausstellen.
- Ohne diesen Token: Lege Video, Titel, Beschreibung und Thumbnail-Frame unter `productions/<datum>-<slug>/publish/` ab und nenne die Schritte für den manuellen Upload.

## Archiv
Leg unter `productions/<datum>-<slug>/` ab: Skript, Fact-Check, Storyboard, Audio, Projektdateien und das Endvideo (das Video nicht im öffentlichen Repo, nur als Link oder lokal).
