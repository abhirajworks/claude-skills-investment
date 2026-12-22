"""Sale metrics with quadrant: a list of past sales, four average results on a dark panel, and a light beam into a two axis map of why each buyer bought.
One idea: the beam carries the eye from the numbers to the reason behind the deals.
Takes 6 to 9 sales, four numbers and 6 to 12 names on the map."""
import os
import sys

sys.path[:0] = [os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "..", "tool", "kits")]
from av_models import *

CONTENT = {
    "title": "New bus lines: people leave the car at home when the bus saves them\nten minutes or more", "sub": "Eight lines opened in the last two years, and four older lines are on the map as well", "no": 24, "report": "Report name", "letter": "B", "tabs": None, "active": 1,
    "source": "Results are averages of the eight new lines after one year. Source: Ticket data, survey on the bus. Sample figures.",
    "cols": ("Line", "From", "To"), "metric_head": "Results After One Year",
    "rows": [("Line A", "Harbour", "Airport"), ("Line B", "Rail Station", "Hospital"), ("Line C", "North Gate", "City Hall"), ("Line D", "Lake Side", "University"), ("Line E", "Stadium", "Trade Fair\nHalls"), ("Line F", "Old Market", "Trade Fair\nHalls"), ("Line G", "West Hill and\nMill Lane", "Rail Station"), ("Line H", "South Park\nand Zoo", "Harbour")],
    "metrics": [(("bus", "clock"), "11.6", "Minutes", "Saved on\neach trip"), (("user-round", "trending-up"), "2.4", "x", "Riders compared\nwith the old line"), (("car", "arrow-right"), "37", "%", "Riders who came\nby car before"), (("ticket", "circle-check"), "64", "%", "Seats that are full\nat eight in the\nmorning")],
    "map_head": "What Kind of Line It Is", "axes": ("Own Lane\nAll the Way", "__Shares the Road__\n**With Cars**", "Old\nTown", "New\nTown"),
    "points": [("Line J", -.62, .62), ("Line A", .30, .70), ("Line E", .86, .70), ("Line K", -.62, -.22), ("Line C", .30, -.16), ("Line D", .86, -.16), ("Line L", -.62, -.55), ("Line B", .30, -.42), ("Line H", .86, -.42),
               ("Line F", .30, -.68), ("Line G", .86, -.68), ("Line M", -.62, -.88)]}
ALT = dict(CONTENT, title="Six bus lines and eight names keep the map open", sub="Six lines opened in the last two years, and two older lines are on the map as well", rows=CONTENT["rows"][:6], points=[("Line J", -.62, .62), ("Line A", .30, .62), ("Line E", .84, .62), ("Line K", -.62, -.35), ("Line C", .30, -.35), ("Line D", .84, -.35), ("Line B", .30, -.75), ("Line F", .84, -.75)],
           source="Results are averages of the six new lines after one year. Source: Ticket data, survey on the bus. Sample figures.")
STRESS = dict(CONTENT, title="Nine lines with long names still keep the panel, the beam and the map apart", sub="Nine lines opened in the last two years, and three older lines are on the map as well", rows=[(a, b if "\n" in b else b + "\nand Bridge", q if "\n" in q else q + "\nWest Side") for a, b, q in CONTENT["rows"]] + [("Line N", "East Beach\nand Pier", "Old Town\nHospital")],
              points=[p if p[0] != "Line M" else ("Line N", -.62, -.88) for p in CONTENT["points"]], source="Results are averages of the nine new lines after one year. Source: Ticket data, survey on the bus. Sample figures.",
              metrics=[CONTENT["metrics"][0], CONTENT["metrics"][1], (CONTENT["metrics"][2][0], "37", "%", "Riders who came\nby car before\nthe line opened"), (CONTENT["metrics"][3][0], "84", "%", "Seats and places\nto stand in use\nat eight")])
NOTES = "6 to 9 sales: target, seller, buyer, up to two lines. Four results: icon or icon pair, number, unit, words in up to three lines. Map: 6 to 12 names with x and y from -1 to 1. Keep names 0.5 apart across or 0.25 apart up and down."


