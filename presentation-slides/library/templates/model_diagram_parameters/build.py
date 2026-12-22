"""Model diagram with parameters: a small line drawing of how the service works, the players below it, and one fading arrow into a ledger with
the numbers of a single unit. The one idea: the reader first sees the thing, then who runs it, then what one of it earns."""
import os
import sys
sys.path[:0] = [os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "..", "tool", "kits")]
from av_slides import *

CONTENT = {
    "title": "Fast Charging (1/3) | Who Runs the Sites and What One Site Earns", "sub": "Two chargers beside a main road pay back their cost in about three years, if 26 cars stop each day", "no": 10,
    "source": "(1) Counted in June, with sites that are being built (2) Each of them has fewer than twenty sites. Source: add source", "report": "Electric Transport | Charging the Next Million Cars",
    "model": {"name": "Charging Network", "user": ("Driver app and\nweb booking", "phone-pin"), "chips": ["AC", "DC"], "pair": "Charger Pair", "store": ("Battery", "battery-sun"), "owner": "Charging Site Operator"},
    "land_head": "Who builds charging sites",
    "players": [{"name": "Energy\nGroups", "parts": [{"firms": [("Group A", 1), ("Group B", 0), ("Group C", 4), ("Group D", 7)], "points": ["Put chargers at the petrol stations they already own", "Earn more from the shop than from the power"]}]},
                {"name": "Local\nOperators", "parts": [{"firms": [("Site A", 8), ("Site B", 6)], "points": ["Rent corners of car parks from shops and hotels^(1)^", "Site A opens one new place every nine days"]},
                                                       {"firms": [("Site C", 9), ("Site D", 5), ("Site E", 10), ("Site F", 11), ("Site G", 3)], "points": ["Small firms that serve one town each^(2)^", "Most of them buy their power from a solar field nearby"]}]}],
    "table": {"heads": ["For 1 Site", "Unit", "Value", "Remarks"],
              "rows": [("Cost to Build", "Rs Mn", "5.6", "Two chargers, one battery and the link to the grid"), ("Chargers", "#", "2", "A third one fits if the grid link is made larger"),
                       ("Cars a Day", "Cars per day", "26", "Second year average, with a peak on Fridays"), ("Power per Car", "Units", "25", "Enough for about 150 km of driving"), ("Price of Power", "Rs per unit", "18", "Day and night prices, weighted by use"),
                       ("Power Sales", "Rs Mn a year", "4.3", "Cars times units times price, on 365 days"), ("Coffee and Snacks", "Rs Mn a year", "0.3", "The site keeps a share of the kiosk sales"), ("Power Cost", "Rs Mn a year", "1.8", "Rs 7.4 a unit, with 5% lost on the way"),
                       ("Site Rent", "Rs Mn a year", "0.5", "Rent of Rs 42,000 a month"), ("App Fee", "Rs a year", "100,000", "Booking, payment and the help line"), ("Repairs", "Rs Mn a year", "0.4", "Cables wear out first and are changed each spring"),
                       ("EBITDA", "Rs Mn a year", "1.8", "Both kinds of sales less the four costs above"), ("EBITDA Margin", "%", "39%", "The site pays back in about 3.1 years")]}}
