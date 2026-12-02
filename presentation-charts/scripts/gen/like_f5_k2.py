"""F5 kinds, part 2: org_chart (like 11, current vs proposed), team_of_teams (like 62), flow_hierarchy (like 72)."""
import common as C
import like_f5_util as U

WHITE, INK = 'FFFFFF', '000000'


def _st(job, size, **kw):
    return job.font().but(size=size, **kw)


# ================================================================================================ org_chart (like 11)
ORG_STYLE = {   # fill, outline, dash, text colour
    'dark': ('3C6D81', None, 'solid', WHITE),
    'mid': ('79A1B3', None, 'solid', WHITE),
    'light': ('ACC5D0', None, 'solid', INK),
    'dashed': ('D2DFE6', '3C6D81', 'dash', INK),
    'green': ('5BAC82', None, 'solid', WHITE),
    'gdash': ('BBDEC2', '5BAC82', 'dash', INK),
    'mark': (None, None, 'solid', '262626'),
    'mark_grey': (None, None, 'solid', 'A6A6A6'),
}


class _N:
    def __init__(self, d):
        self.d = d
        self.id = d['id']
        self.kids = []
        self.stack = [d]          # boxes drawn one under the other (the first is the node itself)
        self.x = 0.0              # left, units
        self.w = d.get('w', 0.45 if d.get('style', '').startswith('mark') else 1.0)
        self.tier = 0


def _tree(nodes):
    N, order = {}, []
    for d in nodes:
        if d.get('stack') and d.get('parent') in N:
            host = N[d['parent']]
            host.stack.append(d)
            N[d['id']] = host
            continue
        n = _N(d)
        N[d['id']] = n
        order.append(n)
    roots = []
    for n in order:
        p = n.d.get('parent')
        if p and p in N:
            N[p].kids.append(n)
        else:
            roots.append(n)
    return N, order, roots


def _place(n, x, gap):
    """place subtree with its left edge at x (units); returns the right extent."""
    side = n.stack[-1].get('side')
    sidew = (side.get('w', 1.0) + 0.15) if side and not side.get('float') else 0.0
    if not n.kids:
        n.x = x
        return x + n.w + sidew
    g = n.d.get('kid_gap', gap)
    cx = x
    ext = x
    for k in n.kids:
        cx += k.d.get('gap_before', 0.0)
        e = _place(k, cx, gap)
        ext = max(ext, e)
        cx = e + g
    pk = int(n.d.get('pack', 0) or 0)
    if pk:   # the first pk children sit side by side (their own teams keep the spread-out places)
        grp = n.kids[:pk]
        lo = min(m.x for k in grp for m in _walk(k))
        hi = max(m.x + m.w for k in grp for m in _walk(k))
        tw = sum(k.w for k in grp) + 0.03 * (pk - 1)
        px = (lo + hi) / 2 - tw / 2
        for k in grp:
            k.x = px
            px += k.w + 0.03
    first, last = n.kids[0], n.kids[-1]
    mid = (first.x + first.w / 2 + last.x + last.w / 2) / 2
    n.x = mid - n.w / 2
    if n.x < x:
        _shift(n, x - n.x)
    return max(ext, n.x + n.w + sidew)


def _shift(n, dx):
    n.x += dx
    for k in n.kids:
        _shift(k, dx)


def _walk(n):
    yield n
    for k in n.kids:
        yield from _walk(k)


