"""Shared drawing helpers for family F2 (like_f2*.py). Native shapes only, chart points in the chart box."""
import math
import common as C
import extra_kinds as K


def sty(job, size=None, bold=False, italic=False, color='000000', underline=False):
    s = job.font()
    return s.but(size=size or s.size, bold=bold, italic=italic, color=color, underline=underline)


def pen(color='000000', w=0.75, dash='solid'):
    return dict(color=color, width_pt=w, dash=dash)


def T(job, s, x, y, st, align='l', valign='middle', key='t'):
    if s is None or s == '':
        return None
    return C.text(job, str(s), x, y, st, align=align, valign=valign, key=key)


def TL(job, lines, x, y, st, align='c', valign='middle', key='t', pitch=None):
    return C.text_lines(job, [str(l) for l in lines], x, y, st, align=align, valign=valign, key=key, pitch=pitch)


def W(job, s, width, st):
    """wrap a string (keeps explicit line breaks given as a list)."""
    if isinstance(s, (list, tuple)):
        out = []
        for part in s:
            out += C.wrap(str(part), st, width) or ['']
        return out
    return C.wrap(str(s), st, width) or ['']


def tw(s, st):
    return C.text_width(str(s), st)


def lh(st):
    return C.line_pitch(st)


def poly(job, pts, fill, pn=None, key='poly', closed=True):
    return C.path(job, [dict(pts=[list(p) for p in pts], closed=closed)], fill, pn, key, kind='fill' if fill else 'line')


def outline(job, r, pn, key='box'):
    x, y, w, h = r
    return C.path(job, [dict(pts=[[x, y], [x + w, y], [x + w, y + h], [x, y + h]], closed=True)], None, pn, key, kind='line')


def box(job, r, fill, pn=None, key='box'):
    x, y, w, h = r
    if w <= 0.01 or h <= 0.01:
        return None
    if pn is None:
        return C.rect(job, r, fill, key, kind='fill')
    return C.path(job, [dict(pts=[[x, y], [x + w, y], [x + w, y + h], [x, y + h]], closed=True)], fill, pn, key)


def ln(job, pts, pn, key='line'):
    return C.line(job, pts, pn, key)


def head(job, tip, frm, col, size=5.0, key='arrow', open_=False, w=1.0):
    """arrow head at tip pointing away from frm."""
    (x1, y1), (x0, y0) = tip, frm
    L = math.hypot(x1 - x0, y1 - y0) or 1
    ux, uy = (x1 - x0) / L, (y1 - y0) / L
    bx, by = x1 - ux * size, y1 - uy * size
    a = (bx - uy * size * 0.6, by + ux * size * 0.6)
    b = (bx + uy * size * 0.6, by - ux * size * 0.6)
    if open_:
        C.line(job, [a, (x1, y1), b], pen(col, w), key)
    else:
        C.path(job, [dict(pts=[[x1, y1], list(a), list(b)], closed=True)], col, None, key)
    return bx, by


def arrow(job, a, b, col='77777A', w=1.0, size=5.0, key='arrow', dash='solid', both=False):
    """straight arrow a -> b (head at b; both=True heads at both ends)."""
    L = math.hypot(b[0] - a[0], b[1] - a[1]) or 1
    ux, uy = (b[0] - a[0]) / L, (b[1] - a[1]) / L
    s = (a[0] + ux * size * 0.9, a[1] + uy * size * 0.9) if both else a
    e = (b[0] - ux * size * 0.9, b[1] - uy * size * 0.9)
    C.line(job, [s, e], pen(col, w, dash), key)
    head(job, b, a, col, size, key)
    if both:
        head(job, a, b, col, size, key)


def bezier_through(pts):
    """Catmull-Rom spline through pts -> (points, types) for C.path."""
    out, types = [list(pts[0])], [0]
    for i in range(len(pts) - 1):
        p0 = pts[i - 1] if i else pts[i]
        p1, p2 = pts[i], pts[i + 1]
        p3 = pts[i + 2] if i + 2 < len(pts) else pts[i + 1]
        c1 = (p1[0] + (p2[0] - p0[0]) / 6.0, p1[1] + (p2[1] - p0[1]) / 6.0)
        c2 = (p2[0] - (p3[0] - p1[0]) / 6.0, p2[1] - (p3[1] - p1[1]) / 6.0)
        out += [list(c1), list(c2), list(p2)]
        types += [3, 3, 3]
    return out, types


