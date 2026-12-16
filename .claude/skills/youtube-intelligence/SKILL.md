---
name: youtube-intelligence
description: Analysiert die Kanaldaten von CuriousCub8 (@CuriousCub8) über die YouTube Analytics API: Views, Engaged Views, Watchtime, Bindung, Likes, Abos, Shorts und normale Videos getrennt, mit Vergleichen über 7 und 28 Tage. Nutze den Skill für den Tagesbericht, für „wie läuft mein Kanal“, „welche Shorts funktionieren“ und „wo springen Zuschauer ab“.
---

# YouTube Intelligence

## Daten holen
1. Führe im Repo-Wurzelordner aus: `mkdir -p data && python3 kanal-automation/yt_daily.py data/$(TZ=Europe/Berlin date +%F).json`.
2. Bei Exit-Code 2 („FEHLT“) oder einem API-Fehler: Brich die Analyse ab. Schreibe „Kanalzahlen nicht verfügbar: <Grund>“ und mache mit den Skills weiter, die ohne Zahlen auskommen.
3. Jede Zahl im Bericht stammt aus der JSON-Datei. **Niemals schätzen oder erfinden.** Daten aus `errors` werden als fehlend markiert.

## Auswertung
- Analytics-Daten hinken 1–3 Tage nach. Schreibe „letzter verfügbarer Tag (`latestDayWithViews`)“ statt „letzte 24 Stunden“.
- Werte Shorts (`isShortLikely`) und normale Videos getrennt aus.
- Kennzahlen für jedes Zeitfenster (Tag, 7 Tage, 28 Tage):
  - views, engagedViews
  - estimatedMinutesWatched, averageViewDuration, averageViewPercentage
  - likes, comments, shares
  - subscribersGained − subscribersLost
- Veränderung: Vergleiche die letzten 7 Tage mit dem Schnitt der 28 Tage (pro Tag normiert, also 28-Tage-Summe ÷ 4).
- Top-5- und Flop-3-Shorts nach Views der letzten 28 Tage. Für jedes Video:
  - Engaged-Rate = engagedViews ÷ views
  - Ø angesehener Anteil
  - Likes pro 1000 Views
  - Abos pro 1000 Views
- Bindung (`retention`): Abbruchstellen sind Punkte, an denen `watchRatio` zwischen zwei Messpunkten um mehr als 0,08 fällt. Rechne sie in Sekunden um (`at` × durationSec). `vsSimilar` < 0,5 bedeutet unter dem Durchschnitt ähnlicher Videos, > 0,5 darüber.
- Ursachen: Belege jede Vermutung mit Titel und Thema, Länge, Hook (erste 3 s) und Abbruchstelle. Markiere sie als **Hypothese**, nicht als Tatsache.

## Ausgabe
Eine Tabelle mit den Kennzahlen, darunter Top/Flop mit Hypothesen, dann ein Abschnitt „Was wir daraus lernen“ mit höchstens fünf Punkten.
