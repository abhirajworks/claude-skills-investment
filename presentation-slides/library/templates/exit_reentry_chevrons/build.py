"""Exit and return story: two investments by the same fund stand side by side on top, and a band of chevrons below shows every owner in between. The one
idea: a long arrow under the band joins the first card to the last one, so the return of the fund is seen in one look."""
import os
import sys
sys.path[:0] = [os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "..", "tool", "kits")]
from av_slides import *

F1, CO = ("Press House", 7), ("Hill Maps", 5)
CONTENT = {
    "title": "A Publisher Sold Its Walking Maps and Bought Them Back as an App", "sub": "The Story of One Small Business Over Twenty Five Years", "no": 19, "badge": "E", "tabs": [("Publishers", 0), ("Main Lessons", 1)], "source": "Source: Add source. Illustrative numbers",
    "acts": [{"head": "1998: A Publisher Starts a Map Business\nWith Two Walkers and a Printer", "cards": [(F1, "Set Up for Rs 4 Mn", CO, "1998"), (F1, "Sold for Rs 90 Mn", CO, "2009")], "profile": ("What It Was Then", "Paper maps for walkers on 64 sheets, sold in shops, in stations and at the foot of the hill")},
             {"head": "2023: The Publisher Buys a Map App\nThat Is in Use All Year Round", "cards": [(F1, "Rs 650 Mn Purchase", CO, "2023")], "profile": ("What It Is Now", "One app for walking, cycling, skiing and boats, which also works in places without a signal.\nIt has 2.4 million users in 40 countries, and one in eight of them pays for the full version")}],
    "side": "Who Owned the Maps, and When",
    "stages": [("2009", [F1], "The publisher sells\nthe maps to two of\nits own map makers"), ("2012", [("Phone Firm", 9)], "A phone firm pays\nRs 130 Mn and puts the\nmaps on all its phones"), ("2016", [("Fund One", 6), ("Fund Two", 2), ("City Fund", 11)], "Three funds take over\nand plan an app"), ("2019 to 2021", [("Fund K", 8), ("Hill Capital", 10)], "Two more funds pay for the\nmaps of forty countries"), ("2023", [F1], "The publisher buys back\nthe maps, now an app, and\nkeeps the whole team\nPrice: Rs 650 Mn")],
    "back": "The Publisher Buys Back Its Maps"}
B1, C2 = ("Family Office", 1), ("Lake Hotels", 3)
ALT = dict(CONTENT, title="The Same Family Has Owned This Hotel Group Two Times", sub="One Family Office and One Hotel Group Over Sixteen Years", no=20, badge="F", tabs=[("Hotels", 0), ("Main Lessons", 1)],
           acts=[{"head": "2008: Purchase of Four Hotels That\nNeeded New Rooms", "cards": [(B1, "Purchase for EUR 30 Mn", C2, "2008"), (B1, "Sale for EUR 85 Mn", C2, "2015")], "profile": ("Profile of the Group", "Four hotels on two lakes, open from May to October, with 310 rooms and one shared kitchen")},
                 {"head": "2024: Purchase of a Group With Hotels\nin Every Season", "cards": [(B1, "EUR 160 Mn Purchase", C2, "2024")], "profile": ("Profile of the Group", "Eleven hotels in the lakes, the hills and two cities, open all year, with 1,240 rooms.\nHalf of the guests book direct, and four in ten come back within three years")}],
           side="Owners of the Group Over Time", stages=[("2015", [B1], "The family sells all four\nhotels and keeps only the\nland by the lake"), ("2017", [("Fund K", 8)], "The fund pays EUR 40 Mn\nfor three hill hotels"), ("2020", [("Fund K", 8), ("City Bank", 4)], "New loan and new money\nin a year with few guests"), ("2024", [B1], "The family buys back the\nwhole group for\nEUR 160 Mn")], back="The Family Buys the Group Back")
STRESS = dict(CONTENT, title="Six Stages with Longer Words Test the Width of the Chevrons", stages=CONTENT["stages"][:3] + [("2018", [("Bank Fund", 0)], "New loan of Rs 60 Mn\nfor the first app")] + CONTENT["stages"][3:4] + [("2023", [F1], "The publisher buys\nback its maps, which\nare now an app\nPrice: Rs 650 Mn")])
STRESS["stages"][4] = ("2019 to 21", [("Fund K", 8), ("Hill Capital", 10)], "Two funds pay for the\nmaps of forty countries")

NOTES = ("acts: 2, the first with two cards and a profile, the second with one card and a wide profile. A card is (investor, words, company, year). stages: 4 to 6, each (year, 1 to 3 owners, up to 4 lines). The first and last stage are the same investor, and back names the arrow between them.")

STEPS = {4: ["0B5F57", "159083", "7CC7BE", "D5EEEB"], 5: ["0B5F57", "2A9B8F", "7CC7BE", "B0DDD7", "DFF2EF"], 6: ["0B5F57", "159083", "57B5AB", "8ECFC7", "BCE2DD", "E1F3F0"]}


