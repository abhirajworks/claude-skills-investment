"""F4 kinds, part C: nested_circles (like 63), heat_grid (like 64), barrier_matrix (like 69), bar_table (like 70)."""
import common as C
import like_f4_util as U
from like_f4_util import T, TL, tw, wrap, pitch

ORANGE = 'F28C00'


# ================================================================================================= like 63
def draw_nested_circles(job, spec):
    """heading (left, accent), circles: [{value, text, label, caption}] outer to inner, radii (fractions, optional),
    bars_heading: [accent part, plain part], bars: [{name, value, hl?}], format {suffix}."""
    W, H = job.w_pt, job.h_pt
    circ = spec['circles']
    suf = spec.get('format', {}).get('suffix', '%')
    cols = spec.get('circle_colors', ['06A6B1', '8BA6B5', 'B6B28A'])
    rad = spec.get('radii', [1.0, 0.52, 0.19, 0.1][:len(circ)])
    if rad == 'area':                                 # circles drawn to scale: area in proportion to the value
        rad = [(c['value'] / float(circ[0]['value'])) ** 0.5 for c in circ]
    hb_ = 22.0
    if spec.get('heading'):
        ls = wrap(spec['heading'], 12.5, min(W * 0.36, W * 0.3 - 12), True)
        TL(job, ls, 0, 22, 12.5, True, '0B2A5B', 'l', 'top', key='heading', pitch=14.5)     # headings dark
        hb_ = 22 + len(ls) * 14.5
    # the circle sits right under its heading, centred in the left part
    rx0 = W * 0.5
    R = min(W * 0.165, (H - hb_ - 16) / 2)
    cx, cy = min(W * 0.31, rx0 - 22 - R), hb_ + 12 + R
    centers = []
    for k, c in enumerate(circ):
        r = R * rad[k]
        ccy = cy + R - r
        centers.append((cx, ccy, r))
        U.circle(job, cx, ccy, r, cols[k % len(cols)], key='circle')
    for k, c in enumerate(circ):
        x, y, r = centers[k]
        txt = c.get('text', '%g%s' % (c['value'], suf))
        if k == 0:
            vy = y - r * 0.6
            T(job, txt, x, vy, 19, False, 'FFFFFF', 'c', key='cval')
            dy = vy - 15
            U.circle(job, x, dy, 3.2, '8A8A8A', key='ldot')
            U.line(job, [(x, dy), (x, 7), (rx0 - 6, 7)], '7F7F7F', 1.5, key='leader')
        else:
            inner = centers[k + 1] if k + 1 < len(centers) else None
            vy = (y - r * 0.28) if inner else y
            T(job, txt, x, vy, 19, True, '111111', 'c', key='cval')
            dx = x - tw(txt, 19, True) / 2 - 10
            U.circle(job, dx, vy, 3.2, '8A8A8A', key='ldot')
            U.line(job, [(dx, vy), (W * 0.095, vy)], '7F7F7F', 1.5, key='leader')
            T(job, c.get('label', txt), 0, vy - 0.5, 13, True, '0B2A5B', 'l', key='clab')
            # the caption keeps left of the outer circle and runs at its drawn line pitch
            cap_w = min(W * 0.2, cx - R - 8)
            ls = wrap(c.get('caption', ''), 7.8, max(cap_w, 50))
            TL(job, ls[:3], 0, vy + 8, 7.8, False, '111111', 'l', 'top', key='ccap', pitch=pitch(7.8))
    bh_ = spec.get('bars_heading')
    if bh_:
        T(job, bh_[0], rx0, 7, 13, True, '0B2A5B', 'l', key='bhead')
        T(job, bh_[1], rx0 + tw(bh_[0], 13, True) + 4, 7, 12, False, '111111', 'l', key='bhead')
    bars = spec.get('bars', [])
    if not bars:
        return
    bx0, bx1 = W * 0.73, W
    y0 = 24.0
    pit = (H - y0) / len(bars)
    if C.CS.ACTIVE['scale']:
        # rows as on the liked page: thin bars (chart_style caps for this form), compact rows, the block centred in
        # the height; a key under the bars names the filled part and the remainder
        key_h = 26 if spec.get('track_label') or spec.get('fill_label') else 0
        pit = min(pit, (1.8 * R) / len(bars))        # the rows span the circle's height, centred on it
        bh = C.CS.bar_width(pit, 'row')
        y0 = min(max(y0, cy - pit * len(bars) / 2), H - key_h - pit * len(bars))
    else:
        bh = min(pit * 0.72, 20)
    U.line(job, [(bx0 - 2, y0), (bx0 - 2, y0 + pit * len(bars))], 'D9D9D9', 0.75)
    s = 9.6
    while s > 6.5 and any(len(wrap(b['name'], s, bx0 - rx0 - 8)) > 2 for b in bars):
        s -= 0.3
    vmax = spec.get('max', 100)
    for i, b in enumerate(bars):
        yc = y0 + (i + 0.5) * pit
        ls = wrap(b['name'], s, bx0 - rx0 - 8)
        TL(job, ls, rx0, yc, s, False, '111111', 'l', key='bname', pitch=pitch(s) * 0.98)
        U.rect(job, (bx0, yc - bh / 2, bx1 - bx0, bh), 'B4B4B4', 'track')
        fw = (bx1 - bx0) * b['value'] / vmax
        tagw = tw('%g%s' % (b['value'], suf), 11 if C.CS.ACTIVE['scale'] else 9, True) + 8
        if not (b.get('hl') and fw <= tagw + 2):     # a short highlighted bar is shown by its tag alone
            U.rect(job, (bx0, yc - bh / 2, fw, bh), 'B5B28C', 'bar')
        lab = '%g%s' % (b['value'], suf)
        # every tag starts at the bar start, so the tags make one column
        lx = bx0 + 3 if C.CS.ACTIVE['scale'] else bx0 + 3 + max(0, fw * 0.32 - 14)
        if b.get('hl'):
            # the tag box is centred on its figure, so the figure reads on the tag, not on the track behind it
            w = tw(lab, 11 if C.CS.ACTIVE['scale'] else 9, True) + 8
            U.rect(job, (lx - 1, yc - bh * 0.4, w, bh * 0.8), ORANGE, 'hl')
            T(job, lab, lx - 1 + w / 2, yc, 9, True, 'FFFFFF', 'c', key='bval')
        else:
            T(job, lab, lx + 1.5, yc, 9, True, 'FFFFFF', 'l', key='bval')
    if C.CS.ACTIVE['scale'] and (spec.get('track_label') or spec.get('fill_label')):
        ky = y0 + pit * len(bars) + 14
        x = rx0
        for col, lab in (('B5B28C', spec.get('fill_label')), ('B4B4B4', spec.get('track_label'))):
            if not lab:
                continue
            U.rect(job, (x, ky - 5, 10, 10), col, 'leg')
            T(job, lab, x + 14, ky, 11, False, '111111', 'l', key='leg')
            x += 14 + tw(lab, 11) + 18


