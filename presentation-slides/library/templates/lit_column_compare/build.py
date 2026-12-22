"""Lit column compare: a table of formats where our own column is lit from head to foot, outlined and tinted, and the rivals are grey.
One idea: the eye lands on the lit column first, then reads each row across, with a filled ball that scores every cell.
Takes 2 to 4 formats and 4 to 7 rows. A cell is a list of points, or a centred word pair that starts with '='."""
import os
import sys

sys.path[:0] = [os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "..", "tool", "kits")]
from av_models import *

CONTENT = {
    "title": "A yearly service plan beats paid repairs on four of five points", "sub": "Riders who join the plan get their bike back sooner and know the full cost on the first day", "icon": "bike", "no": 26,
    "source": "Source: Survey of 800 riders, own price check", "report": "Report name  |  Month Year", "head": "The plan compared with two other choices", "scale": ("Score:", "Low", "High"),
    "cols": ["Yearly service plan", "Dealer workshop", "Street repair stand"],
    "rows": [("Repair\ntime", [("**Done in two days,** because the van carries common parts and the rest are **ordered on the call**", 4),
                               ("**Six days on average,** since most parts come from abroad", 2), ("**One hour for a flat tyre,** but a larger job can wait two weeks", 2)]),
             ("Price\nclarity", [("**One yearly price** for all visits\nNo bill on the day, so riders can **plan the full cost**", 4), ("Hourly rate, **so the bill stays open**\nThe price is known **after the work**", 1),
                                 ("**Price agreed on the spot**\n**No written bill and no promise that the repair will last**", 1)]),
             ("Reach", [("**Vans in nine towns** so far\n**Two more towns each year**\n**Three people for each van**", 3), ("**Highest,** with a dealer in almost every town\n**Open six days a week**", 4),
                        ("**Low,** as each stand serves only a few streets\n**Closed when it rains**\n**No second stand**", 1)]),
             ("Extra\nservices", [("Winter storage, theft cover and a **loan bike during the repair,** which is what riders **ask for the most**", 4), ("**Cleaning and storage** are on the price list\n**No loan bike**", 2),
                                  ("Only **small repairs,** with no storage and no cover", 1)]),
             ("Cost to\nthe rider", [("=$140 a year\nTwo visits and all\nparts are included", 3), ("=$260 a year", 1), ("=$95 to $310 a year", 2)]),
             ("Overall", [("[[Quick and easy to plan, and still only in nine towns]]", 4), ("[[Easy to reach, but slow to hand the bike back]]", 2), ("[[Handy for a flat tyre and little else]]", 1)])]}
two = lambda rows_: [(n, cells[:2]) for n, cells in rows_]
ALT = dict(CONTENT, title="Two choices leave more room for the words in each cell", cols=CONTENT["cols"][:2], rows=two(CONTENT["rows"][:3] + CONTENT["rows"][4:]), head="The plan compared with a dealer")
STRESS = dict(CONTENT, title="Four choices and seven rows still keep every ball and every point on its line", head="The plan compared with three other choices", cols=["Yearly service plan", "Dealer workshop", "Street repair stand", "Repair at home"],
              rows=[(n, [(t, q) for t, q in zip(cells, balls)]) for n, cells, balls in (
                  ("Repair\ntime", ("**Two days,** with parts held in the van", "**Six days,** as most parts come from abroad", "**One hour** for a tyre, two weeks for the rest", "**A full weekend** if the right part is there"), (4, 2, 2, 1)),
                  ("Price\nclarity", ("**One yearly price** covers every visit", "**Hourly rate,** so the bill stays open", "**Agreed on the spot,** with no written bill", "**Parts only,** all prices are online"), (4, 1, 1, 3)),
                  ("Reach", ("**Nine towns** today and two more each year", "**Most towns** have a dealer", "**A few streets** round each stand", "**Everywhere** a parcel can be sent"), (3, 4, 1, 4)),
                  ("Extra\nservices", ("**Loan bike,** winter storage and theft cover", "**Cleaning and storage** at a set price", "**Few,** only small repairs", "**Few,** such as free films"), (4, 2, 1, 1)),
                  ("Skill\nneeded", ("**None,** the rider makes one call", "**None,** but the rider brings the bike in", "**Little,** the rider has to judge the work", "**A lot,** and special tools for the brakes"), (4, 3, 2, 1)),
                  ("Cost to\nthe rider", ("**$140** a year for two visits and all parts", "**$260** a year on average", "**$95 to $310** a year", "**$60** a year for parts"), (3, 1, 2, 4)),
                  ("Overall", ("[[Quick and easy to plan]]", "[[Easy to reach, but slow]]", "[[Handy for a flat tyre]]", "[[Low cost, but slow]]"), (4, 2, 1, 2)))])
NOTES = "2 to 4 formats, the first one is ours and lit. 4 to 7 rows. A cell holds up to 3 points or 4 lines in all. Start a cell with = for a centred bold word with a line under it. Scores run from 0 to 4 quarters."