def deal_card(g, x, w, q):
    y, h = 206, 213
    g.rect(x, y, w, h, fill=WHITE, line="CDD2D8", lw=.9, name="Deal card")
    (inv, k1), t, (co, k2), yr = q
    g.logo(x + 6, y + 11, w - 12, 34, inv, k1, pt=15, ms=28, caps=False)
    g.text(x + 3, y + 53, w - 6, 24, t, 11.5, "1E2227", align="c", anchor="m", name="Deal words")
    z = 118
    g.rect(x + w / 2 - z / 2, y + 86, z, 51, fill="F1F4F8", name="Company plate"); g.logo(x + w / 2 - z / 2 + 4, y + 90, z - 8, 43, co, k2, pt=12, ms=24, stack=True, caps=False, ground="F1F4F8")
    fade_rule(g, x + 30, x + w - 30, y + 157, MID, 1.6); g.text(x, y + 166, w, 26, yr, 12.5, "1E2227", True, "c", "m", name="Deal year"); fade_rule(g, x + 30, x + w - 30, y + 196, MID, 2.4)


def draw(s, c):
    g = Stage(s)
    g.vivid = True
    page_bold(g, c, c["no"])
    A = c["acts"]
    for (x, x1), a in zip(((39, 679.5), (723, 1362.5)), A):
        g.rect(x, 148.5, x1 - x, 49, fill=NAVY, name="Act head"); g.text(x + 10, 148.5, x1 - x - 20, 49, a["head"], 13.5, WHITE, True, "c", "m", gap=.92, name="Act head words")
    g.line(700.5, 153, 700.5, 421, "8D9197", 1.1, dash="sysDash", name="Middle rule")
    deal_card(g, 39, 185, A[0]["cards"][0]); wedge(g, 242, 274, 232, 394, dark="6F7883"); deal_card(g, 292, 185, A[0]["cards"][1])
    deal_card(g, 723, 197, A[1]["cards"][0]); wedge(g, 937, 969, 232, 394, dark="6F7883")
    for (x, w), (hd, t), gp in zip(((494.5, 185), (985.5, 377)), (A[0]["profile"], A[1]["profile"]), (1.13, 1.27)):
        g.rect(x, 206, w, 213, fill=WHITE, line="BFC5CC", lw=.8, dash="dash", name="Profile frame")
        g.text(x + 13, 212, w - 26, 201, f"**{hd}**\n{t}", 11.5, "1E2227", align="c", anchor="m", gap=gp, name="Profile words")
    # the band of owners
    g.rect(39.5, 447, 33.5, 289, fill="33455C", name="Side tab"); g.text(41, 450, 30, 283, c["side"], 13, WHITE, True, "c", "m", up=True, name="Side tab words")
    S = c["stages"]
    n = len(S)
    x0, x1, tip = 95, 1362, 26
    st = (x1 - x0 - tip + 4) / n
    bw = {4: 292, 5: 240.5, 6: 201}[n]
    long_, short = 201.5, 153.5
    boxes = []
    for i, (yr, own, t) in enumerate(S):
        a, b = x0 + i * st + (4 if i else 0), x0 + (i + 1) * st - 4
        g.poly([(a, 446.5), (b, 446.5), (b + tip, 472.5), (b, 498.5), (a, 498.5), (a + tip, 472.5)], fill=STEPS[n][i], name="Year chevron")
        g.text(a + tip, 446.5, b - a - tip + 6, 52, yr, 14.5, WHITE if i < 2 else "14181D", True, "c", "m", name="Year")
        bx = 94 + i * (1363 - 94 - bw) / (n - 1)
        boxes.append(bx)
        cx = min(max((a + b + tip) / 2, bx + 16), bx + bw - 16)
        g.line(cx, 499, cx, 522, "AEB5BD", 1.2, name="Year link"); g.tri(cx, 525, 5.6, 90, "AEB5BD", "Year link head")
        h = long_ if i in (0, n - 1) else short
        g.rect(bx, 530.5, bw, h, fill=WHITE, line="BFC5CC", lw=.8, dash="dash", name="Owner frame")
        m, big = len(own), i in (0, n - 1)
        nl = t.count("\n") + 1
        lh = 19.4 if m > 2 else 22 if n < 6 else 20
        if m == 1:
            blk = 36 + (20 if big else 8) + nl * lh
            t0 = 530.5 + (h - blk) / 2
            g.logo(bx + 13, t0, bw - 26, 36, *own[0], pt=17 if n < 6 else 15, ms=31, caps=False)
            ty = t0 + 36 + (20 if big else 8)
        else:
            hh = 62 if m == 3 else 36
            t0 = 530.5 + (h - hh - 8 - nl * lh) / 2 - 1
            plates(g, bx + 12, t0, bw - 24, hh, own, 13 if n < 6 else 11, 23 if n < 6 else 18)
            ty = t0 + hh + 8
        g.text(bx + 13, ty, bw - 26, nl * lh + 2, t, 11.5, "1E2227", align="c", anchor="m", gap=lh / 20.1, name="Owner words")
    # the way back
    ya, xa, xb = 709.5, boxes[0] + bw, boxes[-1]
    g.rect(xa + 1, ya - 1.7, xb - xa - 11, 3.4, fill=[(0, "D6EAE7"), (100, "7CC7BE")], ang=0, name="Way back"); g.tri(xb - 8, ya, 8.6, 0, "7CC7BE", "Way back head")
    w = width(c["back"], 12, True) * K + 46
    shadow(g.rect((xa + xb) / 2 - w / 2, ya - 14.5, w, 29, fill=WHITE, line="CDD2D8", lw=.9, name="Way back plate"), 3, 1, 90, 14); g.text((xa + xb) / 2 - w / 2, ya - 14.5, w, 29, c["back"], 12, "14181D", True, "c", "m", name="Way back words")


make("exit_reentry_chevrons", draw, [CONTENT, ALT, STRESS], os.path.dirname(os.path.abspath(__file__)), NOTES)
