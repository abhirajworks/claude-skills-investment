"""F5 kinds, part 4: journey_matrix (likes 28, 29), process_numbers (like 40), journey_line (like 41)."""
import math

import common as C
import like_f5_util as U

WHITE, INK = 'FFFFFF', '000000'


def _st(job, size, **kw):
    return job.font().but(size=size, **kw)


# ========================================================================================= journey_matrix (28, 29)
AVATARS = [dict(bg='D7E3EC', skin='E9B99A', hair='3B2A20', top='8E3B46', long=True),
           dict(bg='E8DCC8', skin='C98E6B', hair='1E1E1E', top='2F5D7C', long=False),
           dict(bg='DDE8D5', skin='F0C7A8', hair='9C6B3C', top='5B5B5B', long=True)]


def _avatar(job, cx, cy, r, av):
    """an illustrated portrait in a round frame with a grey ring (shapes only, no picture)."""
    C.oval(job, (cx - r, cy - r, 2 * r, 2 * r), av['bg'], 'avatar')
    if av.get('long'):
        U.P(job, [(cx - r * 0.5, cy + r * 0.45)] + U.arc_pts(cx, cy - r * 0.18, r * 0.5, 180, 360, 12) +
            [(cx + r * 0.5, cy + r * 0.45)], fill=av['hair'], key='avatar')
    U.P(job, [(cx - r * 0.92, cy + r * 1.0)] + U.arc_pts(cx, cy + r * 0.82, r * 0.68, 200, 340, 12) +
        [(cx + r * 0.92, cy + r * 1.0)], fill=av['top'], key='avatar')
    C.oval(job, (cx - r * 0.33, cy - r * 0.55, r * 0.66, r * 0.8), av['skin'], 'avatar')
    U.P(job, U.arc_pts(cx, cy - r * 0.2, r * 0.36, 185, 355, 10) + [(cx + r * 0.2, cy - r * 0.42),
                                                                    (cx - r * 0.25, cy - r * 0.38)],
        fill=av['hair'], key='avatar')
    C.oval(job, (cx - r, cy - r, 2 * r, 2 * r), None, 'avatar', pen=dict(color='BFBFBF', width_pt=max(1.5, r * 0.16)))


def _even(lines):
    """a wrapped label whose last line is one lone word takes the word before it down too (no orphan line)."""
    lines = list(lines)
    if len(lines) >= 2 and len(lines[-1].split()) == 1 and len(lines[-2].split()) >= 2:
        a = lines[-2].split()
        lines[-2], lines[-1] = ' '.join(a[:-1]), a[-1] + ' ' + lines[-1]
    return lines


def _wrap_even(runs, width):
    """rich_wrap, but a last line of one lone word is pulled up: the width narrows (same line count) until the last
    line carries at least two words, as a typesetter would rewrap it."""
    base = U.rich_wrap(runs, width)
    if len(base) < 2 or len(base[-1]) > 1:
        return base
    w = width
    while w > width * 0.6:
        w -= width * 0.03
        ls = U.rich_wrap(runs, w)
        if len(ls) > len(base):
            break
        if len(ls[-1]) > 1:
            return ls
    return base


def _rule_gaps(x, y0, y1, boxes):
    """the parts of a column rule from y0 to y1 not covered by an item box (the boxes stand over the rule)."""
    cuts = sorted((by, by + bh) for bx, by, bw, bh in boxes if bx - 1 <= x <= bx + bw + 1)
    out, y = [], y0
    for c0, c1 in cuts:
        if c0 - 2 > y:
            out.append((y, c0 - 2))
        y = max(y, c1 + 2)
    if y1 > y:
        out.append((y, y1))
    return out


