"""Family F1 kinds, part B: profile_cards (like 1), breakout_reasons (3), breakout_split_bars (4),
channel_shift_columns (7), pie_breakout_columns (43)."""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import common as C                                   # noqa: E402
import like_f1_base as B                             # noqa: E402
import like_f1_icons as IC                           # noqa: E402
from like_f1_base import T, TL, W, tw, ln, rect, oval  # noqa: E402
from pptx.enum.shapes import MSO_SHAPE               # noqa: E402

S = 'Source: sample data to show the form'
BL, BL_M, BL_L, BL_XL, CYAN, NAVY = '3355F0', '5C7CF0', '9DB0F5', 'D0D9FD', '19B5F0', '1B2A8C'
ORANGE = 'F5A623'
DG = '404040'
INK = '000000'


def _lines_h(job, lines, size):
    return len(lines) * B.pitch(job, size)


def _side_rules(job, cx, y, text_w, half, color, key='rule'):
    """thin rules either side of a centred title line, with a small end tick (the page's section-title style)."""
    a, b = cx - text_w / 2 - 4, cx + text_w / 2 + 4
    if a - (cx - half) > 6:
        ln(job, [(cx - half, y), (a, y)], color, 0.75, key=key)
        ln(job, [(cx - half, y - 3), (cx - half, y + 3)], color, 0.75, key=key)
    if (cx + half) - b > 6:
        ln(job, [(b, y), (cx + half, y)], color, 0.75, key=key)
        ln(job, [(cx + half, y - 3), (cx + half, y + 3)], color, 0.75, key=key)


def _section_title(job, text, cx, y_top, width, size, color, half=None):
    if C.CS.ACTIVE.get('brand'):                  # headings in the brand's main colour, never a pale tint
        color = C.CS.ACTIVE['brand']['main']
        C.CS._fix([color])
    lines = W(job, text, width, size, True)
    TL(job, lines, cx, y_top, size, True, color, valign='top', key='ptitle')     # the panel's heading
    w0 = tw(job, lines[0], size, True)
    _side_rules(job, cx, y_top + B.pitch(job, size) * 0.62, w0, half or (width / 2 + 14), color)
    return _lines_h(job, lines, size)


# ================================================================================================= like 1
def draw_profile_cards(job, spec):
    """rows: [{label, kind: bullets|rings, headers: [..] (rings only), formats}], cards: [{name, rows: [bullets list |
    numbers list]}], colors [field, card, card title], ring_colors. A coloured field with one card per segment; a
    row-label column with an icon per row; rows split by dotted rules: a bullet box, then rows of ringed numbers."""
    W_ = job.w_pt
    H_ = min(job.h_pt, spec.get('height', job.h_pt))
    rows, cards = spec['rows'], spec['cards']
    bg, card_fill, head_c = spec.get('colors', ['4FAE9A', '78C3B3', 'EEE35A'])
    ring_c = spec.get('ring_colors', ['2BB673', 'E6DB3C', '24B4DC'])
    rect(job, (0, 0, W_, H_), bg, key='field')
    sz = 10.0
    lab_w = W_ * 0.125
    gap = 8
    cx0 = lab_w + 6
    n = len(cards)
    cw = (W_ - cx0 - 4 - gap * (n - 1)) / n
    # card names wrap to their card; the name row is as tall as the longest name
    names = [W(job, cd['name'], cw - 10, 14, True) for cd in cards]
    head_h = max(28.0, max(len(n_) for n_ in names) * B.pitch(job, 14) + 10)
    top = 6
    wts = [1.12 if r['kind'] == 'bullets' else (0.98 if len(r.get('headers', [])) <= 2 else 1.1) for r in rows]
    avail = H_ - top - head_h - 6
    rh = [avail * w / sum(wts) for w in wts]
    for j, cd in enumerate(cards):
        x = cx0 + j * (cw + gap)
        B.rbox(job, (x, top, cw, H_ - top - 2), card_fill, radius=0.035, key='card')
        TL(job, names[j], x + cw / 2, top + head_h / 2 + 1, 14, True, head_c, key='cardh')
    y = top + head_h
    icons = ['gem', 'fold', 'tag', 'target']
    for ri, r in enumerate(rows):
        h = rh[ri]
        lines = W(job, r['label'], lab_w - 4, sz + 2.5, True)
        lh = _lines_h(job, lines, sz + 2.5)
        isz = max(10, min(34, h - lh - 14))
        iy = y + (h - isz - lh - 6) / 2
        IC.icon(job, r.get('icon') or icons[ri % len(icons)], lab_w / 2, iy + isz / 2, isz, 'FFFFFF', bg)
        TL(job, lines, lab_w / 2, iy + isz + 4, sz + 2.5, True, 'FFFFFF', valign='top', key='rowlab')
        for j, cd in enumerate(cards):
            x = cx0 + j * (cw + gap)
            val = cd['rows'][ri]
            if r['kind'] == 'bullets':
                bx, by, bw_, bh = x + 7, y + 5, cw - 14, h - 12
                rect(job, (bx, by, bw_, bh), 'F7FBFA', key='box', line='D7DF4E', lw=1.75)
                bs = sz + 1.5                     # the bullets shrink (to the 9 pt floor) to stay inside their box
                while bs > 9 and sum(_lines_h(job, W(job, b, bw_ - 28, bs), bs) for b in val) > bh - 10:
                    bs -= 0.5
                ty = by + 6
                for b in val:
                    bl = W(job, b, bw_ - 28, bs)
                    if ty + _lines_h(job, bl, bs) > by + bh - 3:
                        break
                    oval(job, bx + 12, ty + B.pitch(job, bs) * 0.5, 1.7, '2BB673', key='bul')
                    TL(job, bl, bx + 20, ty, bs, False, '333333', align='l', valign='top', key='bul')
                    ty += _lines_h(job, bl, bs)
            else:
                hd = r['headers']
                m = len(hd)
                sw = cw / m
                hs = sz if m >= 3 else sz + 1
                hl = [W(job, t_, sw - 2, hs) for t_ in hd]
                hh = max(_lines_h(job, l_, hs) for l_ in hl)
                rr = min(23.0, (h - hh - 12) / 2, sw / 2 - 4)
                ry = y + 4 + hh + 6 + rr
                for k in range(m):
                    cxk = x + sw * k + sw / 2
                    TL(job, hl[k], cxk, y + 4, hs, False, 'FFFFFF', valign='top', key='mh')
                    col = ring_c[k % len(ring_c)] if m >= 3 else ring_c[0]
                    oval(job, cxk, ry, rr, 'FFFFFF', col, 3.0, key='ring')
                    f = (r.get('formats') or [None] * m)[k] or {'suffix': '%'}
                    T(job, B.fmtv(val[k], f), cxk, ry, sz + 3.5, False, '333333', key='ring')
        y += h
        if ri < len(rows) - 1:
            ln(job, [(6, y), (W_ - 6, y)], 'FFFFFF', 1.25, 'dot', key='rowrule')


