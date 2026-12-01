"""Helpers for family F4 (tables, grids and matrices): native shapes, gradients, text in shapes, rich text, glyphs."""
import math

from lxml import etree
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_SHAPE
from pptx.enum.text import MSO_ANCHOR, PP_ALIGN
from pptx.util import Pt

import common as C

RB = C.RB
A = C.A
SH = MSO_SHAPE


def S(size=8.0, bold=False, color='000000', italic=False):
    return C.TextStyle(face='ARIAL', size=float(size), bold=bold, italic=italic, color=color)


def T(job, s, x, y, size=8.0, bold=False, color='000000', align='l', valign='middle', italic=False, key='t'):
    return C.text(job, str(s), x, y, S(size, bold, color, italic), align=align, valign=valign, key=key)


def TL(job, lines, x, y, size=8.0, bold=False, color='000000', align='l', valign='middle', italic=False, key='t',
       pitch=None):
    return C.text_lines(job, lines, x, y, S(size, bold, color, italic), align=align, valign=valign, key=key,
                        pitch=pitch)


def tw(s, size=8.0, bold=False, italic=False):
    return C.text_width(str(s), S(size, bold, '000000', italic))


def wrap(s, size, width, bold=False):
    out = []
    for part in str(s).split('\n'):
        out += C.wrap(part, S(size, bold), max(width, 1)) or ['']
    return out


def pitch(size):
    return C.line_pitch(S(size))


def fit_size(lines_fn, size, min_size, ok):
    """largest size from size down to min_size (0.5 steps) where ok(lines_fn(size), size) holds."""
    s = size
    while s > min_size and not ok(lines_fn(s), s):
        s -= 0.5
    return s


def lum(h):
    return C._lum(h)


def ink_on(fill, dark='000000', light='FFFFFF'):
    return light if lum(fill) < 0.33 else dark


# ------------------------------------------------------------------------------------------------- shapes
def shape(job, kind, r, fill, line=None, lw=0.75, dash='solid', key='shp', adj=None):
    x, y, w, h = r
    sh = job.slide.shapes.add_shape(kind, job.ox + C.E(x), job.oy + C.E(y), max(C.E(w), 1), max(C.E(h), 1))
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


def rect(job, r, fill, key='cell', line=None, lw=0.75, dash='solid'):
    if r[2] <= 0.05 or r[3] <= 0.05:
        return None
    if line is None:
        return C.rect(job, r, fill, key, kind='fill')
    return shape(job, SH.RECTANGLE, r, fill, line, lw, dash, key)


def outline(job, r, color, lw=0.75, dash='solid', key='frame'):
    return shape(job, SH.RECTANGLE, r, None, color, lw, dash, key)


def rrect(job, r, fill, line=None, lw=0.75, radius=0.3, key='pill'):
    return shape(job, SH.ROUNDED_RECTANGLE, r, fill, line, lw, key=key, adj=radius)


def circle(job, cx, cy, rad, fill, line=None, lw=0.75, key='dot', dash='solid'):
    return shape(job, SH.OVAL, (cx - rad, cy - rad, 2 * rad, 2 * rad), fill, line, lw, dash, key)


def ellipse(job, cx, cy, rx, ry, fill, line=None, lw=0.75, key='ell'):
    return shape(job, SH.OVAL, (cx - rx, cy - ry, 2 * rx, 2 * ry), fill, line, lw, key=key)


def poly(job, pts, fill, pen=None, key='poly', closed=True):
    return C.path(job, [dict(pts=[list(p) for p in pts], closed=closed)], fill, pen, key,
                  kind='fill' if fill else 'line')


def line(job, pts, color='000000', w=0.75, dash='solid', key='rule', cap=None):
    p = dict(color=color, width_pt=w, dash=dash)
    if cap is not None:
        p['cap'] = cap
    return C.line(job, pts, p, key)


def arrow(job, a, b, color='808080', w=0.75, head=4.0, key='arrow', open_head=True):
    (x0, y0), (x1, y1) = a, b
    L = math.hypot(x1 - x0, y1 - y0) or 1
    ux, uy = (x1 - x0) / L, (y1 - y0) / L
    bx, by = x1 - ux * head, y1 - uy * head
    if open_head:
        line(job, [a, b], color, w, key=key)
        line(job, [(bx - uy * head * 0.6, by + ux * head * 0.6), (x1, y1), (bx + uy * head * 0.6, by - ux * head * 0.6)],
             color, w, key=key)
    else:
        line(job, [a, (bx, by)], color, w, key=key)
        poly(job, [(x1, y1), (bx - uy * head * 0.6, by + ux * head * 0.6), (bx + uy * head * 0.6, by - ux * head * 0.6)],
             color, None, key)


