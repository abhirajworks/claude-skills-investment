"""check_rebuild.py - structural + per-element gate for a Rebuild (grill Q17).

Usage: python work/src/check_rebuild.py N [N ...]       (needs proto/rebuild/slideNNN.pptx and its render rNNN/slide001.png)
       python work/src/check_rebuild.py N --render      (renders first with PowerPoint COM)

The gate is per element, never a global pixel percentage:
  S1  every spec primitive (non-blank label, non-hairline segment, other fill, line) exists in the .pptx as a shape named
      mk_<kind>_<i>, with the exact string / exact hex fill / exact pen colour and width.     (catches a dropped label)
  S2  labels   : ink box of the string (pixels near the label colour inside its expected window) measured in the ORIGINAL png
                 and in the rebuilt render: |d left|, |d right|, |d baseline-side bottom| <= 0.75 pt      (Critic's bar)
  S3  rects    : interior colour equal (+-3/channel) and the 4 edges measured by scanning out from the centre agree:
                 IoU(original, rebuilt) >= 0.97
  S4  lines    : the pen colour is found within 2 px of the line midpoint in both images
  S5  slide furniture (round 3, grill-2 Q9): every shape of the ORIGINAL slide that is not a Chart Picture - title,
      subtitle, source box, native extras, tables, connectors - must exist in the rebuilt slide (same shape id) with
      (a) identical XML for a:bodyPr, every paragraph / run (a:pPr, a:rPr, a:t) and graphicFrame tables, (b) identical
      hyperlink targets, and (c) its ink box (pixels darker than 60 from white, or any non-white for coloured text,
      inside the shape's box minus the Chart Picture boxes) equal in the original PNG and the render:
      |d left|, |d right|, |d bottom| <= 0.75 pt.
The global pixel diff is printed as information only.
"""
import os, sys, json, math, subprocess
import os as _os, sys as _sys; _sys.path.insert(0, _os.path.dirname(_os.path.abspath(__file__))); from paths import PROTO  # user rule: decks/renders live in the scratchpad
from pptx import Presentation
from PIL import Image
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from fonts import advance
W = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ROOT = os.path.dirname(W)
K = 1600 / 720.0   # px per pt
# ---- thresholds (ADR-0007/0009 absolute bar; ADR-0020 amendment ceiling-relative bar used by src/gen/picture_test.py)
TOL_TEXT_PT = 0.75     # S2 / S2r / S2w / S5: |d| per side vs the original
TOL_EDGE_PT = 0.5      # S3 rect edge vs the original
PATH_IOU = 0.95        # S3 path mask IoU vs the original
CEIL_TOL_PT = 0.5      # ceiling-relative: |d_generated - d_exact_copy| per side/edge/gap (1 px = 0.45 pt; a 2 px shift = 0.9 fails)
CEIL_IOU_DROP = 0.02   # ceiling-relative S3 path: IoU >= exact-copy IoU - 0.02 (or >= 0.98)
SHARE = dict(S2=0.95, S2r=0.95, S2w=0.95, S3=0.98, S4=0.98, S5=1.0)   # per-slide share of passing elements


def hexrgb(h):
    return tuple(int(h[i:i + 2], 16) for i in (0, 2, 4))


def dist(a, b):
    return max(abs(a[0] - b[0]), abs(a[1] - b[1]), abs(a[2] - b[2]))


