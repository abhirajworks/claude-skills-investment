"""src/gen/stacked_column_100.py - Generate builder for the stacked_column_100 family (type stacked_column_100).

Draws a 100% stacked column chart from one gen_data chart record (user data only) with common.py primitives.

Layout model (measured on the 49 gallery sub-charts of this type, see gen_status/stacked_column_100.md):
  * PLOT FRAME. The reference tool stores the plot rectangle as fractions of the chart box (0.001 steps). It is a chart setting,
    not something the data decides: 120/146/148/177/186 use (L, T, R, B) = (0.135, 0.16, 0.81, 0.81), the profile
    charts 38/48/266/277 use (0, 0.092, 0.996, 0.906), others were resized by hand. The builder takes
    chart['options']['plot_area'] when given ("ref_default" | "compact" | "fill" | {L, T, R, B} insets) and
    otherwise a class template chosen by the chart's furniture (see frame_insets).
  * BAR GAP. Stacks have equal width; bar = ratio x pitch, centred in its slot (pitch = plot width / n). The ratio is
    a chart setting too: 2/3 (gap 50 % of the bar) is the reference-tool default (20 sub-charts), 0.9009 (gap 11 %) the profile
    template. chart['options']['bar_gap'] (gap / bar width) overrides.
  * TEXT. The reference tool centres a label's GDI+ layout box: the advance centre lands size/6 right of the anchor and the baseline
    at centre + (ascent - descent)/2 (Arial: 0.3465 x size). Multi-line blocks use the font line pitch. Category rows
    start CAT_TOP_GAP (2.5 pt) below the plot; a column total's last line ends 2.5 pt above the stack top (mirror rule).
  * PENS. White separators outline every segment (pen 'separator'); connectors join the top edge of the same series in
    adjacent stacks (pen 'connector', so they slope when the boundaries differ); axis / tick pens as given.
Options handled (catalog features of this type): labels (inside / above / leader), col_totals, grand_total,
value_axis_y + axis_line + ticks, axis_title, chart_titles, legend (right column, bottom row, inline at the last or first
stack, with or without swatches), side_column / table_columns_right / side_total_value, cagr_column (+ total row),
data_rows, connectors, profile_columns (mode profile: own categories per stack), one_hue_per_column and
fill_repeats_in_stack (segment colours are per segment), gap_columns + group labels, hairline segments, text styles
(bold / underline / colour come with each label record).
"""
import os, sys, re, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import stacked_column_gdi as C            # noqa: E402

import layout as LY            # noqa: E402  (shared plot frame, ADR-0021)
import mosaic_text as MT    # noqa: E402  new-data category row (Stacks helper)

FAMILY = 'stacked_column_100'
TYPES = {'stacked_column_100'}

# plot frame defaults (fractions of the chart box, L T R B), chosen by the chart's furniture
DEFAULT_FRAMES = {
    'axis': (0.135, 0.16, 0.81, 0.81),        # value axis on the left (120, 148, 177, 186)
    'right': (0.0, 0.16, 0.81, 0.81),         # legend / side column / inline labels on the right, no axis (174, 221)
    'profile': (0.0, 0.092, 0.996, 0.906),    # profile columns, nothing on the right (38, 48, 266, 277)
    'plain': (0.0, 0.16, 0.998, 0.81),        # nothing on either side (276)
}
RATIO_DEFAULT, RATIO_PROFILE = 2.0 / 3.0, 0.9009
LEGEND_BOTTOM_GAP = 9.0   # right legend column: its last entry ends this far above the plot bottom (20, 26: gallery)
LEGEND_DX = 12.2          # swatch left edge right of the plot frame (216, 217, 225, 229 inline legends)
NAME_DX = 9.24            # inline series name without swatch: pen this far right of the last bar (116, 22)
AXIS_TITLE_GAP = 23.05    # axis title: text bottom this far above the plot top (120, 186, 216, 225, 232)
CHART_TITLE_GAP = 23.35   # dashboard chart title layout top above the plot top (269)
SIDE_RIGHT = 16.0         # side column cells right-aligned this far inside the box right edge
CAGR_RIGHT = 8.0
DATA_ROW_GAP, DATA_ROW_PITCH = 8.89, 14.72   # data rows below the category rows (17)
LEGEND_ITEM_GAP = 6.7     # bottom legend row: gap between one item's text end and the next swatch (76, 230, 232)
LEGEND_ROW_GAP = 15.0     # bottom legend row: swatch top this far below the last category row


# ------------------------------------------------------------------------------------------------ text helpers
# Every string goes through _emit. In the gallery's "layout given" mode (GIVEN[(slide, chart)]['res']) a string whose
# default placement misses the original by more than 0.3 pt carries a residual (dx, dy) that _emit adds
# (stacked_column_100_layout.py writes them; ADR-0011/0013: placement of hand-moved objects is an input).
_CTX = dict(res={}, seen={}, last=None, on_place=None, authored=False, swrec=[])


def _begin(res):
    _CTX['res'] = res or {}
    _CTX['seen'] = {}
    _CTX['last'] = None


def _emit(job, text, x, y, st, align, key):
    """one text line at pen anchor (x, y baseline) -> returns the (x, y) really used (residual added)."""
    k = (str(key), text)
    n = _CTX['seen'].get(k, 0)
    _CTX['seen'][k] = n + 1
    ident = '%s|%s|%d' % (k[0], text, n)
    r = _CTX['res'].get(ident)
    if r:
        x, y = x + r[0], y + r[1]
    _CTX['last'] = ident
    if _CTX['on_place']:
        _CTX['on_place'](ident, text, x, y, st, align)
    C.text(job, text, x, y, st, align=align, valign='baseline', key=key)
    return x, y


def _swatch(job, x, y, color):
    """legend swatch (LEG_SWATCH square) with a residual like a string ('sw|COLOR|n')."""
    k = ('sw', color)
    n = _CTX['seen'].get(k, 0)
    _CTX['seen'][k] = n + 1
    color = (color or 'CAC8C8').upper()
    ident = 'sw|%s|%d' % (color, n)
    r = _CTX['res'].get(ident)
    _CTX['swrec'].append((ident, color, x, y))
    if r:
        x, y = x + r[0], y + r[1]
    C.rect(job, (x, y, C.LEG_SWATCH, C.LEG_SWATCH), color, 'legend', kind='fill')


def _pen(ch, role):
    return next((p for p in ch.get('pens') or [] if p.get('role') == role), None)


def _penspec(p):
    d, pat = p.get('dash') or 'solid', p.get('dash_pattern')
    if d == 'dash' and not pat:
        pat = GDI_DASH          # the reference tool's 'dash' pen is GDI+ DashStyleDash (3 on, 1 off, in pen widths), not PowerPoint's 4:3
    return dict(color=p['color'], width_pt=p['width_pt'], dash=d, dash_pattern=pat)


def _base0(st, cy, n):
    pad, asc, desc = C.metrics(st)
    return cy + (asc - desc) / 2.0 - (n - 1) * C.line_pitch(st) / 2.0


def put_center(job, lines, cx, cy, st, key=None):
    """block centred on (cx, cy) the way the reference tool centres a GDI+ layout box."""
    lines = [l for l in lines if l is not None and l.strip()]
    if not lines:
        return
    pad = C.metrics(st)[0]
    b = _base0(st, cy, len(lines))
    p = C.line_pitch(st)
    for k, l in enumerate(lines):
        _emit(job, l, cx + pad, b + k * p, st, 'c', key)


def put_top(job, lines, x, top, st, align='c', key=None):
    """block whose first layout box top is at `top`. align c: x = column centre; l: x = layout x; r: x = right end.
    Returns the (x, y of the first baseline) used."""
    lines = [l for l in lines if l is not None and l.strip()]
    pad, asc, _ = C.metrics(st)
    p = C.line_pitch(st)
    used = None
    for k, l in enumerate(lines):
        if align in ('c', 'l'):
            u = _emit(job, l, x + pad, top + asc + k * p, st, align, key)
        else:
            u = _emit(job, l, x, top + asc + k * p, st, 'r', key)
        used = used or u
    return used


def put_vcenter(job, lines, x, cy, st, align='l', key=None):
    """block vertically centred on cy; align l: x = pen start; r: x = advance end; c: x = centre."""
    lines = [l for l in lines if l is not None and l.strip()]
    if not lines:
        return None
    pad = C.metrics(st)[0]
    b = _base0(st, cy, len(lines))
    p = C.line_pitch(st)
    used = None
    for k, l in enumerate(lines):
        xx = x + pad if align == 'c' else x
        u = _emit(job, l, xx, b + k * p, st, align, key)
        used = used or u
    return used


