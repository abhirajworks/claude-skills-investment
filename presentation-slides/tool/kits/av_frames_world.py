"""The world set: a globe with land, objects that stand round its rim, big coins, a ladder, and solids for a corner view floor
(rounded plates, gears, pins, speech marks, bars, leaves, pipes, a paper plane, a wall with an open door, block letters)."""
from av_frames_land import LAND
from av_frames_ribbon import *
from av_frames_ribbon import _hull, _round

SEA = ("1C73B8", "0F4C86", "0A2F5A")
STONE, WALL = "D5DAE1", "8C96A6"
rad = math.radians


# ---- globe ---------------------------------------------------------------------------------------------------

def globe(s, cx, cy, r, east=10, north=20, land=TEAL, sea=SEA, light=235, name="Globe"):
    """A round earth in flat colour with a fade for light: sea, land, a shaded lower part, a thin rim light."""
    e0, n0 = rad(east), rad(north)

    def at(e, n):
        e, n = rad(e) - e0, rad(n)
        x = math.cos(n) * math.sin(e)
        y = math.cos(n0) * math.sin(n) - math.sin(n0) * math.cos(n) * math.cos(e)
        z = math.sin(n0) * math.sin(n) + math.cos(n0) * math.cos(n) * math.cos(e)
        return x, y, z
    oval(s, cx - r, cy - r, 2 * r, 2 * r, fill=[(0, sea[0]), (52, sea[1]), (100, sea[2])], ang=90, name=name + " sea")
    runs = []
    for ring in LAND:
        P = []
        for (a, b), (c, d) in zip(ring, ring[1:] + ring[:1]):
            n = max(1, int(max(abs(c - a), abs(d - b)) / 8)) if abs(c - a) < 180 else 1
            P += [at(a + (c - a) * i / n, b + (d - b) * i / n) for i in range(n)]
        if not any(z > .02 for _, _, z in P):
            continue
        out, last = [], None
        for x, y, z in P + P[:1]:
            if z < 0:                                  # behind the edge: slide the point out to the rim, and go along the rim
                m = math.hypot(x, y) or 1
                x, y = x / m, y / m
                now = math.atan2(y, x)
                if last is not None:
                    d = (now - last + math.pi) % (2 * math.pi) - math.pi
                    for i in range(1, int(abs(d) / .08) + 1):
                        t = last + d * i / (int(abs(d) / .08) + 1)
                        out.append((cx + math.cos(t) * r * .998, cy - math.sin(t) * r * .998))
                last = now
            else:
                last = None
            q = (cx + x * r * .998, cy - y * r * .998)
            if not out or math.dist(q, out[-1]) > .012:
                out.append(q)
        if len(out) > 3:
            runs.append(out)
    if runs:
        multi(s, runs, fill=[(0, tint(land, .12)), (55, land), (100, shade(land, .30))], ang=90, name=name + " land")
    oval(s, cx - r, cy - r, 2 * r, 2 * r, fill=[(0, "FFFFFF", 26), (30, "FFFFFF", 4), (55, sea[2], 0), (100, "04182F", 52)], ang=light - 180, name=name + " shade")
    fade_line(s, arc(cx, cy, r - .01, 185, 300, 40), "FFFFFF", 1.6, ((0, 0), (45, 75), (100, 0)), ang=0, name=name + " rim light")


# ---- things that stand on the rim ------------------------------------------------------------------------------

