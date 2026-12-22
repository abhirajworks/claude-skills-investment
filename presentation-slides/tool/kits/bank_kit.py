"""Page parts of a bank's sector report, as native shapes. Use with the Avendus part of STYLES.md.
`from bank_kit import *` brings firm_kit, avkit and fx_kit with it. Inches everywhere, on a page of 13.333 by 7.5.

A page is a function draw(s, c, no): sheet(...) first, then two to four exhibits that hang together, then close(...). deck(out, pages) writes the file."""
import math
import os
import sys

_HERE = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [_HERE, os.path.dirname(_HERE)]
from firm_kit import *  # noqa: E402,F401,F403
from firm_kit import WARN, deck  # noqa: E402,F401
from pptx.dml.color import RGBColor  # noqa: E402
from pptx.enum.text import PP_ALIGN  # noqa: E402
from pptx.util import Pt  # noqa: E402

LIT, LIT2 = "2F7FD6", "7DB4EE"                                      # the bright blue for what matters, and its lighter foot
HEADC, SUBC, BODYC = "2B3650", "4A5E82", "2A3240"
X0, X1 = .42, 12.93                                                  # the left and right edge of the exhibits
FIELD = dict(blue=("B9CDE9", "EDF3FA"), teal=("B5DFD9", "EEF8F6"), grey=("CBD0D8", "F1F3F6"), coral=("F3C3BA", "FDF2EF"))     # card fades
FALL = dict(blue=("8AABDB", "E4ECF8"), dark=(NAVY, "A8BBD3"), teal=(TEAL, "C9E8E3"), grey=("A9B2BF", "E9ECF0"), lit=("2F7FD6", "CFE3F8"), coral=(CORAL, "F6D3CC"))


def rich(s, x, y, w, h, paras, name="Text", align="l", anchor="t", gap=1.0, after=0, font=FONT):
    """Words with mixed runs. paras: [[(text, pt, colour, bold), ...], ...]. Prints a FIT line when they do not fit."""
    tb = words(s, x, y, w, h, "", 10, align=align, anchor=anchor, gap=gap, name=name)
    tf, need = tb.text_frame, 0
    for k, runs in enumerate(paras):
        p = tf.paragraphs[0] if k == 0 else tf.add_paragraph()
        for r in list(p.runs):
            r._r.getparent().remove(r._r)
        p.alignment, p.line_spacing = {"l": PP_ALIGN.LEFT, "c": PP_ALIGN.CENTER, "r": PP_ALIGN.RIGHT}[align], gap
        p.space_after = Pt(after)
        for t, pt, col, b in runs:
            r = p.add_run()
            r.text, r.font.size, r.font.bold, r.font.name = t, Pt(pt), b, font
            r.font.color.rgb = RGBColor.from_string(col)
        big = max(q[1] for q in runs)
        whole = "".join(q[0] for q in runs)
        need += rows(whole, sum(q[1] * len(q[0]) for q in runs) / max(1, len(whole)), w, any(q[3] for q in runs)) * big * 1.2 * gap / 72 + after / 72
    if need > h + .05:
        WARN.append(f"FIT '{name}': needs {need:.2f} in of {h:.2f} at {w:.2f} wide: {''.join(q[0] for q in paras[0])[:50]}")
    return tb


def even(text, pt, w, bold=False):
    """The narrowest width that keeps the same number of lines, so no word stands alone on the last one."""
    r = rows(text, pt, w, bold)
    while r > 1 and w > .9 and rows(text, pt, w - .06, bold) == r:
        w -= .06
    return w


def smooth(x0, y0, x1, y1, n=26):
    """Points of a soft S from one level to another."""
    out = []
    for i in range(n + 1):
        t = i / n
        k = t * t * (3 - 2 * t)
        out.append((x0 + (x1 - x0) * t, y0 + (y1 - y0) * k))
    return out


def foot(s, no, drawing=None):
    """The foot of every page: a pale drawing of the deal's own world in the right corner, and a rule that climbs over the page number.
    drawing(s) draws it between x 11.2 and 13.2, y 6.5 and 7.4, in greys and one accent. Draw it once and use it on every page."""
    if drawing:
        soft(rect(s, 10.0, 6.62, 3.9, 1.1, fill=[(0, WHITE, 0), (55, "E9EEF4", 100), (100, "E3E9F1", 100)], ang=0, name="Corner haze"), 16)
        drawing(s)
    notch = bez((12.56, 7.40), (12.80, 7.40), (12.74, 7.10), (12.98, 7.10), 16)
    poly(s, notch + [(13.34, 7.10), (13.34, 7.51), (-.01, 7.51), (-.01, 7.40)], fill=WHITE, name="Foot ground")
    poly(s, [(0, 7.40)] + notch + [(13.333, 7.10)], close=False, line="9AA1AB", lw=1.25, name="Foot rule")
    put(s, 12.93, 7.17, .28, .20, str(no), 9.5, GREY, name="Page number", align="c", anchor="m")


