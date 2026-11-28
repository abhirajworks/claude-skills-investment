"""Template: stacked areas with named cells. Form studied from a professional deck.
Blank template, drawn in native shapes so every cell is an editable block. Column width is its share of the total, cell height its
share of the column. Colour marks the group named in the bar above. Each cell has its name, share and value. Thin columns are named
beside the plot, with a leader that crosses no text. Brackets below group the columns a second way.
Edit CONTENT only: a column's width and each cell's height are numbers, and draw() scales them."""
from rr_kit import (BLUE, BODY, GUT, HEADING, HERO, INK, L, LEFT, MID, MID_A, MSO_SHAPE, NAVY, PALE, R_, RIGHT, CENTER, TOP_A, WHITE,
                    _width, group, lead_bold, make, named, rr, rule, shape, tx)


def cells(*hs):
    return [{"name": "Cell name", "share": "XX%", "value": "Rs XX Cr", "h": h} for h in hs]


CONTENT = {
    "tracker": "TEMPLATE TEST",
    "title": "Action title states the finding in one full sentence",
    "source": "Source: add source",
    "axis": "%",
    "tops": [{"text": "Heading two (XX%)", "from": 0, "to": 1, "fill": NAVY}, {"text": "Heading two (XX%)", "from": 2, "to": 2, "fill": PALE}, {"text": "Heading two (XX%)", "from": 3, "to": 4, "fill": MID}],
    "bottoms": [{"text": "Heading two", "line": "Short line here", "from": 0, "to": 0}, {"text": "Heading two", "line": "Short line here", "from": 1, "to": 3}, {"text": "Heading two", "line": "Short line here", "from": 4, "to": 4}],
    "columns": [
        {"w": 12, "fill": NAVY, "cells": cells(30, 25, 45)},
        {"w": 30, "fill": NAVY, "cells": cells(28, 18, 14, 12, 12, 16)},
        {"w": 40, "fill": PALE, "cells": cells(38, 24, 15, 9, 8, 6)},
        {"w": 5, "fill": MID, "callout": "Cell name", "cells": cells(100)},
        {"w": 3, "fill": MID, "callout": "Cell name", "cells": cells(100)},
    ],
    "total": {"hero": "Rs XX Cr", "label": "Total (100%)", "line": "Short supporting line here"},
    "note": "Short supporting line for reading the areas goes here",
}
ALT_A = dict(CONTENT,
             tops=[{"text": "Heading two (XX%)", "from": 0, "to": 0, "fill": NAVY}, {"text": "Heading two (XX%)", "from": 1, "to": 1, "fill": PALE}, {"text": "Heading two (XX%)", "from": 2, "to": 2, "fill": MID}],
             bottoms=[{"text": "Heading two", "line": "Short line here", "from": 0, "to": 1}, {"text": "Heading two", "line": "Short line here", "from": 2, "to": 2}],
             columns=[{"w": 45, "fill": NAVY, "cells": cells(40, 35, 25)}, {"w": 35, "fill": PALE, "cells": cells(50, 30, 20)}, {"w": 20, "fill": MID, "cells": cells(60, 40)}])
ALT_B = dict(CONTENT,
             tops=[{"text": "Heading two (XX%)", "from": 0, "to": 1, "fill": NAVY}, {"text": "Heading two (XX%)", "from": 2, "to": 3, "fill": PALE}],
             bottoms=[{"text": "Heading two", "line": "Short line here", "from": 0, "to": 3}],
             columns=[{"w": 28, "fill": NAVY, "cells": cells(30, 30, 20, 20)}, {"w": 22, "fill": NAVY, "cells": cells(40, 35, 25)}, {"w": 30, "fill": PALE, "cells": cells(35, 25, 20, 20)}, {"w": 20, "fill": PALE, "cells": cells(55, 45)}])


def long_cells(*hs):
    return [{"name": "Longer cell name", "share": "12.5%", "value": "Rs 1,250 Cr", "h": h} for h in hs]


