"""F2 misc: drill_histogram (like 19), era_steps (35), era_columns (38), strip_columns (45), stacked_cost_curve (51)."""
import math
import common as C
import extra_kinds as K
from like_f2_util import (sty, pen, T, TL, W, tw, lh, poly, outline, box, ln, head, arrow, fmt, runs, curve, pct_text,
                          small_caps, small_caps_width, bezier_through, grad, pill,
                          banner, banner_height, hand_loop, brush_arrow, page_job, source_front, Wbal, loop_ring,
                          rough_arrow)

S = 'Source: sample data to show the form'
DOT = dict(color='262626', width_pt=0.9, dash='custom', dash_pattern=[1.0, 2.2])


# ============================================================================================ drill_histogram (like 19)
def _stack_panel(job, x0, x1, yt, yb, st_, cols, pct_axis, legend_cols, s_small):
    """one 100% column panel; returns (column left, column right, list of segment (y_top, y_bottom))."""
    s_ax = sty(job, 8)
    lab = [('%d%%' % t) if pct_axis else str(t) for t in range(0, 101, 20)]
    ax = x0 + max(tw(l, s_ax) for l in lab) + 6
    T(job, '%', ax - 30 if ax - 30 > x0 else x0, yt - 12, s_ax, align='l', valign='baseline', key='unit')
    gp = pen('808080', 0.75)
    ln(job, [(ax, yt), (ax, yb)], gp, 'axis')
    ln(job, [(ax, yb), (x1, yb)], gp, 'axis')
    sc = C.Scale(0, 100, yb, yt)
    for t, l in zip(range(0, 101, 20), lab):
        ln(job, [(ax - 3, sc(t)), (ax, sc(t))], gp, 'tick')
        T(job, l, ax - 5, sc(t), s_ax, align='r', valign='middle', key='axis')
    pw = x1 - ax
    cw = pw * 0.64
    cl = ax + pw * 0.55 - cw / 2
    segs = st_['segments']
    tot = float(sum(s['value'] for s in segs)) or 1
    y = yb
    out = []
    side_y = []
    for k, sg in enumerate(segs):
        h = (yb - yt) * sg['value'] / tot
        col = cols[k % len(cols)]
        box(job, (cl, y - h, cw, h), col, pen('8C8C8C', 0.5), 'seg')
        out.append((y - h, y))
        lines = sg.get('lines') or ['%g%%' % round(100 * sg['value'] / tot)]
        job._f2_labs = getattr(job, '_f2_labs', []) + [(cl + cw / 2, y - h / 2, max(tw(l, s_small) for l in lines),
                                                        len(lines) * lh(s_small))]
        bh = len(lines) * lh(s_small)
        if h >= bh + 4:
            TL(job, lines, cl + cw / 2, y - h / 2, s_small, align='c', valign='middle', key='seglab')
        else:
            # a segment too thin for its label: the label stands beside the column on one line, left of it (the drill
            # lines leave from the right); a tag on the segment only when there is no room beside it
            one = ' '.join(lines)
            if tw(one, s_small) + 6 > cl - ax - 4:
                one = lines[0]                    # no room for both: the count alone (its share is in the heading)
            if tw(one, s_small) + 6 <= cl - ax - 4:
                ys_ = y - h / 2
                if side_y:                       # labels beside the column keep one line apart
                    ys_ = min(ys_, side_y[-1] - lh(s_small))
                side_y.append(ys_)
                T(job, one, cl - 4, ys_, s_small, align='r', valign='middle', key='seglab')
            else:
                tw_ = max(tw(l, s_small) for l in lines) + 4
                box(job, (cl + cw / 2 - tw_ / 2, y - h / 2 - 5.5, tw_, 11), col, None, 'tag')
                TL(job, lines, cl + cw / 2, y - h / 2, s_small, align='c', valign='middle', key='seglab')
        y -= h
    if st_.get('total_label'):
        top_h = (yb - yt) * segs[-1]['value'] / tot
        T(job, st_['total_label'], cl + cw / 2, yt - 3, s_small, align='c',
          valign='baseline', key='tot')
    TL(job, W(job, st_.get('label', ''), pw * 1.0, s_small), cl + cw / 2, yb + 5, s_small, align='c', valign='top', key='cat')
    # legend under the label, reversed (top segment first), column major
    nlab = len(W(job, st_.get('label', ''), pw * 1.0, s_small))
    ly = yb + 9 + nlab * lh(s_small)
    names = list(reversed([(s['name'], cols[k % len(cols)]) for k, s in enumerate(segs)]))
    rows = (len(names) + legend_cols - 1) // legend_cols
    colw = pw * 0.52
    lx0 = ax + (pw * 0.08 if legend_cols > 1 else pw * 0.12)
    for k, (nm, col) in enumerate(names):
        c, r = divmod(k, rows)
        xx, yy = lx0 + c * colw, ly + r * 12.5
        box(job, (xx, yy, 9, 9), col, pen('A6A6A6', 0.4), 'legend')
        T(job, nm, xx + 13, yy + 4.5, s_small, align='l', valign='middle', key='legend')
    return cl, cl + cw, out, ax


