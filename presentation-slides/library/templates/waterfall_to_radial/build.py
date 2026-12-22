"""Waterfall to radial hub. A waterfall of three or four steps, with the amount per year in a box over each step, ends in a total that
opens like a horn into a tinted panel. In the panel a hub holds the total and four to six small dials round it show how it splits. A
row of neutral name plates sits below a dashed rule, and four pale cards with line icons at the right hold the key points."""
import os, sys
sys.path[:0] = [os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "..", "tool", "kits")]
from av_frames_charts import *
from duo_icons import LIT, two_tone

CONTENT = {"title": "Old schools need new classrooms, warm rooms and safe labs by 2046", "no": 14, "head": "Rebuilding every old school costs USD 4.2 Bn in an average year until 2046(1)", "unit": "USD Bn", "total": "USD 84 Bn",
           "steps": [("2027-32", 6, 18), ("2033-40", 8, 36), ("2041-46", 6, 30)],
           "parts": [("Classrooms", 36, 1), ("Heating\nand air", 23, 1), ("Science labs\nand tools", 14, 0), ("Sports halls and yards", 12, 0), ("School\nkitchens", 8, 0), ("Solar\nroofs", 7, 0)],
           "head2": "Lenders that have already paid for new school buildings", "plates": ["Lender A", "Lender B", "Lender C", "Lender D", "Lender E", "Lender F", "Lender G", "Lender H"],
           "take": [("school", "**One school in three** is more than sixty years old and costs too much to heat"), ("users", "**Classrooms and heating** come first in every town, and between them they take **59% of the budget**"), ("sun", "Smaller items such as **kitchens and solar roofs** pay for themselves in nine years"), ("landmark", "**Eight lenders** have agreed to offer towns **thirty year loans**")],
           "source": "Source: sample data for this template. (1) Old schools are those built more than sixty years ago, counted on the first day of the school year"}
ALT = {"title": "New water networks will cost USD 96 Bn between now and 2040", "no": 9, "head": "Spending rises in each period and peaks after 2035", "unit": "USD Bn", "total": "USD 96 Bn",
       "steps": [("2026-30", 5, 21), ("2031-35", 5, 33), ("2036-40", 5, 42)],
       "parts": [("Pipes", 38, 1), ("Treatment\nplants", 27, 1), ("Meters", 14, 0), ("Reservoirs", 12, 0), ("Leak\nrepair", 9, 0)],
       "head2": "Funds that already hold water assets", "plates": ["Fund A", "Fund B", "Fund C", "Fund D", "Fund E", "Fund F"],
       "take": [("droplet", "**Pipes and plants** take two thirds of the money"), ("coins", "**Public loans** cover the first five years"), ("shield-check", "**Fixed returns** make the assets safe to hold"), ("users", "**Six funds** already own networks in the region")],
       "source": "Source: sample data for this template"}
STRESS = {"title": "The next four waves of hospital building need USD 640 Bn, and more than half of it goes to sites that do not exist today", "no": 118, "head": "Spending on new and rebuilt hospitals by period, with the average for each year", "unit": "USD Bn", "total": "USD 640 Bn",
          "steps": [("FY2026-29", 4, 88), ("FY2030-34", 5, 152), ("FY2035-39", 5, 186), ("FY2040-45", 6, 214)],
          "parts": [("New hospitals", 34, 1), ("Day care\ncentres", 21, 1), ("Machines and\nequipment", 17, 0), ("Staff homes and schools", 12, 0), ("Digital\nrecords", 9, 0), ("Power and\nwater", 7, 0)],
          "head2": "Groups that have announced plans for new hospitals in at least three regions", "plates": ["Hospital Group A", "Hospital Group B", "Hospital Group C", "Hospital Group D", "Hospital Group E", "Hospital Group F", "Hospital Group G", "Hospital Group H"],
          "take": [("hospital", "**New hospitals and day care centres** take 55% of all spending over the four periods to 2045"), ("zap", "**Power and water** need the least money but come first, because no new site can open without them"), ("graduation-cap", "**Training** must start early, because it takes six years before a new doctor can work alone in a ward"), ("landmark", "**Public money** covers the first period. Private groups are expected to fund **60% of the rest**")],
          "source": "Source: sample data for this template. FY2040-45 covers six years, all other periods cover four or five years"}
