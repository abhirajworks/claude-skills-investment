"""Family F1 shared helpers (stacked, 100% and breakout columns). Native shapes only, through common.py primitives.

Short text calls, shapes (rounded box, hatch fill), rings and arcs, braces, dotted brackets, chevron circles, pie slices,
smooth lines, pills, axis breaks and a stacked-column engine used by several F1 kinds."""
import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import common as C                                   # noqa: E402
import rebuild as RB                                 # noqa: E402
from lxml import etree                               # noqa: E402
from pptx.enum.shapes import MSO_SHAPE               # noqa: E402

A = C.A
INK, GREY, MID, LIGHT, RULE = '000000', '77777A', '99999A', 'DDDDDD', 'BDBBBB'

# palettes per colour logic (dark -> light), chosen to follow the liked pages' hue families
GREENS = ['06512E', '1A7A55', '2BB673', 'A8B21D', 'C9C9C9', '1E5B7A']
BLUES = ['1E2E8F', '3355F0', '6E86F5', 'A3B3FA', 'D0D9FD']
TEALS = ['0B2A3C', '1D6F8C', '3E9FB8', 'A5E3EE', 'B1C2FF']
SLATES = ['2B4559', '4A6378', '7A93AB', 'A6BCD2', 'DCE3EA']


def s_(job, size=9.0, bold=False, color=INK, italic=False):
    return job.font().but(size=size, bold=bold, color=color, italic=italic)


def T(job, s, x, y, size=9.0, bold=False, color=INK, align='c', valign='middle', italic=False, key='t', angle=0.0):
    return C.text(job, str(s), x, y, s_(job, size, bold, color, italic), align=align, valign=valign, angle=angle, key=key)


def TL(job, lines, x, y, size=9.0, bold=False, color=INK, align='c', valign='middle', key='t', italic=False):
    return C.text_lines(job, lines, x, y, s_(job, size, bold, color, italic), align=align, valign=valign, key=key)


def W(job, s, width, size=9.0, bold=False):
    return C.wrap(str(s), s_(job, size, bold), width)


def tw(job, s, size=9.0, bold=False):
    return C.text_width(str(s), s_(job, size, bold))


def pitch(job, size=9.0):
    return C.line_pitch(s_(job, size))


def pen(color=RULE, w=0.75, dash='solid'):
    return dict(color=color, width_pt=w, dash=dash)


def ln(job, pts, color=GREY, w=0.75, dash='solid', key='line'):
    return C.line(job, pts, pen(color, w, dash), key)


def rect(job, r, fill, key='seg', line=None, lw=0.75, dash='solid'):
    sh = C.rect(job, r, fill, key) if fill else None
    if line:
        x, y, w, h = r
        C.path(job, [dict(pts=[[x, y], [x + w, y], [x + w, y + h], [x, y + h]], closed=True)], None, pen(line, lw, dash),
               key, kind='line')
    return sh


def shape(job, prst, r, fill, line=None, lw=0.75, key='shape', adj=None, dash='solid'):
    """a preset shape (rounded box, chevron ...) with plain fill and optional outline; no theme style, no shadow."""
    x, y, w, h = r
    sh = job.slide.shapes.add_shape(prst, job.ox + C.E(x), job.oy + C.E(y), max(C.E(w), 1), max(C.E(h), 1))
    sh.name = job.name('fill', key)
    RB._plain(sh)
    if adj is not None:
        sh.adjustments[0] = adj
    RB._fill(sh._element.spPr, fill)
    if line:
        RB._ln(sh._element.spPr, line, lw, dash)
    else:
        RB._ln(sh._element.spPr, None, 0)
    return sh


def rbox(job, r, fill, line=None, lw=0.75, radius=0.06, key='box'):
    return shape(job, MSO_SHAPE.ROUNDED_RECTANGLE, r, fill, line, lw, key, adj=radius)


def hatch(sh, fg='9A9A9A', bg='FFFFFF', prst='wdUpDiag'):
    """turn a shape's solid fill into a native pattern fill (diagonal hatch)."""
    if sh is None:
        return
    spPr = sh._element.spPr
    old = spPr.find('{%s}solidFill' % A)
    p = etree.Element('{%s}pattFill' % A, prst=prst)
    f = etree.SubElement(p, '{%s}fgClr' % A); etree.SubElement(f, '{%s}srgbClr' % A, val=fg)
    b = etree.SubElement(p, '{%s}bgClr' % A); etree.SubElement(b, '{%s}srgbClr' % A, val=bg)
    if old is not None:
        spPr.replace(old, p)
    else:
        spPr.insert(2, p)


