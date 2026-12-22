"""Parts the chart pages of this group share. All helpers here take GRID units: the page is 1400 wide and 787.5 high,
so 105 units are one inch. That keeps every layout number whole and easy to line up."""
import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [os.path.dirname(HERE)]
from avkit import *  # noqa: E402,F401,F403
from avkit import make  # noqa: E402
from avkit import (AMBER, BLUE, CORAL, GREEN, HUE, TEAL, VIOLET, BODY, CELL, DEEP, FOG, GREY, HEAD, INK, MID, MIST, NAVY, NOTE, PALE, SILVER, SKY, SLATE, STEEL, WHITE,  # noqa: E402
                   arc, frame, icon, line, mix, multi, open_panel, oval, page, pill, poly, put, rect, rows, shadow, strip,
                   tint, width)
from duo_icons import LIT, duo, two_tone  # noqa: E402
from logos import place as place_logo  # noqa: E402
from lxml import etree  # noqa: E402
from pptx.oxml.ns import qn  # noqa: E402

G = 105.0
RULE, DARK = "C3C7CD", "2A3A52"                       # thin table rules; slate navy for text heads
SERIES = [NAVY, MID, SKY, "7C8794", "B9C9DC", "3E648C", "A9AEB5", "D5DAE0"]


def hue_bar(name):
    """The fade of a lit column in one of the six hues."""
    d, m, f, _ = HUE[name]
    return [(0, mix(d, m, .5)), (22, m), (100, mix(m, f, .75))]


# ---- thin wrappers in grid units ------------------------------------------------------------------------
def box(s, x, y, w, h, fill=None, **kw):
    kw.setdefault("name", "Box")
    return rect(s, x / G, y / G, w / G, h / G, fill=fill, **kw)


def rbox(s, x, y, w, h, r=8, fill=None, **kw):
    """A box with round corners of radius r."""
    kw.setdefault("name", "Round box")
    return pill(s, x / G, y / G, w / G, h / G, r=min(.5, r / min(w, h)), fill=fill, **kw)


def disc(s, cx, cy, r, fill=None, **kw):
    kw.setdefault("name", "Disc")
    return oval(s, (cx - r) / G, (cy - r) / G, 2 * r / G, 2 * r / G, fill=fill, **kw)


def shape(s, pts, fill=None, **kw):
    kw.setdefault("name", "Shape")
    return poly(s, [(x / G, y / G) for x, y in pts], fill=fill, **kw)


def seg(s, x0, y0, x1, y1, color=RULE, w=.75, dash=None, name="Rule", alpha=None):
    return line(s, x0 / G, y0 / G, x1 / G, y1 / G, color, w, dash=dash, name=name, alpha=alpha)


def txt(s, x, y, w, h, text, pt=11, color=INK, bold=False, align="l", anchor="t", name="Text", gap=1.0, **kw):
    return put(s, x / G, y / G, w / G, h / G, text, pt, color, bold, name=name, gap=gap, align=align, anchor=anchor, **kw)


def ico(s, name, cx, cy, size, color=WHITE, weight=1.0, ground=WHITE, accent=None):
    """An icon by its centre. 'a>b' sets two whole icons on a slant, a at the upper right in the accent and b at the lower left.
    'a@b' sets a small b in the middle of a."""
    x, y = (cx - size / 2) / G, (cy - size / 2) / G
    if "@" in name:
        a, b = name.split("@")
        icon(s, a, x, y, size / G, color=color, weight=weight)
        z = size * .44
        return ico(s, b, cx, cy, z, accent or color, weight)
    if ">" in name or "^" in name:                                 # two whole icons on a slant, nothing masked
        a, b = name.split(">" if ">" in name else "^")
        z = size * .60 / G
        icon(s, a, x + size / G - z, y, z, color=accent or color, weight=weight)
        return icon(s, b, x, y + size / G - z, z, color=color, weight=weight)
    return icon(s, name, x, y, size / G, color=color, weight=weight)


FILLED = {"dog": (4,), "stethoscope": (4,), "syringe": (2,), "store": (1,), "smartphone": (0,), "calendar-check": (2,), "shopping-cart": (1,), "file-check": (0,), "zap": (0,), "leaf": (0,),
          "shield-check": (0,), "trees": (0,), "droplets": (0,), "shovel": (1,), "ruler": (0,), "users": (3,), "clipboard-check": (0,), "bell-ring": (2,), "graduation-cap": (0,), "bed-double": (1,),
          "utensils": (2,), "sailboat": (2,), "bus-front": (3,), "shopping-bag": (2,), "ticket": (0,), "flower-2": (0, 1, 3, 5), "bike": (0, 1), "landmark": (1,), "package": (0,), "house": (0,),
          "megaphone": (0,), "monitor": (0,), "train-front": (0,), "pill": (0,), "heart-pulse": (0,), "truck": (0,), "warehouse": (0,), "wallet": (0,), "plug-zap": (0,), "badge-percent": (0,),
          "key-round": (0,), "thermometer": (0,), "hospital": (1,)}      # the closed parts of an icon that carry colour


def fico(s, name, cx, cy, size, color=NAVY, weight=1.4, tone=None):
    """A line icon with one closed part filled in a soft second hue, as in bank reports. An icon that is not in FILLED stays a line icon."""
    g = ico(s, name, cx, cy, size, color, weight)
    kids = list(g.shapes)
    for k in FILLED.get(name, ()):
        el = kids[k]._element
        for tag in ("a:noFill", "a:solidFill"):
            old = el.spPr.find(qn(tag))
            if old is not None:
                sf = el.spPr.makeelement(qn("a:solidFill"), {})
                etree.SubElement(sf, qn("a:srgbClr"), val=tone or SOFT["teal"])
                el.spPr.replace(old, sf)
                break
        par = el.getparent()                                       # behind the other strokes, so no line is hidden
        par.remove(el)
        par.insert(2, el)
    return g


def tw(text, pt, bold=False):
    """Width of one line of text, in grid units."""
    return width(str(text), pt, bold) * G


def lines_in(text, pt, w, bold=False):
    return rows(str(text).replace(" | ", " "), pt, w / G, bold)


def lh(pt, gap=1.0):
    """Height of one line of text, in grid units."""
    return pt * 1.2 * gap / 72 * G


def points(tb, color=INK, char="\u2022", gap=0, indent=13, left=0):
    """Hanging bullets on every paragraph. indent in grid units."""
    from pptx.util import Pt
    for p in tb.text_frame.paragraphs:
        pp = p._p.get_or_add_pPr()
        pp.set("marL", str(int((left + indent) / G * 914400)))
        pp.set("indent", str(-int(indent / G * 914400)))
        for t in ("a:buClr", "a:buFont", "a:buChar", "a:buNone"):
            for old in pp.findall(qn(t)):
                pp.remove(old)
        c = etree.SubElement(pp, qn("a:buClr"))
        etree.SubElement(c, qn("a:srgbClr"), val=color)
        etree.SubElement(pp, qn("a:buFont"), typeface="Arial")
        etree.SubElement(pp, qn("a:buChar"), char=char)
        p.space_after = Pt(gap)
        # the schema wants spacing before the bullet marks
        for t in ("a:spcAft", "a:spcBef", "a:lnSpc"):
            e = pp.find(qn(t))
            if e is not None:
                pp.remove(e)
                pp.insert(0, e)
    return tb


def bul(s, x, y, w, h, items, pt=11, color=INK, gap=0, name="Points", indent=13, bold=False, lead=1.0, **kw):
    """A bullet list. items: list of strings."""
    items = [items] if isinstance(items, str) else items
    n = sum(lines_in(i, pt, w - indent, bold) for i in items)
    if n * lh(pt) * lead + gap * (len(items) - 1) * 1.46 > h + 3:
        from avkit import WARN
        WARN.append(f"FIT bullets '{name}': {n} lines at {pt} pt do not fit {h:.0f} units: {items[0][:40]}")
    tb = put(s, x / G, y / G, w / G, max(h, 400) / G, "\n".join(items), pt, color, bold, name=name, gap=lead, **kw)
    from pptx.util import Inches
    tb.height = Inches(h / G)
    return points(tb, color, gap=gap, indent=indent)


def turn(s, cx, cy, w, h, text, pt=9.5, color=INK, ang=-90, bold=False, align="c", name="Axis label", **kw):
    """Turned text by its centre. w is the length along the text."""
    tb = txt(s, cx - w / 2, cy - h / 2, w, h, text, pt, color, bold, align=align, anchor="m", name=name, **kw)
    if abs(ang) != 90:
        tb.rotation = ang
        return tb
    from pptx.util import Inches                                   # the words turn inside an upright box, so the box stays on the page
    tb.left, tb.top, tb.width, tb.height = (Inches(v / G) for v in (cx - h / 2, cy - w / 2, h, w))
    tb.text_frame._txBody.bodyPr.set("vert", "vert270" if ang < 0 else "vert")
    return tb


def slant(s, tx, ty, text, pt=9.5, color=INK, w=60, ang=-45, name="Axis label"):
    """An axis label that hangs down to the left from the point tx, ty (its right end)."""
    a = math.radians(-ang)
    return turn(s, tx - w / 2 * math.cos(a), ty + w / 2 * math.sin(a), w, lh(pt), text, pt, color, ang, align="r", name=name)


def tips(sh, head=False, tail=True, kind="triangle", size="med"):
    """Arrow heads on a line. tail = the end of the line, head = its start."""
    ln = sh._element.spPr.find(qn("a:ln"))
    if head:
        etree.SubElement(ln, qn("a:headEnd"), type=kind, w=size, len=size)
    if tail:
        etree.SubElement(ln, qn("a:tailEnd"), type=kind, w=size, len=size)
    return sh


def dart(s, pts, color=INK, w=1.0, dash=None, head=False, tail=True, name="Arrow", size="med", kind="triangle"):
    """A line through points with solid arrow heads."""
    return tips(poly(s, [(x / G, y / G) for x, y in pts], close=False, line=color, lw=w, dash=dash, name=name), head, tail, kind, size)


def span(s, x0, x1, y, color=INK, w=1.0, dash=None, name="Span arrow"):
    return dart(s, [(x0, y), (x1, y)], color, w, dash, True, True, name)


# ---- small parts ----------------------------------------------------------------------------------------
def tag(s, x, y, w, h, text, fill=FOG, color=INK, pt=11.5, bold=False, align="c", name="Chart label"):
    """A flat label box."""
    box(s, x, y, w, h, fill=fill, name=name + " box")
    return txt(s, x + 8, y, w - 16, h, text, pt, color, bold, align=align, anchor="m", name=name)


def ring_icon(s, name, cx, cy, r, color=SKY, fill=None, lw=1.25, size=None, ink=None, weight=1.1, ground=None, accent=None):
    """An icon in a thin ring, about .7 of the ring wide. On a dark panel the ring is SKY and the small lit part is a clear blue."""
    disc(s, cx, cy, r, fill=fill, line=color, lw=lw, name="Icon ring")
    k = 1.5 if "^" in name or ">" in name else 1.38
    ico(s, name, cx, cy, size or r * k, color=ink or color, weight=weight, ground=ground or (NAVY if color == SKY else WHITE),
        accent=accent or ("DDE8F5" if color == SKY else MID))


