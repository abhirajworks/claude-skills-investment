"""src/gen/layout.py - the shared plot frame for Generate (ADR-0021). Read-only for family builders.

    import layout as LY
    lay = LY.compute(job.chart)                  # or LY.compute(chart, box_pt=(w, h))
    x, y, w, h = lay.plot                        # plot frame in chart pt (box top-left origin)
    for (start, size) in lay.slots: ...          # one bar / column slot per stack, along lay.cat_dir
    lay.reserve['B']['cat']                      # room set aside for each furniture item, per edge

INPUT is only what a user hands over: the gen_data chart record (categories via stacks[].category and labels,
series, values, label strings and their style, options such as legend position, side and CAGR columns, value axis
tick texts) and the chart's slide box (placement_emu). Nothing inside the chart picture is read: no EMF, no example
spec, no measured position. The constants in layout_params.py were learned from all 290 gallery slides by
layout_fit.py; layout_check.py scores the result against the measured plot frames (layout_truth.py).

WHAT THE PLOT FRAME MEANS (the truth layout_fit.py fits against, ADR-0021):
  * stack types: the box that holds every bar / column / tile. In the category direction it runs half a gap beyond the
    first and last bar (gallery centres each bar in its category slot; the category axis line spans exactly this). In
    the value direction it runs from the lowest to the highest ink, widened to the
    first and last value-axis tick when the chart shows a value axis in that direction. A builder maps its own value
    range onto it: ticks lo..hi when an axis is shown, else min(0, data min)..data max (100 % for 100 % charts).
  * bubble / scatter: the axis frame (first to last tick on both axes).
  * line: the box of the series polylines (first to last category, data min to max), widened to the ticks.
  * pie: the circle's box (diameter = the smaller side of the free area, centred).
THE MODEL: inset_e = max(template_e x box side, need_e + margin_e) per edge (layout.predict_insets, ADR-0021):
need = measured furniture room (strings x learned coefficients), margin = the gallery's typical white space on that edge,
template = gallery plot-area default as a box fraction, options['plot_area'] = 'mekko_default' | 'compact' | 'fill' |
{L, T, R, B fractions} when the user sets it. Error vs the gallery (5-fold CV, 350 sub-charts): per-edge medians
L 11 / T 11 / R 21 / B 9 pt, worst edge 34 pt; the floor is the authors' hand-placed white space (IQR 10-30 pt).
SLOTS: n stacks share the category extent; slot size is proportional to stacks[].width for width-encoded types
(marimekko, bar_mekko, stacked_bar_mekko) and equal otherwise; gap between slots = gap_ratio x mean slot size
(options['bar_gap'] when the user gives it, else the gallery default for the type, 0.5 for columns and bars,
0 for gallery charts), with half a gap before the first and after the last bar; options['gap_columns'].at = k puts one empty
slot after stack k, and a clustered chart puts no gap inside a cluster and cluster_gap x bar between clusters.
Slots are [] for pie, gantt, area, line, bubble and scatter (their stacks are not category slots).

A gallery with options['gap_columns'].at = k has a plain gap of cluster_gap x mean bar after column k (default 0.13).

USER SETTINGS (ADR-0022): the plot area and the bar gap are chart SETTINGS a gallery user sets, like the chart box.
  options['plot_area'] = {'L': x0, 'T': y0, 'R': x1, 'B': y1, 'unit': 'pt'}   edge positions of the plot frame in pt,
        chart box top-left origin (the frame this module returns as lay.plot = (x0, y0, x1 - x0, y1 - y0)).
        Legacy forms still work: a template name ('mekko_default' | 'compact' | 'fill') or a dict of box FRACTIONS
        (inset form, no 'unit' key and every value <= 1.0).
  options['bar_gap']   = gap / bar size (the unit of gap_ratio(); 0.5 = a gap half as wide as a bar).
  options['cluster_gap'] = gap between clusters / bar size, for clustered charts with options['gap_columns'].
  GIVEN settings are used exactly (lay.given says which); when absent they are predicted as before. predict(chart)
  returns the layout the model predicts even when the record carries settings (the "predicted vs given" error).
"""
import os, sys, math
from dataclasses import dataclass, field

