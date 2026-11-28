"""Template: two line diagrams with an arrow between, then a benefits column. Form studied from a professional deck.
Blank template. A pale From panel and a navy To panel each hold a heading, points and the same line diagram, so the one change reads
at a glance: in To, gate discs sit on the links. A block arrow joins them. A blue column lists the benefits with a large number.
Edit CONTENT only. draw() takes 2 to 5 nodes a layer and 3 to 6 benefits. Each diagram is one group."""
from rr_kit import (PALEST, BLUE, BODY, GUT, HEADING, HERO, INK, L, MID_A, MSO_SHAPE, NAVY, PAD, PALE, R_, RIGHT, TOP_A, WHITE,
                    _width, box, bullets, group, icon, lead_bold, make, named, poly, rr, rule, shape, tx)

LINE = "Short supporting line goes here, with one further clause that runs on to a second line"
PT = "Lead phrase: short supporting point goes here"
BEN = {"lead": "Lead phrase", "line": "Short supporting line goes here, on two lines of the column", "icon": "shield-check"}


def diagram(n, gates):
    return {"outer": "Heading two", "top": ["database"] * n, "bottom": ["laptop"] * n, "gates": gates, "gate": "eye", "end": "monitor",
            "labels": {"top": "Top layer", "bottom": "Second layer", "edge": "Edge gate", "end": "Outside", "inner": "Inner gate"}}


CONTENT = {
    "tracker": "TEMPLATE TEST",
    "title": "Action title states the finding in one full sentence",
    "source": "Source: add source",
    "statement": "Heading one states the change from one model to the other, in one line",
    "from": {"heading": "From: heading two", "line": LINE, "points": [PT], "diagram": diagram(3, [])},
    "to": {"heading": "To: heading two", "line": LINE, "points": [PT, PT], "diagram": diagram(3, [0, 1, 2])},
    "benefits": {"heading": "Benefits", "hero": "XX%", "label": "Short label", "icon": "award",
                 "items": [dict(BEN, icon=i) for i in ("shield-check", "wallet", "eye", "users")]},
    "key": {"line": "Node", "gate": "Gate on a link"},
    "note": "Short supporting line for reading the two diagrams goes here",
}
ALT_A = dict(CONTENT, **{"from": dict(CONTENT["from"], diagram=diagram(4, [])), "to": dict(CONTENT["to"], diagram=diagram(4, [1, 2]))},
             benefits=dict(CONTENT["benefits"], items=[dict(BEN, icon=i, line="Short supporting line goes here") for i in ("shield-check", "wallet", "eye", "users", "globe", "rocket")]))
ALT_B = dict(CONTENT, **{"from": dict(CONTENT["from"], diagram=diagram(2, [])), "to": dict(CONTENT["to"], diagram=diagram(2, [0, 1]))},
             benefits=dict(CONTENT["benefits"], items=[dict(BEN, icon=i) for i in ("shield-check", "wallet", "eye")]))

LP = "Longer lead phrase: longest realistic supporting point goes here, in full"
LL = "Longest realistic supporting line goes here, with one further clause on a second line"
STRESS = dict(CONTENT,
              title="Action title states the finding in one full sentence and runs on to a second line, as a long title will on a real page",
              source="Source: add source, with a longer line that names the data room file, the model tab and the date of the management call",
              statement="Longer heading one states the change from one model to the other",
              **{"from": dict(CONTENT["from"], heading="From: longer heading two here", line=LL, points=[LP]),
                 "to": dict(CONTENT["to"], heading="To: longer heading two here", line=LL, points=[LP, LP])},
              benefits=dict(CONTENT["benefits"], hero="Rs 1,250 to 1,500 Cr", label="Longer label", items=[dict(BEN, icon=i, lead="Longer lead phrase goes here", line="Longest realistic line goes here, on two lines at most") for i in ("shield-check", "wallet", "eye", "users")]),
              note="Longer supporting line for reading the two diagrams")

NOTES = """How to fill this page.
Limits: title 90 characters. Statement 74. Panel heading 30. Panel line 90, on two lines. Each point 76. Layer label 14. Benefit lead 30. Benefit line 58, on two lines. Benefit number: up to 8 characters prints at 32 pt; a range such as Rs 1,250 to 1,500 Cr prints at 16 pt on two lines in the same box. Number label 14.
Change the diagram in CONTENT: nodes per layer, and which links carry a gate. By hand, ungroup the diagram, copy a disc and its link. Keep From and To alike except for the change.
Add a benefit: duplicate a Benefit group and close the spacing.
Start from: slide 2 of the alt file for 4 nodes and 6 benefits; slide 3 of the alt file for 2 nodes and 3 benefits."""