def draw_journey_matrix(job, spec):
    """Stage columns (green name + two-tone line icon) over swim lanes (green right-aligned lane name with a green
    bar); thin grey column rules; rounded boxes with a dark-to-light green gradient span the stages each tool covers,
    the lead phrase in bold yellow and the rest in white; optional round portrait badges on box corners.
    stages [{name, icon}], lanes [names], items [{lane, from, to, text ('*lead:* rest'), badge?}]."""
    job = U.frame(job, spec.get('aspect', 2.54), stretch=spec.get('stretch', 1.15))
    W, H = job.w_pt, job.h_pt
    green, lead = spec.get('accent', '29B974'), spec.get('lead_color', 'E6EA36')
    g0, g1 = spec.get('box_dark', '17774F'), spec.get('box_light', '1C8450')   # white words read on both ends
    ink = spec.get('icon_ink', '1D1D1B')
    stages, lanes = spec['stages'], spec['lanes']
    ns, nl = len(stages), len(lanes)
    fz = spec.get('font_pt', 10.5)
    s_stage = _st(job, fz + 3, color=green)
    s_lane = _st(job, fz + 0.5, color=green)
    s_box = _st(job, fz, color=WHITE)
    s_lead = s_box.but(color=lead, bold=True)
    lab_w = W * spec.get('label_w', 0.1)
    x0 = lab_w + W * 0.007
    cw = (W - x0) / ns
    grid_top = H * 0.2
    lp = (H - grid_top) / nl
    # lane heights follow their words: a lane whose box text needs more lines at the box type size gets more room
    # (each lane keeps at least 70% of an even share); a badge's corner is kept out of the text width
    lane_ix = {ln: i for i, ln in enumerate(lanes)}
    need = [0.0] * nl
    for it in spec['items']:
        i = lane_ix[it['lane']] if it['lane'] in lane_ix else int(it['lane'])
        bw_ = cw * (it['to'] - it['from'] + 1) - 8 - (lp * 0.72 if it.get('badge') not in (None, False) else 0)
        nlines = len(_wrap_even(U.runs_from_marks(it['text'], s_box, s_lead), bw_ - 10))
        need[i] = max(need[i], nlines * C.line_pitch(s_box) + 8)
    base = [max(n_, lp * 0.7) for n_ in need]
    k_ = (H - grid_top) / sum(base)
    LH = [b_ * k_ for b_ in base]
    LT = [grid_top + sum(LH[:i]) for i in range(nl)]
    two = {'megaphone': ('megaphone2', green, ink), 'person': ('person_bag', ink, green),
           'head': ('head_gear', green, ink), 'cart': ('cart2', green, green), 'chart': ('chart_mag', ink, green)}
    for k, sg in enumerate(stages):
        name = sg['name'] if isinstance(sg, dict) else sg
        ic = sg.get('icon', 'dot') if isinstance(sg, dict) else 'dot'
        cx = x0 + cw * (k + 0.5)
        lines, ss = U.fit_lines(name, s_stage, cw - 2, 9, 1)
        C.text(job, lines[0], cx, H * 0.03, ss, align='c', valign='middle', key='stage')
        kind, c1, c2 = two.get(ic, (ic, green, ink))
        U.icon2(job, kind, cx, H * 0.122, H * 0.112, c1, accent=c2, key='sicon')
    lane_i = {ln: i for i, ln in enumerate(lanes)}
    boxes = []
    for it in spec['items']:
        i = lane_i[it['lane']] if it['lane'] in lane_i else int(it['lane'])
        boxes.append((x0 + cw * it['from'] + 3, LT[i], cw * (it['to'] - it['from'] + 1) - 8, LH[i] - 3.5))
    for k in range(1, ns):                            # column rules run in the gaps between the item boxes
        x = x0 + cw * k - 2
        for ya, yb in _rule_gaps(x, grid_top, H, boxes):
            U.line(job, [(x, ya), (x, yb)], 'A6A6A6', 0.6, key='colrule')
    unit = spec.get('unit', spec.get('subtitle'))
    shown = any(sh.is_placeholder and sh.has_text_frame and sh.text_frame.text.strip() == str(unit or '').strip()
                for sh in job.slide.shapes)
    if unit and not shown:                            # what the grid shows, in the empty corner over the lane names
        ul, us = U.fit_lines(unit, _st(job, 10, color='595959'), lab_w - 4, 9, 3)
        C.text_lines(job, ul, lab_w - 4, grid_top * 0.5, us, align='r', valign='middle', key='head')
    lane_i = {}
    for i, ln in enumerate(lanes):
        lane_i[ln] = i
        y = LT[i]
        lines, ls = U.fit_lines(ln, s_lane, lab_w - 4, 9, 2)
        lines = _even(lines)
        C.text_lines(job, lines, lab_w - 4, y + LH[i] / 2 - 1, ls, align='r', valign='middle', key='lane')
        C.rect(job, (lab_w, y, 1.5, LH[i] - 3), green, 'lanebar', 'fill')
    for it in spec['items']:
        i = lane_i[it['lane']] if it['lane'] in lane_i else int(it['lane'])
        bx = x0 + cw * it['from'] + 3
        bw = cw * (it['to'] - it['from'] + 1) - 8
        by = LT[i]
        bh = LH[i] - 3.5
        badge = it.get('badge') is not None and it.get('badge') is not False
        rr_ = lp * 0.36
        tw_box = bw - (2 * rr_ if badge else 0)        # the words keep clear of the badge on the right corner
        sh = U.rbox(job, (bx, by, bw, bh), g1, None, 5, key='item')
        U.grad(sh, [(0, g0), (1, g1)], spec.get('grad_angle', 25))
        st_b, st_l = s_box, s_lead
        runs = U.runs_from_marks(it['text'], st_b, st_l)
        while True:
            lines = _wrap_even(runs, tw_box - 10)
            if len(lines) * C.line_pitch(st_b) <= bh - 2 or st_b.size <= 9:
                break
            st_b, st_l = st_b.but(size=st_b.size - 0.5), st_l.but(size=st_l.size - 0.5)
            runs = U.runs_from_marks(it['text'], st_b, st_l)
        U.rich_draw(job, lines, bx + tw_box / 2, by + bh / 2, 'c', 'middle', key='itext')
        if badge:
            r = rr_
            k = it['badge'] if isinstance(it['badge'], int) and not isinstance(it['badge'], bool) else 0
            _avatar(job, bx + bw + 1, by + r * 0.2, r, AVATARS[k % len(AVATARS)])


