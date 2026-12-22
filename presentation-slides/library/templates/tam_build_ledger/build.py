"""Market size build: a ledger that works out a market from the top line to the answer, today beside a later year.
The one idea: each year is a framed column with its own dark cap, the change between them is spoken only where it matters, on a
fading panel between the two, and the answer steps out into its own card. Takes 5 to 9 lines, with optional times and equals signs."""
import os
import sys
sys.path[:0] = [os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "..", "tool", "kits")]
from av_slides import *

R_ = lambda name, unit, a, b, step="", bold=False, op="", sub="": dict(name=name, unit=unit, a=a, b=b, step=step, bold=bold, op=op, sub=sub)  # noqa: E731
CONTENT = {
    "title": "Home Solar | Market size", "no": 36, "years": ["2026", "2032"],
    "source": "(1) Roofs with deep shade or an old frame (2) Homes that fit, own the roof and can borrow, times sales for each home. Source: add source",
    "rows": [R_("Homes in the Region", "Mn", "38", "44", "1 Mn Homes\nAdded a Year"), R_("Roofs Not Suited^1^", "Mn", "23", "24"),
             R_("Homes That Fit", "Mn", "15", "20"), R_("Sales for Each Home", "Rs 000", "210", "266", "4% p.a.\nIncrease"),
             R_("Families That Own the Roof", "%", "80%", "80%"), R_("Families That Can Borrow", "%", "75%", "75%"),
             R_("Value of Homes in Reach^2^", "Rs Bn", "1,890", "3,192", bold=True), R_("Homes That Buy", "%", "6%", "22%"), R_("Sales in the Year", "Rs Bn", "113", "702", bold=True)],
    "card": {"icon": "sun", "head": "Home Solar Sales", "from_name": "2032 Homes in the Region", "from": "44 Mn", "to_name": "2032 Yearly Sales", "to": "Rs 702 Bn"}}
ALT = {
    "title": "Electric Buses | Market size", "no": 41, "years": ["2026", "2032"], "source": "(1) Share of all buses on the road. Source: add source",
    "rows": [R_("Buses on the Road", "000", "160", "190", "5,000\nAdded a Year", op="x"), R_("Electric Share^1^", "%", "5%", "30%", op="="), R_("Electric Buses", "000", "8", "57", "39% a Year"),
             R_("Fleet Value", "Rs Bn", "72", "513", "39% a Year", True, sub="(Rs 9 Mn for each bus)", op="x"), R_("Share Held on a Lease", "%", "25%", "60%", op="="), R_("Leased Fleet", "Rs Bn", "18", "308", bold=True)],
    "card": {"icon": "bus", "head": "Lease Potential", "from_name": "2032 Electric Buses", "from": "57,000", "to_name": "2032 Leased Fleet", "to": "Rs 308 Bn"}}
STRESS = dict(CONTENT, title="School Meals in Large and Middle Sized Towns | Market size", source="(1) Schools with one caterer for the full year (2) Full price, paid by the parents or by the town. Source: add source", rows=[
    R_("Pupils in Large and Middle Towns", "Mn", "24", "27", "0.5 Mn Pupils\nAdded a Year", op="x"), R_("Share With a Meal Contract^1^", "%", "35%", "50%", op="="), R_("Pupils Who Eat at School", "Mn", "8.4", "13.5", "8% a Year", op="x"),
    R_("Average Price of One Meal", "Rs", "62", "78", "4% p.a.\nIncrease", op="x"), R_("Meals for Each Pupil in a Year", "Number", "190", "190", op="="), R_("Meal Sales^2^", "Rs Bn", "99", "200", bold=True),
    R_("Sales of Outside Caterers", "Rs Bn", "69", "140", bold=True, op="x", sub="(70% of all meals)"), R_("Share of the Five Largest", "%", "30%", "45%", op="="), R_("Sales of the Five Largest", "Rs Bn", "21", "63", bold=True)],
    card={"icon": "utensils", "head": "Five Largest Caterers", "from_name": "2032 Pupils in These Towns", "from": "27 Mn", "to_name": "2032 Sales", "to": "Rs 63 Bn"})

NOTES = ("Lines: 5 to 9. step: the change between the years, on up to four lines, 2 rows of 18 letters. op: 'x' or '=' draws a sign under the line in both years "
         "(best with up to 8 lines). bold: for results. sub: a short second row under a bold name. Check that the numbers work out down each column.")

FRAME = "8FAED2"


def ribbon(g, x0, x1, cy, down=False):
    """A fat arrow that comes out of nothing, with two light chevrons near its head."""
    st = [(0, "8B95A3", 0), (45, "7A8593", 55), (100, "2C3A4C")]
    if down:
        g.poly([(cy - 6.5, x0), (cy + 6.5, x0), (cy + 6.5, x1 - 17), (cy + 14, x1 - 17), (cy, x1), (cy - 14, x1 - 17), (cy - 6.5, x1 - 17)], fill=st, ang=90, name="Step arrow")
        for k, a in ((0, 55), (1, 80), (2, 100)):
            y = x1 - 47 + k * 8
            g.poly([(cy - 5, y), (cy, y + 4.5), (cy + 5, y), (cy + 5, y + 5), (cy, y + 9.5), (cy - 5, y + 5)], fill=WHITE, alpha=a, name="Step arrow mark")
    else:
        g.poly([(x0, cy - 7), (x1 - 17, cy - 7), (x1 - 17, cy - 14.5), (x1, cy), (x1 - 17, cy + 14.5), (x1 - 17, cy + 7), (x0, cy + 7)], fill=st, ang=0, name="Step arrow")
        for k, a in ((0, 60), (1, 100)):
            x = x1 - 37 + k * 8
            g.poly([(x, cy - 5.5), (x + 5, cy), (x, cy + 5.5), (x + 4.5, cy + 5.5), (x + 9.5, cy), (x + 4.5, cy - 5.5)], fill=WHITE, alpha=a, name="Step arrow mark")


