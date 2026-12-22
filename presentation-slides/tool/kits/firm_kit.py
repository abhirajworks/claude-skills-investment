"""Page parts that consulting pages are built from, as native shapes. Use with STYLES.md, which says which part fits which job.
Everything avkit.py has comes with `from firm_kit import *`. Inches everywhere, on a page of 13.333 by 7.5."""
import math
import os
import sys

_HERE = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [_HERE, os.path.dirname(_HERE)]
from avkit import *  # noqa: E402,F401,F403
from avkit import WARN, make  # noqa: E402,F401
from fx_kit import *  # noqa: E402,F401,F403
from lxml import etree  # noqa: E402
from pptx.dml.color import RGBColor  # noqa: E402
from pptx.enum.text import MSO_ANCHOR, PP_ALIGN  # noqa: E402
from pptx.oxml.ns import qn  # noqa: E402
from pptx.util import Inches, Pt  # noqa: E402

W, H = 13.333, 7.5
PANEL = [(0, "3A7CC2"), (45, "1F5C9E"), (100, "0D3560")]          # a clear panel
NIGHT = [(0, DEEP), (60, NAVY), (100, "1A4F8C")]                    # a dark panel
SUNNY = "F7CE7F"                                                   # lit words on a dark ground
PAGE = "F3F4F6"                                                    # the light grey page


def _runs(text, lit):
    """Cut a text into (words, is lit) pairs. lit: the words to light, as they stand in the text."""
    out = [(text, False)]
    for k in [lit] if isinstance(lit, str) else (lit or []):
        nxt = []
        for t, on in out:
            if on or not k or k not in t:
                nxt.append((t, on))
                continue
            a, b = t.split(k, 1)
            nxt += [(a, False), (k, True), (b, False)]
        out = [q for q in nxt if q[0]]
    return out


def say(s, x, y, w, h, text, pt=BODY, color=INK, lit=None, lit_color=MID, bold=False, lit_bold=None, align="l", anchor="t", gap=1.0, after=0,
        font=FONT, name="Text"):
    """Words with a few of them lit in a colour. A new line in the text starts a new paragraph. Prints a FIT line when it does not fit."""
    tb = words(s, x, y, w, h, "", 10, align=align, anchor=anchor, gap=gap, name=name)
    tf, need = tb.text_frame, 0
    for k, para in enumerate(str(text).split("\n")):
        p = tf.paragraphs[0] if k == 0 else tf.add_paragraph()
        for r in list(p.runs):
            r._r.getparent().remove(r._r)
        p.alignment, p.line_spacing, p.space_after = {"l": PP_ALIGN.LEFT, "c": PP_ALIGN.CENTER, "r": PP_ALIGN.RIGHT}[align], gap, Pt(after)
        for t, on in _runs(para, lit):
            r = p.add_run()
            r.text, r.font.size, r.font.name = t, Pt(pt), font
            r.font.bold = (bold if lit_bold is None else lit_bold) if on else bold
            r.font.color.rgb = RGBColor.from_string(lit_color if on else color)
        need += rows(para, pt, w, bold) * pt * 1.2 * gap / 72 + after / 72
    if need - after / 72 > h + .05:
        WARN.append(f"FIT '{name}': needs {need:.2f} in of {h:.2f} at {w:.2f} wide: {str(text)[:50]}")
    return tb


