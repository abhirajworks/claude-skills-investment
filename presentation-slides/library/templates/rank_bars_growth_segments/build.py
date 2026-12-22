"""Rank bars, growth and segments.
Idea: a full-width ranking on top, then a small growth chart with its rate in a ball, which opens into a framed set of
segments that add up to this year's column. Takes 4 to 7 bars, 3 or 4 columns, 4 to 8 segments."""
import os
import sys
sys.path[:0] = [os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "..", "tool", "kits")]
from av_charts import *

CONTENT = dict(
    title="Tea across markets (1/2)", sub="Iced tea should grow by about 20% a year until 2030 and reach USD 52 Bn",
    head="Our market drinks\nthe third most tea\nof all countries¹",
    bars=[("CA", 29), ("CB", 18), ("HM", 13), ("CC", 8), ("CD", 5), ("Others", 27)], lit="HM",
    head2="Iced tea\nmarket size", unit="(USD Bn)", cols=[(2023, 14), (2024, 17), (2030, 52)], from_i=1,
    segs=[dict(icon="cup-soda>cherry", name="Cherry", v=4.2), dict(icon="cup-soda>citrus", name="Lemon", v=3.9), dict(icon="leaf", name="Green tea", v=2.8), dict(icon="candy-off", name="No sugar", v=2.1),
          dict(icon="sprout", name="Mint", v=1.7), dict(icon="baby", name="For children", v=.9), dict(icon="ellipsis", name="Others", v=1.4, ring=True)],
    seg_unit="USD {}b", seg_note="Iced tea in the home market by taste, 2024",
    source="Source: sample data for this template. (1) Share of all tea drunk in the last year. HM is the home market, CA to CD are Country A to Country D. Replace with the real source and date.", report="Tea and drinks  |  Sample report")
ALT = dict(CONTENT, title="Shared kitchens across markets", sub="The home market is third by sites and should grow by 22% a year until 2030", head="Our market is third\nby number of sites¹",
           bars=[("CA", 31), ("CB", 24), ("HM", 14), ("Others", 31)], head2="Shared kitchen\nmarket size", cols=[(2022, 14), (2024, 21), (2026, 30), (2030, 66)], from_i=2,
           segs=[dict(icon="pizza", name="Quick meals", v=12), dict(icon="cake-slice", name="Bakery", v=7), dict(icon="soup", name="Meal plans", v=6), dict(icon="coffee", name="Drinks", v=5)], seg_note="Split of the home market by segment, 2026",
           source="Source: sample data for this template. (1) Share of all sites in the last month. HM is the home market, CA and CB are Country A and Country B. Replace with the real source and date.", report="Shared kitchens  |  Sample report")
STRESS = dict(CONTENT, sub="Iced tea should grow by about 20% a year until 2030 and reach USD 676 Bn", source=CONTENT["source"].replace("CD are Country A to Country D", "CE are Country A to Country E"), bars=[("CA", 29), ("CB", 18), ("HM", 13), ("CC", 8), ("CD", 5), ("CE", 4), ("Others", 23)], cols=[(a, b * 13) for a, b in CONTENT["cols"]],
              segs=[dict(q, v=round(q["v"] * 13, 1)) for q in CONTENT["segs"]] + [], seg_unit="USD {}b")
NOTES = ("Rank bars, growth and segments. bars: 4 to 7 (code or word, share). cols: 3 or 4 (year, value), placed at their true distance in time. from_i: the column where the growth rate starts. "
         "segs: 4 to 8, they must add up to that column. The rate is worked out.")


