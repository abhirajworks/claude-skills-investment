"""F4 kinds, part A: bump_chart (like 5), trend_line_table (like 6), check_table (like 12),
quartile_heat_table (like 13), rank_table (like 23)."""
import common as C
import like_f4_util as U
from like_f4_util import T, TL, tw, wrap, pitch

BLUE = '2D55E6'


def _ink(fill, dark='333333'):
    """white or dark text, whichever reads better on the shade the fill is drawn in (the brand shade when one is set)."""
    f = C.CS.colour(fill) if C.CS.ACTIVE.get('brand') else fill
    return 'FFFFFF' if C.CS.contrast('FFFFFF', f) >= C.CS.contrast(dark, f) else dark


# ================================================================================================= like 5
def _wrap_width(runs, width, size, bullet=None):
    """a wrap width at most width whose last line is not one short word alone (an orphan): narrows in 4 pt steps."""
    ind = tw(bullet + ' ', size) + 1 if bullet else 0
    for k in range(10):
        w = width - 4 * k
        ls = U.rich_layout(runs, w - ind, size)
        if len(ls) < 2 or len(ls[-1]) > 1 or len(ls[-1][0][0]) > 12:
            return w
    return width


def draw_bump_chart(job, spec):
    """periods, ranks: [[name in rank order] per period], colors: {name: hex}, panel_title?, notes_title?,
    notes: [[(text, bold, color)...] per note] (optional right panel)."""
    W, H = job.w_pt, job.h_pt
    periods, ranks, colors = spec['periods'], spec['ranks'], spec.get('colors', {})
    if C.CS.ACTIVE.get('brand'):
        # every tracked item gets its own shade (series, in the order items first appear), so no two share a fill
        items = []
        for col_ in ranks:
            for nm_ in col_:
                if nm_ not in items:
                    items.append(nm_)
        colors = dict(zip(items, C.CS.series_colours(len(items))))
    notes = spec.get('notes')
    n, m = len(periods), max(len(r) for r in ranks)
    cw = W * 0.655 if notes else W
    if spec.get('background', True):
        # one grey band across the full slide width, behind the chart and the takeaways (as on the liked page)
        U.page_band(job, -8, None, 'F0F0F0')
    top = 0
    if spec.get('panel_title'):
        s = 10.5
        tx = tw(spec['panel_title'], s)
        T(job, spec['panel_title'], cw / 2, 9, s, color=BLUE, align='c', key='ptitle')
        for a, b in ((2, cw / 2 - tx / 2 - 3), (cw / 2 + tx / 2 + 3, cw - 2)):
            U.line(job, [(a, 9), (b, 9)], BLUE, 0.6)
        for xx in (2, cw - 2):
            U.line(job, [(xx, 6.5), (xx, 11.5)], BLUE, 0.6)
        top = 19
    U.rect(job, (1, top, cw - 2, H - top - 1), 'F8F8FA', 'frame', line='C5CBEF', lw=0.75)
    x0, xr = 34.0, cw - 8
    tip = 9.0
    P = (xr - tip - x0) / n
    hy, hh = top + 9, max(16.0, (H - top) * 0.062)
    for i, p in enumerate(periods):
        xa = x0 + i * P + (2.5 if i else 0)
        xb = x0 + (i + 1) * P - 2.5
        ym = hy + hh / 2
        pts = [(xa, hy), (xb, hy), (xb + tip, ym), (xb, hy + hh), (xa, hy + hh)]
        if i:
            pts.append((xa + tip, ym))
        U.poly(job, pts, '9C9C9C', None, 'chev')
        T(job, p, (xa + (tip if i else 0) + xb + tip * 0.3) / 2, ym, 11, color='FFFFFF', align='c', key='period')
    y0 = hy + hh + 8
    pit = (H - 6 - y0) / m
    bh = pit * 0.6
    bw = P * 0.75
    pos = {}
    for i, col in enumerate(ranks):
        for r, name in enumerate(col):
            pos[(i, name)] = (x0 + i * P + 3, y0 + r * pit + (pit - bh) / 2)
    # connectors first, boxes on top; an item that skips a column links to the next column that holds it
    for i in range(n - 1):
        for name in ranks[i]:
            nxt = next((j for j in range(i + 1, n) if (j, name) in pos), None)
            if nxt is None or any((j, name) in pos for j in range(i + 1, nxt)):
                continue
            ax, ay = pos[(i, name)]; bx, by = pos[(nxt, name)]
            U.line(job, [(ax + bw, ay + bh / 2), (bx, by + bh / 2)], colors.get(name, '9C9C9C'), 0.75, key='link')
    for (i, name), (bx, by) in pos.items():
        fill = colors.get(name, 'C9D1EE')
        U.rect(job, (bx, by, bw, bh), fill, 'box')
        ink = '2A3A9A' if U.lum(fill) > 0.55 else 'FFFFFF'
        s = 8.5
        if tw(name, s, True) <= bw - 5:
            T(job, name, bx + bw / 2, by + bh / 2, s, True, ink, 'c', key='item')
        else:
            s = 7.5
            ls = wrap(name, s, bw - 4, True)[:2]
            TL(job, ls, bx + bw / 2, by + bh / 2, s, True, ink, 'c', key='item', pitch=min(pitch(s), bh / 2 + 1.0))
    # rank ladder
    rx = x0 / 2 + 1
    rr = min(pit * 0.3, 8.5)
    for r in range(m - 1):                    # the ladder runs between the rank circles, never through their numbers
        U.line(job, [(rx, y0 + (r + 0.5) * pit + rr + 1), (rx, y0 + (r + 1.5) * pit - rr - 1)], BLUE, 0.75)
    ye = y0 + (m - 0.5) * pit + rr
    U.line(job, [(rx, ye + 1), (rx, ye + 5)], BLUE, 0.75)
    U.arrow(job, (rx, ye + 5), (rx, ye + 10), BLUE, 0.75, 3.5, open_head=False)
    for r in range(m):
        cy = y0 + (r + 0.5) * pit
        U.circle(job, rx, cy, rr, 'D3D9EC', key='rank')
        T(job, str(r + 1), rx, cy, 9.5, color=BLUE, align='c', key='rank')
    if notes:
        nx = cw + 12
        nw = W - nx - 1
        U.chevron_btn(job, cw + 6, H / 2, 6.5, BLUE, 'FFFFFF')
        top = 0
        U.rect(job, (nx, top, nw, 19), '2D55E6', 'nhead')
        T(job, spec.get('notes_title', 'Key takeaways'), nx + nw / 2, top + 9.5, 10.5, color='FFFFFF', align='c', key='nhead')
        U.rect(job, (nx, top + 19, nw, H - top - 20), 'FFFFFF', 'npanel', line='D6DBEF', lw=0.5)
        py0, py1 = top + 24, H - 5
        gap = 4
        s = spec.get('notes_size', 11.0)
        while True:
            wds = [_wrap_width(t, nw - 22, s, '•') for t in notes]
            cnt = [U.rich_lines(t, w_, s, bullet='•') for t, w_ in zip(notes, wds)]
            need = sum(c * pitch(s) + 10 for c in cnt) + gap * (len(notes) - 1)
            if need <= py1 - py0 or s <= 6:
                break
            s -= 0.25
        extra = (py1 - py0 - need) / len(notes)
        y = py0
        for t, c, w_ in zip(notes, cnt, wds):
            h = c * pitch(s) + 10 + extra
            U.rect(job, (nx + 5, y, nw - 10, h), 'E3E7F1', 'note')
            U.rich(job, t, nx + 11, y + (h - c * pitch(s)) / 2 + pitch(s) / 2, w_, s, bullet='•',
                   bullet_color=BLUE, key='note')
            y += h + gap


