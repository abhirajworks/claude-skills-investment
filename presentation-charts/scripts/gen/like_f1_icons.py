"""Family F1 pictograms and small extras, drawn as native editable shapes (lines, paths, ovals).

icon(job, name, cx, cy, s, color, bg): one pictogram centred at (cx, cy) inside an s x s box.
names: gem, fold, tag, barrel, can, cart, sun, turbine, sea_turbine, target.
Also: grad(shape, stops, angle) for a native linear gradient fill, hatch_lines() for a sparse diagonal hatch,
rich_lines() for paragraphs that start with a bold lead and run on in regular type."""
import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import common as C                                   # noqa: E402
from lxml import etree                               # noqa: E402

A_NS = 'http://schemas.openxmlformats.org/drawingml/2006/main'


def _pen(color, w):
    return dict(color=color, width_pt=w)


def _poly(job, pts, fill, color=None, w=1.0, closed=True, key='icon'):
    return C.path(job, [dict(pts=[list(p) for p in pts], closed=closed)], fill, _pen(color, w) if color else None, key)


def _line(job, pts, color, w=1.0, key='icon'):
    return C.line(job, pts, _pen(color, w), key)


def _circ(job, cx, cy, r, fill, color=None, w=1.0, key='icon'):
    return C.oval(job, (cx - r, cy - r, 2 * r, 2 * r), fill, key, pen=_pen(color, w) if color else None)


