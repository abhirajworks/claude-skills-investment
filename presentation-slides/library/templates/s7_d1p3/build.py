"""Blank design template: option spectrum. Three or four options run left to right as columns, set against two or three
row questions. One option is the chosen one and stands as a solid blue column. A stepped ramp at the foot shows how far
each option goes on one measure, and a navy band states what it means.
Form taken from a professional deck and made richer. All words live in CONTENT; draw() holds layout only.
Needs qkit.py in this folder. All editable PowerPoint, no pictures. Each column cell, row label and ramp step is a named group."""
from qkit import (BLUE, BODY_PT, BOTTOM, H_PT, INK, L, MID, MIDDLE, MIN_PT, MSO_SHAPE, NAVY, PALE, PALEST, PP_ALIGN, R_, TOP,
                  WHITE, bold_leads, box, bullets, group, make, mark, named, plain, poly, rule, tidy_footer, write)
from kit import lines_needed  # noqa: E402
from b7a_kit import clean_page, grad

CELL = {"lead": "Lead states the point",
        "points": ["Short supporting line goes here", "Short line with an example", "Short line on what follows"]}


def opt(head, n_pts=3):
    return {"heading": head, "level": "Level", "cells": [dict(CELL, points=CELL["points"][:n_pts]) for _ in range(3)]}


ROWS = [{"heading": "Row heading one", "icon": "target", "body": "Short line on the question this row answers"},
        {"heading": "Row heading two", "icon": "users", "body": "Short line on the question this row answers"},
        {"heading": "Row heading three", "icon": "settings", "body": "Short line on the question this row answers"}]

CONTENT = {
    "title": "Action title states the finding in one full sentence",
    "source": "Source: add source",
    "rows": ROWS,
    "options": [dict(opt("Option heading one"), level="Low"), dict(opt("Option heading two"), level="Medium"),
                dict(opt("Option heading three"), level="High")],
    "chosen": 1,
    "scale": {"heading": "Measure heading", "icon": "trending-up"},
    "takeaway": "Takeaway line states what the choice means for the whole page, in one full sentence of words",
}

ALT = {
    "title": "Action title states the finding in one full sentence",
    "source": "Source: add source",
    "rows": ROWS[:2],
    "options": [dict(opt("Option heading one", 3), level="Low"), dict(opt("Option heading two", 3), level="Medium"),
                dict(opt("Option heading three", 3), level="High")],
    "chosen": 2,
    "scale": {"heading": "Measure heading", "icon": "trending-up"},
    "takeaway": "Takeaway line states what the choice means for the whole page, in one full sentence of words",
}

SHORT = {"lead": "Lead line here", "points": ["Short supporting line goes here"]}
ALT2 = {
    "title": "Action title states the finding in one full sentence",
    "source": "Source: add source",
    "rows": ROWS,
    "options": [{"heading": f"Option heading {w}", "level": lv, "cells": [dict(SHORT) for _ in range(3)]}
                for w, lv in (("one", "Low"), ("two", "Medium"), ("three", "High"), ("four", "Very high"))],
    "chosen": 1,
    "scale": {"heading": "Measure heading", "icon": "trending-up"},
    "takeaway": "Takeaway line states what the choice means for the whole page, in one full sentence of words",
}

LONGC = {"lead": "A longer lead line here",
         "points": ["A longer supporting line here", "A longer line with an example"]}
STRESS = {
    "title": "Action title states the finding in one full sentence and runs to the very end of the second title line here",
    "source": "Source: add source, with the file, the sheet, the period and the basis of each number set out in one long line across the foot of the page",
    "rows": [{"heading": "Longer row heading", "icon": i, "body": "A longer line on the question that this row answers"} for i in ("target", "users", "settings")],
    "options": [{"heading": "A longer option heading", "level": "Rs 1,250 to 1,500 Cr", "cells": [dict(LONGC) for _ in range(3)]} for _ in range(3)],
    "chosen": 1,
    "scale": {"heading": "Longer measure head", "icon": "trending-up"},
    "takeaway": "A longer takeaway line states what the choice means for the whole page, and runs on into a second line of words",
}

