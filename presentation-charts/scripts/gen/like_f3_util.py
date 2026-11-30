"""Shared helpers for family F3 (like_f3.py): text shorthands, preset shapes, map projection and geometry.

Coordinates are chart points (the chart box is job.w_pt x job.h_pt). Native shapes only, no shadows.
"""
import math
import random

import common as C
import extra_kinds as K
from pptx.enum.shapes import MSO_SHAPE
import rebuild as RB

INK, DARK, GREY, LGREY, RULE = '000000', '333333', '7F7F7F', 'D9D9D9', 'BFBFBF'


# ------------------------------------------------------------------------------------------------ text
def sty(job, size=9, color=INK, bold=False, italic=False, face=None):
    s = job.font().but(size=size, color=color, bold=bold, italic=italic)
    if face:
        s = s.but(face=face)
    return s


def tx(job, s, x, y, size=9, color=INK, bold=False, align='l', valign='middle', key='t', angle=0.0):
    if s is None or s == '':
        return None
    return C.text(job, str(s), x, y, sty(job, size, color, bold), align=align, valign=valign, key=key, angle=angle)[1]


def lines(job, ls, x, y, size=9, color=INK, bold=False, align='l', valign='top', key='t', pitch=None):
    return C.text_lines(job, ls, x, y, sty(job, size, color, bold), align=align, valign=valign, key=key, pitch=pitch)


def wrap(job, s, width, size=9, bold=False):
    out = []
    for para in str(s).split('\n'):
        out.extend(C.wrap(para, sty(job, size, bold=bold), width) or [''])
    return out


def para(job, s, x, y, width, size=9, color=INK, bold=False, align='l', valign='top', key='t', pitch=None):
    ls = wrap(job, s, width, size, bold)
    lines(job, ls, x, y, size, color, bold, align, valign, key, pitch)
    return len(ls) * (pitch or C.line_pitch(sty(job, size)))


def tw(job, s, size=9, bold=False):
    return C.text_width(str(s), sty(job, size, bold=bold))


def pitch(job, size):
    return C.line_pitch(sty(job, size))


# ------------------------------------------------------------------------------------------------ shapes
def pen(color=RULE, w=0.75, dash='solid'):
    return dict(color=color, width_pt=w, dash=dash)


def shape(job, prst, r, fill, line=None, lw=0.75, key='shape', adj=None, dash='solid'):
    x, y, w, h = r
    sh = job.slide.shapes.add_shape(prst, job.ox + C.E(x), job.oy + C.E(y), max(C.E(w), 1), max(C.E(h), 1))
    sh.name = job.name('fill', key)
    RB._plain(sh)
    if adj is not None:
        try:
            sh.adjustments[0] = adj
        except Exception:
            pass
    RB._fill(sh._element.spPr, fill)
    RB._ln(sh._element.spPr, line, lw if line else 0, dash)
    return sh


def rrect(job, r, fill, line=None, lw=0.75, key='rrect', adj=0.25):
    return shape(job, MSO_SHAPE.ROUNDED_RECTANGLE, r, fill, line, lw, key, adj)


def ellipse(job, r, fill, line=None, lw=0.75, key='oval'):
    return shape(job, MSO_SHAPE.OVAL, r, fill, line, lw, key)


def circle(job, cx, cy, r, fill, line=None, lw=0.75, key='dot'):
    return ellipse(job, (cx - r, cy - r, 2 * r, 2 * r), fill, line, lw, key)


def poly(job, pts, fill, line=None, lw=0.75, key='poly'):
    return C.path(job, [dict(pts=[list(p) for p in pts], closed=True)], fill, pen(line, lw) if line else None, key)


def polyline(job, pts, color, w=0.75, dash='solid', key='line'):
    if len(pts) < 2:
        return None
    return C.line(job, pts, pen(color, w, dash), key)


def box(job, r, fill, line=None, lw=0.75, key='box', dash='solid'):
    x, y, w, h = r
    if fill:
        C.rect(job, r, fill, key, kind='fill')
    if line:
        C.path(job, [dict(pts=[[x, y], [x + w, y], [x + w, y + h], [x, y + h]], closed=True)], None, pen(line, lw, dash),
               key, kind='line')