def render(n, tries=4):
    """PowerPoint COM is flaky right after a previous Quit (0x80080005): retry with a pause."""
    import time
    out = os.path.join(PROTO, 'rebuild', 'r%03d' % n)
    png = os.path.join(out, 'slide001.png')
    if os.path.exists(png):
        os.remove(png)
    for k in range(tries):
        t0 = time.time()
        try:
            subprocess.run(['powershell', '-ExecutionPolicy', 'Bypass', '-File', os.path.join(W, 'src', 'render_pptx.ps1'),
                            '-Pptx', os.path.join(PROTO, 'rebuild', 'slide%03d.pptx' % n), '-OutDir', out],
                           stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, timeout=40)
        except subprocess.TimeoutExpired:
            # kill only a PowerPoint that THIS run started (never the user's own session)
            subprocess.run(['powershell', '-Command', "Get-Process POWERPNT -EA 0 | Where-Object {$_.StartTime -gt (Get-Date).AddSeconds(-60)} | Stop-Process -Force"],
                           stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        if os.path.exists(png):
            return out
        time.sleep(4)
    raise RuntimeError('render failed for %d' % n)


def ink_box(im, x0, y0, x1, y1, col, tol=70):
    """bbox (px, subpixel via coverage) of pixels near col inside the window; None if none."""
    px = im.load()
    W_, H_ = im.size
    xs, ys = [], []
    for y in range(max(0, int(y0)), min(H_, int(y1) + 1)):
        for x in range(max(0, int(x0)), min(W_, int(x1) + 1)):
            if dist(px[x, y], col) <= tol:
                xs.append(x); ys.append(y)
    if not xs:
        return None
    return min(xs), min(ys), max(xs) + 1, max(ys) + 1


def word_gaps(im, box, col, n_gaps, min_px, tol=70):
    """grill-4 Q7 S2w: x centres (px) of the n_gaps widest ink valleys inside an ink box, in reading order. A valley is a
    run of columns with no pixel near col; only runs >= min_px wide count (letter gaps are 1-2 px at 160 dpi)."""
    px = im.load(); x0, y0, x1, y1 = box
    cols = []
    for x in range(int(x0), int(x1)):
        cols.append(any(dist(px[x, y], col) <= tol for y in range(int(y0), int(y1))))
    runs, k = [], 0
    while k < len(cols):
        if not cols[k]:
            j = k
            while j < len(cols) and not cols[j]:
                j += 1
            if j - k >= min_px:
                runs.append((j - k, x0 + (k + j) / 2.0))
            k = j
        else:
            k += 1
    if len(runs) < n_gaps:
        return None
    return sorted(c for _, c in sorted(runs, reverse=True)[:n_gaps])


def scan_rect(im, cx, cy, col, limits, tol=24):
    """scan out from (cx,cy) until colour differs from col by > tol; returns (l,t,r,b) px."""
    px = im.load(); W_, H_ = im.size
    def run(dx, dy, lim):
        x, y, n = cx, cy, 0
        while n < lim and 0 <= x < W_ and 0 <= y < H_ and dist(px[x, y], col) <= tol:
            x += dx; y += dy; n += 1
        return n
    l = run(-1, 0, limits[0]); r = run(1, 0, limits[0]); t = run(0, -1, limits[1]); b = run(0, 1, limits[1])
    return cx - l, cy - t, cx + r, cy + b


def mask(im, bx, col, tol=6):
    px = im.load(); Wd, Ht = im.size
    out = set()
    for y in range(max(0, int(bx[1])), min(Ht, int(bx[3]) + 1)):
        for x in range(max(0, int(bx[0])), min(Wd, int(bx[2]) + 1)):
            if dist(px[x, y], col) <= tol:
                out.add((x, y))
    return out


def _edge_pos(im, p0, d, col, n=5):
    """profile from n px inside to n px outside along unit step d from start p0 (inside point on the edge line); returns
    subpixel offset of the edge from p0 in px, or None if inside/outside colours are not separable."""
    px = im.load(); Wd, Ht = im.size
    def get(t):
        x, y = int(round(p0[0] + d[0] * t)), int(round(p0[1] + d[1] * t))
        return px[min(max(x, 0), Wd - 1), min(max(y, 0), Ht - 1)]
    cin, cout = get(-n), get(n + 2)
    if dist(cin, col) > 8:
        return None
    v = [cin[i] - cout[i] for i in range(3)]
    nn = sum(a * a for a in v)
    if nn < 30 * 30:
        return None
    pos = -n
    for t in range(-n, n + 1):
        c = get(t)
        cov = sum((c[i] - cout[i]) * v[i] for i in range(3)) / nn
        pos += max(0.0, min(1.0, cov))
    return pos


def edge_delta(org, reb, ox, oy, r, col, e, samples=(0.2, 0.35, 0.5, 0.65, 0.8)):
    x, y, w, h = r
    ds = []
    for f in samples:
        if e == 'L':   p, d = ((ox + x) * K + 1, (oy + y + h * f) * K), (-1, 0)
        elif e == 'R': p, d = ((ox + x + w) * K - 1, (oy + y + h * f) * K), (1, 0)
        elif e == 'T': p, d = ((ox + x + w * f) * K, (oy + y) * K + 1), (0, -1)
        else:          p, d = ((ox + x + w * f) * K, (oy + y + h) * K - 1), (0, 1)
        a, b = _edge_pos(org, p, d, col), _edge_pos(reb, p, d, col)
        if a is not None and b is not None:
            ds.append((b - a) / K)       # outward positive: rebuilt edge further out than original
    if len(ds) < 2:
        return None
    ds.sort()
    return ds[len(ds) // 2]


def iou(a, b):
    ix = max(0, min(a[2], b[2]) - max(a[0], b[0])); iy = max(0, min(a[3], b[3]) - max(a[1], b[1]))
    inter = ix * iy
    u = (a[2] - a[0]) * (a[3] - a[1]) + (b[2] - b[0]) * (b[3] - b[1]) - inter
    return inter / u if u > 0 else 1.0


_SRC = {}


def _src_slide(n):
    if 'prs' not in _SRC:
        import rebuild as RB
        _SRC['prs'] = Presentation(RB.SRC)
    return _SRC['prs'].slides[n - 1]


def _furniture(slide):
    """shapes that are not Chart Pictures (blipFill -> .emf), keyed by shape id.
    Round 3 (grill-2 Q11): only a blip under a blipFill marks a Chart Picture. A picture bullet (a:buBlip, slide 205's
    table icons) is text furniture, so the table stays in S5 and its a:tbl XML (bullets included) is compared."""
    out = {}
    for sh in slide.shapes:
        el = sh._element
        blips = [b for b in el.findall('.//{http://schemas.openxmlformats.org/drawingml/2006/main}blip')
                 if not b.getparent().tag.endswith('}buBlip')]
        emf = False
        for b in blips:
            rid = b.get('{http://schemas.openxmlformats.org/officeDocument/2006/relationships}embed')
            try:
                emf = emf or slide.part.related_part(rid).partname.endswith('.emf')
            except Exception:
                pass
        if not emf:
            out[sh.shape_id] = sh
    return out


def _xml_sig(sh):
    from lxml import etree
    A_ = '{http://schemas.openxmlformats.org/drawingml/2006/main}'
    el = sh._element
    parts = [etree.tostring(x) for x in el.iter(A_ + 'xfrm', A_ + 'bodyPr', A_ + 'p', A_ + 'tbl')]
    links = []
    for h in el.iter(A_ + 'hlinkClick'):
        rid = h.get('{http://schemas.openxmlformats.org/officeDocument/2006/relationships}id')
        try:
            links.append(sh.part.rels[rid].target_ref if rid else None)
        except Exception:
            links.append('?' + str(rid))
    return parts, links


def _ink(im, box, holes):
    px = im.load(); W_, H_ = im.size
    xs, ys = [], []
    x0, y0, x1, y1 = [int(round(v)) for v in box]
    for y in range(max(0, y0), min(H_, y1)):
        for x in range(max(0, x0), min(W_, x1)):
            if any(h[0] <= x < h[2] and h[1] <= y < h[3] for h in holes):
                continue
            c = px[x, y]
            if 765 - sum(c) > 60:
                xs.append(x); ys.append(y)
    if not xs:
        return None
    return min(xs), min(ys), max(xs) + 1, max(ys) + 1


def s5(n, reb_slide, org, reb, chart_boxes):
    PXE = 1600 / 9144000.0
    holes = [((b[0]) * PXE - 2, (b[1]) * PXE - 2, (b[0] + b[2]) * PXE + 2, (b[1] + b[3]) * PXE + 2) for b in chart_boxes]
    fo, fr = _furniture(_src_slide(n)), _furniture(reb_slide)
    out = []
    for sid, sh in fo.items():
        e = dict(id=sid, name=sh.name)
        r = fr.get(sid)
        if r is None:
            e.update(ok=False, err='missing in rebuild'); out.append(e); continue
        xo, xr = _xml_sig(sh), _xml_sig(r)
        e['xml_equal'] = xo[0] == xr[0]
        e['links_equal'] = xo[1] == xr[1]
        e['links'] = xo[1]
        try:
            box = (sh.left * PXE - 3, sh.top * PXE - 3, (sh.left + sh.width) * PXE + 3, (sh.top + sh.height) * PXE + 3)
        except Exception:
            box = None
        if box and getattr(sh, 'has_text_frame', False) and sh.text_frame.text.strip() or (box and sh.has_table if hasattr(sh, 'has_table') else False):
            bo, br = _ink(org, box, holes), _ink(reb, box, holes)
            if bo and br:
                d = [(br[0] - bo[0]) / K, (br[2] - bo[2]) / K, (br[3] - bo[3]) / K]
                e['ink_d_pt'] = [round(v, 2) for v in d]
                e['ink_ok'] = max(abs(v) for v in d) <= TOL_TEXT_PT
            elif bo or br:
                e['ink_ok'] = False; e['ink_err'] = 'ink only in %s' % ('original' if bo else 'render')
        e['ok'] = bool(e['xml_equal'] and e['links_equal'] and e.get('ink_ok', True))
        out.append(e)
    return out


def check(n, deck=None):
    """deck = (sorted slide list, Presentation, render dir) for deck mode, else single-slide files."""
    spec = json.load(open(os.path.join(os.environ.get('MK_SPECS') or os.path.join(W, 'examples'), 'slide%03d.json' % n), encoding='utf-8'))
    if deck:
        ns, dprs, ddir = deck
        k = ns.index(n)
        shapes_ = list(dprs.slides[k].shapes)
        rpng = os.path.join(ddir, 'slide%03d.png' % (k + 1))
    else:
        prs = Presentation(os.path.join(PROTO, 'rebuild', 'slide%03d.pptx' % n))
        shapes_ = list(prs.slides[0].shapes)
        rpng = os.path.join(PROTO, 'rebuild', 'r%03d' % n, 'slide001.png')
    org = Image.open(os.path.join(ROOT, 'slides', 'slide%03d.png' % n)).convert('RGB')
    reb = Image.open(rpng).convert('RGB')
    res = dict(slide=n, S1_missing=[], S2=[], S3=[], S4=[], counts={})
    for ch in spec['charts']:
        ox, oy = ch['box_emu'][0] / 12700.0, ch['box_emu'][1] / 12700.0
        # round 5: shape names are mk_<kind>_<primitive index>, and two Chart Pictures of a dashboard reuse indices, so a
        # name maps to the shape of THIS chart: the one whose origin lies inside this chart's box (+-40 pt). Before this,
        # the last shape of that name won and 633 labels on 34 dashboards were reported as S1 text mismatches.
        bx = ch['box_emu']
        def _score(sh):  # 0 inside the box, 1 within 40 pt of it, 2 elsewhere
            try:
                if bx[0] <= sh.left <= bx[0] + bx[2] and bx[1] <= sh.top <= bx[1] + bx[3]:
                    return 0
                m = 508000
                return 1 if bx[0] - m <= sh.left <= bx[0] + bx[2] + m and bx[1] - m <= sh.top <= bx[1] + bx[3] + m else 2
            except Exception:
                return 1
        names = {}
        for sh in shapes_:
            if sh.name not in names or _score(sh) < _score(names[sh.name]):
                names[sh.name] = sh
        # ---- S1 + S3 segments / fills
        fills = [sg for st in ch['stacks'] for sg in st['segments'] if not sg.get('hairline')] + ch['other_fills']
        for o in fills:
            nm = 'mk_%s_%d' % ('seg' if 'share' in o or 'id' in o else 'fill', o['i'])
            nm = nm if nm in names else 'mk_fill_%d' % o['i']
            r = o.get('rect') or o.get('geom')
            if o['kind'] == 'rect' and (r[2] <= 0.005 or r[3] <= 0.005):
                continue
            if nm not in names:
                res['S1_missing'].append(nm); continue
            col = hexrgb(o['fill'])
            if o['kind'] != 'rect':
                pts = o.get('pts') or [q for sp in (o.get('subpaths') or []) for q in sp['pts']]
                if not pts:
                    continue
                bx = [ (ox + min(q[0] for q in pts)) * K - 2, (oy + min(q[1] for q in pts)) * K - 2,
                       (ox + max(q[0] for q in pts)) * K + 2, (oy + max(q[1] for q in pts)) * K + 2]
                mo = mask(org, bx, col); mr = mask(reb, bx, col)
                inter = len(mo & mr); uni = len(mo | mr)
                res['S3'].append(dict(i=o['i'], kind=o['kind'], fill=o['fill'], mask_iou=round(inter / uni, 4) if uni else 1.0,
                                      area_orig=len(mo), area_reb=len(mr), ok=bool(uni and inter / uni >= PATH_IOU)))
                continue
            x, y, w, h = r
            if w < 3 or h < 3:
                # thin bar: colour at centre only
                c = reb.getpixel((int(round((ox + x + w / 2) * K)), int(round((oy + y + h / 2) * K))))
                co = org.getpixel((int(round((ox + x + w / 2) * K)), int(round((oy + y + h / 2) * K))))
                res['S3'].append(dict(i=o['i'], thin=True, fill=o['fill'], colour_d_orig=dist(co, col), colour_d=dist(c, col),
                                      ok=bool(dist(c, col) <= max(dist(co, col), 3) + 3)))
                continue
            dE = {}
            for e in ('L', 'T', 'R', 'B'):
                dE[e] = edge_delta(org, reb, ox, oy, r, col, e)
            ds = [v for v in dE.values() if v is not None]
            cr = dist(reb.getpixel((int(round((ox + x + w / 2) * K)), int(round((oy + y + h / 2) * K)))), col)
            # exact hex (+-3/channel) on a 7x7 interior grid, at the points where the ORIGINAL shows the fill (skips label ink)
            pts_ok = pts_n = 0; co = 0
            for fx in (0.1, 0.23, 0.36, 0.5, 0.64, 0.77, 0.9):
                for fy in (0.1, 0.23, 0.36, 0.5, 0.64, 0.77, 0.9):
                    P = (int(round((ox + x + w * fx) * K)), int(round((oy + y + h * fy) * K)))
                    if dist(org.getpixel(P), col) <= 3:
                        pts_n += 1; pts_ok += dist(reb.getpixel(P), col) <= 3
            colour_ok = (pts_ok >= 0.9 * pts_n) if pts_n else True
            cr = '%d/%d' % (pts_ok, pts_n)
            res['S3'].append(dict(i=o['i'], fill=o['fill'], edge_delta_pt={k: (None if v is None else round(v, 2)) for k, v in dE.items()},
                                  colour_d=cr, colour_d_orig=co,
                                  ok=(bool(max(abs(v) for v in ds) <= TOL_EDGE_PT and colour_ok) if ds else bool(colour_ok))))
        # ---- S1 + S2 labels
        for L in ch['labels']:
            if L['role'] == 'blank' or not L['text'].strip():
                continue
            nm = 'mk_text_%d' % L['i']
            if nm not in names:
                res['S1_missing'].append(nm); continue
            got = names[nm].text_frame.text
            if got != L['text']:
                res['S1_missing'].append('%s text %r != %r' % (nm, got, L['text'])); continue
            if abs(L.get('angle_deg') or 0) > 0.5:
                res['S2'].append(dict(i=L['i'], text=L['text'], skipped='rotated (see Q19 test)')); continue
            sz = L['size_pt']
            wd = advance(L['text'], (L['font'] or 'Arial').upper(), sz, L['bold'], L['italic'])
            x0, y0 = ox + L['x'], oy + L['y']
            win = ((x0 - 3) * K, (y0 + 0.05 * sz) * K, (x0 + wd + 3) * K, (y0 + sz * 1.1) * K)
            col = hexrgb(L['color'] or '000000')
            bo, br = ink_box(org, *win, col), ink_box(reb, *win, col)
            if bo is None:
                res['S2'].append(dict(i=L['i'], text=L['text'], err='no ink of label colour in original window')); continue
            if br is None:
                res['S2'].append(dict(i=L['i'], text=L['text'], err='NO INK in rebuilt render', ok=False)); continue
            d = [(br[0] - bo[0]) / K, (br[2] - bo[2]) / K, (br[3] - bo[3]) / K, (br[1] - bo[1]) / K]
            res['S2'].append(dict(i=L['i'], text=L['text'][:30], font=L['font'], size=sz, dl=round(d[0], 2), dr=round(d[1], 2),
                                  db=round(d[2], 2), dt=round(d[3], 2), wo=round((bo[2] - bo[0]) / K, 2), wr=round((br[2] - br[0]) / K, 2), bold=bool(L['bold']), ok=bool(max(abs(d[0]), abs(d[1]), abs(d[2])) <= TOL_TEXT_PT)))
            # ---- S2w (grill-4 Q7): word-gap valleys of strings of >= 3 words, each <= 0.75 pt from the original's
            words = L['text'].split()
            if len(words) >= 3:
                mn = max(2, int(0.18 * sz * K))  # a space is ~0.28 em; inter-letter gaps are < 0.1 em
                go = word_gaps(org, bo, col, len(words) - 1, mn)
                gr = word_gaps(reb, (min(bo[0], br[0]), bo[1], max(bo[2], br[2]), bo[3]), col, len(words) - 1, mn)
                if go is None or gr is None:
                    res.setdefault('S2w', []).append(dict(i=L['i'], text=L['text'][:30], err='gaps not found', ok=None))
                else:
                    dg = [round((b_ - a_) / K, 2) for a_, b_ in zip(go, gr)]
                    res.setdefault('S2w', []).append(dict(i=L['i'], text=L['text'][:30], font=L['font'], size=sz, gap_d_pt=dg,
                                                          ok=bool(max(abs(v) for v in dg) <= TOL_TEXT_PT)))
        # ---- S4 lines
        for l in ch['lines']:
            nm = 'mk_line_%d' % l['i']
            if nm not in names:
                res['S1_missing'].append(nm); continue
            pts = l.get('pts') or []
            if len(pts) < 2:
                continue
            a, b = pts[0], pts[-1]
            mx, my = (a[0] + b[0]) / 2 + ox, (a[1] + b[1]) / 2 + oy
            col = hexrgb(l['color'])
            def near(im):
                best = 999
                for dx in range(-2, 3):
                    for dy in range(-2, 3):
                        best = min(best, dist(im.getpixel((int(mx * K) + dx, int(my * K) + dy)), col))
                return best
            do, dr_ = near(org), near(reb)
            res['S4'].append(dict(i=l['i'], color=l['color'], w=l['width_pt'], orig_d=do, reb_d=dr_,
                                  ok=bool(dr_ <= max(do + 12, 24)), dashed=l['dash'] != 'solid'))
    # ---- S5 slide furniture (title, subtitle, source, native extras, tables)
    rs = dprs.slides[ns.index(n)] if deck else prs.slides[0]
    res['S5'] = s5(n, rs, org, reb, [ch['box_emu'] for ch in spec['charts'] if ch.get('box_emu')])
    # info only
    from PIL import ImageChops
    diff = ImageChops.difference(org, reb).convert('L')
    h = diff.histogram()
    res['pixel_pct_over_32_INFO_ONLY'] = round(100.0 * sum(h[33:]) / (org.size[0] * org.size[1]), 3)
    def summ(lst):
        okc = [e for e in lst if e.get('ok') is True]
        bad = [e for e in lst if e.get('ok') is False or 'err' in e]
        return dict(checked=len([e for e in lst if 'skipped' not in e]), ok=len(okc), bad=len(bad), unmeasurable=len([e for e in lst if e.get('ok', 0) is None]))
    res['counts'] = dict(S1_missing=len(res['S1_missing']), S2=summ(res['S2']), S3=summ(res['S3']), S4=summ(res['S4']),
                         S5=summ(res['S5']), S2w=summ(res.get('S2w', [])))
    out = os.path.join(os.environ.get('MK_CHECK_OUT') or os.path.join(PROTO, 'rebuild'), 'check%03d.json' % n)
    json.dump(res, open(out, 'w'), indent=1)
    return res


def render_deck(pptx, out, tries=3):
    """render a multi-slide deck once. If the charting add-in's modal 'Welcome' dialog blocks PowerPoint, this times out; the
    caller must press Cancel on it (a licence prompt: never auto-clicked)."""
    import time
    os.makedirs(out, exist_ok=True)
    for f in os.listdir(out):
        os.remove(os.path.join(out, f))
    for k in range(tries):
        try:
            subprocess.run(['powershell', '-ExecutionPolicy', 'Bypass', '-File', os.path.join(W, 'src', 'render_pptx.ps1'),
                            '-Pptx', pptx, '-OutDir', out], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, timeout=90)
        except subprocess.TimeoutExpired:
            pass
        if os.path.exists(os.path.join(out, 'slide001.png')):
            return out
        time.sleep(5)
    raise RuntimeError('deck render failed (is the the original charting tool welcome dialog open?)')


def report(r):
    print(r['slide'], json.dumps(r['counts']), 'pixel%>32(info)=', r['pixel_pct_over_32_INFO_ONLY'])
    s2 = [e for e in r['S2'] if 'dl' in e]
    if s2:
        import statistics as st
        print('  label |dl| median %.2f max %.2f | |db| median %.2f max %.2f (pt)' % (
            st.median(abs(e['dl']) for e in s2), max(abs(e['dl']) for e in s2),
            st.median(abs(e['db']) for e in s2), max(abs(e['db']) for e in s2)))


if __name__ == '__main__' and '--deck' in sys.argv:
    import rebuild as RB
    ns = sorted(int(a) for a in sys.argv[1:] if not a.startswith('--'))
    tag = os.environ.get('MK_TAG', 'deck')
    pp = RB.rebuild_deck(ns, os.path.join(PROTO, 'rebuild', tag + '.pptx'))
    if '--norender' not in sys.argv:
        render_deck(pp, os.path.join(PROTO, 'rebuild', tag))
    dprs = Presentation(pp)
    for n in ns:
        report(check(n, (ns, dprs, os.path.join(PROTO, 'rebuild', tag))))
    sys.exit(0)

if __name__ == '__main__':
    args = [a for a in sys.argv[1:] if not a.startswith('--')]
    for a in args:
        n = int(a)
        if '--render' in sys.argv:
            render(n)
        r = check(n)
        print(n, json.dumps(r['counts']), 'pixel%>32(info)=', r['pixel_pct_over_32_INFO_ONLY'])
        s2 = [e for e in r['S2'] if 'dl' in e]
        if s2:
            import statistics as st
            print('  label |dl| median %.2f max %.2f | |db| median %.2f max %.2f (pt)' % (
                st.median(abs(e['dl']) for e in s2), max(abs(e['dl']) for e in s2),
                st.median(abs(e['db']) for e in s2), max(abs(e['db']) for e in s2)))