def draw_drill_histogram(job, spec):
    """headings [3], stack1 {label, total_label, segments [{name, value, lines?}] bottom first, drill (segment index)},
    stack2 {same, drill}, hist {bins, counts, left_title, right_title, x_title, marker (bin index), marker_pct, box1, box2}.
    A 100% column whose one segment opens into a second 100% column (dashed lines), whose one segment opens into a
    histogram with a cumulative line on a second axis and two callout boxes on a level arrow."""
    Wd, H = job.w_pt, job.h_pt
    acc = spec.get('accent', '1E7B55')
    c1 = spec.get('colors1', ['5BAD84', '93CAA3'])
    c2 = spec.get('colors2', ['7BA1B5', 'AEC6D3', 'D6E3EA', 'CF9E9B', 'EBC6C6'])
    barc = spec.get('bar_color', '7BA1B5')
    s_h = sty(job, spec.get('head_size', 11.5), bold=True)
    s_sm = sty(job, 7.5)
    hi0 = spec['hist']
    if hi0.get('marker') is not None:
        # the marked share is read off the counts ('{pct}' in a heading or box takes it), never typed by hand
        pct_ = '%d%%' % round(100.0 * sum(hi0['counts'][:hi0['marker'] + 1]) / (float(sum(hi0['counts'])) or 1))
        spec = dict(spec, headings=[h.replace('{pct}', pct_) for h in spec.get('headings', ['', '', ''])],
                    hist=dict(hi0, **{k: hi0[k].replace('{pct}', pct_) for k in ('box1', 'box2') if hi0.get(k)}))
    # '{share:A+B}' in a heading is the share of those named segments of the second column, summed from the data
    import re as _re
    st2 = spec.get('stack2', {})
    t2 = float(sum(x['value'] for x in st2.get('segments', []))) or 1

    def _share(mo):
        names = [q.strip() for q in mo.group(1).split('+')]
        return '%d%%' % round(100.0 * sum(x['value'] for x in st2['segments'] if x['name'] in names) / t2)
    spec = dict(spec, headings=[_re.sub(r'\{share:([^}]*)\}', _share, h) for h in spec.get('headings', ['', '', ''])])
    hd = spec.get('headings', ['', '', ''])
    P = [(0, Wd * 0.235), (Wd * 0.275, Wd * 0.5), (Wd * 0.535, Wd)]
    hw = spec.get('head_wrap', [0.95, 0.95, 0.95])
    hl = [Wbal(job, h, (b - a) * f_, s_h)[:3] for h, (a, b), f_ in zip(hd, P, hw)]
    nh = max(len(x) for x in hl)
    for lines, (a, b) in zip(hl, P):
        TL(job, lines, (a + b) / 2, 0, s_h, align='c', valign='top', key='head')
        ln(job, [(a + (b - a) * 0.04, nh * lh(s_h) + 5), (b - (b - a) * 0.04, nh * lh(s_h) + 5)], pen(acc, 2.0), 'rule')
    yt = nh * lh(s_h) + 5 + 28
    bn_w = Wd * spec.get('banner_width', 0.6)
    bn_h = banner_height(job, spec.get('banner'), bn_w)
    yb = H - 66 - (bn_h + 2 if bn_h else 0)
    s1, s2, hi = spec['stack1'], spec['stack2'], spec['hist']
    job._f2_labs = []
    l1, r1, seg1, ax1 = _stack_panel(job, P[0][0], P[0][1], yt, yb, s1, c1, True, 1, s_sm)
    n1 = len(job._f2_labs)
    l2, r2, seg2, ax2 = _stack_panel(job, P[1][0] + 4, P[1][1], yt, yb, s2, c2, False, 2, s_sm)
    if s2.get('loop') is not None:
        lx_, ly_, lw_, lh_ = job._f2_labs[n1 + int(s2['loop'])]
        hand_loop(job, lx_ - 1, ly_, lw_ / 2 + 6, max(lh_ / 2 + 6, 11), spec.get('loop_color', '22B14C'), 1.7, 'loop')
    if spec.get('banner'):
        banner(job, spec['banner'], Wd * 0.5, H - 1, bn_w, fill=spec.get('banner_color', '17784F'))
    dp = pen('8C8C8C', 0.75, 'dash')
    d1 = seg1[s1.get('drill', len(seg1) - 1)]
    clr2 = tw('100', sty(job, 8)) + 5 + 6          # end the dashes short of the middle panel's tick labels
    ln(job, [(r1, d1[0]), (ax2 - clr2, yt)], dp, 'drill')
    ln(job, [(r1, d1[1]), (ax2 - clr2 + 4, yb + 4)], dp, 'drill')
    # histogram
    s_ax = sty(job, 8)
    x0, x1 = P[2]
    axl = x0 + 22
    axr = x1 - 30
    d2 = seg2[s2.get('drill', 0)]
    counts, bins = hi['counts'], hi['bins']
    lt = C.nice_ticks(0, max(counts) * 1.08, 3)
    clr3 = max(tw(fmt(t, {'decimals': 0}), s_ax) for t in lt) + 5 + 6
    ln(job, [(r2, d2[0]), (axl - clr3, yt)], dp, 'drill')
    if abs(d2[1] - yb) > 1:
        ln(job, [(r2, d2[1]), (axl - clr3 + 4, yb + 4)], dp, 'drill')
    sc = C.Scale(0, lt[-1], yb, yt)
    sp = C.Scale(0, 100, yb, yt)
    gp = pen('808080', 0.75)
    ln(job, [(axl, yt), (axl, yb)], gp, 'axis')
    ln(job, [(axr, yt), (axr, yb)], gp, 'axis')
    ln(job, [(axl, yb), (axr, yb)], gp, 'axis')
    for t in lt:
        ln(job, [(axl - 3, sc(t)), (axl, sc(t))], gp, 'tick')
        T(job, fmt(t, {'decimals': 0}), axl - 5, sc(t), s_ax, align='r', valign='middle', key='axis')
    for t in range(0, 101, 20):
        ln(job, [(axr, sp(t)), (axr + 3, sp(t))], gp, 'tick')
        T(job, '%d%%' % t, axr + 5, sp(t), s_ax, align='l', valign='middle', key='axis2')
    T(job, hi.get('left_title', ''), x0, yt - 12, s_sm, align='l', valign='baseline', key='ltitle')
    T(job, hi.get('right_title', ''), x1, yt - 12, s_sm, align='r', valign='baseline', key='rtitle')
    n = len(counts)
    pitch = (axr - axl) / n
    bw = pitch * 0.62
    bstep = max(1, int(math.ceil((max(tw(str(b_), s_ax) for b_ in bins) + 4) / pitch)))
    tot = float(sum(counts)) or 1
    cum, pts = 0, []
    for i, c in enumerate(counts):
        cx = axl + pitch * (i + 0.5)
        box(job, (cx - bw / 2, sc(c), bw, yb - sc(c)), barc, pen('5E7E90', 0.5), 'bar')
        if i % bstep == 0:                        # many bins: every second (third ...) name, so names never touch
            T(job, str(bins[i]), cx, yb + 5, s_ax, align='c', valign='top', key='bin')
        cum += c
        pts.append((cx, sp(100.0 * cum / tot)))
    T(job, hi.get('x_title', ''), axr, yb + 5 + lh(s_ax) + 10, s_sm, align='r', valign='top', key='xtitle')
    ln(job, pts, dict(color='000000', width_pt=1.8, dash='dash'), 'series')     # the cumulative share: a data line
    m = hi.get('marker')
    if m is not None:
        mx = axl + pitch * (m + 0.5)
        lvl = sp(100.0 * sum(counts[:m + 1]) / tot)
        ln(job, [(mx, lvl), (axr, lvl)], pen('A6A6A6', 0.9, 'dash'), 'level')
        sb1 = sty(job, 10)
        sb2 = sty(job, 8.5)

        def clear_of_curve(bx, by, bw_, bh_):
            # the callout box slides right until the cumulative line passes 4 pt clear of it
            def hits(x_):
                r = (x_ - 4, by - 4, x_ + bw_ + 4, by + bh_ + 4)
                for (xa, ya), (xb, yb_) in zip(pts, pts[1:]):
                    for k in range(9):
                        t = k / 8.0
                        px, py = xa + (xb - xa) * t, ya + (yb_ - ya) * t
                        if r[0] <= px <= r[2] and r[1] <= py <= r[3]:
                            return True
                return False
            while hits(bx) and bx + bw_ < axr - 4:
                bx += 4
            return bx
        boxes = []
        if hi.get('box1'):
            lines = W(job, hi['box1'], (axr - axl) * 0.5, sb1)
            bw1 = max(tw(l, sb1) for l in lines) + 12
            bh1 = len(lines) * lh(sb1) + 6
            by = yt + (yb - yt) * 0.2
            bx = clear_of_curve(min(max(mx - bw1 / 2, axl + 4), axr - bw1 - 2), by, bw1, bh1)
            box(job, (bx, by, bw1, bh1), 'E1E1E1', None, 'box1')
            TL(job, lines, bx + bw1 / 2, by + bh1 / 2, sb1, align='c', valign='middle', key='box1')
            boxes.append((bx, by, bw1, bh1))
        if hi.get('box2'):
            lines = W(job, hi['box2'], (axr - axl) * 0.36, sb2)
            bw2 = max(tw(l, sb2) for l in lines) + 12
            bh2 = len(lines) * lh(sb2) + 6
            by = yt + (yb - yt) * 0.56
            bx = clear_of_curve(min(max(mx - bw2 / 2, axl + 4), axr - bw2 - 2), by, bw2, bh2)
            box(job, (bx, by, bw2, bh2), 'E1E1E1', pen('A6A6A6', 0.75), 'box2')
            TL(job, lines, bx + bw2 / 2, by + bh2 / 2, sb2, align='c', valign='middle', key='box2')
            boxes.append((bx, by, bw2, bh2))
        # the marker arrow runs from the bar to the level line and breaks where a callout box stands across it
        ya_, yz_ = lvl + 1, sc(counts[m]) - 3
        cuts = sorted((b_[1] - 2, b_[1] + b_[3] + 2) for b_ in boxes if b_[0] - 2 <= mx <= b_[0] + b_[2] + 2)
        cuts = [c for c in cuts if c[1] > ya_ and c[0] < yz_]
        if not cuts:
            arrow(job, (mx, yz_), (mx, ya_), '8C8C8C', 1.0, 5, 'mark', both=True)
        else:
            arrow(job, (mx, cuts[0][0]), (mx, ya_), '8C8C8C', 1.0, 5, 'mark')
            for (c0, c1), (d0, d1) in zip(cuts, cuts[1:]):
                if d0 - c1 > 3:
                    ln(job, [(mx, c1), (mx, d0)], pen('8C8C8C', 1.0), 'mark')
            if yz_ - cuts[-1][1] > 7:
                arrow(job, (mx, cuts[-1][1]), (mx, yz_), '8C8C8C', 1.0, 5, 'mark')


