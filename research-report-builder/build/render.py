#!/usr/bin/env python3
"""Render a long-form A4 report (photo openers, exhibits, live page links, running footers).

  REPORT_ROOT=/path/to/project python3 render.py          -> <root>/out/<out_name from report.json>
  REPORT_ROOT=/path/to/project python3 render.py --only S04 -> <root>/sections/S04/preview.pdf + png/

Pass 1 renders with hidden markers and reads which page each id lands on.
Pass 2 fills cross-reference page numbers, then a footer layer is stamped on.
"""
import os, re, sys, json, html, shutil, subprocess, tempfile
from pypdf import PdfReader, PdfWriter

B = os.path.dirname(os.path.abspath(__file__))
ROOT = os.environ.get('REPORT_ROOT') or os.path.dirname(B)          # the report project folder (sections/, photos/, out/)
CFG = json.load(open(os.path.join(ROOT, 'report.json'))) if os.path.exists(os.path.join(ROOT, 'report.json')) else {}
SEC = os.path.join(ROOT, 'sections')
PHOTOS = os.path.join(ROOT, 'photos')
PDFJS = os.path.join(os.path.dirname(B), 'tools', 'pdf.js')
CSS = os.path.join(ROOT, 'style.css') if os.path.exists(os.path.join(ROOT, 'style.css')) else os.path.join(B, 'style.css')
OUT = os.path.join(ROOT, 'out', CFG.get('out_name', 'report.pdf'))
SHORT = CFG.get('short_title', 'Report')
FONTS = os.path.join(os.path.dirname(B), 'fonts', 'static', 'static.css')
os.makedirs(os.path.join(ROOT, 'out'), exist_ok=True)
_css = open(CSS).read().replace('FONTS_CSS', 'file://' + FONTS)
CSS = os.path.join(ROOT, 'out', '_style.resolved.css'); open(CSS, 'w').write(_css)

RAW = '<!-- raw -->'          # first line of a fragment that lays out its own pages (cover, openers, back)


def load_order():
    o = json.load(open(os.path.join(ROOT, 'order.json')))
    return o['sections'], o['parts']


def part_of(sid, sections, parts):
    """Running footer title for a section: the part it sits in."""
    cur = None
    for s in sections:
        if s in parts: cur = parts[s]
        if s == sid: return cur
    return None


# ------------------------------------------------------------------ fragment helpers
def photo(role):
    for ext in ('.jpg', '.jpeg', '.png', '.webp'):
        p = os.path.join(PHOTOS, role + ext)
        if os.path.exists(p):
            return f'<img src="file://{p}" alt="">'
    return ''                                   # the .photo / .photostrip gradient shows instead


def credits_html():
    p = os.path.join(PHOTOS, 'credits.tsv')
    rows = []
    if os.path.exists(p):
        for ln in open(p, encoding='utf-8'):
            ln = ln.rstrip('\n')
            if ln.strip(): rows.append(ln.split('\t'))
    if not rows:
        return ('<p>No photographs are used in this edition. The cover, the chapter openers and the contents strip '
                'show plain colour gradients in their place.</p>')
    used = set()
    for f in os.listdir(SEC):
        if f.endswith('.html'):
            used |= set(re.findall(r'\{\{photo:([\w-]+)\}\}', open(os.path.join(SEC, f), encoding='utf-8').read()))
    head = rows[0] if rows and rows[0][0].lower() == 'file' else None
    data = [r for r in rows[1 if head else 0:] if os.path.splitext(r[0])[0] in used]
    body = (('<tr>' + ''.join(f'<th>{html.escape(c)}</th>' for c in head) + '</tr>') if head else '') + \
        ''.join('<tr>' + ''.join(f'<td>{html.escape(c)}</td>' for c in r) + '</tr>' for r in data)
    return f'<table class="t credits">{body}</table>'



def keep_headings(frag):
    """Wrap each heading with the content that follows it (up to and including the first exhibit or pull quote) so a title never sits alone at the foot of a page."""
    from bs4 import BeautifulSoup, Tag
    soup = BeautifulSoup(frag, 'html.parser')
    for h in list(soup.find_all(['h2', 'h3'], recursive=False)):
        if h.parent is not soup: continue
        grp, n, node = [h], 0, h.next_sibling
        while node is not None and n < 4:
            nxt = node.next_sibling
            if isinstance(node, Tag):
                if node.name in ('h2',): break
                grp.append(node); n += 1
                cls = node.get('class') or []
                if 'exhibit' in cls or 'pull' in cls or node.name == 'table': break
            else:
                grp.append(node)
            node = nxt
        w = soup.new_tag('div'); w['class'] = 'keep'
        h.insert_before(w)
        for g in grp: w.append(g.extract())
    return str(soup)