def curve(job, pts, pn, key='curve'):
    P, ty = bezier_through(pts)
    return C.path(job, [dict(pts=P, types=ty, closed=False)], None, pn, key, kind='line')


def ring_circle(job, cx, cy, r, fill, ring, gap=2.5, ring_w=2.5, key='circle'):
    """filled circle with a concentric outer ring (ring colour), a white gap between them."""
    R = r + gap + ring_w
    C.oval(job, (cx - R, cy - R, 2 * R, 2 * R), ring, key)
    R2 = r + gap
    C.oval(job, (cx - R2, cy - R2, 2 * R2, 2 * R2), 'FFFFFF', key)
    C.oval(job, (cx - r, cy - r, 2 * r, 2 * r), fill, key)


def pct_text(job, num, x, y, big, small, color, bold=True, align='c', key='pct', unit='%'):
    """a number with a smaller unit sign after it (as '85%' with a small %), centred (align c) or from x (align l)."""
    sb = sty(job, big, bold=bold, color=color)
    ss = sty(job, small, bold=bold, color=color)
    w1, w2 = tw(num, sb), tw(unit, ss)
    x0 = x - (w1 + w2) / 2 if align == 'c' else (x if align == 'l' else x - w1 - w2)
    base = y + C.VK.get('ARIAL', 0.33) * big
    C.text(job, num, x0, base, sb, align='l', valign='baseline', key=key)
    C.text(job, unit, x0 + w1, base, ss, align='l', valign='baseline', key=key)
    return w1 + w2


def small_caps(job, s, x, y, size, color, bold=True, align='c', key='caps', ratio=0.78):
    """small caps: first letter of each word at size, the rest upper case at size x ratio. y = baseline."""
    big = sty(job, size, bold=bold, color=color)
    sm = sty(job, size * ratio, bold=bold, color=color)
    parts = []
    for k, word in enumerate(str(s).split(' ')):
        if k:
            parts.append((' ', sm))
        if word:
            parts.append((word[0].upper(), big))
            if len(word) > 1:
                parts.append((word[1:].upper(), sm))
    total = sum(tw(p, st) for p, st in parts)
    cx = x - total / 2 if align == 'c' else (x if align == 'l' else x - total)
    for p, st in parts:
        if p.strip():
            C.text(job, p, cx, y, st, align='l', valign='baseline', key=key)
        cx += tw(p, st)
    return total


def small_caps_width(job, s, size, bold=True, ratio=0.78):
    big = sty(job, size, bold=bold)
    sm = sty(job, size * ratio, bold=bold)
    t = 0
    for k, word in enumerate(str(s).split(' ')):
        if k:
            t += tw(' ', sm)
        if word:
            t += tw(word[0].upper(), big) + (tw(word[1:].upper(), sm) if len(word) > 1 else 0)
    return t


def runs(job, parts, x, y, align='l', key='runs'):
    """one line of mixed runs [(text, style)], y = baseline."""
    total = sum(tw(p, s) for p, s in parts)
    cx = x if align == 'l' else (x - total / 2 if align == 'c' else x - total)
    for p, s in parts:
        if p.strip():
            C.text(job, p, cx, y, s, align='l', valign='baseline', key=key)
        cx += tw(p, s)
    return total


def fmt(v, f=None):
    if v is None:
        return 'NA'
    if isinstance(v, str):
        return v
    return K.fmt(v, f or {})


def ticks_for(lo, hi, n=5):
    return C.nice_ticks(lo, hi, n)


# ------------------------------------------------------------------------------------------------- round 2 helpers
A_NS = 'http://schemas.openxmlformats.org/drawingml/2006/main'