EX_DRILL = dict(
    title='36% of tagged units go home', subtitle='Tagged units and how long they are held', source=S,
    headings=['8% of intake is tagged...', '...79% end well...', '...95% of tagged returns happen within 10 days'],
    stack1=dict(label='2024 total intake', total_label='12,140', drill=1,
                segments=[dict(name='No tag', value=11170, lines=['11,170', '(92%)']),
                          dict(name='With tag', value=970, lines=['970', '(8%)'])]),
    stack2=dict(label='Outcomes for 2024 tagged intake', total_label='970', drill=0, loop=0,
                segments=[dict(name='Returned', value=36), dict(name='Placed', value=31), dict(name='Moved', value=12),
                          dict(name='Ended', value=20), dict(name='Other', value=1)]),
    hist=dict(bins=['0', '1', '2', '3', '4', '5', '6', '7', '8', '9', '10', '11', '12', '13', '15', '16', '17', '18', '27', '46'],
              counts=[76, 122, 49, 35, 22, 13, 12, 7, 8, 9, 6, 4, 1, 1, 2, 1, 1, 1, 1, 1],
              left_title='Tagged units by days held', right_title='Cumulative % of tagged units returned',
              x_title='Days held', marker=10, marker_pct=95,
              box1='Returns happen over a long period of time', box2='95% of tagged units return in 10 days or less'),
    banner='Cutting the hold period is not a simple yes or no choice, as returns "drip in" up to and after the end of the hold')


# ============================================================================================ era_steps (like 35)
def _clipped_circle(job, cx, cy, r, fill, key, rect=None):
    pts = [(cx + r * math.cos(2 * math.pi * k / 120.0), cy + r * math.sin(2 * math.pi * k / 120.0)) for k in range(120)]
    cl = K._clip(pts, rect or (0, 0, job.w_pt, job.h_pt))
    if len(cl) >= 3:
        poly(job, cl, fill, None, key)


def _even(lines):
    """a wrapped label whose last line is one lone word takes the word before it down too (no orphan line)."""
    lines = list(lines)
    if len(lines) >= 2 and len(lines[-1].split()) == 1 and len(lines[-2].split()) >= 2:
        a = lines[-2].split()
        lines[-2], lines[-1] = ' '.join(a[:-1]), a[-1] + ' ' + lines[-1]
    return lines


