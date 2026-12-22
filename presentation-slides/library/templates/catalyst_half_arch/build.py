"""Catalyst half arch: a half ring of coloured stones stands on a dark bar, and each stone points to its own card around it.
The one idea: the arch holds the drivers together as one structure, and card, stone and pointer share a tone, so the eye pairs
them without lines. Takes 3 to 5 stones, 2 to 4 points on a card."""
import os
import sys
sys.path[:0] = [os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "..", "tool", "kits")]
from av_slides import *

CONTENT = {
    "title": "Five changes could bring 5.4 million more tonnes onto the rivers", "sub": "Four changes add freight, and the crew school keeps 1.6 million tonnes that would be lost",
    "no": 31, "source": "", "centre": "Changes", "bar_icon": "ship",
    "bar": "None of the five needs a new river port. The locks, the boats and the quays are there today, so most of the work is about hours, prices and trust between shippers",
    "cards": [
        {"head": "Longer Lock Hours", "icon": "clock", "points": ["Locks close at eight in the evening", "Night crews cost Rs 40 Mn a year for the whole river", "Each boat could then make five trips in a week, where four is the limit today", "Adds 2.1 Mn tonnes"]},
        {"head": "One Price List", "icon": "receipt-text", "points": ["Eleven ports set their own fees at present", "A shared list would let shippers plan a full year", "Adds 1.3 Mn tonnes, most of it grain"]},
        {"head": "Shared Booking Page", "icon": "phone-app", "points": ["One page shows the free space on every boat", "Small shippers fill the last third of a load", "Two ports have used the page since last spring", "Adds 0.9 Mn tonnes"]},
        {"head": "New Crew School", "icon": "graduation-cap", "points": ["Half of the captains will retire within ten years", "A two year course takes sixty people", "Three shifts become possible on the long routes", "Keeps 1.6 Mn tonnes afloat"]},
        {"head": "Quiet Electric Boats", "icon": "battery-charging", "points": ["Towns ask for less noise after ten at night", "Twelve boats with batteries are on order, and the first of them sails in the spring", "Adds 1.1 Mn tonnes on the night routes"]},
    ]}
ALT = {
    "title": "Three changes decide how fast the library opens at night", "sub": "All three have started, and five branches already have quiet heating",
    "no": 12, "source": "Source: add source", "centre": "Changes", "bar_icon": "puzzle", "bar": "Any two of the three are enough to keep nine of the fourteen branches open until midnight",
    "cards": [
        {"head": "Doors With a Card", "icon": "door-open", "points": ["Readers let themselves in after eight", "One guard looks after three branches", "Cost falls by Rs 6 Mn a year"]},
        {"head": "Student Helpers", "icon": "graduation-cap", "points": ["Two students share each evening", "Ninety names are on the list", "Pay is the same as in the cafes"]},
        {"head": "Quiet Heating", "icon": "thermometer", "points": ["Old pipes knock after nine", "Work takes four weeks in each branch", "Five branches are finished"]}]}
STRESS = dict(CONTENT, title="Four changes with long supporting points show how much one page can carry", sub="The last card shows how a change without a number can stand next to the others", source="Source: add source. Add the basis of the estimate here", cards=[
        {"head": "Longer Hours at All Locks", "icon": "clock", "points": ["Locks close at eight in the evening on all but two routes", "Night crews cost Rs 40 Mn a year for the whole river", "Each boat could then make five trips in a week, where four is the limit today", "Adds 2.1 Mn tonnes"]},
        {"head": "One Price List", "icon": "receipt-text", "points": ["Eleven ports set their own fees at present", "A shared list would let shippers plan a full year ahead", "The two largest ports have agreed", "Adds 1.3 Mn tonnes, most of it grain"]},
        {"head": "Shared Booking Page", "icon": "phone-app", "points": ["One page shows the free space on every boat", "Small shippers fill the last third of a load", "Two ports have used the page since last spring, with good results", "Adds 0.9 Mn tonnes"]},
        {"head": "Quiet Electric Boats", "icon": "battery-charging", "points": ["Towns ask for less noise after ten at night", "Twelve boats with batteries are on order, and the first of them sails in the spring", "Crews need two days of training for them"]}],
    bar="None of the four needs a new river port. The locks, the boats and the quays are there today, so most of the work is about hours, prices and trust between shippers")

