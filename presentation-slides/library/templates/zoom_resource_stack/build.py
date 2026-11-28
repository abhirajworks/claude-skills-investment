"""Blank design template: an asset overview page that zooms from a whole into the one part that is called out.
A top band of three panels sits over a bottom band of three columns, closed by one bar.
Top left, an overview panel holds two labelled blocks, each opened by a colour bar on its edge. Top middle, a site notes
panel holds two blocks under a thin head rule. Top right, a plain shape map carries star marks, solid where a count is
listed and open where none is, and thin leaders run from the marks out to callout blocks stacked down the right margin.
Bottom left, a named list gives each item a detail line, a measure and a row of small blocks, so the measure reads twice.
Bottom middle, a pie sits as the hero object and one thin slice of it fans open to the right, widening into the pale label
band of the wide numbers table on the bottom right, so the eye carries the called out part from the whole into the rows.
Form taken from a bank asset overview page (a panel band over a table band, a map with leaders, a pie that opens into a
table), made better: the panels sit on white instead of a filled wall, the map is a plain editable freeform and not a
traced coast, every text colour is set against the fill under it, and the called out slice, the fan and the band of the
table share one pale tone, so the zoom reads in one move.
All words live in CONTENT; draw() holds layout only. Takes 2 or 3 callouts, 4 to 6 list rows and 5 to 8 table rows.
Needs qkit.py in this folder. All editable PowerPoint."""
import math

from qkit import (BLUE, BODY_PT, H_PT, INK, L, MIDDLE, MIN_PT, MSO_SHAPE, NAVY, PALE, PALEST, PP_ALIGN, R_, TOPA, WHITE,
                  arc_pts, bold_leads, box, curve, group, make, named, plain, poly, rule, tidy_footer, write)

LEFT, CENTER, RIGHT = PP_ALIGN.LEFT, PP_ALIGN.CENTER, PP_ALIGN.RIGHT

# ---------------------------------------------------------------- content
OVERVIEW = [
    {"heading": "Asset one", "lines": ["Short line on what this group holds",
                                       "Measure one: XX units at period end",
                                       "Measure two: XX units, XX% of all"]},
    {"heading": "Asset two", "lines": ["Short line on the second group",
                                       "Measure one: XX units before discount",
                                       "Measure two: XX units after discount"]},
]
PLACES = [
    {"heading": "Site one", "lines": ["Short line on where this site sits",
                                      "Measure one: XX units at XX feet",
                                      "Share held: XX%, as operator"]},
    {"heading": "Site two", "lines": ["Short line on the work in progress",
                                      "Step one: first test under way",
                                      "Step two: follows the first result"]},
]
CALLOUTS = [
    {"heading": "Site three", "tag": "Share XX%", "lines": ["Short line on the area this site covers",
                                                            "Next step: expected in the second half"]},
    {"heading": "Site four", "tag": "Share XX%", "lines": ["Short line on the depth and target zone",
                                                           "Next step: work below XX feet"]},
    {"heading": "Site five", "tag": "Share XX%", "lines": ["Short line on the plan filed here",
                                                           "Next step: a test of the upper zone"]},
]
ROWS = [
    {"name": "Site one", "detail": "First item, zone one", "value": "XX", "blocks": 1},
    {"name": "Site two", "detail": "Second item, zone one", "value": "XX", "blocks": 2},
    {"name": "Site three", "detail": "Third item, zone two", "value": "XX", "blocks": 2},
    {"name": "Site four", "detail": "Fourth item, zone two", "value": "XX", "blocks": 3},
    {"name": "Site five", "detail": "Fifth item, zone three", "value": "XX", "blocks": 3},
]
TABLE = {
    "cols": ["Category", "Count", "Value", "Share, %", "Total"],
    "rows": [{"cells": ["Line one", "XX", "XX", "XX", "XX"], "total": False},
             {"cells": ["Line two", "XX", "XX", "XX", "XX"], "total": False},
             {"cells": ["Line three", "XX", "XX", "XX", "XX"], "total": False},
             {"cells": ["Total one", "XX", "XX", "XX", "XX"], "total": True},
             {"cells": ["Line four", "XX", "XX", "XX", "XX"], "total": False},
             {"cells": ["Total two", "XX", "XX", "XX", "XX"], "total": True},
             {"cells": ["Line five", "XX", "XX", "XX", "XX"], "total": False}],
    "band": ["Group one XX%", "Group two XX%", "Group three XX%"],
    "band_head": "Called out",
}
MAP = {"land": "Zone one", "water": "Zone two", "gap": "XX apart",
       "key_on": "Count listed", "key_off": "No count listed"}
