"""F3 map kinds: shaded_map, map_donut, callout_map, map_tables, bubble_map, route_map, bars_and_map.

Each draw_<kind>(job, spec) copies the form of one liked page. Native shapes only.
"""
import math

import common as C
import like_f3_util as U
from like_f3_util import tx, lines, para, tw, box, poly, polyline, circle, rrect, arrow, pen


def _fmt(v, f=None):
    f = f or {}
    d = f.get('decimals', 0)
    return '%s%s%s' % (f.get('prefix', ''), '{:,.{d}f}'.format(v, d=d), f.get('suffix', ''))


# ================================================================================================ shaded_map (like 8)
def draw_shaded_map(job, spec):
    """values {country: n}; points {place: [lon, lat]} for places too small for the map (labelled, not shaded);
    low, high colours of a continuous ramp; nodata; legend_title; note; list (True: a full height grey band at the right
    edge with the ranked 'Name (value)' list); list_n; tag (small label at the top of the band); window [lon0, lon1,
    lat0, lat1] (Pacific cropped by default). A wide shaded world map, value over name labels, a ramp legend."""
    W, H = job.w_pt, job.h_pt
    l_, t_, r_, b_ = U.edges(job)
    vals = {U.canon(k): v for k, v in spec['values'].items()}
    pts = spec.get('points', {})
    f = spec.get('format', {})
    lo_c, hi_c = spec.get('low', 'DCE05A'), spec.get('high', '3DBE8C')
    if C.CS.ACTIVE.get('brand'):                  # the ramp runs from a light tint to the brand's dark end
        lo_c, hi_c = C.CS.ordinal_colours(2)
    allv = list(spec['values'].values())
    vmin, vmax = min(allv), max(allv)
    gam = spec.get('gamma', 0.35)
    col = lambda v: U.lerp_hex(lo_c, hi_c, ((v - vmin) / ((vmax - vmin) or 1)) ** gam)
    panel = spec.get('list', True)
    px0 = (r_ - (r_ - l_) * spec.get('list_frac', 0.27)) if panel else W
    mapw = px0 - 12
    lo0, lo1, la0, la1 = spec.get('window', (-146, 207, -56, 80))
    P = U.proj((0, 0, mapw, H - 66), lo0, lo1, la0, la1, ys=spec.get('ys', 1.22), valign='t', align='l')
    clip = (0, 0, mapw, H - 60)
    fills = {k: col(v) for k, v in vals.items()}
    U.draw_countries(job, P, fills, default=spec.get('nodata', 'E3E3E3'), bw=0.35, clip=clip)
    # the same countries again one turn to the east, so the map wraps over the date line
    P2 = lambda lo, la: P(lo + 360, la)
    U.draw_countries(job, P2, fills, default=spec.get('nodata', 'E3E3E3'), bw=0.35, clip=clip)
    # labels: value over name, biggest first, skipped when they would overlap one already placed
    names = sorted(list(vals) + list(pts), key=lambda k: -(vals.get(k) if k in vals else spec['values'].get(k, 0)))
    placed = []
    ls = spec.get('label_pt', 6)
    short = spec.get('short', {})
    for n in names:
        if n in pts:
            c = pts[n]
            v = spec['values'].get(n, 0)
        else:
            c = U.centre(n)
            v = vals[n]
            if c and c[0] < lo0:
                c = (c[0] + 360, c[1])
        if not c:
            continue
        x, y = P(*c)
        nm = short.get(n) or next((k for k, vv in spec['values'].items() if U.canon(k) == n), n)
        w = max(tw(job, nm, ls), tw(job, _fmt(v, f), ls)) + 2
        hp = U.pitch(job, ls)
        r = (x - w / 2, y - hp, x + w / 2, y + hp)
        if any(not (r[2] < q[0] or r[0] > q[2] or r[3] < q[1] or r[1] > q[3]) for q in placed):
            continue
        if r[0] < 0 or r[2] > mapw or r[3] > clip[3]:
            continue
        placed.append(r)
        # each label sits on its own small white plate, so it reads on any shade and across any border
        pw_ = max(tw(job, nm, ls), tw(job, _fmt(v, f), ls)) + 4
        C.rect(job, (x - pw_ / 2, y - hp - 0.5, pw_, 2 * hp + 1), 'FFFFFF', 'plate', kind='fill')
        lines(job, [_fmt(v, f), nm], x, y, ls, '262626', align='c', valign='middle', key='lab')
    # legend under the map, left: caption with a drop arrow, a ramp bar, min and max; the note beside and below
    ly = min(P.box[1] + P.box[3] + 6, H - 52)
    lw_ = 112
    box(job, (0, ly, lw_, 13), 'FFFFFF', 'E6E6E6', 0.5, key='leg')
    tx(job, spec.get('legend_title', ''), 3, ly + 6.5, 6.5, '7F7F7F', key='leg')
    U.tri(job, lw_ - 7, ly + 8, 5, 3, 'A6A6A6', key='leg')
    n = 24
    for k in range(n):
        C.rect(job, (k * lw_ / n, ly + 18, lw_ / n + 0.3, 7), U.lerp_hex(lo_c, hi_c, k / (n - 1)), 'ramp', kind='fill')
    tx(job, _fmt(vmin, f), 1, ly + 31, 6.5, '595959', key='leg')
    tx(job, _fmt(vmax, f), lw_, ly + 31, 6.5, '595959', align='r', key='leg')
    if spec.get('note'):
        nl = U.wrap(job, spec['note'], mapw - 4, 7)
        lines(job, nl, 0, ly + 38, 7, INK, key='note')
    if panel:
        top = U.band_top(job, px0)
        Y = lambda fr: max(top + 12, t_ + fr * (b_ - t_))
        n_it = min(len(spec['values']), spec.get('list_n', 27))
        y0_, y1_ = max(Y(0.17), (Y(0.045) + 12) if spec.get('tag') else 0), Y(0.88)
        p_ = min(22.0, (y1_ - y0_) / max(1, n_it))
        pb_ = min(b_, y0_ + n_it * p_ + 16)       # the band ends under its last row, never two-thirds empty
        C.rect(job, (px0, top, r_ - px0, pb_ - top), spec.get('panel_fill', 'DADADA'), 'panel', kind='fill')
        if spec.get('tag'):
            tx(job, spec['tag'], r_ - (r_ - px0) * 0.3, Y(0.045), 7, '404040', align='r', key='tag')
        items = sorted(spec['values'].items(), key=lambda kv: -kv[1])[:spec.get('list_n', 27)]
        y0, y1 = max(Y(0.17), (Y(0.045) + 12) if spec.get('tag') else 0), Y(0.88)
        # a short list spreads over the band in larger type (up to 11 pt) instead of leaving it two-thirds empty
        p = min(22.0, (y1 - y0) / max(1, len(items)))
        size = max(9.0, min(11.0, p / 1.6))
        for k, (nm, v) in enumerate(items):
            tx(job, '%s (%s)' % (nm, _fmt(v, f).replace(',', '')), px0 + (r_ - px0) * 0.18, y0 + (k + 0.5) * p, size,
               '404040', key='list')


