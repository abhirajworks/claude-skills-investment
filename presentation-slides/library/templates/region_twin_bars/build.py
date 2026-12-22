"""Region twin bars.
Idea: two measures as two rows of columns over the same countries, split into two regions by one rule, so price and size are
read together down each country. Very tall columns are cut with a slash. Takes 2 regions with 2 to 6 countries each."""
import os
import sys
sys.path[:0] = [os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "..", "tool", "kits")]
from av_charts import *

CONTENT = dict(
    title="Nine Nearby Countries Could Buy Garden Furniture Made at Home", sub="Country D and Country F are the largest markets, and both are easy to enter", icon="armchair", no=64,
    regions=[dict(name="Lake Region\u00b9", items=[("Country A", "CA"), ("Country B", "CB"), ("Country C", "CC"), ("Country D", "CD")]), dict(name="North Coast Region\u00b9", items=[("Country E", "CE"), ("Country F", "CF"), ("Country G", "CG"), ("Country H", "CH"), ("Country I", "CI")])],
    rows=[dict(name="Price\u00b2 of a garden set", unit="(USD)", values=[410, 265, 330, 290, 720, 880, 640, 505, 240]), dict(name="Sales we could win\u00b3", unit="(USD Mn)", cut=30, values=[14, 24, 9, 55, 6.2, 68, 3.1, 7.4, 1.3])],
    balls=dict(name="Ease of entry for\na new brand", values=[3, 2, 3, 4, 2, 4, 1, 3, 1]), last=dict(name="Homes with a\ngarden", values=[44.1, 28.6, 37.0, 31.5, 52.8, 61.3, 19.4, 35.2, 14.7]),
    source="Source: sample data for this template\nNote: (1) Leaves out countries with under one million homes (2) For a table and four chairs (3) From homes with a garden and the shop price. Replace with the real source and date.", report="Furniture Export Report  |  Month Year")
ALT = dict(CONTENT, title="Six Nearby Countries Have Room for Our Parcel Lockers", sub="Country C alone is worth more than the other five countries together", icon="package",
           regions=[dict(name="Coast Region\u00b9", items=[("Country A", "CA"), ("Country B", "CB"), ("Country C", "CC")]), dict(name="Hill Region\u00b9", items=[("Country D", "CD"), ("Country E", "CE"), ("Country F", "CF")])],
           rows=[dict(name="Rent\u00b2 for a locker wall", unit="(USD a month)", values=[110, 140, 90, 170, 120, 70]), dict(name="Sales we could win\u00b3", unit="(USD Mn)", cut=100, values=[84, 46, 310, 28, 61, 19])], balls=dict(name="Quality of\naddresses", values=[4, 3, 4, 2, 2, 1]), last=dict(name="Homes that\nshop online", values=[61.0, 54.5, 68.2, 32.4, 45.1, 28.3]),
           source="Source: sample data for this template\nNote: (1) Leaves out countries with under one million homes (2) Mean of the five largest cities (3) From orders in a year and the parcel fee. Replace with the real source and date.", report="Parcel Report  |  Month Year")
STRESS = dict(CONTENT, title="Ten Nearby Countries Could Buy the Garden Furniture That We Make at Home", regions=[dict(CONTENT["regions"][0], items=CONTENT["regions"][0]["items"] + [("Country J", "CJ")]), CONTENT["regions"][1]],
              rows=[dict(CONTENT["rows"][0], cut=900, values=[410, 265, 330, 290, 385, 720, 3880, 640, 505, 240]), dict(CONTENT["rows"][1], cut=40, values=[14, 24, 9, 55, 33, 6.2, 1680, 3.1, 7.4, 1.3])], balls=dict(CONTENT["balls"], values=[3, 2, 3, 4, 0, 2, 4, 1, 3, 1]), last=dict(CONTENT["last"], values=[44.1, 28.6, 37.0, 31.5, 26.4, 52.8, 61.3, 19.4, 35.2, 14.7]))
