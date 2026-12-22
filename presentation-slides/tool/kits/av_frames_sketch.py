"""An architect's sketch in thin lines and pale washes: a curved deck in fine strips, sharp upright planes, and one accent line."""
from av_frames import *
from fx_kit import band, bez, mix, multi, poly, shade, soft, tint
from av_frames_ribbon import even, spline

LINE = "6B7580"
WASH = "7F96A8"
DARK = "3F5566"


def px(*P):
    """picture points (1400 wide) to inches"""
    return [(x / 105, y / 105) for x, y in P]


def at(P, q):
    i = min(len(P) - 1, max(0, round(q * (len(P) - 1))))
    return P[i]


def hair(s, runs, al=55, lw=.5, col=LINE, name="Construction lines"):
    multi(s, runs, close=False, line=col, lw=lw, line_alpha=al, name=name)


def over(a, b, f=.06, g=None):
    """a line that runs a little past both ends, as a hand draws it"""
    g = f if g is None else g
    return [(a[0] - (b[0] - a[0]) * f, a[1] - (b[1] - a[1]) * f), (b[0] + (b[0] - a[0]) * g, b[1] + (b[1] - a[1]) * g)]


def wash(s, pts, stops, ang=90, name="Pale plane", line_al=0, lw=.6):
    kw = dict(line=LINE, lw=lw, line_alpha=line_al) if line_al else {}
    return poly(s, pts, fill=stops, ang=ang, name=name, **kw)


def inside(tri, n, seed=1, tilt=0.0):
    """n upright lines that stay inside a three or four sided outline"""
    xs = [p[0] for p in tri]
    out = []
    r = random.Random(seed)
    for i in range(n):
        x = min(xs) + (max(xs) - min(xs)) * (i + .5 + r.uniform(-.25, .25)) / n
        ys = []
        for a, b in zip(tri, tri[1:] + tri[:1]):
            if (a[0] - x) * (b[0] - x) < 0:
                ys.append(a[1] + (b[1] - a[1]) * (x - a[0]) / (b[0] - a[0]))
        if len(ys) >= 2:
            out.append([(x, min(ys)), (x + tilt, max(ys))])
    return out


TOP = px((552, 768), (580, 716), (620, 664), (690, 604), (795, 552), (905, 508), (1040, 440), (1190, 358), (1300, 290), (1402, 226))
LOW = px((688, 768), (694, 720), (716, 676), (764, 630), (850, 580), (950, 541), (1040, 508), (1150, 455), (1260, 394), (1402, 304))
SKIRT = px((412, 768), (440, 730), (482, 690), (560, 646), (690, 598), (795, 556), (860, 530), (905, 508))


def edged(s, P, accent, lw=2.2, side=1, name="Accent line"):
    """the accent line with a thin dark line along one side, as a pen leaves it"""
    d = (lw / 2 + .35) / 72 * side
    N = []
    for i, (x, y) in enumerate(P):
        a, b = P[max(0, i - 1)], P[min(len(P) - 1, i + 1)]
        m = math.dist(a, b) or 1
        N.append((x - (b[1] - a[1]) / m * d, y + (b[0] - a[0]) / m * d))
    poly(s, P, close=False, line=accent, lw=lw, name=name)
    poly(s, N, close=False, line=shade(accent, .72), lw=.8, line_alpha=85, name=name + " dark side")


# how light the deck is, from the accent edge to the lower edge: the shade lies under the line in the bend and turns to the lower edge
TONE = [(552, (247, 247, 248, 248, 248)), (600, (238, 240, 243, 245, 247)), (640, (200, 210, 222, 234, 245)), (690, (138, 160, 196, 217, 236)),
        (740, (120, 134, 168, 206, 230)), (790, (122, 140, 182, 208, 226)), (850, (160, 160, 176, 188, 176)), (930, (222, 218, 206, 172, 140)),
        (1080, (217, 216, 208, 190, 156)), (1230, (182, 180, 192, 198, 192)), (1402, (214, 215, 224, 227, 224))]


