"""src/gen/waterfall_layout.py - layout rules and furniture of the waterfall family (measured on the gallery specs).

Measured on the 37 waterfall charts of the gallery (PROTO/full/specs, offline; never read at build time):
  plot      vertical extent 0.16 h .. 0.81 h of the chart box on every chart with the default plot (19 of 31);
            horizontal extent 0.135 w .. 0.9206 w with a value axis, 0.027 w .. 0.981 w without one.
            the reference tool keeps the plot box in its encrypted chart data (style-spec: REFXML is encrypted), so a chart whose
            user dragged the plot cannot be recovered from gen_data: pass chart['layout'] (below) for that.
  bars      bar width = 2/3 of the category pitch (gap 1/3, half a gap at each plot edge) on 30 of 37 charts.
  scale     the top tick of the value axis = top of the plot; without an axis, the 'nice' ceiling (1, 2, 2.5, 5 x 10^k).
  labels    value label above a bar: layout top = bar top - total_origin_gap (13.67 pt Arial 10); below a down bar:
            layout top = bar bottom + 2.5 pt; categories: first layout top 2.5 pt below the plot; a centred string has
            its advance centred on the bar (ink 1/6 em right of the centre).
  axis      tick marks 3.35 pt outward; tick label right end TICK_GAP left of the tick mark.
  title     axis title: last line's layout top 34.9 pt above the plot top; x = 0 with a value axis, plot left without.
  arrows    bracket from label top - 4 pt, over the highest label in the span (min drop 16 pt), arrowhead 4 x pen.
  breaks    zigzag (6 strokes, amplitude 3.07, 2 lines 4.6 apart, white mask between) across bar width +- 10 %.

chart['layout'] (optional, user level; all keys optional):
  plot_pt: [x, y, w, h] chart pt, bar_ratio: 0..1, vmin, vmax (value at the plot bottom/top), break_y: pt above base.
"""
import os, sys, math, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import common as C            # noqa: E402
import layout as LY            # noqa: E402  (shared plot frame and bar gap, ADR-0021/0022)
from layout import TEMPLATES  # noqa: E402

TICK_LEN = 3.352
TICK_GAP = 1.38
BELOW_GAP = 2.5
INSIDE_MIN_H = 0.85      # a segment label goes inside when the segment is >= 0.85 x size per line tall (42: Curling 3)
TITLE_ABOVE = 34.93
TITLE_SLOT = 0.100       # axis title: last line bottom at 0.100 x box height
CTITLE_Y = 0.5
PLOT_T, PLOT_B = 0.16, 0.81
PLOT_L_AX, PLOT_R_AX = 0.135, 0.9206
PLOT_L_NO, PLOT_R_NO = 0.027, 0.981
BAR_RATIO = 2.0 / 3.0
LEG_MX, LEG_DY = 13.7, 2.6
ARR_GAP, ARR_STEM = 0.01039, 0.0416   # bracket arrow: gap above a label, shortest stem (x box height)
HEAD_K = 4.0              # arrowhead side in pen widths (EMF geometry; 2.6 and an outline both scored worse)
HEADROOM = 1.054          # no-axis scale: vmax = largest level x 1.054
HANG_CLEAR = 5.3         # new data: lowest hanging value label -> category row (gallery gap at 10 pt)
CAT_PUSH = 10.8          # categories under a hanging value label: + 10.8 + 0.6 x size (slides 113, 176)


def title_top(job, lines, ls):
    """layout top of the first line of the value-axis title: the reference tool's title slot puts the BOTTOM of the last line at
    TITLE_SLOT x the box height, whatever the plot area (measured on 13 gallery waterfalls, box heights 182-384 pt,
    Arial / Century Gothic 9-12 pt: all within 0.3 pt)."""
    return max(0.0, TITLE_SLOT * job.h_pt - len(lines) * C.line_pitch(ls))


def mid_top(st):
    """offset from a string's visual centre to its layout top (baseline = centre + VK x size)."""
    return C.metrics(st)[1] - C.VK.get(st.face.upper(), 0.35) * st.size


def _room(ch, st):
    """(space needed above the plot top, below the plot bottom) in pt, from the labels of the chart."""
    labs = ch.get('labels') or {}
    opts = ch.get('options') or {}
    lp = C.line_pitch(st)
    nl = lambda recs: max([len(r.get('lines') or []) for r in recs] or [0])
    top = C.GM.total_origin_gap(st.face, st.size, 0) + (nl(labs.get('stack_top', [])) - 1) * lp + 2.0
    if (opts.get('arrows') or {}).get('count'):
        top += 16.0 + lp + 4.0
    if opts.get('chart_titles'):
        top += CTITLE_Y * st.size + lp
    cats = [r for r in labs.get('category', []) if r.get('target')]
    free_ = [r for r in labs.get('category', []) if not r.get('target')]
    bot = C.CAT_TOP_GAP + nl(cats) * lp
    if free_ and not labs.get('data_row_cell'):
        ng = nl(labs.get('group_label', []))      # group labels may continue row 1 and form row 2 (text_table)
        bot += (TABLE_GAP + nl(free_) + ng) * lp + ((TABLE_GAP + ng) * lp if ng else 0.0)
    cells = labs.get('data_row_cell', [])
    if cells:
        sz = C.label_style(cells[0], st).size
        nsub = nl(cells)
        rows = len({(c.get('anchor') or {}).get('row') for c in cells})
        bot += 3.0 + (nsub * 1.28 * sz if nsub > 1 else (rows - 1) * 1.9 * sz + lp + DATA_BOTTOM * sz)
    return top, bot + 1.0


