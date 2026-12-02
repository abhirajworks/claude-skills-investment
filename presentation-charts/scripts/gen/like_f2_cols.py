"""F2 column stories and waterfalls: uplift_pairs (like 2), bridge_factors (15), step_compare (20),
pnl_bridge (32, 33), reduction_bridge (67)."""
import math
import common as C
from like_f2_util import (sty, pen, T, TL, W, tw, lh, poly, outline, box, ln, head, arrow, fmt, runs, grad, pill,
                          rich_wrap, icon_tile, banner, banner_height, page_job, source_front,
                          loop_ring, page_bounds, Wbal)

S = 'Source: sample data to show the form'


# ============================================================================================ uplift_pairs (like 2)
def _uplift_group(job, g, gi, bx0, bl, yb, k, f, acc, basec, dark, lit, st):
    """one group: baseline, bars, values, category labels and the bracket with the uplift. Returns the left leg x."""
    s_val, s_cat, s_grp, gname, big_size, small_size = st
    bars = g['bars']
    m = len(bars)
    pitch = bl / m
    bw = C.CS.bar_width(pitch) if C.CS.ACTIVE['scale'] else pitch * 0.64
    ln(job, [(bx0, yb), (bx0 + bl, yb)], pen('A6A6A6', 1.25), 'base')
    tops = []
    for bi, b in enumerate(bars):
        cx = bx0 + pitch * (bi + 0.5)
        h = b['value'] * k
        col = b.get('color') or (acc if bi == m - 1 else basec)
        box(job, (cx - bw / 2, yb - h, bw, h), col, pen('D4D4D4', 0.75), 'bar')
        T(job, fmt(b['value'], f), cx, yb - h - 5, s_val, align='c', valign='baseline', key='val')
        T(job, b['label'], cx, yb + 3, s_cat, align='c', valign='top', key='cat')
        tops.append((cx, yb - h - 5 - s_val.size * 0.74))
    TL(job, gname, bx0 + bl / 2, yb + 3 + lh(s_cat) + 1, s_grp, align='c', valign='top', key='grp')
    if m < 2:
        return (tops[0][0] if tops else bx0), yb - 60
    up = g.get('uplift')
    if up is None:
        up = '%+.0fpp' % (bars[-1]['value'] - bars[0]['value'])
    big = gi == lit
    s_up = sty(job, big_size, bold=C.CS.ACTIVE['scale'], color=acc) if big else sty(job, small_size, bold=True, color=dark)
    (xl, yl), (xr, yr) = tops[0], tops[-1]
    tip_y = yr - 5
    top_lab = min(t[1] for t in tops)
    ybr = min(tip_y, top_lab - 5) - s_up.size * (1.3 if big else 1.25)
    gp = pen('8C8C8C', 0.9)
    ln(job, [(xl, yl - 9), (xl, ybr)], gp, 'brk')
    wt = tw(up, s_up)
    mx = (xl + xr) / 2
    g_ = 8 if C.CS.ACTIVE['scale'] else 3      # the label keeps clear of its bracket
    if big:                                  # big uplift starts right of the left leg, the line runs on from its end
        mx = xl + g_ + wt / 2
    if mx - wt / 2 - g_ > xl:
        ln(job, [(xl, ybr), (mx - wt / 2 - g_, ybr)], gp, 'brk')
    if mx + wt / 2 + g_ < xr:
        ln(job, [(mx + wt / 2 + g_, ybr), (xr, ybr)], gp, 'brk')
    rtop = ybr if mx + wt / 2 + g_ < xr else ybr + s_up.size * 0.45 + g_
    ln(job, [(xr, rtop), (xr, tip_y - 4)], gp, 'brk')
    head(job, (xr, tip_y), (xr, ybr), '8C8C8C', 4.0, 'brk')
    T(job, up, mx, ybr, s_up, align='c', valign='middle', key='uplift')
    return xl, ybr - s_up.size * 0.5


def draw_uplift_pairs(job, spec):
    """groups: [{name, bars: [{label, value}], uplift?}], axis_label, heading, lit (group with the big uplift text),
    panel {text} (statement panel at left with a pointed right edge, the chart then sits on a grey field), bleed (the
    panel and the field fill the whole slide, as a page with no title: give no title then).
    Per group a grey 'before' bar and accent 'after' bar(s) on their own baseline, a bracket from the first bar label up,
    across and down with an arrow to the last bar label, the uplift written on the bracket."""
    acc = spec.get('accent', '22B26E')
    basec = spec.get('base_color', '9C9C9C')
    dark = '3F3F3F'
    f = spec.get('format', {'suffix': '%', 'decimals': 0})
    groups = spec['groups']
    n = len(groups)
    panel = spec.get('panel')
    lit = spec.get('lit', 0)
    vmax = max(b['value'] for g in groups for b in g['bars']) or 1
    if panel and spec.get('bleed'):
        jb = page_job(job)
        Wd, H = jb.w_pt, jb.h_pt
        pw = Wd * panel.get('width', 0.388)
        tip = Wd * 0.056
        box(jb, (pw, 0, Wd - pw, H), spec.get('field', 'F1F1F1'), None, 'field')
        sh = poly(jb, [(0, 0), (pw, 0), (pw + tip, H * 0.5), (pw, H), (0, H)], '1F8F5C', None, 'panel')
        grad(sh, [(0, '2BB673'), (0.5, '1E9A62'), (1, '157548')], 120)
        sp = sty(jb, panel.get('size', 25), color='FFFFFF')
        pl = W(jb, panel['text'], pw - Wd * 0.075, sp)
        TL(jb, pl, Wd * 0.052, H * 0.5, sp, align='l', valign='middle', key='paneltext')
        s_head = sty(jb, 15, color=acc)
        s_ax = sty(jb, 11.5, color=acc)
        s_val = sty(jb, 11, color=dark)
        s_cat = sty(jb, 13, color=dark)
        s_grp = sty(jb, 14, color=acc)
        fx0, fx1 = Wd * 0.495, Wd * 0.93
        gw = (fx1 - fx0) / n
        bl = gw * 0.92
        yb = H * 0.677
        k = H * 0.225 / vmax                 # the tallest bar a little over a fifth of the page
        if spec.get('heading'):
            hl = Wbal(jb, spec['heading'], Wd * 0.33, s_head)
            TL(jb, hl, (fx0 + fx1) / 2 + gw * 0.08, H * 0.25, s_head, align='c', valign='top', key='head')
        legs = []
        for gi, g in enumerate(groups):
            gname = W(jb, g['name'], gw * 0.7, s_grp)
            legs.append(_uplift_group(jb, g, gi, fx0 + gw * gi + (gw - bl) / 2, bl, yb, k, f, acc, basec, dark, lit,
                                      (s_val, s_cat, s_grp, gname, 28, 14)))
        if spec.get('axis_label'):
            ax_lines = W(jb, spec['axis_label'], Wd * 0.09, s_ax)
            TL(jb, ax_lines, legs[0][0] - 8, legs[0][1], s_ax, align='r', valign='top', key='axlab')
        ox = job.ox / float(C.EMU_PT)
        source_front(job, x=pw + tip + Wd * 0.02 - ox, w=Wd - pw - tip - Wd * 0.06)
        return
    Wd, H = job.w_pt, job.h_pt
    X0 = 0.0
    if panel:
        pw = Wd * panel.get('width', 0.405)
        tip = Wd * 0.055
        box(job, (pw, 0, Wd - pw, H), spec.get('field', 'F1F1F1'), None, 'field')
        sh = poly(job, [(0, 0), (pw, 0), (pw + tip, H * 0.5), (pw, H), (0, H)], '1F8F5C', None, 'panel')
        grad(sh, [(0, '2BB673'), (0.55, '1E9A62'), (1, '177A4E')], 125)
        sp = sty(job, panel.get('size', 22), color='FFFFFF')
        pl = W(job, panel['text'], pw - 44, sp)
        TL(job, pl, 26, H * 0.47, sp, align='l', valign='middle', key='paneltext')
        X0 = pw + tip + Wd * 0.02
    s_head = sty(job, 14.5 if panel else 15, color=acc)
    s_ax = sty(job, 11 if panel else 12, color=acc)
    s_val = sty(job, 10.5 if panel else 11.5, color=dark)
    s_cat = sty(job, 12.5 if panel else 13, color=dark)
    s_grp = sty(job, 13.5 if panel else 14, color=acc)
    ax_lines = W(job, spec.get('axis_label', ''), 64 if panel else 92, s_ax) if spec.get('axis_label') else []
    lw = (max(tw(l, s_ax) for l in ax_lines) + 12) if ax_lines else 10
    gx0 = X0 + lw
    gw = (Wd - gx0 - (Wd * 0.01 if panel else 0)) / n
    y = (H * 0.04 if C.CS.ACTIVE['scale'] else H * 0.13) if panel else 0
    if spec.get('heading'):
        hl = Wbal(job, spec['heading'], (Wd - X0) * (0.85 if C.CS.ACTIVE['scale'] else 0.62), s_head)
        TL(job, hl, X0 + (Wd - X0) / 2 + lw * 0.35, y, s_head, align='c', valign='top', key='head')
        y += len(hl) * lh(s_head) + 10
    gnames = [W(job, g['name'], gw * 0.7, s_grp) for g in groups]
    gn_h = max(len(g) for g in gnames) * lh(s_grp)
    if panel and C.CS.ACTIVE['scale']:     # drawn for its box: the bars take the height the labels leave
        yb = H - 6 - gn_h - 4 - lh(s_cat) - 8
        hmax = (yb - y) - 14 - 9 - 28 * 1.3 - 26
    elif panel:
        yb = H * 0.68
        hmax = min(H * 0.25, (yb - y) - 14 - 9 - 28 * 1.2 - 20)
    else:
        yb = H - 2 - gn_h - 4 - lh(s_cat) - 6
        hmax = max(40.0, (yb - y) - 14 - 9 - 28 * 1.45 - 26)
        hmax = min(hmax, (yb - y) * 0.62)
    k = hmax / vmax
    if ax_lines:
        TL(job, ax_lines, gx0 - 10, y + (8 if panel else 4), s_ax, align='r', valign='top', key='axlab')
    for gi, g in enumerate(groups):
        bl = gw * (0.9 if panel else 0.86)
        _uplift_group(job, g, gi, gx0 + gw * gi + (gw - bl) / 2, bl, yb, k, f, acc, basec, dark, lit,
                      (s_val, s_cat, s_grp, gnames[gi], 25 if panel else 28, 12.5 if panel else 14))


