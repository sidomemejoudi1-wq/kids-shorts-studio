#!/usr/bin/env python3
"""Align scene boundaries to the real voiceover: each scene starts just before its
first spoken word; the voice starts at LEAD seconds; the video stays exactly 45 s."""
import json, re, sys
LEAD, DUR = 0.4, 45.0
norm = lambda w: re.sub(r'[^\wäöüß-]', '', w.lower())
for slug in sys.argv[1:]:
    sb = json.load(open(f'{slug}/storyboard.json'))
    words = json.load(open(f'{slug}/audio/words.json'))['words']
    i, starts = 0, []
    for s in sb['scenes']:
        first = norm(s['voiceover'].split()[0])
        while norm(words[i][0]) != first: i += 1
        starts.append(words[i][1]); i += len(s['voiceover'].split())
    cuts = [0.0] + [round(LEAD + t - 0.15, 2) for t in starts[1:]] + [DUR]
    for k, s in enumerate(sb['scenes']):
        s['start'], s['end'] = cuts[k], cuts[k + 1]
        sb['runway'][k]['start'], sb['runway'][k]['end'] = cuts[k], cuts[k + 1]
        sb['runway'][k]['clipSeconds'] = 5 if cuts[k + 1] - cuts[k] <= 5 else 10
    sb['voiceLead'] = LEAD
    json.dump(sb, open(f'{slug}/storyboard.json', 'w'), ensure_ascii=False, indent=1)
    print(slug, [f'{a:.2f}' for a in cuts], 'Clips:', [r['clipSeconds'] for r in sb['runway']])
