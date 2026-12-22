"""Corner view section page. A page that fades from white to pale blue, a bold number and a light section name at the left, and one
drawn scene at the right, seen from above the corner. "scene": "hub" (a lit plate that carries a globe or an office tower, joined by
pipes to coin plates and a bar plate, with gears, a pin, speech marks, a cloud and a paper plane on a faint floor grid) or "door" (a tall
wall with an open door that throws light on the floor, and a word of up to 4 block letters beyond it)."""
import math, os, sys
sys.path[:0] = [os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "..", "tool", "kits")]
from av_frames_world import *
from av_frames_world import _hull

CONTENT = {"firm": "Firm Name", "no": "03.", "title": "Parcels, ports and the\nlast mile home", "scene": "hub", "centre": "globe", "view": (75, 18)}
ALT = {"firm": "Firm Name", "no": "04.", "title": "A quiet side street\ncan be the best\nplace to open a\nsecond shop", "scene": "door", "word": "OPEN"}
STRESS = {"firm": "Longer Firm Name", "no": "12.", "title": "Where city operators\nwill find the long term\nmoney they need to\nbuild the next sites", "scene": "hub", "centre": "tower"}
NOTES = "Corner view section page. scene: hub (centre: globe or tower; view turns the globe) or door (word: 1 to 4 capital letters or digits). Title 1 to 4 lines of up to 24 letters."


def coins_on(I, x, y, z, r, n):
    I.coins(x, y, z, r, n, .092)


