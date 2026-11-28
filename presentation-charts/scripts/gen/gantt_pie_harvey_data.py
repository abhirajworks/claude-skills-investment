"""gantt_pie_harvey_data.py - input records, validation and default rules for the gantt / pie / harvey_ball_table builder.

user_record(job) returns the normalised record the builder draws. Sources, in order:
  1. job.chart['user']            a record the user wrote (the documented input; skill-src/types/gantt_pie_harvey.md)
  2. the gallery (picture test):  pie   shares and colours from gen_data (job.chart['slices'], extract_data), slice
                                        names from gantt_pie_harvey_gallery.PIE (gen_data scrambles them)
                                  gantt gantt_pie_harvey_gallery.GANTT[slide] (user data only, see the transcription)
                                  harvey gantt_pie_harvey_gallery.HARVEY[slide]
Nothing here reads the Rebuild spec, an EMF or a coordinate of the original drawing. Every record (user or gallery) goes
through the same normalise_* function, which validates the input and fills the default options. Layout (pie centre and
radius, gantt margins, header height, column widths, row heights, label positions, harvey row pitch) is computed by the
builder from the rules below, never taken from the input.

Errors: invalid input raises ValueError with the field named (empty pie, sum <= 0, negative slice, empty gantt, reversed
bar, unknown harvey symbol). Recoverable input (a bar partly outside the time range, a zero-length bar, a milestone
outside the range, a label that cannot be placed) is fixed or dropped with a GenWarning (warnings.warn) and listed in
record['warnings'].
"""
import os, sys, json, math, warnings, datetime as dt
from decimal import Decimal, ROUND_HALF_UP
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import common as C


class GenWarning(UserWarning):
    pass


def warn(rec, msg):
    rec.setdefault('warnings', []).append(msg)
    warnings.warn(msg, GenWarning, stacklevel=3)


# ------------------------------------------------------------------------------------------------ measured rules
# Text (measured over the 6 gallery gantts and 4 pies in round 1; the reference tool centres strings at the cell centre + size/6, the
# GDI+ pad): baseline of a vertically centred line = centre + GK x size.
GK = {'ARIAL': 0.3465, 'CENTURY GOTHIC': 0.376, 'VERDANA': 0.411, 'CALIBRI': 0.36}
CELL_PAD = 2.48            # left text: pen = cell left + CELL_PAD + size/6
BULLET_PEN, INDENT_PEN = 10.58, 20.58   # at 12 pt, scaled by size/12: bullet pen and indented text pen from the cell left
# Pie (127, 194, 201: the same default in all three; donut from 210 only)
PIE_LAYOUT = dict(cx=0.4925, cy=0.485, r=0.65)          # centre as box fractions, radius as a share of H/2
DONUT_LAYOUT = dict(cx=0.5025, cy=0.5025, r=0.931, r_in=0.38)   # r_in as a share of r
PIE_LABEL_K = 2.0 / 3.0    # label block anchor on the bisector at 2/3 r (donut: ring middle)
DONUT_TOTAL_DX, DONUT_TOTAL_DY = 2.14, -1.46   # the text in the donut hole is centred this far from the ring centre (210 only)
EXPLODE_DEFAULT = 0.25     # explode: true pushes the slice out by 0.25 r (201)
PUSH_GAP = -1.6           # label collision: clearance between a pushed block and the labels placed before it, pt
PIE_FIT_MAX = 1.6          # a pie label may be 1.6 x as wide as its slice's chord at 2/3 r before it goes outside (gallery max 1.49)
PIE_CROWDED_N = 11         # a pie with this many labels or more is crowded: a label must then fit its slice (chord x PIE_FIT_CROWDED) or go outside
PIE_FIT_CROWDED = 1.0
PIE_NARROW_DEG = 40.0      # ... for slices narrower than this (a wider slice keeps the usual PIE_FIT_MAX)
PIE_ROUTED_MAX = 2         # more leaders than this that have to go round the pie: the labels are set on one line instead
PIE_RIM_MAX = 2            # up to this many outside labels sit next to the rim, more go to the two columns
PIE_COL_GAP = 8.0          # the label columns hug the pie at this distance from the rim, pt
PIE_ARC_GAP = 5.0          # a leader that goes round the pie runs on a circle this far outside the rim, the next one 3 pt further in, pt
PIE_ARC_STEP = 3.0
MIN_LABEL_DEG = 2.0        # slices narrower than this get no label (a near-zero slice never prints '$0B')
PIE_WIDE_RATIO = 1.05      # a label of a slice of PIE_WRAP_MIN_DEG or more that is wider than this x the slice's chord is wrapped to fit the chord
PIE_WRAP_MIN_DEG = 40.0   # a label of a slice this wide that straddles the slice edges is wrapped to more lines (new data; no gallery pie needs it)
# Gantt
HEADER_FRAC = 0.10          # header height as a box fraction (4 of 6), grown when header text needs more
MS_WRAP_EM = 4.5           # a milestone label wraps at this many font sizes (gallery 253 wraps 'Original end date 16-May' to three lines at 10 pt; single words never break)
MILESTONE = 9.25           # diamond size, pt
BAR_INSET = 0.5            # bars are inset 0.5 pt from their time span
EDGE_CELL_MIN = 0.6        # a cut-off first or last header cell still prints its text when it is at least this share of the text width (gallery 187 '29', 253 'Aug')
TIER_SQUEEZE = 2.2         # a header tier may be this much shorter than its text pitch (gallery 199: three 12 pt tiers share a 10% header)
ROW_MAX_PITCH = 6.0        # a gantt row is at most 6 text-line pitches high (few rows: the table ends after the last row)
ROW_TEXT_SLACK = 3.0       # a cell of n text lines may be this much taller than its row before the row grows (the reference tool lets 2 lines overflow a row by a few pt)
COL_SLACK = 6.0            # a label column is its widest text + indent + this (gallery slack 0.5 to 8 pt, one 37 pt: the author drags it; 6 scores best)
LABEL_COL_MAX = 0.40       # one label column is capped at 40% of the table width (wrapped to 2 lines beyond that)
LABEL_AREA_MAX = 0.60      # all label columns together at most 60%
# Harvey ball table (slide 205, a native table: row heights, fonts and colours from its XML and PNG)
HARVEY = dict(header_h=55.03, row_h=31.885, width_frac=0.83, first_col=0.40, header_pt=18.0, body_pt=16.0,
              font='CENTURY GOTHIC', text='292934', border='4C5A6A', ball='009900', inset=10.8, bullet_text=33.7,
              ball_frac=0.65, dark=('A6ACB4', '8C949D'), light=('DFE0E3', 'C3C6CB'))
