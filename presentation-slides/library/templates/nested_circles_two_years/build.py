"""Nested circles over two years. The upper row holds one set of nested circles for each year, areas to scale: the whole market, the
part we look at, and the part inside that. Dashed lines join the tops and carry the yearly growth, worked out from the values. The
lower row splits the inner part into a ring for each year. A rounded frame parts the rows and a comment column stands at the right."""
import os, sys
sys.path[:0] = [os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "..", "tool", "kits")]
from av_frames_charts import *

CONTENT = {"title": "Small Roasters Add USD 105 Mn of Sales and Grow by 16% a Year", "sub": "The whole coffee market grows at a third of that pace, by 5% a year (2025 to 2030)", "icon": "coffee", "no": "11", "report": "Coffee Roasters Report  |  Month Year",
           "head": "Small roasters are set to sell almost one cup of coffee in five by 2030", "row1": "Coffee market(1)\nUSD Mn (share)", "row2": "Small roasters\nsplit by place\nof sale (%)",
           "rings": ["All coffee", "Fresh roasted(2)", "Sold by small\nroasters(2)"], "years": [("2025", 2025, [820, 270, 95]), ("2030E", 2030, [1045, 435, 200])],
           "centre": "USD {} Mn", "parts": ["Own cafes", "Online shops", "Offices", "Hotels", "Restaurants", "Food shops(3)", "Markets", "Gyms", "Others"], "split": [[21, 19, 14, 12, 10, 9, 6, 4, 5], [19, 24, 15, 11, 9, 8, 5, 4, 5]],
           "notes": [["**Fresh roasted coffee makes up 33%** of a USD 820 Mn market and **grows by 10% a year** until 2030", "**Small roasters grow by 16% a year**, which lifts them from **12% to 19% of all coffee sold** in five years"],
                     ["**Online shops** become the largest channel and move **from 19% to 24%**, helped by monthly plans", "**Own cafes, hotels and restaurants** add sales each year, **but more slowly than the group as a whole**"]],
           "source": "Source: sample data for this template. Note: areas are to scale.\n(1) Beans and ground coffee, no ready drinks (2) Roasted less than four weeks before sale (3) Grocery stores and corner shops"}
ALT = {"title": "Third Party Warehouses Take a Larger Part of a Growing Market", "sub": "The part run by outside firms doubles in five years", "icon": "warehouse", "no": "12", "report": "Report name  |  Month Year",
       "head": "By 2030, outside firms run more than a third of all space", "row1": "Storage space\nMn sq ft (share)", "row2": "Outside operators\nsplit by user (%)",
       "rings": ["All space", "Run by outside\noperators"], "years": [("2025", 2025, [310, 78]), ("2030E", 2030, [455, 160])],
       "centre": "{} Mn\nsq ft", "parts": ["Retail", "Food", "Medicine", "Car parts", "Others"], "split": [[34, 24, 14, 12, 16], [30, 27, 18, 11, 14]],
       "notes": [["**Outside operators run 25%** of all space today, and are set to reach **35% by 2030**", "All space grows at **8% a year**, half the pace of outside operators"], ["**Food and medicine** take a larger part, because both need cold rooms", "**Retail** stays the largest user"]],
       "source": "Source: sample data for this template. Note: areas are to scale."}
