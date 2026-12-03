"""Blank design template: the cash conversion cycle as a loop of days. One ring runs clockwise from the top: each stage
of the operating cycle (stock held, money owed by customers) is an arc as long as its days. Round it runs a thin second
ring: first the days the suppliers wait to be paid, then the days the business has paid out and not yet collected, the
cash cycle itself. Each outer arc carries its own words. The ring opens at the top, where a small arrow carries the
collected cash back to buy the next stock. Events sit round the outside at their day. The hole holds the cycle in days
and the cash it ties up. On the right the same days add up as one equation in a row, keyed to the ring by colour, and
under it the one term to work on: what drives it and the cash each day cut frees.
When suppliers wait longer than the stages last, the cycle is negative: the outer arc then shows the days the business
holds its suppliers' cash, and the hole says so.
All words live in CONTENT; draw() holds layout only. Every number on the page is worked out from the days.
Takes 2 or 3 stages.
Uses qkit.py from the skill's tool/kits folder. All editable PowerPoint, no pictures."""
import math
import re

from qkit import (BLUE, INK, L, MID, MIDDLE, NAVY, PALE, PP_ALIGN, R_, RED, arc_pts, bold_leads, box, curve, make,
                  named, plain, poly, rule, tidy_footer, write)
from kit import MSO_SHAPE, Pt, _width, lines_needed  # noqa: E402  qkit puts the tool folder on the path
from pptx.util import Inches  # noqa: E402

# ---------------------------------------------------------------- words
CONTENT = {
    "title": "Action title states the finding in one full sentence",
    "source": "Source: add source",
    "money": "Rs {} Cr",                          # how an amount prints
    "day": "Day {}",                              # how an event's day prints
    "loop_label": "Cash collected buys the next stock",
    "start": {"event": "Stock bought"},
    "stages": [                                   # days as plain numbers; one stage may be lit
        {"name": "Inventory days", "days": 62, "event": "Stock sold"},
        {"name": "Receivable days", "days": 48, "event": "Cash collected", "lit": True},
    ],
    "payables": {"name": "Payable days", "days": 38, "event": "Suppliers paid"},
    "arcs": {"days": "{} days", "suppliers": "suppliers wait", "cycle": "cash tied up", "held": "supplier cash held"},
    "cycle": {"name": "Cash cycle", "unit": "days of cash tied up", "unit_held": "days of suppliers' cash",
              "cash": "{} held in the cycle", "cash_held": "{} of suppliers' cash in hand"},
    "per_day": 2.5,                               # money a day of the cycle ties up (sales or cost a day); leave out if unknown
    "sum_head": "How the days add up",
    "sum_line": "Days of stock held plus days of credit given to customers, less the days suppliers wait to be paid",
    "lever": {"head": "{} is the term to work on",
              "line": "Short line on what sets these days and who can change them",
              "per_day_line": "freed for each day cut from the cycle",
              "target": 40, "target_line": "freed if it falls to {} days"},
    "close": "What it means | one sentence on the cash the cycle ties up, with its days and Rs XX Cr as the key numbers.",
}

ALT = dict(
    CONTENT,
    title="Action title states the finding in one full sentence, and this one runs on to a second line to test the fit",
    stages=[{"name": "Raw material days", "days": 30, "event": "Goods made"},
            {"name": "Finished goods days", "days": 34, "event": "Goods sold", "lit": True},
            {"name": "Receivable days", "days": 52, "event": "Cash collected"}],
    payables={"name": "Payable days", "days": 45, "event": "Suppliers paid"},
    lever=dict(CONTENT["lever"], target=25),
)
ALT2 = dict(                                      # a negative cycle: suppliers wait longer than stock and credit last
    CONTENT,
    stages=[{"name": "Inventory days", "days": 20, "event": "Stock sold"},
            {"name": "Receivable days", "days": 6, "event": "Cash collected"}],
    payables={"name": "Payable days", "days": 45, "event": "Suppliers paid", "lit": True},
    lever=dict(CONTENT["lever"], target=35, per_day_line="lost for each day suppliers are paid sooner",
               target_line="lost if it falls to {} days"),
)

