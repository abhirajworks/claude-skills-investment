"""Blank design template: a waterfall with numbered pointers. A column bridge walks a number from its start to its end
across about 62% of the width: the start and end stand on the base line in navy, each change floats from the level the
one before it left, and an optional subtotal stands back on the base line partway. Gains are mid blue, losses are
hatched with a navy edge, and the one step the story turns on is lit. Every value sits on top of its bar. A small
numbered dot over a bar ties it to the pointer with the same number on the right: three to five plain pointers, each a
bold lead and one or two lines, under the net change worked out from the bars.
Every number on the page is worked out from the sizes: each step's value, the subtotal, the end and the net change.
All words live in CONTENT; draw() holds layout only. Takes 3 to 7 steps, one optional subtotal, and 3 to 5 pointers.
Uses qkit.py from the skill's tool/kits folder. All editable PowerPoint, no pictures."""
import re

from qkit import (INK, L, MID, MIDDLE, NAVY, PALE, PP_ALIGN, R_, RED, WHITE, box, make, named, plain, rule, tidy_footer,
                  write)
from kit import MSO_SHAPE, Pt, _width, lines_needed, rgb  # noqa: E402  qkit puts the tool folder on the path

# ---------------------------------------------------------------- words
CONTENT = {
    "title": "Action title states the finding in one full sentence",
    "source": "Source: add source",
    "money": "Rs {} Cr",                          # how a value prints; every number comes from a size
    "unit": "Rs Cr, last full year",
    "start": {"name": "Start value", "size": 400},
    "steps": [                                    # size in the money unit; a loss is negative
        {"name": "First driver", "size": 120, "pointer": 1},
        {"name": "Second driver", "size": 60},
        {"name": "Third driver", "size": -50, "pointer": 2},
        {"subtotal": True, "name": "Subtotal"},
        {"name": "Fourth driver", "size": 90, "lit": True, "pointer": 3},
        {"name": "Fifth driver", "size": -30},
        {"name": "Sixth driver", "size": 40, "pointer": 4},
    ],
    "end": {"name": "End value"},
    "net": {"line": "net change from start to end, {}% on the start"},
    "pointers": [                                 # number them as in the steps; Lead | the rest
        "Lead words | short line on why the first driver moved the number, and what holds it there next year",
        "Lead words | short line on the loss, who caused it, and whether it will come back next year",
        "Lead words | short line on the step the story turns on, and what made it the largest of all",
        "Lead words | short line on the last driver, and what it needs from the team to keep growing",
    ],
    "close": "What it means | one sentence on how the number moved, with XX% and Rs XX Cr as the key numbers.",
}

ALT = dict(
    CONTENT,
    title="Action title states the finding in one full sentence, and this one runs on to a second line to test the fit",
    steps=[{"name": "First driver", "size": 150, "pointer": 1, "lit": True},
           {"name": "Second driver", "size": -70, "pointer": 2},
           {"name": "Third driver", "size": 40, "pointer": 3}],
    pointers=CONTENT["pointers"][:3],
)
ALT2 = dict(                                      # a large start with small steps: the scale breaks
    CONTENT,
    start={"name": "Start value", "size": 2140},
    steps=[{"name": "First driver", "size": 84, "pointer": 1},
           {"name": "Second driver", "size": 22},
           {"name": "Third driver", "size": -45, "pointer": 2},
           {"name": "Fourth driver", "size": 61, "lit": True, "pointer": 3},
           {"name": "Fifth driver", "size": -30, "pointer": 4},
           {"name": "Sixth driver", "size": 18},
           {"name": "Seventh", "size": -35, "pointer": 5}],
    pointers=CONTENT["pointers"] + ["Lead words | short line on the small loss at the end and why it is one off"],
)
STRESS = dict(
    CONTENT,
    title="Action title states the finding in one full sentence and runs to the very end of the second title line here",
    source="Source: add source, with the file, the sheet, the period and the basis of each number set out in one long line across the foot",
    unit="Rs Cr, last full year, as reported in the accounts",
    start={"name": "Start value, long", "size": 4000},
    steps=[dict(st, name=st["name"] + " XX", size=st["size"] * 10 + (5 if st["size"] > 0 else -5)) if "size" in st else st
           for st in ALT2["steps"]],
    end={"name": "End value, long"},
    net={"line": "net change from start to end, {}% on the start, a longer line"},
    pointers=[p.replace("short line", "a longer line") for p in ALT2["pointers"]],
    close="What it means | one longer sentence on how the number moved, with XX.X% and Rs X,XXX Cr as the key numbers.",
)

