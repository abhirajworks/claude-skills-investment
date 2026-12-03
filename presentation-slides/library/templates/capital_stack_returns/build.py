"""Blank design template: the capital stack and what each layer costs. The layers stack from the senior debt at the foot
to the equity at the top, each as tall as its share of the capital, and each one reaches to the right as far as its
cost or return, so the stack becomes a stair that widens as the risk rises. A dashed line in the accent crosses every
layer at the blended cost, worked out from the layers. Each layer is named on the left with its amount and terms, and
its rate sits at its own tip; the label of a thin layer sits in a column right of the axis, at the end of a
leader that runs along its own row.
Two small captions at the top and foot of the names say who is paid last and first. A thin rule sets off a right
column with one display figure worked out from the layers (the equity share or the spread over the blend) and points.
All words live in CONTENT; draw() holds layout only. Every number on the page comes from the layer sizes and rates.
Takes 3 to 6 layers and 2 points.
Uses qkit.py from the skill's tool/kits folder. All editable PowerPoint, no pictures."""
import re

from qkit import (BLUE, INK, L, MID, MIDDLE, NAVY, PALE, PALEST, PP_ALIGN, R_, RED, WHITE, bold_leads, box, make, named,
                  plain, rule, tidy_footer, write)
from kit import MSO_SHAPE, Pt, _width, lines_needed, rgb  # noqa: E402  qkit puts the tool folder on the path

# ---------------------------------------------------------------- words
TERMS = "Short line on its security, term and rank"

CONTENT = {
    "title": "Action title states the finding in one full sentence",
    "source": "Source: add source",
    "money": "Rs {} Cr",                          # how an amount prints; the number comes from size
    "top_caption": "Paid last, earns the most",
    "foot_caption": "Paid first, costs the least",
    "layers": [                                   # from the top of the stack down; size in the money unit, rate in % a year
        {"name": "Sponsor equity", "class": "equity", "size": 300, "rate": 22, "kind": "Target return", "terms": TERMS},
        {"name": "Preference shares", "class": "hybrid", "size": 150, "rate": 15, "kind": "Coupon", "terms": TERMS},
        {"name": "Mezzanine notes", "class": "junior", "size": 150, "rate": 12, "kind": "Coupon", "terms": TERMS},
        {"name": "Senior term loan", "class": "senior", "size": 400, "rate": 8, "kind": "Interest", "terms": TERMS},
    ],
    "axis": {"ticks": [0, 10, 20, 30], "unit": "%", "label": "Cost or return, % a year"},
    "blended": {"label": "Blended cost"},
    "total_line": "{} of capital in all, the sum of the layers",   # {} takes the total, worked out
    "hero": {"measure": "equity", "line": "Short line on what the equity share means for the deal"},
    "points": ["First point | short line on what the stair shows the reader and why",
               "Second point | short line on the layer that moves the blend the most"],
    "close": "What it means | one sentence on the cost of the capital, with its blended cost and Rs XX Cr as the key numbers.",
}

ALT = dict(
    CONTENT,
    title="Action title states the finding in one full sentence, and this one runs on to a second line to test the fit",
    layers=[{"name": "Sponsor equity", "class": "equity", "size": 400, "rate": 22, "kind": "Target return", "terms": TERMS},
            {"name": "Mezzanine notes", "class": "junior", "size": 150, "rate": 13, "kind": "Coupon", "terms": TERMS},
            {"name": "Senior term loan", "class": "senior", "size": 450, "rate": 9, "kind": "Interest", "terms": TERMS}],
    hero={"measure": "spread", "line": "Short line on what the spread of equity over the blend means"},
)
ALT2 = dict(                                      # six layers, two of them thin, as real buyout stacks have
    CONTENT,
    layers=[{"name": "Sponsor equity", "class": "equity", "size": 700, "rate": 25, "kind": "Target return", "terms": TERMS},
            {"name": "Founder rollover", "class": "equity", "size": 100, "rate": 25, "kind": "Target return", "terms": TERMS},
            {"name": "Preference shares", "class": "hybrid", "size": 50, "rate": 16, "kind": "Coupon", "terms": TERMS},
            {"name": "Mezzanine notes", "class": "junior", "size": 300, "rate": 13, "kind": "Coupon", "terms": TERMS},
            {"name": "Capex line", "class": "senior", "size": 100, "rate": 9, "kind": "Floating rate", "terms": TERMS},
            {"name": "Senior term loan", "class": "senior", "size": 1250, "rate": 8, "kind": "Interest", "terms": TERMS}],
)

