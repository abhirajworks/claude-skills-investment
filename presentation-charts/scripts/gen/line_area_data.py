"""src/gen/line_area_data.py - user-level data of the gallery's line / area charts in the line_area schema.

WHY THIS FILE EXISTS (framework gap, see gen_status/line_area.md "Requests"): gen_data/slideNNN.json (extract_data.py,
read-only for builders) has no per-x values for area charts (it turns each area band into ONE stack segment), no values
for line charts without a value axis (46, 251), and no point index / series for the point labels. A user who asks
for a line or area chart gives exactly those things: categories, one value per category per series, which point gets
which label. This script recovers them the way extract_data recovers values (from the Rebuild Spec, inverted through
the value axis or the printed point labels) and writes ONLY user-level data (values, category indices, texts, styles,
pens, semantic positions such as 'above' / 'below' / 'right') into src/gen/line_area_series.py (DATA[(slide, chart)]).
No coordinate, size or plot box is written: everything the builder places comes from its own layout rules.

    python src/gen/line_area_data.py            # all family charts -> src/gen/line_area_series.py
    python src/gen/line_area_data.py 94 191     # print the records of these slides (no write)
"""
import os, sys, json, re, math, collections, pprint
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE); sys.path.insert(0, os.path.dirname(HERE))
import common as C                      # noqa: E402
import extract_data as X                # noqa: E402

FAMILY_TYPES = {'line', 'area_stacked', 'area_100'}
OUT = os.path.join(HERE, 'line_area_series.py')
STATS = []


def page(n):
    return json.load(open(os.path.join(C.GEN_DATA, 'slide%03d.json' % n), encoding='utf-8'))


def st_of(L):
    return dict(font=(L['font'] or 'ARIAL').upper(), size_pt=L['size_pt'], bold=bool(L['bold']), italic=bool(L['italic']),
                underline=bool(L['underline']), color=(L['color'] or '000000').upper())


def adv(L):
    return C.text_width(L['text'], C.TextStyle(face=(L['font'] or 'ARIAL').upper(), size=L['size_pt'], bold=L['bold'], italic=L['italic']))


def cx(L):          # centre of the ink advance
    return L['x'] + L['size_pt'] / 6 + adv(L) / 2


def base(L):
    return X._base(L)


def mid(L):         # visual middle of the string
    return base(L) - 0.35 * L['size_pt']


def blocks(labels):
    return X.group_blocks(labels)


def family_charts():
    cat = json.load(open(os.path.join(C.W, 'reference', 'catalog.json'), encoding='utf-8'))
    out = []
    for e in cat:
        n = e['slide']
        p = os.path.join(C.GEN_DATA, 'slide%03d.json' % n)
        if not os.path.exists(p):
            continue
        pg = page(n)
        for k, ch in enumerate(pg.get('charts', [])):
            if ch.get('chart_type') in FAMILY_TYPES:
                out.append((n, k))
    return out


def plot_of(ch, pts_all):
    """the plot box of the ORIGINAL (recovery only: used to invert positions into data space, never written)."""
    ax = [l for l in ch['lines'] if l['role'] == 'axis']
    hz = [l for l in ax if abs(l['pts'][0][1] - l['pts'][-1][1]) < 0.01]
    vt = [l for l in ax if abs(l['pts'][0][0] - l['pts'][-1][0]) < 0.01]
    xs = [p[0] for p in pts_all]
    L = min(xs) if xs else None
    R = max(xs) if xs else None
    B = hz[0]['pts'][0][1] if hz else None
    T = min(vt[0]['pts'][0][1], vt[0]['pts'][-1][1]) if vt else None
    if B is None:
        tk = [l for l in ch['lines'] if l['role'] == 'tick' and abs(l['pts'][0][0] - l['pts'][1][0]) < 0.01]
        if tk:
            B = min(tk[0]['pts'][0][1], tk[0]['pts'][1][1])
        gr = [l for l in ch['lines'] if l['role'] == 'grid']
        if gr:
            B = max(l['pts'][0][1] for l in gr)
    if T is None:
        gr = [l for l in ch['lines'] if l['role'] == 'grid']
        yt = [l for l in ch['lines'] if l['role'] == 'tick' and abs(l['pts'][0][1] - l['pts'][1][1]) < 0.01]
        ys = [l['pts'][0][1] for l in gr + yt]
        if ys:
            T = min(ys)
    return L, T, R, B