# ================================================================================================ map_donut (like 47)
def draw_map_donut(job, spec):
    """map: {values {country: v}, bins [edges], colors [hex per bin], labels [text per bin], nodata, nodata_label};
    heading, subheading, legend_caption; donut: {series [name, colour, light colour] x 2, items [{name, a, b}],
    centre [lines]}. A shaded world map on the left (about 58% of the width, under its own heading and rule), a binned
    legend strip with its caption top right, the series key under it, and a two-ring donut on the right with the
    item names outside the outer ring. Every place is a share of the box, so the page fills any box."""
    W, H = job.w_pt, job.h_pt
    m = spec['map']
    bins, cols = m['bins'], m['colors']
    vals = {U.canon(k): v for k, v in m['values'].items()}
    fill = lambda v: cols[sum(v >= b for b in bins)]
    C.CS.declare(list(cols), 'ordinal')               # the bins are levels, lowest first: one distinct step each
    mw = W * spec.get('map_frac', 0.56)
    rx = mw + W * 0.05                                # the right block starts here
    # right top: caption, strip legend (the bins and the no data box share one width, as the liked page)
    cap_h = para(job, spec.get('legend_caption', ''), rx, 0, W - rx, 10, INK, key='cap')
    sy = cap_h + 10
    nb = len(cols)
    sw = (W - rx - 10) / (nb + 1)
    for k, c in enumerate(cols):
        C.rect(job, (rx + k * sw, sy, sw, 11), c, 'strip', kind='fill')
        tx(job, m['labels'][k], rx + k * sw + sw / 2, sy + 23, 10, INK, align='c', key='strip')
    nx = rx + nb * sw + 10
    C.rect(job, (nx, sy, W - nx, 11), m.get('nodata', 'DEDEDE'), 'strip', kind='fill')
    tx(job, m.get('nodata_label', 'No data'), (nx + W) / 2, sy + 23, 10, INK, align='c', key='strip')
    # left: section heading, sub heading and rule level with the series key, then the map
    hy = sy + 44
    tx(job, spec.get('heading', ''), 0, hy, 12, INK, True, key='head')
    tx(job, spec.get('subheading', ''), 0, hy + 16, 11, '7F7F7F', key='head')
    C.line(job, [(0, hy + 28), (mw, hy + 28)], pen('595959', 0.6), 'rule')
    my = hy + 38
    P = U.proj((0, my, mw, H - my), -168, 192, -56, 80, ys=1.08, valign='t')
    U.draw_countries(job, P, {k: fill(v) for k, v in vals.items()}, default=m.get('nodata', 'DEDEDE'), bw=0.4)
    d = spec['donut']
    (n1, c1, l1), (n2, c2, l2) = d['series']
    lx = W - max(tw(job, n1, 10), tw(job, n2, 10)) - 14
    for k, (nm, c) in enumerate(((n1, c1), (n2, c2))):
        C.rect(job, (lx, hy - 6 + 16 * k, 9, 9), c, 'key', kind='fill')
        tx(job, nm, lx + 13, hy - 1.5 + 16 * k, 10, INK, key='leg')
    # donut: outer ring = series a, inner ring = series b; the last item in the light colours
    items = d['items']
    lab = 11.5
    namew = max(max(tw(job, l, lab) for l in U.wrap(job, it['name'], W * 0.09, lab)) for it in items)
    top = hy + 16 + 12
    gx = mw + 12                                      # the donut's names may use the gap beside the map
    R0 = min((H - top - 4) / 2, (W - gx - 2 * (namew + 10)) / 2)
    R0 = d.get('r', R0)
    cx = gx + (W - gx) / 2
    cy = top + (H - top) / 2
    ctr_ = [str(t).format(a=sum(i_['a'] for i_ in d['items']), b=sum(i_['b'] for i_ in d['items']),
                          b10=sum(i_['b'] for i_ in d['items']) / 10.0) for t in d.get('centre', [])]
    cw_ = max([tw(job, t, 14, True) for t in ctr_] or [0])
    r_out, r_mid = R0, R0 * 0.75
    r_in = min(max(R0 * 0.45, cw_ / 2 + 6), R0 * 0.6)  # the hole holds the total at 14 pt
    for ring, (key_, c, lc, ra, rb) in enumerate((('a', c1, l1, r_mid, r_out), ('b', c2, l2, r_in, r_mid))):
        tot = sum(i[key_] for i in items)
        a = 0.0
        for k, it in enumerate(items):
            span = 360.0 * it[key_] / tot
            last = k == len(items) - 1
            poly(job, U.sector(cx, cy, ra, rb, a, a + span), lc if last else c, key='wedge')   # one shape per wedge
            a += span
    for ring, (key_, ra, rb) in enumerate((('a', r_mid, r_out), ('b', r_in, r_mid))):
        tot = sum(i[key_] for i in items)
        a = 0.0
        for it in items:                              # white gaps between the wedges and between the rings
            s_ = math.radians(a)
            C.line(job, [(cx + ra * math.sin(s_), cy - ra * math.cos(s_)), (cx + rb * math.sin(s_), cy - rb * math.cos(s_))],
                   pen('FFFFFF', 1.2), 'sep')
            a += 360.0 * it[key_] / tot
    circle(job, cx, cy, r_mid, None, 'FFFFFF', 1.2, key='sep')   # the white line between the two rings
    circle(job, cx, cy, r_in, 'FFFFFF', key='hole')   # the hole: the total sits on white
    # outer labels at the middle angle of each outer segment
    tot = sum(i['a'] for i in items)
    a = 0.0
    for it in items:
        span = 360.0 * it['a'] / tot
        mid = math.radians(a + span / 2)
        a += span
        ls = U.wrap(job, it['name'], W * 0.09, lab)
        hh_ = len(ls) * U.pitch(job, lab)
        sn, cs_ = math.sin(mid), math.cos(mid)
        # the name stands off the ring by its own half height where the ring is above or below it
        rr = r_out + 8 + abs(cs_) * hh_ / 2
        lx_, ly_ = cx + rr * sn, cy - rr * cs_
        if ly_ + hh_ / 2 > H - 2 or ly_ - hh_ / 2 < top - 4:
            # no room outside the ring (the bottom of the box): the name goes on its own segment, so the largest
            # item is always named
            rm = (r_mid + r_out) / 2
            lines(job, ls, cx + rm * sn, cy - rm * cs_, lab, 'FFFFFF', align='c', valign='middle', key='seg')
            continue
        if abs(sn) < 0.3:                                 # at the top or the bottom: centred over or under the ring
            lines(job, ls, lx_, ly_, lab, INK, align='c', valign='middle', key='seg')
            continue
        right = sn >= 0
        if right:
            lx_ = min(lx_, W - max(tw(job, l, lab) for l in ls))
        lines(job, ls, lx_, ly_, lab, INK, align='l' if right else 'r', valign='middle', key='seg')
    # the total in the hole is worked out from the items: '{a}' and '{b}' in a centre line take the sums of the two
    # series ('{b10}' is the second sum over ten, for a series kept in tenths)
    sa, sb = sum(i_['a'] for i_ in items), sum(i_['b'] for i_ in items)
    ctr = [str(t).format(a=sa, b=sb, b10=sb / 10.0) for t in d.get('centre', [])]
    cc = [INK, c1, c2]
    csz = 14.0
    while csz > 10 and ctr and max(tw(job, t, csz, True) for t in ctr) > r_in * 2 - 8:
        csz -= 0.5
    pz = U.pitch(job, csz)
    for k, t in enumerate(ctr):
        tx(job, t, cx, cy + (k - (len(ctr) - 1) / 2) * pz, csz, cc[k % 3], True, align='c', key='ctr')


INK = '000000'


# ================================================================================================ callout_map (like 60)
def _trend_icon(job, cx, cy, up, bg):
    circle(job, cx, cy, 12, bg, 'C8CDD5', 0.75, key='trend')
    if up:
        arrow(job, (cx - 6, cy + 5), (cx + 6, cy - 6), 'FFFFFF', 2.4, 6.5, 'trend')     # white on the dark disc: direction, not colour
    else:
        arrow(job, (cx - 6, cy - 5), (cx + 6, cy + 6), 'FFFFFF', 2.4, 6.5, 'trend')


