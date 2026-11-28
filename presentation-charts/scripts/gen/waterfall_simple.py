"""src/gen/waterfall_simple.py - the short, human input for the waterfall family, expanded to the gen_data page shape.

    python src/gen/waterfall.py chart.json [--render]       (waterfall.py calls expand() when the file has "steps")

A user (or the skill) writes this; the builder never needs EMF positions or label offsets. Keys (all optional except steps):

  title, subtitle, source      plain strings
  chart_type                   "waterfall" (default) | "waterfall_horizontal"
  box_pt                       [x, y, w, h] of the chart on the slide, default [36, 138, 648, 360]
  font, label_pt               default ARIAL, 10
  number_format                {prefix, suffix, decimals, thousands (","), sign ("+" shows + on ups)}; default none, 0 decimals.
                               a label whose non-zero value would print as 0 / -0 gets just enough decimals to show
                               it ("decimals_exact": true keeps decimals as given)
  colors                       {total, subtotal, up, down} hex; default the gallery's 3B4254 / 6E7A9C / A9CF41 / FF9C52
  steps                        [{name, value, kind, color, segments}]
      kind   start | up | down | subtotal | end ; default: first = start, last = end, else up when value >= 0 else down.
             A start, subtotal or end without a value takes the running level.
      value  signed for up and down (a down step may be written -22 or 22); the level for start / subtotal / end.
      segments  [{name, value, color}] makes a stacked step (bottom-up); its value is their sum.
  segment_labels               "value" | "pct" | "name" | "name_value": a label inside every stacked segment
  axis                         true: value axis with ticks on the left; false (default): no axis, values on the bars
  axis_title                   text above the axis (horizontal: none)
  axis_floor                   a number F: the value axis starts at F, not zero (vertical only). start / subtotal / end bars
                               are drawn from F up to their level; values stay the true levels.
  axis_break                   true: a broken scale. With "axis": true and axis_floor, a broken value axis (a "0" tick,
                               a stub, break marks on the axis and on the total bars, as gallery slide 169). Without an
                               axis: total bars are shortened and marked when the floating bars sit high above zero.
  line_pt                      pen width of axis, ticks, connectors, separators and break marks, default 1.27
  axis_line                    true (default): the category axis line
  connectors                   true (default): dashed lines between steps
  arrow                        true: bracket arrow first total -> last total labelled with the growth %; or {"text": "+18%"}
  legend                       true: legend of the segment names (stacked steps)
  options                      raw gen_data options merged in last (plot_area, bar_gap, axis_break, data_rows, ...)
"""
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import common as C  # noqa: E402

DEFAULT_COLORS = dict(total='3B4254', subtotal='6E7A9C', up='A9CF41', down='FF9C52')
LETTER = dict(start='S', up='+', down='-', subtotal='T', end='E')


def _sty(font, pt):
    return {'font': font, 'size_pt': float(pt), 'bold': False, 'italic': False, 'underline': False, 'color': '000000',
            'angle_deg': 0.0}


