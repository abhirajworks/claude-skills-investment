"""Seed asset cases: three cases on top show how a first group of assets became a listed vehicle, each with four glowing number tiles inside one
dashed frame, and two local cases below show the same idea at home. A numbered strip gives the reasons. The one idea: before, after and proof
stand in one column for each case."""
import os
import sys
sys.path[:0] = [os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "..", "tool", "kits")]
from av_slides import *

CONTENT = {
    "title": "Empty Mills (2/3) | What Three Other Cities Did with Theirs", "sub": "An old mill can become homes, a hotel or workshops, and each of them needs a different kind of owner", "no": 26, "report": "City Planning | New Life for Old Walls", "source": "Source: add source",
    "head": "What was done elsewhere | Three mills with a new use", "link": "Turned into",
    "cases": [{"a": ("Mill A", 0), "ta": "A cotton mill of five floors that stood empty for eighteen years", "b": ("Homes A", 0), "tb": "Opened in May 2018 with 140 flats and a school on the ground floor", "tiles": [("140", "Flats"), ("Rs 3.1 Bn", "Cost"), ("4 Years", "To Build"), ("97%", "Let Now")]},
              {"a": ("Mill B", 6), "ta": "A flour mill beside the river, with brick walls one metre thick", "b": ("Hotel B", 6), "tb": "Opened in September 2021 as a hotel with 210 rooms and a roof garden", "tiles": [("210", "Rooms"), ("Rs 5.4 Bn", "Cost"), ("6 Years", "To Build"), ("71%", "Full Now")]},
              {"a": ("Mill C", 9), "ta": "A wool mill of three long halls, right next to a railway station", "b": ("Yard C", 9), "tb": "Opened in March 2023 with 85 workshops for small firms and a shared canteen", "tiles": [("85", "Units"), ("Rs 0.9 Bn", "Cost"), ("2 Years", "To Build"), ("100%", "Let Now")]}],
    "note": "Numbers inside this frame come from the owners in June 2026 | The cost includes the land",
    "head2": "What could happen here | Two empty mills, each with an owner who wants to sell",
    "local": [{"a": ("Mill D", 4), "text": "Six dry floors on the edge of the old town, with a sound roof and room for sixty cars", "b": ("Firm A", 7), "stats": [("11,000 sq m", "Floor space"), ("120 flats", "Would fit inside"), ("Rs 2.6 Bn", "Cost to rebuild"), ("3 years", "Time to build")]},
              {"a": ("Mill E", 5), "text": "A brick mill on the canal. The top floor burned in 2012 and has to come off", "b": ("Firm B", 1), "stats": [("7,500 sq m", "Floor space"), ("70 workshops", "Would fit inside"), ("Rs 1.1 Bn", "Cost to rebuild"), ("2 years", "Time to build")]}],
    "why": "Why not build something new?", "reasons": ["The walls are paid for", "People love the old front", "A station is close to both"]}
