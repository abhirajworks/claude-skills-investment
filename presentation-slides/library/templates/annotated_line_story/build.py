"""Annotated line story.
Idea: one long line on top with its story written on it, then a second, shorter story as a three-step track beside a dark
panel, then the lessons. Takes 20 to 55 years, up to 7 notes, 2 to 4 track steps, 2 or 3 panel lines."""
import os
import sys
sys.path[:0] = [os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "..", "tool", "kits")]
from av_charts import *

CONTENT = dict(
    title="City metros: from one harbour line to trains in 31 cities", sub="State money, one shared ticket and longer hours built the network",
    tag="Growth of city metros", tag2="Trips on all metro lines in the year (Mn)", start=1978,
    values=[18, 26, 39, 47, 58, 74, 96, 118, 151, 188, 240, 296, 352, 410, 468, 505, 391, 452, 520, 588, 634, 671, 702, 716, 731, 768, 812, 874, 951, 1016, 1048, 985, 1102, 1264, 1455, 1692,
            1985, 2310, 2640, 2905, 3180, 3342, 2420, 2610, 2985, 3260, 3480],
    shown=[1978, 1982, 1985, 1987, 1992, 1994, 1996, 1999, 2001, 2004, 2006, 2008, 2011, 2013, 2015, 2017, 2019, 2020, 2022, 2024],
    events=[dict(x=25, y=166, w=150, at=1977.3, head="1969-74", text="Workers dig the first harbour tunnel"),
            dict(x=77, y=239, w=130, at=1979.2, head="1979", text="Second line opens"),
            dict(x=292, y=168, w=200, at=1990, head="1989-90", points=["The state pays half of the cost of each new line", "Ten cities plan a metro"]),
            dict(x=503, y=172, w=202, at=1994.4, to=2001.4, head="Shared ticket years", points=["One card pays for metro, bus and ferry", "Homes and offices rise above the stations"]),
            dict(x=716, y=184, w=96, at=2003, head="Night trains\nstart"),
            dict(x=842, y=142, w=200, at=2009, head="A year of strikes", points=["Drivers win shorter shifts, and the cities order the first trains without a driver"]),
            dict(x=1070, y=0, w=258, at=2014, to=2023.6, under=True, head="Longer lines, smaller towns", text="Lines reach the airports, and trams bring riders in from towns nearby")],
    end_tag="31 cities\n3.5 Bn trips",
    track_head="Second story: how shops came to the stations",
    track=[dict(when="2005-07", icon="trending-up^store", head="A quick start", points=["Two bakeries rent the first forty kiosks", "Rents double in two years", "Each new line plans shops"]),
           dict(when="2008-11", icon="door-closed", head="Empty shop floors", points=["Online orders take a fifth of the sales", "Small tenants leave, so the rents fall back"]),
           dict(when="2012 onwards", icon="refresh-cw@check", head="Services move in", points=["Gyms, clinics and parcel desks take the space", "The rent now follows the sales of each tenant"])],
    panel_head="The ferry lines went the same way",
    panel=[("ship^hand-coins", "Ferries carried most of the visitors until the harbour tunnel opened, and the city paid them for each crossing that they ran."),
           ("anchor>banknote", "The owners then ordered nine new boats in the hope of more crossings, with loans that only a full summer could pay back."),
           ("search-check", "Two wet summers ended that plan. One owner bought the others, closed half of the routes and earns a steady return today.")],
    lesson_icon="file-check", lesson_head="Key\nlessons\nlearned",
    lessons=["One ticket brings new riders: | The shared card made each change of line free, so people took the metro for short trips as well",
             "Rent should follow use: | Both the station shops and the ferry lines signed fixed deals in good years, and both had to write them again once people found "
             "other ways to shop and to cross the harbour"],
    note="The next ten years should bring trains without drivers, lines to each large airport, and stations that hold homes and clinics above the tracks.",
    source="Source: sample data for this template. Replace with the real source and date.")
