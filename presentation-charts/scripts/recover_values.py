"""recover_values.py - value recovery for the chart types that have no stacks (grill-2 Q4).

recover(ctype, prims, labels, lines, det, box_emu) -> dict(kind, items[], checks[], axes{})
  checks[] = {i, text, meaning, got, label, ok}: one per numeric label that this recovery can explain.

  axes      x / y fits from the derived value_axis_x / value_axis_y tick strings: value = a*pos + b (linear*, broken:
            the longest linear run), log10(value) = a*pos + b (log).
  pie       slices = curved fill paths; sweep from pie_preset.fit_slice. share = sweep / 360. A % label is checked
            against the share of the slice whose angular range contains the label centre (seen from the pie centre),
            or of the nearest slice; a value label against k * share with k = sum(values) / sum(shares).
  bubble    bubbles = curved fill paths / fill ellipses, bbox >= 6 pt. (x, y) from the axes; size = k * area, k from the
            size-key caption number when there is one (independent truth), else least squares through the labels.
            A label belongs to the bubble that contains its centre, else the nearest bubble edge within 30 pt, else the
            bubble at the far end of a leader line. It is checked against size, x and y; the meaning that explains the
            most labels on the chart is used for all of them.
  scatter   markers (small fills, 3-14 pt) -> (x, y); labels as for bubble, meanings x | y.
  line      series polylines (role series): every vertex -> y. A numeric label within 4 pt horizontally of a vertex and
            within 25 pt above/below it is checked against y (axis) or a*y_pos+b fitted through the labels (no axis).
  area      polygon segments: the label is checked against the band thickness at the label's x (axis value per pt, or
            % of the full height on area_100).
  gantt     no numeric labels; bars (rect / thick line / home plate) get start / end in header units: the header
            strings (months, quarters, years) are indexed by position, index = a*x + b.
  floating_column  handled by emf_to_spec (end_value / start_value meanings).
"""
import math, os, collections, re
from derive_features import parse_value, text_box, bbox_pts
import pie_preset as PP


def label_numbers(text):
    t = text.strip()
    v = parse_value(t)
    if v:
        return [v]
    m = re.match(r'^(.*?)\s*\(([^()]*)\)\s*$', t)
    out = []
    if m:
        for part in (m.group(1), m.group(2)):
            pv = parse_value(part) if part.strip() else None
            if pv:
                out.append(pv)
        if len(out) == (2 if m.group(1).strip() else 1):
            return out
    return []


def agree(got, v, dec, rel=0.02):
    return got is not None and abs(abs(got) - abs(v)) <= 0.5 * 10 ** -dec + rel * abs(v) + 1e-9


def centre(l):
    b = text_box(dict(text=l['text'], font=l['font'], size_pt=l['size_pt'], bold=l['bold'], italic=l['italic'],
                      x=l['x'], y=l['y'], angle_deg=l['angle_deg']))
    if b is None:
        return l['x'], l['y']
    return b[0] + b[2] / 2, b[1] + b[3] / 2


def lsq(xs, ys):
    n = len(xs); mx = sum(xs) / n; my = sum(ys) / n
    sxx = sum((x - mx) ** 2 for x in xs)
    if not sxx:
        return None
    a = sum((x - mx) * (y - my) for x, y in zip(xs, ys)) / sxx
    return a, my - a * mx


AXIS_IDS = set()