def grad(sh, stops, angle=0.0):
    """replace the shape fill with a linear gradient: stops = [(pos 0..1, hex)], angle in degrees (0 = left to right)."""
    if sh is None:
        return sh
    spPr = sh._element.spPr
    for tag in ('solidFill', 'noFill', 'gradFill'):
        for old in spPr.findall('{%s}%s' % (A, tag)):
            spPr.remove(old)
    geom = spPr.find('{%s}custGeom' % A)
    if geom is None:
        geom = spPr.find('{%s}prstGeom' % A)
    idx = list(spPr).index(geom) + 1
    g = etree.Element('{%s}gradFill' % A, rotWithShape='1')
    gs = etree.SubElement(g, '{%s}gsLst' % A)
    for p, c in stops:
        e = etree.SubElement(gs, '{%s}gs' % A, pos=str(int(round(p * 100000))))
        etree.SubElement(e, '{%s}srgbClr' % A, val=c)
    etree.SubElement(g, '{%s}lin' % A, ang=str(int(round(angle * 60000))), scaled='0')
    spPr.insert(idx, g)
    return sh


def shape_text(sh, s, size=8.0, bold=False, color='000000', align='c', anchor='m', italic=False, rot=None):
    """text held by the shape itself (used for rotated labels on dark bands)."""
    tf = sh.text_frame
    tf.word_wrap = True
    tf.margin_left = tf.margin_right = tf.margin_top = tf.margin_bottom = 0
    tf.vertical_anchor = {'m': MSO_ANCHOR.MIDDLE, 't': MSO_ANCHOR.TOP, 'b': MSO_ANCHOR.BOTTOM}[anchor]
    bp = tf._txBody.find('{%s}bodyPr' % A)
    for ch in list(bp):
        bp.remove(ch)
    etree.SubElement(bp, '{%s}noAutofit' % A)
    for k, part in enumerate(str(s).split('\n')):
        p = tf.paragraphs[0] if k == 0 else tf.add_paragraph()
        p.alignment = {'c': PP_ALIGN.CENTER, 'l': PP_ALIGN.LEFT, 'r': PP_ALIGN.RIGHT}[align]
        r = p.add_run()
        r.text = part
        f = r.font
        f.size = Pt(size)
        f.bold = bold
        f.italic = italic
        f.name = 'Arial'
        f.color.rgb = RGBColor.from_string(color)
    if rot is not None:
        sh.rotation = rot
    return sh


def vertical_band(job, r, fill, s, size=8.0, color='FFFFFF', bold=False, key='band'):
    """a filled band with its label turned to read bottom to top, held in the shape (shows white on dark)."""
    x, y, w, h = r
    cx, cy = x + w / 2, y + h / 2
    sh = shape(job, SH.RECTANGLE, (cx - h / 2, cy - w / 2, h, w), fill, key=key)
    return shape_text(sh, s, size, bold, color, 'c', 'm', rot=270)


# ------------------------------------------------------------------------------------------------- rich text
def rich_layout(runs, width, size):
    """runs = [(text, bold, color)] -> lines of [(text, bold, color, dx)] wrapped greedily to width."""
    toks = []
    for t, b, c in runs:
        for k, w_ in enumerate(str(t).split(' ')):
            if w_:
                toks.append((w_, b, c))
    sp = tw(' ', size)
    lines, cur, cw = [], [], 0.0
    for w_, b, c in toks:
        ww = tw(w_, size, b)
        add = ww + (sp if cur else 0)
        if cur and cw + add > width:
            lines.append(cur); cur, cw = [], 0.0; add = ww
        cur.append((w_, b, c, cw + (sp if cur else 0)))
        cw += add
    if cur:
        lines.append(cur)
    return lines


def rich(job, runs, x, y, width, size=8.0, pit=None, key='rich', bullet=None, bullet_color=None):
    """draw wrapped mixed-style text, first baseline-middle at y (valign middle of line 1). Returns the bottom y."""
    p = pit or pitch(size)
    ind = 0.0
    if bullet:
        ind = tw(bullet + ' ', size) + 1
    lines = rich_layout(runs, width - ind, size)
    for k, ln in enumerate(lines):
        yy = y + k * p
        if k == 0 and bullet:
            T(job, bullet, x, yy, size, color=bullet_color or ln[0][2], key=key)
        # merge consecutive same-style tokens
        grp = []
        for w_, b, c, dx in ln:
            if grp and grp[-1][1] == b and grp[-1][2] == c:
                grp[-1][0] += ' ' + w_
            else:
                grp.append([w_, b, c, dx])
        for w_, b, c, dx in grp:
            T(job, w_, x + ind + dx, yy, size, b, c, key=key)
    return y + len(lines) * p


