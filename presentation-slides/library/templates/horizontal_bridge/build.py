"""Blank design template: a horizontal bridge with a reason on every row. The walk runs down the page: the start bar at
the top, one row per change, an optional subtotal, and the end bar at the foot. Every bar grows left to right from one
base line; a change floats from where the row above left off, gains in a light tint, losses hatched with a navy edge,
and a dotted drop carries the level from each row to the next. The name sits left of each bar and its value just past
its end, with one line on why it moved running straight on from the value, so each reason sits on its own bar's row
and starts where that bar stops. No heads, no rules between rows: the bars and their reasons carry the page. When the
changes are small against the start, the scale starts above zero and a white break sits on the totals. One row, the one the story turns on, is lit. The end row's line gives the net change,
worked out.
Every number on the page is worked out from the sizes: each value, the subtotal, the end and the net change.
All words live in CONTENT; draw() holds layout only. Takes 3 to 8 changes and one optional subtotal.
Uses qkit.py from the skill's tool/kits folder. All editable PowerPoint, no pictures."""
import re

from qkit import (INK, L, MID, MIDDLE, NAVY, PALE, PP_ALIGN, R_, RED, WHITE, bold_leads, box, make, named, plain, rule,
                  tidy_footer, write)
from kit import Pt, _width, lines_needed, rgb  # noqa: E402  qkit puts the tool folder on the path

# ---------------------------------------------------------------- words
CONTENT = {
    "title": "Action title states the finding in one full sentence",
    "source": "Source: add source",
    "money": "Rs {} Cr",                          # how a value prints; every number comes from a size
    "unit": "Rs Cr, last full year",
    "start": {"name": "Start value", "line": "Short line on where the year began"},
    "start_size": 500,
    "rows": [                                     # size in the money unit, a loss negative; line is the reason
        {"name": "First driver", "size": 140, "line": "Short line on why this driver added the most"},
        {"name": "Second driver", "size": 60, "line": "Short line on the reason for this gain"},
        {"name": "Third driver", "size": -90, "line": "Short line on the loss the story turns on", "lit": True},
        {"subtotal": True, "name": "Subtotal", "line": "Short line on what the first changes add up to"},
        {"name": "Fourth driver", "size": 70, "line": "Short line on the reason for this gain"},
        {"name": "Fifth driver", "size": -40, "line": "Short line on why this cost rose"},
        {"name": "Sixth driver", "size": 30, "line": "Short line on the last and smallest gain"},
    ],
    "end": {"name": "End value"},
    "net": "Net change | {}, {}% on the start",
    "close": "What it means | one sentence on how the number moved, with XX% and Rs XX Cr as the key numbers.",
}

ALT = dict(
    CONTENT,
    title="Action title states the finding in one full sentence, and this one runs on to a second line to test the fit",
    rows=[{"name": "First driver", "size": 160, "line": "Short line on why this driver added the most", "lit": True},
          {"name": "Second driver", "size": -50, "line": "Short line on the reason for this loss"},
          {"name": "Third driver", "size": 40, "line": "Short line on the reason for this gain"}],
)
ALT2 = dict(                                      # a large start with small changes: the scale breaks
    CONTENT,
    start_size=2140,
    rows=[r for r in CONTENT["rows"] if not r.get("subtotal")] + [
        {"name": "Seventh driver", "size": -20, "line": "Short line on the one off cost at the end"},
        {"name": "Eighth driver", "size": 15, "line": "Short line on a small gain from a new customer"}],
)
STRESS = dict(
    CONTENT,
    title="Action title states the finding in one full sentence and runs to the very end of the second title line here",
    source="Source: add source, with the file, the sheet, the period and the basis of each number set out in one long line across the foot",
    unit="Rs Cr, last full year, as reported in the accounts",
    start={"name": "Start value, long", "line": "A longer line on where the year began and why"},
    start_size=5000,
    rows=[dict(r, name=r["name"] + " XX", line=r["line"].replace("Short line", "A longer line"),
               **({"size": r["size"] * 10 + (5 if r["size"] > 0 else -5)} if "size" in r else {}))
          for r in ALT2["rows"][:7]] + [{"subtotal": True, "name": "Subtotal, long", "line": "A longer line on what it adds up to"}],
    end={"name": "End value, long"},
    close="What it means | one longer sentence on how the number moved, with XX.X% and Rs X,XXX Cr as the key numbers.",
)

