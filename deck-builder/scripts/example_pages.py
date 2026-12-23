"""Ten worked pages with sample data. Run it to see them: python example_pages.py <folder>

Read the code of the page that is closest to your idea, then draw your own. Do not paste a page into a deck: the form must come from
your facts, and the drawing must show your subject. Every number and name here is made up.
Some side columns are left thin so that you see the form. The checker calls them HOLE, and on a real page you fill them."""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from studio import *

d = Deck(dict(colour=dict(main="14284A", lit="E2672A", lit_ink="B64A12", tint="FBE3D6", s1="47617E", s2="8A9BAD", s3="C5D0DA", s4="E5EAEF", s5="F5F7F9")),
         out="example_pages.pptx", base=sys.argv[1] if len(sys.argv) > 1 else ".", sections=[dict(short="Sample")])
SRC = "Source: sample data, only to show the form"


def flow():
    """Money or goods that split and join: thin nodes, bands to one scale. Every height is value x sc, so both sides add up."""
    p = d.page("flow", "Two of three suppliers sit abroad, and one group buys half", "Bands are drawn to one scale", SRC, "**Read it from left to right.** A thick band is a large amount.", 0)
    p.head(p.d.L, 1.30, 5.2, "Firms abroad sell 60 of every 100 units", "Units sold, by supplier"); p.head(7.6, 1.30, 5.28, "Factories buy half of them", "Units bought, by buyer")
    sc, y, yc = 4.0 / 100, 1.95, 1.95
    for n, v, c in (("Supplier abroad, large", 40, p.lit), ("Supplier abroad, small", 20, "F2AE8B"), ("Local supplier", 40, p.main)):
        h = v * sc
        p.poly(ribbon(3.4, y, y + h - .04, 6.6, yc, yc + h), [(0, light(c, .5)), (100, light(c, .82))], ang=0, name="Band")
        p.rect(3.2, y, .2, h - .04, c, name="Node")
        p.text(d.L, y, 2.1, h - .04, n, an="m"); p.text(2.55, y, .5, h - .04, str(v), 14, p.main, "bold", "r", "m")
        y, yc = y + h + .1, yc + h
    p.rect(6.6, 1.95, .16, 4.0, p.main, name="Total")
    y = yc = 1.95
    for n, v, c in (("Factories", 50, p.main), ("Shops", 30, p.s1), ("Others", 20, p.s3)):
        h = v * sc
        p.poly(ribbon(6.76, yc, yc + h, 9.6, y, y + h - .04), [(0, p.s4), (100, p.s3)], ang=0, name="Band")
        p.rect(9.6, y, .2, h - .04, c, name="Node")
        p.text(9.95, y, .6, h - .04, str(v), 14, p.main, "bold", an="m"); p.text(10.6, y, 2.2, h - .04, n, an="m")
        y, yc = y + h + .1, yc + h


def ladder():
    """Things that climb: a real part on each step. Solids are built from boxes and rods, back to front, on a soft floor shadow."""
    p = d.page("ladder", "Each step up makes a harder part and earns a higher price", "The height of the step shows the skill, not a number", SRC, "**The top step is where few makers stand.** That is where to look for skill.", 0)
    p.head(d.L, 1.30, 12.43, "A housing sells for five times the price of a ring", "Price of one part, in sample units")
    for i, (n, pr) in enumerate((("Rings", "10 to 30"), ("Plates", "20 to 50"), ("Housings", "50 to 140"))):
        q = p.iso(2.4 + i * 4.2, 4.3, 1.35); h = .3 + i * .5
        q.ground(.1, .1, 1.15, 1.15, 32, 12); q.box(0, 0, 0, 1, 1, h, p.s2 if i < 2 else p.main, "Step")
        if i == 0:
            q.rod(.5, .5, h, .32, .3, p.s1, hole=.16)
        elif i == 1:
            q.box(.1, .1, h, .8, .8, .16, p.s1, "Plate")
            for u, v in ((.27, .27), (.73, .27), (.27, .73), (.73, .73)):
                p.poly(q.ring(u, v, h + .161, .08), dark(p.s1, .45), name="Hole")
        else:
            q.box(.15, .15, h, .7, .7, .55, p.lit, "Housing")
            p.poly(q.ring(.5, .851, h + .28, .2, "y"), [(0, dark(p.lit, .6)), (100, dark(p.lit, .2))], ang=50, name="Bore")
        p.text(1.4 + i * 4.2, 5.72, 2.0, .28, n, 13.5, p.main, "bold", "c", "m"); p.text(1.4 + i * 4.2, 5.98, 2.0, .28, pr, al="c", an="m")