def layout(job, steps, lv, ticks, fm=None):
    ch = job.chart
    W, H = job.w_pt, job.h_pt
    user = dict(ch.get('layout') or {})
    opts = ch.get('options') or {}
    his = [l[1] for l in lv] + [l[0] for l in lv]
    lo_min = min(min(his), 0.0)
    hi_max = max(his) if his else 1.0
    if fm:                       # axis floor (waterfall.floor_model): the plot bottom is the floor value
        vmin = fm['vz']
        vmax = ticks[-1][0] if ticks else max(hi_max, vmin + 1e-9)
    elif ticks:
        vmin = ticks[0][0] if ticks[0][0] > 0 else min(ticks[0][0], lo_min)
        vmax = max(ticks[-1][0], hi_max)
    else:
        # no value axis: the plot frame IS the bar union in the value direction (ADR-0021/0022 frame definition):
        # the tallest bar top is the plot top, the lowest bar bottom (zero or a negative level) the plot bottom
        vmin = lo_min
        vmax = hi_max if hi_max > lo_min else lo_min + 1.0
    vmin = user.get('vmin', vmin)
    vmax = user.get('vmax', vmax)
    if user.get('plot_pt'):
        pl, pt_, pw, ph = user['plot_pt']
    else:
        # the plot frame comes from the shared layout (ADR-0022): the user's plot_area setting when given, else the
        # predicted frame; both paths are drawn the same way
        lay = LY.compute(ch, page=job.page, box_pt=(W, H))
        pl, pt_, pw, ph = lay.plot
    n = max(1, len(steps))
    gc = (ch.get('options') or {}).get('gap_columns') or {}
    at = [int(k) for k in (gc.get('at') or [])]
    pitch = pw / (n + len(at))                       # a gap_columns break is one empty slot (ADR-0021)
    gaps = {k: float(user.get('gap_pt', pitch)) for k in at}
    pitch = (pw - sum(gaps.values())) / n
    ratio = user.get('bar_ratio', 1.0 / (1.0 + max(0.0, LY.gap_ratio(ch))))   # gap / bar (user bar_gap, else type default)
    sc = C.Scale(vmin, vmax, pt_ + ph, pt_)
    if user.get('y_zero') is not None and user.get('k') is not None:
        yz, k = user['y_zero'], user['k']
        sc = lambda v, yz=yz, k=k: yz - v * k
        sc.vmin = vmin
    return dict(plot=(pl, pt_, pw, ph), x0=pl, pitch=pitch, gaps=gaps, bar_w=pitch * ratio, scale=sc, vmin=vmin, vmax=vmax,
                user=user)


# ------------------------------------------------------------------------------------------------ axis breaks
def axis_breaks(job, steps, opt, P, lay, axis_mark=False):
    """break marks on the broken bars (options.axis_break.on = step indices, else the tallest total bars): centred
    half way between the base and the lowest level of the floating bars; zigzag (6 strokes, amplitude 3.067) or
    parallelogram (rise 19.93); two lines 4.6 pt apart with a white mask between; 4.6 pt beyond each bar edge."""
    opt = opt or {}
    on = [o.get('step') for o in opt.get('on') or [] if isinstance(o, dict)]
    if on:
        sel = [s for s in steps if s['i'] in on]
    else:
        tot = sorted([s for s in steps if s['kind'] in 'STE'], key=lambda s: -(s['y_bot'] - s['y_top']))
        sel = tot[:int(opt.get('count') or 0)]
    pen = P.get('break_mark') or dict(color='000000', width_pt=1.0)
    fl = [s['y_bot'] for s in steps if s['kind'] in '+-']
    by = lay['user'].get('break_y')
    style = opt.get('style') or 'zigzag'
    if axis_mark:                # a broken value axis: the same mark across the axis line (slide 169)
        pl_, pt_, pw_, ph_ = lay['plot']
        sel = list(sel) + [dict(bx=pl_, bw=0.0, y_bot=pt_ + ph_, y_top=pt_, kind='S', i=-1, axis=True)]
        style = 'zigzag'         # slide 169: zigzag on the bars, a parallelogram mark across the axis line
    Hb = job.h_pt / 384.2         # every break-mark size scales with the box height (62: 169 pt, 182: 235 pt, 85: 384 pt)
    BRK_EXT, BRK_SEP, BRK_AMP, BRK_RISE, AXIS_RISE = (v * Hb for v in (BRK_EXT0, BRK_SEP0, BRK_AMP0, BRK_RISE0, AXIS_RISE0))
    for s in sel:
        x0, w = s['bx'], s['bw']
        base = s['y_bot']
        low = max(fl) if fl else s['y_top']
        yc = base - by if by is not None else (base + min(low, base)) / 2.0
        if fl and low >= base - 1:
            yc = (base + s['y_top']) / 2.0
        xa, xb = x0 - BRK_EXT, x0 + w + BRK_EXT
        if s.get('axis') or style.startswith('para'):
            rise = AXIS_RISE if s.get('axis') else BRK_RISE
            top = [(xb, yc - BRK_SEP / 2 - rise / 2), (xa, yc - BRK_SEP / 2 + rise / 2)]
            bot = [(xa, yc + BRK_SEP / 2 + rise / 2), (xb, yc + BRK_SEP / 2 - rise / 2)]
            C.path(job, [dict(pts=top + bot, closed=True)], 'FFFFFF', None, 'mask')
            C.line(job, top, pen, 'break')
            C.line(job, bot, pen, 'break')
        else:
            amp = BRK_AMP
            ns = max(2, int(round((xb - xa) / (BRK_STEP0 * Hb))))   # strokes about 9.5 pt wide (10: 6, 236: 7, 169: 8)
            xs = [xa + j * (xb - xa) / float(ns) for j in range(ns + 1)]
            y1 = yc - BRK_SEP / 2 + amp / 2
            top = [(x, y1 - (amp if j % 2 else 0)) for j, x in enumerate(xs)]
            bot = [(x, y + BRK_SEP) for (x, y) in top]
            C.path(job, [dict(pts=top + bot[::-1], closed=True)], 'FFFFFF', None, 'mask')
            C.line(job, top, pen, 'break')
            C.line(job, bot[::-1], pen, 'break')


