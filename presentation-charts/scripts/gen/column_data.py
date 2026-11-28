"""src/gen/column_data.py - plain data -> column-family chart record (the shape src/gen/column.py draws).

    from column_data import make_page
    page, chart, warnings = make_page({
        "type": "clustered_column",                       # column | clustered_column | combo_column_line | floating_column
        "title": "...", "subtitle": "...", "source": "Source: ...",
        "categories": ["Q1", "Q2", "Q3"],
        "series": [{"name": "2023", "values": [10, 12, 9]}, {"name": "2024", "values": [11, 14, -2]}],
        "format": "$1,234.5M",                            # an example string, or {prefix, suffix, decimals, thousands}
    })

A person gives numbers, names and (optionally) a number format. Everything else is derived the way the reference tool does it:
nice axis ticks from the values (unit on the top tick only), labels above bars (below negative ones), legend swatches
from the series colours, category labels wrapped to the slot width, rotated -45 deg when a word does not fit, and thinned
out when even that is too dense, plot area and gap width from the gallery defaults (shrunk when the legend, the tick
labels or the rotated category labels need room). Warnings list what was changed or left out.

Spec keys (all optional except type, categories, series):
  type, categories (str or list of lines), series [{name, values, color?, colors?, kind: column|line, axis: left|right,
  labels: false}]; floating_column values are [low, high] pairs.
  format, axis ('auto' | 'none' | {min, max, step, format}), right_axis {min, max, step, format, title}, labels
  ('top'|'inside'|'none'), legend ('auto'|'right'|'bottom'|'top'|'none'), axis_title, gridlines (bool),
  reference_lines [{value, label, color}], point_colors {category: hex}, font, label_pt, box_emu [x, y, w, h],
  cluster_gap_after (list of cluster sizes is derived; one cluster per category).
"""
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import common as C            # noqa: E402

TYPES = ('column', 'clustered_column', 'combo_column_line', 'floating_column')
DASH = [7.0, 4.0, 7.0, 4.0]
LABEL_FLOOR = 9.0          # no chart text smaller than 9 pt (the gallery's smallest value / category text)
AXIS_CLEAR = 2.0           # a value label keeps 2 pt clear of the value-axis lines


def _fmt_hu(v, fmt):
    """common.fmt_value with half-away-from-zero rounding (the reference tool / PowerPoint print 55.25 as 55.3 at one decimal)."""
    d = (fmt or {}).get('decimals') if isinstance(fmt, dict) else None
    if d is not None and v is not None:
        from decimal import Decimal, ROUND_HALF_UP
        try:
            v = float(Decimal(repr(float(v))).quantize(Decimal(1).scaleb(-int(d)), rounding=ROUND_HALF_UP))
        except Exception:
            pass
    return C.fmt_value(v, fmt)


class SpecError(ValueError):
    pass


def _fmt_spec(spec, vals):
    f = spec.get('format')
    if isinstance(f, str):
        fm = C.infer_format(f)
        if fm is None:
            raise SpecError('format %r is not a number example such as "$1,234.5M" or "12%%"' % f)
        fm = dict(fm)
        # a value of 1,000 or more is printed with a thousands separator even when the example had none ('$1.0M' ->
        # '$1,500.0M'; the gallery prints '$1,270K', '1,132M')
        if not fm.get('thousands') and any(v is not None and abs(v) >= 1000 for v in vals):
            fm['thousands'] = ','
        return fm
    if isinstance(f, dict):
        return dict(f)
    flat = [abs(v) for v in vals if v is not None]
    dec = 0 if all(abs(v - round(v)) < 1e-9 for v in flat) else (1 if all(abs(v * 10 - round(v * 10)) < 1e-6 for v in flat) else 2)
    return dict(prefix='', suffix='', decimals=dec, thousands=',' if (flat and max(flat) >= 1000) else '')


def _plain(fm, step=None):
    """tick text format: the unit stays on the top tick only, the others are bare numbers"""
    d = fm.get('decimals', 0)
    if step is not None:
        d = 0 if abs(step - round(step)) < 1e-9 else max(1, min(3, len(('%.6f' % step).rstrip('0').split('.')[1])))
    return dict(decimals=d, thousands=fm.get('thousands', ''))