def bubble_tag(s, x, y, w, h, text, tip=None, side="b", fill=STEEL, color=WHITE, pt=10, r=5, tw_=12, th=8, name="Callout"):
    """A small round-cornered label with a pointer. tip: x of the pointer. side: b (points down), t (points up), l, r."""
    tip = x + w / 2 if tip is None else tip
    m = min(max(tip, x + r + tw_ / 2), x + w - r - tw_ / 2)      # the root of the pointer stays on the straight part
    pts = arc(x + r, y + r, r, 180, 270, 6)
    if side == "t":
        pts += [(m - tw_ / 2, y), (tip, y - th), (m + tw_ / 2, y)]
    pts += arc(x + w - r, y + r, r, 270, 360, 6)
    if side == "r":
        pts += [(x + w, y + h / 2 - tw_ / 2), (x + w + th, y + h / 2), (x + w, y + h / 2 + tw_ / 2)]
    pts += arc(x + w - r, y + h - r, r, 0, 90, 6)
    if side == "b":
        pts += [(m + tw_ / 2, y + h), (tip, y + h + th), (m - tw_ / 2, y + h)]
    pts += arc(x + r, y + h - r, r, 90, 180, 6)
    if side == "l":
        pts += [(x, y + h / 2 + tw_ / 2), (x - th, y + h / 2), (x, y + h / 2 - tw_ / 2)]
    shape(s, pts, fill=fill, name=name + " box")
    return txt(s, x + 3, y, w - 6, h, text, pt, color, align="c", anchor="m", name=name)


def chevron(s, x, y, size=9, color=SKY, name="Chevron"):
    """A small double chevron used as a list mark. x, y: its top left."""
    k = size
    for d in (0, k * .55):
        a = [(x + d, y), (x + d + k * .35, y), (x + d + k * .85, y + k / 2), (x + d + k * .35, y + k), (x + d, y + k), (x + d + k * .5, y + k / 2)]
        shape(s, a, fill=color, name=name)


def country(s, cx, cy, code, r=13, fill=NAVY, color=WHITE, pt=9.5, line_=WHITE):
    """A stand-in for a round flag: a disc with a two-letter code."""
    disc(s, cx, cy, r, fill=fill, line=line_, lw=1.0, name="Country disc")
    return txt(s, cx - r, cy - r, 2 * r, 2 * r, code, pt, color, True, align="c", anchor="m", name="Country code")


def flag(s, x, y, w, h, code, tone=NAVY, pt=10):
    """A neutral flag stand-in: a small plate in two bands with a two-letter code."""
    box(s, x, y, w, h, fill=WHITE, line=SILVER, lw=.75, name="Country plate")
    box(s, x, y, w * .28, h, fill=tone, name="Country plate band")
    return txt(s, x + w * .28, y, w * .72, h, code, pt, INK, True, align="c", anchor="m", name="Country code")


def harvey(s, cx, cy, r, q, color=NAVY, rim=None, back=WHITE, name="Harvey ball"):
    """q: 0 to 4 quarters full."""
    disc(s, cx, cy, r, fill=back, line=rim or color, lw=1.0, name=name + " rim")
    if q >= 4:
        disc(s, cx, cy, r, fill=color, name=name)
    elif q > 0:
        shape(s, [(cx, cy)] + arc(cx, cy, r, -90, -90 + 90 * q, max(6, int(8 * q))), fill=color, name=name)


def meter(s, x, y, w, h, n, of, on=NAVY, off=PALE, gap=3, name="Block meter"):
    """of small blocks in a row, n of them lit."""
    k = (w - gap * (of - 1)) / of
    for i in range(of):
        box(s, x + i * (k + gap), y, k, h, fill=on if i < n else off, name=f"{name} {i + 1}")


def plate(s, x, y, w, h, text, pt=10, fill=WHITE, color=SLATE, rim=SILVER, bold=True, mark=None, name="Name plate"):
    """A firm's place: its real logo when the deck has one on file, else a neutral name plate."""
    b = rbox(s, x, y, w, h, 3, fill=fill, line=rim, lw=.75, name=name + " box")
    if place_logo(s, text, (x + 3) / G, (y + 2) / G, (w - 6) / G, (h - 4) / G, "c", fill if isinstance(fill, str) else WHITE):
        return b
    d = 0
    if mark:
        ico(s, mark, x + h / 2 + 2, y + h / 2, h * .62, color=MID, weight=1.0)
        d = h - 2
    return txt(s, x + d + 2, y, w - d - 4, h, text, pt, color, bold, align="c", anchor="m", name=name)


# ---- charts ---------------------------------------------------------------------------------------------
def donut(s, cx, cy, r, r0, vals, colors, start=-90, rim=WHITE, lw=1.0, name="Slice", skip=0):
    """A ring cut by vals, clockwise from the top. r0 = 0 gives a pie. Returns the middle angle of each slice."""
    tot, a, mids = float(sum(vals)), start, []
    for i, v in enumerate(vals):
        b = a + 360 * v / tot
        mids.append((a + b) / 2)
        if v > 0:
            n = max(4, int((b - a) / 4))
            e = b - .001 if b - a >= 359.99 else b
            if r0:
                pts = arc(cx, cy, r, a, e, n) + list(reversed(arc(cx, cy, r0, a, e, n)))
            else:
                pts = [(cx, cy)] + arc(cx, cy, r, a, e, n)
            shape(s, pts, fill=colors[i % len(colors)], line=rim, lw=lw, name=f"{name} {i + 1}")
        a = b
    return mids


def luma(c):
    r, g, b = (int(c[i:i + 2], 16) for i in (0, 2, 4)) if isinstance(c, str) else (255, 255, 255)
    return .3 * r + .59 * g + .11 * b


def on(c):
    """The word colour that reads on a fill."""
    return WHITE if luma(c) < 150 else INK


def donut_labels(s, cx, cy, r, r0, vals, colors, mids, labels=None, pt=10, small=0, out=None, bold=False, ink=INK, gap=12):
    """Shares inside the slices, and outside when a slice is under `small` per cent or its arc is shorter than the words."""
    tot, rm = float(sum(vals)), r0 + (r - r0) * .54 if r0 else r * .66
    outs = []
    for i, (v, m) in enumerate(zip(vals, mids)):
        t = labels[i] if labels else f"{round(100 * v / tot)}%"
        if v <= 0:
            continue
        a = math.radians(m)
        # room along the slice: across for a slice at the top or foot, up and down for one at the side
        arc_ = 2 * math.pi * rm * v / tot
        need_ = abs(math.sin(a)) * tw(t, pt, bold) + abs(math.cos(a)) * lh(pt) * .78
        if 100 * v / tot >= small and arc_ > need_ + 1:
            x, y = cx + rm * math.cos(a), cy + rm * math.sin(a)
            txt(s, x - 22, y - 9, 44, 18, t, pt, on(colors[i % len(colors)]), bold, align="c", anchor="m", name=f"Share {i + 1}")
        else:
            outs.append((a, t, i))
    # outside labels: pushed apart by angle so they never touch
    ro = r + (out or gap)
    outs.sort()
    pos = [a for a, _, _ in outs]

    def mid_(p, w_):
        return cx + ro * math.cos(p) + math.cos(p) * w_ / 2, cy + ro * math.sin(p) + math.sin(p) * 2

    ws = [tw(t, pt, bold) + 3 for _, t, _ in outs]
    for _ in range(400):
        moved = False
        for k in range(len(pos) - 1):
            (xa, ya), (xb, yb) = mid_(pos[k], ws[k]), mid_(pos[k + 1], ws[k + 1])
            if abs(xa - xb) < (ws[k] + ws[k + 1]) / 2 + 1 and abs(ya - yb) < lh(pt) * .82:
                pos[k] -= .01
                pos[k + 1] += .01
                moved = True
        if not moved:
            break
    for (a, t, i), p in zip(outs, pos):
        x, y = cx + ro * math.cos(p), cy + ro * math.sin(p)
        w_ = tw(t, pt, bold) + 2
        xx = x - w_ / 2 + math.cos(p) * w_ / 2
        yy = y + math.sin(p) * 2
        if abs(p - a) > .12:
            seg(s, cx + (r + 1) * math.cos(a), cy + (r + 1) * math.sin(a), cx + (ro - 3) * math.cos(p), cy + (ro - 3) * math.sin(p), GREY, .5,
                name=f"Leader {i + 1}")
        txt(s, xx, yy - 8, w_, 16, t, pt, ink, bold, align="c", anchor="m", name=f"Share {i + 1}")


class Plot:
    """A plain value-to-place map. x0, x1: the plot sides. y0: foot. y1: top. lo, hi: the values at foot and top."""

    def __init__(self, x0, x1, y0, y1, lo, hi, n=1, pad=0):
        self.x0, self.x1, self.y0, self.y1, self.lo, self.hi, self.n, self.pad = x0, x1, y0, y1, lo, hi, n, pad

    def y(self, v):
        return self.y0 - (v - self.lo) / (self.hi - self.lo) * (self.y0 - self.y1)

    def x(self, i):
        """Point i of n, from edge to edge."""
        return self.x0 + self.pad + (self.x1 - self.x0 - 2 * self.pad) * i / max(1, self.n - 1)

    def slot(self, i):
        """Middle of slot i of n (for columns)."""
        w = (self.x1 - self.x0) / self.n
        return self.x0 + w * (i + .5)


def curve(s, pts, color=STEEL, w=1.75, name="Line", dash=None):
    return poly(s, [(x / G, y / G) for x, y in pts], close=False, line=color, lw=w, name=name, dash=dash)


def dots(s, pts, r=4, fill=SKY, rim=NAVY, lw=1.0, name="Point"):
    for i, (x, y) in enumerate(pts):
        disc(s, x, y, r, fill=fill, line=rim, lw=lw, name=f"{name} {i + 1}")


def label_line(s, pts, texts, pt=10, color=INK, up=9, w=60, bold=False, name="Value", lines=None, keep=None):
    """Values beside the points of a line: above a peak or a rise, below a dip, so words stay off the line."""
    n = len(pts)
    for i, ((x, y), t) in enumerate(zip(pts, texts)):
        if t is None or t == "":
            continue
        a = pts[i - 1][1] if i else y
        b = pts[i + 1][1] if i < n - 1 else y
        below = (keep or {}).get(i, 1 if (y > a + 1 and y > b + 1) else 0)
        yy = y + up - 3 if below else y - up - lh(pt)
        txt(s, x - w / 2, yy, w, lh(pt), t, pt, color, bold, align="c", anchor="m", name=f"{name} {i + 1}")


def column(s, x, base, w, parts, k, colors, labels=None, pt=10, name="Stack", min_h=13, gap=0, bold=False):
    """A stacked column from the foot up. parts: values, k: grid units per 1. Returns the top."""
    y = base
    for i, v in enumerate(parts):
        h = v * k
        if h <= 0:
            continue
        y -= h
        box(s, x, y, w, h - gap, fill=colors[i % len(colors)], name=f"{name} part {i + 1}")
        if labels and h >= min_h:
            f = colors[i % len(colors)]
            txt(s, x - 6, y, w + 12, h, labels[i], pt, on(f if isinstance(f, str) else f[0][1]), bold, align="c", anchor="m", name=f"{name} value {i + 1}")
    return y


def cross(s, cx, cy, r=6, color=MID, w=3):
    """A cross that says no."""
    seg(s, cx - r, cy - r, cx + r, cy + r, color, w, name="Cross")
    seg(s, cx - r, cy + r, cx + r, cy - r, color, w, name="Cross")


def cagr(s, x0, y0, x1, y1, text, pt=10, color=MID, fill=WHITE, w=1.25, rx=None, ry=11, ink=None, bold=True, name="Growth"):
    """A straight growth arrow with its rate in an oval on the middle of it."""
    dart(s, [(x0, y0), (x1, y1)], color, w, name=name + " arrow")
    rx = rx or tw(text, pt, bold) / 2 + 10
    cx, cy = (x0 + x1) / 2, (y0 + y1) / 2
    oval(s, (cx - rx) / G, (cy - ry) / G, 2 * rx / G, 2 * ry / G, fill=fill, line=color, lw=1.0, name=name + " oval")
    return txt(s, cx - rx, cy - ry, 2 * rx, 2 * ry, text, pt, ink or NAVY, bold, align="c", anchor="m", name=name + " rate")


def rate(v0, v1, n):
    """Growth a year, in per cent, from v0 to v1 over n years."""
    return ((v1 / v0) ** (1.0 / n) - 1) * 100


