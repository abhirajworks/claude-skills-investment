"""Asset life taxonomy: three outlined cards hang under a two ended arrow that runs from one extreme to the other, and share a label column
on the left. One idea: the arrow gives the order, the cards give the detail, and one pale band at the foot reads across all of them.
Each card holds icons, a lit line with points, a driver with its own icon and points. Takes 2 to 4 cards and a dark closing bar."""
import os
import sys

sys.path[:0] = [os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "..", "tool", "kits")]
from av_models import *

CONTENT = {
    "title": "How often people buy decides how much we can spend to win them", "sub": "Three groups of shoppers, from one large order in fifteen years to one small order a week", "no": 28, "source": "",
    "ends": ("Buys Once", "Buys Weekly"), "labels": ["Typical\nGoods", "What a Buyer\nIs Worth", "What Moves\nthe Value"], "last": "What to Do",
    "cards": [("One Time Buyers", [("utensils", "Fitted Kitchens"), (("house", "wrench"), "New Windows")],
               "The Value Ends With the [[First Order]]", ["One order pays for the advert, the visit and all of the later work", "Most buyers do not come back for 15 years"],
               ("receipt", "Size of the First Order"), ["A larger order covers more of the advert", "*Adverts must stay under 8% of the order"],
               ["Ask for the full order at the first visit, since there is rarely a second one.", "Happy buyers still help, as one in four of them sends us a new one."]),
              ("Seasonal Buyers", [("flower-2", "Garden"), ("snowflake", "Ski Gear"), ("book-open", "School Books")],
               "The Value [[Depends on]]\n[[the Second Season]]", ["Half of the buyers come back, and those who do then order in each season", "A message four weeks ahead works best"],
               ("calendar-check", "Share of Buyers Who Return\nin the Next Season"), ["=[[They return:]] A buyer is worth four orders", "=[[They do not:]] A buyer is worth one order"],
               ["The four weeks before the season matter more than the season itself.", "A small gift in the first parcel costs less than the advert for a new buyer."]),
              ("Weekly Buyers", [("milk", "Milk"), ("croissant", "Bread"), ("shirt", "Laundry Service")],
               ("Payback Time =", "Cost to Win a Buyer", "Profit in a Month"), ["The advert pays back in three months", "After that, every month is profit for us"],
               ("calendar-days", "Months That a Buyer Stays"), ["One more month with every buyer adds more than a price rise of 2%", "Late parcels are the main reason to leave"],
               ["Spend the most here, because the money comes back in one season.", "Fix late parcels before buying more adverts, since one late week undoes both."])],
    "close": ("chart-pie", "The same advert can pay back in one group and lose money in the next. Each group needs its own limit before the spring budget is fixed.")}
ALT = dict(CONTENT, title="Two groups can share the page with wider cards", sub="Two groups of shoppers, from one large order to one small order a week", cards=[CONTENT["cards"][0], CONTENT["cards"][2]], hues=["blue", "violet"], close=("chart-pie", "The same advert can pay back in one group and lose money in the other."))


STRESS = dict(CONTENT, title="Four groups with full cards keep their icons, rules and points in line", sub="Four groups of shoppers, from one large order in fifteen years to one small order a week", cards=[
    ("One Time Buyers", [("utensils", "Kitchens"), ("house", "Windows")], "The Value Ends With\nthe [[First Order]]", ["One order pays for the advert, the visit and the work", "Few come back for 15 years"],
     ("receipt", "Size of the\nFirst Order"), ["A larger order covers more of the cost to win it"], ["Ask for the full order at once.", "Ask each happy buyer for a name."]),
    ("Yearly Buyers", [("shield-check", "Cover"), ("ticket", "Passes")], "The Value [[Depends on]]\n[[the Renewal]]", ["Eight in ten renew when we call them in time", "The price may rise once a year"],
     ("phone", "Renewal Call"), ["A call one month before the end works best"], ["Call well before the end date.", "Offer a two year plan at that call."]),
    ("Seasonal Buyers", [("flower-2", "Garden"), ("snowflake", "Ski Gear")], "The Value [[Depends on]]\n[[the Second Season]]", ["Half of the buyers come back in the next season", "Those who return order each year"],
     ("calendar-check", "Return Rate"), ["A small gift in the first parcel brings people back"], ["Send a message four weeks before the season.", "Put a gift in the first parcel."]),
    ("Weekly Buyers", [("milk", "Milk"), ("croissant", "Bread")], ("Payback =", "Cost to Win", "Monthly Profit"), ["It pays back in three months", "Every later month is profit"],
     ("calendar-days", "Months They Stay"), ["Late parcels are the main reason why people leave"], ["Spend the most on this group.", "Fix late parcels before any new advert goes out."])])
