"""Deal case with a share price: the price line with two marked deals, the numbers of the firm and its owners across the top, and below them one
ledger for each deal that steps from the money paid to the multiple. The one idea: each marked line on the chart has its own ledger."""
import math as _m
import os
import sys
sys.path[:0] = [os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "..", "tool", "kits")]
from av_slides import *


def _path(keys, per=4):
    """A made-up price line through a few key points, with small swings between them."""
    out = []
    for a, b in zip(keys[:-1], keys[1:]):
        for j in range(per):
            i = len(out)
            v = a + (b - a) * j / per
            out.append(round(v * (1 + .055 * _m.sin(i * 1.9) + .04 * _m.sin(i * 3.7 + 1)), 0))
    return out + [keys[-1]]


CONTENT = {
    "title": "Deal Case Study |", "firm": ("Company A", 9), "sub": "A web shop that grows garden plants and brings them to the door in two days", "no": 29, "report": "Home and Garden | Growth in Small Boxes",
    "source": "Note: All numbers in Rs Mn unless stated otherwise. Source: add source | (1) With rent still to be paid (2) In thousands, at the end of the period (3) With all share options",
    "heads": ["Share Price", "Money and Orders", "Who Owns the Shares"],
    "price": {"values": _path([180, 176, 190, 205, 198, 214, 236, 228, 219, 243, 262, 258, 274, 291, 318, 342, 335, 360, 392, 381, 410, 436, 402, 388, 365, 372, 398, 421, 409, 440, 462, 455, 471, 486, 512, 498, 534, 561, 548, 572]), "top": 600, "step": 100,
              "dates": ["Jan 23", "Apr 23", "Jul 23", "Oct 23", "Jan 24", "Apr 24", "Jul 24", "Oct 24", "Jan 25", "Apr 25", "Jul 25", "Oct 25", "Jan 26", "Apr 26"],
              "marks": [(.36, "New Partner", ("", 4)), (.845, "New Shares", None)]},
    "table": {"heads": ["Rs Mn", "2022", "2023", "H1 24", "2024", "Q3 25", "2025"],
              "rows": [("Sales", ["1,150", "1,420", "860", "1,730", "610", "2,110"]), ("EBITDA", ["140", "155", "96", "225", "84", "290"]), ("Debt^(1)^", ["320", "510", "480", "450", "260", "240"]), ("Cash", ["85", "60", "1,190", "940", "410", "880"]),
                       ("Orders a Day", ["1,900", "2,300", "2,850", "2,700", "3,150", "3,300"]), ("Plants^(2)^", ["210", "260", "300", "330", "370", "420"])]},
    "owners": {"heads": ["Owner", "Share^(3)^"], "rows": [("Founders", "31.2%"), ("Garden Chain", "15.3%"), ("Public", "49.5%"), ("Staff", "4.0%")], "top": "Largest Funds", "firms": [("Fund A", 1), ("Fund B", 6)]},
    "deals": [{"name": "Mar 2024 | A Garden Chain Buys a Share", "facts": [("Money Paid", "1,200"), ("Share Bought", "16%"), ("Value Before the Deal", "6,300"), ("Enterprise Value", "6,750")], "steps": [("EBITDA Planned for the Next Twelve Months", "225"), ("Deal Multiple (EV to EBITDA)", "30.0x")],
               "points": ["Buyers can now collect their plants from sixty garden shops", "Both firms grow their young trees in one shared glass house"]},
              {"name": "Oct 2025 | New Shares for Four Funds", "facts": [("Money Raised", "540"), ("Share Sold", "4.5%"), ("Value Before the Deal", "11,460"), ("Enterprise Value", "11,310")], "steps": [("EBITDA Planned for the Next Twelve Months", "390"), ("Deal Multiple (EV to EBITDA)", "29.0x")],
               "band": "Who Bought the New Shares", "firms": [("Fund A", 1), ("Fund C", 0), ("Fund D", 8), ("Fund E", 11)]}]}
