"""F3 geography helpers for the archipelago maps (likes 30 and 31): a finer coastline than the 110m world file,
the small islands it leaves out, province and district cells, mountain spines and a cable network.

All geometry is built in lon/lat with shapely, then projected with a like_f3_util.proj function P and clipped to a
chart-point box. Drawing is native freeforms only (one freeform per colour where possible). Seeded, so every build is
the same.
"""
import math

from shapely.geometry import Polygon, MultiPolygon, LineString, MultiLineString, Point, MultiPoint, box as sbox
from shapely.ops import unary_union, voronoi_diagram

import common as C
import like_f3_util as U

# small islands the 110m file leaves out: lon, lat, radius (deg), stretch, angle (deg)
ISLETS = {
    'Indonesia': [
        (97.6, 1.1, 0.33, 1.8, -50), (96.1, 2.6, 0.26, 2.0, -40), (98.9, -1.3, 0.28, 1.8, -45), (99.7, -2.3, 0.22, 1.8, -45),
        (100.3, -2.95, 0.22, 1.8, -45), (102.25, -5.35, 0.12, 1.4, 0), (106.1, -2.25, 0.5, 2.1, -40),
        (107.9, -2.85, 0.36, 1.2, 0), (104.4, 1.05, 0.14, 1.3, 0), (104.05, 0.75, 0.11, 1.3, 20), (103.85, 0.45, 0.1, 1.2, 0),
        (104.6, -0.2, 0.18, 1.6, -30), (108.2, 3.95, 0.28, 1.4, 30), (106.25, 3.15, 0.11, 1.2, 0),
        (115.1, -8.4, 0.42, 1.6, 10), (113.4, -7.05, 0.42, 3.2, 5), (116.3, -8.6, 0.33, 1.3, 0), (124.6, -8.25, 0.22, 2.0, 0),
        (126.3, -7.8, 0.28, 2.2, 10), (123.1, -10.75, 0.18, 2.0, -20), (121.85, -10.5, 0.13, 1.6, 0),
        (119.5, -8.6, 0.12, 1.3, 0), (122.9, -5.0, 0.38, 2.2, 80), (122.55, -4.85, 0.28, 1.8, 80), (120.5, -6.2, 0.18, 2.6, 90),
        (123.4, -1.55, 0.24, 1.4, 0), (125.5, 3.5, 0.14, 1.6, 80), (126.8, 4.1, 0.14, 1.5, 60), (121.9, -0.4, 0.15, 2.4, 0),
        (128.4, 2.3, 0.24, 1.4, 30), (127.35, 0.8, 0.08, 1.0, 0), (127.6, -1.5, 0.28, 1.6, 0), (127.5, -0.6, 0.28, 1.6, 30),
        (125.9, -1.9, 0.36, 2.6, 0), (124.8, -1.8, 0.38, 2.6, 0), (128.2, -3.65, 0.12, 1.4, 20), (129.9, -4.5, 0.06, 1.0, 0),
        (132.7, -5.6, 0.3, 2.4, 80), (131.4, -7.6, 0.42, 2.2, 60), (129.8, -7.9, 0.15, 1.2, 0), (130.9, -0.2, 0.4, 1.9, 0),
        (130.0, -1.9, 0.3, 1.8, 0), (130.9, -1.1, 0.24, 1.4, 0), (136.0, -1.0, 0.33, 1.7, 0), (136.2, -1.75, 0.34, 3.0, 0),
        (138.4, -7.9, 0.4, 1.3, 0), (116.2, -3.6, 0.28, 1.6, 70), (119.1, -5.2, 0.05, 1.0, 0), (131.9, -7.1, 0.12, 1.4, 0),
        (134.6, -6.6, 0.18, 1.6, 70), (123.9, -8.4, 0.14, 1.8, 0), (115.6, -6.9, 0.1, 1.6, 0), (112.7, -5.8, 0.12, 1.4, 0),
        (110.4, -5.8, 0.08, 1.2, 0), (106.6, -5.9, 0.06, 1.0, 0), (117.0, -7.0, 0.06, 1.0, 0), (126.0, -8.3, 0.08, 1.4, 0),
        (128.6, -7.2, 0.08, 1.2, 0), (127.2, -3.3, 0.06, 1.0, 0), (124.5, 0.2, 0.06, 1.0, 0), (99.1, 3.2, 0.05, 1.0, 0)],
}

