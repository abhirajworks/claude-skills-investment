"""Growth with four mini markets.
Idea: the whole market at the top, with its growth, the reasons and who holds it, then the same market cut into three to five
parts along the foot, each a small chart on one shared scale. Takes 3 or 4 reasons and 3 to 5 parts."""
import os
import sys
sys.path[:0] = [os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "..", "tool", "kits")]
from av_charts import *

CONTENT = dict(
    title="Hobbies at Home: What Should Drive Spending to 2028", sub="People should spend about USD 64 Mn on hobbies by 2028", icon="palette", no=110, head1="Spending on hobbies grows fast, for four clear reasons", unit1="(USD Mn)",
    data=[("2018", 21), ("2023", (33, 35)), ("2028P", (62, 66))],
    points=[dict(icon="hourglass>house", text="**People have more free time** as the working week gets shorter (38 hours in 2023 against 42 hours in 2008) and **fewer drive to an office**"), dict(icon="users>palette", text="**More people over 60** (19% of all) **learn a new hobby** once they stop work"),
            dict(icon="monitor-play", text="Short films show **each step**, so **a beginner can start** at home without a teacher and **buys the tools online**"), dict(icon="gift", text="**Handmade gifts** are in fashion, and small makers now sell their own work at street markets (about 1,200 each year)")],
    head2="Most hobby goods come from small shops", unit2="(share of spending in 2023, %)", ring1=[("Large chains", 14), ("Small shops", 86)], ring2=[("Painting", 34), ("Music", 23), ("Sewing", 18), ("Model\nbuilding", 25)],
    parts=[dict(name="Spending on painting", note="Adults now buy more sets than schools do, and most order twice a year", a=11.4, b=19.7), dict(name="Spending on music", note="About 1.1 Mn people play an instrument, and half of them rent it first", a=7.9, b=14.8),
           dict(name="Spending on sewing", note="People mend and change clothes again, which sells machines and fabric", a=6.2, b=12.6), dict(name="Spending on model building", note="Kits for adults cost more and sell all year, not only before the holidays", a=8.6, b=16.9)],
    y0="2023", y1="2028P", unit="(USD Mn)", source="Source: sample data for this template\nNote: P marks a projected year. Ranges show the low and the high case. Replace with the real source and date.", report="Hobby and Craft Report  |  Month Year")
ALT = dict(CONTENT, title="Weekend Trips by Train: What Should Drive Sales to 2028", sub="People should spend about USD 63 Mn on weekend trips by 2028", icon="train-front", data=[("2019", 26), ("2024", 41), ("2028P", 63)], points=[dict(icon="ticket>train-front", text="**One ticket for the whole region** costs USD 49 a month and covers **every local train** at any time of the day"), dict(icon="leaf>users", text="**Young people choose the train** over a short flight, and **one in three has no car**"), dict(icon="clock>map-pin", text="**More trains at the weekend** bring people home late on a Sunday evening")],
           ring1=[("Train firms", 58), ("Travel shops", 42)], ring2=[("Day trips", 46), ("One night", 34), ("With a bike", 20)], head1="Spending on weekend trips grows fast, for three clear reasons", head2="Train firms sell more trips than travel shops", unit2="(share of spending in 2024, %)", y0="2024",
           parts=[dict(name="Spending on day trips", note="Most people leave after breakfast, spend six hours away and eat lunch at the place they visit", a=19, b=27), dict(name="Spending on trips of one night", note="Small hotels near a station now offer a room and a train seat together at one price", a=14, b=23), dict(name="Spending on trips with a bike", note="New trains carry forty bikes each, and places for them are sold out on most summer days", a=8, b=13)],
           source="Source: sample data for this template\nNote: P marks a projected year. Replace with the real source and date.", report="Weekend Travel Report  |  Month Year")