def _ticks(lo, hi, axis, fm):
    axis = axis if isinstance(axis, dict) else {}
    if axis.get('min') is not None and axis.get('max') is not None and axis.get('step'):
        a, b, step = float(axis['min']), float(axis['max']), float(axis['step'])
        n = int(round((b - a) / step))
        vals = [round(a + k * step, 10) for k in range(n + 1)]
    else:
        lo2, hi2 = axis.get('min', lo), axis.get('max', hi)
        vals = C.nice_ticks(min(lo2, 0.0) if axis.get('min') is None else lo2, max(hi2, 0.0) if axis.get('max') is None else hi2)
        if len(vals) < 2:
            vals = [0.0, 1.0]
    step = vals[1] - vals[0]
    tf = axis.get('format')
    topfmt = dict(C.infer_format(tf) or fm) if isinstance(tf, str) else (dict(tf) if isinstance(tf, dict) else dict(fm))
    pf = _plain(fm, step)
    topfmt = dict(topfmt, decimals=pf['decimals'])
    texts = [C.fmt_value(v, pf) for v in vals[:-1]] + [C.fmt_value(vals[-1], topfmt)]
    return vals, texts


def _align_zero(lt, ltx, laxis, lfm, rt, rtx, raxis, rfm, warn):
    """dual-axis combo: both value axes put 0 at the same height (the reference tool aligns the zero lines). Each axis keeps its own
    step; the axis with fewer steps below (or above) zero gets more, so both have the same number of steps on each side.
    Axes whose given min / max leave 0 out are kept as given."""
    def split(t):
        st_ = t[1] - t[0]
        if st_ <= 0 or not any(abs(v) < 1e-9 * max(1.0, abs(st_)) for v in t):
            return None
        return st_, int(round(-t[0] / st_)), int(round(t[-1] / st_))
    a, b = split(lt), split(rt)
    if not a or not b or (a[1], a[2]) == (b[1], b[2]):
        return lt, ltx, rt, rtx
    nb, na = max(a[1], b[1]), max(a[2], b[2])
    def redo(t, tx, ax, fm, sp):
        if (sp[1], sp[2]) == (nb, na):
            return t, tx
        ax = dict(ax) if isinstance(ax, dict) else {}
        ax.update(min=-nb * sp[0], max=na * sp[0], step=sp[0])
        return _ticks(ax['min'], ax['max'], ax, fm)
    lt, ltx = redo(lt, ltx, laxis, lfm, a)
    rt, rtx = redo(rt, rtx, raxis, rfm, b)
    warn.append('left and right value axes extended so that both zero lines sit at the same height')
    return lt, ltx, rt, rtx


def series_color(k):
    """colour of series k: the seven gallery colours, then the same hues darker, lighter, darker still, so that no two
    series of one chart share a colour (up to 28 series)."""
    base = C.DEFAULT_SERIES[k % len(C.DEFAULT_SERIES)].lstrip('#')
    r = k // len(C.DEFAULT_SERIES)
    if r == 0:
        return base.upper()
    f = {1: -0.35, 2: 0.45, 3: -0.55}.get(r, -0.65)
    rgb = [int(base[i:i + 2], 16) for i in (0, 2, 4)]
    out = [int(round(c * (1 + f))) if f < 0 else int(round(c + (255 - c) * f)) for c in rgb]
    return ''.join('%02X' % max(0, min(255, c)) for c in out)


def _style(font, size, **kw):
    d = dict(font=font, size_pt=size, bold=False, italic=False, underline=False, color='000000', angle_deg=0.0)
    d.update(kw)
    return d


def _block(text, size=None, color=None, font='Arial'):
    run = dict(rPr=({'sz': str(int(size * 100))} if size else {}), text=text)
    if color:
        run['color'] = color
    if size:
        run['latin'] = font
    return dict(paras=[dict(pPr={}, runs=[run])], text=text)


