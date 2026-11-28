"""src/gen/bubble_scatter.py - Generate builder for the x-y family: bubble and scatter (ADR-0001 native shapes).

Input: one `xy` record per chart (schema and a real example: gen_status/bubble_scatter.md, section "How to use").
  * job.chart['xy'] when the caller supplies it (new data), else
  * bubble_scatter_data.DATA[slide][chart]: the gallery's own user-level inputs (bubble_scatter_extract.clean): values in
    data units (x_value / y_value / size), strings, styles, pens by role, a label SIDE per point (inside, above, below,
    left, right, leader). No EMF position, size, draw order or per-label offset (picture_test guard, ADR-0020).
Layout: every position comes from the measured the reference tool rules in bubble_scatter_layout (plot area margins, tick, title,
size key, legend, break glyph) and the data. There is no given / trace mode.

Rules for data the gallery never shows (new data):
  * axes missing or partial: min / max from the data, padded so every bubble fits, nice ticks (common.nice_ticks),
    tick text from axes.<a>.format or the inferred format of the given tick texts (common.fmt_value);
  * a user axis with min == max, a log axis with min <= 0, or a point that would land off the slide raises InputError
    (a clear message instead of a deck PowerPoint cannot open);
  * size <= 0 (or a zero bubble scale): the bubble is not drawn and its label is suppressed (warning);
  * point labels follow B1: inside when the block fits (text colour from common.text_color), else the first free side
    (the given `side` first, then below, above, right, left), else a leader to the first free diagonal, else
    suppressed; each candidate is tested against placed labels, other points, tick labels, axis titles, legend and size
    key; lines wider than 110 pt wrap to 2 lines;
  * legend lines wider than the space right of the plot wrap (common.wrap).
Warnings are collected in job.chart['_warnings'] (and printed when BS_VERBOSE=1).
"""
import os, sys, math, copy
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import common as C                 # noqa: E402
import bubble_scatter_layout as BL  # noqa: E402
import layout as LY             # noqa: E402
import bubble_scatter_furniture as FU   # noqa: E402

FAMILY = 'bubble_scatter'
TYPES = {'bubble', 'scatter'}
SCATTER_DRAWS = 3          # the reference tool draws every scatter marker 3 times (all 9 gallery scatter charts)
BREAK_DRAWS = 2            # and every axis break glyph twice (all 8 charts with a break)
MAX_BUBBLE_H = 0.35        # largest bubble diameter / chart height allowed when the scale comes from a size key value
DEFAULT_BUBBLE_H = 0.20    # largest bubble diameter / chart height when nothing sets the scale (gallery: 0.12 .. 0.22)
LABEL_WRAP_PT = 110.0
INSIDE_GIVEN_K = 1.2       # a label the user put `inside` may reach 1.2 x the radius (the reference tool centres it even when it touches the edge)


class InputError(ValueError):
    pass


def _data_for(job):
    if job.chart.get('xy'):
        return job.chart['xy']
    import bubble_scatter_data as D
    k = next((i for i, c in enumerate(job.page.get('charts', [])) if c is job.chart), None)
    if k is None:
        k = next(i for i, c in enumerate(job.page.get('charts', [])) if c.get('placement_emu') == job.chart.get('placement_emu'))
    return D.DATA[str(job.page['slide'])][str(k)]


def _st(rec, default):
    if not rec:
        return default
    return default.but(face=(rec.get('font') or default.face).upper(), size=float(rec.get('size_pt') or default.size),
                       bold=bool(rec.get('bold', default.bold)), italic=bool(rec.get('italic', default.italic)),
                       underline=bool(rec.get('underline', default.underline)), color=rec.get('color') or default.color)


def _pen(p, default_w=1.27):
    p = dict(p or {})
    p.setdefault('color', '000000'); p.setdefault('width_pt', default_w); p.setdefault('dash', 'solid')
    return p


def _num(v):
    try:
        f = float(v)
    except (TypeError, ValueError):
        return None
    return f if math.isfinite(f) else None


# ------------------------------------------------------------------------------------------------ input normalising
def normalise(xy, warn):
    """copy of xy with points validated, series colours and point.label shortcuts resolved."""
    xy = copy.deepcopy(xy)
    kind = xy.get('kind') or 'bubble'
    if kind not in TYPES:
        raise InputError('kind must be bubble or scatter, not %r' % kind)
    xy['kind'] = kind
    ser = {s.get('name'): s for s in xy.get('series', []) or []}
    for a in ('x', 'y'):                                  # shortcuts: a title given as a string, an axis as None
        A = (xy.get('axes') or {}).get(a)
        if A is None:
            continue
        if isinstance(A.get('title'), str):
            A['title'] = dict(lines=[A['title']])
        elif isinstance(A.get('title'), (list, tuple)):
            A['title'] = dict(lines=list(A['title']))
    pts = []
    for j, p in enumerate(xy.get('points', []) or []):
        p = dict(p)
        p['_j'] = j
        p['x'] = _num(p.get('x_value', p.get('x')))
        p['y'] = _num(p.get('y_value', p.get('y')))
        if p['x'] is None or p['y'] is None:
            warn('point %d has no numeric x / y: skipped' % j)
            p['_skip'] = True
        if not p.get('color'):
            s = ser.get(p.get('series'))
            p['color'] = (s or {}).get('color') or C.DEFAULT_SERIES[(list(ser).index(p['series']) if p.get('series') in ser else 0) % len(C.DEFAULT_SERIES)]
        p['color'] = str(p['color']).lstrip('#').upper()
        if kind == 'bubble':
            sz = _num(p.get('size'))
            if sz is None or sz <= 0:
                warn('point %d: size %r -> bubble not drawn, label suppressed' % (j, p.get('size')))
                p['_skip'] = True
            p['size'] = sz
        pts.append(p)
    xy['points'] = pts
    labels = list(xy.get('labels', []) or [])
    for j, p in enumerate(pts):
        if p.get('label'):
            lines = p['label'] if isinstance(p['label'], list) else [str(p['label'])]
            labels.append(dict(lines=lines, point=j, side=p.get('label_side', 'auto'), style=p.get('label_style')))
    xy['labels'] = labels
    if xy.get('legend') is False:
        xy['legend'] = []
    elif not xy.get('legend') and len(ser) > 1:
        xy['legend'] = [dict(color=str(s.get('color') or C.DEFAULT_SERIES[k % len(C.DEFAULT_SERIES)]).lstrip('#').upper(),
                             marker='circle' if kind == 'bubble' else 'square', lines=[str(n)]) for k, (n, s) in enumerate(ser.items())]
    return xy


