"""Family F1 kinds, part C: cagr_columns (like 49), stacked_dual_axis (54), mini_stack_grid (58),
stack_demand_lines (59), stack_line_inset (66)."""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import common as C                                   # noqa: E402
import like_f1_base as B                             # noqa: E402
import like_f1_icons as IC                           # noqa: E402
from like_f1_base import T, TL, W, tw, ln, rect, oval  # noqa: E402

S = 'Source: sample data to show the form'
INK = '000000'
DG = '333333'
MCK = ['1F3FE0', '00A9F4', '0B1F33', '6E86F5', 'A3B3FA']


def _legend_row(job, x, y, items, size, gap=12, align='r'):
    """legend items [(name, color, 'sq'|'line')] in one row, right-aligned at x (align r) or starting at x."""
    wds = [(11 if m == 'sq' else 16) + 4 + tw(job, n, size) for n, c, m in items]
    tot = sum(wds) + gap * (len(items) - 1)
    x = x - tot if align == 'r' else x
    for (n, c, m), wd in zip(items, wds):
        if m == 'sq':
            rect(job, (x, y - 5.5, 11, 11), c, key='leg')
            T(job, n, x + 15, y, size, False, DG, align='l', key='leg')
        else:
            ln(job, [(x, y), (x + 14, y)], c, 2.2, key='leg')
            T(job, n, x + 20, y, size, False, DG, align='l', key='leg')
        x += wd + gap
    return tot


def _sample_smooth(pts, k=12):
    """points along the smooth (Catmull-Rom) line through pts, as B.smooth draws it."""
    P, Ty = B.smooth(pts)
    if len(P) < 4 or Ty[1] != 3:
        return [tuple(p) for p in P]
    out = [tuple(P[0])]
    for j in range(1, len(P) - 2, 3):
        p0, c1, c2, p1 = P[j - 1], P[j], P[j + 1], P[j + 2]
        for q in range(1, k + 1):
            t = q / k
            a, b, c, d = (1 - t) ** 3, 3 * t * (1 - t) ** 2, 3 * t * t * (1 - t), t ** 3
            out.append((a * p0[0] + b * c1[0] + c * c2[0] + d * p1[0], a * p0[1] + b * c1[1] + c * c2[1] + d * p1[1]))
    return out


def _stack(job, x, bw, vals, sc, cols, sep='FFFFFF', sepw=0.75, outline=None):
    rows = []
    acc = 0
    for k, v in enumerate(vals):
        ya, yb = sc(acc), sc(acc + v)
        if ya - yb > 0.05:
            rect(job, (x, yb, bw, ya - yb), cols[k % len(cols)], line=outline, lw=0.5)
            if k and sep:
                ln(job, [(x, ya), (x + bw, ya)], sep, sepw, key='sep')
        rows.append((yb, ya - yb))
        acc += v
    return rows


def _navy_panel(job, px, H_):
    """a dark navy panel from px to the slide's right edge, top edge to bottom edge of the slide (full bleed, as on the
    page), with a diagonal gradient. The title and subtitle are kept left of it. Returns (right, top, bottom) in chart pt."""
    l_, t_, r_, b_ = B.edges(job)
    sh = rect(job, (px, t_, r_ - px, b_ - t_), '0B1D3F', key='panel')
    IC.grad(sh, [(0.0, '081A38'), (0.55, '0F2766'), (1.0, '1C3BBF')], 55)
    B.narrow_title(job, px - 10)
    return r_, t_, b_


def _insight_panel(job, ins, px, H_):
    """navy side panel: rule, a bold header with a target icon, rule, bullets that open with a bold lead, bottom rule.
    ins = {title, bullets: [[bold lead, rest] ...]}. Returns px (the panel's left edge)."""
    xr, t_, b_ = _navy_panel(job, px, H_)
    ph = b_ - t_
    if C.CS.ACTIVE['scale']:      # drawn for the slide: larger text set in the middle of the panel, not a top strip
        ins = dict(dict(size=14, title_size=18, gap=22, valign='middle'), **ins)
    pad = 26
    x0, x1 = px + pad, xr - pad
    ln(job, [(x0, t_ + ph * 0.17), (x1, t_ + ph * 0.17)], '8C96B4', 0.75, key='prule')
    hy = t_ + ph * 0.28
    if ins.get('valign') == 'middle':              # the heading and bullets as one block, centred between the rules
        bs_ = ins.get('size', 11.5)
        st0 = B.s_(job, bs_)
        need = 0
        for b in ins.get('bullets', []):
            runs = [(b[0], True)] + ([(b[1], False)] if len(b) > 1 and b[1] else [])
            need += len(IC.rich_lines(job, runs, x1 - x0 - 14, st0)) * B.pitch(job, bs_) + ins.get('gap', 12)
        need -= ins.get('gap', 12)
        top_, bot_ = t_ + ph * 0.17, t_ + ph * 0.94
        hy = max(top_ + 30, (top_ + bot_) / 2 - (need + 20) / 2)
    T(job, ins.get('title', 'Key insights'), x0, hy, ins.get('title_size', 13), True, 'FFFFFF', align='l', key='phead')
    IC.icon(job, 'target', x1 - 16, hy - 7, 24, 'FFFFFF', '0F2766', 1.0)
    ln(job, [(x0, hy + 12), (x1, hy + 12)], '8C96B4', 0.75, key='prule')
    bs = ins.get('size', 11.5)                     # a short panel can take larger text (size, title_size, gap)
    st = B.s_(job, bs)
    y = hy + 20
    for b in ins.get('bullets', []):
        runs = [(b[0], True)] + ([(b[1], False)] if len(b) > 1 and b[1] else [])
        lines = IC.rich_lines(job, runs, x1 - x0 - 14, st)
        T(job, '•', x0 + 2, y + B.pitch(job, bs) / 2, bs, True, 'FFFFFF', align='l', key='pbul')
        y += IC.draw_rich(job, lines, x0 + 14, y, st, 'FFFFFF', key='pbul') + ins.get('gap', 12)
    ln(job, [(x0, t_ + ph * 0.94), (x1, t_ + ph * 0.94)], '8C96B4', 0.75, key='prule')
    return px


