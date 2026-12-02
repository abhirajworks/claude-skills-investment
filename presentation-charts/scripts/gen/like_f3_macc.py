"""F3 cost_curve: a marginal cost curve whose bars hang from the zero line, every bar named by a leader line
running to a staircase of small labels (the form of likes 68 and 71). Native shapes only."""
import math

import common as C
import like_f3_util as U
from like_f3_util import tx, lines, para, tw, box, polyline, circle, pen

INK = '000000'


def _f(v, f=None):
    f = f or {}
    d = f.get('decimals', 0)
    return '%s%s' % ('-' if v < 0 else '', '{:,.{d}f}'.format(abs(v), d=d))


def _hit(a, b, pad=0.6, padx=2.0):
    return not (a[2] + padx <= b[0] or b[2] + padx <= a[0] or a[3] + pad <= b[1] or b[3] + pad <= a[1])


def _vcross(x, y0, y1, r):
    lo, hi = min(y0, y1), max(y0, y1)
    return r[0] - 0.8 < x < r[2] + 0.8 and hi > r[1] + 0.3 and lo < r[3] - 0.3


def _hcross(y, x0, x1, r):
    lo, hi = min(x0, x1), max(x0, x1)
    return r[1] - 0.5 < y < r[3] + 0.5 and hi > r[0] and lo < r[2]