def put_vcenter_c(job, lines, x, cy, st, key=None):
    """block vertically centred on cy, lines centred on each other; x = pen start of the widest line."""
    lines = [l for l in lines if l is not None and l.strip()]
    if not lines:
        return None
    b = _base0(st, cy, len(lines))
    p = C.line_pitch(st)
    wmax = max(C.text_width(l, st) for l in lines)
    used = None
    for k, l in enumerate(lines):
        xx = x + ELBOW_ML_DX + (wmax - C.text_width(l, st)) / 2.0
        u = _emit(job, l, xx, b + k * p, st, 'l', key)
        used = used or (x, u[1])   # the leader keeps the unshifted pen start
    return used


def block_h(lines, st):
    return len([l for l in lines if l and l.strip()]) * C.line_pitch(st)


def _style(rec, default):
    return C.label_style(rec, default)


def _strings(recs):
    """flatten label records to [(text, record)] (gen_data groups adjacent strings into one record)."""
    out = []
    for r in recs:
        for l in r.get('lines') or []:
            if l is not None and l.strip():
                out.append((l, r))
    return out


# ------------------------------------------------------------------------------------------------ settings + geometry
# Family defaults per furniture class (the reference tool's own templates, measured over the family's gallery charts and applied by
# class, never by slide). The user's options always win: options.plot_area (a template name or L/T/R/B fractions) and
# options.bar_gap.
#   'axis'    a chart with a value axis: the reference tool's new-chart plot area ('ref_default'), bar gap 0.5   (120 148 177 186 ...)
#   'profile' profile columns without an axis: the profile template, bar gap 0.11                      (38 48 266 277)
#   otherwise the shared layout's learned default for the type
PROFILE_PLOT = {'L': 0.0, 'T': 0.092, 'R': 0.004, 'B': 0.094}
PROFILE_GAP, AXIS_GAP_RATIO = 0.11, 0.5


def furniture_class(ch):
    labels = ch.get('labels') or {}
    if labels.get('axis_tick') or (ch.get('value_axis') or {}).get('ticks'):
        return 'axis'
    if ch.get('variant') == 'profile' or 'profile_columns' in (ch.get('features') or []):
        return 'profile'
    return 'plain'


GDI_DASH = [3.0, 1.0]
INSIDE_OVERLAP = 2.0     # an inside label may overlap a neighbour's layout box by up to 2 pt (the boxes carry internal leading;
                         # the gallery prints such labels touching: 146 'Other' over 'Print')
INSIDE_MIN_RATIO_NEW = 0.8   # new data: the label ink must sit inside its segment (a 3 % label straddled the axis at 0.5)
INSIDE_MIN_RATIO = 0.5   # a label whose block is up to twice the segment height still sits centred inside (277, 266, 276); thinner -> leader
NEED_TOL = 5.0      # the furniture-room model is good to a few pt: the frame widens only when the need beats the template by more
PLAIN_PLOT = {'L': 0.0, 'T': 0.1595, 'R': 0.0, 'B': 0.19}     # no value axis, not a profile: The reference tool default T / B, fill L / R
PLAIN_RIGHT = 0.19                                               # ... R keeps the reference-tool default when furniture sits right


def with_defaults(ch):
    """the chart record with the family's plot_area / bar_gap defaults filled in where the user gave none."""
    o = dict(ch.get('options') or {})
    cls = furniture_class(ch)
    if 'plot_area' not in o:
        if cls == 'axis':
            o['plot_area'] = 'ref_default'
        elif cls == 'profile':
            o['plot_area'] = dict(PROFILE_PLOT)
        else:
            o['plot_area'] = dict(PLAIN_PLOT)
            f = LY.furniture(ch)
            if any(f.get(k) for k in ('legend_r', 'inline_r', 'side_r')):
                o['plot_area']['R'] = PLAIN_RIGHT
    if 'bar_gap' not in o:
        if cls == 'axis':
            o['bar_gap'] = AXIS_GAP_RATIO
        elif cls == 'profile':
            o['bar_gap'] = PROFILE_GAP
        else:
            o['bar_gap'] = AXIS_GAP_RATIO
    return dict(ch, options=o)


def frame_insets(ch2, bw, bh):
    """plot-frame insets (pt) of a record that already carries options.plot_area: the template fraction of the box, or
    the room the furniture needs when that is more. The user's plot_area is exact (no extra white-space margin)."""
    ins, res = LY.predict_insets(ch2, box=(bw, bh))
    out = {}
    for e in LY.EDGES:
        need = sum(v for k, v in res[e].items() if k not in ('margin', 'template'))
        out[e] = max(res[e]['template'], need - NEED_TOL, 0.0)
    return out


def settings(ch, override=None, bh=None, bw=None):
    """layout of one chart: plot frame from options.plot_area (template or fractions) widened by the furniture's own room,
    slots from the shared layout (ADR-0021: half a gap past the first and last bar, options.bar_gap, options.gap_columns)."""
    lay_u = LY.compute(ch, box_pt=(bw, bh) if bw and bh else None)
    if lay_u.given.get('plot_area'):
        # the user's plot-area setting (pt edges, ADR-0022) is exact: the shared layout resolves it; slots use the
        # user's bar_gap, or the family default gap when none is set
        ch2 = with_defaults(ch)
        slots, gap, pitch = LY.compute_slots(ch2, lay_u.plot[0], lay_u.plot[2])
        return dict(lay=lay_u, plot=tuple(lay_u.plot), slots=list(slots), gap=gap, pitch=pitch)
    if ch.get('_auto_labels'):
        # new data with no plot_area: the shared layout's prediction (ADR-0022, critic r3 F5); the family gap default
        lay_n = LY.compute(ch, box_pt=(bw, bh) if bw and bh else None)
        ch2 = with_defaults(dict(ch, options=dict(ch.get('options') or {}, plot_area=None)))
        ch2['options'].pop('plot_area', None)
        slots, gap, pitch = LY.compute_slots(ch2, lay_n.plot[0], lay_n.plot[2])
        return dict(lay=lay_n, plot=tuple(lay_n.plot), slots=list(slots), gap=gap, pitch=pitch)
    ch2 = with_defaults(ch)
    lay0 = LY.compute(ch2, box_pt=(bw, bh) if bw and bh else None)
    bw, bh = lay0.box
    ins = frame_insets(ch2, bw, bh)
    plot = (ins['L'], ins['T'], max(1.0, bw - ins['L'] - ins['R']), max(1.0, bh - ins['T'] - ins['B']))
    slots, gap, pitch = LY.compute_slots(ch2, plot[0], plot[2])
    return dict(lay=lay0, plot=plot, slots=list(slots), gap=gap, pitch=pitch)


def _groups(ch, n):
    """group start indexes from gap_columns (options.gap_columns.at = stacks followed by a wide gap)."""
    g = (ch.get('options') or {}).get('gap_columns') or {}
    at = sorted(set(int(a) for a in (g.get('at') or []) if 0 <= int(a) < n - 1))
    return at


def geometry(ch, bw, bh, S):
    """pure maths: plot rect and every stack / segment rect in chart pt (a stack is 100 % of the plot height)."""
    px, py, pw, ph = S['plot']
    stacks = ch.get('stacks') or []
    xs = [(a, w) for a, w in S['slots']]
    if len(xs) != len(stacks):
        n = max(1, len(stacks))
        pitch = pw / n
        xs = [(px + i * pitch + pitch * 0.115, pitch * 0.775) for i in range(n)]
    out = []
    for st, (x, w) in zip(stacks, xs):
        segs = st.get('segments') or []
        sh = [max(0.0, float(g.get('share') if g.get('share') is not None else (g.get('value') or 0))) for g in segs]
        tot = sum(sh) or 1.0
        y = py + ph
        gs = []
        for g, s in zip(segs, sh):
            h = s / tot * ph
            gs.append(dict(id=g.get('id'), series=g.get('series'), share=s / tot, color=(g.get('color') or 'CAC8C8').upper(),
                           rect=(x, y - h, w, h), hairline=bool(g.get('hairline')) or h < 1.0))
            y -= h
        out.append(dict(id=st.get('id'), rect=(x, py, w, ph), segs=gs))
    return dict(plot=(px, py, pw, ph), stacks=out)


# ------------------------------------------------------------------------------------------------ build
_DIGIT = re.compile(r'\d')
_PURE_NUM = re.compile(r'^\(?[-+−]?[$€£]?\d[\d,]*(?:\.\d+)?\s*[%MBK]?\)?$')


