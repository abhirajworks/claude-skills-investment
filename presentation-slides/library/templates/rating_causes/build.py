"""Template: rated dependencies leading to cause panels. Form studied from a professional deck.
Blank template. Left: group blocks, one quiet band of rows per group, and in each lane one rating symbol with its level and note.
The one main risk is ringed in red and keeps its note. A block arrow at mid height leads to navy cause panels, each with an icon,
a heading, a large number, points and a closing line.
Edit CONTENT only. draw() takes any number of groups, sections, rows, lanes, levels and causes. Duplicate a "Row n" group to add a row."""
from rr_kit import (BLUE, BODY, CENTER, GUT, HEADING, HERO, INK, L, LEFT, MID, MSO_SHAPE, NAVY, PAD, PALE, PALEST, R_, RED, RIGHT, TOP_A, WHITE,
                    _width, box, bullets, group, icon, make, named, rr, rule, shape, tx)

LONG = "Short supporting line goes here"
PT = "Short supporting point goes here, with one further clause of detail"
CLOSE = "Short closing line says what this cause means"
RATE = lambda k, note="Short note": (k, note)  # noqa: E731
LEVELS = [{"name": "Low", "symbol": "arrow-down"}, {"name": "Medium", "symbol": "equal"}, {"name": "High", "symbol": "arrow-up"}]  # weakest first

NOTES = """How to fill this page.
Limits: title 90 characters. Statement above each side 60. Group heading 22, on two lines. Row heading 30. Row line 32. Lane heading 14. Level 12. Note 12. Cause heading 60, on two lines. Cause number: up to 6 characters prints at 32 pt; a range such as Rs 1,250 to 1,500 Cr prints at 16 pt on two lines in the same box. Number label 16. Each point 70. Closing line 60.
Add a row: duplicate a Row group, move it down, and shorten the rows so the band still ends level with its block. Remove a row the same way.
Ratings: copy a symbol from the key. Ring only one main risk: move the red ring to that cell.
Start from: slide 2 of the alt file for 3 lanes and 3 causes; slide 3 of the alt file for 1 group and 1 cause."""

CONTENT = {
    "tracker": "TEMPLATE TEST",
    "title": "Action title states the finding in one full sentence",
    "source": "Source: add source",
    "left": "Heading one states what the ratings show",
    "right": "Heading one states why the ratings look this way",
    "lanes": [{"name": "Heading two"}, {"name": "Heading two"}],
    "levels": LEVELS,
    "key_count": "X of 5: rows at High",
    "key_risk": "Main risk",
    "note": "Short supporting line for reading the ratings and the causes on this page",
    "groups": [
        {"heading": "Heading one", "line": "Short line here", "sections": [
            {"rows": [{"name": "Heading two", "line": LONG, "cells": {0: RATE(1), 1: RATE(2)}}]},
        ]},
        {"heading": "Heading one", "line": "Short line here", "sections": [
            {"label": "Heading two", "rows": [
                {"name": "Heading two", "line": LONG, "cells": {0: RATE(1), 1: RATE(1)}},
                {"name": "Heading two", "line": LONG, "cells": {0: RATE(0), 1: RATE(2)}, "risk": 1},
            ]},
            {"label": "Heading two", "rows": [
                {"name": "Heading two", "line": LONG, "cells": {0: RATE(1), 1: RATE(0)}},
                {"name": "Heading two", "line": LONG, "cells": {0: RATE(2), 1: RATE(1)}},
            ]},
        ]},
    ],
    "causes": [
        {"heading": "Heading two states this cause", "hero": "XX%", "label": "Short label", "icon": "factory", "points": [PT, PT, LONG], "close": CLOSE},
        {"heading": "Heading two states this cause", "hero": "XXx", "label": "Short label", "icon": "users", "points": [PT, PT, LONG], "close": CLOSE},
    ],
}

ALT3 = dict(CONTENT, right="Heading one states why",
            lanes=[{"name": "Heading two"}, {"name": "Heading two"}, {"name": "Heading two"}], key_count="X of 6: rows at High",
            groups=[{"heading": "Heading one", "sections": [{"rows": [{"name": "Heading two", "line": "Short line here", "cells": {i: RATE((g + r + i) % 3, "Short") for i in range(3)}} for r in range(n)]}]}
                    for g, n in ((0, 2), (1, 3), (2, 1))],
            causes=[{"heading": "Heading two states this cause", "hero": "XX%", "label": "Short label", "icon": i, "points": [LONG, LONG]} for i in ("factory", "users", "globe")])
