"""src/gen/waterfall.py - Generate builder for the waterfall family (types waterfall, waterfall_horizontal).

Input: one gen_data chart record (job.chart). Everything is drawn with src/gen/common.py primitives (native shapes,
ADR-0001). Geometry is computed from the data only; the measured the reference tool constants are in waterfall_layout.py.

Model (B0 for waterfalls, blueprint "waterfall: steps"):
  steps   one per stack, kind from options.steps.seq (S start, + up, - down, T subtotal, E end); a step's value is the
          sum of its segment values (magnitudes; the direction comes from the kind); stacked steps draw their
          segments bottom-up in the listed order.
  labels  stack_top -> above up/total bars; the value labels of down bars come as untargeted 'annotation' strings and
          are matched to the down bars by value (else in order); the rest of the annotations label the bracket arrows
          (options.arrows), matched to total-bar pairs by growth % / difference.
Options handled (catalog features): total_bar, subtotals, stacked_steps, up_down_colors, color_by_category,
highlight_bar, negatives (bars crossing zero), connectors (pen), axis_line, value_axis_y (+ ticks, axis_min_nonzero),
axis_title, axis_break (zigzag on the tallest total bars), arrows (bracket between totals) / diff_annotation,
labels_above / value_labels_top / col_totals, labels_inside + seg_labels_* (segment labels, white text on dark),
leader_lines (elbow leader for segment labels that do not fit), legend, data_rows / pct_of_total_row
(+ data_row_caption), chart_titles, group_labels, hairline_bar, colored_lines, grey_lines, gap_columns,
labels_at_end / value_labels_end (horizontal). A user layout can be passed in chart['layout'] (see waterfall_layout).
"""
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import common as C            # noqa: E402
import waterfall_layout as WL  # noqa: E402

FAMILY = 'waterfall'
TYPES = {'waterfall', 'waterfall_horizontal'}


# ------------------------------------------------------------------------------------------------ text helpers
def _pad(st):
    return st.size / 6.0


def put(job, s, lx, ly, st, key='lbl'):
    """a string with its GDI+ layout origin (lx, ly) in chart pt (the frame of the Rebuild Spec)."""
    if not s or not s.strip():
        return None
    C.text(job, s, lx + _pad(st), ly, st, align='l', valign='top', key=key)
    return (lx + _pad(st), ly, lx + _pad(st) + C.text_width(s, st), ly + st.size * 1.15)


def put_c(job, s, cx, ly, st, key='lbl'):
    """the reference tool centres the advance of a string on cx: layout origin = cx - advance / 2 (the ink lands 1/6 em right)."""
    return put(job, s, cx - C.text_width(s, st) / 2.0, ly, st, key)


def put_r(job, s, rx, ly, st, key='lbl'):
    """right aligned: layout origin + advance = rx."""
    return put(job, s, rx - C.text_width(s, st), ly, st, key)


def pitch(st):
    return C.line_pitch(st)


def asc(st):
    return C.metrics(st)[1]


# the shared origin-gap table has Calibri's slope too low (1.1098): the gallery's stack-top labels give 2.51 + 1.2198 x size
# (residual +0.37 / 0.48 / 0.59 / 0.70 pt at 8 / 9 / 10 / 11 pt over 9 chart types); request filed in gen_status/waterfall.md
ORIGIN_FIX = {'CALIBRI': (2.51, 1.2198)}


def top_gap(st):
    """layout top of a label above a bar = bar top - top_gap (ADR-0015 origin gap, 13.67 pt for Arial 10)."""
    fx = ORIGIN_FIX.get((st.face or '').upper())
    if fx:
        return fx[0] + fx[1] * st.size
    return C.GM.total_origin_gap(st.face, st.size, 0)


# ------------------------------------------------------------------------------------------------ model
def _num(s):
    v = C.parse_value((s or '').replace('x', '').replace('X', ''))
    return v


def _lines(rec):
    return [l for l in (rec or {}).get('lines') or []]


def model(ch):
    opts = ch.get('options') or {}
    stacks = ch.get('stacks') or []
    n = len(stacks)
    seq = (opts.get('steps') or {}).get('seq') or ''
    if len(seq) != n:
        seq = 'S' + '+' * max(0, n - 2) + ('E' if n > 1 else '')
    labs = ch.get('labels') or {}
    by_t = lambda role: {l.get('target'): l for l in labs.get(role, []) if l.get('target')}
    tops, segl, cats = by_t('stack_top'), by_t('segment'), by_t('category')
    ends = by_t('stack_end')
    steps = []
    for i, s in enumerate(stacks):
        segs = []
        for g in s.get('segments') or []:
            v = g.get('value')
            segs.append(dict(id=g['id'], value=abs(v) if v is not None else None, color=(g.get('color') or 'CAC8C8').upper(),
                             series=g.get('series'), hairline=g.get('hairline'), label=segl.get(g['id'])))
        derived = bool(segs) and all(x['value'] is None for x in segs)
        val = sum(x['value'] for x in segs if x['value'] is not None)
        # a total bar (S, T, E) whose segment values are negative hangs below the axis
        neg = seq[i] in 'STE' and any((g.get('value') or 0) < 0 for g in s.get('segments') or [])
        steps.append(dict(i=i, id=s['id'], kind=seq[i], segs=segs, value=val, top=tops.get(s['id']) or ends.get(s['id']),
                          cat=cats.get(s['id']), below=None, derived=derived, neg=neg))
    full = (opts.get('steps') or {}).get('seq') or ''
    if len(full) == n + 1:
        steps = _hairline_step(ch, steps, full)
        seq = full
    return steps, seq


