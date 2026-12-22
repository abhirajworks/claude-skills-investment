"""Stacked growth with share dials. Eight dates run across the page on one grid: a row of dials with the share of one part (past dates in
grey), brackets over them with the yearly growth, a wide arrow band with the main assumption, a small table of growth by period, and
stacked bars where the new part grows on top. From the last bar a wedge opens to a tinted panel with the reasons. The other key point
sits in a pale blue card. Shares, growth and totals are worked out."""
import os, sys
sys.path[:0] = [os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "..", "tool", "kits")]
from av_frames_charts import *
from duo_icons import LIT, two_tone

CONTENT = {"title": "Reusable boxes are set to carry close to half of all parcels by 2050", "sub": "They move from 2% of all parcels in 2023 to 44% in 2050", "no": 17, "head": "All parcels sent at home",
           "intro": "The count covers boxes and bags that go back to the sender and are used at least ten times. Boxes made from old paper are left out, because they are used only once before they are pulped",
           "part": "reusable boxes", "names": ["Single use boxes", "Reusable boxes"], "total": "all parcels", "unit": "Mn parcels", "by": "Our\u00a0estimate",
           "past": 2, "data": [(2021, 640, 5), (2023, 700, 11), (2026, 800, 37), (2030, 950, 114), (2035, 1150, 264), (2040, 1360, 435), (2045, 1570, 612), (2050, 1780, 783)],
           "band": "People send more parcels every year, but the yearly growth slows from close to 5% to 2.5% by 2050", "row": "Yearly growth of all parcels",
           "card": ("Share of reusable boxes", ["More than two parcels in five travel in a reusable box by 2050"]),
           "panel": [("What moves first", ["Shops that send to the same homes each week need no new habit", "Boxes that fold flat cut the cost of the trip back to the shop by a third"]), ("What has to change at the door", ["Couriers must pick up empty boxes on the same round", "Three kinds of shops say that they are ready to start this year:"])],
           "icons": [("shirt", "Clothing"), ("book-open", "Books"), ("toy-brick", "Toys")], "side": "They send\nclose to half of\nall parcels", "source": "Source: sample data for this template"}
ALT = {"title": "Electric buses move from a trial to the larger part of the city fleet", "sub": "Seven in ten city buses are set to be electric by 2045", "no": 8, "head": "City bus fleet",
       "intro": "The fleet counts all buses that run on a fixed city route. Coaches and school buses are left out.",
       "part": "electric buses", "names": ["Diesel and gas", "Electric"], "total": "all buses", "unit": "K buses", "by": "Our\u00a0estimate",
       "past": 3, "data": [(2019, 212, 1), (2022, 221, 6), (2025, 233, 19), (2030, 251, 61), (2035, 268, 118), (2045, 296, 207)],
       "band": "The whole fleet grows slowly, so electric buses mostly take the place of older ones", "row": "Yearly growth of the whole fleet",
       "card": ("Share of electric buses", ["Half of the fleet is expected to be electric by the late 2030s"]),
       "panel": [("Why cities buy them", ["Fuel and repair cost less over twelve years", "Clean air rules start in most cities in 2030"]), ("What slows them down", ["Depots need new power lines", "Three things decide the pace:"])],
       "icons": [("zap", "Power"), ("coins", "Loans"), ("wrench", "Repairs")], "side": "Loans cover\nmost of the\nhigher price", "source": "Source: sample data for this template"}
