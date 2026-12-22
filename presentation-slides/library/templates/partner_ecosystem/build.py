"""Partner network page: on the left why partners pay (three large firms with a split of sales, and four levels that climb), on the right which funds
already act on it. The one idea: a grey pointer turns the proof on the left into the deals on the right. The right side is pairs of glass ovals joined by arrows."""
import os
import sys
sys.path[:0] = [os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "..", "tool", "kits")]
from av_slides import *

CONTENT = {
    "title": "Bike Makers Sell More Where a Good Repair Shop is Close By", "sub": "Riders Go Back to the Brand That Can Fix a Flat Tyre on the Same Day", "no": 12, "badge": "A", "tabs": [("Repair Shops", 1), ("Bike Brands", 0)],
    "source": "Source: Add source. Illustrative numbers", "lhead": "Repair Shops Bring the Makers of Bikes\nCloser to the Rider", "rhead": "Makers Now Buy a Share in the Shops\nThat Look After Their Bikes", "case": "Example: Three Bike Makers",
    "split": ("Sales by\nRoute", ["Web", "Shop"]), "firms": [("Maker A", 0, .72, "26-30%", "70-74%"), ("Maker B", 4, .41, "57-61%", "39-43%"), ("Maker C", 2, .23, "75-79%", "21-25%")],
    "facts": [("Repair\nShops", [("310", ""), ("95", ""), ("40", "")]), ("What Shops\nBring", [("9 in 10", "Riders Would Buy\nAgain"), ("6 days", "Shorter Wait for\na New Bike"), ("+18%", "Extras Sold With\nEach Bike")])],
    "steps_head": "Riders Stay With a Brand When a Shop is Near", "steps": ["Over 20 km", "10 to 20 km", "5 to 10 km", "Under 5 km"], "rows": [("Have their bike\nchecked once\na year", ["12%", "21%", "38%", "57%"]), ("Buy the Same\nBrand Again", ["18%", "24%", "41%", "63%"])],
    "cols": ["Maker", "Shop Chain", "What It Repairs"], "pairs": [("Maker A", "Chain K", "City bikes"), ("Harbour Bikes", "Spoke Works", "Cargo bikes, plus child seats"), ("Maker C", "Chain M", "Racing bikes"), ("North Cycles", "Quick Wheel", "Electric bikes"), ("Maker E", "Chain P", "Folding bikes at train stations"), ("Maker F", "Hill Riders", "Mountain bikes and forks")]}
ALT = dict(CONTENT, title="Travel Groups Buy the Local Guides Their Guests Already Trust", sub="Guides Bring Better Reviews, and Better Reviews Bring More Direct Bookings", no=13, badge="B", tabs=[("Local Guides", 0), ("Travel Sites", 1)], lhead="Local Guides Help Travel Sites\nReach New Kinds of Guests", rhead="Travel Groups Now Buy the Guides\nThat Their Guests Rate Best", case="Example: Three Large Travel Sites",
           split=("Bookings\nby Route", ["Own site", "Guides"]), firms=[("Site A", 1, .70, "25-30%", "70-75%"), ("Site B", 6, .35, "60-65%", "35-40%"), ("Site C", 3, .45, "50-55%", "45-50%")], facts=[("Local\nGuides", [("900", ""), ("3,100", ""), ("1,750", "")]), ("What Guides\nBring", [("+12%", "Higher Price\nPer Night"), ("4.7", "Average Score of\nFive Points"), ("1 in 3", "Guests Come Back\nin Two Years")])],
           steps_head="More Guides per Guest Bring More Guests Back", steps=["None", "A Few", "Many"], rows=[("Guides for each\nhundred guests", ["0", "2", "6"]), ("Share of Guests\nWho Return", ["11%", "19%", "34%"])], cols=["Travel Group", "Guide Firm", "Main Region"], pairs=[("Group A", "Hill Walks", "Mountain towns in the north"), ("Group B", "Old City", "Museums and food tours"), ("Group C", "River Tours", "Boat trips"), ("Group D", "Wild Coast", "Diving and beach towns"), ("Group E", "Farm Stay", "Small villages")])
STRESS = dict(CONTENT, title="Seven Pairs and Five Levels Test How Much This Page Can Hold", steps=["Over 30 km", "20 to 30 km", "10 to 20 km", "5 to 10 km", "Under 5 km"], rows=[("Have their\nbike checked\neach year", ["12%", "16%", "21%", "38%", "57%"]), ("Buy the Same\nBrand Again", ["18%", "20%", "24%", "41%", "63%"])], pairs=CONTENT["pairs"] + [("Island Cycles", "Salt and Chain", "Bikes that stand near the sea all year")])

