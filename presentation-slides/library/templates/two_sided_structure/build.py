"""Two sided structure: the vehicle in the middle, the parties on both sides, and what each one gives or gets written on the link itself.
One idea: each flow has its own small tab with an icon that sits on the line, so no legend is needed. The holding chain runs down
from the vehicle to the assets, with the asset rules at the side. Takes 2 to 4 operating companies, 4 to 7 asset icons, 1 to 3 rules."""
import os
import sys

sys.path[:0] = [os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "..", "tool", "kits")]
from av_models import *

CONTENT = {
    "title": "How an airline turns its planes into cash and keeps flying them", "sub": "The planes move into a lease fund, and the lenders are paid from the rent", "no": 57,
    "source": "Source: Draft fund rules, lease contracts", "hub": "Plane Lease\nFund", "hold": "Group Co", "under_hub": "Owns every share in the group,\nloans stay below 60% of value", "cos": ["Plane 1", "Plane 2", "Plane 3"],
    "seller": ("plane", "Airline"), "holders": (("landmark", "banknote"), "Lenders"), "manager": (("route", "chart-pie"), "Fleet\nPlanner"), "trustee": (("shield-check", "key-round"), "Security\nAgent"), "operator": (("wrench", "badge-check"), "Repair\nPartner"),
    "top": ("receipt", "Cash and Notes"), "sell": (("plane-takeoff", "refresh-cw"), "Sale of Planes"), "invest": (("banknote", "calendar"), "Money Lent"), "manage": (("calendar-days", "users-round"), "Finds the Next Airline"), "guard": (("lock", "file-text"), "Holds the Papers"), "run": (("clipboard-list", "wrench"), "Checks and\nRepairs"),
    "rules": ("Fund Rules", ["At least 75% of the money goes into **planes that are under eight years old**", "One airline may rent no more than 30% of the fleet **(15% for a new airline),** counted by the price paid for each plane"]),
    "assets": ["plane", "helicopter", "cog", "fuel", "warehouse", "forklift"], "assets_name": "Planes, Engines and\nGround Equipment"}
ALT = dict(CONTENT, title="Two planes and four asset types keep the same frame", cos=["Plane 1", "Plane 2"], assets=["plane", "helicopter", "cog", "fuel"], rules=("Fund Rules", CONTENT["rules"][1][:1] + ["One airline may rent no more than 30% of the fleet"]))
STRESS = dict(CONTENT, title="The longest names still sit inside their boxes and tabs", seller=("plane", "National\nAirline Group"), holders=("landmark", "Banks and\nOther Lenders"), hub="Regional\nPlane Fund", cos=["Plane 1", "Plane 2", "Plane 3", "Plane 4"],
              assets=["plane", "helicopter", "cog", "fuel", "warehouse", "forklift", "truck"], manage=("calendar-days", "Finds and Checks Airlines"), top=("receipt", "New Cash and Notes"), sell=("plane-takeoff", "Sale of Planes and\nSpare Engines"))
NOTES = "Five parties, six flow tabs. 2 to 4 operating companies, 4 to 7 asset icons, 1 to 3 rules. Party names up to two lines of 13 letters. Tabs up to 26 letters on one line or two lines of 18."
LINE = "3A414A"


