"""scripts/gen/extra_kinds3.py - the 21 kinds that cover the rest of the 72 chart forms.

Charts: diverging_bar, sorted_bars_by_era, bump_chart, funnel_steps, check_table, histogram, rank_table, pyramid_table,
route_map, icon_matrix, bubble_grid, dot_timeline, nested_circles, impact_chain.
Diagrams with numbers: org_chart, journey_matrix, ecosystem, value_chain, wheel, process_numbers, journey_line.
Same rules as extra_kinds: native shapes, common primitives, chart points in the chart box."""
import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import common as C                                   # noqa: E402
from extra_kinds import (R, INK, GREY, MID, LIGHT, RULE, MAIN, MAIN_D, MAIN_L, ACCENT, st, pen, fmt, _proj, _draw_world,
                         _centroid, _bar_slots)      # noqa: E402

GREEN, GREEN_D, GREEN_L = R['mint'][3], R['mint'][4], 'D7F2E4'
RED = R['coral'][2]


def box(job, r, fill, line=None, key='box', lw=0.75):
    x, y, w, h = r
    sh = C.rect(job, r, fill, key, kind='fill')
    if line:
        C.path(job, [dict(pts=[[x, y], [x + w, y], [x + w, y + h], [x, y + h]], closed=True)], None, pen(line, lw), key,
               kind='line')
    return sh


def arrow(job, a, b, col=GREY, w=1.0, head=5.0, key='arrow', dash='solid'):
    (x0, y0), (x1, y1) = a, b
    L = math.hypot(x1 - x0, y1 - y0) or 1
    ux, uy = (x1 - x0) / L, (y1 - y0) / L
    bx, by = x1 - ux * head, y1 - uy * head
    C.line(job, [(x0, y0), (bx, by)], pen(col, w, dash), key)
    C.path(job, [dict(pts=[[x1, y1], [bx - uy * head * 0.6, by + ux * head * 0.6], [bx + uy * head * 0.6, by - ux * head * 0.6]],
                      closed=True)], col, None, key)


def wrapped(job, s, x, y, width, sty, align='c', valign='middle', key='t', maxl=4):
    lines = C.wrap(s, sty, width)[:maxl]
    return C.text_lines(job, lines, x, y, sty, align=align, valign=valign, key=key)


# ================================================================================================= diverging bar
def draw_diverging_bar(job, spec):
    """mode 'butterfly': rows [{name, left, right}], left_title, right_title; mode 'likert': rows [{name, values}]
    (shares per answer, negative answers first), answers [names], neutral (index of the neutral answer)."""
    s, sb, ss = st(job), st(job, bold=True), st(job, size=job.font().size - 1, color=GREY)
    rows = spec['rows']
    namew = max(C.text_width(r['name'], sb) for r in rows) + 10
    top = 30
    pitch = (job.h_pt - top - 4) / len(rows)
    bh = min(pitch * 0.6, 22)
    if spec.get('mode', 'butterfly') == 'butterfly':
        f = spec.get('format', {})
        mid = namew + (job.w_pt - namew) * 0.5
        half = (job.w_pt - namew) * 0.5 - 40
        lm = max(r['left'] for r in rows); rm = max(r['right'] for r in rows)
        C.text(job, spec.get('left_title', ''), mid - 6, top - 12, sb, align='r', valign='baseline', key='head')
        C.text(job, spec.get('right_title', ''), mid + 6, top - 12, sb, align='l', valign='baseline', key='head')
        for i, r in enumerate(rows):
            cy = top + pitch * (i + 0.5)
            tot = r.get('total')
            C.text(job, r['name'], namew - 6, cy, sb if tot else s, align='r', valign='middle', key='name')
            lw, rw = half * r['left'] / lm, half * r['right'] / rm
            C.rect(job, (mid - 3 - lw, cy - bh / 2, lw, bh), MAIN_D if tot else MAIN, 'left')
            C.rect(job, (mid + 3, cy - bh / 2, rw, bh), MAIN_D if tot else R['cyan'][2], 'right')
            C.text(job, fmt(r['left'], f), mid - 7 - lw, cy, s, align='r', valign='middle', key='val')
            C.text(job, fmt(r['right'], f), mid + 7 + rw, cy, s, align='l', valign='middle', key='val')
        C.line(job, [(mid, top - 6), (mid, job.h_pt)], pen(GREY, 0.75), 'axis')
        return
    ans, neu = spec['answers'], spec.get('neutral')
    pal = [R['coral'][3], R['coral'][1], 'DDDDDD', R['mint'][1], R['mint'][3]][:len(ans)] if len(ans) == 5 else \
        [R['coral'][2], 'DDDDDD', R['mint'][2]][:len(ans)]
    x0, W_ = namew, job.w_pt - namew - 6
    centre = x0 + W_ * 0.45
    C.legend(job, x0, 0, [dict(name=a, color=pal[k]) for k, a in enumerate(ans)], ss, direction='row')
    for i, r in enumerate(rows):
        cy = top + pitch * (i + 0.5)
        C.text(job, r['name'], namew - 6, cy, s, align='r', valign='middle', key='name')
        v = r['values']; tot = sum(v) or 1
        neg = sum(v[:neu]) + (v[neu] / 2 if neu is not None else 0)
        x = centre - W_ * 0.9 * neg / tot
        for k, q in enumerate(v):
            w = W_ * 0.9 * q / tot
            C.rect(job, (x, cy - bh / 2, w, bh), pal[k], 'seg')
            if w > 18:
                C.text(job, '%.0f' % q, x + w / 2, cy, s.but(color=C.text_color(pal[k])), align='c', valign='middle', key='val')
            x += w
    C.line(job, [(centre, top - 4), (centre, job.h_pt)], pen(GREY, 0.75), 'axis')


