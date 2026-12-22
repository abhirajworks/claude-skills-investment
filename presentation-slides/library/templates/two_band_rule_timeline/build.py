"""Two band rule timeline: seven periods stand on one axis arrow, the world rules hang from the band on top and the local rules from a second band that starts
later. The one idea: the second band starts where the local story starts, so the gap in time is seen as a gap on the page, and a flared note fills it."""
import os
import sys
sys.path[:0] = [os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "..", "tool", "kits")]
from av_slides import *

CONTENT = {
    "title": "Our rules on bathing water have almost caught up with those abroad", "no": 15, "source": "Source: Add source. Illustrative dates", "periods": ["1985 to 1990", "1991 to 1996", "1997 to 2002", "2003 to 2008", "2009 to 2014", "2015 to 2020", "2021 to Today"],
    "band1": "Rules abroad on bathing water", "band2": "Rules in our own country", "start": 3, "turn": 4,
    "world": [["Limit on oil from small boats (1985)", "Water of twelve lakes is tested every week in summer (1987)", "No ship may drop waste near a beach (1989)", "Blue sign for clean beaches (1990)"], ["Map of all swimming places (1992)", "Boats with a toilet need a tank (1994)", "First summer without a closed beach (1996)"], ["Radio warning within one day (1999)", "Soap is banned at beach showers (2002)"], ["Test results go on the web (2004)", "Large towns build a tank for heavy rain (2007)"],
              ["Colour signs at every beach (2009)", "Less salt on roads near a lake (2012)", "Fines go to the beach that was hurt (2014)"], ["Drones look for algae (2016)", "Farms leave grass beside rivers (2018)", "Tests take two hours and not two days (2019)", "Thin plastic bags are banned (2020)"], ["Swimming in city rivers is allowed again (2021)", "One set of colours for all countries (2023)", "Old ship paint is banned (2024)", "Rivers get a legal right to be clean (2025)"]],
    "local": [["First test at three lakes (2005)", "The health office may close a beach for one week (2008)"], ["All 140 bathing places are tested once in each summer month (2010)", "Warning signs must be in four languages (2013)"], ["Large towns have to build a tank for heavy rain (2016)", "Each result is on the phone by the same evening (2019)"], ["A beach with three bad tests stays closed (2022)", "**Each town needs a plan, a budget and a named person** (2024)"]],
    "gap": "The country had no rules of its own on bathing\nwater before 2005", "turn_words": "2010 was the turning point. From that summer on every place\nwas tested, and not only the three best known lakes"}
ALT = dict(CONTENT, title="Rules for home batteries came first abroad and then in our market", no=16, periods=["2005 to 2009", "2010 to 2014", "2015 to 2018", "2019 to 2022", "2023 to Today"], band1="Rules abroad on home batteries", band2="Rules in our market", start=2, turn=3,
           world=[["First test for small cells (2006)", "Safe transport rule for all battery types (2008)", "Recycling duty for makers (2009)"], ["Fire test for packs in homes (2011)", "Shared plug for solar and battery (2013)"], ["Rule for power sent back to the grid (2016)", "Label with the true size after five years (2018)"], ["Common fire code for homes (2020)", "Battery passport is agreed (2022)"], ["Passport becomes a duty (2024)", "Second use of car cells is allowed in homes (2025)"]],
           local=[["First guide for fitters (2016)", "Small grants in two regions (2018)"], ["Fire code for homes follows the code abroad (2021)", "Fitters need a licence (2022)"], ["Grid firms must pay for power that homes send back (2023)", "**Low cost loans** for homes with solar panels (2025)"]],
           gap="Our market had no rules of its own for home\nbatteries until 2016", turn_words="2021 was the turning point, when homes got a\nfire code of their own")
STRESS = dict(CONTENT, title="An early start for the second band shows how the note gives way", start=2, turn=5, local=[["First count of swimmers at two lakes (1998)", "Boats must slow down near a beach (2001)"]] + CONTENT["local"], gap="The country had no rules of its own on\nbathing water before 1998", turn_words="2016 was the turning point\nfor the larger towns")

NOTES = ("periods: 5 to 7. world: one list of 2 to 4 rules for each period. start: the first period of the second band (at least 2), local: one list for each period from there. turn: the first period inside the lit frame. "
         "gap: two short lines in the note. A rule takes up to 5 short lines, with its year in brackets.")


