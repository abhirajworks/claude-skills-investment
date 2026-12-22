"""Deal table with region bands: past deals in white cells, one line each, with a dashed band under each region that says what the deals show.
One idea: the band closes each group with its message, so the table explains itself.
Takes 1 to 3 groups and 8 to 15 deals in all."""
import os
import sys

sys.path[:0] = [os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "..", "tool", "kits")]
from av_models import *

G, F, M = "Supermarkets", "Own shops", "Both"
CONTENT = {
    "title": "Bakery Deals (3/3)  |  Private Sales", "sub": "Bakeries sold for 7x to 12x EBITDA, and a supermarket contract made the largest difference", "no": 27, "report": "Food production  |  Report name",
    "cols": ["Date", "Bakery", "Countries", "What Was Sold", "Sells Through", "Buyer(s)", "Seller(s)", "Value", "To EBITDA"],
    "groups": [("Abroad", "Bakeries that sell only to supermarkets sold for 10x or more, while chains with only their own shops sold for 7x to 9x", [
        ("Nov-25", "Bakery A", (0, 1, 3), "62 shops | 3 plants | Frozen bread", M, ["Fund A"], ["Family A"], "410", "9.5x^^(1)^^"),
        ("Sep-25", "Bakery B", (4,), "2 plants that bake rolls for 940 stores", G, ["Group A"], ["Fund B"], "265", "11x"),
        ("May-25", "Bakery C", (3,), "48 shops in the centre of old towns", F, ["Fund C"], ["Family B", "Bank A"], "74", "7x"),
        ("Feb-25", "Bakery D", (3,), "1 plant for bread without gluten", G, ["Group B"], ["Family C"], "137", "12x^^(2)^^"),
        ("Oct-24", "Bakery E", (4,), "35 shops | 1 mill | 85 delivery vans", F, ["Fund D"], ["Fund E", "Family D"], "96", "8x"),
        ("Aug-24", "Bakery F", (0, 1, 4, 5, 6), "Frozen dough for bakers in 14 countries", G, ["Fund A", "Bank B"], ["Group C", "Fund F"], "1,850", "12x"),
        ("Apr-24", "Bakery G", (6,), "210 shops, half of them in rail stations", F, ["Fund G"], ["Group D"], "345", "9x"),
        ("Jan-24", "Bakery H", (5,), "1 plant with a contract for school meals", M, ["Group E"], ["Family E"], "88", "9x"),
        ("Oct-23", "Bakery J", (0, 1, 5), "6 plants | Pizza bases and flat bread", G, ["Fund H"], ["Fund J"], "720", "10x"),
        ("Mar-23", "Bakery K", (0, 1, 5), "139 shops and a cake factory", M, ["Fund K", "Group F"], ["Family F", "Bank C"], "295", "10x")]),
     ("Home", "Three bakeries changed hands at home in five years, and the founders of four more are close to the age to retire", [
         ("Mar-26", "Bakery L", (2,), "22 shops and one plant next to the port", M, ["Fund L"], ["Family G"], "Private", "Private"),
         ("Jun-25", "Bakery M", (2,), "1 plant that bakes for two store chains", G, ["Group G"], ["Family H"], "Private", "Private"),
         ("Dec-21", "Bakery N", (2,), "9 shops and the right to the name", F, ["Fund M"], ["Family J"], "18", "7x")])],
    "source": "Note: Value is in $m | (1) Based on the budget for 2026, (2) Based on contracts that were signed before the sale. Sample figures."}
ALT = dict(CONTENT, title="Nine deals leave more air in each row", groups=[(a, b.replace("sold for 10x or more", "sold for 11x or 12x").replace("sold for 7x to 9x", "sold for 7x or 8x"), r[:k]) for (a, b, r), k in zip(CONTENT["groups"], (6, 3))])
STRESS = dict(CONTENT, title="Fifteen deals in three groups still keep one line each", groups=[(CONTENT["groups"][0][0], CONTENT["groups"][0][1], CONTENT["groups"][0][2][:7]), ("Nearby", "The three bakeries close to home sold for 9x to 10x, and one of them sells only to supermarkets", CONTENT["groups"][0][2][7:]),
              (CONTENT["groups"][1][0], "Five bakeries changed hands at home in eight years, and the founders of four more are close to the age to retire", CONTENT["groups"][1][2] + [("May-20", "Bakery P", (2,), "4 shops and a small flour mill", F, ["Fund N", "Bank D"], ["Family K"], "9", "7x"), ("Feb-19", "Bakery Q", (2,), "1 shop that sends cakes by post", F, ["Group H"], ["Family L"], "14", "8x")])])
