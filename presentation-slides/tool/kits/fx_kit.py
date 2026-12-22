"""Colour effects as native, editable PowerPoint shapes: smooth fades, see-through glass, isometric solids.

Every function takes a slide and inches. A colour is a hex string. A stop is (position 0-100, hex, alpha 0-100).
No pictures, no shadows, no glows. A fade always runs inside ONE hue, or from a hue to white, so no tint goes muddy.
"""
import math

from lxml import etree
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_SHAPE
from pptx.enum.text import MSO_ANCHOR, PP_ALIGN
from pptx.oxml.ns import qn
from pptx.util import Inches, Pt

EMU = 914400.0


def mix(a, b, t):
    """a moved toward b by t (0 = a, 1 = b)."""
    pa, pb = (tuple(int(h[i:i + 2], 16) for i in (0, 2, 4)) for h in (a, b))
    return "".join(f"{round(x + (y - x) * t):02X}" for x, y in zip(pa, pb))


def tint(c, t):
    return mix(c, "FFFFFF", t)


def shade(c, t):
    return mix(c, "000000", t)


def _plain(sh, name):
    st = sh._element.find(qn("p:style"))
    if st is not None:
        sh._element.remove(st)
    sp = sh._element.spPr
    if sp.find(qn("a:effectLst")) is None:
        sp.append(sp.makeelement(qn("a:effectLst"), {}))
    if name:
        sh.name = name
    return sh


def _clr(parent, hexc, alpha):
    c = etree.SubElement(parent, qn("a:srgbClr"), val=hexc)
    if alpha is not None and alpha < 100:
        etree.SubElement(c, qn("a:alpha"), val=str(int(alpha * 1000)))


def paint(sh, fill=None, ang=90, alpha=None, line=None, lw=0.75, line_alpha=None, dash=None, name=None, radial=False):
    """fill: a hex, or a list of stops for a smooth fade (ang: 0 left to right, 90 top to bottom)."""
    sp = sh._element.spPr
    for tag in ("a:solidFill", "a:gradFill", "a:noFill", "a:ln", "a:effectLst"):
        for old in sp.findall(qn(tag)):
            sp.remove(old)
    if fill is None:
        etree.SubElement(sp, qn("a:noFill"))
    elif isinstance(fill, str):
        _clr(etree.SubElement(sp, qn("a:solidFill")), fill, alpha)
    else:
        g = etree.SubElement(sp, qn("a:gradFill"), rotWithShape="1")
        gl = etree.SubElement(g, qn("a:gsLst"))
        for st in fill:
            gs = etree.SubElement(gl, qn("a:gs"), pos=str(int(st[0] * 1000)))
            _clr(gs, st[1], st[2] if len(st) > 2 else alpha)
        if radial:
            p = etree.SubElement(g, qn("a:path"), path="circle")
            etree.SubElement(p, qn("a:fillToRect"), l="50000", t="50000", r="50000", b="50000")
        else:
            etree.SubElement(g, qn("a:lin"), ang=str(int(ang * 60000)), scaled="0")
    ln = etree.SubElement(sp, qn("a:ln"), w=str(int(lw * 12700)))
    if line:
        _clr(etree.SubElement(ln, qn("a:solidFill")), line, line_alpha)
        if dash:
            etree.SubElement(ln, qn("a:prstDash"), val=dash)
        etree.SubElement(ln, qn("a:round"))
    else:
        etree.SubElement(ln, qn("a:noFill"))
    etree.SubElement(sp, qn("a:effectLst"))
    return _plain(sh, name)


def poly(s, pts, close=True, **kw):
    p = [(round(x * EMU), round(y * EMU)) for x, y in pts]
    p = [q for i, q in enumerate(p) if i == 0 or q != p[i - 1]]
    if close and len(p) > 2 and p[0] == p[-1]:
        p = p[:-1]
    fb = s.shapes.build_freeform(p[0][0], p[0][1], scale=1.0)
    fb.add_line_segments(p[1:], close=close)
    return paint(fb.convert_to_shape(), **kw)