LONG_T = "A longer line on its security, term and rank"
STRESS = dict(
    CONTENT,
    title="Action title states the finding in one full sentence and runs to the very end of the second title line here",
    source="Source: add source, with the file, the sheet, the period and the basis of each number set out in one long line across the foot",
    top_caption="Paid last of all, earns the most",
    foot_caption="Paid first of all, costs the least",
    layers=[{"name": "Sponsor equity, long", "class": "equity", "size": 3400, "rate": 24.5, "kind": "Target return", "terms": LONG_T},
            {"name": "Preference shares XX", "class": "hybrid", "size": 1000, "rate": 15.5, "kind": "Fixed coupon", "terms": LONG_T},
            {"name": "Mezzanine notes, XX", "class": "junior", "size": 1400, "rate": 12.5, "kind": "Cash coupon", "terms": LONG_T},
            {"name": "Senior term loan XX", "class": "senior", "size": 4200, "rate": 8.5, "kind": "Interest", "terms": LONG_T}],
    blended={"label": "Blended cost, a year"},
    total_line="{} of capital in all, the sum of every layer at close",
    hero={"measure": "spread", "line": "A longer line on what the spread of equity over the blend means"},
    points=["First point | a longer line on what the stair shows the reader",
            "Second point | a longer line on the layer that moves the blend"],
    close="What it means | one longer sentence on the cost of the capital, with its blend and Rs X,XXX Cr as the key numbers.",
)

NOTES = """How to fill this page.
Character limits, spaces included. Title 110. Captions 34. Layer name 20; its amount prints beside it on one line.
Terms 46 on one line. Rate kind 14. Blended label 22. Total line 60, with {} where the total goes. Display line 60 over two lines. Each point 70 over two lines.
Closing line 120.
Counts. Layers 3 to 6, listed from the top of the stack down: equity first, the senior debt last. Points 2.
Numbers. Type only size (the amount, in the unit set by money, for example "Rs {} Cr") and rate (% a year). The page
works out and prints everything else: each amount, each rate, the blended cost (each rate weighted by its size), and
the display figure. hero.measure "equity" prints the equity share of the capital, "spread" prints the top layer's
return less the blend. If you type an "amount", a "value" or a blended "rate" with digits, the build checks it against
the data and prints a FIT line when they differ.
Rates should rise up the stack. class sets the tone: equity pale, hybrid mid blue, junior debt blue, senior navy.
The dashed blended line is the only accent on the page.
Start from the alt file for other counts: slide 2 has 3 layers, slide 3 has 6 with two thin ones."""

# ---------------------------------------------------------------- grid, inches
NAME_PT, RATE_PT, HERO_PT, BODY_PT = 14, 20, 48, 12
LAB_X, LAB_W = L, 3.30                   # layer labels, right aligned
B = LAB_X + LAB_W + 0.40                 # the base line every layer starts from
SY0, SY1 = 1.70, 5.42                    # the stack
GAPY = 0.05
MAXLEN = 4.60                            # inches for the top tick
PX = 10.50                               # right column
PW = R_ - PX
LAB_GAP = 0.05                           # least gap between two rate labels
CLOSE_RULE, CLOSE_Y, CLOSE_H = 6.22, 6.27, 0.32
TONE = {"equity": PALE, "hybrid": MID, "junior": BLUE, "senior": NAVY}     # tone says the class of capital


def warn(msg):
    print("FIT slide: " + msg)


def th(rows, w):
    return 0.05 + sum(lines_needed(t, pt, b, w) * pt * 1.2 / 72 + 0.03 for t, pt, b in rows)


def fmt(v, dp=None):
    """A number as the page prints it: thousands commas, one decimal only when the value has one."""
    if dp is None:
        dp = 0 if abs(v - round(v)) < 1e-9 else 1
    return f"{v:,.{dp}f}"