NOTES = "1 to 3 groups, 8 to 15 deals in all. Description up to 42 letters, one line. 1 to 5 flags, 1 or 2 buyers and sellers. Band sentence up to 120 letters. One flag stands for one place, and the home flag marks home deals only. The flags are made up. Use the real ones in a live deck."


def draw(s, c):
    glowpage(s, c, c["no"])
    X = [(38, 143), (148, 275), (279, 397), (401, 718), (722, 836), (840, 1000), (1004, 1164), (1168, 1252), (1256, 1363)]
    for (a, b), t in zip(X, c["cols"]):
        box(s, a, 133, b, 166, fill=DOWN, name="Column head")
        left = t == c["cols"][3]
        rich(s, a + (11 if left else 3), 133, b - 3, 166, t, 13, WHITE, True, "l" if left else "c", "m", name="Column head text")
    g = len(c["groups"])
    n = sum(len(r) for _, _, r in c["groups"])
    pitch = (697 - 172 - 30 * g - 9 * (g - 1)) / n
    pt = 12 if pitch > 32 else 11
    y = 172
    for name, message, deals in c["groups"]:
        for d in deals:
            foot, m = y + pitch - 4, y + (pitch - 4) / 2
            for i, (a, b) in enumerate(X):
                box(s, a, y, b, foot, fill={3: "C6DBF5", 4: "E4EDF9"}.get(i, "FFFFFF"), line={3: "C6DBF5", 4: "E4EDF9"}.get(i, "E7EAF1"), lw=1.0, name="Deal cell")
            txt = lambda i, t, al="c": rich(s, X[i][0] + (6 if al == "l" else 2), y, X[i][1] - 2, foot, t, pt, "6A717B" if t == "Private" else "2B323B", align=al, anchor="m", name="Deal words")  # noqa: E731
            txt(0, d[0]), txt(3, d[3], "l"), txt(4, d[4]), txt(7, d[7]), txt(8, d[8])
            mark(s, (X[1][0] + X[1][1]) / 2, m, d[1], ord(d[1][-1]) - 65, 17, 11.5, room=(120, pitch - 9))
            f = d[2]
            r = min(12.5, (pitch - 11) / 2) if len(f) < 4 else 9.5
            step = min(37, 112 / len(f)) if len(f) > 1 else 0
            for i, q in enumerate(f):
                rflag(s, (X[2][0] + X[2][1]) / 2 + (i - (len(f) - 1) / 2) * step, m, r, q)
            for col in (5, 6):
                w = (X[col][1] - X[col][0]) / len(d[col])
                for i, q in enumerate(d[col]):
                    one = len(d[col]) == 1
                    mark(s, X[col][0] + w * (i + .5), m, q, ord(q[-1]) - 65 + (3 if q[0] == "G" else 0), 16 if one else 13, 11.5 if one else 10.5, room=(w - (16 if one else 8), pitch - 9))
            y += pitch
        y += 3
        box(s, 143, y, 1361, y + 26, fill="FFFFFF", alpha=45, line="2F5FB8", lw=1.25, dash="dash", name="Region band")
        box(s, 38, y, 144, y + 26, fill=[(0, "123F7D"), (55, "2F6FB3"), (100, "6CA6E6")], ang=20, name="Region tag")
        rich(s, 40, y, 142, y + 26, name, 13, WHITE, True, "c", "m", name="Region name")
        rich(s, 155, y, 1356, y + 26, message, 13, LEAD, anchor="m", name="Region message")
        y += 27 + 9


make("deal_table_region_bands", draw, [CONTENT, ALT, STRESS], os.path.dirname(os.path.abspath(__file__)), NOTES)