def cutaway():
    """The subject itself, opened up, with callouts on thin stems. One colour marks what matters: here, the parts that are bought abroad."""
    p = d.page("cutaway", "The cabinet is made here, but its motor and its controller are bought", "The controller is the computer that runs the machine", SRC, "**Ask what happens when one supplier stops.** Both bright parts have one source.", 0)
    p.head(d.L, 1.30, 8.15, "The plant builds the cabinet and buys the motor and the controller", "The machine, opened up. Bright parts come from abroad"); p.head(9.0, 1.30, 3.88, "Half of the cost is bought abroad", "Share of the cost, %")
    q = p.iso(4.4, 4.05, 1.0); q.ground(0, 0, 2.6, 2.2, 32, 14)
    q.box(0, 0, 0, 2.3, 1.8, .4, p.s2, "Base"); q.box(.1, .3, .4, .7, 1.2, 1.9, p.s1, "Cabinet"); q.rod(1.6, .9, .4, .42, .9, p.lit, name="Motor"); q.box(.8, .5, 1.6, .12, .8, .5, p.lit, "Controller")
    def lab(x, y, w, n, t, to, al):
        p.text(x, y, w, .28, n, 13.5, p.main, "bold", al, "m"); p.text(x, y + .28, w, .7, t, al=al)
        s = x + w + .06 if al == "r" else x - .06
        p.path([(s, y + .14), (to[0], y + .14), to], p.main, 1, name="Stem"); p.oval(*to, .04, "FFFFFF", line=p.main, lw=1.25, name="Stem point")
    lab(d.L, 2.0, 2.0, "Cabinet", "Cut and welded in our own plant", q.at(.3, 1.0, 2.3), "r"); lab(6.5, 2.0, 2.0, "Motor", "One supplier, 12 weeks to replace", q.at(1.6, .9, 1.3), "l")
    for i, (n, v, c) in enumerate((("Cabinet", 35, p.s1), ("Motor", 30, p.lit), ("Controller", 20, p.lit), ("Work", 15, p.s3))):
        y = 1.95 + i * .62
        p.text(9.0, y, 1.1, .3, n, an="m"); p.bar(10.1, y + .05, v * .062, .2, c); p.text(10.2 + v * .062, y, .5, .3, str(v), k="bold", an="m")


def bridge():
    """What moved a total. A live chart that opens in Excel, with values, dashed joins and one reason placed on the plot."""
    p = d.page("bridge", "New buyers brought more of the growth than old ones did", "Sales rose from 40 to 62 in two years", SRC, "**Check how many new buyers came back.** One order is not a habit.", 0)
    p.head(d.L, 1.30, 8.15, "New buyers added 14 units and old buyers added 8", "Units sold in a year")
    cy, ch, pw, hi = 1.94, 4.25, 8.15, 72
    p.chart("stack", d.L, cy, pw, ch, ["Year 1", "Old buyers", "New buyers", "Year 3"], [("Start", [0, 40, 48, 0]), ("Total", [40, 0, 0, 62]), ("Change", [0, 8, 14, 0])], [None, p.main, p.lit],
            gap=110, labels=False, lo=0, hi=hi, plot=(0, .02, 1, .88), name="Bridge")
    vy = lambda v: cy + ch * (.02 + .88 * (1 - v / hi)); cx = [d.L + pw * (i + .5) / 4 for i in range(4)]
    for i, (v, t, c) in enumerate(((40, "40", p.main), (48, "+8", p.lit_ink), (62, "+14", p.lit_ink), (62, "62", p.main))):
        p.text(cx[i] - .6, vy(v) - .42, 1.2, .38, t, 20 if i in (0, 3) else 14, c, "title" if i in (0, 3) else "bold", "c", "m")
        if i < 3:
            p.line(cx[i] + .5, vy(v), cx[i + 1] - .5, vy(v), p.s2, .75, "dash")
    p.text(cx[2] - .6, vy(40), 1.9, .75, [("A second shop", dict(k="bold", c=p.lit_ink)), "opened in year 2"], 12)
    p.head(9.0, 1.30, 3.88, "Few new buyers come back", "Buyers who ordered again")
    for i, (b, t) in enumerate((("3 of 10", "came back within a year"), ("6 of 10", "is usual for old buyers"))):
        p.figure(9.0, 1.98 + i * 1.3, 3.88, b, t, 24)