def typed(label, text, value, tol):
    """A figure typed with digits must match the one worked out. A minus anywhere before the first digit counts,
    so "\u2212Rs 180 Cr" reads as minus 180."""
    t = str(text or "").replace("\u2212", "-")
    m = re.search(r"\d[\d,]*(\.\d+)?", t)
    if not m:
        return
    v = float(m.group().replace(",", ""))
    if "-" in t[:m.start()]:
        v = -v
    if abs(v - value) > tol:
        warn(f"{label} is typed as {text} but the data give {fmt(round(value, 1))}")

def figures(c):
    """Every number the page prints, worked out from the layer sizes and rates."""
    ls = c["layers"]
    tot = sum(x["size"] for x in ls)
    blend = sum(x["size"] * x["rate"] for x in ls) / tot
    eq = sum(x["size"] for x in ls if x.get("class") == "equity") / tot * 100
    for i, x in enumerate(ls):
        typed(f"layer {i + 1} amount", x.get("amount"), x["size"], 0.5)
        typed(f"layer {i + 1} rate", x.get("value"), x["rate"], 0.05)
        if i and x["rate"] > ls[i - 1]["rate"]:
            warn(f"layer {i + 1} costs more than the layer above it; rates should rise up the stack")
    typed("the blended cost", c["blended"].get("rate"), blend, 0.1)
    if max(x["rate"] for x in ls) > c["axis"]["ticks"][-1]:
        warn("a rate runs past the last axis tick; raise the ticks")
    return tot, blend, eq


def runs(tb, parts):
    """Rewrite the first paragraph of a text box as runs of (text, bold)."""
    p = tb.text_frame.paragraphs[0]
    r0 = p.runs[0]
    size, color, font = r0.font.size, r0.font.color.rgb, r0.font.name
    for r in list(p.runs)[1:]:
        r._r.getparent().remove(r._r)
    out = [r0]
    r0.text, r0.font.bold = parts[0][0], parts[0][1]
    for t, b in parts[1:]:
        r = p.add_run()
        r.text = t
        r.font.size, r.font.bold, r.font.name = size, b, font
        r.font.color.rgb = color
        out.append(r)
    return out


def line_path(s, pts, name, color=MID, w=0.75, dash=False):
    from pptx.util import Inches
    from pptx.enum.dml import MSO_LINE
    p = [(Inches(a), Inches(b)) for a, b in pts]
    fb = s.shapes.build_freeform(p[0][0], p[0][1], scale=1.0)
    fb.add_line_segments(p[1:], close=False)
    sh = fb.convert_to_shape()
    sh.name = name
    sh.shadow.inherit = False
    sh.fill.background()
    sh.line.color.rgb = rgb(color)
    sh.line.width = Pt(w)
    if dash:
        sh.line.dash_style = MSO_LINE.DASH
    return sh


def xof(c, v):
    return B + MAXLEN * v / c["axis"]["ticks"][-1]


def stack(s, c, tot):
    """The layers: each a bar from the base line, as tall as its share and as long as its rate, with a pointed tip."""
    ls = c["layers"]
    room = SY1 - SY0 - GAPY * (len(ls) - 1)
    y, out = SY0, []
    for i, it in enumerate(ls):
        h = room * it["size"] / tot
        w = xof(c, it["rate"]) - B
        sh = named(box(s, B, y, w, h, fill=TONE[it.get("class", "senior")], kind=MSO_SHAPE.PENTAGON), f"Layer {i + 1} bar")
        sh.adjustments[0] = min(0.5, 0.16 / max(min(w, h), 0.01))
        out.append((y, h, w))
        y += h + GAPY
    return out