def draw_org_chart(job, spec):
    """Side-by-side org structures (current vs proposed) under bold headers with green rules, a grey wedge between
    them, dashed groups around the working teams, P marks under the teams, a green key-change banner and a P legend.
    headers [{text, span}], trees [{span, nodes [{id, name, parent?, style, stack?, side?, noline?, note?, small?,
    w?, gap_before?, tier?, at?}], groups [{nodes|under}]}], divider, banner, legend [{text, grey?}]."""
    # the liked page is 1.83 wide per unit of height; a wider box is used in full (an org chart has no bars to
    # distort, and narrow boxes would force the names below the type floor)
    asp = spec.get('aspect') or max(1.83, min(2.6, job.w_pt / max(job.h_pt, 1)))
    job = U.frame(job, asp, stretch=spec.get('stretch', 1.06))
    W, H = job.w_pt, job.h_pt
    fz = spec.get('font_pt', 10.5)
    s_hd = _st(job, fz + 3.5, bold=True)
    s_box = _st(job, fz, bold=True)
    s_big = _st(job, fz + 1.5, bold=True)
    s_sm = _st(job, fz - 2, bold=True)
    s_note = _st(job, fz - 1, italic=True)
    s_mark = _st(job, fz, bold=True)
    hd_h = 0
    for h in spec.get('headers', []):
        lines = h['text'].split('\n')
        hd_h = max(hd_h, len(lines) * C.line_pitch(s_hd))
    rule_y = hd_h + 4 if spec.get('headers') else 0
    for h in spec.get('headers', []):
        x0, x1 = h['span'][0] * W, h['span'][1] * W
        lines = h['text'].split('\n')
        C.text_lines(job, lines, (x0 + x1) / 2, rule_y - 3, s_hd, align='c', valign='bottom', key='hd')
        C.rect(job, (x0, rule_y, x1 - x0, 2.2), '1E7A50', 'rule', 'fill')
    bn = spec.get('banner')
    bnh = spec.get('banner_h', 36.0)
    bot = H - (bnh + 4 if bn else 2)
    top = rule_y + 10
    if spec.get('divider'):
        dx = spec['divider'] * W
        U.P(job, [(dx - 7, top - 2), (dx + 9, (top + bot) / 2), (dx - 7, bot - 6)], fill='E2E2E2', key='sect')
    gap_u = spec.get('gap', 0.12)
    for T in spec['trees']:
        wide = {}                 # node id -> width (units) grown so its longest word fits at the drawn size
        tx0, tx1 = T['span'][0] * W, T['span'][1] * W
        nodes = [dict(d, side=dict(d['side'])) if d.get('side') else dict(d) for d in T['nodes']]
        for _round in range(5):
            N, order, roots = _tree(nodes)
            for n in set(N.values()):
                n.w = max(n.w, wide.get(n.id, 0.0))
            ext, cur = 0.0, 0.0
            for r in roots:
                r.tier = r.d.get('tier', 0)
                x0 = r.d.get('at', cur + (gap_u if cur else 0))
                cur = _place(r, x0, gap_u)
                ext = max(ext, cur)
            unit = min((tx1 - tx0) / ext, T.get('max_unit', 60.0))
            grow = False
            for n in set(N.values()):
                for d in n.stack:
                    if d.get('style', 'light').startswith('mark'):
                        continue
                    ss = s_sm if d.get('small') else (s_big if d.get('big') else s_box)
                    need = max(C.text_width(w_, ss) for w_ in d['name'].split()) + 6
                    if need > n.w * unit + 0.5:
                        wide[n.id] = need / unit * 1.03
                        grow = True
                    sd = d.get('side')
                    if sd:
                        need = max(C.text_width(w_, s_sm) for w_ in sd['name'].split()) + 6
                        if need > sd.get('w', 1.0) * unit + 0.5:
                            sd['w'] = need / unit * 1.03
                            grow = True
            if not grow:
                break
        allnodes = [n for r in roots for n in _walk(r)]
        for r in roots:
            for n in _walk(r):
                for k in n.kids:
                    k.tier = k.d.get('tier', n.tier + 1)
        ox = tx0 + ((tx1 - tx0) - ext * unit) / 2 if T.get('center', True) else tx0
        # heights per box; when the tiers do not fit over the banner, the gaps close and then the box padding
        for pad in (8, 6, 4, 2):
            info = {}
            for n in allnodes:
                hs = []
                for d in n.stack:
                    sty = d.get('style', 'light')
                    if sty.startswith('mark'):
                        hs.append((d, [d['name']], 11.0, s_mark))
                        continue
                    ss = s_sm if d.get('small') else (s_big if d.get('big') else s_box)
                    lines, ss = U.fit_lines(d['name'], ss, n.w * unit - 4)
                    w_ = n.w * unit - 4                 # no single word left alone on the last line
                    while len(lines) > 1 and len(lines[-1].split()) == 1 and w_ > 30:
                        w_ -= 4
                        t = U.wrap_lines(d['name'], ss, w_)
                        if len(t) > len(lines) or any(C.text_width(q, ss) > n.w * unit - 4 for q in t):
                            break
                        lines = t
                    hh = len(lines) * C.line_pitch(ss) + (min(5, pad) if d.get('small') else pad)
                    hs.append((d, lines, max(hh, d.get('min_h', 0)), ss))
                info[n.id] = hs
            ntier = max(n.tier for n in allnodes) + 1
            tier_h = [0.0] * ntier
            for n in allnodes:
                hh = sum(h for _, _, h, _ in info[n.id]) + 2 * (len(info[n.id]) - 1)
                tier_h[n.tier] = max(tier_h[n.tier], hh)
            need = sum(tier_h)
            g = max(10.0, min(T.get('tier_gap', 22.0), (bot - top - need) / max(1, ntier - 1)))
            tg = T.get('tier_gaps', {})
            fixed = sum(tg.get(k, tg.get(str(k), 0)) for k in range(1, ntier) if (k in tg or str(k) in tg))
            nfree = sum(1 for k in range(1, ntier) if not (k in tg or str(k) in tg))
            if nfree:
                g = max(8.0, min(T.get('tier_gap', 22.0), (bot - top - need - fixed) / nfree))
            gaps = [tg.get(k, tg.get(str(k), g)) for k in range(1, ntier)]
            room = bot - 9 - top - need          # 9: the dashed group's own margin under the last tier
            if sum(gaps) > room and gaps:
                f = max(room, 0) / sum(gaps)
                gaps = [max(5.0, q * f) for q in gaps]
            if need + sum(gaps) <= bot - 9 - top + 0.5:
                break
        ty = [top]
        for k in range(1, ntier):
            ty.append(ty[-1] + tier_h[k - 1] + gaps[k - 1])
        rects = {}
        for n in allnodes:
            x = ox + n.x * unit
            y = ty[n.tier]
            boxes = []
            for d, lines, h, ss in info[n.id]:
                sty = d.get('style', 'light')
                fill, ln, dash, tc = ORG_STYLE.get(sty, ORG_STYLE['light'])
                if sty.startswith('mark'):
                    C.text(job, d['name'], x + n.w * unit / 2, y + h / 2 + 1.5, s_mark.but(color=tc), align='c',
                           valign='middle', key='mark')
                else:
                    U.rbox(job, (x + 0.5, y, n.w * unit - 1, h), fill, ln, 0, 0.9, dash=dash, key='org')
                    C.text_lines(job, lines, x + n.w * unit / 2, y + h / 2, ss.but(color=tc), align='c',
                                 valign='middle', key='org')
                boxes.append((x, y, n.w * unit, h))
                y += h + 2
            rects[n.id] = boxes
            last = n.stack[-1]
            if last.get('side'):
                sd = last['side']
                sw = sd.get('w', 1.0) * unit
                sx = x + n.w * unit + 0.15 * unit
                fill, ln, dash, tc = ORG_STYLE.get(sd.get('style', 'mid'))
                rows = max(1, min(int(sd.get('rows', 1)), len(boxes)))
                span_top = boxes[-rows][1]
                span_h = boxes[-1][1] + boxes[-1][3] - span_top
                s_sd = s_sm
                while True:
                    sl = U.wrap_lines(sd['name'], s_sd, sw - 4)
                    sh = len(sl) * C.line_pitch(s_sd) + 4
                    if (sh <= span_h and all(C.text_width(t, s_sd) <= sw - 3 for t in sl)) or s_sd.size <= 6.5:
                        break
                    s_sd = s_sd.but(size=s_sd.size - 0.5)
                sh = max(sh, span_h)
                by = span_top + (span_h - sh) / 2
                U.rbox(job, (sx, by, sw, sh), fill, ln, 0, 0.9, dash=dash, key='side')
                C.text_lines(job, sl, sx + sw / 2, by + sh / 2, s_sd.but(color=tc), align='c', valign='middle',
                             key='side')
            nt = last.get('note')
            if nt:
                bx, by, bw, bh = boxes[-1]
                side = nt.get('side', 'b') if isinstance(nt, dict) else 'b'
                txt = nt['text'] if isinstance(nt, dict) else nt
                nw = nt.get('w', 70) if isinstance(nt, dict) else 70
                lines = U.wrap_lines(txt, s_note, nw)
                if side == 'l':
                    C.text_lines(job, lines, bx - 4, by + bh * 0.1, s_note, align='r', valign='middle', key='note')
                elif side == 'r':
                    C.text_lines(job, lines, bx + bw + 4, by + bh * 0.1, s_note, align='l', valign='middle', key='note')
                else:
                    C.text_lines(job, lines, bx + bw / 2, by + bh + 2, s_note, align='c', valign='top', key='note')
        # connectors
        for n in allnodes:
            kids = [k for k in n.kids if not k.d.get('noline')]
            if not kids:
                continue
            pb = rects[n.id][-1]
            px, py = pb[0] + pb[2] / 2, pb[1] + pb[3]
            cy_top = ty[kids[0].tier]
            bus = cy_top - min(g * 0.5, 9)
            xs = [rects[k.id][0][0] + rects[k.id][0][2] / 2 for k in kids]
            U.line(job, [(px, py), (px, bus)], '595959', 0.75, key='con')
            U.line(job, [(min(xs + [px]), bus), (max(xs + [px]), bus)], '595959', 0.75, key='con')
            for k, kx in zip(kids, xs):
                kt = rects[k.id][0][1]
                if k.d.get('style', '').startswith('mark'):
                    kt -= 0.5
                U.line(job, [(kx, bus), (kx, kt)], '595959', 0.75, key='con')
        for gdef in T.get('groups', []):
            pts = []
            ids = gdef.get('nodes', []) + gdef.get('under', [])
            for gid in ids:
                n = N[gid]
                sub = list(_walk(n)) if gid in gdef.get('nodes', []) else [m for k in n.kids for m in _walk(k)]
                for m in sub:
                    for b in rects[m.id]:
                        pts.append(b)
                    nt = m.stack[-1].get('note')
                    if nt and (not isinstance(nt, dict) or nt.get('side', 'b') == 'b'):
                        b = rects[m.id][-1]
                        txt = nt['text'] if isinstance(nt, dict) else nt
                        nl = U.wrap_lines(txt, s_note, nt.get('w', 70) if isinstance(nt, dict) else 70)
                        nw = max(C.text_width(l, s_note) for l in nl)
                        pts.append((b[0] + b[2] / 2 - nw / 2, b[1] + b[3], nw, len(nl) * C.line_pitch(s_note) + 3))
            if not pts:
                continue
            x0 = min(p[0] for p in pts) - 5
            y0 = min(p[1] for p in pts) - 5
            x1 = max(p[0] + p[2] for p in pts) + 5
            y1 = max(p[1] + p[3] for p in pts) + 4
            if gdef.get('x0') is not None:
                x0 = gdef['x0'] * W
            if gdef.get('x1') is not None:
                x1 = gdef['x1'] * W
            U.rbox(job, (x0, y0, x1 - x0, y1 - y0), None, 'A6A6A6', 0, 0.75, dash='dash', key='group')
    if bn:
        bx0, bx1 = spec.get('banner_span', (0.19, 0.81))
        bx0, bx1 = bx0 * W, bx1 * W
        lines, s_bn = U.fit_lines(bn, _st(job, fz + 2, bold=True, color=WHITE), bx1 - bx0 - 16, 8, 2)
        C.rect(job, (bx0, H - bnh, bx1 - bx0, bnh), '167A56', 'banner', 'fill')
        C.text_lines(job, lines, (bx0 + bx1) / 2, H - bnh / 2, s_bn, align='c', valign='middle', key='banner')
    lg = spec.get('legend')
    if lg:
        s_lg = _st(job, fz - 1, bold=True)
        lx0 = (spec.get('banner_span', (0.19, 0.81))[1]) * W + 8
        lw = W - lx0
        lines = []
        for it in lg:
            for l in U.wrap_lines(it['text'], s_lg, lw - 8):
                lines.append((l, 'A6A6A6' if it.get('grey') else '262626'))
        lh = len(lines) * C.line_pitch(s_lg) + 6
        U.rbox(job, (lx0, H - lh, lw, lh), WHITE, 'D9D9D9', 0, 0.75, key='legend')
        for k, (l, c) in enumerate(lines):
            C.text(job, l, lx0 + 4, H - lh + 3 + k * C.line_pitch(s_lg), s_lg.but(color=c), align='l', valign='top',
                   key='legend')


