"""F2 bar panels: likert_panels (like 22), sorted_bars_by_era (37), winners_link (39), cascade_panels (50)."""
import common as C
from like_f2_util import (sty, pen, T, TL, W, tw, lh, poly, outline, box, ln, head, arrow, fmt, runs, curve, pct_text,
                          grad, pill, rich_wrap, loop_ring, page_job, source_front, Wbal)

S = 'Source: sample data to show the form'


# ============================================================================================ likert_panels (like 22)
def _ink(fill):
    """white or near black on a segment, whichever reads better on the colour the segment is drawn in (brand shade)."""
    f = C.CS.colour(fill) if C.CS.ACTIVE.get('brand') else fill
    return 'FFFFFF' if C.CS.contrast('FFFFFF', f) >= C.CS.contrast('1A1A1A', f) else '1A1A1A'


def draw_likert_panels(job, spec):
    """panels [names], questions [text], answers [names, last may be N/A], values [panel][question][share per answer],
    rings [{panel, question, from, to}], axis_title. Side by side panels of 100% bars, one bar per question, italic
    questions at left, a header with a rule over each panel, and a legend in columns at the bottom."""
    Wd, H = job.w_pt, job.h_pt
    panels, qs, ans, V = spec['panels'], spec['questions'], spec['answers'], spec['values']
    cols = spec.get('colors', ['9B2D25', 'B3706A', 'E4E4E4', 'C3E5CA', '8EC69E', '7F7F7F'])
    # the answers are a diverging scale (against, neutral, in favour); a trailing N/A stays outside it in grey
    n_scale = len(spec['answers']) - (1 if spec['answers'][-1].strip().lower() in ('n/a', 'na', "don't know", 'no answer') else 0)
    C.CS.declare(cols[:n_scale], 'diverging')
    acc = spec.get('accent', '1E7B55')
    s_h, s_q, s, s_ax, s_leg = (sty(job, spec.get('head_size', 12.5), bold=True), sty(job, spec.get('q_size', 10.5), italic=True),
                                sty(job, spec.get('val_size', 9.5)), sty(job, spec.get('ax_size', 10)), sty(job, spec.get('leg_size', 9.5)))
    qw = spec.get('question_width', Wd * 0.165)
    npn = len(panels)
    gap = Wd * 0.045
    pw = (Wd - qw - 8 - gap * (npn - 1)) / npn
    pxs = [qw + 8 + (pw + gap) * i for i in range(npn)]
    # legend: column major, 2 rows
    nrow = 2
    ncol = (len(ans) + nrow - 1) // nrow
    colw = []
    for c in range(ncol):
        names = ans[c * nrow:(c + 1) * nrow]
        colw.append(max(tw(a, s_leg) for a in names) + 22)
    leg_w = sum(colw)
    rowp = max(15.0, C._sz(s_leg) * 1.7)      # legend rows a little apart, so two names never read as one wrapped label
    leg_y = H - nrow * rowp - 1
    lx = pxs[0] + (pxs[-1] + pw - pxs[0]) / 2 - leg_w / 2
    for kk, a in enumerate(ans):
        c, r = divmod(kk, nrow)
        xx = lx + sum(colw[:c])
        yy = leg_y + r * rowp
        box(job, (xx, yy + 1, 12, 11), cols[kk % len(cols)], pen('A6A6A6', 0.5), 'legend')
        T(job, a, xx + 16, yy + 6.5, s_leg, align='l', valign='middle', key='legend')
    yax = leg_y - 8 - lh(s_ax)
    ytick = yax - 6 - lh(s)
    yb = ytick - 4
    y0 = 0
    if spec.get('top_note'):
        sn = sty(job, 9, bold=True, color=spec.get('note_color', 'E46C0A'))
        nw = Wd * 0.86
        box(job, ((Wd - nw) / 2, 0, nw, 13), spec.get('note_fill', 'FFF2B3'), pen('E8D27A', 0.6), 'topnote')
        T(job, spec['top_note'], Wd / 2, 6.5, sn, align='c', valign='middle', key='topnote')
        y0 = 22
    yt = y0 + lh(s_h) + 22
    n = len(qs)
    pitch = (yb - yt) / n
    bh = pitch * 0.62
    # the question column widens (to a quarter of the page) until every question fits its row
    while qw < Wd * 0.26 and max(len(W(job, q, qw - 6, s_q)) for q in qs) * lh(s_q) > pitch - 4:
        qw += 6
        pw = (Wd - qw - 8 - gap * (npn - 1)) / npn
        pxs = [qw + 8 + (pw + gap) * i for i in range(npn)]
    for p, px in enumerate(pxs):
        T(job, panels[p], px + pw / 2, y0, s_h, align='c', valign='top', key='head')
        ln(job, [(px - 6, y0 + lh(s_h) + 6), (px + pw + 4, y0 + lh(s_h) + 6)], pen(acc, 2.0), 'rule')
        gp = pen('A6A6A6', 0.75)
        ln(job, [(px, yt), (px, yb)], gp, 'axis')
        for i in range(n + 1):
            ln(job, [(px - 3, yt + pitch * i), (px, yt + pitch * i)], gp, 'tick')
        for t in range(0, 101, 20):
            T(job, str(t), px + pw * t / 100.0, yb + 4, s, align='c', valign='top', key='xtick')
        T(job, spec.get('axis_title', '% respondents'), px + pw, yax, s_ax, align='r', valign='top', key='axtitle')
        for i in range(n):
            vals = V[p][i]
            tot = float(sum(vals)) or 1
            cy = yt + pitch * (i + 0.5)
            x = px
            for kk, v in enumerate(vals):
                w = pw * v / tot
                col = cols[kk % len(cols)]
                box(job, (x, cy - bh / 2, w, bh), col, pen('FFFFFF', 0.5) if w > 1.5 else None, 'seg')
                lab = '%g' % v
                need = tw(lab, s) + 4
                if w >= need or (kk < len(vals) - 1 and v > 0 and w >= tw(lab, s.but(bold=True)) + 6):   # a value only inside a segment it fits
                    T(job, lab, x + w / 2, cy, s.but(color=_ink(col)), align='c', valign='middle', key='val')
                elif kk == len(vals) - 1:
                    # a sliver at the end (N/A): its value stands just past the 100 line, clear of the bar
                    T(job, lab, px + pw + 3, cy, s, align='l', valign='middle', key='val')
                x += w
    for i, q in enumerate(qs):
        cy = yt + pitch * (i + 0.5)
        TL(job, W(job, q, qw - 6, s_q)[:6], qw / 2, cy, s_q, align='c', valign='middle', key='q')
    for rg in spec.get('rings', []):
        p, i, a, b = rg['panel'], rg['question'], rg['from'], rg['to']
        vals = V[p][i]
        tot = float(sum(vals)) or 1
        xa = pxs[p] + pw * sum(vals[:a]) / tot
        xb = pxs[p] + pw * sum(vals[:b + 1]) / tot
        cy = yt + pitch * (i + 0.5)
        wa = pw * vals[a] / tot
        xa += wa * 0.06
        xb -= 6                                  # stay clear of a small end box (N/A) at 100
        loop_ring(job, xa, xb, cy, max(bh * 0.42, lh(s) + 12), 'E36C0A', 1.7, -2.0, 'ring')   # clear of the values


