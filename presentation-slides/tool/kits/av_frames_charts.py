"""Chart parts for the group: rings, dials, beams, brackets, bold words inside a line, small standing labels."""
import copy

from av_frames import *
from avkit import WARN
from fx_kit import arc, bez, mix, multi, poly, shade, soft, tint

PALEHEAD = "E6EFF9"
rad = math.radians


def u(*v):
    """picture points (1400 wide) to inches"""
    return v[0] / 105 if len(v) == 1 else tuple(q / 105 for q in v)


def md(s, x, y, w, h, text, pt, color=INK, lit=None, bold=False, name="Text", gap=1.0, big=None, **kw):
    """Words with **strong** parts. lit: another colour for the strong parts. big: another size for them."""
    plain = text.replace("**", "")
    tb = put(s, x, y, w, h, plain.replace(" | ", " "), pt, color, bold, name=name, gap=gap, **kw)
    for p, t in zip(tb.text_frame.paragraphs, text.split("\n")):
        parts = t.split("**")
        if len(parts) < 3:
            continue
        r0 = p.runs[0]._r
        base = copy.deepcopy(r0)
        for r in list(p.runs):
            r._r.getparent().remove(r._r)
        for i, q in enumerate(parts):
            if not q:
                continue
            e = copy.deepcopy(base)
            e.find(qn("a:t")).text = q
            p._p.append(e)
            end = p._p.find(qn("a:endParaRPr"))
            if end is not None:
                p._p.remove(end)
                p._p.append(end)
            if i % 2:
                run = p.runs[-1]
                run.font.bold = True
                if lit:
                    run.font.color.rgb = RGBColor.from_string(lit)
                if big:
                    run.font.size = Pt(big)
    return tb


def wedge(cx, cy, r0, r1, a0, a1):
    """a ring part. Angles run clockwise from 12 o'clock"""
    n = max(3, int(abs(a1 - a0) / 4))
    out = arc(cx, cy, r1, a0 - 90, a1 - 90, n)
    return out + (arc(cx, cy, r0, a1 - 90, a0 - 90, n) if r0 > .001 else [(cx, cy)])


def donut(s, cx, cy, r0, r1, parts, name="Ring", edge=WHITE, lw=.75):
    """parts: (share, fill). Returns the middle angle and the middle point of each part."""
    tot = sum(p[0] for p in parts)
    a, out = 0, []
    for i, (v, col) in enumerate(parts):
        b = a + 360 * v / tot
        poly(s, wedge(cx, cy, r0, r1, a, b), fill=col, line=edge, lw=lw, name=f"{name} part {i + 1}")
        m = rad((a + b) / 2 - 90)
        out.append(((a + b) / 2, cx + (r0 + r1) / 2 * math.cos(m), cy + (r0 + r1) / 2 * math.sin(m)))
        a = b
    return out


def dial(s, cx, cy, r, share, color=NAVY, back="C9D3E1", hole=.52, name="Dial"):
    """one share as a ring"""
    if share < .999:
        poly(s, wedge(cx, cy, r * hole, r, 360 * share, 360), fill=back, name=name + " rest")
    poly(s, wedge(cx, cy, r * hole, r, 0, 360 * min(share, .9999)), fill=color, name=name + " share")


def dash(s, x0, y0, x1, y1, color="8A95A3", w=.8, style="dash", name="Dashed line"):
    return line(s, x0, y0, x1, y1, color, w, dash=style, name=name)


def cagr(a, b, n):
    return ((b / a) ** (1 / n) - 1) * 100


def num(v, d=None):
    if d is None:
        d = 0 if abs(v) >= 20 or float(v).is_integer() else 1
    return f"{v:,.{d}f}"


def house(s):
    """the small home mark at the top right of a page"""
    icon(s, "house", 12.77, .14, .21, color=MID, weight=1.8)


def corner(s, x, y, w, h, r=.24, color=SILVER, lw=1.1, name="Open corner"):
    """a thin line along the top that turns down at the right end"""
    return poly(s, [(x, y)] + arc(x + w - r, y + r, r, -90, 0, 10) + [(x + w, y + h)], close=False, line=color, lw=lw, name=name)


def dot(s, x, y, r, color, name="Mark"):
    return oval(s, x - r, y - r, 2 * r, 2 * r, fill=color, name=name)


def neck(s, cx, y0, w0, y1, w1, stops, name="Neck", mid=None, wm=None):
    """a soft funnel between two round things: wide at y0, narrow in the middle, a little wider at y1"""
    ym, wm = mid or (y0 + y1) / 2, wm or min(w0, w1) * .8
    L_ = bez((cx - w0 / 2, y0), (cx - w0 * .32, y0 + (ym - y0) * .45), (cx - wm / 2, ym - (ym - y0) * .35), (cx - wm / 2, ym), 12) + \
        bez((cx - wm / 2, ym), (cx - wm / 2, ym + (y1 - ym) * .5), (cx - wm / 2 - (w1 - wm) * .15, y1 - (y1 - ym) * .2), (cx - w1 / 2, y1), 10)
    return poly(s, L_ + [(2 * cx - x, y) for x, y in reversed(L_)], fill=stops, ang=90, name=name)


def turned(s, x, y, w, h, text, pt, color=INK, bold=False, name="Turned label", align="r"):
    """words that read upward; x, y, w, h is the space they take on the page"""
    tb = put(s, x + w / 2 - h / 2, y + h / 2 - w / 2, h, w, text, pt, color, bold, name=name, align=align, anchor="m")
    tb.rotation = -90
    return tb


