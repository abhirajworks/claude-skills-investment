"""Shared parts of group A: cover titles, tile patterns, page grounds with dot fields, groups, two tone icons, foot tabs."""
import os
import random
import sys

sys.path[:0] = [os.path.dirname(os.path.dirname(os.path.abspath(__file__)))]
from avkit import *  # noqa: E402,F401,F403
from avkit import (BLUES, DEEP, FONT, GREYS, INK, LIGHT, MID, NAVY, SKY, SLATE, STEEL, WARN, WHITE, Tiles, icon, line, multi, oval, paint,  # noqa: E402
                   poly, rect, rows, shadow, tint, words)
from lxml import etree  # noqa: E402
from pptx.dml.color import RGBColor  # noqa: E402
from pptx.enum.text import MSO_ANCHOR, PP_ALIGN  # noqa: E402
from pptx.oxml.ns import qn  # noqa: E402
from pptx.util import Inches, Pt  # noqa: E402

E = 914400


def big_title(s, x, y, w, h, text, pt, color=INK, bold=True, font=FONT, gap=.95, anchor="t", stops=None):
    """The slide's real title, set as a cover headline. Line breaks in the text are kept. stops: a fade inside the letters."""
    t = s.shapes.title
    t.left, t.top, t.width, t.height = Inches(x), Inches(y), Inches(w), Inches(h)
    tf = t.text_frame
    tf.word_wrap = True
    tf.margin_left = tf.margin_right = tf.margin_top = tf.margin_bottom = 0
    tf.vertical_anchor = {"t": MSO_ANCHOR.TOP, "m": MSO_ANCHOR.MIDDLE, "b": MSO_ANCHOR.BOTTOM}[anchor]
    p = tf.paragraphs[0]
    p.alignment, p.line_spacing = PP_ALIGN.LEFT, gap
    p.text = text.replace("\n", "\v")
    for r in p.runs:
        r.font.size, r.font.bold, r.font.name = Pt(pt), bold, font
        r.font.color.rgb = RGBColor.from_string(color)
        if stops:
            rp = r._r.get_or_add_rPr()
            old = rp.find(qn("a:solidFill"))
            g = rp.makeelement(qn("a:gradFill"), {"rotWithShape": "1"})
            gl = etree.SubElement(g, qn("a:gsLst"))
            for pos, col in stops:
                etree.SubElement(etree.SubElement(gl, qn("a:gs"), pos=str(pos * 1000)), qn("a:srgbClr"), val=col)
            etree.SubElement(g, qn("a:lin"), ang="0", scaled="0")
            rp.replace(old, g)
    if rows(text, pt, w, bold) * pt * 1.2 * gap / 72 > h + .05:
        WARN.append(f"FIT title: too long at {pt} pt: {text[:60]}")
    return t


def grouped(s, start, name):
    """Everything drawn since the element count `start` becomes one group, so a scene moves or goes in one click."""
    tree = s.shapes._spTree
    kids = [k for k in list(tree)[start:]]
    if not kids:
        return
    g = etree.SubElement(tree, qn("p:grpSp"))
    nv = etree.SubElement(g, qn("p:nvGrpSpPr"))
    etree.SubElement(nv, qn("p:cNvPr"), id=str(9000 + start), name=name)
    etree.SubElement(nv, qn("p:cNvGrpSpPr"))
    etree.SubElement(nv, qn("p:nvPr"))
    pr = etree.SubElement(g, qn("p:grpSpPr"))
    xs, ys, xe, ye = [], [], [], []
    for k in kids:
        o, e = next(k.iter(qn("a:off"))), next(k.iter(qn("a:ext")))
        if e.get("cx") is None:
            continue
        xs.append(int(o.get("x"))); ys.append(int(o.get("y")))
        xe.append(int(o.get("x")) + int(e.get("cx"))); ye.append(int(o.get("y")) + int(e.get("cy")))
    x, y, w, h = min(xs), min(ys), max(xe) - min(xs), max(ye) - min(ys)
    xf = etree.SubElement(pr, qn("a:xfrm"))
    for tag, a, b, u, v in (("a:off", "x", "y", x, y), ("a:ext", "cx", "cy", w, h), ("a:chOff", "x", "y", x, y), ("a:chExt", "cx", "cy", w, h)):
        etree.SubElement(xf, qn(tag), **{a: str(u), b: str(v)})
    for k in kids:
        g.append(k)
    return g


