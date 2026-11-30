"""Derive every mechanically detectable Feature of every Chart Picture from its EMF+ Primitives (answers grill Q1).

Input : work/_prims/<emf>.json (src/extract_all.py), work/_chart_pictures.json, catalog type per Sub-chart
        (src/catalog_data.txt, needed only to know the orientation of the chart).
Output: work/_derived_features.json  {emf: {slide, features:[...], details:{feature: params}}}

Detectors (all thresholds in Chart Picture points; every rule is written next to its feature):
  connectors        non-solid, non-white line whose two ends sit on the outlines (<=2.2 pt) of two data shapes that do not
                    overlap (it bridges a gap), whose midpoint is inside no data shape, and whose length is < 35% of the chart
                    extent. details: count, width_pt, dash, geometry h|v|sloped
  ref_line          non-solid line, not a connector, length >= 35% of the chart extent in its direction, axis-parallel
  dashed_marks      other non-solid lines (marker series, short dashed ticks)
  crosshair_lines   (bubble/scatter only) interior axis-parallel line(s), solid or dashed, spanning >= 60% of the plot
                    frame, at a data value. details: per line orient, pos, dash, colour, width, at_mid
  quadrant_dividers same geometry, but both an h and a v line and every line at the frame midpoint (+-3%)
  trend_line        (bubble/scatter/line only) solid sloped line longer than 25% of the chart width
  value_axis_y/_x   >=3 numeric strings forming an arithmetic progression (step tol 1%) at evenly spaced
                    positions (tol 1.5 pt) sharing a right/left edge (vertical axis) or a baseline (horizontal axis).
                    details: pct, ticks (short perpendicular black lines at the label positions), line (axis line)
  axis_line         solid black axis-parallel line >= 40% of chart extent (category baseline or value axis line)
  axis_break        white-filled polygon with >=4 points, not axis-aligned (zig-zag or parallelogram)
  arrows            black/coloured fill triangle (fillpath or poly, 3-4 pts, bbox <= 14 pt) at the end of a line
                    or drawpath. details: sloped (CAGR style), vertical, horizontal, bracket (drawpath with >=3 points)
  legend            >=2 small squares (3-14 pt, |w-h|<1.2) each with a string starting 1-12 pt to its right,
                    vertically centred (+-4 pt). details: position right|left|top|bottom|inside
  labels_inside     share of strings whose centre is inside a coloured data shape (>= 3 strings)
  labels_above      (vertical types) strings whose bottom is 0-18 pt above the top of a column stack, centred on it
                    (>= 50% of stacks) ; labels_at_end (horizontal types) strings 0-15 pt right of a bar end
  rotated_text      any string with angle != 0. details: angles; glyph_runs = rotated single-glyph strings
  bold_text / underlined_text / italic_text
  colored_text      strings whose colour is not 000000/FFFFFF. details: colours
  white_text        any FFFFFF string
  colored_lines     solid pens whose colour is not black or white. details: list of {color,width_pt,role}
                    role = silhouette_outline (vertices sit on the tops of >=3 data rects) | series_line | other
  silhouette_outline open axis-parallel DrawPath (>=6 pts, any non-white colour) along the stack tops,
                    right edge and (negatives) bottoms. details: color, width_pt, edges top_right|top_right_bottom
  curves            fill/draw paths with Bezier segments or ellipses (bubble, pie, donut, harvey balls, line smoothing)
  grey_lines        solid pens in a grey (R=G=B, 80..240): gridlines / frames
  leader_lines      solid black line, not axis/tick/connector, one end inside a coloured data shape and the other
                    end outside every data shape within 8 pt of a string
Run: python work/src/derive_features.py
"""
import os, json, re, math, collections, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from fonts import advance
from dedupe import dedupe_texts
W = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
HORIZONTAL_TYPES = {'bar_horizontal', 'bar_horizontal_stacked', 'bar_horizontal_stacked_100', 'bar_horizontal_clustered',
                    'waterfall_horizontal', 'floating_bar', 'gantt'}
POINT_TYPES = {'bubble', 'scatter'}
NUM = re.compile(r'^[\(\-−+]?[$€£]?\s*([0-9][0-9,]*\.?[0-9]*)\s*([%KMBkmb]|Min\.?)?\)?$')
# round 3 (grill-2 Q3): one number parser for tick and data strings. Accepts an optional sign or '(', a currency prefix
# ($ € £ ¥), thousands separators, decimals, a magnitude suffix (K M B MM bn k m), a % sign, a currency suffix (€ $),
# and a short unit word (x, pts, MMT, GW, TWh, miles, yrs ...). Returns (value, is_pct) like before; parse_value()
# returns the full parse {value, pct, prefix, suffix, mag, decimals}. Values are NOT scaled by K/M/B (ticks share it).
NUM2 = re.compile(r'^(?P<sign>[\(\-−+])?\s*(?P<pre>[$€£¥])?\s*(?P<num>[0-9]{1,3}(?:,[0-9]{3})+(?:\.[0-9]+)?|[0-9]+(?:\.[0-9]+)?|\.[0-9]+)'
                  r'\s*(?P<mag>MM|bn|[KMBkmb])?\s*(?P<pct>%)?\s*(?P<cur>[€$£])?\s*(?P<unit>[A-Za-z]{1,6}\.?)?\s*\)?$')


UNITS = {'x', 'pts', 'pt', 'pp', 'mmt', 'gw', 'mw', 'twh', 'gwh', 'hrs', 'hr', 'h', 'miles', 'mi', 'km', 'kg', 't', 'yrs',
         'yr', 'years', 'days', 'd', 'mn', 'm', 'k', 'b', 'bn', 'goals', 'min', 'usd', 'eur', 'bps', 'mt', 'gt', 'tons', 'units'}


def parse_value(s):
    s = s.strip().replace('−', '-').replace('–', '-')
    m = NUM2.match(s)
    if not m:
        return None
    try:
        v = float(m.group('num').replace(',', ''))
    except ValueError:
        return None
    unit = m.group('unit')
    if unit and unit.rstrip('.').lower() not in UNITS:
        return None   # '3 Series', '1 Series': a number followed by a word is a name, not a value
    if unit and unit.lower() in ('min',):
        unit = None
    if m.group('sign') in ('-', '('):
        v = -v
    num = m.group('num')
    return dict(value=v, pct=bool(m.group('pct')), prefix=m.group('pre') or '', mag=m.group('mag') or '',
                suffix=(m.group('cur') or '') + (unit or ''), decimals=len(num.split('.')[1]) if '.' in num else 0)