def tri(job, cx, cy, w, h, fill, down=True, line=None, lw=0.75, key='tri'):
    """triangle with its point at (cx, cy) when down (the point below), else the point above."""
    if down:
        pts = [(cx, cy), (cx - w / 2, cy - h), (cx + w / 2, cy - h)]
    else:
        pts = [(cx, cy), (cx - w / 2, cy + h), (cx + w / 2, cy + h)]
    return poly(job, pts, fill, line, lw, key)


def arrow(job, a, b, col=GREY, w=1.0, head=5.0, key='arrow', dash='solid', hw=0.6):
    (x0, y0), (x1, y1) = a, b
    L = math.hypot(x1 - x0, y1 - y0) or 1
    ux, uy = (x1 - x0) / L, (y1 - y0) / L
    bx, by = x1 - ux * head, y1 - uy * head
    C.line(job, [(x0, y0), (bx + ux * 0.5, by + uy * 0.5)], pen(col, w, dash), key)
    poly(job, [(x1, y1), (bx - uy * head * hw, by + ux * head * hw), (bx + uy * head * hw, by - ux * head * hw)], col,
         key=key)


def sector(cx, cy, r0, r1, a0, a1, n=None):
    """annulus sector points; angles in degrees clockwise from 12 o'clock."""
    n = n or max(4, int(abs(a1 - a0) / 3))
    out = []
    for k in range(n + 1):
        a = math.radians(a0 + (a1 - a0) * k / n)
        out.append((cx + r1 * math.sin(a), cy - r1 * math.cos(a)))
    for k in range(n + 1):
        a = math.radians(a1 - (a1 - a0) * k / n)
        out.append((cx + r0 * math.sin(a), cy - r0 * math.cos(a)))
    return out


def side_panel(job, r, blocks, fill='0D1E33', key='side'):
    """a dark text panel. blocks = [{text, size, bold, color, gap}] stacked from the top; rules: True draws thin rules
    at the top and bottom of the panel content."""
    x, y, w, h = r
    C.rect(job, r, fill, key, kind='fill')
    cy = y + 16
    for b in blocks:
        if b.get('rule'):
            C.line(job, [(x + 12, cy), (x + w - 12, cy)], pen(b.get('color', '8A9BB5'), 0.5), key)
            cy += b.get('gap', 10)
            continue
        size = b.get('size', 9)
        cy += para(job, b['text'], x + 12, cy, w - 24, size, b.get('color', 'FFFFFF'), b.get('bold', False), key=key)
        cy += b.get('gap', 4)
    return cy


# ------------------------------------------------------------------------------------------------ maps
def miller_y(lat):
    lat = max(-85.0, min(85.0, lat))
    return 1.25 * math.log(math.tan(math.pi / 4 + 0.4 * math.radians(lat)))


def proj(box, lon0, lon1, lat0, lat1, miller=True, align='c', ys=1.0, valign='c'):
    """fit the lon/lat window into box (x, y, w, h) keeping the shape. Returns P(lon, lat) -> (x, y) and the drawn box."""
    x, y, w, h = box
    fy = miller_y if miller else (lambda la: math.radians(la))
    gx = math.radians(lon1 - lon0)
    gy = (fy(lat1) - fy(lat0)) * ys
    k = min(w / gx, h / gy)
    dw, dh = k * gx, k * gy
    ox = x + ((w - dw) / 2 if align == 'c' else (0 if align == 'l' else w - dw))
    oy = y + ((h - dh) / 2 if valign == 'c' else (0 if valign == 't' else h - dh))
    top = fy(lat1)

    def P(lon, lat):
        return ox + math.radians(lon - lon0) * k, oy + (top - fy(lat)) * k * ys
    P.box = (ox, oy, dw, dh)
    return P


