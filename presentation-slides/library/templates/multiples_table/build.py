"""Multiples table: listed peers with their size, their price against profit, a yes or no mark and their main holders, closed by an average row.
One idea: the tinted average row is the number to take away, and the marks above it say which peers are a clean match.
Takes 6 to 12 peers. The columns come from the content, so a second page can carry other numbers."""
import os
import sys

sys.path[:0] = [os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "..", "tool", "kits")]
from av_models import *

big = ["Fund A", "Fund B", "Fund C"]
R1 = [("Toy Maker A", "North", 1, 18420, 2610, 1614, big + ["Fund D", "Fund E"]), ("Toy Maker B", "North", 0, 12735, 1290, 1168, big + ["Fund D", "Family A"]),
      ("Toy Maker C", "East", 1, 8645, 415, 624, big + ["Fund F", "Fund E"]), ("Toy Maker D", "East", 0, 7310, 1475, 853, ["Fund A", "Fund B", "Group A", "Bank A", "Fund F"]),
      ("Toy Maker E", "West", 0, 5380, 835, 571, big + ["Fund D", "Bank A"]), ("Toy Maker F", "North", 1, 4125, 260, 307, ["Fund A", "Fund G", "Group B", "Bank B", "Fund F"]),
      ("Toy Maker G", "South", 0, 3340, 485, 470, ["Family B", "Fund B", "State A", "Fund G", "Fund F"]), ("Toy Maker H", "West", 0, 2715, 190, 262, big + ["Fund H", "Fund J"]),
      ("Toy Maker J", "East", 1, 1690, 85, 116, ["Fund A", "Group C", "Bank C", "Family C", "Bank D"]), ("Toy Maker K", "South", 1, 1285, 120, 133, big + ["Fund K", "Fund L"]),
      ("Toy Maker L", "West", 0, 610, 175, 99, ["Fund P", "Fund M", "Bank A", "Fund D", "Fund N"])]
R2 = [("Game Studio A", "South", 9240, 310, 1141, .43), ("Game Studio B", "East", 6615, 470, 898, .38), ("Game Studio C", "North", 5130, 95, 1019, .24), ("Game Studio D", "East", 3785, 215, 437, .51), ("Game Studio E", "South", 2415, 290, 526, .22),
      ("Game Studio F", "West", 2190, 65, 262, .47), ("Game Studio G", "North", 1525, 110, 238, .36), ("Game Studio H", "West", 815, 70, 163, .29), ("Game Studio J", "East", 540, 45, 156, .19)]
times = lambda v: f"{v:.1f}x"                                                   # noqa: E731
mean = lambda v: sum(v) / len(v)                                                # noqa: E731
CONTENT = {
    "title": "Listed Toy Makers  |  (1/2)", "sub": f"Eleven listed toy makers are worth {mean([(a + b) / e for _, _, _, a, b, e, _ in R1]):.0f}x their yearly EBITDA on average", "no": 30, "report": "Toys and games  |  Report name",
    "cols": [("Company", "mark", 165), ("Home", "text", 131), ("Own Shops?", "tick", 131), ("Share Value\n__($m)__", "text", 131), ("With Debt\n__($m)__", "text", 137), ("To EBITDA", "text", 125), ("Main Holders", "names", 504)],
    "rows": [(n, h, t, f"{a:,}", f"{a + b:,}", times((a + b) / e), w) for n, h, t, a, b, e, w in R1],
    "average": ("Average", "", "", "", "", times(mean([(a + b) / e for _, _, _, a, b, e, _ in R1])), ""),
    "source": "Source: Market data provider  |  Note: Share prices are from 31 March 2026, and EBITDA is the plan for the next year. Sample figures."}