def sheet(s, head, sub, no, source, firm="", firm_icon="", drawing=None):
    """The frame of a content page: title, a line under it, one thin rule that runs off the page, the firm's mark, the foot."""
    title(s, head, .38, .22, 11.55 if firm else 12.5, .50, TITLE, HEADC, False, FONT)
    put(s, .38, .745, 11.8, .30, sub, 15, SUBC, name="Subtitle")
    line(s, .38, 1.11, 13.333, 1.11, ACCENT, 1.0, name="Title rule")
    if firm:                                                         # stands where the logo goes when there is one (logos.py)
        w = width(firm, 10.5, True) + .06
        put(s, 12.95 - w, .14, w, .24, firm, 10.5, HEADC, True, name="Firm mark", anchor="m")
        if firm_icon:
            icon(s, firm_icon, 12.95 - w - .24, .16, .20, color=MID, weight=1.5)
    foot(s, no, drawing)
    put(s, X0, 7.14, 9.6, .20, source, NOTE, GREY, name="Source line")


def close(s, icon_name, text, y=6.38, h=.64):
    """The dark band that ends the page. It is cut on a curve, so that the drawing in the corner stands free."""
    pts = [(X0, y), (12.62, y)] + bez((12.62, y), (12.26, y + .02), (12.18, y + h), (11.70, y + h), 20) + [(X0, y + h)]
    poly(s, pts, fill=[(0, NAVY), (100, "14406F")], ang=0, name="Closing band")
    d = .43
    oval(s, X0 + .26, y + (h - d) / 2, d, d, line=SKY, lw=1.25, name="Closing ring")
    icon(s, icon_name, X0 + .26 + d * .23, y + (h - d) / 2 + d * .23, d * .54, color=WHITE, weight=1.25)
    line(s, X0 + .95, y + .11, X0 + .95, y + h - .11, LIT2, 1.0, name="Closing rule")
    put(s, X0 + 1.15, y, 10.0, h, text, 13, WHITE, name="Closing words", anchor="m", gap=.98)


def bar(s, x, y, w, text, fill=NAVY, h=.28, pt=12.5):
    """A header bar over an exhibit: dark, nearly square corners, words in the middle."""
    pill(s, x, y, w, h, r=.14, fill=fill, name="Header bar")
    put(s, x + .08, y, w - .16, h, text, pt, WHITE, True, name="Header words", align="c", anchor="m")


def tag(s, x, y, text, dark=False, h=.25, pt=11):
    """A small flat label that says what a chart measures. Returns its right edge."""
    w = width(text, pt, dark) + .24
    rect(s, x, y, w, h, fill=NAVY if dark else "D9DDE3", name="Tag")
    put(s, x, y, w, h, text, pt, WHITE if dark else BODYC, dark, name="Tag words", align="c", anchor="m")
    return x + w


def ringed(s, name, cx, cy, d=.46, color=NAVY, fill=None, weight=1.25):
    """A line icon in a thin ring."""
    oval(s, cx - d / 2, cy - d / 2, d, d, fill=fill, line=color, lw=1.25, name="Icon ring")
    icon(s, name, cx - d * .27, cy - d * .27, d * .54, color=color, weight=weight)


def card(s, x, y, w, h, icon_name, text, hue="blue", pt=11.5):
    """A line of thought: an icon in a ring on a field that fades out to the right."""
    a, b = FIELD[hue]
    rect(s, x, y, w, h, fill=[(0, a), (100, b)], ang=0, name="Card")
    d = min(.46, h * .74)
    ringed(s, icon_name, x + .22 + d / 2, y + h / 2, d)
    put(s, x + .22 + d + .20, y, w - d - .62, h, text, pt, BODYC, name="Card words", anchor="m")


def fall(s, x, base, w, h, kind="blue", name="Column"):
    """A column that is strong at its head and fades to its foot."""
    a, b = FALL[kind]
    return rect(s, x, base - h, w, h, fill=[(0, a), (100, b)], ang=90, name=name)


def chevron(s, x, y, w, h, way="r", color=STEEL, alpha=None, name="Chevron"):
    """A notched chevron between two blocks. x, y: its top left corner. way: r, l, d."""
    k = .5
    if way == "d":
        p = [(x, y), (x + w / 2, y + h * k), (x + w, y), (x + w, y + h * k), (x + w / 2, y + h), (x, y + h * k)]
    else:
        p = [(x, y), (x + w * k, y), (x + w, y + h / 2), (x + w * k, y + h), (x, y + h), (x + w * k, y + h / 2)]
        if way == "l":
            p = [(2 * x + w - a, b) for a, b in p]
    return poly(s, p, fill=color, alpha=alpha, name=name)


def dashed(s, x, y, w, h, color=CORAL, lw=1.5, fill=None, name="Dashed frame"):
    return rect(s, x, y, w, h, line=color, lw=lw, dash="dash", fill=fill, name=name)


def points(s, x, y, w, items, pt=11.5, step=None, color=LIT2):
    """Lines that start with a small chevron. 'Lead | rest' sets the lead in bold."""
    for t in items:
        n = rows(t.replace(" | ", " "), pt, w - .26, False)
        chevron(s, x, y + .045, .12, .13, color=color, name="Point")
        put(s, x + .26, y, w - .26, .195 * n + .03, t, pt, BODYC, name="Point words", gap=.98)
        y += step or .195 * n + .10


def tab(s, x, y, w, h, fill=NAVY, r=.09, name="Column head"):
    """A column head: round at the top, square at the foot."""
    return frame(s, x, y, w, h, r=r, color=None, fill=fill, corners="tl tr", name=name)
