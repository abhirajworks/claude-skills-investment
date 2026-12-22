"""Tile cover. A full page of flat grey geometric tiles, eight or so of them lit with an icon on a white disc, and one white
title panel with a soft shadow set two tiles in from the left. Idea: the pattern carries the page, the lit tiles name the topics.
Takes 4 to 9 icons, a two line title and a one to three line subtitle. "seed" changes the pattern."""
import os, sys
sys.path[:0] = [os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "..", "tool", "kits")]
from av_frames import *

CONTENT = {"firm": "Firm Name", "tag": "One line under the name", "title": "Open All Night", "sub": "Where Cities Work After Dark and\nWhat It Takes to Keep Them Running",
           "date": "Month Year", "seed": 7, "icons": ["hospital", "microscope", "factory", "train-front", "warehouse", "landmark", "container", "satellite-dish"]}
ALT = {"firm": "Firm Name", "tag": "", "title": "The Next Ten Years", "sub": "Where demand will come from and who will serve it", "date": "Month Year", "seed": 23,
       "icons": ["plane", "ship", "train-front", "warehouse", "fuel"]}
STRESS = {"firm": "Longer Firm Name", "tag": "One line under the firm name", "title": "Regional Power and Ports", "sub": "How long duration capital is finding its\nway into regional roads, ports, power and\ndata networks across the country",
          "date": "Report number twelve, Month Year", "seed": 41, "icons": ["zap", "wind", "sun", "server", "database", "road", "ship", "warehouse", "landmark"]}
NOTES = "Tile cover. Icons: 4 to 9, any name from find_icons(). Title up to 25 letters at 34 pt, subtitle up to 3 lines of 42 letters. Change seed for another pattern."
SPOTS = [(3, 0), (1, 1), (7, 1), (9, 2), (8, 3), (10, 4), (2, 5), (6, 5), (0, 4)]
TONES = [BLUE, CORAL, AMBER, TEAL, VIOLET, AMBER, CORAL, GREEN, TEAL]       # one hue per section of the report


def draw(s, c):
    ic = list(zip(SPOTS, c["icons"], TONES))
    skip = {(a, b) for a in range(2, 7) for b in (2, 3)} | {(9, 0), (10, 0)} | {k[0] for k in ic}
    n = mark(s)
    T = tiles(s, 11, 6, GREYS, skip, c["seed"], weights=[.55, .9, 1, 1, 1, .9, 0],
              taken={(a, b): 6 for a in range(2, 7) for b in (2, 3)})
    for (a, b), name, col in ic:
        icon_tile(s, T, a, b, name, col)
    grouped(s, n, "Tile pattern")
    x, y = T.cell(9, 0)
    rect(s, x, y, T.cw * 2, T.ch, fill=DEEP, name="Name block")
    put(s, x + .1, y + (.36 if c["tag"] else 0), T.cw * 2 - .2, .5 if c["tag"] else T.ch, c["firm"], 26 if len(c["firm"]) < 13 else 19.5, WHITE, True, name="Firm name", align="c", anchor="m")
    if c["tag"]:
        put(s, x + .1, y + .84, T.cw * 2 - .2, .2, c["tag"], 10, "C9D6E6", name="Firm line", align="c")
    x, y = T.cell(2, 2)
    shadow(rect(s, x, y, T.cw * 5, T.ch * 2, fill=WHITE, name="Title panel"), 16, 6, 45, 48)
    k = c["sub"].count("\n") + 1
    pt = 22 if k < 3 else 18
    h = rows(c["sub"], pt, 5.25, True) * pt * 1.2 * .95 / 72
    top = y + (T.ch * 2 - (.62 + h + .2 + .3)) / 2 - .02
    big_title(s, x + .46, top, 5.3, .58, c["title"], 34, INK, True, gap=1.0, anchor="m")
    put(s, x + .46, top + .64, 5.25, h + .02, c["sub"], pt, INK, True, name="Subtitle", gap=.95)
    put(s, x + .46, top + .64 + h + .19, 5.25, .3, c["date"], 16, SLATE, name="Date")


make("mosaic_cover", draw, [CONTENT, ALT, STRESS], os.path.dirname(os.path.abspath(__file__)), NOTES)
