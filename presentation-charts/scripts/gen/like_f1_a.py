"""Family F1 kinds, part A: profile_columns (like 27), shift_split_columns (25), stack_to_waterfall (26),
share_braces_columns (17), total_breakout_column (44)."""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import common as C                                   # noqa: E402
import like_f1_base as B                             # noqa: E402
import like_f1_icons as IC                           # noqa: E402
from like_f1_base import T, TL, W, tw, ln, rect, oval  # noqa: E402

G_DARK, G_MID, G_BRIGHT, G_OLIVE, G_LIME, G_NAVY = '06512E', '1A7A55', '2BB673', 'A8B21D', 'D4E030', '2A5F7F'
G_TEXT = '24B36B'
DGREY = '404040'


def _pct(v, f=None):
    return B.fmtv(v, f or {'suffix': '%'})


def _stack(vals, y_base, h, total=None):
    """bottom-up segment rects (y, hh) for one 100% column."""
    tot = total or sum(vals) or 1
    out, y = [], y_base
    for v in vals:
        hh = h * v / tot
        out.append((y - hh, hh))
        y -= hh
    return out


# ================================================================================================= like 27
def draw_profile_columns(job, spec):
    """ref: {name, values}, categories, values: [[bottom .. top] per category] (100% each), segments (bottom -> top),
    lit: index of the highlighted category, rings: {label, values}. A reference column on the left, a chevron, then the
    100% columns with dashed links between segment tops, and a row of ringed numbers under every column."""
    W_, H_ = job.w_pt, job.h_pt
    cats, V = spec['categories'], spec['values']
    segs = spec.get('segments', [])
    ref = spec.get('ref')
    rings = spec.get('rings')
    lit = spec.get('lit')
    ns = max(len(v) for v in V)
    dark = [G_DARK, G_MID, G_BRIGHT, '7FCFA5'][:ns]
    litc = dark                                  # the lit column keeps the series colours and gets a strong frame
    sz = 10.5
    # horizontal frame first (bar width sets the column height, as on the page: height about 3.4 x width)
    lab_w = 150.0
    if ref:
        rbw = 42.0
        ref_x = lab_w + 14
        chev_x = ref_x + rbw + 34
        x0 = chev_x + 40
    else:
        x0 = lab_w + 8
    x1 = W_ - 4
    xs, bw, pt = B.slots(x0, x1 - x0, len(cats), spec.get('gap', 0.42))
    if ref:
        # the reference column is as wide as the others: the chevron and the columns move right to clear it
        for _ in range(3):
            chev_x = ref_x + bw + 34
            x0 = chev_x + 40
            xs, bw, pt = B.slots(x0, x1 - x0, len(cats), spec.get('gap', 0.42))
        rbw = bw
    hdr_h = 2 * B.pitch(job, sz) + 10
    r_ring = min(24.0, bw * 0.58)
    ring_h = (2 * r_ring + 22) if rings else 0
    avail = H_ - 8 - hdr_h - ring_h - 16
    colh = min(avail, spec.get('ratio', 4.5) * bw)
    slack = max(0.0, avail - colh)
    oy = slack * 0.6
    y_top = oy + 6 + hdr_h
    y_base = y_top + colh
    yr = y_base + 22 + slack * 0.15 + r_ring
    sty = B.s_(job, sz)

    def column(x, vals, colors, ww):
        rs = _stack(vals, y_base, colh)
        for k, (yy, hh) in enumerate(rs):
            fill = colors[k % len(colors)]
            rect(job, (x, yy, ww, hh), fill)
            col = DGREY if fill in (G_LIME, 'E6EC8A', 'F0F3C0') else C.text_color(fill)
            if hh >= sz * 1.3:
                yl = yy + min(hh / 2, 22) if (k == len(rs) - 1 and hh > 44) else yy + hh / 2
                T(job, _pct(vals[k], spec.get('format')), x + ww / 2, yl, sz, False, col, key='val')
        return rs

    # reference column + row labels
    if ref:
        rs = column(ref_x, ref['values'], dark, rbw)
        for k, (yy, hh) in enumerate(rs):
            if k < len(segs):
                T(job, segs[k], ref_x - 12, yy + hh / 2, sz + 1.5, True, '555555', align='r', key='seg')
        TL(job, W(job, ref['name'], rbw + 34, sz, True), ref_x + rbw / 2, y_top - 10, sz, True, G_TEXT, valign='bottom',
           key='hdr')
        ln(job, [(ref_x - 34, y_base), (ref_x + rbw + 34, y_base)], 'BFBFBF', 0.75, key='base')
        # chevron divider: a tall thin light triangle pointing right
        C.path(job, [dict(pts=[[chev_x - 6, y_top - 6], [chev_x + 16, (y_top + yr + r_ring) / 2], [chev_x - 6, yr + r_ring]],
                          closed=True)], 'E4E4E4', None, 'chev')
    else:
        rs = _stack(V[0], y_base, colh)
        for k, (yy, hh) in enumerate(rs):
            if k < len(segs):
                T(job, segs[k], x0 - 12, yy + hh / 2, sz + 1, False, DGREY, align='r', key='seg')
    # main columns
    tops = []
    for i, c in enumerate(cats):
        cols = litc if i == lit else dark
        rs = column(xs[i], V[i], cols, bw)
        tops.append(rs)
        if i == lit:                             # the highlight: a full frame in the darkest ink of the page
            hi_ = (C.CS.ACTIVE.get('brand') or {}).get('dark', '5E6A0A')
            rect(job, (xs[i] - 2.5, y_top - 2.5, bw + 5, colh + 5), None, line=hi_, lw=2.5)
        TL(job, W(job, c, bw + 34, sz, True), xs[i] + bw / 2, y_top - 10, sz, True, G_OLIVE if i == lit else G_TEXT,
           valign='bottom', key='hdr')
    # dashed links between the top edges of segments (each boundary above the bottom segment) and along the top
    for i in range(len(cats) - 1):
        a, b = tops[i], tops[i + 1]
        for k in range(1, min(len(a), len(b))):
            ln(job, [(xs[i] + bw, a[k][0] + a[k][1]), (xs[i + 1], b[k][0] + b[k][1])], '6E6E6E', 0.6, 'dash', key='link')
        ln(job, [(xs[i] + bw, y_top), (xs[i + 1], y_top)], '6E6E6E', 0.6, 'dash', key='link')
    # baseline with ticks at category boundaries
    ln(job, [(x0 - 10, y_base), (x1, y_base)], 'BFBFBF', 0.75, key='base')
    for i in range(1, len(cats)):
        xb = x0 + pt * i
        ln(job, [(xb, y_base), (xb, y_base + 4)], 'BFBFBF', 0.75, key='tick')
    ln(job, [(x0 - 10, y_base), (x0 - 10, y_base + 4)], 'BFBFBF', 0.75, key='tick')
    ln(job, [(x1, y_base), (x1, y_base + 4)], 'BFBFBF', 0.75, key='tick')
    # ring row
    if rings:
        rf = rings.get('format', {'suffix': '%'})
        lab = W(job, rings['label'], lab_w - 14, sz + 0.5, True)
        TL(job, lab, (ref_x - 14) if ref else x0 - 14, yr, sz + 0.5, True, DGREY, align='r', key='ringlab')
        items = []
        if ref and rings.get('ref') is not None:
            items.append((ref_x + rbw / 2, rings['ref'], False))
        for i, v in enumerate(rings['values']):
            items.append((xs[i] + bw / 2, v, i == lit))
        for cx, v, is_lit in items:
            if is_lit:
                # the lit ring is one full, strong ring: the darkest ink of the page (the brand's dark in a brand)
                hi_ = (C.CS.ACTIVE.get('brand') or {}).get('dark', '5E6A0A')
                oval(job, cx, yr, r_ring, 'FFFFFF', hi_, 3.6, key='ring')
                T(job, B.fmtv(v, rf), cx, yr, sz + 0.5, True, hi_, key='ring')
            else:
                oval(job, cx, yr, r_ring, 'FFFFFF', G_MID, 3.2, key='ring')
                C.line(job, B.arc_pts(cx, yr, r_ring, 100, 260), dict(color=G_BRIGHT, width_pt=3.2), 'ring')
                T(job, B.fmtv(v, rf), cx, yr, sz + 0.5, True, G_TEXT, key='ring')


