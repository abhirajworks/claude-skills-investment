"""Mirrored index bars.
Idea: two places, one list. The names stand in boxes down the middle, so each measure is one row and the two bars that grow from
it can be compared at a glance. Rows where the left side leads get a tinted frame by themselves.
Takes 6 to 9 rows, 2 or 3 icon rows, 4 leading names and 8 to 12 names."""
import os
import sys
sys.path[:0] = [os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "..", "tool", "kits")]
from av_charts import *

CONTENT = dict(
    title="Visitors to the coast spend more on food and trips than visitors to the lakes", no=18,
    head="Where visitors spend their money (% of all spending)\u00b9", left="Coast", right="Lakes",
    rows=[("bed-double", "Rooms", 34.2, 38.5), ("utensils", "Food", 21.6, 17.9), ("sailboat", "Boat trips", 12.4, 5.2), ("bus-front", "Transport", 8.7, 11.3), ("shopping-bag", "Shops", 9.8, 8.3), ("ticket", "Events", 6.4, 2.9), ("flower-2", "Spa and care", 3.1, 10.4), ("bike", "Sport", 3.8, 5.5)],
    head2="What this means for new investors", said="Three things still take most of\nthe money of each visitor:", top=3,
    turn_="Firms that run trips and events have\ngrown **twice as fast as hotels** since\nthe spring of 2021", firms_head="Leading firms in trips and events", lead=["Trips A", "Trips B", "Events C", "Events D"],
    head3="Largest visitor groups on the coast", firms=["Hotel A", "Hotel B", "Hotel C", "Ferry D", "Food E", "Food F", "Trips A", "Trips B", "Shops G", "Events C", "Events D", "Hotel H"],
    source="Source: sample data for this template. (1) Survey of 6,000 visitors in 2024. Replace with the real source and date.")
ALT = dict(CONTENT, title="Small shops put more of their money into stock than large chains do", head="Where shops spend their money (% of all cost)\u00b9", left="Small shops", right="Large chains", rows=[("package", "Stock", 52.0, 44.0), ("users", "Staff", 14.0, 19.0), ("house", "Rent", 16.0, 13.0), ("zap", "Power", 7.0, 5.0), ("megaphone", "Adverts", 3.0, 10.0), ("monitor", "Software", 8.0, 9.0)],
           head2="What this means for suppliers", said="Three costs take most of\nthe money of each shop:", turn_="Buying groups now give small shops\n**the same price as a large chain**\nfor most of their goods", firms_head="Leading buying groups", lead=["Group A", "Group B", "Group C", "Group D"],
           head3="Largest suppliers to small shops", firms=["Maker A", "Maker B", "Maker C", "Maker D", "Maker E", "Maker F", "Maker G", "Maker H"], source="Source: sample data for this template. (1) Survey of 900 shops in 2024. Replace with the real source and date.")
STRESS = dict(CONTENT, title="Visitors to the coast spend more on food and on trips than visitors to the lakes", rows=[("bed-double", "Rooms and flats", 33.0, 37.3), ("utensils", "Food and drinks", 21.6, 17.9), ("sailboat", "Boat trips", 12.4, 5.2), ("bus-front", "Transport", 8.7, 11.3), ("shopping-bag", "Shops", 9.8, 8.3), ("ticket", "Events", 6.4, 2.9), ("flower-2", "Spa and care", 3.1, 10.4), ("bike", "Sport", 3.8, 5.5), ("landmark", "Museums and old houses", 1.2, 1.2)])
NOTES = ("Mirrored index bars. rows: 6 to 9 (icon, name, left, right), each side adds to 100. Rows where the left leads by themselves get the frame. A bar far larger than the others carries a white cut. "
         "top: how many of the largest rows stand on the pale panel. lead: 4 names. firms: 8 or 12 names, all through the logo helper.")