EX_UPLIFT = dict(
    title='Leaders expect a larger gain', subtitle='Expected yearly sales gain from the new channel', source=S,
    heading='Expected future sales gain from the new channel', axis_label='% yearly extra sales',
    groups=[dict(name='Top quartile firms', bars=[dict(label='Today', value=12), dict(label='Target', value=27)]),
            dict(name='Bottom quartile firms', bars=[dict(label='Today', value=5), dict(label='Target', value=14)])],
    format=dict(suffix='%', decimals=0), lit=0,
    panel=dict(text='The most advanced firms also expect a larger future sales gain from the new channel'))


# ============================================================================================ bridge_factors (like 15)
def _cross(job, cx, cy, r, key='cross'):
    t = r * 0.3
    plus = [(t, r), (-t, r), (-t, t), (-r, t), (-r, -t), (-t, -t), (-t, -r), (t, -r), (t, -t), (r, -t), (r, t), (t, t)]
    c45 = math.sqrt(0.5)
    pts = [(cx + (x - y) * c45, cy + (x + y) * c45) for x, y in plus]
    poly(job, pts, 'E8E8E8', pen('3A3A3A', 0.9), key)


def _factors(job, spec, fac, lines, cx, nb, bw, sw, badge_c):
    """two factors side by side under a column: bold italic number, label lines under it; a cross between them when
    they multiply (factor_join 'x'). nb = baseline of the numbers."""
    sv = sty(job, 11.5, bold=True, italic=True, color=badge_c)
    sl = sty(job, 11)
    gap = sw * 0.25 if C.CS.ACTIVE['scale'] else bw * 0.6
    if spec.get('factor_join', 'x') == 'x':
        _cross(job, cx, nb - 11 * 0.36 + lh(sl) * 0.45, 9.0)
    for side, fc, ls in zip((-1, 1), fac[:2], lines):
        fx = cx + side * gap
        vt = fmt(fc['value'])
        T(job, vt, fx, nb, sv, align='c', valign='baseline', key='fval')
        if fc.get('sup'):
            T(job, fc['sup'], fx + tw(vt, sv) / 2 + 0.5, nb - 4, sty(job, 6.5, bold=True, italic=True, color=badge_c),
              align='l', valign='baseline', key='fsup')
        TL(job, ls, fx, nb + lh(sl), sl, align='c', valign='baseline', key='flab')


