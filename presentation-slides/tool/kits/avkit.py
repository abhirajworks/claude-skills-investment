"""Shared page runner for the new templates: palette, type sizes, the three page looks, header strips, and make().
Everything fx_kit.py has (fades, glass, shadows, tiles, isometric solids) comes with `from avkit import *`."""
import os
import sys

_KITS = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [_KITS, os.path.dirname(_KITS)]      # this folder, and the tool folder with the icons
from fx_kit import *  # noqa: E402,F401,F403
from fx_kit import arc, corner_glow, halftone, line, oval, poly, rect, words  # noqa: E402
from icons import find_icons, icon  # noqa: E402,F401
from duo_icons import duo, two_tone  # noqa: E402,F401
from PIL import ImageFont  # noqa: E402
from pptx import Presentation  # noqa: E402
from pptx.util import Inches, Pt  # noqa: E402

# ---- one palette: dark navy and grey, with one brighter blue for the thing that is lit ------------------
DEEP, NAVY, STEEL, MID = "061A30", "0B2A4A", "3E648C", "2F6FB3"
SKY, PALE, MIST = "8FAED2", "CFDCEB", "EDF2F8"
INK, SLATE, GREY, SILVER, FOG, WHITE = "1E2227", "4A5565", "74797F", "B4B7BB", "E4E6E9", "FFFFFF"
GLOW = "3F78DC"                                    # the clean blue of a page glow (MID looks grey when it is this pale)
ACCENT = MID                                       # thin rules, key words, the lit mark
# ---- more colours, for groups, second series, scenes and covers. Fixed order; every pair beside each other reads apart, also
# for colour blind readers. Each hue: deep (dark end of a fade, white words), main, soft (light end of a fade), pale (a field) --------
HUE = dict(blue=("184A86", "2F6FB3", "8DB4DF", "E3EDF8"), amber=("B06F0C", "E8A02C", "F5CB80", "FDF2DD"),
           teal=("0B5F57", "159083", "7CC7BE", "DFF2EF"), coral=("9C3222", "D65A44", "EDA698", "FBE8E4"),
           violet=("443786", "6B5BB8", "B3A9DE", "ECE9F7"), green=("3B6B21", "5E9E3A", "AED295", "EAF4E3"))
BLUE, AMBER, TEAL, CORAL, VIOLET, GREEN = SERIES = [HUE[k][1] for k in ("blue", "amber", "teal", "coral", "violet", "green")]
GREYS = ["3A3F46", "595E65", "74797F", "8D9197", "B4B7BB", "D0D2D5", "FAFAFA"]
BLUES = ["0B2A4A", "1E426A", "3E648C", "6E8DAE", "A3B7CC", "CFDAE5", "FFFFFF"]
# ---- type, in points, on a 13.333 by 7.5 inch page ------------------------------------------------------
TITLE, SUB, HEAD, BODY, CELL, NOTE = 26, 15, 13, 12, 10.5, 8
LIGHT, FONT = "Calibri Light", "Calibri"
L, R, TOP, FOOT = .36, 12.97, 1.32, 6.92           # the content area ("tab" pages: 1.30 to 12.65, from 1.28)
WARN = []


_FONTS = {}


def _font(bold):
    """Calibri to measure with. Without it (Linux, Mac): Carlito, which is just as wide, then the nearest font there is."""
    if bold not in _FONTS:
        car, lib, dej = (("Carlito-Bold", "LiberationSans-Bold", "DejaVuSans-Bold") if bold else
                         ("Carlito-Regular", "LiberationSans-Regular", "DejaVuSans"))
        for f in ("calibrib.ttf" if bold else "calibri.ttf", car + ".ttf", f"/usr/share/fonts/truetype/crosextra/{car}.ttf",
                  f"/usr/share/fonts/truetype/liberation/{lib}.ttf", f"/usr/share/fonts/truetype/dejavu/{dej}.ttf", dej + ".ttf",
                  "Arial Bold.ttf" if bold else "Arial.ttf"):
            try:
                _FONTS[bold] = ImageFont.truetype(f, 200)
                break
            except OSError:
                continue
        else:
            _FONTS[bold] = None
    return _FONTS[bold]


def width(text, pt, bold=False):
    """Inches one line of text takes."""
    f = _font(bold)
    return (f.getlength(text) / 200 if f else len(text) * (.52 if bold else .49)) * pt / 72 * 1.02


def rows(text, pt, w, bold=False):
    """Lines the text needs in a box w inches wide."""
    n = 0
    for para in str(text).split("\n"):
        cur, k = "", 1
        for wd in para.split():
            t = (cur + " " + wd).strip()
            if cur and width(t, pt, bold) > w:
                k, cur = k + 1, wd
            else:
                cur = t
        n += k
    return n


