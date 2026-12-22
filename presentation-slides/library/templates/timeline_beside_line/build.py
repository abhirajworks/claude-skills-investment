"""Timeline beside line.
Idea: a short upright timeline tells what came before, a chevron hands over to the value line, and dashed arrows pin the
events of the line. A foot band holds the lessons. Takes 2 to 4 steps, 8 to 20 years, up to 5 events."""
import os
import sys
sys.path[:0] = [os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "..", "tool", "kits")]
from av_charts import *

CONTENT = dict(
    title="Organic milk: how eleven farms built a brand that the whole country knows",
    sub="One label, shared trucks and patient farmers helped a small product to last",
    steps=[dict(when="1978", icon="store>milk", head="First farm shop", points=["Eleven farms sell their milk without a dairy in between"]),
           dict(when="Late 1980s", icon="leaf^badge-check", head="One label for all", points=["Farms agree on one set of rules", "Feed must come from the region", "Shops accept the shared label"]),
           dict(when="1997 to 2003", icon="truck>users", head="Dairies join forces", points=["Nine small dairies share trucks, cooling and one sales team", "A fixed price for five years lets the farms plan larger barns"])],
    tag="Organic milk sold in the year (Mn litres)", start=2004,
    values=[88, 97, 112, 126, 130, 74, 83, 95, 108, 121, 117, 134, 152, 149, 168, 181, 203, 188, 196, 214, 229],
    counts=[dict(at=2004, text="210 farms\n(start)"), dict(at=2024, text="640 farms")],
    up=dict(at=2008.55, x=2006.9, w=330, head="The price shock of 2009", text="Shops cut the price of normal milk by a third, and sales of organic milk fall by 43% in one year"),
    down=[dict(at=2004, x=2002.9, w=246, head="Schools sign up", points=["One in five schools puts organic milk on its lunch menu each day"]),
          dict(at=2009.1, elbow=True, x=2011.05, w=272, head="Farms change the plan", points=["New bottle and one fixed price", "Money moves from adverts to tastings, which win new buyers"]),
          dict(at=2020.4, to=2024, x=2018.9, w=215, head="New ways to buy", points=["Home delivery brings a third of the growth", "Cafes buy in larger cans"])],
    lesson_icon="file-check", lesson_head="Key\nlessons\nlearned",
    lessons=["One label beats eleven brands: | Shops had no room for a bottle from each farm, but they gave the shared label its own shelf in the first year of the "
             "agreement",
             "Fixed prices calm a market: | Farms that knew their price for five years built new barns, and most of them stayed when the shock came",
             "Taste sells better than adverts: | Tastings in shops cost a tenth of a television advert, and one visitor in three bought a bottle on the same day"],
    note="Yoghurt, cheese and drinks for cafes come next. They use the same farms and trucks, and they earn a better price for each litre than fresh milk does.",
    source="Source: sample data for this template. Replace with the real source and date.")
ALT = dict(CONTENT, title="Shared clinics: a slow start, then ten busy years", sub="How one clear licence and wider insurance cover brought patients in",
           steps=[dict(when="2004", icon="scroll-text", head="First shared clinic", points=["Six doctors share a site and one desk"]),
                  dict(when="Early 2010s", icon="users", head="First clinic groups", points=["Small owners join to share staff and rent", "Groups open in twenty new cities", "One phone number books a visit at each site, and one file "
                       "follows the patient"])], start=2015, tag="Visits to shared clinics (thousand a year)",
           values=[310, 365, 420, 540, 690, 415, 630, 880, 1070, 1190, 1385], counts=[dict(at=2015, text="4 groups"), dict(at=2025, text="19 groups")],
           up=dict(at=2020, x=2018.4, w=280, head="Closed doors", text="Planned visits stop for two quarters, and visits fall by 40% in the year"),
           down=[dict(at=2016, x=2015.4, w=230, head="First clear rules", points=["One licence for all clinic types"]), dict(at=2022, to=2025, x=2022, w=250, head="Insurance grows", points=["Cover for day care visits", "Longer contracts with insurers"])],
           lessons=["One licence saves time: | A single licence for all clinic types cut the time to open a site from a year to four months, and new sites followed in each region",
                    "Cover comes before growth: | Visits passed the 2019 peak only when insurers began to pay for day care, so growth in cover is the first thing to watch"],
           note="Wider insurance cover for day care, along with longer contracts, should fill the new sites that groups have opened in the last three years.")
