"""F4 kinds, part B: pyramid_table (like 24), icon_matrix (like 42), bubble_grid (like 46),
element_tile_grid (like 48), dot_timeline (like 55)."""
import math

import common as C
import like_f4_util as U
from like_f4_util import T, TL, tw, wrap, pitch


# ================================================================================================= like 24
def _rgb(h):
    return [int(h[k:k + 2], 16) for k in (0, 2, 4)]


def _tint(h, f):
    """mix toward white by f (0..1)."""
    return ''.join('%02X' % int(round(c + (255 - c) * f)) for c in _rgb(h))


def _shade(h, f):
    return ''.join('%02X' % int(round(c * f)) for c in _rgb(h))


def draw_pyramid_table(job, spec):
    """pyramid: [{label?, color, color2?, dotted?}] top to bottom; header: {first, groups: [[name, a, b]], cols};
    bands: [{rows: [{name, cells, sep_above?}], colors: [left, right]}]; badges: [{band, row, col, text}];
    brackets: [{band, from_col, to_col, text, start_band?}] (band 'total' = under the total row);
    total: {name, cells (None = no circle)}."""
    W, H = job.w_pt, job.h_pt
    head, bands = spec['header'], spec['bands']
    GREEN_T = '22B573'
    if spec.get('page_color', 'F2F2F2'):
        U.page_band(job, None, None, spec.get('page_color', 'F2F2F2'))
    num = lambda v: float(str(v).replace(',', '')) if v not in (None, '') else 0.0
    tot = spec.get('total')
    tot_cells = list(tot['cells']) if tot else None
    if tot and tot.get('auto'):
        # total of every band's last row, per column (None stays None)
        for j, v in enumerate(tot_cells):
            if v is not None:
                tot_cells[j] = '{:,.0f}'.format(sum(num(b['rows'][-1]['cells'][j]) for b in bands))

    def badge_text(bd):
        if bd.get('text'):
            return bd['text']
        v = num(bands[bd['band']]['rows'][bd['row']]['cells'][bd['col']])
        t = num(tot_cells[bd['col']]) if tot_cells and tot_cells[bd['col']] is not None else 0
        return '%d%%' % round(100.0 * v / t) if t else ''

    def bracket_text(br):
        if br.get('text'):
            return br['text']
        if br['band'] == 'total':
            a, b = num(tot_cells[br['from_col']]), num(tot_cells[br['to_col']])
        else:
            row = bands[br['band']]['rows'][br.get('row', -1)]
            a, b = num(row['cells'][br['from_col']]), num(row['cells'][br['to_col']])
        d = b - a
        return ('+' if d >= 0 else '') + ('{:,.0f}'.format(d) if abs(d) >= 10 else '%g' % round(d, 1))
    nd = len(head['cols'])
    tx0, tx1 = W * 0.305, W * 0.905
    namew = (tx1 - tx0) * 0.335
    cwd = (tx1 - tx0 - namew) / nd
    cx = lambda j: tx0 + namew + (j + 0.5) * cwd
    nx = tx0 + (tx1 - tx0) * 0.058
    brk_bands = {b['band'] for b in spec.get('brackets', [])}
    nrows = sum(len(b['rows']) for b in bands)
    hdr = 46.0
    gaps = [(36.0 if k in brk_bands else 26.0) for k in range(len(bands))]
    tot_h = (42.0 + (30.0 if 'total' in brk_bands else 0)) if tot else 0
    rh = min(28.0, (H - hdr - sum(gaps) - tot_h) / max(nrows, 1))
    by = []
    y = hdr
    for k, b in enumerate(bands):
        by.append(y)
        y += len(b['rows']) * rh + gaps[k]
    bbot = lambda k: by[k] + len(bands[k]['rows']) * rh
    dash_y = y - 6
    # header
    T(job, head.get('first', ''), nx, 9, 11, True, GREEN_T, key='head')
    for name, a, b in head.get('groups', []):
        T(job, name, (cx(a) + cx(b)) / 2, 9, 11.5, True, GREEN_T, 'c', key='head')
    for j, c in enumerate(head['cols']):
        T(job, c, cx(j), 29, 11, False, '333333', 'c', key='head')
    # brackets (lines first so the bands cover the connector parts)
    circles = []
    LC = '8EA9C1'
    DRX = 16 + 2                                    # half width of a delta circle and a little air

    def vseg(x, ya, yb_):
        # a bracket's upright, drawn only in the gaps between the bands (the bands hide it, as on the liked page)
        lo, hi = min(ya, yb_), max(ya, yb_)
        cuts = sorted((by[k], bbot(k)) for k in range(len(bands)))
        y_ = lo
        for c0, c1 in cuts + [(hi, hi)]:
            if c0 > y_ and min(c0, hi) - y_ > 0.5:
                U.line(job, [(x, y_), (x, min(c0, hi))], LC, 0.9, key='brk')
            y_ = max(y_, c1)
            if y_ >= hi:
                break

    def hseg(xa, xb, y_, t=''):
        # the bracket's floor, broken where its delta circle sits (4 pt clear of the circle's number)
        m = (xa + xb) / 2
        r_ = max(DRX, tw(t, 10, True) / 2 + 7)
        U.line(job, [(xa, y_), (m - r_, y_)], LC, 0.9, key='brk')
        U.line(job, [(m + r_, y_), (xb, y_)], LC, 0.9, key='brk')
    for br in spec.get('brackets', []):
        if br['band'] == 'total':
            continue
        k = br['band']
        y_end = bbot(k)
        y_start = bbot(br.get('start_band', k))
        yb = y_end + 18
        xa, xb = cx(br['from_col']), cx(br['to_col'])
        vseg(xa, y_start, yb)
        hseg(xa, xb, yb, bracket_text(br))
        vseg(xb, yb, y_start if br.get('start_band') is not None else y_end)
        U.arrow(job, (xb, y_end + 8), (xb, y_end + 1), LC, 0.9, 4)
        circles.append(((xa + xb) / 2, yb, bracket_text(br)))
    for k, b in enumerate(bands):
        c0, c1 = b.get('colors', ['1F4E79', '0B8A2A'])
        sh = U.rect(job, (tx0, by[k], tx1 - tx0, len(b['rows']) * rh), c0, 'band')
        U.grad(sh, [(0, c0), (1, c1)], 0)
        for i, r in enumerate(b['rows']):
            yc = by[k] + (i + 0.5) * rh
            if r.get('sep_above'):
                U.line(job, [(tx0 + (tx1 - tx0) * 0.04, by[k] + i * rh), (tx1, by[k] + i * rh)], '9CC4D8', 0.75, 'dash')
            # the band name wraps to its column (and steps down to 9 pt) instead of running over the cells
            nz = 11.5
            nl_ = wrap(r['name'], nz, namew - (nx - tx0) - 6)
            while nz > 9 and len(nl_) * pitch(nz) > rh - 2:
                nz -= 0.5
                nl_ = wrap(r['name'], nz, namew - (nx - tx0) - 6)
            TL(job, nl_, nx, yc, nz, False, 'FFFFFF', key='name')
            for j, v in enumerate(r['cells']):
                T(job, v, cx(j), yc, 11.5, False, 'FFFFFF', 'c', key='val')
    for bd in spec.get('badges', []):
        yc = by[bd['band']] + (bd['row'] + 0.5) * rh
        x = cx(bd['col']) + cwd * 0.52
        U.ellipse(job, x, yc, max(17, tw(badge_text(bd), 10.5, True) / 2 + 6), 13, 'C3E6C6', '22B14C', 1.6, 'badge')
        T(job, badge_text(bd), x, yc, 10.5, True, '333333', 'c', key='badge')
    for x, yb, t in circles:
        U.ellipse(job, x, yb, max(16, tw(t, 10, True) / 2 + 5), 12, 'FFFFFF', '22B14C', 1.6, 'delta')   # sized to its number
        T(job, t, x, yb, 10, True, '333333', 'c', key='delta')
    if tot:
        U.line(job, [(tx0 + (tx1 - tx0) * 0.04, dash_y), (tx1, dash_y)], '7FA9D6', 0.9, 'dash')
        ty = dash_y + 22
        ls = wrap(tot['name'], 10.5, namew - 10, True)
        TL(job, ls, nx, ty, 10.5, True, GREEN_T, key='total')
        for j, v in enumerate(tot_cells):
            if v is not None:
                U.ellipse(job, cx(j), ty - 2, max(19, tw(v, 10.5) / 2 + 6), 16, None, 'EEE21A', 1.8, 'tot')
                T(job, v, cx(j), ty - 2, 10.5, False, '333333', 'c', key='total')
        for br in spec.get('brackets', []):
            if br['band'] != 'total':
                continue
            xa, xb = cx(br['from_col']), cx(br['to_col'])
            yb = ty + 30
            U.line(job, [(xa, ty + 16), (xa, yb)], LC, 0.9, key='brk')
            hseg(xa, xb, yb, bracket_text(br))
            U.line(job, [(xb, yb), (xb, ty + 24)], LC, 0.9, key='brk')
            U.arrow(job, (xb, ty + 24), (xb, ty + 16), LC, 0.9, 4)
            U.ellipse(job, (xa + xb) / 2, yb, max(16, tw(bracket_text(br), 10, True) / 2 + 5), 12, 'FFFFFF', '22B14C', 1.6,
                      'delta')
            T(job, bracket_text(br), (xa + xb) / 2, yb, 10, True, '333333', 'c', key='delta')
    # pyramid
    pyr = spec.get('pyramid', [])
    if pyr:
        py0, py1 = hdr - 16, dash_y - 4
        pc, hb = W * 0.162, W * 0.105
        base_w = [1.0, 0.5, 0.7, 0.9, 1.4, 2.4]
        wts = [p.get('h', base_w[min(k, len(base_w) - 1)]) for k, p in enumerate(pyr)]
        gap = 0.14
        unit = (py1 - py0) / (sum(wts) + gap * (len(pyr) - 1))
        hw = lambda yy: (yy - py0) / (py1 - py0) * hb
        y = py0
        for k, p in enumerate(pyr):
            yt, yb = y, y + wts[k] * unit
            pts = [(pc - hw(yt), yt), (pc + hw(yt), yt), (pc + hw(yb), yb), (pc - hw(yb), yb)]
            if k == 0:
                pts = [(pc, yt), (pc + hw(yb), yb), (pc - hw(yb), yb)]
            sh = U.poly(job, pts, p['color'], dict(color='9FB6CF', width_pt=0.75), 'tier')
            if p.get('color2'):
                U.grad(sh, [(0, p['color2']), (1, p['color'])], 0)
            else:
                U.grad(sh, [(0, _tint(p['color'], 0.38)), (0.55, p['color']), (1, _shade(p['color'], 0.82))], 90)
            if p.get('dotted'):
                U.line(job, [(pc - hw(yb) + 3, yb - 2), (pc + hw(yt) - 2, yt + 3)], 'FFFFFF', 1.5, 'dot', key='diag')
            if p.get('label'):
                lab_r = pc - hw(yb) - 4 if k < len(pyr) - 1 else pc - hw(yt) - 4
                ly = yb if k < len(pyr) - 1 else yt - 6
                T(job, p['label'], lab_r, ly - 7, 10.5, False, '333333', 'r', key='tierlab')
                U.line(job, [(lab_r - tw(p['label'], 10.5) - 3, ly), (pc + hw(ly) + 12, ly)], '7F98B5', 0.9, key='tierline')
            y = yb + gap * unit