NOTES = """How to fill this page.
Character limits, spaces included. Title 110. Unit line 50, which carries the unit, so bars show plain numbers. Bar name
22 over two lines at up to 5 steps, 16 at 6 or 7. Net line 60 with {} for the
share. Each pointer 110 over three lines, lead words first then " | ". Closing line 120.
Counts. Steps 3 to 7 between start and end, plus one optional subtotal ({"subtotal": true, "name": ...}) placed where
it falls. Pointers 3 to 5.
Numbers. Type only the start size and each step's size (a loss is negative), as plain numbers in the unit set by money.
The page works out each step's value, the subtotal, the end and the net change. A typed "value" or end "size" with
digits is checked and prints a FIT line when it differs; a minus anywhere before the digits counts.
The scale starts above zero when the steps are small against the start (a white break sits on the totals); set
"floor" to choose where, or 0 to keep a zero base.
Pointers. Give a step "pointer": n to put the dot n over its bar; pointer n is the nth line on the right. Every pointer
needs one bar. Light one step with "lit": true; it is the only accent on the page.
Start from the alt file for other counts: slide 2 has 3 steps and 3 pointers, slide 3 has 7 steps and 5 pointers."""

# ---------------------------------------------------------------- grid, inches
NAME_PT, NET_PT, BODY_PT = 14, 22, 12
BX0 = L
BX1 = L + 0.63 * (R_ - L)                # the bridge
PX = BX1 + 0.50                          # the pointers
PW = R_ - PX
PT, PB = 2.15, 5.05                      # tallest bar top, base line
TXT_Y = PB + 0.12
DOT = 0.34
GAIN = "7DB3D3"                          # gains in a light tint, so the one lit step stands out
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


def prepare(c):
    """Every bar as (kind, item, low, high, value text), worked out from the sizes."""
    c = dict(c)
    money = lambda v: c["money"].format(fmt(abs(v))).replace("Rs ", "Rs ").replace(" Cr", " Cr")
    run = c["start"]["size"]
    typed("the start", c["start"].get("value"), run)
    num = lambda v: fmt(abs(v))
    bars = [("total", c["start"], 0, run, num(run))]
    for i, st in enumerate(c["steps"]):
        if st.get("subtotal"):
            typed(f"the subtotal '{st['name']}'", st.get("value"), run)
            bars.append(("total", st, 0, run, num(run)))
            continue
        typed(f"step '{st['name']}'", st.get("value"), st["size"])
        lo, hi = sorted((run, run + st["size"]))
        bars.append(("step", st, lo, hi, ("−" if st["size"] < 0 else "+") + num(st["size"])))
        run += st["size"]
    typed("the end", c["end"].get("size"), run)
    bars.append(("total", c["end"], 0, run, num(run)))
    if min(b[2] for b in bars) < 0:
        warn("the bridge runs below zero; this form needs every level above the base line")
    net = run - c["start"]["size"]
    c["net_value"] = ("−" if net < 0 else "+") + money(net)
    if "{}" not in c["net"]["line"]:
        typed("the net change line", c["net"]["line"], 100 * net / c["start"]["size"], 0.05)
    c["net_line"] = c["net"]["line"].format(fmt(round(100 * net / c["start"]["size"], 1)))
    nums = sorted(st["pointer"] for st in c["steps"] if st.get("pointer"))
    if nums != list(range(1, len(c["pointers"]) + 1)):
        warn("number the pointers 1 to n on the steps, one bar for each pointer line")
    if sum(1 for st in c["steps"] if st.get("lit")) > 1:
        warn("light only one step")
    return c, bars


