"""Six panel evidence page.
Idea: one case, six small proofs. Dashed rules cut the page into six cells, and every cell has its own chart form, so no two
proofs look the same.
Takes 6 to 9 columns, 5 to 9 split bars, 3 sources, 4 to 6 costs, 2 rings and 4 or 5 compared places."""
import os
import sys
sys.path[:0] = [os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "..", "tool", "kits")]
from av_charts import *

CONTENT = dict(
    title="More people reach the age of 75, so care at home has to grow fast", no=10,
    growth=dict(head="The number of people over 75 grows each year,\nand the pace has picked up (Mn)", data=[("2017", 3.1), ("2018", 3.3), ("2019", 3.4), ("2020", 3.6), ("2021", 3.9), ("2022", 4.2), ("2023", 4.5), ("2024", 4.9)],
                text="The number of people over 75 rose by **58%** in 7 years, while beds in care homes rose by only 11%\n**Most new care must be given at home**, and nurses reach few homes today"),
    split=dict(head="Families still carry most of the care, and paid\nnurses reach few homes here\u00b9", kinds=["Family", "Paid nurse", "No help"], rows=[("Country A", [38, 49, 13]), ("Country B", [44, 41, 15]), ("Country C", [51, 37, 12]), ("Country D", [56, 27, 17]), ("Country E", [62, 24, 14]), ("Country F", [67, 14, 19]), ("Home", [71, 8, 21]), ("Country G", [74, 9, 17])], lit="Home"),
    staff=dict(head="New home nurses come from three places\u00b2", keys=("Share who stay for 3 years", "New nurses a year"), icon="house-heart", rows=[("Nursing\ncolleges", 71, 4800), ("Hospital\nteams", 54, 3300), ("Other\ncountries", 38, 1900)]),
    costs=dict(head="Care at home costs far less than a bed\nin a care home\u00b3", note="Home visits or a day centre cost **less than a third** of a bed in a care home, so an early start pays", data=[("Bed in a\ncare home", 790), ("Shared\nhome with\na nurse", 520), ("Night\nnurse at\nhome", 380), ("Day centre\nfor 3 days", 210), ("Home visits\neach day", 140)], unit="Cost of one week (USD)"),
    money=dict(head="Insurers now pay for 24% of care at home,\nand families pay less\u2074", rings=[("2019", "USD 18 Bn", [40, 28, 15, 10, 7]), ("2024", "USD 31 Bn", [30, 26, 24, 12, 8])], kinds=[("Families", "amber"), ("State", "blue"), ("Insurers", "teal"), ("Cities", "violet"), ("Others", "grey")], foot="The share paid by insurers rose from 15% to 24% in five years"),
    places=dict(head="Home nurses see fewer people a day here than in other countries, as they lose time on the road\u2075", data=[("Home", 6), ("Country\nA", 9), ("Country\nB", 11), ("Country\nC", 10), ("Country\nD", 8)], text="Average of {} people\na day", unit="people a day"),
    source="Source: sample data for this template. (1) Survey of families. (2) Nursing register. (3) Price list of 60 providers. (4) Health accounts. (5) Survey of 40 care teams. Replace with the real source and date.")