EX_LIKERT = dict(
    title='Residents back the scheme', subtitle='Answers by area', source=S,
    top_note='Results come from an open online survey and may carry self-selection bias. Repeat answers taken out.',
    panels=['Whole city', 'North area', 'South area'],
    questions=['Q: I would back removing all old cars from streets no matter where they go.',
               'Q: I would back removing old cars if none or only a few are scrapped.',
               'Q: If asked, I would let the city place a pickup point on my land.'],
    answers=['Strongly disagree', 'Disagree', 'Neutral', 'Agree', 'Strongly agree', 'N/A'],
    values=[[[27, 26, 13, 20, 13, 1], [5, 11, 13, 36, 33, 2], [15, 16, 23, 25, 17, 4]],
            [[33, 28, 9, 14, 14, 2], [4, 10, 13, 38, 33, 2], [23, 12, 16, 32, 14, 3]],
            [[25, 19, 16, 19, 18, 3], [9, 4, 15, 34, 35, 3], [13, 17, 21, 26, 21, 2]]],
    rings=[dict(panel=p, question=q, **{'from': 3, 'to': 4}) for p in range(3) for q in (1, 2)],
    axis_title='% respondents')


# ============================================================================================ sorted_bars_by_era (like 37)
def draw_sorted_bars_by_era(job, spec):
    """eras: [{name, period, values, market}], heading, pos_label, neg_label, winners_label, market_label.
    Per era a column of sorted thin bars on one axis (positive red to the right, negative grey to the left), a wave
    through the eras for the market, a red circle with the share of winners and a dark circle with the market growth."""
    Wd, H = job.w_pt, job.h_pt
    eras = spec['eras']
    red, grey, dark = spec.get('accent', 'CC0000'), spec.get('grey', '8C8C8C'), '333333'
    n = len(eras)
    s_head = sty(job, 11, bold=True)
    s_era = sty(job, 10.5, bold=True, color=red)
    s_per = sty(job, 10.5, bold=True)
    s_lab = sty(job, 8.5, color=red)
    s_neg = sty(job, 8.5)
    y = 0
    if spec.get('heading'):
        T(job, spec['heading'].upper(), Wd / 2, 0, s_head, align='c', valign='top', key='head')
        y = lh(s_head) + 2
        ln(job, [(0, y), (Wd, y)], pen('000000', 0.6), 'rule')
        y += 6
    lm, rm = Wd * 0.035, Wd * 0.012
    gw = (Wd - lm - rm) / n
    names = [W(job, e['name'].upper(), gw * 0.94, s_era)[:2] for e in eras]
    nl = max(len(x) for x in names)
    for k, e in enumerate(eras):
        cx = lm + gw * (k + 0.5)
        TL(job, names[k], cx, y, s_era, align='c', valign='top', key='era')
        T(job, e.get('period', ''), cx, y + nl * lh(s_era) + 3, s_per, align='c', valign='top', key='period')
    yt = y + nl * lh(s_era) + 3 + lh(s_per) + 14
    r = min(40, gw * 0.32) * spec.get('disc_scale', 1.0)
    cyc = H - r - 4
    yb = cyc - r * 0.82
    for k in range(1, n):
        x = lm + gw * k
        ln(job, [(x, y - 2), (x, H)], pen('404040', 0.6, 'dash'), 'sep')
    maxp = max([v for e in eras for v in e['values'] if v > 0] or [1])
    maxn = max([-v for e in eras for v in e['values'] if v < 0] or [1])
    kk = min(gw * 0.5 / maxp, gw * 0.3 / maxn)
    axes, splits = [], []
    fill = min(spec.get('bar_fill', 0.78), 0.78)       # a bar is at most 78% of its row when the brands are few
    for k, e in enumerate(eras):
        ax = lm + gw * k + gw * 0.38
        axes.append(ax)
        vals = sorted(e['values'], reverse=True)
        m = len(vals)
        p = (yb - yt) / m
        # many brands: the bars nearly touch, as a distribution (the liked page); few brands: inside the bar caps
        th_ = p - 1.2 if p < 9 else min(max(p * min(fill, 0.74), 10.1), p * 0.79, 0.3 * 72)
        for i, v in enumerate(vals):
            yy = yt + p * i + (p - th_) / 2
            if v >= 0:
                box(job, (ax, yy, v * kk, th_), red, None, 'bar')
            else:
                box(job, (ax + v * kk, yy, -v * kk, th_), grey, None, 'bar')
        splits.append(yt + p * sum(1 for v in vals if v >= 0))
        ln(job, [(ax, yt), (ax, yb)], pen('000000', 0.9), 'axis')
    # wave: through the point on each axis where the winners end (as the liked page), or by the market numbers
    if spec.get('wave', 'split') == 'split':
        pts = [(axes[k], splits[k]) for k in range(n)]
    else:
        mk = [e.get('market', 0) for e in eras]
        mx = max(abs(v) for v in mk) or 1
        pts = [(axes[k], yt + (yb - yt) * (0.62 + 0.3 * mk[k] / mx)) for k in range(n)]
    if n >= 2:
        last = pts[-1]
        prev = pts[-2]
        pts.append((last[0] + gw * 0.27, last[1] + (last[1] - prev[1]) * 0.35))
        curve(job, pts, pen(red, 1.4), 'wave')
    # side labels
    pl = spec.get('pos_label', 'Positive growth')
    w1 = pl.split(' ')
    T(job, w1[0], axes[0] - 8, yt - 6, s_lab, align='r', valign='baseline', key='poslab')
    if len(w1) > 1:
        T(job, ' '.join(w1[1:]), axes[0] - 8, yt - 6 + lh(s_lab), s_lab, align='r', valign='baseline', key='poslab')
    arrow(job, (axes[0], yt - 9), (axes[0] + gw * 0.45, yt - 9), red, 1.0, 5, 'posarrow')
    ng = spec.get('neg_label', 'Negative growth').split(' ')
    TL(job, [ng[0], ' '.join(ng[1:])] if len(ng) > 1 else ng, 2, yb - 4, s_neg, align='l', valign='bottom', key='neglab')
    arrow(job, (axes[0], yb + 3), (4, yb + 3), '000000', 1.0, 5, 'negarrow')
    # circles
    wl = spec.get('winners_label', '% winners')
    cx0 = axes[0] + gw * 0.24
    size = 13
    while size > 8 and tw(wl, sty(job, size, bold=True)) > cx0 - r - 8:
        size -= 0.5
    T(job, wl, 1, cyc + 2, sty(job, size, bold=True, color=red), align='l', valign='middle', key='winlab')
    ml = spec.get('market_label')
    if ml:
        sm = sty(job, 9)
        TL(job, W(job, ml, cx0 - r - 6, sm)[:2], 1, cyc + 11, sm, align='l', valign='top', key='mktlab')
    for k, e in enumerate(eras):
        cx = axes[k] + gw * 0.24
        _rim_disc(job, cx, cyc, r, red, 3.2, 'win')
        win = 100.0 * sum(1 for v in e['values'] if v > 0) / max(1, len(e['values']))
        pct_text(job, '%.0f' % win, cx - 1, cyc, r * 0.6, r * 0.32, 'FFFFFF', key='win')
        if e.get('market') is not None:
            r2 = r * 0.42
            mx_, my_ = cx + r * 0.82, cyc + r * 0.56
            my_ = min(my_, H - r2 - 1.5)
            _rim_disc(job, mx_, my_, r2, dark, 2.4, 'mkt')
            pct_text(job, '%+.0f' % e['market'], mx_, my_, r2 * 0.62, r2 * 0.4, 'FFFFFF', key='mkt')


