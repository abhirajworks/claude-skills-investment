"""Thick glass for the glass pages: cases with a tube for a frame, deep drawers, shaded round plinths, a square plinth with cut ends,
a leaning share ring, floating label plates, and circuit lines that fan out from the plinth and keep clear of words and small marks."""
from av_frames_glass import *


def rr(w, h, i, r, n=5):
    """a rounded outline inside (0..w, 0..h), moved in by i"""
    r = max(.012, r - i)
    out = []
    for cx, cy, a0 in ((w - i - r, h - i - r, 0), (i + r, h - i - r, 90), (i + r, i + r, 180), (w - i - r, i + r, 270)):
        out += [(cx + r * math.cos(math.radians(a0 + 90 * k / n)), cy + r * math.sin(math.radians(a0 + 90 * k / n))) for k in range(n + 1)]
    return out


def strip(s, M, w, h, r, i0, i1, stops, ang, name):
    """the ring between two insets of a face"""
    A, B = [M(*q) for q in rr(w, h, i0, r)], [M(*q) for q in rr(w, h, i1, r)]
    return poly(s, A + [A[0], B[0]] + B[::-1], fill=stops, ang=ang, name=name)


TUBE = ((0, "97B4E2"), (.10, "ABC5EB"), (.26, "CBDBF5"), (.42, "E9F1FC"), (.52, "F6FAFF"), (.64, "DCE8F9"), (.80, "B9CFEF"), (1.0, "9BB8E5"))


MOOD = {"a": "CFC3F6", "b": "B4E9EE", "k": .0}                # two tints that play in the glass; k 0 = clear blue glass, 1 = full play


def mood(k=0., a="CFC3F6", b="B4E9EE"):
    MOOD.update(k=k, a=a, b=b)


def play(c, which, f=.5):
    """a glass colour moved toward one of the two tints"""
    return mix(c, MOOD[which], f * MOOD["k"])


def tube(s, M, w, h, t=.14, r=.13, ang=90, name="Glass frame"):
    """a frame of thick glass tube round a face: one soft fade across its width, made of fine bands side by side"""
    n = 9
    for k in range(n):
        q = (k + .5) / n
        for (a, ca), (b, cb) in zip(TUBE, TUBE[1:]):
            if a <= q <= b:
                c = mix(ca, cb, (q - a) / (b - a))
        strip(s, M, w, h, r, t * k / n, t * (k + 1) / n + .002, [(0, play(tint(c, .22), "a", .55), 97), (22, play(shade(c, .05), "b", .5), 97), (45, play(c, "a", .6), 97), (66, play(tint(c, .16), "b", .6), 97), (100, play(shade(c, .07), "a", .5), 97)], ang, name + " band")


def dark_edge(s, pts, lw=2.4, name="Dark inner line"):
    fade_line(s, pts, "3E6CB4", lw, ((0, 30), (35, 92), (70, 80), (100, 20)), ang=90, name=name)