# grid, inches
TOP, STATE_H, ROWS_END, KEY_Y, KEY_H = 1.12, 0.42, 6.36, 6.44, 0.32
FROM_W, TO_W, ARROW_W = 4.2, 4.5, 0.46
NUM_W = 1.26
DIAGRAM_H = 3.0
LABEL_W = 1.02
NODE, GATE = 0.36, 0.28


def disc(g, role, cx, cy, d, fill, name, mark, line=None):
    named(shape(g, MSO_SHAPE.OVAL, cx - d / 2, cy - d / 2, d, d, fill=fill, line=line, lw=1.25), role + " disc")
    p = d * 0.2
    named(icon(g, name, cx - d / 2 + p, cy - d / 2 + p, d - 2 * p, color=mark, weight=1.5), role + " glyph")


def draw_diagram(s, d, role, x, y, w, h, ink, node, mark, gate, gate_mark):
    """Roof outline with two layers joined by a bus, a gate on the boundary, and an outside node below."""
    g = group(s, role)
    dw = w - LABEL_W - 0.08
    n = len(d["top"])
    roof, yb = 0.5, y + h - 0.66
    poly(g, [(x, y + roof), (x + dw / 2, y), (x + dw, y + roof), (x + dw, yb), (x, yb)], role + " boundary", line=ink, lw=1.25)
    tx(g, role + " boundary name", x + dw + 0.08, y + 0.1, LABEL_W, 0.3, [(d["outer"], 1, False)], color=ink)
    xs = [x + dw * (i + 0.5) / n for i in range(n)]
    c1, c2 = y + 0.62, yb - 0.3
    bus = c2 - 0.32
    mx = x + dw / 2
    for i, cx in enumerate(xs):
        rule(g, cx, c1, cx, c2, ink, 1, f"{role} link {i + 1}")
    rule(g, xs[0], bus, xs[-1], bus, ink, 1, role + " bus")
    rule(g, mx, bus, mx, y + h - 0.2, ink, 1, role + " trunk")
    for i, cx in enumerate(xs):
        disc(g, f"{role} top node {i + 1}", cx, c1, NODE, node, d["top"][i], mark)
        disc(g, f"{role} second node {i + 1}", cx, c2, NODE, node, d["bottom"][i], mark)
    gy = (c1 + bus) / 2 + 0.02
    for i in d["gates"]:
        disc(g, f"{role} inner gate {i + 1}", xs[i], gy, GATE, gate, d["gate"], gate_mark)
    disc(g, role + " edge gate", mx, yb, GATE, gate, d["gate"], gate_mark)
    disc(g, role + " outside node", mx, y + h - 0.2, NODE, node, d["end"], mark)
    lx = x + dw + 0.08
    lab = d["labels"]
    rows = [(c1, lab["top"]), (c2, lab["bottom"]), (yb, lab["edge"]), (y + h - 0.2, lab["end"])]
    if d["gates"]:
        rows.insert(1, (gy, lab["inner"]))
    for i, (ly, t) in enumerate(rows):
        tx(g, f"{role} label {i + 1}", lx, ly - 0.15, LABEL_W, 0.3, [(t, 1, False)], color=ink)


def panel(s, p, role, x, y, w, h, fill, ink, node, mark, gate, gate_mark):
    named(rr(s, x, y, w, h, fill=fill), role + " panel")
    g = group(s, role + " text")
    tx(g, role + " heading", x + PAD, y + 0.06, w - 2 * PAD, 0.34, [(p["heading"], 1, True)], pt=HEADING, color=ink, floor=BODY)
    top = y + 0.4
    tx(g, role + " line", x + PAD, top, w - 2 * PAD, 0.5, [(p["line"], 1, False)], color=ink, anchor=TOP_A)
    ph = h - 0.4 - 0.5 - DIAGRAM_H - 0.1
    tb = tx(g, role + " points", x + PAD, top + 0.5, w - 2 * PAD, ph, [(t, 1, False) for t in p["points"]], color=ink, anchor=TOP_A)
    lead_bold(tb)
    bullets(tb)
    draw_diagram(s, p["diagram"], role + " diagram", x + PAD, y + h - DIAGRAM_H - 0.08, w - 2 * PAD, DIAGRAM_H, ink, node, mark, gate, gate_mark)


