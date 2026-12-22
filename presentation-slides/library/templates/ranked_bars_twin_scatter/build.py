"""Ranked bars with twin scatter.
Idea: rank places on one driver, then show what the driver does. The same places stand as dots in two small scatters, each with
a trend line worked out from the dots, and the sentence under them takes its figures from those lines.
Takes 7 to 13 places, two results and 4 or 5 cards."""
import os
import sys
sys.path[:0] = [os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "..", "tool", "kits")]
from av_charts import *

CONTENT = dict(
    title="Cities with more trees stay cooler in summer, and their shops see more visits", no=14,
    head="Trees for each 100 residents differ widely by city\u00b9", sub="Trees in public space for each 100 residents",
    bars=[("City A in the north", 48), ("City B, garden suburbs", 44), ("City C in the west", 39), ("City D at the river mouth", 37), ("City E on the plain", 31), ("City F, university town", 28), ("City G in the hills", 24), ("City H with the old sea port", 21), ("City I by the great lake", 17), ("City J, steel and glass works", 12), ("City K in the dry west", 9)], avg="Average",
    head2="Streets with more trees are cooler in summer, and people walk and shop there\nfor longer, so trees pay back for the city and for the owners of the shops\u00b2",
    plots=[dict(x="Trees for each 100 residents", y="Extra summer\nheat", v=[1.9, 2.4, 2.2, 3.1, 3.0, 3.9, 3.6, 4.6, 4.4, 5.6, 5.3]), dict(x="Trees for each 100 residents", y="Visits to\nshops", v=[131, 118, 124, 109, 112, 98, 103, 88, 93, 79, 84])],
    say="Across the {n} cities, ten more trees for each 100 residents go with **{0:.1f} degrees less heat** in summer and\n**{1:.0f} more shop visits** a day on each 100 metres of street", signs=(-10, 10),
    head3="What works on the street", cards=[("trees", "**Plant in rows** on the south side, so that shade falls on the path at noon"), ("droplets", "**Lead rain water** from roofs to the roots, which saves half of the water every year"), ("shovel", "Give each tree **ten cubic metres of soil**, so that it can live for forty years"), ("store", "Share the cost with **shop owners**, who gain from longer visits and help to water"), ("calendar-check", "Check each tree **twice a year** and replace each lost tree at once")],
    source="Source: sample data for this template. (1) City tree registers. (2) Weather stations and visit counters. Replace with the real source and date.")
ALT = dict(CONTENT, title="Hospitals with more nurses on each ward send patients home sooner", head="Nurses for each 100 beds differ widely by hospital\u00b9", sub="Nurses on duty in the day for each 100 beds",
           bars=[("Hospital A for children", 62), ("Hospital B, heart and lungs", 55), ("Hospital C in the capital", 51), ("Hospital D, teaching hospital", 43), ("Hospital E in the port", 38), ("Hospital F, two small towns", 30), ("Hospital G in the hills", 24)], head2="Wards with more nurses find problems earlier, so patients leave sooner\nand more of them are satisfied with their stay\u00b2",
           plots=[dict(x="Nurses for each 100 beds", y="Days in\nhospital", v=[4.1, 4.6, 4.4, 5.2, 5.9, 6.3, 7.1]), dict(x="Nurses for each 100 beds", y="Patients who\nare satisfied", v=[91, 88, 85, 84, 76, 73, 66])],
           say="Across the {n} hospitals, ten more nurses for each 100 beds go with a stay that is **{0:.1f} days shorter**\nand with **{1:.0f} points more** satisfied patients", signs=(-10, 10), head3="What works on the ward",
           cards=[("users", "**Fixed teams** care for the same patients all week, so they see each small change at once"), ("clipboard-check", "One nurse **plans the return home** on the first day and calls the family on the second, so the home is ready"), ("bell-ring", "**Quiet alarms** go to the phone of the nurse in charge, so that patients can sleep at night and get well sooner"), ("graduation-cap", "New nurses learn for **six months** beside a senior one before they lead a shift alone")],
           source="Source: sample data for this template. (1) Staff registers. (2) Hospital records and patient survey. Replace with the real source and date.")
