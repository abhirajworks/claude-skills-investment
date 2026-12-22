"""Widening bubbles. Three dates, each a set of nested bubbles drawn to scale (the whole, a group inside it, and our part inside that),
joined by a beam that widens in the same three tones and carries how many times each layer grew. A three bar chart with one lit bar and
a short statement sit below. An open panel at the right holds three small groups of three bars, each with a trend arrow to the lit bar."""
import os, sys
sys.path[:0] = [os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "..", "tool", "kits")]
from av_frames_charts import *

CONTENT = {"title": "Outdoor Brands Are Worth Nineteen Times What They Were in FY2008", "sub": "More people walk, climb and camp, and they pay more for gear that lasts", "icon": "tent", "no": "21", "report": "Outdoor Brands Report  |  Month Year",
           "head1": "The value of outdoor brands rose 19 times in sixteen years...", "head2": "Owners of outdoor shares earned the most by a wide margin", "head3": "...because brands sell more and keep more",
           "unit": "USD Bn", "note": "**XX** USD Bn | value on the market\n(X%): share of all firms", "layers": ["All firms(1)", "Sport goods(1)", "Outdoor(1)"],
           "years": [("FY2008", [310, 62, 16]), ("FY2016", [1080, 270, 72]), ("FY2024", [2590, 880, 305])],
           "returns": ("Yearly gain on shares, last 8 years(2)", [("All firms", 12), ("Sport goods", 16), ("Outdoor", 20)]),
           "words": "New owners also bought **fourteen family brands** in full, at an average price of **USD 640 Mn each**",
           "groups": [("Median yearly growth in sales of outdoor brands", [("FY2008", 7), ("FY2016", 11), ("FY2024", 14)]), ("Median profit of outdoor brands as a part of sales(3)", [("FY2008", 9), ("FY2016", 13), ("FY2024", 17)]), ("Buyers who come back to the same brand within two years", [("FY2008", 38), ("FY2016", 46), ("FY2024", 57)])],
           "source": "Source: sample data for this template. Note: (1) All listed consumer firms. Sport goods holds shoes, bikes and gear, outdoor holds only firms that sell mostly for walking, climbing and camping\n(2) From the end of FY2016 to the end of FY2024 (3) Before interest and tax, without shops that closed during the year"}
ALT = {"title": "Online Grocery Has Moved From a Trial to a Main Channel", "sub": "The share of all grocery sales rose from 4% to 25% in eight years", "icon": "shopping-cart", "no": "14", "report": "Report name  |  Month Year",
       "head1": "Online grocery sales grew more than 40 times in eight years...", "head2": "Online orders are larger than shop orders", "head3": "...as vans became faster and cheaper to run",
       "unit": "USD Mn", "note": "**XX** USD Mn | yearly sales\n(X%): share of all grocery", "layers": ["All grocery", "Large chains", "Online"],
       "years": [("2017", [500, 140, 20]), ("2021", [1700, 660, 204]), ("2025", [3800, 1750, 950])],
       "returns": ("Average order size (USD)", [("Corner shop", 9), ("Large chains", 31), ("Online", 46)]), "suffix": ("", "%"),
       "words": "Half of all new online buyers come from **towns with fewer than 200,000 people**",
       "groups": [("Orders that arrive within two hours", [("2017", 8), ("2021", 24), ("2025", 61)]), ("Orders with no missing item", [("2017", 71), ("2021", 80), ("2025", 94)]), ("Delivery cost as a share of the order", [("2017", 19), ("2021", 14), ("2025", 8)])],
       "source": "Source: sample data for this template. Note: areas are to scale."}
STRESS = {"title": "Service Contracts for Lifts and Doors Have Outgrown the Whole Market", "sub": "Owners now pay for uptime rather than for repairs, and firms with their own engineers have gained the most from it", "icon": "building-2", "no": "118", "report": "A Longer Report Name  |  Month Year",
          "head1": "Service contracts grew thirteen times while spending grew nine times...", "head2": "Contracts keep clients for longer than one off repairs do", "head3": "...because uptime, reach and price have all improved",
          "unit": "USD Mn", "note": "**XX** USD Mn | yearly spending\n(X%): share of all spending", "layers": ["All spending", "Repairs and parts", "Service contracts"],
          "years": [("FY2010", [1240, 520, 118]), ("FY2018", [4680, 2010, 610]), ("FY2026E", [11360, 4920, 1590])],
          "returns": ("Clients who stay for five years or more", [("One off repairs", 22), ("Yearly plan", 48), ("Long contract", 87)]),
          "words": "Building owners signed **2,400 long contracts** since 2018, worth **USD 9 Bn in all** over their full life",
          "groups": [("Median uptime of lifts under a long contract", [("FY2010", 88), ("FY2018", 93), ("FY2026E", 98)]), ("Sites reached within four hours of a call", [("FY2010", 31), ("FY2018", 52), ("FY2026E", 79)]), ("Contracts with a fixed price for all parts", [("FY2010", 12), ("FY2018", 34), ("FY2026E", 66)])],
          "source": "Source: sample data for this template. Note: areas are to scale. FY2026 is an estimate.\nMedians cover firms with at least three full years of data."}