def draw(s, c):
    tabpage(s, c, c["icon"], c["no"])
    n = len(c["cols"])
    gap = 17 if n < 4 else 13
    x0 = 279
    w = (1338 - x0 - gap * (n - 1)) / n
    pt = 12 if n < 4 else 11
    lh = pt * 1.2 * .93 * 105 / 72
    open_panel(s, 139 * U, 150 * U, 131 * U, 577 * U, color="C6C9CD", lw=2.25, r=36 * U)
    hw = width(c["head"], 14, True) * 105 + 60
    pol(s, corner(138, 126, max(625, 138 + hw), 160, 18, "tr"), fill="2B323B", name="Table head")
    rich(s, 156, 126, 138 + hw, 160, c["head"], 14, WHITE, True, anchor="m", name="Table head text")
    # row heights follow the fullest cell, and what is left is shared out
    tw = w - 20 - 42 - 16
    def size(t, k=0):
        if t.startswith("="):
            return lh * (t.count("\n") + 1) + 4
        return sum(lines(q, pt, (tw + (8 if k else 0) - 16) * U) for q in t.split("\n")) * lh + 4 * t.count("\n")
    need = [max(size(t, k) for k, (t, _) in enumerate(cells)) + 14 for _, cells in c["rows"]]
    left_ = 527 - sum(need)
    if left_ < 0:
        WARN.append("FIT table: the rows need more height than the page has")
    ys = [200]
    for q in need:
        ys.append(ys[-1] + q + left_ / len(need))
    for k, name in enumerate(c["cols"]):
        a, b = x0 + k * (w + gap), x0 + k * (w + gap) + w
        if k == 0:
            pol(s, corner(a, 200, b, 727, 38, "bl"), fill=[(0, "E4EEF9"), (100, "F1F6FC")], ang=90, name="Lit column")
            pol(s, corner(a, 167, b, 200, 20, "tr"), fill=MID, name="Lit column head")
            path(s, [(a + 1, 200), (a + 1, 689)] + arc(a + 39, 688, 38, 180, 90, 12) + [(b, 726)], MID, 2.5, name="Lit column frame")
        else:
            pol(s, corner(a, 167, b, 200, 20, "tr"), fill="CDD1D6" if k == 1 else "E1E4E8", name="Column head")
            open_panel(s, (a + 1) * U, 167 * U, (w - 1) * U, 560 * U, color="B9BDC2", lw=2.25, r=38 * U)
        rich(s, a + 26, 167, b - 20, 200, name, 13, WHITE if k == 0 else "14171B", True, anchor="m", name="Column name")
    for r, (name, cells) in enumerate(c["rows"]):
        y0, y1 = ys[r], ys[r + 1]
        m = (y0 + y1) / 2
        rich(s, 156, y0, 270, y1, name, 13, MID, True, anchor="m", name="Row name")
        if r:
            ln(s, 156, y0, 272, y0, "C9CDD2", .75, dash="sysDash", name="Row rule")
        for k, (t, q) in enumerate(cells):
            a, b = x0 + k * (w + gap), x0 + k * (w + gap) + w
            if r:
                ln(s, a + (26 if k == 0 else 13), y0, b, y0, "A9C3E2" if k == 0 else "C9CDD2", .75, dash="sysDash", name="Row rule")
            harvey(s, b - 23, m, 13.5, q, MID if k == 0 else CHAR)
            if t.startswith("="):
                p = t[1:].split("\n")
                rich(s, a + 24, y0, b - 46, y1, "\n".join(["**" + p[0] + "**"] + p[1:]), pt + .5, INK, align="c", anchor="m", gap=.93, name="Cell words")
            else:
                q0 = a + (20 if k == 0 else 12)                # one box over the whole row, so the words always sit on the middle of the ball
                rich(s, q0, y0, q0 + tw + (8 if k else 0), y1, t, pt, INK, anchor="m", gap=.93, after=2.5, bullet="\u25AA", bcolor=MID if k == 0 or "[[" in t else "2B323B", ind=16 * U, name="Cell points")
    # the scale key sits over the source line
    src = next(x for x in s.shapes if x.name == "Source line")
    src.top, src.height = Inches(757 * U), Inches(.18)
    a, lo, hi = c["scale"]
    rich(s, 91, 738, 150, 754, a, 9, GREY, True, italic=True, anchor="m", name="Scale note")
    x = 91 + width(a, 9, True) * 105 + 10
    circ(s, x + 1, 746.5, 5, line=MID, lw=1, name="Scale low")
    rich(s, x + 9, 738, x + 40, 754, lo, 9, GREY, italic=True, anchor="m", name="Scale note")
    head_end(ln(s, x + 38, 746.5, x + 56, 746.5, MID, 1.25, name="Scale arrow"), "arrow", "sm")
    circ(s, x + 68, 746.5, 5, fill=MID, name="Scale high")
    rich(s, x + 76, 738, x + 110, 754, hi, 9, GREY, italic=True, anchor="m", name="Scale note")


make("lit_column_compare", draw, [CONTENT, ALT, STRESS], os.path.dirname(os.path.abspath(__file__)), NOTES)