# ================================================================================================= like 3
def draw_breakout_reasons(job, spec):
    """left: {title, categories, values, hatch_last, growth, format}; panel_title; total_label; segments: [{name, value}]
    (bottom -> top); reasons: [{value, text}] (top -> bottom); groups: [{label, from, to, segment}] (reason index ranges
    and the segment that fans out to them). A dark panel with small columns and a growth arrow, a 'next' circle, then
    a framed panel: one stacked column whose segments fan out to rows of ringed shares, braced into groups."""
    W_ = job.w_pt
    H_ = min(job.h_pt, spec.get('height', job.h_pt))
    L = spec['left']
    sz = 9.0
    pw = W_ * 0.30
    dark = spec.get('panel', '4A63E8')
    B.rbox(job, (0, 0, pw, H_), dark, radius=0.03, key='panel')
    tl = W(job, L['title'], pw - 70, sz + 2.5) + ([L['unit']] if L.get('unit') else [])
    TL(job, tl, pw / 2, 14, sz + 2.5, False, 'FFFFFF', valign='top', key='unit')
    w0 = tw(job, tl[0], sz + 2.5)
    _side_rules(job, pw / 2, 14 + B.pitch(job, sz + 2.5) * 0.62, w0, pw / 2 - 14, 'FFFFFF')
    vals = L['values']
    n = len(vals)
    base = H_ * 0.80
    top = H_ * 0.42
    sc = lambda v: base - (base - top) * v / (max(vals) or 1)
    xs, bw, pt = B.slots(pw * 0.12, pw * 0.72, n, 0.52)
    for i, v in enumerate(vals):
        sh = rect(job, (xs[i], sc(v), bw, base - sc(v)), 'FFFFFF')
        if L.get('hatch_last') and i == n - 1:
            B.hatch(sh, '404040', 'FFFFFF', 'dkUpDiag')
        T(job, B.fmtv(v, L.get('format', {'decimals': 1})), xs[i] + bw / 2, sc(v) - 9, sz + 1.5, False, 'FFFFFF', key='val')
        T(job, L['categories'][i], xs[i] + bw / 2, base + 14, sz + 0.5, False, 'FFFFFF', key='cat')
    ln(job, [(pw * 0.07, base), (pw * 0.93, base)], 'C9D2FA', 0.75, key='base')
    if L.get('growth') and n >= 2:
        # the arrow runs clear over both value labels (its head ends past the second bar)
        b = (xs[1] + bw + 10, sc(vals[1]) - 9 - B.pitch(job, sz + 1.5) / 2 - 18)
        a = (xs[0] - 12, min(sc(vals[0]) - 22, b[1] + 12))
        mid = ((a[0] + b[0]) / 2, a[1] - 7)
        P, Ty = B.smooth([a, mid, b], 0.6)
        C.path(job, [dict(pts=P, types=Ty, closed=False)], None, B.pen(ORANGE, 2.2), 'growth', kind='line')
        ux, uy = b[0] - mid[0], b[1] - mid[1]
        m_ = (ux * ux + uy * uy) ** 0.5 or 1
        ux, uy = ux / m_, uy / m_
        hx, hy = b[0] + ux * 6, b[1] + uy * 6
        C.path(job, [dict(pts=[[hx, hy], [b[0] - uy * 4, b[1] + ux * 4], [b[0] + uy * 4, b[1] - ux * 4]], closed=True)], ORANGE,
               None, 'growth')
        gt = L['growth']
        if '{range}' in gt:                       # the growth range is read off the bars, step by step
            rs = [100.0 * (b_ / a_ - 1) for a_, b_ in zip(vals, vals[1:]) if a_]
            lo_, hi_ = int(round(min(rs))), int(round(max(rs)))
            gt = gt.replace('{range}', ('%d%%' % lo_) if lo_ == hi_ else ('%d-%d%%' % (lo_, hi_)))
        T(job, gt, (a[0] + b[0]) / 2 - 2, min(a[1], b[1]) - 10, sz + 6, False, 'F7B84A', key='growth')
    rx = pw + 16
    rect(job, (rx, 0, W_ - rx - 1, H_ - 1), 'FFFFFF', line=BL, lw=1.25, key='frame')
    B.chevron_circle(job, rx, H_ * 0.48, 9, 'FFFFFF', BL, BL)
    tt = spec.get('panel_title', '')
    T(job, tt, rx + 70, 26, sz + 3, False, BL, align='l', key='rt')
    ln(job, [(rx + 26, 27), (rx + 62, 27)], BL, 0.75, key='rule')
    ln(job, [(rx + 26, 24), (rx + 26, 30)], BL, 0.75, key='rule')
    segs = spec['segments']
    tot = sum(s_['value'] for s_ in segs) or 1
    cbx, cbw = rx + 40, max(62.0, W_ * 0.085)
    ctop, cbase = H_ * 0.31, H_ - 30
    colh = cbase - ctop
    seg_c = spec.get('segment_colors', [BL, BL_L, 'BDBDBD'])
    yy = cbase
    srows = []
    for k, s_ in enumerate(segs):
        hh = colh * s_['value'] / tot
        srows.append((yy - hh, hh))
        yy -= hh
    reasons = spec['reasons']
    nr = len(reasons)
    r_top, r_bot = 46, H_ - 26
    rp = (r_bot - r_top) / nr
    ring_x = cbx + cbw + max(110.0, W_ * 0.12)
    box_x0, box_x1 = ring_x + 4, W_ - 112
    fan_c = spec.get('fan_colors', ['3D63F0', 'C2CBFA', 'E3E3E3'])
    for g in spec.get('groups', []):
        k = g.get('segment')
        if k is None:
            continue
        sy0, shh = srows[k]
        ya = r_top + rp * g['from'] + 5
        yb = r_top + rp * (g['to'] + 1) - 5
        fc = fan_c[k % len(fan_c)]
        sh = C.path(job, [dict(pts=[[cbx + cbw, sy0], [ring_x - 4, ya], [ring_x - 4, yb], [cbx + cbw, sy0 + shh]],
                               closed=True)], fc, None, 'fan')
        IC.grad(sh, [(0.0, fc), (0.55, IC.mix(fc, 'FFFFFF', 0.6)), (1.0, 'FFFFFF')], 0)
    for k, s_ in enumerate(segs):
        y0, hh = srows[k]
        fill = seg_c[k % len(seg_c)]
        rect(job, (cbx, y0, cbw, hh), fill)
        lines = W(job, s_['name'], cbw - 4, sz - 0.5) + [B.fmtv(s_['value'], {'suffix': '%'})]
        if len(lines) * B.pitch(job, sz - 0.5) > hh - 3:
            lines = lines[-1:]                    # a segment too thin for its name shows its share only
        TL(job, lines, cbx + cbw / 2, y0 + hh / 2, sz - 0.5, False, 'FFFFFF', key='seg')
    ln(job, [(cbx - 18, cbase), (cbx + cbw + 22, cbase)], BL, 0.75, key='base')
    tl2 = W(job, spec.get('total_label', ''), cbw + 50, sz + 1.5, True)
    TL(job, tl2, cbx + cbw / 2, ctop - 6, sz + 1.5, True, 'F07B22', valign='bottom', key='tot')
    for i, r in enumerate(reasons):
        cy = r_top + rp * i + rp / 2
        rr = min((rp - 10) / 2 + 1, 19)
        bh = min(rp - 10, 2 * rr + 4)
        bx0 = ring_x + rr + 2                    # the frame starts at the ring's edge, clear of its share
        rect(job, (bx0, cy - bh / 2, box_x1 - bx0, bh), 'FFFFFF', line=BL, lw=0.75, key='card')
        B.ring_value(job, ring_x, cy, rr, r['value'] / 100.0, BL, 'B4C2FA', 4.0)
        T(job, B.fmtv(r['value'], {'suffix': '%'}), ring_x, cy, sz + 2, False, BL, key='rv')
        TL(job, W(job, r['text'], box_x1 - ring_x - rr - 14, sz + 0.5), ring_x + rr + 7, cy, sz + 0.5, False, '333333', align='l',
           key='rt')
    for g in spec.get('groups', []):
        ya = r_top + rp * g['from'] + 8
        yb = r_top + rp * (g['to'] + 1) - 8
        B.brace(job, box_x1 + 8, ya, yb, 'right', 7, BL, 0.9)
        TL(job, W(job, g['label'], 92, sz + 2.5), (box_x1 + 15 + W_) / 2, (ya + yb) / 2, sz + 2.5, False, BL, key='grp')


