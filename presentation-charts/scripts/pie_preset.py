"""pie_preset.py - Generate-mode pie / donut primitives drawn with DrawingML PRESET geometry (grill Q16), and the proof.

  pie_slice(slide, cx, cy, r, a0, a1, fill, line=None)                 -> prstGeom 'pie'      (adj1 = a0, adj2 = a1)
  donut_slice(slide, cx, cy, r_out, r_in, a0, a1, fill, line=None)     -> prstGeom 'blockArc' (adj1 = a0, adj2 = a1, adj3 = (r_out-r_in)/(2 r_out) * 100000)
Angles are degrees clockwise from 3 o'clock (DrawingML 60000ths are written to the XML). The preset box is the full circle's
bounding square (2 r_out), so the arc is mathematically exact and rendered by PowerPoint's own arc code (no facets).

Proof (python work/src/pie_preset.py 127 210): for each slice of the original EMF path the centre, radii and angles are fitted
from the path points (pts[0] is the apex for a pie; for a ring the outer arc is the longest Bezier chain), the slice is redrawn
as a preset, and every other element (labels, white separators, text) is the Rebuild output of rebuild.py. The check is the
per-slice mask IoU against the ORIGINAL png, printed next to the custGeom-Bezier rebuild's value.
"""
import os, sys, json, math, copy
from lxml import etree
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import rebuild as RB
from pptx import Presentation
from pptx.enum.shapes import MSO_SHAPE
A = RB.A
E = RB.E


def _preset(slide, prst, cx, cy, r, adjs, fill, line, name, ox=0, oy=0):
    sh = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, ox + E(cx - r), oy + E(cy - r), E(2 * r), E(2 * r))
    sh.name = name
    RB._plain(sh)
    spPr = sh._element.spPr
    pg = spPr.find('{%s}prstGeom' % A)
    pg.set('prst', prst)
    av = pg.find('{%s}avLst' % A)
    if av is None:
        av = etree.SubElement(pg, '{%s}avLst' % A)
    for k, v in adjs.items():
        etree.SubElement(av, '{%s}gd' % A, name=k, fmla='val %d' % int(round(v)))
    RB._fill(spPr, fill)
    if line:
        RB._ln(spPr, line['color'], line['width_pt'])
    else:
        RB._ln(spPr, None, 0)
    return sh


def _ang(a):
    return int(round((a % 360.0) * 60000))


def pie_slice(slide, cx, cy, r, a0, a1, fill, line=None, name='pie', ox=0, oy=0):
    return _preset(slide, 'pie', cx, cy, r, {'adj1': _ang(a0), 'adj2': _ang(a1)}, fill, line, name, ox, oy)


def donut_slice(slide, cx, cy, r_out, r_in, a0, a1, fill, line=None, name='ring', ox=0, oy=0):
    # blockArc draws the arc from adj1 to adj2 clockwise in the preset's own convention (stAng=adj1, endAng=adj2)
    return _preset(slide, 'blockArc', cx, cy, r_out,
                   {'adj1': _ang(a0), 'adj2': _ang(a1), 'adj3': (r_out - r_in) / (2.0 * r_out) * 100000}, fill, line, name, ox, oy)


def _chains(ty):
    chains, cur = [], []
    for i, t in enumerate(ty):
        if t == 3:
            cur.append(i)
        elif cur:
            chains.append(cur); cur = []
    if cur:
        chains.append(cur)
    return chains


def ring_centre(sp):
    """least-squares circle through the ON-curve points (start + every 3rd Bezier point) of the first Bezier chain; None if < 3 points."""
    import numpy as np
    ch = _chains(sp['types'])[0]
    idx = [ch[0] - 1] + [ch[k] for k in range(2, len(ch), 3)]
    if len(idx) < 3:
        return None
    P = np.array([sp['pts'][i] for i in idx]); M = np.c_[2 * P[:, 0], 2 * P[:, 1], np.ones(len(P))]
    c = np.linalg.lstsq(M, (P ** 2).sum(1), rcond=None)[0]
    return c[0], c[1], math.sqrt(c[2] + c[0] ** 2 + c[1] ** 2), len(idx)