def draw_era_steps(job, spec):
    """categories, values, eras [{name, from, to}], estimate (index drawn dark), estimate_label, format, stats:
    [{title, rows: [{big, note?}], dark?}], bleed (the staircase runs to the slide's left, right and bottom edges, as
    the liked page; the source line then sits in white on the steps), unit (the line saying what the steps measure;
    the subtitle by default). Touching step columns across named eras (small caps names, dotted era lines), value on
    top of each step and the year inside it, and big ringed discs cut by the bottom (and right) edge. The steps stop
    at each disc's rim (they are cut, not covered), so no step runs under a disc's words; a disc shrinks until its rim
    clears the year labels of the steps above it, and rises until its words clear the bottom edge."""
    bleed = spec.get('bleed')
    if bleed:
        jb = page_job(job)
        oy = job.oy / float(C.EMU_PT)
        X0, X1, Y0, H = 0.0, jb.w_pt, oy, jb.h_pt
        job_ = jb
    else:
        X0, X1, Y0, H = 0.0, job.w_pt, 0.0, job.h_pt
        job_ = job
    Wd = X1 - X0
    red, darkc, greyl = spec.get('accent', 'C00000'), spec.get('dark', '3B3B3B'), '595959'
    V, cats, f = spec['values'], spec['categories'], spec.get('format', {})
    n = len(V)
    est = spec.get('estimate')
    pitch = Wd / n
    s_v = sty(job_, spec.get('val_size', 9), bold=True)
    s_y = sty(job_, spec.get('year_size', 9), color='FFFFFF')
    lab_base = Y0 + spec.get('era_y', 40)
    top = lab_base + spec.get('top_gap', 26)
    vmax = max(V)
    k = (H - top - 12) / vmax
    tops = [H - v * k for v in V]
    unit = spec.get('unit', spec.get('subtitle'))
    shown = any(sh.is_placeholder and sh.has_text_frame and sh.text_frame.text.strip() == str(unit or '').strip()
                for sh in job.slide.shapes)          # the page's own subtitle already says it
    if unit and not shown:                            # what the steps measure, top left over the era names
        T(job_, unit, (job.ox / float(C.EMU_PT) if bleed else X0) + 2, Y0 + 8, sty(job_, 10, color=greyl), align='l', valign='middle', key='unit')
    # ---- the discs, placed first so the steps can stop at their rims
    stats = [dict(st_) for st_ in spec.get('stats', [])[:2]]
    if spec.get('compute', True) and n > 1 and V[0] > 0 and V[-2] > 0:
        # the disc numbers are worked out from the steps: the growth a year from the first to the last step, and
        # the last step's growth; their titles name those years. A second row (another basis) keeps the spec's figure.
        def pct(x):
            return '%+.0f%%' % x
        cagr = ((V[-1] / float(V[0])) ** (1.0 / (n - 1)) - 1) * 100
        yoy = (V[-1] / float(V[-2]) - 1) * 100
        for st_ in stats:
            rows_ = [dict(r_) for r_ in st_.get('rows', [])]
            if st_.get('dark'):
                st_['title'] = "%s - %s YoY" % (cats[-2], cats[-1])
                if rows_:
                    rows_[0]['big'] = pct(yoy)
            else:
                st_['title'] = "%s - %s CAGR" % (cats[0], cats[-1])
                if rows_:
                    rows_[0]['big'] = pct(cagr)
            st_['rows'] = rows_
    geo = spec.get('circles') or ([(0.665, 0.12, 0.92), (0.95, 0.165, 0.97)] if bleed else [(0.655, 84, None), (0.925, 104, None)])
    discs = []
    for si, stt in enumerate(stats):
        if bleed:
            fx, fr, fy = geo[si]
            cx, r, cy = X0 + Wd * fx, Wd * fr, Y0 + (H - Y0) * fy
        else:
            fx, r, _ = geo[si] if len(stats) > 1 else (0.8, 100, None)
            cx, cy = Wd * fx, H - 30
        rows = stt.get('rows', [])
        cyy = cy
        for _ in range(40):
            R = r * (1 + 0.05 * 1.9)
            if len(rows) == 1 and not rows[0].get('note'):
                low = -0.12 * r + r * 0.5 * 0.55
            else:
                low = -0.3 * r + (len(rows) - 1) * 0.36 * r + r * 0.3 * 0.55
            cyy = min(cy, H - low - 6)                # the lowest words stay on the page
            ok = True                                 # the rim clears every year label above it
            for i in range(n):
                xa, xb = X0 + pitch * i, X0 + pitch * (i + 1)
                xn = min(max(cx, xa), xb)
                if abs(xn - cx) < R:
                    arc = cyy - math.sqrt(R * R - (xn - cx) ** 2)
                    if arc < tops[i] + 8 + s_y.size * 1.3:
                        ok = False
                        break
            if ok:
                break
            r *= 0.95
        discs.append((cx, cyy, r, stt))

    def floor_at(x):
        """the bottom of the steps at x: the page (box) bottom, or the top of a disc's outer rim."""
        y = H
        for cx, cy, r, _ in discs:
            R = r * (1 + 0.05 * 1.9)
            if abs(x - cx) < R:
                y = min(y, cy - math.sqrt(R * R - (x - cx) ** 2))
        return y
    for i, v in enumerate(V):
        x = X0 + pitch * i
        y = tops[i]
        w = pitch + 0.3 if i < n - 1 else pitch
        xs = [x + w * t / 24.0 for t in range(25)]
        fl = [max(floor_at(xx), y) for xx in xs]
        col = darkc if i == est else red
        if min(fl) >= H - 0.01:                       # one outline for every step: a touching staircase
            poly(job_, [(x, y), (x + w, y), (x + w, H), (x, H)], col, None, 'step')
        else:
            poly(job_, [(x, y), (x + w, y)] + [(xx, yy) for xx, yy in zip(xs[::-1], fl[::-1])], col, None, 'step')
        T(job_, fmt(v, f), x + pitch / 2, y - 3, s_v, align='c', valign='baseline', key='val')
        T(job_, str(cats[i]), x + pitch / 2, y + 4 + s_y.size, s_y, align='c', valign='baseline', key='year')
    esz = spec.get('era_size', 14)
    for e in spec['eras']:
        x0, x1 = X0 + pitch * e['from'], X0 + pitch * (e['to'] + 1)
        size = esz
        while size > 9 and small_caps_width(job_, e['name'], size) > x1 - x0 - 4:
            size -= 0.5
        small_caps(job_, e['name'], (x0 + x1) / 2, lab_base, size, red, key='era')
        if e['from'] > 0:
            ln(job_, [(x0, lab_base + 8), (x0, floor_at(x0) - 3)], DOT, 'era')
    if est is not None:
        x0 = X0 + pitch * est
        ln(job_, [(x0, lab_base + 8), (x0, floor_at(x0) - 3)], DOT, 'era')
        words = spec.get('estimate_label', 'New phase').split(' ')
        lsz = spec.get('est_size', 12.5)
        for j, wd in enumerate(words[:2]):
            small_caps(job_, wd, X1 - 2, lab_base - (len(words[:2]) - 1 - j) * (lsz * 1.35) - (lsz * 1.2 if bleed else 0)
                       if bleed else Y0 + 14 + j * 17, lsz, greyl, align='r', key='estlab')
    # ---- the discs: a white gap, a coloured ring, the disc, cut by the bottom (and right) edge
    rect = (X0, -1e4, X1 - X0, H + 1e4)              # (x, y, w, h) as _clip reads it

    def vis_w(cx, cy, r):
        return min(X1 - 6, cx + r) - max(X0 + 6, cx - r)
    for cx, cy, r, stt in discs:
        dark = stt.get('dark')
        rim = r * 0.05
        _clipped_circle(job_, cx, cy, r + rim * 1.9, 'FFFFFF', 'circle', rect)
        _clipped_circle(job_, cx, cy, r + rim * 1.4, red, 'circle', rect)
        if dark:
            _clipped_circle(job_, cx, cy, r + rim * 0.55, 'FFFFFF', 'circle', rect)
        _clipped_circle(job_, cx, cy, r, darkc if dark else 'FFFFFF', 'circle', rect)
        tc = 'FFFFFF' if dark else red
        vcx = (min(X1 - 6, cx + r) + max(X0 + 6, cx - r)) / 2
        tsz = spec.get('stat_title_size', 14 if not bleed else 15)
        ty = cy - r * (0.62 if bleed else 0.6)
        half = math.sqrt(max(r * r - (cy - ty + 8) ** 2, 1))
        tvis = min(X1 - 8, cx + half) - max(X0 + 8, cx - half)
        while tsz > 9 and tw(stt.get('title', ''), sty(job_, tsz)) > tvis - 6:
            tsz -= 0.5
        tcx = (min(X1 - 8, cx + half) + max(X0 + 8, cx - half)) / 2
        T(job_, stt.get('title', ''), tcx, ty, sty(job_, tsz, color=tc), align='c', valign='middle', key='stitle')
        rows = stt.get('rows', [])
        bigsz = r * (0.5 if bleed else 0.48)
        widest = max([r_['big'].rstrip('%') for r_ in stt.get('rows', [])] or ['0'], key=len)
        while bigsz > 12 and tw(widest, sty(job_, bigsz, bold=True)) + tw('%', sty(job_, bigsz * 0.58, bold=True)) > vis_w(cx, cy, r) * 0.8:
            bigsz -= 1
        if len(rows) == 1 and not rows[0].get('note'):
            pct_text(job_, rows[0]['big'].rstrip('%'), vcx if bleed else cx, cy - r * 0.12, bigsz, bigsz * 0.58, tc, key='sbig')
        else:
            rsz = r * (0.3 if bleed else 0.29)
            while rsz > 12 and tw(widest, sty(job_, rsz, bold=True)) + 90 > vis_w(cx, cy, r) * 0.85:
                rsz -= 1
            for j, rw in enumerate(rows):
                yy = cy - r * 0.3 + j * r * 0.36
                big = rw['big'].rstrip('%')
                wbig = tw(big, sty(job_, rsz, bold=True)) + tw('%', sty(job_, rsz * 0.57, bold=True))
                note = rw.get('note', '')
                nsz = max(9, rsz * 0.24)
                nl = _even(W(job_, note, nsz * 7.5, sty(job_, nsz, color=tc))) if note else []
                wn = max([tw(l, sty(job_, nsz)) for l in nl] or [0])
                x0 = min(vcx if bleed else cx, X1 - (wbig + 6 + wn) / 2 - 16) - (wbig + 6 + wn) / 2
                pct_text(job_, big, x0, yy, rsz, rsz * 0.57, tc, align='l', key='sbig')
                if nl:
                    TL(job_, nl, x0 + wbig + 6, yy + 2, sty(job_, nsz, color=tc), align='l', valign='middle', key='snote')
    if bleed:
        source_front(job, color='FFFFFF')


