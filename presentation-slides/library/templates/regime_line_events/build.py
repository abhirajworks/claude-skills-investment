"""Regime line with events.
Idea: one wide value line runs across named stretches of time, and each event is pinned to its year by a dashed arrow, above
or below the axis. A foot band holds the lessons. Takes 10 to 26 years, 2 to 4 stretches, up to 8 events."""
import os
import sys
sys.path[:0] = [os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "..", "tool", "kits")]
from av_charts import *

CONTENT = dict(
    title="Car sharing: from 300 cars in one city to 8 million trips a year", sub="How shared cars grew through a price war and a year when people stayed at home",
    tag="Trips in shared cars in the year (thousand)", start=1999,
    values=[120, 194, 312, 521, 884, 1406, 1963, 1281, 1174, 1640, 2283, 3047, 3524, 3409, 3980, 4764, 5902, 6547, 7421, 7186, 8612, 5228, 6104, 7023, 6881, 8147],
    stretches=[dict(end=2005, years="1999-2005", name="Local car clubs"), dict(end=2007, years="2006-2007", name="Price war"),
               dict(end=2019, years="2008-2019", name="The phone makes it easy"), dict(end=2024, years="2020-Present", name="A second start", lit=True)],
    counts=[dict(at=1999, text="1 city", side="b"), dict(at=2005, text="14 cities", side="under"), dict(at=2024, text="73 cities", side="t")],
    events=[dict(at=2001, side="up", x=1998.6, w=260, head="Neighbours begin to\nshare their cars", points=["The first club owns 300 cars", "Cities give free parking places",
                 "Members book by telephone", "Insurers accept shared cars"]),
            dict(at=2007, side="up", x=2005.6, w=84, align="r", head="Two clubs close down"),
            dict(at=2008, side="up", x=2008.0, w=250, head="A phone opens the car", points=["Each free car is on a map", "Keys are no longer needed", "Members pay by the minute"]),
            dict(at=2014, side="mid", x=2012.7, w=130, align="c", head="Electric cars arrive"),
            dict(at=2020, side="mid", x=2019.75, w=150, head="People stay at home for a year"),
            dict(at=1999, side="down", x=1998.35, w=110, align="c", head="First car\nclub opens"),
            dict(at=2006, side="down", x=2005.05, w=270, head="Rivals fight on price", points=["Three clubs cut prices by half", "Fuel costs more at the same time", "Trips fall 40% from the peak"]),
            dict(at=2013.1, to=2018, side="down", x=2013.2, w=270, head="Carmakers buy the clubs", points=["Four carmakers own most cars", "One app works in all the cities",
                 "Smaller towns get their first cars"]),
            dict(at=2022, side="down", x=2019.4, w=250, head="Cities ask for clean cars and a fair price", points=["Permits for electric cars only", "Price cap in nine large cities"])],
    lesson_icon="file-check", lesson_head="Key\nlessons\nlearned",
    lessons=["Make the first trip easy: | Trips grew sevenfold once a phone could find and open a car, because a new member could drive off ten minutes "
             "after joining",
             "A price war hurts all sides: | Three clubs sold trips below cost for two years, and two of them had closed before demand came back.",
             "Rules can help a market grow: | Free parking places and clear permits gave each club a fixed spot on the street, and they cost a city far less "
             "than one new car park"],
    note="Smaller towns come next. A club that lends its cars to local firms by day and to families at night keeps each car busy for longer, so it can hold the "
         "price low.",
    source="Source: sample data for this template. Replace with the real source and date.")