# break marks on a 384.2 pt box (scaled by box height; measured on 62, 85, 169, 182 within 0.02 pt)
BRK_EXT0, BRK_SEP0, BRK_AMP0, BRK_RISE0, BRK_STEP0 = 4.6, 4.6, 3.07, 19.93, 9.5
AXIS_RISE0 = 2.3           # the mark across a broken value axis is 9.2 pt wide, 2.3 pt rise (slide 169)


# ------------------------------------------------------------------------------------------------ leader label
def leader_label(job, g, lines, ls, lp, s):
    from waterfall import put
    x, y, w, h = g['rect']
    tx = x + w + 6.0
    yc = y + h / 2.0
    for k, t in enumerate(lines):
        put(job, t, tx + 2, yc - mid_top(ls) + k * C.line_pitch(ls), ls, 'seg')
    C.line(job, [(x + w / 2, yc), (tx, yc)], lp, 'leader')


LEAD_STEP, LEAD_TXT, LEAD_PITCH, LEAD_END = 2.83, 5.67, 1.32, 1.2


def leader_stack(job, s, outs, lp, st):
    """segment labels that do not fit (slide 42): stacked above the bar's value label, the lowest label for the lowest
    segment, line pitch 1.32 x size; each has an elbow leader: a vertical LEAD_STEP x (k+1) right of the bar's left edge
    (k = 0 for the top label) from the label's centre line down into its segment (bottom - 1.2 pt, or the segment top
    when thinner than 2.4 pt), and a horizontal to the label's layout origin LEAD_TXT further right."""
    from waterfall import put
    outs = sorted(outs, key=lambda g: g['rect'][1])        # top-most segment first
    n = len(outs)
    base = s.get('label_top', s['y_top'])
    for k, g in enumerate(outs):
        ls = C.label_style(g['label'], st)
        y = base - (n - k) * LEAD_PITCH * ls.size
        vx = s['bx'] + LEAD_STEP * (k + 1)
        x, sy, w, h = g['rect']
        ey = sy + h - LEAD_END if h > 2 * LEAD_END else sy
        yc = y + mid_top(ls)
        C.line(job, [(vx + LEAD_TXT, yc), (vx, yc), (vx, ey)], lp, 'leader')
        put(job, (g['label'].get('lines') or [''])[0], vx + LEAD_TXT, y, ls, 'seg')
    if n:
        s['label_top'] = base - n * LEAD_PITCH * C.label_style(outs[0]['label'], st).size


