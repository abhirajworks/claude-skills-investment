"""src/gen/bubble_scatter_extract.py - user-level input data for the bubble / scatter Generate builder.

Why this exists: gen_data/slideNNN.json (extract_data.py, shared, read-only) has no usable point data for these types.
Its `scrub` drops the keys x / y / cx / cy, so `points` keeps only {fill, size}, and the bubbles also appear as
marimekko-like `stacks`. This script rebuilds the inputs a user would hand over for an x-y chart and writes them to
src/gen/bubble_scatter_data.py (DATA[slide][chart_index] = xy record; the builder reads it when job.chart has no 'xy').

What it writes, and in which units (bubble_scatter.md has the full schema):
  * values in DATA units: point x / y / size, axis min / max / tick values, plot-line values, trend-line and free
    annotation positions (inverse of the axis scale; log and broken axes included);
  * label placement per point as an offset in pt from the point centre (ADR-0011: placement is an input);
  * pens, fills, fonts, strings exactly as in the gallery;
  * LAYOUT GIVEN items (ADR-0013), kept apart under keys the builder ignores in Layout Computed mode
    (BS_LAYOUT=computed): layout.plot_pt (the plot box), and per element `dpt` = the residual of the original
    position from the builder's fallback rule (tick labels, axis titles, size-key caption, legend text).
Run:  python src/gen/bubble_scatter_extract.py            all family charts -> bubble_scatter_data.py
      python src/gen/bubble_scatter_extract.py --rules    residual statistics of the fallback rules (calibration)
"""
import os, sys, json, math, collections, statistics
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import common as C                 # noqa: E402
import extract_data as X           # noqa: E402  (load_spec, group_blocks: read-only use)
import bubble_scatter_layout as BL  # noqa: E402

TYPES = ('bubble', 'scatter')
CRLF = chr(13) + chr(10)
OUT = os.path.join(HERE, 'bubble_scatter_data.py')


import re
_STRICT = re.compile(r'^[(]?[-+−]?[$€£]?\d[\d,]*(\.\d+)?(\s?[%kKmMbBxX$€£]+|[A-Za-z]{1,8})?[)]?$')


def strict_num(text):
    """a string that is nothing but one number (tick text): '0.5', '-5%', '$2,500K', '100%'"""
    return bool(_STRICT.match((text or '').strip()))


def unit_num(text):
    """the number of a size-key caption: the line must be that number and nothing else ('$1,000M', '100%', '150,000').
    A number inside words ('2019 US') is not a key value, nor is a bare year."""
    t = (text or '').strip()
    if not strict_num(t):
        return None
    v = C.parse_value(t)
    if v is not None and 1900 <= v <= 2100 and re.fullmatch(r'\d{4}', t):
        return None
    return v


def R(v, d=4):
    return None if v is None else round(float(v), d)


def pen_of(l):
    p = dict(color=l['color'].upper(), width_pt=R(l['width_pt'], 3), dash=l['dash'])
    if l.get('dash_pattern'):
        p['dash_pattern'] = l['dash_pattern']
    return p


def sty(L):
    return dict(font=(L['font'] or 'ARIAL').upper(), size_pt=L['size_pt'], bold=bool(L['bold']), italic=bool(L['italic']),
                underline=bool(L['underline']), color=(L['color'] or '000000').upper())


def tstyle(L):
    return C.TextStyle(face=(L['font'] or 'ARIAL').upper(), size=L['size_pt'], bold=bool(L['bold']), italic=bool(L['italic']),
                       underline=bool(L['underline']), color=(L['color'] or '000000').upper())


def pen_base(L):
    """(pen x, baseline) of a spec label (GDI+ layout origin + pad, + ascent)."""
    pad, asc, _ = C.metrics(tstyle(L))
    return L['x'] + pad, L['y'] + asc


def lpts(l):
    return l.get('pts') or [q for sp in (l.get('subpaths') or []) for q in sp['pts']]


def bbox(pts):
    xs = [p[0] for p in pts]; ys = [p[1] for p in pts]
    return min(xs), min(ys), max(xs), max(ys)


def fill_pts(o):
    if o.get('subpaths'):
        return [q for sp in o['subpaths'] for q in sp['pts']]
    if o.get('pts'):
        return o['pts']
    r = o.get('rect') or o.get('geom')
    return [(r[0], r[1]), (r[0] + r[2], r[1] + r[3])]


def shape_of(o):
    if o['kind'] == 'rect':
        return 'square'
    if o['kind'] == 'fillellipse':
        return 'circle'
    sps = o.get('subpaths') or ([dict(pts=o['pts'])] if o.get('pts') else [])
    if any(3 in (sp.get('types') or []) for sp in sps):
        return 'circle'
    pts = [q for sp in sps for q in sp['pts']]
    if len(pts) == 4:
        x0, y0, x1, y1 = bbox(pts)
        cx, cy = (x0 + x1) / 2, (y0 + y1) / 2
        if all(abs(p[0] - cx) < 0.3 or abs(p[1] - cy) < 0.3 for p in pts):
            return 'diamond'
        return 'square'
    if len(pts) == 3:
        return 'triangle'
    return 'poly'


# ------------------------------------------------------------------------------------------------ axes
def fit(xs, ys):
    n = len(xs)
    mx, my = sum(xs) / n, sum(ys) / n
    sxx = sum((x - mx) ** 2 for x in xs)
    if sxx == 0:
        return None
    a = sum((x - mx) * (y - my) for x, y in zip(xs, ys)) / sxx
    b = my - a * mx
    res = max(abs(a * x + b - y) for x, y in zip(xs, ys))
    return a, b, res


def build_axis(ticks, p0, p1, scale_hint):
    """ticks [(value, pos, text, label, mark)] -> axis record with min/max at p0/p1; explicit fracs if not linear/log."""
    vt = [t for t in ticks if t[0] is not None]
    ax = dict(scale='linear', ticks=[])
    if len(vt) < 2:
        ax.update(min=0.0, max=1.0)
        for v, p, txt, L, mark in ticks:
            ax['ticks'].append(dict(value=None, text=txt, frac=R((p - p0) / (p1 - p0), 6)))
        return ax
    pos = [t[1] for t in vt]
    best = None
    for kind in (('log',) if scale_hint == 'log' else ()) + ('linear', 'log'):
        if kind == 'log' and any(t[0] <= 0 for t in vt):
            continue
        vals = [math.log10(t[0]) if kind == 'log' else t[0] for t in vt]
        f = fit(vals, pos)               # pos = a * value + b
        if f and (best is None or f[2] < best[1][2] - 1e-9):
            best = (kind, f)
        if f and f[2] < 0.15:
            best = (kind, f)
            break
    kind, (a, b, res) = best
    inv = lambda p: (p - b) / a
    vmin, vmax = inv(p0), inv(p1)
    if kind == 'log':
        vmin, vmax = 10 ** vmin, 10 ** vmax
    # snap to a tick value when the edge sits on that tick
    for v, p, *_ in vt:
        if abs(p - p0) < 0.06:
            vmin = v
        if abs(p - p1) < 0.06:
            vmax = v
    ax.update(scale=kind, min=R(vmin, 6), max=R(vmax, 6))
    piece = res >= 0.15
    if piece:
        ax['scale_note'] = 'broken or hand-spaced: tick fracs given (max linear residual %.1f pt)' % res
    for v, p, txt, L, mark in ticks:
        t = dict(value=v, text=txt)
        if piece or v is None:
            t['frac'] = R((p - p0) / (p1 - p0), 6)
        if not mark:
            t['mark'] = False
        if L is None:
            t['label'] = False
        ax['ticks'].append(t)
    return ax


