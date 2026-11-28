"""Template: clustered list. Form studied from a professional deck.
Blank template. A navy block names each group, a blue tile with an icon names each cluster, and one quiet band of item rows runs
beside it. Each row has a colour tick for its type, the item, its description and a value.
Edit CONTENT only. draw() takes any number of groups, clusters and items. Duplicate a "Row n" group to add a row by hand."""
from rr_kit import (BLUE, BODY, GUT, HEADING, L, LEFT, MID, MID_A, MSO_SHAPE, NAVY, PAD, PALE, PALEST, R_, RIGHT, WHITE,
                    _width, group, icon, make, named, rr, rule, shape, tx)

D = "Short description goes here, with one further clause of detail on this line"
LINE = "Short line here"


def item(t=0, v="XX%"):
    return (t, "Item name", D, v)


def cluster(i, n, t=0):
    return {"name": "Heading two", "line": LINE, "icon": i, "items": [item((j + t) % 2, ["XX%", "Rs XX Cr", "XXx"][j % 3]) for j in range(n)]}


CONTENT = {
    "tracker": "TEMPLATE TEST",
    "title": "Action title states the finding in one full sentence",
    "source": "Source: add source",
    "columns": ["Heading two", "Heading two", "Heading two", "Heading two", "Value"],
    "types": ["Type one", "Type two"],
    "note": "Short supporting line for reading the list goes here",
    "groups": [
        {"heading": "Heading one", "line": LINE, "clusters": [cluster("layers", 4), cluster("globe", 2, 1), cluster("users", 3), cluster("store", 1)]},
        {"heading": "Heading one", "line": LINE, "clusters": [cluster("wallet", 2, 1), cluster("factory", 2)]},
    ],
}

ALT_A = dict(CONTENT, groups=[
    {"heading": "Heading one", "line": LINE, "clusters": [cluster("layers", 3), cluster("globe", 2, 1)]},
    {"heading": "Heading one", "line": LINE, "clusters": [cluster("users", 3)]},
    {"heading": "Heading one", "line": LINE, "clusters": [cluster("store", 2, 1), cluster("wallet", 1)]},
])
ALT_B = dict(CONTENT, groups=[{"heading": "Heading one", "line": LINE, "clusters": [cluster("layers", 3), cluster("globe", 2), cluster("users", 2, 1)]}])

LONG = (0, "Longer item name goes here", "Longest realistic description goes here, with a clause of detail in full", "Rs 1,250 to 1,500 Cr")
STRESS = dict(CONTENT,
              title="Action title states the finding in one full sentence and runs on to a second line, as a long title will on a real page",
              source="Source: add source, with a longer line that names the data room file, the model tab and the date of the management call",
              note="Longer supporting line for reading the list goes here",
              groups=[{"heading": "Longer heading one", "line": "Longer short line", "clusters": [
                  {"name": "Longer heading two", "line": "Longer short line", "icon": i, "items": [(j % 2,) + LONG[1:] for j in range(n)]}
                  for i, n in k]} for k in ((("layers", 4), ("globe", 3), ("users", 3)), (("store", 3), ("wallet", 2)))])

NOTES = """How to fill this page.
Limits: title 90 characters. Group heading 18. Group line 18. Cluster name 22. Cluster line 22. Item name 28. Description 74, on one line. Value: fixed slot, up to 20 characters, so Rs 1,250 to 1,500 Cr fits at 12 pt.
Add a row: duplicate a Row group, move it down, then stretch the band, tile and block to match. Remove a row the same way.
The colour tick shows the item type, so set it by copying a tick from the key.
Start from: slide 2 of the alt file for 3 groups and 8 clusters of rows; slide 3 of the alt file for 1 group."""

# grid, inches
TOP, HEAD, ROWS_END, KEY_Y, KEY_H = 1.12, 0.36, 6.36, 6.44, 0.32
GROUP_W, CLUSTER_W, ITEM_W, VAL_W = 1.36, 2.1, 2.3, 1.42
GROUP_GAP, CLUSTER_GAP, MIN_H = 0.12, 0.05, 0.56
TICK = [NAVY, MID]


def heights(c):
    clusters = [k for g in c["groups"] for k in g["clusters"]]
    room = ROWS_END - (TOP + HEAD + 0.08) - GROUP_GAP * (len(c["groups"]) - 1) - CLUSTER_GAP * (len(clusters) - len(c["groups"]))
    h = room / sum(len(k["items"]) for k in clusters)
    for _ in range(3):
        fixed = [k for k in clusters if len(k["items"]) * h < MIN_H]
        flex = sum(len(k["items"]) for k in clusters if k not in fixed)
        if flex:
            h = (room - MIN_H * len(fixed)) / flex
    return h


