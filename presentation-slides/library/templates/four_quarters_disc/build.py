"""Four quarters round a disc: four outlined panels leave a round bite in the middle for one lit disc that names the theme.
The one idea: each panel curves only at its outer corner and gives way at its inner one, so four topics read as one whole.
Below, an open strip carries one more topic with two or three examples. Takes exactly four panels, 1 to 4 points each."""
import os
import sys
sys.path[:0] = [os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "..", "tool", "kits")]
from av_slides import *

CONTENT = {
    "title": "New Tools Help Greenhouses Grow More on the Same Ground", "sub": "Growers now plan every row by the hour, and need fewer people for the jobs that hurt the back",
    "tab_icon": "sprout", "no": 23, "side": "r", "report": "Industry Report  |  Month Year", "source": "**Source:** Add source\n**Note:** (1) A strip of air under the roof that holds the heat of the day",
    "disc": "Tools that\nchange a\nworking day",
    "panels": [
        {"head": "Warm nights with less gas", "icon": "thermometer+moon", "points": ["**Water tanks** store the heat of the day", "Two roofs with an air gap^(1)^ keep the frost out", "The tanks are paid back after\nfour winters"]},
        {"head": "Light for the short days", "icon": "sun+sprout", "points": ["**Red lamps** run for three hours before\nsunrise from November on", "**White screens** cut the glare at noon", "**Tall rows** catch light from both sides"]},
        {"head": "Software that plans the week", "icon": "brain-circuit", "points": ["**Picking lists** tell each team which row\nwill be ripe in two days", "**Shop orders** decide what is planted next", "A fresh plan is ready at five each morning"]},
        {"head": "Sensors on leaf and root", "icon": "leaf+activity", "points": ["**Small clips** on a leaf show when the\nplant is thirsty, long before it bends", "**A phone alert** goes to the grower on duty\nwhen one row dries faster than the rest"]}],
    "strip": {"head": "Machines in the rows", "text": "Machines do the dull jobs, and people keep the work that needs **a good eye and a soft hand.** The day gets shorter, and the fruit is touched only once. **Three machines are now common in large houses:**",
              "items": [{"icon": "scissors", "head": "Leaf cutting\narm:", "text": "Takes the low leaves off at night, so the fruit gets more sun"},
                        {"icon": "laser", "head": "Light gate for insects:", "text": "A thin beam counts what flies in through the roof. When the count goes up fast, the window shuts by itself and the grower gets a call within a minute"},
                        {"icon": "tag-wave", "head": "Carts that know their picker:", "text": "A cart rolls behind the picker and reads the tag on each box as it is loaded. When it is full it drives to the cold room alone, and an empty one takes its place, so nobody has to walk the long way with a heavy load"}]}}
ALT = dict(CONTENT, title="Four Workshops Share One Old Factory Hall", tab_icon="hammer", sub="Each workshop can pay its own rent, and all of them gain from the visitors of the others", side="l", no=39, strip=None, source="**Source:** Add source. Illustrative numbers\n**Note:** (1) In the region",
           disc="Workshops\nunder one\nroof", panels=[
        {"head": "Wood workshop", "icon": "hammer+clock", "points": ["Opened first, with **nine benches** and one large saw", "Members build **tables, beds and toys** for their own homes", "**Booked out on six evenings** of the week"]},
        {"head": "Print room", "icon": "printer+palette", "points": ["Two old presses were **a gift from a closed paper**", "Artists rent the room **by the half day**", "**Cards and posters** made here are sold in the cafe"]},
        {"head": "Clay studio", "icon": "flame+heart", "points": ["The oven runs **twice a week** and is always full", "Courses for children pay for **most of the heating**", "The waiting list is **four months long**"]},
        {"head": "Repair cafe", "icon": "coffee+wrench", "points": ["Neighbours bring lamps, bikes and radios **on Saturdays**", "Volunteers mend **seven items out of ten**", "**Coffee and cake** cover the cost of parts and tools"]}],
    market={"head": "Nearby markets", "why": "What drives it", "charts": [
        {"name": "Hobby Course Market", "unit": "Yearly sales ^(1)^ (Rs Bn)", "bars": [("2021", 14), ("2025", 22), ("2030P", 37)], "steps": ["12%", "11%"], "drivers": [("users-round+clock", "Shorter\nworking weeks"), ("smartphone+heart", "Ideas shared\non the phone")]},
        {"name": "Handmade Gift Market", "unit": "Yearly sales ^(1)^ (Rs Bn)", "bars": [("2021", 6.5), ("2025", 8.2), ("2030P", 11.5)], "steps": ["6%", "7%"], "drivers": [("gift+map-pin", "Visitors who look\nfor local things"), ("store+clock", "Markets open\nin the evening")]}]})