def oval(job, cx, cy, r, fill, line=None, lw=1.0, key='dot'):
    return C.oval(job, (cx - r, cy - r, 2 * r, 2 * r), fill, key, pen=pen(line, lw) if line else None)


def arc_pts(cx, cy, r, a0, a1, n=None):
    """points on a circle from angle a0 to a1 (degrees, 0 = up, clockwise)."""
    n = n or max(6, int(abs(a1 - a0) / 4))
    out = []
    for k in range(n + 1):
        a = math.radians(a0 + (a1 - a0) * k / n)
        out.append((cx + r * math.sin(a), cy - r * math.cos(a)))
    return out


def ring_value(job, cx, cy, r, share, dark, light, w=3.0, key='ring'):
    """a donut ring: light full circle, the share drawn as a dark arc from 12 o'clock."""
    oval(job, cx, cy, r, 'FFFFFF', light, w, key)
    if share > 0:
        C.line(job, arc_pts(cx, cy, r, 0, 360 * min(share, 1.0)), dict(color=dark, width_pt=w), key)


def brace(job, x, y0, y1, side='right', d=6.0, color=GREY, w=1.0, key='brace'):
    """vertical curly brace from y0 to y1 at x; the tip points to side (right: tip at x + d)."""
    s = 1 if side == 'right' else -1
    ym = (y0 + y1) / 2
    q = min(d, (y1 - y0) / 4)
    h = d / 2
    # rebuild as: start, bez(3), line, bez(3) to tip, bez(3) back, line, bez(3) end
    P = [[x, y0], [x + s * h, y0], [x + s * h, y0], [x + s * h, y0 + q], [x + s * h, ym - q],
         [x + s * h, ym], [x + s * h, ym], [x + s * d, ym], [x + s * h, ym], [x + s * h, ym], [x + s * h, ym + q],
         [x + s * h, y1 - q], [x + s * h, y1], [x + s * h, y1], [x, y1]]
    Ty = [0, 3, 3, 3, 1, 3, 3, 3, 3, 3, 3, 1, 3, 3, 3]
    C.path(job, [dict(pts=P, types=Ty, closed=False)], None, pen(color, w), key, kind='line')


def hbrace(job, y, x0, x1, side='up', d=6.0, color=GREY, w=1.0, key='brace'):
    """horizontal curly brace from x0 to x1 at y; tip points up (y - d) or down."""
    s = -1 if side == 'up' else 1
    xm = (x0 + x1) / 2
    q = min(d, (x1 - x0) / 4)
    h = d / 2
    P = [[x0, y], [x0, y + s * h], [x0, y + s * h], [x0 + q, y + s * h], [xm - q, y + s * h],
         [xm, y + s * h], [xm, y + s * h], [xm, y + s * d], [xm, y + s * h], [xm, y + s * h], [xm + q, y + s * h],
         [x1 - q, y + s * h], [x1, y + s * h], [x1, y + s * h], [x1, y]]
    Ty = [0, 3, 3, 3, 1, 3, 3, 3, 3, 3, 3, 1, 3, 3, 3]
    C.path(job, [dict(pts=P, types=Ty, closed=False)], None, pen(color, w), key, kind='line')


def dot_bracket(job, x0, x1, y, color=GREY, w=1.0, r=2.6, key='bracket'):
    """a thin rule with a dot at each end (horizontal)."""
    ln(job, [(x0, y), (x1, y)], color, w, key=key)
    oval(job, x0, y, r, color, key=key)
    oval(job, x1, y, r, color, key=key)


def vdot_bracket(job, x, y0, y1, color=GREY, w=1.0, r=2.6, key='bracket'):
    ln(job, [(x, y0), (x, y1)], color, w, key=key)
    oval(job, x, y0, r, color, key=key)
    oval(job, x, y1, r, color, key=key)


def chevron_circle(job, cx, cy, r, fill, mark='FFFFFF', line=None, key='go'):
    """a filled circle with a right-pointing chevron (the 'next' marker between two panels)."""
    oval(job, cx, cy, r, fill, line, 1.0, key)
    k = r * 0.38
    C.line(job, [(cx - k * 0.5, cy - k), (cx + k * 0.6, cy), (cx - k * 0.5, cy + k)],
           dict(color=mark, width_pt=max(1.0, r * 0.16)), key)


