"""Opening part of the Smartivity investor deck. Round 3: each content slide is built around one hero visual.

- opening_deal_circles: entry against exit as nested circles drawn to true area, four answers with icons.
- opening_question_road: agenda as a road of seven chevrons with icons.
- opening_path: revenue through four stages, an 8x circle, and a dark panel with the FY31P outcomes.
- opening_temple: five pillars on one base.
- opening_mind_map: one sided tree with solid nodes, heavy links and one lit path.
- opening_eras: rising columns in three eras with two circle callouts.
- opening_zoom: one column opening into STEM DIY by kit, with two gauge rings.
- opening_mosaic: channels as width = revenue and height = CM2, with rings and a margin line chart.
- opening_flow: how a kit moves to the buyer, with band height and arrow width to one rupee scale.
"""
import re

from pptx.enum.chart import XL_MARKER_STYLE

from kit import *  # noqa: F401,F403
from kit import BLUE, DARK, NAVY, MID, PALE, PALE2, GREY, LGREY, MIST, SLATE, RED, INK, WHITE, GAP, L, R_, TOP, BOT, W, FONT, STATE
from kit import XL_LABEL_POSITION, _width, link, box, chart, gap, lines_needed, paint_point, rgb, shape, text, MSO_SHAPE, MSO_ANCHOR, MSO_CONNECTOR, MSO_LINE, PP_ALIGN, Inches, Pt, qn, etree

SOFT = "F4F7F9"
LEFT, CENTER, RIGHT = PP_ALIGN.LEFT, PP_ALIGN.CENTER, PP_ALIGN.RIGHT
TOPA, MIDA, BOTA = MSO_ANCHOR.TOP, MSO_ANCHOR.MIDDLE, MSO_ANCHOR.BOTTOM
TOK = re.compile(r"(\*\*.+?\*\*|__.+?__|\^\^.+?\^\^)")


# ---------- helpers ----------
def plain(t):
    return str(t).replace("**", "").replace("__", "").replace("^^", "")


def add_runs(p, t, pt, color, bold=False, italic=False, what=None):
    """Writes one paragraph. **x** is bold, __x__ is italic, ^^x^^ is bold red, and the words To confirm always print red."""
    for part in TOK.split(str(t)):
        if not part:
            continue
        b, i, c = bold, italic, color
        if part.startswith("**"):
            part, b = part[2:-2], True
        elif part.startswith("__"):
            part, i = part[2:-2], True
        elif part.startswith("^^"):
            part, b, c = part[2:-2], True, RED
        for sub in re.split(f"({GAP})", part):
            if not sub:
                continue
            r = p.add_run()
            r.text = sub
            f = r.font
            f.name, f.size, f.bold, f.italic = FONT, Pt(pt), b or sub == GAP, i
            f.color.rgb = rgb(RED if sub == GAP else c)
            if sub == GAP:
                STATE["gaps"].append(f"Slide {STATE['slide']} ({STATE['title'][:50]}): {what or plain(t)[:70]}")


def as_paras(paras):
    if isinstance(paras, (str, int, float)):
        paras = [str(paras)]
    return [p if isinstance(p, dict) else {"t": p} for p in paras]


def hang(p, inch=0.13):
    pp = p._p.get_or_add_pPr()
    pp.set("marL", str(int(inch * 914400)))
    pp.set("indent", str(-int(inch * 914400)))
    bu = etree.SubElement(pp, qn("a:buChar"))
    bu.set("char", "•")


def fill_frame(tf, paras, pt, color, align, width, height, name):
    tf.word_wrap = True
    need = 0
    for n, d in enumerate(as_paras(paras)):
        p = tf.paragraphs[0] if n == 0 else tf.add_paragraph()
        size = d.get("pt", pt)
        p.alignment = d.get("align", align)
        after = d.get("after", 0)
        if after:
            p.space_after = Pt(after)
        add_runs(p, d["t"], size, d.get("color", color), d.get("bold", False), d.get("italic", False), d.get("what"))
        wid = width - (0.13 if d.get("bullet") else 0)
        if d.get("bullet"):
            hang(p)
        # bold words run about 4% wider, so test against a slightly narrower line
        need += lines_needed(plain(d["t"]), size, d.get("bold", False), wid * 0.97) * size * 1.2 / 72 + after / 72
    if need > height + 0.02:
        STATE["warn"].append(f"FIT slide {STATE['slide']}: {name} needs {need:.2f} in, has {height:.2f}: {plain(as_paras(paras)[0]['t'])[:44]}")


def rich(s, x, y, w, h, paras, pt=11, color=INK, align=LEFT, anchor=TOPA, inset=0.04):
    """Text box at a fixed size. It does not shrink, so a slide keeps few font sizes. Overflow prints a FIT line."""
    tb = s.shapes.add_textbox(Inches(x), Inches(y), Inches(w), Inches(h))
    tf = tb.text_frame
    tf.margin_left = tf.margin_right = Inches(inset)
    tf.margin_top = tf.margin_bottom = Inches(0.01)
    tf.vertical_anchor = anchor
    fill_frame(tf, paras, pt, color, align, w - 2 * inset, h - 0.02, "text")
    return tb


def panel(s, x, y, w, h, paras=None, fill=PALE, line=None, pt=11, color=INK, align=LEFT, anchor=MIDA, inset=0.1, kind=MSO_SHAPE.RECTANGLE, lw=1.0, dash=False):
    """Filled shape carrying rich text."""
    sh = shape(s, kind, x, y, w, h, fill, line, lw, dash)
    if paras is not None:
        tf = sh.text_frame
        tf.margin_left = tf.margin_right = Inches(inset)
        tf.margin_top = tf.margin_bottom = Inches(0.02)
        tf.vertical_anchor = anchor
        fill_frame(tf, paras, pt, color, align, w - 2 * inset, h - 0.04, "shape")
    return sh


