"""Deal list with a metric panel: a long thin list of deals on the left opens like a fan into two large numbers on a dark panel, and the right side gives the
reasons. The one idea: the grey fan says that the two numbers are the sum of the list."""
import os
import sys
sys.path[:0] = [os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "..", "tool", "kits")]
from av_slides import *

CONTENT = {
    "title": "A Ten Year Old Fishing Boat Still Sells for Two Thirds of Its New Price", "sub": "Twelve Sales in One Harbour Show How Long a Crew Keeps a Boat and Why It Sells So Fast", "no": 23, "badge": "A", "source": "Source: Add source. Illustrative numbers. * Kept a share in the boat",
    "heads": ["Boat", "Sold By", "Bought By"],
    "rows": [("Blue Star", "* Crew One and\nTwo Sons", "North Crew"), ("Grey Gull", "Old Skipper", "Crew Five"), ("Sea Wind", "Harbour School", "Crew Five"), ("Blue Star", "East Crew", "Crew One"), ("Long Line", "* Crew Five", "River Crew"), ("Night Owl", "Lake Crew", "Bridge Crew"),
             ("Salt Rose", "Crew Four", "Two Sisters"), ("Low Tide", "Crew Six", "North Crew"), ("Copper", "* Crew Four", "West Crew"), ("Paper Moon", "Crew Seven", "East Crew"), ("Old Bell", "East Crew", "Crew Four"), ("Low Tide", "North Crew", "Crew Eight")],
    "metrics": [("9.2", " Years", "Average Time\nPer Crew", ["key-base", "key-lit"]), ("68", "%", "Price Kept\nin Ten Years", ["candle-base", "candle-lit"])],
    "why": "Why a Crew Buys a Used Boat", "reasons": [("Lower\nPrice", ["money-base", "money-lit"], ["A used boat costs a third less than a new one, and the bank lends on it at the same rate", "An engine is changed every eight years, so an old boat often has a young engine"]),
                                                  ("Known to\nEveryone", ["count-base", "count-lit"], ["The whole harbour has seen the boat in bad weather, so there are few surprises after the sale", "The old crew sails along for two weeks and shows where each tool is kept"]),
                                                  ("Ready at\nOnce", ["burst-base", "burst-lit"], ["It takes two years to build a new boat, while a used one can go out on the next morning", "The licence stays with the boat, so a new crew does not have to wait for a place on the list of the port, which is closed until 2028"])]}
ALT = dict(CONTENT, title="A Cafe in This City Stays With One Owner for About Seven Years", sub="Ten Sales Show Who Buys, How Long Owners Stay and What a Cafe Earns", no=24, badge="B", heads=["Cafe", "Old Owner", "New Owner"], source="Source: Add source. Illustrative numbers. * Stays on as manager",
           rows=[("Corner One", "Family A", "Family D"), ("Park Side", "* Family B", "Two Cooks"), ("Mill Lane", "Family C", "Bakery North"), ("Old Bridge", "Bakery East", "Family E"), ("Harbour", "* Family F", "Family G"), ("Station", "Family H", "Rail Kiosks"), ("Garden", "Two Cooks", "Family B"), ("Market Hall", "City Owner", "Family K"), ("Lake View", "Family L", "Hotel Group"), ("South Gate", "* Family M", "Bakery North")],
           metrics=[("7.2", " Years", "Average Time\nPer Owner", ["key-base", "key-lit"]), ("14", "%", "Average Margin\nat the Sale", ["candle-base", "candle-lit"])], why="What Helps a New Owner in the First Year",
           reasons=[("Known\nGuests", ["count-base", "count-lit"], ["Guests stay when the staff and the menu stay the same", "The old owner often helps for the first three months"]), ("Small\nLoans", ["loan-base", "loan-lit"], ["Banks lend up to half of the price when the cafe has five years of accounts", "The old owner can lend the rest and is paid back over time"])])
STRESS = dict(CONTENT, title="Fourteen Boats and Four Reasons Test the Height of Both Sides", sub=CONTENT["sub"].replace("Twelve", "Fourteen"), rows=CONTENT["rows"] + [("Red Buoy", "Lake Crew", "Bridge Crew"), ("Tin Drum", "* River Crew", "Crew Nine")], reasons=[(a, b, p[:1]) for a, b, p in CONTENT["reasons"]] + [("Easy\nLoans", ["loan-base", "loan-lit"], ["The harbour bank knows each boat, and it needs only one week to say yes or no"])])

NOTES = "rows: 8 to 14 (company, seller, buyer; a star marks an owner who was there before). metrics: 2, each (number, unit, two lines, icon pair). reasons: 2 to 4, each (head in 2 lines, icon pair, 1 or 2 points).".replace(";", ",")


def pair(g, cx, cy, z, ic, lw):
    """Two tone icon. Drawn pairs share one square, library icons put the second one in the corner."""
    if ic[0].endswith("-base"):
        g.icon(ic[0], cx - z / 2, cy - z / 2, z, "22282F", lw, name="Icon"); g.icon(ic[1], cx - z / 2, cy - z / 2, z, TEAL, lw, name="Icon accent")
    else:
        duo_icon(g, cx - z / 2 + 3, cy - z / 2 + 1, z, ic[0], ic[1], accent=TEAL, lw=lw + .3, spot=(.58, .56, .42))