def legend(s, x, y, items, pt=10, gap=22, mark="box", size=10, color=INK, bold=False, name="Legend"):
    """items: [(name, colour), ...] in one row. Returns the right end."""
    for t, c in items:
        if mark == "line":
            seg(s, x, y + lh(pt) / 2, x + 26, y + lh(pt) / 2, c, 3, name=name + " line")
            d = 34
        elif mark == "dot":
            disc(s, x + size / 2, y + lh(pt) / 2, size / 2, fill=c, name=name + " mark")
            d = size + 6
        else:
            box(s, x, y + (lh(pt) - size) / 2, size, size, fill=c, name=name + " mark")
            d = size + 6
        w = tw(t, pt, bold) + 6
        txt(s, x + d, y, w, lh(pt), t, pt, color, bold, anchor="m", name=name + " name")
        x += d + w + gap
    return x


# ---- the page foot and the repeated bands of the first family ------------------------------------------
def city(s, x=1150, y=776, k=1.0, fade=True):
    """A small neutral skyline at the page corner: a soft grey fade, a low viaduct, plain towers with window dots and a striped sun."""
    if fade:
        box(s, 1010, 668, 390, 109, fill=[(0, WHITE), (100, "E8EBEF")], ang=90, name="Skyline fade")
        box(s, 1009, 667, 391, 110, fill=[(0, WHITE, 100), (75, WHITE, 0), (100, WHITE, 0)], ang=0, name="Skyline fade edge")
    P = lambda a, b: ((x + a * k) / G, (y - b * k) / G)  # noqa: E731

    def tower(dx, w, h, c, hatch=None, step=None, dots_=False):
        box(s, x + dx * k, y - h * k, w * k, h * k, fill=c, name="Skyline tower")
        if hatch and dots_:
            runs, r = [], h - 5
            while r > 3:
                q = dx + 2.6
                while q < dx + w - 2:
                    runs.append([P(q, r), P(q + 1.8, r), P(q + 1.8, r - 1.8), P(q, r - 1.8)])
                    q += 3.8
                r -= 4.2
            multi(s, runs, fill=hatch, name="Skyline windows")
        elif hatch:
            runs, q = [], dx + 2.5
            while q < dx + w - 1:
                runs.append([P(q, h - 3), P(q, 0)])
                q += step or 4
            multi(s, runs, close=False, line=hatch, lw=.6, name="Skyline windows")
    # the viaduct
    runs = []
    for i in range(5):
        c0 = -23 + 19 * i
        runs.append([P(c0 - 7.5, 0), P(c0 - 7.5, 13)] + [P(c0 - 7.5 * math.cos(math.radians(q)), 13 + 7.5 * math.sin(math.radians(q))) for q in range(0, 181, 20)] + [P(c0 + 7.5, 13), P(c0 + 7.5, 0)])
    multi(s, runs, close=False, line="A9AEB5", lw=.8, name="Skyline arches")
    box(s, x - 36 * k, y - 23.5 * k, 103 * k, 2.6 * k, fill="A9AEB5", name="Skyline deck")
    for i in range(3):
        rbox(s, x + (-6 + 17 * i) * k, y - 31 * k, 15.5 * k, 6.5 * k, 2, fill=STEEL if i == 2 else "8D9197", name="Skyline train")
    # the sun, cut by stripes
    disc(s, x + 203 * k, y - 83 * k, 11.5 * k, fill=tint(MID, .25), name="Skyline sun")
    for i in range(4):
        seg(s, x + 191 * k, y - (89 - 4.2 * i) * k, x + 215 * k, y - (89 - 4.2 * i) * k, WHITE, .7, name="Skyline sun stripe")
    tower(76, 20, 16, "D9DCE1", WHITE, 4)
    tower(98, 12, 28, STEEL, SKY)
    tower(112, 15, 21, "C3C7CD", WHITE)
    tower(129, 18, 40, "8D9197", FOG)
    tower(149, 13, 54, "C9CDD3", "74797F", dots_=True)
    tower(164, 11, 33, SKY, WHITE)
    tower(177, 17, 82, "74797F", FOG)
    tower(196, 14, 46, "D5D8DD", "74797F", dots_=True)
    tower(211, 9, 24, "B4B7BB", WHITE)


def foot_corner(s):
    """The grey foot rule that steps up round the page number."""
    pts = [(0, 777), (1318, 777)] + [(a * G, b * G) for a, b in bez((1318 / G, 777 / G), (1338 / G, 777 / G), (1336 / G, 745 / G), (1362 / G, 745 / G), 12)] + [(1400, 745)]
    shape(s, pts + [(1400, 787), (1318, 787)], fill=WHITE, name="Page corner")
    shape(s, pts, close=False, line="9A9EA5", lw=1.25, name="Foot rule")


def corner_up(s):
    """Brings the page corner and its number back to the front, after a city drawn over a table."""
    foot_corner(s)
    for sh in list(s.shapes):
        if sh.name == "Page number":
            q = sh._element.getparent()
            q.remove(sh._element)
            q.append(sh._element)


def leaf(s, c, no, art=True, src_y=757, src_w=1000):
    """The 'line' page with its foot: source line low on the page, grey foot rule, skyline and page corner."""
    page(s, dict(c, source=""), "line", no=no)
    from pptx.util import Inches
    num = None
    for sh in list(s.shapes):
        if sh.name == "Source line":
            sh._element.getparent().remove(sh._element)
        if sh.name == "Page number":
            num = sh
    if art:
        city(s, 1150 if art is True else 1373 - 223 * art, k=1.0 if art is True else art)
    foot_corner(s)
    src = c.get("source", "")
    txt(s, 43, src_y, src_w, lh(NOTE) * lines_in(src, NOTE, src_w), src, NOTE, GREY, name="Source line")
    if num is not None:
        num.left, num.top = Inches(1322 / G), Inches(758 / G)
        t = num._element.getparent()
        t.remove(num._element)
        t.append(num._element)


def regime_head(s, x0, x1, y, h, name_, line_, lit=False, pt=13, sub=11, arrow_y=None):
    """The head of one stretch of time: years, a name, and an arrow as wide as the stretch."""
    c = MID if lit else DARK
    txt(s, x0 + 2, y, x1 - x0 - 4, lh(pt), name_, pt, c, True, align="c", name="Stretch years")
    n = lines_in(line_, sub, x1 - x0 - 8)
    txt(s, x0 + 3, y + lh(pt) + 1, x1 - x0 - 6, max(lh(sub) * n, h), line_, sub, INK, align="c", name="Stretch name")
    if arrow_y:
        span(s, x0 + 5, x1 - 5, arrow_y, MID if lit else INK, 1.0)


def lesson_band(s, c, y=592, h=124, split=970, note_w=311, lines_pt=12, gap=2):
    """The foot band: a dark arrow plate with an icon, marked lines, and a pale note box."""
    k = 26
    shape(s, [(37, y + 4), (184, y + 4), (184 + k, y + 4 + (h - 4) / 2), (184, y + h), (37, y + h)], fill=NAVY, name="Lesson plate")
    cy = y + 2 + h / 2
    ring_icon(s, c["lesson_icon"], 83, cy, 29, color=SKY)
    txt(s, 121, cy - 40, 72, 80, c["lesson_head"], 14, WHITE, anchor="m", name="Lesson head")
    x, w = 255, split - 255 - 18
    ns = [lines_in(t, lines_pt, w, False) for t in c["lessons"]]
    tot = sum(ns) * lh(lines_pt) + gap * (len(ns) - 1)
    yy = y + 2 + max(0, (h - tot) / 2)
    for t, n in zip(c["lessons"], ns):
        chevron(s, 230, yy + 5, 9)
        txt(s, x, yy, w, n * lh(lines_pt), t, lines_pt, INK, name="Lesson line")
        yy += n * lh(lines_pt) + gap
    seg(s, split, y, split, y + h, DARK, 1.0, name="Lesson divider")
    box(s, split + 18, y - 1, note_w, h + 4, fill=mix(PALE, WHITE, .30), name="Note box")
    txt(s, split + 32, y - 1, note_w - 28, h + 4, c["note"], 11.5, DARK, align="c", anchor="m", name="Note")


def foot_banner(s, text, icon_name, y=671, h=70, x=45, pt=13):
    """A dark band whose right end sweeps up in an S curve, with an icon, a thin rule and one line of words."""
    right = [(a, b) for a, b in bez((1228, y + h), (1282, y + h), (1268, y), (1330, y), 24)]
    shape(s, [(x, y), (1330, y)] + list(reversed(right)) + [(x, y + h)], fill=NAVY, name="Foot band")
    ring_icon(s, icon_name, 97, y + h / 2, 24, color=SKY)
    seg(s, 147, y + 11, 147, y + h - 11, MID, 1.0, name="Foot band rule")
    txt(s, 168, y + 4, 1050, h - 8, text, pt, WHITE, anchor="m", name="Foot band line")


def regimes(s, edges, y0, y1, fills=None, name="Stretch"):
    """Tall bands behind a chart, each a tint that runs to white at the foot. edges: x of every border."""
    fills = fills or ["C4D6EA", "DDE3F0", "D3D5D9", "C4D6EA"]
    for i in range(len(edges) - 1):
        f = fills[i % len(fills)]
        box(s, edges[i], y0, edges[i + 1] - edges[i], y1 - y0, fill=[(0, f), (45, mix(f, WHITE, .22)), (100, WHITE)], ang=90, name=f"{name} {i + 1}")


# ---- words that keep off a line -------------------------------------------------------------------------
def _hits(r, a, b):
    """Does the straight piece a to b cross the box r (x0, y0, x1, y1)?"""
    (x0, y0), (x1, y1) = a, b
    t0, t1 = 0.0, 1.0
    for p_, q_ in ((x0 - x1, x0 - r[0]), (x1 - x0, r[2] - x0), (y0 - y1, y0 - r[1]), (y1 - y0, r[3] - y0)):
        if p_ == 0:
            if q_ < 0:
                return 0.0
        else:
            t_ = q_ / p_
            if p_ < 0:
                t0 = max(t0, t_)
            else:
                t1 = min(t1, t_)
    return max(0.0, t1 - t0) * math.hypot(x1 - x0, y1 - y0) + .5 if t0 < t1 else 0.0


def _over(r, q):
    return max(0, min(r[2], q[2]) - max(r[0], q[0])) * max(0, min(r[3], q[3]) - max(r[1], q[1]))


