"""Contents table with bracket heads. Three columns (number, name, page) each hang from a thin rule that turns down at its right
end and runs to the foot, like a tab divider. Main sections are bold on a deeper tint, their parts sit under them on a paler
one. A soft grey open frame holds the table. Takes 8 to 16 rows, any mix of sections and parts."""
import os, sys
sys.path[:0] = [os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "..", "tool", "kits")]
from av_frames import *

HEADS = ("No.", "Section", "Page")
CONTENT = {"title": "What Is Inside", "report": "Night Trains Report\u00a0|\u00a0Month Year", "icon": "train-front", "no": "03", "heads": HEADS, "rows": [
    ("1", "The Night Train Market Today", "06"), ("2", "Why Do Some Lines Fill Every Bed All Year?", "10"), ("3", "Short Routes Earn Less Than the Long Ones", "15"),
    ("4", "Lines That Run Today", "22"), ("", "Alpine", "23"), ("", "Baltic", "31"), ("", "Coast to Coast", "42"), ("", "Capital Cities", "55"), ("", "Southern Sun", "66"),
    ("5", "Lines in Planning", "78"), ("", "Lake District", "79"), ("", "North / Far North", "88"), ("", "Islands by Ferry", "101"), ("6", "Terms & How We Counted", "112")]}
ALT = {"title": "Table of Contents", "report": "Report name\u00a0|\u00a0Month Year", "icon": "book-open", "no": "03", "heads": HEADS, "rows": [
    ("1", "Market in Brief", "05"), ("2", "Demand", "07"), ("", "Homes", "08"), ("", "Business", "14"), ("3", "Supply", "19"), ("", "Operators", "21"), ("", "New builds", "27"), ("4", "Outlook to 2030", "33"), ("5", "Annexures", "40")]}
STRESS = {"title": "What Is Inside, and the Order in Which to Read the Full Report", "report": "A Longer Report Name That Runs On\u00a0|\u00a0Month Year", "icon": "train-front", "no": "102", "heads": ("Sr. No.", "What each section covers", "Page"),
          "rows": [("1", "The Night Train Market Today and How the Next Ten Years Differ From the Last Ten", "06"), ("2", "Why Some Lines Fill Every Bed All Year and What the Half Empty Ones Do Differently", "10"),
                   ("3", "Lines That Run Today", "22"), ("", "Alpine, with the two tunnels and the four valley stations", "23"), ("", "Baltic", "31"), ("", "Coast to Coast", "42"), ("", "Capital Cities", "55"), ("", "Southern Sun", "66"),
                   ("4", "Lines in Planning", "78"), ("", "Lake District", "79"), ("", "North / Far North", "88"), ("", "Islands by Ferry", "101"),
                   ("5", "New Trains, Loans and Lessons for Owners", "112"), ("", "Buying new", "113"), ("", "Rebuilding old", "127"), ("6", "Terms & How We Counted", "139")]}
NOTES = "Contents table with bracket heads. 8 to 16 rows. A row with a number is a main section (bold, deeper tint), a row without one is a part of it."


def draw(s, c):
    page(s, dict(c, sub="", source=""), "tab", c["icon"], c["no"])
    t = s.shapes.title
    t.top, t.height = Inches(.34), Inches(.52)
    k = len(c["rows"])
    x0, x1, y0 = 1.32, 12.65, 1.31
    h = min(.322, 4.62 / k) if k > 11 else min(.48, 4.55 / k)
    top, foot = 1.77, 1.77 + k * h
    a, b, d = 2.255, 11.48, x1                       # where the three brackets turn down
    r = .36
    fade_line(s, [(x0, y0), (x0, foot + .16 - r)] + arc(x0 + r, foot + .16 - r, r, 180, 90, 12) + [(x1, foot + .16)], "B9C0C8", 2.4,
              ((0, 100), (55, 70), (100, 12)), name="Open frame")
    for i, (num, name, pg) in enumerate(c["rows"]):
        y = top + i * h
        rect(s, x0 + .175, y, x1 - x0 - .33, h, fill="D3DEEC" if num else "E9EFF7", name="Row main" if num else "Row part")
        if i:
            line(s, x0 + .175, y, x1 - .155, y, WHITE, .75, name="Row line")
        put(s, x0 + .175, y, a - x0 - .175, h, num, 11.5, "14171B", True, name="Number", align="c", anchor="m") if num else None
        put(s, a + .125, y, b - a - .3, h, name, 11.5, "14171B", bool(num), name="Section" if num else "Part", anchor="m")
        put(s, b + .02, y, x1 - .155 - b, h, pg, 11.5, "14171B", bool(num), name="Page", align="c", anchor="m")
    q = .12
    for lo, hi in ((x0 + .175, a), (a + .125, b), (b + .1, d)):
        poly(s, [(lo, y0), (hi - q, y0)] + arc(hi - q, y0 + q, q, -90, 0, 8) + [(hi, foot)], close=False, line=MID, lw=1.4, name="Bracket")
    put(s, x0 + .175, y0, a - x0 - .175, top - y0, c["heads"][0], 13, MID, True, name="Head", align="c", anchor="m")
    put(s, a + .125, y0, 6, top - y0, c["heads"][1], 13, MID, True, name="Head", anchor="m")
    put(s, b + .02, y0, x1 - .155 - b, top - y0, c["heads"][2], 13, MID, True, name="Head", align="c", anchor="m")


make("bracket_contents", draw, [CONTENT, ALT, STRESS], os.path.dirname(os.path.abspath(__file__)), NOTES)