def icon(job, name, cx, cy, s, color='FFFFFF', bg='000000', w=None):
    w = w or max(0.8, s / 22.0)
    h = s / 2.0
    if name == 'gem':          # cut stone with short rays around it
        top, mid, bot = cy - h * 0.42, cy - h * 0.08, cy + h * 0.62
        xl, xr, tl, tr = cx - h * 0.62, cx + h * 0.62, cx - h * 0.34, cx + h * 0.34
        _poly(job, [(tl, top), (tr, top), (xr, mid), (cx, bot), (xl, mid)], None, color, w)
        _line(job, [(xl, mid), (xr, mid)], color, w * 0.8)
        _line(job, [(tl, top), (cx - h * 0.2, mid), (cx, bot)], color, w * 0.7)
        _line(job, [(tr, top), (cx + h * 0.2, mid), (cx, bot)], color, w * 0.7)
        _line(job, [(cx, top), (cx - h * 0.2, mid)], color, w * 0.7)
        _line(job, [(cx, top), (cx + h * 0.2, mid)], color, w * 0.7)
        for a in (-60, -30, 0, 30, 60, 90, -90):
            r0, r1 = h * 0.82, h * 1.0
            ra = math.radians(a)
            _line(job, [(cx + r0 * math.sin(ra), cy - h * 0.05 - r0 * math.cos(ra)),
                        (cx + r1 * math.sin(ra), cy - h * 0.05 - r1 * math.cos(ra))], color, w * 0.8)
    elif name == 'fold':       # a filled diamond with a folded-paper pattern cut into it
        _poly(job, [(cx, cy - h), (cx + h, cy), (cx, cy + h), (cx - h, cy)], color)
        k = h * 0.45
        _poly(job, [(cx, cy - k), (cx + k, cy), (cx, cy + k), (cx - k, cy)], None, bg, w)
        _line(job, [(cx - h * 0.5, cy - h * 0.5), (cx - k * 0.5, cy - k * 0.5)], bg, w)
        _line(job, [(cx + h * 0.5, cy + h * 0.5), (cx + k * 0.5, cy + k * 0.5)], bg, w)
        _line(job, [(cx - k, cy), (cx + k, cy)], bg, w * 0.8)
        _line(job, [(cx, cy - k), (cx, cy + k)], bg, w * 0.8)
    elif name == 'tag':        # a price tag turned 45 degrees, hole and a spark mark
        a = math.radians(-40)
        ca, sa = math.cos(a), math.sin(a)
        rot = lambda x, y: (cx + x * ca - y * sa, cy + x * sa + y * ca)
        L, Wd, P = h * 0.95, h * 0.5, h * 0.4
        pts = [(-L, -Wd), (L - P, -Wd), (L, 0), (L - P, Wd), (-L, Wd)]
        _poly(job, [rot(*p) for p in pts], color)
        hx, hy = rot(L - P - h * 0.08, 0)
        _circ(job, hx, hy, h * 0.12, bg)
        _line(job, [rot(-h * 0.45, -Wd * 0.45), rot(-h * 0.05, Wd * 0.05), rot(-h * 0.2, -Wd * 0.05), rot(h * 0.15, Wd * 0.5)],
              bg, w)
    elif name == 'barrel':     # oil barrel with two hoops and a drop
        x0, x1, y0, y1 = cx - h * 0.5, cx + h * 0.5, cy - h * 0.7, cy + h * 0.7
        _poly(job, [(x0, y0), (x1, y0), (x1, y1), (x0, y1)], None, color, w)
        _line(job, [(x0, y0 + h * 0.28), (x1, y0 + h * 0.28)], color, w * 0.8)
        _line(job, [(x0, y1 - h * 0.28), (x1, y1 - h * 0.28)], color, w * 0.8)
        _poly(job, [(cx, cy - h * 0.28), (cx + h * 0.16, cy + h * 0.06), (cx, cy + h * 0.2), (cx - h * 0.16, cy + h * 0.06)],
              color)
    elif name == 'can':        # fuel can with a cut corner and a spout
        x0, x1, y0, y1 = cx - h * 0.55, cx + h * 0.5, cy - h * 0.55, cy + h * 0.72
        _poly(job, [(x0, y0 + h * 0.3), (x0 + h * 0.3, y0), (x1, y0), (x1, y1), (x0, y1)], None, color, w)
        _line(job, [(x0 + h * 0.05, y0 - h * 0.05), (x0 - h * 0.15, y0 - h * 0.3), (x0 + h * 0.15, y0 - h * 0.45)], color, w)
        _poly(job, [(cx - h * 0.15, cy - h * 0.05), (cx + h * 0.3, cy - h * 0.05), (cx + h * 0.3, cy + h * 0.45),
                    (cx - h * 0.15, cy + h * 0.45)], None, color, w * 0.8)
    elif name == 'cart':       # mine cart with lumps of coal and two wheels
        y0, y1 = cy - h * 0.1, cy + h * 0.45
        _poly(job, [(cx - h * 0.8, y0), (cx + h * 0.8, y0), (cx + h * 0.55, y1), (cx - h * 0.55, y1)], color)
        for dx, dy, r in ((-0.45, -0.28, 0.22), (-0.05, -0.36, 0.26), (0.38, -0.27, 0.22), (0.18, -0.6, 0.18),
                          (-0.25, -0.6, 0.17)):
            _circ(job, cx + dx * h, cy + dy * h, r * h, None, color, w * 0.8)
        for dx in (-0.35, 0.35):
            _circ(job, cx + dx * h, y1 + h * 0.18, h * 0.15, bg, color, w)
    elif name == 'sun':        # sun over a small solar panel
        sx, sy = cx - h * 0.25, cy - h * 0.3
        _circ(job, sx, sy, h * 0.28, color)
        for a in range(0, 360, 45):
            ra = math.radians(a)
            _line(job, [(sx + h * 0.38 * math.sin(ra), sy - h * 0.38 * math.cos(ra)),
                        (sx + h * 0.55 * math.sin(ra), sy - h * 0.55 * math.cos(ra))], color, w * 0.8)
        px0, py0, px1, py1 = cx - h * 0.1, cy + h * 0.05, cx + h * 0.85, cy + h * 0.7
        _poly(job, [(px0 + h * 0.15, py0), (px1, py0), (px1 - h * 0.15, py1), (px0, py1)], color)
        for t in (1 / 3, 2 / 3):
            xa, xb = px0 + h * 0.15 + (px1 - px0 - h * 0.15) * t, px0 + (px1 - h * 0.15 - px0) * t
            _line(job, [(xa, py0), (xb, py1)], bg, w * 0.7)
        _line(job, [(px0 + h * 0.07, (py0 + py1) / 2), (px1 - h * 0.07, (py0 + py1) / 2)], bg, w * 0.7)
    elif name in ('turbine', 'sea_turbine'):
        def one(tx, ty, k):
            _line(job, [(tx, ty), (tx - k * 0.06, ty + k * 1.15), (tx + k * 0.06, ty + k * 1.15), (tx, ty)], color, w)
            for a in (0, 120, 240):
                ra = math.radians(a)
                _line(job, [(tx, ty), (tx + k * 0.75 * math.sin(ra), ty - k * 0.75 * math.cos(ra))], color, w * 1.3)
            _circ(job, tx, ty, k * 0.08, color)
        if name == 'turbine':
            one(cx, cy - h * 0.2, h * 0.75)
            _line(job, [(cx - h * 0.7, cy + h * 0.68), (cx + h * 0.7, cy + h * 0.68)], color, w)
        else:
            one(cx - h * 0.35, cy - h * 0.25, h * 0.55)
            one(cx + h * 0.35, cy - h * 0.25, h * 0.55)
            pts = []
            for k in range(13):
                x = cx - h * 0.8 + h * 1.6 * k / 12
                pts.append((x, cy + h * 0.62 + (h * 0.08 if k % 2 else -h * 0.04)))
            _line(job, pts, color, w)
    elif name == 'target':     # rings with an arrow in the bull
        for r in (1.0, 0.68, 0.34):
            _circ(job, cx, cy, h * r, None, color, w)
        _line(job, [(cx, cy), (cx + h * 1.05, cy - h * 1.05)], color, w)
        for d in ((-0.35, 0), (0, 0.35)):
            _line(job, [(cx + h * 0.95, cy - h * 0.95), (cx + h * (0.95 + d[0] + 0.3), cy - h * (0.95 + d[1] + 0.3))],
                  color, w)
    else:                      # plain ring as a fallback
        _circ(job, cx, cy, h * 0.6, None, color, w)