def deck_tone(x, f):
    x = max(552, min(1402, x))
    k = max(i for i in range(len(TONE) - 1) if TONE[i][0] <= x)
    (xa, A), (xb, B) = TONE[k], TONE[k + 1]
    g = (x - xa) / (xb - xa)
    m = min(3, int(f * 4))
    h = f * 4 - m
    v = lambda R: R[m] + (R[m + 1] - R[m]) * h  # noqa: E731
    return v(A) + (v(B) - v(A)) * g


def grey(v):
    """a cool grey of one lightness"""
    d = (255 - v) * .035
    return "%02X%02X%02X" % tuple(max(0, min(255, round(c))) for c in (v - d * 1.4, v + d * .3, v + d * 1.6))


def deck(s, accent):
    """the curved deck: a pale outer skirt, a shaded body in fine strips, and the accent line on its upper edge"""
    T, B, K = even(spline(TOP), 200), even(spline(LOW), 200), even(spline(SKIRT), 90)
    Tk = [p for p in T if p[0] <= K[-1][0] + .02]
    wash(s, K + Tk[::-1], [(0, "C9D0D6", 40), (60, "E3E7EA", 34), (100, "F2F4F5", 20)], 20, "Deck skirt")
    for f, al in ((.25, 30), (.5, 42), (.75, 30)):
        hair(s, [[(at(K, q)[0] + (at(Tk, q)[0] - at(K, q)[0]) * f, at(K, q)[1] + (at(Tk, q)[1] - at(K, q)[1]) * f) for q in [i / 40 for i in range(41)]]], al, .45, accent if f == .75 else LINE, "Deck skirt line")
    hair(s, [K], 70, .7, name="Deck skirt edge")
    F = lambda q, f: (at(T, q)[0] + (at(B, q)[0] - at(T, q)[0]) * f, at(T, q)[1] + (at(B, q)[1] - at(T, q)[1]) * f)  # noqa: E731
    n = 9
    for i in range(n):                                     # the body: long strips that follow the curve, each one with one long fade
        f0, f1 = i / n, min(1, (i + 1) / n + .02)
        a, b = [F(k / 100, f0) for k in range(101)], [F(k / 100, f1) for k in range(101)]
        x0, x1 = min(p[0] for p in a + b), max(p[0] for p in a + b)
        P = [0] + [round((x / 105 - x0) / (x1 - x0) * 100, 1) for x in (640, 690, 740, 790, 850, 930, 1080, 1230) if x / 105 > x0 + .12] + [100]
        poly(s, a + b[::-1], fill=[(g, grey(deck_tone((x0 + (x1 - x0) * g / 100) * 105, (i + .5) / n))) for g in P], ang=0, name=f"Deck strip {i + 1}")
    r = random.Random(5)
    q = .16
    while q < .92:                                         # quiet cross plates, a little darker or lighter than their neighbours
        w = r.uniform(.016, .034)
        poly(s, [F(q, 0), F(q + w, 0), F(q + w, 1), F(q, 1)], fill="FFFFFF" if r.random() < .5 else "3E4A54", alpha=r.choice((4, 6, 9)) if q < .55 else 4, name="Deck plate")
        q += w * r.uniform(1.0, 1.8)
    hair(s, [[at(T, q), at(B, q)] for q in [i / 30 for i in range(1, 30)]], 13, .4, name="Deck ribs")
    for f, al in ((.22, 9), (.45, 12), (.70, 14)):
        hair(s, [[F(k / 60, f) for k in range(61)]], al, .45, name="Deck line")
    hair(s, [B], 88, .9, "4A545E", name="Deck lower edge")
    # the accent line: a dark hair under it, thicker in the middle of the run
    L_, R_, _ = band(T, .030, .030)
    edged(s, T, accent, 2.2, name="Accent line")
    hair(s, [[(x - .015, y - .05 - .10 * math.sin(math.pi * i / len(T))) for i, (x, y) in enumerate(T) if .28 < i / len(T) < .82]], 60, .6, accent, "Accent hair")


