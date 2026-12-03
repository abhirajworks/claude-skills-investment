"""Blank design template: value creation from entry to exit. A bridge walks the equity value from the price at entry to
the value at exit: one floating step per lever (revenue growth, margin, the multiple, debt paid down), each as tall as the
value it added. A lever that took value away steps the bridge down and is hatched. Braces over the steps gather the
levers into kinds, operating and financial, each with its share of the net gain. Under every step its name, the measure
that moved and one short line. One step, the one the story turns on, is lit, a negative one included. On the right one
display figure, the money multiple, with the yearly return and two points.
Every value on the page is worked out from the sizes: each step's value, exit, the brace shares, the multiple and the
yearly return.
All words live in CONTENT; draw() holds layout only. Takes 3 to 5 levers (a lever can be negative) and 1 or 2 braces.
Uses qkit.py from the skill's tool/kits folder. All editable PowerPoint, no pictures."""
import re

from qkit import (BLUE, INK, L, MID, MIDDLE, NAVY, PALE, PP_ALIGN, R_, RED, WHITE, arc_pts, bold_leads, box, make, named,
                  plain, rule, tidy_footer, write)
from kit import Pt, _width, lines_needed, rgb  # noqa: E402  qkit puts the tool folder on the path

# ---------------------------------------------------------------- words
HOW = "How it was done"

CONTENT = {
    "title": "Action title states the finding in one full sentence",
    "source": "Source: add source",
    "money": "Rs {} Cr",                          # how a value prints; every number comes from a size
    "start": {"name": "Entry equity", "size": 400, "line": "Price at entry"},
    "levers": [
        {"name": "Revenue growth", "size": 260, "metric": "Rs XX Cr to Rs XX Cr", "line": HOW, "lit": True},
        {"name": "Margin gain", "size": 120, "metric": "XX% to XX%", "line": HOW},
        {"name": "Multiple change", "size": 90, "metric": "XX.Xx to XX.Xx", "line": HOW},
        {"name": "Debt paid down", "size": 150, "metric": "Rs XX Cr to Rs XX Cr", "line": HOW},
    ],
    "end": {"name": "Exit equity", "line": "Price at exit"},
    "braces": [{"name": "Operating levers", "share": "{}% of the net gain", "first": 1, "last": 2},
               {"name": "Financial levers", "share": "{}% of the net gain", "first": 3, "last": 4}],
    "hero": {"line": "Money back on each rupee of equity put in", "years": 5, "sub": "{}% a year over {} years"},
    "points": ["First point | short line on the lever that did the most and why it held",
               "Second point | short line on how much of the gain rode on the multiple"],
    "close": "What it means | one sentence on where the value came from, with XX% and Rs XX Cr as the key numbers.",
}

ALT = dict(
    CONTENT,
    title="Action title states the finding in one full sentence, and this one runs on to a second line to test the fit",
    levers=[{"name": "Revenue growth", "size": 300, "metric": "Rs XX Cr to Rs XX Cr", "line": HOW, "lit": True},
            {"name": "Margin gain", "size": 140, "metric": "XX% to XX%", "line": HOW},
            {"name": "Debt paid down", "size": 120, "metric": "Rs XX Cr to Rs XX Cr", "line": HOW}],
    braces=[{"name": "Operating levers", "share": "{}% of the gain", "first": 1, "last": 2},
            {"name": "Financial", "share": "{}%", "first": 3, "last": 3}],
    hero=dict(CONTENT["hero"], years=4),
)
ALT2 = dict(                                      # two negative levers, and the lit one is a loss
    CONTENT,
    levers=[{"name": "Revenue growth", "size": 240, "metric": "Rs XX Cr to Rs XX Cr", "line": HOW},
            {"name": "Margin gain", "size": 130, "metric": "XX% to XX%", "line": HOW},
            {"name": "Multiple change", "size": -60, "metric": "XX.Xx to XX.Xx", "line": HOW, "lit": True},
            {"name": "Debt paid down", "size": 160, "metric": "Rs XX Cr to Rs XX Cr", "line": HOW},
            {"name": "Fees and dilution", "size": -40, "metric": "XX% of the gain", "line": "What it cost"}],
    braces=[{"name": "Operating levers", "share": "{}% of the net gain", "first": 1, "last": 2},
            {"name": "Financial levers", "share": "{}% of the net gain", "first": 3, "last": 5}],
)

