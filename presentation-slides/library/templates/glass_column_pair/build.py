"""Glass columns. A soft glow page with one short paragraph at the left and two to four see-through glass columns at the right, each on
a clear plinth, their heights drawn to scale. A lit label floats over each column with a fan of light under it, the date hangs in a
dashed tag, and a disc on the arrow between two columns holds the yearly growth, worked out from the values. One or two centred lines
with lit figures close the page."""
import os, sys
sys.path[:0] = [os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "..", "tool", "kits")]
from av_frames_charts import *

CONTENT = {"title": "The harvest from glass farms is set to triple in four years", "report": "Glass Farms\u00a0|\u00a0Fresh Food in Every Season", "no": 6,
           "lead": "Two things push the harvest up at the same time. Shoppers want fresh food from nearby in every season, and growers who work under glass can pick all year round, with a tenth of the water that an open field needs.",
           "unit": "Mt", "columns": [("Mar 2026", 2026, 2.4), ("Mar 2030", 2030, 7.7)],
           "close": "New glass roofs now being built add **more than 5 Mt** of food,\nand growers borrow **USD 11 Bn** to pay for them(1)", "source": "Source: sample data for this template | (1) Loans for glass, pumps and cold rooms"}
ALT = {"title": "Three steps take the network from one region to the whole country", "report": "Report name\u00a0|\u00a0Month Year", "no": 8,
       "lead": "Each step rests on the one before it. The first sites paid for the second region, and the second region gives the scale that a national contract asks for.",
       "unit": "Mn", "columns": [("FY22", 2022, 12), ("FY25", 2025, 27), ("FY28", 2028, 58)],
       "close": "The next step needs **31 Mn** more boxes a year in three regions", "source": "Source: sample data for this template"}
STRESS = {"title": "Demand has grown at every count since 2016, and the pace has held through two slow years for the wider economy", "report": "A Longer Report Name\u00a0|\u00a0Month Year", "no": 112,
          "lead": "Demand comes from fresh food, medicine and online grocery. All three have grown at every count since 2016, and none of them makes up more than half of the total, so one slow year in one group does not stop the whole market.",
          "unit": "kt", "columns": [("Mar 2016", 2016, 420), ("Mar 2020", 2020, 710), ("Mar 2024", 2024, 1150), ("Mar 2028", 2028, 1840)],
          "close": "The market needs **690 kt** more by March 2028, close to what was\nadded in the **eight years before**, and most of it in smaller cities", "source": "Source: sample data for this template | 2028 is an estimate"}
NOTES = "Glass columns. 2 to 4 columns: label, year as a number, value. The growth in the discs is worked out from the values. close: 1 or 2 lines, ** round the figures that are lit. lead: up to 45 words."


def fan(s, cx, y0, y1, w0, name="Fan of light"):
    poly(s, [(cx - w0 / 2, y0), (cx + w0 / 2, y0), (cx, y1)], fill=[(0, "4A7BD0", 0), (45, "2F62B8", 26), (100, "123C80", 92)], ang=90, name=name)


def plinth(s, cx, cy, a, h, name="Plinth"):
    """a clear square slab seen from above the corner; cx, cy: the middle of its top"""
    b = a * .53
    T, R_, F, L_ = (cx, cy - b), (cx + a, cy), (cx, cy + b), (cx - a, cy)
    soft(poly(s, [(cx - a * 1.0, cy + h + .05), (cx, cy - b * .3), (cx + a * 1.12, cy + h + .05), (cx + .04, cy + b + h + .10)], fill="5B7FC0", alpha=58, name=name + " shade"), 8)
    poly(s, [L_, F, (cx, cy + b + h), (cx - a, cy + h)], fill=[(0, "8FB0E2", 88), (50, "DCE8F8", 62), (100, "A9C3EA", 84)], ang=0, name=name + " left")
    poly(s, [F, R_, (cx + a, cy + h), (cx, cy + b + h)], fill=[(0, "C3D6F2", 84), (50, "EDF3FC", 62), (100, "86A8DC", 88)], ang=0, name=name + " right")
    poly(s, [T, R_, F, L_], fill=[(0, "B7CDEF", 84), (45, "EEF4FD", 58), (100, "AFC8EC", 84)], ang=40, line="FFFFFF", lw=.8, name=name + " top")
    k = .82
    poly(s, [(cx, cy - b * k), (cx + a * k, cy), (cx, cy + b * k), (cx - a * k, cy)], line="8FB0E2", lw=.6, line_alpha=70, name=name + " inner line")
    for p, q in ((L_, F), (F, R_)):
        fade_line(s, [p, q], "FFFFFF", 1.3, ((0, 30), (50, 100), (100, 30)), name=name + " light")
    line(s, cx, cy + b, cx, cy + b + h, "FFFFFF", 1.0, alpha=80, name=name + " corner light")