# ================================================================================================= like 64
_HEAT = ['F4676B', 'F9A97B', 'FDE886', 'B3D67F', '64BF7C', '46A35E']


def draw_heat_grid(job, spec):
    """row_header, index_title, index_note, cols (first = overall), col_groups [{name, from, to}], rows,
    values [[0..1]] (low to high), dots [row] (marker in the first column), zones [{rows: [a, b], cols: [a, b], n,
    at: [row, col]?}], notes [{n, text}], legend {low, high, dot}."""
    W, H = job.w_pt, job.h_pt
    cols, rows, vals = spec['cols'], spec['rows'], spec['values']
    C.CS.declare(_HEAT, 'ordinal')        # low to high
    nc, nr = len(cols), len(rows)
    notes = spec.get('notes')
    labw = W * (0.14 if notes else 0.26)
    gx0 = labw
    gmax = W * (0.76 if notes else 0.99)
    hs = 6.4
    asp = spec.get('cell_aspect', 2.6)          # cell width : row height, as on the liked page
    cwid = (gmax - gx0) / nc
    for _ in range(3):
        hl = [wrap(c, hs, cwid - 1) for c in cols]
        nl = max(len(l) for l in hl)
        ry0 = 36 + nl * pitch(hs) * 0.95 + 3
        rp = (H - ry0 - 1) / nr
        cwid = min((gmax - gx0) / nc, rp * asp)
    gx1 = gx0 + nc * cwid
    if spec.get('index_title'):
        T(job, spec['index_title'], 1, 6, 10.5, False, '111111', key='ititle')
    if spec.get('index_note'):
        T(job, spec['index_note'], 1, 17, 7.5, False, '111111', key='inote')
    for g in spec.get('col_groups', []):
        a, b = g['from'], g['to']
        xa, xb = gx0 + a * cwid, gx0 + (b + 1) * cwid
        T(job, g['name'], xa + 3, 13, 11, True, ORANGE, key='cgroup')
        U.line(job, [(xa + 1, 22), (xb - 3, 22)], '7F7F7F', 0.6)
    for j, ls in enumerate(hl):
        TL(job, ls, gx0 + (j + 0.5) * cwid, ry0 - 2, hs, False, '111111', 'c', 'bottom', key='chead',
           pitch=pitch(hs) * 0.95)
    T(job, spec.get('row_header', ''), 2, ry0 - 3, 11, True, ORANGE, 'l', 'baseline', key='rhead')
    U.line(job, [(0, ry0), (gx1, ry0)], '7F7F7F', 0.75)
    rs = 7.5                         # drawn at the type floor; a long name wraps to two lines in its row
    g = 0.9
    for i, r in enumerate(rows):
        y = ry0 + i * rp
        rl = wrap(r, rs, labw - 6)
        if len(rl) > 2:
            rl = rl[:1] + [' '.join(rl[1:])]
        TL(job, rl, 2, y + rp / 2, rs, False, '111111', 'l', key='row', pitch=min(pitch(rs), rp / max(len(rl), 1)))
        U.line(job, [(0, y + rp), (gx0 - 1, y + rp)], 'BFBFBF', 0.5, key='rsep')
        for j in range(nc):
            v = max(0.0, min(0.999, vals[i][j]))
            f = _HEAT[int(v * len(_HEAT))]
            U.rect(job, (gx0 + j * cwid + g, y + g, cwid - 2 * g, rp - 2 * g), f, 'cell')
        if i in spec.get('dots', []):
            U.circle(job, gx0 + cwid / 2, y + rp / 2, min(2.6, rp * 0.2), '000000', key='dot')
    for z in spec.get('zones', []):
        (ra, rb), (ca, cb) = z['rows'], z['cols']
        ra, rb, ca, cb = max(ra, 0), min(rb, nr - 1), max(ca, 0), min(cb, nc - 1)    # clipped to the grid
        if ra > rb or ca > cb:
            continue
        x, y = gx0 + ca * cwid, ry0 + ra * rp
        zr = (x, y, (cb - ca + 1) * cwid, (rb - ra + 1) * rp)
        br_ = C.CS.ACTIVE.get('brand')
        zc = br_['accent'] if br_ else '00AEEF'           # a 2 pt outline in the accent: reads on dark and light cells
        if br_:
            C.CS._fix([zc])
        U.outline(job, zr, zc, 2.0, key='zone')
        at = z.get('at')
        if at:
            at = (min(max(at[0], ra), rb), min(max(at[1], ca), cb))
            zx, zy = gx0 + (at[1] + 0.5) * cwid, ry0 + (at[0] + 0.5) * rp
        else:
            zx, zy = x + min(cwid, (cb - ca + 1) * cwid / 2), y + min(rp * 2, (rb - ra + 1) * rp / 2)
        r_ = min(8.0, rp * 0.62)
        U.circle(job, zx, zy, r_, '00AEEF', 'FFFFFF', 1.6, 'zn')     # white-ringed badge
        T(job, str(z['n']), zx, zy, 9, False, 'FFFFFF', 'c', key='zn')
    if notes:
        nx = gx1 + max(14.0, (W - gx1) * 0.08)
        y0n, y1n = ry0, H - 4
        step = (y1n - y0n) / len(notes)
        for k, nt in enumerate(notes):
            yc = y0n + (k + 0.5) * step
            ls = wrap(nt['text'], 9.5, W - nx - 20)
            p = pitch(9.5)
            yt = yc - (len(ls) - 1) * p / 2
            U.circle(job, nx + 7.5, yt, 7.5, '00AEEF', key='nn')
            T(job, str(nt['n']), nx + 7.5, yt, 9, False, 'FFFFFF', 'c', key='nn')
            for q, ln in enumerate(ls):
                T(job, ln, nx + 19, yt + q * p, 9.5, False, '111111', key='note')
    lg = spec.get('legend')
    if lg:
        bx0, bx1 = W * 0.805, W * 0.91
        sh = U.rect(job, (bx0, 2, bx1 - bx0, 20), _HEAT[0], 'lgbar')
        U.grad(sh, [(0, 'F8696B'), (0.5, 'FFEB84'), (1, '3FA35A')], 0)
        def _even(t_):                   # the legend ends wrap without a lone short last word
            for w_ in range(60, 104, 4):
                ls_ = wrap(t_, 7.5, w_)
                if len(ls_) < 2 or len(ls_[-1].split()) > 1 or len(ls_[-1]) > 8:
                    return ls_
            return [t_]
        TL(job, _even(lg.get('low', '')), bx0 - 4, 12, 7.5, False, '111111', 'r', key='lg')
        TL(job, _even(lg.get('high', '')), bx1 + 4, 12, 7.5, False, '111111', 'l', key='lg')
        if lg.get('dot'):
            dx_ = min(W * 0.732, W - tw(lg['dot'], 7.5) - 9)
            U.circle(job, dx_, 33, 2.8, '000000', key='lg')
            T(job, lg['dot'], dx_ + 7, 33, 7.5, False, '111111', key='lg')