def rect(s, x, y, w, h, **kw):
    return paint(s.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(x), Inches(y), Inches(w), Inches(h)), **kw)


def oval(s, x, y, w, h, **kw):
    return paint(s.shapes.add_shape(MSO_SHAPE.OVAL, Inches(x), Inches(y), Inches(w), Inches(h)), **kw)


def pill(s, x, y, w, h, r=0.5, **kw):
    sh = s.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(x), Inches(y), Inches(w), Inches(h))
    sh.adjustments[0] = r
    return paint(sh, **kw)


def line(s, x0, y0, x1, y1, color, w=1.0, alpha=None, dash=None, name="Rule"):
    return poly(s, [(x0, y0), (x1, y1)], close=False, line=color, lw=w, line_alpha=alpha, dash=dash, name=name)


def words(s, x, y, w, h, text, pt, color="1E1C1F", bold=False, font="Calibri", align="l", anchor="t", gap=1.0, name="Text"):
    tb = s.shapes.add_textbox(Inches(x), Inches(y), Inches(w), Inches(h))
    tf = tb.text_frame
    tf.word_wrap = True
    tf.margin_left = tf.margin_right = tf.margin_top = tf.margin_bottom = 0
    tf.vertical_anchor = {"t": MSO_ANCHOR.TOP, "m": MSO_ANCHOR.MIDDLE, "b": MSO_ANCHOR.BOTTOM}[anchor]
    for k, t in enumerate(text.split("\n")):
        p = tf.paragraphs[0] if k == 0 else tf.add_paragraph()
        p.alignment = {"l": PP_ALIGN.LEFT, "c": PP_ALIGN.CENTER, "r": PP_ALIGN.RIGHT}[align]
        p.line_spacing = gap
        r = p.add_run()
        r.text = t
        r.font.size, r.font.bold, r.font.name = Pt(pt), bold, font
        r.font.color.rgb = RGBColor.from_string(color)
    tb.name = name
    return tb


def arc(cx, cy, r, a0, a1, n=28):
    """points on a circle, degrees, clockwise on the page from 3 o'clock."""
    return [(cx + r * math.cos(math.radians(a0 + (a1 - a0) * i / n)),
             cy + r * math.sin(math.radians(a0 + (a1 - a0) * i / n))) for i in range(n + 1)]


def bez(p0, p1, p2, p3, n=36):
    out = []
    for i in range(n + 1):
        t = i / n
        a, b, c, d = (1 - t) ** 3, 3 * (1 - t) ** 2 * t, 3 * (1 - t) * t * t, t ** 3
        out.append((a * p0[0] + b * p1[0] + c * p2[0] + d * p3[0], a * p0[1] + b * p1[1] + c * p2[1] + d * p3[1]))
    return out


# ---- page effects for charts and cards -----------------------------------------------------------------

def fade_bar(s, x, base, w, h, color, lit=True, r=0.35, foot="86A6CC", pale="D3DFEE", name="Bar"):
    """A column with one rounded shoulder. The lit one fades from full colour at the top to a lighter blue at the foot
    (never to grey or white: that looks washed out). The others are one pale tint."""
    r = min(r * w, h * 0.9)
    y = base - h
    pts = [(x, base), (x, y)] + arc(x + w - r, y + r, r, -90, 0, 14) + [(x + w, base)]
    fill = [(0, color), (45, mix(color, foot, .38)), (100, foot)] if lit else pale
    return poly(s, pts, fill=fill, ang=90, name=name)


def fade_card(s, x, y, w, h, color="B4CBE6", foot="F1F6FB", r=0.05, name="Card"):
    """A soft card: a clear tint at the head, nearly white at the foot. Pass the head tint itself (B4CBE6 blue, C9CED6 grey,
    A9BFD9 steel), not a dark colour."""
    return pill(s, x, y, w, h, r=r, fill=[(0, color), (100, foot)], ang=90, name=name)