def draw_bridge_factors(job, spec):
    """start {label, value}, steps [{label, value (negative = fall), factors?: [{value, label, sup?}]}], end {label},
    heading, y_title, note {lead, text, detail, under}. A three column bridge with a bracket and a badge with the change,
    a funnel under the step that opens into 'A x B' factors, and a note box tied to a detail line.
    factor_join: 'x' (default, the factors multiply), or 'none' (two facts side by side, no cross). end.factors puts
    the factors under the end column. Factors never cross a bar or the axis: when the room under the step bar is too
    small, they move into a reserved row under the category labels."""
    Wd, H = job.w_pt, job.h_pt
    f = spec.get('format', {'decimals': 0})
    green = spec.get('color', '5BAD84')
    gline = spec.get('line_color', '3F8A62')
    badge_c = spec.get('badge_color', '1DB954')
    acc = spec.get('accent', '1B7A50')
    s = sty(job, 9)
    s_ax = sty(job, 9)
    s_t = sty(job, 10)
    s_head = sty(job, 11.5, bold=True)
    s_cat = sty(job, 9.5)
    y0 = 0
    if spec.get('heading'):
        T(job, spec['heading'], Wd / 2, 0, s_head, align='c', valign='top', key='head')
        y0 = lh(s_head) + 4
        ln(job, [(Wd * 0.045, y0), (Wd * 0.955, y0)], pen(acc, 2.0), 'rule')
    start, steps, end = spec['start'], spec.get('steps') or [spec['step']], spec['end']
    vals = [start['value']]
    lvl = start['value']
    for st_ in steps:
        lvl += st_['value']
        vals.append(lvl)
    endv = end.get('value', lvl)
    ticks = C.nice_ticks(0, max(vals + [endv]) * 1.2, 4)
    tick_lab = [fmt(t, {'decimals': 0}) for t in ticks]
    tl_w = max(tw(t, s_ax) for t in tick_lab)
    yt_w = tw(spec.get('y_title', ''), s_t) + 10 if spec.get('y_title') else 0
    ax = max(yt_w + tl_w + 10, 84 if spec.get('note') else 0)
    pr = Wd - 44
    side = spec.get('factor_join', 'x') in ('none', 'note') and any(st_.get('factors') for st_ in
                                                                     (spec.get('steps') or [spec.get('step', {})]))
    side_w = Wd * 0.24 if side else 0
    pr -= side_w
    # the badge is sized to its numbers; the plot starts low enough that it never reaches the heading rule
    d0 = endv - start['value']
    l0 = spec.get('badge', [fmt(d0, spec.get('format', {})) if d0 < 0 else '+' + fmt(d0, spec.get('format', {})),
                            '(%+.0f%%)' % (100.0 * d0 / start['value'])])
    r0 = max(max(tw(t, sty(job, 12, bold=True)) for t in l0) / 2 + 9, 25)
    ytop = y0 + max(16, r0 * 0.92 + 6 - 10)
    note = spec.get('note')
    cats = [start] + steps + [end]
    n = len(cats)
    sw = (pr - ax) / n
    cat_lines = [W(job, c['label'], sw * 0.95, s_cat) for c in cats]
    cat_h = max(len(c) for c in cat_lines) * lh(s_cat)
    det_lines = W(job, note['detail'], sw * 0.62, sty(job, 9, italic=True)) if note and note.get('detail') else []
    det_h = (len(det_lines) * lh(s) + 14) if det_lines else 0
    fn = spec.get('footnote')
    s_fn = sty(job, 8)
    fn_lines = W(job, fn, Wd - 4, s_fn) if fn else []
    sv_ = sty(job, 11.5, bold=True, italic=True)
    sl_ = sty(job, 11)
    fac_cols = [(i, st_['factors']) for i, st_ in enumerate(steps, 1) if st_.get('factors') and not side]
    if end.get('factors'):
        fac_cols.append((n - 1, end['factors']))
    fac_lines = {i: [Wbal(job, fc['label'], sw * 0.44, sl_) for fc in fac[:2]] for i, fac in fac_cols}
    fac_h = {i: lh(sv_) + max(len(l) for l in ls) * lh(sl_) + 10 for i, ls in fac_lines.items()}
    yb0 = H - 4 - det_h - cat_h - 8 - (len(fn_lines) * lh(s_fn) + 6 if fn_lines else 0)
    if spec.get('plot_frac') and not C.CS.ACTIVE['scale']:      # drawn for its box: the plot fills the height
        yb0 = min(yb0, ytop + H * spec['plot_frac'])
    # factors under a step bar need room between the bar's foot and the axis; if there is not enough, or the factors
    # belong to the end column, they go in a reserved row under the category labels
    below = set()
    lv_ = start['value']
    for i, st_ in enumerate(steps, 1):
        lo_ = min(lv_, lv_ + st_['value'])
        lv_ += st_['value']
        if i in fac_h:
            room = lo_ / ticks[-1] * (yb0 - ytop)
            if room < fac_h[i] + 24:
                below.add(i)
    if end.get('factors'):
        below.add(n - 1)
    row_h = max([fac_h[i] for i in below] + [0])
    yb = yb0 - (row_h + 6 if row_h and row_h > det_h else 0)
    if fn_lines:
        TL(job, fn_lines, 0, H - 1, s_fn, align='l', valign='bottom', key='footnote')
    sc = C.Scale(0, ticks[-1], yb, ytop)
    gp = pen('808080', 0.75)
    # axes
    ln(job, [(ax, ytop), (ax, yb)], gp, 'axis')
    for t, lab in zip(ticks, tick_lab):
        ln(job, [(ax - 4, sc(t)), (ax, sc(t))], gp, 'tick')
        T(job, lab, ax - 7, sc(t), s_ax, align='r', valign='middle', key='axis')
    if spec.get('y_title'):
        T(job, spec['y_title'], 0, sc(ticks[-1]), s_t, align='l', valign='middle', key='ytitle')
    ln(job, [(ax, yb), (pr, yb)], gp, 'axis')
    for i in range(n + 1):
        ln(job, [(ax + sw * i, yb), (ax + sw * i, yb + 4)], gp, 'tick')
    bw = C.CS.bar_width(sw) if C.CS.ACTIVE['scale'] else sw * 0.63
    cxs = [ax + sw * (i + 0.5) for i in range(n)]
    tops = []
    # start bar
    def bar(i, v0, v1):
        y_a, y_b = sc(max(v0, v1)), sc(min(v0, v1))
        box(job, (cxs[i] - bw / 2, y_a, bw, y_b - y_a), green, pen(gline, 0.6), 'bar')
        return y_a, y_b
    ya, _ = bar(0, 0, start['value'])
    T(job, fmt(start['value'], f), cxs[0], ya - 4, s, align='c', valign='baseline', key='val')
    tops.append(ya - 4 - (11 if C.CS.ACTIVE['scale'] else 9) * 0.74)
    lvl = start['value']
    for i, st_ in enumerate(steps, 1):
        nl = lvl + st_['value']
        ya, yb_ = bar(i, lvl, nl)
        ln(job, [(cxs[i - 1] + bw / 2, sc(lvl)), (cxs[i] - bw / 2, sc(lvl))], pen('9A9A9A', 0.75, 'dot'), 'conn')
        T(job, fmt(abs(st_['value']), f), cxs[i], ya - 4, s, align='c', valign='baseline', key='val')
        tops.append(ya - 4 - (11 if C.CS.ACTIVE['scale'] else 9) * 0.74)
        fac = st_.get('factors')
        if fac and side:
            # factors that do not make up the step (they do not multiply or add to it) go in a side note, never
            # under the bar, so no reader takes them for its parts
            nx = pr + 26
            ny = sc(lvl)
            if spec.get('factor_note'):
                T(job, spec['factor_note'], nx, ny, sty(job, 12, bold=True), align='l', valign='top', key='snote')
                ny += lh(sty(job, 12, bold=True)) + 6
            svn = sty(job, 12, bold=True, italic=True, color=badge_c)
            sln = sty(job, 11)
            for fc in fac:
                T(job, fmt(fc['value']), nx, ny, svn, align='l', valign='top', key='fval')
                ny += lh(svn)
                lab_ = fc['label']                  # a bracketed part starts its own line, never split
                parts_ = [lab_[:lab_.index(' (')], lab_[lab_.index(' (') + 1:]] if ' (' in lab_ else [lab_]
                ls = [l for q in parts_ for l in W(job, q, side_w - 30, sln)]
                TL(job, ls, nx, ny, sln, align='l', valign='top', key='flab')
                ny += len(ls) * lh(sln) + 10
            ln(job, [(pr + 14, sc(lvl)), (pr + 14, ny - 10)], pen('BFBFBF', 1.0), 'rule')
        elif fac and i not in below:
            ft = yb_ + 6
            fh = max((yb - yb_) * 0.2, 10) if (yb - yb_) * 0.2 < fac_h[i] else (yb - yb_) * 0.2
            fh = min(fh, max(8, (yb - yb_) - fac_h[i] - 12))
            tipx = cxs[i] + bw * 0.03
            L, R = cxs[i] - bw / 2 + bw * 0.04, cxs[i] + bw / 2 + bw * 0.04
            # one funnel, one gradient: a thin green lip at the top fading to white, then to grey at the tip
            fsh = poly(job, [(L, ft), (R, ft), (tipx, ft + fh)], 'D0D0D0', None, 'funnel')
            grad(fsh, [(0, '6F9C8C'), (0.12, 'A9C4BA'), (0.38, 'F7F8F8'), (0.55, 'E2E2E2'), (1, 'ABABAB')], 90)
            _factors(job, spec, fac, fac_lines[i], tipx, ft + fh + 6 + lh(sv_) * 0.8, bw, sw, badge_c)
        lvl = nl
        lvl = nl
    ie = n - 1
    ya, _ = bar(ie, 0, endv)
    ln(job, [(cxs[ie - 1] + bw / 2, sc(endv)), (cxs[ie] - bw / 2, sc(endv))], pen('9A9A9A', 0.75, 'dot'), 'conn')
    T(job, fmt(endv, f), cxs[ie], ya - 4, s, align='c', valign='baseline', key='val')
    tops.append(ya - 4 - (11 if C.CS.ACTIVE['scale'] else 9) * 0.74)
    # bracket + badge
    ybr = ytop + 10
    bp = pen('808080', 1.5)
    gap_ = 8 if C.CS.ACTIVE['scale'] else 5         # the bracket keeps clear of the value labels
    d = endv - start['value']
    l1 = spec.get('badge', [fmt(d, f) if d < 0 else '+' + fmt(d, f), '(%+.0f%%)' % (100.0 * d / start['value'])])
    sbd = sty(job, 12, bold=True, color='FFFFFF')
    r = max(max(tw(t, sbd) for t in l1) / 2 + 9, 25)
    bxc = sum(cxs[1:ie]) / max(1, ie - 1) if ie > 1 else (cxs[0] + cxs[ie]) / 2
    if C.CS.ACTIVE['scale']:                      # the bracket stops at the badge instead of running under it
        ln(job, [(cxs[0], tops[0] - gap_), (cxs[0], ybr), (bxc - r - 3, ybr)], bp, 'brk')
        ln(job, [(bxc + r + 3, ybr), (cxs[ie], ybr), (cxs[ie], tops[-1] - 13)], bp, 'brk')
    else:
        ln(job, [(cxs[0], tops[0] - gap_), (cxs[0], ybr), (cxs[ie], ybr), (cxs[ie], tops[-1] - 9)], bp, 'brk')
    tip_ = 6 if C.CS.ACTIVE['scale'] else 2
    head(job, (cxs[ie], tops[-1] - tip_), (cxs[ie], ybr), '808080', 7.0, 'brk')
    C.oval(job, (bxc - r, ybr - r * 0.92, 2 * r, 2 * r * 0.92 * 2 / 2), badge_c, 'badge', pen=pen('FFFFFF', 2.0))
    TL(job, l1, bxc, ybr, sbd, align='c', valign='middle', key='badge')
    # category labels
    for i in range(n):
        TL(job, cat_lines[i], cxs[i], yb + 7, s_cat, align='c', valign='top', key='cat')
    for i in sorted(below):                    # the reserved row under the labels: a small pointer, then the factors
        fac = end['factors'] if i == n - 1 else steps[i - 1]['factors']
        ty = yb + 7 + cat_h + 3                # straight under its own label: no pointer
        _factors(job, spec, fac, fac_lines[i], cxs[i], ty + 10 + lh(sv_) * 0.8, bw, sw, badge_c)
    if note:
        u = note.get('under', 0)
        ty = yb + 7 + cat_h + 3
        tw_ = sw * 0.58
        poly(job, [(cxs[u] - tw_ / 2, ty + 8), (cxs[u] + tw_ / 2, ty + 8), (cxs[u], ty)], 'BFBFBF', None, 'tri')
        si = sty(job, 9, italic=True, color='E8735A')
        dy = ty + 11
        TL(job, det_lines, cxs[u], dy, si, align='c', valign='top', key='detail')
        dmid = dy + len(det_lines) * lh(si) / 2
        # dashed note box at left
        sn = sty(job, 9)
        bwid = ax - 8
        words = (note.get('lead', 'Note') + ': ' + note.get('text', '')).split()
        nl_ = C.wrap(' '.join(words), sn, bwid - 8)
        bh = len(nl_) * lh(sn) + 8
        by = min(max(dmid - bh / 2, yb + 7 + cat_h * 0.5), H - bh - 1 - (len(fn_lines) * lh(s_fn) + 6 if fn_lines else 0))
        outline(job, (1, by, bwid, bh), pen('000000', 0.75, 'dash'), 'note')
        lead = note.get('lead', 'Note')
        for li, line_ in enumerate(nl_):
            base = by + 4 + C.metrics(sn)[1] + li * lh(sn)
            if li == 0 and line_.startswith(lead):
                rest = line_[len(lead):]
                runs(job, [(lead, sty(job, 9, bold=True, underline=True)), (rest, sn)], 1 + bwid / 2, base, align='c', key='note')
            else:
                T(job, line_, 1 + bwid / 2, base, sn, align='c', valign='baseline', key='note')
        dl = max(tw(l, si) for l in det_lines)
        ex = cxs[u] - dl / 2 - (7 if C.CS.ACTIVE['scale'] else 4)
        if ex > bwid + 8:
            ln(job, [(bwid + 2, by + bh / 2), (ex, dmid)], pen('000000', 0.75, 'dash'), 'notearrow')
            head(job, (ex, dmid), (bwid + 2, by + bh / 2), '000000', 4, 'notearrow', open_=True, w=0.75)


