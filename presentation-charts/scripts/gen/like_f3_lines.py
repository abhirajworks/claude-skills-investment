"""F3 line, area and scatter kinds: twin_line_panels, indexed_line, trend_arrow_panels, peak_stacked_area,
scenario_lines, stacked_area_legend, labelled_scatter. Each copies the form of one liked page. Native shapes only."""
import math
import re

import common as C
import like_f3_util as U
from like_f3_util import tx, lines, para, tw, box, poly, polyline, circle, rrect, ellipse, arrow, pen, tri

INK = '000000'


def _f(v, f=None):
    f = f or {}
    d = f.get('decimals', 0)
    s = '{:,.{d}f}'.format(abs(v), d=d) if f.get('thousands', True) else '{:.{d}f}'.format(abs(v), d=d)
    return '%s%s%s%s' % ('-' if v < 0 else ('+' if f.get('sign') and v > 0 else ''), f.get('prefix', ''), s,
                         f.get('suffix', ''))


def _spread(ys, gap):
    """push label centres apart to at least gap, keeping order and the mean position."""
    idx = sorted(range(len(ys)), key=lambda i: ys[i])
    out = list(ys)
    for _ in range(40):
        moved = False
        for a, b in zip(idx, idx[1:]):
            d = out[b] - out[a]
            if d < gap:
                s = (gap - d) / 2
                out[a] -= s; out[b] += s; moved = True
        if not moved:
            break
    return out


# ================================================================================================ twin_line_panels (18)
def _panel(job, p, x0, pw, H, plot_bottom, green, y0=0):
    tops = U.wrap(job, p['heading'], pw - 30, 11, True)      # heads of side-by-side panels never meet
    lines(job, tops, x0 + pw / 2, y0, 11, INK, True, align='c', key='head')
    C.line(job, [(x0, y0 + 32), (x0 + pw, y0 + 32)], pen(green, 1.8), 'rule')
    tx(job, p.get('axis_title', ''), x0 + 2, y0 + 44, 9, INK, key='axt')
    f = p.get('format', {})
    ticks = p['ticks']
    brk = p.get('break_label')
    labs = [_f(t, f) for t in ticks] + ([brk] if brk else [])
    aw = max(tw(job, s, 9) for s in labs) + 8
    rpad = p.get('right_pad', 6)
    x, y, w = x0 + aw, y0 + 60, pw - aw - rpad
    h = plot_bottom - y
    lo = ticks[0] - (ticks[1] - ticks[0]) * (0.8 if brk else 0)
    sy = C.Scale(lo, ticks[-1], y + h, y)
    ser = p['series']
    n = len(ser[0]['values'])
    sx = C.Scale(0, n - 1, x + 3, x + w)
    gc = '595959'
    C.line(job, [(x, y - 4), (x, y + h)], pen(gc, 0.6), 'axis')
    for t in ticks:
        C.line(job, [(x - 3, sy(t)), (x, sy(t))], pen(gc, 0.6), 'axis')
        tx(job, _f(t, f), x - 5, sy(t), 9, INK, align='r', key='tick')
    if brk:
        tx(job, brk, x - 5, y + h, 9, INK, align='r', key='tick')
        ym = (y + h + sy(ticks[0])) / 2           # the break marks sit between the break label and the first tick,
        for dy in (-1.5, 1.5):                      # right of the axis labels so they never touch them
            C.line(job, [(x - 1, ym + dy + 1.5), (x + 6, ym + dy - 1.5)], pen(gc, 0.6), 'brk')
    zero = p.get('zero_line')
    base_y = sy(0) if zero else y + h
    C.line(job, [(x, base_y), (x + w, base_y)], pen(gc if not zero else '7F7F7F', 0.6), 'base')
    for i in range(n):
        if zero:
            C.line(job, [(sx(i), base_y), (sx(i), base_y + 3)], pen('7F7F7F', 0.5), 'mt')
        else:
            C.line(job, [(sx(i), base_y), (sx(i), base_y - 2.5)], pen(gc, 0.5), 'mt')
    for i, lab in enumerate(p.get('x_labels', [])):
        if lab:
            lines(job, lab.split('\n'), sx(i), y + h + 6, 9, INK, align='c', key='xl')
    for s in ser:
        pts = [(sx(i), sy(v)) for i, v in enumerate(s['values'])]
        C.line(job, pts, pen(s.get('color', green), s.get('width', 1.0)), 'ser')
        if s.get('marker') == 'tri':
            for px, py in pts:
                tri(job, px, py - 2.4, 4.4, 4.0, s.get('color', green), down=False, key='mk')
    if p.get('end_labels'):
        ys = _spread([sy(s['values'][-1]) for s in ser], 12)
        for s, yy in zip(ser, ys):
            tx(job, s['name'], x + w + 8, yy, 9, INK, key='end')
    cbox = None
    co = p.get('callout')
    if co:
        ls = co['lines']
        bwid = max(tw(job, l, 7.5) for l in ls) + 18
        bh = len(ls) * U.pitch(job, 7.5) + 10
        bx, by = x + w * co['box'][0] - bwid / 2, y + h * co['box'][1]
        by = max(by, y0 + 44 + U.pitch(job, 9) / 2 + 4)      # the bubble stays under the panel's axis title

        def _on_line(bx_):
            # does any series run through the bubble (4 pt around it)?
            for s_ in ser:
                pts_ = [(sx(i), sy(v)) for i, v in enumerate(s_['values'])]
                for (xa, ya), (xb, yb) in zip(pts_, pts_[1:]):
                    for k in range(5):
                        t = k / 4.0
                        qx, qy = xa + (xb - xa) * t, ya + (yb - ya) * t
                        if bx_ - 4 <= qx <= bx_ + bwid + 4 and by - 4 <= qy <= by + bh + 4:
                            return True
            return False
        if _on_line(bx):                          # slide sideways to the nearest place clear of the lines
            for k in range(1, 80):
                cand = [c for c in (bx + 4 * k, bx - 4 * k) if x + 2 <= c <= x + w - bwid]
                ok = [c for c in cand if not _on_line(c)]
                if ok:
                    bx = ok[0]
                    break
        s = ser[co.get('series', 0)]
        px, py = sx(co['index']), sy(s['values'][co['index']]) - 6
        rrect(job, (bx, by, bwid, bh), 'D9D9D9', key='call', adj=0.15)
        bxm = min(max(px, bx + 12), bx + bwid - 12)
        poly(job, [(bxm - 6, by + bh - 0.5), (bxm + 6, by + bh - 0.5), (px, py)] if py > by + bh else
             [(bxm - 6, by + 0.5), (bxm + 6, by + 0.5), (px, py)], 'D9D9D9', key='call')
        lines(job, ls, bx + bwid / 2, by + bh / 2, 7.5, INK, align='c', valign='middle', key='call')
        cbox = (bx, by, bx + bwid, by + bh)
    if p.get('legend'):
        lx, ly = x + w * p['legend'][0], y + h * p['legend'][1]
        # the legend takes the first corner (its own place first) where no line runs under it
        lw_ = 32 + max(tw(job, s['name'], 9) for s in ser) + 4
        lh_ = 14 * len(ser)
        allp = [(sx(i), sy(v)) for s in ser for i, v in enumerate(s['values'])]

        def _free(ax_, ay_):
            if cbox and not (ax_ + lw_ + 4 < cbox[0] or ax_ - 4 > cbox[2] or ay_ + lh_ + 4 < cbox[1] or ay_ - 12 > cbox[3]):
                return False                      # never under the callout bubble
            return all(not (ax_ - 6 <= px_ <= ax_ + lw_ + 6 and ay_ - 10 <= py_ <= ay_ + lh_ + 2) for px_, py_ in allp)
        for fx_, fy_ in ((p['legend'][0], p['legend'][1]), (0.62, 0.06), (0.62, 0.78), (0.04, 0.78), (0.04, 0.06)):
            cx_, cy_ = x + w * fx_, y + h * fy_
            cx_ = min(cx_, x + w - lw_)
            if _free(cx_, cy_):
                lx, ly = cx_, cy_
                break
        for k, s in enumerate(ser):
            yy = ly + k * 14
            C.line(job, [(lx, yy), (lx + 26, yy)], pen(s.get('color', green), s.get('width', 1.0)), 'leg')
            if s.get('marker') == 'tri':
                tri(job, lx + 13, yy - 2.4, 4.4, 4.0, s.get('color', green), down=False, key='leg')
            tx(job, s['name'], lx + 32, yy, 9, INK, key='leg')