NOTES = "Waterfall to radial hub. steps: 3 or 4, each label, years in the period, amount. parts: 4 to 6 with a share, 1 = bold name, shares add up to 100. plates: 6 or 8 names (use real logos only when the user gives them). take: 4 cards, icon and words. The boxes and the average are worked out."
TINT, MAINC, SOFTC = HUE["teal"][3], HUE["teal"][1], HUE["teal"][2]


def draw(s, c):
    page(s, {**c, "source": ""}, "line", no=c["no"])
    low_title(s, c)
    house(s)
    put(s, L, 7.20, 11.6, .18, c["source"], 8.5, GREY, name="Source", anchor="m")
    put(s, L, 1.38, 8.3, .30, c["head"], 16, SLATE, True, name="Chart head", anchor="m")
    raise_notes(s)
    S = c["steps"]
    n = len(S)
    tot, yrs = sum(v for *_, v in S), sum(y for _, y, _ in S)
    x0, xT = .56, 3.56
    p = (xT - x0) / n
    w = .665 if n == 3 else .56
    base, H = 4.53, 1.94
    bw = min(.81, p - .08)
    # horn from the total into the panel
    px0, px1, py0, py1 = 5.48, 8.64, 1.82, 5.235
    xr = xT + .665
    U = bez((xr, base - H), (xr + .62, base - H), (px0 - .10, base - H - .10), (px0, py0), 20)
    D_ = bez((xr, base), (xr + .62, base), (px0 - .10, base + .12), (px0, py1), 20)
    poly(s, U + D_[::-1], fill=[(0, tint(MAINC, .62)), (30, TINT), (62, mix(TINT, SOFTC, .16)), (100, TINT)], ang=0, name="Horn")
    rect(s, px0, py0, px1 - px0, py1 - py0, fill=TINT, name="Split panel")
    cols = ["D5D9DF", HUE["blue"][2], HUE["amber"][2], "4A7DB8"]
    put(s, .50, 2.51, 1.2, .22, c["unit"], 12, INK, name="Unit", anchor="m")
    acc = 0
    for i, (t, y, v) in enumerate(S):
        x = x0 + p * i
        h = H * v / tot
        yt = base - H * acc / tot - h
        rect(s, x, yt, w, h, fill=cols[i], name=f"Step {i + 1}")
        put(s, x, yt, w, h, f"{v}", 13, INK if i < 3 else WHITE, name="Step value", align="c", anchor="m")
        xn = x0 + p * (i + 1) if i < n - 1 else xT
        line(s, x + w, yt, xn, yt, "B7BEC8", 1.6, name="Step link")
        put(s, x + w / 2 - p / 2, base + .07, p, .24, t, 12.5 if n == 3 else 11, INK, name="Period", align="c", anchor="m")
        rect(s, x + w / 2 - bw / 2, 1.85, bw, .41, fill=WHITE, line=CORAL, lw=1.4, name="Yearly box")
        put(s, x + w / 2 - bw / 2, 1.85, bw, .41, f"{v / y:.1f}\u00a0/\u00a0year" if n == 3 else f"{v / y:.1f}\na year", 12 if n == 3 else 11, INK, name="Yearly amount", align="c", anchor="m")
        acc += v
    rect(s, xT, base - H, .665, H, fill=[(0, MAINC), (100, tint(MAINC, .22))], ang=90, name="Total")
    put(s, xT, base - H, .665, H, f"{tot}", 14, WHITE, True, name="Total value", align="c", anchor="m")
    put(s, xT - .1, base + .07, .865, .24, "Total", 12.5, INK, True, name="Period", align="c", anchor="m")
    ba = xT + .3325 - (x0 + p * (n - 1) + w / 2) - bw / 2 - (p - bw)          # half the width that leaves the same gap as between the others
    rect(s, xT + .3325 - ba, 1.85, 2 * ba, .41, fill=WHITE, line=CORAL, lw=1.4, name="Yearly box")
    put(s, xT + .3325 - ba, 1.85, 2 * ba, .41, f"Average:\n{tot / yrs:.1f}\u00a0/\u00a0year", 11.5 if n == 3 else 10.5, INK, name="Yearly amount", align="c", anchor="m", gap=.9).text_frame.paragraphs[0].runs[0].font.bold = True
    line(s, x0 - .16, base, xr + .16, base, "AEB6C0", 1.6, name="Base line")
    # hub and dials
    cx, cy, R_ = 7.01, 3.55, .88
    oval(s, cx - R_, cy - R_, 2 * R_, 2 * R_, fill=[(0, shade(MAINC, .22)), (100, tint(MAINC, .06))], ang=60, name="Hub")
    put(s, cx - R_, cy - .22, 2 * R_, .44, c["total"], 20, WHITE, True, name="Hub total", align="c", anchor="m")
    P = c["parts"]
    m = len(P)
    r, q = (.365, 1.08) if m <= 6 else (.29, 1.13)
    for i, (t, v, b) in enumerate(P):
        a = 360 * i / m - 90
        x, y = cx + q * math.cos(rad(a)), cy + q * math.sin(rad(a))
        shadow(oval(s, x - r, y - r, 2 * r, 2 * r, fill=WHITE, line=SOFTC, lw=1.4, name="Dial plate"), 4, 1.5, 90, 14)
        dial(s, x, y, r * .82, v / 100, MAINC, "ECEEF1", .70)
        put(s, x - r, y - .14, 2 * r, .28, f"{v}%", 15 if m <= 6 else 12.5, INK, name="Dial value", align="c", anchor="m")
        k = t.count("\n") + 1
        h = .185 * k + .02
        ca, sa = math.cos(rad(a)), math.sin(rad(a))
        pt = 11.5 if m <= 6 else 10.5
        if abs(ca) < .2:
            put(s, x - 1.1, (y - r - .05 - h) if sa < 0 else y + r + .04, 2.2, h, t, pt, INK, bool(b), name="Dial name", align="c", gap=.95)
        elif m <= 6:
            up = sa < 0
            put(s, x - .60, (y - r - .05 - h) if up else y + r + .05, 1.2, h, t, pt, INK, bool(b), name="Dial name", align="c", gap=.95)
        else:
            wd = 1.05
            lx = x + r + .05 if ca > 0 else x - r - .05 - wd
            put(s, lx, y - h / 2 + sa * .10, wd, h, t, pt, INK, bool(b), name="Dial name", align="l" if ca > 0 else "r", gap=.95)
    # plates
    dash(s, L, 5.385, 8.64, 5.385, "9AA5B2", .9, "dash", "Section rule")
    put(s, L, 5.50, 8.3, .30, c["head2"], 16, SLATE, True, name="Plate head", anchor="m")
    N = c["plates"]
    k = math.ceil(len(N) / 2)
    pw = (8.64 - .40) / k
    CC = PLATE
    for i, t in enumerate(N):
        ro, co = divmod(i, k)
        x, y = .40 + pw * co, 5.90 + .60 * ro
        pt = 15 if width(t, 15, True) < pw - .66 else 12
        tw = width(t, pt, True)
        xx = x + (pw - (tw + .42)) / 2
        plate_mark(s, i % 8, xx, y + .125, .31, CC[i % 8])
        put(s, xx + .42, y + .08, tw + .08, .40, t, pt, CC[i % 8], True, name="Name plate", anchor="m")
        if co:
            line(s, x, y + .02, x, y + .52, "D2D8E0", .8, name="Plate divider")
        if ro == 0:
            line(s, x + .08, y + .575, x + pw - .08, y + .575, "D2D8E0", .8, name="Plate rule")
    # key points
    line(s, 8.85, 1.41, 8.85, 6.97, "9AA5B2", .9, dash="dash", name="Column rule")
    put(s, 9.01, 1.38, 3.6, .30, "Key takeaways", 16, SLATE, True, name="Key points head", anchor="m")
    for i, (ic, t) in enumerate(c["take"]):
        x, y = 9.05 + 2.12 * (i % 2), (1.95, 4.52)[i // 2]
        w, h = 1.79, 2.33
        rect(s, x, y, w, h, fill=[(0, "FFFFFF"), (45, "E8F0F9"), (72, "DFEAF6"), (100, "ECF3FA")], ang=90, name="Key point card")
        two_tone(s, ic, x + w / 2 - .25, y + .14, .50, "33415A", MAINC, LIT.get(ic, (-1,)), 1.5)
        md(s, x + .10, y + .74, w - .20, h - .78, t, 12, INK, name="Key point", align="c", anchor="m")
    raise_notes(s)


make("waterfall_to_radial", draw, [CONTENT, ALT, STRESS], os.path.dirname(os.path.abspath(__file__)), NOTES)