# ------------------------------------------------------------------------------------------------ one chart
def chart_xy(n, k, ch, page):
    W_, H_ = ch['box_emu'][2] / 12700.0, ch['box_emu'][3] / 12700.0
    labels = [L for L in ch['labels'] if L['role'] != 'blank' and L['text'].strip()]
    lines = list(ch['lines'])
    used_l = set()
    # ---- plot box
    bl = [l for l in lines if l['role'] in ('axis', 'plot_frame')]
    xs = [p[0] for l in bl for p in lpts(l)]; ys = [p[1] for l in bl for p in lpts(l)]
    plot = (min(xs), min(ys), max(xs) - min(xs), max(ys) - min(ys))
    px0, py0, px1, py1 = plot[0], plot[1], plot[0] + plot[2], plot[1] + plot[3]
    font = collections.Counter((L['font'] or 'ARIAL').upper() for L in labels).most_common(1)[0][0]
    lpt = collections.Counter(L['size_pt'] for L in labels).most_common(1)[0][0]
    xy = dict(kind=ch['chart_type'], variant=ch.get('variant'), style=dict(font=font, label_pt=lpt))
    # ---- frame and boundary axis lines
    frame = dict()
    for l in bl:
        P = lpts(l)
        b = bbox(P)
        if l['role'] == 'plot_frame':
            frame['frame_pen'] = pen_of(l); frame.setdefault('z', {})['frame'] = l['i']; used_l.add(l['i']); continue
        vert, hor = abs(b[2] - b[0]) < 0.3, abs(b[3] - b[1]) < 0.3
        if vert and abs(b[0] - px0) < 0.3 and b[3] - b[1] > 0.9 * plot[3]:
            frame['left_pen'] = pen_of(l); frame.setdefault('z', {})['left'] = l['i']; used_l.add(l['i'])
        elif hor and abs(b[1] - py1) < 0.3 and b[2] - b[0] > 0.9 * plot[2]:
            frame['bottom_pen'] = pen_of(l); frame.setdefault('z', {})['bottom'] = l['i']; used_l.add(l['i'])
    xy['frame'] = frame
    # ---- tick marks
    tmarks = dict(x=[], y=[])
    for l in lines:
        if l['i'] in used_l or l['role'] not in ('tick', 'axis', 'crosshair'):
            continue
        P = lpts(l)
        if len(P) != 2:
            continue
        b = bbox(P)
        if abs(b[3] - b[1]) < 0.3 and b[2] - b[0] < 9 and (abs(b[0] - px0) < 0.3 or abs(b[2] - px0) < 0.3):
            out = px0 - b[0]; inn = b[2] - px0
            tmarks['y'].append(dict(pos=b[1], out=out, inn=inn, pen=pen_of(l), z=l['i'])); used_l.add(l['i'])
        elif abs(b[2] - b[0]) < 0.3 and b[3] - b[1] < 9 and (abs(b[1] - py1) < 0.3 or abs(b[3] - py1) < 0.3):
            out = b[3] - py1; inn = py1 - b[1]
            tmarks['x'].append(dict(pos=b[0], out=out, inn=inn, pen=pen_of(l), z=l['i'])); used_l.add(l['i'])
    # ---- tick labels
    used_t = set()
    tl = dict(x=[], y=[])
    for L in labels:
        st = tstyle(L)
        pxl, base = pen_base(L)
        wd = C.text_width(L['text'], st)
        cy = base - C.VK.get(st.face, 0.35) * st.size
        in_y = pxl + wd <= px0 + 2 and py0 - 12 <= cy <= py1 + 12 and pxl >= px0 - 70
        in_x = cy - st.size * 0.5 >= py1 - 1 and base <= py1 + 34 and px0 - 10 <= pxl + wd / 2 <= px1 + 12
        if L['role'] != 'axis_tick':
            # a number in the tick zone is a tick label whatever role the classifier gave it ('10' read as a point label,
            # '40%' as a title); never legend, key or furniture text
            if L['role'] in ('legend', 'legend_label', 'size_key_caption', 'title', 'subtitle', 'source') or                     abs(L.get('angle_deg') or 0) > 0.5 or not strict_num(L['text']) or not (in_y or in_x):
                continue
        if in_y:
            tl['y'].append((L, cy))
        else:
            tl['x'].append((L, pxl + wd / 2))
        used_t.add(L['i'])
    axes = {}
    rec_axes = (ch.get('recovery') or {}).get('axes') or {}
    for a in ('x', 'y'):
        marks = tmarks[a]
        items = []
        mused = set()
        for L, p in tl[a]:
            m = min(range(len(marks)), key=lambda j: abs(marks[j]['pos'] - p)) if marks else None
            if m is not None and abs(marks[m]['pos'] - p) < 3:
                mused.add(m); p = marks[m]['pos']
            items.append((C.parse_value(L['text']), p, L['text'], L, m is not None and abs(marks[m]['pos'] - p) < 0.01))
        for j, mk in enumerate(marks):
            if j not in mused:
                items.append((None, mk['pos'], '', None, True))
        items.sort(key=lambda t: t[1] if a == 'x' else -t[1])
        p0, p1 = (px0, px1) if a == 'x' else (py1, py0)
        hint = (rec_axes.get(a) or {}).get('scale')
        ax = build_axis(items, p0, p1, hint)
        if marks:
            ax['tick_mark'] = dict(z=min(m['z'] for m in marks), out=R(statistics.median(m['out'] for m in marks), 3),
                                   inn=R(statistics.median(m['inn'] for m in marks), 3), pen=marks[0]['pen'])
        lab = [t for t in items if t[3] is not None]
        if lab:
            ax['label_style'] = sty(lab[0][3])
        axes[a] = (ax, items)
    # unlabelled marks (value None) keep a frac; labelled ones get a value
    xy['axes'] = {a: v[0] for a, v in axes.items()}
    sx, sy = BL.scales(xy, plot)
    # tick label residuals from the rule
    for a in ('x', 'y'):
        ax, items = axes[a]
        tm = ax.get('tick_mark') or {}
        out = tm.get('out', 0) or 0
        for t, it in zip(ax['ticks'], items):
            L = it[3]
            if L is None:
                continue
            st = tstyle(L)
            pxl, base = pen_base(L)
            if a == 'y':
                rx, rb = BL.rule_y_tick(L['text'], st, px0, sy(t['value']) if t.get('frac') is None and t['value'] is not None else it[1], out)
            else:
                rx, rb = BL.pen_x_for(L['text'], st, sx(t['value']) if t.get('frac') is None and t['value'] is not None else it[1], 'c'), BL.x_tick_baseline(st, py1, out)
            t['dpt'] = [R(pxl - rx, 3), R(base - rb, 3)]
            if sty(L) != ax.get('label_style'):
                t['style'] = sty(L)
    # ---- points
    pts = []
    seen = {}
    fills = [g for s in ch['stacks'] for g in s['segments'] if not g.get('hairline')] + \
            [o for o in ch['other_fills'] if o.get('fill', '').upper() != 'FFFFFF']
    stack_pt = {}
    legend_sw = []
    for o in fills:
        P = fill_pts(o)
        b = bbox(P)
        key = (o['fill'], round(b[0], 2), round(b[1], 2), round(b[2], 2), round(b[3], 2))
        cx, cy = (b[0] + b[2]) / 2, (b[1] + b[3]) / 2
        inside = px0 - 15 <= cx <= px1 + 15 and py0 - 15 <= cy <= py1 + 15
        if o.get('role') == 'legend_swatch' and not inside or (not inside and b[2] - b[0] < 12):
            legend_sw.append(o); continue
        if key in seen:      # drawn again later (gallery redraws markers): the LAST draw decides what is on top
            j0 = seen[key]
            pts[j0]['draws'] = pts[j0].get('draws', 1) + 1
            if o.get('i') is not None and (pts[j0]['_i'] is None or o['i'] > pts[j0]['_i']):
                pts[j0]['_i'] = o['i']
            if o.get('id'):
                stack_pt[o['id'][:o['id'].rfind('_')]] = j0
            continue
        seen[key] = len(pts)
        shp = shape_of(o)
        p = dict(x=R(sx.invert(cx), 6), y=R(sy.invert(cy), 6), color=o['fill'].upper(), shape=shp,
                 _c=(cx, cy), _r=(b[2] - b[0]) / 2, _i=o.get('i'), _wh=(b[2] - b[0], b[3] - b[1]))
        if shp == 'poly':
            p['poly_pt'] = [[R(q[0] - cx, 3), R(q[1] - cy, 3)] for q in P]
        if o.get('id'):
            stack_pt[o['id'][:o['id'].rfind('_')]] = len(pts)
        pts.append(p)
    kind = ch['chart_type']
    rec = (ch.get('recovery') or {}).get('items') or []
    if kind == 'bubble':
        circ = [p for p in pts if p['shape'] == 'circle']
        for p in pts:
            m = [r for r in rec if math.hypot(r['cx'] - p['_c'][0], r['cy'] - p['_c'][1]) < 0.5 and abs(r['r'] - p['_r']) < 0.5]
            p['_size'] = m[0].get('size') if m and m[0].get('size') else None
        ks = [p['_size'] / (p['_r'] ** 2) for p in pts if p['_size']]
        kk = statistics.median(ks) if ks else None
        for p in pts:
            p['size'] = R(p['_size'] if p['_size'] else (kk * p['_r'] ** 2 if kk else math.pi * p['_r'] ** 2), 6)
    else:
        ms = collections.Counter((p['shape'], R(p['_wh'][0], 2), R(p['_wh'][1], 2)) for p in pts)
        if ms:
            (shp, w, h), _ = ms.most_common(1)[0]
            xy['marker'] = dict(shape=shp, w_pt=w, h_pt=h)
            for p in pts:
                if (p['shape'], R(p['_wh'][0], 2), R(p['_wh'][1], 2)) != (shp, w, h):
                    p['marker'] = dict(shape=p['shape'], w_pt=R(p['_wh'][0], 3), h_pt=R(p['_wh'][1], 3))
    # bubble outline (white separator circles) and draw order
    seps = [l for l in lines if l['role'] == 'separator']
    if seps:
        xy['bubble_outline'] = pen_of(seps[0])
        used_l.update(l['i'] for l in seps)
    # ---- size key
    sk = [l for l in lines if l['role'] == 'size_key']
    sk_box = None
    if sk:
        b = bbox(lpts(sk[0])); used_l.add(sk[0]['i'])
        sk_box = b
        d = b[2] - b[0]
        cap = [L for L in labels if L['role'] == 'size_key_caption']
        cap.sort(key=lambda L: (L['y'], L['x']))
        used_t.update(L['i'] for L in cap)
        val = None
        for L in cap:
            v = unit_num(L['text'])
            if v:
                val = v; break
        ccx, ccy = (b[0] + b[2]) / 2, (b[1] + b[3]) / 2
        skr = dict(value=val, lines=[L['text'].rstrip(CRLF) for L in cap], diameter_pt=R(d, 3), pen=pen_of(sk[0]), z=sk[0]['i'],
                   centre_from_plot_br_pt=[R(ccx - px1, 3), R(ccy - py1, 3)])
        if cap:
            skr['style'] = sty(cap[0])
            st = tstyle(cap[0])
            n_ = len(cap); pch = C.line_pitch(st)
            b0 = ccy + C.VK.get(st.face, 0.35) * st.size - (n_ - 1) * pch / 2
            skr['dpt'] = []
            for j, L in enumerate(cap):
                pxl, base = pen_base(L)
                st_j = tstyle(L)
                skr['dpt'].append([R(pxl - BL.pen_x_for(L['text'], st_j, ccx, 'c'), 3), R(base - (b0 + j * pch), 3)])
                if sty(L) != skr['style']:
                    skr.setdefault('line_styles', {})[str(j)] = sty(L)
        masks = [o for o in ch['other_fills'] if o.get('fill', '').upper() == 'FFFFFF' and o.get('role') == 'mask']
        for o in masks:
            mb = bbox(fill_pts(o))
            if abs((mb[0] + mb[2]) / 2 - ccx) < 2 and abs((mb[1] + mb[3]) / 2 - ccy) < 2:
                skr['mask_diameter_pt'] = R(mb[2] - mb[0], 3); skr['mask_z'] = o['i']; o['_used'] = True
        xy['size_key'] = skr
    if kind == 'bubble':
        big = max(pts, key=lambda p: p['size']) if pts else None
        if xy.get('size_key') and xy['size_key'].get('value') and any(p['_size'] for p in pts):
            xy['bubble_scale'] = dict(value=xy['size_key']['value'], diameter_pt=xy['size_key']['diameter_pt'], ref='size_key')
        elif big:
            xy['bubble_scale'] = dict(value=big['size'], diameter_pt=R(2 * big['_r'], 4), ref='largest')
        # exact diameters: the size-key route reproduces each bubble to recovery precision; keep the residual
        bs = xy.get('bubble_scale')
        for p in pts:
            d = bs['diameter_pt'] * math.sqrt(p['size'] / bs['value']) if bs and bs['value'] else 2 * p['_r']
            p['_dd'] = 2 * p['_r'] - d
            if abs(p['_dd']) > 0.05:
                p['d_pt'] = R(2 * p['_r'], 3)
    # ---- legend
    legend = []
    for o in sorted(legend_sw, key=lambda o: (bbox(fill_pts(o))[1], bbox(fill_pts(o))[0])):
        b = bbox(fill_pts(o))
        legend.append(dict(color=o['fill'].upper(), marker='circle' if o['kind'] == 'fillellipse' or shape_of(o) == 'circle' else 'square',
                           swatch_pt=R(b[2] - b[0], 3), at_plot_pt=[R(b[0] - px0, 3), R(b[1] - py0, 3)], lines=[], _b=b))
    for L in labels:
        if L['i'] in used_t or not legend:
            continue
        pxl, base = pen_base(L)
        cand = [it for it in legend if 0 <= pxl - it['_b'][2] <= 8 and it['_b'][1] - 6 <= base - C.metrics(tstyle(L))[1] + 1]
        if not cand:
            continue
        it = max(cand, key=lambda it: it['_b'][1])
        if base - it['_b'][1] > 60:
            continue
        it['lines'].append(L); used_t.add(L['i'])
    for it in legend:
        it['lines'].sort(key=lambda L: L['y'])
        Ls = it['lines']
        it['lines'] = [L['text'].rstrip(CRLF) for L in Ls]
        if Ls:
            it['style'] = sty(Ls[0])
            st = tstyle(Ls[0])
            b = it['_b']
            sw = b[2] - b[0]
            rx = b[2] + C.LEG_TEXT_GAP + C.metrics(st)[0]
            rb = b[1] + sw / 2 + C.LEG_BASE_K * st.size
            it['dpt'] = [[R(pen_base(L)[0] - rx, 3), R(pen_base(L)[1] - (rb + j * C.line_pitch(st)), 3)] for j, L in enumerate(Ls)]
        del it['_b']
    if legend:
        xy['legend'] = legend
    # ---- axis titles
    for L in labels:
        if L['i'] in used_t or L['role'] != 'axis_title':
            continue
    titles = dict(x=[], y=[])
    for L in labels:
        if L['i'] in used_t or L['role'] not in ('axis_title',):
            continue
        pxl, base = pen_base(L)
        if base < py0 - 1:
            titles['y'].append(L)
        elif L['y'] > py1 + 1 and abs(pxl + C.text_width(L['text'], tstyle(L)) / 2 - (px0 + px1) / 2) < 0.25 * plot[2]:
            titles['x'].append(L)
    for a in ('x', 'y'):
        Ls = sorted(titles[a], key=lambda L: L['y'])
        if not Ls:
            continue
        used_t.update(L['i'] for L in Ls)
        st = tstyle(Ls[0])
        tr = dict(lines=[L['text'].rstrip(CRLF) for L in Ls], style=sty(Ls[0]), dpt=[])
        xlab_bottom = max([pen_base(t[3])[1] + C.metrics(tstyle(t[3]))[2] for t in axes['x'][1] if t[3] is not None] or [py1])
        for j, L in enumerate(Ls):
            pxl, base = pen_base(L)
            if a == 'y':
                rx, rb = BL.rule_y_title(tr['lines'], st, H_, j)
            else:
                rx, rb = BL.rule_x_title(tr['lines'], st, plot, j, H_, xlab_bottom)
            tr['dpt'].append([R(pxl - rx, 3), R(base - rb, 3)])
        xy['axes'][a]['title'] = tr
    # ---- leaders (owned by a point when one end touches it)
    def near_point(q, tol=4.0):
        best = None
        for j, p in enumerate(pts):
            d = math.hypot(q[0] - p['_c'][0], q[1] - p['_c'][1]) - p['_r']
            if d <= tol and (best is None or d < best[0]):
                best = (d, j)
        return best[1] if best else None
    # ---- remaining labels: owned by a point, else at data coordinates
    rest = [L for L in labels if L['i'] not in used_t]
    blocks = []
    for role in sorted({L['role'] for L in rest}):
        blocks += [(role, b) for b in X.group_blocks([L for L in rest if L['role'] == role])]
    blocks = _join_wrapped_blocks(blocks)
    leaders = [l for l in lines if l['i'] not in used_l and l['role'] in ('leader', 'arrow_shaft', 'tick') and len(lpts(l)) == 2]
    out_labels = []
    for role, b in blocks:
        L0 = b[0]
        st = tstyle(L0)
        pb = [pen_base(L) for L in b]
        cxs = [pb[j][0] + C.text_width(L['text'], tstyle(L)) / 2 for j, L in enumerate(b)]
        cyc = (pb[0][1] + pb[-1][1]) / 2 - C.VK.get(st.face, 0.35) * st.size
        bc = (sum(cxs) / len(cxs), cyc)
        owner = None
        # a label centred inside a bubble belongs to the smallest bubble that holds it (the spec's `attach` can name the big
        # bubble underneath, e.g. U.S. inside China); otherwise the attach hint, else the nearest point
        ins = [j for j, p in enumerate(pts) if math.hypot(bc[0] - p['_c'][0], bc[1] - p['_c'][1]) <= p['_r']]
        if ins:
            owner = min(ins, key=lambda j: pts[j]['_r'])
        if owner is None and L0.get('attach'):
            sid = L0['attach'] if '_' not in L0['attach'] else L0['attach'][:L0['attach'].rfind('_')]
            owner = stack_pt.get(sid)
        if owner is None:
            for l in leaders:
                e = lpts(l)
                for a_, z_ in ((e[0], e[1]), (e[1], e[0])):
                    blk = (min(q[0] for q in pb) - 3, pb[0][1] - st.size * 1.1, max(pb[j][0] + C.text_width(L['text'], tstyle(L)) for j, L in enumerate(b)) + 3, pb[-1][1] + st.size * 0.4)
                    if blk[0] - 6 <= a_[0] <= blk[2] + 6 and blk[1] - 6 <= a_[1] <= blk[3] + 6:
                        j = near_point(z_)
                        if j is not None:
                            owner = j
                if owner is not None:
                    break
        if owner is None and pts:
            gp = sorted((math.hypot(bc[0] - pts[j]['_c'][0], bc[1] - pts[j]['_c'][1]) - pts[j]['_r'], j) for j in range(len(pts)))
            j = gp[0][1]
            ambiguous = len(gp) > 1 and gp[1][0] - gp[0][0] < 8.0 and kind == 'bubble'    # two points equally near: not this label's owner
            if gp[0][0] <= (30 if kind == 'bubble' else 14) and not ambiguous:
                owner = j
        if kind == 'bubble' and role != 'axis_tick':
            # a label that shows a bubble's own size belongs to that bubble (the spec's `attach` can name a neighbour)
            vals = [C.parse_value(L['text']) for L in b if strict_num(L['text'])]
            hit = [j for j, p in enumerate(pts) if p.get('size') and any(v and abs(v - p['size']) <= 0.002 * p['size'] for v in vals)]
            if len(hit) == 1 and hit[0] != owner:
                owner = hit[0]
        rec_ = dict(lines=[L['text'].rstrip(CRLF) for L in b], style=sty(L0), role=role)
        if any(sty(L) != rec_['style'] for L in b):
            rec_['line_styles'] = {str(j): sty(L) for j, L in enumerate(b) if sty(L) != rec_['style']}
        if abs(L0.get('angle_deg') or 0) > 0.5:
            rec_['angle_deg'] = R(L0['angle_deg'], 2)
            rec_['origin_pt'] = True
            pb = [(L['x'], L['y']) for L in b]
        if owner is not None:
            c = pts[owner]['_c']
            rec_['point'] = owner
            rec_['offset_pt'] = [[R(q[0] - c[0], 3), R(q[1] - c[1], 3)] for q in pb]
        else:
            rec_['at'] = [[R(sx.invert(q[0]), 6), R(sy.invert(q[1]), 6)] for q in pb]
        out_labels.append(rec_)
    xy['labels'] = out_labels
    # ---- remaining lines
    plines, olines = [], []
    for l in lines:
        if l['i'] in used_l:
            continue
        P = lpts(l)
        b = bbox(P)
        if l['role'] in ('axis', 'crosshair') and len(P) == 2:
            if abs(b[3] - b[1]) < 0.3 and b[2] - b[0] > 0.9 * plot[2]:
                plines.append(dict(orient='h', value=R(sy.invert(b[1]), 6), pen=pen_of(l), role=l['role'], z=l['i'])); continue
            if abs(b[2] - b[0]) < 0.3 and b[3] - b[1] > 0.9 * plot[3]:
                plines.append(dict(orient='v', value=R(sx.invert(b[0]), 6), pen=pen_of(l), role=l['role'], z=l['i'])); continue
        rec_ = dict(role=l['role'], pen=pen_of(l), z=l['i'])
        if len(P) == 2 and l['role'] in ('leader', 'arrow_shaft', 'tick'):
            j = near_point(P[1]) if near_point(P[1]) is not None else near_point(P[0])
            if j is not None:
                c = pts[j]['_c']
                rec_['point'] = j
                rec_['offset_pt'] = [[R(q[0] - c[0], 3), R(q[1] - c[1], 3)] for q in P]
                olines.append(rec_); continue
        if l.get('subpaths'):
            rec_['subpaths'] = [dict(at=[[R(sx.invert(q[0]), 6), R(sy.invert(q[1]), 6)] for q in sp['pts']],
                                     types=sp.get('types'), closed=bool(sp.get('closed'))) for sp in l['subpaths']]
        else:
            rec_['at'] = [[R(sx.invert(q[0]), 6), R(sy.invert(q[1]), 6)] for q in P]
        olines.append(rec_)
    if plines:
        xy['plot_lines'] = plines
    xy['lines'] = olines
    # ---- remaining fills (white masks of axis breaks, arrowheads, ...)
    shapes = []
    for o in ch['other_fills']:
        if o.get('_used') or o.get('fill', '').upper() != 'FFFFFF':
            continue
        sps = o.get('subpaths') or ([dict(pts=o['pts'], closed=True)] if o.get('pts') else None)
        if not sps:
            r = o.get('rect') or o.get('geom')
            sps = [dict(pts=[[r[0], r[1]], [r[0] + r[2], r[1]], [r[0] + r[2], r[1] + r[3]], [r[0], r[1] + r[3]]], closed=True)]
        shapes.append(dict(role=o.get('role'), fill=o['fill'].upper(), z=o['i'],
                           subpaths=[dict(at=[[R(sx.invert(q[0]), 6), R(sy.invert(q[1]), 6)] for q in sp['pts']],
                                          types=sp.get('types'), closed=True) for sp in sps]))
    if shapes:
        xy['shapes'] = shapes
    # ---- draw order of points: as the original (largest first in gallery); keep it explicit
    order = sorted(range(len(pts)), key=lambda j: pts[j]['_i'] if pts[j]['_i'] is not None else 1e9)
    remap = {old: new for new, old in enumerate(order)}
    pts = [pts[j] for j in order]
    for r_ in xy['labels'] + xy['lines']:
        if 'point' in r_:
            r_['point'] = remap[r_['point']]
    diag = dict(d_resid=[R(p.get('_dd'), 3) for p in pts if p.get('_dd') is not None])
    for p in pts:
        lab = [r_ for r_ in xy['labels'] if r_.get('point') == pts.index(p)]
        if p.get('_i') is not None:
            p['z'] = p['_i']
        for kk_ in [k_ for k_ in list(p) if k_.startswith('_')]:
            del p[kk_]
    xy['points'] = pts
    xy['layout'] = dict(plot_pt=[R(v, 3) for v in plot], box_pt=[R(W_, 3), R(H_, 3)])
    return xy, diag


