"""Segment profile rows.
Idea: one row for each segment, with a turned coloured strip at its left end. Every row answers the same questions from left to
right: who is in it, how large it is, what drives it and where the money goes. Each cell can hold its own kind of chart.
Takes 2 rows of 3 or 4 cells. Cell kinds: names, cols, bars, stack, share, combo, ring, points."""
import os
import sys
sys.path[:0] = [os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "..", "tool", "kits")]
from av_charts import *


def names(letter, k, head, word="Brand {}"):
    return dict(kind="names", x=92, w=197, head=head, items=[word.format(f"{letter}{i + 1}") for i in range(k)])


CONTENT = dict(
    title="Six food segments grow faster than the market (1/3)", no=19,
    rows=[dict(name="Plant Based Food", hue="amber", cells=[
        names("A", 8, "Leading makers of\nplant based food"),
        dict(kind="cols", x=334, w=266, head="Shops that sell plant based\nfood (thousand)", tone="amber", data=[("2022", 38), ("2023", 47), ("2024", 55), ("2030", 190)], lit=3, wide=True, leap=2),
        dict(kind="points", x=638, w=388, head="What drives it", items=["**One home in four** now buys plant based food each month, and most of them still eat meat", "Large makers have spent **USD 640 Mn** on new factories since 2021, so prices fell by a quarter", "School and hospital kitchens must offer **one plant based meal a day** from 2026"]),
        dict(kind="cols", x=1060, w=300, head="Money put into new factories\nin each period", tone="blue", data=[("2012-2017", 210), ("2018-2023", 880), ("2024-2030", 2450)], leap=0, digits=0, key="Money for factories (USD Mn)")]),
        dict(name="Ready Meals", hue="teal", cells=[
            names("B", 8, "Leading makers of\nready meals"),
            dict(kind="cols", x=334, w=496, head="Sales of chilled ready meals by type in 2030 (expected)", tone="blue", data=[("Pasta", 17), ("Soups", 6), ("Salads", 9), ("Rice dishes", 13), ("Pies", 4)], key="Sales (USD Bn)", key_at="top"),
            dict(kind="points", x=898, w=462, head="What drives it", items=["More people live alone, and **six in ten** of them cook less than four times a week", "Chilled meals now stay fresh for **twelve days**, twice as long as in 2018, so small shops can stock them", "Food chains have cut the salt and sugar in their own brands, which won back **older buyers**"])])],
    source="Source: sample data for this template. Figures for years after 2024 are expected values. Replace with the real source and date.")
ALT = dict(CONTENT, title="Six food segments grow faster than the market (2/3)", no=20, rows=[
    dict(name="Specialty Coffee", hue="amber", cells=[
        names("C", 4, "Leading coffee\nchains"),
        dict(kind="bars", x=334, w=296, head="Where new coffee shops will\nopen by 2030 (number)", tone="amber", data=[("Airports", 140), ("Hospitals", 210), ("Office towers", 320), ("Smaller towns", 460), ("Train stations", 520), ("Main streets", 810)]),
        dict(kind="points", x=655, w=370, head="What drives it", items=["Coffee drinkers under 30 pay **a third more** for a cup from a farm that they know by name", "Small roasters now sell half of their beans **by subscription**, so they can plan each harvest and pay farms early"]),
        dict(kind="combo", x=1067, w=293, head="Money and deals in the segment", data=[("2019", 40, 21), ("2020", 65, 26), ("2021", 190, 38), ("2022", 150, 35), ("2023", 240, 44), ("2024", 420, 41)], key="Money (USD Mn)", key2="Deals")]),
    dict(name="Smart Farming", hue="teal", cells=[
        names("D", 6, "Leading makers of\nfarm sensors"),
        dict(kind="stack", x=334, w=360, head="Farm land with sensors", lead="**Nine in ten new tractors** should carry sensors\nin 2035, against two in ten in 2020", parts=[("Grain", "teal"), ("Rice", "blue"), ("Fruit", "amber"), ("Vegetables", "grey")], data=[("2020", [3, 1, 1, 1]), ("2025", [5, 2, 3, 2]), ("2030", [10, 5, 5, 4]), ("2035", [16, 9, 8, 8])], shares=[22, 41, 66, 90], top=60, unit="Mn hectares", line="Share of new tractors with sensors", unit2="% of tractors"),
        dict(kind="points", x=725, w=320, head="What drives it", lead="The national farm data plan", items=["From 2025, the state pays **40% of the price** of the first sensors on small farms", "Water use must be reported each month, and a sensor does it **without paper work**", "Banks lend at a **lower rate** to farms that share their harvest data"]),
        dict(kind="share", x=1067, w=293, head="Less water is lost on farms\nwith sensors", lead="Sensors cut the water that is lost\n**from 44% to 27%** of the total", data=[("Farms without\nsensors", 44), ("Farms with\nsensors", 27)], key="Share of water that is lost")])])
