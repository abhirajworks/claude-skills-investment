"""Blank design template: a honeycomb of hexagons. One navy centre hexagon holds the core idea; 4 or 6 blue hexagons sit around it,
each with an icon, and each tied by a thin line to its own callout (heading and text) on the left or right. A foot row names who gains.
Form taken from a professional deck (hexagon cluster of foundations), made calmer and richer: one colour for like items, callouts instead of
cramped words inside the hexagons, and the side list moved to a quiet foot row.
All words live in CONTENT; draw() holds layout only. Needs qkit.py in this folder. All editable PowerPoint, no pictures."""
import math

from qkit import (MSO_ANCHOR, MSO_SHAPE, box, BLUE, BODY_PT, BOTTOM, H_PT, INK, L, MIDDLE, MIN_PT, NAVY, PALE, PP_ALIGN, R_, TOP, WHITE,
                  bold_leads, group, make, mark, named, plain, poly, rule, tidy_footer, write)
from kit import lines_needed  # noqa: E402
from dkit import ground

TEXT = "Rules come first | short line on what this foundation covers and who owns it today"


LEADS = iter(["Rules come first", "Data must be clean", "Access is open", "Law keeps pace", "Skills are built", "Firms can scale"])


def cell(head, ic):
    return {"heading": head, "icon": ic, "text": TEXT.replace("Rules come first", next(LEADS, "Rules come first"))}


FOOT = {"lead": "Together, the six | foundations bring gains to:", "items": [{"icon": "trending-up", "text": "The economy, through faster growth and output"},
                                          {"icon": "building-2", "text": "Businesses of every size, small and large"},
                                          {"icon": "users", "text": "People, as workers, buyers and citizens"},
                                          {"icon": "globe", "text": "Society, through the wider gains to all"}]}

CONTENT = {
    "title": "Action title states the finding in one full sentence",
    "source": "Source: add source",
    "centre": {"heading": "Core", "text": "The core idea"},
    "cells": [cell("Security", "shield-check"), cell("Data", "database"), cell("Access", "wifi"),
              cell("Policy", "scale"), cell("Skills", "graduation-cap"), cell("Work", "briefcase")],
    "foot": FOOT,
}

ALT = dict(CONTENT, title="Action title states the finding in one full sentence, and this one runs on to a second line to test the fit",
           cells=[cell("Heading one", "shield-check"), cell("Heading two", "database"), cell("Heading three", "scale"), cell("Heading four", "briefcase")])
ALT2 = dict(CONTENT, cells=CONTENT["cells"], foot=dict(FOOT, items=FOOT["items"][:3]))

LONG = "Lead words | a longer supporting line goes here, to say what this foundation covers, why it must be in place first and who owns it"
STRESS = {
    "title": "Action title states the finding in one full sentence and runs to the very end of the second title line here",
    "source": "Source: add source, with the file, the sheet, the period and the basis of each number set out in one long line across the foot of the page",
    "centre": {"heading": "Longer core", "text": "A longer line on the core idea"},
    "cells": [{"heading": "A longer cell heading", "icon": i, "text": LONG}
              for i in ("shield-check", "database", "wifi", "scale", "graduation-cap", "briefcase")],
    "foot": {"lead": "Together, the six | foundations bring gains to:", "items": [{"icon": i, "text": "Lead words | a longer line on this group of people"}
                                               for i in ("trending-up", "building-2", "users", "globe")]},
}

NOTES = """How to fill this page.
Character limits, spaces included. Title 110. Centre heading 12, centre line 32. Cell heading 22, inside the hexagon. Cell text 120. Foot lead 34. Foot items 50 each.
Each outer hexagon is one group with its icon, its line and its callout, so move or delete it as one piece. Change the icon by picking another from the icon library.
The centre is navy because it is the core idea; all outer hexagons share one blue because they are like items.
To use 4 cells, start from the alt file: slide 2 has 4 cells, slide 3 has 6 cells and 3 foot items. The main file has 6 cells and 4 foot items.
Bold lead words: select the first words of a foot item and bold them."""

R = 0.88                     # hexagon circumradius, inches
GAP = 0.10                   # gap between hexagons
D = math.sqrt(3) * R + GAP   # centre to centre
CX = (L + R_) / 2
FOOT_H = 0.78
CY = TOP + (BOTTOM - FOOT_H - 0.2 - TOP) / 2 - 0.02
HW = math.sqrt(3) / 2 * R    # half width of a hexagon
REACH = D + HW               # cluster half width
LEAD = 0.30                  # every leader has this one length, so all six callouts sit the same distance from their cell
TONE_L = TONE_R = "2A7CAB"   # two light tones for the two halves of the ring, both well clear of the navy centre
CW = 2.90                    # callout text width


def hexagon(cx, cy, r):
    return [(cx + r * math.cos(math.radians(a)), cy + r * math.sin(math.radians(a))) for a in (-90, -30, 30, 90, 150, 210)]


def tall(t, pt, w, bold=False):
    return lines_needed(plain(t), pt, bold, w - 0.04) * pt * 1.2 / 72 + 0.08


# where each outer hexagon sits: angle from the centre, on the page (0 is right, 90 is down)
SPOTS = {6: [-120, -60, 0, 60, 120, 180], 4: [-120, -60, 60, 120]}


