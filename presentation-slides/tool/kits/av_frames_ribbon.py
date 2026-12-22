"""Helpers for the ribbon pages and the corner view scenes: the road ribbon with its centre line, a faint net of points, and small
solids that stand on a corner view floor (panes, coins, dials, climbing arrow, towers). Only group A uses them."""
from av_frames_glass import *


def spline(P, n=14):
    """a smooth path through the points"""
    out = []
    Q = [P[0]] + list(P) + [P[-1]]
    for i in range(1, len(Q) - 2):
        a, b, c, d = Q[i - 1], Q[i], Q[i + 1], Q[i + 2]
        for k in range(n):
            t = k / n
            out.append(tuple(.5 * (2 * b[j] + (c[j] - a[j]) * t + (2 * a[j] - 5 * b[j] + 4 * c[j] - d[j]) * t * t + (3 * b[j] - a[j] - 3 * c[j] + d[j]) * t ** 3) for j in (0, 1)))
    return out + [P[-1]]


def even(P, n=220):
    """the same path with points at even steps"""
    L_ = [0]
    for a, b in zip(P, P[1:]):
        L_.append(L_[-1] + math.dist(a, b))
    out, k = [], 0
    for i in range(n + 1):
        d = L_[-1] * i / n
        while k < len(L_) - 2 and L_[k + 1] < d:
            k += 1
        f = (d - L_[k]) / ((L_[k + 1] - L_[k]) or 1)
        out.append((P[k][0] + (P[k + 1][0] - P[k][0]) * f, P[k][1] + (P[k + 1][1] - P[k][1]) * f))
    return out


def smooth(P, m=9, times=3):
    """rounds every small kink away; the two ends stay"""
    for _ in range(times):
        Q = []
        for i in range(len(P)):
            k = min(m, i, len(P) - 1 - i)
            w = P[i - k:i + k + 1]
            Q.append(tuple(sum(q[j] for q in w) / len(w) for j in range(len(P[0]))))
        P = Q
    return P


def road(s, path, widths, stops, ang, line_w=2.0, shade_col=None, name="Road ribbon", at=.0):
    """A thick ribbon along a path, drawn as one filled shape with two smooth edges, with a thin white line inside it.
    widths: (share of the way, width) pairs, so the ribbon can narrow at a bend. Returns the middle of the ribbon."""
    P = smooth(even(path))
    n = len(P) - 1
    W = []
    for i in range(n + 1):
        q = i / n
        for (a, wa), (b, wb) in zip(widths, widths[1:]):
            if a <= q <= b:
                f = (q - a) / ((b - a) or 1)
                W.append((wa + (wb - wa) * (f * f * (3 - 2 * f)),))
                break
    W = [w[0] for w in smooth(W, 7, 2)]
    A, B, M = [], [], []
    for i, (x, y) in enumerate(P):
        a, b = P[max(0, i - 2)], P[min(n, i + 2)]
        d = math.dist(a, b) or 1
        nx, ny = -(b[1] - a[1]) / d, (b[0] - a[0]) / d
        k = W[i] / 2
        A.append((x + nx * k, y + ny * k))
        B.append((x - nx * k, y - ny * k))
        M.append((x + nx * k * at, y + ny * k * at))
    sh = poly(s, A + B[::-1], fill=stops, ang=ang, name=name)
    if shade_col:
        shadow(sh, 12, 5, 60, 42, shade_col)
    poly(s, M, close=False, line="FFFFFF", lw=line_w, name="Road line")
    return P


def flare(s, x, y, r, name="Light point", hue="3D93EE"):
    """A point of light on a dark page: a white core in a glow that ends clear."""
    return oval(s, x - r, y - r, 2 * r, 2 * r, fill=[(0, "FFFFFF", 100), (9, tint(hue, .8), 86), (22, tint(hue, .38), 46), (45, hue, 18), (72, shade(hue, .1), 5), (100, shade(hue, .1), 0)], radial=True, name=name)