def _levels(steps):
    """(kinds, values) of the steps: the kind of every step and the level / signed delta it carries."""
    n = len(steps)
    kinds, vals = [], []
    level = 0.0
    num = lambda x: isinstance(x, (int, float)) and not isinstance(x, bool) and x == x and abs(x) != float('inf')
    for i, s in enumerate(steps):
        if not isinstance(s, dict):
            raise ValueError('step %d must be an object {name, value, ...}, got %r' % (i + 1, s))
        k = s.get('kind') or ('start' if i == 0 else 'end' if i == n - 1 else None)
        v = s.get('value')
        nm = s.get('name') or 'step %d' % (i + 1)
        if s.get('segments'):
            bad = [g for g in s['segments'] if not num(g.get('value'))]
            if bad:
                raise ValueError('step %r: segment %r has a missing or non-numeric value (%r); a chart with missing values '
                                 'is not drawn' % (nm, bad[0].get('name'), bad[0].get('value')))
            sg = [g['value'] for g in s['segments'] if g['value'] != 0]
            if any(x < 0 for x in sg) and any(x > 0 for x in sg):
                # a stacked bar is drawn segment on segment, all one way; a negative part inside a positive stack
                # would draw a bar taller than its own total (critic round 3: 80 + 60 + 10 - 19 drawn to 169, label 131)
                raise ValueError('step %r: stacked segments mix positive and negative values (%s); a stacked step must have '
                                 'segments of one sign. Give the negative part as its own down step, or net it into a '
                                 'segment' % (nm, ', '.join('%s %g' % (g.get('name') or '?', g['value']) for g in s['segments'])))
            v = sum(g['value'] for g in s['segments'])
        elif v is not None and not num(v):
            raise ValueError('step %r: value %r is not a number' % (nm, v))
        if v is None and (k in ('up', 'down') or k is None or (k == 'start' and i == 0)):
            # only a subtotal / end (or a later start) may leave its value out: it is the running level
            raise ValueError('step %r (%s) has no value; give every step value (a subtotal or end may be left out and '
                             'takes the running level)' % (nm, k or 'step'))
        if k is None:
            k = 'up' if (v or 0) >= 0 else 'down'
        if k in ('start', 'subtotal', 'end'):
            v = level if v is None else float(v)
            level = v
        else:
            v = abs(float(v)) if k == 'down' else float(v)
            if k == 'up' and v < 0:
                k, v = 'down', abs(v)
            level += v if k == 'up' else -v
        kinds.append(k)
        vals.append(v)
    return kinds, vals


def _floor_ticks(F, hi):
    """nice ticks that START at F (an axis floor) and cover hi: F, F + step, ... with F a multiple of the step if possible."""
    span = max(hi - F, 1e-9)
    best = None
    for e in range(-3, 12):
        for m in (1, 2, 2.5, 5):
            step = m * 10.0 ** e
            if span / step <= 7 and (best is None or step < best[0]):
                ok = abs(F / step - round(F / step)) < 1e-9
                if ok or best is None:
                    best = (step, ok)
        if best and best[1]:
            break
    step = best[0]
    n = int(math.ceil(span / step - 1e-9))
    return [round(F + k * step, 10) for k in range(n + 1)]


def _fv(v, fmt):
    """a value label: the number format as given, with just enough decimals that a non-zero value never prints as 0 / -0
    (a 0.4 step in a 0-decimal chart prints 0.4; the other labels keep their decimals). decimals_exact keeps it as given."""
    d = int(fmt.get('decimals') or 0)
    if not fmt.get('decimals_exact') and v:
        while d < 4 and round(abs(v), d) == 0:
            d += 1
    return C.fmt_value(half_up(v, d), dict(fmt, decimals=d))


def half_up(v, d):
    """v rounded half away from zero to d decimals, as the reference tool / PowerPoint / Excel print it (55.25 -> 55.3; Python's
    round() gives 55.2). common.fmt_value rounds half to even; it gets the already rounded value."""
    from decimal import Decimal, ROUND_HALF_UP
    try:
        return float(Decimal(repr(float(v))).quantize(Decimal(1).scaleb(-d), rounding=ROUND_HALF_UP))
    except Exception:
        return v


MAX_CAT_LINES = 4          # wrap to 4 lines before the text shrinks (the gallery wraps names; it never prints 7 pt)
MIN_CAT_PT = 7.0          # below 8 pt only when a single word is wider than its column


def _cut(t, st, width):
    """t shortened with an ellipsis until it fits width."""
    if C.text_width(t, st) <= width:
        return t
    while len(t) > 1 and C.text_width(t + '…', st) > width:
        t = t[:-1]
    return t.rstrip() + '…'