# ================================================================================================= shared (69, 70)
NAVY = '0B2A5B'
LBLUE = 'B3E3F7'


def _group_rows(groups):
    return [(gi, ri, r) for gi, g in enumerate(groups) for ri, r in enumerate(g['rows'])]


# ================================================================================================= like 69
def draw_barrier_matrix(job, spec):
    """groups [{name, rows: [{name, a, b, cells: [code]}]}] (a = dark part, b = light part of the bar), col_groups
    [{name, from, to}], cols, levels {code: [hex, label]}, bar {title, unit, format}, row_header, legend {bar: [dark
    label, light label], title}."""
    W, H = job.w_pt, job.h_pt
    groups, cols, lv = spec['groups'], spec['cols'], spec['levels']
    # the hurdle levels are a scale, weakest first (codes in spec['levels_order'], else M then H); the neutral
    # 'no hurdle' level stays grey
    # an unused lightest step first, so the weakest real level is a mid shade, never a near-white (the scale is
    # set by the levels' order alone, never by how many cells each has)
    C.CS.declare(['FEFDFC'] + [lv[c][0] for c in spec.get('levels_order', ['M', 'H']) if c in lv], 'ordinal')
    BARS = ('404040', 'BFBFBF')      # the impact bars in two greys: fixed, and never mixed up with the hurdle scale
    nc = len(cols)
    rows = _group_rows(groups)
    nr = len(rows)
    fy0 = 52.0
    fx0, fx1 = 0.5, W - 0.5
    fw = fx1 - fx0
    U.outline(job, (fx0, fy0, fw, H - fy0 - 0.5), 'BDE3F4', 2.0)
    bandx, bandw = fx0 + fw * 0.007, fw * 0.075
    mx = fx0 + fw * 0.088
    bx0, bx1 = fx0 + fw * 0.183, fx0 + fw * 0.31
    gx0, gx1 = fx0 + fw * 0.316, fx1 - 3
    cwid = (gx1 - gx0) / nc
    hs = 7.6
    hl = [wrap(c, hs, cwid - 4, True) for c in cols]
    nl = max(len(l) for l in hl)
    hdr_b = fy0 + 18 + max(2, nl) * pitch(hs) + 8
    rp = (H - 4 - hdr_b) / nr
    for g in spec.get('col_groups', []):
        xa, xb = gx0 + g['from'] * cwid, gx0 + (g['to'] + 1) * cwid
        T(job, g['name'], xa + 2, fy0 + 11, 8, True, NAVY, key='cgroup')
        U.line(job, [(xa + 2, fy0 + 18), (xb - 3, fy0 + 18)], '333333', 0.6)
    for j, ls in enumerate(hl):
        TL(job, ls, gx0 + j * cwid + 2, hdr_b - 4, hs, True, NAVY, 'l', 'bottom', key='chead')
    bar = spec.get('bar', {})
    T(job, bar.get('title', ''), bx0 + 2, hdr_b - 4 - pitch(hs), 8.2, True, NAVY, 'l', 'baseline', key='bhead')
    T(job, bar.get('unit', ''), bx0 + 2, hdr_b - 4, 7.6, False, 'A0A0A0', 'l', 'baseline', key='bhead')
    TL(job, wrap(spec.get('row_header', ''), 6.2, bx0 - mx - 8, True), mx + 2, hdr_b - 4, 6.2, True, NAVY, 'l',
       'bottom', key='rhead')
    vmax = max(r['a'] + r['b'] for _, _, r in rows) or 1
    bsc = (bx1 - bx0 - 26) * 0.95 / vmax
    dec = bar.get('format', {}).get('decimals', 1)
    gstart = 0
    for gi, g in enumerate(groups):
        n = len(g['rows'])
        ya, yb = hdr_b + gstart * rp, hdr_b + (gstart + n) * rp
        U.rect(job, (bandx, ya + 2, bandw, yb - ya - 4), LBLUE, 'gband')
        TL(job, wrap(g['name'], 7, bandw - 6, True), bandx + 5, (ya + yb) / 2, 7, True, NAVY, 'l', key='gname')
        U.line(job, [(bx0, ya + 3), (bx0, yb - 3)], '000000', 2.0, key='axis')
        if gi:
            U.line(job, [(fx0 + 2, ya), (bx1 + 2, ya)], 'A6A6A6', 1.6, 'dot', key='gsep')
        gstart += n
    for k, (gi, ri, r) in enumerate(rows):
        y = hdr_b + k * rp
        yc = y + rp / 2
        ls = wrap(r['name'], 6.8, bx0 - mx - 8)
        TL(job, ls[:3], mx + 2, yc, 6.8, False, '1A1A1A', 'l', key='mname', pitch=pitch(6.8))
        bh = rp * 0.58
        xa = bx0 + 1
        U.rect(job, (xa, yc - bh / 2, r['a'] * bsc, bh), BARS[0], 'bar')
        U.rect(job, (xa + r['a'] * bsc, yc - bh / 2, r['b'] * bsc, bh), BARS[1], 'bar')
        T(job, '%.*f' % (dec, r['a'] + r['b']), xa + (r['a'] + r['b']) * bsc + 5, yc, 6.5, False, '1A1A1A', key='bval')
        for j, code in enumerate(r['cells']):
            f = lv.get(code, ['EDEDED'])[0]
            U.rect(job, (gx0 + j * cwid + 0.9, y + 1.1, cwid - 1.8, rp - 2.2), f, 'tile')     # the matrix cells are its data
    lg = spec.get('legend', {})
    lx0, lx1 = W * 0.6, W - 0.5
    lx0 = W * 0.52
    U.outline(job, (lx0, 0.5, lx1 - lx0, 47), '8C8C8C', 0.6, key='lgbox')
    for k, (c, lab) in enumerate(zip(BARS, lg.get('bar', []))):
        yy = 14 + k * 20
        U.rect(job, (lx0 + 6, yy - 6, 11, 12), c, 'lg')
        TL(job, wrap(lab, 7.2, 78), lx0 + 21, yy, 7.2, False, '1A1A1A', 'l', key='lg', pitch=pitch(7.2))
    mx0 = lx0 + (lx1 - lx0) * 0.4
    if lg.get('title'):
        T(job, lg['title'], mx0, 6.5, 6.2, True, NAVY, key='lg')
        U.line(job, [(mx0, 10.5), (lx1 - 4, 10.5)], '555555', 0.5)
    for k, code in enumerate(lv):
        c, lab = lv[code][0], lv[code][1]
        if k < 2:
            xx, yy, ww = mx0, 19 + k * 17, (lx1 - mx0) * 0.6
        else:
            xx, yy, ww = mx0 + (lx1 - mx0) * 0.63, 27, (lx1 - mx0) * 0.37
        U.rect(job, (xx, yy - 6, 11, 12), c, 'lg')
        TL(job, wrap(lab, 7.2, ww - 18), xx + 15, yy, 7.2, False, '1A1A1A', 'l', key='lg', pitch=pitch(7.2))