def far_lines(s):
    """faint lines that lead into the drawing from the left"""
    hair(s, [spline(px((258, 764), (330, 700), (420, 652), (560, 612), (700, 584), (840, 548)))], 45, .55, name="Far curve")
    hair(s, [spline(px((312, 706), (340, 650), (420, 610), (530, 597), (640, 606)))], 30, .5, name="Far curve")
    hair(s, [px((585, 530), (720, 441)), px((716, 566), (716, 488)), px((806, 545), (812, 340))], 24, .5, name="Far lines")
    hair(s, [px((800, 341), (948, 334)), px((812, 106), (1010, 182)), px((965, 160), (965, 330))], 26, .5, name="Far lines")


def peaks(s, accent):
    """sharp upright planes behind and under the deck"""
    A = px((1072, 87), (1072, 448), (786, 566))                          # tall left sail
    B = px((1280, 25), (1402, 168), (1402, 236), (1190, 350), (1040, 432))   # tall right sail
    C = px((1190, 183), (1203, 384), (1120, 420), (1046, 440))           # the dark sail: its base runs behind the deck
    wash(s, A, [(0, "EEF1F3", 40), (50, "DFE5E9", 50), (100, "F6F7F8", 14)], 110, "Left sail")
    wash(s, px((1072, 87), (1072, 448), (962, 494), (966, 290)), [(0, WASH, 4), (60, WASH, 20), (100, WASH, 8)], 90, "Left sail shade")
    hair(s, inside(A, 11, 3), 34, .45, name="Left sail lines")
    hair(s, [over(A[2], A[0], .05, .02), over((A[2][0] + .28, A[2][1] - .18), (A[0][0] + .02, A[0][1] + .5), .0, .06), [(A[0][0], A[0][1]), (A[0][0], 7.2)]], 78, .7, name="Left sail edge")
    hair(s, [over(px((880, 350))[0], px((1070, 150))[0], .1), over(px((850, 420))[0], px((1072, 205))[0], .08), over(px((905, 300))[0], px((1062, 118))[0], .12)], 40, .5, name="Left sail echo")
    wash(s, B, [(0, "F6F7F8", 30), (55, "DDE4E9", 60), (100, "C6D1D9", 50)], 60, "Right sail")
    hair(s, [over(px((1066, 392))[0], B[0], .30, .02), over(B[0], px((1402, 168))[0], .02, .0), px((1191, -4), (1196, 100)), over(px((1080, 200))[0], px((1262, 60))[0], .12)], 70, .65, name="Right sail edge")
    hair(s, [px((1190, 183), (1402, 330 + 34 * k)) for k in range(6)] + [px((1236 + 26 * k, 82 + 24 * k), (1236 + 26 * k, 338 - 15 * k)) for k in range(6)], 34, .45, name="Right sail lines")
    hair(s, [over(px((1075, 205))[0], px((1290, 120))[0], .1, .5), over(px((1120, 300))[0], px((1330, 170))[0], .2)], 34, .45, name="Right sail cross lines")
    # box of glass between the sails
    X = px((936, 356), (1072, 246), (1072, 430), (925, 500))
    wash(s, X, [(0, "B4C4CF", 36), (50, "C9D5DD", 26), (100, "9DB2C0", 44)], 70, "Glass box")
    for x0, x1, al in ((952, 974, 46), (986, 1002, 30), (1018, 1046, 38)):
        y = lambda x: 356 - (x - 936) * .81  # noqa: E731
        wash(s, px((x0, y(x0) + 40), (x1, y(x1) + 40), (x1, 470 - (x1 - 936) * .3), (x0, 490 - (x0 - 936) * .3)), [(0, WASH, al * .4), (100, WASH, al)], 90, "Glass box strip")
    hair(s, [X + X[:1]], 66, .65, name="Glass box edge")
    hair(s, inside(X, 7, 8) + [px((930, 430), (1072, 336)), px((936, 356), (1072, 410)), px((926, 486), (1072, 300))], 48, .5, name="Glass box lines")
    # dark sail with panels
    wash(s, C, [(0, "E3EAEE", 34), (45, "CBD6DD", 44), (100, "B4C3CD", 52)], 90, "Small sail")
    for a, b, al in (((1168, 217, 1192, 214, 1198, 300, 1131, 306), "9FB3C0", 26), ((1131, 306, 1198, 300, 1201, 352, 1102, 370), "8FA6B5", 22)):
        wash(s, px(*[(a[i], a[i + 1]) for i in range(0, len(a), 2)]), [(0, b, al * .4), (100, b, al)], 60, "Small sail panel")
    wash(s, px((1087, 366), (1118, 392), (1124, 420), (1046, 440)), [(0, "6F8A9C", 26), (100, "4F6B7E", 62)], 110, "Small sail dark corner")
    hair(s, inside(C, 8, 4) + [px((1102, 334), (1196, 286)), px((1126, 292), (1194, 240)), px((1150, 250), (1193, 214)), px((1087, 366), (1204, 410))], 52, .5, "4B6070", name="Dark sail lines")