class Rim:
    """Local drawing board on the edge of a circle: a = along the edge, b = outward, both in inches. deg counts from the right, up."""

    def __init__(self, s, cx, cy, r, deg, k=1.0, up=1.0):
        t = rad(deg)
        self.s, self.k, self.up = s, k, up
        self.o = (cx + r * math.cos(t), cy - r * math.sin(t))
        self.n = (math.cos(t), -math.sin(t))
        self.t = (-self.n[1], self.n[0])
        self.ang = math.degrees(math.atan2(self.t[1], self.t[0]))

    def m(self, a, b):
        a, b = a * self.k, b * self.k * self.up
        return self.o[0] + self.t[0] * a + self.n[0] * b, self.o[1] + self.t[1] * a + self.n[1] * b

    def f(self, pts, fill, name, ang=0, **kw):
        return poly(self.s, [self.m(*q) for q in pts], fill=fill, ang=(self.ang + ang) % 360, name=name, **kw)

    def box(self, a, b, w, h, fill, name, ang=0, **kw):
        return self.f([(a, b), (a + w, b), (a + w, b + h), (a, b + h)], fill, name, ang, **kw)

    def many(self, boxes, fill, name, **kw):
        multi(self.s, [[self.m(a, b), self.m(a + w, b), self.m(a + w, b + h), self.m(a, b + h)] for a, b, w, h in boxes], fill=fill, name=name, **kw)

    def lines(self, runs, col, lw, name, alpha=None):
        multi(self.s, [[self.m(*q) for q in r] for r in runs], close=False, line=col, lw=lw, line_alpha=alpha, name=name)

    def disc(self, a, b, r, fill, name, ang=45, **kw):
        x, y = self.m(a, b)
        r *= self.k
        return oval(self.s, x - r, y - r, 2 * r, 2 * r, fill=fill, ang=ang, name=name, **kw)

    # each object returns nothing; WIDTH holds how much of the edge it takes
    def leaf(self, a, h, w=.30, lean=.0, col=GREEN, foot=.0):
        b0, b1 = h * .30, h
        mid = lambda q: a + lean * (b0 + (b1 - b0) * q)  # noqa: E731
        L_ = spline([(mid(0), b0), (mid(.25) - w * .46, b0 + (b1 - b0) * .20), (mid(.55) - w * .42, b0 + (b1 - b0) * .58), (mid(1), b1)], 9)
        R_ = spline([(mid(1), b1), (mid(.55) + w * .42, b0 + (b1 - b0) * .58), (mid(.25) + w * .46, b0 + (b1 - b0) * .20), (mid(0), b0)], 9)
        self.lines([[(a - .0, foot - .06), (mid(.55), b0 + (b1 - b0) * .55)]], "6B4A2E", 2.4, "Tree trunk")
        self.f(L_, [(0, tint(col, .34)), (100, tint(col, .08))], "Tree light side")
        self.f(R_, [(0, col), (100, shade(col, .28))], "Tree dark side")
        self.lines([[(a, foot), (mid(.80), b0 + (b1 - b0) * .80)], [(mid(.30), b0 + (b1 - b0) * .30), (mid(.45) + w * .22, b0 + (b1 - b0) * .47)], [(mid(.38), b0 + (b1 - b0) * .38), (mid(.52) - w * .20, b0 + (b1 - b0) * .54)]], shade(col, .45), .9, "Tree veins", 70)

    def tree(self):
        self.leaf(-.12, .52, .30, -.10, tint(GREEN, .10))
        self.leaf(.10, .74, .46, .04)

    def trees(self):
        self.leaf(-.16, .56, .34, -.10, tint(GREEN, .10))
        self.leaf(.14, .92, .48, .06)

    def house(self):
        w, h = .84, .62
        self.box(-w / 2 + .10, h + .16, .10, .24, [(0, tint(CORAL, .12)), (100, shade(CORAL, .25))], "Chimney")
        self.box(-w / 2 + .085, h + .38, .13, .04, shade(CORAL, .35), "Chimney cap")
        self.box(-w / 2, -.10, w * .64, h + .10, [(0, "EEF1F5"), (100, "D3DAE3")], "House front")
        self.box(-w / 2 + w * .64, -.10, w * .36, h + .10, [(0, "B4BECB"), (100, "8F9CAD")], "House side")
        self.f([(-w / 2 - .06, h), (-w / 2 + .08, h + .26), (w / 2 - .10, h + .26), (w / 2 + .06, h)], [(0, tint(MID, .10)), (62, NAVY), (100, DEEP)], "House roof")
        self.many([(-w / 2 + .07 + .16 * i, b, .10, .13) for i in range(3) for b in (.12, .36)], [(0, "9FCBEF"), (100, "3F7FBF")], "House windows")
        self.many([(w / 2 - .26 + .13 * i, b, .08, .13) for i in range(2) for b in (.12, .36)], AMBER, "House lit windows")
        self.lines([[(-w / 2, .30), (w / 2, .30)]], "7F8DA0", .8, "House band")

    def blades(self, a, b, r, turn):
        hx, hy = self.m(a, b)
        for j in range(3):
            t = rad(turn + 120 * j)
            c, z = math.cos(t), math.sin(t)
            R_ = r * self.k
            Q = lambda f, g: (hx + c * R_ * f - z * g * R_, hy + z * R_ * f + c * g * R_)  # noqa: E731
            poly(self.s, [Q(.03, -.05), Q(.20, -.13), Q(.45, -.09), Q(1, -.012), Q(1, .010), Q(.2, .045), Q(.03, .05)], fill=[(0, "FFFFFF"), (100, "B4C0CE")], ang=60, line="8392A5", lw=.5, name="Turbine blade")
        self.disc(a, b, r * .10, [(0, "FFFFFF"), (100, "8C9AAC")], "Turbine hub")

    def turbines(self):
        for a, h, r, t in ((-.20, .96, .36, 10), (.16, 1.42, .50, -92)):
            for lo, hi, col in ((-1, -.30, "FFFFFF"), (-.30, .34, "D3DBE4"), (.34, 1, "8796A9")):      # a light side, a middle, a dark side
                self.f([(a + .058 * lo, -.08), (a + .058 * hi, -.08), (a + .027 * hi, h), (a + .027 * lo, h)], col, "Turbine mast")
            self.blades(a, h, r, t)

    def pylon(self, a, h, w=.24):
        half = lambda b: w / 2 * (1 - .74 * min(1, b / (h * .62)))  # noqa: E731
        lv = [0, .16, .32, .48, .62, .75, .88, 1.0]
        R_ = []
        for q0, q1 in zip(lv, lv[1:]):
            b0, b1 = h * q0, h * q1
            h0, h1 = half(b0), half(b1) if q1 < 1 else .008
            R_ += [[(a - h0, b0), (a - h1, b1)], [(a + h0, b0), (a + h1, b1)], [(a - h0, b0), (a + h1, b1)], [(a + h0, b0), (a - h1, b1)], [(a - h1, b1), (a + h1, b1)]]
        for q, m in ((.62, .19), (.75, .22), (.88, .16)):
            b = h * q
            R_ += [[(a - m, b), (a + m, b)], [(a - m, b), (a - .03, b + h * .07)], [(a + m, b), (a + .03, b + h * .07)], [(a - m, b), (a - m, b - .05)], [(a + m, b), (a + m, b - .05)]]
        self.lines(R_, "5D6B7D", .95, "Pylon")

    def pylons(self):
        for i, h in enumerate((.92, .86, .80)):
            a = -.46 + .46 * i
            self.pylon(a, h)
        for q, m in ((.62, .19), (.88, .16)):
            runs = []
            for i, (h0, h1) in enumerate(((.92, .86), (.86, .80))):
                a0, a1 = -.46 + .46 * i, .0 + .46 * i
                for sg in (-1, 1):
                    p0, p1 = (a0 + sg * m, h0 * q - .05), (a1 + sg * m, h1 * q - .05)
                    runs.append([(p0[0] + (p1[0] - p0[0]) * j / 8, p0[1] + (p1[1] - p0[1]) * j / 8 - .09 * (1 - (j / 4 - 1) ** 2)) for j in range(9)])
            self.lines(runs, "5D6B7D", .6, "Power lines", 75)

    def tank(self):
        for a in (-.24, .14):
            self.lines([[(a, -.08), (a, .52)], [(a + .10, -.08), (a + .10, .52)]] + [[(a, b), (a + .10, b + .10)] for b in (.0, .10, .20, .30, .40)] + [[(a + .10, b), (a, b + .10)] for b in (.0, .10, .20, .30, .40)], "6D7B8D", .9, "Tank stand")
        self.box(-.40, .49, .80, .045, [(0, "B06F0C"), (100, "7A4A05")], "Tank beam")
        x = _round(.92, .44, .20, 7)
        self.f([(-.46 + a, .53 + b) for a, b in x], [(0, shade(TEAL, .22)), (45, TEAL), (100, tint(TEAL, .42))], "Tank", -90)
        self.lines([[(a, .54), (a, .96)] for a in (-.22, .0, .22)], shade(TEAL, .35), 1.0, "Tank bands", 70)
        self.box(-.30, .84, .60, .045, "FFFFFF", "Tank light", alpha=55)
        self.lines([[(-.34, .98), (-.34, 1.06), (.34, 1.06), (.34, .98)], [(-.12, .98), (-.12, 1.06)], [(.12, .98), (.12, 1.06)]], "6D7B8D", .9, "Tank rail")
        self.lines([[(.36, .55), (.44, .40), (.40, .10), (.44, -.06)]], tint(TEAL, .25), 3.0, "Tank pipe")

    def plant(self):
        self.f([(-.42, -.12), (.40, -.12), (.40, .44), (-.42, .72)], [(0, "C5CDD7"), (55, "9AA6B5"), (100, "74829A")], "Plant hall")
        self.f([(-.42, .72), (.40, .44), (.46, .47), (-.42, .79)], NAVY, "Plant roof")
        self.many([(-.30 + .17 * i, b, .13, .11) for i in range(4) for b in (.04, .19)] + [(-.30 + .17 * i, .34, .13, .11) for i in range(3)], [(0, "DCF0FB"), (100, "7FB5DD")], "Plant windows")
        for a, w, h in ((-.24, .19, 1.10), (.06, .16, .92)):
            self.f([(a - w / 2, .52), (a + w / 2, .46), (a + w * .36, h), (a - w * .36, h)], [(0, tint(CORAL, .30)), (45, CORAL), (100, shade(CORAL, .32))], "Plant stack")
            for q in (.55, .80):
                b = .5 + (h - .5) * q
                ww = w * (.5 - .14 * q)
                self.box(a - ww, b, ww * 2, .055, [(0, "FFFFFF"), (100, "C9D2DD")], "Stack band")
            self.box(a - w * .42, h - .02, w * .84, .045, shade(CORAL, .45), "Stack lip")
        x, y = self.m(-.24, 1.16)
        u, v = self.n
        for d, e, q, al in ((.10, .02, .095, 95), (.24, -.05, .14, 92), (.42, .04, .18, 84), (.64, -.06, .20, 74), (.86, .05, .17, 62), (1.06, -.03, .13, 50), (1.22, .06, .085, 38), (1.34, .0, .05, 30)):
            px, py = x + u * d + e, y + v * d - .16 * d * d + e
            oval(self.s, px - q * 1.15, py - q, q * 2.3, q * 2, fill=[(0, "C9D3DF"), (100, "93A4B8")], ang=60, alpha=None, name="Smoke") if al > 90 else oval(self.s, px - q * 1.15, py - q, q * 2.3, q * 2, fill=[(0, "C9D3DF", al), (100, "93A4B8", al)], ang=60, name="Smoke")

    def towers(self):
        for a, w, h, c, k in ((-.44, .30, .74, "3A73B0", 5), (.16, .28, .86, "2B5F9C", 6), (-.14, .32, 1.20, "184A86", 8)):
            self.box(a, -.12, w * .60, h + .12, [(0, tint(c, .16)), (100, c)], "Office front", 90)
            self.box(a + w * .60, -.12, w * .40, h + .12, [(0, shade(c, .22)), (100, shade(c, .42))], "Office side", 90)
            self.many([(a + w * (.08 + .17 * i), .06 + (h - .12) * j / k, w * .11, (h - .12) / k * .52) for i in range(3) for j in range(k)], "BFE0FF", "Office windows", alpha=85)
            self.many([(a + w * (.68 + .15 * i), .06 + (h - .12) * j / k, w * .09, (h - .12) / k * .52) for i in range(2) for j in range(k) if (i + j) % 3], HUE["amber"][2], "Office lit windows")
        self.lines([[(.02, 1.20), (.02, 1.46)]], "5D6B7D", 1.4, "Office mast")

    def crane(self):
        a, h = -.18, 1.34
        R_ = [[(a - .05, -.06), (a - .05, h)], [(a + .05, -.06), (a + .05, h)]]
        n = 11
        for i in range(n):
            b0, b1 = h * i / n, h * (i + 1) / n
            R_ += [[(a - .05, b0), (a + .05, b1)], [(a - .05, b1), (a + .05, b1)]]
        self.lines(R_, shade(AMBER, .12), 1.1, "Crane mast")
        J = [[(a - .34, h), (a + .92, h)], [(a - .05, h + .10), (a + .92, h)], [(a - .34, h), (a, h + .26), (a + .60, h + .035)], [(a, h), (a, h + .26)]]
        J += [[(a + .06 + .12 * i, h), (a + .12 + .12 * i, h + .10 * (1 - (.12 + .12 * i) / .97))] for i in range(6)] + [[(a + .12 + .12 * i, h + .10 * (1 - (.12 + .12 * i) / .97)), (a + .18 + .12 * i, h)] for i in range(6)]
        self.lines(J, shade(AMBER, .12), 1.1, "Crane arm")
        self.box(a - .36, h - .13, .15, .14, [(0, "8C96A6"), (100, "56637A")], "Crane weight")
        self.box(a + .05, h - .13, .12, .12, [(0, "9FCBEF"), (100, "3F7FBF")], "Crane cab")
        self.lines([[(a + .72, h), (a + .72, h - .46)]], "5D6B7D", .9, "Crane rope")
        self.box(a + .60, h - .62, .24, .16, [(0, tint(CORAL, .12)), (100, shade(CORAL, .2))], "Crane load")

    def solar(self):
        for a in (-.42, .06):
            self.lines([[(a + .10, -.06), (a + .10, .16)], [(a + .30, -.06), (a + .30, .34)]], "6D7B8D", 1.6, "Panel legs")
            Q = lambda u, v: (a - .02 + .42 * u + .0 * v, .08 + .30 * u + .34 * v - .10 * u * v)  # noqa: E731
            self.f([Q(0, 0), Q(1, 0), Q(1, 1), Q(0, 1)], [(0, tint(MID, .18)), (100, NAVY)], "Solar panel")
            self.lines([[Q(i / 4, 0), Q(i / 4, 1)] for i in range(5)] + [[Q(0, j / 3), Q(1, j / 3)] for j in range(4)], "CFE3F8", .8, "Solar panel grid")

    def mast(self):
        self.pylon(0, 1.06, .30)
        self.disc(0, 1.08, .045, CORAL, "Mast light")
        for sg in (1, -1):
            self.lines([[(sg * r * math.cos(rad(t)), 1.08 + r * math.sin(rad(t))) for t in range(-42, 43, 7)] for r in (.14, .24, .34)], MID, 2.0, "Mast waves")

    def cargo(self):
        for a, b, w, c in ((-.44, 0, .42, CORAL), (.02, 0, .42, MID), (-.40, .21, .42, AMBER), (.06, .21, .42, TEAL), (-.18, .42, .42, VIOLET)):
            self.box(a, b - (.10 if b == 0 else 0), w, .20 + (.10 if b == 0 else 0), [(0, tint(c, .16)), (100, shade(c, .18))], "Cargo box")
            self.lines([[(a + w * (i + 1) / 9, b + .03), (a + w * (i + 1) / 9, b + .17)] for i in range(8)], shade(c, .35), .8, "Cargo ribs", 80)


