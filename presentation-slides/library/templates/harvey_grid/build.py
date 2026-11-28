"""Template: option cards joined by a bracket into a grid of quarter filled balls. Form studied from a professional deck.
Blank template. Each option is a filled card with an icon and points. A brace gathers the cards into the grid. Each row runs on
as one band: a ball and its value under every column, then a takeaway in the option's colour. Balls are native pie shapes.
Edit CONTENT only. draw() takes any number of options and columns. To change a ball, change its number in CONTENT, or drag the
pie's yellow handle in PowerPoint."""
from rr_kit import (BLUE, BODY, CENTER, GUT, HEADING, HERO, INK, L, MSO_SHAPE, NAVY, PAD, PALE, PALEST, R_, TOP_A, WHITE, LEFT,
                    _width, box, bullets, group, icon, make, named, rr, shape, tx)

LONG = "Short supporting line goes here"
PT = "Short supporting point goes here, in one line"
COLS = [{"name": "Heading two", "line": "Short line"} for _ in range(6)]


def option(i, balls, hero="XX%", points=3):
    return {"heading": "Heading one", "icon": i, "points": [PT] * points, "balls": balls, "values": ["XX%"] * len(balls),
            "hero": hero, "label": "Short label", "note": LONG}


CONTENT = {
    "tracker": "TEMPLATE TEST",
    "title": "Action title states the finding in one full sentence",
    "source": "Source: add source",
    "left": {"heading": "Heading one", "line": "Short line here"},
    "side": {"heading": "Heading two", "line": "Short line here"},
    "columns": COLS,
    "options": [option("wallet", [2, 4, 1, 2, 3, 2]), option("users", [3, 1, 3, 2, 2, 3], "XXx"), option("flask-conical", [2, 0, 2, 1, 1, 1])],
    "levels": ["None", "Low", "Medium", "High", "Full"],
    "note": "Short supporting line for reading the balls goes here",
}

ALT = dict(CONTENT, columns=[{"name": "Heading two", "line": "Short line"} for _ in range(4)],
           options=[option(i, b, points=2) for i, b in (("wallet", [4, 3, 2, 1]), ("users", [1, 2, 3, 4]), ("flask-conical", [0, 1, 2, 3]), ("globe", [3, 3, 1, 0]))])

LONGP = "Longest realistic supporting point goes here, with a further clause of detail"
STRESS = dict(CONTENT,
              title="Action title states the finding in one full sentence and runs on to a second line, as a long title will on a real page",
              source="Source: add source, with a longer line that names the data room file, the model tab and the date of the management call",
              left={"heading": "Longer heading one", "line": "Longer short line here"},
              side={"heading": "Longer heading two", "line": "Longer short line here"},
              columns=[{"name": "Heading", "line": "Short line"} for _ in range(7)],
              options=[dict(option(i, b, "Rs 1,250 to 1,500 Cr" if k == 1 else "12.5%", points=2), heading="Longer heading one for this option", points=[LONGP, LONGP], values=["12.5%"] * 7, label="Longer label", note="Longer supporting line")
                       for k, (i, b) in enumerate((("wallet", [4, 3, 2, 1, 0, 1, 2]), ("users", [1, 2, 3, 4, 3, 2, 1]), ("flask-conical", [0, 1, 2, 3, 4, 3, 2])))])

ALT2 = dict(CONTENT, columns=[{"name": "Heading two", "line": "Short line"} for _ in range(5)],
            options=[option(i, b) for i, b in (("wallet", [4, 3, 2, 1, 2]), ("users", [1, 2, 3, 4, 1]))])

NOTES = """How to fill this page.
Limits: title 90 characters. Option heading 34. Each point 46. Column name 12. Column line 12. Value under a ball 8. Takeaway number: up to 4 characters prints at 32 pt; a range such as Rs 1,250 to 1,500 Cr prints at 16 pt on two lines in the same box. Number label 14. Takeaway line 34.
Balls: set 0 to 4 quarters in CONTENT, or in PowerPoint drag the yellow handle on the pie, or copy a ball from the key.
Add an option or column: rebuild from CONTENT, or start from the alt file. Each row is one group. The cards and the brace are one group.
Start from: slide 2 of the alt file for 4 options and 4 columns; slide 3 of the alt file for 2 options and 5 columns."""

# grid, inches
TOP, HEAD, ROWS_END, KEY_Y, KEY_H = 1.12, 0.54, 6.36, 6.44, 0.32
CARD_W, SIDE_W, BRACE_W = 3.56, 2.44, 0.26
ROW_GAP = 0.1
BALL = 0.66
NUM_W = 1.1


def ball(s, role, cx, cy, d, q, color=NAVY):
    """q quarters filled, clockwise from twelve o'clock."""
    g = group(s, role)
    x, y = cx - d / 2, cy - d / 2
    named(shape(g, MSO_SHAPE.OVAL, x, y, d, d, fill=color if q >= 4 else WHITE, line=color, lw=1.5), role + " ring")
    if 0 < q < 4:
        p = named(shape(g, MSO_SHAPE.PIE, x, y, d, d, fill=color), role + " fill")
        p.adjustments[0] = 162.0                       # start: twelve o'clock, 16200000 in the file
        p.adjustments[1] = {1: 0.0, 2: 54.0, 3: 108.0}[q]
    return g


