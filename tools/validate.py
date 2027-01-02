"""Check data/today.json before publishing. Usage: python3 -I tools/validate.py data/today.json"""
import json, sys, os, glob, re
SECS = {'markets','econ-in','econ-gl','india','politics','world','tech','startups','jobs','sport','culture','health','climate','notable','social','review','etpicks','deep'}
FIN = ('markets', 'econ-in', 'econ-gl')
LIFE = ('sport', 'culture', 'health', 'climate')
# Sites too small or too machine-made to carry a story alone (RUNBOOK section 4)
WEAK = {'multibagg ai', 'nation press', 'tech times', 'indian opinion', 'asia daily', 'lapaas voice', 'news minimalist', 'briev', 'discovery alert'}
KINDS = {'Trend', 'Company story', 'Tech and AI', 'World', 'Wildcard'}
ANGLES = {'funding', 'company', 'trend', 'shutdown', 'product', 'people', 'policy'}
STOCK = {'the details', 'details', 'background', 'the background', 'the numbers', 'what it means', 'the bigger picture', 'context', 'why it matters'}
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
    for k in ('section','time','headline','gist','what','bullets','sources','addedAt'):
        if not s.get(k): err.append(f'{sid}: missing {k}')
    if s.get('section') not in SECS: err.append(f'{sid}: bad section {s.get("section")}')
    if len(s.get('headline','').split()) > 16: err.append(f'{sid}: headline too long')
    if len(s.get('bullets', [])) > 3: err.append(f'{sid}: more than 3 bullets')
    # Read more: 3-4 paragraphs, ~150-250 words; collapsed summary stays crisp
    more = s.get('more') or []
    if isinstance(more, str): more = [more]
    mw = sum(len(p.split()) for p in more)
    labels = [m.group(1).strip() for p in more if (m := re.match(r'\*\*(.+?)[.?:]?\*\*', p))]
    for l in labels:
        if l.lower() in STOCK: err.append(f'{sid}: "{l}" says nothing, write a label for this paragraph (RUNBOOK section 5)')
        if len(l) > 40: err.append(f'{sid}: label "{l}" is over 40 characters')
    if s.get('section') == 'deep':
        if len(labels) > 2: err.append(f'{sid}: a feature reads as a story, max 2 labels')
        # features: free ones need a full read-more; paywalled ones only have a free preview, so it is optional
        if mw > 420: err.append(f'{sid}: feature read-more has {mw} words, max 400')
        if s.get('paywall') is False and mw < 230: err.append(f'{sid}: free feature read-more has {mw} words, want 250-400')
        if not isinstance(s.get('paywall'), bool): err.append(f'{sid}: feature needs paywall true/false')
        st, q = s.get('stat'), s.get('quote')
        if st is not None and not (isinstance(st, dict) and 0 < len(str(st.get('value') or '')) <= 10 and 0 < len(str(st.get('label') or '').split()) <= 10):
            err.append(f'{sid}: stat needs value (max 10 characters) and label (max 8 words), or leave it out')
        if q is not None and not (isinstance(q, dict) and q.get('by') and 0 < len(str(q.get('text') or '').split()) <= 30):
            err.append(f'{sid}: quote needs text (max 25 words) and by, or leave it out')
        if s.get('kind') not in KINDS: err.append(f'{sid}: feature kind must be one of {sorted(KINDS)}')
        if len(s.get('bullets', [])) < 2: err.append(f'{sid}: feature needs 2-3 bullets')
    else:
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
topfin = sum(1 for s in tops if s.get('section') in FIN)
if topfin > 4: err.append(f'{topfin} markets/economy stories in the top 10, max 4')
topfeat = [s for s in tops if s.get('section') == 'deep']
if len(topfeat) != 1 or topfeat[0].get('paywall') is not False: err.append('top 10 needs exactly one feature (section deep), free to read')
# Photos: lead and top feature only, free licence, credited, file in the repo (RUNBOOK step 3o)
for s in stories:
    p = s.get('photo')
    if p is None: continue
    sid = s.get('id', '?')
    if not (s.get('top') and (s.get('rank') == 1 or s.get('section') == 'deep')): err.append(f'{sid}: photos go only on the lead and the top-10 feature')
    if not isinstance(p, dict): err.append(f'{sid}: photo must be an object'); continue
    for k in ('src', 'alt', 'cap', 'credit', 'url'):
        if not p.get(k): err.append(f'{sid}: photo without {k}')
    src = str(p.get('src', ''))
    if not re.fullmatch(r'data/photos/[a-z0-9-]+\.jpg', src) or not os.path.exists(src): err.append(f'{sid}: photo file {src} not found in data/photos')
    elif os.path.getsize(src) > 450_000: err.append(f'{sid}: photo file is over 450 KB')
    if not re.search(r'\w.*, (CC BY(-SA)? \d\.\d|CC0|Public domain)$', str(p.get('credit', ''))): err.append(f'{sid}: photo credit must read "Name, CC BY-SA 4.0" (or CC BY, CC0, Public domain)')
    if not str(p.get('url', '')).startswith('https://commons.wikimedia.org/wiki/File:'): err.append(f'{sid}: photo url must be its Wikimedia Commons page')
    if not str(p.get('cap', '')).startswith('File photo'): err.append(f'{sid}: photo caption must start with "File photo"')
    if len(str(p.get('cap', '')).split()) > 20: err.append(f'{sid}: photo caption over 20 words')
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
# Sources: markets/economy stories and the news in the top 10 need two outlets; few others may rest on one
one = []
for s in stories:
    if s.get('section') in ('deep', 'etpicks', 'review', 'social'): continue
    outs = {_outlet(x.get('name', '')) for x in s.get('sources', [])}
    if outs and outs <= WEAK: err.append(f'{s.get("id")}: rests only on {", ".join(sorted(outs))}, add a known outlet or a primary source')
    if len(outs) > 1: continue
    one.append(s.get('id'))
    if s.get('section') in FIN or s.get('top'): err.append(f'{s.get("id")}: one source, want a second independent outlet (RUNBOOK section 4)')
