# API-Schlüssel für CuriousCub8: einmal hinterlegen, immer wiederverwenden

**Aktuell:** Runway und ElevenLabs sind als **Claude-Connectors** verbunden. In Sitzungen mit diesen Connectors laufen die Werkzeuge `mcp__Runway__*` und `mcp__Elevenlabs_MCP__*` ohne Schlüssel. Die REST-Schlüssel unten braucht nur `produce.py` bzw. eine geplante Aufgabe ohne Connectors.

Schlüssel stehen **nie** im Repo, in SKILL.md-Dateien oder im Chat. Sie liegen ausschließlich in der Claude-Cloud-Umgebung **kids-shorts-studio**.

## Wo hinterlegen (einmalig)
Claude-App → in der Titelleiste einer Sitzung das Menü der Cloud-Umgebung → **kids-shorts-studio** → **Bearbeiten**.

Es gibt zwei Wege, und **einer genügt** pro Dienst:

**Weg 1 (empfohlen): Umgebungsvariablen**, im Feld für Umgebungsvariablen eintragen:
```
RUNWAY_API_KEY=<dein Runway-API-Schlüssel>
ELEVENLABS_API_KEY=<dein ElevenLabs-Schlüssel>
```
Wenn du diesen Weg nutzt, **lösche** unter „Network secrets“ die Einträge für `api.elevenlabs.io` und `api.dev.runwayml.com`. Ein falscher Eintrag dort überschreibt sonst den Header.

**Weg 2: Network secrets**
- Host `api.elevenlabs.io`, Header `xi-api-key`, kein Präfix
- Host `api.dev.runwayml.com`, Header `Authorization`, Präfix `Bearer`

Hinweis: Umgebungsvariablen sind für jede Sitzung in dieser Umgebung lesbar. Network secrets sieht die Sitzung nie, der Proxy setzt sie ein. Beides ist erlaubt.

Neue Umgebungsvariablen gelten ab der **nächsten** Sitzung.

## Prüfen
```bash
python3 productions/check_keys.py
```
Das Skript gibt nur „VERBUNDEN“ oder „NICHT VERBUNDEN“ aus, dazu die Quelle des Schlüssels und die Fehlermeldung, nie den Schlüssel selbst. Die beiden Abfragen sind kostenlose Konto-Infos.

## Regel für Claude
- Vor jeder Produktion `productions/check_keys.py` ausführen.
- Den Nutzer **nicht** erneut nach Schlüsseln fragen und keine Eingabeformulare öffnen. Fehlt ein Schlüssel, auf diese Datei verweisen.