HARVEY_MIN_SHRINK = 0.55   # a harvey table may tighten its rows to 55% of the standard pitch; beyond that it is an error
HARVEY_SYMBOLS = {'': None, 'empty': 0.0, 'quarter': 0.25, 'half': 0.5, 'three_quarter': 0.75, 'full': 1.0, 'check': 'check'}


def ts(style, default=None):
    s = style or {}
    d = default or C.TextStyle()
    return C.TextStyle(face=(s.get('font') or d.face).upper(), size=float(s.get('size_pt') or d.size), bold=bool(s.get('bold', d.bold)),
                       italic=bool(s.get('italic', d.italic)), underline=bool(s.get('underline', d.underline)),
                       color=(s.get('color') or d.color).upper())


# ------------------------------------------------------------------------------------------------ numbers (F13)
def round_half_up(v, dec=0):
    q = Decimal(1).scaleb(-int(dec))
    return float(Decimal(repr(float(v))).quantize(q, rounding=ROUND_HALF_UP))


def fmt_value(v, fmt=None):
    """common.fmt_value with ROUND_HALF_UP on the magnitude (2.5 -> 3, -12.5 -> -13) and a thousands separator by
    default for |v| >= 10000 or when fmt['thousands'] is ',' (fmt['thousands'] = '' switches it off)."""
    fmt = dict(fmt or {})
    dec = int(fmt.get('decimals', 0) or 0)
    a = round_half_up(abs(v), dec)
    th = fmt.get('thousands')
    if th is None:
        th = ',' if a >= 1000 else ''
    s = ('{:,.%df}' % dec).format(a) if th else ('{:.%df}' % dec).format(a)
    neg = v < 0 and a != 0
    s = (fmt.get('prefix') or '') + s + (fmt.get('suffix') or '')
    if neg:
        s = '(' + s + ')' if fmt.get('neg') == '()' else '-' + s
    elif fmt.get('sign') == '+':
        s = '+' + s
    if fmt.get('wrap') == '(...)':
        s = '(' + s + ')'
    return s