# approximate province centres (seeds for the province cells), lon, lat
PROVINCES = [(96.8, 4.4), (99.0, 2.2), (100.4, -0.8), (101.8, 0.4), (102.9, -1.6), (104.2, -3.3), (102.2, -3.6),
             (105.0, -4.9), (106.4, -2.6), (104.5, 0.9), (106.1, -6.4), (106.85, -6.2), (107.6, -6.9), (110.0, -7.2),
             (110.4, -7.85), (112.6, -7.6), (115.1, -8.4), (117.4, -8.6), (121.5, -9.0), (110.8, -0.3), (113.4, -1.6),
             (115.4, -3.0), (116.4, 0.5), (116.4, 2.8), (124.6, 1.2), (122.4, 0.7), (121.2, -1.4), (119.3, -2.5),
             (120.0, -4.0), (122.2, -4.1), (129.5, -3.3), (127.8, 0.6), (132.8, -1.6), (138.5, -4.2)]

# mountain spines, lon/lat polylines
SPINES = [
    [(95.5, 5.2), (97.5, 3.6), (98.8, 2.0), (100.2, -0.3), (101.5, -2.0), (102.6, -3.5), (104.0, -5.0), (104.6, -5.6)],
    [(105.9, -6.8), (107.5, -7.1), (109.2, -7.3), (110.5, -7.5), (112.5, -7.9), (114.2, -8.0)],
    [(110.6, -0.5), (112.5, 0.7), (114.0, 1.0), (115.3, 1.8), (116.0, 3.5)], [(115.3, -2.0), (116.0, -3.4)],
    [(119.8, -5.3), (120.0, -3.0), (120.3, -1.5), (121.0, -0.8), (122.8, 0.6), (124.5, 1.0)],
    [(120.5, -2.2), (121.8, -3.5), (122.4, -4.4)], [(121.0, -1.4), (122.8, -0.9)],
    [(132.6, -1.3), (134.2, -2.6), (136.0, -3.5), (138.0, -4.0), (139.8, -4.3), (141.0, -4.8)],
    [(132.0, -0.9), (133.8, -0.8)], [(128.5, -3.1), (130.5, -3.2)], [(119.9, -8.6), (122.6, -8.5)],
    [(117.2, -8.6), (118.7, -8.5)], [(124.0, -9.8), (125.0, -9.2)], [(127.8, 1.6), (128.0, -0.3)],
    [(114.9, -8.3), (115.5, -8.35)], [(116.1, -8.5), (116.6, -8.6)], [(126.3, -3.3), (126.9, -3.4)],
]


def _blob(lon, lat, r, stretch, ang, g, n=None):
    n = n or g.randint(9, 15)
    a0 = math.radians(ang)
    pts = []
    for k in range(n):
        t = 2 * math.pi * k / n
        rr = r * g.uniform(0.62, 1.1)
        x, y = rr * stretch * math.cos(t), rr * math.sin(t)
        pts.append((lon + x * math.cos(a0) - y * math.sin(a0), lat + x * math.sin(a0) + y * math.cos(a0)))
    return pts


def refine(ring, g, depth=3, rough=0.2):
    """midpoint displacement: a rougher, more coast-like ring through the same points."""
    pts = list(ring)
    if pts[0] == pts[-1]:
        pts = pts[:-1]
    for d in range(depth):
        out = []
        n = len(pts)
        for i in range(n):
            a, b = pts[i], pts[(i + 1) % n]
            dx, dy = b[0] - a[0], b[1] - a[1]
            L = math.hypot(dx, dy)
            off = g.gauss(0, rough * L * 0.5)
            out.append(a)
            out.append(((a[0] + b[0]) / 2 - dy / (L or 1) * off, (a[1] + b[1]) / 2 + dx / (L or 1) * off))
        pts = out
    return pts


def _valid(poly):
    if not poly.is_valid:
        poly = poly.buffer(0)
    return poly


def land(country, seed=3, islets=True, depth=3, rough=0.2):
    """the country as one shapely (Multi)Polygon in lon/lat: refined 110m rings plus the small islands."""
    g = U.rng(seed)
    polys = []
    for r in U.all_rings(country):
        if len(r) < 3:
            continue
        a = abs(U.area(r))
        p = Polygon(refine(r, g, depth if a > 0.4 else 2, rough))
        polys.append(_valid(p))
    if islets:
        for lon, lat, rad, st, ang in ISLETS.get(country, []):
            p = Polygon(refine(_blob(lon, lat, rad, st, ang, g), g, 2, 0.25))
            polys.append(_valid(p))
    return unary_union(polys)


def provinces(geom, seeds=PROVINCES):
    """province cells: a Voronoi split of the land by the province centres; list in seed order."""
    env = geom.envelope.buffer(3)
    vor = voronoi_diagram(MultiPoint(seeds), envelope=env)
    cells = list(vor.geoms)
    out = []
    for s in seeds:
        pt = Point(s)
        cell = next((c for c in cells if c.contains(pt)), None)
        out.append(cell.intersection(geom) if cell is not None else Polygon())
    return out