ALT = dict(CONTENT, title="Parcel lockers: slow first years, one pause and a fast finish", sub="How lockers at shops and stations grew over sixteen years", tag="Parcels sent through lockers (Mn a year)",
           start=2009, values=[3, 7, 12, 21, 38, 55, 84, 96, 91, 88, 124, 210, 262, 318, 405, 471],
           stretches=[dict(end=2015, years="2009-2015", name="First cities"), dict(end=2019, years="2016-2019", name="Full lockers"), dict(end=2024, years="2020-Present", name="In every town", lit=True)],
           counts=[dict(at=2009, text="40 sites", side="b"), dict(at=2024, text="9,800 sites", side="t")],
           events=[dict(at=2011, side="up", x=2008.9, w=250, head="Shops give up floor space", points=["No rent for two years", "Open by day and at night"]),
                   dict(at=2018, side="up", x=2016.6, w=230, head="Too few boxes", points=["Parcels wait in the vans", "Two firms stop building"]),
                   dict(at=2013, side="down", x=2012.2, w=240, head="First shared site", points=["Three carriers use one locker"]),
                   dict(at=2020, to=2023, side="down", x=2020, w=260, head="Homes order more", points=["Parcels grow 69% in one year", "Lockers reach small towns"])],
           lessons=["Share the box, not the van: | One locker for three carriers filled twice as fast as three lockers side by side, and the shop gave up less of its floor",
                    "Build ahead of demand: | From 2017 to 2018 full lockers cost the market two years of growth, because each new site needed nine months for its permits and power line"],
           note="The next step is a cold box inside each locker, so that food, flowers and medicine stay fresh until the evening.")
STRESS = dict(CONTENT, title="Car sharing: from 300 cars in one city to a normal way to travel",
              values=[v * 6 for v in CONTENT["values"]],
              lessons=[CONTENT["lessons"][0], CONTENT["lessons"][1], CONTENT["lessons"][2] + " or one more road"])
NOTES = ("Regime line with events. values: one a year, 10 to 26 years. stretches: 2 to 4, each with its last year. events: up (over the line), mid (under the line), "
         "down (under the axis). at is the year of the arrow, x the year where the words start, w the width in grid units (105 = 1 inch). counts: small tags on the line.")