# ================================================================================================= like 4
def draw_breakout_split_bars(job, spec):
    """left_title, columns: [{name, values: [bottom, top]}], labels: [{name, note}] (bottom -> top), panels: [{title,
    bars: [{name, value}], callout, brace: [from, to]}]. Two 100% columns with dashed links and left labels, the small
    segment led by an elbow line to a framed panel of horizontal bar sections with braced callout circles."""
    W_ = job.w_pt
    H_ = min(job.h_pt, spec.get('height', job.h_pt))
    sz = 9.0
    cols = spec['columns']
    labels = spec.get('labels', [])
    lw_ = W_ * 0.16
    ttl_h = _section_title(job, spec.get('left_title', ''), W_ * 0.27, 4, W_ * 0.40, sz + 1.5, BL, W_ * 0.23)
    y_base = H_ - 26
    xs, bw, pt = B.slots(lw_ + 6, W_ * 0.31, len(cols), 0.36)
    colh = min(y_base - ttl_h - 52, 3.9 * bw)
    y_top = y_base - colh
    seg_cols = [[ORANGE, BL], [BL_L, BL], [BL_L, BL]]
    tops = []
    for i, c in enumerate(cols):
        rs, y = [], y_base
        tot = sum(c['values']) or 1
        for k, v in enumerate(c['values']):
            hh = colh * v / tot
            fill = seg_cols[min(i, 2)][k % 2]
            rect(job, (xs[i], y - hh, bw, hh), fill)
            T(job, B.fmtv(v, {'suffix': '%'}), xs[i] + bw / 2, y - hh / 2, sz + 0.5, False, 'FFFFFF', key='val')
            rs.append((y - hh, hh))
            y -= hh
        tops.append(rs)
        TL(job, W(job, c['name'], bw + 4, sz + 0.5, True), xs[i] + bw / 2, y_top - 4, sz + 0.5, True, DG, valign='bottom',
           key='colh')
    for i in range(len(cols) - 1):
        ln(job, [(xs[i] + bw, y_top), (xs[i + 1], y_top)], BL, 0.6, 'dash', key='link')
        for k in range(1, len(tops[i])):
            ln(job, [(xs[i] + bw, tops[i][k][0] + tops[i][k][1]), (xs[i + 1], tops[i + 1][k][0] + tops[i + 1][k][1])], BL, 0.6,
               'dash', key='link')
    ln(job, [(xs[0] - 16, y_base), (xs[-1] + bw + 16, y_base)], BL_L, 0.75, key='base')
    prev_top = None
    for k, lb in enumerate(labels):
        yy, hh = tops[0][k]
        room = xs[0] - 9                          # name and note wrap inside the space left of the column
        nm = W(job, lb['name'], room, sz + 0.5)
        note = W(job, lb.get('note', ''), room, sz)
        bh = _lines_h(job, nm, sz + 0.5) + _lines_h(job, note, sz)
        yc = yy + hh / 2 if k else yy + hh - bh / 2 - 2
        if k and prev_top is not None:            # labels of thin segments keep a gap from the one below
            yc = min(yc, prev_top - 6 - bh / 2)
        y0 = yc - bh / 2
        prev_top = y0
        TL(job, nm, xs[0] - 7, y0, sz + 0.5, False, DG, align='r', valign='top', key='lab')
        TL(job, note, xs[0] - 7, y0 + _lines_h(job, nm, sz + 0.5), sz, False, DG, align='r', valign='top', key='lab')
    px = W_ * 0.525
    rect(job, (px, 0, W_ - px - 1, H_ - 1), 'FAFBFF', line=BL, lw=1.0, key='frame')
    yb = y_base + 9
    ex = xs[0] + bw / 2
    ym = H_ * 0.50
    C.line(job, [(ex, y_base), (ex, yb), (px - 16, yb), (px - 16, ym), (px - 9, ym)], B.pen('F7B84A', 1.0), 'leader')
    B.chevron_circle(job, px, ym, 8.5, 'FFFFFF', BL, BL)
    panels = spec.get('panels', [])
    ph = (H_ - 8) / max(len(panels), 1)
    bar_c = [CYAN, BL, BL_L, BL_XL]
    for pi, P in enumerate(panels):
        y0 = 6 + pi * ph
        th = _section_title(job, P['title'], px + (W_ - px) * 0.36, y0 + 4, (W_ - px) * 0.42, sz + 1.5, BL, (W_ - px) * 0.3)
        bars = P['bars']
        nb = len(bars)
        by0, by1 = y0 + th + 14, y0 + ph - 8
        bp = (by1 - by0) / nb
        # bar names wrap at 62 pt, wider when a name would need more lines than its row holds (or start on one word)
        lw_ = 62.0
        while lw_ < 150 and any(len(W(job, b['name'], lw_, sz - 0.5)) * B.pitch(job, sz - 0.5) > bp - 2 or
                                (len(W(job, b['name'], lw_, sz - 0.5)) > 1 and ' ' not in W(job, b['name'], lw_, sz - 0.5)[0])
                                for b in bars):
            lw_ += 8
        labw = max(tw(job, l_, sz - 0.5) for b in bars for l_ in W(job, b['name'], lw_, sz - 0.5)) + 4
        bx0 = px + 16 + labw
        bmax = (W_ - px) * 0.48 - labw
        vmax = max(b['value'] for b in bars) or 1
        ends = []
        for k, b in enumerate(bars):
            cy = by0 + bp * k + bp / 2
            bh = min(bp * 0.5, 22.0)                  # half the row, as on the liked page (0.3 in at most)
            wv = bmax * b['value'] / vmax
            rect(job, (bx0, cy - bh / 2, max(wv, 1.5), bh), bar_c[k % len(bar_c)])
            TL(job, W(job, b['name'], lw_, sz - 0.5), bx0 - 5, cy, sz - 0.5, False, '404040', align='r', key='blab')
            vt = B.fmtv(b['value'], {'suffix': '%'})
            T(job, vt, bx0 + wv + 5, cy, sz + 0.5, True, BL, align='l', key='bval')
            ends.append((cy, bx0 + wv + 5 + tw(job, vt, sz + 0.5, True)))
        if pi == 0:
            ln(job, [(bx0, by0), (bx0, by1)], '7F7F7F', 0.5, key='axis')
        circ_cx = W_ - (W_ - px) * 0.17
        br = P.get('brace')
        if br:
            a, b2 = br
            bxr = max(e[1] for e in ends[a:b2 + 1]) + 6
            B.brace(job, bxr, ends[a][0] - 6, ends[b2][0] + 6, 'right', 5, ORANGE, 0.9)
        if P.get('callout'):
            rr = min((W_ - px) * 0.155, ph * 0.36)
            ccy = y0 + ph * 0.55
            oval(job, circ_cx, ccy, rr, 'F7B84A', key='call')
            TL(job, W(job, P['callout'], rr * 1.55, sz + 0.5, True), circ_cx, ccy, sz + 0.5, True, '3A2A00', key='call')