ALT = dict(CONTENT, title="Cold storage is short in the home market, and small depots cannot fill the gap",
           growth=dict(head="Demand for chilled space (Mn pallets)", data=[("2019", 1.2), ("2020", 1.5), ("2021", 1.7), ("2022", 2.1), ("2023", 2.4), ("2024", 2.9)], text="Demand grew **2.4 times** in 5 years, while space at shared sites only doubled\n**Most of the gap is in large cities**, where land is dear"),
           split=dict(head="Own depots still hold the largest part\nof most kinds of food\u00b9", kinds=["Own depot", "Shared site", "No cooling"], rows=[("Dairy", [58, 36, 6]), ("Meat", [52, 39, 9]), ("Fruit", [41, 28, 31]), ("Fish", [47, 34, 19]), ("Frozen", [24, 74, 2])], lit=None),
           staff=dict(head="New sites come from three kinds of builder\u00b2", keys=("Share in use after 1 year", "New sites a year"), icon="warehouse", rows=[("Storage\ngroups", 82, 24), ("Property\nfunds", 67, 15), ("Food\nmakers", 49, 9)]),
           costs=dict(head="A pallet in a large shared site costs the least\u00b3", note="A large site spreads its power cost, so a pallet costs **less than half** of the price in a small depot", data=[("Small open\ndepot", 27), ("Own depot\nof a maker", 19), ("Middle\nsize site", 15), ("Large\nshared site", 11)], unit="Cost of one pallet a month (USD)"),
           money=dict(head="Online grocers now rent almost a third of the space\u2074", rings=[("2019", "1.2 Mn", [46, 27, 14, 13]), ("2024", "2.4 Mn", [32, 22, 31, 15])], kinds=[("Food makers", "amber"), ("Drug makers", "blue"), ("Online grocers", "teal"), ("Others", "grey")], foot="Rented space in pallets, by kind of client"),
           places=dict(head="The home market has less chilled space for each person than its neighbours\u2075", data=[("Home", 41), ("Country\nA", 96), ("Country\nB", 132), ("Country\nC", 78)], text="Average of {} litres\na person", unit="litres"),
           source="Source: sample data for this template. (1) Survey of 200 food makers. (2) Site register. (3) Price list of 30 operators. (4) Rent contracts. (5) Storage council data. Replace with the real source and date.")
STRESS = dict(CONTENT, title="More people reach the age of 75 each year, so care at home must grow faster", growth=dict(CONTENT["growth"], data=[("2016", 3.0)] + CONTENT["growth"]["data"]),
              split=dict(CONTENT["split"], rows=CONTENT["split"]["rows"] + [("Country H", [79, 5, 16])]), costs=dict(CONTENT["costs"], data=[(a, b * 13) for a, b in CONTENT["costs"]["data"]], unit="Cost of one quarter (USD)"),
              staff=dict(CONTENT["staff"], rows=[("Nursing\ncolleges", 71, 24800), ("Hospital\nteams", 54, 13300), ("Other\ncountries", 38, 11900)]))
NOTES = ("Six panel evidence page. growth: 6 to 9 columns, the last is lit. split: 5 to 9 rows of three shares that add to 100. staff: 3 rows (name, share, count), the arcs of the half ring follow the counts. costs: 4 to 6. "
         "money: two rings of 4 or 5 shares that add to 100. places: the first is lit, the average of the others is worked out.")


