"""Two way index bars.
Idea: one row reads as a story: how far a figure fell (bar to the left), when it came back, and how far it rose (two bars
to the right). The first table compares pairs, the second ranks all kinds with one lit row.
Takes 2 or 3 pairs and 5 to 8 rows. All bars of one column share one scale over both tables."""
import os
import sys
sys.path[:0] = [os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "..", "tool", "kits")]
from av_charts import *

CONTENT = dict(
    title="Night Trains Lost Few Riders in the 2018 Strike and Then Grew Fast", sub="Their beds were full again months before the seats of the day trains", no=5,
    cols=["Service", "Fall in Riders, March\nto June 2018 (%)", "Month of Full\nRecovery\u00b9", "Growth in the First Year\nafter the Strike", "Growth a Year over 3 Years\nafter the Strike"],
    head="Night Trains Lost Fewer Riders Than Day Trains in All Three Countries", kinds=("Day trains", "Night trains"),
    groups=[("Country A", [("Day trains A", 17, "Nov 2018", 34, 9), ("Night trains A", 9, "Aug 2018", 41, 16)]), ("Country B", [("Day trains B", 24, "Feb 2019", 29, 7), ("Night trains B", 12, "Sep 2018", 58, 19)]),
            ("Country C", [("Day trains C", 21, "Jan 2019", 38, 12), ("Night trains C", 14, "Oct 2018", 63, 27)])],
    head2="Ferries and Trams Won Their Riders Back Almost as Fast",
    rows=[("Night trains C", 14, "Oct 2018", 63, 27), ("Ferries", 11, "Oct 2018", 33, 14), ("Trams", 16, "Nov 2018", 47, 18), ("Metro lines", 19, "Feb 2019", 52, 13), ("City buses", 26, "May 2019", 25, 8), ("Coaches", 31, "Jun 2019", 71, 11), ("Airport trains", 36, "Aug 2019", 44, 6)], lit=0,
    source="Source: sample data for this template\n(1) The first month with more riders than February 2018. Replace with the real source and date.")
ALT = dict(CONTENT, title="Small Cinemas Kept Their Guests Better Than Large Ones", sub="They lost fewer guests in the hot summer of 2022 and filled their seats first", cols=["Venue", "Fall in Guests, May\nto August 2022 (%)", "Month of Full\nRecovery\u00b9", "Growth in the First Year\nafter the Summer", "Growth a Year over 2 Years\nafter the Summer"],
           head="Small Cinemas Lost Fewer Guests Than Large Cinemas in Both Countries", kinds=("Large cinemas", "Small cinemas"), groups=[("Country A", [("Large cinemas A", 24, "Feb 2023", 21, 11), ("Small cinemas A", 15, "Nov 2022", 34, 17)]), ("Country B", [("Large cinemas B", 27, "Mar 2023", 18, 9), ("Small cinemas B", 17, "Dec 2022", 31, 15)])],
           head2="Small Cinemas Also Grew Faster Than Other Places to Go Out", rows=[("Small cinemas B", 17, "Dec 2022", 31, 15), ("Theatres", 22, "Feb 2023", 24, 12), ("Museums", 39, "Not yet", 6, 2), ("Zoos", 31, "Aug 2023", 14, 7), ("Concert halls", 34, "May 2023", 28, 13)],
           source="Source: sample data for this template\n(1) The first month with more guests than April 2022. Replace with the real source and date.")
STRESS = dict(CONTENT, title="Night Trains Lost Very Few Riders in the 2018 Strike and Then Grew Very Fast", rows=CONTENT["rows"] + [("Boats for day trips", 28, "Sep 2019", 58, 5)])
NOTES = ("Two way index bars. groups: 2 or 3 (name, two rows). rows: 5 to 8. A row is (name, fall in % as a plain number, month of full recovery, 1 year return %, yearly return %). lit: the row that carries the message. "
         "Every column has one scale over both tables, so bars can be compared.")