class Case(Glass):
    def maps(self, x, y, z, w, d, h):
        X, Y, Z = x + w, y + d, z + h
        return (lambda a, b, c=0: self.p(x + a, Y - c, z + b)), (lambda a, b, c=0: self.p(X - c, Y - a, z + b)), (lambda a, b, c=0: self.p(x + a, y + b, Z - c))

    def cube(self, x, y, z, w, d, h, col, a=94, lit=.0, name="Glass block"):
        """a small solid of cloudy glass: three toned faces, one short light on its near top edge"""
        X, Y, Z = x + w, y + d, z + h
        F = lambda pts, st, an, nm: poly(self.s, [self.p(*q) for q in pts], fill=st, ang=an, name=name + nm)  # noqa: E731
        F([(x, Y, z), (X, Y, z), (X, Y, Z), (x, Y, Z)], [(0, tint(col, .12), a), (100, shade(col, .20), a)], 90, " left")
        F([(X, Y, z), (X, y, z), (X, y, Z), (X, Y, Z)], [(0, tint(col, .46), a), (100, tint(col, .10), a)], 90, " right")
        F([(x, y, Z), (X, y, Z), (X, Y, Z), (x, Y, Z)], [(0, tint(col, .82), a), (100, tint(col, .46), a)], 60, " top")
        gline(self.s, [self.p(x, Y, Z), self.p(X, Y, Z)], .7, 85, 10, 0, name=name + " light")

    def shell_back(self, x, y, z, w, d, h, name="Case"):
        """what shows through the case: a cloudy body with real darks inside"""
        L_, R_, T_ = self.maps(x, y, z, w, d, h)
        poly(self.s, [L_(0, .05), L_(.05, .02), L_(w, 0), R_(d - .05, .02), R_(d, .05), R_(d, h - .07), T_(w - .07, .0), T_(.05, 0), T_(0, .05), T_(0, d - .07), L_(0, h - .07)], fill=[(0, "BCD0EE"), (100, "93B1DF")], ang=80, name=name + " body")
        poly(self.s, [L_(.05, .05), L_(w, .05), L_(w, h), L_(.05, h)], fill=[(0, "B4CCEF", 88), (45, "93B4E6", 92), (100, "7BA2DD", 95)], ang=80, name=name + " inside left")
        poly(self.s, [R_(0, .05), R_(d - .05, .05), R_(d - .05, h), R_(0, h)], fill=[(0, "D6E3F7", 88), (50, "B9CFEF", 90), (100, "9BBAE8", 92)], ang=80, name=name + " inside right")

    def shell_front(self, x, y, z, w, d, h, t=.115, r=.13, name="Case", sheen=True):
        L_, R_, T_ = self.maps(x, y, z, w, d, h)
        s = self.s
        if MOOD["k"]:
            poly(s, [L_(*q) for q in rr(w, h, t * .7, r)], fill=[(0, MOOD["a"], 46), (30, MOOD["b"], 16), (55, MOOD["b"], 34), (75, MOOD["a"], 12), (100, MOOD["a"], 40)], ang=115, name=name + " left play of light")
            poly(s, [R_(*q) for q in rr(d, h, t * .7, r)], fill=[(0, MOOD["b"], 44), (28, MOOD["a"], 26), (52, MOOD["b"], 40), (78, MOOD["a"], 34), (100, MOOD["b"], 20)], ang=65, name=name + " right play of light")
        poly(s, [L_(*q) for q in rr(w, h, t * .7, r)], fill=[(0, "FFFFFF", 22), (30, "FFFFFF", 3), (75, "FFFFFF", 2), (100, "FFFFFF", 20)], ang=70, name=name + " left pane")
        poly(s, [R_(*q) for q in rr(d, h, t * .7, r)], fill=[(0, "FFFFFF", 34), (35, "FFFFFF", 8), (70, "FFFFFF", 5), (100, "FFFFFF", 26)], ang=110, name=name + " right pane")
        if sheen:
            poly(s, [L_(w * .20, t), L_(w * .33, t), L_(w * .74, h - t), L_(w * .61, h - t)], fill=[(0, "FFFFFF", 26), (60, "FFFFFF", 8), (100, "FFFFFF", 0)], ang=90, name=name + " sheen")
        poly(s, [T_(*q) for q in rr(w, d, .01, r)], fill=[(0, "B9CFEF"), (50, "CFDEF6"), (100, "DDE8F9")], ang=40, name=name + " under the lid")
        fade_line(s, [T_(t, t), T_(t, t, .34)], "86A8DE", 2.0, ((0, 90), (100, 0)), ang=90, name=name + " back upright")
        for q in ((w - t, t), (t, d - t)):
            fade_line(s, [T_(t, t, .06), T_(*q, .06)], "9DB9E4", 1.2, ((0, 80), (100, 30)), name=name + " back rail")
        g = w * .24
        for a, b, k in ((g, g, .19), (w - g - w * .20, g, .20), (g, d - g - d * .20, .20), (w - g - w * .24, d - g - d * .24, .24)):
            self.cube(x + a, y + b, z + h - .20 * w / 1.47, w * k, d * k, .10 * w / 1.47, "A9C4EB", 92, name="Part under the lid")
        poly(s, [T_(*q) for q in rr(w, d, .01, r)], fill=[(0, play("F4F8FE", "a", .4), 62), (40, play("D6E4F8", "b", .7), 38), (70, play("E6EFFB", "a", .7), 32), (100, "FFFFFF", 58)], ang=40, name=name + " lid")
        tube(s, T_, w, d, t, r, 25, name + " lid frame")
        tube(s, R_, d, h, t, r, 100, name + " right frame")
        tube(s, L_, w, h, t, r, 80, name + " left frame")
        # the front upright is one piece: it covers the seam between the two frames
        q = t * .92
        lo, hi = r * .40, h - .012
        n = 8
        for k in range(n):
            f = (k + .5) / n
            for (a, ca), (b, cb) in zip(TUBE, TUBE[1:]):
                if a <= f <= b:
                    c = mix(ca, cb, (f - a) / (b - a))
            side = lambda g, v: (L_(w - q + 2 * q * g, v) if g <= .5 else R_(2 * q * (g - .5), v))  # noqa: E731
            g0, g1 = k / n, (k + 1) / n
            poly(s, [side(g0, lo), side(g1, lo), side(g1, hi), side(g0, hi)], fill=[(0, play(tint(c, .25), "b", .5)), (30, play(tint(c, .1), "a", .6)), (60, play(c, "b", .55)), (100, play(shade(c, .05), "a", .5))], ang=90, name=name + " front upright")
        i = t * 1.03
        dark_edge(s, [L_(i, h - i), L_(i, i)], 15 * t, name + " dark inner line")
        fade_line(s, [L_(i, i), L_(w - i, i)], "3E6CB4", 14 * t, ((0, 88), (60, 60), (100, 25)), name=name + " dark inner line")
        fade_line(s, [R_(i, i), R_(d - i, i)], "4F7DC2", 12 * t, ((0, 70), (60, 45), (100, 10)), name=name + " dark inner line")
        m = t * .5
        for run in ([L_(m, h * .97), L_(m, h * .72)], [L_(w - .004, h * .80), L_(w - .004, h * .44)], [R_(d - m, h * .42), R_(d - m, h * .16)], [T_(w * .30, d - m), T_(w * .74, d - m)], [T_(w - m, d * .20), T_(w - m, d * .50)]):
            fade_line(s, run, "FFFFFF", 14 * t, ((0, 0), (30, 100), (65, 90), (100, 0)), ang=90 if abs(run[0][0] - run[1][0]) < .02 else 0, name=name + " highlight")

    def drawer(self, x, y, z, w, d, h, m=.17, lean=.12, blocks=True, level=0, name="Drawer"):
        """one deep drawer in a case: top with small parts, cloudy blocks at the right, a thick front plate with a sunk lit slot"""
        s, P = self.s, self.p
        Y, X = y + d, x + w
        hd = h * .70
        x0, x1, yf = x + m, X - m, Y - lean
        # floor of dark behind and below, then the top of the drawer
        self.face([(x0, yf, z - h * .22), (X - .1, yf, z - h * .22), (X - .1, yf, z), (x0, yf, z)], fill=[(0, "3A66AE", 74), (55, play("5C8ACB", "b", .55), 66), (100, "4674BC", 66)], ang=0, name=name + " gap")
        self.face([(x0, y + .16, z + hd), (x1, y + .16, z + hd), (x1, yf, z + hd), (x0, yf, z + hd)], fill=[(0, play("9FBEEA", "b", .7), 96), (100, play("D6E4F8", "a", .5), 96)], ang=60, name=name + " top")
        if blocks:
            self.face([(x0, y + .14, z), (X - .12, y + .14, z), (X - .12, Y - .32, z), (X - .32, yf, z), (x0, yf, z)], fill=[(0, "7FA6DF", 90), (100, "A3C1EB", 90)], ang=60, name=name + " shelf")
            self.face([(X - .12, Y - .32, z), (X - .12, y + .14, z), (X - .12, y + .14, z - .035), (X - .12, Y - .32, z - .035)], fill=[(0, "E4EEFB"), (100, "B4CCEE")], ang=0, name=name + " shelf edge")
            c = ("86ADE6", "9BBCEB", "7AA3E0")
            off = (level % 2) * .05
            self.cube(X - m - .42, y + .18, z - .01, .36 - off, .34, hd * .92, c[level % 3], name="Inner block")
            self.cube(X - m - .30, y + .66 + off, z + .03, .26, .30, hd * .86, c[(level + 1) % 3], name="Inner block")
            for a, b, k in ((.10, .42, .20), (.42, .30, .16), (.24, .16, .14)):
                self.cube(x0 + a, yf - b - .1, z + hd, k, .12, h * .09, c[(level + 2) % 3], name="Small part")
        # front plate
        W = x1 - x0
        M = lambda a, b: P(x0 + a, yf, z + b)  # noqa: E731
        B = lambda a, b: P(x0 + a, yf - .10, z + b)  # noqa: E731
        poly(s, [M(W, 0), B(W, 0), B(W, hd), M(W, hd)], fill=[(0, "D3E2F7"), (100, "86ABE2")], ang=90, name=name + " plate side")
        poly(s, [M(0, hd), M(W, hd), B(W, hd), B(0, hd)], fill=[(0, "FFFFFF"), (100, "B9D0F0")], ang=20, name=name + " plate top")
        r = min(.055, hd * .3)
        poly(s, [M(*q) for q in rr(W, hd, 0, r)], fill=[(0, "F1F6FE"), (30, "CADBF5"), (100, "A6C3EC")], ang=80, name=name + " plate rim")
        poly(s, [M(*q) for q in rr(W, hd, hd * .10, r)], fill=[(0, "B4CEF3"), (55, "93B7EB"), (100, "7FA7E2")], ang=80, name=name + " plate")
        a0, a1, b0, b1 = W * .08, W * .93, hd * .26, hd * .74
        S = lambda a, b: M(a0 + a, b0 + b)  # noqa: E731
        poly(s, [S(*q) for q in rr(a1 - a0, b1 - b0, 0, (b1 - b0) * .45)], fill=[(0, "3D6DB8"), (100, "6C98DA")], ang=80, name=name + " slot")
        bw, bh = (a1 - a0) * .60, (b1 - b0) * .44
        dr = min(bh * .42, (a1 - a0) * .026)
        poly(s, [S((a1 - a0) * .07 + a, (b1 - b0) * .28 + b) for a, b in rr(bw, bh, 0, bh * .5)], fill=[(0, "FFFFFF"), (70, "F1F7FF"), (100, "BFDCFF")], ang=30, name=name + " light bar")
        multi(s, [[S((a1 - a0) * q + dr * math.cos(math.radians(t)), (b1 - b0) * .5 + dr * math.sin(math.radians(t))) for t in range(0, 360, 36)] for q in (.76, .84, .92)], fill="EAF3FF", name=name + " dots")

    def screen(self, X, a, b, z, h, bars=(.14, .22, .32, .26, .40)):
        """a small dark screen on the right wall, from a (near) to b (far), with one lit bar"""
        w = a - b
        M = lambda u, v, c=0: self.p(X + .05 - c, a - u, z + v)  # noqa: E731
        poly(self.s, [M(0, 0, .05), M(w, 0, .05), M(w, 0), M(w, h), M(w, h, .05), M(0, h, .05)], fill="5C8CD4", name="Screen side")
        poly(self.s, [M(*q) for q in rr(w, h, 0, .05)], fill=[(0, "BFD5F4"), (100, "7FA6DF")], ang=60, name="Screen rim")
        poly(self.s, [M(*q) for q in rr(w, h, .022, .05)], fill=[(0, "2C4F7C"), (100, "10294A")], ang=60, name="Screen")
        n = len(bars)
        st = w * .74 / n
        k = h * .62 / max(bars)
        for i, v in enumerate(bars):
            u = w * .14 + i * st
            poly(self.s, [M(u, h * .18), M(u + st * .58, h * .18), M(u + st * .58, h * .18 + v * k), M(u, h * .18 + v * k)], fill="8FC1FF" if i == n - 1 else "FFFFFF", name="Screen bar")

    def step(self, cx, cy, z, r, h, k=0, name="Plinth step"):
        """one round step, shaded from mid blue to light and back, with thin blue rims"""
        A, B = 1.2247 * r * self.u, .7071 * r * self.u
        X, Y = self.p(cx, cy, z)
        H = h * self.u
        low = [(X + A * math.cos(math.radians(t)), Y + B * math.sin(math.radians(t))) for t in range(0, 181, 4)]
        c, l = ("7FA3DC", "D3E1F6") if k % 2 else ("6C93D3", "C2D5F1")
        c, l = play(c, "a", .55), play(l, "b", .6)
        poly(self.s, low + [(p, q - H) for p, q in reversed(low)],
             fill=[(0, c), (10, l), (20, c), (34, shade(c, .12)), (46, l), (56, tint(c, .15)), (70, shade(c, .16)), (84, c), (92, l), (100, c)], ang=0, name=name + " wall")
        oval(self.s, X - A, Y - H - B, 2 * A, 2 * B, fill=[(0, play("DCE8F9", "a", .5)), (32, play("A5C0EA", "a", .6)), (60, play("86AAE0", "b", .4)), (100, play("C4D7F3", "a", .7))], ang=25, line="7EA1D8", lw=.75, name=name + " top")
        i = .965
        oval(self.s, X - A * i, Y - H - B * i, 2 * A * i, 2 * B * i, line="EAF2FD", lw=.75, line_alpha=70, name=name + " inner light")
        fade_line(self.s, low, "5279BC", .9, ((0, 90), (50, 45), (100, 90)), name=name + " foot line")
        return X, Y - H, A, B


