"""Template: scenario grid with shaded likelihood. Form studied from a professional deck.
Blank template. Two arrow axes frame a grid of outcomes. Tile shade is likelihood, the base case is ringed, and the two corner
cases each carry a callout joined to their tile by a pointer. A likelihood key and reading points sit on the right.
Edit CONTENT only. draw() takes any grid size. The pointer is grouped with its callout, so the two move as one."""
from rr_kit import (TITLE, BLUE, BODY, GUT, HEADING, HERO, Inches, INK, L, LEFT, MID, MID_A, MSO_SHAPE, NAVY, PAD, PALE, PALEST, Pt, R_, TOP_A, CENTER, WHITE,
                    _width, box, bullets, group, icon, make, named, rgb, rr, rule, tx)

S = "Short supporting line"
LONG = "Short supporting line goes here"
PT = "Short supporting point goes here, with a clause"


def cells(values, grid):
    return [[{"value": values[(r * 3 + c) % len(values)], "label": S, "likelihood": grid[r][c]} for c in range(len(grid[0]))] for r in range(len(grid))]


LIKELY = [[2, 2, 2], [1, 0, 2], [1, 1, 2]]    # 0 is the most likely

CONTENT = {
    "tracker": "TEMPLATE TEST",
    "title": "Action title states the finding in one full sentence",
    "source": "Source: add source",
    "corner": {"heading": "Heading two", "line": "Short line here"},
    "x": {"name": "Heading two: first driver", "ticks": ["-XX%", "0%", "+XX%"]},
    "y": {"name": "Heading two: second driver", "ticks": ["+XX%", "0%", "-XX%"]},   # top to bottom
    "cells": cells(["XX%", "XXx", "XX%", "XXx", "Rs XX Cr", "XX%"], LIKELY),
    "base": (1, 1), "base_label": "Base case",
    "upside": {"heading": "Heading one", "hero": "XX%", "label": "Short label", "icon": "trending-up", "points": [PT, PT, PT],
               "also": {"heading": "Heading two", "points": [LONG, LONG, LONG]}},
    "downside": {"heading": "Heading one", "hero": "XX%", "label": "Short label", "icon": "trending-down", "points": [PT, PT, PT]},
    "key": {"heading": "Likelihood", "levels": ["Higher", "Medium", "Lower"], "points": [LONG, LONG]},
}

ALT = dict(CONTENT,
           x={"name": "Heading two: first driver", "ticks": ["-XX%", "-X%", "+X%", "+XX%"]},
           y={"name": "Heading two: second driver", "ticks": ["+XX%", "-XX%"]},
           cells=cells(["XX%", "XXx"], [[2, 1, 1, 2], [1, 0, 1, 2]]), base=(1, 1))

LONGP = "Longest realistic supporting point goes here, with a further clause"
STRESS = dict(CONTENT,
              title="Action title states the finding in one full sentence and runs on to a second line, as a long title will on a real page",
              source="Source: add source, with a longer line that names the data room file, the model tab and the date of the management call",
              x={"name": "Longer heading two: the first driver, in full", "ticks": ["-12.5%", "0%", "+12.5%"]},
              y={"name": "Longer heading two: second driver", "ticks": ["+12.5%", "0%", "-12.5%"]},
              cells=[[{"value": "Rs 1,250 to 1,500 Cr", "label": "Longer short label for case", "likelihood": LIKELY[r][c]} for c in range(3)] for r in range(3)],
              upside={"heading": "Longer heading one", "hero": "Rs 1,250 Cr", "label": "Longer label", "icon": "trending-up", "points": [LONGP, LONGP], "also": {"heading": "Longer heading two", "points": [LONG + " in full", LONG + " in full"]}},
              downside={"heading": "Longer heading one", "hero": "12.5%", "label": "Longer label", "icon": "trending-down", "points": [LONGP, LONGP]},
              key={"heading": "Likelihood", "levels": ["Higher", "Medium", "Lower"], "points": [LONG + " in full", LONG + " in full"]})

