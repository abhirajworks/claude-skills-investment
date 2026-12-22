"""Bars beside pair list: yearly deals as bars with a second count in a tinted column, and on the right a list of real pairs,
each an owner in a soft oval, an arrow, the company it bought and the field it works in. One idea: the totals and the names behind them sit side by side.
Takes 4 to 7 years and 5 to 8 pairs."""
import os
import sys

sys.path[:0] = [os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "..", "tool", "kits")]
from av_models import *

CONTENT = {
    "title": "Small food brands find their best street at the airport", "sub": "Travellers have time to look, and most of them want something fresh before the flight", "no": 13, "report": "Report name", "source": "Source: Airport shop lists, talks with 30 brands. Sample figures.",
    "letter": "B", "tabs": ("Where to Open", "What to Sell"), "active": 0,
    "h1": "81 New Shops in Six Years, and 60 of Them Since 2023", "h2": "Eight Brands and the Airport of Their First Shop",
    "bar_head": "Shops opened by brands with under 50 shops", "side_head": "Airports\nWith a Shop",
    "bars": [("2025", 21, 17), ("2024", 24, 13), ("2023", 15, 11), ("2022", 11, 8), ("2021", 3, 3), ("2020", 7, 5)],
    "cols": ("Brand", "Airport", "What It Sells"),
    "pairs": [("Brand A", "Airport A", "croissant", "Warm bread"), ("Brand B", "Airport B", "fish", "Fish and rice"), ("Brand C", "Airport C", ("apple", "cup-soda"), "Fruit and juice"), ("Brand D", "Airport D", "coffee", "Coffee and cake"),
              ("Brand E", "Airport A", "beef", "Grilled meat"), ("Brand F", "Airport E", ("wheat", "milk"), "Oats and yoghurt"), ("Brand G", "Airport F", "candy", "Sweets as a gift"), ("Brand H", "Airport F", "soup", "Hot soup")]}
ALT = dict(CONTENT, title="Four years and five pairs give each line more room", bars=CONTENT["bars"][:4], pairs=CONTENT["pairs"][:5], h1="71 New Shops in Four Years", h2="Five Brands and the Airport of Their First Shop")
STRESS = dict(CONTENT, title="Seven years and long names still keep every row in line", bars=CONTENT["bars"] + [("2019", 2, 2)], letter="C", active=1, h1="83 New Shops in Seven Years, and 60 of Them Since 2023",
              pairs=[(a.replace("Brand", "Kitchen"), b, i, t) for a, b, i, t in CONTENT["pairs"][:6]] + [("Bakers G", "Airport F", "candy", "Sweets and cakes to go"), ("Bakers H", "Airport F", "soup", "Hot soup, all year")])
NOTES = "4 to 7 years, newest first: label, deals, second count. 5 to 8 pairs: owner, company, icon or icon pair, field up to 24 letters. Real logos are used when they are on file. letter, tabs and active set the section mark."


def draw(s, c):
    hue = ("blue", "teal")[c["active"]]
    bankpage(s, c, c["no"], c["letter"], c["tabs"], c["active"], hue)
    lit = HUES[hue]
    bar_head(s, 39, 677, c["h1"])
    bar_head(s, 723, 1362, c["h2"])
    box(s, 523, 195, 677, 732, fill="EFF1F3", name="Second count column")
    ln(s, 39, 195, 677, 195, lit[1], 1.5, name="Table rule")
    ln(s, 39, 245, 677, 245, lit[1], 1.5, name="Table rule")
    rich(s, 46, 196, 520, 244, c["bar_head"], 13, INK, True, anchor="m", name="Bar head")
    rich(s, 526, 196, 675, 244, c["side_head"], 13, INK, True, "c", "m", gap=.95, name="Second head")
    n = len(c["bars"])
    p = (732 - 245) / n
    top = max(b for _, b, _ in c["bars"])
    ln(s, 96.5, 250, 96.5, 727, "A9AEB5", 1.0, name="Bar base")
    for k, (yr, b, v) in enumerate(c["bars"]):
        y = 245 + p * (k + .5)
        h = min(36, p * .46)
        box(s, 97, y - h / 2, 97 + 403 * b / top, y + h / 2, fill=[(0, lit[1]), (100, mix(lit[1], lit[2], .75))] if b == top else "C5CAD1", ang=0, name="Deal bar")
        rich(s, 97, y - 13, 97 + 403 * b / top, y + 13, str(b), 13, WHITE if b == top else INK, b == top, "c", "m", name="Deals")
        rich(s, 40, y - 13, 92, y + 13, yr, 13, INK, b == top, "c", "m", name="Year")
        rich(s, 526, y - 13, 675, y + 13, str(v), 13.5, INK, b == top, "c", "m", name="Second count")
        if k:
            ln(s, 39, 245 + p * k, 677, 245 + p * k, "D9DCE0", .75, name="Row rule")
    ln(s, 39, 732, 677, 732, lit[1], 1.5, name="Table rule")
    ln(s, 700, 150, 700, 735, "B4B9BF", 1.0, dash="dash", name="Page divider")
    for (a, b), t in zip(((723, 845), (932, 1054), (1067, 1362)), c["cols"]):
        box(s, a, 196, b, 224, fill=[(0, "FFFFFF"), (100, "F3F5F7")], name="Column head")
        ln(s, a, 196, a, 224, "D9DCE0", .75, name="Column head edge")
        ln(s, b, 196, b, 224, "D9DCE0", .75, name="Column head edge")
        ln(s, a, 224.5, b, 224.5, "0B2A4A", 2.25, name="Column head rule")
        rich(s, a + 3, 196, b - 3, 223, t, 14, DARK, True, "c", "m", name="Column head text")
    m = len(c["pairs"])
    q = (739 - 230) / m
    for k, (a, b, icn, t) in enumerate(c["pairs"]):
        y = 230 + q * (k + .5)
        rr = min(24, q * .38)
        ln(s, 845, y, 924, y, "5A6B80", 1.25, name="Pair line")
        fade_line(next(x for x in reversed(list(s.shapes)) if x.name == "Pair line"), [(0, "C3CBD6"), (100, "2B3A4F")])
        path(s, [(918, y - 5), (929, y), (918, y + 5)], "2B3A4F", 1.25, name="Pair arrow")
        for cx, name, g in ((784, a, k), (993, b, k + 3)):
            shadow(oval(s, (cx - 61) * U, (y - rr) * U, 122 * U, 2 * rr * U, fill=[(0, "FFFFFF"), (70, "FFFFFF"), (100, "EEF1F5")], ang=90, line="E4E8ED", lw=.75, name="Name oval"), 5, 2, 90, 26)
            mark(s, cx, y, name, ord(name[-1]) - 65 + (0 if cx < 900 else 3), 17 if len(name) < 11 else 14, 11 if len(name) < 11 else 10, room=(94, rr * 1.25))
        pair_icon(s, icn, 1100, y, min(38, q * .60), "14294D", lit[1], 1.35)
        rich(s, 1152, y - 14, 1361, y + 14, t, 13, INK, anchor="m", name="Field")
        if k < m - 1:
            ln(s, 1067, 230 + q * (k + 1), 1361, 230 + q * (k + 1), "C3C8CF", .9, dash="sysDash", name="Pair rule")
    ln(s, 1067, 739, 1361, 739, lit[2], 1.25, name="Table rule")


make("bars_beside_pair_list", draw, [CONTENT, ALT, STRESS], os.path.dirname(os.path.abspath(__file__)), NOTES)