HEADS = {"overview": "Overview", "places": "Site notes", "map": "Areas covered",
         "list": "Items and measures", "list_right": "Measure, XX",
         "pie": "Whole, XX units", "table": "Called out part, XX units"}

CONTENT = {
    "title": "Action title states the finding in one full sentence",
    "source": "Source: add source",
    "heads": HEADS, "overview": OVERVIEW, "places": PLACES, "callouts": CALLOUTS,
    "map": MAP, "rows": ROWS, "table": TABLE, "pie_label": "Rest of the whole XX%",
    "close": "What it means for the business: | one closing line on what the called out part asks of the plan",
}
ALT = dict(CONTENT, callouts=CALLOUTS[:2], rows=ROWS[:4],
           table=dict(TABLE, rows=TABLE["rows"][:5], band=TABLE["band"][:2]),
           title="Action title states the finding in one full sentence, and this one runs on to a second line to test the fit")
ALT2 = dict(CONTENT,
            rows=ROWS + [{"name": "Site six", "detail": "Sixth item, zone three", "value": "XX", "blocks": 4}],
            table=dict(TABLE, rows=TABLE["rows"] + [{"cells": ["Total three", "XX", "XX", "XX", "XX"], "total": True}]))
STRESS = {
    "title": "Action title states the finding in one full sentence and runs to the very end of the second title line here",
    "source": "Source: add source, with the file, the sheet, the period and the basis of each number set out in one long line across the foot of the page",
    "heads": {"overview": "Overview of the base", "places": "Notes on each site", "map": "Areas covered",
              "list": "Items and their measures", "list_right": "Measure by item",
              "pie": "The whole base, XX units", "table": "Called out part of the base, XX"},
    "overview": [{"heading": "Asset group one", "lines": ["A longer line on what this group holds",
                                                          "Measure one: XX units at the period end",
                                                          "Measure two: XX units, or XX% of all"]},
                 {"heading": "Asset group two", "lines": ["A longer line on the second group",
                                                          "Measure one: XX units before discount",
                                                          "Measure two: XX units after discount"]}],
    "places": [{"heading": "Named site one", "lines": ["A longer line on where this site sits",
                                                       "Measure one: XX units at XX feet down",
                                                       "Share held: XX%, as named operator"]},
               {"heading": "Named site two", "lines": ["A longer line on the work in progress",
                                                       "Step one: the first test is under way",
                                                       "Step two: follows the first result"]}],
    "callouts": [{"heading": "Named site three", "tag": "Share XX%",
                  "lines": ["A longer line on the area this covers",
                            "Next step: due in the second half"]},
                 {"heading": "Named site four", "tag": "Share XX%",
                  "lines": ["A longer line on depth and target zone",
                            "Next step: work below XX feet down"]},
                 {"heading": "Named site five", "tag": "Share XX%",
                  "lines": ["A longer line on the plan filed here",
                            "Next step: a test of the upper zone"]}],
    "map": {"land": "Named zone one", "water": "Named zone two", "gap": "XX units apart",
            "key_on": "Count listed here", "key_off": "No count listed"},
    "rows": [{"name": "Named site one", "detail": "Longer detail, zone one", "value": "XX", "blocks": 4},
             {"name": "Named site two", "detail": "Longer detail, zone one", "value": "XX", "blocks": 4},
             {"name": "Named site three", "detail": "Longer detail, zone two", "value": "XX", "blocks": 4},
             {"name": "Named site four", "detail": "Longer detail, zone two", "value": "XX", "blocks": 4},
             {"name": "Named site five", "detail": "Longer detail, zone two", "value": "XX", "blocks": 4}],
    "table": dict(TABLE, cols=["Category", "Count", "Value", "Share, %", "Total"],
                  band=["Longer group one XX%", "Longer group two XX%", "Longer group three XX%"],
                  band_head="Called out XX"),
    "pie_label": "All the rest of the whole, XX%",
    "close": "What it means for the business: | a longer closing line on what the called out part of the base asks of the plan",
}