if len(one) > 15: err.append(f'{len(one)} news stories rest on one source, max 15: {", ".join(one)}')
# Links go to the article, not to a feed page or a list of headlines
FEED = re.compile(r'rss-parrot\.net|feeder\.co/|//feeds?\.|/rss\b|/ai-news-today|/llms\.txt', re.I)
for s in stories:
    for x in s.get('sources', []):
        if FEED.search(x.get('url', '')): err.append(f'{s.get("id")}: {x.get("name")} links to a feed page, use the article link the feed gives (RUNBOOK section 4)')
# The page is public: nothing may read as if it is about the owner (RUNBOOK, top)
for s in stories:
    for k in ('forYou', 'why'):
        m = re.search(r"\b(you|your|yours|you['\u2019]\w+)\b", s.get(k) or '', re.I)
        if m: err.append(f'{s.get("id")}: {k} says "{m.group(0)}", write it for any reader ("Large-cap funds slipped", not "Your funds slipped")')
flat = [s.get('id') for s in stories if re.search(r'(little|no) (direct )?(effect|impact)', s.get('forYou') or s.get('why') or '', re.I)]
if len(flat) > 2: err.append(f'"little direct effect" on {len(flat)} stories, at most 2: say who is affected and how ({", ".join(map(str, flat))})')
if re.search(r'\bzerodha kite\b|\(kite\)|\bkite data\b|kite\.zerodha|\bon kite\b', json.dumps(d), re.I): err.append('names the market connector: write "exchange data"')
# What the best briefings do: why it matters on every top story, the other side on disputed ones
for s in tops:
    w = s.get('forYou') if s.get('section') in FIN else s.get('why')
    if not w: err.append(f'{s.get("id")}: top story without {"forYou" if s.get("section") in FIN else "why"} (why it matters)')
for s in stories:
    if s.get('top') and s.get('why') and not 8 <= len(s['why'].split()) <= 40: err.append(f'{s.get("id")}: why wants 8-40 words')
    o = s.get('other')
    if o is not None and not (isinstance(o, dict) and o.get('who') and 6 <= len(str(o.get('text') or '').split()) <= 50):
        err.append(f'{s.get("id")}: other needs who and text (6-50 words), or leave it out')
if 'morning' in d.get('edition', '').lower() and sum(1 for s in stories if s.get('other')) < 3: err.append('fewer than 3 stories give the other side (`other`, RUNBOOK section 5)')
# Prices carry their date
for m in d.get('markets', []):
    if not m.get('at') or len(m['at']) > 13: err.append(f'market {m.get("name")}: needs at, when the price was taken ("Dec 24", "6:52 am")')