def heading(s, text, x, y, w, h, pt, color, lit=None, lit_color=MID, bold=False, font=FONT, anchor="t"):
    """The slide's own title box, up to two lines, with some words lit. The lines come out about even, so no word stands alone on the last one."""
    t, full = s.shapes.title, w
    n = rows(text, pt, w, bold)
    while n > 1 and w > full * .55 and rows(text, pt, w - .08, bold) == n:
        w -= .08
    w = min(full, w + .06)
    t.left, t.top, t.width, t.height = Inches(x), Inches(y), Inches(w), Inches(h)
    tf = t.text_frame
    tf.word_wrap = True
    tf.margin_left = tf.margin_right = tf.margin_top = tf.margin_bottom = 0
    tf.vertical_anchor = {"t": MSO_ANCHOR.TOP, "m": MSO_ANCHOR.MIDDLE, "b": MSO_ANCHOR.BOTTOM}[anchor]
    p = tf.paragraphs[0]
    p.alignment, p.line_spacing = PP_ALIGN.LEFT, .92
    for r in list(p.runs):
        r._r.getparent().remove(r._r)
    for tx, on in _runs(text, lit):
        r = p.add_run()
        r.text, r.font.size, r.font.bold, r.font.name = tx, Pt(pt), bold, font
        r.font.color.rgb = RGBColor.from_string(lit_color if on else color)
    if rows(text, pt, w, bold) * pt * 1.12 / 72 > h + .05:
        WARN.append(f"FIT title: too long at {pt} pt for {w:.1f} in: {text[:60]}")


# ---- page A: grey page, light title, folded corner ----------------------------------------------------------------------------
def corner_page(s, c, no=1, ground=PAGE, w=11.1, on_panel=False):
    """Light page, plain light title of one or two lines, no rule. A folded corner top right holds the section mark, with its name beside it.
    c: title, lit, mark (a figure, letter or roman number), tag (section name), source. on_panel: the corner stands on a coloured panel."""
    rect(s, 0, 0, W, H, fill=ground, name="Page ground")
    two = rows(c["title"], 28, w) > 1
    heading(s, c["title"], .69, .50 if two else .72, w, .96 if two else .5, 28, "1F5C9E", c.get("lit"), CORAL, False, LIGHT)
    if c.get("mark"):
        fold(s, c["mark"], c.get("tag", ""), on_panel)
    say(s, .69, 6.98, 7.6, .32, c.get("source", ""), NOTE, GREY, name="Source line")
    if no and not on_panel:                                          # a panel is drawn later and would cover it: then fold(..., no=no) writes it
        put(s, 12.2, 7.02, .45, .18, str(no), NOTE + 1, GREY, name="Page number", align="r")


def fold(s, mark, tag="", on_panel=False, no=None):
    """The folded corner with the section mark. no: the page number, in white on a panel. Call it after the panel is drawn."""
    if no:
        put(s, 12.2, 7.02, .45, .18, str(no), NOTE + 1, WHITE, name="Page number", align="r")
    poly(s, [(12.13, 0), (W, 0), (W, 1.13)], fill=PAGE if on_panel else [(0, "3A7CC2"), (100, "1F5C9E")], ang=45, name="Folded corner")
    oval(s, 12.76, .13, .40, .40, fill="1F5C9E" if on_panel else WHITE, name="Section mark ring")
    put(s, 12.76, .13, .40, .40, str(mark), 13, WHITE if on_panel else "1F5C9E", True, name="Section mark", align="c", anchor="m")
    if tag:
        put(s, 10.2, .33, 2.05, .2, tag, 10, WHITE if on_panel else SLATE, name="Section name", align="r")


def point_panel(s, side="right", x=8.35, tip=.87, fill=PANEL):
    """A full height panel whose edge comes to a point toward the content. Returns the left edge of its words."""
    if side == "right":
        pts = [(x, 0), (W, 0), (W, H), (x, H), (x + tip, H / 2)]
    else:
        pts = [(0, 0), (x, 0), (x + tip, H / 2), (x, H), (0, H)]
    shadow(poly(s, pts, fill=fill, ang=70, name="Point panel"), 9, 2, 180 if side == "right" else 0, 26)
    return x + tip + .28 if side == "right" else .69


def third_panel(s, text, lit=None, w=4.45, fill=PANEL, pt=34):
    """The left third of the page in colour, with the statement in large light words. The title of the page is this statement."""
    shadow(rect(s, 0, 0, w, H, fill=fill, ang=70, name="Statement panel"), 9, 2, 0, 26)
    heading(s, text, .69, 1.2, w - 1.0, 5.1, pt, WHITE, lit, SUNNY, False, LIGHT, anchor="m")