def draw_twin_line_panels(job, spec):
    """panels [{heading, axis_title, ticks, format, break_label?, zero_line?, series [{name, values, color, width,
    marker tri?}], x_labels ['' or 'Jan-\\n19' per point], end_labels?, legend [fx, fy]?, callout {lines, index,
    series, box [fx, fy]}}], note {text, panel}. Two line panels side by side under bold centred headings and a green
    rule, with a shaded callout bubble, and an optional yellow note under one panel."""
    W, H = job.w_pt, job.h_pt
    ps = spec['panels']
    gap = 34
    pw = (W - gap * (len(ps) - 1)) / len(ps)
    green = spec.get('color', '1F7A4D')
    note = spec.get('note')
    # the panels hang from the top of the chart box (no empty band over them when drawn for a deck box)
    y0 = 0 if C.CS.ACTIVE['scale'] else spec.get('top', 24)
    sc_ = []
    for p_ in ps:
        for s_ in p_['series']:
            c_ = s_.get('color', green).upper()
            if c_ not in sc_:
                sc_.append(c_)
    C.CS.declare(sc_, 'series')                   # the lines are categories: each keeps its own distinct shade
    ph = (pw - 80) / spec.get('aspect', 1.27)
    pb = min(y0 + 60 + ph, H - (78 if note else 34))
    for i, p in enumerate(ps):
        _panel(job, p, i * (pw + gap), pw, H, pb, green, y0)
    if note:
        x0 = note.get('panel', 0) * (pw + gap)
        ls = U.wrap(job, note['text'], pw * 0.84 - 8, 12)
        bh = len(ls) * U.pitch(job, 12) + 8
        ny = pb + 32
        C.rect(job, (x0 + pw * 0.12, ny, pw * 0.86, bh), spec.get('note_color', 'FBEDB3'), 'note', kind='fill')
        lines(job, ls, x0 + pw * 0.55, ny + bh / 2, 12, INK, align='c', valign='middle', key='note')


