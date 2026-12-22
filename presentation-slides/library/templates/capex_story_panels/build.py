"""Capex story panels: the numbers stand on the left in two dark headed blocks, and the reading of them runs down the right in steps.
The one idea: a thin wall with a pointer splits evidence from meaning, and the right side moves from share, to finding, to conclusion.
Takes 6 to 12 columns, 3 table lines, 3 pie slices and 2 to 3 conclusions."""
import os
import sys
sys.path[:0] = [os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "..", "tool", "kits")]
from av_slides import *

CONTENT = {
    "title": "Flood walls for the river towns need money that can wait thirty years", "sub": "Twelve towns have started to build, but one yearly budget after another is a slow and costly way to pay for a wall",
    "no": 16, "source": "Source: add source. Illustrative numbers",
    "head1": "Towns Spend Three Times What They Did in 2015", "chart_name": "Flood Works (Rs Bn)",
    "bars": [("2015", 24), ("2016", 26), ("2017", 31), ("2018", 30), ("2019", 34), ("2020", 41), ("2021", 40), ("2022", 47), ("2023", 55), ("2024", 58), ("2025", 66), ("2026", 72)],
    "goal": ("2030E", 101), "growth": "1.4x\ngrowth",
    "list_name": "Who Pays for the Works", "list": ["Loan Fund for Walls and Gates in Small Towns", "Fees on New Homes That Stand Behind a Wall", "Repair Budget of Each Town"],
    "head2": "Rs 180 Bn of Works are Drawn, Priced and Ready to Start", "table_name": "Flood Plan (2026 to 2030E)",
    "table": [("Total Cost", "Rs 180 Bn", "banknote"), ("Sites", "46 in all", "waypoints"), ("Builders", "Fixed Price", "hard-hat")],
    "pie_name": "Plan by Type", "pie": [("Walls", 52), ("Gates", 22), ("Pumps", 26)],
    "note": "Each builder also repairs its own wall for twenty years, so poor work costs the builder and not the town",
    "shares": [("National", 28), ("Towns", 54), ("Insurers", 18)],
    "finds": [("chart-no-axes-combined", "Towns pay more than half of the bill, although the walls also protect national roads and rail lines"),
              ("building-2", "Insurers joined in 2021, after two wet winters had cost them more than the fees of ten dry years")],
    "ends": [("hand-coins", "A wall stands for sixty years but is paid for in five. A thirty year loan would share the bill with the people who will live behind it"),
             ("network", "Land gains value on the day a wall is finished. A small fee on that gain could pay for one third of the next site"),
             ("recycle", "Pumps wear out after fifteen years and need a budget of their own. A town that forgets this saves a little each year, and then pays for it in the first large storm")],
    "bar_icon": "waypoints", "bar": "Nine of the sites can start this spring. The drawings are done, and only the loan is missing"}
ALT = dict(CONTENT, title="The rail plan needs steady funding for the next ten years", sub="Seven years of spending, the works that are ready and what both mean for a new investor", no=20,
           head1="Rail Spending has Doubled in Six Years", chart_name="Rail Spending (Rs Bn)", bars=[("FY19", 42), ("FY20", 45), ("FY21", 39), ("FY22", 58), ("FY23", 70), ("FY24", 84), ("FY25", 90)], goal=("FY30E", 162), growth="1.8x\ngrowth",
           list_name="Main Rail Works", list=["Freight Lines Between Ports and Plants", "New Stations in Twelve Cities", "Signals for All Main Lines"],
           head2="Rs 140 Bn of Rail Works are Ready to Start", table_name="Rail Works (FY26 to FY30E)", table=[("Total Cost", "Rs 140 Bn", "banknote"), ("Works", "About 60", "train-track"), ("Builders", "Part Paid in Rent", "hard-hat")],
           pie_name="Works by Use", pie=[("Freight", 45), ("Signals", 25), ("Stations", 30)], note="Station builders keep the shop rents for ten years, which lowers the price they ask for the works",
           shares=[("Central", 60), ("Regional", 25), ("Freight Firms", 15)], finds=[("train-front", "Freight has grown faster than passenger traffic in each of the last six years"), ("calendar-clock", "Projects take five years on average, and two of the five go to land and approvals")],
           ends=[("hand-coins", "Stations earn rent from the first year, so they suit investors who want steady income from a long lease"), ("shield-check", "Freight lines carry volume risk, so a minimum payment from the state is needed before private money comes in")],
           bar_icon="train-front", bar="Stations are the first place where a long term investor can take part")
STRESS = dict(CONTENT, title="Twelve tall columns and long words test how much this page can hold", head1="Towns Spend Twice What They Did in 2015",
              bars=[("2015", 52), ("2016", 48), ("2017", 55), ("2018", 61), ("2019", 64), ("2020", 61), ("2021", 72), ("2022", 79), ("2023", 88), ("2024", 97), ("2025", 99), ("2026", 104)], goal=("2030E", 125), growth="1.2x\ngrowth")

