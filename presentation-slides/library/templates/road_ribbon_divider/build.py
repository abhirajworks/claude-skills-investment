"""Road ribbon section page. A dark ribbon with a thin white line comes in at the left, bends over the top of a small bright scene and
runs down to the foot of the page. Under the curve stands the scene on a pale ground: coin stacks, rising arrows, a cup, a clock and
a lamp, or a hanging chart board between coins and plants. At the right a large number on a rule, and the section name in bold over
two to four lines, on a faint net of points. "scene": "growth" or "board". All native shapes, in named groups."""
import os, sys
sys.path[:0] = [os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "..", "tool", "kits")]
from av_frames_ribbon import *
from av_frames_ribbon import _round

CONTENT = {"firm": "Firm Name", "tag": "One line under the name", "no": "03.", "title": "More Machines,\nFewer Hands in\nthe Workshop", "side": "For Discussion Only", "scene": "growth"}
ALT = {"firm": "Firm Name", "tag": "One line under the name", "no": "04.", "title": "What Customers\nAsk a Workshop\nBefore They Leave\nTheir Keys", "side": "For Discussion Only", "scene": "board"}
STRESS = {"firm": "Longer Firm Name", "tag": "One line under the firm name", "no": "12.", "title": "A Longer Section\nName That Fills the\nWhole Width and\nAll Four Lines", "side": "For Discussion Only", "scene": "growth"}
NOTES = "Road ribbon section page. scene: growth or board. Title 1 to 4 lines of up to 19 letters. The number is short, such as 01."
PATH = [(-.5, 4.12), (.0, 3.82), (.9, 3.30), (1.9, 2.85), (3.1, 2.52), (4.1, 2.43), (4.85, 2.60), (5.30, 3.05), (5.42, 3.62), (5.38, 4.25), (5.42, 4.95), (5.68, 5.80), (6.08, 6.75), (6.50, 7.65)]


def coin_stack(s, x, base, n, w=.62, h=.135, seed=1, lit=(), name="Coin stack"):
    """coins seen from the front: x is the middle"""
    import random
    r = random.Random(seed)
    for i in range(n):
        dx = r.uniform(-.035, .035) if i else 0
        y = base - (i + 1) * h
        a = CORAL if i in lit else (AMBER if i % 2 else tint(AMBER, .22))
        pill(s, x - w / 2 + dx, y, w, h * .97, .38, fill=[(0, shade(a, .20)), (22, a), (50, tint(a, .42)), (78, a), (100, shade(a, .26))], ang=0, line=shade(a, .30), lw=.5, name=name)
        multi(s, [[(x + dx + w * q, y + h * .26), (x + dx + w * q, y + h * .72)] for q in (-.36, -.27, -.18, -.09, 0, .09, .18, .27, .36)], close=False, line=shade(a, .30), lw=.6, line_alpha=70, name=name + " ridges")


def big_coin(s, x, y, r, mark_="up", name="Large coin"):
    oval(s, x - r + .06, y - r, 2 * r, 2 * r, fill=shade(AMBER, .28), name=name + " edge")
    oval(s, x - r, y - r, 2 * r, 2 * r, fill=[(0, tint(AMBER, .55)), (55, tint(AMBER, .15)), (100, shade(AMBER, .12))], ang=60, line=shade(AMBER, .25), lw=.75, name=name)
    oval(s, x - r * .76, y - r * .76, 1.52 * r, 1.52 * r, fill=[(0, tint(AMBER, .05)), (100, tint(AMBER, .45))], ang=60, line=shade(AMBER, .20), lw=.75, name=name + " inner")
    k = r * .40
    poly(s, [(x - k, y + k * .75), (x - k * .2, y - k * .05), (x + k * .25, y + k * .3), (x + k, y - k * .7)], close=False, line=HUE["amber"][0], lw=2.6, name=name + " mark")
    poly(s, [(x + k * .35, y - k * .85), (x + k * 1.15, y - k * .9), (x + k * 1.1, y - k * .1)], close=False, line=HUE["amber"][0], lw=2.6, name=name + " mark")