def calm(ch):
    """Chart value labels at regular weight, so bold stays for the key words."""
    pl = ch.plots[0]
    if pl.has_data_labels:
        pl.data_labels.font.bold = False
    return ch


def rule(s, x1, y1, x2, y2, color=LGREY, lw=0.75, dash=False):
    c = s.shapes.add_connector(MSO_CONNECTOR.STRAIGHT, Inches(x1), Inches(y1), Inches(x2), Inches(y2))
    c.line.color.rgb = rgb(color)
    c.line.width = Pt(lw)
    if dash:
        c.line.dash_style = MSO_LINE.DASH
    etree.SubElement(c._element.spPr, qn("a:effectLst"))   # the theme gives connectors a soft shadow
    return c


def heading(s, x, y, w, t, pt=12, color=BLUE, line=True):
    """Small block heading with a thin rule under it."""
    rich(s, x, y, w, 0.25, [{"t": t, "bold": True}], pt=pt, color=color, anchor=BOTA, inset=0.0)
    if line:
        rule(s, x, y + 0.26, x + w, y + 0.26, color=color, lw=1.0)


def closer(s, msg, h=0.42, pt=12, y=None):
    """Closing band: the so-what across the foot of the slide. Key words are bold, not the whole line."""
    y = BOT - h if y is None else y
    panel(s, L, y, W, h, msg, fill=BLUE, pt=pt, color=WHITE, inset=0.14)


def cell_rule(cell, color, width=0.75, sides=("B",)):
    tc = cell._tc.get_or_add_tcPr()
    for k, side in enumerate(sides):
        ln = etree.Element(qn("a:ln" + side))
        ln.set("w", str(int(width * 12700)))
        fill = etree.SubElement(ln, qn("a:solidFill"))
        etree.SubElement(fill, qn("a:srgbClr")).set("val", color)
        tc.insert(k, ln)


def grid(s, rows, x, y, col_w, row_h, pt=11, head=True, head_fill=BLUE, head_color=WHITE, head_h=None, aligns=None, fills=None, rule_color=LGREY,
         first_bold=False, inset=0.05):
    """Native table with thin row rules. Cells accept **bold** and __italic__. A None cell prints To confirm."""
    nr, nc = len(rows), len(col_w)
    hs = list(row_h) if isinstance(row_h, (list, tuple)) else [row_h] * nr
    if head and head_h:
        hs[0] = head_h
    gf = s.shapes.add_table(nr, nc, Inches(x), Inches(y), Inches(sum(col_w)), Inches(sum(hs)))
    t = gf.table
    tbl = t._tbl
    style = tbl.tblPr.find(qn("a:tableStyleId"))
    if style is not None:
        style.text = "{2D5ABB26-0587-4C30-8999-92F81FD0307C}"
    tbl.tblPr.set("firstRow", "0")
    tbl.tblPr.set("bandRow", "0")
    for i, cw in enumerate(col_w):
        t.columns[i].width = Inches(cw)
    for r in range(nr):
        t.rows[r].height = Inches(hs[r])
        for c in range(nc):
            cell = t.cell(r, c)
            cell.margin_left = cell.margin_right = Inches(inset)
            cell.margin_top = cell.margin_bottom = Inches(0.01)
            cell.vertical_anchor = MIDA
            tf = cell.text_frame
            tf.word_wrap = True
            p = tf.paragraphs[0]
            p.alignment = aligns[c] if aligns else (LEFT if c == 0 else CENTER)
            hd = head and r == 0
            v = rows[r][c]
            v = GAP if v is None else v
            add_runs(p, v, pt, head_color if hd else INK, bold=hd or (first_bold and c == 0), what=plain(rows[r][0]))
            need = lines_needed(plain(v), pt, hd, (col_w[c] - 2 * inset) * 0.97) * pt * 1.2 / 72 + 0.02
            if need > hs[r] + 0.02:
                STATE["warn"].append(f"FIT slide {STATE['slide']}: table cell needs {need:.2f} in, has {hs[r]:.2f}: {plain(v)[:40]}")
            f = head_fill if hd else (fills[r][c] if fills and fills[r][c] else None)
            if f:
                cell.fill.solid()
                cell.fill.fore_color.rgb = rgb(f)
            else:
                cell.fill.background()
            if not hd and rule_color:
                cell_rule(cell, rule_color)
    return t


def stat2(s, x, y, w, value, label, what, npt=20, lpt=10, vcolor=BLUE, lcolor=GREY, vh=0.38, lh=0.5, align=LEFT, gap_pt=13):
    """A big number over its label. A null value prints To confirm in red at label size."""
    if value is None:
        rich(s, x, y, w, vh, [{"t": GAP, "bold": True, "what": what}], pt=gap_pt, anchor=BOTA, align=align)
    else:
        rich(s, x, y, w, vh, [{"t": value, "bold": True}], pt=npt, color=vcolor, anchor=BOTA, align=align)
    rich(s, x, y + vh, w, lh, label, pt=lpt, color=lcolor, align=align)


def mini_bars(s, x, y, w, h, items, pt=10, label_w=1.3):
    """Small drawn bars for a peer comparison. Each bar carries one label, name and value, so the page keeps few text lines."""
    n = len(items)
    rh = h / n
    top = max(abs(i["value"]) for i in items) or 1
    bw = w - label_w
    for k, it in enumerate(items):
        yy = y + k * rh
        ln = max(bw * abs(it["value"]) / top, 0.02)
        hot = it.get("hot")
        bh = min(rh * 0.6, 0.2)
        shape(s, MSO_SHAPE.RECTANGLE, x, yy + (rh - bh) / 2, ln, bh, BLUE if hot else PALE2)
        rich(s, x + ln + 0.03, yy, label_w, rh, it["label"], pt=pt, color=INK if hot else GREY, anchor=MIDA, inset=0.0)