# ================================================================================================= like 49
def draw_cagr_columns(job, spec):
    """heading, unit, categories, series [{name, values}] (bottom -> top), breaks [index after which an axis break
    sits], growth {from, to, label}, format. Stacked columns with totals and no value axis, a legend top right, axis
    breaks on the baseline where the time step changes, and one growth arrow with a bold rate label."""
    W_, H_ = job.w_pt, job.h_pt
    cats, Ser = spec['categories'], spec['series']
    cols = spec.get('colors', MCK)
    sz = 10.0
    n = len(cats)
    ins = spec.get('insights')
    if ins:
        W_ = _insight_panel(job, ins, W_ * (1 - spec.get('panel_share', 0.34)), H_) - 18
    tots = [sum(s['values'][i] for s in Ser) for i in range(n)]
    f = spec.get('format', {'decimals': 0})
    if len(Ser) > 1 or not C.CS.ACTIVE['scale']:      # one series needs no legend
        _legend_row(job, W_ - 2, 10, [(s['name'], cols[k % len(cols)], 'sq') for k, s in enumerate(Ser)], sz)
    hy = 48
    if spec.get('heading'):
        hb = spec['heading'] + (',' if spec.get('unit') else '')
        T(job, hb, 0, hy, sz + 3, True, INK, align='l', key='head')
        if spec.get('unit'):
            T(job, spec['unit'], tw(job, hb, sz + 3, True) + 4, hy, sz + 3, False, INK, align='l', key='head')
    ln(job, [(0, hy + 13), (W_, hy + 13)], '9A9A9A', 0.75, key='rule')
    y_top, y_base = hy + 36, H_ - 24
    sc = C.Scale(0, max(tots) or 1, y_base, y_top)
    xs, bw, pt = B.slots(0, W_, n, 0.30)
    for i in range(n):
        _stack(job, xs[i], bw, [s['values'][i] for s in Ser], sc, cols)
        T(job, B.fmtv(tots[i], f), xs[i] + bw / 2, sc(tots[i]) - 4, sz + 1, False, INK, valign='baseline', key='tot')
        T(job, cats[i], xs[i] + bw / 2, y_base + 4, sz + 1, False, INK, valign='top', key='cat')
    ln(job, [(0, y_base), (W_, y_base)], '404040', 0.9, key='base')
    for b in spec.get('breaks', []):
        if 0 <= b < n - 1:
            B.axis_break(job, xs[b] + bw + (pt - bw) / 2, y_base, '404040', 0.75)
    g = spec.get('growth')
    if g:
        a, b = g['from'], g['to']
        # a shallow arrow (about 28 degrees, as on the page) that clears every total label it passes over
        import math as _m
        k = _m.tan(_m.radians(g.get('angle', 28)))
        x0_, x1_ = xs[a] + bw * 0.5, xs[b] - (pt - bw) * 0.3
        y0_ = sc(tots[a]) - 22
        for j in range(a + 1, b):
            for xx in (xs[j], xs[j] + bw):
                need = sc(tots[j]) - 20
                yl = y0_ - (xx - x0_) * k
                if yl > need:
                    y0_ -= yl - need
        p0 = (x0_, y0_)
        p1 = (x1_, y0_ - (x1_ - x0_) * k)
        lab = g['label']
        lw = tw(job, lab, sz + 1, True) + 10
        mx, my = (p0[0] + p1[0]) / 2, (p0[1] + p1[1]) / 2
        L = ((p1[0] - p0[0]) ** 2 + (p1[1] - p0[1]) ** 2) ** 0.5 or 1
        ux, uy = (p1[0] - p0[0]) / L, (p1[1] - p0[1]) / L
        cut = lw / 2 + 4
        ln(job, [p0, (mx - ux * cut, my - uy * cut)], INK, 1.1, key='growth')
        B.tick_arrow(job, (mx + ux * cut, my + uy * cut), p1, INK, 1.1, 6, key='growth')
        T(job, lab, mx - 4, my - 8, sz + 1, True, INK, key='growth')


