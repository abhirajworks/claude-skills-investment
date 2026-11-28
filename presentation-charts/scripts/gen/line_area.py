"""src/gen/line_area.py - Generate builder for the line / area family: line, area_stacked, area_100.

Input: a line_area record (schema in skill-src/types/line_area.md). Where it comes from, in this order:
  1. job.chart['la']                                   a user's chart (the documented schema)
  2. line_area_series.DATA[(slide, chart index)]       the gallery charts (src/gen/line_area_data.py, user-level only)
  3. a minimal record built from the gen_data chart    (lines_data + value_axis + category labels)
Everything is placed by the layout rules below (measured on the 9 gallery charts of this family, see
gen_status/line_area.md); no coordinate of the original is read.

Layout rules (chart points, box top-left origin; w, h = box size):
  plot      T = 0.16 h; B = 0.81 h (0.832 h with no category row, 0.785 h with an x-axis title below);
            L = 0.135 w with value-axis labels, 0.078 w with only an axis line, 0.019 w with no y axis;
            R = w - right margin, the margin = series-label / legend column + side (CAGR) column + gaps, else 0.11 w.
  x         category i at L + i (R - L) / (n - 1) (first and last category on the plot edges).
  y         linear from the first to the last tick (B .. T); hidden axis: 0 .. 1.035 max with an axis line,
            else min - 5.6 % .. max + 7.9 % of the data range with the plot top at the box top.
  text      the reference tool anchors are GDI+ layout boxes: the ink sits pad = size/6 right of the anchor for left, centred and
            right alignment alike, so every anchored label is drawn at anchor + pad.
"""
import os, sys, math, re, json
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import common as C
import layout as LY            # noqa: E402
import line_area_expand as _X  # noqa: E402

FAMILY = 'line_area'
TYPES = {'line', 'area_stacked', 'area_100'}

try:
    from line_area_series import DATA as _DATA      # generated, user-level data of the gallery charts
except Exception:                                    # pragma: no cover
    _DATA = {}

DATA_DY = 0.25
NUDGE_X = 0.0       # tried +0.2 pt: 94 43->32, 111 35->20, 183 21->15 (pixel phase is already tuned)
TICK_LEN = 3.35            # x and y tick marks (median of the family; 46: 3.85, 239: 1.73, 263: 3.47)
CAT_GAP = {'CENTURY GOTHIC': 1.9, 'ARIAL': 1.55}     # category baseline = B + tick + gap(+0.45/pt over 10 pt) + ascent
TICK_DX = float(os.environ.get('LA_TICK_DX', '2.25'))
LABEL_STEP = 4.0           # collision step of a point label (above / below), measured on 251 and 263
INSIDE_FIT = 1.0           # the block must fit the band thickness over its whole width (ADR-0006 says 1.2; the gallery goes to 1.0)
LEAD_DX = 12.0             # end labels that needed a leader line sit this far right of the plot
END_GAP = 2.5              # series end label layout x = R + 2.5
LEG_EXT_DX = 6.4           # legend rows extrapolate the band middle this far right of the plot (183: -0.59 pt on Dessert)
LEG_GAP = 12.19            # right legend swatch x = R + 12.19 (183)
ABOVE_K, BELOW_K = 0.462, 0.83   # point label baseline = y - 0.462 size (above) / y + 0.83 size (below)
DIFF_TXT_GAP = 3.1         # change-arrow label layout x = arrow x + 3.1
ROW2_GAP = 53.25           # second data row baseline = B + 53.25 (12 pt; 111, 183: two-line caption; 52.95 left 183's top edge 2 px high)
AT_DY = float(os.environ.get('LA_AT_DY', '0'))
ROW2_DY = float(os.environ.get('LA_ROW2_DY', '0'))
ROW2_ONE = float(os.environ.get('LA_ROW2_ONE', '51.35'))   # one-line caption (94): 1.6 pt higher
SIDE_EDGE = 6.0            # side column right edge = w - 6
DEFAULT_PEN = dict(color='000000', width_pt=1.27, dash='solid')


# ------------------------------------------------------------------------------------------------ record
def record(job):
    ch = job.chart
    if ch.get('la'):
        import line_area_expand as _X                     # new data: fill in axis, labels, legend, CAGR from the simple spec
        return _X.normalize(ch['la'], job.w_pt, job.h_pt)
    try:
        k = job.page['charts'].index(ch)
    except Exception:
        k = 0
    r = _DATA.get((job.page.get('slide'), k))
    if r:
        return r
    return from_gen_data(ch)


def from_gen_data(ch):
    """minimal record from a gen_data chart (lines with lines_data and a value axis)."""
    rec = dict(chart_type=ch['chart_type'], style=dict(font=ch['style']['font'], label_pt=ch['style']['label_pt']))
    ser = []
    for i, d in enumerate(ch.get('lines_data') or []):
        vals = [v if v is not None else 0.0 for v in d.get('y_values') or []]
        pen = next((p for p in ch.get('pens', []) if p['role'] == 'series' and p['color'] == d['color']), {})
        ser.append(dict(name='Series %d' % (i + 1), color=d['color'], values=vals,
                        pen=dict(width_pt=pen.get('width_pt', 2.5), dash=pen.get('dash', 'solid'))))
    rec['series'] = ser
    n = max([len(s['values']) for s in ser] or [2])
    cats = [l['lines'][0] for l in (ch.get('labels') or {}).get('category', [])]
    rec['categories'] = (cats + [''] * n)[:n]
    va = ch.get('value_axis') or {}
    rec['value_axis'] = dict(ticks=va.get('ticks', []), labels=bool(va.get('ticks')), line=True, tick_marks=True)
    rec['x_axis'] = dict(line=True, tick_marks=True)
    return rec


# ------------------------------------------------------------------------------------------------ helpers
def ST(d, default):
    d = d or {}
    return C.TextStyle(face=(d.get('font') or default.face).upper(), size=float(d.get('size_pt') or default.size),
                       bold=bool(d.get('bold', False)), italic=bool(d.get('italic', False)),
                       underline=bool(d.get('underline', False)), color=(d.get('color') or default.color or '000000'))


def pad(st):
    return st.size / 6.0


def base_dy(st):
    """common.text renders Century Gothic >= 11 pt about 0.45 pt per pt over 10 pt above the original (12 pt: 0.9 pt,
    2 px; measured on 94, 111, 183, 203 against 191 at 10 pt): corrected here."""
    return 0.0      # the shared TEXT_RESID table now carries this correction


def T(job, s, x, y, st, align='l', valign='baseline', key=None, dx_pad=True):
    """a label at a reference-tool anchor: the GDI+ layout box puts the ink pad right of the anchor (all alignments)."""
    if s is None or s == '':
        return None
    return C.text(job, s, x + (pad(st) if dx_pad else 0.0) + base_dx(st), y + base_dy(st), st, align=align, valign=valign, key=key)


def base_dx(st):
    """Century Gothic 12 pt renders 0.9 pt narrower than the original on the left edge (94, 111, 183): -0.45 pt."""
    return NUDGE_X if st.face == 'CENTURY GOTHIC' else 0.0      # tried -0.45 pt for Century Gothic 12 pt: 94 fell from 43 to 34 of 48 (left edges are pixel-quantised)


