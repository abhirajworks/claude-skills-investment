"""Our own fine line drawings for contents rows: each is one picture made of several objects, about as wide as tall, with one small
part in the accent. Drawn on a grid of 64 x 58. glyph(s, name, cx, cy, height): one group, one hue plus the accent."""
from av_frames import *


def _c(*p):
    """a smooth path: a start point, then triples of curve points or single line points"""
    out = [p[0]]
    for q in p[1:]:
        if len(q) == 3:
            out += bez(out[-1], *q, 14)[1:]
        else:
            out.append(q)
    return out


def _r(x, y, w, h, r=0):
    if not r:
        return [(x, y), (x + w, y), (x + w, y + h), (x, y + h)]
    return arc(x + w - r, y + r, r, -90, 0, 6) + arc(x + w - r, y + h - r, r, 0, 90, 6) + arc(x + r, y + h - r, r, 90, 180, 6) + arc(x + r, y + r, r, 180, 270, 6)


def _hand(dy=0):
    H = _c((14, 38 + dy), ((19, 33 + dy), (24, 32 + dy), (30, 35 + dy)), ((33, 36.5 + dy), (36, 36.5 + dy), (41, 36.5 + dy)), ((46, 36.5 + dy), (46, 42 + dy), (41, 42 + dy)), (32, 42 + dy))
    F = _c((44.5, 40 + dy), (56, 34.5 + dy), ((61, 32.5 + dy), (63, 36 + dy), (59.5, 38.5 + dy)), (46, 48 + dy), ((43, 50 + dy), (40, 50.5 + dy), (36, 50 + dy)), ((30, 49 + dy), (26, 48 + dy), (21, 50.5 + dy)))
    cuff = [(3, 39 + dy), (10.5, 35.5 + dy), (18, 51 + dy), (10.5, 54.5 + dy)]
    return H, F, cuff


def _iso_bar(x, y, h, w=8, d=4.5):
    """a small standing block seen from a corner: x, y is its near foot"""
    return ([(x, y), (x + w, y - d), (x + w, y - d - h), (x, y - h)], [(x - w * .55, y - d * .55), (x, y), (x, y - h), (x - w * .55, y - h - d * .55)],
            [(x, y - h), (x + w, y - d - h), (x + w * .45, y - h - d * 1.55), (x - w * .55, y - h - d * .55)])


