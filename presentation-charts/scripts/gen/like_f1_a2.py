"""Family F1 kinds, part A2: share_braces_columns (like 17), total_breakout_column (like 44)."""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import common as C                                   # noqa: E402
import like_f1_base as B                             # noqa: E402
import like_f1_icons as IC                           # noqa: E402
from like_f1_base import T, TL, W, tw, ln, rect      # noqa: E402

INK_ = '000000'


# ================================================================================================= like 17
def draw_share_braces_columns(job, spec):
    """heading, axis_title, categories, series [{name, values}] (bottom -> top), groups [{name, from, to, cagr}] (series
    index ranges), total_cagr, since, format. Stacked columns with % of total inside, totals on top joined by dotted
    lines, group shares braced on the first column and braced with CAGR rings on the last, a CAGR header and a legend."""
    W_, H_ = job.w_pt, job.h_pt
    cats, S = spec['categories'], spec['series']
    groups = spec.get('groups', [])
    sz = 9.0
    cols = spec.get('colors', ['7A9EB1', 'AEC5D3', '5BAE7F', '8CC59A', 'C3E2C8', 'DDEFE0'])
    if C.CS.ACTIVE.get('brand') and spec.get('groups'):
        # one colour family per brace group, so each brace covers one family: the first group in shades of the
        # brand, the next in greys (dark to light within a group, bottom series darkest)
        b_ = C.CS.ACTIVE['brand']
        cols = list(cols) + ['808080'] * max(0, len(spec['series']) - len(cols))
        for gi, g in enumerate(spec['groups']):
            mem = list(range(g['from'], g['to'] + 1))
            for j, k in enumerate(mem):
                t = j / max(len(mem) - 1, 1)
                if gi % 2 == 0:
                    cols[k] = C.CS.shift_to_lum(b_['main'], 0.06 + 0.5 * t)
                else:
                    v_ = int(round(0x4A + (0xD4 - 0x4A) * t))
                    cols[k] = '%02X%02X%02X' % (v_, v_, v_)
        C.CS._fix(cols)
    n = len(cats)
    tots = [sum(s['values'][i] for s in S) for i in range(n)]
    f = spec.get('format', {'decimals': 0})
    full = C.CS.ACTIVE['scale'] and all(abs(t - 100) < 0.6 for t in tots)   # a 100% stack: axis to 100, no totals
    ticks = [0, 25, 50, 75, 100] if full else C.nice_ticks(0, max(tots) * 1.12, 5)
    # the legend wraps onto as many centred rows as its names need
    _items = list(reversed(list(enumerate(S))))
    _iw = lambda s_: 9 + 4 + tw(job, s_['name'], sz) + 14
    leg_rows = [[]]
    for k_, s_ in _items:
        if leg_rows[-1] and sum(_iw(q) for _, q in leg_rows[-1]) + _iw(s_) > W_ - 4:
            leg_rows.append([])
        leg_rows[-1].append((k_, s_))
    leg_p = B.pitch(job, sz) * 1.35
    leg_h = 22 + (len(leg_rows) - 1) * leg_p
    y_top = 52
    y_base = H_ - leg_h - 2 * B.pitch(job, sz) - 10
    sc = C.Scale(0, ticks[-1], y_base, y_top)
    axw = max(tw(job, B.fmtv(t, f), sz) for t in ticks) + 8
    x_ax = axw + 4
    right_w = 112
    if C.CS.ACTIVE['scale'] and groups:          # room on the right for the widest ringed share and CAGR label
        right_w = max(right_w, max(tw(job, '100%', sz + 3.5) + 4 + tw(job, '%s: %+.1f%%' % (g['name'], g.get('cagr', 0)),
                                                                          sz + 0.5) for g in groups) + 62)
    x1 = W_ - right_w
    if spec.get('heading'):
        T(job, spec['heading'], (x_ax + W_) / 2 - 20, 4, sz + 1.5, True, INK_, valign='top', key='head')
    dup = spec.get('axis_title') and spec['axis_title'].lower() in (spec.get('heading') or '').lower()
    if spec.get('axis_title') and not (C.CS.ACTIVE['scale'] and dup):     # never repeat the heading
        T(job, spec['axis_title'], 4, 22, sz + 1.5, False, INK_, align='l', valign='top', key='axt')
    for t in ticks:
        T(job, B.fmtv(t, f), x_ax - 6, sc(t), sz, False, INK_, align='r', key='axis')
        ln(job, [(x_ax - 3.5, sc(t)), (x_ax, sc(t))], '7F7F7F', 0.75, key='tick')
    ln(job, [(x_ax, sc(ticks[-1])), (x_ax, y_base)], '7F7F7F', 0.75, key='axis')
    ln(job, [(x_ax, y_base), (x1, y_base)], '7F7F7F', 0.75, key='base')
    xs, bw, pt = B.slots(x_ax + 6, x1 - x_ax - 6, n, 0.37)
    pt = (x1 - x_ax - 6) / n                      # the columns spread over the whole axis (one per equal slot)
    xs = [x_ax + 6 + pt * i_ + (pt - bw) / 2 for i_ in range(n)]
    segy = []
    for i in range(n):
        y = y_base
        rows = []
        for k, s in enumerate(S):
            v = s['values'][i]
            hh = y_base - sc(v)
            rect(job, (xs[i], y - hh, bw, hh), cols[k % len(cols)], line='FFFFFF', lw=0.75)
            rows.append((y - hh, hh))
            y -= hh
        segy.append(rows)
        for k, s in enumerate(S):
            yy, hh = rows[k]
            if hh >= sz * 1.5:
                share = s['values'][i] / tots[i] * 100
                lx = xs[i] + bw / 2 - (bw * 0.16 if i == 0 and groups and not C.CS.ACTIVE['scale'] else 0)
                T(job, '%.0f%%' % share, lx, yy + hh / 2, sz, False, INK_, key='val')
        if not full:
            T(job, B.fmtv(tots[i], f), xs[i] + bw / 2, sc(tots[i]) - 3, sz, False, INK_, valign='baseline', key='tot')
        TL(job, W(job, cats[i], pt - 4, sz), xs[i] + bw / 2, y_base + 6, sz, False, INK_, valign='top', key='cat')
    bounds = [g['to'] for g in groups[:-1]] if groups else []
    for i in range(n - 1):
        if not full:
            ln(job, [(xs[i] + bw, sc(tots[i])), (xs[i + 1], sc(tots[i + 1]))], 'A6A6A6', 0.5, 'dot', key='link')
        for b in bounds:
            ln(job, [(xs[i] + bw, segy[i][b][0]), (xs[i + 1], segy[i + 1][b][0])], 'A6A6A6', 0.5, 'dot', key='link')
    for g in groups:
        rows = segy[0]
        lab = [k for k in range(g['from'], g['to'] + 1) if rows[k][1] >= sz * 1.5]
        if not lab:
            continue
        ya = rows[lab[-1]][0] + rows[lab[-1]][1] / 2 - 6
        yb = rows[lab[0]][0] + rows[lab[0]][1] / 2 + 6
        bx = xs[0] + bw + (3 if C.CS.ACTIVE['scale'] else -8)     # outside the bar: a brace never sits on a column
        B.brace(job, bx, ya, yb, 'right', 7, '404040', 1.0)
        share = sum(S[k]['values'][0] for k in range(g['from'], g['to'] + 1)) / tots[0] * 100
        T(job, '%.0f%%' % share, bx + (14 if C.CS.ACTIVE['scale'] else 10), (ya + yb) / 2, sz + 2.5, False, INK_,
          align='l', key='gshare')
    hx = x1 + right_w / 2 + 4
    TL(job, ['CAGR', spec.get('since', 'since start')], hx, 20, sz + 1.5, True, INK_, valign='top', key='cagrh')
    ln(job, [(hx - 38, 50), (hx + 38, 50)], '1A7A55', 2.0, key='cagrh')
    if spec.get('total_cagr') is not None and not full:
        T(job, 'Total: %+.1f%%' % spec['total_cagr'], W_ - 4, sc(tots[-1]) - 6, sz, False, INK_, align='r', valign='baseline',
          key='tcagr')
    li = n - 1
    xr = xs[li] + bw
    for b in ([] if full else [len(S) - 1]) + ([] if C.CS.ACTIVE['scale'] else bounds):
        # drawn for the slide: the braces mark the group bounds, so no guide line runs on into the call-outs
        yb_ = segy[li][b][0]
        ln(job, [(xr + 2, yb_), (W_ - 4, yb_)], 'A6A6A6', 0.75, 'dash', key='guide')
    for g in groups:
        rows = segy[li]
        ya = rows[g['to']][0] + 2
        yb = rows[g['from']][0] + rows[g['from']][1] - 2
        bx = xr + 8
        B.brace(job, bx, ya, yb, 'right', 8, '595959', 1.0)
        share = sum(S[k]['values'][li] for k in range(g['from'], g['to'] + 1)) / tots[li] * 100
        ym = (ya + yb) / 2
        t1 = '%.0f%%' % share
        t2 = '%s: %+.1f%%' % (g['name'], g.get('cagr', 0))
        w1, w2 = tw(job, t1, sz + 3.5), tw(job, t2, sz + 0.5)
        tx = bx + (23 if C.CS.ACTIVE['scale'] else 12)
        T(job, t1, tx, ym, sz + 3.5, False, INK_, align='l', key='gshare')
        T(job, t2, tx + w1 + 4, ym + 1, sz + 0.5, False, INK_, align='l', key='gcagr')
        ew = w1 + w2 + 24
        C.oval(job, (tx - 11, ym - 15, min(ew, W_ - (tx - 11) - 1), 30), None, 'ring', pen=B.pen('22B14C', 2.0))
    for ri, row in enumerate(leg_rows):
        ly = H_ - 9 - (len(leg_rows) - 1 - ri) * leg_p
        lx = max(2, (W_ - sum(_iw(q) for _, q in row)) / 2)
        for k, s in row:
            rect(job, (lx, ly - 4.5, 9, 9), cols[k % len(cols)], key='leg')
            T(job, s['name'], lx + 13, ly, sz, False, INK_, align='l', key='leg')
            lx += _iw(s)


