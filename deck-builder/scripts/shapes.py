"""Charts and solids that were drawn for real decks and worked. Run it to see all of them with sample data: python shapes.py <folder>

  from shapes import *          (it brings studio.py with it)

Each function takes the page, a place in inches and raw numbers. It works out its own scale from the height that you give, so labels keep
clear of the heading above and of the words below. Use one when its FORM is your point. Change it when your facts need something else, and
draw something new when none fits: copy the function into your deck.py and work on it there. Never use one main chart twice in a deck.

  chart               use it when the point is
  price_steps         things that get better and dearer, each with a real part drawn on a plinth
  ticks               one share, small, beside other facts (20 marks, each is 5%)
  to_scale            two sizes that nobody can picture (a hair against a cut)
  eras                many years with a fall in them, and what the same fall would take away today
  swing               who lost and who won, year by year, from one zero line
  share_area          one share over many years, with only the turning points named
  pieces_and_money    few pieces take much of the money: real pieces on one side, coins on the other
  two_paths           a level that ends early or late, with plans on the same years under it
  tanks               what plants could make, can make now, and aim for, beside the whole market
  later_range         size today and in some years, from a slow and a fast forecast
  dumbbells           margins of some firms, with the reason beside each and last year where it is known
  pillars             price of one piece, with the part that the maker keeps
  road                a last page: what comes soon and what comes later, on one arrow

  solids for Iso      shaft, plate, housing, turbine, machine, panel          for a page: coin, seat
  shift(p, dx)        the same page, but everything lands dx inches to the side. It swaps the main and the side exhibit in one line
  add_up(parts, total) labels with enough decimals that the shown parts add to the shown total
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from studio import *
from studio import Page as _Page

MINUS = "\u2212"


# ---------------------------------------------------------------- helpers
class shift:
    """The same page, with everything drawn dx inches to the side. p2 = shift(p, -4.3)"""

    def __init__(s, p, dx):
        s.__dict__.update(p=p, dx=dx)

    def __getattr__(s, n):
        a, dx = getattr(s.p, n), s.dx
        if n in ("text", "rect", "bar", "oval", "head", "drum", "figure", "iso"):
            return lambda x, *r, **k: a(x + dx, *r, **k)
        if n in ("logo", "world", "picture", "icon", "chart"):
            return lambda f, x, *r, **k: a(f, x + dx, *r, **k)
        if n in ("poly", "path", "tube"):
            return lambda q, *r, **k: a([(u + dx, v) for u, v in q], *r, **k)
        if n == "line":
            return lambda x0, y0, x1, y1, *r, **k: a(x0 + dx, y0, x1 + dx, y1, *r, **k)
        return a


def add_up(parts, total=None, most=3):
    """Labels for parts and their total. 14.79 and 21.63 printed as 15 and 22 under a total of 36 look like a wrong sum. This adds decimals
    until the shown parts give the shown total. Returns (labels, total label)."""
    total = sum(parts) if total is None else total
    for n in range(most + 1):
        if abs(sum(round(v, n) for v in parts) - round(total, n)) < 10 ** -(n + 3):
            return [f"{v:,.{n}f}" for v in parts], f"{total:,.{n}f}"
    raise SystemExit(f"STOP: {parts} do not add to {total}. Say on the page why, or fix the numbers.")


def signed(v, n=1):
    return f"{'' if round(v, n) == 0 else '+' if v > 0 else MINUS}{abs(v):,.{n}f}"


def seat(p, cx, y, w, alpha=30):
    """The soft shadow that a drum stands on. Draw it before the drum. Without it the drum floats."""
    return p.soft_edge(p.oval(cx + .08, y + .04, w * .62, dark(p.main, .4), ry=w * .24, alpha=alpha, name="Floor shadow"), 7)


def coin(p, cx, y, c, w=.44):
    p.drum(cx, y, w, .062, c, tilt=.17, name="Coin")


# ---------------------------------------------------------------- solids. q = p.iso(x, y, k); z is the height that they stand on
def shaft(q, z, c):
    for a, r, l in ((.02, .13, .22), (.24, .21, .34), (.58, .28, .12), (.70, .17, .28)):
        q.rod(a, .5, z + .29, r, l, c, "x", "Shaft")


def plate(q, z, c):
    q.box(.1, .1, z, .8, .8, .17, c, "Plate")
    for u, v, r in ((.25, .25, .075), (.75, .25, .075), (.25, .75, .075), (.75, .75, .075), (.5, .5, .17)):
        q.p.poly(q.ring(u, v, z + .171, r), [(0, dark(c, .6)), (100, dark(c, .2))], ang=60, name="Hole")


def housing(q, z, c):
    q.box(.1, .12, z, .8, .72, .62, c, "Housing")
    for u, r in ((.34, .19), (.70, .115)):
        q.p.poly(q.ring(u, .841, z + .33, r + .05, "y"), light(c, .45), name="Bore rim")
        q.p.poly(q.ring(u, .842, z + .33, r, "y"), [(0, dark(c, .7)), (100, dark(c, .25))], ang=50, name="Bore")


def turbine(q, z, c, x=.5, y=.5, R=.56, blades=13):
    q.rod(x, y, z, R * .45, .16, dark(c, .1), name="Hub")
    for a in sorted(range(blades), key=lambda a: math.cos(6.283 * a / blades) + math.sin(6.283 * a / blades)):      # the far blades first
        t = 6.283 * a / blades
        f, lum = [(R * .42, t, .02), (R, t + .30, -.02), (R, t + .62, .20), (R * .42, t + .34, .18)], .5 + .5 * math.cos(t + 2.4)
        q.face([(x + r * math.cos(u), y + r * math.sin(u), z + h) for r, u, h in f], [(0, light(c, .50 * lum + .08)), (100, dark(c, .30 * (1 - lum)))], 40, "Blade")
    q.rod(x, y, z + .12, R * .34, .14, light(c, .12), name="Hub cap", hole=R * .13)


def machine(q, x, y, c, z=0):
    q.box(x, y, z, .9, .8, .22, c, "Machine base")
    q.box(x + .05, y + .15, z + .22, .28, .5, .75, c, "Machine column")
    q.box(x + .33, y + .22, z + .62, .42, .36, .3, c, "Machine head")


def panel(q, x, y, z, c, k=1.0):
    """A screen with four keys, for a controller or a computer."""
    q.box(x, y, z, .13 * k, .85 * k, .72 * k, c, "Panel")
    X = x + .13 * k + .002

    def f(a, b, u, v, col, n):
        q.face([(X, y + a * k, z + u * k), (X, y + b * k, z + u * k), (X, y + b * k, z + v * k), (X, y + a * k, z + v * k)], col, 60, n)
    f(.08, .77, .30, .65, [(0, "FFFFFF"), (100, light(c, .75))], "Screen")
    for i in range(4):
        f(.10 + i * .175, .22 + i * .175, .08, .20, light(c, .7), "Key")


# ---------------------------------------------------------------- charts
def price_steps(p, x, y, w, h, items):
    """items: (name, second line, lowest price, highest price, solid or None, bright). Each price bar floats from lowest to highest on one scale."""
    n, step = len(items), w / len(items)
    by = y + h - .62                                              # the base line. Names stand under it, parts stand above it
    sc = (by - y - .36) / max(i[3] for i in items)
    k = min(1.0, (by - y) / 2.0, step / 3.0)
    for i, (name, sub, lo, hi, solid, bright) in enumerate(items):
        x0 = x + i * step
        q = p.iso(x0 + .87 * k + .04, by - 1.09 * k, k)             # the lowest corner of the plinth is .09 above the line, so it never covers a name
        q.ground(.05, .05, 1.1, 1.1, 30, 9)
        q.box(0, 0, 0, 1, 1, .16, p.main if bright else p.s2, "Plinth")
        if solid:
            solid(q, .16 if solid is not turbine else .22, p.lit if bright else p.s1)
        bx = x0 + 1.74 * k + (step - 1.74 * k) * .45
        p.bar(bx - .23, by - hi * sc, .46, (hi - lo) * sc, p.lit if bright else p.main, name="Price range")
        p.text(bx - .65, by - hi * sc - .34, 1.3, .31, f"{lo:,} to {hi:,}", 15, p.lit_ink if bright else p.main, "num", "c", "m")
        p.text(x0, by + .08, step - .12, .27, name, 13.5, p.main, "bold", an="m")
        p.text(x0, by + .35, step - .12, .26, sub, 12, p.soft, an="m")
    p.line(x, by, x + w, by, p.s2, 1)


def ticks(p, x, y, label, share, c=None, lw=1.5):
    """One share as 20 marks. It takes 3.95 in by .3 in."""
    p.text(x, y, lw, .3, label, 12, an="m")
    for t in range(20):
        p.rect(x + lw + .1 + t * .085, y + .06, .055, .18, (c or p.main) if (t + 1) * 5 <= share else p.s4, name="Share mark")
    p.text(x + lw + 1.8, y - .02, .65, .34, f"{share}%", 16, p.main, "num", "r", "m")


def to_scale(p, x, y, big, small, words, r=.37):
    """Two round sizes on one true scale, with one sentence beside them."""
    p.oval(x + r, y + r, r, [(0, p.s4), (100, p.s3)], ang=60, name="Large size")
    p.text(x, y + r - .15, 2 * r, .3, f"{big:g}", 14, p.main, "num", "c", "m")
    p.oval(x + 2 * r + .2, y + r, r * small / big, p.lit, name="Small size")
    p.text(x + 2 * r + .42, y + .03, 3.95 - 2 * r - .42, .7, words, 12, an="m")


def eras(p, x, y, w, h, labels, values, spans, fall=None, again=None, dec=1, step=None):
    """Columns cut into eras. spans: (first, last, name, is it the slump). fall=(top, low): positions of the high and the low, joined by a dashed
    arrow. again="A repeat" (two short words): one more column at the end puts the old fall, in %, on the newest value. It is a test and not a forecast:
    say that beside it. Room for the era names (.32) and the values (.33) is kept free, so nothing meets the heading."""
    n = len(values) + (1 if again else 0)
    gap = .42 if again else 0
    cw = step or (w - gap) / n
    by, bw = y + h - .3, min(.72, cw * .62)
    sc = (by - y - .74) / max(values)
    cx = lambda i: x + cw * (i + .5) + (gap if i >= len(values) else 0)
    slump = {i for a, b, _, s in spans if s for i in range(a, b + 1)}
    for a, b, name, s in spans:
        x0, x1 = cx(a) - cw / 2 + .04, cx(b) + cw / 2 - .04
        if s:
            p.rect(x0, y, x1 - x0, by - y, [(0, p.s5), (100, p.s4)], name="Slump years")
        elif a:
            p.line(x0 - .04, y + .04, x0 - .04, by, dash="dash")
        p.text(x0 + .06, y + .03, x1 - x0 - .06, .28, name, 13, p.main, "bold", an="m")
    for i, v in enumerate(values):
        c = p.s2 if i in slump else p.s1
        p.rect(cx(i) - bw / 2, by - v * sc, bw, v * sc, [(0, c), (100, light(c, .18))], name="Value " + labels[i])
        under = fall and fall[0] < i < fall[1] and (values[fall[0]] - v) * sc < .5         # the fall line would cut this value: put it in the column
        p.text(cx(i) - .5, by - v * sc + (.05 if under else -.33), 1.0, .31, f"{v:,.{dec}f}", 16, p.main, "num", "c", "m")
        p.text(cx(i) - .5, by + .05, 1.0, .25, labels[i], 12.5, an="m", al="c")
    p.line(x, by, x + w, by, p.s2, 1)
    if fall:
        t, l = fall
        keep = values[l] / values[t]
        yt = by - values[t] * sc
        p.path([(cx(t) + bw / 2 + .06, yt + .02), (cx(l), yt + .02), (cx(l), by - values[l] * sc - .42)], p.main, 1.5, "dash", name="Fall")
        p.poly([(cx(l) - .08, by - values[l] * sc - .46), (cx(l) + .08, by - values[l] * sc - .46), (cx(l), by - values[l] * sc - .35)], p.main, name="Fall head")
        p.text((cx(t) + cx(l)) / 2 - .4, yt - .38, 1.0, .36, f"{MINUS}{int((1 - keep) * 100 + .5)}%", 20, p.main, "num", "c", "m")
        if again:
            i, v = len(values), values[-1]
            p.line(cx(i) - cw / 2 - .1, y + .04, cx(i) - cw / 2 - .1, by, dash="dash")
            p.text(cx(i) - cw / 2, y + .03, cw, .28, again, 13, p.main, "bold", an="m")
            p.rect(cx(i) - bw / 2, by - v * sc, bw, v * (1 - keep) * sc, light(p.s1, .9), line=p.s1, lw=1.25, dash="dash", name="Lost in a repeat")
            p.rect(cx(i) - bw / 2, by - v * keep * sc, bw, v * keep * sc, p.s3, name="Left in a repeat")
            for a, b, t_ in ((v, v * keep, f"{MINUS}{v * (1 - keep):,.{dec}f}"), (v * keep, 0, f"{v * keep:,.{dec}f}")):
                p.text(cx(i) - bw / 2, by - (a + b) / 2 * sc - .17, bw, .34, t_, 15, p.main, "num", "c", "m")
    return cx, (lambda v: by - v * sc)


def swing(p, x, y, w, h, labels, a, b, names, slump=None, dec=1):
    """Each year has two bars from one zero line: the change of a (bright) and of b (dark). Give the CHANGES, not the totals.
    slump=(first, last, name) shades those years. The key stands in the top right, so keep the last two bars lower than the tallest."""
    n, cw = len(labels), w / len(labels)
    hi, lo = max(a + b + [0]), min(a + b + [0])
    top, low = y + .34, y + h - .3 - (.3 if lo < 0 else 0)         # room for the highest label, the lowest label and the years
    sc = (low - top) / (hi - lo)
    z = top + hi * sc
    bw = min(.4, cw * .38)
    xc = lambda i: x + cw * (i + .5)
    if slump:
        f, l, name = slump
        p.rect(xc(f) - cw / 2 + .02, y, xc(l) - xc(f) + cw - .04, h, [(0, p.s5), (100, p.s4)], name="Slump years")
        p.text(xc(f) - cw / 2 + .1, y + .04, xc(l) - xc(f) + cw - .2, .27, name, 13, p.main, "bold", an="m")
    for i in range(n):
        for j, (v, c, ci) in enumerate(((a[i], p.lit, p.lit_ink), (b[i], p.main, p.main))):
            bx = xc(i) - bw - .015 + j * (bw + .03)
            p.bar(bx, z - max(v, 0) * sc, bw, abs(v) * sc, c, name=f"{names[j]} {labels[i]}")
            p.text(bx + bw / 2 - .32, z - v * sc - .29 if v >= 0 else z - v * sc + .03, .64, .26, signed(v, dec), 13, ci, "num", "c", "m")
        p.text(xc(i) - .45, y + h - .28, .9, .26, labels[i], 12.5, al="c", an="m")
    p.line(x, z, x + w, z, p.s2, 1.25)
    kx = x + w
    for t, c, ci in ((names[1], p.main, p.main), (names[0], p.lit, p.lit_ink)):
        tw = p.d.wide(t, 13, "bold") + .06
        p.text(kx - tw, y + .04, tw, .27, t, 13, ci, "bold", an="m"); p.rect(kx - tw - .2, y + .1, .14, .14, c, name="Key")
        kx -= tw + .42


def share_area(p, x, y, w, h, labels, values, show, floor=None):
    """One share over many years. show: the positions that get a point and a name. floor: where the plot starts when it is not zero.
    When it is not zero, say that in the measure line."""
    floor = 0 if floor is None else floor
    by = y + h - .3
    sc = (by - y - .4) / (max(values) - floor)
    lx = lambda i: x + .22 + i * (w - .44) / (len(values) - 1)
    ly = lambda v: by - (v - floor) * sc
    p.poly([(lx(i), ly(v)) for i, v in enumerate(values)] + [(lx(len(values) - 1), by), (lx(0), by)], [(0, light(p.lit, .72)), (100, light(p.lit, .95))], name="Share area")
    p.line(x, by, x + w, by, p.s2, 1)
    p.path([(lx(i), ly(v)) for i, v in enumerate(values)], p.lit, 2.5, name="Share line")
    for i in show:
        v = values[i]
        near = [values[j] for j in (i - 1, i + 1) if 0 <= j < len(values)]
        under = all(q > v for q in near) and ly(v) + .4 < by       # a low point gets its name below the line, a high point above it
        p.oval(lx(i), ly(v), .06, p.lit, line="FFFFFF", lw=1.25, name="Share point")
        p.text(lx(i) - .4, ly(v) + .08 if under else ly(v) - .37, .8, .28, f"{v:.0f}%", 14, p.lit_ink, "num", "c", "m")
        p.text(lx(i) - .4, by + .05, .8, .24, labels[i], 11.5, p.soft, al="c", an="m")


def pieces_and_money(p, x, y, w, h, pieces, few, maybe, money, solid=machine, same_count=True):
    """40 small solids in 4 rows, then 100 coins. few: how many of the 40 are bright at most, maybe: how many of those are not sure (pale).
    money: the bright part of every 100 coins. same_count=False when the two sides count different things: then no band joins them, because a
    band says "this flows into that"."""
    rh, cols = h / 4, pieces // 4
    pw = w * .62
    cell = pw / cols
    for r in range(4):
        for c in range(cols):
            i = r * cols + c
            q = p.iso(x + .26 + c * cell, y + r * rh + .47, min(.3, cell * .57))
            q.ground(0, .05, 1.0, .85, 22, 4)
            solid(q, 0, 0, p.main if i >= few else light(p.lit, .55) if i < maybe else p.lit)
    tw = w * .2
    tx = x + w - tw
    if same_count:
        cut, part = y + h * money / 100, y + h * few / pieces
        p.poly(ribbon(x + pw + .05, y, part - .02, tx, y, cut - .02), [(0, light(p.lit, .45)), (100, light(p.lit, .8))], ang=0, name="Band of the few")
        p.poly(ribbon(x + pw + .05, part + .02, y + h, tx, cut + .02, y + h), [(0, p.s3), (100, p.s4)], ang=0, name="Band of the many")
    seat(p, tx + tw / 2, y + h, tw * .9)
    for lv in range(100):
        p.drum(tx + tw / 2, y + h - (lv + 1) * (h - .22) / 100, tw, .03, p.main if lv < 100 - money else p.lit, tilt=.1, name="Coin")
    return tx + tw


def two_paths(p, x, y, w, h, y0, y1, level, start, fast, slow, spans=(), today=None, unit="%"):
    """A level (a duty, a subsidy) that falls to zero in equal yearly steps: in `fast` years or in `slow` years from `start`.
    spans: (from, to, words, bright) are thin bars on the same years, under the chart. If the even steps are your own drawing, say so in the source line."""
    n = len(spans)
    by = y + h - .32 - n * .44
    sc = (by - y - .34) / level
    tx = lambda v: x + .5 + (v - y0) * (w - .7) / (y1 - y0)
    dy = lambda v: by - v * sc
    for v in (0, level / 2):
        p.line(tx(y0), dy(v), tx(y1), dy(v), p.s4 if v else p.s2, .75 if v else 1)
        p.text(x, dy(v) - .14, .42, .28, f"{v:g}{unit}", 11.5, p.soft, al="r", an="m", nums=False)

    def steps(k):
        q = [(y0, level), (start, level)]
        for u in range(k):
            q += [(start + u, level * (k - 1 - u) / k), (start + u + 1, level * (k - 1 - u) / k)]
        return q
    f, s = steps(fast), steps(slow)
    P = lambda q: [(tx(min(a, y1)), dy(b)) for a, b in q]
    p.poly(P(s) + P(f + [(y1, 0)])[::-1], [(0, light(p.lit, .55)), (100, light(p.lit, .82))], ang=0, name="Between fast and slow")
    p.path(P(s), p.lit, 2.25, name="Slow path"); p.path(P(f), p.lit_ink, 2.25, name="Fast path")
    p.text(tx(y0), dy(level) - .32, 3.0, .28, f"{level:g}{unit} today", 13, p.main, "num", an="m")
    xs = tx(start + slow * .5) + .12
    p.text(xs, dy(level * .93), x + w - xs, .52, [(f"If the cut takes {slow} years", dict(k="bold", c=p.lit_ink)), f"nothing is left from {start + slow - 1}"], 13)
    x0 = tx(today or y0) + .15                                     # clear of the today line
    p.text(x0, dy(level * .32) - .1, tx(start + fast * .5) - x0, .52, [(f"If it takes {fast} years", dict(k="bold", c=p.lit_ink)), f"none from {start + fast - 1}"], 13, an="m")
    for v in range(y0, y1 + 1, 2):
        p.text(tx(v) - .4, by + .05, .8, .24, str(v), 11.5, p.soft, al="c", an="m")
    for i, (a, b, t, on) in enumerate(spans):
        yy = by + .42 + i * .44
        p.bar(tx(a), yy, tx(b) - tx(a), .27, p.main if on else p.s2, name="Period")
        p.text(tx(b) + .14, yy - .01, x + w - tx(b) - .14, .29, t, 13, p.main, "bold", an="m")
    if today:                                                      # the word stands at the top, between the level and the first line, clear of the bars
        p.line(tx(today), dy(level) + .06, tx(today), y + h, p.ink, 1, "dash", name="Today line")
        p.text(tx(today) + .07, dy(level) + .08, .7, .22, "Today", 11.5, p.ink, "bold", an="m")


def tanks(p, x, y, w, h, rows, market, market_words="bought a year", parts_words="from these plants"):
    """rows: (name, before, after, built). built=True draws the new part as a solid, False draws it dashed, because it is only a target.
    The large tank at the right is the whole market, with the new parts of all rows inside it. All tanks have one scale.
    Two rows need a width of 8 in or more."""
    by, big = y + h - .22, 1.55
    sc = (by - y - .3) / market
    step = (w - big - 1.3) / len(rows)

    def mark(cx, tw, v, t, c, k="body"):
        p.path([(cx + tw / 2 + .03, by - v * sc), (cx + tw / 2 + .2, by - v * sc)], p.s2, 1, name="Tick")
        p.text(cx + tw / 2 + .26, by - v * sc - .14, step - tw - .3, .28, t, 12.5, c, k, an="m")
    for i, (n, old, new, built) in enumerate(rows):
        tw = 1.2
        cx = x + i * step + tw / 2 + .04
        seat(p, cx, by, tw)
        p.drum(cx, by - new * sc, tw, new * sc, p.s3 if built else p.s1, dash=None if built else True, name="New part")
        p.drum(cx, by - old * sc, tw, old * sc, p.s2, name="Before")
        p.text(cx - .6, by - (new + old) / 2 * sc - .1, 1.2, .3, f"+{new - old:,}", 15, p.main, "num", "c", "m")
        mark(cx, tw, new, f"{new:,} " + ("now" if built else "target"), p.main, "bold"); mark(cx, tw, old, f"{old:,} " + ("before" if built else "today"), p.soft)
        p.text(x + i * step, by - max(r[2] for r in rows) * sc - .66, step - .1, .28, n, 13.5, p.main, "bold", an="m")
    add = sum(b - a for _, a, b, _ in rows)
    cx = x + w - big / 2 - 1.0
    seat(p, cx, by, big)
    p.drum(cx, by - market * sc, big, market * sc, p.s3, name="Market"); p.drum(cx, by - add * sc, big, add * sc, p.main, name="New parts together")
    p.text(cx - .72, by - (market + add) / 2 * sc - .25, 1.44, .62, [(f"{market:,}", dict(pt=18, k="num", c=p.main)), (market_words, dict(pt=12))], al="c", an="m")
    p.text(cx - .72, by - add / 2 * sc - .22, 1.44, .56, [(f"{add:,}", dict(pt=18, k="num")), (parts_words, dict(pt=12))], c="FFFFFF", al="c", an="m")
    p.text(cx + big / 2 + .14, by - add / 2 * sc - .3, .86, .6, [(f"{int(add / market * 100 + .5)}%", dict(pt=18, k="num")), "of it"], 12.5, p.main, an="m")


def later_range(p, x, y, w, h, groups, years, now="Today", later="later"):
    """groups: (name, size today, slow growth %, fast growth %) or (name, size, None, None) when no forecast exists. The dashed top is the fast
    forecast. Sizes are on one scale, so a small fast group stays small, and that is the point of this chart."""
    up = lambda v, g: v * (1 + g / 100) ** years
    hi = max(up(v, b) if b is not None else v for _, v, _, b in groups)
    by, step = y + h - .84, w / len(groups)
    sc = (by - y - .4) / hi
    p.line(x, by, x + w, by, p.s2, 1)
    for i, (n, v, a, b) in enumerate(groups):
        x0, c = x + i * step + .1, p.s1 if i else p.main
        p.bar(x0, by - v * sc, .6, v * sc, c, name="Today")
        p.text(x0 - .2, by - v * sc - .36, 1.0, .32, f"{v:g}", 15, p.main, "num", "c", "m")
        p.text(x0 - .2, by + .05, 1.0, .25, now, 12, p.soft, al="c", an="m")
        if a is not None:
            s, f, x2 = up(v, a), up(v, b), x0 + 1.02
            p.poly([(x0 + .6, by - v * sc), (x2, by - f * sc), (x2, by - s * sc)], light(c, .86), name="Growth")
            p.bar(x2, by - s * sc, .6, s * sc, [(0, light(c, .42)), (100, light(c, .55))], name="Slow end")
            p.rect(x2, by - f * sc, .6, (f - s) * sc, light(c, .88), line=c, lw=1.25, dash="dash", name="Fast end")
            p.text(x2 - .4, by - f * sc - .36, 1.4, .32, f"{s:.0f} to {f:.0f}", 15, p.main, "num", "c", "m")
            p.text(x2 - .35, by + .05, 1.3, .25, later, 12, p.soft, al="c", an="m")
        p.text(x0, by + .32, step - .2, .26, n, 12.5, p.main, "bold", an="m")
        p.text(x0, by + .57, step - .2, .25, f"{a:g} to {b:g}% a year" if a is not None else "No forecast found", 12, p.soft, an="m")


def dumbbells(p, x, y, w, h, rows, unit="%", hi=None):
    """rows: (name, second line, value, value a year before or None, short reason, one sentence). The reasons stand in a column of their own.
    File order is the reader's order: say in the heading if it is a ranking."""
    hi = hi or max(max(r[2], r[3] or 0) for r in rows) * 1.12
    m0, m1, rx = x + w * .26, x + w * .66, x + w * .72
    mx = lambda v: m0 + v / hi * (m1 - m0 - .5)
    rh = (h - .3) / len(rows)
    t = 10 if hi > 20 else 5
    for v in range(0, int(hi) + 1, t):
        p.line(mx(v), y, mx(v), y + h - .3, p.s4 if v else p.s2); p.text(mx(v) - .35, y + h - .26, .7, .24, f"{v}{unit}", 11.5, p.soft, al="c", an="m", nums=False)
    for i, (n, sub, v, old, short, why) in enumerate(rows):
        yy = y + i * rh
        m = yy + rh * .5
        if i:
            p.line(x, yy, x + w, yy)
        p.text(x, m - .28, w * .24, .28, n, 13, p.main, "bold", an="m"); p.text(x, m + .01, w * .24, .25, sub, 12, p.soft, an="m")
        if old is not None:
            p.path([(mx(old), m), (mx(v), m)], p.s2, 2.5, name="Change"); p.oval(mx(old), m, .1, "FFFFFF", line=p.s2, lw=2, name="Year before")
        else:
            p.path([(mx(0), m), (mx(v), m)], p.s1, 6, name="Value")
        p.shadow(p.oval(mx(v), m, .14, p.main, name="Latest year"), 4, 1.5, 80, 28)
        p.text(mx(max(v, old or 0)) + .22, m - .2, .8, .4, f"{v:g}{unit}", 15, p.main, "num", an="m")
        p.text(rx, yy + .06, x + w - rx, rh - .12, [(short, dict(k="bold", c=p.main, pt=12.5)), why], 12, an="m")


