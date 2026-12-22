"""Split ring with callouts: one ring cut into equal parts, a number pin in the middle of each part, and a thin line from each pin
to its words at the side. One idea: the ring says 'these parts make one whole', the words stay out of its way.
Takes 6, 8 or 10 parts, half on each side."""
import os
import sys

sys.path[:0] = [os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "..", "tool", "kits")]
from av_models import *

# our own mark: a house with a chimney, two windows, a door and the ground under it, in a 24 by 24 grid
SHIP = [[(1.6, 14.4), (22.4, 14.4), (19.4, 20.2), (4.6, 20.2), (1.6, 14.4)], [(5.2, 14.4), (5.2, 10.4), (10.4, 10.4), (10.4, 14.4)], [(7.8, 10.4), (7.8, 14.4)], [(5.2, 10.4), (5.2, 6.4), (10.4, 6.4), (10.4, 10.4)], [(7.8, 6.4), (7.8, 10.4)],
        [(10.4, 9.0), (13.4, 9.0), (13.4, 14.4)], [(15.0, 14.4), (15.0, 5.4), (20.0, 5.4), (20.0, 14.4)], [(15.0, 8.4), (20.0, 8.4)], [(16.6, 11.4), (18.4, 11.4)], [(17.5, 5.4), (17.5, 2.4), (19.4, 2.4)],
        [(1.4, 22.6)] + [(1.4 + 21.2 * i / 48, 22.6 - .75 * math.sin(i / 48 * 8 * math.pi)) for i in range(1, 49)]]
CONTENT = {
    "title": "What a harbour does for every ship that calls", "sub": "Eight services turn one port visit into income for the port company", "icon": "anchor", "no": 86,
    "source": "Source: Port tariff book, visit records", "report": "Report name  |  Month Year", "mark": SHIP,
    "left": [("Pilot service", "A local captain boards each large ship out at sea and steers it through the narrow channel to its quay wall"),
             ("Crane work", "Four cranes lift containers on and off by day and by night, at about 30 moves in an hour"),
             ("Yard storage", "Containers wait in a guarded yard for up to five days free of charge. After that, the owner pays by the day"),
             ("Ship repair", "Welding, painting and engine work in the dry dock, with spare parts kept in a large store beside the gate")],
    "right": [("Tug boats", "Two tugs push and pull the ship while it turns inside the harbour"), ("Fuel and water", "Ships take on fuel, drinking water and food while the cranes work"),
              ("Customs desk", "Papers are checked on site, so most cargo leaves within a day"), ("Rail and road", "Six trains a day and a new truck gate link the port to inland towns")]}
ALT = dict(CONTENT, title="Six parts make up the training service", sub="Each part can be sold alone or as one contract", icon="graduation-cap", mark="graduation-cap", source="Source: Course list, own records",
           left=[("Entry tests", "A short test on the first day that places each learner in the right group and shows what they know already"),
                 ("Class teaching", "Small classes led by a trained teacher, with set lesson plans and one review each week"),
                 ("Practice work", "Paid work days at a partner firm, where learners use the new skills under a named guide")],
           right=[("Online study", "Short films and quizzes to watch at home between the class days"), ("Exams", "A final exam that leads to a known industry certificate"), ("Job support", "Help with forms and interviews in the six months after the course")])
STRESS = dict(CONTENT, title="Ten parts with long words still leave clear air round the ring", sub="Ten services turn one port visit into income for the port company",
              left=[(h, t) for h, (_, t) in zip(("Pilot and channel service", "Crane and hatch work", "Yard storage and weighing", "Ship repair and dry dock"), CONTENT["left"])] + [("Waste and ballast water", "Used oil, waste and ballast water are pumped into tanks on land, cleaned and tested before they leave the port")],
              right=[(h, t) for h, (_, t) in zip(("Tug boats and mooring", "Fuel, water and food", "Customs and health desk", "Rail, road and barges"), CONTENT["right"])] + [("Crew services", "A bus to town, a clinic and a rest house for up to 80 crew members")])
NOTES = "3 to 5 parts on each side. Heads up to 28 letters. Words up to 105 letters on the left and 75 on the right. The middle mark is one icon name."

CX, CY, RO, RI, PR = 744, 393.5, 182, 169, 175.5


def draw(s, c):
    tabpage(s, c, c["icon"], c["no"])
    open_panel(s, 139 * U, 138 * U, 1199 * U, 589 * U, color="BFC2C6", lw=2.25, r=36 * U)
    n = len(c["left"])
    step = 180 / n
    tones_l = ["12375F", "1E4F87", "8FAED2", "2F6FB3", "0B2A4A"]
    tones_r = ["8FB1D8", "6E99CB", "5287C2", "3A76B8", "2F6FB3"]
    if n == 5:
        tones_l = ["12375F", "1E4F87", "8FAED2", "4F86C1", "2F6FB3"]
    for k in range(n):
        for side in (0, 1):
            a0 = -90 - (k + 1) * step if side == 0 else -90 + k * step
            a, b = a0 + .8, a0 + step - .8
            f = (tones_l if side == 0 else tones_r)[k]
            pol(s, arc(CX, CY, RO, a, b, 24) + arc(CX, CY, RI, b, a, 24), fill=[(0, f), (100, tint(f, .10))], ang=45, name="Ring part")
    ring = circ(s, CX, CY, 115.5, line=MID, lw=12.5 * U * 72, name="Inner ring")
    fade_line(ring, [(0, "C9DAEE"), (50, "A3C0E1"), (100, "6E9ACD")], 315)
    fade_icon(s, c["mark"], CX, CY, 168, "C0D4EB", "6592C8", 5.0)
    # rows of words: even spread, the outer two reach their pins over a round corner
    ys = [184 + 419 * k / (n - 1) for k in range(n)]
    num = 1
    for side, items in enumerate((c["left"], c["right"])):
        for k, (head, body) in enumerate(items):
            ang = -90 - (k + .5) * step if side == 0 else -90 + (k + .5) * step
            px, py = CX + PR * math.cos(math.radians(ang)), CY + PR * math.sin(math.radians(ang))
            y = ys[k] if k in (0, n - 1) else py
            x = 212 if side == 0 else 1087
            hw = width(head, 12.5, True) * 105
            a = x + hw + 9 if side == 0 else 1078
            if k in (0, n - 1):
                q = 1 if k == 0 else -1
                r = 17
                cx_ = px - r if side == 0 else px + r
                turn = arc(cx_, y + q * r, r, -90 * q, 0 if side == 0 else -180 * q, 10)
                pts = [(a, y)] + turn + [(px, py - q * 13)]
            else:
                pts = [(a, y), (px - 13 if side == 0 else px + 13, y)]
            path(s, pts, "7FA3CF", 1.25, name="Callout line")
            pin(s, px, py, 11.5, num, fill="8FB1D8", color="0B1B2E", pt=12.5, ring=2.5)
            rich(s, x, y - 11, x + max(hw + 6, 160), y + 11, head, 12.5, "0D1116", True, anchor="m", name="Part name")
            wide = 350 if k in (0, n - 1) else 334
            rich(s, x, y + 9, x + wide if side == 0 else 1330, y + 74, body, 12, INK, gap=.98, name="Part words")
            num += 1


make("split_ring_callouts", draw, [CONTENT, ALT, STRESS], os.path.dirname(os.path.abspath(__file__)), NOTES)
