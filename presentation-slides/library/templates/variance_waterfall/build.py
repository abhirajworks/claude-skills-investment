"""Blank design template: plan against actual as a split waterfall with pointers. The plan stands on the left and the
actual on the right; between them every gain climbs first, largest first, then every miss falls, largest first, so the
page reads as what went better, then what went worse. A dashed plan line runs across the whole bridge, so the gap
between it and the actual is the variance, named with its value and its share of plan. The scale starts above zero, as
plan and actual are large next to the gaps; a white break mark on both tall bars says so. Under the names two thin
brackets total the gains and the misses. Numbered dots over bars tie them to three to five plain pointers on the right.
Every number on the page is worked out from the sizes: each variance, both group totals, the actual and the gap to plan.
All words live in CONTENT; draw() holds layout only. Takes 1 to 4 gains and 1 to 4 misses (6 in all), and 3 to 5
pointers.
Uses qkit.py from the skill's tool/kits folder. All editable PowerPoint, no pictures."""
import math
import re

from qkit import (INK, L, MID, MIDDLE, NAVY, PALE, PP_ALIGN, R_, RED, WHITE, bold_leads, box, make, named, plain, poly,
                  rule, tidy_footer, write)
from kit import MSO_SHAPE, Pt, _width, lines_needed, rgb  # noqa: E402  qkit puts the tool folder on the path

# ---------------------------------------------------------------- words
CONTENT = {
    "title": "Action title states the finding in one full sentence",
    "source": "Source: add source",
    "money": "Rs {} Cr",                          # how a value prints; every number comes from a size
    "unit": "Rs Cr, full year, plan against actual",
    "plan": {"name": "Plan"},
    "actual": {"name": "Actual"},
    "plan_size": 1200,
    "variances": [                                # gains positive, misses negative, any order: the page sorts them
        {"name": "Price rise", "size": 70, "pointer": 1},
        {"name": "New customers", "size": 40, "pointer": 2},
        {"name": "Lower freight", "size": 20},
        {"name": "Volume shortfall", "size": -110, "lit": True, "pointer": 3},
        {"name": "Raw material cost", "size": -60, "pointer": 4},
        {"name": "Plant downtime", "size": -25},
    ],
    "groups": {"gains": "Gains {}", "misses": "Misses {}"},
    "gap": "against plan, {}% of the plan",
    "plan_line": "Plan",
    "pointers": [
        "Lead words | short line on the gain that beat plan the most and whether it will last",
        "Lead words | short line on the new customers, where they came from and how many stay",
        "Lead words | short line on the miss the story turns on, its cause and when it ends",
        "Lead words | short line on the cost miss and what the team is doing about it",
    ],
    "close": "What it means | one sentence on plan against actual, with XX% and Rs XX Cr as the key numbers.",
}

ALT = dict(
    CONTENT,
    title="Action title states the finding in one full sentence, and this one runs on to a second line to test the fit",
    variances=[{"name": "Price rise", "size": 90, "pointer": 1, "lit": True},
               {"name": "Lower freight", "size": 20, "pointer": 2},
               {"name": "Volume shortfall", "size": -40, "pointer": 3}],
    pointers=CONTENT["pointers"][:3],
)
ALT2 = dict(
    CONTENT,
    variances=CONTENT["variances"][:2] + [{"name": "Lower freight", "size": 20}] + CONTENT["variances"][3:5]
    + [{"name": "Plant downtime", "size": -25, "pointer": 5}],
    pointers=CONTENT["pointers"] + ["Lead words | short line on the downtime and the one plant behind it"],
)
STRESS = dict(
    ALT2,
    title="Action title states the finding in one full sentence and runs to the very end of the second title line here",
    source="Source: add source, with the file, the sheet, the period and the basis of each number set out in one long line across the foot",
    unit="Rs Cr, full year, plan against actual as reported",
    plan={"name": "Plan, long name"},
    actual={"name": "Actual, long name"},
    plan_size=12000,
    variances=[dict(v, name=v["name"][:15] + " X", size=v["size"] * 10 + (5 if v["size"] > 0 else -5)) for v in ALT2["variances"]],
    pointers=[p.replace("short line", "a longer line") for p in ALT2["pointers"]],
    close="What it means | one longer sentence on plan against actual, with XX.X% and Rs X,XXX Cr as the key numbers.",
)

