"""Shared slide kit: template handling, text fitting, shapes, connectors, native charts and tables.
Slide structures use these helpers. build_slides.py draws the deck.

Rules enforced here:
- A value of null prints "To confirm" in red and goes on the gap list. Numbers are never invented.
- Text shrinks to fit, never below the floor. If it still does not fit, a FIT warning prints.
"""
import argparse
import datetime as dt
import json
import math
import os
import re
import shutil
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
SKILL = os.path.dirname(HERE)
_SIB = os.path.join(os.path.dirname(SKILL), "presentations")          # a presentations skill, if installed beside this one
PRES = _SIB if os.path.isfile(os.path.join(_SIB, "tool", "make_deck.py")) else os.path.join(HERE, "vendor", "presentations")  # else the bundled copy
sys.path.insert(0, os.path.join(PRES, "tool"))
import make_deck as md  # noqa: E402  template handling lives in the bundled presentations tool

from lxml import etree  # noqa: E402
from pptx import Presentation  # noqa: E402
from pptx.chart.data import CategoryChartData  # noqa: E402
from pptx.dml.color import RGBColor  # noqa: E402
from pptx.enum.chart import XL_CHART_TYPE, XL_LABEL_POSITION, XL_LEGEND_POSITION, XL_TICK_LABEL_POSITION, XL_TICK_MARK  # noqa: E402
from pptx.enum.dml import MSO_LINE  # noqa: E402
from pptx.enum.shapes import MSO_CONNECTOR, MSO_SHAPE  # noqa: E402
from pptx.enum.text import MSO_ANCHOR, PP_ALIGN  # noqa: E402
from pptx.oxml.ns import qn  # noqa: E402
from pptx.util import Inches, Pt  # noqa: E402

BRAND = os.environ.get("PRESENTATION_SLIDES_BRAND", "standard").lower()
try:                                                                  # each brand's own fonts, from its brand.json
    _BJ = json.load(open(os.path.join(PRES, "brands", BRAND, "brand.json"), encoding="utf-8"))
except Exception:
    _BJ = {}
FONT = _BJ.get("fonts", {}).get("body", "Calibri")
TITLE_FONT = _BJ.get("fonts", {}).get("title", FONT)


def _font_files():
    """(regular, bold, factor): font files to measure text with. If the brand's font is not on this computer,
    measure with a Calibri-like font and scale by `factor` (Aptos runs about 9% wider than Calibri)."""
    import glob
    cal = [(r"C:\Windows\Fonts\calibri.ttf", r"C:\Windows\Fonts\calibrib.ttf"),
           ("/usr/share/fonts/truetype/crosextra/Carlito-Regular.ttf", "/usr/share/fonts/truetype/crosextra/Carlito-Bold.ttf"),
           ("/usr/share/fonts/truetype/liberation/LiberationSans-Regular.ttf", "/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf"),
           ("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf", "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"),
           (r"C:\Windows\Fonts\arial.ttf", r"C:\Windows\Fonts\arialbd.ttf")]
    if FONT == "Aptos":
        from PIL import ImageFont
        found = {}
        places = [os.path.join(os.environ.get("LOCALAPPDATA", ""), "Microsoft", "FontCache", "4", "CloudFonts", "Aptos", "*.ttf"),
                  r"C:\Windows\Fonts\aptos*.ttf", os.path.expanduser("~/Library/Fonts/Aptos*.ttf"),
                  "/usr/share/fonts/**/Aptos*.ttf", os.path.expanduser("~/.fonts/**/Aptos*.ttf")]
        for pat in places:
            for f in glob.glob(pat, recursive=True):
                try:
                    fam, style = ImageFont.truetype(f, 20).getname()
                except Exception:
                    continue
                if fam == "Aptos" and style in ("Regular", "Bold"):
                    found.setdefault(style, f)
        if len(found) == 2:
            return found["Regular"], found["Bold"], 1.0
    for reg, bold in cal:
        if os.path.exists(reg) and os.path.exists(bold):
            return reg, bold, (1.09 if FONT == "Aptos" else 1.0)
    return None, None, (1.09 if FONT == "Aptos" else 1.0)


try:
    from PIL import ImageFont
    _REG, _BOLD, _FACTOR = _font_files()
    if not _REG:
        raise OSError("no font file to measure with")
    _F = {False: _REG, True: _BOLD}
    _cache = {}

    def _width(s, pt, bold):
        k = (bold,)
        if k not in _cache:
            _cache[k] = ImageFont.truetype(_F[bold], 100)
        return _cache[k].getlength(s) * pt / 100 / 72 * _FACTOR
except Exception:  # no PIL or no font file: use an average letter width
    def _width(s, pt, bold):
        return len(s) * pt * (0.52 if bold else 0.49) / 72 * (1.09 if FONT == "Aptos" else 1.0)

BLUE, DARK, NAVY, MID, PALE, PALE2 = "005A84", "004568", "002E47", "5AABCF", "E5F2F8", "B3D7EB"
GREY, LGREY, MIST, SLATE = "717074", "D9D8DA", "E8EFF4", "9AAEBB"
RED, RTINT, INK, WHITE = "EE3224", "FDE8E6", "1E1C1F", "FFFFFF"
GAP = "To confirm"
L, R_, TOP, BOT = 0.29, 13.12, 1.10, 6.88      # content area in inches, measured from the template title line and footer
W = R_ - L
TITLE_PT = 22      # measured band is 20 to 26 pt; two lines must fit above the title line
TITLE_W = 10.2     # inches of title width before the logo

STATE = {"gaps": [], "warn": [], "slide": 0, "title": ""}


def rgb(h):
    return RGBColor.from_string(h)


def gap(v, what=""):
    """Returns printable text. None becomes To confirm and is logged."""
    if v is None or (isinstance(v, str) and v.strip().lower() in ("", "to confirm", "tbc", "n/a")):
        STATE["gaps"].append(f"Slide {STATE['slide']} ({STATE['title'][:50]}): {what or 'value'}")
        return GAP
    return str(v)


# ---------- text ----------
def lines_needed(text, pt, bold, width):
    n = 0
    for para in str(text).split("\n"):
        cur, c = "", 1
        for w in para.split(" "):
            t = (cur + " " + w).strip()
            if _width(t, pt, bold) <= width:
                cur = t
            else:
                if cur:
                    c += 1
                cur = w
        n += c
    return n


