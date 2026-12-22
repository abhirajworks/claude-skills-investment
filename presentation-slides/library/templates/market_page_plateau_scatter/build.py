"""Market page with plateau scatter.
Idea: a small growth chart opens the page and a large scatter on a log scale carries it. A grey band shows how use rises with
income and then levels off, so the lit home market is seen far below its curve. Three small charts under it give the reasons.
Takes 6 to 16 points and three foot panels with 4 to 6 columns."""
import os
import sys
sys.path[:0] = [os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "..", "tool", "kits")]
from av_charts import *

F5 = ["HM", "CA", "CB", "CC", "CD"]
CONTENT = dict(
    title="World Air Travel Should Reach USD 1,140 Bn by 2028", sub="The home market has the most people yet to fly, many cheap seats and the lowest cost", icon="plane", no=22,
    growth=dict(head="Ticket sales are growing", unit="World sales of air tickets (USD Bn)", data=[("2024", 790), ("2028P", 1140)]),
    scatter=dict(head="People at home rarely fly", xname="Income for each person (USD thousand)", yname="Air trips in a year for\nevery ten people", x1=128, note="People at home fly once in four years,\nless than in most growing markets",
                 callout="Most markets level off\nat 30 trips", level=30, means=[(30, "Mean of rich\ncountries"), (4.2, "Mean of growing\ncountries")], lit="Home",
                 pts=[("Home", 9, 2.6), ("Country A", 17, 5.6), ("Country B", 25, 2.9), ("Country C", 28, 12.5), ("Country D", 36, 7.2), ("Country E", 39, 27), ("Country F", 54, 63), ("Country G", 56, 13), ("Country H", 64, 21),
                      ("Country I", 69, 7), ("Country J", 77, 15.5), ("Country K", 85, 8.8), ("Country L", 93, 21.5), ("Country M", 101, 12.6), ("Country N", 116, 7.4)]),
    panels=[dict(kind="cols", head="Home has the most people yet to fly", unit="People who have never flown (Mn)", data=list(zip(F5, [610, 540, 74, 96, 21])), lit=[0], flags=True, share_name="% of\nworld", share=["23%", "20%", "3%", "4%", "1%"]),
            dict(kind="cols", head="Cheap seats are easy to find at home", note="Nearly half of all seats at home cost less than USD 50, about twice the share in the whole world", note_at="head", unit="Seats sold for less than USD 50 (%)",
                 data=list(zip(F5, [46, 31, 18, 27, 21])), lit=[0], flags=True, fmt="{}%", avg=dict(v=24, text="Share in\nthe world")),
            dict(kind="cols", head="An hour in the air costs least at home", note="Low wages, full planes and short turns at the gate keep the cost of a flight hour down", note_at="head", unit="Cost of one flight hour for one seat (USD)", in_h=46,
                 data=list(zip(F5, [41, 58, 96, 173, 117])), lit=[0], flags=True)],
    source="Source: sample data for this template\nNote: The upright axis has a log scale. {codes}. Replace with the real source and date.", report="Regional Air Travel Report  |  Month Year")
ALT = dict(CONTENT, title="World Sales of Dishwashers Should Reach USD 61 Bn by 2028", sub="The home market has the most kitchens without one, little space and the lowest price", icon="utensils", growth=dict(head="Sales are growing", unit="World sales of dishwashers (USD Bn)", data=[("2020", 29), ("2024", 43), ("2028P", 61)]),
           scatter=dict(CONTENT["scatter"], head="Few homes own a dishwasher so far", yname="Homes with a dishwasher\nout of every hundred", note="Two in a hundred homes own one,\nless than in most growing markets", callout="Most markets level off\nat 32 homes", level=32, means=[(32, "Mean of rich\ncountries"), (6, "Mean of growing\ncountries")], x1=100, pts=[("Home", 12, 2.1), ("Country A", 22, 5), ("Country B", 31, 14), ("Country C", 39, 7.4), ("Country D", 48, 21), ("Country E", 64, 15), ("Country F", 76, 68), ("Country G", 84, 23)]),
           panels=[dict(CONTENT["panels"][0], head="Home has the most kitchens without one", unit="Kitchens without a dishwasher (Mn)", data=list(zip(F5[:4], [281, 236, 17, 44])), share=["19%", "16%", "1%", "3%"]),
                   dict(CONTENT["panels"][1], head="Few kitchens at home have the space", note="About one in five kitchens has a free space, so small models for the table sell first", unit="Kitchens with a free space (%)", data=list(zip(F5[:4], [22, 35, 58, 47])), avg=dict(v=41, text="Share in\nthe world")),
                   dict(CONTENT["panels"][2], head="The first model costs least at home", note="A small model made at home costs about half as much as the first model in rich countries", unit="Price of the cheapest model (USD)", data=list(zip(F5[:4], [160, 210, 340, 290])))],
           report="Kitchen Goods Report  |  Month Year")