# ================================================================================================ indexed_line (34)
def draw_indexed_line(job, spec):
    """heading, dates, series [{name, values, color, dash solid|dash|dashdot, marker square?}], table {headers [[l1, l2],
    ...], values [[text per series], ...]}. Index lines without a value axis, bold rotated dates, coloured end labels and a
    small two-column table of growth figures aligned with each line end."""
    W, H = job.w_pt, job.h_pt
    D, ser = spec['dates'], spec['series']
    tb = spec.get('table')
    lab_w = max(U.tw(job, w_, 13, True) for s_ in ser for w_ in U.wrap(job, s_['name'], 112, 13, True)) + 14
    # the lines take the box, less the end labels and the table: no empty gap between the labels and the table
    cw = spec.get('chart_w', W - lab_w - (170 if tb else 0) - 8)

    def yy_(d):
        m = re.search(r'(\d{2})(\D*)$', str(d))
        return "'%s%s" % (m.group(1), m.group(2)) if m else str(d)

    def rate(s_, i0, i1):
        v0, v1 = s_['values'][i0], s_['values'][i1]
        return ((v1 / float(v0)) ** (1.0 / max(i1 - i0, 1)) - 1) * 100 if v0 > 0 else 0.0
    n_ = len(D)
    if tb:
        # the table is worked out from the drawn lines: a CAGR from the first date to the last actual one, and the
        # last step's growth; the headers name those dates (the spec's own numbers are not used)
        e = n_ - 2 if n_ > 2 else n_ - 1
        tb = dict(headers=[['CAGR', '%s-%s' % (yy_(D[0]), yy_(D[e]))], ['YOY', '%s-%s' % (yy_(D[-2]), yy_(D[-1]))]],
                  values=[['%.0f%%' % rate(s_, 0, e) for s_ in ser], ['%.0f%%' % rate(s_, n_ - 2, n_ - 1) for s_ in ser]])
    bn = spec.get('banner')
    if bn:
        # the banner is written from the lines too: the fastest last step, and the largest gain since the start
        fast = max(ser, key=lambda s_: rate(s_, n_ - 2, n_ - 1))['name']
        gain = max(ser, key=lambda s_: s_['values'][-1] / float(s_['values'][0] or 1))['name']
        if fast == gain:
            bn = '%s lead %s growth and keep the largest gain since %s' % (fast, D[-1], D[0])
        else:
            bn = '%s lead %s growth, while %s keep the largest gain since %s' % (fast, D[-1], gain, D[0])
        bn = bn.upper()
    hd = U.wrap(job, spec.get('heading', ''), spec.get('heading_w', 250), 13, True)
    lines(job, hd, cw / 2 + 24, 0, 13, INK, True, align='c', key='head')
    rule_y = 4 + len(hd) * U.pitch(job, 13)
    C.line(job, [(30, rule_y), (cw + 10, rule_y)], pen(INK, 0.75), 'rule')
    allv = [v for s in ser for v in s['values']]
    lo, hi = min(allv), max(allv)
    bh = 0
    if bn:
        bl = U.wrap(job, bn, W - 40, 15, True)
        bh = len(bl) * U.pitch(job, 15) + 14
        l_, t_, r_, b_ = U.edges(job)
        C.rect(job, (l_, H - bh, r_ - l_, bh), spec.get('banner_color', 'CC0000'), 'banner', kind='fill')
        lines(job, bl, (l_ + r_) / 2, H - bh / 2, 15, 'FFFFFF', True, align='c', valign='middle', key='banner')
    top, bot = rule_y + 56, H - bh - 74
    sy = C.Scale(lo, hi, bot, top)
    x0, x1 = 30, cw - 6
    sx = C.Scale(0, len(D) - 1, x0, x1)
    for s in reversed(ser):
        pts = [(sx(i), sy(v)) for i, v in enumerate(s['values'])]
        C.line(job, pts, pen(s['color'], s.get('width', 1.75), s.get('dash', 'solid')), 'ser')
        if s.get('marker') == 'square':
            for px, py in pts:
                C.rect(job, (px - 2.3, py - 2.3, 4.6, 4.6), s['color'], 'mk', kind='fill')
    sd = U.sty(job, 13, INK, True)
    for i, d in enumerate(D):
        wd = C.text_width(str(d), sd)
        ex, ey = sx(i) + 7, bot + 24
        C.text(job, str(d), ex - wd * 0.7071, ey + wd * 0.7071, sd, align='l', valign='baseline', angle=-45, key='date')
    # end labels and table
    lx = x1 + 8
    ends = [sy(s['values'][-1]) for s in ser]
    lab_lines = [U.wrap(job, s['name'], 112, 13, True) for s in ser]
    hs = [len(l) * U.pitch(job, 13) for l in lab_lines]
    ys = list(ends)
    order = sorted(range(len(ser)), key=lambda i: ends[i])
    for a, b in zip(order, order[1:]):
        need = (hs[a] + hs[b]) / 2 + 6
        if ys[b] - ys[a] < need:
            ys[b] = ys[a] + need
    for s, ls, yy in zip(ser, lab_lines, ys):
        lines(job, ls, lx, yy, 13, s['color'], True, valign='middle', key='end')
    if tb:
        cxs = [W - 135, W - 40]
        for k, hdr in enumerate(tb['headers']):
            lines(job, hdr, cxs[k], rule_y - 2, 11, INK, align='c', key='th')
            for s, yy, v in zip(ser, ys, tb['values'][k]):
                tx(job, v, cxs[k], yy, 13, s['color'], True, align='c', key='td')


