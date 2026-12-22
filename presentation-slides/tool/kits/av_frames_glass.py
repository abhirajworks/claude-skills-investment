"""See-through glass as native shapes: thick boxes with bright rims, layered round plinths, upright solids, hoops, orbits, light traces."""
import math
import random

from av_frames import *
from fx_kit import Iso, arc, mix, multi, poly, shade, soft, tint

LIT = "2B79D4"                                     # the one bright blue
ICE, HAZE = "DCE9FA", "A9C4E8"


def gline(s, pts, lw=1.0, a0=95, a1=35, ang=60, color="FFFFFF", name="Rim", close=False):
    return fade_line(s, pts, color, lw, ((0, a0), (50, a1), (100, a0 * .8)), ang=ang, name=name, close=close)


def spark(s, x, y, r, strength=90, name="Glint"):
    """A point of light on a rim."""
    oval(s, x - r, y - r * .62, 2 * r, 1.24 * r, fill=[(0, "FFFFFF", strength), (18, "FFFFFF", strength * .62), (38, "FFFFFF", strength * .30), (60, "FFFFFF", strength * .11), (82, "FFFFFF", strength * .03), (100, "FFFFFF", 0)], radial=True, name=name)


def shade_pool(s, x, y, w, h, color="6C8CBB", alpha=38, blur=26, name="Soft shade"):
    soft(oval(s, x, y, w, h, fill=color, alpha=alpha, name=name), blur)