# ------------------------------------------------------------------------------------------------ context
class Ctx:
    def __init__(self, job, xy):
        self.job, self.xy = job, xy
        self.warnings = []
        self.inside_els = {}      # point index -> the label shapes drawn inside it (moved behind the next bubble, as the reference tool)
        self.anchor = {}          # point index -> the last shape of its bubble
        self.W, self.H = job.w_pt, job.h_pt
        s = xy.get('style') or {}
        self.st = C.TextStyle(face=(s.get('font') or job.font().face).upper(), size=float(s.get('label_pt') or job.font().size))
        ax = xy.setdefault('axes', {})
        for a in ('x', 'y'):
            ax.setdefault(a, {})
        self.validate_user_axes()
        self.plot = self.plot_box()
        self.d_scale = self.bubble_scale()
        self.finish_axes()
        self.sx, self.sy = BL.scales(xy, self.plot)

    def warn(self, msg):
        self.warnings.append(msg)

    def pt(self, x, y):
        X, Y = self.sx(x), self.sy(y)
        if not (-2 * self.W <= X <= 3 * self.W and -2 * self.H <= Y <= 3 * self.H):
            raise InputError('value (%r, %r) maps to (%.0f, %.0f) pt, far outside the chart box: check axes min / max' % (x, y, X, Y))
        return X, Y

    def axis_style(self, a):
        return _st(self.xy['axes'][a].get('label_style'), self.st)

    def has_marks(self, a):
        return bool(self.xy['axes'][a].get('tick_mark'))

    def tick_out(self, a):
        tm = self.xy['axes'][a].get('tick_mark') or {}
        if tm.get('out') is not None:                    # a user option; the gallery data never carries it
            return float(tm['out'])
        pen = ((tm.get('pen') or {}).get('width_pt') if tm else None)
        return BL.tick_out(self.H, bool(tm), pen, self.axis_style(a).face)

    # ---- validation of what the user gave
    def validate_user_axes(self):
        for a in ('x', 'y'):
            A = self.xy['axes'][a]
            lo, hi = _num(A.get('min')), _num(A.get('max'))
            if lo is not None and hi is not None:
                if hi == lo:
                    raise InputError('axis %s: min == max (%r); give a range or leave both out' % (a, lo))
                # max < min is a reversed axis (gallery 96, 149): allowed
            segs = A.get('segments')
            if segs:
                ok = isinstance(segs, (list, tuple)) and len(segs) >= 2 and all(
                    isinstance(q, (list, tuple)) and len(q) == 2 and _num(q[0]) is not None and _num(q[1]) is not None for q in segs)
                if not ok:
                    raise InputError('axis %s: segments must be a list of at least two [from, to] ranges' % a)
                if A.get('scale') == 'log' and any(min(q) <= 0 for q in segs):
                    raise InputError('axis %s: a log scale needs positive segments' % a)
                sg = [(float(q[0]), float(q[1])) for q in segs]
                if sum(h - l for l, h in sg) == 0 or any((h2 - l2) * (sg[-1][1] - sg[0][0]) < 0 for l2, h2 in sg if h2 != l2):
                    raise InputError('axis %s: segments must all run in the same direction' % a)
                if any((sg[i + 1][0] - sg[i][1]) * (sg[-1][1] - sg[0][0]) < 0 for i in range(len(sg) - 1)):
                    raise InputError('axis %s: segments must follow each other along the axis' % a)
            if A.get('scale') == 'log':
                vals = [p[a] for p in self.xy['points'] if not p.get('_skip')]
                if (lo is not None and lo <= 0) or any(v <= 0 for v in vals):
                    raise InputError('axis %s: a log scale needs min > 0 and positive values' % a)

    # ---- plot area: the reference-tool default margins, widened only when new data would not fit the chart box
    def plot_box(self):
        W, H = self.W, self.H
        lay = LY.compute(self.job.chart, page=self.job.page)   # ADR-0022: the user's plot_area, read only through layout.py
        if lay.given['plot_area']:
            x0, y0, w, h = lay.plot
            if w < 80 or h < 60:
                raise InputError('plot_area %.0f x %.0f pt is too small for a chart' % (w, h))
            return (x0, y0, w, h)
        x0, y0, w, h = BL.plot_box_default(W, H)
        x1, y1 = x0 + w, y0 + h
        ax = self.xy['axes']
        yst = self.axis_style('y')
        yt = [t.get('text') or '' for t in ax['y'].get('ticks', []) if t.get('label', True)]
        if yt:
            need = max(C.text_width(t, yst) for t in yt) + self.tick_out('y') + BL.Y_TICK_GAP + 2.0
            x0 = max(x0, need)
        right_need = 0.0
        if self.xy.get('size_key'):
            right_need = BL.SIZE_KEY_DX + BL.SIZE_KEY_H * H + 2.0
        if self.xy.get('legend'):
            right_need = max(right_need, BL.LEGEND_DX + BL.LEGEND_CELL_H * H + C.LEG_TEXT_GAP + 64.0)
        x1 = min(x1, W - right_need) if right_need else x1
        xst = self.axis_style('x')
        xti = ax['x'].get('title')
        if xti:
            tst = _st(xti.get('style'), self.st)
            room = (H - BL.X_TITLE_FROM_BOTTOM - (len(xti['lines']) - 1) * C.line_pitch(tst) - C.metrics(tst)[1]
                    - BL.X_TITLE_MIN_GAP - C.line_pitch(xst) - BL.X_TICK_GAP - self.tick_out('x'))
            y1 = min(y1, room)
        if x1 - x0 < 80 or y1 - y0 < 60:
            raise InputError('chart box %.0f x %.0f pt leaves no room for the plot (labels / legend too wide)' % (W, H))
        return (x0, y0, x1 - x0, y1 - y0)

    # ---- bubble diameters
    def bubble_scale(self):
        """(value, diameter_pt): a bubble of size `value` has diameter `diameter_pt`; area is proportional to size."""
        xy = self.xy
        if xy['kind'] != 'bubble':
            return None
        bs = xy.get('bubble_scale') or {}
        sk = xy.get('size_key') or {}
        sizes0 = [p['size'] for p in xy['points'] if not p.get('_skip') and p.get('size')]
        if bs.get('ref') == 'size_key' or (not bs and _num(sk.get('value'))):
            v = _num(sk.get('value'))
            if v and v > 0:
                d = self.key_diameter()
                if sizes0 and d * math.sqrt(max(sizes0) / v) > MAX_BUBBLE_H * self.H:
                    d2 = MAX_BUBBLE_H * self.H / math.sqrt(max(sizes0) / v)
                    self.warn('size_key.value %g makes the largest bubble %.0f%% of the chart height; capped at %.0f%% '
                              '(check the key value)' % (v, 100 * d * math.sqrt(max(sizes0) / v) / self.H, 100 * MAX_BUBBLE_H))
                    d = d2
                return v, d
        v = _num(bs.get('value'))
        if v and v > 0:
            if _num(bs.get('diameter_pt')):
                d = float(bs['diameter_pt'])
            elif _num(bs.get('diameter_h')):
                d = float(bs['diameter_h']) * self.H
            else:
                d = DEFAULT_BUBBLE_H * self.H
            if d > 0:
                return v, d
            self.warn('bubble_scale diameter 0: bubbles not drawn')
            return None
        if bs:
            self.warn('bubble_scale value %r is not positive: using the largest bubble = %.2f H' % (bs.get('value'), DEFAULT_BUBBLE_H))
        sizes = [p['size'] for p in xy['points'] if not p.get('_skip')]
        return (max(sizes), DEFAULT_BUBBLE_H * self.H) if sizes else None

    def key_diameter(self):
        sk = self.xy.get('size_key') or {}
        return float(sk['diameter_pt']) if _num(sk.get('diameter_pt')) else BL.SIZE_KEY_H * self.H

    def diameter(self, p):
        if not self.d_scale:
            return 0.0
        v, d = self.d_scale
        return d * math.sqrt(max(p.get('size') or 0.0, 0.0) / v)

    def axis_ticks(self, a, vals, fmt):
        """tick records for `vals` in the user's number format. A format that prints two ticks the same (0 decimals on the
        steps 0.1, 0.2 ...) is never used as it is: a '%' format on fractions is scaled by 100 (format.scale), any other is
        given more decimals; either way a warning says so."""
        sc = float(fmt.get('scale', 1) or 1)

        def texts(f, scale):
            return [C.fmt_value(v * scale, {k: x for k, x in f.items() if k != 'scale'}) for v in vals]
        t = texts(fmt, sc)
        if len(set(t)) < len(t):
            if str(fmt.get('suffix') or '').strip() == '%' and 'scale' not in fmt and max(abs(v) for v in vals) <= 1.5:
                sc = 100.0
                t = texts(fmt, sc)
                self.warn("axis %s: the ticks %s .. %s are fractions with a '%%' suffix: shown x 100 (set format.scale to choose)" % (
                    a, vals[0], vals[-1]))
            dec = int(fmt.get('decimals', 0) or 0)
            f2 = dict(fmt)
            while len(set(t)) < len(t) and dec < 6:
                dec += 1
                f2['decimals'] = dec
                t = texts(f2, sc)
            if dec != int(fmt.get('decimals', 0) or 0):
                self.warn('axis %s: %d decimals print repeated ticks; used %d' % (a, int(fmt.get('decimals', 0) or 0), dec))
        return [dict(value=v, text=x) for v, x in zip(vals, t)]

    # ---- axes from the data when the user gave none
    def finish_axes(self):
        xy = self.xy
        pts = [p for p in xy['points'] if not p.get('_skip')]
        for a in ('x', 'y'):
            A = xy['axes'][a]
            lo, hi = _num(A.get('min')), _num(A.get('max'))
            ticks = A.get('ticks') or []
            tv = [t['value'] for t in ticks if _num(t.get('value')) is not None]
            log = A.get('scale') == 'log'
            segs = A.get('segments')
            if segs:
                if lo is None:
                    lo = A['min'] = float(segs[0][0])
                if hi is None:
                    hi = A['max'] = float(segs[-1][1])
                if not ticks:                          # a break: label the ends of every visible range
                    fmt = A.get('format') or {}
                    seen = []
                    for l_, h_ in segs:
                        for v_ in (l_, h_):
                            if v_ not in seen:
                                seen.append(v_)
                    A['ticks'] = ticks = [dict(value=v_, text=C.fmt_value(v_, fmt)) for v_ in seen]
            if lo is None or hi is None:
                vals = [p[a] for p in pts]
                if not vals:
                    vals = tv or [0.0, 1.0]
                dlo, dhi = min(vals), max(vals)
                if tv:
                    dlo, dhi = min(dlo, min(tv)), max(dhi, max(tv))
                if log:
                    dlo, dhi = math.log10(dlo), math.log10(dhi)
                if dhi == dlo:
                    self.warn('axis %s: all values equal %r; range widened by 1 each side' % (a, dhi))
                    dlo, dhi = dlo - 1, dhi + 1
                # pad so that EVERY bubble (or marker) stays inside the plot: solve lo, hi from the point values and their radii
                # (a bubble's pad is its own radius share of the axis length, not the largest bubble's on both sides)
                length = self.plot[2] if a == 'x' else self.plot[3]
                rs = []
                for p_ in pts:
                    v_ = p_[a]
                    if log:
                        v_ = math.log10(v_)
                    r_ = self.diameter(p_) / 2 if xy['kind'] == 'bubble' else 6.0
                    rs.append((v_, min(0.45, (r_ + 2.0) / length)))
                lo0 = dlo
                lo_f, hi_f = dlo, dhi
                if rs:
                    for _ in range(60):
                        sp_ = hi_f - lo_f
                        nlo = min(min(v_ - f_ * sp_ for v_, f_ in rs), dlo)
                        nhi = max(max(v_ + f_ * sp_ for v_, f_ in rs), dhi)
                        if abs(nlo - lo_f) + abs(nhi - hi_f) < 1e-12 * max(sp_, 1e-300):
                            break
                        lo_f, hi_f = nlo, nhi
                dlo, dhi = lo_f, hi_f
                if not log and min(vals) >= 0 > dlo:
                    dlo = 0.0                  # all values positive: the axis starts at 0, never below (a bubble at the axis may touch it)
                if not log and max(vals) <= 0 < dhi:
                    dhi = 0.0
                if log:
                    lo_e, hi_e = math.floor(dlo), math.ceil(dhi)
                    lo = 10.0 ** lo_e if A.get('min') is None else lo
                    hi = 10.0 ** hi_e if A.get('max') is None else hi
                else:
                    nt = _nice_cover(dlo if A.get('min') is None else lo, dhi if A.get('max') is None else hi)
                    lo = nt[0] if A.get('min') is None else lo
                    hi = nt[-1] if A.get('max') is None else hi
                A['min'], A['max'] = lo, hi
                self.warn('axis %s: range %g .. %g derived from the data' % (a, lo, hi))
            if not ticks and A.get('tick_labels') is not False:
                lo, hi = min(lo, hi), max(lo, hi)          # a reversed axis gets the same ticks
                if log:
                    vals = [10.0 ** e for e in range(int(math.floor(math.log10(lo) + 1e-9)), int(math.ceil(math.log10(hi) - 1e-9)) + 1)]
                else:
                    vals = [v for v in C.nice_ticks(lo, hi) if lo - 1e-9 <= v <= hi + 1e-9]
                fmt = A.get('format')
                if not fmt:
                    step = abs(vals[1] - vals[0]) if len(vals) > 1 else 1.0
                    dec = 0
                    while dec < 4 and any(abs(round(v, dec) - v) > 1e-9 for v in vals):
                        dec += 1                     # enough decimals for every tick (2.5 -> 1)
                    fmt = dict(decimals=dec, thousands=',' if max(abs(lo), abs(hi)) >= 10000 else '')
                A['ticks'] = self.axis_ticks(a, vals, dict(fmt))
            if A.get('tick_mark') is None and A.get('_auto_marks', True) and not xy.get('_gallery'):
                A['tick_mark'] = dict(pen=_pen((xy.get('frame') or {}).get('left_pen')))


