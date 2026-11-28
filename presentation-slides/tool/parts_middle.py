"""Middle part of an investor deck: market, why we win, financials.

Eight structures, each built around one hero visual made of native charts and shapes: true area circles, a waterfall
with a callout ring, a staircase, a mosaic, a temple, a zoom, an issue tree and a slope chart with a ring panel.
Text uses a small markup: **bold** and __italic__ inside a string. Sizes are fixed so a slide keeps 3 to 6 font sizes;
if text does not fit its box a FIT warning prints instead of the text shrinking.
"""
import math
import re
from decimal import ROUND_HALF_UP, Decimal

from kit import (BLUE, BOT, DARK, FONT, GAP, GREY, INK, L, LGREY, MID, MIST, NAVY, PALE, PALE2, RED, R_, SLATE, STATE, TOP, W, WHITE,  # noqa: F401
                 Inches, MSO_ANCHOR, MSO_CONNECTOR, MSO_SHAPE, MSO_LINE, PP_ALIGN, Pt, XL_LEGEND_POSITION, chart as kit_chart, etree, lines_needed, link as kit_link, paint_point, qn, rgb, shape)

B, HD, BIG = 11, 11, 24      # body, heading, big number
LEFT, CEN, RIGHT = PP_ALIGN.LEFT, PP_ALIGN.CENTER, PP_ALIGN.RIGHT
MIDA = MSO_ANCHOR.MIDDLE
CIRCLE_MARK = 8   # XL_MARKER_STYLE.CIRCLE
MARK = re.compile(r"(\*\*.+?\*\*|__.+?__)")


def pct(v):
    """One decimal, rounded half up as Excel does."""
    return f"{Decimal(str(v)).quantize(Decimal('0.1'), rounding=ROUND_HALF_UP)}%"


def plain(t):
    return str(t).replace("**", "").replace("__", "")


def _fill_par(p, t, pt, color, bold=False, italic=False):
    for part in MARK.split(str(t)):
        if not part:
            continue
        b, i = bold, italic
        if part.startswith("**"):
            part, b = part[2:-2], True
        elif part.startswith("__"):
            part, i = part[2:-2], True
        r = p.add_run()
        r.text = part
        f = r.font
        f.name, f.size, f.bold, f.italic = FONT, Pt(pt), b, i
        f.color.rgb = rgb(RED if part == GAP else color)


def _bullet(p, color):
    ppr = p._p.get_or_add_pPr()
    ppr.set("marL", str(int(0.13 * 914400)))
    ppr.set("indent", str(int(-0.13 * 914400)))
    c = etree.SubElement(ppr, qn("a:buClr"))
    etree.SubElement(c, qn("a:srgbClr")).set("val", color)
    etree.SubElement(ppr, qn("a:buFont")).set("typeface", "Arial")
    etree.SubElement(ppr, qn("a:buChar")).set("char", "•")


def rich(s, x, y, w, h, paras, pt=B, color=INK, align=LEFT, anchor=MSO_ANCHOR.TOP, bold=False, italic=False, bullets=False, after=0, inset=0.03):
    if isinstance(paras, (str, int, float)):
        paras = [str(paras)]
    tb = s.shapes.add_textbox(Inches(x), Inches(y), Inches(w), Inches(h))
    tf = tb.text_frame
    tf.word_wrap = True
    tf.margin_left = tf.margin_right = Inches(inset)
    tf.margin_top = tf.margin_bottom = Inches(0.01)
    tf.vertical_anchor = anchor
    need = 0
    tw = w - 2 * inset - (0.13 if bullets else 0)
    for i, t in enumerate(paras):
        p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
        p.alignment = align
        if after and i < len(paras) - 1:
            p.space_after = Pt(after)
        if bullets:
            _bullet(p, BLUE if color == INK else color)
        _fill_par(p, t, pt, color, bold, italic)
        need += lines_needed(plain(t), pt, bold, tw) * pt * 1.2 / 72 + (after / 72 if i < len(paras) - 1 else 0)
    if need > h + 0.02:
        STATE["warn"].append(f"FIT slide {STATE['slide']}: text needs {need:.2f} in, box {h:.2f}: {plain(paras[0])[:50]}")
    return tb


def rule(s, x1, y1, x2, y2, color=LGREY, lw=0.75, dash=False):
    ln = s.shapes.add_connector(MSO_CONNECTOR.STRAIGHT, Inches(x1), Inches(y1), Inches(x2), Inches(y2))
    ln.line.color.rgb = rgb(color)
    ln.line.width = Pt(lw)
    if dash:
        ln.line.dash_style = MSO_LINE.DASH
    etree.SubElement(ln._element.spPr, qn("a:effectLst"))   # the theme gives connectors a soft shadow
    return ln


def head(s, x, y, w, t, color=BLUE):
    """Block heading with a thin rule under it. Takes 0.3 in."""
    rich(s, x, y, w, 0.25, t, pt=HD, color=color, bold=True, anchor=MIDA)
    rule(s, x, y + 0.27, x + w, y + 0.27, color=color, lw=1)