NOTES = """How to fill this page.
Character limits, spaces included. Title 110. Panel head 24, and 22 for the bottom left head because a measure note sits beside it. Block heading 18, block line 38, three lines per block. Callout heading 17, callout tag 11, callout line 40, two lines each. Map labels 15, distance label 15, key label 17. List item name 14, detail line 28, measure 4. Table column head 9, category cell 14, number cell 6, band label 20, band head 14. Pie label 30 over two lines. Closing line 100.
Each panel, each block, each callout, each list row and each table row is its own group. Copy a group to add one, delete it to remove one, then close up the gaps.
The map is a plain editable freeform. Drag its points to any shape you like, drop the star marks on the places you want, then pull each leader end onto the matching callout block. A solid star means a count is listed, an open star means none is.
The pie is the hero object. Its thin called out slice, the fan that opens out of it and the label band down the left of the table all share one pale tone, so the eye carries the called out part from the whole into the rows. To change the share, drag the two points of the slice and the two matching points of the fan.
Every text colour here is set against the fill under it: ink and navy on white and on the pale tints, white only on the navy pie and the navy closing bar. Never put white text on a pale fill.
Start from the alt file for other counts: slide 2 has 2 callouts, 4 list rows and 5 table rows, slide 3 has 6 list rows and 8 table rows."""

# ---------------------------------------------------------------- geometry
TH_Y, TH_H = 1.14, 0.30                        # the three panel head strips
TB_Y, TB_B = 1.50, 3.86                        # the top band body
BH_Y, BH_H = 4.00, 0.30                        # the three column head strips
BB_Y, BB_B = 4.38, 6.28                        # the bottom band body
HEAD_H = 0.26                                  # the head row inside the list and the table
CL_Y, CL_H = 6.38, 0.36                        # the closing bar

P1X0, P1X1 = L, 3.55                           # overview panel
P2X0, P2X1 = 3.69, 6.95                        # site notes panel
P3X0, P3X1 = 7.09, R_                          # map and callouts
MPX0, MPX1 = 7.09, 9.70                        # the map itself
COX0, COX1 = 9.84, R_                          # the callout stack

C1X0, C1X1 = L, 4.35                           # named list
C2X0, C2X1 = 4.49, 7.53                        # the pie
C3X0, C3X1 = 7.67, R_                          # the numbers table
BANDW, CATW = 1.25, 1.10                       # the pale label band the fan opens into, then the category column
NAMEW, DETW, VALW = 1.18, 1.82, 0.34           # the list columns
PAD = 0.10
CX, CY, RR = 5.72, 5.36, 0.90                  # the pie
SLICE = 3.2                                    # half angle of the called out slice, in degrees
STARS = [(7.74, 1.88, 0.20, False), (8.30, 2.54, 0.22, True), (8.78, 3.26, 0.22, True),
         (9.14, 3.06, 0.18, True), (9.06, 1.74, 0.20, False)]
LEADS = [4, 1, 2]                              # which star each callout block is joined to


def tall(lines, pt, pad=0.06):
    """Height a text box needs for a number of lines at a size, so nothing is clipped."""
    return lines * (pt * 1.2 / 72 + 0.03) + pad


