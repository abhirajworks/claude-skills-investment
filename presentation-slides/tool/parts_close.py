"""Close of the Smartivity deck: the plan, risks, the transaction and the disclaimer.

Round 3 layout: one hero visual a slide, all native shapes and charts.
  close_plan_board   rising columns, the last one opening into what makes it up
  close_lever_board  circles drawn to true area, for channels and for cost levers
  close_risk_ledger  colour panel for the big exposure, gauges for the FY26 tests
  close_stress_lab   half ring gauge for the breakeven beside solid bars
  close_funds_deal   Sankey of every rupee in the model, band height to scale
  close_exit_returns decision tree with one lit path, then exit routes with icons
  close_why_now      dated chevrons, then three solid number tiles
  close_ask_gates    flowchart with go, rework and stop, then the ask and the round split
  close_disclaimer   plain words notice

Text in spec fields may carry **bold** and __italic__. "To confirm" prints in red and goes on the gap list.
"""
import re

from pptx.enum.chart import XL_MARKER_STYLE

from kit import *  # noqa: F401,F403
from kit import STATE

SMALL, BODY, HEAD, BIG = 9, 11, 11, 28
MARK = re.compile(r"(\*\*.+?\*\*|__.+?__)")
TINT = "F4F7F9"
LEFT, CENTER, RIGHT = PP_ALIGN.LEFT, PP_ALIGN.CENTER, PP_ALIGN.RIGHT
MIDDLE, TOPA, BOTTOM = MSO_ANCHOR.MIDDLE, MSO_ANCHOR.TOP, MSO_ANCHOR.BOTTOM


# ---------- helpers ----------
def plain(t):
    return re.sub(r"\*\*|__", "", str(t))


def add_runs(p, t, pt, color, bold=False, italic=False, gapc=RED):
    """One paragraph of marked-up text. To confirm is logged and coloured."""
    for part in MARK.split(str(t)):
        if not part:
            continue
        b, i = bold, italic
        if part.startswith("**"):
            part, b = part[2:-2], True
        elif part.startswith("__"):
            part, i = part[2:-2], True
        for piece in re.split(f"({GAP})", part):
            if not piece:
                continue
            r = p.add_run()
            r.text = piece
            f = r.font
            f.name, f.size, f.bold, f.italic = FONT, Pt(pt), b or piece == GAP, i
            f.color.rgb = rgb(gapc if piece == GAP else color)
            if piece == GAP:
                STATE["gaps"].append(f"Slide {STATE['slide']} ({STATE['title'][:50]}): {STATE.get('what') or plain(t)[:70]}")


def as_paras(paras):
    if isinstance(paras, (str, int, float)):
        paras = [paras]
    return [p if isinstance(p, dict) else {"t": p} for p in paras]


def height_of(paras, width, pt):
    h = 0
    for p in paras:
        z = p.get("pt", pt)
        h += lines_needed(plain(p["t"]), z, bool(p.get("bold")), width * 0.97) * z * 1.2 / 72 + p.get("space", 0) / 72
    return h


def write(tf, paras, pt, color, align, gapc, bold=False, italic=False):
    tf.word_wrap = True
    for n, p in enumerate(paras):
        para = tf.paragraphs[0] if n == 0 else tf.add_paragraph()
        para.alignment = p.get("align", align)
        if p.get("space"):
            para.space_after = Pt(p["space"])
        add_runs(para, p["t"], p.get("pt", pt), p.get("color", color), p.get("bold", bold), p.get("italic", italic), gapc)


def rt(s, x, y, w, h, paras, pt=BODY, color=INK, align=LEFT, anchor=TOPA, inset=0.03, bold=False, italic=False, gapc=RED):
    """Text at a fixed size. It never shrinks: a FIT line prints if it will not fit."""
    paras = as_paras(paras)
    tb = s.shapes.add_textbox(Inches(x), Inches(y), Inches(w), Inches(h))
    tf = tb.text_frame
    tf.margin_left = tf.margin_right = Inches(inset)
    tf.margin_top = tf.margin_bottom = Inches(0.01)
    tf.vertical_anchor = anchor
    write(tf, paras, pt, color, align, gapc, bold, italic)
    if height_of(paras, w - 2 * inset, pt) > h + 0.03:
        STATE["warn"].append(f"FIT slide {STATE['slide']}: {plain(paras[0]['t'])[:60]}")
    return tb


def rb(s, x, y, w, h, paras=None, fill=None, line=None, lw=0.75, pt=BODY, color=INK, align=LEFT, anchor=MIDDLE, inset=0.07, kind=MSO_SHAPE.RECTANGLE,
       bold=False, dash=False, gapc=RED):
    sh = shape(s, kind, x, y, w, h, fill, line, lw, dash)
    if paras is not None:
        paras = as_paras(paras)
        tf = sh.text_frame
        tf.margin_left = tf.margin_right = Inches(inset)
        tf.margin_top = tf.margin_bottom = Inches(0.02)
        tf.vertical_anchor = anchor
        write(tf, paras, pt, color, align, gapc, bold)
        if height_of(paras, w - 2 * inset, pt) > h:
            STATE["warn"].append(f"FIT slide {STATE['slide']}: {plain(paras[0]['t'])[:60]}")
    return sh


def flat(c):
    """Connectors inherit a theme shadow. An empty effect list removes it."""
    etree.SubElement(c._element.spPr, qn("a:effectLst"))
    return c


def rule(s, x1, y1, x2, y2, color=LGREY, w=0.75, dash=False):
    c = s.shapes.add_connector(MSO_CONNECTOR.STRAIGHT, Inches(x1), Inches(y1), Inches(x2), Inches(y2))
    c.line.color.rgb = rgb(color)
    c.line.width = Pt(w)
    if dash:
        c.line.dash_style = MSO_LINE.DASH
    return flat(c)