def draw_cost_curve(job, spec):
    """items [{name, volume, cost, group, tag?}] (sorted by cost), groups [[name, hex]] (colour logic), legend squares|dots,
    legend_title, corner (boxed label), y_title, y_unit, ticks, x_step, right_label [lines], comments {title, bullets},
    key [lines] (tag meanings), above elbow|vertical. Bars hang from the zero line; each bar has a leader to a label
    in a staircase below the curve (or above it when no room), small x numbers ride on the zero line."""
    W, H = job.w_pt, job.h_pt
    items = sorted(spec['items'], key=lambda i: i['cost'])
    gcol = dict((g, c) for g, c in spec['groups'])
    gs = spec.get('group_scale')
    if not gs and C.CS.scale_kind([g for g, c in spec['groups']]) == 'ordinal':
        # the legend words name levels: they are taken in the order listed, the grey (not modelled) left out
        gs = dict(kind='ordinal', order=[g for g, c in spec['groups'] if not C.CS.is_neutral(c)])
    if gs and gs.get('kind') == 'ordinal':
        # groups that are levels (weakest first in gs['order']): two unused light steps first, so even the weakest
        # level is a mid shade and no step reads empty; groups left out of the order (not modelled) keep grey
        C.CS.declare(['FEFDFB', 'FEFDFA'] + [gcol[g] for g in gs['order'] if g in gcol], 'ordinal')
    else:
        C.CS.declare([c for g, c in spec['groups']], 'series')     # categories: kept apart, fixed by their order
    fs = spec.get('label_pt', 6)
    lp = max(fs * spec.get('label_pitch', 1.45), U.pitch(job, fs) * spec.get('label_pitch_k', 1.0))
    blue = spec.get('title_color', '0B2F6B')
    frame_top = 46
    # ---------------------------------------------------------------- legend (top)
    if spec.get('legend', 'squares') == 'squares':
        lx = W - 150
        ly = 0
        if lx > U.title_right(job) + 12 and spec.get('legend_up', True):
            ly = U.edges(job)[1] + 40          # in the title row, right of the title
            frame_top = 2
        if spec.get('legend_title'):
            box(job, (lx, ly, 150, 14), None, 'BFBFBF', 0.6, key='lt')
            tx(job, spec['legend_title'], lx + 4, ly + 7.5, 9.5, '7F7F7F', key='lt')
        for k, (g, c) in enumerate(spec['groups']):
            gx, gy = lx + 2 + (k % 2) * 80, ly + 22 + (k // 2) * 14
            C.rect(job, (gx, gy - 3.5, 7, 7), c, 'leg', kind='fill')
            tx(job, g, gx + 15, gy, 7.5, INK, key='leg')
    else:
        x = 30
        for g, c in spec['groups']:
            circle(job, x, 9, 5.5, c, key='leg')
            tx(job, g, x + 10, 9, 7.5, INK, key='leg')
            x += 22 + tw(job, g, 7.5) + 34
        frame_top = 22
    box(job, (0.5, frame_top, W - 1, H - frame_top - 0.5), None, spec.get('frame', 'A9DAF2'), 1.0, key='frame')
    # ---------------------------------------------------------------- scales
    vals = [i['cost'] for i in items]
    ticks = spec.get('ticks') or C.nice_ticks(min(vals), max(max(vals), 0), 10)
    span_ = max(max(vals), 0) - min(min(vals), 0)
    if len(ticks) > 1 and ticks[-1] - ticks[0] > 2.5 * span_:            # given ticks far wider than the data
        ticks = C.nice_ticks(min(vals), max(max(vals), 0), 10)
    if len(ticks) > 1 and (min(vals) < ticks[0] or max(vals) > ticks[-1]):     # given ticks never cut the data off
        st_ = ticks[1] - ticks[0]
        lo_t = min(ticks[0], math.floor(min(vals) / st_) * st_)
        hi_t = max(ticks[-1], math.ceil(max(max(vals), 0) / st_) * st_)
        ticks = [lo_t + st_ * k for k in range(int(round((hi_t - lo_t) / st_)) + 1)]
        if len(ticks) > 14:
            ticks = C.nice_ticks(min(vals), max(max(vals), 0), 10)
    ax = max(30, max(tw(job, _f(t), 9.5) for t in ticks) + 8)   # room for the widest tick (drawn at the axis label size)
    xe = W - spec.get('right_room', 92)
    ptop = frame_top + spec.get('plot_top', 28)
    pbot = frame_top + spec.get('plot_bottom', 186)
    sy = C.Scale(ticks[0], ticks[-1], pbot, ptop)
    tot = sum(i['volume'] for i in items)
    # the axis reaches the last step and no further than the next round number: a given x_max far past the data
    # (or short of it) gives way, and the x number step keeps about 16 numbers at most
    xs_ = spec.get('x_step', 5)
    xmax = spec.get('x_max') or 0
    if not (tot <= xmax <= tot * 1.25 + xs_):
        xs_ = next(v for v in (0.5, 1, 2, 2.5, 5, 10, 20, 25, 50, 100, 200, 250, 500, 1000) if tot / v <= 16)
        xmax = math.ceil(tot / xs_) * xs_
    sx = C.Scale(0, xmax, ax + 1, xe)
    y0 = sy(0)
    tx(job, spec.get('y_title', ''), 4, frame_top + 9, 6.5, blue, True, key='yt')
    tx(job, spec.get('y_unit', ''), 4, frame_top + 17, 6.5, '595959', key='yt')
    C.line(job, [(ax, sy(ticks[0])), (ax, sy(ticks[-1]))], pen('404040', 0.6), 'axis')
    every = 1
    while abs(sy(ticks[0]) - sy(ticks[min(every, len(ticks) - 1)])) < U.pitch(job, 9.5) + 2 and every < len(ticks):
        every += 1                         # ticks too close for their numbers: number every second (third) one
    for k_, t in enumerate(ticks):
        C.line(job, [(ax - 2.5, sy(t)), (ax, sy(t))], pen('404040', 0.6), 'axis')
        if (k_ - ticks.index(0) if 0 in ticks else k_) % every == 0:
            tx(job, _f(t), ax - 4, sy(t), 6, INK, align='r', key='tick')
    C.line(job, [(ax, y0), (sx(xmax), y0)], pen('404040', 0.6), 'zero')
    # ---------------------------------------------------------------- bars
    bars = []
    cum = 0.0
    for it in items:
        x0, x1 = sx(cum), sx(cum + it['volume'])
        cum += it['volume']
        top, bot = (sy(it['cost']), y0) if it['cost'] > 0 else (y0, sy(it['cost']))
        c = gcol.get(it.get('group'), '9DC3E6')
        # 'cost' in the name: steps of one curve, their widths are data (the liked pages run from hairlines to wide
        # blocks), so they are not bars of a slot
        C.rect(job, (x0, top, max(x1 - x0 - 0.35, 0.3), max(bot - top, 0.4)), c, 'cost')
        bars.append(dict(it=it, x0=x0, x1=x1, top=top, bot=bot, c=c))
    # ---------------------------------------------------------------- x numbers: one full row, never dropped
    # every number sits on top of the zero line; over a step that rises above the line it goes white inside the
    # step when it fits, else just above the step. Labels and leaders are then kept clear of the numbers
    nums = []
    # the row lifts over short steps that rise above the line (up to 24 pt), so it stays one clear row
    lowtops = [b['top'] for b in bars if b['top'] < y0 - 0.5 and y0 - b['top'] <= 24]
    row_y = min([y0] + lowtops) - 5.5
    t = 0
    while t <= xmax + 1e-9:
        xx = sx(t)
        s_ = '%g' % t
        nw = tw(job, s_, 5.5) + 1
        xl = xx + 2.5 if t == 0 else xx - nw / 2
        yy, col = row_y, '262626'
        up = [b for b in bars if b['top'] < y0 - 0.5 and b['x0'] - 0.3 < xl + nw and b['x1'] + 0.3 > xl]
        under = [q for q in up if q['x0'] <= xx <= q['x1'] and q['bot'] - q['top'] >= 10]
        if under:                          # a tall step rising through the row: the number moves just beside it
            q = under[0]
            left, right = q['x0'] - 2 - nw / 2, q['x1'] + 2 + nw / 2
            xx = left if abs(left - xx) <= abs(right - xx) else right
            xl = xx - nw / 2
        nums.append((t, xx, xl, nw, yy, col, (xl, yy - 4.5, xl + nw, yy + 4.5)))
        t += xs_
    numr = [n_[6] for n_ in nums]

    def end_y(lx_, yt):                    # a leader that would run through a number stops 4 pt above it
        for q in numr:
            if q[0] - 1 <= lx_ <= q[2] + 1 and q[1] - 1 < yt:
                yt = min(yt, q[1] - 4)
        return yt
    job.f3_end_y = end_y
    # ---------------------------------------------------------------- obstacles
    obst = list(numr)
    for b in bars:
        obst.append((b['x0'], b['top'], b['x1'], b['bot']))
    obst.append((0, row_y - 8, W, y0 - 1))         # the x numbers row (lifted over short steps), with room around it
    cm = spec.get('comments')
    cmr = None
    if cm:
        cw_ = max(150, min(W * 0.2, 200))
        cm_ls = [U.wrap(job, bl, cw_ - 20, 7) for bl in cm['bullets']]
        ch_ = 19 + sum(len(ls) * U.pitch(job, 7) + 3 for ls in cm_ls) + 3
        cmr = (W - cw_ - 4, H - ch_ - 4, W - 4, H - 4)
        obst.append(cmr)
    rl = spec.get('right_label')
    rlr = None
    if rl:
        rx = W - 4
        ry = y0 + spec.get('right_label_dy', -14)
        rlw = max(tw(job, l, 7.5, True) for l in rl[:-1] or rl)
        rlp = U.pitch(job, 7.5)
        rlr = (rx - rlw - 2, ry - 6, rx, ry + len(rl) * rlp + 2)
        obst.append(rlr)
    if spec.get('key'):
        kw_ = max(tw(job, l, 6.5) for l in spec['key'])
        ky0 = frame_top + (24 if spec.get('corner') else 6)
        kp = U.pitch(job, 6.5)
        kr = (W - kw_ - 8, ky0, W - 2, ky0 + 4 + len(spec['key']) * kp)
        obst.append(kr)
    if spec.get('corner'):
        obst.append((W - 46, frame_top + 2, W - 4, frame_top + 18))
    # ---------------------------------------------------------------- label placement
    rows_lo = [pbot + 8 + k * lp for k in range(int((H - 6 - pbot - 8) / lp) + 1)]
    labs, leads = [], []
    elbow = spec.get('above', 'vertical') == 'elbow'
    above_rows = [ptop - 6 - k * lp for k in range(int((ptop - 6 - frame_top - 6) / lp) + 1)]
    pending_above = []

    def text_of(b):
        it = b['it']
        return ('%s %s' % (it['tag'], it['name'])) if it.get('tag') else it['name']

    def ok_box(r, lx_, ly0, ly1):
        if r[0] < 2 or r[2] > W - 2 or r[1] < frame_top + 2 or r[3] > H - 2:
            return False
        if r[0] < ax + 2 and r[1] < sy(ticks[0]) + 8 and r[3] > sy(ticks[-1]) - 8:
            return False                   # the y tick column stays clear
        if any(_hit(r, q) for q in labs) or any(_hit(r, q, 0.2, 0.5) for q in obst):
            return False
        if any(_vcross(L[0], L[1], L[2], r) for L in leads if L[3] == 'v'):
            return False
        if any(_hcross(L[1], L[0], L[2], r) for L in leads if L[3] == 'h'):
            return False
        if any(_vcross(lx_, ly0, ly1, q) for q in labs):
            return False
        return True

    # clusters above the axis: labels right aligned at a column left of their bars, stacked from the top; the bar
    # furthest right takes the top row, so the elbow leaders nest and never cross
    clusters = {}
    cum_ = 0.0
    for b in bars:
        mid_v = cum_ + b['it']['volume'] / 2
        cum_ += b['it']['volume']
        if b['it'].get('up'):
            clusters.setdefault(b['it']['up'], []).append(b)
            continue
        for k_, (v0, v1) in enumerate(spec.get('up_bands', [])):
            if v0 <= mid_v <= v1 and b['it']['cost'] <= 0 and len(clusters.get(k_ + 1, [])) < spec.get('up_max', 5):
                clusters.setdefault(k_ + 1, []).append(b)
    done_up = set()
    for cid in sorted(clusters):
        cb = sorted(clusters[cid], key=lambda b: -(b['x0'] + b['x1']))
        col = min((b['x0'] + b['x1']) / 2 for b in cb) - spec.get('up_gap', 8)
        ry = frame_top + 8 + lp / 2
        for b in cb:
            s = text_of(b)
            ls_ = U.wrap(job, s, spec.get('up_wrap', 150), fs)
            hh = len(ls_) * lp
            wv = max(tw(job, l, fs) for l in ls_) + 2
            lx_ = (b['x0'] + b['x1']) / 2
            r = (col - wv, ry - lp / 2 + 0.4, col, ry - lp / 2 + hh - 0.4)
            while any(_hit(r, q) for q in labs) or any(_vcross(L[0], L[1], L[2], r) for L in leads if L[3] == 'v'):
                ry += lp
                r = (col - wv, ry - lp / 2 + 0.4, col, ry - lp / 2 + hh - 0.4)
            if r[3] > row_y - 7 or r[0] < 2:   # stacked labels stop above the row of x numbers
                break
            labs.append(r)
            ly_ = ry + (len(ls_) - 1) * lp
            lines(job, ls_, col, ry - lp / 2, fs, INK, align='r', valign='top', key='lab', pitch=lp)
            ye_ = end_y(lx_, b['top'] - 0.3)
            polyline(job, [(col + 1, ly_), (lx_, ly_), (lx_, ye_)], '404040', 0.4, key='lead')
            leads.append((col + 1, ly_, lx_, 'h')); leads.append((lx_, ly_, ye_, 'v'))
            done_up.add(id(b))
            ry += hh
    job.f3_up = (len(done_up), sum(len(v) for v in clusters.values()))
    for b in bars:
        if id(b) in done_up:
            continue
        s = text_of(b)
        wv = tw(job, s, fs) + 2
        lx_ = min(max((b['x0'] + b['x1']) / 2, b['x0'] + 0.6), b['x1'] - 0.6)
        placed = False
        if b['it']['cost'] <= 0:
            for ry in reversed(rows_lo):
                if ry - lp / 2 < b['bot'] + 4:
                    break
                for al in ('l', 'r'):
                    x_l = lx_ - 3 if al == 'l' else lx_ + 3 - wv
                    r = (x_l, ry - lp / 2 + 0.4, x_l + wv, ry + lp / 2 - 0.4)
                    if ok_box(r, lx_, b['bot'] + 0.5, r[1]):
                        labs.append(r)
                        leads.append((lx_, b['bot'] + 0.5, r[1], 'v'))
                        tx(job, s, r[0] + 1, ry, fs, INK, key='lab')
                        polyline(job, [(lx_, b['bot'] + 0.5), (lx_, r[1])], '404040', 0.4, key='lead')
                        placed = True
                        break
                if placed:
                    break
        if not placed:
            pending_above.append((b, s, wv, lx_))
    # second pass: labels with no straight spot try a leader that turns right, last bar first
    still = []
    for b, s, wv, lx_ in reversed(pending_above):
        if b['it']['cost'] <= 0 and _place_elbow(job, b, s, wv, lx_, rows_lo, ok_box, labs, leads, fs, lp, W):
            continue
        still.append((b, s, wv, lx_))
    pending_above = still[::-1]
    # labels above the zero line
    if elbow:
        xr_ = spec.get('elbow_x', W * 0.36)
        k = 0
        for b, s, wv, lx_ in reversed(pending_above):
            done = False
            while k < len(above_rows) and not done:
                ry = above_rows[::-1][k] if False else above_rows[len(above_rows) - 1 - k]
                k += 1
                if lx_ > xr_ + 4:
                    r = (xr_ - wv, ry - lp / 2 + 0.4, xr_, ry + lp / 2 - 0.4)
                    if ok_box(r, lx_, ry, b['top']):
                        labs.append(r)
                        leads.append((xr_ + 1, ry, lx_, 'h')); leads.append((lx_, ry, b['top'], 'v'))
                        tx(job, s, r[0] + 1, ry, fs, INK, key='lab')
                        polyline(job, [(xr_ + 1, ry), (lx_, ry), (lx_, end_y(lx_, b['top'] - 0.3))], '404040', 0.4,
                                 key='lead')
                        done = True
            if not done:
                _place_above_vertical(job, b, s, wv, lx_, above_rows, ok_box, labs, leads, fs, lp)
    else:
        for b, s, wv, lx_ in reversed(pending_above):
            _place_above_vertical(job, b, s, wv, lx_, above_rows, ok_box, labs, leads, fs, lp)
    job.f3_unplaced = sum(1 for b in bars) - len(labs)
    for t, xx, xl, nw, yy, col, r in nums:
        tx(job, '%g' % t, xl if t == 0 else xx, yy, 5.5, col, align='l' if t == 0 else 'c', key='xnum')
    # ---------------------------------------------------------------- furniture
    if rl:
        for k, l in enumerate(rl):
            last = k == len(rl) - 1 and len(rl) > 1
            tx(job, l, W - 4, rlr[1] + 6 + k * rlp, 7.5, '595959' if last else blue, not last, align='r', key='rl')
    if spec.get('key'):
        for k, l in enumerate(spec['key']):
            tx(job, l, W - 6 - kw_, ky0 + 5 + k * kp, 6.5, INK, key='key')
    if spec.get('corner'):
        box(job, (W - 44, frame_top + 3, 40, 15), None, 'A6A6A6', 0.6, key='corner')
        tx(job, spec['corner'], W - 24, frame_top + 10.5, 11, '595959', align='c', key='corner')
    if cm:
        x0, y0_, x1, y1 = cmr
        C.rect(job, (x0, y0_, x1 - x0, 14), '00A0E3', 'cm', kind='fill')
        box(job, (x0, y0_, x1 - x0, y1 - y0_), 'FFFFFF', '00A0E3', 1.0, key='cm')
        C.rect(job, (x0, y0_, x1 - x0, 14), '00A0E3', 'cm', kind='fill')
        tx(job, cm.get('title', 'Comments'), x0 + 8, y0_ + 7, 7, 'FFFFFF', True, key='cm')
        yy = y0_ + 19
        for ls in cm_ls:
            circle(job, x0 + 7, yy + 3.6, 1.2, '262626', key='cm')
            lines(job, ls, x0 + 12, yy, 7, '262626', key='cm')
            yy += len(ls) * U.pitch(job, 7) + 3


def _place_above_vertical(job, b, s, wv, lx_, rows, ok_box, labs, leads, fs, lp):
    for ry in rows:
        if ry + lp / 2 > b['top'] - 3:
            continue
        for al in ('r', 'l'):
            x_l = lx_ + 3 - wv if al == 'r' else lx_ - 3
            r = (x_l, ry - lp / 2 + 0.4, x_l + wv, ry + lp / 2 - 0.4)
            if ok_box(r, lx_, r[3], b['top']):
                labs.append(r)
                leads.append((lx_, r[3], b['top'], 'v'))
                tx(job, s, r[0] + 1, ry, fs, INK, key='lab')
                polyline(job, [(lx_, r[3]), (lx_, job.f3_end_y(lx_, b['top'] - 0.3))], '404040', 0.4, key='lead')
                return True
    return False


def _place_elbow(job, b, s, wv, lx_, rows, ok_box, labs, leads, fs, lp, W):
    """a leader that drops from the bar, then turns right to a label further along the row."""
    for ry in rows:
        if ry - lp / 2 < b['bot'] + 4:
            continue
        for dx in (8, 16, 28, 44, 64, 90, 120):
            x_l = lx_ + dx
            r = (x_l, ry - lp / 2 + 0.4, x_l + wv, ry + lp / 2 - 0.4)
            if not ok_box(r, lx_, b['bot'] + 0.5, ry):
                continue
            # the turn must not cross a vertical leader or a label
            if any(lx_ < L[0] < x_l and min(L[1], L[2]) < ry < max(L[1], L[2]) for L in leads if L[3] == 'v'):
                continue
            if any(_hcross(ry, lx_, x_l, q) for q in labs):
                continue
            labs.append(r)
            leads.append((lx_, b['bot'] + 0.5, ry, 'v')); leads.append((lx_, ry, x_l, 'h'))
            tx(job, s, r[0] + 1, ry, fs, INK, key='lab')
            polyline(job, [(lx_, b['bot'] + 0.5), (lx_, ry), (x_l - 0.5, ry)], '404040', 0.4, key='lead')
            return True
    return False