def column(s, cx, base, a, h, name="Column"):
    """a clear square column. base: the y of its side corners on the plinth"""
    b = a * .43
    t = base - h
    TT, TR, TF, TL = (cx, t - b), (cx + a, t), (cx, t + b), (cx - a, t)
    BR, BF, BL, BB = (cx + a, base), (cx, base + b), (cx - a, base), (cx, base - b)
    # dark foot that shows through
    poly(s, [BB, BR, BF, BL], fill=[(0, "4E8FD2"), (100, "7DB2E6")], ang=60, name=name + " foot")
    poly(s, [TT, TR, BR, BB], fill=[(0, "9CC6EE", 90), (100, "79AEE2", 92)], ang=90, name=name + " back right")
    poly(s, [TT, TL, BL, BB], fill=[(0, "8FBDEA", 90), (100, "6FA6DD", 92)], ang=90, name=name + " back left")
    # front faces, with the back upright seen through the middle of each
    for sg, st in ((-1, [(0, "5E9AD8", 92), (9, "BBDBF8", 86), (38, "A7CEF4", 78), (48, "D3E8FC", 80), (60, "9CC8F1", 80), (92, "C8E1FA", 88), (100, "6FA8E0", 95)]),
                   (1, [(0, "6FA8E0", 95), (8, "DDEEFD", 88), (40, "B5D7F7", 78), (52, "E4F1FE", 84), (64, "A3CCF2", 80), (91, "C2DEF9", 88), (100, "4F8ED0", 95)])):
        poly(s, [(cx + sg * a, t), TF, BF, (cx + sg * a, base)] if sg < 0 else [TF, (cx + a, t), (cx + a, base), BF], fill=st, ang=0, name=name + (" left" if sg < 0 else " right"))
        x = cx + sg * a * .56
        line(s, x, t + b * .44, x, base + b * .44, "FFFFFF", .8, alpha=62, name=name + " inner light")
    for q, al in ((.30, 24), (.62, 18)):                    # soft bands of light across the body
        y = t + h * q
        soft(poly(s, [(cx - a * .94, y), (cx, y + b), (cx + a * .94, y), (cx + a * .94, y + .16), (cx, y + b + .16), (cx - a * .94, y + .16)], fill="FFFFFF", alpha=al, name=name + " band of light"), 4)
    # the liquid blue foot
    poly(s, [(cx - a, base - .18), (cx, base + b - .18), (cx + a, base - .18), BR, BF, BL], fill=[(0, "4E94DC", 10), (100, "2F74C4", 66)], ang=90, name=name + " foot tone")
    poly(s, [(cx - a, base - .18), (cx, base + b - .18), (cx + a, base - .18)], close=False, line="E6F2FE", lw=.8, line_alpha=85, name=name + " foot line")
    # top: a rim and a clear lid
    poly(s, [TT, TR, TF, TL], fill=[(0, "5E93D4"), (100, "9CC6F0")], ang=40, name=name + " rim")
    k = .84
    poly(s, [(cx, t - b * k), (cx + a * k, t), (cx, t + b * k), (cx - a * k, t)], fill=[(0, "6E8FD6"), (50, "9DBBEA"), (100, "CFE2F9")], ang=70, line="DCEBFC", lw=.7, name=name + " lid")
    line(s, cx, t + b, cx, base + b, "4E8AD0", 1.5, name=name + " front edge")
    line(s, cx + .018, t + b + .02, cx + .018, base + b - .02, "FFFFFF", .8, alpha=90, name=name + " front light")
    for sg in (-1, 1):
        line(s, cx + sg * a, t, cx + sg * a, base, "3F7CC4", 1.3, name=name + " edge")
    poly(s, [TL, TF, TR], close=False, line="EAF4FE", lw=1.2, name=name + " rim light")