def parse_num(s):
    d = parse_value(s)
    if d is None:
        return None
    return d['value'], d['pct']


def seglen(p):
    return sum(math.dist(a, b) for a, b in zip(p, p[1:]))


def bbox_pts(pts):
    xs = [p[0] for p in pts]; ys = [p[1] for p in pts]
    return min(xs), min(ys), max(xs) - min(xs), max(ys) - min(ys)


def on_outline(pt, b, tol=2.2):
    x, y, w, h = b
    px, py = pt
    inside_x = x - tol <= px <= x + w + tol
    inside_y = y - tol <= py <= y + h + tol
    if not (inside_x and inside_y):
        return False
    return min(abs(px - x), abs(px - x - w), abs(py - y), abs(py - y - h)) <= tol


def text_box(t):
    if t['angle_deg']:
        return None
    try:
        wd = advance(t['text'], t['font'] or 'Arial', t['size_pt'], t['bold'], t['italic'])
    except Exception:
        wd = len(t['text']) * t['size_pt'] * 0.5
    return t['x'], t['y'], wd, t['size_pt'] * 1.15


def is_grey(c):
    return c and c[0:2] == c[2:4] == c[4:6] and 0x50 <= int(c[0:2], 16) <= 0xF0


def derive(prims, box_emu, ctype):
    Wc, Hc = box_emu[2] / 12700, box_emu[3] / 12700
    F = {}
    shapes = []  # data shapes: coloured, non-white fills of reasonable size
    for p in prims:
        if p['k'] == 'rect' and p['fill'] not in ('FFFFFF', None) and p['alpha'] > 0 and (p['w'] > 2 or p['h'] > 2):
            shapes.append(dict(b=(p['x'], p['y'], p['w'], p['h']), fill=p['fill'], k='rect'))
        elif p['k'] == 'poly' and p['fill'] not in ('FFFFFF', None):
            shapes.append(dict(b=bbox_pts(p['pts']), fill=p['fill'], k='poly'))
        elif p['k'] == 'fillpath' and p['fill'] not in ('FFFFFF', None):
            pts = [q for s in p['subpaths'] for q in s['pts']]
            if pts:
                b = bbox_pts(pts)
                if b[2] > 14 or b[3] > 14:
                    shapes.append(dict(b=b, fill=p['fill'], k='path'))
    big = [s for s in shapes if s['b'][2] * s['b'][3] > 30 and s['fill'] != '000000']
    texts = [p for p in prims if p['k'] == 'text' and p['text'].strip()]
    lines = [p for p in prims if p['k'] == 'line' and (p['color'] != 'FFFFFF' or p['dash'] != 'solid')]  # white dashed = ref line on dark fills (44)
    dpaths = [p for p in prims if p['k'] == 'drawpath' and p['color'] != 'FFFFFF']

    def at_shape(pt):
        return [i for i, s in enumerate(big) if on_outline(pt, s['b'])]

    # ---- dashed lines
    conn, refl, marks = [], [], []
    for l in lines:
        if l['dash'] == 'solid':
            continue
        a, b = l['pts'][0], l['pts'][-1]
        sa, sb = at_shape(a), at_shape(b)
        dx, dy = abs(a[0] - b[0]), abs(a[1] - b[1])
        geom = 'h' if dy < 0.3 else ('v' if dx < 0.3 else 'sloped')
        L = seglen(l['pts'])
        mid = ((a[0] + b[0]) / 2, (a[1] + b[1]) / 2)
        crosses = any(s['b'][0] + 1 < mid[0] < s['b'][0] + s['b'][2] - 1 and s['b'][1] + 1 < mid[1] < s['b'][1] + s['b'][3] - 1 for s in big)
        span = L / (Wc if geom == 'h' else Hc if geom == 'v' else max(Wc, Hc))
        def disjoint(i, j):
            p, q = big[i]['b'], big[j]['b']
            return p[0] + p[2] <= q[0] + 0.6 or q[0] + q[2] <= p[0] + 0.6 or p[1] + p[3] <= q[1] + 0.6 or q[1] + q[3] <= p[1] + 0.6
        L_, R_ = (a, b) if (a[0], a[1]) <= (b[0], b[1]) else (b, a)
        sL, sR = at_shape(L_), at_shape(R_)
        def edge_ok(i, j):
            p, q = big[i]['b'], big[j]['b']
            if geom == 'h':   # leaves the right edge of one shape, lands on the left edge of the next
                return abs(L_[0] - (p[0] + p[2])) <= 2.2 and abs(R_[0] - q[0]) <= 2.2 and p[0] + p[2] <= q[0] + 0.6
            if geom == 'v':   # leaves the bottom edge of one bar row, lands on the top edge of the next
                return abs(L_[1] - (p[1] + p[3])) <= 2.2 and abs(R_[1] - q[1]) <= 2.2 and p[1] + p[3] <= q[1] + 0.6
            return disjoint(i, j)
        bridges = any(edge_ok(i, j) for i in sL for j in sR if i != j)
        # a connector bridges a gap: its ends sit on two data shapes that do not overlap (so a dashed marker drawn
        # across one column, whose ends touch that column's own left and right edges, is not a connector)
        if bridges and not crosses and span < 0.35:
            conn.append((l, geom))
        elif geom in 'hv' and L >= 0.35 * (Wc if geom == 'h' else Hc):
            refl.append((l, geom))
        else:
            marks.append((l, geom))
    if conn:
        F['connectors'] = dict(count=len(conn), width_pt=sorted({round(l['width_pt'], 2) for l, _ in conn}),
                               dash=sorted({l['dash'] + (str(l['dash_pattern']) if l['dash_pattern'] else '') for l, _ in conn}),
                               geometry=dict(collections.Counter(g for _, g in conn)), idx=[l['i'] for l, _ in conn])
    cross_ids = set()
    if ctype in POINT_TYPES:
        # crosshair / quadrant lines: interior axis-parallel lines (solid or dashed, any colour) that span >= 60% of
        # the plot frame. Frame = bbox of every long axis-parallel line. at_mid = within 3% of the frame midpoint.
        longl = [l for l in lines if len(l['pts']) == 2 and (
            (abs(l['pts'][0][1] - l['pts'][1][1]) < 0.3 and abs(l['pts'][0][0] - l['pts'][1][0]) >= 0.4 * Wc) or
            (abs(l['pts'][0][0] - l['pts'][1][0]) < 0.3 and abs(l['pts'][0][1] - l['pts'][1][1]) >= 0.4 * Hc))]
        if longl:
            fx0 = min(q[0] for l in longl for q in l['pts']); fx1 = max(q[0] for l in longl for q in l['pts'])
            fy0 = min(q[1] for l in longl for q in l['pts']); fy1 = max(q[1] for l in longl for q in l['pts'])
            cl_ = []
            for l in longl:
                (ax, ay), (bx, by) = l['pts']
                if abs(ay - by) < 0.3 and fy0 + 2 < ay < fy1 - 2 and abs(ax - bx) >= 0.6 * (fx1 - fx0):
                    cl_.append(dict(orient='h', pos=round(ay, 2), at_mid=abs(ay - (fy0 + fy1) / 2) <= 0.03 * (fy1 - fy0), l=l))
                elif abs(ax - bx) < 0.3 and fx0 + 2 < ax < fx1 - 2 and abs(ay - by) >= 0.6 * (fy1 - fy0):
                    cl_.append(dict(orient='v', pos=round(ax, 2), at_mid=abs(ax - (fx0 + fx1) / 2) <= 0.03 * (fx1 - fx0), l=l))
            if cl_:
                name = 'quadrant_dividers' if all(c['at_mid'] for c in cl_) and {c['orient'] for c in cl_} == {'h', 'v'} else 'crosshair_lines'
                F[name] = dict(frame=[round(v, 1) for v in (fx0, fy0, fx1 - fx0, fy1 - fy0)],
                               lines=[dict(orient=c['orient'], pos=c['pos'], at_mid=c['at_mid'], dash=c['l']['dash'],
                                           color=c['l']['color'], width_pt=round(c['l']['width_pt'], 2)) for c in cl_],
                               idx=[c['l']['i'] for c in cl_])
                cross_ids = {c['l']['i'] for c in cl_}
                refl = [(l, g) for l, g in refl if l['i'] not in cross_ids]
    if refl:
        F['ref_line'] = dict(count=len(refl), orient=sorted({g for _, g in refl}),
                             width_pt=sorted({round(l['width_pt'], 2) for l, _ in refl}),
                             dash=sorted({l['dash'] + (str(l['dash_pattern']) if l['dash_pattern'] else '') for l, _ in refl}), idx=[l['i'] for l, _ in refl])
    if marks:
        F['dashed_marks'] = dict(count=len(marks), geometry=dict(collections.Counter(g for _, g in marks)), idx=[l['i'] for l, _ in marks])

    # ---- solid black lines: axes, ticks, dividers, trend, leaders
    solid = [l for l in lines if l['dash'] == 'solid']
    blk = [l for l in solid if l['color'] == '000000']
    axis_lines = []
    ticks = []
    for l in blk:
        if len(l['pts']) != 2:
            continue
        a, b = l['pts']
        dx, dy = abs(a[0] - b[0]), abs(a[1] - b[1])
        if dy < 0.3 and dx >= 0.4 * Wc or dx < 0.3 and dy >= 0.4 * Hc:
            axis_lines.append(l)
        elif (dy < 0.3 and dx <= 6) or (dx < 0.3 and dy <= 6):
            ticks.append(l)
    if axis_lines:
        F['axis_line'] = dict(count=len(axis_lines), width_pt=sorted({round(l['width_pt'], 2) for l in axis_lines}), idx=[l['i'] for l in axis_lines])
    if ctype in POINT_TYPES:
        tr = [l for l in solid if l['i'] not in cross_ids and len(l['pts']) == 2 and abs(l['pts'][0][0] - l['pts'][1][0]) > 0.25 * Wc
              and abs(l['pts'][0][1] - l['pts'][1][1]) > 3]
        if tr:
            F['trend_line'] = dict(count=len(tr), color=sorted({l['color'] for l in tr}), idx=[l['i'] for l in tr])

    # ---- value axes from numeric tick labels
    nums = []
    for t in texts:
        if t['angle_deg']:
            continue
        v = parse_num(t['text'])
        if v is None:
            continue
        bx = text_box(t)
        nums.append(dict(t=t, v=v[0], pct=v[1], dec=parse_value(t['text'])['decimals'], l=bx[0], r=bx[0] + bx[2], cy=bx[1] + bx[3] / 2, cx=bx[0] + bx[2] / 2, y=t['y']))

    def arith(group, pos):
        """round 3 (grill-2 Q3): returns the axis scale or False.
        linear          values form an exact arithmetic progression at evenly spaced positions (tol 1.5 pt)
        linear_rounded  evenly spaced positions, values = a*pos+b within half a unit of the printed last digit
                        (0 3 5 8 10 13 = a 2.6 step printed as integers, 141)
        linear_sparse   values = a*pos+b within 0.5% of the span although some ticks are hidden (23)
        log             all values > 0 and log10(value) = a*pos+b within 0.02 decades, >= 4 labels (141 x)
        broken          dropping the first or the last label leaves a linear axis of >= 3 labels (axis break, 23)"""
        if len(group) < 3:
            return False
        g = sorted(group, key=lambda d: d[pos])
        vals = [d['v'] for d in g]; ps = [d[pos] for d in g]
        dv = [b - a for a, b in zip(vals, vals[1:])]; dp = [b - a for a, b in zip(ps, ps[1:])]
        if any(abs(x) < 1e-9 for x in dv) or min(dp) < 4:
            return False
        if not (all(x > 0 for x in dv) or all(x < 0 for x in dv)):
            # unsigned mirrored axis (40): 80 60 40 20 0 20 40 - negate the labels on one side of the 0 label
            z = [k for k, v in enumerate(vals) if v == 0]
            if z and 0 < z[0] < len(vals) - 1 and not getattr(arith, '_in', False):
                k = z[0]
                for side in (range(0, k), range(k + 1, len(vals))):
                    g2 = [dict(d, v=-d['v']) if j in side else d for j, d in enumerate(g)]
                    arith._in = True
                    try:
                        r = arith(g2, pos)
                    finally:
                        arith._in = False
                    if r:
                        return 'unsigned_mirrored'
            return False
        if all(float(v).is_integer() and 1900 <= v <= 2100 for v in vals) and not any(d['pct'] for d in g):
            return False  # a run of years is a category axis, not a value axis
        even = max(dp) - min(dp) <= 1.5
        if even and max(dv) - min(dv) <= 0.01 * abs(dv[0]) + 1e-9:
            return 'linear'
        n = len(g); mx = sum(ps) / n; my = sum(vals) / n
        sxx = sum((x - mx) ** 2 for x in ps)
        a = sum((x - mx) * (y - my) for x, y in zip(ps, vals)) / sxx; b = my - a * mx
        res = max(abs(y - (a * x + b)) for x, y in zip(ps, vals))
        unit = 0.5 * 10 ** -max(d['dec'] for d in g)
        if even and res <= unit + 1e-9 and abs(a * (ps[1] - ps[0])) > 2 * unit:
            return 'linear_rounded'
        step = min(abs(x) for x in dv)
        multiples = all(abs(abs(x) / step - round(abs(x) / step)) <= 0.02 for x in dv)
        if len(g) >= 4 and res <= 0.005 * abs(vals[-1] - vals[0]) and multiples:
            # hidden ticks: every gap is a whole number of steps (data labels placed at their own values - line end
            # labels on 46 - fit a line too, but their gaps are not multiples of one step)
            return 'linear_sparse'
        if len(g) >= 4 and all(v > 0 for v in vals):
            lv = [math.log10(v) for v in vals]; my2 = sum(lv) / n
            a2 = sum((x - mx) * (y - my2) for x, y in zip(ps, lv)) / sxx; b2 = my2 - a2 * mx
            if max(abs(y - (a2 * x + b2)) for x, y in zip(ps, lv)) <= 0.02 and abs(lv[-1] - lv[0]) >= 1:
                return 'log'
        if len(g) >= 4:
            for sub in (g[1:], g[:-1]):
                if arith(sub, pos) in ('linear', 'linear_sparse'):
                    # grill-3 Q2: if the VALUES of the full run are still one exact progression, only the end label's
                    # position is off (16: '0' printed 6 pt above its tick slot for clearance) - a linear axis with a
                    # nudged end label, not a break
                    if max(dv) - min(dv) <= 0.01 * abs(dv[0]) + 1e-9:
                        return 'linear_nudged'
                    return 'broken'
            # break in the middle (3: 150..400 // 650 700; 130: 15 30 // 60 75): two runs of >= 2 labels with the same
            # value step (1%) and the same position step (1.5 pt); the jump between them is larger than one step
            for k in range(2, len(g) - 1):
                A, B = g[:k], g[k:]
                sa = [b['v'] - a['v'] for a, b in zip(A, A[1:])] + [b['v'] - a['v'] for a, b in zip(B, B[1:])]
                pa = [b[pos] - a[pos] for a, b in zip(A, A[1:])] + [b[pos] - a[pos] for a, b in zip(B, B[1:])]
                if max(sa) - min(sa) <= 0.01 * abs(sa[0]) and max(pa) - min(pa) <= 4.0                         and abs(B[0]['v'] - A[-1]['v']) > 1.01 * abs(sa[0]):
                    return 'broken'
        return False

    def cluster(key, tol):
        out = []
        for d in sorted(nums, key=lambda d: d[key]):
            if out and abs(d[key] - out[-1][-1][key]) <= tol:
                out[-1].append(d)
            else:
                out.append([d])
        return out

    yax = []
    for key in ('r', 'l', 'cx'):
        for g in cluster(key, 1.5):
            if arith(g, 'cy') and not any(set(id(x) for x in g) & set(id(x) for x in h) for h in yax):
                yax.append(g)
    def no_years(g):
        return [d for d in g if not (float(d['v']).is_integer() and 1900 <= d['v'] <= 2100 and not d['pct'])]
    xax = [no_years(g) for g in cluster('y', 0.5) if arith(no_years(g), 'cx')]

    def tick_near(g, vertical):
        n = 0
        for d in g:
            for l in ticks:
                a, b = l['pts']
                if vertical and abs(a[1] - b[1]) < 0.3 and abs(a[1] - d['cy']) < 2.5:
                    n += 1; break
                if not vertical and abs(a[0] - b[0]) < 0.3 and abs(a[0] - d['cx']) < 2.5:
                    n += 1; break
        return n >= len(g) - 1

    def upward(g):  # a value axis increases upward; row numbers / ranks in a table increase downward (36, 118)
        g2 = sorted(g, key=lambda d: d['cy'])
        return g2[0]['v'] > g2[-1]['v']
    yax = [g for g in yax if upward(g) and (len(g) >= 4 or tick_near(g, True))]
    xax = [g for g in xax if len(g) >= 4 or tick_near(g, False)]
    # grill-3 Q2: evidence a real axis has. A run of numbers that is only roughly regular (any scale other than
    # linear / linear_nudged) is an axis only with tick marks at >= n-1 labels; a 'broken' scale also needs a break
    # mark (white zig-zag polygon) in the chart. A horizontal chart has no y value axis (241, 249: bar-end labels).
    # Rejects 116 y (side column), 220 x (YoY data row), 241 y, 249 y.
    has_break = any(p['k'] == 'poly' and p.get('fill') == 'FFFFFF' and len(p['pts']) >= 4
                    and not all(abs(a[0] - b[0]) < 0.3 or abs(a[1] - b[1]) < 0.3 for a, b in zip(p['pts'], p['pts'][1:]))
                    for p in prims)
    def evidenced(g, pos, vertical):
        sc = arith(g, pos)
        if sc in ('linear', 'linear_nudged'):
            return True
        if sc == 'broken':
            return has_break
        return tick_near(g, vertical)
    yax = [g for g in yax if evidenced(g, 'cy', True) and ctype not in HORIZONTAL_TYPES]
    xax = [g for g in xax if evidenced(g, 'cx', False)]
    BROKEN3 = set()
    # grill-4 Q11: a 3-label broken axis (161 x: '0' | '10' // '40%'). Three monotonic numbers on one row (column), and
    # a break mark (white parallelogram) on that row between labels k and k+1, beyond which the value jumps by more
    # than the step of the run before it. The 3-label run is too short for arith(), so it is tested here.
    brk_polys = [p for p in prims if p['k'] == 'poly' and p.get('fill') == 'FFFFFF' and len(p['pts']) >= 4
                 and not all(abs(a[0] - b[0]) < 0.3 or abs(a[1] - b[1]) < 0.3 for a, b in zip(p['pts'], p['pts'][1:]))]
    def broken3(g, pos, other):
        if len(g) != 3 or not brk_polys:
            return False
        g = sorted(g, key=lambda d: d[pos])
        v = [d['v'] for d in g]
        if not (v[0] < v[1] < v[2] or v[0] > v[1] > v[2]):
            return False
        oc = sum(d[other] for d in g) / 3
        for p in brk_polys:
            ps_ = [q[0] if pos == 'cx' else q[1] for q in p['pts']]; os_ = [q[1] if pos == 'cx' else q[0] for q in p['pts']]
            c = sum(ps_) / len(ps_)
            if abs(sum(os_) / len(os_) - oc) > 14:
                continue
            for k in (0, 1):
                if g[k][pos] < c < g[k + 1][pos]:
                    other_k = 1 - k  # the unbroken gap
                    a_, b_ = (g[0], g[1]) if k == 1 else (g[1], g[2])
                    step = abs(b_['v'] - a_['v']) / max(abs(b_[pos] - a_[pos]), 1e-6)
                    jump = abs(g[k + 1]['v'] - g[k]['v']) / max(abs(g[k + 1][pos] - g[k][pos]), 1e-6)
                    if jump > 1.2 * step:
                        return True
        return False
    have = {id(d) for g in xax + yax for d in g}
    for g in cluster('y', 0.5):
        g = no_years(g)
        if broken3(g, 'cx', 'cy') and not any(id(d) in have for d in g):
            xax.append(g); BROKEN3.add(id(g))
    for g in cluster('r', 1.5):
        if broken3(g, 'cy', 'cx') and not any(id(d) in have for d in g) and ctype not in HORIZONTAL_TYPES:
            yax.append(g); BROKEN3.add(id(g))
    # grill-4 Q3: every axis entry says where it sits against the plot and whether its values run backwards.
    # plot = bbox of the data shapes (big); with none, the chart box middle. x: labels above the plot top -> 'top'.
    # y: labels right of the plot's right edge -> 'right'. reversed: values fall in reading direction (149, 96 x).
    if big:
        px0 = min(s['b'][0] for s in big); px1 = max(s['b'][0] + s['b'][2] for s in big)
        py0 = min(s['b'][1] for s in big); py1 = max(s['b'][1] + s['b'][3] for s in big)
    else:
        px0, px1, py0, py1 = Wc / 2, Wc / 2, Hc / 2, Hc / 2
    for g in yax:
        o = sorted(g, key=lambda d: -d['cy'])
        cx = sum(d['cx'] for d in g) / len(g)
        F.setdefault('value_axis_y', []).append(dict(n=len(g), scale='broken' if id(g) in BROKEN3 else arith(g, 'cy'), pct=max(g, key=lambda d: d['v'])['pct'], ticks=tick_near(g, True),
                                                     values=[d['t']['text'] for d in o],
                                                     position='right' if cx > px1 else 'left',
                                                     reversed=o[0]['v'] > o[-1]['v']))
    for g in xax:
        o = sorted(g, key=lambda d: d['cx'])
        cy = sum(d['cy'] for d in g) / len(g)
        e = dict(n=len(g), scale='broken' if id(g) in BROKEN3 else arith(g, 'cx'), pct=max(g, key=lambda d: d['v'])['pct'], ticks=tick_near(g, False),
                 values=[d['t']['text'] for d in o], position='top' if cy < py0 else 'bottom',
                 reversed=o[0]['v'] > o[-1]['v'])
        if ctype == 'marimekko':
            e['meaning'] = 'column_width'  # a marimekko x axis measures column widths (112, 278), not values
        F.setdefault('value_axis_x', []).append(e)

    # ---- axis break
    brk = [p for p in prims if p['k'] == 'poly' and p['fill'] == 'FFFFFF' and len(p['pts']) >= 4
           and not all(abs(a[0] - b[0]) < 0.3 or abs(a[1] - b[1]) < 0.3 for a, b in zip(p['pts'], p['pts'][1:]))]
    if brk:
        F['axis_break'] = dict(count=len({tuple(map(lambda q: round(q, 1), p['pts'][0])) for p in brk}),
                               style='zigzag' if len(brk[0]['pts']) > 4 else 'parallelogram', idx=[p['i'] for p in brk])

    # ---- arrows: a filled triangle (3 distinct vertices, bbox <= 14 pt) drawn right after a line/drawpath whose end
    # point lies within 2.5 pt of the triangle. Stand-alone small triangles (>= 3, bbox <= 9 pt) next to text are
    # indicator_triangles (up/down markers in a side column). Diamonds (4 vertices) are scatter/gantt markers.
    arrows, tri = [], []
    def distinct(pts):
        out = []
        for q in pts:
            if not any(abs(q[0] - r[0]) < 0.05 and abs(q[1] - r[1]) < 0.05 for r in out):
                out.append(q)
        return out
    for i, p in enumerate(prims):
        if p['k'] in ('fillpath', 'poly') and p.get('fill') not in ('FFFFFF', None):
            pts = distinct(p['pts'] if p['k'] == 'poly' else [q for s in p['subpaths'] for q in s['pts']])
            if len(pts) != 3:
                continue
            b = bbox_pts(pts)
            if b[2] > 14 or b[3] > 14:
                continue
            prev = prims[i - 1] if i else None
            is_arrow = False
            if prev and prev['k'] in ('line', 'drawpath'):
                pp = prev['pts'] if prev['k'] == 'line' else [q for s in prev['subpaths'] for q in s['pts']]
                a, z = pp[-2] if len(pp) >= 2 else pp[0], pp[-1]
                if b[0] - 2.5 <= z[0] <= b[0] + b[2] + 2.5 and b[1] - 2.5 <= z[1] <= b[1] + b[3] + 2.5:
                    dx, dy = abs(a[0] - z[0]), abs(a[1] - z[1])
                    kind = 'bracket' if len(pp) >= 3 else ('vertical' if dx < 0.5 else 'horizontal' if dy < 0.5 else 'sloped')
                    arrows.append(dict(kind=kind, color=p['fill'], i=p['i'])); is_arrow = True
            if not is_arrow and b[2] <= 9 and b[3] <= 9:
                tri.append(dict(color=p['fill'], up=sum(q[1] for q in pts) / 3 > b[1] + b[3] / 2, i=p['i']))
    if arrows:
        F['arrows'] = dict(count=len(arrows), kinds=dict(collections.Counter(a['kind'] for a in arrows)),
                           colors=sorted({a['color'] for a in arrows}), idx=[a['i'] for a in arrows])
    gl = [t for t in texts if any(ch in t['text'] for ch in '▲▼►◄')]
    if gl:  # up/down indicators drawn as coloured glyph strings (slide 7), not as paths
        F['indicator_triangles'] = dict(count=len(gl), drawn_as='glyph', colors=dict(collections.Counter(t['color'] for t in gl)),
                                        idx=[t['i'] for t in gl])
    elif len(tri) >= 3 and ctype != 'gantt':
        F['indicator_triangles'] = dict(count=len(tri), colors=dict(collections.Counter(t['color'] for t in tri)),
                                        up=sum(t['up'] for t in tri), idx=[t['i'] for t in tri])

    # ---- legend: >= 2 small square-ish swatches (rect, circle, diamond/marker path; 2-14 pt, |w-h| < 1.2) each with a
    # string starting 0.5-12 pt to its right and vertically centred on it (+-4 pt)
    sw = []
    for p in prims:
        if p['k'] == 'rect':
            b = (p['x'], p['y'], p['w'], p['h']); kind = 'square'
        elif p['k'] == 'fillellipse':
            b = (p['x'], p['y'], p['w'], p['h']); kind = 'circle'
        elif p['k'] in ('fillpath', 'poly'):
            pts = p['pts'] if p['k'] == 'poly' else [q for sp in p['subpaths'] for q in sp['pts']]
            if not pts:
                continue
            b = bbox_pts(pts); kind = 'circle' if p.get('curved') else 'marker'
        else:
            continue
        if p.get('fill') in ('FFFFFF', None) or not (2 <= b[2] <= 14 and abs(b[2] - b[3]) < 1.2):
            continue
        x, y, w, h = b
        for t in texts:
            tb = text_box(t)
            if tb and 0.5 <= tb[0] - (x + w) <= 12 and abs((tb[1] + tb[3] / 2) - (y + h / 2)) <= 4:
                sw.append((dict(b=b, i=p['i'], kind=kind), t)); break
    for l in prims:
        if l['k'] != 'line' or len(l['pts']) != 2 or l['color'] in ('FFFFFF', None):
            continue
        (ax, ay), (bx, by) = l['pts']
        if abs(ay - by) > 0.3 or not 6 <= abs(bx - ax) <= 25:
            continue
        for t in texts:
            tb = text_box(t)
            if tb and -0.5 <= tb[0] - max(ax, bx) <= 6 and abs((tb[1] + tb[3] / 2) - ay) <= 3:
                sw.append((dict(b=(min(ax, bx), ay - 1, abs(bx - ax), 2), i=l['i'], kind='line_' + l['dash']), t)); break
    if ctype == 'gantt':
        sw = []  # gantt milestone markers + date strings mimic swatches; the gantt legend is a table row (hand tag)
    if len(sw) >= 2 or any(s['kind'].startswith('line') for s, _ in sw):
        plot = [s for s in big if s['b'][2] > 15 and s['b'][3] > 15]
        pos = 'inside'
        if plot:
            px0 = min(s['b'][0] for s in plot); px1 = max(s['b'][0] + s['b'][2] for s in plot)
            py0 = min(s['b'][1] for s in plot); py1 = max(s['b'][1] + s['b'][3] for s in plot)
            cx = sum(s['b'][0] for s, _ in sw) / len(sw); cy = sum(s['b'][1] for s, _ in sw) / len(sw)
            pos = 'right' if cx > px1 else 'left' if cx < px0 - 20 else 'bottom' if cy > py1 else 'top' if cy < py0 else 'inside'
        F['legend'] = dict(n=len(sw), position=pos, swatch=sorted({s['kind'] for s, _ in sw}), idx=[s['i'] for s, _ in sw])

    # ---- labels inside / above / at end
    def centre(t):
        tb = text_box(t)
        return (tb[0] + tb[2] / 2, tb[1] + tb[3] / 2) if tb else None
    inside = 0
    for t in texts:
        c = centre(t)
        if c and any(s['b'][0] <= c[0] <= s['b'][0] + s['b'][2] and s['b'][1] <= c[1] <= s['b'][1] + s['b'][3] for s in big):
            inside += 1
    if inside >= 3 or (ctype in POINT_TYPES and inside >= 1):
        # point charts: one label inside its bubble is already the option (244: McDonald's inside, the rest outside)
        F['labels_inside'] = dict(n=inside, share=round(inside / max(1, len(texts)), 2))
    rects = [s for s in big if s['k'] == 'rect']
    if ctype not in HORIZONTAL_TYPES and ctype not in POINT_TYPES and rects:
        stacks = collections.defaultdict(list)
        for s in rects:
            stacks[(round(s['b'][0]), round(s['b'][2]))].append(s)
        hit = 0
        for (x, w), ss in stacks.items():
            top = min(s['b'][1] for s in ss)
            for t in texts:
                c = centre(t)
                if c and x - 2 <= c[0] <= x + w + 2 and 0 <= top - (t['y'] + t['size_pt'] * 1.15) <= 18:
                    hit += 1; break
        if len(stacks) >= 2 and hit >= 0.5 * len(stacks):
            F['labels_above'] = dict(stacks=len(stacks), labelled=hit)
    if ctype in HORIZONTAL_TYPES and rects:
        rows = collections.defaultdict(list)
        for s in rects:
            rows[(round(s['b'][1]), round(s['b'][3]))].append(s)
        hit = 0
        for (y, h), ss in rows.items():
            end = max(s['b'][0] + s['b'][2] for s in ss)
            for t in texts:
                c = centre(t)
                if c and y - 2 <= c[1] <= y + h + 2 and 0 <= t['x'] - end <= 15:
                    hit += 1; break
        if len(rows) >= 2 and hit >= 0.5 * len(rows):
            F['labels_at_end'] = dict(rows=len(rows), labelled=hit)

    # ---- text styles
    rot = [t for t in texts if t['angle_deg']]
    if rot:
        F['rotated_text'] = dict(n=len(rot), angles=sorted({round(t['angle_deg']) for t in rot}),
                                 glyph_runs=sum(1 for t in rot if len(t['text'].strip()) == 1))
    for k, name in (('bold', 'bold_text'), ('underline', 'underlined_text'), ('italic', 'italic_text')):
        n = [t['text'] for t in texts if t[k]]
        if n:
            F[name] = dict(n=len(n), examples=n[:4])
    col = collections.Counter(t['color'] for t in texts if t['color'] not in ('000000', 'FFFFFF'))
    if col:
        F['colored_text'] = dict(colors=dict(col))
    nw = sum(1 for t in texts if t['color'] == 'FFFFFF')
    if nw:
        F['white_text'] = dict(n=nw)

    # ---- coloured solid pens
    cl = []
    for p in solid + [d for d in dpaths if d['dash'] == 'solid']:
        if p['color'] in ('000000', 'FFFFFF') or p['color'] is None:
            continue
        pts = p['pts'] if p['k'] == 'line' else [q for s in p['subpaths'] for q in s['pts']]
        tops = sum(1 for s in rects if any(abs(q[1] - s['b'][1]) < 1.0 and s['b'][0] - 1 <= q[0] <= s['b'][0] + s['b'][2] + 1 for q in pts))
        edge = any(s['fill'] == p['color'] and all(on_outline(q, s['b'], 0.8) for q in pts) for s in shapes)
        horiz = len(pts) == 2 and abs(pts[0][1] - pts[1][1]) < 0.3
        if p['k'] == 'drawpath' and tops >= 3:
            role = 'silhouette_outline'
        elif edge:
            role = 'shape_edge'      # pen in the fill colour along that shape's own outline (no visible effect)
        elif ctype == 'gantt' and p['width_pt'] >= 3:
            role = 'gantt_bar'       # gantt bars drawn as thick round-capped lines (135)
        elif ctype in POINT_TYPES and len(pts) == 2 and not horiz:
            role = 'trend_line'
        elif is_grey(p['color']):
            role = 'grey_line'
        elif len(pts) >= 3 or ctype in ('line', 'combo_column_line'):
            role = 'series_line'
        elif horiz and sum(1 for o in solid if o['color'] == p['color'] and len(o['pts']) == 2 and abs(o['pts'][0][1] - o['pts'][1][1]) < 0.3) >= 3:
            role = 'marker_series'   # short solid coloured dash per category (204 forecast, 257)
        else:
            role = 'other'
        cl.append(dict(color=p['color'], width_pt=round(p['width_pt'], 2), role=role, n_pts=len(pts)))
    if cl:
        agg = collections.Counter((c['color'], c['width_pt'], c['role']) for c in cl)
        F['colored_lines'] = [dict(color=c, width_pt=w, role=r, count=n) for (c, w, r), n in agg.items()]
        if any(c['role'] == 'grey_line' for c in cl):
            F['grey_lines'] = dict(count=sum(1 for c in cl if c['role'] == 'grey_line'))

    # ---- curves
    cur = sum(1 for p in prims if p['k'] in ('fillpath', 'drawpath') and p.get('curved')) + \
        sum(1 for p in prims if p['k'] in ('fillellipse', 'drawellipse'))
    if cur:
        F['curves'] = dict(n=cur)

    # ---- leader lines: a solid dark line (2 pts) or open drawpath (elbow), not an axis/tick, one end inside or on the
    # outline of a data shape, the other end outside every data shape and within 8 pt of a string. Gantt excluded
    # (its header/today lines touch bars and dates by construction).
    ld = []
    def inside_or_on(e):
        return any(s['b'][0] - 1.5 <= e[0] <= s['b'][0] + s['b'][2] + 1.5 and s['b'][1] - 1.5 <= e[1] <= s['b'][1] + s['b'][3] + 1.5 for s in shapes if s['fill'] != '000000')
    def strictly_out(e):
        return not any(s['b'][0] - 0.5 <= e[0] <= s['b'][0] + s['b'][2] + 0.5 and s['b'][1] - 0.5 <= e[1] <= s['b'][1] + s['b'][3] + 0.5 for s in big)
    cands = [(l, l['pts'], 'straight') for l in blk if l not in axis_lines and l not in ticks]
    cands += [(d, [q for sp in d['subpaths'] for q in sp['pts']], 'elbow') for d in dpaths
              if d['dash'] == 'solid' and not d['curved'] and not any(sp['closed'] for sp in d['subpaths'])]
    styles = collections.Counter()
    if ctype != 'gantt':
        for l, pts, style in cands:
            if len(pts) < 2 or seglen(pts) < 3 or seglen(pts) > 0.25 * max(Wc, Hc):
                continue
            ends = (pts[0], pts[-1])
            for e_in, e_out in (ends, ends[::-1]):
                if inside_or_on(e_in) and (strictly_out(e_out) or style == 'elbow'):
                    hit = False
                    for t in texts:
                        tb = text_box(t)
                        if tb and tb[0] - 8 <= e_out[0] <= tb[0] + tb[2] + 8 and tb[1] - 8 <= e_out[1] <= tb[1] + tb[3] + 8:
                            hit = True; break
                    if hit:
                        ld.append(l['i']); styles[style if len(pts) <= 2 or style == 'elbow' else 'polyline'] += 1
                        break
    if ld:
        F['leader_lines'] = dict(count=len(ld), styles=dict(styles), idx=ld)
    # segment_order_varies (grill Q2): stacked types only. Group data rects into stacks (same x for vertical, same y
    # for horizontal); if any two fills appear in opposite relative order in two stacks, the per-stack segment order
    # differs, and a series x stacks matrix cannot rebuild the chart. details: stacks, conflicting fill pairs
    STACKED = ('bar_horizontal_stacked', 'bar_horizontal_stacked_100', 'stacked_column', 'stacked_column_100',
               'marimekko', 'bar_mekko', 'stacked_column_breakout', 'stacked_bar_mekko')
    if ctype in STACKED:
        # round 3 (grill-2 Q1): the series key of a segment is its NAME, not its colour. Name = the non-numeric words of
        # the strings whose centre lies inside the segment ("Other 930 (16%)" -> "Other"; "Russian"+"Federation"+
        # "698 (71%)" -> "Russian Federation"); else the legend entry of that fill; else the fill. Pairs of one key
        # with itself are never conflicts. A fill that repeats inside one stack is reported as fill_repeats_in_stack
        # (colour is then a per-segment attribute, not a series identity: one hue per column, slides 1, 6, 33, 283).
        hor = ctype.startswith('bar_horizontal')  # stacked_bar_mekko (12) is vertical
        leg_name = {}
        for s_, t_ in sw:
            for q in prims:
                if q['i'] == s_['i'] and q.get('fill'):
                    leg_name.setdefault(q['fill'], t_['text'].strip())
        def seg_name(q):
            words = []
            for t in sorted(texts, key=lambda t: (round(t['y']), t['x'])):
                c = centre(t)
                if c and q['x'] <= c[0] <= q['x'] + q['w'] and q['y'] <= c[1] <= q['y'] + q['h']:
                    words += t['text'].replace('(', ' ').replace(')', ' ').split()
            # drop the value tail only (numbers / % / punctuation at the end); a leading number is part of a name
            # ("3 Series 12%" -> "3 Series")
            while words and (parse_num(words[-1]) is not None or re.fullmatch(r'[-+%$€£.,]+', words[-1])):
                words.pop()
            return ' '.join(words) or None
        groups = collections.defaultdict(list)
        for q in prims:
            if q['k'] == 'rect' and q['fill'] not in ('FFFFFF', None) and q['w'] > 2 and q['h'] > 2:
                groups[round(q['y'] if hor else q['x'])].append(q)
        seen, conflicts, repeats, srcs = set(), set(), set(), collections.Counter()
        for g in groups.values():
            g.sort(key=(lambda r: r['x']) if hor else (lambda r: -r['y']))
            fills = collections.Counter(r['fill'] for r in g)
            repeats |= {f for f, n in fills.items() if n > 1}
            o = []
            for r in g:
                nm = seg_name(r)
                if nm:
                    o.append(('name', nm)); srcs['name'] += 1
                elif r['fill'] in leg_name:
                    o.append(('legend', leg_name[r['fill']])); srcs['legend'] += 1
                else:
                    o.append(('fill', r['fill'])); srcs['fill'] += 1
            for a in range(len(o)):
                for b in range(a + 1, len(o)):
                    if o[a] == o[b]:
                        continue
                    if (o[b], o[a]) in seen:
                        conflicts.add((o[b][1], o[a][1]))
                    seen.add((o[a], o[b]))
        if repeats:
            F['fill_repeats_in_stack'] = dict(fills=sorted(repeats))
        if conflicts:
            F['segment_order_varies'] = dict(stacks=len(groups), key_sources=dict(srcs), n_conflicts=len(conflicts),
                                             conflicts=sorted(conflicts)[:6])
    # hairline_bar (grill Q3 scan): a bar/segment too small for a visible rect is drawn as one solid 1 pt line in a
    # series colour (not black/white/grey), axis-parallel, shorter than 25% of the chart extent
    hl = [q for q in prims if q['k'] == 'line' and q['dash'] == 'solid' and q['color'] not in ('000000', 'FFFFFF')
          and not is_grey(q['color']) and abs(q['width_pt'] - 1.0) < 0.05 and len(q['pts']) == 2
          and (abs(q['pts'][0][0] - q['pts'][1][0]) < 0.01 or abs(q['pts'][0][1] - q['pts'][1][1]) < 0.01)
          and seglen(q['pts']) < 0.25 * max(Wc, Hc)]
    if hl:
        F['hairline_bar'] = dict(count=len(hl), colors=sorted({q['color'] for q in hl}))
    # silhouette_outline (grill-2 Q2; renamed from top_outline): an open, solid, non-white, uncurved DrawPath of
    # >= 6 points whose segments are all axis-parallel and whose horizontal runs sit on data rect tops (>= 2 runs).
    # Subpaths: [0] the stepped line along the stack tops, [1] the drop at the right edge to the baseline,
    # [2] (only with negative stacks) the stepped line along the stack bottoms. edges = top_right | top_right_bottom.
    for q in dpaths:
        if q['dash'] != 'solid' or q.get('curved'):
            continue
        sps = q['subpaths']; pts = [r for sp in sps for r in sp['pts']]
        if len(pts) < 6 or any(sp['closed'] for sp in sps):
            continue
        if not all(abs(a[0] - b[0]) < 0.05 or abs(a[1] - b[1]) < 0.05 for sp in sps for a, b in zip(sp['pts'], sp['pts'][1:])):
            continue
        top = bot = 0
        for sp in sps:
            for a, b in zip(sp['pts'], sp['pts'][1:]):
                if abs(a[1] - b[1]) < 0.05 and abs(a[0] - b[0]) > 0.5:
                    xm = (a[0] + b[0]) / 2
                    on = [r for r in rects if r['b'][0] - 0.5 <= xm <= r['b'][0] + r['b'][2] + 0.5]
                    if any(abs(r['b'][1] - a[1]) < 1.0 for r in on): top += 1
                    elif any(abs(r['b'][1] + r['b'][3] - a[1]) < 1.0 for r in on): bot += 1
        if top >= 2:
            F['silhouette_outline'] = dict(color=q['color'], width_pt=round(q['width_pt'], 2),
                                           edges='top_right_bottom' if bot >= 2 else 'top_right',
                                           subpaths=len(sps), idx=[q['i']])
            break
    if 'quadrant_dividers' in F and ('value_axis_x' in F or 'value_axis_y' in F):
        F['crosshair_lines'] = F.pop('quadrant_dividers')  # midpoint lines on a value-scaled plot are data-value lines
    return F