def grad(sh, stops, angle=90.0):
    """replace a shape's fill with a linear gradient: stops [(pos 0..1, hex)], angle in degrees (90 = top to bottom)."""
    from lxml import etree
    if sh is None:
        return sh
    spPr = sh._element.spPr
    for tag in ('solidFill', 'noFill', 'gradFill'):
        for old in spPr.findall('{%s}%s' % (A_NS, tag)):
            spPr.remove(old)
    geom = spPr.find('{%s}custGeom' % A_NS)
    if geom is None:
        geom = spPr.find('{%s}prstGeom' % A_NS)
    idx = list(spPr).index(geom) + 1
    g = etree.Element('{%s}gradFill' % A_NS, rotWithShape='1')
    gs = etree.SubElement(g, '{%s}gsLst' % A_NS)
    for p, c in stops:
        e = etree.SubElement(gs, '{%s}gs' % A_NS, pos=str(int(round(p * 100000))))
        etree.SubElement(e, '{%s}srgbClr' % A_NS, val=c)
    etree.SubElement(g, '{%s}lin' % A_NS, ang=str(int(round(angle * 60000))), scaled='0')
    spPr.insert(idx, g)
    return sh


def pill(job, x, y, w, h, fill, pn=None, key='pill'):
    """rounded pill (semicircle ends) as one custom path; (x, y) = top left."""
    r = min(h / 2.0, w / 2.0)
    k = 0.5523 * r
    x1 = x + w
    P = [[x + r, y], [x1 - r, y],
         [x1 - r + k, y], [x1, y + r - k], [x1, y + r],
         [x1, y + h - r + k], [x1 - r + k, y + h], [x1 - r, y + h],
         [x + r, y + h],
         [x + r - k, y + h], [x, y + h - r + k], [x, y + h - r],
         [x, y + r - k], [x + r - k, y], [x + r, y]]
    ty = [0, 1, 3, 3, 3, 3, 3, 3, 1, 3, 3, 3, 3, 3, 3]
    return C.path(job, [dict(pts=P, types=ty, closed=True)], fill, pn, key)


def rich_wrap(parts, width, size, job, color='000000', bold_color=None):
    """parts [(text, bold)] -> lines of runs [(text, style)] wrapped greedily to width (words keep their style)."""
    import re as _re
    words, pending = [], False
    for t, b in parts:
        for chunk in _re.split(r'( +)', t):
            if not chunk:
                continue
            if chunk.strip() == '':
                pending = True
            else:
                words.append((chunk, b, pending))
                pending = False
    lines, cur, cw = [], [], 0.0
    sp = sty(job, size)
    for tok, b, space_before in words:
        if tok == '':
            continue
        st_ = sty(job, size, bold=b, color=(bold_color or color) if b else color)
        wtok = tw(tok, st_)
        gap = tw(' ', sp) if (cur and space_before) else 0.0
        if cur and cw + gap + wtok > width:
            lines.append(cur)
            cur, cw, gap = [], 0.0, 0.0
        if gap:
            cur.append((' ', sp))
        cur.append((tok, st_))
        cw += gap + wtok
    if cur:
        lines.append(cur)
    out = []
    for line_ in lines:                      # merge neighbours of one look into one run (fewer seams between boxes)
        m = []
        for t, st_ in line_:
            if m and (m[-1][1].bold == st_.bold or t == ' ') and m[-1][1].color == (st_.color if t != ' ' else m[-1][1].color):
                m[-1] = (m[-1][0] + t, m[-1][1])
            else:
                m.append((t, st_))
        out.append(m)
    return out


