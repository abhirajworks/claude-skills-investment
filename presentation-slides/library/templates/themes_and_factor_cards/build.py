"""Themes and factor cards: a table of numbered themes with the asset, the owner and the effect, above a row of tinted cards that name the factors behind them.
One idea: the table proves the point with real cases, and the cards turn the cases into general reasons.
Takes 2 to 4 themes and 4 to 6 factors."""
import os
import sys

sys.path[:0] = [os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "..", "tool", "kits")]
from av_models import *

CONTENT = {
    "title": "Three hotels show when it pays to close for the building work", "sub": "One closed for a winter, one worked floor by floor, and one sold its rooms", "no": 18, "report": "Report name", "letter": "D", "tabs": ("Small Repairs", "Full Rebuild"), "active": 1,
    "source": "Source: Talks with the three owners. Room prices are yearly averages before tax. Sample figures.",
    "cols": ("What They Did", "Hotel", "Owner", "What Happened"),
    "rows": [("Closed All Rooms\nfor One Winter", "Hotel A", "Family A", ["Shut its 84 rooms from November to March and lost $1.1m of sales", "The work cost $6.4m and was done four weeks before the first summer guests", "The price of a room rose from $118 to $154 in the next season", "Three in four of the regular guests came back within a year"]),
             ("Worked Floor\nby Floor", "Hotel B", "Fund A", ["Stayed open for all 26 months of the work and kept two floors free of builders", "Noise led to lower prices, and 340 guests asked for their money back", "The same work cost 22% more than the plan, as the builders came six times"]),
             ("Sold the Rooms,\nKept the Kitchen", "Hotel C", "Family B", ["Turned 40 rooms into flats and sold them for $9.7m", "The restaurant on the ground floor now earns more than the hotel did", "The family still owns the land and runs the garden for the flats"])],
    "bar": "What Decides Whether the Work Pays Off",
    "cards": [("calendar-days", "The Right\nMonths", "A closed winter costs a sea hotel little, while a ski hotel would lose its whole year"), (("hard-hat", "handshake"), "One Builder\nfor All", "One firm with one end date is faster than nine firms that wait for each other"), (("bed-double", "badge-check"), "A Room to\nTry First", "Finish one room and sleep in it for a week before the other rooms are ordered"),
              (("mail", "users-round"), "News for\nOld Guests", "A letter with photos and an early price brings people back in the first season"), (("users-round", "star"), "Staff Who\nStay", "Paying the best cooks through the winter costs less than finding new ones in spring")]}
ALT = dict(CONTENT, title="Two hotels and four points give each case more room", sub="One closed for a winter, and one worked floor by floor", rows=CONTENT["rows"][:2], cards=CONTENT["cards"][:4], source=CONTENT["source"].replace("three owners", "two owners"))
STRESS = dict(CONTENT, title="Four hotels and six points still keep every row and card clear", sub="One closed, one worked floor by floor, one sold its rooms, and one moved", source=CONTENT["source"].replace("three owners", "four owners"), rows=[(a, b, c_, p[:2]) for a, b, c_, p in CONTENT["rows"]] + [("Moved Into an Old\nSchool Building", "Hotel D", "Fund B", ["Bought the empty school next door for $2.3m and moved in after nine months", "The old house is now a car park with 60 places, which the town rents"])],
              cards=[(i, h, t) for (i, h, _), t in zip(CONTENT["cards"], ("A closed winter costs a sea hotel very little", "One firm is faster than nine that wait", "Sleep in one finished room for a full week", "A letter with photos brings people back", "Good cooks are hard to find again in spring"))] + [(("coins", "clock"), "Money in\nReserve", "Keep a tenth of the budget for old pipes")])
NOTES = "2 to 4 themes: name in two lines of up to 20 letters, asset, fund, 2 to 4 points of up to 95 letters (2 points with four themes). 4 to 6 factor cards: icon or icon pair, head in two lines, up to 90 letters (55 with six cards)."


def draw(s, c):
    hue = ("blue", "teal")[c["active"]]
    bankpage(s, c, c["no"], c["letter"], c["tabs"], c["active"], hue)
    lit = HUES[hue]
    X = [38, 291, 526, 761, 1361]
    box(s, 291, 148, 526, 532, fill="F0F2F4", name="Tinted column")
    box(s, 761, 148, 1361, 532, fill="F0F2F4", name="Tinted column")
    for y in (148, 176, 532):
        ln(s, 38, y, 1361, y, NAVY, 1.5, name="Table rule")
    for a, b, t in zip(X, X[1:], c["cols"]):
        rich(s, a + 4, 149, b - 4, 175, t, 12.5, INK, True, "c", "m", name="Column head")
    need = [sum(lines(q, 12, 570 * U) * 19.5 + 7 for q in r[3]) + 8 for r in c["rows"]]
    free = (532 - 176 - sum(need)) / len(need)
    if free < 0:
        WARN.append("FIT table: the points need more height than the table has")
    if max(need) <= 356 / len(need):                              # even rows when the words allow it
        need, free = [356 / len(need)] * len(need), 0
    y = 176
    no = mark_numbers([q[2] for q in c["rows"]])
    for r, ((name, asset, fund, points), h) in enumerate(zip(c["rows"], need)):
        y0, y1 = y, y + h + free
        m = (y0 + y1) / 2
        if r:
            ln(s, 38, y0, 1361, y0, "DADDE1", 1.0, name="Row rule")
        box(s, 39, m - 21, 76, m + 21, fill=lit[3] if hue != "teal" else "CDE9E5", name="Theme number box")
        rich(s, 39, m - 21, 76, m + 21, f"{r + 1:02d}", 14.5, lit[0], True, "c", "m", name="Theme number")
        rich(s, 88, m - 30, 288, m + 30, name, 14, DARK, True, anchor="m", name="Theme name")
        big = min(54, (y1 - y0) * .46)
        tall = min(need) + free > 96
        mark(s, 408, m, asset, (0, 2, 6, 3)[r], big if tall else 38, 16, stack=tall, room=(190, big * 1.35 if tall else 46))
        mark(s, 643, m, fund, (1, 5, 7, 8)[no[fund]], big if tall else 38, 16, stack=tall, room=(190, big * 1.35 if tall else 46))
        rich(s, 768, y0 + 2, 1356, y1 - 2, "\n".join(points), 12, INK, anchor="m", gap=.95, after=5, bullet="\u25AA", bcolor=lit[1], ind=.18, name="Points")
        y = y1
    bar_head(s, 39, 1361, c["bar"], y0=558, y1=591)
    n = len(c["cards"])
    g = 13.5
    w = (1361 - 39 - g * (n - 1)) / n
    for k, (icn, head, t) in enumerate(c["cards"]):
        a = 39 + k * (w + g)
        f = HUES["blue"] if k % 2 == 0 else HUES["teal"]
        box(s, a, 601, a + w, 734, fill=mix(f[3], f[2], .12), name="Factor card")
        box(s, a + 10, 606, a + 61, 657, fill="FFFFFF", name="Factor icon ground")
        pair_icon(s, icn, a + 35.5, 632, 40 if isinstance(icn, str) else 34, "14294D", f[1], 1.3)
        rich(s, a + 71, 604, a + w - 4, 660, head, 14 if n < 6 else 12.5, DARK, True, anchor="m", gap=.97, name="Factor name")
        rich(s, a + 11, 664, a + w - 6, 732, t, 12 if n < 6 else 11.5, "14171B", gap=1.0, name="Factor words")


make("themes_and_factor_cards", draw, [CONTENT, ALT, STRESS], os.path.dirname(os.path.abspath(__file__)), NOTES)
