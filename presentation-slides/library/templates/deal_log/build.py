"""Deal log: up to fourteen deals as tinted strips with white windows for the logos. The one idea: the tone of a strip shows the kind of deal, so
the mix can be read before a single word is. Two looks: one wide log with remarks, or two short logs side by side."""
import os
import sys
sys.path[:0] = [os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "..", "tool", "kits")]
from av_slides import *

F = lambda *q: [(t, k) for t, k in q]  # noqa: E731
A, B, C_, D, E_ = ("Fund A", 1), ("Fund B", 0), ("Fund C", 4), ("Fund D", 6), ("Fund E", 9)
CONTENT = {
    "title": "How Small Cinemas Found New Money and New Owners", "sub": "Fourteen deals worth about USD 270 Mn since June 2023", "no": 23, "report": "Leisure | A Night at the Cinema",
    "source": "Note: Sizes are in USD Mn, and NM means that no size was given | (1) Paid in two parts. Source: add source", "heads": ["Deal Date", "Cinema", "Deal Type", "Deal Size", "Partner(s)", "What Changes"], "types": ["Purchase", "New Money", "Merger", "Rent Deal", "Rebuild"],
    "deals": [("Feb 2026", F(("Cinema A", 8)), "New Money", "18", F(A), "Pays for softer seats and a new sound system in eleven halls"),
              ("Jan 2026", F(("Cinema B", 0)), "Purchase", "42", F(("Chain A", 7)), "Chain A closes two halls and keeps the one that has the old organ and the balcony"),
              ("Nov 2025", F(("Cinema C", 10), ("Cinema D", 5)), "Merger", "36", F(("Cinema C", 10), ("Cinema D", 5)), "Two family firms now share one ticket desk and one film buyer"),
              ("Aug 2025", F(("Cinema E", 3)), "Rent Deal", "9", F(("City A", 11)), "The city owns the building now and rents it back to the family for thirty years"),
              ("Jun 2025", "Student cinema in an old bath house", "New Money", "3", "Group of 640 members", "Each member paid for one seat and has a name plate on it"),
              ("May 2025", F(("Cinema F", 4)), "Purchase^(1)^", "27", F(B, ("Chain C", 9)), "The new owners want to show sport and concerts on the quiet nights from Monday to Wednesday"),
              ("Feb 2025", F(("Cinema G", 9)), "Rebuild", "14", F(("Builder A", 1)), "A second screen goes in under the roof, with a cafe on the ground floor"),
              ("Dec 2024", F(("Cinema H", 6)), "Purchase", "NM", F(("Chain B", 5)), "The founder sold after forty years, but still opens the doors on Sundays"),
              ("Oct 2024", F(("Cinema B", 0)), "New Money", "11", F(C_, D, E_), "Money for new lamps, which cut the power bill of each screen by half"),
              ("Jul 2024", F(("Cinema I", 7)), "Rent Deal", "6", F(("Shop A", 2)), "A furniture shop moves into the ground floor and pays for the heating"),
              ("Apr 2024", F(("Cinema J", 2)), "Purchase", "31", F(E_, B), "Five halls in small towns, and all of them lie within an hour by car"),
              ("Jan 2024", F(("Cinema K", 11), ("Cinema L", 1)), "Merger", "52", F(("Cinema K", 11), ("Cinema L", 1)), "The larger one brings the screens, and the smaller one brings its loyal guests"),
              ("Sep 2023", F(("Cinema M", 3)), "Rebuild", "8", F(("Builder B", 4)), "Repairs after the flood, with every seat set one metre higher than before"),
              ("Jun 2023", F(("Cinema A", 8)), "New Money", "13", F(A, ("Fund F", 2)), "The first outside money, used to open halls in three more cities")]}
_L = [("Nov 2025", ("Screen A", 8), "140", F(A)), ("Sep 2025", ("Screen B", 0), "75", F(C_, D)), ("Aug 2025", ("Screen C", 10), "210^(1)^", F(B)), ("Jun 2025", ("Screen D", 5), "55", F(E_, ("Fund F", 2))), ("Apr 2025", ("Screen E", 3), "95", F(D)),
      ("Feb 2025", ("Screen F", 4), "320", F(("Fund G", 3), A)), ("Dec 2024", ("Screen G", 9), "40", "Group of 900 members"), ("Nov 2024", ("Screen H", 6), "180", F(("Fund H", 8))), ("Jul 2024", ("Screen I", 7), "65", F(("Fund I", 7))),
      ("Jun 2024", ("Screen J", 2), "260", F(B, C_)), ("Mar 2024", ("Screen A", 8), "85", F(A)), ("Jan 2024", ("Screen K", 11), "110", F(("Fund J", 11), D)), ("Oct 2023", ("Screen L", 1), "30", F(E_)), ("Aug 2023", ("Screen M", 0), "150", F(("Fund K", 5)))]
_R = [("Dec 2025", ("Screen N", 1), "620", F(("Chain A", 6))), ("Oct 2025", ("Screen O", 8), "340", F(A)), ("Jul 2025", ("Screen P", 4), "1,150", F(("Chain B", 5), B)), ("May 2025", "Nine halls in ski towns", "48", F(("Trust A", 11))),
      ("Mar 2025", ("Screen Q", 11), "275", F(("Fund M", 10))), ("Jan 2025", ("Screen R", 7), "890", F(("Chain C", 0))), ("Nov 2024", ("Screen S", 3), "130", F(("Fund N", 2))), ("Sep 2024", ("Screen T", 6), "205", F(("Fund G", 3))),
      ("Aug 2024", "A film museum with a screen", "22", F(("Trust B", 8))), ("May 2024", ("Screen U", 2), "540", F(("Chain A", 6))), ("Apr 2024", ("Screen V", 0), "96", F(("Fund O", 9))), ("Feb 2024", ("Screen W", 5), "160", F(C_)),
      ("Nov 2023", ("Screen X", 9), "415", F(("Fund P", 4), A)), ("Sep 2023", "Two open air cinemas", "12", F(("Group D", 7)))]