# ================================================================================================= like 25
def draw_shift_split_columns(job, spec):
    """left: {title, categories, values [[bottom, top]...], labels (per segment, bottom -> top), delta}; right: {title,
    categories, values, lit: [indexes], bracket: {from, to, label}}. Two 100% column panels split by a rule with a
    'next' circle; the left panel links its columns with dotted lines and a change label, the right one boxes the lit
    columns and groups them under a dotted bracket."""
    W_, H_ = job.w_pt, job.h_pt
    L, R = spec['left'], spec['right']
    sz = 10.5
    colors = spec.get('colors', [G_DARK, G_MID, G_BRIGHT, G_OLIVE])
    hdr_h = 2 * B.pitch(job, 12) + 4
    split = W_ * spec.get('split', 0.45)
    nR = len(R['categories'])
    _, bwr, _ = B.slots(split + 26, W_ - 2 - split - 26, nR, 0.38)
    ncl = max(len(W(job, c, B.slots(split + 26, W_ - 2 - split - 26, nR, 0.38)[2] - 2, sz + 1)) for c in R['categories'])
    cat_room = 12 + ncl * B.pitch(job, sz + 1)                 # the names under the columns, all their lines
    avail = H_ - hdr_h - 34 - max(34, cat_room)
    colh = min(avail, spec.get('ratio', 5.4) * bwr)
    oy = max(0.0, (avail - colh) * 0.55)
    y_top = oy + hdr_h + 34
    y_base = y_top + colh
    # ---- left panel
    lx0, lx1 = 0, split - 16
    labw = max(tw(job, l, sz) for l in L.get('labels', ['']) + ['x'] * 0)
    labw = min(max(labw, 70), 95)
    nL = len(L['categories'])
    xs, bw, pt = B.slots(lx0, lx1 - lx0 - labw - 6, nL, 0.47)
    TL(job, W(job, L['title'], split - 40, 12), 18, oy + 4, 12, False, G_TEXT, align='l', valign='top', key='hdr')
    tops = []
    for i, vals in enumerate(L['values']):
        rs = _stack(vals, y_base, colh)
        tops.append(rs)
        for k, (yy, hh) in enumerate(rs):
            rect(job, (xs[i], yy, bw, hh), colors[k % len(colors)])
            if hh > sz * 1.4:
                T(job, _pct(vals[k], L.get('format')), xs[i] + bw / 2, yy + (min(hh / 2, 26) if k == len(rs) - 1 else hh / 2),
                  sz, False, 'FFFFFF', key='val')
        T(job, L['categories'][i], xs[i] + bw / 2, y_base + 8, sz + 1, False, DGREY, valign='top', key='cat')
    for i in range(nL - 1):
        a, b = tops[i], tops[i + 1]
        for k in range(1, min(len(a), len(b))):
            ln(job, [(xs[i] + bw, a[k][0] + a[k][1]), (xs[i + 1], b[k][0] + b[k][1])], '6E6E6E', 0.6, 'dash', key='link')
        ln(job, [(xs[i] + bw, y_top), (xs[i + 1], y_top)], '6E6E6E', 0.6, 'dash', key='link')
    if L.get('delta') and nL >= 2:
        # the change label sits under the link between the two bottom segments, 6 pt clear of it at its widest
        (ya, ha), (yb, hb) = tops[-2][0], tops[-1][0]
        x_a, x_b = xs[-2] + bw, xs[-1]
        mx = (x_a + x_b) / 2
        my = (ya + yb) / 2
        wd = tw(job, L['delta'], sz + 1, True)
        slope = abs(yb - ya) / max(x_b - x_a, 1)
        dy = B.pitch(job, sz + 1) / 2 + 8 + slope * (wd / 2 + 6)
        T(job, L['delta'], mx, my + dy, sz + 1, True, G_TEXT, italic=True, key='delta')
    last = tops[-1]
    for k, lab in enumerate(L.get('labels', [])):
        if k < len(last):
            yy, hh = last[k]
            lines = W(job, lab, labw + 4, sz)
            TL(job, lines, xs[-1] + bw + 8, yy + (min(hh / 2, 40) if k == 0 else hh / 2), sz, False, DGREY, align='l', key='lab')
    ln(job, [(lx0, y_base), (xs[-1] + bw + 30, y_base)], 'A6A6A6', 0.75, key='base')
    for xb in [lx0] + [xs[i] + bw + (pt - bw) / 2 for i in range(nL)]:
        ln(job, [(xb, y_base), (xb, y_base + 4)], 'A6A6A6', 0.75, key='tick')
    # ---- divider
    ln(job, [(split, y_top - 40), (split, y_base + 22)], '9A9A9A', 1.0, key='div')
    B.chevron_circle(job, split, (y_top + y_base) / 2, 11, G_BRIGHT)
    # ---- right panel
    rx0, rx1 = split + 26, W_ - 2
    nR = len(R['categories'])
    xs, bw, pt = B.slots(rx0, rx1 - rx0, nR, 0.38)
    T(job, R['title'], rx0 + 8, oy + 4, 12, False, G_TEXT, align='l', valign='top', key='hdr')
    lit = set(R.get('lit', []))
    for i, vals in enumerate(R['values']):
        rs = _stack(vals, y_base, colh)
        for k, (yy, hh) in enumerate(rs):
            rect(job, (xs[i], yy, bw, hh), colors[k % len(colors)])
        for k, (yy, hh) in enumerate(rs):
            if hh > sz * 1.4:
                T(job, _pct(vals[k], R.get('format')), xs[i] + bw / 2, yy + (min(hh / 2, 26) if k == len(rs) - 1 else hh / 2),
                  sz, False, 'FFFFFF', key='val')
        if i in lit:
            yy, hh = rs[0]
            rect(job, (xs[i] + 0.8, yy + 0.8, bw - 1.6, hh - 1.6), None, line='C8D400', lw=2.2)
        cl = W(job, R['categories'][i], pt - 2, sz + 1)
        TL(job, cl, xs[i] + bw / 2, y_base + 8, sz + 1, False, DGREY, valign='top', key='cat')
    ln(job, [(rx0 - 10, y_base), (rx1, y_base)], 'A6A6A6', 0.75, key='base')
    for i in range(nR + 1):
        xb = rx0 + pt * i if 0 < i < nR else (rx0 - 10 if i == 0 else rx1)
        ln(job, [(xb, y_base), (xb, y_base + 4)], 'A6A6A6', 0.75, key='tick')
    br = R.get('bracket')
    if br:
        a, b = br['from'], br['to']
        yb = y_top - 18
        B.dot_bracket(job, xs[a] + 4, xs[b] + bw - 4, yb, '6E6E6E', 1.0, 2.4)
        T(job, br['label'], (xs[a] + xs[b] + bw) / 2, yb - 11, 12, False, G_TEXT, key='br')