NOTES = ("Columns: 6 to 12 with one goal column. Pie: 3 slices that add up to 100. Shares: 2 or 3 parts that add up to 100. Table: 3 lines. Finds: 2, up to 110 letters. "
         "Ends: 2 or 3, up to 140 letters. List: 3 names of up to 48 letters.")


def pie3d(g, cx, cy, rx, ry, d, items, tones):
    """A flat drum cut into slices, clockwise from the top, with a shaded rim."""
    P = lambda a, y=0: (cx + rx * math.cos(math.radians(a)), cy + y + ry * math.sin(math.radians(a)))  # noqa: E731
    a = -90
    spans = []
    for (nm, v), (tone, ink) in zip(items, tones):
        spans.append((a, a + 3.6 * v, nm, v, tone, ink))
        a += 3.6 * v
    for a0, a1, nm, v, tone, ink in spans:                       # the rim shows only on the near side, 0 to 180 degrees
        lo, hi = max(a0, 0), min(a1, 180)
        if hi > lo:
            n = max(3, int((hi - lo) / 4))
            E = [lo + (hi - lo) * i / n for i in range(n + 1)]
            g.poly([P(q) for q in E] + [P(q, d) for q in reversed(E)], fill=[(0, shade(tone, .52)), (100, shade(tone, .22))], ang=0, name="Pie rim")
    for a0, a1, nm, v, tone, ink in spans:
        n = max(4, int((a1 - a0) / 4))
        E = [a0 + (a1 - a0) * i / n for i in range(n + 1)]
        g.poly([(cx, cy)] + [P(q) for q in E], fill=tone, line=WHITE, lw=1.1, name="Pie slice")
    for a0, a1, nm, v, tone, ink in spans:
        m = math.radians((a0 + a1) / 2)
        x, y = cx + rx * .58 * math.cos(m), cy + ry * .60 * math.sin(m)
        if v < 30 and math.sin(m) > .75:                          # a low slice at the front takes one line, in the middle of its room
            dy = ry * .55
            rim = rx * math.sqrt(1 - .55 ** 2)
            edge = [max(-rim, min(rim, rx * dy / (ry * math.tan(math.radians(a))) if 0 < a < 180 and a != 90 else (0 if a == 90 else math.copysign(rim, math.cos(math.radians(a)))))) for a in (a0, a1)]
            g.text(cx + sum(edge) / 2 - 47, cy + dy - 15, 92, 22, f"{nm} {v}%", 10.5, ink, align="c", anchor="m", name="Pie name")
            continue
        g.text(x - 46, y - (21 if a0 > 30 and a1 < 275 else 24), 92, 48, f"{nm}\n{v}%", 10.5, ink, align="c", anchor="m", gap=.86, name="Pie name")


def columns(g, c):
    B, (gn, gv) = c["bars"], c["goal"]
    base, x0, x1 = 360, 47, 534
    n = len(B)
    p = (437 - 53) / n if n < 11 else 33.6
    w = min(34, p * .66)
    u = (169 if B[-1][1] < .8 * gv else 158) / gv            # two columns of nearly one height leave less room for the ring
    g.line(x0, base + .5, x1, base + .5, "C9CDD2", 1.0, name="Chart floor")
    top = 0
    for i, (nm, v) in enumerate(B):
        x = (53 if n < 11 else 50) + i * p
        h = v * u
        top = base - h
        g.rect(x, top, w, h, fill=[(0, "6E9BD4"), (45, "A9C4E6"), (100, "E9F0F9")], ang=90, name="Year column")
        g.text(x - 12, base - h / 2 - 9 if h > 22 else base - h - 1, w + 24, 18, str(v), 11 if n < 11 else 10, "24405F", align="c", anchor="m", name="Column value")
        g.text(x - 10, 365, w + 20, 18, nm, 9.5, "5A6470", align="c", anchor="m", name="Year name", check=False)
    gx = 508
    g.rect(gx, base - gv * u, 22, gv * u, fill=[(0, "27313D"), (45, "7D838B"), (100, "E3E5E8")], ang=90, name="Goal column")
    g.text(gx - 14, base - gv * u - 19, 50, 18, str(gv), 11.5, "1C2530", True, align="c", anchor="m", name="Column value")
    g.text(gx - 14, 365, 50, 18, gn, 9.5, "5A6470", align="c", anchor="m", name="Year name", check=False)
    ax, ay, bx, by, r = 428, min(top - 5, 246), 499, base - gv * u - 1, 27
    mx, my = 465, max(162 + 9 + r, min((ay + by) / 2, top - 27))           # the ring keeps clear of the last column and of the head band
    g.poly([(ax, ay), (mx, my), (bx - 5, by + 5 * (my - by) / (bx - mx))], close=False, line="2B3A4C", lw=1.0, dash="sysDash", name="Growth line")
    g.tri(bx - 2, by + 1.5, 6, math.degrees(math.atan2(by - my, bx - mx)), "2B3A4C", name="Growth head")
    g.disc(mx, my, r, fill=WHITE, line="2B3A4C", lw=1.0, name="Growth ring")
    g.text(mx - 26, my - 19, 52, 37, c["growth"], 9.5, "1C2A3A", align="c", anchor="m", gap=.86, name="Growth words")