def _join_wrapped_blocks(blocks):
    """one label wrapped over two lines can arrive as two blocks (the classifier cut it where a leader line starts):
    two blocks of one role and one style, the second starting one line pitch below the last line of the first and
    sharing a centre, a left or a right edge, are one block."""
    def geom(b):
        st = tstyle(b[0])
        pb = [pen_base(L) for L in b]
        ws = [C.text_width(L['text'], tstyle(L)) for L in b]
        return st, pb, ws
    out = [list(x) for x in blocks]
    skip_roles = ('axis_title', 'axis_tick', 'legend', 'legend_label', 'size_key_caption', 'title', 'subtitle', 'source')
    changed = True
    while changed:
        changed = False
        for ia, (ra, a) in enumerate(out):
            for ib, (rb, b) in enumerate(out):
                if ia == ib or ra in skip_roles or rb in skip_roles or not all(sty(L) == sty(a[0]) for L in a + b):
                    continue
                st, pa, wa = geom(a)
                _, pbk, wb = geom(b)
                pch = C.line_pitch(st)
                dy = pbk[0][1] - pa[-1][1]
                if not (0.8 * pch <= dy <= 1.35 * pch):
                    continue
                ca, cb = pa[-1][0] + wa[-1] / 2, pbk[0][0] + wb[0] / 2
                if abs(ca - cb) < 3 or abs(pa[-1][0] - pbk[0][0]) < 1.5 or abs(pa[-1][0] + wa[-1] - pbk[0][0] - wb[0]) < 1.5:
                    out[ia] = [ra, a + b]
                    del out[ib]
                    changed = True
                    break
            if changed:
                break
    return [tuple(x) for x in out]