def round_plinth(s, I, cx, cy, r=1.45, n=4, h=.12):
    """the page wash to the right, a tight dark line under the foot, the steps, and a few short hot spots"""
    soft(oval(s, cx - 1.3, cy - .62, 8.8, 2.35, fill="5C8AD3", alpha=52, name="Wide shade"), 70)
    soft(oval(s, cx - r * 1.26, cy - r * .62, r * 2.60, r * 1.50, fill="2F5CA6", alpha=58, name="Contact shade"), 13)
    z = -.05
    for k in range(n):
        q = I.step(0, 0, z, r - k * .15, h, k)
        z += h
        for t in ((172, 24) if k == 0 else (14,) if k == 2 else ()):
            spark(s, q[0] + q[2] * math.cos(math.radians(t)), q[1] + q[3] * math.sin(math.radians(t)), .26 - .04 * k, 100)
    return z


# ---- circuit lines ------------------------------------------------------------------------------------------

def fan(s, cx, cy, keep, seed=1, name="Circuit lines"):
    """Lines that leave the plinth on both sides and run to the edges of the page, turning only in the page's slanted directions.
    keep: the box of the words. Returns the runs, so the small marks can be set clear of them."""
    r = random.Random(seed)
    D = {"ur": -30, "ul": 210, "dl": 150, "dr": 30, "u": 270, "d": 90, "l": 180, "r": 0}
    kx = keep[2] + .22
    top = keep[1] - .30
    runs = []

    def go(x, y, *steps):
        run = [(x, y)]
        for d, m in steps:
            a = math.radians(D[d])
            x, y = x + m * math.cos(a), y + m * math.sin(a)
            run.append((x, y))
            if x < -.1 or x > 13.45 or y < -.1 or y > 7.6:
                break
        return run
    for k in range(7):                                 # up and to the left, round the words and off at the top
        x, y = cx - 1.55 + .05 * k, cy - .60 - .14 * k
        m = max(.3, (x - kx - .13 * (k % 7)) / .866)
        run = go(x, y, ("ul", m))
        px, py = run[-1]
        tgt = top + .5 * (kx - 5.0) * 0 - .16 * k + .62
        up = max(.25, py - tgt)
        run = go(x, y, ("ul", m), ("u", up), ("ul", 8)) if k not in (2, 5) else go(x, y, ("ul", m), ("u", up * .55))
        runs.append(run)
    for k in range(4):                                 # short ones that stay close to the plinth
        x, y = cx - 1.62 - .02 * k, cy - .28 - .13 * k
        runs.append(go(x, y, ("ul", .45 + .22 * (k % 3)), ("l", .35), ("ul", .3 + .2 * k)))
    for k in range(7):                                 # down and to the left, under the words
        x, y = cx - 1.60 + .12 * k, cy + .28 + .115 * k
        a = .35 + .16 * (k % 3)
        flat = (3.9, 1.5, 2.9, .9, 2.0, .6, 1.2)[k] + r.uniform(-.12, .12)
        runs.append(go(x, y, ("dl", a), ("l", flat), ("dl", 9)) if k != 3 else go(x, y, ("dl", a), ("l", flat)))
    for k in range(7):                                 # up and to the right
        x, y = cx + 1.50 - .05 * k, cy - .55 - .14 * k
        a = .9 + .22 * ((k * 2) % 5)
        runs.append(go(x, y, ("ur", a), ("u", .28 + .12 * (k % 3)), ("ur", 6)) if k not in (1, 4) else go(x, y, ("ur", a + .5), ("r", 5)) if k == 1 else go(x, y, ("ur", a), ("u", .5)))
    for k in range(6):                                 # down and to the right
        x, y = cx + 1.62 - .13 * k, cy + .30 + .11 * k
        a = .5 + .2 * ((k * 2) % 4)
        runs.append(go(x, y, ("dr", a), ("r", .5 + .3 * (k % 3)), ("dr", 5)) if k != 2 else go(x, y, ("dr", a + .3), ("r", 5)))
    nodes = [(1.50, keep[3] + .30), (2.33, keep[3] + .62), (2.96, keep[3] + .58)]
    for i, (x, y) in enumerate(nodes):
        runs.append(go(x, y, ("d", .12 + .34 * i), ("dl", 8)))
    clean = []
    for run in runs:                                   # no line may enter the box of the words
        out = [run[0]]
        for a, b in zip(run, run[1:]):
            hit = next((i for i in range(1, 61) if keep[0] < a[0] + (b[0] - a[0]) * i / 60 < keep[2] and keep[1] < a[1] + (b[1] - a[1]) * i / 60 < keep[3]), None)
            if hit:
                i = max(0, hit - 2)
                out.append((a[0] + (b[0] - a[0]) * i / 60, a[1] + (b[1] - a[1]) * i / 60))
                break
            out.append(b)
        clean.append(out)
    tips = []
    for q in clean:
        for _ in range(4):
            x, y = q[-1]
            if not (.15 < x < 13.2 and .15 < y < 7.0) or all(math.dist((x, y), e) > .26 for e in tips):
                break
            a, b = q[-2], q[-1]
            m = math.dist(a, b)
            if m < .45:
                q.pop() if len(q) > 2 else None
                break
            q[-1] = (b[0] + (a[0] - b[0]) * .34 / m, b[1] + (a[1] - b[1]) * .34 / m)
        tips.append(q[-1])
    for j, (col, al, lw) in enumerate((("FFFFFF", 86, .9), ("EAF3FF", 58, .75), ("5C8CD8", 60, .75))):
        g = [q for i, q in enumerate(clean) if i % 3 == j]
        multi(s, g, close=False, line=col, lw=lw, line_alpha=al, name=name)
    ends = []
    for q in clean:
        x, y = q[-1]
        if .15 < x < 13.2 and .15 < y < 7.0 and all(math.dist((x, y), e) > .24 for e in ends + nodes):
            ends.append((x, y))
    if ends:
        multi(s, [arc(x, y, .035, 0, 330, 11) for x, y in ends], fill="FFFFFF", alpha=92, name="Line ends")
    for x, y in nodes:
        spark(s, x, y, .17, 80, "Node light")
        oval(s, x - .085, y - .085, .17, .17, line="FFFFFF", lw=1.0, line_alpha=85, name="Node ring")
        oval(s, x - .042, y - .042, .084, .084, fill="FFFFFF", name="Node")
    return clean, nodes + ends