# Chart of the day
c = d.get('chart')
if 'morning' in d.get('edition', '').lower() and not c: err.append('missing chart of the day (RUNBOOK step 3n)')
if c:
    pts = c.get('points') or []
    if not c.get('title') or not c.get('dek') or not c.get('sources'): err.append('chart: needs title, dek and sources')
    if c.get('kind') not in ('line', 'bars'): err.append('chart: kind is line or bars')
    if any(not p.get('x') or not isinstance(p.get('y'), (int, float)) for p in pts): err.append('chart: every point needs x (text) and y (number)')
    elif c.get('kind') == 'line' and not 8 <= len(pts) <= 70: err.append(f'chart: a line wants 8-70 points, has {len(pts)}')
    elif c.get('kind') == 'bars' and (not 3 <= len(pts) <= 7 or min(p['y'] for p in pts) < 0): err.append('chart: bars want 3-7 values, none below zero')
    if c.get('storyId') and c['storyId'] not in ids: err.append(f'chart: points to missing story {c["storyId"]}')
# What changed since yesterday: repeated ids need `since`
here = os.path.dirname(os.path.abspath(sys.argv[1]))
day = d.get('updated', '')[:10]
prev = sorted(f for f in glob.glob(os.path.join(here, 'archive', '*.json')) if os.path.basename(f)[:10] < day)
STOP = set('with from that this after says will have their into over more than year years first india indian america american under about what when which they been were your'.split())
def _words(h):
    h = h.lower().replace('\u2019', "'").replace("'s", '').replace('-', '')
    return {re.sub(r'(ing|ed|s)$', '', x) for x in re.findall(r'[a-z]{4,}|\d[\d.,]*', h) if x not in STOP}
def _links(s): return {x.get('url') for x in s.get('sources', []) if not FEED.search(x.get('url', ''))}
told = set()
for f in reversed(prev[-3:]):
    for o in json.load(open(f)).get('stories', []):
        if o.get('section') in ('review', 'deep'): continue
        for s in stories:
            if s.get('section') in ('review', 'deep') or s.get('since') or s.get('id') in told: continue
            if s.get('id') == o.get('id'):
                told.add(s.get('id')); err.append(f'{s.get("id")}: was in {os.path.basename(f)}, needs a since line'); continue
            a, b = _words(s.get('headline', '')), _words(o.get('headline', ''))
            both = len(a & b)
            if (both >= 4 and both >= .8 * min(len(a), len(b))) or (both >= 3 and _links(s) & _links(o)):
                told.add(s.get('id')); err.append(f'{s.get("id")}: looks like {o.get("id")} in {os.path.basename(f)}; drop it, or use that id with a since line that says what is new')
# Features: 4-6 a day, at most one paywalled, never one already run in any past edition (same id or same link)
deep = [s for s in stories if s.get('section') == 'deep']
if 'morning' in d.get('edition', '').lower() and not 4 <= len(deep) <= 6: err.append(f'{len(deep)} features, want 4-6 (RUNBOOK step 3i)')
if sum(1 for s in deep if s.get('paywall')) > 1: err.append('more than one paywalled feature, max 1')
for f in prev:
    for o in json.load(open(f)).get('stories', []):
        if o.get('section') != 'deep': continue
        ou = {x.get('url') for x in o.get('sources', [])}
        for s in deep:
            if s.get('id') == o.get('id') or ou & {x.get('url') for x in s.get('sources', [])}:
                err.append(f'{s.get("id")}: feature already ran in {os.path.basename(f)}')
# Features stay fresh: published at most 30 days ago, the one in the top 10 at most 14
import datetime as _d
for s in deep:
    try:
        ed = _d.date.fromisoformat(day)
        pub = _d.datetime.strptime(f'{s.get("time", "")} {ed.year}', '%b %d %Y').date()
        if pub > ed + _d.timedelta(days=1): pub = pub.replace(year=ed.year - 1)
    except ValueError:
        err.append(f'{s.get("id")}: feature time must be its publication date, like "Dec 22"'); continue
    age, cap = (ed - pub).days, 14 if s.get('top') else 30
    if age > cap: err.append(f'{s.get("id")}: feature is {age} days old, max {cap}{" in the top 10" if s.get("top") else ""}')