def _hairline_step(ch, steps, full):
    """a step too thin to be a bar (0.7 GW on a 278 GW axis, slide 219) is missing from stacks but counted in
    options.steps; its name comes as a short untargeted axis_title and its value as an untargeted annotation, both
    anchored near the stack it precedes. Rebuild it as a hairline bar in the base colour."""
    labs = ch.get('labels') or {}
    names = [r for r in labs.get('axis_title', []) if not r.get('target') and len(' '.join(_lines(r)).split()) <= 3]
    vals = [r for r in labs.get('annotation', []) if not r.get('target') and _lines(r) and is_num(_lines(r)[-1])
            and not _lines(r)[-1].strip().startswith(('+', '-', '('))]
    if not names or not vals:
        return steps
    nm, vr = names[-1], vals[-1]
    v = _val_of(vr)
    if v is None:
        return steps
    sid = [s['id'] for s in steps]
    at = sid.index((nm.get('anchor') or {}).get('near_stack')) if (nm.get('anchor') or {}).get('near_stack') in sid else len(steps) - 1
    at = max(1, min(at, len(steps) - 1))
    opts = ch.get('options') or {}
    col = ((opts.get('highlight_bar') or {}).get('base') or 'C9C9C9').upper()
    nm['_used'] = vr['_used'] = True
    sid_new = 'h%d' % at
    clean = lambda r: {k: x for k, x in r.items() if k != '_used'}
    st = dict(i=at, id=sid_new, kind=full[at], value=abs(v), top=dict(clean(vr), target=sid_new),
              cat=dict(clean(nm), target=sid_new), below=None, derived=False, neg=False,
              segs=[dict(id=sid_new + '_0', value=abs(v), color=col, series=None, hairline=True, label=None)])
    out = steps[:at] + [st] + steps[at:]
    for k, s in enumerate(out):
        s['i'] = k
        s['kind'] = full[k]
    labs.setdefault('category', []).append(st['cat'])
    gc = opts.get('gap_columns')
    if isinstance(gc, dict) and gc.get('at'):   # the 'gap' the missing bar left between stacks at-1 and at
        opts['gap_columns'] = dict(gc, at=[k for k in gc['at'] if int(k) != at - 1])
    return out


def is_num(t):
    """a printed number (with at most a short unit: $, %, M, B, GW, x ...), not a sentence containing a year."""
    t = (t or '').strip()
    if C.parse_value(t.replace('x', '').replace('+', '')) is None:
        return False
    return sum(c.isalpha() for c in t) <= 3 and len(t.split()) <= 2


def _val_of(rec):
    if not rec or not _lines(rec):
        return None
    t = _lines(rec)[-1].strip()
    if not is_num(t) or '(' in t[1:]:
        return None
    return C.parse_value(t.replace('+', '').replace('x', ''))


def _sig(t):
    """number-format signature of a printed value: unit suffix ('%', 'M', 'x' ...) and currency prefix, sign ignored."""
    t = (t or '').strip().lstrip('-+(−').rstrip(')')
    pre = ''.join(c for c in t[:2] if not c.isdigit() and c not in '.,')
    suf = ''.join(c for c in t[-3:] if not c.isdigit() and c not in '.,')
    return (pre.strip(), suf.strip())


def t_neg(a):
    t = (_lines(a) or [''])[-1].strip()
    return t.startswith(('-', '(', '−')) or t[:1].isdigit() or t[:1] in '$€£'


