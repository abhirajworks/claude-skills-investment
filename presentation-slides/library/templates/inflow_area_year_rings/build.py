"""Inflow area with a ring for each year. A stacked area shows how the total built up over eleven years, with the total and the two
shares over each date. Under a lighter strip one small ring per year gives the share for that year alone, two spans split the run into
an early and a late part, and a large share stands for each. A pale note closes the panel. The right panel splits one part into bars,
each topped by small neutral name plates, over three open notes. Shares, rings and both large figures are worked out."""
import os, sys
sys.path[:0] = [os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "..", "tool", "kits")]
from av_frames_charts import *

F = "Firm "
CONTENT = {"title": "Farm Robots Now Draw Almost Half of All New Money for Robot Makers", "sub": "Picking, milking and weeding machines earned back their price first, so the money went to them first", "icon": "tractor", "no": "26", "report": "Farm Robots Report  |  Month Year",
           "head1": "One dollar in three put into robot makers since 2017 went to farm robots, and their part has grown in every single year", "head2": "Robots for hard work drew the most money",
           "chart": "Money put into robot makers since 2017, all years added up", "unit": "USD Bn", "names": ["Farm robots", "All other robots"],
           "years": ["2017", "2018", "2019", "2020", "2021", "2022", "2023", "2024", "2025", "2026(1)"], "total": [3, 7, 11, 16, 23, 32, 44, 58, 74, 87], "part": [.3, .8, 1.5, 2.5, 4.2, 6.8, 10.9, 16.3, 23.2, 29.1],
           "ring_head": "Share of farm robots in the new money of each single year", "cut": 4, "late": "2021 to 2026", "early": "2017 to 2020", "of": "of all new robot money\nwent to farm robots",
           "note": "Farms cannot find enough people for the harvest, and a robot that picks through the night pays for itself in about three seasons. Makers that could show this on a real farm raised new money quickly, and most of them used it to build a second model",
           "bar_title": "Money put into farm robots since 2017\nby type of work (rounds with a known size)", "bars": [("Picking", 8.3, 3), ("Milking", 6.9, 3), ("Weeding", 5.2, 3), ("Sowing", 3.1, 4), ("Feeding", 2.4, 2), ("Fencing", 1.3, 1), ("Others", 1.9, 1)],
           "points": ["**Seven dollars in ten** went to robots that pick, milk or weed, the work that farms find hardest to staff", "**Sowing, feeding and fencing** drew most of their money after 2023, when farmers began to pay for a robot by the month", "The larger makers now raise money for factories, and four of them plan to double their output in two years"],
           "source": "Source: sample data for this template. Note: rounds above USD 2 Mn, without bank loans and public grants\n(1) Until the end of June 2026"}
ALT = {"title": "Clean Power Takes a Growing Part of All Energy Loans", "sub": "The share of clean power rose from one tenth to close to a half in eight years", "icon": "zap", "no": "9", "report": "Report name  |  Month Year",
       "head1": "Clean power has taken 41% of all energy loans since 2018, and most of that in the last three years", "head2": "Solar and wind take most of the money",
       "chart": "Energy loans since 2018, all years added up", "unit": "USD Bn", "names": ["Clean power", "Other energy"],
       "years": ["2018", "2019", "2020", "2021", "2022", "2023", "2024", "2025"], "total": [14, 29, 41, 58, 79, 104, 133, 166], "part": [1.4, 3.6, 6.1, 12.4, 22.7, 36.2, 51.6, 68.4],
       "ring_head": "Share of clean power in the loans of each single year", "cut": 3, "late": "2021 to 2025", "early": "2018 to 2020", "of": "of all energy loans\nwent to clean power",
       "note": "Banks moved to clean power once long sales contracts made the income of a site easy to predict",
       "bar_title": "Loans to clean power since 2018\nby type of site", "bars": [("Solar", 31.2, 3), ("Wind", 21.6, 3), ("Storage", 9.4, 2), ("Hydro", 6.2, 1)],
       "points": ["**Solar and wind** took more than three quarters of all clean power loans", "**Storage** started late but is the fastest growing type", "Most loans run for **twelve to fifteen years**"],
       "source": "Source: sample data for this template."}