# ================================================================================================ trend_arrow_panels (52)
def draw_trend_arrow_panels(job, spec):
    """side {bullets [text]}; panels [{title, unit, start (first year), values, ticks, trends [{i0, v0, i1, v1, label}],
    event {index, lines}}]. A blue side panel with a chevron, then stacked line panels each with bold trend arrows
    carrying grey oval rate labels and an event note with a pointer."""
    W, H = job.w_pt, job.h_pt
    sd = spec.get('side')
    x0 = 0
    blue, navy = spec.get('color', '1F6FC0'), spec.get('line', '0B3B7A')
    B0 = spec.get('block_top', 22)
    BH = H - B0 - spec.get('block_bottom', 14)
    if sd:
        # the side panel is as wide as its words need (118 pt at least, a fifth of the box at most), the bullets
        # are centred in its height and step down from 10 pt only when they would not fit
        sw = 118
        bs_ = 10
        def _bh(w_, z_):
            return sum(len(U.wrap(job, b, w_ - 28, z_)) * U.pitch(job, z_) + 6 for b in sd['bullets']) - 6
        while _bh(sw, bs_) > BH - 20 and sw < W * 0.2:
            sw += 6
        while _bh(sw, bs_) > BH - 20 and bs_ > 7.5:
            bs_ -= 0.5
        U.grad_rect(job, (0, B0, sw + 4, BH), [(0, '35C2F0'), (0.5, '1FA2DD'), (1, '157CBE')], 75, key='side')
        poly(job, [(sw - 2, B0), (sw + 10, B0), (sw + 22, B0 + BH / 2), (sw + 10, B0 + BH), (sw - 2, B0 + BH),
                   (sw + 10, B0 + BH / 2)], 'FFFFFF', key='chev')
        poly(job, [(sw + 4, B0), (sw + 10, B0), (sw + 22, B0 + BH / 2), (sw + 10, B0 + BH), (sw + 4, B0 + BH),
                   (sw + 16, B0 + BH / 2)], '0A72C4', key='chev')
        y = B0 + max(10, (BH - _bh(sw, bs_)) / 2)
        for b in sd['bullets']:
            ls = U.wrap(job, b, sw - 28, bs_)
            C.rect(job, (10, y + 3.5, 3.2, 3.2), 'FFFFFF', 'bul', kind='fill')
            lines(job, ls, 20, y, bs_, 'FFFFFF', key='side')
            y += len(ls) * U.pitch(job, bs_) + 6
        x0 = sw + 34
    ps = spec['panels']
    if not sd:
        B0, BH = 0, H
    ph = BH / len(ps)
    C.line(job, [(x0, B0), (W, B0)], pen(blue, 0.75), 'rule')
    for k, p in enumerate(ps):
        py = B0 + k * ph
        t = p['title'] + ','
        tx(job, t, x0, py + 8, 9, blue, True, key='ptitle')
        tx(job, ' ' + p['unit'], x0 + tw(job, t, 9, True), py + 8, 9, '7F7F7F', key='ptitle')
        C.line(job, [(x0, py + 17), (W, py + 17)], pen(blue, 0.75), 'rule')
        f = p.get('format', {})
        ticks = p['ticks']
        aw = max(tw(job, _f(t_, f), 9) for t_ in ticks) + 8
        x, w = x0 + 28 + aw, W - (x0 + 28 + aw) - 10
        top, bot = py + 50, py + ph - 26
        sy = C.Scale(ticks[0], ticks[-1], bot, top)
        vals = p['values']
        n = len(vals)
        sx = C.Scale(0, n - 1, x, x + w)
        C.line(job, [(x, top), (x, bot)], pen('595959', 0.6), 'axis')
        for t_ in ticks:
            C.line(job, [(x - 3, sy(t_)), (x, sy(t_))], pen('595959', 0.6), 'axis')
            tx(job, _f(t_, f), x - 5, sy(t_), 9, INK, align='r', key='tick')
        C.line(job, [(x, bot), (x + w, bot)], pen('595959', 0.6), 'axis')
        st0 = p.get('start', 1980)
        for i in range(n):
            C.line(job, [(sx(i), bot), (sx(i), bot - 3)], pen('595959', 0.5), 'mt')
            yr = st0 + i
            if i == 0 or i == n - 1 or (yr % 5 == 0 and n - 1 - i >= 3 and i >= 3):     # no round year crowding the ends
                lab = str(yr) if (i == 0 or i == n - 1 or yr % 100 == 0) else '%02d' % (yr % 100)
                tx(job, lab, sx(i), bot + 13, 9, INK, align='c', key='xl')     # clear of the 0 tick
        C.line(job, [(sx(i), sy(v)) for i, v in enumerate(vals)], pen(navy, 1.75), 'ser')
        ev = p.get('event')
        if ev:
            ex = sx(ev['index'])
            lines(job, ev['lines'], ex - 10, py + 22, 9, INK, key='ev')
            ey0 = py + 23 + len(ev['lines']) * U.pitch(job, 9) + 3
            arrow(job, (ex, ey0), (ex, ey0 + 22), '8C8C8C', 0.75, 5, 'ev')
        for tr in p.get('trends', []):
            a, b = (sx(tr['i0']), sy(tr['v0'])), (sx(tr['i1']), sy(tr['v1']))
            if not tr.get('label'):
                arrow(job, a, b, navy, 2.6, 8, 'trend', hw=0.55)
            if tr.get('label'):
                q = tr.get('at', 0.45)
                mx, my = a[0] + (b[0] - a[0]) * q, a[1] + (b[1] - a[1]) * q
                lw_ = tw(job, tr['label'], 9.5, True) + 16      # the rate is a value label: drawn bold at 11 pt
                # the arrow stops at the pill and goes on after it: the pill sits in the arrow, the label is never
                # crossed
                dt = ((lw_ - 16) / 2 + 3) / max(abs(b[0] - a[0]), 1.0)
                p0 = (a[0] + (b[0] - a[0]) * max(q - dt, 0), a[1] + (b[1] - a[1]) * max(q - dt, 0))
                p1 = (a[0] + (b[0] - a[0]) * min(q + dt, 1), a[1] + (b[1] - a[1]) * min(q + dt, 1))
                if q - dt > 0.01:
                    polyline(job, [a, p0], navy, 2.6, key='trend')
                if q + dt < 0.95:
                    arrow(job, p1, b, navy, 2.6, 8, 'trend', hw=0.55)
                ellipse(job, (mx - lw_ / 2, my - 9, lw_, 18), 'D9D9D9', key='rate')
                tx(job, tr['label'], mx, my, 9, blue, align='c', key='rate')
    C.line(job, [(x0, B0 + BH), (W, B0 + BH)], pen(blue, 0.75), 'rule')


# ================================================================================================ side panel shared
def side_width(job, frac=0.28):
    """width of a full height side band that takes frac of the slide width and runs to the slide's right edge."""
    l, t, r, b = U.edges(job)
    return (r - l) * frac


def _dark_side(job, sd, x):
    """a full height band from x to the slide's right edge: a native gradient (dark top, blue bottom right), thin
    rules near the top and bottom, and the items spread down the whole height (positions are shares of the slide)."""
    l, t, r, b = U.edges(job)
    top = U.band_top(job, x)
    w = r - x
    f0, f1 = sd.get('fill', '0C1C33'), sd.get('fill2', '1B3CA8')
    br = C.CS.ACTIVE.get('brand')
    if br:                                 # one fixed panel colour from the brand, whatever the chart's data colours
        f0, f1 = br['dark'], (br['main'] if f1 != f0 else br['dark'])
        C.CS._fix([f0, f1])
    if f1 != f0:
        U.grad_rect(job, (x, top, w, b - top), [(0, f0), (0.45, f0), (1.0, f1)], sd.get('angle', 70), key='side')
    else:
        C.rect(job, (x, top, w, b - top), f0, 'side', kind='fill')
    Y = lambda f: max(top + 14, t + f * (b - t))
    pad = sd.get('pad', 0.1) * w
    tw_ = w - 2 * pad
    if sd.get('rules', True):
        C.line(job, [(x + pad, Y(0.255)), (x + w - pad, Y(0.255))], pen('8A9BB5', 0.5), 'side')
        C.line(job, [(x + pad, Y(0.955)), (x + w - pad, Y(0.955))], pen('8A9BB5', 0.5), 'side')
    if sd.get('stamp'):
        tx(job, sd['stamp'], x + w - pad, Y(0.035), 6.5, 'E0201B', align='r', key='stamp')
    face = sd.get('face', 'Georgia')
    if sd.get('items'):
        y = Y(sd.get('intro_at', 0.31))
        if sd.get('intro'):
            y += para(job, sd['intro'], x + pad, y, tw_, 11, 'FFFFFF', key='side')
        its = sd['items']
        y0 = max(y + 10, Y(sd.get('items_at', 0.43)))
        y1 = Y(sd.get('items_end', 0.9))
        step = (y1 - y0) / len(its)
        for k, (big, lab) in enumerate(its):
            yy = y0 + k * step
            C.text(job, big, x + pad, yy + 14, U.sty(job, sd.get('big_pt', 25), 'FFFFFF', True, face=face), align='l',
                   valign='middle', key='side')
            para(job, lab, x + pad, yy + 32, tw_, 11, 'FFFFFF', key='side')
    secs = sd.get('sections', [])
    if secs:
        y0 = Y(sd.get('sections_at', 0.1))
        room = Y(0.93) - y0
        size = 11.0
        while size > 7:
            h = sum(U.pitch(job, size) * (1 + len(U.wrap(job, body, tw_, size))) + size * 1.3 for _, body in secs)
            if h <= room:
                break
            size -= 0.25
        y = y0
        for title, body in secs:
            tx(job, title, x + pad, y + U.pitch(job, size) / 2, size, 'FFFFFF', True, key='side')
            y += U.pitch(job, size)
            y += para(job, body, x + pad, y, tw_, size, 'FFFFFF', key='side') + size * 1.3