# ============================================================================================ process_numbers (40)
def _loop_mark(job, cx, cy, r, color):
    """a thick grey sprint loop: an open ring with a head, and a short tail running on to the right."""
    U.arc_arrow(job, cx, cy, r, 115, 395, color, r * 0.42, r * 0.55, r * 0.6, key='loop')
    U.line(job, [(cx, cy + r), (cx + r * 1.55, cy + r)], color, r * 0.34, key='loop')
    U.head(job, (cx + r * 1.95, cy + r), (cx, cy + r), color, r * 0.6, r * 0.42, key='loop')


def _cyc_badge(job, cx, cy, r, color):
    """grey disc with two white chasing arrows (between linked boxes)."""
    C.oval(job, (cx - r, cy - r, 2 * r, 2 * r), color, 'cyc', pen=dict(color='FFFFFF', width_pt=max(0.75, r * 0.12)))
    U.arc_arrow(job, cx, cy, r * 0.55, 200, 330, 'FFFFFF', r * 0.2, r * 0.3, r * 0.35, key='cyc')
    U.arc_arrow(job, cx, cy, r * 0.55, 20, 150, 'FFFFFF', r * 0.2, r * 0.3, r * 0.35, key='cyc')


def _person(job, x, base, h, col, seated=False, arm=None, hat=False, key='scene'):
    """white line-art person (head, torso, legs) standing on base (or seated)."""
    hr = h * 0.11
    C.oval(job, (x - hr, base - h + 0, 2 * hr, 2 * hr), col, key)
    if hat:
        U.P(job, [(x - hr * 1.3, base - h + hr * 0.7), (x - hr, base - h - hr * 0.2), (x + hr, base - h - hr * 0.2),
                  (x + hr * 1.3, base - h + hr * 0.7)], fill=col, key=key)
    tt = base - h + hr * 2.3
    tb = base - h * (0.55 if seated else 0.45)
    U.rbox(job, (x - h * 0.13, tt, h * 0.26, tb - tt), col, None, h * 0.06, key=key)
    if seated:
        U.P(job, [(x - h * 0.12, tb - 1), (x + h * 0.22, tb - 1), (x + h * 0.22, base), (x + h * 0.13, base),
                  (x + h * 0.13, tb + h * 0.09), (x - h * 0.12, tb + h * 0.09)], fill=col, key=key)
    else:
        for dx in (-0.07, 0.07):
            C.rect(job, (x + h * dx - h * 0.05, tb - 0.5, h * 0.1, base - tb + 0.5), col, key, 'fill')
    if arm == 'up':
        U.line(job, [(x + h * 0.12, tt + h * 0.05), (x + h * 0.3, tt - h * 0.12)], col, h * 0.06, key=key)
    elif arm == 'out':
        U.line(job, [(x + h * 0.12, tt + h * 0.05), (x + h * 0.38, tt + h * 0.02)], col, h * 0.06, key=key)