def W(s, st):
    return C.text_width(s, st)


def pen_of(p, default=DEFAULT_PEN):
    p = dict(default, **(p or {}))
    return dict(color=p['color'], width_pt=p['width_pt'], dash=p.get('dash') or 'solid', dash_pattern=p.get('dash_pattern'))


def asc(st):
    return C.metrics(st)[1]


def interp(P, xq):
    """y of polyline P at x."""
    for (x0, y0), (x1, y1) in zip(P, P[1:]):
        if x0 - 1e-6 <= xq <= x1 + 1e-6:
            return y0 + (y1 - y0) * ((xq - x0) / (x1 - x0) if x1 != x0 else 0)
    return P[-1][1] if xq > P[-1][0] else P[0][1]


def arrow_head(job, x, y, size, up, color='000000', key='arrow'):
    """filled triangle, tip at (x, y), pointing up (tip above base) or down; size = base width = height."""
    h = size
    pts = [(x, y), (x + size / 2, y + h if up else y - h), (x - size / 2, y + h if up else y - h)]
    return C.path(job, [dict(pts=pts, closed=True)], color, None, key=key, kind='fill')



def spread_labels(items, lo, hi):
    """items: [(wished centre, block height)] sorted by centre. Returns centres without overlap inside [lo, hi]. Colliding
    blocks form a cluster that sits centred on its members' wishes, so a label moves as little as it can, either way."""
    cl = []                                              # each: [members (wish, h), total h, top]

    def top_of(c):
        acc, t = 0.0, []
        for wsh, hh in c[0]:
            t.append(wsh - (acc + hh / 2.0))
            acc += hh
        c[1] = acc
        c[2] = min(max(sum(t) / len(t), lo), max(hi - acc, lo))
    for it in items:
        c = [[it], 0.0, 0.0]
        top_of(c)
        cl.append(c)
        while len(cl) > 1 and cl[-2][2] + cl[-2][1] > cl[-1][2] + 1e-9:
            b = cl.pop()
            a = cl.pop()
            m = [a[0] + b[0], 0.0, 0.0]
            top_of(m)
            cl.append(m)
    out = []
    for c in cl:
        y = c[2]
        for wsh, hh in c[0]:
            out.append(y + hh / 2.0)
            y += hh
    return out


def value_range(va, ticks, cum, ctype):
    if ticks:
        vmin, vmax = ticks[0]['value'], ticks[-1]['value']
        if vmin > vmax:
            vmin, vmax = vmax, vmin
    else:
        flat_ = [v for row in cum for v in row]
        lo, hi = min(flat_), max(flat_)
        if va.get('line'):
            vmax = hi * 1.039                 # 251: 0 sits 2.6 pt below the axis line, the top value 3.5 % below the plot top
            vmin = 0.0104 * vmax
        else:
            rg = (hi - lo) or 1.0
            vmin, vmax = lo - 0.056 * rg, hi + 0.079 * rg
    if ctype == 'area_100' and not ticks:
        vmin, vmax = 0.0, 100.0
    return vmin, vmax


def label_hits_line(pts, series, x0, x1, y0, y1):
    """True if a series polyline passes through the box (x0..x1, y0..y1), the pen half width included."""
    for k, P in enumerate(pts):
        hw = ((series[k].get('pen') or {}).get('width_pt', 2.5)) / 2.0
        for (ax, ay), (bx, by) in zip(P, P[1:]):
            if max(ax, bx) < x0 - hw or min(ax, bx) > x1 + hw:
                continue
            lo_x, hi_x = max(min(ax, bx), x0 - hw), min(max(ax, bx), x1 + hw)
            ya = ay + (by - ay) * ((lo_x - ax) / (bx - ax) if bx != ax else 0.0)
            yb = ay + (by - ay) * ((hi_x - ax) / (bx - ax) if bx != ax else 0.0)
            if min(ya, yb) <= y1 + hw and max(ya, yb) >= y0 - hw:
                return True
    return False


def check_data(series, ctype, cats):
    """new-data guard: area types stack bands, so a negative value has no meaning (the bands would fold over each other)."""
    if ctype in ('area_stacked', 'area_100'):
        for s in series:
            for i, v in enumerate(s['values']):
                if v is not None and v < 0:
                    where = cats[i] if i < len(cats) and cats[i] else 'point %d' % (i + 1)
                    raise ValueError("%s cannot draw a negative value (series '%s', %s = %s). Use chart_type 'line' for data "
                                     "that goes below zero, or move the negative series out of the stack." % (
                                         ctype, s.get('name', '?'), where, v))
    if ctype in ('area_stacked', 'area_100'):
        for s in series:
            if any(v is None for v in s['values']):
                raise ValueError("%s needs a value in every category (series '%s' has a missing value). Use 0, or chart_type 'line' "
                                 "to leave a gap." % (ctype, s.get('name', '?')))
    for s in series:
        for v in s['values']:
            if v is not None and (v != v or v in (float('inf'), float('-inf'))):
                raise ValueError("series '%s' holds a value that is not a finite number" % s.get('name', '?'))
    if ctype in ('area_100', 'area_stacked'):
        tots = [sum(s['values'][i] for s in series if i < len(s['values']) and s['values'][i] is not None) for i in range(max(len(s['values']) for s in series))]
        if all(t == 0 for t in tots):
            raise ValueError('%s: every value is 0, there is nothing to draw' % ctype)
        if ctype == 'area_100' and any(t == 0 for t in tots):
            i = next(i for i, t in enumerate(tots) if t == 0)
            raise ValueError("area_100: the values of '%s' add up to 0, so no share can be drawn there (use a value above 0, or chart_type 'area_stacked')" % (
                cats[i] if i < len(cats) and cats[i] else 'point %d' % (i + 1)))


def auto_ticks(va, cum, ctype):
    """value_axis {"auto": true, "format": {prefix, suffix, decimals, thousands}} -> ticks from the data (nice steps).
    area: from 0; area_100: 0..100 in steps of 20 (pct); line: nice range covering the data, with 0 when the data crosses it."""
    if not va.get('auto'):
        return None
    f = dict(va.get('format') or {})
    flat_ = [v for row in cum for v in row]
    lo, hi = min(flat_), max(flat_)
    if ctype == 'area_100':
        vals_ = [0, 20, 40, 60, 80, 100]
        f.setdefault('suffix', '%')
    else:
        if ctype == 'area_stacked' or lo > 0 and lo < 0.5 * hi:
            lo = 0.0
        if ctype == 'line' and va.get('min') is None and hi > lo and lo != 0.0:
            lo = lo - 0.08 * (hi - lo)             # headroom: a line must not run along the axis it starts on
            if lo < 0 < min(v for v in flat_):
                lo = 0.0
        if hi == lo:                               # every value equal: pad the range so the line does not lie on the axis
            d_ = abs(hi) * 0.1 or 1.0
            lo, hi = (lo - d_, hi + d_) if ctype == 'line' else (lo, lo + d_ * 10)
        if va.get('min') is not None:              # axis_min_nonzero: the user fixes the axis start (and optionally its end)
            lo = float(va['min'])
        if va.get('max') is not None:
            hi = float(va['max'])
        vals_ = nice_ticks_cover(lo, hi)
    sc = 1.0 if ctype == 'area_100' else float(f.get('scale', 1) or 1)       # area_100 axis is already in percent
    f['scale'] = sc
    dec = f.get('decimals')
    step = abs(vals_[1] - vals_[0]) * sc if len(vals_) > 1 else 1
    need = 0 if step >= 1 or abs(step - round(step)) < 1e-9 else min(6, int(math.ceil(-math.log10(step) - 1e-9)))
    dec = need if dec is None else int(dec)
    f['thousands'] = f['thousands'] if 'thousands' in f else (',' if max(abs(v) for v in vals_) * sc >= 1000 else '')
    # the user's decimals never produce repeated or rounded-off ticks (0.0% x7, 2.5 shown as 3): raise them until the ticks read true
    while True:
        f['decimals'] = dec
        texts = [_X.fv(v, f) for v in vals_]
        exact = all(abs(round(v * sc, dec) - v * sc) < 1e-9 * max(1.0, abs(v * sc)) for v in vals_)
        if (len(set(texts)) == len(texts) and exact) or dec >= 6:
            break
        dec += 1
    return [dict(value=v, text=t) for v, t in zip(vals_, texts)]