def _frame_rules(job, spec, x1):
    """thin rules that close the left block: one under the page subtitle, one above the source, and a footnote."""
    H = job.h_pt
    if spec.get('rules', True):
        C.line(job, [(0, 4), (x1, 4)], pen('404040', 0.6), 'rule')
        C.line(job, [(0, H - 2), (x1, H - 2)], pen('A6A6A6', 0.5), 'rule')
    if spec.get('footnote'):
        tx(job, spec['footnote'], 0, H - 10, 6.5, INK, key='foot')


def _years_axis(job, x, w, bot, start, n, sx):
    for i in range(n):
        C.line(job, [(sx(i), bot), (sx(i), bot + 2.5)], pen('404040', 0.5), 'mt')
        yr = start + i
        if yr % 5 == 0:
            lab = str(yr) if (i == 0 or i == n - 1 or yr % 100 == 0) else '%02d' % (yr % 100)
            tx(job, lab, sx(i), bot + 14, 9, INK, align='c', key='xl')     # clear of the 0 tick


# ================================================================================================ peak_stacked_area (56)
def draw_peak_stacked_area(job, spec):
    """heading, unit, start, series [{name, values, color}] bottom to top, ticks, peaks [{series, index, label}],
    total_peak {index, label, dip {index, label}}, cagr {headers [[l1, l2], ...], values [[text per series], ...]},
    side {intro, items [[big, label]]}. A stacked area with peak markers (triangle, label, white drop line), series names
    inside the layers, pill-ringed growth figures per layer and a dark side panel."""
    W, H = job.w_pt, job.h_pt
    sd = spec.get('side')
    l_, t_, r_, b_ = U.edges(job)
    cw = (r_ - side_width(job)) - 14 if sd else W
    if sd:
        _dark_side(job, sd, cw + 14)
    _frame_rules(job, spec, cw - 10)
    hy = spec.get('heading_y', 44)
    tx(job, spec.get('heading', ''), 0, hy, 10, INK, True, key='head')
    tx(job, spec.get('unit', ''), 0, hy + U.pitch(job, 14) / 2 + U.pitch(job, 8) / 2 + 1, 8, INK, key='unit')
    ser = spec['series']
    n = len(ser[0]['values'])
    cum = []
    acc = [0.0] * n
    for s in ser:
        acc = [a + v for a, v in zip(acc, s['values'])]
        cum.append(acc)
    f = spec.get('format', {})
    ticks = spec.get('ticks') or C.nice_ticks(0, max(cum[-1]) * 1.05, 5)
    aw = max(tw(job, _f(t, f), 9) for t in ticks) + 8
    x, top, bot = aw + 6, spec.get('plot_top', 116), H - spec.get('plot_bottom_pad', 46)
    cagr = spec.get('cagr')
    xr = cw - (124 if cagr else 10)
    sy = C.Scale(ticks[0], ticks[-1], bot, top)
    # each layer is named inside itself at its thickest point on the right half; a layer thinner than its name is
    # named outside, just past the plot's right end, and the plot gives up that room
    ht_ = U.pitch(job, 9.5) + 2
    place = []
    lo_ = [0.0] * n
    for k, s in enumerate(ser):
        rng = range(max(1, int(n * 0.55)), max(int(n * 0.92), int(n * 0.55) + 1))
        # keep the name off the peak-year lines and their labels: index distance in steps of the x scale
        half = (tw(job, s['name'], 9.5) / 2 + 8) / max((cw - (124 if cagr else 10) - x) / max(n - 1, 1), 0.1)
        refs = [pk['index'] for pk in spec.get('peaks', [])] + ([spec['total_peak']['index']]
                                                                if spec.get('total_peak') else [])
        th_ = [(sy(lo_[i]) - sy(cum[k][i]), i) for i in rng if all(abs(i - r_) > half for r_ in refs)] or               [(sy(lo_[i]) - sy(cum[k][i]), i) for i in rng]
        best = max(th_)
        place.append(('in', best[1]) if best[0] >= ht_ + 3 else ('out', n - 1))
        lo_ = cum[k]
    outw = min(max([tw(job, s['name'], 9.5) for s, p_ in zip(ser, place) if p_[0] == 'out'] or [0]), 92)
    if outw:
        xr -= outw + 10
    sx = C.Scale(0, n - 1, x, xr)
    lower = [0.0] * n
    for k, s in enumerate(ser):
        up = cum[k]
        pts = [(sx(i), sy(v)) for i, v in enumerate(up)] + [(sx(i), sy(v)) for i, v in reversed(list(enumerate(lower)))]
        poly(job, pts, s['color'], key='area')
        lower = up
    C.line(job, [(x, top - 6), (x, bot)], pen(INK, 0.6), 'axis')
    C.line(job, [(x, bot), (xr, bot)], pen(INK, 0.6), 'axis')
    for t in ticks:
        tx(job, _f(t, f), x - 6, sy(t), 9, INK, align='r', key='tick')
    _years_axis(job, x, xr - x, bot, spec.get('start', 1990), n, sx)
    # peaks inside the layers
    toplabs = []
    if spec.get('total_peak'):           # the total peak's marker and label are kept free before the layer peaks
        ti_ = spec['total_peak']['index']
        tpx, tpy = sx(ti_), sy(cum[-1][ti_])
        tw0 = tw(job, spec['total_peak']['label'], 9.5, True)
        toplabs.append((tpx - 8, tpy - 9, tpx + 8))
        toplabs.append((tpx - tw0 / 2, tpy - 26, tpx + tw0 / 2))
    for pk in spec.get('peaks', []):
        k, i = pk['series'], pk['index']
        px, py = sx(i), sy(cum[k][i])
        topser = k == len(ser) - 1
        if place[k][0] == 'out' and not topser:     # a layer too thin to hold a marker: marked over the stack
            k, py = len(ser) - 1, sy(cum[-1][i])
            topser = True
        C.line(job, [(px, py), (px, bot)], pen('FFFFFF', 0.9), 'ref')     # the peak year's reference line
        if topser:
            tri(job, px, py, 11, 9, ser[k]['color'], down=True, line='FFFFFF', lw=0.9, key='pk')
            lx0 = px - 10 + pk.get('dx', 0)
            lw0 = tw(job, pk['label'], 9.5, True)
            span = [j for j in range(n) if lx0 - 2 <= sx(j) <= lx0 + lw0 + 2] or [i]
            pk_y = min(min(sy(cum[k][j]) for j in span), py - 9) - 9
            while any(lx0 < q[2] + 4 and lx0 + lw0 > q[0] - 4 and abs(pk_y - q[1]) < ht_ for q in toplabs):
                pk_y -= 2
            toplabs.append((lx0, pk_y, lx0 + lw0))
            tx(job, pk['label'], lx0, pk_y, 9.5, INK, True, key='pk')
        else:
            tri(job, px, py, 11, 9, 'FFFFFF', down=True, key='pk')
            tx(job, pk['label'], px + pk.get('dx', 0), py - 16, 9.5, 'FFFFFF', True, align='c', key='pk')
    tp = spec.get('total_peak')
    if tp:
        i = tp['index']
        px, py = sx(i), sy(cum[-1][i])
        tri(job, px, py - 4, 11, 9, INK, down=True, key='tp')
        ty_ = py - 26
        tx(job, tp['label'], px, ty_, 9.5, INK, True, align='c', key='tp')
        dp = tp.get('dip')
        if dp:
            j = dp['index']
            dx, d0, d1 = sx(j), sy(cum[-1][j - 1]), sy(cum[-1][j])
            C.line(job, [(dx - 6, d0), (dx + 4, d0)], pen(INK, 0.8), 'dip')
            arrow(job, (dx, d0), (dx, d1 - 1), INK, 0.8, 4, 'dip')
            lw_ = tw(job, dp['label'], 9, True) + 10
            rrect(job, (dx - lw_ / 2 - 3, d0 - 22, lw_, 13), 'FFFFFF', 'BFBFBF', 0.6, key='dip', adj=0.5)
            tx(job, dp['label'], dx - 3, d0 - 15.5, 9, INK, True, align='c', key='dip')
    # names inside layers near the right end
    lower = [0.0] * n
    used = []
    for k, s in enumerate(ser):
        how, li = place[k]
        mid = (cum[k][li] + lower[li]) / 2
        if how == 'in':
            tx(job, s['name'], sx(li), sy(mid) + s.get('label_dy', 0), 9.5, s.get('label_color', 'FFFFFF'), align='c',
               key='nm')
        else:
            yy = sy(mid)
            while any(abs(yy - u) < ht_ for u in used):
                yy -= 2
            used.append(yy)
            nl_ = U.wrap(job, s['name'], 92, 9.5)[:3]
            yy = min(yy, bot - len(nl_) * U.pitch(job, 9.5) / 2)
            if abs(yy - sy(mid)) > 3:
                polyline(job, [(xr + 1, sy(mid)), (xr + 4, yy)], '595959', 0.6, key='lead')
            lines(job, nl_, xr + 5, yy, 9.5, INK, valign='middle', key='nm')
        lower = cum[k]
    if cagr:
        cxs = [xr + 40 + (outw + 10 if outw else 0), xr + 96 + (outw + 10 if outw else 0)]
        lower = [0.0] * n
        mids = []
        for k in range(len(ser)):
            mids.append(sy((cum[k][-1] + lower[-1]) / 2)); lower = cum[k]
        for c_, hdr in enumerate(cagr['headers']):
            lines(job, hdr, cxs[c_], top + 8, 9.5, INK, True, align='c', key='ch')
            for k, v in enumerate(cagr['values'][c_]):
                col = ser[k].get('pill', ser[k]['color'])
                pw_ = 40
                ellipse(job, (cxs[c_] - pw_ / 2, mids[k] - 10, pw_, 20), 'FFFFFF', col, 0.9, key='pill')
                tx(job, v, cxs[c_], mids[k], 9.5, col, True, align='c', key='pill')