HERE = os.path.dirname(os.path.abspath(__file__))
if HERE not in sys.path:
    sys.path.insert(0, HERE)
import common as C  # noqa: E402

EMU_PT = 12700.0
WIDTH_TYPES = {'marimekko', 'bar_mekko', 'stacked_bar_mekko'}
FRAME_TYPES = {'bubble', 'scatter'}
NO_SLOT_TYPES = {'pie', 'gantt', 'area_stacked', 'area_100', 'line', 'bubble', 'scatter'}  # stacks are not category slots
CLUSTER_TYPES = {'clustered_column', 'bar_horizontal_clustered', 'combo_column_line'}
GROUPS = {
    'gallery': {'marimekko', 'bar_mekko', 'stacked_bar_mekko'},
    'column': {'column', 'stacked_column', 'stacked_column_100', 'clustered_column', 'stacked_column_breakout',
               'waterfall', 'combo_column_line', 'floating_column', 'area_stacked', 'area_100'},
    'bar': {'bar_horizontal', 'bar_horizontal_stacked', 'bar_horizontal_stacked_100', 'bar_horizontal_clustered',
            'waterfall_horizontal', 'floating_bar'},
    'frame': FRAME_TYPES, 'line': {'line'}, 'gantt': {'gantt'}, 'pie': {'pie'},
}
EDGES = ('L', 'T', 'R', 'B')
# the original charting tool plot-area templates, as fractions of the chart box (L, R of the width; T, B of the height), measured on
# the gallery: 'mekko_default' is the new-chart plot area (87.5 / 61.2 / 123.2 / 73.0 pt on the 648 x 384 pt box, exact
# on 20 charts and on 1-3 edges of 150 more); 'compact' the 10 % variant (32.4 / 38.4 / 45.4 / 38.4 pt); 'fill' puts
# the plot edge wherever the furniture needs it.
TEMPLATES = {
    'mekko_default': {'L': 0.135, 'T': 0.1595, 'R': 0.19, 'B': 0.19},
    'compact': {'L': 0.05, 'T': 0.10, 'R': 0.07, 'B': 0.10},
    'fill': {'L': 0.0, 'T': 0.0, 'R': 0.0, 'B': 0.0},
}


def _is_pt_plot(pa):
    """True for the pt form of options['plot_area']: {'L','T','R','B'} edge positions in pt (unit 'pt', or any value > 1.0)."""
    if not isinstance(pa, dict) or not all(isinstance(pa.get(e), (int, float)) and not isinstance(pa.get(e), bool) for e in EDGES):
        return False
    if pa.get('unit') == 'pt':
        return True
    if pa.get('unit') in ('frac', 'fraction', 'fractions'):
        return False
    return any(abs(float(pa[e])) > 1.0 for e in EDGES)


def given_plot(chart):
    """(x0, y0, x1, y1) in pt, box top-left origin, when the user set options['plot_area'] in the pt form and it is a
    valid frame (x1 > x0, y1 > y0); else None."""
    pa = (chart.get('options') or {}).get('plot_area')
    if not _is_pt_plot(pa):
        return None
    x0, y0, x1, y1 = (float(pa[e]) for e in EDGES)
    return (x0, y0, x1, y1) if x1 > x0 and y1 > y0 else None


def given_gap(chart):
    """the user's options['bar_gap'] as a float (gap / bar size), else None."""
    g = (chart.get('options') or {}).get('bar_gap')
    if g is None:
        return None
    if isinstance(g, dict):
        g = g.get('ratio')
    try:
        return float(g) if g is not None else None
    except (TypeError, ValueError):
        return None


def strip_given(chart):
    """a copy of the chart record without the user's plot_area (pt form) / bar_gap / cluster_gap: what the model sees
    when the user sets nothing. Used to score the prediction against the given values."""
    o = dict(chart.get('options') or {})
    if _is_pt_plot(o.get('plot_area')):
        o.pop('plot_area')
    o.pop('bar_gap', None)
    o.pop('cluster_gap', None)
    return dict(chart, options=o)