ALT = dict(CONTENT, title="Shared Kitchens (1/3) | Who Runs the Sites and What One Kitchen Earns", sub="A shared kitchen serves many food brands from one site and one set of staff", report="Food Services | The Rise of Shared Kitchens",
           source="(1) At the start of the year (2) Not a full list. Source: add source",
           model={"name": "Shared Kitchen", "user": ("Order app and\nphone orders", "phone-bag"), "chips": ["icon:hob", "icon:fryer"], "pair": "Cooking Line", "store": ("Cold Store", "fridge-cold"), "owner": "Kitchen Operator"},
           land_head="Who runs shared kitchens",
           players=[{"name": "Large\nChains", "parts": [{"firms": [("Chain A", 2), ("Chain B", 4)], "points": ["Run their own brands in most large cities", "Few of them rent space to other brands"]}]},
                    {"name": "Kitchen\nOperators", "parts": [{"firms": [("Host A", 0), ("Host B", 7), ("Host C", 9), ("Host D", 1)], "points": ["Rent ready kitchens to brands by the month", "Host A and Host B lead with 60 sites in total^(1)^", "The rest work in one or two cities^(2)^"]}]}],
           table={"heads": ["For 1 Kitchen", "Unit", "Value", "Remarks"],
                  "rows": [("Fit Out Cost", "Rs Mn", "6.0", "Cooking lines, cold store and a small pick up desk"), ("Average Order", "Rs", "250", "Before delivery charges"), ("Orders", "Orders per day", "300", "Six brands with about 50 orders each"),
                           ("Sales", "Rs Mn a year", "27.0", "At 360 trading days"), ("Food Cost", "Rs Mn a year", "8.1", "30% of sales"), ("App Fees", "Rs Mn a year", "5.4", "20% of sales"), ("Staff Cost", "Rs Mn a year", "5.4", "18 people over two shifts"),
                           ("Site Rent", "Rs Mn a year", "2.4", "Rent of Rs 200,000 a month"), ("Other Costs", "Rs Mn a year", "1.2", "Gas, power, repairs and cleaning"), ("EBITDA", "Rs Mn a year", "4.5", "Sales less all the costs above"), ("EBITDA Margin", "%", "16.7%", "Pays back in about 1.3 years")]})
STRESS = dict(CONTENT, title="Fourteen lines and long remarks test how much this ledger can hold", table={"heads": CONTENT["table"]["heads"], "rows": CONTENT["table"]["rows"][:11] + [("Grant from the State", "Rs Mn a year", "0.0", "No grant is counted in this case")] + CONTENT["table"]["rows"][11:]})

NOTES = ("model: user (words, icon), two chip words of up to 3 letters, the pair name, store (words, icon), owner. players: 2 groups, each with 1 or 2 parts of 2 to 6 firms and 2 to 3 points. "
         "Table: 8 to 14 rows, unit up to 17 letters, remarks up to 70 letters in one or two lines.")

INKB = "1F3E8A"


def chip(g, x, y, z, word, color):
    """A chip in line with a word in it, or a whole line icon when the word is 'icon:name'."""
    if word.startswith("icon:"):
        g.icon(word[5:], x + 5, y + 5, z - 10, color, 1.25)
        return
    i, o = z * .19, z * .10
    g.pill(x + o, y + o, z - 2 * o, z - 2 * o, r=5, line=color, lw=1.15, name="Chip body")
    g.pill(x + i, y + i, z - 2 * i, z - 2 * i, r=2, line=color, lw=.8, name="Chip core")
    legs = []
    for k in range(7):
        t = z * (.22 + .56 * k / 6)
        legs += [[(x + t, y), (x + t, y + o)], [(x + t, y + z - o), (x + t, y + z)], [(x, y + t), (x + o, y + t)], [(x + z - o, y + t), (x + z, y + t)]]
    g.multi(legs, close=False, line=color, lw=.9, name="Chip legs")
    g.text(x, y, z, z, word, 12, color, True, "c", "m", name="Chip word")