def brush_arrow(job, a, b, col, bulge=0.1, w0=0.6, w1=4.2, key='brush'):
    """hand painted arrow a -> b: a tapered curved stroke (thin tail, thick near the head), two lighter bristle lines
    along it and an open, slightly uneven chevron head made of two tapered strokes."""
    (x0, y0), (x1, y1) = a, b
    dx, dy = x1 - x0, y1 - y0
    L = math.hypot(dx, dy) or 1.0
    nx, ny = -dy / L, dx / L
    if ny > 0:
        nx, ny = -nx, -ny                  # bulge upwards
    cx, cy = (x0 + x1) / 2 + nx * L * bulge, (y0 + y1) / 2 + ny * L * bulge
    N = 28
    pts, tang = [], []
    for i in range(N + 1):
        t = i / float(N)
        px = (1 - t) ** 2 * x0 + 2 * (1 - t) * t * cx + t * t * x1
        py = (1 - t) ** 2 * y0 + 2 * (1 - t) * t * cy + t * t * y1
        tx = 2 * (1 - t) * (cx - x0) + 2 * t * (x1 - cx)
        ty_ = 2 * (1 - t) * (cy - y0) + 2 * t * (y1 - cy)
        tl = math.hypot(tx, ty_) or 1.0
        pts.append((px, py))
        tang.append((tx / tl, ty_ / tl))
    left, right = [], []
    for i, ((px, py), (tx, ty_)) in enumerate(zip(pts, tang)):
        t = i / float(N)
        w = w0 + (w1 - w0) * min(1.0, t / 0.85) ** 1.3
        if t > 0.93:
            w *= max(0.35, 1 - (t - 0.93) / 0.07 * 0.6)
        ox, oy = -ty_ * w / 2, tx * w / 2
        left.append((px + ox, py + oy))
        right.append((px - ox, py - oy))
    poly(job, left + list(reversed(right)), col, None, key)
    # bristles: thin lighter strokes just off the main stroke
    for off, wd in ((w1 * 0.55, 0.5), (-w1 * 0.5, 0.45)):
        bp = []
        for i, ((px, py), (tx, ty_)) in enumerate(zip(pts, tang)):
            t = i / float(N)
            if 0.18 < t < 0.9:
                bp.append((px - ty_ * off * t, py + tx * off * t))
        if len(bp) > 2:
            C.line(job, bp, pen(col, wd), key)
    # head: two tapered barbs from the tip
    ux, uy = tang[-1]
    for ang, ln_ in ((30, 12.5), (-34, 10.0)):
        r_ = math.radians(ang)
        bx = -(ux * math.cos(r_) - uy * math.sin(r_))
        by = -(ux * math.sin(r_) + uy * math.cos(r_))
        ex, ey = x1 + bx * ln_, y1 + by * ln_
        px_, py_ = -by, bx
        poly(job, [(x1 + px_ * 1.6, y1 + py_ * 1.6), (x1 - px_ * 1.6, y1 - py_ * 1.6),
                   (ex - px_ * 0.35, ey - py_ * 0.35), (ex + px_ * 0.35, ey + py_ * 0.35)], col, None, key)


def hand_loop(job, cx, cy, rx, ry, col, w=1.6, key='loop'):
    """a quick hand drawn loop round a label: a little more than one turn, uneven radius, open ends."""
    pts = []
    N = 30
    a0 = math.radians(-60)
    for i in range(N + 1):
        t = i / float(N)
        a = a0 + t * 2 * math.pi * 1.12
        k = 1.0 + 0.10 * math.sin(3 * a + 0.7) - 0.06 * t
        pts.append((cx + rx * k * math.cos(a), cy + ry * k * math.sin(a)))
    curve(job, pts, pen(col, w), key)


def icon_tile(job, cx, cy, size, kind, col='2E7DFF', key='tile'):
    """white square tile with a thin grey edge and a blue pictogram: 'bars', 'network' or 'blocks'."""
    s = size
    x, y = cx - s / 2, cy - s / 2
    box(job, (x, y, s, s), 'FFFFFF', pen('BFBFBF', 0.75), key)
    u = s / 10.0
    if kind == 'bars':
        outline(job, (x + 2.2 * u, y + 2.6 * u, 5.6 * u, 4.6 * u), pen(col, 0.75), key)
        hs = [1.0, 1.9, 2.8, 3.8]
        for i, hh in enumerate(hs):
            bx = x + 2.6 * u + i * 1.3 * u
            box(job, (bx, y + 7.0 * u - hh * u, 1.0 * u, hh * u), col, None, key)
    elif kind == 'network':
        R = 2.6 * u
        P = [(cx + R * math.sin(2 * math.pi * k / 5), cy - R * math.cos(2 * math.pi * k / 5) + 0.2 * u) for k in range(5)]
        C.line(job, P + [P[0]], pen(col, 0.75), key)
        for px, py in P:
            C.oval(job, (px - 0.85 * u, py - 0.85 * u, 1.7 * u, 1.7 * u), col, key)
    else:
        q = 1.9 * u
        for (i, j) in ((0, 1), (1, 1), (1, 0)):
            bx, by = x + 2.6 * u + i * q, y + 2.8 * u + j * q
            box(job, (bx, by, q - 0.25 * u, q - 0.25 * u), col, pen(col, 0.5), key)