def rich_lines(runs, width, size, bullet=None):
    ind = tw(bullet + ' ', size) + 1 if bullet else 0
    return len(rich_layout(runs, width - ind, size))


# ------------------------------------------------------------------------------------------------- glyphs
def check(job, cx, cy, s, color, key='check'):
    """a filled hand-drawn style tick of height s centred at (cx, cy)."""
    pts = [(-0.48, 0.02), (-0.36, -0.07), (-0.13, 0.20), (0.40, -0.52), (0.50, -0.45), (-0.10, 0.50)]
    return poly(job, [(cx + px * s, cy + py * s) for px, py in pts], color, None, key)


def star_pts(cx, cy, r, inner=0.45, n=5):
    pts = []
    for k in range(2 * n):
        rr = r if k % 2 == 0 else r * inner
        a = -math.pi / 2 + k * math.pi / n
        pts.append((cx + rr * math.cos(a), cy + rr * math.sin(a)))
    return pts


def star(job, cx, cy, r, fill=None, color='FFFFFF', w=0.75, key='star'):
    return poly(job, star_pts(cx, cy, r), fill, dict(color=color, width_pt=w) if color else None, key)


def chevron_btn(job, cx, cy, r, color, fill='FFFFFF', key='btn'):
    circle(job, cx, cy, r, fill, color, 1.0, key)
    a = r * 0.32
    line(job, [(cx - a * 0.6, cy - a), (cx + a * 0.6, cy), (cx - a * 0.6, cy + a)], color, 1.25, key=key)


def smooth(job, pts, color, w=1.5, key='curve'):
    """a smooth curve through pts with flat tangents at each point (cubic Bezier between neighbours)."""
    if len(pts) < 2:
        return None
    seq, types = [pts[0]], [0]
    for (x0, y0), (x1, y1) in zip(pts, pts[1:]):
        dx = (x1 - x0) / 2.6
        seq += [(x0 + dx, y0), (x1 - dx, y1), (x1, y1)]
        types += [3, 3, 3]
    return C.path(job, [dict(pts=[list(p) for p in seq], types=types, closed=False)], None,
                  dict(color=color, width_pt=w), key, kind='line')


def swoosh(job, x, y, s, color, key='swoosh'):
    """a small curved uplift arrow: tapered tail from (x, y) bending up to the right, filled head; s = width."""
    def bez(t):
        p0, p1, p2 = (0.0, 0.0), (0.55, 0.02), (0.78, -0.5)
        u = 1 - t
        bx = u * u * p0[0] + 2 * u * t * p1[0] + t * t * p2[0]
        by = u * u * p0[1] + 2 * u * t * p1[1] + t * t * p2[1]
        dx = 2 * u * (p1[0] - p0[0]) + 2 * t * (p2[0] - p1[0])
        dy = 2 * u * (p1[1] - p0[1]) + 2 * t * (p2[1] - p1[1])
        L = math.hypot(dx, dy) or 1
        return bx, by, dx / L, dy / L
    top, bot = [], []
    N = 10
    for k in range(N + 1):
        t = k / N
        bx, by, ux, uy = bez(t)
        hw = 0.03 + 0.07 * t
        top.append((x + (bx - uy * hw) * s, y + (by + ux * hw) * s))
        bot.append((x + (bx + uy * hw) * s, y + (by - ux * hw) * s))
    poly(job, top + bot[::-1], color, None, key)
    bx, by, ux, uy = bez(1.0)
    tipx, tipy = bx + ux * 0.32, by + uy * 0.32
    hw = 0.2
    poly(job, [(x + tipx * s, y + tipy * s), (x + (bx - uy * hw) * s, y + (by + ux * hw) * s),
               (x + (bx + uy * hw) * s, y + (by - ux * hw) * s)], color, None, key)


def landscape(job, cx, cy, s, color, w=1.5, key='pic'):
    """outline picture sign (frame, hills and sun) of width s, for a picture placeholder panel."""
    h = s * 0.72
    outline(job, (cx - s / 2, cy - h / 2, s, h), color, w, key=key)
    line(job, [(cx - s / 2, cy + h * 0.32), (cx - s * 0.18, cy - h * 0.08), (cx + s * 0.02, cy + h * 0.14),
               (cx + s * 0.2, cy - h * 0.02), (cx + s / 2, cy + h * 0.3)], color, w, key=key)
    circle(job, cx + s * 0.22, cy - h * 0.24, s * 0.07, None, color, w, key)