ALT = dict(CONTENT, firm=("Company B", 4), sub="A lender that gives small loans to shops and is now open in nine regions", no=30, report="Lending | Small Loans at Scale", source="Note: All numbers in Rs Mn unless stated otherwise. Source: add source | (1) With loans from banks (2) At the end of the period (3) After all options",
           heads=["Share Price", "Loans and Profit", "Who Owns the Shares"],
           price={"values": _path([42, 45, 41, 48, 55, 61, 58, 66, 72, 69, 78, 96, 104, 99, 118, 126, 121, 134, 142, 151, 147, 163, 158, 171, 183]), "top": 200, "step": 50, "dates": ["Apr 23", "Jul 23", "Oct 23", "Jan 24", "Apr 24", "Jul 24", "Oct 24", "Jan 25", "Apr 25", "Jul 25", "Oct 25", "Jan 26"],
                  "marks": [(.485, "New Investor", ("", 6)), (.955, "Share Sale", None)]},
           table={"heads": ["Rs Mn", "FY23", "FY24", "FY25", "H1FY26", "FY26"], "rows": [("Income", ["820", "1,140", "1,760", "1,120", "2,410"]), ("Profit", ["95", "160", "290", "190", "430"]), ("Loans^(1)^", ["5,900", "8,200", "12,400", "15,100", "17,600"]), ("Net Worth", ["1,450", "2,300", "4,900", "5,100", "7,350"]), ("Branches^(2)^", ["64", "88", "131", "150", "174"])]},
           owners={"heads": ["Owner", "Share^(3)^"], "rows": [("Founders", "41.0%"), ("Investor B", "18.0%"), ("Public", "36.5%"), ("Others", "4.5%")], "top": "Largest Funds", "firms": [("Fund F", 2), ("Fund G", 5)]},
           deals=[{"name": "Aug 2024 | Investor B Joins as a Partner", "facts": [("Money Paid", "2,000"), ("Share Bought", "20%"), ("Value Before the Deal", "8,000"), ("Value After the Deal", "10,000")], "steps": [("Net Worth After the Deal", "4,300"), ("Deal Multiple (price to book)", "2.3x")], "points": ["Investor B brings its own shop network in three regions", "The money pays for 40 new branches over two years"]},
                  {"name": "Dec 2025 | Share Sale to Large Funds", "facts": [("Money Raised", "2,000"), ("Share Sold", "10%"), ("Value Before the Deal", "18,000"), ("Value After the Deal", "20,000")], "steps": [("Net Worth After the Deal", "7,100"), ("Deal Multiple (price to book)", "2.8x")], "band": "Who Bought the New Shares", "firms": [("Fund F", 2), ("Fund G", 5), ("Fund H", 9)]}])
STRESS = dict(CONTENT, sub="Two ledgers with points and a table with only three years test the shape of this page",
              table={"heads": ["Rs Mn", "2023", "2024", "2025"], "rows": [(a, [v[1], v[3], v[5]]) for a, v in CONTENT["table"]["rows"]]}, deals=[CONTENT["deals"][0], dict(CONTENT["deals"][0], name=CONTENT["deals"][1]["name"], facts=CONTENT["deals"][1]["facts"], steps=CONTENT["deals"][1]["steps"], points=["The four funds agreed to keep the new shares for six months", "The money pays for a second glass house in the south"])])

NOTES = ("price: 40 to 200 values, a top, a step, up to 17 dates and 1 or 2 marks (place from 0 to 1, words, a mark). table: 4 to 6 rows and 4 to 7 columns. owners: 4 rows and 2 firms. "
         "deals: 2, each with 4 facts, 2 steps, and either 2 points or a band with 3 to 5 firms. The multiple must equal the value over the line above it.")