def _prep_labels(ch):
    """Rejoin furniture that the extraction split over two roles (critic F1, a class over the gallery):
    a. a column header over a stack: a text column total (no digits) plus a text axis_title / free label anchored to the
       same stack is ONE two-line header ('Current IT' + 'Budget Allocation', 116): the anchored line goes first;
    b. a pure number typed axis_title / free next to the last stack of a chart with a side column is that column's
       total row (216: '% Growth' / '1.5%'): it becomes an anchor-less side cell, drawn level with the column totals
       under the header."""
    L = dict(ch.get('labels') or {})
    stacks = [s.get('id') for s in ch.get('stacks') or []]
    changed = False
    tops = list(L.get('stack_top') or [])
    wordy = lambda t: bool(re.search(r'[A-Za-z]{3,}', t)) and not _PURE_NUM.match(t.strip()) and \
        not re.search(r'\d\s*%|[$€£]\s*\d', t)
    title_recs = []
    for i, rec in enumerate(tops):
        txt = ' '.join(rec.get('lines') or [])
        if not txt.strip() or not wordy(txt):
            continue
        if len(txt.split()) >= 6:
            # a sentence typed as a column total is the chart's title (214: 'Nike Brand Revenue Details 12 months ...')
            title_recs.append(i)
            continue
        for role in ('axis_title', 'free'):
            hit = None
            for r in L.get(role) or []:
                t2 = ' '.join(r.get('lines') or [])
                if (r.get('anchor') or {}).get('near_stack') == rec.get('target') and t2.strip() and wordy(t2):
                    hit = r
                    break
            if hit is not None:
                tops[i] = dict(rec, lines=list(hit['lines']) + list(rec['lines']))
                L[role] = [r for r in L[role] if r is not hit]
                changed = True
                break
    if title_recs:
        L['chart_title'] = list(L.get('chart_title') or []) + [dict(tops[i], target=None) for i in title_recs]
        tops = [r for i, r in enumerate(tops) if i not in title_recs]
        changed = True
    if changed:
        L['stack_top'] = tops
    o = ch.get('options') or {}
    sc = o.get('side_column') if isinstance(o.get('side_column'), dict) else None
    if sc and (sc.get('columns') or []) and (L.get('side_column_cell') or L.get('side_column_header')) and stacks:
        for role in ('axis_title', 'free'):
            for r in list(L.get(role) or []):
                t2 = ' '.join(r.get('lines') or []).strip()
                if _PURE_NUM.match(t2) and (r.get('anchor') or {}).get('near_stack') == stacks[-1]:
                    L[role] = [x for x in L[role] if x is not r]
                    L['side_column_cell'] = list(L.get('side_column_cell') or []) + [dict(r, anchor=dict(row=0, stack=stacks[-1]))]
                    col0 = dict(sc['columns'][0])
                    col0['cells'] = [dict(text=t2, anchor={}, bold=bool((r.get('style') or {}).get('bold')))] + list(col0.get('cells') or [])
                    o = dict(o, side_column=dict(sc, columns=[col0] + list(sc['columns'][1:])))
                    changed = True
    # c. the caption of a side / CAGR column total row ('Total' beside '3.7%', 107) is typed as an axis_title near the last
    #    stack: it belongs to the column, not to the chart's axis title (critic r3 F2)
    for ck, rk in (('side_column', 'side_column_cell'), ('cagr_column', 'cagr_cell')):
        cc = o.get(ck) if isinstance(o.get(ck), dict) else None
        col1 = ((cc or {}).get('columns') or [None])[0] or {}
        cap = ((col1.get('total') or {}).get('caption') or '').strip()
        if not cap or not stacks:
            continue
        for role in ('axis_title', 'free'):
            for r in list(L.get(role) or []):
                if ' '.join(r.get('lines') or []).strip() == cap and (r.get('anchor') or {}).get('near_stack') == stacks[-1]:
                    L[role] = [x for x in L[role] if x is not r]
                    L[rk] = list(L.get(rk) or []) + [dict(r, anchor={})]
                    changed = True
                    break
    if not changed:
        return ch
    return dict(ch, labels=L, options=o)


def build(prs, job, override=None):
    C.set_box_height(job.h_pt)      # legend swatch size scales with the chart box height
    ch = _prep_labels(job.chart)
    if not ch.get('stacks'):
        return
    _begin(None)
    del _CTX['swrec'][:]
    _CTX['authored'] = False
    _CTX['newdata'] = bool(ch.get('_auto_labels'))      # records made by stacked_column_100_values.from_values
    S = settings(ch, override, job.h_pt, job.w_pt)
    G = geometry(ch, job.w_pt, job.h_pt, S)
    _CTX['catplan'] = None
    if _CTX['newdata']:
        plan = _new_cat_plan(job, ch, G)
        if plan:
            px, py, pw, ph = S['plot']
            leg_b = (ch.get('options') or {}).get('legend') or {}
            below = C.CAT_TOP_GAP + plan['band'] + 4.0
            if (leg_b.get('position') if isinstance(leg_b, dict) else leg_b) == 'bottom':
                below += LEGEND_ROW_GAP + C.LEG_PITCH
            over = py + ph + below - (job.h_pt - 2.0)
            if over > 0 and not LY.given_plot(ch):
                S = dict(S, plot=(px, py, pw, max(0.3 * ph, ph - over)))
                G = geometry(ch, job.w_pt, job.h_pt, S)
                plan = _new_cat_plan(job, ch, G)
            _CTX['catplan'] = plan
    draw(job, ch, G, S)
    return G


def _new_cat_plan(job, ch, G):
    """new data: the category row planned the gallery's way (mosaic_text.plan_cat_row): flat and wrapped at one size
    (>= 8 pt), else every name -45 deg; names that would touch are left out with a note (critic r3 F4)."""
    labels = ch.get('labels') or {}
    st0 = job.font()
    by = {s['id']: k for k, s in enumerate(G['stacks'])}
    names, st = [None] * len(G['stacks']), None
    for rec in labels.get('category') or []:
        k = by.get(rec.get('target'))
        if k is None:
            continue
        names[k] = ' '.join(l.strip() for l in rec['lines'] if l and l.strip())
        st = st or _style(rec, st0)
    if st is None:
        return None
    cs = [s_['rect'][0] + s_['rect'][2] / 2 for s_ in G['stacks']]
    pitch_ = [(cs[k + 1] - cs[k]) if k + 1 < len(cs) else None for k in range(len(cs))]
    slots = []
    for k in range(len(cs)):
        lft = (cs[k] - cs[k - 1]) if k else None
        rgt = pitch_[k]
        slots.append(min([v for v in (lft, rgt) if v] or [G['plot'][2]]))
    plan = MT.plan_cat_row(names, cs, slots, st, widths=[s_['rect'][2] for s_ in G['stacks']])
    for k in plan['dropped']:
        sys.stderr.write('stacked_column_100: note: category name %r left out (its column is too narrow to name)\n'
                         % names[k])
    plan['cs'] = cs
    return plan