def put(s, x, y, w, h, text, pt=BODY, color=INK, bold=False, name="Text", gap=1.0, **kw):
    """Words in a box, with a check that they fit. It never shrinks the type: it prints a FIT line instead.
    'Lead words | the rest' bolds the lead words."""
    plain = str(text).replace(" | ", " ")
    if rows(plain, pt, w, bold) * pt * 1.2 * gap / 72 > h + .04:
        WARN.append(f"FIT '{name}': too long for {w:.2f} x {h:.2f} in at {pt} pt: {plain[:60]}")
    tb = words(s, x, y, w, h, plain, pt, color=color, bold=bold, gap=gap, name=name, **kw)
    for p, t in zip(tb.text_frame.paragraphs, str(text).split("\n")):
        if " | " in t:
            a, b = t.split(" | ", 1)
            r = p.runs[0]
            r.text, r.font.bold = a + " ", True
            q = p.add_run()
            q.text = b
            q.font.size, q.font.name, q.font.bold = r.font.size, r.font.name, False
            q.font.color.rgb = r.font.color.rgb
    return tb


def bullets(tb, color=MID, char="\u2022", gap=3):
    """Real hanging bullets on every paragraph of a text box."""
    from pptx.oxml.ns import qn
    for p in tb.text_frame.paragraphs:
        pp = p._p.get_or_add_pPr()
        pp.set("marL", str(Inches(.15)))
        pp.set("indent", str(-Inches(.15)))
        c = pp.makeelement(qn("a:buClr"), {})
        c.append(c.makeelement(qn("a:srgbClr"), {"val": color}))
        pp.append(c)
        pp.append(pp.makeelement(qn("a:buChar"), {"char": char}))
        p.space_after = Pt(gap)
    return tb


def title(s, text, x, y, w, h, pt, color, bold, font):
    t = s.shapes.title
    t.left, t.top, t.width, t.height = Inches(x), Inches(y), Inches(w), Inches(h)
    tf = t.text_frame
    tf.word_wrap = True
    tf.margin_left = tf.margin_right = tf.margin_top = tf.margin_bottom = 0
    from pptx.enum.text import MSO_ANCHOR, PP_ALIGN
    tf.vertical_anchor = MSO_ANCHOR.BOTTOM
    p = tf.paragraphs[0]
    p.alignment, p.line_spacing = PP_ALIGN.LEFT, .9
    r = p.runs[0] if p.runs else p.add_run()
    r.text = text
    r.font.size, r.font.bold, r.font.name = Pt(pt), bold, font
    from pptx.dml.color import RGBColor
    r.font.color.rgb = RGBColor.from_string(color)
    if rows(text, pt, w, bold) * pt * 1.1 / 72 > h + .05:
        WARN.append(f"FIT title: too long at {pt} pt: {text[:60]}")


def glow_look(s):
    """The glow page look: one straight fade over the page and the dot field on the top and right edge. Call it first."""
    page_fade(s, GLOW)
    halftone(s)


def page(s, c, look="line", icon_name="building-2", no=1):
    """The page furniture of a content slide. look: 'line' (light title, thin accent rule), 'tab' (navy icon tab, bold
    title, blue subtitle), 'glow' (soft corner glow, dot field, foot rule). c: title, sub, source, report."""
    sub = c.get("sub", "")
    if look == "glow":
        glow_look(s)
    if look == "tab":
        rect(s, .58, 0, .60, 1.0, fill=NAVY, name="Section tab")
        oval(s, .625, .435, .51, .51, line=WHITE, lw=1.1, name="Section tab ring")
        icon(s, icon_name, .715, .525, .33, color=WHITE, weight=1.35)
        title(s, c["title"], 1.30, .26, 11.4, .46, 24, "14171B", True, FONT)
        put(s, 1.30, .76, 11.4, .3, sub, 14.5, MID, True, name="Subtitle")
        rect(s, .58, 7.0, .19, .5, fill=NAVY, name="Page tab")
        put(s, .58, 7.06, .19, .18, str(no), NOTE if len(str(no)) < 3 else NOTE - 1, WHITE, name="Page number", align="c")
        put(s, .87, 7.02, 8.6, .4, c.get("source", ""), NOTE, GREY, name="Source line")
        put(s, 9.7, 7.12, 2.95, .18, c.get("report", ""), NOTE + 1, GREY, name="Report name", align="r")
    else:
        two = rows(c["title"], TITLE, 11.6) > 1
        title(s, c["title"], L, .16, 11.8, .88 if two and not sub else .52, TITLE if not two or sub else 24, SLATE if look == "glow" else "33415A",
              False, LIGHT)
        if sub:
            put(s, L, .72, 11.8, .3, sub, SUB, SLATE, name="Subtitle", font=LIGHT)
        line(s, L, 1.12, R if look == "glow" else 13.333, 1.12, ACCENT, .9, name="Title rule")
        put(s, L, 6.98 if look == "line" else 6.84, 11.4, .2, c.get("source", ""), NOTE, GREY, name="Source line")
        if look == "glow":
            line(s, L, 7.07, R, 7.07, GREY, .75, name="Foot rule")
            put(s, L, 7.18, 6, .18, c.get("report", ""), NOTE + 1, SLATE, name="Report name")
        put(s, R - .6, 7.18, .6, .18, str(no), NOTE + 1, GREY, name="Page number", align="r")