# ================================================================================================= like 26
def draw_stack_to_waterfall(job, spec):
    """title, segments (bottom -> top), years, values [[per segment] per year] (100% each), group: {from, to, label}
    (segment indexes grouped by the brackets), year_tag (circle text), steps: {names, values} (waterfall built bottom up
    to a total), letters (one per bracketed step), notes ([text] for a side panel keyed a, b, c). Stacked columns with
    dotted brackets and value tags, a rule with a 'next' circle, then a waterfall of the latest year."""
    W_, H_ = job.w_pt, job.h_pt
    segs, years, V = spec['segments'], spec['years'], spec['values']
    cols = spec.get('colors', [G_OLIVE, G_BRIGHT, G_MID, G_NAVY, '4E8FB0'])
    sz = 9.5
    notes = spec.get('notes')
    cw = W_ * 0.66 if notes else W_
    y_top = 74
    y_base = H_ - 64
    # waterfall names too wide for their slot at 9 pt take two rows: the plot ends higher to leave that room
    _n2 = len(spec['steps']['names']) + 1
    _pt2 = (cw - 6 - (cw * 0.475 + 20)) / _n2
    _cs = B.fit_size(job, list(spec['steps']['names']) + [spec['steps'].get('total', 'Total')], _pt2 - 4, sz + 0.5, floor=9.0)
    if any(tw(job, w_, _cs) > _pt2 - 4 for l_ in spec['steps']['names'] for w_ in str(l_).split()):
        y_base -= 3.2 * B.pitch(job, _cs)           # the second row of names, and the letters' bracket under it
    colh = y_base - y_top
    grp = spec.get('group')
    # ---- left stacked columns
    labw = min(max(tw(job, s, sz) for s in segs) + 6, cw * 0.13)    # long segment names wrap, the stack keeps its width
    lx = labw + 4
    left_w = cw * 0.43 - lx
    xs, bw, pt = B.slots(lx, left_w, len(years), 0.50 if grp else 0.40)
    T(job, spec.get('heading', ''), cw * 0.26, 10, 12, True, '595959', key='hdr')
    for i, vals in enumerate(V):
        rs = _stack(vals, y_base, colh)
        for k, (yy, hh) in enumerate(rs):
            rect(job, (xs[i], yy, bw, hh), cols[k % len(cols)])
            if hh > sz * 1.15:
                T(job, _pct(vals[k], spec.get('format')), xs[i] + bw / 2, yy + hh / 2, sz, False, 'FFFFFF', key='val')
        if i == 0:
            # segment names at the left: at their segment's middle, pushed apart (top down) so thin segments' names
            # never sit on each other; a short leader joins a moved name to its segment
            labs = [W(job, segs[k], labw - 2, sz) for k in range(len(rs))]
            hs_ = [len(l_) * B.pitch(job, sz) for l_ in labs]
            want = [yy + hh / 2 for yy, hh in rs]
            order = sorted(range(len(rs)), key=lambda k_: want[k_])
            got = dict(zip(range(len(rs)), want))
            prev = y_top - 30
            for k_ in order:
                got[k_] = max(want[k_], prev + hs_[k_] / 2 + 2)
                prev = got[k_] + hs_[k_] / 2
            over = prev - y_base
            if over > 0:                                     # pushed past the base: shift the stack of names up
                for k_ in order:
                    got[k_] -= over
            for k_ in range(len(rs)):
                lx_ = xs[0] - 6
                if abs(got[k_] - want[k_]) > 2:
                    lx_ = xs[0] - 14
                    ln(job, [(xs[0] - 12, got[k_]), (xs[0] - 1, want[k_])], 'A6A6A6', 0.6, key='lead')
                TL(job, labs[k_], lx_, got[k_], sz, False, DGREY, align='r', key='seg')
        T(job, years[i], xs[i] + bw / 2, y_base + 14, sz + 0.5, False, DGREY, key='cat')
        if grp:
            ya = rs[grp['to']][0]
            yb = rs[grp['from']][0] + rs[grp['from']][1]
            bx = xs[i] + bw + min(22.0, (pt - bw) * 0.62)
            B.vdot_bracket(job, bx, ya, yb, '9A9A9A', 1.0, 2.4)
            share = sum(vals[grp['from']:grp['to'] + 1])
            tag = _pct(share, spec.get('format'))
            th = tw(job, tag, sz + 1.5, True) + 8
            ym = (ya + yb) / 2
            tx = xs[i] + bw + min(11.0, (pt - bw) * 0.31)
            B.vtag(job, tag, tx, ym, th, 13, G_DARK, 'FFFFFF', sz + 1)
            if i == len(years) - 1:
                B.vtext(job, grp['label'], bx + 11, ym, sz + 1, False, DGREY, italic=True, key='glab')
    ln(job, [(lx - 14, y_base), (xs[-1] + bw + 16, y_base)], 'A6A6A6', 0.75, key='base')
    for xb in (lx - 14, (xs[0] + bw + xs[1]) / 2 if len(xs) > 1 else xs[0], xs[-1] + bw + 16):
        ln(job, [(xb, y_base), (xb, y_base + 4)], 'A6A6A6', 0.75, key='tick')
    if len(xs) > 1:
        mx = (xs[0] + bw + xs[1]) / 2
        C.path(job, [dict(pts=[[mx - 3.5, y_base + 4], [mx - 0.5, y_base + 4], [mx + 3.5, y_base - 4], [mx + 0.5, y_base - 4]],
                          closed=True)], G_OLIVE, None, 'break')
    # ---- divider
    dx = cw * 0.475
    ln(job, [(dx, y_top - 22), (dx, H_ - 22)], '9A9A9A', 1.0, key='div')
    B.chevron_circle(job, dx, (y_top + y_base) / 2 + 20, 11, G_BRIGHT)
    # ---- waterfall
    st_ = spec['steps']
    names, vals = st_['names'], st_['values']
    if len(names) == len(V[-1]):
        vals = list(V[-1])                    # the waterfall steps are the latest column's segments, as drawn
    n = len(vals) + 1
    wx0, wx1 = dx + 20, cw - 6
    xs2, bw2, pt2 = B.slots(wx0, wx1 - wx0, n, 0.38)
    total = sum(vals)
    sc = lambda v: y_base - colh * v / (total or 1)
    run = 0
    wcols = [cols[k % len(cols)] for k in range(len(vals))] + ['C8C8C8']
    prev_top = None
    csz = B.fit_size(job, list(names) + [st_.get('total', 'Total')], pt2 - 4, sz + 0.5, floor=9.0)
    stagger = any(tw(job, w_, csz) > pt2 - 4 for l_ in list(names) + [st_.get('total', 'Total')] for w_ in str(l_).split())
    for i in range(n):
        if i < len(vals):
            a, b = run, run + vals[i]
            run = b
        else:
            a, b = 0, total
        rect(job, (xs2[i], sc(b), bw2, sc(a) - sc(b)), wcols[i])
        T(job, _pct(vals[i] if i < len(vals) else total, spec.get('format')), xs2[i] + bw2 / 2, sc(b) - 5.5, sz, True, DGREY,
          valign='baseline', key='val')                 # 5.5 pt over the bar: clear of the dashed link at its top
        if prev_top is not None:
            ln(job, [(xs2[i - 1] + bw2, prev_top), (xs2[i], prev_top)], '6E6E6E', 0.6, 'dash', key='link')
        prev_top = sc(b)
        lab = names[i] if i < len(names) else st_.get('total', 'Total')
        # names too wide for their slot even at 9 pt take two rows, every other one lower
        TL(job, W(job, lab, pt2 - 4, csz), xs2[i] + bw2 / 2, y_base + 7 + (2.1 * B.pitch(job, csz) if stagger and i % 2 else 0),
           csz, False, DGREY, valign='top', key='cat')
    ln(job, [(wx0, y_base), (wx1, y_base)], 'A6A6A6', 0.75, key='base')
    for i in range(n + 1):
        xb = wx0 + pt2 * i
        ln(job, [(xb, y_base), (xb, y_base + 4)], 'A6A6A6', 0.75, key='tick')
    # group bracket over the grouped steps, tag and label
    if grp:
        a, b = grp['from'], grp['to']
        a, b = max(1, a), min(len(vals) - 1, b)
        share = sum(vals[a:b + 1])
        yb = min(sc(sum(vals[:k + 1])) for k in range(a, b + 1)) - 52
        yb = max(yb, 30)
        x_a, x_b = xs2[a] - 4, xs2[b] + bw2 + 4
        B.dot_bracket(job, x_a, x_b, yb, '9A9A9A', 1.0, 2.4)
        tag = _pct(share, spec.get('format'))
        tww = tw(job, tag, sz + 1.5, True) + 8
        rect(job, ((x_a + x_b) / 2 - tww / 2, yb - 22, tww, 15), G_MID)
        T(job, tag, (x_a + x_b) / 2, yb - 14.5, sz + 1.5, True, 'FFFFFF', key='tag')
        T(job, grp['label'], (x_a + x_b) / 2, yb + 10, sz + 1, False, DGREY, italic=True, key='glab')
    if spec.get('year_tag'):
        cx = xs2[min(n - 2, max(2, n - 2))] + bw2 / 2 + pt2 * 0.25
        oval(job, cx, 28, 20, 'FFFFFF', G_BRIGHT, 1.6, key='yr')
        T(job, str(years[-1]), cx, 28, sz + 2, True, '595959', key='yr')   # the waterfall is the latest year
    letters = spec.get('letters')
    if letters:
        ly = H_ - 14
        # one letter per step, except the grouped steps, which share one letter centred under a dotted bracket
        ga, gb = (max(1, grp['from']), min(len(vals) - 1, grp['to'])) if grp else (None, None)
        spots, i = [], 0
        while i < len(vals):
            if grp and i == ga:
                xa_, xb_ = xs2[ga] - 4, xs2[gb] + bw2 + 4
                B.dot_bracket(job, xa_, xb_, ly - 21, '9A9A9A', 1.0, 2.2)
                spots.append((xa_ + xb_) / 2)
                i = gb + 1
            else:
                spots.append(xs2[i] + bw2 / 2)
                i += 1
        for k, cx in enumerate(spots[:len(letters)]):
            oval(job, cx, ly, 10.5, 'FFFFFF', G_BRIGHT, 1.3, key='letter')
            T(job, letters[k], cx, ly, sz, True, '404040', key='letter')
    # ---- side notes panel
    if notes:
        px = cw + 4
        l_, t_, xr, b_ = B.edges(job)              # full bleed: slide top to slide bottom, to the right edge
        tip_y = t_ + (b_ - t_) * 0.49
        sh = C.path(job, [dict(pts=[[px, t_], [xr, t_], [xr, b_], [px, b_], [px + 40, tip_y]], closed=True)], G_BRIGHT,
                    None, 'panel')
        IC.grad(sh, [(0.0, '2DBA72'), (1.0, '178A55')], 70)
        B.narrow_title(job, px - 6)
        nsz = 13.0
        blocks = [W(job, n_, xr - px - 74, nsz) for n_ in notes]
        used = sum(len(b_) * B.pitch(job, nsz) for b_ in blocks)
        gap_ = max(22.0, min(48.0, (H_ * 0.84 - used) / max(len(notes) - 1, 1)))
        ny = max(t_ + (b_ - t_) * 0.18, tip_y - used / 2 - gap_ * (len(notes) - 1) / 2 - 20)
        for k, n_ in enumerate(notes):
            oval(job, px + 46, ny + 7, 9.5, 'FFFFFF', key='note')
            T(job, (letters[k] if letters and k < len(letters) else chr(97 + k)), px + 46, ny + 7, sz, False, '404040', key='note')
            lines = W(job, n_, xr - px - 74, nsz)
            TL(job, lines, px + 62, ny, nsz, False, 'FFFFFF', align='l', valign='top', key='note')
            ny += len(lines) * B.pitch(job, nsz) + gap_