# ================================================================================================= like 6
def draw_trend_line_table(job, spec):
    """cols, groups: [{name, from, to}] (pill over columns), rows: [{name, icon, values, up: [col]}],
    top_k (shade the top k per column), callout: {row, cols: [a, b], text}, legend: {shade, up}, notes: [[str]] per row,
    panel_title, format {suffix}."""
    W, H = job.w_pt, job.h_pt
    cols, rows = spec['cols'], spec['rows']
    nc, nr = len(cols), len(rows)
    suf = spec.get('format', {}).get('suffix', '%')
    notes = spec.get('notes')
    U.page_band(job, -8, None, 'EDEDED')
    # the uplift marks stand out from the shaded cells: brand dark when a brand is set (not a tint of the cell shade)
    up_c = 'F08A24'
    if C.CS.ACTIVE.get('brand'):
        up_c = C.CS.ACTIVE['brand']['dark']
        C.CS._fix([up_c])
    tx0 = W * 0.168
    tx1 = W * (0.622 if notes else 0.985)
    cwid = (tx1 - tx0) / nc
    # title with rules
    yt = 9
    if spec.get('panel_title'):
        s = 11
        mid = (tx0 + tx1) / 2 - W * 0.04
        w_ = tw(spec['panel_title'], s)
        T(job, spec['panel_title'], mid, yt, s, color=BLUE, align='c', key='ptitle')
        U.line(job, [(W * 0.03, yt), (W * 0.03 + 42, yt)], BLUE, 0.75)
        U.line(job, [(W * 0.03, yt - 2.5), (W * 0.03, yt + 2.5)], BLUE, 0.75)
        U.line(job, [(tx1 - 42, yt), (tx1, yt)], BLUE, 0.75)
        U.line(job, [(tx1, yt - 2.5), (tx1, yt + 2.5)], BLUE, 0.75)
    pill_y, pill_h = 19, 36
    for g in spec.get('groups', []):
        a, b = g['from'], g['to']
        x, w = tx0 + a * cwid + 2, (b - a + 1) * cwid - 4
        U.rrect(job, (x, pill_y, w, pill_h), BLUE, radius=0.5, key='pill')
        ls = wrap(g['name'], 8.5, w - 22)[:3]
        TL(job, ls, x + w / 2, pill_y + pill_h / 2, 8.5, color='FFFFFF', align='c', key='pill')
    # column heads: wrapped at the drawn size, the head row as tall as the longest head
    hy = pill_y + pill_h + 3
    heads = [wrap(c, 7.5, cwid - 8)[:3] for c in cols]
    hh = max(30.0, max(len(l) for l in heads) * pitch(7.5) + 6)
    for j, c in enumerate(cols):
        x = tx0 + j * cwid
        U.rect(job, (x + 1.5, hy, cwid - 3, hh), 'FFFFFF', 'chead')
        ls = heads[j]
        if len(ls) == 1:
            T(job, c, x + cwid / 2, hy + hh / 2 + 2, 10, color='333333', align='c', key='chead')
        else:
            TL(job, ls, x + cwid / 2, hy + hh / 2 + 1, 7.5, color='333333', align='c', key='chead')
    ry0 = hy + hh + 4
    rp = (H - 4 - ry0) / nr
    # shading of the top k per column
    k = spec.get('top_k', 3)
    for j in range(nc):
        if j == 0 and spec.get('skip_first_shade', True):
            continue
        order = sorted(range(nr), key=lambda i: -rows[i]['values'][j])[:k]
        for i in order:
            U.rect(job, (tx0 + j * cwid, ry0 + i * rp, cwid, rp), 'D5DCF8', 'shade')
    allv = [v for r in rows for v in r['values']]
    lo, hi = min(allv), max(allv)
    span = (hi - lo) or 1
    for i in range(nr + 1):
        y = ry0 + i * rp
        U.line(job, [(tx0, y), (tx1, y)], '8E9FEA', 0.6, 'dash', key='rowsep')
    co = spec.get('callout')
    co_box = None
    co_lab = False
    if co:
        i_, (a_, b_) = co['row'], co['cols']
        w_ = max((b_ - a_) * cwid + 12, tw(co['text'], 9) + 22)
        cx_ = tx0 + (a_ + b_ + 1) / 2 * cwid
        y_ = ry0 + (i_ + 1) * rp - 9
        # the pill sits low in its row, or high when a value of the columns it spans would sit under it
        vals_ = rows[i_]['values']
        mean_ = sum(vals_) / len(vals_)
        lo_, hi_ = min(v for r in rows for v in r['values']), max(v for r in rows for v in r['values'])
        span_ = (hi_ - lo_) or 1
        labs_ = [ry0 + i_ * rp + rp * max(0.36, min(0.84, 0.6 + (mean_ - vals_[j] ) / span_ * 0.42)) - 9
                 for j in range(a_, min(b_ + 1, len(vals_)))]
        # every value tag on the table (same rule as drawn below), then the pill's place nearest its row's bottom
        # line where it covers no tag (scanning both rows it can touch)
        tags_ = []
        for ri_, r_ in enumerate(rows):
            vs_ = r_['values']
            mn_ = sum(vs_) / len(vs_)
            for j_, v_ in enumerate(vs_):
                py_ = ry0 + ri_ * rp + rp * max(0.36, min(0.84, 0.6 + (mn_ - v_) / span_ * 0.42)) - 9
                tw_ = tw('%g%%' % v_, 9.5) / 2 + 3
                tags_.append((tx0 + (j_ + 0.5) * cwid - tw_, py_ - 8, tx0 + (j_ + 0.5) * cwid + tw_, py_ + 8))
        base_ = ry0 + (i_ + 1) * rp
        best_ = None
        xs_ = sorted({min(max(cx_ + k_ * cwid / 2, tx0 + w_ / 2 + 2), tx1 - w_ / 2 - 2) for k_ in range(-2 * nc, 2 * nc + 1)},
                     key=lambda q: abs(q - cx_))
        for d_ in sorted(range(-int(rp), int(rp) + 1, 2), key=abs):
            yc_ = base_ + d_
            if yc_ - 9 < ry0 or yc_ + 9 > ry0 + len(rows) * rp:
                continue
            if any(abs(yc_ - (ry0 + k_ * rp)) < 11 for k_ in range(len(rows) + 1)):
                continue                          # never across a row rule
            for xc_ in xs_:                       # near its own columns first
                bx_ = (xc_ - w_ / 2 - 2, yc_ - 9, xc_ + w_ / 2 + 2, yc_ + 9)
                if not any(bx_[0] < t_[2] and bx_[2] > t_[0] and bx_[1] < t_[3] and bx_[3] > t_[1] for t_ in tags_):
                    best_ = (xc_, yc_)
                    break
            if best_:
                break
        co_lab = False
        if best_ is None:                         # no free gap in the table: the pill goes beside the row's name
            co_lab = True
            best_ = ((36 + tx0) / 2 + 2, ry0 + (i_ + 1) * rp - 6)
        cx_, y_ = best_
        co_y, co_cx = y_, cx_
        co_box = (cx_ - w_ / 2 - 2, y_ - 9, cx_ + w_ / 2 + 2, y_ + 10)
    for j in range(1, nc):
        x = tx0 + j * cwid
        if co_box and co_box[0] < x < co_box[2]:     # the column rule stops at the callout pill and starts again under it
            U.line(job, [(x, ry0), (x, co_box[1])], '6F86F0', 0.5, key='colsep')
            U.line(job, [(x, co_box[3]), (x, ry0 + nr * rp)], '6F86F0', 0.5, key='colsep')
        else:
            U.line(job, [(x, ry0), (x, ry0 + nr * rp)], '6F86F0', 0.5, key='colsep')
    for i, r in enumerate(rows):
        y = ry0 + i * rp
        vals = r['values']
        mean = sum(vals) / len(vals)
        pts = []
        for j, v in enumerate(vals):
            fy = 0.6 + (mean - v) / span * 0.42
            pts.append((tx0 + (j + 0.5) * cwid, y + rp * max(0.36, min(0.84, fy))))
        ext = [(tx0 + cwid * 0.5 - cwid * 0.0, pts[0][1])] + pts[1:]
        U.smooth(job, ext, '2D4FE0', 1.6, 'trend')
        for j, (px, py) in enumerate(pts):
            up = j in r.get('up', [])
            col = up_c if up else '2541B2'
            T(job, '%g%s' % (vals[j], suf), px, py - 9, 9.5, color=col, align='c', key='val')
            if up:
                U.swoosh(job, px - 7, py + 18, 14, up_c)
        # icon and label
        cy = y + rp / 2
        U.circle(job, 19, cy, 13.5, BLUE, key='icon')
        U.glyph(job, r.get('icon', 'bag'), 19, cy, 14, 'FFFFFF', 1.0, 'icon')
        ls = wrap(r['name'], 10.5, tx0 - 40)
        ny_ = cy
        if co_lab and i == co['row']:            # the row's name moves up to make room for the pill under it
            ny_ = ry0 + i * rp + 4 + len(ls[:2]) * pitch(10.5) / 2
        TL(job, ls[:2], (36 + tx0) / 2 + 2, ny_, 10.5, color=BLUE, align='c', key='rname')
    if co:
        i, (a, b) = co['row'], co['cols']
        x = tx0 + (a + 0.5) * cwid - 6
        w = (b - a) * cwid + 12
        wt = tw(co['text'], 9)
        w = max(w, wt + 22)
        cx = co_cx
        y = co_y
        if co_lab:                                # beside the row name: wrapped to the name column
            cl_ = wrap(co['text'], 9, tx0 - 46)
            ch_ = len(cl_) * pitch(9) + 4
            U.rrect(job, (cx - (tx0 - 40) / 2, y - ch_ + 6, tx0 - 40, ch_), 'FAC35E', radius=0.3, key='callout')
            TL(job, cl_, cx, y - ch_ / 2 + 6, 9, color='1A1A1A', align='c', key='callout')
        else:
            U.rrect(job, (cx - w / 2, y - 7, w, 15), 'FAC35E', radius=0.5, key='callout')
            T(job, co['text'], cx, y + 0.5, 9, color='1A1A1A', align='c', key='callout')
    if notes:
        nx = tx1 + 9
        for i, nt in enumerate(notes):
            y = ry0 + i * rp
            U.rect(job, (nx + 15, y + 2, W - nx - 15, rp - 4), 'FFFFFF', 'note')
            U.chevron_btn(job, nx + 7, y + rp / 2, 6.5, BLUE)
            s = 10.4
            while True:
                lines = [(b_, wrap(b_, s, W - nx - 34)) for b_ in nt]
                tot = sum(len(l) for _, l in lines)
                if tot * pitch(s) * 0.92 <= rp - 8 or s <= 6:
                    break
                s -= 0.4
            p = pitch(s) * 0.92
            yy = y + rp / 2 - (tot - 1) * p / 2
            for b_, ls in lines:
                T(job, '•', nx + 21, yy, s, color=BLUE, key='note')
                for ln in ls:
                    T(job, ln, nx + 28, yy, s, color='111111', key='note')
                    yy += p
        lg = spec.get('legend', {})
        if lg:
            x = nx + 6
            if lg.get('shade'):
                U.rect(job, (x, 3, 30, 15), 'D5DCF8', 'lg', line='9AAAF0', lw=0.5)
                T(job, lg['shade'], x + 38, 10.5, 9, color='333333', key='lg')
            if lg.get('up'):
                U.swoosh(job, x + 8, 38, 14, up_c)
                T(job, lg['up'], x + 38, 32, 9, color='333333', key='lg')