# Running stories: none may vanish without a word
RUNNING = {'Russia-Ukraine war', 'Gulf war and oil', 'Israel, Lebanon and Gaza', 'US-China', 'RBI, inflation and the rupee'}
run = d.get('running') or []
if 'morning' in d.get('edition', '').lower():
    need = set(RUNNING)
    if prev: need |= {r.get('topic') for r in json.load(open(prev[-1])).get('running') or [] if r.get('status') != 'ended'}
    if need - {r.get('topic') for r in run}: err.append(f'running stories not checked: {sorted(need - {r.get("topic") for r in run})} (RUNBOOK step 3l)')
for r in run:
    if r.get('status') == 'covered':
        if r.get('storyId') not in ids: err.append(f'running {r.get("topic")}: points to missing story {r.get("storyId")}')
    elif r.get('status') not in ('quiet', 'ended') or not r.get('reason'): err.append(f'running {r.get("topic")}: status covered with storyId, or quiet/ended with a reason that says what you searched')
wb = [x for x in d.get('coverage') or [] if x.get('outlet') == 'World briefing']
if 'morning' in d.get('edition', '').lower() and (len(wb) < 6 or len({x.get('via') for x in wb}) < 2): err.append('World briefing: log at least 6 leads from 2 briefings (via) in coverage (RUNBOOK step 3l)')
if 'morning' in d.get('edition', '').lower() and day >= '2027-01-03' and sum(x.get('via') == 'UN News' for x in wb) < 3: err.append('World briefing: log 3 items with via "UN News" (RUNBOOK step 3l)')
# Trend of the week (written Mondays, carried forward the rest of the week)
t = d.get('trend')
if 'morning' in d.get('edition', '').lower() and not t: err.append('missing trend (trend of the week; carry it forward if not Monday)')
if t:
    for k in ('week', 'title', 'dek', 'numbers', 'body', 'sources'):
        if not t.get(k): err.append(f'trend: missing {k}')
    if len(t.get('title', '').split()) > 8: err.append('trend: title over 8 words')
    if not 3 <= len(t.get('numbers', [])) <= 5: err.append('trend: want 3-5 numbers')
    for n in t.get('numbers', []):
        if not n.get('label') or not n.get('value'): err.append(f'trend number missing label/value: {n}')
    tw = sum(len(p.split()) for p in t.get('body', []))
    if not 2 <= len(t.get('body', [])) <= 4 or not 80 <= tw <= 250: err.append(f'trend: body wants 2-4 paragraphs, 80-250 words (has {len(t.get("body", []))}, {tw})')
    if len(t.get('sources', [])) < 2: err.append('trend: want at least 2 sources')
    for i in t.get('storyIds', []):
        if i not in ids: err.append(f'trend: points to missing story {i}')
# Big moves (startups: IPO filings, shutdowns, layoffs, down rounds), 0-6 one-liners
mv = d.get('moves') or []
if len(mv) > 6: err.append(f'{len(mv)} big moves, want 0-6')
for m in mv:
    if m.get('kind') not in ('IPO filing', 'Shutdown', 'Layoffs', 'Down round', 'Acquisition'): err.append(f'move: bad kind {m.get("kind")}')
    if m.get('where') not in ('India', 'Global'): err.append(f'move: bad where {m.get("where")}')
    if not m.get('what') or len(m.get('what', '').replace('**', '').split()) > 20: err.append(f'move: what missing or over 20 words: {m.get("what")}')
    if m.get('storyId') and m['storyId'] not in ids: err.append(f'move: points to missing story {m["storyId"]}')
    if not m.get('storyId') and not str(m.get('url', '')).startswith('https://'): err.append(f'move: needs storyId or https url: {m.get("what")}')
