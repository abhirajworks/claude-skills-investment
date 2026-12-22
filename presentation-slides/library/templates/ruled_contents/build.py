"""Ruled contents table. One heavy rule under the title, accent column heads between two grey rules, and tall rows banded in pale
grey with a hairline between them. Number, section and page range. Takes 4 to 9 rows: the row height fills the page."""
import os, sys
sys.path[:0] = [os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "..", "tool", "kits")]
from av_frames import *

H = ("No.", "Section", "Pages")
CONTENT = {"title": "What Is Inside", "no": 3, "heads": H, "rows": [("How Small Dairies Compete With Large Ones", "3-9"), ("A shorter trip from farm to shop leaves more of the price with the farmer", "10-14"),
           ("What buyers look for in milk from nearby", "15-18"), ("Four ways to cut the cost of one litre", "19-24"), ("Our view of milk prices and farm income to 2032", "26"), ("Next steps", "28-30")]}
ALT = {"title": "Contents", "no": 2, "heads": H, "rows": [("Where the market stands", "3-6"), ("What changes by 2030", "7-12"), ("Who is placed to win", "13-19"), ("What we would do", "20-24")]}
STRESS = {"title": "What Is Inside the Full Report and Its Annexures", "no": 104, "heads": H, "rows": [
    ("A shorter trip from farm to shop leaves more of the price with the farmer in the hill regions", f"{100 + k * 9}-{107 + k * 9}") for k in range(9)]}
NOTES = "Ruled contents table. 4 to 9 rows. Section name up to 95 letters, page range up to 7 digits."


def draw(s, c):
    title(s, c["title"], .37, .44, 11.8, .54, 27, INK, False, LIGHT)
    line(s, .365, 1.095, 12.965, 1.095, "14171B", 1.3, name="Title rule")
    icon(s, "house", 12.77, .16, .19, color=MID, weight=1.75)
    k = len(c["rows"])
    y0, y1, foot = 1.415, 1.975, 7.155
    h = min((foot - y1) / k, 1.2)
    foot = y1 + h * k
    pt = 16.5 if k < 8 else 15
    for y in (y0, y1):
        line(s, .365, y, 12.965, y, "8E9399", 1.25, name="Head rule")
    put(s, .37, y0, 1.42, y1 - y0, c["heads"][0], 16.5, MID, True, name="Head", align="c", anchor="m")
    put(s, 1.885, y0, 6, y1 - y0, c["heads"][1], 16.5, MID, True, name="Head", anchor="m")
    put(s, 10.4, y0, 2.48, y1 - y0, c["heads"][2], 16.5, MID, True, name="Head", align="c", anchor="m")
    for i, (name, pg) in enumerate(c["rows"]):
        y = y1 + i * h
        if i % 2 == 0:
            rect(s, .37, y + .01, 12.59, h - .01, fill="F0F1F3", name="Row band")
        if i:
            line(s, .37, y, 12.96, y, "C6CACF", .8, name="Row line")
        put(s, .37, y, 1.42, h, f"{i + 1:02d}", pt, "33383E", name="Number", align="c", anchor="m")
        put(s, 1.98, y, 8.3, h, name, pt, "33383E", name="Section", anchor="m")
        put(s, 10.4, y, 2.48, h, pg, pt, "33383E", name="Page", align="c", anchor="m")
    line(s, .365, foot, 12.965, foot, "8E9399", 1.25, name="Foot rule")
    put(s, .02, 7.2, .24, .18, str(c["no"]), 9, MID, True, name="Page number", align="r", anchor="m")
    rect(s, .335, 7.22, .014, .1, fill=MID, name="Foot mark")


make("ruled_contents", draw, [CONTENT, ALT, STRESS], os.path.dirname(os.path.abspath(__file__)), NOTES)