def _rim_disc(job, cx, cy, r, fill, rim, key):
    """disc with a white rim and a hairline grey edge outside it (stands in for the lifted look, no shadow)."""
    R = r + rim
    C.oval(job, (cx - R - 0.7, cy - R - 0.7, 2 * R + 1.4, 2 * R + 1.4), 'C8C8C8', key)
    C.oval(job, (cx - R, cy - R, 2 * R, 2 * R), 'FFFFFF', key)
    C.oval(job, (cx - r, cy - r, 2 * r, 2 * r), fill, key)


def _vals(npos, nneg, pmax, nmax, kp=1.6, kn=1.4):
    """made-up sorted values: npos positives falling from pmax towards 0, nneg negatives falling to -nmax."""
    pos = [round(0.3 + (pmax - 0.3) * (1 - i / float(max(1, npos))) ** kp, 1) for i in range(npos)]
    neg = [round(-0.2 - (nmax - 0.2) * ((i + 1) / float(max(1, nneg))) ** kn, 1) for i in range(nneg)]
    return pos + neg


EX_ERA_BARS = dict(
    title='Growth stays split by brand', subtitle='Sales growth of selected brands by era, %', source=S,
    heading='Sales growth of selected brands by era',
    eras=[dict(name='Early expansion and wider reach', period='1995-2006', values=_vals(38, 7, 19, 4.5, 2.6), market=6),
          dict(name='Downturn', period='2007-2008', values=_vals(14, 27, 14, 10, 2.4, 1.6), market=-4),
          dict(name='Asia boom', period='2009-2013', values=_vals(42, 3, 22, 5, 2.8), market=8),
          dict(name='Reset', period='2014-2015', values=_vals(21, 20, 11, 8, 2.2, 1.6), market=-2),
          dict(name='New phase', period='2015-2016E', values=_vals(27, 14, 12, 6, 2.4, 1.6), market=4)],
    pos_label='Positive growth', neg_label='Negative growth', winners_label='% winners',
    market_label='Global market growth')