def hatch(sh, lit=False):
    """A loss: hatched with a navy edge, so it reads as money going out and is never the faintest mark. A lit loss keeps
    its hatch, drawn in the accent, so it still reads as a loss."""
    from pptx.enum.dml import MSO_PATTERN
    sh.fill.patterned()
    sh.fill.pattern = MSO_PATTERN.WIDE_UPWARD_DIAGONAL
    sh.fill.fore_color.rgb = rgb(RED if lit else MID)
    sh.fill.back_color.rgb = rgb(WHITE)
    sh.line.color.rgb = rgb(RED if lit else NAVY)
    sh.line.width = Pt(1.75 if lit else 1.25)
    return sh


def dot(s, x, y, n, name, lit=False):
    return named(box(s, x, y, DOT, DOT, fill=NAVY, paras=[(str(n), 1, True)], pt=BODY_PT, color=WHITE,
                     floor=BODY_PT, kind=MSO_SHAPE.OVAL, inset=0.0), name)


def draw(slide, c):
    s = slide
    c, bars = prepare(c)
    n = len(bars)
    slot = (BX1 - BX0) / n
    bw = min(0.78, slot * 0.62)
    top = max(b[3] for b in bars)
    low = min([b[2] for b in bars if b[0] == "step"] + [b[3] for b in bars])
    floor = c.get("floor")
    if floor is None:                                # steps small against the start: start the scale above zero
        floor = max(0, low - 1.1 * (top - low))
        if floor < 0.2 * top:
            floor = 0
    if floor >= low:
        warn("the floor must sit below every level")
    k = (PB - PT) / (top - floor)

    def X(i):
        return BX0 + slot * i + (slot - bw) / 2

    def Y(v):
        return PB - (max(v, floor) - floor) * k

    write(s, BX0, PT - 1.02, BX1 - BX0, 0.30, [(c["unit"], 1, False)], "Unit line", pt=BODY_PT, color=MID, anchor=MIDDLE)
    rule(s, BX0, PB, BX1, PB, "Base line", color=MID, w=0.75)
    levels = {}
    for i, (kind, it, lo, hi, val) in enumerate(bars):
        nm = f"Bar {i + 1}"
        lit = bool(it.get("lit"))
        fill = RED if lit else (GAIN if kind == "step" else NAVY)
        bar = named(box(s, X(i), Y(hi), bw, max(Y(lo) - Y(hi), 0.02), fill=fill), nm)
        if kind == "total" and floor > 0:
            brk(s, X(i), bw, PB - 0.42, nm + " scale break")
        if kind == "step" and it["size"] < 0:
            hatch(bar, lit)
        if _width(val, BODY_PT, kind == "total") > slot - 0.04:
            warn(f"the value {val} is too wide for its bar")
        write(s, BX0 + slot * i + 0.02, Y(hi) - 0.30, slot - 0.04, 0.28, [(val, 1, kind == "total")], nm + " value", pt=BODY_PT,
              color=NAVY, anchor=MIDDLE, align=PP_ALIGN.CENTER)
        if it.get("pointer"):
            dot(s, X(i) + bw / 2 - DOT / 2, Y(hi) - 0.34 - DOT, it["pointer"], nm + " pointer dot", lit)
            levels[it["pointer"]] = Y(hi) - 0.34 - DOT / 2
            if Y(hi) - 0.34 - DOT < PT - 0.70:
                warn("a pointer dot runs into the unit line")
        if i < n - 1:                                   # the dotted run carries the level to the next bar
            lvl = hi if not (kind == "step" and it["size"] < 0) else lo
            rule(s, X(i) + bw, Y(lvl), X(i + 1), Y(lvl), nm + " run", color=MID, w=0.75, dots=True)
        tw = slot - 0.06
        if lines_needed(it["name"], BODY_PT, kind == "total", tw) > 2:
            warn(f"the name '{it['name']}' needs more than two lines")
        write(s, BX0 + slot * i + 0.03, TXT_Y, tw, th([(it["name"], BODY_PT, kind == "total")], tw),
              [(it["name"], 1, False)], nm + " name", pt=BODY_PT, color=NAVY if kind == "total" else INK,
              align=PP_ALIGN.CENTER)
    pointers(s, c, levels)
    close(s, c)
    tidy_footer(s)


