"""Opportunity build with factors: the left half stacks two routes to a market size, row by row, and adds them in a lit total. The right half
gives the factors that decide the result, one lit card each with an icon and dashed chips. One idea: the size on the left, the reasons on the right.
Takes two routes of 2 to 4 rows and 3 to 5 factors with 2 to 3 chips."""
import os
import sys

sys.path[:0] = [os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "..", "tool", "kits")]
from av_models import *

CONTENT = {
    "title": "Phone repair and resale could be worth $2.7bn a year", "sub": "People keep a phone for four years now, so more of them repair it or buy a used one", "no": 52, "source": "",
    "heads": ("Two Ways to Earn From a Used Phone", "What a Repair Chain Needs"),
    "routes": [("Repairs", "wrench", [("Phones repaired each year", "14m to 18m"), ("Average bill", "$55 to $70"), ("Yearly sales", "$0.8bn to $1.3bn")]),
               ("Resale (Phones, Tablets and Watches)", "recycle", [("Items sold each year", "6m to 9m"), ("Average price", "$120 to $160"), ("Yearly sales", "$0.7bn to $1.4bn")])],
    "total": ("Both Together in a Year", "$1.5bn to $2.7bn"),
    "factors": [("cog", "Spare\nParts", "Parts on the shelf end the job in one hour", ["Screens", "Batteries", "Cameras"]),
                (("users-round", "award"), "Trained\nStaff", "Each fitter passes a test on new models", ["Class Days", "Test Bench", "Yearly Exam"]),
                (("store", "map-pin"), "Busy\nPlaces", "Stands in stations catch people on the way", ["Rail Halls", "Office Blocks", "Shopping\nStreets"]),
                ("shield-check", "One Year\nPromise", "A free second repair takes away the main fear", ["Free Fix", "Data Care", "Loan Phone"]),
                ("package-open", "Phones\nto Sell", "Trade in offers bring in phones to sell again", ["Trade In", "School Drives", "Company\nPhones"])],
    "close": ("clock", "Parts come first. Seven in ten people walk away when a repair takes more than one day, and only a chain with full shelves can hand the phone back within the hour.")}
ALT = dict(CONTENT, title="Three needs and short routes give a calmer page", sub="Repairs and resale add up to one yearly number",
           routes=[(a, i, [r[0], r[2]]) for a, i, r in CONTENT["routes"]], factors=[CONTENT["factors"][0], CONTENT["factors"][2], CONTENT["factors"][4]],
           close=("clock", "Parts come first, because seven in ten people walk away when a repair takes more than one day."))
STRESS = dict(CONTENT, title="Four rows in a route and long names keep their arrows clear", sub="People keep a phone for four years now, so the wider market could be worth $3.2bn a year",
              routes=[("Repairs", "wrench", [("Phones repaired each year", "14m to 18m"), ("Average bill for one repair", "$55 to $70"), ("Share of bills paid by an insurer", "35% to 45%"), ("Yearly sales", "$0.8bn to $1.3bn")]),
                      ("Resale (Phones, Tablets and Watches)", "recycle", [("Used phones sold each year", "6m to 9m"), ("Tablets and watches sold", "2m to 3m"), ("Average price", "$125 to $160"), ("Yearly sales", "$1.0bn to $1.9bn")])],
              total=("Both Together in a Year", "$1.8bn to $3.2bn"))
NOTES = "Two routes: name, icon, 2 to 4 rows (words up to 36 letters, value up to 16). A total that adds the last row of both. 3 to 5 factors: icon, two line name, a sentence of up to 48 letters, 2 to 3 chips."

# card colour, edge colour, words, name, divider
LOOK = [("A9C4EC", "7391BD", "10161E", "1B2B45", "7391BD"), ("16304E", "0A1C31", WHITE, WHITE, "8FA3BC"), ("7C848F", "565D67", WHITE, WHITE, "C3C8CF"), ("4A6E9B", "2F4C70", WHITE, WHITE, "8FA3BC"), ("86CEC5", "159083", "0B1B2E", "0B1B2E", "159083")]


