"""Road ribbon cover. A thick ribbon with a thin white line climbs from the foot of the page, bends round a corner and leaves at the
right, and holds a dark night scene inside its curve: a lit floor grid, a folded path that climbs to an arrow, standing screens,
coins, a cut pie and small dials. The left side is white with a faint net of points, and carries the firm name, the title, two lines
and the date. "scene": "growth" (the climbing path) or "city" (lit towers on a plate). All native shapes, in named groups."""
import os, sys
sys.path[:0] = [os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "..", "tool", "kits")]
from av_frames_ribbon import *

CONTENT = {"firm": "Firm Name", "tag": "One line under the name", "title": "Repair Shops:", "sub": "Why Owners Keep Their\nMachines for Longer", "date": "Month Year", "scene": "growth"}
ALT = {"firm": "Firm Name", "tag": "", "title": "Next Cities", "sub": "Where Demand Will Come From\nand Who Will Build", "date": "Month Year", "scene": "city"}
STRESS = {"firm": "Longer Firm Name", "tag": "One line under the firm name", "title": "Industrial\nServices:", "sub": "How Smaller Operators Win\nNational Accounts in Three\nYears", "date": "Report twelve, Month Year", "scene": "growth"}
NOTES = "Road ribbon cover. scene: growth or city. Title 1 or 2 lines of up to 12 letters, line under it 1 to 3 lines of up to 27 letters."

PATH = [(4.22, 7.62), (4.62, 6.75), (5.22, 5.55), (5.58, 4.35), (5.70, 3.05), (5.60, 1.90), (5.66, 1.10), (6.15, .50), (7.00, .25), (8.10, .29), (9.60, .64), (11.40, 1.25), (13.60, 2.28)]
CY1, CY2 = "6DB4F5", "2F7FD6"


def floor(s, I):
    A, D = [], []
    for k in range(-9, 13):
        (D if k % 3 == 1 else A).append([I.p(k * .95, -9), I.p(k * .95, 9)])
        (D if k % 3 == 0 else A).append([I.p(-9, k * .95), I.p(12, k * .95)])
    multi(s, A, close=False, line="4FA3F5", lw=.8, line_alpha=58, name="Floor grid")
    multi(s, D, close=False, line="8CC8FF", lw=.8, line_alpha=74, dash="dash", name="Floor grid dashed")
    rect(s, 4.0, 0, 9.333, 7.5, fill=[(0, "01050D", 100), (22, "020A18", 96), (38, "031026", 62), (56, "05193A", 20), (70, "05193A", 0), (100, "05193A", 0)], ang=90, name="Night at the top")


def lights(s, I, pts):
    for x, y, r in pts:
        flare(s, *I.p(x, y), r)


def side_kit(s, I, first=0):
    """the small things that float at the right of the main object"""
    M = I.pane(3.75, 4.75, 1.25, 1.20, .56, .03, .06, face=[(0, "2C84DC", 92), (100, "15508F", 92)], rim="8CC8FF", side="0E3C70", name="Label panel")
    multi(s, [[M(a, b), M(a + w, b), M(a + w, b + .035), M(a, b + .035)] for a, w in ((.12, .40), (.66, .40)) for b in (.13, .23, .33, .43) if (a, b) != (.66, .43)], fill="DCEEFF", alpha=95, name="Label lines")
    for k, (v, c) in enumerate(((.40, tint(TEAL, .25)), (.72, AMBER), (.90, tint(VIOLET, .30)))):
        if k >= first:
            I.dial(4.35, 4.02 + k * .55, .62, .215, v, c)
    I.dial(3.30, 5.45, 2.35, .42, .68, AMBER, w=.24, balpha=40)
    I.dial(3.30, 5.45, 2.35, .42, .30, tint(CORAL, .10), w=.24, balpha=0)