NOTES = """How to fill this page.
Character limits, spaces included. Title 110. Unit line 50. Bar name 18 over two lines. Group words 14 with {} for the
total. Gap line 40 with {} for the share of plan; the gap itself prints over it as the column's figure. Each pointer 110 over three lines, lead words first then
" | ". Closing line 120.
Counts. Gains 1 to 4 and misses 1 to 4, 6 in all, typed in any order: the page puts gains first, then misses, each largest first.
Pointers 3 to 5.
Numbers. Type only plan_size and each variance's size (a miss is negative), as plain numbers in the unit set by money.
The page works out each variance's value, the gains and misses totals, the actual and the gap to plan with its share.
A typed "value", actual "size" or "gap_figure" with digits is checked and prints a FIT line when it differs; a minus
anywhere before the digits counts.
The scale starts above zero (a white break mark sits on both tall bars). Set "floor" to choose where; by default it sits
well below the lowest level so the smallest gap still reads.
Pointers. Give a variance "pointer": n to put dot n over its bar; pointer n is the nth line on the right. Light one
variance with "lit": true; it is the only accent on the page.
Start from the alt file for other counts: slide 2 has 1 gain and 1 miss, slide 3 has 3 and 3 with 5 pointers."""

# ---------------------------------------------------------------- grid, inches
NAME_PT, NET_PT, BODY_PT = 14, 22, 12
BX0 = L
BX1 = L + 0.63 * (R_ - L)
PX = BX1 + 0.50
PW = R_ - PX
PT, PB = 2.20, 4.85
TXT_Y = PB + 0.12
DOT = 0.34
GAIN = "7DB3D3"
CLOSE_RULE, CLOSE_Y, CLOSE_H = 6.20, 6.25, 0.32


def warn(msg):
    print("FIT slide: " + msg)


def fmt(v, dp=None):
    if dp is None:
        dp = 0 if abs(v - round(v)) < 1e-9 else 1
    return f"{v:,.{dp}f}"


def typed(label, text, value, tol=0.5):
    """A figure typed with digits must match the one worked out. A minus anywhere before the first digit counts."""
    t = str(text or "").replace("−", "-")
    m = re.search(r"\d[\d,]*(\.\d+)?", t)
    if not m:
        return
    v = float(m.group().replace(",", ""))
    if "-" in t[:m.start()]:
        v = -v
    if abs(v - value) > tol:
        warn(f"{label} is typed as {text} but the sizes give {fmt(round(value, 1))}")


def th(rows, w):
    return 0.05 + sum(lines_needed(t, pt, b, w) * pt * 1.2 / 72 + 0.03 for t, pt, b in rows)


def signed(c, v):
    m = c["money"].format(fmt(abs(v))).replace("Rs ", "Rs ").replace(" Cr", " Cr")
    return ("−" if v < 0 else "+") + m


def prepare(c):
    c = dict(c)
    money = lambda v: c["money"].format(fmt(v)).replace("Rs ", "Rs ").replace(" Cr", " Cr")
    vs = c["variances"]
    if len(vs) > 6:
        warn("this form takes 6 variances at most; join the smallest into one")
    gains = sorted([v for v in vs if v["size"] > 0], key=lambda v: -v["size"])
    misses = sorted([v for v in vs if v["size"] < 0], key=lambda v: v["size"])
    if not gains or not misses:
        warn("this form needs at least one gain and one miss; use waterfall_pointers for a one-way walk")
    for v in vs:
        typed(f"the variance '{v['name']}'", v.get("value"), v["size"])
    plan = c["plan_size"]
    run = plan
    num = lambda v: ("\u2212" if v < 0 else "+") + fmt(abs(v))
    bars = [("total", c["plan"], 0, plan, fmt(plan))]
    for v in gains + misses:
        lo, hi = sorted((run, run + v["size"]))
        bars.append(("gain" if v["size"] > 0 else "miss", v, lo, hi, num(v["size"])))
        run += v["size"]
    typed("the actual", c["actual"].get("size"), run)
    bars.append(("total", c["actual"], 0, run, fmt(run)))
    gap = run - plan
    typed("the gap to plan", c.get("gap_figure"), gap)
    c["gap_value"] = signed(c, gap)
    if "{}" not in c["gap"]:
        typed("the gap line", c["gap"], 100 * gap / plan, 0.05)
    c["gap_line"] = c["gap"].format(fmt(round(100 * gap / plan, 1)).replace("-", "\u2212"))
    c["gain_text"] = c["groups"]["gains"].format(signed(c, sum(v["size"] for v in gains)))
    c["miss_text"] = c["groups"]["misses"].format(signed(c, sum(v["size"] for v in misses)))
    c["n_gain"], c["n_miss"] = len(gains), len(misses)
    nums = sorted(v["pointer"] for v in vs if v.get("pointer"))
    if nums != list(range(1, len(c["pointers"]) + 1)):
        warn("number the pointers 1 to n on the variances, one bar for each pointer line")
    if sum(1 for v in vs if v.get("lit")) > 1:
        warn("light only one variance")
    return c, bars


