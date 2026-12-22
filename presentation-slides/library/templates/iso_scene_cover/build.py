"""Globe scene cover. A page that fades from white to pale blue, with one drawn scene at the right: a globe whose upper edge carries a
row of things that stand for the subject, a slot in its side that takes a coin, a ladder, coins on the ground and a soft shade.
Firm name, a light title over two or three lines and the date stand at the left. "around": 3 to 8 names in reading order from
tree, trees, house, turbines, pylons, tank, plant, towers, crane, solar, mast, cargo. "view": (east, north) turns the globe."""
import os, sys
sys.path[:0] = [os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "..", "tool", "kits")]
from av_frames_world import *

CONTENT = {"firm": "Firm Name", "title": "How clean power\nreaches the village", "date": "Month Year", "view": (138, 24),
           "around": ["tree", "house", "trees", "turbines", "pylons", "tank", "plant"]}
ALT = {"firm": "Firm Name", "title": "Where new cities\nwill find their money", "date": "Month Year", "view": (-54, -10),
       "around": ["trees", "cargo", "crane", "towers", "solar", "mast"]}
STRESS = {"firm": "Longer Firm Name", "title": "How long term capital\nreaches regional power\nand transport networks", "date": "Report twelve, Month Year", "view": (-75, 12),
          "around": ["tree", "solar", "turbines", "house", "pylons", "towers", "trees", "tree"]}
NOTES = "Globe scene cover. around: 3 to 8 of tree, trees, house, turbines, pylons, tank, plant, towers, crane, solar, mast, cargo. Title 1 to 3 lines of up to 23 letters. view: the longitude and latitude in the middle of the globe."
GX, GY, GR = 8.82, 3.91, 1.80


def draw(s, c):
    n = mark(s)
    rect(s, 0, 0, 13.333, 7.5, fill=[(0, WHITE), (14, WHITE), (45, "E9F3FB"), (100, "C2DDF3")], ang=0, name="Page fade")
    soft(oval(s, GX - 2.15, GY + 1.10, 4.9, 1.05, fill="4C6E96", alpha=50, name="Ground shade"), 26)
    soft(oval(s, GX - 1.35, GY + 1.52, 2.7, .42, fill="17304F", alpha=60, name="Contact shade"), 9)
    k = min(1.0, 6.0 / (sum(WIDE[q] for q in c["around"]) + .05 * len(c["around"])))
    round_rim(s, GX, GY, GR, c["around"], k)
    globe(s, GX, GY, GR, *c["view"])
    # the slot and its coin, with a soft shade round the slot
    q = [(9.16, 3.66), (9.52, 3.60), (9.82, 3.44), (10.06, 3.20)]
    A = spline(q, 8)
    soft(poly(s, [(x - .10 if i == 0 else x + .06, y - .15) for i, (x, y) in enumerate(A)] + [(x + .10, y + .30) for x, y in reversed(A)], fill="06203C", alpha=62, name="Slot shade"), 9)
    poly(s, A + [(x + .01, y + .14 - .03 * i / len(A)) for i, (x, y) in reversed(list(enumerate(A)))], fill=[(0, shade(CORAL, .10)), (100, CORAL)], ang=0, name="Slot lip")
    poly(s, A + [(x, y - .055) for x, y in reversed(A)], fill="0A1626", name="Slot")
    big_coin(s, 9.80, 3.52, .27, .56, 62, .08)
    # ladder with its own soft shade
    soft(oval(s, 10.02, 6.30, .86, .34, fill="17304F", alpha=52, name="Ladder shade"), 6)
    ladder(s, 10.44, 6.50, 10.02, 4.02, .32, .38, 9)
    # coins on the ground
    I = World(s, 0, 0, 1.0)
    for x, y, m, r in ((9.13, 6.95, 5, .25), (11.36, 6.32, 7, .25), (11.86, 6.62, 3, .25)):
        soft(oval(s, x - .32, y - .12, .86, .34, fill="17304F", alpha=46, name="Coin shade"), 5)
        G = World(s, x, y, 1.0)
        G.coins(0, 0, 0, r, m, .088)
    soft(oval(s, 9.59, 6.98, .62, .20, fill="17304F", alpha=46, name="Coin shade"), 5)
    big_coin(s, 9.83, 6.74, .32, .60, -14, .10)
    grouped(s, n, "Globe scene")
    put(s, .37, .56, 4.6, .46, c["firm"], 26, "10141A", True, name="Firm name", anchor="m")
    k = c["title"].count("\n") + 1
    pt = 44 if max(width(t, 44) for t in c["title"].split("\n")) < 5.75 else 40
    h = k * pt * 1.2 / 72
    top = 3.89 - h / 2 if k < 3 else 3.72 - h / 2
    big_title(s, .34, top, 6.05, h + .03, c["title"], pt, "2B2F36", False, LIGHT, gap=1.0, anchor="m")
    put(s, .34, top + h + .44, 5.9, .5, c["date"], 28, MID, name="Date", font=LIGHT, anchor="m")


make("iso_scene_cover", draw, [CONTENT, ALT, STRESS], os.path.dirname(os.path.abspath(__file__)), NOTES)