STRESS = {"title": "Small Service Firms Are Giving Way to Larger Groups With Long Contracts", "sub": "Four layers of the market, from all spending down to the firms that hold contracts of three years or more", "icon": "briefcase-business", "no": "104", "report": "A Longer Report Name  |  Month Year",
          "head": "At every layer of the market, larger groups with long contracts win more of the work", "row1": "Service spending\nUSD Mn (share)", "row2": "Spending under\nlong contracts\nby service (%)",
          "rings": ["All spending", "Outside firms", "Larger groups", "Contracts of three\nyears or more"], "years": [("2023", 2023, [1100, 700, 390, 190]), ("2029E", 2029, [1460, 1010, 640, 372])],
          "centre": "USD {} Mn", "parts": ["Cleaning and care", "Security staff", "Repairs and upkeep", "Food service", "Energy control", "Grounds and roads", "Waste", "Others"], "split": [[24, 18, 16, 13, 9, 7, 5, 8], [21, 15, 19, 12, 14, 6, 6, 7]],
          "notes": [["**Larger groups hold 35%** of all spending in 2023 and are set to hold **44% in 2029**", "**Long contracts grow at 12% a year**, more than twice the pace of all spending"], ["**Energy control** gains most, as clients ask one firm to run the whole site", "**Cleaning and security** lose share but still grow in value each year"]],
          "source": "Source: sample data for this template. Note: areas are to scale. 2029 is an estimate.\nShares are of all spending in the same year."}
NOTES = "Nested circles, two years. rings: 2 to 4 layers from the outside in. years: label, year as a number, values from the outside in. split: shares for each year that add up to 100. Growth is worked out."
PART = [BLUE, NAVY, TEAL, "6E93C4", VIOLET, AMBER, "7CC7BE", "B3A9DE", "C9CDD3"]