def draw(s, c):
    g = Stage(s)
    page_plain(g, c, c["no"])
    g.icon("house", 1344.5, 17, 17, MID, 1.5, name="Home mark")
    P = c["periods"]
    n = len(P)
    x0, x1 = 39.5, 1361
    w = (x1 - x0) / n
    X = [x0 + i * w for i in range(n + 1)]
    band, y1, ya = 143, 677, 404.5
    k, t = c["start"], c["turn"]
    pale = HUE["blue"][3]
    g.rect(X[t], 505, X[n] - X[t] - 1, y1 - 505, fill="DCE9F7", name="Turning point ground")
    for i in range(n):
        g.line(X[i], 180, X[i], 732, "B4B7BB", .9, dash="dash", name="Period rule")
    g.line(x0, ya, x1, ya, "B4B7BB", .9, dash="dash", name="Middle rule")
    def arrow_band(x, y, h, xe, f, words_, tip=17, pt=14.5, name="Band"):
        g.poly([(x, y), (xe - tip, y), (xe, y + h / 2), (xe - tip, y + h), (x, y + h)], fill=f, ang=0, name=name)
        if words_:
            g.text(x + 11, y, 600, h, words_, pt, "22282F", anchor="m", name=name + " words")
    arrow_band(X[0] + 1, band, 33.5, x1, [(0, "F3BDB1"), (100, "FBE4DF")], c["band1"], name="World band")
    arrow_band(X[k] + 1, 415, 33.5, x1, [(0, "B4D0F0"), (100, "D9E7F8")], c["band2"], name="Local band")
    ww = w - 24
    lists = [("\n".join("- " + q for q in items), h) for part, h in ((c["world"], 214), (c["local"], 164)) for items in part]
    for pt, gp, af in (((12.5, 1.02, 10),) if n < 6 else ()) + ((11, .97, 6), (10.5, .95, 5), (10, .94, 3.5)):
        if all(g.height(t_, pt, ww, gp, af, 13) <= h for t_, h in lists):       # one text size for every list on the page
            break
    def rules(i, items, y, h, mark):
        t_ = "\n".join("- " + q for q in items)
        g.text(X[i] + 12, y, ww + 2, h, t_, pt, "2B3138", gap=gp, after=af, ind=13, mark="\u2022", mark_color=mark, name="Rules")
    for i, q in enumerate(c["world"]):
        rules(i, q, 184, 214, CORAL)
    for i, q in enumerate(c["local"]):
        rules(k + i, q, 510, 164, MID)
    # the turning point
    g.rect(X[t] + .5, 456, X[n] - X[t] - 1.5, 49.5, fill=WHITE, line=CORAL, lw=1.4, name="Turning point frame")
    g.text(X[t] + 8, 456, X[n] - X[t] - 16, 49.5, c["turn_words"], 13, HUE["coral"][0], True, "c", "m", gap=.93, name="Turning point words")
    # the note in the gap, with a flare toward the second band
    xa, xb = X[0] + 18, X[k] - 58
    ym, half, big = 540, 32.5, 82
    e = [(xb + (X[k] - 5 - xb) * u, ym - half - (big - half) * u ** 2.3) for u in [i / 16 for i in range(17)]]
    g.poly(e + [(a, 2 * ym - b) for a, b in reversed(e)], fill=[(0, "8FBCEB"), (45, "C2DAF4", 85), (100, "F2F7FD", 0)], ang=0, name="Note flare")
    g.rect(xa, ym - half, xb - xa, 2 * half, fill=WHITE, line="A9CBEE", lw=1.5, name="Note frame")
    small = xb - xa < 400
    g.text(xa + 8, ym - half, xb - xa - 16, 2 * half, c["gap"].replace("\n", " ") if small else c["gap"], 14.5 if not small else 13, "22282F", align="c", anchor="m", gap=.98, name="Note words")
    # the axis
    y, h, xe = 677, 55, 1388
    g.poly([(X[0] + 1.5, y), (xe - 27, y), (xe, y + h / 2), (xe - 27, y + h), (X[0] + 1.5, y + h)], fill=[(0, "6FC2B8"), (100, "A9DCD5")], name="Axis arrow", ang=0)
    for i in range(1, n):
        g.line(X[i], y, X[i], y + h, "4F9E95", .9, dash="dash", name="Axis rule")
    for i, q in enumerate(P):
        g.text(X[i] + 11, y, w - 12, h, q, 14.5, "10312E", True, anchor="m", name="Period")


make("two_band_rule_timeline", draw, [CONTENT, ALT, STRESS], os.path.dirname(os.path.abspath(__file__)), NOTES)
