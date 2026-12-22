"""Inverse link panels.
Idea: a grey panel of cost bars opens through a curved blue neck into a taller panel of return columns, so the eye goes from
low cost to high return. An index line and two takeaway cards on the right prove it.
Takes 3 or 4 bar groups with 3 levels, 2 column charts and 2 takeaways."""
import os
import random
import sys
sys.path[:0] = [os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "..", "tool", "kits")]
from av_charts import *


def walk(anchors, per, seed, wide):
    """Sample index values: straight between the anchors with small random steps on top. Real data replaces it."""
    R, out, e = random.Random(seed), [], 0.0
    for a, b in zip(anchors, anchors[1:]):
        for i in range(per):
            e = e * .72 + R.uniform(-wide, wide)
            out.append(round(a + (b - a) * i / per + e, 1))
    return [anchors[0]] + out[1:] + [anchors[-1]]


CONTENT = dict(
    title="Plants with a high safety score run cheaper and earn more", no=8,
    head="A safer plant spends less on insurance and repairs", sub="(Share of sales, 340 plants, 2023)", levels=["Low safety score", "Middle safety score", "High safety score"],
    groups=[("Insurance\n(large plants)", [4.3, 3.6, 2.2]), ("Insurance\n(small\nplants)", [6.9, 5.4, 3.9]), ("Repairs\n(large plants)", [9.6, 8.7, 6.7]), ("Repairs\n(small\nplants)", [13.2, 11.7, 9.3])],
    head2="It also earns a higher margin and\ngrows faster each year", charts=[("Operating margin", [5.2, 7.9, 11.6]), ("Growth of sales a year", [2.4, 5.1, 9.3])], levels2=["Low safety score", "Middle safety score", "High safety score"],
    head3="Shares of the safest plants rose three times as much", lines=[dict(name="Safest plants", values=walk([100, 108, 115, 109, 122, 131, 126, 138, 152, 147, 159, 171, 163, 175, 182, 188], 16, 4, 2.4)), dict(name="All plants", values=walk([100, 104, 109, 98, 108, 114, 106, 113, 121, 112, 118, 127, 116, 121, 126, 129], 16, 9, 2.2))], years=["Mar 2019", "Mar 2020", "Mar 2021", "Mar 2022", "Mar 2023", "Mar 2024"],
    head4="Key takeaways", cards=[dict(icon="shield-check", points=["Insurers ask for **lower fees** from plants with few accidents", "**Fewer stops** on the line mean that more orders leave the plant **on time**"]), dict(icon="chart-no-axes-combined", points=["Shares of the **safest plants rose by 88%** in 5 years against 29% for all plants, so **a good record is worth money**"])],
    source="Source: sample data for this template, as of March 2024. Replace with the real source and date.")
ALT = dict(CONTENT, title="Storage sites with long contracts stand less empty and earn more", head="A longer contract goes with less waste of space and power", sub="(Sample of 200 sites, 2023)", levels=["Under 3 years", "3 to 7 years", "Over 7 years"], levels2=["Under 3 years", "3 to 7 years", "Over 7 years"], groups=[("Empty space\n(of all space)", [23.5, 14.2, 6.6]), ("Power cost\n(of rent)", [12.7, 11.1, 9.2]), ("Repair cost\n(of rent)", [4.3, 4.1, 3.6])],
           head2="It also goes with faster growth of\nrents and higher margins", charts=[("Rise of rents in a year", [1.3, 2.4, 4.9]), ("Operating margin", [18, 27, 36])], head3="Storage trusts rose by 42% while property stood still", lines=[dict(name="Storage trusts", values=walk([100, 104, 111, 95, 108, 121, 134, 141, 129, 133, 142], 24, 3, 2.0)), dict(name="All property", values=walk([100, 101, 104, 82, 90, 97, 104, 108, 97, 96, 101], 24, 7, 2.0))],
           cards=[dict(icon="file-check", points=["Tenants with long contracts **fill their space** all year","They **pay for new cooling plant**, which cuts the power bill"]), dict(icon="warehouse", points=["**Fuller sites** spread the power cost over more pallets and lift the margin"])])
STRESS = dict(CONTENT, title="Plants with a high safety score run much cheaper and also earn a higher margin", groups=[(a, [round(v * 2.3, 1) for v in b]) for a, b in CONTENT["groups"]], charts=[(a, [v * 2 for v in b]) for a, b in CONTENT["charts"]])
NOTES = ("Inverse link panels. groups: 3 or 4 (name, one value in % for each of the 3 levels). charts: 2 (name, 3 values), the multiple is worked out. lines: 2 with the same number of values, both start at 100. years: labels spread evenly over the axis. cards: 2.")
TONES = [SOFT["blue"], SOFT["amber"], SOFT["teal"]]


def pc(v):
    return f"{num(v, 1)}%"


