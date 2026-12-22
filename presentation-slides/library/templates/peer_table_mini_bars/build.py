"""Peer table with mini bars: one column for each peer under a tabbed name, plain facts in most rows, small columns in the two rows that matter,
and a comment rail on the right that points at the rows. One idea: two rows of bars stand up out of the table, so size and profit are read at a glance.
Takes 3 to 10 peers, 6 to 8 rows and 2 to 5 comments."""
import os
import sys

sys.path[:0] = [os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "..", "tool", "kits")]
from av_models import *

CONTENT = {
    "title": "Nine Cinema Chains Side by Side (2/2)", "sub": "Chains that own their buildings keep the most of each ticket", "icon": "popcorn", "no": 31, "report": "Report name  |  Month Year",
    "source": "Source: Yearly reports, cinema register", "note": "Note: (1) FY24 numbers (2) Chain D bought 31 screens in FY24 (3) Chain B belongs to an owner of shopping centres (4) Year of the investment and share held today",
    "peers": ["Chain A", "Chain B^^(3)^^", "Chain C", "Chain D", "Chain E", "Chain F", "Chain G", "Chain H", "Chain J"],
    "rows": [("First cinema", "text", ["1961", "1994", "1978", "2003", "1955", "1999", "2010", "1987", "2016"]),
             ("Where it\nworks", "text", ["Whole\ncountry", "Large cities", "Lake towns", "Whole\ncountry", "Coast", "Capital", "Old mining\ntowns", "Capital", "Islands"]),
             ("Screens\n__(total)__", "text", ["412", "286", "124", "205", "88", "61", "47", "36", "23"]),
             ("FY25 Sales\n__($m)__", "bar", [("388", 388), ("301", 301), ("97^^(1)^^", 97), ("164", 164), ("79", 79), ("48", 48), ("41", 41), ("37", 37), ("19", 19)]),
             ("Ticket sales\nFY23 to FY25", "text", ["+6%", "+9%", "+3%", "+12%^^(2)^^", "+2%", "Private", "+15%", "+4%", "Private"]),
             ("FY25 EBITDA\nmargin", "bar", [("28%", 28), ("17%", 17), ("11%^^(1)^^", 11), ("14%", 14), ("26%", 26), ("8%", 8), ("Private", None), ("13%", 13), ("5%", 5)]),
             ("Investors^^(4)^^", "who", [("Fund A", "2018: 70%"), ("Group A", "Parent"), None, ("Fund B", "2021: 45%"), None, None, ("Fund C", "2024: 30%"), None, None])],
    "rail": "Comments", "notes": [(1, 3, "Chain A, Chain B and Chain D run **seven in ten screens** on this page"), (4, 4, "Tickets **grew at all seven** chains that report"), (5, 5, "**Chain A and Chain E** own their buildings"), (6, 6, "**Three funds** are in the market so far")]}
pick = lambda n: [(a, b, v[:n]) for a, b, v in CONTENT["rows"]]  # noqa: E731
ALT = dict(CONTENT, title="Four chains leave room for wider columns", sub="Chain A owns its buildings and keeps the most of each ticket", peers=CONTENT["peers"][:4], rows=pick(4), notes=[(1, 3, "Chain A, Chain B and Chain D run **almost nine in ten screens** on this page"), (4, 4, "Tickets **grew at all four** chains"), (5, 5, "**Chain A** owns its buildings"), (6, 6, "**Two funds** are in the market so far")])
STRESS = dict(CONTENT, title="Ten chains and eight rows still keep their bars and names clear", peers=CONTENT["peers"] + ["Chain K"],
              rows=[(a, b, v + [x]) for (a, b, v), x in zip(CONTENT["rows"][:3] + [("Seats in\na hall", "text", ["212", "184", "146", "163", "178", "95", "120", "88", "74"])] + CONTENT["rows"][3:], ("2019", "Two valleys", "15", "68", ("12", 12), "+7%", ("9%", 9), None))],
              notes=[(1, 3, CONTENT["notes"][0][2]), (5, 5, "Tickets **grew at all eight** chains that report"), (6, 6, CONTENT["notes"][2][2]), (7, 7, CONTENT["notes"][3][2])])
NOTES = "3 to 10 peers, 6 to 8 rows. Row kinds: text, bar (label and number, or None where there is no value) and who (investor and a short line, or None). Comments: first row, last row, words up to 90 letters. Each bar row has its own scale from zero."


