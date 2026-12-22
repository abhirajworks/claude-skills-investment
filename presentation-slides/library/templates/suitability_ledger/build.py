"""Suitability ledger: a money ladder on the left shows how a pool grows between two years, and tinted rows on the right say what each buyer
wants, what holds it back and how well it fits, with a ten block meter. The one idea: size, rules and fit sit on one line of sight, and the
answer is framed at the foot of the ladder. Takes one group of 2 to 5 rows, or two groups of one row each."""
import os
import sys
sys.path[:0] = [os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "..", "tool", "kits")]
from av_slides import *

P_ = lambda name, a, b, lit="", unit="(000 tonnes)": dict(name=name, a=a, b=b, lit=lit, unit=unit)  # noqa: E731
W_ = lambda icon, name, size, want, rules, fit, why: dict(icon=icon, name=name, size=size, want=want, rules=rules, fit=fit, why=why)  # noqa: E731
CONTENT = {
    "title": "Local Farms | Which kitchens can buy more of their food nearby", "sub": "Kitchens in the county are expected to buy [[1,900 more tonnes]] a year from farms by 2030", "no": 46, "source": "Source: add source. (1) Food grown within 50 km of the kitchen that cooks it",
    "years": ["2026", "2030E"], "heads": ["What Does the\nKitchen Need?", "Price, Season\nand Paperwork", "Fit with Local Farms"],
    "groups": [{"pairs": [P_("Food Bought by\nAll Kitchens", "21.5", "24.0"), P_("Schools and\nCare Homes", "6.6", "8.1", "In reach"), P_("Work Canteens", "5.2", "5.7", "In reach"), P_("Hotels", "1.6", "1.9", "In reach")],
                "total": P_("From Local\nFarms", "1.3^1^", "3.2"),
                "rows": [W_("school", "Schools", "Buy 3,900\ntonnes", "Soft vegetables that small children eat, at one price for the full school year", "**Price:** Up to Rs 40 a meal\n**Season:** Closed for eleven weeks in the summer", 6, "Good from autumn to spring. In July the farms have the most to sell and the schools are shut, so a shared freezer room is needed"),
                         W_("house-heart", "Care\nHomes", "Buy 2,700\ntonnes", "The same amount in every week of the year, washed and cut", "**Safety:** Each farm is visited twice a year\n**Size:** No order is smaller than 200 kg", 8, "The best match of all. Orders are flat, the homes sit close to the farms and most contracts end within two years"),
                         W_("cooking-pot", "Work\nCanteens", "Buy 5,200\ntonnes", "A wide choice, short notice and a new menu every Monday", "**List:** Three large caterers buy for nearly every canteen from one central list", 3, "Weak for now. A farm must first get on the list of a caterer, and that takes about a year and a half from the first call"),
                         W_("utensils", "Hotels", "Buy 1,600\ntonnes", "Small amounts of very good food, brought before seven in the morning", "**Rules:** None, the chef decides\n**Payment:** Often sixty days late", 5, "Pays the best price, but orders jump from week to week. It works as a second buyer for a farm that already sells to schools")]}],
    "bar_icon": "truck", "bar": "Schools and care homes sit on the same roads. A farm that washes and cuts its own vegetables can serve both of them with one van, and is paid within thirty days"}
ALT = dict(CONTENT, title="The Town Hall Stage | Who could fill it on a winter evening", sub="Theatre groups and festivals are expected to book [[46 more evenings]] a year by 2030", no=49, heads=["What They\nAsk For First", "Limits They\nBring", "Fit with the Hall"], bar="", source="Source: add source. (1) Includes two free evenings for schools",
           groups=[{"pairs": [P_("Evenings Booked\nby Theatre\nGroups", "38", "60", unit="(A Year)")], "total": P_("In the Town Hall", "9^1^", "27", unit="(A Year)"),
                    "rows": [W_("leader", "Theatre\nGroups", "38 evenings\na year", "**Stage:** At least nine metres wide, with a curtain\n**Light:** Their own desk and their own lamps\n**Time:** Two days to build and one night to clear", "Grants are paid in the spring, so nothing can be signed before April", 6, "Four of the six groups rehearse within a short walk. They would come for a lower rent from Monday to Wednesday, when the hall is dark today")]},
                   {"pairs": [P_("Evenings Booked\nby Festivals", "24", "57", unit="across halls,\nparks and ships\n(A Year)")], "total": P_("In the Town Hall", "3", "31", unit="(A Year)"),
                    "rows": [W_("three-people", "Music\nFestivals", "24 evenings\na year", "**Sound:** Open until eleven at night\n**Bar:** Their own drinks and their own staff\n**Seats:** Small acts need 300 and large ones need 900", "The town allows loud music on twelve nights in a month", 8, "Festivals fill the weeks from November to March and bring their own audience. One long contract would pay for the heating of the hall")]}])
STRESS = dict(CONTENT, title="Three rows and longer names show how the ledger opens up", groups=[dict(
    pairs=[dict(q, name=n) for q, n in zip(CONTENT["groups"][0]["pairs"], ["Food Bought by\nAll the Kitchens\nin the County", "Day Schools and\nCare Homes for\nOlder People", "Canteens in\nOffices, Plants\nand Stores"])],
    total=dict(CONTENT["groups"][0]["total"], name="From Local\nFarms Within\n50 km"),
    rows=[dict(q, name=n, size=z) for q, n, z in zip(CONTENT["groups"][0]["rows"], ["Day Schools in\nthe County", "Care Homes for\nOlder People", "Canteens in\nOffices, Plants\nand Stores"], ["Buy 3,900 tonnes\nof food a year", "Buy 2,700 tonnes\nof food a year", "Buy 5,200 tonnes\nof food a year"])])])

