"""Gap waterfall and segments.
Idea: today plus the gap makes the need. The gap stands in its own frame, a soft pointer carries the eye to the parts that will
fill it, and the foot row shows when the plans come true.
Takes 3 steps, 2 or 3 boxes, 2 or 3 points, 4 to 7 parts and 2 dials."""
import os
import sys
sys.path[:0] = [os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "..", "tool", "kits")]
from av_charts import *

CONTENT = dict(
    title="Students will need far more rooms than cities have today", page_sub="Halls near campus should bring about half of the new rooms, and agreed plans cover most of the gap", no=17,
    head="Rooms for students in the ten largest cities (thousand)", now=214, gap=151, names=("Rooms in\nuse today", "Rooms still\nto be built", "Rooms needed\nby 2030"),
    note=dict(icon="graduation-cap", text="Cities need **{0:,.0f} thousand rooms by 2030**, which is **{1:.1f} times** the number in use today, as **two students in three** now study away from home"),
    head2="Which rooms will fill the gap", boxes=[("building-2>graduation-cap", "Halls near\ncampus"), ("users>door-open", "Shared\nflats"), ("key-round>bed-double", "Short stay\nrooms")],
    points=["**Halls near campus** should bring about half of the new rooms, as they fill in the first year at **97%** and rent out again each autumn", "**Shared flats** cost a third less to build for each room and suit older students who stay for two years or more", "**Short stay rooms** earn the highest rent, and they serve guests in the summer when students leave"],
    head3="Plans agreed so far cover most of the gap", tag="Year in which the\nagreed plans open", up="Rooms\n(thousand)", parts=[("2025", 12), ("2026", 19), ("2027", 24), ("2028", 31), ("2029", 28), ("2030", 17)],
    dials=[(None, "**{0} of the {1} thousand** missing rooms have a permit", "The other {2} thousand still need land in two cities"), (60, "**Three of the five groups** behind these plans entered\nthe market after 2020", None)],
    source="Source: sample data for this template. Replace with the real source and date.")
ALT = dict(CONTENT, title="Cold rooms for medicine must almost double to serve the smaller towns", page_sub="Agreed plans cover half of the gap, and the other half still needs a power line", head="Cold rooms for medicine (thousand square metres)", now=96, gap=84, names=("Space in\nuse today", "Space still\nto be built", "Space needed\nby 2029"),
           note=dict(icon="thermometer-snowflake", text="Hospitals and pharmacies need **{0:,.0f} thousand square metres by 2029**, which is **{1:.1f} times** the space in use today"), head2="Which sites will fill the gap", boxes=[("plane>warehouse", "Sites near\nairports"), ("hospital>snowflake", "Rooms inside\nhospitals")],
           points=["**Sites near airports** serve a whole region overnight and share their power cost between many clients", "**Rooms inside hospitals** hold the most urgent stock and need a second power line"], head3="Plans agreed so far cover half of the gap", up="Space\n(thousand)", parts=[("2025", 6), ("2026", 11), ("2027", 14), ("2028", 12)],
           dials=[(None, "**{0} of the {1} thousand** square metres have a permit", "The other {2} thousand still need a power line"), (67, "**Two of the three operators** behind these plans\nalready run cold rooms abroad", None)])
STRESS = dict(CONTENT, title="Students in the largest cities will soon need far more rooms than there are today", now=1214, gap=1151, parts=[("2024", 58)] + [(a, b * 7) for a, b in CONTENT["parts"]])
NOTES = ("Gap waterfall and segments. now and gap add to the third column. note: {0} is the need, {1} the need against today. boxes: 2 or 3. points: 2 or 3. parts: 4 to 7 columns. "
         "dials: a share, or None for the sum of the parts against the gap. In that line {0} is the sum of the parts, {1} the gap and {2} what is still open.")


