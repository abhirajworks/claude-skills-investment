"""F5 kinds, part 3: impact_chain (like 16) and wheel (like 21)."""
import math

import common as C
import like_f5_util as U

WHITE, INK = 'FFFFFF', '000000'
ORANGE, YELLOW, GREEN, GREEN_L, GREEN_D, BAR_GREY = 'DC6D00', 'FFE600', '5BAC82', 'C9E7CE', '1E7A50', 'A6A6A6'


def _st(job, size, **kw):
    return job.font().but(size=size, **kw)


def _fmt(v, f):
    d = f.get('decimals', 0)
    return '%s%s%s' % (f.get('prefix', ''), '{:,.{d}f}'.format(v, d=d), f.get('suffix', ''))


def _tag_circle(job, cx, cy, r, tag, s):
    C.oval(job, (cx - r, cy - r, 2 * r, 2 * r), YELLOW, 'tagc')
    C.text(job, tag, cx, cy, s, align='c', valign='middle', key='tagc')


def _tag_box(job, cx, cy, tag, s, w=None):
    w = w or max(12.0, C.text_width(tag, s) + 6)
    C.rect(job, (cx - w / 2, cy - 6.5, w, 13), ORANGE, 'tagb', 'fill')
    C.text(job, tag, cx, cy, s, align='c', valign='middle', key='tagb')


