"""Tombstone fade cards: deals on a grid of equal cards, in three looks. 'fade' gives large cards with a coloured cap and a pale inner sheet,
'grid' gives up to fifteen thin framed cards with buyer over target, and 'dated' gives cards with a date head and one line on each firm.
The one idea: every deal gets the same room, so the count makes the point and one small mark or frame picks out the ones that matter."""
import os
import sys
sys.path[:0] = [os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "..", "tool", "kits")]
from av_slides import *

CONTENT = {
    "look": "fade", "title": "Ten bridges opened since 2019, and the longest is over a kilometre", "sub": "Four carry roads, three carry walkers, two carry trains and one lifts to let ships pass", "no": 72, "source": "",
    "strip": "Bridges Opened Since 2019",
    "cards": [("320 metres", "River A", 1, "Road Bridge", "Sep 2025", "Design and Build"), ("85 metres", "Canal B", 4, "Foot Bridge", "May 2025", "Builder"), ("1,140 metres", "Bay C", 6, "Rail Bridge", "Nov 2024", "Lead Builder"),
              ("210 metres", "River D", 5, "Road Bridge", "Jun 2024", "Design and Build"), ("46 metres", "Park E", 8, "Foot Bridge", "Apr 2024", "Builder"), ("540 metres", "River A", 1, "Rail Bridge", "Oct 2023", "Lead Builder"),
              ("130 metres", "Harbour F", 10, "Lift Bridge", "Aug 2022", "Builder"), ("275 metres", "Canal B", 4, "Road Bridge", "Mar 2022", "Design and Build"), ("60 metres", "Town G", 0, "Foot Bridge", "Jul 2021", "Builder"), ("390 metres", "Valley H", 9, "Road Bridge", "May 2019", "Lead Builder")]}
_N = [("Family A", 1, "Bakery", "Shop A", 4, "Rs 24 Mn", "Oct 2025"), ("Family B", 9, "Book Shop", "Shop B", 8, "Not disclosed", "Jul 2025"), ("Chain C", 0, "Garden Centre", "Shop C", 10, "Rs 210 Mn", "May 2025"), ("Family D", 5, "Toy Shop", "Shop D", 6, "Rs 16 Mn", "Dec 2024"),
      ("Staff E", 3, "Bike Repair", "Shop E", 2, "Rs 9 Mn", "Sep 2024"), ("Chain F", 11, "Pharmacy", "Shop F", 7, "Rs 85 Mn", "Aug 2024"), ("Family G", 4, "Flower Stand", "Shop G", 1, "Not disclosed", "Mar 2024"), ("Chain H", 6, "Hardware Shop", "Shop H", 8, "Rs 130 Mn", "Nov 2023"),
      ("Family I", 10, "Tea House", "Shop I", 5, "Rs 31 Mn", "Jun 2023"), ("Staff J", 7, "Print Shop", "Shop J", 3, "Not disclosed", "Feb 2023"), ("Family K", 8, "Butcher", "Shop K", 2, "Rs 44 Mn", "Oct 2022"), ("Chain L", 2, "Shoe Shop", "Shop L", 9, "Rs 62 Mn", "Apr 2022"),
      ("Staff M", 1, "Record Shop", "Shop M", 0, "Rs 5 Mn", "Jan 2022"), ("Family N", 3, "Ice Cream Bar", "Shop N", 11, "Not disclosed", "Jul 2021"), ("Chain O", 9, "Laundry", "Shop O", 1, "Rs 58 Mn", "Mar 2021")]
ALT = {"look": "grid", "title": "Fifteen Local Shops Found a New Owner with Help from This Team", "sub": "Families, chains and staff bought them between March 2021 and October 2025", "no": 32, "source": "",
       "key": "Our Client", "cards": [dict(buyer=(a, b), sector=c_, target=(d, e), size=f, date=h, client="buyer" if i in (4, 6) else "target") for i, (a, b, c_, d, e, f, h) in enumerate(_N)]}
