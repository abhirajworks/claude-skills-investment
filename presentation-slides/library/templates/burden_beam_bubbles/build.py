"""Burden beam and bubbles. The left panel starts at a small globe, opens as a soft beam to one stacked bar, and under it hang three to
four badges, each a ring with an icon and a tab that holds one share. A chevron leads to bars by region with a frame round the leading
ones, a dark foot for one part, and small square marks for a second measure. The right panel places bubbles, areas to scale, on one
axis. Each panel ends in a pale band with its conclusion."""
import os, sys
sys.path[:0] = [os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "..", "tool", "kits")]
from av_frames_charts import *
from av_frames_world import globe

CONTENT = {"title": "Close to Three in Four Old Clothes Are Thrown Away", "sub": "The capital drops the most clothes each year, and the north coast comes second", "icon": "shirt", "no": "16", "report": "Second Hand Report  |  Month Year",
           "head1": "Many of the clothes in the bin are still good to wear...", "head2": "...and shirts leave the wardrobe first",
           "source_of": ("900 kt\nclothes sold", "720 kt", "Dropped by owners"), "split": [("520 kt", "Thrown away", 520), ("200 kt", "Reused", 200)],
           "badges": [("55%", "of thrown clothes\ncan be worn again", "shirt"), ("1 in 8", "items is never\nworn at all", "tag"), ("9 years", "is the life of a\nwell kept coat", "clock")],
           "band1": "The capital, the north coast and the lake towns drop 58% of all old clothes, so the first repair shops should open there", "band2": "Shirts and tops last two and a half years",
           "bars_title": "Clothes dropped each year(1) (kt)", "bars": [("Capital(2)", 165, 52, 31), ("North coast(3)", 138, 41, 36), ("Lake towns", 112, 33, 29), ("River valley", 94, 25, 33), ("South hills", 76, 18, 24), ("West plain", 62, 14, 27), ("Islands", 43, 10, 19), ("Far east", 30, 7, 22)],
           "lit": 3, "legend": ["Reused", "Thrown\naway", "Buy used"],
           "axis": "Average years from shop to bin", "bubbles_title": "Clothes dropped each year (kt)", "ticks": [3, 6], "span": (.3, 9.3),
           "bubbles": [("Shirts\nand tops", 310, 2.5, 1.0), ("Coats", 190, 7.1, .97), ("Suits", 110, 7.9, .02), ("Trousers", 62, 3.9, .0), ("Knitwear", 48, 5.5, .385)],
           "source": "Source: sample data for this template. Note: (1) Clothes that leave a home, by bin, shop or charity box, latest full year (2) City and suburbs\n(3) Four ports and their towns. Areas of the bubbles are to scale."}
ALT = {"title": "Three Regions Hold Most of the Homes Without Steady Power", "sub": "Small solar systems reach them sooner than the grid does", "icon": "sun", "no": "12", "report": "Report name  |  Month Year",
       "head1": "Most homes without steady power are in reach...", "head2": "...and small systems do most of the work",
       "source_of": ("1.9 Bn\nhomes", "420 Mn", "Without steady power"), "split": [("350 Mn", "Some power", 350), ("70 Mn", "No power", 70)],
       "badges": [("70%", "live within reach\nof a solar shop", "sun"), ("3 in 5", "already pay\nfor lamp oil", "coins"), ("85%", "are in towns\nand villages", "house")],
       "band1": "The first three regions hold more than half of all homes without steady power", "band2": "Small systems reach more homes than the grid",
       "bars_title": "Homes without steady power (Mn)", "bars": [("South Asia", 120, 12, 28), ("West Africa", 85, 19, 41), ("East Africa", 70, 21, 47), ("South East Asia", 55, 4, 18), ("Middle East", 40, 5, 15), ("Latin America", 30, 5, 9), ("Islands", 20, 4, 22)],
       "lit": 3, "legend": ["No\npower", "Some\npower", "Share in\nthe region"],
       "axis": "Average months to reach a home", "bubbles_title": "Homes reached so far (Mn)", "ticks": [12, 24], "span": (0, 36),
       "bubbles": [("Small solar\nsystems", 46, 9.5, 1.0), ("Grid lines", 24, 27, .92), ("Village\nnetworks", 14, 25, .02), ("Batteries\nonly", 7, 12.5, .03)],
       "source": "Source: sample data for this template. Note: areas of the bubbles are to scale."}