def glue(s, a, b, *args, **kw):
    c = flat(link(s, a, b, *args, **kw))
    for e in c._element.spPr.iter(qn("a:tailEnd")):
        e.set("w", "sm" if kw.get("lw", 1) > 2 else "med")
        e.set("len", "sm" if kw.get("lw", 1) > 2 else "med")
    return c


def head(s, x, y, w, t, color=BLUE):
    """Panel heading with a thin rule under it."""
    rt(s, x, y, w, 0.24, [{"t": t, "bold": True}], pt=HEAD, color=color, anchor=BOTTOM)
    rule(s, x + 0.03, y + 0.26, x + w, y + 0.26, color=color, w=0.75)
    return y + 0.3


def dot(s, x, y, n, d=0.24, fill=BLUE, color=WHITE, pt=SMALL):
    return rb(s, x, y, d, d, [{"t": str(n), "bold": True}], fill=fill, kind=MSO_SHAPE.OVAL, pt=pt, color=color, align=CENTER, inset=0)


def foot(s, msg, h=0.38):
    """Closing band: the so-what across the foot of the slide."""
    rb(s, L, BOT - h, W, h, msg, fill=BLUE, pt=HEAD, color=WHITE, inset=0.14)
    return BOT - h


def edges(cell, top=None, bottom=None):
    tcpr = cell._tc.get_or_add_tcPr()
    n = 0
    for tag, spec in (("a:lnL", None), ("a:lnR", None), ("a:lnT", top), ("a:lnB", bottom)):
        ln = etree.Element(qn(tag))
        if spec:
            ln.set("w", str(int(spec[1] * 12700)))
            ln.set("cap", "flat")
            ln.set("cmpd", "sng")
            etree.SubElement(etree.SubElement(ln, qn("a:solidFill")), qn("a:srgbClr")).set("val", spec[0])
            etree.SubElement(ln, qn("a:prstDash")).set("val", "solid")
        else:
            ln.set("w", "0")
            etree.SubElement(ln, qn("a:noFill"))
        tcpr.insert(n, ln)
        n += 1


def ntable(s, x, y, widths, heights, rows, pt=BODY, margin=0.05, head_fill=None, rule_c=LGREY, align=None):
    """Native table with hairline row rules. A cell is text or a dict: t, fill, color, align, bold, italic, pt, span, anchor, rule."""
    nr, nc = len(rows), len(widths)
    gf = s.shapes.add_table(nr, nc, Inches(x), Inches(y), Inches(sum(widths)), Inches(sum(heights)))
    t = gf.table
    tbl = t._tbl
    st = tbl.tblPr.find(qn("a:tableStyleId"))
    if st is not None:
        st.text = "{2D5ABB26-0587-4C30-8999-92F81FD0307C}"
    tbl.tblPr.set("firstRow", "0")
    tbl.tblPr.set("bandRow", "0")
    for c, w in enumerate(widths):
        t.columns[c].width = Inches(w)
    for r, h in enumerate(heights):
        t.rows[r].height = Inches(h)
    for r, row in enumerate(rows):
        c = 0
        for item in row:
            sp = item if isinstance(item, dict) else {"t": item}
            span = sp.get("span", 1)
            cell = t.cell(r, c)
            if span > 1:
                cell.merge(t.cell(r, c + span - 1))
            hd = head_fill and r == 0
            cell.margin_left = cell.margin_right = Inches(sp.get("margin", margin))
            cell.margin_top = cell.margin_bottom = Inches(0.015)
            cell.vertical_anchor = sp.get("anchor", MIDDLE)
            z = sp.get("pt", pt)
            al = sp.get("align", (align[c] if align else LEFT))
            col = sp.get("color", WHITE if hd else INK)
            paras = as_paras(sp.get("t", ""))
            STATE["what"] = sp.get("what")
            write(cell.text_frame, paras, z, col, al, sp.get("gapc", RED), sp.get("bold", bool(hd)), sp.get("italic", False))
            STATE["what"] = None
            if not plain(paras[0]["t"]).strip():
                etree.SubElement(cell.text_frame.paragraphs[0]._p, qn("a:endParaRPr")).set("sz", "600")
            w = sum(widths[c:c + span]) - 2 * sp.get("margin", margin)
            if height_of(paras, w, z) + 0.03 > heights[r] + 0.005 and sp.get("t") not in ("", None):
                STATE["warn"].append(f"FIT slide {STATE['slide']}: table row {r} col {c}: {plain(paras[0]['t'])[:50]}")
            fill = sp.get("fill", head_fill if hd else None)
            for k in range(span):
                cc = t.cell(r, c + k)
                if fill:
                    cc.fill.solid()
                    cc.fill.fore_color.rgb = rgb(fill)
                else:
                    cc.fill.background()
                edges(cc, bottom=None if sp.get("rule") is False else (sp.get("rule", rule_c), 0.5))
            c += span
    return t