LONG_HOW = "Longer note here"
STRESS = dict(
    CONTENT,
    title="Action title states the finding in one full sentence and runs to the very end of the second title line here",
    source="Source: add source, with the file, the sheet, the period and the basis of each number set out in one long line across the foot",
    start={"name": "Entry equity value", "size": 4000, "line": "Value at entry X"},
    levers=[{"name": "Revenue growth XX", "size": 2600, "metric": "Rs X,XXX Cr to Rs X,XXX Cr", "line": LONG_HOW, "lit": True},
            {"name": "Margin gain, long", "size": 1200, "metric": "XX.X% to XX.X%", "line": LONG_HOW},
            {"name": "Multiple change X", "size": 900, "metric": "XX.Xx to XX.Xx", "line": LONG_HOW},
            {"name": "Debt paid down XX", "size": 1500, "metric": "Rs X,XXX Cr to Rs X,XXX Cr", "line": LONG_HOW}],
    end={"name": "Exit equity value", "line": "Value at exit XX"},
    braces=[{"name": "Operating levers, long", "share": "{}% of the net gain", "first": 1, "last": 2},
            {"name": "Financial levers, long", "share": "{}% of the net gain", "first": 3, "last": 4}],
    hero={"line": "Money back on each rupee of equity put in at the start", "years": 5.5, "sub": "{}% a year over {} years"},
    points=["First point | a longer line on the lever that did the most and why it held",
            "Second point | a longer line on how much of the gain rode on the multiple"],
    close="What it means | one longer sentence on where the value came from, with XX.X% and Rs X,XXX Cr as the key numbers.",
)

NOTES = """How to fill this page.
Character limits, spaces included. Title 110. Step name 18 (two lines at most). Metric 26 over two lines. Step line 16 on
one line. Brace name 22 with its share line 22 on one line over the levers it gathers; a brace over one lever takes a
short name (10) and share ("{}%"). Display line 60, the sub line 30 with {} for the yearly return and {} for the years.
Each point 90 over three lines. Closing line 120.
Counts. Levers 3 to 5, in the order they are told. Braces 1 or 2: first and last are the lever numbers each one gathers,
counting the first lever as 1; braces must not overlap.
Numbers. Type only sizes, as plain numbers in the unit set by money (for example "Rs {} Cr"), and the years held. The page
works out the rest: every step's value, exit (entry plus the levers), each brace's share of the net gain (negative
levers inside a brace count against it), the money multiple (exit over entry) and the yearly return. A typed "value",
exit "size", hero "figure" or a brace "share" typed in full (no {}) with digits is checked and prints a FIT line when
it differs. A minus may sit anywhere before the digits: "−Rs 180 Cr" reads as minus 180.
A negative size steps the bridge down and the step is hatched. Light one step with "lit": true, a negative one too; it is
the only accent on the page.
Start from the alt file for other counts: slide 2 has 3 levers and a brace over one lever; slide 3 has 5 levers, two of
them negative, with the loss lit."""

# ---------------------------------------------------------------- grid, inches
NAME_PT, VAL_PT, HERO_PT, BODY_PT = 14, 14, 48, 12
BX0, BX1 = L, 9.92                       # the bridge
PX = 10.28                               # the right column
PW = R_ - PX
PT, PB = 2.06, 4.58                      # tallest bar top, base line
BAR_W = min(1.0, 2.45 / (PB - PT))       # a full height bar stays under 2.5 square inches, so it never reads as a panel
TXT_Y = PB + 0.14
CLOSE_RULE, CLOSE_Y, CLOSE_H = 6.20, 6.25, 0.32