def night_panel(s, x, head, icon_name=None, y=0, fill=NIGHT):
    """A dark panel on the right from y to the foot, with a warm head. A round arrow on its edge says 'so'. Returns where its words start."""
    rect(s, x, y, W - x, H - y, fill=fill, ang=60, name="Dark panel")
    go(s, x, (y + H) / 2, .42, "r", dark=True)
    q = x + .52
    if icon_name:
        icon(s, icon_name, q, y + .55, .36, color=WHITE, weight=1.5)
    put(s, q + (.5 if icon_name else 0), y + .55, W - q - 1.0, .36, head, 20, SUNNY, name="Panel head", font=LIGHT, anchor="m")
    return q


def go(s, cx, cy, d=.36, way="r", dark=False, color="1F5C9E"):
    """A small round arrow, between two steps or on the edge of a panel."""
    oval(s, cx - d / 2, cy - d / 2, d, d, fill=NAVY if dark else color, line=WHITE, lw=1.5 if dark else 1, name="Round arrow")
    k, a = d * .14, d * .22
    pts = {"r": [(cx - k * .7, cy - a), (cx + k, cy), (cx - k * .7, cy + a)], "d": [(cx - a, cy - k * .7), (cx, cy + k), (cx + a, cy - k * .7)]}[way]
    poly(s, pts, close=False, line=WHITE, lw=1.75, name="Round arrow mark")


def spine(s, x, y, h, label, w=1.7, color="1F5C9E", icon_name=None, note="", dots=False, pt=14):
    """The name of a row group, set to the right against an upright line. dots: a dot at both ends of a grey line."""
    if dots:
        line(s, x, y, x, y + h, SLATE, 1.25, name="Group line")
        for q in (y, y + h):
            oval(s, x - .045, q - .045, .09, .09, fill=SLATE, name="Group line end")
    else:
        line(s, x, y, x, y + h, color, 2.0, name="Group line")
    if icon_name:                                                    # ring, name and note stand on one middle line
        n = rows(label, pt, w, True) * pt * 1.2 / 72
        tall = .62 + .08 + n + (.24 if note else 0)
        t = y + (h - tall) / 2
        ring(s, icon_name, x - .15 - w / 2, t + .31, .62, color)
        put(s, x - .15 - w, t + .70, w, n + .02, label, pt, color, True, name="Group name", align="c")
        if note:
            put(s, x - .15 - w, t + .72 + n, w, .22, note, 11, SLATE, name="Group note", align="c")
    else:
        put(s, x - .15 - w, y, w, h, label, pt, color, True, name="Group name", align="r", anchor="m")


def ring(s, icon_name, cx, cy, d=.6, color="1F5C9E", fill=WHITE, weight=1.35):
    """A line icon in a thin ring."""
    oval(s, cx - d / 2, cy - d / 2, d, d, fill=fill, line=color, lw=1.25, name="Icon ring")
    z = d * .52
    icon(s, icon_name, cx - z / 2, cy - z / 2, z, color=color, weight=weight)


def focus(s, x, y, w, h, label="", color=TEAL, up=.5, pt=12):
    """A dotted frame round the one group that matters, with a few words above it."""
    rect(s, x, y, w, h, line=color, lw=1.5, dash="sysDot", name="Focus frame")
    if label:
        put(s, x - .3, y - up, w + .6, up - .06, label, pt, color, True, name="Focus words", align="c", anchor="b")


def cut(s, x, y, w, ground=PAGE):
    """The white slash on a column whose foot is cut (the axis does not start at zero)."""
    poly(s, [(x - .06, y + .15), (x + w + .06, y - .07), (x + w + .06, y + .01), (x - .06, y + .23)], fill=ground, name="Axis cut")


def step_line(s, x0, x1, y, color=GREY):
    """The dashed level that joins two columns of a bridge."""
    line(s, x0, y, x1, y, color, .75, dash="dash", name="Bridge level")


def numeral(s, x, y, n, h=.55, color="1F5C9E"):
    """A tall thin roman number made of bars (1 to 3)."""
    for k in range(n):
        rect(s, x + k * .17, y, .055, h, fill=color, name="Roman number")