def mesh(s, box, n, seed, away=1, keep=(), name="Point mesh", thin=None):
    """A very quiet mesh of points: dense at the page edge, thin lines from each node to many others, mostly large blurred dots,
    fading out toward the middle of the page and toward the words. No dot or line enters a box in keep. away: 1 = the edge is at the
    right, -1 = left. thin: (y, share) keeps only a share of the nodes below y."""
    r, r2 = random.Random(seed), random.Random(seed + 99)
    x, y, w, h = box
    P = []
    for _ in range(n * 40):
        if len(P) >= n:
            break
        q = 1 - r.random() ** 1.9
        q = q if away > 0 else 1 - q
        p = (x + w * q, y + h * r.random())
        if thin and p[1] > thin[0] and r.random() > thin[1]:
            continue
        e = .12 + .75 * r2.random() ** 2                                       # a loose edge, so the nodes do not line up along the box
        if any(a - e < p[0] < c + e and b - e < p[1] < d + e for a, b, c, d in keep) or any(math.dist(p, o) < .16 for o in P):
            continue
        P.append(p)

    def far(p):
        """how far from the nearest box of words, 0 to 1"""
        return min([1.0] + [math.hypot(max(a - p[0], 0, p[0] - c), max(b - p[1], 0, p[1] - d)) / 1.25 for a, b, c, d in keep])
    depth = lambda p: ((p[0] - x) / w if away > 0 else 1 - (p[0] - x) / w) * (.15 + .85 * far(p))  # noqa: E731
    hits = lambda a, b: any(k[0] - .05 < a[0] + (b[0] - a[0]) * i / 30 < k[2] + .05 and k[1] - .05 < a[1] + (b[1] - a[1]) * i / 30 < k[3] + .05 for k in keep for i in range(31))  # noqa: E731
    seen, bands = set(), {0: [], 1: [], 2: []}
    for i, p in enumerate(P):
        near = sorted((math.dist(p, o), j) for j, o in enumerate(P) if j != i)
        for d, j in near[:5] + near[7:15:4]:
            if (j, i) in seen or (i, j) in seen or d > 1.9 or hits(p, P[j]):
                continue
            seen.add((i, j))
            q = min(depth(p), depth(P[j]))
            if q > .12:
                bands[2 if q > .62 else 1 if q > .34 else 0].append([p, P[j]])
    for k, al in ((0, 30), (1, 62), (2, 100)):
        if bands[k]:
            multi(s, bands[k], close=False, line="ECEFF3", lw=.5, line_alpha=al, name=name + " links")
    small = P[::3]
    big = [p for i, p in enumerate(P) if i % 3]
    for lo, hi, al in ((.10, .34, 40), (.34, .62, 72), (.62, 1.01, 100)):
        for j, (rad_, blur) in enumerate(((.075, 3.0), (.052, 2.0))):
            g = [arc(px, py, rad_ * (.85 + .3 * ((i * 5) % 4) / 3), 0, 340, 17) for i, (px, py) in enumerate(big) if i % 2 == j and lo <= depth((px, py)) < hi]
            if g:
                soft(multi(s, g, fill="DFE4EA", alpha=al, name=name + " soft dots"), blur)
        g = [arc(px, py, .015 + .014 * ((i * 7) % 5) / 4, 0, 330, 11) for i, (px, py) in enumerate(small) if lo <= depth((px, py)) < hi]
        if g:
            multi(s, g, fill="E3E7EC", alpha=al, name=name + " dots")