def draw(s, c):
    g = group(s, "Statement")
    tx(g, "Statement text", L, TOP - 0.03, R_ - L, STATE_H + 0.02, [(c["statement"], 1, True)], pt=HEADING, floor=BODY)
    rule(g, L, TOP + STATE_H, R_, TOP + STATE_H, NAVY, 2, "Statement rule")
    y = TOP + STATE_H + 0.1
    h = ROWS_END - y
    panel(s, c["from"], "From", L, y, FROM_W, h, PALEST, INK, NAVY, WHITE, WHITE, NAVY)
    tox = L + FROM_W + ARROW_W
    panel(s, c["to"], "To", tox, y, TO_W, h, PALE, INK, NAVY, WHITE, WHITE, NAVY)
    named(box(s, L + FROM_W + 0.05, y + h / 2 - 0.3, ARROW_W - 0.1, 0.6, fill=BLUE, kind=MSO_SHAPE.RIGHT_ARROW), "Link arrow")

    # benefits
    b = c["benefits"]
    bx = tox + TO_W + GUT
    bw = R_ - bx
    g = group(s, "Benefits header")
    named(rr(g, bx, y, bw, h, fill=BLUE), "Benefits panel")
    isz = 0.36
    head = 0.86
    named(icon(g, b["icon"], bx + PAD, y + head / 2 - isz / 2, isz, color=WHITE, weight=1.5), "Benefits icon")
    tx(g, "Benefits heading", bx + PAD + isz + 0.08, y + 0.06, bw - 2 * PAD - isz - 0.08 - NUM_W, head - 0.12, [(b["heading"], 1, True)], pt=HEADING, color=WHITE, floor=BODY)
    pt = HERO if _width(b["hero"], HERO, True) + 0.06 <= NUM_W else HEADING
    tx(g, "Benefits number", bx + bw - PAD - NUM_W, y + 0.02, NUM_W, 0.62, [(b["hero"], 1, True)], pt=pt, color=WHITE, floor=pt, align=RIGHT)
    tx(g, "Benefits label", bx + bw - PAD - NUM_W, y + 0.56, NUM_W, 0.28, [(b["label"], 1, False)], color=WHITE, align=RIGHT)
    rule(g, bx + PAD, y + head, bx + bw - PAD, y + head, WHITE, 0.75, "Benefits rule")
    items = b["items"]
    ih = (h - head - 0.1) / len(items)
    for i, k in enumerate(items):
        role = f"Benefit {i + 1}"
        g = group(s, role)
        iy = y + head + 0.05 + i * ih
        named(icon(g, k["icon"], bx + PAD, iy + ih / 2 - 0.15, 0.3, color=WHITE, weight=1.5), role + " icon")
        tx(g, role + " text", bx + PAD + 0.38, iy - 0.02, bw - 2 * PAD - 0.38, ih + 0.04, [(k["lead"], 1, True), (k["line"], 1, False)], color=WHITE)

    # key and reading line
    k = c["key"]
    g = group(s, "Key")
    cy = KEY_Y + KEY_H / 2
    named(shape(g, MSO_SHAPE.OVAL, L, cy - 0.1, 0.2, 0.2, fill=NAVY), "Key node")
    w = _width(k["line"], BODY, False) + 0.08
    tx(g, "Key node text", L + 0.26, KEY_Y, w, KEY_H, [(k["line"], 1, False)])
    gx = L + 0.26 + w + 0.26
    named(shape(g, MSO_SHAPE.OVAL, gx, cy - 0.1, 0.2, 0.2, fill=WHITE, line=NAVY, lw=1.5), "Key gate")
    w = _width(k["gate"], BODY, False) + 0.08
    tx(g, "Key gate text", gx + 0.26, KEY_Y, w, KEY_H, [(k["gate"], 1, False)])
    tx(s, "Reading line", tox, KEY_Y, R_ - tox, KEY_H, [(c["note"], 1, False)], color=BLUE)


def build():
    make("before_after", draw, [CONTENT], "before_after.pptx", "Before after", NOTES)
    make("before_after", draw, [ALT_A, ALT_B], "before_after_alt.pptx", "Before after", NOTES)
    make("before_after", draw, [STRESS], "before_after_stress.pptx", "Before after", NOTES)
    print("built")


if __name__ == "__main__":
    build()