# ================================================================================================ scenario_lines (57)
def draw_scenario_lines(job, spec):
    """heading, unit, start, ticks, history {values, color}, scenarios [{name, values (from 'from' index), color, dash}],
    events [{index, lines, side l|r}], brackets [{a, b, label}] (scenario indexes), side {intro, items}. A history line that
    fans out into scenario lines, event markers with ringed dots, bold end labels and gap arrows at the end."""
    W, H = job.w_pt, job.h_pt
    sd = spec.get('side')
    l_, t_, r_, b_ = U.edges(job)
    cw = (r_ - side_width(job)) - 14 if sd else W
    if sd:
        _dark_side(job, sd, cw + 14)
    _frame_rules(job, spec, cw - 10)
    hy = spec.get('heading_y', 44)
    tx(job, spec.get('heading', ''), 0, hy, 10, INK, True, key='head')
    tx(job, spec.get('unit', ''), 0, hy + U.pitch(job, 14) / 2 + U.pitch(job, 8) / 2 + 1, 8, INK, key='unit')
    f = spec.get('format', {})
    ticks = spec['ticks']
    aw = max(tw(job, _f(t, f), 9) for t in ticks) + 10
    lab_w = spec.get('label_w', 92)
    x, top, bot = aw + 4, spec.get('plot_top', 104), H - spec.get('plot_bottom_pad', 40)
    xr = cw - lab_w - 8
    hist = spec['history']
    sc = spec['scenarios']
    n = max(len(hist['values']), max(s['from'] + len(s['values']) for s in sc))
    sy = C.Scale(ticks[0], ticks[-1], bot, top)
    sx = C.Scale(0, n - 1, x, xr)
    C.line(job, [(x, top - 6), (x, bot)], pen(INK, 0.6), 'axis')
    C.line(job, [(x, bot), (xr + 4, bot)], pen(INK, 0.6), 'axis')
    for t in ticks:
        tx(job, _f(t, f), x - 8, sy(t), 9, INK, align='r', key='tick')
    st0 = spec.get('start', 1990)
    for i in range(n):
        yr = st0 + i
        if yr % 5 == 0:
            lab = str(yr) if (i == 0 or i == n - 1 or yr % 100 == 0) else '%02d' % (yr % 100)
            tx(job, lab, sx(i), bot + 14, 9, INK, align='c', key='xl')     # clear of the 0 tick
    for ev in spec.get('events', []):
        ex = sx(ev['index'])
        C.line(job, [(ex, top - 10), (ex, bot)], pen(INK, 0.75), 'ev')
        circle(job, ex, top - 19, 9.5, 'FFFFFF', INK, 1.0, key='evc')
        circle(job, ex, top - 19, 5.5, ev.get('dot', '1EA7E8'), key='evc')
        ls = ev['lines']
        al = 'r' if ev.get('side', 'l') == 'l' else 'l'
        lines(job, ls, ex - 6 if al == 'r' else ex + 6, bot - 6, 9.5, ev.get('color', '2A3FE0'), True, align=al,
              valign='bottom', key='evl')
    C.line(job, [(sx(i), sy(v)) for i, v in enumerate(hist['values'])], pen(hist.get('color', '4A5562'), 1.8), 'hist')
    ends = []
    paths = [[(sx(i), sy(v)) for i, v in enumerate(hist['values'])]]
    for s in sc:
        pts = [(sx(s['from'] + i), sy(v)) for i, v in enumerate(s['values'])]
        C.line(job, pts, pen(s['color'], s.get('width', 1.6), s.get('dash', 'solid')), 'sc')
        ends.append(pts[-1])
        paths.append(pts)

    def _hits(r):
        """does the box r (x0, y0, x1, y1) touch any drawn line?"""
        for pts in paths:
            for (x0, y0), (x1, y1) in zip(pts, pts[1:]):
                if max(x0, x1) < r[0] or min(x0, x1) > r[2]:
                    continue
                for k in range(9):
                    px, py = x0 + (x1 - x0) * k / 8, y0 + (y1 - y0) * k / 8
                    if r[0] - 1.5 <= px <= r[2] + 1.5 and r[1] - 1.5 <= py <= r[3] + 1.5:
                        return True
        return False

    for br in spec.get('brackets', []):
        (ax_, ay), (bx_, by) = ends[br['a']], ends[br['b']]
        xx = ax_ - br.get('dx', 0)
        arrow(job, (xx, ay + 1), (xx, by - 1), INK, 0.75, 4.5, 'br')
        lw_ = tw(job, br['label'], 9.5, True)
        ph_ = U.pitch(job, 9.5)
        mid = (ay + by) / 2 + br.get('dy', 0)
        spot = None
        for dx in (6, 10, 16, 24, 34, 46, 60):      # the first spot left of the arrow that touches no line
            for dy in (0, 4, -4, 8, -8, 12, -12, 18, -18, 24):
                r = (xx - dx - lw_, mid + dy - ph_ / 2, xx - dx, mid + dy + ph_ / 2)
                if not _hits(r):
                    spot = (r[2], mid + dy)
                    break
            if spot:
                break
        spot = spot or (xx - 6, mid)
        tx(job, br['label'], spot[0], spot[1], 9.5, INK, True, align='r', key='br')
    # end labels, pushed apart
    labs = [U.wrap(job, s['name'], lab_w, 9.5, True) for s in sc]
    hs = [len(l) * U.pitch(job, 9.5) for l in labs]
    ys = [e[1] for e in ends]
    order = sorted(range(len(sc)), key=lambda i: ys[i])
    yy = list(ys)
    for a, b in zip(order, order[1:]):
        need = (hs[a] + hs[b]) / 2 + 4
        if yy[b] - yy[a] < need:
            yy[b] = yy[a] + need
    lx = xr + 10
    for s, ls, e, y_ in zip(sc, labs, ends, yy):
        if abs(y_ - e[1]) > 3:
            C.line(job, [(e[0] + 2, e[1]), (lx - 2, e[1])], pen(INK, 0.6), 'lead')
            y_ = e[1] if abs(y_ - e[1]) < 3 else y_
        lines(job, ls, lx, y_, 9.5, s['color'], True, valign='middle', key='end')


