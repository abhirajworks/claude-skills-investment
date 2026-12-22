"""Era disc chain: soft discs with line icons sit on one arrow whose colour moves on from era to era, and each disc opens into its own card.
One idea: the arrow carries the reader through time while the cards hold what changed. Below, a band of three big numbers and a dark
closing bar. Takes 3 to 6 eras, 2 to 3 points in each card and 2 to 4 numbers."""
import os
import sys

sys.path[:0] = [os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "..", "tool", "kits")]
from av_models import *

CONTENT = {
    "title": "Paying in a shop has gone from counting coins to one short tap", "no": 9,
    "sub": "Each new way to pay took minutes off the queue and gave the shop more to keep in order",
    "source": "Payment times are from the call of the price to the receipt. Source: Shop survey, till records. Sample figures.",
    "eras": [("Before 1988", "coins", "Notes and Coins", "Every Till Was\na Small Bank", ["Staff counted change by hand, and staff checked the till twice a shift", "The owner took the money to the bank on foot at the end of the day"]),
             ("1988 to 1999", ("receipt", "pen-line"), "Paper Slips", "The First Cards\nWith a Signature", ["The card was pressed on a paper slip, and the buyer signed two copies", "Shops waited up to nine days for the money and paid a high fee for it"]),
             ("2000 to 2010", ("credit-card", "lock"), "Chip Cards", "A Code Takes the\nPlace of a Pen", ["A code of four numbers replaced the signature and cut false cards by most of their value", "The money reached the shop in two days"]),
             ("2011 to 2019", ("smartphone", "zap"), "Tap to Pay", "No Card Leaves\nthe Pocket", ["Phones and cards paid small sums with one tap and no code", "Market stalls could take cards for the first time, with a reader for $30"]),
             ("2020 onward", ("scan-face", "circle-check"), "Paid at the Door", "The Till Starts to\nDisappear", ["Shoppers scan goods as they walk and pay on the way out", "The shop has the money within ten seconds", "Staff move from the till to the shop floor"])],
    "band": ("The till is a small\npart of the visit\nin most shops now", [("2 sec", "Usual time to pay\nwith a phone"), ("83%", "Shop payments made\nwithout cash"), ("1 in 6", "Food shops with\nno staffed till")]),
    "close": ("target", "Each step took work away from the till. The shops that gained most were the ones that gave the free hours of their staff to the people on the shop floor.")}
ALT = dict(CONTENT, title="Four stages took food delivery from the phone to the app", sub="Each stage cut the time between the order and the door",
           source="Source: Trade press, own research. Sample figures.",
           eras=[("Before 2004", "phone", "Phone Orders", "One Kitchen, One\nDriver", ["Homes called one local kitchen and paid at the door", "Menus came on paper, so prices changed slowly", "Most kitchens served a few streets"]),
                 ("2004 to 2011", "monitor", "Web Orders", "Many Kitchens on\nOne Page", ["Web pages listed many kitchens in one place", "Kitchens still had to find and pay their own drivers", "Homes could compare prices for the first time"]),
                 ("2012 to 2019", "smartphone", "App Orders", "Shared Drivers\nand Live Maps", ["Apps added live maps, card payment and shared drivers", "Kitchens with no dining room opened in most large towns", "Trip times fell below 40 minutes"]),
                 ("2020 onward", "store", "Quick Stores", "Small Stores Inside\nthe City", ["Small stores close to homes cut the trip to 20 minutes", "Groceries and medicine now go through the same app", "Filling each trip is now the main task"])],
           band=("Quick stores are still\nnew outside the five\nlargest towns", [("1 in 4", "Homes that order food\nat least once a week"), ("20 min", "Usual trip time from\na quick store")]),
           close=("target", "Every stage moved the store closer to the home, and the next one is about filling each trip."))
STRESS = dict(CONTENT, title="Six eras with full cards still keep the arrow and the discs clear",
              eras=CONTENT["eras"][:4] + [("2020 to 2025", ("scan-face", "circle-check"), "Paid at the Door", "The Till Starts to\nDisappear", ["Shoppers scan goods as they walk and pay on the way out", "The shop has the money within ten seconds"]),
                                          ("2026 onward", ("refresh-cw", "calendar"), "Paid by the Month", "Food on a Fixed\nMonthly Plan", ["A home pays one sum a month and takes what it needs from the shelf", "A test runs in 40 shops"])])
NOTES = "3 to 6 eras: period, icon (or a pair), stage name, two line card head, 2 to 3 points of up to 90 letters. Band: three short lines, then 2 to 4 numbers of up to 7 letters. Closing line up to 170 letters."

HUES_ = ["grey", "blue", "teal", "violet", "amber", "navy"]                     # one hue for each era, the deck may pass its own as "hues"