NOTES = ("firms: 3, each (name, mark, direct share 0 to 1, partner label, direct label). facts: 2 rows of 3 (number, words). steps: 3 to 5 levels with two rows of numbers. pairs: 5 to 7 (fund, partner, works with). The last level is the lit one.")

SOFT = (HUE["coral"][2], HUE["blue"][2])


def glass(g, cx, cy, rx, ry):
    """A white oval with a soft rim, like a glass button."""
    g.oval(cx - rx, cy - ry, 2 * rx, 2 * ry, fill=[(0, "FCFCFD"), (45, "F3F4F6"), (100, "D3D7DC")], ang=58, line="E9ECEF", lw=.9, name="Oval rim")
    soft(g.oval(cx - rx - 1, cy - ry - 1, 2 * rx - 2, 2 * ry - 2.5, fill=WHITE, name="Oval face"), 4.5)


def draw(s, c):
    g = Stage(s)
    g.vivid = True
    page_bold(g, c, c["no"])
    for x, x1, t in ((39, 723, c["lhead"]), (796, 1361, c["rhead"])):
        g.rect(x, 140, x1 - x, 49.5, fill=NAVY, name="Side head"); g.text(x + 10, 140, x1 - x - 20, 49.5, t, 14, WHITE, True, "c", "m", gap=.92, name="Side head words")
    wedge(g, 737, 781, 285, 715, 490, "7E8791")
    # left: three firms
    soft_head(g, 39, 723, 194, 223.5, c["case"])
    X, W = [165, 354, 543.5], 179.5
    R = [(230.5, 104.5), (344.5, 50), (403, 77)]
    def label(y, h, t, an="m"):
        g.rect(39, y, 121, h, fill="D9DDE2", name="Row label"); g.text(49, y + (4 if an == "t" else 0), 108, h, t, 12.5, "22282F", True, anchor=an, gap=.98, name="Row label words")
    label(*R[0], c["split"][0], "t")
    g.rect(45, 230.5 + 50, 109, 49, fill=WHITE, name="Key ground")
    for k, t in enumerate(c["split"][1]):
        g.rect(51.5, 287 + 22 * k, 15, 15, fill=SOFT[k], name="Key mark"); g.text(75, 284 + 22 * k, 78, 21, t, 10.5, "22282F", anchor="m", name="Key words")
    for (nm, k, share, la, lb), x in zip(c["firms"], X):
        g.rect(x, 230.5, W, 104.5, fill=WHITE, line="D3D8DE", lw=.9, name="Firm cell")
        g.logo(x + 20, 232, W - 40, 29, nm, k, pt=13, ms=24, caps=False)
        cx, cy, r = x + W / 2, 300, 29.5
        e = -90 + 360 * share
        for a0, a1, f in ((-90, e, SOFT[0]), (e, 270, SOFT[1])):
            g.poly([(cx, cy)] + arc(cx, cy, r, a0, a1, 24), fill=f, line=WHITE, lw=1.4, name="Split pie")
        big = share >= .5                                    # the labels stand beside the part they name
        for t, a in ((lb, -90 + 180 * share), (la, e + (270 - e) / 2)):
            q = math.radians(a)
            right = math.cos(q) > 0
            ly = min(max(cy + r * math.sin(q) + (7 if math.sin(q) > 0 else -3), 272), 326)
            px, py = cx + r * .98 * math.cos(q), cy + r * .98 * math.sin(q)
            ex = cx + (r + 5 if right else -r - 5)
            g.poly([(px, py), (cx + (r + 1 if right else -r - 1), ly), (ex, ly)], close=False, line="9AA3AD", lw=.7, name="Label line")
            g.text(ex + 2 if right else x + 1, ly - 9, (x + W - ex - 3) if right else ex - x - 3, 18, t, 9.5, "2B3138", align="l" if right else "r", anchor="m", name="Split label", check=False)
    for (nm, cells), (y, h) in zip(c["facts"], R[1:]):
        label(y, h, nm)
        for (a, b), x in zip(cells, X):
            g.rect(x, y, W, h, fill=WHITE, line="D3D8DE", lw=.9, name="Fact cell")
            g.text(x, y + (3 if b else 0), W, 27 if b else h, a, 15.5, "1E2227", True, "c", "m", name="Fact number")
            if b:
                g.text(x + 4, y + 30, W - 8, 40, b, 11.5, "2B3138", align="c", gap=.97, name="Fact words")
    # left: the levels
    soft_head(g, 39, 723, 496, 528, c["steps_head"])
    n = len(c["steps"])
    gap = 9
    w = (684 - gap * (n - 1)) / n
    for i, t in enumerate(c["steps"]):
        x = 39 + i * (w + gap)
        g.text(x, 535, w, 20, t, 12, "1E2227", True, "c", "m", name="Level name")
        tw = width(t, 12, True) * K
        g.line(x + w / 2 - tw / 2, 553.5, x + w / 2 + tw / 2, 553.5, "1E2227", .9, name="Level underline")
        if i < n - 1:
            z, a, aw = 6.2, x + w + gap / 2, 34 if n < 5 else 24
            g.poly([(a - aw / 2, 545 - z * .62), (a + aw / 2 - 11, 545 - z * .62), (a + aw / 2 - 11, 545 - z * 1.35), (a + aw / 2, 545), (a + aw / 2 - 11, 545 + z * 1.35), (a + aw / 2 - 11, 545 + z * .62), (a - aw / 2, 545 + z * .62), (a - aw / 2 + 6, 545)], fill="A9C6EA", name="Level arrow")
        for j, ((words_, vals), y, h) in enumerate(zip(c["rows"], (562, 655.5), (85.5, 85.5))):
            grey, last = (i + j) % 2 == 0, i == n - 1 and j == 1
            box_ = g.rect(x, y, w, h, fill="ECEEF1" if grey else WHITE, line=CORAL if last else ("D3D8DE" if not grey else "ECEEF1"), lw=1.5 if last else 1.0, dash="dash" if last else None, name="Level cell")
            nl = words_.count("\n") + 1
            t0 = y + h / 2 - (25 + 18.5 * nl) / 2
            g.text(x, t0, w, 25, vals[i], 15.5, "1E2227", True, "c", "m", name="Level number"); g.text(x + 3, t0 + 25, w - 6, 18.5 * nl + 2, words_, 11.5 if n < 5 else 11, "2B3138", align="c", gap=.93, name="Level words")
    # right: the pairs
    for (x, x1), t in zip(((796, 916), (983, 1103), (1118, 1361)), c["cols"]):
        soft_head(g, x, x1, 198, 227, t, pt=13 if len(t) < 13 else 12)
    m = len(c["pairs"])
    y0, y1 = 236, 742
    st = (y1 - y0) / m
    ry = min(36, st / 2 - 3)
    marks = {q[0]: q[1] for q in c["firms"]}                  # a firm has one mark on the whole page
    for (a, b, _), ka, kb in zip(c["pairs"], (3, 8, 1, 6, 11, 7, 10), (9, 5, 10, 0, 2, 4, 1)):
        for nm, k in ((a, ka), (b, kb)):
            if nm not in marks:
                marks[nm] = next(q for q in (k, *range(12), (1, "6B5BB8"), (2, "B4541A"), (8, "7A3E8E"), (4, "9A3B26")) if q not in marks.values())
    for i, (a, b, t) in enumerate(c["pairs"]):
        cy = y0 + st * (i + .5)
        fade_line(g.poly([(920, cy), (982, cy)], close=False, line="56657A", lw=1.2, name="Pair arrow"), [(0, "C3CCD8"), (100, "44566E")], 0)
        g.poly([(973, cy - 6), (982.5, cy), (973, cy + 6)], close=False, line="44566E", lw=1.2, name="Pair arrow head")
        for cx, nm in ((854, a), (1048, b)):
            glass(g, cx, cy, 64.5, ry)
            g.logo(cx - 52, cy - ry + 7, 104, 2 * ry - 14, nm, *(marks[nm] if isinstance(marks[nm], tuple) else (marks[nm],)), pt=11, ms=18, caps=False, stack=len(nm) > 8 and ry > 30, ground="FFFFFF")
        g.text(1123, cy - st / 2, 238, st, t, 12, "2B3138", anchor="m", name="Works with")
        if i:
            g.line(1118, cy - st / 2, 1361, cy - st / 2, "D3D8DE", .9, name="Pair rule")


make("partner_ecosystem", draw, [CONTENT, ALT, STRESS], os.path.dirname(os.path.abspath(__file__)), NOTES)