def smart_labels(s, pts, texts, pt=10, color=INK, r=0, avoid=(), bounds=None, bold=False, name="Value", others=(), draw=True, gap=2, prefer=None):
    """Values beside the points of a line. Each goes above its point when that is clear, else to the nearest clear place:
    off the line, off the other values and off every box in avoid. others: more lines to keep off. Returns the boxes."""
    segs = [(pts[i], pts[i + 1]) for i in range(len(pts) - 1)]
    for o in others:
        segs += [(o[i], o[i + 1]) for i in range(len(o) - 1)]
    placed = [tuple(q) for q in avoid]
    fixed = set(placed)
    h = lh(pt) * .74                                   # the inked height of a number
    todo = [i for i, t in enumerate(texts) if t not in (None, "")]
    out = {}
    for i in todo:
        x, y = pts[i]
        w = tw(texts[i], pt, bold)
        g = r + gap
        best = None
        order = [(0, -g - h / 2, 0), (0, g + h / 2, 6)]
        for dx in (.25, .5, .75, 1.0):
            order += [(-dx * w / 2 - dx * r, -g - h / 2, 3 * dx + 1), (dx * w / 2 + dx * r, -g - h / 2, 3 * dx + 1.5),
                      (dx * w / 2 + dx * r, g + h / 2, 7 + 3 * dx), (-dx * w / 2 - dx * r, g + h / 2, 7 + 3 * dx)]
        for lift in (4, 8, 12, 17, 23):
            order += [(0, -g - h / 2 - lift, 2 + lift * .85), (-w * .3, -g - h / 2 - lift, 3 + lift * .85), (-w * .55, -g - h / 2 - lift, 4 + lift * .85), (w * .3, -g - h / 2 - lift, 3.5 + lift * .85),
                      (0, g + h / 2 + lift, 8 + lift * .6), (w * .3, g + h / 2 + lift, 8.5 + lift * .6), (-w * .3, g + h / 2 + lift, 8.5 + lift * .6)]
        order += [(-g - w / 2 - 2, 0, 9), (g + w / 2 + 2, 0, 9)]
        for dx, dy, cost in order:
            dip = 0 < i < len(pts) - 1 and pts[i - 1][1] < y - 1 and pts[i + 1][1] < y - 1
            if dip or (prefer and prefer.get(i) == "b"):
                cost = cost - 6 if dy > 0 else cost + 9
            b = (x + dx - w / 2, y + dy - h / 2, x + dx + w / 2, y + dy + h / 2)
            z = (b[0] - 1, b[1] - 1.5, b[2] + 1, b[3] + 1.5)
            for a, e in segs:
                cost += _hits(z, a, e) * 3
            for q in placed:
                cost += _over((b[0] - 3, b[1] - (4 if q in fixed else 1), b[2] + 3, b[3] + (4 if q in fixed else 1)), q) * (.6 if q in fixed else 3)
            for k, (px_, py_) in enumerate(pts):
                if r and _over(z, (px_ - r, py_ - r, px_ + r, py_ + r)):
                    cost += 25
            if bounds:
                cost += 60 * (max(0, bounds[0] - b[0]) + max(0, b[2] - bounds[2]) + max(0, bounds[1] - b[1]) + max(0, b[3] - bounds[3]))
            if best is None or cost < best[0]:
                best = (cost, b)
        placed.append(best[1])
        out[i] = best[1]
        b = best[1]
        if draw:
            cy = (b[1] + b[3]) / 2
            txt(s, b[0] - 6, cy - lh(pt) / 2, w + 12, lh(pt), texts[i], pt, color, bold, align="c", anchor="m", name=f"{name} {i + 1}")
    return out


def num(v, d=0):
    return f"{v:,.{d}f}"


def build(tid, draw, items, file, notes):
    return make(tid, draw, items, os.path.dirname(os.path.abspath(file)), notes)


def y_on(pts, x):
    """The height of a line at x (held flat past its ends)."""
    if x <= pts[0][0]:
        return pts[0][1]
    for (a, b), (c, d) in zip(pts, pts[1:]):
        if a <= x <= c:
            return b + (d - b) * (x - a) / (c - a or 1)
    return pts[-1][1]


# ---- the glow family ------------------------------------------------------------------------------------
BAR_DOWN = [(0, "17406F"), (50, "7FA3CF"), (100, "EAF1F9")]      # columns: full colour at the head, a tint at the foot
BAR_LEFT = [(0, "F3F7FC"), (35, "B4CBE6"), (100, "17406F")]      # bars: a tint at the axis, full colour at the end
PLATE = [(0, "12355F"), (100, "5E97D6")]


def rich(s, x, y, w, h, text, pt=11, color=INK, lit=None, align="l", anchor="t", name="Text", gap=1.0, **kw):
    """Words with **bold** parts. lit: the colour of the bold parts."""
    from pptx.dml.color import RGBColor
    from pptx.util import Pt
    tb = txt(s, x, y, w, h, text.replace("**", ""), pt, color, align=align, anchor=anchor, name=name, gap=gap, **kw)
    for p, t in zip(tb.text_frame.paragraphs, text.split("\n")):
        bits = t.split("**")
        r0 = p.runs[0]
        r0.text = bits[0]
        for i, b in enumerate(bits[1:], 1):
            if not b:
                continue
            r = p.add_run()
            r.text = b
            r.font.size, r.font.name, r.font.bold = Pt(pt), r0.font.name, bool(i % 2)
            r.font.color.rgb = RGBColor.from_string(lit if lit and i % 2 else color)
    return tb


def ital(tb):
    for p in tb.text_frame.paragraphs:
        for r in p.runs:
            r.font.italic = True
    return tb


def dash_box(s, x, y, w, h, color=SKY, lw=1.25, r=3, fill=None, name="Dashed frame", dash="dash"):
    return rbox(s, x, y, w, h, r, fill=fill, line=color, lw=lw, dash=dash, name=name)


def grad_plate(s, x, y, w, h, text, pt=14, r=5, bold=False, name="Lead plate"):
    rbox(s, x, y, w, h, r, fill=PLATE, ang=35, name=name)
    return txt(s, x + 8, y, w - 16, h, text, pt, WHITE, bold, align="c", anchor="m", name=name + " text", gap=.93)


def fade_tip(s, x, y0, y1, d, color="2A62A6", back="FFFFFF", name="Pointer"):
    """A soft pointer: a triangle whose fade runs out at its base. d > 0 points right, d < 0 points left. x: its base."""
    f = [(0, back), (100, color)] if d > 0 else [(0, color), (100, back)]
    return shape(s, [(x, y0), (x + d, (y0 + y1) / 2), (x, y1)], fill=f, ang=0, name=name)


def ball(s, cx, cy, r, text, pt=12, name="Rate ball"):
    b = disc(s, cx, cy, r, fill=PLATE, ang=55, name=name)
    txt(s, cx - r, cy - r, 2 * r, 2 * r, text, pt, WHITE, True, align="c", anchor="m", name=name + " text", gap=.95)
    return b


# ---- the tab family -------------------------------------------------------------------------------------
HEADF, ROWF, CARD = "45648C", "6D8DB8", "E6EDF6"                  # panel heads, row strips, pale cards
LITBAR, PALEBAR = [(0, NAVY), (48, "4A72A6"), (100, "94B3D9")], "D5E0EE"
EDGE, KEY = "A9B0B9", "23528C"                                    # panel edges, key words


def head(s, x, y, w, h, text, pt=13, fill=HEADF, color=WHITE, align="l", bold=True, inset=22, r=None, name="Panel head", gap=.95):
    """A panel head whose top right corner is round."""
    r = r or min(24, h * .75)
    shape(s, [(x, y)] + arc(x + w - r, y + r, r, -90, 0, 10) + [(x + w, y + h), (x, y + h)], fill=fill, name=name)
    return txt(s, x + inset, y, w - inset - 14, h, text, pt, color, bold, align=align, anchor="m", name=name + " text", gap=gap)


def side_panel(s, x, y, w, h, r=36, color=EDGE, lw=2.0, name="Panel edge"):
    """A line down the left, a round corner, a foot line that fades out to the right."""
    return open_panel(s, x / G, y / G, w / G, h / G, color, lw, r / G, name)


def top_corner(s, x, y, w, h, r=14, color=NAVY, lw=1.0, name="Tab outline"):
    """An open outline: a line along the top, a round corner, a line down the right."""
    return shape(s, [(x, y)] + arc(x + w - r, y + r, r, -90, 0, 8) + [(x + w, y + h)], close=False, line=color, lw=lw, name=name)


def shoulder(s, x, base, w, h, lit=True, fill=None, r=.34, name="Bar"):
    """A column with one round shoulder at the top right. fill: a colour or fade of its own."""
    r = min(r * w, h * .9)
    y = base - h
    pts = [(x, base), (x, y)] + arc(x + w - r, y + r, r, -90, 0, 12) + [(x + w, base)]
    return shape(s, pts, fill=fill or (LITBAR if lit else PALEBAR), ang=90, name=name)


def pin(s, cx, top, n, r=15, fill="BFD0E6", ink=NAVY, pt=14, name="Number pin"):
    """A map pin with a number. top: the top of the head. fill: a colour or a fade."""
    cy = top + r
    a = 32
    pts = arc(cx, cy, r, 180 - a, 360 + a, 26) + [(cx, cy + r * 1.72)]
    shape(s, pts, fill=fill, ang=90, name=name)
    disc(s, cx, cy, r * .74, fill=WHITE, name=name + " disc")
    return txt(s, cx - r, cy - r, 2 * r, 2 * r, n, pt, ink, True, align="c", anchor="m", name=name + " number")


def medal(s, cx, cy, r, name, ring=5, color=NAVY, weight=1.1, size=None, fade=((0, "A3BCDD"), (100, NAVY)), accent=MID):
    """An icon in a thick fading ring."""
    disc(s, cx, cy, r, fill=list(fade), ang=305, name="Medal ring")
    disc(s, cx, cy, r - ring, fill=WHITE, name="Medal disc")
    k = 1.52 if "^" in name or ">" in name else 1.44
    ico(s, name, cx, cy, size or (r - ring) * k, color=color, weight=weight, accent=accent)


def outer_arc(s, cx, cy, r0, r1, a0, a1, color="E1E5EA", name="Outer arc"):
    """A thin arc outside a ring that marks the slice that matters."""
    n = max(8, int(abs(a1 - a0) / 5))
    return shape(s, arc(cx, cy, r1, a0, a1, n) + list(reversed(arc(cx, cy, r0, a0, a1, n))), fill=color, name=name)


def outside(s, cx, cy, r, mid, big, small, pt=11, dx=8, w=96, color=INK, name="Slice label"):
    """A share and a name beside a ring, on the side where its slice sits."""
    a = math.radians(mid)
    x, y = cx + r * math.cos(a), cy + r * math.sin(a)
    n = lines_in(small, pt, w)
    h = lh(pt) * (n + 1)
    right = math.cos(a) >= 0
    yy = y - h / 2 + math.sin(a) * h * .30
    tb = txt(s, x + dx if right else x - dx - w, yy, w, h, f"{big}\n{small}", pt, color, align="l" if right else "r", name=name)
    tb.text_frame.paragraphs[0].runs[0].font.bold = True
    return tb


def growth_flag(s, x, y, w, text, x1, stem=None, pt=11, h=17, color=NAVY, name="Growth flag"):
    """A small dark box with a rate, a stem down to the first column and an arrow to the last one."""
    if stem:
        seg(s, x + w / 2, y + h, x + w / 2, stem, color, 1.5, name=name + " stem")
    dart(s, [(x + w, y + h / 2), (x1, y + h / 2)], color, 1.5, name=name + " arrow", kind="arrow")
    box(s, x, y, w, h, fill=color, name=name)
    return txt(s, x, y, w, h, text, pt, WHITE, True, align="c", anchor="m", name=name + " rate")


def takeaways(s, c, y=617, x=139, x1=1276, plate_w=162, h=109, shares=None, pt=11.5):
    """The foot panel: a dark plate and two or three open boxes with a line of words each."""
    T = c["takeaways"]
    side_panel(s, x, y, x1 - x, h, name="Takeaway edge")
    head(s, x + 1, y, plate_w, 35, c.get("takeaway_head", "Key takeaways"), 14, NAVY, inset=16, r=17, name="Takeaway plate")
    n = len(T)
    shares = shares or [1.0 / n] * n
    gap, a = 26, x + 16
    free = x1 - 6 - a - gap * (n - 1)
    for i, t in enumerate(T):
        w = free * shares[i] / sum(shares)
        top_corner(s, a if i else x + plate_w + 7, y + 35, w if i else a + w - (x + plate_w + 7), 58, 14, "9BA3AE", 1.0, name="Takeaway outline")
        txt(s, a + 8, y + 44, w - 22, 61, t, pt, INK, name="Takeaway")
        a += w + gap