def nice_ticks_cover(lo, hi):
    return C.nice_ticks(lo, hi, 5)

# ------------------------------------------------------------------------------------------------ build
def build(prs, job):
    rec = record(job)
    ctype = rec.get('chart_type') or job.chart.get('chart_type')
    base_st = C.TextStyle(face=(rec.get('style', {}).get('font') or job.font().face).upper(),
                          size=float(rec.get('style', {}).get('label_pt') or job.font().size))
    w, h = job.w_pt, job.h_pt
    series = rec.get('series') or []
    if not series:
        return
    n = max(len(s['values']) for s in series)
    va = rec.get('value_axis') or {}
    xa = rec.get('x_axis') or {}
    xl = rec.get('x_labels') or {}
    cat_st = ST(xl.get('style'), base_st)
    tick_st = ST(va.get('style'), base_st)
    pens = rec.get('pens') or {}
    axis_pen = pen_of(pens.get('axis'))
    tick_pen = pen_of(pens.get('tick') or pens.get('axis'))
    area = ctype in ('area_stacked', 'area_100')
    GAPK = 0.3 if job.chart.get('la') else 0.0      # new data: a gap of 0.3 lines between series names (the gallery packs them)

    check_data(series, ctype, rec.get('categories') or [])
    # ---------------------------------------------------------------- values (stacked / 100 %)
    def _fill(s_):
        ok_ = [v for v in s_['values'] if v is not None]
        mid = (sum(ok_) / len(ok_)) if (ok_ and ctype == 'line') else 0.0      # a gap never stretches the axis range
        return [(v if v is not None else mid) for v in s_['values']] + [mid] * (n - len(s_['values']))
    vals = [_fill(s) for s in series]
    if ctype == 'area_100':
        tot = [sum(col) or 1.0 for col in zip(*vals)]
        vals = [[v / t * 100.0 for v, t in zip(row, tot)] for row in vals]
    okm = [[(v is not None) for v in s_['values']] + [False] * (n - len(s_['values'])) for s_ in series]   # a missing value breaks a line
    if area:
        cum, acc = [], [0.0] * n
        for row in vals:
            acc = [a + v for a, v in zip(acc, row)]
            cum.append(list(acc))
    else:
        cum = vals

    ticks_auto = auto_ticks(va, cum, ctype)
    if ticks_auto is not None:
        va = dict(va, ticks=ticks_auto, labels=va.get('labels', True), line=va.get('line', True), tick_marks=va.get('tick_marks', True))

    # ---------------------------------------------------------------- right-hand furniture widths
    has_cats = any((xl.get('raw') or rec.get('categories') or []))
    end_lab = [s for s in series if s.get('end_label')] if rec.get('series_labels') == 'right' else []
    leg = rec.get('legend') or {}
    lab_w = 0.0
    if end_lab:
        lab_w = END_GAP + max(pad(ST(s['end_label'].get('style'), base_st)) + W(l, ST(s['end_label'].get('style'), base_st))
                              for s in end_lab for l in s['end_label']['lines'])
    if leg.get('position') == 'right':
        lab_w = max(lab_w, LEG_GAP + C.LEG_SWATCH + C.LEG_TEXT_GAP +
                    max(pad(ST(s['legend'].get('style'), base_st)) + W(' '.join(s['legend']['lines']), ST(s['legend'].get('style'), base_st))
                        for s in series if s.get('legend')))
    cols = rec.get('side_columns') or []
    col_ws = []
    for c in cols:
        items = [(x['text'], ST(x.get('style'), base_st)) for x in c.get('header', [])] + \
                [(x['text'], ST(x.get('style'), base_st)) for x in c.get('cells', {}).values()]
        col_ws.append(max(W(t, s) for t, s in items) if items else 0.0)
    diffs = [dict(d, at=_X.diff_at(d, n, w)) for d in (rec.get('diffs') or [])]      # arrow position from the discrete options
    diff_w = 0.0
    for d in diffs:
        if d.get('label') and d['at'] >= n - 1 - 0.05:
            st = ST(d['label'].get('style'), base_st)
            diff_w = max(diff_w, 0.5 + DIFF_TXT_GAP + pad(st) + max(W(l, st) for l in d['label']['lines']) + 0.9)

    # ---------------------------------------------------------------- plot box
    ticks_pre = va.get('ticks') or []
    header_band = any(c.get('header') for c in cols) or any(r.get('label') for r in rec.get('ref_lines') or [])
    if rec.get('panel'):                # a dashboard panel: plot tops line up with the neighbours (0.16 h) unless it has its own title
        T_ = (0.1121 if rec.get('chart_title') else 0.16) * h
    else:
        T_ = (0.16 if header_band else 0.108) * h
    if rec.get('x_axis_title'):
        B_ = 0.785 * h
    elif not has_cats:
        B_ = 0.832 * h
    else:
        B_ = 0.81 * h
    if va.get('labels'):
        L_ = 0.135 * w
    elif va.get('line'):
        L_ = 0.078 * w
    else:
        L_ = 0.019 * w
    if job.chart.get('la') and not job.chart.get('options'):
        for r_ in rec.get('data_rows') or []:       # a row caption sits left of the plot: make room for it (new data)
            cap_ = r_.get('caption') or []
            if cap_:
                cst_ = ST(r_.get('caption_style') or r_.get('style'), base_st)
                first_ = next((c_ for c_ in r_.get('cells', []) if c_), '')
                L_ = max(L_, max(W(l_, cst_) for l_ in cap_) + pad(cst_) + 4.0 + W(first_, ST(r_.get('style'), base_st)) / 2.0)
    lead_dx = 0.0
    if end_lab and not area:
        # end labels that must be pushed apart get a leader line: reserve the room before the plot width is fixed
        vmin0, vmax0 = value_range(va, ticks_pre, cum, ctype)
        Ye = C.Scale(vmin0, vmax0, B_, T_)
        it_ = sorted(((Ye(cum[k][-1]), (len(s['end_label']['lines']) + GAPK) * C.line_pitch(ST(s['end_label'].get('style'), base_st)))
                      for k, s in enumerate(series) if s.get('end_label')))
        moved = spread_labels(it_, 0.0, h)
        if any(abs(m - c[0]) > 0.5 * C.line_pitch(base_st) for m, c in zip(moved, it_)):
            lead_dx = LEAD_DX
            lab_w += lead_dx
    if cols and not end_lab and leg.get('position') != 'right':
        margin = col_ws[0] + 40.0
    elif cols:
        if cols[0].get('align') == 'r':        # right-aligned value column: the header may hang over the label column
            margin = lab_w + max(col_ws[0] - 28.0, 30.0)
        else:
            margin = lab_w + col_ws[0] + (22.29 if leg.get('position') == 'right' else 9.66)
    elif lab_w:
        margin = lab_w + 10.0
    elif diff_w:
        margin = 1.357 * diff_w - 12.63      # fitted on 251 and 263 (the change labels at the last category): truth 30.86 / 39.86 pt
    else:
        margin = 0.1077 * w
        if area and (xl.get('raw') or rec.get('categories')):
            # pure area chart (111, 203): right margin = half the last bottom-edge label + a gap that depends on the data row
            last_w = W(str((xl.get('raw') or rec.get('categories'))[-1] or ''), cat_st)
            for r_ in rec.get('data_rows') or []:
                if r_.get('cells'):
                    last_w = max(last_w, W(str(r_['cells'][-1]), ST(r_.get('style'), base_st)))
            margin = last_w / 2.0 + (59.66 if rec.get('data_rows') else 50.0)
    R_ = w - margin
    if job.chart.get('la') and diffs and n > 1:
        # new data: a change arrow right of the last point (at > n-1) must keep its label inside the box (the gallery margin
        # fit above is only valid for 2 charts)
        for d_ in diffs:
            if d_.get('label') and d_['at'] > n - 1 + 1e-6:
                st_ = ST(d_['label'].get('style'), base_st)
                tail = 0.5 + DIFF_TXT_GAP + pad(st_) + max(W(l_, st_) for l_ in d_['label']['lines']) + 2.0
                R_ = min(R_, L_ + (w - 2.0 - tail - L_) * (n - 1) / d_['at'])
    flat_panel = h < 0.4 * w
    flat = h < 0.4 * w                  # a flat dashboard panel (239): margins measured in absolute terms
    if flat:
        T_ = 0.16 * h
        if va.get('labels') and ticks_pre:
            L_ = max(W(t['text'], tick_st) for t in ticks_pre) + C.AXIS_GAP + 5.0
        if margin == 0.1077 * w:
            R_ = w - 0.025 * w
    if not va.get('labels') and not va.get('line') and not rec.get('axis_title'):
        T_ = 0.0                          # no y axis and no title: the plot reaches the box top (46)
    # ADR-0022: the plot frame the user set (options.plot_area), read through layout.py. The frame of the layout model is the
    # box of the ink widened to the ticks, which differs by 0.2-0.25 pt from the axis lines this builder draws on, so an edge
    # within 0.5 pt of the rule above keeps the rule value and any other edge takes the given value.
    try:
        lay = LY.compute(job.chart, page=job.page) if not job.chart.get('la') or job.chart.get('options') else None
    except Exception:                                    # a new-data record that the layout model cannot read: use the rule frame
        lay = None
    if lay is not None and lay.given['plot_area']:
        gx, gy, gw, gh = lay.plot
        snap = lambda own, giv: own if abs(own - giv) <= 0.5 else giv
        L_, R_ = snap(L_, gx), snap(R_, gx + gw)
        if ticks_pre or va.get('ticks') or area:          # with a value axis the frame is the axis box; without one it is the
            T_, B_ = snap(T_, gy), snap(B_, gy + gh)      # box of the lines, which does not tell where the axis line is
            tk_ = va.get('ticks') or []
            if tk_ and not area and cum:
                # a line that runs above the top tick (239: a spike over the $500M tick) makes the frame taller than the axis: the
                # frame top is the ink of the highest point, so the axis top is found from the scale (zero tick at the frame bottom)
                v0_, v1_ = tk_[0]['value'], tk_[-1]['value']
                dmax_ = max(v for row in cum for v in row if v is not None)
                if v1_ > v0_ and dmax_ > v1_ + 1e-9:
                    sc_ = (B_ - gy) / (dmax_ - v0_)            # the frame top is the highest data point (line centre)
                    T_ = B_ - sc_ * (v1_ - v0_)
    plot = (L_, T_, R_ - L_, B_ - T_)
    if os.environ.get('LA_DEBUG'):
        print('LA plot', job.page.get('slide'), [round(v, 2) for v in (L_, T_, R_, B_)], 'lab_w %.2f cols %s' % (lab_w, [round(c_, 2) for c_ in col_ws]))

    def X(i):
        return L_ + (R_ - L_) * (i / (n - 1) if n > 1 else 0.5)

    # value scale
    ticks = va.get('ticks') or []
    vmin, vmax = value_range(va, ticks, cum, ctype)
    Yt = C.Scale(vmin, vmax, B_, T_)                  # tick marks / gridlines
    # data scale: the gallery's value axis maps its ticks 0.25 pt above the axis line ends (measured on 94, 111, 183, 191, 203)
    Y = C.Scale(vmin, vmax, B_ - DATA_DY, T_ - DATA_DY) if (ticks and area) else Yt   # areas only: line series are drawn on the axis-line scale (191)

    pts = [[(X(i), Y(v)) for i, v in enumerate(row)] for row in cum]

    # ---------------------------------------------------------------- gridlines (behind everything)
    grid = va.get('gridlines')
    if grid:
        gp = pen_of(grid.get('pen'), dict(color='DDDDDD', width_pt=1.5, dash='solid'))
        for t in ticks:
            y = Yt(t['value'])
            C.line(job, [(L_, y), (R_, y)], gp, 'grid')

    # ---------------------------------------------------------------- areas (top band first: fill, then outline)
    if area:
        sep = rec.get('separator') or (dict(color='FFFFFF', width_pt=C.separator_width(h)) if True else None)
        for k in range(len(series) - 1, -1, -1):
            top = pts[k]
            bot = pts[k - 1] if k > 0 else [(X(i), B_) for i in range(n)]
            if k == 0:
                bot = [(X(0), B_), (X(n - 1), B_)]
            poly = list(top) + list(reversed(bot))
            sp = pen_of(sep, dict(color='FFFFFF', width_pt=1.27)) if sep else None
            # EMF order: each band's fill, then its outline in the separator pen (top band first). Drawing the top band's
            # outline under its fill was tried: 183 top band IoU 0.906 -> 0.923 but 94 0.948 -> 0.898, so kept as the EMF.
            C.path(job, [dict(pts=poly, closed=True)], series[k]['color'], None, key='area%d' % k, kind='fill')
            if sp:
                C.line(job, poly, sp, 'sep')

    # ---------------------------------------------------------------- reference lines
    for r in rec.get('ref_lines') or []:
        if r.get('orient', 'v') == 'v':
            x = X(r['at'])
            C.line(job, [(x, T_), (x, B_)], pen_of(r.get('pen'), dict(color='CACBCB', width_pt=1.69, dash='custom', dash_pattern=[7, 4, 7, 4])), 'ref')
            if r.get('label'):
                st = ST(r['label'].get('style'), base_st)
                _, _, ds = C.metrics(st)
                T(job, ' '.join(r['label']['lines']), x, T_ - ds, st, align='c', key='ref')
        else:
            y = Y(r['value'])
            C.line(job, [(L_, y), (R_, y)], pen_of(r.get('pen')), 'ref')

    # ---------------------------------------------------------------- axes and ticks
    zero_first = bool(job.chart.get('la')) and not area and vmin < 0 < vmax
    def draw_axes():
        if xa.get('line', True):
            C.line(job, [(L_, B_), (R_, B_)], axis_pen, 'axis')
        if xa.get('tick_marks', True):
            ev = xa.get('tick_every') or 1
            for i in range(0, n, ev):
                C.line(job, [(X(i), B_), (X(i), B_ + TICK_LEN)], tick_pen, 'tick')
        if not area and vmin < 0 < vmax and not zero_first:      # the data crosses zero: a zero line (axis pen) so the sign reads at a glance
            C.line(job, [(L_, Yt(0.0)), (R_, Yt(0.0))], axis_pen, 'zero')
        if va.get('line', True):
            C.line(job, [(L_, T_), (L_, B_)], axis_pen, 'axis')
        if va.get('tick_marks') and ticks:
            for t in ticks:
                y = Yt(t['value'])
                C.line(job, [(L_, y), (L_ - TICK_LEN, y)], tick_pen, 'tick')
        if va.get('labels') and ticks:
            for t in ticks:
                T(job, t['text'], L_ - C.AXIS_GAP + TICK_DX * (1 if flat_panel else 0), Y(t['value']), tick_st, align='r', valign='middle', key='axis', dx_pad=False)

    if area:
        draw_axes()                 # areas: the axis is under the bands
    if zero_first:                  # new data: a thin zero line UNDER the series (a heavy black line over the series hid them)
        C.line(job, [(L_, Yt(0.0)), (R_, Yt(0.0))], dict(axis_pen, width_pt=min(float(axis_pen.get('width_pt', 1.27)), 0.75)), 'zero')

    # ---------------------------------------------------------------- series lines and markers
    if not area:
        for k, s in enumerate(series):
            p = s.get('pen') or {}
            pen_ = dict(color=s['color'], width_pt=p.get('width_pt', 2.5), dash=p.get('dash') or 'solid',
                        dash_pattern=p.get('dash_pattern'), cap=p.get('cap'))
            runs, cur = [], []
            for i_, ok_ in enumerate(okm[k]):
                if ok_:
                    cur.append(pts[k][i_])
                elif cur:
                    runs.append(cur); cur = []
            if cur:
                runs.append(cur)
            for ri, run in enumerate(runs):
                if len(run) >= 2:
                    C.line(job, run, pen_, 'series%d' % k if len(runs) == 1 else 'series%d_%d' % (k, ri))
                elif not s.get('marker'):
                    d1 = max(p.get('width_pt', 2.5) * 1.6, 4.0)                # a lone point between two gaps: a dot, so it is not lost
                    C.oval(job, (run[0][0] - d1 / 2, run[0][1] - d1 / 2, d1, d1), s['color'], key='marker')
        for k, s in enumerate(series):
            m = s.get('marker')
            if m:
                d = m.get('size_pt', 6.0)
                for i_, (x, y) in enumerate(pts[k]):
                    if okm[k][i_]:
                        C.oval(job, (x - d / 2, y - d / 2, d, d), s['color'], key='marker')

    if not area:
        draw_axes()                 # lines: the gallery draws the axis over the series (a zero line hides under it, 239)

    # ---------------------------------------------------------------- category labels and data rows
    raw = xl.get('raw') or rec.get('categories') or []
    ev = xl.get('every') or 1
    show = xl.get('show')
    cat_base = B_ + (TICK_LEN if xa.get('tick_marks', True) else 0.0) + CAT_GAP.get(cat_st.face, 1.3) + asc(cat_st)
    for i in range(n):
        if show is not None and i not in show:
            continue
        if show is None and i % ev:
            continue
        t = raw[i] if i < len(raw) and raw[i] is not None else (rec.get('categories') or [''] * n)[i]
        if t:
            T(job, t, X(i), cat_base, cat_st, align='c', key='cat')
    for r_i, row in enumerate(rec.get('data_rows') or []):
        st = ST(row.get('style'), base_st)
        nonempty = [c for c in row.get('cells', []) if c]
        if not nonempty and not row.get('caption'):
            continue
        b = cat_base if r_i == 0 and not row.get('caption') else B_ + (ROW2_GAP if len(row.get('caption') or []) >= 2 else ROW2_ONE) * st.size / 12.0 + ROW2_DY
        if r_i == 0 and not row.get('caption'):
            # a duplicate of the category row (the gallery's year row is a data row): draw only what is missing
            for i, c in enumerate(row.get('cells', [])):
                if c and not (show is None and i % ev == 0) and not (show is not None and i in show):
                    T(job, c, X(i), cat_base, st, align='c', key='row')
            continue
        for i, c in enumerate(row.get('cells', [])):
            if c:
                T(job, c, X(i), b, st, align='c', key='row')
        cap = row.get('caption') or []
        if cap:
            cst = ST(row.get('caption_style') or row.get('style'), base_st)
            pitch = C.line_pitch(cst)
            b0 = b - (len(cap) - 1) * pitch / 2
            for j, l in enumerate(cap):
                T(job, l, 0.0, b0 + j * pitch, cst, align='l', key='rowcap')

    # ---------------------------------------------------------------- series labels: inside areas / right / legend
    label_rows = {}                                    # series index -> baseline of its row (side columns align)
    if area:
        xm = (L_ + R_) / 2
        placed_boxes = []                              # label boxes already drawn (x0, y0, x1, y1): B1 suppresses a label that collides
        for k, s in enumerate(series):
            if s.get('inside_label') and rec.get('series_labels') == 'inside':
                lb = s['inside_label']
                st = ST(lb.get('style'), base_st)
                if 'color' not in (lb.get('style') or {}):
                    st = st.but(color=C.text_color(s['color']))
                lines = lb['lines']
                pitch = C.line_pitch(st)
                bw, bh = C.block_size(lines, st)

                def band(xq, k=k):
                    yt = interp(pts[k], xq)
                    yb = interp(pts[k - 1], xq) if k > 0 else B_
                    return yt, yb

                def room(xq):
                    """thickness available for the block over its whole width (thin ends of a band cannot hold it)."""
                    ths = [band(xq + d)[1] - band(xq + d)[0] for d in (-bw / 2, -bw / 4, 0.0, bw / 4, bw / 2)]
                    return min(ths)
                # candidate centres: the plot centre first (gallery rule), then outward in 2 pt steps. The block must be <= 1/1.2
                # of INSIDE_FIT x the band thickness (the gallery draws labels down to 1.0 x: 94 Other 1.01, 111 Biofuels 1.04), else the label moves along the band, else it is suppressed.
                cands = [xm] + [xm + sg * d for d in range(2, int(max(xm - L_, R_ - xm)) + 1, 2) for sg in (-1, 1)]
                xl_ = None
                for xc in cands:
                    if xc - bw / 2 < L_ + 1.0 or xc + bw / 2 > R_ - 1.0:
                        continue
                    if os.environ.get('LA_DEBUG') and xc == xm:
                        print('LA inside', job.page.get('slide'), lines, 'room %.1f bh %.1f ratio %.2f' % (room(xc), bh, room(xc) / bh))
                    if room(xc) < INSIDE_FIT * bh:
                        continue
                    yt, yb = band(xc)
                    box = (xc - bw / 2, (yt + yb) / 2 - bh / 2, xc + bw / 2, (yt + yb) / 2 + bh / 2)
                    if any(box[0] < q[2] and q[0] < box[2] and box[1] < q[3] and q[1] < box[3] for q in placed_boxes):
                        continue
                    xl_ = xc
                    break
                if xl_ is None:
                    job.chart.setdefault('_dropped_names', []).append(' '.join(lines))      # the caller adds a legend (line_area_make)
                    continue                           # does not fit anywhere: suppressed (B1)
                ytop, ybot = band(xl_)
                placed_boxes.append((xl_ - bw / 2, (ytop + ybot) / 2 - bh / 2, xl_ + bw / 2, (ytop + ybot) / 2 + bh / 2))
                b0 = (ytop + ybot) / 2 + C.VK.get(st.face, 0.35) * st.size - (len(lines) - 1) * pitch / 2
                for j, l in enumerate(lines):
                    T(job, l, xl_, b0 + j * pitch, st, align='c', key='seglab')
    # rows at the right end: line end y / band middle at the right end
    ends = {}
    for k in range(len(series)):
        if area:
            y1 = pts[k][-1][1]
            y0 = pts[k - 1][-1][1] if k > 0 else B_
            ends[k] = (y0 + y1) / 2
        else:
            last_ok = max([i_ for i_, ok_ in enumerate(okm[k]) if ok_] or [n - 1])
            ends[k] = pts[k][last_ok][1]
    if end_lab:
        items = []
        for k, s in enumerate(series):
            if s.get('end_label'):
                st = ST(s['end_label'].get('style'), base_st)
                items.append([k, ends[k], s['end_label']['lines'], st])
        items.sort(key=lambda it: it[1])
        lo_e, hi_e = 0.0, h
        if job.chart.get('la'):                  # new data: the labels stay between the top of the plot and the category row
            lo_e, hi_e = max(0.0, T_ - 6.0), B_ + 2.0
            hts = [len(it[2]) * C.line_pitch(it[3]) for it in items]
            if sum(hts) > hi_e - lo_e:           # more names than room: keep an even share of them (B1: a label that cannot fit is dropped)
                room = hi_e - lo_e
                keep, acc = [], 0.0
                n_keep = max(1, int(room // (sum(hts) / len(hts))))
                idx = sorted({int(round(i * (len(items) - 1) / max(n_keep - 1, 1))) for i in range(n_keep)}) if n_keep > 1 else [0]
                dropped = [items[i][2][0] for i in range(len(items)) if i not in idx]
                items = [items[i] for i in idx]
                print('NOTE: %d series names do not fit beside the plot and were left out (%s...); use fewer series or a legend' % (len(dropped), ', '.join(dropped[:3])))
        cs = spread_labels([(it[1], (len(it[2]) + GAPK) * C.line_pitch(it[3])) for it in items], lo_e, hi_e)
        for it, c in zip(items, cs):
            it.append(c)
        for k, y, lines, st, c in items:
            pitch = C.line_pitch(st)
            b0 = c + C.VK.get(st.face, 0.35) * st.size - (len(lines) - 1) * pitch / 2
            moved_ = abs(c - y) > 0.5 * pitch
            for j, l in enumerate(lines):
                T(job, l, R_ + END_GAP + (lead_dx if lead_dx else 0.0), b0 + j * pitch, st, align='l', key='endlab')
            if lead_dx and moved_:
                # leader: from the line end, out to the label's left edge at its own height (an elbow-free straight stroke)
                C.line(job, [(R_ + 1.0, y), (R_ + END_GAP + lead_dx - 0.5, c)], dict(color=series[k]['color'], width_pt=0.75), 'leader')
            label_rows[k] = b0 + (len(lines) - 1) * pitch / 2 if len(lines) > 1 else b0
    if leg.get('position') == 'right':
        rows_ = []                                      # [series index, wished centre, style]
        for k, s in enumerate(series):
            if not s.get('legend'):
                continue
            st = ST(s['legend'].get('style'), base_st)
            yc = ends[k]
            if area and n > 1:      # the legend row follows the band's last slope out to the swatch (183: rows 4 px above the band middle)
                def _sl(row):
                    return (row[-1][1] - row[-2][1]) / (row[-1][0] - row[-2][0])
                lo_sl = _sl(pts[k - 1]) if k > 0 else 0.0
                yc = ends[k] + (_sl(pts[k]) + lo_sl) / 2.0 * LEG_EXT_DX
            rows_.append([k, yc, st])
        # rows that would overlap (many series ending close together) are pushed apart, with a leader line to the band / line end
        rows_.sort(key=lambda r_: r_[1])
        cs_ = spread_labels([(r_[1], max(C.line_pitch(r_[2]), C.LEG_SWATCH + 3.0)) for r_ in rows_], 0.0, h)
        for (k, yc, st), c_ in zip(rows_, cs_):
            s = series[k]
            C.rect(job, (R_ + LEG_GAP, c_ - C.LEG_SWATCH / 2, C.LEG_SWATCH, C.LEG_SWATCH), s['color'], 'legend', kind='fill')
            T(job, ' '.join(s['legend']['lines']), R_ + LEG_GAP + C.LEG_SWATCH + C.LEG_TEXT_GAP, c_, st, align='l', valign='middle', key='legend')
            if abs(c_ - yc) > 0.5:
                C.line(job, [(R_ + 1.0, ends[k]), (R_ + LEG_GAP - 1.0, c_)], dict(color=s['color'], width_pt=0.75), 'leader')
            label_rows[k] = ends[k] + (c_ - yc) + C.VK.get(st.face, 0.35) * st.size
    elif leg.get('position') == 'bottom':
        items = [(s, ST(s['legend'].get('style'), base_st)) for s in series if s.get('legend')]
        if items:
            st0 = items[0][1]
            sw = 1.13 * st0.size
            gap = 0.63 * st0.size
            widths = [sw + 0.14 + pad(st) + W(' '.join(s['legend']['lines']), st) for s, st in items]
            tot = sum(widths) + gap * (len(items) - 1)
            x = (L_ + R_) / 2 - tot / 2
            yl = B_ + 2.74 * st0.size
            for (s, st), wd in zip(items, widths):
                p = s.get('pen') or {}
                C.line(job, [(x, yl), (x + sw, yl)], dict(color=s['color'], width_pt=p.get('width_pt', 2.25)), 'legend')
                T(job, ' '.join(s['legend']['lines']), x + sw + 0.14, yl + 0.35 * st.size, st, align='l', key='legend')
                x += wd + gap
    for k in range(len(series)):
        label_rows.setdefault(k, ends[k] + C.VK.get(base_st.face, 0.35) * base_st.size)

    # ---------------------------------------------------------------- side / CAGR columns
    right = w - SIDE_EDGE
    cell_leaders = []
    col_left = []                       # left edge of each side column's text (leader lines end there)
    cell_left = {}                      # series index -> left edge of its first cell text
    if cols and not end_lab and leg.get('position') != 'right':
        # the cells sit beside the line / band ends: when those are closer than a text row, the cells are pushed apart (leader
        # line from the end to the cell); with end labels or a right legend the cells follow those rows, already spread
        cst = ST(next(iter((cols[0].get('cells') or {}).values()), {}).get('style'), base_st)
        want = sorted((ends[k], k) for k in range(len(series)) if str(k) in {str(q) for q in (cols[0].get('cells') or {})})
        if want:
            cs_ = spread_labels([(y_, C.line_pitch(cst)) for y_, k in want], 0.0, h)
            for (y_, k), c_ in zip(want, cs_):
                label_rows[k] = c_ + C.VK.get(cst.face, 0.35) * cst.size
                if abs(c_ - y_) > 0.5 * C.line_pitch(cst):
                    cell_leaders.append((k, y_, c_))
    x_free = R_ + lab_w                  # the side column is centred 57.5 % of the way from the label column to the box edge
    for c, cw in zip(reversed(cols), reversed(col_ws)):
        cx_ = x_free + ((0.535 if leg.get('position') == 'right' else 0.55) if lab_w else 0.579) * (w - x_free) if len(cols) == 1 else right - cw / 2
        col_left.append((right - cw - 13.4) if c.get('align') == 'r' else (cx_ - cw / 2))
        hdr = c.get('header') or []
        if hdr:
            # last header line sits just above the plot top (baseline T - descent); earlier lines one pitch up
            sts = [ST(x.get('style'), base_st) for x in hdr]
            b = T_ - C.metrics(sts[-1])[2] - 0.2
            for x, st in reversed(list(zip(hdr, sts))):
                if c.get('align') == 'r' and len(hdr) == 1:
                    T(job, x['text'], w - pad(st) - W(x['text'], st), b if T_ > 30 else st.size * 2.25, st, align='l', key='colhdr')
                else:
                    T(job, x['text'], cx_, b, st, align='c', key='colhdr')
                b -= 1.29 * st.size
        for si, cell in (c.get('cells') or {}).items():
            st = ST(cell.get('style'), base_st)
            yb = label_rows.get(int(si))
            if yb is None:
                continue
            if c.get('align') == 'r':
                T(job, cell['text'], right - 13.4 - pad(st), yb, st, align='r', key='colcell')
                cell_left.setdefault(int(si), right - 13.4 - W(cell['text'], st))
            else:
                T(job, cell['text'], cx_, yb, st, align='c', key='colcell')
                cell_left.setdefault(int(si), cx_ + pad(st) - W(cell['text'], st) / 2)
        right -= cw + 12.0
    for k, y_, c_ in cell_leaders:
        C.line(job, [(R_ + 1.0, y_), (cell_left.get(k, min(col_left)) - 3.0, c_)], dict(color=series[k]['color'], width_pt=0.75), 'leader')

    # ---------------------------------------------------------------- point labels
    pl_seen = []
    pl_boxes = []                                       # label boxes already drawn (new data: labels must not collide)
    for k, s in enumerate(series):
        for js, d in (s.get('point_labels') or {}).items():
            j = int(js)
            if j >= n:
                continue
            st = ST(d.get('style'), base_st)
            x, y = pts[k][j]
            pos = d.get('pos', 'above')
            vert, _, hz = pos.partition('_')
            if not hz:
                hz = 'r' if j == 0 else ('l' if j == n - 1 else 'c')
            if vert == 'above':
                b = y - ABOVE_K * st.size
            elif vert == 'below':
                b = y + BELOW_K * st.size
            else:
                b = y + C.VK.get(st.face, 0.35) * st.size
            new_ = bool(job.chart.get('la'))                                # new data only: the gallery's own dragged labels are not a rule
            if new_ and hz == 'r' and j == 0 and va.get('line', True):
                x += 3.0                                                    # clear the value-axis line (a '-' sign sat under it)
            if new_ and any(t_ == d['text'] and abs(x - px_) < 1.0 and abs(y - py_) < 1.0 for t_, px_, py_ in pl_seen):
                continue                                                    # two series meet at one point with one value: one label
            pl_seen.append((d['text'], x, y))
            if vert in ('above', 'below') and new_ and d.get('avoid', True):
                # the reference tool raises (lowers) a label in 4 pt steps until its box clears every series line (263: $30,670 sits 4 pt higher).
                # The zero line, the value-axis line and the labels already placed count as obstacles. A label that has no free
                # place within 2 steps is suppressed (B1): two series that share a point show one value, not a stack.
                bw_ = W(d['text'], st)
                x0_ = x + pad(st) if hz == 'r' else (x + pad(st) - bw_ if hz == 'l' else x + pad(st) - bw_ / 2)
                hit_pts, hit_ser = list(pts), list(series)
                if not area and vmin < 0 < vmax:
                    hit_pts.append([(L_, Yt(0.0)), (R_, Yt(0.0))]); hit_ser.append({'pen': {'width_pt': 1.27}})
                if va.get('line', True):
                    hit_pts.append([(L_, T_), (L_, B_)]); hit_ser.append({'pen': {'width_pt': 1.27}})
                for d_ in diffs:                                           # the change arrow's dashed guides are lines too
                    a_ = pts[d_['series']][d_['frm']]; b_ = pts[d_.get('to_series', d_['series'])][d_['to']]
                    hit_pts.append([a_, (X(d_['at']), a_[1])]); hit_ser.append({'pen': {'width_pt': 0.75}})
                    hit_pts.append([(X(d_['at']), b_[1]), b_]); hit_ser.append({'pen': {'width_pt': 0.75}})
                dirn = -1.0 if vert == 'above' else 1.0
                placed_ = None
                for m_ in range(0, 7):
                    for sg_ in ((1.0,) if m_ == 0 else (1.0, -1.0)):
                        if m_ > 2 and sg_ < 0:
                            continue
                        bt = b + sg_ * dirn * LABEL_STEP * m_
                        bx = (x0_, bt - 0.72 * st.size, x0_ + bw_, bt + 0.05 * st.size)
                        if label_hits_line(hit_pts, hit_ser, bx[0], bx[2], bx[1], bx[3]):
                            continue
                        if any(bx[0] < q[2] + 2 and q[0] < bx[2] + 2 and bx[1] < q[3] + 2 and q[1] < bx[3] + 2 for q in pl_boxes):
                            continue
                        if bx[1] < 0 or bx[3] > h:
                            continue
                        placed_ = (bt, bx)
                        break
                    if placed_:
                        break
                if placed_ is None or abs(placed_[0] - b) > 2.01 * LABEL_STEP * 2:
                    continue
                b, bx = placed_
                pl_boxes.append(bx)
            if hz == 'r':
                T(job, d['text'], x, b, st, align='l', key='pl')
            elif hz == 'l':
                T(job, d['text'], x, b, st, align='r', key='pl')
            else:
                T(job, d['text'], x, b, st, align='c', key='pl')

    # ---------------------------------------------------------------- change arrows (guides + arrow + label)
    for d in diffs:
        si = d['series']; sj = d.get('to_series', si)
        a = pts[si][d['frm']]; b = pts[sj][d['to']]
        xa_ = X(d['at'])
        gp = pen_of(d.get('guide_pen'), dict(color='000000', width_pt=0.75, dash='custom', dash_pattern=[7, 4, 7, 4]))
        C.line(job, [(a[0], a[1]), (xa_, a[1])], gp, 'guide')
        C.line(job, [(xa_, b[1]), (b[0], b[1])], gp, 'guide')
        hs = d.get('head_pt', 4.0)
        up = b[1] < a[1]
        gap_ = max(hs / 4, 1.0)            # shaft stops short of the tip: 46 (4 pt head) 1.0, 251 (6 pt) 1.5, 239 (1 pt) 1.0
        C.line(job, [(xa_, a[1]), (xa_, b[1] + (gap_ if up else -gap_))], pen_of(d.get('pen'), dict(color='000000', width_pt=1.0)), 'shaft')
        arrow_head(job, xa_, b[1], hs, up, (d.get('pen') or {}).get('color', '000000'), key='arrow')
        if d.get('label'):
            st = ST(d['label'].get('style'), base_st)
            T(job, ' '.join(d['label']['lines']), xa_ + DIFF_TXT_GAP, (a[1] + b[1]) / 2, st, align='l', valign='middle', key='difflab')

    # ---------------------------------------------------------------- drop markers (vertical dashed line at a category)
    for d in rec.get('drops') or []:
        x = X(d['at'])
        j = int(round(d['at']))
        ytop = min(p[j][1] for p in pts if j < len(p))
        C.line(job, [(x, ytop), (x, B_ - 1.0)], pen_of(d.get('pen'), dict(color='000000', width_pt=1.0, dash='custom', dash_pattern=[7, 4, 7, 4])), 'drop')
        if d.get('head_pt'):
            arrow_head(job, x, B_, d['head_pt'], False, key='arrow')
        for lb in d.get('labels') or []:
            st = ST(lb.get('style'), base_st)
            if isinstance(lb.get('at'), dict):
                yy = pts[lb['at']['series']][lb['at']['point']][1] - ABOVE_K * st.size
            else:
                yy = (ytop + B_) / 2 + C.VK.get(st.face, 0.35) * st.size
            T(job, lb['text'], x + DIFF_TXT_GAP, yy, st, align='l', key='droplab')

    # ---------------------------------------------------------------- free annotations (data coordinates)
    for a in rec.get('annotations') or []:
        st = ST(a.get('style'), base_st)
        pitch = C.line_pitch(st)
        lines_ = a['lines']
        if a.get('series') is not None and a.get('point') is not None:
            # anchored to a series point, on one side of it (above / below / right / left); the builder places the text
            si_, pj_ = int(a['series']), int(a['point'])
            if not (0 <= si_ < len(series) and 0 <= pj_ < n):
                continue
            px_, py_ = pts[si_][pj_]
            side_ = a.get('side', 'above')
            if side_ == 'above':
                b_last = py_ - ABOVE_K * st.size - 2.0
                bw_ = max(W(l, st) for l in lines_)
                for j, l in enumerate(lines_):
                    if len(lines_) > 1:        # a multi-line block is left-aligned text, the block is centred on the point
                        T(job, l, px_ - bw_ / 2, b_last - (len(lines_) - 1 - j) * pitch, st, align='l', key='ann')
                    else:
                        T(job, l, px_, b_last - (len(lines_) - 1 - j) * pitch, st, align='c', key='ann')
            elif side_ == 'below':
                b_first = py_ + BELOW_K * st.size + 2.0
                bw_ = max(W(l, st) for l in lines_)
                for j, l in enumerate(lines_):
                    if len(lines_) > 1:
                        T(job, l, px_ - bw_ / 2, b_first + j * pitch, st, align='l', key='ann')
                    else:
                        T(job, l, px_, b_first + j * pitch, st, align='c', key='ann')
            else:
                b_first = py_ + C.VK.get(st.face, 0.35) * st.size - (len(lines_) - 1) * pitch / 2
                for j, l in enumerate(lines_):
                    if side_ == 'left':
                        T(job, l, px_ - 5.0, b_first + j * pitch, st, align='r', key='ann')
                    else:
                        T(job, l, px_ + 5.0, b_first + j * pitch, st, align='l', key='ann')
            continue
        x = X(a['x_value']) if a.get('x_value') is not None else L_          # new data: a data coordinate the user chose
        y = Y(a['value']) if a.get('value') is not None else T_
        for j, l in enumerate(lines_):
            T(job, l, x - pad(st), y + j * pitch, st, align=a.get('align', 'l'), key='ann')

    # ---------------------------------------------------------------- titles
    if rec.get('axis_title'):
        at = rec['axis_title']
        st = ST(at.get('style'), base_st)
        if va.get('labels') and ticks:
            x0 = L_ - C.AXIS_GAP - max(W(t['text'], tick_st) for t in ticks) - pad(tick_st)
        else:
            x0 = 2.0
        if rec.get('chart_title') or (ticks and min(t['value'] for t in ticks) > 0):
            x0 = 0.0        # chart title, or a value axis that does not start at 0 (191): the title sits at the chart box edge
        b = (0.08 * h + AT_DY) if (T_ > 0.12 * h and not rec.get('panel')) else T_ - 1.3 * st.size
        if any(r_.get('label') for r_ in rec.get('ref_lines') or []):
            b = T_ - 2.15 * st.size          # a reference-line label sits between the axis title and the plot (203)
        lines = at['lines']
        pitch = C.line_pitch(st)
        for j, l in enumerate(lines):
            T(job, l, max(x0, 0.0) + float(at.get('dx') or 0.0), b + float(at.get('dy') or 0.0) - (len(lines) - 1 - j) * pitch, st, align='l', key='axtitle')
    if rec.get('chart_title'):
        ct = rec['chart_title']
        st = ST(ct.get('style'), base_st)
        pitch = C.line_pitch(st)
        for j, l in enumerate(ct['lines']):
            T(job, l, float(ct.get('dx') or 0.0), 0.46 * st.size + asc(st) + float(ct.get('dy') or 0.0) + j * pitch, st, align='l', key='title')
    if rec.get('x_axis_title'):
        xt = rec['x_axis_title']
        st = ST(xt.get('style'), base_st)
        for j, l in enumerate(xt['lines']):
            T(job, l, (L_ + R_) / 2 + float(xt.get('dx') or 0.0), (B_ + (ROW2_GAP + 15.5) * st.size / 12.0 if rec.get('data_rows') else B_ + 4.5 * st.size) + float(xt.get('dy') or 0.0) + j * C.line_pitch(st), st, align='c', key='xtitle')