STRESS = dict(
    CONTENT,
    title="Action title states the finding in one full sentence and runs to the very end of the second title line here",
    source="Source: add source, with the file, the sheet, the period and the basis of each number set out in one long line across the foot",
    loop_label="The cash collected buys the next lot of stock",
    start={"event": "Stock bought in"},
    stages=[{"name": "Inventory days, long", "days": 162, "event": "Stock sold out"},
            {"name": "Receivable days, long", "days": 148, "event": "Cash collected", "lit": True}],
    payables={"name": "Payable days, long", "days": 138, "event": "Suppliers paid"},
    per_day=12.5,
    lever={"head": "{} is the term to work on",
           "line": "A longer line on what sets these days, who can change them and how",
           "per_day_line": "freed for each day cut from the whole cycle",
           "target": 110, "target_line": "freed if the term falls to {} days"},
    close="What it means | one longer sentence on the cash the cycle ties up, with its days and Rs X,XXX Cr as the key numbers.",
)

NOTES = """How to fill this page.
Character limits, spaces included. Title 110. Loop label 46. Event name 16. Stage or payables name 22 (it sits under
its number in the equation, up to three lines). Arc words: days 10 with {} for the number, each arc's words 20. Cycle unit 26, cash line 30 with {} for
the amount. Sum heading 30, sum line 110. Lever heading 40 with {} for the stage name, its line 90, each figure line 44.
Closing line 130 over two lines.
Counts. Stages 2 or 3 in the order the money moves, the last one ending when the cash is collected. One payables term.
Numbers. Type only days (plain numbers), per_day (the money one day of the cycle ties up: sales or cost a day, in the
unit set by money) and the lever's target days. The page works out the rest: each event's day, the cycle (the stages
less the payable days), the cash it ties up, the cash each day cut frees and the cash the target frees. If the cycle is
negative, the outer arc and the hole show the days the business holds its suppliers' cash. Leave out per_day if it is
not known: the cash lines then drop out. A typed "value" or "figure" with digits is checked against the days.
Light one stage or the payables with "lit": true: its arc and its term take the accent, and the lever speaks to it.
With nothing lit, the cash cycle arc takes the accent and the lever speaks to the longest stage. With per_day, the cash
each term ties up prints under its name. Stage arcs run navy, blue, mid blue in order; the supplier arc is
pale. Start from the alt file: slide 2 has 3 stages, slide 3 a negative cycle."""

# ---------------------------------------------------------------- grid, inches
NAME_PT, VAL_PT, HERO_PT, BODY_PT = 14, 20, 48, 12
CX, CY = 3.90, 4.02
R_IN, R_MID = 1.08, 1.56                 # the stage ring
R_M0, R_OUT = 1.64, 1.82                 # the money ring round it
OPEN = 30                                # degrees left open at the top
LAB_R = 2.00
ARC_R = 2.06                             # words of an outer arc
ARC_W = 1.25                             # widest the words of an outer arc may run
PX = 7.62                                # the right column
PW = R_ - PX
STAGE_TONES = [NAVY, BLUE, MID]


def warn(msg):
    print("FIT slide: " + msg)


def th(rows, w):
    return 0.05 + sum(lines_needed(t, pt, b, w) * pt * 1.2 / 72 + 0.03 for t, pt, b in rows)


def fmt(v):
    return f"{v:,.0f}" if abs(v - round(v)) < 1e-9 else f"{v:,.1f}"


def typed(label, text, value, tol=0.5):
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
        warn(f"{label} is typed as {text} but the days give {fmt(round(value, 1))}")

def money(c, v):
    return c["money"].format(fmt(v)).replace("Rs ", "Rs ").replace(" Cr", " Cr")


def figures(c):
    """Every number from the days: the cycle, the ring's length and the cash lines."""
    stot = sum(st["days"] for st in c["stages"])
    pay = c["payables"]["days"]
    cyc = stot - pay
    for i, st in enumerate(c["stages"]):
        typed(f"stage {i + 1}", st.get("value"), st["days"])
    typed("the payables", c["payables"].get("value"), pay)
    typed("the cycle", c["cycle"].get("figure"), cyc)
    if sum(1 for t in c["stages"] + [c["payables"]] if t.get("lit")) > 1:
        warn("light only one term")
    return dict(stot=stot, pay=pay, cyc=cyc, ring=max(stot, pay))


def ang(f, d):
    """The angle on the page for a day count: clockwise from the open top."""
    return -90 + OPEN / 2 + (360 - OPEN) * d / f["ring"]


def ring(s, a0, a1, r0, r1, fill, name):
    pts = arc_pts(CX, CY, r1, a0, a1, 40) + arc_pts(CX, CY, r0, a1, a0, 40)
    return poly(s, pts, fill, name)


def at(a, r):
    return CX + r * math.cos(math.radians(a)), CY + r * math.sin(math.radians(a))