def tip_plan(c, laid):
    """Where each rate label goes. A layer tall enough for its label carries it at its own tip, centred on its own row.
    A thin layer's label goes to a label column right of the axis, reached by a leader that runs along the layer's own
    row from its tip, so every rate reads across with its own bar."""
    plan, col = [], []
    for i, (it, (y, h, w)) in enumerate(zip(c["layers"], laid)):
        val = f"{fmt(it['rate'])}%"
        rows = [(val, RATE_PT, True), (it["kind"], BODY_PT, False)]
        tall = th(rows, 1.6)
        one_w = _width(val, RATE_PT, True) + _width("  " + it["kind"], BODY_PT, False) + 0.08
        p = dict(i=i, val=val, kind=it["kind"], cy=y + h / 2, tip=B + w, col=False)
        if h >= tall:                                   # room for value over kind, on its own row
            p.update(x=B + w + 0.14, w=max(_width(val, RATE_PT, True), _width(it["kind"], BODY_PT, False)) + 0.06,
                     h=tall, one=False)
        elif h >= 0.34:                                 # room for one line, on its own row
            p.update(x=B + w + 0.14, w=one_w, h=0.34, one=True)
        else:                                           # too thin: the label column
            p.update(col=True, w=one_w, h=0.34, one=True)
            col.append(p)
        if not p["col"]:
            p["y"] = p["cy"] - p["h"] / 2
        plan.append(p)
    if col:
        cx = max([xof(c, c["axis"]["ticks"][-1]) + 0.30] + [p["x"] + p["w"] + 0.20 for p in plan if not p["col"]])
        room = PX - 0.30 - cx
        for p in col:
            if p["w"] > room:                           # too wide for one line: value over kind
                p.update(w=max(_width(p["val"], RATE_PT, True), _width(p["kind"], BODY_PT, False)) + 0.06,
                         h=th([(p["val"], RATE_PT, True), (p["kind"], BODY_PT, False)], 1.6), one=False)
            if p["w"] > room:
                warn(f"the rate label of layer {p['i'] + 1} is too wide for the label column")
            p["x"] = cx
        prev = SY0 - 0.30                               # top down, each as near its own row as the one above allows
        for p in col:
            p["y"] = max(p["cy"] - p["h"] / 2, prev + LAB_GAP)
            prev = p["y"] + p["h"]
        over = prev - (SY1 + 0.08)
        if over > 0:                                    # push back up from the foot
            nxt = SY1 + 0.08
            for p in reversed(col):
                p["y"] = min(p["y"], nxt - p["h"])
                nxt = p["y"] - LAB_GAP
            if col[0]["y"] < SY0 - 0.30:
                warn("the rate labels of the thin layers need more height than the stack has")
    for p in plan:
        if not p["col"] and p["x"] + p["w"] > PX - 0.30:
            warn(f"the rate label of layer {p['i'] + 1} runs into the right column; raise the last axis tick")
    return plan


def tips(s, plan, bx=None):
    for p in plan:
        nm = f"Layer {p['i'] + 1} rate"
        if p["one"]:
            tb = write(s, p["x"], p["y"], p["w"] + 0.1, p["h"], [(p["val"] + "  " + p["kind"], 1, False)], nm, pt=BODY_PT,
                       color=INK, anchor=MIDDLE)
            r0 = runs(tb, [(p["val"], True), ("  " + p["kind"], False)])[0]
            r0.font.size, r0.font.color.rgb = Pt(RATE_PT), rgb(NAVY)
        else:
            write(s, p["x"], p["y"], p["w"] + 0.1, p["h"], [(p["val"], RATE_PT / BODY_PT, True, NAVY), (p["kind"], 1, False, INK)],
                  nm, pt=BODY_PT, color=INK, anchor=MIDDLE)
        if p["col"]:                                    # along the layer's own row, then a short turn to its label
            ly = p["y"] + p["h"] / 2
            pts = [(p["tip"] + 0.05, p["cy"]), (p["x"] - 0.22, p["cy"])]
            if abs(ly - p["cy"]) > 0.02:
                pts.append((p["x"] - 0.06, ly))
            else:
                pts[-1] = (p["x"] - 0.06, p["cy"])
            a, b = pts[0][0], pts[1][0]
            if bx is not None and a + 0.10 < bx < b - 0.10:       # a 0.1 in gap where it crosses the blended line
                line_path(s, [pts[0], (bx - 0.05, p["cy"])], nm + " leader", color=MID, w=0.75)
                line_path(s, [(bx + 0.05, p["cy"])] + pts[1:], nm + " leader part 2", color=MID, w=0.75)
            else:
                line_path(s, pts, nm + " leader", color=MID, w=0.75)
            named(box(s, p["tip"] + 0.02, p["cy"] - 0.03, 0.06, 0.06, fill=MID, kind=MSO_SHAPE.OVAL), nm + " leader dot")