def one_cell(s, i, n, c, ang):
    role = f"Cell {i + 1}"
    g = group(s, role)
    hx, hy = CX + D * math.cos(math.radians(ang)), CY + D * math.sin(math.radians(ang))
    poly(g, hexagon(hx, hy, R), TONE_L if math.cos(math.radians(ang)) < 0 else TONE_R, f"{role} hexagon")
    inner = poly(g, hexagon(hx, hy, R - 0.09), TONE_L, f"{role} inner edge", line=WHITE, lw=0.75)   # a white hairline just inside each cell
    inner.fill.background()
    k = 0.40
    mark(g, c["icon"], hx - k / 2, hy - 0.39, k, WHITE, f"{role} icon", 1.6)      # icon and heading centred as one group
    hw = 2 * HW - 0.2
    write(g, hx - hw / 2, hy + 0.09, hw, 0.36, [(c["heading"], 1, False)], f"{role} heading", pt=H_PT, color=WHITE, floor=MIN_PT,
          align=PP_ALIGN.CENTER, anchor=MIDDLE)
    left = math.cos(math.radians(ang)) < 0
    edge = hx - HW if left else hx + HW              # the nearest edge midpoint of this cell
    end = CX - REACH - LEAD if left else CX + REACH + LEAD   # every leader ends on one shared edge per side
    rule(g, edge, hy, end, hy, f"{role} tie line", color=BLUE, w=1.5)
    named(box(g, end - 0.055, hy - 0.055, 0.11, 0.11, fill=BLUE, kind=MSO_SHAPE.OVAL), f"{role} tie dot")
    tx = end - 0.16 - CW if left else end + 0.16
    cw_ = CW
    al = PP_ALIGN.RIGHT if left else PP_ALIGN.LEFT
    bh = tall(c["text"], BODY_PT, cw_) + 0.1
    tb = write(g, tx, hy - 0.16, cw_, bh, [(plain(c["text"]), 1, False)], f"{role} text", color=INK, floor=MIN_PT, align=al)   # first line level with the dot
    bold_leads(tb, [c["text"]])

def centre(s, c):
    g = group(s, "Centre")
    poly(g, hexagon(CX, CY, R), NAVY, "Centre hexagon")
    edge = poly(g, hexagon(CX, CY, R - 0.09), NAVY, "Centre inner edge", line=WHITE, lw=1.5)
    edge.fill.background()
    w = 2 * HW - 0.16
    write(g, CX - w / 2, CY - 0.52, w, 0.58, [(c["heading"], 1, True)], "Centre heading", pt=28, color=WHITE, floor=H_PT,
          anchor=MIDDLE, align=PP_ALIGN.CENTER)
    write(g, CX - w / 2 + 0.1, CY + 0.06, w - 0.2, 0.4, [(c["text"], 1, False)], "Centre text", color=WHITE, floor=MIN_PT, align=PP_ALIGN.CENTER)


def foot(s, f):
    g = group(s, "Foot row")
    y = BOTTOM - FOOT_H
    rule(g, L, y, R_, y, "Foot rule", color=BLUE, w=1.0)
    # the core feeds the foot row: a stem from the centre hexagon down the gap between the two lowest cells to an arrow on the rule
    ny = CY + D * math.sin(math.radians(60)) + R / 2 + 0.26          # inside the open V below the two lowest cells
    rule(g, CX, ny, CX, y, "Foot stem", color=NAVY, w=2.25)
    poly(g, [(CX - 0.15, y), (CX + 0.15, y), (CX, y + 0.15)], NAVY, "Foot notch")   # a notch hung from the rule
    lw = 2.55
    tb = write(g, L, y + 0.1, lw, FOOT_H - 0.1, [(plain(f["lead"]), 1, False)], "Foot lead", pt=H_PT, color=NAVY, floor=MIN_PT, anchor=MIDDLE)
    bold_leads(tb, [f["lead"]])
    items = f["items"]
    n = len(items)
    x0 = L + lw + 0.1
    w = (R_ - x0) / n
    for i, it in enumerate(items):
        gi = group(g, f"Foot item {i + 1}")
        x = x0 + i * w
        k = 0.42
        mark(gi, it["icon"], x, y + 0.1 + (FOOT_H - 0.1 - k) / 2, k, BLUE, f"Foot item {i + 1} icon", 1.5)
        tb = write(gi, x + k + 0.14, y + 0.1, w - k - 0.34, FOOT_H - 0.1, [(plain(it["text"]), 1, False)], f"Foot item {i + 1} text",
                   color=INK, floor=MIN_PT, anchor=MIDDLE)
        bold_leads(tb, [it["text"]])


def draw(slide, content):
    ground(slide)
    cells = content["cells"]
    n = 6 if len(cells) >= 6 else 4
    for i, c in enumerate(cells[:n]):
        one_cell(slide, i, n, c, SPOTS[n][i])
    centre(slide, content["centre"])
    foot(slide, content["foot"])
    tidy_footer(slide)


if __name__ == "__main__":
    make("s7_d5p18", draw, CONTENT, "s7_d5p18.pptx", NOTES)
    make("s7_d5p18", draw, [ALT, ALT2], "s7_d5p18_alt.pptx", NOTES)
    make("s7_d5p18", draw, STRESS, "s7_d5p18_stress.pptx", NOTES)