def tanks():
    """Capacity against use, with a plan on top. The height of the solid carries the value."""
    p = d.page("tanks", "Plant A is nearly full, while plant B can make half as much again", "The dashed part is a plan and not yet built", SRC, "**A plan is not a plant.** Ask for signed orders before the new part opens.", 0)
    p.head(d.L, 1.30, 8.15, "Plant A used 95 of its 105 units, and plant B used 60 of 90", "Units a year. The top line is what the plant can make")
    by, sc = 5.6, 3.2 / 200
    p.shadow(p.rect(d.L, by + .1, 8.15, .05, p.s3, name="Floor"), 6, 2, 90, 18)
    for i, (n, made, room, plan) in enumerate((("Plant A", 95, 105, 190), ("Plant B", 60, 90, None))):
        cx = 2.4 + i * 3.8
        if plan:
            p.drum(cx, by - plan * sc, 1.3, plan * sc, p.s1, dash=True, name="Plan"); p.text(cx + .75, by - plan * sc - .15, 1.2, .3, f"{plan} planned", an="m")
        p.drum(cx, by - room * sc, 1.3, room * sc, p.s3, name="Capacity"); p.drum(cx, by - made * sc, 1.3, made * sc, p.main, name="Made")
        p.text(cx + .75, by - room * sc - .15, 1.2, .3, f"{room} possible", an="m"); p.text(cx - .6, by - made * sc / 2, 1.2, .3, str(made), 14, "FFFFFF", "bold", "c", "m")
        p.text(cx - 1, by + .3, 2, .3, n, 13.5, p.main, "bold", "c", "m")
    p.head(9.0, 1.30, 3.88, "The new part may open late"); p.icon("calendar", 9.02, 1.92, .36, p.main)
    p.text(9.62, 1.85, 3.26, .28, "No new date is set", 13.5, p.main, "bold", an="m"); p.text(9.62, 2.14, 3.26, .5, "The first date has passed already.")


def world():
    """Countries on a map: a column that rises for what a country sells, one that sinks for what it must buy. at(lon, lat) gives the place."""
    p = d.page("world", "Two countries sell what the others have to buy", "Sample numbers on a real map", SRC, "**The buyers sit far from the makers.** Ask what the freight costs.", 0)
    p.head(d.L, 1.30, 8.15, "Germany and Japan sell 9 units more than they buy", "Units sold abroad less units bought abroad")
    at, mh = p.world(d.L, 1.94, 8.15, {"India": p.main, "Germany": light(p.lit, .55), "Japan": light(p.lit, .55)}, view=(-14, 150, 3, 72))
    for n, lo, la, v, al in (("Germany", 10.3, 51, 5, "l"), ("Japan", 138.6, 36.4, 4, "r"), ("India", 78.6, 21.5, -3, "l")):
        x, y = at(lo, la); h = abs(v) * .22; up = v > 0
        p.drum(x, y - h if up else y, .34, h, p.lit if up else p.s1, name="Balance " + n)
        ty = y - h if up else y + h - .2; tx = x + .28 if al == "l" else x - 1.48
        p.text(tx, ty, 1.2, .3, f"{v:+d}".replace("-", "\u2212"), 18, p.lit_ink if up else p.main, "num", al, "m"); p.text(tx, ty + .3, 1.2, .26, n, 13, p.main, "bold", al, "m")
    p.head(9.0, 1.30, 3.88, "India waits four months for a unit", "Months from order to delivery")
    for i, (n, v, c) in enumerate((("From abroad", 4, p.lit), ("Made at home", 1, p.main))):
        y = 1.98 + i * .5; p.text(9.0, y, 1.3, .3, n, an="m"); p.bar(10.4, y + .05, v * .5, .2, c); p.text(10.5 + v * .5, y, .4, .3, str(v), k="num", an="m")