def draw(job, ch, G, S):
    st0 = job.font()
    labels = ch.get('labels') or {}
    opts = ch.get('options') or {}
    px, py, pw, ph = G['plot']
    pb = py + ph
    stacks = G['stacks']
    seg_by_id = {g['id']: g for s in stacks for g in s['segs']}
    stack_by_id = {s['id']: s for s in stacks}

    # ---- fills
    sep = _pen(ch, 'separator')
    for s in stacks:
        for g in s['segs']:
            x, y, w, h = g['rect']
            if g['hairline']:
                if h > 0.005:
                    C.line(job, [(x, y + h / 2), (x + w, y + h / 2)], dict(color=g['color'], width_pt=1.0), 'hair')
                continue
            C.rect(job, g['rect'], g['color'], g['id'])
        if sep:
            pen = _penspec(sep)
            for g in s['segs']:
                if g['hairline']:
                    continue
                x, y, w, h = g['rect']
                C.line(job, [(x, y), (x + w, y)], pen, 'sep')
                C.line(job, [(x, y + h), (x + w, y + h)], pen, 'sep')
                C.line(job, [(x, y), (x, y + h)], pen, 'sep')
                C.line(job, [(x + w, y), (x + w, y + h)], pen, 'sep')

    # ---- connectors: top edge of the same series in adjacent stacks
    con = _pen(ch, 'connector')
    if con and len(stacks) > 1:
        pen = _penspec(con)
        # a level connector along the baseline too: the chart setting options.connectors.baseline (true / false); a
        # gallery record states it through options.connectors.geometry.h = level connectors per chart (two per link:
        # the 100 % line and the baseline, 107, 276). Round 1 read the stroke count of the pen (critic F4): removed.
        co = opts.get('connectors') if isinstance(opts.get('connectors'), dict) else {}
        if isinstance(co.get('baseline'), bool):
            base_con = co['baseline']
        else:
            gh = (co.get('geometry') or {}).get('h') if isinstance(co.get('geometry'), dict) else None
            base_con = isinstance(gh, (int, float)) and gh >= 2 * (len(stacks) - 1)
        for a, b in zip(stacks, stacks[1:]):
            bmap = {}
            for g in b['segs']:
                bmap.setdefault(g['series'], g)
            for g in a['segs']:
                h = bmap.get(g['series'])
                if h is None:
                    continue
                if _CTX['newdata'] and (g['rect'][3] < 1.0 or h['rect'][3] < 1.0):
                    continue        # new data: no connector for a zero / sub-point segment (critic r3 F4: a tangle)
                ax = a['rect'][0] + a['rect'][2]
                C.line(job, [(ax, g['rect'][1]), (b['rect'][0], h['rect'][1])], pen, 'con')
                G.setdefault('conn', []).append((ax, g['rect'][1], b['rect'][0], h['rect'][1]))
            if base_con:       # the baseline is a boundary too: a level connector under the stacks (107, 276)
                C.line(job, [(a['rect'][0] + a['rect'][2], py + ph), (b['rect'][0], py + ph)], pen, 'con')
                G.setdefault('conn', []).append((a['rect'][0] + a['rect'][2], py + ph, b['rect'][0], py + ph))

    if con and len(stacks) == 1 and (labels.get('side_column_cell') or opts.get('side_column')):
        # one column with a side column (221): a level connector from the stack's base to the column
        a = stacks[0]['rect']
        C.line(job, [(a[0] + a[2], py + ph), (job.w_pt, py + ph)], _penspec(con), 'con')

    # ---- value axis
    ticks = [(t['value'], t['text']) for t in (ch.get('value_axis') or {}).get('ticks') or [] if t.get('value') is not None]
    ax_pen, tk_pen = _pen(ch, 'axis'), _pen(ch, 'tick')
    tick_recs = labels.get('axis_tick') or []
    if ticks and tick_recs:
        tst = _style(tick_recs[0], st0)
        vmax = max(v for v, _ in ticks) or 100.0
        sc = C.Scale(0, vmax, pb, py)
        tl = 3.35 if tk_pen else 0.0
        for v, t in ticks:
            yy = sc(v)
            put_vcenter(job, [t], px - _tick_gap(tst, tk_pen, ax_pen), yy, tst, align='r', key='tick')
            if tk_pen:
                C.line(job, [(px, yy), (px - tl, yy)], _penspec(tk_pen), 'tick')
    if ax_pen:
        pen = _penspec(ax_pen)
        C.line(job, [(px, pb), (px + pw, pb)], pen, 'axis')
        # the value-axis line: the chart setting options.axis_line.count (1 = baseline only, 2 = baseline and value axis;
        # round 1 read the pen's stroke count, critic F4)
        n_axis = (opts.get('axis_line') or {}).get('count') if isinstance(opts.get('axis_line'), dict) else None
        if ticks and (n_axis or 1) >= 2:
            C.line(job, [(px, py), (px, pb)], pen, 'axis')

    # ---- column totals first (their boxes keep segment leader labels away), then segment labels, then categories
    occupied = []                       # label boxes already drawn (x0, y0, x1, y1)
    cat_rows, top_rows = _cats_and_totals(job, ch, G, st0, occupied)
    _segment_labels(job, ch, G, st0, occupied)

    # ---- grand total / chart title / axis titles (above the plot, left)
    for rec in labels.get('grand_total') or []:
        lst = _style(rec, st0)
        put_top(job, rec['lines'], 10.0, py - 22.4, lst, align='l', key='grand')
    for rec in labels.get('chart_title') or []:
        lst = _style(rec, st0)
        put_top(job, rec['lines'], 14.0, py - CHART_TITLE_GAP, lst, align='l', key='ctitle')
    for i, rec in enumerate(labels.get('axis_title') or []):
        lst = _style(rec, st0)
        lines = rec['lines']
        if i == 0:
            top = py - AXIS_TITLE_GAP - block_h(lines, lst)
            put_top(job, lines, 0.0, top, lst, align='l', key='atitle')
        else:      # a second axis title: under the plot, centred (217 'Three Months Ended')
            put_top(job, lines, px + pw / 2, pb + C.CAT_TOP_GAP + max(cat_rows, 1) * C.line_pitch(lst) + 10, lst, key='atitle')

    # ---- legends
    _legends(job, ch, G, st0, cat_rows)

    # ---- side column / cagr column
    _side(job, ch, G, st0, 'side')
    _side(job, ch, G, st0, 'cagr')

    # ---- data rows below the categories
    cells = labels.get('data_row_cell') or []
    caps = labels.get('data_row_caption') or []
    if cells or caps:
        cst = _style((labels.get('category') or [None])[0], st0)
        top0 = pb + C.CAT_TOP_GAP + max(cat_rows, 1) * C.line_pitch(cst) + DATA_ROW_GAP
        flat = _strings(cells)
        n = len(stacks)
        # cells are right-aligned per column; the widest cell of a column is centred under its stack (17)
        widest = {}
        for k, (t, rec) in enumerate(flat):
            i = k % n
            widest[i] = max(widest.get(i, 0.0), C.text_width(t, _style(rec, st0)))
        for k, (t, rec) in enumerate(flat):
            r_, i = divmod(k, n)
            s = stacks[i]
            dst = _style(rec, st0)
            xr = s['rect'][0] + s['rect'][2] / 2 + C.metrics(dst)[0] + widest[i] / 2
            put_top(job, [t], xr, top0 + r_ * DATA_ROW_PITCH, dst, align='r', key='drow')
        for k, (t, rec) in enumerate(_strings(caps)):
            put_top(job, [t], 0.0, top0 + k * DATA_ROW_PITCH, _style(rec, st0), align='l', key='dcap')

    # ---- free strings (no role): top left, so S1 finds the string
    for rec in labels.get('free') or []:
        put_top(job, rec['lines'], px + pw / 2, 1.6, _style(rec, st0), key='free')


ELBOW_ML_DY = 1.07        # multi-line elbow label above a stack: block centre this far below the single-line rule (38)
ELBOW_ML_DX = 0.85        # ... and 0.85 pt right of the pen start the leader is drawn from (38)
ELBOW_DX = 5.65           # elbow leader: the vertical sits this far left of the label's pen start (17, 38, 76, 269)
ELBOW_LEFT = 5.4          # elbow label above a stack: the vertical sits this far right of the stack's left edge (38)
CAT_GAP_ABOVE = 2.5       # ... and the label block ends this far above the stack top (the column-total rule)
ELBOW_ABOVE = 11.4        # elbow label above a stack: label centre this far above the stack top (17, 38)
ELBOW_NEAR = 7.4          # elbow label inside the neighbour segment: centre this far above the small segment (76)
LEADER_PEN = dict(color='000000', width_pt=0.75, dash='solid', dash_pattern=None)


def _bbox(lines, st, cx, top):
    lines = [l for l in lines if l and l.strip()]
    w = max([C.text_width(l, st) for l in lines] or [0.0])
    return (cx - w / 2.0, top, cx + w / 2.0, top + len(lines) * C.line_pitch(st))


def _hit(b, occupied, pad=2.0):
    return any(b[0] < o[2] - pad and b[2] > o[0] + pad and b[1] < o[3] - pad and b[3] > o[1] + pad for o in occupied)


def _slot(G):
    """horizontal room of one column label: the smallest distance between neighbouring stack centres."""
    st = G['stacks']
    if len(st) < 2:
        return G['plot'][2]
    cs = [s['rect'][0] + s['rect'][2] / 2 for s in st]
    return min(b - a for a, b in zip(cs, cs[1:]))


def fit_lines(lines, st, width, min_pt=7.0, hyphen=True):
    """B1 wrap: lines that fit `width` stay as given; otherwise the words are re-wrapped to `width`, the size shrinks
    (down to min_pt) while a word is still too wide, and a last resort breaks the word with a hyphen.
    Returns (lines, style)."""
    lines = [l for l in lines if l is not None and l.strip()]
    if not lines or max(C.text_width(l, st) for l in lines) <= width:
        return lines, st
    text = ' '.join(l.strip() for l in lines)
    size = st.size
    while True:
        s2 = st.but(size=size)
        w = C.wrap(text, s2, width)
        if max(C.text_width(l, s2) for l in w) <= width or size <= min_pt:
            break
        size = round(size - 0.5, 2)
    out = []
    for l in w:
        while hyphen and len(l) > 3 and C.text_width(l, s2) > width:   # a single word wider than the slot: hyphen break
            k = len(l) - 1
            while k > 2 and C.text_width(l[:k] + '-', s2) > width:
                k -= 1
            out.append(l[:k] + '-')
            l = l[k:]
        out.append(l)
    return out, s2