def draw(s, c):
    page(s, c, "glow", no=6)
    n = len(c["bars"])
    y0, y1 = 139, 397
    st = (y1 - y0) / n
    bh = min(24, st * .56)
    hl = lines_in(c["head"], 14, 190, True)
    txt(s, 44, (y0 + y1) / 2 - hl * lh(14) / 2 - 8, 194, hl * lh(14), c["head"], 14, MID, True, name="Ranking head")
    dash_box(s, 246, 133, 70, 261, name="Market frame")
    top = max(v for _, v in c["bars"])
    k = 877 / top
    for i, (t, v) in enumerate(c["bars"]):
        y = y0 + st * (i + .5)
        if len(t) == 2:
            flag(s, 259, y - 13, 44, 26, t, MID if t == c["lit"] else NAVY, 10.5)
        else:
            txt(s, 249, y - 11, 64, 22, t, 11, INK, align="c", anchor="m", name="Market name")
        box(s, 323, y - bh / 2, v * k, bh, fill=BAR_LEFT, ang=8, name=f"Bar {t}")
        txt(s, 323 + v * k + 9, y - 12, 60, 24, f"{v}%", 13.5, SLATE, t == c["lit"], anchor="m", name="Bar value")
    seg(s, 322, 139, 322, 397, MID, 1.5, name="Axis")
    seg(s, 38, 429, 1362, 429, "3E4F6B", 1.0, name="Section rule")
    # growth
    txt(s, 44, 474, 150, lh(14) * 2, c["head2"], 14, MID, True, name="Growth head")
    ital(txt(s, 44, 474 + lh(14) * 2 + 1, 150, lh(11), c["unit"], 11, INK, name="Growth unit"))
    ys = [q for q, _ in c["cols"]]
    m = len(ys)
    AX, X0, X1 = 624, 198, 443
    k = 96 / max(v for _, v in c["cols"])
    # true distance in time, but never closer than one column and a gap
    xs = [X0 + (X1 - X0) * (y - ys[0]) / (ys[-1] - ys[0]) for y in ys]
    for i in range(1, m - 1):
        xs[i] = max(xs[i], xs[i - 1] + (61 if m == 3 else 56))
    w = 44 if m == 3 else 40
    for (yr, v), x in zip(c["cols"], xs):
        h = max(3, v * k)
        box(s, x - w / 2, AX - h, w, h, fill=BAR_DOWN, ang=65, name=f"Column {yr}")
        txt(s, x - 32, AX - h - 24, 64, 20, num(v), 13, INK, align="c", anchor="m", name="Column value")
        txt(s, x - 32, AX + 5, 64, 20, yr, 12, INK, align="c", anchor="m", name="Column year")
    seg(s, 167, AX, 474, AX, INK, 1.25, name="Axis")
    a = c["from_i"]
    xa, xb = xs[a] - 6, xs[-1] - w / 2 - 5
    dart(s, [(xa, AX - c["cols"][a][1] * k - 28), (xa, 498), (xb, 498)], INK, .9, name="Growth arrow")
    r = rate(c["cols"][a][1], c["cols"][-1][1], ys[-1] - ys[a])
    ball(s, (xa + xb) / 2 + 2, 499, 38, f"{r:.0f}%\na year", 12.5)
    # segments
    S = c["segs"]
    dash_box(s, 509, 459, 538, 209, name="Segment frame")
    q = len(S)
    up = q if q <= 4 else (q + 1) // 2
    rws = [S[:up]] + ([S[up:]] if q > up else [])
    for ri, row in enumerate(rws):
        rh = 209 / len(rws)
        cw = 132 if len(row) == 4 else 150
        x0 = 509 + (538 - cw * len(row)) / 2
        cy = 459 + rh * ri + rh / 2
        for j, t in enumerate(row):
            cx = x0 + cw * (j + .5)
            if t.get("ring"):
                disc(s, cx, cy - 20, 21, line="1D4E89", lw=1.5, name="Segment ring")
                ico(s, t["icon"], cx, cy - 20, 28, "1D4E89", 2)
            else:
                ico(s, t["icon"], cx, cy - 20, 52 if ">" in t["icon"] or "^" in t["icon"] else 47, "1D4E89", 1.4, accent=MID)
            txt(s, cx - cw / 2 + 2, cy + 7, cw - 4, 18, t["name"], 12, INK, True, align="c", anchor="m", name="Segment name")
            txt(s, cx - cw / 2 + 2, cy + 25, cw - 4, 18, "(" + c["seg_unit"].format(num(t["v"], 0 if t["v"] == int(t["v"]) else 1)) + ")", 12, INK, True, align="c", anchor="m", name="Segment value")
            if j:
                seg(s, cx - cw / 2, cy - 34, cx - cw / 2, cy + 40, SILVER, 1.0, name="Segment divider")
    fade_tip(s, 1092, 505, 622, -24, name="Note pointer")
    txt(s, 1114, 524, 205, 80, c["seg_note"], 13.5, INK, anchor="m", name="Segment note")
    if abs(sum(t["v"] for t in S) - c["cols"][a][1]) > .51:
        from avkit import WARN
        WARN.append("DATA: the segments do not add up to the column")


make("rank_bars_growth_segments", draw, [CONTENT, ALT, STRESS], os.path.dirname(os.path.abspath(__file__)), NOTES)
