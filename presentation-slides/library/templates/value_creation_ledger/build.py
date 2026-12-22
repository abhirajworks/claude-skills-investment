"""Value creation ledger: each row follows one company from the buyer and the entry price, through what was bought and built, to where the owner stands now.
The one idea: a dashed arrow with a pill in its middle runs over the purchases and carries the result, so the return is read together with its cause."""
import os
import sys
sys.path[:0] = [os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "..", "tool", "kits")]
from av_slides import *

CONTENT = {
    "title": "Three Vineyards Grew in Value Because the Owners Changed the Work", "sub": "Each Owner Bought or Built Something First and Then Changed How the Team Works", "no": 17, "badge": "C", "tabs": [("Vineyards", 0), ("Main Lessons", 1)],
    "source": "Source: Add source. Illustrative numbers. 1: The price in 2025 is the average of two outside experts, and no sale is planned", "heads": ["Vineyard", "Buyer and Price Paid", "What Was Added", "What the Owner Changed", "Where It Stands"],
    "rows": [{"firm": ("Sun Slope", 10), "buyer": ("Family One", 4), "sales": "310,000 bottles", "entry": "Rs 140 Mn\n(2012)", "result": "11% a year", "bought": [("Old Press", 5, "A stone press and\na cellar from 1904"), ("Mill Road", 2, "Nine hectares on the\nsunny side of the\nnext village")],
              "changes": ["Picks at night, when the fruit is cool and the skins stay whole", "Sells to forty restaurants by name, and no longer by the barrel", "Leaves grass between the rows to hold the soil", "Opened a small inn with nine rooms"], "status": "Sold in May 24", "now": "720,000 bottles\nMargin: 17%", "value": "Rs 490 Mn\n(May 24)"},
             {"firm": ("Stone Hill", 7), "buyer": ("North Cellars", 9), "sales": "640,000 bottles", "entry": "Rs 320 Mn\n(2015)", "result": "9% a year^(1)^", "bought": [("Cork House", 6, "Its own bottles, corks\nand labels"), ("Quay", 8, "A cellar at the port\nfor sales by ship")],
              "changes": ["Kept the old vines, although they give half as much fruit, because their wine sells for three times the price", "Trains pickers from the village and pays them all year", "The founder still runs the cellar"], "status": "Still the Owner", "now": "980,000 bottles\nMargin: 21%", "value": "Rs 757 Mn\n(2025)"},
             {"firm": ("Low Field", 1), "buyer": ("North Cellars", 9), "sales": "95,000 bottles", "entry": "Rs 60 Mn\n(Sep 21)", "result": "14% a year", "bought": [("Glass Barn", 11, "A glass house for young\nvines, a tasting room for sixty\nguests and a road that trucks\ncan also use in the winter")],
              "changes": ["Grapes: Two kinds that need less water took the place of a thirsty one", "Guests can rent a row of vines for a year and pick it on their own"], "status": "Still the Owner", "now": "130,000 bottles\nMargin: 8%", "value": "Rs 93 Mn\n(Jan 25)"}]}
ALT = dict(CONTENT, title="Two School Groups Grew Under Owners Who Stayed for Ten Years", sub="Both Groups Bought Other Schools First and Then Changed How They Run", no=18, badge="D", tabs=[("Schools", 0), ("Main Lessons", 1)], source="Source: Add source. Illustrative numbers", heads=["School Group", "Buyer and Price Paid", "Schools It Added", "What the Owner Changed", "Where It Stands"],
           rows=[{"firm": ("Bright School", 0), "buyer": ("Fund K", 3), "sales": "4,100 pupils", "entry": "$90 Mn\n(2014)", "result": "18% a year", "bought": [("Hill School", 5, "Two sites with a strong\nname in science"), ("Play House", 8, "Eleven places for\nyoung children")], "changes": ["Same books and tests at all sites, which cut the cost of each pupil", "Teachers from the first schools trained the new ones", "Opened six new sites in cities with long waiting lists", "Fees rose with prices and no faster"], "status": "Sold in Aug 24", "now": "15,600 pupils\nMargin: 23%", "value": "$520 Mn\n(Aug 24)"},
                 {"firm": ("Green Hall", 8), "buyer": ("Family Trust", 11), "sales": "2,700 pupils", "entry": "$60 Mn\n(2015)", "result": "14% a year", "bought": [("Lake Campus", 1, "A boarding school that brings\npupils from abroad and gave\nthe group its first site outside\nthe capital")], "changes": ["New head of teaching in the first year", "Sports halls that clubs rent in the evening", "A shared office for pay, buying and repairs"], "status": "Still the Owner", "now": "6,900 pupils\nMargin: 20%", "value": "$210 Mn\n(Dec 24)"}])
STRESS = dict(CONTENT, title="Four Vineyards Test the Height of the Rows", rows=[dict(r, changes=r["changes"][:3]) for r in CONTENT["rows"]] + [{"firm": ("High Wall", 4), "buyer": ("Family Two", 0), "sales": "70,000 bottles", "entry": "Rs 45 Mn\n(Jan 19)", "result": "12% a year", "bought": [("Sky Cellar", 3, "Rooms cut deep\ninto the rock"), ("Lift Works", 5, "A small train up\nto the top rows")], "changes": ["Mended the stone walls by hand", "Sells half of the wine to its guests"], "status": "Still the Owner", "now": "85,000 bottles\nMargin: 13%", "value": "Rs 89 Mn\n(Jan 25)"}])