# Story count: one morning edition a day
core = [s for s in stories if s.get('section') not in ('review', 'social', 'etpicks', 'deep', 'notable') + LIFE]
etr = [s for s in stories if s.get('section') == 'etpicks']
if len(etr) > 6: err.append(f'{len(etr)} ET reads, want 0-6')
n, fin = len(core), sum(1 for s in core if s.get('section') in FIN)
soc = sum(1 for s in stories if s.get('section') == 'social')
if 'morning' in d.get('edition', '').lower():
    if not 40 <= n <= 48: err.append(f'{n} core stories, want 40-48 in the morning edition')
    if not 15 <= fin <= 19: err.append(f'{fin} markets/economy stories, want 15-19')
    if not 2 <= soc <= 4: err.append(f'{soc} social stories, want 2-4')
    # A city story a day on top of the India stories (from Jan 3)
    if d.get('updated', '')[:10] >= '2027-01-03':
        cities = [s for s in stories if s.get('city')]
        if len(cities) != 1 or cities[0].get('section') != 'india': err.append(f'{len(cities)} city stories, want exactly one, in section india with `city` set')
        rest = sum(1 for s in stories if s.get('section') == 'india' and not s.get('city'))
        if rest < 5: err.append(f'{rest} India stories besides the city story, want at least 5')
        past = [json.load(open(f)) for f in sorted(glob.glob(os.path.join(os.path.dirname(os.path.abspath(sys.argv[1])), 'archive', '*.json'))) if os.path.basename(f)[:10] < d['updated'][:10]][-3:]
        used = {s['city'] for o in past for s in o.get('stories', []) if s.get('city')}
        if cities and cities[0]['city'] in used: err.append(f'city story: {cities[0]["city"]} ran in the last three editions, pick another city')
    st = [s for s in core if s.get('section') == 'startups']
    if not 4 <= len(st) <= 6: err.append(f'{len(st)} startups stories, want 4-6')
    for s in st:
        if s.get('angle') not in ANGLES: err.append(f'{s.get("id")}: startups story needs an angle, one of {sorted(ANGLES)}')
    raised = sum(1 for s in st if s.get('angle') == 'funding')
    if raised > 2: err.append(f'{raised} startups stories about funding, max 2; put the rest in the funding table')
    jobs = sum(1 for s in core if s.get('section') == 'jobs')
    if not 2 <= jobs <= 5: err.append(f'{jobs} jobs stories, want 2-5 (RUNBOOK step 3k)')
    nb = sum(1 for s in stories if s.get('section') == 'notable')
    if not 1 <= nb <= 3: err.append(f'{nb} also-notable stories, want 1-3 (RUNBOOK step 3l)')
    life = [s.get('section') for s in stories if s.get('section') in LIFE]
    if not 4 <= len(life) <= 6: err.append(f'{len(life)} sport, culture, health and climate stories, want 4-6 (RUNBOOK step 3m)')
    if day >= '2027-01-03':
        # not only cricket and chess: another sport at least every second edition
        games = [s.get('game') for s in stories if s.get('section') == 'sport']
        if not all(games): err.append('sport story without game ("cricket", "football")')
        last = [s.get('game') for s in json.load(open(prev[-1])).get('stories', []) if s.get('section') == 'sport'] if prev else []
        if not any(g and g not in ('cricket', 'chess') for g in games + last): err.append('no sport but cricket or chess today or in the last edition, add another (RUNBOOK step 3m)')
        # start-up news from more than one desk
        lead = lambda s: _outlet((s.get('sources') or [{}])[0].get('name', ''))
        for o in {lead(s) for s in st}:
            if sum(lead(s) == o for s in st) > 2: err.append(f'more than 2 startups stories rest mainly on {o} (RUNBOOK step 3f)')
        if len({lead(s) for s in core if s.get('section') in ('startups', 'jobs')}) < 3: err.append('startups and jobs use fewer than 3 main outlets (RUNBOOK step 3f)')
    for x in ('sport', 'climate'):
        if x not in life: err.append(f'no {x} story, want at least one a day (RUNBOOK step 3m)')
# What's on today: list of {time, where, what}
if 'today' not in d: err.append('missing top-level key today (use [] only if nothing is scheduled)')
for e in d.get('today', []):
    if not e.get('time') or not e.get('what'): err.append(f'today entry missing time/what: {e}')
    if e.get('where') not in (None, 'India', 'Global', 'US', 'Europe', 'Asia'): err.append(f'today entry bad where: {e.get("where")}')
# Weekday market holiday: the page needs marketHoliday, or the brief says the market is open
hol = d.get('marketHoliday')
shut = any(e.get('where') == 'India' and re.search(r'\b(NSE|BSE|stock markets?|stock exchanges?)\b.*\b(closed|shut)\b', e.get('what', ''), re.I) for e in d.get('today', []))
if shut and not hol: err.append('today says Indian markets are closed: set marketHoliday to the holiday name (RUNBOOK step 3c)')
if hol and not shut: err.append('marketHoliday is set but today does not list the NSE/BSE closure: remove it or add the entry')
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
    sw = len(f.get('summary', '').split())
    if not 8 <= sw <= 30: err.append(f'funding: summary has {sw} words, want one sentence of 8-30; single deals go in the list')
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
            r = str(c.get('reason', '')).lower()
            if name == 'coverage' and any(w in r for w in ('paywall', 'blocked', 'no free', 'not reachable')) and not any(w in r for w in ('searched', 'minor')):
                err.append(f'coverage: "{c.get("lead")}" dropped as paywalled/blocked: search for a free copy first and say "searched" in the reason (RUNBOOK step 3l)')
        else: err.append(f'{name}: bad status {st}')