def _nice_cover(lo, hi):
    """nice ticks covering [lo, hi]: of the layouts with 5 to 8 ticks the one with the smallest covered span (fewest ticks on a tie)."""
    best = None
    for mt in (4, 5, 6, 7):
        t = C.nice_ticks(lo, hi, mt)
        key = (round(t[-1] - t[0], 9), len(t))
        if best is None or key < best[0]:
            best = (key, t)
    return best[1]


# ------------------------------------------------------------------------------------------------ drawing helpers
def _circle(job, cx, cy, d, fill=None, pen=None, key=None):
    sp = BL.circle_path(cx, cy, d / 2)
    if pen is not None and fill is None:
        return C.path(job, sp, None, _pen(pen), key, kind='line')
    return C.path(job, sp, fill, None, key, kind='fill')


def _subpaths(c, recs):
    out = []
    for sp in recs:
        pts = [list(c.pt(q[0], q[1])) for q in sp['at']]
        out.append(dict(pts=pts, types=sp.get('types'), closed=bool(sp.get('closed'))))
    return out


def point_geom(c, p):
    """(cx, cy, w, h, shape) of a point in chart pt."""
    xy = c.xy
    cx, cy = c.pt(p['x'], p['y'])
    if xy['kind'] == 'bubble':
        d = c.diameter(p)
        return cx, cy, d, d, p.get('shape', 'circle')
    m = p.get('marker') or xy.get('marker') or dict(shape='square', size_pt=3.2)
    w = float(m.get('size_pt') or m.get('w_pt') or 3.2)
    return cx, cy, w, w * float(m.get('aspect') or 1.0), m.get('shape', 'square')


def _rect_hits(a, b, pad=0.0):
    return a[0] < b[2] + pad and b[0] < a[2] + pad and a[1] < b[3] + pad and b[1] < a[3] + pad


def _rect_circle(r, cx, cy, rad):
    qx = min(max(cx, r[0]), r[2]); qy = min(max(cy, r[1]), r[3])
    return math.hypot(qx - cx, qy - cy) < rad