def draw(s, c):
    g = Stage(s)
    page_glow(g, c, c["no"])
    g.logo(39 + width(c["title"], 26) * K + 10, 30, 260, 36, *c["firm"], pt=19, ms=31, align="l", caps=False)
    for (x, x1), t in zip(((38, 558), (597, 1086), (1126, 1362)), c["heads"]):
        lit_head(g, x, x1, 153, t)
    # the price
    p = c["price"]
    ax, ay, bx, by = 83, 313, 554, 198
    for i in range(int(p["top"] / p["step"]) + 1):
        y = ay - (ay - by) * i * p["step"] / p["top"]
        g.line(ax - 4, y, ax, y, "3A424D", .8, name="Axis tick")
        g.text(28, y - 8, 44, 16, f"{i * p['step']:,}", 10, "33404F", align="r", anchor="m", name="Axis number")
    g.multi([[(ax, by - 5), (ax, ay), (bx, ay)]], close=False, line="3A424D", lw=.9, name="Axis")
    nd = len(p["dates"])
    for i, t in enumerate(p["dates"]):
        x = ax + (bx - ax) * i / (nd - 1)
        g.line(x, ay, x, ay + 4, "3A424D", .8, name="Axis tick")
        b = g.text(x - 43, ay + 17, 46, 14, t, 9.5, "33404F", align="r", anchor="m", name="Axis date", check=False)
        b.rotation = -45
    V = p["values"]
    for sh, t, k in p["marks"]:
        x = ax + (bx - ax) * sh
        g.line(x, 193, x, ay + 4, CORAL, 1.3, name="Deal line")
        w = width(t, 12) * K * 1.03 + (27 if k else 0)
        x0 = min(max(x - w / 2, 60), 556 - w)
        if k:
            g._mark(x0, 166, 23, k[1], NAVY, MID)
        g.text(x0 + (27 if k else 0), 167, w + 6, 21, t, 12, NAVY, anchor="m", name="Deal name")
    ln = g.multi([[(ax + (bx - ax) * i / (len(V) - 1), ay - (ay - by) * v / p["top"]) for i, v in enumerate(V)]], close=False, line="1F4E94", lw=1.3, name="Price line")
    ln._element.spPr.find(qn("a:ln")).set("cap", "rnd")
    # the numbers
    T = c["table"]
    m = len(T["heads"]) - 1
    fw = 101
    cw = (1086 - 597 - fw) / m
    glow_head(g, 597, 166, 489, 27)
    n = len(T["rows"])
    st = (351 - 194) / n
    for k in range(m):
        g.rect(597 + fw + k * cw, 194, cw, 157, fill="D3DCE7" if k % 2 == 0 else "EDF0F3", name="Number column")
        g.text(597 + fw + k * cw - 6, 166, cw + 1, 27, T["heads"][k + 1], 11.5, WHITE, align="r", anchor="m", name="Table head words")
    g.text(603, 166, fw, 27, T["heads"][0], 11.5, WHITE, True, anchor="m", name="Table head words")
    for i, (a, vs) in enumerate(T["rows"]):
        y = 194 + i * st
        if i:
            g.line(597, y, 1086, y, "97A1AD", .7, dash="sysDash", name="Row rule")
        g.text(603, y, fw + 6, st, a, 11, "22282F", True, anchor="m", name="Number name")
        for k, v in enumerate(vs):
            g.text(597 + fw + k * cw, y, cw - 7, st, v, 11.5, "2B3138", align="r", anchor="m", name="Number")
    g.line(597, 351, 1086, 351, "6C7681", .9, name="Table foot")
    # the owners
    O = c["owners"]
    glow_head(g, 1126, 166, 236, 27)
    g.line(1277.5, 166, 1277.5, 296, WHITE, 1.2, name="Owner rule")
    g.text(1131, 166, 140, 27, O["heads"][0], 11.5, WHITE, anchor="m", name="Table head words")
    g.text(1279, 166, 83, 27, O["heads"][1], 11.5, WHITE, align="c", anchor="m", name="Table head words")
    so = 102 / len(O["rows"])
    for i, (a, v) in enumerate(O["rows"]):
        y = 194 + i * so
        g.rect(1126, y, 236, so, fill="F2F6FC" if i % 2 else "E6EEF9", name="Owner row")
        g.line(1126, y + so, 1362, y + so, "97A1AD", .7, dash="sysDash" if i < len(O["rows"]) - 1 else None, name="Row rule")
        g.text(1131, y, 140, so, a, 11.5, "2B3138", anchor="m", name="Owner name")
        g.text(1279, y, 83, so, v, 11.5, "2B3138", align="c", anchor="m", name="Owner share")
    g.rect(1126.5, 303, 235, 48, fill=WHITE, line="1F3E8A", lw=1.2, name="Fund frame")
    g.line(1126.5, 322, 1361.5, 322, "1F3E8A", .9, name="Fund rule")
    g.text(1127, 303, 234, 19, O["top"], 11, MID, align="c", anchor="m", name="Fund head")
    plates(g, 1132, 324, 224, 26, O["firms"], 12, 19)
    # the deals
    for x, w, d in zip((38, 732), (631, 630), c["deals"]):
        g.rect(x, 386, w, 33.5, fill=[(0, "7DB2EE"), (45, "3A76BE"), (100, "0F3568")], ang=90, name="Deal head")
        g.text(x + 12, 386, w - 20, 33, d["name"], 13.5, WHITE, anchor="m", name="Deal head words")
        for k, (a, v) in enumerate(d["facts"]):
            fx, fy = x + (k % 2) * 342, 425.5 + (k // 2) * 35.5
            g.rect(fx, fy, 185, 28, fill="C7D8F4", name="Fact label")
            g.rect(fx + 185, fy, w - 342 - 185 if k % 2 else 105.5, 28, fill="E8F1FB", name="Fact cell")
            g.text(fx + 11, fy, 172, 28, a, 12, "2B3541", anchor="m", name="Fact words")
            g.text(fx + 185, fy, 105, 28, v, 12, "2B3138", align="c", anchor="m", name="Fact number")
        drop(g, x + w / 2 - 1, 500, 132, 23)
        for k, (a, v) in enumerate(d["steps"]):
            y = 532 + k * 40
            g.rect(x, y, 447, 32.5, fill="C7D8F4", name="Step band")
            g.text(x + 11, y, 430, 32, a, 12.5, "2B3541", anchor="m", name="Step words")
            g.rect(x + 447, y + .6, w - 447.6, 31, fill=WHITE, line="1F3E8A", lw=1.4, dash="dash", name="Step frame")
            g.text(x + 447, y, w - 447, 32, v, 15, "1D4F91", align="c", anchor="m", name="Step number")
        if d.get("points"):
            for k, t in enumerate(d["points"]):
                y = 621 + k * 39
                g.pill(x + 37, y, w - 37.5, 31, r=3, fill=WHITE, line="6FA0D6", lw=1.3, name="Point frame")
                g.disc(x + 16.5, y + 15.5, 16, fill=[(0, "6FA6E6"), (100, "123D77")], ang=90, name="Point disc")
                g.text(x, y, 33, 31, str(k + 1), 13, WHITE, align="c", anchor="m", name="Point number")
                g.text(x + 48, y, w - 58, 31, t, 11.5, "22282F", anchor="m", name="Point words")
        else:
            g.rect(x, 618, w, 28, fill="CBDAF5", name="Buyer band")
            g.text(x, 618, w, 28, d["band"], 12, "22282F", True, "c", "m", name="Buyer band words")
            F = d["firms"]
            for k, f in enumerate(F):
                g.logo(x + 40 + k * (w - 80) / len(F), 650, (w - 80) / len(F), 42, *f, pt=14.5, ms=29, caps=False)


make("deal_case_share_price", draw, [CONTENT, ALT, STRESS], os.path.dirname(os.path.abspath(__file__)), NOTES)