def free(runs, dots, x0, y0, x1, y1, pad=.09):
    """is this box clear of every line and node?"""
    if any(x0 - pad < x < x1 + pad and y0 - pad < y < y1 + pad for x, y in dots):
        return False
    for run in runs:
        for a, b in zip(run, run[1:]):
            n = max(2, int(math.dist(a, b) / .04))
            if any(x0 - pad < a[0] + (b[0] - a[0]) * i / n < x1 + pad and y0 - pad < a[1] + (b[1] - a[1]) * i / n < y1 + pad for i in range(n + 1)):
                return False
    return True


def small_marks(s, runs, dots, keep, seed=1):
    """bars and chevrons that stand only where no line runs"""
    r = random.Random(seed + 7)
    taken = []
    jobs = [("bars", 2.6, 4.7, 5.3, 6.9, .5, 10), ("bars", 2.4, 5.0, 5.8, 7.0, .5, 7), ("bars", 11.4, 12.7, 3.6, 5.6, -.5, 7), ("chev", 11.3, 12.6, 5.4, 6.7, .5, 3), ("chev", 5.9, 6.9, .9, 2.4, -.5, 3), ("bars", 11.2, 12.7, .5, 2.4, -.5, 6)]
    for kind, xa, xb, ya, yb, sl, n in jobs:
        w = n * .052 if kind == "bars" else n * .13
        for _ in range(160):
            x, y = r.uniform(xa, xb), r.uniform(ya, yb)
            box = (x - .02, y - .26 + min(0, w * sl), x + w + .02, y + .08 + max(0, w * sl))
            if keep[0] < box[2] and box[0] < keep[2] and keep[1] < box[3] and box[1] < keep[3]:
                continue
            if any(box[0] < q[2] + .3 and q[0] < box[2] + .3 and box[1] < q[3] + .2 and q[1] < box[3] + .2 for q in taken) or not free(runs, dots, *box):
                continue
            taken.append(box)
            if kind == "bars":
                mini_bars(s, x, y, [r.uniform(.07, .22) for _ in range(n)], slope=sl)
            else:
                chevrons(s, x, y, n, .11, sl)
            break


