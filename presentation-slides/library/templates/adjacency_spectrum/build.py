"""Adjacency spectrum: services sit in order on one long double arrow, grouped by thin walls that run down through the page, and
each band below shows where a type of company starts and how far it has spread. The one idea: the bands share the scale of the
arrow above, so a reach line can be read straight up to the services it covers. Takes 3 to 4 groups and 2 to 4 bands."""
import os
import sys
sys.path[:0] = [os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "..", "tool", "kits")]
from av_slides import *

G = lambda name, *items: dict(name=name, items=[dict(icon=i, text=t) for i, t in items])  # noqa: E731
CONTENT = {
    "title": "Bike Shops Sit Close to Repair, Touring and Hire", "sub": "Companies start at one point of a ride and then add the service that sits next to it",
    "tab_icon": "bike", "no": 51, "side": "r", "report": "Cycling Services Report  |  Month Year",
    "source": "**Source:** Add source\n**Note:** (1) The city pays for fleet work, not the rider (2) Co D will open two shops of its own next spring\n(3) Co E earns half of its sales from parts (4) Co C runs its tours with a travel partner",
    "head": "What a rider pays for",
    "groups": [G("Buy a bike", ("store", "New bikes,\nhelmets\nand lights"), ("tag", "Used bikes\nand swaps")), G("Keep it running", ("wrench", "Yearly\nservice"), ("package", "Parts and\ntyres"), ("battery-charging", "Battery\ncare")),
               G("Ride with others", ("map", "Day tours"), ("users-round", "Clubs and\nlessons")), G("Rent one", ("smartphone", "Hire by the hour\nor by the month"))],
    "bands": [
        {"lead": "Tours first:", "text": "Thirty years ago these companies only led tours. Today they also sell and mend the bikes", "from": .55, "to": 7.0, "plates": [{"at": 5.35, "names": [("Co A", 1), ("Co B", 3), ("Co C", 6)], "note": "(4)"}]},
        {"lead": "Hire first:", "text": "These began with bikes by the hour and now lead tours and mend bikes as well", "from": 1.7, "to": None, "plates": [{"at": 7.0, "names": [("Co F", 5), ("Co G", 9)]}]},
        {"lead": "Repair first:", "text": "Workshops that keep city fleets on the road^(1)^ now teach riders to mend their own", "from": 1.4, "to": 6.1, "plates": [{"at": 2.25, "names": [("Co D", 0)], "note": "(2)"}, {"at": 4.15, "names": [("Co E", 11)], "note": "(3)"}]}]}
ALT = {
    "title": "From a Broken Tap to a New Kitchen in Nine Steps", "sub": "Four kinds of company stand along the way, and few of them cover more than half of it",
    "tab_icon": "house", "no": 111, "side": "r", "report": "Home Services Report  |  Month Year", "source": "**Source:** Add source\n**Note:** (1) Only for loans above Rs 100,000 (2) Includes paint and tiles",
    "head": "What a home owner pays for",
    "groups": [G("Products^(2)^", ("store", "Shops and\nshowrooms"), ("package", "Own brand\nproducts")), G("Repair work", ("wrench", "Plumbing"), ("plug", "Electric\nwork"), ("paint-roller", "Paint and\nfinish"), ("hammer", "Large\nrepairs")),
               G("Design", ("ruler", "Plans and\nlayouts")), G("Finance", ("banknote", "Repair\nloans"), ("shield-check", "Home cover"))],
    "bands": [
        {"lead": "Repair groups", "text": "earn the most from each visit, and now sell paint and plan whole rooms", "from": .3, "to": 6.3, "plates": [{"at": 3.3, "names": [("Co A", 1), ("Co B", 3), ("Co C", 6), ("Co D", 8)]}]},
        {"lead": "Shops", "text": "send a fitter with every large order, but lose money on that visit", "from": None, "to": 3.0, "plates": [{"at": .5, "names": [("Shop A", 5), ("Shop B", 9)]}]},
        {"lead": "Lenders", "text": "pay the repair company directly^(1)^", "from": 5.4, "to": 8.0, "plates": [{"at": 7.3, "names": [("Bank A", 0)]}]},
        {"lead": "Designers", "text": "work alone and pass each job on for a small fee", "from": 5.0, "to": 6.9, "plates": [{"at": 6.0, "names": [("Studio A", 11)]}]}]}
