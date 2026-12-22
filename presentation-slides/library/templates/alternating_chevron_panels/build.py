"""Alternating chevron panels: wide fading bars that take turns, one read from the left and one from the right, each led in by a double
chevron with an icon. One idea: the turn from side to side walks the reader down the page through a short argument.
Takes 3 to 5 bars and one dark closing bar."""
import os
import sys

sys.path[:0] = [os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "..", "tool", "kits")]
from av_models import *

CONTENT = {
    "title": "Fewer products, more profit", "sub": "The plan is to sell a shorter range and to earn more on every order that leaves the warehouse", "no": 54, "source": "",
    "bars": [(("package", "trending-down"), "Four in ten products bring in almost no money", "These 380 products make up 3% of sales, but they fill a third of the shelves.\nEach one still needs photos, price checks, a supplier file and a place in every weekly count."),
             (("truck", "clock"), "A shorter range gets orders out one day earlier", "Pickers walk 9 km in a normal shift, and most of that way leads past goods that rarely sell.\nWith 570 products left, a full order can be packed in one hall and leave on the same evening."),
             (("hand-coins", "badge-percent"), "Larger orders bring better prices from suppliers", "Buying moves from 140 suppliers to 60, so each of them receives more than twice the order of today.\nSix of the ten largest have already offered a lower price in return for a two year plan."),
             (("shopping-bag", "search"), "Shoppers find the right product faster", "In a six week test, people chose in four minutes from a list of twelve items and not of forty.\nThe share of visits that end in an order rose from 2.1% to 2.9% during the test.")],
    "close": ("chart-no-axes-combined", "Taking 380 products out of the range should lift yearly profit by $2.6m")}
ALT = dict(CONTENT, title="Three points are enough for a short case", bars=CONTENT["bars"][:3])
STRESS = dict(CONTENT, title="Five bars with full lines keep the same rhythm down the page",
              bars=CONTENT["bars"] + [(("shield-check", "calendar"), "The change goes in small steps and can be turned back at any time", "Products leave in four groups of 95, and the next group goes only when regular buyers have stayed with us.\nStock that is left over moves to the outlet shop, where it still sells for 60% of the normal price.")])
NOTES = "3 to 5 bars. Heads up to 62 letters, two lines of words of up to 110 letters each. Odd bars read from the left, even bars from the right."


def draw(s, c):
    linepage(s, c, c["no"])
    n = len(c["bars"])
    top, foot = 174, 610
    gap = 16 if n < 5 else 11
    h = min(108, (foot - top - gap * (n - 1)) / n)
    y = top + (foot - top - h * n - gap * (n - 1)) / 2
    for k, (icn, head, body) in enumerate(c["bars"]):
        a, b, m, d = y, y + h, y + h / 2, 47
        flip = k % 2
        X = (lambda v: 1400 - v) if flip else (lambda v: v)
        deep, pale = ("82CBC2", "CDEBE7") if flip else ("8FB4E4", "D3E1F4")
        pol(s, [(X(72), a), (X(94), a), (X(140), m), (X(94), b), (X(72), b), (X(118), m)], fill=pale, name="Lead chevron pale")
        pol(s, [(X(97), a), (X(184), a), (X(231), m), (X(184), b), (X(97), b), (X(143), m)], fill=[(0, tint(deep, .06)), (100, deep)], ang=0 if not flip else 180, name="Lead chevron")
        ring_icon(s, icn, X(180), m, min(26, h * .3), "12284A", lw=1.5, weight=1.25)
        if flip:
            box(s, 244, a, 1156, b, fill=[(0, "F1FAF9"), (28, "E1F3F1"), (62, "AFDED8"), (100, deep)], ang=0, name="Point bar")
        else:
            box(s, 244, a, 1156, b, fill=[(0, deep), (18, "9DBDE8"), (62, "D6E3F5"), (100, "F1F6FC")], ang=8, name="Point bar")
        z = 11 if h > 80 else 7
        hp = 17 if n < 5 else 15.5
        al = "r" if flip else "l"
        bh = 2 * 12 * 1.2 * .95 * 105 / 72
        t0 = m - (29 + bh) / 2 + 1
        rich(s, 255, t0 - 2, 1145, t0 + 27, head, hp, "242C37", True, al, "m", name="Point head")
        rich(s, 255, t0 + 29, 1145, t0 + 29 + bh + 6, body, 12, "20262E", align=al, gap=.95, name="Point words")
        y += h + gap
        del z, d
    swoop(s, 671, 741, c["close"][1], c["close"][0], 14.5)


make("alternating_chevron_panels", draw, [CONTENT, ALT, STRESS], os.path.dirname(os.path.abspath(__file__)), NOTES)