def under(s, accent):
    """the glass columns below the deck"""
    B = even(spline(LOW), 200)
    y_at = lambda x: min(B, key=lambda p: abs(p[0] - x / 105))[1]  # noqa: E731
    cols = [(958, 1004, 34), (1004, 1040, 50), (1040, 1072, 26), (1072, 1100, 40), (1100, 1132, 22), (1132, 1163, 34), (1163, 1206, 16)]
    for x0, x1, al in cols:
        foot = 7.32 if x0 < 1163 else 6.9
        wash(s, [(x0 / 105, y_at(x0)), (x1 / 105, y_at(x1)), (x1 / 105 + .03, foot), (x0 / 105 - .02, foot)], [(0, "8FA6B5", al * 1.5), (45, "B5C5D0", al), (100, "DCE4E9", al * .55)], 90, "Glass column")
    hair(s, [[(x / 105, y_at(x) - .02), (x / 105 + .02, 7.32)] for x in (958, 1004, 1040, 1072, 1100, 1132, 1163)], 52, .5, name="Column lines")
    # dark wedge that hangs under the deck
    wash(s, px((1015, 517), (1066, 487), (1206, 434), (1206, 480), (1158, 503)), [(0, "1E303C", 90), (45, "48626F", 66), (100, "8FA3B0", 44)], 0, "Wedge ground")
    wash(s, px((1015, 517), (1066, 487), (1104, 476), (1096, 509)), [(0, "14232D", 98), (50, "2B4250", 94), (100, "526C7C", 82)], 0, "Wedge pane")
    wash(s, px((1062, 489), (1206, 434), (1206, 452), (1088, 494)), [(0, "30495A", 90), (45, "647E8E", 76), (100, "A5B6C1", 46)], 0, "Wedge pane")
    wash(s, px((1084, 495), (1160, 478), (1158, 503), (1072, 511)), [(0, "243945", 88), (60, "506A7A", 80), (100, "7A93A2", 66)], 0, "Wedge pane")
    wash(s, px((1158, 466), (1206, 448), (1206, 480), (1158, 503)), [(0, "708998", 66), (100, "BAC7D0", 36)], 0, "Wedge pane")
    hair(s, [px((1019, 516), (1158, 503), (1206, 480)), px((1060, 496), (1206, 452)), px((1084, 495), (1206, 466))], 62, .55, "3D5465", name="Wedge lines")
    hair(s, [px((x, y0), (x, 512)) for x, y0 in ((1040, 505), (1072, 487), (1100, 477), (1132, 466), (1158, 458))], 42, .45, "3D5465", name="Lines through the wedge")
    # slanted dark sliver at the left of the columns
    wash(s, px((1022, 520), (1058, 566), (1046, 768), (912, 768)), [(0, "9DB2C0", 10), (55, "9DB2C0", 16), (100, "7E97A7", 26)], 90, "Clear pane")
    wash(s, px((1022, 520), (1034, 560), (990, 768), (912, 768)), [(0, "8FA6B5", 12), (60, "8FA6B5", 16), (100, "5C7686", 34)], 90, "Clear pane")
    wash(s, px((996, 588), (1024, 652), (1000, 768), (912, 768)), [(0, "8FA6B5", 0), (62, "7E97A7", 6), (100, "3D5668", 34)], 90, "Clear pane")
    hair(s, [[(x / 105, y0 / 105), (x / 105 + .01, 7.32)] for x, y0 in ((958, 662), (981, 612), (1004, 562), (1022, 540), (1040, 548))], 60, .5, "46525E", name="Lines through the pane")
    hair(s, [px((968, 648), (1052, 622)), px((945, 700), (1048, 668)), px((925, 744), (1046, 716)), px((1000, 588), (1054, 574))], 48, .5, "46525E", name="Lines through the pane")
    hair(s, [over(px((1040, 440))[0], px((880, 768))[0], .02, .0), over(px((1022, 520))[0], px((912, 768))[0], .06, .0), px((985, 540), (860, 768)), px((925, 500), (905, 610))], 74, .7, "46525E", name="Sliver edge")
    hair(s, [px((1000, 640), (1206, 566)), px((1000, 575), (1216, 694)), px((960, 700), (1206, 604)), px((1046, 548), (1206, 500)), px((930, 556), (826, 764)), px((905, 520), (872, 640))], 46, .55, name="Column cross lines")
    edged(s, px((1200, 372), (1221, 768)), accent, 2.4, -1, "Accent post")