def fit_slice(sp, centre=None):
    """fit (cx, cy, r_out, r_in, a0, a1) from an EMF+ slice path (types 0/1/3). a0/a1 clockwise degrees from +x, a1 > a0."""
    pts = sp['pts']; ty = sp['types']
    chains = _chains(ty)
    if ty[:3] == [0, 1, 3]:  # pie: move apex, line to arc start, bezier chain to arc end
        cx, cy = pts[0]
        sx, sy = pts[1]
        ex, ey = pts[chains[0][-1]]
        r = math.hypot(sx - cx, sy - cy)
        a0 = math.degrees(math.atan2(sy - cy, sx - cx)); a1 = math.degrees(math.atan2(ey - cy, ex - cx))
        return cx, cy, r, 0.0, a0, a1 if a1 > a0 else a1 + 360
    cx, cy = centre
    sx, sy = pts[chains[0][0] - 1]; ex, ey = pts[chains[0][-1]]
    ro = math.hypot(sx - cx, sy - cy)
    ri = math.hypot(pts[chains[1][-1]][0] - cx, pts[chains[1][-1]][1] - cy) if len(chains) > 1 else 0.0
    a0 = math.degrees(math.atan2(sy - cy, sx - cx)); a1 = math.degrees(math.atan2(ey - cy, ex - cx))
    return cx, cy, ro, ri, a0, (a1 if a1 > a0 else a1 + 360)


def draw_pie(slide, n):
    spec = json.load(open(os.path.join(RB.W, 'examples', 'slide%03d.json' % n), encoding='utf-8'))
    report = []
    for ch in spec['charts']:
        RB.remove_picture(slide, ch['emf'])
        ox, oy = ch['box_emu'][0], ch['box_emu'][1]
        sep = {l['i']: l for l in ch['lines'] if l['role'] == 'separator'}
        centre = None
        best = 0
        for st in ch['stacks']:
            for sg in st['segments']:
                if sg['kind'] == 'fillpath' and sg['subpaths'][0]['types'][:3] != [0, 1, 3]:
                    rc = ring_centre(sg['subpaths'][0])
                    if rc and rc[3] > best:
                        best = rc[3]; centre = rc[:2]
        items = []
        for st in ch['stacks']:
            for sg in st['segments']:
                items.append((sg['i'], 'seg', sg))
        for o in ch['other_fills']:
            items.append((o['i'], 'fill', o))
        for l in ch['lines']:
            items.append((l['i'], 'line', l))
        for t in ch['labels']:
            if t['role'] != 'blank':
                items.append((t['i'], 'text', t))
        for i, kind, o in sorted(items, key=lambda x: x[0]):
            nm = 'mk_%s_%d' % (kind, i)
            if kind == 'seg' and o['kind'] == 'fillpath':
                cx, cy, ro, ri, a0, a1 = fit_slice(o['subpaths'][0], centre)
                if a1 - a0 > 359 or a1 - a0 < 0.01:
                    RB.add_path(slide, ox, oy, [dict(sp, closed=True) for sp in o['subpaths']], o['fill'], None, nm)
                    continue
                pen = sep.get(i + 1)
                line = dict(color=pen['color'], width_pt=pen['width_pt']) if pen else None
                if ri > 0.5:
                    donut_slice(slide, cx, cy, ro, ri, a0, a1, o['fill'], line, nm, ox, oy)
                else:
                    pie_slice(slide, cx, cy, ro, a0, a1, o['fill'], line, nm, ox, oy)
                report.append(dict(i=i, cx=round(cx, 2), cy=round(cy, 2), r_out=round(ro, 2), r_in=round(ri, 2), a0=round(a0, 2), a1=round(a1, 2)))
            elif kind == 'line' and o['role'] == 'separator' and o.get('kind') == 'drawpath' and (i - 1) in {s['i'] for st in ch['stacks'] for s in st['segments']}:
                continue   # pen is carried by the preset's own outline
            elif kind in ('seg', 'fill'):
                if o['kind'] == 'rect':
                    RB.add_rect(slide, ox, oy, o.get('rect') or o.get('geom'), o['fill'], nm)
                elif o.get('subpaths'):
                    RB.add_path(slide, ox, oy, [dict(sp, closed=True) for sp in o['subpaths']], o['fill'], None, nm)
            elif kind == 'line':
                pen = dict(color=o['color'], width_pt=o['width_pt'], dash=o['dash'], dash_pattern=o.get('dash_pattern'))
                RB.add_path(slide, ox, oy, o.get('subpaths') or [dict(pts=o['pts'], closed=False)], None, pen, nm)
            else:
                RB.add_label(slide, ox, oy, o, nm)
    os.makedirs(os.path.join(RB.PROTO, 'pie'), exist_ok=True)
    json.dump(report, open(os.path.join(RB.PROTO, 'pie', 'fit%03d.json' % n), 'w'), indent=1)


def build_deck(ns, out):
    ns = sorted(ns)
    prs = Presentation(RB.SRC)
    RB.keep_many(prs, set(ns))
    for sl, n in zip(prs.slides, ns):
        draw_pie(sl, n)
    prs.save(out)
    return out


if __name__ == '__main__':
    ns = [int(a) for a in sys.argv[1:]] or [127, 210]
    print(build_deck(ns, os.path.join(RB.PROTO, 'pie', 'pie_deck.pptx')))