def beam(s, src, a, b, color, name="Beam"):
    """A beam of light: from a point (or a short edge) out to the edge a to b. Strong at the far edge."""
    pts = (list(src) if isinstance(src[0], (tuple, list)) else [src]) + [a, b]
    return poly(s, pts, fill=[(0, tint(color, .90)), (100, color)], ang=0, name=name)


# ---- isometric solids ----------------------------------------------------------------------------------

class Iso:
    """A small isometric stage. ox, oy: where the floor point (0, 0, 0) sits on the page. u: inches per unit.
    x runs down to the right, y runs down to the left, z runs up. Draw from the back to the front."""
    C = math.cos(math.radians(30))

    def __init__(self, s, ox, oy, u, edge="FFFFFF"):
        self.s, self.ox, self.oy, self.u, self.edge = s, ox, oy, u, edge

    def p(self, x, y, z=0):
        return self.ox + (x - y) * self.C * self.u, self.oy + (x + y) * .5 * self.u - z * self.u

    def face(self, pts, **kw):
        return poly(self.s, [self.p(*q) for q in pts], **kw)

    def box(self, x, y, z, w, d, h, color, glass=0, name="Block", edge=True, top=None):
        """glass 0 = solid; 1 to 100 = how clear the faces are."""
        x1, y1, z1 = x + w, y + d, z + h
        ek = dict(line=self.edge, lw=.75, line_alpha=85) if edge else {}
        if glass:
            a = 100 - glass
            for pts in ([(x, y, z), (x1, y, z), (x1, y1, z), (x, y1, z)],
                        [(x, y, z), (x, y1, z), (x, y1, z1), (x, y, z1)],
                        [(x, y, z), (x1, y, z), (x1, y, z1), (x, y, z1)]):
                self.face(pts, fill=tint(color, .55), alpha=a * .45, line=self.edge, lw=.5, line_alpha=55, name=name + " back")
            L = [(0, tint(color, .45), a), (100, tint(color, .05), a * 1.15)]
            R = [(0, tint(color, .62), a), (100, tint(color, .28), a)]
            T = [(0, tint(color, .88), min(100, a * 1.3)), (100, tint(color, .55), a)]
        else:
            L = [(0, color), (100, shade(color, .16))]
            R = [(0, tint(color, .32)), (100, tint(color, .12))]
            T = [(0, tint(color, .74)), (100, tint(color, .52))]
        self.face([(x, y1, z), (x1, y1, z), (x1, y1, z1), (x, y1, z1)], fill=L, ang=90, name=name + " left", **ek)
        self.face([(x1, y1, z), (x1, y, z), (x1, y, z1), (x1, y1, z1)], fill=R, ang=90, name=name + " right", **ek)
        self.face([(x, y, z1), (x1, y, z1), (x1, y1, z1), (x, y1, z1)], fill=top or T, ang=45, name=name + " top", **ek)

    def disc(self, cx, cy, z, r, h, color, glass=0, name="Disc", edge=True):
        a, b = 1.2247 * r * self.u, .7071 * r * self.u
        X, Y = self.p(cx, cy, z)
        H = h * self.u
        al = 100 - glass if glass else None
        ek = dict(line=self.edge, lw=.75, line_alpha=85) if edge else {}
        low = [(X + a * math.cos(math.radians(t)), Y + b * math.sin(math.radians(t))) for t in range(0, 181, 6)]
        if h:
            poly(self.s, low + [(px, py - H) for px, py in reversed(low)],
                 fill=[(0, color, al), (45, tint(color, .42), al), (100, shade(color, .10), al)], ang=0, name=name + " side", **ek)
        oval(self.s, X - a, Y - H - b, 2 * a, 2 * b, fill=[(0, tint(color, .80), al), (100, tint(color, .45), al)], ang=45,
             name=name + " top", **ek)

    def ring(self, cx, cy, z, r0, r1, h, slices, glass=0, name="Ring"):
        """slices: [(share, colour, lift), ...]. A flat ring cut into slices, with one lifted if wanted."""
        tot = sum(q[0] for q in slices)
        t0, items = 200.0, []
        for sh, col, lift in slices:
            t1 = t0 + 360 * sh / tot
            items.append((t0 + 1.2, t1 - 1.2, col, lift))
            t0 = t1
        depth = lambda t: math.cos(math.radians(t)) + math.sin(math.radians(t))  # noqa: E731
        P = lambda t, r, zz: self.p(cx + r * math.cos(math.radians(t)), cy + r * math.sin(math.radians(t)), zz)  # noqa: E731
        al = 100 - glass if glass else None
        ek = dict(line=self.edge, lw=.75, line_alpha=85)
        for a0, a1, col, lift in sorted(items, key=lambda q: depth((q[0] + q[1]) / 2)):
            zb, zt = z + lift, z + lift + h
            n = max(6, int((a1 - a0) / 5))
            ts = [a0 + (a1 - a0) * i / n for i in range(n + 1)]
            wall = lambda run, r, f, nm: poly(self.s, [P(t, r, zb) for t in run] + [P(t, r, zt) for t in reversed(run)],  # noqa: E731
                                              fill=f, ang=0, name=f"{name} {nm}", **ek)
            inner = [t for t in ts if depth(t) < 0]
            if len(inner) > 1:
                wall(inner, r0, [(0, shade(col, .06), al), (100, tint(col, .20), al)], "inner")
            for t in (a0, a1):
                poly(self.s, [P(t, r0, zb), P(t, r1, zb), P(t, r1, zt), P(t, r0, zt)], fill=tint(col, .12), alpha=al,
                     name=name + " cut", **ek)
            outer = [t for t in ts if depth(t) > 0]
            if len(outer) > 1:
                wall(outer, r1, [(0, shade(col, .12), al), (100, tint(col, .25), al)], "outer")
            poly(self.s, [P(t, r1, zt) for t in ts] + [P(t, r0, zt) for t in reversed(ts)],
                 fill=[(0, tint(col, .62), al), (100, tint(col, .22), al)], ang=45, name=name + " top", **ek)

    def ring_up(self, cx, cz, y, r0, r1, t, slices, start=200.0, glass=0, gap=2.0, name="Ring"):
        """A ring that stands up and faces down to the left. slices: [(share, colour, push out), ...]. t: thickness."""
        tot, a = sum(q[0] for q in slices), start
        al = 100 - glass if glass else None
        ek = dict(line=self.edge, lw=.75, line_alpha=80)
        items = []
        for sh, col, push in slices:
            b = a + 360 * sh / tot
            items.append((a + gap, b - gap, col, push))
            a = b
        faces = lambda q: math.cos(math.radians(q)) + math.sin(math.radians(q))  # noqa: E731
        for a0, a1, col, push in sorted(items, key=lambda q: faces((q[0] + q[1]) / 2)):
            m = math.radians((a0 + a1) / 2)
            ox, oz = cx + push * math.cos(m), cz + push * math.sin(m)
            P = lambda q, r, yy: self.p(ox + r * math.cos(math.radians(q)), yy, oz + r * math.sin(math.radians(q)))  # noqa: E731,B023
            n = max(8, int((a1 - a0) / 4))
            ts = [a0 + (a1 - a0) * i / n for i in range(n + 1)]
            for q in (a0, a1):
                poly(self.s, [P(q, r0, y), P(q, r1, y), P(q, r1, y + t), P(q, r0, y + t)], fill=tint(col, .30), alpha=al,
                     name=name + " cut", **ek)
            for run, r, f in ((([q for q in ts if faces(q) < 0]), r0, [(0, tint(col, .10), al), (100, tint(col, .45), al)]),
                              (([q for q in ts if faces(q) > 0]), r1, [(0, tint(col, .62), al), (100, tint(col, .18), al)])):
                if len(run) > 1:
                    poly(self.s, [P(q, r, y) for q in run] + [P(q, r, y + t) for q in reversed(run)], fill=f, ang=60,
                         name=name + " wall", **ek)
            poly(self.s, [P(q, r1, y + t) for q in ts] + [P(q, r0, y + t) for q in reversed(ts)],
                 fill=[(0, tint(col, .42), al), (55, tint(col, .08), al), (100, shade(col, .10), al)], ang=60, name=name + " face", **ek)

    def plate_up(self, x, z, y, w, h, t, color, r=.5, glass=0, name="Plate"):
        """A small rounded plate that stands up and faces down to the left."""
        r = min(r * h, h / 2, w / 2)
        al = 100 - glass if glass else None
        run = []
        for cx, cz, a0 in ((x + w - r, z + h - r, 0), (x + r, z + h - r, 90), (x + r, z + r, 180), (x + w - r, z + r, 270)):
            run += [(cx + r * math.cos(math.radians(a0 + 11.25 * i)), cz + r * math.sin(math.radians(a0 + 11.25 * i)))
                    for i in range(9)]
        back, front = [self.p(a, y, b) for a, b in run], [self.p(a, y + t, b) for a, b in run]
        ek = dict(line=self.edge, lw=.75, line_alpha=80)
        poly(self.s, back, fill=tint(color, .15), alpha=al, name=name + " back", **ek)
        poly(self.s, front, fill=[(0, tint(color, .55), al), (100, tint(color, .12), al)], ang=45, name=name, **ek)

    def ribbon(self, path, y0, y1, color, thick=.12, name="Arrow"):
        """A folded ribbon that climbs: path is [(x, z), ...]; the last two points carry the arrow head."""
        segs = list(zip(path[:-1], path[1:]))
        for k, ((xa, za), (xb, zb)) in enumerate(segs):
            last = k == len(segs) - 1
            slope = zb - za > .05
            f = [(0, tint(color, .18 if slope else .02)), (100, tint(color, .38 if slope else .14))]
            if last:
                m, e = (y0 + y1) / 2, (y1 - y0) * .55
                hx, hz = xa + (xb - xa) * .42, za + (zb - za) * .42
                pts = [(xa, y0, za), (hx, y0, hz), (hx, y0 - e, hz), (xb, m, zb), (hx, y1 + e, hz), (hx, y1, hz), (xa, y1, za)]
                self.face([(hx, y1 + e, hz), (xb, m, zb), (xb, m, zb - thick), (hx, y1 + e, hz - thick)], fill=shade(color, .30),
                          name=name + " edge")
                self.face([(xa, y1, za), (hx, y1, hz), (hx, y1, hz - thick), (xa, y1, za - thick)], fill=shade(color, .30),
                          name=name + " edge")
                self.face(pts, fill=f, ang=315, name=name + " head")
            else:
                self.face([(xa, y1, za), (xb, y1, zb), (xb, y1, zb - thick), (xa, y1, za - thick)], fill=shade(color, .30),
                          name=name + " edge")
                self.face([(xa, y0, za), (xb, y0, zb), (xb, y1, zb), (xa, y1, za)], fill=f, ang=315, name=name + " step")

    def icon(self, name, x, y, z, w, h, color, lw=3.0, thick=None):
        """A line icon drawn on an upright pane that faces down to the left (the plane y = constant)."""
        from icons import outlines
        for run in outlines(name):
            pts = [self.p(x + a / 24 * w, y, z + h - b / 24 * h) for a, b in run]
            if len(pts) < 2:
                pts = pts + [(pts[0][0] + .01, pts[0][1])]
            poly(self.s, pts, close=False, line=color, lw=lw, name=f"Icon {name}")