def code_note(c):
    """Fills {codes} in the note with the country codes that really stand on this slide."""
    import re
    if "{codes}" not in c.get("source", ""):
        return c
    seen = set()

    def walk(v):
        if isinstance(v, str):
            if re.fullmatch(r"HM|C[A-Z]", v):
                seen.add(v)
        elif isinstance(v, dict):
            for k in v:
                walk(v[k])
        elif isinstance(v, (list, tuple)):
            for k in v:
                walk(k)
    walk({k: v for k, v in c.items() if k != "source"})
    L = sorted(k for k in seen if k != "HM")
    N = [f"Country {k[1]}" for k in L]
    row = len(L) > 2 and ord(L[-1][1]) - ord(L[0][1]) == len(L) - 1
    t = "HM is the home market" if "HM" in seen else ""
    if L:
        t += ", " if t else ""
        t += f"{L[0]} is {N[0]}" if len(L) == 1 else f"{L[0]} to {L[-1]} are {N[0]} to {N[-1]}" if row else f"{', '.join(L[:-1])} and {L[-1]} are {', '.join(N[:-1])} and {N[-1]}"
    return dict(c, source=c["source"].replace("{codes}", t))


def tabpage(s, c, icon_name, no):
    c = code_note(c)
    page(s, c, "tab", icon_name, no)


def color_lead(tb, color):
    """Colour of the lead words of a 'Lead | rest' box."""
    from pptx.dml.color import RGBColor
    tb.text_frame.paragraphs[0].runs[0].font.color.rgb = RGBColor.from_string(color)
    return tb


def ring_names(s, cx, cy, r, vals, names, mids, pt=11, dx=8, wl=100, wr=80, y0=None, y1=None, r_right=None, color=INK, clamp=None):
    """Share and name beside every slice of a ring. When a side is crowded its labels go on one line each. Labels are moved
    apart so they never touch, and stay clear of the ring. clamp: (low, high) degrees for the first label."""
    tot = float(sum(vals))
    sides = {1: [], -1: []}
    y0, y1 = y0 if y0 is not None else cy - r - 34, y1 if y1 is not None else cy + r + 34
    for i, (v, t, m) in enumerate(zip(vals, names, mids)):
        if clamp and i == 0:
            m = min(clamp[1], max(clamp[0], m))
        a = math.radians(m)
        sides[1 if math.cos(a) >= 0 else -1].append([math.sin(a), i, t, v])
    tall = {k: [lh(pt) * (lines_in(q[2], pt, wr if k > 0 else wl) + 1) for q in L] for k, L in sides.items()}
    one = any(sum(v) + 9 * (len(v) - 1) > (y1 - y0) * .80 for v in tall.values())             # one form for the whole ring
    for side, L in sides.items():
        L.sort(key=lambda q: q[0])
        w = wr if side > 0 else wl
        two = [lh(pt) * (lines_in(t, pt, w) + 1) for _, _, t, _ in L]
        hs = [lh(pt) * max(1, lines_in(t.replace("\n", " ") + "  100%", pt, w)) for _, _, t, _ in L] if one else two
        R = r_right if side > 0 and r_right else r
        ys = [cy + R * q[0] + (0 if one else q[0] * h * .3) - h / 2 for q, h in zip(L, hs)]
        for _ in range(80):
            for k in range(len(ys)):
                ys[k] = min(max(ys[k], y0), y1 - hs[k])
            for k in range(len(ys) - 1):
                d = ys[k] + hs[k] + 9 - ys[k + 1]
                if d > 0:
                    ys[k] -= d / 2
                    ys[k + 1] += d / 2
        for (_, i, t, v), y, h in zip(L, ys, hs):
            near = min(abs(y + k_ * h - cy) for k_ in (0, .25, .5, .75, 1))
            x = cx + side * (math.sqrt(max(0, R * R - near * near)) + dx)
            sh_ = f"{100 * v / tot:.0f}%"
            if one:
                w_ = min(w, tw(sh_ + "  " + t.replace("\n", " "), pt, True) + 8)
                rich(s, x if side > 0 else x - w_, y, w_, h, f"**{sh_}** " + t.replace("\n", " "), pt, color, align="l" if side > 0 else "r", name="Slice label")
                continue
            tb = txt(s, x if side > 0 else x - w, y, w, h, f"{sh_}\n{t}", pt, color, align="l" if side > 0 else "r", name="Slice label")
            tb.text_frame.paragraphs[0].runs[0].font.bold = True


# ---- market dashboards: dark heads, one lit column among grey ones, curved growth arrows ----------------
BLUEBAR = [(0, "1F62AE"), (22, "3479C4"), (100, "A9CCEF")]
GREYBAR, NOTEBOX, SQ = "DADCDF", "DCE9F7", "5E97D6"
STACK3 = [[(0, "1F62AE"), (100, "5E97D6")], "7CC7BE", GREYBAR]
RINGS5 = [BLUE, TEAL, AMBER, CORAL, VIOLET, "7C8794"]


def part_tones(names, tones, grey="B4B7BB"):
    """The parts take the tones in order, and a part named Others is always grey."""
    it = iter(tones)
    return [grey if t.lower().startswith("other") else next(it) for t in names]


def dhead(s, x, y, w, text, h=27, pt=13, inset=21):
    return head(s, x, y, w, h, text, pt, NAVY, inset=inset, r=min(15, h * .55), name="Panel head")


def unit_line(s, x, y, text, w=360, pt=10.5):
    return ital(txt(s, x, y, w, 18, text, pt, INK, anchor="m", name="Unit"))


def plain(t):
    return t.replace("**", "")


def rlines(t, pt, w):
    """Lines a **marked** text takes: bold words are wider, so the measure errs on the wide side."""
    share = len("".join(t.split("**")[1::2])) / max(1.0, len(plain(t)))
    return lines_in(plain(t), pt, w / (1 + .05 * share))


def note_box(s, x, y, w, h, text, pt=10.5, align="l", inset=14, fill=NOTEBOX, lit=None, name="Note box", gap=1.0):
    box(s, x, y, w, h, fill=fill, name=name)
    return rich(s, x + inset, y, w - 2 * inset, h, text, pt, INK, lit, align=align, anchor="m", name=name + " words", gap=gap)


TONES_FLAG = [NAVY, "7C8794", "6E94C4", "4F7396", "A9AEB5", "8FAED2", "5E6A78", "94A3B8", "C3C7CD"]


def flag_disc(s, cx, cy, r, code, tone=NAVY, pt=None):
    """A neutral round flag: two bands of one tone, a white band with a two-letter code, a soft shadow."""
    d = disc(s, cx, cy, r, fill=tone, line=WHITE, lw=.75, name="Country disc")
    shadow(d, blur=6, dist=3, ang=50, alpha=38)
    a = 27
    pts = arc(cx, cy, r - .6, -a, a, 8) + arc(cx, cy, r - .6, 180 - a, 180 + a, 8)
    shape(s, pts, fill=WHITE, name="Country band")
    return txt(s, cx - r, cy - r, 2 * r, 2 * r, code, pt or max(9.5, r * .56), INK, True, align="c", anchor="m", name="Country code")


def grow(s, p, q, text, color=MID, w=1.75, pt=11, side="up", name="Growth", bow=.68):
    """A curved arrow that starts flat and swings up, with its rate beside the middle of it."""
    (x0, y0), (x1, y1) = p, q
    c = (x0 + (x1 - x0) * bow, y0 + (y1 - y0) * .10)
    pts = []
    for i in range(17):
        t = i / 16.0
        pts.append(((1 - t) ** 2 * x0 + 2 * t * (1 - t) * c[0] + t * t * x1, (1 - t) ** 2 * y0 + 2 * t * (1 - t) * c[1] + t * t * y1))
    dart(s, pts, color, w, name=name + " arrow", kind="arrow")
    wd = tw(text, pt, True) + 4
    mx, my = pts[8]
    slope = abs(y1 - y0) / max(1.0, abs(x1 - x0))
    if side == "down":
        bx, by = mx + 4, my + 3
    elif slope < .45:
        bx, by = mx - wd / 2 - 3, my - 21 - 6 * slope
    else:
        bx, by = mx - wd - 7, my - 17
    return txt(s, bx, by, wd, 18, text, pt, INK, True, align="c", anchor="m", name=name + " rate")


def mid(v):
    return sum(v) / 2.0 if isinstance(v, (tuple, list)) else float(v)


def say(v, fmt="{}"):
    if isinstance(v, (tuple, list)):
        return f"{num(v[0], 0 if v[0] == int(v[0]) else 1)} - " + fmt.format(num(v[1], 0 if v[1] == int(v[1]) else 1))
    return fmt.format(num(v, 0 if v == int(v) else 1))


def year_of(t):
    return int("".join(ch for ch in str(t) if ch.isdigit())[:4])


def bars(s, x0, x1, base, top, data, lit=None, fmt="{}", w=58, pt=12, flags=False, years=True, arrows=(), tones=None, r=19, avg=None, right=0, name="Column", lab_pt=11.5, in_h=30):
    """Shoulder columns from x0 to x1, the lit ones in the bright blue. data: (label or code, value or range).
    arrows: (from, to) pairs whose yearly rate is worked out from the years. Returns [(x, top, middle)]."""
    n = len(data)
    lit = [n - 1] if lit is None else lit
    X1 = x1 - right
    w = min(w, (X1 - x0) / n * .82)
    st = (X1 - x0 - w) / max(1, n - 1)
    k = (base - top) / max([mid(v) for _, v in data] + ([avg["v"]] if avg else []))
    out = []
    for i, (t, v) in enumerate(data):
        x, h = x0 + st * i, max(3.0, mid(v) * k)
        on_ = i in lit
        shoulder(s, x, base, w, h, fill=BLUEBAR if on_ else GREYBAR, r=.42, name=f"{name} {t}")
        lab = say(v, fmt)
        p = pt
        while tw(lab, p, True) > w - 1 and p > 10.5 and h > in_h:
            p -= .5
        if tw(lab, p, True) > w - 1 and h > in_h:
            lab = lab.replace(" - ", "-")
            while tw(lab, p, True) > w - 1 and p > 10:
                p -= .5
        inside = h > in_h and tw(lab, p, True) <= w + 1
        ly = base - h + 8 if inside else base - h - 19
        if avg:                                                    # a value never sits on the average line
            line_ = base - avg["v"] * k
            if ly - 1 < line_ < ly + 19:
                ly = line_ + 3 if line_ < ly + 11 or line_ - 20 < base - h else line_ - 20
        txt(s, x - 20, ly, w + 40, 18, lab, p, WHITE if on_ and inside else INK, True, align="c", anchor="m", name=name + " value")
        cx = x + w / 2
        if flags:
            flag_disc(s, cx, base + 25 + (r - 19), r, t, MID if on_ else (tones or TONES_FLAG)[(i + 1) % len(TONES_FLAG)] if not on_ else MID)
        elif years:
            txt(s, cx - max(st, w + 20) / 2, base + 3, max(st, w + 20), 18, t, lab_pt, INK, True, align="c", anchor="m", name=name + " name")
        out.append((x, base - h, cx))
    seg(s, x0 - 8 if flags else x0, base, x1, base, "8E9298", .75, name="Axis")
    for a, b in arrows:
        (xa, ya, _), (xb, yb, _) = out[a], out[b]
        g = rate(mid(data[a][1]), mid(data[b][1]), year_of(data[b][0]) - year_of(data[a][0]))
        grow(s, (xa + w + 4, ya + 14), (xb - 5, min(yb + 18, base - 8)), f"{g:.0f}%")
    if avg:
        y = base - avg["v"] * k
        seg(s, x0 - 8, y, x1, y, MID, 1.0, dash="dash", name="Average line")
        bx = x1 - 40
        box(s, bx, y, 40, 27, fill=MID, name="Average plate")
        txt(s, bx, y, 40, 27, fmt.format(num(avg["v"])), 11.5, WHITE, True, align="c", anchor="m", name="Average value")
        ln = avg["text"].count("\n") + 1
        txt(s, x1 - 104, y - 5 - lh(10.5) * ln, 106, lh(10.5) * ln, avg["text"], 10.5, SLATE, align="r", name="Average name")
    return out