ALT = dict(CONTENT, title="Solar roofs: from one school to a quarter of all homes", sub="A fixed price for spare power started it, and batteries keep it going", start=2000, tag="Growth of solar roofs", tag2="Homes with a solar roof (thousand)",
           values=[2, 3, 5, 9, 14, 22, 37, 61, 96, 142, 205, 288, 371, 402, 415, 590, 780, 1010, 1262, 1494, 1710, 1935, 2180, 2440, 2715],
           shown=[2000, 2003, 2006, 2010, 2012, 2014, 2016, 2018, 2020, 2022, 2024], end_tag="27% of\nall homes",
           events=[dict(x=60, y=168, w=190, at=2000, head="First school roof", points=["One town pays for panels on its school"]),
                   dict(x=380, y=168, w=210, at=2008, head="Fixed price", points=["The state buys all spare power at one price"]),
                   dict(x=1064, y=0, w=236, at=2020.2, to=2023.4, under=True, head="Home batteries", text="Two in three new roofs now come with a battery in the house")],
           track_head="Second story: solar panels on farm land",
           track=[dict(when="2011-15", icon="sprout^sun", head="Panels on poor soil", points=["Farmers rent out fields that give a weak harvest", "The rent is fixed for 25 years"]),
                  dict(when="2016 onwards", icon="refresh-cw@check", head="Crops below panels", points=["Berries and salad grow well in half shade", "One field now earns two incomes"])],
           panel_head="Wind power on roofs did not last",
           panel=[("wind^house", "Small wind wheels for roofs came to the shops in 2004, but most homes stand too low for a steady wind."),
                  ("search-check", "Tests on 200 homes showed one tenth of the promised power, and the last maker closed its plant in 2012.")],
           lessons=["A clear price starts a market: | Families bought their first panels only when they knew what each hour of spare power would earn them",
                    "Test on real homes first: | Wind wheels failed on normal roofs, while the solar trial on one school gave honest figures from the first year and won over the town"],
           note="The next step is to share spare power inside one street, so that a home without a good roof can use it too.")
STRESS = dict(CONTENT, title="City metros: from one harbour line to a network of trains in 31 cities", track=[dict(q, points=[t]) for q, t in zip(CONTENT["track"], ("Two bakeries rent the first forty kiosks", "Online orders take a fifth of the sales", "Gyms, clinics and parcel desks take the space"))] + [dict(when="2021 onwards", icon="sprout", head="Second growth phase", points=["New stations open with a full shop floor"])])
NOTES = ("Annotated line story. values: one a year, 20 to 55 years. shown: the years whose value is printed. events: x, y, w place the words in grid units (105 = 1 inch), "
         "at is the year of the arrow, to makes it a span, under puts the span below the words. track: 2 to 4 steps. panel: 2 or 3 lines.")


