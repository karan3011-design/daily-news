"""Check data/today.json before publishing. Usage: python3 -I tools/validate.py data/today.json"""
import json, sys
SECS = {'markets','econ-in','econ-gl','india','politics','world','tech','startups','review'}
d = json.load(open(sys.argv[1]))
err = []
for k in ('updated','edition','brief','markets','calendar','stories','glossary'):
    if k not in d: err.append(f'missing top-level key {k}')
ids = set()
for s in d.get('stories', []):
    sid = s.get('id', '?')
    if sid in ids: err.append(f'duplicate id {sid}')
    ids.add(sid)
    for k in ('section','time','headline','gist','what','bullets','why','sources','addedAt'):
        if not s.get(k): err.append(f'{sid}: missing {k}')
    if s.get('section') not in SECS: err.append(f'{sid}: bad section {s.get("section")}')
    if len(s.get('headline','').split()) > 16: err.append(f'{sid}: headline too long')
    if len(s.get('bullets', [])) > 3: err.append(f'{sid}: more than 3 bullets')
    for x in s.get('sources', []):
        if not x.get('url','').startswith('https://'): err.append(f'{sid}: source without https url')
tops = [s for s in d.get('stories', []) if s.get('top')]
if not 6 <= len(tops) <= 10: err.append(f'{len(tops)} top stories, want 6-10')
print('\n'.join(err) or f'OK: {len(ids)} stories, {len(tops)} top')
sys.exit(1 if err else 0)
