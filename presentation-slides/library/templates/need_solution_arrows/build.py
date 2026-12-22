"""Need to solution arrows: a two part table where the needs form one large arrow head that points into today's answers, beside a dark headed
panel with the new answer, over a row that says what the paper covers. The one idea: the bend between the two columns does the pointing,
so no arrow has to be added. Takes 3 to 5 rows and 2 to 4 chapters."""
import os
import sys
sys.path[:0] = [os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "..", "tool", "kits")]
from av_slides import *

CONTENT = {
    "title": "One travel pass can replace four things that staff rely on today", "sub": "A pass for bus, bike and train gives each worker more choice, and costs the firm less than a car park",
    "no": 7, "source": "", "strip": "The travel pass: One card, paid by the firm, that covers the whole trip to work",
    "heads": ["What a Worker Needs", "How It Is Met Today", "What the Pass Adds"],
    "rows": [{"need": "Be on Time", "i": "clock", "now": "Own Car", "j": "car", "new": "A bus every eight minutes on the main road, and a paid taxi home for anyone who misses the last one"},
             {"need": "A Low Bill", "i": "piggy-bank", "now": "Fuel Refunds", "j": "receipt", "new": "One price a month, paid out of the parking budget"},
             {"need": "A Short Walk", "i": "map-pin", "now": "Parking Space", "j": "circle-parking", "new": "A shared bike at each stop for the last kilometre"},
             {"need": "Room for Bags", "i": "briefcase", "now": "Office Lockers", "j": "lock", "new": "Lockers at twelve bus stops, all of which open with the same card"}],
    "scope": "What You\nWill Read", "scope_icon": "field-glass",
    "chapters": [{"head": "How Staff\nTravel Today", "text": "We asked 900 people at six firms how they come to work, how long it takes and what they pay"},
                 {"head": "Where the Pass\nWorks Best", "text": "Two of the six sites have a bus stop close to the gate. The other four need a small bus from the station first"},
                 {"head": "What a Firm\nWould Pay", "text": "The bill for 500 staff over three years, set beside the bill for 180 parking places in the same time"}],
    "bar_icon": "target", "bar": "A firm does not have to build a second car park. It can hand that money to the people who come to work each day"}
ALT = dict(CONTENT, title="Small shops can now run stock with one shared system", sub="Three daily needs, the way they are met today and what one system adds", no=9, strip="Shared stock system: One tool that helps a small shop through the day",
           heads=["What a Shop Needs", "How It Is Met Today", "What a Shared System Offers"],
           rows=[{"need": "Full Shelves", "i": "package", "now": "Phone Orders", "j": "phone", "new": "Orders go out on their own once a shelf falls below a set level"},
                 {"need": "Less Waste", "i": "recycle", "now": "Late Discounts", "j": "badge-percent", "new": "A price cut is offered two days before a product passes its date"},
                 {"need": "Quick Payment", "i": "wallet", "now": "Cash and Cards", "j": "banknote", "new": "One screen for cash, card and phone, with one daily total"}],
           scope="What This\nPaper Covers", scope_icon="book-open", chapters=[{"head": "Where Small Shops\nLose Time", "text": "A study of 40 shops over six weeks, with the hours that each daily task takes from the owner"},
                                                       {"head": "What the System\nCosts to Run", "text": "The monthly fee, the training time and the savings that a shop can expect in the first year of use"}],
           bar_icon="lightbulb", bar="A shared system pays for itself once a shop places more than twelve orders a week")
STRESS = dict(CONTENT, title="Five needs and four chapters show the most that this page can carry", rows=[dict(CONTENT["rows"][0], new="A bus every eight minutes and a paid taxi home for late workers")] + CONTENT["rows"][1:] + [
    {"need": "A Dry Trip", "i": "umbrella", "now": "A Spare Coat", "j": "shirt", "new": "Glass shelters at every stop on the two busiest lines"}],
              chapters=[{"head": "How Staff\nTravel Today", "text": "We asked 900 people at six firms how they come to work"},
                        {"head": "Where the\nPass Works", "text": "Two of the six sites have a bus stop close to the gate"},
                        {"head": "What a Firm\nWould Pay", "text": "The bill for 500 staff over three years beside the bill for parking"},
                        {"head": "What Could\nGo Wrong", "text": "Late buses, stolen bikes, lost cards and what to do about each"}])

NOTES = ("Rows: 3 to 5. need and now: up to 18 letters. new: up to 95 letters on 4 rows, 75 on 5. Chapters: 2 to 4, head on two short lines, text up to 110 letters (75 with 4). Bar: up to 2 lines.")