def nb(t):
    """Keep a currency and its unit on the same line as the number: Rs XX Cr never breaks."""
    return t.replace("Rs ", "Rs ").replace(" Cr", " Cr")


def warn(msg):
    print("FIT slide: " + msg)


def fmt(v, dp=None):
    if dp is None:
        dp = 0 if abs(v - round(v)) < 1e-9 else 1
    return f"{v:,.{dp}f}"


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
        warn(f"{label} is typed as {text} but the sizes give {fmt(round(value, 1))}")

def prepare(c):
    """Every value from the sizes: the steps, exit, the brace shares, the multiple and the yearly return."""
    c = dict(c)
    money = lambda v: c["money"].format(fmt(abs(v))).replace("Rs ", "Rs ").replace(" Cr", " Cr")
    st = c["start"]["size"]
    levers = []
    for i, it in enumerate(c["levers"]):
        typed(f"lever {i + 1}", it.get("value"), it["size"])
        levers.append(dict(it, value=("\u2212" if it["size"] < 0 else "+") + money(it["size"])))
    end = st + sum(it["size"] for it in levers)
    if "size" in c["end"]:
        typed("exit", c["end"]["size"], end)
    c["start"] = dict(c["start"], value=money(st))
    c["end"] = dict(c["end"], size=end, value=money(end))
    c["levers"] = levers
    gain = end - st
    braces = []
    for b in c["braces"]:
        part = sum(it["size"] for it in levers[b["first"] - 1:b["last"]])
        sh = 100 * part / gain if gain else 0
        typed(f"the share of '{b['name']}'", b.get("figure"), sh, 0.5)
        if "{}" not in b["share"]:                   # a share typed in full is checked like any other figure
            typed(f"the share of '{b['name']}'", b["share"], sh, 0.5)
        braces.append(dict(b, share=b["share"].replace("{}", fmt(round(sh)))))
    if any(b["first"] <= a["last"] and a["first"] <= b["last"] for i, a in enumerate(c["braces"]) for b in c["braces"][i + 1:]):
        warn("two braces gather the same lever")
    c["braces"] = braces
    h = dict(c["hero"])
    mult = end / st
    typed("the money multiple", h.get("figure"), mult, 0.05)
    h["figure"] = f"{mult:.2f}x"
    yrs = h.get("years")
    if yrs:
        irr = (mult ** (1 / yrs) - 1) * 100 if mult > 0 else -100
        if "{}" not in h["sub"]:
            typed("the yearly return line", h["sub"], irr, 0.05)
        h["sub"] = h["sub"].format(fmt(round(irr, 1), 1), fmt(yrs))
    else:
        h["sub"] = ""
    c["hero"] = h
    if sum(1 for it in [c["start"], c["end"]] + levers if it.get("lit")) > 1:
        warn("light only one step")
    return c


def th(rows, w):
    return 0.05 + sum(lines_needed(t, pt, b, w) * pt * 1.2 / 72 + 0.03 for t, pt, b in rows)


def path(s, pts, name, color=MID, w=1.0, dots=False):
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
    if dots:
        sh.line.dash_style = MSO_LINE.ROUND_DOT
    return sh


def brace(s, xa, xb, y, h, name):
    """A curly brace lying on its side: ends down towards the steps, the tip up towards its name."""
    r = h / 2
    xm = (xa + xb) / 2
    pts = arc_pts(xa + r, y + h, r, 180, 270, 8) + arc_pts(xm - r, y, r, 90, 0, 8)
    pts += arc_pts(xm + r, y, r, 180, 90, 8) + arc_pts(xb - r, y + h, r, 270, 360, 8)
    return path(s, pts, name, color=NAVY, w=1.5)


