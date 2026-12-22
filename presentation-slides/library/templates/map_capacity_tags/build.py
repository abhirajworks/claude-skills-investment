"""Map with capacity tags: a pale map in the middle with the hub countries lit, and a small two row table for each hub at the sides,
tied to its place by one thin elbow line. One idea: numbers stay out of the map but each one points to its own place.
Takes 4 to 8 hubs on any set of countries that the map data names, and a reading panel with 2 to 4 points on the right."""
import os
import sys

sys.path[:0] = [os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "..", "tool", "kits")]
from av_models import *

CONTENT = {
    "title": "Eye Clinic Network in Africa  |  (1/2)", "sub": "Clinics open today and clinics planned in seven countries", "no": 15,
    "source": "Note: Number of clinics, planned clinics are due to open by the end of 2027  |  Sources: (i) Clinic list, (ii) Site plans, (iii) Interviews with country managers. Sample figures.", "report": "Eye care  |  Report name",
    "map": AFRICA, "rows": ("Open", "Planned"),
    "hubs": [("Algeria", (2.4, 28.2), "42", "12", "l", 214), ("Ghana", (-1.2, 7.6), "36", "15", "l", 438), ("Nigeria", (7.6, 9.2), "128", "54", "l", 326), ("South Africa", (22.6, -31.0), "96", "20", "l", 598),
             ("Egypt", (30.2, 27.2), "74", "37", "r", 214), ("Kenya", (37.8, 0.6), "58", "26", "r", 436), ("Mozambique", (38.6, -15.2), "14", "9", "r", 632)],
    "lead": "448 clinics are open in seven countries, and four of these countries hold 79% of them",
    "head": "**Nigeria** and **South Africa** have the most clinics: each\nhas its own eye school and a health plan that pays",
    "points": [("**Nigeria:**", ["29% of the open clinics in the seven countries:", "- Two eye schools with 240 students a year", "- Low rents outside the two largest cities", "- Large employers pay for an eye test every second year, for staff and for their children", "Almost one in three of the planned clinics will open in Nigeria"], True),
               ("**South Africa** has the second largest group, helped by private health plans", ["Another 20 clinics are planned there", "Most of them go into shopping centres that are already open, so work can start early"], False),
               ("**Egypt** will grow by half, from 74 clinics to 111, more than any other large country", ["Two hospital groups have offered free rooms next to their own eye wards", "The first ten sites open in the spring, and the rest follow in groups of nine"], False)]}
ALT = dict(CONTENT, title="Eye Clinic Network in South America  |  (2/2)", map=SOUTH_AMERICA, no=16, lead="264 clinics are open in four countries, and 62% of them are in Brazil", sub="Clinics open today and clinics planned in four countries",
           hubs=[("Colombia", (-73.5, 4.0), "31", "12", "l", 214), ("Peru", (-75.0, -10.0), "22", "9", "l", 400), ("Brazil", (-48.0, -14.0), "164", "70", "r", 214), ("Argentina", (-64.0, -35.0), "47", "21", "r", 560)],
           head="**Brazil** has the most clinics: three eye schools\nand a public plan that pays for glasses", points=[("**Brazil:**", ["62% of the open clinics in the four countries:", "- Three eye schools with 410 students a year", "- Buses bring people in from small towns", "- The public plan pays for one pair of glasses a year", "Of the 112 planned clinics, 70 will open in Brazil"], True),
                   ("**Argentina** has the second largest group, most of it around the capital", ["Another 21 clinics are planned there", "Nine of them open in towns with no eye doctor"], False),
                   ("**Colombia** will grow from 31 clinics to 43 over the next two years", ["A national chain of chemists rents us the space", "Staff train in the capital for the first three months"], False)])
STRESS = dict(CONTENT, points=[("**Nigeria:**", ["13% of the open clinics in the eight countries:"] + CONTENT["points"][0][1][1:4] + ["The staff school in the north opens in the autumn"], True), CONTENT["points"][1], ("**Angola** has the most planned clinics of the eight countries, with 186 sites", CONTENT["points"][2][1], False)],
              title="Eight countries with long names keep their tags, lines and table rows apart", sub="Clinics open today and clinics planned in eight countries", lead="8,500 clinics are open in eight countries, and no country holds more than 14% of them",
              head="**Nigeria** and **South Africa** have large groups: each\nhas its own eye school and a health plan that pays",
              hubs=[(h[0], h[1], "1," + h[2].zfill(3), h[3], h[4], {438: 416, 326: 316}.get(h[5], h[5])) for h in CONTENT["hubs"]] + [("Angola", (17.6, -12.4), "1,052", "186", "l", 508)])