STRESS = {"title": "Bakery Chains Now Buy Most of the Regional Bakeries That Are for Sale", "sub": "Chains that own bakeries in three or more regions have bought most of the sites that were put up for sale since FY16", "icon": "croissant", "no": "118", "report": "A Longer Report Name  |  Month Year",
          "head1": "Bakery chains paid for 57% of all regional bakery sales since FY16, up from only one quarter in the first year that is shown on this page", "head2": "Large plants with a full range of bread have sold at the highest prices by far",
          "chart": "Spending on regional bakery sales since FY16, all years added up", "unit": "USD Mn", "names": ["Bakery chains", "Funds and others"],
          "years": ["FY16", "FY17", "FY18", "FY19", "FY20", "FY21", "FY22", "FY23", "FY24", "FY25", "FY26E"], "total": [120, 310, 540, 780, 960, 1090, 1480, 1960, 2530, 3180, 3900], "part": [31, 96, 184, 300, 402, 470, 706, 1022, 1405, 1822, 2230],
          "ring_head": "Share of bakery chains in the spending of each single year", "cut": 5, "late": "FY21 to FY26", "early": "FY16 to FY20", "of": "of all spending on sites\ncame from bakery chains",
          "note": "Chains pay more than funds because they can move flour, staff and vans between their sites, and because one buying team serves all of them. Funds have turned to smaller corner shops instead, where prices are lower and buyers are few",
          "bar_title": "Spending by bakery chains since FY16\nby type of site (sales above USD 5 Mn)", "bars": [("Bread\nplants", 870, 4), ("Cake\nmakers", 520, 3), ("Frozen\ndough", 390, 3), ("Corner\nshops", 210, 2), ("Flour\nmills", 140, 2), ("Vans", 60, 1), ("Others", 40, 1)],
          "points": ["**Close to 80% of all spending** by bakery chains went to bread plants, cake makers and frozen dough", "**Corner shops and flour mills** drew most of their money after FY22, as chains began to bake closer to the customer", "Chains with more than ten plants made two thirds of all purchases, and most plan to buy again in two years"],
          "source": "Source: sample data for this template. Note: sales above USD 5 Mn. Swaps between chains are left out. FY26 is an estimate."}
NOTES = "Inflow area with year rings. 6 to 11 years: total and part are running sums, so both must rise. cut: how many years belong to the early span. bars: 4 to 7, each with 1 to 4 name plates (neutral names, real logos only when the user gives them). points: 3 notes. All shares are worked out."
V_ = HUE["violet"]
AREA, GEN = "A096DA", "DAD6EF"


def f_(v, top):
    return f"{v:,.0f}" if top > 200 or float(v).is_integer() else f"{v:.1f}"


