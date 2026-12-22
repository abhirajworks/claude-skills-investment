"""Chevron deal timeline: a band of chevrons fades from the first year to today, purchases hang above it, owners below it, and
each owner has a small ledger of deal numbers at the foot. The one idea: what the company bought sits above the line, who bought
the company sits below it, and dashed ovals carry the share price at each point. Takes 4 to 6 stages."""
import os
import sys
sys.path[:0] = [os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "..", "tool", "kits")]
from av_slides import *

CONTENT = {
    "title": "Three Small Purchases Turned a Ferry Line Into a Network (1/5)", "sub": "Ferry Line A Changed Hands Twice Before Its Shares Were Listed", "no": 27,
    "source": "Source: add source\n*Before the cost of the listing", "company": ("Ferry Line A", 0),
    "stages": [
        {"name": "2008", "price": {"side": "up", "x": 172, "name": "Price in 2008:", "value": "Rs 62"},
         "down": {"x0": 39, "x1": 252, "arrow": 204, "words": "30% stake bought\nby a family office", "logo": ("Family A", 5)}, "table": [("EV ($Mn)", "148"), ("EV / Yearly Revenue", "1.9x"), ("EV / Yearly EBITDA", "6.5x")]},
        {"name": "2012", "up": {"x0": 200, "x1": 447, "arrow": 336, "logo": ("Dock Works", 8), "words": "Bought Dock Works\n(a repair yard for ships\non the east coast)\nDeal Size: $11Mn"},
         "price": {"side": "up", "x": 426, "name": "Price in 2012:", "value": "Rs 79"},
         "down": {"x0": 360, "x1": 572, "arrow": 427, "words": "55% stake bought by\na transport fund", "logo": ("Fund B", 1), "price": "Share Price: Rs 83"}, "table": [("EV ($Mn)", "230"), ("Revenue ($Mn)", "128"), ("EV / Yearly Revenue", "1.8x"), ("EV / Yearly EBITDA", "7.1x")]},
        {"name": "2017", "up": {"x0": 520, "x1": 767, "arrow": 637, "logo": ("Night Cargo", 3), "words": "Bought Night Cargo (it\ncarries post, parcels and\nfresh fish on the late boats)\nDeal Size: $46Mn", "price": "Share Price: Rs 205"},
         "price": {"side": "down", "x": 673, "name": "Price in 2017:", "value": "Rs 214"}},
        {"name": "2022: Listing", "price": {"side": "up", "x": 867, "name": "Price on day one:", "value": "Rs 305"},
         "down": {"x0": 774, "x1": 1011, "arrow": 871, "words": "40% of shares sold to savers*", "logo": ("Listed Fund C", 6), "price": "Offer Price: Rs 290"}, "table": [("EV ($Mn)", "1,150"), ("Revenue ($Mn, CY22)", "460"), ("EV / Yearly Revenue", "2.5x"), ("EV / Yearly EBITDA", "12.5x")]},
        {"name": "Today", "wide": 1.5, "up": {"x0": 961, "x1": 1208, "arrow": 1114, "logo": ("Isle Tours", 11), "words": "Bought Isle Tours\n(a family company that\nruns day trips and two\nsmall hotels by the sea)\nDeal Size: $19Mn\nMarch 2025"},
         "down": {"x0": 1034, "x1": 1282, "words": "Fund B sold its last shares\nin 2024 and also received\nRs 27 a share in dividends"}, "table": [("Revenue ($Mn) (CY24)", "540"), ("EBITDA ($Mn)", "118")], "tx": (1148, 1361)}]}
