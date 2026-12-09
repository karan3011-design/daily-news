"""Check data/today.json before publishing. Usage: python3 -I tools/validate.py data/today.json"""
import json, sys, os, glob, re
SECS = {'markets','econ-in','econ-gl','india','politics','world','tech','startups','social','review','etpicks'}
FIN = ('markets', 'econ-in', 'econ-gl')
d = json.load(open(sys.argv[1]))
err = []
for k in ('updated','edition','markets','calendar','stories','glossary'):
    if k not in d: err.append(f'missing top-level key {k}')
stories = d.get('stories', [])
ids = set()
for s in stories:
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
    if s.get('section') == 'social' and not s.get('platform'): err.append(f'{sid}: social story without platform')
    for x in s.get('sources', []):
        if not x.get('url','').startswith('https://'): err.append(f'{sid}: source without https url')
        if re.match(r'\s*(news report|news|article|report|source)\b', x.get('name',''), re.I): err.append(f'{sid}: generic source name "{x.get("name")}", use the publication name')
# 5-minute brief: exactly 10 ranked top stories with a short must line
tops = [s for s in stories if s.get('top')]
if len(tops) != 10: err.append(f'{len(tops)} top stories, want exactly 10')
if sorted(s.get('rank', 0) for s in tops) != list(range(1, len(tops) + 1)): err.append('top ranks must be 1..10 with no gaps')
for s in tops:
    m = s.get('must', '')
    if not m: err.append(f'{s.get("id")}: top story without must line')
    elif len(m.replace('**', '').split()) > 16: err.append(f'{s.get("id")}: must line over 16 words')
# Top 10 must not lean on one outlet: a story counts toward an outlet when that
# outlet is its only source; at most 2 such single-outlet top stories per outlet.
import re as _re
def _outlet(n): return _re.sub(r'\s*\(.*?\)|\s+via Bigdata\.com', '', n).strip().lower()
_solo = {}
for s in tops:
    outs = {_outlet(x.get('name', '')) for x in s.get('sources', [])}
    if len(outs) == 1: _solo.setdefault(outs.pop(), []).append(s.get('id'))
for _o, _ids in _solo.items():
    if len(_ids) > 2: err.append(f"top 10 leans on {_o}: {len(_ids)} top stories sourced only from it ({', '.join(_ids)}); max 2")
# What changed since yesterday: repeated ids need `since`
here = os.path.dirname(os.path.abspath(sys.argv[1]))
day = d.get('updated', '')[:10]
prev = sorted(f for f in glob.glob(os.path.join(here, 'archive', '*.json')) if os.path.basename(f)[:10] < day)
if prev:
    old = {s.get('id') for s in json.load(open(prev[-1])).get('stories', [])}
    for s in stories:
        if s.get('id') in old and not s.get('since'): err.append(f'{s.get("id")}: was in {os.path.basename(prev[-1])}, needs a since line')
# Story count: one morning edition a day
core = [s for s in stories if s.get('section') not in ('review', 'social', 'etpicks')]
etr = [s for s in stories if s.get('section') == 'etpicks']
if len(etr) > 6: err.append(f'{len(etr)} ET reads, want 0-6')
n, fin = len(core), sum(1 for s in core if s.get('section') in FIN)
soc = sum(1 for s in stories if s.get('section') == 'social')
if 'morning' in d.get('edition', '').lower():
    if not 58 <= n <= 65: err.append(f'{n} core stories, want 58-65 in the morning edition')
    if fin < 29: err.append(f'{fin} markets/economy stories, want at least 29')
    if not 5 <= soc <= 8: err.append(f'{soc} social stories, want 5-8')
# What's on today: list of {time, where, what}
if 'today' not in d: err.append('missing top-level key today (use [] only if nothing is scheduled)')
for e in d.get('today', []):
    if not e.get('time') or not e.get('what'): err.append(f'today entry missing time/what: {e}')
    if e.get('where') not in (None, 'India', 'Global', 'US', 'Europe', 'Asia'): err.append(f'today entry bad where: {e.get("where")}')
# Explainers
ex = d.get('explainers') or []
if not 3 <= len(ex) <= 6: err.append(f'{len(ex)} explainers, want 3-6')
for e in ex:
    eid = e.get('id', '?')
    for k in ('id', 'title', 'dek', 'timeline', 'storyIds', 'sources'):
        if not e.get(k): err.append(f'explainer {eid}: missing {k}')
    if len(e.get('timeline', [])) < 3: err.append(f'explainer {eid}: timeline needs 3+ entries')
    for t in e.get('timeline', []):
        if not t.get('when') or not t.get('what'): err.append(f'explainer {eid}: timeline entry missing when/what')
    for i in e.get('storyIds', []):
        if i not in ids: err.append(f'explainer {eid}: points to missing story {i}')
# Startup money
f = d.get('funding')
if not f: err.append('missing funding block (startup money)')
else:
    if not f.get('period') or not f.get('sources'): err.append('funding: needs period and sources')
    deals = f.get('deals', [])
    if not 8 <= len(deals) <= 15: err.append(f'funding: {len(deals)} deals, want 8-15')
    for x in deals:
        if not x.get('company') or not x.get('amount') or x.get('where') not in ('India', 'Global'): err.append(f'funding deal incomplete: {x}')
    if len(f.get('sectors', [])) < 3: err.append('funding: want at least 3 sectors')
def log_check(name, key, entries, need):
    if not entries: err.append(f'missing {name}'); return
    if need:
        seen = {c.get(key) for c in entries}
        if need - seen: err.append(f'{name} missing: {sorted(need - seen)}')
    for c in entries:
        if not (c.get('lead') or c.get('item')): err.append(f'{name} entry without headline: {c}')
        st = c.get('status')
        if st == 'covered':
            if c.get('storyId') not in ids: err.append(f'{name}: "{c.get("lead") or c.get("item")}" points to missing story {c.get("storyId")}')
        elif st == 'dropped':
            if not c.get('reason'): err.append(f'{name}: "{c.get("lead") or c.get("item")}" dropped without a reason')
        else: err.append(f'{name}: bad status {st}')
# Must-cover front-page check
OUTLETS = {'ET', 'Mint', 'Moneycontrol', 'Reuters', 'WSJ', 'Bloomberg', 'The Hindu', 'Indian Express', 'BBC'}
OUTLETS |= {'ET Startups', 'Mint Startups', 'Moneycontrol Startups', 'Inc42', 'Entrackr', 'TechCrunch'}  # startups must-cover
log_check('coverage', 'outlet', d.get('coverage'), OUTLETS)
# ET picks
etp = d.get('etpicks') or []
log_check('etpicks', 'newsletter', etp, None)
if etp and len(etp) < 8: err.append(f'etpicks: {len(etp)} items, want 12-18')
for s in etr:
    if not any(e.get('storyId') == s.get('id') for e in etp): err.append(f'{s.get("id")}: ET read not logged in etpicks')
print('\n'.join(err) or f'OK: {n} core stories ({fin} finance) + {soc} social, 10 top, {len(ex)} explainers, {len(d.get("today", []))} today, {len(d.get("coverage") or [])} leads, {len(etp)} ET picks, {len(etr)} ET reads')
sys.exit(1 if err else 0)