def assign_annotations(ch, steps):
    """value labels of down bars come as untargeted 'annotation' strings (and numeric untargeted 'category' strings):
    match them to the down steps by anchor stack, then by value, then in order; derive missing values from labels;
    infer a negative start from the end total. Returns the annotations left over (arrow labels, free text)."""
    labs = ch.get('labels') or {}
    ann = [a for a in labs.get('annotation', []) if not a.get('_used')]
    for r in labs.get('category', []):
        if len(_lines(r)) == 1 and is_num(_lines(r)[0]) and (not r.get('target') or _lines(r)[0].strip().startswith(('-', '(', '−'))):
            # an untargeted number, or a targeted one with a minus sign, is a value label; a year or 'Q1' is a name
            ann.append(r)
        elif len(_lines(r)) > 1 and is_num(_lines(r)[0]) and _lines(r)[0].strip().startswith(('-', '(', '−')) and r.get('target'):
            # a value label merged into the category block ('-100' over 'Invest Year 0'): split it off
            v = dict(r, lines=[_lines(r)[0]], target=None, anchor={'near_stack': r['target']})
            r['lines'] = _lines(r)[1:]
            ann.append(v)
    for r in labs.get('segment', []):
        if not r.get('target') and len(_lines(r)) == 1 and is_num(_lines(r)[0]) and not r.get('_used'):
            # an untargeted numeric segment label is the value label of a down bar (110: '-$71M' under a stacked down bar)
            ann.append(r)
    downs = [s for s in steps if s['kind'] == '-' and not s['top']]
    used = set()
    # the value labels share one number format: '-9%' near a '-EUR75M' bar is the bracket arrow's label (slide 182)
    sigs = [_sig(_lines(s['top'])[-1]) for s in steps if s['top'] and _lines(s['top'])]
    ref = max(set(sigs), key=sigs.count) if sigs else None

    def cand(j, a):
        t = (_lines(a) or [''])[-1].strip()
        return j not in used and is_num(t) and '(' not in t[1:]

    def pref(j):
        return 0 if ref is None or _sig(_lines(ann[j])[-1]) == ref else 1
    order = sorted(range(len(ann)), key=pref)
    for s in downs:                                   # 1) anchor stack
        for j in order:
            a = ann[j]
            if cand(j, a) and (a.get('anchor') or {}).get('near_stack') == s['id'] and t_neg(a):
                used.add(j); s['below'] = a; break
    for s in downs:                                   # 2) value
        if s['below'] or s['derived'] or not s['value']:
            continue
        for j, a in enumerate(ann):
            if not cand(j, a):
                continue
            v = _val_of(a)
            f = C.infer_format(_lines(a)[-1].strip()) or {}
            tol = max(0.03 * s['value'], 0.5 * 10 ** -int(f.get('decimals') or 0) + 1e-9)
            if v is not None and abs(abs(v) - s['value']) <= tol:
                used.add(j); s['below'] = a; break
    left = [s for s in downs if s['below'] is None]   # 3) order
    negs = [j for j, a in enumerate(ann) if cand(j, a) and t_neg(a)]
    if ref is not None and sum(pref(j) == 0 for j in negs) >= len(left):
        negs = [j for j in negs if pref(j) == 0]
    for s, j in zip(left, negs):
        s['below'] = ann[j]; used.add(j)
    for s in steps:                                   # a negative total bar's label (printed with a minus)
        if s['kind'] in 'STE' and not s['top']:
            for j, a in enumerate(ann):
                v = _val_of(a) if cand(j, a) else None
                if v is not None and v < 0 and (s['derived'] or abs(abs(v) - s['value']) <= max(0.02 * s['value'], 1.0)):
                    used.add(j); s['below'] = a; s['neg'] = True; break
    for j, a in enumerate(ann):
        if j in used:
            a['_used'] = True
    for s in steps:                                   # values from labels where the data has none
        if s['derived']:
            v = _val_of(s['top']) if s['top'] else _val_of(s['below'])
            s['value'] = abs(v) if v is not None else 0.0
            if s['segs']:
                s['segs'][0]['value'] = s['value']
    _reconcile_rounded(steps)
    # sign of the start: the one that makes the running total end on the end bar
    if len(steps) > 2 and steps[0]['kind'] == 'S' and steps[-1]['kind'] in 'ET' and not steps[0]['neg']:
        def end_run(sign):
            r = sign * steps[0]['value']
            for s in steps[1:-1]:
                if s['kind'] == '+':
                    r += s['value']
                elif s['kind'] == '-':
                    r -= s['value']
                else:
                    r = -s['value'] if s['neg'] else s['value']
            return r
        e = -steps[-1]['value'] if steps[-1]['neg'] else steps[-1]['value']
        if abs(end_run(-1) - e) < 0.5 * abs(end_run(1) - e):
            steps[0]['neg'] = True
    return [a for j, a in enumerate(ann) if j not in used and a in labs.get('annotation', [])] + list(labs.get('free', []))