def draw(s, c):
    page(s, c, "tab", c["icon"], c["no"])
    x0, x1, xr, xe = 1.314, 8.143, 8.39, 12.65
    dark = "34466A"
    for a, b, t in ((x0, x1, c["head1"]), (xr, xe, c["head2"])):
        k = .30
        poly(s, [(a, 1.314)] + arc(b - k, 1.314 + k, k, -90, 0, 10) + [(b, 1.828), (a, 1.828)], fill=dark, name="Panel head")
        put(s, a + .14, 1.314, b - a - .34, .514, t, 13.5 if rows(t, 13.5, b - a - .34, True) < 3 else 12.5, WHITE, True, name="Panel head text", anchor="m", gap=.92)
        open_panel(s, a + .01, 1.828, b - a, 5.09, color="B4BBC5", lw=2.2, r=.34)
    # area
    T, P, Y = c["total"], c["part"], c["years"]
    n = len(T)
    top = T[-1]
    put(s, x0 + 1.2, 1.90, x1 - x0 - 1.6, .24, c["chart"], 12.5, INK, True, name="Chart title", align="c", anchor="m")
    base, H = 4.03, 1.62
    xa, xb = x0 + .035, x1 - .01
    ra, rb = x0 + .362, x1 - .275                           # one row of places for the years, the figures and the rings under them
    X = [ra + (rb - ra) * i / (n - 1) for i in range(n)]
    yt = lambda v: base - H * v / top  # noqa: E731
    run_in = max(0, 1 - (T[1] - T[0]) / T[0] * (ra - xa) / (X[1] - X[0]))          # the area runs on to both edges of the panel
    XE, TE, PE = [xa] + X + [xb], [T[0] * run_in] + T + [T[-1]], [P[0] * run_in] + P + [P[-1]]
    poly(s, [(xa, base)] + [(x, yt(t)) for x, t in zip(XE, TE)] + [(xb, base)], fill=AREA, name="Area " + c["names"][0])
    poly(s, [(xa, base)] + [(x, yt(t - p)) for x, t, p in zip(XE, TE, PE)] + [(xb, base)], fill=GEN, name="Area " + c["names"][1])
    line(s, xa, base, xb, base, "8A95A3", 1.0, name="Base line")
    put(s, x0 + .14, 2.17, 1.2, .2, c["unit"], 11.5, INK, name="Unit", anchor="m")
    for i, (t, f) in enumerate(zip(c["names"], (AREA, GEN))):
        rect(s, x0 + .15, 2.47 + .23 * i, .13, .13, fill=f, name="Legend mark")
        put(s, x0 + .33, 2.435 + .23 * i, 1.5, .2, t, 11.5, INK, name="Legend", anchor="m")
    p_ = X[1] - X[0]
    for i, (x, t, p) in enumerate(zip(X, T, P)):
        w = min(p_, .66)
        lx, al = x - w / 2, "c"
        y = yt(t)
        q = p / t
        hp, hg = H * p / top, H * (t - p) / top
        room = hp > .24 and hg > .24
        put(s, lx, base + .04, w, .2, Y[i], 11, INK, True, name="Year", align=al, anchor="m")
        if room:
            slope = (yt(T[min(i + 1, n - 1)]) - yt(T[max(i - 1, 0)])) / 2
            put(s, lx, y - .25 - (.05 if abs(slope) > .1 and i < n - 1 else 0), w, .22, f_(t, top), 12.5, INK, True, name="Total", align=al, anchor="m")
            dy = .02 + (abs(slope) * .28 if i == n - 1 else 0)
            put(s, lx, y + dy + .02, w, .19, f"{q:.0%}", 11, WHITE if False else INK, name="Share", align=al, anchor="m")
            put(s, lx, yt(t - p) + dy + .02, w, .19, f"{1 - q:.0%}", 11, INK, name="Share", align=al, anchor="m")
        else:                                                   # a thin layer: the three figures stand over it in one small stack
            put(s, lx, y - .60, w, .22, f_(t, top), 12.5, INK, True, name="Total", align=al, anchor="m")
            put(s, lx, y - .40, w, .19, f"{q:.0%}", 10.5, V_[0], name="Share", align=al, anchor="m")
            put(s, lx, y - .24, w, .19, f"{1 - q:.0%}", 10.5, SLATE, name="Share", align=al, anchor="m")
    # rings
    poly(s, [(x0, 4.335), (x1 - .18, 4.335)] + arc(x1 - .2, 4.335 + .2, .2, -90, 0, 8)[1:] + [(x1, 4.56), (x0, 4.56)], fill=V_[1], name="Ring head")
    put(s, x0 + .14, 4.335, 6.2, .225, c["ring_head"], 12.5, WHITE, True, name="Ring head text", anchor="m")
    XR = X
    r = min(.255, (XR[1] - XR[0]) / 2 - .045)
    cy = 4.90
    for i, x in enumerate(XR):
        a = P[i] - (P[i - 1] if i else 0)
        b = T[i] - (T[i - 1] if i else 0)
        dial(s, x, cy, r, a / b, V_[1], GEN, .60, "Year ring")
        put(s, x - r, cy - .1, 2 * r, .2, f"{a / b:.0%}", 10.5, INK, True, name="Ring value", align="c", anchor="m")
    k = c["cut"]
    xm = (XR[k - 1] + XR[k]) / 2
    for a, b in ((x0 + .10, xm - .035), (xm + .035, x1 - .01)):
        sh = line(s, a, 5.34, b, 5.34, "AEB6C0", 1.6, name="Span")
        ln = sh._element.spPr.find(qn("a:ln"))
        for tag in ("a:headEnd", "a:tailEnd"):
            etree.SubElement(ln, qn(tag), type="arrow", w="med", len="med")
    e = P[k - 1] / T[k - 1]
    q = (P[-1] - P[k - 1]) / (T[-1] - T[k - 1])
    tw = max(width(z, 11.5) for z in c["of"].split("\n"))
    x_a = x0 + .96 + tw + .16
    for x, v, t in ((x0 + .20, e, c["early"]), (x_a + .70, q, c["late"])):
        put(s, x, 5.44, .74, .42, f"{v:.0%}", 21, V_[0], True, name="Span share", anchor="m")
        put(s, x + .76, 5.44, tw + .08, .42, c["of"], 11.5, INK, name="Span words", anchor="m", gap=.95)
    arrow_big(s, x_a, 5.65, .56, MID)
    put(s, x0 + 5.80, 5.44, .95, .42, c["late"].replace(" to ", " to\n"), 11, SLATE, name="Span years", anchor="m", gap=.95) if False else None
    rect(s, x0 + .22, 6.02, x1 - x0 - .22, .69, fill=V_[3], name="Note band")
    put(s, x0 + .38, 6.02, x1 - x0 - .50, .69, c["note"], 11.5 if rows(c["note"], 11.5, x1 - x0 - .50) < 4 else 11, INK, name="Note", anchor="m", gap=.95)
    # right panel
    a, b = c["bar_title"].split("\n")
    put(s, xr + .1, 1.89, xe - xr - .1, .22, a, 12.5, INK, True, name="Chart title", align="c", anchor="m")
    put(s, xr + .1, 2.09, xe - xr - .1, .22, b, 11.5, INK, name="Chart note", align="c", anchor="m")
    B = c["bars"]
    m = len(B)
    bx0, bx1, base, H = xr + .12, xe - .02, 4.55, 1.22
    p_ = (bx1 - bx0) / m
    top = max(v for _, v, _ in B)
    put(s, xe - 1.2, 2.34, 1.18, .2, c["unit"], 11.5, INK, name="Unit", align="r", anchor="m")
    kk = 0
    lab = series([v for _, v, _ in B])
    for i, (t, v, np_) in enumerate(B):
        cx = bx0 + p_ * (i + .5)
        w = .35
        h = max(H * v / top, .1)
        fade_bar(s, cx - w / 2, base, w, h, V_[0], True, r=.5, foot="A79FDF", name=f"Bar {i + 1}")
        put(s, cx - p_ / 2, base - h - .25, p_, .22, lab[i], 12.5, INK, True, name="Bar value", align="c", anchor="m")
        for j in range(np_):
            y = base - h - .29 - .215 * (np_ - j)
            pill(s, cx - .275, y, .55, .19, r=.03, fill=WHITE, line="CBD2DB", lw=.6, name="Name plate")
            col = PLATE[kk % 8]
            plate_mark(s, kk % 8, cx - .245, y + .045, .10, col, .8)
            put(s, cx - .125, y, .40, .19, F + "ABCDEFGHIJKLNOPQRSTUVXYZ"[kk], 9.5, col, True, name="Firm name", anchor="m")
            kk += 1
        put(s, cx - p_ / 2 - .02, base + .05, p_ + .04, .36, t, 10.5, INK, True, name="Segment", align="c", gap=.92)
    line(s, bx0, base, bx1, base, "AEB6C0", 1.0, name="Base line")
    Q = c["points"]
    H_ = [rows(q.replace("**", ""), 11.5, xe - xr - .34) * .19 + .13 for q in Q]
    y = 5.02
    g = max(.05, (6.80 - y - sum(H_)) / 2.0)
    g = min(g, .14)
    for q, h in zip(Q, H_):
        corner(s, xr + .14, y, xe - xr - .14, h - .02, .10, V_[1], 1.0)
        md(s, xr + .14, y + .07, xe - xr - .32, h - .08, q, 11.5, INK, name="Point", gap=.97)
        y += h + g
    if y - g > 6.86:
        WARN.append("FIT 'Point': the three notes are longer than the panel")
    raise_notes(s)


def arrow_big(s, x, y, w, col):
    poly(s, [(x, y - .022), (x + w - .13, y - .022), (x + w - .13, y - .095), (x + w, y), (x + w - .13, y + .095), (x + w - .13, y + .022), (x, y + .022)], fill=col, name="Arrow")


make("inflow_area_year_rings", draw, [CONTENT, ALT, STRESS], os.path.dirname(os.path.abspath(__file__)), NOTES)