def spot(a, r, rows, boxes, maxw=9.0):
    """Where words at angle a would sit, and whether they would meet other words or leave the ring's space."""
    w = min(max(_width(t, BODY_PT, False) for t, _ in rows) + 0.12, maxw)
    h = th([(t, BODY_PT, False) for t, _ in rows], w)
    lx, ly = at(a, r)
    ca, sa = math.cos(math.radians(a)), math.sin(math.radians(a))
    x0 = lx - w if ca < -0.25 else (lx if ca > 0.25 else lx - w / 2)
    y0 = ly - h if sa < -0.35 else (ly if sa > 0.35 else ly - h / 2)
    bad = any(not (x0 + w < o[0] or o[0] + o[2] < x0 or y0 + h < o[1] or o[1] + o[3] < y0) for o in boxes)
    return bad or x0 < L - 0.01 or x0 + w > PX - 0.15


def outside(s, a, r, rows, name, boxes, color=INK, what="label", maxw=9.0):
    """Words just outside the ring at angle a, set away from the ring on the side they sit."""
    w = min(max(_width(t, BODY_PT, False) for t, _ in rows) + 0.12, maxw)
    h = th([(t, BODY_PT, False) for t, _ in rows], w)
    lx, ly = at(a, r)
    ca, sa = math.cos(math.radians(a)), math.sin(math.radians(a))
    x0 = lx - w if ca < -0.25 else (lx if ca > 0.25 else lx - w / 2)
    y0 = ly - h if sa < -0.35 else (ly if sa > 0.35 else ly - h / 2)
    al = PP_ALIGN.RIGHT if ca < -0.25 else (PP_ALIGN.LEFT if ca > 0.25 else PP_ALIGN.CENTER)
    for o in boxes:
        if not (x0 + w < o[0] or o[0] + o[2] < x0 or y0 + h < o[1] or o[1] + o[3] < y0):
            warn(f"the {what} '{rows[0][0]}' meets another label; two days fall too close on the ring")
    if x0 < L - 0.01 or x0 + w > PX - 0.15:
        warn(f"the {what} '{rows[0][0]}' runs out of the ring's space")
    boxes.append((x0, y0, w, h))
    write(s, x0, y0, w, h, [(t, 1, False, col) for t, col in rows], name, pt=BODY_PT, color=color, align=al)


def words(s, c, f):
    """Every word round the ring, drawn under the rings so no ring sits over a label."""
    lw = _width(c["loop_label"], BODY_PT, False) + 0.2
    write(s, CX - lw / 2, 1.12, lw, 0.30, [(c["loop_label"], 1, False)], "Loop label", pt=BODY_PT, color=MID,
          anchor=MIDDLE, align=PP_ALIGN.CENTER)
    boxes, d = [], 0
    ev = [("Start event", 0, c["start"]["event"])]
    for i, st in enumerate(c["stages"]):
        d += st["days"]
        ev.append((f"Stage {i + 1} event" if i < len(c["stages"]) - 1 else "Collection event", d, st["event"]))
    ev.append(("Suppliers event", f["pay"], c["payables"]["event"]))
    for nm, day, name in ev:
        outside(s, ang(f, day), LAB_R, [(name, NAVY), (c["day"].format(fmt(day)), INK)], nm + " label", boxes)
    # the words of the two outer arcs, at the middle of each
    a, held = c["arcs"], f["cyc"] < 0
    lo, hi = min(f["pay"], f["stot"]), max(f["pay"], f["stot"])
    sup_end = f["stot"] if held else f["pay"]
    for nm, d0, d1, n, txt in (("Supplier arc words", 0, sup_end, f["pay"], a["suppliers"]),
                               ("Cash cycle arc words", lo, hi, abs(f["cyc"]), a["held"] if held else a["cycle"])):
        if d1 - d0 < 6:
            continue
        rows = [(a["days"].format(fmt(n)), MID), (txt, MID)]
        tries = [(u, r) for r in (ARC_R + 0.10, ARC_R + 0.50) for u in (0.5, 0.38, 0.62, 0.26, 0.74, 0.16, 0.84)]
        u, r = next(((u, r) for u, r in tries if not spot(ang(f, d0 + (d1 - d0) * u), r, rows, boxes, ARC_W)), tries[0])
        outside(s, ang(f, d0 + (d1 - d0) * u), r, rows, nm, boxes, color=MID, what="arc words", maxw=ARC_W)   # slide, then step out