def _reconcile_rounded(steps):
    """Steps whose values come from ROUNDED printed labels (no value in the data, 85: 29% + 1% = 31%) do not add up to
    the next total, so the bars would not meet. The difference (at most half a label unit per step) is spread over the
    derived steps between the two totals, in proportion to their size (equally when all are 0), so every bar starts
    where the last one ended and the walk lands on the printed total. A step never changes sign; a 0 step stays a
    hairline. Data with values is untouched."""
    lvl = lambda s: -s['value'] if s.get('neg') else s['value']
    tot_idx = [i for i, s in enumerate(steps) if s['kind'] in 'STE']
    for a, b in zip(tot_idx, tot_idx[1:]):
        mid = steps[a + 1:b]
        der = [s for s in mid if s['kind'] in '+-' and s.get('derived')]
        if not der or not (steps[a].get('derived') or steps[b].get('derived') or len(der) == len(mid)):
            continue
        run = lvl(steps[a]) + sum((s['value'] if s['kind'] == '+' else -s['value']) for s in mid if s['kind'] in '+-')
        res = lvl(steps[b]) - run
        if abs(res) < 1e-9:
            continue
        units = [10 ** -_decimals_of(s) for s in der]
        if abs(res) > 0.5 * sum(units) + 0.5 * max(units):        # not a rounding difference: leave the data alone
            continue
        w = [s['value'] for s in der]
        if sum(w) <= 0:
            w = [1.0] * len(der)
        tw = sum(w)
        for s, wi in zip(der, w):
            d = res * wi / tw                          # signed change of the level contributed by this step
            nv = s['value'] + (d if s['kind'] == '+' else -d)
            s['value'] = max(0.0, nv)
            if s['segs']:
                s['segs'][0]['value'] = s['value']


def _decimals_of(s):
    rec = s.get('top') or s.get('below')
    t = ' '.join((rec or {}).get('lines') or [''])
    import re
    m = re.search(r'\d+(?:[.,](\d+))?', t.replace(',', ''))
    return len(m.group(1)) if (m and m.group(1)) else 0


def _trail_num(t):
    """'Ski jumping 2' -> 2.0 (a name followed by a value); None for a bare number or plain text."""
    t = (t or '').strip()
    parts = t.rsplit(' ', 1)
    if len(parts) < 2 or not any(c.isalpha() for c in parts[0]):
        return None
    return C.parse_value(parts[1])


def recover_leader_labels(ch, steps, rest):
    """segment labels that the reference tool drew outside a thin segment (stacked above the bar, elbow leader) come out of the
    extraction merged into the stack's value label ('Nordic combined 2' over '42') or as untargeted annotations near
    the stack ('Bobsleigh 1', 'Luge 1'). Give them back to the unlabelled segments of that stack: first by the value
    after the name, else top-down in order. They are drawn by waterfall_layout.leader_stack."""
    sid = {s['id']: s for s in steps}
    for s in steps:
        if len(s['segs']) < 2 or all(g['label'] for g in s['segs']):
            continue
        cands = []                      # top-down: free annotations sit above the names merged into the value label
        for a in rest:
            if a.get('_used') or (a.get('anchor') or {}).get('near_stack') != s['id']:
                continue
            ls = _lines(a)
            if ls and all(_trail_num(t) is not None for t in ls):
                cands += [(t, a) for t in ls]
                a['_used'] = True
        top = s['top']
        if top and len(_lines(top)) > 1 and is_num(_lines(top)[-1]):
            names = [t for t in _lines(top)[:-1] if _trail_num(t) is not None]
            if names and len(names) == len(_lines(top)) - 1:
                cands += [(t, top) for t in names]
                # the merged record carries the leader labels' style; the value keeps the other value labels' size
                sizes = [((x['top'].get('style') or {}).get('size_pt')) for x in steps if x['top'] and len(_lines(x['top'])) == 1]
                sty = dict(top.get('style') or {}, size_pt=max(set(sizes), key=sizes.count) if sizes else None)
                s['top'] = dict(top, lines=[_lines(top)[-1]], style=sty)
        if not cands:
            continue
        free = [g for g in s['segs'] if not g['label']]
        free.sort(key=lambda g: -s['segs'].index(g))          # top-most segment first
        for t, src in list(cands):
            v = _trail_num(t)
            for g in free:
                if g['value'] is not None and abs(g['value'] - v) < 1e-6 * max(1.0, abs(v)) + 0.005:
                    g['label'] = dict(src, lines=[t], target=g['id']); g['leader_only'] = True
                    free.remove(g); cands.remove((t, src)); break
        for (t, src), g in zip(cands, free):
            g['label'] = dict(src, lines=[t], target=g['id']); g['leader_only'] = True


# ------------------------------------------------------------------------------------------------ geometry
def run_levels(steps, floor=0.0):
    """(lo, hi, run) of every step in value units (run = the connector level after the step). floor = the value the
    total bars start from (0, or the axis floor of a chart whose value axis starts above zero)."""
    run = 0.0
    out = []
    for s in steps:
        v = s['value'] or 0.0
        k = s['kind']
        if k in 'STE':
            lo, hi = ((-v, 0.0) if s['neg'] else (floor, v))
            run = -v if s['neg'] else v
        elif k == '+':
            lo, hi = run, run + v
            run = hi
        else:
            lo, hi = run - v, run
            run = lo
        out.append([lo, hi, run])
    return out