class Glass(Iso):
    def face2(self, pts, stops, ang=90, name="Glass", line=None, lw=.6, la=60):
        return poly(self.s, [self.p(*q) for q in pts], fill=stops, ang=ang, line=line, lw=lw, line_alpha=la, name=name)

    def back(self, x, y, z, w, d, h, col=HAZE, name="Glass box"):
        """the two far walls and the floor of a glass box"""
        X, Y, Z = x + w, y + d, z + h
        self.face2([(x, y, z), (X, y, z), (X, Y, z), (x, Y, z)], [(0, tint(col, .35), 70), (100, tint(col, .75), 45)], 45, name + " floor")
        self.face2([(x, y, z), (X, y, z), (X, y, Z), (x, y, Z)], [(0, "FFFFFF", 26), (100, col, 40)], 90, name + " far wall")
        self.face2([(x, y, z), (x, Y, z), (x, Y, Z), (x, y, Z)], [(0, "FFFFFF", 34), (100, col, 34)], 90, name + " far wall")
        for a, b in (((x, y, z), (x, y, Z)), ((x, y, z), (X, y, z)), ((x, y, z), (x, Y, z))):
            gline(self.s, [self.p(*a), self.p(*b)], .75, 60, 40, name=name + " far rim")

    def front(self, x, y, z, w, d, h, col=HAZE, wall=.07, name="Glass box", strength=1.0, top=True, sheen=True):
        """the near walls, the lid, bright double rims and a sheen"""
        X, Y, Z = x + w, y + d, z + h
        k = strength
        self.face2([(x, Y, z), (X, Y, z), (X, Y, Z), (x, Y, Z)], [(0, "FFFFFF", 46 * k), (22, tint(col, .30), 20 * k), (70, col, 26 * k), (100, "FFFFFF", 40 * k)], 68, name + " left wall")
        self.face2([(X, Y, z), (X, y, z), (X, y, Z), (X, Y, Z)], [(0, "FFFFFF", 38 * k), (35, col, 16 * k), (100, shade(col, .10), 34 * k)], 112, name + " right wall")
        if top:
            self.face2([(x, y, Z), (X, y, Z), (X, Y, Z), (x, Y, Z)], [(0, "FFFFFF", 66 * k), (55, tint(col, .45), 34 * k), (100, "FFFFFF", 56 * k)], 30, name + " lid")
        if sheen:
            a, b = .16, .34
            self.face2([(x + w * a, Y, z), (x + w * b, Y, z), (x + w * (b + .30), Y, Z), (x + w * (a + .30), Y, Z)], [(0, "FFFFFF", 34 * k), (100, "FFFFFF", 5)], 90, name + " sheen")
        m = wall
        P = self.p
        rims = [[P(x, Y, z), P(x, Y, Z)], [P(X, y, z), P(X, y, Z)], [P(x, Y, z), P(X, Y, z), P(X, y, z)]]
        for r in rims:
            gline(self.s, r, 1.6, 92, 55, name=name + " rim")
        if top:
            gline(self.s, [P(x, y, Z), P(X, y, Z), P(X, Y, Z), P(x, Y, Z)], 1.6, 96, 70, name=name + " rim", close=True)
        gline(self.s, [P(X, Y, z), P(X, Y, Z)], 2.6, 96, 62, name=name + " near rim")
        thin = [[P(x + m, Y, z + m), P(x + m, Y, Z - m), P(X - m, Y, Z - m), P(X - m, Y, z + m), P(x + m, Y, z + m)],
                [P(X, y + m, z + m), P(X, y + m, Z - m), P(X, Y - m, Z - m), P(X, Y - m, z + m), P(X, y + m, z + m)]]
        if top:
            thin.append([P(x + m, y + m, Z), P(X - m, y + m, Z), P(X - m, Y - m, Z), P(x + m, Y - m, Z), P(x + m, y + m, Z)])
        multi(self.s, thin, close=False, line="FFFFFF", lw=.6, line_alpha=62, name=name + " inner rim")
        multi(self.s, thin[:2], close=False, line=shade(col, .28), lw=.4, line_alpha=30, name=name + " inner shade")

    def block(self, x, y, z, w, d, h, col, a=88, name="Slab", glow=True):
        """a coloured slab of thick glass, light gathering at its foot"""
        X, Y, Z = x + w, y + d, z + h
        self.face2([(x, Y, z), (X, Y, z), (X, Y, Z), (x, Y, Z)], [(0, shade(col, .06), a), (60, tint(col, .10), a), (100, tint(col, .42), a)], 90, name + " left")
        self.face2([(X, Y, z), (X, y, z), (X, y, Z), (X, Y, Z)], [(0, tint(col, .22), a), (60, tint(col, .30), a), (100, tint(col, .58), a)], 90, name + " right")
        self.face2([(x, y, Z), (X, y, Z), (X, Y, Z), (x, Y, Z)], [(0, tint(col, .30), a), (45, tint(col, .52), a), (100, tint(col, .78), a)], 62, name + " top")
        gline(self.s, [self.p(x, Y, Z), self.p(X, Y, Z), self.p(X, y, Z)], 1.0, 88, 60, name=name + " rim")
        gline(self.s, [self.p(X, Y, z), self.p(X, Y, Z)], .8, 80, 45, name=name + " rim")
        gline(self.s, [self.p(x, Y, Z), self.p(x, y, Z), self.p(X, y, Z)], .6, 60, 40, name=name + " rim")

    def dish(self, cx, cy, z, r, h, col=HAZE, a=70, name="Glass disc"):
        """one round step of a plinth, with light running along its wall"""
        A, B = 1.2247 * r * self.u, .7071 * r * self.u
        X, Y = self.p(cx, cy, z)
        H = h * self.u
        low = [(X + A * math.cos(math.radians(t)), Y + B * math.sin(math.radians(t))) for t in range(0, 181, 5)]
        poly(self.s, low + [(p, q - H) for p, q in reversed(low)],
             fill=[(0, "FFFFFF", a), (9, tint(col, .55), a), (22, shade(col, .05), a), (36, tint(col, .72), a), (52, col, a), (66, tint(col, .80), a), (82, shade(col, .06), a), (93, tint(col, .5), a), (100, "FFFFFF", a)],
             ang=0, name=name + " wall")
        oval(self.s, X - A, Y - H - B, 2 * A, 2 * B, fill=[(0, "FFFFFF", a * .85), (40, tint(col, .55), a * .8), (70, tint(col, .15), a * .8), (100, "FFFFFF", a)], ang=25, name=name + " top")
        gline(self.s, low, 1.2, 92, 45, 0, name=name + " rim")
        o = oval(self.s, X - A, Y - H - B, 2 * A, 2 * B, line="FFFFFF", lw=1.3, line_alpha=88, name=name + " rim")
        i = .955
        oval(self.s, X - A * i, Y - H - B * i, 2 * A * i, 2 * B * i, line="FFFFFF", lw=.6, line_alpha=50, name=name + " inner rim")
        return X, Y - H, A, B

    def solid_up(self, run, y, t, col, name="Solid", a=96, light=True, edge=70):
        """an outline drawn in (x, z), given a thickness and stood upright, facing down to the left"""
        n = len(run)
        area = sum(run[i][0] * run[(i + 1) % n][1] - run[(i + 1) % n][0] * run[i][1] for i in range(n))
        if area < 0:
            run = run[::-1]
        see = []
        for i in range(n):
            dx, dz = run[(i + 1) % n][0] - run[i][0], run[(i + 1) % n][1] - run[i][1]
            see.append(dz * 1.0 - dx * .82 * -1 * -1 > 1e-6 if False else (dz + (-dx) * .82) > 1e-6)
        starts = [i for i in range(n) if see[i] and not see[i - 1]] or ([0] if all(see) else [])
        for st in starts:
            seg = [run[st]]
            i = st
            while see[i % n] and len(seg) <= n:
                i += 1
                seg.append(run[i % n])
            poly(self.s, [self.p(q, y + t, z) for q, z in seg] + [self.p(q, y, z) for q, z in reversed(seg)],
                 fill=[(0, tint(col, .74), a), (45, tint(col, .40), a), (100, shade(col, .06), a)], ang=70, name=name + " side")
            gline(self.s, [self.p(q, y, z) for q, z in seg], .9, 80, 40, name=name + " far rim")
        F = [self.p(q, y + t, z) for q, z in run]
        poly(self.s, F, fill=[(0, shade(col, .04), a), (45, tint(col, .22), a), (100, tint(col, .74), a)], ang=80, name=name + " face")
        if light:                                   # light pooled in the lower middle of the face
            mx, mz = sum(q[0] for q in run) / n, min(q[1] for q in run) + .36 * (max(q[1] for q in run) - min(q[1] for q in run))
            inner = [(mx + (q - mx) * .72, mz + (z - mz) * .60) for q, z in run]
            soft(poly(self.s, [self.p(q, y + t, z) for q, z in inner], fill="FFFFFF", alpha=46, name=name + " light"), 11)
        gline(self.s, F, 1.1, 95, edge * .55, 60, name=name + " rim", close=True)
        return F