# ------------------------------------------------------------------------------------------------ categories
def categories(job, ch, steps, lay, st):
    from waterfall import put_c
    pl, ptop, pw, ph = lay['plot']
    yb = ptop + ph + C.CAT_TOP_GAP
    # value labels hanging below the plot (a down / negative bar ending on the plot bottom) push the categories down
    hang = [s_ for s_ in steps if s_['below'] and s_['y_bot'] >= ptop + ph - 0.5]
    if hang:
        yb += max(CAT_PUSH + 0.6 * C.label_style(s_['below'], st).size for s_ in hang)
    if ch.get('_new') and lay.get('hang_bottom'):
        # new data: a value label hanging under a down / negative bar that ends just above the plot bottom must not touch
        # the category row either: the row starts HANG_CLEAR under the lowest hanging label (the gallery's gap under a
        # label hanging from the plot bottom: 2.5 + 10.8 + 0.6 x size - 1.15 x size = 5.3 pt at 10 pt)
        yb = max(yb, lay['hang_bottom'] + HANG_CLEAR)
    recs = (ch.get('labels') or {}).get('category', [])
    sid = {s['id']: s for s in steps}
    blocks = {}
    titles = []
    last = None
    recs = [r for r in recs if not r.get('_used')]
    labs = ch.get('labels') or {}
    if labs.get('data_row_cell') and not labs.get('data_row_caption'):
        # an untargeted block on a chart with data rows and no caption is the row caption (slide 255)
        caps = [r for r in recs if r.get('target') not in sid]
        for r in caps:
            r['_caption'] = True
        recs = [r for r in recs if not r.get('_caption')]
    have = {r.get('target') for r in recs if r.get('target') in sid}
    free_ = [r for r in recs if r.get('target') not in sid]
    narrow = [r for r in free_ if all(C.text_width(ln, C.label_style(r, st)) <= 1.3 * lay['pitch'] for ln in r.get('lines') or [])]
    if len(narrow) == len(free_) >= max(3, len(steps) / 2.0) and all(s_['id'] in have for s_ in steps) \
            and not labs.get('data_row_cell'):
        return text_table(job, ch, steps, lay, st, [r for r in recs if r.get('target') in sid], free_, yb)
    short = [r for r in free_ if all(C.text_width(ln, C.label_style(r, st)) <= 1.3 * lay['pitch'] for ln in r.get('lines') or [])]
    missing = [s_['id'] for s_ in steps if s_['id'] not in have]
    order_fill = len(short) >= len(missing) > 0 and len(short) <= len(missing) + 1
    fill_it = iter(missing)
    for r in recs:
        ls = C.label_style(r, st)
        lines = list(r.get('lines') or [])
        t = r.get('target')
        if t not in sid and order_fill and r in short:
            t = next(fill_it, None)
            if t is None:
                t = last
        if t in sid:
            keep = []
            for ln in lines:
                if C.text_width(ln, ls) > 1.6 * lay['pitch'] and len(lines) > 1:
                    titles.append((ln, ls))
                else:
                    keep.append(ln)
            blocks.setdefault(t, [ls, []])[1].extend(keep)
            last = t
        else:
            for ln in lines:
                if C.text_width(ln, ls) > 1.3 * lay['pitch'] or last is None:
                    titles.append((ln, ls))
                else:
                    blocks.setdefault(last, [ls, []])[1].append(ln)
    bottom = yb
    # neighbouring category blocks whose lines on the same row touch: The reference tool moves the wider block away from its neighbour
    # until a gap of about one em is left (136: 'Def. / Commissions' moved 11.3 pt right of 'Change / in A/R')
    dx = {t: 0.0 for t in blocks}
    order = [s_['id'] for s_ in steps if s_['id'] in blocks]
    for a, b in zip(order, order[1:]):
        la, lb = blocks[a], blocks[b]
        need = 0.0
        for k in range(min(len(la[1]), len(lb[1]))):
            wa, wb = C.text_width(la[1][k], la[0]), C.text_width(lb[1][k], lb[0])
            ra = sid[a]['cx'] + dx[a] + wa / 2
            lft = sid[b]['cx'] + dx[b] - wb / 2
            if lft - ra < 1.0:
                need = max(need, ra - lft + max(la[0].size, lb[0].size))
        if need > 0:
            wa = max(C.text_width(l_, la[0]) for l_ in la[1])
            wb = max(C.text_width(l_, lb[0]) for l_ in lb[1])
            if wb >= wa:
                dx[b] += need
            else:
                dx[a] -= need
    for t, (ls, lines) in blocks.items():
        s = sid[t]
        for k, ln in enumerate(lines):
            put_c(job, ln, s['cx'] + dx[t], yb + k * C.line_pitch(ls), ls, 'cat')
        bottom = max(bottom, yb + len(lines) * C.line_pitch(ls))
    nrows = max([len(v[1]) for v in blocks.values()] or [0])
    for ln, ls in titles:
        # under the category rows, but never below the box: a low title ends on the box bottom (62: both charts)
        y = min(yb + (nrows + 1) * C.line_pitch(ls) - 0.8, job.h_pt - C.line_pitch(ls))
        put_c(job, ln, pl + pw / 2.0, y, ls, 'xtitle')
        bottom = max(bottom, y + C.line_pitch(ls))
    lay['cat_rows'] = nrows
    return bottom


TABLE_DX, TABLE_GAP = 0.56, 1.2


