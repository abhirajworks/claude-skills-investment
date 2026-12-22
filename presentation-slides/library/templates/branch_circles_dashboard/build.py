"""Branch circles dashboard.
Idea: the parts of a topic hang on a drawn plant as circles, and four small evidence panels stand beside it: two gauges, a
ring beside its reasons, a jump between two columns, and cards with the leading names.
Takes 2 or 3 circles, 2 or 3 gauges and 3 to 6 cards."""
import os
import sys
sys.path[:0] = [os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "..", "tool", "kits")]
from av_charts import *

CONTENT = dict(
    title="Community energy is finding its first backers in smaller towns", no=4,
    head="What is community energy?", text="Community energy lets the people of a town own a share of the solar roofs, batteries and heat networks that serve their homes, so the savings stay local",
    circles=[dict(letter="P", points=["Solar roofs on schools", "Shared batteries", "Small wind sites"]), dict(letter="H", points=["Heat networks", "Warmer walls", "Heat pumps", "Heat from shops"]), dict(letter="S", points=["Lower bills", "A town fund", "Local jobs", "Fixed prices"])],
    head2="Towns and councils already know\nthe idea well", sub2="Most people have heard of it, and more than a quarter of councils run a first project\u00b9", gauges=[("Residents who know it", 68), ("Councils with a project", 29)],
    head3="Lenders look at the town first", sub3="Local support counts for more than the equipment\u00b2", ring=[("Local\nsupport", 58), ("Technical\nfactors", 42)], list_head="What lenders ask for", listing=["Members who pay early", "A roof lease of 20 years", "A fixed price for each unit of power", "A trained local operator"],
    head4="Money in community energy funds has grown fast over the last 4 years\u00b3", bars=[("2020", 85), ("March 2024", 610)], unit="Money held by the funds (USD Mn)",
    head5="Money held by the top 5 energy funds\u2074", cards=[("Fund A", "USD 214 Mn"), ("Fund B", "USD 142 Mn"), ("Fund C", "USD 96 Mn"), ("Fund D", "USD 71 Mn"), ("Fund E", "USD 43 Mn")],
    source="Source: sample data for this template. (1) Survey of 2,400 residents and 150 councils. (2) Survey of 35 lenders. (3) Fund reports. (4) As of March 2024. Replace with the real source and date.")
ALT = dict(CONTENT, title="Cold storage is moving from own depots to shared sites", head="What is shared storage?", text="Shared storage puts goods of many owners in one building, so that space, power and trucks work for all of them through the year",
           circles=[dict(letter="S", points=["Shared space", "One control room", "Long contracts"]), dict(letter="T", points=["Shared trucks", "Full loads both ways"])], head2="Shared storage has won ground in the world", sub2="A large share of food and drug makers already use it\u00b9", gauges=[("Drug makers", 83), ("Food makers", 58), ("Online grocers", 34)],
           head3="Lenders now see the same thing", sub3="Contract length weighs heavily in the choice of a loan\u00b2", ring=[("Contract\nlength", 71), ("Other\nfactors", 29)], list_head="What lenders look at", listing=["Length of each contract", "Power cost", "Distance to a large city"], head4="Storage funds at home have begun to draw money in the last 5 years\u00b3", bars=[("2019", 170), ("2021", 310), ("2024", 720)],
           head5="Assets of the top 3 storage funds\u2074", cards=[("Fund F", "USD 310 Mn"), ("Fund G", "USD 240 Mn"), ("Fund H", "USD 95 Mn")],
           source="Source: sample data for this template. (1) Survey of 300 makers and grocers. (2) Survey of 20 lenders. (3) Fund reports. (4) As of March 2024. Replace with the real source and date.")
STRESS = dict(CONTENT, circles=[dict(CONTENT["circles"][0], points=["Solar roofs on two schools", "Shared batteries", "Small wind sites by the sea"]), CONTENT["circles"][1], CONTENT["circles"][2]], cards=[("Fund A", "USD 3.9 Mn"), ("Fund B", "USD 2.6 Mn"), ("Fund C", "USD 1.8 Mn"), ("Fund D", "USD 1.3 Mn"), ("Fund E", "USD 0.8 Mn"), ("Fund F", "USD 0.5 Mn")], bars=[("2020", 1290), ("March 2024", 11180)], unit="Money held by the funds (USD thousand)", head5="Money held by the top 6 energy funds\u2074")
NOTES = ("Branch circles dashboard. circles: 2 or 3 (letter, 2 to 4 points), the first is the large one at the top. gauges: 2 or 3 (name, share). ring: 2 parts that add to 100. bars: 2 or 3 (year, value), the multiple is worked out. cards: 3 to 6 (firm, figure), names go through the logo helper.")
GREEN_ = "7CC7BE"