def prep(sid, frag, sections, parts):
    frag = re.sub(r'\{\{photo:([\w-]+)\}\}', lambda m: photo(m.group(1)), frag)
    frag = frag.replace('{{credits}}', credits_html())
    raw = frag.lstrip().startswith(RAW)
    mark = f'<a class="fm" href="https://m.invalid/S/{sid}">.</a>'
    if raw:
        return f'<div class="sec raw" data-sid="{sid}">{mark}{frag}</div>'
    frag = keep_headings(frag)
    return f'<div class="sec newpage" data-sid="{sid}"><div class="flow">{mark}{frag}</div></div>'


def number_exhibits(doc):
    """Exhibit N across the whole document. <div class="ex-label">Exhibit</div> gets its number.
    An exhibit with id="ex-key" can be cited as [[ex:ex-key]]."""
    exmap, n = {}, [0]

    def rep(m):
        n[0] += 1
        return m.group(1) + f'Exhibit {n[0]}' + m.group(2)
    # walk exhibits in order so ids map to numbers
    out, pos = [], 0
    for m in re.finditer(r'<div class="exhibit[^"]*"(?:[^>]*?id="([^"]+)")?[^>]*>', doc):
        pass
    parts = re.split(r'(<div class="exhibit[^"]*"[^>]*>)', doc)
    k = 0
    for i, chunk in enumerate(parts):
        if i % 2 == 1:
            k += 1
            idm = re.search(r'id="([^"]+)"', chunk)
            if idm: exmap[idm.group(1)] = k
            out.append(chunk)
        else:
            out.append(re.sub(r'(<div class="ex-label">)\s*Exhibit\s*(?:\d+)?\s*(</div>)', lambda m: m.group(1) + f'Exhibit {k}' + m.group(2), chunk, count=1) if i > 0 else chunk)
    doc = ''.join(out)
    doc = re.sub(r'\[\[ex:([\w-]+)\]\]', lambda m: str(exmap.get(m.group(1), '?')), doc)
    return doc, k


def add_markers(doc):
    """After every opening tag with an id, drop a hidden marker so pass 1 can find its page."""
    return re.sub(r'(<[a-zA-Z0-9]+\b[^>]*\bid="([\w:-]+)"[^>]*>)', lambda m: m.group(1) + f'<a class="fm" href="https://m.invalid/K/{m.group(2)}">.</a>', doc)


def nofoot_markers(doc):
    for cls in ('bleed', 'contents-page', 'greypage'):
        doc = re.sub(r'(<div class="[^"]*\b' + cls + r'\b[^"]*"[^>]*>)', lambda m: m.group(1) + '<a class="fm" href="https://m.invalid/NF/x">.</a>', doc)
    return doc


def fill_refs(doc, pages, placeholder=False):
    def rep(m):
        k = m.group(1)
        if placeholder: return '00'
        return str(pages.get(k, '?'))
    return re.sub(r'\[\[([\w-]+)\]\]', rep, doc)


def page_html(body, footer=False):
    return f'''<!doctype html><html lang="en"><head><meta charset="utf-8"><title>{SHORT}</title>
<base href="file://{SEC}/"><link rel="stylesheet" href="file://{CSS}"></head><body>{body}</body></html>'''


def to_pdf(htmlstr, pdf):
    tmp = pdf + '.html'
    open(tmp, 'w', encoding='utf-8').write(htmlstr)
    subprocess.run(['node', PDFJS, tmp, pdf], check=True, cwd=os.path.dirname(PDFJS))
    return pdf


def scan(pdf):
    """page index (1-based) for ids, section starts and no-footer pages, read from marker links"""
    keys, starts, nofoot = {}, {}, set()
    r = PdfReader(pdf)
    for i, pg in enumerate(r.pages, 1):
        for a in pg.get('/Annots') or []:
            a = a.get_object(); u = (a.get('/A') or {}).get('/URI', '')
            if not str(u).startswith('https://m.invalid/'): continue
            kind, val = str(u)[len('https://m.invalid/'):].split('/', 1)
            if kind == 'K': keys.setdefault(val, i)
            elif kind == 'S': starts.setdefault(val, i)
            elif kind == 'NF': nofoot.add(i)
    return keys, starts, nofoot, len(r.pages)