NOTES = "Pick any country names the map data holds and pass them as the map set. Each hub takes a name, a longitude and latitude, two values, a side (l or r) and the height of its line on the page grid (105 units to an inch, 100 apart), up to 5 on a side. Its country is lit when the hub has the same name. 2 to 4 reading points."


def draw(s, c):
    glowpage(s, c, c["no"])
    lit = {h[0] for h in c["hubs"]}
    at = country_map(s, c["map"], 244, 134, 694, 692, lit)
    # tags: a name on a line that runs to its place, with the two rows under the line. The line height is in the data
    for side in "lr":
        for name, geo, a, b, _, y in (h for h in c["hubs"] if h[4] == side):
            px, py = at(*geo)
            x0, x1 = (48, 238) if side == "l" else (646, 792)
            path(s, [(x0 if side == "l" else x1, y), (px, y), (px, py + (-5 if py > y else 5))], "3F454C", 1.4, name="Tag line")
            circ(s, px, py, 4.6, fill=WHITE, line="3A4A63", lw=2.4, name="Place pin")
            rich(s, x0, y - 27, x1, y - 3, name, 14, MID, True, side, "m", name="Hub name")
            for i, (t, v) in enumerate(zip(c["rows"], (a, b))):
                z = y + 4.5 + i * 22.5
                box(s, x0, z, x1, z + 20.5, fill="DCE1E8", name="Tag row")
                rich(s, x0 + 8, z, x0 + 90, z + 20.5, t, 12, INK, anchor="m", name="Tag row name")
                rich(s, x1 - (66 if side == "l" else 50), z, x1 - 6, z + 20.5, v, 12.5, INK, True, "c", "m", name="Tag value")
    ln(s, 810, 134, 810, 692, "A9AEB4", 1, name="Panel divider")
    # the reading panel
    x0, x1 = 855, 1334
    rich(s, x0, 134, x1, 180, c["lead"], 14.5, LEAD, True, anchor="m", gap=.95, name="Panel lead")
    box(s, x0, 186, x1, 238, fill=[(0, "123F7D"), (55, "2F6FB3"), (100, "6CA6E6")], ang=8, name="Panel head")
    rich(s, x0 + 11, 186, x1 - 8, 238, c["head"], 13, WHITE, anchor="m", gap=.97, name="Panel head text")
    pt, lh = 12, 12 * 1.2 * .96 * 105 / 72
    P = c["points"]

    def size(p):
        t, subs, numbered = p
        k = lines(t, pt, 397 * U)
        for q in subs:
            k += lines(q[2:], pt, 356 * U) if q.startswith("- ") else lines(q, pt, 377 * U)
        return k * lh
    room = 692 - 238
    need = [size(p) for p in P]
    air = min(46, (room - sum(need)) / len(P))
    if air < 14:
        WARN.append("FIT panel: the points need more height than the panel has")
    y = 238
    foot = 238 + sum(need) + air * len(P)
    box(s, x0, 238, x1, foot, fill=WHITE, alpha=72, line="8FAED2", lw=1.25, dash="dash", name="Panel frame")
    for i, (p, h) in enumerate(zip(P, need)):
        t, subs, numbered = p
        if i:
            ln(s, x0, y, x1, y, "8FAED2", 1.25, dash="dash", name="Panel rule")
        z = y + air / 2
        rich(s, x0 + 28, z, x0 + 50, z + 22, f"{i + 1}.", pt + .5, MID, True, gap=.96, name="Point number")
        k = lines(t, pt, 397 * U)
        rich(s, x0 + 54, z, x0 + 54 + 399, z + k * lh + 3, t, pt, INK, gap=.96, name="Point lead")
        z += k * lh
        num = 0
        for q in subs:
            down = q.startswith("- ")
            tx = x0 + (95 if down else 74)
            wd = 356 if down else 377
            k = lines(q[2:] if down else q, pt, wd * U)
            if down or not numbered:
                circ(s, tx - 14, z + lh * .55, 2.3, fill=LEAD, name="Point dot")
            else:
                num += 1
                rich(s, tx - 19, z, tx, z + 22, f"{num}.", pt, MID, gap=.96, name="Sub number")
            rich(s, tx, z, tx + wd + 2, z + k * lh + 3, q[2:] if down else q, pt, INK, gap=.96, name="Point words")
            z += k * lh
        y += h + air


make("map_capacity_tags", draw, [CONTENT, ALT, STRESS], os.path.dirname(os.path.abspath(__file__)), NOTES)