def share_row(s, x, x1, y, name, cxs, vals, h=32):
    """A thin table row between two rules, over the columns it belongs to."""
    seg(s, x, y, x1, y, "C9CCD1", .75, name="Row rule")
    seg(s, x, y + h, x1, y + h, "C9CCD1", .75, name="Row rule")
    txt(s, x, y, 46, h, name, 10, SLATE, True, align="l", anchor="m", name="Row name", gap=.88)
    for cx, v in zip(cxs, vals):
        txt(s, cx - 30, y, 60, h, v, 11.5, SLATE, True, align="c", anchor="m", name="Row value")


def cols_cell(s, q, x, y, w, y1):
    """A panel with columns. y: foot of the head, y1: end of the panel. Takes a unit line, a share row, a pale note, arrows and an average."""
    fl = q.get("flags")
    base = y1 - (46 if fl else 25)
    yy = y + 3
    if q.get("note") and q.get("note_at") == "head":
        hh = max(34, rlines(q["note"], 10.5, w - 16) * lh(10.5) + 10)
        note_box(s, x - 21, y + 7, w + 21, hh, q["note"], inset=21)
        yy = y + 7 + hh + 5
    unit_line(s, x, yy, q["unit"], w)
    yy += 20
    x0 = x
    if q.get("note") and q.get("note_at") == "top":
        hh = rlines(q["note"], 10.5, w - 16) * lh(10.5) + 10
        note_box(s, x - 4, yy, w + 4, hh, q["note"], inset=12)
        yy += hh + 4
    if q.get("share"):
        x0 = x + 38
        n = len(q["data"])
        bw = min(58, (w - 38) / n * .82)
        st = (w - 38 - bw) / (n - 1)
        share_row(s, x - 12, x + w, yy + 2, q["share_name"], [x0 + st * i + bw / 2 for i in range(n)], q["share"])
        yy += 38
    n = len(q["data"])
    inset = 24 if n == 2 else 0
    if q.get("note") and q.get("note_at", "right") == "right":
        nw = w * q.get("note_w", .54)
        hh = rlines(q["note"], 10.5, nw - 22) * lh(10.5) + 12
        note_box(s, x + w - nw, yy + 2, nw, hh, q["note"], inset=11)
    bars(s, x0, x + w - inset, base, yy + (2 if q.get("data")[0] else 0), q["data"], q.get("lit"), q.get("fmt", "{}"), flags=fl, arrows=q.get("arrows", ()), avg=q.get("avg"), right=q.get("right", 74 if q.get("avg") else 0), in_h=q.get("in_h", 30))


def stack_cell(s, q, x, y, w, y1):
    """Stacked columns for 2 to 4 years, the lit part at the foot. parts run from the foot up. grow: 'total' or the number of a part."""
    base = y1 - 25
    unit_line(s, x, y + 3, q["unit"], w)
    C = q["cols"]
    n = len(C)
    tones = q.get("tones") or ([STACK3[0], GREYBAR] if len(C[0][1]) == 2 else STACK3)
    bw = 58
    inset = q.get("inset", 0)
    st = (w - inset - bw) / (n - 1)
    top = y + 40
    k = (base - top) / max(sum(mid(v) for v in p) for _, p in C)
    ly = y + 32
    for i, (t, j) in enumerate(q.get("legend", [])):
        f = tones[j]
        disc(s, x + 11, ly + 10 + 24 * i, 9.5, fill=f, name="Legend mark")
        txt(s, x + 27, ly + 24 * i, 190, 20, t, 10.5, INK, anchor="m", name="Legend name")
    geo = []
    for i, (yr, parts) in enumerate(C):
        cx = x + st * i
        cum, ys = 0.0, []
        for v in parts:
            cum += mid(v)
            ys.append(base - max(cum * k, 5))
        # drawn from the top part down, so each part shows its own round shoulder
        for j in range(len(parts) - 1, -1, -1):
            shoulder(s, cx, base, bw, base - ys[j], fill=tones[j], r=.36, name=f"Stack part {j + 1}")
        for j, v in enumerate(parts):
            hi, lo = ys[j], base if j == 0 else ys[j - 1]
            lab = say(v)
            if j == len(parts) - 1 and len(parts) == 2 and not q.get("show_all"):
                continue
            p = 11
            while tw(lab, p, True) > bw - 1 and p > 10:
                p -= .5
            dark = j == 0 and tones[j] is STACK3[0]
            if lo - hi >= 17:
                txt(s, cx - 8, (hi + lo) / 2 - 9 if lo - hi < 44 else hi + 9, bw + 16, 18, lab, p, WHITE if dark else INK, True, align="c", anchor="m", name="Part value")
            else:
                txt(s, cx - 8, hi - 18, bw + 16, 17, lab, p, INK, True, align="c", anchor="m", name="Part value")
        tot = [sum(v[0] if isinstance(v, tuple) else v for v in parts), sum(v[1] if isinstance(v, tuple) else v for v in parts)]
        lab = q["totals"][i] if q.get("totals") else say(tuple(tot) if tot[0] != tot[1] else tot[0])
        txt(s, cx - 22, ys[-1] - 21, bw + 44, 18, lab, 12, INK, True, align="c", anchor="m", name="Total")
        txt(s, cx - 20, base + 3, bw + 40, 18, yr, 11.5, INK, True, align="c", anchor="m", name="Year")
        geo.append((cx, ys, [mid(v) for v in parts]))
    seg(s, x, base, x + w - inset, base, "8E9298", .75, name="Axis")
    for g in q.get("grow", ["total", 0]):
        for i in range(n - 1):
            (xa, ya, pa), (xb, yb, pb) = geo[i], geo[i + 1]
            yrs = year_of(C[i + 1][0]) - year_of(C[i][0])
            if g == "total":
                r_, a, b = rate(sum(pa), sum(pb), yrs), ya[-1] + 10, yb[-1] + 16
            else:
                r_, a, b = rate(pa[g], pb[g], yrs), min(ya[g] + 7, base - 6), min(yb[g] + 9 + q.get("drop", 0) * (g > 0), base - 8)
            grow(s, (xa + bw + 4, a), (xb - 5, b), f"{r_:.0f}%", side="down" if g not in ("total", 0) else "up")


def squares(s, x, y, w, items, pt=11.5, gap=6, color=INK, mark=INK, indent=18, lead=1.0):
    """Square bullets with **bold** words, one box each. Returns the foot."""
    for t in items:
        n = rlines(t, pt, w - indent)
        h = n * lh(pt) * lead
        box(s, x + 1, y + lh(pt) * lead / 2 - 2.5, 5, 5, fill=mark, name="Bullet mark")
        rich(s, x + indent, y, w - indent, h, t, pt, color, name="Bullet words", gap=lead)
        y += h + gap
    return y - gap


def sq_height(items, pt, w, gap, indent=18, lead=1.0):
    return sum(rlines(t, pt, w - indent) * lh(pt) * lead for t in items) + gap * (len(items) - 1)


def points_cell(s, q, x, y, w, y1):
    """Numbered groups of bullets. groups: (lit head, plain tail, bullets)."""
    G_ = q["groups"]
    pt = 11.5
    free = y1 - 14 - (y + 10)
    body = sum(lh(12.5) + sq_height(b, pt, w, 0) for _, _, b in G_)
    m = sum(len(b) for _, _, b in G_)
    g = max(1.5, min(9, (free - body) / (m + 1.2 * (len(G_) - 1) + .6)))
    yy = y + 10
    for i, (h, t, b) in enumerate(G_):
        rich(s, x, yy, w, lh(12.5), f"**{i + 1}. {h}** {t}", 12.5, INK, MID, name="Group head")
        yy = squares(s, x, yy + lh(12.5) + g * .3, w, b, pt, g) + g * 2.0


def bullets_cell(s, q, x, y, w, y1):
    """A few longer points with room between them."""
    pt = 12
    free = y1 - 30 - (y + 14)
    g = max(5, min(18, (free - sq_height(q["points"], pt, w, 0)) / max(1, len(q["points"]) - 1)))
    squares(s, x, y + 14, w, q["points"], pt, g)


def medal_rows(s, x, y, w, y1, items, r=32, pt=12, rules=False, lit=MID, tx=None, weight=1.0, hue="blue"):
    """Icons in fading rings with a line of **marked** words beside each, evenly spread from y to y1."""
    tx = tx or 2 * r + 12
    hs = [max(2 * r, rlines(q["text"], pt, w - tx) * lh(pt) + sum(rlines(b, pt, w - tx - 18) * lh(pt) for b in q.get("points", []))) for q in items]
    g = (y1 - y - sum(hs)) / len(items)
    yy = y + g / 2
    for i, (q, h) in enumerate(zip(items, hs)):
        n = rlines(q["text"], pt, w - tx) * lh(pt)
        extra = sum(rlines(b, pt, w - tx - 18) * lh(pt) for b in q.get("points", []))
        medal(s, x + r, yy + h / 2, r, q["icon"], ring=max(2.6, r * .11), color=HUE[hue][0] if hue != "blue" else "1D4E89", fade=((0, HUE[hue][2]), (100, HUE[hue][1])), weight=weight + .2, accent=HUE[hue][1])
        rich(s, x + tx, yy + (h - n - extra) / 2, w - tx, n, q["text"], pt, INK, lit, name="Point words")
        if extra:
            squares(s, x + tx, yy + (h - n - extra) / 2 + n, w - tx, q["points"], pt, 0, mark=MID)
        yy += h + g
        if rules and i < len(items) - 1:
            seg(s, x + tx, yy - g / 2, x + w, yy - g / 2, "C9CCD1", .75, name="Row rule")


def pin_rows(s, x, y, w, y1, items, pt=12, r=11):
    """Small numbered pins with a line of **marked** words."""
    hs = [max(2.6 * r, rlines(t, pt, w - 30) * lh(pt)) for t in items]
    g = (y1 - y - sum(hs)) / len(items)
    yy = y + g / 2
    for i, (t, h) in enumerate(zip(items, hs)):
        pin(s, x + r, yy, i + 1, r, fill=[(0, "6E94C4"), (100, "A9CCEF")], pt=11)
        n = rlines(t, pt, w - 30)
        rich(s, x + 30, yy if n > 1 else yy + 1, w - 30, n * lh(pt), t, pt, INK, name="Pin words")
        yy += h + g