def panel(s, x, y, w, h, title, points, fill=NAVY, color=WHITE, sub=PALE, after=4, big=None, big_label=None):
    shape(s, MSO_SHAPE.RECTANGLE, x, y, w, h, fill=fill)
    th = 0.22 * max(1, lines_needed(plain(title), HD, True, w - 0.3))
    rich(s, x + 0.14, y + 0.08, w - 0.28, th, title, pt=HD, color=PALE2, anchor=MIDA)
    y2 = y + 0.1 + th
    if big:
        bw = 1.05
        rich(s, x + 0.14, y2, bw, 0.46, [big], pt=BIG, color=color, bold=True, anchor=MIDA)
        rich(s, x + 0.14 + bw, y2, w - bw - 0.28, 0.46, big_label, color=sub, anchor=MIDA)
        y2 += 0.52
    rich(s, x + 0.14, y2 + 0.02, w - 0.28, y + h - y2 - 0.1, points, color=sub, bullets=True, after=after)


def closing(s, msg, h=0.48):
    y = BOT - h
    shape(s, MSO_SHAPE.RECTANGLE, L, y, W, h, fill=BLUE)
    rich(s, L + 0.14, y + 0.02, W - 0.28, h - 0.04, msg, pt=HD, color=WHITE, anchor=MIDA)
    return y


def wedge(s, x1, ya, yb, x2, yc, yd, fill=PALE):
    fb = s.shapes.build_freeform(Inches(x1), Inches(ya))
    fb.add_line_segments([(Inches(x2), Inches(yc)), (Inches(x2), Inches(yd)), (Inches(x1), Inches(yb))], close=True)
    sh = fb.convert_to_shape()
    sh.shadow.inherit = False
    sh.fill.solid()
    sh.fill.fore_color.rgb = rgb(fill)
    sh.line.fill.background()
    return sh


# ---------- native table with thin rules ----------
def _border(cell, side, color, w):
    tc = cell._tc.get_or_add_tcPr()
    tag = qn("a:" + side)
    for e in tc.findall(tag):
        tc.remove(e)
    ln = etree.Element(tag)
    ln.set("w", str(int(w * 12700)))
    ln.set("cap", "flat")
    ln.set("cmpd", "sng")
    if color is None:
        etree.SubElement(ln, qn("a:noFill"))
    else:
        etree.SubElement(etree.SubElement(ln, qn("a:solidFill")), qn("a:srgbClr")).set("val", color)
    order = ["lnL", "lnR", "lnT", "lnB"]
    pos = sum(1 for k in order[:order.index(side)] if tc.find(qn("a:" + k)) is not None)
    tc.insert(pos, ln)


def grid(s, rows, x, y, col_w, row_h, pt=B, aligns=None, fills=None, colors=None, head_row=True, bold_first=False, head_color=BLUE, mx=0.05, gaps=None):
    """Native table: bold coloured header on a rule, thin grey rules between rows. Cells take **bold** markup.
    fills and colors: {(row, col): hex} with a col of None meaning the whole row. gaps: white rules between heat cells."""
    nr, nc = len(rows), len(rows[0])
    hs = row_h if isinstance(row_h, (list, tuple)) else [row_h] * nr
    gf = s.shapes.add_table(nr, nc, Inches(x), Inches(y), Inches(sum(col_w)), Inches(sum(hs)))
    t = gf.table
    tbl = t._tbl
    st = tbl.tblPr.find(qn("a:tableStyleId"))
    if st is not None:
        st.text = "{2D5ABB26-0587-4C30-8999-92F81FD0307C}"
    tbl.tblPr.set("firstRow", "0")
    tbl.tblPr.set("bandRow", "0")
    fills, colors = fills or {}, colors or {}
    for i, cw in enumerate(col_w):
        t.columns[i].width = Inches(cw)
    for r in range(nr):
        t.rows[r].height = Inches(hs[r])
        hd = head_row and r == 0
        for c in range(nc):
            cell = t.cell(r, c)
            cell.margin_left = cell.margin_right = Inches(mx)
            cell.margin_top = cell.margin_bottom = Inches(0.01)
            cell.vertical_anchor = MIDA
            v = rows[r][c]
            v = "" if v is None else v
            col = colors.get((r, c), colors.get((r, None), head_color if hd else INK))
            p = cell.text_frame.paragraphs[0]
            cell.text_frame.word_wrap = True
            p.alignment = (aligns[c] if aligns else (LEFT if c == 0 else CEN))
            _fill_par(p, v, pt, col, bold=hd or (bold_first and c == 0))
            need = lines_needed(plain(v), pt, hd, col_w[c] - 2 * mx) * pt * 1.2 / 72 + 0.03
            if need > hs[r] + 0.01:
                STATE["warn"].append(f"FIT slide {STATE['slide']}: table cell needs {need:.2f} in, row {hs[r]:.2f}: {plain(v)[:40]}")
            f = fills.get((r, c), fills.get((r, None)))
            if f:
                cell.fill.solid()
                cell.fill.fore_color.rgb = rgb(f)
            else:
                cell.fill.background()
            heat = gaps and (r, c) in gaps
            _border(cell, "lnL", WHITE if heat else None, 1.5 if heat else 0)
            _border(cell, "lnR", WHITE if heat else None, 1.5 if heat else 0)
            _border(cell, "lnT", WHITE if heat else None, 1.5 if heat else 0)
            _border(cell, "lnB", WHITE if heat else (head_color if hd else LGREY), 1.5 if heat else (1 if hd else 0.5))
    return t