def waterfall(s, x, y, w, h, steps, fmt="{:,.1f}", cat_pt=SMALL, lab_pt=BODY, gap=35, cat_share=0.24, signed=True, room=1.2):
    """Native stacked column with an invisible base. Labels sit on the bars."""
    run, spans = 0, []
    for st in steps:
        if st.get("total"):
            lo, hi = 0, st["value"]
            run = hi
        else:
            lo, hi = sorted((run, run + st["value"]))
            run += st["value"]
        spans.append((lo, hi))
    amax = max(b for _, b in spans) * room
    spec = dict(kind="stacked_column", categories=[st["name"] for st in steps], legend=False, labels=False, gap=gap, axis_min=0, axis_max=amax, font=cat_pt,
                series=[{"name": "Base", "values": [a for a, _ in spans]}, {"name": "Move", "values": [b - a for a, b in spans]}], colors=["none", BLUE], number_format="0.0")
    px, py, pw, ph = 0.01, 0.02, 0.98, 1 - cat_share - 0.02
    ch = chart(s, spec, x, y, w, h, plot=(px, py, pw, ph))
    slot = w * pw / len(steps)
    for i, (st, (lo, hi)) in enumerate(zip(steps, spans)):
        c = st.get("color") or (BLUE if st.get("total") else (MID if st["value"] >= 0 else SLATE))
        paint_point(ch.plots[0].series[1], i, c)
        lx = x + w * px + slot * i
        yy = y + h * py + h * ph * (1 - hi / amax)
        v = st["value"]
        lab = st.get("label") or (fmt.format(v) if st.get("total") or not signed else ("+" if v >= 0 else "-") + fmt.format(abs(v)))
        rt(s, lx - 0.1, yy - 0.2, slot + 0.2, 0.2, [{"t": lab, "bold": True}], pt=lab_pt, align=CENTER, anchor=BOTTOM, inset=0)
    return x + w * px, slot


# ---------- round 3: one hero visual a slide ----------
def hd(t, align=LEFT):
    """Table header cell: blue words over a blue hairline, no fill."""
    return {"t": t, "bold": True, "color": BLUE, "rule": BLUE, "align": align}


def sowhat(s, msg, y=None):
    """One short closing note, on a hairline."""
    y = y if y is not None else BOT - 0.36
    rule(s, L + 0.03, y, R_, y, color=BLUE, w=1)
    rt(s, L, y + 0.04, W, 0.3, msg, pt=BODY, color=BLUE, anchor=MIDDLE)
    return y


def yes_no(s, x, y, t_, w=0.42):
    rt(s, x, y, w, 0.22, [{"t": t_, "bold": True}], pt=SMALL, color=GREY, align=CENTER, anchor=MIDDLE, inset=0)


def fr(s, kind, x, y, w, h, fill):
    sh = s.shapes.add_shape(kind, Inches(x), Inches(y), Inches(w), Inches(h))
    sh.shadow.inherit = False
    sh.fill.solid()
    sh.fill.fore_color.rgb = rgb(fill)
    sh.line.fill.background()
    return sh


def icon(s, name, x, y, d=0.44, bg=BLUE, fg=WHITE):
    """One icon style: a white glyph on a solid disc, all native shapes."""
    fr(s, MSO_SHAPE.OVAL, x, y, d, d, bg)
    u = d / 10
    R, O = MSO_SHAPE.RECTANGLE, MSO_SHAPE.OVAL

    def g(kind, a, b, w, h, c=fg):
        return fr(s, kind, x + a * u, y + b * u, w * u, h * u, c)
    if name == "truck":
        g(R, 1.8, 3.4, 3.8, 3, fg)
        g(R, 5.9, 4.4, 2.3, 2, fg)
        g(O, 2.6, 5.9, 1.5, 1.5, fg)
        g(O, 5.9, 5.9, 1.5, 1.5, fg)
    elif name == "box":
        g(MSO_SHAPE.CUBE, 2.6, 2.6, 4.8, 4.8)
    elif name == "bolt":
        g(MSO_SHAPE.LIGHTNING_BOLT, 2.6, 1.8, 4.8, 6.4)
    elif name == "store":
        g(MSO_SHAPE.TRAPEZOID, 1.9, 2.5, 6.2, 1.9)
        g(R, 2.7, 4.4, 4.6, 3.1)
        g(R, 4.3, 5.4, 1.4, 2.1, bg)
    elif name == "cart":
        sh = g(MSO_SHAPE.TRAPEZOID, 2.2, 2.9, 5.6, 2.8)
        sh.rotation = 180
        g(O, 3, 6.1, 1.4, 1.4)
        g(O, 5.6, 6.1, 1.4, 1.4)
    elif name == "dots":
        for a in (2.2, 4.3, 6.4):
            g(O, a, 4.3, 1.5, 1.5)
    elif name == "office":
        g(R, 3, 2.1, 4, 5.8)
        for a in (3.8, 5.3):
            for b in (3, 4.5):
                g(R, a, b, 0.9, 0.9, bg)
    elif name == "gear":
        g(MSO_SHAPE.GEAR_6, 1.9, 1.9, 6.2, 6.2)
    elif name == "flag":
        g(R, 2.8, 2, 0.6, 6)
        g(MSO_SHAPE.WAVE, 3.4, 2.2, 4, 2.8)
    elif name == "person":
        g(O, 3.8, 2, 2.4, 2.4)
        g(MSO_SHAPE.ROUND_2_SAME_RECTANGLE, 2.7, 4.7, 4.6, 3)
    elif name == "factory":
        g(R, 2, 5, 6, 2.5)
        g(MSO_SHAPE.RIGHT_TRIANGLE, 2, 3, 3, 2)
        g(MSO_SHAPE.RIGHT_TRIANGLE, 5, 3, 3, 2)
    elif name == "paper":
        g(MSO_SHAPE.FOLDED_CORNER, 2.9, 2, 4.2, 6)
    elif name == "case":
        g(MSO_SHAPE.ROUNDED_RECTANGLE, 2, 3.8, 6, 3.8)
        g(R, 3.9, 2.6, 2.2, 1.2)
        g(R, 4.5, 3.2, 1, 0.6, bg)
    elif name == "bars":
        for a, h in ((2.4, 2), (4.4, 3.4), (6.4, 4.8)):
            g(R, a, 7.4 - h, 1.3, h)
    elif name == "stop":
        g(R, 2.7, 4.4, 4.6, 1.2)