def family_charts():
    out = []
    for n in range(1, 291):
        p = os.path.join(C.GEN_DATA, 'slide%03d.json' % n)
        if not os.path.exists(p):
            continue
        pg = json.load(open(p, encoding='utf-8'))
        for k, ch in enumerate(pg.get('charts', [])):
            if ch.get('chart_type') in TYPES:
                out.append((n, k))
    return out


def point_radius(xy, p):
    """radius in pt of a point of the RAW record (before clean strips the sizes): bubble area is proportional to size."""
    mk = xy.get('marker') or {}
    bs = xy.get('bubble_scale') or {}
    if xy.get('kind') == 'bubble' and bs.get('diameter_pt') and bs.get('value') and p.get('size'):
        return bs['diameter_pt'] * math.sqrt(max(p['size'], 0) / bs['value']) / 2.0
    pm = p.get('marker') or mk
    return (p.get('d_pt') or pm.get('w_pt') or 3.2) / 2.0


FREE_NOTE_GAP = 14.0     # pt between a label block and its point's edge beyond which the label is a free note


def _label_sides(xy, sx, sy):
    """label placement as a CATEGORY (ADR-0011 amended by the Generate guard): the gallery's per-point offset from the
    point centre is not input any more. What stays is the side of the point the label sits on (inside | above | below |
    left | right | leader). The builder places the block by its own rule (gap, collision test)."""
    pts = xy.get('points', [])
    leader_pts = {l.get('point') for l in xy.get('lines', []) if l.get('role') == 'leader' and l.get('point') is not None}
    mk = xy.get('marker') or {}
    for L in xy.get('labels', []):
        j = L.get('point')
        if j is None or not L.get('offset_pt') or j >= len(pts):
            continue
        p = pts[j]
        r = point_radius(xy, p)
        st = tstyle(dict(L['style'], text=''))
        pad, asc, desc = C.metrics(st)
        o = L['offset_pt']
        wd = max(C.text_width(t, st) for t in L['lines'])
        x0 = o[0][0] - pad
        x1 = x0 + wd
        top = o[0][1] - asc
        bot = o[-1][1] + desc
        bw, bh = x1 - x0, bot - top
        cxm, cym = (x0 + x1) / 2, (top + bot) / 2
        if max(math.hypot(a, b) for a in (x0, x1) for b in (top, bot)) <= 1.05 * r:
            side = 'inside'          # the whole block lies within the point
        else:
            hg, vg = max(x0, -x1), max(top, -bot)
            if hg > vg and hg > 0:
                side = 'right' if x0 > -x1 else 'left'
            elif vg > 0:
                side = 'below' if top > -bot else 'above'
            else:
                side = 'inside'
        L['side'] = 'leader' if j in leader_pts and side != 'inside' else side
        qx, qy = min(max(0.0, x0), x1), min(max(0.0, top), bot)
        if j not in leader_pts and math.hypot(qx, qy) - r > FREE_NOTE_GAP:
            # far from its point and no leader: a free note written at a place in the plot (data units), not a point label
            cx0, cy0 = sx(p['x']), sy(p['y'])
            L['at'] = [[R(sx.invert(cx0 + q[0]), 6), R(sy.invert(cy0 + q[1]), 6)] for q in o]
            L.pop('side', None)


    _merge_point_labels(xy)


