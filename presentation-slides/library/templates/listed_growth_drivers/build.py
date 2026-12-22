"""Listed peers with growth drivers: a short valuation table on top, a band in the middle that says what each listed peer does and what drives it,
and a table of the names that may list next. One idea: the middle band turns two table rows into something the reader can remember.
Takes 2 listed peers with 3 or 4 drivers and 3 to 6 names to come."""
import os
import sys

sys.path[:0] = [os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "..", "tool", "kits")]
from av_models import *

CONTENT = {
    "title": "Vet Clinic Groups (1/3)  |  Shares on the Market", "sub": "Two groups are listed today, and five more want to sell shares within three years", "no": 25, "report": "Pet care  |  Report name",
    "h1": "Listed groups  |  Price compared with sales and profit",
    "cols1": ["Group", "Share\nValue", "Value With\nDebt", "FY26 Sales", "Yearly Growth", "FY26 EBITDA", "Yearly Growth", "Value to\nSales", "Value to\nEBITDA"],
    "rows1": [("Group A", "3,120", "3,530", "912", "19%", "196", "23%", "3.9x", "18.0x"), ("Group B", "1,460", "1,385", "468", "27%", "83", "31%", "3.0x", "16.7x")],
    "note1": "Note: Money is in $m, growth is the average of three years, and share prices are from 31 March 2026",
    "drive": [("Group A", "Town Clinics", [("164 Clinics", "(In 71 towns)"), ("38 Pet Shops", "(Next door to a clinic)"), ("91K Plans", "(Paid by the month)"), ("Own School", "(90 new vets a year)")]),
              ("Group B", "Night Hospitals,\nHome Visits^^(1)^^", [("12 Hospitals", "(Open all night)"), ("46 Vans", "(With an X-ray machine)"), ("$95m Bond", "(For six new hospitals)"), ("Lab Partner", "(Results in two hours)")])],
    "tags": ("Clinic Type", "What Lifts Sales"),
    "h2": "Groups that plan to sell shares",
    "cols2": ["Group", "Clinic Type", "Sales", "Yearly\nGrowth", "EBITDA", "Yearly\nGrowth", "Clinics\nToday", "Clinics\nPlanned", "Main Pets", "Year of Sale", "Size", "Next Step"],
    "rows2": [("Group C", "Town clinics", "286", "14%", "47", "18%", "58", "90", "Cats and dogs", "FY27", "240^^(2)^^", "Has picked two banks", 0), ("Group D", "Town clinics", "191", "24%", "21", "Note 3", "41", "75", "Cats and dogs", "FY27", "165", "Needs one more year of accounts", 0),
              ("Group E", "Night hospitals", "352", "17%", "71", "21%", "9", "14", "All pets", "FY28", "Not set", "Board votes on the plan in June", 1), ("Group F", "Night hospitals", "148", "11%", "19", "9%", "5", "6", "Horses", "FY29", "Not set", "May sell to a larger group", 0),
              ("Group G", "Town clinics", "417", "16%", "64", "20%", "97", "110", "Farm animals", "FY29", "Not set", "Owners want to keep over half", 1)],
    "kinds": ("Town clinics", "Night hospitals"),
    "keys": ("FY25 numbers", "FY26 numbers from the budget", "Note: Sales, EBITDA and Size are in $m"),
    "source": "(1) Home visits bring 14% of the sales of Group B, (2) Half of these shares come from the founders, (3) EBITDA was below zero in FY23. Source: Yearly reports, trade press. Sample figures."}
ALT = dict(CONTENT, title="Three drivers and three names give a lighter page", sub="Two groups are listed today, and three more want to sell shares within three years", drive=[(a, b, d[:3]) for a, b, d in CONTENT["drive"]], rows2=CONTENT["rows2"][:3])
STRESS = dict(CONTENT, title="Six names to come still fit above the notes", sub="Two groups are listed today, and six more want to sell shares within three years", rows2=CONTENT["rows2"] + [("Group H", "Night hospitals", "119", "26%", "15", "29%", "4", "11", "Birds, reptiles", "FY28", "95", "Has asked three banks for an offer", 0)])
NOTES = "Top table: 2 peers, 8 numbers. Band: plate, business in up to two lines, 3 or 4 drivers (head up to 14 letters, note up to 30). Lower table: 3 to 6 names, the last value of a row is 1 for the tinted rows."