class Stage(Iso):
    """The corner view floor. x runs down to the right, y down to the left, z up. s = -y runs up to the right."""

    def q(self, x, run, z=0):
        return self.p(x, -run, z)

    def pane(self, x, run, z, w, h, t=.07, r=.08, face=None, rim="E8F1FC", side="8FB2DE", lw=.9, alpha=None, name="Pane"):
        """An upright panel that faces down to the right. Returns a map from (0..w, 0..h) on its face to the page."""
        out = _round(w, h, r)
        f = [self.q(x, run + a, z + b) for a, b in out]
        k = [self.q(x - t, run + a, z + b) for a, b in out]
        poly(self.s, _hull(f + k), fill=side, alpha=alpha, line=rim, lw=.5, line_alpha=60, name=name + " side")
        poly(self.s, f, fill=face or [(0, "F7FAFE"), (100, "C9DDF5")], ang=60, alpha=alpha, line=rim, lw=lw, name=name)
        return lambda a, b: self.q(x, run + a, z + b)

    def coins(self, x, y, z, r, n, h=.085, col=AMBER, lit=None, name="Coins"):
        import random
        j = random.Random(int(x * 100 + y * 10) + n)
        for i in range(n):
            dx = j.uniform(-.02, .02)
            self.coin(x + dx, y - dx, z + i * h, r, h, lit if lit and i == n - 1 else col, name)
        X, Y = self.p(x, y, z + n * h)
        a, b = 1.2247 * r * self.u * .66, .7071 * r * self.u * .66
        oval(self.s, X - a, Y - b, 2 * a, 2 * b, fill=[(0, shade(col, .06)), (100, tint(col, .22))], ang=60, line=shade(col, .22), lw=.8, name=name + " rim")

    def coin(self, x, y, z, r, h, col, name="Coin"):
        """one coin that lies flat: a ridged wall and a light top"""
        A, B = 1.2247 * r * self.u, .7071 * r * self.u
        X, Y = self.p(x, y, z)
        H = h * self.u
        low = [(X + A * math.cos(math.radians(t)), Y + B * math.sin(math.radians(t))) for t in range(0, 181, 6)]
        poly(self.s, low + [(p, q - H) for p, q in reversed(low)], fill=[(0, shade(col, .10)), (30, tint(col, .10)), (62, col), (100, shade(col, .34))], ang=0, name=name + " wall")
        multi(self.s, [[(p, q - H * .18), (p, q - H * .82)] for p, q in low[2:-2:2]], close=False, line=shade(col, .38), lw=.6, line_alpha=80, name=name + " ridges")
        oval(self.s, X - A, Y - H - B, 2 * A, 2 * B, fill=[(0, tint(col, .52)), (100, tint(col, .10))], ang=50, line=tint(col, .55), lw=.6, name=name + " top")

    def cast(self, run, reach=(.55, -.10), z=0, col="010814", alpha=62, blur=2.0, name="Cast shadow"):
        """a tight shadow with straight edges that starts at the foot of a solid. run: its foot as (x, y) points"""
        A = [self.p(x, y, z) for x, y in run]
        B = [self.p(x + reach[0], y + reach[1], z) for x, y in run]
        return soft(poly(self.s, _hull(A + B), fill=[(0, col, alpha), (100, col, alpha * .45)], ang=0, name=name), blur)

    def solid(self, x, y, z, w, d, h, col, top=None, left=None, right=None, rim=None, name="Solid"):
        """a block with three clear tones and no outline: light top, deep left wall, mid right wall"""
        X, Y, Z = x + w, y + d, z + h
        T, L_, R_ = top or tint(col, .50), left or shade(col, .30), right or shade(col, .02)
        self.face([(x, Y, z), (X, Y, z), (X, Y, Z), (x, Y, Z)], fill=[(0, L_), (100, shade(L_, .22))], ang=90, name=name + " left")
        self.face([(X, Y, z), (X, y, z), (X, y, Z), (X, Y, Z)], fill=[(0, R_), (100, shade(R_, .18))], ang=90, name=name + " right")
        self.face([(x, y, Z), (X, y, Z), (X, Y, Z), (x, Y, Z)], fill=[(0, tint(T, .16)), (100, T)], ang=45, name=name + " top")
        if rim:
            self.face([(x, Y, Z), (X, Y, Z), (X, y, Z)], close=False, line=rim, lw=.6, line_alpha=55, name=name + " edge light")

    def on_left(self, x, Y, z, run, **kw):
        """a mark on the wall that faces down to the left; run holds (along, up) points"""
        return self.face([(x + a, Y, z + b) for a, b in run], **kw)

    def on_right(self, X, Y, z, run, **kw):
        return self.face([(X, Y - a, z + b) for a, b in run], **kw)

    def rack(self, x, y, z, w, d, h, n=8, name="Server tower"):
        self.solid(x, y, z, w, d, h, "14335C", top="4C7DB8", left="0E2747", right="1E4678", rim="8CC4F5", name=name)
        g = (h - .16) / n
        for k in range(n):
            b = z + .09 + k * g
            self.on_left(x, y + d, b, [(w * .10, 0), (w * .90, 0), (w * .90, g * .72), (w * .10, g * .72)], fill=[(0, "2B5C97"), (100, "17406F")], ang=90, name=name + " unit")
            self.on_left(x, y + d, b, [(w * .16, g * .26), (w * .52, g * .26), (w * .52, g * .46), (w * .16, g * .46)], fill="9AD0FF", name=name + " light bar")
            c = (TEAL, AMBER, TEAL, CORAL)[k % 4]
            multi(self.s, [[self.p(x + w * q + .022 * math.cos(math.radians(t)), y + d, b + g * .36 + .022 * math.sin(math.radians(t))) for t in range(0, 360, 45)] for q in (.66, .78)], fill=tint(c, .25), name=name + " lamps")
        multi(self.s, [[self.p(x + w, y + d - d * .16, z + .14 + k * .085), self.p(x + w, y + d - d * .84, z + .14 + k * .085)] for k in range(int((h - .3) / .085))], close=False, line="0A1F3B", lw=1.1, name=name + " vents")

    def turbine(self, x, y, z, h, blade=.62, turn=8, name="Wind turbine"):
        """a white mast with three blades, drawn upright on the page"""
        X, Y = self.p(x, y, z)
        u = self.u
        a, b, H = .055 * u, .026 * u, h * u
        poly(self.s, [(X - a, Y), (X + a, Y + .01), (X + b, Y - H), (X - b, Y - H)], fill=[(0, "FFFFFF"), (45, "E6EDF6"), (100, "8FA3BD")], ang=0, name=name + " mast")
        hx, hy = X, Y - H
        poly(self.s, [(hx - .05 * u, hy - .05 * u), (hx + .16 * u, hy - .035 * u), (hx + .16 * u, hy + .035 * u), (hx - .05 * u, hy + .05 * u)], fill="B9C7D9", name=name + " housing")
        for k in range(3):
            t = math.radians(-90 + turn + 120 * k)
            c, s_ = math.cos(t), math.sin(t)
            L_ = blade * u
            Q = lambda f, g: (hx + c * L_ * f - s_ * g * u, hy + s_ * L_ * f + c * g * u)  # noqa: E731
            poly(self.s, [Q(.02, -.018), Q(.22, -.052), Q(1, -.004), Q(1, .004), Q(.2, .016), Q(.02, .018)], fill=[(0, "FFFFFF"), (100, "C6D3E4")], ang=60, name=name + " blade")
        oval(self.s, hx - .05 * u, hy - .05 * u, .10 * u, .10 * u, fill=[(0, "FFFFFF"), (100, "9FB2CB")], ang=60, name=name + " hub")

    def truck(self, x, y, z=0, col=CORAL, name="Truck"):
        """a small box truck that faces down to the left: x, y is the far corner of its load"""
        self.cast([(x, y), (x + .52, y), (x + .52, y + 1.62), (x, y + 1.62)], (.42, -.06), z, name=name + " shadow")
        for q in (.24, 1.36):
            self._wheel(x + .53, y + q, z + .13, .13)
        self.solid(x + .02, y + .02, z + .14, .48, 1.52, .08, "2A3441", top="4A5565", name=name + " frame")
        self.solid(x, y, z + .22, .52, 1.12, .72, "E3EAF3", top="FFFFFF", left="B4C3D6", right="D5DFEB", name=name + " load")
        self.on_right(x + .52, y + 1.12, z + .22, [(.0, .30), (1.12, .30), (1.12, .44), (0, .44)], fill=col, name=name + " stripe")
        self.solid(x + .01, y + 1.17, z + .16, .50, .40, .56, col, name=name + " cab")
        self.on_left(x + .01, y + 1.57, z + .16, [(.06, .26), (.44, .26), (.44, .48), (.06, .48)], fill=[(0, "DCEEFF"), (100, "6FA8E0")], ang=60, name=name + " front window")
        self.on_right(x + .51, y + 1.57, z + .16, [(.06, .26), (.28, .26), (.28, .48), (.06, .48)], fill=[(0, "F2F8FF"), (100, "9CC6EE")], ang=60, name=name + " side window")
        for a in (.07, .35):
            self.on_left(x + .01, y + 1.57, z + .16, [(a, .06), (a + .08, .06), (a + .08, .12), (a, .12)], fill="FFE7B0", name=name + " head light")

    def _wheel(self, x, y, z, r, name="Wheel"):
        for k, c in ((1.0, "0B1626"), (.52, "AAB8C9")):
            self.face([(x, y + r * k * math.cos(math.radians(t)), z + r * k * math.sin(math.radians(t))) for t in range(0, 360, 20)], fill=c, name=name)

    def dial(self, x, run, z, r, share, col="4E9BEA", back="FFFFFF", balpha=26, w=.30, name="Dial"):
        P = lambda q, k: self.q(x, run + k * math.cos(math.radians(q)), z + k * math.sin(math.radians(q)))  # noqa: E731
        full = [90 - 360 * i / 48 for i in range(49)]
        cut = [90 - 360 * share * i / 30 for i in range(31)]
        poly(self.s, [P(q, r) for q in full] + [P(q, r * (1 - w)) for q in reversed(full)], fill=back, alpha=balpha, name=name + " track")
        poly(self.s, [P(q, r) for q in cut] + [P(q, r * (1 - w)) for q in reversed(cut)], fill=col, name=name)

    def climb(self, path, x0, x1, thick=.34, tread=("CFE6FB", "9CCBF6"), riser=("5CA5EC", "2C76C8"), side=("0F3A6B", "071F3F"), name="Growth path"):
        """A thick folded block that climbs to the upper right and ends in a small solid arrow head: light treads, darker risers and
        a deep side wall. path: (run, height) points; the last stretch carries the head."""
        segs = list(zip(path[:-1], path[1:]))
        SD = [(0, side[0]), (100, side[1])]
        for k in range(len(segs) - 1, -1, -1):
            (sa, za), (sb, zb) = segs[k]
            up = zb - za > .05
            st = [(0, riser[1]), (100, riser[0])] if up else [(0, tread[1]), (100, tread[0])]
            if k == len(segs) - 1:
                f = .56
                hs, hz = sa + (sb - sa) * f, za + (zb - za) * f
                e, m = (x1 - x0) * .30, (x0 + x1) / 2
                D = lambda x, s_, z: (x, -s_, z - thick)  # noqa: E731
                self.face([(x1 + e, -hs, hz), (m, -sb, zb), D(m, sb, zb), D(x1 + e, hs, hz)], fill=SD, ang=60, name=name + " head side")
                self.face([(x1, -hs, hz), (x1 + e, -hs, hz), D(x1 + e, hs, hz), D(x1, hs, hz)], fill=[(0, "1B5596"), (100, side[0])], ang=90, name=name + " head foot")
                self.face([(x0 - e, -hs, hz), (x0, -hs, hz), D(x0, hs, hz), D(x0 - e, hs, hz)], fill=[(0, "1B5596"), (100, side[0])], ang=90, name=name + " head foot")
                self.face([(x1, -sa, za), (x1, -hs, hz), D(x1, hs, hz), D(x1, sa, za)], fill=SD, ang=90, name=name + " side")
                self.face([(x0, -sa, za), (x1, -sa, za), (x1, -hs, hz), (x1 + e, -hs, hz), (m, -sb, zb), (x0 - e, -hs, hz), (x0, -hs, hz)],
                          fill=[(0, riser[1]), (45, riser[0]), (100, "A9D3F8")], ang=300, name=name + " head")
                continue
            self.face([(x1, -sa, za), (x1, -sb, zb), (x1, -sb, zb - thick), (x1, -sa, za - thick)], fill=SD, ang=90, name=name + " side")
            self.face([(x0, -sa, za), (x1, -sa, za), (x1, -sb, zb), (x0, -sb, zb)], fill=st, ang=300, name=name + (" riser" if up else " tread"))
        (sa, za) = path[0]
        self.face([(x0, -sa, za), (x1, -sa, za), (x1, -sa, za - thick), (x0, -sa, za - thick)], fill=[(0, "2F7FD6"), (100, "174A86")], ang=90, name=name + " end")

    def tower(self, x, y, w, d, h, col="123C6E", lit="8FC5F7", floors=8, bays=3, seed=1, glow=True, name="Tower"):
        """A block with rows of lit windows on both walls."""
        import random
        r = random.Random(seed)
        x1, y1 = x + w, y + d
        self.face([(x, y1, 0), (x1, y1, 0), (x1, y1, h), (x, y1, h)], fill=[(0, tint(col, .06)), (100, shade(col, .35))], ang=90, name=name + " left")
        self.face([(x1, y1, 0), (x1, y, 0), (x1, y, h), (x1, y1, h)], fill=[(0, tint(col, .26)), (100, shade(col, .10))], ang=90, name=name + " right")
        self.face([(x, y, h), (x1, y, h), (x1, y1, h), (x, y1, h)], fill=[(0, "8CC4F5"), (100, "3F7FC6")], ang=45, line=lit, lw=.6, line_alpha=60, name=name + " roof")
        on, off = [], []
        g = h / (floors + .6)
        for f in range(floors):
            z0 = g * (f + .42)
            for side in (0, 1):
                n = bays
                span = (w if side == 0 else d) * .84
                o = (w if side == 0 else d) * .08
                bw = span / n
                for b in range(n):
                    a0, a1 = o + b * bw + bw * .14, o + (b + 1) * bw - bw * .14
                    if side == 0:
                        pts = [self.p(x + a0, y1, z0), self.p(x + a1, y1, z0), self.p(x + a1, y1, z0 + g * .5), self.p(x + a0, y1, z0 + g * .5)]
                    else:
                        pts = [self.p(x1, y1 - a0, z0), self.p(x1, y1 - a1, z0), self.p(x1, y1 - a1, z0 + g * .5), self.p(x1, y1 - a0, z0 + g * .5)]
                    (on if r.random() < .52 else off).append(pts)
        if off:
            multi(self.s, off, fill=lit, alpha=22, name=name + " dim windows")
        if on:
            multi(self.s, on, fill=lit, alpha=92, name=name + " lit windows")