def hub(s, c):
    I = World(s, 9.45, 4.59, 1.0)
    I.pale_grid(3.9, .43, .35 + max(width(t, 36) for t in c["title"].split("\n")) + .15)
    # far things first
    I.foot([(-1.99 + .25 * math.cos(rad(t)), -.29 + .25 * math.sin(rad(t))) for t in range(0, 360, 30)], 0, .06, 4)
    I.gear(-1.99, -.29, 0, .27, .10, WALL, 8)
    # bar plate
    I.foot([(.34, -2.92), (.80, -2.92), (.80, -1.46), (.34, -1.46)], 0, .16, 6)
    I.slab(.34, -2.92, 0, .46, 1.46, .13, .10, "E8ECF2", "B9C4D2", name="Bar plate")
    for i, (v, col) in enumerate(((.74, "184A86"), (.42, MID), (.66, "184A86"), (.38, MID))):
        I.solid(.45, -2.78 + .33 * i, .13, .22, .22, v, col, rim=None, name="Bar")
    # the hub plate
    a = .68
    I.foot([(-a, -a), (a, -a), (a, a), (-a, a)], 0, .26, 9, 48)
    I.slab(-a, -a, 0, 2 * a, 2 * a, .22, .20, "DCE2EA", "7E97C4", top=[(0, "F3F6FA"), (100, "CBD4DF")], name="Hub plate")
    for x, y, w_ in ((.685, .22, "x"), (.685, -.40, "x"), (-.34, .685, "y")):
        I.socket(x, y, .085, w_)
    I.socket(.805, -1.70, .075, "x")
    I.pipe([(.69, -.40), (1.10, -.40), (1.10, -1.70), (.81, -1.70)], TEAL, z=.07)
    I.pipe([(-.34, .69), (-.34, 1.08), (-.98, 1.08), (-.98, 1.42)], TEAL, z=.07)
    I.pipe([(.69, .22), (1.18, .22), (1.18, -.02), (1.55, -.02)], TEAL, z=.07)
    X, Y = I.p(0, 0, .22)
    oval(s, X - .67, Y - .40, 1.34, .80, fill=shade(TEAL, .22), name="Lamp rim")
    oval(s, X - .67, Y - .44, 1.34, .80, fill=[(0, tint(TEAL, .55)), (100, tint(TEAL, .22))], ang=60, line="FFFFFF", lw=.8, name="Lamp top")
    oval(s, X - .33, Y - .24, .66, .40, fill=[(0, shade(TEAL, .10)), (100, tint(TEAL, .30))], ang=60, name="Lamp eye")
    if c.get("centre", "globe") == "globe":
        gx, gy, r = 9.45, 2.63, 1.50
        for x, y, g, L_, w in ((gx - .92, Y - .12, 214, .62, .34), (gx - .62, Y - .10, 236, 1.05, .50), (gx + .92, Y - .12, -34, .62, .34), (gx + .62, Y - .10, -56, 1.05, .50)):
            leaf(s, x, y, g, L_, w, GREEN)
        globe(s, gx, gy, r, *c.get("view", (75, 18)))
        poly(s, [(X + .60 * math.cos(rad(t)), Y - .04 + .34 * math.sin(rad(t))) for t in range(0, 181, 10)] + [(gx - 1.12, gy + .72), (gx + 1.12, gy + .72)], fill=[(0, "FFFFFF", 0), (45, "D9FBF6", 40), (76, "FFFFFF", 62), (100, "FFFFFF", 10)], ang=90, name="Light from the lamp")
        P = bez((gx - .82, gy + 1.10), (gx - .98, gy + .20), (gx - .10, gy - .10), (gx + .58, gy - .26), 40)
        poly(s, P, close=False, line="FFFFFF", lw=1.6, dash="sysDot", name="Flight path")
        plane(s, gx + 1.34, gy - .54, 1.0, -20)
    else:
        for x, y, g, L_, w in ((X - .74, Y - .06, 208, .66, .36), (X + .74, Y - .06, -28, .66, .36)):
            leaf(s, x, y, g, L_, w, GREEN)
        T = Stage(s, X, Y + .02, 1.0)
        for x, y, w, h, col, k, sd in ((-.44, -.44, .44, 2.05, "2B5F9C", 9, 4), (.02, -.46, .46, 2.95, "184A86", 13, 7), (-.46, .02, .44, 1.45, "3A73B0", 6, 2)):
            T.tower(x, y, w, w, h, col, "FFE2A3" if sd == 7 else "D7ECFF", k, 3, sd)
        T.solid(.12, .12, 0, .32, .32, .62, TEAL, name="Teal block")
        P = bez((X - 1.05, Y - 1.2), (X - 1.5, Y - 2.6), (X - .7, Y - 3.4), (X + .15, Y - 3.5), 40)
        poly(s, P, close=False, line=MID, lw=1.5, dash="sysDot", name="Flight path")
        plane(s, X + .95, Y - 3.72, 1.0, -16)
    # coin plates
    for x, y, w, stacks in ((-1.42, 1.42, .78, ((.24, .28, .235, 7), (.50, .58, .18, 4))), (1.55, -.82, 1.0, ((.50, .50, .27, 6),))):
        I.foot([(x, y), (x + w, y), (x + w, y + w), (x, y + w)], 0, .2, 7, 46)
        I.slab(x, y, 0, w, w, .18, .12, "8C96A6", "6D86BB", top=[(0, "A9B3C1"), (100, "7C8798")], name="Coin plate")
        for a_, b_, r_, m in stacks:
            q = I.p(x + a_ + .06, y + b_ + .02, .18)
            soft(oval(s, q[0] - r_ * 1.1, q[1] - r_ * .72, r_ * 2.6, r_ * 1.5, fill="1B2A3F", alpha=50, name="Coin shade"), 4)
            coins_on(I, x + a_, y + b_, .18, r_, m)
    # loose things on the floor and in the air
    I.gear(.52, 1.86, 0, .36, .13, "A9B2BE", 8)
    I.foot([(1.56, 1.30), (1.78, 1.30), (1.78, 1.48), (1.56, 1.48)], 0, .05, 5, 50)
    I.pin("r", 1.68, 1.42, .02, .235, TEAL)
    I.foot([(1.90, -1.90), (2.05, -1.90), (2.05, -1.30), (1.90, -1.30)], 0, .05, 5, 46)
    I.person("l", 1.86, -1.62, .02, .86, VIOLET)
    I.bubble("r", -3.10, 1.00, .10, .92, .52, WALL)
    I.cloud("r", -2.52, .52, .05, .50, "A9B6C6")
    I.bubble("l", -.92, -3.12, .42, .74, .44, MID)