def rings(name):
    """outer rings of a country, lon/lat, unwrapped over the date line."""
    polys = K._world().get(K.ALIAS.get(name, name)) or []
    out = []
    for p in polys:
        r = p[0]
        lons = [lo for lo, la in r]
        if max(lons) - min(lons) > 180:
            r = [(lo + 360 if lo < 0 else lo, la) for lo, la in r]
        out.append(r)
    return out


def all_rings(name):
    polys = K._world().get(K.ALIAS.get(name, name)) or []
    out = []
    for p in polys:
        for r in p:
            lons = [lo for lo, la in r]
            if max(lons) - min(lons) > 180:
                r = [(lo + 360 if lo < 0 else lo, la) for lo, la in r]
            out.append(r)
    return out


def area(r):
    return 0.5 * sum(r[i - 1][0] * r[i][1] - r[i][0] * r[i - 1][1] for i in range(len(r)))


def centroid_ring(r):
    a = area(r)
    if abs(a) < 1e-9:
        return sum(p[0] for p in r) / len(r), sum(p[1] for p in r) / len(r)
    cx = cy = 0.0
    for i in range(len(r)):
        x0, y0 = r[i - 1]; x1, y1 = r[i]
        f = x0 * y1 - x1 * y0
        cx += (x0 + x1) * f; cy += (y0 + y1) * f
    return cx / (6 * a), cy / (6 * a)


CENTRE_FIX = {'United States of America': (-98, 39), 'Canada': (-105, 58), 'Russia': (95, 61), 'France': (2.5, 46.8),
              'Norway': (9, 61), 'Chile': (-71, -33), 'United Kingdom': (-1.8, 52.8), 'Indonesia': (115, -2),
              'Malaysia': (102, 4), 'Japan': (138.5, 36.5), 'Italy': (12.5, 43), 'Greece': (22, 39.5)}


def centre(name):
    n = K.ALIAS.get(name, name)
    if n in CENTRE_FIX:
        return CENTRE_FIX[n]
    rs = rings(n)
    if not rs:
        return None
    big = max(rs, key=lambda r: abs(area(r)))
    return centroid_ring(big)


def inside(pt, r):
    x, y = pt
    c = False
    j = len(r) - 1
    for i in range(len(r)):
        xi, yi = r[i]; xj, yj = r[j]
        if (yi > y) != (yj > y) and x < (xj - xi) * (y - yi) / ((yj - yi) or 1e-12) + xi:
            c = not c
        j = i
    return c


def countries():
    return [n for n in K._world() if n != 'Antarctica']


def draw_countries(job, P, fills, default='E6E6E6', border='FFFFFF', bw=0.4, clip=None, only=None, lat_min=-57,
                   key='country'):
    """every country (or only those in `only`) as one native freeform, filled from fills {name: hex}."""
    for name in countries():
        if only is not None and name not in only:
            continue
        sub = []
        for r in all_rings(name):
            pts = [P(lo, la) for lo, la in r if la > lat_min]
            if clip:
                pts = K._clip(pts, clip)
            if len(pts) > 2:
                sub.append(dict(pts=[list(p) for p in pts], closed=True))
        if sub:
            fc = fills.get(name, default)
            if fc is None:
                continue
            C.path(job, sub, fc, pen(border, bw) if border else None, key)


def lerp_hex(a, b, t):
    t = max(0.0, min(1.0, t))
    ca = [int(a[i:i + 2], 16) for i in (0, 2, 4)]
    cb = [int(b[i:i + 2], 16) for i in (0, 2, 4)]
    return ''.join('%02X' % int(round(ca[k] + (cb[k] - ca[k]) * t)) for k in range(3))


def rng(seed):
    return random.Random(seed)


def canon(name):
    return K.ALIAS.get(name, name)


REGION_OF = None