def group_of(t):
    for g, ts in GROUPS.items():
        if t in ts:
            return g
    return 'column'


def _params():
    try:
        import layout_params as P
        return P.PARAMS
    except Exception:
        return None


# --------------------------------------------------------------------------------------------- furniture measurement
def _style(chart):
    s = chart.get('style') or {}
    return C.TextStyle(face=(s.get('font') or 'ARIAL').upper(), size=float(s.get('label_pt') or 10))


def _lst(chart, role):
    return (chart.get('labels') or {}).get(role) or []


def _w(lines, st):
    return max([C.text_width(l, st) for l in lines if l] or [0.0])


def _rot(lbl):
    return abs(((lbl.get('style') or {}).get('angle_deg') or 0.0)) > 45


def _role_extent(chart, role, st, along='w'):
    """(max width, max lines) of a role's labels, each in its own style."""
    wmax, nmax = 0.0, 0
    for l in _lst(chart, role):
        s = C.label_style(l, st)
        lines = [x for x in (l.get('lines') or []) if x]
        if not lines:
            continue
        wmax = max(wmax, _w(lines, s)); nmax = max(nmax, len(lines))
    return wmax, nmax


def furniture(chart):
    """measured extents (pt) of every furniture item a user hands over, keyed by feature name.
    Each feature belongs to one edge (FEATURE_EDGE). Values are 0 when the item is absent."""
    st = _style(chart)
    p = C.line_pitch(st)
    o = chart.get('options') or {}
    t = chart.get('chart_type')
    orient = chart.get('orientation') or ('h' if group_of(t) in ('bar', 'gantt') else 'v')
    f = {}
    # ---- value axis (tick texts are user data: the axis the user asks for)
    va = chart.get('value_axis') or {}
    ticks = [x.get('text') for x in va.get('ticks') or [] if x.get('text')]
    vy = (o.get('value_axis_y') or [{}])[0] if o.get('value_axis_y') else None
    vx = (o.get('value_axis_x') or [{}])[0] if o.get('value_axis_x') else None
    if not ticks:
        ticks = [s for l in _lst(chart, 'axis_tick') for s in (l.get('lines') or [])]
    tw = _w(ticks, st) if ticks else 0.0
    f['axis_l'] = tw if (vy and vy.get('position', 'left') == 'left') or (not vx and ticks and orient == 'v' and not vy) else 0.0
    f['axis_r'] = tw if (vy and vy.get('position') == 'right') else 0.0
    f['axis_half_t'] = 0.5 * p if f['axis_l'] or f['axis_r'] else 0.0
    xt = []
    if vx:
        xt = vx.get('values') or []
    f['axis_b'] = p if (vx and vx.get('position', 'bottom') == 'bottom') else 0.0
    f['axis_t'] = p if (vx and vx.get('position') == 'top') else 0.0
    f['axis_half_r'] = 0.5 * C.text_width(xt[-1], st) if xt else 0.0
    # ---- category labels
    cw, cn, crot = 0.0, 0, False
    for l in _lst(chart, 'category'):
        s = C.label_style(l, st)
        lines = [x for x in (l.get('lines') or []) if x]
        if not lines:
            continue
        if _rot(l):
            crot = True; cn = max(cn, int(math.ceil(_w(lines, s) / p)))
        cw = max(cw, _w(lines, s)); cn = max(cn, len(lines))
    if orient == 'v':
        f['cat_b'] = (cw if crot else cn * p)
        f['cat_l'] = 0.0
    else:
        f['cat_l'] = cw
        f['cat_b'] = 0.0
    # ---- data rows (below a v chart) and their captions (left)
    rows = set()
    for l in _lst(chart, 'data_row_cell'):
        a = l.get('anchor') or {}
        rows.add(a.get('row', 0))
    nrows = len(rows) if rows else int((o.get('data_rows') or {}).get('n') or 0)
    f['rows_b'] = nrows * p
    f['caption_l'] = _role_extent(chart, 'data_row_caption', st)[0]
    # ---- labels above / below the stacks
    tw_, tn = _role_extent(chart, 'stack_top', st)
    f['top_t'] = tn * p if orient == 'v' else 0.0
    bw_, bn = _role_extent(chart, 'stack_bottom', st)
    f['bottom_b'] = bn * p if orient == 'v' else 0.0
    ew, en = _role_extent(chart, 'stack_end', st)
    f['end_r'] = ew if orient == 'h' else 0.0
    # ---- legend
    lg = o.get('legend') or {}
    pos = lg.get('position')
    lw, ln_ = 0.0, 0
    leg = _lst(chart, 'legend')
    if leg:
        lw = max(C.text_width((l.get('lines') or [''])[0].strip(), C.label_style(l, st)) for l in leg)
        ln_ = len(leg)
    elif lg.get('n'):
        ln_ = int(lg.get('n'))
    f['legend_r'] = (lw + C.LEG_SWATCH + C.LEG_TEXT_GAP) if pos == 'right' and ln_ else 0.0
    f['legend_b'] = p if pos == 'bottom' and ln_ else 0.0
    f['legend_t'] = p if pos == 'top' and ln_ else 0.0
    # ---- series names at the end of the last stack (inline legend) and at the start
    iw = _role_extent(chart, 'series_end_label', st)[0]
    li = o.get('legend_inline') or {}
    for nm in li.get('names') or []:
        iw = max(iw, C.text_width(nm.get('text') or '', st) if not nm.get('multiline') else
                 max(C.text_width(w_, st) for w_ in (nm.get('text') or ' ').split()))
    f['inline_r'] = iw if li.get('side', 'right') == 'right' or not li else 0.0
    f['inline_l'] = iw if li.get('side') == 'left' else 0.0
    sw = 0.0
    for l in _lst(chart, 'series_start_label'):
        s = C.label_style(l, st)
        lines = [x for x in (l.get('lines') or []) if x]
        sw = max(sw, len(lines) * p if _rot(l) else _w(lines, s))
    f['start_l'] = sw
    # ---- side and CAGR columns
    side_r = side_l = 0.0
    hdr_n = 0
    for key in ('side_column', 'cagr_column'):
        for col in (o.get(key) or {}).get('columns') or []:
            texts = [c_.get('text') or '' for c_ in col.get('cells') or []]
            if (col.get('total') or {}).get('text'):
                texts.append(col['total']['text'])
            hdr = col.get('header')
            hl = [hdr] if isinstance(hdr, str) else (hdr or [])
            wcol = max([C.text_width(x, st) for x in texts + [h for h in hl if h]] or [0.0])
            if hl:
                hdr_n = max(hdr_n, 1)
            if col.get('side') == 'left':
                side_l += wcol
            else:
                side_r += wcol
    f['side_r'] = side_r
    f['side_l'] = side_l
    hw, hn = _role_extent(chart, 'side_column_header', st)
    f['header_t'] = max(hn, hdr_n) * p
    # ---- totals, titles, keys
    gw, gn = _role_extent(chart, 'grand_total', st)
    f['grand_t'] = gn * p
    f['grand_r'] = gw if gn and orient == 'v' and not f['top_t'] else 0.0
    rot_n, hor_n, hor_w = 0, 0, 0.0
    for l in _lst(chart, 'axis_title'):
        lines = [x for x in (l.get('lines') or []) if x]
        if _rot(l):
            rot_n += len(lines)
        else:
            hor_n = max(hor_n, len(lines)); hor_w = max(hor_w, _w(lines, C.label_style(l, st)))
    f['rtitle_l'] = rot_n * p
    f['htitle_t'] = hor_n * p
    f['ntitle'] = float(len(_lst(chart, 'axis_title')))
    f['size_r'] = _role_extent(chart, 'size_key_caption', st)[0]
    f['group_b'] = p if _lst(chart, 'group_label') else 0.0
    f['ctitle_t'] = _role_extent(chart, 'chart_title', st)[1] * p
    f['pitch'] = p
    return f