def mark(s):
    return len(s.shapes._spTree)


def glow_at(s, color, cx, cy, reach, strength, name="Page glow", w=13.333, h=7.5):
    """A round glow of light that ends clear, so two or more can sit on one page. cx, cy: its middle, 0 to 100 of the page."""
    sh = rect(s, 0, 0, w, h, fill=[(0, color, strength), (reach * .4, color, strength * .48), (reach * .72, color, strength * .13), (reach, color, 0),
                                   (100, color, 0)], radial=True, name=name)
    f = next(sh._element.iter(qn("a:fillToRect")))
    for k, v in zip("ltrb", (cx, cy, 100 - cx, 100 - cy)):
        f.set(k, str(int(v * 1000)))
    return sh


def dots(s, corner, rx, ry, step=.105, size=.075, color="FFFFFF", bands=5, top=88, low=14, power=1.0, ymax=7.5, cy=None, name="Dot field"):
    """Full rows of small squares that shrink and fade in order away from a page corner (tr, bl) or from the edge at height cy."""
    out = [[] for _ in range(bands)]
    X = 13.333 if corner[1] == "r" else 0
    Y = cy if cy is not None else (0 if corner[0] == "t" else 7.5)
    for i in range(int(rx / step) + 1):
        for j in range(-int(ry / step) - 1, int(ry / step) + 2):
            x = X - (i + .55) * step if corner[1] == "r" else X + (i + .55) * step
            y = Y + (j + .5) * step
            d = ((abs(x - X) / rx) ** power + (abs(y - Y) / ry) ** power) ** (1 / power)
            if d >= 1 or not (.03 < y < ymax):
                continue
            q = size * (1 - .78 * d) / 2
            out[min(bands - 1, int(d * bands))].append([(x - q, y - q), (x + q, y - q), (x + q, y + q), (x - q, y + q)])
    for b, v in enumerate(out):
        if v:
            multi(s, v, fill=color, alpha=top - b * (top - low) / (bands - 1), name=name)


# ---- tile patterns -------------------------------------------------------------------------------------