def fit_pt(paras, width, height, want, floor=10):
    """Largest size from want down to floor where paras fit. paras: list of (text, rel_size, bold)."""
    if FONT == "Aptos" and floor < want:      # Aptos runs 4 to 8% wider than Calibri and has taller small letters: it may be set up to
        floor = max(min(floor, 11), floor * 0.92)      # 8% smaller, never under 11 pt, so the same words fit the same box
    pt = want
    while pt >= floor:
        h = sum(lines_needed(t, pt * r, b, width) * pt * r * 1.2 / 72 + 0.03 for t, r, b, *_ in paras)
        if h <= height:
            return pt
        pt -= 0.5
    return None


def fill_tf(tf, paras, pt, color, align, bold_all=False):
    tf.word_wrap = True
    first = True
    for item in paras:
        t, r, b = item[:3]
        c = item[3] if len(item) > 3 else color
        p = tf.paragraphs[0] if first else tf.add_paragraph()
        first = False
        p.alignment = align
        run = p.add_run()
        run.text = str(t)
        f = run.font
        f.name, f.size, f.bold = FONT, Pt(pt * r), bool(b or bold_all)
        f.color.rgb = rgb(c if t != GAP else RED)


def norm(paras, size_bold=False):
    if isinstance(paras, (str, int, float)):
        paras = [str(paras)]
    out = []
    for p in paras:
        if isinstance(p, (list, tuple)):
            out.append(tuple(p) if len(p) >= 3 else (p[0], p[1] if len(p) > 1 else 1, False))
        else:
            out.append((str(p), 1, size_bold))
    return out


def text(s, x, y, w, h, paras, pt=12, color=INK, align=PP_ALIGN.LEFT, anchor=MSO_ANCHOR.TOP, bold=False, floor=10, inset=0.04):
    paras = norm(paras, bold)
    tb = s.shapes.add_textbox(Inches(x), Inches(y), Inches(w), Inches(h))
    tf = tb.text_frame
    tf.margin_left = tf.margin_right = Inches(inset)
    tf.margin_top = tf.margin_bottom = Inches(0.02)
    tf.vertical_anchor = anchor
    use = fit_pt(paras, w - 2 * inset, h - 0.04, pt, pt)     # never shrink to fit: the layout must make room
    if use is None:
        use = pt
        STATE["warn"].append(f"FIT slide {STATE['slide']}: text too long for its box at {pt:g} pt (fix the layout, "
                             f"never shrink the type): {paras[0][0][:50]}")
    fill_tf(tf, paras, use, color, align)
    return tb


def shape(s, kind, x, y, w, h, fill=None, line=None, lw=1.0, dash=False):
    sh = s.shapes.add_shape(kind, Inches(x), Inches(y), Inches(w), Inches(h))
    sh.shadow.inherit = False
    if fill:
        sh.fill.solid()
        sh.fill.fore_color.rgb = rgb(fill)
    else:
        sh.fill.background()
    if line:
        sh.line.color.rgb = rgb(line)
        sh.line.width = Pt(lw)
        if dash:
            sh.line.dash_style = MSO_LINE.DASH
    else:
        sh.line.fill.background()
    return sh


def box(s, x, y, w, h, fill=None, line=None, lw=1.0, dash=False, paras=None, pt=13, color=INK, align=PP_ALIGN.CENTER,
        anchor=MSO_ANCHOR.MIDDLE, kind=MSO_SHAPE.RECTANGLE, inset=0.07, bold=False, floor=10):
    sh = shape(s, kind, x, y, w, h, fill, line, lw, dash)
    if paras is not None:
        paras = norm(paras, bold)
        tf = sh.text_frame
        tf.margin_left = tf.margin_right = Inches(inset)
        tf.margin_top = tf.margin_bottom = Inches(0.03)
        tf.vertical_anchor = anchor
        use = fit_pt(paras, w - 2 * inset, h - 0.08, pt, floor)
        if use is None:
            use = floor
            STATE["warn"].append(f"FIT slide {STATE['slide']}: text too long for its shape: {paras[0][0][:50]}")
        fill_tf(tf, paras, use, color, align)
    return sh