def draw_callout_map(job, spec):
    """values {country: v}, bins [edges low->high], colors [hex per bin], bin_labels; nodata; bg;
    regions [{name, rows [[label, value], ...], trend up|down, at [lon, lat], box [x, y] chart pt (top-left),
    icon l|r}]. A dark page: a binned world map, a legend on the left, outlined callout boxes with a trend icon."""
    W, H = job.w_pt, job.h_pt
    l_, t_, r_, b_ = U.edges(job)
    bg = spec.get('bg', '0B1A2C')
    C.rect(job, (l_, 0, r_ - l_, H), bg, 'bg', kind='fill')       # the dark field runs to both slide edges
    bins, cols = spec['bins'], spec['colors']
    # the bins are a scale, lowest first; a white bin is told apart from the page's white ink (arrows, text) so
    # declaring the scale does not repaint them
    cols = [c if c.upper() != 'FFFFFF' else 'FCFCFC' for c in cols]
    # on the dark page the scale runs the other way: the highest bin is the lightest and stands out; it takes the
    # accent only when the accent itself reads on the page
    br = C.CS.ACTIVE.get('brand')
    pg = C.CS.colour(spec.get('bg', '0B1A2C')) if br else None
    acc_ok = bool(br) and C.CS.contrast(br['accent'], pg) >= 3.0
    if acc_ok:
        C.CS.declare(list(reversed(cols)), 'ordinal', accent=[0])
    else:                                  # no readable accent: the top bin is plain white, the hot spots stand out
        cols = cols[:-1] + ['FFFFFF']
        C.CS.declare(list(reversed(cols[:-1])), 'ordinal')
    vals = {U.canon(k): v for k, v in spec['values'].items()}
    fill = lambda v: cols[sum(v >= b for b in bins)]
    mb = spec.get('map_box', (l_ + 40, 4, r_ - l_ - 44, H - 8))
    P = U.proj(mb, -168, 190, -56, 83, ys=spec.get('ys', 1.1), align='r')
    U.draw_countries(job, P, {k: fill(v) for k, v in vals.items()}, default=spec.get('nodata', '56606C'), border=bg, bw=0.4)
    # legend (bottom left, over the ocean)
    lx = l_ + 22
    ly = H - 16 - 15.5 * len(cols)
    arrow(job, (lx, ly + 5), (lx + 8, ly - 4), 'FFFFFF', 1.6, 4.5, 'glyph')     # the trend sign, not a colour swatch
    tx(job, spec.get('trend_label', 'Trend'), lx + 16, ly, 8.5, 'FFFFFF', key='leg')
    order = list(range(len(cols)))[::-1]
    for k, i in enumerate(order):
        y = ly + 16 + 15.5 * k
        C.rect(job, (lx, y - 4.5, 9, 9), cols[i], 'leg', kind='fill')
        tx(job, spec['bin_labels'][i], lx + 16, y, 8.5, 'FFFFFF', key='leg')
    # callouts
    bw_, bh_ = 110, 56
    for rg in spec['regions']:
        ax, ay = P(*rg['at'])
        rw = rg.get('w', bw_)
        if rg.get('off'):
            bx, by = ax + rg['off'][0], ay + rg['off'][1]
            bx = min(max(bx, l_ + 16), r_ - rw - 18)
            by = min(max(by, 2), H - bh_ - 2)
        elif rg.get('box'):
            bx, by = rg['box']
        else:                       # no position given: above the anchor (below it near the top), kept on the map side
            bx = min(max(ax - rw * 0.35, 150), W - rw - 18)
            by = ay - bh_ - 34 if ay - bh_ - 34 > 4 else ay + 34
            by = min(by, H - bh_ - 2)
        # leader first, so the box covers its end
        if bx - 4 <= ax <= bx + rw + 4:
            sx, sy = ax, (by + bh_ if ay > by else by)
            polyline(job, [(sx, sy), (ax, ay)], 'D9D9D9', 0.6, key='lead')
        elif ay > by + bh_ or ay < by:
            sx = bx + rw * 0.35
            sy = by + bh_ if ay > by else by
            polyline(job, [(sx, sy), (sx, ay), (ax, ay)], 'D9D9D9', 0.6, key='lead')
        else:
            sx = bx + rw if ax > bx + rw else bx
            polyline(job, [(sx, ay), (ax, ay)], 'D9D9D9', 0.6, key='lead')
        C.rect(job, (bx, by, rw, bh_), bg, 'callout', kind='fill')
        box(job, (bx, by, rw, bh_), None, 'C8CDD5', 0.6, key='callout')
        tx(job, rg['name'], bx + 12, by + 12, 10.5, 'FFFFFF', True, key='callout')
        for k, (lab, v) in enumerate(rg['rows']):
            tx(job, lab, bx + 12, by + 31 + 13 * k, 8, 'FFFFFF', key='callout')
            tx(job, v, bx + rw - 7, by + 31 + 13 * k, 9.5, 'FFFFFF', True, align='r', key='callout')
        icx = bx + rw + 4 if rg.get('icon', 'l') == 'r' else bx - 4
        _trend_icon(job, icx, by + bh_ * 0.52, rg.get('trend', 'up') == 'up', bg)
    if spec.get('stamp'):
        tx(job, spec['stamp'], r_ - 30, 10, 7, 'E0201B', align='r', key='stamp')


# ================================================================================================ map_tables (like 53)
def _person(job, cx, top, h, col, key='icon'):
    hr = h * 0.17
    circle(job, cx, top + hr, hr, col, key=key)
    rrect(job, (cx - h * 0.2, top + 2 * hr + h * 0.04, h * 0.4, h * 0.42), col, key=key, adj=0.3)
    C.rect(job, (cx - h * 0.15, top + 2 * hr + h * 0.4, h * 0.11, h * 0.26), col, key, kind='fill')
    C.rect(job, (cx + h * 0.04, top + 2 * hr + h * 0.4, h * 0.11, h * 0.26), col, key, kind='fill')


def icon(job, kind, x, y, s, col='2A6CB8'):
    """small pictograms built from native shapes (x, y top-left, s size)."""
    if kind == 'group':
        _person(job, x + s * 0.2, y + s * 0.1, s * 0.75, col); _person(job, x + s * 0.8, y + s * 0.1, s * 0.75, col)
        _person(job, x + s * 0.5, y, s * 0.85, col)
    elif kind == 'elder':
        _person(job, x + s * 0.45, y, s * 0.95, col)
        polyline(job, [(x + s * 0.78, y + s * 0.45), (x + s * 0.82, y + s)], col, 1.5, key='icon')
    elif kind == 'laptop':
        _person(job, x + s * 0.35, y, s * 0.8, col)
        poly(job, [(x + s * 0.45, y + s * 0.9), (x + s, y + s * 0.9), (x + s * 0.92, y + s * 0.55), (x + s * 0.55, y + s * 0.55)],
             col, key='icon')
    elif kind == 'family':
        _person(job, x + s * 0.2, y, s * 0.8, col); _person(job, x + s * 0.55, y, s * 0.8, col)
        _person(job, x + s * 0.12, y + s * 0.45, s * 0.5, col); _person(job, x + s * 0.85, y + s * 0.45, s * 0.5, col)
    else:   # globe of people
        circle(job, x + s / 2, y + s * 0.62, s * 0.38, None, col, 1.2, key='icon')
        polyline(job, [(x + s * 0.12, y + s * 0.62), (x + s * 0.88, y + s * 0.62)], col, 1.0, key='icon')
        for k in range(3):
            _person(job, x + s * (0.25 + 0.25 * k), y, s * 0.45, col)


REGION_COLORS = {'North America': '10B2EA', 'South America': '0A8FC4', 'Europe': '0B5DAF', 'Africa': 'A5E0F7',
                 'Middle East': 'A5E0F7', 'Asia': 'A3CFF5', 'Oceania': '063D76'}


