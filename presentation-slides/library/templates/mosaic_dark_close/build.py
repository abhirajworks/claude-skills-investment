"""Dark closing page. The tile pattern of the cover, sunk into the page in near equal dark navy tones, with one plain block in
the middle: firm name, one line, a row of contact marks and the web address. Takes 2 to 5 contact marks."""
import os, sys
sys.path[:0] = [os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "..", "tool", "kits")]
from av_frames import *

CONTENT = {"firm": "Firm Name", "tag": "One line under the name", "marks": ["mail", "phone", "calendar-days", "map-pin"], "web": "www.example.com", "seed": 7}
ALT = {"firm": "Thank you", "tag": "Questions are welcome", "marks": ["mail", "globe"], "web": "name@example.com", "seed": 23}
STRESS = {"firm": "Longer Firm Name", "tag": "Advisory, capital markets and research", "marks": ["mail", "phone", "globe", "map-pin", "message-circle"], "web": "www.longer-name.example.com", "seed": 41}
NOTES = "Dark closing page. 2 to 5 marks, any names from find_icons(). Firm name up to 17 letters."
DARK = ["081A2E", "0A1F36", "0C223B", "0E2640", "102A46", "122E4C", "173657"]
FILL = [MID, "050F1C", STEEL, "5C8CC4", "1E426A"]


def draw(s, c):
    n = mark(s)
    T = tiles(s, 11, 6, DARK, {(a, b) for a in (4, 5, 6) for b in (2, 3)}, c["seed"], whites=3)
    grouped(s, n, "Tile pattern")
    x, y = T.cell(4, 2)
    w, h = T.cw * 3 + .006, T.ch * 2 + .006
    rect(s, x, y, w, h, fill="061527", name="Centre block")
    big_title(s, x, y + .22, w, .78, c["firm"], next(p for p in (48, 40, 34, 30, 26) if width(c["firm"], p, True) <= w - .5 or p == 26), WHITE, True, gap=1.0, anchor="m")
    s.shapes.title.text_frame.paragraphs[0].alignment = PP_ALIGN.CENTER
    put(s, x + .1, y + .96, w - .2, .28, c["tag"], 14, "C6D4E6", name="Firm line", align="c", anchor="m")
    k, d, p = len(c["marks"]), .4, .6
    x0 = x + w / 2 - ((k - 1) * p + d) / 2
    for i, m in enumerate(c["marks"]):
        f = [(0, "7FB0E6"), (100, "1F5C9E")] if i % 5 == 3 else FILL[i % 5]
        oval(s, x0 + i * p, y + 1.39, d, d, fill=f, ang=45, line="8296AE" if i % 5 == 1 else None, lw=.75, name="Contact disc")
        icon(s, m, x0 + i * p + .09, y + 1.48, .22, color=WHITE, weight=1.6)
    put(s, x + .1, y + 1.98, w - .2, .34, c["web"], 17, WHITE, True, name="Web address", align="c", anchor="m")


make("mosaic_dark_close", draw, [CONTENT, ALT, STRESS], os.path.dirname(os.path.abspath(__file__)), NOTES)