WIDE = dict(tree=.54, trees=.68, house=.98, turbines=.70, pylons=1.30, tank=1.02, plant=.98, towers=.96, crane=.84, solar=1.0, mast=.56, cargo=1.04)


def round_rim(s, cx, cy, r, names, k=1.0, mid=94, gap=.05):
    """stands the named objects side by side round the top of a circle, in reading order"""
    A = [WIDE[n] * k / r * 57.3 for n in names]
    g = gap / r * 57.3
    t = mid + (sum(A) + g * (len(A) - 1)) / 2
    for n, a in zip(names, A):
        getattr(Rim(s, cx, cy, r - .015, t - a / 2, k, 1.0 if n in ("tank", "solar", "mast", "cargo") else 1.2), n)()
        t -= a + g


# ---- flat coins, ladder -------------------------------------------------------------------------------------------

def big_coin(s, x, y, r, squash=.62, tilt=-18, thick=.09, mark=True, name="Big coin"):
    """a coin seen at a slant: a thick edge, a ring, an arrow on its face"""
    t0 = rad(tilt)
    def ring(q, dx=0):
        out = []
        for t in range(0, 360, 8):
            a, b = r * q * squash * math.cos(rad(t)), r * q * math.sin(rad(t))
            out.append((x + a * math.cos(t0) - b * math.sin(t0) + dx * math.cos(t0), y + a * math.sin(t0) + b * math.cos(t0) + dx * math.sin(t0)))
        return out
    poly(s, _hull(ring(1) + ring(1, thick)), fill=[(0, shade(AMBER, .16)), (50, AMBER), (100, shade(AMBER, .42))], ang=90, name=name + " edge")
    poly(s, ring(1), fill=[(0, tint(AMBER, .52)), (100, tint(AMBER, .04))], ang=60, name=name + " face")
    poly(s, ring(.78), fill=[(0, tint(AMBER, .10)), (100, tint(AMBER, .34))], ang=60, line=shade(AMBER, .22), lw=1.0, name=name + " ring")
    if mark:
        M = lambda a, b: (x + a * r * squash * math.cos(t0) - b * r * math.sin(t0), y + a * r * squash * math.sin(t0) + b * r * math.cos(t0))  # noqa: E731
        poly(s, [M(-.14, .46), M(-.14, -.02), M(-.42, -.02), M(0, -.48), M(.42, -.02), M(.14, -.02), M(.14, .46)], fill="FFFFFF", name=name + " arrow")