# name: (closed shapes, open lines, accent shapes filled, accent lines, small dots of ink)
def _make():
    G = {}
    H, F, cuff = _hand()
    G["cash in hand"] = ([_r(14, 5, 40, 20, 2)], [H, F, arc(34, 15, 5, 0, 360, 24), [(20, 11), (20, 19)], [(48, 11), (48, 19)], [(24, 15), (25.6, 15)], [(42.4, 15), (44, 15)]], [cuff], [], [(34, 15)])
    # three ways out of one holding
    case = _r(23, 5, 18, 12, 1.6)
    way = lambda x: [(32, 17), (32, 23)] if x == 32 else _c((32, 23), (x + (3 if x < 32 else -3), 23), ((x, 23), (x, 24), (x, 27)), (x, 31))  # noqa: E731
    tip = lambda x: [(x - 3, 28), (x, 31.4), (x + 3, 28)]  # noqa: E731
    pots = []
    for x, k in ((10, 1), (32, 3), (54, 2)):
        for j in range(k):
            pots.append(_r(x - 8, 48 - j * 5, 16, 5, 2.2))
    G["ways out"] = ([case], [[(28, 5), (28, 2.5), (36, 2.5), (36, 5)], [(23, 11), (41, 11)], way(32), [(32, 23), (32, 31)], way(10), way(54), tip(10), tip(32), tip(54), [(1, 56), (63, 56)]] , [pots.pop(3)], [], [])
    G["ways out"][0].extend(pots)
    # blocks that climb, with an arrow over them
    shapes, lit = [], []
    for i, (x, h) in enumerate(((15, 9), (30, 19), (45, 30))):
        a, b, c = _iso_bar(x, 54 - i * 3.6, h)
        shapes += [a, b, c]
    lit = [shapes.pop(0)]
    G["climbing blocks"] = (shapes, [_c((8, 30), ((18, 27), (30, 19), (38, 7))), [(31.6, 8.6), (38.6, 5.6), (41, 12.6)]], lit, [], [])
    # a cup held up
    cup = _c((23, 3), (43, 3), (43, 12), ((43, 20), (38, 24), (33, 24)), ((28, 24), (23, 20), (23, 12)), (23, 3))
    H, F, cuff = _hand(3)
    G["cup in hand"] = ([cup, _r(27.5, 30.5, 11, 3.6)], [H, F, _c((23, 6), (17.5, 6), ((17, 13), (20, 16), (24, 16.5))), _c((43, 6), (48.5, 6), ((49, 13), (46, 16), (42, 16.5))), [(33, 24), (33, 30.5)]], [cuff], [], [])
    # a sheet with a small chart under a glass
    G["sheet and lens"] = ([_c((10, 3), (36, 3), (45, 12), (45, 33)) + _c((30, 54), (10, 54))], [[(36, 3), (36, 12), (45, 12)], [(16, 14), (29, 14)], [(16, 20), (38, 20)], [(17, 47), (17, 38)], [(23, 47), (23, 32)], arc(43, 42, 9.5, 0, 360, 30), [(50, 49), (59, 57)]], [arc(43, 42, 3.4, 0, 360, 18)], [], [])
    # a pin on a folded map
    G["pin on map"] = ([], [_c((22, 24), (4, 29), (4, 55), (22, 50), (42, 55), (60, 50), (60, 24), (46, 28)), [(22, 24), (22, 50)], [(42, 39), (42, 55)], _c((34, 38), ((26, 28), (22, 22), (22, 15)), ((22, 8), (27, 3), (34, 3)), ((41, 3), (46, 8), (46, 15)), ((46, 22), (42, 28), (34, 38)))], [arc(34, 15, 4.6, 0, 360, 20)], [], [])
    # a target with an arrow in it
    R = lambda r: arc(28, 32, r, 0, 360, 40)  # noqa: E731
    G["arrow in target"] = ([], [R(24), R(15.5), [(28, 32), (52, 8)], [(47, 13), (47, 5), (54, -1), (55, 5), (61, 6), (55, 13), (47, 13)], [(16, 53), (12, 59)], [(40, 53), (44, 59)]], [R(6)], [], [])
    # an umbrella over a stack of coins
    U = _c((32, 5), ((46, 5), (58, 14), (60, 27)), ((55, 22), (49, 22), (46, 27)), ((42, 22), (36, 22), (32, 27)), ((28, 22), (22, 22), (18, 27)), ((15, 22), (9, 22), (4, 27)), ((6, 14), (18, 5), (32, 5)))
    G["umbrella over coins"] = ([U, _r(37, 44, 18, 5, 2.2), _r(37, 49, 18, 5, 2.2)], [[(32, 1.5), (32, 5)], _c((32, 27), (32, 49), ((32, 56), (22, 56), (22, 49)))], [_r(37, 39, 18, 5, 2.2)], [], [])
    return G


GLYPHS = _make()


def glyph(s, name, cx, cy, h, ink=INK, accent=MID, weight=1.0):
    n = mark(s)
    k = h / 58
    M = lambda P: [(cx + (x - 32) * k, cy + (y - 29) * k) for x, y in P]  # noqa: E731
    shapes, runs, lit, litl, dotted = GLYPHS[name]
    if shapes:
        multi(s, [M(p) for p in shapes], line=ink, lw=weight, name="Closed lines")
    if runs:
        multi(s, [M(p) for p in runs], close=False, line=ink, lw=weight, name="Lines")
    for p in lit:
        poly(s, M(p), fill=accent, line=accent, lw=weight, name="Accent part")
    for x, y in dotted:
        poly(s, M(arc(x, y, 1.1, 0, 360, 10)), fill=ink, name="Dot")
    return grouped(s, n, "Icon " + name)