# ================================================================================================= sorted bars by era
def draw_sorted_bars_by_era(job, spec):
    """eras: [{name, period, values: [...], market?}] -> per era a sorted column of bars (positive red, negative grey)
    and a circle with the share of winners."""
    eras = spec['eras']
    s, sb, ss = st(job), st(job, bold=True), st(job, size=job.font().size - 1, color=GREY)
    n = len(eras)
    gw = job.w_pt / n
    top, bot = 40, job.h_pt - 60
    vmax = max(abs(v) for e in eras for v in e['values'])
    mid = top + (bot - top) * 0.62
    sc = (bot - top) * 0.6 / vmax
    for k, e in enumerate(eras):
        x0 = gw * k
        if k:
            C.line(job, [(x0, 0), (x0, job.h_pt - 8)], pen(RULE, 0.75, 'dash'), 'era')
        C.text(job, e['name'].upper(), x0 + gw / 2, 2, sb.but(color=RED), align='c', valign='top', key='era')
        C.text(job, e.get('period', ''), x0 + gw / 2, 16, sb, align='c', valign='top', key='era')
        vals = sorted(e['values'], reverse=True)
        bw = (bot - top) / len(vals)
        for i, v in enumerate(vals):
            y = top + bw * i
            w = abs(v) / vmax * gw * (0.5 if v >= 0 else 0.36)
            if v >= 0:
                C.rect(job, (x0 + gw * 0.42, y, w, bw * 0.8), RED, 'bar')
            else:
                C.rect(job, (x0 + gw * 0.42 - w, y, w, bw * 0.8), MID, 'bar')
        C.line(job, [(x0 + gw * 0.42, top), (x0 + gw * 0.42, bot)], pen(GREY, 0.5), 'axis')
        win = 100.0 * sum(1 for v in e['values'] if v > 0) / len(e['values'])
        r = 24
        cx, cy = x0 + gw / 2, job.h_pt - 30
        C.oval(job, (cx - r, cy - r, 2 * r, 2 * r), RED, 'win', pen=pen('FFFFFF', 1.5))
        C.text(job, '%.0f%%' % win, cx, cy, st(job, size=13, bold=True, color='FFFFFF'), align='c', valign='middle', key='win')
        if e.get('market') is not None:
            C.oval(job, (cx + r - 6, cy + 2, 22, 22), '333333', 'mkt')
            C.text(job, '%+.0f%%' % e['market'], cx + r + 5, cy + 13, st(job, size=7, bold=True, color='FFFFFF'), align='c',
                   valign='middle', key='mkt')
    C.text(job, spec.get('circle_label', '% winners'), 2, job.h_pt - 58, ss.but(color=RED, bold=True), align='l',
           valign='baseline', key='lab')


# ================================================================================================= bump chart
def draw_bump_chart(job, spec):
    """periods: [names], items: [{name, ranks: [rank per period]}] -> rank lines with dots, names at both ends."""
    P_, items = spec['periods'], spec['items']
    s, sb, ss = st(job, size=9), st(job, size=9, bold=True), st(job, size=8, color=GREY)
    n = max(r for it in items for r in it['ranks'] if r)
    lw = max(C.text_width(it['name'], s) for it in items) + 12
    x0, x1 = lw, job.w_pt - lw
    top, bot = 24, job.h_pt - 8
    sx = C.Scale(0, len(P_) - 1, x0, x1)
    sy = C.Scale(1, n, top, bot)
    for i, p in enumerate(P_):
        C.text(job, p, sx(i), 4, sb, align='c', valign='top', key='period')
        C.line(job, [(sx(i), top - 6), (sx(i), bot + 4)], pen(LIGHT, 0.5), 'grid')
    hi = set(spec.get('lit', []))
    cols = [R['slate'][1], R['cyan'][2], R['lime'][2], R['orange'][1], R['coral'][2], R['mint'][3], R['slate'][3], GREY]
    for k, it in enumerate(items):
        col = ACCENT if it['name'] in hi else (cols[k % len(cols)] if not hi else 'BDBBBB')
        pts = [(sx(i), sy(r)) for i, r in enumerate(it['ranks']) if r]
        C.line(job, pts, pen(col, 2.25 if it['name'] in hi else 1.5), 'line')
        for (x, y), r in zip(pts, [r for r in it['ranks'] if r]):
            C.oval(job, (x - 7, y - 7, 14, 14), col, 'dot')
            C.text(job, str(r), x, y, st(job, size=7, bold=True, color='FFFFFF'), align='c', valign='middle', key='rank')
        if it['ranks'][0]:
            C.text(job, it['name'], x0 - 12, sy(it['ranks'][0]), s, align='r', valign='middle', key='name')
        if it['ranks'][-1]:
            C.text(job, it['name'], x1 + 12, sy(it['ranks'][-1]), sb if it['name'] in hi else s, align='l', valign='middle',
                   key='name')


# ================================================================================================= funnel steps
def draw_funnel_steps(job, spec):
    """groups: [{name, steps: [{label, value}]}] (values in %), small multiples of stepped bars with the step-to-step
    ratio on an arrow."""
    G = spec['groups']
    s, sb, ss = st(job, size=9), st(job, size=9, bold=True), st(job, size=8, color=GREY)
    gw = job.w_pt / len(G)
    top, bot = 26, job.h_pt - 44
    for k, g in enumerate(G):
        x0 = gw * k + 10
        C.text(job, g['name'], x0, 4, sb, align='l', valign='top', key='group')
        n = len(g['steps'])
        xs, bw = _bar_slots(x0, gw - 20, n, 0.3)
        sc = C.Scale(0, 100, bot, top)
        for i, stp in enumerate(g['steps']):
            v = stp['value']
            C.rect(job, (xs[i], sc(100), bw, sc(v) - sc(100)), 'E3E5EA', 'rest', kind='fill')
            C.rect(job, (xs[i], sc(v), bw, bot - sc(v)), GREEN if i == 0 else R['mint'][2 if i == 1 else 1], 'bar')
            C.text(job, '%.0f%%' % v, xs[i] + bw / 2, (sc(v) + bot) / 2, sb.but(color='FFFFFF'), align='c', valign='middle',
                   key='val')
            wrapped(job, stp['label'], xs[i] + bw / 2, bot + 4, bw + 14, ss, valign='top', key='lab', maxl=3)
            if i:
                ratio = 100.0 * v / g['steps'][i - 1]['value']
                ax0, ax1 = xs[i - 1] + bw * 0.7, xs[i] + bw * 0.3
                ay = sc(g['steps'][i - 1]['value']) - 8
                C.line(job, [(ax0, ay), (ax1, ay), (ax1, sc(v) - 3)], pen(GREY, 0.75), 'step')
                C.text(job, '%.0f%%' % ratio, (ax0 + ax1) / 2, ay - 3, ss.but(color=INK), align='c', valign='baseline', key='ratio')
        C.line(job, [(x0, bot), (x0 + gw - 20, bot)], pen(GREY, 0.75), 'base')


