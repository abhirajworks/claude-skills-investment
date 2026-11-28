"""src/gen/stacked_column_new.py - raw values -> stacked_column / stacked_column_breakout chart record (new-data entry point).

    import stacked_column as SC
    rec = SC.make_record(['2021', '2022', '2023'], {'Product': [10, 12, 15], 'Services': [4, 6, 9]}, fmt='$#,##0.0B')
    SC.render_new(rec, title='Revenue', subtitle='Growing', source='Source: Company data')   # -> PROTO/gen/stacked_column_new.pptx

make_record never copies template options: the record holds only what is asked for (a blank options set means no goal
line, no arrows, no connectors).  Every label line is derived from the values with common.fmt_value.
"""
import os, sys, re, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import stacked_column_gdi as C            # noqa: E402

DEFAULT_BOX = (455930, 1752600, 8232140, 4879340)           # EMU, the standard Chart Picture box of the gallery


def parse_fmt(fmt):
    """None | dict | pattern string -> B1 format dict. Pattern: '$#,##0.0B' (prefix, # , 0.0 decimals, suffix), '0%', '#,##0'.
    Any other string is read like a printed number ('$47.8M')."""
    base = dict(prefix='', suffix='', decimals=0, thousands='', sign='', wrap='')
    if fmt is None:
        return base
    if isinstance(fmt, dict):
        base.update(fmt)
        return base
    m = re.fullmatch(r'(?P<pre>[^#0]*)(?P<num>[#,]*0(?:\.0+)?)(?P<suf>.*)', fmt)
    if m:
        num = m.group('num')
        base.update(prefix=m.group('pre'), suffix=m.group('suf'),
                    decimals=len(num.split('.')[1]) if '.' in num else 0, thousands=',' if ',' in num else '')
        return base
    got = C.infer_format(fmt)
    if got:
        base.update(got)
    return base


