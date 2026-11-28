"""src/gen/bubble_scatter_place.py - point-label placement for NEW data (pure geometry, no drawing).

The gallery's labels are placed by hand; for new data a builder must place them itself (B1: a label is read next to its
point, never over another label, never over another point's bubble, and a leader line never runs through a label).

solve(items, bubbles, fixed, plot, box, gap) -> {item id: (kind, rect, leader | None, cost)} or None (no acceptable place)

  item     dict(id, cx, cy, r, bw, bh, want, inside_ok)   one label block of bw x bh pt next to the bubble (cx, cy, r)
  bubbles  [(id, cx, cy, r)]                              every drawn bubble (own included)
  fixed    [rect]                                         text that is already there: tick labels, titles, legend, key, given labels
  soft     [rect]                                         lines a label may cross at a price: quadrant lines, trend line
  plot     (x0, y0, x1, y1)                               the plot frame (labels stay inside it unless nothing else is left)
  box      (W, H)                                         the chart box (labels never leave it)
  gap      dict(below, above, right, left)                gap between the bubble edge and the label block

Candidates per label: inside the bubble, the 8 positions around it, then leader positions on 16 directions at growing
distance. Each candidate gets a cost (overlap with labels, bubbles, fixed text, plot frame; leader crossings; distance;
side preference). Labels are placed one after another (most crowded first) and then every label is re-placed twice with
all the others fixed, so an early label does not keep a place a later one needs.
"""
import math

HARD = 1000.0            # a cost at or above this means "overlaps other text": not acceptable
ANGLES = (45, 135, 315, 225, 0, 180, 90, 270, 22, 158, 202, 338, 68, 112, 248, 292)
DISTS = (14.0, 26.0, 40.0, 58.0, 80.0, 105.0)


def _inter(a, b):
    w = min(a[2], b[2]) - max(a[0], b[0])
    h = min(a[3], b[3]) - max(a[1], b[1])
    return w * h if w > 0 and h > 0 else 0.0


def _area(a):
    return max(a[2] - a[0], 0.0) * max(a[3] - a[1], 0.0)


def _seg_hits_rect(p, q, r, pad=0.0):
    """does the segment p-q pass through rect r (grown by pad)?"""
    x0, y0, x1, y1 = r[0] - pad, r[1] - pad, r[2] + pad, r[3] + pad
    t0, t1 = 0.0, 1.0
    dx, dy = q[0] - p[0], q[1] - p[1]
    for pp, d, lo, hi in ((p[0], dx, x0, x1), (p[1], dy, y0, y1)):
        if abs(d) < 1e-12:
            if pp < lo or pp > hi:
                return False
        else:
            a, b = (lo - pp) / d, (hi - pp) / d
            if a > b:
                a, b = b, a
            t0, t1 = max(t0, a), min(t1, b)
            if t0 > t1:
                return False
    return True


def _segs_cross(a, b):
    (p1, p2), (p3, p4) = a, b
    def o(p, q, r):
        return (q[0] - p[0]) * (r[1] - p[1]) - (q[1] - p[1]) * (r[0] - p[0])
    d1, d2, d3, d4 = o(p3, p4, p1), o(p3, p4, p2), o(p1, p2, p3), o(p1, p2, p4)
    return d1 * d2 < 0 and d3 * d4 < 0


def _seg_circle(p, q, cx, cy, r):
    dx, dy = q[0] - p[0], q[1] - p[1]
    L2 = dx * dx + dy * dy
    t = 0.0 if L2 == 0 else max(0.0, min(1.0, ((cx - p[0]) * dx + (cy - p[1]) * dy) / L2))
    return math.hypot(p[0] + t * dx - cx, p[1] + t * dy - cy) < r


def _cover(rect, circles):
    """share of the rect (sampled on a 5 x 3 grid) that lies on a bubble (circles far from the rect are skipped first)."""
    near = [c for c in circles if c[1] + c[3] > rect[0] and c[1] - c[3] < rect[2] and c[2] + c[3] > rect[1] and c[2] - c[3] < rect[3]]
    if not near:
        return 0.0
    n = hit = 0
    for i in range(5):
        x = rect[0] + (rect[2] - rect[0]) * (i + 0.5) / 5
        for j in range(3):
            y = rect[1] + (rect[3] - rect[1]) * (j + 0.5) / 3
            n += 1
            for _, cx, cy, r in near:
                if (x - cx) ** 2 + (y - cy) ** 2 < r * r:
                    hit += 1
                    break
    return hit / n