# ============================================================================================ winners_link (like 39)
def draw_winners_link(job, spec):
    """left {title, subtitle, values}, right {title, subtitle, values}, link_text, winners_label, pos_label, neg_label.
    Two sorted bar panels; a shaded band ties the left panel's winners to the right panel, a big circle names the link,
    a circle under each axis gives the share of winners."""
    Wd, H = job.w_pt, job.h_pt
    red, grey, band = spec.get('accent', 'CC0000'), spec.get('grey', '808080'), spec.get('band', 'F4D6D6')   # a light tint
    s_t, s_s = sty(job, 12.5, bold=True), sty(job, 8, bold=True)
    L, R = spec['left'], spec['right']
    pan = [(Wd * 0.035, Wd * 0.48), (Wd * 0.54, Wd * 0.985)]
    for (x0, x1), P in zip(pan, (L, R)):
        cx = (x0 + x1) / 2
        T(job, P.get('title', '').upper(), cx, 0, s_t, align='c', valign='top', key='head')
        T(job, P.get('subtitle', '').upper(), cx, lh(s_t), s_s, align='c', valign='top', key='sub')
        ln(job, [(x0, lh(s_t) + lh(s_s) + 2), (x1, lh(s_t) + lh(s_s) + 2)], pen('000000', 0.75), 'rule')
    yt = lh(s_t) + lh(s_s) + 18
    rc = 29
    cyc = H - rc - 4
    yb = cyc - rc - 12
    axl, axr = Wd * 0.243, Wd * 0.773
    lv = sorted(L['values'], reverse=True)
    rv = sorted(R['values'], reverse=True)
    pl = (yb - yt) / len(lv)
    pr = (yb - yt) / len(rv)
    kl = min(Wd * 0.17 / max(max(lv), 1e-9), Wd * 0.157 / max(-min(min(lv), -1e-9), 1e-9))
    kr = min(Wd * 0.155 / max(max(rv), 1e-9), Wd * 0.075 / max(-min(min(rv), -1e-9), 1e-9))
    pos = [v for v in lv if v > 0]
    # band polygon: tips of the left winners, then the right panel's left edge, back along the bottom
    pts = []
    for i, v in enumerate(pos):
        x = axl + v * kl
        pts += [(x, yt + pl * i), (x, yt + pl * (i + 0.9))]
    pts.append((axr, yt))
    rside = []
    for j, v in enumerate(rv):
        x = axr + min(0, v * kr)
        rside += [(x, yt + pr * j), (x, yt + pr * (j + 0.9))]
    poly(job, [pts[0]] + [(axr, yt)] + rside + list(reversed(pts[1:-1])), band, None, 'band')
    for P, vals, ax, p, k in ((L, lv, axl, pl, kl), (R, rv, axr, pr, kr)):
        th_ = min(p * 0.78, 0.3 * 72)                    # inside the bar caps, however few the brands
        for i, v in enumerate(vals):
            yy = yt + p * i + (p * 0.9 - th_) / 2
            if v >= 0:
                box(job, (ax, yy, v * k, th_), red, pen('FFFFFF', 0.4), 'bar')
            else:
                box(job, (ax + v * k, yy, -v * k, th_), grey, pen('FFFFFF', 0.4), 'bar')
        ln(job, [(ax, yt), (ax, yb)], pen('000000', 1.0), 'axis')
    # big circle
    lt = spec.get('link_text', 'Winners only').upper()
    sb = sty(job, spec.get('link_size', 17), bold=True, color='FFFFFF')
    lines = W(job, lt, Wd * 0.15, sb)
    rr = max(max(tw(l, sb) for l in lines) / 2 + 14, len(lines) * lh(sb) / 2 + 16, (axr - axl) * 0.225)
    bcx = (axl + Wd * 0.17 * 0.3 + axr) / 2 + 2
    bcy = max(yt + rr + 6, yt + (yb - yt) * 0.4)
    _rim_disc(job, bcx, bcy, rr, red, 4.5, 'link')
    TL(job, lines, bcx, bcy, sb, align='c', valign='middle', key='link')
    # side labels
    sl = sty(job, 8.5, color=red)
    T(job, spec.get('pos_label', 'Positive change'), axl - 8, yt - 7, sl, align='r', valign='middle', key='poslab')
    arrow(job, (axl, yt - 7), (axl + Wd * 0.088, yt - 7), red, 0.9, 4.5, 'posarrow')
    ng = spec.get('neg_label', 'Negative change').split(' ')
    TL(job, [ng[0], ' '.join(ng[1:])] if len(ng) > 1 else ng, Wd * 0.02, yb + 2, sty(job, 8.5), align='l', valign='bottom',
       key='neglab')
    arrow(job, (axl, yb + 6), (Wd * 0.083, yb + 6), '000000', 0.9, 4.5, 'negarrow')
    for ax, vals in ((axl, lv), (axr, rv)):
        _rim_disc(job, ax, cyc, rc, red, 3.0, 'win')
        win = 100.0 * sum(1 for v in vals if v > 0) / max(1, len(vals))
        pct_text(job, '%.0f' % win, ax, cyc, 15, 9, 'FFFFFF', key='win')
    T(job, spec.get('winners_label', '% winners'), axl - rc - 14, cyc - 3, sty(job, 13, bold=True, color=red), align='r',
      valign='middle', key='winlab')