# ============================================================================================= impact_chain (like 16)
def draw_impact_chain(job, spec):
    """Key assumptions panel (label/value rows and a tagged list) | grey wedge | three numbered chart panels (sorted
    columns with a grey 'other', tagged columns with dashed drop lines, a green waterfall to a ringed total), and an
    impact-logic equation row (term x term = ringed result) with a dashed arrow up to the total.
    assumptions {title, rows [{label, value}], list_title, items [{tag, label}]},
    panels [{tag, title, axis_label, kind: bars|tagged|waterfall, items [{name, value, grey?, tag?}], max, step,
    format, note?, total?}], logic [{tag?, text, op?: arrow|x|=, color?, result?}]."""
    # the liked page is 1.78 wide per unit of height; a wider deck box is used in full so the many thin columns
    # get room for their value labels
    asp = spec.get('aspect') or max(1.78, min(2.45, job.w_pt / max(job.h_pt, 1)))
    job = U.frame(job, asp, stretch=spec.get('stretch', 1.05))
    W, H = job.w_pt, job.h_pt
    s_hd = _st(job, 12, bold=True)
    s_lab = _st(job, 9.5, bold=True)
    s_val = _st(job, 9)
    s_ax = _st(job, 8.5)
    s_cat = _st(job, 8.5)
    s_tag = _st(job, 8, bold=True, color=WHITE)
    s_tc = _st(job, 10, bold=True)
    logic_h = 50.0 if spec.get('logic') else 0.0
    body_bot = H - logic_h - 8
    rule_y = max(30.0, H * 0.097)
    # ---------------------------------------------------------------- assumptions
    A = spec.get('assumptions')
    lw = W * 0.183 if A else 0.0
    if A:
        C.text(job, A.get('title', ''), lw / 2, rule_y - 6, s_hd, align='c', valign='baseline', key='ahd')
        C.rect(job, (0, rule_y, lw, 2.0), GREEN_D, 'arule', 'fill')
        y = rule_y + 6
        for r in A.get('rows', []):
            lines, ls = U.fit_lines(r['label'], s_lab, lw * 0.66, 7)
            h = max(2, len(lines)) * C.line_pitch(ls) + 3
            C.text_lines(job, lines, 2, y + h / 2, ls, align='l', valign='middle', key='arow')
            C.text(job, r['value'], lw - 2, y + h / 2, s_val, align='r', valign='middle', key='arow')
            y += h
            U.line(job, [(0, y), (lw, y)], 'A6A6A6', 0.5, 'dot', key='adot')
            y += 2
        if A.get('list_title'):
            y += 6
            C.text(job, A['list_title'], 2, y, s_lab, align='l', valign='top', key='alt')
            y += C.line_pitch(s_lab) + 6
        items = A.get('items', [])
        if items:
            pitch = min(22.0, (body_bot - y) / len(items))
            for it in items:
                U.line(job, [(0, y), (lw, y)], 'A6A6A6', 0.5, 'dot', key='adot')
                cy = y + pitch / 2
                _tag_box(job, 16, cy, it['tag'], s_tag, w=15)
                lines, ls = U.fit_lines(it['label'], s_val.but(size=9.5), lw - 32, 7, 1)
                C.text(job, lines[0], lw - 2, cy, ls, align='r', valign='middle', key='aitem')
                y += pitch
            U.line(job, [(0, y), (lw, y)], 'A6A6A6', 0.5, 'dot', key='adot')
        U.P(job, [(lw + 6, rule_y + 6), (lw + 18, (rule_y + body_bot) / 2), (lw + 6, body_bot)], fill='B4B4B4',
            key='wedge')
    # ---------------------------------------------------------------- panels
    panels = spec['panels']
    px0 = lw + (24 if A else 0)
    pgap = 12.0
    pw = (W - px0 - pgap * (len(panels) - 1)) / len(panels)
    longest = max(C.text_width(n, s_cat) for p in panels for n in [i['name'] for i in p['items']] +
                  ([p.get('total', 'Total')] if p.get('kind') == 'waterfall' else []))
    cap_len = (body_bot - rule_y) * 0.30        # a long column name wraps (side by side lines) rather than squash the plot
    longest = min(longest, cap_len)
    plot_top, plot_bot = rule_y + 26, body_bot - longest - 6
    total_xy = None
    total_lab = 0.0
    for pi, p in enumerate(panels):
        x0 = px0 + pi * (pw + pgap)
        lines = U.wrap_lines(p['title'], s_hd, pw - 24)
        C.text_lines(job, lines, x0 + pw / 2 + 6, rule_y - 4, s_hd, align='c', valign='bottom', key='phd')
        C.rect(job, (x0, rule_y, pw, 2.0), GREEN_D, 'prule', 'fill')
        if p.get('tag'):
            _tag_circle(job, x0 + 4, rule_y - 4 - len(lines) * C.line_pitch(s_hd) + 2, 8, p['tag'], s_tc)
        if p.get('axis_label'):
            C.text(job, p['axis_label'], x0, rule_y + 9, s_ax, align='l', valign='middle', key='unit')
        f = p.get('format', {})
        items = p['items']
        tot = None
        if p.get('kind') == 'waterfall':
            tot = sum(i['value'] for i in items)
        vmax = p.get('max') or (tot if tot else max(i['value'] for i in items)) * 1.1
        step = p.get('step') or vmax / 4
        s_v = s_val.but(size=max(6.5, s_val.size), bold=True)
        lab_h = C.line_pitch(s_v)
        lift = lab_h * 0.85 + 8.0 if tot else 0.0      # the ringed total floats one label above the last step's label
        if tot:
            # the scale leaves room over the total for its ring under the tag row
            need_y = plot_top + 10 + 9 + 14 + lift + 2
            if plot_bot - need_y > 10:
                need = tot * (plot_bot - plot_top) / (plot_bot - need_y)
                while vmax < need - 1e-6:
                    vmax += step
        if p.get('kind') in ('tagged', 'waterfall') and any(i.get('tag') for i in items):
            # the tallest column and its value stay under the tag row
            top_v = tot if tot else max(i['value'] for i in items)
            need_y = plot_top + 10 + 9 + lab_h + 2 + (lift + 14 if tot else 0)
            if plot_bot - need_y > 10:
                need = top_v * (plot_bot - plot_top) / (plot_bot - need_y)
                while vmax < need - 1e-6:
                    vmax += step
        ticks = [step * k for k in range(int(vmax / step + 1e-6) + 1)]
        tick_w = max(C.text_width(_fmt(t, f), s_ax) for t in ticks)
        ax = x0 + tick_w + 6
        sc = lambda v: plot_bot - (plot_bot - plot_top) * v / vmax
        U.line(job, [(ax, plot_top), (ax, plot_bot)], '595959', 0.75, key='yax')
        for t in ticks:
            U.line(job, [(ax - 3, sc(t)), (ax, sc(t))], '595959', 0.75, key='tick')
            C.text(job, _fmt(t, f), ax - 4, sc(t), s_ax, align='r', valign='middle', key='tick')
        names = [i['name'] for i in items] + ([p.get('total', 'Total')] if tot else [])
        n = len(names)
        slot = (x0 + pw - ax - 2) / n
        bw = slot * (0.62 if p.get('kind') != 'tagged' else 0.55)
        tag_y = plot_top + 10
        # value labels sit on their column; one that would touch the label before it (equal or close values)
        # moves up clear of it, and none runs into the ringed total or across the value axis
        placed = []
        ring = None
        if tot:
            cxt = ax + slot * (n - 0.5)
            rxt = max(bw, C.text_width(_fmt(tot, f), s_val)) / 2 + 6
            ring = (cxt - rxt - 2, sc(tot) - lift - 13 - 2, cxt + rxt + 2, sc(tot) - lift + 1 + 2)
            placed.append(ring)

        def _vlabel(txt, cx, base):
            w_ = C.text_width(txt, s_v)
            cx = max(cx, ax + w_ / 2 + 3)
            y = base
            for _ in range(len(placed) + 1):
                r_ = (cx - w_ / 2, y - lab_h * 0.85, cx + w_ / 2, y + lab_h * 0.1)
                hit = [q for q in placed if r_[0] < q[2] + 1 and r_[2] > q[0] - 1 and r_[1] < q[3] + 1 and r_[3] > q[1] - 1]
                if not hit:
                    break
                y = min(q[1] for q in hit) - 1.5 - lab_h * 0.1
            placed.append((cx - w_ / 2, y - lab_h * 0.85, cx + w_ / 2, y + lab_h * 0.1))
            C.text(job, txt, cx, y, s_v, align='c', valign='baseline', key='bval')
        run = 0.0
        for k, it in enumerate(items):
            cx = ax + slot * (k + 0.5)
            v = it['value']
            if p.get('kind') == 'waterfall':
                y0, y1 = sc(run + v), sc(run)
                C.rect(job, (cx - bw / 2, y0, bw, max(0.6, y1 - y0)), GREEN, 'wf', 'fill')
                run += v
                ly = y0
            else:
                fill = BAR_GREY if it.get('grey') else GREEN_L
                y0 = sc(v)
                C.rect(job, (cx - bw / 2, y0, bw, plot_bot - y0), fill, 'bar', 'fill')
                ly = y0
            _vlabel(_fmt(v, p.get('label_format', {})), cx, ly - 2)
            if it.get('tag') and p.get('kind') in ('tagged', 'waterfall'):
                _tag_box(job, cx, tag_y, it['tag'], s_tag, w=slot - 2)
        if p.get('kind') == 'tagged':
            # a dashed rule after each tagged column, from the tag row to the axis
            for k, it in enumerate(items):
                if it.get('tag'):
                    for xd in (ax + slot * k, ax + slot * (k + 1)):
                        # the rule breaks where a value label stands beside it (4 pt clear each way)
                        cuts = sorted((q[1] - 5, q[3] + 5) for q in placed if q[0] - 5.5 < xd < q[2] + 5.5)
                        ya = tag_y + 9
                        for c0, c1 in cuts + [(plot_bot, plot_bot)]:
                            if c0 - ya > 3:
                                U.line(job, [(xd, ya), (xd, min(c0, plot_bot))], '7F7F7F', 0.6, 'dash', key='drop')
                            ya = max(ya, c1)
        if tot:
            cx = ax + slot * (n - 0.5)
            C.rect(job, (cx - bw / 2, sc(tot), bw, plot_bot - sc(tot)), GREEN, 'wf', 'fill')
            C.text(job, _fmt(tot, f), cx, sc(tot) - 2 - lift, s_val.but(bold=True), align='c', valign='baseline',
                   key='bval')
            rx, ry = max(bw, C.text_width(_fmt(tot, f), s_val)) / 2 + 6, 7.0
            C.oval(job, (cx - rx, sc(tot) - 6 - lift - ry, 2 * rx, 2 * ry), None, 'ring',
                   pen=dict(color='2DB84B', width_pt=1.5))
            total_xy = (cx + rx, sc(tot) - 6 - lift)
            total_lab = cx + C.VK['ARIAL'] * s_cat.size + C.line_pitch(s_cat)
        U.line(job, [(ax, plot_bot), (x0 + pw, plot_bot)], '595959', 0.75, key='xax')
        for k, nm in enumerate(names):
            cx = ax + slot * (k + 0.5)
            nls = U.wrap_lines(nm, s_cat, cap_len) if C.text_width(nm, s_cat) > cap_len else [nm]
            pz = C.line_pitch(s_cat)
            for j_, l_ in enumerate(nls):
                C.text(job, l_, cx + C.VK['ARIAL'] * s_cat.size + (j_ - (len(nls) - 1) / 2.0) * pz,
                       plot_bot + 4 + C.text_width(l_, s_cat), s_cat, align='l', valign='baseline', angle=-90, key='cat')
        if p.get('note'):
            lines = U.wrap_lines(p['note'], _st(job, 7.5, bold=True, italic=True, color='F09A28'), pw * 0.6)
            C.text_lines(job, lines, ax + (x0 + pw - ax) * 0.6, plot_top - 4, _st(job, 7.5, bold=True, italic=True,
                         color='F09A28'), align='c', valign='top', key='note')
    # ---------------------------------------------------------------- impact logic
    L = spec.get('logic')
    if L:
        y0 = H - logic_h + 6
        cy = y0 + (logic_h - 6) / 2 + 2
        s_lg = _st(job, 12.5, bold=True, color=WHITE)
        bxw = lw if A else W * 0.17
        C.rect(job, (0, y0 + 2, bxw, logic_h - 6), '5DAF83', 'logic', 'fill')
        C.text(job, spec.get('logic_label', 'Impact logic:'), bxw / 2, cy, s_lg, align='c', valign='middle',
               key='logic')
        s_term = _st(job, 11.5, bold=True)
        terms = [t for t in L]
        avail = W - bxw - 10
        widths = []
        for t in terms:
            if t.get('op'):
                widths.append(22.0)
            elif t.get('result'):
                widths.append(avail * 0.24)
            else:
                widths.append(avail * 0.2)
        k = avail / sum(widths)
        x = bxw + 10
        for t, w in zip(terms, widths):
            w *= k
            mx = x + w / 2
            op = t.get('op')
            if op == 'arrow':
                U.P(job, [(x + 2, cy - 4), (x + w - 10, cy - 4), (x + w - 10, cy - 9), (x + w - 1, cy), (x + w - 10, cy + 9),
                          (x + w - 10, cy + 4), (x + 2, cy + 4)], fill='E6E6E6', line='7F7F7F', lw=0.75, key='op')
            elif op == 'x':
                for sgn in (-1, 1):
                    U.line(job, [(mx - 7, cy - 7 * sgn), (mx + 7, cy + 7 * sgn)], '8C8C8C', 4.0, key='op')
            elif op == '=':
                for dy in (-4, 4):
                    U.rbox(job, (mx - 9, cy + dy - 2.2, 18, 4.4), 'D9D9D9', '7F7F7F', 0, 0.75, key='op')
            else:
                col = {'orange': ORANGE, 'green': '2DB84B'}.get(t.get('color'), t.get('color') or '000000')
                if t.get('result'):
                    C.oval(job, (x, y0, w, logic_h - 4), None, 'res', pen=dict(color='2DB84B', width_pt=2.0))
                    ss = s_term.but(color='2DB84B', italic=True)
                else:
                    ss = s_term.but(color=col)
                lines, ss = U.fit_lines(t['text'], ss, w - (14 if t.get('result') else 4), 7, 3)
                C.text_lines(job, lines, mx, cy, ss, align='c', valign='middle', key='term')
                if t.get('tag'):
                    _tag_circle(job, x + 4, y0 - 2, 7.5, t['tag'], s_tc)
                if t.get('result') and total_xy:
                    tx, ty = total_xy
                    bx_ = min(W - 3, tx + 22)
                    sx_ = min(x + w - 4, max(x + w * 0.82, total_lab + 8))   # clear of the 'Total' name above it
                    sp = U.smooth_path([(sx_, y0 + 3), (bx_, (ty + y0) * 0.55), (tx + 3, ty + 2)])
                    C.path(job, [sp], None, dict(color='2DB84B', width_pt=1.75, dash='dash'), 'curve', kind='line')
                    U.head(job, (tx + 1, ty + 1), (tx + 8, ty + 10), '2DB84B', 6, 3.5, key='curve')
            x += w