def mid_write(g, x, y, w, h, paras, name, pt, color, align=LEFT, floor=None):
    """A centred text box that grows around the middle of its slot rather than clipping inside it."""
    need = tall(len(paras), pt)
    hh = max(h, need)
    return write(g, x, y + (h - hh) / 2, w, hh, paras, name, pt=pt, color=color, floor=floor or pt,
                 anchor=MIDDLE, align=align)


# ---------------------------------------------------------------- pieces
def head_strip(s, x0, x1, y, label, name, right=None):
    """One pale head strip over a panel or a column."""
    g = group(s, name)
    named(box(g, x0, y, x1 - x0, TH_H, fill=PALE), f"{name} band")
    lw = (x1 - x0) * 0.60 if right else (x1 - x0) - 0.24
    mid_write(g, x0 + 0.12, y, lw, TH_H, [(label, 1, True)], f"{name} label", H_PT, NAVY, floor=BODY_PT)
    if right:
        mid_write(g, x1 - (x1 - x0) * 0.34 - 0.12, y, (x1 - x0) * 0.34, TH_H, [(right, 1, False)], f"{name} note",
                  BODY_PT, NAVY, align=RIGHT, floor=MIN_PT)
    return g


def labelled_block(s, x0, x1, y, h, d, name, bar=NAVY, edge=True):
    """A pale block opened by a colour bar: on the left edge, or as a head rule across the top."""
    g = group(s, name)
    named(box(g, x0, y, x1 - x0, h, fill=PALEST), f"{name} field")
    if edge:
        named(box(g, x0, y, 0.07, h, fill=bar), f"{name} edge bar")
        tx = x0 + 0.07 + PAD
    else:
        named(box(g, x0, y, x1 - x0, 0.05, fill=bar), f"{name} head rule")
        tx = x0 + PAD
    tw = x1 - tx - PAD
    write(g, tx, y + 0.06, tw, tall(1, BODY_PT), [(d["heading"], 1, True)], f"{name} heading", pt=BODY_PT,
          color=NAVY, floor=BODY_PT, anchor=TOPA)
    ly = y + 0.06 + tall(1, BODY_PT)
    write(g, tx, ly, tw, tall(len(d["lines"]), MIN_PT), [(t, 1, False) for t in d["lines"]], f"{name} lines",
          pt=MIN_PT, color=INK, floor=MIN_PT, anchor=TOPA)
    return g


def star(g, x, y, d, solid, name):
    """A star mark: solid where a count is listed, open where none is."""
    if solid:
        return named(box(g, x - d / 2, y - d / 2, d, d, fill=NAVY, kind=MSO_SHAPE.STAR_5_POINT), name)
    return named(box(g, x - d / 2, y - d / 2, d, d, fill=WHITE, line=NAVY, lw=1.25, kind=MSO_SHAPE.STAR_5_POINT), name)