def draw_map_tables(job, spec):
    """items [{title, text, icon}] (left panel); key [label, col1, col2] (top right); tables [{name, rows [[label, a, b]],
    at [lon, lat], x (chart pt), pos top|bottom}]; region_colors {region: hex}. A region-coloured world map with small
    two-period tables around it, each tied to its region by a leader and a diamond."""
    W, H = job.w_pt, job.h_pt
    items = spec.get('items', [])
    lw = spec.get('rail_w', 168) if items else 0
    if items:
        C.rect(job, (0, 0, lw, H), 'F6F6F6', 'panel', kind='fill')
        ih = H / len(items)
        for k, it in enumerate(items):
            y0 = k * ih
            if k:
                C.line(job, [(8, y0), (lw - 8, y0)], pen('D9D9D9', 0.6), 'sep')
            th_ = U.pitch(job, 8.5) + len(U.wrap(job, it['text'], lw - 46, 8)) * U.pitch(job, 8)
            ty = y0 + (ih - th_) / 2
            icon(job, it.get('icon', 'group'), 5, y0 + ih / 2 - 16, 30)
            tx(job, it['title'], 42, ty + U.pitch(job, 8.5) / 2, 8.5, '1F6FC0', True, key='item')
            para(job, it['text'], 42, ty + U.pitch(job, 8.5), lw - 46, 8, '262626', key='item')
    # key, top right
    kx = W
    for k, t in enumerate(reversed(spec.get('key', []))):
        wv = max(tw(job, t, 6.5) + 8, 18)
        kx -= wv + 2
        fillc = ['00B0F0', 'D9D9D9', 'F2F2F2'][min(k, 2)]
        C.rect(job, (kx, 0, wv, 10), fillc, 'key', kind='fill')
        tx(job, t, kx + wv / 2, 5, 6.5, 'FFFFFF' if k == 0 else '404040', align='c', key='key')
    rc = dict(REGION_COLORS, **spec.get('region_colors', {}))
    fills = {}
    for n in U.countries():
        r = U.region_of(n)
        if r:
            fills[n] = rc.get(r, 'DDDDDD')
    mx0 = lw + 12
    # each table sized from its own text: values at the value size (11, bold), labels at 10. Tables of one row
    # (top or bottom) that do not fit side by side wrap their labels; then they keep their order, never overlap
    vs, ls_ = 9.5, 7.5
    lp_ = U.pitch(job, vs) + 2
    gap = 10
    tabs = []
    for tb in spec['tables']:
        rw = max(tw(job, r[0], ls_) for r in tb['rows']) + 8
        cw = max(tw(job, str(v), vs, True) for r in tb['rows'] for v in r[1:3]) + 8
        tabs.append(dict(tb=tb, rw=rw, cw=cw, pos=tb.get('pos', 'top')))
    span = W - mx0
    for pos in ('top', 'bottom'):
        g = [t for t in tabs if t['pos'] == pos]
        if not g:
            continue
        need = sum(t['rw'] + 2 * t['cw'] + 4 for t in g) + gap * (len(g) - 1)
        if need > span:
            cut = (need - span) / len(g)
            for t in g:
                t['rw'] = max(t['rw'] - cut, 64)
        for t in g:
            t['lines'] = [U.wrap(job, r[0], t['rw'] - 6, ls_)[:2] for r in t['tb']['rows']]
            t['rh'] = [max(len(l), 1) * U.pitch(job, ls_) * 0.98 + 4 if len(l) > 1 else lp_ for l in t['lines']]
            t['tw'] = t['rw'] + 2 * t['cw'] + 4
            t['th'] = 14 + sum(t['rh'])
        n_ = len(g)
        tot = sum(t['tw'] for t in g)
        free = max(span - tot, 0)
        for k, t in enumerate(g):            # wanted x: the spec's, else spread evenly
            t['x'] = t['tb'].get('x', mx0 + sum(q['tw'] for q in g[:k]) + (free * k / (n_ - 1) if n_ > 1 else free / 2))
        g.sort(key=lambda t: t['x'])
        end = mx0 - gap
        for t in g:                           # push right past the table before
            t['x'] = max(t['x'], end + gap)
            end = t['x'] + t['tw']
        over = end - W
        if over > 0:                          # then pull back left from the right edge
            nxt = W
            for t in reversed(g):
                t['x'] = min(t['x'], nxt - t['tw'])
                nxt = t['x'] - gap
    th_top = max([t['th'] for t in tabs if t['pos'] == 'top'] or [0])
    th_bot = max([t['th'] for t in tabs if t['pos'] != 'top'] or [0])
    my0 = (16 + th_top + 12) if th_top else 16          # the map (Greenland reaches past 78N) keeps clear of the tables
    my1 = (H - th_bot - 4) if th_bot else H
    P = U.proj((mx0, my0, W - mx0, my1 - my0), -168, 192, -56, 78, ys=1.08)
    U.draw_countries(job, P, fills, border='FFFFFF', bw=0.35)
    for t in tabs:
        tb, rw, cw, x0, th = t['tb'], t['rw'], t['cw'], t['x'], t['th']
        y0 = 16 if t['pos'] == 'top' else H - th
        ax, ay = P(*tb['at'])
        lx = min(max(ax, x0 + 10), x0 + rw)
        sy = y0 + th if y0 < ay else y0
        if abs(lx - ax) < 0.5:
            polyline(job, [(lx, sy), (ax, ay)], '000000', 0.75, key='lead')
        else:
            polyline(job, [(lx, sy), (lx, ay), (ax, ay)], '000000', 0.75, key='lead')
        poly(job, [(ax, ay - 4.5), (ax + 4.5, ay), (ax, ay + 4.5), (ax - 4.5, ay)], '0B2B4F', 'FFFFFF', 0.75, key='dia')
        tx(job, tb['name'], x0, y0 + 6, 8, '1F6FC0', True, key='th')
        ry = y0 + 14
        for row, ls, rh in zip(tb['rows'], t['lines'], t['rh']):
            C.rect(job, (x0, ry, rw, rh - 1.2), 'F2F2F2', 'tbl', kind='fill')
            lines(job, ls, x0 + 3, ry + rh / 2 - 0.6, ls_, INK,
                  valign='middle', key='rowlab', pitch=U.pitch(job, ls_) * 0.98) if len(ls) > 1 else                 tx(job, row[0], x0 + 3, ry + rh / 2 - 0.6, ls_, INK, key='rowlab')
            C.rect(job, (x0 + rw + 2, ry, cw, rh - 1.2), 'D9D9D9', 'tbl', kind='fill')
            tx(job, row[1], x0 + rw + 2 + cw / 2, ry + rh / 2 - 0.6, vs, INK, True, align='c', key='val')
            C.rect(job, (x0 + rw + 4 + cw, ry, cw, rh - 1.2), '00B0F0', 'tbl', kind='fill')
            tx(job, row[2], x0 + rw + 4 + cw * 1.5, ry + rh / 2 - 0.6, vs, 'FFFFFF', True, align='c', key='val')
            ry += rh


# ================================================================================================ bubble_map (like 36)
def _glyph(job, kind, cx, cy, s, col='FFFFFF'):
    if kind == 'up':
        arrow(job, (cx, cy + s / 2), (cx, cy - s / 2), col, s * 0.15, s * 0.42, 'glyph', hw=0.8)
    elif kind == 'down':
        arrow(job, (cx, cy - s / 2), (cx, cy + s / 2), col, s * 0.15, s * 0.42, 'glyph', hw=0.8)
    else:
        rrect(job, (cx - s * 0.48, cy - s * 0.36, s * 0.96, s * 0.27), col, key='glyph', adj=0.5)
        rrect(job, (cx - s * 0.48, cy + s * 0.09, s * 0.96, s * 0.27), col, key='glyph', adj=0.5)


def _glyphs(job, ks, cx, cy, s, col='FFFFFF'):
    gap = s * (1.15 if 'eq' in ks else 0.72)
    w = gap * (len(ks) - 1)
    for k, g in enumerate(ks):
        _glyph(job, g, cx - w / 2 + k * gap, cy, s, col)


SIGN = {'up': '↑', 'down': '↓', 'eq': '='}


