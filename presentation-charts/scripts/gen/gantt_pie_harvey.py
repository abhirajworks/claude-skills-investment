"""gantt_pie_harvey.py - Generate builder for the gantt, pie and harvey_ball_table types (family gantt_pie_harvey).

build(prs, job) draws one chart from its record (gantt_pie_harvey_data.user_record: job.chart['user'] when a user gave
one, else the gallery's user data). The record holds data and format options only. Every position is computed here
from the box size and the default rules in gantt_pie_harvey_data (measured once on the gallery, listed there):

pie   centre and radius from PIE_LAYOUT / DONUT_LAYOUT (variant default), slices clockwise from 12 o'clock by share,
      explode pushes a slice out along its bisector, each slice a custGeom path plus a white separator pen (none for a
      single 360 degree slice). Labels per B1: inside the slice if the block fits (anchor 2/3 r on the bisector, then
      other radii, then with long names wrapped), else outside next to the rim (black), else outside with a leader
      line, else suppressed with a warning. Slices under MIN_LABEL_DEG get no label. Donut total in the hole.
gantt a table: its frame is the user's plot_area (else layout.py's prediction), header height 10% of the box, label columns sized to their text (capped at 40% each and
      60% together, text wrapped beyond that), equal rows (taller where a cell needs more lines), time area [0, T].
      Header tiers with abbreviation / every-Nth thinning when the texts do not fit, left cells (pad, bullets, merged
      cells), fills, bands, shaded periods, time lines, bars (rect | line_arrow | home_plate, inset 0.5 pt, clipped to
      the range), milestones (diamond), bar labels (inside if they fit, else beside, else suppressed), milestone labels
      (left by default, kept inside the table), extra rules and the table borders.
harvey_ball_table  drawn table (gradient cells, 1 pt borders) with the 205 row pitch and fonts, Harvey balls (oval +
      pie path) and check marks; long headers and labels wrap and the row grows.
"""
import os, sys, math
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import common as C
import layout as LY
import gantt_pie_harvey_data as D
from lxml import etree

FAMILY = 'gantt_pie_harvey'
TYPES = {'gantt', 'pie', 'harvey_ball_table'}
BLACK = dict(color='000000', width_pt=1.0)


def build(prs, job):
    rec = D.user_record(job)
    t = rec['type']
    if t == 'pie':
        return draw_pie(job, rec)
    if t == 'gantt':
        return draw_gantt(job, rec)
    return draw_harvey(job, rec)


# ================================================================================================ text helpers
def _k(st):
    return D.GK.get(st.face, 0.35)


def _bsize(lines, st):
    return (max(C.text_width(l, st) for l in lines) if lines else 0.0), len(lines) * C.line_pitch(st)


def _block(job, lines, x, cy, st, align='c', key='lab'):
    """lines vertically centred on cy. align c: x = centre of the cell (each line centred, the reference tool + size/6);
    l: x = cell-side pen start (+ size/6 added by the caller); r: x = right end of the advances."""
    lines = [l for l in (lines or []) if l is not None and l != '']
    if not lines:
        return
    p = C.line_pitch(st)
    b0 = cy + _k(st) * st.size - (len(lines) - 1) * p / 2
    for i, l in enumerate(lines):
        if align == 'c':
            C.text(job, l, x + st.size / 6.0, b0 + i * p, st, align='c', valign='baseline', key=key)
        elif align == 'r':
            C.text(job, l, x, b0 + i * p, st, align='r', valign='baseline', key=key)
        else:
            C.text(job, l, x, b0 + i * p, st, align='l', valign='baseline', key=key)


def _wrap_lines(lines, st, width):
    out = []
    for l in lines:
        if C.text_width(l, st) > width and ' ' in l.strip():
            out += C.wrap(l, st, width)
        else:
            out.append(l)
    return out


def _overlap(a, b, pad=1.0):
    return not (a[2] + pad <= b[0] or b[2] + pad <= a[0] or a[3] + pad <= b[1] or b[3] + pad <= a[1])


# ================================================================================================ pie
def _arc(cx, cy, r, a0, a1):
    """cubic Bezier points (excluding the start point) of the arc a0 -> a1 (degrees, screen; clockwise when a1 > a0),
    split into 90 degree pieces from the start angle plus the remainder (as GDI+)."""
    out = []
    sg = 1.0 if a1 >= a0 else -1.0
    cuts = [a0]
    while sg * (a1 - cuts[-1]) > 90.0 + 1e-6:
        cuts.append(cuts[-1] + sg * 90.0)
    cuts.append(a1)
    for i in range(len(cuts) - 1):
        s, e = math.radians(cuts[i]), math.radians(cuts[i + 1])
        k = 4.0 / 3.0 * math.tan((e - s) / 4.0) * r
        p0 = (cx + r * math.cos(s), cy + r * math.sin(s)); p3 = (cx + r * math.cos(e), cy + r * math.sin(e))
        out += [(p0[0] - k * math.sin(s), p0[1] + k * math.cos(s)), (p3[0] + k * math.sin(e), p3[1] - k * math.cos(e)), p3]
    return out


def _pt(cx, cy, r, a):
    return (cx + r * math.cos(math.radians(a)), cy + r * math.sin(math.radians(a)))


def _slice_path(cx, cy, r, rin, a0, a1):
    if rin <= 0:
        arc = _arc(cx, cy, r, a0, a1)
        pts = [(cx, cy), _pt(cx, cy, r, a0)] + arc
        ty = [0, 1] + [3] * len(arc)
    else:
        ao = _arc(cx, cy, r, a0, a1)
        ai = _arc(cx, cy, rin, a1, a0)
        pts = [_pt(cx, cy, r, a0)] + ao + [_pt(cx, cy, rin, a1)] + ai
        ty = [0] + [3] * len(ao) + [1] + [3] * len(ai)
    return dict(pts=[list(p) for p in pts], types=ty, closed=True)


def _in_wedge(p, ox, oy, r, rin, a0, a1, m=1.5):
    d = math.hypot(p[0] - ox, p[1] - oy)
    if d > r - m or d < rin + m:
        return False
    if a1 - a0 >= 359.9:
        return True
    if d < 1e-6:
        return False
    a = math.degrees(math.atan2(p[1] - oy, p[0] - ox))
    rel = (a - a0) % 360.0
    dm = math.degrees(m / d)
    return dm <= rel <= (a1 - a0) - dm


def _fits_wedge(bx, by, w, h, geo, r, rin):
    ox, oy, a0, a1 = geo
    x0, y0, x1, y1 = bx - w / 2, by - h / 2, bx + w / 2, by + h / 2
    pts = [(x0, y0), (x1, y0), (x0, y1), (x1, y1), ((x0 + x1) / 2, y0), ((x0 + x1) / 2, y1), (x0, by), (x1, by)]
    return all(_in_wedge(p, ox, oy, r, rin, a0, a1) for p in pts)


def _mostly_in(bx, by, w, h, geo, r, rin):
    """the reference tool's default spot is kept when the block centre is in the slice, at least 6 of 8 block points are in the
    slice and no corner leaves the pie disc (gallery 127, 201, 210: labels touch or cross a slice edge)."""
    ox, oy, a0, a1 = geo
    x0, y0, x1, y1 = bx - w / 2, by - h / 2, bx + w / 2, by + h / 2
    pts = [(x0, y0), (x1, y0), (x0, y1), (x1, y1), ((x0 + x1) / 2, y0), ((x0 + x1) / 2, y1), (x0, by), (x1, by)]
    if not _in_wedge((bx, by), ox, oy, r, rin, a0, a1, m=0.0):
        return False
    if any(math.hypot(p[0] - ox, p[1] - oy) > r - 1.0 for p in pts[:4]):
        return False
    if rin and any(math.hypot(p[0] - ox, p[1] - oy) < rin + 1.0 for p in pts):
        return False
    return sum(_in_wedge(p, ox, oy, r, rin, a0, a1, m=0.0) for p in pts) >= 6


def _clamp_in_wedge(bx, y0, y1, w, ox, oy, a0, a1, mid):
    """Keep a block (rows y0..y1, width w, centre bx) between the two slice edges when the slice points up or down;
    centred between the edges when the block is wider than the room (gallery 194 Oppo)."""
    if abs(math.sin(math.radians(mid))) < 0.7:
        return bx
    def x_at(a, y):
        return ox + (y - oy) * math.cos(math.radians(a)) / math.sin(math.radians(a))
    for a in (a0, a1):
        sn = math.sin(math.radians(a))
        if abs(sn) < 1e-6 or (y0 - oy) / sn < 0:
            return bx
    # the reference tool measures the left edge at the top row and the right edge at the bottom row (gallery 194 Oppo), then
    # centres the block between them. Rows are flipped for a slice that points up.
    ya, yb = (y0, y1) if math.sin(math.radians(mid)) > 0 else (y1, y0)
    xs_a = sorted(x_at(a, ya) for a in (a0, a1))
    xs_b = sorted(x_at(a, yb) for a in (a0, a1))
    return (max(xs_a[0], xs_b[0]) + xs_b[1]) / 2.0