def hatch(sh, lit=False):
    from pptx.enum.dml import MSO_PATTERN
    sh.fill.patterned()
    sh.fill.pattern = MSO_PATTERN.WIDE_UPWARD_DIAGONAL
    sh.fill.fore_color.rgb = rgb(RED if lit else MID)
    sh.fill.back_color.rgb = rgb(WHITE)
    sh.line.color.rgb = rgb(RED if lit else NAVY)
    sh.line.width = Pt(1.75 if lit else 1.25)
    return sh


def dot(s, x, y, n, name):
    return named(box(s, x, y, DOT, DOT, fill=NAVY, paras=[(str(n), 1, True)], pt=BODY_PT, color=WHITE, floor=BODY_PT,
                     kind=MSO_SHAPE.OVAL, inset=0.0), name)


def brk(s, x, w, y, name):
    """A white break across a bar: the scale does not start at zero."""
    pts = [(x - 0.04, y + 0.05), (x + w + 0.04, y - 0.05), (x + w + 0.04, y + 0.03), (x - 0.04, y + 0.13)]
    poly(s, pts, WHITE, name)


def draw(slide, c):
    s = slide
    c, bars = prepare(c)
    n = len(bars)
    slot = (BX1 - BX0) / n
    bw = min(0.78, slot * 0.62)
    lows = [b[2] for b in bars if b[0] != "total"] + [b[3] for b in bars]
    top = max(b[3] for b in bars)
    lo_lvl = min(lows)
    floor = c.get("floor")
    if floor is None:                                    # the smallest level sits a little over halfway down
        floor = max(0, lo_lvl - 1.1 * (top - lo_lvl))
    if floor >= lo_lvl:
        warn("the floor must sit below every level")
    k = (PB - PT) / (top - floor)

    def X(i):
        return BX0 + slot * i + (slot - bw) / 2

    def Y(v):
        return PB - (v - floor) * k

    write(s, BX0, PT - 1.06, BX1 - BX0, 0.30, [(c["unit"], 1, False)], "Unit line", pt=BODY_PT, color=MID, anchor=MIDDLE)
    rule(s, BX0, PB, BX1, PB, "Base line", color=MID, w=0.75)
    plan = bars[0][3]
    labels = []
    for i, (kind, it, lo, hi, val) in enumerate(bars):
        nm = f"Bar {i + 1}"
        lit = bool(it.get("lit"))
        y0 = PB if kind == "total" else Y(hi)
        h = (Y(lo) - Y(hi)) if kind != "total" else PB - Y(hi)
        fill = RED if lit else {"gain": GAIN, "miss": MID, "total": NAVY}[kind]
        bar = named(box(s, X(i), Y(hi), bw, max(h, 0.02), fill=fill), nm)
        if kind == "miss":
            hatch(bar, lit)
        if kind == "total" and floor > 0:
            brk(s, X(i), bw, PB - 0.42, nm + " scale break")
        if _width(val, BODY_PT, False) > slot - 0.04:
            warn(f"the value {val} is too wide for its bar")
        vy = Y(hi) - 0.30
        vw = _width(val, BODY_PT, False)
        labels.append((BX0 + slot * (i + 0.5) - vw / 2 - 0.04, BX0 + slot * (i + 0.5) + vw / 2 + 0.04, vy, vy + 0.28))
        write(s, BX0 + slot * i + 0.02, vy, slot - 0.04, 0.28, [(val, 1, False)], nm + " value", pt=BODY_PT,
              color=NAVY, anchor=MIDDLE, align=PP_ALIGN.CENTER)
        if it.get("pointer"):
            dy = vy - 0.04 - DOT                        # every dot over its own bar's value
            dot(s, X(i) + bw / 2 - DOT / 2, dy, it["pointer"], nm + " pointer dot")
            labels.append((X(i) + bw / 2 - DOT / 2 - 0.04, X(i) + bw / 2 + DOT / 2 + 0.04, dy, dy + DOT))
            if dy < PT - 0.72:
                warn("a pointer dot runs into the unit line")
        if 0 < i < n - 1:
            nxt = bars[i + 1]
            lvl = hi if kind == "gain" else lo
            rule(s, X(i) + bw, Y(lvl), X(i + 1), Y(lvl), nm + " run", color=MID, w=0.75, dots=True)
        elif i == 0:
            rule(s, X(i) + bw, Y(hi), X(i + 1), Y(hi), nm + " run", color=MID, w=0.75, dots=True)
        tw = slot - 0.06
        if lines_needed(it["name"], BODY_PT, False, tw) > 2:
            warn(f"the name '{it['name']}' needs more than two lines")
        write(s, BX0 + slot * i + 0.03, TXT_Y, tw, th([(it["name"], BODY_PT, False)], tw), [(it["name"], 1, False)],
              nm + " name", pt=BODY_PT, color=NAVY if kind == "total" else INK, align=PP_ALIGN.CENTER)
    # the plan line across the bridge, and the gap at the actual
    xa = X(n - 1)
    cuts = sorted(b for b in labels if b[2] - 0.02 <= Y(plan) <= b[3] + 0.02)
    xs, x = [], X(0) + bw
    for a0, a1, _, _ in cuts:                         # the plan line breaks where a value sits on it
        if a0 > x + 0.05:
            xs.append((x, a0))
        x = max(x, a1)
    if BX1 + 0.04 > x + 0.05:
        xs.append((x, BX1 + 0.04))
    for j, (a0, a1) in enumerate(xs):
        rule(s, a0, Y(plan), a1, Y(plan), "Plan line" + (f" part {j + 1}" if len(xs) > 1 else ""), color=NAVY, w=1.25, dots=True)
    act = bars[-1][3]
    if abs(act - plan) * k > 0.25:
        gx = BX1 + 0.04
        rule(s, gx, Y(plan), gx, Y(act), "Gap bracket", color=NAVY, w=1.25)
        for yy, nm in ((Y(plan), "top"), (Y(act), "foot")):
            rule(s, gx - 0.06, yy, gx, yy, f"Gap bracket {nm}", color=NAVY, w=1.25)
    # group brackets under the names
    gy2 = TXT_Y + 0.52
    for nm, a, b, txt in (("Gains", 1, c["n_gain"], c["gain_text"]), ("Misses", c["n_gain"] + 1, c["n_gain"] + c["n_miss"],
                                                                         c["miss_text"])):
        x0, x1 = X(a) - 0.04, X(b) + bw + 0.04
        rule(s, x0, gy2, x1, gy2, f"{nm} bracket", color=NAVY, w=1.0)
        for xx in (x0, x1):
            rule(s, xx, gy2 - 0.07, xx, gy2, f"{nm} bracket end", color=NAVY, w=1.0)
        tw = max(x1 - x0, _width(txt, BODY_PT, True) + 0.1)
        write(s, (x0 + x1) / 2 - tw / 2, gy2 + 0.04, tw, 0.28, [(txt, 1, False)], f"{nm} total", pt=BODY_PT, color=NAVY,
              anchor=MIDDLE, align=PP_ALIGN.CENTER)
    pointers(s, c)
    close(s, c)
    tidy_footer(s)