EX_STEPS = dict(
    title='A healthier new phase', subtitle='Market size, $ billion', source=S,
    categories=["'97", "'98", "'99", "'00", "'01", "'02", "'03", "'04", "'05", "'06", "'07", "'08", "'09", "'10", "'11",
                "'12", "'13", "'14", "'15", "'16", "'17", "'18E"],
    values=[92, 97, 104, 110, 126, 131, 129, 124, 139, 151, 162, 175, 164, 149, 171, 196, 207, 221, 228, 246, 247, 262],
    format=dict(prefix='$', suffix='B', decimals=0),
    eras=[dict(name='Early growth', **{'from': 0, 'to': 4}), dict(name='Wider reach', **{'from': 5, 'to': 11}),
          dict(name='Slump', **{'from': 12, 'to': 13}), dict(name='Asia boom', **{'from': 14, 'to': 18}),
          dict(name='Reset', **{'from': 19, 'to': 20})],
    estimate=21, estimate_label='New phase',
    stats=[dict(title="'97 - '18E CAGR", rows=[dict(big='+5%')]),
           dict(title="'17 - '18E YoY", dark=True, rows=[dict(big='+6%', note='Current exch. rate'),
                                                          dict(big='+8%', note='Constant exch. rate')])])


# ============================================================================================ era_columns (like 38)
def _hand_arrow(job, a, b, col, key='hand'):
    (x0, y0), (x1, y1) = a, b
    mx, my = (x0 + x1) / 2, (y0 + y1) / 2
    dx, dy = x1 - x0, y1 - y0
    L = math.hypot(dx, dy) or 1
    nx, ny = dy / L, -dx / L
    if ny > 0:
        nx, ny = -nx, -ny
    c = (mx + nx * L * 0.12, my + ny * L * 0.12)
    P = [list(a), [a[0] + (c[0] - a[0]) * 2 / 3, a[1] + (c[1] - a[1]) * 2 / 3],
         [b[0] + (c[0] - b[0]) * 2 / 3, b[1] + (c[1] - b[1]) * 2 / 3], list(b)]
    C.path(job, [dict(pts=P, types=[0, 3, 3, 3], closed=False)], None, pen(col, 2.4), key, kind='line')
    P2 = [[p[0] + 0.8, p[1] + 1.2] for p in P]
    C.path(job, [dict(pts=P2, types=[0, 3, 3, 3], closed=False)], None, pen(col, 0.9), key, kind='line')
    ux, uy = b[0] - P[2][0], b[1] - P[2][1]
    ul = math.hypot(ux, uy) or 1
    ux, uy = ux / ul, uy / ul
    for sgn in (1, -1):
        ang = math.radians(28 * sgn)
        rx = ux * math.cos(ang) - uy * math.sin(ang)
        ry = ux * math.sin(ang) + uy * math.cos(ang)
        ln(job, [(b[0] - rx * 12, b[1] - ry * 12), b], pen(col, 2.4), key)


def draw_era_columns(job, spec):
    """categories, values, lit [indexes], eras [{name, from, to}], arrows [[from, to]], heading, format.
    Every year a touching slot: the lit years solid with value and year, the others dashed ghost columns; era names over
    double headed spans, and hand drawn arrows from one lit column to the next."""
    Wd, H = job.w_pt, job.h_pt
    red = spec.get('accent', 'CC0000')
    V, cats, f = spec['values'], spec['categories'], spec.get('format', {'suffix': '%', 'decimals': 0})
    lit = set(spec.get('lit', []))
    s_head = sty(job, 11, bold=True)
    s_era = sty(job, 10.5, bold=True, color=red)
    s_b = sty(job, 10.5, bold=True)
    y = 0
    if spec.get('heading'):
        T(job, spec['heading'].upper(), Wd / 2, 0, s_head, align='c', valign='top', key='head')
        y = lh(s_head) + 2
        ln(job, [(0, y), (Wd, y)], pen('000000', 0.6), 'rule')
        y += 8
    n = len(V)
    x0, x1 = Wd * 0.05, Wd * 0.915
    pitch = (x1 - x0) / n
    eras = spec['eras']
    names = [W(job, e['name'].upper(), pitch * (e['to'] - e['from'] + 1) * 0.92, s_era)[:2] for e in eras]
    nl = max(len(x) for x in names)
    ya = y + nl * lh(s_era) + 10
    for e, nm in zip(eras, names):
        a, b = x0 + pitch * e['from'] + pitch * 0.4, x0 + pitch * (e['to'] + 1) + pitch * 0.15
        TL(job, nm, (a + b) / 2, y + (nl - len(nm)) * lh(s_era) / 2, s_era, align='c', valign='top', key='era')
        arrow(job, (a + 1, ya), (b - 1, ya), '000000', 0.9, 4.5, 'span', both=True)
    yb = H - lh(s_b) - 6
    ytop = ya + spec.get('arrow_room', 66)
    k = (yb - ytop) / max(V)
    for i, v in enumerate(V):
        xl = x0 + pitch * i
        yv = yb - v * k
        if i in lit:
            box(job, (xl + 1.2, yv, pitch - 2.4, yb - yv), red, None, 'lit')
        else:
            ln(job, [(xl, yb), (xl, yv), (xl + pitch, yv), (xl + pitch, yb)], pen('BDBDBD', 1.1, 'dash'), 'ghost')
    ln(job, [(x0, yb), (x1, yb)], pen('BDBDBD', 1.1, 'dash'), 'ghostbase')
    for i in sorted(lit):
        xc = x0 + pitch * (i + 0.5)
        yv = yb - V[i] * k
        T(job, fmt(V[i], f), xc, yv - 5, s_b, align='c', valign='baseline', key='val')
        T(job, str(cats[i]), xc, yb + 4, s_b, align='c', valign='top', key='year')
    cap = s_b.size * 0.72
    for j, (a_, b_) in enumerate(spec.get('arrows', [])):
        xa_c, xb_c = x0 + pitch * (a_ + 0.5), x0 + pitch * (b_ + 0.5)
        ta, tb = yb - V[a_] * k - 5 - cap, yb - V[b_] * k - 5 - cap
        far = b_ - a_ > 2
        st_ = (xa_c + pitch * (0.45 if far else -0.25), ta - (27 if far else 31))
        en_ = (xb_c - pitch * (0.7 if far else 0.2), tb - (22 if far else 27))
        rough_arrow(job, st_, en_, red, wmax=2.6, bulge=0.07 if far else 0.12, seed=j + 1, key='brush')


