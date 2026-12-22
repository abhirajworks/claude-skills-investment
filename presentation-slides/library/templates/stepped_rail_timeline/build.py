"""Stepped rail timeline: one thick rail climbs a step at each period and runs off the right edge, and deals hang below it on
thin stems. The one idea: the rail rises because the money rose, and the newest period opens into a large grey panel with room
for more deals. Takes 2 to 4 periods, 1 to 2 stems in the last one, 1 to 4 deals on a stem."""
import os
import sys
sys.path[:0] = [os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "..", "tool", "kits")]
from av_slides import *

D = lambda date, size, a, b, note="": dict(date=date, size=size, a=a, b=b, note=note)  # noqa: E731
CONTENT = {
    "title": "Money for City Bike Hire has Come in Three Waves", "sub": "The third wave is the largest so far, with more than Rs 61 bn raised in two years",
    "tab_icon": "bike", "no": 27, "side": "l", "report": "Industry Report  |  Month Year",
    "source": "**Source:** Add source\n**Note:** (1) Ride C and Ride K also earn from scooter hire (2) Ride B is owned by Fund D and Fund F together",
    "callout": "The first money paid for bikes and docks. Later rounds paid for batteries and for the right to run in more cities, and in the last wave two firms were bought outright",
    "periods": [
        {"name": "2014 to 2016", "stems": [[D("Mar 14", "Rs 0.8 bn", "Fund A", "Ride A"), D("Sep 15", "Rs 1.7 bn", "Fund B", "Ride D"), D("Jun 16", "Rs 2.6 bn", "Fund D", "Ride B", "(2)")]]},
        {"name": "2018 to 2020", "stems": [[D("Jan 18", "Rs 6.2 bn", "Fund C", "Ride C", "(1)"), D("Oct 19", "Rs 3.9 bn", "Fund F", "Ride B", "(2)"), D("Jul 20", "Rs 8.4 bn", "Fund G", "Ride E")]]},
        {"name": "2024 and 2025", "stems": [
            [D("Feb 24", "Rs 7.5 bn", "Fund H", "Ride C", "(1)"), D("Apr 24", "Bought outright", "Group N", "Ride F"), D("Aug 24", "Rs 18.2 bn", "Fund K", "Ride D"), D("Nov 24", "Rs 5.1 bn", "Fund J", "Ride H")],
            [D("Jan 25", "Rs 9.6 bn", "Fund L", "Ride K", "(1)"), D("Mar 25", "Sum not public", "Fund M", "Ride J"), D("Jun 25", "Bought outright", "Group N", "Ride L"), D("Oct 25", "Rs 21.0 bn", "Fund F", "Ride B", "(2)")]]}]}
ALT = {
    "title": "Ferry Operators Raise Money Rarely and in Small Sums", "sub": "Only five rounds closed in nine years, and two of them went to the same firm",
    "tab_icon": "ship", "no": 33, "side": "l", "report": "Industry Report  |  Month Year", "source": "**Source:** Add source",
    "callout": "Most ferry lines belong to the towns, so private funds find few shares for sale. Both rounds of Ferry A paid for quiet electric boats",
    "periods": [
        {"name": "2017 to 2019", "stems": [[D("May 17", "Rs 1.1 bn", "Fund A", "Ferry A"), D("Nov 18", "Rs 0.7 bn", "Fund B", "Ferry B")]]},
        {"name": "2020 to 2025", "stems": [[D("Feb 21", "Rs 2.2 bn", "Fund C", "Ferry C"), D("Sep 23", "Rs 3.4 bn", "Fund G", "Ferry A"), D("Aug 25", "Rs 0.9 bn", "Fund H", "Ferry D")]]}]}