def recover(n, k):
    pg = page(n)
    gch = pg['charts'][k]
    spec = X.load_spec(n)
    ch = spec['charts'][k]
    ctype = gch['chart_type']
    labels = [L for L in ch['labels'] if L['role'] != 'blank' and L['text'].strip()]
    used = set()
    rec = dict(chart_type=ctype, style=dict(font=gch['style']['font'], label_pt=gch['style']['label_pt']))
    # ------------------------------------------------------------ series geometry (recovery only)
    if ctype == 'line':
        sl = [l for l in ch['lines'] if l['role'] == 'series']
        polys = [[tuple(p) for p in l['pts']] for l in sl]
    else:
        segs = [g for s in ch['stacks'] for g in s['segments']]
        segs = sorted(segs, key=lambda g: -(g['rect'][1] + g['rect'][3]))      # bottom band first
        polys = []
        for g in segs:
            P = g['subpaths'][0]['pts']
            top, i = [], 0
            while i < len(P) and (i == 0 or P[i][0] > P[i - 1][0] + 0.05):
                top.append(tuple(P[i])); i += 1
            polys.append(top)
    allpts = [p for P in polys for p in P]
    L0, T0, R0, B0 = plot_of(ch, allpts)
    npts = max(len(P) for P in polys)
    xs = sorted({round(p[0], 1) for P in polys for p in P})
    step = (R0 - L0) / (npts - 1) if npts > 1 else 1.0

    def xi(x):          # x position -> category index (float)
        return (x - L0) / step

    # value axis (y)
    va = gch.get('value_axis')
    fit = (ch.get('value_axis') or {}).get('fit')
    pos_of_val = None
    if va and fit:
        fa, fb = fit['a'], fit['b']
        val = lambda y: fa * y + fb
    else:
        val = None
    # ------------------------------------------------------------ series values
    series = []
    if ctype == 'line':
        rd = {i: d for i, d in enumerate(gch.get('lines_data') or [])}
        for i, (l, P) in enumerate(zip(sl, polys)):
            vals = [None] * len(P)
            yv = (rd.get(i) or {}).get('y_values') or []
            if yv and all(v is not None for v in yv):
                vals = [round(v, 6) for v in yv]
            series.append(dict(name=None, color=l['color'].upper(), values=vals,
                               pen=dict(width_pt=l['width_pt'], dash=l['dash'], dash_pattern=l.get('dash_pattern')), _P=P))
    else:
        prev = None
        for g, P in zip(segs, polys):
            tops = [val(p[1]) for p in P]
            vals = [round(t - (prev[j] if prev else 0.0), 6) for j, t in enumerate(tops)]
            prev = tops
            series.append(dict(name=None, color=g['fill'].upper(), values=vals, _P=P))
    # ------------------------------------------------------------ point labels (lines): nearest vertex
    numeric = re.compile(r'^\(?[-+]?\$?[\d,.]+[%A-Za-z]{0,2}\)?$')
    pl_roles = ('series_point_label', 'marker', 'point_label')
    vertices = [(si, j, p) for si, s in enumerate(series) for j, p in enumerate(s['_P'])] if ctype == 'line' else []
    point_labels = collections.defaultdict(dict)
    diff_labels = []
    for L in labels:
        if L['role'] not in pl_roles + ('annotation',):
            continue
        t = L['text'].strip()
        if re.match(r'^\(?[-+]', t) and re.search(r'\d', t) and (t.startswith(('+', '(')) or '(' in t or '%' in t):
            diff_labels.append(L); continue
        if not numeric.match(t) or not vertices:
            continue
        sz = L['size_pt']; pad = sz / 6; w = adv(L)
        anchors = dict(c=cx(L) - pad, r=L['x'], l=L['x'] + pad + w - pad)     # x the label would be anchored at
        def dist(v, h):
            dy = min(abs(base(L) - (v[2][1] - 0.462 * sz)), abs(base(L) - (v[2][1] + 0.83 * sz)), abs(mid(L) - v[2][1]) + 2)
            return (abs(anchors[h] - v[2][0]) * 0.6) ** 2 + dy ** 2
        nlast = {si_: len(s_['_P']) - 1 for si_, s_ in enumerate(series)}
        def default_h(v):
            return 'r' if v[1] == 0 else ('l' if v[1] == nlast[v[0]] else 'c')
        lv = C.parse_value(t)

        def vpen(v):
            # a printed value names its vertex: where the axis gives values, a vertex more than 1.5 % off the label is unlikely
            if val is None or lv is None or not lv:
                return 0.0
            return 0.0 if abs(val(v[2][1]) - lv) <= 0.015 * abs(lv) else 400.0
        best = min(((v, h) for v in vertices for h in ('c', 'r', 'l')),
                   key=lambda vh: dist(*vh) + vpen(vh[0]) + (0 if vh[1] == default_h(vh[0]) else 9))
        (si, j, p), h = best
        if dist(*best) > (2.2 * sz) ** 2 and not (abs(L['x'] - p[0]) < 6 and abs(mid(L) - p[1]) < 1.2 * sz):
            continue
        bl = base(L)
        if bl <= p[1] + 1.0:
            pos = 'above'
        elif bl - 0.72 * sz >= p[1] - 2.0:
            pos = 'below'
        else:
            pos = 'middle'
        pos = pos + ('' if h == default_h(best[0]) else '_' + h)
        STATS.append((n, pos, round(bl - p[1], 2), round(anchors[h] - p[0], 2), sz))
        if j in point_labels[si]:
            continue
        lab = dict(text=t, pos=pos)
        point_labels[si][j] = lab
        used.add(L['i'])
    # values of lines without a value axis = their point labels
    for si, s in enumerate(series):
        if ctype == 'line' and any(v is None for v in s['values']):
            got = {j: C.parse_value(d['text']) for j, d in point_labels[si].items()}
            if len(got) >= 2:
                js = sorted(got)
                ys = [s['_P'][j][1] for j in js]; vs = [got[j] for j in js]
                # robust linear fit y -> v over all labelled vertices of every series (one scale per chart)
                pass
    if ctype == 'line' and any(v is None for s in series for v in s['values']):
        pairs = [(series[si]['_P'][j][1], C.parse_value(d['text'])) for si in point_labels for j, d in point_labels[si].items()
                 if C.parse_value(d['text']) is not None]
        if len(pairs) >= 2:
            my = sum(p[0] for p in pairs) / len(pairs); mv = sum(p[1] for p in pairs) / len(pairs)
            sxy = sum((p[0] - my) * (p[1] - mv) for p in pairs); sxx = sum((p[0] - my) ** 2 for p in pairs)
            fa = sxy / sxx; fb = mv - fa * my
            # keep the printed value where a label exists, else the fitted one (2 decimals of the labels' format)
            # the printed labels are rounded ($27B is 26.65 on 251), so every vertex takes the fitted value; the label
            # texts stay as given
            for si, s in enumerate(series):
                s['values'] = [round(fa * p[1] + fb, 4) for p in s['_P']]
            val = lambda y: fa * y + fb
    for si, s in enumerate(series):
        if point_labels.get(si):
            s['point_labels'] = {str(j): d for j, d in sorted(point_labels[si].items())}
    # ------------------------------------------------------------ markers
    mk = [o for o in ch['other_fills'] if o.get('role') == 'marker']
    for s in series:
        m = [o for o in mk if o['fill'].upper() == s['color']]
        if m:
            s['marker'] = dict(shape='circle', size_pt=round(m[0]['geom'][2], 2))
    # ------------------------------------------------------------ categories
    cat_roles = ('category', 'group_label', 'axis_tick', 'data_row_caption', 'data_row_cell')
    catl = [L for L in labels if L['role'] in cat_roles and L['i'] not in used and B0 is not None
            and 0 < base(L) - B0 < 2.2 * L['size_pt'] and L['angle_deg'] == 0]
    shown = {}
    for L in catl:
        j = xi(cx(L) - L['size_pt'] / 6)
        if abs(j - round(j)) < 0.2 and 0 <= round(j) < npts:
            shown[int(round(j))] = L['text']
            used.add(L['i'])
    cats = [''] * npts
    for j, t in shown.items():
        cats[j] = t.strip()
    every = 1
    if shown:
        idx = sorted(shown)
        if len(idx) >= 2:
            d = idx[1] - idx[0]
            if all(b_ - a_ == d for a_, b_ in zip(idx, idx[1:])) and idx[0] == 0:
                every = d
        # fill unlabelled categories when the labels are evenly stepped numbers (years)
        nums = {j: C.parse_value(t) for j, t in shown.items()}
        if all(v is not None and re.fullmatch(r'\d{4}', shown[j].strip()) for j, v in nums.items()) and len(idx) >= 2:
            st_ = (nums[idx[1]] - nums[idx[0]]) / (idx[1] - idx[0])
            if st_ == int(st_):
                cats = [str(int(nums[idx[0]] + (j - idx[0]) * st_)) for j in range(npts)]
        elif len(idx) == 2 and idx == [0, npts - 1]:
            pass
    cat_style = st_of(catl[0]) if catl else None
    rec['categories'] = cats
    rec['x_labels'] = dict(every=every, show=sorted(shown) if (every == 1 and len(shown) not in (npts,)) else None,
                           style=cat_style, raw=[shown.get(j) for j in range(npts)] if shown else None)
    if every > 1 or len(shown) == npts:
        rec['x_labels']['show'] = None
    # ------------------------------------------------------------ axes / pens
    pens = {}
    for l in ch['lines']:
        pens.setdefault(l['role'], dict(color=l['color'].upper(), width_pt=l['width_pt'], dash=l['dash'], dash_pattern=l.get('dash_pattern')))
    ax = [l for l in ch['lines'] if l['role'] == 'axis']
    tk = [l for l in ch['lines'] if l['role'] == 'tick']
    xt = [l for l in tk if abs(l['pts'][0][0] - l['pts'][1][0]) < 0.01]
    yt = [l for l in tk if abs(l['pts'][0][1] - l['pts'][1][1]) < 0.01]
    rec['x_axis'] = dict(line=any(abs(l['pts'][0][1] - l['pts'][-1][1]) < 0.01 for l in ax), tick_marks=bool(xt),
                         tick_every=(1 if len(xt) >= npts else (max(1, round((npts - 1) / max(1, len(xt) - 1))) if xt else None)))
    ticks = [dict(value=t['value'], text=t['text']) for t in (va or {}).get('ticks', [])]
    tick_lab = [L for L in labels if L['role'] == 'axis_tick' and L['i'] not in used]
    for L in tick_lab:
        used.add(L['i'])
    rec['value_axis'] = dict(ticks=ticks, labels=bool(tick_lab), line=any(abs(l['pts'][0][0] - l['pts'][-1][0]) < 0.01 for l in ax),
                             tick_marks=bool(yt), pct=bool((va or {}).get('pct')),
                             style=st_of(tick_lab[0]) if tick_lab else None)
    if not ticks:
        rec['value_axis']['labels'] = False
    gr = [l for l in ch['lines'] if l['role'] == 'grid']
    if gr:
        rec['value_axis']['gridlines'] = dict(pen=pens['grid'])
    for r in ('axis', 'tick', 'separator'):
        if r in pens:
            rec.setdefault('pens', {})[r] = pens[r]
    # ------------------------------------------------------------ separators
    if ctype != 'line':
        rec['separator'] = pens.get('separator')
    # ------------------------------------------------------------ series names: end labels / segment labels / legend
    end_l = sorted([L for L in labels if L['role'] == 'series_end_label' and L['i'] not in used], key=base)
    if end_l:
        # each line goes to the series whose end is nearest; with one line per series it is a 1:1 match in y order
        order = sorted(range(len(series)), key=lambda i: series[i]['_P'][-1][1])
        grp = collections.defaultdict(list)
        if len(end_l) == len(series):
            for L, i in zip(end_l, order):
                grp[i].append(L)
        else:
            for b_ in blocks(end_l):
                m = sum(mid(L) for L in b_) / len(b_)
                cand = [i for i in order if i not in grp] or order
                grp[min(cand, key=lambda i: abs(series[i]['_P'][-1][1] - m))] += b_
        for i, ls in grp.items():
            s = series[i]
            s['end_label'] = dict(lines=[L['text'] for L in ls], style=st_of(ls[0]))
            s['name'] = ' '.join(L['text'] for L in ls)
            used.update(L['i'] for L in ls)
    if end_l:
        rec['series_labels'] = 'right'
    seg_l = [L for L in labels if L['role'] == 'segment' and L['i'] not in used]
    if seg_l and ctype != 'line':
        for L in seg_l:
            x, y = cx(L) - L['size_pt'] / 6, mid(L)
            j = xi(x)
            # the band whose interval at x contains y (bands bottom -> top)
            lo = B0
            hit = None
            for s in series:
                P = s['_P']
                jj = min(max(int(math.floor(j)), 0), len(P) - 2)
                f = j - jj
                ytop = P[jj][1] + (P[jj + 1][1] - P[jj][1]) * f
                if ytop - 0.5 <= y <= lo + 0.5:
                    hit = s
                lo = ytop
            if hit is None:
                continue
            lb = hit.setdefault('inside_label', dict(lines=[], style=st_of(L)))
            lb['lines'].append(L['text'])
            hit['name'] = ' '.join(lb['lines'])
            used.add(L['i'])
        rec['series_labels'] = 'inside'
    leg = [L for L in labels if L['role'] == 'legend' and L['i'] not in used]
    sw_f = [o for o in ch['other_fills'] if o.get('role') == 'legend_swatch']
    sw_l = [l for l in ch['lines'] if l['role'] == 'legend_swatch']
    if leg:
        items = []
        for L in sorted(leg, key=lambda L: (base(L), L['x'])):
            if sw_f:
                o = min(sw_f, key=lambda o: abs(o['geom'][1] + o['geom'][3] / 2 - mid(L)) + abs(o['geom'][0] + o['geom'][2] - L['x']) * .5)
                col = o['fill'].upper()
            elif sw_l:
                o = min(sw_l, key=lambda l: abs(l['pts'][-1][0] - L['x']) + abs(l['pts'][0][1] - mid(L)))
                col = o['color'].upper()
            else:
                col = None
            for s in series:
                if s['color'] == col and not s.get('legend'):
                    s['legend'] = dict(lines=[L['text']], style=st_of(L))
                    s['name'] = s['name'] or L['text']
            used.add(L['i'])
        rec['legend'] = dict(position='right' if sw_f else 'bottom', marker='square' if sw_f else 'line')
    # legend drawn as numeric-looking 'series_point_label' (239: '2019', '2020' next to line swatches)
    if sw_l and not leg:
        for l in sw_l:
            cand = [L for L in labels if L['i'] not in used and abs(mid(L) - l['pts'][0][1]) < 3 and 0 < L['x'] - l['pts'][-1][0] < 6]
            if cand:
                L = cand[0]
                for s in series:
                    if s['color'] == l['color'].upper():
                        s['legend'] = dict(lines=[L['text']], style=st_of(L)); s['name'] = s['name'] or L['text']
                used.add(L['i'])
        rec['legend'] = dict(position='bottom', marker='line')
    for si, s in enumerate(series):
        s['name'] = s['name'] or ('Series %d' % (si + 1))
    # ------------------------------------------------------------ side / cagr columns (cells aligned with series rows)
    cols = []
    opts = gch.get('options') or {}
    cagr_l = [L for L in labels if L['role'] == 'cagr_cell' and L['i'] not in used]
    side_l = [L for L in labels if L['role'] in ('side_column_cell',) and L['i'] not in used]
    head_l = [L for L in labels if L['role'] == 'side_column_header' and L['i'] not in used]
    for kind, ls in (('cagr', cagr_l), ('values', side_l)):
        if not ls:
            continue
        hdr = [L for L in ls if (T0 is not None and base(L) < T0 - 0.5)] + (head_l if kind == 'values' else [])
        hdr = sorted(hdr, key=base)
        cells = [L for L in ls if L not in hdr]
        out = dict(kind=kind, header=[dict(text=L['text'], style=st_of(L)) for L in hdr], cells={}, align='c')
        ends = [L['x'] + L['size_pt'] / 6 + adv(L) for L in cells]
        if cells and max(ends) - min(ends) < 0.3 and len(set(round(cx(L), 1) for L in cells)) > 1:
            out['align'] = 'r'
        for L in cells:
            # the series whose label row (end label / band middle at the right end) is nearest
            def row_y(s):
                if ctype == 'line':
                    return s['_P'][-1][1]
                return None
            if ctype == 'line':
                s = min(series, key=lambda s: abs(s['_P'][-1][1] - mid(L)))
            else:
                lo = B0; best = None
                for s_ in series:
                    yt_ = s_['_P'][-1][1]
                    m_ = (yt_ + lo) / 2
                    if best is None or abs(m_ - mid(L)) < best[0]:
                        best = (abs(m_ - mid(L)), s_)
                    lo = yt_
                s = best[1]
            out['cells'][str(series.index(s))] = dict(text=L['text'], style=st_of(L))
            used.add(L['i'])
        for L in hdr:
            used.add(L['i'])
        cols.append(out)
    if cols:
        rec['side_columns'] = cols
    # ------------------------------------------------------------ data rows below the category row
    dr = [L for L in labels if L['role'] in ('data_row_cell', 'data_row_caption') and L['i'] not in used]
    rows = collections.defaultdict(list)
    for L in dr:
        rows[round(base(L) / 4)].append(L)
    drows = []
    cap_all = [L for L in labels if L['role'] in ('axis_title',) and L['i'] not in used and L['x'] < 3 and B0 is not None and base(L) > B0]
    for key in sorted(rows):
        ls = rows[key]
        cells = [''] * npts
        cap = []
        for L in ls:
            j = xi(cx(L) - L['size_pt'] / 6)
            if L['x'] < (L0 or 0) - 20 and abs(j - round(j)) > 0.3:
                cap.append(L); continue
            if 0 <= round(j) < npts:
                cells[int(round(j))] = L['text']
            used.add(L['i'])
        m = sum(mid(L) for L in ls if L not in cap) / max(1, len([L for L in ls if L not in cap]))
        capb = [L for L in cap_all if abs(mid(L) - m) < 12]
        for L in cap + capb:
            used.add(L['i'])
        cap = sorted(cap + capb, key=base)
        drows.append(dict(caption=[L['text'] for L in cap], cells=cells,
                          style=st_of([L for L in ls if L not in cap][0])))
    if drows:
        rec['data_rows'] = drows
    # ------------------------------------------------------------ titles
    at = [L for L in labels if L['role'] in ('axis_title', 'stack_top') and L['i'] not in used]
    for b in blocks(at):
        L = b[0]
        if B0 is not None and base(L) > B0:
            rec['x_axis_title'] = dict(lines=[x['text'] for x in b], style=st_of(L)); used.update(x['i'] for x in b)
        elif L['role'] == 'stack_top' and ctype != 'line' and any(l['role'] == 'ref_line' for l in ch['lines']):
            continue
        elif pg.get('is_dashboard') and T0 is not None and base(b[-1]) < T0 - 2.2 * L['size_pt'] and 'chart_title' not in rec:
            rec['chart_title'] = dict(lines=[x['text'] for x in b], style=st_of(L)); used.update(x['i'] for x in b)
        elif 'axis_title' not in rec:
            rec['axis_title'] = dict(lines=[x['text'] for x in b], style=st_of(L)); used.update(x['i'] for x in b)
        else:
            rec['chart_title'] = rec['axis_title']
            rec['axis_title'] = dict(lines=[x['text'] for x in b], style=st_of(L)); used.update(x['i'] for x in b)
    rec['panel'] = bool(pg.get('is_dashboard'))
    # ------------------------------------------------------------ reference lines (vertical, at a category position)
    refs = []
    for l in ch['lines']:
        if l['role'] != 'ref_line':
            continue
        (x1, y1), (x2, y2) = l['pts'][0], l['pts'][-1]
        if abs(x1 - x2) < 0.01:
            r = dict(orient='v', at=int(round(xi(x1))), pen=pens['ref_line'])      # discrete: the category the line marks
            lab = [L for L in labels if L['role'] in ('stack_top', 'annotation') and L['i'] not in used and abs(cx(L) - L['size_pt'] / 6 - x1) < 6]
            if lab:
                r['label'] = dict(lines=[L['text'] for L in lab], style=st_of(lab[0])); used.update(L['i'] for L in lab)
            refs.append(r)
    if refs:
        rec['ref_lines'] = refs
    # ------------------------------------------------------------ change annotations: guides + arrow + label
    diffs = []
    heads_ = [o for o in ch['other_fills'] if o.get('role') == 'arrowhead']
    # a shaft is an arrow_shaft pen, or a vertical dashed pen that ends at an arrowhead (239: dashed 'drop' arrow)
    shafts = [l for l in ch['lines'] if l['role'] == 'arrow_shaft' or
              (l['role'] == 'dashed_mark' and abs(l['pts'][0][0] - l['pts'][-1][0]) < 0.01 and abs(l['pts'][0][1] - l['pts'][-1][1]) > 5
               and any(abs(o['geom'][0] + o['geom'][2] / 2 - l['pts'][0][0]) < 1 for o in heads_))]
    heads = [o for o in ch['other_fills'] if o.get('role') == 'arrowhead']
    guides = [l for l in ch['lines'] if l['role'] in ('dashed_mark', 'ref_line') and abs(l['pts'][0][1] - l['pts'][-1][1]) < 0.01]
    for sh in shafts:
        (x1, y1), (x2, y2) = sh['pts'][0], sh['pts'][-1]
        # start = the shaft end without a head; head at (x2, y2) side
        def vert_at(y):
            best = None
            for si, s in enumerate(series):
                for j, p in enumerate(s['_P']):
                    d = abs(p[1] - y) + 0.02 * abs(p[0] - x1)
                    if best is None or d < best[0]:
                        best = (d, si, j)
            return best
        hd = sorted([o for o in heads if abs(o['geom'][0] + o['geom'][2] / 2 - x1) < 2],
                    key=lambda o: abs(o['geom'][0] + o['geom'][2] / 2 - x1) + min(abs(o['geom'][1] - y2), abs(o['geom'][1] + o['geom'][3] - y2)))
        tip = None
        if hd:
            P_ = hd[0]['subpaths'][0]['pts']
            tip = min(P_, key=lambda q: abs(q[0] - x1))[1]       # the tip is the vertex on the shaft line
        tip = tip if tip is not None else y2

        def far_x(y):
            g_ = [l for l in guides if abs(l['pts'][0][1] - y) < 0.6 and min(abs(q[0] - x1) for q in l['pts']) < 0.3]
            if not g_:
                return None
            l_ = min(g_, key=lambda l: min(abs(q[0] - x1) for q in l['pts']))     # the guide that starts AT the shaft
            return max((q[0] for q in l_['pts']), key=lambda e: abs(e - x1))

        def vert_xy(xq, y):
            best = None
            for si, s in enumerate(series):
                for j, p in enumerate(s['_P']):
                    d = (abs(p[0] - xq) if xq is not None else 0.02 * abs(p[0] - x1)) + abs(p[1] - y)
                    if best is None or d < best[0]:
                        best = (d, si, j)
            return best
        a_ = vert_xy(far_x(y1), y1); b_ = vert_xy(far_x(tip), tip)
        lab = [L for L in diff_labels if L['i'] not in used and abs(L['x'] - x1) < 8 and min(y1, y2) - 6 < mid(L) < max(y1, y2) + 6]
        if not lab:
            lab = [L for L in labels if L['i'] not in used and L['role'] in ('annotation', 'free') and 0 < L['x'] - x1 < 8
                   and min(y1, y2) < mid(L) < max(y1, y2)]
        d = dict(series=a_[1], frm=a_[2], to=b_[2], side=('right' if xi(x1) - b_[2] > 0.1 else 'point'),      # discrete: arrow at the 'to' point, or beside it
                 pen=dict(color=sh['color'].upper(), width_pt=sh['width_pt'], dash=sh['dash'], dash_pattern=sh.get('dash_pattern')),
                 head_pt=round(hd[0]['geom'][2], 2) if hd else 4.0)
        if b_[1] != a_[1]:
            d['to_series'] = b_[1]
        g = [l for l in guides if abs(l['pts'][0][1] - y1) < 0.6 or abs(l['pts'][0][1] - tip) < 0.6]
        if g:
            d['guide_pen'] = dict(color=g[0]['color'].upper(), width_pt=g[0]['width_pt'], dash=g[0]['dash'], dash_pattern=g[0].get('dash_pattern'))
        if lab:
            L = lab[0]
            d['label'] = dict(lines=[L['text']], style=st_of(L)); used.add(L['i'])
        diffs.append(d)
    if diffs:
        rec['diffs'] = diffs
    # ------------------------------------------------------------ vertical drop markers (239: dashed line + labels)
    drops = []
    vd = [l for l in ch['lines'] if l['role'] == 'dashed_mark' and l not in shafts and abs(l['pts'][0][0] - l['pts'][-1][0]) < 0.01 and abs(l['pts'][0][1] - l['pts'][-1][1]) > 5]
    for l in vd:
        x1 = l['pts'][0][0]
        d = dict(at=int(round(xi(x1))), pen=dict(color=l['color'].upper(), width_pt=l['width_pt'], dash=l['dash'], dash_pattern=l.get('dash_pattern')))
        lab = [L for L in labels if L['i'] not in used and 0 < L['x'] - x1 < 6]
        d['labels'] = []
        for L in sorted(lab, key=base):
            # label anchored at a vertex value (top / bottom of the drop) or in the middle
            vv = None
            for si, s in enumerate(series):
                j = int(round(xi(x1)))
                if 0 <= j < len(s['_P']) and abs(s['_P'][j][1] - (base(L) + 3.5)) < 6:
                    vv = dict(series=si, point=j)
            d['labels'].append(dict(text=L['text'], style=st_of(L), at=vv or 'middle'))
            used.add(L['i'])
        hd = [o for o in heads if abs(o['geom'][0] + o['geom'][2] / 2 - x1) < 2]
        d['head_pt'] = round(hd[0]['geom'][2], 2) if hd else None
        drops.append(d)
    if drops:
        rec['drops'] = drops
    # ------------------------------------------------------------ free annotations (data coordinates)
    ann = [L for L in labels if L['i'] not in used and L['role'] in ('annotation', 'free', 'series_point_label', 'marker', 'point_label')]
    anns = []
    for b in blocks(ann):
        L = b[0]
        x = L['x'] + L['size_pt'] / 6
        if len(b) > 1:          # a multi-line block is left-aligned text: the point it belongs to is under the block centre
            x = min(x_['x'] for x_ in b) + L['size_pt'] / 6 + max(adv(x_) for x_ in b) / 2
        # discrete anchor: the nearest series point and the side of it the text sits on (above / below / right / left)
        best = None
        for si, s_ in enumerate(series):
            for j, p in enumerate(s_['_P']):
                dd = math.hypot(p[0] - x, p[1] - (base(b[-1]) - 0.35 * L['size_pt']))
                if best is None or dd < best[0]:
                    best = (dd, si, j, p)
        if best is None:
            continue
        _, si, j, p = best
        sz_ = L['size_pt']
        if base(b[-1]) < p[1] - 0.3 * sz_:
            side = 'above'
        elif base(b[0]) - 0.72 * sz_ > p[1] + 1.0:
            side = 'below'
        else:
            side = 'right' if x >= p[0] else 'left'
        anns.append(dict(lines=[x_['text'] for x_ in b], style=st_of(L), series=si, point=j, side=side))
        used.update(x_['i'] for x_ in b)
    if anns:
        rec['annotations'] = anns
    left = [L for L in labels if L['i'] not in used]
    if left:
        rec['_unplaced'] = [(L['role'], L['text']) for L in left]
    for s in series:
        s.pop('_P', None)
    rec['series'] = series
    return rec


def main(argv):
    if argv:
        for n in map(int, argv):
            for (m, k) in family_charts():
                if m == n:
                    pprint.pprint(recover(m, k), width=160, compact=True)
        return
    data = {}
    for n, k in family_charts():
        data[(n, k)] = recover(n, k)
    with open(OUT, 'w', encoding='utf-8') as f:
        f.write('"""GENERATED by src/gen/line_area_data.py - user-level data of the gallery line/area charts (line_area schema).\n'
                'Keys: (slide, chart index in gen_data). No coordinates. Do not edit by hand."""\n')
        f.write('DATA = ' + pprint.pformat(data, width=150, compact=True) + '\n')
    print('wrote %d charts -> %s' % (len(data), OUT))
    for st in STATS:
        print('  pl', st)
    for key, r in data.items():
        if r.get('_unplaced'):
            print('  unplaced', key, r['_unplaced'])


if __name__ == '__main__':
    main(sys.argv[1:])
