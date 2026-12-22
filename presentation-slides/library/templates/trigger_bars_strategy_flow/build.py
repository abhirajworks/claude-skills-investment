"""Trigger bars and strategy flow.
Idea: who pushes for a change stands over what owners do about it. The top half has ranked bars and grouped columns, the
foot half is a band of four steps that points by a soft arrow to the bars of what is used most.
Takes 5 to 9 bars, 3 to 5 column groups of 2 or 3 years and 3 or 4 steps."""
import os
import sys
sys.path[:0] = [os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "..", "tool", "kits")]
from av_charts import *

CONTENT = dict(
    title="Shoppers are the main push behind the move to recycled food packs", no=7,
    head="Who asks food makers for recycled packs\u00b9", sub="(Survey of 260 food makers)", bars=[("Shoppers", 72), ("Retail chains", 66), ("Staff", 39), ("Lenders", 33), ("City councils", 28), ("Schools", 19), ("Suppliers", 12), ("Press", 7)], unit="Share of makers that name the group",
    head2="More makers have joined the pack pledge\u00b2", sub2="The number of makers in the pledge* rose by 75% in 2 years", groups=[("Country A", [310, 395, 520]), ("Country B", [265, 340, 455]), ("Country C", [36, 51, 84]), ("Home", [6, 11, 19]), ("Country D", [2, 3, 5])], cut=150,
    years=["Jun 2022", "Jun 2023", "Jun 2024"], frames=[("Before the new tax", 2), ("After it", 1)], note="***Note:** Makers in the pledge promise to use half recycled material in all their packs by 2030",
    head3="How food makers change their packs", steps=[dict(icon="pencil-ruler", name="New design", points=["Cuts the number of layers in each pack", "Uses one material for the tray and the lid"]), dict(icon="refresh-cw>leaf", name="Recycled input", points=["Signs long contracts with sorting plants", "Tests each batch so that it is safe near food"]), dict(icon="package-open", name="Refill\nservice", points=["Lends strong boxes to shops, washes them after use and sends them out again up to 40 times"]), dict(icon="scale", name="Less weight", points=["Makes each bottle a tenth lighter", "Saves fuel on every truck that leaves the plant"])],
    head4="What makers change first", sub4="(Survey of 90 plant managers)\u00b3", bars4=[("Thinner bottles", 61), ("One material", 44), ("Recycled input", 34), ("Refill service", 17), ("New plants", 9)], unit4="Share of plants that have made the change",
    source="Source: sample data for this template. (1) Survey of the last year. (2) Pledge register. (3) Survey of plants with over 100 staff. Replace with the real source and date.")
ALT = dict(CONTENT, title="Food makers are the main push behind shared cold storage", head="Several groups push for shared storage\u00b9", sub="(Survey of 120 storage groups)", unit="Share of storage groups that name them", bars=[("Food makers", 62), ("Online grocers", 49), ("Drug makers", 38), ("City councils", 22), ("Lenders", 17)], head2="More sites have joined the energy pledge\u00b2", sub2="The number of sites that signed the pledge* grew by 64% in a year",
           groups=[("Country A", [210, 340]), ("Country B", [44, 71]), ("Home", [12, 26])], years=["Dec 2022", "Dec 2023"], frames=[("Before the rule", 1), ("After it", 1)], note="***Note:** Sites that sign the pledge promise to cut their power use by a tenth in three years",
           head3="How storage groups bring goods into shared sites", steps=[dict(icon="map-pin", name="Choose the site", points=["Close to two large cities", "Close to a main road"]), dict(icon="file-check", name="Sign the client", points=["Ten year contract with one large client first", "Short contracts fill the rest"]), dict(icon="truck", name="Share the trucks", points=["Full loads both ways cut the cost of each pallet"])],
           head4="What site owners use most", sub4="(Survey of 60 site owners)\u00b3", bars4=[("Solar roof", 52), ("Shared trucks", 41), ("Night loading", 28)], unit4="Share of site owners who use each way",
           source="Source: sample data for this template. (1) Survey of the last year. (2) Pledge register. (3) Survey of sites with over 5,000 pallets. Replace with the real source and date.")
STRESS = dict(CONTENT, title="Shoppers and retail chains push hardest for the move to recycled packs", bars=CONTENT["bars"] + [("Trade unions", 5)], groups=[(a, [round(v * 1.9) for v in b]) for a, b in CONTENT["groups"]], cut=300)
NOTES = ("Trigger bars and strategy flow. groups: 3 to 5 (name, one value for each year). cut: groups with a value over this are cut, and a white slash marks it. frames: (label, how many years it holds), they add up to the years. steps: 3 or 4 (icon, name, 1 or 2 points). bars4: 3 to 5.")