# ---------- chart helpers ----------
def chart(s, spec, x, y, w, h, plot=None):
    """Kit chart, then quiet labels: plain weight, and no wrapping in narrow charts."""
    ch = kit_chart(s, spec, x, y, w, h, plot=plot)
    fix_labels(ch)
    return ch


def fix_labels(ch):
    cs = ch._chartSpace
    for dl in cs.iter(qn("c:dLbls"), qn("c:dLbl")):
        for bp in dl.iter(qn("a:bodyPr")):
            bp.set("wrap", "none")
        for rp in dl.iter(qn("a:defRPr")):
            rp.set("b", "0")


def bars(s, cats, vals, x, y, w, h, plot, colors=None, fmt="0", kind="bar", amax=None, amin=0, gapw=45, font=B, labels=True):
    spec = dict(kind=kind, categories=cats, series=[{"name": "Value", "values": vals}], colors=[BLUE], legend=False, gap=gapw, font=font,
                number_format=fmt, axis_min=amin, axis_max=amax, labels=labels)
    if colors:
        spec["point_colors"] = {str(i): c for i, c in enumerate(colors) if c}
    ch = chart(s, spec, x, y, w, h, plot=plot)
    if kind == "bar":
        ch.category_axis.reverse_order = True
    ch.category_axis.tick_labels.font.size = Pt(font)
    return ch


def waterfall(s, steps, x, y, w, h, plot=(0.01, 0.1, 0.98, 0.76), fmt="{:.1f}", hide_cats=False, gapw=40, font=B, amax=None, sign=True):
    """Native stacked column with an invisible base. Labels are drawn above each bar from the plot geometry."""
    run, spans = 0, []
    for st in steps:
        k = st.get("kind", "delta")
        if k == "total":
            a, b = 0, st["value"] if st.get("value") is not None else run
            run = b
        else:
            a, b = run, run + st["value"]
            run = b
        spans.append((min(a, b), max(a, b), st, k))
    top = amax or max(q[1] for q in spans) * 1.04
    spec = dict(kind="stacked_column", categories=[st["name"] for st in steps], series=[{"name": "Base", "values": [q[0] for q in spans]}, {"name": "Step", "values": [q[1] - q[0] for q in spans]}],
                colors=["none", BLUE], legend=False, labels=False, gap=gapw, axis_min=0, axis_max=top, font=font, number_format="0.0", hide_categories=hide_cats)
    ch = chart(s, spec, x, y, w, h, plot=plot)
    ch.category_axis.tick_labels.font.size = Pt(font)
    px, py, pw, ph = plot
    slot = w * pw / len(spans)
    out = []
    for i, (lo, hi, st, k) in enumerate(spans):
        col = st.get("color") or (BLUE if k == "total" else (SLATE if st["value"] < 0 else MID))
        paint_point(ch.plots[0].series[1], i, col)
        lx = x + w * px + slot * i
        yt = y + h * py + h * ph * (1 - hi / top)
        yb = y + h * py + h * ph * (1 - lo / top)
        lab = st.get("label")
        if lab is None:
            v = st.get("value") if st.get("value") is not None else hi
            lab = (("+" if v > 0 and sign else "") + fmt.format(v)) if k != "total" else fmt.format(v)
        rich(s, lx - 0.1, yt - 0.23, slot + 0.2, 0.22, lab, pt=font, align=CEN, anchor=MSO_ANCHOR.BOTTOM, inset=0)
        out.append(dict(x=lx, w=slot, top=yt, bot=yb))
    return out


def col_geom(x, w, plot, n, gapw):
    """Left and right of bar i in a column chart with the given plot and gap width."""
    px, _, pw, _ = plot
    slot = w * pw / n
    bw = slot / (1 + gapw / 100)
    return [(x + w * px + slot * i + (slot - bw) / 2, x + w * px + slot * i + (slot + bw) / 2) for i in range(n)]


def stack_col(s, segs, x, y, w, h, gapw=8):
    """One stacked column that fills its box. Returns the y of each segment edge, bottom up, and the bar's left and right."""
    total = sum(g["value"] for g in segs)
    plot = (0.0, 0.0, 1.0, 1.0)
    spec = dict(kind="stacked_column", categories=["Total"], series=[{"name": g["name"], "values": [g["value"]]} for g in segs], colors=[g["color"] for g in segs],
                legend=False, labels=False, gap=gapw, axis_min=0, axis_max=total, font=B, hide_categories=True)
    chart(s, spec, x, y, w, h, plot=plot)
    acc, edges = 0, [y + h]
    for g in segs:
        acc += g["value"]
        edges.append(y + h * (1 - acc / total))
    (l, r), = col_geom(x, w, plot, 1, gapw)
    return edges, l, r


# ---------- shared drawing ----------
def strip(s, x, y, w, h, t, fill=NAVY, color=WHITE):
    """One message on a solid strip."""
    shape(s, MSO_SHAPE.RECTANGLE, x, y, w, h, fill=fill)
    rich(s, x + 0.16, y + 0.02, w - 0.32, h - 0.04, t, color=color, anchor=MIDA)


def link(s, a, b, color=SLATE, lw=1.0):
    c = kit_link(s, a, b, 3, 1, color=color, lw=lw, arrow=False)
    etree.SubElement(c._element.spPr, qn("a:effectLst"))
    return c