STRESS = dict(CONTENT, title="Six food segments grow much faster than the food market as a whole (3/3)", no=21, rows=[
    dict(name="Premium Pet Food", hue="amber", cells=[
        names("E", 8, "Leading makers of\npremium pet food", "Pet Kitchen {} Foods"),
        dict(kind="cols", x=341, w=258, head="Owners who buy premium\nfood, by age of the owner", tones=["teal", "blue"], data=[("Under 35 years", 46), ("Over 35 years", 29)], fmt="{}%"),
        dict(kind="points", x=638, w=330, head="What drives it", items=["Owners now read the label of a pet meal as closely as the label of their own food, and **two in three** avoid added sugar", "Clinics advise **special meals** for older pets, which sell at twice the normal price"]),
        dict(kind="ring", x=1006, w=354, head="Where owners buy premium pet food", parts=[("Pet shops and\nsupermarkets", 48, "blue"), ("Online shops with\nmonthly delivery", 37, "teal"), ("Animal clinics", 15, "amber")])]),
    dict(name="Health Drinks", hue="teal", cells=[
        names("F", 8, "Leading makers of\nhealth drinks", "Sport Drink {} Group"),
        dict(kind="cols", x=341, w=297, head="Sales have grown more than\nfour times", lead="Drinks with added protein have moved out\nof gyms into **most supermarkets**", tone="blue", data=[("2016", 1370), ("2024", 5840)], key="USD Mn", key_at="left"),
        dict(kind="points", x=664, w=362, head="What drives it", items=["Three buyers in ten now **replace one meal a day** with a drink, most often at lunch", "A new label rule lets makers state **the health effect** on the front of the pack after one full trial"]),
        dict(kind="cols", x=1058, w=302, head="Share of supermarkets that sell\nhealth drinks", tone="teal", data=[("2019", 22), ("2020", 31), ("2021", 45), ("2022", 58), ("2023", 71), ("2024", 83)], fmt="{}%")])])
NOTES = ("Segment profile rows. rows: 2 (name, hue, cells). Every cell has a kind, x, w and a head. names: 4, 6 or 8 names through the logo helper. cols: 2 to 6 columns, leap = the column where the arrow starts, the multiple is worked out. "
         "bars: 4 to 7. stack: parts for each year, top = the end of the left scale, shares = the line on the right scale. share: 100% columns with one lit part. combo: money as columns and a count as a line. ring: 2 to 4 shares that add to 100. points: 2 or 3.")


def c_names(s, q, y0, y1, hue):
    I = q["items"]
    n = len(I) // 2
    ch = (y1 - y0) / n
    for i, t in enumerate(I):
        r, k = divmod(i, 2)
        cy = y0 + ch * (r + .5)
        plate(s, (96, 199)[k], cy - min(22, ch / 2 - 6), 86, min(44, ch - 12), t, 11, rim="C3CCD6")
    for r in range(n):
        seg(s, 191, y0 + ch * r + (0 if r == 0 else 6), 191, y0 + ch * (r + 1) - (0 if r == n - 1 else 6), "A4A9AF", .9, name="Cell rule")
        if r:
            for a, b in ((92, 186), (195, 289)):
                seg(s, a, y0 + ch * r, b, y0 + ch * r, "A4A9AF", .9, name="Cell rule")


def lead_of(s, q, y0):
    if not q.get("lead"):
        return y0
    t = q["lead"]
    k = rlines(t, 11.5, q["w"])
    rich(s, q["x"], y0 + 2, q["w"], k * lh(11.5) + 3, t, 11.5, INK, name="Cell lead")
    return y0 + k * lh(11.5) + 8


def c_cols(s, q, y0, y1, hue):
    x, w, D = q["x"], q["w"], q["data"]
    top = lead_of(s, q, y0)
    n = len(D)
    kb = q.get("key") and q.get("key_at", "foot") == "foot"
    base = y1 - 27 - (27 if kb else 0)
    fmt = q.get("fmt", "{}")
    if q.get("wide"):                                       # the last column stands apart
        st = (w - 40) / (n + .55)
        xs = [x + 12 + st * (i + .5) for i in range(n - 1)] + [x + w - 12 - st * .5]
    else:
        st = w / n
        xs = [x + st * (i + .5) for i in range(n)]
    bw = min(54, st * .6)
    lp = q.get("leap")
    room = 24 + (22 if lp is not None else 0) + (24 if q.get("key_at") else 0)
    k = (base - top - room) / max(v for _, v in D)
    if q.get("tones"):
        tones = [SOFT[t] for t in q["tones"]]
    else:
        tones = [SOFT[q["tone"]]] * n
    if q.get("lit") is not None:
        tones[q["lit"]] = HUE[q["tone"]][1]
    T = vbars(s, xs, base, k, [v for _, v in D], bw, tones, fmt, 11.5, [t for t, _ in D], 11.5, st + (6 if q.get("wide") else -2), 5, axis=(x, x + w))
    if lp is not None:
        y = T[-1] - lh(11.5) / 2 - 2
        end = xs[-1] - tw(fmt.format(num(D[-1][1])), 11.5) / 2 - 6
        leap(s, xs[lp], T[lp] - lh(11.5) - 8, y, end, times(D[lp][1], D[-1][1], q.get("digits", 1)), 14)
    if kb:
        keys(s, x + w / 2, y1 - 9, [(q["key"], tones[0])], 11.5)
    elif q.get("key_at") == "top":
        key(s, x + w - key_w(q["key"], 11.5) - 4, top + 12, q["key"], tones[0], 11.5)
    elif q.get("key"):
        key(s, x + 20, top + 12, q["key"], tones[0], 11.5)