ALT1 = dict(CONTENT, key_count="X of 4: rows at High",
            groups=[{"heading": "Heading one", "line": "Short line here", "sections": [{"rows": [{"name": "Heading two", "line": LONG, "cells": {0: RATE(r % 3), 1: RATE((r + 1) % 3)}, "risk": 1 if r == 1 else None} for r in range(4)]}]}],
            causes=[{"heading": "Heading two states this cause", "hero": "XX%", "label": "Short label", "icon": "factory", "points": [PT, PT, PT, LONG, LONG], "close": CLOSE}])

STRESS = {
    "tracker": "TEMPLATE TEST",
    "title": "Action title states the finding in one full sentence and runs on to a second line, as a long title will on a real page",
    "source": "Source: add source, with a longer line that names the data room file, the model tab and the date of the management call",
    "left": "Longer heading one states what the ratings show, across rows",
    "right": "Longer heading one states why the ratings look so",
    "lanes": [{"name": "Heading two"}, {"name": "Heading two"}],
    "levels": [LEVELS[0], {"name": "Medium high", "symbol": "equal"}, LEVELS[2]],
    "key_count": "X of 7: rows at High",
    "key_risk": "Main risk",
    "note": "Longer supporting line for reading the ratings",
    "groups": [
        {"heading": "Longer heading one", "line": "Longer short line", "sections": [
            {"label": "Longer heading two", "rows": [{"name": "Longer heading two", "line": "Longer supporting line for row", "cells": {0: RATE(r % 3, "Short note"), 1: RATE((r + 1) % 3, "Short note")}, "risk": 1 if r == 1 else None} for r in range(3)]},
            {"label": "Longer heading two", "rows": [{"name": "Longer heading two", "line": "Longer supporting line for row", "cells": {0: RATE(1, "Short note"), 1: RATE(2, "Short note")}} for r in range(2)]},
        ]},
        {"heading": "Longer heading", "line": "Longer short line", "sections": [
            {"rows": [{"name": "Longer heading two", "line": "Longer supporting line for row", "cells": {0: RATE(0, "Short note"), 1: RATE(1, "Short note")}} for r in range(2)]},
        ]},
    ],
    "causes": [
        {"heading": "Longer heading two states this cause in full, on two lines", "hero": "12.5%", "label": "Longer label", "icon": "factory", "points": [PT, PT, PT], "close": "Longer closing line says what this cause means for the page"},
        {"heading": "Longer heading two states this cause in full, on two lines", "hero": "Rs 1,250 to 1,500 Cr", "label": "Longer label", "icon": "users", "points": [PT, PT, PT], "close": "Longer closing line says what this cause means for the page"},
    ],
}

# grid, inches. Number boxes are fixed slots: a range prints at 16 pt on two lines in the same box
TOP, BAR, ROWS_END, KEY_Y, KEY_H = 1.12, 0.42, 6.36, 6.44, 0.32
LEFT_W, ARROW_GAP = 6.86, 0.56
BLOCK_W, LANE_HEAD, SUB_H, GROUP_GAP = 1.4, 0.56, 0.3, 0.12
NUM_W, NUM_H, SYM = 1.2, 0.64, 0.3


def level_mark(k, n):
    """Disc and glyph colour. The ramp deepens with the level."""
    ramp = {2: [PALE, NAVY], 3: [PALE, MID, NAVY], 4: [PALE, MID, BLUE, NAVY]}.get(n) or [PALE] + [MID] * (n - 2) + [NAVY]
    return ramp[k], (INK if k == 0 else WHITE)


def symbol(s, name, x, y, size, k, n, role):
    disc, mark = level_mark(k, n)
    g = group(s, role)
    named(shape(g, MSO_SHAPE.OVAL, x, y, size, size, fill=disc), role + " disc")
    p = size * 0.2
    named(icon(g, name, x + p, y + p, size - 2 * p, color=mark, weight=1.75), role + " glyph")