def draw(s, c):
    g = Stage(s)
    page_rule(g, c, c["no"])
    for q in ("pie", "shares"):
        if sum(v for _, v in c[q]) != 100:
            WARN.append(f"{q} adds up to {sum(v for _, v in c[q])}, not 100")
    bar_head(g, 55, 136, 767, 26, c["head1"], 13)
    g.text(66, 179, 360, 22, c["chart_name"], 13.5, "1B2430", True, anchor="m", name="Chart name")
    columns(g, c)
    dashes(g, 183, 374, 553, vert=True)
    g.text(578, 179, 244, 24, c["list_name"], 14.5, "1B2430", True, anchor="m", name="List name")
    for i, t in enumerate(c["list"]):
        y = (209, 268, 334)[i]
        g.text(580, y, 242, 42, "- " + t, 12, "2F3B49", anchor="m", mark="\u2022", ind=18, gap=.94, name="List words")
        if i:
            dashes(g, 580, 796, (259.5, 324)[i - 1])
    bar_head(g, 55, 400, 767, 26, c["head2"], 13)
    g.text(60, 438, 370, 24, c["table_name"], 13.5, "1B2430", True, "c", "m", name="Table name")
    for i, (a, b, ic) in enumerate(c["table"]):
        y, h = 470 + i * 56.5, 55
        g.poly([(227, y), (430, y), (430, y + h), (227, y + h), (243, y + h / 2)], fill=[(0, "A5BCDF"), (100, "DCE4F1")], ang=0, name="Table value cell")
        g.poly([(60, y), (235, y), (251, y + h / 2), (235, y + h), (60, y + h)], fill=[(0, "A3D9D2"), (60, "D3EEEA"), (100, "F6FBFB")], ang=0, name="Table name cell")
        ring(g, 90, y + h / 2, 22, ic)
        g.text(125, y, 112, h, a, 13, "1B2430", True, anchor="m", gap=.95, name="Table line")
        g.text(252, y, 172, h, b, 14, "22303F", align="c", anchor="m", name="Table value")
    flow_arrow(g, 438, 496, 612, 28, [(0, "C9DAF0", 20), (100, "8FB0DC")], 0, "Side arrow")
    g.text(545, 438, 196, 24, c["pie_name"], 13.5, "1B2430", True, "c", "m", name="Pie heading", check=False)
    pie3d(g, 650, 511, 92, 43, 22, c["pie"], [("8FB0DC", WHITE), ("26323F", WHITE), ("7F848B", WHITE)])
    g.text(504, 585, 296, 56, c["note"], 11.5, "2F3B49", align="c", anchor="m", gap=.95, name="Pie note")
    # the wall and its pointer
    g.line(839.5, 137, 839.5, 647, "5B6572", 1.2, name="Wall")
    chevron(g, 829, 535.5, 25, 45, "33445A", .46, "Wall pointer")
    # shares
    x, W = 861, 494
    for (nm, v), tone in zip(c["shares"], ("8FB0DC", "26323F", "7F848B")):
        w = W * v / 100
        g.rect(x, 137, w, 23, fill=tone, name="Share part")
        g.text(x, 137, w, 23, f"{v}%", 12.5, WHITE, align="c", anchor="m", name="Share value")
        x += w
    ws = [width(nm, 11.5) * K + 20 + 22 for nm, _ in c["shares"]]
    x = 1108 - sum(ws) / 2 + 11
    for (nm, v), tone, w in zip(c["shares"], ("8FB0DC", "26323F", "7F848B"), ws):
        g.rect(x, 175, 12, 12, fill=tone, name="Share key")
        g.text(x + 17, 171, w, 20, nm, 11.5, "3A4654", anchor="m", name="Share name", check=False)
        x += w
    g.pill(859, 205, 496, 144, r=4, fill=NAVY, name="Finding panel")
    for (ic, t), y in zip(c["finds"], (246, 308)):
        ring(g, 900, y, 23.5, ic, SKY, 1.25)
        g.text(939, y - 28, 402, 56, t, 12, WHITE, anchor="m", name="Finding")
    g.poly([(1085, 377), (1099, 377), (1106.5, 384.5), (1114, 377), (1128, 377), (1106.5, 398.5)], fill="44566E", name="Down pointer")
    E = c["ends"]
    k = len(E)
    h = (226 - 10 * (k - 1)) / k if k == 3 else 86
    y0 = 419 if k == 3 else 440
    for i, (ic, t) in enumerate(E):
        y = y0 + i * (h + (10 if k == 3 else 24))
        g.rect(857, y, 499, h, fill=[(0, "B9CCE8"), (55, "D8E3F2"), (100, "F1F5FA")], ang=0, name="Conclusion card")
        ring(g, 900, y + h / 2, 23.5, ic)
        g.text(946, y + 2, 402, h - 4, t, 12, "26323F", anchor="m", gap=.98, name="Conclusion")
    closing_bar(g, c["bar"], c["bar_icon"])


make("capex_story_panels", draw, [CONTENT, ALT, STRESS], os.path.dirname(os.path.abspath(__file__)), NOTES)
