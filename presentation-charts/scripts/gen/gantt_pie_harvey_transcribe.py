"""gantt_pie_harvey_transcribe.py - OFFLINE transcription of the gallery's USER DATA for the gantt / harvey types.

NOT A BUILDER and never imported by one (like _selftest_trace.py, it reads the Rebuild spec on purpose). It exists
because gen_data/slideNNN.json (extract_data.py, read-only for builders) does not carry the user data of these types:
  * gantt: bars come as absolute slide inches with no row, and all strings of a stack come as one unordered pile;
  * harvey_ball_table (205): extract status 'failed' (a native table, no Chart Picture), so there is no chart record.
What a user would type is recovered here ONCE and frozen in gantt_pie_harvey_gallery.py:
  gantt   header tier texts and their calendar spans, column header texts, row cell texts (merged cells: rowspan,
          colspan; bullets),
          bars (start, end in time units = cells of the finest header tier, colour, label text), milestones (time,
          colour, label text), row bands, label-column fills, shaded periods, extra rules, the bar shape and bar
          thickness options (thickness as a share of the row, a format setting like a column chart's gap width).
          DROPPED (layout; the builder computes it from its own default rules): margins, header height, column widths,
          row heights, home-plate point, milestone size, every label offset.
  harvey  the native table on source slide 205: column headers, row labels, bullet flags, one symbol per cell
          (picture bullet image -> full / half / quarter / three_quarter / check).
Pies are NOT transcribed: gantt_pie_harvey_data reads shares and colours from gen_data (slices) at build time; only the
slice names the user typed (gen_data scrambles them) are listed in gantt_pie_harvey_gallery.PIE (hand-typed below).

Run:  python src/gen/gantt_pie_harvey_transcribe.py      -> rewrites src/gen/gantt_pie_harvey_gallery.py
"""
import os, sys, json, math
from collections import Counter
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import common as C

# measured once over the 6 gallery gantts and 4 pies (scripts in the status file):
GK = {'ARIAL': 0.3465, 'CENTURY GOTHIC': 0.376, 'VERDANA': 0.411, 'CALIBRI': 0.36}   # cell text: baseline = centre + GK x size
CELL_PAD = 2.48            # left text: pen = cell left + CELL_PAD + size/6 ; centred text: advance centre = cell centre + size/6
BULLET_PEN, INDENT_PEN = 10.58, 21.03   # at 12 pt, scaled by size/12: bullet pen and indented text pen from the cell left
PIE_LABEL_K = 2.0 / 3.0    # pie label block anchor on the bisector at 2/3 r (centred text: + size/6, as cells)
EXPL_K = 0.72              # exploded slice: extra label push along the bisector, x explode x r (slide 201: 22.6 pt / 31.2 pt)


def pie_anchor(cx, cy, r, rin, mid_deg, explode):
    """default label block anchor of a slice (pie centre cx, cy; the slice's own apex is pushed by explode x r)."""
    a = math.radians(mid_deg)
    d = (r + rin) / 2.0 if rin > 0 else PIE_LABEL_K * r + (explode * r * (1 + EXPL_K) if explode else 0.0)
    return cx + d * math.cos(a), cy + d * math.sin(a)


def fix_text(s):
    """repair a string that was read as cp1252 instead of UTF-8 (no-op on correctly read specs)."""
    try:
        t = s.encode('cp1252').decode('utf-8')
        return t
    except Exception:
        return s


def _spec(n):
    p = os.path.join(C.SPECS, 'slide%03d.json' % n)
    return json.load(open(p, encoding='utf-8'))


def _style(L):
    return dict(font=(L.get('font') or 'ARIAL').upper(), size_pt=float(L.get('size_pt') or 10), bold=bool(L.get('bold')),
                italic=bool(L.get('italic')), underline=bool(L.get('underline')), color=(L.get('color') or '000000').upper())


def ts(style, default=None):
    s = style or {}
    d = default or C.TextStyle()
    return C.TextStyle(face=(s.get('font') or d.face).upper(), size=float(s.get('size_pt') or d.size), bold=bool(s.get('bold', d.bold)),
                       italic=bool(s.get('italic', d.italic)), underline=bool(s.get('underline', d.underline)),
                       color=(s.get('color') or d.color).upper())


def _pen_x(L):
    st = ts(_style(L))
    pad = C.metrics(st)[0]
    wd = C.text_width(L['text'], st)
    pen = L['x'] + pad
    if abs(L.get('angle_deg') or 0) > 0.5:
        a = math.radians(L['angle_deg'])
        asc = C.metrics(st)[1]
        pen_x = L['x'] + math.cos(a) * pad - math.sin(a) * asc
        pen_y = L['y'] + math.sin(a) * pad + math.cos(a) * asc
        return pen_x, pen_y, wd, st
    return pen, L['y'] + C.metrics(st)[1], wd, st


def _blocks(labels, xtol=3.0):
    """group consecutive single-line labels into blocks (same centre or same left, next baseline within 1.6 x size)."""
    out = []
    labels = sorted([L for L in labels if L['role'] != 'blank' and L['text'].strip()], key=lambda L: _pen_x(L)[1])
    for L in labels:
        px, base, wd, st = _pen_x(L)
        cx = px + wd / 2
        hit = None
        if abs(L.get('angle_deg') or 0) < 0.5:
            for b in out:
                same_x = abs(b['cx'] - cx) < xtol or abs(b['x0'] - px) < 0.6
                if same_x and abs(base - b['bases'][-1] - C.line_pitch(st)) < 0.6 and abs(b['st'].size - st.size) < 0.01 \
                        and abs(b['angle']) < 0.5:
                    hit = b; break
        if hit is not None:
            b = hit
            b['bases'].append(base); b['lines'].append(fix_text(L['text'])); b['x0s'].append(px); b['wds'].append(wd)
            b['x1'] = max(b['x1'], px + wd)
            continue
        out.append(dict(cx=cx, x0=px, x1=px + wd, bases=[base], lines=[fix_text(L['text'])], x0s=[px], wds=[wd], st=st,
                        style=_style(L), angle=L.get('angle_deg') or 0.0, i=L['i']))
    for b in out:
        st = b['st']
        b['mid'] = (b['bases'][0] + b['bases'][-1]) / 2 - GK.get(st.face, 0.35) * st.size
        b['cxs'] = [x + w / 2 for x, w in zip(b['x0s'], b['wds'])]
    return out