def make_page(spec):
    """returns (page, chart, warnings) for column.build(prs, Job(slide, box_emu, chart, page))."""
    warn = []
    typ = spec.get('type')
    if typ not in TYPES:
        raise SpecError('type must be one of %s, got %r' % (', '.join(TYPES), typ))
    cats_in = spec.get('categories')
    if not cats_in:
        raise SpecError('categories is empty')
    cats = [c if isinstance(c, list) else [str(c)] for c in cats_in]
    N = len(cats)
    ser = spec.get('series') or []
    if not ser:
        raise SpecError('series is empty')
    for k, s in enumerate(ser):
        if not isinstance(s.get('values'), list):
            raise SpecError('series %d (%s) has no values list' % (k, s.get('name')))
        if len(s['values']) != N:
            raise SpecError('series %r has %d values for %d categories' % (s.get('name'), len(s['values']), N))
    kinds = [s.get('kind') or ('line' if (typ == 'combo_column_line' and k > 0 and False) else 'column') for k, s in enumerate(ser)]
    if typ == 'combo_column_line':
        if not any(k == 'line' for k in kinds):
            raise SpecError('combo_column_line needs at least one series with "kind": "line"')
        if not any(k == 'column' for k in kinds):
            raise SpecError('combo_column_line needs at least one column series')
    else:
        if any(k == 'line' for k in kinds):
            raise SpecError('"kind": "line" is only for combo_column_line')
    colser = [s for s, k in zip(ser, kinds) if k == 'column']
    linser = [s for s, k in zip(ser, kinds) if k == 'line']
    if typ == 'column' and len(colser) > 1:
        raise SpecError('type "column" draws one bar per category; use "clustered_column" for %d series' % len(colser))
    if typ == 'floating_column' and len(colser) > 1:
        raise SpecError('type "floating_column" draws one floating bar per category (values are [low, high] pairs)')
    S = len(colser)
    floating = typ == 'floating_column'
    # a missing value is refused, never drawn as a gap or a zero (round 3 rule: a chart with missing values is not drawn)
    num = lambda x: isinstance(x, (int, float)) and not isinstance(x, bool) and x == x and abs(x) != float('inf')
    if floating:
        for i, v in enumerate(colser[0]['values']):
            if not (isinstance(v, (list, tuple)) and len(v) == 2 and all(num(x) for x in v)):
                raise SpecError('floating_column: category %r needs a [low, high] pair of numbers, got %r (missing values are '
                                'not drawn)' % (spec['categories'][i] if i < len(spec['categories']) else i, v))
    else:
        for s in ser:
            for i, v in enumerate(s['values']):
                if not num(v):
                    raise SpecError('series %r, category %r: value is missing or not a number (%r); give every value, a chart '
                                    'with missing values is not drawn' % (s.get('name'), spec['categories'][i] if i < len(spec['categories']) else i, v))

    font = (spec.get('font') or 'ARIAL').upper()
    size = float(spec.get('label_pt') or 11.0)
    box = tuple(spec.get('box_emu') or C.CHART_BOX)
    W, H = box[2] / 12700.0, box[3] / 12700.0
    sepw = C.separator_width(H)

    # ------------------------------------------------------------------ value ranges and formats
    numbers = []
    for s in colser:
        for v in s['values']:
            if v is None:
                continue
            numbers += list(v) if floating else [v]
    if not numbers:
        raise SpecError('no numeric values to draw')
    all_nums = list(numbers) + [v for s in linser for v in s['values'] if v is not None]
    fm = _fmt_spec(spec, all_nums)
    lo, hi = min(numbers), max(numbers)
    left_lines = [s for s in linser if (s.get('axis') or 'left') == 'left']
    right_lines = [s for s in linser if s.get('axis') == 'right']
    for s in left_lines:
        vs = [v for v in s['values'] if v is not None]
        if vs:
            lo, hi = min(lo, min(vs)), max(hi, max(vs))
    # reference lines sit on the left value scale: the scale (and, without an axis, the hidden scale that sets the
    # headroom) covers every line value, so a line above the tallest bar or below the lowest is drawn at its true value
    refs = spec.get('reference_lines') or []
    if not isinstance(refs, list):
        raise SpecError('reference_lines must be a list of {value, label, color}')
    ref_vals = []
    for r in refs:
        if not isinstance(r, dict) or not num(r.get('value')):
            raise SpecError('reference_lines entries need a numeric "value", got %r' % (r.get('value') if isinstance(r, dict) else r))
        ref_vals.append(float(r['value']))
    lo_s, hi_s = min([lo] + ref_vals), max([hi] + ref_vals)
    axis = spec.get('axis', 'auto')
    has_axis = axis != 'none'
    if floating and has_axis and not (isinstance(axis, dict) and axis.get('min') is not None):
        axis = dict(axis) if isinstance(axis, dict) else {}
        # floating bars: the axis starts below the lowest bar (bars hang in the air), not at 0
        span = hi_s - lo_s
        ax_ticks = C.nice_ticks(lo_s - 0.12 * span, hi_s, 5)
        axis.setdefault('min', ax_ticks[0])
    ticks, tick_texts = _ticks(lo_s, hi_s, axis if isinstance(axis, dict) else {}, fm)
    # a label printed under the lowest bar needs room above the category row: one more tick step down when it is tight
    need_lbl = (size * 1.25 + 4.0) / (0.62 * H) * (ticks[-1] - ticks[0])
    if spec.get('labels', 'top') != 'none' and (lo < 0 or floating) and ticks[0] > lo - need_lbl and not (isinstance(axis, dict) and axis.get('min') is not None):
        step0 = ticks[1] - ticks[0]
        ticks = [round(ticks[0] - step0, 10)] + ticks
        tick_texts = [C.fmt_value(ticks[0], _plain(fm, step0))] + tick_texts
    if ref_vals and spec.get('legend') == 'top' and len(ticks) > 1 and not (isinstance(axis, dict) and axis.get('max') is not None) \
            and max(ref_vals) >= ticks[-1] - 1e-9 * max(1.0, abs(ticks[-1])):
        # a line on the top tick would lie on the top legend (it sits just above the plot): one more step of headroom
        step0 = ticks[-1] - ticks[-2]
        ax2 = dict(axis) if isinstance(axis, dict) else {}
        ax2.update(min=ticks[0], max=round(ticks[-1] + step0, 10), step=step0)
        ticks, tick_texts = _ticks(ticks[0], ax2['max'], ax2, fm)
    vmin, vmax = ticks[0], ticks[-1]
    span_d = (hi - lo) if floating else (max(hi, 0.0) - min(lo, 0.0))
    span_s = (hi_s - lo_s) if floating else (max(hi_s, 0.0) - min(lo_s, 0.0))
    if span_d > 0 and span_s > 3 * span_d:
        warn.append('reference line(s) widen the value scale %.0f times: the bars are short' % (span_s / span_d))

    rticks = rtexts = None
    if right_lines:
        rv = [v for s in right_lines for v in s['values'] if v is not None]
        ra = spec.get('right_axis') or {}
        rfm = C.infer_format(ra['format']) if isinstance(ra.get('format'), str) else dict(ra.get('format') or _fmt_spec({}, rv))
        rticks, rtexts = _ticks(min(rv + [0.0]) if rv else 0.0, max(rv + [1.0]) if rv else 1.0, ra, rfm)

    if rticks and has_axis:
        ticks, tick_texts, rticks, rtexts = _align_zero(ticks, tick_texts, axis, fm, rticks, rtexts,
                                                        spec.get('right_axis') or {}, rfm, warn)
        vmin, vmax = ticks[0], ticks[-1]
    for rv in ref_vals:          # only a given axis min / max can leave a line out: refuse rather than draw it wrong
        if not (vmin - 1e-9 * max(1.0, abs(vmin)) <= rv <= vmax + 1e-9 * max(1.0, abs(vmax))):
            raise SpecError('reference line value %s lies outside the value axis (%s to %s); widen "axis" min / max or '
                            'leave them out so that the axis covers the line' % (_fmt_hu(rv, fm), _fmt_hu(vmin, fm), _fmt_hu(vmax, fm)))

    # ------------------------------------------------------------------ layout (plot area fractions)
    legend_pos = spec.get('legend', 'auto')
    names = [s.get('name') or 'Series %d' % (k + 1) for k, s in enumerate(ser)]
    if legend_pos == 'auto':
        legend_pos = 'right' if (len(ser) > 1) else 'none'
    st = C.TextStyle(face=font, size=size)
    L = 0.135 if has_axis else 0.0232
    if has_axis:
        need = max(C.text_width(t, st) for t in tick_texts) + 3.1 + 0.00875 * H + 8
        L = max(L, need / W)
    R = 0.81 if has_axis else 0.9884
    if rticks:
        rneed = max(C.text_width(t, st) for t in rtexts) + 3.2 + 0.00875 * H + 8
        R = min(R, 1 - rneed / W)
    legend_w = 0.0
    legend_h_rows = 0
    leg_lines = [[n] for n in names]
    if legend_pos == 'right' and names:
        # a long series name is wrapped to the legend column (at most 0.2 x the chart width, never narrower than its
        # longest word), as the reference tool wraps legend text, instead of pushing the legend past the chart box
        cap = max(0.2 * W, max(C.text_width(w_, st) for n in names for w_ in n.split()))
        leg_lines = [C.wrap(n, st, cap) if C.text_width(n, st) > cap else [n] for n in names]
        if any(len(l) > 1 for l in leg_lines):
            warn.append('long legend names wrapped to %.0f pt' % cap)
    if legend_pos != 'none' and len(ser) >= 1:
        ent = [C.LEG_SWATCH + C.LEG_TEXT_GAP + max(C.text_width(l, st) for l in ls) for ls in leg_lines]
        legend_w = max(ent)
        if legend_pos == 'right':
            share = 1 - R if has_axis else 1 - 0.9884
            if legend_w + 24 > (1 - R) * W:
                R = 1 - (legend_w + 24) / W
                if R < 0.45:
                    raise SpecError('legend is too wide for the chart (longest name %.0f pt); shorten series names or use "legend": "bottom"' % legend_w)
                warn.append('plot area narrowed to make room for the legend')
        else:
            total = sum(ent) + 9.0 * (len(ent) - 1)
            legend_h_rows = max(1, int(math.ceil(total / (W - 16))))
    top = 0.16
    if legend_pos == 'top':
        top = 0.16 + 0.04 * legend_h_rows
    groups_n = N
    pw = (R - L) * W
    slot = pw / groups_n
    bar_frac = (2.0 / 3.0) if S <= 1 else 0.8
    if N > 14:
        bar_frac = 0.75 if S <= 1 else 0.85
    nslots = N * max(S, 1)
    bar_w = bar_frac * pw / nslots

    # ------------------------------------------------------------------ category labels: wrap, shrink, rotate, thin out
    def _wrap_all(cs_):
        out = []
        for c in cats:
            ls = []
            for l in c:
                ls += C.wrap(l, cs_, slot - 6) or [l]
            out.append(ls)
        return out

    def _fits(cs_):
        cl = _wrap_all(cs_)
        bad = any(C.text_width(l, cs_) > slot - 2 for ls in cl for l in ls) or any(len(ls) > 3 for ls in cl)
        return cl, not bad
    cst = st
    cat_lines, ok = _fits(cst)
    sz = size
    while not ok and sz > LABEL_FLOOR:         # shrink the category text (to 9 pt) before rotating it
        sz -= 0.5
        cst = C.TextStyle(face=font, size=sz)
        cat_lines, ok = _fits(cst)
    angle = 0.0
    thin = 1
    if not ok:
        cst = st
        angle = -45.0
        cat_lines = [list(c) if len(c) == 1 else [' '.join(c)] for c in cats]
        sz = size
        while slot < 1.45 * C.line_pitch(cst) and sz > LABEL_FLOOR:    # rotated: shrink until every label has its own slot
            sz -= 0.5
            cst = C.TextStyle(face=font, size=sz)
        pitch = C.line_pitch(cst)
        if slot < 1.45 * pitch:
            thin = int(math.ceil(1.45 * pitch / slot))
            warn.append('category labels rotated and thinned out (every %d of %d)' % (thin, N))
        else:
            warn.append('category labels rotated -45 deg: they do not fit the %.0f pt slot' % slot)
    if sz < size:
        warn.append('category labels shrunk to %.1f pt to fit' % sz)
    bottom_limit = 0.9435 * H - 10 if legend_pos == 'bottom' else 0.975 * H
    if legend_pos == 'bottom':
        bottom_limit -= (legend_h_rows - 1) * 1.2945 * size
    if angle:               # a label longer than the room allows (plot kept at >= 0.62 H) is cut with an ellipsis
        maxw = (bottom_limit - C.CAT_TOP_GAP - 0.62 * H - cst.size) / math.sin(math.radians(45))
        cut = 0
        for i, ls in enumerate(cat_lines):
            t = ls[0]
            if C.text_width(t, cst) > maxw:
                while len(t) > 1 and C.text_width(t + '…', cst) > maxw:
                    t = t[:-1]
                cat_lines[i] = [t.rstrip() + '…']; cut += 1
        if cut:
            warn.append('%d category label(s) shortened with an ellipsis (longer than %.0f pt)' % (cut, maxw))
    if angle:
        room = max(C.text_width(l, cst) for ls in cat_lines for l in ls) * math.sin(math.radians(45)) + cst.size
    else:
        room = max(len(ls) for ls in cat_lines) * C.line_pitch(cst)
    B = min(0.81, (bottom_limit - C.CAT_TOP_GAP - room) / H)
    if B < 0.55:
        raise SpecError('category labels need %.0f pt below the plot: too long or too many categories' % room)
    if has_axis and B < 0.81:
        warn.append('plot area shortened to make room for the category labels')
    # the plot-area setting of the new chart (user-level option options.plot_area, insets as fractions of the box) and
    # the gap setting (gap / bar width; per cluster for clustered charts)
    plot_area = dict(exact=True, L=round(L, 5), T=round(top, 5), R=round(1 - R, 5), B=round(1 - B, 5))
    gap_set = round((1 - bar_frac) / bar_frac * (max(S, 1) if S > 1 else 1), 4)
    layout = {}
    if not has_axis:
        layout['axis_min'], layout['axis_max'] = vmin, vmax

    # ------------------------------------------------------------------ stacks, segments, labels
    sname = [s.get('name') or 'Series %d' % (k + 1) for k, s in enumerate(ser)]
    colnames = [n for n, k in zip(sname, kinds) if k == 'column']
    series_out, colors = [], []
    for k, s in enumerate(ser):
        col = (s.get('color') or series_color(k)).upper().lstrip('#')
        colors.append(col)
        series_out.append(dict(name=sname[k], color=col))
    col_idx = [k for k, kd in enumerate(kinds) if kd == 'column']
    lin_idx = [k for k, kd in enumerate(kinds) if kd == 'line']
    stacks, ranges = [], {}
    labels = {'category': [], 'stack_top': [], 'stack_bottom': [], 'segment': [], 'axis_tick': [], 'axis_title': [],
              'annotation': [], 'series_point_label': []}
    lbl_mode = spec.get('labels', 'top')
    ptc = spec.get('point_colors') or {}
    # label size: shrink a little rather than print over the neighbour
    def lab_text(v):
        return _fmt_hu(v, fm)
    lab_size = size
    lab_rot = False
    drop_lbl = set()                 # (series index, category index) whose value label would touch a neighbour
    if lbl_mode == 'inside':
        texts = [lab_text(v) for s in colser for v in s['values'] if v is not None and not floating]
        if texts:
            wmax = max(C.text_width(t, C.TextStyle(face=font, size=lab_size)) for t in texts)
            avail = bar_w * 1.1
            while wmax > avail and lab_size > LABEL_FLOOR:
                lab_size -= 0.5
                wmax = max(C.text_width(t, C.TextStyle(face=font, size=lab_size)) for t in texts)
            if wmax > avail:
                lbl_mode = 'none'
                warn.append('value labels suppressed: %.0f pt wide, bars are %.0f pt' % (wmax, avail))
            elif lab_size < size:
                warn.append('value labels shrunk to %.1f pt to fit the bars' % lab_size)
    elif lbl_mode != 'none':
        # labels above (below, for negative values) the bars: a label may be wider than its bar as long as it touches
        # no other label and no other bar. Shrink the text (to 8 pt), then drop only the labels that still touch.
        px_, py_, ph_ = L * W, top * H, (B - top) * H
        vspan = (vmax - vmin) or 1.0
        ys = lambda v: py_ + ph_ * (vmax - v) / vspan
        cgap = gap_set
        wbar = pw / (N * max(S, 1) + N * cgap)
        def bar_x(i, j):
            return px_ + i * (max(S, 1) * wbar + cgap * wbar) + cgap * wbar / 2 + j * wbar
        base_v0 = vmin if vmin > 0 else (0.0 if vmax > 0 else vmax)
        bars_r, items = [], []
        for i in range(N):
            for j, k in enumerate(col_idx):
                v = ser[k]['values'][i]
                if v is None:
                    continue
                x0 = bar_x(i, j)
                lo_, hi_ = (min(v), max(v)) if floating else (min(v, base_v0), max(v, base_v0))
                bars_r.append((x0, x0 + wbar, ys(hi_), ys(lo_), (k, i)))
                if ser[k].get('labels', True) is False:
                    continue
                if floating:
                    items.append(((k, i), x0 + wbar / 2, lab_text(v[1]), 'up', ys(hi_)))
                    if lab_text(v[0]) != lab_text(v[1]):      # a zero-length pair [8, 8] gets one label
                        items.append(((k, i), x0 + wbar / 2, lab_text(v[0]), 'down', ys(lo_)))
                else:
                    items.append(((k, i), x0 + wbar / 2, lab_text(v), 'down' if v < 0 else 'up', ys(v)))

        def boxes(sz_, rot_=False):
            out = []
            h_ = 1.25 * sz_
            for key_, cx_, t_, d_, y_ in items:
                tw_ = C.text_width(t_, C.TextStyle(face=font, size=sz_)) + 3.0
                w_, hh_ = (h_, tw_) if rot_ else (tw_, h_)
                y0_, y1_ = (y_ - 3.0 - hh_, y_ - 3.0) if d_ == 'up' else (y_ + 2.0, y_ + 2.0 + hh_)
                x0_ = cx_ - w_ / 2
                if has_axis:              # the builder moves a label off the value-axis line (2 pt clear)
                    x0_ = max(x0_, px_ + AXIS_CLEAR - 1.5)
                    if rticks:
                        x0_ = min(x0_, px_ + pw - AXIS_CLEAR + 1.5 - w_)
                out.append((x0_, x0_ + w_, y0_, y1_, key_))
            return out

        def clashes(bx):
            hit = [0] * len(bx)
            for a_ in range(len(bx)):
                for b_ in range(a_ + 1, len(bx)):
                    A, Bq = bx[a_], bx[b_]
                    if A[0] < Bq[1] - 0.5 and Bq[0] < A[1] - 0.5 and A[2] < Bq[3] - 0.5 and Bq[2] < A[3] - 0.5:
                        hit[a_] += 1; hit[b_] += 1
                for br in bars_r:                   # a label over a neighbouring bar
                    if br[4] == bx[a_][4]:
                        continue
                    ox = min(bx[a_][1] - 1.5, br[1]) - max(bx[a_][0] + 1.5, br[0])     # text without its side padding
                    oy = min(bx[a_][3], br[3]) - max(bx[a_][2], br[2])
                    if ox > 1.5 and oy > 0.5:
                        hit[a_] += 1
            return hit
        if items:
            sz_h = size
            while any(clashes(boxes(sz_h))) and sz_h > LABEL_FLOOR:
                sz_h -= 0.5
            if any(clashes(boxes(sz_h))) or sz_h < size - 1.0:
                # horizontal labels need more than a small shrink: print them vertically (reading upward) in the bar's column
                sz_r = size
                while any(clashes(boxes(sz_r, True))) and sz_r > LABEL_FLOOR:
                    sz_r -= 0.5
                if not any(clashes(boxes(sz_r, True))):
                    lab_rot, lab_size = True, sz_r
                    warn.append('value labels printed vertically: horizontal labels are wider than the bars')
                    if sz_r < size:
                        warn.append('value labels shrunk to %.1f pt' % sz_r)
            if not lab_rot:
                lab_size = sz_h
                if any(clashes(boxes(lab_size))):
                    # even 9 pt labels, horizontal or vertical, would touch a neighbour: no value labels at all (never
                    # a chart where some bars have a label and others silently have none)
                    lbl_mode = 'none'
                    lab_size = size
                    warn.append('value labels switched off: at %.0f pt, horizontal or vertical, they would touch each other or '
                                'a neighbouring bar (use a wider chart, fewer series or "labels": "inside")' % LABEL_FLOOR)
                elif lab_size < size:
                    warn.append('value labels shrunk to %.1f pt so that none touches another' % lab_size)
    lstyle = _style(font, lab_size, angle_deg=(-90.0 if lab_rot else 0.0))
    cstyle = _style(font, cst.size, angle_deg=angle)
    n_st = 0
    cluster_end = []
    for i in range(N):
        for j, k in enumerate(col_idx):
            sid = 's%d' % n_st
            v = ser[k]['values'][i]
            col = (ptc.get(' '.join(cats[i])) or (ser[k].get('colors') or [None] * N)[i] or colors[k]).upper().lstrip('#')
            seg = dict(id=sid + '_0', series=sname[k], value=None, share=None, color=col, label=None, hairline=False)
            if v is not None:
                if floating:
                    seg['value'] = None
                    ranges[seg['id']] = [float(v[0]), float(v[1])]
                else:
                    seg['value'] = float(v)
            stack = dict(id=sid, category=None, total=None, segments=[seg])
            stacks.append(stack)
            if v is not None and lbl_mode != 'none' and ser[k].get('labels', True) is not False and (k, i) not in drop_lbl:
                if floating:
                    labels['stack_top'].append(dict(target=sid, lines=[lab_text(v[1])], style=lstyle))
                    if lab_text(v[0]) != lab_text(v[1]):      # a zero-length pair [8, 8]: one label, above the hairline
                        labels['stack_bottom'].append(dict(target=sid, lines=[lab_text(v[0])], style=lstyle))
                elif lbl_mode == 'inside':
                    labels['segment'].append(dict(target=seg['id'], lines=[lab_text(v)], style=lstyle))
                else:
                    labels['stack_top'].append(dict(target=sid, lines=[lab_text(v)], style=lstyle))
            n_st += 1
        cluster_end.append(n_st - 1)
    # categories: one per bar (single series) or one per cluster (untargeted -> centred under the cluster)
    for i in range(N):
        if thin > 1 and i % thin:
            continue
        rec = dict(target=('s%d' % (i * max(S, 1))) if S <= 1 else None, lines=cat_lines[i], style=cstyle)
        labels['category'].append(rec)
    if thin > 1 and S > 1:
        pass
    if thin > 1 and S > 1:
        raise SpecError('too many clusters (%d) for category labels' % N)
    # value-axis tick strings (builder draws them from value_axis.ticks; axis_tick records carry the style)
    va = dict(orient='y', pct=False, scale='linear', ticks=[dict(text=t, value=v) for v, t in zip(ticks, tick_texts)]) if has_axis else None
    if has_axis:
        labels['axis_tick'] = [dict(target=None, lines=[t], style=_style(font, size)) for t in tick_texts]
    options = {}
    options['plot_area'] = plot_area
    options['cluster_gap' if S > 1 else 'bar_gap'] = gap_set
    # the user's own the reference tool settings win (ADR-0022): plot_area {L, T, R, B, unit 'pt'} edge positions in the chart box,
    # bar_gap / cluster_gap (gap / bar width)
    for k_, v_ in (spec.get('options') or {}).items():
        options[k_] = v_
    if rticks:
        options['value_axis_y'] = [dict(position='left', values=tick_texts), dict(position='right', values=rtexts)]
    if S > 1:
        options['gap_columns'] = dict(at=cluster_end[:-1] + [cluster_end[-1]], derived=True)
    # axis titles
    if spec.get('axis_title'):
        labels['axis_title'].append(dict(target=None, lines=[spec['axis_title']], style=_style(font, size),
                                         anchor=dict(near_stack='s0')))
    if spec.get('right_axis', {}).get('title') and rticks:
        labels['axis_title'].append(dict(target=None, lines=[spec['right_axis']['title']], style=_style(font, size),
                                         anchor=dict(near_stack='s%d' % (n_st - 1))))
    # reference lines
    pens = [dict(role='separator', color='FFFFFF', width_pt=sepw, dash='solid', dash_pattern=None, count=1)]
    if has_axis:
        pens += [dict(role='axis', color='000000', width_pt=sepw, dash='solid', dash_pattern=None, count=1),
                 dict(role='tick', color='000000', width_pt=sepw, dash='solid', dash_pattern=None, count=1)]
    else:
        pens += [dict(role='axis', color='000000', width_pt=sepw, dash='solid', dash_pattern=None, count=1)]
    if spec.get('gridlines') and has_axis:
        pens.append(dict(role='grid', color='DDDDDD', width_pt=sepw, dash='solid', dash_pattern=None, count=1))
    for r, rv in zip(refs, ref_vals):
        pens.append(dict(role='ref_line', color=(r.get('color') or '000000').upper().lstrip('#'), width_pt=2 * sepw,
                         dash='custom', dash_pattern=DASH, count=1))
        # the value is printed under the label unless the label already shows it ('2019 target for 2024: $1,500m');
        # 'value' tells the builder where the line goes (never read back from the label's text, which may hold a year)
        lab = str(r['label']) if r.get('label') not in (None, '') else ''
        # a long label wraps to a quarter of the chart width (the block sits right of the plot, which narrows for it)
        cap = 0.25 * W
        lines_ = (C.wrap(lab, st, cap) or [lab]) if lab and C.text_width(lab, st) > cap else ([lab] if lab else [])
        if any(C.text_width(l, st) > 0.3 * W for l in lines_):
            raise SpecError('reference line label %r has a word wider than %.0f pt; shorten it' % (lab, 0.3 * W))
        if not C.label_shows_value(lab, rv):
            lines_.append(lab_text(rv))
        labels['annotation'].append(dict(target=None, lines=lines_, value=rv, style=_style(font, size),
                                         anchor=dict(near_stack='s%d' % (n_st - 1))))
    # combo lines
    lines_data = []
    for k in lin_idx:
        s = ser[k]
        lines_data.append(dict(color=colors[k], y_values=[(float(v) if v is not None else None) for v in s['values']],
                               name=sname[k], axis=s.get('axis') or 'left'))
        pens.append(dict(role='series', color=colors[k], width_pt=2 * sepw, dash='solid', dash_pattern=None, count=1))
        if s.get('labels', True) is not False and lbl_mode != 'none':
            lfm = fm
            if s.get('axis') == 'right' and rticks:
                lfm = C.infer_format(spec['right_axis']['format']) if isinstance((spec.get('right_axis') or {}).get('format'), str) else (spec.get('right_axis') or {}).get('format') or fm
            for i, v in enumerate(s['values']):
                if v is None:
                    continue
                labels['series_point_label'].append(dict(target=None, lines=[_fmt_hu(v, lfm)], style=_style(font, lab_size),
                                                        anchor=dict(near_stack='s%d' % (i * max(S, 1)))))
    # legend
    legend_items = []
    if legend_pos != 'none':
        for k, s in enumerate(ser):
            if s.get('legend', True) is False:
                continue
            it = dict(lines=list(leg_lines[k]) if legend_pos == 'right' else [sname[k]], kind='line' if kinds[k] == 'line' else 'square',
                      color=colors[k], style=_style(font, size))
            if kinds[k] == 'line':
                it['pen'] = dict(color=colors[k], width_pt=2 * sepw, dash='solid', dash_pattern=None)
            legend_items.append(it)
    labels = {k: v for k, v in labels.items() if v}
    chart = dict(placement_emu=list(box), chart_type=typ, variant=None, features=[], semantic=None,
                 options=dict(options, legend=dict(n=len(legend_items), position=legend_pos if legend_pos != 'none' else None)),
                 orientation='v', style=dict(font=font, label_pt=size, separator_width_pt=sepw), series=series_out,
                 stacks=stacks, value_axis=va, labels=labels, formats={}, pens=pens, layout=layout,
                 extract=dict(status='full', problems=[]), avoid_collisions=True)
    if ranges:
        chart['ranges'] = ranges
    if lines_data:
        chart['lines_data'] = lines_data
    if legend_items:
        chart['legend_items'] = legend_items
        chart['legend_position'] = legend_pos
    page = dict(layout='slideLayout11.xml', charts=[chart], extras=[], is_dashboard=False, chart_type=typ,
                title=_block(spec['title']) if spec.get('title') else None,
                subtitle=_block(spec['subtitle']) if spec.get('subtitle') else None,
                source=_block(spec['source'], 9.0, C.SOURCE_RGB) if spec.get('source') else None)
    return page, chart, warn