# ================================================================================================= like 54
def draw_stacked_dual_axis(job, spec):
    """categories, series [{name, values}] (bottom -> top, right axis), line {name, values} (left axis), axes {left:
    {title, unit}, right: {title, unit}}, note {text, index}, format. Stacked columns with totals on a right axis, a
    smooth line on a left axis, two titled axes, a top legend and a red callout with a cross mark."""
    W_, H_ = job.w_pt, job.h_pt
    cats, Ser, Ln = spec['categories'], spec['series'], spec['line']
    cols = spec.get('colors', ['C8C8C8', '19B5F0', '0565C0'])
    red = 'FF2A12'
    m_ = C.CS.declare(cols, 'series', key=len(cols) - 1)
    if m_:      # the line takes the ink that stands farthest from the columns it crosses; its legend line shares it
        red = C.CS.line_ink(list(m_.values()), key=True)
    sz = 9.5
    n = len(cats)
    tots = [sum(s['values'][i] for s in Ser) for i in range(n)]
    side = spec.get('side_note')
    if side:
        sw = W_ * 0.19
        sl = W(job, side, sw - 16, sz + 1.5, True)
        # the panel fits its text (the liked page fills the rest with a photo, which a chart form does not draw)
        sh_ = min(H_ - 30, len(sl) * B.pitch(job, sz + 1.5) + 20)
        rect(job, (W_ - sw, 30, sw, sh_), '0B72C8', key='side')
        TL(job, sl, W_ - sw + 8, 40, sz + 1.5, True, 'FFFFFF', align='l', valign='top', key='side')
        W_ = W_ - sw - 8
    items = [(Ln['name'], red, 'line')] + [(s['name'], cols[k % len(cols)], 'sq') for k, s in reversed(list(enumerate(Ser)))]
    _legend_row(job, W_ * 0.25, 8, items, sz - 0.5, gap=22, align='l')
    ax = spec.get('axes', {})
    blue = '1F6BC4'
    T(job, ax.get('left', {}).get('title', ''), 4, 36, sz + 1.5, True, blue, align='l', key='axt')
    T(job, ax.get('left', {}).get('unit', ''), 4, 50, sz + 1, False, '8C8C8C', align='l', key='axt')
    T(job, ax.get('right', {}).get('title', ''), W_ - 4, 36, sz + 1.5, True, blue, align='r', key='axt')
    T(job, ax.get('right', {}).get('unit', ''), W_ - 4, 50, sz + 1, False, '8C8C8C', align='r', key='axt')
    lt = C.nice_ticks(0, max(Ln['values']) * 1.08, 8)
    rt = C.nice_ticks(0, max(tots) * 1.08, 7)
    y_top, y_base = 82, H_ - 22
    lsc = C.Scale(0, lt[-1], y_base, y_top)
    rsc = C.Scale(0, rt[-1], y_base, y_top)
    lw = max(tw(job, B.fmtv(t, {'decimals': 0}), sz + 1) for t in lt) + 10
    rw = max(tw(job, B.fmtv(t, {'decimals': 0}), sz + 1) for t in rt) + 10
    x0, x1 = lw + 6, W_ - rw - 6
    for t in lt:
        T(job, B.fmtv(t, {'decimals': 0}), x0 - 7, lsc(t), sz + 1, False, INK, align='r', key='axis')
        ln(job, [(x0 - 4, lsc(t)), (x0, lsc(t))], '7F7F7F', 0.75, key='tick')
    for t in rt:
        T(job, B.fmtv(t, {'decimals': 0}), x1 + 7, rsc(t), sz + 1, False, INK, align='l', key='axis')
        ln(job, [(x1, rsc(t)), (x1 + 4, rsc(t))], '7F7F7F', 0.75, key='tick')
    ln(job, [(x0, y_top - 4), (x0, y_base)], '7F7F7F', 0.75, key='axis')
    ln(job, [(x1, y_top - 4), (x1, y_base)], '7F7F7F', 0.75, key='axis')
    xs, bw, pt = B.slots(x0 + 2, x1 - x0 - 4, n, 0.30)
    for i in range(n):
        _stack(job, xs[i], bw, [s['values'][i] for s in Ser], rsc, cols)
    navy = '1A3A6B'
    pts = [(xs[i] + bw / 2, lsc(v)) for i, v in enumerate(Ln['values'])]
    B.smooth_line(job, pts, red, 2.2)
    curve = _sample_smooth(pts)
    ls = sz + 1.5
    tot_boxes = []
    for i in range(n):
        t_ = B.fmtv(tots[i], spec.get('format', {'decimals': 0}))
        cx_, w_ = xs[i] + bw / 2, tw(job, t_, ls)
        yb_ = rsc(tots[i]) - 3
        # keep the total clear of the line: if the line runs through the label, lift the label above the line
        ys = [y for x, y in curve if cx_ - w_ / 2 - 5 <= x <= cx_ + w_ / 2 + 5]      # 4 pt clear of the line
        if ys and any(yb_ - ls * 0.8 - 5 <= y <= yb_ + 5 for y in ys):
            above = min(ys) - 6
            below = max(ys) + ls * 0.8 + 6
            yb_ = above if (above - ls * 0.8 > y_top - 20 and (below > rsc(tots[i]) - 1)) else below
        T(job, t_, cx_, yb_, ls, False, navy, valign='baseline', key='tot')
        tot_boxes.append((cx_ - w_ / 2, yb_ - ls * 0.95, cx_ + w_ / 2, yb_ + 2))
        T(job, cats[i], xs[i] + bw / 2, y_base + 5, sz + 1.5, False, INK, valign='top', key='cat')
    ln(job, [(x0, y_base), (x1, y_base)], '7F7F7F', 0.75, key='base')
    nt = spec.get('note')
    if nt:     # a red cross right over the line's peak, the bold red note to its left
        lv = Ln['values']
        k = nt.get('index', max(range(n), key=lambda q: lv[q]))
        cx, cy = pts[k]
        s_ = 9
        yy = max(cy - 22, 30)
        lines = W(job, nt['text'], 70, sz + 1.5, True)
        nh_ = len(lines) * B.pitch(job, sz + 1.5)
        nw_ = max(tw(job, l_, sz + 1.5, True) for l_ in lines)

        def _hits(y_):                    # the cross and its note keep 4 pt clear of every total and of the line
            r1 = (cx - s_ - 4, y_ - s_ - 4, cx + s_ + 4, y_ + s_ + 4)
            r2 = (cx - s_ - 8 - nw_ - 4, y_ - nh_ / 2 - 4, cx - s_ - 4, y_ + nh_ / 2 + 4)
            bad = any(r[0] < q[2] and r[2] > q[0] and r[1] < q[3] and r[3] > q[1] for r in (r1, r2) for q in tot_boxes)
            return bad or any(r1[0] <= x_ <= r1[2] and r1[1] <= y__ <= r1[3] for x_, y__ in curve)
        while _hits(yy) and yy > s_ + 2:
            yy -= 2
        for d in (-1, 1):
            ln(job, [(cx - s_, yy - s_ * d), (cx + s_, yy + s_ * d)], 'D9261C', 3.4, key='cross')
        TL(job, lines, cx - s_ - 8, yy, sz + 1.5, True, 'C00000', align='r', key='note')