def hoop(s, cx, cy, a, b, turn, thick, depth, col=HAZE, part=None, name="Glass hoop"):
    """A thick glass hoop seen at a slant. a, b: half axes. part: (from, to) degrees draws only that stretch, to pass in front."""
    c, q = math.cos(math.radians(turn)), math.sin(math.radians(turn))

    def E(k, t, dx=0, dy=0):
        x, y = (a - k) * math.cos(math.radians(t)), (b - k * b / a) * math.sin(math.radians(t))
        return cx + dx + x * c - y * q, cy + dy + x * q + y * c
    t0, t1 = part or (0, 360)
    t0, t1 = (t0 - .3, t1 + .3) if part else (t0, t1)
    T = [t0 + (t1 - t0) * i / 72 for i in range(73)]
    full = part is None
    for dx, dy, stops in ((depth[0], depth[1], [(0, col, 62), (50, tint(col, .5), 40), (100, shade(col, .08), 62)]),
                          (0, 0, [(0, "FFFFFF", 92), (30, tint(col, .62), 72), (62, "FFFFFF", 84), (100, tint(col, .30), 80)])):
        out, inn = [E(0, t, dx, dy) for t in T], [E(thick, t, dx, dy) for t in T]
        if full:
            multi(s, [out[:-1], inn[:-1][::-1]], fill=stops, ang=50, name=name)
        else:
            poly(s, out + inn[::-1], fill=stops, ang=50, name=name + " front")
        for r in (out, inn):
            gline(s, r[:-1] if full else r, 1.0, 95, 55, 40, name=name + " rim", close=full)
    mid = [E(thick * .5, t) for t in T]
    fade_line(s, mid[:-1] if full else mid, shade(col, .05), .7, ((0, 60), (50, 15), (100, 60)), name=name + " seam", close=full)


def ball(s, x, y, r, col=LIT, name="Orbit ball"):
    shade_pool(s, x - r * .8, y + r * .4, 2 * r, 1.3 * r, alpha=45, blur=3)
    oval(s, x - r, y - r, 2 * r, 2 * r, fill=[(0, tint(col, .72)), (35, tint(col, .25)), (100, shade(col, .10))], ang=60, name=name)
    oval(s, x - r * .55, y - r * .70, r * .7, r * .5, fill="FFFFFF", alpha=70, name=name + " glint")


