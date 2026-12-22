"""Merger equation rows: each row names a fund, shows the firms it joined as a small sum of plates, and lists what the new group can do.
One idea: plates, plus signs and a soft arrow read as an equation, so the logic of each deal is clear before any words.
Takes 2 to 5 rows, each with 2 or 3 firms and with or without a new name."""
import os
import sys

sys.path[:0] = [os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "..", "tool", "kits")]
from av_models import *

CONTENT = {
    "title": "Small newspapers join forces to pay for one strong news room", "sub": "Four ways in which local news firms came together since 2022", "no": 16, "report": "Report name", "letter": "B", "tabs": ("Cut Costs", "Join Forces"), "active": 1,
    "source": "Source: Talks with the four owners, spring 2026. The names and the numbers on this page are made up and only show how the rows can be filled.",
    "head": "Who Joined, and What Came Out of It",
    "rows": [("Owner A", ["Paper A", "Paper B"], None, "Two morning papers with one shared news room", ["One team of 64 people has written for both papers since March", "Each paper keeps its own name, its own editor and its own front page", "Both papers run through one print plant at night, and the other plant was sold", "Readers who take both papers pay $19 a month and not $26"]),
             ("Owner B", ["Paper C", "Radio A"], None, "A paper and a radio station that sell their adverts as one team from the same office", ["Shops buy one package for the paper, the radio and the website", "Adverts sold in this way grew by a third in the first year", "Reporters record their own stories, so one trip gives two pieces of work", "The two firms still keep their own books and their own boards"]),
             ("Owner C", ["Paper D", "Paper E"], "Paper F", "Two weekly papers became one, with two pages that differ from town to town", ["The new paper comes out twice a week and has 32 pages in place of 20", "It reaches 41,000 homes, which is more than both old papers together", "Eleven of the 58 jobs were lost, all of them in print and delivery", "The town pages are still written by the people who live there"]),
             ("Owner D", ["Site A", "Site B", "Site C"], "Site D", "Three news sites for single towns now share one name and one app", ["Readers pick their town in the app and see its news first", "9,200 people pay for the app, and half of them joined in the last six months", "One person in each town writes, and two more edit for all three towns", "The next step is a page for each of the four villages in the valley"])]}
ALT = dict(CONTENT, title="Three rows give each case more room", sub="Three ways in which local news firms came together since 2022", rows=[CONTENT["rows"][0], CONTENT["rows"][2], CONTENT["rows"][3]], source=CONTENT["source"].replace("four owners", "three owners"))
STRESS = dict(CONTENT, title="Five rows with three points each still keep the plates and signs clear", sub="Five ways in which local news firms came together since 2022", source=CONTENT["source"].replace("four owners", "five owners"), rows=[(a, b, c_, d, p[:3]) for a, b, c_, d, p in CONTENT["rows"]] + [("Owner E", ["Paper G", "Paper H"], "Paper J", "Two free papers joined and now live from adverts for jobs", ["Delivery runs once a week with 90 vans", "One booking desk takes the adverts for all 14 towns", "Yearly contracts now make up most of the income"])])
NOTES = "2 to 5 rows: fund, 2 or 3 firms, new name or None, one sentence of up to 90 letters, 3 or 4 points of up to 80 letters (3 with five rows). Real logos are used when they are on file."


def plus(s, cx, cy, z, color, name="Plus sign"):
    a, t = z / 2, z * .15
    pol(s, [(cx - t, cy - a), (cx + t, cy - a), (cx + t, cy - t), (cx + a, cy - t), (cx + a, cy + t), (cx + t, cy + t), (cx + t, cy + a), (cx - t, cy + a), (cx - t, cy + t), (cx - a, cy + t), (cx - a, cy - t), (cx - t, cy - t)], fill=color, name=name)


def draw(s, c):
    hue = ("blue", "teal")[c["active"]]
    bankpage(s, c, c["no"], c["letter"], c["tabs"], c["active"], hue)
    lit = HUES[hue]
    bar_head(s, 39, 1362, c["head"])
    n = len(c["rows"])
    p = (742 - 191) / n
    h = p - 10
    for r, (fund, parts, new, words, points) in enumerate(c["rows"]):
        y0, y1 = 191 + r * p, 191 + r * p + h
        m = (y0 + y1) / 2
        ln(s, 165, m, 179, m, "C9CED5", 1.0, name="Row link")
        box(s, 39, y0, 161, y1, fill="FFFFFF", line="D4D8DD", lw=1.0, name="Fund box")
        box(s, 158, m - 25, 165, m + 25, fill=lit[2], name="Fund tab")
        mark(s, 99, m, fund, r * 2 + (r > 2), 44, 15, stack=True, room=(100, min(84, h - 20)))
        box(s, 179, y0, 658, y1, fill="FFFFFF", line="D4D8DD", lw=1.0, name="Deal box")
        k3 = len(parts) == 3
        top = y0 + (h * (.35 if n < 5 else .29) if not k3 else h * .28)
        wide = new is None
        size, pt = (26, 16) if wide else (21, 12.5)
        xs = (293, 545) if wide else (249, 417)
        for i, q in enumerate(parts[:2]):
            mark(s, xs[i], top, q, r * 2 + i + 1, size, pt, room=(150 if wide else 118, h * .42))
        plus(s, 419 if wide else 333, top, 21, lit[2])
        if new:
            pol(s, [(499, top - 15), (505, top - 15), (518, top), (505, top + 15), (499, top + 15), (508, top)], fill=[(0, "D5DAE0"), (100, "8D949D")], ang=0, name="Result arrow")
            mark(s, 586, top, new, r * 2 + 4, 23, 13.5, room=(130, h * .42))
        if k3:
            plus(s, 249, y0 + h * .54, 18, lit[2])
            mark(s, 249, y0 + h * .81, parts[2], r * 2 + 3, 21, 12.5, room=(118, h * .30))
        rich(s, 325 if k3 else 195, y0 + h * (.56 if n < 5 else .48), 648 if k3 else 642, y1 - (5 if n < 5 else 6), words, 12, INK, align="c", anchor="m", gap=1.02, name="Deal words")
        u = h / len(points)
        for i, t in enumerate(points):
            y = y0 + u * (i + .5)
            box(s, 671, y - 4, 678, y + 3, fill=lit[1], name="Point mark")
            rich(s, 689, y - 12, 1362, y + 12, t, 12.5, INK, anchor="m", name="Point")
        if r < n - 1:
            ln(s, 671, y1 + 5, 1361, y1 + 5, "8D949D", 1.0, dash="dash", name="Row rule")


make("merger_equation_rows", draw, [CONTENT, ALT, STRESS], os.path.dirname(os.path.abspath(__file__)), NOTES)