def rising(s, x0, y0, x1, y1, w, col="3F8BDD", pale=False, name="Rising arrow"):
    """A flat arrow with a darker side, from foot to tip"""
    d = math.hypot(x1 - x0, y1 - y0)
    ux, uy = (x1 - x0) / d, (y1 - y0) / d
    nx, ny = -uy, ux
    hl = w * 1.35
    bx, by = x1 - ux * hl, y1 - uy * hl
    k = w / 2
    P = [(x0 + nx * k, y0 + ny * k), (bx + nx * k, by + ny * k), (bx + nx * w, by + ny * w), (x1, y1), (bx - nx * w, by - ny * w), (bx - nx * k, by - ny * k), (x0 - nx * k, y0 - ny * k)]
    o = w * .16
    if not pale:
        poly(s, [(a + o, b + o * .8) for a, b in P], fill=shade(col, .34), name=name + " side")
    poly(s, P, fill=[(0, tint(col, .55 if not pale else .80)), (100, col if not pale else tint(col, .58))], ang=270 + 0, name=name)
    if not pale:
        poly(s, [P[0], P[1], ((P[1][0] + P[5][0]) / 2, (P[1][1] + P[5][1]) / 2), ((P[0][0] + P[6][0]) / 2, (P[0][1] + P[6][1]) / 2)], fill="FFFFFF", alpha=14, name=name + " light")


def clock(s, x, y, r):
    oval(s, x - r, y - r, 2 * r, 2 * r, fill=[(0, tint(CORAL, .12)), (100, HUE["coral"][0])], ang=60, name="Clock rim")
    oval(s, x - r * .80, y - r * .80, 1.6 * r, 1.6 * r, fill=[(0, "FFFFFF"), (100, "E3EBF5")], ang=60, name="Clock face")
    multi(s, [[(x + r * .60 * math.cos(q), y + r * .60 * math.sin(q)), (x + r * .72 * math.cos(q), y + r * .72 * math.sin(q))] for q in [math.pi * k / 6 for k in range(12)]], close=False, line="4A5565", lw=.8, name="Clock ticks")
    poly(s, [(x + r * .30, y - r * .30), (x, y), (x - r * .44, y + r * .12)], close=False, line="0B2A4A", lw=1.8, name="Clock hands")
    oval(s, x - .03, y - .03, .06, .06, fill="0B2A4A", name="Clock pin")


def cup(s, x, base, h):
    """a prize cup: x is its middle, base its foot"""
    k = h / 2.0
    M = lambda P: [(x + a * k, base - b * k) for a, b in P]  # noqa: E731
    for q in (-1, 1):
        poly(s, M([(q * .66, 1.72)] + [(q * a, b) for a, b in bez((.66, 1.72), (1.20, 1.78), (1.12, .98), (.40, .90), 16)]), close=False, line="5E97D6", lw=4.6, name="Cup handle")
    body = M([(-.72, 1.92)] + bez((-.72, 1.92), (-.70, 1.10), (-.42, .74), (-.12, .66), 14) + [(.12, .66)] + bez((.12, .66), (.42, .74), (.70, 1.10), (.72, 1.92), 14))
    poly(s, body, fill=[(0, "1F5FA8"), (28, "4E9BEA"), (52, "9CCBF7"), (76, "3F8BDD"), (100, "174A86")], ang=0, name="Cup")
    oval(s, x - .74 * k, base - 2.02 * k, 1.48 * k, .22 * k, fill=[(0, "174A86"), (100, "5EA6EE")], ang=0, line="BFE0FF", lw=.9, name="Cup rim")
    poly(s, M([(-.10, .68), (.10, .68), (.15, .34), (-.15, .34)]), fill=[(0, "1F5FA8"), (50, "7DB6F0"), (100, "174A86")], ang=0, name="Cup stem")
    for a, b0, b1, c in ((.34, .20, .36, "3F8BDD"), (.48, 0, .20, "0B2A4A")):
        rect(s, x - a * k, base - b1 * k, 2 * a * k, (b1 - b0) * k, fill=[(0, shade(c, .2)), (45, tint(c, .30)), (100, shade(c, .2))], ang=0, name="Cup foot")
    for dx, dy, r in ((-.30, 1.36, .13), (0, 1.32, .17), (.30, 1.36, .13)):
        pts = [(x + (dx + (r if i % 2 == 0 else r * .42) * math.sin(math.pi * i / 5)) * k, base - (dy + (r if i % 2 == 0 else r * .42) * math.cos(math.pi * i / 5)) * k) for i in range(10)]
        poly(s, pts, fill="FFFFFF", name="Star")
    poly(s, M([(-.56, 1.78), (-.42, 1.78), (-.30, 1.02), (-.36, 1.0)]), fill="FFFFFF", alpha=34, name="Cup light")