# ---- shadows, dot fields, tiles, ribbons (added after the study round) -----------------------------------

def shadow(sh, blur=8, dist=3, ang=60, alpha=30, color="0B1E33"):
    """A soft drop shadow. blur and dist in points, ang in degrees (90 = straight down), alpha 0 to 100."""
    sp = sh._element.spPr
    for old in sp.findall(qn("a:effectLst")):
        sp.remove(old)
    ef = etree.SubElement(sp, qn("a:effectLst"))
    o = etree.SubElement(ef, qn("a:outerShdw"), blurRad=str(int(blur * 12700)), dist=str(int(dist * 12700)),
                         dir=str(int(ang * 60000)), algn="ctr", rotWithShape="0")
    _clr(o, color, alpha)
    return sh


def soft(sh, rad=12):
    """Soft edges: the shape melts away at its rim. rad in points."""
    sp = sh._element.spPr
    for old in sp.findall(qn("a:effectLst")):
        sp.remove(old)
    ef = etree.SubElement(sp, qn("a:effectLst"))
    etree.SubElement(ef, qn("a:softEdge"), rad=str(int(rad * 12700)))
    return sh


def multi(s, runs, close=True, **kw):
    """Many outlines in one shape (a dot field, a net of lines), so the slide stays light and easy to select."""
    runs = [[(round(x * EMU), round(y * EMU)) for x, y in r] for r in runs if len(r) > 1]
    fb = s.shapes.build_freeform(runs[0][0][0], runs[0][0][1], scale=1.0)
    fb.add_line_segments(runs[0][1:], close=close)
    for r in runs[1:]:
        fb.move_to(*r[0])
        fb.add_line_segments(r[1:], close=close)
    return paint(fb.convert_to_shape(), **kw)