def break_offset(steps, lv, opts):
    """values derived from printed labels on a broken axis: The reference tool draws the broken total bars shortened by a constant;
    use the offset that leaves the lowest floating level at 40 % of the tallest bar."""
    ab = opts.get('axis_break')
    if ab is None or not (any(s['derived'] for s in steps) or (isinstance(ab, dict) and ab.get('true_values'))):
        return lv
    fl = [l[0] for s, l in zip(steps, lv) if s['kind'] in '+-']
    if not fl:
        return lv
    low, hi = min(fl), max(l[1] for l in lv)
    off = max(0.0, (low - 0.4 * hi) / 0.6)
    if off <= 0.0:
        opts['axis_break'] = dict(ab, count=0, on=[], skipped=True) if isinstance(ab, dict) else ab
        return lv
    out = []
    for s, l in zip(steps, lv):
        if s['kind'] in 'STE' and l[0] == 0.0:
            out.append([0.0, l[1] - off, l[2] - off])
        else:
            out.append([l[0] - off, l[1] - off, l[2] - off])
    for s, l in zip(steps, out):
        s['value'] = l[1] - l[0]
    return out


BROKEN_STUB = 0.2195     # a broken value axis ('0' tick, break marks): the stub below the first real tick is this much of
                         # the plot height (slide 169, the one gallery chart of the kind)


