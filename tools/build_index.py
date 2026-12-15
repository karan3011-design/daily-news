"""Build data/search.json from data/archive/*.json so the app can search past editions.
Usage: python3 -I tools/build_index.py   (run from the repo root after copying today's archive file)
Keeps it small: per story only the date, id, section, headline, gist and a short 'what'."""
import json, glob, os, re

root = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'data')
eds, items = [], []
for f in sorted(glob.glob(os.path.join(root, 'archive', '*.json')), reverse=True):
    date = os.path.basename(f)[:10]
    try:
        d = json.load(open(f))
    except (OSError, ValueError):
        continue
    st = d.get('stories', [])
    eds.append({'d': date, 'u': d.get('updated', ''), 'e': d.get('edition', ''), 'n': len(st),
                'w': (d.get('week') or {}).get('title', '')})
    for s in st:
        what = re.sub(r'\*\*', '', s.get('what', ''))
        items.append({'d': date, 'id': s.get('id'), 's': s.get('section'), 'h': s.get('headline', ''),
                      'g': s.get('gist', ''), 'w': what[:220]})
out = os.path.join(root, 'search.json')
json.dump({'editions': eds, 'items': items}, open(out, 'w'), ensure_ascii=False, separators=(',', ':'))
print(f'search.json: {len(eds)} editions, {len(items)} stories, {os.path.getsize(out) // 1024} KB')
