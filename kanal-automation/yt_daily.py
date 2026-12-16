#!/usr/bin/env python3
"""Fetch the channel's YouTube Data + Analytics numbers for the daily report.

Reads three environment variables (set once in the cloud environment's settings):
  YT_CLIENT_ID, YT_CLIENT_SECRET, YT_REFRESH_TOKEN
Writes one JSON file with channel totals, per-video stats for 7 and 28 days,
daily totals, and retention curves for the best and weakest Shorts.
Uses only the Python standard library.

Usage: python3 yt_daily.py [out.json]
"""
import datetime as dt
import json
import os
import re
import sys
import urllib.error
import urllib.parse
import urllib.request

OUT = sys.argv[1] if len(sys.argv) > 1 else 'yt_data.json'
NEED = ['YT_CLIENT_ID', 'YT_CLIENT_SECRET', 'YT_REFRESH_TOKEN']
missing = [k for k in NEED if not os.environ.get(k)]
if missing:
    print('FEHLT: Umgebungsvariablen ' + ', '.join(missing) + ' - keine Kanaldaten abrufbar.', file=sys.stderr)
    sys.exit(2)


def call(url, data=None, token=None):
    req = urllib.request.Request(url, data=data)
    if token:
        req.add_header('Authorization', f'Bearer {token}')
    try:
        with urllib.request.urlopen(req, timeout=60) as r:
            return json.load(r)
    except urllib.error.HTTPError as e:
        raise RuntimeError(f'{e.code} {url.split("?")[0]}: {e.read().decode()[:400]}')


tok = call('https://oauth2.googleapis.com/token', urllib.parse.urlencode({
    'client_id': os.environ['YT_CLIENT_ID'], 'client_secret': os.environ['YT_CLIENT_SECRET'],
    'refresh_token': os.environ['YT_REFRESH_TOKEN'], 'grant_type': 'refresh_token',
}).encode())['access_token']

DATA = 'https://www.googleapis.com/youtube/v3/'
ANA = 'https://youtubeanalytics.googleapis.com/v2/reports?'
get = lambda path, **q: call(DATA + path + '?' + urllib.parse.urlencode(q), token=tok)
errors = []


def report(**q):
    q.setdefault('ids', 'channel==MINE')
    try:
        r = call(ANA + urllib.parse.urlencode(q), token=tok)
        cols = [c['name'] for c in r.get('columnHeaders', [])]
        return [dict(zip(cols, row)) for row in r.get('rows', [])]
    except RuntimeError as e:
        errors.append(str(e))
        return None


def seconds(iso):
    m = re.fullmatch(r'P(?:(\d+)D)?T?(?:(\d+)H)?(?:(\d+)M)?(?:(\d+)S)?', iso or '')
    if not m:
        return None
    d, h, mi, s = (int(x or 0) for x in m.groups())
    return d * 86400 + h * 3600 + mi * 60 + s


ch = get('channels', part='snippet,statistics,contentDetails', mine='true')['items'][0]
uploads = ch['contentDetails']['relatedPlaylists']['uploads']
ids, page = [], None
while len(ids) < 200:
    q = dict(part='contentDetails', playlistId=uploads, maxResults=50)
    if page:
        q['pageToken'] = page
    r = get('playlistItems', **q)
    ids += [i['contentDetails']['videoId'] for i in r['items']]
    page = r.get('nextPageToken')
    if not page:
        break
videos = {}
for i in range(0, len(ids), 50):
    for v in get('videos', part='snippet,contentDetails,statistics', id=','.join(ids[i:i + 50]))['items']:
        sec = seconds(v['contentDetails']['duration'])
        videos[v['id']] = {
            'title': v['snippet']['title'], 'published': v['snippet']['publishedAt'],
            'durationSec': sec, 'isShortLikely': sec is not None and sec <= 180,
            'lifetime': {k: int(x) for k, x in v['statistics'].items() if x.isdigit()},
        }

# Analytics data usually lags 1-3 days, so windows end at the latest complete day
today = dt.date.today()
end = today - dt.timedelta(days=1)
fmt = lambda d: d.isoformat()
metrics_full = 'views,engagedViews,estimatedMinutesWatched,averageViewDuration,averageViewPercentage,likes,comments,shares,subscribersGained,subscribersLost'
metrics_base = 'views,estimatedMinutesWatched,averageViewDuration,averageViewPercentage,likes,comments,shares,subscribersGained,subscribersLost'


def window(days, **extra):
    start = fmt(end - dt.timedelta(days=days - 1))
    rows = report(startDate=start, endDate=fmt(end), metrics=metrics_full, **extra)
    if rows is None:
        rows = report(startDate=start, endDate=fmt(end), metrics=metrics_base, **extra)
    return rows


daily = window(28, dimensions='day', sort='day')
latest_day = None
if daily:
    nonzero = [r for r in daily if r.get('views')]
    latest_day = nonzero[-1]['day'] if nonzero else None
per7 = window(7, dimensions='video', sort='-views', maxResults=50)
per28 = window(28, dimensions='video', sort='-views', maxResults=50)
for rows, key in [(per7, 'last7'), (per28, 'last28')]:
    for r in rows or []:
        if r['video'] in videos:
            videos[r['video']][key] = {k: v for k, v in r.items() if k != 'video'}

# retention curves for the five strongest and three weakest Shorts of the last 28 days
shorts28 = [r for r in (per28 or []) if videos.get(r['video'], {}).get('isShortLikely')]
picks = [r['video'] for r in shorts28[:5]] + [r['video'] for r in shorts28[-3:] if r['video'] not in [x['video'] for x in shorts28[:5]]]
retention = {}
for vid in picks:
    rows = report(startDate=fmt(end - dt.timedelta(days=27)), endDate=fmt(end), metrics='audienceWatchRatio,relativeRetentionPerformance',
                  dimensions='elapsedVideoTimeRatio', filters=f'video=={vid}')
    if rows:
        retention[vid] = [{'at': r['elapsedVideoTimeRatio'], 'watchRatio': r['audienceWatchRatio'], 'vsSimilar': r['relativeRetentionPerformance']} for r in rows]

out = {
    'fetchedAt': dt.datetime.now(dt.timezone.utc).isoformat(timespec='seconds'),
    'analyticsWindowEnd': fmt(end), 'latestDayWithViews': latest_day,
    'channel': {'title': ch['snippet']['title'], **{k: int(v) for k, v in ch['statistics'].items() if v.isdigit()}},
    'dailyTotals28': daily, 'videos': videos, 'retention': retention,
    'errors': errors,
}
json.dump(out, open(OUT, 'w'), ensure_ascii=False, indent=1)
print(f'ok: {len(videos)} Videos, {len(retention)} Bindungskurven, {len(errors)} Fehler -> {OUT}')