def _scene(job, kind, x, y, w, h, col='FFFFFF'):
    """white line-art scene inside a base slot: desks (team at a table), board (people at a pin board) or line
    (worker, assembly line with arms, and a truck when the slot is wide)."""
    base = y + h * 0.86
    ph = h * 0.66
    lw = max(0.75, h * 0.035)
    U.line(job, [(x + w * 0.04, base + lw / 2), (x + w * 0.96, base + lw / 2)], col, lw, key='scene')
    if kind == 'desks':
        ty = base - ph * 0.42
        U.line(job, [(x + w * 0.22, ty), (x + w * 0.88, ty)], col, lw * 1.2, key='scene')
        for fx in (0.3, 0.55, 0.8):
            U.line(job, [(x + w * fx, ty), (x + w * fx, base)], col, lw, key='scene')
        for fx in (0.36, 0.66):
            U.P(job, [(x + w * fx, ty - 0.5), (x + w * (fx + 0.06), ty - 0.5), (x + w * (fx + 0.075), ty - ph * 0.17),
                      (x + w * (fx + 0.015), ty - ph * 0.17)], fill=col, key='scene')
        _person(job, x + w * 0.16, base, ph, col)
        _person(job, x + w * 0.27, base, ph * 0.86, col, seated=True)
        _person(job, x + w * 0.42, base, ph, col, arm='up')
        _person(job, x + w * 0.52, base, ph * 0.86, col, seated=True)
        _person(job, x + w * 0.7, base, ph * 0.86, col, seated=True, arm='up')
        _person(job, x + w * 0.9, base, ph * 1.02, col)
        U.rbox(job, (x + w * 0.44, y + h * 0.1, w * 0.07, h * 0.14), None, col, 1, lw * 0.8, key='scene')
        U.line(job, [(x + w * 0.05, base - ph * 0.5), (x + w * 0.05, base), (x + w * 0.1, base)], col, lw, key='scene')
    elif kind == 'board':
        _person(job, x + w * 0.16, base, ph, col, hat=True, arm='out')
        _person(job, x + w * 0.33, base, ph, col)
        U.rbox(job, (x + w * 0.27, base - ph * 0.72, w * 0.12, ph * 0.3), col, None, 0, key='scene')
        for k in range(3):
            C.rect(job, (x + w * (0.285 + k * 0.032), base - ph * 0.68, w * 0.022, ph * 0.22),
                   'DADADA', 'scene', 'fill')
        _person(job, x + w * 0.5, base, ph, col)
        _person(job, x + w * 0.59, base, ph * 1.02, col, arm='up')
        bx, by, bw, bh = x + w * 0.7, y + h * 0.12, w * 0.24, h * 0.38
        U.rbox(job, (bx, by, bw, bh), None, col, 0, lw * 1.2, key='scene')
        U.line(job, [(bx + bw / 2, by), (bx + bw / 2, by + bh)], col, lw * 0.8, key='scene')
        U.line(job, [(bx + bw * 0.08, by + bh * 0.75), (bx + bw * 0.2, by + bh * 0.45), (bx + bw * 0.3, by + bh * 0.6),
                     (bx + bw * 0.42, by + bh * 0.25)], col, lw * 0.8, key='scene')
        C.oval(job, (bx + bw * 0.6, by + bh * 0.2, bw * 0.15, bw * 0.15), col, 'scene')
        U.line(job, [(bx + bw / 2, by + bh), (bx + bw / 2, base)], col, lw, key='scene')
    else:
        _person(job, x + w * 0.06, base, ph, col, hat=True)
        U.rbox(job, (x + w * 0.1, base - ph * 0.62, w * 0.035, ph * 0.62), col, None, 0, key='scene')
        U.rbox(job, (x + w * 0.095, base - ph * 0.85, w * 0.05, ph * 0.28), None, col, 0, lw, key='scene')
        trk = w > h * 4.5
        lx1 = x + w * (0.6 if trk else 0.93)
        lx0 = x + w * 0.16
        cy = base - ph * 0.42
        U.rbox(job, (lx0, cy, lx1 - lx0, ph * 0.12), col, None, ph * 0.06, key='scene')
        for k in range(int((lx1 - lx0) / (ph * 0.12))):
            C.oval(job, (lx0 + ph * 0.04 + k * ph * 0.12, cy + ph * 0.025, ph * 0.07, ph * 0.07), 'DADADA', 'scene')
        narm = 5
        for k in range(narm):
            ax = lx0 + (lx1 - lx0) * (k + 0.6) / (narm + 0.2)
            U.line(job, [(ax, cy), (ax - ph * 0.05, cy - ph * 0.25), (ax + ph * 0.07, cy - ph * 0.4),
                         (ax + ph * 0.16, cy - ph * 0.3)], col, lw * 1.3, key='scene')
            U.P(job, [(ax - ph * 0.1, cy + ph * 0.12), (ax + ph * 0.1, cy + ph * 0.12), (ax + ph * 0.06, base),
                      (ax - ph * 0.06, base)], fill=col, key='scene')
        U.rbox(job, (lx0 + (lx1 - lx0) * 0.42, y + h * 0.08, ph * 0.18, ph * 0.18), None, col, 0, lw * 0.8,
               key='scene')
        if trk:
            tx0 = x + w * 0.67
            U.rbox(job, (tx0, base - ph * 0.95, w * 0.17, ph * 0.76), col, None, 1, key='scene')
            U.P(job, [(tx0 + w * 0.175, base - ph * 0.8), (tx0 + w * 0.23, base - ph * 0.8),
                      (tx0 + w * 0.26, base - ph * 0.5), (tx0 + w * 0.26, base - ph * 0.19),
                      (tx0 + w * 0.175, base - ph * 0.19)], fill=col, key='scene')
            for fx in (0.03, 0.08, 0.22):
                C.oval(job, (tx0 + w * fx - ph * 0.1, base - ph * 0.22, ph * 0.2, ph * 0.2), 'DADADA', 'scene',
                       pen=dict(color=col, width_pt=lw))
            for k in range(2):
                U.line(job, U.arc_pts(tx0 + w * 0.23, base - ph * 0.85, ph * (0.1 + 0.08 * k), 250, 320, 6), col, lw * 0.8,
                       key='scene')