# ================================================================================================ wheel (like 21)
def _hub(job, kind, cx, top, bot, color):
    """one smooth grey silhouette for the hub, drawn as a single closed path (no loose parts)."""
    h = bot - top
    if kind == 'house':
        w = h * 0.62
        U.P(job, [(cx - w / 2, top + h * 0.42), (cx, top), (cx + w * 0.26, top + h * 0.17), (cx + w * 0.26, top + h * 0.05),
                  (cx + w * 0.38, top + h * 0.05), (cx + w * 0.38, top + h * 0.25), (cx + w / 2, top + h * 0.42),
                  (cx + w * 0.4, top + h * 0.42), (cx + w * 0.4, bot), (cx - w * 0.4, bot), (cx - w * 0.4, top + h * 0.42)],
            fill=color, key='hub')
        return
    # drop: pointed top, round base, built from two cubic Beziers and one round bottom
    r = h * 0.36
    cy = bot - r
    k = 0.5523 * r
    pts = [(cx, top), (cx + r * 0.15, top + h * 0.2), (cx + r, cy - r * 0.75), (cx + r, cy),
           (cx + r, cy + k), (cx + k, bot), (cx, bot),
           (cx - k, bot), (cx - r, cy + k), (cx - r, cy),
           (cx - r, cy - r * 0.75), (cx - r * 0.15, top + h * 0.2), (cx, top)]
    C.path(job, [dict(pts=[list(p) for p in pts], types=[0, 3, 3, 3, 3, 3, 3, 3, 3, 3, 3, 3, 3], closed=True)],
           color, None, 'hub', kind='fill')
    # a white shine stroke inside, as on a drawn drop
    U.line(job, U.arc_pts(cx, cy, r * 0.62, 195, 245, 10), 'FFFFFF', max(1.5, r * 0.09), key='hub')