def traces(s, seed, starts, color="FFFFFF", alpha=62, lw=.75, keep=None, name="Light traces"):
    """Circuit lines that leave a point in one of the page's slanted directions, turn, and end in a node.
    starts: (x, y, direction in degrees, how many lines, length). keep: a box (x0, y0, x1, y1) of words that no line may enter."""
    def cut(run):
        if not keep:
            return run
        out = [run[0]]
        inside = lambda q: keep[0] < q[0] < keep[2] and keep[1] < q[1] < keep[3]  # noqa: E731
        if inside(run[0]):
            return []
        for a, b in zip(run, run[1:]):
            for i in range(1, 41):
                q = (a[0] + (b[0] - a[0]) * i / 40, a[1] + (b[1] - a[1]) * i / 40)
                if inside(q):
                    out.append((a[0] + (b[0] - a[0]) * max(0, i - 2) / 40, a[1] + (b[1] - a[1]) * max(0, i - 2) / 40))
                    return out
            out.append(b)
        return out

    r = random.Random(seed)
    A, B, ends, glyph = [], [], [], []
    for x, y, d, n, L in starts:
        nx, ny = -math.sin(math.radians(d)), math.cos(math.radians(d))
        turn = {30: (90, -30), 150: (90, 210), 210: (270, 150), 330: (270, 30), -30: (270, 30)}
        for k in range(n):
            px, py = x + nx * (k - (n - 1) / 2) * .17, y + ny * (k - (n - 1) / 2) * .17
            run, a = [(px, py)], d
            left = L * r.uniform(.55, 1.15)
            first = left * r.uniform(.35, .7)
            for step in range(r.choice((2, 3, 4))):
                m = first if step == 0 else (r.uniform(.25, .7) if step % 2 else r.uniform(.5, 1.8))
                px, py = px + math.cos(math.radians(a)) * m, py + math.sin(math.radians(a)) * m
                run.append((px, py))
                a = r.choice(turn[d % 360 if d % 360 in turn else d]) if a == d else d
            run = cut(run)
            if len(run) < 2 or sum(math.dist(u, v) for u, v in zip(run, run[1:])) < .6:
                continue
            (A if r.random() < .6 else B).append(run)
            if r.random() < .5:
                ends.append(run[-1])
    for R, al, w in ((A, alpha, lw), (B, alpha * .55, lw * .8)):
        if R:
            multi(s, R, close=False, line=color, lw=w, line_alpha=al, name=name)
    ok = [(x, y) for x, y in ends if .1 < x < 13.2 and .1 < y < 7.1]
    if ok:
        multi(s, [arc(x, y, .035, 0, 330, 11) for x, y in ok], fill=color, alpha=85, name=name + " nodes")
    return ok


def mini_bars(s, x, y, hs, step=.052, w=.030, slope=.5, color="FFFFFF", alpha=66, name="Small bars"):
    multi(s, [[(x + i * step, y + i * step * slope), (x + i * step + w, y + (i * step + w) * slope), (x + i * step + w, y + (i * step + w) * slope - h), (x + i * step, y + i * step * slope - h)]
              for i, h in enumerate(hs)], fill=color, alpha=alpha, name=name)


def chevrons(s, x, y, n=3, size=.10, slope=.5, color="FFFFFF", alpha=66, name="Chevrons"):
    R = []
    for i in range(n):
        a, b = x + i * size * 1.05, y + i * size * 1.05 * slope
        R.append([(a, b - size * .6), (a + size * .35, b - size * .6 + size * .35 * slope), (a + size * .95, b + size * .1), (a + size * .35, b + size * .55), (a, b + size * .55 - size * .35 * slope), (a + size * .5, b + size * .02)])
    multi(s, R, fill=color, alpha=alpha, name=name)


# ---- the objects a page can stand on its plinth -------------------------------------------------------------

def rrect(x, z, w, h, r, n=8):
    r = min(r, w / 2, h / 2)
    out = []
    for cx, cz, a0 in ((x + w - r, z + h - r, 0), (x + r, z + h - r, 90), (x + r, z + r, 180), (x + w - r, z + r, 270)):
        out += [(cx + r * math.cos(math.radians(a0 + 90 * i / n)), cz + r * math.sin(math.radians(a0 + 90 * i / n))) for i in range(n + 1)]
    return out


def shield(cx, z, w, h):
    """a shield outline standing on its point"""
    from fx_kit import bez
    R = [(0, 1.0)] + bez((0, 1.0), (.14, .90), (.30, .86), (.5, .85), 8)[1:] + [(.5, .55)] + bez((.5, .55), (.5, .26), (.30, .10), (0, 0), 14)[1:]
    pts = [(cx + a * w, z + b * h) for a, b in R]
    return pts + [(cx - a * w, z + b * h) for a, b in reversed(R[1:-1])]


def house(cx, z, w, h):
    """a gable front with a chimney"""
    return [(cx + a * w, z + b * h) for a, b in ((-.40, 0), (.40, 0), (.40, .52), (.52, .52), (.30, .74), (.30, .92), (.18, .92), (.18, .86), (0, 1.02), (-.52, .52), (-.40, .52))]