ALT = dict(CONTENT, title="Partner Clinics | From a Few Wards to a Chain of Many", sub="Three groups began with a few rented wards, and each of them now runs a chain", no=27, report="Health Services | Where to Open Next", source="(1) In the second year. Source: add source",
           head="How the chains began | Three examples from abroad", link="Grew into",
           cases=[{"a": ("Clinic A", 1), "ta": "Rented 6 wards to a scan operator and kept its own doctors", "b": ("Group A", 1), "tb": "Ran 40 sites in two countries by May 2019 and has doubled since", "tiles": [("$0.7 Bn", "Value"), ("85", "Sites"), ("9 Years", "Term Left"), ("24%", "Margin")]},
                  {"a": ("Clinic B", 3), "ta": "Rented 11 wards for eye care in smaller towns", "b": ("Group B", 3), "tb": "Ran 65 sites in one country by August 2022", "tiles": [("$1.4 Bn", "Value"), ("130", "Sites"), ("12 Years", "Term Left"), ("27%", "Margin")]},
                  {"a": ("Clinic C", 8), "ta": "Sold 4 kidney care wards and rents them back for ten years", "b": ("Group C", 8), "tb": "Ran 90 sites in three countries by February 2020", "tiles": [("$2.2 Bn", "Value"), ("210", "Sites"), ("7 Years", "Term Left"), ("21%", "Margin")]}],
           note="Numbers inside this frame are as of March 2026 | The margin is for the last full year", head2="What happens here | Two hospital groups already share wards with a partner",
           local=[{"a": ("Clinic D", 10), "text": "Rents three scan rooms to a partner for 12 years, with staff paid by the partner", "b": ("Care A", 2), "stats": [("42 a day", "Scans"), ("Rs 0.3 Bn", "Yearly sales"), ("31%", "Margin^(1)^"), ("4% a year", "Rise in rent")]},
                  {"a": ("Clinic E", 11), "text": "Rents a floor of 24 beds to a kidney care partner that brought its own machines", "b": ("Care B", 6), "stats": [("70 a day", "Sessions"), ("Rs 0.2 Bn", "Yearly sales"), ("26%", "Margin^(1)^"), ("5% a year", "Rise in rent")]}],
           why="Why do hospitals like this model?", reasons=["No money tied up in machines", "Steady rent from day one", "More patients for other wards"])
STRESS = dict(CONTENT, title="Longer words in every text box test how much this page can hold", why="Why not build something new on the land?",
              cases=[dict(q, ta=a, tb=b, tiles=q["tiles"][:n]) for q, a, b, n in zip(CONTENT["cases"], (
                  "A cotton mill of five floors and a tower that stood empty and locked for eighteen years",
                  "A flour mill beside the river, with brick walls one metre thick and only a few small windows",
                  "A wool mill of three long halls and a yard, right next to the main railway station"), (
                  "Opened in May 2018 with 140 flats, a school on the ground floor and a garden on the roof",
                  "Opened in September 2021 as a hotel with 210 rooms, a roof garden and a boat landing",
                  "Opened in March 2023 with 85 workshops for small firms, a shared canteen and a nursery"), (3, 4, 4))],
              local=[dict(CONTENT["local"][0], text="Six dry floors on the edge of the old town, with a sound roof, two lifts and room for sixty cars in the yard"),
                     dict(CONTENT["local"][1], text="A brick mill on the canal. The top floor burned in 2012 and has to come off before any work can start")],
              reasons=["The walls are already paid for", "People love the old brick front", "A railway station is close to both"])

NOTES = ("cases: 2 or 3, each with an owner, a vehicle, two texts of up to 85 letters and 3 or 4 tiles. local: 2, each with two logos, a text of up to 100 letters and 4 numbers. "
         "reasons: 2 to 4, up to 32 letters with 3 of them. The dashed frame marks numbers that share one date, and the note names the date.")

TILE = [(0, "7DB2EE"), (45, "3A76BE"), (100, "0F3568")]