STRESS = dict(CONTENT, title="Cities with more trees stay cooler in the summer months and see more shop visits", bars=CONTENT["bars"] + [("City L beside the main airport", 6), ("City M, new town", 4)],
              plots=[dict(p, v=p["v"] + e) for p, e in zip(CONTENT["plots"], ([5.9, 6.2], [77, 71]))])
NOTES = ("Ranked bars with twin scatter. bars: 7 to 13 places and one driver, the lit average is worked out. plots: 2, each with one result for every place in the same order. "
         "say: {0} and {1} are the change of each result for ten more of the driver, {n} is the number of places. cards: 4 or 5 (icon, words).")


def draw(s, c):
    plainpage(s, c, c["no"])
    sec(s, 39, 144, 560, c["head"], 14)
    txt(s, 39, 170, 560, 22, c["sub"], 11.5, INK, anchor="m", name="Unit").text_frame.paragraphs[0].runs[0].font.italic = True
    B = c["bars"]
    D = B + [(c["avg"], round(sum(v for _, v in B) / len(B)))]
    n = len(D)
    st = 522 / n
    k = 270 / max(v for _, v in D)
    ys = hbars(s, 267, 216, 738, D, k, [SOFT["amber"]] * (n - 1) + [HUE["amber"][1]], min(23, st - 13), 11.5, "{}", 222, bold=(n - 1,))
    dash_box(s, 154, ys[-1] - 19, 267 + D[-1][1] * k + 50 - 154, 38, AMBER, 1.25, 2, name="Average frame")
    dashes(s, 605, 163, 605, 745)
    txt(s, 635, 150, 726, 48, c["head2"], 13.5, HEADC, True, align="c", anchor="m", name="Section head", gap=.98)
    X = [v for _, v in B]
    ks = []
    for q, x0 in zip(c["plots"], (636, 1013)):
        box(s, x0, 216, 347, 233, fill=WHITE, line="B5BAC0", lw=.9, name="Plot frame")
        turn(s, x0 + 36, 316, 160, 40, q["y"], 11, name="Value axis title")
        txt(s, x0 + 70, 420, 270, 20, q["x"], 11, INK, align="c", anchor="m", name="Driver axis title")
        V = q["v"]
        if len(V) != len(X):
            from avkit import WARN
            WARN.append("DATA plots: one value for every place")
        K, z = fit_line(list(zip(X, V)))
        ks.append(K)
        lx, hx, lv, hv = min(X), max(X), min(V), max(V)
        fx = lambda v: x0 + 88 + 236 * (v - lx) / (hx - lx)
        fy = lambda v: 396 - 156 * (v - lv) / (hv - lv)
        seg(s, fx(lx), fy(K * lx + z), fx(hx), fy(K * hx + z), "8B9199", 1.1, name="Trend line")
        for (t, a), b in zip(B, V):
            disc(s, fx(a), fy(b), 5, fill=TEAL, line=WHITE, lw=.75, name=f"Dot {t}")
    txt_ = c["say"].format(*[k_ * sg for k_, sg in zip(ks, c["signs"])], n=len(B))
    centre_rich(s, 635, 456, 502, 727, txt_, 11.5, 1.05)
    sec(s, 635, 520, 726, c["head3"], 14)
    C = c["cards"]
    m = len(C)
    g = 8
    w = (716 - g * (m - 1)) / m
    for i, (ic, t) in enumerate(C):
        x = 645 + (w + g) * i
        box(s, x, 555, w, 192, fill=[(0, WHITE), (100, "BFD6EE")], name="Card", ang=90)
        fico(s, ic, x + w / 2, 592, 50, NAVY, 1.4)
        centre_rich(s, x + 8, 625, 743, w - 16, t, 11, 1.04, anchor="t")


make("ranked_bars_twin_scatter", draw, [CONTENT, ALT, STRESS], os.path.dirname(os.path.abspath(__file__)), NOTES)