# which edge a feature reserves room on
FEATURE_EDGE = {
    'axis_l': 'L', 'cat_l': 'L', 'caption_l': 'L', 'start_l': 'L', 'rtitle_l': 'L', 'side_l': 'L', 'inline_l': 'L',
    'axis_r': 'R', 'end_r': 'R', 'legend_r': 'R', 'inline_r': 'R', 'side_r': 'R', 'size_r': 'R', 'grand_r': 'R',
    'axis_half_r': 'R',
    'top_t': 'T', 'legend_t': 'T', 'header_t': 'T', 'grand_t': 'T', 'htitle_t': 'T', 'axis_half_t': 'T', 'axis_t': 'T',
    'ctitle_t': 'T',
    'cat_b': 'B', 'rows_b': 'B', 'legend_b': 'B', 'bottom_b': 'B', 'axis_b': 'B', 'group_b': 'B',
}


def edge_features(f, edge):
    return {k: v for k, v in f.items() if FEATURE_EDGE.get(k) == edge}


# --------------------------------------------------------------------------------------------- the layout
@dataclass
class Layout:
    box: tuple                    # (w, h) chart box in pt
    plot: tuple                   # (x, y, w, h) plot frame in pt, box top-left origin
    orient: str                   # 'v' (columns: categories along x) or 'h' (bars: categories along y)
    slots: list = field(default_factory=list)   # [(start, size)] along the category direction, data order
    gap: float = 0.0              # gap between neighbouring slots (pt)
    pitch: float = 0.0            # slot pitch (size + gap) of equal slots, the row pitch of a bar chart
    reserve: dict = field(default_factory=dict)  # {edge: {item: pt}} room the model set aside
    insets: dict = field(default_factory=dict)   # {edge: pt} plot inset from the box edge
    group: str = ''
    notes: list = field(default_factory=list)
    given: dict = field(default_factory=dict)    # {'plot_area': bool, 'bar_gap': bool}: which settings the user gave

    @property
    def cat_dir(self):
        return 'x' if self.orient == 'v' else 'y'

    def slot_centres(self):
        return [s + w / 2 for s, w in self.slots]

    def value_span(self):
        """(start, end) of the value direction in chart pt: (bottom, top) for v, (left, right) for h."""
        x, y, w, h = self.plot
        return (y + h, y) if self.orient == 'v' else (x, x + w)


