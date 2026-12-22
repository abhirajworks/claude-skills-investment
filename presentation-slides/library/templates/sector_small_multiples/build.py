"""Sector small multiples.
Idea: one column for each sector and one row for each question, so the eye compares the same small line, ring and name set
across sectors. Total columns can be tinted, with one summary bar panel under them. Takes 4 to 6 columns."""
import os
import sys
sys.path[:0] = [os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "..", "tool", "kits")]
from av_charts import *

OPS = ["Group " + a for a in "ABCDEFGHIJKLMNOPQR"]
CONTENT = dict(
    title="City venues drew 9.6 million visits in 2024, and most of them gain members (1/2)", unit="{} thousand",
    rows=["Visits\nin 2024¹", "Members\n(thousand)²", "Who comes³", "Venues"],
    owners=["Families", "Tourists", "Schools", "Students", "Firms", "Clubs", "Older people", "Others"],
    cols=[dict(name="Museums", icon="landmark", assets=1860, years=["2018", "2019", "2020", "2021", "2022", "2023", "2024"], value=[41, 47, 23, 29, 44, 58, 71],
               mix=[21, 32, 17, 9, 3, 4, 8, 6], groups=[f"Museum {x}" for x in "ABCD"]),
          dict(name="Animal parks", icon="bird", assets=1320, years=["2022", "2023", "2024"], value=[64, 83, 97], mix=[47, 14, 21, 3, 2, 4, 6, 3], groups=["Park A", "Park B", "Park C"]),
          dict(name="Theatres", icon="drama", assets=940, years=["2016", "2017", "2018", "2019", "2020", "2021", "2022", "2023", "2024"],
               value=[13, 15, 19, 25, 9, 11, 26, 33, 38], mix=[13, 16, 9, 19, 8, 4, 24, 7], groups=[f"Stage {x}" for x in "ABCDEFGHI"]),
          dict(name="Pools", icon="waves", assets=2410, years=["2016", "2017", "2018", "2019", "2020", "2021", "2022", "2023", "2024"],
               value=[88, 92, 97, 103, 61, 66, 94, 108, 104], mix=[33, 1, 25, 8, 2, 13, 14, 4], groups=["Pool A", "Pool B"]),
          dict(name="Libraries", icon="book-open", assets=3050, years=["2021", "2022", "2023", "2024"], value=[134, 168, 203, 231], mix=[27, 1, 19, 28, 0, 2, 17, 6],
               groups=["Library A", "Library B", "Library C"])],
    source="(1) Paid and free visits in the calendar year, with school groups counted by child. (2) People with a yearly card at the end of each year, shown from the first year with a card. (3) Based on a survey of 200 visitors "
           "at each venue in the same year. Replace with the real source, notes and dates.")
ALT = dict(CONTENT, title="City venues: libraries and pools fill the day, cinemas and theatres the evening (2/2)",
           cols=[dict(name="Gardens", icon="flower-2", assets=870, years=["2022", "2023", "2024"], value=[18, 25, 29], mix=[31, 22, 6, 5, 1, 3, 29, 3], groups=["Garden A", "Garden B"]),
                 dict(name="Cinemas", icon="clapperboard", assets=1180, years=["2019", "2020", "2021", "2022", "2023", "2024"], value=[52, 31, 27, 39, 48, 46],
                      mix=[26, 4, 3, 38, 2, 1, 19, 7], groups=["Cinema A", "Cinema B", "Cinema C"]),
                 dict(name="Ice rinks", icon="snowflake", assets=310, years=["2021", "2022", "2023", "2024"], value=[7, 9, 14, 13], mix=[36, 3, 24, 12, 1, 19, 2, 3], groups=["Rink A"]),
                 dict(name="Concerts", icon="music", assets=620, years=["2017", "2018", "2019", "2020", "2021", "2022", "2023", "2024"], value=[21, 23, 27, 11, 13, 24, 32, 36],
                      mix=[8, 21, 2, 26, 12, 3, 20, 8], groups=["Hall A", "Hall B"]),
                 dict(name="Day venues", icon="sun", total=True, assets=9510, years=["2018", "2019", "2020", "2021", "2022", "2023", "2024"], value=[138, 150, 84, 229, 388, 477, 532],
                      mix=[30, 11, 19, 14, 1, 6, 14, 5]),
                 dict(name="Evening venues", icon="moon", total=True, assets=3050, years=["2016", "2017", "2018", "2019", "2020", "2021", "2022", "2023", "2024"],
                      value=[13, 36, 42, 104, 51, 58, 98, 127, 133], mix=[19, 11, 7, 27, 6, 4, 19, 7])],
           summary=dict(head="Visits by visitor\n(thousand)", keys=["Day", "Evening"], bars=[("Clubs", 528, 127), ("Tourists", 1026, 337), ("Older people", 1336, 580), ("Students", 1297, 825), ("Families", 2900, 590)]))
