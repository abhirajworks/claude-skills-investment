"""Asset one pager: one product on one page. A rail of ringed icons gives its traits on the left, and three dark headed blocks on the right give
the return, the buyers, the risks and the size of the prize. The one idea: each block has its own small form, so the page is read like a
passport. Takes 5 to 7 traits, 3 or 4 cases, 3 or 4 buyer groups and 2 or 3 risks."""
import os
import sys
sys.path[:0] = [os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "..", "tool", "kits")]
from av_slides import *

CONTENT = {
    "title": "Small Harbours | A quiet asset that earns its rent on the water", "sub": "Room for 19,000 berths by 2032", "no": 30, "source": "Source: add source. Illustrative numbers", "icon": "anchor",
    "left": "What a Harbour is Like",
    "traits": [("hand-coins", "How it Earns", "Yearly fee for each berth and a\nmargin on fuel"), ("waves+refresh-cw", "How Long it Lasts", "Stone walls for 80 years\nFloating docks for 25 years"), ("clipboard-list", "What is Left", "A right to the water"),
               ("user-round+calendar-days", "How Long Boats Stay", "9 years for a boat on average"), ("handshake+users-round", "Who Pays", "Boat owners, clubs, ferries"), ("circle-dollar-sign+trending-up", "How Prices Move", "Berths: 3% more every spring\nFuel: follows the pump price"),
               ("chart-column-increasing", "What Drives It", "Long waiting lists")],
    "head1": "What an Owner Could Earn in a Year", "cases": [("Wet Summers", "4% to 5%", 4.5), ("Few New Boats", "7% to 8%", 7.5), ("As Planned", "10% to 12%", 11)], "why": ["Berths full by May", "Fuel margin holds"],
    "head2": "Who Might Want to Own One",
    "pools": [("user-round+banknote", "Pension Funds", "Fees that rise a\nlittle every year"), ("landmark", "Town Councils", "A sea front that\nstays open to all"), ("crown+coins", "Boating Families", "A share that comes\nwith its own berth"), ("wallet", "Hotel Groups", "Guests who arrive\nby water in summer")],
    "head3": "What Could Go Wrong", "risks": ["**Storms:** One bad night can close half of the docks for the rest of the season", "**New Rules:** Limits on noise and paint could send large boats to other ports", "**Silt:** The channel must be dug out every fourth year, and that bill has doubled"],
    "head4": "Room to Grow", "from": ("2026 Berths", "11,000"), "to": ("2032P Berths", "19,000")}
ALT = dict(CONTENT, title="Parking Towers | An old building that can learn a new job", sub="5,600 places by 2030", no=31, icon="car", left="What a Tower is Like",
           traits=[("hand-coins", "How it Earns", "Hourly fees by day and\nmonthly passes at night"), ("warehouse", "How Long it Lasts", "Frame for 70 years\nLifts for 20 years"), ("handshake", "Who Pays", "Shoppers, residents, parcel firms"), ("calendar-clock", "How Long They Stay", "Passes run for one month at a time"), ("chart-column-increasing", "What Drives It", "Fewer places to park on the street")],
           head1="What an Owner Could Earn in a Year", cases=[("Half Empty", "2% to 4%", 3), ("Cars Only", "6% to 7%", 6.5), ("With Parcels", "9% to 11%", 10), ("Every Floor", "13% to 14%", 13.5)], why=["Two floors for parcels", "Night passes sold out"],
           **{"from": ("2026 Places", "3,200"), "to": ("2030P Places", "5,600")},
           pools=[("user-round+banknote", "City Funds", "Steady use on every\nworking day"), ("landmark", "Rail Companies", "Space for cars beside\nthe station"), ("crown+coins", "Shop Owners", "Customers who can\npark next door")],
           risks=["**Fewer Cars:** Young people in the centre buy fewer cars each year", "**Old Frames:** A tower built before 1990 may not carry the weight of parcels"])
STRESS = dict(CONTENT, title="Long words in every block test how much this one page can really hold", sub="Room for 19,000 berths by 2032 if every planned dock is built on time and the channel is dug out twice",
              left="What a Small Harbour is Like to Own",
              traits=[("hand-coins", "How it Earns its Money", "A yearly fee for each of the berths\nand a margin on every litre of fuel"), ("waves+refresh-cw", "How Long the Parts Last", "Stone walls stand for 80 years and\nthe floating docks for 25 years"),
                      ("clipboard-list", "What is Left at the End", "A right to the water, and the walls\nthat still have years to stand"), ("user-round+calendar-days", "How Long the Boats Stay", "9 years for a boat on average, and\nlonger if the owner lives close by"),
                      ("handshake+users-round", "Who Pays the Yearly Fee", "Boat owners, sailing clubs, ferries\nand the firms that repair boats"), ("circle-dollar-sign+trending-up", "How the Prices Move", "Berths: 3% more in every spring\nFuel: follows the price at the pump"),
                      ("chart-column-increasing", "What Drives the Demand", "Long waiting lists, and few places\nwhere a new harbour can be built")],
              head1="What an Owner Could Earn in a Year if the Plan Falls Short and if it Holds from Start to End", cases=[("Two Wet Summers", "4% to 5%", 4.5), ("Few Boats Arrive", "7% to 8%", 7.5), ("Plan Holds", "10% to 12%", 11)],
              why=["All berths are full by May", "The margin on fuel holds"], head2="Who Might Want to Own a Small Harbour, and What Each of Them Would Get for the Money",
              pools=[("user-round+banknote", "Big Pension Funds", "Fees that rise a little\nin every single year"), ("landmark", "Seaside Councils", "A sea front that will\nstay open to all"), ("crown+coins", "Boating Families", "A share that brings\nthem a berth as well"),
                     ("wallet", "Large Hotel Groups", "Guests who come by\nboat all summer long")],
              head3="What Could Go Wrong and Cost Money", risks=["**Heavy Storms:** One bad night can close half of the floating docks for the whole of the season", "**Stricter Rules:** New limits on noise and on paint could send the large boats to other ports",
                                                                 "**Silt in the Channel:** It must be dug out every fourth year, and the bill for that has doubled"],
              head4="Room to Grow if Every Planned Dock is Built on Time")

