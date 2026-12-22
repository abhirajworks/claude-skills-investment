"""Long gap columns with drivers.
Idea: slim columns stand at their true place in time, so the empty years show as space, and double arrows name what
happened in each gap. Two driver rows sit below. Takes 4 to 12 columns, 3 to 6 gaps, 2 driver rows."""
import os
import sys
sys.path[:0] = [os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "..", "tool", "kits")]
from av_charts import *

CONTENT = dict(
    title="City bikes for rent: eighteen years of growth and the plan for 2030", sub="Tourists filled the first bikes, and people on their way to work fill them now",
    head="Bikes for rent in large cities (thousand)",
    cols=[(2006, 4), (2011, 19), (2014, 46), (2019, 128), (2020, 117), (2021, 149), (2022, 205), (2023, 262), (2024, 338), (2030, 920)], last_mark="E",
    gaps=[dict(a=2006, b=2011, points=["Two cities put rows of bikes at their train stations", "A yearly card costs less than one month on the bus"]),
          dict(a=2011, b=2014, points=["Twelve more cities copy the plan", "Firms pay for bikes that carry their name"]),
          dict(a=2014, b=2019, points=["Locks that open by phone", "Bike lanes double in length", "Left bikes block the footpaths, so cities set a limit for each firm"]),
          dict(a=2019, b=2021, points=["Two firms close and sell all bikes"]),
          dict(a=2021, b=2024, points=["Electric bikes join in", "Employers pay for the yearly cards"]),
          dict(a=2024, b=2030, points=["Cities have agreed to build 240 km of new lanes in each year of the plan", "Smaller towns order shared fleets together, which cuts the price"])],
    head2="What gets people to ride",
    rows=[dict(name="Reasons to start riding", items=[dict(icon="clock>bus", text="Faster than the bus at rush hour"), dict(icon="map-pin>bike", text="A free bike two minutes away"), dict(icon="wallet>graduation-cap", text="Half price for all students"),
                                                  dict(icon="wind>trees", text="Cleaner air in the old town"), dict(icon="sun>calendar-days", text="Milder winters, longer season")]),
          dict(name="Trips to work should fill most of the new bikes", items=[dict(icon="briefcase", plate="Work card", big="41,000 cards\nin use¹", text="Employers ordered these cards in the first two years of the tax rule"),
                                                                         dict(icon="trending-up^chart-column-big", big="USD 2.6 Bn", text="Money that riders should\nspend in the year 2030"),
                                                                         dict(icon="users>bike", big="7 in 10", text="Riders who take a rented\nbike to work each week")])],
    source="Source: sample data for this template. (1) Cards paid for by an employer at the end of the last month. Replace with the real source and date.", report="City bikes  |  Sample report")
ALT = dict(CONTENT, title="Shared clinics passed 1,000 sites, and should now triple by 2030", sub="Insurance cover opened the market, and city groups are now building fast", head="Open clinic sites in the country",
           cols=[(2010, 140), (2015, 420), (2020, 760), (2025, 1050), (2030, 3120)], last_mark="E",
           gaps=[dict(a=2010, b=2015, points=["First city groups open", "One licence covers all clinic types"]), dict(a=2015, b=2020, points=["Insurers begin to pay for day care visits", "Lenders accept site leases as cover"]),
                 dict(a=2020, b=2025, points=["Visits move from hospitals to clinics", "Groups buy small owners"]), dict(a=2025, b=2030, points=["Groups plan 2,000 new sites by 2030", "Longer contracts with insurers"])],
           rows=[dict(name="Reasons for a visit", items=[dict(icon="heart-pulse^users", text="More long term illness"), dict(icon="building-2>file-check", text="One licence for all clinics"), dict(icon="users", text="Older people in every city")]), dict(name="Insurance to pay for new sites", items=[dict(icon="shield-plus", big="USD 41 Bn", text="Day care cover sold\nby the year 2030"), dict(icon="map-pin", big="6 in 10", text="Insurers that want more\nclinics in smaller cities")])],
           head2="Where the patients come from", report="Shared clinics  |  Sample report", source="Source: sample data for this template. Replace with the real source and date.")
STRESS = dict(CONTENT, title="City bikes for rent: eighteen years of growth, one pause and the 2030 plan", head="Bikes for rent in all cities", cols=[(a, b * 58) for a, b in CONTENT["cols"]],
              rows=[CONTENT["rows"][0], dict(CONTENT["rows"][1], items=[dict(q, big=q["big"].replace("USD 2.6 Bn", "USD 150 Mn")) for q in CONTENT["rows"][1]["items"]])])
NOTES = ("Long gap columns with drivers. cols: (year, value), 4 to 12, placed at their true distance in time. gaps: from year a to year b with 1 to 3 short points. rows: 2 driver rows with 3 to 5 items. "
         "An item has an icon and text, big for a large figure, and plate for the name of the firm or programme behind it, which turns into its logo when one is on file.")


