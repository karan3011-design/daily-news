"""Fetch one free photo from Wikimedia Commons for a story (RUNBOOK step 3o).

Look for candidates:  python3 -I tools/photo.py find "Dudhsagar falls train"
Fetch one:            python3 -I tools/photo.py get "File name.jpg" 2027-01-02-lead
`get` saves data/photos/<name>.jpg and prints the `photo` object; add `cap`, `alt` and `pos` yourself after looking at the picture, and
check the name in `credit` (write it in English letters).
One request at a time: Commons answers 429 to bursts, then wants a 10-minute wait."""
import html, io, json, os, re, subprocess, sys, time, urllib.parse as up
UA = 'DailyNewsPhotos/1.0 (a few requests a day) curl'
BASE = 'https://commons.wikimedia.org'
def get(url):
    r = subprocess.run(['curl', '-sSL', '-m', '60', '-A', UA, '-w', '\n%{http_code}', url], capture_output=True)
    body, code = r.stdout.rsplit(b'\n', 1)
    if code == b'429': sys.exit('Commons is limiting downloads (429). Wait 10 minutes, or publish without this photo.')
    if code != b'200': sys.exit(f'{code.decode()} for {url} {r.stderr.decode()[:200]}')
    return body
def text(h): return re.sub(r'\s+', ' ', html.unescape(re.sub('<[^>]+>', ' ', re.sub(r'<(style|script)\b.*?</\1>', ' ', h, flags=re.S)))).strip()
def find(q):
    h = get(BASE + '/w/index.php?' + up.urlencode({'title': 'Special:MediaSearch', 'search': q, 'type': 'image'})).decode()
    for x in dict.fromkeys(re.findall(r'/wiki/File:([^"?#]+\.(?:jpe?g|png))"', h, re.I)): print(up.unquote(html.unescape(x)))
def fetch(name, out):
    if not re.fullmatch(r'\d{4}-\d\d-\d\d-[a-z0-9-]+', out): sys.exit('name the photo like 2027-01-02-lead')
    from PIL import Image, ImageOps
    page = BASE + '/wiki/File:' + up.quote(re.sub('^File:', '', name).replace(' ', '_'))
    h = get(page).decode()
    body = h[h.index('id="file"'):]
    lic = re.search(r'creativecommons\.org/(licenses/(by|by-sa)/(\d\.\d)|publicdomain/(zero|mark)/1\.0)', body)
    t = text(body)
    if lic: lic = 'CC0' if lic[4] == 'zero' else 'Public domain' if lic[4] else f'CC {lic[2].upper()} {lic[3]}'
    elif re.search(r'(is|in) (in )?the public domain', t): lic = 'Public domain'
    else: sys.exit('No licence we can use (need CC BY, CC BY-SA, CC0 or public domain). Pick another photo.')
    a = re.search(r'\bAuthor (.+?) (?:Permission|Licensing|Camera location|Object location|Alternative names|Other versions|Attribution|Description)\b', t)
    author = re.sub('[\u200e\u200f\u202a-\u202e]', '', a[1]).split(' (')[0][:60].strip() if a else ''
    o = re.search(r'class="fullImageLink".*?href="([^"]+)"', h, re.S)
    url = html.unescape(o[1]); url = 'https:' + url if url.startswith('//') else url
    time.sleep(3)
    im = ImageOps.exif_transpose(Image.open(io.BytesIO(get(url)))).convert('RGB')
    if im.width < 900 or im.height < 800: sys.exit(f'Too small ({im.width} x {im.height}): it would look soft. Pick another photo.')
    im.thumbnail((1800, 1200))
    os.makedirs('data/photos', exist_ok=True); f = f'data/photos/{out}.jpg'
    im.save(f, quality=80, optimize=True, progressive=True)
    d = re.search(r'\bDate (.{0,60}?) (?:Source|Author)\b', t); desc = re.search(r'Description (.{0,300})', t)
    print(json.dumps({'src': f, 'credit': f'{author}, {lic}', 'url': page, 'alt': '', 'cap': '', 'pos': '50% 50%'}, ensure_ascii=False, indent=1))
    print('Taken:', d[1] if d else 'unknown', '| Says:', desc[1] if desc else '', '| Size:', im.size, os.path.getsize(f) // 1024, 'KB')
if len(sys.argv) == 3 and sys.argv[1] == 'find': find(sys.argv[2])
elif len(sys.argv) == 4 and sys.argv[1] == 'get': fetch(sys.argv[2], sys.argv[3])
else: sys.exit(__doc__)