# ================================================================================================= like 58
def draw_mini_stack_grid(job, spec):
    """left / right: {title, series [names], colors, cells: [{title, unit, categories, values [[per series] per
    category], change, format}]} (change: label of a total change bracket, optional). Two halves of small stacked
    column charts, one row per measure: an icon disc, a bold title with its unit, three columns with totals, and a
    change bracket with a down arrow and a pill label. Each half has its own legend and header; rows split by rules."""
    W_, H_ = job.w_pt, job.h_pt
    sz = 9.0
    halves = [spec['left'], spec['right']]
    kp = spec.get('kpis')
    if kp:     # navy side panel of big serif figures, each with a short line of text under it
        px = W_ * (1 - spec.get('panel_share', 0.27))
        xr, t_, b_ = _navy_panel(job, px, H_)
        ph = b_ - t_
        x0, x1 = px + 22, xr - 22
        ln(job, [(x0, t_ + ph * 0.17), (x1, t_ + ph * 0.17)], '8C96B4', 0.75, key='prule')
        ln(job, [(x0, t_ + ph * 0.94), (x1, t_ + ph * 0.94)], '8C96B4', 0.75, key='prule')
        big = job.font().but(face='GEORGIA', size=26.0, bold=True, color='FFFFFF')
        txt = 11.0
        blocks = [(k_, W(job, k_.get('text', ''), x1 - x0, txt)) for k_ in kp]
        hts = [C.line_pitch(big) + len(l_) * B.pitch(job, txt) for _, l_ in blocks]
        y_a, y_b = t_ + ph * 0.24, t_ + ph * 0.90
        gap_ = max(14.0, (y_b - y_a - sum(hts)) / max(len(kp), 1))
        y = y_a + gap_ * 0.5
        for (k_, l_), h_ in zip(blocks, hts):
            C.text(job, k_['big'], x0, y + C.line_pitch(big) / 2, big, align='l', valign='middle', key='kpi')
            TL(job, l_, x0, y + C.line_pitch(big) + 2, txt, False, 'FFFFFF', align='l', valign='top', key='kpi')
            y += h_ + gap_
        W_ = px - 16
    hw = (W_ - 18) / 2
    for hi, Hh in enumerate(halves):
        x0 = hi * (hw + 18)
        cols = Hh.get('colors', MCK)
        items = [(nm, cols[k % len(cols)], 'sq') for k, nm in reversed(list(enumerate(Hh['series'])))]
        _legend_row(job, x0 + (4 if hi == 0 else hw - 2), 6, items, sz - 1.5, gap=7, align='l' if hi == 0 else 'r')
        tl = W(job, Hh['title'], hw * 0.62 if hi == 0 else hw - 4, sz + 2, True)
        top_hdr = 22
        TL(job, tl, x0, top_hdr + (B.pitch(job, sz + 2) if hi == 1 and len(tl) == 1 else 0), sz + 2, True, INK, align='l',
           valign='top', key='hdr')
        cells = Hh['cells']
        g_top = top_hdr + 2 * B.pitch(job, sz + 2) + 6
        rh = (H_ - g_top) / len(cells)
        disc = '0B1F33' if hi == 0 else '19B5F0'
        if C.CS.ACTIVE.get('brand'):       # the disc dark enough for its white glyph (4.5 to 1), in the brand
            disc = C.CS.readable_on(C.CS.colour(disc), 'FFFFFF', 4.5)
            C.CS._fix([disc])
        for ci, c in enumerate(cells):
            y0 = g_top + ci * rh
            if ci:
                ln(job, [(x0, y0), (x0 + hw, y0)], '9A9A9A', 0.75, key='rowrule')
            oval(job, x0 + 13, y0 + 18, 12, disc, key='disc')
            IC.icon(job, c.get('icon', 'barrel'), x0 + 13, y0 + 18, 15, 'FFFFFF', disc, 0.8)
            tx = x0 + 32
            twid = hw * 0.36
            tl_ = W(job, c['title'], twid, sz + 1.5, True)
            TL(job, tl_, tx, y0 + 8, sz + 1.5, True, INK, align='l', valign='top', key='ct')
            ul = W(job, c.get('unit', ''), twid, sz + 1.5)
            uy = y0 + 8 + len(tl_) * B.pitch(job, sz + 1.5) + (8 if hi == 1 else 0)
            TL(job, ul, tx, uy, sz + 1.5, False, INK, align='l', valign='top', key='cu')
            cx0 = x0 + hw * 0.48
            cw = hw - (cx0 - x0)
            vals = c['values']
            tots = [sum(v) for v in vals]
            base = y0 + rh - 18
            ctop = y0 + 22
            sc = C.Scale(0, max(tots) or 1, base, ctop)
            xs, bw, pt = B.slots(cx0, cw, len(vals), 0.27)
            for i, v in enumerate(vals):
                _stack(job, xs[i], bw, v, sc, cols, sep='FFFFFF', sepw=1.0, outline='C8C8C8')
                T(job, c['categories'][i], xs[i] + bw / 2, base + 3, sz + 0.5, False, INK, valign='top', key='cat')
            ln(job, [(cx0 - 4, base), (x0 + hw, base)], '404040', 0.75, key='base')
            f = c.get('format', {'decimals': 0 if max(tots) >= 10 else 1})
            for i in range(len(vals)):
                if i == len(vals) - 1 and c.get('change'):
                    continue
                T(job, B.fmtv(tots[i], f), xs[i] + bw / 2, sc(tots[i]) - 3, sz + 0.5, False, INK, valign='baseline', key='tot')
            if c.get('change'):
                li = len(vals) - 1
                xa = xs[li] + bw / 2
                ytop = sc(tots[0])
                lp_ = B.pitch(job, sz + 0.5)
                # the bracket runs over the middle totals with a clear gap; it rises from the first column's top
                mids = [sc(tots[i]) - 3 - lp_ for i in range(1, li)]
                yl = min([ytop] + [m - 6 for m in mids])
                if yl < ytop:
                    ln(job, [(xs[0] + bw, ytop), (xs[0] + bw, yl)], INK, 0.9, key='chg')
                ln(job, [(xs[0] + bw, yl), (xa, yl)], INK, 0.9, key='chg')
                lab_y = sc(tots[li]) - 3
                yend = lab_y - lp_ - 2
                T(job, B.fmtv(tots[li], f), xa, lab_y, sz + 0.5, False, INK, valign='baseline', key='tot')
                pw_ = tw(job, c['change'], sz + 0.5, True) + 12
                ph_ = 16
                py = yl + (yend - yl) * 0.42
                py = max(py, yl + ph_ / 2 + 6)
                # the line stops short of the pill and the arrow starts below it: nothing runs through the label
                if py - ph_ / 2 - 3 > yl:
                    ln(job, [(xa, yl), (xa, py - ph_ / 2 - 3)], INK, 0.9, key='chg')
                if yend - (py + ph_ / 2 + 3) > 6:
                    B.tick_arrow(job, (xa, py + ph_ / 2 + 3), (xa, yend), INK, 0.9, 4.5, key='chg')
                C.oval(job, (xa - pw_ / 2, py - ph_ / 2, pw_, ph_), 'FFFFFF', 'pill',
                       pen=dict(color='C8C8C8', width_pt=0.75, dash='solid'))
                T(job, c['change'], xa, py, sz + 0.5, True, INK, key='pill')
    ln(job, [(hw + 9, 22), (hw + 9, H_ - 4)], 'C8C8C8', 0.75, key='div')