def draw(s, c):
    page(s, dict(c), "glow", no=c["no"])
    soft_dots(s)
    put(s, L, 1.50, 4.75, rows(c["lead"], 18, 4.75) * .30 + .06, c["lead"], 18, INK, name="Lead paragraph")
    C = c["columns"]
    n = len(C)
    a = {2: .455, 3: .40, 4: .34}[n]
    X = {2: [7.31, 10.74], 3: [6.95, 9.25, 11.55], 4: [6.42, 8.28, 10.14, 12.0]}[n]
    base = 5.29 if n == 2 else 5.05
    H = 2.62
    top = max(v for _, _, v in C)
    fmt = lambda v: num(v, 1 if any(not float(q).is_integer() for _, _, q in C) else 0)  # noqa: E731
    line(s, X[0], base + .18, X[-1] + 1.05 if n == 2 else 12.95, base + .18, "B4BBC5", .8, name="Ground line")
    tops = []
    m = mark(s)
    for x, (lab, yr, v) in zip(X, C):
        h = H * v / top
        plinth(s, x, base + .12, a * 1.70, .115)
        plinth(s, x, base + .02, a * 1.10, .07, "Upper plinth")
        column(s, x, base, a, h)
        tops.append(base - h)
        fan(s, x, base - h - .30, base - h - .01, a * 3.2)
    grouped(s, m, "Glass columns")
    lw_ = {2: 1.20, 3: 1.16, 4: .98}[n]
    for x, t, (lab, yr, v) in zip(X, tops, C):
        pill(s, x - lw_ / 2, t - .92, lw_, .57 if n < 4 else .50, r=.10, fill=[(0, HUE["blue"][0]), (100, "4585D2")], ang=0, name="Value label")
        put(s, x - lw_ / 2, t - .92, lw_, .57 if n < 4 else .50, fmt(v) + "\u00a0" + c["unit"], {2: 21, 3: 19, 4: 15}[n], WHITE, name="Value", align="c", anchor="m", font=FONT)
        if n == 2:
            rect(s, x - 1.50, base - .44, 1.50 - a + .0, .35, line="7FA3D6", lw=1.0, dash="dash", name="Date tag")
            put(s, x - 1.50, base - .44, 1.50 - a, .35, lab, 14, HUE["blue"][0], True, name="Date", align="c", anchor="m")
        else:
            put(s, x - .9, base + .60, 1.8, .26, lab, 13.5, HUE["blue"][0], True, name="Date", align="c", anchor="m")
    r = {2: .62, 3: .43, 4: .36}[n]
    for i in range(n - 1):
        x0, x1 = X[i] + a + .10, X[i + 1] - a - .12
        y0, y1 = tops[i] + .0, tops[i + 1] + .06
        if n > 2:
            y0, y1 = tops[i] - .10, tops[i + 1] + .10
        g = cagr(C[i][2], C[i + 1][2], C[i + 1][1] - C[i][1])
        cx, cy = (x0 + x1) / 2, (y0 + y1) / 2
        arrow(s, x0, y0, x1, y1, HUE["blue"][0], 1.4, name="Growth arrow")
        shadow(oval(s, cx - r, cy - r, 2 * r, 2 * r, fill=[(0, NAVY), (100, "4585D2")], ang=0, name="Growth disc"), 6, 3, 60, 30)
        put(s, cx - r, cy - r * .66, 2 * r, r * .86, f"{g:.0f}%", {2: 27, 3: 19, 4: 16}[n], WHITE, name="Growth", align="c", anchor="m", font=FONT)
        put(s, cx - r, cy + r * .14, 2 * r, r * .5, "CAGR", {2: 14.5, 3: 11, 4: 10}[n], WHITE, True, name="Growth note", align="c", anchor="m")
    k = c["close"].count("\n") + 1
    md(s, 5.35, 6.08 if k > 1 else 6.22, 7.62, .36 * k + .04, c["close"], 17, "2B3340", lit=CORAL, big=20, name="Closing words", align="c", gap=.98)
    raise_notes(s)


make("glass_column_pair", draw, [CONTENT, ALT, STRESS], os.path.dirname(os.path.abspath(__file__)), NOTES)