def draw(s, c):
    from avkit import WARN
    plainpage(s, c, c["no"])
    sec(s, 39, 149, 680, c["head"], 14.5)
    R = c["rows"]
    n = len(R)
    for i, t in ((2, c["left"]), (3, c["right"])):
        if abs(sum(r[i] for r in R) - 100) > .11:
            WARN.append(f"DATA {t}: adds to {sum(r[i] for r in R):.1f}")
    txt(s, 63, 207, 200, 24, c["left"], 12.5, HEADC, True, align="c", anchor="m", name="Side head")
    txt(s, 453, 207, 200, 24, c["right"], 12.5, HEADC, True, align="c", anchor="m", name="Side head")
    st = 508 / n
    tops = [max(r[2], r[3]) for r in R]
    most = max(tops)
    rest = max(t for t in tops if t < most) if n > 1 else most
    cut = most > 1.45 * rest
    k = (138 / rest) if cut else 172 / most
    run, runs = [], []
    for i, r in enumerate(R):                            # neighbours where the left leads
        if r[2] > r[3]:
            run.append(i)
        elif run:
            runs.append(run)
            run = []
    if run:
        runs.append(run)
    for q in runs:
        dash_box(s, 39, 236 + st * q[0], 650, st * len(q), MID, 1.25, 2, fill="EEF4FB", name="Lead frame")
    for x in (264, 453):
        seg(s, x, 234, x, 742, "D0D3D8", .9, name="Axis")
    bh = min(26, st * .42)
    for i, (ic, t, a, b) in enumerate(R):
        cy = 236 + st * (i + .5)
        box(s, 275, cy - st / 2 + 5, 169, st - 10, fill=WHITE, line="BDC3CA", lw=.9, name="Name box")
        fico(s, ic, 306, cy, min(45, st - 14), NAVY, 1.4)
        txt(s, 337, cy - st / 2 + 7, 105, st - 14, t, 11.5, INK, True, anchor="m", name="Row name")
        big = cut and tops[i] == most
        for v, x, d, tone in ((a, 264, -1, SOFT["teal"]), (b, 453, 1, SOFT["blue"])):
            w = (160 if a > b else 175) * v / most if big else v * k     # a framed row keeps its figure inside the frame
            box(s, x - w if d < 0 else x, cy - bh / 2, w, bh, fill=tone, name=f"Bar {t}")
            if big:
                m = x + d * w * .72
                g_ = 11
                shape(s, [(m - 12 - g_ / 2, cy + bh / 2 + 5), (m + 12 - g_ / 2, cy - bh / 2 - 5), (m + 12 + g_ / 2, cy - bh / 2 - 5), (m - 12 + g_ / 2, cy + bh / 2 + 5)], fill=WHITE, name="Bar cut")
                for e in (-g_ / 2, g_ / 2):
                    seg(s, m - 12 + e, cy + bh / 2 + 5, m + 12 + e, cy - bh / 2 - 5, "A4A9AF", .8, name="Cut line")
            txt(s, x - w - 74 if d < 0 else x + w + 9, cy - 11, 65, 22, f"{v:.1f}%", 11.5, INK, align="r" if d < 0 else "l", anchor="m", name="Bar value")
    soft_tip(s, 722, 225, 740, 50)
    # right
    sec(s, 803, 149, 555, c["head2"], 14.5)
    box(s, 803, 188, 558, 254, fill="E3EEF9", name="Panel")
    txt(s, 815, 200, 224, 46, c["said"], 11.5, INK, name="Panel lead", gap=1.05)
    T = sorted(R, key=lambda r: -(r[2] + r[3]))[:c["top"]]
    for i, r in enumerate(T):
        cy = 250 + 184 / len(T) * (i + .5)
        fico(s, r[0], 856, cy, 45, NAVY, 1.4)
        txt(s, 901, cy - 13, 136, 26, r[1], 12.5, INK, anchor="m", name="Driver name")
    seg(s, 1046, 202, 1046, 426, "A9B4C1", .9, name="Panel rule")
    centre_rich(s, 1056, 198, 262, 296, c["turn_"], 11.5, 1.05)
    txt(s, 1056, 270, 296, 24, c["firms_head"], 11.5, INK, True, align="c", anchor="m", name="Names head")
    firm_grid(s, 1064, 298, 280, 130, c["lead"], 2, 122, 42, 11.5)
    dashes(s, 803, 457, 1361, 457)
    sec(s, 803, 479, 555, c["head3"], 14.5)
    firm_grid(s, 795, 514, 572, 230, c["firms"], 4, 118, 40, 11.5, rules=True)


make("mirrored_index_bars", draw, [CONTENT, ALT, STRESS], os.path.dirname(os.path.abspath(__file__)), NOTES)