def table():
    """Firms side by side: a table with thin bars and points in it, unknown cells said in words, a scale under the plot."""
    p = d.page("table", "Margins differ more than size does among four makers", "Makers are in order of name", SRC, "**Size does not explain the margin.** Ask what each one sells.", 0)
    p.head(d.L, 1.30, 12.43, "Maker B earns twice the margin of maker A on fewer units")
    mx = lambda v: 7.4 + v * .16
    for x, t in ((d.L, "Maker"), (3.4, "Units a year"), (7.4, "Margin, % of sales")):
        p.text(x, 1.76, 2.8, .28, t, 11.5, p.soft, an="m")
    for v in (0, 10, 20, 30):
        p.line(mx(v), 2.1, mx(v), 5.95, p.s4 if v else p.s2); p.text(mx(v) - .3, 5.95, .6, .24, str(v), 11, p.soft, al="c", an="m")
    for i, (n, u, m) in enumerate((("Maker A", 900, 12), ("Maker B", 700, 26), ("Maker C", None, 4), ("Maker D", 300, None))):
        y = 2.15 + i * .95
        if i:
            p.line(d.L, y, d.R, y)
        p.text(d.L, y + .3, 2, .34, n, 13, p.main, "bold", an="m")
        if u:
            p.text(3.4, y + .16, 1, .28, str(u), 13, p.main, "bold", an="m"); p.bar(3.4, y + .5, u * .0035, .14, p.s1)
        else:
            p.text(3.4, y + .3, 2, .34, "Not public", c=p.soft, an="m")
        if m:
            p.path([(mx(0), y + .47), (mx(m), y + .47)], p.main, 3, name="Margin"); p.oval(mx(m), y + .47, .1, p.main, name="Margin point"); p.text(mx(m) + .18, y + .32, .6, .3, str(m), k="bold", an="m")
        else:
            p.text(mx(0) + .12, y + .3, 2, .34, "Not public", c=p.soft, an="m")


def zoom():
    """A small part that is the point: thin columns for the whole, and a wedge that opens the small part."""
    p = d.page("zoom", "The region buys 6% of the world's units but makes only 2%", "The large parts stay grey, because they are not the point", SRC, "**The gap is the size of the need.** It says nothing yet about who can fill it.", 0)
    p.head(d.L, 1.30, 8.15, "The region buys three times what it makes", "Share of the world, % of units")
    sc = 3.7 / 100
    for x, t, parts in ((1.6, "Made", (98, 2)), (3.1, "Bought", (94, 6))):
        y = 2.2; p.text(x - .4, 1.9, 1.25, .3, t, 13.5, p.main, "bold", "c", "m")
        for v, c in zip(parts, (p.s3, p.main)):
            p.rect(x, y, .45, v * sc - .02, c, name="Part"); y += v * sc
    p.poly([(3.6, 2.2 + 94 * sc), (3.6, 5.88), (4.8, 5.9), (4.8, 2.2)], [(0, light(p.main, .72)), (100, p.s5)], ang=0, name="Zoom"); p.rect(4.8, 2.2, 3.8, 3.7, p.s5, name="Zoom ground")
    for x, v, t in ((5.6, 2, "made"), (7.1, 6, "bought")):
        q = p.iso(x + .33, 4.95, .38); q.ground(0, 0, 1, 1, 24, 6); q.box(0, 0, 0, 1, 1, v, p.s1 if v == 2 else p.main)
        p.text(x - .27, q.at(0, 0, v)[1] - .46, 1.2, .4, f"{v}%", 20, p.main, "title", "c", "m"); p.text(x - .27, 5.5, 1.2, .28, t, al="c", an="m")
    p.head(9.0, 1.30, 3.88, "A local unit comes three months sooner"); p.text(9.0, 1.85, 3.88, .8, "A unit from abroad takes four months to arrive. One made in the region takes one.")


