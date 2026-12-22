"""Growth beside project table: the demand story on the left in two small charts and short words, the projects that prove it in a table on the right.
One idea: the table holds a place flag and name plates in its cells, so each row reads like a small card.
Takes 3 to 6 chart years, two capacity bars, 4 to 7 projects and 3 to 7 name plates."""
import os
import sys

sys.path[:0] = [os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "..", "tool", "kits")]
from av_models import *

CONTENT = {
    "title": "Ferries With a Battery", "sub": "Ports, ship yards and lenders now plan the ship and the charger as one project", "no": 13, "report": "Water transport  |  Report name",
    "source": "Sources: (i) Ship register, (ii) Port plans, (iii) Trade press, (iv) Own estimates. Sample figures.",
    "h1": "Passenger ferries in use, by type of engine", "unit": "Number of ferries", "keys": ("Diesel", "Battery"),
    "bars": [(2023, "2023", 420, 130), (2024, "2024", 405, 165), (2025, "2025", 385, 210), (2027, "2027E", 330, 340), (2030, "2030E", 240, 560)],
    "words1": "The number of ferries grows slowly, but the engines change fast. Seven in ten ships will run on batteries by 2030, because one charge now lasts for a crossing of 40 km and back",
    "h2": "Piers with a charger in the country", "two": [("2025", "38 piers", 38), ("2030E", "145 piers", 145)], "rate": "31% a year",
    "band": "107 more piers will get a charger by the end of 2030,\nat a total cost of $390m", "words2": "Port towns now plan the charger, the car park and the bus stop together, so that people change in under five minutes",
    "plates": ["Port A", "Port B", "Yard A", "Yard B", "Port C", "Yard C"],
    "h3": "One contract often joins several towns on the same water",
    "words3": "**Route plan:** One contract covers the ships, the chargers and the crew for 12 years. Most plans join two or more towns, because a single town cannot keep two ships busy through the winter, and spare ships cost a lot of money",
    "cols": ["Route", "Plan", "Water", "Partners", "Remarks"],
    "rows": [("Old Town to\nLighthouse", "Two ships replace four, since they load from both ends at once", "North Bay", 0, ["Port A", "Yard A", "Bank A"], "Open since May, with **9,400 people a day**"),
             ("Island Ring", "One ship stops at five islands, and carries post, food and school children", "Outer Isles", 1, ["Yard B", "Fund A"], "**First winter** went by with only three lost days"),
             ("Airport Line", "A fast boat from the city to the airport in **18 minutes** instead of 50 by car", "West River", 2, ["Port B"], "Tickets cost **$9**, and the airport pays for the pier"),
             ("Lake Loop", "Three small ships run every 20 minutes, with **bikes on the open deck**", "Long Lake", 3, ["Port C", "Yard A"], "Summer line only, from April to October"),
             ("Harbour\nCrossing", "The old tunnel closes for repair for two years, so **six ships** take over", "East Bay", 0, ["Yard C", "Bank A", "Port A"], "Ships move to **other routes** once the tunnel opens"),
             ("Night Freight", "Trucks sleep on board, and the crossing saves them **210 km of road**", "South Sound", 1, ["Fund B", "Yard B"], "Drivers rest for the **eight hours** the law asks for"),
             ("Delta Taxi", "**Small boats on call** for ten people, booked by phone", "Green Delta", 2, ["Port D", "Fund A", "Yard D"], "Test with **12 boats** ends in the spring")]}
ALT = dict(CONTENT, title="Five routes give each row more air", rows=CONTENT["rows"][:5], bars=[CONTENT["bars"][i] for i in (1, 2, 4)], plates=CONTENT["plates"][:4])
STRESS = dict(CONTENT, title="Six chart years and eight names keep the left side in order", bars=[(2022, "2022", 428, 118)] + CONTENT["bars"], plates=CONTENT["plates"] + ["Port D", "Yard D"])
NOTES = "Bars: year as a number (it sets the place on the axis), label, lower part, upper part. Two bars with one growth rate. 4 to 7 projects: name (2 lines of 13 letters), description (up to 85 letters), place, flag look 0 to 3, 1 to 3 partner names, remark (up to 70 letters). The flags are neutral. Use the real flag of the place in a live deck."