def _box_pt(chart, box_pt=None):
    if box_pt:
        return tuple(box_pt)
    b = C.chart_box(chart)
    return b[2] / EMU_PT, b[3] / EMU_PT


def need(chart, e, f=None, params=None):
    """(pt, {item: pt}) the room the furniture on edge e needs: intercept + sum coef_i x feature_i."""
    P = params or _params() or {}
    t = chart.get('chart_type')
    g = group_of(t)
    f = f or furniture(chart)
    coef = ((P.get('coef') or {}).get(g) or {}).get(e) or {}
    icpt = ((P.get('icpt_type') or {}).get(t) or {}).get(e)
    if icpt is None:
        icpt = ((P.get('icpt_group') or {}).get(g) or {}).get(e, 4.0)
    rr = {'base': icpt}
    v = icpt
    for k, c in coef.items():
        if f.get(k):
            rr[k] = c * f[k]; v += rr[k]
    return v, rr


def template_fracs(chart, params=None):
    """{edge: fraction of the box} of the plot-area template: options['plot_area'] (a TEMPLATES name or a dict of
    fractions L/T/R/B) when the user gives it, else the learned default of the chart type (layout_params 'frac')."""
    P = params or _params() or {}
    o = chart.get('options') or {}
    pa = o.get('plot_area')
    if isinstance(pa, str) and pa in TEMPLATES:
        return dict(TEMPLATES[pa])
    if isinstance(pa, dict) and not _is_pt_plot(pa):
        return {e: float(pa.get(e, 0.0)) for e in EDGES}
    t = chart.get('chart_type')
    ft = (P.get('frac_type') or {}).get(t) or {}
    fg = (P.get('frac_group') or {}).get(group_of(t)) or {}
    return {e: float(ft.get(e, fg.get(e, 0.0))) for e in EDGES}