# ================================================================================================= like 12
def _harvey(job, cx, cy, r, frac, col):
    """a Harvey ball: a ring, filled clockwise from 12 o'clock by frac (0 to 1)."""
    import math as _m
    C.oval(job, (cx - r, cy - r, 2 * r, 2 * r), 'FFFFFF', 'ring', kind='line', pen=dict(color=col, width_pt=1.25))
    if frac >= 0.999:
        C.oval(job, (cx - r, cy - r, 2 * r, 2 * r), col, 'ball')
    elif frac > 0.001:
        n = max(6, int(48 * frac))
        pts = [(cx, cy)] + [(cx + r * _m.sin(2 * _m.pi * frac * k / n), cy - r * _m.cos(2 * _m.pi * frac * k / n))
                            for k in range(n + 1)]
        C.path(job, [dict(pts=pts, closed=True)], col, None, 'ball')


def draw_check_table(job, spec):
    """band (header over the columns), row_header, cols, rows, checks [[0/1]], footer (banner text).
    Scored version: scores [[0..max]] (one Harvey ball per cell, max = len(levels) - 1), levels [names, low to high]
    (a legend of balls), info_rows [{name, values}] (plain text rows above the scored rows)."""
    W, H = job.w_pt, job.h_pt
    if spec.get('scores'):
        return _score_table(job, spec)
    cols, rows, ck = spec['cols'], spec['rows'], spec['checks']
    nc, nr = len(cols), len(rows)
    GREEN, TICK = '177A55', '1EC24B'
    lw = W * 0.132
    gx = lw + 1
    cwid = (W - gx) / nc
    by, bh = 0.0, 18.0
    if spec.get('band'):
        U.rect(job, (gx + 10, by, W - gx - 10, bh), 'E1E1E1', 'band')
        T(job, spec['band'], (gx + 10 + W) / 2, by + bh / 2, 12, color='111111', align='c', key='hdr')   # the table's heading
    hs = 10
    cs = 11.0
    while cs > 8.5 and any(tw(w_, cs, True) > cwid - 16 for c in cols for w_ in c.split()):
        cs -= 0.5
    def _balc(c):
        # a column head wraps without one word alone on its last line, when a narrower wrap keeps the line count
        ls = wrap(c, cs, cwid - 16, True)
        w_ = cwid - 16
        while len(ls) > 1 and len(ls[-1].split()) == 1 and w_ > 30:
            w_ -= 4
            t = wrap(c, cs, w_, True)
            if len(t) > len(ls):
                break
            ls = t
        return ls
    hl = [_balc(c) for c in cols]
    nl = max(len(l) for l in hl)
    hbot = bh + 6 + nl * pitch(cs) + 6
    U.rect(job, (0, bh * 0.68, lw, hbot - bh * 0.68), 'B2B2B2', 'rhead')
    rl = wrap(spec.get('row_header', ''), hs, lw - 8, True)
    TL(job, rl, lw / 2, hbot - 6, hs, True, 'FFFFFF', 'c', 'bottom', key='rhead')
    for j, ls in enumerate(hl):
        x = gx + j * cwid
        TL(job, ls, x + 10, hbot - 6, cs, True, '111111', 'l', 'bottom', key='chead')
        U.line(job, [(x + 8, hbot), (x + cwid - 6, hbot)], GREEN, 1.6, key='under')
    fh = 32 if spec.get('footer') else 0
    y0 = hbot + 2
    y1 = H - fh - (6 if fh else 0)
    def _bal(r):
        # the row name wraps without leaving one word alone on its last line (narrower, same number of lines)
        ls = wrap(r, hs, lw - 12, True)
        w_ = lw - 12
        while len(ls) > 1 and len(ls[-1].split()) == 1 and w_ > 40:
            w_ -= 4
            t = wrap(r, hs, w_, True)
            if len(t) > len(ls):
                break
            ls = t
        return ls
    rlines = [_bal(r) for r in rows]
    while hs > 9 and sum(len(l) * pitch(hs) + 12 for l in rlines) > y1 - y0:
        hs -= 0.5                                 # many long row names: the names step down to the 9 pt floor
        rlines = [_bal(r) for r in rows]
    wts = [len(l) + 1.3 for l in rlines]
    tot = sum(wts)
    # every row is at least as tall as its label (plus its margins); the rest is shared by the weights
    need = [len(l) * pitch(hs) + 12 for l in rlines]
    hts = [(y1 - y0) * w_ / tot for w_ in wts]
    for _ in range(6):
        short = [i for i, h_ in enumerate(hts) if h_ < need[i]]
        if not short:
            break
        extra = sum(need[i] - hts[i] for i in short)
        rich = [i for i in range(len(hts)) if i not in short]
        for i in short:
            hts[i] = need[i]
        give = sum(hts[i] - need[i] for i in rich) or 1
        for i in rich:
            hts[i] -= extra * (hts[i] - need[i]) / give
    s = min(27.0, min(hts) * 0.72)               # one tick size for the whole table
    y = y0
    for i, (r, ls) in enumerate(zip(rows, rlines)):
        h = hts[i]
        U.rect(job, (0, y + 1.5, lw, h - 3), GREEN, 'rlabel')
        TL(job, ls, 7, y + 1.5 + 6, hs, True, 'FFFFFF', 'l', 'top', key='rlabel')
        if i:
            U.line(job, [(lw, y), (W, y)], '9A9A9A', 0.75, 'dash', key='sep')
        for j in range(nc):
            if ck[i][j]:
                U.check(job, gx + j * cwid + cwid * 0.4, y + h * 0.5, s, TICK)
        y += h
    if fh:
        fx0 = gx + 16
        fx1 = gx + (W - gx) * 0.79
        U.rect(job, (fx0, H - fh, fx1 - fx0, fh), GREEN, 'footer')
        T(job, spec['footer'], (fx0 + fx1) / 2, H - fh / 2, 14, True, 'FFFFFF', 'c', key='footer')