# ------------------------------------------------------------------------------------------------ build
def build(prs, job):
    msgs = []
    xy = normalise(_data_for(job), msgs.append)
    xy['_gallery'] = not job.chart.get('xy')
    c = Ctx(job, xy)
    c.warnings[:0] = msgs
    job.chart['_warnings'] = c.warnings
    W, H = c.W, c.H
    px0, py0, pw, ph = c.plot
    px1, py1 = px0 + pw, py0 + ph
    ax = xy['axes']
    fr = xy.get('frame') or {}
    # -- geometry of points (skip invalid / out-of-range ones)
    geo = {}
    for j, p in enumerate(xy['points']):
        if p.get('_skip'):
            continue
        cx, cy, w, h, shp = point_geom(c, p)
        if w <= 0:
            p['_skip'] = True
            c.warn('point %d: diameter 0 -> not drawn' % j)
            continue
        if not (px0 - 1 <= cx <= px1 + 1 and py0 - 1 <= cy <= py1 + 1):
            p['_skip'] = True
            c.warn('point %d (%r, %r) is outside the axis range: not drawn' % (j, p['x'], p['y']))
            continue
        geo[j] = (cx, cy, w, h, shp)
    if xy['points'] and not geo:
        raise InputError('no point can be drawn (every point has a missing or non-positive size, no numeric x / y, or lies '
                         'outside the axis range): %s' % '; '.join(c.warnings[:3]))
    # 1. band masks (white polygons between band lines, data units)
    for s_ in xy.get('shapes', []):
        C.path(job, [dict(sp, closed=True) for sp in _subpaths(c, s_['subpaths'])], s_.get('fill', 'FFFFFF'), None, s_.get('role') or 'band')
    # 2. plot lines (quadrant cross-hairs): from the SAME plot rectangle as the frame
    for pl in xy.get('plot_lines', []):
        if pl['orient'] == 'h':
            y = c.sy(pl['value']) if pl.get('value') is not None else py0 + ph / 2
            if py0 - 0.01 <= y <= py1 + 0.01:
                C.line(job, [(px0, y), (px1, y)], _pen(pl.get('pen')), 'plotline')
        else:
            x = c.sx(pl['value']) if pl.get('value') is not None else px0 + pw / 2
            if px0 - 0.01 <= x <= px1 + 0.01:
                C.line(job, [(x, py0), (x, py1)], _pen(pl.get('pen')), 'plotline')
    # 3. series lines (bands, given trend lines) and computed trend lines
    for ln in xy.get('lines', []):
        if ln.get('role') == 'series':
            _draw_line(c, ln, geo)
    segs = []                                     # drawn lines that point labels must avoid
    for tl in xy.get('trend_lines', []):
        seg = _trend(c, tl)
        if seg:
            segs.append(seg)
    # 4. frame, axes, tick marks
    if fr.get('frame_pen') or not xy['_gallery']:
        C.path(job, [dict(pts=[[px0, py0], [px1, py0], [px1, py1]], closed=False)], None,
               _pen(fr.get('frame_pen') or fr.get('left_pen')), 'frame', kind='line')
    if fr.get('left_pen', True):
        C.line(job, [(px0, py0), (px0, py1)], _pen(fr.get('left_pen')), 'axis')
    _ticks(c, 'y')
    if fr.get('bottom_pen', True):
        C.line(job, [(px0, py1), (px1, py1)], _pen(fr.get('bottom_pen')), 'axis')
    _ticks(c, 'x')
    # 4b. tick labels and axis titles are drawn before the points, as in the reference tool: a big bubble covers a tick label
    obstacles = _axis_text(c)
    # 5. axis breaks
    for _ in range(BREAK_DRAWS):
        for a in ('y', 'x'):
            brs = ax[a].get('breaks')
            if brs is None:                                   # segments without breaks: a glyph in the middle of each gap
                brs = [dict(frac=m) for m in (c.sx if a == 'x' else c.sy).gap_mids]
            for br in brs:
                _axis_break(c, a, br)
    # 6. points: bubbles largest first (the reference tool), scatter markers 3x in data order
    outline = xy.get('bubble_outline')
    if outline is None and not xy['_gallery'] and xy['kind'] == 'bubble':
        outline = dict(color='FFFFFF', width_pt=1.27)       # every gallery bubble has the white ring; new data gets it too ('bubble_outline': false = none)
    if outline is False:
        outline = None
    order = sorted(geo, key=lambda j: -geo[j][2]) if xy['kind'] == 'bubble' else sorted(geo)
    for j in order:
        p = xy['points'][j]
        cx, cy, w, h, shp = geo[j]
        col = p['color']
        for _ in range(1 if xy['kind'] == 'bubble' else SCATTER_DRAWS):
            if xy['kind'] == 'bubble' and shp == 'circle':
                C.path(job, BL.circle_path(cx, cy, w / 2, h / 2), col, None, 'pt%d' % j, kind='fill')
                if outline:
                    C.path(job, BL.circle_path(cx, cy, w / 2, h / 2), None, _pen(outline), 'outline', kind='line')
            elif shp == 'square':
                C.rect(job, (cx - w / 2, cy - h / 2, w, h), col, 'pt%d' % j, kind='fill')
            elif shp == 'poly' and p.get('poly_pt'):
                C.path(job, [dict(pts=[[cx + q[0], cy + q[1]] for q in p['poly_pt']], closed=True)], col, None, 'pt%d' % j)
            else:
                C.path(job, BL.marker_path(shp, cx, cy, w, h), col, None, 'pt%d' % j)
        c.anchor[j] = list(_tree(c))[-1]
    # 7. size key
    sk = xy.get('size_key')
    key_box = None
    if sk:
        d = c.key_diameter()
        kx, ky = px1 + BL.SIZE_KEY_DX + d / 2, py1 - BL.SIZE_KEY_DY - d / 2
        if xy.get('legend'):                     # new data: a legend too tall for the space above the key pushes it down
            lh = _legend_height(c)
            if py1 - BL.SIZE_KEY_DY - d - BL.LEGEND_ABOVE_KEY - lh < py0:
                ky = py0 + BL.LEGEND_TOP + lh + 4.0 + d / 2
                if ky + d / 2 > H:
                    c.warn('legend and size key do not both fit right of the plot: the key runs below the chart box')
        key_box = (kx - d / 2, ky - d / 2, kx + d / 2, ky + d / 2)
        if sk.get('mask', True):
            _circle(job, kx, ky, d, fill='FFFFFF', key='skmask')
        _circle(job, kx, ky, d, pen=sk.get('pen') or dict(color='000000', width_pt=1.27), key='sizekey')
    # 8. other pens (leaders, arrows) given with the data
    for ln in xy.get('lines', []):
        if ln.get('role') != 'series':
            _draw_line(c, ln, geo)
    # 9. text (tick labels and titles are already drawn, 4b)
    soft = []                                     # new data: lines a label may cross at a price (gallery: hard obstacles)
    line_obs = obstacles if xy['_gallery'] else soft
    for (ax_, ay_), (bx_, by_), wd_ in segs:      # trend lines as a chain of small boxes
        n_ = max(1, int(math.hypot(bx_ - ax_, by_ - ay_) / 3.0))
        for i_ in range(n_ + 1):
            qx, qy = ax_ + (bx_ - ax_) * i_ / n_, ay_ + (by_ - ay_) * i_ / n_
            line_obs.append((qx - wd_ / 2 - 0.5, qy - wd_ / 2 - 0.5, qx + wd_ / 2 + 0.5, qy + wd_ / 2 + 0.5))
    for pl in xy.get('plot_lines', []):           # quadrant lines: labels must not sit on them
        if pl['orient'] == 'h':
            y = c.sy(pl['value']) if pl.get('value') is not None else py0 + ph / 2
            line_obs.append((px0, y - 1.0, px1, y + 1.0))
        else:
            x = c.sx(pl['value']) if pl.get('value') is not None else px0 + pw / 2
            line_obs.append((x - 1.0, py0, x + 1.0, py1))
    for j, (cx, cy, w, h, _s) in geo.items():
        if cx - w / 2 < px0 - 0.5 or cx + w / 2 > px1 + 0.5 or cy - h / 2 < py0 - 0.5 or cy + h / 2 > py1 + 0.5:
            if not xy['_gallery']:
                c.warn('point %d crosses the plot frame (diameter %.0f pt): widen the axis range or lower bubble_scale' % (j, w))
    if sk and sk.get('lines'):
        sst = _st(sk.get('style'), c.st)
        n = len(sk['lines']); pch = C.line_pitch(sst)
        b0 = ky + C.VK.get(sst.face, 0.35) * sst.size - (n - 1) * pch / 2
        for j, s in enumerate(sk['lines']):
            st_j = _st((sk.get('line_styles') or {}).get(str(j)), sst)
            C.text(job, s, BL.pen_x_for(s, st_j, kx, 'c'), b0 + j * pch, st_j, 'l', 'baseline', key='sizekey')
    if key_box:
        obstacles.append(key_box)
    obstacles += _legend(c, key_box)
    _labels(c, geo, obstacles, soft)
    for j, els in c.inside_els.items():          # the reference tool draws a bubble's own label right after the bubble: a later bubble covers it
        a = c.anchor.get(j)
        if a is None:
            continue
        for el in reversed(els):
            a.addnext(el)
    if os.environ.get('BS_VERBOSE') == '1':
        for w_ in c.warnings:
            print('  bubble_scatter warning (slide %s): %s' % (job.page.get('slide'), w_))