def draw(s, c):
    g = Stage(s)
    page_bold(g, c, c["no"])
    X = [38, 137.5, 292, 442]
    y0, yh, y1 = 148, 176.5, 731
    g.rect(X[1], y0, X[2] - X[1], y1 - y0, fill="EFF1F4", name="Column band")
    for k, t in enumerate(c["heads"]):
        g.text(X[k] + 6, y0, X[k + 1] - X[k] - 8, yh - y0, t, 12, "22282F", True, anchor="m", name="Column head")
    more = [6 if any("\n" in t for t in r) else 0 for r in c["rows"]]                    # a two line row is a little taller
    st0, y = (y1 - yh - sum(more)) / len(c["rows"]), yh
    for i, r in enumerate(c["rows"]):
        y, st = (y + st if i else yh), st0 + more[i]
        if i:
            g.line(38, y, 442, y, "D6DADF", .9, name="Row rule")
        for k, t in enumerate(r):
            two = "\n" in t
            star = t.startswith("* ")
            g.text(X[k] + 6, y, 10, st if not two else st / 2 + 2, "*", 11.5, "2B3138", anchor="m" if not two else "b", name="Star") if star else None
            g.text(X[k] + (18 if star else 6), y, X[k + 1] - X[k] - (20 if star else 8), st, t[2:] if star else t, 11.5, "2B3138", anchor="m", gap=.93, name="Deal words")
    for yy in (y0, yh, y1):
        g.line(38, yy, 442, yy, MID, 1.5, name="Table rule")
    # the fan and the dark panel
    g.poly([(444, 270), (517, y0), (517, y1 + .5), (444, 610)], fill=[(0, "E3E6EA", 0), (100, "A3AAB3")], ang=0, name="Fan")
    g.rect(517, y0, 170, y1 - y0 + 1, fill=[(0, "123B66"), (100, NAVY)], ang=90, name="Number panel")
    for (a, u, t, ic), y in zip(c["metrics"], (159, 447)):
        g.pill(527, y, 150, 275.5, r=7, fill=WHITE, name="Number card")
        pair(g, 602, y + 72, 80, ic, 2.0)
        wa, wu = width(a, 21, True) * K, width(u, 14 if len(u) > 1 else 16, True) * K
        x = 602 - (wa + wu) / 2
        g.text(x - 3, y + 132, wa + 8, 40, a, 21, "2B3138", True, "l", "b", name="Number", check=False); g.text(x + wa + (1 if len(u) > 1 else -4), y + 131, wu + 10, 36.5, u, 14 if len(u) > 1 else 16, "2B3138", True, anchor="b", name="Number unit", check=False)
        g.text(529, y + 176, 146, 54, t, 14, "5E646C", align="c", gap=1.05, font=LIGHT, name="Number words")
    g.line(704.5, y0, 704.5, y1, "AEB5BD", 1.0, dash="sysDash", name="Middle rule")
    # the reasons
    g.rect(723, y0, 638, 33, fill=NAVY, name="Side head"); g.text(730, y0, 624, 33, c["why"], 14, WHITE, True, "c", "m", name="Side head words")
    R = c["reasons"]
    n = len(R)
    ya, gap, edge = 192, 12, "A9D5CF"
    need = [max(118, g.height("\n".join("- " + p for p in r[2]), 12, 352, 1.08, 9, 20) + 30) for r in R]
    f = (y1 - ya - gap * (n - 1)) / sum(need)
    g.poly([(723, ya), (1361, ya), (1361, y1), (723, y1)], close=False, line=edge, lw=1.1, name="Reason frame")
    y = ya
    for i, (hd, ic, pts) in enumerate(R):
        h = need[i] * f
        g.rect(826, y, 160, h, fill=[(0, "A9DAD3"), (55, "DAF0EC"), (100, "FFFFFF")], ang=0, name="Head fade"); g.rect(723, y, 103, h, fill=WHITE, line=edge, lw=1.1, name="Icon cell")
        if i:
            g.rect(827, y - gap, 170, gap - .6, fill=WHITE, name="Row gap"); g.line(993, y - gap / 2, 1353, y - gap / 2, "B9C2CD", .9, dash="sysDash", name="Row rule")
        z = min(68, h - 34)
        pair(g, 775, y + h / 2, z, ic, 1.5)
        g.text(841, y, 144, h, hd, 14, "22282F", True, anchor="m", gap=1.18, name="Reason head")
        g.text(992, y + 3, 362, h - 6, "\n".join("- " + p for p in pts), 12, "2B3138", anchor="m", gap=1.08, after=9, ind=20, mark_color=TEAL, name="Reason points")
        y += h + gap


make("flip_list_metric_panel", draw, [CONTENT, ALT, STRESS], os.path.dirname(os.path.abspath(__file__)), NOTES)