def lines_w(t, pt=11):
    """Width in inches of one line of text."""
    return _width(plain(t), pt, False)


def point_label(series, i, txt, pt=11, color=INK, pos=None, bold=False, keep_format=None, keep_pos=None):
    """Custom label on one point of a native chart. Series labels stay on, or the other points lose theirs."""
    sl = series.data_labels
    sl.show_value = True
    sl.font.size, sl.font.name, sl.font.bold = Pt(pt), FONT, False
    if keep_format:
        sl.number_format, sl.number_format_is_linked = keep_format, False
    if keep_pos is not None:
        sl.position = keep_pos
    dl = series.points[i].data_label
    tf = dl.text_frame
    tf.text = txt
    r = tf.paragraphs[0].runs[0]
    r.font.size, r.font.name, r.font.bold = Pt(pt), FONT, bold
    r.font.color.rgb = rgb(color)
    if pos is not None:
        dl.position = pos


def so_what(s, msg, y=None, h=0.34):
    """Closing line: a thin rule and plain text."""
    y = BOT - h if y is None else y
    rule(s, L, y, R_, y, color=BLUE, lw=1.0)
    rich(s, L, y + 0.05, W, h - 0.05, msg, pt=12, color=BLUE, anchor=MIDA, inset=0.0)


def glue(s, a, b, ai=3, bi=1, color=SLATE, lw=1.25, arrow=True, elbow=True):
    """kit.link with the theme shadow removed."""
    c = link(s, a, b, ai, bi, color=color, lw=lw, arrow=arrow, elbow=elbow)
    etree.SubElement(c._element.spPr, qn("a:effectLst"))
    return c


def poly(s, pts, fill):
    """Solid freeform from points in inches."""
    fb = s.shapes.build_freeform(Inches(pts[0][0]), Inches(pts[0][1]))
    fb.add_line_segments([(Inches(x), Inches(y)) for x, y in pts[1:]], close=True)
    sh = fb.convert_to_shape()
    sh.shadow.inherit = False
    sh.fill.solid()
    sh.fill.fore_color.rgb = rgb(fill)
    sh.line.fill.background()
    return sh


def icon(s, name, cx, cy, sz, fg=WHITE, bg=BLUE):
    """Simple solid icons from native shapes, one style. Coordinates are fractions of the icon box."""
    x0, y0 = cx - sz / 2, cy - sz / 2

    def r(kind, x, y, w, h, fill=fg, line=None, lw=1.25):
        return shape(s, kind, x0 + x * sz, y0 + y * sz, w * sz, h * sz, fill, line, lw)
    R, O = MSO_SHAPE.RECTANGLE, MSO_SHAPE.OVAL
    if name == "kit":
        r(MSO_SHAPE.CUBE, 0.08, 0.08, 0.84, 0.84)
    elif name == "bars":
        r(R, 0.08, 0.56, 0.22, 0.36)
        r(R, 0.39, 0.34, 0.22, 0.58)
        r(R, 0.7, 0.08, 0.22, 0.84)
    elif name == "globe":
        r(O, 0.06, 0.06, 0.88, 0.88, None, fg)
        r(O, 0.3, 0.06, 0.4, 0.88, None, fg)
        rule(s, x0 + 0.06 * sz, cy, x0 + 0.94 * sz, cy, color=fg, lw=1.25)
    elif name == "star":
        r(MSO_SHAPE.STAR_5_POINT, 0.02, 0.02, 0.96, 0.96)
    elif name == "target":
        r(O, 0.06, 0.06, 0.88, 0.88, None, fg, 1.5)
        r(O, 0.32, 0.32, 0.36, 0.36)
    elif name == "warn":
        r(MSO_SHAPE.ISOSCELES_TRIANGLE, 0.02, 0.06, 0.96, 0.86)
        r(R, 0.46, 0.38, 0.08, 0.28, bg)
        r(R, 0.46, 0.72, 0.08, 0.08, bg)
    elif name == "coin":
        for y in (0.6, 0.38, 0.16):
            r(O, 0.1, y, 0.8, 0.3, fg, bg, 1.0)
    elif name == "flag":
        r(R, 0.18, 0.06, 0.08, 0.88)
        r(MSO_SHAPE.PENTAGON, 0.26, 0.08, 0.6, 0.42)
    elif name == "cart":
        r(R, 0.0, 0.16, 0.2, 0.07)
        c = r(MSO_SHAPE.TRAPEZOID, 0.16, 0.2, 0.76, 0.42)
        c.rotation = 180
        r(O, 0.26, 0.72, 0.17, 0.17)
        r(O, 0.62, 0.72, 0.17, 0.17)
    elif name == "factory":
        r(R, 0.06, 0.52, 0.88, 0.4)
        for x in (0.06, 0.35, 0.64):
            r(MSO_SHAPE.RIGHT_TRIANGLE, x, 0.22, 0.3, 0.3)
    elif name == "person":
        r(O, 0.31, 0.06, 0.38, 0.38)
        r(MSO_SHAPE.ROUND_2_SAME_RECTANGLE, 0.14, 0.5, 0.72, 0.42)
    elif name == "clock":
        r(O, 0.06, 0.06, 0.88, 0.88, None, fg, 1.5)
        rule(s, cx, cy, cx, y0 + 0.22 * sz, color=fg, lw=1.5)
        rule(s, cx, cy, x0 + 0.72 * sz, y0 + 0.6 * sz, color=fg, lw=1.5)
    elif name == "bulb":
        r(O, 0.2, 0.04, 0.6, 0.6)
        r(R, 0.36, 0.68, 0.28, 0.1)
        r(R, 0.41, 0.82, 0.18, 0.08)


def disc(s, cx, cy, d, name, fill=BLUE, fg=WHITE):
    shape(s, MSO_SHAPE.OVAL, cx - d / 2, cy - d / 2, d, d, fill)
    icon(s, name, cx, cy, d * 0.56, fg, fill)