def fmt_pct(share, fmt=None):
    fmt = dict(fmt or {})
    v = float(Decimal(repr(float(share))) * 100)          # 0.575 -> 57.5 exactly (share * 100.0 gives 57.4999...)
    return fmt_value(v, dict(decimals=fmt.get('decimals', 0), suffix='%', wrap=fmt.get('wrap', ''),
                                         thousands=''))


def compose(content, fields, fmt=None, join='\n'):
    """label lines from content [name|value|pct]: name lines (user line breaks kept), value, pct; join '\\n' stacks the
    items, ' ' puts them on one line."""
    fmt = fmt or {}
    items = []
    for c in content:
        if c == 'name' and fields.get('name'):
            items.append(str(fields['name']))
        elif c == 'value' and fields.get('value') is not None:
            items.append(fmt_value(fields['value'], fmt.get('value')))
        elif c == 'pct' and fields.get('share') is not None:
            items.append(fmt_pct(fields['share'], fmt.get('pct')))
    if join == '\n':
        return [l for it in items for l in it.split('\n')]
    return [l for l in join.join(items).split('\n')]


def _num(v, what):
    try:
        f = float(v)
    except (TypeError, ValueError):
        raise ValueError('%s: %r is not a number' % (what, v))
    if math.isnan(f) or math.isinf(f):
        raise ValueError('%s: %r is not a finite number' % (what, v))
    return f


# ------------------------------------------------------------------------------------------------ pie
def normalize_pie(u):
    """u = {variant: pie|donut|exploded, slices: [{name, value | share, color?, explode?: true|fraction, label?: [lines]}],
    label_content?: [name, value, pct], label_join?: '\\n' | ' ', formats?: {value: {...}, pct: {...}}, total?: [lines],
    negatives?: 'error' (default) | 'drop', start_deg?: -90}. Slices run clockwise from 12 o'clock in list order."""
    u = json.loads(json.dumps(u))
    u['type'] = 'pie'
    sl = u.get('slices')
    if not sl:
        raise ValueError('pie: "slices" is empty; give at least one slice with a value')
    keep = []
    for k, s in enumerate(sl):
        nm = s.get('name') or 'slice %d' % (k + 1)
        if s.get('value') is None and s.get('share') is None:
            raise ValueError('pie: slice %r has neither "value" nor "share"' % nm)
        v = _num(s['value'] if s.get('value') is not None else s['share'], 'pie slice %r' % nm)
        if v < 0:
            if u.get('negatives') == 'drop':
                warn(u, 'pie: slice %r has a negative value (%g) and was left out (negatives="drop")' % (nm, v))
                continue
            raise ValueError('pie: slice %r has a negative value (%g); a pie shows parts of a whole. Remove it, or pass '
                             'negatives="drop" to leave negative slices out with a warning' % (nm, v))
        s['_v'] = v
        keep.append(s)
    tot = sum(s['_v'] for s in keep)
    if not keep or tot <= 0:
        raise ValueError('pie: the slice values add up to %g; a pie needs a positive total' % tot)
    for k, s in enumerate(keep):
        s['share'] = s.pop('_v') / tot
        s.setdefault('color', C.DEFAULT_SERIES[k % len(C.DEFAULT_SERIES)])
        s['color'] = s['color'].upper().lstrip('#')
        ex = s.get('explode')
        s['explode'] = EXPLODE_DEFAULT if ex is True else float(ex or 0.0)
    u['slices'] = keep
    u.setdefault('variant', 'exploded' if any(s['explode'] for s in keep) else 'pie')
    u.setdefault('label_content', ['name', 'pct'])
    u.setdefault('label_join', '\n')
    u.setdefault('start_deg', -90.0)
    return u


def pie_from_gallery(job, G):
    """gallery pie: slices (fill, sweep) from gen_data in clockwise order, names from gallery PIE."""
    n = job.page['slide']
    g = G.PIE.get(n)
    if g is None:
        raise ValueError('pie: no gallery record for slide %d' % n)
    gd = job.chart.get('slices')
    if gd:
        gd = list(reversed(gd))               # gen_data lists the slices in EMF drawing order (counter-clockwise)
        vals = [s['sweep'] for s in gd]       # sweep angle is proportional to the value (labels print shares only)
        cols = [s['fill'] for s in gd]
    else:
        vals, cols = g['values'], g['colors']
    names = g['names']
    if len(names) != len(vals):
        raise ValueError('pie gallery %d: %d names for %d slices' % (n, len(names), len(vals)))
    slices = []
    for nm, v, c in zip(names, vals, cols):
        s = dict(name=nm, value=v, color=c)
        if nm in g.get('explode', []):
            s['explode'] = True
        slices.append(s)
    u = dict(variant=job.chart.get('variant'), slices=slices, label_content=g['content'], label_join=g['join'],
             formats=g.get('formats'))
    if g.get('total'):
        u['total'] = g['total']
    return u


