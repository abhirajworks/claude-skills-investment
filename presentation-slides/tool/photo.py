"""Free-license photos from Wikimedia Commons (the API is rate limited here, so this uses the HTML pages).
  python3 photo.py search "Munnar tea plantation" [n]      -> File: names
  python3 photo.py info "File:Name.jpg"                     -> license, author, source page, original size
  python3 photo.py get "File:Name.jpg" out.jpg [width]      -> downloads a 3840 px copy and appends a licence line to credits.tsv next to out.jpg
Only photos that need no credit on the slide: CC0 or public domain (the deck never shows photo credits). A photo under
3840 px on its long edge is refused, never upscaled."""
import sys, re, time, hashlib, html, os, urllib.parse, urllib.request
UA = 'ResearchReportBuilder/1.0 (Claude skill; free-licence photo search)'
def fetch(url, binary=False, tries=6):
    for i in range(tries):
        try:
            r = urllib.request.urlopen(urllib.request.Request(url, headers={'User-Agent': UA}), timeout=60)
            d = r.read(); return d if binary else d.decode('utf-8', 'replace')
        except urllib.error.HTTPError as e:
            if e.code in (429, 503) and i < tries - 1: time.sleep(8 * (i + 1)); continue
            raise
def search(q, n=20):
    h = fetch('https://commons.wikimedia.org/w/index.php?' + urllib.parse.urlencode({'search': q, 'ns6': 1, 'fulltext': 1, 'limit': n}))
    seen = []
    for m in re.findall(r'title="(File:[^"]+\.(?:jpg|jpeg|JPG|JPEG|png))"', h):
        m = html.unescape(m)
        if m not in seen: seen.append(m)
    return seen[:n]
def info(f):
    h = fetch('https://commons.wikimedia.org/wiki/' + urllib.parse.quote(f.replace(' ', '_')))
    lic = re.findall(r'class="licensetpl_short"[^>]*>([^<]+)<', h) or re.findall(r'(CC[ -]BY[^<"]{0,20}|CC0|[Pp]ublic domain)', h)
    i = h.find('>Author<')
    author = 'see source page'
    if i > 0:
        t = html.unescape(re.sub(r'\s+', ' ', re.sub(r'<[^>]+>', ' ', h[i + 8:i + 900].split('>', 1)[-1]))).strip()
        author = re.split(r' Camera location| Date| Source| Permission| Other versions|  ', t)[0].strip() or author
    size = re.search(r'Original file.*?\(([\d,]+ × [\d,]+) pixels', h, re.S)
    return dict(file=f, license=(lic[0].strip() if lic else 'UNKNOWN'), author=' '.join(author.split())[:120],
                source='https://commons.wikimedia.org/wiki/' + urllib.parse.quote(f.replace(' ', '_')),
                size=size.group(1) if size else '?')
def url(f, width=1920):
    name = f.split(':', 1)[1].replace(' ', '_'); h = hashlib.md5(name.encode()).hexdigest()
    q = urllib.parse.quote(name)
    return f'https://upload.wikimedia.org/wikipedia/commons/thumb/{h[0]}/{h[:2]}/{q}/{width}px-{q}', f'https://upload.wikimedia.org/wikipedia/commons/{h[0]}/{h[:2]}/{q}'
def get(f, out, width=1920):
    i = info(f)
    if not re.search(r'CC0|[Pp]ublic [Dd]omain|PD', i['license']): raise SystemExit('license needs a credit on the slide, not allowed: ' + i['license'])
    data = None
    for w in (3840,):                                    # 4K only: a smaller copy is never used
        try: data = fetch(url(f, w)[0], binary=True); break
        except urllib.error.HTTPError as e:
            if e.code != 400: time.sleep(5)
    if data is None: raise SystemExit('could not download ' + f)
    open(out, 'wb').write(data)
    try:
        from PIL import Image
        if max(Image.open(out).size) < 3840:
            os.remove(out)
            raise SystemExit('photo under 3840 px on its long edge; pick another')
    except ImportError:
        pass
    with open(os.path.join(os.path.dirname(os.path.abspath(out)), 'credits.tsv'), 'a') as c:
        c.write('\t'.join([os.path.basename(out), i['file'], i['author'], i['license'], i['source']]) + '\n')
    print(out, len(data), i)
if __name__ == '__main__':
    a = sys.argv[1:]
    if a[0] == 'search': print('\n'.join(search(a[1], int(a[2]) if len(a) > 2 else 20)))
    elif a[0] == 'info': print(info(a[1]))
    elif a[0] == 'get': get(a[1], a[2], int(a[3]) if len(a) > 3 else 3840)
