"""Cycle line with era cards.
Idea: each era of a market is a card that stands right over its own years on the line chart below, so the words explain the
turns of the lines under them. Takes 2 to 4 eras, 8 to 14 years and 4 to 8 lines."""
import os
import sys
sys.path[:0] = [os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "..", "tool", "kits")]
from av_charts import *

CONTENT = dict(
    title="Three Periods Made the Online Food Shop What It Is Today", sub="The first leader ran out of money in a price war, and five shops with their own stores took its place", icon="shopping-basket", no=38, head="How the largest online food shops have grown",
    eras=[dict(to="2014", name="First orders", line="Young families in two large cities try food that comes to the door", points=["**Free delivery** on every order, paid for by the owners of the shops", "**One large store** in each city packs all orders for the next day", "**Shop F** sells half of all food bought online"]),
          dict(to="2019", name="Price war", line="Shop F cut its prices to hold its lead, and its owners stopped paying in 2016", points=["Shop F lost **USD 4 on each order**", "The other shops ended free delivery, and **small orders stopped** within a year in all of the cities", "**Two years without growth**, while the shops that were left built their own vans and stores"]),
          dict(to="2023", name="Same day delivery", line="Since 2020 small stores in each district pack an order in an hour", points=["**Older customers** order food online for the first time", "**Three shops** make a profit", "Shops now **deliver for others**, such as pharmacies and florists"])],
    yname="Sales (USD Mn)", years=["2012", "2013", "2014", "2015", "2016", "2017", "2018", "2019", "2020", "2021", "2022", "2023"], step=1000, top=3000,
    total=dict(name="All online food shops", at=6, values=[460, 760, 1120, 1290, 1150, 1180, 1260, 1430, 1930, 2360, 2790, 3240]),
    lines=[dict(name="Shop A", tone=BLUE, values=[40, 70, 120, 190, 260, 330, 400, 470, 680, 860, 1040, 1230]),
           dict(name="Shop B", tone=AMBER, values=[30, 55, 85, 130, 170, 210, 240, 270, 340, 410, 560, 760]),
           dict(name="Shop C", tone=TEAL, values=[65, 90, 120, 150, 180, 200, 230, 260, 330, 380, 430, 490]),
           dict(name="Shop D", tone=CORAL, values=[25, 40, 60, 85, 110, 130, 160, 190, 250, 290, 310, 330]),
           dict(name="Shop E", tone=NAVY, values=[20, 30, 45, 60, 80, 100, 115, 130, 170, 210, 240, 270]),
           dict(name="Shop F", tone="A9AEB5", values=[230, 400, 570, 500, 190])],
    source="Source: sample data for this template\nNote: Shop A took over the stores of Shop F in 2017. Names are placeholders. Replace with the real source and date.", report="Regional Food Report  |  Month Year")
ALT = dict(CONTENT, title="Two Periods Shaped the Market for Car Charging", sub="Fast points along main roads charge a fee, and most of them now pay their way", icon="plug-zap", head="How the main charging networks have grown",
           eras=[dict(to="FY19", name="Free charging", line="Car makers paid for the first points to help them sell their cars", points=["**Slow points** at shops and town halls, often in use for a whole day", "**Little income**, as most drivers paid nothing for a charge"]),
                 dict(to="FY24", name="Paid charging", line="Networks build fast points along main roads and charge for each unit", points=["**Contracts with van fleets** fill the points at night", "**One card** works at the points of all networks", "**USD 0.42 for each unit** is the mean price in FY24"])],
           years=["FY16", "FY17", "FY18", "FY19", "FY20", "FY21", "FY22", "FY23", "FY24"], top=1500, step=500, total=dict(name="All networks", at=4, values=[90, 130, 170, 230, 390, 580, 820, 1120, 1460]),
           lines=[dict(name="Network A", tone=BLUE, values=[20, 35, 50, 70, 140, 230, 350, 500, 690]), dict(name="Network B", tone=AMBER, values=[15, 20, 30, 45, 90, 150, 220, 310, 410]), dict(name="Network C", tone=TEAL, values=[40, 55, 65, 80, 95, 105, 120, 140, 150])],
           source="Source: sample data for this template\nNote: Names are placeholders. Replace with the real source and date.", report="Car Charging Report  |  Month Year")
STRESS = dict(CONTENT, title="Three Very Different Periods Made the Online Food Shop What It Is Today", sub="The first leader ran out of money in a price war, and six shops with their own stores took its place", lines=CONTENT["lines"] + [dict(name="Shop G", tone=NAVY, dash="sysDash", values=[5, 8, 12, 18, 24, 30, 38, 45, 55, 70, 85, 100])])
NOTES = ("Cycle line with era cards. years: 8 to 14. eras: 2 to 4, each ends at the year in 'to', the card stands over its years. total: the grey line, its name sits over point 'at'. lines: up to 8, a line with fewer values stops early and gets its plate there. "
         "top and step set the scale. Name plates take the real logo when a deck has one.")