def icon(s, kind, x, y, d=0.44, bg=BLUE, fg=WHITE):
    """One icon style: a solid disc with a simple white glyph made of native shapes."""
    shape(s, MSO_SHAPE.OVAL, x, y, d, d, fill=bg).name = "Icon " + kind

    def g(k, fx, fy, fw, fh, fill=fg, rot=0, line=None):
        sh = shape(s, k, x + fx * d, y + fy * d, fw * d, fh * d, fill=fill, line=line, lw=0.75)
        sh.rotation = rot
        sh.name = "Icon " + kind
        return sh
    M = MSO_SHAPE
    if kind == "child":
        g(M.OVAL, 0.39, 0.18, 0.22, 0.22)
        g(M.ROUND_2_SAME_RECTANGLE, 0.31, 0.44, 0.38, 0.34)
    elif kind == "growth":
        g(M.RECTANGLE, 0.24, 0.56, 0.13, 0.18)
        g(M.RECTANGLE, 0.43, 0.42, 0.13, 0.32)
        g(M.RECTANGLE, 0.62, 0.26, 0.13, 0.48)
    elif kind == "ship":
        g(M.TRAPEZOID, 0.18, 0.52, 0.64, 0.2, rot=180)
        g(M.RECTANGLE, 0.36, 0.3, 0.26, 0.2)
    elif kind == "tag":
        g(M.PENTAGON, 0.2, 0.34, 0.6, 0.32, rot=180)
        g(M.OVAL, 0.3, 0.46, 0.08, 0.08, fill=bg)
    elif kind == "doc":
        g(M.FOLDED_CORNER, 0.3, 0.2, 0.4, 0.58)
    elif kind == "star":
        g(M.STAR_5_POINT, 0.18, 0.18, 0.64, 0.64)
    elif kind == "kit":
        g(M.CUBE, 0.25, 0.25, 0.5, 0.5, line=bg)
    elif kind == "factory":
        g(M.RECTANGLE, 0.22, 0.5, 0.56, 0.26)
        g(M.RIGHT_TRIANGLE, 0.22, 0.32, 0.28, 0.19, rot=0)
        g(M.RIGHT_TRIANGLE, 0.5, 0.32, 0.28, 0.19, rot=0)
    elif kind == "coins":
        for fy in (0.56, 0.42, 0.28):
            g(M.OVAL, 0.27, fy, 0.46, 0.18, line=bg)
    elif kind == "cart":
        g(M.TRAPEZOID, 0.22, 0.3, 0.56, 0.28, rot=180)
        g(M.OVAL, 0.32, 0.64, 0.12, 0.12)
        g(M.OVAL, 0.56, 0.64, 0.12, 0.12)
    elif kind == "repeat":
        g(M.CIRCULAR_ARROW, 0.12, 0.12, 0.76, 0.76)
    elif kind == "question":
        rich(s, x, y, d, d, "?", color=fg, bold=True, align=CEN, anchor=MIDA, inset=0)


def ring(s, x, y, d, value, color=BLUE, rest=MIST, hole=72):
    """Native doughnut used as a gauge."""
    spec = dict(kind="doughnut", categories=["Value", "Rest"], series=[{"name": "Share", "values": [value, 100 - value]}], labels=False, legend=False, font=B)
    ch = chart(s, spec, x, y, d, d, plot=(0.02, 0.02, 0.96, 0.96))
    se = ch.plots[0].series[0]
    for k, c in enumerate((color, rest)):
        pt_ = se.points[k]
        pt_.format.fill.solid()
        pt_.format.fill.fore_color.rgb = rgb(c)
        pt_.format.line.fill.background()
    dc = ch._chartSpace.find(qn("c:chart")).find(qn("c:plotArea")).find(qn("c:doughnutChart"))
    hs = dc.find(qn("c:holeSize"))
    if hs is None:
        hs = etree.SubElement(dc, qn("c:holeSize"))
    hs.set("val", str(hole))
    return ch


def mosaic(s, cols, x, y, w, h, gapw=0.025):
    """True mosaic from native shapes: width is the column's size, each stack fills 100%.
    cols: [{name, size, segments: [{name, value, color, label?, ink?}] bottom up}]. Returns each column's left and width."""
    tot = sum(c["size"] for c in cols)
    cx, out = x, []
    for c in cols:
        bw = w * c["size"] / tot
        yy = y + h
        st = sum(g["value"] for g in c["segments"])
        for g in c["segments"]:
            if not g["value"]:
                continue
            sh_h = h * g["value"] / st
            yy -= sh_h
            sh = shape(s, MSO_SHAPE.RECTANGLE, cx, yy, bw - gapw, max(sh_h - gapw, 0.012), fill=g["color"])
            sh.name = f"{c['name']} {g['name']}"
            if g.get("label"):
                rich(s, cx, yy - 0.05, bw - gapw, max(sh_h - gapw, 0.0) + 0.1, g["label"], color=g.get("ink", INK), align=CEN, anchor=MIDA, inset=0)
        out.append((cx, bw - gapw))
        cx += bw
    return out