def lamp(s, x, y, r):
    for q in range(-200, 21, 32):
        a = math.radians(q)
        line(s, x + r * 1.40 * math.cos(a), y + r * 1.40 * math.sin(a), x + r * 1.86 * math.cos(a), y + r * 1.86 * math.sin(a), AMBER, 2.0, name="Lamp ray")
    soft(oval(s, x - r * 1.7, y - r * 1.7, 3.4 * r, 3.4 * r, fill="FBE3B0", alpha=55, name="Lamp glow"), 12)
    poly(s, arc(x, y, r, 130, 410, 34) + [(x + r * .36, y + r * 1.22), (x - r * .36, y + r * 1.22)], fill=[(0, "FFF6DF"), (100, HUE["amber"][2])], ang=60, line=shade(AMBER, .05), lw=.9, name="Lamp")
    poly(s, [(x - r * .22, y + r * 1.15), (x - r * .26, y + r * .2), (x, y + r * .42), (x + r * .26, y + r * .2), (x + r * .22, y + r * 1.15)], close=False, line=HUE["amber"][0], lw=1.1, name="Lamp wire")
    for j in range(3):
        pill(s, x - r * .36, y + r * (1.24 + j * .19), r * .72, r * .16, .5, fill="4A5565", name="Lamp base")


def leaf_plant(s, x, base, h, col="3F8BDD", n=4, lean=1):
    for i in range(n):
        q = (i - (n - 1) / 2) / max(1, (n - 1) / 2)
        L_ = h * (1 - .28 * abs(q))
        tx, ty = x + q * h * .42 * lean, base - L_
        wx = h * .13
        c = tint(col, .10 + .22 * (i % 2))
        poly(s, bez((x, base), (x + q * h * .10 - wx, base - L_ * .45), (tx - wx, ty + L_ * .30), (tx, ty), 14) + bez((tx, ty), (tx + wx, ty + L_ * .30), (x + q * h * .10 + wx, base - L_ * .45), (x, base), 14)[1:], fill=[(0, tint(c, .28)), (100, shade(c, .12))], ang=60, name="Leaf")
        poly(s, bez((x, base), (x + q * h * .10, base - L_ * .45), (tx, ty + L_ * .30), (tx, ty + L_ * .10), 12), close=False, line="FFFFFF", lw=.7, line_alpha=70, name="Leaf vein")


def ground(s, x, y, w, h):
    oval(s, x - w / 2, y - h / 2, w, h, fill=[(0, "DCE3EB"), (100, "EDF1F5")], ang=0, name="Ground")