STRESS = dict(CONTENT, title="City venues drew more than a hundred million visits, and most of them gain members", cols=[dict(q, assets=q["assets"] * 11, value=[v * 11 for v in q["value"]], groups=q["groups"][:8]) for q in CONTENT["cols"]] +
              [dict(name="Concert halls", icon="music", assets=6820, years=["2022", "2023", "2024"], value=[275, 352, 407], mix=[8, 21, 2, 26, 12, 3, 20, 8], groups=["Hall A", "Hall B"])])
NOTES = ("Sector small multiples. cols: 4 to 6, up to 6 with totals (total=True tints the column, summary draws the bars under them). value: 3 to 9 points, one for each entry of years. mix: one share for each owner, "
         "in the order of owners, adds up to 100. groups: up to 12 names.")
TONES = ["1B3557", BLUE, TEAL, AMBER, "D3D6DA", CORAL, "A3A8AF", VIOLET]


def draw(s, c):
    leaf(s, c, 22, src_y=732, src_w=1085)
    n = len(c["cols"])
    tots = [q for q in c["cols"] if q.get("total")]
    X0, X1 = 158, 1321 if n <= 5 else 1372
    if tots:                                             # totals are a little wider, as they hold the sums
        a = (X1 - X0) / (n - len(tots) + len(tots) * 1.26)
        ws = [a * (1.26 if q.get("total") else 1) for q in c["cols"]]
    else:
        ws = [(X1 - X0) / n] * n
    xs = [X0 + sum(ws[:i]) for i in range(n + 1)]
    ys = [170, 219, 413, 540, 664]
    for i, t in enumerate(c["rows"]):
        box(s, 42, ys[i], 111, ys[i + 1] - ys[i], fill="D9DBDE", name="Row label box")
        if i:
            seg(s, 45, ys[i], 151, ys[i], WHITE, 1.5, name="Row label rule")
        txt(s, 45, ys[i], 105, ys[i + 1] - ys[i], t, 11.5, INK, True, align="c", anchor="m", name="Row label", gap=.95)
    for i, q in enumerate(c["cols"]):
        x, w = xs[i], ws[i]
        tone = {0: NAVY, 1: STEEL, 2: "7C98C2"}[(tots.index(q) + 1) if q.get("total") else 0]
        if q.get("total"):
            box(s, x + 2, 170, w - 6, 367, fill=["E3EBF4", "D7E4F4"][tots.index(q) % 2], name="Total tint")
        r = 8
        shape(s, [(x, 170), (x, 128 + r)] + arc(x + r, 128 + r, r, 180, 270, 6) + arc(x + w - 6 - r, 128 + r, r, 270, 360, 6) + [(x + w - 6, 170)], fill=tone, name="Sector head")
        nw = tw(q["name"], 14, True) + 4
        hx = x + (w - 6 - nw - 38) / 2
        ico(s, q["icon"], hx + 14, 149, 30, WHITE, 1.1)
        txt(s, hx + 38, 128, nw, 42, q["name"], 14, WHITE, True, anchor="m", name="Sector name")
    for y in ys[1:]:
        seg(s, 158, y, xs[-1] - 3, y, RULE if y != ys[-1] or not tots else "FFFFFF", 1.0, name="Row rule")
    for i in range(1, n + 1):
        if not (tots and c["cols"][i - 1].get("total")):
            seg(s, xs[i] - 3, 158, xs[i] - 3, 666, RULE, .75, name="Column rule")
    for i, q in enumerate(c["cols"]):
        x, w = xs[i], ws[i] - 6
        mx = x + w / 2
        txt(s, x + 4, 170, w - 8, 49, c["unit"].format(num(q["assets"])), 13.5, INK, align="c", anchor="m", name="Assets")
        txt(s, x + 4, 227, w - 8, 22, c["unit"].format(num(q["value"][-1])), 13.5, INK, align="c", anchor="m", name="Latest value")
        # the small line
        m = len(q["value"])
        many = m > 4 or w / m < 50
        AX = 368 if many else 386
        pad = 22 if m > 6 else 26 if m > 4 else 34
        a, b = x + 14 + (8 if m > 6 else 0), x + w - 6
        seg(s, a, AX, b, AX, RULE, .75, name="Axis")
        p = Plot(a + pad - 14, b - pad + (8 if m > 4 else 0), AX - (21 if many else 12), 278, min(q["value"]) * (0 if min(q["value"]) < max(q["value"]) * .5 else .7), max(q["value"]), m)
        pts = [(p.x(k), p.y(v)) for k, v in enumerate(q["value"])]
        curve(s, pts, NAVY, 2.5, name="Value line")
        smart_labels(s, pts, [num(v) for v in q["value"]], 10, INK, 4.5, bounds=(x + 1, 251, x + w + 1, AX), gap=4)
        dots(s, pts, 4.2, SKY, NAVY, 1.0)
        for k, t in enumerate(q["years"]):
            if many:
                slant(s, p.x(k) + 6, AX + 9, t, 9.5, INK, 46)
            else:
                txt(s, p.x(k) - 28, AX + 6, 56, 16, t, 10, INK, align="c", anchor="m", name="Year")
        # the owner ring
        cy = 476
        mids = donut(s, mx, cy, 48, 16, q["mix"], TONES, name="Owner share", lw=.75)
        donut_labels(s, mx, cy, 48, 16, q["mix"], TONES, mids, pt=10, gap=7)
        # the names
        g = q.get("groups")
        if g:
            k = len(g)
            cols_ = 1 if k == 1 else 2 if k <= 6 else 3
            if w < 200:
                cols_ = min(cols_, 2)
            rn = -(-k // cols_)
            gw = min(94, (w - 14 - 6 * (cols_ - 1)) / cols_)
            gh = min(26, (ys[4] - ys[3] - 14 - 5 * (rn - 1)) / rn)
            top = ys[3] + (ys[4] - ys[3] - rn * gh - 5 * (rn - 1)) / 2
            for j, t in enumerate(g):
                r_, k_ = divmod(j, cols_)
                in_row = min(cols_, k - r_ * cols_)
                x_ = mx - (in_row * gw + 6 * (in_row - 1)) / 2 + k_ * (gw + 6)
                y_ = top + r_ * (gh + 5)
                slim = cols_ == 3 or gh < 20
                plate(s, x_, y_, gw, gh, t, 10 if slim else 10.5, bold=not slim, name="Group plate", rim="A3B7CC")
    if tots and c.get("summary"):
        u = c["summary"]
        a = xs[n - len(tots)] + 2
        b = xs[-1] - 4
        box(s, a, 541, b - a, 123, fill=mix(MIST, FOG, .35), name="Summary panel")
        txt(s, a + 8, 549, 134, 36, u["head"], 11.5, INK, True, align="c", name="Summary head", gap=.95)
        for j, (t, f) in enumerate(zip(u["keys"], ("A9C4E6", "7C98C2"))):
            box(s, a + 16, 601 + 21 * j, 19, 13, fill=f, name="Summary key")
            txt(s, a + 42, 598 + 21 * j, 80, 18, t, 11, INK, anchor="m", name="Summary key name")
        x0 = a + 226
        k = (b - x0 - 12) / max(p_ + r_ for _, p_, r_ in u["bars"])
        st = 116 / len(u["bars"])
        for j, (t, p_, r_) in enumerate(u["bars"]):
            y = 545 + st * j
            txt(s, x0 - 112, y, 104, st, t, 10.5, INK, align="r", anchor="m", name="Summary bar name")
            z = x0
            for v, f in ((p_, "A9C4E6"), (r_, "7C98C2")):
                if v:
                    box(s, z, y + 3, v * k, st - 6, fill=f, name="Summary bar")
                    room = v * k > tw(v, 10) - 1
                    txt(s, z - 6 if room else z + v * k + 3, y, v * k + 12 if room else 30, st, num(v), 10, INK, align="c" if room else "l", anchor="m", name="Summary bar value")
                    z += v * k
    legend(s, 43, 683, list(zip(c["owners"], TONES)), 11, 18, size=12)


make("sector_small_multiples", draw, [CONTENT, ALT, STRESS], os.path.dirname(os.path.abspath(__file__)), NOTES)