def draw(s, c):
    leaf(s, c, 10)
    w1 = tw(c["tag"], 12) + 22
    tag(s, 43, 127, w1, 28, c["tag"], fill=NAVY, color=WHITE, pt=12)
    tag(s, 43 + w1 + 9, 127, tw(c["tag2"], 12) + 26, 28, c["tag2"], fill="D9DBDE", pt=12)
    n = len(c["values"])
    X0, X1, AX = 70, 1310, 308
    p = Plot(X0, X1, AX - 1, 163, 0, max(c["values"]), n)
    xx = lambda yr: X0 + (X1 - X0) * (yr - c["start"]) / (n - 1)  # noqa: E731
    seg(s, 58, AX, 1320, AX, SILVER, 1.25, name="Axis")
    pts = [(p.x(i), p.y(v)) for i, v in enumerate(c["values"])]
    avoid = []
    plans = []
    for q in c["events"]:
        hn = lines_in(q["head"], 13, q["w"], True)
        body = q.get("points") or []
        bn = sum(lines_in(t, 10.5, q["w"] - 22) for t in body) + (lines_in(q["text"], 10.5, q["w"]) if q.get("text") else 0)
        h = hn * lh(13) * .92 + bn * lh(10.5) * .9
        if q.get("under"):
            q = dict(q, y=AX - 11 - 7 - h)
        plans.append((q, hn, bn, h))
        avoid.append((q["x"], q["y"], q["x"] + q["w"], q["y"] + h + (18 if q.get("under") else 15 if q.get("to") else 5)))
    for q, hn, bn, h in plans:
        x = xx(q["at"])
        if not q.get("to") and int(round(q["at"])) not in c["shown"]:
            avoid.append((x - 3, q["y"] + h, x + 3, AX))
    et = (1289, max(163, pts[-1][1] + 7), 91, 40)
    avoid.append((et[0], et[1], et[0] + et[2], et[1] + et[3]))
    texts = [num(v) if c["start"] + i in c["shown"] else None for i, v in enumerate(c["values"])]
    val = smart_labels(s, pts, texts, 10.5, INK, 0, avoid=avoid, bounds=(40, 140, 1345, AX - 2), gap=5)
    curve(s, pts, STEEL, 1.6, name="Value line")
    bubble_tag(s, *et, c["end_tag"], None, "x", fill=STEEL, pt=10.5, r=6)
    for i in range(n):
        slant(s, p.x(i) + 6, AX + 12, c["start"] + i, 10, INK, 40)
    for q, hn, bn, h in plans:
        x, y = xx(q["at"]), q["y"]
        if q.get("to"):
            yy = AX - 11 if q.get("under") else y + h + 9
            dart(s, [(x, yy), (xx(q["to"]), yy)], MID, 1.0, "sysDash", head=not q.get("under"), name="Event span")
        else:
            k = int(round(q["at"])) - c["start"]
            low = AX - 3
            if 0 <= k < n:
                low = min(low, pts[k][1] - 2)
            for b in val.values():
                if b[0] - 3 < x < b[2] + 3 and b[1] < low:
                    low = min(low, b[1] - 3)
            dart(s, [(x, low), (x, y + h + 6)], MID, 1.0, "sysDash", name="Event arrow")
        txt(s, q["x"], y, q["w"], hn * lh(13) * .92, q["head"], 13, "2F5F8E", True, name="Event head", gap=.92)
        yb = y + hn * lh(13) * .92
        if q.get("points"):
            bul(s, q["x"], yb, q["w"], bn * lh(10.5) * .9, q["points"], 10.5, INK, name="Event points", indent=22, lead=.9)
        elif q.get("text"):
            txt(s, q["x"], yb, q["w"], bn * lh(10.5) * .9, q["text"], 10.5, INK, name="Event text", gap=.9)
    seg(s, 35, 357, 1373, 357, DARK, 1.0, name="Section rule")
    # the short track
    box(s, 34, 371, 696, 31, fill=NAVY, name="Track strip")
    txt(s, 44, 371, 676, 31, c["track_head"], 13, WHITE, True, align="c", anchor="m", name="Track strip text")
    m = len(c["track"])
    cw = 696 / m
    ty = 464
    shape(s, [(41, ty - 5), (716, ty - 5), (716, ty - 10), (731, ty), (716, ty + 10), (716, ty + 5), (41, ty + 5)],
          fill=[(0, "E9EEF4"), (24, NAVY), (52, "6F9CCB"), (78, STEEL), (100, SKY)], ang=0, name="Track")
    hmax = max(lines_in(q["head"], 13 if m <= 3 else 12, cw - 10, True) for q in c["track"])
    for i, q in enumerate(c["track"]):
        x = 34 + cw * i + 97 if m <= 3 else 34 + cw * i + 74
        left = 34 + cw * i + 8
        ww = cw - 24
        pt = 11 if m <= 3 else 10.5
        txt(s, x - 80, 404, 160, 20, q["when"], 12.5, DARK, True, align="c", anchor="m", name="Step date")
        ball = disc(s, x, ty, 37, fill=[(0, "DCE7F4"), (100, "7FA3CF")], ang=90, name="Step ball")
        shadow(ball, 4, 1.5, 90, 22)
        ring_icon(s, q["icon"], x, ty, 23, color=NAVY, fill="D4E1F1", lw=1.1, weight=1.15, ground="D4E1F1")
        hn = lines_in(q["head"], 13 if m <= 3 else 12, ww + 14, True)
        txt(s, left, 504, ww + 14, hn * lh(13), q["head"], 13 if m <= 3 else 12, INK, True, name="Step head")
        yb = 504 + hmax * lh(13)
        bul(s, left, yb, ww, 610 - yb, q["points"], pt, INK, name="Step points", indent=20)
    # the dark panel
    rbox(s, 770, 371, 611, 226, 5, fill=NAVY, name="Dark panel")
    txt(s, 784, 377, 583, 36, c["panel_head"], 15, "A9C4E6", True, align="c", anchor="m", name="Panel head")
    seg(s, 772, 416, 1352, 416, MID, 1.0, name="Panel head rule")
    k = len(c["panel"])
    st = (592 - 424) / k
    for i, (ic, t) in enumerate(c["panel"]):
        y = 424 + st * i
        ring_icon(s, ic, 804, y + st / 2, 23, color=SKY)
        txt(s, 839, y, 520, st, t, 11.5, WHITE, anchor="m", name="Panel line")
    seg(s, 37, 616, 1373, 616, DARK, 1.0, name="Section rule")
    lesson_band(s, c, 626, 108, 835, 296, 11.5, 3)


make("annotated_line_story", draw, [CONTENT, ALT, STRESS], os.path.dirname(os.path.abspath(__file__)), NOTES)