def strip_markers(pg):
    if '/Annots' not in pg: return
    keep = [a for a in pg['/Annots'] if not str((a.get_object().get('/A') or {}).get('/URI', '')).startswith('https://m.invalid/')]
    from pypdf.generic import ArrayObject, NameObject
    pg[NameObject('/Annots')] = ArrayObject(keep)


def footer_layer(n, starts, nofoot, sections, parts, pdf):
    order = sorted(starts.items(), key=lambda x: x[1])
    pages = []
    for i in range(1, n + 1):
        if i in nofoot:
            pages.append('<div class="fp"></div>'); continue
        sid = None
        for s, p in order:
            if p <= i: sid = s
        part = part_of(sid, sections, parts) if sid else None
        if i % 2 == 0 or not part:
            pages.append(f'<div class="fp"><div class="fl"><b>{i}</b>&nbsp;&nbsp;{SHORT}</div></div>')
        else:
            pages.append(f'<div class="fp"><div class="fr">{html.escape(part)}&nbsp;&nbsp;<b>{i}</b></div></div>')
    css = '''@import url("file://'''+os.path.join(os.path.dirname(B),'fonts','static','static.css')+'''");@page{size:A4;margin:0}body{margin:0;font-family:'Report Sans',sans-serif;font-weight:300;font-size:7pt;color:#1b1f23}
.fp{width:210mm;height:297mm;position:relative;break-after:page}.fl,.fr{position:absolute;bottom:11mm}
.fl{left:32mm}.fr{right:32mm}b{font-weight:600}'''
    to_pdf(f'<!doctype html><html><head><meta charset="utf-8"><style>{css}</style></head><body>{"".join(pages)}</body></html>', pdf)


def stamp(body_pdf, foot_pdf, out):
    a, f = PdfReader(body_pdf), PdfReader(foot_pdf)
    w = PdfWriter()
    for i, pg in enumerate(a.pages):
        if i < len(f.pages): pg.merge_page(f.pages[i])
        strip_markers(pg)
        w.add_page(pg)
    w.write(out)


def build(sids, out_pdf, sections, parts, work):
    frags = []
    for sid in sids:
        p = os.path.join(SEC, sid + '.html')
        if not os.path.exists(p):
            print('missing section', sid); continue
        frags.append(prep(sid, open(p, encoding='utf-8').read(), sections, parts))
    doc = '\n'.join(frags)
    doc, nex = number_exhibits(doc)
    doc = nofoot_markers(doc)
    # pass 1: markers and placeholder numbers of the same width
    p1 = os.path.join(work, 'pass1.pdf')
    to_pdf(page_html(fill_refs(add_markers(doc), {}, placeholder=True)), p1)
    keys, starts, nofoot, n = scan(p1)
    unresolved = sorted(set(re.findall(r'\[\[([\w-]+)\]\]', doc)) - set(keys))
    if unresolved: print('unresolved cross-references:', ', '.join(unresolved))
    # pass 2: real numbers, markers kept (invisible) so footers stay in step
    p2 = os.path.join(work, 'pass2.pdf')
    to_pdf(page_html(fill_refs(add_markers(doc), keys)), p2)
    keys2, starts2, nofoot2, n2 = scan(p2)
    if keys2 != keys: print('warning: page numbers moved in pass 2; re-run the full render')
    fp = os.path.join(work, 'footer.pdf')
    footer_layer(n2, starts2, nofoot2, sections, parts, fp)
    os.makedirs(os.path.dirname(out_pdf), exist_ok=True)
    stamp(p2, fp, out_pdf)
    print(f'{out_pdf}: {n2} pages, {nex} exhibits')
    return out_pdf


def main():
    sections, parts = load_order()
    work = tempfile.mkdtemp(prefix='rr_', dir=B)
    try:
        if '--only' in sys.argv:
            sid = sys.argv[sys.argv.index('--only') + 1]
            d = os.path.join(SEC, sid); os.makedirs(d, exist_ok=True)
            out = build([sid], os.path.join(d, 'preview.pdf'), sections, parts, work)
            pd = os.path.join(d, 'png'); shutil.rmtree(pd, ignore_errors=True); os.makedirs(pd)
            subprocess.run(['pdftoppm', '-r', '100', '-png', out, os.path.join(pd, 'p')], check=True)
        else:
            build(sections, OUT, sections, parts, work)
    finally:
        shutil.rmtree(work, ignore_errors=True)


if __name__ == '__main__':
    main()