# ---------- 1 market to true area ----------
def middle_market_zoom(s, d):
    D = d["diameter"]
    cx0 = L + 0.05
    top = (TOP + BOT - D) / 2
    by = top + D
    big = shape(s, MSO_SHAPE.OVAL, cx0, top, D, D, fill=BLUE)
    big.name = "US toys, true area"
    vals = d["values"]
    d2 = D * math.sqrt(vals[1] / vals[0])
    d3 = D * math.sqrt(vals[2] / vals[0])
    x2 = cx0 + D / 2 - d2 / 2
    y2 = by - d2 - 0.26
    shape(s, MSO_SHAPE.OVAL, x2, y2, d2, d2, fill=PALE2).name = "US STEM, true area"
    x3 = x2 + d2 / 2 - d3 / 2
    y3 = y2 + d2 / 2 - d3 / 2
    shape(s, MSO_SHAPE.OVAL, x3, y3, d3, d3, fill=RED).name = "Smartivity US, true area"
    rich(s, cx0 + D / 2 - 1.2, top + D * 0.3, 2.4, 0.46, d["inside"], color=WHITE, align=CEN, anchor=MIDA)
    rx = L + D + 1.0
    rw = R_ - rx
    rows = d["rows"]
    ys = [top, top + 0.84, top + 1.68]
    ends = [(cx0 + D * 0.85, top + D * 0.15), (x2 + d2 * 0.95, y2 + d2 * 0.3), (x3 + d3, y3 + d3 / 2)]
    for r, y, e in zip(rows, ys, ends):
        hot = r.get("hot")
        rule(s, e[0], e[1], rx - 0.08, y + 0.3, color=RED if hot else SLATE, lw=0.75)
        shape(s, MSO_SHAPE.OVAL, rx, y + 0.21, 0.18, 0.18, fill=r["key"]).name = "Key"
        rich(s, rx + 0.28, y, 2.4, 0.6, [r["value"]], pt=BIG, color=RED if hot else BLUE, bold=True, anchor=MIDA)
        rich(s, rx + 2.75, y, rw - 2.75, 0.6, r["text"], anchor=MIDA)
        rule(s, rx, y + 0.72, R_, y + 0.72, color=LGREY, lw=0.5)
    py = by - 0.8
    shape(s, MSO_SHAPE.RECTANGLE, rx, py, rw, 0.8, fill=NAVY)
    rich(s, rx + 0.2, py, 1.0, 0.8, [d["big"]], pt=BIG, color=WHITE, bold=True, anchor=MIDA)
    rich(s, rx + 1.2, py + 0.06, rw - 1.4, 0.68, d["big_label"], color=PALE, anchor=MIDA)


# ---------- 2 waterfall with a ring callout and icon rows ----------
def middle_driver_board(s, d):
    lw = 6.1
    bot = BOT - 0.66
    head(s, L, TOP + 0.04, lw, d["wf_title"])
    wy = TOP + 0.36
    waterfall(s, d["wf"], L, wy, lw, bot - wy, plot=(0.01, 0.08, 0.98, 0.82), gapw=55, amax=d["wf_max"])
    c = 1.5
    shape(s, MSO_SHAPE.OVAL, L + 0.1, wy + 0.1, c, c, fill=NAVY)
    rich(s, L + 0.1, wy + 0.34, c, 0.5, [d["wf_big"]], pt=BIG, color=WHITE, bold=True, align=CEN, anchor=MIDA)
    rich(s, L + 0.25, wy + 0.82, c - 0.3, 0.4, d["wf_text"], color=PALE, align=CEN)
    rx = L + lw + 0.5
    rw = R_ - rx
    head(s, rx, TOP + 0.04, rw, d["table_title"])
    rows = d["rows"]
    y0 = TOP + 0.5
    rh = (bot - y0) / len(rows)
    for i, r in enumerate(rows):
        y = y0 + i * rh
        icon(s, r["icon"], rx, y + (rh - 0.1) / 2 - 0.27, 0.54)
        rich(s, rx + 0.72, y, rw - 1.6, rh - 0.1, [f"**{r['name']}**", r["text"]], anchor=MIDA)
        rich(s, R_ - 0.85, y, 0.85, rh - 0.1, r["read"], align=RIGHT, anchor=MIDA)
    strip(s, L, BOT - 0.48, W, 0.42, d["so_what"])


# ---------- 3 staircase ----------
def middle_play_map(s, d):
    lw = 8.0
    c = d["stairs"]
    head(s, L, TOP + 0.04, lw, d["stairs_title"])
    y0 = TOP + 0.36
    hh = BOT - 0.08 - y0
    plot = (0.0, 0.08, 1.0, 0.8)
    mx = d["max"]
    gapw = 14
    ch = bars(s, [r["name"] for r in c], [r["value"] for r in c], L, y0, lw, hh, plot, colors=[r["color"] for r in c], kind="column", gapw=gapw, amax=mx, labels=False)
    slot = lw / len(c)
    for i, r in enumerate(c):
        yy = y0 + hh * plot[1] + hh * plot[3] * (1 - r["value"] / mx)
        rich(s, L + slot * i, yy - 0.25, slot, 0.23, r["label"], align=CEN, anchor=MSO_ANCHOR.BOTTOM, inset=0, color=RED if r["color"] == RED else INK, bold=r["color"] == RED)
    cc = 1.6
    shape(s, MSO_SHAPE.OVAL, L + 0.2, y0 + 0.15, cc, cc, fill=NAVY)
    rich(s, L + 0.2, y0 + 0.4, cc, 0.5, [d["ring_big"]], pt=BIG, color=WHITE, bold=True, align=CEN, anchor=MIDA)
    rich(s, L + 0.35, y0 + 0.88, cc - 0.3, 0.44, d["ring_text"], color=PALE, align=CEN)
    rx = L + lw + 0.5
    rw = R_ - rx
    ts = d["tiles"]
    ty0 = TOP + 0.5
    th = (BOT - 0.08 - ty0) / len(ts)
    for i, t_ in enumerate(ts):
        y = ty0 + i * th
        icon(s, t_["icon"], rx, y + 0.06, 0.62)
        rich(s, rx + 0.76, y + 0.02, rw - 0.76, 0.7, [t_["v"]], pt=BIG, color=BLUE, bold=True, anchor=MIDA)
        rich(s, rx, y + 0.84, rw, th - 1.0, [t_["k"], t_["t"]], after=2)
        if i:
            rule(s, rx, y - 0.04, R_, y - 0.04, color=LGREY)