def draw(s, c):
    page(s, c, "glow", no=4)
    txt(s, 40, 129, 900, 24, c["head"], 15, MID, True, anchor="m", name="Section head")
    y0, y1 = c["cols"][0][0], c["cols"][-1][0]
    X0, X1, AX = 67, 1335, 369
    xx = lambda y: X0 + (X1 - X0) * (y - y0) / (y1 - y0)  # noqa: E731
    top = max(v for _, v in c["cols"])
    k = min(183 / top, 71 / max(v for _, v in c["cols"][:-1]))      # all but the last column stay under the arrows
    # the gaps
    ay = 270
    room = []
    for i, q in enumerate(c["gaps"]):                       # one gap between points in every column
        w = xx(q["b"]) - xx(q["a"]) - 13 - (31 if i == len(c["gaps"]) - 1 else 0)
        n = sum(lines_in(t, 10.5, w - 12) for t in q["points"])
        room.append((ay - 6 - 174 - n * lh(10.5)) / max(1, len(q["points"]) - 1) / 1.46)
    gap = max(0, min(room + [4.5]))
    for i, q in enumerate(c["gaps"]):
        a, b = xx(q["a"]), xx(q["b"])
        va = dict(c["cols"]).get(q["a"], 0) * k
        seg(s, a, 172, a, min(334, AX - va - 24), MID, .75, dash="dash", name="Gap border")
        last = i == len(c["gaps"]) - 1 and q["b"] == y1
        e = b - 17 if last else b
        span(s, a, e, ay, "4A7FC1", 1.0, name="Gap arrow")
        w = e - a - 13 - (14 if last else 0)
        n = sum(lines_in(t, 10.5, w - 12) for t in q["points"])
        bul(s, a + 7, 174, w, ay - 178, q["points"], 10.5, INK, gap=gap, name="Gap points", indent=11)
    # the columns
    seg(s, 40, AX, 1362, AX, "5B78A3", 1.25, name="Axis")
    for i, (yr, v) in enumerate(c["cols"]):
        x, h = xx(yr), max(3, v * k)
        box(s, x - 11, AX - h, 22, h, fill=BAR_DOWN, ang=70, name=f"Column {yr}")
        txt(s, x - 34, AX - h - 22, 68, 18, num(v), 11.5, NAVY, True, align="c", anchor="m", name="Column value")
        lab = f"{yr}{c['last_mark'] if i == len(c['cols']) - 1 else ''}"
        txt(s, x - 34, AX + 6, 68, 22, lab, 12.5, GREY, align="c", anchor="m", name="Column year")
    seg(s, 38, 429, 1362, 429, "3E4F6B", 1.0, name="Section rule")
    txt(s, 40, 456, 900, 24, c["head2"], 15, MID, True, anchor="m", name="Section head")
    # driver rows
    for i, q in enumerate(c["rows"]):
        y, h = 496 + 87 * i, 71
        dash_box(s, 170, y, 1191, h, name="Driver frame")
        grad_plate(s, 39, y, 167, h, q["name"], 13, name="Driver plate")
        fade_tip(s, 207, y + 2, y + h - 2, 23, name="Driver pointer")
        its = q["items"]
        m = len(its)
        big = any(t.get("big") for t in its)
        # widths follow the words, so the icons and gaps look even
        need = []
        for t in its:
            if t.get("big"):
                wb = max(tw(z, 14.5, True) for z in t["big"].split("\n")) + 6
                two = "\n" in t["big"]
                wt = (wb, 172 if t.get("plate") else 205) if two else (max(wb, 214), 0)
                need.append(68 + (88 if t.get("plate") else 0) + wt[0] + (14 + wt[1] if two else 0))
            else:
                wt = max(96, max(tw(z, 11.5, True) for z in t["text"].split()) + 8, tw(t["text"], 11.5, True) * .56 + 14)
                need.append(66 + wt)
        free = (1361 - 236 - sum(need)) / m
        x = 236
        for j, t in enumerate(its):
            w = need[j]
            ix = x + free / 2 - (6 if j == 0 else 0)
            ico(s, t["icon"], ix + 27, y + h / 2, 54 if ">" in t["icon"] or "^" in t["icon"] else 48, "1D4E89", 1.4)
            tx = ix + 66
            if t.get("plate"):
                plate(s, tx - 2, y + 19, 80, 33, t["plate"], 11, rim="A3B7CC", name="Programme plate")
                tx += 88
            if t.get("big"):
                two = "\n" in t["big"]
                if two:
                    wb = max(tw(z, 14.5, True) for z in t["big"].split("\n")) + 6
                    txt(s, tx, y, wb, h, t["big"], 14.5, MID, True, align="c", anchor="m", name="Driver figure")
                    txt(s, tx + wb + 14, y, 172 if t.get("plate") else 205, h, t["text"], 11, INK, True, anchor="m", name="Driver words")
                else:
                    ln = lines_in(t["text"], 11, 214)
                    hh = lh(14.5) + ln * lh(11) * .92
                    txt(s, tx, y + (h - hh) / 2, 200, lh(14.5), t["big"], 14.5, MID, True, name="Driver figure")
                    txt(s, tx, y + (h - hh) / 2 + lh(14.5), 214, ln * lh(11) * .92, t["text"], 11, INK, name="Driver words", gap=.92)
            else:
                txt(s, tx, y, w - 66, h, t["text"], 11.5, INK, True, anchor="m", name="Driver words")
            x += w + free
            if j < m - 1:
                seg(s, x - 4, y + 9, x - 4, y + h - 8, SILVER, 1.0, name="Driver divider")


make("long_gap_columns_drivers", draw, [CONTENT, ALT, STRESS], os.path.dirname(os.path.abspath(__file__)), NOTES)