# ================================================================================================= check table
def draw_check_table(job, spec):
    """rows, cols, checks: [[0/1 per col]], row_header, title_band (text over the columns), footer (band text)."""
    rows, cols, Ch = spec['rows'], spec['cols'], spec['checks']
    s, sb = st(job, size=9), st(job, size=9, bold=True)
    rw = 120
    top = 50 if spec.get('title_band') else 34
    cw = (job.w_pt - rw - 4) / len(cols)
    foot = 30 if spec.get('footer') else 0
    rh = (job.h_pt - top - foot - 6) / len(rows)
    if spec.get('title_band'):
        box(job, (rw + 2, 0, cw * len(cols), 16), 'E6E6E6', key='band')
        C.text(job, spec['title_band'], rw + 2 + cw * len(cols) / 2, 8, sb, align='c', valign='middle', key='band')
    box(job, (0, top - 32, rw - 4, 30), MID, key='head')
    C.text(job, spec.get('row_header', ''), (rw - 4) / 2, top - 17, sb.but(color='FFFFFF'), align='c', valign='middle', key='head')
    for j, c in enumerate(cols):
        wrapped(job, c, rw + cw * (j + 0.5), top - 17, cw - 6, sb, key='col', maxl=3)
    for i, r in enumerate(rows):
        y = top + rh * i
        box(job, (0, y + 1, rw - 4, rh - 2), GREEN_D, key='row')
        wrapped(job, r, 6, y + rh / 2, rw - 14, sb.but(color='FFFFFF'), align='l', key='row', maxl=2)
        C.line(job, [(rw, y + rh), (job.w_pt, y + rh)], pen(LIGHT, 0.5), 'rule')
        for j, v in enumerate(Ch[i]):
            if v:
                cx, cy = rw + cw * (j + 0.5), y + rh / 2
                C.line(job, [(cx - 6, cy), (cx - 2, cy + 5), (cx + 7, cy - 6)], pen(GREEN, 2.5), 'tick')
    if foot:
        box(job, (rw + 2, job.h_pt - foot, cw * len(cols), foot - 4), GREEN_D, key='foot')
        C.text(job, spec['footer'], rw + 2 + cw * len(cols) / 2, job.h_pt - foot / 2 - 2, sb.but(color='FFFFFF', size=11),
               align='c', valign='middle', key='foot')


# ================================================================================================= histogram
def draw_histogram(job, spec):
    """bins: [labels], counts: [...], cumulative: true, marker: {bin, text}. Bars plus a cumulative % line."""
    B, V = spec['bins'], spec['counts']
    s, ss = st(job, size=9), st(job, size=8, color=GREY)
    tot = sum(V) or 1
    ticks = C.nice_ticks(0, max(V) * 1.1, 5)
    plot = C.plot_area(job, [fmt(t, {'decimals': 0}) for t in ticks], s, bottom_rows=1, right_pt=34)
    x, y, w, h = plot
    y += 10; h -= 14
    sy = C.Scale(0, ticks[-1], y + h, y)
    C.value_axis(job, (x, y, w, h), sy, [(t, fmt(t, {'decimals': 0})) for t in ticks], ss)
    xs, bw = _bar_slots(x, w, len(V), 0.18)
    for i, v in enumerate(V):
        C.rect(job, (xs[i], sy(v), bw, sy(0) - sy(v)), MAIN, 'bar')
        if len(B) <= 20 or i % 2 == 0:
            C.text(job, str(B[i]), xs[i] + bw / 2, y + h + C.CAT_TOP_GAP, ss, align='c', valign='top', key='bin')
    C.line(job, [(x, y + h), (x + w, y + h)], pen(GREY, 0.75), 'base')
    if spec.get('cumulative', True):
        sc2 = C.Scale(0, 100, y + h, y)
        cum, pts = 0, []
        for i, v in enumerate(V):
            cum += v
            pts.append((xs[i] + bw / 2, sc2(100.0 * cum / tot)))
        C.line(job, pts, pen(INK, 1.25, 'dash'), 'cum')
        for t in (0, 20, 40, 60, 80, 100):
            C.text(job, '%d%%' % t, x + w + 4, sc2(t), ss, align='l', valign='middle', key='axis2')
    m = spec.get('marker')
    if m:
        i = m['bin']
        mx = xs[i] + bw / 2
        C.line(job, [(mx, y + 4), (mx, y + h)], pen(GREY, 0.75, 'dash'), 'mark')
        lines = C.wrap(m['text'], ss.but(color=INK), 110)
        bwd, bht = C.block_size(lines, ss)
        box(job, (mx + 6, y + 8, bwd + 10, bht + 6), 'EEEEEE', key='note')
        C.text_lines(job, lines, mx + 11, y + 11, ss.but(color=INK), align='l', valign='top', key='note')


# ================================================================================================= rank table
def draw_rank_table(job, spec):
    """periods: [names], table: [[name per period] per rank], groups: {name: group}, colors: {group: hex}, new: [[rank, period]]."""
    P_, T = spec['periods'], spec['table']
    s, sb, ss = st(job, size=9), st(job, size=9, bold=True), st(job, size=8, color=GREY)
    grp, colors = spec.get('groups', {}), spec.get('colors', {})
    pal = [R['slate'][3], 'F4F1B5', 'D6DBF5', 'BDEFE4', 'F5D6D6']
    gl = sorted(set(grp.values()))
    cmap = {g: colors.get(g, pal[k % len(pal)]) for k, g in enumerate(gl)}
    new = {tuple(x) for x in spec.get('new', [])}
    rw = 26
    extra = 1 if spec.get('future') else 0
    cw = (job.w_pt - rw) / (len(P_) + extra)
    top = 20
    rh = (job.h_pt - top - 26) / len(T)
    for j, p in enumerate(P_ + ([spec['future']] if extra else [])):
        C.text(job, p, rw + cw * (j + 0.5), 6, sb, align='c', valign='top', key='period')
    for i, row in enumerate(T):
        cy = top + rh * (i + 0.5)
        C.oval(job, (rw / 2 - 8, cy - 8, 16, 16), GREEN, 'rank')
        C.text(job, str(i + 1), rw / 2, cy, st(job, size=8, bold=True, color='FFFFFF'), align='c', valign='middle', key='rank')
        for j, name in enumerate(row):
            fill = cmap.get(grp.get(name), 'F2F2F2')
            C.rect(job, (rw + cw * j + 1, top + rh * i + 1, cw - 2, rh - 2), fill, 'cell')
            C.text(job, name, rw + cw * (j + 0.5), cy, s.but(color=C.text_color(fill)), align='c', valign='middle', key='cell')
            if (i + 1, j) in new:
                C.oval(job, (rw + cw * j + 4, cy - 6, 12, 12), 'FFFFFF', 'new', pen=pen(GREY, 0.75))
                C.text(job, '*', rw + cw * j + 10, cy + 1, st(job, size=9, bold=True), align='c', valign='middle', key='new')
    if extra:
        box(job, (rw + cw * len(P_) + 1, top, cw - 2, rh * len(T)), 'E6E6E6', key='future')
        wrapped(job, spec.get('future_note', ''), rw + cw * (len(P_) + 0.5), top + rh * len(T) / 2, cw - 12,
                st(job, size=9, italic=True, color=GREY), key='future')
    lx = rw
    for g in gl:
        C.rect(job, (lx, job.h_pt - 14, 10, 10), cmap[g], 'key', kind='fill')
        C.text(job, g, lx + 14, job.h_pt - 9, ss, align='l', valign='middle', key='key')
        lx += C.text_width(g, ss) + 32