def badge(s, cx, cy, text, d=.36, fill=AMBER, color=WHITE, pt=14):
    oval(s, cx - d / 2, cy - d / 2, d, d, fill=fill, name="Badge")
    put(s, cx - d / 2, cy - d / 2, d, d, str(text), pt, color, True, name="Badge mark", align="c", anchor="m")


def note_box(s, x, y, w, h, text, to, color="1F5C9E", pt=11, align="l"):
    """A small white box with a coloured edge, tied to a point of the chart by a short stem with a dot."""
    tx, ty = to
    cx = min(max(tx, x + .12), x + w - .12)
    line(s, cx, y if ty < y else y + h, tx, ty, SLATE, 1, name="Note stem")
    oval(s, tx - .045, ty - .045, .09, .09, fill=SLATE, name="Note dot")
    rect(s, x, y, w, h, fill=WHITE, line=color, lw=1.25, name="Note box")
    say(s, x + .1, y + .04, w - .2, h - .08, text, pt, INK, name="Note words", align=align, anchor="m")


def big_oval(s, cx, cy, w, h, big, small, fill="1F5C9E", pt=26):
    """The one number of the page in an oval, with two short lines under it."""
    oval(s, cx - w / 2, cy - h / 2, w, h, fill=fill, name="Big number oval")
    n = small.count("\n") + 1
    t = cy - (pt * 1.15 + n * 12 * 1.15) / 144
    put(s, cx - w / 2, t, w, pt * 1.2 / 72, big, pt, WHITE, name="Big number", align="c")
    put(s, cx - w / 2 + .1, t + pt * 1.18 / 72, w - .2, n * .21, small, 12, WHITE, name="Big number words", align="c")


# ---- page B: white page, strong title with one lit word, hairlines ----------------------------------------------------------------
def rule_page(s, c, no=1, dark=False, x=.60, w=12.1, foot=True):
    """White (or full dark) page. A strong title of up to two lines with a word lit, a plain line that names the measure and the unit, a hairline.
    Returns the y under the hairline. c: title, lit, sub, source."""
    if dark:
        rect(s, 0, 0, W, H, fill=[(0, DEEP), (70, "08203B"), (100, "0F3C70")], ang=40, name="Dark page")
    ink, quiet = (WHITE, "BFD3EA") if dark else ("0A1626", INK)
    two = rows(c["title"], 26, w, True) > 1
    heading(s, c["title"], x, .34, w, .86 if two else .44, 26, ink, c.get("lit"), SUNNY if dark else MID, True, FONT)
    y = 1.22 if two else .80
    if c.get("sub"):
        put(s, x, y, w, .28, c["sub"], 15, quiet, name="Subtitle")
        y += .34
    if not dark:
        line(s, x, y, x + w, y, GREY, .9, name="Title rule")
    if foot:
        if not dark:
            line(s, x, 6.98, x + w, 6.98, GREY, .75, name="Foot rule")
        say(s, x, 7.06, w - 1.6, .3, c.get("source", ""), NOTE, "8FAED2" if dark else SLATE, name="Source line")
        if no:                                                       # None: a number panel holds the page number
            put(s, x + w - .6, 7.06, .6, .18, str(no), NOTE + 1, "8FAED2" if dark else SLATE, name="Page number", align="r")
    return y


def verdict_panel(s, c, no=1, w=3.73, mark=None, word=""):
    """A dark panel on the left that holds the title: a very large figure and one word, then the statement with one word lit.
    The rest of the page is the proof. c: title, lit, sub (measure and unit, printed over the chart), source."""
    rect(s, 0, 0, w, H, fill=[(0, DEEP), (100, "0C2B4D")], ang=90, name="Verdict panel")
    if mark:
        put(s, .52, .18, 1.0, .92, str(mark), 54, "6FB1F2", True, name="Verdict figure")
        put(s, .52 + width(str(mark), 54, True) + .18, .22, 2.0, .72, word, 17, WHITE, True, name="Verdict word", anchor="m")
    heading(s, c["title"], .58, 1.38, w - .95, 4.6, 23, WHITE, c.get("lit"), "6FB1F2", True, FONT)
    say(s, .58, 6.70, w - .95, .5, c.get("source", ""), NOTE, "A9C4E4", name="Source line")
    say(s, w + .36, .40, W - w - .95, .62, c.get("sub", ""), 15, INK, name="Subtitle")
    put(s, 12.1, 7.06, .6, .18, str(no), NOTE + 1, SLATE, name="Page number", align="r")
    return w + .36