NOTES = ("Traits: 5 to 7, head up to 24 letters, words on 1 or 2 lines of 36 letters. Cases: 3 or 4, a name up to 15 letters, the last one up to 11, it is lit and framed with its reasons. Pools: 3 or 4, words on 2 lines of 22 letters. "
         "Risks: 2 or 3, up to 95 letters, with a bold lead.")


def tag(g, x, y, head, value, hue="blue"):
    g.pill(x, y, 135, 86, r=11, fill=WHITE, line=HUE[hue][2], lw=1.1, name="Size tag")
    g.frame(x + 3, y + 3, 129, 42, r=9, corners="tl tr", fill="8FB4DF" if hue == "blue" else HUE[hue][2], name="Size tag cap")
    g.text(x + 3, y + 3, 129, 42, head, 14.5, "12283F", True, "c", "m", name="Size tag year")
    g.text(x + 3, y + 45, 129, 38, value, 17, "12283F", align="c", anchor="m", name="Size tag value")


def draw(s, c):
    g = Stage(s)
    page_rule(g, c, c["no"])
    ring(g, 1227, 61.5, 33.5, c["icon"], NAVY, 1.6, 1.15, 1.5)
    bar_head(g, 40, 137, 319, 24, c["left"], 12)
    T = c["traits"]
    hs = [20 + 18.4 * (t[2].count("\n") + 1) for t in T]
    room = 692 - 172
    gp = (room - sum(hs)) / len(T)
    y = 172
    for i, ((ic, a, b), h) in enumerate(zip(T, hs)):
        cy = y + gp / 2 + h / 2
        ring(g, 65, cy, 25, ic, NAVY, 1.5, 1.2, 1.25)
        g.text(106, cy - h / 2 - 2, 254, 21, a, 13, "14202E", True, anchor="m", name="Trait name")
        g.text(106, cy - h / 2 + 19, 262, h - 18, b, 12, "3F4A57", gap=.98, name="Trait words")
        y += h + gp
        if i < len(T) - 1:
            dashes(g, 108, 350, y, "35507A", 1.0)
    g.line(376, 137, 376, 691, "4E5967", 1.1, name="Wall")
    # the return
    bar_head(g, 394, 137, 927, 24, c["head1"], 12)
    C = c["cases"]
    n = len(C)
    g.pill(951, 178, 370, 156, r=8, line="8D949D", lw=1.0, dash="dash", name="Lit case frame")
    g.line(957 - (n - 1) * 190, 301, 1059, 301, "C9CDD2", 1.0, name="Chart floor")
    u = 88 / C[-1][2]
    for i, (nm, v, m) in enumerate(C):
        cx = 1009 - (n - 1 - i) * 190
        h = m * u
        lit = i == n - 1
        g.rect(cx - 38, 301 - h, 77, h, fill=[(0, "27313D"), (50, "8A9098"), (100, "ECEDEF")] if lit else [(0, "86AADC"), (55, "BBD0EC"), (100, "F0F5FB")], ang=90, name="Case column")
        g.text(cx - 80, 301 - h - 25, 160, 22, v, 13, "14202E", align="c", anchor="m", name="Case value")
        g.text(cx - 80, 308, 160, 22, nm, 13, "14202E", align="c", anchor="m", name="Case name")
    for i, t in enumerate(c["why"]):
        y = 240 + (i - (len(c["why"]) - 1) / 2) * 26 + 13
        g.poly([(1081, y - 6), (1091, y), (1081, y + 6)], fill="1E2B3A", name="Point mark")
        g.text(1101, y - 12, 214, 24, t, 13, "14202E", anchor="m", name="Reason")
    # the buyers
    bar_head(g, 394, 350, 927, 24, c["head2"], 12)
    Q = c["pools"]
    k = len(Q)
    w = 940 / k
    for i, (ic, a, b) in enumerate(Q):
        x = 397 + i * w
        ring(g, x + 27, 433, 27, ic, NAVY, 1.5, 1.2, 1.3)
        g.text(x + 66, 405, w - 68, 22, a, 13, "14202E", True, anchor="m", name="Buyer name")
        g.text(x + 66, 426, w - 62, 42, b, 12, "3F4A57", gap=.97, name="Buyer words")
    # the risks
    bar_head(g, 394, 495, 376, 24, c["head3"], 12)
    R = c["risks"]
    st = 160 / len(R)
    for i, t in enumerate(R):
        y = 530 + st * (i + .5)
        chevron(g, 397, y, 18, 17, "86AADC", .55)
        g.text(430, y - 24, 338, 48, t, 12, "1B222B", anchor="m", gap=.95, name="Risk")
    g.line(777.5, 497, 777.5, 691, "4E5967", 1.1, name="Wall")
    # the prize
    bar_head(g, 788, 495, 533, 24, c["head4"], 12)
    g.pill(790, 545, 533, 126, r=16, line="CBD8EA", lw=1.25, fill=WHITE, name="Prize frame")
    tag(g, 807, 565, *c["from"])
    tag(g, 1169, 565, *c["to"], "teal")
    flow_arrow(g, 953, 1146, 608, 58, [(0, "F1F2F4"), (50, "A3A9B1"), (100, "242F3C")])


make("asset_one_pager", draw, [CONTENT, ALT, STRESS], os.path.dirname(os.path.abspath(__file__)), NOTES)