def _spread(n, hi, lo, k=1.5, seed=0):
    out = []
    for i in range(n):
        t = i / max(1, n - 1)
        v = hi - (hi - lo) * (t ** (1.0 / k))
        out.append(round(v + ((i * 7 + seed) % 3 - 1) * 0.2, 1))
    return sorted(out, reverse=True)


EX_WIN = dict(
    title='Growth now costs more', subtitle='Change by brand', source=S,
    left=dict(title='Sales change', subtitle='(selected brands | 2013-2016E growth)',
              values=_spread(27, 24, 1.0, 1.6) + [-0.3, -1.2, -1.6, -2.8, -3.4, -3.9, -4.1, -4.5, -4.9, -6.1, -6.5, -7.0, -7.4,
                                                    -8.0, -8.6, -10.2, -11.8, -12.6, -22.0]),
    right=dict(title='Profit change', subtitle='(sales winners | 2013-2016E change, pts)',
               values=[12.0, 4.4, 3.0, 2.9, 2.2, 1.4, 1.2, 0.9, 0.9, 0.7, 0.7, 0.4, 0.2, 0.1, -0.1, -0.2, -0.2, -0.3, -0.5,
                       -0.6, -0.6, -0.7, -1.1, -1.4, -1.5, -1.5, -1.5, -1.7, -1.9, -2.3, -2.4, -2.6, -2.6, -3.1, -3.3,
                       -3.4, -5.6]),
    link_text='Sales winners only', winners_label='% winners', pos_label='Positive change', neg_label='Negative change')