def ring(s, x, y, d, share, color, track=LGREY, hole=74):
    """Native doughnut used as a gauge."""
    spec = dict(kind="doughnut", categories=["On", "Off"], series=[{"name": "Share", "values": [share, max(1 - share, 0)]}], legend=False, labels=False, font=SMALL)
    ch = chart(s, spec, x, y, d, d, plot=(0.03, 0.03, 0.94, 0.94))
    se = ch.plots[0].series[0]
    for i, c in enumerate((color, track)):
        p = se.points[i]
        p.format.fill.solid()
        p.format.fill.fore_color.rgb = rgb(c)
        p.format.line.fill.background()
    plot = ch.plots[0]._element
    hs = plot.find(qn("c:holeSize"))
    if hs is None:
        hs = etree.SubElement(plot, qn("c:holeSize"))
    hs.set("val", str(hole))
    return ch


def ribbon(s, x1, a1, b1, x2, a2, b2, fill, n=18):
    """Sankey band between two vertical edges, as one editable freeform."""
    ts = [i / n for i in range(n + 1)]

    def e(v):
        return int(round(v * 914400))

    def sm(t):
        return 3 * t * t - 2 * t ** 3
    top = [(e(x1 + (x2 - x1) * t), e(a1 + (a2 - a1) * sm(t))) for t in ts]
    bot = [(e(x1 + (x2 - x1) * t), e(b1 + (b2 - b1) * sm(t))) for t in reversed(ts)]
    fb = s.shapes.build_freeform(top[0][0], top[0][1], scale=1.0)
    fb.add_line_segments(top[1:] + bot, close=True)
    sh = fb.convert_to_shape()
    sh.shadow.inherit = False
    sh.fill.solid()
    sh.fill.fore_color.rgb = rgb(fill)
    sh.line.fill.background()
    return sh


# ---------- the plan ----------
def close_plan_board(s, d):
    """Rising columns, then the last column opens into what makes it up."""
    y0 = BOT - 0.48
    cw = 7.2
    cy = TOP + 0.1
    chh = y0 - cy
    yrs = d["years"]
    px, py, pw_, ph = 0.01, 0.07, 0.98, 0.84
    amax = 1052 * 1.02
    spec = dict(kind="column", categories=[r[0] for r in yrs], series=[{"name": "Revenue", "values": [r[1] for r in yrs]}], legend=False, labels=True, gap=70, font=BODY, number_format="#,##0.0",
                axis_min=0, axis_max=amax, colors=[BLUE], point_colors={str(len(yrs) - 1): NAVY})
    base_top = cy + chh * py
    base_bot = cy + chh * (py + ph)
    slot = cw * pw_ / len(yrs)
    barw = slot / 1.7
    bx = L + cw * px + slot * (len(yrs) - 0.5) + barw / 2
    bar_top = base_bot - (base_bot - base_top) * 1052 / amax
    dx = L + cw + 0.75
    dw = 1.05
    # wedge first, so the charts sit on it
    e = lambda v: int(round(v * 914400))
    fb = s.shapes.build_freeform(e(bx), e(bar_top), scale=1.0)
    fb.add_line_segments([(e(dx), e(base_top)), (e(dx), e(base_bot)), (e(bx), e(base_bot))], close=True)
    w_ = fb.convert_to_shape()
    w_.shadow.inherit = False
    w_.fill.solid()
    w_.fill.fore_color.rgb = rgb(PALE)
    w_.line.fill.background()
    chart(s, spec, L, cy, cw, chh, plot=(px, py, pw_, ph))
    parts = d["parts"]
    tot = sum(p["value"] for p in parts)
    yy = base_bot
    for p in parts:
        h = (base_bot - base_top) * p["value"] / tot
        yy -= h
        rb(s, dx, yy, dw, h, [{"t": p["label"], "bold": True}], fill=p["color"], pt=BODY, color=WHITE, align=CENTER, inset=0.02)
        rt(s, dx + dw + 0.12, yy + h / 2 - 0.3, R_ - dx - dw - 0.12, 0.6, p["text"], pt=BODY, anchor=MIDDLE, color=p.get("tc", INK))
    # callout on the empty part of the chart
    o = 1.2
    rb(s, L + 0.2, cy + 0.1, o, o, [{"t": d["callout"], "bold": True}], fill=NAVY, kind=MSO_SHAPE.OVAL, pt=BIG, color=WHITE, align=CENTER, inset=0)
    rt(s, L + 1.5, cy + 0.2, 2.9, 1.0, d["callout_text"], pt=BODY, anchor=MIDDLE)
    sowhat(s, d["band"])