def ring(s, cx, cy, d, pct, color=BLUE, track=PALE2, hole=70):
    """Native doughnut used as a gauge."""
    spec = dict(kind="doughnut", categories=["Share", "Rest"], series=[{"name": "Share", "values": [pct, 100 - pct]}], legend=False, labels=False, font=11)
    ch = chart(s, spec, cx - d / 2, cy - d / 2, d, d, plot=(0.02, 0.02, 0.96, 0.96))
    pts = ch.plots[0].series[0].points
    for i, c in enumerate((color, track)):
        pts[i].format.fill.solid()
        pts[i].format.fill.fore_color.rgb = rgb(c)
        pts[i].format.line.fill.background()
    dn = ch.plots[0]._element
    hs = dn.find(qn("c:holeSize"))
    if hs is None:
        hs = etree.SubElement(dn, qn("c:holeSize"))
    hs.set("val", str(hole))
    return ch


# ---------- 1. the deal on one page: nested circles to true area ----------
def deal_circles(s, d):
    """Four answers with icons on the left. Hero: entry price and exit value as nested circles drawn to true area."""
    foot = 0.4
    bot = BOT - foot - 0.14
    rows = d["rows"]
    lw = 4.3
    rh = (bot - TOP) / len(rows)
    for i, r in enumerate(rows):
        y = TOP + i * rh
        disc(s, L + 0.3, y + rh / 2, 0.6, r["icon"])
        rich(s, L + 0.76, y + 0.02, lw - 0.76, rh - 0.04, [{"t": r["tab"], "bold": True, "pt": 12, "color": BLUE}, r["lead"]], pt=11, anchor=MIDA, inset=0.0)
    dmax = d["dmax"]
    cx = L + lw + 0.4 + dmax / 2
    yb = bot - 0.02
    top_v = d["circles"][0]["value"]

    def dia(v):
        return dmax * (v / top_v) ** 0.5
    for c in d["circles"]:
        dd = dia(c["value"])
        shape(s, MSO_SHAPE.OVAL, cx - dd / 2, yb - dd, dd, dd, c["fill"])
    d0 = dia(d["circles"][1]["value"])
    rich(s, cx - 1.3, yb - dmax + 0.22, 2.6, 0.62, [{"t": d["outer"][0], "bold": True, "pt": 12}, d["outer"][1]], pt=11, color=WHITE, align=CENTER, inset=0.0)
    d2 = dia(d["circles"][2]["value"])
    rich(s, cx - d2 / 2 + 0.2, yb - d2 / 2 - 0.34, d2 - 0.4, 0.68, [{"t": d["inner"][0], "bold": True, "pt": 12}, d["inner"][1]], pt=11, color=WHITE, align=CENTER, anchor=MIDA, inset=0.0)
    rich(s, cx - dmax / 2 - 0.3, TOP, dmax + 0.6, 0.26, [{"t": d["hero_title"], "bold": True}], pt=12, color=BLUE, align=CENTER, inset=0.0)
    # costs held ring, called out on the right
    x = cx + dmax / 2 + 0.34
    w = R_ - x
    ly = yb - d0 - 0.5
    rule(s, cx + 0.02, yb - d0 + 0.015, cx + 0.02, ly + 0.08, color=WHITE, lw=1.0)
    rule(s, cx + 0.02, ly + 0.08, x - 0.05, ly + 0.08, color=NAVY, lw=1.0)
    rich(s, x, ly - 0.12, w, 0.44, [{"t": d["held"][0], "bold": True, "pt": 12, "color": BLUE}, d["held"][1]], pt=11, inset=0.0)
    ry = bot - 2.1
    disc(s, x + 0.3, ry + 0.34, 0.6, "target")
    rich(s, x + 0.74, ry, w - 0.74, 0.26, [{"t": d["moic"]["tab"], "bold": True}], pt=12, color=BLUE, inset=0.0)
    rich(s, x + 0.74, ry + 0.24, w - 0.74, 0.44, [{"t": d["moic"]["value"], "bold": True}], pt=22, color=BLUE, anchor=MIDA, inset=0.0)
    rich(s, x, ry + 0.78, w, 1.3, [{"t": t_, "after": 4} for t_ in d["moic"]["lines"]], pt=11, inset=0.0)
    y = BOT - foot
    rule(s, L, y, R_, y, color=BLUE, lw=1.0)
    rich(s, L, y + 0.04, W, foot - 0.04, d["open"], pt=11, anchor=MIDA, inset=0.0)


# ---------- 2. agenda: a road of seven chevrons ----------
def question_road(s, d):
    """Agenda as one road through the middle of the slide. Seven chevrons with icons, text above and below in turn."""
    secs = d["sections"]
    n = len(secs)
    cw = W / n
    ch = 0.96
    ry = 3.36
    shades = [MID, MID, BLUE, BLUE, DARK, DARK, NAVY]
    for i, sec in enumerate(secs):
        x = L + i * cw
        p = panel(s, x, ry, cw + (0.14 if i < n - 1 else 0), ch, None, fill=shades[i], kind=MSO_SHAPE.PENTAGON if i == 0 else MSO_SHAPE.CHEVRON)
        p.adjustments[0] = 0.2
        icon(s, sec["icon"], x + cw / 2 + 0.05, ry + ch / 2, 0.46, WHITE, shades[i])
        up = i % 2 == 0
        tw = 3.4 if i < n - 1 else cw - 0.1
        h = 1.06 if i < n - 1 else 1.3
        ty = ry - 0.1 - h if up else ry + ch + 0.1
        tx = x + 0.2
        rule(s, x + 0.1, ty if up else ty + h, x + 0.1, ry - 0.02 if up else ry + ch + 0.02, color=shades[i], lw=1.5)
        rich(s, tx, ty, tw - 0.1, h, [{"t": f"{sec['n']}  {sec['name']}", "bold": True, "pt": 12, "color": BLUE, "after": 2}, {"t": sec["question"], "italic": True, "after": 2}, sec["answer"]],
             pt=11, anchor=BOTA if up else TOPA, inset=0.0)