def loop(s, c, f):
    """The two rings, the arrow over the open top, and a dot at every event."""
    lit_any = any(t.get("lit") for t in c["stages"] + [c["payables"]])
    a0, d = ang(f, 0), 0
    for i, st in enumerate(c["stages"]):
        d += st["days"]
        a1 = ang(f, d)
        ring(s, a0 + 0.8, a1 - 0.8, R_IN, R_MID, RED if st.get("lit") else STAGE_TONES[i], f"Stage {i + 1} arc")
        a0 = a1
    held = f["cyc"] < 0
    sup_end = f["stot"] if held else f["pay"]
    ring(s, ang(f, 0) + 0.8, ang(f, sup_end) - 0.8, R_M0, R_OUT, RED if c["payables"].get("lit") else PALE,
         "Supplier credit arc")
    lo, hi = min(f["pay"], f["stot"]), max(f["pay"], f["stot"])
    if hi - lo > 0.5:
        ring(s, ang(f, lo) + 0.8, ang(f, hi) - 0.8, R_M0, R_OUT, NAVY if lit_any else RED,
             "Supplier cash held arc" if held else "Cash cycle arc")
    # the open top: the collected cash goes round to buy the next stock
    curve(s, arc_pts(CX, CY, (R_IN + R_MID) / 2, ang(f, f["ring"]) + 3, ang(f, 0) + 360 - 4, 12), "Loop arrow", color=MID, w=1.5)
    d, marks = 0, [("Start", 0)]
    for i, st in enumerate(c["stages"]):
        d += st["days"]
        marks.append((f"Stage {i + 1}", d))
    marks.append(("Suppliers", f["pay"]))
    for nm, day in marks:
        x, y = at(ang(f, day), R_OUT + 0.08)
        named(box(s, x - 0.05, y - 0.05, 0.10, 0.10, fill=NAVY, kind=MSO_SHAPE.OVAL), f"{nm} event dot")


def hole(s, c, f):
    """The cycle in days, in the hole of the ring, with the cash it ties up."""
    cy = c["cycle"]
    held = f["cyc"] < 0
    w = 2 * R_IN - 0.36
    rows = [(fmt(abs(f["cyc"])), HERO_PT, True), (cy["unit_held"] if held else cy["unit"], NAME_PT, False)]
    paras = [(fmt(abs(f["cyc"])), HERO_PT / BODY_PT, True, NAVY), (rows[1][0], NAME_PT / BODY_PT, False, NAVY)]
    if c.get("per_day"):
        key = "cash_held" if held else "cash"
        if "{}" not in cy[key]:
            typed("the cash line", cy[key], abs(f["cyc"]) * c["per_day"])
        cash = cy["cash_held" if held else "cash"].format(money(c, abs(f["cyc"]) * c["per_day"]))
        rows.append((cash, BODY_PT, False))
        paras.append((cash, 1, False, INK))
    h = th(rows, w)
    write(s, CX - w / 2, CY - h / 2, w, h, paras, "Cycle in days", pt=BODY_PT, color=NAVY, align=PP_ALIGN.CENTER)


def equation(s, c, f, y):
    """The same days as one equation in a row: each number over a bar in its arc's colour, its name under it."""
    lit_any = any(t.get("lit") for t in c["stages"] + [c["payables"]])
    terms = [(st["name"], st["days"], RED if st.get("lit") else STAGE_TONES[i], "+" if i else "") for i, st in enumerate(c["stages"])]
    p = c["payables"]
    terms.append((p["name"], p["days"], RED if p.get("lit") else PALE, "−"))
    terms.append((c["cycle"]["name"], f["cyc"], NAVY if lit_any else RED, "="))
    OP = 0.30
    tw = (PW - OP * (len(terms) - 1)) / len(terms)
    write(s, PX, y, PW, 0.32, [(c["sum_head"], 1, False)], "Sum heading", pt=NAME_PT, color=NAVY, anchor=MIDDLE)
    rule(s, PX, y + 0.38, PX + 1.2, y + 0.38, "Sum heading rule", color=NAVY, w=1.5)
    y += 0.48
    h = th([(c["sum_line"], BODY_PT, False)], PW)
    write(s, PX, y, PW, h, [(c["sum_line"], 1, False)], "Sum line", pt=BODY_PT, color=INK)
    y += h + 0.14
    x, bottom = PX, y
    for i, (name, days, tone, op) in enumerate(terms):
        if op:
            write(s, x - OP, y, OP, 0.46, [(op, 1, False)], f"Term {i + 1} sign", pt=VAL_PT, color=MID, anchor=MIDDLE,
                  align=PP_ALIGN.CENTER)
        val = fmt(days).replace("-", "−")
        if _width(val, VAL_PT, True) > tw:
            warn(f"the term '{name}' is too narrow for its number")
        write(s, x, y, tw, 0.46, [(val, 1, True)], f"Term {i + 1} value", pt=VAL_PT, color=NAVY, anchor=MIDDLE)
        named(box(s, x, y + 0.50, min(tw - 0.12, 0.70), 0.08, fill=tone, line=MID if tone == PALE else None, lw=0.5),
              f"Term {i + 1} tone")
        nh = th([(name, BODY_PT, i == len(terms) - 1)], tw)
        if lines_needed(name, BODY_PT, i == len(terms) - 1, tw) > 3:
            warn(f"the term name '{name}' needs more than three lines")
        write(s, x, y + 0.64, tw, nh, [(name, 1, i == len(terms) - 1)], f"Term {i + 1} name", pt=BODY_PT, color=INK)
        bottom = max(bottom, y + 0.64 + nh)
        x += tw + OP
    if c.get("per_day"):
        x, y = PX, bottom + 0.06
        for i, (name, days, tone, op) in enumerate(terms):
            v = money(c, abs(days) * c["per_day"])
            if _width(v, BODY_PT, True) > tw:
                warn(f"the cash under '{name}' is too wide for its term")
            write(s, x, y, tw, 0.28, [(v, 1, True)], f"Term {i + 1} cash", pt=BODY_PT, color=NAVY, anchor=MIDDLE)
            x += tw + OP
        bottom = y + 0.28
    return bottom


