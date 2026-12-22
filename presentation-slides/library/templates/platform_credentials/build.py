"""Platform credentials: four numbers in tinted tiles, a two row grid of the sectors a team covers, and a wall of client names in a dashed frame.
One idea: three kinds of proof on one page, from the fewest words at the top to the most names at the foot.
Takes 3 to 5 numbers, 8 to 10 sectors in each row and up to 33 names."""
import os
import sys

sys.path[:0] = [os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "..", "tool", "kits")]
from av_models import *

CONTENT = {
    "title": "Our Team  |  Food and Farming", "sub": "Eleven years of deals between farms, food plants and the shops they sell to", "no": 34, "report": "Report name  |  Month Year",
    "source": "Numbers are to March 2026. Sample figures.",
    "h1": "A team that knows the field, the plant and the shop floor",
    "tiles": [("handshake", "62", "Sales and mergers signed\nsince the team began"), ("users-round", "19", "People in three offices, six\nof whom grew up on a farm"), (("file-text", "pen-line"), "24", "Deals signed in the last\nthree years"), (("folder-open", "coins"), "$3.8bn", "Value of the deals signed\nin the last three years")],
    "h2": "Where We Have Worked",
    "sectors": [[("wheat", "Grain"), ("milk", "Milk"), ("egg", "Eggs"), ("beef", "Meat"), ("fish", "Fish"), ("apple", "Fruit"), ("carrot", "Vegetables"), ("grape", "Wine"), ("coffee", "Coffee"), ("sprout", "Seeds")],
                [("tractor", "Machines"), (("warehouse", "snowflake"), "Cold Stores"), ("truck", "Transport"), (("factory", "package"), "Packing"), ("croissant", "Bread"), ("candy", "Sweets"), ("cup-soda", "Drinks"), ("utensils", "Restaurants"), ("shopping-cart", "Food Shops"), ("paw-print", "Pet Food")]],
    "h3": "Buyers, Sellers and Lenders in These Deals",
    "names": ["Fund A", "Farm A", "Bank A", "Dairy A", "Bakery A", "Fund B", "Group A", "Mill A", "Farm B", "Bank B", "Dairy B",
              "Group B", "Fund C", "Bakery B", "Farm C", "Mill B", "Fund D", "Group C", "Dairy C", "Bank C", "Farm D", "Fund E",
              "Mill C", "Group D", "Fund F", "Bakery C", "Bank D", "Farm E", "Fund G", "Mill D", "Dairy D", "Group E", "Fund H"]}
ALT = dict(CONTENT, title="Three numbers and fewer names give a lighter page", tiles=CONTENT["tiles"][:3], sectors=[r[:8] for r in CONTENT["sectors"]], names=CONTENT["names"][:22])
STRESS = dict(CONTENT, title="Five numbers and full rows still leave clear air", tiles=[(a, b, t) for (a, b, _), t in zip(CONTENT["tiles"], ("Sales and mergers\nsince the start", "People in the team,\nin three offices", "Deals signed in the\nlast three years", "Value of the deals\nin those years"))] + [("clock", "7 months", "Usual time from first\ncall to signing")])
NOTES = "3 to 5 tiles: icon, number up to 8 letters, two short lines. Sectors: two rows of 8 to 10, icon or icon pair and a name up to 12 letters. Names: 2 or 3 rows of up to 11. A real logo is used when it is on file."


def draw(s, c):
    glowpage(s, c, c["no"])
    x0, x1 = 39, 1361
    rich(s, x0 + 1, 128, 1000, 157, c["h1"], 16, LEAD, True, anchor="m", name="Section head")
    n = len(c["tiles"])
    w = (x1 - x0 - 14 * (n - 1)) / n
    for k, (icn, num, t) in enumerate(c["tiles"]):
        a = x0 + k * (w + 14)
        box(s, a, 164, a + w, 267, fill=[(0, "C8D9FA"), (100, "DBE6FC")], ang=0, name="Number tile")
        pair_icon(s, icn, a + 38, 205, 43, "17408A", MID, 1.5, "CCDCFA")
        q = a + (87 if n < 5 else 84)
        rich(s, q, 171, a + w - 4, 215, num, 23, "14294D", anchor="m", name="Number")
        rich(s, q, 213, a + w - 4, 253, t, 12 if n < 5 else 11.5, "222A34", gap=.97, name="Number words")
    rich(s, x0 + 1, 294, 700, 321, c["h2"], 16, LEAD, True, anchor="m", name="Section head")
    ln(s, x0, 325, x1, 325, "4A5565", 1.25, name="Section rule")
    for r, row in enumerate(c["sectors"]):
        p = (x1 - x0) / len(row)
        y = 332 + r * 72
        for k, (icn, t) in enumerate(row):
            cx = x0 + p * (k + .5)
            pair_icon(s, icn, cx, y + 23, 36, "17408A", MID, 1.25)
            rich(s, cx - p / 2 + 4, y + 44, cx + p / 2 - 4, y + 64, t, 11.5, "2B3A4F", align="c", anchor="m", name="Sector name")
            if k:
                ln(s, cx - p / 2, y + 7, cx - p / 2, y + 59, "A9AFB8", .75, name="Sector divider")
            if not r:
                ln(s, cx - 49, y + 68, cx + 49, y + 68, "A9AFB8", .75, name="Sector rule")
    box(s, 38, 485, 1362, 697, fill="FFFFFF", alpha=55, line="8FAEDD", lw=1.25, dash="dash", name="Names frame")
    rich(s, 63, 493, 900, 522, c["h3"], 16, LEAD, True, anchor="m", name="Section head")
    rows_ = 3 if len(c["names"]) > 22 else 2
    per = math.ceil(len(c["names"]) / rows_)
    p, h = (1337 - 63 + 6) / per, 50 if rows_ == 3 else 74
    for i, q in enumerate(c["names"]):
        r, k = divmod(i, per)
        a, b = 63 + k * p, 527 + r * (h + 6)
        box(s, a, b, a + p - 6, b + h, fill="FFFFFF", line="E3E8F2", lw=1.25, name="Name cell")
        mark(s, a + (p - 6) / 2, b + h / 2, q, i, 17 if per > 9 else 20, 11 if len(q) < 11 else 10, room=(p - 20, h - 12))


make("platform_credentials", draw, [CONTENT, ALT, STRESS], os.path.dirname(os.path.abspath(__file__)), NOTES)