def ladder(s, x0, y0, x1, y1, w0=.34, w1=.40, n=8, col="16263C", name="Ladder"):
    """a thick ladder from its foot (x0, y0) to its head (x1, y1)"""
    d = math.dist((x0, y0), (x1, y1))
    ux, uy = (x1 - x0) / d, (y1 - y0) / d
    E = lambda side, q: (x0 + (x1 - x0) * q + side * (w0 + (w1 - w0) * q) / 2, y0 + (y1 - y0) * q - side * .045 + (.0))  # noqa: E731
    for i in range(n):
        q = (i + .7) / (n + .2)
        a, b = E(-1, q), E(1, q)
        poly(s, [a, b, (b[0], b[1] + .070), (a[0], a[1] + .070)], fill=[(0, tint(col, .30)), (100, col)], ang=90, name=name + " rung")
    for side in (1, -1):
        a, b = E(side, 0), E(side, 1)
        poly(s, [(a[0] - .03, a[1]), (b[0] - .03, b[1]), (b[0] + .035, b[1]), (a[0] + .035, a[1])], fill=[(0, tint(col, .24)), (100, tint(col, .10))], ang=0, name=name + " rail")
        poly(s, [(a[0] + .035, a[1]), (b[0] + .035, b[1]), (b[0] + .075, b[1] + .03), (a[0] + .075, a[1] + .03)], fill=shade(col, .45), name=name + " rail side")


# ---- solids for the corner view floor -------------------------------------------------------------------------------