STRESS = {"title": "Long service contracts are set to take over from single repairs at hospitals...", "sub": "By FY2050 they take close to six in ten of every dollar spent on service, up from 4% in FY2020", "no": 123, "head": "Hospital equipment service market",
          "intro": "The market counts all spending on the upkeep of hospital equipment, by public and private hospitals, and leaves out the price of new machines and the wages of engineers who work for the hospital itself",
          "part": "long contracts", "names": ["Single repairs", "Long contracts"], "total": "all service", "unit": "USD Mn", "by": "Our\u00a0estimate",
          "past": 2, "data": [(2020, 1180, 47), (2023, 1420, 114), (2026, 1710, 239), (2030, 2150, 495), (2035, 2780, 890), (2040, 3510, 1475), (2045, 4290, 2145), (2050, 5120, 2970)],
          "band": "All service spending rises a little faster than the sales of new machines do in each period until 2050", "row": "Yearly growth of all service spending",
          "card": ("Share of long contracts", ["Long contracts reach 58% of all service spending in the last year shown"]),
          "panel": [("Growth in new contracts", ["Spending on long contracts grows by about 28% a year until 2026, a little slower than in the three years before", "After 2035 the pace falls to between 7% and 11% a year"]), ("Repairs that move into a contract", ["Hospitals with more than 200 beds move first", "Three kinds of machines bring most of the change:"])],
          "icons": [("scan-line", "Imaging"), ("heart-pulse", "Heart care"), ("microscope", "Labs")], "side": "They make up\nthe larger part\nof all spending", "source": "Source: sample data for this template"}
NOTES = "Stacked growth with share dials. data: 5 to 8 dates, each year, total, part. past: how many dates are history (grey dials). The first bracket covers the history, the second runs to the last date. icons: 3. Shares, growth and the table are worked out."
A_, B_ = HUE["blue"], HUE["teal"]
SB, SP = "BCD6F0", B_[2]


def pc(v):
    return f"{v:.1f}%" if v < 1 else f"{v:.0f}%"