STRESS = {"title": "Late Payment Costs Small Firms Most Where Contracts Are Weakest", "sub": "Firms with fewer than 50 staff wait 74 days on average, close to twice as long as firms with more than 250 staff do", "icon": "banknote", "no": "104", "report": "A Longer Report Name  |  Month Year",
          "head1": "Most of the money that is paid late could be paid on time...", "head2": "...with building and transport in the lead",
          "source_of": ("USD 9.6 Tn\ninvoices sent", "USD 1,840 Bn", "Paid late or not at all"), "split": [("1,610 Bn", "Paid late", 1610), ("230 Bn", "Not paid", 230)],
          "badges": [("74 days", "is the average\nof a small firm", "clock"), ("4 in 5", "late bills hold\none mistake", "file-text"), ("60%", "of small firms\nborrow for it", "landmark"), ("12%", "stop work until\nthey are paid", "hammer")],
          "band1": "South Europe and South Asia have the highest share of late bills, so tools that check a bill first pay back soonest there", "band2": "Food and transport firms wait the longest",
          "bars_title": "Paid late each year(1) (USD Bn)", "bars": [("South Europe", 410, 52, 48), ("South Asia(2)", 370, 61, 51), ("Latin America", 290, 40, 44), ("West Europe", 240, 14, 29), ("East Asia", 200, 18, 26), ("North America", 150, 12, 21), ("Middle East", 100, 20, 38), ("Africa(3)", 80, 13, 42)],
          "lit": 3, "legend": ["Not\npaid", "Paid\nlate", "Share late"],
          "axis": "Average days until a bill is paid", "bubbles_title": "Money paid late by trade (USD Bn)", "ticks": [45, 60, 75], "span": (30, 95),
          "bubbles": [("Building", 720, 45, 1.0), ("Transport", 480, 80, 1.0), ("Food", 280, 83, .0), ("Health care", 210, 52, .02), ("Services", 150, 68, .36)],
          "source": "Source: sample data for this template. Note: (1) More than 30 days after the agreed date (2) Seven countries (3) Countries with public court data only.\nAreas of the bubbles are to scale."}
NOTES = "Burden beam and bubbles. badges 3 or 4: figure, two short lines, icon name. bars 6 to 8: label, value, dark foot, share for the square mark. lit: how many leading bars get the frame. bubbles 4 or 5, largest first: label, value, place on the axis, place across (0 to 1)."
B_ = HUE["blue"]
BT, BF = "2B69AE", "B3D5F6"
FACE = [BLUE, B_[2], "595E65", "3A3F46", "9BA1A9"]


def sky_bar(s, x, base, w, h, r, name):
    """a bar with one round shoulder: full blue at the top, light from a quarter of an inch down, so dark words can stand on it"""
    k, y = min(r * w, h * .9), base - h
    return poly(s, [(x, base), (x, y)] + arc(x + w - k, y + k, k, -90, 0, 14) + [(x + w, base)], fill=[(0, BT), (max(8, min(45, .24 / h * 100)), "78AADF"), (100, BF)], ang=90, name=name)


def badge(s, cx, y, fig, cap, ic, rk):
    r = .50 * rk
    wt = max(.54, width(fig, 15, True) + .20)
    pill(s, cx - wt / 2, y, wt, .52, r=.10, fill=[(0, B_[0]), (100, "4585D2")], ang=90, name="Badge tab")
    put(s, cx - wt / 2, y + .01, wt, .30, fig, 15, WHITE, True, name="Badge figure", align="c", anchor="m")
    cy = y + .78
    oval(s, cx - r - .03, cy - r - .03, 2 * r + .06, 2 * r + .06, fill=WHITE, name="Badge edge")
    oval(s, cx - r, cy - r, 2 * r, 2 * r, fill=[(0, "2F6FB3"), (100, "7FB0E4")], ang=45, name="Badge ring")
    k = r - .065
    oval(s, cx - k, cy - k, 2 * k, 2 * k, fill=WHITE, name="Badge ground")
    q = .54 * rk
    lit_icon(s, ic, cx - q / 2, cy - q / 2, q)
    n = cap.count("\n") + 1
    w = 1.46 if rk == 1 else 1.05
    put(s, cx - w / 2, cy + r + .10, w, .19 * n + .02, cap, 11.5 if rk == 1 else 10.5, B_[0], True, name="Badge words", align="c", gap=.95)