def candidates(it, gap):
    cx, cy, r, bw, bh = it['cx'], it['cy'], it['r'], it['bw'], it['bh']
    out = []
    if it.get('inside_ok') and math.hypot(bw / 2, bh / 2) <= r * (1.2 if it.get('want') == 'inside' else 1.0):
        out.append(('inside', (cx - bw / 2, cy - bh / 2, cx + bw / 2, cy + bh / 2), None, 0.0))
    s = {'below': (cx - bw / 2, cy + r + gap['below']),
         'above': (cx - bw / 2, cy - r - gap['above'] - bh),
         'right': (cx + r + gap['right'], cy - bh / 2),
         'left': (cx - r - gap['left'] - bw, cy - bh / 2)}
    pref = {'below': 2.0, 'above': 3.0, 'right': 4.0, 'left': 5.0}
    want = it.get('want')
    for k, (x, y) in s.items():
        cost = pref[k] - (pref[k] if k == want else 0.0) + (3.0 if want in pref and k != want else 0.0)
        out.append((k, (x, y, x + bw, y + bh), None, cost))
    d = r * 0.7071 + 1.0
    for k, (x, y), c in (('ne', (cx + d, cy - d - bh), 6.0), ('nw', (cx - d - bw, cy - d - bh), 6.5),
                         ('se', (cx + d, cy + d), 6.0), ('sw', (cx - d - bw, cy + d), 6.5)):
        out.append((k, (x, y, x + bw, y + bh), None, c))
    if want != 'inside' or True:
        for dist in DISTS:
            for ang in ANGLES:
                t = math.radians(ang)
                ex, ey = cx + (r + dist) * math.cos(t), cy - (r + dist) * math.sin(t)
                bx = ex if math.cos(t) > 0.3 else (ex - bw if math.cos(t) < -0.3 else ex - bw / 2)
                by = ey - bh if math.sin(t) > 0.3 else (ey if math.sin(t) < -0.3 else ey - bh / 2)
                out.append(('leader', (bx, by, bx + bw, by + bh), (cx + r * math.cos(t), cy - r * math.sin(t), ex, ey),
                            12.0 + dist * 0.12))
    return out


def cost_of(it, cand, others, bubbles, fixed, plot, box, gap, soft=()):
    """cost of one candidate given the other labels' rects / leaders (`others`: [(id, rect, leader)])."""
    kind, rect, ld, base = cand
    W, H = box
    cost = base
    if rect[0] < 1 or rect[1] < 1 or rect[2] > W - 1 or rect[3] > H - 1:
        return 10 * HARD
    if kind != 'inside' and (rect[0] < plot[0] + 1 or rect[2] > plot[2] - 1 or rect[1] < plot[1] + 1 or rect[3] > plot[3] - 1):
        cost += 400.0                                   # outside the plot frame: only when nothing else is left
    a = max(_area(rect), 1.0)
    for f in fixed:
        if _inter(rect, f) > 0.0 or (rect[0] < f[2] + 1 and f[0] < rect[2] + 1 and rect[1] < f[3] + 1 and f[1] < rect[3] + 1):
            cost += HARD
    for f in soft:                                      # lines (quadrant lines, trend): a label may cross them, but prefers not to
        if _inter(rect, f) > 0.0:
            cost += 40.0
    for oid, orect, old in others:
        if orect is not None and (rect[0] < orect[2] + 3.0 and orect[0] < rect[2] + 3.0 and rect[1] < orect[3] + 1.5 and orect[1] < rect[3] + 1.5):
            cost += HARD
    # other bubbles (the own bubble is only 'covered' by an inside label, which is wanted)
    own = it['id']
    cover = _cover(rect, [b for b in bubbles if b[0] != own])
    cost += 350.0 * cover
    if kind != 'inside':
        cost += 60.0 * _cover(rect, [b for b in bubbles if b[0] == own])         # an outside label on its own bubble
    if ld is not None:
        p, q = (ld[0], ld[1]), (ld[2], ld[3])
        for oid, orect, old in others:
            if orect is not None and _seg_hits_rect(p, q, orect, 1.0):
                cost += 300.0                          # a leader through another label
            if old is not None and _segs_cross((p, q), ((old[0], old[1]), (old[2], old[3]))):
                cost += 90.0
        for f in fixed:
            if _seg_hits_rect(p, q, f, 0.5):
                cost += 300.0
        x0_, x1_ = min(p[0], q[0]), max(p[0], q[0])
        y0_, y1_ = min(p[1], q[1]), max(p[1], q[1])
        for b in bubbles:
            if b[0] != own and b[1] + b[3] > x0_ and b[1] - b[3] < x1_ and b[2] + b[3] > y0_ and b[2] - b[3] < y1_ and _seg_circle(p, q, b[1], b[2], b[3]):
                cost += 110.0
        cost += 2.0
    # a leader of another label through this label
    for oid, orect, old in others:
        if old is not None and _seg_hits_rect((old[0], old[1]), (old[2], old[3]), rect, 1.0):
            cost += 300.0
    return cost


def solve(items, bubbles, fixed, plot, box, gap, soft=()):
    cands = {it['id']: candidates(it, gap) for it in items}
    # most crowded first: the number of other bubbles within 70 pt, then the smaller bubble
    def crowd(it):
        return -sum(1 for b in bubbles if b[0] != it['id'] and math.hypot(b[1] - it['cx'], b[2] - it['cy']) < 70.0 + b[3])
    order = sorted(items, key=lambda it: (crowd(it), it['r']))
    chosen = {}                                                   # id -> (kind, rect, leader, cost)

    def others_of(skip):
        return [(i, v[1], v[2]) for i, v in chosen.items() if i != skip]
    for passno in range(3 if len(items) <= 30 else 2):
        for it in order:
            oth = others_of(it['id'])
            best = None
            for cand in cands[it['id']]:
                c = cost_of(it, cand, oth, bubbles, fixed, plot, box, gap, soft)
                if best is None or c < best[3]:
                    best = (cand[0], cand[1], cand[2], c)
                    if c < 3.0 and cand[0] != 'leader':
                        break                                    # a clean first-choice side: take it
            chosen[it['id']] = best
    res = {}
    for it in items:
        k, rect, ld, c = chosen[it['id']]
        res[it['id']] = (k, rect, ld, c) if c < HARD else None
    return res
