# Kanal-Automation: Plan

Täglich um 08:00 Uhr startet automatisch eine neue Claude-Sitzung. Sie macht Folgendes:
1. Sie lädt die Kanaldaten (Views, Engaged Views, Wiedergabezeit, Zuschauerbindung, Abos) für 24 Stunden, 7 Tage und 28 Tage.
2. Sie ermittelt die Top-5- und die schwächsten Shorts und erklärt die Ursachen anhand von Hook, Bindungskurve und Thema.
3. Sie recherchiert Themen und entwickelt drei Ideen, aus denen sie eine nach Daten, Lernwert und Originalität auswählt.
4. Sie schreibt ein Storyboard für exakt 45 Sekunden nach dem Raster 0–3, 3–10, 10–25, 25–35, 35–42 und 42–45 Sekunden, mit Voice-over aus 85–100 deutschen Wörtern.
5. Sie legt den Bericht unter reports/ ab. Ist das Repo öffentlich, landet dort nur das Storyboard ohne Kanalzahlen, siehe DAILY_PROMPT.md.

Regeln: Statistiken werden nie erfunden, fehlende Daten werden gekennzeichnet. Nichts wird ohne ausdrückliche Freigabe veröffentlicht oder geändert.

Produktion nach Freigabe: Remotion und three.js (Ordner remotion/) mit deutscher Kinderstimme (offen: Kokoro kann kein Deutsch, eine deutsche TTS-Stimme fehlt noch) und genau 1350 Frames bei 30 fps, also exakt 45 Sekunden.