ALT = dict(CONTENT, title="Listed Game Studios  |  (2/2)", sub=f"Nine listed game studios are worth {mean([(a + b) / (r * m) for _, _, a, b, r, m in R2]):.0f}x their yearly EBITDA on average", no=31,
           cols=[("Company", "mark", 183), ("Home", "text", 163), ("Share Value\n($m)", "text", 163), ("With Debt\n($m)", "text", 163), ("Sales\n($m)", "text", 163), ("EBITDA Margin", "text", 163), ("To EBITDA", "text", 163), ("To Sales", "text", 163)],
           rows=[(n, h, f"{a:,}", f"{a + b:,}", f"{r:,}", f"{100 * m:.0f}%", times((a + b) / (r * m)), times((a + b) / r)) for n, h, a, b, r, m in R2],
           average=("Average", "", "", "", "", f"{100 * mean([q[5] for q in R2]):.0f}%", times(mean([(a + b) / (r * m) for _, _, a, b, r, m in R2])), times(mean([(a + b) / r for _, _, a, b, r, m in R2]))))
R3 = R1 + [("Toy Maker M", "South", 0, 425, 60, 47, big + ["Fund P", "Fund Q"])]
STRESS = dict(CONTENT, title="Twelve companies still keep a clear line for each one", sub=f"Twelve listed toy makers are worth {mean([(a + b) / e for _, _, _, a, b, e, _ in R3]):.0f}x their yearly EBITDA on average",
              rows=[(n, h, t, f"{a:,}", f"{a + b:,}", times((a + b) / e), w) for n, h, t, a, b, e, w in R3], average=("Average", "", "", "", "", times(mean([(a + b) / e for _, _, _, a, b, e, _ in R3])), ""))
NOTES = "6 to 12 rows. Columns: head, kind (mark, text, tick or names) and width, 1,324 units in all. The names column takes 5 holders. Average row: one cell for each column, blank where an average has no meaning. Work the average out from the rows."


def draw(s, c):
    glowpage(s, c, c["no"])
    X = [38]
    for _, _, w in c["cols"]:
        X.append(X[-1] + w * 1324 / sum(q[2] for q in c["cols"]))
    n = len(c["rows"])
    rh = min(41, (657 - 186) / (n + 1))
    foot = 186 + rh * n
    box(s, 38, 134, 1362, 186, fill=DOWN, name="Table head")
    box(s, 38, foot, 1362, foot + rh, fill="C3D5F8", name="Average row")
    for (t, kind, _), a, b in zip(c["cols"], X, X[1:]):
        rich(s, a + 4, 134, b - 4, 186, t, 13, WHITE, True, "c", "m", gap=.96, name="Column head text")
    for x in X[1:-1]:
        ln(s, x, 134, x, 186, "BBD5F7", .75, dash="dash", name="Head divider")
        ln(s, x, 186, x, foot + rh, "8D949D", .75, dash="dash", name="Column rule")
    for r, row in enumerate(c["rows"] + [c["average"]]):
        y0, last = 186 + r * rh, r == n
        m = y0 + rh / 2
        ln(s, 38, y0 + rh, 1362, y0 + rh, "4A5565" if last else "6E757E", 1.0 if last else .75, dash=None if last else "dash", name="Row rule")
        for i, (cell, (_, kind, _)) in enumerate(zip(row, c["cols"])):
            a, b = X[i], X[i + 1]
            if last or kind == "text":
                if cell:
                    rich(s, a + 3, y0, b - 3, y0 + rh, cell, 13 if last else 12.5, "14294D" if last else "6A717B" if cell == "n.m." else "1B2027", last, "c", "m", name="Average" if last else "Peer value")
            elif kind == "mark":
                mark(s, (a + b) / 2, m, cell, ord(cell[-1]) - 65, 21, 13, room=(b - a - 24, rh - 8))
            elif kind == "tick":
                f = GREEN if cell else CORAL
                ring_icon(s, "check" if cell else "x", (a + b) / 2, m, 11.5, f, fill="FFFFFF", lw=1.75, weight=2.0, scale=1.25)
            else:
                w = (b - a - 12) / len(cell)
                for k, q in enumerate(cell):
                    mark(s, a + 6 + w * (k + .5), m, q, ord(q[-1]) - 65 + {"F": 0, "G": 3, "B": 2, "S": 5, "T": 0}[q[0]], 17, 11.5, room=(w - 14, rh - 10))


make("multiples_table", draw, [CONTENT, ALT, STRESS], os.path.dirname(os.path.abspath(__file__)), NOTES)