def _signs(job, ks, cx, cy, s, col='FFFFFF'):
    """the bubble's trend as one bold string of arrow and equals signs (like the liked page, whose trend marks are
    type set inside the bubble): it is the bubble's own label, so it sits inside it like the region name."""
    t = ''.join(SIGN[g] for g in ks)
    size = s * 1.3
    # a heavy face for the signs, so the arrows read as strong as the liked page's marks
    C.text(job, t, cx, cy, U.sty(job, size, col, True, face='Arial Black'), align='c', valign='middle', key='sign')


def house(job, x, y, s):
    poly(job, [(x, y + s * 0.42), (x + s * 0.5, y), (x + s, y + s * 0.42)], '7F7F7F', key='house')
    C.rect(job, (x + s * 0.1, y + s * 0.42, s * 0.8, s * 0.5), 'A6A6A6', 'house', kind='fill')
    for k in range(3):
        C.rect(job, (x + s * (0.18 + 0.24 * k), y + s * 0.52, s * 0.14, s * 0.14), 'F2F2F2', 'house', kind='fill')
    C.rect(job, (x + s * 0.43, y + s * 0.72, s * 0.14, s * 0.2), '595959', 'house', kind='fill')


def suitcases(job, x, y, s):
    hs = [0.2, 0.24, 0.26, 0.3]
    cy = y + s
    for k, h in enumerate(hs):
        w = s * (0.78 - 0.08 * k)
        cy -= s * h
        rrect(job, (x + (s - w) / 2, cy, w, s * h - 0.9), ['3A3A3A', '4A4A4A', '333333', '505050'][k], '7F7F7F', 0.5,
              key='case', adj=0.2)
        C.rect(job, (x + (s - w) / 2 + w * 0.2, cy + s * h * 0.4, w * 0.08, s * h * 0.25), '9A9A9A', 'case', kind='fill')
        C.rect(job, (x + (s - w) / 2 + w * 0.72, cy + s * h * 0.4, w * 0.08, s * h * 0.25), '9A9A9A', 'case', kind='fill')
    C.rect(job, (x + s * 0.42, cy - s * 0.07, s * 0.16, s * 0.07), '3A3A3A', 'case', kind='fill')


def draw_bubble_map(job, spec):
    """bubbles [{name, sub?, x, y (0..1 of the box), r (pt), top [up|eq|down], bottom [up|eq|down]}], legend
    [trend label, locals label, tourists label], corner {head [lines], rows [{big, color, bold, rest}]}.
    A dot-grid world map with big red region bubbles carrying trend glyphs and two small icons each."""
    W, H = job.w_pt, job.h_pt
    l_, t_, r_, b_ = U.edges(job)
    red = spec.get('color', 'CC0000')
    step = spec.get('dot_step', 10.8)
    rings = [r for n in U.countries() for r in U.rings(n) if len(r) > 3]
    bbs = [(min(p[0] for p in r), max(p[0] for p in r), min(p[1] for p in r), max(p[1] for p in r)) for r in rings]
    lon0, lon1, lat0, lat1 = spec.get('window', (-165, 178, -52, 80))
    keep_out = [(0, 0, 118, 92)]                      # the legend corner stays clear of dots
    if spec.get('heading'):
        keep_out.append((0, 0, W, 28))               # the heading line stays clear of dots
    if spec.get('callout'):
        keep_out.append((0, H - min(W, H) * 0.31, min(W, H) * 0.31, H))
    cn = spec.get('corner')
    R = spec.get('corner_r', 200)
    ccx, ccy = l_ + 40, b_ + 30
    yy = step / 2
    while yy < H - 2:
        xx = step / 2
        while xx < W - 2:
            lon = lon0 + xx / W * (lon1 - lon0)
            lat = lat1 - yy / H * (lat1 - lat0)
            free = not any(a <= xx <= c and b <= yy <= d for a, b, c, d in keep_out)
            if cn and math.hypot(xx - ccx, yy - ccy) < R + 6:
                free = False
            if free and any(b[0] <= lon <= b[1] and b[2] <= lat <= b[3] and U.inside((lon, lat), r)
                            for b, r in zip(bbs, rings)):
                circle(job, xx, yy, step * 0.25, 'C9C9C9', key='dot')
            xx += step
        yy += step
    if cn:
        # a quarter disc that bleeds off the slide's bottom left corner, sent behind the page text
        pts = [(ccx + R * math.cos(math.radians(a)), ccy - R * math.sin(math.radians(a))) for a in range(0, 181, 3)]
        pts = U.K._clip(pts, (l_, t_, r_ - l_, b_ - t_))
        poly(job, pts, 'E3E3E3', key='corner')
        U.send_back(job, 1)
        y = ccy - R * 0.90
        cx0 = ccx + R * 0.32
        for t in cn['head']:
            tx(job, t, cx0, y, 8.5, INK, True, align='c', key='corner')
            y += 10
        for k_, row in enumerate(cn['rows']):
            bx = cx0 - 46 + 14 * k_
            num = row['big'][1:-1]
            tx(job, row['big'][0], bx - 11, y + 15, 12, row['color'], True, key='corner')
            tx(job, num, bx, y + 13, 26, row['color'], True, key='corner')
            nx = bx + tw(job, num, 26, True)
            tx(job, row['big'][-1], nx + 1, y + 19, 11, row['color'], True, key='corner')
            tl = [row['bold']] + row['rest']
            for k, t in enumerate(tl):
                tx(job, t, nx + 14, y + 3 + k * 10.5, 9.5, row['color'], k == 0, key='corner')
            y += max(10.5 * len(tl), 24) + 3
    if any(b.get('value') is not None for b in spec['bubbles']):
        return _value_bubbles(job, spec, W, H, red)
    # legend top left
    lg = spec.get('legend', ['Trend', 'Locals', 'Tourists'])
    for k, g in enumerate(('up', 'eq', 'down')):
        circle(job, 8 + 13 * k, 10, 7.5, red, key='leg')
        _glyph(job, g, 8 + 13 * k, 10, 8.5)
    tx(job, lg[0], 44, 10, 9, INK, key='leg')
    house(job, 5, 28, 24)
    tx(job, lg[1], 44, 41, 9, INK, key='leg')
    suitcases(job, 6, 58, 24)
    tx(job, lg[2], 44, 71, 9, INK, key='leg')
    big = max(b['r'] for b in spec['bubbles'])
    k_ = spec.get('r_scale', min(W * 0.095, H * 0.235) / big)   # largest about 18 to 19% of the width across
    TP = [[b['x'] * W, b['y'] * H, b['r'] * k_, b] for b in spec['bubbles']]
    _place_bubbles(TP, W, H, 0, 10, [(0, 0, 118, 92)] + ([(0, H - R, R * 0.75, H)] if cn else []))
    for cx, cy, r, b in TP:
        circle(job, cx, cy, r + 2.2, 'D9D9D9', key='bub')
        circle(job, cx, cy, r, red, 'FFFFFF', 2.6, key='bub')
        size = b.get('size', 19 if r > 56 else 17)
        while tw(job, b['name'], size, True) > r * 1.75 and size > 12:
            size -= 0.5
        name_lines = [b['name']]
        if tw(job, b['name'], size, True) > r * 1.75:   # still too wide: two balanced lines, inside the bubble
            nl2, size = _name_lines(job, b['name'], size, r)
            name_lines = nl2 or [b['name']]
        sub = U.wrap(job, b['sub'], r * 1.3, 8) if b.get('sub') else []
        lines(job, name_lines, cx, cy - (r * 0.2 if sub else 0), size, 'FFFFFF', True, align='c', valign='middle', key='bub')
        if sub:
            lines(job, sub, cx, cy - r * 0.2 + size * 0.55, 8, 'FFFFFF', align='c', valign='top', key='bub')
        gs = r * 0.4
        ty = cy - r * 0.56 if not sub else cy - r * 0.6
        by = cy + r * 0.5 if not sub else cy + r * 0.66
        nh = len(name_lines) * U.pitch(job, size)       # the signs keep clear of a name on two or three lines
        ty = min(ty, cy - nh / 2 - gs * 0.75)
        if not sub:
            by = max(by, cy + nh / 2 + gs * 0.75)
        if sub:                                       # the bottom signs sit clear under the sub lines
            by = max(by, cy - r * 0.2 + size * 0.55 + len(sub) * U.pitch(job, 8) + gs * 0.75)
        if b.get('top'):
            _signs(job, b['top'], cx, ty, gs)
        if b.get('bottom'):
            _signs(job, b['bottom'], cx + r * 0.05, by, gs)
        hs = r * 0.7
        house(job, cx + r * 0.36, cy - r * 1.0, hs)
        suitcases(job, cx - r * 1.0, cy + r * 0.3, r * 0.58)
        del name_lines