NOTES = ("Stones: 3 to 5. Points on a card: 2 to 4, up to about 75 letters each, 230 letters a card. The card grows upward from a fixed foot. "
         "Head: up to 28 letters. Bar: up to 2 lines.")

CX, CY, RO, RI = 700, 671, 298, 163
#        head, body tint
TONE = [("8FAED2", "DCE7F4"), (NAVY, "D0D5DC"), ("7F848B", "E9EAEC"), (STEEL, "C6D1DF"), (TEAL, "D3EBE8")]
PICK = {3: (0, 1, 4), 4: (0, 1, 3, 4), 5: (0, 1, 2, 3, 4)}
CW = 276
#        left edge and foot of each card
SPOT = {5: [(70, 647), (228, 383), (562, 340), (896, 383), (1054, 647)], 4: [(70, 622), (300, 352), (824, 352), (1054, 622)], 3: [(92, 560), (562, 340), (1032, 560)]}


def draw(s, c):
    g = Stage(s)
    page_rule(g, c, c["no"])
    C = c["cards"]
    n = len(C)
    st = 180 / n
    for i, q in enumerate(C):
        head, body = TONE[PICK[n][i]]
        a0, a1 = 180 + i * st, 180 + (i + 1) * st
        g.poly(arc(CX, CY, RO, a0, a1, 24) + arc(CX, CY, RI, a1, a0, 18), fill=head, name=f"Stone {i + 1}")
    need = [g.height("\n".join("- " + p for p in q["points"]), 11, CW - 46, 1.0, 1.5, 19) for q in C]
    for i, q in enumerate(C):
        head, body = TONE[PICK[n][i]]
        t = math.radians(180 + (i + .5) * st)
        rm = (RO + RI) / 2
        x, y = CX + rm * math.cos(t), CY + rm * math.sin(t)
        g.disc(x, y, 33, line=WHITE, lw=1.6, name="Stone ring")
        z = 42 if q["icon"] in COMBO else 47
        g.icon(q["icon"], x - z / 2, y - z / 2, z, WHITE, 1.45)
        cx, foot = SPOT[n][i]
        h = max(need[i], need[n - 1 - i])                 # a mirror pair shares one height
        top = foot - h - 57
        if top < 126:
            WARN.append(f"FIT card '{q['head']}': {126 - top:.0f} too tall")
        # the pointer stands halfway between the stone and the nearest point of its card, and aims at it
        px, py = CX + RO * math.cos(t), CY + RO * math.sin(t)
        nx, ny = min(max(px, cx), cx + CW), min(max(py, top), foot)
        g.tri((px + nx) / 2, (py + ny) / 2, 8.5, math.degrees(math.atan2(ny - py, nx - px)), "2C3A4C", long=True)
        g.rect(cx, top, CW, foot - top, fill=body, name="Card")
        g.rect(cx, top, CW, 33, fill=head, name="Card head")
        g.text(cx + 6, top, CW - 12, 32, q["head"], 13.5, WHITE, True, "c", "m", name="Card head words")
        g.text(cx + 26, top + 37, CW - 46, foot - top - 41, "\n".join("- " + p for p in q["points"]), 11, "2A3038", mark="\u2022", ind=19, after=1.5, anchor="m", name="Card points")
    g.text(CX - 130, CY - 72, 260, 44, c["centre"], 21, NAVY, True, "c", "m", name="Arch word")
    # the bar: its right end is cut by a slow curve
    pts = [(45, 671), (1327, 671)] + [(1327 - 96 * t, 671 + 70 * (3 * t * t - 2 * t ** 3)) for t in [i / 16 for i in range(1, 17)]] + [(45, 741)]
    g.poly(pts, fill=NAVY, name="Closing bar")
    g.disc(96.5, 705.5, 25, line=SKY, lw=1.4, name="Bar ring")
    g.icon(c["bar_icon"], 81, 690, 31, SKY, 1.2)
    g.line(147.5, 684, 147.5, 731, MID, 1.25, name="Bar rule")
    g.text(168, 675, 1030, 62, c["bar"], 14, WHITE, anchor="m", name="Bar words")


make("catalyst_half_arch", draw, [CONTENT, ALT, STRESS], os.path.dirname(os.path.abspath(__file__)), NOTES)