def grid(s, X, y, hh, heads, rows_, rh, pt, left=(0,), hpt=12.5, tinted=False, dots_=None):
    n = len(X) - 1
    for k, t in enumerate(heads):
        box(s, X[k], y, X[k + 1] - (1.5 if k < n - 1 else 0), y + hh, fill=DOWN, name="Column head")
        rich(s, X[k] + (7 if k in left else 3), y, X[k + 1] - 4, y + hh, t, hpt, WHITE, True, "l" if k in left else "c", "m", gap=.93, name="Column head text")
    for r, row in enumerate(rows_):
        a = y + hh + r * rh
        if tinted and row[-1]:
            box(s, X[0], a, X[-1], a + rh, fill="E9ECF1", name="Tinted row")
        if dots_:                                                 # a dot in the hue of the business
            circ(s, X[1] + 11, a + rh / 2, 4, fill=dots_.get(row[1], "8D9197"), name="Business dot")
        for k, t in enumerate(row[:n]):
            rich(s, X[k] + (21 if dots_ and k == 1 else 7 if k in left else 2), a, X[k + 1] - 3, a + rh, t, pt, "5F6670" if t in ("Not set", "Note 3") else INK, align="l" if k in left else "c", anchor="m", name="Table words")
        ln(s, X[0], a + rh, X[-1], a + rh, "9AA0A8", .75, dash="dash", name="Row rule")


def draw(s, c):
    glowpage(s, c, c["no"])
    x0, x1 = 39, 1362
    rich(s, x0, 128, 800, 152, c["h1"], 14.5, LEAD, True, anchor="m", name="Section head")
    grid(s, [39, 139, 282, 436, 578, 720, 862, 1003, 1183, 1362], 154, 50, c["cols1"], c["rows1"], 27.5, 12.5)
    rich(s, x0, 266, 1000, 286, c["note1"], 10, "3A424C", anchor="m", name="Table note")
    # what each one does and what drives it
    for (y0, y1), (name, biz, tiles), q in zip(((297, 345), (357, 405)), c["drive"], c.get("hues", ["blue", "teal"])):
        m, H = (y0 + y1) / 2, HUES[q]
        mark(s, 79, m - 1, name, 0 if y0 < 300 else 3, 25, 11, tone=H[0], stack=True, room=(76, 40), ground="F4F7FD")
        box(s, 122, y0, 282, y1, fill=[(0, H[0]), (55, H[1]), (100, mix(H[1], H[2], .55))], ang=25, name="Business box")
        rich(s, 127, y0, 277, y1, biz, 13, WHITE, align="c", anchor="m", gap=.95, name="Business")
        n = len(tiles)
        w = 210 if n > 3 else 290
        for k, (h, t) in enumerate(tiles):
            a = 310 + k * (1052 - w) / (n - 1)
            box(s, a, y0, a + w, y1, fill=mix(H[3], H[2], .30), name="Driver tile")
            rich(s, a + 4, y0 + 4, a + w - 4, y0 + 26, h, 13, H[0], True, "c", "m", name="Driver head")
            rich(s, a + 4, y0 + 25, a + w - 4, y1 - 4, t, 11, "222A34", align="c", anchor="m", italic=True, name="Driver note")
    ln(s, x0 + 2, 351, x1, 351, MID, 1.0, name="Peer rule")
    for (a, b), t in zip(((41, 284), (308, 1362)), c["tags"]):
        brace(s, a, b, 406, 18, LEAD)
        rich(s, a, 425, b, 450, t, 14, "1F5CA8", True, "c", "m", name="Brace name")
    ln(s, x0, 457, x1, 457, "3A424C", 1.0, name="Page rule")
    rich(s, x0, 467, 800, 493, c["h2"], 14.5, LEAD, True, anchor="m", name="Section head")
    n = len(c["rows2"])
    rh = min(27, 131 / n) if n > 4 else 28
    grid(s, [39, 133, 264, 342, 419, 495, 572, 672, 780, 897, 980, 1062, 1362], 501, 46, c["cols2"], c["rows2"], rh, 12 if n < 6 else 11, left=(0, 1, 11), hpt=12, tinted=True, dots_={t: HUES[q][1] for t, q in zip(c["kinds"], c.get("hues", ["blue", "teal"]))})
    y = 501 + 46 + rh * n + 12
    box(s, 54, y - 4.5, 85, y + 4.5, fill="FFFFFF", line="C9CED6", lw=.5, name="Row key")
    rich(s, 93, y - 9, 190, y + 9, c["keys"][0], 10, INK, anchor="m", name="Row key text")
    box(s, 200, y - 4.5, 231, y + 4.5, fill="DDE1E8", name="Row key")
    rich(s, 239, y - 9, 500, y + 9, c["keys"][1], 10, INK, anchor="m", name="Row key text")
    rich(s, 545, y - 9, 1362, y + 9, c["keys"][2], 10, INK, anchor="m", name="Table note")


make("listed_growth_drivers", draw, [CONTENT, ALT, STRESS], os.path.dirname(os.path.abspath(__file__)), NOTES)