def text_table(job, ch, steps, lay, st, cats, free_, yb):
    """a text table under the bars (slide 268): every stack has its category and further untargeted text blocks
    follow. Categories and cells are left-aligned at the bar's left edge + TABLE_DX; row 1 = the untargeted category
    blocks in stack order; group_label blocks anchored to a stack continue row 1 until the stack index goes back,
    then form row 2. Rows start TABLE_GAP x line pitch below the previous row's last line."""
    from waterfall import put
    sid = {s_['id']: s_ for s_ in steps}
    rows = [{}, {}, {}]
    for r in cats:
        rows[0].setdefault(r['target'], []).append(r)
    for k, r in enumerate(free_):
        if k < len(steps):
            rows[1].setdefault(steps[k]['id'], []).append(r)
    row, last = 1, -1
    for r in (ch.get('labels') or {}).get('group_label', []):
        s_ = sid.get((r.get('anchor') or {}).get('near_stack'))
        if s_ is None:
            continue
        if s_['i'] <= last and row == 1:
            row = 2
        last = s_['i']
        rows[row].setdefault(s_['id'], []).append(r)
        r['_used'] = True
    lay['table'] = True
    y = yb
    bottom = yb
    for rw in rows:
        if not rw:
            continue
        nmax = 0
        for k_, blocks in rw.items():
            s_ = sid[k_]
            j = 0
            for r in blocks:
                ls = C.label_style(r, st)
                for t in r.get('lines') or []:
                    put(job, t, s_['bx'] + TABLE_DX, y + j * C.line_pitch(ls), ls, 'cat')
                    j += 1
            nmax = max(nmax, j)
        p = C.line_pitch(st)
        bottom = y + nmax * p
        y = bottom + TABLE_GAP * p
    lay['cat_rows'] = 1
    return bottom


# ------------------------------------------------------------------------------------------------ data rows
def data_rows(job, ch, steps, lay, st, cat_bottom):
    """data rows: cells carry anchor {row, stack} (else row-major order); a cell with k lines is k sub-rows (pitch
    1.28 x size), separate rows step 1.9 x size; each column's cells are right-aligned on centre + widest / 2; the
    last row's bottom sits DATA_BOTTOM above the box bottom (5 of 8 gallery charts) but at least 4 pt below the
    categories. Captions (one line per row) at x = 0."""
    from waterfall import put
    labs = ch.get('labels') or {}
    cells = labs.get('data_row_cell', [])
    caps = list(labs.get('data_row_caption', [])) + [r for r in labs.get('category', []) if r.get('_caption')]
    if not cells:
        return cat_bottom
    sid = {s_['id']: s_ for s_ in steps}
    n = len(steps)
    nsub = max(len(c.get('lines') or []) for c in cells)
    grid = {}
    k = 0
    for c in cells:
        an = c.get('anchor') or {}
        r, sk = an.get('row'), an.get('stack')
        if r is None or sk not in sid:
            r, sk = k // n, steps[k % n]['id']
        k += 1
        nl = len(c.get('lines') or [])
        if nsub > 1:
            # multi-line cells are columns of sub-rows; a short cell of a later row fills the LAST sub-rows (166:
            # the Total column has only 'Average' and 'YoY'), a short cell of row 0 the first ones (70)
            grid.setdefault(0, {}).setdefault(sk, []).append((nsub - nl if int(r) > 0 else 0, c))
        else:
            grid.setdefault(int(r), {}).setdefault(sk, []).append((0, c))
    ls0 = C.label_style(cells[0], st)
    sub_p = 1.28 * ls0.size
    row_p = 1.9 * ls0.size
    rows = sorted(grid)
    heights = [(nsub - 1) * sub_p if nsub > 1 else 0.0 for _ in rows]
    if nsub > 1:   # the last sub-row's slot (1.28 x size) ends 0.4 pt below the box bottom (70, 166)
        total = sum(heights) + (len(rows) - 1) * row_p + sub_p
        y0 = max(cat_bottom + 3.0, job.h_pt + 0.4 - total)
    else:          # separate rows: last line's bottom DATA_BOTTOM above the box bottom (5, 243, 273)
        total = sum(heights) + (len(rows) - 1) * row_p + C.line_pitch(ls0)
        y0 = max(cat_bottom + 3.0, job.h_pt - DATA_BOTTOM * ls0.size - total)
        # a row caption given as a later axis title with several lines (74 'Win / Percentage', 80 '% of Sales / Target'):
        # the caption block ends (1.9 x size - line) / 2 + 0.8 pt above the box bottom and the row is centred on it
        if not caps:
            ats = [r_ for r_ in labs.get('axis_title', []) if not r_.get('_used')][1:]
            lp0 = C.line_pitch(ls0)
            if ats and len(ats) <= len(rows):
                lay['row_caps'] = []
                cap_last = ats[-1]
                lsc = C.label_style(cap_last, st)
                m = len(cap_last.get('lines') or [])
                if m > 1:
                    bb = job.h_pt - (row_p - lp0) / 2.0 - 0.8
                    centre = bb - m * C.line_pitch(lsc) / 2.0
                    y0 = max(cat_bottom + 3.0, centre - lp0 / 2.0 - (len(rows) - 1) * row_p)
    wmax = {}
    for r in rows:
        for sk, lst in grid[r].items():
            for off, c in lst:
                ls = C.label_style(c, st)
                wmax[sk] = max([wmax.get(sk, 0.0)] + [C.text_width(t, ls) for t in c.get('lines') or []])
    ys = []
    y = y0
    for i, r in enumerate(rows):
        ys.append(y)
        for sk, lst in grid[r].items():
            s_ = sid[sk]
            for off, c in lst:
                ls = C.label_style(c, st)
                for j, t in enumerate(c.get('lines') or []):
                    put(job, t, s_['cx'] + wmax[sk] / 2.0 - C.text_width(t, ls), y + (off + j) * sub_p, ls, 'row')
        y += heights[i] + row_p
    for i, cp in enumerate(caps):
        an = cp.get('anchor') or {}
        r = an.get('row', i)
        yy = ys[rows.index(r)] if r in rows else (ys[i] if i < len(ys) else ys[-1] + row_p)
        ls = C.label_style(cp, st)
        cl = cp.get('lines') or []
        dz = (C.line_pitch(ls0) - C.line_pitch(ls)) / 2.0     # a caption in another size is centred on its row (70)
        if nsub > 1:
            for j, t in enumerate(cl):
                put(job, t, 0.0, yy + j * sub_p + dz, ls, 'rowcap')
        else:   # a caption with more lines than its row: centred on the row (slide 255)
            y0 = yy + dz - (len(cl) - 1) * C.line_pitch(ls) / 2.0
            for j, t in enumerate(cl):
                put(job, t, 0.0, y0 + j * C.line_pitch(ls), ls, 'rowcap')
    lay['rows_y'] = ys
    return ys[-1] + heights[-1] + C.line_pitch(ls0)