ALT4 = dict(CONTENT,
            y={"name": "Heading two: second driver", "ticks": ["+XX%", "+X%", "-X%", "-XX%"]},
            cells=cells(["XX%", "XXx"], [[2, 2, 2], [1, 0, 2], [1, 1, 2], [2, 1, 2]]), base=(1, 1))

NOTES = """How to fill this page.
Limits: title 90 characters. Axis name 40. Tick 8. Case value: up to 8 characters prints at 22 pt, and the base case at 32 pt; a range such as Rs 1,250 to 1,500 Cr prints at 16 pt on one line in the same box. Case label 26. Callout heading 24. Callout number: up to 12 characters prints at 32 pt, a range at 16 pt. Number label 22. Each callout point 50. Key point 34.
Shade: dark is most likely, pale is least. Change a tile by picking the fill of a tile with the same likelihood, or by setting likelihood in CONTENT.
The white ring marks the base case: move it with its tile group. Each pointer is grouped with its callout.
Add a row or column: rebuild from CONTENT, or start from the alt file.
Start from: slide 2 of the alt file for 2 rows by 4 columns; slide 3 of the alt file for 4 rows by 3 columns."""

# grid, inches
TOP, ROWS_END = 1.12, 6.72
BAR, TICK = 0.34, 0.3
TICK_W = 0.66
SIDE_W = 3.3
GAP = 0.08
DOWN_H = 1.22
POINT = 0.2


def poly(s, pts, fill, name):
    """A straight sided shape from inch points."""
    p = [(Inches(x), Inches(y)) for x, y in pts]
    fb = s.shapes.build_freeform(p[0][0], p[0][1], scale=1.0)
    fb.add_line_segments(p[1:], close=True)
    sh = fb.convert_to_shape()
    sh.shadow.inherit = False
    sh.fill.solid()
    sh.fill.fore_color.rgb = rgb(fill)
    sh.line.fill.background()
    return named(sh, name)


def tile_style(k):
    return [(NAVY, WHITE), (MID, WHITE), (PALE, INK)][min(k, 2)]


def vertical_label(s, role, x, y, w, h, t, color):
    tb = s.shapes.add_textbox(Inches(x), Inches(y), Inches(w), Inches(h))
    tf = tb.text_frame
    tf.word_wrap = True
    tf.margin_left = tf.margin_right = tf.margin_top = tf.margin_bottom = 0
    tf._txBody.bodyPr.set("vert", "vert270")
    tf._txBody.bodyPr.set("anchor", "ctr")
    p = tf.paragraphs[0]
    p.alignment = CENTER
    r = p.add_run()
    r.text = t
    r.font.name, r.font.size, r.font.bold = "Calibri", Pt(BODY), True
    r.font.color.rgb = rgb(color)
    return named(tb, role)


def callout_head(g, c, role, x, y, w, fill):
    isz = 0.3
    named(icon(g, c["icon"], x, y, isz, color=INK, weight=1.5), role + " icon")
    tx(g, role + " heading", x + isz + 0.08, y - 0.03, w - isz - 0.08, isz + 0.06, [(c["heading"], 1, True)], pt=HEADING, color=INK, floor=BODY)


def number(g, c, role, x, y, w):
    pt = HERO if _width(c["hero"], HERO, True) + 0.06 <= w else HEADING
    tx(g, role + " number", x, y, w, 0.62 if pt == HERO else 0.34, [(c["hero"], 1, True)], pt=pt, color=INK, floor=pt)
    tx(g, role + " label", x, y + (0.54 if pt == HERO else 0.32), w, 0.28, [(c["label"], 1, False)], color=INK)