NOTES = ("Groups: 1 with 2 to 4 money lines, a framed total and 2 to 4 rows, or 2 with one line, a framed total and one row each. fit: 0 to 10 blocks. want and rules: up to 5 short lines, "
         "a bold lead helps. why: up to 4 lines of 55 letters. lit: one word shown in the lit colour above a name. The bar shows with one group only.")

A_ = [(0, "F1F6FC"), (55, "DCE8F6"), (100, "C0D5EF")]
B_ = [(0, "E8F5F3"), (55, "C4E6E1"), (100, "9AD3CB")]


def ladder(g, G, y0, y1):
    P = G["pairs"]
    n = len(P)
    ft = 99
    h = (y1 - ft - y0 - 3 * (n - 1)) / n
    Y = [(y0 + i * (h + 3), h) for i in range(n)] + [(y1 - ft, ft)]
    for (y, h_), q in zip(Y[:-1], P):
        g.rect(173, y, 118, h_, fill=A_, ang=35, name="First year cell")
        g.rect(295, y, 118, h_, fill=B_, ang=35, name="Later year cell")
        g.text(176, y, 112, h_, q["a"], 14, "22303F", align="c", anchor="m", name="First value")
        g.text(301, y, 110, h_, q["b"], 14, "22303F", align="c", anchor="m", name="Later value")
    y = y1 - ft
    g.rect(174.5, y, 238, ft - 1, fill=WHITE, line=NAVY, lw=2.4, dash="lgDash", name="Total frame")
    g.disc(227, y + ft / 2, 29, fill=A_, ang=35, name="First total")
    g.disc(361, y + ft / 2, 41, fill=B_, ang=35, name="Later total")
    t = G["total"]
    g.text(180, y, 94, ft, t["a"], 15, "22303F", True, "c", "m", name="First value")
    g.text(314, y, 94, ft, t["b"], 15, "22303F", True, "c", "m", name="Later value")
    for (y, h_), q in zip(Y, P + [t]):
        chevron(g, 285.5, y + h_ / 2, 22, 43, "3F506A", .55, "Year pointer")
        body = (f"**[[{q['lit']}]]**\n" if q["lit"] else "") + "\n".join(f"**{v}**" for v in q["name"].split("\n")) + "\n" + q["unit"]
        g.text(26, y - 8, 131, h_ + 16, body, 12, "1B2A3A", align="r", anchor="m", gap=.92, name="Line name")


def band(g, q, y, h, y_off=0):
    g.rect(437, y, 916, h, fill=[(0, "DBE1EB"), (45, "E3E8F0"), (100, "EEF2F8")], ang=0, name="Row band")
    m = y + h / 2
    ring(g, 481, m, 31, q["icon"], NAVY, 1.6, 1.28, 1.35)
    nm = q["name"].count("\n") + 1
    sz = q["size"].count("\n") + 1
    tall = nm * 20.5 + 6 + sz * 19
    g.text(526, m - tall / 2, 128, nm * 21, "\n".join(f"**{v}**" for v in q["name"].split("\n")), 13, "14202E", gap=.92, name="Row name")
    g.text(526, m - tall / 2 + nm * 20.5 + 6, 128, sz * 20, q["size"], 12, "46525F", gap=.95, name="Row size")
    big = h > 150
    g.text(667, y + 4, 166, h - 8, q["want"], 10.5, "1E2833", anchor="m", gap=.97, after=4 if big else 0, name="What they want")
    g.text(852, y + 4, 162, h - 8, q["rules"], 10.5, "1E2833", anchor="m", gap=.97, name="Limits")
    w = 308
    th = g.height(q["why"], 10.5, w, .97)
    ty = m - (th + 22) / 2
    blocks(g, 1032, ty, q["fit"], 10, 24.4, 12.5, 1.7, TEAL, "C3C8D2", "Fit meter")
    g.text(1032, ty + 21, w + 4, th + 4, q["why"], 10.5, "1E2833", gap=.97, name="Why it fits")


def draw(s, c):
    g = Stage(s)
    page_rule(g, c, c["no"])
    for x, w, t, f in ((175, 116.5, c["years"][0], "7E97BD"), (296, 117, c["years"][1], mix(HUE["teal"][0], STEEL, .25))):
        g.frame(x, 133, w, 52, r=9, corners="tl tr", fill=f, name="Year cap")
        g.text(x, 135, w, 50, t, 14, WHITE, align="c", anchor="m", name="Year")
    for x, w, t in zip((657, 841, 1025), (178, 178, 328), c["heads"]):
        g.frame(x, 133, w, 52, r=9, corners="tl tr", fill="44556E", name="Column cap")
        g.text(x + 4, 134, w - 8, 50, t, 13, WHITE, align="c", anchor="m", gap=.92, name="Column head")
    Gs = c["groups"]
    if len(Gs) == 1:
        y0, y1 = 188, 632
        ladder(g, Gs[0], y0, y1)
        R = Gs[0]["rows"]
        h = (y1 - y0 - 4.5 * (len(R) - 1)) / len(R)
        for i, q in enumerate(R):
            band(g, q, y0 + i * (h + 4.5), h)
        closing_bar(g, c["bar"], c["bar_icon"], pt=13)
    else:
        for G, (y0, y1) in zip(Gs, ((188, 408), (458, 678))):
            ladder(g, G, y0, y1)
            band(g, G["rows"][0], y0, y1 - y0)
        g.line(36, 433, 1355, 433, "2B3440", 1.0, name="Group rule")


make("suitability_ledger", draw, [CONTENT, ALT, STRESS], os.path.dirname(os.path.abspath(__file__)), NOTES)
