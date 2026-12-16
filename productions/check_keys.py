#!/usr/bin/env python3
"""Tests the Runway and ElevenLabs connections with free account calls.
Prints only connected / not connected, the key's source and the error, never a key."""
import json, sys, urllib.request, urllib.error
from keys import runway_headers, elevenlabs_headers, source

def get(url, headers):
    req = urllib.request.Request(url, headers=headers)
    try:
        with urllib.request.urlopen(req, timeout=20) as r:
            return r.status, json.loads(r.read())
    except urllib.error.HTTPError as e:
        try: msg = json.loads(e.read())
        except Exception: msg = {}
        return e.code, msg
    except Exception as e:
        return 0, {'error': str(e)}

ok = True
code, d = get('https://api.dev.runwayml.com/v1/organization', runway_headers())
if code == 200:
    print(f'Runway: VERBUNDEN (Quelle: {source("runway")}, Guthaben: {d.get("creditBalance")} Credits)')
else:
    ok = False
    print(f'Runway: NICHT VERBUNDEN (HTTP {code}: {str(d.get("error") or d)[:160]}; Quelle: {source("runway")})')
code, d = get('https://api.elevenlabs.io/v1/user/subscription', elevenlabs_headers())
if code == 200:
    print(f'ElevenLabs: VERBUNDEN (Quelle: {source("elevenlabs")}, Tarif: {d.get("tier")}, Zeichen: {d.get("character_count")}/{d.get("character_limit")})')
else:
    ok = False
    det = d.get('detail', d)
    print(f'ElevenLabs: NICHT VERBUNDEN (HTTP {code}: {str(det.get("message") if isinstance(det, dict) else det)[:160]}; Quelle: {source("elevenlabs")})')
sys.exit(0 if ok else 1)