def brk(s, x, w, y, name):
    """A white break across a bar: the scale does not start at zero."""
    from qkit import poly
    pts = [(x - 0.04, y + 0.05), (x + w + 0.04, y - 0.05), (x + w + 0.04, y + 0.03), (x - 0.04, y + 0.13)]
    poly(s, pts, WHITE, name)


def pointers(s, c, levels):
    """The net change on top, then each numbered pointer level with its dot on the chart where the room allows."""
    rule(s, PX - 0.24, PT - 1.02, PX - 0.24, PB + 0.90, "Pointer column rule", color=PALE, w=1.0)
    y = PT - 1.06
    rows = [(c["net_value"], NET_PT, True), (c["net_line"], BODY_PT, False)]
    hh = th(rows, PW)
    write(s, PX, y, PW, hh, [(c["net_value"], NET_PT / BODY_PT, True, NAVY), (c["net_line"], 1, False, INK)], "Net change",
          pt=BODY_PT, color=INK)
    y += hh + 0.10
    rule(s, PX, y, PX + 1.0, y, "Pointer rule", color=NAVY, w=1.25)
    y += 0.16
    ps = c["pointers"]
    tw = PW - DOT - 0.14
    hs = [th([(plain(p), BODY_PT, False)], tw) for p in ps]
    foot = PB + 0.90
    ys = []
    for j, h in enumerate(hs):                       # level with its dot, never above the one before
        want = levels.get(j + 1, y) - DOT / 2 - 0.01
        y = max(want, y)
        ys.append(y)
        y += h + 0.14
    over = y - 0.14 - foot
    if over > 0:                                     # too low: push back up from the foot
        nxt = foot
        for j in range(len(ys) - 1, -1, -1):
            ys[j] = min(ys[j], nxt - hs[j])
            nxt = ys[j] - 0.14
    if ys and ys[0] < PT - 1.06 + hh + 0.24:
        warn("the pointers run past the foot of the column; shorten them")
    lit_n = next((st.get("pointer") for st in c["steps"] if st.get("lit")), None)
    from qkit import bold_leads
    for j, (p, h, yy) in enumerate(zip(ps, hs, ys)):
        dot(s, PX, yy + 0.01, j + 1, f"Pointer {j + 1} dot", lit_n == j + 1)
        tb = write(s, PX + DOT + 0.14, yy, tw, h, [(plain(p), 1, False)], f"Pointer {j + 1}", pt=BODY_PT, color=INK)
        bold_leads(tb, [p])


def close(s, c):
    rule(s, L, CLOSE_RULE, R_, CLOSE_RULE, "Closing rule", color=PALE, w=0.75)
    from qkit import bold_leads
    tb = write(s, L, CLOSE_Y, R_ - L, CLOSE_H, [(plain(c["close"]), 1, False)], "Closing line", pt=NAME_PT, color=NAVY,
               anchor=MIDDLE)
    bold_leads(tb, [c["close"]])


if __name__ == "__main__":
    make("waterfall_pointers", draw, CONTENT, "waterfall_pointers.pptx", NOTES)
    make("waterfall_pointers", draw, [ALT, ALT2], "waterfall_pointers_alt.pptx", NOTES)
    make("waterfall_pointers", draw, STRESS, "waterfall_pointers_stress.pptx", NOTES)