STRESS = {
    "title": "Four Periods Took Home Batteries from Small Cheques to Large Deals", "sub": "The last period brought more money than the first three together, and it also saw the first full sales of whole firms",
    "tab_icon": "battery-charging", "no": 48, "side": "l", "report": "Industry Report  |  Month Year",
    "source": "**Source:** Add source\n**Note:** (1) Part of the sum went to the founders (2) Cell B is owned by Fund D and Fund F together",
    "callout": "The first cheques were small. The sums grew once the cells had lasted for ten years in the field",
    "periods": [
        {"name": "2011 to 2013", "stems": [[D("Oct 11", "Rs 0.3 bn", "Fund A", "Cell A"), D("Jun 13", "Rs 0.9 bn", "Fund B", "Cell B")]]},
        {"name": "2014 to 2017", "stems": [[D("Apr 15", "Rs 2.1 bn", "Fund C", "Cell C"), D("Sep 17", "Rs 4.4 bn", "Fund D", "Cell B", "(2)"), ]]},
        {"name": "2018 to 2021", "stems": [[D("Mar 18", "Rs 3.2 bn", "Fund E", "Cell D"), D("Dec 19", "Rs 6.8 bn", "Fund F", "Cell E", "(1)"), D("May 21", "Rs 5.6 bn", "Fund G", "Cell F")]]},
        {"name": "2022 to 2025", "stems": [
            [D("Jan 22", "Rs 8.1 bn", "Fund H", "Cell G", "(1)"), D("Jul 22", "Rs 3.7 bn", "Fund J", "Cell H"), D("Nov 22", "Rs 16.5 bn", "Fund K", "Cell D"), D("Apr 23", "Bought outright", "Group N", "Cell J")],
            [D("Oct 23", "Rs 4.9 bn", "Fund L", "Cell K", "(1)"), D("Feb 24", "Bought outright", "Group N", "Cell L"), D("Sep 24", "Sum not public", "Fund M", "Cell M"), D("Jun 25", "Rs 11.3 bn", "Fund F", "Cell B", "(2)")]]}]}

NOTES = ("Periods: 2 to 4, the last one is the grey panel. Stems: 1 in each early period, 1 or 2 in the last. Deals on a stem: up to 3 early, up to 4 in the last. "
         "Names are neutral plates: put a logo over each one if you have the right to use it. Words in the box at the top: up to 30.")

PX0, PX1, PY0, PY1, TOPY, R, LW = 803, 1304, 138, 734, 187.5, 27, 6.3
PANEL = "E4E6E9"


class Mark(int):
    """The number of a sample mark with its own colour, so that two firms never look the same."""
    color = None


class Plates(Stage):
    def logo(self, x, y, w, h, text, k=0, color=None, **kw):
        return super().logo(x, y, w, h, text, int(k), color or getattr(k, "color", None), **kw)


def marks(c):
    """One mark for each firm on the page: buyers in blue and grey, the firms they pay in teal, and never the same form at both ends of an arrow."""
    ev = [e for p in c["periods"] for st in p["stems"] for e in st]
    M, pay = {}, {}
    for e in ev:
        pay.setdefault(e["b"], []).append(e["a"])
    for names, tone in ((dict.fromkeys(e["a"] for e in ev), None), (pay, HUE["teal"][0])):
        used = []
        for i, nm in enumerate(names):
            bad = {int(M[a]) for a in pay[nm]} if nm in pay else set()
            order = [(i * 5 + (2 if tone else 0) + j) % 12 for j in range(12)]
            k = next((q for q in order if q not in used and q not in bad), None)
            M[nm] = Mark(k if k is not None else order[0])
            M[nm].color = tone if k is not None else "8A4B12"
            used.append(int(M[nm]))
    return M


def go(g, x, y, down=False):
    g.icon("arrow-down" if down else "arrow-right", x - 13, y - 13, 26, MID, 2.0, name="Deal arrow")