def _ticks(c, a):
    A = c.xy['axes'][a]
    tm = A.get('tick_mark')
    if not tm:
        return
    px0, py0, pw, ph = c.plot
    out = c.tick_out(a)
    inn = float(tm.get('inn') or 0.0)
    for t in A.get('ticks', []):
        if t.get('mark') is False:
            continue
        p = _tick_pos(c, a, t)
        if p is None:
            continue
        if a == 'y':
            C.line(c.job, [(px0 + inn, p), (px0 - out, p)], _pen(tm.get('pen')), 'tick')
        else:
            C.line(c.job, [(p, py0 + ph - inn), (p, py0 + ph + out)], _pen(tm.get('pen')), 'tick')


def _tick_pos(c, a, t):
    px0, py0, pw, ph = c.plot
    A = c.xy['axes'][a]
    if A.get('scale') == 'stops':             # equally spaced by index
        tk = A.get('ticks', [])
        i = next((k for k, q in enumerate(tk) if q is t), None)
        if i is None:
            return None
        f = i / max(len(tk) - 1, 1)
        return (py0 + ph - f * ph) if a == 'y' else (px0 + f * pw)
    if t.get('value') is None:
        return None
    A = c.xy['axes'][a]
    if A.get('scale') == 'log' and t['value'] <= 0:
        return None
    p = (c.sy if a == 'y' else c.sx)(t['value'])
    lo, hi = (py0, py0 + ph) if a == 'y' else (px0, px0 + pw)
    return p if lo - 1.0 <= p <= hi + 1.0 else None


def _axis_text(c):
    """tick labels and axis titles; returns their ink boxes (obstacles for point labels)."""
    job, xy = c.job, c.xy
    px0, py0, pw, ph = c.plot
    py1 = py0 + ph
    ax = xy['axes']
    boxes = []
    xlab_bottom = py1
    ytick_x = []
    for a in ('y', 'x'):
        A = ax[a]
        lst = c.axis_style(a)
        out = c.tick_out(a)
        base_x = BL.x_tick_baseline(lst, py1, out)       # one baseline for every x tick label
        for t in A.get('ticks', []):
            if t.get('label') is False or not t.get('text'):
                continue
            st = _st(t.get('style'), lst)
            p = _tick_pos(c, a, t)
            if p is None:
                continue
            if a == 'y':
                x, b = BL.rule_y_tick(t['text'], st, px0, p, out)
                ytick_x.append(x)
            else:
                x, b = BL.pen_x_for(t['text'], st, p, 'c'), base_x
                xlab_bottom = max(xlab_bottom, b + C.metrics(st)[2])
            _, bb = C.text(job, t['text'], x, b, st, 'l', 'baseline', key='tick')
            if bb:
                boxes.append(bb)
    for a in ('y', 'x'):
        ti = ax[a].get('title')
        if not ti or not ti.get('lines'):
            continue
        st = _st(ti.get('style'), c.st)
        for j, s in enumerate(ti['lines']):
            if a == 'y':
                x, b = BL.rule_y_title(ti['lines'], st, c.H, j, c.plot[1])
                if ytick_x and abs(px0 - 0.135 * c.W) > 4.0:      # a plot moved off the default left edge: the title lines up with the widest tick label (9 of 10 charts)
                    x = min(ytick_x)
            else:
                x, b = BL.rule_x_title(ti['lines'], st, c.plot, j, c.H, xlab_bottom)
            x += float(ti.get('dx') or 0.0)          # optional house-style offset in pt (dx right, dy down), never in gallery data
            b += float(ti.get('dy') or 0.0)
            _, bb = C.text(job, s, x, b, st, 'l', 'baseline', key='axtitle')
            if bb:
                boxes.append(bb)
    return boxes


def _legend_items(c):
    """[(item, style, lines, height)]: lines wrap to the space right of the plot; when the wrapped legend (plus the size
    key) is taller than the chart box allows, every item becomes one line, truncated with an ellipsis (warning)."""
    xy = c.xy
    cell = BL.LEGEND_CELL_H * c.H
    x = c.plot[0] + c.plot[2] + BL.LEGEND_DX
    right = _slide_right(c)
    out = []
    for it in xy.get('legend') or []:
        st = _st(it.get('style'), c.st)
        avail = right - (x + cell + C.LEG_TEXT_GAP + C.metrics(st)[0])
        lines = [s for s in it.get('lines', []) if s is not None]
        if lines and max(C.text_width(s, st) for s in lines) > avail:
            lines = C.wrap(' '.join(lines), st, avail) or lines
        out.append([it, st, lines, C.LEG_PITCH + max(0, len(lines) - 1) * C.line_pitch(st), avail])
    room = c.H - 4.0 - (c.plot[1] + BL.LEGEND_TOP)
    if xy.get('size_key'):
        room -= c.key_diameter() + 4.0
    if sum(q[3] for q in out) > room:
        c.warn('legend too tall for the chart box: items shortened to one line')
        for q in out:
            t = ' '.join(q[2])
            while len(t) > 1 and C.text_width(t + '…', q[1]) > q[4]:
                t = t[:-1].rstrip()
            q[2] = [t + ('…' if t != ' '.join(q[2]) else '')]
            q[3] = C.LEG_PITCH
    return [tuple(q[:4]) for q in out]


def _legend_height(c):
    return sum(q[3] for q in _legend_items(c))


def _legend(c, key_box):
    """legend in the reference tool's cell layout right of the plot; lines too wide for the space wrap. Returns the item boxes."""
    job, xy = c.job, c.xy
    items = xy.get('legend') or []
    if not items:
        return []
    px0, py0, pw, ph = c.plot
    cell = BL.LEGEND_CELL_H * c.H
    x = px0 + pw + BL.LEGEND_DX
    boxes = []
    prepared = [q[:3] for q in _legend_items(c)]
    heights = [C.LEG_PITCH + max(0, len(ls) - 1) * C.line_pitch(st) for _, st, ls in prepared]
    total = sum(heights)
    if key_box and key_box[1] - BL.LEGEND_ABOVE_KEY - total >= py0:
        y = key_box[1] - BL.LEGEND_ABOVE_KEY - total + (C.LEG_PITCH - cell) / 2
    else:
        y = max(py0, BL.PLOT_MARGINS[1] * c.H) + BL.LEGEND_TOP     # the legend hangs from the box, not from a moved plot top
    if y + total > c.H:
        c.warn('legend (%d items) runs below the chart box' % len(items))
    for (it, st, lines), hgt in zip(prepared, heights):
        col = str(it.get('color') or '7F7F7F').lstrip('#').upper()
        mk = it.get('marker', 'square')
        if mk == 'circle':
            C.oval(job, (x, y, cell, cell), col, 'legend')
        else:
            m = it.get('swatch_pt') or ((xy.get('marker') or {}).get('size_pt') if xy['kind'] == 'scatter' else None) or cell
            m = min(float(m), cell)
            C.rect(job, (x + (cell - m) / 2, y + (cell - m) / 2, m, m), col, 'legend', kind='fill')
        rx = x + cell + C.LEG_TEXT_GAP + C.metrics(st)[0]
        rb = y + cell / 2 + C.LEG_BASE_K * st.size
        for j, s in enumerate(lines):
            _, bb = C.text(job, s, rx, rb + j * C.line_pitch(st), st, 'l', 'baseline', key='legend')
            if bb:
                boxes.append(bb)
        boxes.append((x, y, x + cell, y + cell))
        y += hgt
    return boxes


