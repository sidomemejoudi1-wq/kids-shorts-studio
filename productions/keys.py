"""One place for API keys. Values are never printed or written anywhere.

Order: environment variable (set once in the cloud environment's settings),
else nothing, so the network proxy can add its saved network secret.
"""
import os


def _get(*names):
    for n in names:
        v = os.environ.get(n, '').strip()
        if v and v != 'proxy-injected':
            return v
    return ''


def runway_headers():
    h = {'X-Runway-Version': '2024-11-06'}
    k = _get('RUNWAY_API_KEY', 'RUNWAYML_API_SECRET')
    if k:
        h['Authorization'] = f'Bearer {k}'
    return h


def elevenlabs_headers():
    k = _get('ELEVENLABS_API_KEY', 'XI_API_KEY')
    return {'xi-api-key': k} if k else {}


def source(kind):
    names = {'runway': ('RUNWAY_API_KEY', 'RUNWAYML_API_SECRET'), 'elevenlabs': ('ELEVENLABS_API_KEY', 'XI_API_KEY')}[kind]
    for n in names:
        if _get(n):
            return f'Umgebungsvariable {n}'
    return 'Network secret der Umgebung (falls hinterlegt)'