def _merge_point_labels(xy):
    """a name and a value written one under the other on the same side of a point are ONE label block of 2+ lines (the
    builder places a block, not two strings): merged in the order of their vertical offset, per-line styles kept."""
    by = {}
    for L in xy.get('labels', []):
        if L.get('point') is not None and L.get('side') in ('inside', 'above', 'below', 'right', 'left') and L.get('offset_pt'):
            by.setdefault((L['point'], L['side']), []).append(L)
    drop = set()
    for (j, side), grp in by.items():
        if len(grp) < 2:
            continue
        grp.sort(key=lambda L: L['offset_pt'][0][1])
        first = grp[0]
        lines, lst = [], {}
        for L in grp:
            for t in L['lines']:
                if L['style'] != first['style']:
                    lst[str(len(lines))] = L['style']
                lines.append(t)
        first['lines'] = lines
        if lst:
            first['line_styles'] = lst
        drop.update(id(L) for L in grp[1:])
    xy['labels'] = [L for L in xy.get('labels', []) if id(L) not in drop]

def _segments(A, ticks, kn, log):
    """an axis with a break: ticks that are linear in runs, with the run slopes changing where the axis is broken, become
    `segments` [[from, to], ...] (the visible value ranges) and `break_gap` (the share of the axis length left empty at
    each break). Returns False (and leaves A alone) when that model does not reproduce the tick places."""
    kn = sorted(kn, key=lambda q: q[1])
    if len(kn) < 2:
        return False
    sl = [abs((kn[i + 1][1] - kn[i][1]) / ((kn[i + 1][0] - kn[i][0]) or 1e-12)) for i in range(len(kn) - 1)]
    ref = max(sl)                       # a break only compresses the axis: the steepest pair shows the true scale
    if ref <= 0 or all(x >= 0.95 * ref for x in sl):
        return False
    runs, cur = [], [0]
    for i in range(1, len(kn)):
        if sl[i - 1] < 0.95 * ref:      # the pair (i-1, i) spans a break
            runs.append(cur); cur = [i]
        else:
            cur.append(i)
    runs.append(cur)
    sgn = 1.0 if kn[-1][0] >= kn[0][0] else -1.0

    def run_slope(r):                   # frac per value unit, signed along the axis
        return sgn * ref
    segs, gaps = [], []
    for ri, r in enumerate(runs):
        lo_v, hi_v = kn[r[0]][0], kn[r[-1]][0]
        s_ = run_slope(r)
        if ri == 0:
            f0 = kn[r[0]][1]
            if f0 > 0.004:
                lo_v = lo_v - f0 / s_
        if ri == len(runs) - 1:
            f1 = kn[r[-1]][1]
            if f1 < 0.996:
                hi_v = hi_v + (1 - f1) / s_
        segs.append([R(lo_v, 6), R(hi_v, 6)])
        if ri:
            gaps.append(R(kn[r[0]][1] - kn[runs[ri - 1][-1]][1], 4))
    # the model must give back every tick place
    probe = dict(scale='linear', min=segs[0][0], max=segs[-1][1], segments=segs, break_gap=gaps, ticks=[])
    try:
        sc = BL.AxisScale(probe, 0.0, 1.0)
    except Exception:
        return False
    if max(abs(sc(v) - f) for v, f in kn) > 0.006:
        return False
    A['segments'] = segs
    A['scale'] = 'linear'                 # the run slopes are linear in the value (the probe above was linear)
    A['break_gap'] = gaps[0] if len(set(gaps)) == 1 else gaps
    A['min'], A['max'] = segs[0][0], segs[-1][1]
    for t in ticks:
        f = t.pop('frac', None)
        if f is not None and t.get('value') is None:
            t['value'] = R(sc.invert(f), 6)
    return True