NOTES = """How to fill this page.
Character limits, spaces included. Title 110. Unit line 50. Row name 24 on one line. Row line 50 on one line; it runs
on from the row's value. Net line 50 with {} for the value and {} for the share. Closing line 120.
Counts. Changes 3 to 8, top down in the order they happened, plus one optional subtotal ({"subtotal": true, "name": ...,
"line": ...}) placed where it falls; 10 rows at most with the start and the end.
Numbers. Type only start_size and each change's size (a loss is negative), as plain numbers in the unit set by money.
The page works out every value, the subtotal, the end and the net change, which it writes as the end row's line. A
typed "value" or end "size" with digits is checked and prints a FIT line when it differs; a minus anywhere before the
digits counts.
Light one change with "lit": true; it is the only accent on the page, and a lit loss keeps its hatch, in the accent.
The scale starts above zero when the changes are small against the start; set "floor" to choose where, or 0.
Start from the alt file for other counts: slide 2 has 3 changes, slide 3 has 8 changes and no subtotal."""

# ---------------------------------------------------------------- grid, inches
NAME_PT, BODY_PT = 14, 12
NW = 2.30                                # names, right aligned
BZ0 = L + NW + 0.20                      # the base line every bar starts from
BZ1 = BZ0 + 4.50                         # the longest bar ends here
UNIT_Y = 1.24
Y0, Y1 = 1.70, 5.98
GAIN = "7DB3D3"
CLOSE_RULE, CLOSE_Y, CLOSE_H = 6.22, 6.27, 0.32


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


def prepare(c):
    c = dict(c)
    money = lambda v: c["money"].format(fmt(abs(v))).replace("Rs ", "Rs ").replace(" Cr", " Cr")
    sign = lambda v: "−" if v < 0 else "+"
    run = c["start_size"]
    typed("the start", c["start"].get("value"), run)
    out = [("total", c["start"], 0, run, money(run))]
    for r in c["rows"]:
        if r.get("subtotal"):
            typed(f"the subtotal '{r['name']}'", r.get("value"), run)
            out.append(("total", r, 0, run, money(run)))
            continue
        typed(f"the row '{r['name']}'", r.get("value"), r["size"])
        lo, hi = sorted((run, run + r["size"]))
        out.append(("step", r, lo, hi, sign(r["size"]) + money(r["size"])))
        run += r["size"]
    typed("the end", c["end"].get("size"), run)
    net = run - c["start_size"]
    if "{}" not in c["net"]:
        typed("the net change line", c["net"].split("|")[-1], net)
    end = dict(c["end"], line=c["net"].format(sign(net) + money(net),
                                              fmt(round(100 * net / c["start_size"], 1)).replace("-", "−")))
    out.append(("total", end, 0, run, money(run)))
    if min(b[2] for b in out) < 0:
        warn("the bridge runs below zero; this form needs every level right of the base line")
    if len(out) > 10:
        warn("this form takes 10 rows at most with the start and the end")
    if sum(1 for r in c["rows"] if r.get("lit")) > 1:
        warn("light only one row")
    return c, out


def hatch(sh, lit=False):
    from pptx.enum.dml import MSO_PATTERN
    sh.fill.patterned()
    sh.fill.pattern = MSO_PATTERN.WIDE_UPWARD_DIAGONAL
    sh.fill.fore_color.rgb = rgb(RED if lit else MID)
    sh.fill.back_color.rgb = rgb(WHITE)
    sh.line.color.rgb = rgb(RED if lit else NAVY)
    sh.line.width = Pt(1.75 if lit else 1.25)
    return sh


def brk(s, x, y, h, name):
    """A white break across a bar: the scale does not start at zero."""
    from qkit import poly
    poly(s, [(x - 0.05, y + h + 0.04), (x + 0.05, y - 0.04), (x + 0.13, y - 0.04), (x + 0.03, y + h + 0.04)], WHITE, name)