def draw(s, c):
    tabpage(s, c, c["icon"], c["no"])
    side_panel(s, 139, 138, 1080, 588)
    dhead(s, 140, 138, 486, c["head"], inset=17)
    Y = c["years"]
    n = len(Y)
    X0, X1, AX = 234, 1221, 691
    xx = lambda i: X0 + (X1 - X0) * i / (n - 1)  # noqa: E731
    yy = lambda v: AX - 255.0 * v / c["top"]  # noqa: E731
    st = (X1 - X0) / (n - 1)
    # the cards
    x = 157
    for i, e in enumerate(c["eras"]):
        last = i == len(c["eras"]) - 1
        x1 = 1221 if last else xx(Y.index(e["to"])) + st * .64 - 13
        w = x1 - x
        r = 24
        shape(s, [(x, 181)] + arc(x1 - r, 181 + r, r, -90, 0, 10) + [(x1, 215), (x, 215)], fill="E4E6E9", name="Era head")
        shape(s, [(x, 181)] + arc(x1 - r, 181 + r, r, -90, 0, 10) + [(x1, 392)], close=False, line=EDGE, lw=1.0, name="Era edge")
        txt(s, x + 17, 181, w - 40, 34, e["name"], 13, INK, True, anchor="m", name="Era name")
        shape(s, [(x, 222), (x1, 222), (x1, 268)] + arc(x + 20, 248, 20, 90, 180, 8), fill=NOTEBOX, name="Era line plate")
        txt(s, x + 16, 222, w - 28, 46, e["line"], 11.5, INK, True, anchor="m", name="Era line", gap=.95)
        P = e["points"]
        hs = [rlines(t, 11, w - 26) * lh(11) for t in P]
        g = max(1, (392 - 271 - sum(hs)) / len(P))
        y = 271 + g / 2
        for j, (t, h) in enumerate(zip(P, hs)):
            box(s, x + 1, y + lh(11) / 2 - 2.5, 5, 5, fill=MID, name="Bullet mark")
            rich(s, x + 17, y, w - 22, h, t, 11, INK, name="Era point")
            y += h + g
            if j < len(P) - 1:
                seg(s, x, y - g / 2, x1 - 4, y - g / 2, FOG, .75, name="Point rule")
        x = x1 + 26
    # the chart
    seg(s, 219, 436, 219, AX, "C3C7CD", 1.0, name="Upright axis")
    seg(s, 219, AX, X1, AX, "8E9298", 1.0, name="Level axis")
    for v in range(0, c["top"] + 1, c["step"]):
        txt(s, 158, yy(v) - 10, 55, 20, num(v), 11.5, INK, True, align="r", anchor="m", name="Axis value")
    turn(s, 157, 562, 160, 20, c["yname"], 11.5, MID, bold=True)
    for i, t in enumerate(Y):
        txt(s, xx(i) - 34 - (14 if i == n - 1 else 0), AX + 2, 68, 18, t, 11, INK, True, align="c", anchor="m", name="Year")
    T = c["total"]
    ends = []
    for q in reversed(c["lines"]):
        pts = [(xx(i), yy(v)) for i, v in enumerate(q["values"])]
        curve(s, pts, q["tone"], 2.25, name=f"Line {q['name']}", dash=q.get("dash"))
        if len(pts) == n:
            ends.append([pts[-1][1], q["name"], q["tone"]])
        else:
            k = min(range(len(pts)), key=lambda i: pts[i][1])       # a line that stops early has its plate over its top
            plate(s, pts[k][0] - 40, pts[k][1] - 34, 80, 22, q["name"], 10, rim="A3B7CC", name="Operator plate")
    pts = [(xx(i), yy(v)) for i, v in enumerate(T["values"])]
    curve(s, pts, "8A8D92", 2.25, name="Total line")
    k = T["at"]
    txt(s, pts[k][0] - 110, min(pts[k][1], pts[k - 1][1], pts[k + 1][1]) - 24, 220, 18, T["name"], 11.5, INK, True, align="c", anchor="m", name="Total name")
    from avkit import WARN
    for i in range(n):
        tot = sum(q["values"][i] for q in c["lines"] if i < len(q["values"]))
        if tot > T["values"][i]:
            WARN.append(f"DATA: {Y[i]} the lines add to {tot}, more than the total {T['values'][i]}")
    ends.sort()
    ys = [e[0] for e in ends]
    for _ in range(80):
        for i in range(len(ys)):
            ys[i] = min(ys[i], AX - 12)
        for i in range(len(ys) - 1):
            d = 23 - (ys[i + 1] - ys[i])
            if d > 0:
                ys[i] -= d / 2
                ys[i + 1] += d / 2
    for y, (y0, t, tone) in zip(ys, ends):
        seg(s, X1, y0, X1 + 12, y, tone, 1.0, name="Plate link")
        plate(s, X1 + 12, y - 10.5, 82, 21, t, 10, rim=tone, name="Operator plate")


make("cycle_line_era_cards", draw, [CONTENT, ALT, STRESS], os.path.dirname(os.path.abspath(__file__)), NOTES)