def axis_fit(prims, ax, orient):
    """ax = one derived value_axis_* entry. Returns dict(a, b, scale, residual) or None."""
    if not ax:
        return None
    want = set(ax['values'])
    pts, cand = [], []
    # tick marks: short black lines perpendicular to the axis; a tick label's position is snapped to the tick within
    # 4 pt (the text-box centre differs from the tick by up to ~1.5 pt, which biased b on 46)
    tk = [l for l in prims if l['k'] == 'line' and l.get('color') == '000000' and len(l['pts']) == 2
          and math.dist(*l['pts']) <= 8 and (abs(l['pts'][0][1] - l['pts'][1][1]) < 0.05 if orient == 'y' else abs(l['pts'][0][0] - l['pts'][1][0]) < 0.05)]
    for t in prims:
        if t['k'] == 'text' and t['text'] in want and not t['angle_deg']:
            pv = parse_value(t['text'])
            b = text_box(t)
            if pv and b:
                pos = b[1] + b[3] / 2 if orient == 'y' else b[0] + b[2] / 2
                near = [l['pts'][0][1] if orient == 'y' else l['pts'][0][0] for l in tk]
                near = [q for q in near if abs(q - pos) <= 4]
                if near:
                    pos = min(near, key=lambda q: abs(q - pos))
                oth = b[0] + b[2] if orient == 'y' else b[1] + b[3] / 2   # y labels share a right edge, x labels a baseline row
                cand.append((pos, pv['value'], oth, t['i']))
    # grill-3 Q6 (196): an x label '0'/'10' also matches the y axis '0'/'10'. Keep only the largest row/column of labels.
    if cand and os.environ.get('MK_NO_AXIS_CLUSTER') != '1':
        best_c = max(cand, key=lambda c: sum(1 for d in cand if abs(d[2] - c[2]) <= 3))
        cand = [c for c in cand if abs(c[2] - best_c[2]) <= 3]
    for pos, val, _, ti in cand:
        pts.append((pos, val))
        AXIS_IDS.add(ti)
    byv = {}
    for p, v in pts:
        byv.setdefault(v, p)
    pts = sorted(((p, v) for v, p in byv.items()))
    if len(pts) < 2:
        return None
    scale = ax.get('scale') or 'linear'
    if scale == 'unsigned_mirrored':
        z = [p for p, v in pts if v == 0]
        if z:
            pts = [(p, -v if (p > z[0] if orient == 'y' else p < z[0]) else v) for p, v in pts]
    if scale == 'log':
        pts = [(p, math.log10(v)) for p, v in pts if v > 0]
    if scale in ('broken', 'linear_nudged'):   # nudged: fit the longest linear run, the shifted end label is kept literally
        best = None
        for k in range(1, len(pts)):
            for run in (pts[:k], pts[k:]):
                if len(run) >= 2:
                    f = lsq([p for p, _ in run], [v for _, v in run])
                    if f and (best is None or len(run) > len(best[1])):
                        r = max(abs(v - (f[0] * p + f[1])) for p, v in run)
                        if r <= 0.01 * (abs(run[-1][1] - run[0][1]) or 1):
                            best = (f, run)
        if best:
            pts = best[1]
    if scale == 'linear_rounded':
        # printed labels are rounded (0 3 5 8 10 13 = 2.6 steps): the ticks are evenly spaced, so fit the tick INDEX
        # on position and map the index through the end labels; residual = position residual of the ticks (pt)
        ks = list(range(len(pts)))
        g = lsq([p for p, _ in pts], ks)
        if not g:
            return None
        step = (pts[-1][1] - pts[0][1]) / (len(pts) - 1)
        a, b = g[0] * step, pts[0][1] + g[1] * step
        res = max(abs(k - (g[0] * p + g[1])) / abs(g[0]) for (p, _), k in zip(pts, ks))
        return dict(a=a, b=b, scale=scale, residual_pt=round(res, 3), n=len(pts), rounded_labels=True)
    f = lsq([p for p, _ in pts], [v for _, v in pts])
    if not f:
        return None
    res = max(abs(v - (f[0] * p + f[1])) for p, v in pts) / abs(f[0]) if f[0] else None
    return dict(a=f[0], b=f[1], scale=scale, residual_pt=round(res, 3) if res is not None else None, n=len(pts))


def at(fit, pos):
    if not fit:
        return None
    v = fit['a'] * pos + fit['b']
    return 10 ** v if fit['scale'] == 'log' else v


def choose(checks_by_meaning):
    """checks_by_meaning: {meaning: [check...]} -> the meaning that explains most labels."""
    if not checks_by_meaning:
        return None, []
    m = max(checks_by_meaning, key=lambda k: sum(1 for c in checks_by_meaning[k] if c['ok']))
    return m, checks_by_meaning[m]