# ---------- 4 unit economics ----------
def middle_kit_channel(s, d):
    lw = 6.1
    head(s, L, TOP + 0.04, lw, d["kit_title"])
    k = d["kits"]
    cost = d["cost_names"]
    names_w = 1.5
    cx, cw = L + names_w, lw - names_w
    cy = TOP + 0.36
    chh = 3.1
    n = len(k)
    leg_h = 0.42
    series = [{"name": nm, "values": [r["split"][i] for r in k]} for i, nm in enumerate(cost)]
    cols = d["cost_colors"]
    spec = dict(kind="stacked_bar", categories=[r["name"] for r in k], series=series, colors=cols, legend=True, labels=False, gap=135, axis_min=0, axis_max=100, font=B, hide_categories=True)
    ch = chart(s, spec, cx, cy, cw, chh, plot=(0.0, leg_h / chh, 1.0, 1 - leg_h / chh))
    ch.category_axis.reverse_order = True
    ch.legend.font.size = Pt(B)
    ch.legend.position = XL_LEGEND_POSITION.TOP
    for i, se in enumerate(ch.plots[0].series):
        dl = se.data_labels
        dl.show_value = True
        dl.number_format = '[>=5]0;;;'
        dl.number_format_is_linked = False
        dl.font.size = Pt(B)
        dl.font.color.rgb = rgb(WHITE if cols[i] in (BLUE, DARK, NAVY, GREY) else INK)
    fix_labels(ch)
    slot = (chh - leg_h) / n
    for i, r in enumerate(k):
        rich(s, L, cy + leg_h + slot * i, names_w, slot, r["lines"], anchor=MIDA)
    rx = L + lw + 0.5
    rw = R_ - rx
    head(s, rx, TOP + 0.04, rw, d["curve_title"])
    y0, y1 = cy + 0.1, cy + chh - 0.26
    pos = mosaic(s, d["channels"], rx, y0, rw, y1 - y0)
    for (x, w_), c in zip(pos, d["channels"]):
        rich(s, x, y1 + 0.04, w_, 0.22, c["name"], align=CEN, inset=0)
    y2 = cy + chh + 0.42
    hw = (W - 0.5) / 2
    for i, r in enumerate(d["notes"]):
        x = L + i * (hw + 0.5)
        icon(s, r["icon"], x, y2, 0.54)
        rich(s, x + 0.68, y2 - 0.04, hw - 0.68, 0.62, r["text"], anchor=MIDA)


# ---------- 5 temple ----------
def middle_moat_test(s, d):
    lw = 2.5
    head(s, L, TOP + 0.04, lw, d["peer_title"])
    ps = d["peers"]
    y0 = TOP + 0.42
    rh = (BOT - 0.08 - y0) / len(ps)
    rd = min(rh - 0.14, 1.28)
    for i, p_ in enumerate(ps):
        y = y0 + i * rh
        ring(s, L, y, rd, p_["value"], color=BLUE, rest=PALE2, hole=80)
        rich(s, L, y + rd / 2 - 0.13, rd, 0.26, f"{p_['value']:.1f}%", color=BLUE if i == 0 else INK, bold=i == 0, align=CEN, anchor=MIDA, inset=0)
        rich(s, L + rd + 0.06, y, lw - rd - 0.06, rd, p_["name"], anchor=MIDA)
    rx = L + lw + 0.7
    rw = R_ - rx
    # temple: roof, slim pillars of status, base, and the reading under each pillar
    ry, rhh = TOP + 0.12, 0.74
    shape(s, MSO_SHAPE.ISOSCELES_TRIANGLE, rx, ry, rw, rhh, fill=NAVY).name = "Temple roof"
    rich(s, rx + rw / 2 - 1.9, ry + 0.28, 3.8, 0.44, d["roof"], color=WHITE, align=CEN, anchor=MIDA)
    py = ry + rhh + 0.05
    ph = 2.42
    by = py + ph + 0.05
    shape(s, MSO_SHAPE.RECTANGLE, rx, by, rw, 0.14, fill=NAVY).name = "Temple base"
    pil = d["pillars"]
    slot = rw / len(pil)
    pw = 0.86
    for i, c in enumerate(pil):
        x = rx + slot * i + (slot - pw) / 2
        st = c["read"]
        fill = {"Holds": BLUE, "Partial": PALE2, "Open": None, "Weak": RED}[st]
        h_ = ph * 0.36 if st == "Weak" else ph
        shape(s, MSO_SHAPE.RECTANGLE, x, py + ph - h_, pw, h_, fill=fill, line=None if fill else SLATE, lw=1.25, dash=not fill).name = "Pillar " + c["name"]
        iy = py + 0.2 if st != "Weak" else py + ph - h_ + 0.2
        icon(s, c["icon"], x + pw / 2 - 0.25, iy, 0.5, bg=(WHITE if fill else BLUE), fg=(fill or WHITE))
        col = RED if st == "Weak" else INK
        rich(s, rx + slot * i + 0.04, by + 0.24, slot - 0.08, BOT - 0.08 - by - 0.24, [f"**{c['name']}**, {st.lower()}", c["fact"]], align=CEN, color=col, after=2)