def pillars(p, x, y, w, h, rows, words="is kept"):
    """rows: (name, price, part that is kept). A square pillar for the price, its dark foot is the part that is kept."""
    k, step = .55, w / len(rows)
    by = y + h - .36 - k * 1.02
    sc = (by - y - .42) / max(r[1] for r in rows)
    for i, (n, price, keep) in enumerate(rows):
        cx = x + i * step + .62
        q = p.iso(cx, by, k)
        q.ground(0, 0, 1, 1, 34, 9)
        q.box(0, 0, 0, 1, 1, keep * sc / k, p.main, "Kept"); q.box(0, 0, keep * sc / k, 1, 1, (price - keep) * sc / k, p.s3, "Cost")
        p.text(cx - .6, by - price * sc - .38, 1.2, .34, f"{price:g}", 18, p.main, "num", "c", "m")
        p.text(cx + k + .06, by + .2 - keep * sc / 2 - .22, step - k - .72, .5, [(f"{keep:g}", dict(k="num", pt=16, c=p.main)), (words, dict(c=p.soft))], 12, an="m")
        p.text(x + i * step, y + h - .28, step - .1, .28, n, 13, p.main, "bold", an="m")


def road(p, y, sides, stops):
    """sides: two of (large words, small words). stops: four of (solid(p, cx, floor), heading, what we saw, what would prove us wrong, what to watch).
    The two halves of the arrow are the two sides. It fills the page from y to y + 4.9."""
    d, ry = p.d, y + 1.9
    fl = ry - .36                                                  # the floor of the solids. The arrow starts lower, so nothing touches it
    for x, w, (big, small), c in ((d.L, 6.0, sides[0], p.main), (6.78, 6.1, sides[1], p.lit_ink)):
        p.text(x, y, 3.6, .4, big, 20, c, "title", an="m"); p.text(x + w - 2.4, y + .02, 2.4, .4, small, 13, p.soft, al="r", an="m")
    p.poly([(d.L, ry), (12.5, ry), (12.5, ry - .1), (12.88, ry + .07), (12.5, ry + .24), (12.5, ry + .14), (d.L, ry + .14)], [(0, p.main), (45, p.s1), (100, p.lit)], ang=0, name="Road")
    for i, (solid, head, saw, wrong, watch) in enumerate(stops):
        x, w = d.L + i * 3.165, 2.85
        cx = x + .52
        p.oval(cx, ry + .07, .1, "FFFFFF", line=p.main if i < 2 else p.lit_ink, lw=2, name="Stop on the road")
        p.soft_edge(p.oval(cx + .04, fl + .07, .46, dark(p.main, .4), ry=.1, alpha=30, name="Floor shadow"), 5)
        solid(p, cx, fl)
        p.text(x + 1.14, fl - 1.0, 1.78, 1.08, head, 14.5, p.main, "bold", an="m")
        p.text(x, ry + .34, w, .75, saw)
        for k, (t, q) in enumerate((("We are wrong if", wrong), ("Watch this", watch))):
            p.line(x, ry + 1.16 + k * .96, x + w, ry + 1.16 + k * .96)
            p.text(x, ry + 1.23 + k * .96, w, .26, t, 12, p.s1, "bold", an="m"); p.text(x, ry + 1.5 + k * .96, w, .52, q)