class World(Stage):
    def prism(self, run, z, h, col, top=None, holes=(), rim=None, name="Solid"):
        """an outline on the floor (x, y points) raised by h: a deep left wall, a mid right wall, a light top"""
        def walls(P, sg):
            ar = sum(a[0] * b[1] - b[0] * a[1] for a, b in zip(P, P[1:] + P[:1]))
            if ar < 0:
                P = P[::-1]
            Ls, Rs = [], []
            for a, b in zip(P, P[1:] + P[:1]):
                nx, ny = (b[1] - a[1]) * sg, (a[0] - b[0]) * sg
                if nx + ny > 1e-6:
                    q = [self.p(*a, z), self.p(*b, z), self.p(*b, z + h), self.p(*a, z + h)]
                    (Ls if ny > nx else Rs).append(q)
            return Ls, Rs
        for H in holes:
            Ls, Rs = walls(H, -1)
            poly(self.s, [self.p(*q, z) for q in H], fill=shade(col, .55), alpha=60, name=name + " hole floor")
            for g, c in ((Ls, shade(col, .34)), (Rs, shade(col, .16))):
                if g:
                    multi(self.s, g, fill=c, name=name + " hole wall")
        Ls, Rs = walls(run, 1)
        for g, c in ((Ls, shade(col, .36)), (Rs, shade(col, .14))):
            if g:
                multi(self.s, g, fill=c, line=c, lw=.35, name=name + (" left wall" if c == shade(col, .36) else " right wall"))
        T = [self.p(*q, z + h) for q in run]
        fill = top or [(0, tint(col, .46)), (100, tint(col, .14))]
        if holes:
            for H in holes:                              # one outline with a cut, so the hole stays open
                U = [self.p(*q, z + h) for q in H]
                i, j = min(((a, b) for a in range(len(T)) for b in range(len(U))), key=lambda t: math.dist(T[t[0]], U[t[1]]))
                ar = lambda P: sum(a[0] * b[1] - b[0] * a[1] for a, b in zip(P, P[1:] + P[:1]))  # noqa: E731
                if ar(T) * ar(U) > 0:
                    U = U[::-1]
                    j = len(U) - 1 - j
                T = T[:i + 1] + U[j:] + U[:j + 1] + T[i:]
        poly(self.s, T, fill=fill, ang=45, name=name + " top", **({"line": rim, "lw": .6, "line_alpha": 70} if rim else {}))

    def slab(self, x, y, z, w, d, h, r, col, side=None, top=None, name="Plate"):
        """a rounded plate; side: the colour of its walls"""
        P = [(x + a, y + b) for a, b in _round(w, d, r, 6)]
        lo = [self.p(*q, z) for q in P]
        X = [q[0] for q in lo]
        i0, i1 = X.index(min(X)), X.index(max(X))
        hi = [self.p(*q, z + h) for q in P]
        n = len(P)
        run = []
        k = i1
        while True:                                      # the front half: from the right end round to the left end
            run.append(k)
            if k == i0:
                break
            k = (k + 1) % n
        if sum(lo[k][1] for k in run) / len(run) < sum(q[1] for q in lo) / n:
            run, k = [], i0
            while True:
                run.append(k)
                if k == i1:
                    break
                k = (k + 1) % n
        c = side or col
        poly(self.s, [lo[k] for k in run] + [hi[k] for k in reversed(run)], fill=[(0, shade(c, .06)), (40, shade(c, .16)), (50, tint(c, .34)), (60, shade(c, .04)), (100, shade(c, .22))], ang=0, name=name + " wall")
        poly(self.s, hi, fill=top or [(0, tint(col, .55)), (100, col)], ang=40, line=tint(col, .75), lw=.7, name=name + " top")
        return P

    def foot(self, run, z=0, dx=.16, blur=5, alpha=42, name="Soft shade"):
        """the soft dark patch under an object on a light floor"""
        return soft(poly(self.s, _hull([self.p(a + dx, b + dx * .5, z) for a, b in run]), fill="1B3A63", alpha=alpha, name=name), blur)

    def gear(self, x, y, z, r, h, col=WALL, teeth=8, name="Gear"):
        out = []
        st = 360 / teeth
        for i in range(teeth):
            for q, f in ((-.30, .76), (-.20, 1.0), (.20, 1.0), (.30, .76)):
                t = rad(st * (i + q))
                out.append((x + r * f * math.cos(t), y + r * f * math.sin(t)))
        H = [(x + r * .38 * math.cos(rad(t)), y + r * .38 * math.sin(rad(t))) for t in range(0, 360, 15)]
        self.foot(out, z, .10, 4)
        self.prism(out, z, h, col, holes=[H], name=name)

    def stand(self, plane, x, y, z, runs, t, col, face=None, side=None, name="Standing shape", edges=None):
        """an upright flat solid. plane 'l': its face looks down to the left (runs go along x); 'r': it looks down to the right (runs go
        along -y). runs: outlines of (along, up) points. All faces share one shape, so strokes that overlap read as one body."""
        P = (lambda a, b, k: self.p(x + a, y - k, z + b)) if plane == "l" else (lambda a, b, k: self.p(x - k, y - a, z + b))
        sd = side or shade(col, .30)
        tops, ends = [], []
        for R_ in edges or runs:
            if sum(a[0] * b[1] - b[0] * a[1] for a, b in zip(R_, R_[1:] + R_[:1])) < 0:
                R_ = R_[::-1]
            for a, b in zip(R_, R_[1:] + R_[:1]):
                na, nb = b[1] - a[1], a[0] - b[0]           # outward normal in the face
                m = math.hypot(na, nb) or 1
                out = na if plane == "l" else -na
                if out / m > .02 or nb / m > .02:
                    q = [P(*a, 0), P(*b, 0), P(*b, t), P(*a, t)]
                    (tops if nb > abs(na) else ends).append(q)
        if edges:                                      # strokes overlap: every side face is its own shape, upper ones last
            for q in ends:
                poly(self.s, q, fill=sd, line=sd, lw=.35, name=name + " side")
            for q in tops:
                poly(self.s, q, fill=tint(sd, .34), line=tint(sd, .34), lw=.35, name=name + " upper side")
            ends, tops = [], []
        if ends:
            multi(self.s, ends, fill=sd, line=sd, lw=.35, name=name + " side")
        if tops:
            multi(self.s, tops, fill=tint(sd, .34), line=tint(sd, .34), lw=.35, name=name + " upper side")
        F = [[P(*q, 0) for q in R_] for R_ in runs]
        if len(F) == 1:
            poly(self.s, F[0], fill=face or [(0, tint(col, .16)), (100, col)], ang=60, name=name + " face")
        else:                                          # strokes overlap, so each one is its own shape
            for f in F:
                poly(self.s, f, fill=face or col, line=face or col, lw=.3, name=name + " face")
        return lambda a, b: P(a, b, 0)

    def bubble(self, plane, x, y, z, w=1.0, h=.62, col=MID, dot="FFFFFF", tail=.24, name="Speech mark"):
        R_ = _round(w, h, .13)
        k = min(range(len(R_)), key=lambda i: math.dist(R_[i], (w * .13, 0)))
        body = R_[:k] + [(w * .13 + .0, 0)] + [(w * tail, -.17), (w * tail + .20, 0)] + R_[k + 1:]
        body = [q for q in body]
        M = self.stand(plane, x, y, z, [body], .13, col, name=name)
        multi(self.s, [[M(w * q + .058 * math.cos(rad(t)), h * .5 + .058 * math.sin(rad(t))) for t in range(0, 360, 24)] for q in (.25, .5, .75)], fill=dot, name=name + " dots")

    def cloud(self, plane, x, y, z, k=1.0, col=WALL, name="Cloud"):
        P = [(0, 0)]
        P += [(1.0 + .20 * math.cos(rad(t)), .20 + .20 * math.sin(rad(t))) for t in range(-90, 75, 12)]
        P += [(.72 + .22 * math.cos(rad(t)), .42 + .22 * math.sin(rad(t))) for t in range(20, 130, 12)]
        P += [(.42 + .27 * math.cos(rad(t)), .46 + .27 * math.sin(rad(t))) for t in range(50, 175, 12)]
        P += [(.10 + .19 * math.cos(rad(t)), .19 + .19 * math.sin(rad(t))) for t in range(110, 271, 12)]
        self.stand(plane, x, y, z, [[(a * k, b * k) for a, b in P[1:]]], .14, col, name=name)

    def pin(self, plane, x, y, z, r=.27, col=TEAL, name="Map pin"):
        t0 = 26
        out = [(0, 0)] + [(r * math.cos(rad(t)), r * 2.1 + r * math.sin(rad(t))) for t in range(-t0, 181 + t0, 8)]
        self.stand(plane, x, y, z, [out], .13, col, name=name)
        P = (lambda a, b, k=0: self.p(x + a, y - k, z + b)) if plane == "l" else (lambda a, b, k=0: self.p(x - k, y - a, z + b))
        H = lambda q, k=0: [P(q * math.cos(rad(t)), r * 2.1 + q * math.sin(rad(t)), k) for t in range(0, 360, 12)]  # noqa: E731
        poly(self.s, H(r * .50), fill=shade(col, .42), name=name + " hole wall")
        poly(self.s, _clip_to(H(r * .50, .11), H(r * .50)), fill="EAF3FB", name=name + " hole")

    def person(self, plane, x, y, z, k=1.0, col=VIOLET, name="Person mark"):
        body = [(-.30, 0), (.30, 0)] + [(.30 * math.cos(rad(t)), .20 + .30 * math.sin(rad(t))) for t in range(0, 181, 12)]
        self.stand(plane, x, y, z, [[(a * k, b * k) for a, b in body]], .13, col, name=name)
        self.stand(plane, x, y, z, [[(.17 * k * math.cos(rad(t)), .74 * k + .17 * k * math.sin(rad(t))) for t in range(0, 360, 14)]], .13, tint(col, .10), name=name + " head")

    def socket(self, x, y, z, along="x", r=.062, name="Pipe socket"):
        """a round dark hole in a wall where a pipe goes in. along: the way the wall faces"""
        for k, col in ((1.30, "F2F5F9"), (1.0, "1B2E45")):
            C = [(r * k * math.cos(rad(t)), r * k * math.sin(rad(t))) for t in range(0, 360, 20)]
            self.face([(x, y + a, z + b) if along == "x" else (x + a, y, z + b) for a, b in C], fill=col, name=name)

    def pale_grid(self, half, step, x_from, col="4E86C0", a=34, reach=3.3, name="Floor grid"):
        """floor lines in short parts, so they can fade out round the scene and stay clear of the words. x_from: no line left of it"""
        lv = {}
        t = -half
        while t <= half + .001:
            for f in (lambda q: self.p(t, q), lambda q: self.p(q, t)):  # noqa: B023
                n = 22
                for i in range(n):
                    A, B = f(-half + 2 * half * i / n), f(-half + 2 * half * (i + 1) / n)
                    mx, my = (A[0] + B[0]) / 2, (A[1] + B[1]) / 2
                    d = math.hypot((mx - self.ox) / 1.5, (my - self.oy) * 1.05) / (reach / 1.5)
                    k = max(0, 1 - d * d) * min(1, max(0, (mx - x_from) / 1.7)) * min(1, max(0, (7.45 - my) / 1.1))
                    j = round(k * 7)
                    if j:
                        lv.setdefault(j, []).append([A, B])
            t += step
        for j, runs in sorted(lv.items()):
            multi(self.s, runs, close=False, line=col, lw=.7, line_alpha=a * j / 7, name=name)

    def pipe(self, path, col=TEAL, z=.02, lw=3.2, name="Pipe"):
        """a rounded line on the floor, with a soft copy under it"""
        P = [self.p(*q, z) for q in path]
        out = [P[0]]
        for a, b, c in zip(P, P[1:], P[2:]):
            m = min(.16, math.dist(a, b) / 2, math.dist(b, c) / 2)
            p0 = (b[0] + (a[0] - b[0]) * m / math.dist(a, b), b[1] + (a[1] - b[1]) * m / math.dist(a, b))
            p2 = (b[0] + (c[0] - b[0]) * m / math.dist(b, c), b[1] + (c[1] - b[1]) * m / math.dist(b, c))
            out += [((1 - t) ** 2 * p0[0] + 2 * t * (1 - t) * b[0] + t * t * p2[0], (1 - t) ** 2 * p0[1] + 2 * t * (1 - t) * b[1] + t * t * p2[1]) for t in (0, .25, .5, .75, 1)]
        out.append(P[-1])
        poly(self.s, [(a, b + .07) for a, b in out], close=False, line=col, lw=lw + 1, line_alpha=22, name=name + " shade")
        poly(self.s, out, close=False, line=tint(col, .25), lw=lw, name=name)
        poly(self.s, [(a, b - .010) for a, b in out], close=False, line="FFFFFF", lw=.8, line_alpha=70, name=name + " light")
        for q in (P[0], P[-1]):
            oval(self.s, q[0] - .06, q[1] - .045, .12, .09, fill=shade(col, .25), name=name + " end")

    def grid(self, x0, x1, y0, y1, step=.5, col="5F88B8", a=46, name="Floor grid"):
        """floor lines that fade out toward both ends"""
        n = 0
        t = x0
        while t <= x1 + .001:
            q = 1 - abs((t - (x0 + x1) / 2) / ((x1 - x0) / 2)) ** 2
            fade_line(self.s, [self.p(t, y0), self.p(t, y1)], col, .7, ((0, 0), (28, a * q), (72, a * q), (100, 0)), ang=0, name=name)
            t += step
        t = y0
        while t <= y1 + .001:
            q = 1 - abs((t - (y0 + y1) / 2) / ((y1 - y0) / 2)) ** 2
            fade_line(self.s, [self.p(x0, t), self.p(x1, t)], col, .7, ((0, 0), (28, a * q), (72, a * q), (100, 0)), ang=0, name=name)
            t += step


