"""F5 kinds, part 1: ecosystem (like 9), funnel_steps (like 10), value_chain (like 14)."""
import math

import common as C
import like_f5_util as U

WHITE, INK, GREY = 'FFFFFF', '000000', '595959'


def _st(job, size, **kw):
    return job.font().but(size=size, **kw)


# ================================================================================================ ecosystem (like 9)
def _anchor(r, side, frac, m):
    """point on side l|r|t|b of rect r at frac along it, pushed m pt out; corners tl|tr|bl|br."""
    x, y, w, h = r
    if side in ('tl', 'tr', 'bl', 'br'):
        px = x + (w if side[1] == 'r' else 0)
        py = y + (h if side[0] == 'b' else 0)
        dx = m * 0.7 * (1 if side[1] == 'r' else -1)
        dy = m * 0.7 * (1 if side[0] == 'b' else -1)
        return px + dx, py + dy
    if side == 'l':
        return x - m, y + h * frac
    if side == 'r':
        return x + w + m, y + h * frac
    if side == 't':
        return x + w * frac, y - m
    return x + w * frac, y + h + m


def draw_ecosystem(job, spec):
    """Actors as rounded boxes (about 2.9 : 1) on a loose grid, joined by straight two-headed block arrows that start
    and stop a few points off the box edges, a pair of vertical arrows (one two-headed, one single) between stacked
    boxes, thin arrows to a white end-user box, short two-headed stub arrows in the gaps and thick curved loop arrows
    with a dark-to-light gradient.
    nodes [{id, name, note, italic?, col, row, plain?, w?, h?, align?}]
    links [{from, to, style: block|thin|pair, a: [side, frac], b: [side, frac], both?, fracs?, dir?}]
    stubs [{node, side, frac, angle, len, both?}]   loops [{node, corner: tl|br|tr|bl}]"""
    job = U.frame(job, spec.get('aspect', 2.42), stretch=spec.get('stretch', 1.2))
    W, H = job.w_pt, job.h_pt
    box_c, arr_c = spec.get('color', '3DAC92'), spec.get('arrow_color', '2DB87A')
    dark = spec.get('loop_dark', '1E7A50')
    nodes = spec['nodes']
    ncol = int(max(n['col'] for n in nodes)) + 1
    nrow = int(max(n['row'] for n in nodes)) + 1
    bw = W * spec.get('box_w', 0.257)
    bh = bw / spec.get('box_ratio', 2.9)
    loops = spec.get('loops', [])
    top = H * 0.1 if any(l.get('corner', 'tl')[0] == 't' for l in loops) else 0.0
    pitch_x = (W - bw) / max(1, ncol - 1)
    pitch_y = (H - top - bh) / max(1, nrow - 1)
    fs = spec.get('font_pt', 10.0)
    sn, sb = _st(job, fs, color=WHITE), _st(job, fs, bold=True, color=WHITE)
    R = {}
    for n in nodes:
        wf = n.get('w', 1.0)
        hf = n.get('h', 0.7 if n.get('plain') else 1.0)
        x = n['col'] * pitch_x
        if n.get('align') == 'r':
            x += bw * (1 - wf)
        elif n.get('align') == 'c':
            x += bw * (1 - wf) / 2
        y = top + n['row'] * pitch_y + bh * (1 - hf) / 2
        R[n['id']] = (x, y, bw * wf, bh * hf)
    shaft, hw, hl = spec.get('shaft', 4.0), spec.get('head_w', 4.8), spec.get('head_l', 7.0)
    m = spec.get('margin', 4.0)
    for L in spec.get('links', []):
        ra, rb = R[L['from']], R[L['to']]
        sty = L.get('style', 'block')
        if sty == 'pair':
            # two vertical arrows between a box and the one below it (first two-headed, second single)
            top_r, bot_r = (ra, rb) if ra[1] < rb[1] else (rb, ra)
            y0, y1 = top_r[1] + top_r[3] + m + 1, bot_r[1] - m - 1
            for k, fx in enumerate(L.get('fracs', (0.47, 0.57))):
                x = top_r[0] + top_r[2] * fx
                if k == 0:
                    U.block_arrow(job, (x, y0), (x, y1), arr_c, shaft, hw, hl, both=True, key='pair')
                elif L.get('dir', 'up') == 'up':
                    U.block_arrow(job, (x, y1 + 1.5), (x, y0), arr_c, shaft, hw, hl, key='pair')
                else:
                    U.block_arrow(job, (x, y0 - 1.5), (x, y1), arr_c, shaft, hw, hl, key='pair')
            continue
        sa, fa = L.get('a', ('r', 0.5))
        sb_, fb = L.get('b', ('l', 0.5))
        a = _anchor(ra, sa, fa, L.get('ma', m if sty != 'thin' else 9))
        b = _anchor(rb, sb_, fb, L.get('mb', m))
        if sty == 'thin':
            U.arrow(job, a, b, arr_c, lw=1.9, hl=7, hw=3.6, key='thin')
        else:
            U.block_arrow(job, a, b, arr_c, shaft, hw, hl, both=L.get('both', True), key='link2')
    for S in spec.get('stubs', []):
        r = R[S['node']]
        a = _anchor(r, S.get('side', 't'), S.get('frac', 0.5), S.get('m', m))
        ang = math.radians(S.get('angle', -90))
        ln = S.get('len', 27.0)
        b = (a[0] + ln * math.cos(ang), a[1] + ln * math.sin(ang))
        U.block_arrow(job, b, a, arr_c, shaft, hw, hl, both=S.get('both', True), key='stub')
    for n in nodes:
        x, y, w, h = R[n['id']]
        if n.get('plain'):
            U.rbox(job, (x, y, w, h), 'F9F9F9', '595959', 5, 0.75, key='tile')
            C.text(job, n['name'].upper(), x + w / 2, y + h / 2, sb.but(color=INK), align='c', valign='middle',
                   key='node')
            continue
        U.rbox(job, (x, y, w, h), box_c, None, spec.get('radius', 5.5), key='tile')     # an actor: the diagram's mark
        nl = U.wrap_lines(n['name'].upper(), sb, w - 10)
        ns = sn.but(italic=bool(n.get('italic')))
        notes = U.wrap_lines(n['note'], ns, w - 12) if n.get('note') else []
        p1, p2 = C.line_pitch(sb), C.line_pitch(ns)
        bhh = len(nl) * p1 + len(notes) * p2
        yt = y + h / 2 - bhh / 2
        C.text_lines(job, nl, x + w / 2, yt, sb, align='c', valign='top', key='node')
        if notes:
            C.text_lines(job, notes, x + w / 2, yt + len(nl) * p1, ns, align='c', valign='top', key='node')
    stops = [(0, dark), (1, arr_c)]
    for lp in loops:
        x, y, w, h = R[lp['node']]
        rr = lp.get('r', bh * 0.36)
        c = lp.get('corner', 'tl')
        th, hw2, hl2 = shaft * 1.35, hw * 1.15, hl * 1.1
        if c == 'tl':      # from beside the left edge, up and over to the right, head pointing right
            U.thick_arc(job, x - rr * 0.3, y - rr * 0.45, rr, 125, 320, arr_c, th, hw2, hl2, stops, key='loop')
        elif c == 'br':    # from beside the right edge, down and round to the left, head pointing left
            U.thick_arc(job, x + w + rr * 0.05, y + h + rr * 0.5, rr, -62, 140, arr_c, th, hw2, hl2, stops, key='loop')
        elif c == 'tr':
            U.thick_arc(job, x + w + rr * 0.3, y - rr * 0.45, rr, 55, -140, arr_c, th, hw2, hl2, stops, key='loop')
        else:
            U.thick_arc(job, x - rr * 0.05, y + h + rr * 0.5, rr, 242, 40, arr_c, th, hw2, hl2, stops, key='loop')