def _wrap_cut(name, st, width):
    """name wrapped to width in at most MAX_CAT_LINES lines; a word wider than the column or a 4th line is cut."""
    lines = C.wrap(name, st, width) if name else ['']
    if len(lines) > MAX_CAT_LINES:
        lines = lines[:MAX_CAT_LINES - 1] + [' '.join(lines[MAX_CAT_LINES - 1:])]
    return [_cut(l_, st, width) for l_ in lines]


def _fit_names(names, font, pt, width):
    """(size, number of names cut): the largest size from pt down to MIN_CAT_PT (0.5 pt steps) at which every string name
    wraps into MAX_CAT_LINES lines that fit width."""
    names = [n_ for n_ in names if isinstance(n_, str) and n_]
    size = pt
    while True:
        st = C.TextStyle(face=font, size=size)
        ok = all(len(C.wrap(n_, st, width)) <= MAX_CAT_LINES and all(C.text_width(l_, st) <= width for l_ in C.wrap(n_, st, width))
                 for n_ in names)
        if ok or size <= MIN_CAT_PT:
            break
        size -= 0.5
    st = C.TextStyle(face=font, size=size)
    cut = 0 if ok else sum(1 for n_ in names if _wrap_cut(n_, st, width) != C.wrap(n_, st, width))
    return size, cut