def resolve_overlaps(items, slot, gap=1.5):
    """items: [dict(cx, lines, st)] of one row of labels. Labels whose boxes touch a neighbour are re-wrapped to `slot`
    (fit_lines: wrap, shrink to 7 pt, hyphen break); labels that clear their neighbours stay exactly as given (the gallery's
    own wraps)."""
    if _CTX['authored']:
        return items
    order = sorted(range(len(items)), key=lambda i: items[i]['cx'])
    box = lambda it: (it['cx'] - max([C.text_width(l, it['st']) for l in it['lines']] or [0]) / 2,
                      it['cx'] + max([C.text_width(l, it['st']) for l in it['lines']] or [0]) / 2)
    newdata = bool(_CTX.get('newdata'))
    if newdata:
        gap = max(gap, 6.0)          # new data: neighbouring names keep a clear gap (critic F3: 'visits)Medium')
    bad = set()
    for a, b in zip(order, order[1:]):
        if box(items[a])[1] + gap > box(items[b])[0]:
            bad.update((a, b))
    if newdata:
        bad.update(i for i, it in enumerate(items) if box(it)[1] - box(it)[0] > slot)
    for i in bad:
        # new data: words are never broken mid-word ('excludi-ng', critic F2); a word wider than the slot shrinks to
        # 6.5 pt and, if still too wide, the row is staggered below
        items[i]['lines'], items[i]['st'] = fit_lines(items[i]['lines'], items[i]['st'], slot,
                                                      **({'min_pt': 6.5, 'hyphen': False} if newdata else {}))
        if newdata:
            # at most 3 lines: smaller type (to 7 pt) before a fourth line
            while len(items[i]['lines']) > 3 and items[i]['st'].size > 7.0:
                s2 = items[i]['st'].but(size=round(items[i]['st'].size - 0.5, 2))
                items[i]['lines'], items[i]['st'] = fit_lines([' '.join(items[i]['lines'])], s2, slot, hyphen=False)
    if bad:      # one size for the whole row: the smallest any label needed
        size = min(it['st'].size for it in items)
        for it in items:
            if it['st'].size > size:
                it['st'] = it['st'].but(size=size)
    if newdata:
        # names that still touch a neighbour: every second one drops below the deepest name (a staggered row)
        clash = any(box(items[a])[1] + 1.0 > box(items[b])[0] for a, b in zip(order, order[1:]))
        if clash:
            rows = max(len(it['lines']) for it in items)
            for j, i in enumerate(order):
                if j % 2 == 1:
                    items[i]['dy'] = rows * C.line_pitch(items[i]['st']) + 1.0
    return items


def _lead_target(ch, stack, rec):
    """a column-top record that is really a segment name label (17 'Other Bets 1%'): the segment whose series name
    starts the text; else (unnamed series, 38) the smallest segment whose share equals the percentage the text ends
    with. Only when the chart draws leader lines."""
    if not _pen(ch, 'leader') or not stack:
        return None
    text = ' '.join(l.strip() for l in rec.get('lines') or [] if l)
    best = None
    for g in stack['segs']:
        nm = ' '.join((g.get('series') or '').split())
        if nm and not nm.startswith('#') and text.startswith(nm) and (best is None or len(nm) > len(best[0])):
            best = (nm, g)
    if best:
        return best[1]
    m = re.search(r'(\d+(?:\.\d+)?)\s*%\s*$', text)
    if m:
        pct = float(m.group(1))
        cand = [g for g in stack['segs'] if g['share'] is not None and abs(g['share'] * 100 - pct) <= 0.6 and g['share'] < 0.06]
        if cand:
            return min(cand, key=lambda g: g['share'])
    return None


def _cats_and_totals(job, ch, G, st0, occupied):
    labels = ch.get('labels') or {}
    px, py, pw, ph = G['plot']
    pb = py + ph
    stacks = G['stacks']
    stack_by_id = {s['id']: s for s in stacks}
    slot = _slot(G) - 2.0
    cat_rows = 0
    groups_lbl = []
    items = []
    plan = _CTX.get('catplan')
    for rec in labels.get('category') or []:
        s = stack_by_id.get(rec.get('target'))
        lst = _style(rec, st0)
        if not s:
            groups_lbl.append(rec)
            continue
        if plan:
            continue
        items.append(dict(cx=s['rect'][0] + s['rect'][2] / 2, lines=[l for l in rec['lines'] if l and l.strip()], st=lst))
    if plan:
        cs = plan['cs']
        for k, lines in plan['items']:
            if plan['mode'] == 'flat':
                put_top(job, lines, cs[k], pb + C.CAT_TOP_GAP, plan['st'], key='cat')
                occupied.append(_bbox(lines, plan['st'], cs[k], pb + C.CAT_TOP_GAP))
            else:
                MT.draw_rot(job, lines, cs[k], pb + C.CAT_TOP_GAP, plan['st'], key='cat')
                w_ = max(C.text_width(l, plan['st']) for l in lines) * 0.7071
                occupied.append((cs[k] - w_, pb, cs[k] + 0.2 * w_, pb + C.CAT_TOP_GAP + plan['band']))
        cat_rows = int(math.ceil(plan['band'] / max(1.0, C.line_pitch(plan['st']))))
    for it in resolve_overlaps(items, slot):
        dy = it.get('dy', 0.0)
        put_top(job, it['lines'], it['cx'], pb + C.CAT_TOP_GAP + dy, it['st'], key='cat')
        occupied.append(_bbox(it['lines'], it['st'], it['cx'], pb + C.CAT_TOP_GAP + dy))
        cat_rows = max(cat_rows, len(it['lines']) + (int(round(dy / C.line_pitch(it['st']))) if dy else 0))
    if groups_lbl:
        n = len(stacks)
        br = _groups(ch, n)
        starts = [0] + [b + 1 for b in br]
        spans = [(a, (starts[i + 1] - 1) if i + 1 < len(starts) else n - 1) for i, a in enumerate(starts)]
        spans = spans[-len(groups_lbl):]
        for rec, (a, b) in zip(groups_lbl, spans):
            lst = _style(rec, st0)
            cx = (stacks[a]['rect'][0] + stacks[b]['rect'][0] + stacks[b]['rect'][2]) / 2
            put_top(job, rec['lines'], cx, pb + C.CAT_TOP_GAP + cat_rows * C.line_pitch(lst) + 4.0, lst, key='group')
    # column totals (last line ends 2.5 pt above the stack top); name-like records become leader labels
    G['lead_tops'] = []
    top_rows = 0
    tops = []
    for rec in labels.get('stack_top') or []:
        s = stack_by_id.get(rec.get('target'))
        if not s:
            continue
        lst = _style(rec, st0)
        lines = [l for l in rec['lines'] if l and l.strip()]
        g = _lead_target(ch, s, rec)
        if g is not None:
            G['lead_tops'].append((rec, s, g, lines, lst))
            continue
        tops.append(dict(cx=s['rect'][0] + s['rect'][2] / 2, lines=lines, st=lst, y=s['rect'][1]))
    for it in resolve_overlaps(tops, slot + 2.0):
        top = it['y'] - C.CAT_TOP_GAP - len(it['lines']) * C.line_pitch(it['st'])
        put_top(job, it['lines'], it['cx'], top, it['st'], key='total')
        occupied.append(_bbox(it['lines'], it['st'], it['cx'], top))
        top_rows = max(top_rows, len(it['lines']))
    return cat_rows, top_rows


def bwd_ok(lines, lst, w):
    return max(C.text_width(l, lst) for l in lines) <= w + 2.0


def _min_ratio():
    return INSIDE_MIN_RATIO_NEW if _CTX.get('newdata') else INSIDE_MIN_RATIO


def _segment_labels(job, ch, G, st0, occupied):
    """B1 fit order for every segment label: inside (centred) -> elbow leader above the small segment (inside the
    neighbour, or above the stack) -> straight leader to the right of the stack -> suppress. A label that would
    overlap another one drops to the next option."""
    labels = ch.get('labels') or {}
    stacks = G['stacks']
    seg_by_id = {g['id']: g for s in stacks for g in s['segs']}
    stack_of = {g['id']: s for s in stacks for g in s['segs']}
    pending = []

    def prep(rec, g, lst, floor=None):
        x, y, w, h = g['rect']
        lines = [l for l in rec.get('lines') or [] if l and l.strip()]
        bw0, bh0 = C.block_size(lines, lst) if lines else (0.0, 0.0)
        if lines and bw0 > w + 2.0 and w > 8 and not _CTX['authored']:
            # B1 wrap_width: wrap to the bar, shrink to 7.5 pt, then drop the name and keep the value (the legend names it);
            # a column of 24 pt or less goes straight to the value (round 3: dense new data showed no inside label at all)
            mp = floor if floor is not None else max(7.5, lst.size - 2.5)
            l2, s2 = fit_lines(lines, lst, max(w - 2.0, 8.0), min_pt=mp) if w > 24 else (lines, lst)
            if w <= 24 or max(C.text_width(l, s2) for l in l2) > w + 2.0 or any(l.endswith('-') for l in l2):
                l2, s2 = fit_lines(lines[-1:] if len(lines) > 1 else [lines[0].split()[-1]], lst, max(w - 2.0, 8.0),
                                   min_pt=mp)
            lines, lst = l2, s2
            bw0, bh0 = C.block_size(lines, lst)
        return lines, lst, bw0, bh0

    # new data: ONE label size for the whole chart (critic r3 F4: '5%' larger than '31%'): the smallest size any inside
    # label needs, then every label is fitted again at that size
    size_all = None
    if _CTX.get('newdata'):
        need = []
        for rec in labels.get('segment') or []:
            g = seg_by_id.get(rec.get('target'))
            if g:
                l_, s_, bw_, bh_ = prep(rec, g, _style(rec, st0))
                if l_ and bw_ <= g['rect'][2] + 2.0 and g['rect'][3] >= _min_ratio() * bh_ and not g['hairline']:
                    need.append(s_.size)
        size_all = min(need) if need else None
    for rec in labels.get('segment') or []:
        g = seg_by_id.get(rec.get('target'))
        if not g:
            continue
        lst = _style(rec, st0)
        x, y, w, h = g['rect']
        if size_all is not None:
            lst = lst.but(size=min(lst.size, size_all))
        lines, lst, bw0, bh0 = prep(rec, g, lst, floor=size_all)
        if not lines:
            continue
        inb = _bbox(lines, lst, x + w / 2, y + h / 2 - bh0 / 2)
        if bw0 <= w + 2.0 and h >= _min_ratio() * bh0 and not g['hairline'] and not _hit(inb, occupied, pad=INSIDE_OVERLAP):
            put_center(job, lines, x + w / 2, y + h / 2, lst, key=g['id'])
            occupied.append(inb)
        else:
            pending.append((rec, g, lines, lst, stack_of[g['id']], False))
    no_leader_pen = not _pen(ch, 'leader')
    for rec, s, g, lines, lst in G.get('lead_tops') or []:
        pending.append((rec, g, lines, lst, s, True))
    for rec, g, lines, lst, s, from_top in pending:
        x, y, w, h = g['rect']
        if _CTX['authored'] and no_leader_pen and not from_top and not g['hairline'] and bwd_ok(lines, lst, w):
            # no leader style in this chart (225): an over-full label stays in its segment unless it would collide
            b = _bbox(lines, lst, x + w / 2, y + h / 2 - len(lines) * C.line_pitch(lst) / 2)
            if not _hit(b, occupied):
                put_center(job, lines, x + w / 2, y + h / 2, lst, key=g['id'])
                occupied.append(b)
                continue
        _leader_label(job, ch, G, s, g, lines, lst, occupied)