def _score_table(job, spec):
    """the scored check table: column heads, info rows of text, scored rows of Harvey balls, a level legend and an
    optional banner. Everything sits on one grid; text never touches a ball."""
    W, H = job.w_pt, job.h_pt
    cols, rows, sc = spec['cols'], spec['rows'], spec['scores']
    levels = spec.get('levels', ['0', '1', '2', '3'])
    top = len(levels) - 1
    nc, nr = len(cols), len(rows)
    DARK, MIDC, RULE = '177A55', '5BAD84', 'BFBFBF'
    lw = W * 0.17
    cwid = (W - lw) / nc
    hs, cs, bs = 12, 12, 11
    hl = [wrap(c, cs, cwid - 14, True) for c in cols]
    hbot = max(len(l) for l in hl) * pitch(cs) + 8
    for j, ls in enumerate(hl):
        x = lw + j * cwid
        TL(job, ls, x + cwid / 2, hbot - 6, cs, True, '111111', 'c', 'bottom', key='chead')
        U.line(job, [(x + 6, hbot), (x + cwid - 6, hbot)], DARK, 1.6, key='under')
    if spec.get('row_header'):
        T(job, spec['row_header'], 0, hbot - 6 - pitch(cs) / 2, hs, True, '595959', 'l', key='rhead')
    info = spec.get('info_rows', [])
    ilines = [[wrap(v, bs, cwid - 14) for v in r['values']] for r in info]
    ih = [max(len(l) for l in ls) * pitch(bs) + 12 for ls in ilines]
    banner = spec.get('banner')
    fh = 34 if banner else 0
    leg_h = 26
    y = hbot + 4
    for r, ls, h in zip(info, ilines, ih):
        TL(job, wrap(r['name'], bs, lw - 10), 0, y + h / 2, bs, False, '595959', 'l', 'middle', key='iname')
        for j, l in enumerate(ls):
            TL(job, l, lw + j * cwid + cwid / 2, y + h / 2, bs, False, '262626', 'c', 'middle', key='info')
        y += h
        U.line(job, [(0, y), (W, y)], RULE, 0.75, key='sep')
    y1 = H - fh - leg_h - (10 if fh else 4)
    rh = (y1 - y) / max(nr, 1)
    r_ball = min(rh * 0.3, 17)
    for i, name in enumerate(rows):
        cy = y + rh / 2
        TL(job, wrap(name, hs, lw - 10, True), 0, cy, hs, True, '111111', 'l', 'middle', key='rname')
        for j in range(nc):
            _harvey(job, lw + j * cwid + cwid / 2, cy, r_ball, sc[i][j] / float(top or 1), DARK)
        y += rh
        if i < nr - 1:
            U.line(job, [(0, y), (W, y)], RULE, 0.75, key='sep')
    ly = y1 + 6 + leg_h / 2
    x = lw
    for k, lab in enumerate(levels):
        _harvey(job, x + 8, ly, 7.5, k / float(top or 1), DARK)
        T(job, lab, x + 20, ly, 11, False, '262626', 'l', key='lg')
        x += 20 + tw(lab, 11) + 22
    if spec.get('legend_note'):
        T(job, spec['legend_note'], x + 6, ly, 11, False, '595959', 'l', key='lg')
    if banner:
        fx0, fx1 = lw, W
        U.rect(job, (fx0, H - fh, fx1 - fx0, fh), DARK, 'footer')
        T(job, banner, (fx0 + fx1) / 2, H - fh / 2, 13, True, 'FFFFFF', 'c', key='footer')