NOTES = ("rows: 2 to 4. Each has firm, buyer, sales, entry (value and year), result (the pill), bought (1 or 2 purchases; with 1 the words stand beside the logo), changes (2 to 4 points), status, now and value. "
         "Names go through logo(), so real logos appear when the deck has them.").replace(";", ",")


def draw(s, c):
    g = Stage(s)
    g.vivid = True
    page_bold(g, c, c["no"])
    X = [38, 254, 544, 919, 1217, 1361]
    y0, yh, y1 = 148, 176.5, 731
    for k in (1, 3):
        g.rect(X[k], y0, X[k + 1] - X[k], y1 - y0, fill="EFF1F4", name="Column band")
    for k, t in enumerate(c["heads"]):
        g.text(X[k] + 2, y0, X[k + 1] - X[k] - 4, yh - y0, t, 12, "22282F", True, "c", "m", name="Column head")
    n = len(c["rows"])
    st = (y1 - yh) / n
    tight = st < 150
    for i, r in enumerate(c["rows"]):
        y, m = yh + i * st, yh + (i + .5) * st
        if i:
            g.line(38, y, 1361, y, "CDD2D8", .9, name="Row rule")
        g.rect(39, m - 21, 41, 42, fill=HUE["teal"][3], name="Row number block"); g.text(39, m - 21, 41, 42, f"{i + 1:02d}", 14.5, HUE["teal"][0], True, "c", "m", name="Row number")
        g.logo(89, m - 24, 158, 48, r["firm"][0], r["firm"][1], align="l", pt=16, ms=32, caps=False)
        g.rect(413, y + 10, 118, st - 20, fill=WHITE, name="Entry value ground"); g.text(415, y + 10, 114, st - 20, r["entry"], 11.5, "2B3138", align="c", anchor="m", gap=1.05, name="Entry value")
        g.logo(262, m - 38, 146, 36, r["buyer"][0], r["buyer"][1], pt=13, ms=23, caps=False); g.text(258, m + 6, 152, 22, r["sales"], 11.5, "2B3138", align="c", anchor="m", name="Sales at entry")
        # the arrow with the result
        ay = y + (26 if not tight else 19)
        g.line(551, ay, 648, ay, "7F9BB8", 1.2, dash="dash", name="Result arrow"); g.line(805, ay, 892, ay, "7F9BB8", 1.2, dash="dash", name="Result arrow"); g.tri(896, ay, 6.4, 0, "7F9BB8", "Result arrow head")
        g.pill(649, ay - 14.5, 155, 29, r=14.5, fill=WHITE, line=TEAL, lw=1.3, dash="dash", name="Result pill"); g.text(649, ay - 14.5, 155, 29, r["result"], 12, "1E2227", True, "c", "m", italic=True, name="Result")
        B = r["bought"]
        top, bot = ay + 16 + max(0, st - 190) * .28, y + st - 5 - max(0, st - 190) * .28      # tall rows keep the words in the middle
        if len(B) == 1:
            nm, k, t = B[0]
            mm = (top + bot) / 2
            g.logo(545, mm - 32, 98, 64, nm, k, pt=13, ms=36, stack=True, caps=False); g.text(661, top, 252, bot - top, t, 12, "2B3138", anchor="m", gap=1.16 if not tight else 1.0, name="Purchase words")
        for j, (nm, k, t) in enumerate(B if len(B) > 1 else []):
            x = 549 + 183 * j
            if tight:
                g.logo(x, top + 1, 183, 26, nm, k, pt=13, ms=22, caps=False); g.text(x, top + 29, 183, bot - top - 29, t, 11.5, "2B3138", align="c", gap=.97, name="Purchase words")
            else:
                g.logo(x, top + 9, 183, 58, nm, k, pt=14, ms=34, stack=True, caps=False); g.text(x, top + 71, 183, bot - top - 70, t, 12, "2B3138", align="c", gap=1.02, name="Purchase words")
        pt = 11.5 if not tight else 11
        t = "\n".join("- " + p for p in r["changes"])
        for gp, af in ((1.08, 6.5), (1.0, 4), (.95, 2)):
            if g.height(t, pt, 283, gp, af, 19) <= st - 12:
                break
        g.text(926, y + 4, 285, st - 8, t, pt, "2B3138", anchor="m", gap=gp, after=af, ind=19, mark_color=MID, name="Changes")
        hh = 132 if not tight else 104
        t0 = m - hh / 2
        lh = 22 if not tight else 19.5
        g.text(1218, t0, 142, lh, r["status"], 12, "1E2227", True, "c", "m", name="Status")
        g.text(1218, t0 + lh, 142, 2 * lh + 2, r["now"], 11.5, "2B3138", align="c", anchor="m", gap=1.08 if not tight else .97, name="Numbers now")
        g.text(1218, t0 + hh - 2 * lh, 142, 2 * lh, r["value"], 11.5, "2B3138", align="c", anchor="m", gap=1.0 if not tight else .95, name="Value now")
    for yy in (y0, yh, y1):
        g.line(38, yy, 1361, yy, MID, 1.5, name="Table rule")


make("value_creation_ledger", draw, [CONTENT, ALT, STRESS], os.path.dirname(os.path.abspath(__file__)), NOTES)