def place(laid, hs, top, bottom):
    gap = 0.08
    ys = []
    for (y, h, _), lh in zip(laid, hs):
        want = max(y + h / 2 - lh / 2, top)
        if ys:
            want = max(want, ys[-1][0] + ys[-1][1] + gap)
        ys.append([want, lh])
    over = ys[-1][0] + ys[-1][1] - bottom
    if over > 0:
        ys[-1][0] -= over
        for i in range(len(ys) - 2, -1, -1):
            ys[i][0] = min(ys[i][0], ys[i + 1][0] - gap - ys[i][1])
    if ys[0][0] < top - 0.02:
        warn("the layer labels need more height than the stack has; shorten the terms")
    return [y for y, _ in ys]


def labels(s, c, laid):
    """Name and amount on one line, amount nearest the stack, the terms under; a leader from the base of each layer."""
    ls = c["layers"]
    amts = [c["money"].format(fmt(it["size"])).replace("Rs ", "Rs ").replace(" Cr", " Cr") for it in ls]
    rows = [[(f"{it['name']}  {a}", NAME_PT, False), (it["terms"], BODY_PT, False)] for it, a in zip(ls, amts)]
    hs = [th(r, LAB_W) for r in rows]
    for it, a in zip(ls, amts):
        if lines_needed(f"{it['name']}  {a}", NAME_PT, True, LAB_W) > 1:
            warn(f"'{it['name']}' and its amount must sit on one line")
        if lines_needed(it["terms"], BODY_PT, False, LAB_W) > 1:
            warn(f"the terms of '{it['name']}' must sit on one line")
    ys = place(laid, hs, SY0 - 0.04, SY1 + 0.04)
    for i, (it, a, (y, h, _), ly, lh) in enumerate(zip(ls, amts, laid, ys, hs)):
        tb = write(s, LAB_X, ly, LAB_W, lh, [(f"{it['name']}  {a}", NAME_PT / BODY_PT, False, NAVY), (it["terms"], 1, False, INK)],
                   f"Layer {i + 1} label", pt=BODY_PT, color=INK, align=PP_ALIGN.RIGHT)
        runs(tb, [(it["name"] + "  ", False), (a, True)])
        cy, ty = y + h / 2, ly + 0.15
        line_path(s, [(B, cy), (B - 0.18, ty), (LAB_X + LAB_W + 0.04, ty)], f"Layer {i + 1} leader")


def captions(s, c):
    """Who is paid last and first: two small captions over and under the names."""
    write(s, LAB_X, SY0 - 0.46, LAB_W, 0.30, [(c["top_caption"], 1, False)], "Top caption", pt=BODY_PT, color=MID, anchor=MIDDLE,
          align=PP_ALIGN.RIGHT)
    write(s, LAB_X, SY1 + 0.14, LAB_W - 0.12, 0.30, [(c["foot_caption"], 1, False)], "Foot caption", pt=BODY_PT, color=MID,
          anchor=MIDDLE, align=PP_ALIGN.RIGHT)


def axis(s, c):
    a = c["axis"]
    y = SY1 + 0.10
    rule(s, B, y, xof(c, a["ticks"][-1]), y, "Axis line", color=MID, w=0.75)
    for i, t in enumerate(a["ticks"]):
        x = xof(c, t)
        rule(s, x, SY0 - 0.06, x, y, f"Grid line {i + 1}", color=PALEST, w=0.75)
        rule(s, x, y, x, y + 0.06, f"Axis tick {i + 1}", color=MID, w=0.75)
        write(s, x - 0.40, y + 0.07, 0.80, 0.28, [(f"{t}{a['unit']}", 1, False)], f"Axis value {i + 1}", pt=BODY_PT, color=INK,
              anchor=MIDDLE, align=PP_ALIGN.CENTER)
    write(s, xof(c, a["ticks"][-1]) - 3.0, y + 0.36, 3.0 + 0.40, 0.28, [(a["label"], 1, False)], "Axis label", pt=BODY_PT, color=MID,
          anchor=MIDDLE, align=PP_ALIGN.RIGHT)