# ================================================================================================= like 7
def draw_channel_shift_columns(job, spec):
    """left_title, years, segments: [names] (bottom -> top), values: [[per segment] per year] (100% each), sales: {title,
    year, note, values (per segment, 0 = absent), amounts (per segment or None), unit}, takeaways: [text]. 100% columns
    linked by dashed lines at every boundary, a column of segment names with dashed leaders to a breakdown column with
    boxed amounts, and a dark takeaways panel."""
    W_ = job.w_pt
    H_ = min(job.h_pt, spec.get('height', job.h_pt))
    sz = 8.5
    years, segs, V = spec['years'], spec['segments'], spec['values']
    cols = spec.get('colors', [NAVY, '00AEEF', 'D9D9D9', '57C7C0', BL_M, BL, BL_L])
    tk = spec.get('takeaways')
    fw = W_ * 0.80 if tk else W_
    rect(job, (0, 0, fw, H_ - 1), None, line=BL, lw=1.0, key='frame')
    y_top, y_base = 52, H_ - 22
    colh = y_base - y_top
    left_w = fw * 0.47
    xs, bw, pt = B.slots(8, left_w, len(years), 0.37)
    _section_title(job, spec.get('left_title', ''), 8 + left_w / 2, 6, left_w * 0.55, sz + 2.5, BL, left_w / 2 - 6)

    def stack(vals):
        tot = sum(vals) or 1
        out, y = [], y_base
        for v in vals:
            hh = colh * v / tot
            out.append((y - hh, hh))
            y -= hh
        return out

    def tcol(fill):
        return DG if fill == 'D9D9D9' else ('FFFFFF' if C._lum(fill) < 0.45 else NAVY)

    allr = []
    thin = []                                # per column: boxes of the thin-segment labels set just outside its right edge
    lp = B.pitch(job, sz)

    def thin_labels(x_edge, rs, vals):
        out, last_y = [], -1e9
        for k in range(len(rs) - 1, -1, -1):   # top down, each label at least one line under the one above
            yy, hh = rs[k]
            if hh <= 0 or hh >= sz * 1.25:
                continue
            lab = B.fmtv(vals[k], {'suffix': '%'})
            yl = max(yy + hh / 2, last_y + lp)
            yl = min(yl, y_base - lp * 0.5)
            T(job, lab, x_edge + 3, yl, sz, False, DG, align='l', key='val')
            out.append((x_edge + 3, yl - lp / 2, x_edge + 3 + tw(job, lab, sz, True) + 2, yl + lp / 2))
            last_y = yl
        return out

    for i, vals in enumerate(V):
        rs = stack(vals)
        allr.append(rs)
        for k, (yy, hh) in enumerate(rs):
            if hh > 0:
                rect(job, (xs[i], yy, bw, hh), cols[k % len(cols)])
        for k, (yy, hh) in enumerate(rs):
            if hh <= 0 or hh < sz * 1.25:
                continue
            fill = cols[k % len(cols)]
            T(job, B.fmtv(vals[k], {'suffix': '%'}), xs[i] + bw / 2, yy + hh / 2, sz, False, tcol(fill), key='val')
        # thin segment: its label stands just past the column's right edge (as on the liked page)
        thin.append(thin_labels(xs[i] + bw, rs, vals))
        T(job, years[i], xs[i] + bw / 2, y_base + 10, sz, False, DG, key='cat')

    def clear_x(x, y, boxes):
        # a dashed link or leader starts past any thin label it would run through or touch
        for b_ in boxes:
            if b_[1] - 5 <= y <= b_[3] + 5:
                x = max(x, b_[2] + 5)
        return x
    for i in range(len(V) - 1):
        for k in range(len(segs)):
            ya, yb = allr[i][k][0], allr[i + 1][k][0]
            ln(job, [(clear_x(xs[i] + bw, ya, thin[i]), ya), (xs[i + 1], yb)], '8FA2F2', 0.6, 'dash', key='link')
    ln(job, [(4, y_base), (fw - 8, y_base)], 'B4C2FA', 0.75, key='base')
    sl = spec['sales']
    sv = sl['values']
    sbw = bw * 1.15
    sbx = fw - 44 - sbw
    srs = stack(sv)
    lx0 = xs[-1] + bw
    last = allr[-1]
    namex = (lx0 + sbx) / 2
    k_low = next((k for k, v in enumerate(sv) if v > 0), 0)
    C.path(job, [dict(pts=[[lx0, y_top], [sbx, y_top], [sbx, y_base], [lx0, last[k_low][0] + last[k_low][1]]],
                      closed=True)], 'EEF1FD', None, 'fan')
    tt = W(job, sl.get('title', ''), sbw + 30, sz + 2.5)
    TL(job, tt, sbx + sbw / 2, 4, sz + 2.5, False, BL, valign='top', key='st')
    _side_rules(job, sbx + sbw / 2, 4 + B.pitch(job, sz + 2.5) * 0.62, tw(job, tt[0], sz + 2.5), sbw / 2 + 40, BL)
    T(job, sl.get('note', ''), namex, y_top - 8, sz - 0.5, False, DG, key='note')
    T(job, '%', sbx + sbw / 2, y_top - 8, sz - 0.5, False, INK, key='unit')
    T(job, sl.get('unit', ''), fw - 4, y_top - 8, sz - 1, True, INK, align='r', key='unit')
    for k, (yy, hh) in enumerate(srs):
        if sv[k] <= 0:
            continue
        fill = cols[k % len(cols)]
        rect(job, (sbx, yy, sbw, hh), fill)
        T(job, B.fmtv(sv[k], {'suffix': '%'}), sbx + sbw / 2, yy + hh / 2, sz, False, tcol(fill), key='val')
        am = (sl.get('amounts') or [None] * len(sv))[k]
        if am is not None:
            bxw = 26
            rect(job, (sbx + sbw + 6, yy + hh / 2 - 6, bxw, 12), 'FFFFFF', line=BL, lw=0.75, key='plate')   # the amount's plate
            T(job, B.fmtv(am, {'decimals': 1}), sbx + sbw + 6 + bxw / 2, yy + hh / 2, sz - 0.5, False, BL, key='amt')
    T(job, sl.get('year', ''), sbx + sbw / 2, y_base + 10, sz, False, DG, key='cat')
    prev = 1e9
    pch = B.pitch(job, sz + 1) * 1.05
    ycs = []
    for k in range(len(segs)):            # bottom up, so thin bottom segments push their names apart
        yy, hh = last[k]
        yc = min(yy + hh / 2, prev - pch, y_base - pch * 0.75)
        prev = yc
        ycs.append(yc)
    top_ok = y_top + pch * 0.7                    # the names stay under the '(based on poll)' note
    if ycs and min(ycs) < top_ok:
        prev = None                               # top down now: each name at least one pitch under the one above
        for k in range(len(ycs) - 1, -1, -1):
            lim = top_ok if prev is None else prev + pch
            ycs[k] = max(ycs[k], lim)
            prev = ycs[k]
    for k in range(len(segs)):
        yy, hh = last[k]
        yc = ycs[k]
        nm = segs[k]
        wv = tw(job, nm, sz + 1)
        T(job, nm, namex, yc, sz + 1, False, DG, key='name')
        ln(job, [(clear_x(lx0, yy + hh / 2, thin[-1]), yy + hh / 2), (namex - wv / 2 - 6, yc)], '8FA2F2', 0.6, 'dash',
           key='lead')
        if sv[k] > 0:
            sy, sh = srs[k]
            ln(job, [(namex + wv / 2 + 6, yc - 3), (sbx - 3, sy + sh / 2)], '8FA2F2', 0.6, 'dash', key='lead')
    if tk:
        px = fw + 10
        rect(job, (px, 0, W_ - px, H_ - 1), '3B55E6', key='panel')
        B.chevron_circle(job, fw, H_ * 0.45, 8, 'FFFFFF', BL, BL)
        pwid = W_ - px
        hdr = spec.get('takeaway_title', 'Key takeaways')
        hw = tw(job, hdr, sz + 2.5) + 22
        B.rbox(job, (px + (pwid - hw) / 2, 18, hw, 22), 'C9D3FB', radius=0.5, key='pillbox')
        T(job, hdr, px + pwid / 2, 29, sz + 2.5, False, BL, key='pill')
        ty = H_ * 0.26
        for j, t_ in enumerate(tk):
            lines = W(job, t_, pwid - 20, sz + 3)
            TL(job, lines, px + 10, ty, sz + 3, False, 'FFFFFF', align='l', valign='top', key='tk')
            ty += _lines_h(job, lines, sz + 3) + 14
            if j < len(tk) - 1:
                ln(job, [(px + 10, ty), (W_ - 10, ty)], 'C9D3FB', 0.75, 'dot', key='tkrule')
                ty += 16