# ================================================================================================= like 70
def draw_bar_table(job, spec):
    """groups [{name, merged, rows: [{name, total, a, b, cells: [[value, code]]}]}], heads {total, a, b, merged}
    ([title, unit]), cell_cols [name], cell_groups [{name, from, to}], levels {code: [hex, label]},
    totals {name, total, a, b, cells, merged}, row_header, format {decimals}."""
    W, H = job.w_pt, job.h_pt
    groups, lv = spec['groups'], spec['levels']
    # capture levels are a scale in the legend's order: most captured lightest, little captured (the open saving
    # the page is about) darkest; the 'rule does not apply' level stays grey
    # one mapping with the cost curve (71) and the liked pages, where little captured is the red that points:
    # most captured a mid shade, some darker, little captured darkest (two unused light steps first, so no level
    # is lighter than about CAABEA)
    C.CS.declare(['FEFDFB', 'FEFDFA'] + [lv[c][0] for c in spec.get('levels_order', ['G', 'O', 'R']) if c in lv],
                 'ordinal')
    ccols = spec['cell_cols']
    ncc = len(ccols)
    rows = _group_rows(groups)
    nr = len(rows)
    dec = spec.get('format', {}).get('decimals', 1)
    f = lambda v: v if isinstance(v, str) else '%.*f' % (dec, v)
    fy0 = 40.0
    fx0, fx1 = 0.5, W - 0.5
    fw = fx1 - fx0
    U.outline(job, (fx0, fy0, fw, H - fy0 - 0.5), 'BDE3F4', 2.0)
    bandx, bandw = fx0 + fw * 0.006, fw * 0.08
    mx0, mx1 = fx0 + fw * 0.089, fx0 + fw * 0.26
    tc = fx0 + fw * 0.295
    ax0, ax1 = fx0 + fw * 0.346, fx0 + fw * 0.455
    ux0, ux1 = fx0 + fw * 0.465, fx0 + fw * 0.575
    cx0, cx1 = fx0 + fw * 0.583, fx0 + fw * 0.885
    gx0, gx1 = fx0 + fw * 0.89, fx1 - 3
    cwid = (cx1 - cx0) / ncc
    hs = 7.8
    heads = spec.get('heads', {})
    hdr_b = fy0 + 70
    tot_h = 22.0 if spec.get('totals') else 0
    rp = (H - 3 - hdr_b - tot_h) / nr
    ub = hdr_b - 5
    up2 = hdr_b - 5 - 2 * pitch(hs) - 6

    def head(x, title, unit, width, under=None):
        ls = wrap(title, hs, width, True)
        TL(job, ls, x, ub - (pitch(hs) if unit else 0), hs, True, '111111', 'l', 'bottom', key='th')
        if unit:
            T(job, unit, x, ub, hs, False, 'A0A0A0', 'l', 'baseline', key='unit')
        if under:
            U.line(job, [(under[0], hdr_b - 1), (under[1], hdr_b - 1)], '1A1A1A', 0.75)

    T(job, spec.get('row_header', ''), mx0 + 3, ub, hs, True, '111111', 'l', 'baseline', key='th')
    U.line(job, [(mx0, hdr_b - 1), (mx1, hdr_b - 1)], '1A1A1A', 0.75)
    for key_, x, w in (('total', tc - 22, 52), ('a', ax0, ax1 - ax0 + 6), ('b', ux0, ux1 - ux0)):
        t = heads.get(key_)
        if t:
            head(x, t[0], t[1] if len(t) > 1 else None, w, (x - 2, x + w - 4))
    for g in spec.get('cell_groups', []):
        xa, xb = cx0 + g['from'] * cwid, cx0 + (g['to'] + 1) * cwid
        ls = wrap(g['name'], hs, xb - xa - 4, True)
        TL(job, ls, xa + 2, up2, hs, True, '111111', 'l', 'bottom', key='th')
        U.line(job, [(xa + 2, up2 + 3), (xb - 3, up2 + 3)], '1A1A1A', 0.75)
    for j, c in enumerate(ccols):
        ls = wrap(c, hs, cwid - 6, True)
        TL(job, ls, cx0 + j * cwid + 2, ub, hs, True, '111111', 'l', 'bottom', key='th')
        U.line(job, [(cx0 + j * cwid + 2, hdr_b - 1), (cx0 + (j + 1) * cwid - 3, hdr_b - 1)], '1A1A1A', 0.75)
    mg = heads.get('merged')
    if mg:
        TL(job, wrap(mg[0], hs, gx1 - gx0 - 4, True), gx0 + 2, up2, hs, True, '111111', 'l', 'bottom', key='th')
        if len(mg) > 1:
            TL(job, wrap(mg[1], hs, gx1 - gx0 - 4, True), gx0 + 2, ub, hs, True, '111111', 'l', 'bottom', key='th')
        U.line(job, [(gx0 + 2, hdr_b - 1), (gx1, hdr_b - 1)], '1A1A1A', 0.75)
    amax = max([r['a'] for _, _, r in rows] + [r['a'] * 1.5 for _, _, r in rows if r.get('split')]) or 1
    asc = (ax1 - ax0 - 22) / amax
    usc = (ux1 - ux0 - 22) / (max(r['b'] for _, _, r in rows) or 1)
    gstart = 0
    for gi, g in enumerate(groups):
        n = len(g['rows'])
        ya, yb = hdr_b + gstart * rp, hdr_b + (gstart + n) * rp
        U.rect(job, (bandx, ya + 1, bandw, yb - ya - 2), '12B2EE', 'gband')
        TL(job, wrap(g['name'], 9, bandw - 6, True), bandx + 5, (ya + yb) / 2, 9, True, 'FFFFFF', 'l', key='gname')
        if g.get('merged') is not None:
            U.rect(job, (gx0, ya + 1, gx1 - gx0, yb - ya - 2), LBLUE, 'merged')
            T(job, f(g['merged']), (gx0 + gx1) / 2, (ya + yb) / 2, 9, False, '1A1A1A', 'c', key='merged')
        gstart += n
    for k, (gi, ri, r) in enumerate(rows):
        y = hdr_b + k * rp
        yc = y + rp / 2
        U.rect(job, (mx0, y + 1, mx1 - mx0, rp - 2), LBLUE, 'mcell')
        ls = wrap(r['name'], 7, mx1 - mx0 - 10, True)
        TL(job, ls[:2], mx0 + 5, yc, 7, True, NAVY, 'l', key='mname', pitch=8.2)
        pw = tw(f(r['total']), 9, True) + 12
        U.rrect(job, (tc - pw / 2, yc - 8, pw, 16), LBLUE, radius=0.5, key='pill')
        T(job, f(r['total']), tc, yc, 9, True, NAVY, 'c', key='total')
        bh = rp * 0.62
        wa = r['a'] * asc
        sp = r.get('split')
        if sp:
            # split bar: solid part with its value inside, dashed box for the rest, total after the box
            w1, w2 = sp[0] * asc, sp[1] * asc
            U.rect(job, (ax0 + 1.5, yc - bh / 2, w1, bh), '12B2EE', 'abar')
            T(job, f(sp[0]), ax0 + 1.5 + w1 / 2, yc, 6.5, True, 'FFFFFF', 'c', key='aval')
            U.outline(job, (ax0 + 1.5 + w1, yc - bh / 2 - 1.5, w2, bh + 3), '1A1A1A', 0.75, 'dash', key='abox')
            T(job, f(sp[1]), ax0 + 1.5 + w1 + w2 + 3, yc, 6.5, False, '111111', key='aval')
            T(job, f(r['a']), ax0 + 1.5 + w1 + w2 + 6 + tw(f(sp[1]), 6.5) + 3, yc, 7, True, '111111', key='aval')
        else:
            U.rect(job, (ax0 + 1.5, yc - bh / 2, wa, bh), '12B2EE', 'abar')
            T(job, f(r['a']), ax0 + 1.5 + wa + 4, yc, 7, True, '111111', key='aval')
        wb = r['b'] * usc
        U.rect(job, (ux0 + 1.5, yc - bh / 2, wb, bh), '1666C5', 'bbar')
        T(job, f(r['b']), ux0 + 1.5 + wb + 4, yc, 7, False, '111111', key='bval')
        for j, (v, code) in enumerate(r['cells']):
            if spec.get('auto_levels', True) and code != 'X' and r.get('total'):
                # the colour follows the share of the row's total potential that this rule captures
                sh_ = float(v) / float(r['total'])
                code = 'G' if sh_ > 0.5 else ('O' if sh_ >= 0.25 else 'R')
            fc = lv.get(code, ['D9D9D9'])[0]
            U.rect(job, (cx0 + j * cwid + 1, y + 1, cwid - 2, rp - 2), fc, 'cell')
            T(job, f(v), cx0 + (j + 0.5) * cwid, yc, 9, False, '1A1A1A' if U.lum(fc) > 0.6 else 'FFFFFF', 'c',
              key='cval')
    yl = hdr_b + nr * rp
    U.line(job, [(ax0, hdr_b + 1), (ax0, yl - 1)], '000000', 2.0, key='axis')
    U.line(job, [(ux0, hdr_b + 1), (ux0, yl - 1)], '000000', 2.0, key='axis')
    tt = spec.get('totals')
    if tt:
        yc = yl + tot_h / 2 + 1
        T(job, tt.get('name', 'Total'), mx0 + 5, yc, 7, True, NAVY, key='tot')

        def pill(x, v, plain=False):
            s = f(v)
            if not plain:
                w = tw(s, 9.5, True) + 16                 # the total is a value label: drawn bold at 11 pt
                U.ellipse(job, x, yc, w / 2, 9, LBLUE, key='tpill')
            T(job, s, x, yc, 7, True, NAVY, 'c', key='tot')
        pill(tc, tt['total'], plain=True)
        pill(ax0 + 18, tt['a'])
        pill(ux0 + 18, tt['b'])
        for j, v in enumerate(tt.get('cells', [])):
            pill(cx0 + (j + 0.5) * cwid, v)
        if tt.get('merged') is not None:
            pill((gx0 + gx1) / 2, tt['merged'])
    codes = list(lv)
    lx = W * 0.505
    for k, code in enumerate(codes):
        c, lab = lv[code][0], lv[code][1]
        xx = lx + (k % 2) * W * 0.25            # read across, then down: the levels in their order
        yy = 8 + (k // 2) * 17
        U.rect(job, (xx, yy - 6, 12, 12), c, 'lg')
        T(job, lab, xx + 18, yy, 7, False, '1A1A1A', key='lg')