def draw(s, c):
    page(s, c, "tab", c["icon"], c["no"])
    x0, x1, xr, xe = 1.314, 8.58, 8.73, 12.65
    for a, b, t in ((x0, x1, c["head1"]), (xr, xe, c["head2"])):
        strip(s, a, 1.314, b - a, .27, t, fill="34466A", pt=13.5, shape="round", name="Panel head")
        open_panel(s, a + .01, 1.585, b - a, 5.33, color="B4BBC5", lw=2.2, r=.34)
    # globe, beam, stacked bar
    gx, gy, gr = 1.955, 2.93, .345
    by, bt, bx, bw = 3.876, 1.965, 4.56, .30
    a, b, d = c["source_of"]
    put(s, gx - .62, 2.08, 1.24, .42, a, 13, BLUE, True, name="Start figure", align="c", anchor="b", gap=.92)
    m = mark(s)
    globe(s, gx, gy, gr, 78, 18, land="9DB2CB", sea=("F4F8FC", "DCE8F5", "C3D6EB"), name="Small globe")
    oval(s, gx - gr, gy - gr, 2 * gr, 2 * gr, line=BLUE, lw=1.3, name="Globe edge")
    grouped(s, m, "Small globe")
    poly(s, [(gx + .20, gy - .19), (bx, bt), (bx, by), (gx + .20, gy + .19)], fill=[(0, "B4BCC8", 92), (30, "D3D8DF"), (100, "F8F9FB")], ang=0, name="Beam")
    put(s, 2.62, 2.70, 1.74, .30, b, 15.5, BLUE, True, name="Beam figure", align="c", anchor="m")
    put(s, 2.62, 2.97, 1.74, .22, d, 11.5, INK, True, name="Beam words", align="c", anchor="m")
    (l1, w1, v1), (l2, w2, v2) = c["split"]
    h2 = (by - bt) * v2 / (v1 + v2)
    sky_bar(s, bx, by, bw, by - bt, .6, "Main bar")
    rect(s, bx, by - h2, bw, h2, fill="595E65", name="Main bar foot")
    for yy, l, w in ((2.02, l1, w1), (by - .47, l2, w2)):
        put(s, bx + bw + .07, yy, 1.02, .24, l, 12.5, BLUE, True, name="Part figure")
        put(s, bx + bw + .07, yy + .20, 1.02, .22, w, 11.5, INK, True, name="Part words")
    line(s, x0 + .20, by, 5.57, by, "8A95A3", .9, name="Base line")
    B = c["badges"]
    n = len(B)
    lo, hi = x0 + .16, 5.64
    for i, (f, t, ic) in enumerate(B):
        badge(s, lo + (hi - lo) * (i + .5) / n, 4.32, f, t, ic, 1 if n < 4 else .86)
    rect(s, x0 + .20, 6.17, 5.84 - x0 - .20, .53, fill="DCE8F6", name="Conclusion band")
    put(s, x0 + .26, 6.17, 5.78 - x0 - .26, .53, c["band1"], 12 if rows(c["band1"], 12, 5.78 - x0 - .26) < 3 else 11, INK, name="Conclusion", align="c", anchor="m")
    poly(s, [(5.66, 3.41), (5.87, 3.885), (5.66, 4.36), (5.66, 4.05), (5.735, 3.885), (5.66, 3.72)], fill=[(0, "2F6FB3"), (100, "184A86")], ang=0, name="Chevron")
    # bars by region
    D = c["bars"]
    N = len(D)
    xb0, xb1, base = 6.0, x1 - .01, 5.457
    p, w, H = (xb1 - xb0) / N, .248, 3.18
    top = max(v for _, v, _, _ in D)
    put(s, 6.05, 1.65, x1 - 6.05, .21, c["bars_title"], 11.5, INK, name="Chart title")
    if c["lit"]:
        pill(s, xb0 - .035, 1.95, p * c["lit"] + .03, base - 1.95, r=.07, fill="EDF1F5", line=MID, lw=1.2, name="Frame of the leading bars")
    pm = max(q for *_, q in D)
    M = []
    for i, (t, v, f, q) in enumerate(D):
        x, h = xb0 + p * i + (p - w) / 2, H * v / top
        sky_bar(s, x, base, w, h, .55, f"Bar {i + 1}")
        rect(s, x, base - max(H * f / top, .03), w, max(H * f / top, .03), fill="595E65", name="Bar foot")
        put(s, x - .12, base - h - .235, w + .24, .22, f"{v:,}", 11.5, BLUE, True, name="Bar value", align="c", anchor="m")
        M.append((x, h, q))
    best = None                                              # one scale for all marks: the one that keeps every share clear of the bar values
    ql = min(q for *_, q in M)
    for y0_ in [2.24 + i * .04 for i in range(60)]:
        for gain in [i * .1 for i in range(3, 36)]:
            ys = [y0_ + gain * (pm - q) / max(1, pm - ql) for *_, q in M]
            if max(ys) > base - .16 or any(y - .235 > base - H * f / top - .24 for y, (_, _, f, _), (_, h, _) in zip(ys, D, M) if y > base - h):
                continue
            gap = min(max((base - h - .25) - (y + .05), (y - .235) - (base - h + .02)) for y, (_, h, _) in zip(ys, M))
            low = min([1] + [(y - .235 - (base - h)) for y, (_, h, _) in zip(ys, M) if y - .22 > base - h])       # words on a bar stay off its dark top
            k = min(gap, .07) * 10 + (.02 if gap > 0 else 0) + min(low, .30) * 2.6 - abs(gain - 1.2) * .06
            if best is None or k > best[0]:
                best = (k, ys)
    if best[0] < .5:
        print("WARN shares and values too close", round(best[0], 2))
    for y, (x, h, q) in zip(best[1], M):
        cx = x + w / 2
        rect(s, cx - .045, y - .045, .09, .09, fill=AMBER, line=WHITE, lw=.6, name="Share mark")
        inbar = y - .22 > base - h
        put(s, cx - .2, y - .235, .4, .18, f"{q}%", 10 if inbar else 10.5, INK, True, name="Share", align="c", anchor="m")
    line(s, xb0 - .04, base, x1, base, "6B7684", 1.0, name="Base line")
    for i, (t, *_) in enumerate(D):
        turned(s, xb0 + p * i + p / 2 - .10, base + .06, .20, .98, t, 10.5, INK, name="Region")
    for x, t, f in zip((6.16, 6.90, 7.66), c["legend"], ("595E65", [(0, BT), (45, "78AADF"), (100, BF)], AMBER)):
        k = t.count("\n") + 1
        if f == AMBER:
            rect(s, x, 6.63, .105, .105, fill=f, name="Legend mark")
        else:
            oval(s, x - .015, 6.61, .14, .14, fill=f, ang=90, name="Legend mark")
        put(s, x + .18, 6.68 - .09 * k, .76 if f == AMBER else .54, .18 * k + .02, t, 10.5, INK, True, name="Legend", gap=.95)
    # bubbles
    put(s, xr + .21, 1.65, 3.4, .21, c["bubbles_title"], 11.5, INK, name="Chart title")
    ax, y0, y1 = 9.12, 2.04, 6.12
    line(s, ax, y0, ax, y1, "6B7684", 1.0, name="Axis")
    a0, a1 = c["span"]
    Y = lambda v: y1 - (y1 - y0) * (v - a0) / (a1 - a0)  # noqa: E731
    for t in c["ticks"]:
        line(s, ax, Y(t), ax + .13, Y(t), "6B7684", 1.0, name="Tick")
        put(s, ax + .17, Y(t) - .12, .3, .24, f"{t}", 13, BLUE, True, name="Tick value", anchor="m")
    turned(s, 8.87, y0 + .3, .22, y1 - y0 - .6, c["axis"], 11.5, INK, True, name="Axis name", align="c")
    big = c["bubbles"][0][1]
    seen = []
    for i, (t, v, d, u_) in enumerate(c["bubbles"]):
        r = .93 * math.sqrt(v / big)
        q = (ax + .52 + r + (xe - .04 - 2 * r - ax - .52) * u_, Y(d), r)
        if any(math.dist(q[:2], o[:2]) < q[2] + o[2] + .075 for o in seen):
            print("WARN bubbles too close:", t.replace("\n", " "))
        seen.append(q)
        lo, hi = ax + .52 + r, xe - .02 - r
        cx, cy = lo + (hi - lo) * u_, Y(d)
        k = t.count("\n") + 1
        wc = INK if i == 1 or i == 4 else WHITE
        oval(s, cx - r, cy - r, 2 * r, 2 * r, fill=FACE[i], name=f"Bubble {i + 1}")
        if i < 2:
            H_ = .24 + .19 * k
            put(s, cx - r, cy - H_ / 2, 2 * r, .24, f"{v:,}", 14, wc, True, name="Bubble value", align="c", anchor="m")
            put(s, cx - r * .95, cy - H_ / 2 + .23, 1.9 * r, .19 * k + .03, t, 12, wc, True, name="Bubble name", align="c", gap=.95)
        else:
            put(s, cx - max(r, .3), cy - .13, 2 * max(r, .3), .26, f"{v:,}", 13, wc, True, name="Bubble value", align="c", anchor="m")
            put(s, cx - .5, cy + r + .04, 1.0, .19 * k + .03, t, 11.5, INK, True, name="Bubble name", align="c", gap=.95)
    rect(s, ax, 6.33, xe - ax, .37, fill="DCE8F6", name="Conclusion band")
    put(s, ax + .06, 6.33, xe - ax - .12, .37, c["band2"], 12, INK, name="Conclusion", align="c", anchor="m")
    raise_notes(s)


make("burden_beam_bubbles", draw, [CONTENT, ALT, STRESS], os.path.dirname(os.path.abspath(__file__)), NOTES)
