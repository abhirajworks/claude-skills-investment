"""Donut, bubble and bars by year. A ruled table with one column for each of three years. Each column runs down: a donut that splits the
whole, a soft neck that carries the share of one part, a bubble for that part (areas to scale), and small bars that split it by region.
From the last bubble a beam opens to a panel for a coming year with two or three cases, each a total and small bars. A pale band with
the key points closes the page. Shares in the necks and cases are worked out."""
import math, os, sys
sys.path[:0] = [os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "..", "tool", "kits")]
from av_frames_charts import *

CONTENT = {"title": "Heat pumps went from one heater in twenty five to almost one in three within six years", "no": 13,
           "whole": "All heaters sold", "part": "Heat pumps", "unit": "K units", "split": "Split by buyer", "owners": ["New homes", "Old homes", "Offices"], "regions": ["North", "South", "East", "West"],
           "years": [("2017", 310, [54, 31, 15], [3, 5, 2, 2]), ("2020", 345, [49, 34, 17], [11, 19, 8, 6]), ("2023", 392, [41, 38, 21], [31, 52, 27, 14])],
           "next": {"year": "2028", "whole": 460, "cases": [("Grants stay", [78, 121, 83, 30]), ("Grants halve", [61, 98, 60, 24]), ("No grants", [47, 76, 41, 18])]},
           "take": [("Shops sold 1.3x as many heaters in 2023 as in 2017", "Heat pumps alone grew 10x over those six years"), ("The south buys the most heat pumps in every year shown", "The east grew more than 13x, which is the fastest pace of the four regions"), ("If the grants stay in place, two in three heaters sold in 2028 will be heat pumps, and without them it is two in five", "")],
           "source": "Source: sample data for this template"}
ALT = {"title": "Electric vans move from a trial to the main choice of city fleets", "no": 11,
       "whole": "All vans sold", "part": "Electric vans", "unit": "K units", "split": "Split by buyer", "owners": ["Large fleets", "Small firms", "Rental firms"], "regions": ["North", "South", "West"],
       "years": [("2021", 410, [52, 36, 12], [8, 4, 7]), ("2023", 455, [55, 31, 14], [28, 17, 23]), ("2025", 490, [59, 26, 15], [61, 38, 46])],
       "next": {"year": "2029", "whole": 560, "cases": [("With support", [118, 82, 96]), ("Without support", [86, 55, 69])]},
       "take": [("Vans sold grew 1.2x while electric vans grew 7.6x", "Large fleets buy most of all vans"), ("The North leads in each year", "The South grew fastest, more than nine times"), ("With support, more than half of all vans sold in 2029 are electric", "")],
       "source": "Source: sample data for this template"}
STRESS = {"title": "Private credit has grown from a small part of company lending to one loan in six, and the largest region still leads", "no": 104,
          "whole": "All loans", "part": "Private credit", "unit": "USD Bn", "split": "Split by use", "owners": ["Growth", "Buyouts", "Refinancing"], "regions": ["North\nAmerica", "Europe", "Asia", "Others"],
          "years": [("FY2014", 4200, [46, 30, 24], [118, 62, 21, 9]), ("FY2019", 5600, [41, 33, 26], [274, 151, 68, 27]), ("FY2024", 7550, [38, 36, 26], [612, 388, 214, 86])],
          "next": {"year": "FY2029E", "whole": 9000, "cases": [("Rates fall", [1120, 760, 480, 190]), ("Rates hold", [920, 610, 390, 150]), ("Rates rise", [700, 455, 290, 110])]},
          "take": [("All company loans grew 1.8x from FY2014 to FY2024", "Private credit alone grew 6.2x over those ten years"), ("North America still holds close to half of all private credit", "Asia grew 10x and now holds one part in six"), ("In FY2029, private credit holds between 17% and 28% of all company loans across the three cases", "")],
          "source": "Source: sample data for this template | FY2029 figures are estimates"}