# ================================================================================================= like 43
def draw_pie_breakout_columns(job, spec):
    """heading, note, pie: [{name, value}] (clockwise from 9 o'clock), broken: index of the slice broken out,
    columns: [{name, segments: [{name, value, color}] (bottom -> top)}]. A pie with large in-slice labels and side
    labels with leaders for small slices; one slice led by a line to 100% columns labelled at the top of each segment."""
    W_, H_ = job.w_pt, job.h_pt
    sz = 8.5
    pie = spec['pie']
    pc = spec.get('pie_colors', ['0A7CFF', '1F9A8F', '2A7470', '76A9A4', 'B9D7EE', 'AFC0D8', 'D5DCE6'])
    T(job, spec.get('heading', ''), 0, 6, sz + 4, False, '1C2B39', align='l', valign='top', key='head')
    T(job, spec.get('note', ''), 0, 28, sz - 0.5, False, '555555', align='l', valign='top', key='note')
    pr = min(H_ * 0.31, W_ * 0.17)
    note_b = 28 + B.pitch(job, sz - 0.5)
    pcx, pcy = W_ * 0.31, max(note_b + 16 + pr, (H_ - 26) * 0.50)
    tot = sum(p['value'] for p in pie) or 1
    a = 270.0
    mids = []
    for k, p in enumerate(pie):
        sweep = 360.0 * p['value'] / tot
        B.pie_slice(job, pcx, pcy, pr, a, a + sweep, pc[k % len(pc)], 'FFFFFF', 1.5)
        mids.append((a, a + sweep))
        a += sweep
    side, thin = [], set()
    for k, p in enumerate(pie):
        a0, a1 = mids[k]
        am = (a0 + a1) / 2
        big = (a1 - a0) >= 50
        rr = pr * ((0.45 if (a1 - a0) > 120 else 0.6) if big else (0.8 if (a1 - a0) < 22 else 0.72))
        px_, py_ = B.arc_pts(pcx, pcy, rr, am, am, 1)[0]
        if big:
            import math as _m
            chord = 2 * rr * _m.sin(_m.radians(min(a1 - a0, 180) / 2)) * 0.85   # the slice's width at the label
            nl = W(job, p['name'], min(pr * 0.8, max(chord, pr * 0.4)), sz + 1.5)
            TL(job, nl, px_, py_ - 10, sz + 1.5, False, 'FFFFFF', valign='bottom', key='pl')
            T(job, B.fmtv(p['value'], {'suffix': '%'}), px_, py_ + 5, sz + 12, True, 'FFFFFF', key='pv')
        else:
            if (a1 - a0) >= 14:
                T(job, B.fmtv(p['value'], {'suffix': '%'}), px_, py_, sz + 3, True, 'FFFFFF', key='pv')
            else:
                thin.add(k)                    # a sliver's value goes out with its name, never squeezed inside
            side.append((k, am))
    # elbow leaders as on the page: each label sits right aligned just left of its slice, a short level rule runs to
    # the pie and turns into the slice; a slice at the bottom gets its label under the pie with a rule that turns up.
    prev_b = -1e9
    for k, am in sorted(side, key=lambda q: B.arc_pts(pcx, pcy, pr, q[1], q[1], 1)[0][1]):
        ex, ey = B.arc_pts(pcx, pcy, pr, am, am, 1)[0]
        ix, iy = B.arc_pts(pcx, pcy, pr - 6, am, am, 1)[0]
        nm_ = pie[k]['name'] + ((' ' + B.fmtv(pie[k]['value'], {'suffix': '%'})) if k in thin else '')
        lines = W(job, nm_, 78, sz + 0.5)
        hgt = _lines_h(job, lines, sz + 0.5)
        if 160 <= am % 360 <= 200:            # bottom slice: label below the pie
            ly = max(pcy + pr + 8 + hgt / 2, prev_b + 6 + hgt / 2)
            lr = ix - 22
            TL(job, lines, lr, ly, sz + 0.5, False, '333333', align='r', key='sl')
            C.line(job, [(lr + 5, ly), (ix, ly), (ix, iy)], B.pen('BFBFBF', 0.75), 'lead')
        else:
            ly = max(ey, prev_b + 8 + hgt / 2)
            lr = min(ex, pcx - pr * 0.35) - 30
            TL(job, lines, lr, ly, sz + 0.5, False, '333333', align='r', key='sl')
            kx = min(ex, pcx) - 10
            C.line(job, [(lr + 5, ly), (kx, ly), (ix, iy)], B.pen('BFBFBF', 0.75), 'lead')
        prev_b = ly + hgt / 2
    cols = spec['columns']
    cx0 = W_ * 0.565
    xs, bw, pt = B.slots(cx0, W_ - cx0 - 2, len(cols), 0.22)
    y_top, y_base = 4, H_ - 26
    colh = y_base - y_top
    bk = spec.get('broken')
    if bk is not None:
        a0, a1 = mids[bk]
        ex, ey = B.arc_pts(pcx, pcy, pr, (a0 + a1) / 2 - 6, (a0 + a1) / 2 - 6, 1)[0]
        yl = max(ey + 20, y_base - colh * 0.13)
        C.line(job, [(ex, ey), (ex + (yl - ey) * 0.8, yl), (xs[0], yl)], B.pen('0A7CFF', 0.9), 'lead')
    for i, c in enumerate(cols):
        y = y_base
        segs = c['segments']
        tot = sum(s_['value'] for s_ in segs) or 1
        for k, s_ in enumerate(segs):
            hh = colh * s_['value'] / tot
            fill = s_.get('color', '0A7CFF')
            rect(job, (xs[i], y - hh, bw, hh), fill)
            tc = 'FFFFFF' if C._lum(fill) < 0.4 else '555555'
            nm = W(job, s_['name'], bw - 10, sz)
            vtxt = B.fmtv(s_['value'], {'suffix': '%'})
            if len(nm) == 1 and hh < 3 * B.pitch(job, sz):
                T(job, nm[0], xs[i] + 5, y - hh + 3, sz, False, tc, align='l', valign='top', key='sn')
                T(job, vtxt, xs[i] + 8 + tw(job, nm[0], sz), y - hh + 3, sz, True, tc, align='l', valign='top', key='sv')
            else:
                TL(job, nm, xs[i] + 5, y - hh + 4, sz, False, tc, align='l', valign='top', key='sn')
                T(job, vtxt, xs[i] + 5, y - hh + 7 + _lines_h(job, nm, sz), sz, True, tc, align='l', valign='top', key='sv')
            y -= hh
        TL(job, W(job, c['name'], pt - 2, sz), xs[i] + bw / 2, y_base + 4, sz, False, '555555', valign='top', key='cat')
    ln(job, [(xs[0] - 4, y_base), (xs[-1] + bw + 4, y_base)], 'D0D0D0', 0.75, key='base')