# ---- the square plinth, the leaning ring and the plates -------------------------------------------------------

def square_plinth(s, I, cx, cy):
    """a thick clear slab with cut ends that catch the dark, and a block of two layers on it, with a blue glow round its foot"""
    a, h, e = 2.56, .36, .165
    A = a / 2
    soft(poly(s, [I.p(-A - .10, A + .32, -h), I.p(A + .34, A + .32, -h), I.p(A + .34, -A - .10, -h), I.p(-A, -A, -h)], fill="7E97CC", alpha=62, name="Contact shade"), 13)
    soft(oval(s, cx - 2.75, cy - .25, 5.5, 1.9, fill="8FA6D6", alpha=44, name="Wide shade"), 42)
    F = lambda pts, st, an, nm: poly(s, [I.p(*q) for q in pts], fill=st, ang=an, name="Clear slab " + nm)  # noqa: E731
    F([(-A, -A, 0), (A, -A, 0), (A, A, 0), (-A, A, 0)], [(0, "DCE6F7", 94), (50, "E9EFFB", 90), (100, "D3DFF4", 94)], 60, "top")
    F([(-A, A, -h), (A, A, -h), (A, A, 0), (-A, A, 0)], [(0, "E3EBF8", 96), (45, "C6D4EF", 96), (100, "AFC2E6", 96)], 60, "left wall")
    F([(A, A, -h), (A, -A, -h), (A, -A, 0), (A, A, 0)], [(0, "EDF2FB", 96), (50, "CEDAF2", 96), (100, "B9CAEA", 96)], 110, "right wall")
    for q0, q1, c in ((-A, -A + e, ("8BA4D3", "B7C8E8")), (A - e, A, ("A3B8DF", "C6D4EE"))):
        F([(q0, A, -h), (q1, A, -h), (q1, A, 0), (q0, A, 0)], [(0, c[1]), (100, c[0])], 90, "cut end")
    for q0, q1, c in ((A, A - e, ("B4C5E6", "D6E1F4")), (-A + e, -A, ("93ABD8", "BECEEA"))):
        F([(A, q0, -h), (A, q1, -h), (A, q1, 0), (A, q0, 0)], [(0, c[1]), (100, c[0])], 90, "cut end")
    fade_line(s, [I.p(-A, A, 0), I.p(A, A, 0)], "FFFFFF", 1.0, ((0, 10), (50, 85), (100, 100)), name="Slab light")
    fade_line(s, [I.p(A, A, 0), I.p(A, -A, 0)], "FFFFFF", 1.0, ((0, 100), (50, 60), (100, 0)), name="Slab light")
    for q in ((-A + e, A), (A - e, A), (A, A - e), (A, -A + e)):
        fade_line(s, [I.p(*q, -h), I.p(*q, 0)], "FFFFFF", .8, ((0, 90), (100, 30)), ang=90, name="Slab cut line")
    b = .82
    soft(poly(s, [I.p(-b - .12, b + .20, 0), I.p(b + .20, b + .20, 0), I.p(b + .20, -b - .12, 0), I.p(-b, -b, 0)], fill=LIT, alpha=58, name="Blue glow"), 10)
    I2 = lambda z0, z1, L_, R_, T_: (  # noqa: E731
        poly(s, [I.p(-b, b, z0), I.p(b, b, z0), I.p(b, b, z1), I.p(-b, b, z1)], fill=L_, ang=60, name="Block left"),
        poly(s, [I.p(b, b, z0), I.p(b, -b, z0), I.p(b, -b, z1), I.p(b, b, z1)], fill=R_, ang=110, name="Block right"),
        poly(s, [I.p(-b, -b, z1), I.p(b, -b, z1), I.p(b, b, z1), I.p(-b, b, z1)], fill=T_, ang=70, name="Block top"))
    I2(0, .235, [(0, "3D8BEA"), (100, "1F66C4")], [(0, "5BA1F2"), (100, "2F7FD6")], [(0, "2F7FD6"), (100, "5BA1F2")])
    I2(.235, .385, [(0, "8CBEF6"), (100, "6CA9F0")], [(0, "B5D6FA"), (100, "86B9F4")], [(0, "5A9CEC"), (45, "86B9F4"), (100, "C2DDFB")])
    k = b - .20
    poly(s, [I.p(-k, -k, .385), I.p(k, -k, .385), I.p(k, k, .385), I.p(-k, k, .385)], fill=[(0, "2F7FD6", 78), (60, "5BA1F2", 60), (100, "86B9F4", 40)], ang=70, name="Block inner square")
    fade_line(s, [I.p(-b, b, .385), I.p(b, b, .385), I.p(b, -b, .385)], "FFFFFF", .9, ((0, 20), (50, 90), (100, 20)), name="Block light")
    return .385


