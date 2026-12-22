"""Snake path: one thick line runs in from the left edge, winds down and up between tall cards and runs off the right edge.
The one idea: the line is the story, so odd cards hang from it at the top and even cards stand on it at the bottom, and each
number sits on the line where it crosses its card. Takes 3 to 6 cards, with an icon or a tick on each."""
import os
import sys
sys.path[:0] = [os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "..", "tool", "kits")]
from av_slides import *

CONTENT = {
    "title": "Repair Shops are Growing into a Business of Real Size",
    "tab_icon": "wrench", "no": 7, "report": "Industry Report  |  Month Year", "source": "",
    "cards": [
        {"icon": "arrows-climb", "text": "Homes now **fix more things** than they replace..."},
        {"icon": "leader", "text": "...so good shops **stay booked for weeks**..."},
        {"icon": "cycle", "text": "...and each bench earns **the same every month**..."},
        {"icon": "world", "text": "...with a **shop plan that travels** from town to town, and parts bought once for all of them..."},
        {"icon": "coin-rise", "text": "...so **new money now goes** to the shops that train their own staff"},
    ]}
ALT = {
    "title": "What We Expect From Night Rail Freight", "tab_icon": "train-front", "no": 21, "side": "l",
    "report": "Industry Report  |  Month Year", "source": "**Source:** Add source",
    "cards": [
        {"tick": "yes", "text": "**Night trains will carry more parcels next year,** because shops want their stock before they open, trucks are kept out of the centre after ten and the tracks stand empty until dawn"},
        {"tick": "yes", "text": "**Two of the six operators should merge,** since both run half full trains on the same line"},
        {"tick": "yes", "text": "**Volumes can reach 64 million parcels by 2031,** up from 37 million last year, if three more towns open a parcel hall next to the main station"},
        {"tick": "open", "text": "**Road firms may answer with lower prices** in the south, where the line is slow and a truck still reaches the shop an hour earlier"},
    ]}
STRESS = {
    "title": "Six Steps Take a Food Truck from One Street to a Chain of Kitchens", "tab_icon": "utensils", "no": 44, "side": "l",
    "report": "Industry Report  |  Month Year", "source": "**Source:** Add source\n**Note:** (1) Add how a plate is counted here",
    "cards": [
        {"tick": "yes", "text": "**Street trade proves the menu** before the owner signs a lease\nAim for 180 plates^(1)^ a day over ten weeks"},
        {"tick": "yes", "text": "**A shared kitchen comes second,** because cooking in one place lets three trucks sell the same menu, keeps the waste low and gives the owner time to plan the week ahead"},
        {"tick": "yes", "text": "**The first shop needs a busy lunch hour**\nA street with offices on both sides fills the tables twice before two in the afternoon"},
        {"tick": "yes", "text": "**Shops two to five share one manager** and one list of suppliers, which keeps prices steady and lets a new shop earn back its cost within ten months"},
        {"tick": "yes", "text": "**A bank loan is now possible** for owners who can show two full years of clean books"},
        {"tick": "open", "text": "**Rent is the main risk** because a good street gets costly once other kitchens have seen the queue"},
    ]}

NOTES = ("Cards: 3 to 6. Card words: up to 14 with an icon, up to 32 with a tick (about 26 at six cards). Give every card an icon, or every card a "
         "tick ('yes', or 'open' for a question). An even count ends the line at the foot. Page tab: side 'r' or 'l'.")

X0, X1, GAP, YT, YB, R, LW = 62, 1338, 41, 187.5, 580, 28, 6.3


def draw(s, c):
    g = Stage(s)
    cards = c["cards"]
    n = len(cards)
    ticks = "tick" in cards[0]
    w = (X1 - X0 - GAP * (n - 1)) / n
    pt = 13 if n < 6 else 12
    inner = w - (44 if n < 6 else 28)
    # the deepest even card sets where the line turns
    low = YB
    if ticks:
        low = max([574] + [312 + g.height(q["text"], pt, inner, 1.0, 5) + 48 for q in cards[1::2]])
    top2 = 227 if ticks else 206
    for k, q in enumerate(cards):
        x = X0 + k * (w + GAP)
        if k % 2 == 0:
            g.frame(x, 138, w, (395 if ticks else 398), r=33, corners="tl tr", fill=CARD, name=f"Card {k + 1}")
        else:
            g.frame(x, top2, w, low + 48 - top2, r=33, corners="bl br", fill=CARD, name=f"Card {k + 1}")
    # the running line
    pts, y = [(0, YT)], YT
    for k in range(n - 1):
        cx = X0 + (k + 1) * w + k * GAP + GAP / 2
        if k % 2 == 0:
            pts += arc(cx - R, YT + R, R, -90, 0, 12) + arc(cx + R, low - R, R, 180, 90, 12)
        else:
            pts += arc(cx - R, low - R, R, 90, 0, 12) + arc(cx + R, YT + R, R, 180, 270, 12)
    pts.append((1400, YT if n % 2 else low))
    shadow(g.poly(pts, close=False, line=NAVY, lw=LW, name="Running line"), 9, 8.5, 52, 17)
    for k, q in enumerate(cards):
        x = X0 + k * (w + GAP)
        cx, cy = x + w / 2, YT if k % 2 == 0 else low
        g.disc(cx, cy, 33.5, fill=WHITE, name="Number ring")
        g.disc(cx, cy, 26, fill=NAVY, name="Number disc")
        g.text(cx - 26, cy - 26, 52, 51, str(k + 1), 27, WHITE, True, "c", "m", name="Number")
        if ticks:
            ty = 236 if k % 2 == 0 else 312
            g.text(x + (w - inner) / 2, ty, inner, (240 if k % 2 == 0 else low - 40 - ty), q["text"], pt, INK, after=5, name="Card words")
            my = 501 if k % 2 == 0 else 267
            if q["tick"] == "yes":
                g.check(cx, my, 17, MID, 4.2)
            else:
                g.disc(cx, my, 17, fill=WHITE, name="Question disc")
                g.text(cx - 24, my - 42, 48, 58, "?", 38, "5E646C", True, "c", "m", name="Question", check=False)
        else:
            g.icon(q["icon"], cx - 48, 276, 96, ["93B8E6", "1B5AAA"], 2.1, 315)
            g.text(cx - (w - 50) / 2, 389, w - 50, 122, q["text"], 13.5, INK, align="c", name="Card words")
    page_tab(g, c, c["tab_icon"], c["no"], c.get("side", "r"))


make("snake_path", draw, [CONTENT, ALT, STRESS], os.path.dirname(os.path.abspath(__file__)), NOTES)