def bars(c):
    """Every step as (kind, item, low, high), on one scale."""
    out = [("start", c["start"], 0, c["start"]["size"])]
    run = c["start"]["size"]
    for it in c["levers"]:
        lo, hi = sorted((run, run + it["size"]))
        out.append(("lever", it, lo, hi))
        run += it["size"]
    out.append(("end", c["end"], 0, c["end"]["size"]))
    return out


def hatch(sh):
    """A lever that took value away: hatched, with a navy edge, so it reads as a loss and is never the faintest mark."""
    from pptx.enum.dml import MSO_PATTERN
    sh.fill.patterned()
    sh.fill.pattern = MSO_PATTERN.WIDE_UPWARD_DIAGONAL
    sh.fill.fore_color.rgb = rgb(MID)
    sh.fill.back_color.rgb = rgb(WHITE)
    sh.line.color.rgb = rgb(NAVY)
    sh.line.width = Pt(1.25)
    return sh


def draw(slide, c):
    s = slide
    c = prepare(c)
    steps = bars(c)
    n = len(steps)
    slot = (BX1 - BX0) / n
    top = max(hi for *_, hi in steps)
    k = (PB - PT) / top

    def X(i):
        return BX0 + slot * i + (slot - BAR_W) / 2

    def Y(v):
        return PB - v * k

    rule(s, BX0, PB, BX1, PB, "Base line", color=MID, w=0.75)
    # steps, their values and the dotted run from one to the next
    for i, (kind, it, lo, hi) in enumerate(steps):
        neg = kind == "lever" and it["size"] < 0
        fill = RED if it.get("lit") else (MID if kind == "lever" else NAVY)
        nm = f"Step {i + 1}"
        h = max((hi - lo) * k, 0.02)
        bar = named(box(s, X(i), Y(hi), BAR_W, h, fill=fill), nm + " bar")
        if neg and not it.get("lit"):
            hatch(bar)
        vw = slot - 0.06
        if _width(it["value"], VAL_PT, True) > vw:
            warn(f"the value {it['value']} is too wide for its step")
        write(s, BX0 + slot * i + 0.03, Y(hi) - 0.36, vw, 0.32, [(it["value"], 1, True)], nm + " value", pt=VAL_PT,
              color=NAVY, anchor=MIDDLE, align=PP_ALIGN.CENTER)
        if i < n - 1:
            level = hi if (kind != "lever" or it["size"] >= 0) else lo
            path(s, [(X(i) + BAR_W, Y(level)), (X(i + 1), Y(level))], nm + " run", color=MID, w=1.0, dots=True)
        # the words under each step
        rows = [(it["name"], NAME_PT, False)]
        if it.get("metric"):
            rows.append((nb(it["metric"]), BODY_PT, False))
        rows.append((it["line"], BODY_PT, False))
        tw = slot - 0.14
        if lines_needed(it["line"], BODY_PT, False, tw) > 1:
            warn(f"the line under step {i + 1} must sit on one line")
        h_t = th(rows, tw)
        if TXT_Y + h_t > CLOSE_RULE - 0.06:
            warn(f"the words under step {i + 1} run into the closing line")
        paras = [(it["name"], NAME_PT / BODY_PT, False, NAVY)]
        if it.get("metric"):
            paras.append((nb(it["metric"]), 1, False, BLUE))
        paras.append((it["line"], 1, False, INK))
        write(s, BX0 + slot * i + 0.07, TXT_Y, tw, h_t, paras, nm + " words", pt=BODY_PT, color=INK, align=PP_ALIGN.CENTER)
    # braces over the levers they gather, all on one level above the tallest lever they cover
    gathered = [i for b in c["braces"] for i in range(b["first"], b["last"] + 1)]
    yb = min(min(Y(steps[i][3]) for i in gathered) - 0.52, PT - 0.44)
    labs = []
    for j, b in enumerate(c["braces"]):
        xa, xb = X(b["first"]) - 0.06, X(b["last"]) + BAR_W + 0.06
        brace(s, xa, xb, yb, 0.16, f"Brace {j + 1}")
        lw = _width(b["name"], NAME_PT, True) + _width("  " + b["share"], BODY_PT, False) + 0.2
        labs.append([(xa + xb) / 2 - lw / 2, lw])
    if len(labs) == 2:                                  # two names that would meet move apart, each away from the other
        over = labs[0][0] + labs[0][1] + 0.16 - labs[1][0]
        if over > 0:
            labs[0][0] -= over / 2
            labs[1][0] += over / 2
    for j, b in enumerate(c["braces"]):
        x0, lw = labs[j]
        cx = x0 + lw / 2
        if x0 < BX0 - 0.01 or x0 + lw > PX - 0.30:
            warn(f"the name of brace {j + 1} is too long for the room over its levers; shorten it")
        lab = f"{b['name']}  {b['share']}"
        if yb - 0.36 < 1.10:
            warn(f"brace {j + 1} has no room above it; the levers under it are too tall")
        tb = write(s, cx - lw / 2, yb - 0.36, lw, 0.32, [(lab, 1, False)], f"Brace {j + 1} name", pt=BODY_PT, color=NAVY,
                   anchor=MIDDLE, align=PP_ALIGN.CENTER)
        p = tb.text_frame.paragraphs[0]
        r0 = p.runs[0]
        r0.text, r0.font.bold, r0.font.size = b["name"], True, Pt(NAME_PT)
        r1 = p.add_run()
        r1.text = "  " + b["share"]
        r1.font.size, r1.font.bold, r1.font.name = Pt(BODY_PT), False, r0.font.name
        r1.font.color.rgb = rgb(INK)
    side(s, c)
    close(s, c)
    tidy_footer(s)