def draw(s, c):
    g = Stage(s)
    page_rule(g, c, c["no"])
    R = c["rows"]
    n = len(R)
    h, y0, y1 = 38, 205, 686
    pitch = (y1 - y0) / (n - 1)
    Y = [y0 + i * pitch for i in range(n)]
    g.pill(315, 192, 131, 553, r=12, fill=WHITE, line=FRAME, lw=1.0, name="Unit frame")
    # the fading panel between the years
    g.frame(624, 202, 233, 543, r=8, corners="tl tr", fill=[(0, "C3C9D4"), (45, "E4E7EC"), (100, "FFFFFF")], ang=90, name="Change panel")
    for x, yr, cell in ((459, c["years"][0], "CFDFF0"), (867, c["years"][1], "A6DAD3")):
        g.pill(x, 150, 155, 595, r=13, fill=WHITE, line=FRAME, lw=1.0, name="Year frame")
        g.frame(x + 3, 153.5, 149, 47.5, r=13, corners="tl tr", fill=NAVY, name="Year cap")
        g.text(x + 3, 158, 149, 43, yr, 15, WHITE, True, "c", "m", name="Year")
        for y, q in zip(Y, R):
            g.rect(x + 5, y, 145, h, fill=cell, name="Value cell")
            g.text(x + 7, y, 141, h, q["a" if x < 600 else "b"], 13.5 if q["bold"] else 12, "17212D", q["bold"], "c", "m", name="Value")
            if q["op"]:
                cx, cy = x + 77.5, y + h + (pitch - h) / 2
                z = min(7.5, (pitch - h) / 2 - 2.5)
                if q["op"] == "x":
                    t = z * .36
                    P = [(-z, -z + t), (-z + t, -z), (0, -t), (z - t, -z), (z, -z + t), (t, 0), (z, z - t), (z - t, z), (0, t), (-z + t, z), (-z, z - t), (-t, 0)]
                    g.poly([(cx + a, cy + b) for a, b in P], fill=MID, name="Times sign")
                else:
                    g.multi([[(cx - 11.5, cy + d), (cx + 11.5, cy + d), (cx + 11.5, cy + d + z * .85), (cx - 11.5, cy + d + z * .85)] for d in (-z, z * .18)], fill=MID, name="Equals sign")
    for y, q in zip(Y, R):
        g.rect(35, y, 280, h, fill="D9DBDE", name="Line name block")
        two = q["sub"]
        g.text(41, y, 268, h, f"**{q['name']}**\n{two}" if two else q["name"], (12.5 if two else 13.5) if q["bold"] else 12, "17212D", q["bold"] and not two, "c", "m",
               gap=.86 if two else 1, name="Line name")
        g.rect(323, y, 114, h, fill="F2F3F5", name="Unit cell")
        g.text(325, y, 110, h, q["unit"], 13.5 if q["bold"] else 12, "17212D", q["bold"], "c", "m", name="Unit")
        if q["step"]:
            cy = y + h / 2
            hh = max(42, min(48, pitch - 3))
            top = max(204.5, cy - hh / 2)
            hh = max(42, min(hh, 2 * (cy - top)))
            g.pill(629, top, 142, hh, r=9, fill=[(0, "FFFFFF"), (70, "FFFFFF", 92), (100, "FFFFFF", 35)], ang=0, name="Change chip")
            ribbon(g, 768, 848, cy)
            g.text(633, top, 134, hh, q["step"], 12, "2B3540", align="c", anchor="m", gap=.88, name="Change")
    g.line(1041.5, 150, 1041.5, 744, "C9CDD2", 1.0, name="Divider")
    k = c["card"]
    g.pill(1064, 202, 270.5, 507, r=18, fill="DAE4F1", name="Answer card")
    g.disc(1196, 265, 33.5, line=NAVY, lw=1.7, name="Answer ring")
    g.icon(k["icon"], 1174, 243, 44, NAVY, 1.35)
    g.text(1070, 310, 258, 34, k["head"], 20, "2B3A4C", align="c", anchor="m", name="Answer heading")
    g.line(1091, 350, 1307, 350, WHITE, 1.5, name="Answer rule")
    g.text(1070, 360, 258, 24, k["from_name"], 13, DARK, align="c", anchor="m", name="Start name")
    g.text(1070, 381, 258, 32, k["from"], 20, "2B3A4C", True, "c", "m", name="Start value")
    ribbon(g, 470, 568, 1196, True)
    g.pill(1085.5, 604, 227, 82, r=13, fill=[(0, "FFFFFF"), (55, "FFFFFF"), (100, "EDF3FA")], ang=20, name="Answer chip")
    g.text(1090, 617, 218, 24, k["to_name"], 13, DARK, align="c", anchor="m", name="Answer name")
    g.text(1090, 638, 218, 38, k["to"], 23, "17273A", True, "c", "m", name="Answer value")


make("tam_build_ledger", draw, [CONTENT, ALT, STRESS], os.path.dirname(os.path.abspath(__file__)), NOTES)
