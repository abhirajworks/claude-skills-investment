"""Party flow with deal tables: four glowing party boxes joined by fading arrows show who pays whom, and two deal tables below prove that it
happens. The one idea: the drawing explains the structure and the tables show it in use, with a dashed name box beside each table."""
import os
import sys
sys.path[:0] = [os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "..", "tool", "kits")]
from av_slides import *

CONTENT = {
    "title": "School Buses (3/3) | How Electric Buses Get Paid For", "sub": "Towns no longer buy the buses. A pool owns them^(1)^, and each school pays for the distance it uses", "no": 12,
    "source": "Source: add source | (1) A pool is a small company that owns buses (2) Value of the pool on the day after the money came in", "report": "Town Transport | The Quiet Bus",
    "top": ("Schools", "Pay for Each\nKilometre", "school+bus"), "left": ("Lenders", "Town Banks,\nGreen Funds", "hand-hold"), "mid": ("Bus Pool", "Owns the\nBuses", "bus+settings"), "right": ("Bus Makers", "Build and\nRepair Buses", "factory+wrench"),
    "up": ("Shares (three schools hold some)", "Fee per kilometre"), "in": ("Loan against the buses", "Monthly payments"), "out": ("Price of the bus", "New buses and batteries", "Money for shares (one maker)"),
    "tables": [{"name": "Loans against\nthe buses", "icon": "hand-hold", "cols": [("Date", 78, "l"), ("Borrower", 105, "l"), ("Loan ($m)", 130, "c"), ("Lender(s)", 240, "l"), ("What It Paid For", 567, "l")],
                "rows": [("Jul 2025", "Pool A", "14", "Bank A", "Ninety buses, and the cables to charge them behind the sports hall"), ("Jan 2025", "Pool B", "31", "Bank B, Fund C", "Two hundred buses for four towns that share one garage"),
                         ("Sep 2024", "Pool C", "8", "Bank A", "Buses that serve schools by day and the theatre at night"), ("May 2024", "Pool D", "19", "Bank D", "The first loan that is paid back with the fuel money saved"), ("Dec 2023", "Pool A", "6", "Bank A", "A trial with forty buses over one full winter")]},
               {"name": "New\nshares", "icon": "scale", "cols": [("Date", 78, "l"), ("Company", 109, "l"), ("Raised ($m)", 117, "c"), ("Value^(2)^ ($m)", 134, "c"), ("Investor(s)", 203, "l"), ("What It Paid For", 479, "l")],
                "rows": [("Sep 2025", "Pool B", "22", "96", "Fund A", "A second garage on the north side of the river"), ("Apr 2025", "Pool A", "35", "140", "Fund B, Fund C", "Buses in five more towns before the autumn term"),
                         ("Dec 2024", "Pool C", "9", "31", "Fund D, Fund E", "New buses in place of the oldest diesel ones"), ("Aug 2024", "Pool A", "12", "68", "Fund F", "Batteries that sell power to the grid in the holidays"),
                         ("Mar 2024", "Pool D", "5", "18", "Fund G", "A small pool run by the parents of three village schools"), ("Oct 2022", "Pool A", "4", "15", "Fund H", "The first money in, from a group of local shop owners")]}]}
ALT = dict(CONTENT, title="Rooftop Power (2/2) | How the Money Moves Between Four Parties", sub="One vehicle owns the panels, so the factory pays only for the power it uses^(1)^", report="Clean Power | Panels on Every Roof",
           source="Source: add source | (1) The vehicle owns the panels for twenty years (2) Value after the new money came in",
           top=("Factories", "Buy the Power", "factory+zap"), left=("Lenders", "Banks, State\nFunds", "landmark+coins"), mid=("Vehicle", "Owns the\nPanels", "sun+settings"), right=("Builders", "Fit and Repair\nthe Panels", "hard-hat+wrench"),
           up=("Power from the panels", "Power payments and roof rights (no rent)"), **{"in": ("Loan backed by contracts", "Loan payments")}, out=("Cash", "Panels, fitted and tested", "Repair work for twenty years"),
           tables=[dict(CONTENT["tables"][0], name="Loans backed\nby contracts", icon="file-text+coins", rows=[("Mar 2025", "Vehicle A", "75", "Lender A", "Used to fit panels on forty roofs in two regions"), ("Dec 2024", "Vehicle B", "120", "Lender B", "Pays for panels and batteries at large plants"), ("Jul 2024", "Vehicle A", "45", "Lender C, Lender D", "Backed by twenty year contracts with nine factories"), ("Feb 2024", "Vehicle C", "60", "Lender A", "Used to buy a group of roofs that were already fitted")]),
                   dict(CONTENT["tables"][1], icon="users-round+coins", rows=[("Aug 2025", "Vehicle B", "140", "610", "Fund A", "Pays for the next 200 roofs"), ("May 2025", "Vehicle A", "95", "420", "Fund B, Fund C", "Raised after a contract with a cement group"), ("Nov 2024", "Vehicle C", "50", "190", "Fund D", "Pays for a move into two new regions"), ("Jan 2024", "Vehicle A", "35", "110", "Fund E", "First outside money in the vehicle")])])
STRESS = dict(CONTENT, title="Six rows in both tables and long party names test the room on this page", top=("Village Schools", "Pay for Each\nKilometre", "school+bus"), left=("Regional Lenders", "Town Banks,\nGreen Funds", "hand-hold"), mid=("Shared Bus Pool", "Owns the\nBuses", "bus+settings"), right=("Local Bus Makers", "Build and\nRepair Buses", "factory+wrench"), tables=[dict(CONTENT["tables"][0], rows=CONTENT["tables"][0]["rows"] + [("Mar 2023", "Pool E", "3", "Bank E", "Twelve small buses for the hill villages, with chains for the snow")]), CONTENT["tables"][1]])