def growth(s, I):
    # far screen with a soft copy behind it
    I.pane(-.72, 3.10, 1.62, 1.75, 1.50, .03, .04, face=[(0, "3A93EA", 45), (100, "3A93EA", 45)], rim="7CC0FF", side="1D5CA0", name="Screen echo")
    M = I.pane(-.45, 3.00, 1.49, 1.75, 1.50, .04, .04, name="Screen")
    head_bar(I, M, 1.75, 1.50, "2F7FD6", .11)
    chart_on(I, M, 1.75, 1.32, "area", VIOLET, HUE["amber"][2])
    flare(s, *M(1.75, 1.50), .50)
    # a loose line of points on the floor grid
    v = [(0, .62), (.24, .40), (.46, .52), (.72, .22), (.98, .34), (1.22, .06)]
    N = lambda a, b: I.q(-.35, 1.75 + a, .55 + b)  # noqa: E731
    poly(s, [N(*q) for q in v] + [N(1.22, -.10), N(0, -.10)], fill=[(0, "3A93EA", 70), (100, "3A93EA", 14)], ang=90, name="Loose area")
    poly(s, [N(a, b + .22) for a, b in v], close=False, line="7CC0FF", lw=1.0, name="Loose line")
    multi(s, [[N(a + .035 * math.cos(math.radians(q)), b + .22 + .035 * math.sin(math.radians(q))) for q in range(0, 360, 36)] for a, b in v], fill="0A2F5E", line="BFE0FF", lw=1.0, name="Loose points")
    # a wave of light behind the path
    for x, a, b, h in ((1.90, VIOLET, "2F6FB3", 1.15), (2.30, "7CD5CB", TEAL, .72)):
        run = spline([(.20, .02), (.36, .22 * h), (.55, .66 * h), (.80, .52 * h), (1.12, h), (1.40, .78 * h), (1.75, .24 * h)], 8)
        poly(s, [I.q(x, 3.55 + p, .10 + q) for p, q in run] + [I.q(x, 5.30, .02), I.q(x, 3.75, .02)], fill=[(0, a, 92), (100, b, 16)], ang=100, name="Light wave")
    # the climbing path, with something tall on every landing
    I.cast([(.75, 0), (1.95, 0), (1.95, -.95), (.75, -.95)], (.75, -.12), name="Path shadow")
    I.climb([(.0, .34), (.95, .34), (1.75, 1.16), (2.45, 1.16), (3.20, 1.98), (3.85, 1.98), (5.10, 3.34)], .75, 1.95)
    I.coins(1.55, -.30, .34, .27, 5, .10)
    G = Stage(s, *I.p(0, 0, 1.16), I.u)
    G.cast([(1.02, -2.34), (1.62, -2.34), (1.62, -1.86), (1.02, -1.86)], (.30, -.05), alpha=40)
    G.tower(1.02, -2.38, .58, .52, 1.42, "14335C", "FFD98A", 6, 3, 3)
    G = Stage(s, *I.p(0, 0, 1.98), I.u)
    G.cast([(1.56, -3.60), (1.74, -3.60), (1.74, -3.44), (1.56, -3.44)], (.36, -.05), alpha=40)
    G.turbine(1.68, -3.50, 0, 1.80, .68, 14)
    # a tablet that stands at the left
    I.cast([(-1.21, -.32), (-1.05, -.32), (-1.05, -2.52), (-1.21, -2.52)], (.42, -.02), name="Tablet shadow")
    M = I.pane(-1.05, .32, .06, 2.20, 1.62, .16, .16, face=[(0, "FFFFFF"), (100, "D5E4F6")], rim="FFFFFF", side="8AA6C9", lw=1.3, name="Tablet")
    W = lambda a, b: M(.18 + a, .13 + b)  # noqa: E731
    poly(s, [W(a, b) for a, b in _round(1.84, 1.36, .06)], fill=[(0, "4DA0F0"), (60, "1F67B8"), (100, "123F78")], ang=60, name="Tablet screen")
    v = [(.12, .18), (.38, .42), (.62, .36), (.88, .70), (1.12, .66), (1.32, .98)]
    multi(s, [[W(.10, .16 + .21 * k), W(1.24, .16 + .21 * k)] for k in range(5)], close=False, line="FFFFFF", lw=.5, line_alpha=38, name="Screen grid")
    poly(s, [W(*p) for p in v], close=False, line="FFFFFF", lw=2.0, name="Screen line")
    multi(s, [[W(a + .036 * math.cos(math.radians(q)), b + .036 * math.sin(math.radians(q))) for q in range(0, 360, 30)] for a, b in v], fill="1F67B8", line="FFFFFF", lw=1.3, name="Screen points")
    I.dial(-1.05, .32 + .18 + 1.60, 1.24, .16, .65, AMBER, balpha=40)
    I.dial(-1.05, .32 + .18 + 1.60, .80, .16, .40, tint(CORAL, .15), balpha=40)
    flare(s, *M(2.20, 1.62), .62)
    # four small tiles, clear of the tablet
    for i in range(2):
        for j in range(2):
            m = I.pane(-.15, -1.62 + i * .50, .04 + j * .47, .43, .40, .02, .03, face=[(0, "2C84DC", 84), (100, "123F78", 84)], rim="7CC0FF", side="0E3C70", name="Small tile")
            if (i, j) == (0, 0):
                multi(s, [[m(.09 + .08 * k, .08), m(.14 + .08 * k, .08), m(.14 + .08 * k, .13 + .055 * k), m(.09 + .08 * k, .13 + .055 * k)] for k in range(4)], fill=HUE["amber"][2], name="Tile bars")
            elif (i, j) == (1, 1):
                poly(s, [m(.08, .12), m(.17, .21), m(.25, .17), m(.35, .29)], close=False, line="8FE0D6", lw=1.4, name="Tile line")
            else:
                multi(s, [[m(.215 + r * math.cos(math.radians(q)), .20 + r * math.sin(math.radians(q))) for q in range(0, 360, 24)] for r in (.115, .05)], line="DCEEFF", lw=1.1, name="Tile rings")
    # a tall server tower in front of the tablet, coins, a truck and a cut pie with a tower on it
    I.cast([(.40, .46), (.98, .46), (.98, 1.04), (.40, 1.04)], (.50, -.10), name="Server shadow")
    I.rack(.40, .46, 0, .58, .58, 1.80, 9)
    I.cast([(2.46, -.10), (3.10, -.10), (3.10, .52), (2.46, .52)], (.50, -.10), name="Coin shadow")
    I.coins(2.78, .20, 0, .36, 6, .115)
    I.truck(2.54, -2.78)
    X, Y = I.p(4.55, -2.30)
    I.cast([(4.55 + .96 * math.cos(math.radians(q)), -2.30 + .96 * math.sin(math.radians(q))) for q in range(0, 360, 20)], (.36, -.06), name="Pie shadow")
    I.ring(4.55, -2.30, .0, .001, .98, .30, [(26, "DDE7F3", 0), (34, TEAL, 0), (16, AMBER, 0), (24, "2F6FB3", .0)], name="Pie")
    I.coins(4.28, -1.92, .30, .20, 4, .085)
    G = Stage(s, *I.p(0, 0, .30), I.u)
    G.tower(4.42, -2.78, .50, .50, 1.55, "14335C", "FFD98A", 7, 3, 8)