# ============================================================================================= funnel_steps (like 10)
def draw_funnel_steps(job, spec):
    """Panels of falling columns (one per group), each under a small flag and a green group name. The first column
    carries a dark cap (the 'no' share) with a dark tag and white text; grey elbow arrows run from inside each column
    to the top of the next, a 'yes' word over the elbow and the step ratio in blue by the head; values sit inside the
    columns (lit ones larger); long question labels under a short base rule, *keyword* in green; a legend row.
    groups [{name, flag, steps [{label, value, big?}], no?}], yes_word, legend {yes, no, ratio}."""
    job = U.frame(job, spec.get('aspect', 2.43), stretch=spec.get('stretch', 1.22))
    W, H = job.w_pt, job.h_pt
    groups = spec['groups']
    G = len(groups)
    bar_c, cap_c = spec.get('bar_color', 'A0E16E'), spec.get('cap_color', '555555')
    arr_c, ratio_c, key_c = spec.get('arrow_color', '9A9A9A'), spec.get('ratio_color', '1F4E79'), spec.get('accent', '29B974')
    fs = spec.get('font_pt', 9.5)
    s9 = _st(job, fs, color='404040')
    s_lab = _st(job, fs, color='404040')
    s_key = s_lab.but(color=key_c)
    s_val, s_big = _st(job, fs - 0.5, color='404040'), _st(job, fs + 2.5, color='404040')
    s_tag = _st(job, fs - 1, color=WHITE)
    s_ratio = _st(job, fs - 0.5, color=ratio_c)
    s_name = _st(job, fs + 3.5, color=key_c)
    pgap = W * spec.get('panel_gap', 0.075)
    pw = (W - pgap * (G - 1)) / G
    nmax = max(len(g['steps']) for g in groups)
    slot = pw / nmax
    bw = C.CS.bar_width(slot) if C.CS.ACTIVE['scale'] else slot * 0.70
    lab_lines = max(len(U.rich_wrap(U.runs_from_marks(s['label'], s_lab, s_key), slot - 2))
                    for g in groups for s in g['steps'])
    leg_h = 18 if spec.get('legend') else 0
    base = H - leg_h - 8 - lab_lines * C.line_pitch(s_lab) - 5
    if spec.get('strict_funnel'):                 # data that must shrink: a growing step is an error in the data
        for g in groups:                          # (by default a growing step is drawn as it is, ratio over 100%)
            vs = [s['value'] for s in g['steps']]
            for a_, b_ in zip(vs, vs[1:]):
                if b_ > a_:
                    raise ValueError('funnel_steps: in %r a step (%g) is larger than the step before it (%g)'
                                     % (g['name'], b_, a_))
    gnl = [U.wrap_lines(g['name'], s_name, pw - 6) for g in groups]   # group names wrap to their own panel
    fh = 11.0
    name_y = fh + 6 + C.line_pitch(s_name) * (0.8 + max(len(l) for l in gnl) - 1)
    top_bar = name_y + 14
    if C.CS.ACTIVE['scale']:      # room over the tallest column for its elbow and step ratio, under the group name
        top_bar = name_y + 10 + spec.get('elbow_rise', 14.0) + C.line_pitch(s_ratio) + 4
    vmax = spec.get('max', 100.0)
    sc = lambda v: (base - top_bar) * v / vmax
    for gi, g in enumerate(groups):
        x0 = gi * (pw + pgap)
        if g.get('flag'):
            U.flag(job, g['flag'], x0, 0, fh * 1.5, fh, key='flag')
        gl = gnl[gi]
        for j_, l_ in enumerate(gl):
            C.text(job, l_, x0, name_y - (len(gl) - 1 - j_) * C.line_pitch(s_name), s_name, align='l', valign='baseline',
                   key='gname')
        placed = []                               # the yes words and step ratios already set in this panel
        steps = g['steps']
        tops = []
        for k, s in enumerate(steps):
            bx = x0 + k * slot + (slot - bw) / 2 - slot * 0.06
            h = sc(s['value'])
            C.rect(job, (bx, base - h, bw, h), bar_c, 'bar', 'fill')
            U.line(job, [(bx - slot * 0.05, base), (bx + bw + slot * 0.05, base)], 'A6A6A6', 0.75, key='base')
            tops.append((bx, base - h, h))
            sv = s_big if s.get('big') else s_val
            vy = base - h * spec.get('label_at', 0.5)
            C.text(job, '%g%%' % s['value'], bx + bw / 2, vy, sv, align='c', valign='middle', key='val')
            lw_ = slot - 2                        # no single word alone on the question's last line
            rl = U.rich_wrap(U.runs_from_marks(s['label'], s_lab, s_key), lw_)
            while len(rl) > 1 and len(rl[-1]) == 1 and lw_ > 30:
                t = U.rich_wrap(U.runs_from_marks(s['label'], s_lab, s_key), lw_ - 4)
                if len(t) > len(rl):
                    break
                lw_, rl = lw_ - 4, t
            U.rich(job, s['label'], bx + bw / 2, base + 4, lw_, s_lab, s_key, align='c', valign='top', key='lab')
        # the 'no' cap and its dark tag, drawn after the bars so the tag sits on top
        s0 = steps[0]
        if g.get('no') is not None or (spec.get('no_cap', True) and vmax - s0['value'] > 0):
            bx, by, h = tops[0]
            no = g.get('no', vmax - s0['value'])
            hc = sc(no)
            if hc > 0.05:
                C.rect(job, (bx, by - hc, bw, hc), cap_c, 'cap', 'fill')
            lbl = '%g%%' % no
            tw = C.text_width(lbl, s_tag) + 4
            th = C.line_pitch(s_tag) + 1
            cy = by - hc / 2 if hc >= th * 0.6 else by + th / 2 - 1
            U.rbox(job, (bx + bw / 2 - tw / 2, cy - th / 2, tw, th), cap_c, 'FFFFFF' if hc < th * 0.6 else None, 0,
                   0.5, key='captag')
            C.text(job, lbl, bx + bw / 2, cy, s_tag, align='c', valign='middle', key='captag')
            # the elbow leaves from over the cap and its tag, not through them
            tag_top = min(by - hc, cy - th / 2)
            tops[0] = (bx, tag_top, h + (by - tag_top))
        for k in range(len(steps) - 1):
            (ax, ay, ah), (bx2, by2, bh2) = tops[k], tops[k + 1]
            # the elbow leaves the top of one column and lands on the top of the next: it never runs inside a bar
            yh = min(ay, by2) - spec.get('elbow_rise', 14.0)
            sx, ex = ax + bw * 0.5, bx2 + bw * 0.5
            ratio = steps[k + 1].get('ratio', round(100.0 * steps[k + 1]['value'] / steps[k]['value']))
            yw, rt = spec.get('yes_word', 'Yes'), '%g%%' % ratio
            pz = C.line_pitch(s9)

            def _boxes(y_):
                out = [(ex + 6, y_ - 1 - pz, ex + 6 + C.text_width(rt, s_ratio) + 2, y_ + 2)]
                if yw:
                    w_ = C.text_width(yw, s9)
                    out.append(((sx + ex) / 2 - w_ / 2, y_ - 6 - pz, (sx + ex) / 2 + w_ / 2, y_ - 4))
                return out
            # an elbow over small columns climbs until its yes word and ratio clear the ones already set
            while yh > name_y + 12 and any(q[0] < p_[2] + 2 and q[2] > p_[0] - 2 and q[1] < p_[3] + 2 and q[3] > p_[1] - 2
                                           for q in _boxes(yh) for p_ in placed):
                yh -= 3
            placed.extend(_boxes(yh))
            U.elbow_arrow(job, [(sx, ay - 4.5), (sx, yh), (ex, yh), (ex, by2 - 0.5)], arr_c, lw=1.9, hl=5.5, hw=4.0,
                          key='elbow')
            if spec.get('yes_word', 'Yes'):
                C.text(job, spec.get('yes_word', 'Yes'), (sx + ex) / 2, yh - 6, s9, align='c', valign='baseline',
                       key='yes')
            C.text(job, rt, ex + 6, yh - 1, s_ratio, align='l', valign='bottom' if False else 'baseline',
                   key='ratio')
    lg = spec.get('legend')
    if lg:
        y = H - 7
        items = [(bar_c, lg.get('yes', 'Yes'))] + ([(cap_c, lg.get('no', 'No'))] if spec.get('no_cap', True) else [])
        tw = sum(14 + C.text_width(t, s9) + 10 for _, t in items) + C.text_width('xx %', s_ratio) + 6 + \
            C.text_width(lg.get('ratio', ''), s9)
        x = W * 0.5 - tw / 2
        for c, t in items:
            C.rect(job, (x, y - 5, 10, 10), c, 'leg', 'fill')
            C.text(job, t, x + 13, y, s9, align='l', valign='middle', key='leg')
            x += 14 + C.text_width(t, s9) + 10
        C.text(job, 'xx %', x, y, s_ratio, align='l', valign='middle', key='leg')
        x += C.text_width('xx %', s_ratio) + 6
        C.text(job, lg.get('ratio', ''), x, y, s9, align='l', valign='middle', key='leg')