# ================================================================================================= like 44
def draw_total_breakout_column(job, spec):
    """total: {name, label}, rest: {name, value}, parts: [{name, value}] (bottom -> top), sum_label, breakout_label,
    breakout_name, format. A big total column, a dashed link to a breakout column: the rest hatched on top, the parts
    stacked in one ramp inside a dashed box, and the parts' share in large accent type to the right."""
    W_, H_ = job.w_pt, job.h_pt
    red = spec.get('accent', 'CC0000')
    ramp = spec.get('colors', ['2B4559', '4A6378', '7A93AB', 'A6BCD2', 'DCE3EA', 'EEF2F6'])
    sz = 10.5
    if spec.get('sum_label'):
        # the parts' share is worked out from the drawn values (parts over parts plus rest), not taken as written
        pv = sum(p_['value'] for p_ in spec['parts'])
        spec = dict(spec, sum_label='%.0f%%' % (100.0 * pv / ((pv + spec['rest']['value']) or 1)))
    hd = spec.get('heading')
    top0 = 0.0
    if hd:      # bold chart heading, a grey rule across the chart and a short accent bar under its start
        T(job, hd, 2, 8, sz + 1.5, True, INK_, align='l', key='head')
        ln(job, [(0, 22), (W_, 22)], 'BFBFBF', 0.75, key='rule')
        rect(job, (0, 21, 46, 2.4), red, key='accent')
        top0 = 30.0
    if C.CS.ACTIVE['scale']:
        return _total_breakout_scaled(job, spec, top0, red, ramp, sz)
    bw = W_ * 0.27
    colh = min(H_ - top0 - 46, bw * 1.75)
    y_top = top0 + 22 + max(0.0, (H_ - top0 - 46 - colh) * 0.3)
    y_base = y_top + colh
    xa = W_ * 0.07
    xb = xa + bw * 1.52
    tot = spec['total']
    rect(job, (xa, y_top, bw, colh), red)
    T(job, tot.get('label', ''), xa + bw / 2, y_top - 4, sz + 0.5, False, INK_, valign='baseline', key='tot')
    T(job, tot['name'], xa + bw / 2, y_base + 4, sz + 0.5, True, INK_, valign='top', key='cat')
    ln(job, [(xa + bw, y_top), (xb, y_top)], '404040', 0.5, 'dash', key='link')
    parts = spec['parts']
    rest = spec.get('rest')
    vals = [p['value'] for p in parts] + ([rest['value']] if rest else [])
    Ssum = sum(vals) or 1
    y = y_base
    rows = []
    fm = spec.get('format', {'suffix': '%'})
    for k, p in enumerate(parts):
        hh = colh * p['value'] / Ssum
        fill = ramp[k % len(ramp)]
        rect(job, (xb, y - hh, bw, hh), fill)
        rows.append((y - hh, hh))
        if k:
            ln(job, [(xb, y), (xb + bw, y)], 'FFFFFF', 0.75, key='sep')
        lab = '%s (%s)' % (p['name'], B.fmtv(p['value'], fm))
        if hh >= sz * 1.3:
            T(job, lab, xb + bw / 2, y - hh / 2, sz + 0.5, False, 'FFFFFF' if C._lum(fill) < 0.3 else INK_, key='val')
        y -= hh
    if rest:
        hh = colh * rest['value'] / Ssum
        IC.hatch_lines(job, (xb, y - hh, bw, hh), 'C8C8C8', 0.5, 6.5)
        lab = '%s (%s)' % (rest['name'], B.fmtv(rest['value'], fm))
        T(job, lab, xb + bw / 2, y - hh * 0.5, sz + 0.5, False, INK_, key='val')
    T(job, spec.get('breakout_label', tot.get('label', '')), xb + bw / 2, y_top - 4, sz + 0.5, False, INK_,
      valign='baseline', key='tot')
    T(job, spec.get('breakout_name', 'By part'), xb + bw / 2, y_base + 4, sz + 0.5, True, INK_, valign='top', key='cat')
    ytop_parts = rows[-1][0] if rows else y_base
    rect(job, (xb - 6, ytop_parts - 1.5, bw + 12, y_base - ytop_parts + 2), None, line='4A6378', lw=0.75, dash='dash')
    if spec.get('sum_label'):
        T(job, spec['sum_label'], xb + bw + 6 + (W_ * 0.06), (ytop_parts + y_base) / 2, 30, True, red, align='l', key='sum')


