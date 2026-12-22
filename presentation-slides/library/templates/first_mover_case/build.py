"""First mover case.
Idea: one company's long run of revenue is the spine, and every row under the columns (margin, purchases, sites, growth
drivers) keeps to the same years. Two small panels on the right set that path against the home market.
Takes 6 to 9 columns, 2 or 3 site counts, 2 or 3 drivers and 3 rings."""
import os
import sys
sys.path[:0] = [os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "..", "tool", "kits")]
from av_charts import *

CONTENT = dict(
    title="Operator A: How One Group Built the First Chain of Used Car Shops", sub="The home market for used cars today looks much like Country A did in 2010", icon="car", no=39,
    head="The path of Operator A shows how the home market may grow", unit="Operator A sales (USD Mn)", note="Operator A **opened first** and still sells **one in eleven used cars** in Country A",
    bubble=dict(at=1, text="The largest home group, Operator B, sold USD 94 Mn in 2023"), event=dict(after=0, text="New owner\n(2008)"),
    data=[("FY05", 31), ("FY10", 142), ("FY15", 560), ("FY18", 890), ("FY19", 1130), ("2020", 1010), ("2021", 1520), ("2022", 1960), ("2023", 2410)], breaks=[1, 2], growth=(2, 8),
    margin_name="Profit (%)", margin=[None, None, 6, None, None, None, 8, 8, 9],
    buys=[dict(between=0, share=.40, when="2017", text="Bought the **second largest chain in Region C** with 40+ shops"), dict(between=1, share=.62, when="2022", text="Bought **9 repair sites for USD 27 Mn**")],
    sites_name="Number of shops", sites=[(2, 64), (5, 210), (8, 345)],
    driver_name="What sells cars", drivers=[("Fixed prices", "(the same online\nand in the shop)"), ("Own repair shops", "(each car is ready\nin two days)"), ("Car loans", "(four in ten buyers\npay by the month)")],
    head2="Home stands where Country A was in 2010", cols2=dict(a="CA", b="HM", names=["FY10", "FY23", "FY23"], rows=[("Cars in 100 homes", "58", "91", "47"), ("Age when sold", "9 years", "6 years", "10 years")]),
    head3="Home groups sell more small cars than Operator A", mix_name="Sales\nmix (%)", brand="Operator A", brand2="Large home\ngroups", ring_names=["10 years ago", "FY22", "FY23"], kinds=["Small cars", "Family cars", "Vans", "Repairs and parts", "Others"],
    rings=[[38, 24, 9, 21, 8], [27, 33, 13, 18, 9], [52, 19, 5, 17, 7]],
    source="Source: sample data for this template\nNote: Names are placeholders. {codes}. Replace with the real source and date.", report="Used Car Report  |  Month Year")
ALT = dict(CONTENT, title="Operator C: How One Group Built a Chain of Night Pharmacies", sub="The home market for night pharmacies today looks much like Country B did in 2013", icon="pill", head="The path of Operator C shows how the home market may grow", unit="Operator C sales (USD Mn)",
           note="Operator C **opened first** and still runs **one in six night pharmacies** in Country B", bubble=dict(at=1, text="The largest home group, Operator D, sold USD 21 Mn in 2023"), event=dict(after=0, text="First robot\n(2011)"),
           data=[("FY09", 12), ("FY13", 58), ("FY17", 190), ("FY20", 360), ("2021", 425), ("2022", 515), ("2023", 610)], breaks=[1, 2], growth=(2, 6), margin=[None, None, 11, None, 12, 12, 14], buys=[dict(between=0, share=.5, when="2018", text="Bought the **largest online pharmacy** with 90,000 customers")],
           sites=[(2, 38), (6, 121)], driver_name="Sales drivers", drivers=[("Open all night", "(a third of all sales\ncome after 20:00)"), ("Robots pick the order", "(one person can serve\na whole shop)")], head2="Home stands where Country B was in 2013", cols2=dict(a="CB", b="HM", names=["FY13", "FY23", "FY23"], rows=[("Shops open at night", "3%", "14%", "2%"), ("Drugs sold online", "4%", "19%", "5%")]),
           head3="Home groups sell less personal care than Operator C", brand="Operator C", kinds=["Personal care", "Drugs on order", "Free sale drugs", "Baby care", "Others"], rings=[[22, 41, 23, 8, 6], [31, 34, 19, 9, 7], [12, 45, 17, 19, 7]], report="Pharmacy Report  |  Month Year")