# ------------------------------------------------------------------------------------------------ gantt
def _date(v):
    if isinstance(v, str) and len(v) >= 10 and v[4] == '-' and v[7] == '-':
        try:
            return dt.date.fromisoformat(v[:10])
        except ValueError:
            raise ValueError('gantt: %r is not a real calendar date (use YYYY-MM-DD)' % v)
    return None


def _tiers_from_dates(d0, d1, kinds):
    out = []
    for kind in kinds:
        cells, d = [], d0
        while d < d1:
            if kind == 'year':
                nx = dt.date(d.year + 1, 1, 1); txt = str(d.year)
            elif kind == 'quarter':
                q = (d.month - 1) // 3
                nx = dt.date(d.year + (q == 3), 1 if q == 3 else 3 * q + 4, 1); txt = 'Q%d' % (q + 1)
            elif kind == 'month':
                nx = (d.replace(day=1) + dt.timedelta(days=32)).replace(day=1); txt = d.strftime('%b')
            elif kind == 'week':
                nx = d + dt.timedelta(days=7 - d.weekday()); txt = d.strftime('%d')
            elif kind == 'day':
                nx = d + dt.timedelta(days=1); txt = d.strftime('%d')
            else:
                raise ValueError('gantt: unknown header tier %r (use year, quarter, month, week, day)' % kind)
            nx = min(nx, d1)
            cells.append(dict(t0=float((d - d0).days), t1=float((nx - d0).days), text=txt, kind=kind))
            d = nx
        out.append(cells)
    return out