DATA_BOTTOM = 0.4        # x size: gaps 3.44 (9 pt, slide 5), 4.03 and 4.51 (10 pt, slides 243, 273)


# ------------------------------------------------------------------------------------------------ axis titles
def axis_titles(job, ch, lay, st, rows_bottom):
    from waterfall import put
    recs = [r for r in (ch.get('labels') or {}).get('axis_title', []) if not r.get('_used')]
    pl, ptop, pw, ph = lay['plot']
    has_ticks = bool((ch.get('value_axis') or {}).get('ticks'))
    for i, r in enumerate(recs):
        ls = C.label_style(r, st)
        lines = r.get('lines') or []
        ctit = ((ch.get('options') or {}).get('chart_titles') or {}).get('texts') or []
        if i == 0 and ' '.join(lines) in ctit:
            # a dashboard chart title sits at the top of its box (219: y 3.2 at 12 pt, 29: 8.2 at 9 pt), above any
            # bracket arrow
            x, y = 0.0, title_top(job, lines, ls)     # the same title slot (29: exact; 219: 0.3 pt)
        elif i == 0:
            # the reference tool's default title slot starts at the box left, with or without a value axis (gallery, no axis: 74, 236
            # at 0, 54 at 2; 98 and 49 were dragged to the plot / bar left by their authors)
            x = 0.0
            y = title_top(job, lines, ls)
        else:   # a second axis title sits with the data rows (row caption, centred on its row) or under the chart
            ry = lay.get('rows_y') or []
            if ry and 'row_caps' in lay:
                lp_r = C.line_pitch(C.label_style(((ch.get('labels') or {}).get('data_row_cell') or [r])[0], st))
                y = ry[min(i - 1, len(ry) - 1)] + lp_r / 2.0 - len(lines) * C.line_pitch(ls) / 2.0
            else:
                y = (ry[min(i - 1, len(ry) - 1)] - 6.5) if ry else rows_bottom + 4
            x = 0.0
        for k, t in enumerate(lines):
            put(job, t, x, y + k * C.line_pitch(ls), ls, 'atitle')


# ------------------------------------------------------------------------------------------------ arrows
def _tval(s):
    if s['top']:
        v = C.parse_value((s['top'].get('lines') or [''])[-1].replace('x', ''))
        if v is not None:
            return abs(v)
    return s['value']