def map_panel(s, m):
    """A plain editable shape map: a water field, one angular land shape, a shelf band, scatter marks and star marks."""
    g = group(s, "Map")
    named(box(g, MPX0, TB_Y, MPX1 - MPX0, TB_B - TB_Y, fill=PALEST), "Map water field")
    coast = [(9.08, 2.16), (8.56, 1.94), (8.06, 2.24), (7.56, 2.10)]
    land = [(MPX0, TB_Y), (MPX1, TB_Y), (MPX1, 1.98)] + coast + [(MPX0, 2.40)]
    poly(g, land, PALE, "Map land shape", line=BLUE, lw=0.75)
    shelf = [(MPX0, 2.40)] + coast[::-1] + [(MPX1, 1.98), (MPX1, 2.20), (9.08, 2.38), (8.56, 2.16), (8.06, 2.46),
                                            (7.56, 2.32), (MPX0, 2.62)]
    poly(g, shelf, PALE, "Map shelf shape")
    rule(g, MPX0, 2.62, 7.56, 2.32, "Map shelf edge", color=BLUE, w=1.0)
    for i, (dx, dy) in enumerate([(8.22, 2.88), (8.50, 3.06), (8.76, 2.82), (9.02, 3.16), (9.26, 2.94),
                                  (7.62, 3.02), (7.90, 3.26), (8.36, 3.42), (8.84, 3.56), (9.30, 3.38),
                                  (7.46, 3.44), (9.46, 3.08)]):
        named(box(g, dx, dy, 0.07, 0.07, fill=BLUE, kind=MSO_SHAPE.OVAL), f"Field mark {i + 1}")
    for i, (x, y, d, solid) in enumerate(STARS):
        star(g, x, y, d, solid, f"Site mark {i + 1}, {'solid' if solid else 'open'}")
    curve(g, [(7.80, 1.96), (8.04, 2.22), (8.24, 2.46)], "Distance arrow", color=NAVY, w=1.5)
    write(g, MPX0 + 0.08, 2.62, 1.00, tall(1, MIN_PT), [(m["gap"], 1, True)], "Distance label", pt=MIN_PT,
          color=NAVY, floor=MIN_PT, anchor=TOPA)
    write(g, MPX0 + 0.08, TB_Y + 0.05, 1.10, tall(1, MIN_PT), [(m["land"], 1, False)], "Land label", pt=MIN_PT,
          color=NAVY, floor=MIN_PT, anchor=TOPA)
    write(g, MPX0 + 0.08, TB_B - tall(1, MIN_PT) - 0.05, 1.20, tall(1, MIN_PT), [(m["water"], 1, False)],
          "Water label", pt=MIN_PT, color=NAVY, floor=MIN_PT, anchor=TOPA)
    return g


def map_key(s, m):
    """The two star types, named, inside the right panel head strip."""
    g = group(s, "Map key")
    cy = TH_Y + TH_H / 2
    star(g, 10.06, cy, 0.17, True, "Key star solid")
    mid_write(g, 10.18, TH_Y, 1.20, TH_H, [(m["key_on"], 1, False)], "Key solid label", MIN_PT, NAVY)
    star(g, 11.48, cy, 0.17, False, "Key star open")
    mid_write(g, 11.60, TH_Y, 1.52, TH_H, [(m["key_off"], 1, False)], "Key open label", MIN_PT, NAVY)
    return g


def callouts(s, cs):
    """Callout blocks down the right margin, each joined back to a star mark by a thin leader."""
    n = len(cs)
    gap = 0.08
    h = (TB_B - TB_Y - gap * (n - 1)) / n
    for i, c in enumerate(cs):
        y = TB_Y + i * (h + gap)
        g = group(s, f"Callout {i + 1}")
        named(box(g, COX0, y, COX1 - COX0, h, fill=PALEST), f"Callout {i + 1} field")
        named(box(g, COX0, y, 0.07, h, fill=BLUE), f"Callout {i + 1} edge bar")
        tx = COX0 + 0.07 + PAD
        tw = COX1 - tx - PAD
        nl = len(c["lines"])
        ty = y + max(0.05, (h - tall(1, MIN_PT) - tall(nl, MIN_PT)) / 2)      # fewer blocks means taller ones: centre the text
        write(g, tx, ty, tw * 0.58, tall(1, MIN_PT), [(c["heading"], 1, True)], f"Callout {i + 1} heading",
              pt=MIN_PT, color=NAVY, floor=MIN_PT, anchor=TOPA)
        write(g, tx + tw * 0.58, ty, tw * 0.42, tall(1, MIN_PT), [(c["tag"], 1, False)], f"Callout {i + 1} tag",
              pt=MIN_PT, color=NAVY, floor=MIN_PT, anchor=TOPA, align=RIGHT)
        write(g, tx, ty + tall(1, MIN_PT) - 0.01, tw, tall(nl, MIN_PT), [(t, 1, False) for t in c["lines"]],
              f"Callout {i + 1} lines", pt=MIN_PT, color=INK, floor=MIN_PT, anchor=TOPA)
        sx, sy, sd, _ = STARS[LEADS[i % len(LEADS)]]
        rule(s, sx + sd * 0.6, sy, COX0, y + h / 2, f"Leader {i + 1}", color=BLUE, w=1.0)