# ---------- 3. executive summary: columns with a colour panel ----------
def path(s, d):
    """Revenue climbing through four stages, an 8x callout, and a dark panel with where FY31P can land."""
    lw = 8.1
    lab = 1.12
    yrs = d["years"]
    n = len(yrs)
    cw = (lw - lab) / n
    x0 = L + lab
    col = 0
    fills = [SLATE, MID, BLUE, NAVY]
    sh = 0.32
    for i, st in enumerate(d["stages"]):
        x = x0 + col * cw
        w = st["span"] * cw
        p = panel(s, x + 0.01, TOP, w - 0.02, sh, [{"t": st["name"], "bold": True}], fill=fills[i], pt=11, color=WHITE, align=CENTER, kind=MSO_SHAPE.PENTAGON, inset=0.02)
        p.adjustments[0] = 0.22
        col += st["span"]
    rows = d["strip"]
    rhh = 0.27
    mh = 0.5
    cy = TOP + sh + 0.04
    chh = BOT - mh - rhh * len(rows) - 0.1 - cy
    spec = dict(kind="column", categories=yrs, series=d["series"], colors=[BLUE], legend=False, gap=100, font=11, number_format="#,##0.0", axis_min=0, axis_max=d["axis_max"])
    ch = calm(chart(s, spec, x0, cy, lw - lab, chh, plot=(0.0, 0.03, 1.0, 0.86)))
    ser = ch.plots[0].series[0]
    paint_point(ser, 0, SLATE)
    point_label(ser, 0, d["first_label"], pt=11, pos=XL_LABEL_POSITION.OUTSIDE_END, keep_format="#,##0.0", keep_pos=XL_LABEL_POSITION.OUTSIDE_END)
    dd = 1.16
    panel(s, x0 + 0.12, cy + 0.12, dd, dd, [{"t": d["callout"][0], "bold": True, "pt": 22}, d["callout"][1]], fill=NAVY, pt=11, color=WHITE, align=CENTER, kind=MSO_SHAPE.OVAL, inset=0.0)
    rich(s, L, cy + 0.08, lab, 0.44, "Revenue, Rs Cr", pt=11, color=GREY, inset=0.0)
    ty = cy + chh + 0.02
    grid(s, rows, L, ty, [lab] + [cw] * n, rhh, pt=11, head=False, inset=0.0, aligns=[LEFT] + [CENTER] * n, rule_color=None)
    wy = ty + rhh * len(rows) + 0.06
    rich(s, L, wy, lab - 0.02, mh, d["must_label"], pt=11, color=GREY, inset=0.0)
    col = 0
    for st in d["stages"]:
        x = x0 + col * cw
        w = st["span"] * cw
        rich(s, x + 0.02, wy, w - 0.1, mh, st["must"], pt=11, inset=0.02)
        col += st["span"]
    # outcomes
    x = L + lw + 0.3
    w = R_ - x
    rich(s, x, TOP, w, 0.26, [{"t": d["land_title"], "bold": True}], pt=12, color=BLUE, inset=0.0)
    y = TOP + 0.36
    lab2 = 1.4
    top = max(abs(b["value"]) for b in d["land"])
    bw = w - lab2 - 0.7
    for b in d["land"]:
        rich(s, x, y, lab2, 0.4, b["name"], pt=11, anchor=MIDA, inset=0.0)
        ln = bw * abs(b["value"]) / top
        shape(s, MSO_SHAPE.RECTANGLE, x + lab2, y + 0.05, ln, 0.3, RED if b["value"] < 0 else (BLUE if b.get("hot") else MID))
        rich(s, x + lab2 + ln + 0.05, y, 0.7, 0.4, b["label"], pt=11, anchor=MIDA, inset=0.0)
        y += 0.46
    rich(s, x, y + 0.02, w, 0.26, [{"t": d["floor_note"], "italic": True}], pt=11, color=GREY, inset=0.0)
    py_ = y + 0.46
    ph = 1.3
    panel(s, x, py_, w, ph, None, fill=NAVY)
    ix = x + 0.2
    iw = w - 0.4
    rich(s, ix, py_ + 0.1, iw, 0.26, [{"t": d["ev_title"], "bold": True}], pt=12, color=WHITE, inset=0.0)
    half = iw / 2
    for k, st in enumerate(d["ev"]):
        rich(s, ix + k * half, py_ + 0.42, half, 0.42, [{"t": st["value"], "bold": True}], pt=22, color=WHITE, anchor=BOTA, inset=0.0)
        rich(s, ix + k * half, py_ + 0.85, half, 0.24, st["label"], pt=11, color=PALE2, inset=0.0)


# ---------- 4. investment highlights: a temple ----------
def temple(s, d):
    """Five pillars hold up the case and stand on one base. Each pillar has an icon, one number and one open test."""
    rh = 0.92
    base = 0.38
    poly(s, [(L, TOP + rh), (L + W / 2, TOP), (R_, TOP + rh)], NAVY)
    rich(s, L + W / 2 - 2.4, TOP + 0.42, 4.8, 0.44, [{"t": d["roof"], "bold": True}], pt=12, color=WHITE, align=CENTER, anchor=MIDA, inset=0.0)
    y0 = TOP + rh + 0.1
    y1 = BOT - base - 0.1
    n = len(d["pillars"])
    g = 0.2
    cw = (W - g * (n - 1)) / n
    for i, p in enumerate(d["pillars"]):
        x = L + i * (cw + g)
        panel(s, x, y0, cw, y1 - y0, None, fill=PALE)
        shape(s, MSO_SHAPE.RECTANGLE, x, y0, cw, 0.1, BLUE)
        disc(s, x + cw / 2, y0 + 0.66, 0.8, p["icon"])
        rich(s, x + 0.08, y0 + 1.16, cw - 0.16, 0.44, [{"t": p["value"], "bold": True}], pt=22, color=BLUE, align=CENTER, anchor=MIDA, inset=0.0)
        rich(s, x + 0.12, y0 + 1.66, cw - 0.24, 0.8, [{"t": p["claim"], "bold": True}, p["proof"]], pt=11, align=CENTER, inset=0.0)
        rule(s, x + 0.3, y1 - 0.56, x + cw - 0.3, y1 - 0.56, color=SLATE)
        rich(s, x + 0.12, y1 - 0.52, cw - 0.24, 0.48, p["test"], pt=11, color=GREY, align=CENTER, anchor=MIDA, inset=0.0)
    panel(s, L, BOT - base, W, base, d["base"], fill=NAVY, pt=12, color=WHITE, align=CENTER)


