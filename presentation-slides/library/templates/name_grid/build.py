"""Names in a quiet grid: thanks, advisers, a board, an expert panel. Four columns, each entry hangs on a short accent bar: name in the
accent, role and firm under it. One hairline parts the rows. Takes 8 to 28 names in 3 or 4 columns: rows fill from the left."""
import os, sys
sys.path[:0] = [os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "..", "tool", "kits")]
from av_frames import *

_N = ["First Surname", "Dr. First Surname", "First Longsurname", "Longfirst Surname", "First Surname", "Dr. First Longsurname", "First Surname", "F. Longsurname",
      "First Surname", "Longfirst Surname", "Dr. F. Surname", "First Surname", "First Surname", "Longfirst Longsurname", "First Surname", "Dr. First Surname",
      "First Longsurname", "First Surname", "Longfirst Surname", "First Surname", "F. L. Surname", "Longfirst Longersurname", "First Surname", "First Longsurname"]
_R = ["Chair,\nNational Growers Forum", "Owner,\nFarm A", "Head of Buying,\nGrocery Chain B", "Station Manager,\nCold Store C",
      "Lead Researcher,\nInstitute of Plant Health", "Partner,\nFarm D and Daughters", "Head Chef,\nSchool Kitchens E", "Director,\nCity Food Office", "Secretary,\nBeekeepers Union", "Owner,\nGreenhouses F and G",
      "Fleet Manager,\nDelivery Firm H", "Head of Quality,\nDairy I", "Teacher,\nCollege of Farming", "Buyer,\nMarket Hall J", "Owner,\nOrchard K", "Former Head,\nSeed Bank L", "Adviser,\nWater Board",
      "Owner,\nMill and Bakery M", "Planner,\nHarbour Office", "Owner,\nFarm Shop N", "Head of Loans,\nCredit Union O", "Engineer,\nPump Maker P", "Head of Sales,\nGrocery Chain B", "Head Gardener,\nCity Parks and Schools Q"]
CONTENT = {"title": "With Thanks to (1/2)", "report": "Fresh Food Report\u00a0|\u00a0Month Year", "icon": "wheat", "no": "03", "cols": 4, "people": list(zip(_N, _R))}
ALT = {"title": "Advisory Board", "report": "Report name\u00a0|\u00a0Month Year", "icon": "users", "no": "31", "cols": 3, "people": list(zip(_N[:11], _R[:11]))}
STRESS = {"title": "With Thanks to Our Readers and Experts (1/2)", "report": "A Longer Report Name That Runs On\u00a0|\u00a0Month Year", "icon": "users", "no": "118", "cols": 4,
          "people": [("Dr. Longerfirst Longersurname", "Director of Research and Training,\nRegional College of Farming and Food")] * 26}
NOTES = "Name grid. 8 to 28 people in 3 or 4 columns. Name up to 30 letters, then role and firm on two lines of up to 42 letters."


def draw(s, c):
    page(s, dict(c, sub="", source=""), "tab", c["icon"], c["no"])
    t = s.shapes.title
    t.top, t.height = Inches(.34), Inches(.52)
    k, m = len(c["people"]), c["cols"]
    nr = -(-k // m)
    x0, x1, y0 = 1.31, 12.65, 1.31
    p = min(1.28, 5.72 / nr) if nr < 5 else (.96 if nr < 7 else 5.6 / nr)
    cw = (x1 - x0) / m
    big, small = (13.5, 11.5) if nr < 7 else (12.5, 10.5)
    hn, hr = big * 1.2 / 72, 2 * small * 1.2 / 72
    for i, (name, role) in enumerate(c["people"]):
        x, y = x0 + (i % m) * cw, y0 + (i // m) * p
        rect(s, x, y + .02, .02, hn + hr - .06, fill=MID, name="Name bar")
        put(s, x + .13, y - .02, cw - .2, hn, name, big, MID, True, name="Name")
        put(s, x + .13, y - .03 + hn, cw - .18, hr, role, small, "14171B", name="Role and firm")
    for j in range(1, nr):
        y = y0 + j * p - (p - hn - hr) / 2 - .03
        line(s, x0, y, x1, y, "DDE1E6", .8, name="Row line")


make("name_grid", draw, [CONTENT, ALT, STRESS], os.path.dirname(os.path.abspath(__file__)), NOTES)
