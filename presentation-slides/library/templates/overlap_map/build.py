"""Template: coloured labels with points, an arrow, then areas that overlap on two axes. Form studied from a professional deck.
Blank template. Each item has a tile in its own colour, so the tile and its area read as one. Areas are see through, so an overlap
reads deeper. A white pill names the overlap. A block arrow joins the list to the map.
Edit CONTENT only. Each area takes its left, right, top and bottom on the axes, from 0 to 1. draw() takes 2 to 4 items."""
from rr_kit import (PALE, BLUE, BODY, GUT, HEADING, HERO, INK, L, MID, MSO_SHAPE, NAVY, PAD, PALEST, R_, RIGHT, CENTER, TOP_A, WHITE,
                    _width, alpha, box, bullets, group, icon, lead_bold, make, named, rr, rule, tx, vtext)

PT = "Lead phrase: short supporting point goes here, with one further clause of detail"
PTS = [PT, PT, PT]


def it(i, hero, area, points=PTS):
    return {"heading": "Heading one", "line": "Short line here", "hero": hero, "label": "Short label", "icon": i, "points": points, "area": area}


CONTENT = {
    "tracker": "TEMPLATE TEST",
    "title": "Action title states the finding in one full sentence",
    "source": "Source: add source",
    "left": "Heading one states what each item does",
    "right": "Heading one states where the items overlap",
    "x": {"name": "Heading two: first axis", "ticks": ["Low", "Medium", "High"]},
    "y": {"name": "Heading two: second axis", "ticks": ["Low", "Medium", "High"]},   # bottom to top
    "items": [it("layers", "XX%", (0.08, 0.56, 0.2, 0.76)), it("users", "XXx", (0.36, 0.96, 0.05, 0.94)), it("globe", "XX%", (0.44, 0.92, 0.2, 0.84))],
    "overlaps": [{"text": "Overlap: short label", "at": (0.46, 0.5)}],
    "note": "Short supporting line for reading the map goes here",
}
ALT_A = dict(CONTENT, items=[it("layers", "XX%", (0.08, 0.6, 0.15, 0.8)), it("users", "XXx", (0.42, 0.94, 0.08, 0.92))],
             overlaps=[{"text": "Overlap: short label", "at": (0.51, 0.5)}])
ALT_B = dict(CONTENT, items=[it("layers", "XX%", (0.06, 0.46, 0.5, 0.92), PTS[:2]), it("users", "XXx", (0.34, 0.72, 0.28, 0.76), PTS[:2]), it("globe", "XX%", (0.58, 0.96, 0.46, 0.94), PTS[:2]), it("store", "XXx", (0.56, 0.94, 0.05, 0.4), PTS[:2])],
             overlaps=[{"text": "Overlap: label", "at": (0.4, 0.62)}])

LP = "Longer lead phrase: longest realistic point goes here, with a further clause of detail"
STRESS = dict(CONTENT,
              title="Action title states the finding in one full sentence and runs on to a second line, as a long title will on a real page",
              source="Source: add source, with a longer line that names the data room file, the model tab and the date of the management call",
              left="Longer heading one states what each item does", right="Longer heading one states where the items overlap",
              x={"name": "Longer heading two: the first axis, in full", "ticks": ["1 to 3 years", "4 to 6 years", "7 to 10 years"]},
              y={"name": "Longer heading two: the second axis", "ticks": ["Close to core", "Adjacent", "Completely new"]},
              items=[dict(i, heading="Longer heading", line="Longer short line", hero=h, label="Longer label", points=[LP, LP, LP]) for i, h in zip(CONTENT["items"], ("12.5%", "Rs 1,250 to 1,500 Cr", "Rs 1,250 Cr"))],
              overlaps=[{"text": "Overlap: longer short label", "at": (0.46, 0.5)}])

NOTES = """How to fill this page.
Limits: title 90 characters. Heading over each side 54. Item heading 16. Item line 18. Item number: up to 5 characters prints at 32 pt; a range such as Rs 1,250 to 1,500 Cr prints at 12 pt on two lines in the same box. Number label 14. Each point 84, on two lines. Axis name 44. Tick 16. Overlap pill 30.
Areas: set left, right, bottom and top from 0 to 1 in CONTENT. In PowerPoint, drag the area, then move its tag to its top left corner.
Each area takes the colour of its tile, so colour here means the item, not a rank.
Start from: slide 2 of the alt file for 2 items; slide 3 of the alt file for 4 items."""

# grid, inches
TOP, STATE_H, ROWS_END, KEY_Y, KEY_H = 1.12, 0.42, 6.36, 6.44, 0.32
LEFT_W, ARROW_W, TILE_W, NUM_W = 5.9, 0.46, 1.5, 1.04
AXIS_W, TICK_H, NAME_H = 0.3, 0.28, 0.28
ROW_GAP = 0.1
COLOURS = [NAVY, BLUE, MID, "004568"]


def statement(s, role, x, w, t):
    g = group(s, role)
    tx(g, role + " text", x, TOP - 0.03, w, STATE_H + 0.02, [(t, 1, True)], pt=HEADING, floor=BODY)
    rule(g, x, TOP + STATE_H, x + w, TOP + STATE_H, NAVY, 2, role + " rule")