# ---------- 6. the business and its history ----------
def eras(s, d):
    """Rising columns in three eras, Amazon US inside the bars, two circles that carry the numbers."""
    n = len(d["years"])
    cw = W / n
    th = 0.56
    eh = 0.32
    col = 0
    fills = [SLATE, MID, BLUE]
    for i, e in enumerate(d["eras"]):
        x = L + col * cw
        w = e["span"] * cw
        p = panel(s, x + 0.01, TOP, w - 0.02, eh, [{"t": e["name"], "bold": True}], fill=fills[i], pt=12, color=WHITE, align=CENTER, kind=MSO_SHAPE.PENTAGON, inset=0.02)
        p.adjustments[0] = 0.22
        col += e["span"]
    cy = TOP + eh + 0.04
    chh = BOT - th - 0.08 - cy
    amax = d["axis_max"]
    head = amax * 0.09
    spec = dict(kind="stacked_column", categories=d["years"], labels=False, legend=False, gap=60, font=11, axis_min=0, axis_max=amax, colors=[NAVY, MID, "none"], number_format="0.0",
                series=[{"name": "Amazon US", "values": d["amazon"]}, {"name": "All other", "values": d["other"]}, {"name": "Total", "values": [head] * n}])
    py, ph = 0.0, 0.9
    ch = chart(s, spec, L, cy, W, chh, plot=(0.0, py, 1.0, ph))
    pl = ch.plots[0]
    legacy = d["eras"][0]["span"]
    for i in range(n):
        if i < legacy:
            paint_point(pl.series[1], i, SLATE)
        point_label(pl.series[2], i, d["totals"][i], pt=11, pos=XL_LABEL_POSITION.INSIDE_BASE, keep_format='""')
        if d["amazon"][i]:
            point_label(pl.series[0], i, f"{d['amazon'][i]:.1f}", pt=11, color=WHITE, pos=XL_LABEL_POSITION.CENTER, keep_format='""')

    def yv(v):
        return cy + chh * (py + ph * (1 - v / amax))
    bx = L + legacy * cw
    rule(s, bx, cy + 0.02, bx, yv(0), color=GREY, lw=0.75, dash=True)
    rich(s, L, cy + 0.08, legacy * cw - 0.2, 0.42, d["break_note"], pt=11, color=GREY, inset=0.0)
    for c in d["circles"]:
        dd = c["d"]
        panel(s, L + c["col"] * cw, cy + c["dy"], dd, dd, [{"t": c["value"], "bold": True, "pt": 22}, c["label"]], fill=c["fill"], pt=11, color=WHITE, align=CENTER, kind=MSO_SHAPE.OVAL, inset=0.06)
    lx = L + (n - 3) * cw + 0.04
    shape(s, MSO_SHAPE.RECTANGLE, lx, cy + 0.14, 0.14, 0.14, NAVY)
    rich(s, lx + 0.18, cy + 0.08, 0.9, 0.26, "Amazon US", pt=11, color=GREY, anchor=MIDA, inset=0.0)
    wy = BOT - th
    col = 0
    for e in d["eras"]:
        x = L + col * cw
        w = e["span"] * cw
        rich(s, x + 0.02, wy, w - 0.25, th, e["text"], pt=11, inset=0.0)
        col += e["span"]


# ---------- 7. products and categories: a zoom ----------
def zoom(s, d):
    """Revenue by line in one column, a wedge opens into STEM DIY by kit, and two rings give the numbers to keep."""
    top = TOP + 0.34
    bot = BOT - 0.04
    H = bot - top
    cw1 = 0.92
    x1 = L + 1.5
    x2 = x1 + cw1 + 1.1
    cw2 = 1.76
    tot = sum(b["value"] for b in d["lines"])
    rich(s, L, TOP, 3.2, 0.26, [{"t": d["left_title"], "bold": True}], pt=12, color=BLUE, inset=0.0)
    y = bot
    spots = []
    for b in d["lines"]:
        h = H * b["value"] / tot
        y -= h
        spots.append((b, y, h))
    fb = [q for q in spots if q[0].get("focus")][0]
    poly(s, [(x1 + cw1, fb[1]), (x2, top), (x2, bot), (x1 + cw1, fb[1] + fb[2])], PALE)
    for b, y, h in spots:
        shape(s, MSO_SHAPE.RECTANGLE, x1, y, cw1, h - 0.015, b["fill"])
        if not b.get("focus"):
            rich(s, L, y + h / 2 - 0.13, 1.44, 0.26, b["label"], pt=11, align=RIGHT, anchor=MIDA, inset=0.0)
    rich(s, x1 + 0.03, fb[1] + 0.08, cw1 - 0.06, 0.44, [{"t": d["focus_label"][0], "bold": True}, d["focus_label"][1]], pt=11, color=WHITE, align=CENTER, inset=0.0)
    rich(s, x2, TOP, 3.6, 0.26, [{"t": d["mid_title"], "bold": True}], pt=12, color=BLUE, inset=0.0)
    kt = sum(k["value"] for k in d["kits"])
    y = top
    for k in d["kits"]:
        h = H * k["value"] / kt
        panel(s, x2, y, cw2, h - 0.02, k["text"], fill=k["fill"], line=k.get("line"), pt=11, color=WHITE if k["fill"] in (BLUE, DARK, NAVY) else INK, align=CENTER, inset=0.04)
        y += h
    hy = H * sum(k["value"] for k in d["kits"][:3]) / kt + top
    bx = x2 + cw2 + 0.1
    rule(s, bx, top, bx, hy - 0.02, color=NAVY, lw=2.0)
    rd = 1.9
    x3 = bx + 0.5
    w3 = R_ - x3
    half = w3 / 2
    cyy = top + rd / 2 + 0.02
    rule(s, bx, cyy, x3 + half / 2 - rd / 2, cyy, color=NAVY, lw=2.0)
    for k, r in enumerate(d["rings"]):
        cx = x3 + half * k + half / 2
        ring(s, cx, cyy, rd, r["pct"], color=r["color"])
        rich(s, cx - 0.7, cyy - 0.24, 1.4, 0.48, [{"t": r["value"], "bold": True}], pt=22, color=r["vcolor"], align=CENTER, anchor=MIDA, inset=0.0)
        rich(s, cx - half / 2 + 0.05, cyy + rd / 2 + 0.06, half - 0.1, 0.62, r["label"], pt=11, align=CENTER, inset=0.0)
    y = top + rd + 1.0
    disc(s, x3 + 0.3, y + 0.4, 0.6, "bulb", fill=NAVY)
    rich(s, x3 + 0.74, y, w3 - 0.74, 0.8, d["new_lines"], pt=11, anchor=MIDA, inset=0.0)