D_ = lambda date, buyer, verb, target, size, text, lit=False: dict(date=date, buyer=buyer, verb=verb, target=target, size=size, text=text, lit=lit)  # noqa: E731
STRESS = {"look": "dated", "title": "Eight museum projects are paid for, and two more still need money", "no": 26, "source": "", "key": "Paid with Public Money",
          "cards": [D_("Oct 2025", ("City A", None), "Gave to", ("Clock Museum", 8), "Rs 64 Mn", "A dry cellar for the 900 clocks that could never be shown before", True), D_("Jun 2025", ("Donor A", 1), "Gave to", ("Toy Museum", 6), "Rs 12 Mn", "New lamps that do not fade the paint on old dolls and trains"),
                    D_("Apr 2025", ("Donor B", 9), "Gave to", ("Ship Museum", 7), "Rs 38 Mn", "A ramp to the deck, so that everyone can reach the wheel"), D_("Dec 2024", ("County B", 4), "Gave a loan of", None, "Rs 95 Mn", "Six village museums share one workshop where paintings are cleaned", True),
                    D_("Aug 2024", ("Donor C", 0), "Gave to", ("Mill Museum", 2), "Rs 21 Mn", "The water wheel turns again after thirty years"), D_("May 2024", ("Donor D", 3), "Gave to", ("Glass Museum", 5), "Rs 47 Mn", "A new roof, two ovens and a class for children on every Sunday"),
                    D_("Nov 2023", ("Donor E", 10), "Gave to", ("Radio Museum", 11), "Rs 8 Mn", "Volunteers now repair old sets for visitors and sell them in the shop"), D_("Mar 2023", ("Donor F", 6), "Gave to", ("Farm Museum", 1), "Rs 29 Mn", "Stables for four horses that pull the visitor carts from the bus stop"),
                    D_("Ongoing", None, "", None, "Rs 70 Mn", "Raising money for a lift in a castle that has 212 steps"), D_("Ongoing", None, "", None, "Rs 18 Mn", "Looking for a new home for a set of old maps")]}

NOTES = ("look: 'fade' (up to 10 cards: size, name, mark, type, date, role), 'grid' (up to 15: buyer, sector, target, size, date, client 'buyer' or 'target' gets the lit mark), "
         "'dated' (up to 10: date, buyer, verb, target, size, one line of up to 75 letters, lit for the dashed frame). Names pass through the logo helper, so real logos appear when a deck has them.")


def star(g, x, y, r=7.5):
    g.disc(x, y, r, fill=[(0, "5B97DA"), (100, "174A84")], ang=60, name="Client mark")
    g.multi([[(x - r * .42, y + r * .30), (x, y - r * .42), (x + r * .42, y + r * .30)]], close=False, line=WHITE, lw=1.3, name="Client mark sign")