def ring_lead(s, cx, cy, r, r0, parts, tones, xl, xr, mode="in", pt=11, start=-90, big=None, y0=None, y1=None, name_color=SLATE, name="Ring slice", air=3, edge=None):
    """A ring whose names stand outside on thin leaders that start at a dot in the slice.
    mode 'in': the share sits in the slice. 'out': share and name both sit outside. xl, xr: where the words end or start."""
    vals = [p[1] for p in parts]
    tot = float(sum(vals))
    mids = donut(s, cx, cy, r, r0, vals, tones, start=start, rim=None, name=name)
    rm = (r + r0) / 2
    L = {1: [], -1: []}
    for i, ((t, v), m) in enumerate(zip([p[:2] for p in parts], mids)):
        a = math.radians(m)
        side = 1 if math.cos(a) >= 0 else -1
        L[side].append([cy + rm * math.sin(a), i, t, v, a])
    y0, y1 = y0 if y0 is not None else cy - r, y1 if y1 is not None else cy + r
    for side, Q in L.items():
        Q.sort(key=lambda q: q[0])
        W = (xr if side > 0 else xl)
        hs = []
        for q in Q:
            ln = q[2].count("\n") + 1
            hs.append(lh(pt) * ln if mode == "in" else lh(big) + lh(pt) * (ln - (side < 0)) if big else lh(pt) * (ln + 1))
        # the leader meets the first line in 'out' mode and the middle in 'in' mode
        off = [h / 2 if mode == "in" else lh(big or pt) / 2 for h in hs]
        ys = [q[0] for q in Q]
        for _ in range(80):
            for k in range(len(ys)):
                ys[k] = min(max(ys[k], y0 + off[k]), y1 - (hs[k] - off[k]))
            for k in range(len(ys) - 1):
                d = (hs[k] - off[k]) + off[k + 1] + air - (ys[k + 1] - ys[k])
                if d > 0:
                    ys[k] -= d / 2
                    ys[k + 1] += d / 2
        for q, y, h, o in zip(Q, ys, hs, off):
            _, i, t, v, a = q
            sh_, tone = f"{100 * v / tot:.0f}%", tones[i % len(tones)]
            ink = on(tone if isinstance(tone, str) else tone[0][1])
            sx, sy = cx + rm * math.cos(a), cy + rm * math.sin(a)
            if mode == "in":
                hw = tw(sh_, pt, True) / 2
                bx = sx - side * 5
                txt(s, bx - 24, sy - 9, 48, 18, sh_, pt, ink, True, align="c", anchor="m", name="Share")
                dx = bx + side * (hw + 6)
            else:
                dx = sx
            dc = "4A5565"
            lx = W + (-side * 5)
            if edge and side < 0 and mode != "in":                       # all left labels start at one edge, the leader meets the words
                lx = edge + (tw(sh_, big, True) + tw("  " + t.split("\n")[0], pt + .5) if big else max([tw(sh_, pt, True)] + [tw(z, pt) for z in t.split("\n")])) + 7
            if abs(y - sy) > 3:
                pts = [(dx, sy), (dx, y), (lx, y)] if mode != "in" else [(dx, sy), (dx + side * 10, sy), (lx - side * 8, y), (lx, y)]
            else:
                pts, y = [(dx, sy), (lx, sy)], sy
            poly(s, [(px / G, py / G) for px, py in pts], close=False, line=dc, lw=.75, name="Leader")
            disc(s, dx, sy, 1.8, fill=dc, name="Leader dot")
            if mode == "in":
                txt(s, W if side > 0 else W - 130, y - h / 2, min(130, 1392 - W) if side > 0 else 130, h, t, pt, name_color, True, align="l" if side > 0 else "r", anchor="m", name="Slice name")
            else:
                w_ = 130
                left = side > 0 or edge
                X_ = W if side > 0 else edge or W - w_
                if big and side > 0:                                 # right of the ring: the large share on top, the whole name under it
                    txt(s, X_, y - o, w_, lh(big), sh_, big, MID, True, anchor="m", name="Share")
                    txt(s, X_, y - o + lh(big) - 1, w_, lh(pt + .5) * (t.count("\n") + 1), t, pt + .5, INK, name="Slice name")
                    continue
                if big:                                              # the large share, then the name, a second line under it
                    a_, *b_ = t.split("\n")
                    if b_:
                        txt(s, X_ + (tw(sh_ + "  ", big, True) if left else 0), y - o + lh(big) - 2, w_, lh(pt + .5) * len(b_), "\n".join(b_), pt + .5, INK, align="l" if left else "r", name="Slice name")
                    t = a_
                    tb = txt(s, X_, y - o, w_, lh(big), sh_ + "  " + t, pt + .5, INK, align="l" if left else "r", anchor="m", name="Slice name")
                    from pptx.dml.color import RGBColor
                    from pptx.util import Pt
                    r0_ = tb.text_frame.paragraphs[0].runs[0]
                    r0_.text = sh_ + "  "
                    r1_ = tb.text_frame.paragraphs[0].add_run()
                    r1_.text = t
                    r1_.font.size, r1_.font.name, r1_.font.color.rgb = Pt(pt + .5), r0_.font.name, RGBColor.from_string(INK)
                    r0_.font.size, r0_.font.bold, r0_.font.color.rgb = Pt(big), True, RGBColor.from_string(MID)
                    continue
                txt(s, X_, y - o, w_, lh(pt), sh_, pt, INK, True, align="l" if left else "r", anchor="m", name="Share")
                txt(s, X_, y - o + lh(pt), w_, h - lh(pt), t, pt, INK, align="l" if left else "r", name="Slice name")
    return mids


def donut_cell(s, q, x, y, w, y1):
    """A ring in a panel, with a pale note over it when there is one."""
    unit_line(s, x, y + 3, q["unit"], w)
    yy = y + 24
    if q.get("note"):
        hh = rlines(q["note"], 11, w * q.get("note_w", .84) - 20) * lh(11) + 10
        nw = w * q.get("note_w", .84)
        note_box(s, x + (w - nw) / 2, yy, nw, hh, q["note"], 11, "c", inset=10)
        yy += hh + 8
    r = min((y1 - 8 - yy) / 2, q.get("r", 92))
    cy = yy + (y1 - 8 - yy) / 2
    cx = x + w * q.get("cx", .5)
    ring_lead(s, cx, cy, r, r * q.get("hole", .62), q["parts"], q.get("tones") or part_tones([p[0] for p in q["parts"]], RINGS5), x + q.get("wl", 88), x + w - q.get("wr", 62), q.get("mode", "out"), 11, big=q.get("big"), y0=yy - 2, y1=y1 - 2, air=q.get("air", 3), edge=x + q["edge"] if q.get("edge") is not None else None)


def medals_cell(s, q, x, y, w, y1):
    end = y1 - 6
    if q.get("foot"):                                               # a pale funnel arrow and one to three result plates
        F = q["foot"]
        end = y1 - 98
        shape(s, [(x + 50, end + 4), (x + w - 30, end + 4), (x + w / 2 + 10, end + 23)], fill=[(0, "B9C0C9"), (100, "DFE2E6")], ang=90, name="Funnel arrow")
        pw = (w - 20 - 26 * (len(F) - 1)) / len(F)
        for i, (a, b) in enumerate(F):
            px = x + 10 + (pw + 26) * i
            box(s, px, y1 - 62, pw, 45, fill=NOTEBOX, name="Result plate")
            txt(s, px, y1 - 60, pw, 22, a, 13, MID, True, align="c", anchor="m", name="Result figure")
            txt(s, px, y1 - 40, pw, 20, b, 11, INK, align="c", anchor="m", name="Result words")
    medal_rows(s, x - 4, y + 4, w + 4, end, q["items"], q.get("r", 28), q.get("pt", 11.5), q.get("rules", False))


def pins_cell(s, q, x, y, w, y1):
    pin_rows(s, x - 6, y + 8, w + 6, y1 - 12, q["items"], 12)