def close_lever_board(s, d):
    """Circles drawn to true area: revenue on the left, EBITDA on the right, each on its own scale."""
    y0 = BOT - 0.48
    lw = 8.2
    rx = L + lw + 0.4
    rw = R_ - rx
    y = head(s, L, TOP + 0.04, lw, d["left_title"])
    head(s, rx, TOP + 0.04, rw, d["right_title"])
    h = d["hero"]
    D = 2.9
    k = D / h["size"] ** 0.5
    cy = (y + y0) / 2 - 0.02
    fr(s, MSO_SHAPE.OVAL, L + 0.1, cy - D / 2, D, D, BLUE)
    rt(s, L + 0.3, cy - 0.68, D - 0.4, 0.56, [{"t": h["value"], "bold": True}], pt=BIG, color=WHITE, align=CENTER, anchor=MIDDLE)
    rt(s, L + 0.3, cy - 0.08, D - 0.4, 0.72, h["lines"], pt=BODY, color=WHITE, align=CENTER)

    def bubble(p, cx, cyy, dd, lab_y, lab_w):
        dark = p["proof"]
        fill = BLUE if dark else PALE2
        fg = WHITE if dark else BLUE
        fr(s, MSO_SHAPE.OVAL, cx - dd / 2, cyy - dd / 2, dd, dd, fill)
        ic = min(0.46, dd * 0.42)
        icon(s, p["icon"], cx - ic / 2, cyy - ic / 2 - 0.13, ic, bg=fill, fg=fg)
        rt(s, cx - dd / 2, cyy + ic / 2 - 0.12, dd, 0.26, [{"t": p["value"], "bold": True}], pt=BODY, color=WHITE if dark else INK, align=CENTER, anchor=MIDDLE, inset=0)
        rt(s, cx - lab_w / 2, lab_y, lab_w, 0.62, [{"t": p["name"], "bold": True}, p["owner"]], pt=BODY, align=CENTER, inset=0)
    cs = d["channels"]
    x0 = L + D + 0.32
    slot = (L + lw - x0) / len(cs)
    for i, p in enumerate(cs):
        bubble(p, x0 + slot * (i + 0.5), cy - 0.3, k * p["size"] ** 0.5, cy + 0.42, slot - 0.04)
    fs = d["costs"]
    k2 = 1.42 / fs[0]["size"] ** 0.5
    cw = rw / 2
    rh = (y0 - y) / 2
    for i, p in enumerate(fs):
        cx = rx + cw * (i % 2) + cw / 2
        cyy = y + rh * (i // 2) + 0.76
        bubble(p, cx, cyy, k2 * p["size"] ** 0.5, y + rh * (i // 2) + 1.5, cw - 0.04)
    rule(s, rx - 0.2, TOP + 0.1, rx - 0.2, y0, color=LGREY)
    sowhat(s, d["band"])


# ---------- risks ----------
def close_risk_ledger(s, d):
    """A colour panel for the one big exposure, then four gauges for the FY26 tests."""
    y0 = BOT - 0.48
    pw = 3.75
    top = TOP + 0.1
    p = d["panel"]
    ph = 2.5
    fr(s, MSO_SHAPE.RECTANGLE, L, top, pw, ph, NAVY)
    icon(s, "bars", L + 0.2, top + 0.18, 0.46, bg=WHITE, fg=NAVY)
    rt(s, L + 0.76, top + 0.18, pw - 1, 0.46, [{"t": p["head"], "bold": True}], pt=BODY, color=WHITE, anchor=MIDDLE)
    rt(s, L + 0.2, top + 0.76, pw - 0.4, 0.58, [{"t": p["value"], "bold": True}], pt=BIG, color=WHITE, anchor=MIDDLE)
    rt(s, L + 0.2, top + 1.42, pw - 0.4, ph - 1.5, p["text"], pt=BODY, color=WHITE)
    yy = head(s, L, top + ph + 0.3, pw, d["open_title"])
    for i, o in enumerate(d["open"]):
        yo = yy + 0.08 + i * 0.6
        icon(s, o["icon"], L + 0.02, yo, 0.46)
        rt(s, L + 0.58, yo - 0.04, pw - 0.6, 0.54, [{"t": o["name"], "bold": True}, o["text"]], pt=BODY, anchor=MIDDLE)
    rx = L + pw + 0.45
    rw = R_ - rx
    y = head(s, rx, top - 0.06, rw, d["rings_title"])
    rs = d["rings"]
    cw = rw / 2
    rh = (y0 - y) / 2
    dd = 1.72
    for i, r in enumerate(rs):
        x = rx + cw * (i % 2)
        yy = y + rh * (i // 2) + (rh - dd) / 2
        ring(s, x, yy, dd, min(r["share"], 1), BLUE)
        rt(s, x, yy, dd, dd, [{"t": r["value"], "bold": True}], pt=TITLE_PT, color=BLUE, align=CENTER, anchor=MIDDLE, inset=0)
        rt(s, x + dd + 0.08, yy, cw - dd - 0.14, dd, [{"t": r["name"], "bold": True, "space": 2}, r["pct"], r["view"]], pt=BODY, anchor=MIDDLE)
    sowhat(s, d["band"])


def close_stress_lab(s, d):
    """A gauge for the plan test beside solid bars for the FY26 tests."""
    y0 = BOT - 0.48
    lw = 6.1
    dd = 5.5
    top = TOP + 0.12
    g = d["gauge"]
    cx = L + lw / 2
    spec = dict(kind="doughnut", categories=["Short", "Rest", "Hidden"], series=[{"name": "Gauge", "values": [g["value"], 100 - g["value"], 100]}], legend=False, labels=False, font=SMALL)
    ch = chart(s, spec, cx - dd / 2, top, dd, dd, plot=(0.02, 0.02, 0.96, 0.96))
    se = ch.plots[0].series[0]
    for i, c in enumerate((RED, BLUE, None)):
        p = se.points[i]
        if c:
            p.format.fill.solid()
            p.format.fill.fore_color.rgb = rgb(c)
        else:
            p.format.fill.background()
        p.format.line.fill.background()
    plot = ch.plots[0]._element
    for tag, val in (("c:firstSliceAng", "270"), ("c:holeSize", "70")):
        el = plot.find(qn(tag))
        if el is None:
            el = etree.SubElement(plot, qn(tag))
        el.set("val", val)
    mid = top + dd / 2
    rt(s, cx - 1.6, mid - 1.2, 3.2, 0.6, [{"t": g["label"], "bold": True}], pt=BIG, color=INK, align=CENTER, anchor=MIDDLE)
    rt(s, cx - 1.6, mid - 0.62, 3.2, 0.62, g["text"], pt=BODY, align=CENTER)
    rt(s, L, mid + 0.08, 1.6, 0.5, [{"t": g["left"], "bold": True, "color": RED}, g["left_note"]], pt=BODY, align=CENTER)
    rt(s, L + lw - 1.6, mid + 0.08, 1.6, 0.5, [{"t": g["right"], "bold": True, "color": BLUE}, g["right_note"]], pt=BODY, align=CENTER)
    rt(s, L + 1.7, mid + 0.14, lw - 3.4, 0.62, g["note"], pt=BODY, align=CENTER)
    rx = L + lw + 0.45
    rw = R_ - rx
    a = d["a"]
    y = head(s, rx, TOP + 0.04, rw, a["title"])
    cy = y + 0.06
    rows = a["rows"]
    th = 1.1
    ch_h = y0 - cy - th - 0.14
    amax = a["axis_max"]
    px, py, pw_, ph = 0.4, 0.02, 0.58, 0.96
    spec = dict(kind="bar", categories=[r[0] for r in rows], series=[{"name": "EBITDA lost", "values": [r[1] for r in rows]}], legend=False, labels=False, gap=70, hide_categories=True,
                axis_min=0, axis_max=amax, font=BODY, number_format="0.0", colors=[MID], point_colors={str(i): NAVY for i, r in enumerate(rows) if r[1] >= a["base"]})
    bc = chart(s, spec, rx, cy, rw, ch_h, plot=(px, py, pw_, ph))
    bc.category_axis.reverse_order = True
    x0 = rx + rw * px
    ww = rw * pw_
    sl = ch_h * ph / len(rows)
    for i, r in enumerate(rows):
        yy = cy + ch_h * py + sl * i
        rt(s, rx, yy, rw * px - 0.06, sl, r[0], pt=BODY, anchor=MIDDLE)
        rt(s, x0 + ww * r[1] / amax + 0.05, yy, 0.5, sl, [{"t": f"{r[1]:.1f}", "bold": True}], pt=BODY, anchor=MIDDLE, inset=0)
    lx = x0 + ww * a["base"] / amax
    rule(s, lx, cy, lx, cy + ch_h, color=GREY, w=0.75, dash=True)
    rt(s, lx + 0.06, cy + ch_h - 0.48, x0 + ww - lx, 0.46, a["base_label"], pt=SMALL, color=GREY, anchor=BOTTOM)
    ty = cy + ch_h + 0.14
    yh = head(s, rx, ty, rw, d["tests_title"])
    ts = d["tests"]
    cw = rw / len(ts)
    for i, t in enumerate(ts):
        rt(s, rx + i * cw, yh + 0.04, cw - 0.1, 0.62, [{"t": t[1], "bold": True, "color": BLUE}, t[0]], pt=BODY)
    sowhat(s, d["band"])


# ---------- the transaction ----------
def close_funds_deal(s, d):
    """Sankey: every rupee in the model from source to use, with band height to scale."""
    H = 3.95
    gap_ = 0.14
    top = TOP + 0.5
    k = H / d["total"]
    nw = 0.3
    lw = 2.75
    xs = L + lw + 0.05
    xc = L + 6.0
    cw = 0.44
    xr = L + 8.75
    src, uses = d["sources"], d["uses"]
    span = H + gap_ * (len(uses) - 1)
    ytot = H + gap_ * (len(src) - 1)
    y = top + (span - ytot) / 2
    c0 = top + (span - H) / 2
    cyy = c0
    labels = []
    for i, b in enumerate(src):
        h = b["v"] * k
        ribbon(s, xs + nw, y, y + h, xc, cyy, cyy + h, PALE2 if i == 0 else PALE)
        fr(s, MSO_SHAPE.RECTANGLE, xs, y, nw, h, BLUE if i == 0 else MID)
        labels.append((b, y, h))
        y += h + gap_
        cyy += h
    y = top
    cyy = c0
    for b in uses:
        h = b["v"] * k
        hot = b.get("flag")
        ribbon(s, xc + cw, cyy, cyy + h, xr, y, y + h, "F9B1AA" if hot else PALE)
        fr(s, MSO_SHAPE.RECTANGLE, xr, y, nw, h, RED if hot else BLUE)
        tx = xr + nw + 0.12
        tw = R_ - tx
        if b.get("big"):
            rt(s, tx, y + h / 2 - 0.68, tw, 0.5, [{"t": b["big"], "bold": True}], pt=BIG, color=RED, anchor=MIDDLE)
            rt(s, tx, y + h / 2 - 0.16, tw, 0.8, [{"t": t_, "space": 3} for t_ in b["t"]], pt=BODY)
        else:
            rt(s, tx, y + h / 2 - 0.26, tw, 0.52, b["t"], pt=BODY, anchor=MIDDLE)
        y += h + gap_
        cyy += h
    fr(s, MSO_SHAPE.RECTANGLE, xc, c0, cw, H, NAVY)
    rt(s, xc - 0.9, c0 - 0.5, cw + 1.8, 0.48, d["company"], pt=BODY, align=CENTER, anchor=BOTTOM)
    eq = None
    for b, y, h in labels:
        hh = max(h, 0.3)
        lab = rb(s, L, y + h / 2 - hh / 2, lw, hh, b["t"], pt=BODY, inset=0.03)
        if b["id"] == "equity":
            eq = lab
    old = rb(s, L + lw / 2 - 0.75, TOP + 0.08, 1.5, 0.34, d["sellers"], line=SLATE, dash=True, pt=BODY, align=CENTER, inset=0.03)
    glue(s, eq, old, 0, 2, color=SLATE, lw=1, dash=True, elbow=False)
    rt(s, L + lw / 2 + 0.05, TOP + 0.5, 1.4, 0.24, d["secondary"], pt=SMALL, color=GREY, anchor=MIDDLE)
    sowhat(s, d["band"])


def close_exit_returns(s, d):
    """Decision tree with one lit path: two questions lead to three outcomes."""
    y = TOP + 0.06
    wq = 1.9
    gq = 0.75
    xq2 = L + wq + gq
    xo = xq2 + wq + gq
    wo = 2.1
    xe = xo + wo + 0.25
    rh = 1.1
    r0 = y + 0.26
    outs = d["outcomes"]
    cy = [r0 + i * rh + rh / 2 for i in range(len(outs))]
    oh = 0.72
    fills = [BLUE, MID, GREY]
    nodes = []
    for i, o in enumerate(outs):
        nodes.append(rb(s, xo, cy[i] - oh / 2, wo, oh, [{"t": o["name"], "bold": True}, o["sub"]], fill=fills[i], pt=BODY, color=WHITE, align=CENTER, inset=0.04))
        rt(s, xe, cy[i] - 0.44, R_ - xe, 0.5, [{"t": o["value"], "bold": True}], pt=BIG, color=BLUE if i < 2 else GREY, anchor=MIDDLE)
        rt(s, xe, cy[i] + 0.06, R_ - xe, 0.42, o["label"], pt=BODY)
    qh = 0.82
    q2y = (cy[0] + cy[1]) / 2
    q1y = (q2y + cy[2]) / 2
    q1 = rb(s, L, q1y - qh / 2, wq, qh, d["q1"], fill=NAVY, pt=BODY, color=WHITE, align=CENTER, inset=0.06)
    q2 = rb(s, xq2, q2y - qh / 2, wq, qh, d["q2"], fill=NAVY, pt=BODY, color=WHITE, align=CENTER, inset=0.06)
    glue(s, q1, q2, 3, 1, color=BLUE, lw=3.5)
    glue(s, q1, nodes[2], 3, 1, color=SLATE, lw=1.25)
    glue(s, q2, nodes[0], 3, 1, color=BLUE, lw=3.5)
    glue(s, q2, nodes[1], 3, 1, color=SLATE, lw=1.25)
    yes_no(s, xq2 - 0.42, q2y - 0.27, "Yes", 0.34)
    yes_no(s, xo - 0.42, cy[2] - 0.27, "No", 0.34)
    yes_no(s, xo - 0.42, cy[0] - 0.27, "Yes", 0.34)
    yes_no(s, xo - 0.42, cy[1] - 0.27, "No", 0.34)
    ry = r0 + rh * len(outs) + 0.2
    rs = d["routes"]
    cw = W / len(rs)
    for i, r in enumerate(rs):
        x = L + i * cw
        icon(s, r["icon"], x + 0.02, ry + 0.02, 0.5)
        rt(s, x + 0.62, ry - 0.02, cw - 0.72, 0.58, [{"t": r["name"], "bold": True}, r["text"]], pt=BODY, anchor=MIDDLE)
    sowhat(s, d["band"])


def close_why_now(s, d):
    """Dated chevrons across the top, then three solid number tiles."""
    tl = d["window"]
    y = TOP + 0.2
    n = len(tl)
    ch = 0.56
    cw = (W + 0.2 * (n - 1)) / n
    for i, t in enumerate(tl):
        x = L + i * (cw - 0.2)
        hot = t.get("hot")
        kind = MSO_SHAPE.PENTAGON if i == 0 else MSO_SHAPE.CHEVRON
        sh = fr(s, kind, x, y, cw, ch, BLUE if hot else PALE)
        sh.adjustments[0] = 0.28
        rt(s, x + 0.26, y, cw - 0.5, ch, [{"t": t["when"], "bold": True}], pt=BODY, color=WHITE if hot else INK, align=CENTER, anchor=MIDDLE)
        rt(s, x + 0.2, y + ch + 0.06, cw - 0.46, 0.46, t["what"], pt=BODY, align=CENTER)
    y2 = y + ch + 1.08
    rt(s, L, y2, W, 0.26, [{"t": d["numbers_title"], "bold": True}], pt=BODY, color=BLUE)
    yt = y2 + 0.32
    cols = d["columns"]
    g = 0.2
    cw = (W - g * (len(cols) - 1)) / len(cols)
    th = 1.16
    for i, c in enumerate(cols):
        x = L + i * (cw + g)
        fr(s, MSO_SHAPE.RECTANGLE, x, yt, cw, th, NAVY if i != 1 else BLUE)
        icon(s, c["icon"], x + 0.14, yt + 0.1, 0.44, bg=WHITE, fg=NAVY if i != 1 else BLUE)
        rt(s, x + 0.66, yt + 0.1, cw - 0.8, 0.44, [{"t": c["title"], "bold": True}], pt=BODY, color=WHITE, anchor=MIDDLE)
        rt(s, x + 0.14, yt + 0.56, cw - 0.28, 0.52, [{"t": c["value"], "bold": True}], pt=BIG, color=WHITE, anchor=MIDDLE)
        rt(s, x, yt + th + 0.14, cw, 0.7, [{"t": t_, "space": 5} for t_ in c["points"]], pt=BODY)
    sowhat(s, d["band"])


def close_ask_gates(s, d):
    """Flowchart with solid gates, one lit path, a rework loop and two stops."""
    steps = d["steps"]
    n = len(steps)
    slot = W / n
    ry, sy, fy = TOP + 0.14, TOP + 0.62, TOP + 1.5
    dd = 0.62
    nodes = []
    for i, st in enumerate(steps):
        cx = L + slot * i + slot / 2
        if st["kind"] == "gate":
            sh = rb(s, cx - dd / 2, fy - dd / 2, dd, dd, [{"t": st["mark"], "bold": True}] if st["mark"] else None, fill=BLUE, pt=BODY, color=WHITE, align=CENTER, inset=0, kind=MSO_SHAPE.DIAMOND)
        else:
            sh = rb(s, cx - 0.62, fy - 0.24, 1.24, 0.48, [{"t": st["mark"], "bold": True}], fill=NAVY, pt=BODY, color=WHITE, align=CENTER, inset=0.02, kind=MSO_SHAPE.ROUNDED_RECTANGLE)
        nodes.append(sh)
        rt(s, L + slot * i + 0.06, fy + 0.38, slot - 0.12, 0.66, st["test"], pt=BODY, align=CENTER)
    for a, b in zip(nodes, nodes[1:]):
        glue(s, a, b, 3, 1, color=BLUE, lw=2.5, elbow=False)
    idx = d["rework"]
    cx = L + slot * (idx[0] + idx[-1] + 1) / 2
    rw_w = 3.3
    rw = rb(s, cx - rw_w / 2, ry, rw_w, 0.34, d["rework_text"], fill=PALE, pt=BODY, align=CENTER, inset=0.04)
    for i in idx:
        glue(s, nodes[i], rw, 0, 2, color=SLATE, lw=1, dash=True)
    c = glue(s, rw, nodes[0], 1, 0, color=SLATE, lw=1, dash=True)
    c._element.spPr.find(qn("a:prstGeom")).set("prst", "bentConnector2")
    for i in d["stops"]:
        cxs = L + slot * i + slot / 2
        o = rb(s, cxs - 0.19, sy, 0.38, 0.38, None, fill=GREY, kind=MSO_SHAPE.OCTAGON)
        fr(s, MSO_SHAPE.RECTANGLE, cxs - 0.11, sy + 0.16, 0.22, 0.06, WHITE)
        rt(s, cxs + 0.22, sy + 0.06, 0.5, 0.24, "Stop", pt=SMALL, color=GREY, anchor=MIDDLE)
        glue(s, nodes[i], o, 0, 2, color=GREY, lw=1.25, elbow=False)
    # the ask and who fills it
    ay = fy + 1.5
    y0 = BOT - 0.48
    pw = 3.6
    fr(s, MSO_SHAPE.RECTANGLE, L, ay, pw, y0 - ay, NAVY)
    rt(s, L + 0.18, ay + 0.1, pw - 0.36, 0.26, [{"t": d["ask_title"], "bold": True}], pt=BODY, color=WHITE)
    rt(s, L + 0.18, ay + 0.36, pw - 0.36, 0.52, [{"t": d["ask_value"], "bold": True}], pt=BIG, color=WHITE, anchor=MIDDLE)
    rt(s, L + 0.18, ay + 0.92, pw - 0.36, y0 - ay - 0.98, d["ask_text"], pt=BODY, color=WHITE, gapc="F9B1AA")
    rx = L + pw + 0.35
    rw = R_ - rx
    yh = head(s, rx, ay - 0.04, rw, d["split_title"])
    sp = d["split"]
    spec = dict(kind="stacked_bar", categories=[r[0] for r in sp["rows"]], legend=False, labels=False, gap=90, font=BODY, number_format="0", hide_categories=True, axis_min=0, axis_max=80,
                series=[{"name": n_, "values": [r[1][k] for r in sp["rows"]]} for k, n_ in enumerate(sp["names"])], colors=[NAVY, MID, PALE2])
    cx0 = 1.05
    ch_h = y0 - yh - 0.34
    sc = chart(s, spec, rx + cx0, yh + 0.3, rw - cx0, ch_h, plot=(0.0, 0.02, 1.0, 0.96))
    sc.category_axis.reverse_order = True
    ww = rw - cx0
    sl = ch_h * 0.96 / len(sp["rows"])
    for i, r in enumerate(sp["rows"]):
        yy = yh + 0.3 + ch_h * 0.02 + sl * i
        rt(s, rx, yy, cx0 - 0.05, sl, r[0], pt=BODY, anchor=MIDDLE, bold=True)
        x = rx + cx0
        for k, v in enumerate(r[1]):
            w = ww * v / 80
            if v:
                rt(s, x, yy, w, sl, str(v), pt=BODY, color=WHITE if k == 0 else INK, align=CENTER, anchor=MIDDLE, bold=True, inset=0)
            x += w
    x = rx + cx0
    for k, n_ in enumerate(sp["names"]):
        fr(s, MSO_SHAPE.RECTANGLE, x, yh + 0.1, 0.14, 0.14, (NAVY, MID, PALE2)[k])
        rt(s, x + 0.17, yh + 0.04, 1.6, 0.26, n_, pt=BODY, anchor=MIDDLE)
        x += 1.75
    sowhat(s, d["status"])


def close_disclaimer(s, d):
    paras = d["paras"]
    half = (len(paras) + 1) // 2
    g = 0.6
    cw = (W - g) / 2
    for i, part in enumerate((paras[:half], paras[half:])):
        x = L + i * (cw + g)
        rt(s, x, TOP + 0.15, cw, BOT - TOP - 0.2, [{"t": t, "space": 14} for t in part], pt=13)


STRUCTURES = {f.__name__: f for f in (close_plan_board, close_lever_board, close_risk_ledger, close_stress_lab, close_funds_deal, close_exit_returns, close_why_now, close_ask_gates, close_disclaimer)}