def _logo(job, lg, cx, cy, s):
    """a made-up partner mark: a coloured shape with initials (each partner gets its own shape and colour)."""
    lg = lg if isinstance(lg, dict) else dict(text=str(lg))
    col, shp, t = lg.get('color', '3C6D81'), lg.get('shape', 'circle'), lg.get('text', 'AB')
    h = s / 2
    if shp == 'square':
        C.rect(job, (cx - h, cy - h * 0.8, s, s * 0.8), col, 'logo', 'fill')
    elif shp == 'diamond':
        U.P(job, [(cx - h, cy), (cx, cy - h), (cx + h, cy), (cx, cy + h)], fill=col, key='logo')
    elif shp == 'hex':
        U.P(job, [(cx + h * math.cos(math.radians(a)), cy + h * math.sin(math.radians(a))) for a in range(30, 390, 60)],
            fill=col, key='logo')
    elif shp == 'shield':
        U.P(job, [(cx - h * 0.8, cy - h * 0.85), (cx + h * 0.8, cy - h * 0.85), (cx + h * 0.8, cy + h * 0.05),
                  (cx, cy + h * 0.95), (cx - h * 0.8, cy + h * 0.05)], fill=col, key='logo')
    elif shp == 'ring':
        C.oval(job, (cx - h, cy - h, s, s), 'FFFFFF', 'logo', pen=dict(color=col, width_pt=2.2))
    else:
        C.oval(job, (cx - h, cy - h, s, s), col, 'logo')
    tc = col if shp == 'ring' else 'FFFFFF'
    st = C.TextStyle(size=max(5.0, s * 0.3), bold=True, color=tc)
    C.text(job, t, cx, cy - (h * 0.08 if shp == 'shield' else 0), st, align='c', valign='middle', key='logo')
    if lg.get('sub'):
        C.text(job, lg['sub'], cx, cy + h + 4, C.TextStyle(size=max(4.5, s * 0.16), bold=True, color=col), align='c',
               valign='middle', key='logo')


def _sector_fit(name, st, cx, ccy, r, R, b0, b1, seg_gap, top_half):
    """can the name (wrapped, type kept) sit inside the ring sector b0..b1? (same test as the drawing)"""
    import math as _m
    lo_, hi_ = min(b0, b1), max(b0, b1)

    def inside(lines_, lx_, ly_):
        w_ = max(C.text_width(l_, st) for l_ in lines_)
        h_ = len(lines_) * C.line_pitch(st)
        x0_ = lx_ - w_ / 2
        for fx_ in (0, 0.25, 0.5, 0.75, 1):
            for fy_ in (0, 0.25, 0.5, 0.75, 1):
                px_, py_ = x0_ + w_ * fx_, ly_ - h_ / 2 + h_ * fy_
                rr_ = ((px_ - cx) ** 2 + (py_ - ccy) ** 2) ** 0.5
                an_ = _m.degrees(_m.atan2(py_ - ccy, px_ - cx)) % 360
                if top_half and an_ < 90:
                    an_ += 360
                marg = _m.degrees((seg_gap / 2 + 2) / max(rr_, 1))
                if not (r + 2 <= rr_ <= R - 2 and lo_ + marg <= an_ <= hi_ - marg):
                    return False
        return True
    wmin = max(C.text_width(w_, st) for w_ in name.split()) + 1
    mid, span = (b0 + b1) / 2, b1 - b0
    chord = lambda rad: 2 * rad * _m.sin(_m.radians(abs(span) / 2)) * 0.8
    for fr in sorted([0.3 + 0.02 * k_ for k_ in range(31)], key=lambda q: abs(q - 0.5)):
        rad = r + (R - r) * fr
        for ww in sorted({(R - r) * 0.95, chord(rad), (R - r) * 0.75, (R - r) * 0.6, (R - r) * 0.5, wmin}, reverse=True):
            ls_ = U.wrap_lines(name, st, max(ww, wmin))
            for da in sorted([0.05 * k_ for k_ in range(-6, 7)], key=abs):
                a = _m.radians(mid + span * da)
                if inside(ls_, cx + rad * _m.cos(a), ccy + rad * _m.sin(a)):
                    return True
    return False