# ================================================================================================ stacked_area_legend (61)
def draw_stacked_area_legend(job, spec):
    """heading, unit, dates, series [{name, values, color}] bottom to top (values per series, stacked), ticks, x_title,
    side {sections [[title, text]]}. A many-layer stacked area with gridlines, a square legend listed top layer first and
    a dark text panel."""
    W, H = job.w_pt, job.h_pt
    sd = spec.get('side')
    l_, t_, r_, b_ = U.edges(job)
    cw = (r_ - side_width(job, sd.get('frac', 0.24))) - 10 if sd else W
    if sd:
        _dark_side(job, dict(sd, fill2=sd.get('fill2', sd.get('fill', '061A2C')), rules=False, pad=0.09), cw + 10)
    tx(job, spec.get('heading', ''), 0, 18, 11, '0B1F33', True, key='head')
    tx(job, spec.get('unit', ''), 0, 34, 10, INK, key='unit')
    if spec.get('footnote'):
        tx(job, spec['footnote'], 0, H - 6, 6.5, INK, key='foot')
    ser = spec['series']
    D = spec['dates']
    n = len(D)
    mx_ = spec.get('max_series', 7)
    if len(ser) > mx_:                     # more layers than shades can tell apart: the smallest go into one grey band
        keep = sorted(range(len(ser)), key=lambda k: -ser[k]['values'][-1])[:mx_ - 1]
        rest = [s for k, s in enumerate(ser) if k not in keep]
        ser = [s for k, s in enumerate(ser) if k in keep] + [dict(
            name=spec.get('other_name', 'Other %d groups' % len(rest)), color='BFBFBF',
            values=[sum(s['values'][i] for s in rest) for i in range(n)])]
    cum = []
    acc = [0.0] * n
    for s in ser:
        acc = [a + v for a, v in zip(acc, s['values'])]
        cum.append(acc)
    ticks = spec.get('ticks') or C.nice_ticks(0, max(cum[-1]), 8)
    f = spec.get('format', {})
    aw = max(tw(job, _f(t, f), 9) for t in ticks) + 8
    lgw = min(max(tw(job, s['name'], 8) for s in ser), 115) + 24      # legend at most about 1.6 in wide
    x, top, bot = aw, 54, H - spec.get('plot_bottom_pad', 70)
    xr = cw - lgw - 14
    sy = C.Scale(ticks[0], ticks[-1], bot, top)
    sx = C.Scale(0, n - 1, x + 2, xr)
    for t in ticks:
        C.line(job, [(x, sy(t)), (xr, sy(t))], pen('E3E3E3', 0.5), 'grid')
        tx(job, _f(t, f), x - 5, sy(t), 9, INK, align='r', key='tick')
    lower = [0.0] * n
    for k, s in enumerate(ser):
        pts = [(sx(i), sy(v)) for i, v in enumerate(cum[k])] + [(sx(i), sy(v)) for i, v in reversed(list(enumerate(lower)))]
        poly(job, pts, s['color'], key='area')
        lower = cum[k]
    for i, d in enumerate(D):
        tx(job, d, sx(i), bot + 14, 9, INK, align='c', key='xl')     # clear of the 0 tick
    tx(job, spec.get('x_title', ''), (x + xr) / 2, bot + 31, 9.5, INK, True, align='c', key='xt')
    lx = xr + 14
    yy = top + 8
    for k, s in enumerate(reversed(ser)):
        ls_ = U.wrap(job, s['name'], lgw - 24, 8)
        C.rect(job, (lx, yy - 4, 8, 8), s['color'], 'leg', kind='fill')
        lines(job, ls_, lx + 14, yy, 8, INK, valign='top' if False else 'middle', key='leg') if len(ls_) == 1 else             lines(job, ls_, lx + 14, yy - U.pitch(job, 8) / 2, 8, INK, valign='top', key='leg')
        yy += len(ls_) * U.pitch(job, 8) + 3