def draw_pie(job, rec):
    W, H = job.w_pt, job.h_pt
    donut = rec.get('variant') == 'donut'
    lay = dict(D.DONUT_LAYOUT if donut else D.PIE_LAYOUT)
    cx, cy = lay['cx'] * W, lay['cy'] * H
    r = min(lay['r'] * H / 2.0, 0.45 * W)
    rin = lay.get('r_in', 0.0) * r if donut else 0.0
    ex_max = max(s['explode'] for s in rec['slices'])
    if ex_max:
        r = min(r, (min(cx, W - cx, cy, H - cy)) / (1 + ex_max))     # an exploded slice stays inside the box
    sep_w = C.separator_width(H) if not donut else 0.75
    base = job.font()
    slices = rec['slices']
    a = rec.get('start_deg', -90.0)
    geo = []
    for s in slices:
        sw = 360.0 * s['share']
        mid = a + sw / 2
        ex = s['explode'] * r
        ox, oy = cx + ex * math.cos(math.radians(mid)), cy + ex * math.sin(math.radians(mid))
        geo.append((s, a, a + sw, mid, ox, oy))
        a += sw
    full = [g for g in geo if g[2] - g[1] >= 359.99]
    for k, (s, a0, a1, mid, ox, oy) in enumerate(geo):
        if a1 - a0 <= 1e-9:                       # a zero-value slice: an empty wedge, as the reference tool draws it
            C.path(job, [dict(pts=[[ox, oy], list(_pt(ox, oy, r, a0))], types=[0, 1], closed=True)], s['color'],
                   key='slice%d' % k, kind='seg')
            continue
        if a1 - a0 >= 359.99:
            if rin > 0:
                C.path(job, [_slice_path(ox, oy, r, rin, a0, a0 + 359.999)], s['color'], key='slice%d' % k, kind='seg')
            else:
                C.oval(job, (ox - r, oy - r, 2 * r, 2 * r), s['color'], key='slice%d' % k, kind='seg')
            continue
        C.path(job, [_slice_path(ox, oy, r, rin, a0, a1)], s['color'], key='slice%d' % k, kind='seg')
    if not full:                                   # one slice of 360 degrees: no radial separator edges (F5)
        for k, (s, a0, a1, mid, ox, oy) in enumerate(geo):
            if a1 - a0 <= 1e-9:
                continue
            C.path(job, [_slice_path(ox, oy, r, rin, a0, a1)], None, pen=dict(color='FFFFFF', width_pt=sep_w),
                   key='sep%d' % k, kind='line')
    # ---- labels (B1 for pie)
    placed = []
    content, join, fmts = rec['label_content'], rec['label_join'], rec.get('formats') or {}
    if rec.get('total'):
        st = D.ts(rec.get('total_style'), base)
        lines = rec['total'] if isinstance(rec['total'], list) else str(rec['total']).split('\n')
        hole = 2 * (rin if rin else 0.0) * 0.9
        if rin and hole > 0:
            lines = _wrap_lines(lines, st, hole)
            w, h = _bsize(lines, st)
            if w <= hole + 0.5 and h <= hole:
                tx, ty = cx + D.DONUT_TOTAL_DX, cy + D.DONUT_TOTAL_DY       # the reference tool's hole text sits 2.1 pt right and 1.5 pt up (gallery 210)
                _block(job, lines, tx, ty, st, 'c', key='total')
                placed.append((tx - w / 2, ty - h / 2, tx + w / 2, ty + h / 2))
            else:
                D.warn(rec, 'pie: the total does not fit in the donut hole and was not drawn')
        else:
            D.warn(rec, 'pie: a total is drawn only in a donut hole; it was not drawn')
    # Pass 1: every label at the reference tool's own spot (pie: 2/3 r on the bisector, donut: ring middle), pushed outward along
    # the bisector when it hits a label already placed (gallery 194 Oppo, 201 Windows XP). A pie places left to right
    # (the later label yields, as 194 and 201 both show); a donut places the big slices first.
    # Pass 2: a label that has no clear spot inside goes outside next to the rim, then with a leader line; when
    # nothing is clear it is left out with a warning (B1). Labels and leader lines are checked against all others.
    plans = {}
    for k, (s, a0, a1, mid, ox, oy) in enumerate(geo):
        sw = a1 - a0
        if s.get('label') is False or (s.get('label') is None and rec.get('auto_labels') is False):
            continue
        if sw < D.MIN_LABEL_DEG:
            if sw > 0:
                D.warn(rec, 'pie: slice %r (%.1f%%) is too narrow for a label; label left out' % (s.get('name'), s['share'] * 100))
            continue
        if isinstance(s.get('label'), list):
            lines = s['label']
        elif isinstance(s.get('label'), str):
            lines = s['label'].split('\n')
        else:
            lines = D.compose(content, dict(name=s.get('name'), value=s.get('value'), share=s['share']), fmts, join)
        lines = [l for l in lines if l]
        if lines:
            plans[k] = dict(lines=lines, st_in=D.ts(s.get('label_style'), base.but(color=C.text_color(s['color']))))
    radii = ([(r + rin) / 2.0, 0.55 * r + 0.45 * rin, 0.4 * r + 0.6 * rin] if rin else [D.PIE_LABEL_K * r])
    for k, pl in plans.items():
        s, a0, a1, mid, ox, oy = geo[k]
        pl['wh'] = _bsize(pl['lines'], pl['st_in'])
        pl['spot'] = _pt(ox, oy, radii[0], mid) if a1 - a0 < 359.99 or rin else (ox, oy)   # a whole pie: label at the centre
    if rin:
        order = sorted(plans, key=lambda k: -(geo[k][2] - geo[k][1]))
    else:
        order = sorted(plans, key=lambda k: (plans[k]['spot'][0], k))
    leaders = []
    todo = []
    for k in order:
        s, a0, a1, mid, ox, oy = geo[k]
        pl = plans[k]
        lines, st_in, (w, h), (bx, by) = pl['lines'], pl['st_in'], pl['wh'], pl['spot']
        box = (bx - w / 2, by - h / 2, bx + w / 2, by + h / 2)
        in_box = box[0] >= 0 and box[2] <= W and box[1] >= 0 and box[3] <= H
        g4 = (ox, oy, a0, a1)
        if not rin:
            # a label far wider than its slice (the chord of the wedge at the label's radius) would print over the
            # neighbours: it goes outside (the reference tool overprints up to 1.5 x: gallery 194 Oppo, 201 Mac)
            sw_ = min(a1 - a0, 179.0)
            fit_max = D.PIE_FIT_CROWDED if (len(plans) >= D.PIE_CROWDED_N and sw_ < D.PIE_NARROW_DEG) else D.PIE_FIT_MAX
            if sw_ < 179.0 and w > fit_max * 2.0 * radii[0] * math.tan(math.radians(sw_ / 2.0)):
                todo.append(k)
                continue
            # the reference tool keeps a pie label at its 2/3 r spot even when the text crosses a slice edge (gallery 127, 194,
            # 201) and moves it only when it would hit another label: outward along the bisector until it is clear,
            # then centred between the two slice edges.
            chord0 = 2.0 * radii[0] * math.tan(math.radians(min(sw_, 179.0) / 2.0))
            too_wide = sw_ >= D.PIE_WRAP_MIN_DEG and w > D.PIE_WIDE_RATIO * chord0
            if in_box and sw_ >= D.PIE_WRAP_MIN_DEG and (too_wide or not _mostly_in(bx, by, w, h, g4, r, rin)):
                # a long name straddles the slice edges: break it into more lines and/or move it in along the bisector
                # until it sits inside the slice (new data; no gallery pie needs it)
                done_ = False
                for fac in ((1.0, 0.85, 0.7, 0.55) if not too_wide else (-0.95, -0.8, -0.65, -0.5)):
                    ls2 = lines if fac == 1.0 else _wrap_lines(lines, st_in, w * fac if fac > 0 else -fac * chord0)
                    if fac < 1.0 and ls2 == lines:
                        continue
                    w2, h2 = _bsize(ls2, st_in)
                    for stp in range(0, 300):
                        d = radii[0] - 0.5 * stp
                        if d < 0:
                            break
                        bx2, by2 = _pt(ox, oy, d, mid)
                        box2 = (bx2 - w2 / 2, by2 - h2 / 2, bx2 + w2 / 2, by2 + h2 / 2)
                        if _mostly_in(bx2, by2, w2, h2, g4, r, rin) and not any(_overlap(box2, b, 0.0) for b in placed):
                            lines, w, h, bx, by, box, done_ = ls2, w2, h2, bx2, by2, box2, True
                            break
                    if done_:
                        break
            if in_box and not any(_overlap(box, b, 0.0) for b in placed):
                def _leaves(b_):                         # a corner of the block outside the pie disc
                    return max(math.hypot(px - ox, py - oy) for px, py in
                               [(b_[0], b_[1]), (b_[2], b_[1]), (b_[0], b_[3]), (b_[2], b_[3])]) > r + 1.0
                if _leaves(box) and sw_ >= 30.0:         # a long name on a big slice: move it in towards the centre until it is inside
                    for stp in range(1, 400):
                        d = radii[0] - 0.5 * stp
                        if d < 0:
                            break
                        bx2, by2 = _pt(ox, oy, d, mid)
                        bb = (bx2 - w / 2, by2 - h / 2, bx2 + w / 2, by2 + h / 2)
                        if not _leaves(bb) and not any(_overlap(bb, b, 0.0) for b in placed):
                            bx, by, box = bx2, by2, bb
                            break
                    else:
                        pass
                if not _leaves(box) or sw_ < 30.0:
                    _block(job, lines, bx, by, st_in, 'c', key='slice')
                    placed.append(box)
                    continue
                todo.append(k)
                continue
            moved = False
            for stp in range(1, 240):
                d = radii[0] + 0.5 * stp
                bx2, by2 = _pt(ox, oy, d, mid)
                bb = (bx2 - w / 2, by2 - h / 2, bx2 + w / 2, by2 + h / 2)
                if bb[0] < 0 or bb[2] > W or bb[1] < 0 or bb[3] > H:
                    break
                if max(math.hypot(px - ox, py - oy) for px, py in
                       [(bb[0], bb[1]), (bb[2], bb[1]), (bb[0], bb[3]), (bb[2], bb[3])]) > r + 1.0:
                    break                                   # the block would leave the pie: put it outside instead
                if any(_overlap(bb, b, D.PUSH_GAP) for b in placed):
                    continue
                bx2 = _clamp_in_wedge(bx2, bb[1], bb[3], w, ox, oy, a0, a1, mid)
                bb = (bx2 - w / 2, bb[1], bx2 + w / 2, bb[3])
                _block(job, lines, bx2, by2, st_in, 'c', key='slice')
                placed.append(bb)
                moved = True
                break
            if not moved:
                todo.append(k)
            continue
        if _mostly_in(bx, by, w, h, g4, r, rin) and not any(_overlap(box, b) for b in placed):
            _block(job, lines, bx, by, st_in, 'c', key='slice')     # the reference tool's own spot (labels may touch an edge)
            placed.append(box)
            continue
        ok = False
        wl = _wrap_lines(lines, st_in, 0.55 * r)
        for ls in ([lines] + ([wl] if wl != lines else [])):
            w, h = _bsize(ls, st_in)
            for d in radii:
                bx, by = _pt(ox, oy, d, mid)
                box = (bx - w / 2, by - h / 2, bx + w / 2, by + h / 2)
                if _fits_wedge(bx, by, w, h, g4, r, rin) and not any(_overlap(box, b) for b in placed):
                    _block(job, ls, bx, by, st_in, 'c', key='slice')
                    placed.append(box)
                    ok = True
                    break
            if ok:
                break
        if not ok:
            todo.append(k)
    items = []
    for k in sorted(todo):
        s, a0, a1, mid, ox, oy = geo[k]
        items.append(dict(k=k, name=s.get('name'), share=s['share'], lines=plans[k]['lines'],
                          st=D.ts(s.get('label_style'), base), ox=ox, oy=oy, mid=mid))
    if items and len(items) <= D.PIE_RIM_MAX:       # one or two outside labels: next to the rim on the bisector, as the reference tool does (gallery 210 Ethiopia)
        trial, rims = list(placed), []
        for it in items:
            rm = _place_rim(it, (cx, cy, r), (W, H), trial)
            if rm is None:
                break
            trial.append(rm[0])
            rims.append((it, rm))
        if len(rims) == len(items):                  # all of them fit there: draw them; else the columns place all of them together
            for it, (box, ls, bx, by) in rims:
                _block(job, ls, bx, by, it['st'], 'c', key='slice')
                placed.append(box)
            items = []
    if items:
        for it in _plan_columns(job, items, (cx, cy, r), (W, H), placed, leaders):
            D.warn(rec, 'pie: no room for the label of slice %r; label left out' % it['name'])