def _gring(job, cx, cy, r, fill, color=None, w=0.75, key='glyph'):
    """a glyph's circle drawn as a closed line (an outline ring, or a small dot as a ring as thick as its radius),
    so an icon set inside a tile is ink lines like the liked pages' line icons, not a filled shape over the tile."""
    if fill:
        rr, ww, col = r / 2.0, r, fill
    else:
        rr, ww, col = r, w, color
    pts = [(cx + rr * math.cos(2 * math.pi * k / 36), cy + rr * math.sin(2 * math.pi * k / 36)) for k in range(37)]
    return C.line(job, pts, dict(color=col, width_pt=ww), key)


def glyph(job, kind, cx, cy, s, color, w=0.9, key='glyph'):
    """small outline icons (s = icon size): smile, clock, truck, star, hand, grid, battery, turbine, bag, shirt,
    shoe, ring, hat."""
    pen = dict(color=color, width_pt=w)
    h = s / 2
    if kind == 'smile':
        _gring(job, cx, cy, h, None, color, w, key)
        _gring(job, cx - h * 0.35, cy - h * 0.2, h * 0.09, color, None, key=key)
        _gring(job, cx + h * 0.35, cy - h * 0.2, h * 0.09, color, None, key=key)
        arc = [(cx + h * 0.5 * math.cos(a), cy + h * 0.12 + h * 0.4 * math.sin(a)) for a in
               [math.pi * (0.1 + 0.8 * k / 8) for k in range(9)]]
        line(job, arc, color, w, key=key)
    elif kind == 'clock':
        _gring(job, cx, cy + h * 0.1, h * 0.85, None, color, w, key)
        line(job, [(cx, cy - h * 0.45), (cx, cy + h * 0.1), (cx + h * 0.4, cy + h * 0.1)], color, w, key=key)
        line(job, [(cx - h * 0.25, cy - h * 0.95), (cx + h * 0.25, cy - h * 0.95)], color, w, key=key)
    elif kind == 'truck':
        poly(job, [(cx - h, cy - h * 0.5), (cx + h * 0.2, cy - h * 0.5), (cx + h * 0.2, cy + h * 0.35),
                   (cx - h, cy + h * 0.35)], None, pen, key)
        poly(job, [(cx + h * 0.2, cy - h * 0.2), (cx + h * 0.65, cy - h * 0.2), (cx + h, cy + h * 0.1),
                   (cx + h, cy + h * 0.35), (cx + h * 0.2, cy + h * 0.35)], None, pen, key)
        _gring(job, cx - h * 0.55, cy + h * 0.5, h * 0.2, None, color, w, key)
        _gring(job, cx + h * 0.6, cy + h * 0.5, h * 0.2, None, color, w, key)
        for k in range(3):
            line(job, [(cx - h * 1.45, cy - h * 0.3 + k * h * 0.28), (cx - h * 1.15, cy - h * 0.3 + k * h * 0.28)],
                 color, w, key=key)
    elif kind == 'star':
        poly(job, star_pts(cx, cy, h), None, pen, key)
    elif kind == 'hand':
        # palm with four fingers and a small heart
        for k in range(4):
            fx = cx - h * 0.45 + k * h * 0.3
            poly(job, [(fx - h * 0.11, cy + h * 0.1), (fx - h * 0.11, cy - h * 0.75 + abs(k - 1.5) * h * 0.12),
                       (fx + h * 0.11, cy - h * 0.75 + abs(k - 1.5) * h * 0.12), (fx + h * 0.11, cy + h * 0.1)],
                 None, pen, key, closed=False)
        line(job, [(cx - h * 0.56, cy + h * 0.1), (cx - h * 0.56, cy + h * 0.55), (cx - h * 0.2, cy + h * 0.95),
                   (cx + h * 0.4, cy + h * 0.95), (cx + h * 0.6, cy + h * 0.4), (cx + h * 0.95, cy - h * 0.05)],
             color, w, key=key)
    elif kind == 'grid':
        q = s * 0.62 / 3
        for i in range(3):
            for j in range(3):
                rect(job, (cx - 1.5 * q + j * q + q * 0.12, cy - 1.5 * q + i * q + q * 0.12, q * 0.76, q * 0.76), color,
                     key)
    elif kind == 'battery':
        outline(job, (cx - h * 0.75, cy - h * 0.42, h * 1.4, h * 0.84), color, w, key=key)
        rect(job, (cx + h * 0.65, cy - h * 0.16, h * 0.14, h * 0.32), color, key)
        line(job, [(cx - h * 0.3, cy), (cx - h * 0.05, cy - h * 0.18), (cx + h * 0.02, cy + h * 0.12),
                   (cx + h * 0.3, cy - h * 0.05)], color, w * 0.8, key=key)
    elif kind == 'turbine':
        hub = (cx, cy - h * 0.15)
        line(job, [hub, (cx - h * 0.12, cy + h), (cx + h * 0.12, cy + h), hub], color, w, key=key)
        for a in (-90, 30, 150):
            ra = math.radians(a)
            line(job, [hub, (hub[0] + h * 0.85 * math.cos(ra), hub[1] + h * 0.85 * math.sin(ra))], color, w * 1.3, key=key)
    elif kind == 'bag':
        poly(job, [(cx - h * 0.7, cy - h * 0.15), (cx + h * 0.7, cy - h * 0.15), (cx + h * 0.8, cy + h * 0.7),
                   (cx - h * 0.8, cy + h * 0.7)], color, None, key)
        arc = [(cx + h * 0.4 * math.cos(a), cy - h * 0.15 + h * 0.55 * math.sin(a)) for a in
               [math.pi * (1 + k / 8) for k in range(9)]]
        line(job, arc, color, w * 1.4, key=key)
    elif kind == 'shirt':
        poly(job, [(cx - h * 0.35, cy - h * 0.8), (cx - h * 0.95, cy - h * 0.4), (cx - h * 0.7, cy),
                   (cx - h * 0.5, cy - h * 0.15), (cx - h * 0.5, cy + h * 0.8), (cx + h * 0.5, cy + h * 0.8),
                   (cx + h * 0.5, cy - h * 0.15), (cx + h * 0.7, cy), (cx + h * 0.95, cy - h * 0.4),
                   (cx + h * 0.35, cy - h * 0.8), (cx, cy - h * 0.5)], color, None, key)
    elif kind == 'shoe':
        poly(job, [(cx - h * 0.9, cy + h * 0.5), (cx - h * 0.9, cy - h * 0.1), (cx - h * 0.6, cy - h * 0.1),
                   (cx + h * 0.2, cy + h * 0.15), (cx + h * 0.55, cy - h * 0.6), (cx + h * 0.75, cy - h * 0.55),
                   (cx + h * 0.6, cy + h * 0.5)], color, None, key)
    elif kind == 'ring':
        circle(job, cx, cy + h * 0.2, h * 0.6, None, color, w * 1.6, key)
        poly(job, [(cx - h * 0.3, cy - h * 0.55), (cx + h * 0.3, cy - h * 0.55), (cx, cy - h * 0.25)], color, None, key)
    elif kind == 'hat':
        ellipse(job, cx, cy + h * 0.35, h * 0.95, h * 0.3, color, None, key)
        poly(job, [(cx - h * 0.5, cy + h * 0.35), (cx - h * 0.4, cy - h * 0.6), (cx + h * 0.4, cy - h * 0.6),
                   (cx + h * 0.5, cy + h * 0.35)], color, None, key)
    else:
        circle(job, cx, cy, h * 0.6, color, None, key=key)