# ================================================================================================= pyramid with table
def draw_pyramid_table(job, spec):
    """tiers: [{name, label?, cells: [...]}] top to bottom, columns: [names], groups: [[name, from, to]] (column groups),
    lit: [tier indexes]. A pyramid whose tiers line up with table rows."""
    T, cols = spec['tiers'], spec['columns']
    s, sb, ss = st(job, size=9), st(job, size=9, bold=True), st(job, size=8, color=GREY)
    pw = job.w_pt * 0.28
    top = 34
    rh = (job.h_pt - top - 4) / len(T)
    lit = set(spec.get('lit', range(len(T))))
    n = len(T)
    for i, t in enumerate(T):
        y0, y1 = top + rh * i, top + rh * (i + 1) - 2
        w0, w1 = pw * (i / n) + 6, pw * ((i + 1) / n)
        cx = pw / 2 + 40
        fill = [R['mint'][3], R['mint'][2], R['mint'][1], R['cyan'][1], R['cyan'][2], R['slate'][2], MID][i % 7] \
            if i in lit else 'AAAAAA'
        C.path(job, [dict(pts=[[cx - w0 / 2, y0], [cx + w0 / 2, y0], [cx + w1 / 2, y1], [cx - w1 / 2, y1]], closed=True)], fill,
               None, 'tier')
        if t.get('label'):
            C.text(job, t['label'], cx - w1 / 2 - 6, y1, ss.but(color=INK, bold=True), align='r', valign='middle', key='tl')
    tx = pw + 70
    nc = len(cols) + 1
    cw = (job.w_pt - tx) / nc
    for g, a, b in spec.get('groups', []):
        C.text(job, g, tx + cw * (a + 1 + (b - a + 1) / 2), 2, sb.but(color=GREEN), align='c', valign='top', key='grp')
        C.line(job, [(tx + cw * (a + 1) + 4, 16), (tx + cw * (b + 2) - 4, 16)], pen(GREEN, 0.75), 'grp')
    for j, c in enumerate(cols):
        C.text(job, c, tx + cw * (j + 1.5), top - 6, ss, align='c', valign='baseline', key='col')
    for i, t in enumerate(T):
        y0 = top + rh * i
        fill = (GREEN_D if i in lit else MID) if not t.get('total') else '1F7A4D'
        box(job, (tx, y0 + 1, cw * nc, rh - 3), fill if not t.get('plain') else 'F2F2F2', key='row')
        col = 'FFFFFF' if not t.get('plain') else INK
        C.text(job, t['name'], tx + 6, y0 + rh / 2, sb.but(color=col), align='l', valign='middle', key='name')
        for j, v in enumerate(t['cells']):
            C.text(job, str(v), tx + cw * (j + 1.5), y0 + rh / 2, s.but(color=col, bold=bool(t.get('total'))), align='c',
                   valign='middle', key='cell')


# ================================================================================================= route map
def draw_route_map(job, spec):
    """hubs: [{name, lon, lat, size?}], routes: [[from, to]] (hub names), values: {country: value} (optional shading)."""
    s, sb = st(job, size=8), st(job, size=8, bold=True)
    lons = [h['lon'] for h in spec['hubs']]; lats = [h['lat'] for h in spec['hubs']]
    dl = max(max(lons) - min(lons), (max(lats) - min(lats)) * job.w_pt / job.h_pt, 20) * 0.35
    lon0, lon1 = min(lons) - dl, max(lons) + dl
    dt = (lon1 - lon0) * job.h_pt / job.w_pt / 2
    mlat = (max(lats) + min(lats)) / 2
    P = _proj(job, (0, 0, job.w_pt, job.h_pt), lon0, lon1, mlat - dt, mlat + dt)
    fills = {}
    for k, v in (spec.get('shade') or {}).items():
        fills[k] = R['slate'][0] if v == 1 else MAIN
    _draw_world(job, P, fills, default='E3E5EA', clip=(0, 0, job.w_pt, job.h_pt))
    H = {h['name']: h for h in spec['hubs']}
    for a, b in spec.get('routes', []):
        (x0, y0), (x1, y1) = P(H[a]['lon'], H[a]['lat']), P(H[b]['lon'], H[b]['lat'])
        mx, my = (x0 + x1) / 2, (y0 + y1) / 2 - math.hypot(x1 - x0, y1 - y0) * 0.18
        pts = [((1 - t) ** 2 * x0 + 2 * (1 - t) * t * mx + t * t * x1, (1 - t) ** 2 * y0 + 2 * (1 - t) * t * my + t * t * y1)
               for t in [i / 20 for i in range(21)]]
        C.line(job, pts, pen(ACCENT, 1.25), 'route')
    for h in spec['hubs']:
        x, y = P(h['lon'], h['lat'])
        r = 4 + 3 * h.get('size', 1)
        C.oval(job, (x - r, y - r, 2 * r, 2 * r), MAIN_D, 'hub', pen=pen('FFFFFF', 1.0))
        C.text(job, h['name'], x, y - r - 6, sb, align='c', valign='baseline', key='hub')


# ================================================================================================= icon matrix
def draw_icon_matrix(job, spec):
    """rows: [names], ranks: [headers], cells: [[reason per rank] per row], colors: {reason: category},
    categories: {category: hex}. Coloured tiles naming the top reasons per row."""
    rows, cells = spec['rows'], spec['cells']
    s, sb, ss = st(job, size=9), st(job, size=9, bold=True), st(job, size=8, color=GREY)
    cat, cc = spec.get('colors', {}), spec.get('categories', {})
    rw = 60
    nr = len(cells[0])
    top = 40
    cw = (job.w_pt - rw) / nr
    rh = (job.h_pt - top) / len(rows)
    lx = rw
    for k, (c, hx) in enumerate(cc.items()):
        C.rect(job, (lx, 2, 10, 10), hx, 'key', kind='fill')
        C.text(job, c, lx + 14, 7, ss, align='l', valign='middle', key='key')
        lx += C.text_width(c, ss) + 30
    for j, h in enumerate(spec.get('ranks', [])):
        C.text(job, h, rw + cw * (j + 0.5), top - 8, sb, align='c', valign='baseline', key='rank')
    for i, r in enumerate(rows):
        cy = top + rh * (i + 0.5)
        C.text(job, r, rw - 10, cy, sb, align='r', valign='middle', key='row')
        for j, v in enumerate(cells[i]):
            fill = cc.get(cat.get(v), MAIN)
            box(job, (rw + cw * j + 6, cy - rh * 0.36, cw - 12, rh * 0.72), fill, key='tile')
            C.text(job, v, rw + cw * (j + 0.5), cy, s.but(color=C.text_color(fill)), align='c', valign='middle', key='tile')