STRESS = dict(CONTENT, title="Long Words in Every Panel Test How Much This Page Can Hold in Practice", panels=[
        dict(CONTENT["panels"][0], head="Warm nights in every season with less gas", points=["**Water tanks under the floor** store the heat of the day and give it back slowly after sunset", "Two roofs with an air gap^(1)^ keep the frost out", "The tanks are paid back after four winters"]),
        dict(CONTENT["panels"][1], head="More light for the short days of the winter", points=["**Red lamps above each row** run for three hours\nbefore sunrise from November to February", "**White screens** cut the glare on every clear day", "**Tall rows** catch the light from both sides at once"]),
        dict(CONTENT["panels"][2], head="Software that plans the whole week", points=["**Picking lists** tell each team which row will be\nripe in two days and how many boxes it will fill", "**Shop orders** decide what is planted a week later", "A fresh plan is on each phone by five each morning"]),
        dict(CONTENT["panels"][3], head="Sensors on every leaf and at every root", points=["**Small clips** on a leaf show when the plant is thirsty,\nlong before it bends or drops its first flowers", "**A phone alert** goes to the grower at any hour when\none row dries faster than the rest of the house"])],
        strip=dict(CONTENT["strip"], text=CONTENT["strip"]["text"].replace("Three machines", "Two machines"), items=CONTENT["strip"]["items"][1:]))

NOTES = ("Panels: always four. Points: up to 4 with the strip (about 7 lines), up to 9 lines without it. A line break in a point helps it clear the disc. "
         "Strip: optional, 2 or 3 examples. market: optional panel on the right with two charts of three columns and two drivers each (use it or the strip, not both). Disc: up to 4 short lines.")

GREYL = "E1E4E8"
PALE_ = "E9F0F8"


def grow(g, x0, y0, x1, y1, label):
    """A curved arrow from one column top to the next, with the yearly growth beside it."""
    q = bez((x0, y0), (x0 + (x1 - x0) * .55, y0 - 1), (x1 - 2, y1 + (y0 - y1) * .55), (x1, y1 + 5), 18)
    g.poly(q, close=False, line=MID, lw=1.5, name="Growth arrow")
    g.tri(x1 + .5, y1 + 4, 7, -78, MID, name="Growth arrow head")
    g.text((x0 + x1) / 2 - 47, (y0 + y1) / 2 - 20, 40, 17, label, 10, INK, True, "r", "m", name="Growth value", check=False)


def market(g, m):
    """The dark headed panel on the right: two short column charts, each with two drivers in rings."""
    panel_open(g, 935.5, 142, 1340, 727, r=36, color="C5C9CE", lw=2.2)
    g.frame(935, 137.5, 403, 27.5, r=15, corners="tr", fill="2C323A", name="Market head")
    g.text(949, 137.5, 380, 27, m["head"], 13, WHITE, anchor="m", name="Market heading")
    for k, (q, top, base) in enumerate(zip(m["charts"], (173, 466), (412, 683))):
        if k:
            g.line(940, 449, 1338, 449, "DDE0E4", 1.0, name="Market divider")
        g.text(954, top, 236, 20, q["name"], 12, MID, True, anchor="m", name="Market name")
        g.text(954, top + 18, 220, 17, q["unit"], 10, INK, italic=True, anchor="m", name="Market unit")
        g.text(1196, top, 142, 20, m["why"], 12, MID, True, "c", "m", name="Driver heading")
        hi = max(v for _, v in q["bars"])
        H = base - top - 48
        pts = []
        for i, (nm, v) in enumerate(q["bars"]):
            x, h = 957 + i * 92.5, H * v / hi
            lit = i == len(q["bars"]) - 1
            g.frame(x, base - h, 51, h, r=16, corners="tr", fill=[(0, "2F6FB3"), (100, "9CC3EC")] if lit else "D3D5D8", ang=90, name="Market column")
            g.text(x - 4, base - h + 6, 59, 20, f"{v:g}" if v >= 10 else f"{v:.1f}", 11, WHITE if lit else "17202A", True, "c", "m", name="Market value")
            g.text(x - 14, base + 4, 79, 18, nm, 10.5, "17202A", True, "c", "m", name="Market year")
            pts.append((x, base - h))
        g.line(950, base + .5, 1200, base + .5, "C9CDD2", 1.0, name="Market floor")
        for i, lab in enumerate(q["steps"]):
            grow(g, pts[i][0] + 53, pts[i][1] + 2, pts[i + 1][0] - 7, pts[i + 1][1] + 13, lab)
        for i, (ic, w) in enumerate(q["drivers"]):
            y = top + 53 + i * 113
            ring_icon(g, 1267, y, 30, ic, MID, "9FC0E6", 2.4, 1.44, 1.2, ang=135)
            g.text(1202, y + 34, 130, 36, w, 11, "454C55", align="c", gap=.92, name="Driver words")