def tick_arrow(job, a, b, col=GREY, w=1.0, head=5.0, key='arrow', dash='solid'):
    (x0, y0), (x1, y1) = a, b
    L = math.hypot(x1 - x0, y1 - y0) or 1
    ux, uy = (x1 - x0) / L, (y1 - y0) / L
    bx, by = x1 - ux * head, y1 - uy * head
    C.line(job, [(x0, y0), (bx, by)], pen(col, w, dash), key)
    C.path(job, [dict(pts=[[x1, y1], [bx - uy * head * 0.55, by + ux * head * 0.55],
                           [bx + uy * head * 0.55, by - ux * head * 0.55]], closed=True)], col, None, key)


def smooth(pts, tension=0.5):
    """Catmull-Rom through pts -> (points, types) of a cubic Bezier path (types 0, 3, 3, 3 ...)."""
    if len(pts) < 3:
        return [list(p) for p in pts], [0] + [1] * (len(pts) - 1)
    P, Ty = [list(pts[0])], [0]
    for i in range(len(pts) - 1):
        p0 = pts[i - 1] if i else pts[i]
        p1, p2 = pts[i], pts[i + 1]
        p3 = pts[i + 2] if i + 2 < len(pts) else pts[i + 1]
        k = tension / 3.0
        c1 = [p1[0] + (p2[0] - p0[0]) * k, p1[1] + (p2[1] - p0[1]) * k]
        c2 = [p2[0] - (p3[0] - p1[0]) * k, p2[1] - (p3[1] - p1[1]) * k]
        P += [c1, c2, list(p2)]
        Ty += [3, 3, 3]
    return P, Ty


def smooth_line(job, pts, color, w=1.75, key='line'):
    P, Ty = smooth(pts)
    C.path(job, [dict(pts=P, types=Ty, closed=False)], None, pen(color, w), key, kind='line')


def pill(job, cx, cy, text, fill, size=9.0, bold=True, color=INK, line=None, padx=10, h=None, key='pill'):
    wd = tw(job, text, size, bold) + 2 * padx
    hh = h or size * 2.0
    C.oval(job, (cx - wd / 2, cy - hh / 2, wd, hh), fill, key, pen=pen(line, 0.75) if line else None)
    T(job, text, cx, cy, size, bold, color, key=key)
    return wd


def axis_break(job, x, y, color=INK, w=0.75, key='break'):
    """two short slanted strokes across a baseline at x (an axis break), with a white gap between."""
    C.rect(job, (x - 2.6, y - 3.5, 5.2, 7), 'FFFFFF', key, kind='fill')
    for dx in (-2.4, 2.4):
        ln(job, [(x + dx - 2.0, y + 4.0), (x + dx + 2.0, y - 4.0)], color, w, key=key)


def pie_slice(job, cx, cy, r, a0, a1, fill, edge='FFFFFF', ew=1.5, key='slice'):
    pts = [[cx, cy]] + [list(p) for p in arc_pts(cx, cy, r, a0, a1)]
    C.path(job, [dict(pts=pts, closed=True)], fill, pen(edge, ew) if edge else None, key)


def fmtv(v, f=None):
    f = f or {}
    d = f.get('decimals', 0)
    s = '{:,.{d}f}'.format(v, d=d)
    return '%s%s%s' % (f.get('prefix', ''), s, f.get('suffix', ''))


def slots(x, w, n, gap=0.4):
    """n equal bar slots across [x, x + w]: (left edges, bar width, pitch); gap = share of pitch left empty.
    With the type scale on (every chart form), widths follow chart_style.bar_width: a share of the slot inside caps."""
    if C.CS.ACTIVE['scale']:
        return C.CS.slots(x, w, n, share=min(max(1 - gap, 0.5), 0.72))
    p = w / max(n, 1)
    bw = p * (1 - gap)
    return [x + p * i + (p - bw) / 2 for i in range(n)], bw, p


def fits(job, s, w, h, size=9.0, bold=False, margin=2.0):
    return tw(job, s, size, bold) <= w - 2 * margin and size * 1.15 <= h


def vtext(job, s, cx, cy, size=9.0, bold=False, color=INK, italic=False, key='vt'):
    """text turned 90 degrees (reads bottom to top), its visual centre at (cx, cy)."""
    st = s_(job, size, bold, color, italic)
    wd = C.text_width(str(s), st)
    vk = C.VK.get((st.face or 'ARIAL').upper(), 0.35) * size
    return C.text(job, str(s), cx + vk, cy + wd / 2, st, align='l', valign='baseline', angle=-90, key=key)