def draw(s, c):
    plainpage(s, c, c["no"])
    dashes(s, 474, 148, 474, 732)
    dashes(s, 929, 148, 929, 732)
    dashes(s, 494, 440, 906, 440)
    dashes(s, 946, 440, 1358, 440)
    # the plant
    sec(s, 38, 145, 420, c["head"], 14.5)
    marks(s, 40, 183, 420, [c["text"]], 12, 0, 1.09, indent=31)
    C = c["circles"]
    two = len(C) == 2
    seg(s, 251, 580 if two else 547, 251, 719, GREEN_, 1.5, name="Stem")
    seg(s, 213, 719, 293, 719, GREEN_, 1.5, name="Ground")
    G3 = [(213.5, 431, 98, (213, 335), [(232, 520), (251, 547)]), (123.5, 611, 90, (116, 524), [(205, 606), (251, 652)]), (373, 552, 87, (375.5, 470), [(316, 606), (251, 672)])]
    if two:
        G3 = [(142, 452, 98, (142, 356), [(211, 521), (251, 580)]), (365, 548, 90, (365, 461), [(302, 611), (251, 662)])]
    for (cx, cy, r, bd, tw_), q in zip(G3, C):
        curve(s, tw_, GREEN_, 1.5, name="Twig")
    for (cx, cy, r, bd, _), q in zip(G3, C):
        disc(s, cx, cy, r, fill=WHITE, line=GREEN_, lw=1.25, name="Circle ring")
        disc(s, cx, cy, r - 6, fill="E3EEF9", name="Circle")
        disc(s, *bd, 21, fill="8E9AA8", name="Letter disc")
        txt(s, bd[0] - 21, bd[1] - 21, 42, 42, q["letter"], 17, WHITE, True, align="c", anchor="m", name="Letter")
        P = q["points"]
        pt = 11
        w = 1.5 * r
        need = max(max(tw(z, pt) for z in p.split("\n")) if lines_in(p, pt, w - 17) == 1 else w - 17 for p in P) + 17
        x = cx - min(w, need) / 2
        marks_mid(s, x, cy - r * .66 + 6, cy + r * .74 + 6, min(w, need), P, pt, 7, 1.0, indent=17)
    # gauges
    sec(s, 494, 150, 420, c["head2"], 14)
    n2 = lines_in(c["head2"], 14, 420, True)
    txt(s, 494, 152 + n2 * lh(14) * .95 + 3, 415, 40, c["sub2"], 11, INK, name="Panel words")
    Q = c["gauges"]
    r = 56 if len(Q) < 3 else 50
    for i, (t, v) in enumerate(Q):
        cx = 699 + (i - (len(Q) - 1) / 2) * (206 if len(Q) < 3 else 138)
        donut(s, cx, 325, r, r * .75, [v, 100 - v], [SOFT["amber"], "EFF0F2"], rim=None, name="Gauge")
        txt(s, cx - 45, 307, 90, 36, f"{v}%", 19 if len(Q) < 3 else 16, "2A2F36", align="c", anchor="m", name="Gauge value")
        txt(s, cx - 100, 396, 200, 20, t, 11.5, INK, True, align="c", anchor="m", name="Gauge name")
    # the ring and its reasons
    sec(s, 494, 462, 425, c["head3"], 14)
    txt(s, 494, 488, 420, 20, c["sub3"], 11, INK, anchor="m", name="Panel words")
    box(s, 581, 555, 326, 169, fill=[(0, "D3ECE8"), (100, WHITE)], ang=0, name="Reason fade")
    disc(s, 581, 639, 30, fill=WHITE, name="Ring hole")
    vals = [v for _, v in c["ring"]]
    shares_ok(vals, "the ring")
    mids = donut(s, 581, 639, 86, 17, vals, [SOFT["teal"], SOFT["blue"]], rim=None, name="Ring slice")
    for (t, v), a in zip(c["ring"], mids):
        a = math.radians(a)
        x, y = 581 + 53 * math.cos(a) + (9 if math.cos(a) < 0 else 0), 639 + 53 * math.sin(a)
        k = t.count("\n") + 1
        h = lh(10.5) * .92 * k + lh(12.5)
        txt(s, x - 38, y - h / 2, 76, lh(10.5) * .92 * k + 1, t, 10.5, INK, align="c", name="Slice name", gap=.92)
        txt(s, x - 38, y + h / 2 - lh(12.5), 76, lh(12.5), f"{v}%", 12.5, INK, True, align="c", anchor="m", name="Slice share")
    txt(s, 674, 564, 230, 20, c["list_head"], 11.5, INK, True, anchor="m", name="List head")
    marks_mid(s, 674, 586, 722, 232, c["listing"], 11.5, 5, 1.0)
    # the jump
    sec(s, 946, 150, 416, c["head4"], 14)
    B = c["bars"]
    n = len(B)
    k = 103 / max(v for _, v in B)
    xs = [1058 + (1249.5 - 1058) * i / (n - 1) for i in range(n)]
    tops = vbars(s, xs, 353, k, [v for _, v in B], 60, SOFT["blue"], names=[t for t, _ in B], npt=11.5, nw=100, axis=(963, 1345))
    leap(s, xs[0] - 1, tops[0] - 32, 236, xs[-1] - tw(num(B[-1][1]), 11.5) / 2 - 12, times(B[0][1], B[-1][1], 0), 14.5)
    keys(s, 1154, 401, [(c["unit"], SOFT["blue"])], 11.5)
    # the cards
    sec(s, 946, 462, 416, c["head5"], 14)
    K = c["cards"]
    m = len(K)
    rows_ = [K] if m <= 3 else [K[:3], K[3:]]
    for j, row in enumerate(rows_):
        w, h = 119, 97
        y = (504 + 119 * j) if len(rows_) == 2 else 560
        for i, (t, v) in enumerate(row):
            x = 1152.5 + (i - (len(row) - 1) / 2) * 147 - w / 2
            box(s, x, y, w, h, fill=WHITE, line="D5D8DC", lw=.9, name="Fund card")
            plate(s, x + 15, y + 14, w - 30, 34, t, 11.5, rim="C3CCD6")
            txt(s, x + 3, y + 58, w - 6, 30, v, 13, "2A2F36", align="c", anchor="m", name="Fund assets")


make("branch_circles_dashboard", draw, [CONTENT, ALT, STRESS], os.path.dirname(os.path.abspath(__file__)), NOTES)