def load_types():
    """slide -> list of sub-chart types in EMF order (single-chart slides: [chart_type])."""
    rows = {}
    for line in open(os.path.join(W, 'src', 'catalog_data.txt'), encoding='utf-8'):
        line = line.rstrip('\n')
        if not line or line.startswith('#'):
            continue
        s, t, v, f, sub = line.split('|')[:5]
        sub = [x.split('{')[0] for x in sub.split(';') if x]
        rows[int(s)] = sub or [t]
    return rows


if __name__ == '__main__':
    pics = json.load(open(os.path.join(W, '_chart_pictures.json')))
    types = load_types()
    order = {s['slide']: [p['emf'] for p in s['pictures']] for s in pics}  # XML order == sub_charts order
    out = {}
    for s in pics:
        n = s['slide']
        for p in s['pictures']:
            emf = p['emf']
            idx = order[n].index(emf) if emf in order[n] else 0
            ct = types[n][idx] if idx < len(types[n]) else types[n][0]
            prims = dedupe_texts(json.load(open(os.path.join(W, '_prims', emf + '.json')))['prims'])  # grill-3 Q3
            F = derive(prims, p['box_emu'], ct)
            out[emf] = dict(slide=n, chart_type=ct, features=sorted(F), details=F)
    json.dump(out, open(os.path.join(W, '_derived_features.json'), 'w', encoding='utf-8'), indent=1, ensure_ascii=False)
    c = collections.Counter(f for v in out.values() for f in v['features'])
    print('charts', len(out))
    for k, v in sorted(c.items(), key=lambda x: -x[1]):
        print(f'  {k:20s} {v}')