def number_panel(s, items, x=9.6, fill=((0, DEEP), (48, "0B2A4A"), (100, "1F5CB0")), top=1.55, no=None):
    """The dark fade panel on the right with two or three very large numbers. items: (small words before or '', BIG, words after)."""
    rect(s, x, 0, W - x, H, fill=list(fill), ang=50, name="Number panel")
    for y in (top - .22, 6.98):
        line(s, x + .38, y, W - .6, y, "7FA3CC", .75, name="Panel rule")
    q, w = x + .43, W - x - 1.0
    tall = []
    for a, b, d in items:
        tall.append((rows(a, 14, w) * .235 if a else 0) + .60 + rows(d, 14, w) * .235)
    free = (6.80 - top - sum(tall)) / max(1, len(items))
    y = top + min(free, .55) * .4
    for (a, b, d), t in zip(items, tall):
        if a:
            n = rows(a, 14, w) * .235
            put(s, q, y, w, n + .03, a, 14, "DCE8F6", name="Panel words")
            y += n
        put(s, q, y, w, .60, b, 34, WHITE, True, name="Big number", anchor="m")
        y += .60
        n = rows(d, 14, w) * .235
        put(s, q, y, w, n + .03, d, 14, "DCE8F6", name="Panel words")
        y += n + min(free, .75)
    if y > 7.7:
        WARN.append("FIT number panel: too many words")
    if no:
        put(s, W - 1.2, 7.06, .6, .18, str(no), NOTE + 1, "A9C4E4", name="Page number", align="r")


def value_oval(s, cx, cy, text, fill=NAVY, color=WHITE, w=.72, h=.30, line_color=None, pt=11):
    """A value in a small oval: a share, a growth rate. One meaning for a page, named once in a key."""
    oval(s, cx - w / 2, cy - h / 2, w, h, fill=fill, line=line_color, lw=1, name="Value oval")
    put(s, cx - w / 2, cy - h / 2, w, h, text, pt, color, True, name="Value", align="c", anchor="m")


def sticker(s, x, y, text):
    """A small tag between two hairlines: what case or what sample the page shows."""
    w = width(text, 10, True) + .16
    line(s, x, y, x + w, y, INK, .75, name="Tag rule")
    put(s, x + .08, y + .02, w, .2, text, 10, INK, True, name="Tag")
    line(s, x, y + .24, x + w, y + .24, INK, .75, name="Tag rule")
    return w


def head_rule(s, x, y, w, head, unit="", pt=13):
    """The name of an exhibit in bold, its unit in plain words, and a hairline under both."""
    say(s, x, y, w, .26, f"{head}{', ' if unit else ''}{unit}", pt, SLATE, head + ("," if unit else ""), INK, False, True, name="Exhibit name")
    line(s, x, y + .32, x + w, y + .32, GREY, .75, name="Exhibit rule")


def gap(s, x, y0, y1, text, color=INK, side="r", pt=13):
    """The difference between two levels: two short ticks, an arrow and the figure."""
    for y in (y0, y1):
        line(s, x - .11, y, x + .11, y, color, .9, name="Gap tick")
    sh = line(s, x, y0, x, y1, color, 1.1, name="Gap arrow")
    ln = sh._element.spPr.find(qn("a:ln"))
    etree.SubElement(ln, qn("a:tailEnd"), type="triangle", w="med", len="med")
    w = width(text, pt, True) + .1
    put(s, x + .14 if side == "r" else x - .14 - w, (y0 + y1) / 2 - .13, w, .26, text, pt, color, True, name="Gap figure", anchor="m",
        align="l" if side == "r" else "r")


