"""src/gen/line_area_expand.py - turn the SIMPLE user spec of a line / area chart into the full record line_area.build draws.

A user gives categories, series (name, values, optional colour) and a few options. This module fills in everything the
gallery draws around them: value axis ticks from the data, number formats, series names at the right end or inside the
areas, a legend, value labels at points, a CAGR column, a totals row. A record that already holds the full fields
(`series[].end_label`, `value_axis.ticks`, ...) is left as it is: only what is missing is added.

Simple spec (all keys optional except chart_type, categories, series):
{
 "chart_type": "line" | "area_stacked" | "area_100",
 "style": {"font": "ARIAL", "label_pt": 10},
 "categories": ["2019", "2020", ...],
 "series": [{"name": "Coal", "values": [..], "color": "3B4254", "dash": "dash", "width_pt": 2.5, "marker": true}],
 "format": {"prefix": "$", "suffix": "M", "decimals": 1, "thousands": ","},       value format of ticks, labels, totals
 "labels": "right" | "inside" | "legend_right" | "legend_bottom" | "none",         series names (line: right, area: inside)
 "value_axis": {"show": true, "gridlines": false, "ticks": [{"value": 0, "text": "0"}, ...]},    or "show": false
 "axis_title": "text", "x_axis_title": "text", "chart_title": "text",              or {"text": "..", "dx": 0, "dy": 0}: offset in pt
 "point_labels": "none" | "last" | "first_last" | "all",                           line charts: the value at points
 "cagr": true | {"header": "CAGR", "decimals": 1},                                 side column, first to last category
 "data_rows": [{"caption": ["Total"], "cells": ["10", "12", ...]}] | "totals",      rows under the category row
 "diffs": [...], "ref_lines": [...], "annotations": [...]                           pass-through, see the type doc
}
"""
import os, sys, math
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import common as C                    # noqa: E402

def palette(k):
    """series colour k: the 7 gallery default colours first, then the dark (index 3), light (0) and darkest (4) shades of each
    the reference tool ramp, so up to 28 series stay distinguishable."""
    base = list(C.DEFAULT_SERIES)
    order = ('lime', 'cyan', 'slate', 'orange', 'coral', 'mint', 'grey')
    for idx in (3, 0, 4):
        base += [C.RAMPS[n][idx] for n in order]
    return base[k % len(base)]


KNOWN_LABELS = ('right', 'inside', 'legend_right', 'legend_bottom', 'none')


def _lines(x):
    if x is None:
        return None
    if isinstance(x, dict):
        return x
    return {'lines': list(x) if isinstance(x, (list, tuple)) else [str(x)]}


def _wrap_name(name, st, width_pt):
    if C.text_width(name, st) <= width_pt:
        return [name]
    try:
        return C.wrap(name, st, width_pt)[:3]
    except Exception:
        return [name]


def _one_line(name, st, width_pt):
    if C.text_width(name, st) <= width_pt:
        return [name]
    t = name
    while len(t) > 1 and C.text_width(t + '…', st) > width_pt:
        t = t[:-1].rstrip()
    return [t + '…']


def _thin(cats, st, plot_w):
    """label every k-th category so the labels do not touch (gallery: every label shown if it fits)."""
    n = len(cats)
    if n < 2:
        return 1
    step = plot_w / (n - 1)
    need = max(C.text_width(str(c), st) for c in cats) + 6.0
    return max(1, int(math.ceil(need / step)))


def _show_idx(cats, st, plot_w):
    """indices of the category labels to print, or None for all. Evenly spaced and always the FIRST and the LAST category
    (a chart whose last category has no name is unreadable); no two labels touch."""
    n = len(cats)
    k = _thin(cats, st, plot_w)
    if k <= 1 or n < 3:
        return None
    idx = list(range(0, n, k))                   # every k-th from the first ...
    if len(idx) > 1 and idx[-1] != n - 1:
        idx[-1] = n - 1                          # ... and the last category replaces the last of them (gap k .. 2k - 1)
    return idx