STRESS = dict(CONTENT, title="Hobbies and Crafts at Home: What Should Drive Spending up to the Year 2028", sub="People should spend about USD 71 Mn on hobbies by 2028", data=[("2018", 21), ("2023", (36, 38)), ("2028P", (69, 73))], ring2=[("Painting", 31), ("Music", 21), ("Sewing", 17), ("Model\nbuilding", 23), ("Cooking\nkits", 8)],
              parts=[dict(p, name=t, note=nt) for p, t, nt in zip(CONTENT["parts"], ["Painting", "Music", "Sewing", "Model building"], ["Adults now buy more sets than schools do", "About 1.1 Mn people play an instrument", "People mend and change their clothes again", "Kits for adults cost more and sell all year"])] + [dict(name="Cooking kits", note="One box holds the food for a new recipe", a=3.1, b=7.2)])
NOTES = ("Growth with mini markets. data: 2 or 3 (year, value or range). points: 3 or 4 icon lines with **marked** words. ring1, ring2: (name, share), each adds to 100. parts: 3 to 5 with a and b, the values in y0 and y1, all on one scale. Rates are worked out. hues: one hue for each part, shared by its slice and its chart.")


def ring_up(s, cx, cy, r, r0, parts, tones, yt, yb, pt=11, lo=0, hi=1400):
    """A ring with names above and below it on upright leaders."""
    vals = [v for _, v in parts]
    mids = donut(s, cx, cy, r, r0, vals, tones, rim=None, name="Ring slice")
    rm = (r + r0) / 2
    sides = {1: [], -1: []}
    for i, ((t, v), m) in enumerate(zip(parts, mids)):
        a = math.radians(m)
        up = math.sin(a) < 0.12
        sides[-1 if up else 1].append([cx + rm * math.cos(a), cy + rm * math.sin(a), i, t, v])
    for side, Q in sides.items():
        Q.sort()
        xs = [q[0] for q in Q]
        ws = [max(tw(z, pt, True) for z in q[3].split("\n")) + 8 for q in Q]
        for _ in range(60):
            for k in range(len(xs) - 1):
                d = (ws[k] + ws[k + 1]) / 2 + 4 - (xs[k + 1] - xs[k])
                if d > 0:
                    xs[k] -= d / 2
                    xs[k + 1] += d / 2
            for k in range(len(xs)):
                xs[k] = min(max(xs[k], lo + ws[k] / 2), hi - ws[k] / 2)
        for q, x, w in zip(Q, xs, ws):
            sx, sy, i, t, v = q
            tone = tones[i]
            h = lh(pt) * (t.count("\n") + 1)
            y = yt - h if side < 0 else yb
            txt(s, x - w / 2 - 4, y, w + 8, h, t, pt, INK, True, align="c", name="Slice name")
            ye = yt + 1 if side < 0 else yb - 1
            up_ = -1 if side < 0 else 1
            dy = sy + up_ * 9
            poly(s, [(px / G, py / G) for px, py in ([(x, ye), (x, dy)] if abs(x - sx) < 2 else [(x, ye), (x, cy + up_ * (r + 7)), (sx, dy)])], close=False, line="4A5565", lw=.75, name="Leader")
            disc(s, sx, dy, 1.8, fill="4A5565", name="Leader dot")
            txt(s, sx - 24, sy - 8 - (0 if side < 0 else 2), 48, 18, f"{v}%", pt, on(tone if isinstance(tone, str) else tone[0][1]), True, align="c", anchor="m", name="Share")