def tiles(s, cols, nrows, shades, skip=(), seed=1, weights=None, white=None, share=(.50, .22, .15, .09, .04), rounds=None, whites=4, taken=None):
    """A page of tiles in our own pattern: whole circles, half circles, cut squares, four point stars, rings, plain tiles.
    skip: cells kept free for panels and icons. share: how many tiles are arcs, cut squares, stars, rings, plain.
    whites: how many tiles get a whole white band, half or star. weights: how often each shade may appear.
    taken: {cell: shade} for icon tiles, so that no neighbour takes the same tone. Returns the Tiles object: cell(c, r) is a corner."""
    r = random.Random(seed)
    T = Tiles(s, cols, nrows, shades)
    rect(s, 0, 0, 13.333, 7.5, fill=shades[len(shades) // 2], name="Pattern ground")      # no white hairlines between tiles
    n = len(shades)
    white = n - 1 if white is None else white
    wt = weights or [1] * n
    skip = set(skip)
    free = {(c, q) for c in range(cols) for q in range(nrows)} - skip
    total = len(free)
    want = [round(total * x) for x in share]
    want[1] += total - sum(want)
    plan = {}

    def near(c, q):
        return {plan[z][0] for z in ((c - 1, q), (c + 1, q), (c, q - 1), (c, q + 1), (c - 1, q - 1), (c + 1, q - 1), (c - 1, q + 1), (c + 1, q + 1)) if z in plan}

    arcs = want[0]
    spots = [(c, q) for c in range(cols - 1) for q in range(nrows - 1)]
    r.shuffle(spots)
    left, placed = (rounds if rounds is not None else max(1, arcs // 11)), []
    for c, q in spots:                                      # whole circles over four tiles
        cells = [(c, q), (c + 1, q), (c + 1, q + 1), (c, q + 1)]
        if left and arcs >= 4 and all(z in free for z in cells) and all(abs(c - a) + abs(q - b) > 4 for a, b in placed):
            for z, k in zip(cells, ("br", "bl", "tl", "tr")):
                plan[z] = ("arc", k, "r")
            free -= set(cells)
            placed.append((c, q))
            left, arcs = left - 1, arcs - 4
    halves = [(c, q) for c in range(cols - 1) for q in range(nrows)]
    r.shuffle(halves)
    pairs = round(arcs * .36)
    for loose in (False, True):                             # half circles over two tiles
        for c, q in halves:
            if pairs and (c, q) in free and (c + 1, q) in free and (loose or not {"arc"} & (near(c, q) | near(c + 1, q))):
                v = r.choice("tb")
                plan[(c, q)], plan[(c + 1, q)] = ("arc", v + "r", "h"), ("arc", v + "l", "h")
                free -= {(c, q), (c + 1, q)}
                pairs, arcs = pairs - 1, arcs - 2
    bag = ["arc"] * max(0, arcs) + ["tri"] * want[1] + ["star"] * want[2] + ["ring"] * want[3] + ["flat"] * want[4]
    cells = sorted(free)
    best = None
    for _ in range(400):                                    # the order with the fewest twins side by side
        r.shuffle(bag)
        m = dict(zip(cells, bag))
        bad = 0
        for (c, q), k in m.items():
            for z, w in (((c + 1, q), 3), ((c, q + 1), 3), ((c + 1, q + 1), 1), ((c - 1, q + 1), 1)):
                o = m.get(z) or (plan[z][0] if z in plan else ("flat" if z in skip else None))
                if o == k:
                    bad += w * (3 if k in ("ring", "flat", "star") else 1)
        if best is None or bad < best[0]:
            best = (bad, m)
    for z, k in best[1].items():
        plan[z] = (k, r.choice(("tl", "tr", "bl", "br")), "")

    edges = {z: {e: (k, k) for e in "trbl"} for z, k in (taken or {}).items()}

    def sig(kind, a):
        """the tones along the four sides of a tile, each side in two halves"""
        if kind == "flat":
            return {e: (a[0], a[0]) for e in "trbl"}
        if kind == "star":
            tl, tr, br, bl = a[1:]
            return {"t": (tl, tr), "r": (tr, br), "b": (bl, br), "l": (tl, bl)}
        if kind == "arc":
            k, g, b, m = a
            e = {x: (g, g) for x in "trbl"}
            e[k[0]] = (m, b) if k[1] == "l" else (b, m)
            e[k[1]] = (m, b) if k[0] == "t" else (b, m)
            return e
        d, g, c = (a[0], a[1], a[2]) if kind == "tri" else ("br", a[0], a[1])
        e = {x: (g, g) for x in "trbl"}
        e[d[0]] = e[d[1]] = (c, c)
        return e

    def clash(z, e):
        c, q = z
        n_ = 0
        for side, other, o in (("t", (c, q - 1), "b"), ("b", (c, q + 1), "t"), ("l", (c - 1, q), "r"), ("r", (c + 1, q), "l")):
            if other in edges:
                n_ += sum(3 if x == y else 0 for x, y in zip(e[side], edges[other][o]))
        return n_

    solid = [k for k in range(n) if k != white]

    def tone(*no):
        ok = [k for k in solid if k not in no and wt[k] > 0]
        return r.choices(ok, [wt[k] * (1.6 if all(abs(k - z) > 1 for z in no) else 1) for k in ok])[0]

    keys = sorted(plan, key=lambda z: (z[1], z[0]))
    pool = [z for z in keys if plan[z][0] in ("arc", "tri", "star")]
    r.shuffle(pool)
    lit = []
    pool = [z for z in pool if not any(edges.get(o, {}).get("t") == (white, white) for o in ((z[0] - 1, z[1]), (z[0] + 1, z[1]), (z[0], z[1] - 1), (z[0], z[1] + 1)))]
    for z in pool:                                          # whole white bands, spread over the page
        if len(lit) < whites and all(abs(z[0] - a) + abs(z[1] - b) > 3 for a, b in lit):
            lit.append(z)
    for z in keys:
        kind, k, grp = plan[z]
        pick = None
        for _ in range(60):
            if kind == "arc":
                b = white if z in lit else tone()
                g = tone(b)
                a = (k, g, b, tone(b, g) if b == white or r.random() > .30 else white)
            elif kind == "tri":
                g = tone()
                a = (k, g, white if z in lit else tone(g))
            elif kind == "star":
                g = white if z in lit or r.random() < .45 else r.choice(solid[len(solid) // 2:])
                p, o = tone(g), tone(g)
                a = (g, p, o, p, o) if r.random() < .35 else (g, tone(g), tone(g), tone(g), tone(g))
            elif kind == "ring":
                g = tone()
                a = (g, tone(g), white)
            else:
                a = (tone(),)
            e = sig(kind, a)
            m = clash(z, e)
            if pick is None or m < pick[0]:
                pick = (m, a, e)
            if m == 0:
                break
        edges[z] = pick[2]
        T.draw(*z, kind, *pick[1])
    return T


def icon_tile(s, T, c, q, name, color, disc=.785, weight=1.7, size=.64):
    """A lit tile: flat colour, white disc, line icon in the same colour."""
    x, y = T.cell(c, q)
    rect(s, x, y, T.cw + .006, T.ch + .006, fill=color, name="Icon tile")
    d = min(T.cw, T.ch) * disc
    oval(s, x + (T.cw - d) / 2, y + (T.ch - d) / 2, d, d, fill=WHITE, name="Icon disc")
    z = d * size
    icon(s, name, x + (T.cw - z) / 2, y + (T.ch - z) / 2, z, color=color, weight=weight)


def two_tone(s, name, x, y, size, ink=INK, accent=MID, lit=(-1,), weight=1.5, fill=False):
    """A line icon with some of its strokes in the accent. lit: which strokes, counted from 0."""
    g = icon(s, name, x, y, size, color=ink, weight=weight)
    kids = list(g.shapes)
    for k in lit:
        if -len(kids) <= k < len(kids):
            sp = kids[k]._element.spPr
            ln = sp.find(qn("a:ln"))
            for c in ln.iter(qn("a:srgbClr")):
                c.set("val", accent)
            if fill and name not in OPEN:
                for tag in ("a:noFill", "a:solidFill"):
                    for old in sp.findall(qn(tag)):
                        sf = sp.makeelement(qn("a:solidFill"), {})
                        etree.SubElement(sf, qn("a:srgbClr"), val=accent)
                        sp.replace(old, sf)
    return g


OPEN = {"monitor-check", "sprout", "trending-up", "chart-column-increasing", "shield-check"}                 # lit parts that are lines, so they take colour but no fill
LIT = {"sprout": (0, 1, 2, 3), "trending-up": (0, 1), "clipboard-list": (0,), "monitor-check": (0,), "hand-coins": (3, 4), "network": (2,), "chart-column-big": (1,), "award": (1,), "trophy": (4,),
       "building-2": (2,), "truck": (3, 4), "landmark": (1,), "users": (3,), "coins": (3,), "target": (1,), "file-chart-column": (1,), "wallet": (0,),
       "banknote": (1,), "rocket": (3, 0), "crown": (0,), "layers": (0,), "route": (0, 2), "briefcase-business": (1,), "gem": (0,)}      # closed parts that look right when lit


def duo(s, a, b, x, y, size, ink=INK, accent=MID, ground="F0F1F3", weight=1.15, how="front", lit="b", part=None):
    """Two fine line icons drawn as one: 'front' sets b before a at the lower left, 'over' sets a small above b.
    One small part is in the accent: a closed part of icon a or b (see LIT)."""
    if how == "front":
        icon(s, a, x + size * .30, y, size * .70, color=ink, weight=weight)
        z = size * .66
        bx, by = x, y + size - z * .96
        rect(s, bx - .01, by + z * .06, z * 1.0 + .02, z * .88, fill=ground, name="Icon gap")
    else:
        icon_a = size * .47
        two_tone(s, a, x + (size - icon_a) / 2, y - size * .07, icon_a, ink, accent, LIT.get(a, ()) if lit == "a" else (), weight, fill=True)
        z = size * .68
        bx, by = x + (size - z) / 2, y + size - z * .90
    two_tone(s, b, bx, by, z, ink, accent, (part if part is not None else LIT.get(b, ())) if lit == "b" else (), weight, fill=True)


def italic(tb):
    for p in tb.text_frame.paragraphs:
        for r in p.runs:
            r.font.italic = True
    return tb


def side_note(s, x, y, w, h, text, pt=9, color="9A9EA3", name="Side note"):
    """Small words that run up the page edge."""
    tb = words(s, x, y, w, h, text, pt, color=color, name=name, anchor="m")
    tb.text_frame._txBody.bodyPr.set("vert", "vert270")
    return italic(tb)


def fade_line(s, pts, color, lw, stops=((0, 100), (100, 10)), ang=0, name="Fade line", close=False):
    """A line whose strength runs along it. stops: (position, how solid)."""
    sh = poly(s, pts, close=close, line=color, lw=lw, name=name)
    ln = sh._element.spPr.find(qn("a:ln"))
    old = ln.find(qn("a:solidFill"))
    g = ln.makeelement(qn("a:gradFill"), {"rotWithShape": "1"})
    gl = etree.SubElement(g, qn("a:gsLst"))
    for st in stops:
        c = etree.SubElement(etree.SubElement(gl, qn("a:gs"), pos=str(int(st[0] * 1000))), qn("a:srgbClr"), val=st[2] if len(st) > 2 else color)
        if st[1] < 100:
            etree.SubElement(c, qn("a:alpha"), val=str(int(st[1] * 1000)))
    etree.SubElement(g, qn("a:lin"), ang=str(int(ang * 60000)), scaled="0")
    ln.replace(old, g)
    return sh


def foot_tab(s, color=WHITE, y=7.27, up=.355, x0=11.34, x1=11.68, name="Foot strip"):
    """The strip under a full page picture, with a raised tab at its right end for the page number."""
    from fx_kit import bez as _b
    run = [(0, y), (x0 - .12, y)] + _b((x0 - .12, y), (x0 - .03, y), (x0 + .03, y - .02), (x0 + .08, y - .085), 8)[1:] + \
        _b((x1 - .11, y - up + .085), (x1 - .06, y - up + .02), (x1, y - up), (x1 + .10, y - up), 8) + \
        [(13.18, y - up)] + _b((13.18, y - up), (13.28, y - up), (13.333, y - up - .05), (13.333, y - up - .13), 6)[1:] + [(13.333, 7.5), (0, 7.5)]
    return poly(s, run, fill=color, name=name)


# ---- picture pages ----------------------------------------------------------------------------------------

def photo(s, path, focus="centre", x=0, y=0, w=13.333, h=7.5):
    """The user's own picture, cropped to fill the box at any size or ratio. focus (left, centre, right, top, bottom, or two of them,
    like 'right top') names the part the crop must keep. Returns False when there is no picture."""
    if not path or not os.path.isfile(path):
        return False
    pic = s.shapes.add_picture(path, 0, 0)
    r, want = pic.width / pic.height, w / h
    fx = 0 if "left" in focus else 1 if "right" in focus else .5
    fy = 0 if "top" in focus else 1 if "bottom" in focus else .5
    if r > want:
        cut = 1 - want / r
        pic.crop_left, pic.crop_right = cut * fx, cut * (1 - fx)
    else:
        cut = 1 - r / want
        pic.crop_top, pic.crop_bottom = cut * fy, cut * (1 - fy)
    pic.left, pic.top, pic.width, pic.height = Inches(x), Inches(y), Inches(w), Inches(h)
    pic.name = "Photo"
    return True


def melt_oval(s, cx, cy, a, b, page="FFFFFF", solid=.55, keep=100, name="Fade behind the words"):
    """Page colour that is solid in the middle of a wide oval and melts away to nothing at its rim, so a picture can run the full
    width of the slide under the words. The oval hangs over the page edge, where nobody sees it."""
    st = [(0, page, keep)]
    for i in range(11):
        t = i / 10
        st.append(((solid + (1 - solid) * t) * 100, page, keep * (1 - t * t * (3 - 2 * t))))
    sh = oval(s, cx - a, cy - b, 2 * a, 2 * b, fill=st, radial=True, name=name)
    next(sh._element.iter(qn("a:path"))).set("path", "shape")
    return sh


def melt(s, start, end, ang, page="FFFFFF", keep=100, x=0, y=0, w=13.333, h=7.5, name="Fade to the text side"):
    """A cover of page colour that turns clear with no visible edge. It is solid up to start and clear from end on, both in percent of
    the way across the slide in the direction ang (0 = to the right, 90 = down)."""
    st = [(0, page, keep)]
    for i in range(9):
        t = i / 8
        st.append((start + (end - start) * t, page, keep * (1 - t * t * (3 - 2 * t))))
    st.append((100, page, 0))
    return rect(s, x, y, w, h, fill=st, ang=ang, name=name)


def stand_in(s, kind="city", dark=False):
    """A plain stand-in where the picture will go: a pale skyline (or a bridge), in a bright or a dark tone."""
    import math
    r = random.Random(11 if kind == "city" else 5)
    sky = [(0, "33475E"), (70, "6C8198"), (100, "93A5B8")] if dark else [(0, "F3F5F8"), (62, "E6EBF1"), (100, "CBD5E0")]
    tones = ["7C90A6", "556B83", "2E435A", "14263A"] if dark else ["D5DDE6", "BAC6D3", "98A8B9", "73879C"]
    rect(s, 0, 0, 13.333, 7.5, fill=sky, ang=90, name="Stand-in sky")
    for row, (base, lo, hi, w0, w1) in enumerate(((6.15, .5, 1.6, .28, .55), (6.35, .8, 2.7, .4, .75), (6.6, 1.0, 4.3, .62, 1.05))):
        runs, panes, x = [], [], (2.2, 4.4, 6.9)[row]
        while x < 13.5:
            w = r.uniform(w0, w1)
            top = base - (lo + (hi - lo) * r.random() ** 1.3 * min(1, .35 + max(0, x - 3) / 8))
            cut = r.choice((0, 0, .16, .28)) * w
            runs.append([(x, 7.5), (x, top + cut), (x + w, top), (x + w, 7.5)])
            if row:
                nx, ny = max(3, int(w / .11)), int((base - top - cut) / .15)
                for j in range(ny):
                    panes += [[(x + w * (i + .22) / nx, top + cut + .09 + j * .15), (x + w * (i + .78) / nx, top + cut + .09 + j * .15),
                               (x + w * (i + .78) / nx, top + cut + .17 + j * .15), (x + w * (i + .22) / nx, top + cut + .17 + j * .15)] for i in range(nx) if r.random() < .8]
            x += w + r.choice((.03, .05, .22)) * (1 + row * .4)
        multi(s, runs, fill=[(0, tones[row]), (100, tint(tones[row], .30))], ang=90, name="Stand-in skyline")
        if panes:
            multi(s, panes, fill="FFFFFF" if not dark else "D9E6F5", alpha=30 if not dark else 24, name="Stand-in windows")
    if kind == "bridge":
        deck = 5.95
        for px, up in ((5.6, 2.3), (10.6, 3.6)):
            cab = [[(px, deck - up * (.96 - .05 * k)), (px + d * (up * .20 + k * up * .135), deck)] for k in range(8) for d in (-1, 1)]
            multi(s, cab, close=False, line=tones[3], lw=.75, line_alpha=70, name="Stand-in cables")
            multi(s, [[(px - .05 * up, 7.5), (px - .012 * up, deck - up), (px + .012 * up, deck - up), (px + .05 * up, 7.5)]], fill=tones[3], name="Stand-in tower")
        poly(s, [(0, deck + .30), (13.333, deck - .10), (13.333, deck + .16), (0, deck + .42)], fill=tones[3], name="Stand-in deck")
    if kind == "road":
        for path, w0, w1 in ((bez((13.6, 5.2), (9.5, 5.0), (7.2, 5.6), (5.0, 7.6)), .25, 1.5), (bez((6.0, 5.6), (8.5, 5.5), (11, 5.9), (13.6, 7.3)), .2, 1.7)):
            a, b, m = band(path, w0, w1)
            poly(s, a + b[::-1], fill=tones[3] if dark else "8496A9", name="Stand-in road")
            multi(s, [[m[i], m[i + 1]] for i in range(0, len(m) - 1, 2)], close=False, line="FFFFFF", lw=1.5, line_alpha=70, name="Stand-in lane")
    rect(s, 0, 6.2, 13.333, 1.3, fill=[(0, "FFFFFF", 0), (100, "0F2236" if dark else "8FA0B3", 45)], ang=90, name="Stand-in ground")


def picture_page(s, c, kind, page="FFFFFF"):
    """The whole slide: the picture (or the stand-in) and a mild wash that makes any picture a little paler and greyer."""
    n = mark(s)
    if photo(s, c.get("photo"), c.get("focus", "centre")):
        rect(s, 0, 0, 13.333, 7.5, fill="DCE3EB", alpha=8, name="Picture wash")
    else:
        stand_in(s, kind, c.get("stand_in") == "dark")
        grouped(s, n, "Stand-in, replace with a photo")


def soft_dots(s, reach=3.9, step=.104, name="Dot field"):
    """The dot field of the glow page, drawn again so that the dots get smaller and paler toward the words instead of stopping on a
    straight edge. Call it right after page(..., "glow")."""
    from fx_kit import multi
    for sh in list(s.shapes):
        if sh.name.startswith("Dot field"):
            sh._element.getparent().remove(sh._element)
    rnd = lambda i, j: (math.sin(i * 127.1 + j * 311.7) * 43758.5453) % 1  # noqa: E731
    G = {}
    for i in range(int(reach / step) + 1):
        for j in range(int(reach / step) + 1):
            dx, dy = (i + .55) * step, (j + .35) * step
            wob = .22 * (rnd(i // 3 + 5, j // 3 + 9) - .5)
            k = max((1 - dx / reach) * (1 - dy / (1.15 + wob)), (1 - dy / reach) * (1 - dx / (1.35 + wob)), .95 - math.hypot(dx, dy) / 1.6)
            if k < .04 or rnd(j + 7, i + 3) > .55 + 1.6 * k:
                continue
            big = rnd(i // 2 + 11, j // 2 + 4) * .55 + rnd(i + 11, j) * .3 + k * .45 > .93
            h = (.016 + .034 * k) if big else (.006 + .015 * k)
            G.setdefault(min(6, int(k * 9)), []).append([(13.333 - dx - h, dy - h), (13.333 - dx + h, dy - h), (13.333 - dx + h, dy + h), (13.333 - dx - h, dy + h)])
    n = mark(s)
    for q, g in sorted(G.items()):
        multi(s, g, fill="FFFFFF", alpha=[18, 32, 46, 60, 74, 86, 95][q], name=name)
    g = grouped(s, n, name)
    s.shapes._spTree.remove(g)
    s.shapes._spTree.insert(4, g)                          # behind the words, above the page fade