# ---------- 6 zoom from the year into the quarters ----------
def middle_quality(s, d):
    bw = 1.3
    ay = TOP + 0.42
    head(s, L, TOP + 0.04, 8.6, d["hist_title"])
    bh = BOT - 0.1 - ay - 0.3
    z = d["year"]
    tot = sum(g["value"] for g in z["segments"])
    y = ay + bh
    for g in z["segments"]:
        h_ = bh * g["value"] / tot
        y -= h_
        shape(s, MSO_SHAPE.RECTANGLE, L, y, bw, h_ - 0.02, fill=g["color"]).name = "FY26 " + g["name"]
        rich(s, L + 0.05, y, bw - 0.1, h_ - 0.02, g["label"], color=g.get("ink", WHITE), align=CEN, anchor=MIDA, inset=0)
    rich(s, L, ay + bh + 0.04, bw, 0.22, z["name"], align=CEN, inset=0)
    qx = L + bw + 0.9
    qw = 8.89 - qx
    rev_h = bh * 0.68
    q = d["quarters"]
    qplot = (0.0, 0.09, 1.0, 0.8)
    qtop = ay + rev_h * qplot[1]
    qbot = ay + rev_h * (qplot[1] + qplot[3])
    wedge(s, L + bw, ay, ay + bh, qx, qtop, qbot)
    spec = dict(kind="stacked_column", categories=q["categories"], series=q["series"], colors=[BLUE, PALE2], legend=True, labels=False, gap=40, axis_min=0, axis_max=q["max"], font=B, number_format="0.0")
    ch = chart(s, spec, qx, ay, qw, rev_h, plot=qplot)
    ch.legend.font.size = Pt(B)
    ch.category_axis.tick_labels.font.size = Pt(B)
    n = len(q["totals"])
    slot = qw / n
    for i, v in enumerate(q["totals"]):
        yy = qtop + (qbot - qtop) * (1 - v / q["max"])
        rich(s, qx + slot * i, yy - 0.22, slot, 0.21, f"{v:.1f}", align=CEN, anchor=MSO_ANCHOR.BOTTOM, inset=0)
    ey = ay + rev_h + 0.1
    eh = BOT - 0.1 - ey
    xd = qx + slot * (n - 1)
    rule(s, xd, ay + 0.3, xd, BOT - 0.12, color=SLATE, lw=0.75, dash=True)
    e = d["ebitda"]
    colors = [RED if v == max(e["values"]) else (SLATE if v < 0 else PALE2) for v in e["values"]]
    spec = dict(kind="column", categories=q["categories"], series=[{"name": "EBITDA", "values": e["values"]}], colors=[SLATE], legend=False, gap=40, font=B, number_format='0.0;-0.0', axis_min=e["min"], axis_max=e["max"],
                hide_categories=True, point_colors={str(i): c for i, c in enumerate(colors)})
    chart(s, spec, qx, ey, qw, eh, plot=(0.0, 0.02, 1.0, 0.96))
    rich(s, qx, ey - 0.02, 1.7, 0.22, d["ebitda_label"], color=BLUE, bold=True, inset=0)
    rx = 9.3
    rw = R_ - rx
    head(s, rx, TOP + 0.04, rw, d["test_title"])
    rows = d["tests"]
    y0 = TOP + 0.5
    rh = (BOT - 0.1 - y0) / len(rows)
    for i, r in enumerate(rows):
        y = y0 + i * rh
        icon(s, r["icon"], rx, y + 0.04, 0.52)
        rich(s, rx + 0.66, y, rw - 0.66, rh - 0.1, [f"**{r['name']}**", r["text"]])


