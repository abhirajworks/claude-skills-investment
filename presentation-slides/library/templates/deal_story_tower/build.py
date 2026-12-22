"""Deal story with a glass tower: the company and the deal on top, three investment rounds side by side below, and a glass tower on the
right that holds what the company is today. One idea: read left to right through the rounds, then up the tower.
Takes 2 to 4 rounds and 4 to 6 tower facts."""
import os
import sys

sys.path[:0] = [os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "..", "tool", "kits")]
from av_models import *

CONTENT = {
    "title": "Deal case study  |", "plate": "Operator A", "sub": "Three rounds of money took a family boat yard to 22 marinas", "no": 28,
    "source": "Sources: (i) Company website, (ii) Public reports, (iii) Deal review  |  (1) The year of the sale, (2) Multiple of yearly EBITDA before the sale, (3) Berths in use and planned at that time, (4) As of Dec 2025",
    "report": "Marinas  |  Report name",
    "about": ("Business overview", ["Started in 2009 by a family of boat builders", "Runs marinas with berths, fuel, repair yards and winter storage on five coasts of the country",
                                    "Opened its first floating dock on the west coast in 2013"]),
    "deal": ("The sale  |  Funds E and F take over Operator A", ["The $520m sale was the largest marina deal of the year in the region",
                                                                   "Lenders put in $110m, and the two funds paid $410m for all of the shares"]),
    "rounds": [
        dict(name="Mar 2014: The First Round", text="Bought two old harbours in the west and rebuilt them with 600 and 300 berths", bids=[(["Fund A", "Fund B"], None)],
             beside="Invested $18m at an equity value of $12m before the round", stats=[("$30m", "Equity value\nafter the round"), ("60%", "Total\nstake bought")],
             result="Both harbours were full by the second summer, with 140 boats on a waiting list", size="900 berths^^[3]^^", places=["W"]),
        dict(name="Sep 2018: Funds C and D Join", text="Operator A added a repair yard at each site and moved into the north and the south", bids=[(["Fund C", "Fund D"], "(Chosen buyers)"), (["Fund G", "Fund H"], "(Other bidders)")],
             stats=[("$95m", "Implied\nequity value"), ("72%", "Total\nstake bought")], result="The number of berths grew 2.9 times between the first two rounds", size="2,600 berths^^[3]^^", places=["W", "N", "S"]),
        dict(name="Jun 2023: Sale of the Whole Group^^[1]^^", text="The owners asked five buyers for a price in the spring and chose within ten weeks", bids=[(["Fund E", "Fund F"], "(Chosen buyers)"), (["Fund J", "Fund K"], "(Other bidders)")],
             stats=[("$410m", "Implied\nequity value"), ("100%", "Total\nstake bought")], tiles=[("14x", "(EV/EBITDA^^(2)^^)"), ("5,200", "(In use)"), ("3,100", "(Planned)")], size="8,300 berths^^[3]^^", places=["W", "N", "S", "E", "C"])],
    "today": ("Operator A Today^^[4]^^", [("5,600 berths", "In use across\n22 marinas"), ("2,700 berths", "Under build\nand planned"), ("5 coasts", "No site is over a\nday's sail from the next"),
                                          ((("Operator A", 3), ("Operator B", 4)), "[[$40m venture]] with\nOperator B to build\nthree repair docks"), ("New country", "Bought Operator C"), ("Bond sale", "Raised $120m\nfor new docks")])}
ALT = dict(CONTENT, sub="Two rounds took the business from one coast to five", rounds=[dict(CONTENT["rounds"][0], text="Bought two old harbours in the west and rebuilt both of them", beside="Invested $18m on top of $12m of equity", result="Both harbours were full by the second summer"),
                                                                                                    dict(CONTENT["rounds"][2], text="The owners asked five buyers for a price and chose in ten weeks")],
           source="Sources: (i) Company website, (ii) Public reports, (iii) Deal review  |  (1) The year of the sale, (2) Multiple of yearly EBITDA before the sale, (3) Berths in use and planned at that time. Tower numbers are as of Dec 2025",
           today=("Operator A Today", [CONTENT["today"][1][0], CONTENT["today"][1][2], CONTENT["today"][1][4], CONTENT["today"][1][5]]))