def draw_process_numbers(job, spec):
    """A light grey building (rounded top) under solar roof panels and a mast, with a lower annex holding trees;
    numbered red chevrons (group labels above, a dashed rule under each group), thick grey sprint loops on the
    chevron foot, red content per step (a bullet box, a stack of boxes in a white frame, or boxes linked by grey
    cycle badges with a wide last box that runs into the annex), base slots with white line-art scenes, and a red
    band at the foot. groups [{label, from, to}], steps [{num, title, kind: bullets|stack|flow, items, scene}], band."""
    steps = spec['steps']
    n = len(steps)
    P_ = 236.0                                  # page px per step, as on the liked page
    x_b0, x_c0 = 27.0, 38.0                     # building left, first chevron left (page px from the ground's left)
    x_b1 = x_c0 + n * P_ + 7                    # building right
    x_a1 = x_b1 + 190                           # annex right
    tot_w, tot_h = x_a1, 568.0
    job = U.frame(job, tot_w / tot_h, width=spec.get('width', 0.86))
    W, H = job.w_pt, job.h_pt
    s = W / tot_w
    X = lambda px: px * s
    Y = lambda py: py * s
    red, bld, grd, slot_c = spec.get('color', 'CC0000'), 'DCDCDC', 'E6E6E6', 'D6D6D6'
    fz = max(7.0, 15.5 * s)
    s_ch = _st(job, fz, bold=True, color=WHITE)
    s_bx = _st(job, fz, color=WHITE)
    s_bb = s_bx.but(bold=True)
    s_grp = _st(job, fz, bold=True, color=red)
    s_num = _st(job, fz * 1.25, color=WHITE)
    s_band = _st(job, fz, bold=True, color=WHITE)
    # ground band, building, annex, trees, bird
    C.rect(job, (0, Y(410), X(x_a1), Y(565) - Y(410)), grd, 'ground', 'fill')
    U.rbox(job, (X(x_b0), Y(70), X(x_b1) - X(x_b0), Y(565) - Y(70)), bld, None, Y(26), key='bld')
    C.rect(job, (X(x_b1) - 1, Y(330), X(x_a1) - X(x_b1) + 1, Y(565) - Y(330)), bld, 'annex', 'fill')
    for tx, th in ((x_b1 + 35, 70), (x_b1 + 80, 55), (x_b1 + 125, 90)):
        U.P(job, [(X(tx - th * 0.3), Y(330)), (X(tx), Y(330 - th)), (X(tx + th * 0.3), Y(330))], fill='EBEBEB', key='tree')
        U.P(job, [(X(tx - th * 0.36), Y(330 - th * 0.25)), (X(tx), Y(330 - th * 0.8)), (X(tx + th * 0.36), Y(330 - th * 0.25))],
            fill='EBEBEB', key='tree')
    bx_, by_ = X(x_b1 + 70), Y(225)
    U.line(job, [(bx_ - X(9), by_), (bx_ - X(3), by_ - Y(5)), (bx_, by_), (bx_ + X(3), by_ - Y(5)), (bx_ + X(9), by_)],
           'C8C8C8', max(0.75, X(2.2)), key='bird')
    # roof panels (three per step) on posts, and a mast at the right
    for k in range(n):
        gx = x_c0 + 37 + k * 188
        for j in range(3):
            px0 = gx + j * 47
            U.P(job, [(X(px0 + 6), Y(0)), (X(px0 + 44), Y(0)), (X(px0 + 48), Y(48)), (X(px0 + 2), Y(48))], fill='D9D9D9',
                key='roof')
        for fx in (0.33, 0.67):
            U.line(job, [(X(gx + 141 * fx), Y(48)), (X(gx + 141 * fx), Y(70))], 'D9D9D9', max(0.75, X(3)), key='roof')
    mx = X(x_b1 - 40)
    U.line(job, [(mx, Y(42)), (mx, Y(70))], 'D2D2D2', max(0.75, X(3)), key='mast')
    for k in range(2):
        U.line(job, U.arc_pts(mx, Y(42), X(7 + 6 * k), 210, 330, 8), 'D2D2D2', max(0.75, X(2.5)), key='mast')
    xs = [x_c0 + k * P_ for k in range(n)]
    cw = 222.0
    # group labels and their dashed rules
    for g in spec.get('groups', []):
        a, b = xs[g['from']], xs[g['to']] + cw
        C.text(job, g['label'], X((a + b) / 2), Y(85), s_grp, align='c', valign='middle', key='group')
    for k, sp in enumerate(steps):
        x = xs[k]
        t = 17.0
        pts = [(x, 100), (x + cw + 8 - t, 100), (x + cw + 8, 130), (x + cw + 8 - t, 160), (x, 160)]
        if k:
            pts.append((x + t, 130))
        U.P(job, [(X(a), Y(b)) for a, b in pts], fill=red, key='chev')
        lines, st_ch = U.fit_lines(sp['title'], s_ch, X(cw - 52), 9, 2)   # two lines at most: inside the chevron
        C.text_lines(job, lines, X(x + cw / 2 + 10), Y(130), st_ch, align='c', valign='middle', key='chev')
        C.oval(job, (X(x - 6), Y(92), X(30), X(30)), '333332', 'num', pen=dict(color=WHITE, width_pt=max(1.0, X(3))))
        C.text(job, str(sp.get('num', k + 1)), X(x + 9), Y(92) + X(15), s_num, align='c', valign='middle', key='num')
    for g in spec.get('groups', []):
        if g['to'] > g['from']:
            U.line(job, [(X(xs[g['from']] + 2), Y(163)), (X(xs[g['to']] + cw - 8), Y(163))], red, max(0.75, X(2.5)), 'dash',
                   key='gline')
    for k in range(n):
        for fx in (0.2, 0.46, 0.72):
            _loop_mark(job, X(xs[k] + cw * fx), Y(166), X(13), '8A8A8A')
    top, bot = 186.0, 448.0                     # the content starts under the sprint loops
    unit = spec.get('unit', spec.get('subtitle'))
    shown = any(sh.is_placeholder and sh.has_text_frame and sh.text_frame.text.strip() == str(unit or '').strip()
                for sh in job.slide.shapes)
    if unit and not shown:                      # what the page shows, in the open sky over the annex
        ul, us = U.fit_lines(unit, _st(job, 10, color='595959'), X(x_a1 - x_b1 - 16), 9, 4)
        C.text_lines(job, ul, X(x_a1), Y(100), us, align='r', valign='top', key='head')
    def _need(txt, width, st, sb):
        return len(U.rich_wrap(U.runs_from_marks(txt, st, sb), width)) * C.line_pitch(st)

    for k, sp in enumerate(steps):
        x = xs[k]
        kind = sp.get('kind', 'bullets')
        items = sp.get('items', [])
        st, sb = s_bx, s_bb
        if kind == 'bullets':
            w = 207.0
            U.rbox(job, (X(x), Y(top), X(w), Y(bot - top)), red, None, X(5), key='box')
            # the words shrink (9 pt at least) until they fit inside the box
            gp = X(5)
            while U.bullets_height(items, X(w - 26), st, gap=gp, alt=sb) > Y(bot - top) - 8 and (st.size > 9 or gp > X(1.5)):
                if st.size > 9:
                    st, sb = st.but(size=st.size - 0.5), sb.but(size=sb.size - 0.5)
                else:
                    gp -= X(0.5)                     # at 9 pt the gaps between the bullets close up next
            hgt = U.bullets_height(items, X(w - 26), st, gap=gp, alt=sb)
            U.bullets(job, items, X(x + 9), Y(top) + max(0.0, (Y(bot - top) - hgt) / 2), X(w - 18), st, gap=gp, alt=sb,
                      key='bul')
        else:
            stack = kind == 'stack'
            m = len(items)
            g = 8.0 if stack else 30.0
            ws = []
            for j in range(m):
                wide = (not stack and j == m - 1 and sp.get('wide_last') and k == n - 1)
                ws.append(210.0 if stack else ((x_a1 - 37 - x) if wide else 218.0))
            # the boxes share the height by what their words need (each keeps 60% of an even share); the words
            # shrink to 9 pt at least until every box holds them, clear of the cycle badges between the boxes
            room = Y(bot - top - g * (m - 1))
            while True:
                need = [_need(it, X(ws[j] - 16), st, sb) + Y(10) for j, it in enumerate(items)]
                if sum(max(nd, room / m * 0.6) for nd in need) <= room or st.size <= 9:
                    break
                st, sb = st.but(size=st.size - 0.5), sb.but(size=sb.size - 0.5)
            base = [max(nd, room / m * 0.6) for nd in need]
            kq = room / sum(base)
            hs = [b_ * kq / (X(1) / 1.0 if False else 1) for b_ in base]       # in slide points
            fl = max(0.75, X(3))
            x0 = x + 2
            if stack:
                U.line(job, [(X(x0 - 4), Y(top + 4)), (X(x0 - 4), Y(bot - 4))], 'F7F7F7', fl, key='frame')
                U.line(job, [(X(x0 + 210 + 4), Y(top + 4)), (X(x0 + 210 + 4), Y(bot - 4))], 'F7F7F7', fl, key='frame')
            yy = Y(top)
            for j, it in enumerate(items):
                w = ws[j]
                if stack and j:
                    U.line(job, [(X(x0 - 4), yy - Y(g / 2)), (X(x0 + w + 4), yy - Y(g / 2))], 'F7F7F7', fl, key='frame')
                U.rbox(job, (X(x0), yy, X(w), hs[j]), red, None, X(5), key='box')
                U.rich(job, it, X(x0 + w / 2), yy + hs[j] / 2, X(w - (14 if stack else 16)), st, sb,
                       key='stk' if stack else 'flow')
                if not stack and j < m - 1:
                    _cyc_badge(job, X(x + 2 + 109), yy + hs[j] + Y(g / 2), X(15), '8A8A8A')
                yy += hs[j] + Y(g)
    # base slots with white line-art scenes, then the red band
    sy0, sy1 = 450.0, 525.0
    for k, sp in enumerate(steps):
        x = xs[k]
        w = 207.0 if sp.get('kind', 'bullets') == 'bullets' else (214.0 if sp.get('kind') == 'stack' else 220.0)
        if k == n - 1 and sp.get('wide_last'):
            w = x_a1 - 37 - x
        U.rbox(job, (X(x), Y(sy0), X(w), Y(sy1 - sy0)), slot_c, 'C8C8C8', X(12), 0.5, key='slot')
        _scene(job, sp.get('scene', ('desks', 'board', 'line')[k % 3]), X(x), Y(sy0), X(w), Y(sy1 - sy0))
    bx0, bx1 = X(xs[0]), X(x_a1 - 37)
    U.rbox(job, (bx0, Y(529), bx1 - bx0, Y(33)), red, None, X(5), key='band')
    C.text(job, spec.get('band', '').upper(), (bx0 + bx1) / 2, Y(545.5), s_band, align='c', valign='middle', key='band')