def city(s, I):
    I.cast([(.10, -4.55), (4.10, -4.55), (4.10, -.55), (.10, -.55)], (.42, -.06), name="Plate shadow")
    I.solid(.10, -4.55, .02, 4.0, 4.0, .16, "1B4B86", rim="8CC4F5", name="City plate")
    I.solid(.22, -4.43, .18, 3.76, 3.76, .05, "2F7FD6", top="8FC1F2", name="City plate top")
    I.cast([(-1.11, -.45), (-1.05, -.45), (-1.05, -2.35), (-1.11, -2.35)], (.34, -.02), name="Screen shadow")
    M = I.pane(-1.05, .45, .06, 1.9, 1.45, .06, .06, name="Screen")
    head_bar(I, M, 1.9, 1.45, "2F7FD6", .12)
    chart_on(I, M, 1.9, 1.27, "bars", AMBER, "A9CDF3")
    flare(s, *M(1.9, 1.45), .52)
    G = Stage(s, I.ox, I.oy - .23 * I.u, I.u)
    tops = []
    for a in range(4):
        for b in range(4):
            x, y = .36 + a * .93, -4.29 + b * .93
            h = [[3.2, 2.5, 1.7, 1.15], [2.6, 3.9, 2.1, 1.3], [1.5, 2.2, 1.35, 0], [1.1, .85, 0, 0]][a][b]
            if not h:
                continue
            G.cast([(x, y), (x + .68, y), (x + .68, y + .68), (x, y + .68)], (.20, -.03), alpha=36)
            G.tower(x, y, .68, .68, h, "18487F" if (a + b) % 2 else "215A9C", "FFD98A" if (a * 3 + b) % 4 == 1 else "BFE0FF", max(3, int(h * 3.6)), 3, a * 7 + b)
            tops.append((x + .34, y + .34, h))
    G.coins(2.56, -1.15, 0, .30, 4, .10)
    G.solid(3.10, -1.45, 0, .55, .55, .42, TEAL, name="Teal block")
    G.coins(3.50, -2.10, 0, .24, 3, .10)
    hi = max(tops, key=lambda q: q[2])
    P0 = G.p(*hi)
    for P1, up in ((M(1.9, 1.45), .5), (I.q(3.75, 5.2, 1.81), .9)):
        fade_line(s, bez(P0, (P0[0] + (P1[0] - P0[0]) * .25, P0[1] - .55), (P1[0] - (P1[0] - P0[0]) * .12, P1[1] - up), P1), "BFE0FF", 1.4, ((0, 95), (50, 55), (100, 95)), name="Link")
        flare(s, *P1, .26)
    flare(s, *P0, .50)
    I.cast([(1.60, .85), (2.30, .85), (2.30, 1.50), (1.60, 1.50)], (.45, -.08), name="Coin shadow")
    I.coins(1.95, 1.18, 0, .38, 5, .115)


