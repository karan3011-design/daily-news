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
    # Read more: 3-4 paragraphs, ~150-250 words; collapsed summary stays crisp
    more = s.get('more') or []
    if isinstance(more, str): more = [more]
    mw = sum(len(p.split()) for p in more)
    if not 140 <= mw <= 280: err.append(f'{sid}: read-more has {mw} words, want 150-250')
    if len(more) < 3: err.append(f'{sid}: read-more needs 3-4 paragraphs, has {len(more)}')
    if len(s.get('what', '').split()) > 60: err.append(f'{sid}: what is too long, keep the summary crisp')
    for x in s.get('sources', []):
        if not x.get('url','').startswith('https://'): err.append(f'{sid}: source without https url')
tops = [s for s in d.get('stories', []) if s.get('top')]
if not 6 <= len(tops) <= 10: err.append(f'{len(tops)} top stories, want 6-10')
# Story count: one morning edition a day (55-60 stories, about half finance)
n = sum(1 for s in d.get('stories', []) if s.get('section') != 'review')  # Sunday review is extra
fin = sum(1 for s in d.get('stories', []) if s.get('section') in ('markets', 'econ-in', 'econ-gl'))
if 'morning' in d.get('edition', '').lower():
    if not 53 <= n <= 62: err.append(f'{n} stories, want 55-60 in the morning edition')
    if fin < 28: err.append(f'{fin} markets/economy stories, want at least 28')
# What's on today: list of {time, where, what}
if 'today' not in d: err.append('missing top-level key today (use [] only if nothing is scheduled)')
for e in d.get('today', []):
    if not e.get('time') or not e.get('what'): err.append(f'today entry missing time/what: {e}')
    if e.get('where') not in (None, 'India', 'Global', 'US', 'Europe', 'Asia'): err.append(f'today entry bad where: {e.get("where")}')
# Must-cover front-page check
OUTLETS = {'ET', 'Mint', 'Moneycontrol', 'Reuters', 'WSJ', 'Bloomberg'}
cov = d.get('coverage')
if not cov: err.append('missing coverage (front-page must-cover log)')
else:
    seen = {c.get('outlet') for c in cov}
    if OUTLETS - seen: err.append(f'coverage missing outlets: {sorted(OUTLETS - seen)}')
    for c in cov:
        if not c.get('lead'): err.append(f'coverage entry without lead: {c}')
        st = c.get('status')
        if st == 'covered':
            if c.get('storyId') not in ids: err.append(f'coverage: "{c.get("lead")}" points to missing story {c.get("storyId")}')
        elif st == 'dropped':
            if not c.get('reason'): err.append(f'coverage: "{c.get("lead")}" dropped without a reason')
        else: err.append(f'coverage: bad status {st}')
print('\n'.join(err) or f'OK: {len(ids)} stories ({fin} finance), {len(tops)} top, {len(d.get("today", []))} today, {len(cov or [])} leads checked')
sys.exit(1 if err else 0)