STRESS = dict(CONTENT, sub="Four rounds with long words keep their columns, their dashed frames and the tower clear",
              rounds=[dict(r, name=n, text=w[0], beside=w[1], result=w[2], tiles=[(v, t) for (v, _), t in zip(r.get("tiles", []), ("(Multiple^^(2)^^)", "(In use)", "(Planned)"))]) for r, n, w in zip([CONTENT["rounds"][0], CONTENT["rounds"][1], dict(CONTENT["rounds"][1], bids=[(["Fund L", "Fund M"], None)], stats=[("$190m", "Implied\nequity value"), ("65%", "Total\nstake bought")], size="4,100 berths^^[3]^^", places=["W", "N", "S", "E"]), CONTENT["rounds"][2]],
                                                      ("Mar 2014: First Round", "Sep 2018: Second Round", "May 2021: Third Round", "Jun 2023: Final Sale^^[1]^^"),
                                                     (("Bought two old harbours in the west and rebuilt them", "Put $18m of new money into the firm", "Both harbours were full by the second summer"),
                                                      ("Added two repair yards and moved into the north and south", "Paid $68m for 72% of the shares", "Berths grew 2.9 times between the first two rounds"),
                                                      ("Built four floating docks in the east for sailing boats", "Paid $124m for 65% of the shares", "Berths rose from 2,600 to 4,100 in under three years"),
                                                      ("The owners asked five buyers for a price in the spring", "Paid $410m for all of the shares", "")))])
NOTES = "2 to 4 rounds. A round shows one bidder box with a line beside it, or two bidder boxes. Its result is one sentence or up to three small tiles. Place codes are 1 or 2 letters. 4 to 6 tower facts, up to 22 letters a line, one of them may show two marks. With four rounds the money beside the bidders must fit the stake and the equity value, and keep the result and the point under 60 letters, and tile notes under 10."