# ---------- 7 issue tree ----------
def middle_issue_tree(s, d):
    groups = d["groups"]
    n = sum(len(g["leaves"]) for g in groups)
    hy = TOP + 0.04
    y0 = hy + 0.34
    bot = BOT - 0.56
    rh = (bot - y0) / n
    gx, gw = L + 2.45, 2.0
    lx, lw_ = gx + gw + 0.6, 1.75
    bx = lx + lw_ + 0.1
    cx = R_ - 0.95
    bw = cx - bx - 0.65
    for x, w_, t, al in ((gx, gw + 0.55, d["heads"][0], LEFT), (lx, lw_, d["heads"][1], LEFT), (bx, bw + 0.3, d["heads"][2], LEFT), (cx, 0.95, d["heads"][3], RIGHT)):
        rich(s, x, hy, w_, 0.25, t, pt=B, color=BLUE, bold=True, anchor=MIDA, align=al, inset=0)
    root = shape(s, MSO_SHAPE.RECTANGLE, L, (y0 + bot) / 2 - 0.62, 1.95, 1.24, fill=NAVY)
    root.name = "Root question"
    rich(s, L + 0.1, (y0 + bot) / 2 - 0.6, 1.75, 1.2, d["root"], color=WHITE, anchor=MIDA, align=CEN)
    mx = max(l["value"] for g in groups for l in g["leaves"])
    i = 0
    for g in groups:
        hot = g.get("hot")
        m = y0 + rh * (i + len(g["leaves"]) / 2)
        node = shape(s, MSO_SHAPE.RECTANGLE, gx, m - 0.31, gw, 0.62, fill=BLUE if hot else PALE2)
        node.name = "Branch " + plain(g["name"])
        rich(s, gx + 0.08, m - 0.3, gw - 0.16, 0.6, [g["name"], g["sub"]], anchor=MIDA, color=WHITE if hot else INK)
        link(s, root, node, color=BLUE if hot else SLATE, lw=g["share"] * 0.13)
        for lf in g["leaves"]:
            y = y0 + rh * i
            i += 1
            lit = lf.get("hot")
            tb = rich(s, lx, y + rh / 2 - 0.13, lw_, 0.26, lf["name"], anchor=MIDA, bold=bool(lit), color=BLUE if lit else INK)
            link(s, node, tb, color=BLUE if lit else SLATE, lw=max(lf["value"] * 0.16, 0.75))
            w_ = max(bw * lf["value"] / mx, 0.04)
            shape(s, MSO_SHAPE.RECTANGLE, bx, y + rh / 2 - 0.11, w_, 0.22, fill=BLUE if lit else (MID if hot else PALE2))
            rich(s, bx + w_ + 0.05, y, 0.6, rh, f"{lf['value']:.1f}", anchor=MIDA, inset=0, bold=bool(lit), color=BLUE if lit else INK)
            rich(s, cx, y, 0.95, rh, lf["chg"], anchor=MIDA, align=RIGHT, inset=0)
    strip(s, L, BOT - 0.46, W, 0.4, d["so_what"])


# ---------- 8 slope with a ring panel ----------
def middle_channel_heat(s, d):
    lw = 7.2
    head(s, L, TOP + 0.04, lw, d["heat_title"])
    a = d["lines"]
    cy = TOP + 0.36
    chh = BOT - 0.08 - cy
    plot = (0.09, 0.03, 0.62, 0.87)
    mx = d["max"]
    spec = dict(kind="line", categories=d["years"], series=[{"name": r["name"], "values": r["values"]} for r in a], colors=[r["color"] for r in a], legend=False, labels=False, font=B, axis_min=0, axis_max=mx)
    ch = chart(s, spec, L, cy, lw, chh, plot=plot)
    ch.category_axis.tick_labels.font.size = Pt(B)
    for se, r in zip(ch.plots[0].series, a):
        se.format.line.width = Pt(r.get("lw", 2.25))
        se.marker.size = 9 if r.get("lw", 2.25) > 3 else 7
        se.marker.style = CIRCLE_MARK
        se.marker.format.line.color.rgb = rgb(r["color"])
    slot = lw * plot[2] / 3
    x_first = L + lw * plot[0] + slot / 2
    x_last = L + lw * plot[0] + slot * 2.5

    def yv(v):
        return cy + chh * plot[1] + chh * plot[3] * (1 - v / mx)
    for r in a:
        v0, v2 = r["values"][0], r["values"][-1]
        rich(s, x_first - 0.72, yv(v0) - 0.11 + r.get("dy0", 0), 0.6, 0.22, f"{pct(v0)}", align=RIGHT, anchor=MIDA, inset=0, color=r["ink"])
        rich(s, x_last + 0.14, yv(v2) - 0.11 + r.get("dy", 0), 2.2, 0.22, f"{r['name']} {pct(v2)}", anchor=MIDA, inset=0, color=r["ink"], bold=r.get("bold", False))
    rx = L + lw + 0.5
    rw = R_ - rx
    py = TOP + 0.04
    rd = 1.56
    ph = rd + 0.3
    shape(s, MSO_SHAPE.RECTANGLE, rx, py, rw, ph, fill=NAVY)
    ring(s, rx + 0.15, py + 0.15, rd, d["ring"], color=MID, rest=DARK)
    rich(s, rx + 0.15, py + 0.15 + rd / 2 - 0.26, rd, 0.52, [d["ring_big"]], pt=BIG, color=WHITE, bold=True, align=CEN, anchor=MIDA, inset=0)
    rich(s, rx + rd + 0.3, py + 0.15, rw - rd - 0.45, rd, d["ring_text"], color=PALE, anchor=MIDA)
    y = py + ph + 0.3
    rows = d["reads"]
    rh = (BOT - 0.1 - y) / len(rows)
    for i, r in enumerate(rows):
        yy = y + i * rh
        icon(s, r["icon"], rx, yy + rh / 2 - 0.27, 0.54)
        rich(s, rx + 0.7, yy, rw - 0.7, rh, r["text"], anchor=MIDA)


STRUCTURES = {
    "middle_market_zoom": middle_market_zoom,
    "middle_driver_board": middle_driver_board,
    "middle_play_map": middle_play_map,
    "middle_kit_channel": middle_kit_channel,
    "middle_moat_test": middle_moat_test,
    "middle_quality": middle_quality,
    "middle_issue_tree": middle_issue_tree,
    "middle_channel_heat": middle_channel_heat,
}