EX_BRIDGE = dict(
    title='The rule frees 9,660 bed days', subtitle='Bed days', source=S,
    heading='Projected impact of the intake rule on yearly bed use (2025)', y_title='Bed days',
    start=dict(label='Total filled bed days 2025', value=117350),
    steps=[dict(label='Estimated capacity freed by the intake rule', value=-9660,
                factors=[dict(value='1,380', label='Moved on intake'), dict(value='7.0', label='Average stay', sup='1')])],
    end=dict(label='Adjusted filled bed days net of the rule'),
    note=dict(lead='Note', text='Assuming full use of beds in 2025', detail='326 open beds x 360 days per year', under=0),
    format=dict(decimals=0))


# ============================================================================================ step_compare (like 20)
def draw_step_compare(job, spec):
    """y_title, steps [{label, value}] building up, total {label}, compare {label, value}, callout {text, targets:
    [step index | 'compare']}, ring (step index circled). Build-up columns, a total, a dashed divider and a grey
    comparison column, with a callout box whose arrows point at two labels."""
    Wd, H = job.w_pt, job.h_pt
    f = spec.get('format', {'decimals': 2})
    green, greyc = spec.get('color', '5BAD84'), spec.get('compare_color', 'B3B3B3')
    s, s_cat, s_ax = sty(job, 10), sty(job, 9.5), sty(job, 9.5)
    steps, total, comp = spec['steps'], spec['total'], spec['compare']
    cats = steps + [total, comp]
    n = len(cats)
    tot = sum(x['value'] for x in steps)
    ticks = C.nice_ticks(0, max(tot, comp['value']) * 1.3, 3)
    tl = [fmt(t, {'decimals': 0}) for t in ticks]
    ax = max(tw(t, s_ax) for t in tl) + 10
    pr = Wd - 6
    sw = (pr - ax) / n
    cat_lines = [W(job, c['label'], sw * 0.92, s_cat) for c in cats]
    cat_h = max(len(c) for c in cat_lines) * lh(s_cat)
    bn_w = Wd * spec.get('banner_width', 0.62)
    bn_h = banner_height(job, spec.get('banner'), bn_w)
    yb = H - cat_h - 10 - (bn_h + 8 if bn_h else 0)
    co = spec.get('callout')
    if co and '{ratio}' in co.get('text', ''):
        # the callout's share is read off the data: the first target's value over the compared value
        t0 = co.get('targets', [0])[0]
        a_ = spec['compare']['value'] if t0 == 'compare' else spec['steps'][t0]['value']
        r_ = a_ / float(spec['compare']['value'] or 1)
        words = [(1 / 2., 'half'), (1 / 3., 'a third'), (1 / 4., 'a quarter'), (1 / 5., 'a fifth'), (1 / 6., 'a sixth'),
                 (1 / 8., 'an eighth'), (1 / 10., 'a tenth')]
        best = min(words, key=lambda q: abs(q[0] - r_))
        txt = best[1] if abs(best[0] - r_) <= best[0] * 0.08 else '%d%%' % round(100 * r_)
        co = dict(co, text=co['text'].replace('{ratio}', txt))
    s_co = sty(job, 10.5)
    co_lines = W(job, co['text'], sw * 1.02, s_co) if co else []
    co_h = len(co_lines) * lh(s_co) + 6
    ytop = max(co_h * 0.62, 30)
    sc = C.Scale(0, ticks[-1], yb, ytop)
    gp = pen('808080', 0.75)
    ln(job, [(ax, ytop), (ax, yb)], gp, 'axis')
    for t, lab in zip(ticks, tl):
        ln(job, [(ax - 4, sc(t)), (ax, sc(t))], gp, 'tick')
        T(job, lab, ax - 7, sc(t), s_ax, align='r', valign='middle', key='axis')
    if spec.get('y_title'):
        T(job, spec['y_title'], ax - 30 if ax > 30 else 0, ytop - 9, s, align='l', valign='baseline', key='ytitle')
    ln(job, [(ax, yb), (pr, yb)], gp, 'axis')
    for i in range(n + 1):
        ln(job, [(ax + sw * i, yb), (ax + sw * i, yb + 4)], gp, 'tick')
    bw = sw * 0.62
    cxs = [ax + sw * (i + 0.5) for i in range(n)]
    labs = []
    lvl = 0
    for i, stp in enumerate(steps):
        nl = lvl + stp['value']
        box(job, (cxs[i] - bw / 2, sc(nl), bw, sc(lvl) - sc(nl)), green, None, 'bar')
        if i:
            ln(job, [(cxs[i - 1] + bw / 2, sc(lvl)), (cxs[i] - bw / 2, sc(lvl))], pen('BFBFBF', 0.6, 'dot'), 'conn')
        labs.append((cxs[i], sc(nl) - 5, fmt(stp['value'], f)))
        lvl = nl
    it = len(steps)
    box(job, (cxs[it] - bw / 2, sc(tot), bw, yb - sc(tot)), green, None, 'bar')
    ln(job, [(cxs[it - 1] + bw / 2, sc(tot)), (cxs[it] - bw / 2, sc(tot))], pen('BFBFBF', 0.6, 'dot'), 'conn')
    labs.append((cxs[it], sc(tot) - 5, fmt(tot, f)))
    ic = it + 1
    box(job, (cxs[ic] - bw / 2, sc(comp['value']), bw, yb - sc(comp['value'])), greyc, None, 'bar')
    labs.append((cxs[ic], sc(comp['value']) - 5, fmt(comp['value'], f)))
    for x, y_, t in labs:
        T(job, t, x, y_, s, align='c', valign='baseline', key='val')
    for i in range(n):
        TL(job, cat_lines[i], cxs[i], yb + 6, s_cat, align='c', valign='top', key='cat')
    sepx = ax + sw * ic
    if co:
        cw = max(tw(l, s_co) for l in co_lines) + 14
        bx = sepx - cw / 2
        bx = min(bx, Wd - cw - 1)
        box(job, (bx, 1, cw, co_h), 'D9D9D9', pen('8C8C8C', 0.75), 'callout')
        TL(job, co_lines, bx + cw / 2, 1 + co_h / 2, s_co, align='c', valign='middle', key='callout')
        ln(job, [(sepx, 1 + co_h), (sepx, yb)], pen('8C8C8C', 0.9, 'dash'), 'divider')
        for tg in co.get('targets', []):
            k = ic if tg == 'compare' else int(tg)
            lx, ly, lt = labs[k]
            tip = (lx + (tw(lt, s) * 0.35 if lx < sepx else -tw(lt, s) * 0.3), ly - 13)
            st_pt = (bx + 4, 1 + co_h * 0.62) if lx < bx else (min(max(lx - 30, bx + 6), bx + cw - 6), 1 + co_h)
            if lx > sepx:
                st_pt = (sepx + 2, 1 + co_h)
            arrow(job, st_pt, tip, '8C8C8C', 1.0, 6, 'coarrow')
    else:
        ln(job, [(sepx, ytop), (sepx, yb)], pen('8C8C8C', 0.9, 'dash'), 'divider')
    if spec.get('ring') is not None:
        lx, ly, lt = labs[int(spec['ring'])]
        rw = tw(lt, s) + 16
        loop_ring(job, lx - rw / 2, lx + rw / 2, ly - 4.5, 17, 'E46C0A', 1.5, -3, 'ring')
    if spec.get('banner'):
        banner(job, spec['banner'], ax + (pr - ax) * 0.5, H - 1, bn_w)