def normalize_gantt(u):
    """u = {time: {start, end, tiers: [month, week, ...]} | {T, tiers: [[{t0, t1, text}]]},
    rows: [{label | cells, bars: [{start, end, color, label?}], milestones: [{date, color, label?}], notes?}], ...}.
    See skill-src/types/gantt_pie_harvey.md for every option."""
    u = json.loads(json.dumps(u))
    u['type'] = 'gantt'
    rows = u.get('rows')
    if not rows:
        raise ValueError('gantt: "rows" is empty; give at least one row (a label, or cells)')
    tm = u.setdefault('time', {})
    d0 = _date(tm.get('start'))

    def T(v, what, mid=0.0):
        """a date -> days from time.start; mid = 0.5 puts a point mark (milestone, note) at the middle of its day, as
        the reference tool draws it (gallery 135, 187, 199, 253: every diamond sits at day + 0.49 .. 0.51)."""
        if isinstance(v, str):
            if d0 is None:
                raise ValueError('gantt: %s is a date (%r) but time.start is not an ISO date' % (what, v))
            dv = _date(v)
            if dv is None:
                raise ValueError('gantt: %s %r is not an ISO date (YYYY-MM-DD)' % (what, v))
            return float((dv - d0).days) + mid
        return _num(v, 'gantt ' + what)
    if d0 is not None:
        d1 = _date(tm.get('end'))
        if d1 is None or d1 <= d0:
            raise ValueError('gantt: time.end must be an ISO date after time.start (got %r .. %r)' % (tm.get('start'), tm.get('end')))
        tm['T'] = float((d1 - d0).days)
        kinds = tm.get('tiers') or _auto_tiers((d1 - d0).days)
        if kinds and isinstance(kinds[0], str):
            tm['tiers'] = _tiers_from_dates(d0, d1, kinds)
    if 'T' not in tm:
        raise ValueError('gantt: give time.start and time.end (ISO dates), or time.T (length in time units)')
    tm['T'] = _num(tm['T'], 'time.T')
    if tm['T'] <= 0:
        raise ValueError('gantt: time.T must be > 0 (got %g)' % tm['T'])
    if not tm.get('tiers'):
        tm['tiers'] = [[dict(t0=float(k), t1=float(min(k + 1, tm['T'])), text=str(k + 1)) for k in range(int(math.ceil(tm['T'])))]]
    for tier in tm['tiers']:
        for c in tier:
            c['t0'], c['t1'] = T(c['t0'], 'tier cell'), T(c['t1'], 'tier cell')
    Tm = tm['T']
    ncol = 1
    for i, r in enumerate(rows):
        if 'label' in r and 'cells' not in r:                    # simple row form
            lab = r['label'] if isinstance(r['label'], list) else str(r['label']).split('\n')
            cells = [dict(col=0, lines=lab, bullet=bool(r.get('indent') or r.get('bullet')))]
            for k, v in enumerate(r.get('columns') or []):
                if v not in (None, ''):
                    cells.append(dict(col=k + 1, lines=v if isinstance(v, list) else str(v).split('\n')))
            r['cells'] = cells
        r.setdefault('cells', [])
        for c in r['cells']:
            ncol = max(ncol, c['col'] + 1)
        bars = []
        for b in r.get('bars', []):
            t0 = T(b.pop('start') if 'start' in b else b['t0'], 'row %d bar start' % (i + 1))
            t1 = T(b.pop('end') if 'end' in b else b['t1'], 'row %d bar end' % (i + 1))
            if t1 < t0:
                raise ValueError('gantt: row %d has a bar that ends (%g) before it starts (%g)' % (i + 1, t1, t0))
            if t1 == t0:
                warn(u, 'gantt: row %d: zero-length bar at %g left out (use a milestone for a point in time)' % (i + 1, t0))
                continue
            if t1 <= 0 or t0 >= Tm:
                warn(u, 'gantt: row %d: bar %g..%g lies outside the time range 0..%g and was left out' % (i + 1, t0, t1, Tm))
                continue
            if t0 < 0 or t1 > Tm:
                warn(u, 'gantt: row %d: bar %g..%g clipped to the time range 0..%g' % (i + 1, t0, t1, Tm))
                b['clipped'] = [t0 < 0, t1 > Tm]
                t0, t1 = max(t0, 0.0), min(t1, Tm)
            b['t0'], b['t1'] = t0, t1
            if isinstance(b.get('label'), (str, list)):
                b['label'] = dict(lines=b['label'] if isinstance(b['label'], list) else str(b['label']).split('\n'))
            bars.append(b)
        r['bars'] = bars
        ms = []
        for m in r.get('milestones', []):
            t = T(m.pop('date') if 'date' in m else m['t'], 'row %d milestone' % (i + 1), 0.5)
            if Tm < t <= Tm + 0.5:                                  # a milestone on the end date itself stays on the edge
                t = Tm
            if t < 0 or t > Tm:
                warn(u, 'gantt: row %d: milestone at %g lies outside the time range 0..%g and was left out' % (i + 1, t, Tm))
                continue
            m['t'] = t
            if isinstance(m.get('label'), (str, list)):
                m['label'] = dict(lines=m['label'] if isinstance(m['label'], list) else str(m['label']).split('\n'))
            ms.append(m)
        r['milestones'] = ms
        for nt in r.get('notes', []):
            nt['t'] = T(nt.pop('date') if 'date' in nt else nt['t'], 'row %d note' % (i + 1), 0.5)
    u['columns'] = max(u.get('columns') or 1, ncol)
    for s_ in u.get('shaded', []):
        s_['t0'] = max(0.0, T(s_.pop('start') if 'start' in s_ else s_['t0'], 'shaded start'))
        s_['t1'] = min(Tm, T(s_.pop('end') if 'end' in s_ else s_['t1'], 'shaded end'))
    u['shaded'] = [s_ for s_ in u.get('shaded', []) if s_['t1'] > s_['t0']]
    for v in u.get('vlines', []):
        v['t'] = T(v.pop('date') if 'date' in v else v['t'], 'vline')
    u['vlines'] = [v for v in u.get('vlines', []) if 0 <= v['t'] <= Tm]
    nE = u['columns'] + 2
    u.setdefault('full_edges', list(range(1, nE - 1)))
    hd = u.setdefault('header', {})
    hd.setdefault('fills', [dict(cols=[0, nE - 1], color='3B4254')])
    hd.setdefault('cells', [])
    for k, c in enumerate(hd.get('column_titles') or []):
        if c:
            hd['cells'].append(dict(cols=[k, k + 1], lines=c if isinstance(c, list) else str(c).split('\n'), align='c'))
    u.setdefault('label_fill', [])
    u.setdefault('bands', [])
    u.setdefault('rules', [])
    bs = u.setdefault('bar_style', {})
    bs.setdefault('shape', 'rect')
    if bs['shape'] not in ('rect', 'line_arrow', 'home_plate'):
        raise ValueError('gantt: bar_style.shape %r (use rect, line_arrow, home_plate)' % bs['shape'])
    bs.setdefault('height', 0.29 if bs['shape'] == 'rect' else 'full')
    u.setdefault('milestone_label', 'left')
    return u