def turn_vertical(c):
    """python-pptx elbows leave sideways. Rotate the shape so a top or bottom link leaves up or down."""
    x1, y1, x2, y2 = c.begin_x, c.begin_y, c.end_x, c.end_y
    w, h = abs(x2 - x1), abs(y2 - y1)
    if w == 0 or h == 0:
        return
    xf = c._element.spPr.find(qn("a:xfrm"))
    for k in ("flipH", "flipV"):
        xf.attrib.pop(k, None)
    down = y2 > y1
    right = x2 > x1
    xf.set("rot", "5400000" if down else "16200000")
    if right == down:
        xf.set("flipV", "1")
    cx, cy = (x1 + x2) // 2, (y1 + y2) // 2
    xf.find(qn("a:off")).set("x", str(cx - h // 2))
    xf.find(qn("a:off")).set("y", str(cy - w // 2))
    xf.find(qn("a:ext")).set("cx", str(h))
    xf.find(qn("a:ext")).set("cy", str(w))


def link(s, a, b, ai=3, bi=1, color=GREY, lw=1.25, elbow=True, arrow=True, dash=False):
    """Native connector glued to two shapes. Site index on a rectangle: 0 top, 1 left, 2 bottom, 3 right."""
    c = s.shapes.add_connector(MSO_CONNECTOR.ELBOW if elbow else MSO_CONNECTOR.STRAIGHT, 0, 0, 0, 0)
    c.begin_connect(a, ai)
    c.end_connect(b, bi)
    c.line.color.rgb = rgb(color)
    c.line.width = Pt(lw)
    if elbow and ai in (0, 2) and bi in (0, 2):
        turn_vertical(c)
    if dash:
        c.line.dash_style = MSO_LINE.DASH
    if arrow:
        ln = c.line._get_or_add_ln()
        t = etree.SubElement(ln, qn("a:tailEnd"))
        t.set("type", "triangle")
    return c


# ---------- native chart and table ----------
def chart(s, spec, x, y, w, h, plot=None):
    kinds = {"column": XL_CHART_TYPE.COLUMN_CLUSTERED, "bar": XL_CHART_TYPE.BAR_CLUSTERED, "stacked_column": XL_CHART_TYPE.COLUMN_STACKED,
             "stacked_bar": XL_CHART_TYPE.BAR_STACKED, "line": XL_CHART_TYPE.LINE_MARKERS, "doughnut": XL_CHART_TYPE.DOUGHNUT}
    cd = CategoryChartData(number_format=spec.get("number_format", "General"))
    cd.categories = spec["categories"]
    for se in spec["series"]:
        cd.add_series(se["name"], se["values"])
    gf = s.shapes.add_chart(kinds[spec.get("kind", "column")], Inches(x), Inches(y), Inches(w), Inches(h), cd)
    ch = gf.chart
    ch.font.name, ch.font.size = FONT, Pt(spec.get("font", 12))
    ch.font.color.rgb = rgb(INK)
    ch.has_title = False
    ch.has_legend = bool(spec.get("legend")) or len(spec["series"]) > 1 and spec.get("legend") is not False
    if ch.has_legend:
        ch.legend.position = XL_LEGEND_POSITION.TOP
        ch.legend.include_in_layout = False
    pl = ch.plots[0]
    kind = spec.get("kind", "column")
    if kind != "doughnut":
        va, ca = ch.value_axis, ch.category_axis
        va.has_major_gridlines = False
        va.visible = False
        if spec.get("axis_min") is not None:
            va.minimum_scale = spec["axis_min"]
        if spec.get("axis_max") is not None:
            va.maximum_scale = spec["axis_max"]
        ca.format.line.color.rgb = rgb(LGREY)
        ca.major_tick_mark = XL_TICK_MARK.NONE
        ca.tick_label_position = XL_TICK_LABEL_POSITION.LOW
        if spec.get("hide_categories"):
            ca.tick_label_position = XL_TICK_LABEL_POSITION.NONE
    if kind in ("column", "bar", "stacked_column", "stacked_bar"):
        pl.gap_width = spec.get("gap", 55)
        if kind.startswith("stacked"):
            pl.overlap = 100
    cols = spec.get("colors") or ([BLUE] if len(spec["series"]) == 1 else [BLUE, MID, PALE2, SLATE, GREY, DARK])
    for i, se in enumerate(pl.series):
        c = cols[i % len(cols)]
        if kind == "line":
            se.format.line.color.rgb = rgb(c)
            se.format.line.width = Pt(2.5)
            se.smooth = False
            se.marker.format.fill.solid()
            se.marker.format.fill.fore_color.rgb = rgb(c)
        elif c == "none":
            se.format.fill.background()
            se.format.line.fill.background()
        elif kind != "doughnut":
            se.format.fill.solid()
            se.format.fill.fore_color.rgb = rgb(c)
            se.invert_if_negative = False
    for idx, c in (spec.get("point_colors") or {}).items():
        paint_point(pl.series[0], int(idx), c)
    if spec.get("labels", True):
        pl.has_data_labels = True
        dl = pl.data_labels
        dl.number_format = spec.get("number_format", "General")
        dl.number_format_is_linked = False
        dl.show_value = True
        dl.font.size = Pt(spec.get("font", 12))
        dl.font.name = FONT
        dl.font.bold = True
        if kind in ("column", "bar"):
            dl.position = XL_LABEL_POSITION.OUTSIDE_END
        elif kind == "line":
            dl.position = XL_LABEL_POSITION.ABOVE
    if spec.get("labels", True) and kind.startswith("stacked"):
        for i, se in enumerate(pl.series):
            c = cols[i % len(cols)]
            d = se.data_labels
            d.show_value = True
            d.number_format = spec.get("number_format", "General")
            d.number_format_is_linked = False
            d.font.size = Pt(spec.get("font", 12))
            d.font.bold = True
            d.font.color.rgb = rgb(WHITE if c in (BLUE, DARK, NAVY, GREY, RED) else INK)
    if plot:
        set_plot(ch, *plot)
    return ch


def paint_point(series, i, color):
    """Colour one bar. invertIfNegative off, or PowerPoint paints negative bars white."""
    p = series.points[i]
    p.format.fill.solid()
    p.format.fill.fore_color.rgb = rgb(color)
    dpt = [d for d in series._element.findall(qn("c:dPt")) if d.find(qn("c:idx")).get("val") == str(i)][0]
    inv = dpt.find(qn("c:invertIfNegative"))
    if inv is None:
        inv = etree.Element(qn("c:invertIfNegative"))
        dpt.insert(1, inv)
    inv.set("val", "0")


def set_plot(ch, px, py, pw, ph):
    """Fix the inner plot area as fractions of the chart, so drawn notes can line up with the bars."""
    pa = ch._chartSpace.find(qn("c:chart")).find(qn("c:plotArea"))
    old = pa.find(qn("c:layout"))
    if old is not None:
        pa.remove(old)
    lay = etree.Element(qn("c:layout"))
    ml = etree.SubElement(lay, qn("c:manualLayout"))
    for tag, val in (("layoutTarget", "inner"), ("xMode", "edge"), ("yMode", "edge"), ("x", px), ("y", py), ("w", pw), ("h", ph)):
        etree.SubElement(ml, qn("c:" + tag)).set("val", str(val))
    pa.insert(0, lay)


def table(s, rows, x, y, w, h, col_w=None, pt=13, header=True, fills=None, aligns=None, bold_first=False, head_h=None):
    nr, nc = len(rows), len(rows[0])
    gf = s.shapes.add_table(nr, nc, Inches(x), Inches(y), Inches(w), Inches(h))
    t = gf.table
    tbl = t._tbl
    style = tbl.tblPr.find(qn("a:tableStyleId"))
    if style is not None:
        style.text = "{2D5ABB26-0587-4C30-8999-92F81FD0307C}"   # no style, no grid
    tbl.tblPr.set("firstRow", "0")
    tbl.tblPr.set("bandRow", "0")
    if col_w:
        for i, cw in enumerate(col_w):
            t.columns[i].width = Inches(cw)
    for r in range(nr):
        t.rows[r].height = Inches(h / nr if not head_h else (head_h if r == 0 else (h - head_h) / (nr - 1)))
        for c in range(nc):
            cell = t.cell(r, c)
            cell.margin_left = cell.margin_right = Inches(0.12)
            cell.margin_top = cell.margin_bottom = Inches(0.02)
            cell.vertical_anchor = MSO_ANCHOR.MIDDLE
            tf = cell.text_frame
            tf.word_wrap = True
            p = tf.paragraphs[0]
            run = p.add_run()
            run.text = str(rows[r][c])
            f = run.font
            f.name, f.size = FONT, Pt(pt)
            head = header and r == 0
            f.bold = head or (bold_first and c == 0)
            f.color.rgb = rgb(WHITE if head else (RED if rows[r][c] == GAP else INK))
            p.alignment = (aligns[c] if aligns else (PP_ALIGN.LEFT if c == 0 else PP_ALIGN.CENTER))
            fill = BLUE if head else (fills[r][c] if fills and fills[r][c] else None)
            if fill:
                cell.fill.solid()
                cell.fill.fore_color.rgb = rgb(fill)
                if not head and fill in (BLUE, DARK, NAVY, GREY):
                    f.color.rgb = rgb(WHITE)
            else:
                cell.fill.background()
    return t


def band(s, msg, y=None, h=0.46):
    """Closing band: the so-what across the foot of the slide."""
    y = y if y is not None else BOT - h
    box(s, L, y, W, h, fill=BLUE, paras=msg, pt=15, color=WHITE, align=PP_ALIGN.LEFT, inset=0.16, bold=True)
    return y


def stat(s, x, y, w, h, value, label, vcolor=BLUE, lcolor=GREY, vpt=30, what="", align=PP_ALIGN.LEFT):
    v = gap(value, what or label)
    hv = h * 0.58
    text(s, x, y, w, hv, [(v, 1, True)], pt=vpt if v != GAP else min(vpt, 20), color=vcolor, anchor=MSO_ANCHOR.BOTTOM, align=align, floor=14)
    text(s, x, y + hv, w, h - hv, label, pt=13, color=lcolor, align=align)


# ---------- slide structures ----------
def fact_bands(s, d):
    bands = d["bands"]
    n = len(bands)
    g = 0.14
    bh = (BOT - TOP - g * (n - 1)) / n
    for i, b in enumerate(bands):
        y = TOP + i * (bh + g)
        box(s, L, y, W, bh, line=BLUE, lw=1.25)
        box(s, L, y, 2.15, bh, fill=BLUE, paras=b["label"], pt=17, color=WHITE, bold=True)
        cw = 6.0 if b.get("chart") else 10.2
        facts = b["facts"]
        half = math.ceil(len(facts) / 2)
        for k, col in enumerate((facts[:half], facts[half:])):
            if col:
                text(s, L + 2.3 + k * (cw / 2 + 0.05), y + 0.08, cw / 2, bh - 0.16, ["• " + gap(f, b["label"]) for f in col], pt=17, anchor=MSO_ANCHOR.MIDDLE)
        if b.get("chart"):
            c = dict(b["chart"], font=11)
            chart(s, c, R_ - 4.2, y + 0.04, 4.15, bh - 0.08)


def kpi_wall(s, d):
    px = L + W * 0.34
    text(s, L, TOP + 0.1, W * 0.31, 2.9, [(d["statement"], 1, True)], pt=30, color=BLUE, floor=20)
    if d.get("sub"):
        text(s, L, TOP + 3.1, W * 0.31, 2.2, d["sub"], pt=15, color=GREY)
    box(s, px, TOP, R_ - px, BOT - TOP, fill=NAVY)
    tiles = d["tiles"]
    cols = 3
    rows = math.ceil(len(tiles) / cols)
    g = 0.14
    tw = (R_ - px - g * (cols + 1)) / cols
    th = (BOT - TOP - g * (rows + 1)) / rows
    for i, t in enumerate(tiles):
        x = px + g + (i % cols) * (tw + g)
        y = TOP + g + (i // cols) * (th + g)
        lit = t.get("lit")
        box(s, x, y, tw, th, fill=WHITE if lit else BLUE)
        stat(s, x + 0.12, y + 0.08, tw - 0.24, th - 0.16, t["value"], t["label"], vcolor=BLUE if lit else WHITE, lcolor=INK if lit else PALE, vpt=30)


def chevron_results(s, d):
    ins, res = d["inputs"], d["results"]
    fw = W * 0.66
    pent = box(s, L, TOP, fw, BOT - TOP, line=BLUE, lw=1.5, kind=MSO_SHAPE.PENTAGON)
    pent.adjustments[0] = 0.09
    cw = (fw - 0.9) / len(ins)
    for i, t in enumerate(ins):
        x = L + 0.15 + i * cw
        box(s, x + cw / 2 - 0.55, TOP + 0.4, 1.1, 1.1, fill=BLUE, kind=MSO_SHAPE.OVAL, paras=str(i + 1), pt=30, color=WHITE, bold=True)
        text(s, x, TOP + 1.65, cw - 0.14, 0.95, [(t["title"], 1, True)], pt=21, color=BLUE, align=PP_ALIGN.CENTER, anchor=MSO_ANCHOR.MIDDLE)
        text(s, x, TOP + 2.65, cw - 0.14, BOT - TOP - 2.8, t["text"], pt=18, align=PP_ALIGN.CENTER)
    rx = L + fw + 0.28
    rw = R_ - rx
    g = 0.14
    rh = (BOT - TOP - g * (len(res) - 1)) / len(res)
    for i, t in enumerate(res):
        y = TOP + i * (rh + g)
        box(s, rx, y, rw, rh, fill=PALE, line=BLUE, lw=1)
        stat(s, rx + 0.14, y + 0.06, rw - 0.28, rh - 0.12, t["value"], t["label"], vpt=26)


def zoom_column(s, d):
    segs = d["segments"]
    total = sum(x["value"] for x in segs)
    focus = d["focus"]
    cx, cy, cw, chh = L, TOP + 0.36, 3.2, BOT - TOP - 0.42
    dx = L + 4.75
    dw = R_ - dx
    py, ph = 0.03, 0.92
    px, pw = 0.10, 0.50
    # stack runs bottom up in series order
    acc = 0
    lo = hi = 0
    for x in segs:
        if x["name"] == focus:
            lo, hi = acc, acc + x["value"]
        acc += x["value"]
    plot_top = cy + chh * py
    plot_h = chh * ph
    y_hi = plot_top + plot_h * (1 - hi / total)
    y_lo = plot_top + plot_h * (1 - lo / total)
    bar_right = cx + cw * (px + pw) - cw * pw * 0.12
    fb = s.shapes.build_freeform(Inches(bar_right), Inches(y_hi))
    fb.add_line_segments([(Inches(dx), Inches(TOP + 0.36)), (Inches(dx), Inches(BOT - 0.06)), (Inches(bar_right), Inches(y_lo))], close=True)
    w = fb.convert_to_shape()
    w.shadow.inherit = False
    w.fill.solid()
    w.fill.fore_color.rgb = rgb(PALE)
    w.line.fill.background()
    text(s, L, TOP, cw + 0.6, 0.34, [(d["total_title"], 1, True)], pt=15, color=BLUE)
    text(s, dx, TOP, dw, 0.34, [(d["detail_title"], 1, True)], pt=15, color=BLUE)
    colors = [RED if x["name"] == focus else c for x, c in zip(segs, [BLUE, MID, PALE2, SLATE, GREY, DARK])]
    spec = dict(kind="stacked_column", categories=[d.get("total_label", "Total")], series=[{"name": x["name"], "values": [x["value"]]} for x in segs],
                colors=colors, legend=False, gap=25, number_format=d.get("number_format", "0.0"), axis_min=0, axis_max=total, hide_categories=True, labels=True, font=11)
    ch = chart(s, spec, cx, cy, cw, chh, plot=(px, py, pw, ph))
    for i, se in enumerate(ch.plots[0].series):
        se.data_labels.show_series_name = False
        se.data_labels.show_value = True
        se.data_labels.font.color.rgb = rgb(WHITE if colors[i] in (BLUE, RED, GREY, DARK) else INK)
        se.data_labels.font.size = Pt(11)
        se.data_labels.font.bold = True
    acc = 0
    for x in segs:
        ym = plot_top + plot_h * (1 - (acc + x["value"] / 2) / total)
        acc += x["value"]
        text(s, cx + cw * (px + pw) - 0.1, ym - 0.14, 1.3, 0.28, [(x["name"], 1, x["name"] == focus)], pt=12, color=RED if x["name"] == focus else INK, anchor=MSO_ANCHOR.MIDDLE)
    det = dict(d["detail"], font=13)
    chart(s, det, dx + 0.12, TOP + 0.42, dw - 0.2, BOT - TOP - 1.1 if d.get("note") else BOT - TOP - 0.5)
    if d.get("note"):
        text(s, dx + 0.14, BOT - 0.62, dw - 0.3, 0.54, [(d["note"], 1, True)], pt=14, color=BLUE, anchor=MSO_ANCHOR.MIDDLE)


def statement_chart(s, d):
    pw = W * 0.34
    has_band = bool(d.get("band"))
    bot = BOT - (0.56 if has_band else 0)
    box(s, L, TOP, pw, bot - TOP, fill=BLUE)
    text(s, L + 0.22, TOP + 0.2, pw - 0.44, 2.6, [(d["statement"], 1, True)], pt=26, color=WHITE, floor=18)
    st = d.get("stats", [])
    for i, t in enumerate(st):
        y = TOP + 2.85 + i * 1.04
        stat(s, L + 0.22, y, pw - 0.44, 1.0, t["value"], t["label"], vcolor=WHITE, lcolor=PALE, vpt=28)
    x = L + pw + 0.25
    if d.get("chart_title"):
        text(s, x, TOP, R_ - x, 0.34, [(d["chart_title"], 1, True)], pt=15, color=BLUE)
    chart(s, dict(d["chart"], font=13), x, TOP + 0.36, R_ - x, bot - TOP - 0.38)
    if has_band:
        band(s, d["band"])


def proof_cards(s, d):
    cards = d["cards"]
    n = len(cards)
    g = 0.2
    cw = (W - g * (n - 1)) / n
    bot = BOT - (0.56 if d.get("band") else 0)
    for i, c in enumerate(cards):
        x = L + i * (cw + g)
        box(s, x, TOP, cw, 0.46, fill=BLUE, paras=c["kicker"], pt=15, color=WHITE, bold=True)
        box(s, x, TOP + 0.46, cw, bot - TOP - 0.46, fill=WHITE, line=BLUE, lw=1)
        stat(s, x + 0.16, TOP + 0.54, cw - 0.32, 1.38, c["value"], c["label"], vpt=38)
        if c.get("chart"):
            chart(s, dict(c["chart"], font=11, legend=False), x + 0.1, TOP + 1.95, cw - 0.2, bot - TOP - 2.05)
        else:
            text(s, x + 0.16, TOP + 2.0, cw - 0.32, bot - TOP - 2.1, c.get("text", ""), pt=20, anchor=MSO_ANCHOR.MIDDLE)
    if d.get("band"):
        band(s, d["band"])


def kpi_strip_chart(s, d):
    k = d["kpis"]
    n = len(k)
    g = 0.12
    cw = (W - g * (n - 1)) / n
    for i, t in enumerate(k):
        x = L + i * (cw + g)
        box(s, x, TOP, cw, 1.12, fill=PALE)
        stat(s, x + 0.12, TOP + 0.04, cw - 0.24, 1.04, t["value"], t["label"], vpt=26)
    y = TOP + 1.2
    bot = BOT - (0.56 if d.get("band") else 0)
    chart(s, dict(d["chart"], font=13), L, y, W, bot - y)
    if d.get("band"):
        band(s, d["band"])


def bridge_notes(s, d):
    steps = d["steps"]
    run = 0
    cats, base, pos, neg, spans = [], [], [], [], []
    for st in steps:
        kind = st.get("kind", "delta")
        if kind == "total":
            a, b = 0, st["value"] if st.get("value") is not None else run
            run = b
        else:
            a, b = run, run + st["value"]
            run = b
        lo, hi = min(a, b), max(a, b)
        cats.append(st["name"])
        spans.append((lo, hi, st, kind))
        if lo >= 0:
            base.append(lo); pos.append(hi - lo); neg.append(0)
        elif hi <= 0:
            base.append(hi); pos.append(0); neg.append(lo - hi)
        else:
            base.append(0); pos.append(hi); neg.append(lo)
    ymax = max(x[1] for x in spans)
    ymin = min(x[0] for x in spans)
    pad = (ymax - ymin) * 0.12
    amin, amax = (ymin - pad if ymin < 0 else 0), ymax + pad
    cw = W * 0.66
    y0, hh = TOP + 0.02, BOT - TOP - 0.04
    px, py, pw, ph = 0.02, 0.03, 0.96, 0.84
    spec = dict(kind="stacked_column", categories=cats, series=[{"name": "Base", "values": base}, {"name": "Up", "values": pos}, {"name": "Down", "values": neg}],
                colors=["none", BLUE, BLUE], legend=False, labels=False, gap=45, axis_min=amin, axis_max=amax, font=12, number_format="0.0")
    ch = chart(s, spec, L, y0, cw, hh, plot=(px, py, pw, ph))
    plot = ch.plots[0]
    for i, (lo, hi, st, kind) in enumerate(spans):
        col = BLUE if kind == "total" and hi > 0 else (RED if (kind == "total" and lo < 0) else (RED if st.get("value", 0) < 0 else MID))
        col = st.get("color", col)
        for k in (1, 2):
            paint_point(plot.series[k], i, col)
        n = len(spans)
        slot = cw * pw / n
        lx = L + cw * px + slot * i
        yy = y0 + hh * py + hh * ph * (1 - (hi - amin) / (amax - amin))
        val = st.get("value") if kind != "total" or st.get("value") is not None else (lo if lo < 0 else hi)
        val = val if val is not None else (lo if lo < 0 else hi)
        text(s, lx, yy - 0.3, slot, 0.28, [(st.get("label") or f"{val:+.1f}" if kind != "total" else (st.get("label") or f"{val:.1f}"), 1, True)], pt=14, color=INK, align=PP_ALIGN.CENTER, anchor=MSO_ANCHOR.BOTTOM)
    x = L + cw + 0.25
    box(s, x, TOP, R_ - x, BOT - TOP, fill=PALE)
    text(s, x + 0.18, TOP + 0.12, R_ - x - 0.36, 0.4, [(d.get("notes_title", "What it means"), 1, True)], pt=17, color=BLUE)
    ns = d["notes"]
    nh = (BOT - TOP - 0.7) / len(ns)
    for i, t in enumerate(ns):
        y = TOP + 0.6 + i * nh
        box(s, x + 0.18, y + 0.04, 0.32, 0.32, fill=RED, kind=MSO_SHAPE.OVAL, paras=str(i + 1), pt=12, color=WHITE, bold=True, inset=0)
        text(s, x + 0.58, y, R_ - x - 0.74, nh - 0.05, t, pt=14)


def heat_verdict(s, d):
    pw = W * 0.28
    tw = W - pw - 0.25
    rows, cols, grid, base = d["rows"], d["cols"], d["grid"], d.get("base")
    suffix = d.get("suffix", "")
    flat = [v for r in grid for v in r]
    lo, hi = min(flat), max(flat)

    def tint(v):
        if v >= 0:
            return BLUE if v >= hi * 0.6 else (PALE2 if v >= hi * 0.25 else PALE)
        return "F4746A" if v <= lo * 0.6 else ("F9B1AA" if v <= lo * 0.25 else RTINT)
    text(s, L + 1.5, TOP, tw - 1.5, 0.32, [(d["col_label"], 1, True)], pt=14, color=BLUE, align=PP_ALIGN.CENTER)
    tbl = [[d["row_label"]] + cols]
    fills = [[None] * (len(cols) + 1)]
    for r, gr in zip(rows, grid):
        tbl.append([r] + [f"{v:.1f}{suffix}" for v in gr])
        fills.append([None] + [tint(v) for v in gr])
    ty = TOP + 0.34
    th = BOT - ty - 0.06
    table(s, tbl, L, ty, tw, th, col_w=[1.5] + [(tw - 1.5) / len(cols)] * len(cols), pt=15, fills=fills, bold_first=True)
    if base:
        rh = th / len(tbl)
        cwid = (tw - 1.5) / len(cols)
        sh = shape(s, MSO_SHAPE.OVAL, L + 1.5 + cwid * base[1] + 0.06, ty + rh * (base[0] + 1) + 0.04, cwid - 0.12, rh - 0.08, None, RED, 2.5)
        sh.name = "Focus ring"
    x = L + tw + 0.25
    box(s, x, TOP, R_ - x, BOT - TOP, fill=NAVY)
    text(s, x + 0.2, TOP + 0.16, R_ - x - 0.4, 1.5, [(d["verdict_title"], 1, True)], pt=22, color=WHITE, floor=16)
    text(s, x + 0.2, TOP + 1.75, R_ - x - 0.4, BOT - TOP - 1.9, ["• " + v for v in d["verdict"]], pt=20, color=PALE2, anchor=MSO_ANCHOR.MIDDLE)


def scenario_panels(s, d):
    ps = d["panels"]
    g = 0.18
    cw = (W - g * (len(ps) - 1)) / len(ps)
    bot = BOT - (0.56 if d.get("band") else 0)
    for i, p in enumerate(ps):
        x = L + i * (cw + g)
        lit = p.get("lit")
        box(s, x, TOP, cw, bot - TOP, fill=PALE if lit else WHITE, line=BLUE if lit else LGREY, lw=1.5 if lit else 1)
        text(s, x + 0.16, TOP + 0.1, cw - (1.3 if "chance" in p else 0.32), 0.72, [(p["name"], 1, True)], pt=19, color=BLUE, anchor=MSO_ANCHOR.MIDDLE)
        if "chance" in p:
            ch_ = gap(p.get("chance"), f"chance of case {p['name']}")
            box(s, x + cw - 1.08, TOP + 0.1, 0.96, 0.96, fill=WHITE if ch_ == GAP else RED, line=RED, lw=1.25, dash=ch_ == GAP, kind=MSO_SHAPE.OVAL,
                paras=[(ch_, 1, True)], pt=16 if ch_ != GAP else 11, color=WHITE, inset=0.02)
        stat(s, x + 0.16, TOP + 1.1, cw - 0.32, 1.3, p["value"], p["label"], vpt=36)
        yy = TOP + 2.5
        if p.get("chart"):
            chart(s, dict(p["chart"], font=11, legend=False), x + 0.1, yy, cw - 0.2, bot - yy - 0.08)
        else:
            text(s, x + 0.16, yy, cw - 0.32, bot - yy - 0.1, ["• " + t for t in p.get("points", [])], pt=20, anchor=MSO_ANCHOR.MIDDLE)
    if d.get("band"):
        band(s, d["band"])


def rising_stairs(s, d):
    st = d["steps"]
    n = len(st)
    bot = BOT - (0.56 if d.get("band") else 0)
    cw = W / n
    full = bot - TOP
    low = full * 0.42
    for i, t in enumerate(st):
        h = low + (full - low) * i / max(1, n - 1)
        x = L + i * cw
        y = bot - h
        lit = t.get("lit")
        fill = RED if lit else [PALE, PALE2, MID, BLUE, DARK, NAVY][min(i, 5)]
        dark = fill in (BLUE, DARK, NAVY, RED)
        box(s, x, y, cw - 0.05, h, fill=fill)
        fg = WHITE if dark else INK
        text(s, x + 0.12, y + 0.08, cw - 0.3, 0.4, [(t["name"], 1, True)], pt=15, color=fg)
        v = gap(t.get("value"), t["name"])
        text(s, x + 0.12, y + 0.46, cw - 0.3, 0.62, [(v, 1, True)], pt=28, color=fg if v != GAP else RED, floor=16, anchor=MSO_ANCHOR.MIDDLE)
        text(s, x + 0.12, y + 1.08, cw - 0.3, h - 1.16, t.get("text", ""), pt=14, color=fg)
    if d.get("band"):
        band(s, d["band"])


def option_columns(s, d):
    opts = d["options"]
    rl = d["row_labels"]
    lw = 2.4
    n = len(opts)
    cw = (W - lw) / n
    top = TOP + 0.3
    bot = BOT - (0.56 if d.get("band") else 0.1)
    rows = [[""] + [o["name"] for o in opts]]
    for i, r in enumerate(rl):
        rows.append([r] + [gap(o["values"][i], f"{o['name']}: {r}") for o in opts])
    hh = 0.5
    table(s, rows, L, top, W, bot - top, col_w=[lw] + [cw] * n, pt=16, bold_first=True, head_h=hh)
    hair = (bot - top - hh) / (len(rows) - 1)
    for i in range(1, len(rows)):
        y = top + hh + hair * (i - 1)
        ln = s.shapes.add_connector(MSO_CONNECTOR.STRAIGHT, Inches(L), Inches(y), Inches(R_), Inches(y))
        ln.line.color.rgb = rgb(LGREY)
        ln.line.width = Pt(0.75)
    for i, o in enumerate(opts):
        if o.get("recommended"):
            x = L + lw + i * cw
            box(s, x + 0.03, top - 0.08, cw - 0.06, bot - top + 0.14, line=RED, lw=2.25, dash=True)
            box(s, x + cw / 2 - 0.85, top - 0.36, 1.7, 0.3, fill=RED, paras=d.get("flag", "Our pick"), pt=13, color=WHITE, bold=True)
    if d.get("band"):
        band(s, d["band"])


def driver_tree(s, d):
    rt = d["root"]
    br = d["branches"]
    cols = d["columns"]
    leaves = [(b, l) for b in br for l in b["leaves"]]
    n = len(leaves)
    y0 = TOP + 0.34
    rh = (BOT - y0) / n
    lx = 4.15
    cxs = [lx + 2.75 + k * ((R_ - lx - 2.75) / len(cols)) for k in range(len(cols))]
    for x, c in zip(cxs, cols):
        text(s, x, TOP, (R_ - lx - 2.75) / len(cols), 0.3, c, pt=12, color=GREY)
    text(s, lx + 0.06, TOP, 2.6, 0.3, d.get("leaf_label", "Driver"), pt=12, color=GREY)
    rows, i = {}, 0
    for b in br:
        ys = []
        for l in b["leaves"]:
            ys.append(y0 + i * rh)
            i += 1
        rows[b["name"]] = (ys[0], ys[-1] + rh)
    hotb = [b for b in br if b.get("hot")]
    for b in hotb:
        a, c = rows[b["name"]]
        box(s, lx, a, R_ - lx, c - a, fill=PALE)
    root_y = (y0 + BOT) / 2
    root = box(s, L, root_y - 0.72, 1.6, 1.44, fill=BLUE, paras=[(rt["name"], 1, True), (gap(rt.get("value"), rt["name"]), 1.5, True)], pt=14, color=WHITE)
    i = 0
    maxv = max(abs(l.get("bar", 0) or 0) for _, l in leaves) or 1
    for b in br:
        a, c = rows[b["name"]]
        m = (a + c) / 2
        hot = b.get("hot")
        node = box(s, 2.3, m - 0.36, 1.6, 0.72, fill=PALE if hot else WHITE, line=BLUE if hot else SLATE, lw=1.5 if hot else 1,
                   paras=[(b["name"], 1, True), (gap(b.get("value"), b["name"]), 1, False, RED if hot else GREY)], pt=13, align=PP_ALIGN.LEFT, color=BLUE if hot else INK)
        link(s, root, node, 3, 1, color=BLUE if hot else SLATE, lw=2 if hot else 1, arrow=False)
        for l in b["leaves"]:
            y = y0 + i * rh
            i += 1
            lf = text(s, lx + 0.06, y, 2.65, rh, [(l["name"], 1, bool(hot))], pt=14, color=BLUE if hot else INK, anchor=MSO_ANCHOR.MIDDLE)
            link(s, node, lf, 3, 1, color=BLUE if hot else SLATE, lw=2 if hot else 1, arrow=False)
            cw = (R_ - lx - 2.75) / len(cols)
            for k, v in enumerate(l["cells"]):
                if isinstance(v, dict) and "bar" in v:
                    bw = (cw - 0.62) * abs(v["bar"]) / max(abs(c2["cells"][k]["bar"]) for _, c2 in leaves)
                    box(s, cxs[k], y + rh / 2 - 0.1, max(bw, 0.03), 0.2, fill=RED if hot else SLATE)
                    text(s, cxs[k] + max(bw, 0.03) + 0.03, y, 0.6, rh, [(v["label"], 1, bool(hot))], pt=13, color=RED if hot else GREY, anchor=MSO_ANCHOR.MIDDLE)
                else:
                    text(s, cxs[k], y, cw, rh, gap(v, l["name"]), pt=13, anchor=MSO_ANCHOR.MIDDLE)
            if i < n:
                ln = s.shapes.add_connector(MSO_CONNECTOR.STRAIGHT, Inches(lx), Inches(y + rh), Inches(R_), Inches(y + rh))
                ln.line.color.rgb = rgb(LGREY)
                ln.line.width = Pt(0.5)


def deal_structure(s, d):
    pw = W * 0.31 if d.get("panel") else 0
    aw = W - pw - (0.25 if pw else 0)
    tiers = d["tiers"]
    g = 0.1
    th = (BOT - TOP - g * (len(tiers) - 1)) / len(tiers)
    shapes = {}
    for i, t in enumerate(tiers):
        y = TOP + i * (th + g)
        box(s, L, y, aw, th, fill="F4F7F9", line=LGREY, lw=0.75)
        text(s, L + 0.1, y + 0.06, 1.2, 0.34, [(t["label"], 1, True)], pt=13)
        ns = t["nodes"]
        slot = (aw - 1.3) / len(ns)
        nw = min(2.0, slot - 0.12)
        nh = min(0.86, th - 0.24)
        for k, n in enumerate(ns):
            x = L + 1.25 + k * slot + (slot - nw) / 2
            st = gap(n["stake"], f"stake of {n['name']}") if "stake" in n else None
            hot = n.get("hot")
            paras = [(n["name"], 1, True)] + ([(st, 1, False)] if st else [])
            shapes[n["id"]] = box(s, x, y + (th - nh) / 2, nw, nh, fill=BLUE if hot else WHITE, line=SLATE if not hot else None, dash=n.get("dashed", False),
                                  paras=paras, pt=13, color=WHITE if hot else INK)
    for a, b, *rest in d["links"]:
        o = rest[0] if rest else {}
        link(s, shapes[a], shapes[b], o.get("from", 2), o.get("to", 0), color=BLUE if o.get("hot") else SLATE, lw=2.25 if o.get("hot") else 1.25, dash=o.get("dash", False), arrow=o.get("arrow", True))
    if pw:
        x = R_ - pw
        box(s, x, TOP, pw, BOT - TOP, fill=PALE)
        y = TOP + 0.12
        units = sum(1.25 + len(sec["rows"]) + 0.5 for sec in d["panel"])
        u = (BOT - TOP - 0.2) / units
        for sec in d["panel"]:
            text(s, x + 0.18, y, pw - 0.36, u * 1.25, [(sec["title"], 1, True)], pt=17, color=BLUE, anchor=MSO_ANCHOR.MIDDLE)
            y += u * 1.25
            for k, v in sec["rows"]:
                vv = gap(v, f"{sec['title']}: {k}")
                text(s, x + 0.18, y, pw - 1.5, u, k, pt=15, anchor=MSO_ANCHOR.MIDDLE)
                text(s, R_ - 1.3, y, 1.12, u, [(vv, 1, True)], pt=15, align=PP_ALIGN.RIGHT, anchor=MSO_ANCHOR.MIDDLE, color=BLUE)
                y += u
            y += u * 0.5


def process_map(s, d):
    phases, lanes = d["phases"], d["lanes"]
    lw = 1.3
    pw = (W - lw) / len(phases)
    strip = d.get("strip")
    bot = BOT - (0.62 if strip else 0)
    ph = 0.36
    lh = (bot - TOP - ph - 0.06) / len(lanes)
    for i, p in enumerate(phases):
        box(s, L + lw + i * pw + 0.02, TOP, pw - 0.04, ph, fill=MID, paras=p, pt=13, color=WHITE, bold=True)
    ly = {}
    for i, n in enumerate(lanes):
        y = TOP + ph + 0.06 + i * lh
        ly[n] = y
        box(s, L, y, W, lh - 0.05, fill="F4F7F9", line=LGREY, lw=0.75)
        text(s, L + 0.08, y, lw - 0.1, lh - 0.05, [(n, 1, True)], pt=13, anchor=MSO_ANCHOR.MIDDLE)
    nodes = {}
    slots = d.get("slots", 2)
    sw = pw / slots
    nw = sw - 0.22
    nh = min(0.66, lh - 0.3)
    for n in d["nodes"]:
        x = L + lw + n["phase"] * pw + n.get("slot", 0) * sw + 0.11
        y = ly[n["lane"]] + (lh - 0.05 - nh) / 2
        k = n.get("kind", "step")
        if k == "gate":
            sh = box(s, x - 0.08, y - 0.1, nw + 0.16, nh + 0.2, fill=BLUE, kind=MSO_SHAPE.DIAMOND, paras=n["text"], pt=11, color=WHITE, bold=True, inset=0.0, floor=9)
        elif k == "end":
            sh = box(s, x, y, nw, nh, fill=RED, paras=n["text"], pt=13, color=WHITE, bold=True)
        elif k == "side":
            sh = box(s, x, y, nw, nh, fill=WHITE, line=SLATE, paras=n["text"], pt=12)
        else:
            sh = box(s, x, y, nw, nh, fill=PALE, line=BLUE, lw=1.25, paras=n["text"], pt=12)
        nodes[n["id"]] = sh
    for l in d["links"]:
        a, b = l[0], l[1]
        o = l[2] if len(l) > 2 else {}
        side = o.get("side", False)
        link(s, nodes[a], nodes[b], o.get("from", 3), o.get("to", 1), color=RED if o.get("rework") else (SLATE if side else BLUE), lw=1.25 if side or o.get("rework") else 2.25,
             dash=bool(o.get("rework")), elbow=o.get("elbow", True))
    if strip:
        text(s, L, BOT - 0.56, lw, 0.56, [(d.get("strip_label", "Main risk"), 1, True)], pt=13, anchor=MSO_ANCHOR.MIDDLE)
        for i, t in enumerate(strip):
            text(s, L + lw + i * pw + 0.05, BOT - 0.56, pw - 0.1, 0.56, t, pt=13, anchor=MSO_ANCHOR.MIDDLE)




# ---------- v2 slide frame ----------
def no_shadow(run):
    """The template title has a text shadow; real decks do not. effectLst must sit right after the fill."""
    rpr = run._r.get_or_add_rPr()
    fill = rpr.find(qn("a:solidFill"))
    eff = etree.Element(qn("a:effectLst"))
    if fill is not None:
        fill.addnext(eff)
    else:
        rpr.insert(0, eff)


def set_title(s, title):
    """Two-line message title: 22 pt bold, no shadow, sitting on the template title line."""
    ph = md.placeholder(s, ph_type=1)
    ph.left, ph.top, ph.width, ph.height = Inches(0.25), Inches(0.2), Inches(TITLE_W), Inches(0.75)
    tf = ph.text_frame
    tf.clear()
    tf.vertical_anchor = MSO_ANCHOR.BOTTOM
    tf.word_wrap = True
    tf.margin_left = Inches(0.04)
    tf.margin_right = tf.margin_top = tf.margin_bottom = 0
    r = tf.paragraphs[0].add_run()
    r.text = title
    r.font.name, r.font.size, r.font.bold = FONT, Pt(TITLE_PT), True
    r.font.color.rgb = rgb(BLUE)
    no_shadow(r)
    if lines_needed(title, TITLE_PT, True, TITLE_W - 0.1) > 2:
        STATE["warn"].append(f"FIT slide {STATE['slide']}: title runs past two lines: {title}")


def tracker(s, label):
    """Retired: the user's rule forbids small header labels above titles. Kept so old plans still run."""
    return None


def source(s, line):
    text(s, L, BOT + 0.03, W - 0.4, 0.22, [(line, 1, False)], pt=9, color=GREY, floor=8)
    for r in s.shapes[-1].text_frame.paragraphs[0].runs:
        r.font.italic = True


def divider(s, d):
    """Section divider. It states the section's answer, not only its name."""
    ph = md.placeholder(s, ph_type=3) or md.placeholder(s, ph_type=1)
    ph.left, ph.top, ph.width, ph.height = Inches(0.25), Inches(3.55), Inches(8.3), Inches(0.75)
    tf = ph.text_frame
    tf.clear()
    tf.vertical_anchor = MSO_ANCHOR.BOTTOM
    tf.word_wrap = True
    p = tf.paragraphs[0]
    p.alignment = PP_ALIGN.LEFT
    r = p.add_run()
    r.text = d.get("title", "")
    r.font.name, r.font.size, r.font.bold = FONT, Pt(32), True
    r.font.color.rgb = rgb(BLUE)
    no_shadow(r)
    if d.get("answer"):
        text(s, 0.3, 4.34, 8.0, 1.2, [(d["answer"], 1, False)], pt=18, color=BLUE, floor=14)
        for r in s.shapes[-1].text_frame.paragraphs[0].runs:
            r.font.italic = True


divider.layout = "section"