def _place_bubbles(P, W, H, top, gap, keep=()):
    """P = [[cx, cy, r, item], ...]: push the bubbles apart (gap pt between rims), keep them in the box under top and
    out of the keep squares; when they still overlap after the pushes, shrink every bubble 6% and try again, so the
    bubbles are as big as the box allows and never touch."""
    x0s = [(q[0], q[1]) for q in P]
    for _try in range(14):
        for q, (x, y) in zip(P, x0s):
            q[0], q[1] = x, y
            q[1] = max(q[1], top + q[2] + 4)
        for _ in range(300):
            moved = False
            for i in range(len(P)):
                for j in range(i + 1, len(P)):
                    a, c = P[i], P[j]
                    dx, dy = c[0] - a[0], c[1] - a[1]
                    d = math.hypot(dx, dy) or 0.1
                    need = a[2] + c[2] + gap
                    if d < need:
                        k = (need - d) / 2 / d
                        a[0] -= dx * k; a[1] -= dy * k; c[0] += dx * k; c[1] += dy * k
                        moved = True
            for q in P:
                q[0] = min(max(q[0], q[2] + 4), W - q[2] - 4)
                q[1] = min(max(q[1], top + q[2] + 4), H - q[2] - 4)
                for kx0, ky0, kx1, ky1 in keep:      # out of a keep square (the callout disk, the legend)
                    if q[0] - q[2] < kx1 and q[1] + q[2] > ky0 and q[0] + q[2] > kx0 and q[1] - q[2] < ky1:
                        q[0] = kx1 + q[2] + 2
                        moved = True
            if not moved:
                break
        bad = any(math.hypot(P[i][0] - P[j][0], P[i][1] - P[j][1]) < P[i][2] + P[j][2] + gap * 0.5
                  for i in range(len(P)) for j in range(i + 1, len(P)))
        bad = bad or any(q[0] - q[2] < 0 or q[0] + q[2] > W or q[1] + q[2] > H for q in P)
        if not bad:
            return P
        for q in P:
            q[2] *= 0.94
    return P


def _name_lines(job, name, size, r):
    """the bubble's name as one to three balanced lines that fit inside it (above its value), at the given size or
    down to 10 pt; (lines, size), or (None, size) when it does not fit."""
    if r < 30:
        return None, size
    ws = name.split()
    import itertools
    for n in range(1, min(3, len(ws)) + 1):          # fewest lines first, each tried from the given size down to 10
      z = size
      while z >= 10:
            lim = r * (1.6, 1.45, 1.25)[n - 1]
            if (n * U.pitch(job, z) + 0.5 * size) > r * 1.3:
                z -= 1
                continue
            best = None
            # every split of the words into n lines; keep the one whose widest line is narrowest
            for cut in itertools.combinations(range(1, len(ws)), n - 1):
                ix = (0,) + cut + (len(ws),)
                ls = [' '.join(ws[ix[k]:ix[k + 1]]) for k in range(n)]
                w = max(tw(job, l, z, True) for l in ls)
                if best is None or w < best[0]:
                    best = (w, ls)
            if best and best[0] <= lim:
                return best[1], z
            z -= 1
    return None, size


def _clear_dots(job, rect, pad=3):
    """take out the map dots under rect (x0, y0, x1, y1 in chart points), so a label outside a bubble reads clean."""
    E = float(C.EMU_PT)
    x0, y0, x1, y1 = rect
    for sh in list(job.slide.shapes):
        if not (sh.name or '').startswith('gen_fill_dot'):
            continue
        cx = (sh.left + sh.width / 2 - job.ox) / E
        cy = (sh.top + sh.height / 2 - job.oy) / E
        if x0 - pad <= cx <= x1 + pad and y0 - pad <= cy <= y1 + pad:
            sh._element.getparent().remove(sh._element)


def _value_bubbles(job, spec, W, H, red):
    """one number per region: bubble area in proportion to the value (largest r_max pt), the value bold inside, the
    region's name beside it in dark text, so the bubble stays small enough for the map to show. Bubbles are pushed
    apart until no two touch and no name lands on another bubble."""
    bs = spec['bubbles']
    vmax = max(b['value'] for b in bs) or 1
    top = 0.0
    if spec.get('heading'):            # the metric the bubbles show, bold, top left, like a legend
        tx(job, spec['heading'], 0, 8, 14, INK, True, align='l', key='head')
        top = 26.0
    call = spec.get('callout')
    keep = []
    if call:
        # a large grey disk in the bottom left corner of the box holding one big number and its words
        R = min(W, H) * 0.30
        ccx, ccy = 0.0, H
        pts = [(ccx + R * math.cos(math.radians(a)), ccy - R * math.sin(math.radians(a))) for a in range(0, 91, 3)]
        poly(job, [(0, H)] + pts, 'E3E3E3', key='corner')
        y = H - R * 0.80
        for t in call.get('head', []):
            tx(job, t, 10, y, 11, INK, True, align='l', key='corner')
            y += 14
        tx(job, call['big'], 10, y + 16, 30, red, True, align='l', key='cbig')
        bw_ = tw(job, call['big'], 30, True)
        for k, t in enumerate(call.get('lines', [])):
            tx(job, t, 16 + bw_, y + 6 + k * 13, 11, INK, k == 0, align='l', key='corner')
        keep.append((0, H - R, R * 1.05, H))
    rmax = spec.get('r_max', min(W * 0.09, H * 0.22))   # largest bubble about 18% of the width across, as liked
    rmin = spec.get('r_min', 16)
    f = spec.get('format', {'suffix': '%', 'decimals': 0})
    P = []
    for b in bs:
        r = max(rmin, rmax * (b['value'] / vmax) ** 0.5)    # area in proportion to the value
        P.append([b['x'] * W, b['y'] * H, r, b])
    _place_bubbles(P, W, H, top, 26, keep)
    inside = set()
    for cx, cy, r, b in P:
        circle(job, cx, cy, r, red, 'FFFFFF', 2.0, key='bub')
        v = '%s%s%s' % (f.get('prefix', ''), ('{:,.%df}' % f.get('decimals', 0)).format(b['value']), f.get('suffix', ''))
        vs = max(12, min(24, r * 0.42))
        ns = 12 if r < 50 else 13
        nl, ns = _name_lines(job, b['name'], ns, r)
        if nl:                                       # the name over the value, both inside, as the liked page
            inside.add(id(b))
            pz = U.pitch(job, ns)
            blk = len(nl) * pz + vs * 1.1
            ytop = cy - blk / 2
            lines(job, nl, cx, ytop, ns, 'FFFFFF', True, align='c', valign='top', key='bname')
            tx(job, v, cx, ytop + len(nl) * pz + vs * 0.55, vs, 'FFFFFF', True, align='c', key='bval')
        else:
            tx(job, v, cx, cy, vs if r > 30 else 12, 'FFFFFF', True, align='c', key='bval')
    for cx, cy, r, b in P:                           # names after all bubbles: beside, on the side with more room
        if id(b) in inside:
            continue
        nm = b['name']
        size = 12
        wd = tw(job, nm, size, True)
        hp = U.pitch(job, size) / 2
        def clear(r_):                                 # a label box clear of every bubble, the keep squares and the box
            x0_, y0_, x1_, y1_ = r_
            if x0_ < 2 or x1_ > W - 2 or y1_ > H - 2:
                return False
            for q in P:
                nx_, ny_ = min(max(q[0], x0_), x1_), min(max(q[1], y0_), y1_)
                if math.hypot(nx_ - q[0], ny_ - q[1]) < q[2] + 3:
                    return False
            return not any(x0_ < kx1 and kx0 < x1_ and y0_ < ky1 and ky0 < y1_ for kx0, ky0, kx1, ky1 in keep)
        right = clear((cx + r + 6, cy - hp, cx + r + 6 + wd, cy + hp))
        left_free = clear((cx - r - 6 - wd, cy - hp, cx - r - 6, cy + hp))
        if right:
            tx(job, nm, cx + r + 6, cy, size, INK, True, align='l', key='bname')
            rb = (cx + r + 6, cy - hp, cx + r + 6 + wd, cy + hp)
        elif left_free:
            tx(job, nm, cx - r - 6, cy, size, INK, True, align='r', key='bname')
            rb = (cx - r - 6 - wd, cy - hp, cx - r - 6, cy + hp)
        else:                                        # neither side is free: the name under the bubble
            tx(job, nm, cx, cy + r + 10, size, INK, True, align='c', key='bname')
            rb = (cx - wd / 2, cy + r + 10 - hp, cx + wd / 2, cy + r + 10 + hp)
        _clear_dots(job, rb, 4)                      # a name outside its bubble sits on clear paper, not on the dots
    cn = spec.get('note')
    if cn:
        lines(job, U.wrap(job, cn, W * 0.25, 11), 0, H - 4, 11, '404040', align='l', valign='bottom', key='note')