def door(s, c):
    I = World(s, 7.42, 5.29, 1.0)
    L_, H, t = 2.67, 3.33, .17
    a, w, h = .98, .77, 1.92                                # the opening: start along the wall, width, height
    # light on the floor
    poly(s, [I.p(0, 0), I.p(L_, 0), I.p(L_, 3.2), I.p(0, 4.2)], fill=[(0, tint(BLUE, .05), 96), (38, tint(BLUE, .30), 70), (72, tint(BLUE, .62), 30), (100, tint(BLUE, .8), 0)], ang=150, name="Shade on the floor")
    poly(s, [I.p(a, .02), I.p(a + w, .02), I.p(a + w + .75, 2.6), I.p(a - .10, 3.1)], fill=[(0, "FFFFFF", 96), (35, "F4FBFF", 60), (100, "FFFFFF", 0)], ang=140, name="Light on the floor")
    # word beyond the wall
    n = len(c.get("word", "")[:4])
    if n:
        k = min(1.0, 3 / n)
        x, y = .80, -2.62
        soft(poly(s, _hull([I.p(x + .1, y + .1), I.p(x + 2.5, y + .1), I.p(x + 2.5, y - .35), I.p(x + .1, y - .35)]), fill="2A5A94", alpha=44, name="Word shade"), 9)
        word(I, c["word"], x, y, .10, 1.72 * k, 2.62, TEAL, "A9A0DA", .27)
    # wall: opening first, then the wall round it in one outline
    I.face([(a, -t, 0), (a + w, -t, 0), (a + w, -t, h), (a, -t, h)], fill=[(0, "FFFFFF"), (100, "DCEEFB")], ang=90, name="Light in the opening")
    I.face([(a, 0, 0), (a, -t, 0), (a, -t, h), (a, 0, h)], fill="5C93CC", name="Opening side")
    I.face([(a, 0, h), (a + w, 0, h), (a + w, -t, h), (a, -t, h)], fill="7FB2E2", name="Opening head")
    I.face([(L_, 0, 0), (L_, -t, 0), (L_, -t, H), (L_, 0, H)], fill=[(0, tint(BLUE, .28)), (100, "123A6B")], ang=90, name="Wall end")
    I.face([(0, 0, H), (L_, 0, H), (L_, -t, H), (0, -t, H)], fill=[(0, "8FC4EE"), (100, "4E93D2")], ang=30, name="Wall top")
    I.face([(0, 0, 0), (a, 0, 0), (a, 0, h), (a + w, 0, h), (a + w, 0, 0), (L_, 0, 0), (L_, 0, H), (0, 0, H)], fill=[(0, "2470B8"), (45, "164E8C"), (100, "0A2747")], ang=80, name="Wall")
    f = .035
    I.face([(a - f, 0, 0), (a, 0, 0), (a, 0, h), (a + w, 0, h), (a + w, 0, 0), (a + w + f, 0, 0), (a + w + f, 0, h + f), (a - f, 0, h + f)], fill="F4F9FE", name="Door frame")
    # the open door
    d, q = .76, .05
    b = a + .02
    e0, e1 = I.p(b, 0, .025), I.p(b, d, .025)
    far = I.p(b + .52, d * .5)                                                # one shade that starts on the foot of the door and fades outward
    ang = math.degrees(math.atan2(far[1] - (e0[1] + e1[1]) / 2, far[0] - (e0[0] + e1[0]) / 2)) % 360
    poly(s, [e0, e1, I.p(b + .52, d + .03), I.p(b + .40, 0)], fill=[(0, "0A2747", 58), (22, "0A2747", 36), (50, "0A2747", 14), (78, "0A2747", 3), (100, "0A2747", 0)], ang=ang, name="Door shade")
    I.face([(b, 0, .02), (b, d, .02), (b, d, h - .02), (b, 0, h - .02)], fill=[(0, "2E7CC6"), (100, "124075")], ang=80, name="Door")
    I.face([(b, d, .02), (b - q, d, .02), (b - q, d, h - .02), (b, d, h - .02)], fill="0C2C52", name="Door edge")
    I.face([(b, 0, h - .02), (b, d, h - .02), (b - q, d, h - .02), (b - q, 0, h - .02)], fill="7FB2E2", name="Door top")
    for z0, z1 in ((.20, .84), (1.04, 1.72)):
        I.face([(b, .13, z0), (b, d - .13, z0), (b, d - .13, z1), (b, .13, z1)], fill=[(0, "1B5A9C"), (100, "2C74BA")], ang=80, line="7FB2E2", lw=.6, line_alpha=60, name="Door panel")
    A, B = I.p(b, d - .10, .93), I.p(b, d - .26, .93)
    line(s, A[0], A[1], B[0], B[1], "E9EEF4", 2.6, name="Door handle")
    oval(s, A[0] - .035, A[1] - .035, .07, .07, fill="FFFFFF", name="Door handle end")


def draw(s, c):
    n = mark(s)
    rect(s, 0, 0, 13.333, 7.5, fill=[(0, WHITE), (16, WHITE), (48, "E7F2FB"), (100, "C2DDF3")], ang=0 if c["scene"] == "hub" else 25, name="Page fade")
    (hub if c["scene"] == "hub" else door)(s, c)
    grouped(s, n, "Corner view scene")
    icon(s, "house", 12.77, .14, .22, color=MID, weight=1.8)
    put(s, .37, .56, 4.6, .46, c["firm"], 26, "10141A", True, name="Firm name", anchor="m")
    k = c["title"].count("\n") + 1
    pt = 36
    h = k * pt * 1.2 / 72
    top = 4.42 - (h + .62) / 2 + .20
    put(s, .37, top - .62, 2.4, .76, c["no"], 46, MID, True, name="Section number", anchor="m")
    big_title(s, .35, top + .20, 5.6, h + .03, c["title"], pt, "2B2F36", False, LIGHT, gap=1.0, anchor="m")


make("iso_scene_divider", draw, [CONTENT, ALT, STRESS], os.path.dirname(os.path.abspath(__file__)), NOTES)