# ------------------------------------------------------------------------------------------------- page level
def edges(job):
    """the slide edges in chart points: (left, top, right, bottom)."""
    try:
        prs = job.slide.part.package.presentation_part.presentation
        sw, sh = prs.slide_width / 12700.0, prs.slide_height / 12700.0
    except Exception:
        sw, sh = 720.0, 540.0
    ox, oy = job.box_emu[0] / 12700.0, job.box_emu[1] / 12700.0
    return -ox, -oy, sw - ox, sh - oy


def send_back(job, sh):
    """move a shape to the back of the slide, behind the title, subtitle and source boxes."""
    if sh is None:
        return sh
    el = sh._element
    tree = job.slide.shapes._spTree
    tree.remove(el)
    tree.insert(2, el)
    return sh


def page_band(job, y0, y1, color, key='pageband'):
    """a band across the full slide width from y0 to y1 (chart pt; None = slide edge), sent behind the page text."""
    l, t, r, b = edges(job)
    y0 = t if y0 is None else y0
    y1 = b if y1 is None else y1
    sh = C.rect(job, (l, y0, r - l, y1 - y0), color, key, kind='fill')
    return send_back(job, sh)


def slide_x(job, f):
    """chart x of a point at fraction f of the slide width."""
    l, t, r, b = edges(job)
    return l + (r - l) * f