def fit_size(job, labels, width, size, bold=False, floor=7.0):
    """largest size <= size at which every label's longest word fits width."""
    s = size
    while s > floor:
        if all(tw(job, w_, s, bold) <= width for l in labels for w_ in str(l).split()):
            return s
        s -= 0.5
    return floor


# ------------------------------------------------------------------------------------------------- round 3: page
WIDE_W = 12192000          # 13.333 in, the 16:9 width at the 7.5 in height of the deck


def widen(job, spec):
    """spec['page'] == 'wide' on a deck that is already 16:9: the chart box runs to the same right margin as its left
    margin, so a form copied from a 16:9 page keeps its proportions; title, subtitle and source boxes widen too.
    The deck size is never changed here. Any other case: the job comes back unchanged."""
    if (spec or {}).get('page') != 'wide':
        return job
    try:
        prs = job.slide.part.package.presentation_part.presentation
    except Exception:
        return job
    sw = prs.slide_width
    if sw < WIDE_W:
        return job
    w = sw - 2 * job.ox
    for shp in list(job.slide.shapes):
        if shp.is_placeholder or shp.name == 'gen_source':
            l, t, h = shp.left, shp.top, shp.height
            if l is None or t is None:
                continue
            shp.left, shp.top, shp.width, shp.height = l, t, int(sw - 2 * l), h
    nj = C.Job(slide=job.slide, box_emu=(job.ox, job.oy, w, job.box_emu[3]), chart=job.chart, page=job.page)
    nj._n = job._n
    nj.ink = job.ink
    return nj


def edges(job):
    """the slide edges in chart points: (left, top, right, bottom); left and top are negative."""
    try:
        prs = job.slide.part.package.presentation_part.presentation
        sw, sh = prs.slide_width / float(C.EMU_PT), prs.slide_height / float(C.EMU_PT)
    except Exception:
        sw, sh = 720.0, 540.0
    ox, oy = job.ox / float(C.EMU_PT), job.oy / float(C.EMU_PT)
    return -ox, -oy, sw - ox, sh - oy


def title_shapes(job):
    return [s for s in job.slide.shapes if s.is_placeholder]


def narrow_title(job, right_pt):
    """keep the title and subtitle boxes left of right_pt (chart pt), so a full height side panel does not sit on them."""
    for shp in title_shapes(job):
        if shp.left is None:
            continue
        r = job.ox + C.E(right_pt)
        l, t, w, h = shp.left, shp.top, shp.width, shp.height
        if l + w > r:
            shp.left, shp.top, shp.width, shp.height = l, t, max(int(r - l), C.E(100)), h


def to_front(job, names=('gen_source',)):
    """move page furniture in front of shapes drawn later (a full bleed panel)."""
    tree = job.slide.shapes._spTree
    for shp in list(job.slide.shapes):
        if shp.is_placeholder or shp.name in names:
            el = shp._element
            tree.remove(el)
            tree.append(el)


def vtag(job, text, cx, cy, length, thick, fill, color='FFFFFF', size=10.0, bold=True):
    """a solid tag that reads bottom to top: one rectangle shape that holds its own text, turned 270 degrees, centred at
    (cx, cy); length runs along the text, thick across it. (Text inside the shape shows; a separate rotated white text
    box over a dark fill does not render.)"""
    from pptx.util import Pt
    from pptx.dml.color import RGBColor
    from pptx.enum.text import PP_ALIGN, MSO_ANCHOR
    sh = job.slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, job.ox + C.E(cx - length / 2), job.oy + C.E(cy - thick / 2),
                                    max(C.E(length), 1), max(C.E(thick), 1))
    sh.name = job.name('fill', 'vtag')
    RB._plain(sh)
    RB._fill(sh._element.spPr, fill)
    RB._ln(sh._element.spPr, None, 0)
    sh.rotation = 270.0
    tf = sh.text_frame
    tf.word_wrap = False
    tf.margin_left = tf.margin_right = tf.margin_top = tf.margin_bottom = 0
    tf.vertical_anchor = MSO_ANCHOR.MIDDLE
    p = tf.paragraphs[0]
    p.alignment = PP_ALIGN.CENTER
    r = p.add_run()
    r.text = str(text)
    f = r.font
    f.size = Pt(size)
    f.bold = bold
    f.name = (job.font().face or 'Arial').title()
    f.color.rgb = RGBColor.from_string(color)
    return sh