# ================================================================================================= bubble grid
def draw_bubble_grid(job, spec):
    """rows, cols, values [[0-100]], sizes [[relative]] (optional), bar: {name, values} (a bar per row at the right),
    groups: [[name, from, to]] (row groups)."""
    rows, cols, V = spec['rows'], spec['cols'], spec['values']
    Sz = spec.get('sizes') or V
    s, sb, ss = st(job, size=8), st(job, size=8, bold=True), st(job, size=7, color=GREY)
    bar = spec.get('bar')
    gw = 18 if spec.get('groups') else 0
    rw = gw + max(C.text_width(r, s) for r in rows) + 8
    bw_ = 110 if bar else 0
    top = 30
    cw = (job.w_pt - rw - bw_) / len(cols)
    rh = (job.h_pt - top - 2) / len(rows)
    smax = max(v for r in Sz for v in r)
    pal = [R['cyan'][1], R['lime'][0], 'FFC857', R['orange'][1], R['coral'][2]]
    for j, c in enumerate(cols):
        wrapped(job, c, rw + cw * (j + 0.5), top - 4, cw - 2, sb, valign='bottom', key='col', maxl=2)
    box(job, (rw, top, cw * len(cols), rh * len(rows)), 'FFFFFF', LIGHT, key='frame')
    for i, r in enumerate(rows):
        cy = top + rh * (i + 0.5)
        C.text(job, r, rw - 4, cy, s, align='r', valign='middle', key='row')
        for j, v in enumerate(V[i]):
            rr = max(2.0, min(rh, cw) * 0.48 * math.sqrt(Sz[i][j] / smax))
            fill = pal[min(4, int(v / 100 * 4.999))]
            C.oval(job, (rw + cw * (j + 0.5) - rr, cy - rr, 2 * rr, 2 * rr), fill, 'bubble')
        if bar:
            bx = rw + cw * len(cols) + 8
            mx = max(bar['values'])
            w = (bw_ - 26) * bar['values'][i] / mx
            C.rect(job, (bx, cy - rh * 0.35, w, rh * 0.7), 'D8D2C0', 'bar')
            C.text(job, fmt(bar['values'][i], bar.get('format', {})), bx + w + 3, cy, ss.but(color=INK), align='l',
                   valign='middle', key='bar')
    if bar:
        wrapped(job, bar['name'], rw + cw * len(cols) + 8 + (bw_ - 10) / 2, top - 4, bw_ - 10, sb, valign='bottom', key='bar',
                maxl=2)
    for g, a, b in spec.get('groups', []):
        y0, y1 = top + rh * a + 2, top + rh * (b + 1) - 2
        C.rect(job, (11, y0, 3, y1 - y0), MAIN_D, 'group', kind='fill')
        C.text(job, g, 4, (y0 + y1) / 2, st(job, size=7, bold=True, color=MAIN_D), align='c', valign='middle', angle=-90,
               key='group')