def _ramp_color(k):
    """series k >= 7 reuses the hues with another ramp stop (dark, then light, then darkest) so no two series share a fill."""
    if k < len(C.DEFAULT_SERIES):
        return C.DEFAULT_SERIES[k]
    hues = ('lime', 'cyan', 'slate', 'orange', 'coral', 'mint')
    stop = (3, 0, 4, 2)[((k - len(C.DEFAULT_SERIES)) // len(hues)) % 4]
    return C.RAMPS[hues[(k - len(C.DEFAULT_SERIES)) % len(hues)]][stop]


def _series_list(series, colors):
    out = []
    for k, s in enumerate(series):
        if isinstance(s, dict):
            name, col = s.get('name'), s.get('color')
        else:
            name, col = str(s), None
        if not col and colors and k < len(colors):
            col = colors[k]
        out.append(dict(name=name, color=(col or _ramp_color(k)).upper().lstrip('#')))
    return out


def _plot_area(pa):
    """the user's the reference tool plot-area setting (ADR-0022): {L, T, R, B} edge positions in pt from the chart box's top-left
    (unit 'pt' is added), or a template name 'ref_default' | 'compact' | 'fill'. layout.compute uses it exactly."""
    if isinstance(pa, str):
        if pa not in ('ref_default', 'compact', 'fill'):
            raise ValueError('plot_area must be {L, T, R, B} in pt or ref_default | compact | fill, not %r' % pa)
        return pa
    if not isinstance(pa, dict) or not all(isinstance(pa.get(e), (int, float)) for e in ('L', 'T', 'R', 'B')):
        raise ValueError('plot_area must be {"L", "T", "R", "B"} numbers in pt')
    if not (pa['R'] > pa['L'] and pa['B'] > pa['T']):
        raise ValueError('plot_area needs R > L and B > T (edge positions, not insets)')
    return {'L': float(pa['L']), 'T': float(pa['T']), 'R': float(pa['R']), 'B': float(pa['B']), 'unit': 'pt'}


def make_record(categories, series, values=None, fmt=None, *, colors=None, totals=True, seg_labels=True, legend='auto',
                axis=True, axis_title=None, font='ARIAL', label_pt=11.0, leader_lines=False,
                connectors=False, placement_emu=None, layout=None, chart_type='stacked_column', fractions=None, goal_line=None, data_rows=None, cagr_arrow=False,
                keep_labels=False, bar_gap=None, plot_area=None):
    """Build one chart record.
    categories  list of column names ('\\n' makes two lines)
    series      list of names (or {name, color}), or the {name: [values]} dict itself (then omit values); the first series is at the bottom of each stack (negatives go below 0)
    values      {series name: [one value per category]}  or  [[...per category] per series]   (None / 0 = no segment)
    fmt         '$#,##0.0B' | {prefix, suffix, decimals, thousands} | None  - used for labels, totals and axis
    colors      series colours (hex) when series are plain names; default = the reference tool ramp
    totals      label above each stack (mixed-sign stacks: positive sum above, negative sum below the stack)
    seg_labels  value label inside each segment that fits (tiny segments are suppressed, B1)
    legend      'auto' (when more than one series), 'right', 'bottom', None
    axis        draw a value axis with nice ticks;  axis_title  text at the top left
    leader_lines  add the leader pen so a label that does not fit goes beside the stack on a leader line
    connectors  dashed lines between the stack tops;  layout  optional user layout {plot_x, top, bottom, vmin, vmax, bar_ratio}
    goal_line   {'value': 581, 'label': 'Goal= (newline) $581M'} : dashed horizontal line across the plot at the value, label at its right end
    data_rows   [{'caption': 'Net margin', 'cells': ['39%', '40%', ...]}, ...] : one row per entry under the category labels, one cell per column
    cagr_arrow  True | {'label': '+12% CAGR'} : arrow over the stacks from the first to the last column; the label defaults to the
                compound growth rate of the stack totals
    keep_labels True keeps every segment label whose width fits (even in a segment shorter than the text); default drops a label when the segment is under 0.75 x the text height
    fractions   True | False | None(auto): a '%' format with every |value| <= 1.5 means fractions (0.12 -> 12%); the record then
                holds percent points (value 12) so labels, totals and ticks read '12%'
    """
    if isinstance(series, dict) and isinstance(values, (str, dict)) and fmt is None:   # make_record(cats, {..}, '$#,##0')
        fmt, values = values, None
    if isinstance(series, dict) and values is None:           # make_record(cats, {name: [values]}, fmt=...)
        series, values = list(series), series
    ser = _series_list(series, colors)
    n_s, n_c = len(ser), len(categories)
    if isinstance(values, dict):
        rows = [list(values.get(s['name']) or [None] * n_c) for s in ser]
    else:
        rows = [list(r) for r in values]
    if n_c == 0 or n_s == 0:
        raise ValueError('need at least one category and one series')
    if len(rows) != n_s or any(len(r) != n_c for r in rows):
        raise ValueError('values must be %d series x %d categories (every series needs one value per category; use null for none)' % (n_s, n_c))
    for k, r in enumerate(rows):
        for c, v in enumerate(r):
            if v in (None, ''):
                continue
            try:
                fv = float(v)
            except (TypeError, ValueError):
                raise ValueError('series %r, category %r: %r is not a number' % (ser[k]['name'], categories[c], v))
            if math.isnan(fv) or math.isinf(fv):
                raise ValueError('series %r, category %r: value must be finite' % (ser[k]['name'], categories[c]))
    f = parse_fmt(fmt)
    allv = [abs(float(v)) for r in rows for v in r if v not in (None, '')]
    if fractions is None:
        fractions = f.get('suffix', '').strip().startswith('%') and bool(allv) and max(allv) <= 1.5
    if fractions:
        rows = [[None if v in (None, '') else round(float(v) * 100.0, 10) for v in r] for r in rows]

    vals_ = [abs(float(v)) for r in rows for v in r if v not in (None, '')]
    if int(f.get('decimals') or 0) == 0 and vals_ and max(vals_) < 10 and any(abs(v - round(v)) > 1e-9 for v in vals_):
        for d_ in (1, 2, 3):                                   # a zero-decimal format on values under 10 would print 0 / 1: add decimals
            f = dict(f, decimals=d_)
            if all(abs(v * 10 ** d_ - round(v * 10 ** d_)) < 1e-6 for v in vals_):
                break

    def sty(color='000000'):
        return dict(font=font.upper(), size_pt=label_pt, bold=False, italic=False, underline=False, color=color, angle_deg=0.0)

    H = (placement_emu or DEFAULT_BOX)[3] / 12700.0
    stacks = []
    lab = {'category': [], 'segment': [], 'stack_top': [], 'stack_bottom': [], 'axis_tick': [], 'legend': []}
    pos_max = neg_min = 0.0
    for c in range(n_c):
        sid = 's%d' % c
        segs, pos, neg = [], 0.0, 0.0
        for k in range(n_s):
            v = rows[k][c]
            if v is None or v == 0:
                continue                                      # zero / missing value: no segment, no label (F5)
            v = float(v)
            gid = '%s_%d' % (sid, k)
            col = ser[k]['color']
            segs.append(dict(id=gid, series=ser[k]['name'], value=v, share=None, color=col,
                             label=[C.fmt_value(v, f)] if seg_labels else None, hairline=False))
            if seg_labels:
                lab['segment'].append(dict(target=gid, lines=[C.fmt_value(v, f)], style=sty(C.text_color(col)), auto=True))
            if v > 0:
                pos += v
            else:
                neg += v
        pos_max, neg_min = max(pos_max, pos), min(neg_min, neg)
        cat_lines = str(categories[c]).split('\n')
        top_val = pos if (pos and neg) else pos + neg
        stacks.append(dict(id=sid, category=cat_lines, total=[C.fmt_value(top_val, f)], width=None,
                           width_kind='relative', total_label_value=None, segments=segs))
        lab['category'].append(dict(target=sid, lines=cat_lines, style=sty()))
        if totals:
            # a total that only repeats the one segment's own label is left out (a part with one segment and seg labels on)
            n_pos = sum(1 for g in segs if g['value'] > 0)
            n_neg = sum(1 for g in segs if g['value'] < 0)
            if pos and neg:                                   # mixed-sign stack: positive sum above, negative sum below (gallery 279)
                # on EVERY mixed stack, also when one segment holds the whole part (critic F5: a bottom total on some
                # columns and none on others read as missing data)
                lab['stack_top'].append(dict(target=sid, lines=[C.fmt_value(pos, f)], style=sty()))
                lab['stack_bottom'].append(dict(target=sid, lines=[C.fmt_value(neg, f)], style=sty()))
            elif not (seg_labels and len(segs) == 1 and n_c > 1 and n_s > 1):
                tgt = 'stack_bottom' if (neg and not pos) else 'stack_top'     # a negative-only stack: total under it
                lab[tgt].append(dict(target=sid, lines=[C.fmt_value(top_val, f)], style=sty()))
    ticks = []
    ft = f
    if axis:
        ticks = C.nice_ticks(neg_min, pos_max if pos_max > 0 else 1.0)
        if neg_min < 0 and totals and len(ticks) > 1:        # the negative total sits under the stack: keep it above the category row
            step = ticks[1] - ticks[0]
            if neg_min - ticks[0] < 0.045 * (ticks[-1] - ticks[0]):      # room for the total under the lowest stack
                ticks = [round(ticks[0] - step, 10)] + ticks
        ft = dict(f)
        for _ in range(4):                                     # tick labels must differ: add decimals until they do
            if len({C.fmt_value(t, ft) for t in ticks}) == len(ticks):
                break
            ft['decimals'] = int(ft.get('decimals') or 0) + 1
        for t in reversed(ticks):
            lab['axis_tick'].append(dict(target=None, lines=[C.fmt_value(t, ft)], style=sty()))
    opts = {}
    if keep_labels:
        opts['keep_labels'] = True
    if bar_gap is not None:
        opts['bar_gap'] = bar_gap
    if plot_area is not None:
        opts['plot_area'] = _plot_area(plot_area)
    pens = [dict(role='separator', color='FFFFFF', width_pt=C.separator_width(H), dash='solid', dash_pattern=None, count=0)]
    feats = ['labels_inside'] if seg_labels else []
    if totals:
        feats += ['col_totals', 'labels_above']
    if axis:
        feats += ['value_axis_y', 'axis_line']
        pens.append(dict(role='axis', color='000000', width_pt=1.27, dash='solid', dash_pattern=None, count=2))
    if leader_lines:
        feats.append('leader_lines')
        pens.append(dict(role='leader', color='000000', width_pt=0.75, dash='solid', dash_pattern=None, count=1))
    if connectors:
        feats.append('connectors')
        pens.append(dict(role='connector', color='000000', width_pt=1.0, dash='dash', dash_pattern=None, count=max(1, n_c - 1)))
    if axis_title:
        lab['axis_title'] = [dict(target=None, lines=str(axis_title).split('\n'), style=sty(), anchor={'near_stack': 's0'})]
        feats.append('axis_title')
    want_leg = (legend == 'auto' and n_s > 1) or legend in ('right', 'bottom')
    if want_leg:
        used = {sg['series'] for st_ in stacks for sg in st_['segments']}
        add_legend(lab, opts, [x for x in ser if x['name'] in used] or ser, font, label_pt, legend if legend in ('right', 'bottom') else None, sty())
        feats.append('legend')
    if goal_line:
        gl = dict(goal_line) if isinstance(goal_line, dict) else dict(value=float(goal_line))
        if fractions:
            gl['value'] = float(gl['value']) * 100.0
        opts['ref_line'] = dict(count=1, orient=['h'], width_pt=[2.54], dash=['custom'], value=float(gl['value']))
        pens.append(dict(role='ref_line', color='000000', width_pt=2.54, dash='custom', dash_pattern=[7.0, 4.0, 7.0, 4.0], count=1))
        lines = str(gl.get('label') or 'Goal='+chr(10)+C.fmt_value(float(gl['value']), f)).split(chr(10))
        lab['annotation'] = lab.get('annotation', []) + [dict(target=None, lines=lines, style=sty(), anchor={'near_stack': 's%d' % (n_c - 1)})]
        feats.append('ref_line')
    if data_rows:
        capl, cells = [], []
        for ri, row in enumerate(data_rows):
            capl.append(dict(target=None, lines=[str(row.get('caption', ''))], style=sty(), anchor={'row': ri, 'stack': None}))
            for c in range(n_c):
                v = (row.get('cells') or [])[c] if c < len(row.get('cells') or []) else ''
                cells.append(dict(target='s%d' % c, lines=[C.fmt_value(v, f) if isinstance(v, (int, float)) else str(v)], style=sty(),
                                  anchor={'row': ri, 'stack': 's%d' % c}))
        lab['data_row_caption'], lab['data_row_cell'] = capl, cells
        opts['data_rows'] = dict(n=len(data_rows))
        feats.append('data_rows')
    if cagr_arrow and n_c >= 2:
        tots = [sum(float(rows[k][c] or 0) for k in range(n_s)) for c in range(n_c)]
        txt = cagr_arrow.get('label') if isinstance(cagr_arrow, dict) else None
        if not txt and tots[0] > 0 and tots[-1] > 0:
            g = (tots[-1] / tots[0]) ** (1.0 / (n_c - 1)) - 1.0
            txt = ('+' if g >= 0 else '') + '%.0f%%' % (g * 100)
        # round 3 (critic F2): the gallery's bracket form (122) over ALL the columns, not a straight arrow through them:
        # legs up from the first and last totals, a bar above the tallest label of the span, the rate centred on it
        pens.append(dict(role='bracket_arrow', color='000000', width_pt=1.5, dash='solid', dash_pattern=None, count=1))
        if txt:
            lab['annotation'] = lab.get('annotation', []) + [dict(target=None, lines=txt.split(chr(10)), style=sty(),
                                                                  anchor={'bracket': True})]
        opts['arrows'] = dict(count=1, kinds={'bracket': 1}, colors=['000000'])
        feats += ['arrows']
    rec = dict(placement_emu=list(placement_emu or DEFAULT_BOX), chart_type=chart_type, variant='plain', features=feats,
               semantic=[], options=opts, orientation='v',
               style=dict(font=font.upper(), label_pt=label_pt, separator_width_pt=C.separator_width(H)),
               series=ser, stacks=stacks,
               value_axis=dict(orient='y', pct=False, scale='linear',
                               ticks=[dict(text=C.fmt_value(t, ft), value=t) for t in ticks]) if axis else None,
               labels={k: v for k, v in lab.items() if v}, formats={}, pens=pens, extract=dict(status='full', problems=[]))
    if layout:
        rec['layout'] = layout
    rec['_auto_labels'] = True          # new data: the builder may wrap, shrink or rotate category names to fit
    return rec


def _mix(hex_, to, t):
    a = [int(hex_[i:i + 2], 16) for i in (0, 2, 4)]
    b = [int(to[i:i + 2], 16) for i in (0, 2, 4)]
    return ''.join('%02X' % int(round(a[i] + (b[i] - a[i]) * t)) for i in range(3))


def _shades(base, n):
    """n shades of one hue, darkest first (bottom of the broken-out column) to lightest (top), like gallery 170 / 211."""
    base = base.upper().lstrip('#')
    if n == 1:
        return [base]
    out = []
    for k in range(n):
        u = k / (n - 1.0)
        out.append(_mix(base, '000000', 0.45 * (1 - 2 * u)) if u < 0.5 else _mix(base, 'FFFFFF', 0.55 * (2 * u - 1)))
    return out


PCT0 = dict(prefix='', suffix='%', decimals=0, thousands='', sign='', wrap='')


def make_breakout(stacks, breakout_from, fmt='0', *, label='name_pct', colors=None, totals=False, axis=False, font='ARIAL',
                  label_pt=11.0, axis_title=None, placement_emu=None, bar_gap=None, plot_area=None):
    """stacked_column_breakout record: a whole column and one of its segments broken out into a second column.
    stacks          [{'category': 'Total', 'segments': {name: value, ...}}, {'category': 'Streaming breakdown', 'segments': {...}}]
                    (segments bottom -> top; a list of (name, value) pairs also works; two stacks, or a chain where every stack
                    breaks out a segment of the one before)
    breakout_from   name of the segment of stack 0 that stack 1 breaks out (a list of names for a chain)
    fmt             number format of values and totals ('0', '$#,##0M', ...)
    label           'name_pct' (Cable 38%) | 'name_value' | 'name' | 'value' | 'pct' | None - one line, centred in the segment
    colors          colours of stack 0's segments (default: the reference-tool ramp); the broken-out column uses shades of the hue of the
                    segment it breaks out
    totals          True: the stack sum above each column in fmt; or a list of strings (one per stack)
    axis            True: value axis 0..100 % of each stack
    Every column is drawn at full plot height (100 % of itself), joined by two dashed lines from the broken-out segment's
    corners to the top and bottom of the next column (options.breakout.from names the segment)."""
    f = parse_fmt(fmt)
    H = (placement_emu or DEFAULT_BOX)[3] / 12700.0

    def sty(color='000000'):
        return dict(font=font.upper(), size_pt=label_pt, bold=False, italic=False, underline=False, color=color, angle_deg=0.0)

    froms = [breakout_from] if isinstance(breakout_from, str) else list(breakout_from)
    if not isinstance(stacks, (list, tuple)) or len(stacks) < 2:
        raise ValueError('a breakout needs at least 2 stacks (the whole column and its broken-out column)')
    if label not in ('name_pct', 'name_value', 'name', 'value', 'pct', None):
        raise ValueError("label must be one of name_pct, name_value, name, value, pct, null (got %r)" % (label,))
    for k, st_ in enumerate(stacks):
        segs_ = st_.get('segments') if isinstance(st_, dict) else None
        if not segs_:
            raise ValueError('stack %d has no segments' % k)
        names_ = list(segs_) if isinstance(segs_, dict) else [n for n, _ in segs_]
        for n_, v_ in (segs_.items() if isinstance(segs_, dict) else segs_):
            try:
                float(v_ if v_ not in (None, '') else 0)
            except (TypeError, ValueError):
                raise ValueError('stack %d, segment %r: %r is not a number' % (k, n_, v_))
        if k < len(froms) and froms[k] and froms[k] not in names_:
            raise ValueError('breakout_from %r is not a segment of stack %d (segments: %s)' % (froms[k], k, ', '.join(map(str, names_))))
    out_stacks, lab, ser = [], {'category': [], 'segment': []}, []
    prev_color = None
    for c, st_ in enumerate(stacks):
        segs_in = st_['segments']
        pairs = list(segs_in.items()) if isinstance(segs_in, dict) else list(segs_in)
        pairs = [(n, float(v)) for n, v in pairs if v not in (None, '') and float(v) != 0]
        tot = sum(abs(v) for _, v in pairs) or 1.0
        if c == 0:
            cols = [((colors[k] if colors and k < len(colors) else None) or _ramp_color(k)).upper().lstrip('#') for k in range(len(pairs))]
        else:
            cols = _shades(prev_color, len(pairs))
        sid = 's%d' % c
        segs = []
        for k, (name, v) in enumerate(pairs):
            gid = '%s_%d' % (sid, k)
            share = abs(v) / tot
            pct = C.fmt_value(share * 100.0, PCT0)
            lines = {'name_pct': [name + ' ' + pct], 'name_value': [name + ' ' + C.fmt_value(v, f)], 'name': [name],
                     'value': [C.fmt_value(v, f)], 'pct': [pct], None: None}[label]
            segs.append(dict(id=gid, series=name, value=(share * 100.0 if axis else v), share=share, color=cols[k], label=lines, hairline=False))
            if lines:
                lab['segment'].append(dict(target=gid, lines=lines, style=sty(C.text_color(cols[k])), auto=True))
            if c == 0:
                ser.append(dict(name=name, color=cols[k]))
        cat_lines = str(st_.get('category', '')).split('\n')
        top = None
        if totals:
            top = totals[c] if isinstance(totals, (list, tuple)) else C.fmt_value(sum(v for _, v in pairs), f)
        out_stacks.append(dict(id=sid, category=cat_lines, total=[top] if top else None, width=None, width_kind='relative',
                               total_label_value=None, segments=segs))
        lab['category'].append(dict(target=sid, lines=cat_lines, style=sty()))
        if top:
            lab.setdefault('stack_top', []).append(dict(target=sid, lines=[top], style=sty()))
        nm = froms[c] if c < len(froms) else None
        prev_color = next((g['color'] for g in segs if g['series'] == nm), segs[-1]['color'] if segs else 'A9CF41')
    pens = [dict(role='separator', color='FFFFFF', width_pt=C.separator_width(H), dash='solid', dash_pattern=None, count=0),
            dict(role='connector', color='000000', width_pt=1.0, dash='dash', dash_pattern=None, count=2 * max(1, len(out_stacks) - 1))]
    feats = ['labels_inside', 'breakout_lines'] + (['col_totals', 'labels_above'] if totals else [])
    ticks = []
    if axis:
        ticks = [0, 20, 40, 60, 80, 100]
        lab['axis_tick'] = [dict(target=None, lines=[('%d%%' % t) if t == 100 else str(t)], style=sty()) for t in reversed(ticks)]
        feats += ['value_axis_y', 'axis_line']
        pens.append(dict(role='axis', color='000000', width_pt=1.27, dash='solid', dash_pattern=None, count=2))
    if axis_title:
        lab['axis_title'] = [dict(target=None, lines=str(axis_title).split('\n'), style=sty(), anchor={'near_stack': 's0'})]
        feats.append('axis_title')
    opts = {'breakout': {'from': froms}}
    if bar_gap is not None:
        opts['bar_gap'] = bar_gap
    if plot_area is not None:
        opts['plot_area'] = _plot_area(plot_area)
    return dict(placement_emu=list(placement_emu or DEFAULT_BOX), chart_type='stacked_column_breakout', variant='plain', features=feats,
                semantic=[], options=opts, orientation='v',
                style=dict(font=font.upper(), label_pt=label_pt, separator_width_pt=C.separator_width(H)),
                series=ser, stacks=out_stacks,
                value_axis=dict(orient='y', pct=True, scale='linear',
                                ticks=[dict(text=('%d%%' % t) if t == 100 else str(t), value=float(t)) for t in ticks]) if axis else None,
                labels=lab, formats={}, pens=pens, extract=dict(status='full', problems=[]))


def add_legend(lab, opts, ser, font, label_pt, position, style):
    """legend labels (one per series, swatch colour in the anchor) and the legend position: bottom row when the names fit
    in 80 % of the box width, else a right column."""
    st = C.TextStyle(face=font.upper(), size=label_pt)
    lab['legend'] = [dict(target=None, lines=[s['name']], style=dict(style), anchor=dict(swatch_color=s['color'])) for s in ser]
    wtot = sum(C.LEG_SWATCH + C.LEG_TEXT_GAP + C.text_width(s['name'], st) + 8.5 for s in ser)
    opts['legend'] = dict(position=position or ('bottom' if wtot < 0.8 * (DEFAULT_BOX[2] / 12700.0) else 'right'))


def _para(text, **rpr):
    return dict(paras=[dict(pPr={}, runs=[dict(rPr=rpr, text=text)])], text=text)


def make_page(chart, title='', subtitle='', source='', slide=0, layout='slideLayout11.xml'):
    """page record for common.furniture(): title, subtitle and source text."""
    src = dict(_para(source, sz='900'), xfrm_emu=[381000, 6477000, 4000000, 230832]) if source else None
    return dict(slide=slide, layout=layout, title=_para(title) if title else None,
                subtitle=_para(subtitle) if subtitle else None, source=src, charts=[chart])


def render_new(chart, title='', subtitle='', source='', name='stacked_column_new', build=None):
    """build one slide with the chart on a fresh deck from the gallery master and save PROTO/gen/<name>.pptx."""
    import stacked_column as SC
    prs = C.new_deck()
    pg = make_page(chart, title, subtitle, source)
    if title:                       # one-line title like the gallery: a long title is set smaller (mosaic_furniture)
        import mosaic_furniture as MF
        sz = MF.title_size(title)
        if sz < MF.TITLE_PT:
            for para in pg['title'].get('paras') or []:
                for run in para.get('runs') or []:
                    run.setdefault('rPr', {})['sz'] = str(int(round(sz * 100)))
    sl = C.add_slide(prs, pg['layout'])
    C.furniture(sl, pg)
    (build or SC.build)(prs, C.Job(slide=sl, box_emu=C.chart_box(chart), chart=chart, page=pg))
    os.makedirs(C.GEN_PROTO, exist_ok=True)
    out = os.path.join(C.GEN_PROTO, name + '.pptx')
    prs.save(out)
    return out


# ---------------------------------------------------------------------------------------------- command line
def build_from_spec(spec):
    """spec (dict from JSON) -> chart record. spec['type'] = 'stacked_column' (default) | 'stacked_column_breakout'.
    stacked_column:  categories, series ({name: [values]}), fmt, options (any make_record keyword)
    stacked_column_breakout: stacks, breakout_from, fmt, options (any make_breakout keyword)"""
    opts = dict(spec.get('options') or {})
    if spec.get('type') == 'stacked_column_breakout':
        return make_breakout(spec['stacks'], spec['breakout_from'], spec.get('fmt', '0'), **opts)
    return make_record(spec['categories'], spec['series'], fmt=spec.get('fmt'), **opts)


def main(argv):
    import json, subprocess, glob
    if not argv or argv[0].startswith('-'):
        print('usage: python src/gen/stacked_column_new.py spec.json [deck_name] [--render]\n'
              'spec.json: {"type": "stacked_column" | "stacked_column_breakout", "title", "subtitle", "source", "fmt", "categories", "series" | '
              '"stacks", "breakout_from", "options": {...}}\nwrites PROTO/gen/<deck_name>.pptx (default stacked_column_new); --render also writes '
              'PROTO/gen/<deck_name>/slide001.png through the render lock')
        return 1
    try:
        spec = json.load(open(argv[0], encoding='utf-8'))
    except (OSError, ValueError) as e:
        print('error: cannot read spec %s: %s' % (argv[0], e))
        return 2
    name = next((a for a in argv[1:] if not a.startswith('-')), 'stacked_column_new')
    try:
        rec = build_from_spec(spec)
    except (ValueError, KeyError, TypeError, IndexError) as e:
        print('error: bad spec: %s: %s' % (type(e).__name__, e))
        return 2
    out = render_new(rec, spec.get('title', ''), spec.get('subtitle', ''), spec.get('source', ''), name=name)
    print('deck', out)
    if '--render' in argv:
        from render_lock import RenderLock
        d = os.path.join(C.GEN_PROTO, name)
        os.makedirs(d, exist_ok=True)
        for f in glob.glob(os.path.join(d, 'slide*.png')):
            os.remove(f)
        with RenderLock(owner=name, timeout=90):
            subprocess.run(['powershell', '-NoProfile', '-ExecutionPolicy', 'Bypass', '-File', os.path.join(C.W, 'scripts', 'render_pptx.ps1'),
                            '-Pptx', out, '-OutDir', d], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, timeout=100)
        print('png', sorted(glob.glob(os.path.join(d, 'slide*.png'))))
    return 0


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