def draw(s, c):
    linepage(s, c, c["no"])
    X = 700

    def party(x0, y0, item):
        x1, y1 = x0 + 201, y0 + 61
        rbox(s, x0, y0, x1, y1, 9, fill=[(0, "97B0DF"), (45, "BFCEEC"), (100, "E6ECF8")], ang=0, name="Party box")
        k = max(width(q, 14.5, True) for q in item[1].split("\n")) * 105
        a = x0 + (201 - (47 + 9 + k)) / 2
        ring_icon(s, item[0], a + 23.5, y0 + 30.5, 23.5, "12284A", lw=1.4, weight=1.15)
        rich(s, a + 53, y0, a + 59 + k, y1, item[1], 14.5, DARK, True, "c", "m", gap=.9, name="Party name")

    def tab(cx, y0, y1, item, side=17):
        """A tab that fades down to the line at y1, with its icon on the line."""
        k = max(width(q, 12, True) for q in item[1].split("\n")) * 105
        w = max(166, k + 2 * side)
        if w > 248:
            WARN.append(f"FIT tab '{item[1]}': wider than the gap between the boxes, break it in two lines")
        two = "\n" in item[1]
        pol(s, corner(cx - w / 2, y0, cx + w / 2, y1, 14, "tl tr"), fill=[(0, "94D6CD"), (35, "B9E4DE"), (100, "F2FAF9")], ang=90, name="Flow tab")
        rich(s, cx - w / 2 + 4, y0 + (4 if not two else 5), cx + w / 2 - 4, y0 + (27 if not two else 44), item[1], 12, "242B34", True, "c", "m", gap=.95, name="Flow name")
        return lambda: ring_icon(s, item[0], cx, y1, 23.5, "12284A", fill=WHITE, lw=1.4, weight=1.15, gap=5)

    go = lambda cx, cy, a: chevron(s, cx, cy, 15, 17, a, "A3A8AE", .55)  # noqa: E731
    party(140, 166, c["seller"])
    party(1055, 166, c["holders"])
    party(140, 361, c["manager"])
    party(1055, 361, c["trustee"])
    party(1055, 560, c["operator"])
    late = [tab(X, 139, 202, c["top"]), tab(480, 229 - (17 if "\n" in c["sell"][1] else 0), 291, c["sell"]), tab(934, 229, 291, c["invest"]), tab(480, 331, 392, c["manage"]), tab(912, 331, 392, c["guard"]), tab(964, 506, 590, c["run"])]
    a = ln(s, 350, 202, 1047, 202, LINE, 1, name="Units link")
    head_end(head_end(a, at="head"))
    path(s, [(236, 239), (236, 291), (1164, 291), (1164, 239)], LINE, 1, name="Money link")
    head_end(ln(s, X, 233, X, 341, LINE, 1, name="Fund link"))
    head_end(ln(s, 346, 392, 616, 392, LINE, 1, name="Manager link"))
    head_end(ln(s, 1050, 392, 780, 392, LINE, 1, name="Trustee link"))
    head_end(ln(s, 1050, 590, 868, 590, LINE, 1, name="Property manager link"))
    for f in late:
        f()
    for q in ((477, 202, 180), (932, 202, 0), (560, 291, 0), (849, 291, 180), (358, 392, 0), (1013, 392, 180), (X, 261, 270)):
        go(*q)
    rbox(s, 632, 351, 768, 437, 13, fill=WHITE, line="7CC7BE", lw=1.5, name="Fund rim")
    rbox(s, 637.5, 356.5, 762.5, 431.5, 10, fill=[(0, "123A66"), (100, "061A30")], ang=60, name="Fund box")
    rich(s, 640, 357, 760, 431, c["hub"], 15, WHITE, True, "c", "m", gap=.95, name="Fund name")
    head_end(ln(s, X, 438, X, 488, LINE, 1, name="Holding link"))
    go(X, 460, 90)
    rich(s, 432, 443, 684, 480, c["under_hub"], 12, "2B323B", True, "r", gap=.98, name="Holding note")
    rbox(s, 637, 490, 763, 525, 6, fill=[(0, "3E648C"), (100, "5580AE")], ang=0, name="HoldCo box")
    rich(s, 637, 490, 763, 525, c["hold"], 15.5, WHITE, True, "c", "m", name="HoldCo name")
    n = len(c["cos"])
    a, b = (545, 853) if n < 4 else (536, 862)
    cw = (b - a - 10 - 12 * (n - 1)) / n
    xs = [a + 5 + cw / 2 + k * (cw + 12) for k in range(n)]
    ln(s, X, 525, X, 541, LINE, 1, name="Company link")
    ln(s, xs[0], 541, xs[-1], 541, LINE, 1, name="Company link")
    rbox(s, a, 567, b, 623, 8, fill=WHITE, line="7CC7BE", lw=1.5, name="Company frame")
    for x, q in zip(xs, c["cos"]):
        head_end(ln(s, x, 541, x, 562, LINE, 1, name="Company link"))
        rbox(s, x - cw / 2, 572.5, x + cw / 2, 617.5, 6, fill=[(0, "CDEBE7"), (100, "E4F4F2")], ang=90, name="Company box")
        rich(s, x - cw / 2, 572, x + cw / 2, 618, q, 15.5 if n < 4 else 12.5, DARK, True, "c", "m", name="Company name")
    path(s, [(429, 646), (627, 646), (627, 628)], LINE, 1, name="Rules link")
    head_end(ln(s, X, 628, X, 666, LINE, 1, name="Asset link"))
    # the rules at the side
    box(s, 140, 503, 429, 539, fill="1F2A38", name="Rules head")
    rich(s, 150, 503, 425, 539, c["rules"][0], 15.5, WHITE, True, anchor="m", name="Rules head text")
    box(s, 140, 539, 429, 741, fill=[(0, "BDC8D8"), (100, "EEF1F5")], ang=0, name="Rules panel")
    foot = marked(s, 153, 553, 266, c["rules"][1], 12.5, "tri", "1F2A38", step=14, gap=.96, off=24, name="Rule words")
    if foot > 738:
        WARN.append("FIT rules: the words run past the panel")
    # the assets at the foot
    box(s, 472, 673, 928, 740, fill=[(0, "94D6CD"), (45, "C0E6E1"), (100, "F0F9F8")], ang=0, name="Asset strip")
    k = len(c["assets"])
    for i, q in enumerate(c["assets"]):
        ic(s, q, 520 + (880 - 520) * i / (k - 1), 706.5, 41, "101820", 1.5)
    rich(s, 945, 673, 1180, 740, c["assets_name"], 15.5, DARK, True, "c", "m", gap=.95, name="Asset strip name")


make("two_sided_structure", draw, [CONTENT, ALT, STRESS], os.path.dirname(os.path.abspath(__file__)), NOTES)