EX_STEP = dict(
    title='Site B speeds up placement', subtitle='Average days before placement', source=S,
    y_title='Average days in the system before placement, last 12 months',
    steps=[dict(label='Average days at site A before the hold ends', value=3.62),
           dict(label='Average days at site A from hold end to transfer', value=4.31),
           dict(label='Average days at site B before placement', value=2.87)],
    total=dict(label='Average days for units sent to site B and placed'),
    compare=dict(label='Average days at site A and not sent to site B', value=10.74),
    callout=dict(text='Units spend about 65% less time at site B than at site A', targets=[2, 'compare']),
    ring=2, format=dict(decimals=2),
    banner='Could moving units to site B sooner cut the length of stay and so raise site capacity?')


# ============================================================================================ pnl_bridge (like 32, 33)
def _even(lines):
    """a wrapped label whose last line is one lone word takes the word before it down too (no orphan line)."""
    lines = list(lines)
    if len(lines) >= 2 and len(lines[-1].split()) == 1 and len(lines[-2].split()) >= 2:
        a = lines[-2].split()
        lines[-2], lines[-1] = ' '.join(a[:-1]), a[-1] + ' ' + lines[-1]
    return lines


def draw_pnl_bridge(job, spec):
    """legend [4 names], cost {name, segments [values, legend order, top first]}, steps [{name, value, extra?}],
    surplus {name, value}, rows: [{label, texts: [per column]}], chart_label. A P&L bridge on a zero line: a stacked cost
    column above it, funding steps hanging below it (with dashed boxes for the extra above), a split surplus column,
    bold column names and rows of notes under each column."""
    Wd, H = job.w_pt, job.h_pt
    f = spec.get('format', {'prefix': '$', 'decimals': 0})
    blues = spec.get('blues', ['00338F', '0A57E0', '2E7DFF', 'A9C7FF'])
    teal = spec.get('teal', '0B756C')
    band = spec.get('band_color', '2E7DFF')
    s = sty(job, 9.5)
    s_tag = sty(job, 9, color='FFFFFF')
    s_name = sty(job, 9.5, bold=True)
    s_desc = sty(job, 8.5, color='595959')
    s_leg = sty(job, 9.5)
    s_row = sty(job, 10.5, color='FFFFFF')
    rows = spec.get('rows', [])
    # the cost parts are one set of series and the funding steps another: each keeps its own brand shade
    C.CS.declare(list(blues[:len(spec['cost']['segments'])]) + [teal], 'series', key=len(spec['cost']['segments'][:4]))

    lw = spec.get('label_width', Wd * 0.165)
    icons = spec.get('icons')
    tile = spec.get('tile', 34) if icons else 0
    cost, steps, sur = spec['cost'], spec['steps'], spec['surplus']
    # the surplus is worked out from the bridge: the solid part is what the steps bring less the costs, the dashed
    # part is what their extras add (the spec's own surplus figure is not used)
    sur = dict(sur, value=sum(st_['value'] for st_ in steps) - sum(cost['segments']))   # below zero: a deficit
    sur['extra'] = sum(st_['value'] + st_.get('extra', 0) for st_ in steps) - sum(cost['segments']) - sur['value']
    if sur['value'] < 0 and str(sur.get('name', '')).strip().lower() == 'surplus':
        sur['name'] = 'Deficit'                      # the column says what it shows
    ncol = len(steps) + 2
    x0 = lw + (tile / 2 + 10 if icons else 8)
    cw = (Wd - x0) / ncol
    bw = cw * 0.62
    cxs = [x0 + cw * (i + 0.5) for i in range(ncol)]
    # legend top right, 2 columns
    leg = spec.get('legend', [])
    half = (len(leg) + 1) // 2
    colw = [max([tw(l, s_leg) for l in leg[c * half:(c + 1) * half]] or [0]) + 20 for c in range(2)]
    lx = Wd - sum(colw) - 4
    for k, name in enumerate(leg):
        c, r = divmod(k, half)
        xx = lx + sum(colw[:c])
        yy = 2 + r * 15
        box(job, (xx, yy, 10, 10), blues[k % len(blues)], None, 'legend')
        T(job, name, xx + 14, yy + 5, s_leg, align='l', valign='middle', key='legend')
    leg_h = half * 15 + 6
    # value range
    C_ = sum(cost['segments'])
    lvl, lo, hi = C_, 0.0, C_
    for st_ in steps:
        lvl -= st_['value'] + st_.get('extra', 0)
        lo = min(lo, lvl)
    F = lvl
    lo = min(lo, F, -sur['value'])
    hi = max(hi, -sur['value'])
    # vertical budget: chart, names, rows
    name_lines = [_even(W(job, c['name'], cw * 0.92, s_name)) for c in [cost] + steps + [sur]]
    name_h = max(len(x) for x in name_lines) * lh(s_name)
    row_h = []
    for r in rows:
        mx = 1
        for t in r.get('texts', []):
            if t:
                mx = max(mx, len(W(job, t, cw * 0.95, s_desc)))
        row_h.append(mx * lh(s_desc))
    rows_total = sum(row_h) + 14 * len(rows)
    ytop = leg_h + 16
    avail = H - ytop - name_h - rows_total - 26
    chart_h = min(avail, H * spec.get('chart_frac', 0.34))
    spare = avail - chart_h                  # squat bridge: the rest of the height goes into the gaps between rows
    row_gap = 14 + spare / (len(rows) + 2.0) if rows else 14
    name_gap = 18 + spare / (len(rows) + 2.0) * 0.6
    k = chart_h / (hi - lo)
    y0 = ytop + hi * k
    Y = lambda v: y0 - v * k
    ybot = Y(lo)
    # left band with row labels
    if spec.get('band', True):
        if spec.get('bleed'):                # the band runs to the slide's left and bottom edges, the source moves right
            L_, T_, R_, B_ = page_bounds(job)
            box(job, (L_, 0, lw - L_, B_), band, None, 'band')
            source_front(job, x=lw + 10, w=Wd - lw - 12)
        else:
            box(job, (0, 0, lw, H), band, None, 'band')
    labels = [spec.get('chart_label', '')] + [r.get('label', '') for r in rows]
    # the zero line runs between the columns and across any column that does not meet it (a column standing on or
    # hanging from zero draws that edge itself), so no column's words sit on it
    spans = [(Y(C_), y0)]
    lv_ = C_
    for st_ in steps:
        spans.append((Y(lv_), Y(lv_ - st_['value'] - st_.get('extra', 0))))
        lv_ -= st_['value'] + st_.get('extra', 0)
    spans.append((y0, max(Y(-sur['value']), Y(lv_))))
    xa = cxs[0] - bw / 2
    for i, (ya_, yb2) in enumerate(spans):
        meets = min(ya_, yb2) - 2.5 * lh(s) <= y0 <= max(ya_, yb2) + 1    # the column, or the labels over it
        if meets:
            if cxs[i] - bw / 2 > xa + 0.5:
                ln(job, [(xa, y0), (cxs[i] - bw / 2, y0)], pen('A6A6A6', 0.9), 'zero')
            xa = cxs[i] + bw / 2
    if Wd > xa + 0.5:
        ln(job, [(xa, y0), (Wd, y0)], pen('A6A6A6', 0.9), 'zero')
    # cost column
    segs = cost['segments']
    top = Y(C_)
    yy = top
    tag_side = 0
    small_out = []
    for si, v in enumerate(segs):
        h = v * k
        col = blues[si % len(blues)]
        box(job, (cxs[0] - bw / 2, yy, bw, h), col, None, 'cost')
        lab = fmt(v, f)
        ww = tw(lab, s_tag) + 5
        if h >= 12.5:
            T(job, lab, cxs[0], yy + h / 2, sty(job, 9, color=C.text_color(col)), align='c', valign='middle', key='seg')
        else:                                         # too thin to hold its value: the tag goes out to the left
            small_out.append((yy + h / 2, lab))
        yy += h
    last_y = -1e9
    for (cy, lab) in small_out:                       # small segments: tags at the left, clear of the links at the right
        cy = max(cy, last_y + lh(s))
        last_y = cy
        ln(job, [(cxs[0] - bw / 2 + 2, cy), (cxs[0] - bw / 2 - 6, cy)], pen('000000', 0.6), 'lead')
        T(job, lab, cxs[0] - bw / 2 - 8, cy, s, align='r', valign='middle', key='seg')
    T(job, fmt(C_, f), cxs[0], top - 4, s, align='c', valign='baseline', key='tot')
    dp = pen('7F7F7F', 1.4, 'dash')
    cp = pen('7F7F7F', 0.6, 'dash')
    lvl = C_
    ln(job, [(cxs[0] + bw / 2, Y(C_)), (cxs[1] - bw / 2, Y(C_))], cp, 'conn')
    for i, st_ in enumerate(steps, 1):
        v, ex = st_['value'], st_.get('extra', 0)
        if i > 1:
            ln(job, [(cxs[i - 1] + bw / 2, Y(lvl)), (cxs[i] - bw / 2, Y(lvl))], cp, 'conn')
        ytop_ = Y(lvl)
        ya, yb_ = Y(lvl - ex), Y(lvl - ex - v)
        t_y = ytop_
        if ex:
            outline(job, (cxs[i] - bw / 2, ytop_, bw, ya - ytop_), dp, 'extra')
            if ya - ytop_ >= 11:
                T(job, fmt(ex, f), cxs[i], (ytop_ + ya) / 2, s, align='c', valign='middle', key='extra')
            else:
                # a thin extra box: its tag sits on the box's top edge, centred; the step's total goes above it
                ey = min(ytop_, y0 - 1 if abs(ytop_ - y0) < lh(s) else ytop_) - 2 - lh(s) / 2   # above the zero line too
                T(job, fmt(ex, f), cxs[i], ey, s, align='c', valign='middle', key='extra')
                t_y = ey - lh(s) / 2 - 1
        box(job, (cxs[i] - bw / 2, ya, bw, max(yb_ - ya, 1.6)), teal, None, 'step')
        lab = fmt(v, f)
        if yb_ - ya >= 12.5:
            T(job, lab, cxs[i], (ya + yb_) / 2, s_tag, align='c', valign='middle', key='val')
        else:
            ww = tw(lab, s_tag) + 8
            # a thin step: its value on a plate of the step's colour just under it, clear of the links and the box
            ty_ = max(ya, yb_) + 3
            box(job, (cxs[i] - ww / 2, ty_, ww, 14), teal, None, 'tag')
            T(job, lab, cxs[i], ty_ + 7, s_tag, align='c', valign='middle', key='val')
        T(job, fmt(v + ex, f), cxs[i], t_y - 4, s, align='c', valign='baseline', key='tot')
        lvl -= v + ex
    # surplus
    j = ncol - 1
    sv = sur['value']
    ya, yb_ = Y(0), Y(-sv)
    lab_sv = fmt(sv, f) if sv >= 0 else '-' + fmt(-sv, f)
    top_, h_ = min(ya, yb_), abs(yb_ - ya)
    # a surplus hangs below the zero line in the steps' colour; a deficit (the steps alone do not cover the costs)
    # stands above it in grey, and the extras' dashed box runs from its end to the final level
    box(job, (cxs[j] - bw / 2, top_, bw, max(h_, 1.6)), teal if sv >= 0 else '8C8C8C', None, 'surplus')
    if h_ >= 12.5:
        T(job, lab_sv, cxs[j], top_ + h_ / 2, s_tag, align='c', valign='middle', key='val')
    elif sv >= 0:                                     # a thin surplus: its value over the bar, above the zero line
        T(job, lab_sv, cxs[j], ya - 4, s, align='c', valign='baseline', key='val')
    else:
        T(job, lab_sv, cxs[j], top_ - 4, s, align='c', valign='baseline', key='val')
    if abs(F + sv) > 1e-9:
        yf = Y(F)
        e0, e1 = sorted((yb_, yf))
        outline(job, (cxs[j] - bw / 2, e0 + 2, bw, e1 - e0 - 2), dp, 'extra')
        T(job, fmt(abs(-F - sv), f), cxs[j], (e0 + e1) / 2 + 1, s, align='c', valign='middle', key='extra')
    ln(job, [(cxs[j - 1] + bw / 2, Y(F)), (cxs[j] - bw / 2, Y(F))], cp, 'conn')
    # names and rows
    yn = ybot + name_gap
    for i, nl_ in enumerate(name_lines):
        TL(job, nl_, cxs[i], yn, s_name, align='c', valign='top', key='name')
    ry = yn + name_h + row_gap
    row_ys = []
    for r, rh in zip(rows, row_h):
        row_ys.append(ry + rh / 2)
        for i, t in enumerate(r.get('texts', [])[:ncol]):
            if t:
                TL(job, W(job, t, cw * 0.95, s_desc), cxs[i], ry, s_desc, align='c', valign='top', key='desc')
        ry += rh + row_gap
    ys = [min(max(y0, ytop + 14), ybot - 14)] + row_ys
    for li, (lab, yc) in enumerate(zip(labels, ys)):
        if lab:
            TL(job, W(job, lab, lw - 14 - tile / 2 - (8 if spec.get('bleed') else 0), s_row), 0 if spec.get('bleed') else 8, yc, s_row if spec.get('band', True) else s_row.but(color=band),
               align='l', valign='middle', key='rowlab')
        if icons and li < len(icons) and icons[li]:
            icon_tile(job, lw, yc, tile, icons[li], band, 'tile')


