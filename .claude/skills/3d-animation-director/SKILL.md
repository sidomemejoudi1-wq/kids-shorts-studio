---
name: 3d-animation-director
description: Setzt CuriousCub8-Storyboards in Animation um, entweder als eigene 3D-Szenen in der Remotion/three.js-Pipeline (remotion/) oder als Prompts für die Runway-API. Sorgt für Charakterkonsistenz, Kamerafahrten, Gesichtsausdrücke und erklärende Bilder. Nutze den Skill für Animations-Prompts, für neue Szenen in remotion/src/world und für Runway-Generierungen.
---

# 3D Animation Director

## Stil-Bibel (in jedem Prompt gleich)
- Look: weiche, runde 3D-Spielzeugwelt, helle Pastell- und Bonbonfarben, warmes Licht, keine dunklen oder gruseligen Szenen.
- Figuren: große Köpfe und Augen, klare Gesichtsausdrücke (staunen, freuen, nachdenken).
- Maskottchen: In `characters.md` festlegen, sobald die Marke steht. Bis dahin ist es ein **Vorschlag** und keine Tatsache.
- Bewegung: in jeder Szene etwas Bewegtes. Keine Standbilder mit Zoom.
- Erklärbilder: Querschnitte, Wege mit Pfeilen aus Licht, Größenvergleiche neben Alltagsdingen.

## Weg A: Remotion/three.js (kostenlos, sofort verfügbar)
- Vorlage ist `remotion/src/world/` (Stage, Director, Toddler, Effekte). Lege neue Welten als eigene Module an, eine Szene pro Shot in einem Director.
- 45 s = 1350 Frames bei 30 fps. Lege die Composition in `remotion/src/Root.tsx` an.
- Prüfe jede Szene mit `node scripts/stills.mjs <Comp> <frames> <prefix>`, schaue die Bilder an und bessere nach.
- Grenzen: keine Lippensynchronität, kein fotorealistischer Look.

## Schlüssel
Führe vor jedem bezahlten Schritt `python3 productions/check_keys.py` aus. Die Schlüssel kommen aus der Umgebung „kids-shorts-studio“ (Variablen `RUNWAY_API_KEY` / `ELEVENLABS_API_KEY` oder Network secrets, geladen von `productions/keys.py`). Frage den Nutzer **nie** nach Schlüsseln und öffne keine Eingabeformulare. Bei „NICHT VERBUNDEN“ verweise auf `SCHLUESSEL.md` und brich nur den betroffenen Schritt ab.

## Weg B: Runway-API (kostenpflichtig, braucht Freigabe)
- Nur wenn ein Runway-Schlüssel hinterlegt ist **und** der Nutzer die Kosten pro Video freigegeben hat.
- Offizielle API: `https://api.dev.runwayml.com/v1/`, Header `X-Runway-Version: 2024-11-06`. Der Schlüssel wird vom Proxy eingesetzt und steht nie in Dateien.
- Pro Szene ein Clip (5 oder 10 s, Seitenverhältnis 720:1280). Für Charakterkonsistenz:
  - ein festes Referenzbild der Figur als `promptImage`
  - in jedem Prompt dieselbe Figurbeschreibung, wörtlich
- Prompt-Aufbau: Figur, dann Handlung, dann Erklärbild, dann Kamera, dann Licht und Stil, dann „no text, no scary elements“.
- Die Clips laufen über Remotion zusammen und werden dort auf exakt 1350 Frames geschnitten.

## Qualitätsprüfung
- Passt jede Szene zum gesprochenen Text?
- Zeigt das Bild die Lernbotschaft?
- Bleiben Figuren, Farben und Licht über alle Szenen gleich?