def _clip_to(P, Q):
    """the part of P that lies inside the convex outline Q"""
    ar = sum(a[0] * b[1] - b[0] * a[1] for a, b in zip(Q, Q[1:] + Q[:1]))
    if ar < 0:
        Q = Q[::-1]
    for a, b in zip(Q, Q[1:] + Q[:1]):
        side = lambda p: (b[0] - a[0]) * (p[1] - a[1]) - (b[1] - a[1]) * (p[0] - a[0])  # noqa: E731
        out = []
        for p, q in zip(P, P[1:] + P[:1]):
            sp, sq = side(p), side(q)
            if sp >= 0:
                out.append(p)
            if (sp >= 0) != (sq >= 0):
                f = sp / (sp - sq)
                out.append((p[0] + (q[0] - p[0]) * f, p[1] + (q[1] - p[1]) * f))
        P = out
        if not P:
            return []
    return P


def leaf(s, x, y, ang, L_, w, col=GREEN, name="Leaf"):
    """one leaf from its stalk (x, y), in two tones with a vein"""
    c, z = math.cos(rad(ang)), math.sin(rad(ang))
    Q = lambda a, b: (x + c * a - z * b, y + z * a + c * b)  # noqa: E731
    up = spline([(0, 0), (L_ * .30, -w * .46), (L_ * .66, -w * .36), (L_, 0)], 8)
    lo = spline([(0, 0), (L_ * .30, w * .46), (L_ * .66, w * .36), (L_, 0)], 8)
    poly(s, [Q(*q) for q in up], fill=[(0, tint(col, .26)), (100, col)], ang=60, name=name + " light half")
    poly(s, [Q(*q) for q in lo], fill=[(0, shade(col, .12)), (100, shade(col, .38))], ang=60, name=name + " dark half")
    multi(s, [[Q(0, 0), Q(L_ * .92, 0)]] + [[Q(L_ * t, 0), Q(L_ * (t + .14), sg * w * .24)] for t in (.25, .45, .62) for sg in (1, -1)], close=False, line=shade(col, .50), lw=.7, line_alpha=60, name=name + " veins")