STRESS = dict(CONTENT, title="Long Words in Each Service and Band Show What This Page Holds", groups=[
    G("Buy a bike", ("store", "New bikes,\nhelmets and\nlights"), ("tag", "Used bikes\nand swaps")), G("Keep it running", ("wrench", "Yearly service\nat home"), ("package", "Parts and\ntyres"), ("battery-charging", "Battery\ncare")),
    G("Ride with others or rent one", ("map", "Day tours with\na guide"), ("users-round", "Clubs and\nlessons"), ("smartphone", "Hire by hour\nor month"))],
    bands=[dict(CONTENT["bands"][0], text="Thirty years ago these companies only led tours. Today they also sell and mend the bikes, and rent them by the hour", to=7.7), CONTENT["bands"][2]])

NOTES = ("Groups: 3 or 4, 6 to 9 services in all. Bands: 2 to 4. In a band, from, to and at are places on the service scale: 0 is the first service, 1 the second, "
         "and halves fall between. None for from or to means the line ends at the plate. Plates: up to 4 names each.")

X0, X1, HX = 156, 1338, 139


def draw(s, c):
    g = Stage(s)
    page_tab(g, c, c["tab_icon"], c["no"], c["side"])
    GR = c["groups"]
    wt = [1.55 + .52 * len(q["items"]) for q in GR]
    W = X1 - X0
    walls, xs, span, x = [], [], [], X0
    for q, w in zip(GR, wt):
        w = W * w / sum(wt)
        m = len(q["items"])
        pad = 34 / m
        a0 = x + pad + (30 if not xs else 0)              # the first and last service stand clear of the arrow heads
        a1 = x + w - pad - (30 if len(span) == len(GR) - 1 else 0)
        xs += [a0 + (a1 - a0) * (i + .5) / m for i in range(m)]
        span.append((x, x + w))
        x += w
        walls.append(x)
    walls = walls[:-1]

    def at(v):
        k = int(v)
        nxt = xs[k + 1] if k + 1 < len(xs) else X1 - 20
        return xs[k] + (v - k) * (nxt - xs[k])
    # the frame and its head
    panel_open(g, HX + 1, 130, 1352, 727, r=38, color="C5C9CE", lw=2.2)
    g.frame(HX, 126.5, X1 - HX, 33.5, r=17, corners="tr", fill="2C323A", name="Spectrum head")
    g.text(X0, 126.5, 900, 33, c["head"], 14.5, WHITE, True, anchor="m", name="Spectrum heading")
    B = c["bands"]
    n = len(B)
    y0, y1, gp = 359, 702, 5
    bh = (y1 - y0 - gp * (n - 1)) / n
    for i in range(n):
        g.rect(X0, y0 + i * (bh + gp), W, bh, fill="E4ECF6", name=f"Band {i + 1}")
    for x in walls:
        g.line(x, 170, x, 355.5, "C5C9CE", 2.2, name="Group wall")
        for i in range(n):                               # a wall gives way where the sentence of the band runs over it
            y = y0 + i * (bh + gp)
            q = B[i]
            end = 223 + (width(q["lead"] + " ", 12.5, True) + width(plain(q["text"]), 12.5)) * K * 1.05
            cutout = end > x - 8
            g.line(x, y + (0 if not cutout else 42 if bh >= 90 else 33), x, y + bh, "BFD2E8", 2.2, name="Group wall in band")
    # the scale
    cy = 243.5
    for sg, x in ((1, 178), (-1, 1333)):
        h = g.poly([(x + sg * 17, cy - 15), (x, cy), (x + sg * 17, cy + 15)], close=False, line="9DBCE0", lw=5.6, name="Scale head")
        h._element.spPr.find(qn("a:ln")).set("cap", "rnd")
    g.line(181, cy, 1330, cy, "9DBCE0", 5.6, name="Scale")
    k = 0
    for q, (a, b) in zip(GR, span):
        g.text(a + 4, 177, b - a - 8, 24, q["name"], 13.5, "3A414A", True, "c", "m", name="Group name")
        for it in q["items"]:
            x = xs[k]
            g.disc(x, cy, 38.5, fill=WHITE, name="Service gap")
            ring_icon(g, x, cy, 33.5, it["icon"], MID, "9DBCE0", 3.0, 1.5, 1.45, ang=45)
            tw = 132 if len(q["items"]) > 1 else 170
            g.text(x - tw / 2, 288, tw, 66, it["text"], 12.5, INK, align="c", gap=.93, name="Service name")
            k += 1
    for i, q in enumerate(B):
        y = y0 + i * (bh + gp)
        small = bh < 90
        pin(g, 193, y + (29 if not small else 25), 20 if not small else 18.5, str(i + 1), "1F5490", "7FA8D6", 20 if not small else 18)
        g.text(223, y + (18 if not small else 8), 1105, 24, f"**[[{q['lead']}]]** {q['text']}", 12.5, INK, anchor="m", name="Band words")
        ly = y + (74.5 if not small else 55)
        if n == 2:
            ly = y + bh * .62
        ph = 37 if not small else 34
        plates = []
        for p in q["plates"]:
            c0 = at(p["at"])
            ha, hb = next((s_ for s_ in span if s_[0] <= c0 <= s_[1]), span[-1])          # the home column holds the whole plate
            for ms, pt, sep in ((21, 11.5, 14), (19, 11.5, 12), (17, 11, 10), (15, 10.5, 8), (14, 10, 7)):
                ws = [g.plate_w(t, z, pt, ms) for t, z in p["names"]]
                ws[-1] += width(p.get("note", ""), pt * .7) * K
                w = sum(ws) + sep * (len(ws) - 1) + 20
                if w <= hb - ha - 18:
                    break
            else:
                WARN.append(f"FIT plate wider than its column: {p['names'][0][0]}")
            x = min(max(c0 - w / 2, max(ha + 9, 226)), hb - w - 9)
            plates.append((x, w, p, ws, ms, pt, sep))
        xa = at(q["from"]) if q["from"] is not None else plates[0][0]
        xb = at(q["to"]) if q["to"] is not None else plates[-1][0] + plates[-1][1]
        g.line(xa + 3, ly, xb - 3, ly, "A7AEB7", 3.6, name="Reach line")
        for on, sg, x in ((q["from"] is not None, 1, xa), (q["to"] is not None, -1, xb)):
            if on:
                h = g.poly([(x + sg * 9.5, ly - 8.5), (x, ly), (x + sg * 9.5, ly + 8.5)], close=False, line="A7AEB7", lw=3.6, name="Reach head")
                h._element.spPr.find(qn("a:ln")).set("cap", "rnd")
        for x, w, p, ws, ms, pt, sep in plates:
            g.pill(x, ly - ph / 2, w, ph, r=8, fill=WHITE, line="A7AEB7", lw=1.7, name="Name plate box")
            xx = x + 11
            for i_, ((t, z), ww) in enumerate(zip(p["names"], ws)):
                g.logo(xx, ly - 15, ww + 2, 30, t, z, align="l", pt=pt, ms=ms, caps=False, note=p.get("note", "") if i_ == len(ws) - 1 else "")
                xx += ww + sep


make("adjacency_spectrum", draw, [CONTENT, ALT, STRESS], os.path.dirname(os.path.abspath(__file__)), NOTES)
