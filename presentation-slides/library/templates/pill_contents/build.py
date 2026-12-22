"""Contents page of long pills. Each section is a ringed number, a small link, and a page wide white pill that carries the
section name, one line under it and a lit page number at its right end. Soft glow and dot fields sit in two corners.
Takes 4 to 8 sections: the rows close up as the count grows. A section without a line sets its name in the middle."""
import os, sys
sys.path[:0] = [os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "..", "tool", "kits")]
from av_frames import *

CONTENT = {"title": "What Is In This Report", "report": "Harbour Towns\u00a0|\u00a0How Small Ports Earn", "no": 3, "rows": [
    ("Small Ports in Brief", "Ships call four times a week in the busy season", "6"),
    ("The Five Harbour Towns", "Fish, ferries and timber each carry one town", "11"),
    ("Who Runs the Quay", "Town councils own most berths and lease them to local firms", "19"),
    ("Repairs, New Cranes, and What They Cost", "", "25"),
    ("How We Can Help", "", "31")]}
ALT = {"title": "What This Report Covers", "report": "Report name\u00a0|\u00a0Month Year", "no": 2, "rows": [
    ("The Market Today", "Where the money sits and who holds it", "4"), ("What Changes Next", "Three forces that move share by 2030", "9"),
    ("Who Is Placed To Win", "", "15"), ("What To Do Now", "Five moves for the next twelve months", "21")]}
STRESS = {"title": "What Is In This Report", "report": "A Longer Report Name That Runs On\u00a0|\u00a0Month Year", "no": 4, "rows": [
    ("Small Ports and Where They Came From", "A hundred years of fishing and trade, told through the towns that grew and the ones that emptied", "6"),
    ("The Five Harbour Towns", "Fish, ferries and timber each carry one town, and two of them now live from summer guests", "13"),
    ("Who Runs the Quay", "Town councils own most berths and lease them to local firms for ten years at a time", "18"),
    ("What One Berth Earns", "Income and cost of a berth through one full year, from the ice months to the summer rush", "27"),
    ("Repairs, New Cranes, Deeper Water, and Lessons From Ten Years of Building", "", "35"),
    ("Risks and How They Are Handled", "Storms, licences and pricing, in the order that matters", "42"),
    ("Outlook to 2035", "", "49"), ("Data Tables and Method", "Sources, terms and how the estimates were made", "104")]}
NOTES = "Contents page of long pills. 4 to 8 sections: name up to 70 letters, line up to 100 letters (may be empty), page number up to 3 digits."


def draw(s, c):
    n = mark(s)
    rect(s, 0, 0, 13.333, 7.5, fill=[(0, "D3E1F6"), (14, "EAF1FB"), (32, WHITE), (60, WHITE), (80, "E3ECFA"), (100, "B4CCF3")], ang=329, name="Page glow")
    dots(s, "tr", 3.7, 1.75)
    dots(s, "br", .85, 3.4, size=.06, top=42, low=8, cy=2.2)
    dots(s, "bl", .62, 1.5, size=.05, top=40, low=8, cy=5.4, ymax=6.95)
    grouped(s, n, "Page glow")
    title(s, c["title"], L, .16, 11.8, .56, 27, "44546A", False, LIGHT)
    line(s, L, 1.095, R, 1.095, MID, 1.1, name="Title rule")
    k = len(c["rows"])
    p = .925 if k == 5 else min(1.08, 5.35 / k)
    h = .63 if k == 5 else min(.70, p * .78)
    y0 = 1.455
    for i, (name, sub, pg) in enumerate(c["rows"]):
        y = y0 + i * p
        m = y + h / 2
        d = min(.54, h * .9)
        shadow(oval(s, L, m - d / 2, d, d, fill=[(0, WHITE), (100, "E3EDF8")], ang=90, line=NAVY, lw=2.75, name="Number ring"), 3, 2, 70, 40)
        put(s, L, m - .15, d, .3, f"{i + 1:02d}.", 15 if h > .55 else 13, INK, True, name="Number", align="c", anchor="m")
        line(s, L + d + .02, m, 1.335, m, "AEBBCB", .75, name="Link")
        x = L + d - .025
        poly(s, [(x - .055, m), (x, m - .055), (x + .055, m), (x, m + .055)], fill=WHITE, line=NAVY, lw=.9, name="Link mark")
        sh = pill(s, 1.335, y, 11.635, h, fill=[(0, "D5E5F6"), (9, "E4EEF9"), (26, WHITE), (100, WHITE)], ang=0, line="B9C6D6", lw=.6, dash="sysDot", name="Section pill")
        shadow(sh, 3, 3, 80, 55, "1B2A3C")
        oval(s, 1.335 - .055, m - .055, .11, .11, fill=WHITE, line="C2CCD8", lw=.6, name="Link end")
        big, small = (16.5, 12.5) if h > .55 else (15, 11.5)
        if sub:
            t = m - (big + small + 1) * 1.2 / 72 / 2
            put(s, 1.76, t, 9.9, big * 1.2 / 72, name, big, INK, True, name="Section name")
            put(s, 1.76, t + big * 1.2 / 72 - .01, 9.9, small * 1.2 / 72, sub, small, INK, name="Section line")
        else:
            put(s, 1.76, y, 9.9, h, name, big, INK, True, name="Section name", anchor="m")
        q = h - .19
        pill(s, 11.985, y + .095, .87, q, fill=[(0, "6FA3DB"), (16, MID), (84, MID), (100, "6FA3DB")], ang=0, name="Page pill")
        put(s, 11.985, y + .095, .87, q, pg, 14, WHITE, True, name="Page number", align="c", anchor="m")
    line(s, L, 7.07, R, 7.07, "8A929C", 1.0, name="Foot rule")
    put(s, L, 7.18, 8, .2, c["report"], 9, SLATE, name="Report name")
    line(s, 12.68, 7.15, 12.68, 7.38, "6D7681", .9, name="Foot mark")
    put(s, 12.74, 7.16, .26, .22, str(c["no"]), 11, MID, True, name="Page number", align="c", anchor="m")


make("pill_contents", draw, [CONTENT, ALT, STRESS], os.path.dirname(os.path.abspath(__file__)), NOTES)