def two_lines(s, cx, y, w, a, b, pa=12, pb=10.5, ca=INK, cb=INK, name="Value label", ba=True, align="c", gap=.0):
    x = cx - w / 2 if align == "c" else cx if align == "l" else cx - w
    put(s, x, y, w, pa * 1.2 / 72, a, pa, ca, ba, name=name, align=align)
    put(s, x, y + pa * 1.2 / 72 - .01 + gap, w, pb * 1.2 / 72, b, pb, cb, name=name + " note", align=align)


def lit_icon(s, name, x, y, size, color=BLUE, weight=1.6):
    """a line icon whose largest closed part carries a soft blue fade"""
    g = icon(s, name, x, y, size, color=color, weight=weight)
    shut = [k for k in g.shapes if k._element.spPr.find(".//" + qn("a:close")) is not None]
    if shut:
        k = max(shut, key=lambda q: q.width * q.height)
        sp = k._element.spPr
        old = sp.find(qn("a:noFill"))
        gf = etree.fromstring('<a:gradFill xmlns:a="http://schemas.openxmlformats.org/drawingml/2006/main" rotWithShape="1"><a:gsLst>'
                              '<a:gs pos="0"><a:srgbClr val="F4F8FD"/></a:gs><a:gs pos="45000"><a:srgbClr val="BFD9F4"/></a:gs><a:gs pos="100000"><a:srgbClr val="5F9ADB"/></a:gs>'
                              '</a:gsLst><a:lin ang="3000000" scaled="0"/></a:gradFill>')
        sp.replace(old, gf)
        k._element.getparent().insert(2, k._element)                 # the filled part lies under the other strokes
    return g


def raise_notes(s):
    """note marks such as (1) that sit right behind a word become small raised marks"""
    import re
    for sh in s.shapes:
        if not sh.has_text_frame or "ource" in sh.name:
            continue
        for p in sh.text_frame.paragraphs:
            for r in list(p.runs):
                bits = re.split(r"(?<=[A-Za-z0-9%)])(\(\d(?:, ?\d)*\))", r.text)
                if len(bits) < 3:
                    continue
                last = r._r
                for i, q in enumerate(bits):
                    if not q:
                        continue
                    e = copy.deepcopy(r._r)
                    e.find(qn("a:t")).text = q
                    if i % 2:
                        e.get_or_add_rPr().set("baseline", "30000")
                    last.addnext(e)
                    last = e
                r._r.getparent().remove(r._r)


def ring_labels(s, M, cx, cy, r1, shares, cols, pt=11, dark=(), small=4, name="Share"):
    """share words in the ring parts, or just outside the ring where the part is too thin"""
    for (a, x, y), v, col in zip(M, shares, cols):
        out = v < small
        if out:
            m = rad(a - 90)
            x, y = cx + (r1 + .15) * math.cos(m), cy + (r1 + .12) * math.sin(m)
        put(s, x - .26, y - .1, .52, .2, f"{v}%", pt if not out else 10.5, INK if out or col in dark else WHITE, True, name=name, align="c", anchor="m")


def low_title(s, c):
    """a title of one line with no subtitle sits right above the rule"""
    if not c.get("sub") and rows(c["title"], 26, 11.6) == 1:
        s.shapes.title.top = Inches(.56)


def series(D):
    """one number format for a row of values"""
    d = 0 if all(float(v).is_integer() for v in D) else 1
    return [f"{v:,.{d}f}" for v in D]


PLATE = [NAVY, "184A86", "8A6A2E", "2B3340", "2F4F8F", "0B5F57", "3E648C", "6B5BB8"]


def plate_mark(s, k, x, y, h, col, lw=2.2):
    """eight plain signs, so that a row of plates does not look like one firm eight times"""
    r = h / 2
    c = (x + r, y + r)
    n = mark(s)
    if k == 0:
        for i, q in enumerate((.45, .75, 1.0)):
            rect(s, x + h * .34 * i, y + h * (1 - q), h * .22, h * q, fill=col, name="Plate sign")
    elif k == 1:
        oval(s, x, y, h, h, line=col, lw=lw, name="Plate sign")
        oval(s, x + h * .32, y + h * .32, h * .36, h * .36, fill=col, name="Plate sign")
    elif k == 2:
        poly(s, [(x, y + h), (c[0], y), (x + h, y + h), (x + h * .72, y + h), (c[0], y + h * .46), (x + h * .28, y + h)], fill=col, name="Plate sign")
    elif k == 3:
        poly(s, arc(c[0], c[1], r, 90, 270, 16), fill=col, name="Plate sign")
        poly(s, arc(c[0] + h * .10, c[1], r, -90, 90, 16), fill=tint(col, .45), name="Plate sign")
    elif k == 4:
        for i in range(3):
            poly(s, [(x + h * .30 * i, y + h), (x + h * .30 * i + h * .30, y), (x + h * .30 * i + h * .48, y), (x + h * .30 * i + h * .18, y + h)], fill=tint(col, .28 * (2 - i)), name="Plate sign")
    elif k == 5:
        for q, f in ((1, col), (.45, WHITE)):
            poly(s, [(c[0] + r * q * math.cos(rad(60 * i - 30)), c[1] + r * q * math.sin(rad(60 * i - 30))) for i in range(6)], fill=f, name="Plate sign")
    elif k == 6:
        for i, j in ((0, 0), (1, 0), (0, 1), (1, 1)):
            rect(s, x + h * .54 * i, y + h * .54 * j, h * .44, h * .44, fill=col if (i + j) % 2 == 0 else tint(col, .5), name="Plate sign")
    else:
        poly(s, [(c[0], y), (x + h, c[1]), (c[0], y + h), (x, c[1])], line=col, lw=lw, name="Plate sign")
        poly(s, [(c[0], y + h * .30), (x + h * .70, c[1]), (c[0], y + h * .70), (x + h * .30, c[1])], fill=col, name="Plate sign")
    return grouped(s, n, "Plate sign")
