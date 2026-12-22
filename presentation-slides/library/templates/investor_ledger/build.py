"""Investor ledger: who invests in the sector, how large they are, what they look for, and which deals they did. The one idea: grey columns run down
the page behind the size, the date and the field, so the eye can compare one thing across all investors; a small badge marks our own clients."""
import os
import sys
sys.path[:0] = [os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "..", "tool", "kits")]
from av_slides import *

I_ = lambda firm, size, looks, *deals: dict(firm=firm, size=size, looks=looks, deals=list(deals))  # noqa: E731
CONTENT = {
    "title": "Food Halls Give Small Street Kitchens a Roof and a Steady Crowd", "sub": "Each Hall Draws a Different Guest, So One Dish Can Sell Out Here and Fail Next Door", "no": 9, "source": "Source: Add source",
    "heads": ["Food Hall", "Guests\n(a Day)", "Who Comes and Why", "Since", "Kitchen", "On the Menu"], "badge_name": "Our Client",
    "rows": [I_("Hall One", "3,400", "Office workers at noon, who want a warm meal in less than ten minutes and still like to sit down for it", ("Mar 23", "Stall A", "Noodles and\nDumplings", 0), ("Sep 24", "Green Bowl", "Salads", 1)),
             I_("Harbour Hall", "9,100", "Families at the weekend, and passengers from the ships in summer. The long tables by the window go first, and most guests stay for an hour", ("Jun 22", "Fish Corner", "Grilled Fish,\nFish Soup", 1), ("Nov 23", "Stall D", "Pancakes and\nIce Cream", 0)),
             I_("North Gate", "2,700", "Students who share one large plate between two of them", ("Oct 24", "Stall E", "Warm Flat Bread", 0)), I_("Hall Four", "1,200", "Shoppers with children. Half of all sales are drinks and cakes", ("Feb 21", "Stall F", "Waffles (Sweet and\nSalty)", 0)),
             I_("Oak Market", "4,800", "Older guests in the morning, who buy bread, cheese and flowers and drink a coffee before they go home", ("Aug 22", "Bean House", "Coffee Bar", 1)), I_("Hall Six", "6,500", "Evenings with music from Thursday to Saturday\nGuests stay late and share many small plates", ("May 24", "Stall H", "Small Plates\nand Wine", 0)),
             I_("River Hall", "5,300", "Cooks test a new dish here for three months before they open a place of their own (two did so last year)", ("Jan 20", "Test Table", "New Kitchens\n(Four a Year)", 1))]}
ALT = dict(CONTENT, title="Food Groups are Buying Small Brands to Reach Young Families", sub="Five Groups Did Eight Deals in Three Years, From Baby Food to Goat Cheese", no=10, heads=["Buyer", "Sales\n(EUR Bn)", "What They Look For", "Date", "Brand", "Type of Food"],
           rows=[I_("Group A", "12.0", "Brands with sales above EUR 20 Mn in at least three countries", ("Jun 23", "Brand K", "Baby Food", 0), ("Jan 24", "Brand L", "Fruit Snacks", 1)), I_("Group B", "6.8", "Drinks without sugar, and cold coffee in small cans", ("Apr 24", "Brand M", "Cold Coffee", 0)),
                 I_("Family Foods", "2.1", "Bread and cakes that its own plants can make", ("Sep 22", "Brand N", "Bread", 0), ("Nov 23", "Brand O", "Frozen Cakes", 0)), I_("Group D", "18.5", "Large brands in a new field, even when the margin is still low", ("Feb 25", "Brand P", "Plant Based\nMeals", 1)),
                 I_("Dairy Union", "3.9", "Cheese and yoghurt makers with their own farms", ("May 22", "Brand Q", "Yoghurt", 0), ("Jul 24", "Brand R", "Goat Cheese", 1))])