STRESS = dict(CONTENT,
              title="Action title states the finding in one full sentence and runs on to a second line, as a long title will on a real page",
              source="Source: add source, with a longer line that names the data room file, the model tab and the date of the management call",
              tops=[dict(t, text="Longer heading two (12.5%)") for t in CONTENT["tops"]],
              bottoms=[dict(b, text="Longer heading two", line="Longer short line") for b in CONTENT["bottoms"]],
              columns=[{"w": 14, "fill": NAVY, "cells": long_cells(40, 60)}, {"w": 30, "fill": NAVY, "cells": long_cells(28, 18, 14, 12, 12, 16)}, {"w": 38, "fill": PALE, "cells": long_cells(38, 24, 15, 9, 8, 6)},
                       {"w": 5, "fill": MID, "callout": "Longer cell name", "cells": long_cells(100)}, {"w": 3, "fill": MID, "callout": "Longer cell name", "cells": long_cells(100)}],
              total={"hero": "Rs 1,250 to 1,500 Cr", "label": "Total (100%)", "line": "Longer supporting line in full"},
              note="Longer supporting line for reading the areas")

NOTES = """How to fill this page.
Limits: title 90 characters. Group bar 30. Bracket name 22. Bracket line 22. Cell name 20. Cell share 6. Cell value: up to 12 characters; a range such as Rs 1,250 to 1,500 Cr fits only on a column over 30 percent wide. Cells under 9 percent of a column need one line. Total number: up to 8 characters prints at 32 pt; a range prints at 16 pt on two lines in the same box.
Change the numbers in CONTENT: a column width and cell heights are shares, and the page rescales. By hand, drag a cell edge and its neighbour. Each cell is one group.
A column under 8 percent wide has no text inside: name it with its callout at the right. Keep thin columns last, so the leaders cross no text.
Colour marks the group in the top bar.
Start from: slide 2 of the alt file for 3 columns; slide 3 of the alt file for 4 columns."""

# grid, inches
TOP, BAR, ROWS_END, KEY_Y, KEY_H = 1.12, 0.4, 6.36, 6.44, 0.32
TICK_W, SIDE_W, BRACKET_H = 0.46, 2.3, 0.62
COL_GAP, CELL_GAP = 0.04, 0.025
THIN = 0.7
NUM_W = SIDE_W - 0.12


def cell_ink(fill):
    return WHITE