def _round(w, h, r, n=5):
    r = min(r, w / 2, h / 2)
    out = []
    for cx, cy, a0 in ((w - r, h - r, 0), (r, h - r, 90), (r, r, 180), (w - r, r, 270)):
        out += [(cx + r * math.cos(math.radians(a0 + 90 * i / n)), cy + r * math.sin(math.radians(a0 + 90 * i / n))) for i in range(n + 1)]
    return out


def _hull(P):
    P = sorted(set((round(x, 5), round(y, 5)) for x, y in P))
    def half(Q):
        o = []
        for p in Q:
            while len(o) > 1 and (o[-1][0] - o[-2][0]) * (p[1] - o[-2][1]) - (o[-1][1] - o[-2][1]) * (p[0] - o[-2][0]) <= 0:
                o.pop()
            o.append(p)
        return o
    a, b = half(P), half(P[::-1])
    return a[:-1] + b[:-1]


def chart_on(I, M, w, h, kind="line", ink="1F5FA8", soft_c="A9CDF3", seed=2):
    """A small chart drawn on a pane: line, bars or area. M: the map that pane() gives back."""
    s = I.s
    if kind == "bars":
        v = (.32, .48, .42, .66, .84)
        bw = w * .74 / len(v)
        multi(s, [[M(w * .13 + i * bw, h * .14), M(w * .13 + i * bw + bw * .62, h * .14), M(w * .13 + i * bw + bw * .62, h * .14 + h * .62 * q), M(w * .13 + i * bw, h * .14 + h * .62 * q)] for i, q in enumerate(v[:-1])], fill=soft_c, name="Pane bars")
        i, q = len(v) - 1, v[-1]
        poly(s, [M(w * .13 + i * bw, h * .14), M(w * .13 + i * bw + bw * .62, h * .14), M(w * .13 + i * bw + bw * .62, h * .14 + h * .62 * q), M(w * .13 + i * bw, h * .14 + h * .62 * q)], fill=ink, name="Pane bar lit")
        return
    v = (.18, .34, .28, .52, .46, .74, .92)
    P = [(w * .10 + w * .78 * i / (len(v) - 1), h * .14 + h * .62 * q) for i, q in enumerate(v)]
    if kind == "area":
        S = spline(P, 8)
        poly(s, [M(*p) for p in S] + [M(P[-1][0], h * .14), M(P[0][0], h * .14)], fill=[(0, ink, 85), (100, soft_c, 45)], ang=90, name="Pane area")
        poly(s, [M(*p) for p in S], close=False, line="FFFFFF", lw=1.4, name="Pane line")
    else:
        multi(s, [[M(w * .10, h * (.14 + .155 * k)), M(w * .88, h * (.14 + .155 * k))] for k in range(5)], close=False, line=soft_c, lw=.5, line_alpha=80, name="Pane grid")
        poly(s, [M(*p) for p in P], close=False, line=ink, lw=1.9, name="Pane line")
        multi(s, [[M(a + .030 * math.cos(math.radians(q)), b + .030 * math.sin(math.radians(q))) for q in range(0, 360, 30)] for a, b in P], fill="FFFFFF", line=ink, lw=1.0, name="Pane points")


def head_bar(I, M, w, h, col="1F5FA8", k=.12):
    """the title strip of a window, with three small dots"""
    poly(I.s, [M(0, h * (1 - k)), M(w, h * (1 - k)), M(w, h), M(0, h)], fill=col, name="Window strip")
    multi(I.s, [[M(w * .05 + j * w * .045 + h * .022 * math.cos(math.radians(q)), h * (1 - k / 2) + h * .022 * math.sin(math.radians(q))) for q in range(0, 360, 30)] for j in range(3)], fill="FFFFFF", name="Window dots")