def growth(s):
    ground(s, 2.62, 7.0, 5.0, .46)
    rising(s, 2.35, 6.4, 3.95, 3.55, .52, "7DB3EE", True, "Far arrow")
    rising(s, 4.05, 5.4, 4.62, 4.02, .16, "7DB3EE", True, "Far arrow")
    rising(s, .85, 6.3, 2.46, 4.42, .20, "3F8BDD")
    soft(oval(s, 1.0, 5.5, 3.6, 1.4, fill="8FA6C4", alpha=26, name="Shade behind the coins"), 24)
    coin_stack(s, 1.02, 6.96, 7, seed=2)
    coin_stack(s, 1.72, 6.96, 14, .68, seed=5)
    coin_stack(s, 2.46, 6.96, 13, .66, seed=8)
    coin_stack(s, 2.94, 6.96, 16, .68, seed=3)
    coin_stack(s, 3.52, 6.96, 8, .66, seed=9)
    coin_stack(s, 4.42, 6.96, 3, .66, seed=4)
    lamp(s, 1.16, 4.92, .235)
    rising(s, 1.92, 7.04, 4.26, 4.15, .40, "2F7FD6")
    rising(s, 4.12, 6.6, 4.80, 5.42, .14, "2F6FB3")
    big_coin(s, 2.98, 6.62, .40)
    soft(oval(s, 3.18, 6.86, 1.5, .24, fill="6F86A6", alpha=50, name="Cup shade"), 6)
    cup(s, 3.90, 6.98, 1.66)
    clock(s, .86, 6.66, .42)
    for q in (-.26, .26):
        line(s, .86 + q, 6.98, .86 + q * 1.35, 7.10, "0B2A4A", 2.4, name="Clock foot")
    leaf_plant(s, .32, 7.02, .62, TEAL, 3)
    poly(s, [(3.05, 4.05), (3.42, 3.90), (3.22, 4.24), (3.19, 4.09)], fill="4E93DC", name="Paper plane")
    fade_line(s, bez((2.20, 4.30), (2.5, 4.40), (2.8, 4.30), (3.0, 4.12), 20), "8FAED2", 1.1, ((0, 10), (100, 90)), name="Plane path")


def board(s):
    ground(s, 2.62, 7.0, 5.0, .46)
    for x, y, r in ((.62, 4.92, .10), (3.92, 4.38, .17), (4.55, 5.78, .09)):
        oval(s, x - r, y - r, 2 * r, 2 * r, fill=HUE["coral"][3], name="Soft dot")
    n = 44
    for r0, a0, a1 in ((1.9, 190, 330), (2.2, 215, 350)):
        poly(s, [(2.62 + r0 * math.cos(math.radians(a0 + (a1 - a0) * i / n)), 5.72 + r0 * .78 * math.sin(math.radians(a0 + (a1 - a0) * i / n))) for i in range(n + 1)], close=False, line="DCE6F1", lw=1.0, name="Light arc")
    leaf_plant(s, .92, 6.72, 1.75, TEAL, 4)
    leaf_plant(s, 4.55, 6.80, 1.20, "7FB8B2", 4)
    # the hanging board: a dark back sheet, a white front sheet, two pins
    poly(s, [(1.06, 4.72), (3.02, 4.62), (3.10, 6.02), (1.10, 6.06)], fill=[(0, tint(CORAL, .06)), (100, HUE["coral"][0])], ang=60, name="Back sheet")
    a = pill(s, 1.18, 4.80, 2.24, 1.52, .05, fill=[(0, "FFFFFF"), (100, "EEF4FB")], ang=60, line="C9D8EA", lw=.75, name="Board")
    shadow(a, 9, 4, 60, 26, "0B2A4A")
    for x in (1.62, 2.92):
        line(s, x, 4.40, x, 4.86, "0B2A4A", 2.6, name="Board pin")
        line(s, x - .09, 4.40, x + .09, 4.40, "0B2A4A", 2.6, name="Board pin head")
    pill(s, 1.36, 4.98, .52, .085, .5, fill="4E9BEA", name="Board label")
    multi(s, [[(1.36, 5.20 + .235 * k), (3.24, 5.20 + .235 * k)] for k in range(5)], close=False, line="D8E3F0", lw=.75, name="Board grid")
    for k, (v, c) in enumerate(((.46, "C9DCF2"), (.62, "A9C8EC"), (.50, "C9DCF2"), (.90, "2F7FD6"))):
        rect(s, 1.52 + k * .44, 6.14 - v, .27, v, fill=[(0, tint(c, .12)), (100, shade(c, .06))], name="Board bar")
    poly(s, [(1.65, 5.50), (2.09, 5.36), (2.53, 5.42), (2.97, 5.06)], close=False, line="0B2A4A", lw=1.6, name="Board line")
    multi(s, [arc(x, y, .035, 0, 340, 12) for x, y in ((1.65, 5.50), (2.09, 5.36), (2.53, 5.42), (2.97, 5.06))], fill="FFFFFF", line="0B2A4A", lw=1.2, name="Board points")
    coin_stack(s, .78, 6.98, 3, .62, seed=2)
    coin_stack(s, 1.56, 6.98, 5, .66, seed=6)
    coin_stack(s, 2.28, 6.98, 2, .62, seed=3)
    coin_stack(s, 3.16, 6.98, 7, .62, seed=5)
    coin_stack(s, 3.86, 6.98, 12, .68, seed=9, lit=(11,))
    rising(s, 3.60, 5.22, 4.56, 4.30, .19, "2F7FD6")
    big_coin(s, 2.52, 6.60, .42)
    gear(s, 4.62, 6.70, .30, "5E83B2")
    gear(s, 1.98, 6.30, .17, "9DB6D6")