# ================================================================================================= like 59
def draw_stack_demand_lines(job, spec):
    """heading, unit, categories, series [{name, values}] (bottom -> top), lines [{name, values, color}], gaps: {base: n
    (number of bottom series that make the base level), total: label, lines: [{line, label, fill}]}. Wide stacked
    columns with demand lines across them, a two-row mixed legend, and at the last column a bracketed total gap and
    arrows from the base level to each line's end with pill labels."""
    W_, H_ = job.w_pt, job.h_pt
    cats, Ser, Lns = spec['categories'], spec['series'], spec.get('lines', [])
    cols = spec.get('colors', ['0B1F33', 'AFC2FF', 'A6E4EF', '3A93B3'])
    C.CS.declare(cols[:len(spec['series'])] + [l_['color'] for l_ in spec.get('lines', [])], 'series', key=1)
    sz = 9.5
    n = len(cats)
    # the demand lines read apart by style as well as colour (solid, dash, dot); no casing, so a dotted line never
    # reads solid over a casing of its own colour
    LSTY = ['solid', 'dash', 'dot']
    lnames = [l_['name'] for l_ in Lns]
    items = [(l_['name'], l_['color'], 'line') for l_ in Lns] + [(s['name'], cols[k % len(cols)], 'sq')
                                                                for k, s in enumerate(Ser)]
    nrow = 2 if len(items) > 4 else 1
    colsets = [items[k:k + nrow] for k in range(0, len(items), nrow)]
    x = 6
    for cs in colsets:
        for r_, (nm, c, m) in enumerate(cs):
            if m == 'sq':
                rect(job, (x, 6 + r_ * 17, 10, 10), c, key='leg')
            else:
                ln(job, [(x - 4, 11 + r_ * 17), (x + 12, 11 + r_ * 17)], c, 2.2, LSTY[lnames.index(nm) % 3], key='leg')
            T(job, nm, x + 14, 11 + r_ * 17, sz - 0.5, False, DG, align='l', key='leg')
        x += 14 + max(tw(job, nm, sz - 0.5) for nm, _, _ in cs) + 10
    hy = 52
    T(job, spec.get('heading', ''), 0, hy, sz + 2.5, True, INK, align='l', key='head')
    T(job, spec.get('unit', ''), 0, hy + 15, sz + 1.5, False, INK, align='l', key='unit')
    tots = [sum(s['values'][i] for s in Ser) for i in range(n)]
    vmax = max(tots + [v for l_ in Lns for v in l_['values']])
    ticks = C.nice_ticks(0, vmax * 1.04, 11)
    y_top, y_base = 92, H_ - 20
    sc = C.Scale(0, ticks[-1], y_base, y_top)
    aw = max(tw(job, B.fmtv(t, {'decimals': 0}), sz + 1) for t in ticks) + 10
    x0 = aw + 2
    g = spec.get('gaps')
    room = 0
    if g:      # the gap arrows and their pills sit right of the last column: keep room for them
        pw0 = [tw(job, lg['label'], sz + 1, True) + 20 for lg in g.get('lines', [])]
        room = 9 + 8 + (max(pw0) if pw0 else 0) + 18 + 6 + (tw(job, g.get('total', ''), sz + 1, True) + 24) + 4
    x1 = min(W_ * 0.83, W_ - room)
    for t in ticks:
        T(job, B.fmtv(t, {'decimals': 0}), x0 - 6, sc(t), sz + 1, False, INK, align='r', key='axis')
    ln(job, [(x0, y_top - 6), (x0, y_base)], INK, 0.9, key='axis')
    ln(job, [(x0, y_base), (x1, y_base)], INK, 0.9, key='base')
    xs, bw, pt = B.slots(x0 + 4, x1 - x0 - 4, n, 0.28)
    for i in range(n):
        _stack(job, xs[i], bw, [s['values'][i] for s in Ser], sc, cols, sep=None)
        T(job, cats[i], xs[i] + bw / 2, y_base + 4, sz + 1.5, False, INK, valign='top', key='cat')
    for k_, l_ in enumerate(Lns):
        pts_ = [(xs[i] + bw / 2, sc(v)) for i, v in enumerate(l_['values'])]
        C.line(job, pts_, B.pen('FFFFFF', 4.2), 'series')
        C.line(job, pts_, B.pen(l_['color'], 2.2, LSTY[k_ % 3]), 'series')
    g = spec.get('gaps')
    if g:
        li = n - 1
        cx = xs[li] + bw / 2
        nb = g.get('base', 1)
        base_v = sum(Ser[k]['values'][li] for k in range(nb))
        yb = sc(base_v)
        yt = sc(tots[li])
        xr = xs[li] + bw
        # the line gaps: arrows just right of the last column (never across its segments), each pill to the right of
        # its arrow, a dotted leader from the line's end; the bracketed total gap further right
        xg = xr + 9
        lgs = g.get('lines', [])
        pws = [tw(job, lg['label'], sz + 1, True) + 20 for lg in lgs]
        xa = xg + 8 + (max(pws) if pws else 0) + 18
        ln(job, [(xr, yt), (xa + 4, yt)], INK, 0.75, key='gap')
        ln(job, [(xr, yb), (xa + 4, yb)], INK, 0.75, key='gap')
        B.tick_arrow(job, (xa, yb), (xa, yt + 0.5), '19B5F0', 1.2, 5, key='gap')
        if g.get('total'):
            pt_ = tw(job, g['total'], sz + 1, True) + 24
            B.pill(job, xa + 6 + pt_ / 2, (yt + yb) / 2, g['total'], 'E3E3E3', sz + 1, True, INK, padx=12, h=20)
        for lg, pw_ in zip(lgs, pws):
            l_ = Lns[lg['line']]
            ye = sc(l_['values'][li])
            ln(job, [(cx, ye), (xg, ye)], l_['color'], 1.0, 'dot', key='lead')
            B.tick_arrow(job, (xg, yb), (xg, ye), l_['color'], 1.2, 4.5, key='gap')
            B.pill(job, xg + 6 + pw_ / 2, (yb + ye) / 2, lg['label'], lg.get('fill', 'FFFFFF'), sz + 1, True, INK,
                   padx=10, h=20)


