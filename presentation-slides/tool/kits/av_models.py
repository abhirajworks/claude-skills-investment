"""Helpers that the group D pages share, so they agree with each other. Everything in avkit comes with it.

Page positions are given in the grid of the 1400 wide picture (105 units to one inch): the functions below take those units.
Rich words: **bold**, [[lit colour, bold]], ^^raised^^, __italic__."""
import math
import os
import re
import sys

sys.path[:0] = [os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")]
from avkit import *  # noqa: E402,F401,F403
from avkit import (HUE, BLUE, AMBER, TEAL, CORAL, VIOLET, GREEN, BODY, FONT, GREY, INK, MID, NAVY, SKY, STEEL, WARN, WHITE, arc, etree, icon, line, mix, oval, page,  # noqa: E402
                   paint, pill, poly, qn, rect, shadow, tint, width)
from fx_kit import _clr  # noqa: E402
from icons import outlines  # noqa: E402
from logos import place  # noqa: E402
from pptx.dml.color import RGBColor  # noqa: E402
from pptx.enum.text import MSO_ANCHOR, PP_ALIGN  # noqa: E402
from pptx.util import Inches, Pt  # noqa: E402

U = 1 / 105
HUES = dict(HUE, grey=("3A4554", "74797F", "C3C8D0", "ECEEF1"), navy=("061A30", "0B2A4A", "93A6C0", "E3E8F0"))   # each: deep, main, soft, pale
LEAD = "BF4A36"                          # the warm second hue of the glow pages: section heads, braces, result numbers
DARK, CHAR = "2B323B", "595E65"                     # near black for heads, charcoal for grey marks


# ---- shapes in page units ------------------------------------------------------------------------------
def box(s, x0, y0, x1, y1, **kw):
    return rect(s, x0 * U, y0 * U, (x1 - x0) * U, (y1 - y0) * U, **kw)


def rbox(s, x0, y0, x1, y1, r=8, **kw):
    """A box with all four corners round. r in page units."""
    return pill(s, x0 * U, y0 * U, (x1 - x0) * U, (y1 - y0) * U, r=min(.5, r / min(x1 - x0, y1 - y0)), **kw)


def circ(s, cx, cy, r, **kw):
    return oval(s, (cx - r) * U, (cy - r) * U, 2 * r * U, 2 * r * U, **kw)


def pol(s, pts, **kw):
    return poly(s, [(x * U, y * U) for x, y in pts], **kw)


def ln(s, x0, y0, x1, y1, color="B4B7BB", w=.75, **kw):
    return line(s, x0 * U, y0 * U, x1 * U, y1 * U, color, w, **kw)


def dots(s, x0, y0, x1, y1, color, w=.75, space=3, name="Dotted rule"):
    """A fine dotted line with open spacing."""
    sh = ln(s, x0, y0, x1, y1, color, w, dash="sysDot", name=name)
    old = sh._element.spPr.find(qn("a:ln")).find(qn("a:prstDash"))
    new = old.makeelement(qn("a:custDash"), {})
    etree.SubElement(new, qn("a:ds"), d="100000", sp=str(int(space * 100000)))
    old.getparent().replace(old, new)
    return sh


def path(s, pts, color, w=1.0, name="Link", **kw):
    return pol(s, pts, close=False, line=color, lw=w, name=name, **kw)


def head_end(sh, kind="triangle", size="med", at="tail"):
    """An arrow head on a line."""
    etree.SubElement(sh._element.spPr.find(qn("a:ln")), qn("a:%sEnd" % at), type=kind, w=size, len=size)
    return sh


def corner(x0, y0, x1, y1, r, which):
    """Points of a box with only the named corners round (tl tr br bl)."""
    out = []
    for q, cx, cy, a in (("tl", x0 + r, y0 + r, 180), ("tr", x1 - r, y0 + r, 270), ("br", x1 - r, y1 - r, 0), ("bl", x0 + r, y1 - r, 90)):
        out += arc(cx, cy, r, a, a + 90, 10) if q in which.split() else [{"tl": (x0, y0), "tr": (x1, y0), "br": (x1, y1), "bl": (x0, y1)}[q]]
    return out


def ic(s, name, cx, cy, size, color=WHITE, weight=1.25):
    """An icon by its middle, page units."""
    return icon(s, name, (cx - size / 2) * U, (cy - size / 2) * U, size * U, color=color, weight=weight)


def ring_icon(s, name, cx, cy, r, color=NAVY, fill=None, lw=1.25, weight=1.1, scale=1.5, gap=0):
    """A line icon in a thin ring. gap: a white collar round the ring, in page units.
    name may be a pair: a main icon with a small second one at its top right shoulder."""
    if gap:
        circ(s, cx, cy, r + gap, fill=WHITE, name="Icon collar")
    circ(s, cx, cy, r, fill=fill, line=color, lw=lw, name="Icon ring")
    if not isinstance(name, str):
        ic(s, name[1], cx + r * .42, cy - r * .38, r * .60, color, weight * .9)
        return ic(s, name[0], cx - r * .17, cy + r * .18, r * 1.10, color, weight)
    return ic(s, name, cx, cy, r * scale, color, weight)


def fade_line(sh, stops, ang=0):
    """A line that changes colour along its run. stops: (position, hex, alpha)."""
    n = sh._element.spPr.find(qn("a:ln"))
    n.remove(n.find(qn("a:solidFill")))
    g = n.makeelement(qn("a:gradFill"), {"rotWithShape": "1"})
    gl = etree.SubElement(g, qn("a:gsLst"))
    for st in stops:
        _clr(etree.SubElement(gl, qn("a:gs"), pos=str(int(st[0] * 1000))), st[1], st[2] if len(st) > 2 else 100)
    etree.SubElement(g, qn("a:lin"), ang=str(int(ang * 60000)), scaled="0")
    n.insert(0, g)
    return sh


def runs_icon(s, runs, cx, cy, size, color, weight, name="Icon drawn"):
    """An icon from our own line runs, in the same 24 by 24 grid as the library icons."""
    g = s.shapes.add_group_shape()
    g.name = name
    k = size / 24
    for run in runs:
        pts = [((cx - size / 2 + a * k) * U, (cy - size / 2 + b * k) * U) for a, b in run]
        shut = len(pts) > 3 and pts[0] == pts[-1]
        poly(g, pts[:-1] if shut else pts, close=shut, line=color, lw=weight, name="Icon line")
    g.shapes._recalculate_extents()
    return g


def fade_icon(s, name, cx, cy, size, c0, c1, weight=4.0):
    """A big line icon whose colour runs from c0 (bottom left) to c1 (top right) across the whole mark.
    name: a library icon, or a list of line runs in the 24 by 24 grid."""
    own = not isinstance(name, str)
    g = runs_icon(s, name, cx, cy, size, c0, weight) if own else ic(s, name, cx, cy, size, c0, weight)
    k = size * U / 24
    for sh, run in zip(g.shapes, name if own else outlines(name)):
        xs, ys = [p[0] for p in run], [p[1] for p in run]
        q = lambda x, y: max(0, min(1, (x + 24 - y) / 48))  # noqa: E731
        a, b = q(min(xs), max(ys)), q(max(xs), min(ys))
        if (max(xs) - min(xs)) * k < .02 or (max(ys) - min(ys)) * k < .02:
            sh.line.color.rgb = RGBColor.from_string(mix(c0, c1, (a + b) / 2))
        else:
            fade_line(sh, [(0, mix(c0, c1, a)), (100, mix(c0, c1, b))], 315)
    return g


# ---- words ---------------------------------------------------------------------------------------------
TOK = re.compile(r"(\*\*.+?\*\*|\[\[.+?\]\]|\^\^.+?\^\^|__.+?__)")


def spans(t, bold=False, italic=False):
    for q in TOK.split(str(t)):
        if not q:
            continue
        if q.startswith("**"):
            yield q[2:-2], True, False, False, italic
        elif q.startswith("[["):
            yield q[2:-2], True, True, False, italic
        elif q.startswith("^^"):
            yield q[2:-2], bold, False, True, italic
        elif q.startswith("__"):
            yield q[2:-2], bold, False, False, True
        else:
            yield q, bold, False, False, italic


def plain(t):
    return "".join(q[0] for q in spans(t))


def lines(t, pt, w, bold=False):
    """Lines one paragraph takes, bold words measured as bold."""
    parts = []
    for tx, b, _, sup, _ in spans(t, bold):
        for wd in re.findall(r"\s+|\S+", tx):
            parts.append((wd, width(wd, pt * (.65 if sup else 1), b)))
    toks, k, cur = [], 1, 0.0
    for wd, z in parts:                             # join pieces of one word
        if toks and not wd.isspace() and not toks[-1][0].isspace():
            toks[-1] = (toks[-1][0] + wd, toks[-1][1] + z)
        else:
            toks.append((wd, z))
    for wd, z in toks:
        if cur + z > w * 1.017 and cur and not wd.isspace():   # width() is 2% generous, PowerPoint is not
            k, cur = k + 1, z
        else:
            cur += z
    return k


def high(text, pt, w, bold=False, gap=1.0, after=0, ind=0):
    """Height in inches of a block of rich words."""
    ps = str(text).split("\n")
    return sum(lines(p.lstrip("- "), pt, w - ind * (2 if p.startswith("- ") else 1), bold) for p in ps) * pt * 1.2 * gap / 72 + after * (len(ps) - 1) / 72


def rich(s, x0, y0, x1, y1, text, pt=BODY, color=INK, bold=False, align="l", anchor="t", gap=1.0, after=0, bullet=None, bcolor=MID,
         ind=.15, accent=MID, font=FONT, italic=False, name="Text", sub="\u2013", num=False, check=True):
    """Words in a box given by its corners in page units. A paragraph that starts with '- ' is one level down."""
    x, y, w, h = x0 * U, y0 * U, (x1 - x0) * U, (y1 - y0) * U
    if check and high(text, pt, w, bold, gap, after, ind if bullet or num else 0) > h + .04:
        WARN.append(f"FIT '{name}': too long for {w:.2f} x {h:.2f} in at {pt} pt: {plain(text)[:60]}")
    if check and not (bullet or num):
        big = max((width(q, pt, bold) for q in plain(text).split()), default=0)
        if big > w + .01:
            WARN.append(f"FIT '{name}': one word is wider than {w:.2f} in: {plain(text)[:60]}")
    tb = s.shapes.add_textbox(Inches(x), Inches(y), Inches(w), Inches(h))
    tf = tb.text_frame
    tf.word_wrap = True
    tf.margin_left = tf.margin_right = tf.margin_top = tf.margin_bottom = 0
    tf.vertical_anchor = {"t": MSO_ANCHOR.TOP, "m": MSO_ANCHOR.MIDDLE, "b": MSO_ANCHOR.BOTTOM}[anchor]
    n = 0
    for k, t in enumerate(str(text).split("\n")):
        p = tf.paragraphs[0] if k == 0 else tf.add_paragraph()
        p.alignment = {"l": PP_ALIGN.LEFT, "c": PP_ALIGN.CENTER, "r": PP_ALIGN.RIGHT}[align]
        p.line_spacing = gap
        if after:
            p.space_after = Pt(after)
        down = t.startswith("- ")
        t = t[2:] if down else t
        if bullet or num:
            pp = p._p.get_or_add_pPr()
            pp.set("marL", str(Inches(ind * (2 if down else 1))))
            pp.set("indent", str(-Inches(ind)))
            c = pp.makeelement(qn("a:buClr"), {})
            _clr(c, bcolor, None)
            pp.append(c)
            if num and not down:
                n += 1
                pp.append(pp.makeelement(qn("a:buFont"), {"typeface": font}))
                pp.append(pp.makeelement(qn("a:buAutoNum"), {"type": "arabicPeriod", "startAt": str(n)}))
            else:
                pp.append(pp.makeelement(qn("a:buChar"), {"char": sub if down else (bullet or "\u2022")}))
        for tx, b, ac, sup, it in spans(t, bold, italic):
            r = p.add_run()
            r.text = tx
            r.font.size, r.font.bold, r.font.name, r.font.italic = Pt(pt), b, font, it
            r.font.color.rgb = RGBColor.from_string(accent if ac else color)
            if sup:
                r._r.get_or_add_rPr().set("baseline", "30000")
    tb.name = name
    return tb


# ---- marks ---------------------------------------------------------------------------------------------
def pin(s, cx, cy, r, n, fill=MID, color=WHITE, pt=11, ring=2, bold=True, name="Pin"):
    """A number in a disc with a white collar."""
    circ(s, cx, cy, r + ring, fill=WHITE, name=name + " collar") if ring else None
    circ(s, cx, cy, r, fill=fill, name=name)
    return rich(s, cx - r - 4, cy - r, cx + r + 4, cy + r, str(n), pt, color, bold, "c", "m", name=name + " number")


def pie(s, cx, cy, r, share, lit=MID, ground="B4B7BB", ring=2, name="Share disc"):
    """A small pie: one lit slice from 12 o'clock on a grey disc with a white rim. share: 0 to 1."""
    if ring:
        circ(s, cx, cy, r + ring, fill=WHITE, name=name + " rim")
    circ(s, cx, cy, r, fill=ground, name=name)
    if share >= .999:
        circ(s, cx, cy, r, fill=lit, name=name + " slice")
    elif share > 0:
        pol(s, [(cx, cy)] + arc(cx, cy, r, -90, -90 + 360 * share, max(3, int(36 * share))), fill=lit, name=name + " slice")


def harvey(s, cx, cy, r, q, color=MID, lw=1.0, name="Score ball"):
    """A ball filled by quarters (0 to 4) from 12 o'clock."""
    circ(s, cx, cy, r, fill=color if q >= 4 else WHITE, line=color, lw=lw, name=name)
    if 0 < q < 4:
        pol(s, [(cx, cy)] + arc(cx, cy, r, -90, -90 + 90 * q, 6 * q), fill=color, name=name + " fill")


def donut(s, cx, cy, r, t, parts, gap=0, start=-90, name="Ring"):
    """A flat ring cut in slices. parts: [(share, colour)]. t: band width. gap: degrees left open between slices."""
    tot, a = sum(p[0] for p in parts), start
    for sh, col in parts:
        b = a + 360 * sh / tot
        n = max(4, int((b - a) / 4))
        pol(s, arc(cx, cy, r, a + gap / 2, b - gap / 2, n) + arc(cx, cy, r - t, b - gap / 2, a + gap / 2, n), fill=col, name=name + " slice")
        a = b


def block_arrow(s, cx, cy, length, high_, ang, color, name="Step arrow", neck=.5, head=.5, fade=90):
    """A solid arrow by its middle. ang: degrees clockwise from pointing right. A fade may be passed as colour."""
    L, H = length / 2, high_ / 2
    k = L - length * head
    pts = [(-L, -H * neck), (k, -H * neck), (k, -H), (L, 0), (k, H), (k, H * neck), (-L, H * neck)]
    c, z = math.cos(math.radians(ang)), math.sin(math.radians(ang))
    return pol(s, [(cx + x * c - y * z, cy + x * z + y * c) for x, y in pts], fill=color, ang=fade, name=name)


def chevron(s, cx, cy, w, h, ang, color, t=.5, name="Direction mark"):
    """A small open chevron as a solid shape. t: thickness as a share of its width."""
    a, b, k = w / 2, h / 2, w * t
    pts = [(-a, -b), (-a + k, -b), (a, 0), (-a + k, b), (-a, b), (a - k, 0)]
    c, z = math.cos(math.radians(ang)), math.sin(math.radians(ang))
    return pol(s, [(cx + x * c - y * z, cy + x * z + y * c) for x, y in pts], fill=color, name=name)


def edge_shade(s, top, foot, reach, color="0B1E33", alpha=45, side=-1, name="Edge shade"):
    """A soft shade along a slanted edge from top to foot (points), reaching sideways by `reach`. side -1: to the left."""
    (xa, ya), (xb, yb) = top, foot
    pts = [(xa, ya), (xb, yb), (xb + side * reach, yb), (xa + side * reach, ya)]
    d = math.hypot(xb - xa, yb - ya)
    nx, ny = (yb - ya) / d, -(xb - xa) / d                        # the normal of the edge, to the right
    ang = math.degrees(math.atan2(ny, nx))
    xs, ys = [p[0] for p in pts], [p[1] for p in pts]
    cs = [x * nx + y * ny for x in (min(xs), max(xs)) for y in (min(ys), max(ys))]
    lo, hi = min(cs), max(cs)
    e, f = (100 * (q - lo) / (hi - lo) for q in (xa * nx + ya * ny, (xa + side * reach) * nx + ya * ny))
    m = (e + f) / 2
    st = sorted([(f, color, 0), (m, color, alpha * .32), (e, color, alpha)])
    return pol(s, pts, fill=[(0,) + st[0][1:]] + st + [(100,) + st[-1][1:]], ang=ang % 360, name=name)


def mark_numbers(names, start=0):
    """One glyph number for each different name on a slide, in the order in which the names come, so a name never shows two marks."""
    return {q: start + i for i, q in enumerate(dict.fromkeys(names))}


def mark(s, cx, cy, name, k=0, h=26, pt=12, tone=None, stack=False, w=None, room=None, ground="FFFFFF", only=False):
    """A neutral name plate: a small plain glyph and a made-up name, set as one block round its middle. k picks glyph and tone.
    When the deck has a logo on file for that name, the logo is drawn instead, in a box of room=(width, height) page units.
    ground: the colour behind the plate. only=True draws the glyph without the name."""
    if name:
        rw, rh = room or (w or (h * 2.4 if only else (width(name, pt, True) * 105 + (0 if stack else h) + 8)), h * (1.6 if stack else 1.45))
        if place(s, name, (cx - rw / 2) * U, (cy - rh / 2) * U, rw * U, rh * U, "c", ground):
            return None
    if only:
        name = ""
    col = tone or [NAVY, MID, CHAR, STEEL][(k + k // 4) % 4]
    lite = tint(col, .45)
    tw = width(name, pt, True) * 105 + 3
    g = h
    if stack:
        gx, gy, tx, ty = cx, cy - h * .32, cx - tw / 2, cy + h * .30
    else:
        full = g + 5 + tw if name else g
        if w and full > w:
            WARN.append(f"FIT name plate: {name}")
        gx, gy, tx, ty = cx - full / 2 + g / 2, cy, cx - full / 2 + g + 5, cy - pt * .85
    r = g * .42
    n = "Name plate glyph"
    v = k % 8
    if v == 0:
        circ(s, gx, gy, r * .82, line=col, lw=r * .3, name=n)
        circ(s, gx, gy, r * .32, fill=lite, name=n)
    elif v == 1:
        for i, f in enumerate((.5, .78, 1.0)):
            box(s, gx - r + i * r * .72, gy + r - 2 * r * f, gx - r + i * r * .72 + r * .54, gy + r, fill=[lite, tint(col, .2), col][i], name=n)
    elif v == 2:
        pol(s, [(gx, gy - r * 1.1), (gx + r * 1.1, gy), (gx, gy + r * 1.1)], fill=col, name=n)
        pol(s, [(gx, gy - r * 1.1), (gx - r * 1.1, gy), (gx, gy + r * 1.1)], fill=lite, name=n)
    elif v == 3:
        circ(s, gx - r * .38, gy, r * .68, fill=col, name=n)
        circ(s, gx + r * .42, gy, r * .68, fill=lite, alpha=80, name=n)
    elif v == 4:
        pol(s, arc(gx, gy, r * 1.05, -90, 210, 5), fill=col, name=n)
        pol(s, arc(gx, gy, r * .5, -90, 210, 5), fill=WHITE, name=n)
    elif v == 5:
        pol(s, [(gx - r, gy + r)] + arc(gx - r, gy + r, 2 * r, -90, 0, 10), fill=lite, name=n)
        pol(s, [(gx - r, gy + r)] + arc(gx - r, gy + r, r * 1.15, -90, 0, 10), fill=col, name=n)
    elif v == 6:
        pol(s, [(gx - r * 1.1, gy + r * .8), (gx - r * .1, gy - r), (gx + r * .55, gy + r * .8)], fill=col, name=n)
        pol(s, [(gx - r * .05, gy + r * .8), (gx + r * .5, gy - r * .3), (gx + r * 1.15, gy + r * .8)], fill=lite, name=n)
    else:
        rbox(s, gx - r, gy - r, gx + r, gy + r, r * .5, fill=col, name=n)
        chevron(s, gx, gy, r * 1.0, r * 1.1, 0, WHITE, .5, name=n)
    if not name:
        return None
    if stack:
        return rich(s, tx - 4, ty, tx + tw + 4, ty + pt * 1.8, name, pt, col, True, "c", name="Name plate", check=False)
    return rich(s, tx, ty, tx + tw + 4, ty + pt * 1.7, name, pt, col, True, "l", "m", name="Name plate", check=False)


# ---- page furniture ------------------------------------------------------------------------------------
def _get(s, name):
    return next((x for x in s.shapes if x.name == name), None)


def tabpage(s, c, icon_name, no=24, tag=None, note=""):
    """The 'tab' page. tag: a small lit strip above the title. note: a second source line."""
    page(s, c, "tab", icon_name, no)
    if tag:
        w = width(tag, 12, True) * 105 + 24
        pol(s, corner(138, 18, 138 + w, 40, 9, "tr"), fill=MID, name="Tag strip")
        rich(s, 149, 18, 138 + w, 40, tag, 12, WHITE, True, anchor="m", name="Tag strip text")
        for sh in (s.shapes.title, _get(s, "Subtitle")):       # the tag needs a little air under it
            sh.top += Inches(7 * U)
    if note:
        rich(s, 92, 749, 1000, 762, note, 8, GREY, name="Note line")


def _many(s, runs, close=True, **kw):
    """Many outlines in one shape, in page units."""
    return multi(s, [[(x * U, y * U) for x, y in r] for r in runs], close=close, **kw)


def skyline(s):
    """A small made-up city at the foot of the page, right side: a bridge, twelve blocks and a sun. It stays behind the page content."""
    base, o = 777, 15
    m = box(s, 1010, 640, 1400, 778, fill=[(0, "EDF0F4"), (55, "F5F7F9"), (100, "FFFFFF", 0)], ang=0, name="City mist")
    gr = m._element.spPr.find(qn("a:gradFill"))                     # the mist is thickest in the corner and has no edge
    gr.remove(gr.find(qn("a:lin")))
    etree.SubElement(etree.SubElement(gr, qn("a:path"), path="rect"), qn("a:fillToRect"), l="100000", t="100000", r="0", b="0")
    circ(s, 1338 + o, 700, 12.5, fill=SKY, name="City sun")
    half = lambda y: math.sqrt(max(0, 12.5 ** 2 - (y + .5 - 700) ** 2))  # noqa: E731
    _many(s, [[(1338 + o - half(y), y), (1338 + o + half(y), y), (1338 + o + half(y), y + 1.1), (1338 + o - half(y), y + 1.1)] for y in (692, 697, 702, 707)], fill=WHITE, name="City sun lines")
    deck = [(1078 + i * 9, base - 3 - 17 * math.sin(math.pi * i / 14)) for i in range(15)]
    _many(s, [deck, [(1078, base - 3), (1204, base - 3)]] + [[p, (p[0], base - 3)] for p in deck[1:-1]], close=False, line=SILVER, lw=.6, name="City bridge")
    for x, w, h, c, up in ((1232, 13, 14, "9AA0A8", 0), (1247, 10, 22, NAVY, 1), (1259, 13, 33, STEEL, 1), (1274, 12, 26, SILVER, 0), (1288, 9, 48, "74797F", 1), (1299, 13, 60, NAVY, 0),
                           (1314, 7, 20, SILVER, 0), (1322, 15, 78, STEEL, 1), (1339, 11, 44, "9AA0A8", 0), (1352, 12, 34, SILVER, 1)):
        x += o
        box(s, x, base - h, x + w, base, fill="E9EBEE", name="City block")
        if up:
            q = [[(x + i, base - h), (x + i + 2, base - h), (x + i + 2, base), (x + i, base)] for i in range(0, int(w / 4) * 4, 4)]
        else:
            q = [[(x, base - h + i), (x + w, base - h + i), (x + w, base - h + i + 2), (x, base - h + i + 2)] for i in range(0, int(h / 4) * 4, 4)]
        _many(s, q, fill=c, name="City block lines")


def linepage(s, c, no=20):
    """The 'line' page: a small city stands on the foot rule, and the rule lifts round the page number."""
    page(s, c, "line", no=no)
    src, num = _get(s, "Source line"), _get(s, "Page number")
    src.top, src.left = Inches(757 * U), Inches(45 * U)
    skyline(s)
    r = [(0, 777), (1322, 777)] + [(1322 + 46 * t / 14, 777 - 33 * (3 * (t / 14) ** 2 - 2 * (t / 14) ** 3)) for t in range(1, 15)] + [(1400, 744)]
    pol(s, r + [(1400, 787.5), (0, 787.5)], fill=WHITE, name="Foot ground")
    path(s, r, "8D9197", 1.25, name="Foot rule")
    num.left, num.top, num.width = Inches(1356 * U), Inches(757 * U), Inches(42 * U)
    num.text_frame.paragraphs[0].alignment = PP_ALIGN.CENTER
    num.text_frame.paragraphs[0].runs[0].font.size = Pt(10.5)
    for q in (src, num):                                            # the words stay in front of the foot
        q._element.getparent().append(q._element)


def glowpage(s, c, no=15):
    """The 'glow' page: soft corner light, dot field, foot rule."""
    page(s, c, "glow", no=no)


def swoop(s, y0, y1, text, icon_name, pt=14, x0=45, x1=1327, fill=(DARK, "2B3A4E"), name="Closing bar"):
    """The dark closing bar whose right end sweeps down, with an icon in a ring and a thin divider."""
    h = y1 - y0
    pts = [(x0, y0), (x1, y0)]
    e = [(x1 - 28, y0 + 3), (x1 - 60, y0 + h * .80), (x1 - 98, y1)]
    a, b = (x1, y0), (x1 - 98, y1)
    run = []
    for i in range(1, 17):
        t = i / 16
        p0, p1, p2, p3 = a, (x1 - 40, y0), (x1 - 52, y1), b
        run.append(tuple((1 - t) ** 3 * p0[q] + 3 * (1 - t) ** 2 * t * p1[q] + 3 * (1 - t) * t * t * p2[q] + t ** 3 * p3[q] for q in (0, 1)))
    del e
    pol(s, pts + run + [(x0, y1)], fill=[(0, NAVY), (100, "163B63")], ang=0, name=name)
    m = (y0 + y1) / 2
    ring_icon(s, icon_name, x0 + 52, m, 26, SKY, lw=1.25, weight=1.1)
    ln(s, x0 + 102, y0 + 12, x0 + 102, y1 - 12, MID, 1, name=name + " divider")
    rich(s, x0 + 123, y0 + 4, x1 - 120, y1 - 4, text, pt, WHITE, anchor="m", name=name + " text")


# ---- marks beside lines of words, maps ------------------------------------------------------------------
def cross(s, cx, cy, z, color, name="Cross mark"):
    """A solid cross."""
    a, t = z / 2, z * .17
    q = [(-t, -a), (t, -a), (t, -t), (a, -t), (a, t), (t, t), (t, a), (-t, a), (-t, t), (-a, t), (-a, -t), (-t, -t)]
    k = math.sqrt(.5)
    return pol(s, [(cx + (x - y) * k, cy + (x + y) * k) for x, y in q], fill=color, name=name)


def marked(s, x, y, w, items, pt, kind, color, step=7, gap=.95, off=20, ink=INK, name="Point"):
    """Words with a drawn mark at the first line of each item. kind: 'go' chevron, 'no' cross, 'tri' triangle, 'sq' square. Returns the foot."""
    lh = pt * 1.2 * gap * 105 / 72
    for t in items:
        n = sum(lines(q, pt, (w - off) * U) for q in t.split("\n"))
        m = y + lh * .54
        if kind == "go":
            chevron(s, x + 6.5, m, 12, 11.5, 0, color, .55, name="Good mark")
        elif kind == "no":
            cross(s, x + 6.5, m, 13, color, name="Weak mark")
        elif kind == "tri":
            pol(s, [(x, m - 6.5), (x + 12, m), (x, m + 6.5)], fill=color, name="Point mark")
        else:
            box(s, x + 3, m - 2.6, x + 8.2, m + 2.6, fill=color, name="Point mark")
        rich(s, x + off, y, x + w, y + lh * n + 3, t, pt, ink, gap=gap, name=name)
        y += lh * n + step
    return y - step


AFRICA = ["Algeria", "Angola", "Benin", "Botswana", "Burkina Faso", "Burundi", "Cameroon", "Central African Rep.", "Chad", "Congo", "Dem. Rep. Congo",
          "Djibouti", "Egypt", "Eq. Guinea", "Eritrea", "Ethiopia", "Gabon", "Gambia", "Ghana", "Guinea", "Guinea-Bissau", "Kenya", "Lesotho", "Liberia",
          "Libya", "Madagascar", "Malawi", "Mali", "Mauritania", "Morocco", "Mozambique", "Namibia", "Niger", "Nigeria", "Rwanda", "S. Sudan", "Senegal",
          "Sierra Leone", "Somalia", "Somaliland", "South Africa", "Sudan", "Tanzania", "Togo", "Tunisia", "Uganda", "W. Sahara", "Zambia", "Zimbabwe",
          "eSwatini", "C\u00f4te d'Ivoire"]
SOUTH_AMERICA = ["Argentina", "Bolivia", "Brazil", "Chile", "Colombia", "Ecuador", "Guyana", "Paraguay", "Peru", "Suriname", "Uruguay", "Venezuela"]


def country_map(s, names, x0, y0, x1, y1, lit=(), fill="E3EDF8", glow="8DB4E8", edge="FFFFFF", bounds=None):
    """Named countries as native shapes, fitted in the box, borders softened. Returns a function: longitude, latitude to page units."""
    import maps
    geos, arcs = maps._load()

    def smooth(p):
        for _ in range(2):
            q = [p[0]]
            for a, b in zip(p[:-1], p[1:]):
                q += [(a[0] * .75 + b[0] * .25, a[1] * .75 + b[1] * .25), (a[0] * .25 + b[0] * .75, a[1] * .25 + b[1] * .75)]
            p = q + [p[-1]]
        return p
    raw, arcs = arcs, [smooth(a) for a in arcs]
    shapes = []
    for g in geos:
        n = g["properties"]["name"]
        if n not in names:
            continue
        ps = [g["arcs"]] if g["type"] == "Polygon" else g["arcs"]
        for p in ps:
            r = maps._ring(p[0], arcs)
            if bounds and not all(bounds[0] <= a <= bounds[2] and bounds[1] <= b <= bounds[3] for a, b in r):
                continue
            shapes.append((n, r))
    del raw
    xs, ys = [a for _, r in shapes for a, _ in r], [b for _, r in shapes for _, b in r]
    w, e, so, no = min(xs), max(xs), min(ys), max(ys)
    c = math.cos(math.radians((so + no) / 2 * .6))
    k = min((x1 - x0) / ((e - w) * c), (y1 - y0) / (no - so))
    ox, oy = (x0 + x1) / 2 - (w + e) / 2 * c * k, (y0 + y1) / 2 + (so + no) / 2 * k
    at = lambda lon, lat: (ox + lon * c * k, oy - lat * k)  # noqa: E731
    grp = s.shapes.add_group_shape()
    grp.name = "Map"
    for n, r in sorted(shapes, key=lambda q: q[0] in lit):
        poly(grp, [(a * U, b * U) for a, b in (at(*q) for q in r)], fill=glow if n in lit else fill, line=edge, lw=.6, name=f"Map {n}")
    grp.shapes._recalculate_extents()
    return at


# ---- table parts ---------------------------------------------------------------------------------------
def headbar(s, x0, y0, x1, y1, text, pt=13, fill=NAVY, color=WHITE, r=9, name="Column head"):
    """A head with its two top corners round and the words in the middle."""
    sh = pol(s, corner(x0, y0, x1, y1, r, "tl tr"), fill=fill, name=name)
    rich(s, x0 + 5, y0, x1 - 5, y1, text, pt, color, True, "c", "m", gap=.92, name=name + " text")
    return sh


def chip(s, x0, y0, x1, y1, text, pt=11, color=INK, edge=MID, fill=None, bold=False, lw=.9, name="Chip"):
    """A dashed box with centred words."""
    box(s, x0, y0, x1, y1, fill=fill, line=edge, lw=lw, dash="dash", name=name)
    return rich(s, x0 + 3, y0, x1 - 3, y1, text, pt, color, bold, "c", "m", gap=.92, name=name + " text")


def trail(s, cx, cy, way=1, h=11, step=10, tones=(45, 72, 100), color=WHITE, name="Direction trail"):
    """Three small chevrons in a row that grow stronger the way they point."""
    for i, a in enumerate(tones):
        sh = chevron(s, cx + way * (i - 1) * step, cy, h * .86, h, 0 if way > 0 else 180, color, .5, name=name)
        paint(sh, fill=color, alpha=a)


def meter(s, cx, cy, k, n=5, w=20, h=17, lit=MID, rest="C6CDD8", gap=1.2, name="Level block"):
    """A row of small blocks, the first k lit."""
    x = cx - n * w / 2
    for i in range(n):
        box(s, x + i * w + gap / 2, cy - h / 2, x + (i + 1) * w - gap / 2, cy + h / 2, fill=lit if i < k else rest, name=name)


def sidelabels(s, x0, x1, cuts, words_, pt=13, fill="DBDDE0", rule=9, color="2B3A4F", name="Row label"):
    """A grey label column. cuts: the heights that bound the rows. White rules part the labels."""
    box(s, x0, cuts[0], x1, cuts[-1], fill=fill, name=name + " column")
    for y in cuts[1:-1]:
        ln(s, x0 + rule, y, x1 - rule, y, WHITE, 1.5, name=name + " rule")
    for a, b, t in zip(cuts[:-1], cuts[1:], words_):
        rich(s, x0 + 4, a + 2, x1 - 4, b - 2, t, pt, color, True, "c", "m", gap=.95, name=name)


# ---- glow page parts -----------------------------------------------------------------------------------
ALONG = [(0, "123F7D"), (50, "2F6FB3"), (100, "6CA6E6")]              # a head that fades along its run
DOWN = [(0, "7FB2EC"), (48, "4A86CB"), (100, "164482")]                # a head that fades from top to foot
EDGE = "8FAED2"


def pointer(s, x, y0, y1, reach, way="right", color="12386E", name="Pointer"):
    """A soft triangle that starts from nothing and gathers colour toward its tip. For way='down', x is y0 and y0, y1 are x0, x1."""
    m = (y0 + y1) / 2
    if way == "right":
        pts, ang = [(x, y0), (x + reach, m), (x, y1)], 0
    else:
        pts, ang = [(y0, x), (m, x + reach), (y1, x)], 90
    return pol(s, pts, fill=[(0, "DCE8F8", 0), (35, "9DBDE8", 45), (100, color, 100)], ang=ang, name=name)


def section(s, x0, x1, y, text, pt=14.5, color=LEAD, rule="4A5565", name="Section head"):
    """A lit head with a fine rule under it. y: the rule."""
    rich(s, x0 + 1, y - 27, x1, y - 3, text, pt, color, True, anchor="m", name=name)
    ln(s, x0, y, x1, y, rule, 1.0, name=name + " rule")


def flag(s, cx, cy, k=0, w=34, h=18, name="Place flag"):
    """A small neutral flag of three bands. k picks the look. Swap it for the real one in a live deck."""
    a, b, c = [(MID, "FFFFFF", NAVY), (NAVY, "8FB4E4", "FFFFFF"), ("8FB4E4", "FFFFFF", MID), (NAVY, "FFFFFF", "9AA3AE")][k % 4]
    x, y = cx - w / 2, cy - h / 2
    for i, f in enumerate((a, b, c)):
        if k % 2:
            box(s, x + i * w / 3, y, x + (i + 1) * w / 3, y + h, fill=f, name=name)
        else:
            box(s, x, y + i * h / 3, x + w, y + (i + 1) * h / 3, fill=f, name=name)
    if k % 4 == 0:
        circ(s, cx, cy, h * .13, fill=NAVY, name=name)
    box(s, x, y, x + w, y + h, line="B9C2CE", lw=.5, name=name + " edge")


GLINT = [(0, "6E9FEC"), (13, "D9E9FE"), (24, "7FAEF1"), (38, "5C92E8"), (50, "D3E5FE"), (62, "86B3F3"), (76, "5C92E8"), (88, "E6F1FF"), (100, "7CAAF0")]


def glass_base(s, cx, y, w1, w2, h1, h2, name="Glass base"):
    """A stepped glass foot. y: its top. w1, h1: the step. w2, h2: the slab."""
    a, b, c, d = cx - w1 / 2, cx + w1 / 2, cx - w2 / 2, cx + w2 / 2
    wave = [(0, "A9C6F6"), (10, "DCE9FE"), (30, "B4CDF8"), (50, "E6F1FF"), (70, "B4CDF8"), (90, "DCE9FE"), (100, "A9C6F6")]
    t = h1 * .34
    pol(s, [(a + 7, y), (b - 7, y), (b, y + t), (a, y + t)], fill=[(0, "BBD3F9"), (50, "F0F7FF"), (100, "BBD3F9")], ang=0, name=name + " step top")
    box(s, a, y + t, b, y + h1 + h2 * .16, fill=wave, ang=0, line="8FB6F1", lw=.75, name=name + " step")
    ln(s, a, y + t, b, y + t, "FFFFFF", 1.25, name=name + " light")
    for x in (a + 7, b - 7):
        ln(s, x, y + t + 1, x, y + h1 + h2 * .14, "FFFFFF", .75, alpha=75, name=name + " light")
    u = h2 * .30
    z = y + h1
    pol(s, [(a - 5, z), (b + 5, z), (d, z + u), (c, z + u)], fill=[(0, "9DBFF5", 85), (50, "E9F3FF", 70), (100, "9DBFF5", 85)], ang=0, name=name + " slab top")
    ln(s, a, z + h2 * .16, b, z + h2 * .16, "7EABF0", .75, name=name + " step foot")
    box(s, c, z + u, d, z + h2, fill=wave, ang=0, line="8FB6F1", lw=.75, name=name + " slab")
    box(s, c, z + h2 - 3.5, d, z + h2, fill="7EABF0", alpha=55, name=name + " slab foot")
    ln(s, c, z + u, d, z + u, "FFFFFF", 1.5, name=name + " light")
    for x in (c + 7, d - 7):
        ln(s, x, z + u + 1, x, z + h2 - 1, "FFFFFF", 1, alpha=80, name=name + " light")


def gloss(s, cx, cy, r, a0=195, a1=300, t=.16, alpha=70, name="Glass light"):
    """A thin white crescent of light inside a round shape."""
    n, out, inn = 22, [], []
    for i in range(n + 1):
        a = math.radians(a0 + (a1 - a0) * i / n)
        k = math.sin(math.pi * i / n) * t * r
        out.append((cx + r * math.cos(a), cy + r * math.sin(a)))
        inn.append((cx + (r - k) * math.cos(a), cy + (r - k) * math.sin(a)))
    return pol(s, out + inn[::-1], fill="FFFFFF", alpha=alpha, name=name)


def glass_disc(s, cx, cy, r, w1=None, w2=None):
    """A round glass trophy on a stepped foot: a bright rim with glints, a cool body and a light that gathers at the foot."""
    glass_base(s, cx, cy + r * .81, w1 or r * 1.52, w2 or r * 2.24, r * .30, r * .44)
    shadow(circ(s, cx, cy, r, fill=GLINT, ang=38, line="9CC0F6", lw=.75, name="Glass disc rim"), 5, 2, 90, 20, "2F5C97")
    circ(s, cx, cy, r * .915, fill=[(0, "C3D5F8"), (24, "ACC3F1"), (44, "D9E6FD"), (54, "E9F2FF"), (68, "BBD0F6"), (84, "A9C1F0"), (100, "C6D9FA")], ang=22, line="FFFFFF", lw=1.25, name="Glass disc")
    for k, (a0, a1) in ((.80, (150, 215)), (.80, (-35, 30)), (.72, (165, 235)), (.72, (-60, 5)), (.63, (120, 170)), (.63, (10, 60))):
        path(s, arc(cx, cy, r * k, a0, a1, 14), "FFFFFF", .75, line_alpha=55, name="Glass disc trace")
    oval(s, (cx - r * .62) * U, (cy + r * .36) * U, r * 1.24 * U, r * .54 * U, fill=[(0, "E9FCFF", 95), (55, "CDEBFF", 45), (100, "BFDDFC", 0)], radial=True, name="Glass disc glow")
    gloss(s, cx, cy, r * .90, 200, 292, .055, 80)


def glass_donut(s, cx, cy, r, hole, parts, label, pt=12, start=82):
    """A glass ring on a foot. parts: [(share, lit)], clockwise from start. label: the words in the hole."""
    glass_base(s, cx, cy + r * .82, r * 1.45, r * 2.02, r * .26, r * .36)
    shadow(circ(s, cx, cy, r, fill=GLINT, ang=38, name="Glass ring rim"), 4, 1.5, 90, 20, "2F5C97")
    tot, a = sum(p[0] for p in parts), start
    circ(s, cx, cy, r - 2.5, fill="F1F7FF", name="Glass ring gap")
    for sh, lit in parts:
        b = a + 360 * sh / tot
        n = max(5, int((b - a) / 4))
        f = [(0, "2A5FC4"), (45, "4E88E4"), (100, "A9C8F7")] if lit else [(0, "C4CEDD"), (35, "DFE5EE"), (60, "C9D2E0"), (100, "E4EAF3")]
        pol(s, arc(cx, cy, r - 3, a + 1, b - 1, n) + arc(cx, cy, hole + 4, b - 2.2, a + 2.2, n), fill=f, ang=68, name="Glass ring slice")
        a = b
    gloss(s, cx, cy, r - 4, 200, 330, .055, 70)
    circ(s, cx, cy, hole + 3.5, fill=GLINT, ang=38, name="Glass ring inner rim")
    circ(s, cx, cy, hole, fill="FFFFFF", name="Glass ring hole")
    rich(s, cx - hole - 6, cy - 12, cx + hole + 6, cy + 12, label, pt, "1C2A44", True, "c", "m", name="Glass ring label")


def brace(s, x0, x1, y, h, color=MID, w=1.0, dash="dash", name="Brace"):
    """A flat brace under a run of boxes, with its tip pointing down in the middle."""
    m, r = (x0 + x1) / 2, 7
    p = [(x0, y)] + [(x0 + r - r * math.cos(math.radians(a)), y + h * .55 - r + r * math.sin(math.radians(a))) for a in range(0, 91, 15)]
    p += [(m - 9, y + h * .55), (m, y + h), (m + 9, y + h * .55)]
    p += [(x1 - r + r * math.cos(math.radians(a)), y + h * .55 - r + r * math.sin(math.radians(a))) for a in range(90, -1, -15)] + [(x1, y)]
    return path(s, p, color, w, name=name, dash=dash)


def growth(s, x0, y0, x1, y1, text, pt=12.5, w=None, color="3A424C", name="Growth"):
    """A thin arrow from one bar to the next with its rate in a tilted oval on the line."""
    head_end(ln(s, x0, y0, x1, y1, color, 1.0, name=name + " arrow"), "triangle", "med")
    mx, my, a = (x0 + x1) / 2, (y0 + y1) / 2, math.degrees(math.atan2(y1 - y0, x1 - x0))
    w = w or width(text, pt) * 105 + 30
    sh = oval(s, (mx - w / 2) * U, (my - 14) * U, w * U, 28 * U, fill="E4EDFA", line="2B3748", lw=1.5, name=name + " oval")
    sh.rotation = a
    tb = rich(s, mx - w / 2, my - 12, mx + w / 2, my + 12, text, pt, "1F5CA8", align="c", anchor="m", italic=True, name=name + " rate")
    tb.rotation = a


FLAGS = [((TEAL, "FFFFFF", NAVY), 90), ((BLUE, "FFFFFF", AMBER), 0), ((VIOLET, "FFFFFF", VIOLET), 90), ((NAVY, "8FB4E4", "FFFFFF"), 0), ((AMBER, "FFFFFF", NAVY), 90), ((STEEL, AMBER), 0), ((CORAL, "FBE8E4", VIOLET), 90)]


def rflag(s, cx, cy, r, k=0, name="Round flag"):
    """A round made-up flag of flat bands. One place keeps one flag. Swap it for the real one in a live deck."""
    bands, ang = FLAGS[k % len(FLAGS)]
    n, st = len(bands), []
    for i, f in enumerate(bands):
        st += [(100 * i / n + (.01 if i else 0), f), (100 * (i + 1) / n, f)]
    return shadow(circ(s, cx, cy, r, fill=st, ang=ang, line="C3CBD6", lw=.5, name=name), 2, 1, 90, 25)


def pair_icon(s, name, cx, cy, size, color=NAVY, accent=MID, weight=1.4, ground="FFFFFF"):
    """A line icon with a small second one tucked against its top right shoulder, centred as one shape. name: one icon or a pair.
    ground: the colour behind the icon, it leaves a small gap between the two. None draws no gap."""
    if isinstance(name, str):
        return ic(s, name, cx, cy, size, color, weight)
    ic(s, name[0], cx - size * .14, cy + size * .09, size * .92, color, weight)
    if ground:
        circ(s, cx + size * .36, cy - size * .29, size * .285, fill=ground, name="Icon gap")
    return ic(s, name[1], cx + size * .36, cy - size * .29, size * .46, accent, weight * .95)


def drop_pin(s, cx, cy, r, n, fill, color, pt=19, name="Pin"):
    """A map pin with a number in a white disc. cy: the middle of its round part."""
    a = math.degrees(math.acos(r / (r * 1.68)))
    pol(s, arc(cx, cy, r, 90 + a, 450 - a, 40) + [(cx, cy + r * 1.68)], fill=fill, ang=60, name=name)
    circ(s, cx, cy, r * .66, fill=WHITE, name=name + " disc")
    rich(s, cx - r, cy - r, cx + r, cy + r, str(n), pt, color, True, "c", "m", name=name + " number")


def bankpage(s, c, no, letter=None, tabs=None, active=0, hue="blue"):
    """The bold page: heavy title, light subtitle, grey rule, small foot. letter: a lit disc before the title.
    tabs: two section names at the top right, the active one lit in the hue."""
    from avkit import title
    two = width(c["title"], 25, True) * 105 > (1262 if letter else 1318)
    x = 93 if letter else 39
    f = HUES[hue][1] if hue != "teal" else "12857A"
    if two:
        title(s, c["title"], x * U, 6 * U, (1362 - x) * U, 72 * U, 22, DARK, True, FONT)
    else:
        title(s, c["title"], x * U, 24 * U, (1366 - x) * U, 50 * U, 25, DARK, True, FONT)
    if letter:
        circ(s, 62, 49.5, 23, fill=f, name="Section letter disc")
        rich(s, 39, 27, 85, 72, letter, 18, WHITE, True, "c", "m", name="Section letter")
    rich(s, 39, 84, 1362, 118, c["sub"], 17, DARK, anchor="m", font="Calibri Light", name="Subtitle")
    ln(s, 38, 126.5, 1362, 126.5, "8A9097", 1.0, name="Title rule")
    for k, t in enumerate(tabs or ()):
        a, b = ((1064, 1230), (1233, 1400))[k]
        box(s, a, 0, b, 20, fill=f if k == active else "DCDFE3", name="Section tab")
        rich(s, a + 2, 0, b - 2, 20, t, 10.5, WHITE if k == active else "2B323B", True, "c", "m", name="Section tab text")
    rich(s, 12, 752, 35, 772, str(no), 9.5, GREY, align="r", anchor="m", name="Page number")
    ln(s, 39, 751, 39, 771, f, 1.5, name="Foot mark")
    rich(s, 52, 744 if "\n" in c["source"] else 753, 1230, 778 if "\n" in c["source"] else 773, c["source"], 9, GREY, italic=True, anchor="m", name="Source line")
    rich(s, 1236, 753, 1362, 773, c["report"], 10.5, "2B3A4F", True, "r", "m", name="Report name")
    side = rich(s, 1380, 640, 1399, 782, "Private and confidential", 8, "9AA0A8", italic=True, align="c", anchor="m", name="Side note", check=False)
    b = side._element.txBody.bodyPr                               # the words run up the edge
    b.set("vert", "vert270"), b.set("wrap", "none")


def bar_head(s, x0, x1, text, fill=NAVY, pt=14.5, y0=148, y1=181):
    """A flat lit bar with white words."""
    box(s, x0, y0, x1, y1, fill=fill, name="Head bar")
    return rich(s, x0 + 4, y0, x1 - 4, y1, text, pt, WHITE, True, "c", "m", name="Head bar text")


def disc_icon(s, name, cx, cy, r, fill, color=WHITE, weight=1.3):
    """A filled disc with a line icon, or an icon pair drawn as one centred shape, in it."""
    circ(s, cx, cy, r, fill=fill, name="Icon disc")
    if isinstance(name, str):
        return ic(s, name, cx, cy, r * 1.16, color, weight)
    ic(s, name[0], cx - r * .13, cy + r * .12, r * 1.02, color, weight)
    circ(s, cx + r * .37, cy - r * .36, r * .30, fill=fill, name="Icon gap")
    return ic(s, name[1], cx + r * .37, cy - r * .36, r * .48, color, weight * .95)


def race_flag(s, x, y, side=1, w=40, h=26, name="Race flag"):
    """A small waving chequered flag on a pole. x, y: the foot of the pole. side: 1 the cloth flies to the right."""
    top = y - 47
    ln(s, x, y, x - side * 9, top - 1, "1E2227", 2.0, name=name + " pole")
    fx = lambda u, v: x - side * 9 + side * (u * w + v * h * .20)  # noqa: E731
    fy = lambda u, v: top + v * h - u * 5 + 3.0 * math.sin(u * 2 * math.pi)  # noqa: E731
    n, m = 6, 4
    edge = [(fx(i / 12, 0), fy(i / 12, 0)) for i in range(13)] + [(fx(i / 12, 1), fy(i / 12, 1)) for i in range(12, -1, -1)]
    pol(s, edge, fill="FFFFFF", line="1E2227", lw=.75, name=name + " cloth")
    for i in range(n):
        for j in range(m):
            if (i + j) % 2 == 0:
                a, b, c, d = i / n, (i + 1) / n, j / m, (j + 1) / m
                k = (a + b) / 2
                pol(s, [(fx(a, c), fy(a, c)), (fx(k, c), fy(k, c)), (fx(b, c), fy(b, c)), (fx(b, d), fy(b, d)), (fx(k, d), fy(k, d)), (fx(a, d), fy(a, d))], fill="1E2227", name=name + " square")


# ---------- pages composed like a consulting house: words on the free part, a full height panel on one side ----------
def housepage(s, c, no, x0=38, x1=1362):
    """A plain white page for a title of one or two lines between x0 and x1. Returns the y where the content may start."""
    from avkit import title
    t = c["title"]
    two = width(t, 25) * 105 * 1.04 > x1 - x0
    title(s, t, x0 * U, 20 * U, (x1 - x0) * U, (84 if two else 50) * U, 25, "24344B", False, "Calibri Light")
    y = 108 if two else 74
    rich(s, x0, y, x1, y + 27, c["sub"], 14.5, SLATE, anchor="m", font="Calibri Light", name="Subtitle")
    ln(s, x0, y + 34, x1, y + 34, "8FAED2", .9, name="Title rule")
    rich(s, x0, 753, x1 - 70, 775, c["source"], 8, GREY, anchor="m", name="Source line")
    rich(s, x1 - 50, 753, x1, 775, str(no), 9, GREY, align="r", anchor="m", name="Page number")
    return y + 34


def side_panel(s, x0, x1, fill=NAVY):
    """A full height colour panel at the left or the right edge of the page."""
    return box(s, x0, 0, x1, 787.5, fill=fill, name="Side panel")


def big(s, x0, y0, x1, y1, text, pt=34, color=NAVY, align="l", anchor="m"):
    """The number that carries the message."""
    return rich(s, x0, y0, x1, y1, text, pt, color, True, align, anchor, name="Big number")


def dims(s, x0, y0, x1, y1, color=INK, lw=1.0, cap=5, name="Measure line"):
    """A line with a short cap at each end, to show what is measured."""
    a = math.atan2(y1 - y0, x1 - x0)
    p, q = cap * math.sin(a), cap * math.cos(a)
    ln(s, x0, y0, x1, y1, color, lw, name=name)
    for x, y in ((x0, y0), (x1, y1)):
        ln(s, x - p, y + q, x + p, y - q, color, lw, name=name + " cap")


def rs(v, unit="Cr"):
    """Rs 90 Cr, with thousands marked and no empty decimals."""
    t = f"{v:,.1f}".rstrip("0").rstrip(".") if abs(v - round(v)) > .04 else f"{round(v):,}"
    return f"Rs\u00a0{t}\u00a0{unit}"
