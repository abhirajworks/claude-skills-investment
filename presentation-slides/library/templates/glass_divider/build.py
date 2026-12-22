"""Glass section page. A white page that turns to a soft blue at the foot, with slanted streaks of light, and one glass object on a
square plinth at the right: a thick clear slab under a lit blue one. The section name is large and light on an accent rule, with
one to three lines under it. "object": "bars" (lit columns inside a glass hoop), "ring" (a share ring with floating labels),
"shield" (inside the hoop) or "house". All native shapes, in one group."""
import os, sys
sys.path[:0] = [os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "..", "tool", "kits")]
from av_frames_case import *

CONTENT = {"firm": "Firm Name", "title": "Clean Water\nin Brief", "sub": "New filters cut the cost of\none clean litre by a third", "object": "bars"}
ALT = {"firm": "Firm Name", "title": "Who Owns\nthe Pipes", "sub": "Six city networks carry half\nof all the water that reaches\na home today", "object": "ring"}
STRESS = {"firm": "Longer Firm Name", "title": "Risk, Cover\nand Contracts", "sub": "Who carries each risk, for how\nlong, and what it costs when a\nsupplier fails to deliver", "object": "shield"}
NOTES = "Glass section page. object: bars, ring, shield or house. Title 1 or 2 lines of up to 14 letters, line under it 1 to 3 lines of up to 32 letters."
CX, CY = 8.86, 4.54


def base(s):
    I = Case(s, CX, CY, 1.0)
    square_plinth(s, I, CX, CY)
    return I


def orbit(s, front):
    """a fine tilted orbit with two balls: the far half goes behind, the near half in front"""
    cx, cy, a, b, t = CX + .02, 2.98, 1.72, .62, math.radians(38)
    P = lambda q: (cx + a * math.cos(q) * math.cos(t) - b * math.sin(q) * math.sin(t), cy + a * math.cos(q) * math.sin(t) + b * math.sin(q) * math.cos(t))  # noqa: E731
    lo, hi = (0, math.pi) if front else (math.pi, 2 * math.pi)
    fade_line(s, [P(lo + (hi - lo) * i / 50) for i in range(51)], "7F9DCB", 1.3, ((0, 95), (50, 40), (100, 95)), name="Orbit")
    if front:
        ball(s, *P(.42), .075)
    else:
        ball(s, *P(math.pi + .15), .070)


def in_hoop(s, I, what):
    k = ((CX - .08, 2.92, 1.72, 1.18, -27, .17, (.10, -.05)))
    orbit(s, False)
    orbit(s, True)
    if what == "bars":
        for x, h, y in ((-.72, .70, .10), (-.22, 1.18, .10), (.28, 1.78, .10)):
            shade_pool(s, *[q - .35 for q in I.p(x + .2, y + .2, .38)], .9, .42, "1D5FB4", 46, 7)
            I.solid_up(rrect(x, .39, .40, h, .11), y, .36, mix(LIT, "5B9BE6", (.72 - x) * .10), "Lit column")
    else:
        shade_pool(s, *[q - d for q, d in zip(I.p(.1, .3, .38), (.75, .22))], 1.5, .5, "1D5FB4", 50, 8)
        I.solid_up(shield(-.02, .40, 1.42, 1.62), .02, .34, LIT, "Lit shield", light=False)
        F = [(-.36, 1.20), (-.12, .94), (.36, 1.52)]
        poly(s, [I.p(a, .36, b) for a, b in F], close=False, line="FFFFFF", lw=6.5, line_alpha=92, name="Tick")
    hoop(s, *k)


def ring(s, I):
    lean_ring(s, CX - .04, 3.20, [(17, CORAL), (25, "BCC6D3"), (13, "A3AFBF"), (27, "C9C3EC"), (27, LIT)], start=228)
    for y, col in ((1.93, "6E93C4"), (2.32, "EDF3FB"), (2.72, HUE["violet"][2])):
        label_plate(s, 10.55, y, .90, .30, 14, col, 92)
    label_plate(s, 7.74, 3.11, .82, .28, 0, "C6D7F2", 66)
    label_plate(s, 9.58, 2.50, .82, .27, 0, "D3DFF3", 66)
    label_plate(s, 9.66, 3.58, .82, .28, 0, "D3DFF3", 60)


def draw(s, c):
    n = mark(s)
    rect(s, 0, 0, 13.333, 7.5, fill=[(0, WHITE), (28, "FCFDFF"), (50, "EEF3FB"), (70, "D9E3F4"), (86, "C4D2EC"), (100, "AFC1E4")], ang=66, name="Page light")
    soft(oval(s, CX - 3.3, .1, 6.6, 5.6, fill="FFFFFF", alpha=72, name="Light behind the object"), 90)
    for k, (x0, w, L_) in enumerate(((-4.6, .30, 6.2), (-3.1, .24, 6.6), (-2.2, .34, 6.8), (-.5, .26, 6.6), (.55, .36, 6.6), (2.15, .24, 6.0), (3.55, .30, 5.4), (4.9, .20, 4.4))):
        q = [(x0, 7.7), (x0 + L_ * .866, 7.7 - L_ * .5), (x0 + L_ * .866 + w, 7.7 - L_ * .5), (x0 + w * 1.9, 7.7)]
        soft(poly(s, q, fill=[(0, "6F8FCB", 62 - k * 3), (35, "8AA5D8", 34), (70, "9DB6DC", 0), (100, "9DB6DC", 0)], ang=330, name="Light streak"), 5)
    for q in ([(10.55, 7.7), (13.5, 4.98), (13.5, 5.24), (10.86, 7.7)], [(12.35, 7.7), (13.5, 6.62), (13.5, 6.84), (12.60, 7.7)]):
        soft(poly(s, q, fill=[(0, "6F8FCB", 8), (55, "6F8FCB", 60), (100, "6F8FCB", 34)], ang=320, name="Light streak"), 5)
    I = base(s)
    if c["object"] == "ring":
        ring(s, I)
    elif c["object"] == "house":
        I.solid_up(house(0, .39, 1.5, 1.5), .0, .40, LIT, "Lit house")
    else:
        in_hoop(s, I, c["object"])
    grouped(s, n, "Glass scene")
    put(s, 9.3, .26, 3.66, .5, c["firm"], 28, "10141A", True, name="Firm name", align="r", anchor="m")
    big_title(s, .88, 2.28, 5.6, 1.62, c["title"], 50 if max(width(t, 50) for t in c["title"].split("\n")) < 4.7 else 44, "44566E", False, gap=.95, anchor="b")
    line(s, .77, 4.08, 4.93, 4.08, MID, 1.1, name="Title rule")
    put(s, .88, 4.30, 5.0, 1.45, c["sub"], 21.5, "22282F", name="Section line", gap=1.13)


make("glass_divider", draw, [CONTENT, ALT, STRESS], os.path.dirname(os.path.abspath(__file__)), NOTES)
