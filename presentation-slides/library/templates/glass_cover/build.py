"""Glass cover. A page wide blue light, fine circuit lines that run off in slanted directions, and one see-through glass object on a
layered round plinth at the right. Firm name, a large title with a fade inside the letters, a subtitle and a barred date at the left.
A white foot strip with a raised tab closes the page. "object": "towers" (a glass city block with lit floors), "cabinet" (one tall
glass case with trays) or "bars" (glass columns that grow). All native shapes, in one group."""
import os, sys
sys.path[:0] = [os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "..", "tool", "kits")]
from av_frames_case import *

CONTENT = {"firm": "Firm Name", "title": "Spare Parts", "sub": "How the Right Bolt Finds You", "date": "Month Year", "object": "cabinet", "light": "violet", "seed": 4}
ALT = {"firm": "Firm Name", "title": "Smart Cities", "sub": "Streets That Run on Less", "date": "Month Year", "object": "towers", "light": "blue", "seed": 9}
STRESS = {"firm": "Longer Firm Name", "title": "Weather and\nHarvest Data", "sub": "What Growers Pay For, and Why", "date": "Report twelve, Month Year", "object": "bars", "light": "violet", "seed": 15}
NOTES = "Glass cover. object: towers, cabinet or bars. light: violet (violet and ice blue play in the glass) or blue. Title 1 or 2 lines of up to 16 letters, subtitle one line of up to 32 letters. Change seed for other light lines."
CX, CY = 8.79, 5.48                               # where the plinth stands


def cabinet(s, seed):
    I = Case(s, CX, CY - .12, 1.0)
    z = round_plinth(s, I, CX, CY)
    b = (-.735, -.735, z, 1.47, 1.47, 2.95)
    soft(poly(s, [I.p(-.82, .86, z), I.p(.88, .86, z), I.p(.88, -.82, z), I.p(-.735, -.735, z)], fill="2A5596", alpha=66, name="Case shade"), 6)
    I.shell_back(*b)
    n = 5
    g = (2.95 - .36) / n
    for k in range(n):
        I.drawer(b[0], b[1], z + .20 + k * g, 1.47, 1.47, g, level=k)
    I.shell_front(*b)
    I.screen(.735, .30, -.34, z + 1.62, .56)


def towers(s, seed):
    I = Case(s, CX, CY - .12, 1.0)
    z = round_plinth(s, I, CX, CY)
    for x, y, w, h, n in ((-.92, -.78, .80, 2.20, 4), (.02, -.92, .84, 3.45, 7), (-.92, .10, .80, 1.42, 2), (.04, .02, .90, 2.55, 5)):
        soft(poly(s, [I.p(x - .04, y + w + .08, z), I.p(x + w + .08, y + w + .08, z), I.p(x + w + .08, y - .04, z), I.p(x, y, z)], fill="2A5596", alpha=60, name="Tower shade"), 5)
        I.shell_back(x, y, z, w, w, h, "Tower")
        g = (h - .22) / n
        for k in range(n):
            I.drawer(x, y, z + .13 + k * g, w, w, g, m=.10, lean=.07, blocks=False, level=k)
        for k in range(n):
            zz = z + .13 + k * g
            for q, c in ((.16, "6F9BDD"), (.50, "86ADE6")):
                I.cube(x + w - .26, y + w * q, zz, .17, w * .25, g * .56, c, name="Inner block")
        I.shell_front(x, y, z, w, w, h, .085, .08, "Tower")
    I.screen(.94, .70, .18, z + 1.30, .46)


def bars(s, seed):
    I = Case(s, CX, CY - .12, 1.0)
    z = round_plinth(s, I, CX, CY)
    for k, (h, y) in enumerate(((3.45, -1.00), (2.65, -.49), (1.90, .02), (1.15, .53))):
        soft(poly(s, [I.p(-.48, y + .52, z), I.p(.52, y + .52, z), I.p(.52, y - .02, z), I.p(-.44, y, z)], fill="2A5596", alpha=60, name="Column shade"), 5)
        I.shell_back(-.44, y, z, .88, .46, h, "Column")
        c = mix(LIT, "6FA3E6", k * .22)
        I.cube(-.36, y + .07, z + .07, .72, .33, h * .70, c, 96, name="Level")
        I.shell_front(-.44, y, z, .88, .46, h, .075, .07, "Column")


def draw(s, c):
    n = mark(s)
    violet = c.get("light") == "violet"
    mood(1. if violet else 0.)
    rect(s, 0, 0, 13.333, 7.5, fill=[(0, "A9A5EA"), (24, "BAB4EF"), (46, "C3C6F1"), (68, "BBD3F1"), (100, "9CC3EA")] if violet else
         [(0, "7FA3DD"), (22, "9DBBE9"), (46, "B9D0F2"), (66, "C3DAF5"), (100, "9CC0EC")], ang=30, name="Page light")
    glow_at(s, "FFFFFF", 66, 40, 34, 44, "Light behind the object")
    k = c["title"].count("\n") + 1
    pt = 58 if k == 1 and width(c["title"], 58, True) < 5.4 else 48
    sp = 32 if width(c["sub"], 32) < 5.7 else 28
    far = .75 + max([width(t, pt, True) for t in c["title"].split("\n")] + [width(c["sub"], sp)])
    keep = (.55, 1.50, far + .16, 5.12 if k == 1 else 5.42)
    runs, dots = fan(s, CX, CY, keep, c["seed"])
    small_marks(s, runs, dots, keep, c["seed"])
    {"towers": towers, "cabinet": cabinet, "bars": bars}[c["object"]](s, c["seed"])
    grouped(s, n, "Glass scene")
    foot_tab(s, WHITE, y=7.30, up=.385, x0=11.36, x1=11.72)
    top = 2.62 if k == 1 else 2.42
    put(s, .75, top - .92 if k == 1 else top - .72, 6, .5, c["firm"], 26, "10141A", True, name="Firm name", anchor="m")
    h = k * pt * 1.2 * .9 / 72
    big_title(s, .72, top, 6.0, h, c["title"], pt, "2A3442", True, gap=.9, anchor="m", stops=[(0, "1E2733"), (60, "4A5B72"), (100, "566982")])
    put(s, .73, top + h + .04, 6.3, .56, c["sub"], sp, "3B4A60", name="Subtitle", anchor="m", font=FONT)
    y = max(4.65, top + h + .95)
    rect(s, .76, y, .042, .31, fill=NAVY, name="Date bar")
    put(s, .91, y, 4, .31, c["date"], 18, "3A4657", name="Date", anchor="m", font=LIGHT)


make("glass_cover", draw, [CONTENT, ALT, STRESS], os.path.dirname(os.path.abspath(__file__)), NOTES)