# ================================================================================================ labelled_scatter (65)
def draw_labelled_scatter(job, spec):
    """heading, y_title, y_sub, x_title, x_sub, points [[x, y], ...], xticks, yticks, highlights [{x, y, lines, box [x, y]
    data units}], note {title, bullets}. A framed dense dot cloud in one colour, two picked points as squares tied to
    boxed labels, and an outlined text box laid over the right of the plot."""
    W, H = job.w_pt, job.h_pt
    acc, frame = spec.get('color', 'F28C00'), spec.get('frame', 'B7B78A')
    tx(job, spec.get('heading', ''), 9, 12, 9.5, '0B2A5B', True, key='head')     # small headings dark; the accent is for marks
    nb = spec.get('note')
    nx = W - 172 if nb else W
    C.line(job, [(9, 21), (nx, 21)], pen('8C8C8C', 0.6), 'rule')
    tx(job, spec.get('y_title', ''), 14, 34, 9, '0B2A5B', True, key='yt')
    tx(job, spec.get('y_sub', ''), 14, 47, 8.5, '595959', key='yt')
    xt, yt = spec['xticks'], spec['yticks']
    x, y, w = 36, 64, W - 36 - 14
    h = min(H - 64 - 60, w / spec.get('aspect', 2.2))
    box(job, (0.8, 0.8, W - 1.6, min(H - 1.6, y + h + 52)), None, frame, 1.3, key='frame')
    sx = C.Scale(xt[0], xt[-1], x, x + w)
    sy = C.Scale(yt[0], yt[-1], y + h, y)
    gx1 = min(x + w, nx - 1) if nb else x + w          # the grid stops at the note box laid over the plot
    for t in yt:
        if t:
            C.line(job, [(x, sy(t)), (gx1, sy(t))], pen('E6E6E6', 0.5), 'grid')
        tx(job, '%g' % t, x - 6, sy(t), 8.5, INK, align='r', key='tick')
    for t in xt:
        tx(job, '%g' % t, sx(t), y + h + 10, 8.5, INK, align='c', key='tick')
        C.line(job, [(sx(t), y + h), (sx(t), y + h + 2.5)], pen('A6A6A6', 0.5), 'mt')
    C.line(job, [(x, y), (x, y + h)], pen('A6A6A6', 0.6), 'axis')
    C.line(job, [(x, y + h), (x + w, y + h)], pen('A6A6A6', 0.6), 'axis')
    r = spec.get('dot', 3.2)                         # about 0.09 in across, as on the liked page
    for px, py in spec['points']:
        circle(job, sx(px), sy(py), r, acc, key='pt')
    for hl in spec.get('highlights', []):
        px, py = sx(hl['x']), sy(hl['y'])
        if not hl.get('lines'):
            C.rect(job, (px - 2.6, py - 2.6, 5.2, 5.2), spec.get('hi_color', '00A9E0'), 'hi', kind='fill')
            continue
        bx, by = sx(hl['box'][0]), sy(hl['box'][1])
        bw_ = max(tw(job, l, 8.5) for l in hl['lines']) + 8
        bh_ = len(hl['lines']) * U.pitch(job, 8.5) + 6
        corner = (bx + bw_ * 0.4, by + bh_) if py > by else (bx + bw_ * 0.4, by)
        C.line(job, [corner, (px, py)], pen('1E8C8C', 0.75), 'lead')
        box(job, (bx, by, bw_, bh_), 'FFFFFF', '595959', 0.6, key='hl')
        lines(job, hl['lines'], bx + 4, by + 3, 8.5, INK, key='hl')
        C.rect(job, (px - 2.6, py - 2.6, 5.2, 5.2), spec.get('hi_color', '00A9E0'), 'hi', kind='fill')
    tx(job, spec.get('x_title', ''), x + w, y + h + 27, 9, '0B2A5B', True, align='r', key='xt')
    tx(job, spec.get('x_sub', ''), x + w, y + h + 40, 8.5, '595959', align='r', key='xt')
    if nb:
        bx, by, bw_, bh_ = nx, 14, W - nx - 4, y + h - 18     # ends above the x axis and its ticks
        box(job, (bx, by, bw_, bh_), 'FFFFFF', frame, 1.3, key='note')
        # the text is sized to fill the box, as on a page where the note runs the plot's full height
        bl = nb['bullets']
        size = 14.0
        while size > 8:
            hgt = U.pitch(job, size + 0.5) + 8
            for b_ in bl:
                hgt += len(U.wrap(job, b_.lstrip('+'), bw_ - 28, size)) * U.pitch(job, size) + size * 1.1
            if hgt <= bh_ - 6:
                break
            size -= 0.25
        yy = by + 5
        tx(job, nb['title'], bx + 5, yy + U.pitch(job, size + 0.5) / 2, size + 0.5, INK, key='note')
        yy += U.pitch(job, size + 0.5) + 3
        for b_ in bl:
            cont = b_.startswith('+')
            ls = U.wrap(job, b_.lstrip('+'), bw_ - 28, size)
            if not cont:
                C.rect(job, (bx + 7, yy + size * 0.42, 3.4, 3.4), INK, 'bul', kind='fill')
            lines(job, ls, bx + 21, yy, size, INK, key='note')
            yy += len(ls) * U.pitch(job, size) + size * 1.1