def draw(s, c):
    plainpage(s, c, c["no"])
    for x in (474, 926):
        dashes(s, x, 148, x, 734)
    for a, b in ((39, 454), (494, 906), (946, 1361)):
        dashes(s, a, 443, b, 443)
    # 1: columns and the framed line
    q = c["growth"]
    sec(s, 38, 147, 430, q["head"], 13.5)
    D = q["data"]
    n = len(D)
    st = 411 / n
    xs = [41 + st * (i + .5) for i in range(n)]
    vbars(s, xs, 283, 63 / max(v for _, v in D), [v for _, v in D], min(34, st * .62), SOFT["blue"], names=[t for t, _ in D], npt=11, bold=(n - 1,), axis=(39, 454))
    x, v = xs[-1], D[-1][1]
    h = 63
    box(s, x - min(34, st * .62) / 2, 283 - h, min(34, st * .62), h, fill=MID, name="Lit column")
    dash_box(s, 39, 326, 415, 101, MID, 1.1, 3, name="Text frame")
    a, *subs = q["text"].split("\n")                              # one statement and, under it, what follows from it
    h1 = rlines(a, 11.5, 393) * lh(11.5) * 1.02
    hs = [rlines(t, 11.5, 365) * lh(11.5) * 1.02 for t in subs]
    y = 376.5 - (h1 + sum(hs) + 7 * len(subs)) / 2
    rich(s, 50, y, 397, h1 + 2, a, 11.5, INK, name="Frame words", gap=1.02)
    y += h1 + 7
    for t, hh in zip(subs, hs):
        disc(s, 57, y + lh(11.5) / 2, 3, line=MID, lw=1.0, name="Sub mark")
        rich(s, 78, y, 369, hh + 2, t, 11.5, INK, name="Frame words", gap=1.02)
        y += hh + 7
    # 2: split bars
    q = c["split"]
    sec(s, 492, 147, 420, q["head"], 13.5)
    R = q["rows"]
    st = 185 / len(R)
    tones = [SOFT["amber"], SOFT["blue"], "D2D5D9"]
    for i, (t, V) in enumerate(R):
        y = 213 + st * (i + .5)
        shares_ok(V, t)
        lit = t == q["lit"]
        txt(s, 490, y - 10, 86, 20, t, 11, MID if lit else INK, lit, align="r", anchor="m", name="Row name")
        x = 585
        for v, tone in zip(V, tones):
            w = 212 * v / 100
            box(s, x, y - 7.5, w, 15, fill=tone, name="Split bar")
            if tw(f"{v}", 10) < w - 2:
                txt(s, x, y - 9, w, 18, v, 10, INK, align="c", anchor="m", name="Share")
            x += w
    seg(s, 585, 213, 585, 400, "C9CCD1", .9, name="Axis")
    for v in (0, 50, 100):
        txt(s, 585 + 2.12 * v - 25, 402, 50, 18, f"{v}%", 10.5, INK, align="c", anchor="m", name="Scale")
    for i, (t, tone) in enumerate(zip(q["kinds"], tones)):
        key(s, 814, 264 + 28 * i, t, tone, 11)
    # 3: half ring and rows
    q = c["staff"]
    sec(s, 947, 147, 420, q["head"], 13.5)
    a = key_w(q["keys"][0], 10.5) + 8
    disc(s, 956, 205, 5, line=TEAL, lw=2.25, name="Legend ring")
    txt(s, 974, 195, a + 6, 20, q["keys"][0], 10.5, INK, anchor="m", name="Legend name")
    b = 974 + tw(q["keys"][0], 10.5) + 26
    box(s, b, 200, 16, 10, fill="E3E6EA", name="Legend plate")
    txt(s, b + 24, 195, 170, 20, q["keys"][1], 10.5, INK, anchor="m", name="Legend name")
    R = q["rows"]
    tot = float(sum(r[2] for r in R))
    ang, cx, cy = -90.0, 962, 328
    hues = ["teal", "blue", "amber"]
    for i, (t, sh_, k) in enumerate(R):
        a1 = ang + 180 * k / tot
        m = math.radians((ang + a1) / 2)
        ring_part(s, cx, cy, 82, 60, ang + 1, a1 - 1, SOFT[hues[i]], name=f"Arc {t}")
        y = (258, 328, 398)[i]
        px, py = cx + 82 * math.cos(m), cy + 82 * math.sin(m)
        poly(s, [(p / G, r / G) for p, r in ((px + 4, py), (1082, y))], close=False, line="A4A9AF", lw=.9, dash="dash", name="Link")
        txt(s, 1088, y - 22, 116, 44, t, 11.5, INK, True, anchor="m", name="Source name", gap=.95)
        e_ = 1088 + max(tw(z, 11.5, True) for z in t.split("\n")) + 7
        o = 28 if i == 1 else 0                                      # the middle row follows the curve
        for p, r in ((e_, 1192 + o), (1252 + o, 1267 + o)):
            if r - p > 8:
                dashes(s, p, y, r, y)
        donut(s, 1222 + o, y, 27, 20.5, [sh_, 100 - sh_], [HUE[hues[i]][1], "ECEEF1"], rim=None, name="Small ring")
        txt(s, 1197 + o, y - 10, 50, 20, f"{sh_}%", 11, INK, True, align="c", anchor="m", name="Share")
        box(s, 1269 + o, y - 15, 64, 30, fill="E3E6EA", name="Count plate")
        txt(s, 1269 + o, y - 15, 64, 30, num(k), 12.5, INK, True, align="c", anchor="m", name="Count")
        ang = a1
    disc(s, 981, 328, 35, fill=NAVY, name="Icon disc")
    ico(s, q["icon"], 981, 328, 42, WHITE, 1.5)
    # 4: costs with long names
    q = c["costs"]
    sec(s, 38, 470, 430, q["head"], 13.5)
    D = q["data"]
    n = len(D)
    st = 415 / n
    # the note stands at the right, over the low columns, as far to the left as it can go
    k, nx = 118 / max(v for _, v in D), 228
    for full, j in ((f, j) for f in range(118, 88, -4) for j in range(1, n)):
        k, nx = full / max(v for _, v in D), 39 + st * (j - .5) + 37
        if 454 - nx > 170 and 519 + rlines(q["note"], 10.5, 454 - nx) * lh(10.5) + 3 <= min(662 - v * k - 21 for _, v in D[j:]):
            break
    rich(s, nx, 519, 454 - nx, 72, q["note"], 10.5, INK, name="Chart note")
    vbars(s, [39 + st * (i + .5) for i in range(n)], 662, k, [v for _, v in D], 47, SOFT["amber"], names=[t for t, _ in D], npt=10, nw=st - 2, ny=5, axis=(39, 454))
    keys(s, 246, 731, [(q["unit"], SOFT["amber"])], 11)
    # 5: two rings
    q = c["money"]
    sec(s, 490, 470, 425, q["head"], 13.5)
    tones = [SOFT[h] for _, h in q["kinds"]]
    for (yr, tot, V), cx in zip(q["rings"], (565, 723)):
        shares_ok(V, yr)
        txt(s, cx - 60, 523, 120, 20, yr, 12, INK, True, align="c", anchor="m", name="Ring year")
        for v, m in zip(V, donut(s, cx, 622, 72, 38, V, tones, lw=1, name="Ring slice")):
            m = math.radians(m)
            if v >= 5:
                txt(s, cx + 55 * math.cos(m) - 20, 622 + 55 * math.sin(m) - 9, 40, 18, f"{v}%", 10, INK, align="c", anchor="m", name="Share")
        txt(s, cx - 36, 602, 72, 40, tot.replace(" ", "\n", 1), 11.5, INK, True, align="c", anchor="m", name="Ring total", gap=.95)
    y = 622 - 13 * (len(q["kinds"]) - 1)
    for t, h in q["kinds"]:
        key(s, 812, y, t, SOFT[h], 11)
        y += 26
    txt(s, 490, 710, 420, 20, q["foot"], 11, INK, align="c", anchor="m", name="Panel foot")
    # 6: columns with a bracket
    q = c["places"]
    sec(s, 947, 470, 415, q["head"], 13.5)
    D = q["data"]
    n = len(D)
    st = 413 / n
    xs = [947 + st * (i + .5) for i in range(n)]
    k = 88 / max(v for _, v in D)
    vbars(s, xs, 690, k, [v for _, v in D], 50, [MID] + [SOFT["blue"]] * (n - 1), names=[t for t, _ in D], npt=11, nw=st - 2, ny=5, bold=(0,), axis=(947, 1360))
    O = [v for _, v in D[1:]]
    av = sum(O) / len(O)
    bracket(s, xs[1] - 25, xs[-1] + 25, 576, 6, q["text"].format(num(av, 0 if av == int(av) else 1)).replace("\n", " "), 11.5)


make("six_panel_evidence", draw, [CONTENT, ALT, STRESS], os.path.dirname(os.path.abspath(__file__)), NOTES)