def draw(s, c):
    tabpage(s, c, c["icon"], c["no"], note=c["note"])
    open_panel(s, 139 * U, 138 * U, 1228 * U, 589 * U, color="C6C9CD", lw=2.25, r=36 * U)
    n, m = len(c["peers"]), len(c["rows"])
    x0, x1 = 288, 1185
    w = (x1 - x0) / n
    p = (703 - 209) / m
    pt = 12.5 if n < 10 else 12
    hue = [HUES[q] for q in c.get("hues", ["blue", "teal"])]           # one hue for each row of bars
    for k, name in enumerate(c["peers"]):
        a, b = x0 + k * w, x0 + (k + 1) * w
        path(s, [(a + 1, 138.5)] + arc(b - 24, 162.5, 24, 270, 360, 12) + [(b, 201)], MID, 1.5, name="Peer tab")
        mark(s, (a + b) / 2 - 2, 172, name, ord(name.replace("Chain ", "")[0]) - 65, 27, 12, stack=True, room=(w - 18, 48))
        ln(s, b, 209, b, 701, "C3C7CC", 1.5, name="Column rule")
    b_ = 0
    no = mark_numbers([v[0] for _, kind, cells in c["rows"] if kind == "who" for v in cells if v], 3)
    for r, (lab, kind, cells) in enumerate(c["rows"]):
        y0, y1 = 209 + r * p, 209 + (r + 1) * p - 2
        pol(s, corner(154, y0, x0, y1, 16, "tl bl"), fill="E3E5E8", name="Row label")
        box(s, x0 - 17, y0, x0, y1, fill=[(0, "9AA0A8", 0), (100, "8B919A", 80)], ang=0, name="Row label shade")
        head = lab.split("\n")
        rich(s, 160, y0, x0 - 8, y1, lab if "__" not in lab else "\n".join("**" + q + "**" if not q.startswith("__") else q.strip("_") for q in head), 12, "14171B", "__" not in lab, align="c", anchor="m", name="Row label text")
        ln(s, x0, y1 + 1, x1, y1 + 1, "E0E3E7", .75, name="Row rule")
        if kind == "bar":
            top = max(v[1] for v in cells if v[1] is not None)
            deep, main, soft, _ = hue[b_ % 2]
            b_ += 1
        for k, v in enumerate(cells):
            a, b = x0 + k * w, x0 + (k + 1) * w
            if kind == "text":
                rich(s, a + 3, y0, b - 3, y1, v, pt, "7A818A" if v == "Private" else INK, align="c", anchor="m", gap=.95, name="Fact")
            elif kind == "bar":
                bw = min(64, w * .66)
                h = (p - 27) * v[1] / top if v[1] is not None else 0
                if v[1] is not None:
                    h = max(h, 2.5)
                    q = min(15, h * .8)
                    pol(s, corner((a + b) / 2 - bw / 2, y1 - h, (a + b) / 2 + bw / 2, y1, q, "tr"), fill=[(0, main), (100, soft)], ang=90, name="Mini bar")
                rich(s, a + 2, y1 - h - 22, b - 2, y1 - h - 1, v[0], pt, "7A818A" if v[1] is None else INK, align="c", anchor="m", name="Bar value")
            elif v:
                mark(s, (a + b) / 2, (y0 + y1) / 2 - 10, v[0], no[v[0]], 18 if n < 10 else 14, 11.5 if n < 10 else 10.5, room=(w - 14, 26))
                rich(s, a + 1, (y0 + y1) / 2 + 5, b - 1, (y0 + y1) / 2 + 25, v[1], 10 if len(v[1]) > 10 else 11, INK, align="c", anchor="m", name="Investor line")
            else:
                rich(s, a + 3, y0, b - 3, y1, "None", pt, "7A818A", align="c", anchor="m", name="Fact")
    # the comment rail
    path(s, [(1193, 138.5)] + arc(1311, 164.5, 26, 270, 360, 12) + [(1337, 701)], MID, 1.5, name="Comment rail")
    rich(s, 1212, 156, 1332, 194, c["rail"], 14.5, MID, True, anchor="m", name="Rail head")
    for a, b, t in c["notes"]:
        y0, y1 = 209 + a * p, 209 + (b + 1) * p - 2
        y = (y0 + y1) / 2
        pol(s, [(1194, y - 13), (1204, y), (1194, y + 13)], fill=MID, name="Rail pointer")
        rich(s, 1212, y0, 1329, y1, t, 10.5, INK, anchor="m", gap=.95, name="Comment")
        dots(s, 1212, y0 - 1, 1325, y0 - 1, "9AA0A8", .75, name="Comment rule")
        if b < m - 1:
            dots(s, 1212, y1 + 1, 1325, y1 + 1, "9AA0A8", .75, name="Comment rule")


make("peer_table_mini_bars", draw, [CONTENT, ALT, STRESS], os.path.dirname(os.path.abspath(__file__)), NOTES)