STRESS = dict(CONTENT, title="Nine Halls with Eleven Kitchens Test the Height of This Ledger", rows=CONTENT["rows"] + [I_("West Hall", "900", "Neighbours who eat here twice a week and know the cooks by name", ("Jun 23", "Stall K", "Rice and Curry", 0)), I_("Station Hall", "12,600", "Travellers with ten minutes and one free hand", ("Oct 23", "Quick Roll", "Filled Rolls", 1))])

NOTES = "rows: 5 to 9 investors with 7 to 11 deals in all; each firm, size, looks (up to 150 letters), deals (date, firm, field, 1 for our client). heads: six column heads. Names go through logo(), so a real logo appears when the deck has one."


def draw(s, c):
    g = Stage(s)
    g.vivid = True
    page_bold(g, c, c["no"])
    X = [38, 223, 330, 827, 936, 1156, 1361]
    y0, yh, y1 = 148, 192, 735
    for a, b in ((X[1], X[2]), (X[3], X[4]), (X[5], X[6])):
        g.rect(a, y0, b - a, y1 - y0, fill="F0F2F4", name="Column band")
    for k, t in enumerate(c["heads"]):
        mid = k in (1, 2, 3)
        g.text(X[k] + (2 if mid else 8), y0 + 3.5, X[k + 1] - X[k] - (4 if mid else 10), yh - y0 - 5, t, 12, "22282F", True, "c" if mid else "l", "b", gap=.95, name="Column head")
    n = sum(len(r["deals"]) for r in c["rows"])
    st = (y1 - yh) / n
    y, k = yh, 0
    small = st < 52
    for i, r in enumerate(c["rows"]):
        h = st * len(r["deals"])
        if i:
            g.line(38, y, 1361, y, "D3D7DC", .9, name="Row rule")
        g.logo(41, y + h / 2 - 20, 176, 40, r["firm"], i * 5 + 1, align="l", pt=15 if len(r["firm"]) < 11 else 14, ms=30 if not small else 26, caps=i % 3 == 0)
        g.text(X[1], y, X[2] - X[1], h, r["size"], 12, "2B3138", align="c", anchor="m", name="Size")
        g.text(X[2] + 7, y, X[3] - X[2] - 14, h, r["looks"], 12 if not small else 11.5, "2B3138", anchor="m", gap=1.05 if not small else .97, name="What they look for")
        for j, (d, f, t, own) in enumerate(r["deals"]):
            yy = y + j * st
            if j:
                g.line(X[3], yy, 1361, yy, "D3D7DC", .9, name="Deal rule")
            g.text(X[3], yy, X[4] - X[3], st, d, 12, "2B3138", align="c", anchor="m", name="Deal date")
            w = g.logo(X[4] + 11, yy + st / 2 - 17, 178, 34, f, k * 7 + 2, align="l", pt=14, ms=26 if not small else 22, caps=False)
            if own:
                badge(g, X[4] + 11 + min(w or 130, 178) + 14, yy + st / 2 - 9)
            g.text(X[5] + 7, yy, X[6] - X[5] - 10, st, t, 12 if not small else 11.5, "2B3138", anchor="m", gap=1.05 if not small else .95, name="Field")
            k += 1
        y += h
    for yy in (y0, yh, y1):
        g.line(38, yy, 1361, yy, MID, 1.5, name="Table rule")
    if any(d[3] for r in c["rows"] for d in r["deals"]):
        w = width(c["badge_name"], 12) * K + 6
        badge(g, 1361 - w - 16, 761)
        g.text(1361 - w, 750, w + 2, 22, c["badge_name"], 12, "14181D", anchor="m", name="Badge name")


def badge(g, cx, cy):
    g.disc(cx, cy, 11, fill=[(0, "3F7FC4"), (60, "1C4A80"), (100, NAVY)], ang=70, name="Client badge")
    g.icon("check", cx - 7, cy - 6.6, 14, WHITE, 2.0, name="Client badge mark")


make("investor_ledger", draw, [CONTENT, ALT, STRESS], os.path.dirname(os.path.abspath(__file__)), NOTES)