def icons_cell(s, q, x, y, w, y1):
    """Icons in rings with two or three words each, two to a row."""
    I = q["items"]
    m = (len(I) + 1) // 2
    st, cw = (y1 - 12 - y - 8) / m, w / 2
    for i, t in enumerate(I):
        cx, cy = x + 22 + cw * (i % 2), y + 8 + st * (i // 2 + .5)
        medal(s, cx, cy, 23, t["icon"], ring=2.6, color="1D4E89", fade=((0, "9DBFE6"), (100, "2F6FB3")), weight=1.0)
        txt(s, cx + 32, cy - 24, cw - 62, 48, t["text"], 11.5, INK, anchor="m", name="Icon words")


KINDS = dict(cols=cols_cell, stack=stack_cell, points=points_cell, bullets=bullets_cell, donut=donut_cell, medals=medals_cell, pins=pins_cell, icons=icons_cell)


def cell(s, q, x, y, w, y1):
    """Draws one panel body. kind: cols, stack, points, bullets, donut, medals, pins or icons."""
    KINDS[q["kind"]](s, q, x, y, w, y1)


def numbers_cell(s, q, x, y, w, y1):
    """Numbered drivers down one column. An item has a head and text, and can carry a chart, a fact with an icon or a strip of
    before-and-after pairs."""
    I = q["items"]
    pt = 12

    def need(t):
        h = (lh(13) if t.get("head") else 2) + (rlines(t["text"], pt, w - 21) * lh(pt) if t.get("text") else 0)
        if t.get("chart"):
            h = 236
        if t.get("fact"):
            h += 66
        if t.get("strip"):
            h += 83 if len(t["strip"][0]) > 5 else 66
        return h
    hs = [need(t) for t in I]
    g = max(3, (y1 - 4 - y - 6 - sum(hs)) / max(1, len(I) - .6))
    yy = y + 6
    for i, (t, h) in enumerate(zip(I, hs)):
        txt(s, x, yy, 24, lh(13), f"{i + 1}.", 13, MID, True, name="Driver number")
        if t.get("head"):
            txt(s, x + 21, yy, w - 20, lh(13), t["head"], 13, MID, True, name="Driver head")
        z = yy + (lh(13) if t.get("head") else 1.5)
        if t.get("chart"):
            c = t["chart"]
            hh = rlines(c["note"], 10.5, 242 - 20) * lh(10.5) + 8
            note_box(s, x, z + 3, 242, hh, c["note"], 10.5, "c", inset=9)
            unit_line(s, x, z + 5 + hh, c["unit"], w)
            bars(s, x, x + w, yy + h - 26, z + 9, c["data"], c.get("lit"), c.get("fmt", "{}"), w=50)
        elif t.get("text"):
            n = rlines(t["text"], pt, w - 21) * lh(pt)
            rich(s, x + 21, z, w - 21, n, t["text"], pt, INK, name="Driver words")
            z += n
        if t.get("fact"):
            ico(s, t["fact"][0], x + 74, z + 35, 50, "2F6FB3", 1.2, accent="5E97D6")
            txt(s, x + 107, z + 24, w - 107, 22, t["fact"][1], 13, MID, True, anchor="m", name="Driver fact")
        if t.get("strip"):
            P = t["strip"]
            pw = (w - 21) / len(P)
            cap = len(P[0]) > 5
            box(s, x + 21, z + 8, w - 21, 69 if cap else 52, fill=NOTEBOX, name="Pair strip")
            for j, (a, a2, m, b, b2, *cp) in enumerate(P):
                px = x + 21 + pw * j
                vw = 64 if len(P) > 1 else 104
                for bx, t1, t2 in ((px + 8, a, a2), (px + pw - vw - 8, b, b2)):
                    txt(s, bx, z + 14, vw, 20, t1, 12, INK, True, align="c", anchor="m", name="Pair value")
                    txt(s, bx, z + 33, vw, 18, t2, 10.5, INK, align="c", anchor="m", name="Pair name")
                dart(s, [(px + vw + 12, z + 36), (px + pw - vw - 12, z + 36)], MID, 1.75, name="Pair arrow", kind="arrow")
                txt(s, px + vw - 4, z + 15, pw - 2 * vw + 8, 18, m, 10.5, INK, True, align="c", anchor="m", name="Pair change")
                if cp:
                    txt(s, px + 2, z + 54, pw - 4, 18, cp[0], 10.5, MID, True, align="c", anchor="m", name="Pair caption")
                if j:
                    seg(s, px, z + 14, px, z + (71 if cap else 54), WHITE, 1.25, name="Pair divider")
        yy += h + g


KINDS["numbers"] = numbers_cell


def columns_page(s, c, geo, y0=138, foot=727, split=417):
    """Framed columns of panels. geo: (x, width of the head, x of the body, width of the body). c['columns']: lists of cells."""
    for (x, w, bx, bw), col in zip(geo, c["columns"]):
        side_panel(s, x, y0, w, foot - y0, name="Panel edge")
        ys = [y0] + ([col[1].get("at", split)] if len(col) > 1 else [])
        for i, q in enumerate(col):
            dhead(s, x + 1, ys[i], w - 1, q["head"], inset=bx - x - 1)
            end = ys[i + 1] - 12 if i < len(col) - 1 else foot - 14
            cell(s, q, bx, ys[i] + 27, bw, end)


# ---- the bold page and the plain page, with their soft charts -------------------------------------------
SOFT = dict(blue="B7D4F1", teal="8FD0C7", amber="F7D28C", coral="F0B2A6", violet="BDB4E3", grey="D2D5D9", navy=NAVY, mid=MID, slate="8E9AA8")
HEADC = "33465F"                       # section heads
LEADF = [(0, MID), (100, NAVY)]        # the dark fade of a disc, from the top down
FADE = "A9CDEF"                        # the soft pointers


def _foot(s, c, no, y, italic=False):
    txt(s, 6, y - 1, 25, 18, str(no), 9, MID, align="r", anchor="m", name="Page number")
    seg(s, 37, y - 1, 37, y + 15, MID, 1.25, name="Page mark")
    if c.get("source"):
        tb = txt(s, 51, y - (8 if "\n" in c["source"] else 0), 1100, 30, c["source"], 8, GREY, name="Source line")
        if italic:
            ital(tb)


def boldpage(s, c, no=5):
    """The bold page: a heavy title, a light second line, a grey rule."""
    from avkit import LIGHT, title
    title(s, c["title"], 39 / G, 30 / G, 1322 / G, 44 / G, 26, "2A2F36", True, "Calibri")
    txt(s, 39, 84, 1322, 34, c["sub"], 17, "4A4F57", anchor="m", name="Subtitle", font=LIGHT)
    seg(s, 38, 126.5, 1362, 126.5, "8D9197", 1.0, name="Title rule")
    _foot(s, c, no, 753, True)


def plainpage(s, c, no=4):
    """The plain page: a light lit title over one dark rule. With a sub the title moves up and a second line takes its place."""
    from avkit import LIGHT, title
    up = 24 if c.get("page_sub") else 0
    title(s, c["title"], 39 / G, (59 - up) / G, 1322 / G, 44 / G, 26, MID, False, LIGHT)
    if up:
        txt(s, 39, 80, 1322, 30, c["page_sub"], 17, HEADC, anchor="m", name="Subtitle")
    seg(s, 38, 115, 1362, 115, INK, 1.4, name="Title rule")
    _foot(s, c, no, 758)


def sec(s, x, y, w, text, pt=14, align="l", bold=True, color=HEADC, h=None, anchor="t", name="Section head"):
    """A section head on the page, one or two lines."""
    n = lines_in(text, pt, w, bold)
    return txt(s, x, y, w, h or n * lh(pt) * .95 + 2, text, pt, color, bold, align=align, anchor=anchor, name=name, gap=.95)


def dashes(s, x0, y0, x1, y1, color="A4A9AF"):
    return seg(s, x0, y0, x1, y1, color, .9, dash="dash", name="Dashed rule")


def key(s, x, y, text, color, pt=11, bold=False, size=8, ink=INK):
    """One legend entry by the middle of its line. Returns its right end."""
    box(s, x, y - size / 2, size, size, fill=color, name="Legend mark")
    txt(s, x + size + 5, y - lh(pt) / 2, tw(text, pt, bold) + 8, lh(pt), text, pt, ink, bold, anchor="m", name="Legend name")
    return x + size + 5 + tw(text, pt, bold)


def key_w(text, pt=11, bold=False, size=8):
    return size + 5 + tw(text, pt, bold)


def keys(s, cx, y, items, pt=11, gap=40, size=8):
    """A row of legend entries, centred on cx. items: (name, colour)."""
    w = sum(key_w(t, pt, size=size) for t, _ in items) + gap * (len(items) - 1)
    x = cx - w / 2
    for t, c in items:
        x = key(s, x, y, t, c, pt, size=size) + gap


def hbars(s, ax, y0, y1, data, k, tones, h=17, pt=11.5, fmt="{}%", name_w=150, gap=9, axis="C9CCD1", name_x=12, bold=(), off=0):
    """Lying bars from one axis, evenly spread from y0 to y1. data: (name, value). Returns the middle of every row."""
    n = len(data)
    st = (y1 - y0) / n
    ys = []
    for i, (t, v) in enumerate(data):
        y = y0 + st * (i + .5)
        c = tones if isinstance(tones, str) else tones[i % len(tones)]
        box(s, ax, y - h / 2, max(2, v * k), h, fill=c, name=f"Bar {plain(t)}"[:40])
        txt(s, ax - name_x - name_w, y - st / 2, name_w, st, t, pt, INK, i in bold, align="r", anchor="m", name="Bar name", gap=.92)
        txt(s, ax + max(2, v * k) + gap, y - lh(pt) / 2, 80, lh(pt), fmt.format(num(v, 0 if v == int(v) else 1)), pt, INK, i in bold, anchor="m", name="Bar value")
        ys.append(y)
    if axis:
        seg(s, ax, y0 - off, ax, y1 + off, axis, .9, name="Axis")
    return ys


def vbars(s, xs, base, k, vals, w, tones, fmt="{}", pt=11.5, names=(), npt=11, nw=80, ny=9, bold=(), axis=None, name="Column"):
    """Plain columns by their middle. Returns the top of every column."""
    tops = []
    dg = 1 if any(v != int(v) for v in vals) else 0
    for i, (x, v) in enumerate(zip(xs, vals)):
        h = max(2, v * k)
        c = tones if isinstance(tones, (str, list)) and not (isinstance(tones, list) and isinstance(tones[0], (str, list))) else tones[i % len(tones)]
        box(s, x - w / 2, base - h, w, h, fill=c, name=f"{name} {i + 1}")
        txt(s, x - 45, base - h - lh(pt) - 2, 90, lh(pt), fmt.format(num(v, dg)), pt, INK, i in bold, align="c", anchor="m", name="Column value")
        tops.append(base - h)
    if axis:
        seg(s, axis[0], base, axis[1], base, "C9CCD1", .9, name="Axis")
    for i, (x, t) in enumerate(zip(xs, names)):
        txt(s, x - nw / 2, base + ny, nw, lh(npt) * .95 * lines_in(t, npt, nw, i in bold) + 1, t, npt, INK, i in bold, align="c", name="Column name", gap=.95)
    return tops


def leap(s, x0, y0, y, x1, text, pt=14, color="7C828A", tx=None):
    """An arrow that goes up from a small column and across to a large one, with a multiple over it."""
    dart(s, [(x0, y0), (x0, y), (x1, y)], color, 1.25, name="Leap arrow")
    txt(s, (tx or (x0 + x1) / 2) - 50, y - lh(pt) - 1, 100, lh(pt), text, pt, INK, True, align="c", anchor="m", name="Multiple")


def times(a, b, d=1):
    v = b / a
    return f"{v:.0f}x" if d == 0 else f"{v:.{d}f}x"


def slash(s, x, y, w, rise=30, gap=9, over=12):
    """A slanted white cut across columns, with a thin line on each side. x, y: the middle of its left end, w: its width."""
    a, b = (x - over, y + rise / 2), (x + w + over, y - rise / 2)
    shape(s, [(a[0], a[1] - gap / 2), (b[0], b[1] - gap / 2), (b[0], b[1] + gap / 2), (a[0], a[1] + gap / 2)], fill=WHITE, name="Axis cut")
    for d in (-gap / 2, gap / 2):
        seg(s, a[0], a[1] + d, b[0], b[1] + d, "A4A9AF", .8, name="Axis cut line")


def soft_tip(s, x, y0, y1, d, color=FADE, back="FFFFFF"):
    """A large soft pointer to the right (d > 0) or left (d < 0). x: its flat side."""
    return fade_tip(s, x, y0, y1, d, color, back)


def soft_down(s, x0, x1, y, d, color=FADE):
    return shape(s, [(x0, y), (x1, y), ((x0 + x1) / 2, y + d)], fill=[(0, WHITE), (100, color)], ang=90, name="Pointer")


def marks(s, x, y, w, items, pt=11, gap=8, lead=1.0, mark=MID, indent=20, color=INK):
    """Square bullets in the lit colour. Returns the foot."""
    return squares(s, x, y, w, items, pt, gap, color, mark, indent, lead)


def marks_mid(s, x, y0, y1, w, items, pt=11, gap=8, lead=1.0, mark=MID, indent=20):
    """The same, centred between y0 and y1."""
    h = sq_height(items, pt, w, gap, indent, lead)
    from avkit import WARN
    if h > y1 - y0 + 4:
        WARN.append(f"FIT points: {h:.0f} units do not fit {y1 - y0:.0f}: {items[0][:40]}")
    return marks(s, x, (y0 + y1) / 2 - h / 2, w, items, pt, gap, lead, mark, indent)


def frame_head(s, x, y, w, text, h=33, pt=14):
    """A flat dark strip with centred words."""
    box(s, x, y, w, h, fill=NAVY, name="Head strip")
    return txt(s, x + 6, y, w - 12, h, text, pt, WHITE, True, align="c", anchor="m", name="Head strip text")


def thick_frame(s, x, y, w, h, t=8, color="D9DBDE", name="Panel frame"):
    """A white panel in a thick flat frame."""
    box(s, x, y, w, h, fill=color, name=name)
    return box(s, x + t, y + t, w - 2 * t, h - 2 * t, fill=WHITE, name="Panel")


def firm_grid(s, x, y, w, h, names, cols, pw=None, ph=30, pt=10.5, rules=False, gap=8):
    """Name plates in an even grid. rules: thin lines between the cells."""
    n = -(-len(names) // cols)
    cw, ch = w / cols, h / n
    pw = pw or cw - 14
    ph = min(max(ph, min(42, ch * .55)), ch - gap)
    for i, t in enumerate(names):
        r = i // cols
        m = len(names) - r * cols if r == n - 1 else cols
        cx = x + cw * (i % cols + .5) if rules or m == cols else x + (w - cw * m) / 2 + cw * (i % cols + .5)
        plate(s, cx - pw / 2, y + ch * (r + .5) - ph / 2, pw, ph, t, pt, rim="C3CCD6")
    if rules:
        for r in range(1, n):
            for k in range(cols):
                seg(s, x + cw * k + 4, y + ch * r, x + cw * (k + 1) - 4, y + ch * r, "A4A9AF", .8, name="Cell rule")
        for k in range(1, cols):
            for r in range(n):
                seg(s, x + cw * k, y + ch * r + 5, x + cw * k, y + ch * (r + 1) - 5, "A4A9AF", .8, name="Cell rule")


def centre_rich(s, x, y0, y1, w, text, pt=11, lead=1.0, color=INK, lit=None, anchor="m", name="Words"):
    return rich(s, x, y0, w, y1 - y0, text, pt, color, lit, align="c", anchor=anchor, name=name, gap=lead)


def shares_ok(vals, what):
    from avkit import WARN
    if abs(sum(vals) - 100) > .5:
        WARN.append(f"DATA: {what} does not add up to 100")


def ring_part(s, cx, cy, r, r0, a0, a1, color, rim=None, lw=1.0, name="Ring part"):
    """A piece of a ring between two angles (0 is right, 90 is down)."""
    n = max(4, int(abs(a1 - a0) / 4))
    return shape(s, arc(cx, cy, r, a0, a1, n) + list(reversed(arc(cx, cy, r0, a0, a1, n))), fill=color, line=rim, lw=lw, name=name)


def soft_box(s, x, y, w, h, fill="F5F6F8", line=None, name="Panel"):
    return box(s, x, y, w, h, fill=fill, line=line, lw=.75, name=name)


def fit_line(P):
    """Least squares line through (x, y) points: slope and start."""
    n = float(len(P))
    sx, sy = sum(p[0] for p in P), sum(p[1] for p in P)
    k = (n * sum(p[0] * p[1] for p in P) - sx * sy) / (n * sum(p[0] ** 2 for p in P) - sx * sx)
    return k, (sy - k * sx) / n


def bracket(s, x0, x1, y, drop, text, pt=11.5, w=None, color="7C828A"):
    """A flat bracket over some columns, with words over it."""
    poly(s, [(x0 / G, (y + drop) / G), (x0 / G, y / G), (x1 / G, y / G), (x1 / G, (y + drop) / G)], close=False, line=color, lw=1.1, name="Bracket")
    w = w or x1 - x0
    k = lines_in(text, pt, w)
    txt(s, (x0 + x1) / 2 - w / 2, y - k * lh(pt) - 2, w, k * lh(pt), text, pt, INK, align="c", anchor="m", name="Bracket words")