def plane(s, x, y, k=1.0, ang=-22, name="Paper plane"):
    c, z = math.cos(rad(ang)), math.sin(rad(ang))
    Q = lambda a, b: (x + (c * a - z * b) * k, y + (z * a + c * b) * k)  # noqa: E731
    poly(s, [Q(-.80, -.16), Q(0, 0), Q(-.56, .06)], fill="FFFFFF", name=name + " far wing")
    poly(s, [Q(-.56, .06), Q(0, 0), Q(-.46, .24)], fill="A9BCD2", name=name + " fold")
    poly(s, [Q(-.50, .075), Q(0, 0), Q(-.36, .36)], fill=[(0, "FFFFFF"), (100, "DCE6F1")], ang=60, name=name + " near wing")


# ---- block letters: strokes on a 4 by 6 field. A stroke that starts with "d" is slanted and is cut level at both ends -----------

_O = [(0, 1), (1, 0), (3, 0), (4, 1), (4, 5), (3, 6), (1, 6), (0, 5)]
_L, _R = [(0, 0), (0, 6)], [(4, 0), (4, 6)]
LETTERS = {
    "A": [[(0, 0), (0, 5), (1, 6), (3, 6), (4, 5), (4, 0)], [(0, 2.6), (4, 2.6)]], "B": [[(0, 0), (0, 6), (3, 6), (4, 5), (4, 4.1), (3.1, 3.1), (0, 3.1)], [(3.1, 3.1), (4, 2.1), (4, 1), (3, 0), (0, 0)]],
    "C": [[(4, 4.6), (4, 5), (3, 6), (1, 6), (0, 5), (0, 1), (1, 0), (3, 0), (4, 1), (4, 1.4)]], "D": [[(0, 0), (0, 6), (2.8, 6), (4, 4.8), (4, 1.2), (2.8, 0), (0, 0)]],
    "E": [[(3.5, 6), (0, 6), (0, 0), (3.5, 0)], [(0, 3), (2.9, 3)]], "F": [[(3.5, 6), (0, 6), (0, 0)], [(0, 3), (2.9, 3)]],
    "G": [[(4, 4.6), (4, 5), (3, 6), (1, 6), (0, 5), (0, 1), (1, 0), (3, 0), (4, 1), (4, 2.7), (2.5, 2.7)]], "H": [_L, _R, [(0, 3), (4, 3)]],
    "I": [[(0, 0), (0, 6)]], "J": [[(4, 6), (4, 1), (3, 0), (1, 0), (0, 1), (0, 1.6)]], "K": [_L, ["d", (.4, 2.5), (4, 6)], ["d", (1.3, 3.6), (4, 0)]], "L": [[(0, 6), (0, 0), (3.4, 0)]],
    "M": [_L, [(5, 0), (5, 6)], ["d", (0, 6), (2.5, 1.6)], ["d", (5, 6), (2.5, 1.6)]], "N": [_L, _R, ["d", (0, 6), (4, 0)]], "O": [_O + _O[:2]], "P": [[(0, 0), (0, 6), (3, 6), (4, 5), (4, 3.6), (3, 2.6), (0, 2.6)]],
    "Q": [_O + _O[:2], ["d", (2.4, 1.8), (4.2, -.2)]], "R": [[(0, 0), (0, 6), (3, 6), (4, 5), (4, 3.8), (3, 2.8), (0, 2.8)], ["d", (2.2, 2.8), (4, 0)]],
    "S": [[(4, 4.6), (4, 5), (3, 6), (1, 6), (0, 5), (0, 4.1), (1, 3.1), (3, 2.9), (4, 1.9), (4, 1), (3, 0), (1, 0), (0, 1), (0, 1.4)]], "T": [[(0, 6), (4, 6)], [(2, 6), (2, 0)]],
    "U": [[(0, 6), (0, 1), (1, 0), (3, 0), (4, 1), (4, 6)]], "V": [["d", (0, 6), (2, 0)], ["d", (4, 6), (2, 0)]], "W": [["d", (0, 6), (1.5, 0)], ["d", (3, 6), (1.5, 0)], ["d", (3, 6), (4.5, 0)], ["d", (6, 6), (4.5, 0)]],
    "X": [["d", (0, 0), (4, 6)], ["d", (0, 6), (4, 0)]], "Y": [["d", (0, 6), (2, 2.8)], ["d", (4, 6), (2, 2.8)], [(2, 3), (2, 0)]], "Z": [[(0, 6), (4, 6)], [(0, 0), (4, 0)], ["d", (4, 6), (0, 0)]],
    "0": [_O + _O[:2]], "1": [[(1.4, 6), (1.4, 0)], ["d", (1.4, 6), (0, 4.6)]], "2": [[(0, 5), (1, 6), (3, 6), (4, 5), (4, 4)], ["d", (4, 4), (0, 0)], [(0, 0), (4, 0)]],
    "3": [[(0, 5), (1, 6), (3, 6), (4, 5), (4, 4.1), (3, 3.1), (1.6, 3.1)], [(3, 3.1), (4, 2.1), (4, 1), (3, 0), (1, 0), (0, 1)]], "4": [[(0, 6), (0, 2.6), (4, 2.6)], [(4, 6), (4, 0)]],
    "5": [[(4, 6), (0, 6), (0, 3.4), (3, 3.4), (4, 2.4), (4, 1), (3, 0), (1, 0), (0, 1)]], "6": [[(4, 5), (3, 6), (1, 6), (0, 5), (0, 1), (1, 0), (3, 0), (4, 1), (4, 2.4), (3, 3.4), (0, 3.4)]],
    "7": [[(0, 6), (4, 6)], ["d", (4, 6), (1.4, 0)]], "8": [_O + _O[:2], [(0, 3), (4, 3)]], "9": [[(0, 1), (1, 0), (3, 0), (4, 1), (4, 5), (3, 6), (1, 6), (0, 5), (0, 3.6), (1, 2.6), (4, 2.6)]]}