def banner_height(job, spec_banner, width, size=12.5):
    if not spec_banner:
        return 0.0
    sb = sty(job, size, bold=True, color='FFFFFF')
    return len(W(job, spec_banner, width - 16, sb)) * lh(sb) + 7


def banner(job, text, cx, ybot, width, fill='17784F', size=12.5, key='banner'):
    """dark filled conclusion box, white bold centred lines; ybot = bottom edge. Returns its top."""
    sb = sty(job, size, bold=True, color='FFFFFF')
    lines = W(job, text, width - 16, sb)
    h = len(lines) * lh(sb) + 7
    box(job, (cx - width / 2, ybot - h, width, h), fill, None, key)
    TL(job, lines, cx, ybot - h / 2, sb, align='c', valign='middle', key=key)
    return ybot - h


# ------------------------------------------------------------------------------------------------- round 3 helpers
def page_bounds(job):
    """the whole slide in chart points: (left, top, right, bottom); left/top are negative (the slide edge left of and
    above the chart box). Used by forms whose panel runs to the slide edge in the original."""
    try:
        prs = job.slide.part.package.presentation_part.presentation
        sw, sh = prs.slide_width / float(C.EMU_PT), prs.slide_height / float(C.EMU_PT)
    except Exception:
        sw, sh = 720.0, 540.0
    ox, oy = job.ox / float(C.EMU_PT), job.oy / float(C.EMU_PT)
    return -ox, -oy, sw - ox, sh - oy


def source_box(job):
    for shp in job.slide.shapes:
        if shp.name == 'gen_source':
            return shp
    return None


def source_front(job, x=None, w=None, color=None):
    """bring the page's source line in front of shapes drawn over it; optionally move it (x, w in chart points) so it
    sits in a light field of a full bleed page, and recolour it (hex) when it sits on a dark field."""
    shp = source_box(job)
    if shp is None:
        return
    el = shp._element
    tree = el.getparent()
    tree.remove(el)
    tree.append(el)
    if x is not None:
        shp.left = int(job.ox + x * C.EMU_PT)
    if w is not None:
        shp.width = int(w * C.EMU_PT)
    if color:
        from pptx.dml.color import RGBColor
        for p in shp.text_frame.paragraphs:
            for r in p.runs:
                r.font.color.rgb = RGBColor.from_string(color)


def loop_ring(job, x0, x1, cy, h, col='E36C0A', w=1.7, tilt=-2.5, key='ring'):
    """hand drawn open loop round a span x0..x1 at height cy: a slightly tilted, uneven oval that starts low left, runs
    a little more than one turn and ends with a short tail crossing over its start (as a quick pen loop)."""
    cx, rx, ry = (x0 + x1) / 2.0, (x1 - x0) / 2.0, h / 2.0
    ta = math.radians(tilt)
    pts = []
    N = 34
    a0 = math.radians(152)
    for i in range(N + 1):
        t = i / float(N)
        a = a0 + t * 2 * math.pi * 1.1
        k = 1.0 + 0.05 * math.sin(2 * a + 0.9) + 0.07 * t
        px, py = rx * k * math.cos(a), ry * k * math.sin(a) * (1.0 + 0.12 * t)
        pts.append((cx + px * math.cos(ta) - py * math.sin(ta), cy + px * math.sin(ta) + py * math.cos(ta)))
    curve(job, pts, pen(col, w), key)


def page_job(job):
    """a job whose box is the whole slide (chart points = slide points from the top left corner). It shares the shape
    name counter and the text ink list with job, so names stay unique on the slide."""
    try:
        prs = job.slide.part.package.presentation_part.presentation
        sw, sh = prs.slide_width, prs.slide_height
    except Exception:
        sw, sh = 9144000, 6858000
    jb = C.Job(slide=job.slide, box_emu=(0, 0, sw, sh), chart=job.chart, page=job.page)
    jb._n = job._n
    jb.ink = job.ink
    return jb