NOTES = "Widening bubbles. years: exactly 3, each with values from the outside in (3 layers). Areas, shares and the X multiples are worked out. returns: 3 bars, the last one is lit. groups: 3 charts of 3 bars. note: ** and a bar as shown."
V4 = HUE["violet"]
TONES = ["D6D9DF", "A79FDF", NAVY]


def bars(s, x0, base, pitch, w, h, data, suf, tones=None, lpt=12.5):
    top = max(v for _, v in data)
    pos = []
    for i, (lab, v) in enumerate(data):
        x = x0 + i * pitch
        lit = i == len(data) - 1
        hh = max(h * v / top, .10)
        pale = (tones or ["D3DFEE"] * 3)[i]
        fade_bar(s, x, base, w, hh, NAVY, lit, r=.42, foot="7FA3D3", pale=pale, name=f"Bar {i + 1}")
        if hh > .34:
            put(s, x, base - hh + .06, w, .24, f"{v}{suf}", 13, WHITE if lit else INK, True, name="Bar value", align="c", anchor="m")
        else:
            put(s, x, base - hh - .25, w, .23, f"{v}{suf}", 13, INK, True, name="Bar value", align="c", anchor="m")
        put(s, x + w / 2 - pitch * .49, base + .05, pitch * .98, .22, lab, lpt, INK, True, name="Bar label", align="c")
        pos.append((x, base - hh))
    line(s, x0 - .08, base, x0 + 2 * pitch + w + .08, base, "6B7684", 1.0, name="Base line")
    return pos