def lean_ring(s, cx, cy, parts, a=1.20, b=1.04, a0=.47, b0=.37, drop=(.03, .235), turn=-10, start=200, gap=.045, name="Ring"):
    """A share ring that faces the reader and leans back. parts: (share, colour). Its wall shows at the foot and inside the hole."""
    c, q = math.cos(math.radians(turn)), math.sin(math.radians(turn))
    hx, hy = .03, .02                                  # the hole sits a little to the lower right

    def E(t, ra, rb, dx=0, dy=0):
        x, y = ra * math.cos(math.radians(t)), rb * math.sin(math.radians(t))
        return cx + dx + x * c - y * q, cy + dy + x * q + y * c
    O = lambda t, k=0: E(t, a, b, drop[0] * k, drop[1] * k)  # noqa: E731
    N = lambda t, k=0: E(t, a0, b0, hx + drop[0] * k, hy + drop[1] * k)  # noqa: E731
    tot = sum(p[0] for p in parts)
    items, t = [], start
    for sh, col in parts:
        t1 = t + 360 * sh / tot
        items.append((t, t1, col))
        t = t1
    soft(oval(s, cx - a * .70, cy + b * .92, a * 1.5, .34, fill="1D5FB4", alpha=55, name="Shade under the ring"), 8)
    lower = lambda m: math.sin(math.radians(m + turn))  # noqa: E731
    soft(oval(s, cx + hx - .64, cy + hy - .40, 1.28, 1.08, fill="FFFFFF", alpha=100, name="Glow in the hole"), 7)
    soft(oval(s, cx + hx - .56, cy + hy - .30, 1.12, .90, fill="FFFFFF", alpha=100, name="Glow in the hole"), 5)
    base = [v for v in (i * 3 for i in range(121)) if lower(v) > -.02]
    lo = min(base, key=lambda v: O(v)[0] * -1)
    order = sorted(base, key=lambda v: (v - lo) % 360)
    poly(s, [O(v) for v in order] + [O(v, 1) for v in reversed(order)], fill=[(0, shade(parts[0][1], .05)), (100, "9AA8BB")], ang=180, name=name + " wall under the pieces")
    up = [v for v in (i * 3 for i in range(121)) if lower(v) < .05]
    lo = min(up, key=lambda v: N(v)[0])
    up = sorted(up, key=lambda v: (v - lo) % 360)
    poly(s, [N(v) for v in up] + [N(v, 1) for v in reversed(up)], fill="8494AB", name=name + " inner wall under the pieces")
    full = [i * 6 for i in range(61)]
    poly(s, [E(v, a - .02, b - .02) for v in full] + [N(v) for v in reversed(full)], fill="8EA3BF", name=name + " seam tone")
    for t0, t1, col in sorted(items, key=lambda i: lower((i[0] + i[1]) / 2)):
        go = gap / a * 57.3 / 2
        gi = gap / a0 * 57.3 / 2 * .8
        To = [t0 + go + (t1 - t0 - 2 * go) * i / 40 for i in range(41)]
        Ti = [t0 + gi + (t1 - t0 - 2 * gi) * i / 40 for i in range(41)]
        inn = [v for v in Ti if lower(v) < .05]
        if len(inn) > 1:
            poly(s, [N(v) for v in inn] + [N(v, 1) for v in reversed(inn)], fill=[(0, shade(col, .24)), (100, tint(col, .12))], ang=90, name=name + " inner wall")
        for to, ti, left in ((To[0], Ti[0], True), (To[-1], Ti[-1], False)):
            d = O(to), N(ti)
            faces_down = (d[0][0] - d[1][0]) * (1 if left else -1) * -1
            if faces_down > .02:
                poly(s, [O(to), N(ti), N(ti, 1), O(to, 1)], fill=[(0, tint(col, .30)), (100, shade(col, .10))], ang=90, name=name + " cut")
        run = [v for v in [t0 + (t1 - t0) * i / 40 for i in range(41)] if lower(v) > -.02]
        if len(run) > 1:
            poly(s, [O(v) for v in run] + [O(v, 1) for v in reversed(run)], fill=[(0, tint(col, .42)), (45, col), (100, shade(col, .20))], ang=20, name=name + " wall")
        poly(s, [O(v) for v in To] + [N(v) for v in reversed(Ti)], fill=[(0, tint(col, .30)), (50, tint(col, .06)), (100, shade(col, .08))], ang=60, name=name + " face")
        fade_line(s, [E(v, a - .035, b - .035) for v in To[1:-1]], tint(col, .62), 1.6, ((0, 85), (50, 30), (100, 70)), name=name + " edge light")
        mid = [E(v, (a + a0) / 2, (b + b0) / 2, hx / 2, hy / 2) for v in To[6:-6]]
        if len(mid) > 4:
            soft(poly(s, mid, close=False, line="FFFFFF", lw=9, line_alpha=22, name=name + " sheen"), 5)


def label_plate(s, cx, cy, w, h, slope, col, alpha=88, name="Label plate"):
    """a small rounded plate of cloudy glass that floats: slope in degrees, down to the right"""
    k = math.tan(math.radians(slope))
    P = lambda dx, dy: [(cx - w / 2 + a + dx, cy - h / 2 + (h - b) + (a - w / 2) * k + dy) for a, b in rr(w, h, 0, h * .46, 8)]  # noqa: E731
    soft(poly(s, P(.03, .10), fill="6F8CC2", alpha=30, name=name + " shade"), 6)
    poly(s, P(.022, .040), fill=[(0, shade(col, .18)), (100, shade(col, .05))], ang=20, alpha=None, name=name + " edge")
    poly(s, P(0, 0), fill=[(0, tint(col, .30), alpha), (55, col, alpha), (100, tint(col, .22), alpha)], ang=30, name=name)
    fade_line(s, P(0, 0), "FFFFFF", .8, ((0, 90), (40, 20), (70, 10), (100, 80)), ang=60, name=name + " light", close=True)