EX_ERA_COLS = dict(
    title='Margins held in every era', subtitle='Operating margin of selected brands, %', source=S,
    heading='Operating margin of selected brands by era',
    categories=['2001', '2002', '2003', '2004', '2005', '2006', '2007', '2008', '2009', '2010', '2011', '2012', '2013',
                '2014', '2015', '2016', '2017', '2018E'],
    values=[15, 15, 10, 11, 12, 14, 15, 17, 15, 18, 20, 22, 20, 18, 17, 17, 18, 19],
    lit=[1, 3, 7, 9, 11, 16, 17], arrows=[[3, 7], [7, 9], [9, 11], [11, 16]],
    eras=[dict(name='Early growth and wider reach', **{'from': 0, 'to': 7}), dict(name='Downturn', **{'from': 8, 'to': 9}),
          dict(name='Asia boom', **{'from': 10, 'to': 14}), dict(name='Reset and new phase', **{'from': 15, 'to': 17})],
    format=dict(suffix='%', decimals=0))


# ============================================================================================ strip_columns (like 45)
def draw_strip_columns(job, spec):
    """categories, values (column heights), shares (strip widths and numbers), colors (per column), strip_label,
    strip_unit, row {label, unit, values}, highlight {from, text, stats: [{big, small}]}. Columns stand on a strip whose
    cell widths are the shares; names under the strip, a row of numbers under a rule, and an outlined highlight with a
    chevron and two big numbers."""
    Wd, H = job.w_pt, job.h_pt
    cats, V, shares = spec['categories'], spec['values'], spec['shares']
    cols = spec.get('colors')
    if not cols:
        # the lowest column grey, the rest one light-to-dark ramp in the order of their heights (any count)
        n_ = len(spec['values'])
        def _mx(c0, c1, t):
            a_, b_ = [int(c0[i:i + 2], 16) for i in (0, 2, 4)], [int(c1[i:i + 2], 16) for i in (0, 2, 4)]
            return '%02X%02X%02X' % tuple(int(round(x + (y - x) * t)) for x, y in zip(a_, b_))
        rk = sorted(range(1, n_), key=lambda i: spec['values'][i])
        ramp_ = [_mx('5FCCF5', '002D80', k / max(n_ - 2, 1)) for k in range(n_ - 1)]
        cols = ['C8C8C8'] + [None] * (n_ - 1)
        for k, i in enumerate(rk):
            cols[i] = ramp_[k]
        C.CS.declare(ramp_, 'ordinal')
    orange = spec.get('accent', 'F08000')
    f = spec.get('format', {'decimals': 0})
    fs = spec.get('font_size', 11.5)
    s, s_lab, s_unit = sty(job, fs), sty(job, fs, bold=True), sty(job, fs, color='A6A6A6')
    lw = Wd * 0.118
    x0, x1 = lw, Wd - 1
    tot = float(sum(shares)) or 1
    xs, x = [], x0
    for sh in shares:
        w = (x1 - x0) * sh / tot
        xs.append((x, w))
        x += w
    row = spec.get('row')
    hlt = spec.get('highlight')
    # vertical budget
    sh_h = spec.get('strip_h', 34)
    tag = spec.get('tag')
    tag_h = 0
    if tag:                                  # small grey caps note at the top right with a rule left of and under it
        stg = sty(job, 8.5, color='6E6E6E')
        tl_ = [t.upper() for t in (tag if isinstance(tag, list) else W(job, tag, 70, stg))]
        tw_ = max(tw(t, stg) for t in tl_) + 6
        th_ = len(tl_) * lh(stg) + 3
        tx_ = Wd - tw_ - 4
        TL(job, tl_, tx_ + 3, 1, stg, align='l', valign='top', key='tag')
        ln(job, [(tx_, 0), (tx_, th_)], pen('8C8C8C', 0.9), 'tag')
        ln(job, [(tx_, th_), (Wd - 1, th_)], pen('8C8C8C', 0.9), 'tag')
        tag_h = th_ + 6
    cat_lines = [W(job, c, w * 0.96, s) for c, (_, w) in zip(cats, xs)]
    cat_h = max(len(c) for c in cat_lines) * lh(s)
    bottom_block = (cat_h + 14) + (lh(s) + 74 if row else 0)
    ys = H - bottom_block - sh_h
    top = 28 + tag_h
    k = (ys - 8 - top) / max(V)
    bwmax = Wd * 0.062
    # drawn from the right: the colours run light to dark left to right, and a brand recolours a column form's hues
    # darkest first in drawing order, so the brand's shades keep the same light to dark order
    for i in reversed(range(len(V))):
        v = V[i]
        cx_, w = xs[i][0] + xs[i][1] / 2, xs[i][1]
        bw = min(bwmax, w)
        col = cols[i % len(cols)]
        h = v * k
        box(job, (cx_ - bw / 2, ys - 8 - h, bw, h), col, None, 'col')
        T(job, fmt(v, f), cx_, ys - 8 - h - 4, s, align='c', valign='baseline', key='val')
        box(job, (xs[i][0], ys, w, sh_h), col, pen('FFFFFF', 0.8), 'strip')
        T(job, fmt(shares[i], f), cx_, ys + sh_h / 2, s.but(color=C.text_color(col)), align='c', valign='middle', key='strip')
        TL(job, cat_lines[i], cx_, ys + sh_h + 6, s, align='c', valign='top', key='cat')
    sl = W(job, spec.get('strip_label', ''), lw - 8, s_lab)
    TL(job, sl, 0, ys + 4, s_lab, align='l', valign='top', key='striplab')
    if spec.get('strip_unit'):
        T(job, spec['strip_unit'], 0, ys + 4 + len(sl) * lh(s_lab), s_unit, align='l', valign='top', key='unit')
    if row:
        ry = ys + sh_h + 6 + cat_h + 8
        ln(job, [(x0, ry), (x1, ry)], pen('BFBFBF', 0.75), 'rule')
        for i, v in enumerate(row['values']):
            T(job, fmt(v, row.get('format', {'decimals': 0})), xs[i][0] + xs[i][1] / 2, ry + 10, s, align='c', valign='top',
              key='row')
        rl = W(job, row.get('label', ''), lw - 8, s_lab)
        TL(job, rl, 0, ry + 10, s_lab, align='l', valign='top', key='rowlab')
        if row.get('unit'):
            T(job, row['unit'], 0, ry + 10 + len(rl) * lh(s_lab), s_unit, align='l', valign='top', key='unit')
    if hlt:
        a = hlt['from']
        hx = xs[a][0]
        hy = 2 + tag_h
        outline(job, (hx, hy, x1 - hx - 1, H - hy - 1), pen(orange, 1.8), 'hl')
        if row:
            # chevron + big numbers in the space under the row of numbers
            cy0 = ys + sh_h + 6 + cat_h + 8 + 10 + lh(s) + 6
            ch_h = H - cy0 - 6
            sw_ = sty(job, 10.5, bold=True, color='FFFFFF')
            tl = _even(W(job, hlt.get('text', ''), 74, sw_))
            cw = max(tw(l, sw_) for l in tl) + 22
            cxl = hx + 8
            poly(job, [(cxl, cy0 + ch_h * 0.12), (cxl + cw - 14, cy0 + ch_h * 0.12), (cxl + cw - 14, cy0),
                       (cxl + cw + 4, cy0 + ch_h / 2), (cxl + cw - 14, cy0 + ch_h), (cxl + cw - 14, cy0 + ch_h * 0.88),
                       (cxl, cy0 + ch_h * 0.88)], orange, None, 'chev')
            TL(job, tl, cxl + 6, cy0 + ch_h / 2, sw_, align='l', valign='middle', key='chev')
            sx = cxl + cw + 14
            # the two numbers are worked out from the row: the highlighted columns' share of the row total, and
            # their sum (in the row's unit; billions of 1,000 or more read as trillions); only their words come
            # from the spec
            given = hlt.get('stats', [])
            words = [(given[j].get('small', '') if j < len(given) else '') for j in range(2)]
            rv = row['values']
            part, whole = sum(rv[a:]), sum(rv) or 1
            pre = hlt.get('stat_prefix', '$')
            unit = (row.get('unit') or '').lower()
            if 'billion' in unit and part >= 1000:
                amt = '%s%.1f trillion' % (pre, part / 1000.0)
            elif 'billion' in unit:
                amt = '%s%s billion' % (pre, '{:,.0f}'.format(part))
            else:
                amt = '%s%s' % (pre, '{:,.0f}'.format(part))
            stats = [dict(big='%.0f%%' % (100.0 * part / whole), small=words[0]), dict(big=amt, small=words[1])]
            for j, stt in enumerate(stats):
                yy = cy0 + ch_h * (0.3 + 0.45 * j)
                sb = sty(job, 19, color=orange)
                T(job, stt['big'], sx, yy + 6, sb, align='l', valign='baseline', key='sbig')
                T(job, stt.get('small', ''), sx + tw(stt['big'], sb) + 5, yy + 6, sty(job, 11.5), align='l',
                  valign='baseline', key='ssmall')