def _auto_tiers(days):
    if days <= 31:
        return ['month', 'day']
    if days <= 7 * 26:
        return ['month', 'week']
    if days <= 3 * 366:
        return ['year', 'month']
    return ['year', 'quarter']


# ------------------------------------------------------------------------------------------------ harvey
def normalize_harvey(u):
    """u = {columns: [header strings], rows: [{label, bullet?, cells: [symbol per column]}]};
    symbols: '' (blank), empty, quarter, half, three_quarter, full, check."""
    u = json.loads(json.dumps(u))
    u['type'] = 'harvey_ball_table'
    cols = u.get('columns')
    if not cols:
        raise ValueError('harvey_ball_table: "columns" is empty; give at least one column header')
    rows = u.get('rows')
    if not rows:
        raise ValueError('harvey_ball_table: "rows" is empty; give at least one row')
    for i, r in enumerate(rows):
        cells = list(r.get('cells') or [])
        if len(cells) > len(cols):
            raise ValueError('harvey_ball_table: row %d (%r) has %d cells for %d columns' % (i + 1, r.get('label'), len(cells), len(cols)))
        cells += [''] * (len(cols) - len(cells))
        for j, v in enumerate(cells):
            key = (v or '').strip().lower() if isinstance(v, str) else v
            if isinstance(key, (int, float)) and key in (0, 0.25, 0.5, 0.75, 1):
                key = {0: 'empty', 0.25: 'quarter', 0.5: 'half', 0.75: 'three_quarter', 1: 'full'}[key]
            if key not in HARVEY_SYMBOLS:
                raise ValueError('harvey_ball_table: row %d (%r), column %r: unknown symbol %r; use one of %s'
                                 % (i + 1, r.get('label'), cols[j], v, ', '.join(repr(k) for k in HARVEY_SYMBOLS)))
            cells[j] = key
        r['cells'] = cells
        r['label'] = str(r.get('label') or '')
    return u


# ------------------------------------------------------------------------------------------------ entry
def user_record(job):
    t = job.chart.get('chart_type')
    u = job.chart.get('user')
    if u is None:
        import gantt_pie_harvey_gallery as G
        n = job.page.get('slide')
        if t == 'pie':
            u = pie_from_gallery(job, G)
        elif t == 'gantt':
            if n not in G.GANTT:
                raise ValueError('gantt: no user record and no gallery record for slide %r' % n)
            u = G.GANTT[n]
        elif t == 'harvey_ball_table':
            if n not in G.HARVEY:
                raise ValueError('harvey_ball_table: no user record and no gallery record for slide %r' % n)
            u = G.HARVEY[n]
        else:
            raise ValueError('gantt_pie_harvey: unknown chart type %r' % t)
    t = u.get('type') or t
    if t == 'pie':
        return normalize_pie(u)
    if t == 'gantt':
        return normalize_gantt(u)
    if t == 'harvey_ball_table':
        return normalize_harvey(u)
    raise ValueError('gantt_pie_harvey: unknown chart type %r' % t)


if __name__ == '__main__':
    # print the normalised record of one gallery slide:  python src/gen/gantt_pie_harvey_data.py 165
    if len(sys.argv) < 2:
        raise SystemExit('usage: python src/gen/gantt_pie_harvey_data.py <slide>')
    n = int(sys.argv[1])
    import gantt_pie_harvey_gallery as G
    pg = json.load(open(os.path.join(C.GEN_DATA, 'slide%03d.json' % n), encoding='utf-8'))
    if pg['chart_type'] not in ('pie', 'gantt', 'harvey_ball_table'):
        raise SystemExit('slide %d is a %s, not a type of this family' % (n, pg['chart_type']))
    ch = pg['charts'][0] if pg.get('charts') else dict(chart_type=pg['chart_type'])

    class _J:
        chart, page = ch, pg
    print(json.dumps(user_record(_J), indent=1, ensure_ascii=False)[:int(sys.argv[2]) if len(sys.argv) > 2 else 6000])
