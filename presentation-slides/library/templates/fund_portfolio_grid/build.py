"""Fund portfolio grid: one row for each fund with its size and holding time in heavy framed boxes, and its companies spread in two loose lines.
One idea: the wide field of names shows at a glance who is most active.
Takes 4 to 7 funds with 4 to 9 companies each."""
import os
import sys

sys.path[:0] = [os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "..", "tool", "kits")]
from av_models import *

def rows(data):
    """Each centre takes its number of tenants from one long list, so no name stands twice on the page."""
    pool = iter([f"{w} {l}" for l in "ABCDEFGHJKLMNP" for w in ("Store", "Cinema", "Market", "Gym")])
    return [(a, b, c, [next(pool) for _ in range(n)]) for a, b, c, n in data]


CONTENT = {
    "title": "The oldest shopping centres still draw the most visitors", "sub": "They have the best places next to the rail stations, and large tenants that stay", "no": 20, "report": "Report name", "letter": "F", "tabs": ("By Region", "By Centre"), "active": 1, "source": "Source: Door counters, tenant lists. Sample figures.",
    "cols": ("Centre", "Visitors a Year", "Years Open", "Largest Tenants Today"),
    "rows": rows((("Centre A", "23.5m", "38", 9), ("Centre B", "19.2m", "31", 6), ("Centre C", "16.8m", "27", 7), ("Centre D", "11.4m", "14", 6), ("Centre E", "8.1m", "9", 4), ("Centre F", "5.3m", "3", 5)))}
ALT = dict(CONTENT, title="Four centres leave taller rows for their names", rows=CONTENT["rows"][:4])
STRESS = dict(CONTENT, title="Seven centres with full rows still keep their names apart",
              rows=rows((("Centre A", "23.5m", "38", 9), ("Centre B", "19.2m", "31", 6), ("Centre C", "16.8m", "27", 7), ("Centre D", "11.4m", "14", 6), ("Centre E", "8.1m", "9", 8), ("Centre F", "5.3m", "3", 9), ("Centre G", "4.6m", "1", 7))))
NOTES = "4 to 7 funds: name, money managed, years held, 4 to 9 companies. More than five companies go in two lines, with the lower line set between the upper names. Real logos are used when they are on file."


def draw(s, c):
    hue = ("blue", "teal")[c["active"]]
    bankpage(s, c, c["no"], c["letter"], c["tabs"], c["active"], hue)
    lit = HUES[hue]
    for (a, b), t in zip(((40, 207), (224, 393), (405, 575), (586, 1362)), c["cols"]):
        bar_head(s, a, b, t)
    n = len(c["rows"])
    p = (743 - 192) / n
    h = p - 11
    k_ = 0
    for r, (fund, size, held, own) in enumerate(c["rows"]):
        y0, y1 = 192 + r * p, 192 + r * p + h
        m = (y0 + y1) / 2
        ln(s, 209, m, 224, m, "C9CED5", 1.0, name="Row link")
        box(s, 40, y0, 207, y1, fill="FFFFFF", line="D9DCE0", lw=1.0, name="Fund box")
        box(s, 203, m - h * .31, 210, m + h * .31, fill=lit[2], name="Fund tab")
        mark(s, 121, m, fund, r, min(38, h * .5), 18, room=(136, h - 22))
        for (a, b), t in zip(((224, 393), (405, 575)), (size, held)):
            box(s, a + 2.5, y0 + 2.5, b - 2.5, y1 - 2.5, fill="FFFFFF", line="D5D9DE", lw=3.75, name="Number box")
            rich(s, a + 8, m - 20, b - 8, m + 20, t, 21, DARK, align="c", anchor="m", font="Calibri Light", name="Number")
        two = len(own) > 5
        top = own[:(len(own) + 1) // 2] if two else own
        low = own[(len(own) + 1) // 2:] if two else []
        ym = (y0 + y1) / 2
        d = h * .235 if two else 0
        w = 772 / len(top)
        for line_, yy, off in ((top, ym - d, 0), (low, ym + d, 1)):
            for i, q in enumerate(line_):
                if two:
                    cx = 588 + 62 + (650 / max(1, 2 * len(top) - 1)) * (2 * i + off) if len(low) == len(top) else 588 + 62 + (650 / (2 * len(top) - 2)) * (2 * i + off)
                else:
                    cx = 588 + w * (i + .5)
                mark(s, cx, yy, q, k_, 27 if not two else 25 if n < 7 else 21, 15 if not two else 13.5 if n < 7 else 12, room=(118, min(38, h * .46)))
                k_ += 1
        if r < n - 1:
            ln(s, 590, y1 + 5.5, 1361, y1 + 5.5, "C9CED5", 1.1, dash="dash", name="Row rule")
    ln(s, 586, 732, 1362, 732, lit[1], 1.5, name="Foot rule")


make("fund_portfolio_grid", draw, [CONTENT, ALT, STRESS], os.path.dirname(os.path.abspath(__file__)), NOTES)