EX_PNL = dict(
    title='Funding models can pay off', subtitle='Yearly P&L, $ million', source=S,
    chart_label='P&L per year ($ million)', icons=['bars', 'network', 'blocks'],
    legend=['Yearly network capex costs', 'Yearly network opex costs', 'Yearly power opex and capex costs', 'Overhead costs'],
    cost=dict(name='Costs', segments=[22, 30, 26, 5]),
    steps=[dict(name='Network as a service (revenue)', value=68, extra=68),
           dict(name='Network as a service (cost savings)', value=7, extra=7),
           dict(name='Agency raises site funding', value=74, extra=38),
           dict(name='One-off agency grant', value=24)],
    surplus=dict(name='Surplus', value=96),
    rows=[dict(label='How the model works', texts=['', 'Local operator builds on carrier sites and users pay for use on site',
                                                   'Local operator builds on carrier sites at a lower rate than carriers',
                                                   'Agency raises its budget to fund opex and capex',
                                                   'Agency gives a one-off grant paid by licence sales', '']),
          dict(label='Input ranges', texts=['', 'Spend per head on network (%): 0.4% to 0.9%',
                                            'Discount on capex (%): 5% to 10%; on opex (%): 10% to 20%',
                                            'Rise in budget (%): 0.2% to 0.3%', '', ''])],
    format=dict(prefix='$', decimals=0))