def named_list(s, rows):
    """The bottom left list: item, detail, measure and a row of small blocks that repeats the measure."""
    g = group(s, "Item list")
    nx, dx, vx, bx = C1X0 + 0.04, C1X0 + 1.26, C1X0 + 3.12, C1X0 + 3.51
    mid_write(g, nx, BB_Y, NAMEW, HEAD_H, [("Item", 1, False)], "List head item", MIN_PT, NAVY)
    mid_write(g, dx, BB_Y, DETW, HEAD_H, [("Detail", 1, False)], "List head detail", MIN_PT, NAVY)
    rule(g, C1X0, BB_Y + HEAD_H, C1X1, BB_Y + HEAD_H, "List head rule", color=BLUE, w=1.0)
    y0 = BB_Y + HEAD_H
    rh = (BB_B - y0) / len(rows)
    for i, r in enumerate(rows):
        y = y0 + i * rh
        rg = group(s, f"List row {i + 1}")
        mid_write(rg, nx, y, NAMEW, rh, [(r["name"], 1, True)], f"List row {i + 1} name", MIN_PT, NAVY)
        mid_write(rg, dx, y, DETW, rh, [(r["detail"], 1, False)], f"List row {i + 1} detail", MIN_PT, INK)
        mid_write(rg, vx, y, VALW, rh, [(r["value"], 1, False)], f"List row {i + 1} measure", MIN_PT, NAVY, align=RIGHT)
        bw, bg = 0.13, 0.04
        for k in range(min(r["blocks"], 4)):
            named(box(rg, bx + k * (bw + bg), y + rh / 2 - 0.08, bw, 0.16, fill=NAVY), f"List row {i + 1} block {k + 1}")
        if i:
            rule(rg, C1X0, y, C1X1, y, f"List row {i + 1} rule", color=PALE, w=0.75)


def pie(s, label):
    """The hero object: the whole, with one thin slice called out and fanned open into the table band."""
    g = group(s, "Whole pie")
    a0, a1 = -SLICE, SLICE
    tip = [(CX + RR * 0.999 * math.cos(math.radians(a)), CY + RR * 0.999 * math.sin(math.radians(a))) for a in (a0, a1)]
    poly(g, [tip[0], (C3X0, BB_Y), (C3X0, BB_B), tip[1]], PALEST, "Fan to the table", line=PALE, lw=0.75)
    named(box(g, CX - RR, CY - RR, 2 * RR, 2 * RR, fill=NAVY, kind=MSO_SHAPE.OVAL), "Whole pie body")
    poly(g, [(CX, CY)] + arc_pts(CX, CY, RR, a0, a1, 6), PALE, "Called out slice", line=PALE, lw=0.75)
    lw = RR * 1.50
    write(g, CX - RR * 0.86, CY - tall(2, BODY_PT) / 2, lw, tall(2, BODY_PT), [(label, 1, True)], "Whole pie label",
          pt=BODY_PT, color=WHITE, floor=MIN_PT, anchor=MIDDLE, align=CENTER)
    return g