NOTES = "Donut, bubble and bars by year. years: exactly 3, each with label, whole, split in % (2 to 4 parts that add up to 100), and the part by region (3 or 4). next: 2 or 3 cases. take: 3 points, each with an optional second line. Totals, shares and areas are worked out."
OWN = [HUE["teal"][2], HUE["amber"][2], HUE["blue"][2], HUE["violet"][2]]
BAR = "BCD6F0"
HEADF = "E4EEF8"
BLOB = "8DB9E4"


def f1(v):
    return num(v, 0) if v >= 20 or float(v).is_integer() else num(v, 1)


def bars(s, x, base, w, h, D, labs, top, pt=12, lpt=11):
    n = len(D)
    p = w / n
    bw = min(.29, p * .62)
    for i, (v, t, lab) in enumerate(zip(D, labs, series(D))):
        hh = max(h * v / top, .02)
        rect(s, x + p * i + (p - bw) / 2, base - hh, bw, hh, fill=BAR, name="Region bar")
        put(s, x + p * i - .08, base - hh - .23, p + .16, .21, lab, pt, INK, name="Region value", align="c", anchor="m")
        put(s, x + p * i - .06, base + .06, p + .12, .36 if "\n" in t else .2, t, lpt, INK, name="Region", align="c", gap=.92)
    line(s, x + .03, base, x + w - .03, base, "C3CBD5", .9, name="Base line")


def label_place(cx, cy, r, mid, half):
    """The ring is as wide as a share is long, so a share straight to the left or right would touch both edges. It then moves
    down (or up) along its own part to a place where the ring runs slanted."""
    for side in (90, 270):
        if abs(mid - side) < 34:
            low = 1 if side == 90 else -1
            fit = [a for d in (40, 34, 28, 22) for a in (side + low * d, side - low * d) if abs(a - mid) < half - 24]
            mid = fit[0] if fit else mid
    m = math.radians(mid - 90)
    return cx + r * math.cos(m), cy + r * math.sin(m)