def draw(slide, c):
    s = slide
    c, rows = prepare(c)
    n = len(rows)
    rh = (Y1 - Y0) / n
    bt = min(0.36, rh * 0.62)
    top = max(r[3] for r in rows)
    low = min([r[2] for r in rows if r[0] == "step"] + [r[3] for r in rows])
    floor = c.get("floor")
    if floor is None:                                     # small changes against the start: start above zero
        floor = max(0, low - 1.1 * (top - low))
        if floor < 0.2 * top:
            floor = 0
    if floor >= low:
        warn("the floor must sit below every level")
    k = (BZ1 - BZ0) / (top - floor)
    X = lambda v: BZ0 + (max(v, floor) - floor) * k
    # column heads
    write(s, BZ0, UNIT_Y, BZ1 - BZ0, 0.30, [(c["unit"], 1, False)], "Unit line", pt=BODY_PT, color=MID, anchor=MIDDLE)
    rule(s, BZ0, Y0 - 0.04, BZ0, Y1, "Base line", color=MID, w=0.75)
    RX = max(X(hi) + 0.08 + _width(val, BODY_PT, kind == "total") + 0.08 + 0.14
             for kind, it, lo, hi, val in rows)          # every reason starts at one x
    for i, (kind, it, lo, hi, val) in enumerate(rows):
        nm = f"Row {i + 1}"
        cy = Y0 + rh * (i + 0.5)
        lit = bool(it.get("lit"))
        fill = RED if lit else (GAIN if kind == "step" else NAVY)
        bar = named(box(s, X(lo), cy - bt / 2, max(X(hi) - X(lo), 0.02), bt, fill=fill), nm + " bar")
        if kind == "step" and it["size"] < 0:
            hatch(bar, lit)
        if kind == "total" and floor > 0:
            brk(s, BZ0 + 0.40, cy - bt / 2, bt, nm + " scale break")
        if i < n - 1:                                     # the level carried down to the next row
            lvl = hi if not (kind == "step" and it["size"] < 0) else lo
            rule(s, X(lvl), cy + bt / 2, X(lvl), cy + rh - bt / 2, nm + " drop", color=MID, w=0.75, dots=True)
        vw = _width(val, BODY_PT, kind == "total") + 0.08
        write(s, X(hi) + 0.08, cy - 0.14, vw, 0.28, [(val, 1, kind == "total")], nm + " value", pt=BODY_PT, color=NAVY,
              anchor=MIDDLE)
        rx = RX
        rw = R_ - rx
        if lines_needed(it["name"], NAME_PT if kind == "total" else BODY_PT, False, NW) > 1:
            warn(f"the name '{it['name']}' must sit on one line")
        write(s, L, cy - 0.16, NW, 0.32, [(it["name"], 1, False)], nm + " name", pt=NAME_PT if kind == "total" else BODY_PT,
              color=NAVY if kind == "total" else INK, anchor=MIDDLE, align=PP_ALIGN.RIGHT)
        line = it.get("line", "")
        if line:
            if lines_needed(plain(line), BODY_PT, False, rw) > 1:
                warn(f"the line beside '{it['name']}' must sit on one line")
            tb = write(s, rx, cy - 0.14, rw, 0.28, [(plain(line), 1, False)], nm + " reason", pt=BODY_PT,
                       color=NAVY if kind == "total" else MID, anchor=MIDDLE)
            bold_leads(tb, [line])
    close(s, c)
    tidy_footer(s)


def close(s, c):
    rule(s, L, CLOSE_RULE, R_, CLOSE_RULE, "Closing rule", color=PALE, w=0.75)
    tb = write(s, L, CLOSE_Y, R_ - L, CLOSE_H, [(plain(c["close"]), 1, False)], "Closing line", pt=NAME_PT, color=NAVY,
               anchor=MIDDLE)
    bold_leads(tb, [c["close"]])


if __name__ == "__main__":
    make("horizontal_bridge", draw, CONTENT, "horizontal_bridge.pptx", NOTES)
    make("horizontal_bridge", draw, [ALT, ALT2], "horizontal_bridge_alt.pptx", NOTES)
    make("horizontal_bridge", draw, STRESS, "horizontal_bridge_stress.pptx", NOTES)