# ================================================================================================ archipelago maps
import like_f3_geo as G
from shapely.ops import unary_union as _union

_GEO = {}


def _geo(country, seed=3):
    k = (country, seed)
    if k not in _GEO:
        lg = G.land(country, seed)
        _GEO[k] = dict(land=lg, prov=G.provinces(lg) if country == 'Indonesia' else [lg])
    return _GEO[k]


def _arch(spec):
    c = spec.get('country', 'Indonesia')
    lo0, lo1, la0, la1 = spec.get('window', (94.8, 139.2, -11.0, 6.3))
    return c, (lo0, lo1, la0, la1)


def _neighbours(job, P, spec, clip, fill='C9C9C9'):
    for n in spec.get('neighbours', []):
        g = G.land(U.canon(n), 9, islets=False)
        G.fill(job, g, P, clip, fill, 'FFFFFF', 0.4, key='nb')


def _prov_lines(geo):
    return _union([p.boundary for p in geo['prov'] if not p.is_empty])


def _bands_map(job, P, geo, colors, clip):
    lg = geo['land']
    G.fill(job, lg, P, clip, colors[0], key='land')
    bands = G.spine_bands(lg, [0.75, 0.4, 0.15])
    for b, c in zip(bands, colors[1:]):
        G.fill(job, b, P, clip, c, key='relief', min_area=0.1)


def _network_map(job, P, geo, clip, seed=7, hole=None):
    """hole (x, y, w, h): a box at the bottom left of clip (the legend) that the lines stop short of, so no cable
    runs under the legend's words; the lines are drawn in the two clip boxes around it."""
    fibre, sea, radio = G.cable_network(geo['land'], geo['prov'], seed)
    clips = [clip]
    if hole:
        cx, cy, cw, ch = clip
        hx, hy, hw, hh = hole
        clips = [(cx, cy, hx + hw + 2 - cx, hy - 2 - cy), (hx + hw + 2, cy, cx + cw - hx - hw - 2, ch)]
    for cl in clips:
        G.lines(job, sea, P, cl, 'B0B0B0', 0.3, key='sea')
    G.fill(job, geo['land'], P, clip, 'C8C8C8', key='land')
    for cl in clips:
        G.outline(job, _prov_lines(geo), P, cl, 'FFFFFF', 0.45, key='prov')
        G.lines(job, fibre, P, cl, '2F7BF5', 0.75, key='fibre')
        G.lines(job, radio, P, cl, '0B3A8C', 1.1, key='radio')