def corner_glow(s, color, corner="tr", reach=.62, strength=.55, w=13.333, h=7.5, name="Page glow"):
    """The whole page: white, with a soft, clean glow of the hue in one corner. It eases out in small steps, so no band shows."""
    steps = [(k * 12.5, tint(color, 1 - strength * (1 - k / 8) ** 1.5)) for k in range(8)]
    sh = rect(s, 0, 0, w, h, fill=[(p * reach, c) for p, c in steps] + [(reach * 100, "FFFFFF"), (100, "FFFFFF")], radial=True, name=name)
    f = sh._element.spPr.find(qn("a:gradFill")).find(qn("a:path")).find(qn("a:fillToRect"))
    at = dict(tr=("100000", "0", "0", "100000"), tl=("0", "0", "100000", "100000"), br=("100000", "100000", "0", "0"),
              bl=("0", "100000", "100000", "0"))[corner]
    for k, v in zip("ltrb", at):
        f.set(k, v)
    return sh


def page_fade(s, color, strength=.35, back=.14, w=13.333, h=7.5, name="Page glow"):
    """The whole page in one straight fade: the hue in the top right corner, white in the middle, a lighter touch of it bottom left."""
    return rect(s, 0, 0, w, h, fill=[(0, tint(color, 1 - strength)), (6, tint(color, 1 - strength * .97)), (33, "FFFFFF"), (66, "FFFFFF"),
                                     (100, tint(color, 1 - back))], ang=119.5, name=name)