def card(s, o, i, x, y, w, h, fill):
    role = f"Option {i + 1}"
    g = group(s, role)
    named(rr(g, x, y, w, h, fill=fill), role + " card")
    isz = 0.36
    top = y + 0.09
    named(icon(g, o["icon"], x + PAD, top, isz, color=WHITE, weight=1.5), role + " icon")
    tx(g, role + " heading", x + PAD + isz + 0.1, top - 0.02, w - 2 * PAD - isz - 0.1, isz + 0.06, [(o["heading"], 1, True)], pt=HEADING, color=WHITE, floor=BODY)
    ty = top + isz + 0.05
    bullets(tx(g, role + " points", x + PAD, ty, w - 2 * PAD, y + h - 0.05 - ty, [(p, 1, False) for p in o["points"]], color=WHITE, anchor=TOP_A))
    return g


def takeaway(s, o, i, x, y, w, h, fill):
    """The number box is a fixed slot: a range prints at 16 pt on two lines in the same box."""
    role = f"Takeaway {i + 1}"
    g = group(s, role)
    named(rr(g, x, y, w, h, fill=fill), role + " panel")
    pt = HERO if h >= 0.9 and _width(o["hero"], HERO, True) + 0.06 <= NUM_W else HEADING
    nh = 0.62
    ny = y + h / 2 - (nh + 0.2) / 2
    tx(g, role + " number", x + PAD, ny, NUM_W, nh, [(o["hero"], 1, True)], pt=pt, color=INK, floor=pt)
    tx(g, role + " label", x + PAD, ny + nh - 0.08, NUM_W, 0.28, [(o["label"], 1, False)], color=INK)
    tx(g, role + " line", x + PAD + NUM_W + 0.08, y + 0.03, w - 2 * PAD - NUM_W - 0.08, h - 0.06, [(o["note"], 1, False)], color=INK)


def draw(s, c):
    cols, opts, levels = c["columns"], c["options"], c["levels"]
    n, m = len(cols), len(opts)
    bx = L + CARD_W + BRACE_W + 0.08 + 0.08       # band left
    sx = R_ - SIDE_W
    be = sx - GUT                                 # band right
    cw = (be - bx - 2 * PAD) / n
    xs = [bx + PAD + i * cw for i in range(n)]
    y0 = TOP + HEAD + 0.1
    h = (ROWS_END - y0 - ROW_GAP * (m - 1)) / m
    d = min(BALL, h - 0.46)
    fills = [NAVY] * m                            # like items, one navy

    # header line
    k = c["left"]
    tx(s, "Option heading", L, TOP - 0.02, CARD_W, HEAD + 0.04, [(k["heading"], 1, True), (k["line"], 1, False)])
    g = group(s, "Column headers")
    named(rr(g, bx, TOP, be - bx, HEAD, fill=NAVY), "Column header band")
    for i, a in enumerate(cols):
        tx(g, f"Column {i + 1} name", xs[i] + 0.02, TOP - 0.02, cw - 0.04, HEAD + 0.04, [(a["name"], 1, False)] + ([(a["line"], 1, False)] if a.get("line") else []), color=WHITE, align=CENTER)
    k = c["side"]
    named(rr(s, sx, TOP, SIDE_W, HEAD, fill=PALE, paras=[(k["heading"], 1, True), (k["line"], 1, False)], pt=BODY, color=INK, inset=PAD - 0.03, floor=11, align=LEFT), "Takeaway header")

    # cards and the brace move as one
    opt = group(s, "Options and brace")
    for i, o in enumerate(opts):
        y = y0 + i * (h + ROW_GAP)
        card(opt, o, i, L, y, CARD_W, h, fills[i])
    br = named(shape(opt, MSO_SHAPE.RIGHT_BRACE, L + CARD_W + 0.08, y0, BRACE_W, ROWS_END - y0, line=BLUE, lw=2.25), "Join brace")
    br.adjustments[0] = 0.5

    for i, o in enumerate(opts):
        y = y0 + i * (h + ROW_GAP)
        role = f"Row {i + 1}"
        g = group(s, role)
        named(rr(g, bx, y, be - bx, h, fill=PALEST), role + " band")
        for j in range(1, n, 2):              # column stripes guide the eye down
            named(rr(g, xs[j], y, cw, h, r=0.03, fill=PALE), f"{role} stripe {j + 1}")
        vals = o.get("values") or []
        gapv = 0.24 if vals else 0
        cy = y + h / 2 - gapv / 2
        for j, q in enumerate(o["balls"]):
            ball(g, f"{role} ball {j + 1}", xs[j] + cw / 2, cy, d, q)
            if vals:
                tx(g, f"{role} value {j + 1}", xs[j], cy + d / 2 + 0.01, cw, 0.28, [(vals[j], 1, False)], align=CENTER)
        takeaway(s, o, i, sx, y, SIDE_W, h, PALE)

    # key: the five balls, then the reading line
    kx = L
    size = 0.26
    for q, t in enumerate(levels):
        g = group(s, f"Key item {q + 1}")
        ball(g, f"Key ball {q + 1}", kx + size / 2, KEY_Y + KEY_H / 2, size, q)
        w = _width(t, BODY, False) + 0.08
        tx(g, f"Key text {q + 1}", kx + size + 0.07, KEY_Y, w, KEY_H, [(t, 1, False)])
        kx += size + 0.07 + w + 0.24
    tx(s, "Reading line", kx + 0.1, KEY_Y, R_ - kx - 0.1, KEY_H, [(c["note"], 1, False)], color=BLUE)


def build():
    make("harvey_grid", draw, [CONTENT], "harvey_grid.pptx", "Harvey grid", NOTES)
    make("harvey_grid", draw, [ALT, ALT2], "harvey_grid_alt.pptx", "Harvey grid", NOTES)
    make("harvey_grid", draw, [STRESS], "harvey_grid_stress.pptx", "Harvey grid", NOTES)
    print("built")


if __name__ == "__main__":
    build()