def fade(g, c):
    page_rule(g, c, c["no"])
    g.frame(140, 153.5, 1120, 47.5, r=13, corners="tl tr", fill=NAVY, name="Deal strip")
    g.text(150, 154, 1100, 47, c["strip"], 14.5, WHITE, True, "c", "m", name="Deal strip words")
    TW = [([(0, "7CC7BE"), (24, "A9DCD5"), (100, "BFE6E1")], [(0, "ECF7F5"), (100, "BFE6E1")]), ([(0, "98B4DC"), (24, "BFD0EB"), (100, "CCD9F0")], [(0, "EDF2FA"), (100, "CCD9F0")])]
    n = 5
    for i, (amt, nm, k, kind, date, role) in enumerate(c["cards"]):
        x, y = 138.5 + (i % n) * 234, 228 + (i // n) * 252
        a, b = TW[(i % n) % 2]
        g.pill(x, y, 184, 217, r=13, fill=a, ang=90, name="Deal card")
        g.pill(x, y + 52, 184, 165, r=13, fill=b, ang=90, name="Deal sheet")
        g.text(x, y + 4, 184, 45, amt, 15.5, "1C2B3C", True, "c", "m", name="Deal size")
        g.logo(x + 22, y + 64, 140, 50, nm, k, pt=17, ms=36, caps=False, ground=a[2][1])
        g.line(x + 31, y + 130, x + 150, y + 130, "1E2B3A", 1.0, name="Deal rule")
        g.text(x + 8, y + 144, 168, 62, f"**{kind}**\n{date}\n{role}", 12, "33414F", align="c", gap=.96, name="Deal facts")


def grid(g, c):
    g.vivid = True
    page_bold(g, c, c["no"])
    for i, q in enumerate(c["cards"]):
        x, y = 39.5 + (i % 5) * 274.4, 146 + (i // 5) * 203.5
        g.rect(x, y, 224.5, 181, fill=WHITE, line="C3C7CC", lw=.9, name="Deal card")
        cx = x + 112
        for side, yy, h, pt, ms in (("buyer", y + 8, 42, 18, 36), ("target", y + 74, 38, 16, 31)):
            nm, k = q[side]
            w = g.logo(x + 14, yy, 196, h, nm, k, pt=pt, ms=ms) or 120
            if q["client"] == side:
                star(g, min(cx + w / 2 + 11, x + 214), yy + 7)
        g.text(x + 6, y + 52, 212, 20, q["sector"], 12, "2B323A", align="c", anchor="m", name="Sector")
        fade_rule(g, cx - 74, cx + 74, y + 118)
        who = q[q["client"]][0]
        g.text(x + 6, y + 122, 212, 56, f"**{q['size']}**\nAdvised {who}\n{q['date']}", 12, "22282F", align="c", gap=.87, name="Deal facts")
    star(g, 1218, 762)
    g.text(1236, 752, 130, 20, c["key"], 11, "33383F", italic=True, anchor="m", name="Client key")


def dated(g, c):
    g.vivid = True
    page_plain(g, c, c["no"])
    for i, q in enumerate(c["cards"]):
        x, y = 39 + (i % 5) * 267.3, 156 + (i // 5) * 315
        live = q["buyer"] is not None
        g.rect(x, y, 254, 253.5, fill=WHITE, line="D6D9DD", lw=1.3, name="Deal card")
        g.rect(x, y, 254, 28.5, fill="A3D8D0" if live else "D9DBDE", name="Date head")
        g.text(x, y, 254, 28, q["date"], 12, "1E2833", True, "c", "m", name="Date")
        if q["lit"]:
            g.rect(x - 6, y - 5, 266, 264.5, line=CORAL, lw=1.7, dash="dash", name="Lit frame")
        if live and q["target"]:
            nm, k = q["buyer"]
            if k is None:
                g.text(x + 14, y + 50, 110, 40, nm, 14, "33383F", True, "c", "m", name="Seller")
            else:
                g.logo(x + 12, y + 42, 112, 44, nm, k, pt=14, ms=30, caps=False)
            g.text(x + 12, y + 88, 112, 16, q["verb"], 10, "3A4048", align="c", anchor="m", name="Deal verb")
            nm, k = q["target"]
            g.logo(x + 118, y + 80, 128, 46, nm, k, pt=13.5, ms=30, caps=False)
        elif live:
            g.logo(x + 40, y + 52, 174, 52, *q["buyer"], pt=17, ms=40, caps=False)
            g.text(x + 40, y + 108, 174, 16, q["verb"], 10, "3A4048", align="c", anchor="m", name="Deal verb")
        g.text(x + 8, y + 142 if live else y + 170, 238, 28, q["size"], 15, "30363D", align="c", anchor="m", name="Deal size")
        g.text(x + 12, y + 180 if live else y + 84, 232, 68, "- " + q["text"], 12, "22282F", ind=18, mark="\u2022", mark_color=MID, gap=.96, name="Deal words")
    g.rect(114, 747, 49, 17, line=CORAL, lw=1.7, dash="dash", name="Key frame")
    g.text(176, 746, 300, 20, c["key"], 12, "33383F", anchor="m", name="Key words")


def draw(s, c):
    {"fade": fade, "grid": grid, "dated": dated}[c["look"]](Stage(s), c)


make("tombstone_fade_cards", draw, [CONTENT, ALT, STRESS], os.path.dirname(os.path.abspath(__file__)), NOTES)