def _crosses_connector(box, conns, pad=1.0):
    """True when a (dashed) connector passes through the label box: such a label would be overprinted."""
    x0, y0, x1, y1 = box[0] - pad, box[1] - pad, box[2] + pad, box[3] + pad
    for ax, ay, bx, by in conns:
        if bx <= x0 or ax >= x1:
            continue
        for xx in (max(ax, x0), min(bx, x1)):
            t = (xx - ax) / (bx - ax) if bx != ax else 0.0
            yy = ay + t * (by - ay)
            if y0 <= yy <= y1:
                return True
        # a connector that crosses the box between its x edges
        ya = ay + (max(ax, x0) - ax) / (bx - ax) * (by - ay) if bx != ax else ay
        yb = ay + (min(bx, x1) - ax) / (bx - ax) * (by - ay) if bx != ax else by
        if (ya - y0) * (yb - y0) < 0 or (ya - y1) * (yb - y1) < 0:
            return True
    return False


def _leader_label(job, ch, G, s, g, lines, lst, occupied):
    px, py, pw, ph = G['plot']
    x, y, w, h = g['rect']
    sx, sy, sw, sh = s['rect']
    pitch = C.line_pitch(lst)
    bh = len(lines) * pitch
    bwd = max(C.text_width(l, lst) for l in lines)
    seg_top = y
    is_top = abs(y - sy) < 0.6
    col = lst.color
    if (col or '').upper() == 'FFFFFF':
        col = '000000'       # a label moved OUT of its (dark) segment is printed black on the white page
    tries = []
    newdata = bool(_CTX.get('newdata'))
    if is_top:                                   # above the stack
        # one line: centre ELBOW_ABOVE over the stack top (17: 11.25 pt measured); a block of 2+ lines: the column-total
        # rule (38, passes)
        cy_above = (sy - ELBOW_ABOVE) if len(lines) == 1 else (sy - CAT_GAP_ABOVE - bh / 2.0)
        tries.append(('above', sx + ELBOW_LEFT + ELBOW_DX, cy_above, col))
        if newdata:
            # new data: when the totals row is taken, the elbow label gets its own row above it (gallery 38); it never
            # sits next to a total on one row ('1% 120k' read as one label, critic F2)
            for r_ in (1, 2):
                tries.append(('above', sx + ELBOW_LEFT + ELBOW_DX, sy - CAT_GAP_ABOVE - bh / 2.0 - r_ * (bh + 2.0), col))
    for nb in s['segs']:                         # inside the neighbour above the small segment
        if nb is g:
            continue
        nx, ny, nw, nh = nb['rect']
        if abs((ny + nh) - y) < 0.6 and nh >= bh + ELBOW_NEAR + 4:
            tries.append(('near', sx + 6.0 + ELBOW_DX, y - ELBOW_NEAR, C.text_color(nb['color'])))
    if not _CTX['authored']:
        for nb in s['segs']:                     # inside the neighbour BELOW (label at its top, leader up to the segment)
            nx, ny, nw, nh = nb['rect']
            if nb is not g and abs(ny - (y + h)) < 0.6 and nh >= bh + ELBOW_NEAR + 4:
                tries.append(('below', sx + 6.0 + ELBOW_DX, y + h + ELBOW_NEAR, C.text_color(nb['color'])))
    stacks = G['stacks']
    i = stacks.index(s)
    room = (stacks[i + 1]['rect'][0] - (sx + sw)) if i + 1 < len(stacks) else 1e9
    if newdata and i + 1 == len(stacks) and ((ch.get('options') or {}).get('legend') or {}).get('position') == 'right':
        room = 0.0      # new data: the right legend column owns the space right of the last stack (no label on it, F2)
    tries.append(('right', sx + sw + 8.0, y + h / 2, col))
    pen = _pen(ch, 'leader')
    pen = _penspec(pen) if pen else LEADER_PEN
    for kind, lx, cy, color in tries:
        if kind == 'right' and bwd + 10.0 > room:
            continue
        if kind == 'right':
            # a right-hand label stays inside the plot height: a thin bottom (top) segment would otherwise put it on
            # the category axis line (above the column tops); the leader then slopes to it (new data, France 2%)
            cy = min(max(cy, py + bh / 2.0 + 0.5), py + ph - bh / 2.0 - 0.5)
        box = _bbox(lines, lst, lx + bwd / 2, cy - bh / 2)
        if newdata and kind == 'above':
            # the elbow's vertical leg runs from the label down to the stack top: it never cuts a total or another
            # label (critic r3 F4: a '1%' leader through the total '32'); else the leg moves to the column's left edge
            def leg_hits(lx_):
                lgx = lx_ - ELBOW_DX
                return any(b[0] - 0.5 < lgx < b[2] + 0.5 and b[1] < seg_top and b[3] > cy for b in occupied)
            if leg_hits(lx):
                lx2 = sx + 0.8 + ELBOW_DX
                box2 = _bbox(lines, lst, lx2 + bwd / 2, cy - bh / 2)
                if leg_hits(lx2) or _hit(box2, occupied, pad=-4.0):
                    continue
                lx, box = lx2, box2
        if _crosses_connector(box, G.get('conn') or []):
            continue
        if _hit(box, occupied, pad=(-4.0 if newdata else 2.0)) or box[1] < -2 or box[3] > job.h_pt + 1 or box[2] > job.w_pt + 2:
            continue
        if kind == 'above' and len(lines) > 1:
            # multi-line elbow label above a stack (38): lines are centred on each other and the block sits 1.07 pt lower
            used = put_vcenter_c(job, lines, lx, cy + ELBOW_ML_DY, lst.but(color=color), key='seglead')
        else:
            used = put_vcenter(job, lines, lx, cy, lst.but(color=color), align='l', key='seglead')
        occupied.append(box)
        ux = used[0] if used else lx
        uy = (used[1] - C.metrics(lst)[1] + pitch / 2.0) if used else cy      # horizontal at the FIRST line's centre (38)
        if kind == 'right':
            C.line(job, [(x + w / 2, y + h / 2), (ux - 2.0, uy)], pen, 'leader')
        elif kind == 'below':
            C.line(job, [(ux, uy), (ux - ELBOW_DX, uy), (ux - ELBOW_DX, y + h)], pen, 'leader')
        else:
            C.line(job, [(ux, uy), (ux - ELBOW_DX, uy), (ux - ELBOW_DX, seg_top)], pen, 'leader')
        return True
    return False       # no room: suppressed (B1)


def _lines_for_series(flat, used, name):
    """consecutive unused strings of `flat` that join to the series name -> ([lines], record), else None."""
    norm = lambda q: ' '.join((q or '').split())
    nn = norm(name)
    for i, (t, rec) in enumerate(flat):
        if i in used or not nn.startswith(norm(t)) or not norm(t):
            continue
        out, acc = [], ''
        for j in range(i, len(flat)):
            if j in used:
                break
            acc2 = norm(acc + ' ' + flat[j][0])
            if not nn.startswith(acc2):
                break
            out.append(j); acc = acc2
            if acc == nn:
                used.update(out)
                return [flat[q][0] for q in out], rec
    return None