# ============================================================================================ cascade_panels (like 50)
def _title_lines(job, lines, x, y, size):
    """lines = [[(text, bold), ...], ...] drawn as mixed runs, y = top."""
    s0 = sty(job, size)
    for i, parts in enumerate(lines):
        base = y + C.metrics(s0)[1] + i * lh(s0)
        runs(job, [(t, sty(job, size, bold=b)) for t, b in parts], x, base, align='l', key='ptitle')


def _insight_panel(job, P, Wd, H):
    """dark panel at the right with white bullets; one bullet may hold a big number inline. Returns the width left.
    P['bleed']: the panel runs the full slide height to the right slide edge (as the liked page); give a short title."""
    if P.get('bleed'):
        jb = page_job(job)
        ox = job.ox / float(C.EMU_PT)
        SW, SH = jb.w_pt, jb.h_pt
        px = SW * P.get('page_x', 0.72)
        left = px - ox
        job = jb
        Wd, H = SW, SH
        pw = Wd - px
        sh = box(job, (px, 0, pw, H), '0B1F4D', None, 'panel')
        grad(sh, [(0, '07193D'), (0.55, '0C2463'), (1, '1E3FB8')], 60)
        m = pw * 0.1
        ln(job, [(px + m, H * 0.17), (Wd - m, H * 0.17)], pen('8A9BC4', 0.75), 'prule')
        ln(job, [(px + m, H * 0.93), (Wd - m, H * 0.93)], pen('8A9BC4', 0.75), 'prule')
        ret = left - 14
        mid = 0.55
    else:
        pw = Wd * P.get('width', 0.29)
        px = Wd - pw
        sh = box(job, (px, -0.5, pw + 0.5, H + 1), '0B1F4D', None, 'panel')
        grad(sh, [(0, '07193D'), (0.55, '0C2463'), (1, '1E3FB8')], 60)
        m = pw * 0.1
        ln(job, [(px + m, H * 0.13), (Wd - m, H * 0.13)], pen('8A9BC4', 0.75), 'prule')
        ln(job, [(px + m, H * 0.955), (Wd - m, H * 0.955)], pen('8A9BC4', 0.75), 'prule')
        ret = px - Wd * 0.035
        mid = 0.54
    size = P.get('size', 12)
    st_ = sty(job, size, color='FFFFFF')
    sbig = sty(job, size * 2.2, bold=True, color='FFFFFF')
    tx = px + m + 12
    tw_ = Wd - m - tx
    blocks = []
    for b in P['bullets']:
        if isinstance(b, str):
            b = dict(text=b)
        lines = []                                  # (kind, content) kind = 'l' plain line or 'big' (big, rest)
        if b.get('big'):
            for l in W(job, b.get('text', ''), tw_, st_):
                lines.append(('l', l))
            wb = tw(b['big'] + ' ', sbig)
            words = b.get('after', '').split()
            first = ''
            while words and tw((first + ' ' + words[0]).strip(), st_) <= tw_ - wb:
                first = (first + ' ' + words.pop(0)).strip()
            lines.append(('big', (b['big'], first)))
            if words:
                for l in W(job, ' '.join(words), tw_, st_):
                    lines.append(('l', l))
        else:
            for l in W(job, b['text'], tw_, st_):
                lines.append(('l', l))
        blocks.append(lines)
    hl = lambda kind: lh(sbig) * 0.92 if kind == 'big' else lh(st_)
    gap = lh(st_) * 0.9
    total = sum(hl(k) for bl in blocks for k, _ in bl) + gap * (len(blocks) - 1)
    y = H * mid - total / 2
    for bl in blocks:
        first = True
        for kind, c in bl:
            h = hl(kind)
            base = y + h * 0.78
            if first:
                C.oval(job, (px + m + 1, base - size * 0.42 - 1.8, 3.6, 3.6), 'FFFFFF', 'dot')
                first = False
            if kind == 'big':
                big, rest = c
                T(job, big, tx, base, sbig, align='l', valign='baseline', key='pbig')
                if rest:
                    T(job, rest, tx + tw(big + ' ', sbig), base, st_, align='l', valign='baseline', key='ptext')
            else:
                T(job, c, tx, base, st_, align='l', valign='baseline', key='ptext')
            y += h
        y += gap
    return ret