ALT = {
    "title": "A Bakery Chain Bought Its Mill, Its Ovens and Its Web Shop (3/5)", "sub": "One Food Fund Stayed With Bakery B For Eight Years", "no": 29, "source": "Source: add source", "company": ("Bakery B", 7),
    "stages": [
        {"name": "2013", "up": {"x0": 39, "x1": 259, "arrow": 96, "logo": ("Mill One", 9), "words": "Bought Mill One\n(a flour mill that\nserves forty bakers)\nDeal Size: $6Mn", "price": "Share Price: Rs 95"}, "price": {"side": "down", "x": 147, "name": "Price (2013 closing):", "value": "Rs 118"}},
        {"name": "2016", "up": {"x0": 286, "x1": 506, "arrow": 427, "logo": ("Oven Co", 10), "words": "Bought Oven Co\n(a maker of ovens and\nshop counters)\nDeal Size: $14Mn", "price": "Share Price: Rs 184"}, "price": {"side": "down", "x": 404, "name": "Price (2016 closing):", "value": "Rs 196"},
         "down": {"x0": 197, "x1": 408, "arrow": 286, "words": "35% stake bought by\na food fund", "logo": ("Fund D", 11), "low": 36}, "table": [("EV ($Mn)", "310"), ("EV / Yearly Revenue", "1.6x"), ("EV / Yearly EBITDA", "9x")]},
        {"name": "2018", "price": {"side": "up", "x": 606, "name": "Price (2018 closing):", "value": "Rs 240"}, "down": {"x0": 485, "x1": 696, "arrow": 620, "words": "Fund D bought 10% more\nfrom one of the founders", "logo": ("Fund D", 11), "low": 36}, "table": [("EV ($Mn)", "405")]},
        {"name": "2019", "up": {"x0": 696, "x1": 916, "arrow": 770, "logo": ("Cake Box", 4), "words": "Bought Cake Box\n(a web shop for cakes\nand party food)\nDeal Size: $33Mn", "price": "Share Price: Rs 288"}, "price": {"side": "down", "x": 818, "name": "Price (2019 closing):", "value": "Rs 301"},
         "points": {"x": 719, "w": 240, "y": 518, "lines": ["One kitchen now bakes for all shops in a city, five nights a week", "Bread that is left at six goes to food banks", "Three lines only: bread, cakes and hot lunches", "Orders by phone bring in a fifth of sales"]}},
        {"name": "2021", "price": {"side": "up", "x": 1030, "name": "Price (2021 closing):", "value": "Rs 274"}},
        {"name": "2024", "price": {"side": "up", "x": 1254, "name": "Price (2024 closing):", "value": "Rs 512"}, "down": {"x0": 1070, "x1": 1281, "arrow": 1175, "words": "Fund D sells all of its\nshares in April 2024\nat a 15% return\nTotal dividend of\nRs 31 a share", "low": 36}, "table": [("EV ($Mn)", "1,020"), ("Revenue ($Mn)", "480")]}]}
STRESS = dict(CONTENT, title="Four Stages Show How Each New Owner Added One More Piece", stages=[
    CONTENT["stages"][0], dict(CONTENT["stages"][1], price=dict(CONTENT["stages"][1]["price"], x=438)),
    {"name": "2017 to 2022", "up": CONTENT["stages"][2]["up"], "price": CONTENT["stages"][2]["price"], "down": CONTENT["stages"][3]["down"], "table": CONTENT["stages"][3]["table"]}, CONTENT["stages"][4]])

NOTES = ("Stages: 4 to 6. Each stage may have: up (a purchase above the band), down (an owner below it), price (an oval, side 'up' or 'down'), table (1 to 4 lines, "
         "placed under the owner), points (a short list instead of a table). x values are page points out of 1400: move them when a stage moves. low: pushes an owner card down to leave room for an oval.")

CH0, CH1, CY0, CY1 = 38, 1361, 394, 447
TONES = {4: ["0B2A4A", "3E73AE", "A9C4E1", "E1EAF4"], 5: ["0B2A4A", "3E73AE", "8FB2D8", "C3D6EB", "E5EDF6"], 6: ["0B2A4A", "2F6FB3", "7DA5D1", "AFC8E3", "D3E1F0", "EAF0F7"]}


def vline(g, x, y0, y1):
    d = 1 if y1 > y0 else -1
    g.line(x, y0, x, y1 - d * 7, "A9AEB5", 1.25, name="Link")
    g.tri(x, y1 - d * 5, 5.6, 90 * d, "A9AEB5", name="Link head")


def strip_(g, x, y, w, t):
    g.rect(x, y, w, 20.5, fill="BFE5E0", name="Price strip")
    g.text(x, y - .5, w, 20.5, t, 12, INK, align="c", anchor="m", name="Price strip words")


def card(g, q, y0, y1, up):
    x0, x1 = q["x0"], q["x1"]
    g.rect(x0, y0, x1 - x0, y1 - y0, fill=WHITE, line="BFC4CA", lw=.85, dash="dash", name="Deal card")
    w = x1 - x0
    m = q["words"].count("\n") + 1
    lh = 20.4
    if up:
        g.logo(x0 + 10, y0 + 12, w - 20, 60, q["logo"][0], q["logo"][1], pt=20, ms=40)
        g.text(x0 + 6, y0 + 79, w - 12, lh * m + 6, q["words"], 12, INK, align="c", gap=1.0, name="Deal words", check=False)
        if q.get("price"):
            strip_(g, x0 + (w - 196) / 2, y1 - 30, 196, q["price"])
    else:
        g.text(x0 + 4, y0 + 5, w - 8, lh * m + 4, q["words"], 12, INK, align="c", name="Owner words", check=False)
        if q.get("logo"):
            g.logo(x0 + 10, y0 + 5 + lh * m + 1, w - 20, 34, q["logo"][0], q["logo"][1], pt=16, ms=28)
        if q.get("price"):
            strip_(g, x0 + 10, y1 - 26.5, w - 20, q["price"])