def fan(s, accent):
    """long thin lines that open out at the right"""
    hair(s, [px((1206, 420 + 6 * k), (1402, 566 + 44 * k)) for k in range(5)] + [px((1212, 560 + 30 * k), (1402, 470 + 38 * k)) for k in range(4)], 34, .5, name="Fan lines")
    hair(s, [px((1240, 392 + k * 2), (1262 + 40 * k, 724)) for k in range(4)], 34, .5, name="Fan lines")
    hair(s, [px((1206, 442), (1340, 372)), px((1206, 470), (1380, 392)), px((1210, 520), (1402, 440))], 44, .55, name="Fan lines")
    wash(s, px((1206, 440), (1402, 330), (1402, 560), (1216, 700)), [(0, "C9D4DB", 40), (100, "EEF1F3", 10)], 20, "Right wash")
    poly(s, px((1211, 487), (1402, 416)), close=False, line=accent, lw=.8, line_alpha=75, name="Accent thread")
    edged(s, px((1190, 183), (1201, 351)), accent, 1.7, -1, "Accent upright")
    edged(s, px((1190, 183), (1046, 440)), accent, 1.1, -1, "Accent slope")
    poly(s, px((1190, 183), (1262, 58)), close=False, line=accent, lw=.9, line_alpha=62, name="Accent slope")