def draw(s, c):
    plainpage(s, c, c["no"])
    dashes(s, 783, 152, 783, 460)
    dashes(s, 39, 483, 1362, 483)
    # who pushes
    sec(s, 38, 150, 720, c["head"], 14.5)
    txt(s, 38, 178, 500, 20, c["sub"], 10.5, INK, anchor="m", name="Survey note")
    B = c["bars"]
    hbars(s, 175, 208, 461, B, 530 / max(v for _, v in B), "CDD1D6", 17 if len(B) > 6 else 24, 11.5)
    w = key_w(c["unit"], 11)
    key(s, 758 - w, 429, c["unit"], "CDD1D6", 11)
    # the pledge
    sec(s, 820, 150, 545, c["head2"], 14.5)
    txt(s, 820, 178, 545, 20, c["sub2"], 10.5, INK, anchor="m", name="Panel words")
    Q = c["groups"]
    m = len(c["years"])
    tones = [SOFT["teal"], SOFT["blue"], SOFT["amber"]] if m == 3 else [SOFT["blue"], SOFT["amber"]]
    big = [v for _, V in Q for v in V if max(V) > c["cut"]]
    small = [v for _, V in Q for v in V if max(V) <= c["cut"]]
    base, st = 432, 542 / len(Q)
    bw = min(29, st * .264) if len(Q) > 3 else 40
    ks = 50 / max(small) if small else 0
    lo = min(big) * .98 if big else 0
    kb = 143 / (max(big) - lo) if big else 0
    seg(s, 820, base, 1362, base, "C9CCD1", .9, name="Axis")
    for i, (t, V) in enumerate(Q):
        cx = 820 + st * (i + .5)
        cutted = max(V) > c["cut"]
        x = cx - bw * m / 2
        for j, v in enumerate(V):
            h = max(2, 35 + (v - lo) * kb if cutted else v * ks)
            box(s, x + bw * j, base - h, bw, h, fill=tones[j], name=f"Column {t} {c['years'][j]}")
            last = j == m - 1
            lab = num(v)
            wide = tw(lab, 10.5, last) > bw                    # a wide figure leans to the free side, away from the taller column
            txt(s, x + bw * j - (22 if wide else 14), base - h - 19, bw + (22 if wide else 28), 18, lab, 10 if wide else 11, INK, last, align="r" if wide else "c", anchor="m", name="Column value")
        if cutted:
            slash(s, x, base - 19, bw * m, 32, 9)
        txt(s, cx - st / 2, base + 8, st, 20, t, 11.5, INK, align="c", anchor="m", name="Group name")
    # the legend in its frames
    x, j = 1360 - sum(sum(key_w(t, 11) + 24 for t in c["years"][a:a + k]) + 8 + 17 for a, k in zip([sum(q[1] for q in c["frames"][:i]) for i in range(len(c["frames"]))], [q[1] for q in c["frames"]])) + 17, 0
    for i, (t, k) in enumerate(c["frames"]):
        Y = c["years"][j:j + k]
        w = sum(key_w(y, 11) + 24 for y in Y) + 8
        lit = i == 0
        box(s, x, 235, w, 31, fill=WHITE, line=MID if lit else "A4A9AF", lw=1.25, name="Legend frame")
        xx = x + 14
        for y in Y:
            xx = key(s, xx, 250.5, y, tones[j], 11) + 24
            j += 1
        txt(s, x + w / 2 - 90, 270, 180, 19, t, 11, MID if lit else "7C828A", True, align="c", anchor="m", name="Legend frame name")
        x += w + 17
    rich(s, 1153, 304, 212, 78, c["note"], 10.5, INK, name="Chart note")
    # the steps
    sec(s, 38, 503, 730, c["head3"], 14.5)
    box(s, 39, 555, 733, 54, fill="E3EEF9", name="Step band")
    P = c["steps"]
    n = len(P)
    sw = 733 / n
    for i, q in enumerate(P):
        x = 39 + sw * i
        ico(s, q["icon"], x + 27, 582, 40 if ">" in q["icon"] else 36, NAVY, 1.35, accent=NAVY)
        txt(s, x + 56, 556, sw - 60, 52, q["name"], 11.5, INK, True, anchor="m", name="Step name", gap=.95)
        marks(s, x + 6, 619, sw - 18, q["points"], 10.5, 8, .97, indent=19)
    shape(s, [(785, 545), (824, 640), (785, 742)], fill=[(0, WHITE), (100, "B9BEC5")], ang=0, name="Pointer")
    # what is used most
    sec(s, 845, 503, 517, c["head4"], 14.5)
    txt(s, 845, 531, 517, 20, c["sub4"], 11, INK, anchor="m", name="Survey note")
    B = c["bars4"]
    hbars(s, 1025, 566, 707, B, 281 / max(v for _, v in B), SOFT["blue"], 14 if len(B) > 3 else 20, 11.5, name_w=175)
    keys(s, 1105, 731, [(c["unit4"], SOFT["blue"])], 11.5)


make("trigger_bars_strategy_flow", draw, [CONTENT, ALT, STRESS], os.path.dirname(os.path.abspath(__file__)), NOTES)