def draw(s, c):
    linepage(s, c, c["no"])
    n = len(c["eras"])
    x0, x1, g = 42, 1329, 12.5
    w = (x1 - x0 - g * (n - 1)) / n
    X = [x0 + k * (w + g) + w / 2 for k in range(n)]
    y, r = 225, 57
    # the arrow: soft blocks fade in, then one tone after another
    a = X[0] - r + 6
    m = 7
    for k in range(m):
        box(s, 41 + (a - 41) * k / m, y - 9, 41 + (a - 41) * (k + 1) / m + .6, y + 10, fill=mix("FFFFFF", HUES[c.get("hues", HUES_)[0]][1], (k + .4) / m), name="Arrow start block")
    H = [HUES[q] for q in c.get("hues", HUES_)]
    run = ["74797F", "2F6FB3", "159083", "2F6FB3", "0B2A4A", "3E648C"]         # the arrow stays in cool tones that mix well, the discs carry the hues
    seg = [(run[k], run[k + 1]) for k in range(n - 1)]
    for k in range(n - 1):
        box(s, X[k], y - 9, X[k + 1], y + 10, fill=[(0, seg[k][0]), (22, seg[k][0]), (78, seg[k][1]), (100, seg[k][1])], ang=0, name="Arrow part")
        trail(s, (X[k] + X[k + 1]) / 2, y + .5)
    end = run[n - 1]
    pol(s, [(X[-1], y - 9), (1327, y - 9), (1327, y - 19), (1356, y + .5), (1327, y + 20), (1327, y + 10), (X[-1], y + 10)], fill=[(0, end), (100, "8DB4E8")], ang=0, name="Arrow end")
    hp = 14 if n < 6 else 13
    for k, (when, icn, stage, head, pts) in enumerate(c["eras"]):
        x = X[k]
        rich(s, x - w / 2, 136, x + w / 2, 163, when, 15.5 if n < 6 else 14.5, "33415A", align="c", anchor="m", font="Calibri", name="Era")
        shadow(circ(s, x, y, r + 1.5, fill="FFFFFF", name="Disc rim"), 5, 1.5, 90, 26, "2F5C97")
        circ(s, x, y, r - .5, fill=[(0, "F6F9FD"), (38, mix(H[k][3], H[k][2], .42)), (100, H[k][2])], ang=90, line=H[k][2], lw=2.25, name="Era disc")
        ring_icon(s, icn, x, y, 32, H[k][0], lw=1.6, weight=1.3)
        rich(s, x - w / 2 - 4, 285, x + w / 2 + 4, 311, stage, hp, "242C37", True, "c", "m", name="Stage name")
        pol(s, [(x - 6.5, 317), (x + 6.5, 317), (x, 326)], fill=DARK, name="Card pointer")
        a, b = x - w / 2, x + w / 2
        box(s, a, 327, b, 561, fill=mix(H[k][3], H[k][2], .12), name="Era card")
        rich(s, a + 8, 338, b - 8, 378, head, 12.5 if n < 6 else 12, H[k][0], True, "c", "m", gap=.95, name="Card head")
        ln(s, a + 19, 386, b - 19, 386, "3C4654", .9, dash="dash", name="Card rule")
        pt = 11.5 if n < 6 else 10.5
        marked(s, a + (19 if n < 6 else 12), 398, w - (34 if n < 6 else 22), pts, pt, "tri", H[k][0], step=6, gap=1.0, off=25 if n < 6 else 20, ink="2A313A", name="Card point")
    # number band
    head, nums = c["band"]
    box(s, 200, 569, 1329, 659, fill=[(0, "B9CFF0"), (55, "CDDDF5"), (85, "E3ECF9"), (100, "F4F7FC")], ang=0, name="Number band")
    pol(s, [(42, 569), (210, 569), (230, 614), (210, 659), (42, 659)], fill=[(0, NAVY), (100, "274466")], ang=0, name="Band head")
    rich(s, 50, 571, 214, 657, head, 12.5, WHITE, anchor="m", gap=.98, name="Band head text")
    m, a0 = len(nums), 236
    each = (1322 - a0) / m
    for k, (v, t) in enumerate(nums):
        vw = width(v, 25, True) * 105 + 6
        tw = max(width(q, 13, True) for q in t.split("\n")) * 105 + 6
        a = a0 + each * k + (each - vw - tw - 12) / 2
        rich(s, a, 592, a + vw, 637, v, 25, MID, True, "l", "m", name="Big number")
        rich(s, a + vw + 12, 590, a + vw + 12 + tw, 638, t, 13, "1B2430", True, "l", "m", gap=.96, name="Number label")
        if k:
            ln(s, a0 + each * k, 587, a0 + each * k, 642, WHITE, 1.75, dash="dash", name="Band divider")
    swoop(s, 671, 741, c["close"][1], c["close"][0], 14)


make("era_disc_chain", draw, [CONTENT, ALT, STRESS], os.path.dirname(os.path.abspath(__file__)), NOTES)