NOTES = """How to fill this page.
Character limits, spaces included. Title 110. Row heading 18, row line 55. Option heading 26. Cell lead line 26, one line at 16 pt. Cell points: 3 a cell at 32 each; with 4 options, one point of 32 in two lines. Level 22, for example Rs 1,250 to 1,500 Cr. Measure heading 20. Takeaway 120.
The first line of each cell is the lead, 16 pt navy. The chosen option is the pale column under the navy heading bar.
The chosen option is the solid blue column. To move it, set chosen in CONTENT to 0, 1, 2 or 3 and rebuild, or swap the column fills by hand: move the pale column fill and the navy heading bar.
The wedge is one shape with one gradient, rising left to right, so the options must run in order of the measure; each option's level sits on the wedge.
To add or remove an option or a row, start from the alt file: slide 2 has 2 rows, slide 3 has 4 options. The main file has 3 options and 3 rows. Each cell is one group; each row label is one group."""

LAB_W = 2.32
G = 0.18          # the one gutter
HEAD_H = 0.44
PAD = 0.14
VP = 0.07          # top and bottom padding in a row
RAMP_H = 0.48
LEVEL_H = 0.28
TAKE_H = 0.46
TAIL = 0.08       # the chosen column runs past the foot of the wedge, so it holds its part of the wedge
HERO_W = 1.22     # the chosen column against the others


def tall(t, pt, w, bold=False):
    return lines_needed(plain(t), pt, bold, w - 0.04) * pt * 1.22 / 72 + 0.04


def cell_h(c, w):
    return tall(c["lead"], H_PT, w, False) + sum(tall(p, BODY_PT, w - 0.16) for p in c["points"]) + 0.06