# ================================================================================================= like 42
def draw_icon_matrix(job, spec):
    """panel_title, categories: [{name, color}], rows: [label], cells: [[reason]], reasons: {reason: {cat, icon}},
    picture_panel {from, color} (a plain block where a photo goes). The tiles are as wide as their words need at 9 pt
    in the lines a tile holds; the picture block takes only what is left, sits behind the page title, and is left
    out when less than a fifth of the box would remain for it."""
    W, H = job.w_pt, job.h_pt
    cats = {c['name']: c['color'] for c in spec['categories']}
    rows, cells, reasons = spec['rows'], spec['cells'], spec['reasons']
    nr, nc = len(rows), max(len(r) for r in cells)
    pic = spec.get('picture_panel')
    if pic and not pic.get('image'):
        pic = None                                     # no picture to show: no empty grey block, the grid takes the box
    # the categories are series: declared, so the ink of each tile's words and icon is set on its final colour
    used = {}
    for r_ in cells:
        for c_ in r_:
            k_ = reasons.get(c_, {}).get('cat')
            used[k_] = used.get(k_, 0) + 1
    cat_cols = [c['color'] for c in spec['categories']]
    main_i = max(range(len(cat_cols)), key=lambda i: used.get(spec['categories'][i]['name'], 0))
    C.CS.declare(cat_cols, 'series', key=main_i)
    s = 9
    top = 0.0
    pt_lines = wrap(spec['panel_title'], 10, W * 0.45) if spec.get('panel_title') else []
    if pt_lines:
        top = 7 + len(pt_lines) * pitch(10) + 2
    ly = top + 9
    y0 = ly + 17
    pit = (H - y0) / nr
    th = pit * (0.76 if pic else 0.82)
    labw = 50.0 if pic else 56.0
    gw = 8.0 if pic else th * 0.27
    # the narrowest tile that holds every reason in the lines its height allows, after an icon of 0.4 x height
    fit_n = max(1, int((th - 3) / (pitch(s) * 0.95)))
    need = 0.0
    for rs in {c for r in cells for c in r}:
        w_ = max(tw(x_, s) for x_ in rs.split()) + 2
        while len(wrap(rs, s, w_)) > fit_n and w_ < W:
            w_ += 3
        need = max(need, w_)
    need_tw = need + th * 0.72 + 8
    full = (W - labw - gw * (nc - 1)) / nc
    tw_ = max(min(th * 2.6, full), min(need_tw, full)) if pic else full   # with no picture the tiles span the box
    mat_w = labw + nc * tw_ + (nc - 1) * gw
    MW = W
    if pic:
        l_, t_, r_, b_ = U.edges(job)
        px0 = max(min(U.slide_x(job, pic.get('from', 0.52)), mat_w + 40), mat_w + 24)
        if r_ - px0 < (r_ - l_) * 0.2:
            pic = None                                 # no room for a picture worth the name: the grid takes the box
        else:
            sh = U.rect(job, (px0, t_, r_ - px0, b_ - t_), pic.get('color', 'B7C4CC'), 'picture')
            if pic.get('color2'):
                U.grad(sh, [(0, pic['color']), (1, pic['color2'])], 90)
            tree = sh._element.getparent()             # behind everything, the page title included
            tree.remove(sh._element)
            tree.insert(2, sh._element)
            MW = px0 - 14
    if pt_lines:
        TL(job, wrap(spec['panel_title'], 10, MW - 4), 2, 7, 10, False, '1A1A1A', 'l', key='ptitle')
    x = 2.0
    ls_ = 9.0 if pic else 10.0
    for c in spec['categories']:
        U.rect(job, (x, ly - 6, 12, 12), c['color'], 'lg')
        T(job, c['name'], x + 17, ly, ls_, False, '1A1A1A', key='lg')
        x += 17 + tw(c['name'], ls_) + (14 if pic else 26)
    for i, r in enumerate(rows):
        y = y0 + i * pit
        T(job, r, 4, y + th / 2, 11.5, False, '1A1A1A', key='row')
        for j, rs in enumerate(cells[i]):
            info = reasons.get(rs, {})
            f = cats.get(info.get('cat'), 'C8D3EE')
            x = labw + j * (tw_ + gw)
            U.rect(job, (x, y, tw_, th), f, 'tile')
            shown = C.CS.colour(f) if C.CS.ACTIVE.get('brand') else f
            ink = U.ink_on(shown, '1A1A1A')                # dark ink on a pale tile, white on a strong one
            gs = th * 0.52
            tx = x + th * 0.95
            ls = wrap(rs, s, x + tw_ - 7 - tx)
            if len(ls) > fit_n or any(tw(l, s) > x + tw_ - 5 - tx for l in ls):
                # a narrow tile: a smaller icon nearer the edge gives the words room (type stays at 9 pt)
                gs = th * 0.4
                tx = x + th * 0.72
                ls = wrap(rs, s, x + tw_ - 5 - tx)
            U.glyph(job, info.get('icon', 'star'), x + (tx - x) / 2 + 1, y + th / 2, gs, ink, 0.9)
            if len(ls) == 1:
                tx = max(tx, min(x + tw_ * 0.37, x + tw_ - 6 - tw(ls[0], s)))
            TL(job, ls, tx, y + th / 2, s, False, ink, 'l', key='tile', pitch=pitch(s) * 0.95)


