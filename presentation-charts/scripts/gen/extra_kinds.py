"""src/gen/extra_kinds.py - chart kinds added from a review of 118 consulting and bank decks.

Each kind is draw_<type>(job, spec): native shapes only, through the common primitives and the calibrated text box,
inside the chart box, in the gallery's colours (RAMPS) and Arial. spec = the user's plain data (see EXAMPLES).

Valuation (banker) family:
  football_field        ranges per method on one value axis, with reference lines (current price, offer)
  premiums_paid         columns of premiums per window, with a median line per group
  peer_multiples        sorted horizontal bars of a multiple, the target lit, median and mean lines
  sensitivity_table     a grid of values for two inputs, shaded by value, the base case boxed
  share_price_events    a price line with numbered event markers and a note per event
  multiple_over_time    a multiple line with its mean and +/- 1 standard deviation band
Columns: cagr_columns, growth_columns, era_columns, profile_columns, strip_columns.
Tables: heat_grid, bar_table. Maps: shaded_map, bubble_map (reference/countries-110m.json).
Bridges: cost_curve. Lines: range_band_line, indexed_line. Small multiples: small_multiples.
"""
import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import common as C          # noqa: E402

R = C.RAMPS
INK, GREY, MID, LIGHT, RULE = '000000', '77777A', '99999A', 'DDDDDD', 'BDBBBB'
MAIN, MAIN_D, MAIN_L, ACCENT = R['slate'][1], R['slate'][3], R['slate'][0], R['orange'][1]


def st(job, size=None, **kw):
    s = job.font()
    return s.but(size=size or s.size, **kw)


def pen(color=RULE, w=0.75, dash='solid'):
    return dict(color=color, width_pt=w, dash=dash)


def fmt(v, f=None):
    f = f or {}
    d = f.get('decimals', 1 if abs(v) < 100 else 0)
    s = '{:,.{d}f}'.format(v, d=d)
    return '%s%s%s' % (f.get('prefix', ''), s, f.get('suffix', ''))


def hgrid(job, plot, scale, ticks, s, f, side='left'):
    x, y, w, h = plot
    C.value_axis(job, plot, scale, [(t, fmt(t, f)) for t in ticks], s, side=side)
    for t in ticks:
        C.line(job, [(x, scale(t)), (x + w, scale(t))], pen(LIGHT, 0.5), 'grid')


def vgrid(job, plot, scale, ticks, s, f):
    x, y, w, h = plot
    for t in ticks:
        C.line(job, [(scale(t), y), (scale(t), y + h)], pen(LIGHT, 0.5), 'grid')
        C.text(job, fmt(t, f), scale(t), y + h + C.CAT_TOP_GAP, s, align='c', valign='top', key='axis')


# ------------------------------------------------------------------------------------------------- football field
def draw_football_field(job, spec):
    """rows: [{name, note?, low, high, group?}], lines: [{name, value, color?}], format."""
    rows, f = spec['rows'], spec.get('format', {})
    s, sb, ss = st(job), st(job, bold=True), st(job, size=job.font().size - 1, color=GREY)
    lo = min(r['low'] for r in rows); hi = max(r['high'] for r in rows)
    for l in spec.get('lines', []):
        lo, hi = min(lo, l['value']), max(hi, l['value'])
    pad = (hi - lo) * 0.08
    ticks = C.nice_ticks(max(0, lo - pad) if lo >= 0 else lo - pad, hi + pad, 6)
    gl = 22 if any(r.get('group') for r in rows) else 0
    namew = gl + max(C.text_width(r['name'], sb) for r in rows) + 12
    top = 26
    plot = (namew, top, job.w_pt - namew - 10, job.h_pt - top - 22)
    x, y, w, h = plot
    sc = C.Scale(ticks[0], ticks[-1], x, x + w)
    vgrid(job, plot, sc, ticks, ss, f)
    pitch = h / len(rows)
    bh = min(pitch * 0.55, 26)
    groups = []
    for i, r in enumerate(rows):
        cy = y + pitch * (i + 0.5)
        lines = [r['name']] + ([r['note']] if r.get('note') else [])
        C.text(job, r['name'], x - 10, cy - (5 if r.get('note') else 0), sb, align='r', valign='middle', key='name')
        if r.get('note'):
            C.text(job, r['note'], x - 10, cy + 7, ss, align='r', valign='middle', key='note')
        g = r.get('group')
        col = R['slate'][1 + (sorted(set(q.get('group') for q in rows), key=str).index(g) % 3)] if g else MAIN
        C.rect(job, (sc(r['low']), cy - bh / 2, sc(r['high']) - sc(r['low']), bh), col, 'bar')
        C.text(job, fmt(r['low'], f), sc(r['low']) - 4, cy, s, align='r', valign='middle', key='low')
        C.text(job, fmt(r['high'], f), sc(r['high']) + 4, cy, s, align='l', valign='middle', key='high')
        if g and (not groups or groups[-1][0] != g):
            groups.append([g, i, i])
        elif g:
            groups[-1][2] = i
    for g, a, b in groups:
        y0, y1 = y + pitch * a + 3, y + pitch * (b + 1) - 3
        C.line(job, [(gl, y0), (gl - 4, y0), (gl - 4, y1), (gl, y1)], pen(GREY, 0.75), 'brace')
        C.text(job, g, 8, (y0 + y1) / 2, ss, align='c', valign='middle', angle=-90, key='group')
    for k, l in enumerate(spec.get('lines', [])):
        col = l.get('color') or (ACCENT if k == 0 else R['coral'][2])
        lx = sc(l['value'])
        C.line(job, [(lx, y - 6), (lx, y + h)], pen(col, 1.5, 'dash'), 'ref')
        C.text(job, '%s: %s' % (l['name'], fmt(l['value'], f)), lx, y - 8 - 12 * k, st(job, bold=True, color=col),
               align='c', valign='baseline', key='ref')


# ------------------------------------------------------------------------------------------------- premiums paid
def draw_premiums_paid(job, spec):
    """windows: ['1 day', '1 week', '4 weeks'], groups: [{name, values:[...], median?}] -> columns per window per group,
    a dashed median line across each group's columns. format (suffix '%')."""
    win, groups, f = spec['windows'], spec['groups'], spec.get('format', {'suffix': '%', 'decimals': 0})
    s, sb, ss = st(job), st(job, bold=True), st(job, size=job.font().size - 1, color=GREY)
    vals = [v for g in groups for v in g['values']]
    ticks = C.nice_ticks(0, max(vals) * 1.15, 5)
    leg = [dict(name=w_, color=R['slate'][k % 4]) for k, w_ in enumerate(win)]
    lw, lh = C.legend_size(leg, s, 'row')
    plot = C.plot_area(job, [fmt(t, f) for t in ticks], s, bottom_rows=1)
    x, y, w, h = plot
    y += lh + 6; h -= lh + 6
    plot = (x, y, w, h)
    C.legend(job, x, 0, leg, s, direction='row')
    sc = C.Scale(ticks[0], ticks[-1], y + h, y)
    hgrid(job, plot, sc, ticks, ss, f)
    gw = w / len(groups)
    bw = gw * 0.7 / len(win)
    for gi, g in enumerate(groups):
        gx = x + gw * gi + gw * 0.15
        for k, v in enumerate(g['values']):
            bx = gx + bw * k
            C.rect(job, (bx + 1, sc(v), bw - 2, sc(0) - sc(v)), R['slate'][k % 4], 'col')
            C.text(job, fmt(v, f), bx + bw / 2, sc(v) - 3, s, align='c', valign='baseline', key='val')
        med = g.get('median')
        if med is not None:
            C.line(job, [(gx - 4, sc(med)), (gx + bw * len(win) + 4, sc(med))], pen(ACCENT, 1.5, 'dash'), 'median')
            top_v = max(g['values'])
            C.text(job, 'Median %s' % fmt(med, f), gx + bw * len(win) / 2, sc(top_v) - 18, st(job, color=ACCENT, bold=True),
                   align='c', valign='baseline', key='median')
        C.text_lines(job, C.wrap(g['name'], sb, gw - 8), gx + bw * len(win) / 2, y + h + C.CAT_TOP_GAP, sb, align='c',
                     valign='top', key='cat')
    C.line(job, [(x, y + h), (x + w, y + h)], pen(GREY, 0.75), 'base')


