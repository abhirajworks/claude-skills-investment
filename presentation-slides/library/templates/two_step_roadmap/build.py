"""Two step roadmap: two numbered steps on the left lead through a soft pointer to proof and a shift shown on two glass rings. The lower half
holds a supplier roadmap table, a row of other names and a share ring. One idea: how it works on the left, what it leads to on the right.
Takes 2 steps with 2 facts each, 2 proof rows, 2 to 4 suppliers over 3 to 5 years and 3 to 7 other names."""
import os
import sys

sys.path[:0] = [os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "..", "tool", "kits")]
from av_models import *

CONTENT = {
    "title": "Oat Drinks  |  From the Field to the Carton (2/2)", "sub": "Milling is quick, so the filling line decides how much a plant can sell", "no": 9, "report": "Food production  |  Report name",
    "source": "Sources: Company reports, trade press  |  (1) The table shows the best selling model in each year, (2) Firms that sell parts and not full lines, (3) They run at a higher heat. Sample figures.",
    "steps": [("wheat", "Oat\nMilling", "Oats are washed, milled and mixed with warm water until the starch turns into a light sugar", [("90 Minutes", "From dry oats to\nthe finished drink"), ("One Kilo", "Of oats is enough for\neight full cartons")]),
              ("milk", "Carton\nFilling", "The drink is heated for four seconds, cooled and filled. One line fills 9,000 cartons in an hour", [("22 Hours", "Usual working time\nof a line in one day"), ("Two Sizes", "Can run on one line\nafter a short stop")])],
    "proof": [("Plant A", "Filled 96 million cartons last year with two lines and 60 people"), ("Plant B", "Buys its oats from 140 farms within 60 km, and sells the wet grain back to them as animal feed")],
    "band": "Cold cartons will take over from cartons on the shelf", "band_note": "(Share of cartons sold, by type)",
    "rings": [("2025", 72, 28), ("2029", 45, 55)], "keys": ("Shelf", "Cold"),
    "table_head": "Main makers of filling lines and their models^^(1)^^", "years": ["Maker", "2025", "2026", "2027E", "2028E", "2029E"],
    "table": [("Vendor A", "Line 20, Line 24", "Line 24 Plus", "Line 30", "Line 30, Line 36", "Line 36 Plus"), ("Vendor B", "Duo, Duo Max", "Duo Max", "Trio, Trio Max", "Trio Max", "Not named"), ("Vendor C", "City 4, City 6", "City 6", "City 8", "City 12", "Not named")],
    "others_head": "Other firms that sell\nparts of a line^^(2)^^",
    "others": [("Maker D", "(Paper\nRolls)"), ("Maker E", "(Pumps)"), ("Maker F", "(Heat\nPlates)"), ("Maker G", "(Caps)"), ("Maker H", "(Labels)"), ("Maker I", "(Cooling)"), ("Maker J", "(Robots)")],
    "share_head": "Share of sales", "share_note": "(by number of filling lines sold in 2026)", "share_line": "2026E sales: 620 to 660 filling lines", "shares": [("Vendor A", 81), ("Vendor B", 12), ("Vendor C", 7)],
    "share_foot": "[Note: Lines for cow's milk are built in another way^^(3)^^ and are not part of the numbers above]"}
ALT = dict(CONTENT, title="Two makers and four years give a lighter lower half", years=CONTENT["years"][:5], table=[r[:5] for r in CONTENT["table"][:2]], others=CONTENT["others"][:4], shares=[("Vendor A", 64), ("Vendor B", 36)])
STRESS = dict(CONTENT, title="Four makers and long model names keep the table and rings clear",
              table=CONTENT["table"] + [("Vendor D", "Family Line 100", "Family Line 120", "Family Line 150", "Family Line 180", "Family Line 200")], shares=[("Vendor A", 62), ("Vendor B", 19), ("Vendor C", 12), ("Vendor D", 7)])
NOTES = "Two steps: icon, two line name, a sentence of up to 105 letters, two facts. Two proof rows, up to 95 letters. Two rings: label, first and second share. Table: 2 to 4 suppliers, 3 to 5 years, model names up to 17 letters. 3 to 7 other names. Shares must add to 100, the first is the largest."