def _seg_hits(p, q, box, pad=0.5):
    n = max(2, int(math.hypot(q[0] - p[0], q[1] - p[1]) / 1.0))
    for i in range(min(n, 3), n + 1):                 # the first 3 pt at the rim may touch the block beside it
        x, y = p[0] + (q[0] - p[0]) * i / n, p[1] + (q[1] - p[1]) * i / n
        if box[0] - pad <= x <= box[2] + pad and box[1] - pad <= y <= box[3] + pad:
            return True
    return False


def _segs_cross(p, q, a, b):
    def o(u, v, w):
        return (v[0] - u[0]) * (w[1] - u[1]) - (v[1] - u[1]) * (w[0] - u[0])
    return o(p, q, a) * o(p, q, b) < 0 and o(a, b, p) * o(a, b, q) < 0


def _place_rim(it, circ, WH, placed):
    """a label outside the rim, black text, centred on the bisector, no leader (gallery 210 Ethiopia).
    Returns (box, lines, x, y) when it fits there (clear of `placed`), else None."""
    cx, cy, r = circ
    W, H = WH
    ls = _wrap_lines(it['lines'], it['st'], 0.7 * r)
    w, h = _bsize(ls, it['st'])
    ca, sa = math.cos(math.radians(it['mid'])), math.sin(math.radians(it['mid']))
    ax_, ay_ = _pt(it['ox'], it['oy'], r + 2.0, it['mid'])
    if abs(ca) >= 0.25:                      # side label: block beside the point
        bx = ax_ + (w / 2 if ca > 0 else -w / 2)
        by = ay_ + (sa * h / 2 if abs(sa) > 0.7 else 0.0)
    else:                                    # top or bottom label
        bx = ax_
        by = ay_ + (h / 2 if sa > 0 else -h / 2)
    box = (bx - w / 2, by - h / 2, bx + w / 2, by + h / 2)
    if not (box[0] >= 0 and box[2] <= W and box[1] >= 0 and box[3] <= H):
        return None
    if any(math.hypot(px - cx, py - cy) < r - 0.5 for px, py in
           [(box[0], box[1]), (box[2], box[1]), (box[0], box[3]), (box[2], box[3])]):
        return None                          # a corner inside the pie disc (0.5 pt tolerance: gallery 210 Ethiopia)
    if any(_overlap(box, b) for b in placed):
        return None
    return box, ls, bx, by


def _seg_circle(p, q, cx, cy, r, skip=2.0):
    """True when the segment p-q enters the disc (centre cx, cy, radius r - 0.5), ignoring its first `skip` pt at the rim."""
    L = math.hypot(q[0] - p[0], q[1] - p[1])
    n = max(2, int(L / 1.0))
    for i in range(1, n + 1):
        x, y = p[0] + (q[0] - p[0]) * i / n, p[1] + (q[1] - p[1]) * i / n
        if i / n * L > skip and math.hypot(x - cx, y - cy) < r - 0.5:
            return True
    return False


def _isotonic(z):
    """least-squares non-decreasing fit of z (pool adjacent violators)."""
    blocks = []
    for v in z:
        blocks.append([v, 1])
        while len(blocks) > 1 and blocks[-2][0] / blocks[-2][1] > blocks[-1][0] / blocks[-1][1]:
            b = blocks.pop()
            blocks[-1][0] += b[0]
            blocks[-1][1] += b[1]
    out = []
    for sm, n in blocks:
        out += [sm / n] * n
    return out


def _spread(its, lo, hi, gap):
    """vertical centres of labels (sorted top to bottom) that stay close to their ideal y without overlapping: the pool
    adjacent violators fit of the ideals, then pushed inside [lo, hi]. Returns None when the labels need more room."""
    n = len(its)
    c = [0.0]
    for i in range(1, n):
        c.append(c[-1] + (its[i - 1]['h'] + its[i]['h']) / 2.0 + gap)
    q = _isotonic([its[i]['ideal'] - c[i] for i in range(n)])
    p = [q[i] + c[i] for i in range(n)]
    p[0] = max(p[0], lo + its[0]['h'] / 2.0)
    for i in range(1, n):
        p[i] = max(p[i], p[i - 1] + (its[i - 1]['h'] + its[i]['h']) / 2.0 + gap)
    p[-1] = min(p[-1], hi - its[-1]['h'] / 2.0)
    for i in range(n - 2, -1, -1):
        p[i] = min(p[i], p[i + 1] - (its[i]['h'] + its[i + 1]['h']) / 2.0 - gap)
    if p[0] - its[0]['h'] / 2.0 < lo - 0.01:
        return None
    return p


def _arc_leader(it, circ, R, sgn, T):
    """leader of a label whose level is far from its slice (a crowd of small slices): from the rim straight out to the circle of
    radius R round the pie, along that circle to the level of the label, then to the label. Never enters the disc."""
    cx, cy, r = circ
    th = it['mid']
    pts = [it['rim'], _pt(cx, cy, R, th)]
    s_ = max(-1.0, min(1.0, (it['yc'] - cy) / R))
    psi = math.degrees(math.asin(s_))
    if sgn < 0:
        psi = 180.0 - psi
    d = (psi - th + 180.0) % 360.0 - 180.0
    if sgn * (math.cos(math.radians(th + d)) - math.cos(math.radians(th))) < 0:     # never run back towards the other side
        d = 0.0
    n = max(1, int(abs(d) / 5.0))
    for k in range(1, n + 1):
        pts.append(_pt(cx, cy, R, th + d * k / n))
    pts.append(T)
    return pts