def number(g, role, c, x, y, w):
    pt = HERO if _width(c["hero"], HERO, True) + 0.06 <= w else HEADING
    tx(g, role + " number", x, y, w, NUM_H, [(c["hero"], 1, True)], pt=pt, color=WHITE, floor=pt, align=RIGHT)
    tx(g, role + " label", x, y + NUM_H - 0.08, w, 0.28, [(c["label"], 1, False)], color=WHITE, align=RIGHT)


def cause(s, c, i, x, y, w, h):
    role = f"Cause {i + 1}"
    g = group(s, role)
    head = NUM_H + 0.3
    named(rr(g, x, y, w, h, fill=PALE), role + " panel")
    named(rr(g, x, y, w, head, fill=NAVY), role + " header")
    isz = 0.46
    named(icon(g, c["icon"], x + PAD, y + head / 2 - isz / 2, isz, color=WHITE, weight=1.5), role + " icon")
    hx = x + PAD + isz + 0.1
    tx(g, role + " heading", hx, y + 0.03, x + w - PAD - NUM_W - 0.1 - hx, head - 0.06, [(c["heading"], HEADING / BODY, True)], color=WHITE)
    number(g, role, c, x + w - PAD - NUM_W, y + 0.05, NUM_W)
    ry = y + head
    close = c.get("close")
    foot = 0.34 if close else 0
    bullets(tx(g, role + " points", x + PAD, ry + 0.04, w - 2 * PAD, h - head - foot - 0.08, [(p, 1, False) for p in c["points"]], anchor=TOP_A))
    if close:
        tx(g, role + " closing line", x + PAD, y + h - foot - 0.04, w - 2 * PAD, foot, [(close, 1, False)])


def statement(s, role, x, w, t):
    g = group(s, role)
    tx(g, role + " text", x, TOP - 0.03, w, BAR + 0.02, [(t, 1, True)], pt=HEADING, floor=BODY)
    rule(g, x, TOP + BAR, x + w, TOP + BAR, NAVY, 2, role + " rule")