def draw(s, c):
    leaf(s, c, 12)
    tag(s, 41, 127, max(297, tw(c["tag"], 12) + 34), 28, c["tag"], fill="D9DBDE", pt=12)
    n = len(c["values"])
    X0, X1, AX = 104, 1307, 446
    p = Plot(X0, X1, AX - 2, 262, 0, max(c["values"]), n)
    xx = lambda yr: X0 + (X1 - X0) * (yr - c["start"]) / (n - 1)  # noqa: E731
    Q = c["stretches"]
    first = [c["start"]] + [q["end"] + 1 for q in Q[:-1]]
    short = [q["end"] - a <= 1 for a, q in zip(first, Q)]
    # a stretch of one or two years borrows a little room on both sides, so its name fits
    edges = [64] + [xx(q["end"] + (.8 if short[i] else .2 if short[i + 1] else .5)) for i, q in enumerate(Q[:-1])] + [1336]
    k = len(c["stretches"])
    tones = {4: ["CFE1F3", "E6E9F2", "CFE1F3", "D0D3D8"], 3: ["CFE1F3", "E6E9F2", "D0D3D8"], 2: ["CFE1F3", "D0D3D8"]}[k]
    regimes(s, edges, 209, 552, tones)
    for i, q in enumerate(c["stretches"]):
        regime_head(s, edges[i], edges[i + 1], 164, 10, q["years"], q["name"], q.get("lit"), 13, 11, 209)
    for x in edges[1:-1]:
        seg(s, x, 156, x, AX, SLATE, 1.0, dash="dash", name="Stretch border")
    seg(s, 80, AX, 1340, AX, SILVER, 1.25, name="Axis")
    pts = [(p.x(i), p.y(v)) for i, v in enumerate(c["values"])]
    boxes, tags = [], []
    # small count tags
    for q in c["counts"]:
        i = q["at"] - c["start"]
        x, y = pts[i]
        w = tw(q["text"], 11) + 22
        if q["side"] == "b":
            tx = max(64, x - w / 2)
            tags.append((tx, y - 26 - 34, w, 27, q["text"], x, "b"))
        elif q["side"] == "under":
            b = [e for e in edges if e > x][0]
            tags.append((min(x - w * .72, b - 6 - w), y + 14, w, 27, q["text"], x, "t"))
        else:
            tx = min(1336 - w, x - w / 2)
            top = max(y + 17, max(y_on(pts, a) for a in (tx - 4, tx + w / 2, tx + w + 4)) + 8)
            tags.append((tx, top, w, 27, q["text"], x, "t", top - y - 7))
    boxes += [(a, b - 8, a + w, b + h + 8) for a, b, w, h, *_ in tags]
    for q in c["events"]:                                   # values keep clear of the words above them
        if q["side"] == "up":
            hh = lines_in(q["head"], 13, q["w"], True) * lh(13) * .92 + sum(lines_in(t, 11, q["w"] - 24) for t in q.get("points", [])) * lh(11)
            ww = max([tw(t, 13, True) for t in q["head"].split("\n")] + [tw(t, 11) + 26 for t in q.get("points", [])])
            boxes.append((xx(q["x"]), 226, xx(q["x"]) + min(q["w"], ww), 226 + hh + 8))
    curve(s, pts, STEEL, 1.6, name="Value line")
    val = smart_labels(s, pts, [num(v) for v in c["values"]], 10.5, INK, 0, avoid=boxes + [(e - 8, 150, e + 8, AX) for e in edges[1:-1]], bounds=(66, 214, 1333, 440), gap=5, others=[[(e, 150), (e, AX)] for e in edges[1:-1]])
    for a, b, w, h, t, tip, side, *th in tags:
        bubble_tag(s, a, b, w, h, t, tip, side, fill=STEEL, pt=11, th=th[0] if th else 8)
    for i in range(n):
        txt(s, p.x(i) - 23, AX + 6, 46, 20, c["start"] + i, 10.5, INK, align="c", anchor="m", name="Year")
    # events
    for q in c["events"]:
        x, tx, w = xx(q["at"]), xx(q["x"]), q["w"]
        head = q["head"]
        hn = lines_in(head, 13, w, True)
        pn = sum(lines_in(t, 11, w - 24) for t in q.get("points", []))
        h = hn * lh(13) * .92 + pn * lh(11)
        near = int(round(q["at"])) - c["start"]
        if q["side"] == "up":
            y = 226
            low = pts[near][1] - 3
            b = val.get(near)
            if b and b[0] - 2 < x < b[2] + 2 and b[1] < pts[near][1]:
                low = b[1] - 3
            dart(s, [(x, low), (x, y + h + 8)], MID, 1.0, "sysDash", name="Event arrow")
        elif q["side"] == "mid":
            low = [b[3] for b in val.values() if b[0] < tx + w and b[2] > tx] + [b for a, b in pts if tx - 10 < a < tx + w + 10]
            y = max(392 - h, max(low) + 13)
            dart(s, [(x, AX - 3), (x, y + h + 5)], MID, 1.0, "sysDash", name="Event arrow")
        else:
            y = 491
            if q.get("to"):
                span(s, x, xx(q["to"]), 481, MID, 1.0, "sysDash", name="Event span")
            else:
                dart(s, [(x, AX + 28), (x, 490)], MID, 1.0, "sysDash", name="Event arrow")
        if q["side"] == "down" and y + h > 574:
            from avkit import WARN
            WARN.append(f"FIT event too tall under the axis: {head}")
        txt(s, tx, y, w, hn * lh(13) * .92, head, 13, "2F5F8E", True, q.get("align", "l"), name="Event head", gap=.92)
        if pn:
            bul(s, tx + 3, y + hn * lh(13) * .92, w - 3, pn * lh(11), q["points"], 11, INK, name="Event points", indent=21)
    seg(s, 37, 577, 1375, 577, DARK, 1.0, name="Section rule")
    lesson_band(s, c, 592, 126, 970, 311, 11.5, 1)


make("regime_line_events", draw, [CONTENT, ALT, STRESS], os.path.dirname(os.path.abspath(__file__)), NOTES)
