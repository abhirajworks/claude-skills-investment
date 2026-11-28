"""Template: three growing stages over lanes of cards. Form studied from a professional deck.
Blank template. Stage arrows rise left to right and hold the stage number; the plant mark grows with them. Lanes run down
the side. Cards sit at the foot of each lane, so a stage with more cards rises like a stair. Each card ends in its value.
Edit CONTENT only. draw() takes any number of stages, lanes and cards. To add a card by hand, duplicate its group."""
from rr_kit import (PALE, RIGHT, TOP_A, BLUE, BODY, GUT, HEADING, HERO, INK, L, LEFT, MID, MSO_SHAPE, NAVY, PAD, PALEST, R_, WHITE,
                    _width, box, group, icon, make, named, rgb, rr, tx)

S = "Short supporting line"
LANE_NOTE = "Short supporting lines go here for the reading of this lane. A second sentence states what the stair shows, and why the cards rise to the right."

CARD = lambda v: {"name": "Heading two", "line": "Short supporting line here", "value": v}  # noqa: E731

SHORT = lambda v: {"name": "Heading two", "line": "Short line here", "value": v}  # noqa: E731

CONTENT = {
    "tracker": "TEMPLATE TEST",
    "title": "Action title states the finding in one full sentence",
    "source": "Source: add source",
    "corner": {"heading": "Heading one", "line": "Short line here"},
    "stages": [  # weakest first. height grows with position
        {"heading": "Heading one", "line": "Short line here", "hero": "XX%", "label": "Short label", "icon": "sprout"},
        {"heading": "Heading one", "line": "Short line here", "hero": "XX%", "label": "Short label", "icon": "tree-deciduous"},
        {"heading": "Heading one", "line": "Short line here", "hero": "XXx", "label": "Short label", "icon": "trees"},
    ],
    "lanes": [  # cards: one list per stage
        {"heading": "Heading one", "line": "Short line here", "note": LANE_NOTE, "cards": [[CARD("XX%")], [CARD("Rs XX Cr"), CARD("XX%")], [CARD("XXx"), CARD("XXx"), CARD("XX%")]]},
        {"heading": "Heading one", "line": "Short line here", "note": LANE_NOTE, "cards": [[CARD("XX%")], [CARD("XXx"), CARD("XX%"), CARD("XX%")], [CARD("XXx"), CARD("XX%")]]},
    ],
    "key": {"value": "XX", "text": "Value on each card: add measure, year"},
    "note": "Short supporting line goes here, for the reading of the stages as a whole",
}

ALT = {
    "tracker": "TEMPLATE TEST",
    "title": "Action title states the finding in one full sentence",
    "source": "Source: add source",
    "corner": {"heading": "Heading one", "line": "Short line here"},
    "stages": [{"heading": "Heading one", "line": "Short line here", "hero": "XX%", "label": "Short label", "icon": i} for i in ("sprout", "leaf", "tree-deciduous", "trees")],
    "lanes": [{"heading": "Heading one", "line": "Short line here", "cards": [[SHORT("XX%")] * a, [SHORT("XXx")] * b, [SHORT("XX%")] * c, [SHORT("Rs XX Cr")] * d]}
              for a, b, c, d in ((1, 1, 2, 2), (0, 1, 1, 2), (1, 2, 1, 2))],
    "key": {"value": "XX", "text": "Value on each card: add measure"},
    "note": "Short supporting line goes here",
}

LONG = {"name": "Longer heading two", "line": "Longer supporting line", "value": "Rs 1,250 to 1,500 Cr"}
MEDIUM = {"name": "Longer heading two", "line": "Longer supporting line", "value": "12.5%"}
STRESS = {
    "tracker": "TEMPLATE TEST",
    "title": "Action title states the finding in one full sentence and runs on to a second line, as a long title will on a real page",
    "source": "Source: add source, with a longer line that names the data room file, the model tab and the date of the management call",
    "corner": {"heading": "Longer heading one", "line": "Longer short line for the stages"},
    "stages": [{"heading": "Longer heading one", "line": "Longer short line for this stage", "hero": h, "label": "Longer label", "icon": i}
               for h, i in (("12.5%", "sprout"), ("Rs 1,250 to 1,500 Cr", "tree-deciduous"), ("12.5%", "trees"))],
    "lanes": [{"heading": "Longer heading one", "line": "Longer short line here", "cards": [[LONG], [LONG, MEDIUM], [LONG, MEDIUM, LONG]]},
              {"heading": "Longer heading one", "line": "Longer short line here", "cards": [[MEDIUM, LONG], [LONG, MEDIUM, LONG], [MEDIUM, LONG]]}],
    "key": {"value": "XX", "text": "Value on each card: add measure, year"},
    "note": "Longest realistic supporting line goes here, for the reading of the stages as a whole",
}