# ================================================================================================= like 66
def draw_stack_line_inset(job, spec):
    """categories, show (category indexes that get an axis label), series [{name, values}] (bottom -> top), line
    {name, values}, drop {from, to, label}, inset {title, categories, values, line, names: [bar, line], breaks}, format.
    Many thin stacked columns with totals, a smooth line above them with every point labelled, a dotted guide and
    drop arrow from the peak, a vertical legend top right and an inset box with its own small column-and-line chart."""
    W_, H_ = job.w_pt, job.h_pt
    cats, Ser, Ln = spec['categories'], spec['series'], spec['line']
    cols = spec.get('colors', ['0A6AA6', '0B6577', '99DDF7'])
    teal = '1BA0A8'
    C.CS.declare(cols[:len(spec['series'])] + [teal], 'series')     # the line gets its own ink
    sz = 8.0
    n = len(cats)
    tots = [sum(s['values'][i] for s in Ser) for i in range(n)]
    lx = W_ - 78
    for k, s in reversed(list(enumerate(Ser))):
        yy = 4 + (len(Ser) - 1 - k) * 15
        rect(job, (lx, yy, 11, 11), cols[k % len(cols)], key='leg')
        T(job, s['name'], lx + 17, yy + 5.5, sz + 0.5, False, DG, align='l', key='leg')
    yy = 4 + len(Ser) * 15
    ln(job, [(lx, yy + 5.5), (lx + 11, yy + 5.5)], teal, 1.6, key='leg')
    TL(job, W(job, Ln['name'], 60, sz + 0.5), lx + 17, yy, sz + 0.5, False, DG, align='l', valign='top', key='leg')
    y_base = H_ - 16
    bar_top = H_ * (0.56 if spec.get('inset') else 0.50)     # with an inset, the line needs the room above
    sc = C.Scale(0, max(tots) or 1, y_base, bar_top)
    xs, bw, pt = B.slots(2, W_ - 4 - (26 if spec.get('drop') else 0), n, 0.25)     # room for the drop arrow
    f = spec.get('format', {'decimals': 0})
    tsz = spec.get('total_pt', sz + 2.5)
    for i in range(n):
        _stack(job, xs[i], bw, [s['values'][i] for s in Ser], sc, cols, sepw=0.5)
        T(job, B.fmtv(tots[i], f), xs[i] + bw / 2, sc(tots[i]) - 2, tsz, False, INK, valign='baseline', key='tot')
    for i in spec.get('show', [0, n - 1]):
        cw_ = tw(job, cats[i], sz + 1.5)
        cxp = min(max(xs[i] + bw / 2, cw_ / 2 + 1), W_ - cw_ / 2 - 1)
        T(job, cats[i], cxp, y_base + 3, sz + 1.5, False, INK, valign='top', key='cat')
    lv = Ln['values']
    lmin, lmax = min(lv), max(lv)
    ltop = H_ * 0.215
    gap_ = spec.get('line_pt', sz + 3.0) + 10
    fr = [(v - lmin) / ((lmax - lmin) or 1) for v in lv]

    def _bottom(top_):                    # the line keeps a label's height above every column it passes over
        y_ = H_ * 0.66
        for i, f_ in enumerate(fr):
            cap = sc(tots[i]) - gap_
            if f_ < 0.999:
                y_ = min(y_, (cap - f_ * top_) / (1 - f_))
        return max(y_, top_ + 30)
    y0_ = _bottom(ltop)
    if spec.get('inset'):                 # and under the inset box where it runs below it
        ib_ = 4 + H_ * 0.31 + 16 + spec.get('line_pt', sz + 3.0)
        ir_ = 2 + W_ * 0.585 + 10
        for i, f_ in enumerate(fr):
            if xs[i] + bw / 2 <= ir_ and f_ > 0:
                ltop = max(ltop, y0_ - (y0_ - ib_) / f_)
        ltop = min(ltop, y0_ - 40)
        y0_ = _bottom(ltop)
    lsc = C.Scale(lmin, lmax, y0_, ltop)
    pts = [(xs[i] + bw / 2, lsc(v)) for i, v in enumerate(lv)]
    B.smooth_line(job, pts, teal, 1.6)
    curve = _sample_smooth(pts, 32)
    boxes = []
    for i in range(n):
        t_ = B.fmtv(tots[i], f)
        w_ = tw(job, t_, tsz)
        yb_ = sc(tots[i]) - 2
        boxes.append((xs[i] + bw / 2 - w_ / 2, yb_ - tsz * 0.75, xs[i] + bw / 2 + w_ / 2, sc(0)))
    ls = spec.get('line_pt', sz + 3.0)
    nbar = len(boxes)
    if spec.get('drop'):                  # the drop's dotted guide runs right from the peak: labels keep off it
        d0_ = spec['drop']['from']
        boxes.append((pts[d0_][0] + 6, lsc(lv[d0_]) - 1.5, W_ - 6, lsc(lv[d0_]) + 1.5))
    d = spec.get('drop')
    x_arrow = W_ - 6 if d else W_ + 50
    for i, v in enumerate(lv):
        t_ = B.fmtv(v, f)
        w_ = tw(job, t_, ls)
        px_ = min(pts[i][0], x_arrow - 9 - w_ / 2)            # never on the drop arrow
        py_ = pts[i][1]

        def box_at(u, o):
            if u in ('r', 'l'):                      # beside the point, for a point on a steep stretch
                x0_ = px_ + o if u == 'r' else px_ - o - w_
                return (x0_, py_ - ls * 0.375, x0_ + w_, py_ + ls * 0.375)
            if u:
                return (px_ - w_ / 2, py_ - o - ls * 0.75, px_ + w_ / 2, py_ - o)
            return (px_ - w_ / 2, py_ + o, px_ + w_ / 2, py_ + o + ls * 0.75)

        def hits(bx_, down):
            pad = 10 if down else 5          # a label keeps clear of the bar totals (5 pt over, 10 pt under)
            for j, q in enumerate(boxes):
                qq = (q[0] - 3, q[1] - pad, q[2] + 3, q[3]) if j < nbar else (q[0] - 3, q[1] - 3, q[2] + 3, q[3] + 3)
                if bx_[0] < qq[2] and bx_[2] > qq[0] and bx_[1] < qq[3] and bx_[3] > qq[1]:
                    return True
            return any(bx_[0] - 4 <= x <= bx_[2] + 4 and bx_[1] - 4 <= y <= bx_[3] + 4 for x, y in curve)
        peak = i == 0 or i == n - 1 or v >= lv[i - 1] or v >= lv[i + 1]
        order = ([(True, 6)] if peak else [(False, 6), (True, 6)]) + [(True, 6), (False, 6), (True, 9), (True, 12),
                                                                   (False, 9), (True, 15), (True, 18), (True, 22)]
        order += [('r', 6), ('l', 6), ('r', 10), ('l', 10), (False, 14), ('r', 16), ('l', 16), (True, 28), (False, 20)]
        up, off = next(((u, o) for u, o in order if not hits(box_at(u, o), u is False)), (True, 6))
        if up in ('r', 'l'):
            bx_ = box_at(up, off)
            T(job, t_, bx_[0], py_, ls, False, INK, align='l', key='lv')
        else:
            T(job, t_, px_, py_ - off if up else py_ + off, ls, False, INK, valign='baseline' if up else 'top', key='lv')
        boxes.append(box_at(up, off))
    d = spec.get('drop')
    if d:
        ya, yb = lsc(lv[d['from']]), lsc(lv[d['to']])
        xa = pts[d['from']][0] + 6
        xr = W_ - 6
        ln(job, [(xa, ya), (xr, ya)], 'BFBFBF', 0.6, 'dot', key='drop')
        B.tick_arrow(job, (xr, ya), (xr, yb - 8), '0B5F6B', 2.4, 7, key='drop')
        # the label sits left of the arrow, at the first height clear of the totals, line labels and columns
        dw_, dh_ = tw(job, d['label'], sz + 2.5, True), (sz + 2.5) * 0.9
        obst_ = boxes + [(xs[i], sc(tots[i]), xs[i] + bw, sc(0)) for i in range(n)] + [(xa, ya - 1.5, xr, ya + 1.5)]
        ly_ = ya + (yb - ya) * 0.4
        for k_ in range(0, 60):
            yy_ = ya + (yb - ya) * 0.4 + (k_ // 2 + 1) * 3 * (1 if k_ % 2 else -1) if k_ else ly_
            r_ = (xr - 6 - dw_ - 3, yy_ - dh_ / 2 - 3, xr - 3, yy_ + dh_ / 2 + 3)
            if not any(r_[0] < q[2] and r_[2] > q[0] and r_[1] < q[3] and r_[3] > q[1] for q in obst_) and                     not any(r_[0] <= x_ <= r_[2] and r_[1] <= y__ <= r_[3] for x_, y__ in curve):
                ly_ = yy_
                break
        T(job, d['label'], xr - 6, ly_, sz + 2.5, True, teal, align='r', key='drop')
    ins = spec.get('inset')
    if ins:
        bx, by, bwid, bh = 2, 4, W_ * 0.585, H_ * 0.31
        rect(job, (bx, by, bwid, bh), None, line='9A9A9A', lw=0.9, key='ibox')     # an outline: nothing under it
        T(job, ins['title'], bx + 6, by + 10, sz + 2, False, '8C8C8C', align='l', key='ins')
        nm = ins.get('names', ['Bars', 'Line'])
        lgx = bx + bwid * 0.58
        ln(job, [(lgx, by + 10), (lgx + 16, by + 10)], '1F6BC4', 1.6, key='ins')
        T(job, nm[1], lgx + 20, by + 10, sz + 0.5, False, INK, align='l', key='ins')
        lgx2 = lgx + 30 + tw(job, nm[1], sz + 0.5) + 14
        rect(job, (lgx2, by + 4.5, 11, 11), '0B2A5B', key='ins')
        T(job, nm[0], lgx2 + 15, by + 10, sz + 0.5, False, INK, align='l', key='ins')
        iv, il, ic = ins['values'], ins['line'], ins['categories']
        m = len(iv)
        ib = by + bh - 15
        itop = by + bh * 0.58
        isc = C.Scale(0, max(iv) or 1, ib, itop)
        ixs, ibw, ipt = B.slots(bx + 6, bwid - 12, m, 0.4 if ins.get('breaks') else 0.22)    # room for the break marks
        fi = ins.get('format', {'decimals': 1})
        for i, v in enumerate(iv):
            rect(job, (ixs[i], isc(v), ibw, ib - isc(v)), '0B2A5B', key='ibar')
            T(job, B.fmtv(v, fi), ixs[i] + ibw / 2, isc(v) - 2, sz, False, INK, valign='baseline', key='ival')
            T(job, ic[i], ixs[i] + ibw / 2, ib + 5, sz, False, INK, valign='top', key='icat')     # clear of the break marks
        # the base line stops at each break; two short slanted strokes sit in the gap between the columns
        gx = [ixs[b] + ibw + (ipt - ibw) / 2 for b in ins.get('breaks', [])]
        hg = max(min((ipt - ibw) / 2 - 1.0, 4.0), 1.2)
        segx = [bx + 6] + [v for g_ in gx for v in (g_ - hg, g_ + hg)] + [bx + bwid - 6]
        for k_ in range(0, len(segx), 2):
            ln(job, [(segx[k_], ib), (segx[k_ + 1], ib)], '7F7F7F', 0.9, key='ibase')
        for g_ in gx:
            for d_ in (-1, 1):
                ln(job, [(g_ + d_ * hg - hg * 0.5, ib + 3.5), (g_ + d_ * hg + hg * 0.5, ib - 3.5)], '7F7F7F', 0.75,
                   key='break')
        imin, imax = min(il), max(il)
        ilsc = C.Scale(imin, imax, by + bh * 0.45, by + bh * 0.33)     # clear of the inset title
        ipts = [(ixs[i] + ibw / 2, ilsc(v)) for i, v in enumerate(il)]
        B.smooth_line(job, ipts, '1F6BC4', 1.4, key='iline')
        for i, v in enumerate(il):
            T(job, B.fmtv(v, fi), ipts[i][0], ipts[i][1] - 4, sz, False, INK, valign='baseline', key='ilv')


DRAW = {
    'cagr_columns': draw_cagr_columns,
    'stacked_dual_axis': draw_stacked_dual_axis,
    'mini_stack_grid': draw_mini_stack_grid,
    'stack_demand_lines': draw_stack_demand_lines,
    'stack_line_inset': draw_stack_line_inset,
}

_yrs66 = [str(y) for y in range(1981, 2019)]
_T66 = [2.6, 2.8, 2.7, 2.6, 2.9, 3.3, 3.6, 4.1, 4.6, 5.2, 5.4, 5.6, 6.0, 6.7, 7.3, 8.1, 8.9, 9.8, 9.6, 11.2, 12.8, 11.9,
        12.4, 14.6, 18.1, 21.7, 25.9, 31.2, 23.5, 19.4, 27.8, 30.1, 29.2, 30.4, 31.0, 26.3, 27.1, 29.6]
_G66 = [0.7] * 16 + [0.66, 0.64, 0.62, 0.6, 0.6, 0.62, 0.6, 0.58, 0.54, 0.5, 0.48, 0.45, 0.56, 0.6, 0.57, 0.58, 0.6, 0.59,
                     0.58, 0.6, 0.6, 0.6]
_L66 = [23, 21, 20, 21, 22, 20, 21, 20, 23, 21, 20, 23, 25, 24, 27, 28, 30, 31, 29, 33, 34, 31, 33, 36, 40, 44, 48, 53,
        37, 31, 40, 41, 39, 38, 39, 34, 34, 36]
EXAMPLES = {
    'cagr_columns': dict(
        title='One sector drives most cell demand', subtitle='Battery cell demand by sector, GWh', source=S,
        heading='World battery cell demand by sector', unit='GWh',
        categories=['2016', '21', '26', '31', '36', '2041'],
        series=[dict(name='Transport', values=[24, 318, 1090, 3410, 6150, 8460]),
                dict(name='Grid storage', values=[5, 22, 120, 380, 690, 1010]),
                dict(name='Devices', values=[12, 12, 30, 80, 110, 150])],
        breaks=[0, 1, 3], growth={'from': 1, 'to': 3, 'label': '27% p.a.'},
        insights=dict(title='Main insights',
                      bullets=[['Demand from 2021 to 2031 set to rise 27% a year,',
                                'carried by fast growth in transport (split shown next) and a steady rise in grid storage'],
                               ['The outlook keeps rising', 'as each new model run lifts the expected pace of electric car uptake']])),
    'stacked_dual_axis': dict(
        title='Investment timing matters', subtitle='Sector revenue and investment, USD billion', source=S,
        categories=['2001', '02', '03', '04', '05', '06', '07', '08', '09', '10', '11', '12', '13', '14', '2015'],
        series=[dict(name='Corporate M&A', values=[31, 26, 35, 30, 47, 73, 103, 121, 71, 35, 91, 126, 133, 48, 10]),
                dict(name='Asset M&A', values=[3, 2, 4, 4, 5, 9, 13, 16, 9, 14, 21, 24, 15, 6, 4]),
                dict(name='Capex', values=[18, 20, 22, 24, 31, 42, 55, 71, 77, 70, 84, 112, 150, 160, 149])],
        line=dict(name='Sector revenue', values=[310, 300, 330, 380, 470, 640, 860, 1010, 790, 980, 1290, 1520, 1380, 1210,
                                                 1080]),
        axes={'left': {'title': 'Sector revenue', 'unit': 'USD billion'},
              'right': {'title': 'Investment', 'unit': 'USD billion'}},
        note={'text': 'Wrong timing'},
        side_note='For better timing, early backers and later producers need to work more closely, and sharp market and trend checks are needed'),
    'mini_stack_grid': dict(
        title='Crude, gas and coal use falls fast', subtitle='Fuel use and installed capacity by type', source=S,
        kpis=[dict(big='+65%', text='solar capacity by 2050'), dict(big='+45%', text='land wind capacity by 2050'),
              dict(big='x4', text='sea wind capacity by 2050')],
        left=dict(title='Use of crude, gas and coal drops fast...', series=['Power', 'Plants', 'Homes', 'Farms', 'Transport'],
                  colors=['AFC2FF', '3A93B3', '1F3FE0', 'C8C8C8', 'A6E4EF'],
                  cells=[dict(title='Crude use,', unit='mb per day', icon='barrel', categories=['2020', '30', '2050'],
                              values=[[4, 26, 6, 2, 50], [3, 22, 5, 1, 40], [2, 13, 2, 1, 13]], change='-65 %'),
                         dict(title='Gas use,', unit='bn cubic ft per day', icon='can', categories=['2020', '30', '2050'],
                              values=[[118, 112, 65, 0, 0], [84, 88, 42, 0, 0], [52, 50, 22, 0, 0]], change='-58 %'),
                         dict(title='Coal use for power,', unit='mn tonnes per day', icon='cart', categories=['2020', '2030', '2050'],
                              values=[[13, 5, 1, 0, 0], [4, 4, 0, 0, 0], [1, 2, 0, 0, 0]], change='-84 %',
                              format={'decimals': 0})]),
        right=dict(title='... while clean power grows quickly', series=['Base case 2022', 'Extra for 1.5C case'],
                   colors=['00A9F4', '0B1F33'],
                   cells=[dict(title='Solar capacity,', unit='TW', icon='sun', categories=['2020', '30', '2050'],
                               values=[[0.4, 0.0], [2.3, 2.5], [8.1, 8.1]], format={'decimals': 1}),
                          dict(title='Land wind capacity,', unit='TW', icon='turbine', categories=['2020', '30', '2050'],
                               values=[[0.7, 0.0], [1.2, 0.7], [2.4, 1.4]], format={'decimals': 1}),
                          dict(title='Sea wind capacity,', unit='TW', icon='sea_turbine', categories=['2020', '2030', '2050'],
                               values=[[0.1, 0.0], [0.3, 0.3], [0.9, 1.7]], format={'decimals': 1})])),
    'stack_demand_lines': dict(
        title='A faster shift needs new supply', subtitle='World fuel supply and demand, mb/d', source=S,
        heading='World fuel supply and demand view', unit='mb/d',
        categories=['2016', '21', '26', '31', '36', '2041'],
        series=[dict(name='Other fuels', values=[14, 16, 17, 19, 20, 20]),
                dict(name='Running fields', values=[79, 74, 67, 55, 44, 37]),
                dict(name='Found, not yet built', values=[0, 0, 12, 22, 30, 32]),
                dict(name='Still to be found', values=[0, 0, 0, 2, 5, 10])],
        lines=[dict(name='Base demand', values=[93, 90, 96, 98, 99, 99], color='19B5F0'),
               dict(name='Faster shift demand', values=[93, 89, 94, 91, 86, 79], color='1F3FE0'),
               dict(name='1.5C path demand', values=[93, 88, 74, 58, 45, 33], color='8E5CC9')],
        gaps={'base': 2, 'total': '+42mb/d', 'lines': [{'line': 1, 'label': '22mb/d', 'fill': 'FFFFFF'},
                                                      {'line': 2, 'label': '-24mb/d', 'fill': 'E3E3E3'}]}),
    'stack_line_inset': dict(
        title='Flows have fallen against GDP', subtitle='Flows of goods, services and capital, $ trillion', source=S,
        categories=_yrs66, show=[0, 9, 19, 27, 29, 37],
        series=[dict(name='Goods', values=[round(t * g, 2) for t, g in zip(_T66, _G66)]),
                dict(name='Service', values=[round(t * 0.15, 2) for t in _T66]),
                dict(name='Capital', values=[round(t * (0.85 - g), 2) for t, g in zip(_T66, _G66)])],
        line=dict(name='All flows as % of GDP', values=_L66),
        drop={'from': 27, 'to': 37, 'label': '-17 p.p.'},
        inset=dict(title='Direct investment, 1981-2018, $ trillion', names=['Direct inv.', 'As % of GDP'],
                   categories=['1981', '91', '2001', '02', '03', '04', '05', '06', '07', '08', '09', '10', '11', '12', '13',
                               '14', '15', '16', '17', '2018'],
                   values=[0.2, 0.4, 1.1, 0.8, 0.6, 0.6, 0.9, 1.2, 1.6, 2.0, 1.2, 1.3, 1.7, 1.5, 1.6, 1.2, 1.7, 2.1, 1.6, 1.5],
                   line=[0.7, 1.2, 3.6, 2.1, 1.6, 1.6, 1.9, 2.3, 2.9, 3.5, 2.2, 2.3, 2.6, 2.3, 2.3, 1.9, 2.1, 2.8, 2.2, 2.0],
                   breaks=[0, 1])),
}
LIKE_KIND = {49: 'cagr_columns', 54: 'stacked_dual_axis', 58: 'mini_stack_grid', 59: 'stack_demand_lines',
             66: 'stack_line_inset'}