def pointers(s, c):
    rule(s, PX - 0.24, PT - 1.06, PX - 0.24, CLOSE_RULE - 0.20, "Pointer column rule", color=PALE, w=1.0)
    y = PT - 1.10
    rows = [(c["gap_value"], NET_PT, True), (c["gap_line"], BODY_PT, False)]
    hh = th(rows, PW)
    write(s, PX, y, PW, hh, [(c["gap_value"], NET_PT / BODY_PT, True, NAVY), (c["gap_line"], 1, False, INK)], "Gap to plan",
          pt=BODY_PT, color=INK)
    y += hh + 0.10
    rule(s, PX, y, PX + 1.0, y, "Pointer rule", color=NAVY, w=1.25)
    y += 0.16
    ps = c["pointers"]
    tw = PW - DOT - 0.14
    hs = [th([(plain(p), BODY_PT, False)], tw) for p in ps]
    room = CLOSE_RULE - 0.20 - y
    gap = min(max((room - sum(hs)) / max(len(ps) - 1, 1), 0.08), 0.35)
    if sum(hs) + gap * (len(ps) - 1) > room + 0.02:
        warn("the pointers run past the foot of the column; shorten them")
    for j, (p, h) in enumerate(zip(ps, hs)):
        dot(s, PX, y + 0.01, j + 1, f"Pointer {j + 1} dot")
        tb = write(s, PX + DOT + 0.14, y, tw, h, [(plain(p), 1, False)], f"Pointer {j + 1}", pt=BODY_PT, color=INK)
        bold_leads(tb, [p])
        y += h + gap


def close(s, c):
    rule(s, L, CLOSE_RULE, R_, CLOSE_RULE, "Closing rule", color=PALE, w=0.75)
    tb = write(s, L, CLOSE_Y, R_ - L, CLOSE_H, [(plain(c["close"]), 1, False)], "Closing line", pt=NAME_PT, color=NAVY,
               anchor=MIDDLE)
    bold_leads(tb, [c["close"]])


if __name__ == "__main__":
    make("variance_waterfall", draw, CONTENT, "variance_waterfall.pptx", NOTES)
    make("variance_waterfall", draw, [ALT, ALT2], "variance_waterfall_alt.pptx", NOTES)
    make("variance_waterfall", draw, STRESS, "variance_waterfall_stress.pptx", NOTES)
