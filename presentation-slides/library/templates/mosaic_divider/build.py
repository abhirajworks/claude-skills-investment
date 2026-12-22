"""Tile section page. A full page of geometric tiles in the tints of one hue, with one solid section block three tiles wide
that holds a line icon and the section name. Faint copies of the icon sit in two plain tiles. "look": a hue (lit block) or
"grey" (grey tiles, white block, no icon). Takes a name of one to three short lines."""
import os, sys
sys.path[:0] = [os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "..", "tool", "kits")]
from av_frames import *

CONTENT = {"look": "coral", "title": "Bread &\nPastry", "icon": "croissant", "seed": 4}
ALT = {"look": "grey", "title": "Night Shift\nBasics", "icon": None, "seed": 9}
STRESS = {"look": "violet", "title": "Warehousing and\nLast Mile Delivery\nNetworks", "icon": "warehouse", "seed": 17}
NOTES = "Tile section page. look: blue, coral, teal, violet, green or amber (the hue of the section, as on the tile cover), or grey. Title 1 to 3 lines of up to 18 letters. icon: any name from find_icons(), or None. Change seed for another pattern."
SHADES_BLUE = ["3F7EC2", "5E95D0", "86B0DE", "AECBEA", "FFFFFF"]      # four close blues and white
GREY5 = ["70757C", "8E9298", "A7ABB0", "C4C7CB", "F4F5F6"]


def draw(s, c):
    blue = c["look"] != "grey"
    deep, main = HUE.get(c["look"], HUE["blue"])[:2]
    SHADES = SHADES_BLUE if c["look"] == "blue" else [main, tint(main, .24), tint(main, .46), tint(main, .64), "FFFFFF"]
    wide = 4 if (not blue or c["title"].count("\n") > 1) else 3
    faint = [(7, 2), (1, 4)] if blue and c["icon"] else []
    n = mark(s)
    T = tiles(s, 9, 5, SHADES if blue else GREY5, {(a, 2) for a in range(2, 2 + wide)} | set(faint), c["seed"], share=(.56, .22, .13, .06, .03), whites=5,
              taken=dict([(f, k) for f, k in zip(faint, (0, 1))] + ([] if blue else [((a, 2), 4) for a in range(2, 2 + wide)])))
    for a, b in faint:
        x, y = T.cell(a, b)
        col = SHADES[0 if b == 2 else 1]
        rect(s, x, y, T.cw + .006, T.ch + .006, fill=col, name="Faint icon tile")
        icon(s, c["icon"], x + (T.cw - .82) / 2, y + (T.ch - .82) / 2, .82, color=tint(col, .28), weight=1.9)
    grouped(s, n, "Tile pattern")
    x, y = T.cell(2, 2)
    w = T.cw * wide
    shadow(rect(s, x, y, w, T.ch, fill=(NAVY if c["look"] == "blue" else deep) if blue else WHITE, line=WHITE if blue else None, lw=1.75, name="Section block"), 14, 5, 45, 50)
    room = w - (1.80 if c["icon"] else .6)
    lines = c["title"].split("\n")
    pt = next(p for p in ((40, 34, 30) if len(lines) < 3 else (27, 24)) if max(width(q, p, True) for q in lines) <= room or p in (30, 24))
    if c["icon"]:
        icon(s, c["icon"], x + .26, y + (T.ch - 1.06) / 2, 1.06, color=WHITE, weight=2.4)
    big_title(s, x + (1.72 if c["icon"] else .42), y, w - (1.86 if c["icon"] else .6), T.ch, c["title"], pt if blue else 29, WHITE if blue else INK, True, gap=.92, anchor="m")


make("mosaic_divider", draw, [CONTENT, ALT, STRESS], os.path.dirname(os.path.abspath(__file__)), NOTES)
