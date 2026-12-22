"""Assumptions to return discs: two tables of inputs on the left and top right point through soft arrows at two glass discs that hold the results.
One idea: every input is on the page with its unit and its reason, and the eye still ends on the two results.
Takes 8 to 13 rows on the left, 4 to 6 on the right and 1 to 3 discs."""
import os
import sys

sys.path[:0] = [os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "..", "tool", "kits")]
from av_models import *

CONTENT = {
    "title": "Laundry Rooms (2/3)  |  Machines Paid by the Wash", "sub": "What 400 laundry rooms in rented homes earn for their owner", "no": 11, "report": "Home services  |  Report name",
    "source": "(1) Eight washers, six dryers and a pay point, (2) Average of small loads at $3.20 and large loads at $4.60, (3) Lowest value in the first six years. Sample figures.",
    "left": ("Business Inputs", [("Rooms", "Number", "400", "Rooms in the cellars of rented homes, with about 45 flats for each room"), ("Cost of a Room", "$K per room", "124", "Machines^^(1)^^, pipes, floor and paint"),
                                 ("Useful Life", "Years", "8", "Machines are sold for parts after year 8, with no value in this plan"), ("Price of a Wash", "$ per load", "3.80^^(2)^^", "Fifteen cents below the price of the nearest public laundry"),
                                 ("Washes", "Per day", "46", "One load for each flat a day"), ("Price to Dry", "$ per load", "2.20", "Same as the public laundry"),
                                 ("Loads Dried", "% of washes", "80%", "The rest dry at home"), ("Power and Water", "$ per wash", "0.95", "Heat pump dryers use half the power of the old ones"), ("Rent", "% of sales", "22%", "Paid to the owner of the house"),
                                 ("Cleaning", "$ a month", "750", "Three visits a week in each room"), ("Repairs", "% of cost a year", "2%", "Own team with four vans"),
                                 ("Other Costs", "% of sales", "18%", "Pay system, phone line for tenants, insurance and the office team"), ("Price Growth", "% a year", "3%", "Used for prices and for costs")]),
    "right": ("Loan Inputs", [("Loan Share", "% of cost", "55%", "The owner pays the rest"), ("Loan Term", "Years", "6", "Two years less than the machines last"), ("Loan Cost", "% a year", "8.5%", "Offer from two local banks"),
                              ("Cash Cover", "Times", "1.9x^^(3)^^", "The banks ask for 1.4x, so sales can fall before a payment is at risk"), ("Yearly Payment", "$m", "6.0", "Same sum in each of the six years"), ("First Loan Draw", "Month", "1", "All rooms are fitted in one summer")]),
    "discs": [("Project IRR", "18.6%"), ("Owner IRR", "26.3%")], "foot": "[Note: Both returns are before tax, and they count no money from the sale of the used machines]"}
ALT = dict(CONTENT, title="Nine business inputs and one result make a calm page", left=("Business Inputs", CONTENT["left"][1][:9]), right=(CONTENT["right"][0], CONTENT["right"][1][:4]), discs=[("Owner IRR", "26.3%")], foot="[Note: The return is before tax, and it counts no money from the sale of the used machines]")
STRESS = dict(CONTENT, title="Three results still fit beside the longest set of inputs", discs=[("Project IRR", "18.6%"), ("Owner IRR", "26.3%"), ("With Resale", "27.3%")], foot="[Note: The first two returns count no money from used machines. The third one adds a sale at 10% of the cost]")
NOTES = "Left table: 8 to 13 rows. Right table: 4 to 6 rows. Each row: name, unit, value, reason of up to 78 letters (left) or 56 letters (right). 1 to 3 results, names up to 18 letters."


def table(s, X, y, rh, head, rows_, hh=35):
    x0, x1 = X[0], X[-1]
    foot = y + hh + rh * len(rows_)
    shadow(box(s, x0 - 2, y - 2, x1 + 3, foot + 1, fill="EBEDF1", name="Table ground"), 4, 1, 90, 14)
    box(s, x0, y, x1, y + hh, fill=ALONG, ang=6, name="Table head")
    rich(s, x0, y, x1, y + hh, head, 14, WHITE, True, "c", "m", name="Table head text")
    for r, row in enumerate(rows_):
        a = y + hh + r * rh + 2
        b = a + rh - 3
        for k, (p, q, t) in enumerate(zip(X, X[1:], row)):
            box(s, p + (1 if k else 0), a, q - (1 if k < 3 else 0), b, fill="C9DAF6" if k == 0 else "FFFFFF", name="Table cell")
            pt = (12.5, 11, 13, 10.5)[k]
            rich(s, p + (11 if k in (0, 3) else 2), a - 1, q - 3, b + 1, t, pt, "222A35", align="l" if k in (0, 3) else "c", anchor="m", gap=.87, name="Table words")
    return foot


def draw(s, c):
    glowpage(s, c, c["no"])
    head, rows_ = c["left"]
    rh = min(52, 468 / len(rows_))
    foot = table(s, [39, 199, 319, 403, 707], 135, rh, head, rows_)
    f2 = table(s, [733, 892, 1016, 1101, 1354], 135, 36, *c["right"])
    pointer(s, 713, foot - 200, foot + 14, 45)
    pointer(s, f2 + 18, 958, 1164, 40, "down")
    n = len(c["discs"])
    tip = f2 + 18 + 40                                                          # the discs fill the room between the arrow and the note
    r = min({1: 96, 2: 70, 3: 63}[n], (640 - tip - 20) / 2.55)
    cs = {1: [1061], 2: [938, 1184], 3: [868, 1061, 1254]}[n]
    cy = 640 - 1.55 * r
    for cx, (t, v) in zip(cs, c["discs"]):
        glass_disc(s, cx, cy, r)
        rich(s, cx - r + 4, cy - 27, cx + r - 4, cy + 1, t, 17 if n == 1 else 14.5 if width(t, 14.5, True) * 105 < 2 * r - 16 else 11.5, "164482", True, "c", "m", name="Result name")
        rich(s, cx - r, cy + 3, cx + r, cy + (31 if n > 1 else 37), v, 16.5 if n > 1 else 20, LEAD, True, "c", "m", name="Result value")
    rich(s, 870, 646, 1276, 684, c["foot"], 12, "5F6670", gap=.97, name="Result note")


make("assumptions_to_return_discs", draw, [CONTENT, ALT, STRESS], os.path.dirname(os.path.abspath(__file__)), NOTES)