# ============================================================================================= value_chain (like 14)
def draw_value_chain(job, spec):
    """Market columns: a coloured header bar, a dotted tinted panel, a ringed value circle, actor boxes with a coloured
    title strip (icon + name) and text, and thick flow arrows between columns, each with a boxed revenue label just
    above the line at its tail and an optional green note under it.
    columns [{name, color, tint, value, value_label?, actor_w?, actors [{name, icon, lines, h? (share of the room)}]}],
    flows [{from, to, at (0..1 down the actor box), label [lines], note?}], down [{col, label [lines]}]."""
    # the liked page is 2.09 wide per unit of height; a wider deck box is used in full (no empty side gutters)
    asp = spec.get('aspect') or max(2.09, min(2.6, job.w_pt / max(job.h_pt, 1)))
    job = U.frame(job, asp, stretch=spec.get('stretch', 1.02))
    W, H = job.w_pt, job.h_pt
    cols = spec['columns']
    n = len(cols)
    gap = W * 0.0105
    cw = (W - gap * (n - 1)) / n
    hh = H * 0.064
    fz = spec.get('font_pt', 10.5 if C.CS.ACTIVE['scale'] else 9.5)   # body text near the liked page's 10 pt
    s_h = _st(job, fz + 3.5, color=WHITE)
    s_t = _st(job, fz, color='262626')
    s_ab = _st(job, fz + 1.5, color=WHITE)
    s_v = _st(job, fz + 2.5, color='262626')
    s_lab = _st(job, fz, color='262626')
    s_note = _st(job, fz, color='15845F')
    py0, py1 = hh + 3, H - 1
    cr = H * 0.077
    # the ring holds its value: the value steps down to 9 pt first, then the ring grows a little (to 0.095 H)
    def _vsize(t_):                               # each ring's value sized on its own, down to 9 pt
        z_ = fz + 2.5
        while z_ > 9 and C.text_width(t_, _st(job, z_, bold=True)) > 2 * cr - 10:
            z_ -= 0.5
        return z_
    vzs = [_vsize(c['value']) for c in cols]
    cr = min(H * 0.095, max(cr, max(C.text_width(c['value'], _st(job, z_, bold=True)) for c, z_ in zip(cols, vzs)) / 2 + 5))
    cyc = H * 0.169
    ab_top = H * 0.27
    ab_bot = py1 - 4
    geo = []
    for i, c in enumerate(cols):
        x = i * (cw + gap)
        C.rect(job, (x, 0, cw, hh), c['color'], 'head', 'fill')
        C.text(job, c['name'], x + cw / 2, hh / 2, s_h, align='c', valign='middle', key='head')
        U.rbox(job, (x, py0, cw, py1 - py0), c.get('tint', 'E8E8E8'), 'A6A6A6', 0, 0.75, dash='dot', key='panel')
        ccx = x + cw * (0.5 if not c.get('value_label') else 0.497)
        C.oval(job, (ccx - cr, cyc - cr, 2 * cr, 2 * cr), WHITE if c.get('ring_white', False) else None, 'ring',
               pen=dict(color=c.get('ring', c['color']), width_pt=2.4))
        C.text(job, c['value'], ccx, cyc, _st(job, vzs[i], color=c.get('value_color', '262626')), align='c', valign='middle',
               key='val')
        if c.get('value_label'):
            lines = U.wrap_lines(c['value_label'], s_t, ccx - cr - x - 22)
            C.text_lines(job, lines, x + cw * 0.12, cyc, s_t, align='l', valign='middle', key='vlab')
        actors = c.get('actors', [])
        aw = cw * c.get('actor_w', 0.51 if i < n - 1 else 0.97)
        ax = x + (cw * 0.018 if i < n - 1 else (cw - aw) / 2)
        y = ab_top
        agap = c.get('actor_gap', H * 0.11)
        room = ab_bot - ab_top - (len(actors) - 1) * agap
        rects = []
        for k, a in enumerate(actors):
            if k == len(actors) - 1:
                ah = ab_bot - y
            else:
                hv = a.get('h', 1.0 / len(actors))
                ah = room * hv if hv <= 1 else hv
            U.rbox(job, (ax, y, aw, ah), a.get('fill', c.get('box_fill', c.get('tint'))), c.get('box_line', c['color']),
                   0, 1.25, key='actor')
            sh_ = H * 0.064
            C.rect(job, (ax, y, aw, sh_), c.get('strip', c['color']), 'strip', 'fill')
            tw = C.text_width(a['name'], s_ab)
            isz = sh_ * 0.62
            tx = ax + aw / 2 - tw / 2 + isz * 0.6
            U.icon2(job, a.get('icon', 'globe'), tx - isz * 0.85, y + sh_ / 2, isz, WHITE, c.get('strip', c['color']),
                   key='aicon')
            C.text(job, a['name'], tx, y + sh_ / 2, s_ab, align='l', valign='middle', key='aname')
            ty = y + sh_ + 4
            for para in a.get('lines', []):
                if isinstance(para, list):
                    ty += U.bullets(job, para, ax + 9, ty, aw - 14, s_t, gap=0, indent=8, key='abul')
                elif para == '':
                    ty += C.line_pitch(s_t) * 0.9
                else:
                    ls = U.wrap_lines(para, s_t, aw - 11)
                    C.text_lines(job, ls, ax + 5, ty, s_t, align='l', valign='top', key='atext')
                    ty += len(ls) * C.line_pitch(s_t)
            rects.append((ax, y, aw, ah))
            y += ah + agap
        geo.append(dict(x=x, rects=rects, aw=aw))
    note_h = C.line_pitch(s_note) + 2
    for f in spec.get('flows', []):
        a, b = geo[f['from']], geo[f['to']]
        ra = a['rects'][f.get('actor', 0)]
        at = f.get('at', 0.5)
        if f.get('note'):
            at = min(at, (ra[3] - note_h - 1) / ra[3])
        y = ra[1] + ra[3] * at if 'y' not in f else f['y']
        x0 = ra[0] + ra[2]
        x1 = b['rects'][0][0] - 1 if b['rects'] else b['x']
        col = f.get('color', '0B3D24')
        U.line(job, [(x0, y), (x1 - 8, y)], col, 2.6, key='flow')
        U.head(job, (x1, y), (x0, y), col, 9, 5.5, key='flow')
        lines = f.get('label', [])
        if lines:
            bw = max(C.text_width(l, s_lab) for l in lines) + 8
            bh = len(lines) * C.line_pitch(s_lab) + 3
            bx = x0 + 2.5
            U.rbox(job, (bx, y - 3.5 - bh, bw, bh), WHITE, '0B3D24', 0, 0.75, key='flab')
            C.text_lines(job, lines, bx + bw / 2, y - 3.5 - bh / 2, s_lab, align='c', valign='middle', key='flab')
        if f.get('note'):
            C.text(job, f['note'], x0 + 4, y + 2.5, s_note, align='l', valign='top', key='fnote')
    for d in spec.get('down', []):
        g = geo[d['col']]
        r0, r1 = g['rects'][0], g['rects'][1]
        dx = r0[0] + r0[2] * 0.19
        dc = cols[d['col']]['color']
        U.line(job, [(dx, r0[1] + r0[3] + 1), (dx, r1[1] - 9)], dc, 2.6, key='down')
        U.head(job, (dx, r1[1] - 1), (dx, r0[1]), dc, 9, 5.5, key='down')
        lines = d.get('label', [])
        if lines:
            bw = max(C.text_width(l, s_lab) for l in lines) + 8
            bh = len(lines) * C.line_pitch(s_lab) + 3
            my = (r0[1] + r0[3] + r1[1]) / 2
            U.rbox(job, (dx + 10, my - bh / 2, bw, bh), WHITE, '0B3D24', 0, 0.75, key='dlab')
            C.text_lines(job, lines, dx + 10 + bw / 2, my, s_lab, align='c', valign='middle', key='dlab')


DRAW = {'ecosystem': draw_ecosystem, 'funnel_steps': draw_funnel_steps, 'value_chain': draw_value_chain}