def blended(s, c, blend, plan):
    """The lit object: one dashed line in the accent through every layer at the blended cost, with its tag on top.
    The line breaks wherever a rate label sits across it, so no label is read as the line's."""
    x = xof(c, blend)
    y0, y1 = SY0 - 0.14, SY1 + 0.10
    cuts = sorted((p["y"] - 0.05, p["y"] + p["h"] + 0.05) for p in plan if p["x"] - 0.06 <= x <= p["x"] + p["w"] + 0.06)
    segs, y = [], y0
    for a, b in cuts:
        if a > y + 0.05:
            segs.append((y, a))
        y = max(y, b)
    if y1 > y + 0.05:
        segs.append((y, y1))
    for k, (a, b) in enumerate(segs):
        line_path(s, [(x, a), (x, b)], "Blended cost line" + (f" part {k + 1}" if len(segs) > 1 else ""), color=RED, w=2.0, dash=True)
    val = f"{fmt(blend, 1)}%"
    tw = _width(val, NAME_PT, True) + 0.30
    named(box(s, x - tw / 2, SY0 - 0.52, tw, 0.36, fill=RED, paras=[(val, 1, True)], pt=NAME_PT, color=WHITE,
              floor=NAME_PT, kind=MSO_SHAPE.ROUNDED_RECTANGLE, inset=0.03), "Blended cost tag")
    write(s, x + tw / 2 + 0.10, SY0 - 0.52, 2.6, 0.36, [(c["blended"]["label"], 1, True)], "Blended cost label", pt=NAME_PT, color=NAVY,
          anchor=MIDDLE)


def side(s, c, blend, eq, tot):
    """The right column: one figure worked out from the stack, its line and two points."""
    h = c["hero"]
    if h.get("measure") == "spread":
        v, fig = c["layers"][0]["rate"] - blend, f"{fmt(c['layers'][0]['rate'] - blend, 1)} pts"
    else:
        v, fig = eq, f"{fmt(eq, 0)}%"
    typed("the display figure", h.get("figure"), v, 0.5)
    rule(s, PX - 0.22, SY0 - 0.52, PX - 0.22, SY1 + 0.40, "Side column rule", color=PALE, w=1.0)
    y = SY0 - 0.56
    if "{}" not in c["total_line"]:
        typed("the total line", c["total_line"], tot)
    total = c["total_line"].format(c["money"].format(fmt(tot)).replace("Rs ", "Rs ").replace(" Cr", " Cr"))
    rows = [(fig, HERO_PT, True), (h["line"], NAME_PT, False), (total, BODY_PT, False)]
    hh = th(rows, PW)
    write(s, PX, y, PW, hh, [(fig, HERO_PT / BODY_PT, True, NAVY), (h["line"], NAME_PT / BODY_PT, False, NAVY),
                             (total, 1, False, MID)], "Display figure", pt=BODY_PT, color=NAVY)
    y += hh + 0.16
    rule(s, PX, y, PX + 1.0, y, "Points rule", color=NAVY, w=1.25)
    y += 0.10
    pts = c["points"]
    ph = th([(plain(p), BODY_PT, False) for p in pts], PW) + 0.05 * len(pts)
    if y + ph > SY1 + 0.4:
        warn("the points run past the foot of the column")
    tb = write(s, PX, y, PW, ph, [(plain(p), 1, False) for p in pts], "Points", pt=BODY_PT, color=INK)
    for p in tb.text_frame.paragraphs:
        p.space_after = Pt(5)
    bold_leads(tb, pts)


def close(s, c):
    rule(s, L, CLOSE_RULE, R_, CLOSE_RULE, "Closing rule", color=PALE, w=0.75)
    tb = write(s, L, CLOSE_Y, R_ - L, CLOSE_H, [(plain(c["close"]), 1, False)], "Closing line", pt=NAME_PT, color=NAVY,
               anchor=MIDDLE)
    bold_leads(tb, [c["close"]])


def draw(slide, c):
    s = slide
    tot, blend, eq = figures(c)
    axis(s, c)
    laid = stack(s, c, tot)
    plan = tip_plan(c, laid)
    tips(s, plan, xof(c, blend))
    labels(s, c, laid)
    captions(s, c)
    blended(s, c, blend, plan)
    side(s, c, blend, eq, tot)
    close(s, c)
    tidy_footer(s)


if __name__ == "__main__":
    make("capital_stack_returns", draw, CONTENT, "capital_stack_returns.pptx", NOTES)
    make("capital_stack_returns", draw, [ALT, ALT2], "capital_stack_returns_alt.pptx", NOTES)
    make("capital_stack_returns", draw, STRESS, "capital_stack_returns_stress.pptx", NOTES)