def draw(s, c):
    glowpage(s, c, c["no"])
    x0, x1 = 39, 568
    section(s, x0, x1, 156, c["h1"])
    rich(s, x0, 159, 330, 176, c["unit"], 10.5, INK, italic=True, anchor="m", name="Chart unit")
    lower, upper = [(0, "123F7D"), (64, "3A74B8"), (100, "D3E2F6")], [(0, "159083"), (55, "8FD0C8"), (100, "EDF8F6")]
    kx = 222
    for t, f in zip(c["keys"], (lower, upper)):
        box(s, kx, 187, kx + 9, 196, fill=f, ang=45, name="Chart key")
        rich(s, kx + 14, 180, kx + 130, 203, t, 12.5, INK, italic=True, anchor="m", name="Chart key text")
        kx += 127
    base, top = 280, 197
    ys = [b[0] for b in c["bars"]]
    big = max(a + b for _, _, a, b in c["bars"])
    k = (base - top) / big
    for yr, lab, a, b in c["bars"]:
        cx = 75 + (531 - 75) * (yr - ys[0]) / (ys[-1] - ys[0])
        ha, hb = a * k, b * k
        box(s, cx - 17, base - ha, cx + 17, base, fill=lower, ang=32, name="Lower part")
        box(s, cx - 17, base - ha - hb, cx + 17, base - ha - .5, fill=upper, ang=32, name="Upper part")
        rich(s, cx - 17, base - ha / 2 - 9, cx + 17, base - ha / 2 + 9, str(a), 11.5, WHITE, True, align="c", anchor="m", italic=True, name="Part value")
        rich(s, cx - 17, base - ha - hb / 2 - 9, cx + 17, base - ha - hb / 2 + 9, str(b), 11.5 if hb > 14 else 10.5, "10161E", align="c", anchor="m", italic=True, name="Part value")
        rich(s, cx - 30, 283, cx + 30, 305, lab, 12, INK, align="c", anchor="m", name="Year")
    ln(s, 42, base, 565, base, "3A424C", 1.25, name="Chart base")
    chip_ = lambda a, b: box(s, x0, a, x1, b, fill="FFFFFF", alpha=60, line=EDGE, lw=1.0, dash="dash", name="Words frame")  # noqa: E731
    chip_(312, 390)
    rich(s, x0 + 11, 314, x1 - 14, 388, c["words1"], 11.5, INK, anchor="m", gap=.93, name="Chart words")
    section(s, x0, x1, 432, c["h2"])
    base = 543
    hi = max(v for _, _, v in c["two"])
    tops = []
    for (lab, t, v), a in zip(c["two"], (53, 494)):
        h = 78 * v / hi
        tops.append(base - h)
        box(s, a, base - h, a + 52, base, fill=upper, ang=35 + 15 * (v == hi), name="Space bar")
        rich(s, a - 20, base - h - 25, a + 72, base - h - 2, t, 12.5, INK, align="c", anchor="m", name="Space value")
        rich(s, a - 20, 546, a + 72, 567, lab, 12, INK, align="c", anchor="m", name="Year")
    ln(s, 42, base, 568, base, "3A424C", 1.25, name="Chart base")
    growth(s, 128, tops[0] - 16, 470, tops[1] - 13, c["rate"])
    box(s, x0, 571, x1, 615, fill=DOWN, name="Cost band")
    rich(s, x0 + 6, 571, x1 - 6, 615, c["band"], 13, WHITE, True, "c", "m", gap=.95, name="Cost band text")
    chip_(621, 700)
    rich(s, x0 + 10, 625, x1 - 10, 664, c["words2"], 11.5, INK, anchor="m", gap=.93, name="Grower words")
    names = c["plates"] if len(c["plates"]) < 7 else c["plates"][:5] + [f"+ {len(c['plates']) - 5} more"]
    n = len(names)
    no = mark_numbers(c["plates"] + [q for row in c["rows"] for q in row[4]])
    cw = (x1 - x0 - 10) / n
    for i, q in enumerate(names):
        if q[0] == "+":
            rich(s, x0 + 5 + cw * i, 671, x1 - 6, 693, q, 10.5, LEAD, True, "c", "m", name="More names")
            continue
        mark(s, x0 + 5 + cw * (i + .5), 682, q, no[q], 17 if n < 6 else 13 if n < 7 else 11, 11.5 if n < 6 else 10.5 if n < 7 else 9.5, room=(cw - 10, 26))
    # the projects
    ln(s, 613, 134, 613, 702, "3A424C", 1.0, name="Page divider")
    section(s, 646, 1356, 156, c["h3"])
    rich(s, 647, 161, 1352, 221, c["words3"], 12, INK, gap=.95, name="Park words")
    X = [(648, 755), (759, 951), (955, 1039), (1043, 1155), (1159, 1351)]
    m = len(c["rows"])
    y0, foot = 264, 697
    rh = (foot - y0) / m
    shadow(box(s, 642, 225, 1357, foot + 2, fill="ECEEF2", name="Table ground"), 4, 1, 90, 14)
    for (a, b), t in zip(X, c["cols"]):
        box(s, a, 230, b, 259, fill=DOWN, name="Column head")
        rich(s, a, 230, b, 259, t, 13, WHITE, True, "c", "m", name="Column head text")
    for r, (name, text, place_, fl, who, rem) in enumerate(c["rows"]):
        a, b = y0 + r * rh, y0 + (r + 1) * rh - 6
        for i, (p, q) in enumerate(X):
            box(s, p, a, q, b, fill="CBDCF7" if i == 0 else "FFFFFF", name="Table cell")
        rich(s, X[0][0] + 7, a, X[0][1] - 4, b, name, 12, "1B2430", anchor="m", gap=.94, name="Project")
        rich(s, X[1][0] + 7, a, X[1][1] - 5, b, text, 11, INK, anchor="m", gap=.90, name="Description")
        rich(s, X[2][0] + 1, a + 4 + (rh - 62) / 4, X[2][1] - 1, a + 23 + (rh - 62) / 4, place_, 10.5, INK, align="c", anchor="m", name="Place")
        flag(s, (X[2][0] + X[2][1]) / 2, b - 17 - (rh - 62) / 4, fl)
        cx, cy = (X[3][0] + X[3][1]) / 2, (a + b) / 2
        step = min(17.5, (b - a - 4) / max(1, len(who)))
        for i, q in enumerate(who):
            mark(s, cx, cy + (i - (len(who) - 1) / 2) * step, q, no[q], 14, 10.5, room=(98, 17 if len(who) > 2 else 22 if len(who) == 2 else 30))
        rich(s, X[4][0] + 7, a, X[4][1] - 5, b, rem, 11, INK, anchor="m", gap=.90, name="Remark")


make("growth_beside_project_table", draw, [CONTENT, ALT, STRESS], os.path.dirname(os.path.abspath(__file__)), NOTES)