def draw(s, c):
    tabpage(s, c, c["icon"], c["no"])
    H = c.get("hues", ["blue", "amber", "teal", "coral", "violet"])
    side_panel(s, 139, 138, 1199, 339)
    dhead(s, 140, 138, 727, c["head1"], inset=23)
    unit_line(s, 163, 168, c["unit1"], 300)
    D = c["data"]
    n = len(D)
    x0, x1, AX, w = 167, 461, 410, 58
    k = 206 / max(mid(v) for _, v in D)
    st = (x1 - x0 - w) / (n - 1)
    P = []
    for i, (t, v) in enumerate(D):
        x, h = x0 + st * i, mid(v) * k
        shoulder(s, x, AX, w, h, fill=BLUEBAR if i == n - 1 else GREYBAR, r=.42, name=f"Column {t}")
        txt(s, x - 25, AX - h - 20, w + 50, 18, say(v), 12, INK, True, align="c", anchor="m", name="Column value")
        txt(s, x - 20, AX + 4, w + 40, 18, t, 11.5, INK, True, align="c", anchor="m", name="Year")
        P.append((x, AX - h))
    seg(s, 160, AX, 472, AX, "8E9298", .75, name="Axis")
    for i in range(n - 1):
        g = rate(mid(D[i][1]), mid(D[i + 1][1]), year_of(D[i + 1][0]) - year_of(D[i][0]))
        grow(s, (P[i][0] + w + 3, P[i][1] + 5), (P[i + 1][0] - 6, P[i + 1][1] + 10), f"{g:.0f}%")
    shape(s, [(475, 262), (497, 316), (475, 370), (475, 344), (484, 316), (475, 288)], fill=[(0, "5E97D6"), (100, "C4DAF2")], ang=90, name="Hand over mark")
    medal_rows(s, 511, 170, 351, 466, c["points"], 24, 11.5, rules=True, tx=57)
    seg(s, 882, 138, 882, 458, SILVER, 1.25, name="Panel rule")
    dhead(s, 883, 138, 455, c["head2"], inset=24)
    unit_line(s, 907, 168, c["unit2"], 420)
    ring_up(s, 996, 330, 89, 52, c["ring1"], [MID, GREYBAR], 226, 438, lo=900)
    ring_up(s, 1206, 330, 89, 52, c["ring2"], [HUE[h][1] for h in H], 226, 438, hi=1336)
    # the parts, each in the colour of its slice
    Q = c["parts"]
    m = len(Q)
    side_panel(s, 139, 493, 1199, 233)
    st = (1344 - 149 + 10) / m
    top = max(q["b"] for q in Q)
    k = 91 / top
    for i, q in enumerate(Q):
        x, w = 149 + st * i, st - 10
        top_corner(s, x, 493, w, 215, 22, EDGE, 1.0, name="Part outline")
        txt(s, x + 1, 498, w - 20, 24, q["name"], 13.5, HUE[H[i]][0 if H[i] in ("amber", "teal") else 1], True, anchor="m", name="Part name")
        ital(txt(s, x + 1, 520, w - 20, 17, c["unit"], 10.5, INK, anchor="m", name="Unit"))
        note_box(s, x + 1, 541, w - 12, 52, q["note"], 10, "c", inset=9, gap=.92, fill=HUE[H[i]][3])
        AX = 691
        bw = 46
        xa, xb = x + w * .11, x + w * .11 + (st - 10) * .57
        for bx, v, lit, t in ((xa, q["a"], False, c["y0"]), (xb, q["b"], True, c["y1"])):
            h = v * k
            shoulder(s, bx, AX, bw, h, fill=hue_bar(H[i]) if lit else GREYBAR, r=.40, name="Part column")
            inside = h > 24
            txt(s, bx - 15, AX - h + 5 if inside else AX - h - 19, bw + 30, 18, num(v, 0 if v == int(v) else 1), 11.5, WHITE if lit and inside and H[i] != "amber" else INK, True, align="c", anchor="m", name="Part value")
            txt(s, bx - 20, AX + 2, bw + 40, 18, t, 11, INK, True, align="c", anchor="m", name="Year")
        seg(s, x + 10, AX, x + w - 14, AX, "8E9298", .75, name="Axis")
        g = rate(q["a"], q["b"], year_of(c["y1"]) - year_of(c["y0"]))
        grow(s, (xa + bw + 4, AX - q["a"] * k + 9), (xb - 5, AX - q["b"] * k + 13), f"{g:.0f}%", color=HUE[H[i]][1])
    from avkit import WARN
    for r in (c["ring1"], c["ring2"]):
        if abs(sum(v for _, v in r) - 100) > .5:
            WARN.append("DATA: a ring does not add up to 100")
    if abs(sum(q["b"] for q in Q) - mid(D[-1][1])) > 5 or abs(sum(q["a"] for q in Q) - mid(D[-2][1])) > 3:
        WARN.append("DATA: the parts do not add up to the market")


make("growth_four_mini_markets", draw, [CONTENT, ALT, STRESS], os.path.dirname(os.path.abspath(__file__)), NOTES)