NOTES = "2 to 4 cards. Three cards take 2 to 3 icons, points of up to 90 letters. Four cards take 2 icons and points of up to 45 letters. A point that starts with * gets a star, with = no mark. The lit line may be a formula: left side, top, foot."


def draw(s, c):
    linepage(s, c, c["no"])
    n = len(c["cards"])
    x0, x1, g = 192, 1331, 15.5
    w = (x1 - x0 - g * (n - 1)) / n
    A = [x0 + k * (w + g) for k in range(n)]
    H = [HUES[q] for q in c.get("hues", ["blue", "teal", "violet", "navy"])]      # one hue for each group, the deck may pass its own
    # the two ended arrow
    lw_, rw = (width(q, 15, True) * 105 for q in c["ends"])
    a, b, m = 190 + lw_ + 24, 1331 - rw - 24, 145.5
    pol(s, [(a, m), (a + 20, m - 12.5), (a + 20, m - 6.5), (b - 20, m - 6.5), (b - 20, m - 12.5), (b, m), (b - 20, m + 12.5), (b - 20, m + 6.5), (a + 20, m + 6.5), (a + 20, m + 12.5)],
        fill=[(0, NAVY), (6, NAVY), (30, "2F6FB3"), (55, "159083" if n > 2 else "5B94D6"), (78, "3E7DC4"), (100, "8DB4E8")], ang=0, name="Range arrow")
    for f, d in ((.21, -1), (.40, -1), (.60, 1), (.79, 1)):
        trail(s, a + (b - a) * f, m, d, 9.5, 7.5)
    rich(s, 185, 133, a - 8, 158, c["ends"][0], 15, "242C37", True, "r", "m", name="Range start")
    rich(s, b + 14, 133, 1345, 158, c["ends"][1], 15, "242C37", True, "l", "m", name="Range end")
    sidelabels(s, 35, 192, [218, 304, 433, 560], c["labels"], 13.5, rule=27)
    small = n > 3
    pt = 11 if not small else 10.5
    for k, (head, icons_, lead, p1, drv, p2, _) in enumerate(c["cards"]):
        a, b = A[k], A[k] + w
        path(s, [(a, 560)] + corner(a, 166, b, 560, 13, "tl tr")[:-2] + [(b, 560)], H[k][2], 1.25, name="Card outline")
        pol(s, corner(a + 5, 171, b - 5, 218, 13, "tl tr"), fill=[(0, H[k][1]), (100, H[k][0])] if H[k] != HUES["amber"] else [(0, "C47F16"), (100, H[k][0])], name="Card head")
        rich(s, a + 10, 173, b - 10, 217, head, 15.5 if not small else 13.5, WHITE, True, "c", "m", name="Card head text")
        box(s, a + 5, 218, b - 5, 560, fill=[(0, mix(H[k][3], H[k][2], .15)), (100, "FFFFFF")], ang=90, name="Card body")
        ws = [max(50, width(t, 11) * 105 + 16) for _, t in icons_]            # icons, spaced by the width of their names
        slack = (w - 10 - sum(ws)) / len(ws)
        x = a + 5
        for i, ((icn, t), wi) in enumerate(zip(icons_, ws)):
            cx = x + (wi + slack) / 2
            ring_icon(s, icn, cx, 248, 21, H[k][0], lw=1.25, weight=1.05)
            rich(s, cx - (wi + slack) / 2 + 2, 274, cx + (wi + slack) / 2 - 2, 297, t, 11.5 if not small else 11, "10161E", align="c", anchor="m", name="Sector name")
            x += wi + slack
            if i < len(ws) - 1:
                ln(s, x, 230, x, 290, WHITE, 1.5, name="Sector divider")
        for y in (304, 432.5):
            ln(s, a + 22, y, b - 28, y, "7E858E", 1.1, name="Card rule")
        if isinstance(lead, tuple):                                           # end value: a lit line or a formula
            lt, up, dn = lead
            lw2, fw = width(lt, 12.5, True) * 105 + 6, max(width(up, 12.5), width(dn, 12.5)) * 105 + 14
            x = (a + b) / 2 - (lw2 + 14 + fw) / 2
            rich(s, x, 320, x + lw2, 344, lt, 12.5, "10161E", True, anchor="m", name="Formula left")
            rich(s, x + lw2 + 14, 307, x + lw2 + 14 + fw, 330, up, 12.5, H[k][0], align="c", anchor="m", name="Formula top")
            ln(s, x + lw2 + 14, 331.5, x + lw2 + 14 + fw, 331.5, H[k][0], 1, name="Formula line")
            rich(s, x + lw2 + 14, 333, x + lw2 + 14 + fw, 356, dn, 12.5, H[k][0], align="c", anchor="m", name="Formula foot")
        else:
            rich(s, a + 12, 308, b - 12, 352, lead.replace("the\nNext", "the]]\n[[Next"), 12.5 if not small else 11.5, "10161E", True, "c", "m", gap=.95, accent=H[k][1] if H[k] != HUES["amber"] else H[k][0], name="End value line")
        marked(s, a + 19, 361 if isinstance(lead, tuple) or "\n" in lead else 351, w - 30, p1, pt, "go", "16263B", step=4, gap=.94, off=18, ink="2A313A", name="End value point")
        icn, t = drv                                                          # the driver
        tw = max(width(q, 13.5, True) for q in t.split("\n")) * 105 + 6
        x = (a + b) / 2 - (tw + 46) / 2
        ic(s, icn, x + 18, 460, 38, H[k][0], 1.25)
        rich(s, x + 46, 442 if "\n" in t else 437, x + 46 + tw, 485 if "\n" in t else 483, t, 13.5, H[k][0], True, "l" if "\n" not in t else "c", "m", gap=.94, name="Driver name")
        y = 491 if "\n" in t else 486
        for q in p2:
            if q[0] == "=":
                rich(s, a + 18, y + 2, b - 12, y + 21, q[1:], pt, "10161E", accent=H[k][0], name="Driver line")
                y += 21
            elif q[0] == "*":
                star = [(8.5 if i % 2 == 0 else 3.6, math.pi * i / 5) for i in range(10)]
                pol(s, [(a + 25.5 + r * math.sin(v), y + 9.5 - r * math.cos(v)) for r, v in star], fill=CORAL, name="Star mark")
                rich(s, a + 37, y, b - 11, y + 20, q[1:], pt, "10161E", True, name="Driver point")
                y += 23
            else:
                y = marked(s, a + 19, y, w - 28, [q], pt, "go", "16263B", gap=.94, off=18, ink="10161E", name="Driver point") + 4
    # the band that reads across
    box(s, 190, 560, x1 + 1, 664, fill=[(0, "C6DBF4"), (100, "D6E6F8")], ang=0, name="Meaning band")
    pol(s, [(35, 560), (195, 560), (210, 612), (195, 664), (35, 664)], fill=[(0, NAVY), (100, "1C3B5E")], ang=0, name="Meaning head")
    rich(s, 42, 562, 192, 662, c["last"], 14, WHITE, True, "c", "m", name="Meaning head text")
    for k, card in enumerate(c["cards"]):
        if k:
            ln(s, A[k] - g / 2, 569, A[k] - g / 2, 656, WHITE, 1.75, name="Meaning divider")
        marked(s, A[k] + 27, 567, w - 34, card[6], pt, "go", "16263B", step=5, gap=.94, off=19, ink="2A313A", name="Meaning point")
    swoop(s, 671, 741, c["close"][1], c["close"][0], 14)


make("asset_life_taxonomy", draw, [CONTENT, ALT, STRESS], os.path.dirname(os.path.abspath(__file__)), NOTES)