def draw(s, c):
    g = Stage(s)
    st, mk = c["strip"], c.get("market")
    X0, X1, Y0, Y1 = 139.5, (920 if mk else 1314.5), (137.5 if mk else 150), (500.5 if st else 728)
    cx, cy, gap, rb = (X0 + X1) / 2, (Y0 + Y1) / 2, 5.2, 91.5
    ro = 42
    a = math.degrees(math.asin(gap / rb))
    for k, q in enumerate(c["panels"]):
        left, top = k % 2 == 0, k < 2
        xi, xo = (cx - gap, X0) if left else (cx + gap, X1)
        yi, yo = (cy - gap, Y0) if top else (cy + gap, Y1)
        sx, sy = (1 if left else -1), (1 if top else -1)        # from the outer corner inward
        # the outer corner arc, then the straight sides, then the bite
        oc = [(xo + sx * (ro - ro * math.cos(t)), yo + sy * (ro - ro * math.sin(t))) for t in [math.pi / 2 * i / 14 for i in range(15)]]
        bite = [(cx - sx * rb * math.sin(t), cy - sy * rb * math.cos(t)) for t in [math.radians(a + (90 - 2 * a) * i / 20) for i in range(21)]]
        g.poly(oc + [(xi, yo)] + bite + [(xo, yi)], fill=WHITE, line=GREYL, lw=2.2, name=f"Panel {k + 1}")
        big = Y1 - Y0 > 400
        rx = X0 + (52 if mk else 58) if left else X1 - (52 if mk else 56)
        ry = (Y0 + 52 if top else Y1 - 56) if not big else (Y0 + 55 if top else cy + 92)
        ring_icon(g, rx, ry, 32, q["icon"], MID, "9FC0E6", 2.6, 1.5, 1.3, ang=135)
        tx = X0 + (103 if mk else 118) if left else cx + (54 if mk else 99)
        tw = ((xi - 14 if big else cx - 82) - tx) if left else (X1 - 92 - tx)
        body = "\n".join("- " + p.replace("\n", "\v") for p in q["points"])
        flat = "\n".join("- " + p.replace("\n", " ") for p in q["points"])
        pt, aft = (11.5 if mk else 12), 4.5 if big else 2.5
        need = g.height(flat, pt, tw, 1.0, aft, 18)
        room = cy - Y0
        low = 78 if big else 21                                  # how far under the middle line the lower heads start
        if need + 54 > room - (14 if top else low - 6):
            WARN.append(f"FIT panel '{q['head']}': needs {need + 54:.0f}, has {room - (14 if top else low - 6):.0f}")
        ty = Y0 + (34 if big else 16) if top else cy + low
        g.text(tx, ty, tw + (0 if mk else 60), 24, q["head"], 14 if mk else 14.5, DARK, True, anchor="m", name="Panel heading")
        g.text(tx, ty + 30, tw, room - 50, body, pt, INK, after=aft, ind=18, mark_color=MID if mk else INK, name="Panel points", check=False)
    shadow(g.disc(cx, cy, 76, fill=[(0, "3A7CC4"), (100, "2561A3")], ang=90, name="Theme disc"), 6, 2, 90, 18)
    g.text(cx - 64, cy - 60, 128, 120, c["disc"], 13, WHITE, True, "c", "m", gap=.95, name="Theme")
    if mk:
        market(g, mk)
    if st:
        g.frame(141, 538, 252, 187, r={"tr": 34, "bl": 34}, corners="tr bl", fill=PALE_, name="Strip lead panel")
        panel_open(g, 139.5, 538, 1311, 726.5, r=36)
        g.text(157, 545, 226, 24, st["head"], 14.5, DARK, True, anchor="m", name="Strip heading")
        g.text(157, 571, 226, 150, st["text"], 12, INK, gap=.99, name="Strip words")
        I = st["items"]
        cells = {3: [(413, 460, 588), (615, 671, 922), (954, 1014, 1306)], 2: [(420, 474, 840), (886, 940, 1300)]}[len(I)]
        for i, q in enumerate(I):
            xi, xt, xe = cells[i]
            g.icon(q["icon"], xi - 2, 564, 46, [SKY, MID], 1.35, 315)
            nh = q["head"].count("\n") + 1
            nh = max(nh, sum(lines(t, 12, (xe - xt) / K, True) for t in q["head"].split("\n")))
            g.text(xt, 563, xe - xt, 21 * nh, q["head"], 12, MID, True, gap=.92, name="Example heading")
            g.text(xt, 563 + 19 * nh + 1, xe - xt, 158 - 19 * nh, q["text"], 12, INK, name="Example words")
            if i:
                g.line(cells[i][0] - 16.5, 568, cells[i][0] - 16.5, 710, "C9CDD2", .9, name="Example divider")
    page_tab(g, c, c["tab_icon"], c["no"], c["side"])


make("four_quarters_disc", draw, [CONTENT, ALT, STRESS], os.path.dirname(os.path.abspath(__file__)), NOTES)