STRESS = dict(CONTENT, title="World Air Travel Should Reach USD 1,140 Bn by the End of 2028", sub="The home market has the most people yet to fly, many cheap seats, full planes and the lowest cost of all markets",
              panels=[dict(CONTENT["panels"][0], data=list(zip(F5 + ["CE"], [610, 540, 74, 96, 21, 118])), share=["23%", "20%", "3%", "4%", "1%", "4%"]), dict(CONTENT["panels"][1], data=list(zip(F5 + ["CE"], [46, 31, 18, 27, 21, 29]))), dict(CONTENT["panels"][2], data=list(zip(F5 + ["CE"], [41, 58, 96, 173, 117, 84])))],
              scatter=dict(CONTENT["scatter"], pts=CONTENT["scatter"]["pts"] + [("Country O", 106, 46)]))
NOTES = ("Market page with plateau scatter. growth: 2 or 3 (year, size). scatter: pts are (name, x, y) with y from 1 to 100 on a log scale, x1 is the end of the x axis, level is where the band flattens, means are dashed lines. "
         "panels: 3 column panels, each with flags, and a share row, a pale note or a world mean. Rates are worked out.")


def place_names(s, pts, names, bounds, avoid, lit=None, pt=10.5):
    """Names beside points, on the clearest side."""
    done = list(avoid) + [(x - 5, y - 5, x + 5, y + 5) for x, y in pts]
    h = lh(pt) * .8
    for (x, y), t in zip(pts, names):
        if t == lit:
            continue
        w = tw(t, pt)
        best = None
        for bx, by, c in ((x + 8, y - h / 2, 0), (x - w / 2, y + 6, 1), (x - w / 2, y - 6 - h, 1.5), (x - 8 - w, y - h / 2, 2), (x + 5, y + 4, 2.5), (x + 5, y - 4 - h, 2.5), (x - 5 - w, y + 4, 3), (x - 5 - w, y - 4 - h, 3)):
            b = (bx, by, bx + w, by + h)
            for q in done:
                c += max(0, min(b[2] + 3, q[2]) - max(b[0] - 3, q[0])) * max(0, min(b[3] + 1.5, q[3]) - max(b[1] - 1.5, q[1])) * .5
            c += 50 * (max(0, bounds[0] - b[0]) + max(0, b[2] - bounds[2]) + max(0, bounds[1] - b[1]) + max(0, b[3] - bounds[3]))
            if best is None or c < best[0]:
                best = (c, b)
        b = best[1]
        done.append(b)
        txt(s, b[0] - 3, (b[1] + b[3]) / 2 - lh(pt) / 2, w + 6, lh(pt), t, pt, INK, align="c", anchor="m", name="Point name")