def _plan_try(items, circ, WH, placed, leaders, compact, shift=0):
    """The labels that do not fit inside, placed together (one global pass, B1): two columns hugging the pie, one left, one
    right; labels in the order of their slices, as near their slice as the room allows. A label that is not right beside its
    slice gets a leader from the slice rim: straight or with an elbow, or (a crowd of small slices) round the pie on its own
    circle. A leader never enters the pie disc and never crosses another leader or a label; a label never overlaps another one.
    When a side has no room the labels of the smallest slices are left out. Pure: draws nothing; returns (plan, dropped, routed).
    compact: every label on one line. shift: this many labels nearest 12 / 6 o'clock go from the fuller side to the other one."""
    cx, cy, r = circ
    W, H = WH
    M, GAP = 2.0, 2.0
    placed, leaders = list(placed), list(leaders)
    plan, nrouted = [], 0
    items = [dict(it) for it in items]
    for it in items:
        lines = [' '.join(l.strip() for l in it['lines'] if l.strip())] if compact else it['lines']
        it['ls'] = _wrap_lines(lines, it['st'], 0.7 * r)
        it['w'], it['h'] = _bsize(it['ls'], it['st'])
        it['ca'], it['sa'] = math.cos(math.radians(it['mid'])), math.sin(math.radians(it['mid']))
        it['rim'] = _pt(it['ox'], it['oy'], r, it['mid'])
        it['ideal'] = it['rim'][1] + (it['sa'] * it['h'] / 2.0 if abs(it['sa']) > 0.7 else 0.0)
    left = [it for it in items if it['ca'] < 0]
    right = [it for it in items if it['ca'] >= 0]
    room = H - 2 * M

    def need(side):
        return sum(it['h'] for it in side) + GAP * max(0, len(side) - 1)
    for _ in range(shift):
        a, b = (left, right) if need(left) >= need(right) else (right, left)
        if len(a) > 1:
            t = min(a, key=lambda t: abs(t['ca']))
            a.remove(t)
            b.append(t)
    for a, b in ((right, left), (left, right)):          # an overfull side gives the labels nearest 12 / 6 o'clock to the other
        while need(a) > room and len(a) > 1 and need(b) + min(a, key=lambda t: abs(t['ca']))['h'] + GAP <= room:
            t = min(a, key=lambda t: abs(t['ca']))
            a.remove(t)
            b.append(t)
    dropped = []
    for side in (left, right):
        while need(side) > room and side:
            t = min(side, key=lambda t: t['share'])
            side.remove(t)
            dropped.append(t)
    for sgn, side in ((1.0, right), (-1.0, left)):
        if not side:
            continue
        # column order = order of the slices round the pie from 12 o'clock: clockwise on the right, counter-clockwise on the left (a label
        # that moved over from the other side of 12 o'clock comes first, the one furthest from 12 o'clock at the very top)
        if sgn > 0:
            side.sort(key=lambda t: (t['mid'] + 90.0 + 180.0) % 360.0 - 180.0)
        else:
            side.sort(key=lambda t: (-90.0 - t['mid'] + 180.0) % 360.0 - 180.0)
        p = _spread(side, M, H - M, GAP)
        if p is None:
            dropped += side
            continue
        for it, yc in zip(side, p):
            it['yc'] = yc

        def edge(it, rr):
            dy = max(abs(it['yc'] - cy) - it['h'] / 2.0, 0.0)
            return cx + sgn * max(math.sqrt(max(rr * rr - dy * dy, 0.0)), 4.0)
        # which labels cannot reach their level with a straight leader outside the disc: they go round the pie
        for it in side:
            T0 = (edge(it, r + D.PIE_COL_GAP) - sgn * 1.5, it['yc'])
            vx, vy = T0[0] - it['rim'][0], T0[1] - it['rim'][1]
            ln = math.hypot(vx, vy)
            out = (vx * it['ca'] + vy * it['sa']) / ln if ln > 1e-6 else 1.0
            it['routed'] = ln > 11.0 and (out < 0.3 or abs(it['yc'] - it['rim'][1]) > 3.0)
        # radii of the routed leaders: labels that travel down: the earlier one outside; labels that travel up: the later one
        rd = [it for it in side if it['routed'] and it['yc'] > it['rim'][1]]
        ru = [it for it in side if it['routed'] and it['yc'] <= it['rim'][1]]
        for k, it in enumerate(rd):
            it['R'] = r + D.PIE_ARC_GAP + D.PIE_ARC_STEP * (len(rd) - 1 - k)
        for k, it in enumerate(ru):
            it['R'] = r + D.PIE_ARC_GAP + D.PIE_ARC_STEP * k
        rcol = r + D.PIE_COL_GAP + (D.PIE_ARC_GAP + D.PIE_ARC_STEP * (max(len(rd), len(ru)) - 1) if (rd or ru) else 0.0)
        for it in side:
            it['x_edge'] = edge(it, rcol)
        # label by label, against every placed box and leader; a label that does not fit moves out, then is left out
        for it in side:
            ok = False
            for extra in (0.0, 8.0, 16.0, 28.0):
                xe = it['x_edge'] + sgn * extra
                bx = xe + sgn * it['w'] / 2.0
                box = (bx - it['w'] / 2, it['yc'] - it['h'] / 2, bx + it['w'] / 2, it['yc'] + it['h'] / 2)
                if not (box[0] >= 0 and box[2] <= W):
                    break
                if any(_overlap(box, b_) for b_ in placed):
                    continue
                if any(math.hypot(px - cx, py - cy) < r - 0.5 for px, py in
                       [(box[0], box[1]), (box[2], box[1]), (box[0], box[3]), (box[2], box[3])]):
                    continue
                A = it['rim']
                T = (xe - sgn * 1.5, it['yc'])
                if math.hypot(T[0] - A[0], T[1] - A[1]) <= 11.0 and abs(it['ca']) >= 0.25:
                    cands = [None]                      # right beside its slice: no leader
                elif it['routed']:
                    cands = [_arc_leader(it, circ, it['R'], sgn, T)]
                else:
                    B1 = _pt(it['ox'], it['oy'], r + 7.0, it['mid'])
                    cands = [[A, T], [A, B1, T], [A, B1, (B1[0], it['yc']), T]]
                good, found = None, False
                for poly in cands:
                    if poly is None:
                        found = True
                        break
                    segs = list(zip(poly[:-1], poly[1:]))
                    if any(_seg_circle(p_, q_, cx, cy, r) for p_, q_ in segs):
                        continue
                    if any(_seg_hits(p_, q_, b_) for p_, q_ in segs for b_ in placed):
                        continue
                    if any(_segs_cross(p_, q_, l[0], l[1]) for p_, q_ in segs for l in leaders):
                        continue
                    if any(_seg_hits(l[0], l[1], box) for l in leaders):
                        continue
                    good, found = poly, True
                    break
                if not found:
                    continue
                placed.append(box)
                if good is not None:
                    leaders.extend(zip(good[:-1], good[1:]))
                    nrouted += 1 if it['routed'] else 0
                plan.append((it, bx, good))
                ok = True
                break
            if not ok:
                dropped.append(it)
    return plan, dropped, nrouted