def c_bars(s, q, y0, y1, hue):
    D = q["data"]
    nw = max(tw(t, 11) for t, _ in D) + 6
    ax = q["x"] + nw + 12
    k = (q["x"] + q["w"] - ax - tw(num(max(v for _, v in D)), 11.5) - 12) / max(v for _, v in D)
    hbars(s, ax, y0 + 4, y1 - 2, D, k, SOFT[q["tone"]], 23, 11.5, "{}", nw)


def c_points(s, q, y0, y1, hue):
    if q.get("lead"):
        txt(s, q["x"], y0 + 6, q["w"], 24, q["lead"], 12, INK, True, anchor="m", name="Cell lead")
        y0 += 28
    n = len(q["items"])
    h = sq_height(q["items"], 11.5, q["w"], 0, 20, 1.1)
    marks_mid(s, q["x"], y0 + 6, y1 - 2, q["w"], q["items"], 11.5, min(24, (y1 - y0 - 16 - h) / max(1, n - 1)), 1.1)


def c_combo(s, q, y0, y1, hue):
    x, w, D = q["x"], q["w"], q["data"]
    n = len(D)
    st = w / n
    xs = [x + st * (i + .5) for i in range(n)]
    base = y1 - 54
    A, B = [d[1] for d in D], [d[2] for d in D]
    vbars(s, xs, base, 78 / max(A), A, 27, SOFT["blue"], names=[d[0] for d in D], npt=11.5, nw=st, ny=5, axis=(x, x + w))
    f = lambda v: y0 + 66 - 40 * (v - min(B)) / (max(B) - min(B))
    pts = [(a, f(b)) for a, b in zip(xs, B)]
    poly(s, [(a / G, b / G) for a, b in pts], close=False, line=TEAL, lw=1.75, name="Count line")
    for (a, b), v in zip(pts, B):
        disc(s, a, b, 4, fill=WHITE, line=TEAL, lw=1.5, name="Count point")
        txt(s, a - 25, b - 24, 50, 18, v, 11.5, INK, align="c", anchor="m", name="Count")
    wd = key_w(q["key"], 11.5) + key_w(q["key2"], 11.5) + 40 + 12
    a = x + (w - wd) / 2
    a = key(s, a, y1 - 9, q["key"], SOFT["blue"], 11.5) + 34
    seg(s, a, y1 - 9, a + 20, y1 - 9, TEAL, 1.75, name="Legend line")
    disc(s, a + 10, y1 - 9, 3.5, fill=WHITE, line=TEAL, lw=1.5, name="Legend point")
    txt(s, a + 26, y1 - 19, 100, 20, q["key2"], 11.5, INK, anchor="m", name="Legend name")


