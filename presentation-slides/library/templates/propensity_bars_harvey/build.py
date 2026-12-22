"""Propensity bars with Harvey balls.
Idea: items ranked by potential stand in three framed groups, and each item keeps its column down the page, so the balls
under it show why it ranks there. Lit, dark grey and light grey mark the groups. Takes 3 groups, 9 to 16 items, 3 to 5 tests."""
import os
import sys
sys.path[:0] = [os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "..", "tool", "kits")]
from av_charts import *

CONTENT = dict(icon="graduation-cap",
    title="English and Coding Work Well Online, Crafts Need a Workshop", sub="What decides it: tools, clear answers, lessons that can be used again and the cost of one more student",
    head="How well each course works without a classroom", axis="Better online",
    groups=[dict(name="Taught online with good results", tone=0, items=[("English", 94, (0, 3, 4, 1)), ("Coding", 88, (0, 4, 3, 1)), ("Book keeping", 74, (0, 4, 4, 0)), ("Writing", 63, (0, 1, 3, 2)), ("Law basics", 52, (0, 3, 4, 1)),
                                                                           ("Design", 44, (1, 1, 2, 2))]),
            dict(name="Works best as a mix\nof online and class", tone=1, items=[("Music", 31, (2, 2, 3, 3)), ("Photo", 26, (2, 1, 3, 2)), ("Machine building", 21, (3, 4, 2, 3)), ("Building design", 16, (2, 2, 2, 3)), ("Teaching", 13, (1, 1, 2, 3))]),
            dict(name="Likely to stay\nin the workshop", tone=2, items=[("Nursing", 9, (4, 3, 1, 4)), ("Cooking", 6, (4, 2, 1, 3)), ("Wood work", 4, (4, 3, 0, 4)), ("Dance", 3, (3, 2, 1, 3))])],
    left="More students for each teacher", right="More hours of practice", tests=["Need for tools and a workshop", "Answers that are clearly right or wrong", "Lessons that can be used again", "Cost of one more student"],
    points=["Few tools | let a student start at home at once", "Clear answers | let a computer mark the work in a few seconds", "Lessons used again | spread the cost of one good film",
            "Low cost for one more student | keeps the fee small"],
    source="Source: sample data for this template\nNote: Balls show the score from 0 to 4 quarters. Replace with the real source and date.", report="Regional Learning Report  |  Month Year")
ALT = dict(CONTENT, icon="store", report="Regional Shops Report  |  Month Year", title="Shops for Daily Needs Do Better on the Street Than in the Mall", sub="What decides it: visitors of their own, daily use and simple supply", head="How well each kind of shop does outside the mall", axis="Better outside",
           groups=[dict(name="Do well on any street", tone=0, items=[("Bakery", 91, (0, 4, 3)), ("Pharmacy", 83, (1, 3, 4)), ("Coffee", 69, (1, 4, 2)), ("Flowers", 47, (2, 2, 3))]),
                   dict(name="Do well in both", tone=1, items=[("Shoes", 29, (2, 1, 3)), ("Glasses", 23, (2, 1, 4)), ("Books", 15, (3, 2, 3))]), dict(name="Need the mall", tone=2, items=[("Cinema", 7, (4, 0, 1)), ("Games hall", 5, (3, 1, 1))])],
           left="More visits in a week", right="More need for other shops nearby", tests=["Need for shops nearby", "Use on each day", "Simple supply"],
           points=["Few shops nearby | are no problem for a shop that people visit on purpose", "Daily use | brings the same people back each week without an advert", "Simple supply | keeps the shop small and its goods fresh"])
EXTRA = iter((1, 2, 1, 1, 2, 3, 3, 2, 4, 3, 2, 4, 1, 3, 2))         # one more score for each course
STRESS = dict(CONTENT, sub="What decides it: tools, clear answers, lessons used again, cost and teacher training", tests=CONTENT["tests"] + ["Time to train a new teacher"], groups=[dict(g, items=[(t, v, q + (next(EXTRA),)) for t, v, q in g["items"]]) for g in CONTENT["groups"]])
NOTES = ("Propensity bars with Harvey balls. groups: 3, each with tone 0 (lit), 1 (dark grey) or 2 (light grey) and items (name, potential 0 to 100, one score 0 to 4 for each test). tests: 3 to 5. points: 3 or 4, 'Lead | rest'.")


