"""Three deal cases side by side: who was bought and by whom, the entry and exit numbers, and why it worked. The one idea: the same three steps head
every case, so the last row (how much the value grew) can be compared at once. Two looks: 'steps' with a dashed strip on top, or 'backed' with a middle line."""
import os
import sys
sys.path[:0] = [os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "..", "tool", "kits")]
from av_slides import *

D_ = lambda firm, by, ks, stats, pts: dict(firm=firm, by=by, ks=ks, stats=stats, points=pts)  # noqa: E731
CONTENT = {
    "title": "Three Camp Sites Show How a Plain Field Becomes a Place to Stay", "sub": "Each Owner Bought a Tired Site, Worked on It for More Than Five Years and Sold It to a Larger Group", "no": 15, "badge": "A", "tabs": [("Camp Sites", 0), ("Main Lessons", 1)], "source": "Source: Add source. Illustrative numbers",
    "steps": [("Buy", "A Tired Site Close to Water, With\nSpace for Twice as Many Guests"), ("Build", "Hot Showers, Cabins for the Cold\nMonths and a Shop That Sells\nFresh Bread"), ("A Site That Earns in Every Season", "")],
    "stats_head": "Key Numbers of the Site", "why_head": "What Made the Difference", "names": ["Date of Purchase", "Date of Sale", "Price Paid", "Price at Sale", "Growth in Value"],
    "cases": [D_("Lake Camp A", "Family One", (0, 6), ["Nov 16", "Mar 22", "Rs 48 Mn", "Rs 163 Mn", "3.4x"], ["Forty cabins with a stove now bring guests from October to March, when the field used to be empty", "The family cooks one dish each night and sells it from a window, which pays for two of the staff", "Dogs are welcome, and no other site at the lake allows them"]),
              D_("Pine Field", "North Camps", (4, 7), ["Feb 18", "Sep 23", "Rs 75 Mn", "Rs 150 Mn", "2.0x"], ["Moved the cars out to the road, so that children can play on all of the paths", "Makes its own power on the roof and charges electric cars at night for a small fee", "Schools book the whole site from Monday to Friday in May and June, before the families arrive"]),
              D_("Dune Park", "Group C", (11, 1), ["Jun 19", "Dec 24", "Rs 110 Mn", "Rs 286 Mn", "2.6x"], ["Planted eight thousand trees and bushes against the wind in the first winter after the purchase", "Raised the price only for the front row by the sea, and those forty places are still the first to go", "Rents out boats, bikes and surf boards from one small hut"])]}
ALT = dict(CONTENT, title="Three Food Brands Went From One Owner to Thousands", sub="Each of Them Sold Shares to the Public After More Than Five Years With a Fund", no=25, badge="C", tabs=[], look="backed", middle="More Than Five Years With One Owner", stats_head="Key Numbers of the Listing", names=["Date of Purchase", "Date of Listing", "Value at Purchase", "Value at Listing", "Growth in Value"],
           cases=[D_("Brand One", "Fund K", (2, 5), ["Mar 17", "Oct 22", "$310 Mn", "$1,240 Mn", "4.0x"], ["Moved out of the old plant and into one with two lines, so that the bread leaves the door four hours earlier each night", "**Dropped forty slow products in one year**, and hardly anyone asked for them again", "**Pays its drivers by the full truck** and not by the hour, which took a third of the trips off the road"]),
                  D_("Good Oats", "River Capital", (9, 8), ["Sep 13", "Jan 23", "$150 Mn", "$1,380 Mn", "9.2x"], ["Farmers get one price for five years, so **the plant does not run out of oats in a dry summer**", "**Cafes came first and shops came later**, because the people who make the coffee asked for the brand by name", "Milk and oats share **one cold store and one fleet of trucks**"]),
                  D_("Leaf Tea", "Fund K", (10, 5), ["Aug 15", "Apr 21", "$420 Mn", "$2,520 Mn", "6.0x"], ["Cold tea in small cans now brings more than half of the sales, and none of it existed in 2015", "Its own shops earn very little, but the queue outside is the best advert that the brand has", "**Two young drink brands came with the team that made them**, and the same team still runs both"])])
STRESS = dict(CONTENT, title="Two Cases with Six Rows and Long Words Test This Page", steps=[("Buy", "One Tired Site Close to Water, With Space for Twice as Many Guests and a Road That Stays Open in the Snow"), ("Sell", "A Sale to a Larger Group After More Than Five Years of Work on the Cabins, the Showers and the Shop")], names=CONTENT["names"][:4] + ["Number of Cabins and Tent Places at the Sale", "Growth in Value"],
              cases=[dict(q, firm=f, by=b, stats=q["stats"][:4] + [n, q["stats"][4]], points=p) for q, f, b, n, p in zip(CONTENT["cases"][:2], ("Lake Camp and Cabins A", "Pine Field Camp Site"), ("Family One and Partners", "North Camps Group"), ("46", "72"), (
                  ["Forty cabins with a stove now bring guests from October to March, when the field used to be empty and the gate stayed shut", "The family cooks one dish each night and sells it from a window, which pays for two of the staff and keeps the guests on the site", "Dogs are welcome on every path and in half of the cabins, and no other site at the lake allows them"],
                  ["Moved the cars out to the road, so that children can play on all of the paths and tents can stand where the cars used to be", "Makes its own power on the roof and charges electric cars at night for a small fee, so the site pays for no power in summer", "Schools book the whole site from Monday to Friday in May and June, before the families arrive for the long summer holidays"]))])