def mix(a, b, t):
    """blend hex colour a toward b by t (0 = a, 1 = b)."""
    pa = [int(a[i:i + 2], 16) for i in (0, 2, 4)]
    pb = [int(b[i:i + 2], 16) for i in (0, 2, 4)]
    return ''.join('%02X' % int(round(x + (y - x) * t)) for x, y in zip(pa, pb))


def grad(sh, stops, angle=0.0):
    """replace a shape's fill with a native linear gradient: stops [(pos 0..1, hex)], angle degrees (0 = left to right)."""
    if sh is None:
        return sh
    spPr = sh._element.spPr
    for tag in ('solidFill', 'noFill', 'gradFill', 'pattFill'):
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


def hatch_lines(job, r, color='C8C8C8', w=0.5, step=6.0, key='hatch'):
    """sparse up-right diagonal lines clipped to the rectangle r (x, y, w, h)."""
    x, y, wd, ht = r
    k = 0.0
    while k < wd + ht:
        # line x + (y_bottom - yy) = x + k  ->  points where the 45 degree line meets the box edges
        x0, y0 = x + k, y + ht
        if k > wd:
            x0, y0 = x + wd, y + ht - (k - wd)
        x1, y1 = x + k - ht, y
        if k < ht:
            x1, y1 = x, y + ht - k
        if (x0 - x1) > 0.5:
            C.line(job, [(x1, y1), (x0, y0)], _pen(color, w), key)
        k += step


def rich_lines(job, runs, width, st):
    """runs [(text, bold)] -> wrapped lines, each a list of (text, bold) parts that fit width at style st."""
    words = [(wd, b) for t, b in runs for wd in t.split()]
    lines, cur = [], []

    def width_of(parts):
        s = 0.0
        for i, (t, b) in enumerate(parts):
            s += C.text_width(t + (' ' if i < len(parts) - 1 else ''), st.but(bold=b))
        return s
    for wd, b in words:
        trial = cur + [(wd, b)]
        if cur and width_of(trial) > width:
            lines.append(cur)
            cur = [(wd, b)]
        else:
            cur = trial
    if cur:
        lines.append(cur)
    if C.CS.ACTIVE['scale'] and len(lines) >= 2 and len(lines[-1]) == 1 and len(lines[-2]) >= 2             and width_of(lines[-2][-1:] + lines[-1]) <= width:
        lines[-1] = lines[-2][-1:] + lines[-1]     # no orphan: the last line takes the word before it
        lines[-2] = lines[-2][:-1]
    out = []
    for ln_ in lines:          # merge same-weight neighbours into parts
        parts = []
        for wd, b in ln_:
            if parts and parts[-1][1] == b:
                parts[-1] = (parts[-1][0] + ' ' + wd, b)
            else:
                parts.append((wd, b))
        out.append(parts)
    return out


def draw_rich(job, lines, x, y_top, st, color='FFFFFF', key='rich'):
    """draw rich_lines output from y_top; returns the height used."""
    p = C.line_pitch(st)
    for i, parts in enumerate(lines):
        xx = x
        yc = y_top + p * i + p / 2
        for j, (t, b) in enumerate(parts):
            s2 = st.but(bold=b, color=color)
            C.text(job, t, xx, yc, s2, align='l', valign='middle', key=key)
            xx += C.text_width(t, s2) + C.text_width(' ', s2) * 0.35
    return p * len(lines)
