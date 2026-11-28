"""src/gen/bubble_scatter_layout.py - geometry and layout rules of the bubble_scatter Generate builder.

Everything here works in CHART POINTS relative to the chart box top-left (common.py frame).
  AxisScale      data value -> pt along one axis: linear, log10, or piecewise through explicit tick fractions
                 (broken / hand-spaced axes). invert() is the exact inverse (the extractor uses it).
  circle_path    4-Bezier circle (GDI+ AddEllipse kappa), as common.path subpaths.
  marker_path    scatter marker glyphs: square, diamond, circle, triangle.
  rules          the reference-tool layout rules (Layout Computed, the scored Generate mode). Every constant below was measured
                 on the 31 family charts from the calibration file (bubble_scatter_extract.py --rules); none is a
                 per-slide value.

the reference tool's own defaults, measured (H, W = chart box height, width in pt):
  plot area          margins left 0.135 W, top 0.16 H, right 0.19 W, bottom 0.19 H (exact, +-0.03 pt, on the 16 charts
                     whose plot area was not resized by hand: 83 96 104 134 141 149 155 161 172 189 196 ...)
  tick mark          outward length 0.008725 H (all 16 default charts); labels of an axis without marks sit as if the
                     marks were 0.0112 H long (slide 3)
  size key           circle diameter 0.1584 H (all 20 size keys), centre (plot right + d/2 + 7.635, plot bottom - d/2 - 3.81)
  legend             cell 0.02495 H at plot right + 12.19 pt; a smaller marker is centred in the cell
  axis break glyph   half-length 0.011973 H across the axis, drawn twice
  y axis title       pen at the box left + pad, baseline 0.1002 H - 2.28 - 0.22 (size - 10)
"""
import math, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import common as C            # noqa: E402

KAPPA = 0.5522847498

# ---- measured rule constants
PLOT_MARGINS = (0.135, 0.16, 0.19, 0.19)     # left, top (share of W, H), right (W), bottom (H)
TICK_OUT_H = 0.008725
TICK_OUT_NOMARK_H = 0.0112
SIZE_KEY_H = 0.1584
SIZE_KEY_DX = 7.635                          # key left edge right of the plot right
SIZE_KEY_DY = 3.81                           # key bottom above the plot bottom
LEGEND_CELL_H = 0.02495
LEGEND_DX = 12.19
LEGEND_TOP = 10.7                            # first legend cell top below the plot top when there is no size key
LEGEND_ABOVE_KEY = 1.3                       # legend block bottom above the size key top
BREAK_H = 0.011973
Y_TICK_GAP = -0.29      # right end of a y tick label's advance -> tick end, pt
X_TICK_GAP = 1.37       # x tick label layout top below the tick end, pt
X_TITLE_FROM_BOTTOM = 26.9   # x title last baseline above the chart box bottom (median of the 11 default-layout charts; IQR 25.2 .. 31.7)
X_TITLE_MIN_GAP = 4.0   # never closer than this below the x tick labels (new data)
POINT_LABEL_GAP = 2.0
# gap between a point's edge and the label block on each side, medians over the gallery's labels that sit on that side
# (scatter above 0.0 n=95, below 0.4, right 1.8; bubble above 3.3 n=21, below 1.5 n=16, right 2.1, left 3.2; small n)
LABEL_GAP = {'bubble': dict(below=1.5, above=3.3, right=2.1, left=3.2),
             'scatter': dict(below=0.4, above=0.0, right=1.8, left=-0.9)}
# per-font baseline / x corrections of tick labels (medians over the family, pt)
Y_TICK_DB = {'ARIAL': 0.18, 'CALIBRI': -0.39, 'VERDANA': -0.35}
X_TICK_DB = {'ARIAL': 0.30, 'CALIBRI': 0.12}


def y_tick_db(st):
    if st.face == 'CENTURY GOTHIC':
        return -0.021 * st.size
    return Y_TICK_DB.get(st.face, 0.0)


def y_tick_dx(st):
    return 0.17 * (st.size - 10) if st.face == 'CENTURY GOTHIC' else 0.0