def draw(s, c):
    tabpage(s, c, c.get("icon", "chart-column"), 11)
    side_panel(s, 139, 140, 1134, 470)
    head(s, 140, 140, 567, 29, c["head"], 13, inset=24)
    X0, X1, TOP, AX = 203, 1274, 188, 330
    dart(s, [(180, AX), (180, 191)], NAVY, 1.75, name="Potential arrow", kind="arrow")
    turn(s, 167, 262, 140, 18, c["axis"], 11, INK, -90, True, name="Potential label")
    GS = c["groups"]
    gap = 7
    # each group is as wide as its items need, with a floor for its name
    need = [max(len(g["items"]) * 1.0, 2.6) for g in GS]
    unit = (X1 - X0 - gap * (len(GS) - 1)) / sum(need)
    x = X0
    tone_line = [NAVY, "595E65", SILVER]
    tone_bar = [LITBAR, "8D9197", "B4B7BB"]
    tone_ball = [NAVY, "6B7077", "A6AAAF"]
    cxs, split = [], None
    for g, nd in zip(GS, need):
        w = nd * unit
        t = g["tone"]
        rbox(s, x, TOP, w, AX - TOP, 12, line=tone_line[t], lw=1.0, name="Group frame")
        txt(s, x + 10, TOP + 8, w - 20, 44, g["name"], 12.5, INK, True, align="c", name="Group name", gap=.95)
        k = len(g["items"])
        st = (w - 20) / k
        for i, (name, v, q) in enumerate(g["items"]):
            cx = x + 10 + st * (i + .5)
            h = max(2, 117 * v / 100.0)
            if h > 6:
                shoulder(s, cx - 17, AX - 1, 34, h, fill=tone_bar[t], r=.3, name=f"Bar {name}")
            else:
                box(s, cx - 17, AX - 1 - h, 34, h, fill=tone_bar[t], name=f"Bar {name}")
            txt(s, cx - st / 2 + 1, AX + 4, st - 2, 34, name, 10.5, INK, align="c", name="Item name", gap=.92)
            cxs.append((cx, tone_ball[t], q))
        if t == 1 and split is None:
            split = x + w * .27
        x += w + gap
    split = split or (X0 + X1) / 2
    txt(s, X0, 370, 420, 20, c["left"], 12.5, KEY, True, anchor="m", name="Left label")
    txt(s, X1 - 420, 370, 420, 20, c["right"], 12.5, SLATE, True, align="r", anchor="m", name="Right label")
    dart(s, [(split - 1, 400), (X0, 400)], NAVY, 1.75, name="Left arrow", kind="arrow")
    dart(s, [(split + 1, 400), (X1, 400)], "595E65", 1.75, name="Right arrow", kind="arrow")
    m = len(c["tests"])
    st = (601 - 406) / m
    off = min(33, st - 10.5)
    for j, t in enumerate(c["tests"]):
        y = 406 + st * j
        txt(s, X0, y, 420, 19, t, 12 if m < 5 else 11, INK, anchor="m", name="Test name")
        for cx, col, q in cxs:
            harvey(s, cx, y + off, 9.5 if m < 5 else 7.5, q[j], col)
        if j < m - 1:
            seg(s, X0, y + st - 1, X1, y + st - 1, FOG, 1.0, name="Test rule")
    # numbered reasons
    side_panel(s, 139, 638, 1134, 88)
    P = c["points"]
    k = len(P)
    ws = [max(120, tw(t.replace(" | ", " "), 12) / 3.4 * 1.12) for t in P]
    sc = (1274 - 157 - 45 * k - 28 * (k - 1)) / sum(ws)
    ws = [w * min(sc, 2.2) for w in ws]
    x = 157
    for i, t in enumerate(P):
        pin(s, x + 18, 638, i + 1, 17.5, fill=[(0, NAVY), (100, "94B3D9")], pt=16)
        color_lead(txt(s, x + 45, 636, ws[i], 78, t, 12, INK, name="Reason"), KEY)
        x += 45 + ws[i] + 14
        if i < k - 1:
            seg(s, x, 638, x, 703, SILVER, 1.0, name="Reason divider")
        x += 14


make("propensity_bars_harvey", draw, [CONTENT, ALT, STRESS], os.path.dirname(os.path.abspath(__file__)), NOTES)