def draw_cascade_panels(job, spec):
    """rows [{name, left, right (None = NA)}], left_title / right_title ([[(text, bold)]] lines), pills [text per row],
    highlight (row index), pill_legend, total_name. Two cascading bar panels on one scale (each bar starts where the one
    above ended, a total bar at the bottom), row rules, one highlighted row, and a column of share pills."""
    Wd, H = job.w_pt, job.h_pt
    sp_ = spec.get('side_panel')
    if sp_:
        Wd = _insight_panel(job, sp_, Wd, H)
    navy, acc, bandc = spec.get('color', '0A1C2E'), spec.get('accent', '00A6F2'), spec.get('band', 'E6E6E6')
    f = spec.get('format', {'decimals': 0})
    rows = spec['rows']
    hl = spec.get('highlight')
    s_n, s_v, s_vo, s_p = sty(job, 10, bold=True), sty(job, 10, bold=True, color='FFFFFF'), sty(job, 10, bold=True), sty(job, 10, color='FFFFFF')
    ln(job, [(0, 0.5), (Wd, 0.5)], pen('404040', 0.75), 'toprule')
    pill_w, pill_h = Wd * 0.087, 0
    pcx = Wd - pill_w / 2 - 1
    if spec.get('pill_legend'):
        lp = spec.get('legend_pill', 'xx%')
        C.oval(job, (Wd - Wd * 0.058 - 1, 9, Wd * 0.058, 16), navy, 'legpill')
        T(job, lp, Wd - Wd * 0.029 - 1, 17, sty(job, 9, color='FFFFFF'), align='c', valign='middle', key='legpill')
        T(job, spec['pill_legend'], Wd - Wd * 0.058 - 14, 17, sty(job, 10), align='r', valign='middle', key='leg')
    ty = 32
    name_w = max([tw(r['name'], s_n) for r in rows] + [tw(spec.get('total_name', 'Total'), s_n)])
    lx, rx = max(Wd * 0.105, name_w + 12), Wd * 0.583
    _title_lines(job, spec.get('left_title', []), 0, ty, 11)
    _title_lines(job, spec.get('right_title', []), rx, ty, 11)
    yr = ty + 2 * lh(sty(job, 11)) + 4
    ln(job, [(0, yr), (Wd, yr)], pen('8C8C8C', 0.75), 'rule')
    n = len(rows) + 1
    pitch = (H - yr - 6) / n
    bh = pitch * 0.68
    totl = sum(r['left'] or 0 for r in rows)
    totr = sum(r['right'] or 0 for r in rows)
    k = min((rx - lx - Wd * 0.085) / max(totl, 1e-9), (pcx - pill_w / 2 - rx - Wd * 0.06) / max(totr, 1e-9))
    if hl is not None:
        box(job, (0, yr + pitch * hl, Wd, pitch), bandc, None, 'band')
    for i in range(1, n):
        ln(job, [(0, yr + pitch * i), (Wd, yr + pitch * i)], pen('BFBFBF', 0.75), 'rowrule')
    for ax in (lx, rx):
        ln(job, [(ax, yr + 3), (ax, H - 1)], pen('000000', 0.75), 'axis')
    for side, ax, key in (('left', lx, 'left'), ('right', rx, 'right')):
        cum = 0.0
        prev_end = None
        for i, r in enumerate(rows):
            cy = yr + pitch * (i + 0.5)
            v = r.get(side)
            col = acc if i == hl else navy
            x0 = ax + cum * k
            if v is None:                           # no figure: 'NA' beside the axis, clear of the connector
                T(job, 'NA', max(x0, prev_end[0] if prev_end else x0) + 7, cy, s_vo, align='l', valign='middle', key='val')
                continue
            w = v * k
            box(job, (x0, cy - bh / 2, max(w, 1.2), bh), col, None, 'bar')
            if prev_end is not None:
                ln(job, [(prev_end[0], prev_end[1]), (prev_end[0], cy - bh / 2)], pen('BFBFBF', 0.75), 'conn')
            prev_end = (x0 + w, cy + bh / 2)
            lab = fmt(v, f)
            need = tw(lab, s_v) + 6
            if i > 0 and w >= need:
                T(job, lab, x0 + w / 2, cy, s_v, align='c', valign='middle', key='val')
            else:                                   # a step too short for its figure: the figure after the bar
                T(job, lab, x0 + w + 4, cy, s_vo, align='l', valign='middle', key='val')
            cum += v
        cy = yr + pitch * (n - 0.5)
        tot = totl if side == 'left' else totr
        box(job, (ax, cy - bh / 2, tot * k, bh), navy, None, 'total')
        if prev_end is not None:
            ln(job, [(prev_end[0], prev_end[1]), (prev_end[0], cy - bh / 2)], pen('BFBFBF', 0.75), 'conn')
        T(job, fmt(tot, f), ax + tot * k + 4, cy, s_vo, align='l', valign='middle', key='val')
    for i, r in enumerate(rows):
        cy = yr + pitch * (i + 0.5)
        T(job, r['name'], 0, cy, s_n, align='l', valign='middle', key='name')
        pills = spec.get('pills') or []
        if i < len(pills) and pills[i] is not None:
            ph = min(pitch * 0.56, 20)
            C.oval(job, (pcx - pill_w / 2, cy - ph / 2, pill_w, ph), acc if i == hl else navy, 'pill')
            T(job, pills[i], pcx, cy, s_p, align='c', valign='middle', key='pill')
    T(job, spec.get('total_name', 'Total'), 0, yr + pitch * (n - 0.5), s_n, align='l', valign='middle', key='name')