class AxisScale:
    """value -> pt. kind linear | log | piecewise. p0 = pt at vmin (plot left / plot bottom), p1 = pt at vmax.
    piecewise: knots [(value, frac)] with frac 0..1 from p0 to p1, linear in value (log10 value when log=True) between
    knots and extrapolated from the end segments."""

    def __init__(self, axis, p0, p1):
        self.p0, self.p1 = float(p0), float(p1)
        stops = axis.get('scale') == 'stops'
        self.log = axis.get('scale') == 'log' or (stops and axis.get('interp') == 'log')
        self.vmin, self.vmax = float(axis['min']), float(axis['max'])
        tk = axis.get('ticks', [])
        self.gap_mids = []
        segs = axis.get('segments')
        if segs and len(segs) >= 2 and not stops:
            self.knots, self.gap_mids = self._segment_knots(segs, axis.get('break_gap'))
            return
        if stops:        # ticks equally spaced by index; values interpolated between the valued ticks
            n = max(len(tk) - 1, 1)
            kn = [(t['value'], i / n) for i, t in enumerate(tk) if t.get('value') is not None]
        else:
            kn = [(t['value'], t['frac']) for t in tk if t.get('frac') is not None and t.get('value') is not None]
        self.knots = sorted(((self.t(v), f) for v, f in kn), key=lambda q: q[1]) if len(kn) >= 2 else None

    def _segment_knots(self, segs, gaps):
        """axes.<a>.segments [[lo, hi], ...] in axis order (from the min end), break_gap = share of the axis length left
        empty at each break (one number for all, or one per break; default 0.05). Values between hi of one segment and lo
        of the next are spread over the gap. Returns knots [(t(value), frac)] and the frac of each break middle."""
        n = len(segs)
        if isinstance(gaps, (int, float)):
            gaps = [float(gaps)] * (n - 1)
        gaps = [float(g) for g in (gaps or [])][:n - 1]
        gaps += [0.05] * (n - 1 - len(gaps))
        V = max(1.0 - sum(gaps), 0.05)
        sp = [self.t(h) - self.t(l) for l, h in segs]
        T = sum(sp)
        if abs(T) < 1e-12:
            raise ValueError('axis segments span nothing')
        f, K, mids = 0.0, [], []
        for i, ((l, h), s_) in enumerate(zip(segs, sp)):
            ln = s_ / T * V
            K.append((self.t(l), f))
            if abs(s_) > 1e-12:
                K.append((self.t(h), f + ln))
            f += ln
            if i < n - 1:
                mids.append(f + gaps[i] / 2.0)
                f += gaps[i]
        return K, mids

    def t(self, v):
        return math.log10(v) if self.log else float(v)

    def frac(self, v):
        tv = self.t(v)
        if self.knots:
            K = self.knots
            d = 1.0 if K[-1][0] >= K[0][0] else -1.0
            seg = None
            for a, b in zip(K, K[1:]):
                if d * tv <= d * b[0] or b is K[-1]:
                    seg = (a, b)
                    break
            if d * tv < d * K[0][0]:
                seg = (K[0], K[1])
            (va, fa), (vb, fb) = seg
            return fa + (tv - va) * (fb - fa) / ((vb - va) or 1e-12)
        a, b = self.t(self.vmin), self.t(self.vmax)
        return (tv - a) / ((b - a) or 1e-12)

    def __call__(self, v):
        return self.p0 + self.frac(v) * (self.p1 - self.p0)

    def invert(self, p):
        f = (p - self.p0) / ((self.p1 - self.p0) or 1e-12)
        if self.knots:
            K = self.knots
            seg = None
            for a, b in zip(K, K[1:]):
                if f <= b[1] or b is K[-1]:
                    seg = (a, b)
                    break
            if f < K[0][1]:
                seg = (K[0], K[1])
            (va, fa), (vb, fb) = seg
            tv = va + (f - fa) * (vb - va) / ((fb - fa) or 1e-12)
        else:
            a, b = self.t(self.vmin), self.t(self.vmax)
            tv = a + f * (b - a)
        return 10 ** tv if self.log else tv


def scales(xy, plot):
    x, y, w, h = plot
    ax = xy.get('axes') or {}
    sx = AxisScale(ax.get('x') or dict(min=0, max=1), x, x + w)
    sy = AxisScale(ax.get('y') or dict(min=0, max=1), y + h, y)
    return sx, sy


def circle_path(cx, cy, rx, ry=None):
    ry = rx if ry is None else ry
    kx, ky = KAPPA * rx, KAPPA * ry
    pts = [(cx + rx, cy),
           (cx + rx, cy + ky), (cx + kx, cy + ry), (cx, cy + ry),
           (cx - kx, cy + ry), (cx - rx, cy + ky), (cx - rx, cy),
           (cx - rx, cy - ky), (cx - kx, cy - ry), (cx, cy - ry),
           (cx + kx, cy - ry), (cx + rx, cy - ky), (cx + rx, cy)]
    return [dict(pts=[list(p) for p in pts], types=[0] + [3] * 12, closed=True)]


def marker_path(shape, cx, cy, w, h=None):
    h = w if h is None else h
    if shape == 'diamond':
        return [dict(pts=[[cx, cy - h / 2], [cx + w / 2, cy], [cx, cy + h / 2], [cx - w / 2, cy]], closed=True)]
    if shape == 'triangle':
        return [dict(pts=[[cx, cy - h / 2], [cx + w / 2, cy + h / 2], [cx - w / 2, cy + h / 2]], closed=True)]
    if shape == 'circle':
        return circle_path(cx, cy, w / 2, h / 2)
    return [dict(pts=[[cx - w / 2, cy - h / 2], [cx + w / 2, cy - h / 2], [cx + w / 2, cy + h / 2], [cx - w / 2, cy + h / 2]], closed=True)]


