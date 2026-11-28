"""Template: two stacked flows with a reading beside each and a note column. Form studied from a professional deck.
Blank template. Nodes are filled tiles on a column grid, so links run only through the clear gaps and never cross a label. Each link
carries a label pill. Navy marks a node that stays, blue one that is new in the second flow. A blue reading sits level with each flow,
and a navy note column closes the page.
Edit CONTENT only. Nodes take a column and a row, so draw() takes any shape of flow. Each flow is one group."""
from rr_kit import (PALE, BLUE, BODY, GUT, HEADING, HERO, INK, L, LEFT, MSO_LINE_DASH, NAVY, PAD, PALEST, R_, RIGHT, TOP_A, WHITE,
                    _width, group, icon, lead_bold, make, named, rr, rule, tx)

N = lambda col, row, i, kind=0, name="Heading two", line="Short line": {"col": col, "row": row, "icon": i, "kind": kind, "name": name, "line": line}  # noqa: E731
READ = "Lead phrase: short supporting line goes here, stating what this flow means, in about two or three lines of text"
NOTE = "Lead phrase: short supporting line goes here, with one further clause of detail, and a second sentence that says what follows from it"

CONTENT = {
    "tracker": "TEMPLATE TEST",
    "title": "Action title states the finding in one full sentence",
    "source": "Source: add source",
    "flows": [
        {"heading": "From: heading one states the first flow", "hero": "XX%", "label": "Short label", "reading": READ,
         "nodes": [N(0, 0, "database"), N(1, 0, "server"), N(2, 0, "users")],
         "links": [(0, 1, "Link label", True), (1, 2, "Link label", False)]},
        {"heading": "To: heading one states the second flow", "hero": "XXx", "label": "Short label", "reading": READ,
         "nodes": [N(0, 1, "database"), N(1, 0, "radio-tower", 1), N(1, 1, "server"), N(1, 2, "truck", 1), N(2, 1, "users")],
         "links": [(0, 1, "Link label", True), (0, 2, "Link label", True), (0, 3, "Link label", True), (1, 4, "Link label", False), (2, 4, "Link label", False), (3, 4, "Link label", False)]},
    ],
    "note": {"heading": "Heading two", "icon": "lightbulb", "points": [NOTE, NOTE, NOTE]},
    "key": {"kinds": ["Stays", "New"], "solid": "Direct link", "dash": "Indirect link"},
    "closing": "Short supporting line for reading the two flows",
}

ALT_A = dict(CONTENT, flows=[
    dict(CONTENT["flows"][0], nodes=[N(0, 0, "database"), N(1, 0, "server"), N(2, 0, "layers"), N(3, 0, "users")],
         links=[(0, 1, "Label", True), (1, 2, "Label", False), (2, 3, "Label", False)]),
    dict(CONTENT["flows"][1], nodes=[N(0, 0, "database"), N(1, 0, "radio-tower", 1), N(2, 0, "server"), N(3, 0, "users"), N(1, 1, "truck", 1), N(2, 1, "globe", 1)],
         links=[(0, 1, "Label", True), (1, 2, "Label", False), (2, 3, "Label", False), (0, 4, "Label", True), (4, 5, "Label", True), (5, 3, "Label", False)]),
])
ALT_B = dict(CONTENT, flows=[
    dict(CONTENT["flows"][0], nodes=[N(0, 0, "database"), N(1, 0, "users")], links=[(0, 1, "Link label", False)]),
    dict(CONTENT["flows"][1], nodes=[N(0, 0, "database"), N(0, 1, "server", 1), N(1, 0, "users"), N(1, 1, "truck", 1)],
         links=[(0, 2, "Link label", False), (1, 2, "Link label", True), (1, 3, "Link label", False)]),
], note=dict(CONTENT["note"], points=[NOTE, NOTE]))

LREAD = "Lead phrase: longest realistic supporting line goes here, stating what this flow means, in three lines"
STRESS = dict(CONTENT,
              title="Action title states the finding in one full sentence and runs on to a second line, as a long title will on a real page",
              source="Source: add source, with a longer line that names the data room file, the model tab and the date of the management call",
              flows=[dict(f, heading=f["heading"].replace("heading one states", "longer heading one states in full"), reading=LREAD, hero=h, label="Longer label",
                          nodes=[dict(n, name="Longer heading", line="Longer line") for n in f["nodes"]],
                          links=[(a, b, "Longer label", d) for a, b, _, d in f["links"]])
                     for f, h in zip(CONTENT["flows"], ("12.5%", "Rs 1,250 to 1,500 Cr"))],
              note=dict(CONTENT["note"], heading="Longer heading two", points=[NOTE + ", at full length", NOTE, NOTE]))