def _thin_cells(cells, st, plot_w):
    idx = _show_idx(cells, st, plot_w)
    if idx is None:
        return list(cells)
    keep = set(idx)
    return [c if i in keep else '' for i, c in enumerate(cells)]


def fv(v, f=None):
    """format a value for display: `format.scale` multiplies first (0.012 with scale 100 and suffix % shows 1.2%), and a
    value that rounds to zero never shows a minus sign ('-0.0%')."""
    f = dict(f or {})
    sc = float(f.pop('scale', 1) or 1)
    x = v * sc
    txt = C.fmt_value(x, f or None)
    if x < 0 and not any(ch in '123456789' for ch in txt):
        txt = C.fmt_value(0.0, f or None)
    return txt


def diff_at(d, n, w_pt):
    """category position of a change arrow, from its discrete options: at the `to` point (default), or `"side": "right"` for
    beside it (about 14 pt, never less than 0.3 of a category). A user may also give `at` (a category position) directly."""
    if d.get('at') is not None:
        return float(d['at'])
    to = float(d['to'])
    if d.get('side') == 'right':
        step = max(w_pt * 0.72 / max(n - 1, 1), 1.0)
        return to + max(0.3, 14.0 / step)
    return to


def auto_format(series, scale=1.0):
    """number format from the data when the user gives none: integers stay integers, small numbers keep decimals."""
    vals = [v * scale for d in series for v in d['values'] if v is not None]
    if not vals:
        return {}
    mx = max(abs(v) for v in vals)
    if all(abs(v - round(v)) < 1e-9 for v in vals):
        dec = 0
    else:
        dec = 0 if mx >= 100 else (1 if mx >= 10 else 2)
    return {'decimals': dec, 'thousands': ',' if mx >= 1000 else ''}