# ============================================================================================ team_of_teams (like 62)
def _phase_arrow(job, x0, x1, y, label, sty, color):
    tw = C.text_width(label, sty)
    mid = (x0 + x1) / 2
    C.text(job, label, mid, y, sty, align='c', valign='middle', key='phase')
    U.arrow(job, (mid - tw / 2 - 1, y), (x0, y), INK, 0.75, 4.5, 2.4, key='phase')
    U.arrow(job, (mid + tw / 2 + 1, y), (x1, y), INK, 0.75, 4.5, 2.4, key='phase')


def _even_width(items, width, sty, indent=7.5):
    """the wrap width (100 % down to 80 %) with the fewest bullets that end on one short word under a longer line;
    the widest of those."""
    best = None
    for k in range(21):
        w = width * (1 - 0.01 * k)
        bad = 0
        for it in items:
            ls = U.rich_wrap(U.runs_from_marks(it, sty, sty), w - indent)
            if len(ls) >= 2 and len(ls[-1]) == 1 and len(ls[-2]) >= 2 and len(ls[-1][0][0]) <= 12:
                bad += 1
        if best is None or bad < best[0]:
            best = (bad, w)
        if bad == 0:
            break
    return best[1]


def draw_team_of_teams(job, spec):
    """Two stacked leadership boxes on a trunk, a side 'decide' box (label with arrows both ways, fanned arrows to the
    leadership boxes), a dashed grey advisory panel joined by a thin line, a bus down to a row of tall navy team boxes
    with bullet lists, and phase labels with long arrows under the teams (a wider gap before the last phase).
    top [names], side {title, bullets, label}, advisory {title, bullets, cols}, teams [{title, bullets}],
    phases [{name, from, to}], big_gaps? [team index that gets the wide gap before it]."""
    job = U.frame(job, spec.get('aspect', 2.30), stretch=spec.get('stretch', 1.12))
    W, H = job.w_pt, job.h_pt
    navy, blue = spec.get('color', '051C2C'), spec.get('accent', '00A9F4')
    fz = spec.get('font_pt', 9.0)
    s_t = _st(job, fz + 1.6, bold=True, color=WHITE)
    s_b = _st(job, fz, color=WHITE)
    s_ph = _st(job, fz + 2.6, bold=True, color=navy)     # phase words in the dark brand colour: they read on white
    tops = spec['top']
    tx0, tx1 = W * 0.35, W * 0.606
    th = H * 0.08
    tgap = H * 0.056
    ty = [H * 0.002 + k * (th + tgap) for k in range(len(tops))]
    for k, t in enumerate(tops):
        C.rect(job, (tx0, ty[k], tx1 - tx0, th), navy, 'top', 'fill')
        C.text(job, t, tx0 + W * 0.0135, ty[k] + th / 2, s_t, align='l', valign='middle', key='top')
        if k:
            U.line(job, [((tx0 + tx1) / 2, ty[k - 1] + th), ((tx0 + tx1) / 2, ty[k])], '595959', 0.6, key='trunk')
    trunk_x = (tx0 + tx1) / 2
    lead_bot = ty[-1] + th
    phases = spec.get('phases', [])
    teams = spec['teams']
    n = len(teams)
    gap, pgap = W * 0.0143, W * 0.028
    big = set(spec.get('big_gaps', [phases[-1]['from']] if len(phases) > 1 else []))
    bw = (W - gap * (n - 1) - (pgap - gap) * len([b for b in big if 0 < b < n])) / n
    by0 = H * 0.433
    by1 = H * 0.925
    bus_y = H * 0.322
    xs, x = [], 0.0
    for i in range(n):
        if i in big and i:
            x += pgap - gap
        xs.append(x)
        x += bw + gap
    U.line(job, [(trunk_x, lead_bot), (trunk_x, bus_y)], '595959', 0.6, key='trunk')
    U.line(job, [(xs[0] + bw * 0.52, bus_y), (xs[-1] + bw * 0.5, bus_y)], '595959', 0.6, key='bus')
    for i, t in enumerate(teams):
        cx = xs[i] + bw * (0.52 if i < n - 1 else 0.5)
        U.line(job, [(cx, bus_y), (cx, by0)], '595959', 0.6, key='drop')
        C.rect(job, (xs[i], by0, bw, by1 - by0), navy, 'team', 'fill')
        lines = U.wrap_lines(t['title'], s_t, bw - W * 0.02)
        C.text_lines(job, lines, xs[i] + W * 0.0095, by0 + H * 0.035, s_t, align='l', valign='top', key='team')
        yb = by0 + H * 0.035 + len(lines) * C.line_pitch(s_t) + 1.5
        U.bullets(job, t.get('bullets', []), xs[i] + W * 0.0095, yb,
                  _even_width(t.get('bullets', []), bw - W * 0.016, s_b), s_b, gap=0.6, indent=7.5, key='tbul')
    for p in phases:
        _phase_arrow(job, xs[p['from']] + bw * 0.06, xs[p['to']] + bw * 0.97, H * 0.978, p['name'], s_ph, blue)
    sd = spec.get('side')
    mid_y = H * 0.27
    hd = spec.get('heading') or spec.get('subtitle')
    if hd:      # what the chart shows, one quiet line top left, clear of the steer arrow
        hl = U.wrap_lines(hd, s_b, W * 0.33)
        C.text_lines(job, hl[:2], 0, 0, s_b.but(color='595959'), align='l', valign='top', key='subtitle')
    if sd:
        sx0, sx1 = W * 0.032, W * 0.287
        sy0 = H * 0.1
        lines_h = C.line_pitch(s_t) + U.bullets_height(sd.get('bullets', []), sx1 - sx0 - 16, s_b, gap=0.6)
        sy1 = max(sy0 + lines_h + 8, H * 0.304)
        C.rect(job, (sx0, sy0, sx1 - sx0, sy1 - sy0), navy, 'side', 'fill')
        C.text(job, sd['title'], sx0 + W * 0.0125, sy0 + 2, s_t, align='l', valign='top', key='side')
        U.bullets(job, sd.get('bullets', []), sx0 + W * 0.0135, sy0 + 3 + C.line_pitch(s_t), sx1 - sx0 - 14, s_b,
                  gap=0.6, indent=7.5, key='sbul')
        if sd.get('label'):
            ly = H * 0.07
            tw = C.text_width(sd['label'], s_ph)
            mid = W * 0.149
            C.text(job, sd['label'], mid, ly, s_ph, align='c', valign='middle', key='decide')
            U.arrow(job, (mid - tw / 2 - 2, ly), (W * 0.042, ly), INK, 0.75, 4.5, 2.4, key='decide')
            U.arrow(job, (mid + tw / 2 + 8, ly), (W * 0.299, ly), INK, 0.75, 4.5, 2.4, key='decide')
            fx = W * 0.3
            ends = [(W * 0.344, ty[0] + th * 0.5), (W * 0.337, ty[min(1, len(ty) - 1)] - tgap * 0.1)]
            for k in range(min(len(tops), 2)):
                U.arrow(job, (fx, ly), ends[k], INK, 0.75, 4.5, 2.4, key='fan')
        mid_y = sy1 - H * 0.035
    adv = spec.get('advisory')
    if adv:
        ax0, ax1 = W * 0.743, W
        s_at = _st(job, fz + 1.6, bold=True, color='8C8C8C')
        s_ab = _st(job, fz, color='8C8C8C')
        cols = adv.get('cols', 2)
        items = adv.get('bullets', [])
        per = (len(items) + cols - 1) // cols
        colw = [(ax1 - ax0 - 12) * (0.72 if cols == 2 and k == 0 else (0.28 if cols == 2 else 1.0 / cols))
                for k in range(cols)]
        hs = [U.bullets_height(items[k * per:(k + 1) * per], colw[k] - 4, s_ab, gap=1.0) for k in range(cols)]
        ay0 = H * 0.142
        ah = max(H * 0.15, C.line_pitch(s_at) + max(hs) + 9)
        U.rbox(job, (ax0, ay0, ax1 - ax0, ah), 'F2F2F2', '8C8C8C', 0, 0.75, dash='dash', key='adv')
        C.text(job, adv['title'], ax0 + 6, ay0 + 4, s_at, align='l', valign='top', key='adv')
        cx = ax0 + 6
        for k in range(cols):
            U.bullets(job, items[k * per:(k + 1) * per], cx, ay0 + 5 + C.line_pitch(s_at), colw[k] - 4, s_ab, gap=1.0,
                      indent=7.5, key='abul')
            cx += colw[k]
        U.line(job, [(W * 0.287 if sd else trunk_x, mid_y), (ax0, mid_y)], '595959', 0.6, key='adv_line')