def draw(s, c):
    lanes, groups, levels = c["lanes"], c["groups"], c["levels"]
    n, nl = len(lanes), len(levels)
    rows = [r for g in groups for sec in g["sections"] for r in sec["rows"]]
    rows_n = len(rows)
    subs = sum(1 for g in groups for sec in g["sections"] if sec.get("label"))
    lx_end = L + LEFT_W
    bx = L + BLOCK_W + GUT
    lane_w = 1.3 if n <= 2 else 1.04
    xs = [lx_end - PAD - (n - i) * lane_w - (n - 1 - i) * GUT for i in range(n)]
    rx = bx + PAD
    row_w = xs[0] - GUT - rx
    px = lx_end + ARROW_GAP                 # right side
    pw = R_ - px

    statement(s, "Left statement", L, LEFT_W, c["left"])
    statement(s, "Right statement", px, pw, c["right"])

    # lane heads count the top level
    hy = TOP + BAR + 0.04
    for i, a in enumerate(lanes):
        g = group(s, f"Lane {i + 1} header")
        count = f'{sum(1 for r in rows if i in r["cells"] and r["cells"][i][0] == nl - 1)} of {rows_n}'
        tx(g, f"Lane {i + 1} head", xs[i], hy - 0.02, lane_w, LANE_HEAD + 0.02, [(a["name"], 1, False), (count, HEADING / BODY, True)], floor=BODY)
        rule(g, xs[i], hy + LANE_HEAD, xs[i] + lane_w, hy + LANE_HEAD, BLUE, 2, f"Lane {i + 1} rule")

    y0 = hy + LANE_HEAD + 0.07
    room = ROWS_END - y0 - GROUP_GAP * (len(groups) - 1) - SUB_H * subs
    h = room / rows_n
    sym = min(SYM, h - 0.12)
    level_pt = HEADING if lane_w - sym - 0.07 >= 0.9 and h >= 0.56 else BODY

    # groups
    y, no = y0, 0
    for gi, gr in enumerate(groups):
        gh = sum(len(sec["rows"]) * h + (SUB_H if sec.get("label") else 0) for sec in gr["sections"])
        paras = [(gr["heading"], HEADING / BODY, True)] + ([(gr["line"], 1, False)] if gr.get("line") else [])
        named(rr(s, L, y, BLOCK_W, gh, fill=NAVY, paras=paras, pt=BODY, color=WHITE, inset=0.05, floor=11, align=LEFT), f"Block {gi + 1}")
        named(rr(s, bx, y, lx_end - bx, gh, fill=PALEST), f"Band {gi + 1}")
        named(rr(s, xs[0] - 0.09, y, lx_end - xs[0] + 0.09, gh, fill=PALE), f"Band {gi + 1} rating strip")
        ry = y
        first = True
        for si, sec in enumerate(gr["sections"]):
            if sec.get("label"):
                tx(s, f"Block {gi + 1} section {si + 1} label", rx, ry + 0.02, row_w, SUB_H - 0.02, [(sec["label"], 1, False)], color=BLUE)
                ry += SUB_H
                first = True
            for row in sec["rows"]:
                no += 1
                role = f"Row {no}"
                g = group(s, role)
                if not first:
                    rule(g, rx, ry, lx_end - PAD, ry, PALE, 0.75, role + " rule")
                first = False
                tx(g, role + " text", rx, ry - 0.02, row_w, h + 0.04, [(row["name"], 1, True), (row["line"], 1, False)])
                for i in range(n):
                    if i not in row["cells"]:
                        continue
                    k, note = row["cells"][i]
                    cell = f"{role} rating {i + 1}"
                    if row.get("risk") == i:
                        named(rr(g, xs[i] - 0.07, ry + 0.03, lane_w + 0.1, h - 0.06, fill=WHITE, line=RED, lw=2), cell + " main risk ring")
                    symbol(g, levels[k]["symbol"], xs[i], ry + h / 2 - sym / 2, sym, k, nl, cell + " symbol")
                    paras = [(levels[k]["name"], level_pt / BODY, True)] + ([(note, 1, False)] if note else [])
                    tx(g, cell + " text", xs[i] + sym + 0.07, ry - 0.03, lane_w - sym - 0.07, h + 0.06, paras)
                ry += h
        y += gh + GROUP_GAP

    # the ratings lead to the causes
    ah, aw = 0.56, ARROW_GAP - 0.14
    sh = named(box(s, lx_end + 0.07, (y0 + ROWS_END) / 2 - ah / 2, aw, ah, fill=BLUE, kind=MSO_SHAPE.RIGHT_ARROW), "Link arrow")

    # causes: like items, one navy
    causes = c["causes"]
    cy0 = TOP + BAR + 0.1
    chh = (ROWS_END - cy0 - GROUP_GAP * (len(causes) - 1)) / len(causes)
    for i, k in enumerate(causes):
        cause(s, k, i, px, cy0 + i * (chh + GROUP_GAP), pw, chh)

    # key
    kx = L
    size = 0.22
    for k, lv in enumerate(levels):
        g = group(s, f"Key level {k + 1}")
        symbol(g, lv["symbol"], kx, KEY_Y + KEY_H / 2 - size / 2, size, k, nl, f"Key level {k + 1} symbol")
        w = _width(lv["name"], BODY, False) + 0.08
        tx(g, f"Key level {k + 1} text", kx + size + 0.06, KEY_Y, w, KEY_H, [(lv["name"], 1, False)])
        kx += size + 0.06 + w + 0.2
    if c.get("key_risk"):
        g = group(s, "Key main risk")
        named(rr(g, kx, KEY_Y + 0.07, 0.34, 0.18, r=0.05, fill=WHITE, line=RED, lw=2), "Key main risk ring")
        w = _width(c["key_risk"], BODY, False) + 0.08
        tx(g, "Key main risk text", kx + 0.4, KEY_Y, w, KEY_H, [(c["key_risk"], 1, False)])
        kx += 0.4 + w + 0.2
    w = _width(c["key_count"], BODY, False) + 0.08
    tx(s, "Key count", kx, KEY_Y, w, KEY_H, [(c["key_count"], 1, False)])
    tx(s, "Reading line", px, KEY_Y, pw, KEY_H, [(c["note"], 1, False)], color=BLUE)


def build():
    make("rating_causes", draw, [CONTENT], "rating_causes.pptx", "Rating causes", NOTES)
    make("rating_causes", draw, [ALT3, ALT1], "rating_causes_alt.pptx", "Rating causes", NOTES)
    make("rating_causes", draw, [STRESS], "rating_causes_stress.pptx", "Rating causes", NOTES)
    print("built")


if __name__ == "__main__":
    build()