LEFT = [(0, "A3DAD2"), (45, "CDEBE7"), (100, "F0F9F8")]
RIGHT = [(0, "C3CCDA"), (35, "D3DAE5"), (100, "E4E8EF")]


def draw(s, c):
    g = Stage(s)
    page_rule(g, c, c["no"])
    g.rect(353, 154, 694, 38, fill=NAVY, name="Claim strip")
    g.text(360, 154, 680, 38, c["strip"], 13.5, WHITE, True, "c", "m", name="Claim strip words")
    R = c["rows"]
    n = len(R)
    y0, y1, yh = 270, 490, 233
    tip = (y0 + y1) / 2
    bx = lambda y: 448 - abs(y - tip) * .278  # noqa: E731
    g.poly([(bx(yh), yh), (773, yh), (773, y0), (bx(y0), y0)], fill="8FAED2", name="Head today")
    g.poly([(80, yh), (bx(yh), yh), (bx(y0), y0), (80, y0)], fill=mix(HUE["teal"][0], STEEL, .28), name="Head need")
    g.rect(783, yh, 537, y0 - yh, fill=NAVY, name="Head new")
    g.text(80, yh, 334, 37, c["heads"][0], 15, WHITE, True, "c", "m", name="Head words")
    g.text(424, yh, 336, 37, c["heads"][1], 15, WHITE, True, "c", "m", name="Head words")
    g.text(818, yh, 490, 37, c["heads"][2], 15, WHITE, True, "l", "m", name="Head words")
    g.rect(783, y0, 537, y1 - y0, fill=[(0, "BEC3CD"), (55, "DADDE3"), (100, "EEEFF2")], ang=0, name="New answer panel")
    h = (y1 - y0) / n
    for i, q in enumerate(R):
        a, b = y0 + i * h + (1 if i else 0), y0 + (i + 1) * h - (1 if i < n - 1 else 0)
        m = (a + b) / 2
        edge = [(bx(a), a)] + ([(448, tip)] if a < tip < b else []) + [(bx(b), b)]
        g.poly([(80, a)] + edge + [(80, b)], fill=LEFT, ang=0, name="Need cell")
        g.poly(edge + [(773, b), (773, a)], fill=RIGHT, ang=0, name="Today cell")
        r = 21 if n < 5 else 18
        ring(g, 135, m, r, q["i"], ilw=1.1), ring(g, 487, m, r, q["j"], ilw=1.1)
        g.text(196, a, 215, b - a, q["need"], 14.5, "22303F", anchor="m", name="Need")
        g.text(547, a, 220, b - a, q["now"], 14.5, "22303F", anchor="m", name="Today")
        g.poly([(801, m - 7), (815, m), (801, m + 7)], fill="1E2B3A", name="Point mark")
        g.text(835, a, 470, b - a, q["new"], 12, "22303F", anchor="m", gap=.93, name="New answer")
        if i < n - 1:
            dashes(g, 835, 1303, b + 1)
    g.poly([(80, 511), (343, 511), (366, 574.5), (343, 638), (80, 638)], fill=NAVY, name="Scope arrow")
    z = 74 if c["scope_icon"] == "field-glass" else 62
    g.icon(c["scope_icon"], 131 - z / 2, 575 - z / 2 - (8 if z == 74 else 0), z, SKY, 1.6)
    g.text(181, 520, 156, 109, c["scope"], 17, WHITE, True, anchor="m", name="Scope words")
    C = c["chapters"]
    k = len(C)
    x0, w = 404, (1330 - 394) / k
    for i, q in enumerate(C):
        x = x0 + i * w
        g.poly([(x - 1, 558), (x + 20, 513), (x + 38, 513), (x + 59, 558)], close=False, line=MID, lw=1.25, name="Chapter roof")
        g.text(x, 524, 58, 40, str(i + 1), 23, "8FAED2", True, "c", "m", name="Chapter number")
        g.text(x + 74, 517, w - 94, 46, q["head"], 13.5 if k < 4 else 12.5, "1B2430", True, anchor="m", gap=.98, name="Chapter head")
        g.text(x, 569, w - 34, 72, q["text"], 12 if k < 4 else 11.5, "3A4654", name="Chapter words")
        if i:
            dashes(g, 513, 638, x - 24, vert=True)
    closing_bar(g, c["bar"], c["bar_icon"])


make("need_solution_arrows", draw, [CONTENT, ALT, STRESS], os.path.dirname(os.path.abspath(__file__)), NOTES)