# ================================================================================================= dot timeline
def draw_dot_timeline(job, spec):
    """rows: [{name, share, events: [{year, kind}]}], years: [start, end], kinds: {kind: hex}, bar_title, axis_title.
    A share bar per row, then dots on a year axis (one dot per event)."""
    rows, (y0, y1), kinds = spec['rows'], spec['years'], spec['kinds']
    s, sb, ss = st(job, size=8), st(job, size=8, bold=True), st(job, size=7, color=GREY)
    nw = max(C.text_width(r['name'], s) for r in rows) + 8
    bw = 70
    top = 34
    tx0 = nw + bw + 14
    sx = C.Scale(y0, y1, tx0 + 8, job.w_pt - 8)
    rh = (job.h_pt - top - 14) / len(rows)
    lx = tx0
    for k, hx in kinds.items():
        C.oval(job, (lx, 2, 9, 9), hx, 'key')
        C.text(job, k, lx + 12, 6.5, ss, align='l', valign='middle', key='key')
        lx += C.text_width(k, ss) + 26
    wrapped(job, spec.get('bar_title', ''), nw + bw / 2, top - 4, bw, sb, valign='bottom', key='head', maxl=2)
    box(job, (tx0, top, job.w_pt - tx0, rh * len(rows)), 'E6E6E6', key='band')
    for yr in range(y0, y1 + 1, max(1, (y1 - y0) // 4)):
        C.line(job, [(sx(yr), top), (sx(yr), top + rh * len(rows))], pen('FFFFFF', 0.75), 'grid')
        C.text(job, str(yr), sx(yr), top + rh * len(rows) + 2, ss, align='c', valign='top', key='year')
    mx = max(r['share'] for r in rows)
    for i, r in enumerate(rows):
        cy = top + rh * (i + 0.5)
        C.text(job, r['name'], nw - 4, cy, s, align='r', valign='middle', key='row')
        w = (bw - 4) * r['share'] / mx
        C.rect(job, (nw, cy - rh * 0.3, w, rh * 0.6), MAIN_D, 'bar')
        seen = {}
        for e in r['events']:
            k = seen.get(e['year'], 0); seen[e['year']] = k + 1
            ex = sx(e['year']) + 10 * k
            C.oval(job, (ex - 5, cy - 5, 10, 10), kinds[e['kind']], 'event', pen=pen('FFFFFF', 0.75))


# ================================================================================================= nested circles
def draw_nested_circles(job, spec):
    """circles: [{value, label}] largest first (values in %), bars: [{name, value}] (a ranked list at the right)."""
    Cs = spec['circles']
    s, sb, ss = st(job, size=9), st(job, size=9, bold=True), st(job, size=8, color=GREY)
    R0 = min(job.h_pt * 0.46, job.w_pt * 0.2)
    cx, cy0 = job.w_pt * 0.3, job.h_pt / 2
    fills = [R['cyan'][2], 'B6BCC8', 'E7DCA9', 'C8D3E6']
    bottom = cy0 + R0
    for k, c in enumerate(Cs):
        r = R0 * math.sqrt(c['value'] / Cs[0]['value']) if k else R0
        r = max(r, R0 * (0.36 - 0.12 * (k - 1)) if k else R0)
        C.oval(job, (cx - r, bottom - 2 * r, 2 * r, 2 * r), fills[k % 4], 'circle', pen=pen('FFFFFF', 1.5))
        C.text(job, '%.0f%%' % c['value'], cx, bottom - (2 * r if k == 0 else r) + (R0 * 0.35 if k == 0 else 0),
               st(job, size=16 if k == 0 else 13, bold=True, color='FFFFFF' if k == 0 else INK), align='c', valign='middle',
               key='val')
        ly = 40 + (job.h_pt - 80) * k / max(1, len(Cs) - 1)
        tx = cx - r * 0.7 if k == 0 else cx - r
        C.line(job, [(tx, bottom - r if k else ly), (96, ly)], pen(GREY, 0.5), 'lead')
        wrapped(job, c['label'], 2, ly, 92, ss.but(color=ACCENT if k == 0 else INK), align='l', valign='middle', key='lab',
                maxl=3)
    B = spec.get('bars', [])
    if B:
        bx = job.w_pt * 0.58
        rh = (job.h_pt - 20) / len(B)
        C.text(job, spec.get('bars_title', ''), bx, 4, sb.but(color=ACCENT), align='l', valign='top', key='bh')
        for i, b in enumerate(B):
            y = 20 + rh * i
            C.text(job, b['name'], bx, y + rh / 2, ss.but(color=INK), align='l', valign='middle', key='bar')
            x2 = job.w_pt - 80

            C.rect(job, (x2, y + rh * 0.2, 76, rh * 0.6), 'E3E3E3', 'track', kind='fill')
            C.rect(job, (x2, y + rh * 0.2, 76 * b['value'] / 100, rh * 0.6), 'D8C98E', 'bar')
            C.text(job, '%.0f%%' % b['value'], x2 - 4, y + rh / 2, st(job, size=8, bold=True), align='r',
                   valign='middle', key='bar')


# ================================================================================================= impact chain
def draw_impact_chain(job, spec):
    """panels I and II: {title, items: [{name, value}]} (sorted bars), panel III: {title, steps: [{name, value}]}
    (a waterfall to the total), logic: [text I, text II, text III] (the formula strip)."""
    p1, p2, p3 = spec['panels']
    s, sb, ss = st(job, size=8), st(job, size=8, bold=True), st(job, size=7, color=GREY)
    top, bot = 30, job.h_pt - 70
    W3 = job.w_pt / 3
    for k, p in enumerate((p1, p2, p3)):
        x0 = W3 * k + 8
        C.oval(job, (x0, 2, 14, 14), 'FFC857', 'num')
        C.text(job, 'I' * (k + 1) if k < 3 else str(k + 1), x0 + 7, 9, st(job, size=7, bold=True), align='c', valign='middle',
               key='num')
        C.text(job, p['title'], x0 + 20, 9, sb, align='l', valign='middle', key='title')
        C.line(job, [(x0, 20), (x0 + W3 - 16, 20)], pen(GREEN, 1.0), 'rule')
    for k, p in enumerate((p1, p2)):
        x0 = W3 * k + 10
        it = sorted(p['items'], key=lambda q: -q['value'])
        mx = max(q['value'] for q in it)
        xs, bw = _bar_slots(x0, W3 - 24, len(it), 0.25)
        for i, q in enumerate(it):
            h = (bot - top) * q['value'] / mx * 0.9
            C.rect(job, (xs[i], bot - h, bw, h), GREEN_L if i else GREEN, 'bar')
            C.text(job, fmt(q['value'], p.get('format', {'decimals': 0})), xs[i] + bw / 2, bot - h - 2, ss.but(color=INK),
                   align='c', valign='baseline', key='val')
            C.text(job, q['name'], xs[i] + bw / 2 + 3, bot + 6, ss.but(color=INK), align='r', valign='middle', angle=50, key='cat')
        C.line(job, [(x0, bot), (x0 + W3 - 24, bot)], pen(GREY, 0.75), 'base')
    x0 = W3 * 2 + 10
    stp = p3['steps']
    tot = sum(q['value'] for q in stp)
    xs, bw = _bar_slots(x0, W3 - 24, len(stp) + 1, 0.25)
    cum = 0
    for i, q in enumerate(stp):
        h0, h1 = (bot - top) * cum / tot * 0.9, (bot - top) * (cum + q['value']) / tot * 0.9
        C.rect(job, (xs[i], bot - h1, bw, h1 - h0), GREEN_L, 'step')
        C.text(job, fmt(q['value'], {'decimals': 0}), xs[i] + bw / 2, bot - h1 - 2, ss.but(color=INK), align='c',
               valign='baseline', key='val')
        C.text(job, q['name'], xs[i] + bw / 2 + 3, bot + 6, ss.but(color=INK), align='r', valign='middle', angle=50, key='cat')
        cum += q['value']
    h = (bot - top) * 0.9
    C.rect(job, (xs[-1], bot - h, bw, h), GREEN, 'total')
    C.text(job, fmt(tot, {'decimals': 0}), xs[-1] + bw / 2, bot - h - 2, sb, align='c', valign='baseline', key='val')
    C.line(job, [(x0, bot), (x0 + W3 - 24, bot)], pen(GREY, 0.75), 'base')
    lg = spec.get('logic')
    if lg:
        ly = job.h_pt - 18
        box(job, (0, ly - 12, 80, 24), GREEN, key='logic')
        C.text(job, 'Impact logic', 40, ly, sb.but(color='FFFFFF'), align='c', valign='middle', key='logic')
        ops = ['x', '=']
        for k, t in enumerate(lg):
            cx = 120 + (job.w_pt - 140) * k / 3 + (job.w_pt - 140) / 6
            wrapped(job, t, cx, ly, (job.w_pt - 140) / 3 - 30, sb, key='logic', maxl=2)
            if k < 2:
                C.text(job, ops[k], cx + (job.w_pt - 140) / 6, ly, st(job, size=14, bold=True, color=GREY), align='c',
                       valign='middle', key='op')


# ================================================================================================= diagrams with numbers
def draw_org_chart(job, spec):
    """nodes: [{id, name, parent?, note?, lit?}] -> a top-down tree, one level per row, children centred under parents."""
    N = spec['nodes']
    s, sb = st(job, size=8), st(job, size=8, bold=True)
    kids = {}
    for n in N:
        kids.setdefault(n.get('parent'), []).append(n)
    roots = kids.get(None, [])
    depth = {}

    def leaves(n, d):
        depth[n['id']] = d
        ch = kids.get(n['id'], [])
        return sum(leaves(c, d + 1) for c in ch) if ch else 1
    nleaf = sum(leaves(r, 0) for r in roots)
    levels = max(depth.values()) + 1
    lw = job.w_pt / nleaf
    lh = (job.h_pt - 10) / levels
    bh = min(lh * 0.62, 40)
    pos = {}

    def place(n, x0):
        ch = kids.get(n['id'], [])
        if not ch:
            pos[n['id']] = x0 + lw / 2
            return x0 + lw
        x = x0
        for c in ch:
            x = place(c, x)
        pos[n['id']] = (pos[ch[0]['id']] + pos[ch[-1]['id']]) / 2
        return x
    x = 0
    for r in roots:
        x = place(r, x)
    for n in N:
        d = depth[n['id']]
        cx, y = pos[n['id']], 4 + lh * d
        w = min(lw * max(1, len(kids.get(n['id'], [])) * 0.9 if d == 0 else 0.92), 150 if d == 0 else lw * 0.92)
        fill = ACCENT if n.get('lit') else (MAIN_D if d == 0 else (MAIN if d == 1 else MAIN_L))
        box(job, (cx - w / 2, y, w, bh), fill, key='node')
        lines = C.wrap(n['name'], sb, w - 6)[:2] + ([n['note']] if n.get('note') else [])
        C.text_lines(job, lines, cx, y + bh / 2, sb.but(color='FFFFFF'), align='c', valign='middle', key='node')
        if n.get('parent'):
            px = pos[n['parent']]
            py = 4 + lh * (d - 1) + bh
            my = (py + y) / 2
            C.line(job, [(px, py), (px, my), (cx, my), (cx, y)], pen(GREY, 0.75), 'link')


def draw_journey_matrix(job, spec):
    """stages: [names] (columns), lanes: [names] (rows), items: [{lane, from, to, text}] -> boxes spanning stages."""
    S_, L_ = spec['stages'], spec['lanes']
    s, sb, ss = st(job, size=8), st(job, size=9, bold=True), st(job, size=8)
    lw = 74
    top = 30
    cw = (job.w_pt - lw) / len(S_)
    rh = (job.h_pt - top) / len(L_)
    for j, st_ in enumerate(S_):
        C.text(job, st_, lw + cw * (j + 0.5), 10, sb.but(color=GREEN), align='c', valign='middle', key='stage')
        if j:
            C.line(job, [(lw + cw * j, top - 6), (lw + cw * j, job.h_pt)], pen(LIGHT, 0.75), 'grid')
    for i, l in enumerate(L_):
        wrapped(job, l, lw - 8, top + rh * (i + 0.5), lw - 10, ss.but(color=GREEN), align='r', key='lane', maxl=2)
    for it in spec['items']:
        i = L_.index(it['lane'])
        x0, x1 = lw + cw * it['from'] + 4, lw + cw * (it['to'] + 1) - 4
        y0 = top + rh * i + rh * 0.12
        h = rh * 0.76
        box(job, (x0, y0, x1 - x0, h), it.get('color') or GREEN, key='item')
        wrapped(job, it['text'], (x0 + x1) / 2, y0 + h / 2, x1 - x0 - 8, s.but(color='FFFFFF'), key='item', maxl=3)


def draw_ecosystem(job, spec):
    """nodes: [{id, name, note?, col, row}] on a grid (col 0..3, row 0..2), links: [{from, to, both?}]."""
    N = {n['id']: n for n in spec['nodes']}
    s, sb = st(job, size=8, color='FFFFFF'), st(job, size=9, bold=True, color='FFFFFF')
    nc = max(n['col'] for n in N.values()) + 1
    nr = max(n['row'] for n in N.values()) + 1
    cw, rh = job.w_pt / nc, job.h_pt / nr
    bw, bh = cw * 0.78, min(rh * 0.6, 60)
    ctr = {k: (cw * (n['col'] + 0.5), rh * (n['row'] + 0.5)) for k, n in N.items()}
    for l in spec.get('links', []):
        (x0, y0), (x1, y1) = ctr[l['from']], ctr[l['to']]
        dx, dy = x1 - x0, y1 - y0
        L = math.hypot(dx, dy) or 1
        tx = min(bw / 2 / abs(dx) if dx else 9e9, bh / 2 / abs(dy) if dy else 9e9) * L + 4
        a = (x0 + dx / L * tx, y0 + dy / L * tx)
        b = (x1 - dx / L * tx, y1 - dy / L * tx)
        arrow(job, a, b, GREEN, 1.75, 7, 'link')
        if l.get('both'):
            arrow(job, b, a, GREEN, 1.75, 7, 'link')
    for k, n in N.items():
        cx, cy = ctr[k]
        plain = n.get('plain')
        box(job, (cx - bw / 2, cy - bh / 2, bw, bh), 'FFFFFF' if plain else GREEN, GREY if plain else None, key='node')
        lines = [n['name'].upper()] + (C.wrap(n['note'], s, bw - 10)[:2] if n.get('note') else [])
        C.text_lines(job, lines, cx, cy, (sb if not plain else sb.but(color=INK)), align='c', valign='middle', key='node')


def draw_value_chain(job, spec):
    """stages: [{name, value, entity, text}] left to right, flows: [{from, to, text}] (arrows between stages)."""
    S_ = spec['stages']
    s, sb, ss = st(job, size=8), st(job, size=9, bold=True), st(job, size=7)
    n = len(S_)
    gap = 64
    cw = (job.w_pt - gap * (n - 1)) / n
    fills = [MID, GREEN_D, R['mint'][3]]
    for k, stg in enumerate(S_):
        x0 = (cw + gap) * k
        box(job, (x0, 0, cw, 18), fills[k % 3], key='head')
        C.text(job, stg['name'], x0 + cw / 2, 9, sb.but(color='FFFFFF'), align='c', valign='middle', key='head')
        tl = C.wrap(stg['text'], ss.but(color=INK), cw - 20)
        ph = max(150, 120 + len(tl) * C.line_pitch(ss) + 12)
        box(job, (x0, 20, cw, ph - 20), 'F2F2F2', key='panel')
        r = 22
        C.oval(job, (x0 + cw / 2 - r, 30, 2 * r, 2 * r), 'FFFFFF', 'value', pen=pen(fills[k % 3], 1.5))
        C.text(job, stg['value'], x0 + cw / 2, 30 + r, sb.but(color=fills[k % 3]), align='c', valign='middle', key='value')
        box(job, (x0 + 8, 84, cw - 16, 18), fills[k % 3], key='ent')
        C.text(job, stg['entity'], x0 + cw / 2, 93, sb.but(color='FFFFFF'), align='c', valign='middle', key='ent')
        wrapped(job, stg['text'], x0 + 10, 110, cw - 20, ss.but(color=INK), align='l', valign='top', key='text', maxl=12)
    for f in spec.get('flows', []):
        a, b = f['from'], f['to']
        y = f.get('y', 93)
        x0, x1 = (cw + gap) * a + cw - 4, (cw + gap) * b + 4
        arrow(job, (x0, y), (x1, y), GREEN_D, 2.0, 7, 'flow')
        lines = C.wrap(f['text'], ss.but(color=INK), 80)
        C.text_lines(job, lines, (x0 + x1) / 2, y + 12, ss.but(color=INK, bold=True), align='c', valign='top', key='flow')


def draw_wheel(job, spec):
    """halves: [{name, note, color, segments: [names]}] (top, bottom), callouts: [{text, segment}], centre: text."""
    H = spec['halves']
    s, sb = st(job, size=8, color='FFFFFF'), st(job, size=9, bold=True, color='FFFFFF')
    cx, cy = job.w_pt / 2, job.h_pt / 2
    Ro, Ri = job.h_pt * 0.48, job.h_pt * 0.2
    segs = []
    for k, h in enumerate(H):
        n = len(h['segments'])
        a0 = 180 if k == 0 else 0
        for i, nm in enumerate(h['segments']):
            t0, t1 = a0 + 180 * i / n, a0 + 180 * (i + 1) / n
            segs.append((nm, t0, t1, h.get('color') or (GREEN if k == 0 else R['slate'][1])))
    for nm, t0, t1, col in segs:
        out = [(cx + Ro * math.cos(math.radians(t)), cy + Ro * math.sin(math.radians(t))) for t in
               [t0 + (t1 - t0) * j / 16 for j in range(17)]]
        inn = [(cx + Ri * math.cos(math.radians(t)), cy + Ri * math.sin(math.radians(t))) for t in
               [t1 - (t1 - t0) * j / 16 for j in range(17)]]
        C.path(job, [dict(pts=[list(p) for p in out + inn], closed=True)], col, pen('FFFFFF', 2.0), 'seg')
        tm = math.radians((t0 + t1) / 2)
        rm = (Ro + Ri) / 2
        wrapped(job, nm, cx + rm * math.cos(tm), cy + rm * math.sin(tm), (Ro - Ri) * 0.95, s, key='seg', maxl=3)
    C.oval(job, (cx - Ri + 4, cy - Ri + 4, 2 * Ri - 8, 2 * Ri - 8), 'B9B9B9', 'centre')
    wrapped(job, spec.get('centre', ''), cx, cy, 2 * Ri - 16, sb, key='centre', maxl=3)
    for k, h in enumerate(H):
        x = 4 if k == 0 else job.w_pt - 150
        y = 6 if k == 0 else job.h_pt * 0.62
        box(job, (x, y, 146, 18), h.get('color') or (GREEN_D if k == 0 else MAIN_D), key='half')
        C.text(job, h['name'], x + 73, y + 9, sb, align='c', valign='middle', key='half')
        wrapped(job, h.get('note', ''), x + 2, y + 24, 140, st(job, size=8, italic=True, color=GREEN_D if k == 0 else MAIN_D),
                align='l', valign='top', key='note', maxl=4)
    cs = []
    for c in spec.get('callouts', []):
        nm, t0, t1, col = segs[c['segment']]
        tm = math.radians((t0 + t1) / 2)
        cs.append((c, tm, math.cos(tm) >= 0))
    slots = {}
    for side in (False, True):
        mine = sorted([q for q in cs if q[2] == side], key=lambda q: math.sin(q[1]))
        y0 = 80 if not side else 30
        y1 = job.h_pt * (0.5 if side else 0.98) - 40
        for k, q in enumerate(mine):
            slots[id(q[0])] = y0 + (y1 - y0) * (k / max(1, len(mine) - 1) if len(mine) > 1 else 0.5)
    for c, tm, right in cs:
        px, py = cx + Ro * math.cos(tm), cy + Ro * math.sin(tm)
        bx = job.w_pt - 130 if right else 4
        by = slots[id(c)]
        box(job, (bx, by, 126, 36), 'EEEEEE', key='call')
        wrapped(job, c['text'], bx + 63, by + 18, 118, st(job, size=8), key='call', maxl=3)
        C.line(job, [(px, py), (bx if right else bx + 126, by + 18)], pen(GREY, 0.5), 'call')


def draw_process_numbers(job, spec):
    """steps: [{name, lines: [...], number?}], band: text (a base band under all steps). Chevrons with content."""
    S_ = spec['steps']
    s, sb = st(job, size=8, color='FFFFFF'), st(job, size=9, bold=True, color='FFFFFF')
    n = len(S_)
    w = job.w_pt / n
    bandh = 24 if spec.get('band') else 0
    for k, stp in enumerate(S_):
        x0 = w * k
        tip = 12
        pts = [[x0, 0], [x0 + w - tip, 0], [x0 + w, 16], [x0 + w - tip, 32], [x0, 32]] + ([[x0 + tip, 16]] if k else [])
        C.path(job, [dict(pts=pts, closed=True)], RED if k % 2 == 0 else R['coral'][3], None, 'chev')
        if stp.get('number'):
            C.oval(job, (x0 + (14 if k else 4), 6, 20, 20), 'FFFFFF', 'num')
            C.text(job, str(stp['number']), x0 + (24 if k else 14), 16, st(job, size=9, bold=True, color=RED), align='c',
                   valign='middle', key='num')
        wrapped(job, stp['name'], x0 + w / 2 + 8, 16, w - 50, sb, key='chev', maxl=2)
        y = 40
        mx_items = max(len(q['lines']) for q in S_)
        slot = (job.h_pt - 40 - bandh - 6) / mx_items - 4
        for t in stp['lines']:
            lines = C.wrap(t, s, w - 18)
            hh = max(len(lines) * C.line_pitch(s) + 8, min(slot, 46))
            box(job, (x0 + 4, y, w - 8, hh), RED, key='item')
            C.text_lines(job, lines, x0 + w / 2, y + hh / 2, s, align='c', valign='middle', key='item')
            y += hh + 4
    if bandh:
        box(job, (0, job.h_pt - bandh, job.w_pt, bandh), RED, key='band')
        C.text(job, spec['band'], job.w_pt / 2, job.h_pt - bandh / 2, sb, align='c', valign='middle', key='band')


def draw_journey_line(job, spec):
    """stages: [names], lanes: [top name, bottom name], points: [{stage (0..n-1, may be fractional), lane: 0|1, text}].
    A curve that moves between the two lanes through the stages, with a note at each point."""
    S_, L_, P_ = spec['stages'], spec['lanes'], spec['points']
    s, sb, ss = st(job, size=8), st(job, size=9, bold=True), st(job, size=7)
    lw = 54
    top = 24
    lh = (job.h_pt - top) / 2
    cw = (job.w_pt - lw) / len(S_)
    for j, nm in enumerate(S_):
        C.text(job, nm, lw + cw * (j + 0.5), 10, sb, align='c', valign='middle', key='stage')
        if j:
            C.line(job, [(lw + cw * j, 2), (lw + cw * j, 18)], pen(LIGHT, 0.75), 'grid')
    for i, nm in enumerate(L_):
        box(job, (0, top + lh * i + 2, lw - 4, lh - 4), MAIN if i == 0 else MID, key='lane')
        C.text(job, nm.upper(), (lw - 4) / 2, top + lh * (i + 0.5), st(job, size=7, bold=True, color='FFFFFF'), align='c',
               valign='middle', angle=-90, key='lane')
        box(job, (lw, top + lh * i + 2, job.w_pt - lw, lh - 4), 'EEF2F7' if i == 0 else 'F4F4F4', key='laneband')
    pts = [(lw + cw * (p['stage'] + 0.5), top + lh * (0.35 if p['lane'] == 0 else 1.65)) for p in P_]
    curve = []
    for k in range(len(pts) - 1):
        (x0, y0), (x1, y1) = pts[k], pts[k + 1]
        for t in [i / 16 for i in range(17)]:
            e = (1 - math.cos(math.pi * t)) / 2
            curve.append((x0 + (x1 - x0) * t, y0 + (y1 - y0) * e))
    C.line(job, curve, pen(MAIN_D, 1.5), 'curve')
    for (x, y), p in zip(pts, P_):
        C.oval(job, (x - 4, y - 4, 8, 8), R['cyan'][2], 'dot', pen=pen('FFFFFF', 1.0))
        up = p['lane'] == 0
        wrapped(job, p['text'], x, y + (-8 if up else 8), cw * 0.95, ss.but(color=INK), valign='bottom' if up else 'top',
                key='note', maxl=3)


DRAW3 = {k[5:]: v for k, v in globals().items() if k.startswith('draw_')}
