"""Compare each card with the notes taken from its sources. Costs no model tokens.

Usage: python3 -I tools/check_facts.py data/today.json /tmp/ed/notes [story-id ...]

Notes are *.md files made of blocks (format in RUNBOOK "How a run works"):
  URL: https://...
  OUTLET: Reuters
  READ: page | search
  - facts and "quotes" exactly as the source gives them

Flags: a source with no notes, and every number, quote or name in the card that none of its own
sources' notes contain. A flag is a question, not proof of an error (rounding, unit changes):
read the note, then fix the card or leave it. What it cannot see: a true number put in a wrong sentence.
"""
import json, pathlib, re, sys

FIELDS = ('headline', 'gist', 'must', 'what', 'bullets', 'why', 'forYou', 'other', 'more', 'since',
          'watch', 'figures', 'stat', 'quote')
WORDS = dict(zip('one two three four five six seven eight nine ten eleven twelve'.split(), range(1, 13)))
MONTHS = 'January February March April May June July August September October November December'
SKIP = set((MONTHS + ' Monday Tuesday Wednesday Thursday Friday Saturday Sunday The A An In On At For But And If '
            'It Its This That These Those India Indian Indians').split())


def clean(t):
    for a, b in (('\u2019', "'"), ('\u2018', "'"), ('\u201c', '"'), ('\u201d', '"'), ('\u2011', '-'),
                 ('\u2013', '-'), ('\u2212', '-'), ('\xa0', ' '), ('**', '')):
        t = t.replace(a, b)
    return re.sub(r'(?<=\d),(?=\d)', '', t)


def text(v):
    if isinstance(v, str): return v
    if isinstance(v, dict): return '\n'.join(text(x) for x in v.values())
    if isinstance(v, list): return '\n'.join(text(x) for x in v)
    return '' if v is None else str(v)


def numbers(t):
    found = {n.rstrip('0').rstrip('.') if '.' in n else n.lstrip('0') or '0'
             for n in re.findall(r'\d+(?:\.\d+)?', t)}
    return found | {str(n) for w, n in WORDS.items() if re.search(rf'\b{w}\b', t, re.I)}


def key(url):
    path, _, query = re.sub(r'^https?://(www\.|m\.)?', '', url.strip()).split('#')[0].partition('?')
    keep = [p for p in query.split('&') if p and not re.match(r'(utm_|fbclid|gclid|ref=)', p)]
    return (path.rstrip('/') + ('?' + '&'.join(keep) if keep else '')).lower()


def load(folder):
    notes = {}
    for f in sorted(pathlib.Path(folder).glob('**/*.md')):
        for block in re.split(r'(?m)^(?=URL:)', f.read_text()):
            m = re.match(r'URL:\s*(\S+)', block)
            if m: notes[key(m[1])] = notes.get(key(m[1]), '') + '\n' + clean(block[m.end():])
    return notes


def check(s, notes):
    out, own = [], ''
    for x in s.get('sources', []):
        n = notes.get(key(x.get('url', '')))
        if n is None: out.append(f'no notes for {x.get("name")} {x.get("url")}')
        else: own += n
    if not own: return out
    card = clean('\n'.join(text(s.get(k)) for k in FIELDS))
    have, low = numbers(own), re.sub(r'\s+', ' ', own).lower()
    digits = {n for n in numbers(re.sub(r'\b(' + '|'.join(WORDS) + r')\b', '', card, flags=re.I))}
    miss = sorted(digits - have, key=float)
    if miss: out.append('numbers not in notes: ' + ', '.join(miss))
    for q in re.findall(r'"([^"\n]{12,})"', card):
        if re.sub(r'\s+', ' ', q).strip(' .,').lower() not in low: out.append(f'quote not in notes: "{q}"')
    names = set()
    for m in re.finditer(r"\b[A-Z][a-z]+(?:[ -][A-Z][a-z]+)+\b", card):
        words = [w for w in re.split(r'[ -]', m[0]) if w not in SKIP]
        if words and any(w.lower() not in low for w in words): names.add(m[0])
    if names: out.append('names not in notes: ' + ', '.join(sorted(names)))
    return out


def main(argv):
    data, notes, only = json.loads(pathlib.Path(argv[1]).read_text()), load(argv[2]), set(argv[3:])
    stories = [s for s in data['stories'] if s.get('section') != 'review' and (not only or s['id'] in only)]
    bad = 0
    for s in stories:
        r = check(s, notes)
        if r:
            bad += 1
            print(f'{s["id"]}' + ''.join('\n  ' + x for x in r))
    print(f'{len(stories) - bad} of {len(stories)} cards match their notes; {bad} to look at')


if __name__ == '__main__':
    if len(sys.argv) < 3: sys.exit(__doc__)
    main(sys.argv)
