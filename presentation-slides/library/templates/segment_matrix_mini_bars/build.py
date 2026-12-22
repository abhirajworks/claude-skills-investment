"""Segment matrix with mini bars.
Idea: a table whose cells are drawn. Each segment is a tab, each strip names one measure, and the cells under it hold small
columns on one shared scale, growth flags, words or plates. Takes 5 to 8 segments and 2 to 5 rows of any kind."""
import os
import sys
sys.path[:0] = [os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "..", "tool", "kits")]
from av_charts import *

CONTENT = dict(
    icon="hammer", title="Eight Home Services Each Grow by at Least 8% a Year", sub="Busy families, older homes and easy booking by phone bring more work to every trade",
    segs=["Cleaning", "Painting", "Moving and\nstorage", "Garden care", "Roof repair", "Pest control", "Plumbing", "Solar panels"],
    rows=[dict(kind="pair", name="Estimated spending (USD Mn) and growth in a year", h=155, years=("2024", "2028P"), n=4,
               cells=[((61, 65), (88, 94)), ((33, 36), (45, 49)), ((104, 108), (151, 157)), ((12, 14), (21, 24)), ((47, 50), (64, 68)), ((9, 10), (17, 19)), ((72, 76), (101, 107)), ((18, 21), (46, 52))]),
          dict(kind="text", name="What brings in more work", h=207, cells=["Both parents have a job in more homes, so they pay for a clean house each week", "Owners paint before they rent out a home, and new paint dries within a day",
                                                                    "The largest trade of all. Renters move every three years, though fewer homes are sold now", "Older owners keep the garden but hand over the heavy work in spring",
                                                                    "Storms come more often, and insurers now ask for a roof check every five years", "Warm winters bring more insects, and landlords must act within a week of a complaint",
                                                                    "Pipes from the 1970s begin to leak, and heat pumps need a trained person to fit them", "Power costs more and panels cost less, so a roof pays for itself in seven years and not in twelve"])],
    takeaways=["People have less free time and their homes get older, so each trade has more work than it can take on, and a new firm can fill its week within a month",
               "Owners now book, pay and rate a service by phone, which helps the firms that turn up on time"], shares=[1.32, 1],
    source="Source: sample data for this template. P marks a projected year. Replace with the real source and date.", report="Home Services Report  |  Month Year")
ALT = dict(CONTENT, title="Most Home Trades Cost Little to Start", sub="One van and two people are enough, and pest control earns the most on each sale", segs=["Cleaning", "Painting", "Moving and\nstorage", "Garden care", "Roof repair", "Pest control"],
           rows=[dict(kind="bar", name="Cost to start one team (USD thousand)", h=77, cells=[18, 24, 95, 31, 62, 27], fmt="{:g}"), dict(kind="bar", name="Sales of one team in a year (USD thousand)", h=77, cells=[140, 165, 310, 120, 280, 155], fmt="{:g}"),
                 dict(kind="bar", name="Profit of one team (% of sales)", h=77, cells=[14, 19, 12, 17, 22, 28], fmt="{:g}%"), dict(kind="bar", name="Customers who order again within a year (%)", h=77, cells=[81, 12, 23, 76, 9, 54], fmt="{:g}%")],
           takeaways=["Five of the six trades start with less than USD 65,000, and only moving needs a truck of its own", "Cleaning and garden care keep three in four customers for the next year. A roof is repaired once in many years"], shares=[1, 1.6],
           source="Source: sample data for this template. Replace with the real source and date.")
STRESS = dict(CONTENT, title="How the Largest Home Service Firms Win New Customers and New Teams", sub="Most firms pay for adverts first, and buy smaller firms when they cannot find enough trained people",
              rows=[dict(kind="bar", name="Share of sales that the three largest firms in each trade spend on adverts (%)", h=62, cells=[6, 3, 8, 2, 4, 9, 5, 12], fmt="{:g}%"),
                    dict(kind="bar", name="Months until a new team earns a profit", h=62, cells=[4, 7, 16, 6, 11, 5, 8, 19], fmt="{:g}"),
                    dict(kind="text", name="How often large firms buy small ones, and why", h=196, balls=[3, 1, 2, 0, 1, 4, 2, 3],
                         cells=["The three largest firms bought 15 small ones in two years to reach more towns", "Few firms are sold, as most painters work alone and stop when they retire", "Firms buy rivals for their storage halls, which are hard to build inside a city",
                                "No purchase so far. Gardeners know their customers and do not want to sell", "One maker of tiles bought two roofers to see how its tiles are used", "The leader buys a new firm each month and keeps the old name on the van",
                                "Heating firms buy plumbers because they cannot find enough trained people", "Power companies buy fitters so that they can sell panels and power together"])],
              takeaways=["Solar panels and pest control spend the most on adverts, as people order them only now and then", "Six of the eight trades earn a profit within the first year of a new team",
                         "Buying small firms helps most where trained people are hard to find"], shares=[1.25, 1.2, .9], source="Source: sample data for this template. Replace with the real source and date.")