def growth(s, x0, y0, x1, y1, text, ground=WHITE, color=INK, w=.95):
    """A long arrow over the columns with the growth in an oval on its middle."""
    sh = line(s, x0, y0, x1, y1, color, 1.1, name="Growth arrow")
    etree.SubElement(sh._element.spPr.find(qn("a:ln")), qn("a:tailEnd"), type="triangle", w="med", len="med")
    cx, cy = (x0 + x1) / 2, (y0 + y1) / 2
    oval(s, cx - w / 2, cy - .16, w, .32, fill=ground, line=color, lw=1, name="Growth oval")
    put(s, cx - w / 2, cy - .16, w, .32, text, 11.5, color, True, name="Growth", align="c", anchor="m")


def event(s, x, y, w, head, text, drop, color="E9EBEE", pt=10.5):
    """A grey note on the time line of a chart: bold date, plain words, and a dashed line down to its day."""
    n = rows(text, pt, w - .2)
    h = .30 + n * pt * 1.2 / 72 + .06
    line(s, x, y, x, drop, SLATE, .9, dash="dash", name="Event line")
    rect(s, x, y, w, h, fill=color, name="Event ground")
    put(s, x + .1, y + .05, w - .2, .2, head, pt + .5, INK, True, name="Event date")
    put(s, x + .1, y + .26, w - .2, h - .28, text, pt, INK, name="Event words")


def fan(s, cx=11.6, cy=6.6, r=4.1, a0=170, step=1.25, n=64, color="5FA0EA", alpha=62, clear=4.0):
    """Fine straight lines that touch one curve, for a dark cover. Put a picture or a drawn shape inside the curve (centre cx, cy, radius r).
    clear: lines that would leave the page left of this x are left out, so none runs through the words."""
    runs = []
    for i in range(n):
        a = math.radians(a0 + i * step)
        px, py, tx, ty = cx + r * math.cos(a), cy + r * math.sin(a), -math.sin(a), math.cos(a)

        def reach(sg):
            best = min(q for lim, p, t in ((0, px, tx), (W, px, tx), (0, py, ty), (H, py, ty)) if abs(t) > 1e-6 for q in [(lim - p) / t * sg] if q > 1e-6)
            return px + tx * sg * best, py + ty * sg * best
        if not (0 <= px <= W and 0 <= py <= H):
            continue
        p, q = reach(-1), reach(1)
        low = max(p, q, key=lambda z: z[1])
        if low[1] > H - .01 and low[0] > clear:
            runs.append([p, (px, py), q])
    multi(s, runs, close=False, line=color, lw=.6, line_alpha=alpha, name="Line fan")


def slant(s, x_top, x_foot, color="3F8FE0", w=1.5):
    """One slanted line through the whole page: the claim stands on its left, the proof on its right."""
    line(s, x_top, 0, x_foot, H, color, w, name="Slant")


# ---- a deck of drawn pages ---------------------------------------------------------------------------------------------------------
def deck(out, pages):
    """pages: [(draw, content), ...]. Writes one editable file. draw(s, c, no) draws one page."""
    from pptx import Presentation
    prs = Presentation()
    prs.slide_width, prs.slide_height = Inches(W), Inches(H)
    lay = prs.slide_layouts[5]
    for ph in list(lay.placeholders) + list(prs.slide_master.placeholders):
        if ph.placeholder_format.type != 1:
            ph._element.getparent().remove(ph._element)
    for no, (draw, c) in enumerate(pages, 1):
        s, k = prs.slides.add_slide(lay), len(WARN)
        draw(s, c, no)
        WARN[k:] = [f"page {no}: {w}" for w in WARN[k:]]
        t = s.shapes.title
        if t is not None:
            tree = t._element.getparent()
            tree.remove(t._element)
            if t.text_frame.text.strip():
                tree.append(t._element)
        if c.get("notes"):
            s.notes_slide.notes_text_frame.text = c["notes"]
    prs.save(out)
    for w in WARN:
        print(w)
    print("built", out, len(pages), "pages, FIT lines:", len(WARN))
    WARN.clear()