def draw(s, c):
    page(s, c, "tab", c["icon"], c["no"])
    x0, xr = 1.314, 9.97
    strip(s, x0, 1.314, xr - x0, .345, c["head"], fill="34466A", pt=14, shape="round", name="Panel head")
    open_panel(s, x0 + .01, 1.66, 11.32, 5.25, color="B4BBC5", lw=2.2, r=.34)
    line(s, 2.79, 1.91, 2.79, 4.08, MID, 1.2, name="Row rule")
    line(s, xr, 1.91, xr, 4.08, MID, 1.2, name="Row rule")
    corner(s, x0 + .18, 4.40, 1.296, 2.37, .24, MID, 1.2)
    corner(s, 2.90, 4.40, xr - 2.90, 2.37, .24, MID, 1.2)
    put(s, x0 + .18, 2.60, 1.28, .85, c["row1"], 12.5, INK, True, name="Row label", anchor="m")
    put(s, x0 + .18, 5.20, 1.28, .85, c["row2"], 12.5, INK, True, name="Row label", anchor="m")
    Y = c["years"]
    n = len(c["rings"])
    F = {2: ["B9CBE3", NAVY], 3: ["B9CBE3", "4F7DB8", NAVY], 4: ["C9D6E8", "8FAED2", "3E72AE", NAVY]}[n]
    CX = (4.26, 7.08)
    big = max(v[2][0] for v in Y)
    RM, base = 1.0, 4.16
    tops = []
    for cx, (lab, _, V) in zip(CX, Y):
        put(s, cx - .8, 1.87, 1.6, .28, lab, 15, MID, True, name="Year", align="c", anchor="m")
        row = []
        for i, v in enumerate(V):
            r = RM * math.sqrt(v / big)
            b = base - .06 * i
            oval(s, cx - r, b - 2 * r, 2 * r, 2 * r, fill=F[i], name=f"Circle layer {i + 1}")
            row.append((b - 2 * r, r))
        tops.append(row)
        for i, v in enumerate(V):
            t, r = row[i]
            nxt = row[i + 1][0] if i + 1 < n else None
            m = (t + nxt) / 2 + (.02 if i else .03) if nxt else t + r + .04
            col = INK if i == 0 or (n == 4 and i == 1) else WHITE
            if i == n - 1:
                two_lines(s, cx, t + r - .19, 2 * r, f"{v:,}", f"{v / V[0]:.0%}", 12.5, 10.5, col, col, "Circle value")
            else:
                put(s, cx - .75, m - .11, 1.5, .22, f"{v:,} ({v / V[0]:.0%})", 12 if n < 4 else 11, col, True, name="Circle value", align="c", anchor="m")
    for i in range(n):
        (t0, _), (t1, _) = tops[0][i], tops[1][i]
        if n < 4:
            dash(s, CX[0], t0, CX[1], t1, "2B3340", .9, "dash", "Growth line")
        else:                                                   # four lines lie close together, so each opens for its own words
            f = lambda q: (CX[0] + (CX[1] - CX[0]) * q, t0 + (t1 - t0) * q)  # noqa: B023, E731
            q_ = 0
            if i:                                               # the line starts to the right of the words that stand just above it
                v_ = Y[0][2][i - 1]
                q_ = (width(f"{v_:,} ({v_ / Y[0][2][0]:.0%})", 11, True) / 2 + .06) / (CX[1] - CX[0])
            for q0, q1 in ((q_, .325), (.665, 1)):
                dash(s, *f(q0), *f(q1), "2B3340", .9, "dash", "Growth line")
        g = cagr(Y[0][2][i], Y[1][2][i], Y[1][1] - Y[0][1])
        ym = (t0 + t1) / 2
        wd = .92
        put(s, (CX[0] + CX[1]) / 2 - wd / 2 - (.02), ym - (.30 if n < 4 else .11), wd, .22, f"{g:.0f}% CAGR", 12, INK, True, name="Growth", align="c", anchor="m")
    yl = 2.98 - (n - 1) * .185 - .06 * sum(t.count("\n") for t in c["rings"])
    for i, t in enumerate(c["rings"]):
        k = t.count("\n") + 1
        dot(s, 8.31, yl + .10, .07, F[i], "Legend mark")
        put(s, 8.45, yl, 1.48, .20 * k + .02, t, 11.5, INK, True, name="Legend")
        yl += .20 * k + .17
    # rings
    cy, r1, r0 = 5.67, .93, .555
    cols = PART[:len(c["parts"]) - 1] + [PART[-1]]
    for cx, (lab, _, V), sp in zip(CX, Y, c["split"]):
        M = donut(s, cx, cy, r0, r1, list(zip(sp, cols)), "Split")
        ring_labels(s, M, cx, cy, r1, sp, cols, dark=(AMBER, "7CC7BE", "B3A9DE", "C9CDD3"))
        put(s, cx - r0, cy - .33, 2 * r0, .66, c["centre"].format(f"{V[-1]:,}") + f"\n({lab})", 12, INK, True, name="Ring centre", align="c", anchor="m")
    k = len(c["parts"])
    p = min(.245, 2.1 / k)
    yl = cy - p * (k - 1) / 2
    for i, t in enumerate(c["parts"]):
        dot(s, 8.31, yl + i * p, .07, PART[i] if i < k - 1 else PART[-1], "Legend mark")
        put(s, 8.45, yl + i * p - .11, 1.48, .22, t, 11.5, INK, name="Legend", anchor="m")
    # comments
    cxl, cw = 10.17, 2.46
    put(s, cxl, 1.31, cw, .34, "Commentary", 14.5, INK, True, name="Comment head", anchor="m")
    for y, h, T in ((1.68, 2.42, c["notes"][0]), (4.40, 2.37, c["notes"][1])):
        corner(s, cxl, y, cw, h, .20, "B4BBC5", 1.1)
        w = cw - .20
        H = [rows(t.replace("**", ""), 11.5, w - .08) * 11.5 * 1.2 / 72 + .02 for t in T]
        gap = .30
        yy = y + (h - sum(H) - gap * (len(T) - 1)) / 2 + .02
        for j, t in enumerate(T):
            md(s, cxl, yy, w, H[j] + .02, t, 11.5, INK, name="Comment")
            yy += H[j] + gap
            if j < len(T) - 1:
                line(s, cxl, yy - gap / 2, cxl + w - .1, yy - gap / 2, "B4BBC5", 1.0, name="Comment rule")
    raise_notes(s)


make("nested_circles_two_years", draw, [CONTENT, ALT, STRESS], os.path.dirname(os.path.abspath(__file__)), NOTES)