# ---------------------------------------------------------------- all of them with made-up numbers
def samples(folder="."):
    d = Deck(dict(colour=dict(main="17324D", lit="16A085", lit_ink="0E7A65", tint="D9F0EB", s1="4B6B82", s2="8FA3B3", s3="C8D3DB", s4="E6ECF0", s5="F5F8F9")),
             out="shapes.pptx", base=folder, sections=[dict(short="Sample")])
    SRC, Y = "Source: sample data, only to show the form", 1.30

    p = d.page("steps", "Local makers sell most small pumps but few of the costly ones", "price_steps, ticks, to_scale", SRC, "**Fine work is the weak point.** Costly pumps need a closer fit.", 0)
    p.head(d.L, Y, 12.43, "Prices rise from 5 for a hand pump to 380 for a turbine pump", "Lowest and highest price of one pump, in sample units, on one scale")
    price_steps(p, d.L, 1.98, 12.43, 2.62, [("Hand pump", "for a house", 5, 20, shaft, 0), ("Plate pump", "for a farm", 12, 40, plate, 0), ("Block pump", "for a plant", 45, 120, housing, 0), ("Turbine pump", "for a power station", 140, 380, turbine, 1)])
    p.head(d.L, 4.8, 3.95, "About 80% of small pumps are made here", "Share of sales, one founder's estimate")
    ticks(p, d.L, 5.42, "Small pumps", 80); ticks(p, d.L, 5.82, "Turbine pumps", 10)
    p.head(4.69, 4.8, 3.95, "The gap in a good pump is 5 microns", "Sizes in microns, drawn to scale")
    to_scale(p, 4.69, 5.46, 70, 5, "A hair is about 70 microns wide. A good pump leaves a gap of 5.")
    p.head(8.93, 4.8, 3.95, "A costly pump does one job in 6 hours", "Hours for one job")
    for i, (n, v, c) in enumerate((("Small pump", 9, p.main), ("Turbine pump", 6, p.lit))):
        p.text(8.93, 5.42 + i * .4, 1.3, .3, n, 12, an="m"); p.bar(10.3, 5.48 + i * .4, v * .2, .18, c); p.text(10.4 + v * .2, 5.42 + i * .4, .5, .3, f"{v:g}", 14, p.main, "num", an="m")

    yr = ["Y1", "Y2", "Y3", "Y4", "Y5", "Y6", "Y7", "Y8", "Y9"]
    allb, imp = [12.5, 18.0, 14.0, 10.8, 13.5, 20.5, 24.0, 28.5, 32.5], [6.5, 10.4, 8.6, 5.4, 6.4, 11.6, 13.6, 16.6, 19.0]
    home = [a - b for a, b in zip(allb, imp)]
    p = d.page("eras", "Buying fell 40% in two years, and then tripled in the next five", "eras, with the old fall put on the newest year", SRC, "**A maker with new plants must live through a slump.** Check that its cash can carry it.", 0)
    p.head(d.L, Y, 12.43, "It took four years for buying to pass its old high of 18.0", "Pumps bought in a year, sample units")
    eras(p, d.L, 1.98, 12.43, 3.3, yr, allb, [(0, 1, "Fast growth", 0), (2, 3, "The slump", 1), (4, 8, "Five years of growth", 0)], fall=(1, 3), again="A repeat")
    for i, (b, t) in enumerate((("Farms started the fall", "The makers' group said that orders from farms fell by about a third in Y3."), ("The way back was fast", "Buying nearly doubled in the two years to Y6."), ("The same fall today would be larger", "It would take away about 13.0 of buying. This is a test and not a forecast."))):
        x = d.L + i * 4.24
        p.text(x, 5.42, 3.95, .27, b, 13, p.main, "bold", an="m"); p.text(x, 5.7, 3.95, .5, t, 12)
        if i:
            p.line(x - .15, 5.44, x - .15, 6.2)

    p = d.page("swing", "Imports fell harder than home sales, but took more of the growth after it", "swing beside share_area", SRC, "**Neither side was safe.** Imports lost more in Y4, home sales in Y3.", 0)
    p.head(d.L, Y, 8.15, "Over the two bad years imports lost 5.0, and home sales lost 2.2", "Change in buying on the year before, sample units")
    swing(p, d.L, 1.98, 8.15, 4.1, yr[1:], [b - a for a, b in zip(imp, imp[1:])], [b - a for a, b in zip(home, home[1:])], ("Imported", "Made here"), (1, 2, "The slump"))
    p.head(9.0, Y, 3.88, "Imports are at 58%, below their high of 61%", "Imported share of buying, %, from 40% up")
    share_area(p, 9.0, 1.98, 3.88, 2.2, yr, [a / b * 100 for a, b in zip(imp, allb)], (0, 2, 4, 8), floor=40)
    p.head(9.0, 4.42, 3.88, "Home sales nearly kept pace in Y9", "Growth on the year before, %")
    for i, (n, q, c) in enumerate((("Imported", imp, p.lit_ink), ("Made here", home, p.main))):
        p.text(9.0, 5.12 + i * .44, 1.6, .3, n, 12.5, c, "bold", an="m"); p.text(11.6, 5.1 + i * .44, 1.28, .34, f"{(q[8] / q[7] - 1) * 100:.0f}%", 17, c, "num", "r", "m")

    p = d.page("pieces", "At most one pump in four is imported, but imports take 58% of the money", "pieces_and_money, one count on both sides", SRC, "**More plants alone will not close this gap.** Most import money buys costly pumps.", 0)
    p.head(d.L, Y, 7.4, "Of 20,000 pumps bought in a year, 4,000 to 5,000 are imported", "Each one here is 500. The two pale ones may be either")
    p.head(8.4, Y, 4.48, "Of every 100 spent, 58 pays for imports", "Each coin is 1")
    end = pieces_and_money(p, 1.95, 2.0, 9.1, 2.98, 40, 10, 2, 58)
    p.text(d.L, 2.05, 1.4, .74, [("5,000", dict(k="num", pt=17, c=p.lit_ink)), "imported, at most"], 12, an="m"); p.text(d.L, 3.6, 1.4, .74, [("15,000", dict(k="num", pt=17, c=p.main)), "made here"], 12, an="m")
    p.text(end + .2, 2.6, 1.55, .74, [("58", dict(k="num", pt=20, c=p.lit_ink)), "for imports"], 12.5, an="m"); p.text(end + .2, 4.2, 1.55, .74, [("42", dict(k="num", pt=20, c=p.main)), "for pumps made here"], 12.5, an="m")
    for i, (b, t) in enumerate((("2 times", "the price of a local pump is usual for one from abroad"), ("2 to 3 months", "is what a pump from abroad takes to arrive"), ("1 to 2 days", "is how fast a local maker answers a repair call"))):
        p.figure(d.L + i * 4.24, 5.42, 3.8, b, t, 17, p.main, h=.46)

    p = d.page("paths", "The duty should end while the country learns to make its own motors", "two_paths, with two plans on the same years", SRC, "**The deal cuts both ways.** Pumps get cheaper here, but so do the motors that local makers buy.", 0)
    p.head(d.L, Y, 12.43, "If the deal ends the 10% duty in full, the last of it goes between 2032 and 2036", "Import duty on a pump, % of its price. The even steps are our drawing")
    two_paths(p, d.L, 1.95, 12.43, 3.3, 2026, 2038, 10, 2029, 4, 8, [(2027, 2031, "One maker plans its own motors, 2027 to 2031", 1), (2030, 2033, "Pumps bought in 2018 grow old, 2030 to 2033", 0)], today=2026.8)
    for i, (b, t) in enumerate((("600", "is what one maker plans to spend on its motor plant over four years"), ("12 to 15 years", "is how long a pump stays modern"), ("1.25 points a year", "is all that the slow path takes off, so prices change only a little"))):
        p.figure(d.L + i * 4.24, 5.4, 3.8, b, t, 17, p.main, h=.46)

    p = d.page("tanks", "Two makers are adding nearly half of what the country buys in a year", "tanks. Solid is built, dashed is only a target", SRC, "**More capacity does not bring more buyers.** If buying slows, we expect these makers to cut prices.", 0)
    p.head(d.L, Y, 8.15, "Together they add 15,000 pumps a year, and the country buys 32,000", "Pumps a year, all on one scale. The dashed part is a target")
    tanks(p, d.L, 1.98, 8.15, 4.2, [("Maker A", 9000, 15000, False), ("Maker B", 5000, 14000, True)], 32000)
    p.head(9.0, Y, 3.88, "The costly pump keeps three times as much", "Price of one pump and the part that is kept")
    pillars(p, 9.0, 1.98, 3.88, 4.2, [("Maker B", 30, 9), ("Maker C", 18, 3)])

    p = d.page("later", "Farms and homes buy most, but power stations should grow faster", "later_range beside dumbbells", SRC, "**The fast group starts very small.** It needs many years before it can decide if a year is good.", 0)
    p.head(d.L, Y, 5.6, "Farms still add the most, because they start larger", "Size today and in five years, if the forecasts hold. All buying today = 100")
    later_range(p, d.L, 1.98, 5.6, 4.2, [("Farms and homes", 60, 8, 12), ("Power stations", 12, 15, 28), ("Others", 28, None, None)], 5, later="in 5 years")
    p.head(6.4, Y, 6.48, "Margins run from 2% to 24% of sales", "Margin, % of sales. The hollow point is the year before")
    dumbbells(p, 6.4, 1.98, 6.48, 4.2, [("Maker B", "Year 9", 24, None, "It sells costly pumps", "They leave more after materials."), ("Maker C", "Year 9", 14.5, None, "It sells small pumps", "They were two thirds of its sales."), ("Maker D", "Year 8", 2, 6, "It fell from 6%", "We found no reason.")])

    p = d.page("road", "The country can soon make more pumps, but better ones will take longer", "road, for the last page of a study", SRC, "**The next step is skill.** Look at what the new plants make, and not only at how many.", None)

    def s_tank(p, cx, fl):
        p.drum(cx, fl - 1.0, .62, 1.0, p.s1, dash=True, name="Target"); p.drum(cx, fl - .46, .62, .46, p.main, name="Made")

    def s_coins(p, cx, fl):
        for dx, k, c in ((-.27, 13, p.lit), (.27, 9, p.main)):
            for lv in range(k):
                coin(p, cx + dx, fl - .04 - lv * .066, c, .48)

    def s_turbine(p, cx, fl):
        q = p.iso(cx, fl - .5, .58); q.box(0, 0, 0, 1, 1, .3, p.main, "Plinth"); turbine(q, .34, p.lit, R=.62)

    def s_panel(p, cx, fl):
        q = p.iso(cx - .1, fl - .16, .7); q.rod(.3, .3, 0, .06, .4, p.s2, "z", "Post"); panel(q, .25, -.15, .28, p.lit, 1.1)
    road(p, Y, (("More pumps", "in a year or two"), ("Better pumps", "2031 or later, our estimate")), [
        (s_tank, "New plants may run ahead of orders", "Two makers are adding much more capacity.", "Signed orders fill most of the new plants.", "How full each maker says it is"),
        (s_coins, "Imports still gain share, but more slowly", "Their part has grown each year since Y5.", "The share falls for a full year.", "The yearly report of the makers' group"),
        (s_turbine, "Costly pumps still come from abroad", "One founder thinks that local makers sell few of them.", "A count shows far more of them.", "Sales by price band"),
        (s_panel, "Motors stay foreign for now", "One local project runs until 2031.", "A local motor runs well at a real customer before that.", "News from the project")])
    return d


if __name__ == "__main__":
    d = samples(sys.argv[1] if len(sys.argv) > 1 else ".")
    sys.exit(1 if d.save("Shapes") else 0)