def draw(s, c):
    clean_page(s)
    opts, rows = c["options"][:4], c["rows"][:3]
    n, m = len(opts), len(rows)
    x0 = L + LAB_W + G
    ch = c.get("chosen", -1)
    k = HERO_W if 0 <= ch < n else 1.0          # the chosen column is the hero: wider than the others
    cw0 = (R_ - x0 - (n - 1) * G) / (n - 1 + k)
    cws = [cw0 * (k if i == ch else 1.0) for i in range(n)]
    xs = [x0 + sum(cws[:i]) + i * G for i in range(n)]
    tw = cw0 - 2 * PAD

    take_y = BOTTOM - TAKE_H
    base = take_y - G
    ramp_y = base - RAMP_H - LEVEL_H
    head_y = TOP
    body_top = head_y + HEAD_H + 0.06
    body_bot = ramp_y - 0.06
    need = [max(cell_h(o["cells"][r], tw) for o in opts) + 2 * VP for r in range(m)]
    spare = (body_bot - body_top) - sum(need)
    hs = [h + spare / m for h in need]

    # the chosen column: a pale tonal column under a navy heading bar, running down to the wedge
    if 0 <= ch < n:
        g = group(s, "Chosen column")
        named(box(g, xs[ch], head_y, cws[ch], base + TAIL - head_y, fill=PALEST), "Chosen column fill")
        named(box(g, xs[ch], head_y, cws[ch], HEAD_H, fill=NAVY), "Chosen column heading bar")

    for i, o in enumerate(opts):
        g = group(s, f"Option {i + 1} heading")
        col = WHITE if i == ch else NAVY
        write(g, xs[i] + PAD, head_y + 0.04, cws[i] - 2 * PAD, HEAD_H - 0.08, [(o["heading"], 1, True)], f"Option {i + 1} heading text",
              pt=H_PT, color=col, floor=MIN_PT, anchor=MIDDLE, align=PP_ALIGN.CENTER)
        if i != ch:
            rule(g, xs[i], head_y + HEAD_H, xs[i] + cws[i], head_y + HEAD_H, f"Option {i + 1} heading rule", color=NAVY, w=2.5)

    def label(name, y, h, icon, heading, body):
        g = group(s, name)
        d = 0.36
        named(box(g, L, y + VP - 0.01, d, d, fill=NAVY, kind=MSO_SHAPE.OVAL), f"{name} icon disc")
        mark(g, icon, L + 0.08, y + VP + 0.07, 0.20, WHITE, f"{name} icon", 1.5)
        write(g, L + d + 0.10, y + VP, LAB_W - d - 0.10, 0.34, [(heading, 1, True)], f"{name} heading",
              pt=H_PT, color=NAVY, floor=MIN_PT)
        if body:
            write(g, L, y + VP + d + 0.08, LAB_W, h - d - 2 * VP - 0.08, [(body, 1, False)], f"{name} text", color=INK, floor=MIN_PT)
        return g

    y = body_top
    for r, row in enumerate(rows):
        h = hs[r]
        g = label(f"Row {r + 1} label", y, h, row["icon"], row["heading"], row["body"])
        if r < m - 1:
            for i in range(n + 1):
                xa = L if i == 0 else xs[i - 1]
                xb = L + LAB_W if i == 0 else xs[i - 1] + cws[i - 1]
                rule(g, xa, y + h, xb, y + h, f"Row {r + 1} rule {i + 1}", color=PALE if (i - 1) != ch else WHITE, w=1.0, dots=(i - 1) != ch)
        for i, o in enumerate(opts):
            cell = o["cells"][r]
            cg = group(s, f"Row {r + 1} option {i + 1}")
            paras = [(cell["lead"], H_PT / BODY_PT, True, NAVY)] + [(p, 1, False) for p in cell["points"]]
            tb = write(cg, xs[i] + PAD, y + VP, cws[i] - 2 * PAD, h - 2 * VP, paras, f"Row {r + 1} option {i + 1} text", color=INK, floor=MIN_PT)
            bullets(tb, BLUE, skip=1)
        y += h

    # the measure: one continuous rising wedge across all the options, a level named over each column
    sc = c["scale"]
    label("Measure label", base - RAMP_H / 2 - 0.18 - VP + 0.01, 0, sc.get("icon", "trending-up"), sc["heading"], "")
    g = group(s, "Wedge")
    xa, xb = xs[0], xs[-1] + cws[-1]
    # one continuous ramp, one gradient from pale at the low end to deep at the high end
    grad(poly(g, [(xa, base), (xa, base - 0.03), (xb, base - RAMP_H), (xb, base)], PALE, "Wedge ramp"),
         [(0, "DCEAF3"), (45, "8DBBD6"), (100, BLUE)])
    ly = base - RAMP_H - LEVEL_H - 0.02
    for i, o in enumerate(opts):
        write(g, xs[i] + PAD, ly, cws[i] - 2 * PAD, LEVEL_H, [(o["level"], 1, True)], f"Wedge level {i + 1}", pt=H_PT,
              color=NAVY if i == ch else INK, floor=MIN_PT, align=PP_ALIGN.CENTER, anchor=MIDDLE)

    g = group(s, "Takeaway")
    named(box(g, L, take_y, R_ - L, TAKE_H, fill=NAVY), "Takeaway fill")
    write(g, L + 0.30, take_y + 0.04, R_ - L - 0.60, TAKE_H - 0.08, [(c["takeaway"], 1, False)], "Takeaway text", pt=H_PT,
          color=WHITE, floor=MIN_PT, anchor=MIDDLE)
    tidy_footer(s)


if __name__ == "__main__":
    make("s7_d1p3", draw, CONTENT, "s7_d1p3.pptx", NOTES)
    make("s7_d1p3", draw, [ALT, ALT2], "s7_d1p3_alt.pptx", NOTES)
    make("s7_d1p3", draw, STRESS, "s7_d1p3_stress.pptx", NOTES)