def draw(s, c):
    g, MK = Plates(s), marks(c)
    P = c["periods"]
    n = len(P)
    g.frame(PX0, PY0, PX1 - PX0, PY1 - PY0, r=16, fill=PANEL, name="Latest period panel")
    # rail levels and risers
    step = {2: 99, 3: 102, 4: 72}[n]
    lev = [TOPY + step * (n - 1 - i) for i in range(n)]
    W = {2: 520, 3: 365, 4: 243}[n]
    rise = [PX0 - 50 - W * (n - 2 - i) for i in range(n - 1)]
    left = [rise[0] - W] + rise[:-1]
    stem = [left[i] + W * (.60 if n == 2 else .64 if i == 0 and n == 3 else .51 if n == 3 else .52) for i in range(n - 1)]
    for i in range(n - 1):
        w = 187 if n < 4 else 160
        g.frame(stem[i] - w / 2, lev[i] - 48, w, 50, r=16, corners="tl tr", fill=PANEL, name="Period tab")
        g.text(stem[i] - w / 2, lev[i] - 45, w, 40, P[i]["name"], 14, DARK, True, "c", "m", name="Period")
    g.text(PX0, 148, PX1 - PX0, 24, P[-1]["name"], 14, DARK, True, "c", "m", name="Period")
    pts = [(0, lev[0])]
    for i in range(n - 1):
        x = rise[i]
        pts += arc(x - R, lev[i] - R, R, 90, 0, 12) + arc(x + R, lev[i + 1] + R, R, 180, 270, 12)
    pts.append((1400, TOPY))
    # stems first, so the rail and the dots sit on top
    todo = []
    for i, p in enumerate(P):
        last = i == n - 1
        k = len(p["stems"])
        for j, ev in enumerate(p["stems"]):
            m = len(ev)
            if last:
                x = PX0 + (PX1 - PX0) * ((j + 1) * .5 - .084 if k == 2 else .34)
                y0, gap = (260, 131) if m > 3 else (282, min(158, 400 / max(1, m - 1)))
            else:
                x = stem[i]
                stacked = n > 2 and (i == 0 or n == 4)
                y0, gap = (lev[i] + 57 if stacked else lev[i] + 76), (121 if stacked else 106 if n == 3 else 144)
                if n == 4:
                    y0, gap = lev[i] + 62, 122
            ys = [y0 + gap * q for q in range(m)]
            g.line(x, lev[i], x, ys[-1], "AEB3BA" if last else "C9CCD1", 2.2, name="Stem")
            todo.append((x, ys, ev, last, k, i))
    shadow(g.poly(pts, close=False, line=MID, lw=LW, name="Rail"), 9, 8, 60, 20)
    for x, ys, ev, last, k, i in todo:
        g.disc(x, lev[i], 14, fill=WHITE, name="Play ring")
        g.disc(x, lev[i], 10.6, fill="2C323A", name="Play disc")
        g.tri(x + .8, lev[i], 5.6, 0, WHITE, name="Play mark")
        for y, e in zip(ys, ev):
            g.disc(x, y, 7.4, fill=PANEL if last else WHITE, name="Deal dot ring")
            g.disc(x, y, 5.4, fill="3A4048", name="Deal dot")
            below = last and k == 2
            ty = y - 29 if below else y - 19
            g.text(max(4, x - 160), ty, min(144, x - 20), 40, f"**{e['date']}**\n{e['size']}", 12.5, INK, align="r", gap=.95, name="Deal date and size")
            a, b = e["a"], e["b"]
            ka, kb, nt = MK[a], MK[b], e["note"]
            if below:
                g.deal(x - 15, y + 25, a, b, ka, kb, 10.8, 17, "r", gap=4, aw=20, note=nt)
            elif not last and n > 2 and (i == 0 or n == 4) and y < 650:
                g.logo(x + 16, y - 14, 100, 28, a, ka, align="l", pt=12, caps=False)
                go(g, x + 50, y + 28, True)
                g.logo(x + 16, y + 43, 112, 28, b, kb, align="l", pt=12, caps=False, note=nt)
            else:
                tight = n == 3 and not last
                g.deal(x + 14, y, a, b, ka, kb, 10.5 if tight else 13, 17 if tight else 26, "l", gap=3 if tight else 9, aw=19 if tight else 24, note=nt)
    w = 573 if n < 4 else 398
    shadow(g.pill(137.5, 139, w, 70, r=17, fill=WHITE, line=MID, lw=2.2, name="Reading box"), 6, 5, 50, 32)
    g.text(157, 141, w - 38, 66, c["callout"], 12.5, INK, anchor="m", gap=.93, name="Reading")
    page_tab(g, c, c["tab_icon"], c["no"], c["side"])


make("stepped_rail_timeline", draw, [CONTENT, ALT, STRESS], os.path.dirname(os.path.abspath(__file__)), NOTES)