def draw(s, c):
    tabpage(s, c, c["icon"], c["no"])
    side_panel(s, 139, 138, 1199, 283)
    g = c["growth"]
    dhead(s, 140, 138, 279, g["head"], inset=18)
    unit_line(s, 159, 168, g["unit"], 262)
    n = len(g["data"])
    bars(s, 179 if n == 2 else 163, 399 if n == 2 else 415, 379, 203, g["data"], arrows=[(i, i + 1) for i in range(n - 1)])
    shape(s, [(441, 231), (464, 280), (441, 330), (441, 305), (452, 280), (441, 256)], fill=[(0, "1F62AE"), (100, "5E97D6")], ang=90, name="Hand over mark")
    seg(s, 489, 138, 489, 391, SILVER, 1.0, name="Panel rule")
    # the scatter
    q = c["scatter"]
    dhead(s, 489, 138, 849, q["head"], inset=12)
    X0, X1, AX, T = 562, 1338, 379, 172
    xx = lambda v: X0 + (X1 - X0) * v / q["x1"]  # noqa: E731
    yy = lambda v: 373 - 93.5 * math.log10(v)  # noqa: E731
    top = yy(q["level"]) - 27
    lo = top + 74
    up = [(X0 + 1, AX)] + [((1 - t) ** 3 * (X0 + 1) + 3 * (1 - t) ** 2 * t * (X0 + 44) + 3 * (1 - t) * t * t * (X0 + 190) + t ** 3 * (X0 + 455),
                            (1 - t) ** 3 * AX + 3 * (1 - t) ** 2 * t * (top + 62) + 3 * (1 - t) * t * t * top + t ** 3 * top) for t in [i / 24 for i in range(1, 25)]] + [(X1, top)]
    dn = [(X1, lo), (X0 + 520, lo)] + [((1 - t) ** 3 * (X0 + 520) + 3 * (1 - t) ** 2 * t * (X0 + 440) + 3 * (1 - t) * t * t * (X0 + 370) + t ** 3 * (X0 + 356),
                                        (1 - t) ** 3 * lo + 3 * (1 - t) ** 2 * t * lo + 3 * (1 - t) * t * t * (lo + 36) + t ** 3 * AX) for t in [i / 16 for i in range(1, 17)]]
    shape(s, up + dn, fill="E5E8EC", name="Plateau band")
    for v in (1, 10, 100):
        txt(s, 506, min(yy(v), AX - 4) - 10, 48, 20, v, 12, INK, True, align="r", anchor="m", name="Axis value")
    seg(s, X0, yy(10), X1, yy(10), INK, 1.0, dash="sysDash", name="Ten line")
    avoid = [(X0, yy(10) - 2, X1, yy(10) + 2)]
    for v, t in q["means"]:
        seg(s, X0, yy(v), X1, yy(v), "8E9298", .75, dash="sysDash", name="Mean line")
        wd = 104
        txt(s, X1 - wd, yy(v) + 3, wd, lh(10) * 1.9, t, 10, INK, align="r", name="Mean name", gap=.92)
        avoid.append((X1 - wd + 8, yy(v) + 3, X1, yy(v) + 31))
        avoid.append((X0, yy(v) - 2, X1, yy(v) + 2))
    seg(s, X0, T, X0, AX, "5E6570", 1.0, name="Upright axis")
    seg(s, X0, AX, X1, AX, "5E6570", 1.0, name="Level axis")
    step = 20 if q["x1"] > 60 else 10
    for v in range(0, int(q["x1"]) + 1, step):
        if xx(v) > X1 - 14:                                        # no figure past the end of the axis
            continue
        txt(s, xx(v) - 24, AX + 1, 48, 18, v, 11.5, INK, True, align="c", anchor="m", name="Axis value")
    txt(s, X0, 397, X1 - X0, 20, q["xname"], 11.5, SLATE, align="c", anchor="m", name="Axis name")
    turn(s, 510, 288, 180, 34, q["yname"], 10.5, SLATE, gap=.95)
    note_box(s, 564, 174, 266, 43, q["note"], 10.5, inset=12)
    avoid.append((564, 174, 830, 217))
    cx = 1012
    ln = q["callout"].count("\n") + 1
    txt(s, cx - 90, 174, 180, ln * lh(12), q["callout"], 12, MID, True, align="c", name="Callout")
    dart(s, [(cx, 176 + ln * lh(12)), (cx, yy(q["level"]) - 1)], MID, 1.5, name="Callout arrow", kind="arrow")
    avoid.append((cx - 75, 174, cx + 75, 178 + ln * lh(12)))
    avoid.append((cx - 6, 210, cx + 6, yy(q["level"])))
    P = [(xx(x), yy(y)) for _, x, y in q["pts"]]
    for t, (px, py) in zip([k for k, _, _ in q["pts"]], P):
        if t == q["lit"]:
            rbox(s, px - 24, py - 15, 48, 42, 8, fill=WHITE, line=MID, lw=1.25, name="Home frame")
            disc(s, px, py, 4.2, fill=MID, name="Home point")
            txt(s, px - 24, py + 5, 48, 20, t, 11, MID, True, align="c", anchor="m", name="Home name")
            avoid.append((px - 24, py - 15, px + 24, py + 27))
        else:
            disc(s, px, py, 4.2, fill=INK, name="Point")
    place_names(s, P, [t for t, _, _ in q["pts"]], (X0 + 3, 172, X1, AX - 2), avoid, q["lit"])
    # three reasons
    side_panel(s, 139, 451, 1199, 276)
    for i, (p, (hx, hw, bx, bw)) in enumerate(zip(c["panels"], [(140, 381, 159, 362), (553, 384, 574, 363), (968, 370, 990, 348)])):
        dhead(s, hx, 451, hw, p["head"], inset=bx - hx)
        cell(s, p, bx, 478, bw, 706 + 6)
        if i:
            seg(s, hx - 13 - (6 if i == 2 else 0), 451, hx - 13 - (6 if i == 2 else 0), 709, SILVER, 1.0, name="Panel rule")


make("market_page_plateau_scatter", draw, [CONTENT, ALT, STRESS], os.path.dirname(os.path.abspath(__file__)), NOTES)