def table(s, t):
    """The wide numbers table, with a pale label band down its left that the fan opens into."""
    g = group(s, "Numbers table")
    rows, cols = t["rows"], t["cols"]
    named(box(g, C3X0, BB_Y, BANDW, BB_B - BB_Y, fill=PALE), "Called out band")
    mid_write(g, C3X0 + 0.06, BB_Y, BANDW - 0.12, HEAD_H, [(t["band_head"], 1, True)], "Band head", MIN_PT, INK)
    y0 = BB_Y + HEAD_H
    rh = (BB_B - y0) / len(rows)
    bh = (BB_B - y0) / len(t["band"])
    for i, b in enumerate(t["band"]):
        mid_write(g, C3X0 + 0.06, y0 + i * bh, BANDW - 0.12, bh, [(b, 1, False)], f"Band label {i + 1}", MIN_PT,
                  INK, align=RIGHT)
    x0 = C3X0 + BANDW
    cw = (C3X1 - x0 - CATW) / (len(cols) - 1)

    def cell_box(j):
        return (x0 + 0.06, CATW - 0.12) if j == 0 else (x0 + CATW + (j - 1) * cw, cw - 0.08)

    for j, c in enumerate(cols):
        cx, w = cell_box(j)
        mid_write(g, cx, BB_Y, w, HEAD_H, [(c, 1, False)], f"Column head {j + 1}", MIN_PT, NAVY,
                  align=LEFT if j == 0 else RIGHT)
    rule(g, x0, y0, C3X1, y0, "Table head rule", color=BLUE, w=1.0)
    for i, r in enumerate(rows):
        y = y0 + i * rh
        rg = group(s, f"Table row {i + 1}")
        if r["total"]:
            named(box(rg, x0, y, C3X1 - x0, rh, fill=PALEST), f"Table row {i + 1} field")
        for j, c in enumerate(r["cells"]):
            cx, w = cell_box(j)
            mid_write(rg, cx, y, w, rh, [(c, 1, bool(r["total"]))], f"Table row {i + 1} cell {j + 1}", MIN_PT,
                      NAVY if r["total"] else INK, align=LEFT if j == 0 else RIGHT)
        if i and not r["total"]:
            rule(rg, x0, y, C3X1, y, f"Table row {i + 1} rule", color=PALE, w=0.75)


def close(s, t):
    g = group(s, "Closing bar")
    named(box(g, L, CL_Y, R_ - L, CL_H, fill=NAVY), "Closing band")
    tb = mid_write(g, L + 0.18, CL_Y, R_ - L - 0.36, CL_H, [(plain(t), 1, False)], "Closing text", H_PT, WHITE,
                   floor=BODY_PT)
    bold_leads(tb, [t])


# ---------------------------------------------------------------- page
def draw(slide, content):
    h = content["heads"]
    head_strip(slide, P1X0, P1X1, TH_Y, h["overview"], "Top head one")
    head_strip(slide, P2X0, P2X1, TH_Y, h["places"], "Top head two")
    head_strip(slide, P3X0, P3X1, TH_Y, h["map"], "Top head three")
    map_key(slide, content["map"])

    bh = (TB_B - TB_Y - 0.14) / 2
    for i, d in enumerate(content["overview"][:2]):
        labelled_block(slide, P1X0, P1X1, TB_Y + i * (bh + 0.14), bh, d, f"Overview block {i + 1}",
                       bar=NAVY if i == 0 else BLUE)
    for i, d in enumerate(content["places"][:2]):
        labelled_block(slide, P2X0, P2X1, TB_Y + i * (bh + 0.14), bh, d, f"Site block {i + 1}", bar=BLUE, edge=False)

    map_panel(slide, content["map"])
    callouts(slide, content["callouts"][:3])

    head_strip(slide, C1X0, C1X1, BH_Y, h["list"], "Bottom head one", right=h["list_right"])
    head_strip(slide, C2X0, C2X1, BH_Y, h["pie"], "Bottom head two")
    head_strip(slide, C3X0, C3X1, BH_Y, h["table"], "Bottom head three")
    named_list(slide, content["rows"][:6])
    pie(slide, content["pie_label"])
    table(slide, content["table"])
    close(slide, content["close"])
    tidy_footer(slide)


if __name__ == "__main__":
    make("zoom_resource_stack", draw, CONTENT, "zoom_resource_stack.pptx", NOTES)
    make("zoom_resource_stack", draw, [ALT, ALT2], "zoom_resource_stack_alt.pptx", NOTES)
    make("zoom_resource_stack", draw, STRESS, "zoom_resource_stack_stress.pptx", NOTES)