def glass_tower(s, x0, y0, x1, y1, n):
    """A tower of n glass blocks with a white reading panel in its face. Returns the panel box."""
    foot, top = y1 - 37, y0 + 21
    # base: a recessed step, then a slab with a lit top face and a front face
    pol(s, [(x0 + 20, foot - 2), (x1 - 20, foot - 2), (x1 - 20, foot + 7), (x0 + 20, foot + 7)], fill=[(0, "7FAEEB"), (20, "B4D0F5"), (50, "CFE1FA"), (80, "B4D0F5"), (100, "7FAEEB")], ang=0, name="Base step")
    pol(s, [(x0 + 17, foot + 6), (x1 - 17, foot + 6), (x1 - 11, foot + 16), (x0 + 11, foot + 16)], fill=[(0, "A9C9F5"), (50, "F1F7FE"), (100, "A9C9F5")], ang=0, name="Base top")
    pol(s, [(x0 + 11, foot + 16), (x1 - 11, foot + 16), (x1 - 12, y1), (x0 + 12, y1)], fill=[(0, "D3E4FB"), (60, "C3DAF9"), (100, "9FC3F3")], ang=90, name="Base front")
    ln(s, x0 + 11, foot + 16, x1 - 11, foot + 16, "FFFFFF", 1.25, name="Base light")
    # roof
    pol(s, [(x0 + 8, y0), (x1 - 8, y0), (x1, top), (x0, top)], fill=[(0, "86B3EE"), (9, "D5E5FB"), (50, "EDF4FE"), (91, "D5E5FB"), (100, "86B3EE")], ang=0, name="Tower roof")
    pol(s, [(x0 + 24, y0 + 2), (x1 - 24, y0 + 2), (x1 - 19, top), (x0 + 19, top)], fill=[(0, "D6E6FB"), (55, "F6FAFF"), (100, "C2DAF8")], ang=90, name="Tower roof pane")
    ln(s, x0 + 8, y0, x1 - 8, y0, "FFFFFF", 1.0, alpha=80, name="Roof light")
    h = (foot - top) / n
    half = [(0, "7DAEF0"), (3, "A8CAF6"), (5.5, "DCE9FC"), (9.5, "E7F0FD"), (14, "D9E7FC"), (30, "E6EFFD"), (50, "ECF3FE")]
    glass = half + [(100 - p, q) for p, q in reversed(half[:-1])]
    for k in range(n):
        a, b = top + k * h, top + (k + 1) * h
        cut = [(x0 + 3, a), (x1 - 3, a), (x1, a + 5), (x1, b - 5), (x1 - 3, b), (x0 + 3, b), (x0, b - 5), (x0, a + 5)]
        pol(s, cut, fill=glass, ang=0, name="Glass block")
        for sx, d in ((x0, 1), (x1, -1)):             # a soft outer edge, a pale inner wall and a shade that gathers at the foot
            pol(s, [(sx, a + 5), (sx + d * 6, a + 8), (sx + d * 6, b - 8), (sx, b - 5)], fill=[(0, "BBD6F9", 70), (60, "6BA2EC", 75), (100, "8FBAF2", 85)], ang=90, name="Glass edge")
            pol(s, [(sx + d * 6, a + 8), (sx + d * 19, a + 3), (sx + d * 19, a + 15), (sx + d * 6, a + 20)], fill=[(0, "FFFFFF", 85), (100, "FFFFFF", 0)], ang=90, name="Glass light")
            pol(s, [(sx + d * 6, b - 24), (sx + d * 19, b - 24), (sx + d * 19, b - 3), (sx + d * 6, b - 8)], fill=[(0, "8DB7F0", 0), (100, "86B3EE", 78)], ang=90, name="Glass foot shade")
    for k in range(1, n):                             # bright seams between the blocks
        y = top + k * h
        ln(s, x0 + 4, y + 1.6, x1 - 4, y + 1.6, "9CC2F4", .9, name="Block seam shade")
        ln(s, x0 + 3, y, x1 - 3, y, "FFFFFF", 1.75, name="Block seam")
    p0, p1, q0, q1 = x0 + 19, x1 - 19, top + 3, foot - 5
    box(s, p0, q0, p1, q1, fill=[(0, "C9DEFA"), (3.5, "E6F0FD"), (8, "FFFFFF"), (92, "FFFFFF"), (96.5, "E6F0FD"), (100, "C9DEFA")], ang=0, name="Tower panel")
    box(s, p0, q0, p1, q0 + 11, fill=[(0, "6A9FE8"), (100, "A9C9F5")], ang=90, name="Panel head light")
    box(s, p0, q1 - 8, p1, q1, fill=[(0, "BFD9F8"), (100, "6EA3EA")], ang=90, name="Panel foot light")
    return p0 + 14, q0 + 11, p1 - 14, q1 - 8


def brace(s, x0, x1, y, color):
    m, r = (x0 + x1) / 2, 9
    path(s, [(x0, y)] + arc(x0 + r, y + 1, r, 180, 90, 6) + [(m - 7, y + 10)], color, 1.1, dash="dash", name="Brace")
    path(s, [(x1, y)] + arc(x1 - r, y + 1, r, 0, 90, 6) + [(m + 7, y + 10)], color, 1.1, dash="dash", name="Brace")
    path(s, [(m - 7, y + 10), (m - 3, y + 12), (m, y + 19), (m + 3, y + 12), (m + 7, y + 10)], color, 1.1, name="Brace tip")