def predict_insets(chart, f=None, params=None, box=None):
    """{edge: inset pt} and {edge: {item: pt}}: inset_e = max(template_e x box side, need_e + margin_e) (ADR-0021).
    need_e = the room the furniture takes (measured strings x learned coefficients); margin_e = the typical white space
    the gallery leaves between the box edge and the outermost ink on that edge (learned per type); template = a
    plot-area default as a fraction of the box (options['plot_area'], else the type's learned default, often 0).
    Box sides: L and R are fractions of the box width, T and B of the height."""
    P = params or _params() or {}
    f = f or furniture(chart)
    bw, bh = box if box is not None else _box_pt(chart)
    fr = template_fracs(chart, P)
    t = chart.get('chart_type')
    sk_t = (P.get('slack_type') or {}).get(t) or {}
    sk_g = (P.get('slack_group') or {}).get(group_of(t)) or {}
    ins, res = {}, {}
    for e in EDGES:
        v, rr = need(chart, e, f, P)
        sk = float(sk_t.get(e, sk_g.get(e, 0.0)))
        tm = fr[e] * (bw if e in 'LR' else bh)
        rr['margin'] = sk
        rr['template'] = tm
        ins[e] = max(tm, v + sk, 0.0)
        res[e] = rr
    if box is not None:
        bw, bh = box
        # never let the plot collapse: keep at least 25 % of the box on each axis
        if ins['L'] + ins['R'] > 0.75 * bw:
            k = 0.75 * bw / (ins['L'] + ins['R']); ins['L'] *= k; ins['R'] *= k
        if ins['T'] + ins['B'] > 0.75 * bh:
            k = 0.75 * bh / (ins['T'] + ins['B']); ins['T'] *= k; ins['B'] *= k
    return ins, res


def gap_ratio(chart, params=None):
    o = chart.get('options') or {}
    if o.get('bar_gap') is not None:
        return float(o['bar_gap'] if not isinstance(o['bar_gap'], dict) else o['bar_gap'].get('ratio', 0.5))
    P = params or _params() or {}
    t = chart.get('chart_type')
    G = P.get('gap') or {}
    return float(G.get(t, G.get('group:' + group_of(t), G.get('_all', 0.5))))


def compute_slots(chart, start, extent, params=None):
    """[(start, size)] for the stacks along the category extent, plus (gap, pitch)."""
    t = chart.get('chart_type')
    stacks = chart.get('stacks') or []
    n = len(stacks)
    if n == 0 or t in NO_SLOT_TYPES or extent <= 0:
        return [], 0.0, 0.0
    o = chart.get('options') or {}
    if t in WIDTH_TYPES:
        ws = [max(0.0, float(s.get('width') or 0.0)) for s in stacks]
        if sum(ws) <= 0:
            ws = [1.0] * n
    else:
        ws = [1.0] * n
    P = params or _params() or {}
    if t in WIDTH_TYPES:
        gg = given_gap(chart)
        r = max(0.0, gg) if gg is not None else 0.0     # gallery charts have no gap unless the user sets one
    else:
        r = gap_ratio(chart, P)
    breaks = set((o.get('gap_columns') or {}).get('at') or [])   # a wider gap after stack k (k in at)
    clustered = bool(breaks) and t in CLUSTER_TYPES
    if t in WIDTH_TYPES and breaks:
        # a break in a gallery is a plain gap of cluster_gap x mean bar between the two columns (no empty slot, no half gap)
        c = float(o.get('cluster_gap') if o.get('cluster_gap') is not None else P.get('mekko_break_gap', 0.13))
        gu = [c if k in breaks else r for k in range(n - 1)]
        margin = 0.0
    elif clustered:
        r_in = 0.0
        c = float(o.get('cluster_gap') if o.get('cluster_gap') is not None else P.get('cluster_gap', 0.6))
        gu = [c if k in breaks else r_in for k in range(n - 1)]
        margin = 0.0          # the measured frame of a clustered chart hugs its outer bars (ADR-0022)
    else:
        # a break is one empty slot: gap + bar + gap (measured on stacked_column_100, waterfall, bar_horizontal)
        gu = [r + ((1.0 + r) if k in breaks else 0.0) for k in range(n - 1)]
        margin = r / 2.0
    mean_w = sum(ws) / n
    # extent = 2 margin + sum(bars) + sum(gaps), all in units of the mean bar size; each bar sits centred in its slot
    unit = extent / (2 * margin + n + sum(gu))
    sizes = [unit * w / mean_w for w in ws]
    out, x = [], start + margin * unit
    for k in range(n):
        out.append((x, sizes[k]))
        x += sizes[k] + (gu[k] * unit if k < n - 1 else 0.0)
    gap = (r * unit) if n > 1 else 0.0
    return out, gap, unit * (1 + r)