def bridge(s, accent):
    """a cable bridge: two leaning masts, their cables, and glass piers under the deck"""
    T = even(spline(TOP), 200)
    y_at = lambda x: min(T, key=lambda p: abs(p[0] - x / 105))[1]  # noqa: E731
    for (mx, my, bx), reach, side in (((1236, 40, 1206), (900, 1396), 1), ((986, 196, 966), (742, 1160), 0)):
        L_ = [px((mx, my + 9 * k))[0] for k in range(12)]
        left = [[L_[k], ((bx + (reach[0] - bx) * (k + 2) / 13) / 105, y_at(bx + (reach[0] - bx) * (k + 2) / 13))] for k in range(12)][::-1]
        left = [[L_[11 - k], ((bx + (reach[0] - bx) * (k + 1.5) / 13) / 105, y_at(bx + (reach[0] - bx) * (k + 1.5) / 13))] for k in range(12)]
        right = [[L_[11 - k], ((bx + (reach[1] - bx) * (k + 1.5) / 13) / 105, y_at(bx + (reach[1] - bx) * (k + 1.5) / 13))] for k in range(12)]
        wash(s, [L_[0], left[-1][1], left[0][1]], [(0, "D5DDE3", 50), (60, "B9C7D1", 40), (100, "EEF1F3", 20)], 100, "Cable plane")
        wash(s, [L_[0], right[0][1], right[-1][1]], [(0, "8FA5B5", 62), (60, "A9BAC6", 50), (100, "DCE3E8", 26)], 60, "Cable plane")
        hair(s, left, 62, .55, name="Cables")
        hair(s, right, 74, .6, "4B6070", name="Cables")
        hair(s, [over(L_[0], left[-1][1], .03, .10), over(L_[0], right[-1][1], .03, .06), [(L_[0][0], -.05), (L_[0][0], my / 105)]], 50, .55, name="Cable echo")
        b = y_at(bx)
        wash(s, px((mx - 5, my), (mx + 7, my), (bx + 14, b * 105), (bx - 6, b * 105)), [(0, "B9C7D1"), (50, "6E8798"), (100, "3D5465")], 90, "Mast")
        poly(s, [px((mx, my))[0], (bx / 105, b)], close=False, line=accent, lw=3.0 if side else 2.0, name="Accent mast")


def piers(s, accent):
    B = even(spline(LOW), 200)
    y_at = lambda x: min(B, key=lambda p: abs(p[0] - x / 105))[1]  # noqa: E731
    for bx, w, foot, al in ((966, 74, 7.32, 1.0), (1206, 92, 7.32, 1.2)):
        y0 = y_at(bx) - .02
        for k, (a, b, c) in enumerate(((-.5, -.18, "5C7686"), (-.18, .16, "9FB3C0"), (.16, .5, "7E97A7"))):
            wash(s, [((bx + w * a) / 105, y_at(bx + w * a) - .02), ((bx + w * b) / 105, y_at(bx + w * b) - .02), ((bx + w * b * 1.5 + 6) / 105, foot), ((bx + w * a * 1.5 + 6) / 105, foot)], [(0, shade(c, .2), 90), (40, c, 70 * al), (100, tint(c, .4), 36 * al)], 90, "Glass pier")
        hair(s, [[((bx + w * a) / 105, y_at(bx + w * a)), ((bx + w * a * 1.5 + 6) / 105, foot)] for a in (-.5, -.34, -.18, 0, .16, .33, .5)], 66, .6, "46525E", name="Pier lines")
        hair(s, [px((bx - w * .62, y0 * 105 + 34 * j + 20), (bx + w * .72, y0 * 105 + 34 * j + 2)) for j in range(int((foot - y0) * 105 / 36))], 44, .5, name="Pier cross lines")
        edged(s, [((bx + 1) / 105, y0 - .25), ((bx + 8) / 105, foot)], accent, 2.4, -1, "Accent upright")
    hair(s, [px((1040, 512), (1160, 768)), px((1160, 460), (1040, 768)), px((1260, 400), (1402, 640)), px((1402, 360), (1262, 724)), px((1300, 372), (1330, 724))], 40, .55, name="Brace lines")
    wash(s, px((1040, 510), (1156, 456), (1100, 612)), [(0, "9FB3C0", 46), (100, "DCE4E9", 12)], 90, "Pale plane")
    wash(s, px((1262, 398), (1402, 312), (1402, 620), (1330, 520)), [(0, "B5C5D0", 46), (100, "EEF1F3", 10)], 60, "Pale plane")