def draw(s, c):
    plainpage(s, c, c["no"])
    sec(s, 38, 146, 690, c["head"], 14.5)
    a, g = c["now"], c["gap"]
    t = a + g
    k = 190 / t
    base = 398
    X = (84, 318, 551)
    box(s, 298, 182, 195, 270, fill="FFF9EC", line=SOFT["amber"], lw=1.25, name="Gap frame")
    ya, yt = base - a * k, base - t * k
    seg(s, 240, ya, 318, ya, "9BA1A8", 1.0, name="Connector")
    seg(s, 473, yt, 551, yt, "9BA1A8", 1.0, name="Connector")
    for x, y, h, tone, v, nm, b in ((X[0], ya, a * k, "D2D5D9", a, c["names"][0], False), (X[1], yt, g * k, SOFT["amber"], g, c["names"][1], True), (X[2], yt, t * k, SOFT["teal"], t, c["names"][2], False)):
        box(s, x, y, 156, h, fill=tone, name="Step column")
        txt(s, x, y - 23, 156, 21, num(v), 12.5, INK, True, align="c", anchor="m", name="Step value")
        txt(s, x - 16, 403, 188, 44, nm, 11.5, INK, b, align="c", anchor="m", name="Step name")
    q = c["note"]
    box(s, 69, 469, 652, 77, fill=WHITE, line=SOFT["amber"], lw=1.25, name="Note frame")
    ico(s, q["icon"], 110, 507, 46, NAVY, 1.4)
    rich(s, 158, 471, 548, 73, q["text"].format(t, t / a), 12, INK, anchor="m", name="Note", gap=1.08)
    soft_tip(s, 742, 225, 530, 36)
    # right
    sec(s, 797, 146, 560, c["head2"], 14.5)
    rbox(s, 797, 198, 564, 332, 50, fill=[(0, "FBFCFE"), (100, "DCE9F7")], ang=90, name="Panel")
    B = c["boxes"]
    n = len(B)
    w = (521 - 13 * (n - 1)) / n
    for i, (ic, nm) in enumerate(B):
        x = 821 + (w + 13) * i
        box(s, x, 233, w, 66, fill=WHITE, line="B9C0C8", lw=1.0, name="Segment box")
        ico(s, ic, x + 35, 266, 50, NAVY, 1.3, accent=TEAL)
        txt(s, x + 66, 235, w - 70, 62, nm, 11.5, INK, True, anchor="m", name="Segment name")
    marks_mid(s, 832, 310, 522, 505, c["points"], 11.5, 13, 1.08)
    dashes(s, 39, 570, 1361, 570)
    # foot
    sec(s, 38, 590, 740, c["head3"], 14.5)
    shape(s, [(39, 630), (188, 630), (220, 689), (188, 748), (39, 748)], fill=SOFT["teal"], name="Tag")
    txt(s, 48, 632, 140, 114, c["tag"], 11.5, INK, True, anchor="m", name="Tag words")
    shape(s, [(263, 630), (306, 674), (285, 674), (285, 748), (241, 748), (241, 674), (220, 674)], fill=SOFT["amber"], name="Up arrow")
    turn(s, 263, 706, 82, 38, c["up"], 10.5, bold=True, name="Arrow words")
    P = c["parts"]
    n = len(P)
    st = 487 / n
    vbars(s, [311 + st * (i + .5) for i in range(n)], 719, 66 / max(v for _, v in P), [v for _, v in P], min(46, st * .56), "D2D5D9", names=[p for p, _ in P], npt=11.5, ny=6, axis=(311, 798))
    dash_box(s, 809, 590, 552, 157, "8E9AA8", 1.25, 2, fill="F5F6F8", name="Dial panel")
    done = sum(v for _, v in P)
    if done > g:
        from avkit import WARN
        WARN.append("DATA parts: more than the gap")
    for (v, t1, t2), cy in zip(c["dials"], (629, 708)):
        v = round(100 * done / g) if v is None else v
        donut(s, 864, cy, 33, 24, [v, 100 - v], [STEEL, "DDE1E6"], rim=None, name="Dial")
        txt(s, 834, cy - 11, 60, 22, f"{v}%", 12, INK, True, align="c", anchor="m", name="Dial value")
        f = lambda z: z.format(num(done), num(g), num(g - done))
        h1 = sq_height([f(t1)], 11, 445, 0) + (sq_height([f(t2)], 10.5, 425, 0) + 2 if t2 else 0)
        y = marks(s, 912, cy - h1 / 2, 445, [f(t1)], 11, 0)
        if t2:
            y = cy - h1 / 2 + sq_height([f(t1)], 11, 445, 0) + 2
            disc(s, 937, y + lh(10.5) / 2, 3, line=MID, lw=1.0, name="Second mark")
            txt(s, 950, y, 408, 40, f(t2), 10.5, INK, name="Second line")


make("gap_waterfall_segments", draw, [CONTENT, ALT, STRESS], os.path.dirname(os.path.abspath(__file__)), NOTES)