# =============================================================================================== journey_line (41)
def _tan(a):
    r = math.radians(a)
    return math.cos(r), math.sin(r)


def draw_journey_line(job, spec):
    """Stage headers (line icon + name) between dashed column rules; two thin lanes with coloured side blocks (spaced
    capitals) over pale bands; one smooth dark curve built from Bezier segments with set tangents at each turn
    (horizontal at peaks and troughs, vertical where it loops back), broken by small white gaps where it crosses the
    column rules; dots on the curve (blue in the top lane, grey in the bottom one; the first a ringed person mark),
    each with a short label set off to one side.
    heading?, stages [{name, icon}], lanes [names], path [{x (stage units), y (lane units), a (tangent deg)}],
    dots [{seg, x, text, pos: l|r|t|b|tl|tr|bl|br, w?, dx?, dy?}]."""
    job = U.frame(job, spec.get('aspect', 2.62), stretch=spec.get('stretch', 1.12))
    W, H = job.w_pt, job.h_pt
    stages, lanes = spec['stages'], spec['lanes']
    cols = spec.get('lane_colors', ['1877F2', '637A86'])
    dots = spec.get('dot_colors', ['1877F2', '637A86'])
    ink = '1C2B39'
    s_hd = _st(job, 12.5, color=INK)
    s_st = _st(job, 11, color=ink)
    s_ln = _st(job, 6.5, color=WHITE)
    s_pt = _st(job, spec.get('label_pt', 7.5), color=ink)
    lab_w = W * 0.0935
    y0 = 0.0
    if spec.get('heading'):
        C.text(job, spec['heading'], 2, H * 0.04, s_hd, align='l', valign='middle', key='heading')
        y0 = H * 0.06
    hdr_h = H * 0.17
    lane_top = y0 + hdr_h
    ns, nl = len(stages), len(lanes)
    cw = (W - lab_w) / ns
    lgap = H * 0.04
    lh = (H - lane_top - lgap * (nl - 1)) / nl
    for k in range(1, ns):
        x = lab_w + cw * k
        U.line(job, [(x, y0 + H * 0.02), (x, lane_top)], 'D5DCE2', 0.75, 'dash', key='colrule')
    for i, ln in enumerate(lanes):
        y = lane_top + i * (lh + lgap)
        C.rect(job, (lab_w, y, W - lab_w, lh), 'F0F4F7', 'band', 'fill')
        C.rect(job, (0, y, lab_w, lh), cols[i % len(cols)], 'lane', 'fill')
        C.text(job, ' '.join(ln.upper()), lab_w / 2, y + lh / 2, s_ln, align='c', valign='middle', key='lane')
    for k in range(1, ns):        # the rules show again, faintly, over the bands and gaps
        x = lab_w + cw * k
        U.line(job, [(x, lane_top), (x, H)], 'DCE3E9', 0.75, 'dash', key='colrule')
    for k, sg in enumerate(stages):
        name = sg['name'] if isinstance(sg, dict) else sg
        ic = sg.get('icon', 'dot') if isinstance(sg, dict) else 'dot'
        tw = C.text_width(name, s_st)
        cx = lab_w + cw * (k + 0.5)
        U.icon2(job, ic, cx - tw / 2 - 7, y0 + hdr_h / 2, 14, ink, key='sicon')
        C.text(job, name, cx - tw / 2 + 8, y0 + hdr_h / 2, s_st, align='l', valign='middle', key='stage')

    def P2(x, y):
        i = min(int(y), nl - 1) if y >= 0 else 0
        return lab_w + cw * x, lane_top + i * (lh + lgap) + (y - i) * lh
    nodes = spec['path']
    pts = [P2(n_['x'], n_['y']) for n_ in nodes]
    segs = []
    for i in range(len(nodes) - 1):
        a, b = pts[i], pts[i + 1]
        ch = math.hypot(b[0] - a[0], b[1] - a[1])
        ta, tb = _tan(nodes[i].get('a', 0)), _tan(nodes[i + 1].get('a', 0))
        horiz_a = abs(ta[1]) < 0.05
        horiz_b = abs(tb[1]) < 0.05
        ka = 0.55 * abs(b[0] - a[0]) if horiz_a and abs(b[0] - a[0]) > 1 else ch * nodes[i].get('k', 0.42)
        kb = 0.55 * abs(b[0] - a[0]) if horiz_b and abs(b[0] - a[0]) > 1 else ch * nodes[i + 1].get('k', 0.42)
        c1 = (a[0] + ta[0] * ka, a[1] + ta[1] * ka)
        c2 = (b[0] - tb[0] * kb, b[1] - tb[1] * kb)
        segs.append((a, c1, c2, b))
    sub = dict(pts=[list(pts[0])], types=[0], closed=False)
    for a, c1, c2, b in segs:
        sub['pts'] += [list(c1), list(c2), list(b)]
        sub['types'] += [3, 3, 3]
    C.path(job, [sub], None, dict(color=ink, width_pt=1.4), 'curve', kind='line')
    # small white breaks where the curve crosses a column rule
    for a, c1, c2, b in segs:
        samp = [U.bez(a, c1, c2, b, t / 60.0) for t in range(61)]
        for k in range(1, ns):
            xr = lab_w + cw * k
            for p, q in zip(samp, samp[1:]):
                if (p[0] - xr) * (q[0] - xr) < 0:
                    f = (xr - p[0]) / (q[0] - p[0])
                    yy = p[1] + (q[1] - p[1]) * f
                    U.line(job, [(xr - 1.2, yy), (xr + 1.2, yy)], WHITE, 2.6, key='break')
    lane_mid = lane_top + lh + lgap / 2
    curve_pts = [U.bez(a, c1, c2, b, t / 80.0) for a, c1, c2, b in segs for t in range(81)]
    placed = []
    grow = s_pt.size / float(spec.get('label_pt', 7.5))   # label widths were set for the drawn size; type scale grows them

    def free(r):
        x0_, y0_, x1_, y1_ = r
        if x0_ < lab_w + 1 or x1_ > W or y0_ < lane_top - 2 or y1_ > H:
            return False
        if any(x0_ - 5 <= px <= x1_ + 5 and y0_ - 5 <= py <= y1_ + 5 for px, py in curve_pts):
            return False
        if any(x0_ - 3 < lab_w + cw * kk < x1_ + 3 for kk in range(1, ns)):     # not across a column rule
            return False
        return not any(x0_ < q[2] + 3 and q[0] < x1_ + 3 and y0_ < q[3] + 2 and q[1] < y1_ + 2 for q in placed)
    for k, d in enumerate(spec.get('dots', [])):
        a, c1, c2, b = segs[d['seg']]
        if 'x' in d:
            tx = lab_w + cw * d['x']
            best = min((abs(U.bez(a, c1, c2, b, t / 200.0)[0] - tx), t / 200.0) for t in range(201))[1]
        else:
            best = d.get('t', 0.5)
        x, y = U.bez(a, c1, c2, b, best)
        col = dots[0] if y < lane_mid else dots[1 % len(dots)]
        if d.get('start'):
            rr = 8.5
            C.oval(job, (x - rr, y - rr, 2 * rr, 2 * rr), WHITE, 'start', pen=dict(color=col, width_pt=1.1))
            U.icon(job, 'person', x, y + 0.5, 9.5, col, key='start')
        else:
            rr = 3.3
            C.oval(job, (x - rr, y - rr, 2 * rr, 2 * rr), col, 'dot')
        # every side, three gaps and four wrap widths are tried; the spot with the least trouble wins: none is
        # best (clear of the curve, the column rules, the other labels and the page edge), else the fewest hits
        order = [d.get('pos', 'r')] + [q for q in ('r', 'l', 'br', 'tr', 'bl', 'tl', 'b', 't') if q != d.get('pos', 'r')]
        w0 = d.get('w', 62) * grow
        best_, best_cost = None, 1e9
        for ww_ in (max(w0, W * 0.1), W * 0.13, w0, W * 0.08, W * 0.16):
            lines = U.wrap_lines(d.get('text', ''), s_pt, ww_)
            if not lines or not lines[0]:
                break
            bw = max(C.text_width(l, s_pt) for l in lines)
            bh = len(lines) * C.line_pitch(s_pt)
            for g in (rr + 5, rr + 12, rr + 22):
                for j, ps in enumerate(order):
                    lx = {'r': x + g, 'l': x - g - bw, 't': x - bw / 2, 'b': x - bw / 2, 'tl': x - g - bw, 'tr': x + g,
                          'bl': x - g - bw, 'br': x + g}[ps]
                    ly = {'r': y - bh / 2, 'l': y - bh / 2, 't': y - g - bh, 'b': y + g, 'tl': y - g - bh,
                          'tr': y - g - bh, 'bl': y + g, 'br': y + g}[ps]
                    x0_, y0_, x1_, y1_ = lx, ly, lx + bw, ly + bh
                    cost = 0.0
                    if x0_ < lab_w + 1 or x1_ > W or y0_ < lane_top - 2 or y1_ > H:
                        cost += 1000
                    cost += 40 * sum(1 for px, py in curve_pts if x0_ - 5 <= px <= x1_ + 5 and y0_ - 5 <= py <= y1_ + 5)
                    cost += 200 * sum(1 for kk in range(1, ns) if x0_ - 3 < lab_w + cw * kk < x1_ + 3)
                    cost += 500 * sum(1 for q in placed if x0_ < q[2] + 3 and q[0] < x1_ + 3 and y0_ < q[3] + 2
                                      and q[1] < y1_ + 2)
                    cost += j * 2 + (g - rr) * 0.5               # a small preference for the asked side, close in
                    if cost < best_cost:
                        best_cost, best_ = cost, (lines, lx, ly, (x0_, y0_, x1_, y1_))
        if not best_:
            continue
        lines, lx, ly, r_ = best_
        placed.append(r_)
        C.text_lines(job, lines, lx, ly, s_pt, align='l', valign='top', key='plab')


DRAW = {'journey_matrix': draw_journey_matrix, 'process_numbers': draw_process_numbers, 'journey_line': draw_journey_line}