# ---------- 8. channels and geographies ----------
def mosaic(s, d):
    """Width is FY26 revenue, height is CM2 %, so area is profit. Right: three rings for India against abroad, then the margin lines."""
    cols = d["columns"]
    bot = BOT - 0.46
    cwid = 7.5
    rich(s, L, TOP, cwid, 0.26, [{"t": d["chart_title"], "bold": True}], pt=12, color=BLUE, inset=0.0)
    ax = L
    pw = cwid
    pt_bot = bot - 0.46
    per = d["per_point"]
    rule(s, ax, pt_bot, ax + pw, pt_bot, color=GREY, lw=1.0)
    total = sum(c["revenue"] for c in cols)
    x = ax
    tags = []
    for c in cols:
        w = pw * c["revenue"] / total
        if c.get("cm2") is None:
            h = per * d["ghost_cm2"]
            shape(s, MSO_SHAPE.RECTANGLE, x + 0.01, pt_bot - h, w - 0.02, h, None, SLATE, 0.75, True)
            tags.append((x + w / 2, pt_bot - h, c))
        else:
            h = per * c["cm2"]
            shape(s, MSO_SHAPE.RECTANGLE, x + 0.01, pt_bot - h, w - 0.02, h, c["fill"])
            if c.get("inside"):
                rich(s, x + 0.04, pt_bot - h + 0.02, w - 0.08, h - 0.04, c["inside"], pt=11, color=WHITE, anchor=MIDA, align=CENTER, inset=0.0)
                rich(s, x, pt_bot + 0.03, w, 0.42, [{"t": c["name"], "bold": True}, c["sub"]], pt=11, align=CENTER, inset=0.0)
            else:
                tags.append((x + w / 2, pt_bot - h, c))
        x += w
    yb = pt_bot - per * d["blended"]
    rule(s, ax, yb, ax + pw, yb, color=NAVY, lw=1.0, dash=True)
    rich(s, ax, yb - 0.24, 2.0, 0.22, d["blended_label"], pt=11, color=NAVY, inset=0.0)
    for k, (cx, ty, c) in enumerate(tags):
        panel(s, cx - 0.12, ty - 0.27, 0.24, 0.24, str(k + 1), fill=WHITE, line=NAVY, lw=0.75, pt=11, color=NAVY, align=CENTER, kind=MSO_SHAPE.OVAL, inset=0, anchor=MIDA)
    rich(s, ax, TOP + 0.36, 4.3, 0.19 * len(tags) + 0.06, [f"{k + 1}  {c['name']} {c['sub']}, {c['tag']}" for k, (_, _, c) in enumerate(tags)], pt=11, inset=0.0)
    # right column
    x = L + cwid + 0.4
    w = R_ - x
    rich(s, x, TOP, w, 0.26, [{"t": d["geo_title"], "bold": True}], pt=12, color=BLUE, inset=0.0)
    third = w / 3
    rd = 1.32
    cyy = TOP + 0.34 + rd / 2
    for k, r in enumerate(d["geo"]):
        cx = x + third * k + third / 2
        ring(s, cx, cyy, rd, r["abroad"], color=BLUE, track=PALE2, hole=68)
        rich(s, cx - 0.5, cyy - 0.2, 1.0, 0.4, [{"t": f"{r['abroad']}%", "bold": True}], pt=12, color=BLUE, align=CENTER, anchor=MIDA, inset=0.0)
        rich(s, cx - third / 2, cyy + rd / 2 + 0.03, third, 0.42, r["name"], pt=11, align=CENTER, inset=0.0)
    y = cyy + rd / 2 + 0.56
    rich(s, x, y, w, 0.26, [{"t": d["trend_title"], "bold": True}], pt=12, color=BLUE, inset=0.0)
    y += 0.28
    t = d["trend"]
    spec = dict(kind="line", categories=t["years"], series=t["series"], legend=False, labels=False, font=11, axis_min=0, axis_max=42, colors=[BLUE, MID, SLATE], number_format='0.0"%"')
    ch = chart(s, spec, x, y, w, bot - y, plot=(0.02, 0.05, 0.72, 0.8))
    posn = [XL_LABEL_POSITION.BELOW, XL_LABEL_POSITION.RIGHT, XL_LABEL_POSITION.ABOVE]
    for i, se in enumerate(ch.plots[0].series):
        se.marker.style = XL_MARKER_STYLE.NONE
        point_label(se, 2, t["ends"][i], pt=11, color=[BLUE, INK, GREY][i], pos=posn[i], keep_format='""')
    so_what(s, d["band"])