NOTES = ("Region twin bars. regions: 2, with 2 to 6 (country, code) each. rows: 2 measures, one value for each country in order. cut: use it only when the largest value is over 2 times the next group. Columns above it are cut with a slash, all others keep the true scale. "
         "balls: 0 to 4 quarters. last: a share for each country.")


def draw(s, c):
    tabpage(s, c, c["icon"], c["no"])
    side_panel(s, 139, 138, 1097, 588)
    R = c["regions"]
    dhead(s, 140, 138, 1096, R[0]["name"], inset=23)
    n0, n1 = len(R[0]["items"]), len(R[1]["items"])
    mid_ = 702 + (n0 - 4) * 26
    txt(s, mid_ + 23, 138, 420, 27, R[1]["name"], 13, WHITE, True, anchor="m", name="Panel head text")
    seg(s, mid_, 138, mid_, 165, SKY, 1.0, name="Region rule")
    seg(s, mid_, 165, mid_, 725, "8FAED2", 1.25, name="Region rule")
    items = R[0]["items"] + R[1]["items"]
    a0, a1, b0, b1 = 296, mid_ - 44, mid_ + 39, 1223
    w = min(58, (a1 - a0) / n0 * .75)
    cx = [a0 + w / 2 + (a1 - a0 - w) * i / max(1, n0 - 1) for i in range(n0)] + [b0 + w / 2 + (b1 - b0 - w) * i / max(1, n1 - 1) for i in range(n1)]
    for q, base, top, ty in ((c["rows"][0], 318, 194, 174), (c["rows"][1], 500, 363, 339)):
        tb = txt(s, 163, ty, 420, 20, q["name"], 12.5, MID, True, anchor="m", name="Row name")
        ital(txt(s, 163 + tw(q["name"], 12.5, True) + 8, ty, 200, 20, q["unit"], 12, MID, anchor="m", name="Row unit"))
        V = q["values"]
        big = max(V)
        cut = q.get("cut") if q.get("cut") and big > q["cut"] else None
        H = base - top
        k = H * .70 / max(v for v in V if v <= cut) if cut else H / big              # the true scale of all columns that are not cut
        for x, v in zip(cx, V):
            over = cut and v > cut
            h = max(3, k * v if not over else min(k * v, H * (.88 + .12 * math.log(v / cut) / math.log(big / cut))))
            shoulder(s, x - w / 2, base, w, h, fill=GREYBAR, r=.40, name="Column")
            if over:
                y = base - h * .46
                shape(s, [(x - w / 2 - 3, y + 11), (x + w / 2 + 3, y - 13), (x + w / 2 + 3, y - 5), (x - w / 2 - 3, y + 19)], fill=WHITE, name="Column cut")
            txt(s, x - 45, base - h - 20, 90, 18, num(v, 0 if v == int(v) else 1), 12, SLATE, True, align="c", anchor="m", name="Column value")
        seg(s, 163, base, 1236, base, "8E9298", 1.0, name="Axis")
    for i, (x, (t, code)) in enumerate(zip(cx, items)):
        txt(s, x - 50, 506, 100, 19, t, 11, INK, True, align="c", anchor="m", name="Country name")
        flag_disc(s, x, 556, 20, code, TONES_FLAG[i % 9])
    for y in (593, 658):
        seg(s, 163, y, 1236, y, "8E9298", 1.0, name="Row rule")
    txt(s, 163, 598, 130, 56, c["balls"]["name"], 12, MID, True, anchor="m", name="Row name")
    txt(s, 163, 663, 130, 56, c["last"]["name"], 12, MID, True, anchor="m", name="Row name")
    for x, b, v in zip(cx, c["balls"]["values"], c["last"]["values"]):
        harvey(s, x, 626, 12, b, "33475F")
        txt(s, x - 40, 681, 80, 20, f"{v:.1f}%", 12, SLATE, True, align="c", anchor="m", name="Share")


make("region_twin_bars", draw, [CONTENT, ALT, STRESS], os.path.dirname(os.path.abspath(__file__)), NOTES)