# ================================================================================================ pie
def _ang(p, c):
    return math.degrees(math.atan2(p[1] - c[1], p[0] - c[0]))


def _circle(P):
    import numpy as np
    P = np.array(P, float); M = np.c_[2 * P[:, 0], 2 * P[:, 1], np.ones(len(P))]
    c = np.linalg.lstsq(M, (P ** 2).sum(1), rcond=None)[0]
    return float(c[0]), float(c[1]), float(math.sqrt(c[2] + c[0] ** 2 + c[1] ** 2))


def _onc(sp):
    """on-curve points of the Bezier chains of a subpath."""
    P, ty = sp['pts'], sp['types']
    out, k = [], 0
    for i, t in enumerate(ty):
        if t == 3:
            k += 1
            if k % 3 == 0:
                out.append(P[i])
        else:
            k = 0
            if i + 1 < len(ty) and ty[i + 1] == 3:
                out.append(P[i])
    return out


def pie_from_spec(n, ci=0):
    sp = _spec(n)
    ch = sp['charts'][ci]
    W, H = ch['box_emu'][2] / 12700.0, ch['box_emu'][3] / 12700.0
    segs = [g for s in ch['stacks'] for g in s['segments']]
    donut = ch.get('variant') == 'donut'
    # fit the circle(s) on all on-curve points
    pts = [p for g in segs for p in _onc(g['subpaths'][0])]
    cx, cy, r = _circle(pts)
    r_in = 0.0
    if not donut:
        # centre = the apex most slices share (exploded slices have their own apex); r from those slices' arcs
        ap = Counter((round(g['subpaths'][0]['pts'][0][0], 2), round(g['subpaths'][0]['pts'][0][1], 2)) for g in segs)
        (cx, cy), _ = ap.most_common(1)[0]
        ds = [math.hypot(p[0] - cx, p[1] - cy) for g in segs
              if abs(g['subpaths'][0]['pts'][0][0] - cx) < 0.05 and abs(g['subpaths'][0]['pts'][0][1] - cy) < 0.05
              for p in _onc(g['subpaths'][0])[1:]]
        r = sorted(ds)[len(ds) // 2]
    if donut:
        # split by distance: inner arcs
        d = sorted(math.hypot(p[0] - cx, p[1] - cy) for p in pts)
        inner = [p for p in pts if math.hypot(p[0] - cx, p[1] - cy) < (d[0] + d[-1]) / 2]
        outer = [p for p in pts if math.hypot(p[0] - cx, p[1] - cy) >= (d[0] + d[-1]) / 2]
        cx, cy, r = _circle(outer)
        r_in = _circle(inner)[2]
    slices = []
    for g in segs:
        P = g['subpaths'][0]['pts']
        on = _onc(g['subpaths'][0])
        if donut:
            outer = [p for p in P if math.hypot(p[0] - cx, p[1] - cy) > (r + r_in) / 2]
            oon = [p for p in on if math.hypot(p[0] - cx, p[1] - cy) > (r + r_in) / 2] or outer
            # outer arc runs clockwise (increasing screen angle); a zero slice has one outer point
            a0, a1 = _ang(outer[0], (cx, cy)), _ang(oon[-1], (cx, cy))
            if max(math.hypot(q[0] - outer[0][0], q[1] - outer[0][1]) for q in outer) < 0.05:
                a1 = a0
            apex = (cx, cy)
        else:
            apex = P[0]
            a0, a1 = _ang(P[1], apex), _ang(P[-1], apex)
        sweep = (a1 - a0) % 360.0
        if (sweep > 359.9 or sweep < 1e-6) and len(segs) > 1:
            sweep = 0.0                      # a zero-value slice (EMF draws its two edges only)
        if sweep < 1e-6 and len(segs) == 1:
            sweep = 360.0
        ex = math.hypot(apex[0] - cx, apex[1] - cy)
        slices.append(dict(color=g['fill'].upper(), a0=a0, sweep=sweep, explode=ex / r, id=g['id']))
    start = -90.0
    slices.sort(key=lambda s: (round((s['a0'] - start + 0.5) % 360.0, 2), s['sweep'] > 0))
    a0 = slices[0]['a0']
    tot = sum(s['sweep'] for s in slices)
    for s in slices:
        s['share'] = s['sweep'] / tot
    # label blocks -> slices
    blocks = _blocks(ch['labels'])
    total_block = None
    overrides = 0
    for b in blocks:
        st = b['st']
        bx = b['cx'] - st.size / 6.0
        by = b['mid']
        dist = math.hypot(bx - cx, by - cy)
        if donut and dist < r_in * 0.6 or (not donut and dist < r * 0.12 and False):
            total_block = b; continue
        ang = _ang((bx, by), (cx, cy))
        best = None
        acc = a0
        for s in slices:
            rel = (ang - acc) % 360.0
            if rel <= s['sweep'] + 1e-6:
                best = s if best is None else best
            acc += s['sweep']
        if best is None:
            best = min(slices, key=lambda s: abs(((s['a0'] + s['sweep'] / 2) - ang + 180) % 360 - 180))
        best.setdefault('blocks', []).append(b)
    out = []
    acc = a0
    for s in slices:
        rec = dict(color=s['color'], share=round(s['share'], 6), explode=round(s['explode'], 4) if s['explode'] > 0.01 else 0.0)
        bl = s.get('blocks') or []
        if bl:
            b = bl[0]
            lines = [l for bb in bl for l in bb['lines']]
            lab = dict(lines=lines, style=b['style'])
            # default anchor (builder rule) vs actual
            ax, ay = pie_anchor(cx, cy, r, r_in, acc + s['sweep'] / 2, s['explode'] if s['explode'] > 0.01 else 0.0)
            st = b['st']
            pitch = C.line_pitch(st)
            n = len(lines)
            # actual block anchor = advance centre - size/6 ; first baseline - VK + (n-1) pitch / 2
            act_x = b['cx'] - st.size / 6.0
            act_y = b['bases'][0] - C.VK.get(st.face, 0.35) * st.size + (n - 1) * pitch / 2
            dx, dy = act_x - ax, act_y - ay
            if len(bl) > 1 or math.hypot(dx, dy) > 0.5:
                lab['offset_pt'] = [round(dx, 2), round(dy, 2)]
                overrides += 1
            # per-line centre offsets (strings with leading/trailing blanks are still centred on their advance)
            rec['label'] = lab
            rec['name'] = ' '.join(l.strip() for l in lines if not any(ch_.isdigit() for ch_ in l)) or None
        out.append(rec)
        acc += s['sweep']
    rec = dict(type='pie', variant=ch.get('variant'), start_deg=round(a0, 4),
               layout=dict(cx=round(cx / W, 6), cy=round(cy / H, 6), r=round(r / (H / 2), 6),
                           r_in=round(r_in / r, 6) if donut else 0.0),
               separator=dict(color='FFFFFF', width_pt=next((l['width_pt'] for l in ch['lines'] if l['role'] == 'separator'), 1.27)),
               slices=out, overrides=overrides)
    if total_block:
        b = total_block
        st = b['st']; n = len(b['lines'])
        act_x = b['cx'] - st.size / 6.0
        act_y = b['bases'][0] - C.VK.get(st.face, 0.35) * st.size + (n - 1) * C.line_pitch(st) / 2
        rec['total'] = dict(lines=b['lines'], style=b['style'], offset_pt=[round(act_x - cx, 2), round(act_y - cy, 2)])
        rec['overrides'] += 1
    return rec


# ================================================================================================ gantt
def _rc(o):
    return o.get('rect') or o.get('geom')


def _near(v, arr):
    return min(range(len(arr)), key=lambda i: abs(arr[i] - v))


def gantt_from_spec(n, ci=0):
    sp = _spec(n)
    ch = sp['charts'][ci]
    W, H = ch['box_emu'][2] / 12700.0, ch['box_emu'][3] / 12700.0
    lines = ch['lines']
    ax = [l for l in lines if l['role'] == 'axis']
    xs = [p[0] for l in ax for p in l['pts']]; ys = [p[1] for l in ax for p in l['pts']]
    L0, R0, T0, B0 = min(xs), max(xs), min(ys), max(ys)
    TW = R0 - L0

    def is_h(l):
        return len(l['pts']) == 2 and abs(l['pts'][0][1] - l['pts'][1][1]) < 0.01

    def is_v(l):
        return len(l['pts']) == 2 and abs(l['pts'][0][0] - l['pts'][1][0]) < 0.01
    # header bottom = full-width horizontal axis line strictly inside
    hb = min(l['pts'][0][1] for l in ax if is_h(l) and T0 + 1 < l['pts'][0][1] < B0 - 1 and
             min(l['pts'][0][0], l['pts'][1][0]) <= L0 + 0.5)
    # full-height verticals (column edges drawn edge to edge)
    full_x = sorted(set(round(l['pts'][0][0], 2) for l in ax if is_v(l) and abs(min(l['pts'][0][1], l['pts'][1][1]) - T0) < 0.5
                        and abs(max(l['pts'][0][1], l['pts'][1][1]) - B0) < 0.5 and L0 + 0.5 < l['pts'][0][0] < R0 - 0.5))
    # time area start: left edge of the header fill that covers the time tiers (= the rightmost header fill)
    segs = [g for s in ch['stacks'] for g in s['segments']]
    hdr = [g for g in segs if g['kind'] == 'rect' and g['rect'][1] + g['rect'][3] <= hb + 0.6]
    xt0 = max(g['rect'][0] for g in hdr) if hdr else (full_x[-1] if full_x else L0)
    # partial column dividers left of the time area
    part_x = set()
    for l in lines:
        if l['role'] != 'axis' and is_v(l) and L0 + 0.5 < l['pts'][0][0] < xt0 - 0.5 and min(l['pts'][0][1], l['pts'][1][1]) >= hb - 0.5:
            part_x.add(round(l['pts'][0][0], 2))
    edges = sorted(set([round(L0, 2)] + [x for x in full_x if x < xt0 - 0.5] + sorted(part_x) + [round(xt0, 2), round(R0, 2)]))
    # merge edges closer than 1 pt
    E = []
    for e in edges:
        if not E or e - E[-1] > 1.0:
            E.append(e)
    ncol = len(E) - 2
    full_edges = [i for i, e in enumerate(E) if any(abs(e - f) < 0.6 for f in full_x)]
    # header tiers: horizontal lines across the time area inside the header
    tb = sorted(set(round(l['pts'][0][1], 2) for l in lines if is_h(l) and T0 + 0.5 < l['pts'][0][1] < hb - 0.5
                    and min(l['pts'][0][0], l['pts'][1][0]) >= xt0 - 0.6))
    tiers_y = [T0] + tb + [hb]
    ntier = len(tiers_y) - 1
    # tier cell boundaries: vertical lines in each tier band
    labels = [L for L in ch['labels'] if L['role'] != 'blank' and L['text'].strip()]
    # time unit = median finest cell
    cuts = []
    for k in range(ntier):
        y0, y1 = tiers_y[k], tiers_y[k + 1]
        cs = sorted(set(round(l['pts'][0][0], 2) for l in lines if is_v(l) and xt0 + 0.5 < l['pts'][0][0] < R0 - 0.5 and
                        abs(min(l['pts'][0][1], l['pts'][1][1]) - y0) < 0.6 and abs(max(l['pts'][0][1], l['pts'][1][1]) - y1) < 0.6))
        cuts.append([xt0] + cs + [R0])
    fin = cuts[-1]
    widths = sorted(fin[i + 1] - fin[i] for i in range(len(fin) - 1))
    u = widths[len(widths) // 2]
    T = (R0 - xt0) / u

    def tt(x):
        return round((x - xt0) / u, 5)
    tiers = []
    hdr_labels = [L for L in labels if L['y'] < hb - 1 and _pen_x(L)[0] >= xt0 - 2]
    for k in range(ntier):
        y0, y1 = tiers_y[k], tiers_y[k + 1]
        cells = [dict(t0=tt(cuts[k][i]), t1=tt(cuts[k][i + 1]), text=None) for i in range(len(cuts[k]) - 1)]
        for L in hdr_labels:
            px, base, wd, st = _pen_x(L)
            if not (y0 - 1 <= base - GK.get(st.face, .35) * st.size <= y1 + 1):
                continue
            c = (px + wd / 2 - st.size / 6 - xt0) / u
            j = min(range(len(cells)), key=lambda j: 0 if cells[j]['t0'] <= c <= cells[j]['t1'] else min(abs(c - cells[j]['t0']), abs(c - cells[j]['t1'])))
            cells[j]['text'] = fix_text(L['text']); cells[j]['style'] = _style(L)
        tiers.append(cells)
    # header fills and header label cells
    def colspan(x0, x1):
        a = _near(x0, E); b = _near(x1, E)
        return [a, b]
    hfills = []
    for g in hdr:
        r = g['rect']
        hfills.append(dict(cols=colspan(r[0], r[0] + r[2]), color=g['fill'].upper()))
    hb_labels = [L for L in labels if L['y'] < hb - 1 and _pen_x(L)[0] < xt0 - 2]
    hcells = []
    for b in _blocks(hb_labels):
        cxv = b['cx'] - b['st'].size / 6
        fl = [f for f in hfills if E[f['cols'][0]] - 0.5 <= cxv <= E[f['cols'][1]] + 0.5 and f['cols'][1] <= ncol]
        if fl:
            cols = fl[0]['cols']
        else:
            j = max(i for i in range(len(E) - 1) if E[i] <= cxv + 0.5); cols = [j, j + 1]
        # alignment: centred or left
        xc = (E[cols[0]] + E[cols[1]]) / 2
        al = 'c' if abs(cxv - xc) < 1.0 else 'l'
        hcells.append(dict(cols=cols, lines=b['lines'], style=b['style'], align=al))
    # ---------------- rows from the body text blocks in the label columns
    body_labels = [L for L in labels if L['y'] >= hb - 1]
    lab_left = [L for L in body_labels if _pen_x(L)[0] < xt0 - 0.5]
    lab_time = [L for L in body_labels if _pen_x(L)[0] >= xt0 - 0.5]
    bullets = [L for L in lab_left if fix_text(L['text']).strip() == '•']
    lab_left = [L for L in lab_left if L not in bullets]
    # group blocks per column
    def col_of(x):
        return max(i for i in range(len(E) - 1) if E[i] <= x + 0.5)
    blocks = _blocks(sorted(lab_left, key=lambda L: (col_of(_pen_x(L)[0]), L['y'])))
    for b in blocks:
        b['col'] = col_of(b['x0'])
    # row grid: unit = body / N with every block centre on the half grid
    bh = B0 - hb
    mids = [b['mid'] for b in blocks]
    N = None
    for cand in range(1, 80):
        un = bh / cand
        if all(abs(((m - hb) / un * 2) - round((m - hb) / un * 2)) < 0.9 / un * 2 for m in mids):
            N = cand; break
    N = N or max(1, len(blocks))
    un = bh / N
    # per block: unit span. odd half-unit -> one unit; even -> two units (or the merged-cell span from h rules)
    hrules = [l for l in lines if is_h(l) and hb + 0.5 < l['pts'][0][1] < B0 - 0.5]
    occupied = {}
    cells = []
    for b in blocks:
        m2 = int(round((b['mid'] - hb) / un * 2))
        if m2 % 2 == 1:
            lo = (m2 - 1) // 2; hi = lo + 1
        else:
            # merged: nearest h rules covering this column above / below
            ex = E[b['col']] + 1
            ys_ = sorted(set([hb, B0] + [l['pts'][0][1] for l in hrules if min(l['pts'][0][0], l['pts'][1][0]) <= ex <= max(l['pts'][0][0], l['pts'][1][0])]))
            up = max(y for y in ys_ if y <= b['mid'] - 0.5); dn = min(y for y in ys_ if y >= b['mid'] + 0.5)
            lo = int(round((up - hb) / un)); hi = int(round((dn - hb) / un))
            if abs((lo + hi) / 2 - (b['mid'] - hb) / un) > 0.3:
                lo = m2 // 2 - 1; hi = m2 // 2 + 1
        b['lo'], b['hi'] = lo, hi
    # rows: the column with the most blocks defines row spans; units not covered there become their own rows
    main_col = Counter(b['col'] for b in blocks).most_common(1)[0][0]
    spans = sorted(set((b['lo'], b['hi']) for b in blocks if b['col'] == main_col))
    rows = []
    u_ = 0
    for lo, hi in spans:
        while u_ < lo:
            rows.append((u_, u_ + 1)); u_ += 1
        if lo >= u_:
            rows.append((lo, hi)); u_ = hi
    while u_ < N:
        rows.append((u_, u_ + 1)); u_ += 1
    redge_u = [rows[0][0]] + [r[1] for r in rows]
    REDGE = [hb + k * un for k in redge_u]
    weights = [r[1] - r[0] for r in rows]

    def row_of(y):
        for i in range(len(rows)):
            if REDGE[i] - 0.01 <= y <= REDGE[i + 1] + 0.01:
                return i
        return _near(y, [(REDGE[i] + REDGE[i + 1]) / 2 for i in range(len(rows))])
    R = [dict(cells=[], bars=[], milestones=[]) for _ in rows]
    for b in blocks:
        r0 = next(i for i in range(len(rows)) if rows[i][0] <= b['lo'] < rows[i][1])
        r1 = next(i for i in range(len(rows)) if rows[i][0] < b['hi'] <= rows[i][1])
        st = b['st']
        e0, e1 = E[b['col']], E[b['col'] + 1]
        pad = b['x0'] - e0
        s12 = st.size / 12.0
        cxv = b['cx'] - st.size / 6
        rowc = b['bases'][0]
        bl = [L for L in bullets if abs(_pen_x(L)[1] - b['bases'][0]) < 1.5 and col_of(_pen_x(L)[0]) == b['col']]
        cell = dict(col=b['col'], lines=b['lines'], style=b['style'])
        if r1 > r0:
            cell['rowspan'] = r1 - r0 + 1
        if bl:
            cell['bullet'] = True
            cell['bullet_style'] = _style(bl[0])
        elif abs(cxv - (e0 + e1) / 2) < 1.0 and abs(pad - (CELL_PAD + st.size / 6)) > 0.6:
            cell['align'] = 'c'
        # merged across columns: the text runs past its column and the next column of this row is empty
        st_ = ts(b['style'])
        if b['col'] + 1 < ncol and b['x1'] > E[b['col'] + 1] + 1.0 and not any(
                bb is not b and bb['col'] == b['col'] + 1 and bb['lo'] < b['hi'] and bb['hi'] > b['lo'] for bb in blocks):
            cell['colspan'] = 2
        R[r0]['cells'].append(cell)
    # ---------------- body fills
    body_h = B0 - hb
    label_fill, bands, shaded = [], [], []
    bar_segs = []
    for g in segs:
        if g in hdr:
            continue
        r = g['rect']
        if g['kind'] == 'line' or (g['kind'] == 'rect' and (r[2] <= 0.005 or r[3] <= 0.005)):
            continue
        full_w = abs(r[0] - L0) < 0.6 and abs(r[0] + r[2] - R0) < 1.0
        if full_w:
            bands.append(dict(rows=[row_of(r[1] + 0.5), row_of(r[1] + r[3] - 0.5)], color=g['fill'].upper())); continue
        if abs(r[0] - L0) < 0.6 and r[0] + r[2] <= xt0 + 0.6:
            label_fill.append(dict(cols=colspan(r[0], r[0] + r[2]), rows=[row_of(r[1] + 0.5), row_of(r[1] + r[3] - 0.5)],
                                   color=g['fill'].upper())); continue
        if r[0] >= xt0 - 0.6 and abs(r[1] - hb) < 0.6 and abs(r[3] - body_h) < 1.0:
            shaded.append(dict(t0=tt(r[0]), t1=tt(r[0] + r[2]), color=g['fill'].upper())); continue
        bar_segs.append(g)
    series_lines = [l for l in lines if l['role'] == 'series' and l['width_pt'] >= 2]
    outline_lines = [l for l in lines if l['role'] == 'series' and l['width_pt'] < 2]
    bar_style = dict(shape='rect')
    if series_lines:
        bar_style = dict(shape='line_arrow', line_w=series_lines[0]['width_pt'], cap=5.0)
    elif any(g['kind'] != 'rect' for g in bar_segs):
        bar_style = dict(shape='home_plate', point=5.0)
        if outline_lines:
            bar_style['outline'] = dict(color=outline_lines[0]['color'].upper(), width_pt=outline_lines[0]['width_pt'])
    # bars
    hfr = []
    if bar_style['shape'] == 'line_arrow':
        heads = [o for o in ch['other_fills'] if o.get('role') == 'arrowhead']
        for l in series_lines:
            y = l['pts'][0][1]
            x0 = l['pts'][0][0] - 2.5 - 0.5           # the 5 pt start square is centred on the line start
            hd = [o for o in heads if abs(_rc(o)[1] + 2.5 - y) < 0.6 and abs(_rc(o)[0] + 2.5 - l['pts'][1][0]) < 1.0]
            x1 = (_rc(hd[0])[0] + 5.0 if hd else l['pts'][1][0] + 2.5) + 0.5
            R[row_of(y)]['bars'].append(dict(t0=tt(x0), t1=tt(x1), color=l['color'].upper()))
    else:
        for g in bar_segs:
            r = g['rect']
            if g['kind'] == 'rect' and r[2] <= 5.01 and r[3] <= 5.01 and series_lines:
                continue
            i = row_of(r[1] + r[3] / 2)
            rh = REDGE[i + 1] - REDGE[i]
            R[i]['bars'].append(dict(t0=tt(r[0] - 0.5), t1=tt(r[0] + r[2] + 0.5), color=g['fill'].upper(), _r=r))
            hfr.append(r[3] / rh if abs(r[3] - (rh - 1)) > 0.05 else None)
        hs = [h for h in hfr if h is not None]
        if hs:
            bar_style['h_frac'] = round(sorted(hs)[len(hs) // 2], 5)
        if bar_style['shape'] == 'home_plate':
            pts = [g['subpaths'][0]['pts'] for g in bar_segs if g['kind'] != 'rect']
            if pts:
                bar_style['point'] = round(pts[0][2][0] - pts[0][1][0], 3)
    # milestones
    ms_size = None
    seen = set()
    for o in ch['other_fills']:
        if o.get('role') != 'marker':
            continue
        r = _rc(o)
        key = (round(r[0], 2), round(r[1], 2))
        if key in seen:
            continue
        seen.add(key)
        ms_size = r[2]
        R[row_of(r[1] + r[3] / 2)]['milestones'].append(dict(t=tt(r[0] + r[2] / 2), color=o['fill'].upper(), _c=(r[0] + r[2] / 2, r[1] + r[3] / 2)))
    # time-area text: bar labels, milestone labels, shaded labels, free labels
    overrides = 0
    for b in _blocks(sorted(lab_time, key=lambda L: (round(_pen_x(L)[0] / 400), L['y'])), xtol=3.0):
        st = b['st']
        cxv = b['cx'] - st.size / 6
        if abs(b['angle']) > 0.5:
            # rotated label: belongs to the shaded period that contains it
            px, py = b['x0'], b['bases'][0]
            for s in shaded:
                x0, x1 = xt0 + s['t0'] * u, xt0 + s['t1'] * u
                if x0 - 1 <= px <= x1 + 1:
                    s['label'] = dict(lines=b['lines'], style=b['style'], angle=b['angle'])
                    # default: centred on the period; the offset is input when the author moved it
                    a = math.radians(b['angle']); wd = b['wds'][0]
                    ccx = px + math.cos(a) * wd / 2 - math.sin(a) * (-GK.get(st.face, .35) * st.size)
                    ccy = py + math.sin(a) * wd / 2 + math.cos(a) * (-GK.get(st.face, .35) * st.size)
                    dx, dy = ccx - (x0 + x1) / 2, ccy - (hb + B0) / 2
                    if math.hypot(dx, dy) > 0.5:
                        s['label']['offset_pt'] = [round(dx, 2), round(dy, 2)]; overrides += 1
                    break
            continue
        i = row_of(b['mid'])
        placed = False
        for bar in R[i]['bars']:
            r = bar.get('_r')
            if r and r[0] - 0.5 <= cxv <= r[0] + r[2] + 0.5:
                bar['label'] = dict(lines=b['lines'], style=b['style'])
                bc = r[0] + r[2] / 2
                rc = (REDGE[i] + REDGE[i + 1]) / 2
                n_ = len(b['lines'])
                act_y = b['bases'][0] - GK.get(st.face, .35) * st.size + (n_ - 1) * C.line_pitch(st) / 2
                dx, dy = cxv - bc, act_y - rc
                if math.hypot(dx, dy) > 0.5:
                    bar['label']['offset_pt'] = [round(dx, 2), round(dy, 2)]; overrides += 1
                placed = True; break
        if placed:
            continue
        ms = R[i]['milestones'] or [m for rr in R for m in rr['milestones']]
        if ms:
            m = min(ms, key=lambda m: math.hypot(m['_c'][0] - cxv, m['_c'][1] - b['mid']))
            n_ = len(b['lines'])
            act_y = b['bases'][0] - GK.get(st.face, .35) * st.size + (n_ - 1) * C.line_pitch(st) / 2
            m['label'] = dict(lines=b['lines'], style=b['style'], offset_pt=[round(cxv - m['_c'][0], 2), round(act_y - m['_c'][1], 2)],
                              x_offsets=[round(c - b['cx'], 2) for c in b['cxs']])
            if all(abs(v) < 0.3 for v in m['label']['x_offsets']):
                del m['label']['x_offsets']
            overrides += 1
            continue
        R[i].setdefault('free', []).append(dict(lines=b['lines'], style=b['style'], t=tt(cxv), dy=round(b['mid'] - (REDGE[i] + REDGE[i + 1]) / 2, 2)))
        overrides += 1
    for rr in R:
        for bar in rr['bars']:
            bar.pop('_r', None)
        for m in rr['milestones']:
            m.pop('_c', None)
    # ---------------- rules not drawn automatically
    vlines, rules = [], []
    for l in lines:
        if l['role'] in ('axis', 'series'):
            continue
        if len(l['pts']) != 2:
            continue
        (xa, ya), (xb, yb) = l['pts']
        pen = dict(color=l['color'].upper(), width_pt=l['width_pt'])
        if is_v(l) and max(ya, yb) <= hb + 0.5:
            continue                                    # header tier lines: automatic
        if is_h(l) and ya <= hb + 0.5:
            continue
        if is_v(l):
            if xa > xt0 + 0.5:
                vlines.append(dict(t=tt(xa), **pen))
            else:
                rules.append(dict(kind='v', edge=_near(xa, E), rows=[_near(min(ya, yb), REDGE), _near(max(ya, yb), REDGE)], **pen))
        elif is_h(l):
            rules.append(dict(kind='h', row_edge=_near(ya, REDGE), cols=[_near(min(xa, xb), E), _near(max(xa, xb), E)], **pen))
    rec = dict(type='gantt', variant=ch.get('variant'),
               layout=dict(margins=[round(L0 / W, 6), round(T0 / H, 6), round((W - R0) / W, 6), round((H - B0) / H, 6)],
                           header_frac=round((hb - T0) / H, 6), tiers=ntier,
                           col_edges=[round((e - L0) / TW, 6) for e in E], row_weights=weights),
               time=dict(T=round(T, 5), tiers=tiers),
               header=dict(fills=hfills, cells=hcells),
               label_fill=label_fill, bands=bands, shaded=shaded, rows=R, bar_style=bar_style,
               milestone_size=ms_size, vlines=vlines, rules=rules, full_edges=full_edges, overrides=overrides)
    return rec



# ================================================================================================ strip to user level
def _sty(st, base):
    """keep only the text formatting that differs from the chart's label style (font, size) plus explicit colour."""
    if not st:
        return None
    out = {}
    if st.get('font') and st['font'] != base['font']:
        out['font'] = st['font']
    if st.get('size_pt') and abs(st['size_pt'] - base['size_pt']) > 0.01:
        out['size_pt'] = st['size_pt']
    for k in ('bold', 'italic', 'underline'):
        if st.get(k):
            out[k] = True
    if st.get('color') and st['color'] != '000000':
        out['color'] = st['color']
    return out or None


def _r2(v):
    return round(float(v), 2)


def _with_style(d, st, base):
    s_ = _sty(st, base)
    if s_:
        d['style'] = s_
    return d


def strip_gantt(rec, base):
    def lab(L):
        if not L:
            return None
        o = _with_style(dict(lines=L['lines']), L.get('style'), base)
        if L.get('angle'):
            o['angle'] = round(L['angle'])
        return o
    tiers = []
    for cells in rec['time']['tiers']:
        tiers.append([_with_style(dict(t0=_r2(c['t0']), t1=_r2(c['t1']), text=c.get('text')), c.get('style'), base)
                      for c in cells])
    rows = []
    for r in rec['rows']:
        o = dict(cells=[])
        for c in r['cells']:
            cc = dict(col=c['col'], lines=c['lines'])
            for k in ('rowspan', 'colspan', 'bullet', 'align'):
                if c.get(k):
                    cc[k] = c[k]
            o['cells'].append(_with_style(cc, c.get('style'), base))
        o['bars'] = []
        for b in r['bars']:
            d = dict(t0=_r2(b['t0']), t1=_r2(b['t1']), color=b['color'])
            if b.get('label'):
                d['label'] = lab(b['label'])
            o['bars'].append(d)
        o['milestones'] = []
        for m in r['milestones']:
            d = dict(t=_r2(m['t']), color=m['color'])
            if m.get('label'):
                d['label'] = lab(m['label'])
            o['milestones'].append(d)
        for f in r.get('free', []):            # free time-area text: a note at time t in this row
            d = dict(t=_r2(f['t']))
            d.update(lab(f))
            o.setdefault('notes', []).append(d)
        rows.append(o)
    bs = dict(shape=rec['bar_style']['shape'])
    if bs['shape'] != 'line_arrow':           # bar thickness: a chart format option (share of the row, or the full row)
        bs['height'] = round(rec['bar_style']['h_frac'], 2) if rec['bar_style'].get('h_frac') else 'full'
    if rec['bar_style'].get('outline'):
        bs['outline'] = rec['bar_style']['outline']
    shaded = []
    for s_ in rec['shaded']:
        d = dict(t0=_r2(s_['t0']), t1=_r2(s_['t1']), color=s_['color'])
        if s_.get('label'):
            d['label'] = lab(s_['label'])
        shaded.append(d)
    out = dict(type='gantt', variant=rec.get('variant'), font=base['font'], size_pt=base['size_pt'],
               time=dict(T=_r2(rec['time']['T']), tiers=tiers),
               header=dict(fills=rec['header']['fills'],
                           cells=[_with_style(dict(cols=c['cols'], lines=c['lines'], align=c.get('align', 'c')),
                                              c.get('style'), base) for c in rec['header']['cells']]),
               columns=len(rec['layout']['col_edges']) - 2,
               label_fill=rec['label_fill'], bands=rec['bands'], shaded=shaded,
               rows=rows, bar_style=bs,
               vlines=[dict(t=_r2(v['t']), color=v['color'], width_pt=v['width_pt']) for v in rec['vlines']],
               rules=rec['rules'], full_edges=rec['full_edges'])
    return out


# ================================================================================================ harvey (source deck)
def harvey_from_source(n=205):
    import re
    base = os.path.join(C.ROOT, 'source', 'unpacked', 'ppt', 'slides')
    x = open(os.path.join(base, 'slide%d.xml' % n), encoding='utf-8').read()
    rels = open(os.path.join(base, '_rels', 'slide%d.xml.rels' % n), encoding='utf-8').read()
    img = dict(re.findall(r'Id="(rId\d+)"[^>]*Target="\.\./media/(image\d+)\.emf"', rels))
    # the five picture bullets of the gallery, identified by eye on slides/slide205.png (row Marimekko: full, half,
    # quarter; row Cascade: three quarter, quarter, full; rows below: check marks)
    sym = {'image245': 'full', 'image246': 'half', 'image247': 'quarter', 'image248': 'three_quarter', 'image249': 'check'}
    trs = re.findall(r'<a:tr h="\d+">(.*?)</a:tr>', x, re.S)
    rows = []
    for tr in trs:
        cells = []
        for c in re.findall(r'<a:tc>(.*?)</a:tc>', tr, re.S):
            t = ''.join(re.findall(r'<a:t>(.*?)</a:t>', c)).strip()
            b = re.findall(r'buBlip><a:blip r:embed="(rId\d+)"', c)
            shown = bool(re.findall(r'<a:t>', c))     # PowerPoint draws no bullet on an empty paragraph
            cells.append(dict(text=t, sym=sym.get(img.get(b[0])) if (b and shown) else None, bullet='buChar' in c))
        rows.append(cells)
    hdr = rows[0]
    out = dict(type='harvey_ball_table', columns=[c['text'] for c in hdr[1:]], rows=[])
    for cells in rows[1:]:
        out['rows'].append(dict(label=cells[0]['text'], bullet=cells[0]['bullet'],
                                cells=[c['sym'] or '' for c in cells[1:]]))
    return out


PIE_SRC = r'''PIE = {
    127: dict(names=['Manufacturing', 'Transportation', 'Utilities', 'B2C', 'Health Care', 'Process', 'Energy', 'Retail',
                     "Gov't", 'Other'], content=['name', 'pct'], join='\n'),
    194: dict(names=['Samsung', 'Apple', 'Huawei', 'Oppo', 'Vivo', 'Other'], content=['name', 'pct'], join=' '),
    201: dict(names=['Windows 7', 'Windows\n10', 'Windows\n8', 'Windows\n XP', 'Mac ', 'Other'], content=['name', 'pct'],
              join='\n', explode=['Mac ', 'Other']),
    210: dict(names=['Brazil', 'Vietnam', 'Colombia', 'Indonesia', 'Ethiopia', '', 'Rest of\nWorld'],
              values=[63.4, 29.0, 14.3, 12.0, 7.3, 0.0, 43.6],
              colors=['43C2D1', 'A9CF41', '6E7A9C', 'FF9C52', 'FF664D', '164145', 'B2B2B2'],
              content=['name', 'value', 'pct'], join='\n',
              formats=dict(value=dict(decimals=1, suffix='M'), pct=dict(wrap='(...)')),
              total=['Total 2020 Coffee', 'Production =', '169.6M 60-kg Bags ']),
}
'''

GALLERY_DOC = '''"""gantt_pie_harvey_gallery.py - frozen USER DATA of the gallery charts of this family (no geometry).

GANTT and HARVEY were written by gantt_pie_harvey_transcribe.py (its docstring says what is kept and what is dropped).
PIE lists only what gen_data scrambles: the slice names in clockwise order from 12 o'clock with the line breaks the user
typed, which slices are exploded, and the grand total text. Shares and colours come from gen_data at build time.
Slide 210 has no gen_data slices, so its values and colours are typed from its labels and series (its 7th series,
164145, is a zero-value slice that gallery still draws as an empty wedge).
"""
'''


# ---- whole-day dates (round 2, fault F2): the gallery gantts are written as a user would type them. The transcription
# above works in time units (a unit = a cell of the finest tier); rescaling the original's x positions left fractional
# values (26.01, 4.43). A date range is read from the header text instead (first cell text and the calendar weekday of
# the Monday labels) and every time is rounded to a whole day:  start date and days per unit.
DATE_BASE = {45: ('2017-11-27', 1), 135: ('2018-01-01', 7), 165: ('2018-06-04', 7), 187: ('2018-08-01', 7),
             199: ('2017-11-28', 1), 253: ('2019-08-01', 31)}
FORMAT_TAIL = '''

# ---- formatting options of the gallery gantts that differ from the defaults (marker size and label side are user
# formatting choices, like bar thickness; no position is stored)
for _n, _sz in ((187, 9.75), (199, 11.0), (253, 5.0)):
    for _row in GANTT[_n]['rows']:
        for _m in _row['milestones']:
            _m['size'] = _sz
for _n in (135, 199):
    GANTT[_n]['milestone_label'] = 'right'
'''


def to_dates(n, rec):
    import datetime as dt
    d0s, f = DATE_BASE[n]
    d0 = dt.date.fromisoformat(d0s)

    def iso(t, mid=0.0):
        if isinstance(t, str):
            return t
        days = t * f - mid                 # a milestone is drawn at the middle of its day (mid = 0.5)
        if abs(days - round(days)) > 0.2 * max(1.0, f / 7.0):
            raise ValueError('slide %d: time %r x %g is %.2f days from a whole day' % (n, t, f, abs(days - round(days))))
        return (d0 + dt.timedelta(days=int(round(days)))).isoformat()
    tm = rec['time']
    tiers = [[dict(c, t0=iso(c['t0']), t1=iso(c['t1'])) for c in tier] for tier in tm['tiers']]
    rec['time'] = dict(start=iso(0.0), end=iso(tm['T']), tiers=tiers)
    for row in rec['rows']:
        for b in row.get('bars', []):
            b['start'], b['end'] = iso(b.pop('t0')), iso(b.pop('t1'))
        for m in row.get('milestones', []):
            m['date'] = iso(m.pop('t'), 0.5)
        for nt in row.get('notes', []):
            nt['date'] = iso(nt.pop('t'), 0.5)
    for s_ in rec.get('shaded', []):
        s_['start'], s_['end'] = iso(s_.pop('t0')), iso(s_.pop('t1'))
    for v in rec.get('vlines', []):
        v['date'] = iso(v.pop('t'))
    return rec


def main():
    import pprint
    gantt = {}
    for n in (45, 135, 165, 187, 199, 253):
        gd = json.load(open(os.path.join(C.GEN_DATA, 'slide%03d.json' % n), encoding='utf-8'))['charts'][0]
        base = dict(font=(gd['style']['font'] or 'ARIAL').upper(), size_pt=float(gd['style']['label_pt'] or 10))
        gantt[n] = to_dates(n, strip_gantt(gantt_from_spec(n), base))
    harvey = {205: harvey_from_source(205)}
    p = os.path.join(HERE, 'gantt_pie_harvey_gallery.py')
    with open(p, 'w', encoding='utf-8') as f:
        f.write(GALLERY_DOC)
        f.write('GANTT = ' + pprint.pformat(gantt, width=118, sort_dicts=False) + '\n\n')
        f.write('HARVEY = ' + pprint.pformat(harvey, width=118, sort_dicts=False) + '\n\n')
        f.write(PIE_SRC)
        f.write(FORMAT_TAIL)
    print('wrote', p)


if __name__ == '__main__':
    main()