def normalize(rec, w_pt=648.0, h_pt=384.0):
    """returns a NEW full record (the input is not changed). w_pt / h_pt: the chart box in pt (decides whether series names fit)."""
    r = dict(rec)
    ctype = r.get('chart_type')
    if ctype not in ('line', 'area_stacked', 'area_100'):
        raise ValueError("chart_type must be 'line', 'area_stacked' or 'area_100', got %r" % (ctype,))
    cats = [str(c) for c in (r.get('categories') or [])]
    ser_in = r.get('series') or []
    if not ser_in:
        raise ValueError('series: give at least one series {name, values}')
    n = max(len(s.get('values') or []) for s in ser_in)
    if n < 2:
        raise ValueError('a line or area needs at least 2 categories (points) per series, got %d' % n)
    if cats and len(cats) != n:
        raise ValueError('categories has %d entries but the longest series has %d values' % (len(cats), n))
    for s in ser_in:
        if len(s.get('values') or []) != n:
            raise ValueError("series '%s' has %d values, expected %d (one per category)" % (s.get('name', '?'), len(s.get('values') or []), n))
    area = ctype != 'line'
    stl = dict(r.get('style') or {})
    stl.setdefault('font', 'ARIAL')
    stl.setdefault('label_pt', 10.0)
    r['style'] = stl
    st = C.TextStyle(face=stl['font'].upper(), size=float(stl['label_pt']))
    fmt = dict(r.get('format') or {})
    user_dec = 'decimals' in fmt
    _sc = float(fmt.get('scale', 1) or 1)
    if _sc <= 0:
        raise ValueError('format.scale must be a positive number (100 turns fractions into percent)')
    if not fmt or 'decimals' not in fmt:
        _auto = auto_format(ser_in, _sc)
        for _k, _v in _auto.items():
            fmt.setdefault(_k, _v)
    mode = r.get('labels')
    if mode is None:
        mode = 'keep' if (r.get('series_labels') or r.get('legend')) else ('inside' if area else 'right')
    if mode != 'keep' and mode not in KNOWN_LABELS:
        raise ValueError("labels must be one of %s, got %r" % (', '.join(KNOWN_LABELS), mode))

    # ------------------------------------------------------------------ series
    ser = []
    for k, s in enumerate(ser_in):
        d = dict(s)
        d['name'] = str(d.get('name', 'Series %d' % (k + 1)))
        d['color'] = (d.get('color') or palette(k)).lstrip('#').upper()
        if not area:
            pen = dict(d.get('pen') or {})
            pen.setdefault('width_pt', float(d.pop('width_pt', 2.5)))
            if d.get('dash'):
                pen['dash'] = d.pop('dash')
            d['pen'] = pen
            if d.get('marker') is True:
                d['marker'] = {'shape': 'circle', 'size_pt': 6.0}
        ser.append(d)
    plot_w = max(120.0, w_pt * 0.72)

    # ------------------------------------------------------------------ series names
    if mode == 'right' and any(diff_at(d_, n, w_pt) >= n - 1 - 0.05 for d_ in (r.get('diffs') or [])) and 'labels' not in rec:
        mode = 'legend_bottom'              # a change arrow right of the last point would cross the series names there
        r['notes'] = list(r.get('notes') or []) + ["series names moved to a legend under the plot: the change arrow uses the right edge"]
    if mode == 'right':
        # series names beside the line ends. One line each when that is enough; names that must wrap use up to 3 lines; when the
        # names (with a small gap between them) are taller than the plot, they are cut to one line, and when even that is too
        # tall the names move to a legend (a crowded list of touching names is unreadable).
        pitch_ = C.line_pitch(st)
        gap_ = 0.3 * pitch_
        room_ = 0.66 * h_pt
        wrapped = [_wrap_name(d['name'], st, 0.18 * w_pt) for d in ser]
        need_ = sum(len(l_) * pitch_ + gap_ for l_ in wrapped)
        if need_ > room_:
            wrapped = [_one_line(d['name'], st, 0.27 * w_pt) for d in ser]
            need_ = len(ser) * (pitch_ + gap_)
            if need_ > room_:
                mode = 'legend_right'
                r['notes'] = list(r.get('notes') or []) + ['%d series names do not fit beside the lines: moved to a legend' % len(ser)]
            else:
                r['notes'] = list(r.get('notes') or []) + ['series names cut to one line so that %d names fit beside the lines' % len(ser)]
        if mode == 'right':
            r['series_labels'] = 'right'
            for d, l_ in zip(ser, wrapped):
                d.setdefault('end_label', {'lines': l_})
    if mode == 'legend_right' and not r.get('series_labels'):
        r.setdefault('legend', {'position': 'right', 'marker': 'square'})
        for d in ser:
            d.setdefault('legend', {'lines': [d['name']]})
    elif mode == 'inside':
        r['series_labels'] = 'inside'
        for d in ser:
            d.setdefault('inside_label', {'lines': _wrap_name(d['name'], st, 0.16 * w_pt)})
    elif mode == 'legend_right_':
        pass
    elif mode == 'legend_bottom':
        r.setdefault('legend', {'position': 'bottom', 'marker': 'line'})
        for d in ser:
            d.setdefault('legend', {'lines': [d['name']]})

    # ------------------------------------------------------------------ axes
    va = dict(r.get('value_axis') or {})
    show = va.pop('show', True)
    if not show:
        va.update(labels=False, line=False, tick_marks=False, ticks=[])
    else:
        va.setdefault('labels', True)
        va.setdefault('line', True)
        va.setdefault('tick_marks', True)
        if not va.get('ticks'):
            va['auto'] = True
            va.setdefault('format', {k_: v_ for k_, v_ in fmt.items() if user_dec or k_ != 'decimals'})   # tick decimals follow the tick step, not the data values
    if va.get('gridlines') is True:
        va['gridlines'] = {}
    elif va.get('gridlines') in (False, None):
        va.pop('gridlines', None)
    r['value_axis'] = va
    if cats:
        r['categories'] = cats
        xl = dict(r.get('x_labels') or {})
        if 'every' not in xl and 'show' not in xl:
            idx_ = _show_idx(cats, st, plot_w)
            if idx_ is None:
                xl['every'] = 1
            else:
                xl['show'] = idx_
        r['x_labels'] = xl
        xa = dict(r.get('x_axis') or {})
        xa.setdefault('line', True)
        xa.setdefault('tick_marks', True)
        xa.setdefault('tick_every', 1)
        r['x_axis'] = xa
    else:
        r['categories'] = [''] * n
    for key in ('axis_title', 'x_axis_title', 'chart_title'):
        if isinstance(r.get(key), (str, list)):
            r[key] = _lines(r[key])
        elif isinstance(r.get(key), dict) and 'lines' not in r[key] and r[key].get('text') is not None:
            # {"text": "...", "dx": 0, "dy": -2}: a title with a house-style offset in pt (dx right, dy down)
            t = dict(r[key])
            t.update(_lines(t.pop('text')))
            r[key] = t
        if isinstance(r.get(key), dict) and r[key].get('lines'):
            # a title wider than the chart wraps to at most 2 lines (a third is cut): it must not run out of the box
            tst_ = C.TextStyle(face=stl['font'].upper(), size=float(((r[key].get('style') or {}).get('size_pt')) or stl['label_pt']))
            lim_ = 0.78 * w_pt
            if len(r[key]['lines']) == 1 and C.text_width(r[key]['lines'][0], tst_) > lim_:
                ls_ = C.wrap(r[key]['lines'][0], tst_, lim_)
                if len(ls_) > 2:
                    ls_ = [ls_[0], _one_line(' '.join(ls_[1:]), tst_, lim_)[0]]
                    r['notes'] = list(r.get('notes') or []) + ['%s is longer than two lines: cut' % key]
                r[key] = dict(r[key], lines=ls_)

    # ------------------------------------------------------------------ value labels at points (lines)
    pl = r.get('point_labels')
    if isinstance(pl, str):
        if pl not in ('none', 'last', 'first_last', 'all'):
            raise ValueError("point_labels must be 'none', 'last', 'first_last' or 'all', got %r" % pl)
        r.pop('point_labels')
        if not area and pl != 'none':
            idx = {'last': [n - 1], 'first_last': [0, n - 1], 'all': list(range(n))}[pl]
            f = dict(fmt)
            for d in ser:
                vals = d['values']
                pls = dict(d.get('point_labels') or {})
                for j in idx:
                    if vals[j] is None or str(j) in pls:
                        continue
                    pls[str(j)] = {'text': fv(vals[j], f or None), 'pos': 'above'}
                d['point_labels'] = pls
    else:
        r.pop('point_labels', None)

    # ------------------------------------------------------------------ CAGR column
    cg = r.pop('cagr', None)
    if cg and not r.get('side_columns'):
        cg = {} if cg is True else dict(cg)
        dec = int(cg.get('decimals', 0 if n < 4 else 1))
        cells = {}
        for k, d in enumerate(ser):
            a, b = d['values'][0], d['values'][-1]
            if a is None or b is None or a <= 0 or b <= 0:
                cells[str(k)] = {'text': 'n/a'}
            else:
                g = (b / a) ** (1.0 / (n - 1)) - 1.0
                cells[str(k)] = {'text': C.fmt_pct(g, {'decimals': dec})}
        rng = '%s-%s' % (cats[0], cats[-1]) if cats else ''
        hdr = [{'text': cg.get('header', 'CAGR'), 'style': {'underline': True}}]
        if rng:
            hdr.append({'text': rng})
        r['side_columns'] = [{'kind': 'cagr', 'align': 'c', 'header': hdr, 'cells': cells}]

    # ------------------------------------------------------------------ rows under the categories
    dr = r.get('data_rows')
    if dr == 'totals':
        tot = [sum((d['values'][j] or 0.0) for d in ser) for j in range(n)]
        cells = [fv(t, fmt or None) for t in tot]
        r['data_rows'] = [{'caption': ['Total'], 'cells': _thin_cells(cells, st, plot_w), 'style': dict(stl, size_pt=stl['label_pt'])}]
    elif dr:
        rows = []
        for row in dr:
            row = dict(row)
            if isinstance(row.get('caption'), str):
                row['caption'] = [row['caption']]
            row['cells'] = _thin_cells([(c if isinstance(c, str) else fv(c, fmt or None)) for c in row.get('cells', [])], st, plot_w)
            rows.append(row)
        r['data_rows'] = rows
    r['series'] = ser
    return r
