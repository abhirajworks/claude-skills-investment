"""Player profile table: one column for each player with a name plate on top, eight short facts below and a tinted comment row at the foot.
One idea: the lit label column and the tinted comment row frame the facts, so a dense page still has a clear start and end.
Takes 4 to 7 players and 6 to 9 facts. Repeat the page for more players."""
import os
import sys

sys.path[:0] = [os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "..", "tool", "kits")]
from av_models import *

CONTENT = {
    "title": "City Bike Operators  |  (1/4)", "sub": "Six operators run nine in ten of the shared bikes in the country", "no": 18, "report": "City transport  |  Report name",
    "source": "Source: City contracts, trade press  |  Note: The founders of Operator B also run its repair shops  |  (1) Ordered but not yet on the street, (2) Worked out from the first nine months. Sample figures.",
    "first": "Operator", "names": ["Operator A", "Operator B", "Operator C", "Operator D", "Operator E", "Operator F"],
    "rows": [("Owners", ["Listed bus group", "Fund A (55%),\nFounders (45%)", "Nine city councils", "Fund B (80%),\nStaff (20%)", "Car maker", "Two founders"]),
             ("First Year", ["2011", "2016", "2009", "2018", "2020", "2017"]),
             ("Cities Served", ["Capital and\nfour more", "Six, all on\nthe coast", "Nine in the north", "Seven in the south\nand west", "Three large cities", "Five student\ntowns"]),
             ("Bikes in Use (K)", ["42", "31", "26", "17", "12", "8"]),
             ("Bikes on Order^^(1)^^ (K)", ["14", "None", "5", "9", "20", "3"]),
             ("Trips a Day for a Bike", ["3.1", "2.4", "3.6", "1.9", "2.8", "4.2"]),
             ("FY25 Sales ($m)", ["43", "24^^(2)^^", "31", "11", "11^^(2)^^", "12"]),
             ("Main Riders", ["Office staff,\nvisitors", "Visitors", "Office staff,\nshoppers", "Hotel guests", "Office staff,\nfamilies", "Students"])],
    "last": ("Comments", ["Holds the contract for the capital until 2031, and swaps a third of its bikes for electric ones this year", "Left two small cities last year, because thieves took one bike in six", "Keeps the price at one dollar for 30 minutes, since the councils pay a third of the cost", "Rents bikes to hotels by the month, which fills the days when few people ride to work", "Tests a bike with a child seat in one city and will decide in June", "Its bikes make the most trips in a day, and most of them are repaired by students"])}
few = lambda n: dict(CONTENT, names=CONTENT["names"][:n], rows=[(a, b[:n]) for a, b in CONTENT["rows"]], last=(CONTENT["last"][0], CONTENT["last"][1][:n]))  # noqa: E731
ALT = dict(few(4), title="Four operators leave room for longer notes  |  (2/4)", sub="The four largest operators by the number of bikes in use")
STRESS = dict(CONTENT, title="Seven operators still keep every number and note in its cell", sub="Operators in the order of the number of bikes in use", names=CONTENT["names"] + ["Operator G"],
              rows=[(a, b + [x]) for (a, b), x in zip(CONTENT["rows"], ("Fund C (51%),\nStaff (49%)", "2022", "Two towns on\nthe lake", "4", "2", "1.6", "2", "Families, visitors,\nswimmers"))],
              last=(CONTENT["last"][0], CONTENT["last"][1] + ["Closes from November to March and stores all bikes in one hall"]))
NOTES = "4 to 7 players. 6 to 9 facts, each cell up to two lines of 20 letters. Comments up to 110 letters with six players, 80 with seven."


def draw(s, c):
    glowpage(s, c, c["no"])
    x0, xl, x1 = 39, 248, 1362
    n = len(c["names"])
    w = (x1 - xl) / n
    X = [xl + k * w for k in range(n + 1)]
    two = [2 if any("\n" in q for q in cells) else 1 for _, cells in c["rows"]]
    y, foot = 214, 538
    unit = (foot - y) / sum(47 if t == 2 else 35.5 for t in two)
    Y = [y]
    for t in two:
        Y.append(Y[-1] + (47 if t == 2 else 35.5) * unit)
    end = 668
    box(s, xl, 134, x1, 214, fill="F1F2F4", name="Name row")
    box(s, xl, 214, x1, foot, fill="FFFFFF", alpha=55, name="Fact ground")
    box(s, xl, foot, x1, end, fill="E3EDFA", name="Comment row")
    box(s, x0, 134, xl, end, fill="BDD1F5", name="Label column")
    grey = "9AA0A8"
    for yy in [134] + Y[:1] + [end]:
        ln(s, x0, yy, x1, yy, "9298A0", 1.0, name="Table rule")
    for yy in Y[1:]:
        ln(s, xl, yy, x1, yy, grey, .75, dash="dash", name="Fact rule")
        ln(s, x0, yy, xl, yy, "7F9CCB", .75, name="Label rule")
    for x in X[1:-1]:
        ln(s, x, 134, x, end, grey, .75, dash="dash", name="Column rule")
    rich(s, x0 + 8, 134, xl - 4, 214, c["first"], 13.5, "1B2B45", True, anchor="m", name="Label")
    for k, q in enumerate(c["names"]):
        mark(s, X[k] + w / 2, 174, q, [0, 3, 1, 4, 6, 2, 5][k], 32 if n < 7 else 26, 16 if n < 7 else 14.5, room=(w - 28, 52), ground="F1F2F4")
    for (lab, cells), a, b in zip(c["rows"], Y, Y[1:]):
        rich(s, x0 + 8, a, xl - 4, b, lab, 13, "1B2B45", True, anchor="m", name="Label")
        for k, q in enumerate(cells):
            rich(s, X[k] + 6, a, X[k + 1] - 6, b, q, 12 if n < 7 else 11, "222A34", align="c", anchor="m", gap=.90, name="Fact")
    rich(s, x0 + 8, foot, xl - 8, end, c["last"][0], 13.5, "1B2B45", True, "c", "m", name="Label")
    for k, q in enumerate(c["last"][1]):
        rich(s, X[k] + 11, foot + 4, X[k + 1] - 11, end - 4, q, 12 if n < 7 else 11, "222A34", anchor="m", gap=.98, name="Comment")


make("player_profile_table", draw, [CONTENT, ALT, STRESS], os.path.dirname(os.path.abspath(__file__)), NOTES)