# ================================================================================================= like 46
_RAMP10 = ['0A7BD6', '4DAAE0', '9AA83A', 'C2C22A', 'F8CB2E', 'F4A93A', 'F28B25', 'EE5B26', 'E8202A', 'B5161E']


def draw_bubble_grid(job, spec):
    """row_header, cols, rows, values [[0..100]] (colour), sizes [[>0]] (area), groups [[name, a, b]],
    bar {name, unit, values}, color_legend {title, labels}, size_legend (text)."""
    W, H = job.w_pt, job.h_pt
    cols, rows, vals, sizes = spec['cols'], spec['rows'], spec['values'], spec['sizes']
    nc, nr = len(cols), len(rows)
    bar = spec.get('bar')
    grp = spec.get('groups', [])
    bandw = 21.0 if grp else 0.0
    lx = bandw + 7
    fx0 = W * 0.262
    fx1 = W * (0.808 if bar else 0.99)
    fy0 = H * 0.215
    if bar:                                            # the bar heading sits under the colour key, never on its scale
        _bl = wrap(bar['name'] + (', ' + bar['unit'] if bar.get('unit') else ''), 8.5, W - W * 0.836 - 2, True)
        fy0 = max(fy0, 40 + len(_bl) * pitch(8.5) + 6 + max(8.0, 10))
    fy1 = H - 1
    pit = (fy1 - fy0) / (nr + 0.95)
    ry = lambda i: fy0 + pit * (0.48 + i)
    cwid = (fx1 - fx0) / nc
    U.outline(job, (fx0, fy0, fx1 - fx0, fy1 - fy0), '8C8C8C', 0.9)
    # the colour scale: the liked page's blue to red ramp; in a brand, the brand's own light to dark ramp, so the
    # order of the shades still reads as low to high
    ramp = _RAMP10
    C.CS.declare(ramp, 'ordinal')                 # ten levels, lowest first: any brand keeps them in order
    s = min(9.5, max(9.0, pit * 0.62))
    for i, r in enumerate(rows):                       # a name too long for the row column wraps (9 pt at least)
        rl = wrap(r, s, fx0 - lx - 8)
        TL(job, rl[:2], lx, ry(i) + pit * 0.02, s, False, '111111', 'l', key='row', pitch=min(pitch(s), pit * 0.5))
        U.line(job, [(fx0 - 3.5, ry(i)), (fx0, ry(i))], '999999', 0.5, key='tick')
    for g, a, b in grp:
        y_a = ry(a) - pit / 2 + (1.2 if a else -2)
        y_b = ry(b) + pit / 2 - 1.2
        U.vertical_band(job, (0, y_a, bandw, y_b - y_a), '0A2A8A', g, 9.0, 'FFFFFF')
    hs = 8.5
    hb = fy0 - max(8.0, pit * 0.95)
    for j, c in enumerate(cols):
        ls = wrap(c, hs, cwid - 3, True)
        TL(job, ls, fx0 + (j + 0.5) * cwid, hb, hs, True, '111111', 'c', 'bottom', key='col')
    if spec.get('row_header'):
        T(job, spec['row_header'], 0, hb, hs, True, '111111', 'l', 'baseline', key='rh')
    # area scale (diameter grows with the square root of size) set so the median bubble is about one row pitch, with a floor;
    # mid-size bubbles touch down a column as on the liked page
    flat = sorted(v for r in sizes for v in r if v > 0) or [1.0]
    med = flat[len(flat) // 2]
    k_ = pit * spec.get('median_fill', 0.85) / math.sqrt(med)
    dmax = min(cwid * 0.95, pit * 1.0)                   # a bubble never wider than its row: it stays in its row
    for i in range(nr):
        for j in range(nc):
            d = max(pit * 0.25, min(dmax, k_ * math.sqrt(max(sizes[i][j], 0))))
            col = ramp[max(0, min(9, int(vals[i][j] // 10)))]
            U.circle(job, fx0 + (j + 0.5) * cwid, ry(i), d / 2, col, 'FFFFFF', 0.5, 'bub')
    if bar:
        bx0 = W * 0.836
        bxm = W * 0.955
        vmax = max(bar['values']) or 1
        bname = bar['name'] + (', ' + bar['unit'] if bar.get('unit') else '')   # the unit on the heading's line
        bl = wrap(bname, hs, W - bx0 - 2, True)
        TL(job, bl, bx0, max(hb, 42 + len(bl) * pitch(hs)), hs, True, '111111', 'l', 'bottom', key='barh')   # under the key
        bh = min(pit * 0.72, 21.6)
        dec = bar.get('format', {}).get('decimals', 0)
        for i, v in enumerate(bar['values']):
            w = (bxm - bx0) * v / vmax
            U.rect(job, (bx0, ry(i) - bh / 2, w, bh), 'DDD9C4', 'bar')
            T(job, '%.*f' % (dec, v), bx0 + w + 3, ry(i), s, True, '111111', key='barv')
    cl = spec.get('color_legend')
    ly = 0.0
    if cl:
        x0, x1 = W * 0.833, W - 1
        ts = 9.0
        while ts > 7 and tw(cl.get('title', ''), ts) > x1 - x0 + 4:
            ts -= 0.25
        T(job, cl.get('title', ''), x0, ly + 7, ts, False, '111111', key='clg')
        sw = (x1 - x0) / 10
        for k, c in enumerate(ramp):
            U.rect(job, (x0 + k * sw, ly + 15, sw + 0.2, 7), c, 'clg')
        labs = cl.get('labels', ['0', '50', '100'])
        for k, lab in enumerate(labs):
            xx = x0 + (x1 - x0) * k / (len(labs) - 1)
            T(job, lab, xx, ly + 29, 9, False, '111111', 'l' if k == 0 else ('r' if k == len(labs) - 1 else 'c'), key='clg')
    if spec.get('size_legend'):
        x = W * 0.585
        U.circle(job, x, ly + 14, 8.5, 'C8C8C8', key='slg')
        ls = wrap(spec['size_legend'], 9, W * 0.815 - x - 14)
        TL(job, ls[:2], x + 14, ly + 14, 9, False, '111111', key='slg')


# ================================================================================================= like 48
def draw_element_tile_grid(job, spec):
    """tiles: [{r, c, code, num, cls}], classes {cls: hex or [hex, hex] (blend)}, highlight [[[r, c], ...]],
    row_labels {r: text}, placeholders [{r, c, num, text}], gap_before_row (extra space above that row)."""
    W, H = job.w_pt, job.h_pt
    tiles = spec['tiles']
    cls = spec.get('classes', {})
    ph = spec.get('placeholders', [])
    allrc = [(t['r'], t['c']) for t in tiles] + [(p['r'], p['c']) for p in ph]
    nr = max(r for r, _ in allrc) + 1
    nc = max(c for _, c in allrc) + 1
    gb = spec.get('gap_before_row')
    extra = 0.3 if gb is not None else 0
    # the grid is a fixed share of the slide width, centred on the slide; tiles a little taller than wide
    l_, t_, r_, b_ = U.edges(job)
    gw = min((r_ - l_) * spec.get('width_share', 0.64), W)
    px = gw / nc
    py = px * 1.19
    if (nr + extra) * py > H - 4:
        py = (H - 4) / (nr + extra)
        px = min(px, py / 1.19)
    tw_ = px * 0.93
    th = min(tw_ * 1.13, py * 0.9)
    gx0 = (l_ + r_) / 2 - nc * px / 2
    gy0 = max(2.0, (H - (nr + extra) * py) * 0.42)
    fs = max(6.0, min(10.5, tw_ * 0.42))
    ns = max(4.5, fs * 0.6)

    def xy(r, c):
        return gx0 + c * px, gy0 + r * py + (extra * py if gb is not None and r >= gb else 0)

    for t in tiles:
        x, y = xy(t['r'], t['c'])
        f = cls.get(t.get('cls'), 'FFFFFF')
        ink = '1A1A1A'
        if isinstance(f, (list, tuple)):
            sh = U.rect(job, (x, y, tw_, th), f[0], 'tile', line='1A1A1A', lw=0.75)
            U.grad(sh, [(0.15, f[0]), (0.85, f[1])], 35)
            # a blended tile: the words take the ink that reads on its darker end (brand shades keep the order of
            # brightness, so a dark end stays dark); a solid tile's words are set later, by the page's contrast pass
            dk = min(f, key=C.CS.lum)
            if C.CS.lum(dk) < 0.3:
                ink = 'FFFFFF'
        else:
            U.rect(job, (x, y, tw_, th), f, 'tile', line='1A1A1A', lw=0.75)
        T(job, str(t.get('num', '')), x + tw_ / 2, y + th * 0.16, ns, False, ink, 'c', key='num')
        T(job, t['code'], x + tw_ / 2, y + th * 0.55, fs, True, ink, 'c', key='code')
    for p in ph:
        x, y = xy(p['r'], p['c'])
        U.rect(job, (x, y, tw_, th), 'FFFFFF', 'ph', line='555555', lw=0.6, dash='dash')
        T(job, p.get('num', ''), x + 1.5, y + th * 0.15, ns, False, '1A1A1A', 'l', key='num')
        ps = max(5.0, fs * 0.62)
        ls = wrap(p.get('text', ''), ps, tw_ - 2, True)
        if len(ls) == 1 and ' ' in ls[0]:
            ls = ls[0].split(' ', 1)          # a centred two-line label, as on the liked page
        TL(job, ls[:2], x + tw_ / 2, y + th * 0.62, ps, True, '1A1A1A', 'c', key='ph', pitch=ps * 1.25)
    for r, lab in (spec.get('row_labels') or {}).items():
        r = int(r)
        cmin = min([c for (rr, c) in allrc if rr == r] or [0])
        x, y = xy(r, cmin)
        T(job, lab, x - 6, y + th * 0.55, max(6.0, fs * 0.72), True, '1A1A1A', 'r', key='rlab')
    for grp in spec.get('highlight', []):
        pts = [xy(r, c) for r, c in grp]
        x0 = min(p[0] for p in pts) - 2.2
        y0 = min(p[1] for p in pts) - 2.2
        x1 = max(p[0] for p in pts) + tw_ + 2.2
        y1 = max(p[1] for p in pts) + th + 2.2
        U.outline(job, (x0, y0, x1 - x0, y1 - y0), '00A6E6', 3.0, key='hl')
    # the key of the tile colours, in the open space of the top rows (between the first and the last columns)
    leg = spec.get('legend') or []
    if leg:
        cols_top = sorted(c for (rr, c) in allrc if rr == 0)
        xl = xy(0, (cols_top[0] if cols_top else 0) + 2)[0]
        xr = xy(0, (cols_top[-1] if cols_top else nc - 1) - 1)[0] + tw_
        ls_ = max(9.0, min(11.0, fs * 0.95))
        sq = ls_ * 1.05
        widths = [sq + 5 + tw(lab, ls_) for _, lab in leg]
        gap = 18
        tot = sum(widths) + gap * (len(leg) - 1)
        x = (xl + xr) / 2 - tot / 2
        yl = xy(0, 0)[1] + th * 0.5
        for (c_, lab), w_ in zip(leg, widths):
            f = cls.get(c_, 'FFFFFF')
            if isinstance(f, (list, tuple)):
                sh = U.rect(job, (x, yl - sq / 2, sq, sq), f[0], 'leg', line='1A1A1A', lw=0.75)
                U.grad(sh, [(0.15, f[0]), (0.85, f[1])], 35)
            else:
                U.rect(job, (x, yl - sq / 2, sq, sq), f, 'leg', line='1A1A1A', lw=0.75)
            T(job, lab, x + sq + 5, yl, ls_, False, '1A1A1A', 'l', key='leg')
            x += w_ + gap


# ================================================================================================= like 55
def _flag(job, x, y, w, h, flag):
    cols = flag.get('colors', ['CCCCCC'])
    n = len(cols)
    for k, c in enumerate(cols):
        if flag.get('dir', 'h') == 'h':
            U.rect(job, (x, y + k * h / n, w, h / n + 0.1), c, 'flag')
        else:
            U.rect(job, (x + k * w / n, y, w / n + 0.1, h), c, 'flag')
    if flag.get('dot'):
        U.circle(job, x + w * 0.5, y + h * 0.5, h * 0.22, flag['dot'], key='flag')


def _half_disc(job, cx, cy, r, color, side='l', key='mark'):
    import math as _m
    a0 = _m.pi / 2 if side == 'l' else -_m.pi / 2
    pts = [(cx + r * _m.cos(a0 + _m.pi * k / 16), cy - r * _m.sin(a0 + _m.pi * k / 16)) for k in range(17)]
    U.poly(job, pts, color, None, key)


def _panel(job, x0, W, H, pn):
    """dark takeaway panel on the right: thin rules top and bottom, small body lines and big statement lines."""
    # the panel bleeds off the top, right and bottom of the slide
    l_, t_, r_, b_ = U.edges(job)
    W = r_
    sh = U.rect(job, (x0, t_, W - x0, b_ - t_), pn.get('color', '0B1A3A'), 'panel')
    U.grad(sh, [(0, pn.get('color', '0B1A3A')), (0.55, '0F2259'), (1, pn.get('color2', '23379E'))], 60)
    pad = (W - x0) * 0.13
    w = W - x0 - 2 * pad
    ry0 = t_ + (b_ - t_) * 0.25
    ry1 = t_ + (b_ - t_) * 0.95
    U.line(job, [(x0 + pad, ry0), (W - pad, ry0)], 'C9D2EE', 0.6, key='prule')
    U.line(job, [(x0 + pad, ry1), (W - pad, ry1)], 'C9D2EE', 0.6, key='prule')
    blocks = []
    for b in pn.get('blocks', []):
        size = b.get('size', 9.5)
        bold = b.get('bold', False)
        ls = wrap(b['text'], size, w * (0.82 if b.get('face') else 1.0), bold)
        blocks.append((ls, size, bold, b.get('gap', 4), b.get('face')))
    tot = sum(len(ls) * pitch(sz) * 0.98 + g for ls, sz, _, g, _f in blocks)
    y = max(ry0 + 14, min(ry0 + (ry1 - ry0) * 0.14, (ry0 + ry1 - tot) / 2))
    for ls, sz, bold, g, face in blocks:
        p = pitch(sz) * 0.98
        if face:
            st = C.TextStyle(face=face.upper(), size=float(sz), bold=bold, color='FFFFFF')
            C.text_lines(job, ls, x0 + pad, y, st, align='l', valign='top', key='ptext', pitch=p)
        else:
            TL(job, ls, x0 + pad, y, sz, bold, 'FFFFFF', 'l', 'top', key='ptext', pitch=p)
        y += len(ls) * p + g


def draw_dot_timeline(job, spec):
    """header {country, bar, bar_unit, timeline_bold, timeline_rest}; legend {bars: [{name, color}],
    glyphs: [{name, glyph}]}; years [from, to], ticks, tick_labels, band [from, to]; bar_colors, bar_ticks, bar_max;
    rows [{name, flag {colors, dir, dot?}, bars: [..], events: [{year, glyph, vs: index into marker_colors, 2 = both
    (split marker)}]}]; panel {from (0..1), blocks: [{text, size, bold}]} (dark takeaway panel on the right)."""
    W0, H = job.w_pt, job.h_pt
    pn = spec.get('panel')
    W = U.slide_x(job, pn.get('from', 0.75)) - 12 if pn else W0
    if pn:
        _panel(job, U.slide_x(job, pn.get('from', 0.75)), W0, H, pn)
    rows = spec['rows']
    nr = len(rows)
    hd = spec.get('header', {})
    bcol = spec.get('bar_colors', ['0B1E33', '1CA4E9'])
    C.CS.declare(bcol, 'ordinal')         # the bar parts and the matching markers keep one order
    mcol = spec.get('marker_colors', ['0A0A0A', '1CA4E9'])
    fs = 8.5 if pn else 9.5
    nx = W * 0.075
    bx0, bx1 = W * 0.215, W * 0.345
    tx0, tx1 = W * 0.4, W * 0.975
    y0 = H * 0.2
    y1 = H - 20
    rp = (y1 - y0) / nr
    rmax = 0.30 * 72 / 0.62                # few rows: rows close up so the bars keep about 60 % of their row
    if rp > rmax:                          # and the block sits in the middle of the height
        rp = rmax
        y0 += ((H - 20) - (y0 + rp * nr)) / 2
        y1 = y0 + rp * nr
    ya, yb = spec['years']
    sx = lambda yr: tx0 + (yr - ya) / (yb - ya) * (tx1 - tx0)
    bmax = spec.get('bar_max', 100)
    if spec.get('band'):
        U.rect(job, (sx(spec['band'][0]), y0, sx(spec['band'][1]) - sx(spec['band'][0]), y1 - y0), 'E6E6E6', 'band')
    ticks = spec.get('ticks', [])
    for t in ticks:
        if ya < t:
            U.line(job, [(sx(t), y0), (sx(t), y1)], '9A9A9A', 0.6, 'dash', key='ygrid')
    for t, lab in zip(ticks, spec.get('tick_labels', [str(t) for t in ticks])):
        T(job, lab, sx(t), y1 + 10, fs, False, '111111', 'c', key='yaxis')
    for i in range(nr + 1):
        y = y0 + i * rp
        U.line(job, [(0, y), (bx0 - 2, y)], 'BDBDBD', 0.5, key='rsep')
        U.line(job, [(tx0, y), (tx1, y)], 'BDBDBD', 0.5, key='rsep')
    T(job, hd.get('country', ''), 0, y0 - 6, fs, True, '111111', 'l', 'baseline', key='th')
    bl = wrap(hd.get('bar', ''), fs, (tx0 - bx0) - 4, True)
    TL(job, bl, bx0 - 6, y0 - 6 - pitch(fs), fs, True, '111111', 'l', 'bottom', key='th')
    T(job, hd.get('bar_unit', '%'), bx0 - 6, y0 - 6, fs, False, '111111', 'l', 'baseline', key='unit')
    if hd.get('timeline_bold'):
        runs = [(hd['timeline_bold'], True, '111111'), (hd.get('timeline_rest', ''), False, '111111')]
        n_ = U.rich_lines(runs, tx1 - tx0, fs)
        U.rich(job, runs, tx0, y0 - 6 - (n_ - 0.5) * pitch(fs) + pitch(fs) * 0.17, tx1 - tx0, fs, key='th')
    lg = spec.get('legend', {})
    items = [('sq', b['name'], b['color']) for b in lg.get('bars', [])] +             [('gl', g['name'], g['glyph']) for g in lg.get('glyphs', [])]
    x = W
    for kind, name, v in reversed(items):
        x -= tw(name, fs)
        T(job, name, x, 7, fs, False, '111111', key='lg')
        if kind == 'sq':
            U.rect(job, (x - 13, 2, 10, 10), v, 'lg')
            x -= 13 + 8
        else:
            U.glyph(job, v, x - 9, 7, 10, '333333', 0.7)
            x -= 18 + 8
    d = min(rp * 0.66, 19)
    for i, r in enumerate(rows):
        cy = y0 + (i + 0.5) * rp
        fh = min(rp * 0.56, 14.0)
        _flag(job, 0, cy - fh / 2, fh * 1.5, fh, r.get('flag', {}))
        nx_ = max(nx + 2, fh * 1.5 + 9)
        nl_ = wrap(r['name'], fs, bx0 - 8 - nx_)        # a long market name wraps before the bars
        TL(job, nl_[:2], nx_, cy, fs, False, '111111', 'l', key='name')
        x = bx0
        bh = min(rp * 0.62, 0.30 * 72)                 # as thick as the liked page's rows, inside the row cap
        for k, v in enumerate(r.get('bars', [])):
            w = (bx1 - bx0) * v / bmax
            U.rect(job, (x, cy - bh / 2, w, bh), bcol[k % len(bcol)], 'bar')
            x += w
        prev = None
        for e in sorted(r.get('events', []), key=lambda e: e['year']):
            ex = sx(e['year'])
            if prev is not None and ex - prev < d * 0.62:
                ex = prev + d * 0.62
            prev = ex
            vs = e.get('vs', 0)
            if vs == 2:
                U.circle(job, ex, cy, d / 2, mcol[1], 'FFFFFF', 0.6, 'mark')
                _half_disc(job, ex, cy, d / 2 - 0.3, mcol[0], 'l')
                U.circle(job, ex, cy, d / 2, None, 'FFFFFF', 0.6, 'mark')
            else:
                U.circle(job, ex, cy, d / 2, mcol[vs % len(mcol)], 'FFFFFF', 0.6, 'mark')
            U.glyph(job, e.get('glyph', 'grid'), ex, cy, d * 0.58, 'FFFFFF', 0.7)
    U.line(job, [(bx0, y0), (bx0, y1)], '111111', 1.0, key='baxis')
    U.line(job, [(bx0, y1), (bx1, y1)], '111111', 1.0, key='baxis')
    for t in spec.get('bar_ticks', [0, 50, 100]):
        xx = bx0 + (bx1 - bx0) * t / bmax
        U.line(job, [(xx, y1), (xx, y1 - 3)], '111111', 0.75, key='baxis')
        T(job, str(t), xx, y1 + 9, fs, False, '111111', 'c', key='baxis')