def _slide_right(c):
    """rightmost chart x (pt) legend text may reach: the slide's right edge minus 4 pt (the gallery's legends run past
    the chart box, up to 690 pt on a 720 pt slide: slide 41)."""
    try:
        sw = c.job.slide.part.package.presentation_part.presentation.slide_width
    except Exception:
        sw = 9144000
    return (sw - c.job.ox) / C.EMU_PT - 4.0


# ------------------------------------------------------------------------------------------------ point labels
def _labels(c, geo, obstacles, soft=()):
    xy = c.xy
    placed = []
    auto = []
    for lab in xy.get('labels', []):
        if lab.get('point') is not None and (lab['point'] >= len(xy['points']) or xy['points'][lab['point']].get('_skip')):
            continue                                       # no orphan labels
        if lab.get('at'):
            st = _st(lab.get('style'), c.st)
            pos = [c.pt(q[0], q[1]) for q in lab['at']]
            _emit(c, lab, lab['lines'], [st] * len(lab['lines']), pos, placed)
        elif lab.get('point') is not None:
            auto.append(lab)
    if not xy['_gallery']:
        return _labels_new(c, auto, geo, obstacles, soft, placed)
    # B1 for labels without a given position: biggest points first
    auto.sort(key=lambda L: -geo[L['point']][2] if L['point'] in geo else 0)
    lead_pen = next((l['pen'] for l in xy.get('lines', []) if l.get('role') == 'leader'), None) or dict(color='000000', width_pt=0.75)
    for lab in auto:
        if lab['point'] not in geo:
            continue
        _auto_label(c, lab, geo, obstacles, placed, _pen(lab.get('leader_pen') or lead_pen))


def _label_lines(c, lab, narrow=None):
    """(lines, style): a single line wider than LABEL_WRAP_PT (or `narrow`) wraps to two lines, split where the wider line is narrowest."""
    st = _st(lab.get('style'), c.st)
    lines = [s for s in lab['lines'] if s]
    lim = narrow or LABEL_WRAP_PT
    if len(lines) == 1 and C.text_width(lines[0], st) > lim:
        words = lines[0].split()
        if len(words) > 1:
            k = min(range(1, len(words)), key=lambda i: max(C.text_width(' '.join(words[:i]), st), C.text_width(' '.join(words[i:]), st)))
            lines = [' '.join(words[:k]), ' '.join(words[k:])]
            if narrow and max(C.text_width(q, st) for q in lines) > narrow and len(words) > 2:     # still too wide: 3 lines
                lines = C.wrap(' '.join(words), st, narrow)[:3] or lines
    return lines, st


def _labels_new(c, auto, geo, obstacles, soft, placed):
    """new data: cost-based placement of every point label (bubble_scatter_place.solve); a label that finds no place that
    keeps it off other text is retried narrower, then left out with a warning."""
    import bubble_scatter_place as PL
    xy = c.xy
    px0, py0, pw, ph = c.plot
    lead_default = next((l['pen'] for l in xy.get('lines', []) if l.get('role') == 'leader'), None) or dict(color='000000', width_pt=0.75)
    bubbles = [(j, g[0], g[1], max(g[2], g[3]) / 2) for j, g in geo.items()]
    gap = BL.LABEL_GAP[xy['kind']]
    labs = [l for l in auto if l['point'] in geo]
    narrow = {}                                                       # point -> narrower wrap width after a failure
    result = {}
    for attempt in range(3):
        items, meta = [], {}
        for lab in labs:
            j = lab['point']
            lines, st = _label_lines(c, lab, narrow.get(j))
            bw, bh = C.block_size(lines, st)
            cx, cy, w, h, _ = geo[j]
            want = lab.get('side') or lab.get('pos') or 'auto'
            if want == 'auto' and xy['kind'] == 'scatter':
                want = 'above'
            items.append(dict(id=j, cx=cx, cy=cy, r=max(w, h) / 2, bw=bw, bh=bh, want=want,
                              inside_ok=(xy['kind'] == 'bubble' and want in ('auto', 'inside'))))
            meta[j] = (lab, lines, st)
        result = PL.solve(items, bubbles, list(obstacles) + list(placed), (px0, py0, px0 + pw, py0 + ph), (c.W, c.H), gap, soft)
        failed = [j for j, v in result.items() if v is None]
        if not failed or attempt == 2:
            break
        for j in failed:
            lab, lines, st = meta[j]
            narrow[j] = max(40.0, (narrow.get(j) or max(C.text_width(q, st) for q in lines)) * 0.7)
    for lab in labs:
        j = lab['point']
        v = result.get(j)
        lab_, lines, st = meta[j]
        if v is None:
            c.warn('label %r of point %d left out: no place that keeps it off other labels, points and leaders' % (' '.join(lines), j))
            continue
        kind, b, ld, cost = v
        pad = C.metrics(st)[0]
        asc = C.metrics(st)[1]
        p_ = C.line_pitch(st)
        sts = [_st((lab.get('line_styles') or {}).get(str(k)), st) for k in range(len(lines))]
        if kind == 'inside' and not (lab.get('style') or {}).get('color'):
            sts = [q.but(color=C.text_color(xy['points'][j]['color'])) for q in sts]
        if kind == 'right':
            pos = [(b[0], b[1] + asc + k * p_) for k in range(len(lines))]
        elif kind == 'left':
            pos = [(b[2] - C.text_width(s_, st), b[1] + asc + k * p_) for k, s_ in enumerate(lines)]
        else:
            pos = [((b[0] + b[2]) / 2 - C.text_width(s_, st) / 2 + pad, b[1] + asc + k * p_) for k, s_ in enumerate(lines)]
        if not ld and kind != 'inside' and j in geo:     # a label that sits away from its point gets a leader (never a floating label)
            gx, gy, gw, gh, _s = geo[j]
            rr = max(gw, gh) / 2
            nx, ny = min(max(gx, b[0]), b[2]), min(max(gy, b[1]), b[3])
            dd = math.hypot(nx - gx, ny - gy) - rr
            if dd > max(9.0, (b[3] - b[1]) * 0.6):
                u = math.hypot(nx - gx, ny - gy) or 1.0
                ld = (gx + (nx - gx) / u * rr, gy + (ny - gy) / u * rr, nx, ny)
        if ld:
            C.line(c.job, [(ld[0], ld[1]), (ld[2], ld[3])], _pen(lab.get('leader_pen') or lead_default), 'leader')
        _emit(c, dict(lab, angle_deg=None), lines, sts, pos, placed)


def _tree(c):
    return c.job.slide.shapes._spTree


def _emit(c, lab, lines, sts, pos, placed, inside_of=None):
    job = c.job
    n0 = len(_tree(c))
    _emit_lines(c, lab, lines, sts, pos, placed)
    if inside_of is not None and c.xy['kind'] == 'bubble' and c.xy['_gallery']:
        c.inside_els.setdefault(inside_of, []).extend(list(_tree(c))[n0:])


def _emit_lines(c, lab, lines, sts, pos, placed):
    job = c.job
    for j, s in enumerate(lines):
        x, y = pos[j] if j < len(pos) else (pos[-1][0], pos[-1][1] + (j - len(pos) + 1) * C.line_pitch(sts[j]))
        if lab.get('angle_deg'):
            _, bb = C.text(job, s, x, y, sts[j], 'l', 'baseline', angle=float(lab['angle_deg']), key='label')
        else:
            _, bb = C.text(job, s, x, y, sts[j], 'l', 'baseline', key='label')
            if bb:
                placed.append(bb)