NOTES = """How to fill this page.
Limits: title 90 characters. Flow heading 56. Node name 14. Node line 12. Link label 12. Reading number: up to 5 characters prints at 32 pt; a range such as Rs 1,250 to 1,500 Cr prints at 16 pt on two lines in the same box. Number label 14. Reading 100, on three lines. Note heading 22. Each note 150.
Nodes sit on a grid: give each a column and a row in CONTENT. Links run from one tile edge to the next tile edge, so keep a link to neighbouring columns or to the next tile in a row.
Navy is a node that stays and blue a new node. A dashed link is indirect.
Start from: slide 2 of the alt file for 4 columns; slide 3 of the alt file for 2 columns."""

# grid, inches
TOP, ROWS_END, KEY_Y, KEY_H = 1.12, 6.36, 6.44, 0.32
NOTE_W, READ_W, FLOW_HEAD = 2.7, 2.2, 0.38
NODE_W, NODE_H, ROW_GAP = 1.42, 0.5, 0.14
NUM_W = 1.1
FILL = [NAVY, BLUE]


def flow(s, f, i, x, y, w, h):
    """Panel with heading, tiles and links, then the reading in its own blue block, level with the flow."""
    role = f"Flow {i + 1}"
    named(rr(s, x, y, w, h, fill=PALE if i else PALEST), role + " panel")
    fw = w - READ_W
    t = tx(s, role + " heading", x + PAD, y + 0.03, fw - 2 * PAD, FLOW_HEAD - 0.02, [(f["heading"], 1, False)], pt=HEADING, floor=BODY)
    lead_bold(t)
    g = group(s, role + " diagram")
    cols = max(n["col"] for n in f["nodes"]) + 1
    rows = max(n["row"] for n in f["nodes"]) + 1
    ax, aw = x + PAD, fw - 2 * PAD - GUT
    ay = y + FLOW_HEAD + 0.03
    ah = h - FLOW_HEAD - 0.1
    gap = (aw - cols * NODE_W) / max(1, cols - 1)
    rp = min(ah / rows, NODE_H + ROW_GAP)
    y0 = ay + (ah - rp * rows) / 2 + (rp - NODE_H) / 2

    def pos(n):
        return ax + n["col"] * (NODE_W + gap), y0 + n["row"] * rp

    # links first, so tiles and pills sit on top
    pills = []
    for j, (a, b, label, dash) in enumerate(f["links"]):
        (x1, y1), (x2, y2) = pos(f["nodes"][a]), pos(f["nodes"][b])
        same_col = x1 == x2
        p1 = (x1 + NODE_W / 2, y1 + NODE_H) if same_col else (x1 + NODE_W, y1 + NODE_H / 2)
        p2 = (x2 + NODE_W / 2, y2) if same_col else (x2, y2 + NODE_H / 2)
        c = rule(g, p1[0], p1[1], p2[0], p2[1], BLUE, 1.5, f"{role} link {j + 1}")
        if dash:
            c.line.dash_style = MSO_LINE_DASH.DASH
        pills.append(((p1[0] + p2[0]) / 2, (p1[1] + p2[1]) / 2, label, j))
    for n, k in enumerate(f["nodes"]):
        nx, ny = pos(k)
        fill = FILL[k["kind"]]
        r = f"{role} node {n + 1}"
        named(rr(g, nx, ny, NODE_W, NODE_H, fill=fill), r + " tile")
        named(icon(g, k["icon"], nx + 0.08, ny + NODE_H / 2 - 0.15, 0.3, color=WHITE, weight=1.5), r + " icon")
        tx(g, r + " text", nx + 0.44, ny - 0.03, NODE_W - 0.48, NODE_H + 0.06, [(k["name"], 1, True), (k["line"], 1, False)], color=WHITE)
    for cx, cy, label, j in pills:
        w2 = _width(label, BODY, False) + 0.14
        named(rr(g, cx - w2 / 2, cy - 0.12, w2, 0.24, r=0.12, fill=WHITE, paras=[(label, 1, False)], pt=BODY, color=INK, inset=0.0, floor=BODY), f"{role} link {j + 1} label")

    # reading, level with the flow
    rx = x + fw
    g = group(s, role + " reading")
    named(rr(g, rx, y, READ_W, h, fill=BLUE), role + " reading panel")
    pt = HERO if _width(f["hero"], HERO, True) + 0.06 <= NUM_W else HEADING
    ny = y + 0.03
    tx(g, role + " number", rx + PAD, ny, NUM_W, 0.62, [(f["hero"], 1, True)], pt=pt, color=WHITE, floor=pt)
    tx(g, role + " label", rx + PAD + NUM_W + 0.06, ny, READ_W - 2 * PAD - NUM_W - 0.06, 0.62, [(f["label"], 1, False)], color=WHITE)
    tb = tx(g, role + " reading text", rx + PAD, ny + 0.62, READ_W - 2 * PAD, h - 0.7, [(f["reading"], 1, False)], color=WHITE, anchor=TOP_A)
    lead_bold(tb)