def lever(s, c, f, y):
    """The one term to work on: what drives it, and the cash a day and the target free."""
    lv = c["lever"]
    lit = next((t for t in c["stages"] + [c["payables"]] if t.get("lit")), None)
    if not lit:
        lit = max(c["stages"], key=lambda t: t["days"])     # nothing lit: the longest stage is the term to work on
    rule(s, PX, y, R_, y, "Lever rule", color=PALE, w=0.75)
    y += 0.16
    head = lv["head"].format(lit["name"])
    rows = [(head, NAME_PT, True), (lv["line"], BODY_PT, False)]
    h = th(rows, PW)
    write(s, PX, y, PW, h, [(head, NAME_PT / BODY_PT, True, NAVY), (lv["line"], 1, False, INK)], "Lever words", pt=BODY_PT,
          color=INK)
    y += h + 0.14
    if not c.get("per_day"):
        return y
    figs = [(money(c, c["per_day"]), lv["per_day_line"])]
    if lv.get("target") is not None:
        cut = lit["days"] - lv["target"]
        if lit is c["payables"]:
            cut = -cut                               # fewer supplier days ties up more cash
        figs.append((money(c, abs(cut) * c["per_day"]), lv["target_line"].format(fmt(lv["target"]))))
    w = (PW - 0.30) / len(figs)
    hh = 0
    for i, (v, t) in enumerate(figs):
        rows = [(v, VAL_PT, True), (t, BODY_PT, False)]
        hh = max(hh, th(rows, w))
        write(s, PX + i * (w + 0.30), y, w, th(rows, w), [(v, VAL_PT / BODY_PT, True, NAVY), (t, 1, False, INK)],
              f"Lever figure {i + 1}", pt=BODY_PT, color=INK)
    return y + hh


def close(s, c, y):
    ch = th([(plain(c["close"]), NAME_PT, False)], PW)
    y = max(y + 0.24, 6.62 - ch - 0.08)
    if y + ch + 0.08 > 6.72:
        warn("the closing line runs past the foot; shorten the lever words")
    rule(s, PX, y, R_, y, "Closing rule", color=PALE, w=0.75)
    tb = write(s, PX, y + 0.08, PW, ch, [(plain(c["close"]), 1, False)], "Closing line", pt=NAME_PT, color=NAVY)
    bold_leads(tb, [c["close"]])


def draw(slide, c):
    s = slide
    f = figures(c)
    hole(s, c, f)
    words(s, c, f)
    loop(s, c, f)
    y = equation(s, c, f, 1.30)
    n0 = len(s.shapes)
    y1 = lever(s, c, f, y + 0.30)
    ch = th([(plain(c["close"]), NAME_PT, False)], PW)
    free = (6.62 - ch - 0.08 - 0.24) - y1
    if free > 0.30:                                  # share the free height above and below the lever, no blank block
        shift = Inches(free / 2)
        for sh in list(s.shapes)[n0:]:
            sh.top = sh.top + shift
        y1 += free / 2
    close(s, c, y1)
    tidy_footer(s)


if __name__ == "__main__":
    make("cash_cycle_loop", draw, CONTENT, "cash_cycle_loop.pptx", NOTES)
    make("cash_cycle_loop", draw, [ALT, ALT2], "cash_cycle_loop_alt.pptx", NOTES)
    make("cash_cycle_loop", draw, STRESS, "cash_cycle_loop_stress.pptx", NOTES)