# ---------- mind map ----------
def mind_map(s, d):
    """One sided tree that reads left to right. Solid nodes with icons, heavy links, one lit path."""
    br = d["branches"]
    n = sum(len(b["leaves"]) for b in br)
    g = 0.26
    lh = 0.46
    pitch = (BOT - TOP - g * (len(br) - 1)) / n
    rw, bw = 2.3, 2.3
    bx = L + rw + 1.2
    lx = bx + bw + 1.2
    lw_ = R_ - lx
    mid = (TOP + BOT) / 2
    root = panel(s, L, mid - 0.55, rw, 1.1, d["root"], fill=NAVY, pt=11, color=WHITE, align=CENTER, inset=0.06)
    y = TOP
    for b in br:
        m = len(b["leaves"])
        c = y + m * pitch / 2
        hot = b.get("hot")
        fill = NAVY if hot else BLUE
        node = panel(s, bx, c - 0.34, bw, 0.68, None, fill=fill)
        icon(s, b["icon"], bx + 0.36, c, 0.36, WHITE, fill)
        rich(s, bx + 0.64, c - 0.34, bw - 0.7, 0.68, [{"t": b["name"], "bold": True}], pt=12, color=WHITE, anchor=MIDA, inset=0.0)
        glue(s, root, node, 3, 1, color=NAVY if hot else MID, lw=4.0 if hot else 2.0, arrow=False)
        for i, leaf in enumerate(b["leaves"]):
            ly = y + i * pitch + (pitch - lh) / 2
            ln = panel(s, lx, ly, lw_, lh, leaf, fill=BLUE if hot else PALE, pt=11, color=WHITE if hot else INK, inset=0.14)
            glue(s, node, ln, 3, 1, color=NAVY if hot else MID, lw=3.0 if hot else 1.5, arrow=False)
        y += m * pitch + g


# ---------- flowchart with weighted arrows ----------
def flow(s, d):
    """How a kit moves from design to the buyer, and how the price shrinks. Band height and arrow width are to one scale."""
    bot = BOT - 0.46
    k = d["scale"]
    nw = 1.28
    nh = 1.0
    hw = 1.3
    x_head = L + 2 * nw + 0.34 * 2
    xb = x_head + hw
    end_w = 1.36
    xe = R_ - end_w
    ya = TOP + 0.08
    h0 = k * d["abroad"]["price"]
    hi0 = k * d["india"]["price"]
    yi = 4.5
    mid = (ya + h0 / 2 + yi + 0.3) / 2

    def start(x, n):
        p = panel(s, x, mid - nh / 2, nw, nh, None, fill=NAVY)
        icon(s, n["icon"], x + nw / 2, mid - 0.2, 0.36, WHITE, NAVY)
        rich(s, x, mid + 0.02, nw, 0.44, [{"t": n["name"], "bold": True}], pt=12, color=WHITE, align=CENTER, anchor=MIDA, inset=0.0)
        rich(s, x, mid + nh / 2 + 0.05, nw, 0.6, n["text"], pt=11, align=CENTER, inset=0.0)
        return p
    a = start(L, d["start"][0])
    b = start(L + nw + 0.34, d["start"][1])
    glue(s, a, b, color=NAVY, lw=3.0, elbow=False)

    def lane(key, y, fill, arrow_fill):
        ln = d[key]
        h = k * ln["price"]
        hh = max(h, 0.62)
        yc = y + h / 2
        head = panel(s, x_head, yc - hh / 2, hw, hh, [{"t": ln["name"], "bold": True, "pt": 12}, ln["price_label"]], fill=NAVY, pt=11, color=WHITE, align=CENTER, inset=0.03)
        glue(s, b, head, color=NAVY, lw=3.0)
        steps = ln["steps"]
        m = len(steps)
        seg = (xe - xb) / m
        t = 0.34
        top_pts = [(xb, y), (xe, y)]
        cur = ln["price"]
        lows = [(xb, y + h)]
        for i, st in enumerate(steps):
            xs = xb + seg * (i + 0.5)
            low0 = y + k * cur
            cur -= st["cost"]
            low1 = y + k * cur
            lows += [(xs - t / 2, low0), (xs + t / 2, low1)]
            aw = max(k * st["cost"], 0.12)
            ar = shape(s, MSO_SHAPE.DOWN_ARROW, xs - aw / 2, low1 + 0.02, aw, y + h + 0.5 - low1, RED if st.get("hot") else arrow_fill)
            rich(s, xs - seg / 2 + 0.04, y + h + 0.54, seg - 0.08, 0.44, [{"t": st["name"], "bold": True}, st["text"]], pt=11, align=CENTER, inset=0.0)
        lows.append((xe, y + k * cur))
        poly(s, top_pts + list(reversed(lows)), fill)
        rich(s, xe + 0.08, y + k * cur / 2 - 0.24, end_w - 0.08, 0.5, [{"t": ln["kept"][0], "bold": True, "pt": 12, "color": BLUE}, ln["kept"][1]], pt=11, anchor=MIDA, inset=0.0)
    lane("abroad", ya, BLUE, MID)
    lane("india", yi, MID, SLATE)
    so_what(s, d["band"])


STRUCTURES = {
    "opening_deal_circles": deal_circles,
    "opening_question_road": question_road,
    "opening_path": path,
    "opening_temple": temple,
    "opening_eras": eras,
    "opening_zoom": zoom,
    "opening_mosaic": mosaic,
    "opening_mind_map": mind_map,
    "opening_flow": flow,
}