def draw(s, c):
    nx = R_ - NOTE_W
    w = nx - GUT - L
    rows = [max(n["row"] for n in f["nodes"]) + 1 for f in c["flows"]]
    room = ROWS_END - TOP - GUT * (len(rows) - 1)
    hs = [max(1.62, FLOW_HEAD + 0.2 + r * (NODE_H + ROW_GAP)) for r in rows]
    extra = room - sum(hs)
    hs = [v + extra / len(hs) for v in hs]
    y = TOP
    for i, f in enumerate(c["flows"]):
        flow(s, f, i, L, y, w, hs[i])
        y += hs[i] + GUT

    # note column
    n = c["note"]
    g = group(s, "Note")
    h = ROWS_END - TOP
    named(rr(g, nx, TOP, NOTE_W, h, fill=PALE), "Note panel")
    named(icon(g, n["icon"], nx + PAD, TOP + 0.1, 0.34, color=INK, weight=1.5), "Note icon")
    tx(g, "Note heading", nx + PAD + 0.42, TOP + 0.08, NOTE_W - 2 * PAD - 0.42, 0.38, [(n["heading"], 1, True)], pt=HEADING, color=INK, floor=BODY)
    rule(g, nx + PAD, TOP + 0.54, nx + NOTE_W - PAD, TOP + 0.54, NAVY, 0.75, "Note rule")
    ph = (h - 0.62) / len(n["points"])
    for i, p in enumerate(n["points"]):
        tb = tx(g, f"Note {i + 1}", nx + PAD, TOP + 0.6 + i * ph, NOTE_W - 2 * PAD, ph - 0.02, [(p, 1, False)], color=INK, anchor=TOP_A)
        lead_bold(tb)

    # key
    k = c["key"]
    kx = L
    for i, t in enumerate(k["kinds"]):
        g = group(s, f"Key tile {i + 1}")
        named(rr(g, kx, KEY_Y + 0.05, 0.36, KEY_H - 0.1, r=0.05, fill=FILL[i]), f"Key swatch {i + 1}")
        w2 = _width(t, BODY, False) + 0.08
        tx(g, f"Key text {i + 1}", kx + 0.42, KEY_Y, w2, KEY_H, [(t, 1, False)])
        kx += 0.42 + w2 + 0.22
    for j, (t, dash) in enumerate(((k["solid"], False), (k["dash"], True))):
        g = group(s, f"Key link {j + 1}")
        c2 = rule(g, kx, KEY_Y + KEY_H / 2, kx + 0.42, KEY_Y + KEY_H / 2, BLUE, 1.5, f"Key link line {j + 1}")
        if dash:
            c2.line.dash_style = MSO_LINE_DASH.DASH
        w2 = _width(t, BODY, False) + 0.08
        tx(g, f"Key link text {j + 1}", kx + 0.48, KEY_Y, w2, KEY_H, [(t, 1, False)])
        kx += 0.48 + w2 + 0.22
    tx(s, "Reading line", nx - 2.2, KEY_Y, R_ - nx + 2.2, KEY_H, [(c["closing"], 1, False)], color=BLUE, align=RIGHT)


def build():
    make("network_from_to", draw, [CONTENT], "network_from_to.pptx", "Network from to", NOTES)
    make("network_from_to", draw, [ALT_A, ALT_B], "network_from_to_alt.pptx", "Network from to", NOTES)
    make("network_from_to", draw, [STRESS], "network_from_to_stress.pptx", "Network from to", NOTES)
    print("built")


if __name__ == "__main__":
    build()