# ------------------------------------------------------------------------------------------------ text helpers
def pen_x_for(s, st, x, align):
    """pen x of a string aligned at x. The reference tool centres the GDI+ LAYOUT box on x (origin = x - advance / 2), so a centred
    string's pen sits one pad (size / 6) right of x - advance / 2 (measured: x tick labels, size-key captions, x titles
    all show +pad, IQR <= 0.16 pt)."""
    wd = C.text_width(s, st)
    pad = C.metrics(st)[0]
    return x if align == 'l' else (x - wd / 2 + pad if align == 'c' else x - wd)


# ------------------------------------------------------------------------------------------------ rules
def plot_box_default(W, H):
    l, t, r, b = PLOT_MARGINS
    return (l * W, t * H, W * (1 - l - r), H * (1 - t - b))


TICK_PEN_K = 5.5        # outward tick length grows with the axis pen above the 1.27 pt default (pen 1.5: +1.3 pt; measured on
                        # the 6 charts with a 1.5 pt axis pen: tick mark and the offset of both tick label rows)


TICK_PEN_K_FACE = {'CALIBRI': 2.0}   # Calibri tick labels move less with a heavier axis pen (slides 23, 32, 78)


def tick_out(H, has_marks, pen_w=None, face=None):
    base = (TICK_OUT_H if has_marks else TICK_OUT_NOMARK_H) * H
    if has_marks and pen_w:
        base += TICK_PEN_K_FACE.get(face, TICK_PEN_K) * max(0.0, float(pen_w) - 1.27)
    return base


def rule_y_tick(text, st, axis_x, pos, tick_out_):
    """pen x and baseline of a left y tick label: right end Y_TICK_GAP left of the outward tick end, vertically centred."""
    wd = C.text_width(text, st)
    return axis_x - tick_out_ - Y_TICK_GAP - wd + y_tick_dx(st), pos + C.VK.get(st.face, 0.35) * st.size + y_tick_db(st)


def x_tick_baseline(st, plot_bottom, tick_out_):
    """ONE baseline for every x tick label of an axis (the label style of the axis decides it)."""
    return plot_bottom + tick_out_ + X_TICK_GAP + C.metrics(st)[1] + X_TICK_DB.get(st.face, 0.0)


# The author drags axis titles; they sit 0 to 10 pt lower than the rule in 28 of 31 charts, never higher. A text bar of 6 pt is met by
# the rule moved down by the middle of that range (y 4 pt, x 1 pt; fitted on the db of the 31 gallery charts).
Y_TITLE_SHIFT = 4.0
X_TITLE_SHIFT = 1.0
Y_TITLE_ABOVE_PLOT = 1.2   # x font size: the last title baseline never sits lower than this above the plot top (a high plot: 3, 21, 28, 51, 56, 65, 244)


def rule_y_title(lines, st, H, k, plot_top=None):
    """k-th line of the y title: pen at the chart box left (+ pad); baseline 0.1002 H - 2.28 - 0.22 (size - 10) for one
    line; a 2-line title is centred 2.85 pt lower on the same point (172). When the plot top is so high that this
    baseline would run into the top y tick label (plot top < about 49 pt), the title keeps Y_TITLE_ABOVE_PLOT x size
    above the plot top (measured 11.5 to 13 pt on 6 gallery charts with a 10 pt face)."""
    n = len(lines)
    p = C.line_pitch(st)
    b1 = 0.1002 * H - 2.28 - 0.22 * (st.size - 10)
    shift = 0.0 if n == 1 else 2.85 + (n - 1) / 2.0 * p        # last line of a multi-line title sits this far below b1
    if plot_top is not None:
        b1 = min(b1, max(plot_top - Y_TITLE_ABOVE_PLOT * st.size, C.metrics(st)[1] + (n - 1) * p) - shift)   # never above the chart box
    if n == 1:
        return C.metrics(st)[0], b1 + Y_TITLE_SHIFT
    return C.metrics(st)[0], b1 + 2.85 + (k - (n - 1) / 2.0) * p + Y_TITLE_SHIFT


def rule_x_title(lines, st, plot, k, H, xlab_bottom):
    """k-th line of the x title: centred on the plot; last baseline X_TITLE_FROM_BOTTOM above the box bottom, but never
    within X_TITLE_MIN_GAP of the x tick labels."""
    n = len(lines)
    p = C.line_pitch(st)
    last = H - X_TITLE_FROM_BOTTOM
    first = last - (n - 1) * p
    first = max(first, xlab_bottom + X_TITLE_MIN_GAP + C.metrics(st)[1])
    return pen_x_for(lines[k], st, plot[0] + plot[2] / 2, 'c'), first + k * p + X_TITLE_SHIFT