NOTES = ("Parties: top, left, mid and right, each with a name, up to 2 short lines and an icon. Arrows: up (paid up, paid down), in (over, under), out (over, under, under). "
         "Tables: 2, with 3 to 6 rows each and up to 11 or 12 rows together. Column widths add up to 1120 page points. Remarks up to 85 letters.")

BOX = [(0, "0B2A5C"), (45, "2A62AE"), (100, "7DB2EE")]


def party(g, x, y, q):
    g.pill(x, y, 241, 87, r=6, fill=BOX, ang=28, name="Party box")
    g.icon(q[2], x + 11, y + 11, 65, WHITE, 1.35)
    g.text(x + 87, y + 3, 152, 81, f"**{q[0]}**\n{q[1]}", 13, WHITE, anchor="m", gap=.9, name="Party words")


def flow(g, x0, x1, y):
    """A line that comes out of nothing and ends in a solid head at x1."""
    d = 1 if x1 > x0 else -1
    a, b = min(x0, x1 - 8 * d), max(x0, x1 - 8 * d)
    st = [(0, "7DA2D8", 0), (100, "163C78")]
    g.rect(a, y - 1, b - a, 2, fill=st if d > 0 else [(0, "163C78"), (100, "7DA2D8", 0)], ang=0, name="Flow line")
    g.tri(x1 - 5 * d, y, 7, 0 if d > 0 else 180, "163C78", "Flow head")


def draw(s, c):
    g = Stage(s)
    page_glow(g, c, c["no"])
    party(g, 580, 138, c["top"]); party(g, 39, 263, c["left"]); party(g, 580, 263, c["mid"]); party(g, 1122, 263, c["right"])
    for x, up in ((668.5, True), (731.5, False)):
        g.rect(x - 2, 239 if up else 234, 4, 14, fill=[(0, "8E9CC8"), (100, "C9D3EA", 0)] if up else [(0, "C9D3EA", 0), (100, "8E9CC8")], ang=90, name="Lift line")
        g.tri(x, 238 if up else 251, 7.5, 270 if up else 90, "7F90C0", "Lift head")
    lit = TEAL
    g.text(400, 234, 258, 20, c["up"][0], 11.5, lit, align="r", anchor="m", name="Flow words")
    g.text(744, 234, 420, 20, c["up"][1], 11.5, lit, anchor="m", name="Flow words")
    flow(g, 291, 574, 277.5); flow(g, 574, 291, 324)
    g.text(300, 281, 287, 20, c["in"][0], 11.5, lit, align="c", anchor="m", name="Flow words")
    g.text(300, 328, 287, 20, c["in"][1], 11.5, lit, align="c", anchor="m", name="Flow words")
    flow(g, 827, 1111, 273); flow(g, 1117, 827, 298.5); flow(g, 1117, 827, 326.5)
    for y, t in zip((275.5, 301, 329), c["out"]):
        g.text(815, y, 286, 20, t, 11.5, lit, align="c", anchor="m", name="Flow words")
    dashes(g, 39, 1363, 361, "56616F", .9)
    T = c["tables"]
    rows = [len(t["rows"]) for t in T]
    hd = 27
    st = (702 - 375 - 13 - 2 * hd) / sum(rows)
    st = min(st, 29)
    y = 375
    for t in T:
        n = len(t["rows"])
        h = hd + n * st
        g.rect(39.5, y + 1.5, 195, h - 2, fill=WHITE, line="4A6FC0", lw=1.1, dash="dash", name="Name frame")
        nl = t["name"].count("\n") + 1
        z = min(66, h - 30 - nl * 22)
        blk = z + 12 + nl * 22
        yy = y + (h - blk) / 2
        g.icon(t["icon"], 137 - z / 2, yy, z, [NAVY, MID], 1.35, 45)
        g.text(44, yy + z + 10, 186, nl * 22 + 4, t["name"], 13.5, TEAL, True, "c", gap=.95, name="Table name")
        x = 242
        for k, (hx, w, al) in enumerate(t["cols"]):
            glow_head(g, x, y, w - 1.5 if k < len(t["cols"]) - 1 else w, hd)
            g.text(x + (4.5 if al == "l" else 0), y, w - 6, hd, hx, 11.5, WHITE, True, al, "m", name="Table head words")
            for i, r in enumerate(t["rows"]):
                if k == 0:
                    g.rect(242, y + hd + i * st, 1120, st, fill="E3EDF9" if i % 2 else WHITE, name="Table row")
                    g.line(242, y + hd + (i + 1) * st, 1362, y + hd + (i + 1) * st, "9AA3AE" if i < n - 1 else "7C8794", .7, dash="sysDash" if i < n - 1 else None, name="Row rule")
            x += w
        x = 242
        for k, (hx, w, al) in enumerate(t["cols"]):
            for i, r in enumerate(t["rows"]):
                g.text(x + (5 if al == "l" else 0), y + hd + i * st, w - 7, st, r[k], 10, "2A3038", align=al, anchor="m", name="Table words")
            x += w
        y += h + 13


make("party_flow_deal_tables", draw, [CONTENT, ALT, STRESS], os.path.dirname(os.path.abspath(__file__)), NOTES)