def Wbal(job, s, width, st):
    """wrap to width, then narrow the width while the line count holds, so the lines come out about even."""
    lines = W(job, s, width, st)
    n = len(lines)
    if n < 2:
        return lines
    w = width
    best = lines
    while w > 20:
        w -= 3
        t = W(job, s, w, st)
        if len(t) > n:
            break
        best = t
    return best


def rough_arrow(job, a, b, col, wmax=2.4, bulge=0.08, head_len=None, seed=1, key='brush'):
    """hand brushed arrow a -> b: a slightly curved stroke that swells in the middle and thins at both ends, with an
    uneven edge and two dry brush streaks along it, and an open V head made of two thin tapered strokes."""
    (x0, y0), (x1, y1) = a, b
    dx, dy = x1 - x0, y1 - y0
    L = math.hypot(dx, dy) or 1.0
    nx, ny = -dy / L, dx / L
    if ny > 0:
        nx, ny = -nx, -ny                  # bulge upwards
    cx, cy = (x0 + x1) / 2 + nx * L * bulge, (y0 + y1) / 2 + ny * L * bulge
    N = 36
    rnd = seed * 7919 + 17

    def nz():
        nonlocal rnd
        rnd = (rnd * 1103515245 + 12345) % 2147483648
        return rnd / 2147483648.0 - 0.5
    pts, tang = [], []
    for i in range(N + 1):
        t = i / float(N)
        px = (1 - t) ** 2 * x0 + 2 * (1 - t) * t * cx + t * t * x1
        py = (1 - t) ** 2 * y0 + 2 * (1 - t) * t * cy + t * t * y1
        tx = 2 * (1 - t) * (cx - x0) + 2 * t * (x1 - cx)
        ty_ = 2 * (1 - t) * (cy - y0) + 2 * t * (y1 - cy)
        tl = math.hypot(tx, ty_) or 1.0
        pts.append((px, py))
        tang.append((tx / tl, ty_ / tl))
    left, right = [], []
    for i, ((px, py), (tx, ty_)) in enumerate(zip(pts, tang)):
        t = i / float(N)
        w = wmax * (0.18 + 0.82 * math.sin(math.pi * min(1.0, t * 1.05)) ** 0.7) * (1 + 0.22 * nz())
        w = max(w, 0.35)
        ol, orr = w / 2 * (1 + 0.25 * nz()), w / 2 * (1 + 0.25 * nz())
        left.append((px - ty_ * ol, py + tx * ol))
        right.append((px + ty_ * orr, py - tx * orr))
    poly(job, left + list(reversed(right)), col, None, key)
    for off, wd, t0, t1 in ((0.95, 0.45, 0.12, 0.7), (-0.9, 0.4, 0.3, 0.88)):
        bp = []
        for i, ((px, py), (tx, ty_)) in enumerate(zip(pts, tang)):
            t = i / float(N)
            if t0 < t < t1:
                o = off * wmax * 0.6 * math.sin(math.pi * t) ** 0.7
                bp.append((px - ty_ * o, py + tx * o))
        if len(bp) > 2:
            C.line(job, bp, pen(col, wd), key)
    ux, uy = tang[-1]
    hl = head_len or min(15.0, max(8.0, L * 0.22))
    for ang, f_ in ((27, 1.0), (-31, 0.92)):
        r_ = math.radians(ang)
        bx = -(ux * math.cos(r_) - uy * math.sin(r_))
        by = -(ux * math.sin(r_) + uy * math.cos(r_))
        ex, ey = x1 + bx * hl * f_, y1 + by * hl * f_
        px_, py_ = -by, bx
        w0 = wmax * 0.5
        poly(job, [(x1 + px_ * w0, y1 + py_ * w0), (x1 - px_ * w0, y1 - py_ * w0),
                   (ex - px_ * 0.2, ey - py_ * 0.2), (ex + px_ * 0.2, ey + py_ * 0.2)], col, None, key)