STRESS = dict(CONTENT, drivers=[("Fixed prices in all shops", "(the same online)"), ("Own repair shop at each site", "(two days)"), ("Car loans in every shop", "(paid by the month)")], title="Operator A: How One Group Built the First and Largest Chain of Used Car Shops", buys=[dict(CONTENT["buys"][0], text="Bought the **second largest chain in Region C** with 130+ shops"), CONTENT["buys"][1]], data=[(a, b * 3) for a, b in CONTENT["data"]])
NOTES = ("First mover case. data: 6 to 9 (year, revenue). breaks: gaps in time, by the column they follow. growth: from column, to column. margin: one value or None for each column. sites: (column, number), the change between them is worked out. "
         "buys: a purchase between two site counts, share is how far along. rings: 3 lists in the order of kinds, each adds to 100.")


def bubble(s, x, y, w, h, text, pt=11, r=11, lit=None, gap=1.0):
    rbox(s, x, y, w, h, r, fill="E8EEF7", line=MID, lw=1.25, name="Bubble")
    return rich(s, x + 7, y, w - 14, h, text, pt, INK, lit, align="c", anchor="m", name="Bubble words", gap=gap)


def draw(s, c):
    tabpage(s, c, c["icon"], c["no"])
    side_panel(s, 139, 138, 701, 588)
    dhead(s, 140, 138, 700, c["head"], inset=17)
    unit_line(s, 157, 169, c["unit"], 230)
    D = c["data"]
    n = len(D)
    AX, w = 455, 51
    # columns: the early years stand apart, the later ones close together
    lead = [163, 266, 368]
    st = (775 - 470) / max(1, n - 4) if n > 4 else 0
    xs = [lead[i] if i < 3 else 470 + st * (i - 3) for i in range(n)]
    k = (AX - 197) / max(v for _, v in D)
    one = min([11.5] + [q / 2 for q in range(18, 24) if any(tw(num(v), q / 2, True) >= w - 5 for _, v in D)])      # one size for all figures
    one = max(10, one - .5 if one < 11.5 else one)
    tops = []
    for i, ((t, v), x) in enumerate(zip(D, xs)):
        h = max(5, v * k)
        lit = i == n - 1
        shoulder(s, x, AX, w, h, fill=BLUEBAR if lit else GREYBAR, r=.36, name=f"Column {t}")
        inside = h > 28
        txt(s, x - 15, AX - h + 8 if inside else AX - h - 19, w + 30, 18, num(v), one, WHITE if lit else INK, True, align="c", anchor="m", name="Column value")
        txt(s, x - 15, AX + 3, w + 30, 18, t, 11.5, INK, True, align="c", anchor="m", name="Year")
        tops.append(AX - h)
    seg(s, 157, AX, 839, AX, "8E9298", 1.0, name="Axis")
    for b in c["breaks"]:
        x = (xs[b] + w + xs[b + 1]) / 2
        box(s, x - 5, AX - 3, 10, 6, fill=WHITE, name="Break gap")
        for d in (-3, 3):
            seg(s, x + d - 3, AX + 7, x + d + 3, AX - 7, INK, 1.0, name="Break mark")
    a, b = c["growth"]
    g = rate(D[a][1], D[b][1], year_of_fy(D[b][0]) - year_of_fy(D[a][0]))
    xa = xs[a] + w * .42
    dart(s, [(xa, tops[a] - 3), (xa, 178), (xs[b] - 5, 178)], "4A5565", 1.0, "sysDash", name="Growth path")
    txt(s, (xa + xs[b]) / 2 - 70, 181, 140, 20, f"{g:.0f}% a year", 11.5, INK, True, align="c", anchor="m", name="Growth rate")
    note_box(s, 164, 198, 212, 66, c["note"], 11, "c", inset=8)
    q = c["bubble"]
    bx = min(max(157, xs[q["at"]] + w / 2 - 82), 378 - 164)
    bubble(s, bx, 296, 164, 66, q["text"], 10.5, gap=.93)
    cx = xs[q["at"]] + w / 2
    dart(s, [(cx, 362), (cx, tops[q["at"]] - (4 if AX - tops[q["at"]] > 28 else 21))], MID, 1.25, name="Bubble arrow", kind="arrow")
    e = c["event"]
    ex = (xs[e["after"]] + w + xs[e["after"] + 1]) / 2
    txt(s, ex - 42, 368, 84, 36, e["text"], 11, INK, True, align="c", name="Event", gap=.93)
    shape(s, [(ex - 4, 405), (ex + 4, 405), (ex + 4, 430), (ex + 9.5, 430), (ex, 447), (ex - 9.5, 430), (ex - 4, 430)], fill=BLUEBAR, ang=90, name="Event arrow")
    # margin row
    txt(s, 173, 489, 170, 26, c["margin_name"], 11.5, INK, True, anchor="m", name="Row name")
    for x, v in zip(xs, c["margin"]):
        if v is not None:
            box(s, x - 4, 489, w + 8, 26, fill=NOTEBOX, name="Margin plate")
            txt(s, x - 4, 489, w + 8, 26, f"{v}%", 11.5, INK, align="c", anchor="m", name="Margin")
    for y in (521, 588, 640):
        seg(s, 157, y, 839, y, "B4B7BB", 1.0, name="Row rule")
    # sites
    txt(s, 171, 602, 170, 26, c["sites_name"], 11.5, INK, True, anchor="m", name="Row name")
    S = c["sites"]
    for i, (at, v) in enumerate(S):
        x = xs[at] - 4
        box(s, x, 602, w + 8, 26, fill=NOTEBOX, name="Site plate")
        txt(s, x, 602, w + 8, 26, num(v), 11.5, INK, align="c", anchor="m", name="Sites")
        if i:
            p = xs[S[i - 1][0]] + w + 4
            dart(s, [(p, 615), (x - 1, 615)], "8E9298", 2.0, name="Site arrow")
            at_ = [p + (x - p) * q["share"] for q in c["buys"] if q["between"] == i - 1]      # the purchase arrow, if any
            lab = f"+{num(v - S[i - 1][1])}"
            wl_ = tw(lab, 12, True)
            mx = (p + x) / 2
            if at_ and abs(at_[0] - mx) < wl_ / 2 + 8:
                mx = at_[0] + (wl_ / 2 + 9) * (1 if at_[0] <= mx + 1 else -1)
            txt(s, mx - 40, 594, 80, 20, lab, 12, MID, True, align="c", anchor="m", name="Sites added")
    B = c["buys"]
    for i, q in enumerate(B):
        p, r = xs[S[q["between"]][0]] + w + 4, xs[S[q["between"] + 1][0]] - 4
        x = p + (r - p) * q["share"]
        bw = 240 if i == 0 else 150
        bx = min(max(x - bw * (.49 if i == 0 else .5), 300 if i == 0 else 640), 836 - bw)
        bubble(s, bx, 527, bw, 44, q["text"], 11, gap=.95)
        dart(s, [(x, 571), (x, 612)], MID, 1.25, name="Purchase arrow", kind="arrow")
        txt(s, x - 30, 617, 60, 18, q["when"], 11, INK, True, align="c", anchor="m", name="Purchase year")
    # drivers
    txt(s, 150, 648, 114, 20, c["driver_name"], 11, INK, True, align="c", anchor="m", name="Row name")
    ico(s, "chart-no-axes-combined", 207, 693, 44, MID, 1.6)
    shape(s, [(268, 664), (278, 664), (292, 685), (278, 706), (268, 706), (282, 685)], fill=[(0, "D6E4F4"), (100, "A9C6E8")], ang=0, name="Driver pointer")
    Q = c["drivers"]
    m = len(Q)
    dw = 138 if m > 2 else 190
    st = (812 - 303 - dw) / (m - 1)
    for i, (a_, b_) in enumerate(Q):
        x = 303 + st * i
        rbox(s, x, 645, dw, 76, 12, fill="E8EEF7", line=MID, lw=1.25, name="Driver bubble")
        nl = lines_in(a_, 11, dw - 8, True)
        nb = b_.count("\n") + 1
        hh = nl * lh(11) * .95 + nb * lh(10) * .95
        txt(s, x + 3, 683 - hh / 2, dw - 6, nl * lh(11) * .95, a_, 11, INK, True, align="c", name="Driver head", gap=.95)
        txt(s, x + 3, 683 - hh / 2 + nl * lh(11) * .95, dw - 6, nb * lh(10) * .95, b_, 10, INK, align="c", name="Driver words", gap=.95)
        if i:
            px = x - (st - dw) / 2
            seg(s, px - 7, 682, px + 7, 682, MID, 2.25, name="Plus")
            seg(s, px, 675, px, 689, MID, 2.25, name="Plus")
    # against the home market
    side_panel(s, 862, 138, 476, 220)
    dhead(s, 863, 138, 475, c["head2"], pt=12.5, inset=11)
    T = c["cols2"]
    shape(s, [(1040, 178)] + arc(1240 - 16, 178 + 16, 16, -90, 0, 8) + [(1240, 328), (1040, 328)], fill="E4E6E9", name="Country column")
    shape(s, [(1248, 178)] + arc(1338 - 16, 178 + 16, 16, -90, 0, 8) + [(1338, 328), (1248, 328)], fill="D3E5F7", name="Home column")
    flag_disc(s, 1140, 207, 19, T["a"], NAVY)
    flag_disc(s, 1293, 207, 19, T["b"], MID)
    for y in (236, 282, 328):
        seg(s, 889, y, 1338, y, "8E9298", .75, name="Row rule")
    seg(s, 1039, 174, 1039, 344, MID, 1.25, name="Column rule")
    for (t, a_, b_, d_), y in zip(T["rows"], (249, 295)):
        txt(s, 889, y - 11, 148, 42, t, 11.5, MID, True, anchor="m", name="Row name")
        for x, v in ((1081, a_), (1197, b_), (1293, d_)):
            txt(s, x - 42, y, 84, 20, v, 11.5, INK, align="c", anchor="m", name="Value")
        dart(s, [(1121, y + 10), (1157, y + 10)], MID, 1.75, name="Change arrow", kind="arrow")
    for x, t in zip((1081, 1197, 1293), T["names"]):
        txt(s, x - 40, 331, 80, 18, t, 11.5, INK, True, align="c", anchor="m", name="Year")
    side_panel(s, 862, 380, 476, 346)
    dhead(s, 863, 380, 475, c["head3"], pt=12.5, inset=11)
    txt(s, 880, 414, 100, 36, c["mix_name"], 11, SLATE, True, anchor="m", name="Mix name", gap=.95)
    plate(s, 981, 416, 92, 32, c["brand"], 11, rim="A3B7CC", name="Brand plate")
    txt(s, 1194, 414, 140, 36, c["brand2"], 11, SLATE, True, align="c", anchor="m", name="Home groups", gap=.95)
    seg(s, 880, 453, 1338, 453, "C9CCD1", .75, name="Row rule")
    tones = part_tones(c["kinds"], [BLUE, "33475F", AMBER, TEAL, CORAL])
    for cx, V, t in zip((949, 1108, 1263), c["rings"], c["ring_names"]):
        mids = donut(s, cx, 531, 45, 27.5, V, tones, rim=None, name="Mix slice")
        for v, m_ in zip(V, mids):
            a_ = math.radians(m_)
            txt(s, cx + 61.5 * math.cos(a_) - 24, 531 + 58 * math.sin(a_) - 9, 48, 18, f"{v}%", 10.5, INK, align="c", anchor="m", name="Share")
        txt(s, cx - 70, 614, 140, 18, t, 11.5, INK, True, align="c", anchor="m", name="Ring name")
    seg(s, 1027, 453, 1027, 636, "C9CCD1", .75, name="Ring rule")
    seg(s, 1188, 412, 1188, 636, MID, 1.0, name="Ring rule")
    for y in (610, 636):
        seg(s, 880, y, 1338, y, "C9CCD1", .75, name="Row rule")
    K = c["kinds"]
    for i, t in enumerate(K):
        x, y = (969, 645 + 25 * i) if i < 3 else (1156, 645 + 25 * (i - 3))
        disc(s, x + 8, y + 10, 8, fill=tones[i], name="Legend mark")
        txt(s, x + 24, y, 170, 20, t, 11.5, INK, anchor="m", name="Legend name")
    from avkit import WARN
    for r in c["rings"]:
        if abs(sum(r) - 100) > .5:
            WARN.append("DATA: a ring does not add up to 100")


def year_of_fy(t):
    v = year_of(t)
    return v + 2000 if v < 100 else v


make("first_mover_case", draw, [CONTENT, ALT, STRESS], os.path.dirname(os.path.abspath(__file__)), NOTES)