ALT = {"look": "pair", "title": "Cinema Deals Around the World", "sub": "Four purchases of more than USD 500 Mn each have closed since May 2024", "no": 24, "report": CONTENT["report"],
       "source": "Note: All values in USD Mn, with loans taken over by the buyer | (1) Half of it goes to the founders. Source: add source",
       "tables": [{"name": "New money", "tone": "D2DEF5", "heads": ["Date", "Cinema", "Deal Value", "Investor(s)"], "rows": _L}, {"name": "Purchases", "tone": "E6F0FA", "heads": ["Date", "Cinema", "Deal Value", "Buyer(s)"], "rows": _R}]}
STRESS = dict(CONTENT, title="Nine deals with room to breathe show how the strips open up", sub="The nine latest deals add up to about USD 160 Mn since October 2024", deals=CONTENT["deals"][:9])

NOTES = ("Wide look: 8 to 14 deals (date, target firms or words, type, size, buyers or words, remark of up to 95 letters). types: up to 5, each with its own tone. "
         "Pair look: 2 tables with 8 to 14 rows (date, target, value, buyers). A firm is (name, mark), and passes through the logo helper.")

TONES = ["DFEAF8", "DCD8F1", "C9E9E4", "EDEFF1", "FBE7C2"]          # one hue for each type: blue, violet, teal, grey, amber


def who(g, q, x, y, w, h, pt, ms):
    if isinstance(q, str):
        g.text(x + 3, y, w - 6, h, q, 10, "2A3038", align="c", anchor="m", gap=.88, name="Party words")
    else:
        tight = len(q) == 2 and sum(g.plate_w(a, k, pt + (h > 44), ms + 3 * (h > 44)) for a, k in q) + (14 if w > 160 else 22) > w - 8     # two long names stand one over the other
        small = tight or len(q) > 2 and w < 160
        d = 5 if small else 3                              # crowded plates keep clear of the window edge and grow with a tall row
        plates(g, x + d + (2 if small else 0), y + 1 + (h > 44) * 3, w - 2 * d, h - 2 - (h > 44) * 6, q, 9.5 if small else pt + (h > 44), (12 if h > 44 else 11) if small else ms + 3 * (h > 44), per=1 if tight else 2)


def draw(s, c):
    g = Stage(s)
    page_glow(g, c, c["no"])
    if c.get("look") == "pair":
        g.line(699.5, 180, 699.5, 714, "8E959E", .9, name="Middle rule")
        for x0, t in zip((38, 731), c["tables"]):
            lit_head(g, x0, x0 + 631, 157, t["name"])
            X = [(0, 92), (96, 202), (303, 122), (429, 202)]
            for (dx, w), hd in zip(X, t["heads"]):
                glow_head(g, x0 + dx, 163, w, 34)
                g.text(x0 + dx, 163, w, 34, hd, 12.5, WHITE, align="c", anchor="m", name="Log head words")
            n = len(t["rows"])
            st = min(44, 481 / n)
            for i, (d, tg, v, by) in enumerate(t["rows"]):
                y = 201 + i * st
                for k, (dx, w) in enumerate(X):
                    if k % 2:
                        g.rect(x0 + dx + .6, y + .6, w - 1.2, st - 5.2, fill=WHITE, alpha=72, line="DCE3EE", lw=.9, name="Logo window")
                    else:
                        g.rect(x0 + dx, y, w, st - 4, fill=t["tone"], name="Log strip")
                        g.text(x0 + dx, y, w, st - 4, (d, 0, v)[k], 11.5, "3A424D", align="c", anchor="m", name="Log words")
                who(g, tg if isinstance(tg, str) else [tg], x0 + 96, y, 202, st - 4, 12.5, 21)
                who(g, by, x0 + 429, y, 202, st - 4, 12.5 if isinstance(by, str) or len(by) < 3 else 10.5, 21 if isinstance(by, str) or len(by) < 3 else 16)
        return
    X = [(38, 98), (141, 130), (276, 98), (378.5, 97), (481, 131), (616, 746)]
    for (x, w), t in zip(X, c["heads"]):
        glow_head(g, x, 129, w, 33.5)
        g.text(x, 129, w, 33, t, 12.5, WHITE, align="c", anchor="m", name="Log head words")
    n = len(c["deals"])
    st = min(56, 544.5 / n)
    h = st - 5
    for i, (d, tg, ty, v, by, rm) in enumerate(c["deals"]):
        y = 169 + i * st
        tone = TONES[c["types"].index(plain(ty.split("^")[0]))]
        for k, (x, w) in enumerate(X):
            if k in (1, 4):
                g.rect(x + .7, y + .7, w - 1.4, h - 1.4, fill=WHITE, line="D3D8DF", lw=1.1, name="Logo window")
                who(g, tg if k == 1 else by, x, y, w, h, 12.5 if len(tg if k == 1 else by) == 1 else 10, 22 if len(tg if k == 1 else by) == 1 else 14)
            else:
                g.rect(x, y, w, h, fill=tone, name="Log strip")
                if k == 5:
                    g.text(x + 12, y, w - 18, h, rm, 11.5, "2F3742", anchor="m", name="Remark")
                else:
                    g.text(x, y, w, h, (d, 0, ty, v)[k], 11.5, "3A424D", align="c", anchor="m", name="Log words")


make("deal_log", draw, [CONTENT, ALT, STRESS], os.path.dirname(os.path.abspath(__file__)), NOTES)