def draw(s, c):
    grid, x, y = c["cells"], c["x"], c["y"]
    nr, nc = len(grid), len(grid[0])
    gx = L + BAR + GAP + TICK_W + GAP                    # grid left
    sx = R_ - SIDE_W                                     # side column left
    ge = sx - POINT - 0.04                               # grid right
    gy = TOP + BAR + GAP + TICK + GAP                    # grid top
    gb = ROWS_END - DOWN_H - POINT - 0.04                # grid bottom
    cw = (ge - gx - GAP * (nc - 1)) / nc
    ch = (gb - gy - GAP * (nr - 1)) / nr
    xs = [gx + i * (cw + GAP) for i in range(nc)]
    ys = [gy + i * (ch + GAP) for i in range(nr)]

    # axes: arrows that say which way the driver grows
    g = group(s, "X axis")
    sh = named(box(g, gx, TOP, ge - gx, BAR, fill=NAVY, kind=MSO_SHAPE.PENTAGON), "X axis arrow")
    sh.adjustments[0] = 0.5
    tx(g, "X axis name", gx + PAD, TOP - 0.02, ge - gx - 2 * PAD - 0.1, BAR + 0.04, [(x["name"], 1, True)], color=WHITE)
    for i, t in enumerate(x["ticks"]):
        tx(g, f"X tick {i + 1}", xs[i], TOP + BAR + GAP - 0.02, cw, TICK + 0.04, [(t, 1, False)], align=CENTER)
    g = group(s, "Y axis")
    a = 0.17
    poly(g, [(L, gb), (L, gy + a), (L + BAR / 2, gy), (L + BAR, gy + a), (L + BAR, gb)], NAVY, "Y axis arrow")
    vertical_label(g, "Y axis name", L, gy + a, BAR, gb - gy - a, y["name"], WHITE)
    for i, t in enumerate(y["ticks"]):
        tx(g, f"Y tick {i + 1}", L + BAR + GAP, ys[i], TICK_W, ch, [(t, 1, False)], align=CENTER)

    if c.get("corner"):
        k = c["corner"]
        tx(s, "Grid heading", L, TOP - 0.02, gx - GAP - L, BAR + GAP + TICK + 0.04, [(k["heading"], 1, True), (k["line"], 1, False)])

    # tiles. Shade is likelihood. One number column for the page
    every = [k["value"] for row in grid for k in row]
    room = cw - 2 * PAD
    other = TITLE if ch >= 0.86 and all(_width(v, TITLE, True) + 0.06 <= room for v in every) else HEADING
    for r, row in enumerate(grid):
        for i, k in enumerate(row):
            role = f"Case {r + 1}.{i + 1}"
            base = c["base"] == (r, i)
            fill, ink = tile_style(k["likelihood"])
            g = group(s, role)
            named(rr(g, xs[i], ys[r], cw, ch, fill=fill), role + " tile")
            if base:
                named(rr(g, xs[i] + 0.06, ys[r] + 0.06, cw - 0.12, ch - 0.12, r=0.07, line=WHITE, lw=2.25), role + " base case ring")
            pt = (HERO if ch >= 0.86 and _width(k["value"], HERO, True) + 0.06 <= room else HEADING) if base else other
            nh = 0.62 if pt == HERO else 0.46 if pt == TITLE else 0.34
            ny = ys[r] + ch / 2 - (nh + 0.16) / 2
            tx(g, role + " value", xs[i] + PAD, ny, cw - 2 * PAD, nh, [(k["value"], 1, True)], pt=pt, color=ink, floor=pt, align=CENTER)
            label = (c["base_label"], 1, True) if base else (k["label"], 1, False)
            tx(g, role + " label", xs[i] + PAD, ny + nh - (0.08 if pt == HERO else 0.05), cw - 2 * PAD, 0.28, [label], color=ink, align=CENTER)

    # upside callout: level with the top right tile, its pointer reaches the tile
    up = c["upside"]
    uh = gb - TOP
    g = group(s, "Upside callout")
    named(rr(g, sx, TOP, SIDE_W, uh, fill=PALE), "Upside panel")
    py = ys[0] + ch / 2
    poly(g, [(sx + 0.02, py - 0.17), (ge + 0.03, py), (sx + 0.02, py + 0.17)], BLUE, "Upside pointer")
    callout_head(g, up, "Upside", sx + PAD, TOP + 0.1, SIDE_W - 2 * PAD, BLUE)
    number(g, up, "Upside", sx + PAD, TOP + 0.44, SIDE_W - 2 * PAD)
    ty = TOP + 1.26
    also = up.get("also")
    ph = (uh - 1.26 - 0.06) * (0.52 if also else 1)
    bullets(tx(g, "Upside points", sx + PAD, ty, SIDE_W - 2 * PAD, ph, [(p, 1, False) for p in up["points"]], color=INK, anchor=TOP_A))
    if also:
        ay = ty + ph + 0.02
        rule(g, sx + PAD, ay, sx + SIDE_W - PAD, ay, BLUE, 0.75, "Upside rule")
        tx(g, "Upside second heading", sx + PAD, ay + 0.03, SIDE_W - 2 * PAD, 0.28, [(also["heading"], 1, True)], color=INK)
        bullets(tx(g, "Upside second points", sx + PAD, ay + 0.3, SIDE_W - 2 * PAD, TOP + uh - 0.05 - ay - 0.3, [(p, 1, False) for p in also["points"]], color=INK, anchor=TOP_A))

    # downside callout: under the grid, its pointer reaches the bottom left tile
    dn = c["downside"]
    dy = gb + POINT + 0.04
    dw = ge - gx
    g = group(s, "Downside callout")
    named(rr(g, gx, dy, dw, ROWS_END - dy, fill=PALEST), "Downside panel")
    px = xs[0] + cw / 2
    poly(g, [(px - 0.17, dy + 0.02), (px, gb + 0.03), (px + 0.17, dy + 0.02)], BLUE, "Downside pointer")
    lw = 2.1
    callout_head(g, dn, "Downside", gx + PAD, dy + 0.1, lw, BLUE)
    number(g, dn, "Downside", gx + PAD, dy + 0.4, lw)
    bullets(tx(g, "Downside points", gx + PAD + lw + GUT, dy + 0.04, dw - 2 * PAD - lw - GUT, ROWS_END - dy - 0.08, [(p, 1, False) for p in dn["points"]], color=INK))

    # likelihood key and reading points
    k = c["key"]
    ky = gb + GAP
    g = group(s, "Likelihood key")
    named(rr(g, sx, ky, SIDE_W, ROWS_END - ky, fill=PALEST), "Key panel")
    tx(g, "Key heading", sx + PAD, ky + 0.03, SIDE_W - 2 * PAD, 0.38, [(k["heading"], 1, True)], pt=HEADING, floor=HEADING)
    tw = (SIDE_W - 2 * PAD - 0.08) / 3
    for i, t in enumerate(k["levels"]):
        fill, ink = tile_style(i)
        named(rr(g, sx + PAD + i * (tw + 0.04), ky + 0.4, tw, 0.32, r=0.07, fill=fill, paras=[(t, 1, False)], pt=BODY, color=ink, inset=0.02, floor=BODY), f"Key level {i + 1}")
    ty = ky + 0.76
    bullets(tx(g, "Key points", sx + PAD, ty, SIDE_W - 2 * PAD, ROWS_END - 0.05 - ty, [(p, 1, False) for p in k["points"]], anchor=TOP_A))


def build():
    make("scenario_grid", draw, [CONTENT], "scenario_grid.pptx", "Scenario grid", NOTES)
    make("scenario_grid", draw, [ALT, ALT4], "scenario_grid_alt.pptx", "Scenario grid", NOTES)
    make("scenario_grid", draw, [STRESS], "scenario_grid_stress.pptx", "Scenario grid", NOTES)
    print("built")


if __name__ == "__main__":
    build()