def draw(s, c):
    g = Stage(s)
    page_bold(g, c, c["no"])
    S = c["stages"]
    n = len(S)
    wts = [q.get("wide", 1) for q in S]
    tip, gap = 26, 12.5
    unit = (CH1 - CH0 - tip) / sum(wts)               # each chevron starts inside the notch of the one before it
    x = CH0
    body = []                                         # the flat part of each chevron: an arrow may only start from there
    for k, q in enumerate(S):
        w = unit * wts[k]
        body.append((x + 18, x + w - gap - 10))
        xe = x + w - gap if k < n - 1 else CH1 - tip
        g.poly([(x, CY0), (xe, CY0), (xe + tip, (CY0 + CY1) / 2), (xe, CY1), (x, CY1), (x + tip, (CY0 + CY1) / 2)], fill=TONES[n][k],
               line=None if k < n - 1 else "C9CDD2", lw=.75, name=f"Stage {q['name']}")
        g.text(x + tip + 4, CY0, xe - x - 12, CY1 - CY0 - 1, q["name"], 15.5, WHITE if k < 2 else "1A2430", True, "c", "m", name="Stage name")
        x += w
    foot = [475 + 9 + 20.4 * (q["down"]["words"].count("\n") + 1) + (37 if q["down"].get("logo") else 0) + (29 if q["down"].get("price") else 2)
            for q in S if q.get("down") and not q["down"].get("low")]
    line_up = max([598] + [f + 11 for f in foot])      # one top line for every table
    for k, q in enumerate(S):
        safe = lambda v: min(max(v, body[k][0]), body[k][1])  # noqa: E731,B023
        u = q.get("up")
        if u:
            m = u["words"].count("\n") + 1
            y1 = max(148 + 79 + 20.4 * m + (44 if u.get("price") else 9), 306)
            card(g, u, 148, y1, True)
            vline(g, min(max(safe(u["arrow"]), u["x0"] + 14), u["x1"] - 14), CY0 - 1, y1 + 2)
        d = q.get("down")
        ty = line_up
        if d:
            y0 = 475 + d.get("low", 0)
            m = d["words"].count("\n") + 1
            y1 = y0 + 9 + 20.4 * m + (37 if d.get("logo") else 0) + (29 if d.get("price") else 2 if d.get("logo") else 8)
            card(g, d, y0, y1, False)
            if "arrow" in d:
                vline(g, min(max(safe(d["arrow"]), d["x0"] + 14), d["x1"] - 14), CY1 + 1, y0 - 1)
            ty = y1 + 11 if d.get("low") else line_up
        if q.get("table"):
            tx0, tx1 = q.get("tx") or (d["x0"], d["x1"])
            rh = (33 if len(q["table"]) < 4 else 32.4) if ty < 612 else 30
            T = q["table"]
            H = [rh if lines(a, 12, (tx1 - tx0 - 76) / K) < 2 or tx1 - tx0 > 230 else 45 for a, _ in T]
            g.rect(tx1 - 68.5, ty, 68.5, sum(H), fill="F0F2F5", name="Number column")
            for i, (a, b) in enumerate(T):
                y, rh = ty + sum(H[:i]), H[i]
                if i:
                    g.line(tx0, y, tx1, y, "D9DCE0", .75, name="Table rule")
                g.text(tx0 + 5, y, tx1 - tx0 - 74, rh, a, 12, INK, anchor="m", gap=.9, name="Table name", check=False)
                g.text(tx1 - 66, y, 61, rh, b, 12, INK, align="r", anchor="m", name="Table value")
            for y in (ty, ty + sum(H)):
                g.line(tx0, y, tx1, y, MID, 1.4, name="Table edge")
        if q.get("points"):
            p = q["points"]
            g.text(p["x"], p["y"], p["w"], 215, "\n".join("- " + t for t in p["lines"]), 11.5, INK, after=6, ind=19, mark_color=MID, name="Points")
        r = q.get("price")
        if r:
            y = 365.5 if r["side"] == "up" else 477
            g.oval(r["x"] - 78, y - 22.5, 156, 45, fill=WHITE, line=TEAL, lw=1.1, dash="dash", name="Price oval")
            g.text(r["x"] - 68, y - 14, 136, 32, f"{r['name']}\n**{r['value']}**", 9.5, INK, align="c", anchor="m", gap=.95, name="Price oval words")
    g.logo(1222, 148, 142, 78, c["company"][0], c["company"][1], pt=19, ms=44, stack=True)


make("chevron_deal_timeline", draw, [CONTENT, ALT, STRESS], os.path.dirname(os.path.abspath(__file__)), NOTES)