def draw(s, c):
    cols = c["columns"]
    n = len(cols)
    x0 = L + TICK_W
    pe = R_ - SIDE_W - GUT
    area = pe - x0 - COL_GAP * (n - 1)
    tw = sum(k["w"] for k in cols)
    ws = [area * k["w"] / tw for k in cols]
    xs = [x0 + sum(ws[:i]) + COL_GAP * i for i in range(n)]
    py = TOP + BAR + 0.06
    pb = ROWS_END - BRACKET_H - 0.04
    ph = pb - py

    # axis
    g = group(s, "Axis")
    tx(g, "Axis unit", L, TOP, TICK_W - 0.08, BAR, [(c["axis"], 1, False)], align=RIGHT)
    for i, v in enumerate((0, 20, 40, 60, 80, 100)):
        y = pb - ph * v / 100
        tx(g, f"Axis tick {i + 1}", L, y - 0.14, TICK_W - 0.1, 0.28, [(str(v), 1, False)], align=RIGHT)
        rule(g, x0 - 0.07, y, x0 - 0.01, y, INK, 0.75, f"Axis mark {i + 1}")

    # group bars above: the bar names the colour of its columns
    for i, t in enumerate(c["tops"]):
        a, b = xs[t["from"]], xs[t["to"]] + ws[t["to"]]
        fits = _width(t["text"], BODY, True) + 0.1 <= b - a
        if fits:
            named(rr(s, a, TOP, b - a, BAR, r=0.06, fill=t["fill"], paras=[(t["text"], 1, True)], pt=BODY, color=INK if t["fill"] == PALE else WHITE, inset=0.03, floor=BODY), f"Top bar {i + 1}")
        else:   # a narrow group: its bar stays, and its name sits at the right over the side column
            named(rr(s, a, TOP, b - a, BAR, r=0.04, fill=t["fill"]), f"Top bar {i + 1}")
            tx(s, f"Top bar {i + 1} name", pe + GUT, TOP, SIDE_W, BAR, [(t["text"], 1, True)])

    # cells
    for i, k in enumerate(cols):
        tot = sum(e["h"] for e in k["cells"])
        y = py
        for j, e in enumerate(k["cells"]):
            h = ph * e["h"] / tot - (CELL_GAP if j < len(k["cells"]) - 1 else 0)
            role = f"Column {i + 1} cell {j + 1}"
            paras = None
            if ws[i] >= THIN:
                if h < 0.4:
                    paras = [(f'{e["share"]}  {e["name"]}, {e["value"]}', 1, False)]
                else:
                    paras = [(e["name"], 1, False), (f'{e["share"]}  {e["value"]}', 1, False)]
            g = group(s, role)
            named(rr(g, xs[i], y, ws[i], h, r=0.02, fill=k["fill"]), role + " fill")
            if paras:
                lead_bold(tx(g, role + " text", xs[i] + 0.04, y - 0.05, ws[i] - 0.08, h + 0.1, paras, color=INK if k["fill"] == PALE else WHITE, floor=BODY, align=CENTER), "  ")
            y += h + CELL_GAP

    # total and callouts in the side column
    sx = pe + GUT
    tt = c["total"]
    g = group(s, "Total")
    ty = py
    th = 1.5
    named(rr(g, sx, ty, SIDE_W, th, fill=NAVY), "Total panel")
    pt = HERO if _width(tt["hero"], HERO, True) + 0.06 <= NUM_W - 0.1 else HEADING
    nh = 0.6
    tx(g, "Total number", sx + 0.12, ty + 0.03, NUM_W - 0.12, nh, [(tt["hero"], 1, True)], pt=pt, color=WHITE, floor=pt)
    tx(g, "Total text", sx + 0.12, ty + nh, SIDE_W - 0.24, th - nh - 0.05, [(tt["label"], 1, False), (tt["line"], 1, False)], color=WHITE, anchor=TOP_A)
    thin = [i for i, k in enumerate(cols) if k.get("callout")]
    cy = ty + th + 0.2
    step = (pb - cy) / max(1, len(thin))
    for m, i in enumerate(thin):
        k = cols[i]
        e = k["cells"][0]
        role = f"Column {i + 1} callout"
        g = group(s, role)
        yy = cy + m * step + step / 2
        rule(g, xs[i] + ws[i] / 2, yy, sx, yy, INK, 1, role + " leader")
        named(shape(g, MSO_SHAPE.OVAL, xs[i] + ws[i] / 2 - 0.04, yy - 0.04, 0.08, 0.08, fill=WHITE), role + " dot")
        tb = tx(g, role + " text", sx + 0.06, yy - 0.26, SIDE_W - 0.06, 0.52, [(k["callout"], 1, False), (f'{e["share"]}  {e["value"]}', 1, False)])
        lead_bold(tb, "  ")

    # brackets below
    for i, b in enumerate(c["bottoms"]):
        a, e = xs[b["from"]], xs[b["to"]] + ws[b["to"]]
        role = f"Bracket {i + 1}"
        g = group(s, role)
        y = pb + 0.09
        rule(g, a, y, e, y, BLUE, 2, role + " line")
        rule(g, a, y - 0.06, a, y, BLUE, 2, role + " left end")
        rule(g, e, y - 0.06, e, y, BLUE, 2, role + " right end")
        w = max(e - a, 1.5)
        x = a if e - a >= 1.5 else e - w
        tx(g, role + " text", x, y + 0.02, w, BRACKET_H - 0.08, [(b["text"], 1, True), (b["line"], 1, False)], align=CENTER if e - a >= 1.5 else RIGHT)

    tx(s, "Reading line", x0, KEY_Y, R_ - x0, KEY_H, [(c["note"], 1, False)], color=BLUE)


def build():
    make("mosaic_cells", draw, [CONTENT], "mosaic_cells.pptx", "Mosaic cells", NOTES)
    make("mosaic_cells", draw, [ALT_A, ALT_B], "mosaic_cells_alt.pptx", "Mosaic cells", NOTES)
    make("mosaic_cells", draw, [STRESS], "mosaic_cells_stress.pptx", "Mosaic cells", NOTES)
    print("built")


if __name__ == "__main__":
    build()