def draw(s, c):
    glowpage(s, c, c["no"])
    tx = 38 + width(c["title"], 26) * 105 + 14
    m = mark(s, 0, 0, c["plate"], 3, 40, 24)          # sits right after the title
    dx = Inches((tx + (40 + 5 + width(c["plate"], 24, True) * 105 + 3) / 2) * U)
    grp = [x for x in s.shapes if x.name.startswith(("Name plate", "Logo"))]
    for x in grp:
        x.left += dx
        x.top += Inches(48 * U)
    del m
    head = lambda x0, x1, t: (rich(s, x0, 127, x1, 153, t, 14, LEAD, True, anchor="m", name="Section head"), ln(s, x0, 158, x1, 158, "6C7178", 1.1, name="Section rule"))  # noqa: E731
    head(38, 475, c["about"][0])
    head(494, 1128, c["deal"][0])
    rich(s, 38, 167, 478, 258, "\n".join(c["about"][1]), 11.5, INK, bullet="\u2022", after=5, ind=.11, name="Overview points")
    n = len(c["deal"][1])
    for k, t in enumerate(c["deal"][1]):
        y = 183.5 + k * (52 if n < 3 else 36)
        box(s, 529, y - 18, 1128, y + 18, fill=[(0, "D0DFF5"), (100, "E3ECFA")], ang=0, name="Deal point")
        circ(s, 510, y, 16, fill=[(0, "123F7D"), (100, "5E9BE4")], ang=0, name="Deal number disc")
        rich(s, 494, y - 14, 526, y + 14, str(k + 1), 13, WHITE, True, "c", "m", name="Deal number")
        rich(s, 540, y - 16, 1124, y + 16, t, 12, INK, anchor="m", name="Deal point words")
    # the rounds
    R_ = c["rounds"]
    n = len(R_)
    gap = 19
    w = (1130 - 38 - gap * (n - 1)) / n
    for k, r in enumerate(R_):
        x0 = 38 + k * (w + gap)
        x1, mid = x0 + w - (12 if k < n - 1 else 0), x0 + (w - 12) / 2
        fs = 11.5 if n < 4 else 10.5
        rich(s, x0, 275, x1, 300, r["name"], 15 if n < 4 else 13, MID, True, "c", "m", name="Round name")
        ln(s, x0, 302, x1 + (12 if k < n - 1 else 0), 302, "B4B7BB", 1, name="Round rule")
        rich(s, x0 + 1, 309, x1, 358, r["text"], fs, INK, bullet="\u2022", ind=.11, gap=.95, name="Round words")
        lk = 19 if n < 4 else 15
        pz = 10.5 if n < 4 else 9.5
        if r.get("beside"):
            z = x0 + (106 if n < 4 else 84)
            box(s, z, 366, x1, 415, line="8FAED2", lw=1.1, dash="dash", name="Round terms frame")
            box(s, x0, 366, z, 415, line=MID, lw=1.25, dash="dash", name="Bidder frame")
            for j, q in enumerate(r["bids"][0][0]):
                mark(s, (x0 + z) / 2, 379 + j * 23, q, k * 2 + j, lk, pz)
            rich(s, z + 6, 366, x1 - 4, 415, r["beside"], fs, INK, align="c", anchor="m", gap=.95, name="Round terms")
        else:
            bw = (x1 - x0 - 16) / len(r["bids"])
            for j, (names, cap) in enumerate(r["bids"]):
                a = x0 + 2 + j * (bw + 12)
                box(s, a, 364, a + bw, 418, line=MID, lw=1.25, dash="dash", name="Bidder frame")
                for i, q in enumerate(names):
                    if n < 4:
                        mark(s, a + bw * (.5 + i) / len(names), 379, q, k * 3 + j * 2 + i + 1, 17, 10)
                if n >= 4:
                    mark(s, a + bw / 2, 379, names[0], k * 3 + j + 1, 14, 9.5)
                rich(s, a, 394, a + bw, 415, cap, 11 if n < 4 else 9.5, INK, align="c", anchor="m", name="Bidder note")
        for j, (v, t) in enumerate(r["stats"]):
            q = x0 + (x1 - x0) * (.29 if j == 0 else .71)
            rich(s, q - 75, 428, q + 75, 454, v, 16, MID, True, "c", "m", name="Round value")
            rich(s, q - 75, 455, q + 75, 490, t, 11, INK, align="c", gap=.95, name="Round value name")
        brace(s, x0 + 1, x1, 488, LEAD)
        if r.get("tiles"):
            tw = (x1 - x0 - 26) / len(r["tiles"])
            for j, (v, t) in enumerate(r["tiles"]):
                a = x0 + 1 + j * (tw + 12)
                box(s, a, 526, a + tw, 573, fill=[(0, "D0DFF5"), (100, "E3ECFA")], ang=0, name="Result tile")
                rich(s, a, 530, a + tw, 551, v, 13 if n < 4 else 12, INK, True, "c", "m", name="Result value")
                rich(s, a, 550, a + tw, 570, t, 10.5 if n < 4 else 9.5, INK, align="c", anchor="m", italic=True, name="Result name")
        else:
            box(s, x0 + 1, 526, x1, 573, fill=[(0, "D0DFF5"), (100, "E3ECFA")], ang=0, name="Result bar")
            rich(s, x0 + 10, 526, x1 - 6, 573, r["result"], 12 if n < 4 else 10.5, INK, anchor="m", gap=.95, name="Result words")
        rich(s, x0, 601, x1, 627, r["size"], 16, LEAD, True, "c", "m", name="Round size")
        a, b = mid - (131 if n < 4 else 108), mid + (131 if n < 4 else 108)
        rbox(s, a, 630, b, 671, 4, fill="FFFFFF", alpha=70, line=MID, lw=1.25, name="Places frame")
        P = r["places"]
        sp = min(42, (b - a - 20) / len(P))
        for j, q in enumerate(P):
            px = mid + (j - (len(P) - 1) / 2) * sp
            f = [("123F7D", "3E7CC4"), ("3E648C", "7D9DC0"), ("2F6FB3", "7FB0E6"), ("4A5565", "8A95A5"), ("0B2A4A", "2B5C92")]["NSEWC".find(q[0]) % 5]
            shadow(circ(s, px, 650.5, 15, fill=[(0, f[1]), (100, f[0])], ang=60, line=WHITE, lw=1, name="Place disc"), 3, 1.2, 90, 32)
            rich(s, px - 15, 636, px + 15, 665, q, 11.5, WHITE, True, "c", "m", name="Place code")
        if k < n - 1:
            z = x0 + w + gap / 2 - 9
            ln(s, z, 306, z, 697, "A9AEB4", 1, dash="dash", name="Round divider")
            pol(s, [(z, 588), (z + 20, 636), (z, 684)], fill=[(0, MID, 0), (30, MID, 14), (100, "1C4C8C", 100)], ang=0, name="Round pointer")
    # today
    ln(s, 1142, 135, 1142, 654, "A9AEB4", 1, dash="dash", name="Today divider")
    rich(s, 1151, 127, 1360, 153, c["today"][0], 14, LEAD, True, "c", "m", name="Section head")
    ln(s, 1151, 158, 1360, 158, "6C7178", 1.1, name="Section rule")
    x0, y0, x1, y1 = glass_tower(s, 1150, 166, 1356, 703, 7)
    F = c["today"][1]
    need = [(26 if isinstance(v, str) else 27) + 17.6 * (t.count("\n") + 1) for v, t in F]
    air = (y1 - y0 - sum(need)) / len(F)
    y = y0
    for k, ((v, t), h) in enumerate(zip(F, need)):
        a = y + air / 2
        if k:
            ln(s, x0 + 4, y, x1 - 4, y, MID, 1.25, name="Fact rule")
        if isinstance(v, str):
            rich(s, x0 - 8, a - 1, x1 + 8, a + 24, v, 15.5, MID, True, "c", "m", name="Fact value")
        else:
            m = (x0 + x1) / 2
            mark(s, m - 40, a + 12, v[0][0], v[0][1], 28, only=True, room=(54, 27))
            ic(s, "handshake", m, a + 12, 24, CHAR, 1.4)
            mark(s, m + 40, a + 12, v[1][0], v[1][1], 28, only=True, room=(54, 27))
        rich(s, x0 - 8, a + (24 if isinstance(v, str) else 27), x1 + 8, a + h + 8, t, 10.5, INK, align="c", gap=.96, name="Fact words")
        y += h + air


make("deal_story_tower", draw, [CONTENT, ALT, STRESS], os.path.dirname(os.path.abspath(__file__)), NOTES)