def draw_wheel(job, spec):
    """A split ring: the top half (one colour) and the bottom half (another) pulled apart, each cut into segments by
    white gaps, with a large white line icon and a white label; one grey silhouette in the hub; a dark header bar and
    an italic note for each half that run from the page edge to the ring edge; grey callout boxes, each with its own
    partner mark, joined by dashed leaders to their segments.
    halves [{name, note, segments [{name, icon}], color?, head?}], hub, callouts [{text, segment, slot, logo}]."""
    # many callouts (more than five) take the whole width of a wide box, so each gets its own place at the sides
    asp_ = spec.get('aspect') or (max(1.73, min(2.5, job.w_pt / max(job.h_pt, 1))) if len(spec.get('callouts', [])) > 5
                                  else 1.73)
    job = U.frame(job, asp_, stretch=spec.get('stretch', 1.0))
    W, H = job.w_pt, job.h_pt
    top, bot = spec['halves'][0], spec['halves'][1]
    c_top, c_bot = top.get('color', '8EC5A0'), bot.get('color', '79A1B3')
    h_top, h_bot = top.get('head', '177A56'), bot.get('head', '3C6D81')
    R = H * spec.get('r_out', 0.41)
    r = R * spec.get('r_in', 0.5)
    gap = H * 0.07
    cx = W * spec.get('cx', 0.508)
    cy_t = H * 0.51 - gap / 2
    cy_b = cy_t + gap
    s_seg = _st(job, 10, color=WHITE)
    # when a half is crowded (4+ segments) or a name does not fit its sector, the wheel is laid out again with a
    # smaller hub and then a larger ring (as tall as the box allows); type never shrinks
    sg_ = spec.get('seg_gap', 2.6)

    def _all_fit(R_, r_, cyt_, cyb_):
        for half, ccy_, a0_, a1_ in ((top, cyt_, 180, 360), (bot, cyb_, 0, 180)):
            nn = len(half['segments'])
            sp_ = (a1_ - a0_) / nn
            order_ = range(nn) if a0_ == 180 else range(nn - 1, -1, -1)
            for j_, k_ in enumerate(order_):
                if not _sector_fit(half['segments'][j_]['name'], s_seg, cx, ccy_, r_, R_, a0_ + sp_ * k_,
                                   a0_ + sp_ * (k_ + 1), sg_, ccy_ == cyt_):
                    return half['segments'][j_]['name']
        return None
    crowded = max(len(top['segments']), len(bot['segments'])) >= 4
    cands = [(spec.get('r_out', 0.41), spec.get('r_in', 0.5)), (0.41, 0.44), (0.43, 0.42), (0.445, 0.38),
             (0.455, 0.34)]
    if crowded:
        cands = cands[1:] + cands[:1]
    bad = None
    for ro_, ri_ in cands:
        R_ = H * ro_
        cyt_ = max(H * 0.51 - gap / 2, R_ * 0.99 + 2)          # the ring stays inside the box
        cyb_ = cyt_ + gap
        if cyb_ + R_ > H - 1:
            continue
        bad = _all_fit(R_, R_ * ri_, cyt_, cyb_)
        if bad is None:
            R, r, cy_t, cy_b = R_, R_ * ri_, cyt_, cyb_
            break
    else:
        Rm, rm = H * 0.455, H * 0.455 * 0.34
        nseg = max(len(top['segments']), len(bot['segments']))
        chord_ = 2 * (Rm + rm) / 2 * math.sin(math.radians(180.0 / nseg / 2)) * 0.8
        need_ = len(U.wrap_lines(bad, s_seg, chord_)) if bad else 0
        holds_ = int((Rm - rm - 8) * 0.55 / C.line_pitch(s_seg))   # the wedge narrows inwards: about half its depth holds full lines
        raise ValueError('wheel: %r needs %d lines in its segment, and the segment holds %d at the form type size '
                         'even with the largest ring the box allows; shorten it or use fewer segments in that half'
                         % (bad, need_, holds_))
    s_hd = _st(job, 11.5, bold=True, color=WHITE)
    s_co = _st(job, 11)
    seg_gap = spec.get('seg_gap', 2.6)

    def ept(ccy, rad, ang):
        a = math.radians(ang)
        return cx + rad * math.cos(a), ccy + rad * math.sin(a)

    def edge_x(ccy, y, side):
        dy = abs(y - ccy)
        dx = math.sqrt(max(0.0, R * R - dy * dy))
        return cx - dx if side < 0 else cx + dx
    # header bars: rectangle from the page edge whose inner end follows the ring's outer edge
    bh = H * 0.07
    ht0 = cy_t - R * 0.97
    ys = [ht0 + bh * t / 12 for t in range(13)]
    U.P(job, [(0, ht0)] + [(edge_x(cy_t, y, -1) + 0.5, y) for y in ys] + [(0, ht0 + bh)], fill=h_top, key='head')
    C.text(job, top['name'], 9, ht0 + bh / 2, s_hd, align='l', valign='middle', key='head')
    hb0 = cy_b - bh * 0.05
    ys = [hb0 + bh * t / 12 for t in range(13)]
    U.P(job, [(W, hb0)] + [(edge_x(cy_b, max(y, cy_b), 1) - 0.5, y) for y in ys] + [(W, hb0 + bh)], fill=h_bot, key='head')
    C.text(job, bot['name'], W - 7, hb0 + bh / 2, s_hd, align='r', valign='middle', key='head')
    s_nt = _st(job, 10.5, italic=True, color=h_top)
    lines = U.wrap_lines(top.get('note', ''), s_nt, cx - R - 22)
    C.text_lines(job, lines, 9, ht0 + bh + 6, s_nt, align='l', valign='top', key='note')
    notes_ = []                                   # the notes' boxes: no leader runs through them
    if top.get('note'):
        notes_.append((9 - 2, ht0 + bh + 4, 9 + max(C.text_width(l_, s_nt) for l_ in lines) + 2,
                       ht0 + bh + 8 + len(lines) * C.line_pitch(s_nt)))
    s_nb = s_nt.but(color=h_bot)
    lines = U.wrap_lines(bot.get('note', ''), s_nb, W - cx - R * 0.98 - 2)
    C.text_lines(job, lines, W - 3, hb0 + bh + 5, s_nb, align='r', valign='top', key='note')
    if bot.get('note'):
        notes_.append((W - 3 - max(C.text_width(l_, s_nb) for l_ in lines) - 2, hb0 + bh + 3, W,
                       hb0 + bh + 7 + len(lines) * C.line_pitch(s_nb)))
    segs = []
    for half, ccy, a0, a1, col in ((top, cy_t, 180, 360, c_top), (bot, cy_b, 0, 180, c_bot)):
        ss = half['segments']
        n = len(ss)
        span = (a1 - a0) / n
        order = range(n) if a0 == 180 else range(n - 1, -1, -1)      # bottom half runs left to right too
        for j, k in enumerate(order):
            b0, b1 = a0 + span * k, a0 + span * (k + 1)
            m = 40
            pts = [ept(ccy, R, b0 + (b1 - b0) * t / m) for t in range(m + 1)] + \
                  [ept(ccy, r, b1 - (b1 - b0) * t / m) for t in range(m + 1)]
            U.P(job, pts, fill=col, key='seg')
            segs.append((ss[j], ccy, b0, b1, col))
    # white gaps between segments (drawn over the ring, so nothing behind shows through)
    for sg, ccy, b0, b1, col in segs:
        for a in (b0, b1):
            if a % 180 == 0:
                continue
            U.line(job, [ept(ccy, r - 1, a), ept(ccy, R + 1, a)], WHITE, seg_gap, key='gap')
    isz = spec.get('icon_pt', min(R * 0.31, (R - r) * 0.62))
    slabs = []                                   # the segment labels' boxes (callout leaders keep clear of them)
    for k, (sg, ccy, b0, b1, col) in enumerate(segs):
        mid, span = (b0 + b1) / 2, b1 - b0
        lines = U.wrap_lines(sg['name'], s_seg, (R - r) * 0.95)
        lh = len(lines) * C.line_pitch(s_seg)
        if ccy == cy_t and abs(mid - 270) < 25:
            ix, iy = ept(ccy, r + (R - r) * 0.66, mid)
            lx, ly = ept(ccy, r + (R - r) * 0.3, mid)
            ly = max(ly, iy + isz * 0.55 + lh / 2 + 2)
            al = 'c'
        elif ccy == cy_t:
            side = -1 if mid < 270 else 1
            lx = cx + side * (r + (R - r) * 0.5)
            ly = ccy - 5 - lh / 2
            ix, iy = ept(ccy, r + (R - r) * 0.6, mid + side * span * 0.08)
            iy = min(iy, ly - lh / 2 - isz * 0.62)
            al = 'c'
        elif len(bot['segments']) != 2:
            lx, ly = ept(ccy, r + (R - r) * 0.26, mid)
            ly = max(ly, ccy + 4 + lh / 2)
            ix, iy = ept(ccy, r + (R - r) * 0.64, mid)
            al = 'c'
        else:
            lean = 1 if mid < 90 else -1
            ix, iy = ept(ccy, r + (R - r) * 0.6, mid - lean * span * 0.12)
            ly = ccy + R * 0.66
            if lean > 0:
                lx, al = cx + seg_gap + 5, 'l'
            else:
                lx, al = cx - seg_gap - 5, 'r'
            iy = min(iy, ly - lh / 2 - isz * 0.6)
        # the label must sit inside its own segment: if the form's place does not hold it, the label moves to the
        # place in the segment (and the wrap width) that does, keeping clear of the white gaps
        def _inside(lines_, lx_, ly_, al_, st_=s_seg):
            w_ = max(C.text_width(l_, st_) for l_ in lines_)
            h_ = len(lines_) * C.line_pitch(st_)
            x0_ = lx_ - w_ / 2 if al_ == 'c' else (lx_ if al_ == 'l' else lx_ - w_)
            lo_, hi_ = min(b0, b1), max(b0, b1)
            for fx_ in (0, 0.25, 0.5, 0.75, 1):
                for fy_ in (0, 0.25, 0.5, 0.75, 1):
                    px_, py_ = x0_ + w_ * fx_, ly_ - h_ / 2 + h_ * fy_
                    rr_ = ((px_ - cx) ** 2 + (py_ - ccy) ** 2) ** 0.5
                    an_ = math.degrees(math.atan2(py_ - ccy, px_ - cx)) % 360
                    if ccy == cy_t and an_ < 90:
                        an_ += 360
                    marg = math.degrees((seg_gap / 2 + 2) / max(rr_, 1))
                    if not (r + 2 <= rr_ <= R - 2 and lo_ + marg <= an_ <= hi_ - marg):
                        return False
            return True
        st_lab = s_seg
        if not _inside(lines, lx, ly, al):
            found = None
            chord = lambda rad: 2 * rad * math.sin(math.radians(abs(b1 - b0) / 2)) * 0.8
            for z_ in (s_seg.size,):              # type never shrinks: wrap narrower, down to one word a line
                st_ = s_seg.but(size=z_)
                wmin = max(C.text_width(w_, st_) for w_ in sg['name'].split()) + 1
                for fr in sorted([0.3 + 0.02 * k_ for k_ in range(31)], key=lambda q: abs(q - 0.5)):
                    rad = r + (R - r) * fr
                    for ww in sorted({(R - r) * 0.95, chord(rad), (R - r) * 0.75, (R - r) * 0.6, (R - r) * 0.5,
                                      wmin}, reverse=True):
                        ls_ = U.wrap_lines(sg['name'], st_, max(ww, wmin))
                        for da in sorted([0.05 * k_ for k_ in range(-6, 7)], key=abs):   # along the arc as well
                            qx, qy = ept(ccy, rad, mid + span * da)
                            if _inside(ls_, qx, qy, 'c', st_):
                                found = (ls_, qx, qy, st_)
                                break
                        if found:
                            break
                    if found:
                        break
                if found:
                    break
            if not found:
                raise ValueError('wheel: the segment name %r does not fit its segment even one word a line; '
                                 'shorten its longest words (or use fewer segments in that half) [r=%.0f R=%.0f span=%.0f word=%.0f]' % (sg['name'], r, R, b1 - b0, wmin))
            lines, lx, ly, al, st_lab = found[0], found[1], found[2], 'c', found[3]
            lh = len(lines) * C.line_pitch(st_lab)
        # the icon never sits on its label: it steps away from the label (and shrinks a little) until 3 pt clear
        lw_ = max(C.text_width(l_, st_lab) for l_ in lines) if lines else 0
        lx0 = lx - lw_ / 2 if al == 'c' else (lx if al == 'l' else lx - lw_)
        lrect = (lx0 - 3, ly - lh / 2 - 3, lx0 + lw_ + 3, ly + lh / 2 + 3)
        slabs.append(lrect)
        dx_, dy_ = ix - (lrect[0] + lrect[2]) / 2, iy - (lrect[1] + lrect[3]) / 2
        dn = (dx_ * dx_ + dy_ * dy_) ** 0.5 or 1.0
        dx_, dy_ = dx_ / dn, dy_ / dn
        best = None
        for f_ in (1.0, 0.85, 0.7, 0.6):
            sz_ = isz * f_
            for st in range(0, 16):
                qx, qy = ix + dx_ * 3 * st, iy + dy_ * 3 * st
                if not (qx + sz_ / 2 < lrect[0] or qx - sz_ / 2 > lrect[2] or qy + sz_ / 2 < lrect[1] or qy - sz_ / 2 > lrect[3]):
                    continue
                rr_ = ((qx - cx) ** 2 + (qy - ccy) ** 2) ** 0.5
                if r + sz_ * 0.45 <= rr_ <= R - sz_ * 0.45:
                    best = (qx, qy, sz_)
                    break
            if best:
                break
        if not best:                              # else the free outer part of the segment, along its arc
            for f_ in (0.8, 0.65, 0.5):
                sz_ = isz * f_
                for fa in (0.5, 0.3, 0.7, 0.2, 0.8):
                    qx, qy = ept(ccy, R - sz_ * 0.6, b0 + (b1 - b0) * fa)
                    if (qx + sz_ / 2 < lrect[0] or qx - sz_ / 2 > lrect[2] or qy + sz_ / 2 < lrect[1] or qy - sz_ / 2 > lrect[3]):
                        best = (qx, qy, sz_)
                        break
                if best:
                    break
        if best:
            U.icon2(job, sg.get('icon', 'plus'), best[0], best[1], best[2], WHITE, col, key='sicon')
        C.text_lines(job, lines, lx, ly, st_lab, align=al, valign='middle', key='slab')
    _hub(job, spec.get('hub', 'drop'), cx + R * 0.02, cy_t - r * 0.62, cy_b + r * 0.72, 'B1B2B1')
    # callouts
    bw, bh2 = min(W * 0.238, H * 0.41), H * 0.155          # boxes sized to the box height, not stretched
    slots = {'tr': (cx + R * 0.57, cy_t - R * 1.2), 'r': (W - bw, cy_t - R * 0.6), 'l': (0, cy_t - bh2 * 0.15),
             'bl': (cx - R * 1.82, H - bh2), 'br': (cx + R * 0.76, H - bh2), 'tl': (0, 0)}
    cos = [dict(c_) for c_ in spec.get('callouts', [])]
    # every callout gets its own place: the named slots first, then more places round the page edge (a second tier
    # top and bottom, side-middle places), none on the ring, the header bars, the notes or another callout
    cym_ = (cy_t + cy_b) / 2

    def ang(x_, y_):
        return math.degrees(math.atan2(y_ - cym_, x_ - cx)) % 360

    def rim(c_):
        sg_, ccy_, b0_, b1_, _ = segs[c_['segment']]
        return ept(ccy_, R, (b0_ + b1_) / 2)
    keep_out = list(notes_) + [(0, ht0, cx, ht0 + bh), (cx, hb0, W, hb0 + bh)]

    # each callout's own height: its words wrapped at the box width (type keeps its size)
    need_h = [max(bh2, len(U.wrap_lines(c_.get('text', ''), s_co, bw - 19 - bh2 * 0.62)) * C.line_pitch(s_co) + 8)
              for c_ in cos]

    def free(x_, y_, taken, h_=None):
        r_ = (x_, y_, x_ + bw, y_ + (h_ or bh2))
        if r_[3] > H:
            return False
        for cc_ in (cy_t, cy_b):                  # clear of the ring by 6 pt
            nx_, ny_ = min(max(cx, r_[0]), r_[2]), min(max(cc_, r_[1]), r_[3])
            if (nx_ - cx) ** 2 + (ny_ - cc_) ** 2 < (R + 6) ** 2:
                return False
        for q in keep_out + taken:
            if r_[0] < q[2] + 3 and r_[2] > q[0] - 3 and r_[1] < q[3] + 3 and r_[3] > q[1] - 3:
                return False
        return True
    named = [slots[k_] for k_ in ('tr', 'r', 'l', 'bl', 'br', 'tl')]
    grid = [(0.0, y_) for y_ in [k_ * (H - bh2) / 12 for k_ in range(13)]] +            [(W - bw, y_) for y_ in [k_ * (H - bh2) / 12 for k_ in range(13)]] +            [(x_, 0.0) for x_ in [k_ * (W - bw) / 12 for k_ in range(13)]] +            [(x_, H - bh2) for x_ in [k_ * (W - bw) / 12 for k_ in range(13)]]
    cands = [(max(0.0, min(W - bw, x_)), max(0.0, min(H - bh2, y_))) for x_, y_ in named + grid]
    order_c = sorted(range(len(cos)), key=lambda i_: abs(ang(*rim(cos[i_])) - 270) % 360)
    taken, placed_xy = [], {}

    def place_cost(c_, xy):
        qx, qy = rim(c_)
        bx_, by_ = xy[0] + bw / 2, xy[1] + bh2 / 2
        da_ = abs(ang(bx_, by_) - ang(qx, qy)) % 360
        return min(da_, 360 - da_) * 50 + ((bx_ - qx) ** 2 + (by_ - qy) ** 2) ** 0.5 + (0 if xy in named[:5] else 40)
    for i_ in order_c:
        c_ = cos[i_]
        opts = [xy for xy in cands if free(xy[0], xy[1], taken, need_h[i_])]
        if not opts:
            raise ValueError('wheel: no free place for the callout %r (%d callouts round one wheel); use fewer callouts '
                             'or shorter ones' % (c_.get('text', '')[:40], len(cos)))
        xy = min(opts, key=lambda q: place_cost(c_, q))
        placed_xy[i_] = xy
        taken.append((xy[0], xy[1], xy[0] + bw, xy[1] + need_h[i_]))
    # two callouts on one side swap places when that brings each nearer its own segment
    for _ in range(3):
        for a_ in range(len(cos)):
            for b_ in range(a_ + 1, len(cos)):
                ca, cb = placed_xy[a_], placed_xy[b_]
                if place_cost(cos[a_], cb) + place_cost(cos[b_], ca) < place_cost(cos[a_], ca) + place_cost(cos[b_], cb) - 1:
                    rest = [(placed_xy[k_][0], placed_xy[k_][1], placed_xy[k_][0] + bw, placed_xy[k_][1] + need_h[k_])
                            for k_ in range(len(cos)) if k_ not in (a_, b_)]
                    if free(cb[0], cb[1], rest, need_h[a_]) and free(ca[0], ca[1], rest, need_h[b_]):
                        placed_xy[a_], placed_xy[b_] = cb, ca
    for i_, c_ in enumerate(cos):
        c_['_xy'] = placed_xy[i_]
    boxes_ = []
    for co in cos:
        sx, sy = co['_xy']
        sx, sy = max(0.0, min(W - bw, sx)), max(0.0, min(H - bh2, sy))
        # a callout never sits on the ring: it moves out sideways until its nearest corner clears the ring by 6 pt
        side = -1 if sx + bw / 2 < cx else 1
        for _ in range(60):
            hit = False
            for ccy in (cy_t, cy_b):
                nx, ny = min(max(cx, sx), sx + bw), min(max(ccy, sy), sy + bh2)
                if (nx - cx) ** 2 + (ny - ccy) ** 2 < (R + 6) ** 2 and ((ccy == cy_t and ny <= ccy) or (ccy == cy_b and ny >= ccy)):
                    hit = True
            if not hit:
                break
            nsx = sx + side * 3
            if nsx < 0 or nsx + bw > W:
                break
            sx = nsx
        ls = bh2 * 0.62
        tx0 = sx + 14 + ls
        lines, lst = U.wrap_lines(co['text'], s_co, sx + bw - 5 - tx0), s_co   # type keeps its size: the box grows
        bw_old = bw
        if len(lines) > 3:                        # a long note widens its box first (towards the page edge),
            nbw = min(W * 0.32, bw * 1.3)         # when the wider box stays clear of the ring and everything else
            nsx = sx if sx + bw / 2 > cx else max(0.0, sx - (nbw - bw))
            nsx = min(nsx, W - nbw)
            r_ = (nsx, sy, nsx + nbw, sy + bh2)
            ok_ = all((min(max(cx, r_[0]), r_[2]) - cx) ** 2 + (min(max(cc_, r_[1]), r_[3]) - cc_) ** 2 >= (R + 6) ** 2
                      for cc_ in (cy_t, cy_b))
            ok_ = ok_ and not any(r_[0] < q[2] + 3 and r_[2] > q[0] - 3 and r_[1] < q[3] + 3 and r_[3] > q[1] - 3
                                  for q in keep_out + [t_ for t_ in taken if abs(t_[0] - co['_xy'][0]) > 0.5 or abs(t_[1] - co['_xy'][1]) > 0.5])
            if ok_:
                bw, sx = nbw, nsx
                tx0 = sx + 14 + ls
                lines = U.wrap_lines(co['text'], s_co, sx + bw - 5 - tx0)
        bh_ = max(bh2, len(lines) * C.line_pitch(lst) + 8)
        sy = max(0.0, min(sy, H - bh_))
        U.rbox(job, (sx, sy, bw, bh_), 'E3E3E3', None, 0, key='co')
        own_box = (sx - 1, sy - 1, sx + bw + 1, sy + bh_ + 1)
        _logo(job, co.get('logo', {}), sx + 8 + ls / 2, sy + bh_ / 2, ls)
        C.text_lines(job, lines, (tx0 + sx + bw - 4) / 2, sy + bh_ / 2, lst, align='c', valign='middle', key='co')
        bh2_keep, bh2 = bh2, bh_
        sg, ccy, b0, b1, _c = segs[co['segment']]
        px, py = ept(ccy, R + 3, (b0 + b1) / 2 + co.get('turn', 0))
        # the leader lands on the part of its segment's rim nearest the box, so it never crosses the wheel
        bcx, bcy = sx + bw / 2, sy + bh2 / 2
        if co.get('turn') is None:
            cands = [ept(ccy, R + 3, b0 + (b1 - b0) * f_) for f_ in (0.15, 0.3, 0.5, 0.7, 0.85)]
            px, py = min(cands, key=lambda q: (q[0] - bcx) ** 2 + (q[1] - bcy) ** 2)
        if sx > px:
            ex = sx
        elif sx + bw < px:
            ex = sx + bw
        else:
            ex = px
        ey = min(max(py, sy + 6), sy + bh2 - 6)
        if ex == px:
            ey = sy + bh2 if sy + bh2 < py else sy
        def _hits(px_, py_, ex_, ey_):
            # how badly a leader run collides: points over the wheel (other than at its own rim) and over text
            n_ = 0
            for k in range(0, 21):
                t = k / 20.0
                qx, qy = ex_ + (px_ - ex_) * t, ey_ + (py_ - ey_) * t
                if t < 0.9 and any(((qx - cx) ** 2 + (qy - cc_) ** 2) ** 0.5 < R + 1 and
                                   (qy - (cy_t + cy_b) / 2) * (cc_ - (cy_t + cy_b) / 2) > 0 for cc_ in (cy_t, cy_b)):
                    n_ += 1
                if any(q[0] <= qx <= q[2] and q[1] <= qy <= q[3] for q in slabs + notes_ + boxes_):
                    n_ += 3
            return n_
        if _hits(px, py, ex, ey):                 # the leader lands elsewhere on its segment's rim, or leaves the
            starts = [(ex, ey), (sx + 6, sy), (sx + bw - 6, sy), (sx + 6, sy + bh2), (sx + bw - 6, sy + bh2),
                      (sx, sy + bh2 / 2), (sx + bw, sy + bh2 / 2)]          # box from another side: fewest crossings
            best_l = (_hits(px, py, ex, ey), px, py, ex, ey)
            for f_ in (0.5, 0.1, 0.2, 0.3, 0.4, 0.6, 0.7, 0.8, 0.9):
                qx, qy = ept(ccy, R + 3, b0 + (b1 - b0) * f_)
                for sx_, sy_ in starts:
                    h_ = _hits(qx, qy, sx_, sy_)
                    if h_ < best_l[0]:
                        best_l = (h_, qx, qy, sx_, sy_)
            px, py, ex, ey = best_l[1:]
        U.line(job, [(ex, ey), (px, py)], '7F7F7F', 0.75, 'dash', key='leader')
        boxes_.append(own_box)
        bh2, bw = bh2_keep, bw_old


DRAW = {'impact_chain': draw_impact_chain, 'wheel': draw_wheel}