EX_STRIP = dict(
    title='Some tasks automate far more', subtitle='Time spent on tasks that current tools can automate, %',
    source=S,
    categories=['Lead', 'Advise', 'Liaise', 'Unplanned manual', 'Gather data', 'Handle data', 'Planned manual'],
    values=[8, 17, 21, 25, 62, 68, 79], shares=[9, 12, 17, 14, 15, 18, 15],
    strip_label='Time spent in all jobs', strip_unit='%',
    row=dict(label='Total wages in the country, 2024', unit='$ billion', values=[574, 1210, 873, 516, 880, 812, 708],
             format=dict(decimals=0)),
    highlight={'from': 4, 'text': 'Most exposed tasks', 'stats': [dict(big='43%', small='of wages'),
                                                                   dict(big='$2.4 trillion', small='in wages')]},
    format=dict(decimals=0))


# ============================================================================================ stacked_cost_curve (like 51)
def _interp(pts, t):
    for (t0, v0), (t1, v1) in zip(pts, pts[1:]):
        if t <= t1:
            u = (t - t0) / (t1 - t0) if t1 > t0 else 0.0
            u = u * u * (3 - 2 * u)
            return v0 + (v1 - v0) * u
    return pts[-1][1]


def _curve_items(n=132, seed=3, base=None, add=None, wmin=0.008, wvar=0.02, first=None):
    """made-up cost curve: [width, base, with_extra]. The base rises smoothly (noise under 2%), the extra is a smooth
    add-on (noise under 3%), and the columns are sorted by the total."""
    BASE = base or [(0.0, 3200), (0.05, 7300), (0.22, 10300), (0.58, 11300), (0.84, 16200), (0.95, 19200), (1.0, 26500)]
    ADD = add or [(0.0, 2500), (0.3, 3700), (0.62, 4300), (0.86, 4100), (0.95, 6600), (1.0, 10200)]
    items = []
    v = seed
    for i in range(n):
        v = (v * 1103515245 + 12345) % 2147483648
        r = v / 2147483648.0
        r2 = ((v >> 9) % 1000) / 1000.0
        t = i / float(n - 1)
        base = _interp(BASE, t) * (1 + (r - 0.5) * 0.03)
        add = _interp(ADD, t) * (1 + (r2 - 0.5) * 0.05)
        w = wmin + wvar * ((v >> 7) % 100) / 100.0
        items.append([w, base, base + add])
    for j, it in enumerate(first or [[0.13, -3400, -2300], [0.05, 800, 1900], [0.04, 2300, 3700]]):
        items[j] = list(it)
    items.sort(key=lambda it: it[2])
    return [[round(a, 3), round(b), round(c)] for a, b, c in items]