def item(s, k, i, x, y, w, h, fill):
    role = f"Item {i + 1}"
    g = group(s, role)
    named(rr(g, x + TILE_W - 0.2, y, w - TILE_W + 0.2, h, fill=PALE), role + " band")
    named(rr(g, x, y, TILE_W, h, fill=fill), role + " tile")
    isz = 0.32
    named(icon(g, k["icon"], x + PAD, y + 0.1, isz, color=WHITE, weight=1.5), role + " icon")
    tx(g, role + " heading", x + PAD, y + 0.1 + isz + 0.02, TILE_W - PAD - 0.06, h - isz - 0.16, [(k["heading"], HEADING / BODY, True), (k["line"], 1, False)], color=WHITE, anchor=TOP_A)
    px = x + TILE_W + GUT
    nx = x + w - PAD - NUM_W
    tb = tx(g, role + " points", px, y + 0.03, nx - GUT - px, h - 0.06, [(p, 1, False) for p in k["points"]])
    lead_bold(tb)
    bullets(tb)
    pt = HERO if _width(k["hero"], HERO, True) + 0.06 <= NUM_W else BODY
    nh = 0.62 if pt == HERO else 0.46
    ny = y + h / 2 - (nh + 0.2) / 2
    tx(g, role + " number", nx, ny, NUM_W, nh, [(k["hero"], 1, True)], pt=pt, color=INK, floor=pt, align=RIGHT)
    tx(g, role + " label", nx, ny + nh - 0.06, NUM_W, 0.28, [(k["label"], 1, False)], align=RIGHT)


def draw(s, c):
    items = c["items"]
    statement(s, "Left statement", L, LEFT_W, c["left"])
    mx = L + LEFT_W + ARROW_W
    statement(s, "Right statement", mx, R_ - mx, c["right"])
    y0 = TOP + STATE_H + 0.1
    h = (ROWS_END - y0 - ROW_GAP * (len(items) - 1)) / len(items)
    for i, k in enumerate(items):
        item(s, k, i, L, y0 + i * (h + ROW_GAP), LEFT_W, h, COLOURS[i])
    named(box(s, L + LEFT_W + 0.05, (y0 + ROWS_END) / 2 - 0.3, ARROW_W - 0.1, 0.6, fill=BLUE, kind=MSO_SHAPE.RIGHT_ARROW), "Link arrow")

    # map
    px, pw = mx + AXIS_W + 0.32, R_ - mx - AXIS_W - 0.32
    py, ph = y0, ROWS_END - y0 - TICK_H - NAME_H
    g = group(s, "Axes")
    named(rr(g, px, py, pw, ph, r=0.04, fill=PALEST), "Map field")
    for i in (1, 2):
        rule(g, px + pw * i / 3, py, px + pw * i / 3, py + ph, WHITE, 1, f"Grid column {i}")
        rule(g, px, py + ph * i / 3, px + pw, py + ph * i / 3, WHITE, 1, f"Grid row {i}")
    for i, t in enumerate(c["x"]["ticks"]):
        tx(g, f"X tick {i + 1}", px + pw * i / 3, py + ph, pw / 3, TICK_H, [(t, 1, False)], align=CENTER)
    tx(g, "X axis name", px, py + ph + TICK_H - 0.02, pw, NAME_H + 0.02, [(c["x"]["name"], 1, False)], align=CENTER)
    for i, t in enumerate(c["y"]["ticks"]):
        vtext(g, f"Y tick {i + 1}", mx + AXIS_W + 0.02, py + ph * (2 - i) / 3, 0.26, ph / 3, t, INK, bold=False)
    vtext(g, "Y axis name", mx, py, AXIS_W, ph, c["y"]["name"], INK, bold=False)

    for i, k in enumerate(items):
        a0, a1, b0, b1 = k["area"]
        role = f"Area {i + 1}"
        g = group(s, role)
        x, w = px + pw * a0, pw * (a1 - a0)
        y, h2 = py + ph * (1 - b1), ph * (b1 - b0)
        col = COLOURS[i]
        alpha(named(rr(g, x, y, w, h2, r=0.06, fill=col, line=col, lw=2), role + " shape"), 28)
    # tags go on last, so no area covers a name
    for i, k in enumerate(items):
        a0, a1, b0, b1 = k["area"]
        t = k["heading"]
        w = min(_width(t, BODY, True) + 0.16, pw * (a1 - a0))
        named(rr(s, px + pw * a0, py + ph * (1 - b1), w, 0.28, r=0.06, fill=COLOURS[i], paras=[(t, 1, True)], pt=BODY, color=WHITE, inset=0.02, floor=BODY), f"Area {i + 1} tag")
    for j, o in enumerate(c.get("overlaps", [])):
        w = _width(o["text"], BODY, False) + 0.2
        ox, oy = o["at"]
        tb = named(rr(s, px + pw * ox - w / 2, py + ph * (1 - oy) - 0.15, w, 0.3, r=0.15, fill=WHITE, paras=[(o["text"], 1, False)], pt=BODY, color=INK, inset=0.02, floor=BODY), f"Overlap {j + 1} pill")
        lead_bold(tb)

    tx(s, "Reading line", L, KEY_Y, R_ - L, KEY_H, [(c["note"], 1, False)], color=BLUE)


def build():
    make("overlap_map", draw, [CONTENT], "overlap_map.pptx", "Overlap map", NOTES)
    make("overlap_map", draw, [ALT_A, ALT_B], "overlap_map_alt.pptx", "Overlap map", NOTES)
    make("overlap_map", draw, [STRESS], "overlap_map_stress.pptx", "Overlap map", NOTES)
    print("built")


if __name__ == "__main__":
    build()