def draw(s, c):
    glowpage(s, c, c["no"])
    # the two steps
    for k, (y, (icn, name, text, facts)) in enumerate(zip((142, 313), c["steps"])):
        box(s, 45, y, 664, y + 48, fill="FFFFFF", line=EDGE, lw=1.25, name="Step box")
        box(s, 71, y, 218, y + 48, fill=ALONG, ang=12, name="Step name panel")
        rich(s, 45, y, 71, y + 48, str(k + 1), 13.5, "1F5CA8", True, "c", "m", name="Step number")
        ic(s, icn, 101, y + 24, 31, WHITE, 1.15)
        rich(s, 130, y, 216, y + 48, name, 13, WHITE, anchor="m", gap=.95, name="Step name")
        rich(s, 229, y + 1, 657, y + 47, text, 12, INK, anchor="m", gap=.97, name="Step words")
        for m, (h, t) in zip((225, 507), facts):
            rich(s, m - 130, y + 66, m + 130, y + 90, h, 13.5, "1B2430", True, "c", "m", name="Fact head")
            fade_line(ln(s, m - 118, y + 92, m + 118, y + 92, "3E4B5C", 1.25, name="Fact rule"), [(0, "8FAED2", 0), (50, "26303C", 100), (100, "8FAED2", 0)])
            rich(s, m - 130, y + 97, m + 130, y + 134, t, 11.5, "3A424C", align="c", gap=.97, name="Fact words")
    pointer(s, 690, 194, 322, 24)
    # proof rows
    for y, (name, t) in zip((142, 199), c["proof"]):
        box(s, 740, y, 1362, y + 48, fill="FFFFFF", alpha=80, line=EDGE, lw=1.25, name="Proof box")
        box(s, 740, y, 850, y + 48, fill=ALONG, ang=12, name="Proof plate panel")
        box(s, 746.5, y + 6.5, 843.5, y + 41.5, fill="FFFFFF", name="Proof plate")
        mark(s, 795, y + 24, name, 0 if y < 150 else 4, 21, 12.5, room=(90, 30))
        rich(s, 858, y + 1, 1356, y + 47, t, 12, INK, anchor="m", gap=.97, name="Proof words")
    # the shift
    box(s, 740, 268, 1362, 298, fill=ALONG, ang=0, name="Shift head")
    rich(s, 745, 268, 1357, 298, c["band"], 14, WHITE, True, "c", "m", name="Shift head text")
    rich(s, 740, 301, 1000, 317, c["band_note"], 10, INK, italic=True, anchor="m", name="Shift note")
    for cx, (lab, a, b) in zip((931, 1152), c["rings"]):
        glass_donut(s, cx, 380, 48.5, 21, [(a, True), (b, False)], lab, 11.5)
        q = 82 + 360 * a / (a + b) / 2                                            # the middle of the first slice
        for v, q in ((a, math.radians(min(max(q, 162), 215))), (b, math.radians(min(max(q + 180, 328), 382)))):
            x, y = cx + 70 * math.cos(q), 380 + 60 * math.sin(q)
            rich(s, x - 24, y - 10, x + 24, y + 10, f"{v}%", 11.5, INK, align="c", anchor="m", name="Ring share")
    pointer(s, 1031, 340, 404, 20)
    for y, t, f in zip((363, 390), c["keys"], (MID, "BCCADF")):
        box(s, 1273, y - 5, 1283, y + 5, fill=f, name="Ring key")
        rich(s, 1293, y - 11, 1362, y + 11, t, 12.5, INK, italic=True, anchor="m", name="Ring key text")
    # supplier table
    x0, x1 = 39, 878
    section(s, x0, x1, 492, c["table_head"], 14.5)
    n = len(c["years"])
    X = [x0, 144] + [144 + (x1 - 144) * (k + 1) / (n - 1) for k in range(n - 1)]
    rows_ = len(c["table"])
    y0, y1, foot = 493, 521, 626
    rh = (foot - y1) / rows_
    for a, b, t in zip(X, X[1:], c["years"]):
        rich(s, a, y0 + 2, b, y1, t, 13, "1F3F75", True, "c", "m", name="Table year")
    last = y1 + rh * rows_
    for x in X[1:-1]:
        ln(s, x, y0 + 5, x, last, "9AA0A8", .75, dash="dash", name="Table rule")
    pt = 12 if n < 7 else 11
    for r, row in enumerate(c["table"]):
        y = y1 + r * rh
        ln(s, x0, y, x1, y, "9AA0A8", .75, dash="dash", name="Table rule")
        mark(s, (X[0] + X[1]) / 2, y + rh / 2, row[0], [7, 1, 3, 2][r], min(20, rh - 8), 12, tone=["2F6FB3", "0B2A4A", "159083", "74797F"][r], room=(90, rh - 8))
        for a, b, t in zip(X[1:], X[2:], row[1:]):
            rich(s, a + 2, y, b - 2, y + rh, t, pt, "2A313A" if t != "Not named" else GREY, align="c", anchor="m", name="Table words")
    # other names
    box(s, x0, 640, x1 + 1, 703, fill="FFFFFF", alpha=70, line="2F5C97", lw=1.0, name="Others box")
    ln(s, 250, 640, 250, 703, "2F5C97", 1.0, name="Others divider")
    rich(s, x0 + 4, 641, 246, 702, c["others_head"], 13, LEAD, True, "c", "m", gap=.95, name="Others head")
    m = len(c["others"])
    cw = (x1 - 254) / m
    for k, (name, t) in enumerate(c["others"]):
        cx = 254 + cw * (k + .5)
        mark(s, cx, 654, name, k + 4, 17, 11, room=(cw - 12, 26))
        rich(s, cx - cw / 2 + 1, 666, cx + cw / 2 - 1, 699, t, 10, INK, align="c", anchor="m", gap=.92, name="Others words")
    # the share ring
    section(s, 995, 1362, 492, c["share_head"], 14.5)
    rich(s, 998, 496, 1360, 515, c["share_note"], 10.5, INK, italic=True, anchor="m", name="Share note")
    rich(s, 995, 526, 1362, 550, c["share_line"], 13, "1F5CA8", True, "c", "m", name="Share line")
    cx, cy = 1184, 613
    tones = ["2F6FB3", "0B2A4A", "159083", "74797F"]                     # one tone for each supplier: its slice, its share, its mark
    small = sum(v for _, v in c["shares"][1:])
    parts = [(v, tones[k]) for k, (_, v) in enumerate(c["shares"])]
    a = -30 - 360 * small / 200                                                 # the small slices sit on the right, by their names
    ys = []
    for (v, col), k in zip(parts[1:] + parts[:1], list(range(1, len(parts))) + [0]):
        b = a + 3.6 * v
        out = 4 if k else 0
        mid = math.radians((a + b) / 2)
        ox, oy = out * math.cos(mid), out * math.sin(mid)
        g = min(1.2, 3.6 * v / 5)
        q = max(5, int((b - a) / 4))
        pol(s, arc(cx + ox, cy + oy, 54, a + g, b - g, q) + arc(cx + ox, cy + oy, 26, b - g, a + g, q), fill=col, name="Share slice")
        if k:
            ys.append((k, cy + 62 * math.sin(mid)))
        a = b
    step = 24
    top = max(562, sum(y for _, y in ys) / len(ys) - step * (len(ys) - 1) / 2)
    for i, (k, _) in enumerate(ys):
        y = top + i * step
        rich(s, 1245, y - 11, 1286, y + 11, f"{c['shares'][k][1]}%", 11.5, INK, True, "l", "m", name="Share value")
        mark(s, 1328, y, c["shares"][k][0], [7, 1, 3, 2][k], 12, 10, tone=tones[k], room=(60, 22))
    mark(s, 1037, 577, c["shares"][0][0], 7, 20, 12, tone=tones[0], room=(84, 28))
    rich(s, 1078, 566, 1125, 588, f"{c['shares'][0][1]}%", 12.5, INK, True, "r", "m", name="Share value")
    rich(s, 995, 671, 1362, 707, c["share_foot"], 11, "3A424C", gap=.95, name="Share foot")


make("two_step_roadmap", draw, [CONTENT, ALT, STRESS], os.path.dirname(os.path.abspath(__file__)), NOTES)