def _plan_columns(job, items, circ, WH, placed, leaders):
    """draws the label columns of _plan_try. The labels keep their lines when that leaves no leader that has to go round the pie;
    when it does (a crowd of small slices) each label is set on one line (name and value side by side), which needs half the
    height. Returns the items that could not be placed."""
    cur, out = list(items), []
    while cur:
        best = None
        for compact in (False, True):
            for shift in range(0, max(1, len(cur) // 2) + 1):
                r_ = _plan_try(cur, circ, WH, placed, leaders, compact, shift)
                key = (len(r_[1]), max(0, r_[2] - D.PIE_ROUTED_MAX), int(compact), shift, r_[2])
                if best is None or key < best[0]:
                    best = (key, r_)
                if key[0] == 0 and key[1] == 0:
                    break                                  # the first clean layout (fewest changes) is taken
            if best[0][0] == 0 and best[0][1] == 0:
                break
        pick = best[1]
        if not pick[1]:
            break
        small = min(cur, key=lambda t: t['share'])          # no clean layout: the label of the smallest slice goes (B1), then again
        cur.remove(small)
        out.append(small)
    if not cur:
        return out
    plan, dropped, _ = pick
    dropped = out
    for it, bx, good in plan:
        _block(job, it['ls'], bx, it['yc'], it['st'], 'c', key='slice')
        placed.append((bx - it['w'] / 2, it['yc'] - it['h'] / 2, bx + it['w'] / 2, it['yc'] + it['h'] / 2))
        if good is not None:
            C.line(job, [list(q_) for q_ in good], dict(color='000000', width_pt=0.75), 'leader')
            leaders.extend(zip(good[:-1], good[1:]))
    return dropped


# ================================================================================================ gantt
def _abbrev(text, kind):
    if not text:
        return text
    if kind == 'month' or (kind is None and text.isalpha() and len(text) == 3):
        return text[0]
    if kind == 'year' or (kind is None and text.isdigit() and len(text) == 4):
        return "'" + text[2:]
    return text


class G:
    """gantt layout (chart pt) from the box and the record, by the default rules."""
    def __init__(self, job, rec, base):
        W, H = job.w_pt, job.h_pt
        lay = LY.compute(job.chart, page=job.page, box_pt=(W, H))      # the table frame: the user's plot_area, else predicted
        px, py, pw, ph = lay.plot
        self.L0, self.T0, self.R0, self.B0 = px, py, px + pw, py + ph
        if rec.get('table_height'):                       # the user dragged the table taller or shorter than its plot frame (size in pt, like the column widths)
            self.B0 = self.T0 + float(rec['table_height'])
        TW = self.R0 - self.L0
        ncol = rec['columns']
        # ---- label column widths from their text, capped (F8)
        need = [30.0] * ncol
        spans = []
        for row in rec['rows']:
            for c in row['cells']:
                st = D.ts(c.get('style'), base)
                pad = (D.INDENT_PEN * st.size / 12.0 if c.get('bullet') else D.CELL_PAD + st.size / 6.0) + D.COL_SLACK
                c['colspan'] = max(1, min(int(c.get('colspan', 1)), ncol - c['col'])) if c['col'] < ncol else 1
                if c['col'] < ncol and c['colspan'] == 1:
                    need[c['col']] = max(need[c['col']], pad + _bsize(c['lines'], st)[0])
                elif c['col'] < ncol:
                    spans.append((c['col'], c['colspan'], pad + _bsize(c['lines'], st)[0]))
        for k0, n_, w_ in spans:                   # a merged cell widens its last column only if it must
            short = w_ - sum(need[k0:k0 + n_])
            if short > 0:
                need[k0 + n_ - 1] += short
        for c in rec['header'].get('cells', []):
            a, b = c['cols']
            if b - a == 1 and a < ncol:
                st = D.ts(c.get('style'), base)
                need[a] = max(need[a], _bsize(c['lines'], st)[0] + 8.0)
        cap = D.LABEL_COL_MAX * TW
        need = [min(n, cap) for n in need]
        tot = sum(need)
        if tot > D.LABEL_AREA_MAX * TW:
            f = D.LABEL_AREA_MAX * TW / tot
            need = [n * f for n in need]
        sh = rec.get('label_col_share') or (job.chart.get('options') or {}).get('label_col_share')   # the user dragged the column widths: shares of the table width
        if sh:
            need = [max(0.02, min(float(v), 0.6)) * TW for v in (list(sh) + [None] * ncol)[:ncol] if v is not None] + need[len(sh):]
            need = need[:ncol]
            if sum(need) > D.LABEL_AREA_MAX * TW:
                D.warn(rec, 'gantt: label_col_share adds up to more than %d%% of the table; scaled down' % (D.LABEL_AREA_MAX * 100))
                need = [n * D.LABEL_AREA_MAX * TW / sum(need) for n in need]
        self.E = [self.L0]
        for n in need:
            self.E.append(self.E[-1] + n)
        self.E.append(self.R0)
        # wrap cells wider than their column
        for row in rec['rows']:
            for c in row['cells']:
                st = D.ts(c.get('style'), base)
                pad = (D.INDENT_PEN * st.size / 12.0 if c.get('bullet') else D.CELL_PAD + st.size / 6.0) + 0.4
                k = c['col']
                c['_lines'] = _wrap_lines(c['lines'], st, self.E[k + c['colspan']] - self.E[k] - pad) if k < ncol else c['lines']
        for c in rec['header'].get('cells', []):
            st = D.ts(c.get('style'), base)
            a, b = c['cols']
            c['_lines'] = _wrap_lines(c['lines'], st, self.E[min(b, len(self.E) - 1)] - self.E[a] - 6.0)
        # ---- header height
        nt = max(1, len(rec['time']['tiers']))
        tier_need = max([C.line_pitch(D.ts(c.get('style'), base)) - D.TIER_SQUEEZE for tier in rec['time']['tiers'] for c in tier] + [0])
        hdr_need = max([len(c['_lines']) * C.line_pitch(D.ts(c.get('style'), base)) + 2 for c in rec['header']['cells']] + [0])
        hs = rec.get('header_share')                       # the user dragged the header height: a share of the table height (like the column widths)
        if hs:
            hh = min(max(float(hs), 0.03), 0.3) * H
        else:
            hh = min(max(D.HEADER_FRAC * H, nt * tier_need, hdr_need), 0.3 * H)
        self.hb = self.T0 + hh
        self.TY = [self.T0 + hh * k / nt for k in range(nt + 1)]
        self.xt0 = self.E[-2]
        self.T = float(rec['time']['T'])
        # ---- rows: equal, taller where a cell needs more lines
        n = len(rec['rows'])
        body = self.B0 - self.hb
        needs = []
        for i, row in enumerate(rec['rows']):
            m = 0.0
            for c in row['cells']:
                if c.get('rowspan', 1) == 1:
                    m = max(m, len(c['_lines']) * C.line_pitch(D.ts(c.get('style'), base)) - D.ROW_TEXT_SLACK)
            hgt = rec['bar_style'].get('height')
            hf = 1.0 if hgt in (None, 'full') else float(hgt)
            for b in row['bars']:                 # a bar label inside a full-height bar (gallery 45); a thin bar's label sits beside it
                if b.get('label') and rec['bar_style']['shape'] != 'line_arrow' and hf >= 0.9:
                    stb = D.ts(b['label'].get('style'), base)
                    ll = b['label']['lines']
                    bw = (self.X(b['t1']) - self.X(b['t0'])) - 2.0 * D.BAR_INSET - 2.0
                    if max(C.text_width(l, stb) for l in ll) > bw:      # wider than its bar: wrapped at the bar width, and the row grows
                        wl = _wrap_lines(ll, stb, bw)                     # for the lines when the words fit; else the label goes beside the bar
                        ll = wl if max(C.text_width(l, stb) for l in wl) <= bw else None
                    if ll:
                        m = max(m, (len(ll) * C.line_pitch(stb) + 1) / hf)
            needs.append(m)
        w = [1.0] * n
        for _ in range(4):
            un = body / sum(w)
            w = [max(1.0, needs[i] / un) if needs[i] > un else 1.0 for i in range(n)]
        un = body / sum(w)
        cap = D.ROW_MAX_PITCH * C.line_pitch(base)          # a table with few rows does not stretch its rows to the box
        if un > cap:
            un = cap
            self.B0 = self.hb + cap * sum(w)
        if any(needs[i] > w[i] * un + 0.5 for i in range(n)):
            D.warn(rec, 'gantt: %d rows do not fit the box at this font size; some cell text overlaps' % n)
        self.RE = [self.hb]
        for x in w:
            self.RE.append(self.RE[-1] + x * un)
        self.xt0 = self.E[-2]
        self.T = float(rec['time']['T'])

    def X(self, t):
        return self.xt0 + t / self.T * (self.R0 - self.xt0)

    def rc(self, i, n=1):
        return (self.RE[i] + self.RE[i + n]) / 2.0


def _bar_lanes(bars):
    """lane of each bar of a row: bars that overlap in time and differ in colour go to different lanes; overlapping bars of
    one colour share a lane (they are drawn on top of each other, as in gallery 135)."""
    lanes = []
    for k, b in enumerate(bars):
        ln = 0
        while True:
            clash = any(lanes[j] == ln and bars[j]['t0'] < b['t1'] and b['t0'] < bars[j]['t1'] and
                        (bars[j].get('color') or '').upper() != (b.get('color') or '').upper() for j in range(k))
            if not clash:
                break
            ln += 1
        lanes.append(ln)
    return lanes, (max(lanes) + 1 if lanes else 1)


def _diamond(job, x, y, s, color, key='ms'):
    h = s / 2.0
    C.path(job, [dict(pts=[[x, y - h], [x + h, y], [x, y + h], [x - h, y]], types=[0, 1, 1, 1], closed=True)], color,
           key=key, kind='fill')


def _fit_font(job, rec, base):
    """Many rows (a 30-row plan): when one text line plus 8% air does not fit a row of the default layout, the text is set one
    half point at a time smaller, to 7 pt at least, so that the row labels do not touch. Table with few rows: unchanged."""
    n = len(rec['rows'])
    if not n or any(c.get('style', {}).get('size_pt') for r in rec['rows'] for c in r['cells']):
        return base
    W, H = job.w_pt, job.h_pt
    ph = LY.compute(job.chart, page=job.page, box_pt=(W, H)).plot[3]
    pitch = ph * (1.0 - D.HEADER_FRAC) / n
    size = base.size
    while size > 7.0 and C.line_pitch(base.but(size=size)) * 1.08 > pitch:
        size -= 0.5
    if size < base.size:
        D.warn(rec, 'gantt: %d rows are too many for the box at %g pt; text set at %g pt (fewer rows or a taller box give larger text)'
               % (n, base.size, size))
        return base.but(size=size)
    return base


def draw_gantt(job, rec):
    base = D.ts(dict(font=rec.get('font'), size_pt=rec.get('size_pt')), job.font())
    base = _fit_font(job, rec, base)
    g = G(job, rec, base)
    E, RE = g.E, g.RE
    nr = len(rec['rows'])

    def rows_of(f):
        r0, r1 = f.get('rows') or (0, nr - 1)
        return max(0, min(r0, nr - 1)), max(0, min(r1, nr - 1))
    # ---- fills
    for f in rec['header'].get('fills', []):
        a, b = f['cols']
        C.rect(job, (E[a], g.T0, E[b] - E[a], g.hb - g.T0), f['color'], key='hdr', kind='fill')
    for f in rec.get('label_fill', []):
        a, b = f['cols']; r0, r1 = rows_of(f)
        C.rect(job, (E[a], RE[r0], E[b] - E[a], RE[r1 + 1] - RE[r0]), f['color'], key='lfill', kind='fill')
    for f in rec.get('bands', []):
        r0, r1 = rows_of(f)
        C.rect(job, (g.L0, RE[r0], g.R0 - g.L0, RE[r1 + 1] - RE[r0]), f['color'], key='band', kind='fill')
    for s in rec.get('shaded', []):
        x0, x1 = g.X(s['t0']), g.X(s['t1'])
        C.rect(job, (x0, g.hb, x1 - x0, g.B0 - g.hb), s['color'], key='shade', kind='fill')
    for v in rec.get('vlines', []):
        x = g.X(v['t'])
        C.line(job, [(x, g.hb), (x, g.B0)], dict(color=v.get('color', 'DDDDDD'), width_pt=v.get('width_pt', 1.0)), 'vline')
    # ---- bars and milestones
    bs = rec['bar_style']
    placed = []                                   # ink boxes of time-area text
    marks = []                                    # bar / milestone boxes (labels must not cover them)
    pending = []
    for i, row in enumerate(rec['rows']):
        rc = g.rc(i); rh = RE[i + 1] - RE[i]
        lanes, nl = _bar_lanes(row['bars'])
        for bi, bar in enumerate(row['bars']):
            X0, X1 = g.X(bar['t0']) + D.BAR_INSET, g.X(bar['t1']) - D.BAR_INSET
            if X1 - X0 < 1.0:
                X1 = X0 + 1.0
            col = (bar.get('color') or C.DEFAULT_SERIES[0]).upper()
            shape = bar.get('shape') or bs['shape']
            lane = lanes[bi]
            if shape == 'line_arrow':
                cap = 5.0
                rcl = rc + (lane - (nl - 1) / 2.0) * min(cap + 2.0, (rh - 2.0) / nl)
                C.rect(job, (X0, rcl - cap / 2, cap, cap), col, key='barcap', kind='fill')
                C.line(job, [(X0 + cap / 2, rcl), (max(X0 + cap / 2, X1 - cap / 2), rcl)], dict(color=col, width_pt=4.75), 'bar')
                C.path(job, [dict(pts=[[X1, rcl], [X1 - cap, rcl - cap / 2], [X1 - cap, rcl + cap / 2]], types=[0, 1, 1], closed=True)],
                       col, key='arrow', kind='fill')
                y0, y1 = rcl - cap / 2, rcl + cap / 2
            else:
                hgt = bs.get('height')
                h = rh - 1.0 if hgt in (None, 'full') else float(hgt) * rh
                if nl > 1:                              # overlapping bars of different colours: stacked in lanes
                    if nl * h + (nl - 1) > rh - 1.0:
                        h = (rh - 1.0 - (nl - 1)) / nl
                    top = rc - (nl * h + (nl - 1)) / 2.0
                    y0 = top + lane * (h + 1.0)
                    y1 = y0 + h
                else:
                    y0, y1 = rc - h / 2, rc + h / 2
                rcl = (y0 + y1) / 2
                if shape == 'home_plate':
                    p = min(5.0, (X1 - X0) / 2)
                    pts = [[X0, y0], [X1 - p, y0], [X1, rcl], [X1 - p, y1], [X0, y1]]
                    C.path(job, [dict(pts=pts, types=[0, 1, 1, 1, 1], closed=True)], col, key='bar', kind='seg')
                    if bs.get('outline'):
                        o = bs['outline']; d = 0.02
                        C.path(job, [dict(pts=[[X0 + d, y0 + d], [X1 - p - d, y0 + d], [X1 - d, rcl], [X1 - p - d, y1 - d], [X0 + d, y1 - d]],
                                          types=[0, 1, 1, 1, 1], closed=True)], None,
                               pen=dict(color=o['color'], width_pt=o['width_pt']), key='barline', kind='line')
                else:
                    C.rect(job, (X0, y0, X1 - X0, y1 - y0), col, key='bar')
            marks.append((X0, y0, X1, y1))
            if bar.get('label'):
                pending.append(('bar', i, bar, (X0, y0, X1, y1), col))
        # milestones: close ones (the diamonds would overlap) are staggered up and down within the row
        ms = sorted(row['milestones'], key=lambda m: m['t'])
        mx = [g.X(m['t']) for m in ms]
        msz = [m.get('size') or D.MILESTONE for m in ms]
        mlane, last = [], []
        for x, sz in zip(mx, msz):
            ln = next((q for q, lx in enumerate(last) if x - lx >= sz * 0.95), None)
            if ln is None:
                ln = len(last)
                last.append(x)
            else:
                last[ln] = x
            mlane.append(ln)
        nm = max(mlane) + 1 if mlane else 1
        for x, sz, m, ln in zip(mx, msz, ms, mlane):
            yoff = (ln - (nm - 1) / 2.0) * (min(sz * 0.85, max(2.0, (rh - sz - 2.0) / (nm - 1))) if nm > 1 else 0.0)
            yc = rc + yoff
            _diamond(job, x, yc, sz, (m.get('color') or '000000').upper())
            marks.append((x - sz / 2, yc - sz / 2, x + sz / 2, yc + sz / 2))
            if m.get('label'):
                pending.append(('ms', i, m, (x - sz / 2, yc - sz / 2, x + sz / 2, yc + sz / 2), None))
        if nm > 1:
            D.warn(rec, 'gantt: row %d: milestones closer than a diamond are staggered up and down' % (i + 1))
        if nl > 1:
            D.warn(rec, 'gantt: row %d: overlapping bars of different colours are stacked in %d lanes' % (i + 1, nl))
        for nt in row.get('notes', []):
            pending.append(('note', i, nt, None, None))
    # ---- time-area labels (after all marks are known)
    tx0, tx1 = g.xt0 + 1.0, g.R0 - 1.0
    for kind, i, obj, box, col in pending:
        lab = obj['label'] if kind != 'note' else obj
        lines = lab['lines'] if isinstance(lab['lines'], list) else str(lab['lines']).split(chr(10))
        rc = g.rc(i)
        ytop, ybot = g.hb + 1.0, g.B0 - 1.0
        if kind == 'bar':
            X0, y0, X1, y1 = box
            rc = (y0 + y1) / 2.0
            st_in = D.ts(lab.get('style'), base.but(color=C.text_color(col)))
            w, h = _bsize(lines, st_in)
            if bs['shape'] != 'line_arrow':
                # a label inside a bar: one line when it fits, else wrapped to the bar width (the reference tool wraps a bar label at the bar)
                for ls_ in ([lines] + ([_wrap_lines(lines, st_in, X1 - X0 - 2.0)] if w > X1 - X0 - 2.0 else [])):
                    w_, h_ = _bsize(ls_, st_in)
                    if w_ <= X1 - X0 - 2.0 and h_ <= (y1 - y0) + 2.0:
                        _block(job, ls_, (X0 + X1) / 2, rc, st_in, 'c', key='barlab')
                        placed.append(((X0 + X1) / 2 - w_ / 2, rc - h_ / 2, (X0 + X1) / 2 + w_ / 2, rc + h_ / 2))
                        lines = None
                        break
                if lines is None:
                    continue
            sides = ['r', 'l', 'b', 't']
        elif kind == 'ms':
            X0, y0, X1, y1 = box
            rc = (y0 + y1) / 2.0
            pref = rec.get('milestone_label', 'left')[0]
            sides = [pref, 'l' if pref == 'r' else 'r', 'b', 't']
        else:
            x = g.X(obj['t'])
            X0 = X1 = x
            y0 = y1 = rc
            sides = ['c']
        st = D.ts(lab.get('style'), base.but(color='000000'))
        if kind == 'bar' and C.text_color(st.color) == '000000':   # beside its bar a label sits on the page, not on the bar: a light ink would vanish
            st = st.but(color='000000')
        w0, h0 = _bsize(lines, st)
        variants = [lines]                                    # beside a mark: one block; when that finds no room, wrapped narrower
        if kind == 'ms' and w0 > D.MS_WRAP_EM * st.size:       # the reference tool wraps a milestone label at a narrow default width (gallery 253: 'Original / end date / 16-May')
            wl_ = _wrap_lines(lines, st, D.MS_WRAP_EM * st.size)
            if wl_ != lines and len(wl_) <= 4:
                variants = [wl_, lines]
        for fac in (0.66, 0.5, 0.36):
            v = _wrap_lines(lines, st, max(fac * w0, 8.0))
            if v != variants[-1] and len(v) <= 4:
                variants.append(v)
        ok = False
        for lines_ in variants:
            w, h = _bsize(lines_, st)
            cy = min(max(rc, ytop + h / 2), ybot - h / 2)        # keep the block inside the table body (F9)
            for sd in sides:
                cyy = cy
                if sd == 'r':
                    bx = X1 + 2.0 + w / 2
                elif sd == 'l':                       # the reference tool ends a left label with a space: the ink sits one space off the mark
                    bx = X0 - 2.0 - (C.text_width(' ', st) if kind == 'ms' else 0.0) - w / 2
                elif sd == 'b':                       # below the mark, centred (gallery 135 "4/15"); may reach the next row
                    bx = (X0 + X1) / 2
                    cyy = y1 + 1.0 + h / 2
                elif sd == 't':
                    bx = (X0 + X1) / 2
                    cyy = y0 - 1.0 - h / 2
                else:
                    bx = X0
                if sd in ('b', 't'):
                    bx = min(max(bx, tx0 + w / 2), tx1 - w / 2)
                bb = (bx - w / 2, cyy - h / 2, bx + w / 2, cyy + h / 2)
                if bb[0] >= tx0 and bb[2] <= tx1 and bb[1] >= ytop and bb[3] <= ybot and not any(_overlap(bb, p) for p in placed)                         and not any(_overlap(bb, mk, 0.0) for mk in marks):
                    _block(job, lines_, bx, cyy, st, 'c', key='barlab' if kind == 'bar' else ('mslab' if kind == 'ms' else 'note'))
                    placed.append(bb)
                    ok = True
                    break
            if ok:
                break
        if not ok:
            D.warn(rec, 'gantt: row %d: no room for the label %r; label left out' % (i + 1, ' '.join(lines)))
    # ---- shaded labels (rotated)
    for s in rec.get('shaded', []):
        lab = s.get('label')
        if not lab:
            continue
        st = D.ts(lab.get('style'), base)
        x0, x1 = g.X(s['t0']), g.X(s['t1'])
        ang = lab.get('angle', -90)
        line_ = lab['lines'][0]
        wd = C.text_width(line_, st)
        vert = abs(abs(ang) - 90) < 1
        if (vert and (wd > g.B0 - g.hb - 4 or st.size * 1.2 > x1 - x0)) or (not vert and wd > x1 - x0 - 2):
            D.warn(rec, 'gantt: shaded period label %r does not fit its period; left out' % line_)
            continue
        ccx, ccy = (x0 + x1) / 2, (g.hb + g.B0) / 2
        a = math.radians(ang)
        kk = _k(st) * st.size
        px = ccx - (math.cos(a) * wd / 2 - math.sin(a) * (-kk))
        py = ccy - (math.sin(a) * wd / 2 + math.cos(a) * (-kk))
        C.text(job, line_, px, py, st, align='l', valign='baseline', angle=ang, key='shadelab')
    # ---- extra rules
    nE = len(E)
    for r in rec.get('rules', []):
        pen = dict(color=r.get('color', '000000'), width_pt=r.get('width_pt', 1.0))
        if r['kind'] == 'h':
            y = RE[max(0, min(r['row_edge'], len(RE) - 1))]
            C.line(job, [(E[r['cols'][0]], y), (E[min(r['cols'][1], nE - 1)], y)], pen, 'rule')
        else:
            x = E[max(0, min(r['edge'], nE - 1))]
            C.line(job, [(x, RE[max(0, min(r['rows'][0], len(RE) - 1))]), (x, RE[max(0, min(r['rows'][1], len(RE) - 1))])], pen, 'rule')
    # ---- header text
    for c in rec['header'].get('cells', []):
        st = D.ts(c.get('style'), base.but(color=C.text_color(_fill_at(rec['header']['fills'], c['cols'][0]))))
        a, b = c['cols']
        b = min(b, nE - 1)
        if c.get('align', 'c') == 'c':
            _block(job, c['_lines'], (E[a] + E[b]) / 2, (g.T0 + g.hb) / 2, st, 'c', key='hdrtxt')
        else:
            _block(job, c['_lines'], E[a] + D.CELL_PAD + st.size / 6, (g.T0 + g.hb) / 2, st, 'l', key='hdrtxt')
    tier_fill = _fill_at(rec['header']['fills'], nE - 2)
    skips = []
    for k, cells in enumerate(rec['time']['tiers']):
        st0 = D.ts(None, base.but(color=C.text_color(tier_fill)))
        sts = [D.ts(c.get('style'), st0) for c in cells]
        items, skip = _plan_tier(rec, k, cells, [g.X(c['t0']) for c in cells], [g.X(c['t1']) for c in cells], sts)
        skips.append(skip)
        for x0, x1, t, s_ in items:
            _block(job, [t], (x0 + x1) / 2, (g.TY[k] + g.TY[k + 1]) / 2, s_, 'c', key='tier')
    # ---- left cells
    for i, row in enumerate(rec['rows']):
        for c in row['cells']:
            k = c['col']
            if k >= nE - 2:
                continue
            k1 = k + c.get('colspan', 1)
            fill = _fill_at(rec.get('label_fill', []), k, i)
            st = D.ts(c.get('style'), base.but(color=C.text_color(fill) if fill else '000000'))
            n = min(c.get('rowspan', 1), nr - i)
            cy = g.rc(i, n)
            s12 = st.size / 12.0
            if c.get('align') == 'c':
                _block(job, c['_lines'], (E[k] + E[k1]) / 2, cy, st, 'c', key='cell')
            elif c.get('bullet'):
                _block(job, c['_lines'], E[k] + D.INDENT_PEN * s12, cy, st, 'l', key='cell')
                bst = D.ts(c.get('bullet_style') or dict(font='VERDANA'), st)
                p = C.line_pitch(st)
                b0 = cy + _k(st) * st.size - (len(c['_lines']) - 1) * p / 2 + (_k(bst) - _k(st)) * st.size
                C.text(job, '•', E[k] + D.BULLET_PEN * s12, b0, bst, align='l', valign='baseline', key='bullet')
            else:
                _block(job, c['_lines'], E[k] + D.CELL_PAD + st.size / 6, cy, st, 'l', key='cell')
    # ---- automatic lines: header tiers, column edges, header bottom, border
    for k, cells in enumerate(rec['time']['tiers']):
        widths = [g.X(c['t1']) - g.X(c['t0']) for c in cells]
        if widths and min(widths) < 1.5:
            D.warn(rec, 'gantt: header tier %d cells are under 1.5 pt wide; their dividers are left out' % (k + 1))
            continue
        for j, cell in enumerate(cells[:-1]):
            if j in skips[k]:
                continue
            x = g.X(cell['t1'])
            C.line(job, [(x, g.TY[k]), (x, g.TY[k + 1])], BLACK, 'grid')
    for k in range(1, len(g.TY)):
        C.line(job, [(g.xt0, g.TY[k]), (g.R0, g.TY[k])], BLACK, 'axis')
    for i in sorted(set(e for e in (rec.get('full_edges') or [nE - 2]) if 0 < e < nE - 1) | {nE - 2}):
        C.line(job, [(E[i], g.T0), (E[i], g.B0)], BLACK, 'axis')
    C.line(job, [(g.L0, g.hb), (g.R0, g.hb)], BLACK, 'axis')
    C.line(job, [(g.L0, g.B0), (g.R0, g.B0)], BLACK, 'axis')
    C.line(job, [(g.L0, g.B0), (g.L0, g.T0)], BLACK, 'axis')
    C.line(job, [(g.R0, g.T0), (g.L0, g.T0)], BLACK, 'axis')
    C.line(job, [(g.R0, g.T0), (g.R0, g.B0)], BLACK, 'axis')


def _plan_tier(rec, k, cells, X0, X1, sts):
    """header tier texts that fit (F7). Every full-width cell must show its text; a narrow edge cell that cannot
    show it gets the abbreviation or nothing. When the full cells are too narrow: abbreviate all (month -> J, year ->
    '19), else label every N-th cell over N cells (the dividers inside a group are left out), else drop the texts.
    Returns ([(x0, x1, text, style)], set of divider indices to skip)."""
    widths = [b - a for a, b in zip(X0, X1)]
    texts = [c.get('text') or '' for c in cells]
    if not cells or not any(texts):
        return [], set()
    wmed = sorted(widths)[len(widths) // 2]
    full = [j for j in range(len(cells)) if widths[j] >= 0.8 * wmed]
    ok = lambda t, j: C.text_width(t, sts[j]) <= widths[j] - 1.0      # at least 1 pt between neighbouring texts

    def per_cell(tx):
        out = []
        for j, t in enumerate(tx):
            if not t:
                continue
            edge = j in (0, len(cells) - 1) and not ok(t, j) and widths[j] >= D.EDGE_CELL_MIN * C.text_width(t, sts[j])
            if ok(t, j) or edge:
                out.append((X0[j], X1[j], t, sts[j]))        # an edge cell cut off by the table still prints its full text, centred, past the edge
            else:
                a = _abbrev(t, cells[j].get('kind'))
                if ok(a, j):
                    out.append((X0[j], X1[j], a, sts[j]))
                elif j in (0, len(cells) - 1) and widths[j] >= D.EDGE_CELL_MIN * C.text_width(t, sts[j]):
                    out.append((X0[j], X1[j], t, sts[j]))        # a cut-off edge cell: The reference tool still prints its text, centred, past the edge
        return out
    if all(ok(texts[j], j) for j in full if texts[j]):
        return per_cell(texts), set()
    ab = [_abbrev(t, c.get('kind')) for t, c in zip(texts, cells)]
    if all(ok(ab[j], j) for j in full if ab[j]):
        D.warn(rec, 'gantt: header tier %d texts abbreviated to fit their cells' % (k + 1))
        return per_cell(ab), set()
    need = max(C.text_width(t, sts[j]) + 2.0 for j, t in enumerate(ab) if t)
    N = int(math.ceil(need / max(wmed, 0.01)))
    if N > max(1, len(cells) // 2):
        D.warn(rec, 'gantt: header tier %d (%d cells) is too dense for its text; texts left out' % (k + 1, len(cells)))
        return [], set()
    D.warn(rec, 'gantt: header tier %d labels every %d. cell (cells too narrow)' % (k + 1, N))
    out, skip = [], set()
    for j in range(0, len(cells), N):
        e = min(j + N, len(cells)) - 1
        skip |= set(range(j, e))
        if ab[j] and C.text_width(ab[j], sts[j]) <= X1[e] - X0[j] - 1.0:
            out.append((X0[j], X1[e], ab[j], sts[j]))
    return out, skip


def _fill_at(fills, col, row=None):
    for f in fills or []:
        a, b = f['cols']
        if a <= col < b and (row is None or 'rows' not in f or f['rows'][0] <= row <= f['rows'][1]):
            return f['color']
    return None


# ================================================================================================ harvey ball table
def _gradient(sh, c0, c1):
    """replace the shape's solid fill by a 45 degree linear gradient c0 (top left) -> c1 (bottom right), as 205."""
    A = C.A
    spPr = sh._element.spPr
    old = spPr.find('{%s}solidFill' % A)
    gf = etree.Element('{%s}gradFill' % A, rotWithShape='1')
    gl = etree.SubElement(gf, '{%s}gsLst' % A)
    for pos, c in ((0, c0), (100000, c1)):
        gs = etree.SubElement(gl, '{%s}gs' % A, pos=str(pos))
        etree.SubElement(gs, '{%s}srgbClr' % A, val=c)
    etree.SubElement(gf, '{%s}lin' % A, ang='2700000', scaled='0')
    if old is not None:
        old.addprevious(gf)
        spPr.remove(old)


def draw_harvey(job, rec):
    """rec = normalised {columns, rows: [{label, bullet, cells}]}. Fixed row pitch from 205 (F10)."""
    W, H = job.w_pt, job.h_pt
    P = dict(D.HARVEY)
    k_box = min(1.0, W / (C.CHART_BOX[2] / 12700.0))          # a table in a panel narrower than a full chart box (dashboard): type, rows, balls and insets scale with it
    if k_box < 0.999:
        k_box = max(k_box, 0.5)
        for key in ('header_h', 'row_h', 'inset', 'bullet_text'):
            P[key] = P[key] * k_box
        P['header_pt'] = max(8.0, math.floor(P['header_pt'] * k_box * 2) / 2)
        P['body_pt'] = max(8.0, math.floor(P['body_pt'] * k_box * 2) / 2)
    hst = C.TextStyle(face=P['font'], size=P['header_pt'], color=P['text'])
    bst = C.TextStyle(face=P['font'], size=P['body_pt'], color=P['text'])
    cols, rows = rec['columns'], rec['rows']
    TWd = P['width_frac'] * W
    lab_need = max([C.text_width(r['label'], bst) + (P['bullet_text'] if r.get('bullet') else P['inset']) + P['inset']
                    for r in rows] + [0])
    c0 = min(max(P['first_col'] * TWd, lab_need), 0.5 * TWd)
    widest = max(C.text_width(w_, hst) for h in cols for w_ in (h.split() or ['']))
    need_col = widest + P['inset']
    if c0 + len(cols) * need_col > TWd + 0.01:
        # many columns or long header words (round 2, F7): widen the table up to 98% of the box and let the first
        # column give way, before the header font shrinks (it never goes below 14 pt unless the words still do not fit)
        TWd = min(max(TWd, c0 + len(cols) * need_col), 0.98 * W)
        c0 = max(0.25 * TWd, min(c0, TWd - len(cols) * need_col))
    cw = [c0] + [(TWd - c0) / len(cols)] * len(cols)
    x0 = (W - TWd) / 2.0
    xs = [x0]
    for w in cw:
        xs.append(xs[-1] + w)
    room = min(cw[1:]) - P['inset']
    if widest > room:
        hst = hst.but(size=max(10.0, math.floor(hst.size * room / widest * 2) / 2))
        if hst.size < 14.0:
            D.warn(rec, 'harvey_ball_table: the header words do not fit the columns at 14 pt; header set at %g pt (fewer columns or shorter headers)' % hst.size)
    hl = [_wrap_lines([h], hst, cw[j + 1] - 2 * P['inset'] * 0.5) for j, h in enumerate(cols)]
    hh = max(P['header_h'], max(len(l) for l in hl) * C.line_pitch(hst) + 7.2)
    def measure(bst_):
        ll_, rhs_ = [], []
        for r in rows:
            avail = cw[0] - (P['bullet_text'] if r.get('bullet') else P['inset']) - P['inset']
            l = _wrap_lines([r['label']], bst_, avail)
            ll_.append(l)
            rhs_.append(max(P['row_h'] * bst_.size / P['body_pt'], len(l) * C.line_pitch(bst_) + 4.0))
        return ll_, rhs_
    ll, rhs = measure(bst)
    TH = hh + sum(rhs)
    shrink = 1.0
    if TH > H + 0.5:                     # too many rows for the box: smaller body text and tighter rows, down to a floor
        shrink = max(0.0, (H - hh * 0.8) / sum(rhs))
        if shrink < D.HARVEY_MIN_SHRINK:
            raise ValueError('harvey_ball_table: %d rows need %.0f pt, the box is %.0f pt high; split the table into '
                             'two charts of at most %d rows' % (len(rows), TH, H,
                                                                int((H - hh * 0.8) / (P['row_h'] * D.HARVEY_MIN_SHRINK))))
        bst = bst.but(size=max(9.0, math.floor(bst.size * min(1.0, shrink * 1.15) * 2) / 2))
        ll, rhs = measure(bst)
        hh *= 0.8
        k = (H - hh) / sum(rhs)
        if k < 1.0:
            rhs = [h * k for h in rhs]
        D.warn(rec, 'harvey_ball_table: %d rows do not fit at the standard size; body text set at %g pt and rows tightened'
               % (len(rows), bst.size))
        TH = hh + sum(rhs)
    y0 = max(0.0, (H - TH) / 2.0)
    ys = [y0, y0 + hh]
    for h in rhs:
        ys.append(ys[-1] + h)
    for i in range(len(rows) + 1):            # header dark, then light / dark alternating (205)
        dark = i % 2 == 0
        c_a, c_b = P['dark'] if dark else P['light']
        for j in range(len(cw)):
            sh = C.rect(job, (xs[j], ys[i], cw[j], ys[i + 1] - ys[i]), c_a, key='hvcell', kind='fill')
            if sh is not None:
                _gradient(sh, c_a, c_b)
    for j, l in enumerate(hl):                 # header text: top anchored with the cell inset, centred
        p = C.line_pitch(hst)
        for k, line_ in enumerate(l):
            C.text(job, line_, (xs[j + 1] + xs[j + 2]) / 2, ys[0] + 3.6 + C.metrics(hst)[1] + k * p, hst, align='c',
                   valign='baseline', key='hvcol')
    for i, r in enumerate(rows):
        cy = (ys[i + 1] + ys[i + 2]) / 2
        if r.get('bullet'):                    # the bullet sits on the first line
            b0 = cy + _k(bst) * bst.size - (len(ll[i]) - 1) * C.line_pitch(bst) / 2
            C.text(job, '•', xs[0] + P['inset'], b0, bst, key='hvbullet')
            _block(job, ll[i], xs[0] + P['bullet_text'], cy, bst, 'l', key='hvlab')
        else:
            _block(job, ll[i], xs[0] + P['inset'], cy, bst, 'l', key='hvlab')
        rh = ys[i + 2] - ys[i + 1]
        for j, v in enumerate(r['cells']):
            f = D.HARVEY_SYMBOLS.get(v)
            if f is None:
                continue
            cx = (xs[j + 1] + xs[j + 2]) / 2
            d = min(P['ball_frac'] * P['row_h'], 0.8 * cw[j + 1], 0.8 * min(rhs))      # one ball size for every row (205)
            pen = dict(color='000000', width_pt=0.75)
            if f == 'check':
                s = d * 1.1
                pts = [[cx - 0.42 * s, cy + 0.02 * s], [cx - 0.3 * s, cy - 0.08 * s], [cx - 0.12 * s, cy + 0.2 * s],
                       [cx + 0.32 * s, cy - 0.52 * s], [cx + 0.44 * s, cy - 0.44 * s], [cx - 0.1 * s, cy + 0.5 * s]]
                C.path(job, [dict(pts=pts, types=[0, 1, 1, 1, 1, 1], closed=True)], '000000', key='hvcheck', kind='fill')
                continue
            C.oval(job, (cx - d / 2, cy - d / 2, d, d), P['ball'] if f >= 1.0 else 'FFFFFF', key='hvball', pen=pen)
            if 0 < f < 1:
                C.path(job, [_slice_path(cx, cy, d / 2, 0, -90.0, -90.0 + 360.0 * f)], P['ball'], key='hvball', kind='fill')
                e = _pt(cx, cy, d / 2, -90 + 360 * f)
                C.line(job, [(cx, cy - d / 2), (cx, cy), e], pen, 'hvball')
    pen = dict(color=P['border'], width_pt=1.0)
    for x in xs:
        C.line(job, [(x, ys[0]), (x, ys[-1])], pen, 'hvgrid')
    for y in ys:
        C.line(job, [(xs[0], y), (xs[-1], y)], pen, 'hvgrid')