# ================================================================================================= like 13
def draw_quartile_heat_table(job, spec):
    """cols (headers), info_rows [{name, values}], groups [{name, overall: [v], parts: [[d, m]]}], final {name, values},
    breaks [b1, b2, b3] (quartile cut points), colors [bottom, third, second, top], key {o, d, m, text},
    legend [labels], legend_note, banner, format {decimals}."""
    W, H = job.w_pt, job.h_pt
    cols = spec['cols']
    nc = len(cols)
    dec = spec.get('format', {}).get('decimals', 1)
    br = spec.get('breaks', [3.4, 3.55, 3.8])
    cl = spec.get('colors', ['C00000', 'FFC000', 'FFFF00', '33CC33'])
    C.CS.declare(cl, 'ordinal')                   # the bands are levels: lowest band lightest, top band darkest
    GRID = 'A6A6A6'
    s = 7.4

    def q(v):
        return sum(v >= b for b in br)

    lw = W * 0.172
    cwid = (W - lw) / nc
    hl = [wrap(c, s, cwid - 4) for c in cols]
    hh = max(len(l) for l in hl) * 7.7 + 6
    rows = [('head', hh)]
    for r in spec.get('info_rows', []):
        rows.append(('info', r))
    for k, g in enumerate(spec['groups']):
        rows.append(('spacer', None))
        rows.append(('group', g))
    if spec.get('final'):
        rows.append(('spacer', None))
        rows.append(('final', spec['final']))
    base = {'head': hh, 'info': 12.5, 'spacer': 11.5, 'group': 26.0, 'final': 21.0}
    bottom = 96 if spec.get('banner') or spec.get('legend') else 4
    tot = sum(base[t] for t, _ in rows) - (11.5 if spec.get('tight_first', True) and any(t == 'spacer' for t, _ in rows) else 0)
    sc = min(1.35, (H - bottom) / tot)
    y = 0.0
    x_of = lambda j: lw + j * cwid
    first_spacer = True
    for t, r in rows:
        if t == 'spacer' and first_spacer and spec.get('tight_first', True):
            first_spacer = False
            continue
        if t == 'spacer':
            first_spacer = False
        h = base[t] * sc
        if t == 'head':
            U.rect(job, (0, y, W, h), 'FFFFFF', 'cell', line=GRID, lw=0.75)
            for j, ls in enumerate(hl):
                U.line(job, [(x_of(j), y), (x_of(j), y + h)], GRID, 0.75)
                TL(job, ls, x_of(j) + cwid / 2, y + h / 2, s, color='000000', align='c', key='chead', pitch=7.7)
        elif t in ('info', 'spacer'):
            U.rect(job, (0, y, W, h), 'FFFFFF', 'cell', line=GRID, lw=0.75)
            for j in range(nc):
                U.line(job, [(x_of(j), y), (x_of(j), y + h)], GRID, 0.75)
                if t == 'info':
                    T(job, r['values'][j], x_of(j) + cwid / 2, y + h / 2, s, align='c', key='info')
            if t == 'info':
                T(job, r['name'], 3, y + h / 2, s, key='rname')
        elif t == 'group':
            h1 = h * 0.5
            U.rect(job, (0, y, lw, h), 'FFFFFF', 'cell', line=GRID, lw=0.75)
            TL(job, wrap(r['name'], s, lw * 0.8), 3, y + h / 2, s, key='rname')
            for j in range(nc):
                v = r['overall'][j]
                f = cl[q(v)]
                U.rect(job, (x_of(j), y, cwid, h1), f, 'cell', line=GRID, lw=0.75)
                T(job, '%.*f' % (dec, v), x_of(j) + cwid / 2, y + h1 / 2, s, color=U.ink_on(f), align='c', key='o')
                for k2, v2 in enumerate(r['parts'][j]):
                    f2 = cl[q(v2)]
                    xx = x_of(j) + k2 * cwid / 2
                    U.rect(job, (xx, y + h1, cwid / 2, h - h1), f2, 'cell', line=GRID, lw=0.75)
                    T(job, '%.*f' % (dec, v2), xx + cwid / 4, y + h1 + (h - h1) / 2, s, color=U.ink_on(f2), align='c',
                      key='dm')
        elif t == 'final':
            U.rect(job, (0, y, lw, h), 'FFFFFF', 'cell', line=GRID, lw=0.75)
            TL(job, wrap(r['name'], s, lw - 6), 3, y + h / 2, s, key='rname')
            for j in range(nc):
                v = r['values'][j]
                f = cl[q(v)]
                U.rect(job, (x_of(j), y, cwid, h), f, 'cell', line=GRID, lw=0.75)
                T(job, '%.*f' % (dec, v), x_of(j) + cwid / 2, y + h / 2, s, color=U.ink_on(f), align='c', key='o')
        y += h
    tb = y
    if spec.get('banner'):
        bx0, bx1 = W * 0.285, W * 0.84
        ls = wrap(spec['banner'], 13, bx1 - bx0 - 20, True)
        bh = len(ls) * pitch(13) + 6
        U.rect(job, (bx0, tb + 12, bx1 - bx0, bh), '177A55', 'banner')
        TL(job, ls, (bx0 + bx1) / 2, tb + 12 + bh / 2, 13, True, 'FFFFFF', 'c', key='banner')
    ky = H - 46
    key = spec.get('key')
    if key:
        kw, kh = 60, 11
        U.rect(job, (0, ky, kw, kh), 'D9D9D9', 'key', line='808080', lw=0.5)
        T(job, key.get('o', 'O'), kw / 2, ky + kh / 2, 7, True, align='c', key='key')
        for k2, lab in enumerate((key.get('d', 'D'), key.get('m', 'M'))):
            U.rect(job, (k2 * kw / 2, ky + kh, kw / 2, kh), 'D9D9D9', 'key', line='808080', lw=0.5)
            T(job, lab, k2 * kw / 2 + kw / 4, ky + kh * 1.5, 7, True, align='c', key='key')
        T(job, key.get('text', ''), kw + 14, ky + kh * 1.5, 7, key='key')
    lg = spec.get('legend')
    if lg:
        ly = H - 12
        x = 0.0
        for k2, lab in enumerate(lg):
            U.rect(job, (x, ly - 4.5, 10, 9), cl[k2], 'lg', line='808080', lw=0.4)
            T(job, lab, x + 15, ly, 7, key='lg')
            x += 15 + tw(lab, 7) + 30
        if spec.get('legend_note'):
            T(job, spec['legend_note'], x - 14, ly, 7, key='lg')


