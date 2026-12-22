"""Line drawing section page. An off white page with one large name line at the left, and an architect's sketch at the right: a curved
deck in fine strips that sweeps up from the foot, sharp upright planes in pale washes, many thin construction lines and one accent
line that runs along the deck. A white foot strip with a raised tab closes the page. "drawing": "peaks" (glass sails) or "bridge"
(two masts with cables)."""
import os, sys
sys.path[:0] = [os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "..", "tool", "kits")]
from av_frames_sketch import *

CONTENT = {"title": "Drawn to Last", "sub": "", "drawing": "peaks", "accent": "coral"}
ALT = {"title": "Building Bridges", "sub": "How new capital reaches smaller cities", "drawing": "bridge", "accent": "blue"}
STRESS = {"title": "What Sets the Best\nOperators Apart", "sub": "Six habits that hold across regions, sizes\nand sectors, and what they are worth", "drawing": "peaks", "accent": "teal"}
NOTES = "Line drawing section page. drawing: peaks or bridge. accent: coral, blue, teal, amber, violet or green. Title 1 or 2 lines of up to 19 letters, sub 0 to 2 lines."


def draw(s, c):
    n = mark(s)
    acc = HUE[c.get("accent", "blue")][1]
    rect(s, 0, 0, 13.333, 7.5, fill="FAFAFA", name="Paper")
    far_lines(s)
    if c["drawing"] == "bridge":
        bridge(s, acc)
        piers(s, acc)
        deck(s, acc)
        hair(s, [px((1190, 520), (1402, 420)), px((1100, 90), (1402, 250)), px((820, 300), (1010, 170)), px((880, 480), (760, 330)), px((1290, 20), (1402, 90))], 30, .5, name="Construction lines")
    else:
        peaks(s, acc)
        under(s, acc)
        deck(s, acc)
        fan(s, acc)
    grouped(s, n, "Line drawing")
    foot_tab(s, WHITE, y=7.26, up=.355, x0=11.34, x1=11.68)
    k = c["title"].count("\n") + 1
    pt = 54 if k == 1 and width(c["title"], 54, True) < 6.6 else 46
    h = k * pt * 1.2 * .95 / 72
    top = 3.05 - h / 2 if not c["sub"] else 2.75 - h / 2
    big_title(s, .87, top, 6.9, h + .03, c["title"], pt, "14171B", True, gap=.95, anchor="m")
    if c["sub"]:
        put(s, .90, top + h + .20, 6.2, rows(c["sub"], 22, 6.2) * .37 + .04, c["sub"], 22, SLATE, name="Subtitle", font=LIGHT)


make("line_art_divider", draw, [CONTENT, ALT, STRESS], os.path.dirname(os.path.abspath(__file__)), NOTES)