NOTES = ("Segment matrix with mini bars. segs: 5 to 8. rows: 2 to 5, kind pair (two ranges and the growth between them over n years), bar (one value, fmt sets the label), text (words, with balls for a Harvey ball) or plates (lists of names). "
         "h is the height of the row in grid units, and the rows with their strips must add up to about 415. All columns in a row share one scale.")


def draw(s, c):
    tabpage(s, c, c.get("icon", "chart-column"), 14)
    X0, X1 = 154, 1277
    n = len(c["segs"])
    st = (X1 - X0) / n
    tot = sum(q["h"] + 23 for q in c["rows"])
    k = min(1.12, 412 / tot)
    side_panel(s, 139, 139, 1137, 466)
    for i, t in enumerate(c["segs"]):
        x = X0 + st * i
        top_corner(s, x, 139, st, 45, 14, NAVY, 1.0, name="Segment tab")
        txt(s, x + 5, 142, st - 10, 42, t, 12.5 if n > 6 else 13.5, "3A3F46", True, align="c", anchor="m", name="Segment name", gap=.86)
    y = 184
    for q in c["rows"]:
        box(s, X0, y, X1 - X0, 23, fill=ROWF, name="Row strip")
        txt(s, X0 + 6, y, X1 - X0 - 12, 23, q["name"], 12.5, WHITE, anchor="m", name="Row strip text")
        y += 23
        h = q["h"] * k
        if q["kind"] in ("pair", "bar", "plates"):
            for i in range(1, n + 1):
                seg(s, X0 + st * i, y, X0 + st * i, y + h, RULE, .75, name="Column rule")
        if q["kind"] == "pair":
            AX = y + h - 21
            top = max((b[0] + b[1]) / 2.0 for _, b in q["cells"])
            u = (h - 21 - 46) / top
            for i, (a, b) in enumerate(q["cells"]):
                x = X0 + st * i
                xa, xb = x + st * .23, x + st * .75
                va, vb = sum(a) / 2.0, sum(b) / 2.0
                seg(s, x + 6, AX, x + st - 6, AX, GREY, .75, name="Axis")
                for cx, v, r, lit, yr in ((xa, va, a, False, q["years"][0]), (xb, vb, b, True, q["years"][1])):
                    hh = max(3, v * u)
                    shoulder(s, cx - 17, AX, 34, hh, lit, fill=None if lit else "DADDE1", r=.45, name="Mini column")
                    t = f"{r[0]:,} - {r[1]:,}"
                    t = t.replace(" ", "") if tw(t, 11, True) > st * .40 else t
                    txt(s, cx - 45, AX - hh - 19, 90, 17, t, 11 if tw(t, 11, True) < st * .53 else 10, INK, True, align="c", anchor="m", name="Range")
                    txt(s, cx - 34, AX + 2, 68, 18, yr, 11, INK, True, align="c", anchor="m", name="Year")
                fy = AX - vb * u - 42
                low = AX - va * u - 20
                growth_flag(s, x + 13, fy, 33, f"{rate(va, vb, q['n']):.0f}%", x + st * .75, stem=low if low > fy + 19 else None)
        elif q["kind"] == "bar":
            AX = y + h - 13
            top = max(q["cells"])
            u = (h - 13 - 25) / top
            for i, v in enumerate(q["cells"]):
                cx = X0 + st * (i + .5)
                hh = max(1.5, v * u)
                seg(s, cx - 32, AX, cx + 32, AX, FOG, 1.0, name="Axis")
                if hh > 5:
                    shoulder(s, cx - 18, AX, 36, hh, r=.33, name="Mini column")
                else:
                    box(s, cx - 18, AX - hh, 36, hh, fill=NAVY, name="Mini column")
                txt(s, cx - 50, AX - hh - 21, 100, 18, q["fmt"].format(v), 12, INK, True, align="c", anchor="m", name="Mini value")
        elif q["kind"] == "text":
            for i, t in enumerate(q["cells"]):
                x = X0 + st * i
                w = st - 10
                pts = [(x, y), (x + w, y)] + arc(x + w - 14, y + h - 14, 14, 0, 90, 8) + arc(x + 14, y + h - 14, 14, 90, 180, 8)
                shape(s, pts, fill=[(0, "C4D0E0"), (7, CARD), (100, CARD)], ang=90, name="Driver card")
                ty = y + 12
                if q.get("balls"):
                    harvey(s, x + w / 2, y + 24, 11, q["balls"][i], NAVY)
                    ty = y + 40
                txt(s, x + 11, ty, w - 18, y + h - ty - 6, t, 11, INK, name="Driver words")
        elif q["kind"] == "plates":
            for i, names in enumerate(q["cells"]):
                x = X0 + st * i
                m = len(names)
                rh = min(24, (h - 10) / m)
                for j, t in enumerate(names):
                    plate(s, x + 12, y + (h - rh * m) / 2 + rh * j + 2, st - 24, rh - 4, t, 10, rim="A3B7CC")
        y += h
    takeaways(s, c, 617, shares=c.get("shares"))


make("segment_matrix_mini_bars", draw, [CONTENT, ALT, STRESS], os.path.dirname(os.path.abspath(__file__)), NOTES)