# ============================================================================================ reduction_bridge (like 67)
def _notes_panel(job, P, Wd, H, bright, navy):
    """framed notes panel at the right: a dark bar on top, then sections, each a bright header bar, an optional bold
    lead line and bullets whose key words are bold in navy. Returns the width left for the chart."""
    pw = Wd * P.get('width', 0.315)
    px = Wd - pw
    size = P.get('size', 10.5)
    box(job, (px, 0.5, pw, 5.5), '0E4B6E', None, 'pbar')
    outline(job, (px + 1, 13, pw - 2, H - 14), pen(bright, 2.0), 'pframe')
    sh = sty(job, size + 0.5, bold=True, color='FFFFFF')
    ssub = sty(job, size, bold=True, color=navy)
    y = 13
    tx = px + 16
    tw_ = Wd - 7 - tx
    secs = P['sections']
    for si, sec in enumerate(secs):
        if si:
            y += P.get('section_gap', 6)
        box(job, (px + 1, y, pw - 2, 17), bright, None, 'phead')
        T(job, sec['header'], px + 7, y + 8.5, sh, align='l', valign='middle', key='phead')
        y += 17 + 5
        if sec.get('lead'):
            for l in W(job, sec['lead'], pw - 14, ssub):
                T(job, l, px + 7, y + lh(ssub) * 0.78, ssub, align='l', valign='baseline', key='plead')
                y += lh(ssub)
            y += 3
        for bparts in sec['bullets']:
            parts = [(t, bool(bb)) for t, bb in bparts]
            lines = rich_wrap(parts, tw_, size, job, color='000000', bold_color=navy)
            pitch = lh(sty(job, size))
            T(job, '\u2022', px + 8, y + pitch * 0.78, sty(job, size + 1, color=bright), align='l', valign='baseline',
              key='pdot')
            for runs_ in lines:
                # one text box per stretch of one style (not per word); key words keep their own key
                merged = []
                for t_, st_ in runs_:
                    if merged and (t_ == ' ' or (merged[-1][1].bold, merged[-1][1].color) == (st_.bold, st_.color)):
                        merged[-1] = (merged[-1][0] + t_, merged[-1][1])
                    else:
                        merged.append((t_, st_))
                cx_ = tx
                for t_, st_ in merged:
                    if t_.strip():
                        C.text(job, t_.rstrip(), cx_, y + pitch * 0.78, st_, align='l', valign='baseline',
                               key='pkey' if st_.bold else 'ptext')
                    cx_ += tw(t_, st_)
                y += pitch
            y += P.get('bullet_gap', 3.5)
    return px - 10