NOTES = """How to fill this page.
Limits: title 90 characters. Stage heading 22, on two lines. Stage line 30. Stage number: up to 4 characters prints at 32 pt; a range such as Rs 1,250 to 1,500 Cr prints at 16 pt on two lines in the same box. Stage label 14. Lane heading 18. Lane line 18. Card heading 30. Card line 34. Lane note 150, in the room above the first stage. Card value: up to 10 characters prints at 16 pt; a range prints at 12 pt in the same box.
Add a card: duplicate a card group and stack it on the one below. Cards stand on the foot of the lane, so the stage with the most cards rises highest. Remove a card by deleting its group and moving the others down.
Stage colour deepens with growth, so keep stages in order.
Start from: slide 2 of the alt file for 4 stages and 3 lanes; slide 3 of the alt file for 2 stages and 2 lanes."""

ALT2 = dict(ALT, stages=[CONTENT["stages"][0], CONTENT["stages"][2]],
            lanes=[{"heading": "Heading one", "line": "Short line here", "cards": [[CARD("XX%")] * a, [CARD("XXx")] * b]} for a, b in ((1, 3), (2, 3))])

# grid, inches
TOP, ROWS_END, KEY_Y, KEY_H = 1.12, 6.36, 6.44, 0.32
LANE_W = 1.4
NUM_W, NUM_H, VAL_W = 1.12, 0.62, 1.4       # number boxes are fixed slots, not sized from the placeholder
STAGE_H0, STAGE_H1 = 0.92, 1.42       # first and last stage height
TIP = 0.2                             # depth of the arrow point
LANE_GAP, CARD_GAP = 0.14, 0.07


def ramp(n):
    """Stage colours deepen with growth."""
    return {1: [NAVY], 2: [BLUE, NAVY]}.get(n) or [MID] * (n - 2) + [BLUE, NAVY]


def stage_block(s, st, i, x, w, bottom, h, fill, isz, stacked):
    """Plant, heading and line, then the number, all on one base line across the stages. The number box is a fixed slot:
    a range prints at 16 pt on two lines in the same box. stacked: with many stages the number sits under the line."""
    role = f"Stage {i + 1}"
    g = group(s, role)
    sh = named(box(g, x, bottom - h, w, h, fill=fill, kind=MSO_SHAPE.PENTAGON), role + " arrow")
    sh.adjustments[0] = min(0.5, TIP / min(w, h))
    named(icon(g, st["icon"], x + PAD, bottom - isz - PAD + 0.02, isz, color=WHITE, weight=1.75), role + " plant")
    left = x + PAD + isz + 0.1
    right = x + w - TIP - 0.04
    if stacked:
        tb = tx(g, role + " text", left, bottom - STAGE_H0 + 0.03, right - left, STAGE_H0 - 0.06, [(st["heading"], HEADING / BODY, True), (st["line"], 1, False), (st["hero"], HEADING / BODY, True)], color=WHITE)
        p = tb.text_frame.paragraphs[-1]
        r = p.add_run()
        r.text = "  " + st["label"]
        r.font.name, r.font.size, r.font.bold = p.runs[0].font.name, tb.text_frame.paragraphs[1].runs[0].font.size, False
        r.font.color.rgb = rgb(WHITE)
        return
    base = bottom - 0.84
    tx(g, role + " text", left, base, right - left - NUM_W - 0.08, 0.76, [(st["heading"], HEADING / BODY, True), (st["line"], 1, False)], color=WHITE)
    pt = HERO if _width(st["hero"], HERO, True) + 0.06 <= NUM_W else HEADING
    tx(g, role + " number", right - NUM_W, base - 0.04, NUM_W, NUM_H, [(st["hero"], 1, True)], pt=pt, color=WHITE, floor=pt, align=RIGHT)
    tx(g, role + " label", right - NUM_W, base + NUM_H - 0.13, NUM_W, 0.28, [(st["label"], 1, False)], color=WHITE, align=RIGHT)


def card(s, c, role, x, y, w, h, fill, value_pt):
    """Heading, line and a value slot, on the card's own fill."""
    g = group(s, role)
    named(rr(g, x, y, w, h, fill=fill), role + " fill")
    vw = min(VAL_W, w * 0.36)
    tx(g, role + " text", x + PAD, y - 0.02, w - 2 * PAD - vw - 0.08, h + 0.04, [(c["name"], 1, True), (c["line"], 1, False)], color=INK)
    tx(g, role + " value", x + w - PAD - vw, y - 0.02, vw, h + 0.04, [(c["value"], 1, True)], pt=value_pt, color=INK, floor=value_pt, align=RIGHT)