def draw_route_map(job, spec):
    """panels [{header, body, mode bands|network, legend {title, swatches [hex], ends [low, high], ring?} or
    {title, lines [[label, hex], ...]}, marker {name, lon, lat}}]; country; neighbours; window [lon0, lon1, lat0, lat1].
    Two framed panels, each a blue heading, a boxed text and one archipelago map (relief bands or a cable network)
    with a dotted legend box tucked into the sea at the bottom left."""
    W, H = job.w_pt, job.h_pt
    c, (lo0, lo1, la0, la1) = _arch(spec)
    geo = _geo(c, spec.get('seed', 3))
    n = len(spec['panels'])
    gap = 12
    pw = (W - gap * (n - 1)) / n
    hh = max(len(U.wrap(job, p['header'], pw, 12)) for p in spec['panels']) * U.pitch(job, 12) + 4
    # one layout for both panels: text, then the map at its natural height, then the legend tucked into the sea
    bt = max(len(U.wrap(job, p['body'], pw - 12, 11.5)) for p in spec['panels']) * U.pitch(job, 11.5)
    ys = spec.get('ys', 1.4)
    Pz = U.proj((0, 0, pw - 2, 1000), lo0, lo1, la0, la1, ys=ys, valign='t')
    legend_h = 64
    # the legend sits under the map, never on it: the map takes the height left after the words and the legend
    mh = min(Pz.box[3], H - (hh + 8 + bt + 6) - 4 - legend_h - 6)
    fb = min(H, hh + 8 + bt + 6 + 4 + mh + legend_h + 6)
    for i, p in enumerate(spec['panels']):
        x0 = i * (pw + gap)
        para(job, p['header'], x0, 0, pw, 12, '2F7BF5', key='head')
        by = hh
        box(job, (x0, by, pw, fb - by), None, 'A6A6A6', 0.75, key='frame')
        para(job, p['body'], x0 + 6, by + 4, pw - 12, 11.5, '262626', key='body')
        my = by + 8 + bt
        clip = (x0 + 1, my, pw - 2, mh + 6)              # the map ends above the legend
        P = U.proj((x0 + 1, my + 4, pw - 2, mh), lo0, lo1, la0, la1, ys=ys, valign='t')
        _neighbours(job, P, spec, clip)
        if p.get('mode', 'bands') == 'bands':
            _bands_map(job, P, geo, p.get('colors', ['C5DCF0', '8DB9F5', '2F7BF5', '0A3B8F']), clip)
        else:
            lg_ = p['legend']
            lw_ = (4 + len(lg_['swatches']) * 26 + 40) if 'swatches' in lg_ else min(pw - 8, 214)
            _network_map(job, P, geo, clip)
        if p.get('marker'):
            mk = p['marker']
            mx, my_ = P(mk['lon'], mk['lat'])
            circle(job, mx, my_, 2.2, '8DB9F5', '1F3F66', 0.6, key='mark')
            # the marker's name on a small white plate, so it reads over any relief colour
            mw_ = tw(job, mk['name'], 9, True) + 6
            rrect(job, (mx - 4 - mw_ / 2, my_ - 7 - 6.5, mw_, 13), 'FFFFFF', None, key='plate')
            tx(job, mk['name'], mx - 4, my_ - 7, 9, '262626', True, align='c', key='mark')
        lg = p['legend']
        lx, ly = x0 + 4, fb - legend_h - 2
        if 'swatches' in lg:
            lw = 4 + len(lg['swatches']) * 26 + 40
        else:
            lw = min(pw - 8, 214)
        C.rect(job, (lx, ly, lw, legend_h - 2), 'FFFFFF', 'leg', kind='fill')
        box(job, (lx, ly, lw, legend_h - 2), None, 'BFBFBF', 0.5, key='leg', dash='dot')
        tx(job, lg['title'], lx + lw / 2, ly + 10, 10, '404040', align='c', key='leg')
        polyline(job, [(lx + 4, ly + 19), (lx + lw - 4, ly + 19)], 'BFBFBF', 0.5, 'dot', key='leg')
        if 'swatches' in lg:
            for k, col in enumerate(lg['swatches']):
                C.rect(job, (lx + 14 + k * 26, ly + 26, 15, 15), col, 'leg', kind='fill')
                if k == 1 and lg.get('ring'):
                    box(job, (lx + 14 + k * 26, ly + 26, 15, 15), None, lg['ring'], 0.75, key='leg')
            e0, e1 = lg['ends']
            tx(job, e0, lx + 2, ly + 52, 8.5, '404040', key='leg')
            tx(job, e1, lx + lw - 2, ly + 52, 8.5, '404040', align='r', key='leg')
        else:
            for k, (lab, col) in enumerate(lg['lines']):
                cx_ = lx + 12 + (k % 2) * (lw / 2)
                cy_ = ly + 31 + (k // 2) * 17
                polyline(job, [(cx_, cy_), (cx_ + 26, cy_)], col, 1.4, key='leg')
                tx(job, lab, cx_ + 36, cy_, 8.5, '404040', key='leg')


# ================================================================================================ bars_and_map (like 31)
def _chev(job, cx, cy, col='2F7BF5'):
    circle(job, cx, cy, 10, col, key='chev')
    polyline(job, [(cx - 2.5, cy - 6), (cx + 3.5, cy), (cx - 2.5, cy + 6)], 'FFFFFF', 1.1, key='chev')


def draw_bars_and_map(job, spec):
    """bars [{header, unit, items [[name, value]]}] (one ranked bar column each); map {country, neighbours, title1,
    legend1 [[label, hex]], regions [bin index per province cell, None = grey], title2, legend2_title,
    legend2 [[label, hex]], grey (share of districts left grey), districts (count), seed}. Ranked bar columns split by
    rules and chevrons, then a province map and a speckled district map of the same archipelago."""
    W, H = job.w_pt, job.h_pt
    bars = spec['bars']
    mw = spec.get('map_w', W * 0.36)                   # the maps take about a third of the box, not thumbnails
    bw_ = (W - mw - 12 * len(bars)) / len(bars)
    blue = spec.get('color', '2F7BF5')
    for i, b in enumerate(bars):
        x0 = i * (bw_ + 12)
        para(job, b['header'], x0, 0, bw_, 11, blue, key='head')
        tx(job, b['unit'], x0, 40, 8, '262626', key='unit')
        its = b['items']
        f = b.get('format', {'decimals': 1})
        nw = max(tw(job, n, 8) for n, v in its)
        ax = x0 + nw + 6 + (12 if i > 0 and spec.get('chevrons', True) else 0)   # the chevron's room stays clear
        vmax = max(v for n, v in its)
        vw = max(tw(job, _fmt(v, f), 8) for n, v in its) + 4
        span = x0 + bw_ - ax - vw - 2
        top = 54
        p_ = min((H - top) / len(its), 30.0)           # few rows keep a bar pitch; they do not spread over the box
        bh = min(p_ * 0.58, 21.6)                       # bars 58% of the row, as the liked page
        polyline(job, [(ax, top), (ax, H)], 'BFBFBF', 0.6, key='axis')
        for k, (n, v) in enumerate(its):
            cy = top + p_ * (k + 0.5)
            L = span * v / vmax
            C.rect(job, (ax, cy - bh / 2, L, bh), blue, 'bar')
            tx(job, n, ax - 4, cy, 8, '262626', align='r', key='name')
            tx(job, _fmt(v, f), ax + L + 4, cy, 8, '262626', True, key='val')
        sx = x0 + bw_ + 6
        polyline(job, [(sx, 22), (sx, H)], 'BFBFBF', 0.75, key='sep')
        if spec.get('chevrons', True):
            _chev(job, sx, top + min(H - top, p_ * len(its)) * 0.5, blue)   # level with the middle of the bars
    m = spec['map']
    mx = W - mw + 6 + (12 if spec.get('chevrons', True) else 0)   # clear of the last chevron
    c, (lo0, lo1, la0, la1) = _arch(m)
    geo = _geo(c, m.get('seed', 3))
    para(job, m.get('header', ''), mx, 0, W - mx - 24, 11, blue, key='head')
    tx(job, m['title1'], mx, 40, 8, '595959', key='unit')
    clip1 = (mx + 40, 48, W - mx - 40, 128)
    P1 = U.proj(clip1, lo0, lo1, la0, la1, align='r', ys=1.12, valign='t')
    _neighbours(job, P1, m, clip1, fill='FFFFFF')
    regs = m.get('regions', [])
    l1 = m['legend1']
    C.CS.declare([c_ for _, c_ in l1], 'ordinal')     # the bins are levels, lowest first
    for k, cell in enumerate(geo['prov']):
        b = regs[k % len(regs)] if regs else None
        G.fill(job, cell, P1, clip1, '9A9A9A' if b is None else l1[b][1], key='prov', min_area=0.05)
    G.outline(job, _prov_lines(geo), P1, clip1, 'FFFFFF', 0.4, key='prov')
    ly0 = P1.box[1] + P1.box[3] * 0.48
    for k, (lab, col) in enumerate(l1):
        y = ly0 + 13 * k
        C.rect(job, (mx - 6, y - 4, 15, 8), col, 'leg', kind='fill')
        tx(job, lab, mx + 12, y, 6, '595959', key='leg')
    t2 = max(P1.box[1] + P1.box[3], ly0 + 14 * len(l1)) + 10
    tx(job, m['title2'], mx, t2, 8, '595959', key='unit')
    lines(job, U.wrap(job, m.get('legend2_title', ''), 56, 6.5), mx - 6, t2 + 12, 6.5, blue, key='leg')
    l2 = m['legend2']
    C.CS.declare([c_ for _, c_ in l2], 'diverging')   # link score: one side, the middle, the other side
    for k, (lab, col) in enumerate(l2):
        y = t2 + 40 + 16 * k
        C.rect(job, (mx - 6, y - 6, 16, 12), col, 'leg', kind='fill')
        tx(job, lab, mx + 14, y, 6, '262626', key='leg')
    lg2w = max(tw(job, lab, 6, False) for lab, _ in l2) + 26   # the district map starts after its legend
    clip2 = (mx + lg2w, t2 + 10, W - mx - lg2w, H - t2 - 10)
    P2 = U.proj(clip2, lo0, lo1, la0, la1, align='r', ys=1.12, valign='c')
    G.fill(job, geo['land'], P2, clip2, 'A6A6A6', key='land')
    # district cells, coloured by a smooth west to east field with noise; some left grey (no schools)
    g = U.rng(m.get('seed', 3) + 40)
    cells = G.districts(geo['land'], m.get('districts', 520), m.get('seed', 3) + 41,
                        lambda lon, lat: 1.0 if lon < 116 else 0.7)
    groups = {}
    grey = m.get('grey', 0.28)
    nb = len(l2)
    for cell, (lon, lat) in cells:
        if g.random() < grey:
            continue
        t = (lon - lo0) / (lo1 - lo0)
        base = t * (nb - 1) - (1.8 if (lat < -6 and lon < 115) else 0) + 0.3
        k = max(0, min(nb - 1, int(round(base + g.gauss(0, 1.5)))))
        groups.setdefault(k, []).append(cell)
    for k in sorted(groups):
        G.fill(job, _union(groups[k]), P2, clip2, l2[nb - 1 - k][1], key='dist', min_area=0.03)