# ------------------------------------------------------------------------------------------------- peer multiples
def draw_peer_multiples(job, spec):
    """peers: [{name, value, target?}], sort: desc|asc|none, format (suffix 'x'), heading (bold line with a rule under it),
    stats (default true: median and mean lines), lines: [{name, value}] reference lines of your own (a hurdle, 1.0x).
    Sideways bars: thickness from chart_style (a share of the row, inside caps); reference labels sit above the plot,
    never on a bar."""
    peers, f = list(spec['peers']), spec.get('format', {'suffix': 'x', 'decimals': 1})
    if spec.get('sort', 'desc') != 'none':
        peers.sort(key=lambda p: p['value'], reverse=spec.get('sort', 'desc') == 'desc')
    s, sb, ss = st(job), st(job, bold=True), st(job, size=job.font().size - 1, color=GREY)
    vs = [p['value'] for p in peers if not p.get('target')]
    refs = []
    if spec.get('stats', True) and vs:
        srt = sorted(vs)
        med = srt[len(srt) // 2] if len(srt) % 2 else (srt[len(srt) // 2 - 1] + srt[len(srt) // 2]) / 2
        mean = sum(vs) / len(vs)
        refs += [('Median', med, MAIN_D), ('Mean', mean, GREY)]
    refs += [(l['name'], l['value'], l.get('color', MAIN_D)) for l in spec.get('lines', [])]
    namew = max(C.text_width(p['name'], sb if p.get('target') else s) for p in peers) + 12
    vmax = max([p['value'] for p in peers] + [r[1] for r in refs])
    top = 0
    if spec.get('heading'):
        hs = st(job, size=13, bold=True)
        C.text(job, spec['heading'], 0, 0, hs, align='l', valign='top', key='head')
        top = C.line_pitch(hs) + 6
        C.line(job, [(0, top), (job.w_pt, top)], pen('9A9A9A', 0.75), 'rule')
        top += 6
    valw = max(C.text_width(fmt(p['value'], f), sb) for p in peers) + 10
    lead = (14 * len(refs) + 20) if refs else 8          # room for the reference labels only
    plot = (namew, top + lead, job.w_pt - namew - valw, job.h_pt - top - lead - 6)
    x, y, w, h = plot
    sc = C.Scale(0, vmax * 1.05, x, x + w)
    pitch = h / len(peers)
    if C.CS.ACTIVE['scale']:
        bh = C.CS.bar_width(pitch, 'row')
        pitch = min(pitch, bh / 0.45)                # rows start just under the heading, any row count
        h = pitch * len(peers)
    else:
        bh = min(pitch * 0.66, 22)
    for i, p in enumerate(peers):
        cy = y + pitch * (i + 0.5)
        tgt = p.get('target')
        C.text(job, p['name'], x - 8, cy, sb if tgt else s, align='r', valign='middle', key='name')
        C.rect(job, (x, cy - bh / 2, sc(p['value']) - x, bh), ACCENT if tgt else MAIN, 'bar')
        C.text(job, fmt(p['value'], f), sc(p['value']) + 5, cy, sb if tgt else s, align='l', valign='middle', key='val')
    for k, (nm, v, col) in enumerate(refs):
        lx = sc(v)
        lab = '%s %s' % (nm, fmt(v, f)) if spec.get('stats', True) else nm
        # the label sits above the plot; the dashed line runs down behind the bars' gaps only
        C.text(job, lab, lx, y - 10 - 14 * k, st(job, bold=True, color=col), align='c', valign='baseline', key='ref')
        segs, y_ = [], y - 6
        for i in range(len(peers)):
            cy = y + pitch * (i + 0.5)
            if sc(peers[i]['value']) > lx:           # the bar crosses the line: the line stops at the bar
                segs.append((y_, cy - bh / 2 - 2))
                y_ = cy + bh / 2 + 2
        segs.append((y_, y + h))
        for a_, b_ in segs:
            if b_ > a_ + 1:
                C.line(job, [(lx, a_), (lx, b_)], pen(col, 1.25, 'dash'), 'ref')
    C.line(job, [(x, y), (x, y + h)], pen(GREY, 0.75), 'base')


# ------------------------------------------------------------------------------------------------- sensitivity table
def draw_sensitivity_table(job, spec):
    """row_label, rows: [values of input 1], col_label, cols: [values of input 2], values: [[...]] (rows x cols),
    base: [row index, col index], row_format, col_format, format."""
    rows, cols, V = spec['rows'], spec['cols'], spec['values']
    s, sb, ss = st(job), st(job, bold=True), st(job, size=job.font().size - 1, color=GREY)
    f, rf, cf = spec.get('format', {}), spec.get('row_format', {}), spec.get('col_format', {})
    flat = [v for r in V for v in r]
    lo, hi = min(flat), max(flat)
    lab_w = 90
    top = 40
    cw = (job.w_pt - lab_w - 20) / len(cols)
    rh = min((job.h_pt - top - 10) / len(rows), 52)
    x0, y0 = lab_w + 20, top
    C.text(job, spec.get('col_label', ''), x0 + cw * len(cols) / 2, 2, sb, align='c', valign='top', key='colhead')
    C.text(job, spec.get('row_label', ''), 6, y0 + rh * len(rows) / 2, sb, align='c', valign='middle', angle=-90,
           key='rowhead')
    ramp = R['slate']
    for j, c in enumerate(cols):
        C.text(job, fmt(c, cf), x0 + cw * (j + 0.5), top - 8, sb, align='c', valign='baseline', key='col')
    C.line(job, [(x0, top - 4), (x0 + cw * len(cols), top - 4)], pen(GREY, 0.75), 'rule')
    for i, r in enumerate(rows):
        cy = y0 + rh * (i + 0.5)
        C.text(job, fmt(r, rf), x0 - 8, cy, sb, align='r', valign='middle', key='row')
        for j, v in enumerate(V[i]):
            t = 0 if hi == lo else (v - lo) / (hi - lo)
            fill = ramp[min(4, int(t * 4.999))] if spec.get('shade', True) else 'FFFFFF'
            fill = {ramp[0]: 'F0F2F7', ramp[1]: 'D6DBE8', ramp[2]: 'A9B3CC', ramp[3]: '6E7A9C', ramp[4]: '4E5870'}[fill] \
                if spec.get('shade', True) else fill
            C.rect(job, (x0 + cw * j + 1, y0 + rh * i + 1, cw - 2, rh - 2), fill, 'cell')
            C.text(job, fmt(v, f), x0 + cw * (j + 0.5), cy, s.but(color=C.text_color(fill)), align='c', valign='middle',
                   key='val')
    b = spec.get('base')
    if b:
        bi, bj = b
        C.path(job, [dict(pts=[[x0 + cw * bj, y0 + rh * bi], [x0 + cw * (bj + 1), y0 + rh * bi],
                               [x0 + cw * (bj + 1), y0 + rh * (bi + 1)], [x0 + cw * bj, y0 + rh * (bi + 1)]],
                          closed=True)], None, pen(ACCENT, 2.25), 'base', kind='line')


# ------------------------------------------------------------------------------------------------- share price + events
def draw_share_price_events(job, spec):
    """dates: [labels], prices: [...], events: [{index, text}], lines: [{name, value}], format (prefix '$')."""
    P, D, f = spec['prices'], spec['dates'], spec.get('format', {'prefix': '$', 'decimals': 0})
    s, sb, ss = st(job), st(job, bold=True), st(job, size=job.font().size - 1, color=GREY)
    ev = spec.get('events', [])
    note_w = 170 if ev else 0
    lo, hi = min(P), max(P)
    for l in spec.get('lines', []):
        lo, hi = min(lo, l['value']), max(hi, l['value'])
    ticks = C.nice_ticks(lo - (hi - lo) * 0.05 if lo > 0 else lo, hi * 1.05, 5)
    if ticks[0] < 0 <= lo:
        ticks = [t for t in ticks if t >= 0]
    plot = C.plot_area(job, [fmt(t, f) for t in ticks], s, bottom_rows=1, right_pt=note_w)
    plot = (plot[0], plot[1], plot[2], plot[3] - 6)
    x, y, w, h = plot
    y += 14; h -= 14
    plot = (x, y, w, h)
    sy = C.Scale(ticks[0], ticks[-1], y + h, y)
    sx = C.Scale(0, len(P) - 1, x, x + w)
    hgrid(job, plot, sy, ticks, ss, f)
    C.line(job, [(sx(i), sy(v)) for i, v in enumerate(P)], pen(MAIN_D, 1.5), 'price')
    step = max(1, len(D) // 6)
    for i in range(0, len(D), step):
        C.text(job, D[i], sx(i), y + h + C.CAT_TOP_GAP + 6, ss, align='c', valign='top', key='date')
    for l in spec.get('lines', []):
        C.line(job, [(x, sy(l['value'])), (x + w, sy(l['value']))], pen(ACCENT, 1.25, 'dash'), 'ref')
        C.text(job, '%s %s' % (l['name'], fmt(l['value'], f)), x + 4, sy(l['value']) - 3, st(job, bold=True, color=ACCENT),
               align='l', valign='baseline', key='ref')
    r = 7.5
    for k, e in enumerate(ev, 1):
        px, py = sx(e['index']), sy(P[e['index']])
        cy = py - 16 if py - 16 > y + r else py + 16
        C.line(job, [(px, py), (px, cy)], pen(GREY, 0.75), 'lead')
        C.oval(job, (px - r, cy - r, 2 * r, 2 * r), ACCENT, 'event')
        C.text(job, str(k), px, cy, st(job, size=9, bold=True, color='FFFFFF'), align='c', valign='middle', key='event')
    ny = y
    nx = x + w + 16
    for k, e in enumerate(ev, 1):
        C.oval(job, (nx, ny, 2 * r, 2 * r), ACCENT, 'note')
        C.text(job, str(k), nx + r, ny + r, st(job, size=9, bold=True, color='FFFFFF'), align='c', valign='middle', key='note')
        lines = C.wrap(e['text'], ss.but(color=INK), note_w - 2 * r - 8)
        C.text_lines(job, lines, nx + 2 * r + 6, ny + r - C.line_pitch(ss) / 2 + 1, ss.but(color=INK), align='l',
                     valign='top', key='note')
        ny += max(2 * r, len(lines) * C.line_pitch(ss)) + 8


# ------------------------------------------------------------------------------------------------- multiple over time
def draw_multiple_over_time(job, spec):
    """dates, series: [{name, values}] (first = the subject), band: true -> mean and +/- 1 SD of the first series."""
    D, ser, f = spec['dates'], spec['series'], spec.get('format', {'suffix': 'x', 'decimals': 1})
    s, sb, ss = st(job), st(job, bold=True), st(job, size=job.font().size - 1, color=GREY)
    allv = [v for q in ser for v in q['values']]
    v0 = ser[0]['values']
    mean = sum(v0) / len(v0)
    sd = math.sqrt(sum((v - mean) ** 2 for v in v0) / len(v0))
    lo, hi = min(allv + [mean - sd]), max(allv + [mean + sd])
    ticks = C.nice_ticks(max(0, lo - (hi - lo) * 0.1), hi + (hi - lo) * 0.1, 5)
    leg = [dict(name=q['name'], color=[MAIN_D, R['cyan'][2], R['lime'][2], GREY][k % 4], marker='line',
                pen=pen([MAIN_D, R['cyan'][2], R['lime'][2], GREY][k % 4], 1.5)) for k, q in enumerate(ser)]
    plot = C.plot_area(job, [fmt(t, f) for t in ticks], s, bottom_rows=1, right_pt=78)
    plot = (plot[0], plot[1], plot[2], plot[3] - 6)
    x, y, w, h = plot
    _, lh = C.legend_size(leg, s, 'row')
    y += lh + 6; h -= lh + 6
    plot = (x, y, w, h)
    C.legend(job, x, 0, leg, s, marker='line', direction='row')
    sy = C.Scale(ticks[0], ticks[-1], y + h, y)
    sx = C.Scale(0, len(D) - 1, x, x + w)
    if spec.get('band', True):
        C.rect(job, (x, sy(mean + sd), w, sy(mean - sd) - sy(mean + sd)), 'E9ECF3', 'band', kind='fill')
    hgrid(job, plot, sy, ticks, ss, f)
    if spec.get('band', True):
        for nm, v, d in (('+1 SD', mean + sd, 'dot'), ('Mean', mean, 'dash'), ('-1 SD', mean - sd, 'dot')):
            C.line(job, [(x, sy(v)), (x + w, sy(v))], pen(MAIN_D if nm == 'Mean' else MID, 1.0, d), 'ref')
            C.text(job, '%s %s' % (nm, fmt(v, f)), x + w + 4, sy(v), st(job, size=9, bold=nm == 'Mean',
                   color=MAIN_D if nm == 'Mean' else GREY), align='l', valign='middle', key='ref')
    for k, q in enumerate(ser):
        C.line(job, [(sx(i), sy(v)) for i, v in enumerate(q['values'])], leg[k]['pen'], 'series')
    step = max(1, len(D) // 6)
    for i in range(0, len(D), step):
        C.text(job, D[i], sx(i), y + h + C.CAT_TOP_GAP + 6, ss, align='c', valign='top', key='date')
    last = v0[-1]
    C.text(job, 'Today %s' % fmt(last, f), sx(len(v0) - 1), sy(last) - 6, st(job, bold=True, color=MAIN_D), align='r',
           valign='baseline', key='today')


# ================================================================================================= columns family
def _col_frame(job, spec, vals, f, legend_items=None, top_extra=0, bottom_extra=0):
    s, ss = st(job), st(job, size=job.font().size - 1, color=GREY)
    ticks = C.nice_ticks(0, max(vals) * 1.12, 5)
    plot = C.plot_area(job, None, s, bottom_rows=1)
    x, y, w, h = plot
    x = 6; w = job.w_pt - 12
    if legend_items:
        C.legend(job, x, 0, legend_items, s, direction='row')
        y += 18; h -= 18
    y += top_extra; h -= top_extra + bottom_extra
    sc = C.Scale(0, ticks[-1], y + h, y)
    return (x, y, w, h), sc


def _bar_slots(x, w, n, gap=0.36):
    if C.CS.ACTIVE['scale']:                      # every chart form: bar widths from chart_style.bar_width
        xs, bw, _ = C.CS.slots(x, w, n, share=min(max(1 - gap, 0.5), 0.72))
        return xs, bw
    pitch = w / n
    bw = pitch * (1 - gap)
    return [x + pitch * i + (pitch - bw) / 2 for i in range(n)], bw


def draw_cagr_columns(job, spec):
    """categories, values, split (index where the forecast starts, optional), format. A CAGR arrow over each period."""
    cats, V, f = spec['categories'], spec['values'], spec.get('format', {})
    s, sb = st(job), st(job, bold=True)
    sp = spec.get('split')
    (x, y, w, h), sc = _col_frame(job, spec, V, f, top_extra=40)
    xs, bw = _bar_slots(x, w, len(V))
    for i, v in enumerate(V):
        col = MAIN if sp is None or i < sp else MAIN_L
        C.rect(job, (xs[i], sc(v), bw, sc(0) - sc(v)), col, 'col')
        C.text(job, fmt(v, f), xs[i] + bw / 2, sc(v) - 3, sb, align='c', valign='baseline', key='val')
        C.text(job, str(cats[i]), xs[i] + bw / 2, y + h + C.CAT_TOP_GAP, s, align='c', valign='top', key='cat')
    C.line(job, [(x, y + h), (x + w, y + h)], pen(GREY, 0.75), 'base')
    periods = [(0, len(V) - 1)] if sp is None else [(0, sp - 1), (sp - 1, len(V) - 1)]
    for k, (a, b) in enumerate(periods):
        if b <= a:
            continue
        yrs = spec.get('years_per_step', 1) * (b - a)
        cagr = ((V[b] / V[a]) ** (1.0 / yrs) - 1) * 100
        top = min(sc(V[i]) for i in range(a, b + 1)) - 22 - 12 * k
        xa, xb = xs[a] + bw / 2, xs[b] + bw / 2
        C.line(job, [(xa, sc(V[a]) - 16), (xa, top), (xb - 4, top)], pen(GREY, 1.0), 'cagr')
        C.path(job, [dict(pts=[[xb - 5, top - 3.5], [xb + 1, top], [xb - 5, top + 3.5]], closed=True)], GREY, None, 'cagr')
        lab = 'CAGR %+.0f%%' % cagr
        lw = C.text_width(lab, sb) + 14
        mx = (xa + xb) / 2
        C.rect(job, (mx - lw / 2, top - 9, lw, 18), 'FFFFFF', 'cagr', kind='fill')
        C.path(job, [dict(pts=[[mx - lw / 2, top - 9], [mx + lw / 2, top - 9], [mx + lw / 2, top + 9], [mx - lw / 2, top + 9]],
                          closed=True)], None, pen(MAIN_D if k == 0 else ACCENT, 1.0), 'cagr', kind='line')
        C.text(job, lab, mx, top, sb.but(color=MAIN_D if k == 0 else ACCENT), align='c', valign='middle', key='cagr')


def draw_growth_columns(job, spec):
    """categories, values, format: columns with the % change from each column to the next in a tag between them."""
    cats, V, f = spec['categories'], spec['values'], spec.get('format', {})
    s, sb = st(job), st(job, bold=True)
    (x, y, w, h), sc = _col_frame(job, spec, V, f, top_extra=28)
    xs, bw = _bar_slots(x, w, len(V), 0.45)
    for i, v in enumerate(V):
        C.rect(job, (xs[i], sc(v), bw, sc(0) - sc(v)), MAIN, 'col')
        C.text(job, fmt(v, f), xs[i] + bw / 2, sc(v) - 3, sb, align='c', valign='baseline', key='val')
        C.text(job, str(cats[i]), xs[i] + bw / 2, y + h + C.CAT_TOP_GAP, s, align='c', valign='top', key='cat')
        if i:
            g = (v / V[i - 1] - 1) * 100
            mx = (xs[i - 1] + bw + xs[i]) / 2
            ty = min(sc(v), sc(V[i - 1])) - 22
            col = R['mint'][3] if g >= 0 else R['coral'][2]
            lab = '%+.0f%%' % g
            lw = C.text_width(lab, sb) + 10
            C.rect(job, (mx - lw / 2, ty - 8, lw, 16), col, 'growth', kind='fill')
            C.text(job, lab, mx, ty, sb.but(color='FFFFFF'), align='c', valign='middle', key='growth')
    C.line(job, [(x, y + h), (x + w, y + h)], pen(GREY, 0.75), 'base')


def draw_era_columns(job, spec):
    """eras: [{name, from, to}] (index ranges), categories, values, lit: [indexes], format. Columns grouped in named eras."""
    cats, V, f, eras = spec['categories'], spec['values'], spec.get('format', {}), spec['eras']
    s, sb, ss = st(job), st(job, bold=True), st(job, size=job.font().size - 1, color=GREY)
    (x, y, w, h), sc = _col_frame(job, spec, V, f, top_extra=46)
    xs, bw = _bar_slots(x, w, len(V), 0.3)
    pitch = w / len(V)
    lit = set(spec.get('lit', []))
    for i, v in enumerate(V):
        C.rect(job, (xs[i], sc(v), bw, sc(0) - sc(v)), ACCENT if i in lit else MAIN, 'col')
        C.text(job, fmt(v, f), xs[i] + bw / 2, sc(v) - 3, s, align='c', valign='baseline', key='val')
        C.text(job, str(cats[i]), xs[i] + bw / 2, y + h + C.CAT_TOP_GAP, ss, align='c', valign='top', key='cat')
    for k, e in enumerate(eras):
        x0, x1 = x + pitch * e['from'], x + pitch * (e['to'] + 1)
        if k:
            C.line(job, [(x0, y - 40), (x0, y + h)], pen(RULE, 0.75, 'dash'), 'era')
        C.text_lines(job, C.wrap(e['name'].upper(), sb.but(color=R['coral'][2]), x1 - x0 - 6), (x0 + x1) / 2, y - 40, sb.but(
            color=R['coral'][2]), align='c', valign='top', key='era')
    C.line(job, [(x, y + h), (x + w, y + h)], pen(GREY, 0.75), 'base')


def draw_profile_columns(job, spec):
    """categories, segments: [names], values: [[shares per segment] per category] (100% each), rings: {label, values},
    lit: index. 100% columns with a row of ringed numbers under them."""
    cats, segs, V, f = spec['categories'], spec['segments'], spec['values'], spec.get('format', {'suffix': '%', 'decimals': 0})
    s, sb, ss = st(job), st(job, bold=True), st(job, size=job.font().size - 1, color=GREY)
    rings = spec.get('rings')
    labw = 110
    x, y, w, h = labw, 22, job.w_pt - labw - 6, job.h_pt - 22 - (78 if rings else 24)
    xs, bw = _bar_slots(x, w, len(cats), 0.42)
    lit = spec.get('lit')
    cols = [R['slate'][3], R['slate'][1], R['slate'][0], 'CAC8C8']
    for i, c in enumerate(cats):
        tot = sum(V[i]) or 1
        cy = y + h
        for k, v in enumerate(V[i]):
            hh = h * v / tot
            fill = (R['orange'][k + 1] if k < 3 else R['orange'][0]) if i == lit else cols[k % 4]
            C.rect(job, (xs[i], cy - hh, bw, hh), fill, 'seg')
            C.text(job, fmt(v, f), xs[i] + bw / 2, cy - hh / 2, s.but(color=C.text_color(fill)), align='c', valign='middle',
                   key='val')
            cy -= hh
        C.text(job, str(c), xs[i] + bw / 2, y - 6, sb.but(color=ACCENT if i == lit else INK), align='c', valign='baseline',
               key='cat')
    tot0 = sum(V[0]) or 1
    cy = y + h
    for k, sname in enumerate(segs):
        hh = h * V[0][k] / tot0
        C.text(job, sname, x - 10, cy - hh / 2, sb, align='r', valign='middle', key='seg')
        cy -= hh
    if rings:
        ry = y + h + 40
        C.text_lines(job, C.wrap(rings['label'], ss.but(color=INK), labw - 14), x - 10, ry, ss.but(color=INK), align='r',
                     valign='middle', key='ringlab')
        rr = 17
        for i, v in enumerate(rings['values']):
            cx = xs[i] + bw / 2
            col = ACCENT if i == lit else MAIN_D
            C.oval(job, (cx - rr, ry - rr, 2 * rr, 2 * rr), 'FFFFFF', 'ring', pen=pen(col, 1.5))
            C.text(job, fmt(v, rings.get('format', f)), cx, ry, sb.but(color=col), align='c', valign='middle', key='ring')


def draw_strip_columns(job, spec):
    """categories, values, strips: [{label, values, fill?}], format. Columns over a strip table of numbers per column."""
    cats, V, f, strips = spec['categories'], spec['values'], spec.get('format', {}), spec.get('strips', [])
    s, sb, ss = st(job), st(job, bold=True), st(job, size=job.font().size - 1, color=GREY)
    labw = 96
    sh = 22
    x, y, w = labw, 18, job.w_pt - labw - 4
    h = job.h_pt - y - 24 - sh * len(strips)
    sc = C.Scale(0, max(V) * 1.1, y + h, y)
    xs, bw = _bar_slots(x, w, len(V), 0.3)
    pitch = w / len(V)
    lit = set(spec.get('lit', []))
    for i, v in enumerate(V):
        C.rect(job, (xs[i], sc(v), bw, sc(0) - sc(v)), MAIN_D if i in lit else MAIN, 'col')
        C.text(job, fmt(v, f), xs[i] + bw / 2, sc(v) - 3, sb, align='c', valign='baseline', key='val')
    sy = y + h
    for k, row in enumerate(strips):
        fill = row.get('fill') or [MAIN_L, 'E9ECF3'][k % 2]
        C.rect(job, (x, sy, w, sh), fill, 'strip', kind='fill')
        C.text(job, row['label'], x - 8, sy + sh / 2, sb, align='r', valign='middle', key='striplab')
        for i, v in enumerate(row['values']):
            C.text(job, fmt(v, row.get('format', {})) if isinstance(v, (int, float)) else str(v), x + pitch * (i + 0.5),
                   sy + sh / 2, s.but(color=C.text_color(fill)), align='c', valign='middle', key='strip')
            if i:
                C.line(job, [(x + pitch * i, sy), (x + pitch * i, sy + sh)], pen('FFFFFF', 1.0), 'strip')
        sy += sh
    for i, c in enumerate(cats):
        C.text(job, str(c), x + pitch * (i + 0.5), sy + C.CAT_TOP_GAP, s, align='c', valign='top', key='cat')


# ================================================================================================= tables and grids
def draw_heat_grid(job, spec):
    """rows, cols, values [[...]], groups: [{name, from, to}] (row ranges, optional), scale: 'sequential'|'diverging',
    format, low_label/high_label. Coloured cells with numbers, a colour key."""
    rows, cols, V, f = spec['rows'], spec['cols'], spec['values'], spec.get('format', {})
    s, sb, ss = st(job, size=9), st(job, size=9, bold=True), st(job, size=8, color=GREY)
    flat = [v for r in V for v in r if v is not None]
    lo, hi = min(flat), max(flat)
    div = spec.get('scale') == 'diverging'
    seq = ['F3F6E9', 'D9EBB3', 'A9CF41', '7C9930', '586B22']
    dv = [R['coral'][2], R['coral'][0], 'F2F2F2', R['lime'][0], R['lime'][2]]
    pal = dv if div else seq
    groups = spec.get('groups', [])
    gw = 26 if groups else 0
    rlw = gw + max(C.text_width(r, s) for r in rows) + 10
    top = 34
    cw = (job.w_pt - rlw) / len(cols)
    rh = min((job.h_pt - top - 26) / len(rows), 36)
    for j, c in enumerate(cols):
        C.text_lines(job, C.wrap(c, sb, cw - 4)[-2:], rlw + cw * (j + 0.5), top - 4, sb, align='c', valign='bottom', key='col')
    for i, r in enumerate(rows):
        cy = top + rh * (i + 0.5)
        C.text(job, r, rlw - 6, cy, s, align='r', valign='middle', key='row')
        for j, v in enumerate(V[i]):
            if v is None:
                continue
            t = 0.5 if hi == lo else (v - lo) / (hi - lo)
            fill = pal[min(4, int(t * 4.999))]
            C.rect(job, (rlw + cw * j + 0.75, top + rh * i + 0.75, cw - 1.5, rh - 1.5), fill, 'cell')
            C.text(job, fmt(v, f), rlw + cw * (j + 0.5), cy, s.but(color=C.text_color(fill)), align='c', valign='middle',
                   key='val')
    for g in groups:
        y0, y1 = top + rh * g['from'] + 2, top + rh * (g['to'] + 1) - 2
        C.rect(job, (gw - 10, y0, 3, y1 - y0), MAIN_D, 'group', kind='fill')
        C.text(job, g['name'], 7, (y0 + y1) / 2, sb.but(color=MAIN_D), align='c', valign='middle', angle=-90, key='group')
    ky = top + rh * len(rows) + 10
    kx = job.w_pt - 5 * 28 - 4
    C.text(job, spec.get('low_label', 'Low'), kx - 6, ky + 5, ss, align='r', valign='middle', key='key')
    for k, c in enumerate(pal):
        C.rect(job, (kx + 28 * k, ky, 27, 10), c, 'key', kind='fill')
    C.text(job, spec.get('high_label', 'High'), kx + 28 * 5 + 2, ky + 5, ss, align='l', valign='middle', key='key')


def draw_bar_table(job, spec):
    """columns: [{name, kind: text|number|bar, format?}], rows: [[cell per column]], lit: row index. A table where the
    bar columns draw an in-cell bar scaled to that column's largest value."""
    cols, rows, = spec['columns'], spec['rows']
    s, sb, ss = st(job), st(job, bold=True), st(job, size=job.font().size - 1, color=GREY)
    lit = spec.get('lit')
    weights = [2.4 if c.get('kind', 'text') == 'text' else (2.2 if c['kind'] == 'bar' else 1.0) for c in cols]
    tw = sum(weights)
    W_ = job.w_pt - 4
    xs = [2]
    for wt in weights:
        xs.append(xs[-1] + W_ * wt / tw)
    top = 30
    rh = min((job.h_pt - top - 6) / len(rows), 46)
    for j, c in enumerate(cols):
        al = 'l' if c.get('kind', 'text') in ('text', 'bar') else 'r'
        tx = xs[j] + 4 if al == 'l' else xs[j + 1] - 6
        C.text_lines(job, C.wrap(c['name'], sb, xs[j + 1] - xs[j] - 8)[-2:], tx, top - 6, sb, align=al, valign='bottom',
                     key='head')
    C.line(job, [(2, top - 2), (2 + W_, top - 2)], pen(MAIN_D, 1.25), 'rule')
    mx = {j: max(abs(r[j]) for r in rows) for j, c in enumerate(cols) if c.get('kind') == 'bar'}
    for i, r in enumerate(rows):
        y0 = top + rh * i
        cy = y0 + rh / 2
        if i == lit:
            C.rect(job, (2, y0, W_, rh), 'FFF1E6', 'lit', kind='fill')
        for j, c in enumerate(cols):
            v, kd = r[j], c.get('kind', 'text')
            sty = sb if (i == lit or j == 0) else s
            if kd == 'text':
                C.text(job, str(v), xs[j] + 4, cy, sty, align='l', valign='middle', key='cell')
            elif kd == 'number':
                C.text(job, fmt(v, c.get('format')), xs[j + 1] - 6, cy, sty, align='r', valign='middle', key='cell')
            else:
                lab = fmt(v, c.get('format'))
                room = xs[j + 1] - xs[j] - C.text_width(lab, sb) - 14
                bwid = max(1, room * abs(v) / (mx[j] or 1))
                C.rect(job, (xs[j] + 4, cy - rh * 0.28, bwid, rh * 0.56), ACCENT if i == lit else MAIN, 'bar')
                C.text(job, lab, xs[j] + 8 + bwid, cy, sty, align='l', valign='middle', key='cell')
        C.line(job, [(2, y0 + rh), (2 + W_, y0 + rh)], pen(LIGHT, 0.5), 'row')


# ================================================================================================= maps
_MAP = {}


def _world():
    if not _MAP:
        import json as _j
        p = os.path.join(C.W, 'reference', 'countries-110m.json')
        if not os.path.isfile(p):
            p = os.path.join(os.path.dirname(C.SRC_DIR), 'reference', 'countries-110m.json')
        d = _j.load(open(p, encoding='utf-8'))
        sx, sy = d['transform']['scale']; tx, ty = d['transform']['translate']
        arcs = []
        for a in d['arcs']:
            x = y = 0; pts = []
            for dx, dy in a:
                x += dx; y += dy
                pts.append((x * sx + tx, y * sy + ty))
            arcs.append(pts)

        def ring(idx):
            out = []
            for k in idx:
                seg = arcs[k] if k >= 0 else arcs[~k][::-1]
                out.extend(seg if not out else seg[1:])
            return out
        for g in d['objects']['countries']['geometries']:
            polys = g['arcs'] if g['type'] == 'MultiPolygon' else [g['arcs']]
            _MAP[g['properties']['name']] = [[ring(r) for r in poly] for poly in polys]
    return _MAP


ALIAS = {'USA': 'United States of America', 'US': 'United States of America', 'United States': 'United States of America',
         'UK': 'United Kingdom', 'UAE': 'United Arab Emirates', 'Congo (DRC)': 'Dem. Rep. Congo', 'Czech Republic': 'Czechia',
         'South Korea': 'South Korea', 'Korea': 'South Korea'}


def _proj(job, box, lon0=-170, lon1=190, lat0=-56, lat1=78):
    x, y, w, h = box
    k = min(w / (lon1 - lon0), h / (lat1 - lat0))
    ox = x + (w - k * (lon1 - lon0)) / 2
    oy = y + (h - k * (lat1 - lat0)) / 2
    return lambda lon, lat: (ox + (lon - lon0) * k, oy + (lat1 - lat) * k)


def _clip(pts, box):
    """Sutherland-Hodgman: the part of a polygon inside box (x, y, w, h)."""
    x0, y0, w, h = box
    x1, y1 = x0 + w, y0 + h
    edges = [(lambda p: p[0] >= x0, lambda a, b: (x0, a[1] + (b[1] - a[1]) * (x0 - a[0]) / (b[0] - a[0]))),
             (lambda p: p[0] <= x1, lambda a, b: (x1, a[1] + (b[1] - a[1]) * (x1 - a[0]) / (b[0] - a[0]))),
             (lambda p: p[1] >= y0, lambda a, b: (a[0] + (b[0] - a[0]) * (y0 - a[1]) / (b[1] - a[1]), y0)),
             (lambda p: p[1] <= y1, lambda a, b: (a[0] + (b[0] - a[0]) * (y1 - a[1]) / (b[1] - a[1]), y1))]
    out = list(pts)
    for inside, cut in edges:
        if not out:
            break
        src, out = out, []
        for i, cur in enumerate(src):
            prev = src[i - 1]
            if inside(cur):
                if not inside(prev):
                    out.append(cut(prev, cur))
                out.append(cur)
            elif inside(prev):
                out.append(cut(prev, cur))
    return out


def _draw_world(job, P, fills, default='E6E6E6', clip=None):
    W_ = _world()
    for name, polys in W_.items():
        if name == 'Antarctica':
            continue
        sub = []
        for poly in polys:
            for r in poly:
                lons = [lo for lo, la in r]
                wrap = max(lons) - min(lons) > 180          # a ring that crosses the date line (Russia, Fiji)
                pts = [P(lo + 360 if (wrap and lo < 0) else lo, la) for lo, la in r if la > -57]
                if clip:
                    pts = _clip(pts, clip)
                if len(pts) > 2:
                    sub.append(dict(pts=[list(p) for p in pts], closed=True))
        if sub:
            C.path(job, sub, fills.get(name, default), pen('FFFFFF', 0.4), 'country')


def _centroid(name):
    polys = _world().get(ALIAS.get(name, name))
    if not polys:
        return None
    big = max((p[0] for p in polys), key=len)
    return sum(p[0] for p in big) / len(big), sum(p[1] for p in big) / len(big)


def draw_shaded_map(job, spec):
    """values: {country: number}, bins: [edges] (optional), format, legend_title. Countries shaded by value."""
    vals = {ALIAS.get(k, k): v for k, v in spec['values'].items()}
    f = spec.get('format', {})
    s, ss = st(job, size=9), st(job, size=8, color=GREY)
    pal = R['slate'][:4][::-1][::-1]
    pal = ['C9D0E2', R['slate'][0], R['slate'][1], R['slate'][3]]
    vs = sorted(vals.values())
    bins = spec.get('bins') or [vs[int(len(vs) * q)] for q in (0.25, 0.5, 0.75)]
    fill = lambda v: pal[sum(v >= b for b in bins)]
    box = (0, 0, job.w_pt - 120, job.h_pt)
    P = _proj(job, box)
    _draw_world(job, P, {k: fill(v) for k, v in vals.items()})
    kx, ky = job.w_pt - 112, job.h_pt * 0.35
    C.text(job, spec.get('legend_title', ''), kx, ky - 14, st(job, size=9, bold=True), align='l', valign='baseline',
           key='key')
    edges = [vs[0]] + list(bins) + [vs[-1]]
    for k, c in enumerate(pal):
        C.rect(job, (kx, ky + 16 * k, 12, 12), c, 'key', kind='fill')
        C.text(job, '%s to %s' % (fmt(edges[k], f), fmt(edges[k + 1], f)), kx + 18, ky + 16 * k + 6, s, align='l',
               valign='middle', key='key')
    for lab in spec.get('labels', []):
        c = _centroid(lab)
        if c:
            px, py = P(*c)
            v = vals.get(ALIAS.get(lab, lab))
            C.text(job, '%s %s' % (lab, fmt(v, f)) if v is not None else lab, px, py, st(job, size=8, bold=True,
                   color=C.text_color(fill(v)) if v is not None else INK), align='c', valign='middle', key='label')


def draw_bubble_map(job, spec):
    """points: [{name, value, lon?, lat?}] (country centroid when no lon/lat), format. Bubbles sized by value on a grey map."""
    f = spec.get('format', {})
    s, sb = st(job, size=9), st(job, size=9, bold=True)
    box = (0, 0, job.w_pt, job.h_pt)
    P = _proj(job, box)
    _draw_world(job, P, {}, default='E3E5EA')
    pts = spec['points']
    vmax = max(p['value'] for p in pts)
    rmax = spec.get('max_radius', 34)
    placed = []
    for p in sorted(pts, key=lambda q: -q['value']):
        ll = (p['lon'], p['lat']) if 'lon' in p else _centroid(p['name'])
        if not ll:
            continue
        cx, cy = P(*ll)
        r = rmax * math.sqrt(p['value'] / vmax)
        C.oval(job, (cx - r, cy - r, 2 * r, 2 * r), ACCENT if p.get('lit') else MAIN, 'bubble', pen=pen('FFFFFF', 1.0))
        placed.append((p, cx, cy, r))
    for p, cx, cy, r in placed:                       # labels after every bubble, so no bubble covers a label
        inside = r > 18
        C.text(job, fmt(p['value'], f), cx, cy + (0 if inside else -r - 8), sb.but(color='FFFFFF' if inside else INK),
               align='c', valign='middle', key='val')
        C.text(job, p['name'], cx, cy + r + 7, s, align='c', valign='middle', key='name')


# ================================================================================================= cost curve
def draw_cost_curve(job, spec):
    """items: [{name, volume, cost}], sort by cost, x = cumulative volume, threshold: {name, value}, x_label, format."""
    items = sorted(spec['items'], key=lambda i: i['cost'])
    f, xf = spec.get('format', {}), spec.get('x_format', {})
    s, ss = st(job, size=9), st(job, size=8, color=GREY)
    tot = sum(i['volume'] for i in items)
    vals = [i['cost'] for i in items] + ([spec['threshold']['value']] if spec.get('threshold') else [])
    lo, hi = min(0, min(vals)), max(vals)
    ticks = C.nice_ticks(lo, hi * 1.1, 6)
    plot = C.plot_area(job, [fmt(t, f) for t in ticks], s, bottom_rows=1, top_rows=0)
    x, y, w, h = plot
    y += 40; h -= 52
    sy = C.Scale(ticks[0], ticks[-1], y + h, y)
    sx = C.Scale(0, tot, x, x + w)
    hgrid(job, (x, y, w, h), sy, ticks, ss, f)
    thr = spec.get('threshold')
    cum = 0
    for k, it in enumerate(items):
        x0, x1 = sx(cum), sx(cum + it['volume'])
        under = thr is not None and it['cost'] <= thr['value']
        col = MAIN if under else R['slate'][0]
        top, bot = sy(max(it['cost'], 0)), sy(min(it['cost'], 0))
        C.rect(job, (x0 + 0.4, top, x1 - x0 - 0.8, bot - top), col, 'bar')
        if x1 - x0 > 22:
            C.text(job, it['name'], (x0 + x1) / 2, (y - 6) if k % 2 == 0 else (y - 20), ss.but(color=INK), align='c',
                   valign='baseline', key='name')
            C.line(job, [((x0 + x1) / 2, y - 3 - (0 if k % 2 == 0 else 14)), ((x0 + x1) / 2, top - 2)], pen(LIGHT, 0.5), 'lead')
        cum += it['volume']
    C.line(job, [(x, sy(0)), (x + w, sy(0))], pen(GREY, 0.75), 'zero')
    for t in [t for t in C.nice_ticks(0, tot, 6) if t <= tot]:
        C.text(job, fmt(t, xf), sx(t), y + h + C.CAT_TOP_GAP, ss, align='c', valign='top', key='x')
    C.text(job, spec.get('x_label', ''), x + w, y + h + C.CAT_TOP_GAP + 13, ss, align='r', valign='top', key='xlab')
    if thr:
        C.line(job, [(x, sy(thr['value'])), (x + w, sy(thr['value']))], pen(ACCENT, 1.5, 'dash'), 'thr')
        C.text(job, '%s %s' % (thr['name'], fmt(thr['value'], f)), x + 4, sy(thr['value']) - 4, st(job, size=9, bold=True,
               color=ACCENT), align='l', valign='baseline', key='thr')


# ================================================================================================= lines
def draw_range_band_line(job, spec):
    """dates, actual: [values, None for future], low, mid, high: [None for past, values for forecast], format.
    The history as a solid line, the forecast as a dashed middle with a shaded low-high band, a 'today' divider."""
    D, f = spec['dates'], spec.get('format', {})
    s, ss = st(job), st(job, size=job.font().size - 1, color=GREY)
    A_, L, M, H = spec['actual'], spec['low'], spec['mid'], spec['high']
    allv = [v for q in (A_, L, M, H) for v in q if v is not None]
    ticks = C.nice_ticks(0 if min(allv) >= 0 else min(allv), max(allv) * 1.08, 5)
    plot = C.plot_area(job, [fmt(t, f) for t in ticks], s, bottom_rows=1, right_pt=70)
    x, y, w, h = plot
    y += 16; h -= 22
    sy = C.Scale(ticks[0], ticks[-1], y + h, y)
    sx = C.Scale(0, len(D) - 1, x, x + w)
    fi = [i for i, v in enumerate(H) if v is not None]
    if fi:
        top = [(sx(i), sy(H[i])) for i in fi]
        bot = [(sx(i), sy(L[i])) for i in fi][::-1]
        C.path(job, [dict(pts=[list(p) for p in top + bot], closed=True)], 'DDE2EE', None, 'band')
    hgrid(job, (x, y, w, h), sy, ticks, ss, f)
    ai = [i for i, v in enumerate(A_) if v is not None]
    C.line(job, [(sx(i), sy(A_[i])) for i in ai], pen(MAIN_D, 2.0), 'actual')
    if fi:
        C.line(job, [(sx(i), sy(M[i])) for i in fi], pen(MAIN_D, 1.75, 'dash'), 'mid')
        t0 = sx(fi[0])
        C.line(job, [(t0, y - 10), (t0, y + h)], pen(GREY, 0.75, 'dot'), 'today')
        C.text(job, spec.get('split_label', 'Forecast'), t0 + 4, y - 6, ss, align='l', valign='baseline', key='today')
        C.text(job, spec.get('past_label', 'Actual'), t0 - 4, y - 6, ss, align='r', valign='baseline', key='today')
        for nm, q in (('High', H), ('Base', M), ('Low', L)):
            C.text(job, '%s %s' % (nm, fmt(q[-1], f)), x + w + 6, sy(q[-1]), st(job, size=9, bold=nm == 'Base',
                   color=MAIN_D if nm == 'Base' else GREY), align='l', valign='middle', key='end')
    step = max(1, len(D) // 8)
    for i in range(0, len(D), step):
        C.text(job, str(D[i]), sx(i), y + h + C.CAT_TOP_GAP + 6, ss, align='c', valign='top', key='date')


def draw_indexed_line(job, spec):
    """dates, series: [{name, values}] (raw), base index 0: each series rebased to 100, labels at the line ends."""
    D, ser = spec['dates'], spec['series']
    s, sb, ss = st(job), st(job, bold=True), st(job, size=job.font().size - 1, color=GREY)
    reb = [[100.0 * v / q['values'][0] for v in q['values']] for q in ser]
    allv = [v for r in reb for v in r]
    ticks = C.nice_ticks(min(allv) * 0.95, max(allv) * 1.05, 5)
    plot = C.plot_area(job, [fmt(t, {'decimals': 0}) for t in ticks], s, bottom_rows=1, right_pt=110)
    x, y, w, h = plot
    y += 14; h -= 20
    sy = C.Scale(ticks[0], ticks[-1], y + h, y)
    sx = C.Scale(0, len(D) - 1, x, x + w)
    hgrid(job, (x, y, w, h), sy, ticks, ss, {'decimals': 0})
    C.line(job, [(x, sy(100)), (x + w, sy(100))], pen(GREY, 1.0), 'base')
    cols = [ACCENT, MAIN_D, R['cyan'][2], R['lime'][2], GREY, R['coral'][2]]
    ends = sorted([(sy(r[-1]), k) for k, r in enumerate(reb)])
    placed = []
    for yy, k in ends:
        yy = max(yy, placed[-1] + 13) if placed else yy
        placed.append(yy)
        r = reb[k]
        C.line(job, [(sx(i), sy(v)) for i, v in enumerate(r)], pen(cols[k % 6], 2.0 if k == 0 else 1.5), 'series')
        C.text(job, '%s %+.0f%%' % (ser[k]['name'], r[-1] - 100), x + w + 6, yy, (sb if k == 0 else s).but(color=cols[k % 6]),
               align='l', valign='middle', key='end')
    C.text(job, 'Indexed, %s = 100' % D[0], x, y - 8, ss, align='l', valign='baseline', key='note')
    step = max(1, len(D) // 8)
    for i in range(0, len(D), step):
        C.text(job, str(D[i]), sx(i), y + h + C.CAT_TOP_GAP + 6, ss, align='c', valign='top', key='date')


def draw_small_multiples(job, spec):
    """panels: [{name, values}], categories, kind: line|column, same_scale: true, format. One small chart per panel."""
    P_, cats, f = spec['panels'], spec['categories'], spec.get('format', {})
    s, sb, ss = st(job, size=9), st(job, size=9, bold=True), st(job, size=8, color=GREY)
    n = len(P_)
    ncol = spec.get('columns') or (n if n <= 4 else math.ceil(n / 2))
    nrow = math.ceil(n / ncol)
    gx, gy = 18, 26
    pw = (job.w_pt - gx * (ncol - 1)) / ncol
    ph = (job.h_pt - gy * (nrow - 1)) / nrow
    vmax = max(v for p in P_ for v in p['values'])
    for k, p in enumerate(P_):
        px, py = (k % ncol) * (pw + gx), (k // ncol) * (ph + gy)
        C.text(job, p['name'], px, py + 2, sb, align='l', valign='top', key='panel')
        last = p['values'][-1]
        g = (last / p['values'][0] - 1) * 100 if p['values'][0] else 0
        C.text(job, '%s  %+.0f%%' % (fmt(last, f), g), px + pw, py + 2, sb.but(color=MAIN_D), align='r', valign='top', key='panel')
        top, bot = py + 22, py + ph - 14
        top_v = vmax if spec.get('same_scale', True) else max(p['values'])
        sy = C.Scale(0, top_v * 1.1, bot, top)
        nn = len(p['values'])
        if spec.get('kind', 'column') == 'column':
            xs, bw = _bar_slots(px, pw, nn, 0.3)
            for i, v in enumerate(p['values']):
                C.rect(job, (xs[i], sy(v), bw, bot - sy(v)), ACCENT if i == nn - 1 else MAIN, 'col')
        else:
            sx = C.Scale(0, nn - 1, px + 2, px + pw - 2)
            C.path(job, [dict(pts=[[sx(0), bot]] + [[sx(i), sy(v)] for i, v in enumerate(p['values'])] + [[sx(nn - 1), bot]],
                              closed=True)], 'E9ECF3', None, 'area')
            C.line(job, [(sx(i), sy(v)) for i, v in enumerate(p['values'])], pen(MAIN_D, 1.5), 'line')
            C.oval(job, (sx(nn - 1) - 2.5, sy(last) - 2.5, 5, 5), ACCENT, 'dot')
        C.line(job, [(px, bot), (px + pw, bot)], pen(GREY, 0.75), 'base')
        C.text(job, str(cats[0]), px, bot + 2, ss, align='l', valign='top', key='cat')
        C.text(job, str(cats[-1]), px + pw, bot + 2, ss, align='r', valign='top', key='cat')


DRAW = {k[5:]: v for k, v in globals().items() if k.startswith('draw_')}