def strip(s, x, y, w, h, text, fill=NAVY, pt=HEAD, color=WHITE, shape="clip", align="l", bold=True, name="Header strip"):
    """A header strip with one shaped top right corner ('clip' cut, 'round' curved, 'flat' none). fill: hex or fade stops."""
    k = min(h * .75, w * .2)
    if shape == "clip":
        pts = [(x, y), (x + w - k, y), (x + w, y + k), (x + w, y + h), (x, y + h)]
    elif shape == "round":
        pts = [(x, y)] + arc(x + w - k, y + k, k, -90, 0, 10) + [(x + w, y + h), (x, y + h)]
    else:
        pts = [(x, y), (x + w, y), (x + w, y + h), (x, y + h)]
    sh = poly(s, pts, fill=fill, ang=0, name=name)
    put(s, x + .12, y, w - .24 - (k * .5 if shape != "flat" else 0), h, text, pt, color, bold, name=name + " text", align=align, anchor="m")
    return sh


def frame(s, x, y, w, h, r=.16, color=SILVER, lw=1.0, fill=None, corners="bl", name="Panel"):
    """An open or closed panel: square corners except the ones named (tl tr br bl, joined by spaces) which are round."""
    cs = corners.split()
    pts = []
    for q, cx, cy, a in (("tl", x + r, y + r, 180), ("tr", x + w - r, y + r, 270), ("br", x + w - r, y + h - r, 0),
                         ("bl", x + r, y + h - r, 90)):
        pts += arc(cx, cy, r, a, a + 90, 8) if q in cs else [{"tl": (x, y), "tr": (x + w, y), "br": (x + w, y + h), "bl": (x, y + h)}[q]]
    return poly(s, pts, fill=fill, line=color, lw=lw, name=name)


def as_drawn(new, *samples):
    """Content read from a JSON file, with its lists turned into tuples wherever the form's own sample uses tuples. JSON has no
    tuples, and some forms tell a pair (name, mark) from a list of things by it. In a tuple each place has its own kind; in a
    list all items share one."""
    kinds, size = {}, {}

    def learn(o, path):
        if isinstance(o, dict):
            for k, v in o.items():
                learn(v, path + (str(k),))
        elif isinstance(o, (list, tuple)):
            kinds.setdefault(path, set()).add(type(o))
            size[path] = max(size.get(path, 0), len(o))
            for i, v in enumerate(o):
                learn(v, path + (i if isinstance(o, tuple) else "[]",))

    def turn(o, path):
        if isinstance(o, dict):
            return {k: turn(v, path + (str(k),)) for k, v in o.items()}
        if isinstance(o, (list, tuple)):
            pair = kinds.get(path) == {tuple}
            got = [turn(v, path + (min(i, size[path] - 1) if pair else "[]",)) for i, v in enumerate(o)]
            return tuple(got) if pair else got
        return o
    for c in samples:
        for one in c if isinstance(c, list) else [c]:
            learn(one, ())
    return turn(new, ())


def make(tid, draw, items, folder, notes="", frames=False):
    """Build <folder>/<id>.pptx with one slide per content set: sample, other counts, long words. draw(s, c) does the page."""
    if sys._getframe(1).f_globals.get("__name__") == "library_read":      # a tool only reads the words and limits of the form
        return None
    prs = Presentation()
    prs.slide_width, prs.slide_height = Inches(13.333), Inches(7.5)
    lay = prs.slide_layouts[5]
    for ph in list(lay.placeholders) + list(prs.slide_master.placeholders):
        if ph.placeholder_format.type != 1:
            ph._element.getparent().remove(ph._element)
    items = items if isinstance(items, list) else [items]
    if os.environ.get("PRESENTATION_SLIDES_ONE"):          # a real deck needs the filled slide only, not its two test slides
        items = items[:1]
    for c in items:
        s = prs.slides.add_slide(lay)
        draw(s, c)
        t = s.shapes.title
        if t is not None and not t.text_frame.text.strip():
            t._element.getparent().remove(t._element)
        elif t is not None:                       # the title sits on top of any page glow
            tree = t._element.getparent()
            tree.remove(t._element)
            tree.append(t._element)
        if notes:
            s.notes_slide.notes_text_frame.text = notes
    out = os.path.join(folder, tid + ".pptx")
    prs.save(out)
    for w in WARN:
        print(w)
    print("built", out, "FIT lines:", len(WARN))
    WARN.clear()
    return out