DRAW = {
    'profile_cards': draw_profile_cards,
    'breakout_reasons': draw_breakout_reasons,
    'breakout_split_bars': draw_breakout_split_bars,
    'channel_shift_columns': draw_channel_shift_columns,
    'pie_breakout_columns': draw_pie_breakout_columns,
}

GR, GD, BLU, LT, RG, LG = '66788A', '0A7CFF', '00677F', '7B9CF0', '1D3D3F', 'D5D9DE'
EXAMPLES = {
    'profile_cards': dict(
        title='Urban Explorers are 18% of all premium buyers', subtitle='Profile of the three largest buyer groups', source=S,
        rows=[dict(label='Mindset', kind='bullets', icon='gem'),
              dict(label='Age and town band', kind='rings', icon='fold', headers=['% aged 22-34', '% in large towns']),
              dict(label='Buying habits', kind='rings', icon='tag',
                   headers=['% of all premium buyers', 'Yearly spend (EUR,K)', '% of online contacts'],
                   formats=[None, {'decimals': 1}, None])],
        cards=[dict(name='Quiet Collector', rows=[['Long-time premium buyer who follows craft, not trends',
                                                   'Wants rare pieces and made-to-order fits'],
                                                  [29, 47], [9, 26.5, 52]]),
               dict(name='Urban Explorer', rows=[['Tries new labels and builds a personal style',
                                                  'Well informed and quick to share'],
                                                 [51, 73], [18, 11.8, 71]]),
               dict(name='Fresh Achiever', rows=[['Buys to mark success and be seen',
                                                  'New to premium goods, still learning the codes'],
                                                 [46, 38], [21, 6.7, 58]])]),
    'breakout_reasons': dict(
        title='Premium market to grow 29-30% a year', subtitle='Market size and reasons for higher spend', source=S,
        left=dict(title='Premium market size in the home region', unit='(EUR 10bn)', categories=['2022', '2023F', '2024F'],
                  values=[3.1, 4.0, 5.2], hatch_last=True, growth='+{range}'),
        panel_title='Why buyers in the home region spend more on premium goods',
        total_label='About EUR 10bn market growth',
        segments=[dict(name='Buyers choose to spend more', value=22), dict(name='Buy at home by choice', value=36),
                  dict(name='Buy at home as trips are cut', value=42)],
        reasons=[dict(value=58, text='More ways to shop near home'), dict(value=54, text='Wider range in local stores, better care'),
                 dict(value=49, text='Treats bought as a personal reward'), dict(value=45, text='Growing taste for top-end goods')],
        groups=[{'label': 'Better home shopping setting', 'from': 0, 'to': 1, 'segment': 1},
                {'label': 'New ways of spending', 'from': 2, 'to': 3, 'segment': 0}]),
    'breakout_split_bars': dict(
        title='Recent buyers are mostly born after 1992', subtitle='Buyer base and spend by first premium purchase', source=S,
        left_title='Split of premium buyer base and sales by the year of first premium buy',
        columns=[dict(name='Buyer base', values=[22, 78]), dict(name='Spending', values=[15, 85])],
        labels=[dict(name='Recent buyers', note='(First premium buy in 2022 or later)'),
                dict(name='Long-time buyers', note='(First premium buy before 2022)')],
        panels=[dict(title='Age split of recent premium buyers', bars=[dict(name='Born 80-84', value=7), dict(name='Born 85-91', value=29),
                                                                     dict(name='Born 92-97', value=38), dict(name='Born 98-04', value=26)],
                     brace=[2, 3], callout='Two in three recent buyers born after 1992'),
                dict(title='Spend split of recent premium buyers', bars=[dict(name='Top spenders', value=9),
                                                                       dict(name='Middle spenders', value=38),
                                                                       dict(name='Light spenders', value=53)],
                     brace=[0, 1], callout='Nearly half spend over EUR 30k a year')]),
    'channel_shift_columns': dict(
        title='Stores lead; web is rising fast', subtitle='Share of last purchases by route, %', source=S,
        left_title='Route used for the last premium purchase',
        years=['2020', '2021', '2022'],
        segments=['Agent buyer', 'Store abroad', 'Store at home', 'Foreign web store', 'Local web store', 'App mini shop',
                  'Label web site'],
        values=[[9, 36, 41, 4, 6, 2, 2], [3, 9, 52, 9, 12, 7, 8], [2, 5, 46, 12, 13, 9, 13]],
        sales=dict(title='Value split in home region', year='2022', note='( based on poll )', unit='EUR 10bn',
                   values=[0, 0, 71, 7, 6, 6, 10], amounts=[None, None, 3.6, 0.4, 0.3, 0.3, 0.5]),
        takeaway_title='Main points',
        takeaways=['Web routes are used often but for smaller tickets, now near 1/3 of all orders',
                   'Stores at home stay the main route and bring the biggest share of value']),
    'pie_breakout_columns': dict(
        title='Social apps lead chat and live selling', subtitle='Share of web spend by platform and player type, %', source=S,
        heading='Chat and social apps take most of the other web spend',
        note='% of web spend by platform (left) and by player type (right)',
        pie=[dict(name='Web market-places', value=47), dict(name='Alternative shopping', value=25),
             dict(name='Food apps + super apps', value=9), dict(name='Big label own sites', value=8),
             dict(name='Big store own sites', value=5), dict(name='Small web shops', value=6)],
        broken=1,
        columns=[dict(name='Chat selling', segments=[dict(name='Social apps', value=49, color=GD),
                                                     dict(name='Pure chat apps', value=33, color=BLU),
                                                     dict(name='Others', value=18, color=GR)]),
                 dict(name='Live selling', segments=[dict(name='Social apps', value=55, color=GD),
                                                     dict(name='Web market- place', value=36, color=LT),
                                                     dict(name='Others', value=9, color=GR)]),
                 dict(name='Listings', segments=[dict(name='Social apps', value=38, color=GD),
                                                 dict(name='Area players', value=21, color=RG),
                                                 dict(name='Others', value=41, color=GR)]),
                 dict(name='Group buying', segments=[dict(name='Area players', value=19, color=RG),
                                                     dict(name='Small local sellers', value=31, color=LG),
                                                     dict(name='Others', value=50, color=GR)])]),
}
LIKE_KIND = {1: 'profile_cards', 3: 'breakout_reasons', 4: 'breakout_split_bars', 7: 'channel_shift_columns',
             43: 'pie_breakout_columns'}