def _unfrac(A):
    """axis ticks lose their `frac` (a position taken from the original plot). A hand-spaced axis whose ticks are equally
    spaced becomes scale 'stops' (ticks equally spaced by index, values interpolated between them); any other broken
    axis is refitted as plain linear / log through its labelled ticks (documented limit: the gallery's uneven break
    spacing is not reproduced). Text-only ticks get the data value at their place."""
    ticks = A.get('ticks', [])
    if not any(t.get('frac') is not None for t in ticks):
        return
    old_log = A.get('scale') == 'log'
    fr = sorted(t['frac'] for t in ticks if t.get('frac') is not None)
    d = [b - a for a, b in zip(fr, fr[1:])]
    piece = bool(A.get('scale_note'))
    if piece and len(fr) >= 3 and (max(d) - min(d)) <= 0.08 * (sum(d) / len(d)):
        ticks.sort(key=lambda t: t['frac'])
        vv = [t['value'] for t in ticks if t.get('value') is not None]
        for t in ticks:
            t.pop('frac', None)
        A['scale'] = 'stops'
        if old_log:
            A['interp'] = 'log'
        if len(vv) >= 2:
            A['min'], A['max'] = vv[0], vv[-1]
        return
    kn = [(t['value'], t['frac']) for t in ticks if t.get('value') is not None and t.get('frac') is not None]
    lo, hi = A['min'], A['max']
    if piece and len(kn) >= 2 and _segments(A, ticks, kn, old_log):
        return
    if piece and len(kn) >= 2:
        best = None
        for kind in ('log', 'linear') if old_log else ('linear', 'log'):
            if kind == 'log' and any(v <= 0 for v, _ in kn):
                continue
            vals = [math.log10(v) if kind == 'log' else v for v, _ in kn]
            f = fit(vals, [q for _, q in kn])
            if f and (best is None or f[2] < best[1][2]):
                best = (kind, f)
        if best:
            kind, (a, b, _) = best
            lo, hi = (0 - b) / a, (1 - b) / a
            if kind == 'log':
                lo, hi = 10 ** lo, 10 ** hi
            A['scale'], A['min'], A['max'] = kind, R(lo, 6), R(hi, 6)
    lg = A.get('scale') == 'log'
    lo, hi = A['min'], A['max']
    for t in ticks:
        f = t.pop('frac', None)
        if f is not None and t.get('value') is None:
            t['value'] = R(10 ** (math.log10(lo) + f * (math.log10(hi) - math.log10(lo))) if lg else lo + f * (hi - lo), 6)