def districts(geom, n, seed=5, weights=None):
    """n district cells: random seeds inside the land (denser where weights(lon, lat) is high), Voronoi, clipped."""
    g = U.rng(seed)
    x0, y0, x1, y1 = geom.bounds
    pts = []
    tries = 0
    from shapely.prepared import prep
    pg = prep(geom)
    while len(pts) < n and tries < n * 60:
        tries += 1
        p = (g.uniform(x0, x1), g.uniform(y0, y1))
        w = weights(*p) if weights else 1.0
        if g.random() > w:
            continue
        if pg.contains(Point(p)):
            pts.append(p)
    vor = voronoi_diagram(MultiPoint(pts), envelope=geom.envelope.buffer(2))
    out = []
    for c in vor.geoms:
        cc = c.intersection(geom)
        if not cc.is_empty:
            rp = cc.representative_point()
            out.append((cc, (rp.x, rp.y)))
    return out


def spine_bands(geom, widths, spines=SPINES, seed=17):
    """for each width (deg, widest first) the land near a mountain spine. The band width wanders along the spine and
    small hill blobs sit beside it, so the relief reads as ranges, not tubes."""
    g = U.rng(seed)
    out = []
    samples = []
    for s in spines:
        for (x0, y0), (x1, y1) in zip(s, s[1:]):
            L = math.hypot(x1 - x0, y1 - y0)
            n = max(2, int(L / 0.12))
            for k in range(n):
                t = k / n
                samples.append((x0 + (x1 - x0) * t, y0 + (y1 - y0) * t))
        samples.append(s[-1])
    ph = [g.uniform(0, 6.3) for _ in range(6)]
    wob = lambda x, y, j: 0.55 + 0.45 * math.sin(x * 1.7 + ph[j % 6]) * math.cos(y * 2.3 + ph[(j + 2) % 6])         + 0.25 * math.sin(x * 4.1 + y * 3.3 + ph[(j + 4) % 6])
    side = [(x + g.gauss(0, 0.45), y + g.gauss(0, 0.45), g.uniform(0.25, 1.0)) for x, y in samples[::3]]
    for j, w in enumerate(widths):
        parts = [Point(x, y).buffer(max(0.02, w * wob(x, y, j)), resolution=5) for x, y in samples]
        parts += [Point(x, y).buffer(w * 0.55 * s_, resolution=5) for x, y, s_ in side if g.random() < 0.8 - 0.2 * j]
        out.append(unary_union(parts).simplify(0.01).intersection(geom))
    return out


# ------------------------------------------------------------------------------------------------ drawing
def _polys(geom):
    if geom is None or geom.is_empty:
        return []
    if isinstance(geom, Polygon):
        return [geom]
    if isinstance(geom, MultiPolygon):
        return list(geom.geoms)
    return [p for p in getattr(geom, 'geoms', []) if isinstance(p, Polygon)] + \
        [q for p in getattr(geom, 'geoms', []) if isinstance(p, MultiPolygon) for q in p.geoms]


def _lines(geom):
    if geom is None or geom.is_empty:
        return []
    if isinstance(geom, LineString):
        return [geom]
    if isinstance(geom, MultiLineString):
        return list(geom.geoms)
    return [q for p in getattr(geom, 'geoms', []) for q in _lines(p)]


def project(geom, P):
    """lon/lat shapely geometry to chart points."""
    from shapely.ops import transform
    return transform(lambda x, y, z=None: P(x, y), geom)


def fill(job, geom, P, clip, color, line=None, lw=0.4, key='land', min_area=0.25):
    """draw a lon/lat geometry as one freeform of many subpaths, clipped to clip (x, y, w, h) chart pt."""
    if geom is None or geom.is_empty:
        return
    g = project(geom, P)
    cb = sbox(clip[0], clip[1], clip[0] + clip[2], clip[1] + clip[3])
    g = g.intersection(cb)
    subs = []
    for p in _polys(g):
        if p.area < min_area:
            continue
        pts = [list(c) for c in p.exterior.coords[:-1]]
        if len(pts) > 2:
            subs.append(dict(pts=pts, closed=True))
    if subs:
        C.path(job, subs, color, U.pen(line, lw) if line else None, key)