def stroke(path, w):
    """a thick stroke with sharp joints and square ends: its left and right edge"""
    path = list(path)
    if len(path) == 2 or (path[0] != path[-1] and path[:2] != path[-2:]):
        for i, j in ((0, 1), (-1, -2)):
            m = math.dist(path[i], path[j])
            path[i] = tuple(path[i][k] + (path[i][k] - path[j][k]) * w / 2 / m for k in (0, 1))
    L_, R_ = [], []
    n = len(path)
    for i, (x, y) in enumerate(path):
        ds = []
        if i:
            m = math.dist(path[i - 1], path[i])
            ds.append(((x - path[i - 1][0]) / m, (y - path[i - 1][1]) / m))
        if i < n - 1:
            m = math.dist(path[i + 1], path[i])
            ds.append(((path[i + 1][0] - x) / m, (path[i + 1][1] - y) / m))
        a, b = ds[0], ds[-1]
        nx, ny = -(a[1] + b[1]), a[0] + b[0]
        m = math.hypot(nx, ny) or 1
        nx, ny = nx / m, ny / m
        k = w / 2 / max(.42, nx * -b[1] + ny * b[0])
        L_.append((x + nx * k, y + ny * k))
        R_.append((x - nx * k, y - ny * k))
    return L_, R_


def slant(p, q, w):
    """a slanted stroke cut level at both ends"""
    (x0, y0), (x1, y1) = (p, q) if p[1] < q[1] else (q, p)
    g = (x1 - x0) / (y1 - y0)
    e = w / 2 * math.hypot(1, g)
    x0, x1, y0, y1 = x0 - g * w / 2 * .0, x1, y0 - w / 2, y1 + w / 2
    lo, hi = min(x0, x1) - w * .5, max(x0, x1) + w * .5       # never wider than the stems it meets
    return _clip_to([(x0 - e, y0), (x0 + e, y0), (x1 + e, y1), (x1 - e, y1)], [(lo, y0 - 1), (hi, y0 - 1), (hi, y1 + 1), (lo, y1 + 1)])


def word(I, text, x, y, z, h, room=2.6, col=TEAL, side="B3A9DE", t=.24, plane="l", name="Word"):
    """stands up to four block letters side by side; they shrink together until they fit the room"""
    G = [LETTERS[ch] for ch in text.upper()[:4] if ch in LETTERS]
    w, sq, gap = 1.42, .60, .62
    xs = [[p[0] * sq for g in q for p in g if p != "d"] for q in G]
    total = sum(max(v) + w for v in xs) + gap * (len(G) - 1)
    u = min(h / (6 + w), room / total)
    a = 0
    for g_, v in zip(G, xs):
        fronts, edges = [], []
        P = lambda q: ((q[0] + w / 2) * u + a, (q[1] + w / 2) * u)  # noqa: E731
        for g in g_:
            if g[0] == "d":
                R_ = [P(q) for q in slant((g[1][0] * sq, g[1][1]), (g[2][0] * sq, g[2][1]), w * .96)]
                fronts.append(R_)
                edges.append(R_)
            else:
                L_, K = stroke([(p[0] * sq, p[1]) for p in g], w)
                fronts += [[P(q) for q in (L_[i], L_[i + 1], K[i + 1], K[i])] for i in range(len(g) - 1)]
                edges.append([P(q) for q in L_ + K[::-1]])
        I.stand(plane, x, y, z, fronts, t, col, face=col, side=side, name=name + " letter", edges=edges)
        a += (max(v) + w + gap) * u
    return a