def _tick_gap(st, tk_pen, ax_pen):
    """value tick labels end this far left of the axis: 3.1 pt at 10 pt, 0.275 pt less per pt of size (120, 148, 177,
    186, 225); 1.33 pt less when the chart draws neither tick marks nor an axis line (207)."""
    g = C.AXIS_GAP - 0.275 * max(0.0, st.size - 10.0)
    return g if (tk_pen or ax_pen) else g - 1.33


def _name_match(a, b):
    """series name vs the printed name: equal, or one starts the other ('African' / 'African American')."""
    a, b = ' '.join((a or '').split()).lower(), ' '.join((b or '').split()).lower()
    return bool(a and b and (a == b or a.startswith(b) or b.startswith(a)))


def _seg_for(G, name, which='last', anchor=None):
    stacks = G['stacks']
    s0 = stacks[-1] if which == 'last' else stacks[0]
    for g in s0['segs']:            # the series name wins over a derived anchor (225: anchors are off by one)
        if g['series'] == name:
            return s0, g
    for g in s0['segs']:
        if _name_match(g['series'], name):
            return s0, g
    if anchor and anchor.get('segment'):
        for s in stacks:
            for g in s['segs']:
                if g['id'] == anchor['segment']:
                    return s, g
    return s0, None


def _legends(job, ch, G, st0, cat_rows):
    labels = ch.get('labels') or {}
    opts = ch.get('options') or {}
    px, py, pw, ph = G['plot']
    pb = py + ph
    inline = opts.get('legend_inline') or {}
    leg = opts.get('legend') or {}
    series = ch.get('series') or []
    colors = {s.get('name'): s.get('color') for s in series}
    recs = (labels.get('legend') or []) + (labels.get('series_end_label') or [])
    start = labels.get('series_start_label') or []
    flat = _strings(recs)
    used = set()

    norm = lambda s: ' '.join((s or '').split())

    def lines_for(name):
        """the label lines of one legend name: the string itself, or consecutive strings that join to it."""
        nn = norm(name)
        for i, (t, rec) in enumerate(flat):
            if i in used:
                continue
            if norm(t) == nn:
                used.add(i)
                return [t], rec
            if nn.startswith(norm(t)):
                out, acc = [], ''
                for j in range(i, min(len(flat), i + 5)):
                    if j in used:
                        break
                    acc2 = norm(acc + ' ' + flat[j][0])
                    if not nn.startswith(acc2):
                        break
                    out.append(j); acc = acc2
                    if acc == nn:
                        used.update(out)
                        return [flat[q][0] for q in out], rec
                # the continuation may be a later record (217: 'Freight &' is a legend record, 'Other' a
                # series_end_label after 'Delivery' and 'Mobility'): join any unused strings that complete the name
                out, acc = [i], norm(t)
                while acc != nn:
                    j = next((q for q in range(len(flat)) if q not in used and q not in out
                              and nn.startswith(norm(acc + ' ' + flat[q][0]))), None)
                    if j is None:
                        break
                    out.append(j); acc = norm(acc + ' ' + flat[j][0])
                if acc == nn:
                    used.update(out)
                    return [flat[q][0] for q in out], rec
        return [name], (recs[0] if recs else None)

    if inline.get('names') and inline.get('side', 'right') == 'right':
        sw = bool(inline.get('swatches')) or bool([o for o in (leg.get('swatch') or [])])
        last_xy = None
        plan = []
        for nm in inline['names']:
            s, g = _seg_for(G, nm['text'], 'last', nm.get('anchor'))
            if g is None:
                continue
            lines, rec = lines_for(nm['text'])
            lst = _style(rec, st0)
            plan.append([nm, s, g, lines, rec, lst, g['rect'][1] + g['rect'][3] / 2, block_h(lines, lst)])
        # names never overlap: walk top-down, push a name below its upper neighbour; a name never starts above the
        # plot top by more than 1.67 pt (225 'Magazines' on a 2 % segment)
        plan.sort(key=lambda q: q[6])
        prev_bottom = py - 1.67
        for q in plan:
            q[6] = max(q[6], prev_bottom + q[7] / 2)
            prev_bottom = q[6] + q[7] / 2
        for nm, s, g, lines, rec, lst, cy, _h in plan:
            if sw:
                sx = px + pw + LEGEND_DX
                _swatch(job, sx, cy - C.LEG_SWATCH / 2, colors.get(nm['text']) or g['color'])
                x0 = sx + C.LEG_SWATCH + C.LEG_TEXT_GAP + C.metrics(lst)[0]
            else:
                x0 = s['rect'][0] + s['rect'][2] + NAME_DX
            # one text shape per string (217: 'Freight &' and 'Other' are two strings of the slide, not one)
            pl = C.line_pitch(lst)
            for li, l_ in enumerate(lines):
                put_vcenter(job, [l_], x0, cy - len(lines) * pl / 2 + (li + 0.5) * pl, lst, align='l', key='legend')
            last_xy = (x0, cy + len(lines) * C.line_pitch(lst) / 2, lst)
            G.setdefault('legend_rows', []).append(cy)
            G['legend_x0'] = x0
            G['legend_right'] = max(G.get('legend_right', 0.0), x0 + max(C.text_width(l_, lst) for l_ in lines))
        # strings the options did not name (continuation lines, extra names): one line each under the last name
        if last_xy:
            x0, yb, lst = last_xy
            for i, (t, rec) in enumerate(flat):
                if i not in used:
                    put_top(job, [t], x0, yb, _style(rec, st0), align='l', key='legend')
                    yb += C.line_pitch(lst)
                    used.add(i)
    elif recs:
        pos = leg.get('position') or 'right'
        # one item per series, top series first (the stack order read top to bottom); a name that the user wrapped over
        # several strings is joined back (lines_for); strings no series claims follow without a swatch
        items = []
        unnamed = [sr.get('color') for sr in reversed(series) if (sr.get('name') or '').startswith('#')]
        by_name = {' '.join((sr.get('name') or '').split()): sr.get('color') for sr in series}
        for rec in labels.get('legend') or []:
            strs = [l for l in rec.get('lines') or [] if l and l.strip()]
            if not strs:
                continue
            col = (rec.get('anchor') or {}).get('swatch_color') or by_name.get(' '.join(strs[0].split()))
            if len(strs) > 1 and unnamed:
                # several entries grouped into one record (20, 26, 29): the first keeps the record's swatch colour,
                # the others take the colours of the series the extraction could not name
                items.append(([strs[0]], rec, col))
                for t in strs[1:]:
                    items.append(([t], rec, unnamed.pop(0) if unnamed else None))
            else:
                items.append((strs, rec, col))
        if not items:                       # no legend records: one item per series, named by the series
            for sr in reversed(series):
                items.append(([sr.get('name')], None, sr.get('color')))
        # continuation strings of the names (series_end_label records): a legend name wraps only when it is long, so
        # the continuations belong to the LONG names (first line at least 85 % of the longest), in order. They are
        # joined only when their count equals the number of long names (20: 'Asia' -> 'Eastern Europe & Central',
        # 'Alpine countries)' -> 'Western Europe (excluding', ...); otherwise they are left out with a note, never
        # hung under a name they may not belong to (critic r3 F1: legend words mixed between entries)
        conts = [[l for l in rec.get('lines') or [] if l and l.strip()] for rec in labels.get('series_end_label') or []]
        conts = [c_ for c_ in conts if c_]
        if conts and items:
            wid = [C.text_width(ln[-1], _style(rec, st0)) for ln, rec, _ in items]
            longest = max(wid)
            cand = [i for i, w_ in enumerate(wid) if w_ >= 0.85 * longest and len(items[i][0]) == 1]
            if len(cand) == len(conts):
                for i, c_ in zip(cand, conts):
                    items[i] = (items[i][0] + c_, items[i][1], items[i][2])
            elif len(conts) == 1 and len(items) == 1:
                items[0] = (items[0][0] + conts[0], items[0][1], items[0][2])
            else:
                sys.stderr.write('stacked_column_100: note: %d legend continuation string(s) left out (%s): they '
                                 'cannot be matched to the legend names\n' % (len(conts), ' / '.join(' '.join(c_) for c_ in conts)[:80]))
        if not items:
            return
        lst = _style(items[0][1], st0)
        if pos == 'bottom':
            # the legend row sits under the deepest category block of the slide (dashboards share the row, 76) and
            # under any group-label row (230)
            rows = cat_rows
            for c2 in (job.page.get('charts') or []):
                for r2 in (c2.get('labels') or {}).get('category') or []:
                    if r2.get('target'):
                        rows = max(rows, len(r2.get('lines') or []))
            if any(not r2.get('target') for r2 in labels.get('category') or []):
                rows += 1
            cst = _style((labels.get('category') or [None])[0], st0)
            y = pb + C.CAT_TOP_GAP + max(rows, 1) * C.line_pitch(cst) + LEGEND_ROW_GAP
            # the reference tool's bottom legend stands at the foot of the chart box (swatch top 362.3 pt in a 384.2 pt box on 230, 232, 76,
            # 144, 246 of the gallery); it is lower than that only when the rows above need the room (round-3 pass 2)
            y = max(y, 362.3 * job.h_pt / 384.2)
            tx = C.LEG_SWATCH + C.LEG_TEXT_GAP
            widths = [tx + max(C.text_width(l, _style(rec, st0)) for l in ln) for ln, rec, _ in items]
            gap = LEGEND_ITEM_GAP
            x = px + pw / 2 - (sum(widths) + gap * (len(widths) - 1)) / 2
            for (ln, rec, col), wd in zip(items, widths):
                if col:
                    _swatch(job, x, y, col)
                for li, l_ in enumerate(ln):       # one shape per string of the slide (217: 'Freight &' / 'Other')
                    put_top(job, [l_], x + tx, y - 0.96 + li * C.line_pitch(_style(rec, st0)), _style(rec, st0), align='l', key='legend')
                x += wd + gap
        else:
            lp = C.line_pitch(lst)
            pitches = [max(C.LEG_PITCH, len(ln) * lp + 1.9) for ln, _, _ in items]
            y = pb - LEGEND_BOTTOM_GAP - sum(pitches) + 1.9
            sx = px + pw + LEGEND_DX
            for (ln, rec, col), pt_ in zip(items, pitches):
                if col:
                    _swatch(job, sx, y, col)
                for li, l_ in enumerate(ln):
                    put_top(job, [l_], sx + C.LEG_SWATCH + C.LEG_TEXT_GAP, y - 0.96 + li * C.line_pitch(_style(rec, st0)),
                            _style(rec, st0), align='l', key='legend')
                # the row centre of this item (a side column with one cell per legend row is set level with it)
                G.setdefault('legend_rows', []).append(y + C.LEG_SWATCH / 2)
                G['legend_right'] = max(G.get('legend_right', 0.0), sx + C.LEG_SWATCH + C.LEG_TEXT_GAP
                                        + max(C.text_width(l_, _style(rec, st0)) for l_ in ln))
                y += pt_
    # names left of the first stack (row_labels_left)
    if start:
        names = (inline.get('names') if inline.get('side') == 'left' else None) or [{'text': t} for t, _ in _strings(start)]
        sflat = _strings(start)
        for nm in names:
            s, g = _seg_for(G, nm['text'], 'first', nm.get('anchor'))
            if g is None:
                continue
            rec = next((r for t, r in sflat if t == nm['text']), start[0])
            lst = _style(rec, st0)
            put_vcenter(job, [nm['text']], s['rect'][0] - NAME_DX, g['rect'][1] + g['rect'][3] / 2, lst, align='r', key='legend')