def floor_model(ch, steps, ticks, opts):
    """A value axis that does not start at zero. Two kinds:
      plain   (slide 95)  the axis starts at F > 0 (options.axis_min_nonzero.min, or the first tick when it is > 0); total
                          bars (start, subtotal, end) are drawn from F up to their level.
      broken  (slide 169) ticks '0', T1, T2 ...: the '0' tick sits at the plot bottom (value vz), a stub of BROKEN_STUB of
                          the plot height separates it from T1; break marks on the totals and on the axis.
    The gallery stores the bar of a total as its HEIGHT above vz (derived data); a user gives true levels. Returns
    None (zero-based chart) or dict(vz, broken, T1) and, for derived data, turns each total's value into its level."""
    va = ch.get('value_axis') or {}
    amn = opts.get('axis_min_nonzero')
    broken = bool(ticks) and va.get('scale') == 'broken' and len(ticks) > 1 and ticks[0][0] == 0 and ticks[1][0] > 0
    F = None
    if isinstance(amn, dict) and amn.get('min') is not None:
        F = float(amn['min'])
    elif ticks and not broken and ticks[0][0] > 0:
        F = float(ticks[0][0])
    if F is None and not broken:
        return None
    derived = bool((opts.get('steps') or {}).get('derived')) or bool((amn or {}).get('derived'))
    tots = [s for s in steps if s['kind'] in 'STE' and not s['neg'] and not s['derived']]
    vz, T1 = F, (ticks[1][0] if broken else None)
    if broken:
        est = []
        if derived:
            for s in tots:
                v = _val_of(s['top']) if s['top'] else None
                if v is not None and s['value']:
                    est.append(abs(v) - s['value'])
        if est:
            vz = sorted(est)[len(est) // 2]
        else:
            r = BROKEN_STUB
            vz = T1 - r / (1.0 - r) * (ticks[-1][0] - T1)
    if derived:
        for s in tots:
            s['value'] = (s['value'] or 0.0) + vz
    return dict(vz=vz, broken=broken, T1=T1)


# ------------------------------------------------------------------------------------------------ build
def build(prs, job):
    ch = job.chart
    if (ch.get('orientation') == 'h') or ch.get('chart_type') == 'waterfall_horizontal':
        import waterfall_horizontal as WH
        return WH.build(prs, job)
    return build_v(job)


GDI_DASH = {'dash': [3.0, 1.0], 'dot': [1.0, 1.0], 'dashdot': [3.0, 1.0, 1.0, 1.0], 'dashdotdot': [3.0, 1.0, 1.0, 1.0, 1.0, 1.0]}


def pens(ch):
    """pens by role; a dashed pen gets the GDI+ dash pattern (Dash = 3 on, 1 off, in pen widths) so the dashes fall
    where the reference tool's do (PowerPoint's preset 'dash' is 4 on, 3 off)."""
    P = {}
    for p in ch.get('pens') or []:
        q = dict(p)
        if q.get('dash', 'solid') not in ('solid', None) and not q.get('dash_pattern'):
            q['dash_pattern'] = GDI_DASH.get(q['dash'], [3.0, 1.0])
        P.setdefault(q['role'], q)
    return P


def _clear_axis(ch, y, h, yz):
    """new data: a value label hanging under a bar that ends just above the axis line would be printed across the line;
    it goes under the line instead (layout top BELOW_GAP under it, as a label hanging from the plot bottom)."""
    if ch.get('_new') and y - 1.0 < yz < y + h + 1.0:
        return yz + WL.BELOW_GAP
    return y


def build_v(job):
    ch = job.chart
    st = job.font()
    opts = ch.get('options') or {}
    labs = ch.get('labels') or {}
    P = pens(ch)
    steps, seq = model(ch)
    if not steps:
        return
    rest = assign_annotations(ch, steps)
    recover_leader_labels(ch, steps, rest)
    if (ch.get('extract') or {}).get('status') == 'partial' and 'axis_break' in (ch.get('options') or {}):
        # gallery records with no bar values on a broken axis (85, 182, 243, 255, 273, 282): the scale comes from rounded
        # labels and a default stub, so the bar heights are a guess (critic round 3). Said on every build.
        print('warning: partial extract on a broken axis: bar heights are scaled from rounded labels and a default stub; '
              'do not offer this chart as a copy of the gallery slide')
    va = ch.get('value_axis') or {}
    ticks = [(t['value'], t['text']) for t in va.get('ticks', []) if t.get('value') is not None]
    fm = floor_model(ch, steps, ticks, opts)
    lv = break_offset(steps, run_levels(steps, fm['vz'] if fm else 0.0), opts)
    lay = WL.layout(job, steps, lv, ticks, fm)
    x0, pt, bw = lay['x0'], lay['pitch'], lay['bar_w']
    Y = lay['scale']
    yz = Y(max(lay['vmin'], 0.0)) if lay['vmin'] <= 0 else Y(lay['vmin'])
    sep_w = (P.get('separator') or {}).get('width_pt') or (ch.get('style') or {}).get('separator_width_pt') or C.separator_width(job.h_pt)
    white = dict(color='FFFFFF', width_pt=sep_w)
    rects = []
    # ---- bars
    gaps = lay.get('gaps') or {}
    for s, (lo, hi, run) in zip(steps, lv):
        bx = x0 + s['i'] * pt + (pt - bw) / 2.0 + sum(g for k, g in gaps.items() if k <= s['i'])
        s['bx'], s['bw'], s['cx'] = bx, bw, bx + bw / 2.0
        base = lo
        segrects = []
        segs = s['segs']
        tot = sum(g['value'] or 0 for g in segs) or 1.0
        span = hi - lo
        for g in segs:
            v = (g['value'] or 0.0) * (span / tot if tot else 0)
            a, b = Y(base), Y(base + v)
            y, h = min(a, b), abs(a - b)
            g['rect'] = (bx, y, bw, h)
            base += v
            segrects.append(g['rect'])
        s['y_top'], s['y_bot'] = Y(hi), Y(lo)
        for g in segs:
            x, y, w, h = g['rect']
            hw = next((c_.get('width_pt') for c_ in (opts.get('colored_lines') or [])
                       if isinstance(c_, dict) and (c_.get('color') or '').upper() == g['color']), None)
            if h < 1.0 and h >= 0 and (hw or P.get('hairline_bar') or g.get('hairline')):
                # a hairline step (a pen in the data): drawn as a line of that pen
                C.line(job, [(x, y + h / 2), (x + w, y + h / 2)], dict(color=g['color'], width_pt=hw or max(h, 0.75)), 'hair')
            elif h < 0.75 and ch.get('_new') and (g.get('value') or 0) != 0:
                # new data: a non-zero step thinner than 0.75 pt (-0.5 on a 66 scale) is drawn as a 0.75 pt hairline in its
                # colour so it never vanishes
                C.line(job, [(x, y + h / 2), (x + w, y + h / 2)], dict(color=g['color'], width_pt=0.75), 'hair')
            elif h <= 0.005 and s.get('derived'):
                # a step whose printed value rounds to 0 ('0%', 85) still exists: a 0.75 pt hairline, never nothing
                C.line(job, [(x, y), (x + w, y)], dict(color=g['color'], width_pt=0.75), 'hair')
            elif h < 1.0 and h >= 0:
                # a sliver segment without a hairline pen stays a (thin) rectangle under the separators (80: 0.01 pt tops)
                C.rect(job, g['rect'], g['color'], g['id'])
            else:
                C.rect(job, g['rect'], g['color'], g['id'])
        rects += segrects
    # separators: every edge of every segment (the reference tool draws the white pen round each rectangle); a chart with a
    # shape_outline pen and no separator pen outlines its bars instead (slide 219: black 0.56 pt outlines)
    edge_pen, edge_key = white, 'sep'
    if P.get('shape_outline') and not P.get('separator'):
        edge_pen, edge_key = P['shape_outline'], 'outline'
    for s in steps:
        for g in s['segs']:
            x, y, w, h = g['rect']
            if h <= 0 or (h < 1.0 and edge_key == 'sep'):   # a hairline bar is a coloured line: no white edge over it
                continue
            if ch.get('_new') and edge_key == 'sep' and h < 2.5 * edge_pen['width_pt']:
                continue          # new data: a bar only a few pen widths tall would vanish under its white outline
            for e in ([(x, y), (x + w, y)], [(x, y + h), (x + w, y + h)], [(x, y), (x, y + h)], [(x + w, y), (x + w, y + h)]):
                C.line(job, e, edge_pen, edge_key)
    # ---- connectors
    cp = P.get('connector')
    if cp and 'connectors' in opts:
        for a, b, l in zip(steps, steps[1:], lv):
            y = Y(l[2])
            C.line(job, [(a['bx'] + a['bw'], y), (b['bx'], y)], cp, 'conn')
    # ---- axis break marks
    if 'axis_break' in opts:
        WL.axis_breaks(job, steps, opts['axis_break'], P, lay, axis_mark=bool(fm and fm['broken']))
    # ---- axes
    ap = P.get('axis')
    pl, ptop, pw, ph = lay['plot']
    if ap and ('axis_line' in opts or ticks):
        C.line(job, [(pl, yz), (pl + pw, yz)], ap, 'axis')
    if ticks:
        tick_st = C.label_style((C.labels_for(ch, 'axis_tick') or [None])[0], st)
        tp = P.get('tick')
        tl = WL.TICK_LEN if tp else 0.0
        if ap:
            C.line(job, [(pl, Y(ticks[-1][0])), (pl, Y(ticks[0][0]) if ticks[0][0] > 0 else ptop + ph)], ap, 'axis')
        for v, t in ticks:
            y = Y(fm['vz']) if (fm and fm['broken'] and v == 0) else Y(v)
            if tp:
                C.line(job, [(pl, y), (pl - tl, y)], tp, 'tick')
            put_r(job, t, pl - tl - WL.TICK_GAP, y - WL.mid_top(tick_st), tick_st, 'axis')
    # ---- labels above / below bars
    occupied = []
    for s, l in zip(steps, lv):
        if s['top']:
            ls = C.label_style(s['top'], st)
            lines = _lines(s['top'])
            down = s['kind'] == '-' or s['neg']
            if down and not s['below']:
                # a down bar labelled through stack_top: below the bar
                y = _clear_axis(ch, s['y_bot'] + WL.BELOW_GAP, len(lines) * pitch(ls), yz)
                for k, t in enumerate(lines):
                    occupied.append(put_c(job, t, s['cx'] + 0, y + k * pitch(ls), ls, 'top'))
                lay['hang_bottom'] = max(lay.get('hang_bottom', 0.0), y + len(lines) * pitch(ls))
            else:
                ytop = s['y_top'] - top_gap(ls) - (len(lines) - 1) * pitch(ls)
                hh = (len(lines) - 1) * pitch(ls) + C.metrics(ls)[1] + C.metrics(ls)[2]      # layout box height (ascent + descent)
                if ch.get('_new') and ytop - 1.0 < yz < ytop + hh + 1.0 and s['y_top'] > yz - 0.5:
                    # new data: a bar whose top sits just under the zero line (a walk below zero: '$0.04M', '$0.0M'):
                    # its label would be crossed by the axis line, so it goes above that line, 2 pt clear
                    ytop = yz - 2.0 - hh
                for k, t in enumerate(lines):
                    occupied.append(put_c(job, t, s['cx'], ytop + k * pitch(ls), ls, 'top'))
                s['label_top'] = ytop
        if s['below']:
            ls = C.label_style(s['below'], st)
            y = _clear_axis(ch, s['y_bot'] + WL.BELOW_GAP, len(_lines(s['below'])) * pitch(ls), yz)
            for k, t in enumerate(_lines(s['below'])):
                occupied.append(put_c(job, t, s['cx'], y + k * pitch(ls), ls, 'below'))
            lay['hang_bottom'] = max(lay.get('hang_bottom', 0.0), y + len(_lines(s['below'])) * pitch(ls))
        if 'label_top' not in s:
            s['label_top'] = s['y_top'] - top_gap(st)
    # ---- segment labels (inside, else leader)
    lp = P.get('leader')
    for s in steps:
        outs = []
        for g in s['segs']:
            rec = g['label']
            if not rec:
                continue
            ls = C.label_style(rec, st)
            lines = _lines(rec)
            x, y, w, h = g['rect']
            bwid = max(C.text_width(t, ls) for t in lines)
            if g.get('leader_only') and lp:
                outs.append(g)
            elif ch.get('_new') and not lp and not (bwid <= w - 2 and h >= WL.INSIDE_MIN_H * ls.size * len(lines)):
                continue                  # new data (short form): a segment label that does not fit is left out (B1)
            elif (bwid <= w - 2 and h >= WL.INSIDE_MIN_H * ls.size * len(lines)) or not lp:
                y0 = y + h / 2.0 - WL.mid_top(ls) - (len(lines) - 1) * pitch(ls) / 2.0
                for k, t in enumerate(lines):
                    put_c(job, t, x + w / 2.0, y0 + k * pitch(ls), ls, 'seg')
            else:
                outs.append(g)
        if outs:
            WL.leader_stack(job, s, outs, lp, st)
    # ---- categories (+ x-axis title found among category lines)
    cat_bottom = WL.categories(job, ch, steps, lay, st)
    # ---- data rows
    rows_bottom = WL.data_rows(job, ch, steps, lay, st, cat_bottom)
    # ---- axis title(s)
    WL.axis_titles(job, ch, lay, st, rows_bottom)
    # ---- arrows / annotations left over
    WL.arrows(job, ch, steps, lv, rest, P, lay, st)
    WL.free_annotations(job, ch, steps, rest, lay, st)
    # ---- legend (new data: a row under the category names, outside the plot)
    try:
        lay['below_y'] = max(v for v in (cat_bottom, rows_bottom) if isinstance(v, (int, float)))
    except ValueError:
        pass
    WL.legend(job, ch, steps, lay, st)
    # ---- group labels (text rows)
    WL.group_labels(job, ch, steps, lay, st)


# ------------------------------------------------------------------------------------------------ CLI
def main(argv):
    """python src/gen/waterfall.py <chart.json> [more.json ...] [--out deck.pptx] [--render]
    Each file is the short input of waterfall_simple.py (has "steps"), a list of such inputs, or one slide record in the
    gen_data shape (title/subtitle/source + charts[]); title, subtitle and source may be plain strings. One slide per
    chart input. Writes PROTO/gen/waterfall_cli.pptx (overwritten; never the picture-test deck) or --out (refused under
    the user's tester folder); with --render the slides are rendered under the shared render lock next to the deck
    (<deck folder>/<deck name>/slideNNN.png). An input with no chart is an error (exit 1)."""
    import json, subprocess, glob
    out_deck = None
    if '--out' in argv:
        k = argv.index('--out')
        out_deck = argv[k + 1]
        argv = argv[:k] + argv[k + 2:]
    files = [a for a in argv if not a.startswith('--')]
    pages = []
    for f in files:
        d = json.load(open(f, encoding='utf-8-sig'))           # utf-8-sig: a file saved with a BOM reads too
        if isinstance(d, dict) and isinstance(d.get('slides'), list):
            d = d['slides']
        for pg in (d if isinstance(d, list) else [d]):
            if not isinstance(pg, dict) or not ('steps' in pg or pg.get('charts')):
                print('input error: %s holds an item that is neither a short input (with "steps") nor a slide record '
                      '(with "charts"): %r' % (f, str(pg)[:80]))
                sys.exit(1)
            if 'steps' in pg:                                   # the short human input (waterfall_simple.py)
                import waterfall_simple as WS
                if not isinstance(pg['steps'], list) or len(pg['steps']) < 2:
                    print('input error: "steps" must be a list of at least two steps (nothing built)')
                    sys.exit(1)
                try:
                    pg = WS.expand(pg)
                except (ValueError, TypeError, KeyError) as ex:
                    print('input error: %s (nothing built)' % ex)
                    sys.exit(1)
            pages.append(pg)
    if not pages or not any(pg.get('charts') for pg in pages):
        print('input error: no chart in %s (nothing built)' % (', '.join(files) or 'the arguments'))
        sys.exit(1)
    prs = C.new_deck()
    for pg in pages:
        for t in ('title', 'subtitle'):
            if isinstance(pg.get(t), str):
                pg[t] = dict(paras=[dict(runs=[dict(text=pg[t])])], text=pg[t])
        if isinstance(pg.get('source'), str):               # gallery source style: Century Gothic 9 pt
            pg['source'] = dict(paras=[dict(runs=[dict(text=pg['source'], rPr={'sz': '900'}, latin='Century Gothic')])],
                                text=pg['source'])
        pg.setdefault('slide', 0)
        sl = C.add_slide(prs, pg.get('layout') or 'slideLayout11.xml')
        C.furniture(sl, pg)
        for ch in pg.get('charts', []):
            build(prs, C.Job(slide=sl, box_emu=C.chart_box(ch), chart=ch, page=pg))
    os.makedirs(C.GEN_PROTO, exist_ok=True)
    deck = out_deck or os.path.join(C.GEN_PROTO, FAMILY + '_cli.pptx')
    if os.path.abspath(deck).lower().replace('/', os.sep).startswith(os.path.join('c:' + os.sep, 'users', 'example-user', 'tester')):
        print('refused: no deck under the tester folder (user rule); choose another --out')
        sys.exit(2)
    prs.save(deck)
    print('built %d slide(s) -> %s' % (len(pages), deck))
    if '--render' in argv:
        from render_lock import RenderLock
        out = os.path.splitext(os.path.abspath(deck))[0]          # the PNGs go next to the deck (<deck name>/slideNNN.png)
        os.makedirs(out, exist_ok=True)
        for f in glob.glob(os.path.join(out, 'slide*.png')):
            os.remove(f)
        with RenderLock(owner=FAMILY + '_cli', timeout=90):
            r = subprocess.run(['powershell', '-NoProfile', '-ExecutionPolicy', 'Bypass', '-File',
                                os.path.join(C.W, 'scripts', 'render_pptx.ps1'), '-Pptx', deck, '-OutDir', out],
                               stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, timeout=100)
        if r.returncode:
            print('render failed or blocked (exit %d): close the reference tool Welcome dialog by hand' % r.returncode)
            sys.exit(4)
        print('rendered ->', out)


if __name__ == '__main__':
    main(sys.argv[1:])