def expand(sp):
    font = (sp.get('font') or 'ARIAL').upper()
    pt = float(sp.get('label_pt') or 10)
    horizontal = sp.get('chart_type') == 'waterfall_horizontal'
    col = dict(DEFAULT_COLORS, **(sp.get('colors') or {}))
    steps = sp['steps']
    n = len(steps)
    kinds, vals = _levels(steps)
    fmt = dict(sp.get('number_format') or {})
    bw = (sp.get('box_pt') or [36, 138, 648, 360])[2]
    pitch = bw * (0.786 if sp.get('axis') else 0.954) / max(1, n if not horizontal else 1)
    tst = C.TextStyle(face=font, size=pt)
    # category names: a string is word-wrapped to the column pitch, a list is used line for line. Names that do not fit
    # in 4 lines at the label size shrink (to 8 pt at least); what still does not fit is cut with an ellipsis (warning).
    cat_pt = pt
    if not horizontal:
        cat_pt, cut = _fit_names([s_.get('name', '') for s_ in steps], font, pt, 0.92 * pitch)
        if cat_pt < pt:
            print('warning: category names shrunk from %g to %g pt to fit %d columns' % (pt, cat_pt, n))
        if cut:
            print('warning: %d category name(s) cut with an ellipsis (no room even at %g pt)' % (cut, MIN_CAT_PT))
    cst = C.TextStyle(face=font, size=cat_pt)
    # horizontal: a name longer than a quarter of the chart width wraps (the vertical form wraps to the column pitch)
    hcap = 0.25 * bw
    ls = lambda s: ((_wrap_cut(s, cst, 0.92 * pitch) if not horizontal else
                     (C.wrap(s, cst, hcap) if C.text_width(s, cst) > hcap else [s])) if isinstance(s, str) else list(s))
    if len(str(sp.get('title') or '')) > 42:
        print('warning: title is %d characters; the gallery title line holds about 42 and a longer one wraps into the '
              'subtitle' % len(sp['title']))

    seq = ''.join(LETTER[k] for k in kinds)

    stacks, cat, top, ann, seglab, legend = [], [], [], [], [], []
    seen_series = {}
    fv = lambda v: _fv(v, fmt)
    for i, (s, k, v) in enumerate(zip(steps, kinds, vals)):
        sid = 's%d' % i
        default = col['total'] if k in ('start', 'end') else col['subtotal'] if k == 'subtotal' else col['up'] if k == 'up' else col['down']
        segs = []
        for j, g in enumerate(s.get('segments') or [dict(value=v, color=s.get('color') or default)]):
            gid = '%s_%d' % (sid, j)
            if s.get('segments') and not g.get('color'):
                # a stacked step: each series keeps one colour from the gallery series palette (first series = the
                # total colour, then the reference-tool ramp), so the segments and the legend can be told apart
                nm_ = g.get('name') or ('#%d' % j)
                if nm_ not in seen_series:
                    pal = [default] + [c_ for c_ in C.DEFAULT_SERIES if c_.upper() != default.upper()]
                    seen_series[nm_] = pal[len(seen_series) % len(pal)].upper()
                g = dict(g, color=seen_series[nm_])
            segs.append({'id': gid, 'value': (-1 if (k in ('start', 'subtotal', 'end') and v < 0) else 1) * abs(float(g['value'])), 'color': (g.get('color') or default).upper(),
                         'series': g.get('name')})
            if g.get('name') and g['name'] not in seen_series:
                seen_series[g['name']] = (g.get('color') or default).upper()
            if s.get('segments') and sp.get('segment_labels'):
                tot = sum(abs(x['value']) for x in s['segments']) or 1.0
                what = sp['segment_labels']
                parts = []
                if 'name' in what and g.get('name'):
                    parts.append(g['name'])
                if 'value' in what:
                    parts.append(fv(abs(g['value'])))
                if what == 'pct':
                    parts.append(C.fmt_pct(abs(g['value']) / tot, {}))
                sst = _sty(font, pt)
                sst['color'] = C.text_color((g.get('color') or default).upper())      # white on a dark segment
                seglab.append({'target': gid, 'lines': [' '.join(parts)] if what != 'name_value' else parts,
                               'style': sst})
        stacks.append({'id': sid, 'segments': segs})
        cat.append({'target': sid, 'lines': ls(s.get('name', '')) or [''], 'style': _sty(font, cat_pt)})
        if k == 'down' or (k in ('start', 'subtotal', 'end') and v < 0):      # labels below the bar
            ann.append({'lines': [fv(-v if k == 'down' else v)], 'anchor': {'near_stack': sid},
                        'style': _sty(font, pt)})
        else:
            txt = fv(v)
            top.append({'target': sid, 'lines': [txt], 'style': _sty(font, pt)})
    labels = {'category': cat, 'stack_top': top, 'annotation': ann}
    if seglab:
        labels['segment'] = seglab
    opts = {'steps': {'seq': seq}}
    if sp.get('connectors', True):
        opts['connectors'] = {'count': n - 1}
    if sp.get('axis_line', True):
        opts['axis_line'] = {'count': 1}
    if sp.get('axis_title') and not horizontal:
        labels['axis_title'] = [{'lines': [sp['axis_title']] if isinstance(sp['axis_title'], str) else list(sp['axis_title']), 'style': _sty(font, pt)}]
        opts['axis_title'] = {'count': 1}
    ar = sp.get('arrow')
    if ar and not horizontal:
        tot = [v for k, v in zip(kinds, vals) if k in ('start', 'end', 'subtotal')]
        txt = (ar.get('text') if isinstance(ar, dict) else None)
        if txt is None and len(tot) >= 2 and tot[0]:
            # change in % of the first total's size: (end - start) / |start| (a fall from -$10M to -$27M is -170%, not +170%)
            pc = (tot[-1] - tot[0]) / abs(tot[0]) * 100.0
            txt = C.fmt_value(pc, {'decimals': 0 if abs(pc) >= 1 or pc == 0 else 1, 'suffix': '%', 'sign': '+'})
        opts['arrows'] = {'count': 1, 'colors': ['000000'], 'first_last': True}
        ann.append({'lines': [txt or ''], 'style': _sty(font, pt)})
    if sp.get('legend') and seen_series:
        labels['legend'] = [{'lines': ['   ' + nm], 'anchor': {'swatch_color': c}, 'style': _sty(font, pt)}
                            for nm, c in seen_series.items()]
        opts['legend'] = {'count': 1}
    if seglab:
        opts['labels_inside'] = {'count': len(seglab)}
    if horizontal:
        opts['labels_at_end'] = {'count': 1}
    lw = float(sp.get('line_pt') or 1.27)        # the gallery's most common pen width
    ch = {'chart_type': sp.get('chart_type') or 'waterfall', 'style': {'font': font, 'label_pt': pt}, '_new': True,
          'options': opts, 'stacks': stacks, 'labels': labels,
          'pens': [{'role': 'separator', 'color': 'FFFFFF', 'width_pt': lw, 'dash': 'solid'},
                   {'role': 'connector', 'color': '000000', 'width_pt': lw, 'dash': 'dash'},
                   {'role': 'axis', 'color': '000000', 'width_pt': lw, 'dash': 'solid'},
                   {'role': 'tick', 'color': '000000', 'width_pt': lw, 'dash': 'solid'},
                   {'role': 'break_mark', 'color': '000000', 'width_pt': lw, 'dash': 'solid'},
                   {'role': 'bracket_arrow', 'color': '000000', 'width_pt': max(lw, 1.5), 'dash': 'solid'}]}
    if horizontal:
        ch['orientation'] = 'h'
    x, y, w, h = sp.get('box_pt') or [36, 138, 648, 360]
    ch['placement_emu'] = [int(x * 12700), int(y * 12700), int(w * 12700), int(h * 12700)]
    floor = sp.get('axis_floor')
    brk = bool(sp.get('axis_break')) and not horizontal
    lv_hi, lv_lo, lv = 0.0, 0.0, 0.0
    levels = []
    for k, v in zip(kinds, vals):
        lv = v if k in ('start', 'subtotal', 'end') else lv + (v if k == 'up' else -v)
        levels.append(lv)
        lv_lo, lv_hi = min(lv_lo, lv), max(lv_hi, lv)
    if floor is not None and not horizontal:
        floor = float(floor)
        if min(levels) < floor:
            raise ValueError('axis_floor %g is above the lowest level %g: bars would be drawn below the axis' % (floor, min(levels)))
        opts['axis_min_nonzero'] = {'min': floor}
    tot_idx = [i for i, k in enumerate(kinds) if k in ('start', 'subtotal', 'end')]
    if floor is not None and not brk and not sp.get('axis') and not horizontal:
        # no axis to show the floor: mark the total bars as cut (zigzag), as the gallery does on a broken scale
        opts['axis_break'] = {'count': len(tot_idx), 'style': 'zigzag', 'on': [{'step': i} for i in tot_idx]}
    if brk:
        if sp.get('axis') and floor is not None:
            opts['axis_break'] = {'count': len(tot_idx), 'style': 'zigzag', 'on': [{'step': i} for i in tot_idx]}
        else:
            opts['axis_break'] = {'count': len(tot_idx), 'style': 'zigzag', 'on': [{'step': i} for i in tot_idx],
                                  'true_values': True}
    if sp.get('axis') and not horizontal:
        # the gallery prints the unit (prefix and suffix) on the top tick only: $1,500M over 1,000 / 500 / 0
        tfmt = dict(fmt, sign='')
        plain = dict(tfmt, prefix='', suffix='')
        if floor is not None:
            tk = _floor_ticks(floor, lv_hi)
            if brk:
                tk = [0.0] + tk
        else:
            # tick values: nice ticks from 0 (or from the lowest running level when a bar goes negative) to the highest level
            tk = C.nice_ticks(lv_lo, lv_hi)
        ch['value_axis'] = {'ticks': [{'value': t, 'text': C.fmt_value(t, tfmt if k == len(tk) - 1 else plain)}
                                      for k, t in enumerate(tk)]}
        if brk and floor is not None:
            ch['value_axis']['scale'] = 'broken'
        opts['value_axis_y'] = [{'n': len(tk)}]
    for k, v in (sp.get('options') or {}).items():
        opts[k] = v
    page = {'title': sp.get('title') or '', 'subtitle': sp.get('subtitle') or '', 'source': sp.get('source') or '',
            'charts': [ch]}
    return page