def c_stack(s, q, y0, y1, hue):
    x, w, D = q["x"], q["w"], q["data"]
    top = lead_of(s, q, y0) + 4
    a = x + 22
    P = q["parts"]
    m = -(-len(P) // 2)
    for i, (t, h) in enumerate(P):
        key(s, a + 170 * (i % 2), top + 6 + 18 * (i // 2), t, SOFT[h], 10.5)
    y = top + 6 + 18 * m
    seg(s, a - 7, y, a + 15, y, MID, 1.75, name="Legend line")
    disc(s, a + 4, y, 3.5, fill=WHITE, line=MID, lw=1.5, name="Legend point")
    txt(s, a + 21, y - 10, 280, 20, q["line"], 10.5, INK, anchor="m", name="Legend name")
    base, head = y1 - 24, y + 28
    x0, x1 = x + 54, x + w - 60
    n = len(D)
    st = (x1 - x0) / n
    tot = [sum(V) for _, V in D]
    ax = q["top"]
    k = (base - head) / ax
    for i in range(5):
        y = base - (base - head) * i / 4
        txt(s, x0 - 40, y - 9, 34, 18, num(ax * i / 4), 10.5, INK, align="r", anchor="m", name="Left scale")
        txt(s, x1 + 6, y - 9, 40, 18, f"{25 * i}%", 10.5, INK, anchor="m", name="Right scale")
    turn(s, x + 7, (base + head) / 2, 100, 18, q["unit"], 10.5, name="Left axis title")
    turn(s, x + w - 8, (base + head) / 2, 100, 18, q["unit2"], 10.5, ang=90, name="Right axis title")
    pts = []
    for i, (t, V) in enumerate(D):
        cx = x0 + st * (i + .5)
        y = base
        for v, (_, h) in zip(V, q["parts"]):
            box(s, cx - 13, y - v * k, 26, v * k, fill=SOFT[h], name=f"Stack {t}")
            y -= v * k
        txt(s, cx - st / 2, base + 4, st, 20, t, 11, INK, align="c", anchor="m", name="Year")
        pts.append((cx, base - (base - head) * q["shares"][i] / 100, q["shares"][i]))
    seg(s, x0, base, x1, base, "C9CCD1", .9, name="Axis")
    poly(s, [(a_ / G, b / G) for a_, b, _ in pts], close=False, line=MID, lw=1.75, name="Share line")
    for a_, b, v in pts:
        disc(s, a_, b, 4, fill=WHITE, line=MID, lw=1.5, name="Share point")
        txt(s, a_ - 28, b - 25, 56, 18, f"{v}%", 11.5, INK, True, align="c", anchor="m", name="Share")


def c_share(s, q, y0, y1, hue):
    x, w, D = q["x"], q["w"], q["data"]
    top = lead_of(s, q, y0) + 8
    n = len(D)
    st = w / n
    base = y1 - 64
    for i, (t, v) in enumerate(D):
        cx = x + st * (i + .5)
        h = (base - top) * v / 100
        box(s, cx - 28, top, 56, base - top - h, fill=SOFT["blue"], name="Rest")
        box(s, cx - 28, base - h, 56, h, fill=SOFT["teal"], name="Lit part")
        txt(s, cx - 28, (top + base - h) / 2 - 10, 56, 20, f"{100 - v}%", 11.5, INK, align="c", anchor="m", name="Share")
        txt(s, cx - 28, base - h / 2 - 10, 56, 20, f"{v}%", 11.5, INK, True, align="c", anchor="m", name="Share")
        txt(s, cx - st / 2, base + 4, st, 36, t, 11, INK, align="c", anchor="m", name="Column name", gap=.95)
    seg(s, x + 10, base, x + w - 10, base, "C9CCD1", .9, name="Axis")
    keys(s, x + w / 2, y1 - 8, [(q["key"], SOFT["teal"])], 11)


def c_ring(s, q, y0, y1, hue):
    x, P = q["x"], q["parts"]
    shares_ok([p[1] for p in P], q["head"])
    cy = (y0 + y1) / 2 - 2
    M = donut(s, x + 78, cy, 70, 28, [p[1] for p in P], [SOFT[p[2]] for p in P], name="Ring slice")
    for p, m in zip(P, M):
        m = math.radians(m)
        txt(s, x + 78 + 50 * math.cos(m) - 25, cy + 50 * math.sin(m) - 10, 50, 20, f"{p[1]}%", 11.5, INK, align="c", anchor="m", name="Share")
    st = 54
    for i, p in enumerate(P):
        y = cy + st * (i - (len(P) - 1) / 2)
        box(s, x + 176, y - 4, 8, 8, fill=SOFT[p[2]], name="Legend mark")
        txt(s, x + 190, y - 20, q["w"] - 190, 40, p[0], 11.5, INK, anchor="m", name="Legend name")


KINDS = dict(names=c_names, cols=c_cols, bars=c_bars, points=c_points, combo=c_combo, stack=c_stack, share=c_share, ring=c_ring)


def draw(s, c):
    plainpage(s, c, c["no"])
    for q, (y0, y1) in zip(c["rows"], ((135, 411), (464, 740))):
        box(s, 39, y0, 35, y1 - y0, fill=SOFT[q["hue"]], name="Side strip")
        turn(s, 56.5, (y0 + y1) / 2, y1 - y0 - 10, 30, q["name"], 13.5, HEADC, bold=True, name="Side name")
        seg(s, 92, y0 + 45, 1361, y0 + 45, "B5BAC0", .9, name="Head rule")
        for u in q["cells"]:
            txt(s, u["x"], y0 - 2, u["w"] + 8, 45, u["head"], 13, HEADC, True, anchor="m", name="Cell head", gap=.95)
            KINDS[u["kind"]](s, u, y0 + 54, y1, q["hue"])
    dashes(s, 39, 437, 1361, 437)


make("segment_profile_rows", draw, [CONTENT, ALT, STRESS], os.path.dirname(os.path.abspath(__file__)), NOTES)
