"""Half circle hub list: a half disc on the left edge, an arc round it, and thin lines that lead from the arc to icon tiles and wide cards.
The one idea: every card belongs to the same centre, so the eye reads a list as parts of one thing. Two tints take turns so long
lines stay apart. Takes 3 to 6 rows, each with one main sentence and up to one second line."""
import os
import sys
sys.path[:0] = [os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "..", "tool", "kits")]
from av_slides import *

R_ = lambda a, b, text, more="": {"icon": (a, b), "text": text, "more": more}  # noqa: E731
CONTENT = {
    "title": "Street trees are moving from a decoration to a fixed line in the budget", "no": 25, "source": "", "hub": "",
    "rows": [R_("sprout", "circle-check", "Trees were once a decoration that came last. Towns now draw them on the plan before the pipes and the lamps"),
             R_("chart-column-increasing", "trending-up", "A town that plants 3,000 trees a year from 2026 will have 15,000 more by the end of 2030. At one tree for every six metres, that shades about 90 km of street"),
             R_("chart-spline", "percent", "Shops on shaded streets see longer visits in the hot months, since people walk slowly there and stop at more windows on the way",
                "Rents on the same streets have also held up better in weak years"),
             R_("scale", "file-check", "Poor soil, road salt and dry springs kill one young tree in four. Watering for the first two summers is the cheapest way to save the money already spent on planting"),
             R_("wallet", "circle-check", "Trees will soon be a fixed line in the road budget, at about one rupee in every twenty",
                "Most of that money should go below the ground, to wider pits, better soil and tanks that catch the rain, and the rest to the old trees that already stand there")]}
ALT = {"title": "Four habits separate the best local teams from the rest", "no": 12, "source": "Source: add source", "hub": "",
       "rows": [R_("clipboard-check", "clock", "The plan for the week is agreed on Monday morning and is not changed before Friday", "Only a safety matter can move a job"),
                R_("users-round", "star", "Each new person works beside a senior person for the first six weeks, on real jobs and with real customers"),
                R_("message-circle", "check", "Every customer gets a call within two days of the work, and each fault is closed within a week", "Calls are made by the person who did the job"),
                R_("chart-pie", "coins", "Teams see their own cost and margin each month, so they can fix a problem while it is still small")]}
STRESS = dict(CONTENT, title="Six rows with long words test how much this page can hold in practice", rows=CONTENT["rows"] + [
    R_("house", "wrench", "Old trees are worth the same care as new ones, because one grown tree gives as much shade as sixty young ones do", "Each one needs a check every second year")])

NOTES = ("Rows: 3 to 6. Text: one sentence of up to 165 letters. more: a second level line of up to 160 letters, best on no more than half of the rows. "
         "icon: a main icon and a small lit one.")

TINT = [("BFD5EE", "Card"), ("B9E1DB", "Card")]


def draw(s, c):
    g = Stage(s)
    page_plain(g, c, c["no"])
    R = c["rows"]
    n = len(R)
    cy = 443.5
    pitch = {3: 190, 4: 156, 5: 125, 6: 103}[n]
    tz = min(106, pitch - 14)
    ch = min(95, pitch - 12)
    Y = [cy + (i - (n - 1) / 2) * pitch for i in range(n)]
    f = g.poly([(55, cy - 134.5)] + [(55 + 142 * math.cos(math.radians(a)), cy + 134.5 * math.sin(math.radians(a))) for a in range(-90, 91, 5)] + [(55, cy + 134.5)],
               fill=[(0, "B7D0EC"), (45, "D6E2F0"), (100, "ECEEF1")], ang=90, name="Hub half disc")
    f.name = "Hub half disc"
    if c.get("hub"):
        g.text(62, cy - 50, 118, 100, c["hub"], 15, NAVY, True, "l", "m", name="Hub words")
    g.poly([(55 + 190 * math.cos(math.radians(a)), cy + 181.5 * math.sin(math.radians(a))) for a in range(-90, 91, 3)], close=False, line="3D5068", lw=1.5, name="Hub arc")
    A = {3: (-52, 0, 52), 4: (-59, -20, 20, 59), 5: (-61, -27, 0, 27, 61), 6: (-64, -37, -12, 12, 37, 64)}[n]
    for y, a in zip(Y, A):
        nx, ny = 55 + 190 * math.cos(math.radians(a)), cy + 181.5 * math.sin(math.radians(a))
        g.line(nx, ny, 307, y, "56667A", .8, name="Lead line")
        g.disc(nx, ny, 5.4, fill="44546A", name="Lead dot")
    for i, (y, q) in enumerate(zip(Y, R)):
        t = g.pill(308.5, y - tz / 2, 105, tz, r=17, fill=[(0, "F4F4F5"), (45, "EBECEE"), (100, "CDD0D5")], ang=90, line="E4E6E9", lw=.6, name="Icon tile")
        t.name = "Icon tile"
        g.disc(307, y, 5.4, fill="44546A", name="Lead dot")
        z = tz * .64
        duo_icon(g, 361 - z / 2 + 1, y - z / 2 + 1, z, *q["icon"], ink="2B3138", lw=2.0)
        a = TINT[i % 2][0]
        k = g.pill(430.5, y - ch / 2, 924, ch, r=14, fill=[(0, a), (22, a), (62, mix(a, "FFFFFF", .55)), (92, "FCFCFD"), (100, "FFFFFF")], ang=0, name="Card")
        shadow(k, 3.2, 2.4, 45, 48, "2B3138")
        w = "- " + q["text"] + ("\n-- " + q["more"] if q["more"] else "")
        g.text(441, y - ch / 2 + 2, 897, ch - 4, w, 12.5 if n < 6 else 12, "22272E", True, "l", "m", ind=19, mark_color=MID, after=3.5 if n < 6 else 1, gap=1.05 if n < 6 else .98, name="Card words")


make("half_circle_hub_list", draw, [CONTENT, ALT, STRESS], os.path.dirname(os.path.abspath(__file__)), NOTES)