def draw(s, c):
    stages, lanes = c["stages"], c["lanes"]
    n = len(stages)
    x0 = L + LANE_W + GUT + PAD
    cw = (R_ - PAD - x0 - GUT * (n - 1)) / n
    xs = [x0 + i * (cw + GUT) for i in range(n)]
    fills = ramp(n)
    bottom = TOP + STAGE_H1

    # stair of stage arrows. The plant mark grows with the stage
    big = 0.86 if n <= 3 else 0.8
    stacked = cw + PAD - TIP - 0.04 - PAD - big - 0.1 - NUM_W - 0.08 < 1.16
    for i, st in enumerate(stages):
        t = i / max(1, n - 1)
        h = STAGE_H0 + (STAGE_H1 - STAGE_H0) * t
        stage_block(s, st, i, xs[i], cw + PAD - (0.04 if i < n - 1 else 0), bottom, h, fills[i], 0.5 + (big - 0.5) * t, stacked)

    # what the stages measure, resting on the same base line
    cn = c["corner"]
    tx(s, "Page heading", L, TOP, LANE_W + PAD, STAGE_H1, [(cn["heading"], HEADING / BODY, True), (cn["line"], 1, False)])

    # lanes share the card height. Cards stand on the foot of the lane
    rows = [max(max(len(k) for k in ln["cards"]), 1) for ln in lanes]
    y0 = bottom + 0.1
    room = ROWS_END - y0 - LANE_GAP * (len(lanes) - 1) - 2 * 0.07 * len(lanes) - CARD_GAP * sum(r - 1 for r in rows)
    ch = room / sum(rows)
    every = [k for ln in lanes for col in ln["cards"] for k in col]
    value_pt = HEADING if all(_width(k["value"], HEADING, True) + 0.04 <= min(VAL_W, cw * 0.36) for k in every) else BODY
    y = y0
    for li, ln in enumerate(lanes):
        lh = rows[li] * ch + (rows[li] - 1) * CARD_GAP + 0.14
        named(rr(s, x0 - PAD, y, R_ - x0 + PAD, lh, fill=PALEST), f"Lane {li + 1} band")
        paras = [(ln["heading"], HEADING / BODY, True), (ln["line"], 1, False)]
        named(rr(s, L, y, LANE_W, lh, fill=NAVY, paras=paras, pt=BODY, color=WHITE, inset=0.05, floor=11, align=LEFT), f"Lane {li + 1} block")
        for i, col in enumerate(ln["cards"]):
            for j, k in enumerate(reversed(col)):
                cy = y + lh - 0.07 - ch - j * (ch + CARD_GAP)
                card(s, k, f"Lane {li + 1} stage {i + 1} card {len(col) - j}", xs[i], cy, cw, ch, PALE, value_pt)
        free = rows[li] - len(ln["cards"][0])
        if ln.get("note") and free >= 2:         # the room above the first stage holds the lane's reading
            tx(s, f"Lane {li + 1} note", xs[0], y + 0.07, cw, free * (ch + CARD_GAP) - 0.1, [(ln["note"], 1, False)], anchor=TOP_A)
        y += lh + LANE_GAP

    # key, then the reading line on the second column edge
    k = c["key"]
    g = group(s, "Key")
    named(rr(g, L, KEY_Y, 0.5, KEY_H, r=0.07, fill=NAVY, paras=[(k["value"], 1, False)], pt=BODY, color=WHITE, inset=0.0, floor=11), "Key sample")
    nx = xs[min(1, n - 1)]
    tx(g, "Key text", L + 0.58, KEY_Y, nx - L - 0.58 - GUT, KEY_H, [(k["text"], 1, False)])
    tx(s, "Reading line", nx, KEY_Y, R_ - nx, KEY_H, [(c["note"], 1, False)], color=BLUE)


def build():
    make("stage_lanes", draw, [CONTENT], "stage_lanes.pptx", "Stage lanes", NOTES)
    make("stage_lanes", draw, [ALT, ALT2], "stage_lanes_alt.pptx", "Stage lanes", NOTES)
    make("stage_lanes", draw, [STRESS], "stage_lanes_stress.pptx", "Stage lanes", NOTES)
    print("built")


if __name__ == "__main__":
    build()