# Must-cover front-page check
OUTLETS = {'ET', 'Mint', 'Moneycontrol', 'Reuters', 'WSJ', 'Bloomberg', 'The Hindu', 'Indian Express', 'BBC'}
OUTLETS |= {'World briefing'}  # two outside world briefings, step 3l
OUTLETS |= {'ET Startups', 'Mint Startups', 'Moneycontrol Startups', 'Inc42', 'Entrackr', 'TechCrunch'}  # startups must-cover
log_check('coverage', 'outlet', d.get('coverage'), OUTLETS)
# ET picks
etp = d.get('etpicks') or []
log_check('etpicks', 'newsletter', etp, None)
if etp and len(etp) < 8: err.append(f'etpicks: {len(etp)} items, want 12-18')
for s in etr:
    if not any(e.get('storyId') == s.get('id') for e in etp): err.append(f'{s.get("id")}: ET read not logged in etpicks')
# "Why it matters" on finance stories: forYou line + 1-4 impact tags
HITDIR = (None, '', 'up', 'down', 'mixed')
for s in stories:
    if s.get('section') not in FIN: continue
    sid, fy = s.get('id', '?'), s.get('forYou', '')
    if not fy: err.append(f'{sid}: finance story needs a forYou line (why it matters)'); continue
    if not 8 <= len(fy.replace('**', '').split()) <= 32: err.append(f'{sid}: forYou wants 8-32 words')
    h = s.get('hits') or []
    if not 1 <= len(h) <= 4: err.append(f'{sid}: hits wants 1-4 tags (rates, rupee, sectors…)')
    for x in h:
        if not isinstance(x, dict) or not x.get('on') or len(x['on'].split()) > 3: err.append(f'{sid}: bad hit {x}, want {{on: "Rupee", dir: "down"}}')
        elif x.get('dir') not in HITDIR: err.append(f'{sid}: hit dir must be up, down or mixed: {x}')
# Sunday week in review: 5-8 review stories with a week timeline, plus the `week` block
import datetime as _dt
try: _sun = _dt.date.fromisoformat(day).weekday() == 6
except ValueError: _sun = False
rv = [s for s in stories if s.get('section') == 'review']
wk = d.get('week')
if _sun and 'morning' in d.get('edition', '').lower():
    if not 5 <= len(rv) <= 8: err.append(f'Sunday: {len(rv)} week-in-review stories, want 5-8')
    if not wk: err.append('Sunday: missing week block (week in review)')
if rv and not _sun: err.append('review stories only go in the Sunday edition')
for s in rv:
    tl = s.get('timeline') or []
    if not 2 <= len(tl) <= 7 or any(not x.get('when') or not x.get('what') for x in tl):
        err.append(f'{s.get("id")}: review story wants a timeline of 2-7 {{when, what}} steps through the week')
if wk:
    for k in ('title', 'dek', 'numbers', 'next'):
        if not wk.get(k): err.append(f'week: missing {k}')
    if not 3 <= len(wk.get('numbers', [])) <= 6: err.append('week: want 3-6 numbers (how markets ended the week)')
    for x in wk.get('numbers', []):
        if not x.get('label') or not x.get('value'): err.append(f'week number missing label/value: {x}')
    if not 2 <= len(wk.get('next', [])) <= 6: err.append('week: next wants 2-6 dated items for the coming week')
print('\n'.join(err) or f'OK: {n} core stories ({fin} finance) + {soc} social, 10 top, {len(ex)} explainers, {len(d.get("today", []))} today, {len(d.get("coverage") or [])} leads, {len(etp)} ET picks, {len(etr)} ET reads, {len(deep)} features, trend {"yes" if t else "no"}, {len(mv)} big moves, {len(rv)} week-in-review')
sys.exit(1 if err else 0)