def _auto_label(c, lab, geo, obstacles, placed, lead_pen):
    xy = c.xy
    j = lab['point']
    cx, cy, w, h, _ = geo[j]
    r = max(w, h) / 2
    st = _st(lab.get('style'), c.st)
    lines = [s for s in lab['lines'] if s]
    if len(lines) == 1 and C.text_width(lines[0], st) > LABEL_WRAP_PT and not xy['_gallery']:
        wl = C.wrap(lines[0], st, max(LABEL_WRAP_PT, C.text_width(lines[0], st) / 2 + st.size))
        words = lines[0].split()
        if len(words) > 1:                           # balanced 2-line wrap: the split with the narrowest wider line
            k = min(range(1, len(words)), key=lambda i: max(C.text_width(' '.join(words[:i]), st),
                                                             C.text_width(' '.join(words[i:]), st)))
            lines = [' '.join(words[:k]), ' '.join(words[k:])]
    bw, bh = C.block_size(lines, st)
    p_ = C.line_pitch(st)
    asc = C.metrics(st)[1]
    px0, py0, pw, ph = c.plot
    W, H = c.W, c.H
    others = [(geo[k][0], geo[k][1], max(geo[k][2], geo[k][3]) / 2) for k in geo if k != j]

    def block(x0, top):
        return (x0, top, x0 + bw, top + bh)

    def free(b, inside=False, level=0):
        # level 0: clear of every label, obstacle and other point, inside the plot; 1: may cover other points (the reference tool
        # does, on crowded scatter charts); 2: may also touch other labels and the plot frame, but never leaves the chart
        if b[0] < 1 or b[1] < 1 or b[2] > W - 1 or b[3] > H - 1:
            return False
        if level < 2 and not inside and (b[0] < px0 + 1 or b[2] > px0 + pw - 1 or b[1] < py0 + 1 or b[3] > py0 + ph - 1):
            return False
        if level < 2 and any(_rect_hits(b, o, 1.0) for o in placed + obstacles):
            return False
        if level == 0 and not inside and any(_rect_circle(b, ox, oy, orr + 0.5) for ox, oy, orr in others):
            return False
        if level == 0 and inside and not xy['_gallery'] and any(_rect_circle(b, ox, oy, orr + 0.5) for ox, oy, orr in others):
            return False        # new data: a label inside its bubble must not sit on another bubble (it would be unreadable)
        return True

    want = lab.get('side') or lab.get('pos') or 'auto'
    if want == 'auto' and xy['kind'] == 'scatter':
        want = 'above'                                   # the reference tool's default scatter label position
    gap = BL.LABEL_GAP[xy['kind']]
    pad = C.metrics(st)[0]
    cands = []
    if want in ('auto', 'inside') and (bw / 2) ** 2 + (bh / 2) ** 2 <= ((INSIDE_GIVEN_K if want == 'inside' else 1.0) * r) ** 2:
        cands.append(('inside', block(cx - bw / 2, cy - bh / 2), None))
    sides = dict(below=block(cx - bw / 2, cy + r + gap['below']), above=block(cx - bw / 2, cy - r - gap['above'] - bh),
                 right=block(cx + r + gap['right'], cy - bh / 2), left=block(cx - r - gap['left'] - bw, cy - bh / 2))
    order = ['below', 'above', 'right', 'left'] if want in ('auto', 'inside', 'leader') else [want] + [s for s in ('below', 'above', 'right', 'left') if s != want]
    if want == 'leader':
        order = []
    cands += [(s, sides[s], None) for s in order if s in sides]
    for dist in (14.0, 26.0, 40.0, 58.0):
        for ang in (45, 135, 315, 225, 0, 180, 90, 270, 20, 160, 200, 340, 70, 110, 250, 290):
            t = math.radians(ang)
            ex, ey = cx + (r + dist) * math.cos(t), cy - (r + dist) * math.sin(t)
            bx = ex if math.cos(t) > 0.3 else (ex - bw if math.cos(t) < -0.3 else ex - bw / 2)
            by = ey - bh if math.sin(t) > 0.3 else (ey if math.sin(t) < -0.3 else ey - bh / 2)
            cands.append(('leader', block(bx, by), (cx + r * math.cos(t), cy - r * math.sin(t), ex, ey)))
    if want == 'leader':                                 # a given leader that finds no room falls back to the sides
        cands += [(s, sides[s], None) for s in ('below', 'above', 'right', 'left')]
    chosen = None
    if want == 'inside' and cands and cands[0][0] == 'inside' and xy['kind'] == 'bubble' and xy['_gallery']:
        chosen = ('inside', cands[0][1], None, 0)        # given `inside` and it fits the bubble: The reference tool puts it there, whatever else is near
    if (not chosen and xy['_gallery'] and want in sides and xy['kind'] == 'scatter'
            and not any(_rect_hits(sides[want], o, 1.0) for o in placed)
            and not any(_rect_circle(sides[want], ox, oy, orr + 0.5) for ox, oy, orr in others)):
        chosen = (want, sides[want], None, 0)             # a given side is kept: The reference tool draws the label there whatever line it crosses
    for level in (0, 1, 2):
        if chosen:
            break
        for kind, b, ld in cands:
            if free(b, inside=(kind == 'inside'), level=level):
                chosen = (kind, b, ld, level)
                break
        if chosen:
            break
    if chosen:
        kind, b, ld, level = chosen
        if level:
            c.warn('label %r of point %d overlaps %s' % (' '.join(lines), j, 'another point' if level == 1 else 'other text'))
        sts = [_st((lab.get('line_styles') or {}).get(str(k)), st) for k in range(len(lines))]
        if kind == 'inside' and not (lab.get('style') or {}).get('color'):
            sts = [q.but(color=C.text_color(xy['points'][j]['color'])) for q in sts]
        # the reference tool centres the GDI+ layout box: a centred line's pen is one pad right of centre - advance / 2
        if kind == 'right':
            pos = [(b[0], b[1] + asc + k * p_) for k, s in enumerate(lines)]
        elif kind == 'left':
            pos = [(b[2] - C.text_width(s, st), b[1] + asc + k * p_) for k, s in enumerate(lines)]
        else:
            pos = [((b[0] + b[2]) / 2 - C.text_width(s, st) / 2 + pad, b[1] + asc + k * p_) for k, s in enumerate(lines)]
        if ld:
            C.line(c.job, [(ld[0], ld[1]), (ld[2], ld[3])], lead_pen, 'leader')
        _emit(c, dict(lab, angle_deg=None), lines, sts, pos, placed, inside_of=(j if kind == 'inside' else None))
        return
    c.warn('label %r of point %d suppressed: no free position' % (' '.join(lines), j))


def _draw_line(c, ln, geo=None):
    job = c.job
    pen = _pen(ln.get('pen'))
    if ln.get('subpaths'):
        C.path(job, _subpaths(c, ln['subpaths']), None, pen, ln.get('role') or 'line', kind='line')
    elif ln.get('at'):
        C.line(job, [c.pt(q[0], q[1]) for q in ln['at']], pen, ln.get('role') or 'line')


def _trend(c, tl):
    """trend_line option {fit: linear, pen, x_from?, x_to?}: least squares y = a x + b over the points (log x when the x
    axis is log), drawn between the extreme x of the points unless x_from / x_to are given; clipped to the plot."""
    pts = [(p['x'], p['y']) for p in c.xy.get('points', []) if not p.get('_skip')]
    if len(pts) < 2:
        c.warn('trend line needs 2 points: skipped')
        return
    lg = c.xy['axes']['x'].get('scale') == 'log'
    X_ = [math.log10(x) if lg else x for x, _ in pts]
    Y_ = [y for _, y in pts]
    n = len(X_); mx = sum(X_) / n; my = sum(Y_) / n
    sxx = sum((x - mx) ** 2 for x in X_)
    if sxx == 0:
        c.warn('trend line: all x equal: skipped')
        return
    a = sum((x - mx) * (y - my) for x, y in zip(X_, Y_)) / sxx; b = my - a * mx
    x0 = tl.get('x_from', min(x for x, _ in pts)); x1 = tl.get('x_to', max(x for x, _ in pts))
    f = lambda x: a * (math.log10(x) if lg else x) + b
    P0, P1 = list(c.pt(x0, f(x0))), list(c.pt(x1, f(x1)))
    px0, py0, pw, ph = c.plot
    for P, Q in ((P0, P1), (P1, P0)):                  # clip the ends to the plot box vertically
        for lim in (py0, py0 + ph):
            if (P[1] - lim) * (Q[1] - lim) < 0 and not (py0 <= P[1] <= py0 + ph):
                t = (lim - P[1]) / (Q[1] - P[1])
                P[0], P[1] = P[0] + t * (Q[0] - P[0]), lim
    pen = _pen(tl.get('pen'), 3.0)
    C.line(c.job, [tuple(P0), tuple(P1)], pen, 'trend')
    return (tuple(P0), tuple(P1), pen['width_pt'])


