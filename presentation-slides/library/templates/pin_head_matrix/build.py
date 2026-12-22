"""Pin head matrix: changes across the top under numbered map pins, what each one asks for in open frames, and its effect in one tinted band.
One idea: the tinted band at the foot carries the effect, so the eye runs down from the cause to what it means.
Takes 3 to 5 changes with 1 to 3 points in each cell."""
import os
import sys

sys.path[:0] = [os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "..", "tool", "kits")]
from av_models import *

CONTENT = {
    "title": "Four city rules change how hotels run kitchens and rooms", "sub": "The rules start in January, and the first visits by the city follow in June", "icon": "hotel", "no": 27, "report": "Report name  |  Month Year",
    "source": "Source: City council papers, talks with eight hotels", "note": "Note: (1) The meter sends its number to the city by radio", "corner": "New\nrule", "rows": ("What it\nasks for", "What it\nmeans"),
    "cols": [("Water\nmeters", ["Each floor needs its own meter^^(1)^^ by the end of June", "Hotels pay more once a guest uses over 180 litres a day"], ["Older hotels spend $40K on new pipes and meters"]),
             ("Food\nwaste", ["Kitchens with over 50 seats weigh their food waste every evening", "The waste goes into closed bins, and a farm or a gas plant picks it up within two days"], ["Menus get shorter, and the food bill falls by about 6%"]),
             ("Plastic", ["No small plastic bottles in the rooms", "Soap and shampoo come from pumps on the wall"], ["Saves $1.20 for each night that a guest stays"]),
             ("Heat at\nnight", ["Halls stay at 16 degrees after ten in the evening", "Pools are covered when they close", "The city pays a third of the price of a new heat pump"], ["Lower gas bills from the first winter", "Night staff need a new plan", "Guests may ask for one more blanket"])]}
ALT = dict(CONTENT, title="Three city rules give each point more room", cols=CONTENT["cols"][:3])
STRESS = dict(CONTENT, title="Five city rules with full cells still keep their frames clear", cols=CONTENT["cols"] + [("Clean\nlaundry", ["Towels are washed only when a guest asks", "Soap for the wash needs a green mark", "Water from the last rinse is used again"], ["Fewer loads and less wear on towels", "Staff finish one hour earlier"])])
NOTES = "3 to 5 changes. Head up to two lines of 10 letters. Up to three points a cell, nine lines in the upper row and seven in the lower one."


def draw(s, c):
    tabpage(s, c, c["icon"], c["no"], note=c.get("note", ""))
    n = len(c["cols"])
    lit, eff = HUES["blue"], HUES["amber"]
    pol(s, corner(140, 522, 1239, 727, 36, "tr bl"), fill=[(0, "FBE9CB"), (60, "FDF4E3")], ang=0, name="Effect band")
    pol(s, corner(140, 138, 312, 249, 36, "tr br"), fill="E3E6EA", name="Corner head")
    rich(s, 156, 138, 306, 249, c["corner"], 14, DARK, True, "c", "m", name="Corner head text")
    open_panel(s, 139 * U, 138 * U, 1100 * U, 589 * U, color="D3D6DA", lw=2.5, r=36 * U)
    for y, t, (deep, main, soft, _) in ((360, c["rows"][0], lit), (624.5, c["rows"][1], eff)):
        fade_line(circ(s, 232.5, y, 62.5, fill="FFFFFF", line=main, lw=7.5 * U * 72, name="Row ring"), [(0, main), (45, main), (100, soft)], 125)
        rich(s, 176, y - 50, 289, y + 50, t, 14, "14171B", True, "c", "m", name="Row name")
    gap, a0, a1 = 20, 334, 1239
    w = (a1 - a0 - gap * (n - 1)) / n
    pt = 12 if n < 5 else 11
    for k, (head, points, effect) in enumerate(c["cols"]):
        a, b = a0 + k * (w + gap), a0 + k * (w + gap) + w
        for y0, y1 in ((138, 248), (293, 496)):
            path(s, [(b, y0), (b, y1 - 30)] + arc(b - 28, y1 - 28, 28, 0, 90, 12) + [(a, y1)], "A9AEB5", 1.0, name="Open frame")
        drop_pin(s, a + 20, 187, 20, k + 1, [(0, lit[2]), (100, lit[1])][::-1], lit[1])
        rich(s, a + 52, 156, b - 8, 216, head, 14 if n < 5 else 13, "14171B", True, anchor="m", gap=.94, name="Change name")
        rich(s, a, 290, b - 18, 490, "\n".join(points), pt, INK, gap=.96 if n < 5 else .92, after=4.5 if n < 5 else 3, bullet="\u25AA", bcolor=lit[1], ind=.17, name="Points")
        rich(s, a, 546, b - 18, 716, "\n".join(effect), pt, INK, gap=.96, after=4.5, bullet="\u25AA", bcolor=eff[0], ind=.17, name="Effects")
        if k < n - 1:
            ln(s, b, 551, b, 698, eff[1], 1.25, name="Effect divider")


make("pin_head_matrix", draw, [CONTENT, ALT, STRESS], os.path.dirname(os.path.abspath(__file__)), NOTES)