def draw(s, c):
    plainpage(s, c, c["no"])
    # the neck between the two panels
    neck = [(370, 237)] + [(a * G, b * G) for a, b in bez((370 / G, 237 / G), (410 / G, 234 / G), (430 / G, 212 / G), (433 / G, 187 / G), 14)] + [(433, 750)] + [(a * G, b * G) for a, b in bez((433 / G, 750 / G), (430 / G, 722 / G), (410 / G, 703 / G), (370 / G, 700 / G), 14)]
    shape(s, neck, fill=[(0, "F4F5F6"), (100, SOFT["blue"])], ang=0, name="Neck")
    box(s, 39, 237, 332, 463, fill="F4F5F6", name="Cost panel")
    box(s, 433, 187, 360, 563, fill="F6F8FC", name="Return panel")
    sec(s, 39, 131, 350, c["head"], 14.5)
    txt(s, 39, 177, 340, 20, c["sub"], 10.5, INK, anchor="m", name="Sample note")
    Q = c["groups"]
    k = 163 / max(v for _, V in Q for v in V)
    st = 375 / len(Q)
    bh = 26
    seg(s, 147, 243, 147, 243 + 372, "C9CCD1", .9, name="Axis")
    for i, (t, V) in enumerate(Q):
        y0 = 243 + st * (i + .5) - 1.5 * bh - (2 if len(Q) > 3 else 0)
        txt(s, 41, y0, 102, 3 * bh, t, 11, INK, align="c", anchor="m", name="Group name", gap=.95)
        for j, v in enumerate(V):
            last = j == len(V) - 1
            box(s, 147, y0 + bh * j, v * k, bh, fill=TONES[j], name=f"Bar {c['levels'][j]}")
            txt(s, 147 + v * k + 9, y0 + bh * j, 60, bh, pc(v), 11.5, INK, last, anchor="m", name="Bar value")
        w = V[-1] * k + tw(pc(V[-1]), 11.5, True) + 20
        dash_box(s, 147, y0 + 2 * bh, w, bh, MID, 1.25, 1, name="Lit frame")
    for j, t in enumerate(c["levels"]):
        key(s, 140, 639 + 22.5 * j, t, TONES[j], 11.5)
    dash_box(s, 131, 672, key_w(c["levels"][-1], 11.5) + 20, 24, MID, 1.25, 1, name="Lit frame")
    # the returns
    sec(s, 429, 134, 370, c["head2"], 14.5)
    for (t, V), base, hh in zip(c["charts"], (385, 601), (150, 104)):
        k = hh / max(V)
        w = 86
        xs = [530.5 + w * j for j in range(3)]
        for j, v in enumerate(V):
            box(s, xs[j] - w / 2, base - v * k, w, v * k, fill=TONES[j], name=f"Column {c['levels2'][j]}")
            txt(s, xs[j] - w / 2, base - v * k - 21, w, 18, pc(v), 11.5, INK, align="c", anchor="m", name="Column value")
        seg(s, 459, base, 773, base, "C9CCD1", .9, name="Axis")
        yl = base - V[-1] * k - 12
        leap(s, xs[0], base - V[0] * k - 24, yl, xs[2] - tw(pc(V[-1]), 11.5) / 2 - 8, times(V[0], V[-1]), 14.5)
        txt(s, 459, base + 8, 314, 20, t, 11.5, INK, align="c", anchor="m", name="Chart name")
    for j, t in enumerate(c["levels2"]):
        key(s, 540, 664 + 25 * j, t, TONES[j], 11.5)
    # the index
    dashes(s, 814, 131, 814, 750)
    sec(s, 832, 150, 535, c["head3"], 14.5)
    L = c["lines"]
    lo, hi = min(min(q["values"]) for q in L), max(max(q["values"]) for q in L)
    p = Plot(878, 1328, 384, 222, lo, hi, len(L[0]["values"]))
    ends = []
    for q, col in reversed(list(zip(L, (TEAL, "9AA1AA")))):
        pts = [(p.x(i), p.y(v)) for i, v in enumerate(q["values"])]
        curve(s, pts, col, 2.0, name=f"Line {q['name']}")
        ends.append([p.y(q["values"][-1]), num(q["values"][-1]), col])
    ends.sort(key=lambda e: e[0])
    if ends[1][0] - ends[0][0] < 21:
        m = (ends[0][0] + ends[1][0]) / 2
        ends[0][0], ends[1][0] = m - 10.5, m + 10.5
    for y, t, col in ends:
        txt(s, 1333, y - 11, 42, 22, t, 13, HUE["teal"][0] if col == TEAL else "7C828A", True, anchor="m", name="End value")
    txt(s, 848, p.y(L[0]["values"][0]) - 24, 40, 18, num(L[0]["values"][0]), 11.5, INK, anchor="m", name="Start value")
    seg(s, 878, 403, 1328, 403, "C9CCD1", .9, name="Axis")
    for i, t in enumerate(c["years"]):
        txt(s, 878 + 450 * i / (len(c["years"]) - 1) - 45, 411, 90, 20, t, 11, INK, align="c", anchor="m", name="Year")
    w = sum(34 + tw(q["name"], 11.5, i == 0) + 6 for i, q in enumerate(L)) + 26
    x = 1103 - w / 2
    for i, (q, col) in enumerate(zip(L, (TEAL, "9AA1AA"))):
        seg(s, x, 450, x + 28, 450, col, 2.25, name="Legend line")
        txt(s, x + 34, 440, tw(q["name"], 11.5, i == 0) + 8, 20, q["name"], 11.5, INK, i == 0, anchor="m", name="Legend name")
        x += 34 + tw(q["name"], 11.5, i == 0) + 32
    dashes(s, 841, 472, 1356, 472)
    sec(s, 841, 499, 500, c["head4"], 14.5)
    for x, q in zip((843, 1110), c["cards"]):
        box(s, x, 533, 252, 218, fill="E3EEF9", name="Takeaway card")
        ico(s, q["icon"], x + 126, 570, 52, NAVY, 1.4)
        marks(s, x + 5, 606, 240, q["points"], 11.5, 9, .96, indent=20)


make("inverse_link_panels", draw, [CONTENT, ALT, STRESS], os.path.dirname(os.path.abspath(__file__)), NOTES)