def draw(s, c):
    g = Stage(s)
    page_glow(g, c, c["no"])
    m = c["model"]
    box = dict(dash="dash", lw=1.1)
    g.rect(39, 135, 492, 167, fill=WHITE, line="8FAED8", name="Model frame", **box)
    g.text(202, 141, 181, 23, m["name"], 13, MID, align="c", anchor="m", name="Model name")
    g.rect(202, 166, 310, 107, fill=WHITE, line=INKB, name="Site frame", dash="dash", lw=1.4)
    g.rect(223, 177, 136, 73, line=TEAL, name="Pair frame", dash="dash", lw=1.3)
    chip(g, 231, 185, 56, m["chips"][0], TEAL)
    chip(g, 296, 185, 56, m["chips"][1], TEAL)
    g.text(223, 251, 136, 18, m["pair"], 10, "2B3138", align="c", anchor="m", name="Pair name")
    g.poly([(379 + a * 20, 206 + b * 20) for a, b in ((.32, 0), (.68, 0), (.68, .32), (1, .32), (1, .68), (.68, .68), (.68, 1), (.32, 1), (.32, .68), (0, .68), (0, .32), (.32, .32))], fill=WHITE, line="2B3138", lw=1.0, name="Plus sign")
    g.icon(m["store"][1], 419, 179, 72, [INKB, "4F7FD0"], 1.25, 45)
    g.text(410, 251, 90, 18, m["store"][0], 10, "2B3138", align="c", anchor="m", name="Store name")
    g.icon(m["user"][1], 76, 176, 72, [INKB, "4F7FD0"], 1.25, 45)
    g.icon("arrow-left-right", 158, 199, 34, "2B3138", 2.2)
    g.text(48, 250, 138, 40, m["user"][0], 10, "2B3138", align="c", gap=.95, name="User name")
    g.text(202, 276, 310, 22, m["owner"], 10, "2B3138", align="c", anchor="m", name="Owner name")
    g.text(42, 320, 489, 25, c["land_head"], 13.5, MID, anchor="m", name="Landscape head")
    g.line(39, 347, 530, 347, INKB, .9, name="Landscape rule")
    P = c["players"]
    parts = [len(p["parts"]) for p in P]
    need = [sum(max(g.height("\n".join("- " + t for t in q["points"]), 11, 228, 1.0, 3, 13) + 18, 34 * math.ceil(len(q["firms"]) / 2) + 18) for q in p["parts"]) for p in P]
    free = 652 - 355 - 8 * (len(P) - 1)
    y = 355
    for p, nd in zip(P, need):
        h = free * nd / sum(need)
        g.rect(39, y, 492, h, fill=WHITE, line="8FAED8", name="Player frame", **box)
        g.text(50, y, 90, h, p["name"], 13, INKB, anchor="m", gap=.92, name="Player name")
        n = len(p["parts"])
        for i, q in enumerate(p["parts"]):
            hh = h / n
            yy = y + i * hh
            if i:
                g.line(136, yy, 524, yy, "9DB9DE", .9, name="Player rule")
            F = q["firms"]
            r = math.ceil(len(F) / 2)
            st = min(36, (hh - 12) / r)
            for k, (nm, km) in enumerate(F):
                g.logo(137 + (k % 2) * 76, yy + hh / 2 - r * st / 2 + (k // 2) * st, 70, st, nm, km, pt=10, ms=15, align="l", caps=False)
            g.text(299, yy + 4, 228, hh - 8, "\n".join("- " + t for t in q["points"]), 11, "22282F", anchor="m", after=3, ind=12, mark="\u2022", mark_color=MID, gap=.97, name="Player points")
        y += h + 8
    g.poly([(549, 272), (601, 393.5), (549, 515)], fill=[(0, "2F5FC0", 0), (45, "2F5FC0", 35), (100, "10295E")], ang=0, name="Bridge arrow")
    T = c["table"]
    X = [(622, 179), (803, 138), (943, 102.5), (1047.5, 315.5)]
    for k, ((x, w), t) in enumerate(zip(X, T["heads"])):
        glow_head(g, x, 134, w, 40.5)
        g.text(x + 4, 134, w - 8, 40, t, 13, WHITE, align="c", anchor="m", name="Table head words")
    R = T["rows"]
    H = max(479.5, min(526, 37.2 * len(R)))                # long tables use the free space below
    st = H / len(R)
    for i, r in enumerate(R):
        yy = 176 + i * st
        for k, ((x, w), t) in enumerate(zip(X, r)):
            g.rect(x, yy, w, st - 1.8, fill="CBDCF6" if k == 0 else WHITE, name="Table cell")
            g.text(x + (11 if k in (0, 3) else 3), yy, w - (14 if k in (0, 3) else 6), st - 1.8, t, (12, 10.5, 12, 10)[k], "28303A", align="l" if k in (0, 3) else "c", anchor="m", gap=.9 if k == 3 else 1, name=("Parameter", "Unit", "Value", "Remark")[k])
        if i:
            g.line(803, yy - .9, 1363, yy - .9, "DDE2E8", .8, name="Row rule")
    g.line(803, 176 + H - .9, 1363, 176 + H - .9, "DDE2E8", .8, name="Row rule")


make("model_diagram_parameters", draw, [CONTENT, ALT, STRESS], os.path.dirname(os.path.abspath(__file__)), NOTES)
