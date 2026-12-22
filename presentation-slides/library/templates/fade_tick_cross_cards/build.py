"""Fade cards with good and weak points: tall soft cards side by side, each with an icon in a ring, then what it does well and where it
falls short. One idea: the same two lists in every card, told apart by the mark, so the options can be read across.
Takes 3 to 5 cards, up to 4 good and 3 weak points each, a grey line of context on top and a dark closing bar."""
import os
import sys

sys.path[:0] = [os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "..", "tool", "kits")]
from av_models import *

CONTENT = {
    "title": "Four ways to open in a new town, and what each one gives and takes", "sub": "Good points stand above, weak points below", "no": 26, "source": "",
    "top": "No single way suits every town. A shop of our own keeps the full profit, a partner brings local contacts, and a short stay in a busy hall shows early on whether people will buy.",
    "cards": [(("store", "key-round"), "Own Shop", ["All of the profit stays with us from the first sale", "We choose the street, the staff and the look of the shop"], ["Each shop needs $180K before it opens, so we open six a year", "A weak street is our loss alone"]),
              (("handshake", "store"), "Partner Shop", ["The partner pays the fit out", "Opens in eight weeks"], ["We keep only 12% of the sales", "A partner can leave after three years and open a rival shop nearby", "Two rounds of staff training a year"]),
              (("shopping-bag", "badge-percent"), "Shop in a Store", ["Buyers walk past from day one (18K people a week)", "No rent is due in weeks with no sales", "The store lends tills, light and guards (about 30% of a usual fit out)", "It can close within a month if goods do not sell"], ["The store can move us to a quieter floor at any time"]),
              (("tent", "calendar"), "Market Stall", ["Costs under $4K a month", "Shows what people like to buy", "New goods can be tried on one weekend and dropped the next day"], ["Rain can empty a full weekend", "No room to keep stock", "A new permit is needed each month"])],
    "close": ("map-pin", "Start with a stall in each new town. Move into a store once sales pass $20K a month, and open a shop of our own only where the second year is still growing")}
ALT = dict(CONTENT, title="Three ways are enough for a smaller town", cards=CONTENT["cards"][1:], top="In a town of under 100K people, a shop of our own does not pay back. A partner, a store or a stall can each carry the goods with far less money.",
           close=("scale", "The store is the best first step for a small town, because it costs nothing in weeks with no sales"))
STRESS = dict(CONTENT, title="Five cards with many points still leave air above the closing bar",
              cards=[(i, h, g[:3], b[:2]) for i, h, g, b in CONTENT["cards"]] + [(("truck", "smartphone"), "Online Only", ["Opens in every town at once", "No rent and no shop staff", "Prices can change each day"], ["One order in five comes back", "Nobody can touch the goods before the order"])])
NOTES = "3 to 5 cards. Up to 4 good points and 3 weak points, about 10 lines of words in one card in all. The top line and the closing bar take up to two lines each."
TONES = [("A3DBD4", "EFF8F7"), ("F6E3BC", "FDF9F0"), ("BBCBEF", "F0F4FD"), ("C3C8D2", "F1F2F5"), ("A9BBD6", "EDF1F7")]      # one tone for each option


def draw(s, c):
    linepage(s, c, c["no"])
    box(s, 35, 149, 1327, 209, fill="DADDE1", name="Context bar")
    rich(s, 150, 149, 1212, 209, c["top"], 13.5, "1B2027", True, "c", "m", gap=.98, name="Context words")
    n = len(c["cards"])
    gap = 17
    w = (1327 - 35 - gap * (n - 1)) / n
    pt = 12 if n < 5 else 11
    for k, (icn, head, good, weak) in enumerate(c["cards"]):
        x0 = 35 + k * (w + gap)
        x1, m = x0 + w, x0 + w / 2
        top, foot = TONES[k]
        rbox(s, x0, 219, x1, 658, 14, fill=[(0, top), (100, foot)], ang=90, name="Option card")
        if k:
            ln(s, x0 - gap / 2, 219, x0 - gap / 2, 658, "D0D4D9", 1.25, name="Card divider")
        ring_icon(s, icn, m, 281, 36, "12284A", lw=1.5, weight=1.4)
        rich(s, x0 + 8, 330, x1 - 8, 361, head, 17 if n < 5 else 15.5, DARK, True, "c", "m", name="Option name")
        shadow(ln(s, x0 + 33, 377, x1 - 33, 377, "FFFFFF", 2.0, name="Head rule"), 2, 1.6, 90, 40)
        y = marked(s, x0 + 14, 394, w - 24, good, pt, "go", "16304F", step=7, gap=.93, name="Good point")
        y = marked(s, x0 + 14, y + 25, w - 24, weak, pt, "no", CORAL, step=7, gap=.93, name="Weak point")
        if y > 652:
            WARN.append(f"FIT card '{head}': the points run past the foot of the card")
    swoop(s, 671, 741, c["close"][1], c["close"][0], 14.5)


make("fade_tick_cross_cards", draw, [CONTENT, ALT, STRESS], os.path.dirname(os.path.abspath(__file__)), NOTES)