def draw(s, c):
    page(s, {**c, "source": ""}, "line", no=c["no"])
    low_title(s, c)
    put(s, L, 7.20, 10.6, .18, c["source"], 8.5, GREY, name="Source", anchor="m")
    house(s)
    X = [.37, 1.767, 3.819, 5.871, 7.924]
    y0, yh, y1 = 1.41, 1.68, 5.905
    RL = "B9C4D1"
    # beam first, so the rules of the table stay on top of it
    big = max(sum(q[3]) for q in c["years"])
    R_ = [.46 * math.sqrt(sum(q[3]) / big) for q in c["years"]]
    by = 4.085
    cx3, r3 = (X[3] + X[4]) / 2, R_[2]
    px0, px1 = 9.12, 12.965
    a = rad(33)
    poly(s, [(cx3 + r3 * math.cos(a), by - r3 * math.sin(a)), (px0 - .42, 2.0), (px0 - .42, 5.86), (cx3 + r3 * math.cos(a), by + r3 * math.sin(a))], fill=[(0, "A9CDEE", 95), (55, "D3E5F6", 85), (100, "F4F9FD", 0)], ang=0, name="Beam to the coming year")
    rect(s, X[0], y0, X[4] - X[0], yh - y0, fill=HEADF, name="Head row")
    rect(s, X[0], y0, X[4] - X[0], y1 - y0, line=RL, lw=.9, name="Table frame")
    line(s, X[0], yh, X[4], yh, RL, .9, name="Head rule")
    for x in X[1:4]:
        line(s, x, y0, x, y1, RL, .9, name="Column rule")
    put(s, X[0] + .06, y0, 1.2, yh - y0, "Year", 12.5, INK, True, name="Head", anchor="m")
    # row names
    lx, lw_ = X[0] + .06, X[1] - X[0] - .10
    u_ = f"({c['unit']})"
    dot(s, lx + .055, 1.83, .05, "DADEE3", "Legend mark")
    two = lambda t: t if rows(t, 12, lw_ - .14) == 1 else t  # noqa: E731
    k = rows(c["whole"], 12, lw_ - .16)
    put(s, lx + .14, 1.735, lw_ - .14, .2 * k + .22, c["whole"] + "\n" + u_, 12, INK, name="Row name", gap=.95)
    y = 1.735 + .2 * k + .27
    k = rows(c["split"], 12, lw_)
    put(s, lx, y, lw_, .2 * k + .03, c["split"], 12, INK, name="Row name", gap=.95)
    y += .2 * k + .06
    for i, t in enumerate(c["owners"]):
        rect(s, lx, y + .045 + .185 * i, .165, .10, fill=OWN[i], name="Legend mark")
        put(s, lx + .24, y + .185 * i, lw_ - .2, .19, t, 11.5, INK, name="Legend", anchor="m")
    tb = put(s, lx, max(3.14, y + .185 * len(c["owners"]) + .08), lw_, .42, "x%: share of " + c["part"][0].lower() + c["part"][1:], 11.5, INK, name="Row name", gap=.95)
    for p in tb.text_frame.paragraphs:
        for r in p.runs:
            r.font.italic = True
    k = rows(c["part"], 12, lw_)
    put(s, lx, by - .1 * k - .1, lw_, .2 * k + .24, c["part"] + "\n" + u_, 12, INK, name="Row name", gap=.95)
    k = rows(c["part"] + " by region", 12, lw_)
    put(s, lx, 4.95, lw_, .2 * k + .24, c["part"] + " by region\n" + u_, 12, INK, name="Row name", gap=.95)
    # the three years
    dy, r1, r0 = 2.385, .655, .335
    for i, (lab, whole, sp, D) in enumerate(c["years"]):
        cx, tot, rb = (X[i + 1] + X[i + 2]) / 2, sum(D), R_[i]
        put(s, X[i + 1], y0, X[i + 2] - X[i + 1], yh - y0, lab, 13, INK, True, name="Head", align="c", anchor="m")
        neck(s, cx, dy + r1 * .82, .80, by - rb * .72, rb * 1.1, [(0, "F3F4F6"), (45, "DCDFE4"), (100, "A9AEB6")], "Neck", mid=dy + r1 + .55, wm=min(.36, rb * 1.1))
        M = donut(s, cx, dy, r0, r1, list(zip(sp, OWN)), "Split", lw=.9)
        for (mid, x, yy), v in zip(M, sp):
            x, yy = label_place(cx, dy, (r0 + r1) / 2, mid, 180 * v / sum(sp))
            put(s, x - .28, yy - .11, .56, .22, f"{v}%", 12, INK, name="Share", align="c", anchor="m")
        oval(s, cx - r0 - .005, dy - r0 - .005, 2 * r0 + .01, 2 * r0 + .01, fill="DADEE3", name="Whole disc")
        put(s, cx - r0, dy - .17, 2 * r0, .34, f"{whole:,}", 18 if whole < 1000 else 14.5, "2B3340", True, name="Whole", align="c", anchor="m")
        tb = put(s, cx - .4, 3.16, .8, .22, f"{tot / whole:.0%}", 12.5, INK, name="Share of the part", align="c", anchor="m")
        tb.text_frame.paragraphs[0].runs[0].font.italic = True
        poly(s, [(cx - rb * .85, by + rb * .45), (cx + rb * .85, by + rb * .45), (cx + .80, by + .60), (cx - .80, by + .60)], fill=[(0, "C3CAD6", 100), (100, "E9EDF3", 0)], ang=90, name="Fan to the bars")
        oval(s, cx - rb, by - rb, 2 * rb, 2 * rb, fill=BLOB, line=CORAL if i == 2 else None, lw=1.5, name="Part bubble")
        put(s, cx - max(rb, .3), by - .16, 2 * max(rb, .3), .32, f1(round(tot, 1)) if tot < 20 else f"{tot:,.0f}", 18 if rb > .26 else 13 if rb > .15 else 12, "2B3340", True, name="Part", align="c", anchor="m")
        bars(s, X[i + 1] + .06, 5.455, X[i + 2] - X[i + 1] - .12, .62, D, c["regions"], max(D), 12, 11 if len(D) < 5 else 10)
    # the coming year
    nx = c["next"]
    rect(s, px0, y0, px1 - px0, y1 - y0, fill=WHITE, line=RL, lw=.9, name="Coming year frame")
    rect(s, px0, y0, px1 - px0, yh - y0, fill=HEADF, line=RL, lw=.9, name="Head row")
    put(s, px0, y0, px1 - px0, yh - y0, nx["year"], 13, INK, True, name="Head", align="c", anchor="m")
    n = len(nx["cases"])
    ph = (y1 - .26 - yh) / n
    top = max(max(D) for _, D in nx["cases"])
    for i, (t, D) in enumerate(nx["cases"]):
        y, tot = yh + ph * i, sum(D)
        if i:
            line(s, px0 + .08, y, px1 - .14, y, RL, .9, name="Case rule")
        ym = y + ph / 2
        x, w = px0 + .06, 1.18
        for q, (tt, b) in enumerate(((c["part"], False), (t, True))):
            tb = put(s, x, y + .08 + .175 * q, w, .2, tt, 11.5, INK, b, name="Case name", align="c", anchor="m")
            tb.text_frame.paragraphs[0].runs[0].font.underline = not b
        tb = put(s, x, ym - .13, w, .34, f1(tot), 20 if tot < 1000 else 18, "2B3340", True, name="Case total", align="c", anchor="m")
        put(s, x, ym + .16, w, .2, c["unit"], 11, INK, name="Case unit", align="c", anchor="m")
        put(s, x, ym + .335, w, .2, f"({tot / nx['whole']:.0%})", 11.5, INK, True, name="Case share", align="c", anchor="m")
        dash(s, px0 + 1.31, y + .18, px0 + 1.31, y + ph - .14, "9AA5B2", .8, "dash", "Case divider")
        put(s, px0 + 1.4, y + .08, px1 - px0 - 1.5, .2, c["part"] + ", " + c["unit"], 11.5, INK, name="Case chart name", align="c", anchor="m").text_frame.paragraphs[0].runs[0].font.underline = True
        two_ = any("\n" in q for q in c["regions"])
        bars(s, px0 + 1.40, y + ph - (.46 if two_ else .30), px1 - px0 - 1.50, .33 if n == 3 else .80, D, c["regions"], top, 11.5, 10.5 if len(D) < 5 else 10)
    put(s, px0 + .10, y1 - .25, 3.4, .21, f"(y%): share of {c['whole'][0].lower() + c['whole'][1:]}", 11.5, INK, name="Case note", anchor="m")
    # key points
    yb, hb = 6.035, 1.085
    rect(s, L, yb, 12.965 - L, hb, fill="E4EEF8", name="Key points band")
    put(s, L + .13, yb, 1.1, hb, "Key\ntakeaways", 16, SLATE, True, name="Key points head", anchor="m", gap=.95)
    K = c["take"]
    XS, WS = [1.92, 5.46, 9.46], [3.18, 3.62, 3.36]
    for i, (a_, b_) in enumerate(K):
        x, w = XS[i], WS[i]
        ka = rows(a_, 12, w - .26)
        kb = rows(b_, 12, w - .46) if b_ else 0
        h = .2 * (ka + kb) + (.09 if b_ else 0)
        y = yb + (hb - h) / 2
        oval(s, x, y + .02, .165, .165, fill=CORAL, name="Tick disc")
        multi(s, [[(x + .045, y + .105), (x + .073, y + .135), (x + .122, y + .072)]], close=False, line=WHITE, lw=1.3, name="Tick")
        put(s, x + .25, y, w - .25, .2 * ka + .03, a_, 12, INK, name="Key point")
        if b_:
            rect(s, x + .25, y + .2 * ka + .09 + .075, .05, .05, fill=CORAL, name="Point mark")
            put(s, x + .43, y + .2 * ka + .09, w - .43, .2 * kb + .03, b_, 12, INK, name="Key point detail")
        if i:
            dash(s, x - .20, yb + .12, x - .20, yb + hb - .12, "5D6B7D", .9, "dash", "Key point divider")


make("donut_bubble_bars_by_year", draw, [CONTENT, ALT, STRESS], os.path.dirname(os.path.abspath(__file__)), NOTES)