def arrows(job, ch, steps, lv, rest, P, lay, st):
    from waterfall import put_c
    opts = ch.get('options') or {}
    na = int((opts.get('arrows') or {}).get('count') or 0)
    pen = P.get('bracket_arrow') or P.get('dashed_mark') or P.get('series')
    if pen is None and na:
        col = ((opts.get('arrows') or {}).get('colors') or ['000000'])[0]
        pen = dict(color=col, width_pt=(P.get('axis') or P.get('connector') or {}).get('width_pt', 1.27), dash='solid')
    tot = [s for s in steps if s['kind'] in 'STE']
    pairs = [(a, b) for a, b in zip(tot, tot[1:])]
    if len(tot) > 2:
        pairs.append((tot[0], tot[-1]))
    texts = [r for r in rest if r.get('lines')]
    chosen = []
    used = set()
    if (opts.get('arrows') or {}).get('first_last') and len(tot) >= 2 and texts and na:
        # the short form's arrow runs from the first to the last total, whatever its label matches best (a subtotal
        # equal to the end level matched +18 % just as well)
        texts[-1]['_used'] = True
        chosen.append(((tot[0], tot[-1]), texts[-1]))
        texts = []
    for r in texts:
        if len(chosen) >= na:
            break
        t = ' '.join(r['lines']).strip()
        v = C.parse_value(t.replace('x', '').replace('X', '').replace('+', ''))
        if v is None:                       # '-20.2M (-16%)': the first number and its unit
            import re
            m = re.match(r'\s*([-+−(]?[$€£]?\d[\d,.]*\s*[%xXkKMB]?)', t)
            if m:
                t = m.group(1).strip()
                v = C.parse_value(t.replace('x', '').replace('X', '').replace('+', '').replace('(', '-'))
        best, be = None, 1e9
        for pi, (a, b) in enumerate(pairs):
            if pi in used:
                continue
            va, vb = _tval(a), _tval(b)
            if not va:
                continue
            if v is None:
                continue
            elif t.endswith('%'):
                e = abs((vb - va) / va * 100 - v) / max(abs(v), 1)
            elif t.lower().endswith('x'):
                e = abs(vb / va - v) / max(abs(v), 0.01)
            else:
                e = abs(abs(vb - va) - abs(v)) / max(abs(v), 1e-9)
            if e < be:
                best, be = pi, e
        if best is not None and be < 0.35:
            used.add(best)
            chosen.append((pairs[best], r))
            r['_used'] = True
    # labels whose number matches no pair (values derived from labels on a broken axis): first to last total
    for r in texts:
        if len(chosen) >= na or r.get('_used') or not any(ch_.isdigit() for ch_ in ' '.join(r['lines'])):
            continue
        free_p = [pi for pi in ([len(pairs) - 1] if len(tot) > 2 else []) + list(range(len(pairs))) if pi not in used]
        if not free_p:
            break
        used.add(free_p[0])
        chosen.append((pairs[free_p[0]], r))
        r['_used'] = True
    if not pen or not chosen:
        return
    chosen.sort(key=lambda c: c[0][0]['i'])
    starts = {a['id'] for (a, b), r in chosen}
    ends = {b['id'] for (a, b), r in chosen}
    wpen = pen['width_pt']
    for (a, b), r in chosen:
        ls = C.label_style(r, st)
        sx = a['cx'] + (a['bw'] / 6.0 if a['id'] in ends else 0.0)
        # gap above a label and the shortest stem scale with the box height (the reference tool: 0.01039 H and 0.0416 H, i.e. 3.99 and
        # 15.98 pt on a 384 pt box; measured on 72, 95, 236, 10, 152, 85 at box heights 352-384 pt, within 0.05 pt)
        gap_a, stem_a = ARR_GAP * job.h_pt, ARR_STEM * job.h_pt
        sy = a['label_top'] - gap_a
        ex, ey = b['cx'] - (b['bw'] / 6.0 if b['id'] in starts else 0.0), b['label_top'] - gap_a
        span = [s for s in steps if a['i'] <= s['i'] <= b['i']]
        level = min(min(s['label_top'] for s in span) - gap_a, sy - stem_a, ey - stem_a)
        # the label stays inside the chart box (a bracket must not run into the subtitle)
        level = max(level, C.metrics(ls)[1] + 0.523 * ls.size + 0.5)
        sy, ey = max(sy, level + 1.0), max(ey, level + 1.0)
        C.line(job, [(sx, sy), (sx, level), (ex, level), (ex, ey)], pen, 'arrow')
        hs = HEAD_K * wpen
        tip = ey + wpen
        C.path(job, [dict(pts=[(ex - hs / 2, tip - hs), (ex, tip), (ex + hs / 2, tip - hs)], closed=True)], pen['color'], None, 'head')
        for k, t in enumerate(r['lines']):
            put_c(job, t, (sx + ex) / 2.0, level - C.metrics(ls)[1] - 0.523 * ls.size + k * C.line_pitch(ls), ls, 'arrowlbl')