def two_heads(s, x0, y0, x1, y1):
    sh = ln(s, x0, y0, x1, y1, "9AA0A8", 1.25, name="Map axis")
    head_end(sh, "triangle", "med", "head")
    return head_end(sh, "triangle", "med", "tail")


def draw(s, c):
    bankpage(s, c, c["no"], c["letter"], c["tabs"], c["active"], ("blue", "teal")[c["active"]])
    lit = HUES[("blue", "teal")[c["active"]]]
    cols = ((39, 131), (138, 243), (250, 354))
    for (a, b), t in zip(cols, c["cols"]):
        headbar(s, a, 148, b, 181, t, 14.5, NAVY, WHITE, 8)
    n = len(c["rows"])
    p = (733 - 187 + 6) / n
    for r, row in enumerate(c["rows"]):
        y0, y1 = 187 + r * p, 187 + (r + 1) * p - 6
        for k, ((a, b), t) in enumerate(zip(cols, row)):
            box(s, a, y0, b, y1, fill="C9CED5" if k == 0 else "FFFFFF", line="C9CED5" if k == 0 else "BFD2EA", lw=1.0, name="Sale cell")
            rich(s, a + 2, y0, b - 2, y1, t, 12, "14171B", k == 0, "c", "m", gap=.98, name="Sale words")
    headbar(s, 362, 148, 723, 181, c["metric_head"], 14.5, NAVY, WHITE, 8)
    box(s, 361, 187, 723, 733, fill=[(0, "123A66"), (100, "0B2A4A")], ang=90, name="Result panel")
    for k, (icn, num, unit, t) in enumerate(c["metrics"]):
        a, b = (372, 547)[k % 2], (197, 466)[k // 2]
        shadow(rbox(s, a, b, a + 166, b + 257, 11, fill="FFFFFF", name="Result card"), 5, 2, 90, 35)
        m = a + 83
        pair_icon(s, icn, m, b + 70, 84, "1E2A3A", lit[1], 1.9)
        nw, uw = width(num, 23, True) * 105, width(unit, 14, True) * 105
        g = 5 if len(unit) > 1 else 1
        x = m - (nw + uw + g) / 2
        rich(s, x, b + 124, x + nw + 14, b + 166, num, 23, DARK, True, anchor="m", name="Result number")
        rich(s, x + nw + g, b + 132, x + nw + g + uw + 12, b + 166, unit, 14, DARK, True, anchor="m", name="Result unit")
        rich(s, a + 6, b + 170, a + 160, b + 250, t, 13.5, "4A5565", align="c", gap=.98, name="Result words")
    # the beam and the map
    pol(s, [(737, 150), (812, 173), (812, 713), (737, 737)], fill=[(0, "FFFFFF", 0), (30, "E9ECEF", 60), (100, "A9AFB7", 100)], ang=0, name="Light beam")
    box(s, 812, 173, 1361, 713, fill="FFFFFF", line="CDD2D8", lw=1.25, name="Map panel")
    rich(s, 816, 145, 1200, 170, c["map_head"], 14.5, "26303C", anchor="m", name="Map head")
    ox, oy, L_, R_, T_, B_ = 1004, 361, 885, 1253, 230, 655
    two_heads(s, ox, T_, ox, B_), two_heads(s, L_, oy, R_, oy)
    up, dn, le, ri = c["axes"]
    rich(s, 904, 184, 1104, 226, up, 12.5, DARK, True, "c", "m", italic=True, name="Axis name")
    rich(s, 904, 661, 1104, 705, dn, 12.5, DARK, align="c", anchor="m", italic=True, name="Axis name")
    rich(s, 818, 340, 884, 383, le, 12.5, DARK, True, anchor="m", italic=True, name="Axis name")
    rich(s, 1262, 340, 1356, 383, ri, 12.5, DARK, True, "c", "m", italic=True, name="Axis name")
    for k, (t, x, y) in enumerate(c["points"]):
        cx = ox + (x * 125 if x < 0 else x * 250)
        cy = oy - (y * 128 if y > 0 else y * 300)
        mark(s, cx, cy, t, k, 23, 13, room=(116, 44))


make("sale_metrics_quadrant", draw, [CONTENT, ALT, STRESS], os.path.dirname(os.path.abspath(__file__)), NOTES)