def draw(s, c):
    page(s, c, "tab", c["icon"], c["no"])
    x0, x1 = 1.314, 7.83
    w = x1 - x0
    dark = "34466A"
    strip(s, x0, 1.314, w, .285, c["head1"], fill=dark, pt=13.5, shape="round", name="Panel head")
    open_panel(s, x0 + .01, 1.60, w, 5.31, color="B4BBC5", lw=2.2, r=.34)
    CX, cy, RM = (2.46, 3.80, 5.98), 3.125, .82
    line(s, x0 + .26, 1.87, x1, 1.87, "D5DAE1", .8, name="Head rule")
    put(s, x0 + .26, 2.0, 1.2, .2, c["unit"], 11.5, INK, name="Unit")
    big = c["years"][-1][1][0]
    R_ = [[RM * math.sqrt(v / big) for v in V] for _, V in c["years"]]
    BEAM = [("ECEEF1", "E4E7EB", 100), (tint(TONES[1], .50), tint(TONES[1], .20), 58), ("6A8FC0", "2B5487", 100)]
    for i, (lab, V) in enumerate(c["years"]):
        put(s, CX[i] - .7, 1.61, 1.4, .24, lab, 13, SLATE, True, name="Year", align="c", anchor="m")
        for k in range(3):                                       # each beam runs over the outer ring and stops at its own bubble
            r = R_[i][k]
            if i:
                xa, ha = CX[i - 1] + R_[i - 1][0] + .025, .5 * R_[i - 1][k] + .02
                f0, f1, al = BEAM[k]
                q = max(-1.0, min(1.0, (r - ha) / (CX[i] - xa)))                 # the beam meets the bubble where its edge just touches it
                xt, yt = CX[i] - r * q, r * math.sqrt(1 - q * q)
                poly(s, [(xa, cy - ha), (xt, cy - yt), (xt, cy + yt), (xa, cy + ha)], fill=[(0, f0), (100, f1)], ang=0, alpha=al if al < 100 else None, name=f"Beam layer {k + 1}")
            oval(s, CX[i] - r, cy - r, 2 * r, 2 * r, fill=TONES[k], line=WHITE if k else None, lw=.75, name=f"Bubble layer {k + 1}")
    for i, (lab, V) in enumerate(c["years"]):
        sh = lambda k: f"({V[k] / V[0]:.0%})"  # noqa: B023, E731
        r = R_[i]
        two_lines(s, CX[i], cy - r[0] - .43, 1.3, f"{V[0]:,}", "(100%)", 13.5, 11, MID, INK, "Outer value")
        yb = min(cy + r[0] + .17, 3.93) if i < 2 else cy + r[0] + .02
        line(s, CX[i], cy + r[2] * .35 if i else cy, CX[i], yb, "3A4350", .8, name="Leader")
        if i == 2:
            two_lines(s, CX[i], cy + r[0] + .03, 1.3, f"{V[2]:,}", sh(2), 13, 11, INK, INK, "Inner value")
            xa = CX[i] + (r[1] + r[2]) / 2
            line(s, xa, cy, CX[i] + r[0] + .10, cy, "3A4350", .8, name="Leader")
            two_lines(s, CX[i] + r[0] + .13, cy - .19, .92, f"{V[1]:,}", sh(1), 13, 11, INK, INK, "Middle value", align="l")
        else:
            two_lines(s, CX[i], yb + .01, 1.1, f"{V[2]:,}", sh(2), 13, 11, INK, INK, "Inner value")
        if i == 0:
            xa = CX[i] - (r[1] + r[2]) / 2
            line(s, xa, cy, CX[i] - r[0] - .10, cy, "3A4350", .8, name="Leader")
            two_lines(s, CX[i] - r[0] - .13, cy - .19, .66, f"{V[1]:,}", sh(1), 13, 11, INK, INK, "Middle value", align="r")
        if i == 1:
            a = rad(47)
            m = (r[1] + r[2]) / 2
            q = r[0] + .13
            line(s, CX[i] + m * math.cos(a), cy + m * math.sin(a), CX[i] + q * math.cos(a), cy + q * math.sin(a), "3A4350", .8, name="Leader")
            two_lines(s, CX[i] + q * math.cos(a) + .03, cy + q * math.sin(a) - .02, .8, f"{V[1]:,}", sh(1), 13, 11, INK, INK, "Middle value", align="l")
    for i in range(2):
        A, B = c["years"][i][1], c["years"][i + 1][1]
        xa, xb = CX[i] + R_[i][0] + .025, CX[i + 1] - R_[i + 1][0]
        xm = (xa + xb) / 2 + (.02 if i == 0 else -.12)
        t = (xm + .15 - xa) / (CX[i + 1] - xa)
        ho = .5 * R_[i][0] + .02 + t * (R_[i + 1][0] - .5 * R_[i][0] - .02)
        for j, k in enumerate((1, 0)):
            y = cy - ho - .22 - j * .19
            dot(s, xm - .19, y + .09, .045, TONES[k], "Growth mark")
            put(s, xm - .11, y, .5, .18, f"{B[k] / A[k]:.1f}X", 11, INK, name="Growth", anchor="m")
        pill(s, xm - .21, cy - .095, .42, .19, r=.04, fill=NAVY, line=WHITE, lw=.9, name="Growth box")
        put(s, xm - .21, cy - .095, .42, .19, f"{B[2] / A[2]:.1f}X", 11, WHITE, True, name="Growth", align="c", anchor="m")
    line(s, x0 + .24, 4.40, x1, 4.40, "C6CCD5", .9, name="Legend rule")
    x = x0 + .24
    for k, t in enumerate(c["layers"]):
        rect(s, x, 4.51, .15, .15, fill=TONES[k], name="Legend mark")
        wd = width(t, 11.5) + .06
        put(s, x + .21, 4.48, wd, .21, t, 11.5, INK, name="Legend", anchor="m")
        x += wd + .38
    for j, t in enumerate(c["note"].split("\n")):
        md(s, x1 - 2.25, 4.43 + j * .175, 2.25, .19, t.replace(" | ", " "), 10.5, INK, name="Chart note", align="r")
    # lower chart
    strip(s, x0, 4.87, w, .285, c["head2"], fill=dark, pt=13.5, shape="round", name="Panel head")
    ti, D = c["returns"]
    put(s, x0 + .26, 5.24, 3.9, .22, ti, 12, INK, name="Chart title")
    bars(s, 1.80, 6.56, 1.38, .56, 1.02, D, c.get("suffix", ("%",))[0], tones=[TONES[0], tint(TONES[1], .45), None], lpt=12)
    line(s, 5.62, 5.36, 5.62, 6.64, MID, 1.0, name="Rule")
    n = rows(c["words"].replace("**", ""), 14, 1.86)
    md(s, 5.84, 6.0 - n * .118, 1.92, n * .236 + .03, c["words"], 14, INK, name="Statement")
    # right panel
    xr, wr = 8.01, 4.64
    strip(s, xr, 1.314, wr, .285, c["head3"], fill=dark, pt=13.5, shape="round", name="Panel head")
    open_panel(s, xr + .01, 1.60, wr, 5.31, color="B4BBC5", lw=2.2, r=.34)
    suf = c.get("suffix", ("%", "%"))[1]
    for g, (t, D) in enumerate(c["groups"]):
        y = 1.70 + g * 1.765
        put(s, xr + .12, y, wr - .14, .24, t, 12.5, INK, True, name="Chart title", align="c", anchor="m")
        P = bars(s, 8.57, y + 1.39, 1.635, .55, .99, D, suf)
        (xa, ya), (xb, yb) = P[0], P[2]
        xl, xm = xa + .55, P[1][0] + .275
        lift = 0
        for q in (P[1][0], P[1][0] + .42):                       # the arrow stays clear of the middle bar
            lift = max(lift, (ya + (yb + .02 - ya) * (q - xl) / (xb - .04 - xl)) - (P[1][1] - .06))
        arrow(s, xl, ya - lift, xb - .04, yb + .02 - lift * .8, MID, 1.6, name="Trend arrow")
        if g < 2:
            line(s, xr + .14, y + 1.73, xr + wr, y + 1.73, "AEB9DA", .9, name="Group rule")
    raise_notes(s)


make("widening_bubbles", draw, [CONTENT, ALT, STRESS], os.path.dirname(os.path.abspath(__file__)), NOTES)