def draw_reduction_bridge(job, spec):
    """header, share_label, start {label, value}, steps [{label, value, share?, sub?}], result {label}, final {label,
    value}, note {text, step}, bracket. A framed bridge: start bar, falling steps with share bubbles above them, a result
    bar, a highlighted final bar, two thick arrows with % change ovals, a note box tied to a dark sub bar."""
    Wd, H = job.w_pt, job.h_pt
    f = spec.get('format', {'decimals': 0})
    light, bright, navy = spec.get('light', 'A8DFF5'), spec.get('bright', '00B0F0'), spec.get('navy', '0B2A5B')
    if spec.get('side_panel'):
        Wd = _notes_panel(job, spec['side_panel'], Wd, H, bright, navy)
    frame = spec.get('frame', 'C9EBF8')
    s = sty(job, 9)
    s_b = sty(job, 9, bold=True, color=navy)
    s_cat = sty(job, 9)
    # top arrow band and frame
    ln(job, [(0, 3), (Wd - 18, 3)], pen('A6E0F6', 4.5), 'band')
    poly(job, [(Wd - 20, -1.5), (Wd - 2, 3.5), (Wd - 20, 8.5)], '2DB5E8', None, 'band')
    outline(job, (1, 13, Wd - 2, H - 14), pen(frame, 2.2), 'frame')
    box(job, (1, 13, Wd - 2, 19), 'BDE8F8', None, 'header')
    T(job, spec.get('header', ''), 8, 22.5, sty(job, 9, bold=True), align='l', valign='middle', key='ptitle')
    start, steps, res, fin = spec['start'], spec['steps'], spec['result'], spec['final']
    cats = [start] + steps + [res, fin]
    n = len(cats)
    xl, xr = 8, Wd - 8
    sw = (xr - xl) / n
    bw = sw * 0.68
    lefts = [xl + sw * i + (sw - bw) / 2 for i in range(n)]
    cat_lines = [W(job, c['label'], sw * 0.95, s_b if c is fin else s_cat) for c in cats]
    cat_h = max(len(c) for c in cat_lines) * lh(s_cat)
    br_lines = W(job, spec.get('bracket', ''), sw * len(steps) * 0.8, s_b) if spec.get('bracket') else []
    yb = H - 6 - cat_h - (len(br_lines) * lh(s_b) + 16 if br_lines else 0) - 10
    ytop = 32 + 52
    vmax = start['value']
    k = (yb - ytop) / vmax
    Y = lambda v: yb - v * k
    resv = start['value'] - sum(x['value'] for x in steps)
    # share bubbles
    if spec.get('share_label'):
        TL(job, W(job, spec['share_label'], sw * 0.95, s_b), xl + 4, 32 + 22, s_b, align='l', valign='middle', key='share')
    for i, st_ in enumerate(steps, 1):
        if st_.get('share'):
            ew = min(sw * 0.62, 44)
            C.oval(job, (lefts[i] + bw / 2 - ew / 2, 32 + 13, ew, 19), 'BEE6F7', 'bubble')
            T(job, st_['share'], lefts[i] + bw / 2, 32 + 22.5, s_b, align='c', valign='middle', key='bubble')
    dpen = pen('A6A6A6', 0.6, 'dash')
    # start
    box(job, (lefts[0], Y(start['value']), bw, yb - Y(start['value'])), light, None, 'bar')
    T(job, fmt(start['value'], f), lefts[0] + bw / 2, (Y(start['value']) + yb) / 2, s, align='c', valign='middle', key='val')
    lvl = start['value']
    nb = None
    step_bots = []
    ires = len(steps) + 1
    a1x = lefts[ires] - 9
    ln(job, [(lefts[0] + bw, Y(lvl)), (a1x, Y(lvl))], dpen, 'conn')
    for i, st_ in enumerate(steps, 1):
        nl = lvl - st_['value']
        ya, yb_ = Y(lvl), Y(nl)
        box(job, (lefts[i], ya, bw, max(yb_ - ya, 2)), light, None, 'step')
        step_bots.append((lefts[i], lefts[i] + bw, max(yb_, ya + 2)))
        sub = st_.get('sub')
        if sub:
            sh = max(sub * k, lh(sty(job, 9, bold=True)) + 3)      # tall enough to hold its figure
            box(job, (lefts[i], yb_ - sh, bw, sh), navy, None, 'sub')
            T(job, fmt(sub, f), lefts[i] + bw / 2, yb_ - sh / 2, sty(job, 9, bold=True, color='FFFFFF'), align='c',
              valign='middle', key='sub')
            if yb_ - sh - ya < lh(s) + 3:              # no room over the sub block: the figure sits above the step
                T(job, fmt(st_['value'], f), lefts[i] + bw / 2, ya - 4, s, align='c', valign='baseline', key='val')
            else:
                T(job, fmt(st_['value'], f), lefts[i] + bw / 2, (ya + yb_ - sh) / 2, s, align='c', valign='middle',
                  key='val')
            nb = (i, yb_)
        else:
            if yb_ - ya < lh(s) + 3:                # a step too short for its figure: the figure sits above it
                T(job, fmt(st_['value'], f), lefts[i] + bw / 2, ya - 4, s, align='c', valign='baseline', key='val')
            else:
                T(job, fmt(st_['value'], f), lefts[i] + bw / 2, (ya + yb_) / 2, s, align='c', valign='middle', key='val')
        if i < len(steps):
            ln(job, [(lefts[i] + bw, yb_), (lefts[i + 1], yb_)], dpen, 'conn')
        else:
            ln(job, [(lefts[i] + bw, yb_), (lefts[ires], yb_)], dpen, 'conn')
        lvl = nl
    box(job, (lefts[ires], Y(resv), bw, yb - Y(resv)), light, None, 'bar')
    T(job, fmt(resv, f), lefts[ires] + bw / 2, (Y(resv) + yb) / 2, s, align='c', valign='middle', key='val')
    ifi = ires + 1
    fv = fin['value']
    box(job, (lefts[ifi], Y(fv), bw, yb - Y(fv)), bright, None, 'final')
    T(job, fmt(fv, f), lefts[ifi] + bw / 2, (Y(fv) + yb) / 2, sty(job, 10, bold=True, color='FFFFFF'), align='c',
      valign='middle', key='val')
    a2x = (lefts[ires] + bw + lefts[ifi]) / 2
    ln(job, [(a2x, Y(fv)), (lefts[ifi], Y(fv))], dpen, 'conn')
    # thick arrows with % ovals
    for axx, v0, v1 in ((a1x, start['value'], resv), (a2x, fv, resv)):
        y_a, y_b = Y(v0), Y(resv)
        pct = '%+.0f%%' % (100.0 * (resv - v0) / v0)
        ow = tw(pct, s_b) + 10
        oy = y_a + (y_b - y_a) * 0.32
        oy = min(max(oy, y_a + 12), y_b - 20)
        # the shaft stops at the oval and starts again under it: the label is never crossed
        if oy - 11 > y_a + 1:
            ln(job, [(axx, y_a), (axx, oy - 11)], pen(navy, 2.6), 'arrow')
        if y_b - 7 > oy + 11:
            ln(job, [(axx, oy + 11), (axx, y_b - 7)], pen(navy, 2.6), 'arrow')
        poly(job, [(axx - 5, y_b - 8), (axx + 5, y_b - 8), (axx, y_b)], navy, None, 'arrow')
        C.oval(job, (axx - ow / 2, oy - 8, ow, 16), 'C5EAF8', 'pct', pen=pen(navy, 0.9))
        T(job, pct, axx, oy, sty(job, 9, bold=True, color=navy), align='c', valign='middle', key='pct')
    ln(job, [(xl - 2, yb), (xr + 2, yb)], pen('000000', 2.6), 'base')
    # note box
    note = spec.get('note')
    if note and nb:
        i, ysub = nb
        sn = sty(job, 9)
        nw = sw * 1.9
        nlines = W(job, note['text'], nw - 14, sn)
        nh = len(nlines) * lh(sn) + 14
        nx = lefts[i] - sw * 0.15
        ny = max(ysub + 26, Y(start['value'] * 0.62))
        # the note keeps below every step it reaches under; if a deep step leaves no room, it narrows to its own slot
        under = lambda x0_, x1_: max([b_ for a_, c_, b_ in step_bots if a_ < x1_ and c_ > x0_] + [ysub])
        if max(ny, under(nx, nx + nw) + 10) + nh > yb - 8:
            nw = sw * 0.98
            nx = lefts[i] - (sw - bw) / 2
            nlines = W(job, note['text'], nw - 14, sn)
            nh = len(nlines) * lh(sn) + 14
        ny = max(ny, under(nx, nx + nw) + 10)
        ny = min(ny, yb - nh - 8)
        cxn = lefts[i] + bw / 2
        ln(job, [(cxn, ysub), (cxn, ny)], pen('808080', 1.4), 'lead')
        box(job, (nx, ny, nw, nh), 'FFFFFF', pen('808080', 1.4), 'note')
        TL(job, nlines, nx + 7, ny + 7, sn, align='l', valign='top', key='note')
    for i in range(n):
        TL(job, cat_lines[i], lefts[i] - 4 if i else lefts[i] - 4, yb + 7, s_b if i == ifi else s_cat, align='l',
           valign='top', key='cat')
    if br_lines:
        by = yb + 7 + cat_h + 6
        ln(job, [(lefts[1], by), (lefts[len(steps)] + bw, by)], pen(navy, 0.8), 'brk')
        TL(job, br_lines, (lefts[1] + lefts[len(steps)] + bw) / 2, by + 6, s_b, align='c', valign='top', key='brk')


EX_RED = dict(
    title='Savings could cut 2035 demand', subtitle='Power demand, TWh', source=S,
    header='Country power demand, 2035, TWh', share_label='Share of baseline',
    start=dict(label='2035 "policy off" forecast', value=428),
    steps=[dict(label='Homes', value=54, share='47%', sub=14), dict(label='Offices', value=39, share='36%'),
           dict(label='Public sector', value=9, share='41%'), dict(label='Factories', value=33, share='22%')],
    result=dict(label='2035 demand with full saving potential met'),
    final=dict(label='2035 central "policy on" case', value=371),
    note=dict(text='Potential from moving from old bulbs to LEDs, which policy is expected to capture'),
    bracket='Potential power demand cut by sector', format=dict(decimals=0),
    side_panel=dict(sections=[
        dict(header='Key insights', lead='The main levers in each sector are',
             bullets=[[('Homes:', 1), (' Better ', 0), ('insulation', 1), (', more efficient ', 0), ('appliances', 1),
                       (' and a switch ', 0), ('from old bulbs to LEDs', 1)],
                      [('Offices:', 1), (' Better ', 0), ('insulation', 1), (' and the use of ', 0), ('lighting controls', 1)],
                      [('Public sector:', 1), (' Better ', 0), ('insulation', 1), (', the use of ', 0),
                       ('lighting controls', 1), (' and ', 0), ('LEDs in street lights', 1)],
                      [('Factories:', 1), (' Process upgrades and better use of ', 0), ('motors', 1), (', ', 0),
                       ('pumps', 1), (' and ', 0), ('new boilers', 1)]]),
        dict(header='Comments',
             bullets=[[('Size of savings shows the technical potential, including potential already covered by current '
                        'policy', 0)],
                      [('Costs are direct costs and leave out taxes, grants, communication, information, deal costs, '
                        'knock-on effects on other fuels, rebound effects and indirect costs such as disruption', 0)]])]))


DRAW = {'uplift_pairs': draw_uplift_pairs, 'bridge_factors': draw_bridge_factors, 'step_compare': draw_step_compare,
        'pnl_bridge': draw_pnl_bridge, 'reduction_bridge': draw_reduction_bridge}
EXAMPLES = {'uplift_pairs': EX_UPLIFT, 'bridge_factors': EX_BRIDGE, 'step_compare': EX_STEP, 'pnl_bridge': EX_PNL,
            'reduction_bridge': EX_RED}