def halftone(s, cx=13.333, cy=0, r=3.8, step=.104, color="FFFFFF", name="Dot field"):
    """The dot field of the glow page, on the top and the right edge. Most dots are tiny. A few are large, in loose groups close
    to the edge. All thin out away from it, so the field stays off the words. r: how far it runs along the edges, in inches."""
    def rnd(i, j):
        v = math.sin(i * 127.1 + j * 311.7) * 43758.5453
        return v - math.floor(v)

    def cloud(i, j):                                             # slow noise, so large dots come in groups
        a, b = i / 3.1, j / 3.1
        x, y = int(a), int(b)
        u, v = a - x, b - y
        return (rnd(x, y) * (1 - u) + rnd(x + 1, y) * u) * (1 - v) + (rnd(x, y + 1) * (1 - u) + rnd(x + 1, y + 1) * u) * v
    dots = {}
    for i in range(int(r / step) + 1):
        for j in range(int(r / step) + 1):
            dx, dy = (i + .55) * step, (j + .35) * step
            k = max((1 - dx / r) * max(0, 1 - dy / .85), (1 - dy / r) * max(0, 1 - dx / 1.05), .9 - math.hypot(dx, dy) / 1.4)
            if k < .05 or rnd(j + 7, i + 3) > .5 + 1.6 * k:
                continue
            edge = max(0, 1 - min(dx, dy * 1.5) / .8)                 # 1 at the edge, 0 well inside the page
            big = cloud(i + 5, j + 9) * .5 + rnd(i + 11, j) * .3 + k * .25 + edge * .22 > .83
            dots[i, j] = dx, dy, k, big
    groups = {}
    for (i, j), (dx, dy, k, big) in dots.items():
        big = big and sum(dots.get((i + a, j + b), (0, 0, 0, 0))[3] for a in (-1, 0, 1) for b in (-1, 0, 1)) > 1      # never one alone
        q = (.044 + .030 * rnd(j, i) if big else .016 + .020 * rnd(i, j + 5)) / 2
        al = min(92, int((48 if big else 40) + 55 * rnd(i + 2, j + 8) * min(1, .45 + k)) // 14 * 14 + 8)
        x, y = cx - dx, cy + dy
        groups.setdefault(al, []).append([(x - q, y - q), (x + q, y - q), (x + q, y + q), (x - q, y + q)])
    for al, g in sorted(groups.items()):
        multi(s, g, fill=color, alpha=al, name=name)


def quarter(cx, cy, r, corner, ry=None, n=20):
    """A quarter disc whose centre sits on one corner of its cell: tl, tr, br, bl."""
    a = dict(tl=0, tr=90, br=180, bl=270)[corner]
    ry = ry or r
    return [(cx, cy)] + [(cx + r * math.cos(math.radians(a + 90 * i / n)), cy + ry * math.sin(math.radians(a + 90 * i / n)))
                         for i in range(n + 1)]


class Tiles:
    """A page of flat geometric tiles in the tints of one hue. Codes: arc, tri, star, ring, flat."""

    def __init__(self, s, cols, rows, shades, w=13.333, h=7.5, x=0, y=0):
        self.s, self.cw, self.ch, self.sh, self.x, self.y = s, w / cols, h / rows, shades, x, y

    def cell(self, c, r):
        return self.x + c * self.cw, self.y + r * self.ch

    def base(self, c, r, k, name="Tile"):
        x, y = self.cell(c, r)
        return rect(self.s, x, y, self.cw + .006, self.ch + .006, fill=self.sh[k], name=name)

    def draw(self, c, r, kind, *a):
        x, y = self.cell(c, r)
        w, h, S = self.cw, self.ch, self.sh
        if kind == "flat":
            self.base(c, r, a[0])
        elif kind == "arc":                       # corner, ground, band, core
            q, g, b, k = a
            self.base(c, r, g)
            cx, cy = x + (w if q[1] == "r" else 0), y + (h if q[0] == "b" else 0)
            poly(self.s, quarter(cx, cy, w, q, h), fill=S[b], name="Tile arc")
            poly(self.s, quarter(cx, cy, w / 2, q, h / 2), fill=S[k], name="Tile core")
        elif kind == "tri":                       # direction of the cut, ground, corner colour
            d, g, t = a
            self.base(c, r, g)
            P = dict(tl=[(x, y), (x + w, y), (x, y + h)], tr=[(x, y), (x + w, y), (x + w, y + h)],
                     br=[(x + w, y), (x + w, y + h), (x, y + h)], bl=[(x, y), (x + w, y + h), (x, y + h)])[d]
            poly(self.s, P, fill=S[t], name="Tile cut")
        elif kind == "star":                      # star colour, then the four corner colours
            self.base(c, r, a[0])
            for q, k in zip(("tl", "tr", "br", "bl"), a[1:]):
                cx, cy = x + (w if q[1] == "r" else 0), y + (h if q[0] == "b" else 0)
                poly(self.s, quarter(cx, cy, w / 2, q, h / 2), fill=S[k], name="Tile star")
        elif kind == "ring":                      # ground, cut, ring colour
            self.draw(c, r, "tri", "br", a[0], a[1])
            d = min(w, h) * .82
            o = oval(self.s, x + (w - d) / 2, y + (h - d) / 2, d, d, name="Tile ring")
            t = d * .19
            paint(o, line=S[a[2]], lw=t * 72, name="Tile ring")
            o.left, o.top = Inches(x + (w - d + t) / 2), Inches(y + (h - d + t) / 2)
            o.width = o.height = Inches(d - t)


def band(path, w0, w1=None):
    """A band round a path of points: returns its left edge, right edge and middle. The width runs from w0 to w1."""
    w1 = w1 or w0
    n, L, R = len(path), [], []
    for i, (x, y) in enumerate(path):
        a, b = path[max(0, i - 1)], path[min(n - 1, i + 1)]
        d = math.hypot(b[0] - a[0], b[1] - a[1]) or 1
        nx, ny = -(b[1] - a[1]) / d, (b[0] - a[0]) / d
        w = (w0 + (w1 - w0) * i / (n - 1)) / 2
        L.append((x + nx * w, y + ny * w))
        R.append((x - nx * w, y - ny * w))
    return L, R, path


def net(s, x, y, w, h, color, n=46, seed=3, link=1.35, name="Net"):
    """A faint net of points and lines, denser toward its right side."""
    import random
    rnd = random.Random(seed)
    P = [(x + w * rnd.random() ** .7, y + h * rnd.random()) for _ in range(n)]
    E = [[P[i], P[j]] for i in range(n) for j in range(i + 1, n) if math.hypot(P[i][0] - P[j][0], P[i][1] - P[j][1]) < link]
    multi(s, E, close=False, line=color, lw=.5, line_alpha=38, name=name + " lines")
    dots = []
    for i, (px, py) in enumerate(P):
        r = .022 + .022 * ((i * 5) % 4) / 3
        dots.append(arc(px, py, r, 0, 330, 11))
    multi(s, dots, fill=color, alpha=62, name=name + " points")


def open_panel(s, x, y, w, h, color="A9B0B9", lw=2.0, r=.3, name="Open panel"):
    """The open frame under a header strip: a line down the left, a round corner, a foot line that fades out to the right."""
    pts = [(x, y), (x, y + h - r)] + arc(x + r, y + h - r, r, 180, 90, 10) + [(x + w, y + h)]
    sh = poly(s, pts, close=False, line=color, lw=lw, name=name)
    ln = sh._element.spPr.find(qn("a:ln"))
    ln.remove(ln.find(qn("a:solidFill")))
    g = ln.makeelement(qn("a:gradFill"), {"rotWithShape": "1"})
    gl = etree.SubElement(g, qn("a:gsLst"))
    for pos, a in ((0, 100), (55, 75), (100, 12)):
        _clr(etree.SubElement(gl, qn("a:gs"), pos=str(pos * 1000)), color, a)
    etree.SubElement(g, qn("a:lin"), ang="0", scaled="0")
    ln.insert(0, g)
    return sh


def arrow(s, x0, y0, x1, y1, color="2F6FB3", w=1.75, name="Arrow"):
    """A straight arrow with an open head (growth arrows over bars, links between steps)."""
    sh = line(s, x0, y0, x1, y1, color, w, name=name)
    ln = sh._element.spPr.find(qn("a:ln"))
    etree.SubElement(ln, qn("a:tailEnd"), type="arrow", w="med", len="med")
    return sh


def bend(s, x0, y0, x1, y1, color="2F6FB3", w=1.75, lift=.35, name="Growth curve"):
    """A curved growth arrow from one point to another."""
    pts = bez((x0, y0), (x0 + (x1 - x0) * .45, y0 - lift * .2), (x1 - (x1 - x0) * .25, y1 + abs(y1 - y0) * .45), (x1, y1), 20)
    sh = poly(s, pts, close=False, line=color, lw=w, name=name)
    etree.SubElement(sh._element.spPr.find(qn("a:ln")), qn("a:tailEnd"), type="arrow", w="med", len="med")
    return sh