def compute(chart, page=None, box_pt=None, params=None):
    """the Layout of one gen_data chart record (see the module docstring). options['plot_area'] (pt form) and
    options['bar_gap'] / ['cluster_gap'] are used exactly when given; otherwise they are predicted (ADR-0021)."""
    P = params or _params() or {}
    t = chart.get('chart_type')
    g = group_of(t)
    bw, bh = _box_pt(chart, box_pt)
    orient = chart.get('orientation') or ('h' if g in ('bar', 'gantt') else 'v')
    f = furniture(chart)
    ins, res = predict_insets(chart, f, P, (bw, bh))
    notes = []
    gp = given_plot(chart)
    if gp is not None:
        x0, y0, x1, y1 = gp
        ins = {'L': x0, 'T': y0, 'R': bw - x1, 'B': bh - y1}
        notes.append('plot_area given (user setting): used exactly')
        if x0 < -0.01 or y0 < -0.01 or x1 > bw + 0.01 or y1 > bh + 0.01:
            notes.append('plot_area given lies partly outside the chart box')
    else:
        x0, y0 = ins['L'], ins['T']
        x1, y1 = bw - ins['R'], bh - ins['B']
        if g == 'pie':
            d = min(x1 - x0, y1 - y0)
            cx, cy = (x0 + x1) / 2, (y0 + y1) / 2
            x0, y0, x1, y1 = cx - d / 2, cy - d / 2, cx + d / 2, cy + d / 2
            notes.append('pie: square of the free area, centred')
    plot = (x0, y0, max(1.0, x1 - x0), max(1.0, y1 - y0))
    if orient == 'v':
        slots, gap, pitch = compute_slots(chart, plot[0], plot[2], P)
    else:
        slots, gap, pitch = compute_slots(chart, plot[1], plot[3], P)
    gg = given_gap(chart)
    if gg is not None:
        notes.append('bar_gap given (user setting): used exactly')
    return Layout(box=(bw, bh), plot=plot, orient=orient, slots=slots, gap=gap, pitch=pitch,
                  reserve=res, insets=ins, group=g, notes=notes,
                  given={'plot_area': gp is not None, 'bar_gap': gg is not None})


def predict(chart, page=None, box_pt=None, params=None):
    """the Layout the model PREDICTS for this chart, ignoring any plot_area / bar_gap / cluster_gap in its record."""
    return compute(strip_given(chart), page, box_pt, params)


if __name__ == '__main__':
    import json
    n = int(sys.argv[1]) if len(sys.argv) > 1 else 1
    page = json.load(open(os.path.join(C.GEN_DATA, 'slide%03d.json' % n), encoding='utf-8'))
    for ch in page['charts']:
        L = compute(ch, page)
        print(ch['chart_type'], 'box', [round(v, 1) for v in L.box], 'plot', [round(v, 1) for v in L.plot],
              'gap %.1f pitch %.1f' % (L.gap, L.pitch), 'slots', [(round(a, 1), round(b, 1)) for a, b in L.slots][:6])
        for e in EDGES:
            print('  ', e, round(L.insets[e], 1), {k: round(v, 1) for k, v in L.reserve[e].items()})