def _generate_clean(xy):
    """last pass of clean(): names and units that the Generate guard accepts as user-level data."""
    for p in xy.get('points', []):
        p['x_value'], p['y_value'] = p.pop('x'), p.pop('y')
    def _mk(mk):
        w, h = mk.pop('w_pt', None), mk.pop('h_pt', None)
        if w is not None:
            mk['size_pt'] = R(w, 2)
            if h is not None and abs(h - w) > 0.01:
                mk['aspect'] = R(h / w, 3)
    if xy.get('marker'):
        _mk(xy['marker'])
    for p in xy.get('points', []):
        if p.get('marker'):
            _mk(p['marker'])
    for L in xy.get('labels', []):
        L.pop('offset_pt', None)
        L.pop('origin_pt', None)
        if L.get('at'):
            L.pop('point', None)
    xy['lines'] = [l for l in xy.get('lines', []) if not l.get('offset_pt') and l.get('role') != 'leader']
    for l in xy['lines']:
        l.pop('point', None)
    return xy


def _same_line(a, b):
    return a.get('role') == b.get('role') and a.get('pen') == b.get('pen') and \
        json.dumps([a.get('at'), a.get('subpaths'), a.get('point'), a.get('offset_pt')]) ==         json.dumps([b.get('at'), b.get('subpaths'), b.get('point'), b.get('offset_pt')])


def clean(xy):
    """user-level record for the builder (ADR-0020: no EMF coordinate or size). Removed: every `dpt` residual, every
    draw index `z` / `mask_z`, redraw counts `draws`, per-bubble `d_pt`, the plot box, legend `at_plot_pt` and
    `swatch_pt`, size-key `diameter_pt` / `centre_from_plot_br_pt` / `mask_diameter_pt`, tick-mark lengths, duplicate
    (redrawn) lines and the literal break masks. What stays: values in data units, strings, styles, pens by role,
    colours, label placement per point (ADR-0011: `offset_pt` from the point centre, an input), annotations anchored in
    data units, axis-break positions in data units, and for a bubble chart whose size key does not set the scale,
    `bubble_scale` as a share of the chart height (the gallery bubble-size setting)."""
    import copy
    xy = copy.deepcopy(xy)
    H = xy['layout']['box_pt'][1]
    sx, sy = BL.scales(xy, xy['layout']['plot_pt'])
    px0, py0, pw, ph = xy['layout']['plot_pt']
    _label_sides(xy, sx, sy)
    # axis titles the role classifier missed (a centred free label under the x tick labels, a label above the plot's
    # top-left): they are titles, so they take the title rules instead of a data-unit or point-relative position
    keep = []
    for L in xy.get('labels', []):
        if L.get('angle_deg'):
            keep.append(L); continue
        if L.get('point') is not None and L.get('offset_pt'):
            p = xy['points'][L['point']]
            c0 = (sx(p['x']), sy(p['y']))
            P = [(c0[0] + o[0], c0[1] + o[1]) for o in L['offset_pt']]
        elif L.get('at'):
            P = [(sx(q[0]), sy(q[1])) for q in L['at']]
        else:
            keep.append(L); continue
        t_ = ' '.join(L['lines']).strip()
        if C.parse_value(t_) is not None and len(''.join(ch_ for ch_ in t_ if not (ch_.isdigit() or ch_ in '.,'))) <= 4:
            # a stray tick label ('0.5', '500M€'), never a title
            keep.append(L); continue
        st = tstyle(dict(L['style'], text=''))
        wd = max(C.text_width(t, st) for t in L['lines'])
        mid = P[0][0] + wd / 2
        if P[0][1] - st.size > py0 + ph + 2 and abs(mid - (px0 + pw / 2)) < 0.25 * pw and not xy['axes']['x'].get('title'):
            xy['axes']['x']['title'] = dict(lines=L['lines'], style=L['style'])
            continue
        if P[-1][1] < py0 - 2 and P[0][0] < px0 + 0.3 * pw and not xy['axes']['y'].get('title') and len(L['lines']) <= 2:
            xy['axes']['y']['title'] = dict(lines=L['lines'], style=L['style'])
            continue
        keep.append(L)
    xy['labels'] = keep
    xt = xy['axes']['x'].get('title')
    if xt and len(xt['lines']) > 1 and C.parse_value(xt['lines'][0]) is not None:
        v = C.parse_value(xt['lines'][0])               # a tick label fused into the title block (123, 244)
        if not any(t.get('value') == v for t in xy['axes']['x']['ticks']):
            xy['axes']['x']['ticks'].append(dict(value=v, text=xt['lines'][0]))
        xt['lines'] = xt['lines'][1:]
    plot_pt = xy['layout']['plot_pt']
    old_px = [(sx(p['x']), sy(p['y'])) for p in xy['points'] if p.get('x') is not None]
    del xy['layout']
    xy['frame'].pop('z', None)
    for a, A in xy.get('axes', {}).items():
        for t in A.get('ticks', []):
            t.pop('dpt', None)
        tm = A.get('tick_mark')
        if tm:
            A['tick_mark'] = dict(pen=tm['pen'])
        if A.get('title'):
            A['title'].pop('dpt', None)
        _unfrac(A)
        A.pop('scale_note', None)
        if not A.get('ticks') and not A.get('segments'):
            A['tick_labels'] = False          # the original prints no scale on this axis (only its own words, e.g. Low / High)
    # the axis refit (_unfrac: segments / stops / linear) changed the value scale: keep every point at its place
    sx2, sy2 = BL.scales(xy, plot_pt)
    for p, (qx, qy) in zip([p for p in xy['points'] if p.get('x') is not None], old_px):
        nx, ny = R(sx2.invert(qx), 6), R(sy2.invert(qy), 6)
        if xy['axes']['x'].get('segments'):
            p['x'] = nx
        if xy['axes']['y'].get('segments'):
            p['y'] = ny
    for p in xy.get('points', []):
        for k_ in ('z', 'draws', 'd_pt'):
            p.pop(k_, None)
    sk = xy.get('size_key')
    bs = xy.get('bubble_scale')
    if sk:
        has_mask = bool(sk.get('mask_diameter_pt'))
        for k_ in ('diameter_pt', 'centre_from_plot_br_pt', 'mask_diameter_pt', 'mask_z', 'z', 'dpt'):
            sk.pop(k_, None)
        sk['mask'] = has_mask
    if bs:
        if bs.get('ref') == 'size_key':
            xy['bubble_scale'] = dict(ref='size_key')
        else:
            xy['bubble_scale'] = dict(ref='value', value=bs['value'], diameter_h=R(bs['diameter_pt'] / H, 5))
    for it in xy.get('legend', []):
        for k_ in ('at_plot_pt', 'dpt', 'swatch_pt'):
            it.pop(k_, None)
    for L in xy.get('labels', []):
        L.pop('dpt', None)
        L.pop('origin_pt', None)
    for pl in xy.get('plot_lines', []):
        pl.pop('z', None)
    # axis breaks: white mask + 2 slanted pens (drawn twice by gallery) -> axes.<a>.breaks [{value}]
    lines, brk = [], [l for l in xy.get('lines', []) if l['role'] == 'break_mark']
    for l in xy.get('lines', []):
        l.pop('z', None)
        if l['role'] == 'break_mark':
            continue
        if any(_same_line(l, m) for m in lines):      # gallery draws trend lines twice: one line in the data
            continue
        lines.append(l)
    xy['lines'] = lines
    shapes = []
    xa, ya = xy['axes'].get('x', {}), xy['axes'].get('y', {})
    for sh in xy.get('shapes', []):
        sh.pop('z', None)
        if brk and sh.get('role') == 'mask' and len(sh['subpaths']) == 1 and len(sh['subpaths'][0]['at']) == 4:
            P = sh['subpaths'][0]['at']
            xs = [q[0] for q in P]; ys = [q[1] for q in P]
            fx = abs(sum(xs) / 4 - xa.get('min', 0)) / (abs(xa.get('max', 1) - xa.get('min', 0)) or 1)
            fy = abs(sum(ys) / 4 - ya.get('min', 0)) / (abs(ya.get('max', 1) - ya.get('min', 0)) or 1)
            a = 'x' if fy < fx else 'y'          # the glyph sits on the axis it breaks
            sxn, syn = (sx2, sy2) if xy['axes'][a].get('segments') else (sx, sy)
            v = R(sxn.invert(sum(sx(q) for q in xs) / 4) if a == 'x' else syn.invert(sum(sy(q) for q in ys) / 4), 6)
            br = xy['axes'][a].setdefault('breaks', [])
            if not any(abs(b['value'] - v) < 1e-6 for b in br):
                br.append(dict(value=v, pen=brk[0]['pen']))
            continue
        sh['role'] = 'band' if sh.get('role') == 'mask' else sh.get('role')
        shapes.append(sh)
    if shapes:
        xy['shapes'] = shapes
    else:
        xy.pop('shapes', None)
    return _generate_clean(xy)