def draw(s, c):
    h = heights(c)
    cx = L + GROUP_W + GUT / 2
    bx = cx + CLUSTER_W + GUT / 2
    ix = bx + PAD + 0.14
    vx = R_ - PAD - VAL_W
    dx = ix + ITEM_W + GUT
    dw = vx - GUT - dx

    # header, on the grid of the rows
    g = group(s, "Header")
    named(rr(g, L, TOP, R_ - L, HEAD, fill=NAVY), "Header band")
    for i, (x, w, a) in enumerate(((L + PAD, GROUP_W, LEFT), (cx + PAD, CLUSTER_W, LEFT), (ix, ITEM_W, LEFT), (dx, dw, LEFT), (vx, VAL_W, RIGHT))):
        tx(g, f"Header {i + 1}", x, TOP, w - 0.1 if i < 2 else w, HEAD, [(c["columns"][i], 1, False)], color=WHITE, align=a)

    y, no = TOP + HEAD + 0.08, 0
    for gi, gr in enumerate(c["groups"]):
        hs = [max(len(k["items"]) * h, MIN_H) for k in gr["clusters"]]
        gh = sum(hs) + CLUSTER_GAP * (len(hs) - 1)
        paras = [(gr["heading"], HEADING / BODY, True)] + ([(gr["line"], 1, False)] if gr.get("line") else [])
        named(rr(s, L, y, GROUP_W, gh, fill=NAVY, paras=paras, pt=BODY, color=WHITE, inset=0.05, floor=11, align=LEFT, anchor=MID_A), f"Block {gi + 1}")
        cy = y
        for ki, k in enumerate(gr["clusters"]):
            role = f"Cluster {gi + 1}.{ki + 1}"
            ch = hs[ki]
            g = group(s, role)
            named(rr(g, cx, cy, CLUSTER_W, ch, fill=BLUE), role + " tile")
            isz = 0.34
            named(icon(g, k["icon"], cx + PAD, cy + ch / 2 - isz / 2, isz, color=WHITE, weight=1.5), role + " icon")
            tx(g, role + " text", cx + PAD + isz + 0.1, cy, CLUSTER_W - 2 * PAD - isz - 0.1, ch, [(k["name"], 1, True), (k["line"], 1, False)], color=WHITE)
            named(rr(s, bx, cy, R_ - bx, ch, fill=PALEST), role + " band")
            named(rr(s, bx, cy, ix + ITEM_W + 0.04 - bx, ch, fill=PALE), role + " item strip")
            rh = ch / len(k["items"])
            for j, (t, name, d, v) in enumerate(k["items"]):
                no += 1
                role2 = f"Row {no}"
                ry = cy + j * rh
                g = group(s, role2)
                if j:
                    rule(g, bx + PAD, ry, R_ - PAD, ry, PALE, 0.75, role2 + " rule")
                named(shape(g, MSO_SHAPE.RECTANGLE, bx + PAD, ry + 0.05, 0.07, rh - 0.1, fill=TICK[t]), role2 + " tick")
                tx(g, role2 + " item", ix, ry - 0.03, ITEM_W, rh + 0.06, [(name, 1, True)])
                tx(g, role2 + " description", dx, ry - 0.03, dw, rh + 0.06, [(d, 1, False)])
                tx(g, role2 + " value", vx, ry - 0.03, VAL_W, rh + 0.06, [(v, 1, True)], align=RIGHT)
            cy += ch + CLUSTER_GAP
        y += gh + GROUP_GAP

    # key
    kx = L
    for i, t in enumerate(c["types"]):
        g = group(s, f"Key item {i + 1}")
        named(shape(g, MSO_SHAPE.RECTANGLE, kx, KEY_Y + 0.05, 0.07, KEY_H - 0.1, fill=TICK[i]), f"Key tick {i + 1}")
        w = _width(t, BODY, False) + 0.08
        tx(g, f"Key text {i + 1}", kx + 0.14, KEY_Y, w, KEY_H, [(t, 1, False)])
        kx += 0.14 + w + 0.26
    tx(s, "Reading line", bx, KEY_Y, R_ - bx, KEY_H, [(c["note"], 1, False)], color=BLUE)


def build():
    make("clustered_list", draw, [CONTENT], "clustered_list.pptx", "Clustered list", NOTES)
    make("clustered_list", draw, [ALT_A, ALT_B], "clustered_list_alt.pptx", "Clustered list", NOTES)
    make("clustered_list", draw, [STRESS], "clustered_list_stress.pptx", "Clustered list", NOTES)
    print("built")


if __name__ == "__main__":
    build()