def dates():
    """What comes when: thin bars on a year scale, a line for today, words under each bar."""
    p = d.page("dates", "Two rules end before the new plant can open", "Today is the dashed line", SRC, "**There is a gap of two years.** Ask who sells in that time.", 0)
    p.head(d.L, 1.30, 12.43, "The new plant opens two years after the duty ends")
    tx = lambda v: .9 + (v - 2026) * 2.3
    for v in range(2026, 2032):
        p.line(tx(v), 2.12, tx(v), 5.95, p.s4); p.text(tx(v) - .4, 1.8, .8, .26, str(v), 12, p.soft, al="c", an="m")
    p.line(tx(2027), 2.12, tx(2027), 5.95, p.ink, 1.25, "dash"); p.text(tx(2027) + .07, 2.12, .7, .22, "Today", 11.5, p.ink, "bold", an="m")
    for i, (a, b, c, n, t) in enumerate(((2026.2, 2027.8, p.s2, "Import limit ends", "Unless it is renewed"), (2026.6, 2028.3, p.s2, "Duty ends", "It falls to zero in one step"), (2028.0, 2030.5, p.main, "New plant is built", "First goods in the middle of 2030"))):
        y = 2.6 + i * 1.15; x = max(a, 2027.05)
        p.bar(tx(a), y, tx(b) - tx(a), .18, c); p.text(tx(x), y + .24, 5, .28, n, 13.5, p.main, "bold", an="m"); p.text(tx(x), y + .52, 5, .26, t, c=p.soft, an="m")


def patterns():
    """What good and bad look like, as two small sketches side by side. They hold no data, and the source line says so."""
    p = d.page("patterns", "Two patterns tell a healthy maker from a weak one", "Compare three years, not one", "Source: our own tests. The small charts are sketches and hold no data.", "**These are tests and not advice.**", 0)
    for i, (n, ask) in enumerate((("Cash", "Stock and unpaid bills at each year end"), ("Buyers", "Sales to the five largest buyers"))):
        x = d.L + i * 6.4; p.text(x, 1.30, 6.0, .42, n, 22, p.main, "title", an="m"); p.line(x, 1.85, x + 6.0, 1.85)
        for j, (t, c) in enumerate((("Good sign", p.main), ("Bad sign", "8E3B46"))):
            fx = x + j * 3.1; p.rect(fx, 2.05, 2.9, 2.6, [(0, p.s5), (100, "FFFFFF")], name="Sketch ground"); p.line(fx, 4.65, fx + 2.9, 4.65, p.s2, 1)
            p.path([(fx + .2, 4.0), (fx + 1.4, 3.3), (fx + 2.7, 2.5)], p.s2, 2.5); p.path([(fx + .2, 4.3), (fx + 1.4, 3.7 if not j else 4.2), (fx + 2.7, 2.9 if not j else 4.45)], c, 2.5)
            p.text(fx, 4.72, 2.9, .28, t, 13, c, "bold", an="m")
        p.text(x, 5.4, 6, .26, "Ask the maker for", c=p.soft, an="m"); p.text(x, 5.67, 6, .3, ask, 13.5, p.main, "bold", an="m")


for f in (flow, ladder, cutaway, bridge, tanks, world, table, zoom, dates, patterns):
    f()
if __name__ == "__main__":
    sys.exit(1 if d.save("Example pages") else 0)