STRESS = dict(CONTENT, tag="Organic milk sold in the year (thousand litres)", steps=[dict(when="1978", icon="store>milk", head="First farm shop", points=["Eleven farms sell milk without a dairy"]),
                              dict(when="Early 1980s", icon="scale", head="First clear rules", points=["One test in each season for all farms", "Farms pay a small fee for each cow"]),
                              dict(when="Late 1980s", icon="leaf^badge-check", head="One label for all", points=["Farms agree on one set of rules", "Shops accept the shared label"]),
                              dict(when="1997 to 2003", icon="truck>users", head="Dairies join forces", points=["Nine small dairies share trucks, cooling and one sales team"])],
              values=[v * 430 + 170 for v in CONTENT["values"]])
NOTES = ("Timeline beside line. steps: 2 to 4. values: one a year, 8 to 21 years. counts: tags on the first and last year. up: one event over the line. down: up to 3 events under the axis. "
         "at is the year of the arrow, x the year where the words start, w the width in grid units (105 = 1 inch).")


def draw(s, c):
    leaf(s, c, 11)
    # upright timeline
    m = len(c["steps"])
    hs = []
    for q in c["steps"]:
        pn = sum(lines_in(t, 11, 296 - 20) for t in q["points"])
        hs.append(max(74, lh(15) + lh(12) + pn * lh(11)))
    # even steps when every step fits in one, else each step takes the room it needs
    pitch = min(138, (538 - 163 - hs[-1]) / (m - 1))
    if max(hs[:-1]) <= pitch:
        ys = [163 + pitch * i for i in range(m)]
    else:
        free = (538 - 163 - sum(hs)) / (m - 1)
        ys = [163 + sum(hs[:i]) + free * i for i in range(m)]
    nodes = [q + 38 for q in ys]
    cuts = [136] + nodes + [530]
    tones = [("EEF1F5", "C9D0D8"), (NAVY, "4F7FB0"), ("6E9ACB", STEEL), ("4F7FB0", SKY), (STEEL, SKY)]
    for i in range(len(cuts) - 1):
        a, b = cuts[i], cuts[i + 1]
        t = tones[0] if i == 0 else tones[-1] if i == len(cuts) - 2 else tones[1 + (i - 1) % 3]
        box(s, 69, a, 8, b - a, fill=[(0, t[0]), (100, t[1])], ang=90, name="Timeline track")
    shape(s, [(64, 529), (82, 529), (73, 544)], fill=SKY, name="Timeline tip")
    for q, y, ny in zip(c["steps"], ys, nodes):
        disc(s, 73, ny, 34, fill=WHITE, name="Step rim")
        ring_icon(s, q["icon"], 73, ny, 30, color=NAVY, fill=WHITE, lw=1.75, weight=1.2, size=36 if ">" in q["icon"] or "^" in q["icon"] else None)
        txt(s, 124, y, 300, lh(15), q["when"], 15, "2F5F8E", True, name="Step date")
        txt(s, 126, y + lh(15), 300, lh(12), q["head"], 12, INK, True, name="Step head")
        pn = sum(lines_in(t, 11, 296 - 20) for t in q["points"])
        bul(s, 126, y + lh(15) + lh(12), 296, pn * lh(11), q["points"], 11, INK, name="Step points", indent=20)
    seg(s, 443, 164, 443, 541, DARK, 1.0, name="Hand over rule")
    shape(s, [(438, 337), (443, 337), (454, 352), (443, 366), (438, 366), (438, 361), (445, 352), (438, 342)], fill=NAVY, name="Hand over chevron")
    # value line
    tag(s, 472, 127, max(346, tw(c["tag"], 12) + 30), 28, c["tag"], fill="D9DBDE", pt=12)
    n = len(c["values"])
    X0, X1, AX = 519, 1338, 417
    p = Plot(X0, X1, 367, 250, min(c["values"]), max(c["values"]), n)
    xx = lambda yr: X0 + (X1 - X0) * (yr - c["start"]) / (n - 1)  # noqa: E731
    seg(s, X0 - 2, AX, X1 + 4, AX, SILVER, 1.25, name="Axis")
    for i in range(n - 1):
        a = (p.x(i) + p.x(i + 1)) / 2
        seg(s, a, AX, a, AX + 5, SILVER, 1.0, name="Axis tick")
    pts = [(p.x(i), p.y(v)) for i, v in enumerate(c["values"])]
    avoid, plan = [], []
    for k, q in enumerate(c["counts"]):
        i = q["at"] - c["start"]
        x, y = pts[i]
        ln = q["text"].count("\n") + 1
        w, h = max(tw(t, 10.5) for t in q["text"].split("\n")) + 20, 25 + 17 * (ln - 1)
        tx = min(1372 - w, max(469, x - w / 2)) if k == 0 else 1372 - w
        low = max([y] + [y_on(pts, a) for a in (tx - 4, tx + w / 4, tx + w / 2, tx + w * .75, tx + w + 4)])
        top = max(y + 16, low + 7)
        plan.append((tx, top, w, h, q["text"], x, min(9, top - y - 7)))
        avoid.append((tx - 2, y + 8, tx + w + 2, top + h))
    u = c["up"]
    ux, uw = xx(u["x"]), u["w"]
    un = lines_in(u["text"], 11, uw)
    ub = 168 + lh(13.5) + un * lh(11)
    avoid += [(ux, 168, ux + uw, ub + 4)] + ([(xx(u["at"]) - 3, ub, xx(u["at"]) + 3, AX)] if u["at"] != int(u["at"]) else [])
    curve(s, pts, STEEL, 1.6, name="Value line")
    val = smart_labels(s, pts, [num(v) for v in c["values"]], 10.5, INK, 0, avoid=avoid, bounds=(470, 215, 1356, AX - 4), gap=5)
    for a, b, w, h, t, tip, th in plan:
        bubble_tag(s, a, b, w, h, t, tip, "t", fill=STEEL, pt=10.5, r=6, th=th)
    k = u["at"] - c["start"]
    low = AX - 4 if k != int(k) else min(pts[int(k)][1], val[int(k)][1]) - 5
    dart(s, [(xx(u["at"]), low), (xx(u["at"]), ub + 8)], MID, 1.0, "sysDash", name="Event arrow")
    txt(s, ux, 168, uw, lh(13.5), u["head"], 13.5, "2F5F8E", True, name="Event head")
    txt(s, ux, 168 + lh(13.5), uw, un * lh(11), u["text"], 11, INK, name="Event text")
    for i in range(n):
        txt(s, p.x(i) - 22, AX + 6, 44, 20, c["start"] + i, 10.5, INK, align="c", anchor="m", name="Year")
    for q in c["down"]:
        x, tx = xx(q["at"]), max(470, xx(q["x"]))
        if q.get("to"):
            dart(s, [(x, 452), (xx(q["to"]), 452)], MID, 1.0, "sysDash", name="Event span")
        elif q.get("elbow"):
            dart(s, [(x, 445), (x, 470), (tx - 6, 470)], MID, 1.0, "sysDash", name="Event elbow")
        else:
            dart(s, [(x, 445), (x, 468)], MID, 1.0, "sysDash", name="Event arrow")
        w = min(q["w"], 1362 - tx)
        txt(s, tx, 472, w, lh(13.5), q["head"], 13.5, "2F5F8E", True, name="Event head")
        bul(s, tx, 472 + lh(13.5), w, 566 - 472 - lh(13.5), q["points"], 11, INK, name="Event points", indent=21)
    seg(s, 37, 569, 1356, 569, DARK, 1.0, name="Section rule")
    lesson_band(s, c, 592, 126, 970, 311, 11.5, 1)


make("timeline_beside_line", draw, [CONTENT, ALT, STRESS], os.path.dirname(os.path.abspath(__file__)), NOTES)