def gear(s, x, y, r, col):
    P = []
    for i in range(10):
        for f, q in ((.80, 0), (.80, 11), (1.0, 14), (1.0, 25)):
            a = math.radians(i * 36 + q)
            P.append((x + r * f * math.cos(a), y + r * f * math.sin(a)))
    poly(s, P, fill=[(0, tint(col, .25)), (100, shade(col, .15))], ang=60, name="Gear")
    oval(s, x - r * .36, y - r * .36, r * .72, r * .72, fill="F4F7FA", name="Gear hole")


def draw(s, c):
    n = mark(s)
    rect(s, 0, 0, 13.333, 7.5, fill=[(0, "F4F6F8"), (100, "FBFCFD")], ang=0, name="Page")
    k = c["title"].count("\n") + 1
    pt = 40
    step = pt * 1.2 / 72
    keep = [(5.7, 2.9, 13.35, 3.1 + step * k + .1), (.2, .2, 3.6, 1.2), (11.6, 0, 13.333, .3)]
    mesh(s, (8.9, .0, 4.433, 7.5), 96, 6, keep=keep, thin=(4.6, .45))
    grouped(s, n, "Pale page")
    n = mark(s)
    (board if c["scene"] == "board" else growth)(s)
    grouped(s, n, "Small scene")
    n = mark(s)
    road(s, spline(PATH), [(0, .34), (.36, .33), (.46, .30), (.55, .20), (.64, .22), (.84, .32), (1, .34)], [(0, "143E6B"), (45, "0B2A4A"), (100, "061A30")], 40, 2.25, shade_col="0B1E33", name="Road ribbon")
    grouped(s, n, "Road")
    put(s, .31, .34, 3.4, .48, c["firm"], 26, "10141A", True, name="Firm name", anchor="m")
    if c.get("tag"):
        put(s, .32, .83, 3.2, .2, c["tag"], 9.5, "4A5565", name="Line under the name", anchor="m")
    put(s, 11.2, .04, 1.98, .17, c["side"], 9, "9AA5B2", name="Confidential note", align="r", anchor="m")
    put(s, 6.03, 2.88, 2.12, 1.60, c["no"], 92, MID, True, name="Section number", anchor="m")
    line(s, 6.08, 4.46, 7.66, 4.46, MID, 1.3, name="Number rule")
    top = 3.0 if k > 1 else 3.42
    big_title(s, 8.2, top, 4.95, step * k + .02, c["title"], pt, "2B2F35", True, gap=1.0, anchor="t")


make("road_ribbon_divider", draw, [CONTENT, ALT, STRESS], os.path.dirname(os.path.abspath(__file__)), NOTES)