def side(s, c):
    """The money multiple as the display figure, what it means, and two points."""
    h = c["hero"]
    rule(s, PX - 0.18, PT - 0.40, PX - 0.18, PB + 1.50, "Side column rule", color=PALE, w=1.0)
    y = PT - 0.40
    rows = [(h["figure"], HERO_PT, True), (h["line"], NAME_PT, False)] + ([(h["sub"], BODY_PT, False)] if h["sub"] else [])
    hh = th(rows, PW)
    paras = [(h["figure"], HERO_PT / BODY_PT, True, NAVY), (h["line"], NAME_PT / BODY_PT, False, NAVY)]
    if h["sub"]:
        paras.append((h["sub"], 1, False, INK))
    write(s, PX, y, PW, hh, paras, "Display figure", pt=BODY_PT, color=INK)
    y += hh + 0.18
    rule(s, PX, y, PX + 1.0, y, "Points rule", color=NAVY, w=1.25)
    y += 0.10
    pts = c["points"]
    ph = th([(plain(p), BODY_PT, False) for p in pts], PW) + 0.04 * len(pts)
    if y + ph > CLOSE_RULE - 0.06:
        warn("the points run into the closing line")
    tb = write(s, PX, y, PW, ph, [(plain(p), 1, False) for p in pts], "Points", pt=BODY_PT, color=INK)
    for p in tb.text_frame.paragraphs:
        p.space_after = Pt(4)
    bold_leads(tb, pts)


def close(s, c):
    rule(s, L, CLOSE_RULE, R_, CLOSE_RULE, "Closing rule", color=PALE, w=0.75)
    tb = write(s, L, CLOSE_Y, R_ - L, CLOSE_H, [(plain(c["close"]), 1, False)], "Closing line", pt=NAME_PT, color=NAVY,
               anchor=MIDDLE)
    bold_leads(tb, [c["close"]])


if __name__ == "__main__":
    make("value_creation_bridge", draw, CONTENT, "value_creation_bridge.pptx", NOTES)
    make("value_creation_bridge", draw, [ALT, ALT2], "value_creation_bridge_alt.pptx", NOTES)
    make("value_creation_bridge", draw, STRESS, "value_creation_bridge_stress.pptx", NOTES)