SIDE_MIN_GAP = 4.0      # side column: least gap after the legend names


def _side(job, ch, G, st0, kind):
    """a values column (side_column) or a CAGR column (cagr_column) right of the plot: cells right-aligned, one per
    segment of the last stack (top to bottom), an anchor-less cell = total row above the stack, a header above."""
    labels = ch.get('labels') or {}
    opts = ch.get('options') or {}
    px, py, pw, ph = G['plot']
    pb = py + ph
    if kind == 'side':
        col = ((opts.get('side_column') or {}).get('columns') or [None])[0]
        recs = (labels.get('side_column_header') or []) + (labels.get('side_column_cell') or [])
        right = job.w_pt - SIDE_RIGHT
    else:
        col = ((opts.get('cagr_column') or {}).get('columns') or [None])[0]
        recs = labels.get('cagr_cell') or []
        right = job.w_pt - CAGR_RIGHT
    if not recs:
        return
    flat = _strings(recs)
    used = [False] * len(flat)

    def take(text):
        for i, (t, r) in enumerate(flat):
            if not used[i] and t.strip() == (text or '').strip():
                used[i] = True
                return t, r
        return None, None

    last = G['stacks'][-1]
    segs_top = list(reversed(last['segs']))
    cells = [c for c in (col or {}).get('cells') or []]
    seg_cells = [c for c in cells if (c.get('anchor') or {}).get('segment')]
    free_cells = [c for c in cells if not (c.get('anchor') or {}).get('segment')]
    placed = []
    sty = _style(flat[0][1], st0)
    p = C.line_pitch(sty)
    # cells that are rows of the legend (anchor.row 0..n-1 of the side_column_cell records, one per legend item: 43)
    # are set level with the legend rows (critic r3 F2: '% Diff.' cells were laid on the segments, not the rows)
    rows = sorted(G.get('legend_rows') or [])
    row_recs = [r for r in labels.get('side_column_cell') or [] if isinstance((r.get('anchor') or {}).get('row'), int)]
    if kind == 'side' and seg_cells and rows and len(seg_cells) == len(rows) and len(row_recs) == len(rows) \
            and sorted(r['anchor']['row'] for r in row_recs) == list(range(len(rows))):
        pairs = [(c, dict(rect=(0.0, y_, 0.0, 0.0))) for c, y_ in zip(seg_cells, rows)]
    # per-segment cells: top->bottom onto the last stack's segments when the counts agree, else by anchor
    elif seg_cells and len(seg_cells) == len(segs_top):
        pairs = list(zip(seg_cells, segs_top))
    else:
        sid = {g['id']: g for s in G['stacks'] for g in s['segs']}
        pairs = [(c, sid.get(c['anchor']['segment'])) for c in seg_cells]
    widest = 0.0
    todo = []
    for c, g in pairs:
        t, r = take(c['text'])
        if t is None or g is None:
            continue
        lst = _style(r, st0)
        widest = max(widest, C.text_width(t, lst))
        todo.append(('seg', t, lst, g['rect'][1] + g['rect'][3] / 2))
    for c in free_cells:
        t, r = take(c['text'])
        if t is None:
            continue
        lst = _style(r, st0)
        widest = max(widest, C.text_width(t, lst))
        todo.append(('free', t, lst, None))
    # column position: with nothing between plot and column, the column is centred in the space right of the plot
    # frame and its cells right-aligned on the widest one (174, 177, 186, 221); after an inline legend it sits at the
    # box edge (216, 217, 225, 229)
    between = bool(labels.get('legend') or labels.get('series_end_label'))
    if kind == 'side' and not between and widest:
        cxc = (px + pw + job.w_pt) / 2.0
        right = cxc + C.metrics(sty)[0] + widest / 2.0
    # never closer than one space to the legend names on the left ('Asian/Other75%', critic r3 F1)
    if kind == 'side' and widest and G.get('legend_right') and right - widest < G['legend_right'] + SIDE_MIN_GAP:
        right = min(job.w_pt + 40.0, G['legend_right'] + SIDE_MIN_GAP + widest)
    top_cursor = py
    for what, t, lst, cy in todo:
        if what == 'seg':
            put_vcenter(job, [t], right, cy, lst, align='r', key=kind)
        else:     # anchor-less cell: a total row level with the column totals
            top_cursor = py - C.CAT_TOP_GAP - C.line_pitch(lst)
            put_top(job, [t], right, top_cursor, lst, align='r', key=kind)
    # total row below the plot (cagr total, side_total_value)
    tot = (col or {}).get('total') or {}
    if tot.get('text'):
        t, r = take(tot['text'])
        if t is not None:
            lst = _style(r, st0)
            put_top(job, [t], right, pb + C.CAT_TOP_GAP, lst, align='r', key=kind)
            if tot.get('caption'):
                tc, rc = take(tot['caption'])
                if tc is None:
                    tc, rc = None, None
                    for rr in labels.get('axis_title') or []:
                        pass
                if tc is not None:
                    if G.get('legend_x0') is not None:      # the caption stands in the names column (107)
                        put_top(job, [tc], G['legend_x0'], pb + C.CAT_TOP_GAP, _style(rc, st0), align='l', key=kind)
                    else:
                        put_top(job, [tc], right - C.text_width(t, lst) - 4.0, pb + C.CAT_TOP_GAP, _style(rc, st0), align='r', key=kind)
    # header: the strings left over, bottom line ending at the plot top (or above the total row)
    rest = [(t, r) for (t, r), u in zip(flat, used) if not u]
    if rest:
        cx = right - (widest / 2 if widest else C.text_width(rest[0][0], _style(rest[0][1], st0)) / 2)
        hst = [_style(r, st0) for _, r in rest]
        hp = C.line_pitch(hst[0])
        top = top_cursor - len(rest) * hp
        for k, ((t, r), s_) in enumerate(zip(rest, hst)):
            # cx already carries the size/6 centring shift of the cells (174, 186, 221: header centred on the cells)
            _emit(job, t, cx, top + C.metrics(s_)[1] + k * hp, s_, "c", kind + "_hdr")