def recover(ctype, prims, labels, lines, det, box_emu):
    W, H = box_emu[2] / 12700, box_emu[3] / 12700
    AXIS_IDS.clear()
    axes = dict(x=axis_fit(prims, (det.get('value_axis_x') or [None])[0], 'x'),
                y=axis_fit(prims, (det.get('value_axis_y') or [None])[0], 'y'))
    nums = [(l, n) for l in labels for n in label_numbers(l['text']) if l['role'] not in ('axis_tick', 'legend') and l['i'] not in AXIS_IDS]
    out = dict(kind=None, items=[], checks=[], axes=axes)

    if ctype == 'pie':
        sl, cand, cents = [], [], []
        for p in prims:
            if p['k'] == 'fillpath' and p.get('curved') and p.get('fill') not in ('FFFFFF', None):
                sp = max(p['subpaths'], key=lambda s: len(s['pts']))
                cand.append((p, sp))
                if sp['types'][:3] != [0, 1, 3]:
                    try:
                        c = PP.ring_centre(sp)
                    except Exception:
                        c = None
                    if c and c[3] >= 4:
                        cents.append(c)
        for p, sp in cand:
            try:
                if sp['types'][:3] == [0, 1, 3]:
                    cx, cy, r, ri, a0, a1 = PP.fit_slice(sp)
                else:
                    # ring slice: the centre is the median of the ring-centre fits of every slice with >= 4 on-curve
                    # points (a small slice alone has too few points, 210)
                    if not cents:
                        continue
                    near = sorted(cents, key=lambda c: (c[0] - sp['pts'][0][0]) ** 2 + (c[1] - sp['pts'][0][1]) ** 2)
                    cc = sorted(near[:max(1, len(near))], key=lambda c: c[0])
                    mx = sorted(c[0] for c in cents)[len(cents) // 2]; my = sorted(c[1] for c in cents)[len(cents) // 2]
                    cx, cy, r, ri, a0, a1 = PP.fit_slice(sp, (mx, my))
            except Exception:
                continue
            sl.append(dict(i=p['i'], fill=p['fill'], cx=cx, cy=cy, r=r, r_in=ri, a0=a0, a1=a1, sweep=a1 - a0))
        if not sl:
            return out
        # one pie per centre cluster (dashboards with several pies)
        pies = []
        for s in sl:
            for g in pies:
                if math.hypot(g[0]['cx'] - s['cx'], g[0]['cy'] - s['cy']) < 6:
                    g.append(s); break
            else:
                pies.append([s])
        for g in pies:
            tot = sum(s['sweep'] for s in g)
            for s in g:
                s['share'] = 100 * s['sweep'] / tot if tot else None
        out['kind'] = 'pie'; out['items'] = sl
        by = collections.defaultdict(list)
        for l, n in nums:
            c = centre(l)
            best = None
            for s in sl:
                ang = math.degrees(math.atan2(c[1] - s['cy'], c[0] - s['cx']))
                for a in (ang, ang + 360, ang - 360):
                    if s['a0'] <= a <= s['a1'] and math.hypot(c[0] - s['cx'], c[1] - s['cy']) <= s['r'] * 1.8:
                        best = s; break
                if best:
                    break
            if best is None:
                best = min(sl, key=lambda s: abs(math.hypot(c[0] - s['cx'], c[1] - s['cy']) - s['r']))
            if n['pct']:
                by['share'].append(dict(i=l['i'], text=l['text'], meaning='share', got=best['share'], label=n['value'],
                                        ok=agree(best['share'], n['value'], n['decimals'])))
            else:
                by['value_raw'].append((l, n, best))
        out['checks'] += by.get('share', [])
        vr = by.get('value_raw', [])
        if len(vr) >= 2:
            k = sum(abs(n['value']) for _, n, _ in vr) / (sum(s['share'] for _, _, s in vr) or 1)
            for l, n, s in vr:
                out['checks'].append(dict(i=l['i'], text=l['text'], meaning='k*share', got=k * s['share'], label=n['value'],
                                          ok=agree(k * s['share'], n['value'], n['decimals'], 0.03)))
        return out

    if ctype in ('bubble', 'scatter'):
        pts = []
        for p in prims:
            if p['k'] in ('fillpath', 'fillellipse', 'poly') and p.get('fill') not in ('FFFFFF', None):
                if p['k'] == 'fillellipse':
                    b = (p['x'], p['y'], p['w'], p['h'])
                else:
                    q = p['pts'] if p['k'] == 'poly' else [r for s in p['subpaths'] for r in s['pts']]
                    if not q:
                        continue
                    b = bbox_pts(q)
                big = ctype == 'bubble' and (p['k'] == 'fillellipse' or p.get('curved')) and b[2] >= 6
                small = ctype == 'scatter' and 2.5 <= b[2] <= 16 and 2.5 <= b[3] <= 16
                if (big or small) and b[2] < 0.6 * W:
                    pts.append(dict(i=p['i'], fill=p['fill'], cx=b[0] + b[2] / 2, cy=b[1] + b[3] / 2, r=b[2] / 2,
                                    area=math.pi * (b[2] / 2) * (b[3] / 2)))
        if ctype == 'bubble':
            pts = [q for q in pts if not (q['fill'] in ('000000',) and q['r'] < 3)]
        for q in pts:
            q['x'] = at(axes['x'], q['cx']); q['y'] = at(axes['y'], q['cy'])
        out['kind'] = 'points'; out['items'] = pts
        if not pts:
            return out
        # size key: a size_key line (outlined circle) + a numeric string inside / next to it
        k_size = None
        sk = [l for l in lines if l['role'] == 'size_key']
        if sk and ctype == 'bubble':
            b = bbox_pts(sk[0]['pts'])
            for l, n in nums:
                c = centre(l)
                if b[0] - 5 <= c[0] <= b[0] + b[2] + 5 and b[1] - 5 <= c[1] <= b[1] + b[3] + 5 and not n['pct']:
                    k_size = abs(n['value']) / (math.pi * (b[2] / 2) * (b[3] / 2)); out['size_key'] = dict(text=l['text'], i=l['i'])
                    key_i = l['i']
                    break
        lead = [l for l in lines if l['role'] == 'leader']
        def owner(l):
            c = centre(l)
            ins = [q for q in pts if math.hypot(c[0] - q['cx'], c[1] - q['cy']) <= q['r']]
            if ins:
                return min(ins, key=lambda q: q['r'])
            for L in lead:
                e = [L['pts'][0], L['pts'][-1]]
                for a, z in (e, e[::-1]):
                    if math.hypot(a[0] - c[0], a[1] - c[1]) <= 30:
                        near = [q for q in pts if math.hypot(z[0] - q['cx'], z[1] - q['cy']) <= q['r'] + 3]
                        if near:
                            return min(near, key=lambda q: abs(math.hypot(z[0] - q['cx'], z[1] - q['cy']) - q['r']))
            q = min(pts, key=lambda q: math.hypot(c[0] - q['cx'], c[1] - q['cy']) - q['r'])
            return q if math.hypot(c[0] - q['cx'], c[1] - q['cy']) - q['r'] <= 30 else None
        own = [(l, n, owner(l)) for l, n in nums if not (k_size and l['i'] == key_i)]
        own = [(l, n, q) for l, n, q in own if q]
        if ctype == 'bubble' and not k_size:
            nn = [(l, n, q) for l, n, q in own if not n['pct']]
            if len(nn) >= 2:   # least squares through 0, then keep the k that most labels agree with
                best = None
                for _, n0, q0 in nn:
                    k = abs(n0['value']) / q0['area']
                    ok = sum(1 for _, n, q in nn if agree(k * q['area'], n['value'], n['decimals'], 0.05))
                    if best is None or ok > best[1]:
                        best = (k, ok)
                k_size = best[0]; out['size_k_source'] = 'label_fit'
        elif k_size:
            out['size_k_source'] = 'size_key'
        by = collections.defaultdict(list)
        for l, n, q in own:
            for m, got, rel in (('size', k_size * q['area'] if k_size else None, 0.05), ('x', q['x'], 0.02), ('y', q['y'], 0.02)):
                if got is not None:
                    by[m].append(dict(i=l['i'], text=l['text'], meaning=m, got=got, label=n['value'], ok=agree(got, n['value'], n['decimals'], rel)))
        # per label: the first meaning (size, x, y) that agrees; a label no meaning explains counts once as a disagreement
        seen = {}
        for m in ('size', 'x', 'y'):
            for c in by.get(m, []):
                key = (c['i'], c['label'])
                if key not in seen or (c['ok'] and not seen[key]['ok']):
                    seen[key] = c
        out['checks'] = list(seen.values())
        for q in pts:
            if k_size:
                q['size'] = k_size * q['area']
        return out

    if ctype in ('line', 'combo_column_line'):
        ser = [L for L in lines if L['role'] == 'series' and len(L['pts']) >= 2]
        verts = [(L['i'], x, y) for L in ser for x, y in L['pts']]
        out['kind'] = 'polyline'; out['items'] = [dict(i=L['i'], color=L['color'], y_values=[at(axes['y'], y) for _, y in L['pts']]) for L in ser]
        if not verts:
            return out
        pairs = []
        for l, n in nums:
            c = centre(l)
            cand = [(abs(c[1] - y), x, y) for _, x, y in verts if abs(c[0] - x) <= 4 + len(l['text']) * l['size_pt'] * 0.3 and abs(c[1] - y) <= 25]
            if cand:
                _, x, y = min(cand)
                pairs.append((l, n, y))
        if axes['y']:
            for l, n, y in pairs:
                g = at(axes['y'], y)
                out['checks'].append(dict(i=l['i'], text=l['text'], meaning='y', got=g, label=n['value'], ok=agree(g, n['value'], n['decimals'])))
        elif len(pairs) >= 3:
            # robust: every pair of labels defines a fit; keep the one most labels agree with, refit on its inliers
            # (crowded multi-series charts put some labels nearer another series' vertex, 46)
            best = None
            pp = [(y, n) for _, n, y in pairs if not n['pct']] or [(y, n) for _, n, y in pairs]
            for i1 in range(len(pp)):
                for i2 in range(i1 + 1, len(pp)):
                    (y1, n1), (y2, n2) = pp[i1], pp[i2]
                    if abs(y1 - y2) < 3:
                        continue
                    a = (n2['value'] - n1['value']) / (y2 - y1); b = n1['value'] - a * y1
                    inl = [(y, n) for y, n in pp if agree(a * y + b, n['value'], n['decimals'], 0.03)]
                    if best is None or len(inl) > len(best):
                        best = inl
            f = lsq([y for y, _ in best], [n['value'] for _, n in best]) if best and len(best) >= 2 else None
            if f:
                for l, n, y in pairs:
                    g = f[0] * y + f[1]
                    out['checks'].append(dict(i=l['i'], text=l['text'], meaning='label_fit_y', got=g, label=n['value'],
                                              ok=agree(g, n['value'], n['decimals'], 0.03)))
        return out

    if ctype in ('area_stacked', 'area_100'):
        polys = [p for p in prims if p['k'] in ('poly', 'fillpath') and p.get('fill') not in ('FFFFFF', None)]
        def band(p, x):
            q = p['pts'] if p['k'] == 'poly' else [r for s in p['subpaths'] for r in s['pts']]
            ys = []
            for a, b in zip(q, q[1:] + q[:1]):
                if min(a[0], b[0]) <= x <= max(a[0], b[0]) and a[0] != b[0]:
                    ys.append(a[1] + (b[1] - a[1]) * (x - a[0]) / (b[0] - a[0]))
            return (min(ys), max(ys)) if len(ys) >= 2 else None
        out['kind'] = 'area'
        full = None
        for l, n in nums:
            c = centre(l)
            hit = None
            for p in polys:
                bd = band(p, c[0])
                if bd and bd[0] <= c[1] <= bd[1]:
                    hit = (p, bd); break
            if not hit:
                continue
            th = hit[1][1] - hit[1][0]
            if ctype == 'area_100' or n['pct']:
                tops = [band(p, c[0]) for p in polys]
                tops = [t for t in tops if t]
                full = max(t[1] for t in tops) - min(t[0] for t in tops)
                g = 100 * th / full if full else None; m = 'share_at_x'
            elif axes['y']:
                g = abs(axes['y']['a']) * th; m = 'thickness'
            else:
                continue
            out['checks'].append(dict(i=l['i'], text=l['text'], meaning=m, got=g, label=n['value'], ok=agree(g, n['value'], n['decimals'], 0.03)))
        return out

    if ctype == 'gantt':
        MONTHS = ['jan', 'feb', 'mar', 'apr', 'may', 'jun', 'jul', 'aug', 'sep', 'oct', 'nov', 'dec']
        hdr = []
        for l in labels:
            t = l['text'].strip().lower()[:3]
            if t in MONTHS:
                hdr.append((centre(l)[0], MONTHS.index(t), l['text']))
            elif re.fullmatch(r'q[1-4]', t[:2]) and len(t) <= 3:
                hdr.append((centre(l)[0], int(t[1]) - 1, l['text']))
        out['kind'] = 'gantt'
        if len(hdr) >= 3:
            hdr.sort()
            idx, prev = [], None
            off = 0
            for x, k, _ in hdr:   # unwrap Dec -> Jan
                if prev is not None and k + off < prev:
                    off += 12 if k < 12 else 4
                idx.append((x, k + off)); prev = k + off
            f = lsq([x for x, _ in idx], [k for _, k in idx])
            if f:
                cw = 1 / f[0] if f[0] else None
                out['header'] = dict(unit='month' if hdr[0][2][:1].isalpha() and hdr[0][2].lower()[:1] != 'q' else 'quarter',
                                     a=f[0], b=f[1], n=len(idx), cell_pt=cw)
                bars = [p for p in prims if p['k'] == 'rect' and p.get('fill') not in ('FFFFFF', None) and p['h'] >= 4 and p['w'] >= 2]
                for p in bars:
                    # header cells are centred on their label: start of cell k = a*x + b - 0.5
                    out['items'].append(dict(i=p['i'], fill=p['fill'], start=round(f[0] * p['x'] + f[1] + 0.5, 3),
                                             end=round(f[0] * (p['x'] + p['w']) + f[1] + 0.5, 3)))
        return out
    return out