def outline(job, geom, P, clip, color, w=0.5, key='border'):
    """draw the boundaries of a lon/lat geometry (polygons give their rings) as open lines, clipped."""
    if geom is None or geom.is_empty:
        return
    g = project(geom, P)
    cb = sbox(clip[0], clip[1], clip[0] + clip[2], clip[1] + clip[3])
    if _polys(g):
        g = unary_union([p.boundary for p in _polys(g)])
    g = g.intersection(cb)
    subs = [dict(pts=[list(c) for c in L.coords], closed=False) for L in _lines(g) if L.length > 0.8]
    if subs:
        C.path(job, subs, None, U.pen(color, w), key, kind='line')


def lines(job, ls, P, clip, color, w=0.75, key='route'):
    """ls = list of lon/lat point lists; drawn as one open freeform, clipped."""
    geom = MultiLineString([L for L in ls if len(L) > 1])
    outline(job, geom, P, clip, color, w, key)


def cable_network(geom, provs, seed=7):
    """fibre, sea cable and radio routes in lon/lat for a country: coastal loops, links between province centres,
    sea links between islands, and thin sea cables running out to sea."""
    g = U.rng(seed)
    fibre, sea, radio = [], [], []
    big = sorted(_polys(geom), key=lambda p: -p.area)
    for p in big[:14]:
        for d in (0.08, 0.32):
            q = p.buffer(-d * (1 if p.area > 2 else 0.4))
            for qq in _polys(q):
                c = list(qq.simplify(0.04).exterior.coords)
                if len(c) > 3:
                    fibre.append(c)
    cs = [(pc.representative_point().x, pc.representative_point().y) for pc in provs if not pc.is_empty]
    for a in cs:
        near = sorted(cs, key=lambda b: (a[0] - b[0]) ** 2 + (a[1] - b[1]) ** 2)[1:3]
        for b in near:
            mid = ((a[0] + b[0]) / 2 + g.uniform(-0.4, 0.4), (a[1] + b[1]) / 2 + g.uniform(-0.4, 0.4))
            fibre.append([a, mid, b])
    # a sea ring through the east and links across the Java Sea
    hubs = [(106.8, -6.1), (108.3, -3.6), (110.4, -1.2), (112.7, -6.9), (116.0, -1.3), (119.4, -5.1), (122.5, -1.0),
            (124.8, 1.4), (127.4, 0.8), (128.2, -3.6), (131.3, -0.9), (134.1, -0.9), (138.0, -1.8), (140.6, -2.6),
            (140.3, -8.4), (132.5, -6.0), (126.0, -8.6), (122.0, -10.2), (118.0, -8.9), (114.6, -8.6), (110.4, -8.3),
            (105.0, -5.8)]
    for a, b in zip(hubs, hubs[1:] + hubs[:1]):
        mid = ((a[0] + b[0]) / 2 + g.uniform(-0.6, 0.6), (a[1] + b[1]) / 2 + g.uniform(-0.6, 0.6))
        fibre.append([a, mid, b])
    for k in range(10):
        a, b = g.sample(hubs, 2)
        if abs(a[0] - b[0]) < 9:
            fibre.append([a, ((a[0] + b[0]) / 2, (a[1] + b[1]) / 2 + g.uniform(-1, 1)), b])
    # thin sea cables: a fan through the west strait and lines out to the south
    for k in range(26):                                  # (the stream of draws stays the same; only short ones are kept)
        a = (g.uniform(103.0, 105.5), g.uniform(0.2, 2.2))
        ang = g.uniform(-60, 240)
        L = g.uniform(3, 9)
        if L > 4.5:
            continue                                     # a cable that runs out to nowhere is left out
        sea.append([a, (a[0] + L * math.cos(math.radians(ang)), a[1] + L * math.sin(math.radians(ang)))])
    for k in range(18):
        x = g.uniform(104.5, 112)
        sea.append([(x, -6.0 + g.uniform(-0.3, 0.3)), (x + g.uniform(-1.5, 1.5), -14)])
    for k in range(22):
        a, b = g.sample(cs, 2)
        if abs(a[0] - b[0]) < 12:
            sea.append([a, ((a[0] + b[0]) / 2 + g.uniform(-1, 1), (a[1] + b[1]) / 2 + g.uniform(-1, 1)), b])
    # radio: along the long spines, and short hops in the east
    for s in (SPINES[0], SPINES[2], SPINES[4], SPINES[7], [(124.0, -9.9), (125.3, -9.0)], [(116.3, -8.7), (118.9, -8.5)]):
        radio.append([(x + g.uniform(-0.15, 0.15), y + g.uniform(-0.15, 0.15)) for x, y in s])
    for k in range(6):
        x, y = g.uniform(137, 141), g.uniform(-8, -3)
        radio.append([(x, y), (x + g.uniform(-1.2, 1.2), y + g.uniform(-1.4, 1.4))])
    return fibre, sea, radio