# ------------------------------------------------------------------------------------------------ legend
def legend(job, ch, steps, lay, st):
    from waterfall import put
    recs = (ch.get('labels') or {}).get('legend', [])
    if not recs:
        return
    cols = {}
    for s in ch.get('series') or []:
        cols[(s.get('name') or '').strip()] = s.get('color')
    for s in steps:
        for g in s['segs']:
            cols.setdefault((g.get('series') or '').strip(), g['color'])
    items = []
    for r in recs:
        nm = ' '.join(r.get('lines') or [])
        items.append((nm, cols.get(nm.strip()) or C.DEFAULT_SERIES[len(items) % 7], C.label_style(r, st)))
    ls = items[0][2]
    # the reference tool scales the legend with the chart picture: swatch 9.585 pt x box height / 384.2 (90 gallery legends, 0.02 pt);
    # entry pitch max(13.11 x the same scale, line pitch + 1.13) (see column_layout.leg_metrics)
    sw = 9.585 * job.h_pt / 384.2
    lp = max(13.11 * job.h_pt / 384.2, C.line_pitch(ls) + 1.13)
    wmax = max(C.text_width(nm, ls) for nm, _, _ in items) + sw + C.LEG_TEXT_GAP + 4
    hh = len(items) * lp
    pl, ptop, pw, ph = lay['plot']
    if ch.get('_new') and lay.get('below_y') is not None:
        # new data: the legend is one row under the category names, centred on the plot, never inside the plot
        # between bars and connectors (critic round 3); the gallery's in-plot spot (slide 5) needs a hand-placed frame
        gap_ = 14.0
        ws = [sw + C.LEG_TEXT_GAP + C.text_width(nm, s_) for nm, _, s_ in items]
        tot = sum(ws) + gap_ * (len(ws) - 1)
        y = lay['below_y'] + 6.0
        if tot <= job.w_pt - 8 and y + sw <= job.h_pt - 2:
            x = max(4.0, min(pl + pw / 2 - tot / 2, job.w_pt - 4 - tot))
            for (nm, col, s_), wd in zip(items, ws):
                C.rect(job, (x, y, sw, sw), col, 'legend', kind='fill')
                put(job, nm, x + sw + C.LEG_TEXT_GAP, y + sw / 2.0 - mid_top(s_), s_, 'legend')
                x += wd + gap_
            return
    boxes = [g['rect'] for s in steps for g in s['segs']]
    boxes += [(s['bx'], s['label_top'], s['bw'], s['y_top'] - s['label_top']) for s in steps]
    # value labels hanging below down bars
    boxes += [(s['bx'], s['y_bot'], s['bw'], BELOW_GAP + len((s['below'] or {}).get('lines') or [1]) * C.line_pitch(st))
              for s in steps if s.get('below') and 'y_bot' in s]

    def free(x, y):
        for (bx, by, bw, bh) in boxes:
            if x < bx + bw + LEG_MX and x + wmax > bx - LEG_MX and y < by + bh + 6 and y + hh > by - 6:
                return False
        return True
    spot = None
    # candidates: the plot left edge and LEG_MX right of every bar / label box (the reference tool keeps exactly that margin,
    # slide 5: swatch 13.79 pt right of the bar before it); rows from the plot top + LEG_DY down in 1 pt steps
    xs = sorted({pl} | {bx + bw + LEG_MX for (bx, by, bw, bh) in boxes if pl <= bx + bw + LEG_MX <= pl + pw - wmax})
    for y in [ptop + LEG_DY + j for j in range(int(max(1, ph - hh)))]:
        for x in xs:
            if free(x, y):
                spot = (x, y)
                break
        if spot:
            break
    if spot is None:
        spot = (pl + pw - wmax, ptop)
    x, y = spot
    for k, (nm, col, s_) in enumerate(items):
        yy = y + k * lp
        C.rect(job, (x, yy, sw, sw), col, 'legend', kind='fill')
        put(job, nm, x + sw + C.LEG_TEXT_GAP, yy + sw / 2.0 - mid_top(s_), s_, 'legend')


# ------------------------------------------------------------------------------------------------ group labels
def group_labels(job, ch, steps, lay, st):
    from waterfall import put_c
    recs = [r for r in (ch.get('labels') or {}).get('group_label', []) if not r.get('_used')]
    if not recs or lay.get('table'):
        return
    pl, ptop, pw, ph = lay['plot']
    y = ptop + ph + C.CAT_TOP_GAP + (lay.get('cat_rows', 1) + 1) * C.line_pitch(st)
    n = len(recs)
    for k, r in enumerate(recs):
        ls = C.label_style(r, st)
        cx = pl + pw * (k + 0.5) / n
        for j, t in enumerate(r.get('lines') or []):
            put_c(job, t, cx, y + j * C.line_pitch(ls), ls, 'group')


# ------------------------------------------------------------------------------------------------ free annotations
def free_annotations(job, ch, steps, rest, lay, st):
    """annotations that are neither down-bar values nor arrow labels: a non-numeric string with no axis title on the
    chart is the axis title (the reference tool's default title slot); others go above their anchor stack's label."""
    from waterfall import put, put_c
    has_title = bool((ch.get('labels') or {}).get('axis_title'))
    has_ticks = bool((ch.get('value_axis') or {}).get('ticks'))
    pl, ptop, pw, ph = lay['plot']
    sid = {s['id']: s for s in steps}
    for r in rest:
        if r.get('_used') or not r.get('lines'):
            continue
        ls = C.label_style(r, st)
        lines = r['lines']
        from waterfall import is_num
        numeric = is_num(lines[-1])
        if not numeric and not has_title:
            y = title_top(job, lines, ls)
            for k, t in enumerate(lines):
                put(job, t, 0.0, y + k * C.line_pitch(ls), ls, 'atitle')
            has_title = True
            continue
        s = sid.get((r.get('anchor') or {}).get('near_stack')) or steps[len(steps) // 2]
        y = s['label_top'] - len(lines) * C.line_pitch(ls)
        for k, t in enumerate(lines):
            put_c(job, t, s['cx'], y + k * C.line_pitch(ls), ls, 'ann')
        s['label_top'] = y