# ========================================================================================== flow_hierarchy (like 72)
FLOW_STYLE = {'cyan': ('00B6F6', WHITE), 'navy': ('00295F', WHITE), 'light': ('AEEAFF', '1F3864'),
              'grey': ('666666', WHITE), 'blue': ('0066CC', WHITE)}


def draw_flow_hierarchy(job, spec):
    """A centre spine of process boxes joined by arrows with side labels; a branch that fans to boxes on the right; an
    'examples' arrow to a stack of boxes on the left; and several labelled up/down arrows into the last box.
    steps [{name, style, label?, label_side?}], branch {after, items [names], style}, examples {at, label, items},
    last_links [{dir: down|up|both, label, side: l|r}], notes [lines beside the last up arrow]."""
    W, H = job.w_pt, job.h_pt
    steps = spec['steps']
    n = len(steps)
    s_b = _st(job, 9.5, bold=True)
    s_l = _st(job, 9.5)
    col = '1F3864'
    sx0, sx1 = W * spec.get('spine', (0.345, 0.678))[0], W * spec.get('spine', (0.345, 0.678))[1]
    bh = 40.0
    pitch = (H - bh) / (n - 1)
    ys = [k * pitch for k in range(n)]
    cx = (sx0 + sx1) / 2
    hd = spec.get('heading') or spec.get('subtitle')
    if hd:      # what the diagram shows, top left (the space over the left stack is free)
        hl = U.wrap_lines(hd, _st(job, 12, bold=True), sx0 - 16)
        C.text_lines(job, hl, 0, 0, _st(job, 12, bold=True).but(color=col), align='l', valign='top', key='head')
    for k, s in enumerate(steps):
        fill, tc = FLOW_STYLE.get(s.get('style', 'light'))
        C.rect(job, (sx0, ys[k], sx1 - sx0, bh), fill, 'step', 'fill')
        C.text(job, s['name'], cx, ys[k] + bh / 2, s_b.but(color=tc), align='c', valign='middle', key='step')
    for k in range(1, n - (1 if spec.get('last_links') else 0)):
        a, b = ys[k - 1] + bh, ys[k]
        U.arrow(job, (cx, a), (cx, b - 1), col, 1.25, 6, 3.2, key='spine')
        lab = steps[k].get('label')
        if lab:
            lines = U.wrap_lines(lab, s_l, W * 0.24 if steps[k].get('label_side', 'r') == 'r' else cx - sx0 - 12)
            if steps[k].get('label_side', 'r') == 'r':
                C.text_lines(job, lines, cx + 9, (a + b) / 2, s_l, align='l', valign='middle', key='slab')
            else:
                C.text_lines(job, lines, sx0 + 2, (a + b) / 2, s_l, align='l', valign='middle', key='slab')
    br = spec.get('branch')
    if br:
        k = br['after']
        a, b = ys[k] + bh, ys[k + 1]
        yb = a + (b - a) * 0.5
        jx = sx1 + W * 0.04
        U.line(job, [(cx, yb), (jx, yb)], col, 1.25, key='branch')
        items = br['items']
        bx0 = W * 0.783
        ih = 36.0
        tot = len(items) * ih + (len(items) - 1) * 10
        iy0 = yb - tot / 2 + br.get('dy', 0)
        fill, tc = FLOW_STYLE.get(br.get('style', 'blue'))
        for i, it in enumerate(items):
            iy = iy0 + i * (ih + 10)
            C.rect(job, (bx0, iy, W - bx0, ih), fill, 'branch', 'fill')
            lines = U.wrap_lines(it, s_b, W - bx0 - 10)
            C.text_lines(job, lines, bx0 + 5, iy + ih / 2, s_b.but(color=tc), align='l', valign='middle', key='branch')
            U.arrow(job, (jx, yb), (bx0 - 1, iy + ih / 2), col, 1.25, 6, 3.2, key='branch')
    ex = spec.get('examples')
    if ex:
        k = ex.get('at', n - 2)
        items = ex['items']
        lx1 = W * 0.195
        y0 = ys[ex.get('from', 1)] - 6
        y1 = H
        ih = (y1 - y0 - (len(items) - 1) * 3) / len(items)
        for i, it in enumerate(items):
            iy = y0 + i * (ih + 3)
            C.rect(job, (0, iy, lx1, ih), 'AEEAFF', 'ex', 'fill')
            lines = U.wrap_lines(it, s_b, lx1 - 10)
            C.text_lines(job, lines, 6, iy + ih / 2, s_b.but(color=col), align='l', valign='middle', key='ex')
        ay = ys[k] + bh * 0.55
        U.arrow(job, (sx0, ay), (lx1 + 2, ay), col, 1.25, 6, 3.2, key='exarrow')
        if ex.get('label'):
            C.text(job, ex['label'], sx0 - 3, ay - 4, s_l, align='r', valign='baseline', key='exlab')
    ll = spec.get('last_links')
    if ll:
        a, b = ys[-2] + bh, ys[-1]
        m = len(ll)
        for i, L in enumerate(ll):
            x = sx0 + (sx1 - sx0) * (0.23 + 0.54 * i / max(1, m - 1))
            d = L.get('dir', 'down')
            if d == 'down':
                U.arrow(job, (x, a + 3), (x, b - 1), col, 1.25, 6, 3.2, key='ll')
            elif d == 'up':
                U.arrow(job, (x, b - 1), (x, a + 3), col, 1.25, 6, 3.2, key='ll')
            else:
                U.arrow(job, (x, a + 3), (x, b - 1), col, 1.25, 6, 3.2, both=True, key='ll')
            if L.get('label'):
                lines = U.wrap_lines(L['label'], s_l, L.get('w', 48))
                if L.get('side', 'l') == 'l':
                    C.text_lines(job, lines, x - 8 - max(C.text_width(t, s_l) for t in lines), a + 4, s_l, align='l',
                                 valign='top', key='lll')
                else:
                    C.text_lines(job, lines, x + 8, a + 4, s_l, align='l', valign='top', key='lll')
        notes = spec.get('notes', [])
        if notes:
            x = sx0 + (sx1 - sx0) * 0.77 + 9
            for i, t in enumerate(notes):
                C.text(job, t, x, a + 9 + i * 18, s_l, align='l', valign='middle', key='note')


DRAW = {'org_chart': draw_org_chart, 'team_of_teams': draw_team_of_teams, 'flow_hierarchy': draw_flow_hierarchy}