def draw(s, c):
    page(s, {**c, "source": ""}, "line", no=c["no"])
    house(s)
    put(s, L, 7.20, 10.6, .18, c["source"], 8.5, GREY, name="Source", anchor="m")
    put(s, L, 1.38, 6, .30, c["head"], 16, SLATE, True, name="Chart head", anchor="m")
    put(s, L, 1.68, 8.75, .40, c["intro"], 12, INK, name="Chart note", gap=.95)
    D = c["data"]
    n = len(D)
    X = [1.895 + (8.975 - 1.895) * i / (n - 1) for i in range(n)]
    cy, r1, r0 = 3.21, .425, .32
    # brackets
    G = "8A95A3"
    h = c["past"] - 1
    g1 = cagr(D[0][2], D[h][2], D[h][0] - D[0][0])
    g2 = cagr(D[h][2], D[-1][2], D[-1][0] - D[h][0])
    arr = lambda pts: arrow_run(s, pts, G)  # noqa: E731
    poly(s, [(X[0], 2.72), (X[0], 2.44), (X[h], 2.44)], close=False, line=G, lw=1.0, name="Growth bracket")
    put(s, (X[0] + X[h]) / 2 - .5, 2.16, 1.0, .26, f"{g1:.0f}%", 15, INK, name="Growth", align="c", anchor="m")
    xm = (X[h] + X[-1]) / 2
    arr([(xm - .66, 2.24), (X[h], 2.24), (X[h], 2.735)])
    arr([(xm + .66, 2.24), (X[-1], 2.24), (X[-1], 2.735)])
    put(s, xm - .62, 2.06, 1.24, .26, f"{g2:.0f}%", 15, INK, True, name="Growth", align="c", anchor="m")
    put(s, xm - .62, 2.30, 1.24, .22, c["by"], 12, INK, name="Growth note", align="c", anchor="m")
    put(s, L, 2.24, 1.20, .42, "Growth of\n" + c["part"], 11.5, INK, True, name="Row name", gap=.95)
    put(s, L, 3.0, 1.08, .42, "Share of\n" + c["total"], 11.5, INK, True, name="Row name", gap=.95)
    for i, (y, t, v) in enumerate(D):
        q = v / t
        old = i < c["past"]
        oval(s, X[i] - r1, cy - r1, 2 * r1, 2 * r1, fill=WHITE, line="D5DAE1", lw=.8, name="Dial plate")
        poly(s, wedge(X[i], cy, r0 + .004, r1, 0, max(360 * q, 1.5)), fill="AEB6C0" if old else SP, name="Dial share")
        oval(s, X[i] - r0, cy - r0, 2 * r0, 2 * r0, fill="E9EBEE" if old else SP, name="Dial centre")
        put(s, X[i] - r0, cy - .15, 2 * r0, .30, pc(100 * q), 15 if 100 * q >= 1 else 13.5, INK, name="Dial value", align="c", anchor="m")
    # band
    a, b = 1.57, 9.29
    poly(s, [(a, 3.765), (b - .26, 3.765), (b - .26, 3.65), (b, 3.89), (b - .26, 4.13), (b - .26, 4.015), (a, 4.015)], fill=SB, name="Assumption arrow")
    put(s, a + .10, 3.765, b - a - .5, .25, c["band"], 12, INK, True, name="Assumption", anchor="m")
    # table
    y0, rh, xt, w0 = 4.165, .265, 1.57, 2.72
    P = [(D[i], D[i + 1]) for i in range(h, n - 1)]
    pw = (9.10 - xt - w0) / len(P)
    rect(s, xt, y0 + rh, 9.10 - xt, rh, fill="EDEFF2", name="Table row")
    put(s, xt + .06, y0, w0 - .1, rh, "Years", 11.5, INK, True, name="Table head", anchor="m")
    put(s, xt + .06, y0 + rh, w0 - .1, rh, c["row"], 11.5, INK, True, name="Table row name", anchor="m")
    for i, (p, q) in enumerate(P):
        x = xt + w0 + pw * i
        put(s, x, y0, pw, rh, f"{p[0]}-{q[0] % 100:02d}", 11.5, INK, True, name="Table head", align="c", anchor="m")
        put(s, x, y0 + rh, pw, rh, f"{cagr(p[1], q[1], q[0] - p[0]):.1f}%", 11.5, INK, name="Table value", align="c", anchor="m")
        line(s, x, y0, x, y0 + 2 * rh, "B9C0CA", .8, name="Table rule")
    rect(s, xt, y0, 9.10 - xt, 2 * rh, line="B9C0CA", lw=.8, name="Table frame")
    line(s, xt, y0 + rh, 9.10, y0 + rh, "B9C0CA", .8, name="Table rule")
    put(s, L, y0 + .06, 1.1, .42, c["by"], 12, INK, True, name="Row name", anchor="m")
    # bars
    base, H, bw = 6.80, 1.62, .505
    top = max(t for _, t, _ in D)
    put(s, L + .01, 5.02, 1.3, .2, f"({c['unit']})", 11.5, INK, True, name="Unit", anchor="m")
    for i, (t, f) in enumerate(zip(c["names"], (SB, SP))):
        rect(s, L + .02, 5.32 + .21 * i, .10, .10, fill=f, name="Legend mark")
        put(s, L + .19, 5.27 + .21 * i, 1.3, .2, t, 11.5, INK, name="Legend", anchor="m")
    xe = X[-1] + bw / 2
    ht = H * D[-1][1] / top
    hp = H * D[-1][2] / top
    px, py, pw_, ph = 9.83, 2.96, 3.14, 4.14
    poly(s, [(xe, base - ht), (px, py), (px, py + ph), (xe, base - ht + hp)], fill=[(0, tint(B_[2], .10)), (60, tint(B_[2], .62)), (100, B_[3])], ang=0, name="Wedge to the reasons")
    line(s, 1.33, base, 9.50, base, "AEB6C0", 1.2, name="Base line")
    for i, (y, t, v) in enumerate(D):
        x = X[i] - bw / 2
        h1, h2 = H * (t - v) / top, max(H * v / top, .012)
        rect(s, x, base - h1, bw, h1, fill=SB, name="Bar base part")
        rect(s, x, base - h1 - h2, bw, h2, fill=SP, name="Bar new part")
        put(s, X[i] - .45, base - h1 - h2 - .24, .9, .22, f"{t:,}", 12, INK, name="Bar total", align="c", anchor="m")
        if h1 > .2:
            put(s, X[i] - .45, base - h1, .9, h1, f"{t - v:,.0f}", 12, INK, name="Bar base value", align="c", anchor="m")
        if h2 > .22:
            put(s, X[i] - .45, base - h1 - h2, .9, h2, f"{v:,}", 12, INK, True, name="Bar new value", align="c", anchor="m")
        else:
            put(s, X[i] + bw / 2 + .04, base - h1 - h2 / 2 - .1, .46, .2, f"{v:,}", 12, B_[0], True, name="Bar new value", anchor="m")
        put(s, X[i] - .5, base + .05, 1.0, .22, str(y), 12.5, INK, name="Year", align="c", anchor="m")
        if i and y - D[i - 1][0] > D[1][0] - D[0][0]:
            xm_ = (X[i] + X[i - 1]) / 2
            poly(s, [(xm_ - .13, base + .09), (xm_ + .07, base - .09), (xm_ + .13, base - .09), (xm_ - .07, base + .09)], fill=WHITE, name="Axis break gap")
            for d in (0, .06):
                line(s, xm_ - .13 + d, base + .09, xm_ + .07 + d, base - .09, "7C8794", .9, name="Axis break")
    # right column
    put(s, 9.81, 1.38, 3, .30, "Key takeaways", 16, SLATE, True, name="Key points head", anchor="m")
    t, B = c["card"]
    rect(s, px, 1.955, pw_, .80, fill="E4EEF8", name="Key point card")
    put(s, px + .12, 2.03, pw_ - .2, .24, t, 13, INK, True, name="Key point head", anchor="m")
    put(s, px + .30, 2.31, pw_ - .40, .40, B[0], 11.5, INK, name="Key point", gap=.95)
    oval(s, px + .13, 2.38, .055, .055, fill=CORAL, name="Point mark")
    rect(s, px, py, pw_, ph, fill=B_[3], name="Reasons panel")
    y = py + .16
    yi = py + ph - .72
    tall = lambda B: sum(.185 * rows(q, 11.5, pw_ - .38) + .02 for q in B)  # noqa: E731
    free = yi - .12 - y - sum(.40 + tall(B) + .09 * (len(B) - 1) for _, B in c["panel"]) - .10 * (len(c["panel"]) - 1)
    more, apart = min(.06, max(0, free) * .12), .12 + min(.32, max(0, free) * .5)
    yi -= max(0, min(.22, free - 2 * more - (apart - .10)) - .05)
    for j, (t, B) in enumerate(c["panel"]):
        put(s, px + .10, y, pw_ - .14, .24, t, 13 if width(t, 13, True) < pw_ - .16 else 12, INK, True, name="Reason head", anchor="m")
        rect(s, px + .12, y + .28, pw_ - .26, .035, fill=WHITE, name="Reason rule")
        y += .40
        h_ = tall(B) + (.09 + more) * (len(B) - 1)             # one box for all points of a head, so the space between them is always the same
        bullets(put(s, px + .13, y, pw_ - .23, h_ + .03, "\n".join(B), 11.5, INK, name="Reasons", gap=.97), CORAL, "\u25AA", (.09 + more) * 72)
        y += h_ + apart
    for j, (ic, t) in enumerate(c["icons"]):
        cx = px + .42 + .67 * j
        two_tone(s, ic, cx - .17, yi, .34, "33415A", B_[1], LIT.get(ic, (-1,)), 1.3)
        put(s, cx - .36, yi + .39, .72, .2, t, 10.5, INK, name="Icon name", align="c", anchor="m")
    k = c["side"].count("\n") + 1
    put(s, px + 2.12, yi + .29 - .092 * k, 1.0, .185 * k + .03, c["side"], 11, INK, name="Icon note", gap=.97)


def arrow_run(s, pts, color):
    sh = poly(s, pts, close=False, line=color, lw=1.0, name="Growth bracket")
    etree.SubElement(sh._element.spPr.find(qn("a:ln")), qn("a:tailEnd"), type="triangle", w="med", len="med")
    return sh


make("stacked_growth_share_dials", draw, [CONTENT, ALT, STRESS], os.path.dirname(os.path.abspath(__file__)), NOTES)