EX_CASCADE = dict(
    title='Country D is a top exporter', subtitle='Output and exports by country, kt',
    source=S, pill_legend='Share of total exports', legend_pill='xx%',
    left_title=[[('Class A and B metal output by country,', True)], [('metal content,', True), (' kt, 2024', False)]],
    right_title=[[('Class A metal exports by country,', True)], [('metal content,', True), (' kt, 2024', False)]],
    rows=[dict(name='Country A', left=792, right=21), dict(name='Country B', left=446, right=None),
          dict(name='Country C', left=187, right=31), dict(name='Country D', left=168, right=142),
          dict(name='Country E', left=133, right=112), dict(name='Others', left=659, right=289)],
    pills=['2%', '0%', '7%', '26%', '17%', '47%'], highlight=3, total_name='Total', format=dict(decimals=0),
    side_panel=dict(bullets=[dict(text='Country D output of refined class A metal is serving more than', big='26%',
                                  after='of the world export market'),
                             'Country D exports today mainly go through the western market',
                             'Country A and Country B are large makers of lower grade metal (class B)']))


DRAW = {'likert_panels': draw_likert_panels, 'sorted_bars_by_era': draw_sorted_bars_by_era,
        'winners_link': draw_winners_link, 'cascade_panels': draw_cascade_panels}
EXAMPLES = {'likert_panels': EX_LIKERT, 'sorted_bars_by_era': EX_ERA_BARS, 'winners_link': EX_WIN,
            'cascade_panels': EX_CASCADE}