def _total_breakout_scaled(job, spec, top0, red, ramp, sz):
    """the form drawn for its box: two columns of capped width (chart_style), the column as tall as the box allows,
    each part's value bold inside its segment and its name beside it to the right, a bracket and the parts' share
    in large type after the names. No text sits on a segment edge."""
    W_, H_ = job.w_pt, job.h_pt
    fm = spec.get('format', {'suffix': '%'})
    parts, rest, tot = spec['parts'], spec.get('rest'), spec['total']
    bw = C.CS.bar_width(W_ * 0.36)                     # about a fifth of the width each, as on the liked page
    y_top, y_base = top0 + 26, H_ - 24
    colh = y_base - y_top
    names_w = max(tw(job, p['name'], sz + 0.5) for p in parts + ([rest] if rest else []))
    sum_w = tw(job, spec.get('sum_label', ''), 30, True) + 30 if spec.get('sum_label') else 0
    gap_ = W_ * 0.10
    group = bw + gap_ + bw + 14 + names_w + 18 + sum_w
    xa = max(0.0, (W_ - group) / 2)                       # the whole group centred in the box
    xb = xa + bw + gap_
    rect(job, (xa, y_top, bw, colh), red)
    T(job, tot.get('label', ''), xa + bw / 2, y_top - 5, sz + 0.5, True, INK_, valign='baseline', key='tot')
    T(job, tot['name'], xa + bw / 2, y_base + 5, sz + 0.5, True, INK_, valign='top', key='cat')
    ln(job, [(xa + bw, y_top), (xb, y_top)], '404040', 0.5, 'dash', key='link')
    vals = [p['value'] for p in parts] + ([rest['value']] if rest else [])
    Ssum = sum(vals) or 1
    y, rows = y_base, []
    nx = xb + bw + 14
    # one ordered ramp, dark at the base to light at the top (largest part darkest), as many steps as parts
    def _mix(c0, c1, t):
        a_, b_ = [int(c0[i:i + 2], 16) for i in (0, 2, 4)], [int(c1[i:i + 2], 16) for i in (0, 2, 4)]
        return '%02X%02X%02X' % tuple(int(round(x + (y_ - x) * t)) for x, y_ in zip(a_, b_))
    import colorsys as _cs
    h0 = _cs.rgb_to_hls(*[int(ramp[0][i:i + 2], 16) / 255.0 for i in (0, 2, 4)])[0]
    shades = ['%02X%02X%02X' % tuple(int(round(v * 255)) for v in _cs.hls_to_rgb(h0, 0.22 + 0.68 * k / max(len(parts) - 1, 1), 0.45))
              for k in range(len(parts))]               # one hue, dark to light, never so grey that it reads as a grey
    C.CS.declare(shades[::-1], 'ordinal')       # levels by size: the smallest part lightest, in any brand
    pitch_ = B.pitch(job, sz + 0.5)
    want, segs_ = [], []
    for k, p in enumerate(parts):
        hh = colh * p['value'] / Ssum
        fill = shades[k]
        rect(job, (xb, y - hh, bw, hh), fill)
        if k:
            ln(job, [(xb, y), (xb + bw, y)], 'FFFFFF', 0.75, key='sep')
        if hh >= 13:
            T(job, B.fmtv(p['value'], fm), xb + bw / 2, y - hh / 2, sz + 0.5, True,
              'FFFFFF' if C._lum(fill) < 0.3 else INK_, key='val')
        want.append(y - hh / 2)
        rows.append((y - hh, hh))
        y -= hh
    # names beside their parts, pushed apart from the base up so thin parts' names never overlap; a short
    # leader joins a moved name to its part
    got, low = [], y_base + pitch_
    for k, w_ in enumerate(want):
        g_ = min(w_, low - pitch_)
        got.append(g_)
        low = g_
    for k, p in enumerate(parts):
        if abs(got[k] - want[k]) > 1.5:
            ln(job, [(xb + bw + 1, want[k]), (nx + 4, got[k])], 'A6A6A6', 0.6, key='lead')
            T(job, p['name'], nx + 8, got[k], sz + 0.5, False, INK_, align='l', key='name')
        else:
            T(job, p['name'], nx, got[k], sz + 0.5, False, INK_, align='l', key='name')
    if rest:
        hh = colh * rest['value'] / Ssum
        IC.hatch_lines(job, (xb, y - hh, bw, hh), 'C8C8C8', 0.5, 6.5)
        T(job, B.fmtv(rest['value'], fm), xb + bw / 2, y - hh / 2, sz + 0.5, True, INK_, key='val')
        T(job, rest['name'], nx, y - hh / 2, sz + 0.5, False, '595959', align='l', key='name')
    T(job, spec.get('breakout_label', tot.get('label', '')), xb + bw / 2, y_top - 5, sz + 0.5, True, INK_,
      valign='baseline', key='tot')
    T(job, spec.get('breakout_name', 'By part'), xb + bw / 2, y_base + 5, sz + 0.5, True, INK_, valign='top', key='cat')
    ytop_parts = rows[-1][0] if rows else y_base
    if spec.get('sum_label'):
        bx = min(nx + max(tw(job, p['name'], sz + 0.5) for p in parts) + 18, W_ - sum_w + 12)
        ln(job, [(bx - 6, ytop_parts + 1), (bx, ytop_parts + 1), (bx, y_base - 1), (bx - 6, y_base - 1)], '404040', 1.0,
           key='brk')
        T(job, spec['sum_label'], bx + 12, (ytop_parts + y_base) / 2, 30, True, red, align='l', key='sum')