CALIB_OUT = os.path.join(HERE, 'bubble_scatter_calib.py')


def _add_notes(cx, raw, pg, box):
    """slide text boxes the author put over the chart (a native `TextBox` of the slide, e.g. 'Reduce Cost' / 'Raise Price'
    on slide 96) become free notes: `labels` with `at` in DATA units (the same typed record as every other free note).
    Only a box whose text is a chart note: it lies inside the chart box and is not the source line."""
    import re
    n = pg['slide']
    f = os.path.join(os.path.dirname(os.path.dirname(HERE)), '..', 'source', 'unpacked', 'ppt', 'slides', 'slide%d.xml' % n)
    f = os.path.normpath(os.path.join(HERE, '..', '..', '..', 'source', 'unpacked', 'ppt', 'slides', 'slide%d.xml' % n))
    want = {e['name']: e['text'] for e in pg.get('extras') or [] if e.get('text')}
    if not want or not os.path.exists(f):
        return
    xml = open(f, encoding='utf8').read()
    sx, sy = BL.scales(raw, raw['layout']['plot_pt'])
    for m in re.finditer(r'<p:sp>.*?</p:sp>', xml, re.S):
        t = m.group(0)
        nm = (re.findall(r'name="([^"]+)"', t) or [''])[0]
        if nm not in want:
            continue
        off = re.search(r'<a:off x="(-?\d+)" y="(-?\d+)"/>', t)
        sz = re.search(r'sz="(\d+)"', t)
        face = re.search(r'typeface="([^"]+)"', t)
        if not off or not sz:
            continue
        x0, y0 = int(off.group(1)), int(off.group(2))
        if not (box[0] <= x0 <= box[0] + box[2] and box[1] <= y0 <= box[1] + box[3]):
            continue
        lst = dict(font=(face.group(1) if face else 'Arial').upper(), size_pt=int(sz.group(1)) / 100.0, bold=False, italic=False,
                   underline=False, color='000000')
        st = tstyle(lst)
        px = (x0 - box[0]) / 12700.0 + 7.2
        base = (y0 - box[1]) / 12700.0 + 3.6 + C.metrics(st)[1]
        cx.setdefault('labels', []).append(dict(lines=[want[nm]], style=lst, role='note', at=[[R(sx.invert(px), 6), R(sy.invert(base), 6)]]))


def main():
    data, raw, diags = {}, {}, {}
    for n, k in family_charts():
        spec = X.load_spec(n)
        pg = json.load(open(os.path.join(C.GEN_DATA, 'slide%03d.json' % n), encoding='utf-8'))
        box = pg['charts'][k]['placement_emu']
        ch = next(c for c in spec['charts'] if list(c['box_emu']) == list(box))
        try:
            xy, dg = chart_xy(n, k, ch, pg)
        except Exception as ex:
            import traceback
            print('slide %d chart %d: %r %s' % (n, k, ex, traceback.format_exc().splitlines()[-3]))
            continue
        raw.setdefault(str(n), {})[str(k)] = xy
        cx_ = clean(xy)
        _add_notes(cx_, xy, pg, box)
        data.setdefault(str(n), {})[str(k)] = cx_
        diags['%d.%d' % (n, k)] = dg
    with open(OUT, 'w', encoding='utf-8') as f:
        f.write('"""GENERATED by bubble_scatter_extract.py - user-level inputs of the gallery bubble / scatter charts.\n'
                'DATA[slide][chart_index] = xy record (schema: skill-src/types/bubble_scatter.md). No EMF coordinate or\n'
                'size (see bubble_scatter_extract.clean). Do not edit by hand."""\n')
        f.write('import json\nDATA = json.loads(r"""\n')
        f.write(json.dumps(data, ensure_ascii=False, separators=(',', ':')))
        f.write('\n""")\n')
    print('wrote %d charts -> %s' % (sum(len(v) for v in data.values()), OUT))
    if '--rules' in sys.argv:
        rules(raw)


def rules(data):
    """residuals (original - rule) per rule family, to calibrate the constants in bubble_scatter_layout."""
    acc = collections.defaultdict(list)
    for n, chs in data.items():
        for k, xy in chs.items():
            for a in ('x', 'y'):
                ax = xy['axes'].get(a) or {}
                for t in ax.get('ticks', []):
                    if t.get('dpt'):
                        acc['%s_tick dx' % a].append(t['dpt'][0]); acc['%s_tick db' % a].append(t['dpt'][1])
                for d in (ax.get('title') or {}).get('dpt', []):
                    acc['%s_title dx' % a].append(d[0]); acc['%s_title db' % a].append(d[1])
            for d in (xy.get('size_key') or {}).get('dpt', []):
                acc['sizekey dx'].append(d[0]); acc['sizekey db'].append(d[1])
            for it in xy.get('legend', []):
                for d in it.get('dpt', []):
                    acc['legend dx'].append(d[0]); acc['legend db'].append(d[1])
    for key, v in sorted(acc.items()):
        v = sorted(v)
        q = lambda f: v[min(len(v) - 1, int(f * len(v)))]
        print('%-14s n=%3d median %7.2f  IQR %6.2f..%6.2f  min %7.2f max %7.2f  |<=0.3| %d' % (
            key, len(v), statistics.median(v), q(.25), q(.75), v[0], v[-1], sum(abs(x - statistics.median(v)) <= 0.3 for x in v)))


if __name__ == '__main__':
    main()