def draw(s, c):
    g = Stage(s)
    page_glow(g, c, c["no"])
    g.text(39, 128, 1200, 25, c["head"], 13.5, TEAL, anchor="m", name="Block head")
    n = len(c["cases"])
    pw = 414.5
    gap = (1323 - n * pw) / (n - 1)
    if n == 2:
        pw, gap = 642, 39
    for i, q in enumerate(c["cases"]):
        x = 40.5 + i * (pw + gap)
        g.rect(x, 166, pw, 223, fill="DFE8F8", name="Case panel")
        for y, who, t in ((173, q["a"], q["ta"]), (262, q["b"], q["tb"])):
            g.rect(x + 6.5, y, 66, 53, fill=WHITE, name="Logo box")
            g.logo(x + 7.5, y + 5, 64, 44, *who, pt=10.5, ms=25, stack=True, caps=False)
            g.rect(x + 76, y, pw - 83, 53, fill=WHITE, name="Case box")
            g.text(x + 82, y, pw - 92, 53, t, 11.5, "22282F", anchor="m", gap=.95, name="Case words")
        drop(g, x + 167, 238, 78, 16)
        g.text(x + 195, 234, 200, 21, c["link"], 12, TEAL, anchor="m", name="Link words")
        m = len(q["tiles"])
        tw, tg = (89, (pw - 13 - 89 * m) / (m - 1)) if m == 4 else ((pw - 13 - 30) / 3, 15)
        for k, (a, b) in enumerate(q["tiles"]):
            tx = x + 6.5 + k * (tw + tg)
            sh = g.pill(tx, 329, tw, 47, r=3, fill=TILE, ang=90, name="Number tile")
            shadow(sh, 3, 1, 90, 25)
            g.text(tx, 332, tw, 22, a, 12, WHITE, True, "c", "m", name="Tile number")
            g.text(tx, 352, tw, 19, f"({b})", 10.5, WHITE, align="c", anchor="m", name="Tile label")
    g.rect(40, 322, 1323, 61.5, line=MID, lw=1.6, dash="lgDash", name="Date frame")
    g.text(41, 395, 34, 18, "Note:", 9.5, "2B3138", italic=True, anchor="m", name="Frame note")
    g.rect(76, 399, 30, 10, line=MID, lw=1.4, dash="dash", name="Frame key")
    g.text(113, 395, 900, 18, c["note"], 9.5, "2B3138", italic=True, anchor="m", name="Frame note")
    g.line(39, 424, 1361, 424, "2B3440", 1.0, name="Middle rule")
    g.text(38, 446, 1300, 25, c["head2"], 13.5, TEAL, anchor="m", name="Block head")
    for i, q in enumerate(c["local"]):
        x = 40 + i * 690
        g.rect(x + 105, 485, 421, 53, fill="CBDAF5", name="Local band")
        for bx, who in ((x, q["a"]), (x + 525, q["b"])):
            g.rect(bx, 485, 106, 53, fill=WHITE, line="1F3E8A", lw=1.4, dash="dash", name="Logo frame")
            g.logo(bx + 5 + (3 if len(who[0]) > 7 else 0), 487, 96, 49, *who, pt=12, ms=22, caps=False)
        g.text(x + 116, 485, 402, 53, q["text"], 11.5, "22282F", anchor="m", gap=.95, name="Local words")
        for k, (a, b) in enumerate(q["stats"]):
            cx = x + 68 + k * 162
            g.text(cx - 80, 553, 160, 24, a, 13.5, "1D4F91", True, "c", "m", name="Local number")
            g.rect(cx - 69, 579, 138, 2.6, fill=[(0, "4E6D86", 0), (50, "3B586F"), (100, "4E6D86", 0)], ang=0, name="Number rule")
            g.text(cx - 80, 582, 160, 21, b, 11.5, "2B3138", align="c", anchor="m", name="Number label")
    g.rect(40, 631, 375.5, 36.5, fill="CBDAF5", name="Question band")
    g.text(46, 631, 366, 36, c["why"], 12.5, "22282F", True, anchor="m", name="Question")
    m = len(c["reasons"])
    st = (1361 - 429 + 15) / m
    for k, t in enumerate(c["reasons"]):
        x = 429.5 + k * st
        g.disc(x + 16, 649.3, 16, fill="46556B", name="Reason disc")
        g.text(x, 633, 32, 32, str(k + 1), 13.5, WHITE, True, "c", "m", name="Reason number")
        g.rect(x + 39, 631, st - 54, 36.5, fill=[(0, "0B2A5C"), (50, "2C66B2"), (100, "7DB2EE")], ang=0, name="Reason bar")
        g.text(x + 41, 631, st - 58, 36, t, 12.5, WHITE, align="c", anchor="m", name="Reason words")


make("seed_asset_cases", draw, [CONTENT, ALT, STRESS], os.path.dirname(os.path.abspath(__file__)), NOTES)