def _axis_break(c, a, br):
    """axis break glyph (measured on all 8 gallery breaks): a white parallelogram and two slanted pens; half-length
    0.011973 H across the axis, a quarter of that along it (slant one third). br = {value | frac, pen?}."""
    px0, py0, pw, ph = c.plot
    k = BL.BREAK_H * c.H                 # 4.6 pt at H = 384.2
    q, s = 0.75 * k, 0.25 * k            # 3.45, 1.15
    pen = _pen(br.get('pen') or (c.xy.get('frame') or {}).get('left_pen'), 1.27)
    if a == 'x':
        xc = c.sx(br['value']) if br.get('value') is not None else px0 + br.get('frac', 0.05) * pw
        y0 = py0 + ph
        P = [(xc + q, y0 - k), (xc + s, y0 + k), (xc - q, y0 + k), (xc - s, y0 - k)]
    else:
        yc = c.sy(br['value']) if br.get('value') is not None else py0 + ph - br.get('frac', 0.05) * ph
        x0 = px0
        P = [(x0 + k, yc - q), (x0 - k, yc - s), (x0 - k, yc + q), (x0 + k, yc + s)]
    C.path(c.job, [dict(pts=[list(p) for p in P], closed=True)], 'FFFFFF', None, 'breakmask')
    C.line(c.job, [P[0], P[1]], pen, 'break')
    C.line(c.job, [P[2], P[3]], pen, 'break')


# ------------------------------------------------------------------------------------------------ new data entry point
def make_deck(charts, out_path):
    """Build a deck of new x-y charts. charts = [{title, subtitle?, source?, xy, box_emu?}]. The slide furniture is
    the page template's (reference/page_template.json: layout, placeholders and source box) with the given text. Returns the warnings per
    chart. out_path must be outside the user's project folders (PROTO; see src/paths.py)."""
    import json
    tpl = json.load(open(os.path.join(C.W, 'reference', 'page_template.json'), encoding='utf-8'))
    prs = C.new_deck()
    report = []
    for k, item in enumerate(charts):
        fit_notes = []
        pg = copy.deepcopy(tpl)
        pg['slide'] = 'new%d' % k
        for key in ('title', 'subtitle', 'source'):
            txt = item.get(key)
            if txt is None:
                pg[key] = None if key != 'title' else pg[key]
                continue
            blk = pg.get(key) or copy.deepcopy(tpl['title'])
            run = dict(blk['paras'][0]['runs'][0])
            fit_warn = []
            if key == 'title':
                txt, sz_ = FU.fit_title(txt, fit_warn.append)
            elif key == 'subtitle':
                txt, sz_ = FU.fit_subtitle(txt, fit_warn.append)
            else:
                sz_ = None
            if sz_:                                       # a long title / subtitle is set smaller (or cut) so it cannot run into the next item
                run['rPr'] = dict(run.get('rPr') or {}, sz=FU.sz_attr(sz_))
            fit_notes.extend(fit_warn)
            run['text'] = txt
            blk['paras'] = [dict(pPr=blk['paras'][0].get('pPr', {}), runs=[run])]
            blk['text'] = txt
            pg[key] = blk
        sl = C.add_slide(prs, pg.get('layout') or 'slideLayout11.xml')
        C.furniture(sl, pg)
        ch = dict(chart_type=item['xy'].get('kind', 'bubble'), xy=item['xy'],
                  placement_emu=item.get('box_emu') or tpl['charts'][0]['placement_emu'])
        if item.get('plot_area'):                         # optional user setting (ADR-0022): {L, T, R, B} edge positions in pt
            ch['options'] = {'plot_area': dict(item['plot_area'], unit='pt')}
        try:
            build(prs, C.Job(slide=sl, box_emu=C.chart_box(ch), chart=ch, page=pg))
            report.append(dict(chart=k, ok=True, warnings=fit_notes + ch.get('_warnings', [])))
        except InputError as ex:
            report.append(dict(chart=k, ok=False, error=str(ex)))
            sid = prs.slides._sldIdLst[-1]                # drop the half-built slide
            prs.part.drop_rel(sid.rId)
            prs.slides._sldIdLst.remove(sid)
    prs.save(out_path)
    return report


def _render(out):
    """one PowerPoint render of the deck (serialised through the render lock) -> <out without .pptx>/slideNNN.png"""
    import subprocess
    from render_lock import RenderLock
    d = os.path.splitext(out)[0]
    os.makedirs(d, exist_ok=True)
    with RenderLock(owner='bubble_scatter', timeout=90.0):
        subprocess.run(['powershell', '-NoProfile', '-ExecutionPolicy', 'Bypass', '-File',
                        os.path.join(C.W, 'scripts', 'render_pptx.ps1'), '-Pptx', out, '-OutDir', d],
                       stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, timeout=100)
    return d


def _under_repo(path):
    return os.path.abspath(path).lower().startswith(os.path.dirname(os.path.dirname(C.W)).lower())


def main(argv=None):
    """python src/gen/bubble_scatter.py charts.json [out.pptx] [--render]
       python src/gen/bubble_scatter.py --example <name> [--out file.json]     (names: see bubble_scatter_examples.py)
charts.json = {"charts": [{title, subtitle, source, xy, plot_area?: {L, T, R, B}}]}; the deck goes to PROTO/gen/ (never under the repo)."""
    import json
    argv = list(sys.argv[1:] if argv is None else argv)
    if not argv:
        print(main.__doc__)
        return 2
    if argv[0] == '--example':
        import bubble_scatter_examples as EX
        name = argv[1] if len(argv) > 1 else ''
        if name not in EX.EXAMPLES:
            print('ERROR: --example one of ' + ', '.join(EX.EXAMPLES))
            return 2
        txt = json.dumps(EX.EXAMPLES[name], indent=1)
        if '--out' in argv:
            outp = os.path.abspath(argv[argv.index('--out') + 1])
            if _under_repo(outp):
                print('ERROR: write the example outside the repo, for example into the scratchpad folder')
                return 2
            open(outp, 'w', encoding='utf-8').write(txt)
            print('example -> ' + outp)
        else:
            print(txt)
        return 0
    do_render = '--render' in argv
    argv = [a for a in argv if a != '--render']
    spec = json.load(open(argv[0], encoding='utf-8'))
    items = spec['charts'] if isinstance(spec, dict) else spec
    sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
    from paths import PROTO
    out = argv[1] if len(argv) > 1 else os.path.join(PROTO, 'gen', 'bubble_scatter_user.pptx')
    if _under_repo(out):
        print('ERROR: the deck must not be written under the repo (use the default or a scratchpad path)')
        return 2
    os.makedirs(os.path.dirname(os.path.abspath(out)), exist_ok=True)
    rep = make_deck(items, out)
    for k, r in enumerate(rep):
        print('chart %d: %s' % (k, 'ok' if r['ok'] else 'ERROR ' + r['error']))
        for w in r.get('warnings', []):
            print('    warning: ' + w)
    print('deck: %s' % out)
    if do_render:
        print('render: %s' % _render(out))
    return 0 if all(r['ok'] for r in rep) else 1


if __name__ == '__main__':
    sys.exit(main())