# ================================================================================================= like 23
def _small_caps(job, s, x, y, size, color):
    """small caps: each word's first letter at size, the rest upper case at 0.78 size."""
    for k, w in enumerate(s.split(' ')):
        if k:
            x += tw(' ', size)
        first, rest = w[:1], w[1:].upper()
        big = first.isupper() or first.isdigit() or not first.isalpha()
        s1 = size if big else size * 0.78
        T(job, first.upper(), x, y, s1, False, color, 'l', 'baseline', key='ptitle')
        x += tw(first.upper(), s1)
        if rest:
            sz = size if (first.isdigit() and rest.isdigit()) else size * 0.78
            T(job, rest, x, y, sz, False, color, 'l', 'baseline', key='ptitle')
            x += tw(rest, sz)


def draw_rank_table(job, spec):
    """periods, table [[name per period] per rank], groups {name: group}, group_colors {group: hex}, future?,
    future_note?, new_label, dropped_label, panel_title. New entrants (not in the previous column) get a star;
    names that left the list are listed under each column."""
    W, H = job.w_pt, job.h_pt
    periods, tab = spec['periods'], spec['table']
    n, m = len(periods), len(tab)
    import re as _re                              # 'top N' in every label is the table's own row count
    spec = dict(spec, **{k_: _re.sub(r'([Tt]op) \d+', lambda q: '%s %d' % (q.group(1), m), spec[k_])
                         for k_ in ('new_label', 'dropped_label', 'panel_title') if spec.get(k_)})
    gcol = spec.get('group_colors', {})
    groups = spec.get('groups', {})
    order_ = spec.get('legend_order') or list(gcol)
    C.CS.declare([gcol[g] for g in order_ if g in gcol], 'series')   # regions are categories: one distinct hue each
    fut = spec.get('future')
    x0 = 46.0
    # the open future column is narrower when the names need the room (it only holds a short note)
    fw_f = 1.0
    if fut:
        for f_ in (1.0, 0.6, 0.4):
            fw_f = f_
            if max(len(wrap(nm_, 10.5, (W - x0) / (n + f_) - 10)) for row_ in spec['table'] for nm_ in row_) <= 3:
                break
    ncol = n + (fw_f if fut else 0)
    cwid = (W - x0) / ncol
    fwid = cwid * fw_f
    GREEN = '22B259'
    # rows keep a wide, short cell; half of any spare height goes above the table
    _drop = [[p for p in [tab[i][j - 1] for i in range(m)] if p not in [tab[i][j] for i in range(m)]] for j in range(1, n)]
    _lg = spec.get('legend_order') or list(gcol)
    _bot = max(max([len(d) for d in _drop] + [2]) * 11.5, ((len(_lg) + 1) // 2) * 21) + 10
    off = 0.0
    if spec.get('page_color', 'F2F2F2'):
        U.page_band(job, None, None, spec.get('page_color', 'F2F2F2'))
    # star legend top right
    if spec.get('new_label'):
        lab = '= ' + spec['new_label']
        lx = W - tw(lab, 10) - 4
        U.circle(job, lx - 15, 9 + off, 8.5, '6B6B6B', key='slg')
        U.star(job, lx - 15, 9.3 + off, 5.2, None, 'FFFFFF', 0.9)
        T(job, lab, lx, 9 + off, 10, color='333333', key='slg')
    if spec.get('panel_title'):
        _small_caps(job, spec['panel_title'], 8, 22 + off, 12.5, '333333')
    hy = 42 + off
    for j, p in enumerate(periods + ([fut] if fut else [])):
        xc_ = x0 + (j + 0.5) * cwid if j < n else x0 + n * cwid + fwid / 2
        T(job, p, xc_, hy, 11.5, True, '3A3A3A', 'c', key='period')
    ry0 = hy + 9
    U.line(job, [(0, ry0), (W, ry0)], '9A9A9A', 1.0)
    dropped = [[] for _ in range(n)]
    for j in range(1, n):
        prev = [tab[i][j - 1] for i in range(m)]
        cur = [tab[i][j] for i in range(m)]
        dropped[j] = [p for p in prev if p not in cur]
    maxd = max([len(d) for d in dropped] + [2])
    lg_items = spec.get('legend_order') or list(gcol)
    bottom = max(maxd * 11.5, ((len(lg_items) + 1) // 2) * 21) + 10
    rp = min((H - ry0 - 1 - bottom) / m, cwid / 3.6)
    # rows grow (as far as the box allows) so the longest name can take up to three lines at its own size
    need_l = max(len(wrap(nm_, 10.5, cwid - 42)) for row_ in tab for nm_ in row_)
    rp = max(rp, min((H - ry0 - 1 - bottom) / m, min(need_l, 3) * pitch(10.5) * 0.98 + 2))
    for i in range(m):
        y = ry0 + 1 + i * rp
        cy = y + rp / 2
        U.circle(job, 21, cy, min(9.0, rp * 0.33), GREEN, key='rank')
        T(job, str(i + 1), 21, cy, 9.5, color='FFFFFF', align='c', key='rank')
        U.line(job, [(0, y + rp), (x0, y + rp)], '555555', 0.75, 'dot', key='dots')
        for j in range(n):
            name = tab[i][j]
            f = gcol.get(groups.get(name), 'EEEEEE')
            x = x0 + j * cwid
            U.rect(job, (x, y, cwid, rp), f, 'cell')
            ink = _ink(f, '333333')
            new = j > 0 and name not in [tab[k][j - 1] for k in range(m)] and spec.get('stars', True)
            s = 10.5                              # type keeps its size: a long name wraps to two lines in its cell
            room = cwid - (42 if new else 16)
            nl_ = wrap(name, s, room)
            corner = False
            if new and (len(nl_) > 3 or len(nl_) * s * 1.02 > rp - 2):
                corner = True                     # a long new name: its star moves to the cell's corner for room
                room = cwid - 12
                nl_ = wrap(name, s, room)
            pz_ = min(pitch(s), (rp - 2) / len(nl_))   # lines close up (never under the type's own size)
            if len(nl_) > 3 or pz_ < s * 1.02:
                raise ValueError('rank_table: the name %r needs %d lines and the rows can only grow to %.0f pt in this '
                                 'box; shorten it' % (name, len(nl_), rp))
            if corner:
                cx = x + cwid / 2 + 4
            else:
                cx = x + cwid / 2 + (8 if new and max(tw(q, s) for q in nl_) > cwid - 58 else 0)
            TL(job, nl_, cx, cy, s, color=ink, align='c', key='name', pitch=pz_)
            if new and corner:
                U.circle(job, x + 7, y + 7, 5.0, '6B6B6B', key='star')
                U.star(job, x + 7, y + 7.2, 3.1, None, 'FFFFFF', 0.8)
            elif new:
                U.circle(job, x + 13, cy, min(8.5, rp * 0.32), '6B6B6B', key='star')
                U.star(job, x + 13, cy + 0.3, min(5.2, rp * 0.2), None, 'FFFFFF', 0.9)
        if i:
            U.line(job, [(x0, y), (x0 + n * cwid, y)], '8C8C8C', 0.5, key='rsep')
    yb = ry0 + 1 + m * rp
    if fut:
        x = x0 + n * cwid
        U.rect(job, (x, ry0 + 1, fwid, m * rp), 'D9D9D9', 'future')
        ls = wrap(spec.get('future_note', ''), 11, fwid - 16)
        TL(job, ls, x + fwid / 2, ry0 + 1 + m * rp * 0.45, 11, False, '444444', 'c', italic=True, key='future')
    # dropped out
    if spec.get('dropped_label') is not None and n > 1:
        ls = wrap(spec['dropped_label'], 10, cwid * 0.8)
        TL(job, ls, x0 + cwid + 1, yb + 4, 10, color='333333', align='r', valign='top', key='drop')
        for j in range(1, n):
            yy = yb + 10
            for k, nm in enumerate(dropped[j]):  # a long name wraps inside its column, the next one below it
                x = x0 + j * cwid + 10
                dl_ = wrap(nm, 9.5, cwid - 26)
                U.circle(job, x, yy, 1.6, GREEN, key='bul')
                TL(job, dl_, x + 6, yy, 9.5, color='333333', align='l', valign='middle', key='drop')
                yy += 11.5 * len(dl_)
    # group legend
    lx = x0 + (n - 0.28) * cwid
    if n > 1 and dropped[n - 1]:
        lx = max(lx, x0 + (n - 1) * cwid + 16 + max(tw(d_, 9.5) for d_ in dropped[n - 1]) + 12)
    colw = (W - lx) / 2
    for k, g in enumerate(lg_items):
        x = lx + (k // ((len(lg_items) + 1) // 2)) * colw
        yy = yb + 12 + (k % ((len(lg_items) + 1) // 2)) * 21
        U.rect(job, (x, yy - 7.5, 17, 15), gcol[g], 'lg')
        T(job, g, x + 20, yy, 10.5, color='333333', key='lg')