def draw(s, c):
    linepage(s, c, c["no"])
    for (a, b), t in zip(((79, 717), (752, 1303)), c["heads"]):
        headbar(s, a, 137, b, 169, t, 14.5, fill=[(0, "143A66"), (100, NAVY)], r=6, name="Half head")
    # the two routes
    top, foot, hh, brk = 179, 555, 28.5, 19
    pitch = min(80, (foot - top - 2 * hh - brk) / sum(len(q[2]) for q in c["routes"]))
    rh = min(36, pitch * .715)
    y, starts = top, []
    for k, (name, icn, rows_) in enumerate(c["routes"]):
        starts.append(y)
        box(s, 213, y, 717, y + hh, fill="26303C", name="Route head")
        rich(s, 220, y, 710, y + hh, name, 12.5, WHITE, True, "c", "m", name="Route head text")
        y += hh
        deep, pale, ink = (("A9C4EC", "D6E3F6", "10161E"), ("4A6E9B", "AFC0D8", WHITE))[k]
        for lab, val in rows_:
            z = y + pitch - rh
            box(s, 440, z, 717, z + rh, fill=[(0, pale), (100, tint(pale, .22))], ang=0, name="Row value panel")
            pol(s, [(213, z), (461, z), (478, z + rh / 2), (461, z + rh), (213, z + rh)], fill=deep, name="Row name arrow")
            rich(s, 219, z, 458, z + rh, lab, 12.5 if len(rows_) < 4 else 12, ink, align="c", anchor="m", name="Row name")
            rich(s, 486, z, 712, z + rh, val, 12.5, "10161E", align="c", anchor="m", name="Row value")
            y += pitch
        if k == 0:
            pol(s, [(458, y + 5), (467, y + 10), (476, y + 5), (476, y + 8.5), (467, y + 14.5), (458, y + 8.5)], fill="3E4B5C", name="Next mark")
            y += brk
    m, split, end = 142, starts[1] - 23, y
    box(s, 78, split - 10, 205, end, fill=[(0, "6E7681"), (100, "8D949D")], ang=90, name="Route block low")
    shadow(pol(s, [(78, top - 2), (205, top - 2), (205, split - 1), (m, split + 41), (78, split - 1)], fill=[(0, "BBD1F1"), (100, "9DBBE8")], ang=90, name="Route block top"), 5, 2, 90, 26)
    ring_icon(s, c["routes"][0][1], m, (top + split) / 2 + 4, 33, WHITE, lw=1.75, weight=1.6)
    ring_icon(s, c["routes"][1][1], m, (split + 41 + end) / 2 + 8, 33, WHITE, lw=1.75, weight=1.6)
    # the total
    a, b = 572, 656
    box(s, 440, a, 717, b, fill=[(0, "C3E6E2"), (100, "DFF2EF")], ang=0, name="Total panel")
    pol(s, [(78, a), (464, a), (506, (a + b) / 2), (464, b), (78, b)], fill=[(0, "159083"), (100, "4DB3A7")], ang=0, name="Total arrow")
    rich(s, 90, a, 464, b, c["total"][0], 16, WHITE, True, "c", "m", name="Total name")
    rich(s, 512, a, 711, b, c["total"][1], 15.5, "0B5F57", True, "c", "m", name="Total value")
    # the factors
    f = c["factors"]
    n = len(f)
    h = 83 if n > 4 else 104 if n == 4 else 140
    step = (656 - 176 - h) / max(1, n - 1)
    for k, (icn, name, line_, chips_) in enumerate(f):
        y = 176 + k * step
        card, edge, ink, nink, div = LOOK[k if n > 3 else [0, 1, 4][k]]
        shadow(box(s, 752, y, 1303, y + h, fill=card, name="Factor card"), 5, 2.5, 90, 30)
        box(s, 752, y, 760, y + h, fill=edge, name="Factor edge")
        ring_icon(s, icn, 797, y + h / 2, 25, WHITE if ink == WHITE or k == 0 else "0B1B2E", lw=1.5, weight=1.3)
        rich(s, 833, y + 3, 922, y + h - 3, name, 13, nink, True, anchor="m", gap=.95, name="Factor name")
        ln(s, 925, y + 11, 925, y + h - 11, div, 1.25, name="Factor divider")
        d = (h - 83) / 2
        rich(s, 941, y + 7 + d * .7, 1299, y + 31 + d * .7, line_, 12.5 if h > 90 else 12, ink, anchor="m", name="Factor line")
        for i, t in enumerate(chips_):
            x = 940 + i * 121
            chip(s, x, y + 35 + d, x + 110, y + 76 + d, t, 11.5 if "\n" not in t else 10.5, "10161E", "4A5565", "EFF5FD", name="Factor chip")
    swoop(s, 671, 741, c["close"][1], c["close"][0], 14)


make("opportunity_build_factors", draw, [CONTENT, ALT, STRESS], os.path.dirname(os.path.abspath(__file__)), NOTES)