def draw_stacked_cost_curve(job, spec):
    """items [[width, base, with_extra]], legend [base name, extra name], heading, unit, x_title, x_unit, lines:
    {base, extra} (marginal costs, default from the demand point), demand (cumulative width where the lines are read).
    A cost curve of touching columns, the extra case behind the base case, with two marginal cost lines, their values
    and the % rise between them."""
    Wd, H = job.w_pt, job.h_pt
    grey, blue = spec.get('base_color', '9FA4AB'), spec.get('extra_color', '00A6EE')
    items = spec['items']
    s_ax = sty(job, 9.5)
    s_t = sty(job, 10.5, bold=True)
    s_u = sty(job, 10)
    leg = spec.get('legend', ['Base', 'With extra cost'])
    lx = Wd
    for name, col in reversed(list(zip(leg, (grey, blue)))):
        wname = tw(name, s_u)
        lx -= wname + 4
        T(job, name, lx, 8, s_u, align='l', valign='middle', key='legend')
        lx -= 14
        box(job, (lx, 2, 11, 11), col, None, 'legend')
        lx -= 16
    tags = spec.get('tags') or []
    tx_ = 0
    for t in tags:                           # small bold underlined tags at the top left (date, view)
        stg = sty(job, 8, bold=True, underline=True)
        T(job, t, tx_, 8, stg, align='l', valign='middle', key='tag')
        tx_ += tw(t, stg) + 14
    y = 22
    if spec.get('heading'):
        T(job, spec['heading'], 0, y, s_t, align='l', valign='top', key='head')
        y += lh(s_t)
    if spec.get('unit'):
        T(job, spec['unit'], 0, y, s_u, align='l', valign='top', key='unit')
        y += lh(s_u)
    ln(job, [(0, y + 3), (Wd, y + 3)], pen('A6A6A6', 0.75), 'rule')
    yt = y + 14
    lo = min(min(it[1], it[2]) for it in items)
    hi = max(max(it[1], it[2]) for it in items)
    step = spec.get('y_step') or C.nice_ticks(0, hi - min(lo, 0), 17)[1]
    if (hi - min(lo, 0)) / step > 15:          # a given step that would crowd the axis gives way to a rounder one
        step = C.nice_ticks(0, hi - min(lo, 0), 10)[1]
    t0 = math.floor(min(lo, 0) / step) * step
    t1 = math.ceil(hi / step) * step
    ticks = [t0 + step * i for i in range(int(round((t1 - t0) / step)) + 1)]
    tl = [fmt(t, {'decimals': 0}) for t in ticks]
    ax = max(tw(t, s_ax) for t in tl) + 8
    xr = Wd * 0.845
    xt = spec.get('x_title', 'Cumulative output')
    notes = spec.get('notes') or []
    s_nt = sty(job, 7)
    nlines = []
    for i_, nt in enumerate(notes):
        for j_, l_ in enumerate(W(job, nt, Wd - 16, s_nt)):
            nlines.append(('%d.' % (i_ + 1) if j_ == 0 else '', l_))
    notes_h = len(nlines) * lh(s_nt) + (8 if nlines else 0)
    yb = H - 24 - notes_h
    if spec.get('aspect'):
        yb = min(yb, yt + (xr - ax) / spec['aspect'])
    ny = yb + 10
    for num, l_ in nlines:
        if num:
            T(job, num, 0, ny, s_nt, align='l', valign='top', key='note')
        T(job, l_, 14, ny, s_nt, align='l', valign='top', key='note')
        ny += lh(s_nt)
    sc = C.Scale(ticks[0], ticks[-1], yb, yt)
    tot = sum(it[0] for it in items)
    xmax = math.ceil(tot * 10 - 1e-9) / 10.0
    sx = C.Scale(0, xmax, ax, xr)
    gp = pen('000000', 0.9)
    for t, l in zip(ticks, tl):
        T(job, l, ax - 6, sc(t), s_ax, align='r', valign='middle', key='axis')
    ln(job, [(ax, yt), (ax, yb)], gp, 'axis')
    cum = 0.0
    neg = []                                 # spans of columns below zero: the x numbers keep off them
    for w, b, e in items:
        xa, xb = sx(cum), sx(cum + w)
        if min(b, e) < 0:
            neg.append((xa, xb))
        order = ((e, blue), (b, grey)) if abs(e) >= abs(b) else ((b, grey), (e, blue))
        for v, col in order:
            ya, yb_ = sc(max(v, 0)), sc(min(v, 0))
            if spec.get('seams'):
                box(job, (xa, ya, xb - xa, yb_ - ya), col, pen('FFFFFF', spec.get('seam_w', 0.2)), 'cost')
            else:
                box(job, (xa, ya, xb - xa + 0.15, yb_ - ya), col, None, 'cost')
        cum += w
    y0 = sc(0)
    ln(job, [(ax, y0), (xr + 2, y0)], gp, 'xaxis')
    # x numbers every 0.1 when they fit with a character's gap between them, else at a rounder step
    xst = 0.1
    for xst in (0.1, 0.2, 0.25, 0.5, 1.0, 2.0, 5.0):
        if sx(xst) - sx(0) >= tw('%.1f' % xmax, s_ax) + tw('0', s_ax) + 2:
            break
    k = 0
    while k * xst <= xmax + 1e-9:
        xv = k * xst
        lab = '0' if k == 0 else (('%.2f' % xv).rstrip('0') if xst == 0.25 else '%.1f' % xv)
        hw_ = tw(lab, s_ax) / 2 + 1
        if not any(a_ - 1 < sx(xv) + hw_ and sx(xv) - hw_ < b_ + 1 for a_, b_ in neg):
            T(job, lab, sx(xv), y0 + 3, s_ax, align='c', valign='top', key='xtick')
        k += 1
    lines = spec.get('lines')
    if not lines:
        dem = spec.get('demand', tot * 0.9)
        c, mb, me = 0.0, 0, 0
        for w, b, e in items:
            if c <= dem:
                mb, me = b, e
            c += w
        lines = dict(base=mb, extra=me)
    yb_l, ye_l = sc(lines['base']), sc(lines['extra'])
    ln(job, [(ax, yb_l), (xr + 18, yb_l)], pen('000000', 1.0), 'ref')     # marginal cost reference lines
    ln(job, [(ax, ye_l), (xr + 18, ye_l)], pen('000000', 1.6, 'dash'), 'ref')
    T(job, fmt(lines['extra'], {'decimals': 0}), Wd - 2, ye_l, s_ax, align='r', valign='middle', key='mval')
    T(job, fmt(lines['base'], {'decimals': 0}), Wd - 2, yb_l, s_ax, align='r', valign='middle', key='mval')
    axx = xr + 6
    pct = '%+.0f%%' % (100.0 * (lines['extra'] - lines['base']) / lines['base'])
    sp = sty(job, 9.5, bold=True)
    pw = tw(pct, sp) + 10
    py = (yb_l + ye_l) / 2
    # the rise arrow runs from the pill up to the dashed line, and a stub below the pill: never through the label
    if py - 10 > ye_l + 6:
        arrow(job, (axx, py - 10), (axx, ye_l + 1), '000000', 0.9, 4, 'rise')
    if yb_l - 2 > py + 10:
        ln(job, [(axx, yb_l - 2), (axx, py + 10)], pen('000000', 0.9), 'rise')
    pill(job, axx - pw / 2 - 2, py - 7.5, pw, 15, 'FFFFFF', pen('C8C8C8', 0.6), 'pct')
    T(job, pct, axx - 2, py, sp, align='c', valign='middle', key='pct')
    gap = tw('%.1f' % xmax, s_ax) / 2 + 9
    xl = W(job, xt, Wd - xr - gap - 2, s_t)
    xu = W(job, spec.get('x_unit', ''), Wd - xr - gap - 2, s_u) if spec.get('x_unit') else []
    by = y0 - len(xl) * lh(s_t) - 2
    TL(job, xl, xr + gap, by, s_t, align='l', valign='top', key='xtitle')
    if xu:
        TL(job, xu, xr + gap, by + len(xl) * lh(s_t), s_u, align='l', valign='top', key='xunit')


EX_CURVE = dict(
    title='Carbon price lifts the curve', subtitle='Cash cost incl. royalty, USD/t metal', source=S,
    legend=['2024 base', '2024 with carbon price'],
    heading='Finished metal cost curve, base vs 90 USD/t carbon price, 2024', unit='Cash cost incl. royalty, USD/t metal',
    items=_curve_items(), x_title='Cumulative output', x_unit='Mt metal content', demand=2.35, y_step=2500)


DRAW = {'drill_histogram': draw_drill_histogram, 'era_steps': draw_era_steps, 'era_columns': draw_era_columns,
        'strip_columns': draw_strip_columns, 'stacked_cost_curve': draw_stacked_cost_curve}
EXAMPLES = {'drill_histogram': EX_DRILL, 'era_steps': EX_STEPS, 'era_columns': EX_ERA_COLS, 'strip_columns': EX_STRIP,
            'stacked_cost_curve': EX_CURVE}