NOTES = ("cases: 2 or 3, each firm, by (the owner), stats (one value for each name, the last one is bold) and 3 points of up to 2 lines (3 lines at most once). names: 4 to 6 row names. steps: one per case, each (word, line); a step with no line is one wide lit block. "
         "look 'backed': no steps, and a middle line between the two logo rows.")


def frame_logo(g, x, y, w, h, t, k, book=False):
    """A logo in a thick pale grey frame, with a case mark at its right end."""
    g.rect(x + 2.7, y + 2.7, w - 5.4, h - 5.4, fill=WHITE, line="C6CBD1", lw=5.4 * 72 / K, name="Logo frame")
    g.logo(x + (70 if book else 14), y + 7, w - (140 if book else 28), h - 14, t, k, pt=17, ms=32, caps=False)
    if book:
        z = 43 if h < 65 else 46
        g.icon("case-file", x + w - 17 - z, y + h / 2 - z / 2, z, "14181D", 2.1, name="Case mark")


def draw(s, c):
    g = Stage(s)
    g.vivid = True
    page_bold(g, c, c["no"])
    n = len(c["cases"])
    backed = c.get("look") == "backed"
    X = ([(39, 462), (484, 908), (938, 1362)] if backed else [(39, 449), (496, 905), (952, 1361)]) if n == 3 else [(39, 678), (722, 1361)]
    if backed:
        fy, fh, y = (148, 264.5), 70, 345
        g.text(39, 230, 1322, 24, c["middle"], 14.5, "33383F", True, "c", "m", name="Middle line")
    else:
        fy, fh, y = (237, 307), 57.5, 376
        g.pill(33.5, 141.5, 1335, 86.5, r=9, line="2B3138", lw=1.3, dash="dash", name="Step strip")
        for i, ((a, b), (x, x1)) in enumerate(zip(c["steps"], X)):
            w = 87 if b else x1 - x
            g.frame(x, 148.5, w, 73, r=15, corners="tl tr", fill=[(0, "1D5288"), (100, NAVY)], ang=90, name="Step block")
            g.text(x + 3, 148.5, w - 6, 73, a, 15 if b else 14.5, WHITE, True, "c", "m", name="Step word")
            if b:
                g.text(x + 98, 148.5, x1 - x - 110, 73, b, 12.5, "33383F", True, anchor="m", gap=1.0, name="Step line")
            if i:
                cx = (X[i - 1][1] + x) / 2 - 3
                g.poly([(cx - 14, 149), (cx - 7, 149), (cx + 14, 185), (cx - 7, 221), (cx - 14, 221), (cx + 1, 185)], fill=HUE["teal"][2], name="Step chevron")
    m = len(c["names"])
    rh = (28.2 if backed else 26.7) if m <= 5 else 24.5
    for q, (x, x1) in zip(c["cases"], X):
        w = x1 - x
        frame_logo(g, x, fy[0], w, fh, q["firm"], q["ks"][0]); frame_logo(g, x, fy[1], w, fh, q["by"], q["ks"][1], True)
        soft_head(g, x, x1, y, y + 30, c["stats_head"], MID, 13.5)
        yy = y + 32.5
        for i, (a, b) in enumerate(zip(c["names"], q["stats"])):
            last = i == m - 1
            if (i % 2 == 0) == backed:
                g.rect(x, yy, w, rh, fill="EFF1F3", name="Number row")
            g.text(x + 8, yy, w * .6, rh, a, 12, "14181D" if last else "2B3138", last, anchor="m", name="Number name"); g.text(x + w * .5, yy, w * .5 - 8, rh, b, 12, "14181D" if last else "2B3138", last, "r", "m", name="Number")
            yy += rh
        g.line(x, yy, x1, yy, MID, 1.4, name="Number foot")
        soft_head(g, x, x1, yy + 11, yy + 40, c["why_head"], TEAL, 13.5)
        y0 = yy + 47
        t = "\n".join("- " + p for p in q["points"])
        for gp, af in ((1.05, 6), (1.0, 4), (.96, 2.5)):
            if y0 + g.height(t, 11.5, w - 6, gp, af, 18) <= 740:
                break
        g.text(x, y0, w - 2, 742 - y0, t, 11.5, "14181D", gap=gp, after=af, ind=18, mark_color=TEAL, name="Reasons")


make("buy_scale_exit_cards", draw, [CONTENT, ALT, STRESS], os.path.dirname(os.path.abspath(__file__)), NOTES)