def draw(s, c):
    n = mark(s)
    rect(s, 4.0, 0, 9.333, 7.5, fill=[(0, "01050D"), (30, "03112A"), (58, "07305F"), (82, "0C4A8C"), (100, "0F5AA8")], ang=82, name="Night")
    for x, y, w_, h_, c_, al, bl in ((4.9, 4.3, 7.6, 4.6, "1E7FE0", 58, 95), (6.6, 5.7, 4.2, 2.6, "56B4FF", 62, 70)):
        soft(oval(s, x, y, w_, h_, fill=c_, alpha=al, name="Pool of light"), bl)
    I = Stage(s, 6.70, 5.92, .76, edge="CFE6FF")
    floor(s, I)
    lights(s, I, [(0, 1.9, .30), (1.9, .95, .24), (.95, 1.9, .16), (4.75, -.95, .30), (5.7, -3.8, .24), (1.9, 0, .22), (6.65, -1.9, .20), (-1.9, -2.85, .24), (-3.8, -2.85, .16), (2.85, -7.6, .22), (4.75, .95, .18)])
    side_kit(s, I, 1 if c["scene"] == "city" else 0)
    (city if c["scene"] == "city" else growth)(s, I)
    grouped(s, n, "Night scene")
    m = mark(s)
    PATH_S = spline(PATH)
    P = smooth(even(PATH_S))
    poly(s, [(-.02, 7.52)] + P + [(13.6, -.02), (-.02, -.02)], fill="FFFFFF", name="White page")
    k = c["title"].count("\n") + 1
    j = c["sub"].count("\n") + 1
    pt = 42 if k == 1 else 38
    h = k * pt * 1.2 * .9 / 72 + .05
    top = 4.98 - h if k == 1 else 4.72 - h
    y = 5.22 if k == 1 else 4.92
    keep = [(.30, .30, .55 + max(width(c["firm"], 30, True), 1.9), 1.15), (.30, top - .02, max(.4 + max(width(q, pt, True) for q in c["title"].split("\n")), .4 + max(width(q, 21) for q in c["sub"].split("\n"))) + .1, y + j * .41 + .08), (.3, 6.38, 2.9, 6.84)]
    mesh(s, (.0, .0, 5.2, 7.5), 120, 11, away=-1, keep=keep)
    grouped(s, m, "White side")
    m = mark(s)
    road(s, PATH_S, [(0, .30), (.17, .27), (.34, .19), (.44, .21), (.60, .42), (.72, .42), (.84, .36), (1, .40)], [(0, "2F7FD6"), (30, "1F5FAB"), (60, "123F78"), (100, "0B2A4A")], 300, 2.0, name="Road ribbon")
    grouped(s, m, "Road")
    put(s, .36, .36, 3.3, .52, c["firm"], 30, "10141A", True, name="Firm name", anchor="m")
    if c.get("tag"):
        put(s, .36, .90, 3.2, .22, c["tag"], 10, "4A5565", name="Line under the name", anchor="m")
    big_title(s, .36, top, 4.3, h, c["title"], pt, "23272D", True, gap=.9, anchor="b")
    put(s, .37, y, 4.2, j * .41 + .05, c["sub"], 21 if j < 3 else 20, "23272D", name="Subtitle", font=LIGHT, gap=.98)
    put(s, .37, 6.42, 3.6, .36, c["date"], 16, MID, True, name="Date", anchor="m")


from av_frames_ribbon import _round  # noqa: E402

make("road_ribbon_cover", draw, [CONTENT, ALT, STRESS], os.path.dirname(os.path.abspath(__file__)), NOTES)