def region_of(name):
    """rough world region of a country from its centre: N America, S America, Europe, Africa, Middle East, Asia, Oceania."""
    c = centre(name)
    if not c:
        return None
    lo, la = c
    if lo > 180:
        lo -= 360
    if lo < -25:
        return 'North America' if la > 13 or (la > 7 and lo < -77) else 'South America'
    if lo > 110 and la < -8:
        return 'Oceania'
    if lo > 160:
        return 'Oceania'
    if la > 35 and lo < 45:
        return 'Europe'
    if la > 50:
        return 'Asia' if lo > 45 else 'Europe'
    if lo < 52 and la < 33 and not (lo > 34 and la > 12):
        return 'Africa'
    if 34 <= lo <= 63 and la > 12:
        return 'Middle East'
    if lo < 34 and la >= 33:
        return 'Middle East' if lo > 26 else 'Africa'
    return 'Asia'


# ------------------------------------------------------------------------------------------------ slide edges
def edges(job):
    """the slide edges in chart points: (left, top, right, bottom). Bands may bleed to these; nothing goes past them."""
    try:
        prs = job.slide.part.package.presentation_part.presentation
        sw, sh = prs.slide_width / 12700.0, prs.slide_height / 12700.0
    except Exception:
        sw, sh = 720.0, 540.0
    ox, oy = job.box_emu[0] / 12700.0, job.box_emu[1] / 12700.0
    return -ox, -oy, sw - ox, sh - oy


def title_right(job):
    """right end (chart pt) of the title and subtitle text, estimated from their length; a band right of this point may
    run up to the slide top without covering the title."""
    l, t, r, b = edges(job)
    page = job.page or {}
    best = l + 36
    for key, size, k in (('title', 32, 1.2), ('subtitle', 15, 1.12)):
        blk = page.get(key)
        if blk and blk.get('text'):
            best = max(best, l + 36 + C.text_width(blk['text'], sty(job, size)) * k)
    return best


def band_top(job, x):
    """top of a full height band that starts at x: the slide top when the title leaves room, else the chart top."""
    l, t, r, b = edges(job)
    return t if x > title_right(job) + 12 else 0.0


def source_top(job):
    """top of the source line (chart pt); a band may run below the chart box only right of the source text."""
    return job.h_pt + 1


def source_right(job):
    l, t, r, b = edges(job)
    page = job.page or {}
    blk = page.get('source')
    if blk and blk.get('text'):
        return l + 34 + C.text_width(blk['text'], sty(job, 9)) * 1.1
    return l


def grad_rect(job, r, stops, angle=90.0, key='grad'):
    """a rectangle with a native linear gradient fill. stops = [(pos 0..1, hex), ...]; angle in degrees
    (90 runs top to bottom, 0 left to right). No outline, no shadow."""
    from lxml import etree
    A = 'http://schemas.openxmlformats.org/drawingml/2006/main'
    sh = shape(job, MSO_SHAPE.RECTANGLE, r, stops[0][1], None, 0, key)
    spPr = sh._element.spPr
    for tag in ('solidFill', 'noFill', 'gradFill'):
        for old in spPr.findall('{%s}%s' % (A, tag)):
            spPr.remove(old)
    geom = spPr.find('{%s}prstGeom' % A)
    gf = etree.Element('{%s}gradFill' % A, rotWithShape='1')
    gl = etree.SubElement(gf, '{%s}gsLst' % A)
    for pos, col in stops:
        gs = etree.SubElement(gl, '{%s}gs' % A, pos=str(int(round(pos * 100000))))
        etree.SubElement(gs, '{%s}srgbClr' % A, val=col)
    etree.SubElement(gf, '{%s}lin' % A, ang=str(int(round(angle * 60000))), scaled='0')
    spPr.insert(list(spPr).index(geom) + 1, gf)
    return sh


def send_back(job, n=1):
    """move the last n shapes drawn to the back of the slide (behind the title, subtitle and source), so a band that
    bleeds under the page text never covers it."""
    tree = job.slide.shapes._spTree
    kids = [e for e in tree if e.tag.endswith('}sp') or e.tag.endswith('}grpSp') or e.tag.endswith('}cxnSp')]
    move = kids[-n:]
    first = kids[0] if kids else None
    for e in move:
        tree.remove(e)
    if first is not None and first not in move:
        idx = list(tree).index(first)
    else:
        idx = len(tree)
    for k, e in enumerate(move):
        tree.insert(idx + k, e)