XS = [40, 183, 521, 686, 1024, 1362]
SHADE = "F0F1F3"


def draw(s, c):
    boldpage(s, c, c["no"])
    allr = [r for _, g in c["groups"] for r in g] + c["rows"]
    kd, k1, k3 = 266 / max(r[1] for r in allr), 252 / max(r[3] for r in allr), 262 / max(r[4] for r in allr)
    n1, n2 = sum(1 + len(g) for _, g in c["groups"]), len(c["rows"])
    p = min(34, (234 + 182) / (n1 + n2))
    top = 182 + max(0, (416 - p * (n1 + n2)) * .10)
    MARKET, OWN = SOFT["amber"], SOFT["blue"]

    def table(y, h, n):
        for i in (0, 2, 4):
            box(s, XS[i], y, XS[i + 1] - XS[i], h + p * n, fill=SHADE, name="Column shade")
        for i, t in enumerate(c["cols"]):
            txt(s, XS[i] + 8, y + 3, XS[i + 1] - XS[i] - 16, h - 6, t, 11, INK, True, align="l" if i == 0 else "c", anchor="b" if i == 0 else "m", name="Column head", gap=.95)

    def rules(y, h, n):
        for yy in (y, y + h, y + h + p * n):
            seg(s, XS[0], yy, XS[-1], yy, MID, 1.6, name="Table rule")

    def row(y, r, tone, bold=False):
        t, d, m, a, b = r
        cy = y + p / 2
        txt(s, 48, y, 134, p, t, 11.5, INK, bold, anchor="m", name="Index name")
        w = d * kd
        box(s, 515 - w, cy - 5.5, w, 11, fill=tone, name="Fall bar")
        txt(s, 515 - w - 58, y, 50, p, f"-{num(d)}%", 11.5, INK, bold, align="r", anchor="m", name="Fall")
        txt(s, 521, y, 165, p, m, 11.5, INK, bold, align="c", anchor="m", name="Month")
        for x, v, k in ((695, a, k1), (1030, b, k3)):
            box(s, x, cy - 5.5, max(2, v * k), 11, fill=tone, name="Return bar")
            txt(s, x + v * k + 9, y, 60, p, f"{num(v)}%", 11.5, INK, bold, anchor="m", name="Return")

    sec(s, 40, top - 32, 1000, c["head"], 14)
    x = 1362 - sum(key_w(t, 11) for t in c["kinds"]) - 28
    for t, col in zip(c["kinds"], (MARKET, OWN)):
        x = key(s, x, top - 20, t, col, 11) + 28
    table(top, 41, n1)
    y = top + 41
    for name, g in c["groups"]:
        box(s, XS[0], y, XS[-1] - XS[0], p, fill="DADDE1", name="Group band")
        txt(s, 48, y, 400, p, name, 11, HEADC, True, anchor="m", name="Group name")
        y += p
        for i, r in enumerate(g):
            row(y, r, OWN if i else MARKET)
            y += p
            if i < len(g) - 1:
                seg(s, XS[0], y, XS[-1], y, "D5D8DC", .6, name="Row rule")
    rules(top, 41, n1)
    y2 = y + 50
    sec(s, 40, y2 - 32, 1000, c["head2"], 14)
    table(y2, 41, n2)
    y = y2 + 41
    for i, r in enumerate(c["rows"]):
        if i == c["lit"]:
            box(s, XS[0], y, XS[-1] - XS[0], p, fill="DADDE1", name="Lit row")
        row(y, r, NAVY if i == c["lit"] else OWN, i == c["lit"])
        y += p
        if i < n2 - 1:
            seg(s, XS[0], y, XS[-1], y, "D5D8DC", .6, name="Row rule")
    rules(y2, 41, n2)


make("two_way_index_bars", draw, [CONTENT, ALT, STRESS], os.path.dirname(os.path.abspath(__file__)), NOTES)
