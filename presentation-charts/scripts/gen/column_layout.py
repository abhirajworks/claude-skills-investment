"""src/gen/column_layout.py - geometry and furniture helpers of the column family builder (src/gen/column.py).

geometry(job) -> dict(plot, scale, ticks, rscale, rticks, base_y, bars, stacks, groups, cat_x, layout)
All positions are chart points relative to the chart box (common.py frame). Constants are the reference tool defaults measured on
the gallery (see column.py docstring); per-chart layout settings come from chart['layout'] when the data has them.
"""
import os, re, math, json, dataclasses
import common as C
import layout as LY          # shared plot frame (ADR-0021)

CLUSTER_GAP = 0.5              # gap between clusters / bar width when the user gives no options.bar_gap
CAGR_LIFT = 17.7              # growth arrow: shaft end above the value label's layout top (median of 7 gallery arrows)
TITLE_BASE_K = 0.0947          # last baseline of the top axis title, x box height
DASH_TITLE_K = 0.083          # dashboard panel without value axis: title block bottom, x box height (247, 260)
DATA_ROW_K = 0.933             # data row layout top, x box height
_NUM_ONLY = re.compile(r'^\(?[-+−]?[$€£]?\d[\d,]*(?:\.\d+)?\s*[%MBKTx]?\)?$')


def _num(s):
    m = re.search(r'[-+−]?\d[\d,]*(?:\.\d+)?', (s or '').replace('−', '-'))
    if not m:
        return None
    try:
        return float(m.group(0).replace(',', ''))
    except ValueError:
        return None


def _is_num(s):
    return bool(_NUM_ONLY.match((s or '').strip()))


def _recs(ch, role):
    return list((ch.get('labels') or {}).get(role) or [])


GDI_FIX = {'dash': (3.0, 1.0), 'dashdot': (3.0, 1.0, 1.0, 1.0), 'dashdotdot': (3.0, 1.0, 1.0, 1.0, 1.0, 1.0)}


def _dash_fit(p):
    """custom dash pattern (units of the pen width) corrected for PowerPoint, which scales a custDash by the pen width
    rounded to whole device pixels (160: 2.54 pt draws dashes 6.3% long at 1600 px / 10 in). The gallery comparison
    renders at 1600 px; at other zooms the error is under one pixel per dash."""
    pat = p.get('dash_pattern')
    if not pat:
        # a named GDI+ dash (gallery 'dash' = 3:1) is written as that pattern, unscaled (PowerPoint's preset is 4:3)
        d = p.get('dash') or 'solid'
        return list(GDI_FIX[d]) if d in GDI_FIX else pat
    k = 1600 / 720.0
    w = float(p.get('width_pt') or 0.75) * k
    f = w / max(1.0, round(w))
    return [v * f for v in pat]


def _pens(ch, role):
    out = []
    for p in ch.get('pens') or []:
        if p.get('role') == role:
            out.append(dict(color=p.get('color') or '000000', width_pt=float(p.get('width_pt') or 0.75),
                            dash=p.get('dash') or 'solid', dash_pattern=_dash_fit(p),
                            cap=0 if (p.get('dash') or 'solid') != 'solid' else None))
    return out


def _progression(vals):
    v = sorted(vals)
    if len(v) < 2:
        return None
    d = [round(b - a, 9) for a, b in zip(v, v[1:])]
    return d[0] if all(abs(x - d[0]) < 1e-6 * max(1, abs(d[0])) for x in d) else None


# ------------------------------------------------------------------------------------------------ geometry
def right_room(job, ch, W, H):
    """pt the chart needs right of the plot for what the user's strings put there: a right-hand legend, the annotation
    of reference lines ('Average 82%'), the right value axis. Measured on the user's own text (fault class: legend
    over the last bar, right-hand labels off the slide)."""
    st = job.font()
    room = 0.0
    opt = (ch.get('options') or {}).get('legend') or {}
    pos = opt.get('position') or ch.get('legend_position')
    if pos == 'right':
        items = _legend_items(job, {}, ch, st, set())
        if items:
            ws = [(13.8 if it['marker'] == 'line' else C.LEG_SWATCH + C.LEG_TEXT_GAP) + max(C.text_width(l, _style(it['rec'], st)) for l in it['lines'])
                  for it in items]
            room = max(room, max(ws) + 12.0)
    ann_room, ann_new = 0.0, False
    if _pens(ch, 'ref_line'):
        for r in _recs(ch, 'annotation'):
            s = _style(r, st)
            ls = r.get('lines') or []
            if ls and (r.get('value') is not None or any(_num(l) is not None for l in ls)):
                ann_room = max(ann_room, max(C.text_width(l, s) for l in ls) + 2.95 + s.size / 6 + 4.0)
                ann_new = ann_new or r.get('value') is not None
    room = max(room, ann_room)
    rt = [t for a in (ch.get('options') or {}).get('value_axis_y') or [] if a.get('position') == 'right' for t in a.get('values') or []]
    if rt:
        rt_room = max(C.text_width(t, st) for t in rt) + 0.00875 * H + 3.2 + 4.0
        # new data: a reference-line label goes right of the right-axis tick labels (ref_lines), so both need room
        room = max(room, rt_room + ann_room if ann_new else rt_room)
    return room


def _clamp_right(job, ch, plot, W, H):
    px, py, pw, ph = plot
    room = right_room(job, ch, W, H)
    lim = W - room - 2.0
    if room > 0 and px + pw > lim and lim - px > 0.3 * W:
        return (px, py, lim - px, ph)
    return plot


def hidden_axis_min(lo, hi):
    span = max(hi - lo, 1e-9)
    e = math.floor(math.log10(span / 10.0))
    for k in range(e, e + 4):
        for m in (1, 2, 2.5, 5):
            step = m * 10 ** k
            a = math.floor(lo / step + 1e-9) * step
            b = math.ceil(hi / step - 1e-9) * step
            if (b - a) / step <= 3.0 + 1e-9:
                return a
    return lo


def geometry(job):
    ch = job.chart
    stacks = ch.get('stacks') or []
    if not stacks:
        return None
    W, H = job.w_pt, job.h_pt
    lay = dict(ch.get('layout') or {})       # user-level chart settings: axis_min, axis_max, slots_per_group, slot_index
    typ = ch.get('chart_type')
    used_extra = set()

    # ---- left ticks
    va = ch.get('value_axis') or {}
    ticks = [(float(t['value']), t['text']) for t in va.get('ticks') or [] if t.get('value') is not None]
    # ---- right axis (dual_axis): option values + numeric strings that extend the progression
    rvals = []
    for a in (ch.get('options') or {}).get('value_axis_y') or []:
        if a.get('position') == 'right':
            rvals = [t for t in a.get('values') or []]
    rticks = [(_num(t), t) for t in rvals if _num(t) is not None]
    extras = [(r, r['lines'][0]) for role in ('axis_title', 'series_end_label', 'free', 'series_start_label')
              for r in _recs(ch, role) if len(r['lines']) == 1 and _is_num(r['lines'][0])]
    pool = [t for _, t in ticks] + [t for _, t in rticks]
    for r in _recs(ch, 'axis_tick'):          # tick records beyond the listed ticks (e.g. the right axis '0')
        t = r['lines'][0] if r.get('lines') else None
        if t is None:
            continue
        if t in pool:
            pool.remove(t)
        else:
            extras.append((r, t))
    for tl, name in ((ticks, 'left'), (rticks, 'right')):
        changed = True
        while changed and len(tl) >= 2:
            changed = False
            step = _progression([v for v, _ in tl])
            if not step:
                break
            lo, hi = min(v for v, _ in tl), max(v for v, _ in tl)
            for r, s in extras:
                if id(r) in used_extra:
                    continue
                v = _num(s)
                if v is None:
                    continue
                if abs(v - (hi + step)) < 1e-6 or abs(v - (lo - step)) < 1e-6:
                    sid = (r.get('anchor') or {}).get('near_stack') or r.get('target')
                    if rticks and sid is not None:
                        side = 'right' if sid == stacks[-1]['id'] else ('left' if sid == stacks[0]['id'] else None)
                        if side and side != name:
                            continue
                    tl.append((v, s)); used_extra.add(id(r)); changed = True
                    break
        tl.sort()
    has_axis = bool(ticks)
    opts = ch.get('options') or {}
    # plot frame and bar slots from the shared layout (ADR-0021/0022): the user's plot_area / bar_gap / cluster_gap when
    # given (used exactly), else the prediction; a predicted frame is narrowed for the right-hand furniture
    LYo = LY.compute(ch, page=job.page, box_pt=(W, H))
    plot = LYo.plot
    if not LYo.given.get('plot_area'):
        plot = _clamp_right(job, ch, plot, W, H)
        if plot != LYo.plot:
            # the frame was narrowed for the right-hand text: the bars move into the narrowed frame too (the slots were
            # cut for the wider frame, so the last bar stood under the reference-line label, past the axis line)
            sl_, gap_, pitch_ = LY.compute_slots(ch, plot[0], plot[2])
            LYo = dataclasses.replace(LYo, plot=plot, slots=sl_, gap=gap_, pitch=pitch_)
    px, py, pw, ph = plot
    pb = py + ph

    # ---- values per segment
    def seg_values():
        out = []
        tops = {r.get('target'): _num(r['lines'][0]) for r in _recs(ch, 'stack_top') if r.get('lines')}
        bots = {}
        for r in _recs(ch, 'stack_bottom'):
            t = r.get('target') or (r.get('anchor') or {}).get('near_stack')
            bots[t] = _num(r['lines'][0])
        known_b = [v for v in bots.values() if v is not None]
        flo = float_lows(ch) if typ == 'floating_column' else {}
        for s in stacks:
            segs = []
            for g in s['segments']:
                v = g.get('value')
                lo = None
                rg = (ch.get('ranges') or {}).get(g.get('id'))
                if rg is not None:                             # recovered range [low, high] (floating / negative / missing)
                    segs.append((g, rg[1] - rg[0], rg[0]))
                    continue
                if v is None and typ != 'floating_column':   # value missing in the data: the printed top label
                    v = tops.get(s['id'])
                elif v is None:                      # floating column: top label, bottom label
                    hi = tops.get(s['id'])
                    lo = flo[s['id']][0] if s['id'] in flo else bots.get(s['id'], min(known_b) if known_b else 0.0)
                    if hi is not None:
                        v = hi - lo
                segs.append((g, v, lo))
            out.append(segs)
        return out
    sv = seg_values()
    tops = []
    for segs in sv:
        t = 0.0
        for g, v, lo in segs:
            t = (lo or 0) + (t if lo is None else 0) + (v or 0)
        tops.append(t)
    lows = [min(0.0, (lo or 0.0) if lo is not None else 0.0, ((lo or 0) + (v or 0)) if lo is not None else 0.0) for segs in sv for g, v, lo in segs]
    negs = [sum((v or 0) for g, v, lo in segs if lo is None and (v or 0) < 0) for segs in sv]
    if has_axis:
        # the frame spans the ticks (and any bar beyond them)
        vmin, vmax = ticks[0][0], ticks[-1][0]
    else:
        # no axis: the frame IS the bar union in the value direction (lowest bar bottom .. highest bar top)
        bots_ = []
        for segs, ng in zip(sv, negs):
            for g, v, lo in segs:
                if v is None:
                    continue
                bots_.append(min(lo, lo + v) if lo is not None else min(0.0, ng))
        vmin = float(lay['axis_min']) if lay.get('axis_min') is not None else min(bots_ or [0.0])
        vmax = float(lay['axis_max']) if lay.get('axis_max') is not None else max(tops + [1e-9])
    scale = C.Scale(vmin, vmax, pb, py)
    base_v = vmin if vmin > 0 else (0.0 if vmax > 0 else vmax)
    if not has_axis and typ == 'floating_column' and vmax > vmin:
        # no value axis: the frame is the bar union, and the reference tool draws the category baseline at the hidden axis
        # minimum, the 'nice' value below the lowest bar (290: bars $30M..$90M, hidden axis 25..100, the baseline
        # 16.9 pt under the lowest bar): the smallest nice step (1/2/2.5/5 x 10^k) whose covering axis has at
        # most 3 intervals
        base_v = hidden_axis_min(vmin, vmax)
    base_y = scale(base_v)
    rscale = None
    if rticks:
        rscale = C.Scale(rticks[0][0], rticks[-1][0], pb, py)

    # ---- groups and slots
    n = len(stacks)
    at = (opts.get('gap_columns') or {}).get('at')
    if at:
        groups, cur = [], []
        cut = set(int(a) for a in at)
        for i in range(n):
            cur.append(i)
            if i in cut:
                groups.append(cur); cur = []
        if cur:
            groups.append(cur)
    elif typ == 'clustered_column':
        groups = [list(range(n))]
    else:
        groups = [[i] for i in range(n)]
    clustered = typ in ('clustered_column', 'combo_column_line') and any(len(g) > 1 for g in groups)
    K = int(lay.get('slots_per_group') or 0)
    slots = lay.get('slot_index') if K and len(lay.get('slot_index') or []) == n else None
    n_slots = K * len(groups) if K else n
    sl = LYo.slots if (len(LYo.slots) == n and not K) else None
    if sl:
        w = sl[0][1]
        gap_g = LYo.gap
    elif clustered or K:
        c = opts.get('cluster_gap') if opts.get('cluster_gap') is not None else opts.get('bar_gap')
        c = float(c) if isinstance(c, (int, float)) else CLUSTER_GAP
        w = pw / (n_slots + len(groups) * c)           # one gap per group, half of it before the first and after the last
        gap_g = c * w
    else:
        w = pw / max(1, n)
        gap_g = 0.0
    bars, stk, cat_x = [], [], {}
    x = px
    for gi, g in enumerate(groups):
        k = K if slots else len(g)
        slot = (K or k) * w + gap_g
        bx = x + (slot - k * w) / 2
        if sl:
            bx = sl[g[0]][0]
            gc = (sl[g[0]][0] + sl[g[-1]][0] + sl[g[-1]][1]) / 2
        else:
            gc = bx + k * w / 2
        for j, i in enumerate(g):
            s = stacks[i]
            xx = bx + (slots[i] if slots else j) * w
            if sl:
                xx = sl[i][0]
            cat_x[s['id']] = gc if typ in ('clustered_column',) or (k > 1 and typ != 'column') else xx + w / 2
            ypos, yneg = base_v, base_v
            rects = []
            for gseg, v, lo in sv[i]:
                if v is None:
                    continue
                if lo is not None:
                    y0, y1 = lo, lo + v
                elif v >= 0:
                    y0, y1 = ypos, ypos + v; ypos = y1
                else:
                    y0, y1 = yneg + v, yneg; yneg = y0
                top, bot = scale(max(y0, y1)), scale(min(y0, y1))
                r = (xx, top, w, bot - top)
                rects.append(r)
                bars.append(dict(id=gseg['id'], rect=r, color=(gseg.get('color') or C.series_color(ch, gseg.get('series'), j)).upper(),
                                 stack=s['id']))
            if rects:
                t = min(r[1] for r in rects); b_ = max(r[1] + r[3] for r in rects)
                neg = ypos == base_v and yneg < base_v
                stk.append(dict(id=s['id'], rect=(xx, t, w, b_ - t), top_rect=(xx, t, w, b_ - t), neg=neg, cx=xx + w / 2, group=gi, gc=gc,
                                color=bars[-1]['color']))
            else:
                stk.append(dict(id=s['id'], rect=(xx, base_y, w, 0), top_rect=(xx, base_y, w, 0), neg=False, cx=xx + w / 2, group=gi, gc=gc))
        x += slot
    # clustered charts (gap_columns breaks): the measured / predicted frame hugs the outer bars (layout margin 0), but
    # the reference tool draws the axes, ticks and grid half a cluster gap outside them (150: 19.5 pt, 171: 18.4, 18: 9.4, 181: 2.9,
    # all within 0.5 pt of cluster_gap x bar / 2). The half gap is read off the slots (the gap after a cluster).
    bar_plot = plot
    half = 0.0
    if sl and at and typ in LY.CLUSTER_TYPES and n > 1:
        cut = sorted(int(a) for a in at if 0 <= int(a) < n - 1)
        gaps = [sl[k + 1][0] - (sl[k][0] + sl[k][1]) for k in cut]
        half = (sum(gaps) / len(gaps)) / 2.0 if gaps else 0.0
        if half > 0.05:
            plot = (px - half, py, pw + 2 * half, ph)
    else:
        half = 0.0
    cats = _recs(ch, 'category')
    if cats and not any(r.get('target') for r in cats):
        cat_units = groups if len(cats) == len(groups) else ([[i] for i in range(n)] if len(cats) == n else None)
        if cat_units:
            for r, g in zip(cats, cat_units):
                r['_cx'] = sum(stk[i]['gc'] if slots else stk[i]['cx'] for i in g) / len(g)
    return dict(plot=plot, bar_plot=bar_plot, cluster_half=half, scale=scale, ticks=ticks, rscale=rscale, rticks=rticks, base_y=base_y, bars=bars,
                stacks=stk, groups=groups, cat_x=cat_x, layout=lay, used_extra=used_extra, W=W, H=H, w=w)


def ctext(job, lines, x, y, st, valign='middle', key=None):
    """the reference tool-centred block: GDI+ layout box left = x - advance/2, so the pen sits one pad (size/6) right of the
    advance-centred position (measured on 142/158/160/175: every centred label 1/6 em right)."""
    return C.text_lines(job, lines, x + st.size / 6, y, st, align='c', valign=valign, key=key)


def rtext(job, s, x, y, st, valign='baseline', key=None):
    """the reference tool right-aligned string: pen = x - advance + pad (right axis titles end one pad past the box edge)."""
    return C.text(job, s, x + st.size / 6, y, st, align='r', valign=valign, key=key)


def stack_by_id(G, sid):
    for s in G['stacks']:
        if s['id'] == sid:
            return s
    return None


def _anchor_stack(G, r):
    a = r.get('anchor') or {}
    sid = r.get('target') or a.get('near_stack') or a.get('stack')
    return stack_by_id(G, sid) if sid else None


def _style(r, st):
    return C.label_style(r, st)


# ------------------------------------------------------------------------------------------------ reference lines
def ref_lines(job, G, refp, ann, st, used):
    """one horizontal line per ref_line pen across the plot at the value printed in its annotation; the annotation
    block is drawn right of the plot, vertically centred on the line."""
    px, py, pw, ph = G['plot']
    given = [r for r in ann if r.get('value') is not None]
    if given:
        return _ref_lines_new(job, G, refp, given, st, used)
    # a gallery record gives the value only as the number printed in its annotation (blocks of lines ending at a number,
    # highest first)
    blocks, cur = [], []
    pool = [r for r in ann if any(_num(l) is not None for l in r['lines'])]
    for r in pool:
        for l in r['lines']:
            cur.append(l)
            if _num(l) is not None:
                blocks.append((r, list(cur), _num(l))); cur = []
    if not blocks:
        return
    ordered = sorted(blocks, key=lambda b: -b[2])
    for k, (r, lines, v) in enumerate(ordered[:len(refp)] if len(refp) < len(ordered) else ordered):
        p = refp[k % len(refp)]
        y = G['scale'](v)
        if not (G['plot'][1] - 1 <= y <= G['plot'][1] + G['plot'][3] + 1):
            continue
        C.line(job, [(px, y), (px + pw, y)], p, 'ref')
        s = _style(r, st)
        # the lines' visual centres are spread one pitch apart around the line (142: 1 line; 160: 2-line block)
        y0 = y - (len(lines) - 1) * C.line_pitch(s) / 2.0
        for k_, l_ in enumerate(lines):
            C.text(job, l_, px + pw + 2.95 + s.size / 6, y0 + k_ * C.line_pitch(s), s, align='l', valign='middle', key='refann')
        used.add(id(r))


def _place_blocks(want, obstacles, lo, hi, gap=2.0, ogap=4.0):
    """1-D layout of label blocks want = [(wanted top, height)] given top to bottom: no block comes nearer than gap pt
    to another block or ogap pt to an obstacle (y0, y1) (text already drawn there, e.g. the legend), all inside lo..hi.
    Each block takes the free spot nearest its wanted top (on either side of an obstacle) below the block before it;
    when the last one runs past hi, the same is done upward from the bottom. None when they cannot fit."""
    def free(t, h):
        return all(not (t < b + ogap and a - ogap < t + h) for a, b in obstacles)

    def spots(t, h):
        return [t] + [a - ogap - h for a, _ in obstacles] + [b + ogap for _, b in obstacles]
    down, nxt = [], lo
    for t, h in want:
        ok = [s for s in spots(max(t, nxt), h) if s >= nxt and free(s, h)]
        inside = [s for s in ok if s + h <= hi]
        s = min(inside or ok or [max(t, nxt)], key=lambda s: abs(s - t))
        down.append(s)
        nxt = s + h + gap
    if down[-1] + want[-1][1] <= hi:
        return down
    up, nxt = [], hi
    for t, h in reversed(want):
        ok = [s for s in spots(min(t, nxt - h), h) if s + h <= nxt and free(s, h)]
        inside = [s for s in ok if s >= lo]
        s = min(inside or ok or [min(t, nxt - h)], key=lambda s: abs(s - t))
        up.append(s)
        nxt = s - gap
    up.reverse()
    return up if up[0] >= lo else None


def _ref_lines_new(job, G, refp, recs_, st, used):
    """new data (column_data): record k carries the value of pen k. Drawn after every other string, so each line runs
    across the plot at its value with a gap wherever it would cross a value label, point label, tick or legend text
    (common.line_clear_of_text). The label blocks sit right of the plot (right of the right tick labels on a combo), in
    line order top to bottom, each as near its own line as the other blocks and the text already there allow, inside
    the chart box."""
    px, py, pw, ph = G['plot']
    W, H = G['W'], G['H']
    x_lab = px + pw + 2.95
    if G['rticks']:
        # the right tick labels start tick_len + 3.21 pt right of the plot (column.build): the labels go right of them
        x_lab = px + pw + 0.008725 * H + 3.21 + max(C.text_width(t, st) for _, t in G['rticks']) + 6.0
    items = []
    for k, r in enumerate(recs_):
        used.add(id(r))
        v = float(r['value'])
        y = G['scale'](v)
        if not (py - 1 <= y <= py + ph + 1):          # never reached from column_data (it refuses such a spec)
            print('warning: reference line at %g is outside the value scale: not drawn' % v)
            continue
        s = _style(r, st)
        pitch = C.line_pitch(s)
        lines = [l for l in r['lines'] if l]
        items.append(dict(y=y, pen=refp[k % len(refp)], s=s, pitch=pitch, lines=lines, h=len(lines) * pitch,
                          w=max([C.text_width(l, s) for l in lines] + [0.0]) + s.size / 6))
    for it in items:
        C.line_clear_of_text(job, (px, it['y']), (px + pw, it['y']), it['pen'], 'ref')
    items = sorted([it for it in items if it['lines']], key=lambda it: it['y'])
    if not items:
        return
    wmax = max(it['w'] for it in items)
    obstacles = [(y0, y1) for x0, y0, x1, y1 in job.ink if x1 > x_lab - 2.0 and x0 < x_lab + wmax + 2.0]
    want = [(it['y'] - it['h'] / 2.0, it['h']) for it in items]
    tops = _place_blocks(want, obstacles, 0.0, H)
    if tops is None:
        tops = _place_blocks(want, [], 0.0, H) or [t for t, _ in want]
        print('warning: reference line labels do not all fit right of the plot without touching other text')
    if x_lab + wmax > W + 0.5:
        print('warning: a reference line label runs %.0f pt past the chart box (shorten it)' % (x_lab + wmax - W))
    for it, top in zip(items, tops):
        for k_, l_ in enumerate(it['lines']):
            C.text(job, l_, x_lab + it['s'].size / 6, top + (k_ + 0.5) * it['pitch'], it['s'], align='l', valign='middle',
                   key='refann')


# ------------------------------------------------------------------------------------------------ combo lines
def series_lines(job, G, ch, st, used):
    ld = ch.get('lines_data') or []
    sp = _pens(ch, 'series')
    if not ld:
        return
    lc = set((L.get('color') or '').upper() for L in ld)
    sp = sp + [q for q in _pens(ch, 'grid') if q['color'].upper() in lc]     # the extractor files a coloured series line under 'grid'
    lo, hi = G['scale'].vmin, G['scale'].vmax
    centres = []
    for g in G['groups']:
        ss = [G['stacks'][i] for i in g]
        centres.append(sum(s['cx'] for s in ss) / len(ss))
    for li, L in enumerate(ld):
        ys = L.get('y_values') or []
        sc = G['scale']
        if ys and G['rscale'] and (L.get('axis') == 'right' or (L.get('axis') is None and not all(lo - 1e-6 <= v <= hi + 1e-6 for v in ys if v is not None))):
            sc = G['rscale']
        cx = centres if len(centres) == len(ys) else [s['cx'] for s in G['stacks']][:len(ys)]
        pts = [(x, sc(v)) for x, v in zip(cx, ys) if v is not None]
        p = next((q for q in sp if q['color'].upper() == (L.get('color') or '').upper()), sp[li % len(sp)] if sp else
                 dict(color=L.get('color') or '000000', width_pt=2.0))
        if len(pts) >= 2:
            C.line(job, pts, p, 'series')
        L['_pts'] = pts
    pts = ld[0].get('_pts') or []
    placed = []
    # point labels: above the point of the anchored stack
    recs_pl = list(_recs(ch, 'series_point_label'))
    if ch.get('avoid_collisions') and recs_pl and pts:
        # new data: the line's values are printed only when EVERY label finds a free spot (no bar, bar label, other label,
        # axis or line segment under it); otherwise none is printed and the right axis carries the values, as on the
        # gallery's combo charts (158, 167, 178 print no line labels; 171 prints them only above the bars)
        trial = []
        for r in recs_pl:
            s = _anchor_stack(G, r)
            if s is not None:
                gi = s['group']
                P = pts[gi] if len(pts) == len(G['groups']) and gi < len(pts) else min(pts, key=lambda q: abs(q[0] - s['cx']))
            else:
                P = pts[-1]
            st_ = _style(r, st)
            res = _free_point_label(G, ch, st, P, r['lines'], st_, trial, pts)
            if not res[3]:
                trial = None
                break
            x_lab, y_lab, va = res[:3]
            w_ = max(C.text_width(l, st_) for l in r['lines']) + 1.0
            pd_, as_, de_ = C.metrics(st_)
            h_ = (len(r['lines']) - 1) * C.line_pitch(st_) + as_ + de_
            top_ = (y_lab - as_ - (len(r['lines']) - 1) * C.line_pitch(st_)) if va == 'bottom' else y_lab
            trial.append((x_lab - w_ / 2 + st_.size / 6, x_lab + w_ / 2 + st_.size / 6, top_, top_ + h_))
        if trial is None:
            print('warning: line value labels left out: they would touch a bar, a value label or the line (the right axis '
                  'shows the values; "labels": false on the line series silences this)')
            for r in recs_pl:
                used.add(id(r))
            recs_pl = []
    for r in recs_pl:
        s = _anchor_stack(G, r)
        if not pts:
            break
        if s is not None:
            gi = s['group']
            P = pts[gi] if len(pts) == len(G['groups']) and gi < len(pts) else min(pts, key=lambda q: abs(q[0] - s['cx']))
        else:
            P = pts[-1]
        st_ = _style(r, st)
        y_lab, va, x_lab = P[1] - 4.0, 'bottom', P[0]
        if ch.get('avoid_collisions'):         # new data: a point label never sits on a bar, a bar label or an axis
            x_lab, y_lab, va = _free_point_label(G, ch, st, P, r['lines'], st_, placed, pts)[:3]
        ctext(job, r['lines'], x_lab, y_lab, st_, valign=va, key='spl')
        w_ = max(C.text_width(l, st_) for l in r['lines']) + 1.0
        pd_, as_, de_ = C.metrics(st_)
        h_ = (len(r['lines']) - 1) * C.line_pitch(st_) + as_ + de_
        top_ = (y_lab - as_ - (len(r['lines']) - 1) * C.line_pitch(st_)) if va == 'bottom' else y_lab
        placed.append((x_lab - w_ / 2 + st_.size / 6, x_lab + w_ / 2 + st_.size / 6, top_, top_ + h_))
        used.add(id(r))


def _bar_label_boxes(G, ch, st):
    """boxes (x0, x1, y0, y1) of the value labels printed on the bars (above the top, or below a negative bar / a floating
    bar's bottom)."""
    out = []
    by = {b['id']: b for b in G['stacks']}
    for role in ('stack_top', 'stack_bottom'):
        for r in _recs(ch, role):
            b = by.get(r.get('target'))
            if not b or not r.get('lines'):
                continue
            s_ = _style(r, st)
            w_ = max(C.text_width(l, s_) for l in r['lines']) + 1.0
            h_ = len(r['lines']) * 1.25 * s_.size
            x, y, w, h = b['rect']
            below = b.get('neg') or role == 'stack_bottom'
            if below:
                y0, y1 = y + h + 2.0, y + h + 2.0 + h_
            else:          # common.total_label: the last line's layout top sits total_origin_gap above the bar top
                pad_, asc_, desc_ = C.metrics(s_)
                gap_ = C.GM.total_origin_gap(s_.face, s_.size, 0)
                y0 = y - gap_ - (len(r['lines']) - 1) * C.line_pitch(s_)
                y1 = y - gap_ + asc_ + desc_
            out.append((b['cx'] - w_ / 2 + s_.size / 6, b['cx'] + w_ / 2 + s_.size / 6, y0, y1))
    return out


def _seg_hits(pts, x0, x1, y0, y1, m=1.0):
    """True when the polyline pts passes through the box (x0..x1, y0..y1) grown by m."""
    for (ax, ay), (bx, by) in zip(pts, pts[1:]):
        for k in range(41):
            t = k / 40.0
            x, y = ax + (bx - ax) * t, ay + (by - ay) * t
            if x0 - m <= x <= x1 + m and y0 - m <= y <= y1 + m:
                return True
    return False


def _free_point_label(G, ch, st, P, lines, s_, placed, pts=()):
    """(y, valign) for a line point label (new data): the first spot, nearest the point first, whose box touches no bar
    value label, no other point label and no segment of the line: above or below the point, 4 pt away and then in 3 pt
    steps further out (the side away from the line first: above a peak, below a valley or an end point whose neighbour
    is higher). Last resort: above whatever is in the way."""
    w_ = max(C.text_width(l, s_) for l in lines) + 1.0
    h_ = len(lines) * 1.25 * s_.size
    boxes = _bar_label_boxes(G, ch, st) + list(placed)
    px, py, pw, ph = G['plot']

    pad_, asc_, desc_ = C.metrics(s_)
    lp_ = C.line_pitch(s_)
    nl = len(lines)
    h_ = (nl - 1) * lp_ + asc_ + desc_            # the block's layout height (as ctext draws it)

    # obstacles besides the bar value labels and the other point labels: the bar bodies (a label is never printed inside
    # a bar) and the axis lines (left value axis, right axis, zero line); the label stays between the two axes
    bar_like = []
    for b in G['bars']:
        bx, by_, bw, bh = b['rect']
        if bh > 0.2:
            bar_like.append((bx - 0.5, bx + bw + 0.5, by_ - 0.5, by_ + bh + 0.5))
    bar_like.append((px - 1.5, px + 1.5, py - 1.0, py + ph + 1.0))
    if G.get('rticks'):
        bar_like.append((px + pw - 1.5, px + pw + 1.5, py - 1.0, py + ph + 1.0))
    if G['base_y'] is not None:
        bar_like.append((px, px + pw, G['base_y'] - 1.0, G['base_y'] + 1.0))
    boxes = boxes + bar_like
    xc = P[0]
    lo_x, hi_x = px + 2.5, px + pw - 2.5
    if xc - w_ / 2 + s_.size / 6 < lo_x:
        xc = lo_x + w_ / 2 - s_.size / 6
    if xc + w_ / 2 + s_.size / 6 > hi_x:
        xc = hi_x - w_ / 2 - s_.size / 6

    def hit(y0):
        x0, x1 = xc - w_ / 2 + s_.size / 6, xc + w_ / 2 + s_.size / 6
        if any(b[0] < x1 and x0 < b[1] and b[2] < y0 + h_ and y0 < b[3] for b in boxes):
            return True
        return len(pts) > 1 and _seg_hits(pts, x0, x1, y0 + 0.15 * s_.size, y0 + h_ - 0.1 * s_.size)

    nb = [q for q in pts if q is not P and abs(q[0] - P[0]) < 1.6 * min(abs(a[0] - b[0]) for a, b in zip(pts, pts[1:]) if a[0] != b[0])] if len(pts) > 1 else []
    valley = bool(nb) and all(q[1] < P[1] - 1.0 for q in nb)
    order = ('down', 'up') if valley else ('up', 'down')
    y_min = TITLE_BASE_K * G['H'] + 3.0          # never into the axis-title band above the plot
    cands = []
    for k in range(14):
        for side in order:
            d = 4.0 + 3.0 * k
            y0 = P[1] - d - h_ if side == 'up' else P[1] + d
            if y0 < y_min or y0 + h_ > py + ph:
                continue
            if not hit(y0):
                return (xc, y0 + (nl - 1) * lp_ + asc_, 'bottom', True) if side == 'up' else (xc, y0, 'top', True)
            cands.append((k, side, y0))

    def cost(y0):
        # no free spot: the least bad one. Text over text or over the line costs 10 x the area, text over a bar body or
        # an axis 1 x; then the nearest
        x0, x1 = xc - w_ / 2 + s_.size / 6, xc + w_ / 2 + s_.size / 6
        c = 0.0
        for b in boxes:
            ov = max(0.0, min(x1, b[1]) - max(x0, b[0])) * max(0.0, min(y0 + h_, b[3]) - max(y0, b[2]))
            c += ov * (1.0 if b in bar_like else 10.0)
        if len(pts) > 1 and _seg_hits(pts, x0, x1, y0 + 0.15 * s_.size, y0 + h_ - 0.1 * s_.size):
            c += 10.0 * w_ * 2.0
        return c
    if cands:
        k, side, y0 = min(cands, key=lambda q: (cost(q[2]), q[0]))
        return (xc, y0 + (nl - 1) * lp_ + asc_, 'bottom', False) if side == 'up' else (xc, y0, 'top', False)
    y0 = max(y_min, P[1] - 4.0 - h_)
    return xc, y0 + (nl - 1) * lp_ + asc_, 'bottom', False


# ------------------------------------------------------------------------------------------------ marker series
def markers(job, G, ch, st, used):
    mk = _recs(ch, 'marker')
    if not mk:
        return
    dm = _pens(ch, 'dashed_mark')
    p = next((q for q in dm if q['dash'] == 'custom'), dm[0] if dm else None)
    if p is None:
        sp = _pens(ch, 'series')
        p = sp[0] if sp else dict(color='000000', width_pt=1.5)
    for r in mk:
        s = _anchor_stack(G, r)
        v = _num(r['lines'][0])
        if s is None or v is None:
            continue
        y = G['scale'](v)
        g = G['groups'][s['group']]
        x0 = G['stacks'][g[0]]['rect'][0]
        x1 = G['stacks'][g[-1]]['rect'][0] + G['stacks'][g[-1]]['rect'][2]
        if len(g) == 1:                       # 204: the mark is 1.25 x the bar width, centred
            e = 0.125 * (x1 - x0)
            x0, x1 = x0 - e, x1 + e
        elif G.get('cluster_half'):           # 18: a cluster's mark reaches half of the half cluster gap past its outer bars
            e = G['cluster_half'] / 2.0
            x0, x1 = x0 - e, x1 + e
        C.line(job, [(x0, y), (x1, y)], p, 'marker')
        st_ = _style(r, st)
        if len(g) > 1:
            # 18: the label sits above the mark's right end, its ink ending 5.4 pt past it, baseline 0.664 em above it
            C.text(job, r['lines'][0], x1 + 5.4, y - 0.664 * st_.size, st_, align='r', valign='baseline', key='marker')
        elif any(G['stacks'][i]['rect'][1] - 0.5 <= y <= G['stacks'][i]['rect'][1] + G['stacks'][i]['rect'][3] + 0.5 for i in g):
            # the mark crosses its bar (290: floating bars): the label sits 0.52 em above the mark, centred (measured)
            ctext(job, r['lines'], (x0 + x1) / 2, y - 0.52 * st_.size, st_, valign='bottom', key='marker')
        else:
            C.total_label(job, ((x0 + x1) / 2 - 1 + st_.size / 6, y - 0.76 * st_.size, 2, 0), r['lines'], st_, key='marker')
        used.add(id(r))


def data_row_top(G, ch, st):
    """layout top of the first data row: below the category block (measured 18, 220: block bottom + 11 pt)."""
    px, py, pw, ph = G['plot']
    pb = py + ph
    n = 1
    cs = st
    for r in _recs(ch, 'category'):
        n = max(n, len(r.get('lines') or []))
        cs = _style(r, st)
    return pb + C.CAT_TOP_GAP + n * C.line_pitch(cs) + 11.0 + float(G.get('row_shift') or 0.0)


# ------------------------------------------------------------------------------------------------ axis titles
def title_top(H, lines, st_):
    """layout top of the first line of a title in the reference tool's title slot: the block's last line ENDS at 0.100 x box height
    (142, 160, 167, 181, 204, 226 exact; the waterfall family shows the same slot)."""
    return max(0.0, 0.100 * H - len(lines) * C.line_pitch(st_))


def axis_titles(job, G, ch, st, used):
    """axis titles above the plot: the left one at the box left (layout x 0), the right one (dual axis, or a title
    anchored on the last stack) right-aligned on the box right; last baseline at TITLE_BASE_K x H. A multi-line title
    anchored on the first stack when the chart has data rows is the data-row caption (the data mis-roles it)."""
    px, py, pw, ph = G['plot']
    H, W = G['H'], G['W']
    first = G['stacks'][0]['id'] if G['stacks'] else None
    last = G['stacks'][-1]['id'] if G['stacks'] else None
    has_rows = bool(_recs(ch, 'data_row_cell'))
    cands = [r for r in _recs(ch, 'axis_title')] + [r for r in _recs(ch, 'free') if not _is_num(r['lines'][0])]
    if ch.get('chart_type') != 'combo_column_line':
        # a chart without line series has no series start label: a text of that role on the first stack is the left axis
        # title (150 'Shipments M'); it goes in the title row, not over the first bar
        cands = [r for r in _recs(ch, 'series_start_label') if len(r['lines']) == 1 and not _is_num(r['lines'][0])
                 and (r.get('anchor') or {}).get('near_stack') == first] + cands
    left_done = False
    for r in cands:
        if id(r) in G['used_extra'] or id(r) in used:
            continue
        lines = list(r['lines'])
        st_ = _style(r, st)
        sid = (r.get('anchor') or {}).get('near_stack')
        if has_rows and len(lines) == 1 and sid == last and _is_num(lines[0]):
            continue                                   # the row total, drawn by data_rows
        base = TITLE_BASE_K * H
        if has_rows and sid == first and (left_done or len(lines) > 1):
            top = data_row_top(G, ch, st)
            cell = next(iter(_recs(ch, 'data_row_cell')), None)
            cst = _style(cell, st) if cell else st_
            mid = top + C.metrics(cst)[1] - C.VK.get(cst.face, 0.35) * cst.size   # centre of the row's first line
            C.text_lines(job, lines, st_.size / 6, mid, st_, align='l', valign='middle', key='dcap')
        elif sid is not None and sid == last and sid != first and (G['rticks'] or r in _recs(ch, 'free')):
            y0 = title_top(H, lines, st_)
            xr = W
            if ch.get('avoid_collisions') and G['rticks']:
                # new data: the title ends where the right axis' tick labels end (the gallery's box-right title drifts
                # far from the axis when a legend sits right of the plot)
                xr = min(W, px + pw + 0.008725 * H + 3.21 + max(C.text_width(t, st) for _, t in G['rticks']) + st_.size / 6)
            for k, l in enumerate(lines):
                rtext(job, l, xr, y0 + k * C.line_pitch(st_), st_, valign='top', key='atitle')
        elif not G['ticks'] and G['stacks'] and (left_done or not _title_fits_above(G, ch, st, lines, st_)):
            # a chart without a value axis (dashboard panels): a title that has no room above the bars and their labels
            # (15: the CAGR arrow and '54.4M' reach the box top), or a second title once the top one is placed (247
            # '3 months ending'), is the category-axis title: centred on the plot, 4 pt under the category names
            # (15: both panels, 247 middle panel)
            y0 = _cat_block_bottom(G, ch, st) + 4.0
            G['below_title_bottom'] = y0 + len(lines) * C.line_pitch(st_)
            for k, l in enumerate(lines):
                ctext(job, [l], px + pw / 2, y0 + k * C.line_pitch(st_), st_, valign='top', key='atitle')
            left_done = True
        elif not G['ticks'] and G['stacks'] and (job.page or {}).get('is_dashboard'):
            # a dashboard panel without a value axis: the title block ends at 0.083 x the box height (247: 0.0846 on
            # three panels, 260: 0.0817), higher than the single-chart slot (0.100); x at the box left (the reference tool default)
            y0 = max(0.0, DASH_TITLE_K * H - len(lines) * C.line_pitch(st_))
            for k, l in enumerate(lines):
                C.text(job, l, st_.size / 6, y0 + k * C.line_pitch(st_), st_, align='l', valign='top', key='atitle')
            left_done = True
        else:
            y0 = title_top(H, lines, st_)
            for k, l in enumerate(lines):
                C.text(job, l, st_.size / 6, y0 + k * C.line_pitch(st_), st_, align='l', valign='top', key='atitle')
            left_done = True
        used.add(id(r))


def _cat_block_bottom(G, ch, st):
    """bottom of the category names under the plot (rotated names: their slanted extent)."""
    px, py, pw, ph = G['plot']
    pb = max(py + ph, G.get('base_y') or 0.0)
    out = pb
    for r in _recs(ch, 'category'):
        cs = _style(r, st)
        ang = abs(float(((r.get('style') or {}).get('angle_deg')) or 0.0))
        ls = r.get('lines') or []
        if not ls:
            continue
        if ang > 0.5:
            th = math.radians(ang)
            h = max(C.text_width(l, cs) for l in ls) * math.sin(th) + len(ls) * C.line_pitch(cs) * math.cos(th)
        else:
            h = len(ls) * C.line_pitch(cs)
        out = max(out, pb + C.CAT_TOP_GAP + h)
    return out


def _title_fits_above(G, ch, st, lines, st_):
    """True when a title in the reference tool's top title slot ends above everything the chart prints over its bars: the value
    labels (one line above the bar top) and a growth arrow with its label (CAGR_LIFT over the labels)."""
    tops = [s_['rect'][1] for s_ in G['stacks'] if s_['rect'][3] > 0]
    if not tops:
        return True
    lab = _recs(ch, 'stack_top')
    lst_ = _style(lab[0], st) if lab else st
    content = min(tops) - (C.GM.total_origin_gap(lst_.face, lst_.size, 0) if lab else 0.0)
    if _recs(ch, 'cagr_cell') or _pens(ch, 'arrow_shaft'):
        content -= CAGR_LIFT + 0.55 * lst_.size + 5.0 + C.line_pitch(lst_)
    return title_top(G['H'], lines, st_) + len(lines) * C.line_pitch(st_) + 2.0 <= content


# ------------------------------------------------------------------------------------------------ legend
def _legend_items(job, G, ch, st, used):
    """[{lines, color, marker, rec, pen?}] in drawing order. Preferred: ch['legend_items'] (one entry per swatch, in the
    order they are printed). Otherwise the legend label records (one record = several names -> one swatch each, taken
    from series[].color) plus line samples."""
    opt = (ch.get('options') or {}).get('legend') or {}
    lrecs = _recs(ch, 'legend')
    items = []
    if ch.get('legend_items'):
        pool = {}
        for it in ch['legend_items']:
            for l in it['lines']:
                pool[l] = pool.get(l, 0) + 1
        for it in ch['legend_items']:
            rec = dict(lines=it['lines'], style=it.get('style') or {})
            d = dict(lines=it['lines'], color=(it.get('color') or '000000').upper(), rec=rec,
                     marker='line' if it.get('kind') == 'line' else 'square')
            if it.get('pen'):
                d['pen'] = dict(it['pen'], cap=0 if (it['pen'].get('dash') or 'solid') != 'solid' else None)
            items.append(d)
        for r in lrecs:                           # the records the entries replace
            used.add(id(r))
        for role, rs in (ch.get('labels') or {}).items():       # mis-roled legend text (a 2nd line, a line-sample name)
            for r in rs:
                ls = r.get('lines') or []
                if role == 'legend' or r.get('target') or not ls or id(r) in used:
                    continue
                if all(pool.get(l, 0) > 0 for l in ls) and role in ('series_end_label', 'annotation', 'free', 'series_start_label', 'axis_title'):
                    for l in ls:
                        pool[l] -= 1
                    used.add(id(r))
        return items
    line_items = [r for r in _recs(ch, 'category') if not r.get('target') and '_cx' not in r]
    n_opt = int(opt.get('n') or 0)
    colors_used = set()
    series_cols = [s.get('color') for s in ch.get('series') or [] if s.get('color')]
    n_lines = sum(len(r['lines']) for r in lrecs)
    split_all = (len(lrecs) > 1 and any(len(r['lines']) > 1 for r in lrecs) and n_lines == len(series_cols)
                 and all(((r.get('anchor') or {}).get('swatch_color') or '').upper()
                         in [x.upper() for x in series_cols] for r in lrecs))
    if split_all:
        # several names merged into one legend record (18: 'Gujarat / Karnataka / Madhya' on one swatch): when the
        # legend's lines are as many as the series, every line is one entry and takes the series colours in order
        k_ = 0
        for r in lrecs:
            for l in r['lines']:
                items.append(dict(lines=[l], color=series_cols[k_].upper(), rec=r, marker='square'))
                k_ += 1
        lrecs = []
    for r in lrecs:
        col = ((r.get('anchor') or {}).get('swatch_color') or '').upper()
        lines = r['lines']
        if len(lrecs) == 1 and n_opt and len(lines) == n_opt:
            rest = [x.upper() for x in series_cols]
            if col and col in rest and rest.index(col) == len(rest) - 1:
                rest = rest[::-1]                 # the reference tool prints a right-hand legend in reverse stacking order
            for k, l in enumerate(lines):
                c = col if k == 0 and col else next((x for x in rest if x not in colors_used), '000000')
                colors_used.add(c)
                items.append(dict(lines=[l], color=c, rec=r, marker='square'))
        else:
            c = col or next((x.upper() for x in series_cols if x.upper() not in colors_used), '000000')
            colors_used.add(c)
            items.append(dict(lines=lines, color=c, rec=r, marker='square'))
    swatches = opt.get('swatch') or []
    if any(s_.startswith('line') for s_ in swatches):
        sp = _pens(ch, 'dashed_mark') or _pens(ch, 'series') or _pens(ch, 'legend_swatch')
        p = sp[0] if sp else dict(color='000000', width_pt=1.5)
        # several pens of the role: the legend sample is the one drawn as often as the legend has line samples
        # (290: the marks are custom dashes x12, the sample a plain 'dash' x1)
        nls = int(opt.get('line_samples') or 0)
        raw = [q for q in ch.get('pens') or [] if q.get('role') in ('dashed_mark', 'series', 'legend_swatch')]
        if nls and len(raw) > 1:
            k = next((i for i, q in enumerate(raw) if int(q.get('count') or 0) == nls and i > 0), None)
            if k is not None:
                q = raw[k]
                p = dict(color=q.get('color') or '000000', width_pt=float(q.get('width_pt') or 0.75), dash=q.get('dash') or 'solid',
                         dash_pattern=_dash_fit(q), cap=0 if (q.get('dash') or 'solid') != 'solid' else None)
        lr = line_items or [r for r in _recs(ch, 'annotation') if not any(_num(l) is not None for l in r['lines'])][:1]
        line_its = [dict(lines=r['lines'], color=p['color'], rec=r, marker='line', pen=p) for r in lr]
        # the legend lists its swatch kinds in print order: a line sample listed first is the first entry (18)
        items = (line_its + items) if (split_all and swatches and swatches[0].startswith('line')) else (items + line_its)
    return items


LINE_K = 13.48 / 9.228     # legend line sample length / swatch side (204)


def leg_metrics(H, s0):
    """legend swatch side and column pitch. The reference tool scales its legend with the chart picture: the swatch is 9.585 pt on a
    384.2 pt high chart box and proportional to the box height (measured on 90 gallery legends: 4.545 at 182 pt,
    8.786 at 352, 9.228 at 370, 10.833 at 434, all within 0.02 pt). The pitch between entries is the larger of
    13.11 pt x the same scale and the text line pitch + 1.13 pt (Arial 8-10: 13.11; Arial 11: 13.42; Century
    Gothic 11: 14.24; Century Gothic 12 at 352 pt: 15.43)."""
    k = H / 384.2
    return 9.585 * k, max(13.11 * k, C.line_pitch(s0) + 1.13)


def legend(job, G, ch, st, used):
    items = _legend_items(job, G, ch, st, used)
    if not items:
        return
    opt = (ch.get('options') or {}).get('legend') or {}
    px, py, pw, ph = G['plot']
    W, H = G['W'], G['H']
    s0 = _style(items[0]['rec'], st)
    sw, pitch = leg_metrics(H, s0)
    lp = C.line_pitch(s0)
    pos = opt.get('position') or ch.get('legend_position') or 'right'

    def entry_w(it):
        s = _style(it['rec'], st)
        return (LINE_K * sw + s.size / 6 if it['marker'] == 'line' else sw + C.LEG_TEXT_GAP + s.size / 6) + max(C.text_width(l, s) for l in it['lines'])

    def draw(it, x, y):
        s = _style(it['rec'], st)
        if it['marker'] == 'line':
            # line sample 1.4606 x the swatch side long (204: 13.48 at a 9.228 swatch); the text's layout box starts at
            # its end (pen one pad further, 204: 1.8 pt)
            C.line(job, [(x, y + sw / 2), (x + LINE_K * sw, y + sw / 2)], it['pen'], 'legend')
            tx = x + LINE_K * sw + s.size / 6
        else:
            C.rect(job, (x, y, sw, sw), it['color'], 'legend', kind='fill')
            tx = x + sw + C.LEG_TEXT_GAP + s.size / 6
        b0 = y + sw / 2 + C.LEG_BASE_K * s.size
        for k, l in enumerate(it['lines']):
            C.text(job, l, tx, b0 + k * lp, s, align='l', valign='baseline', key='legend')
        used.add(id(it['rec']))

    hts = [pitch + (len(it['lines']) - 1) * lp for it in items]
    if pos in ('right', 'inside'):
        # last swatch top at 0.7613 H (measured 142, 181, 18); the block is centred in the margin right of the plot
        y_last = 0.7613 * H
        top_lim = max(py - 6.0, 4.0)
        avail = (y_last + sw) - top_lim
        cols, cur, h = [], [], 0.0
        for it, ht in zip(items, hts):             # too many entries for the height: next column
            if cur and h + ht > avail:
                cols.append(cur); cur, h = [], 0.0
            cur.append((it, ht)); h += ht
        cols.append(cur)
        cw = [max(entry_w(it) for it, _ in c) - s0.size / 6 for c in cols]     # measured: text starts sw + 2.27 right of the swatch
        gap = 14.0
        tot = sum(cw) + gap * (len(cols) - 1)
        x = (px + pw + W - tot) / 2 + s0.size / 6
        x = min(x, W - tot - 2.0)
        if pos == 'right':                         # never over the last bar: the legend starts right of the plot
            x = max(x, px + pw + 4.0 + s0.size / 6)
        for c, wd in zip(cols, cw):
            y = y_last - (sum(ht for _, ht in c) - c[-1][1])
            for it, ht in c:
                draw(it, x, y)
                y += ht
            x += wd + gap
    else:
        widths = [entry_w(it) for it in items]
        # gap from an entry's text end to the next marker: 8.5 - pad before a swatch (bar_horizontal 212 / 213), 4.69
        # before a line sample (204); the row is centred on the plot centre + half a pad (204: 0.8 pt)
        gap_to = lambda it: 4.69 if it['marker'] == 'line' else 8.5 - s0.size / 6
        rows, cur, cw_ = [], [], 0.0
        for it, wd in zip(items, widths):          # wrap to the chart width
            if cur and cw_ + gap_to(it) + wd > W - 8:
                rows.append(cur); cur, cw_ = [], 0.0
            cw_ += wd + (gap_to(it) if cur else 0)
            cur.append((it, wd))
        rows.append(cur)
        y = (0.9435 * H if pos == 'bottom' else py + 2.0)
        for row in rows:
            tot = sum(wd for _, wd in row) + sum(gap_to(it) for it, _ in row[1:])
            x = px + pw / 2 - tot / 2 + s0.size / 12
            for k, (it, wd) in enumerate(row):
                draw(it, x, y)
                x += wd + (gap_to(row[k + 1][0]) if k + 1 < len(row) else 0.0)
            y += pitch


# ------------------------------------------------------------------------------------------------ data rows
def data_rows(job, G, ch, st, used):
    cells = _recs(ch, 'data_row_cell')
    caps = _recs(ch, 'data_row_caption')
    if not cells and not caps:
        return
    H = G['H']
    top = data_row_top(G, ch, st)
    px, py, pw, ph = G['plot']
    for r in cells:
        a = r.get('anchor') or {}
        s = stack_by_id(G, r.get('target') or a.get('stack'))
        if s is None:
            continue
        row = int(a.get('row') or 0)
        st_ = _style(r, st)
        cx = G['cat_x'].get(s['id'], s['cx'])
        if len(G['groups']) > 1 and any(len(g) > 1 for g in G['groups']) and s.get('group') is not None:
            cx = px + (s['group'] + 0.5) * (pw + st_.size) / len(G['groups'])     # 18: the table row spans plot + 1 em
        ctext(job, r['lines'], cx, top + row * C.line_pitch(st_), st_, valign='top', key='drow')
        used.add(id(r))
    for r in caps:
        st_ = _style(r, st)
        C.text_lines(job, r['lines'], st_.size / 6, top, st_, align='l', valign='top', key='dcap')
        used.add(id(r))
    # the row total: a numeric single-line title anchored on the last stack, left of the legend column (18)
    if cells and G['stacks']:
        last = G['stacks'][-1]['id']
        for r in _recs(ch, 'axis_title'):
            if id(r) in used or id(r) in G['used_extra'] or len(r['lines']) != 1 or (r.get('anchor') or {}).get('near_stack') != last:
                continue
            if _is_num(r['lines'][0]):
                st_ = _style(r, st)
                cst = _style(cells[0], st)
                C.text(job, r['lines'][0], px + pw + 15.4, top + C.metrics(cst)[1], st_, align='l', valign='baseline', key='drowtotal')
                used.add(id(r))
    # captions that the data mis-roles as axis titles (two-line titles anchored on the first stack below the plot)


# ------------------------------------------------------------------------------------------------ CAGR
def cagr(job, G, ch, st, used):
    """growth arrow over the bars (220, 15, 260, 247): a straight shaft from above the first bar centre to above the
    last bar centre, parallel to the bar tops (lift 3 x label size), arrowhead 6 w long, 2.67 w half-width (w = pen),
    tip 1 w past the shaft end. Its label (cagr_cell rows, or a '+61%' annotation) is centred 0.41 along the shaft,
    baseline 0.55 x size + 5 pt above it."""
    if any(o.get('role') == 'arrow_shaft' for o in ch.get('overlays') or []):
        return                                   # diff arrows are drawn as overlays (column_supp.py)
    cells = sorted(_recs(ch, 'cagr_cell'), key=lambda r: int((r.get('anchor') or {}).get('row') or 0))
    ap = _pens(ch, 'arrow_shaft')
    if cells and not ap and ((ch.get('options') or {}).get('cagr_column') or {}).get('columns'):
        return cagr_side_column(job, G, ch, st, used, cells)
    if not cells and ap and not _pens(ch, 'ref_line'):
        cells = [r for r in _recs(ch, 'annotation') if id(r) not in used and len(r['lines']) == 1
                 and re.match(r'^\(?[-+]?\d[\d.,]*%\)?$', r['lines'][0].strip())][:1]
    if not cells:
        return
    p = ap[0] if ap else dict(color='000000', width_pt=1.0)
    ss = [s for s in G['stacks'] if s['rect'][3] > 0] or G['stacks']
    tops = _recs(ch, 'stack_top')
    st_ = _style(cells[0], st)
    tst = _style(tops[0], st) if tops else st_
    # the shaft runs parallel to the value labels' tops, CAGR_LIFT above them (220, 247, 260, 15: 7.2-25.8 pt, dragged by
    # the authors; 17.7 is the median and exact on 220 right and 247 middle). A bar without a label: its top.
    gap_ = C.GM.total_origin_gap(tst.face, tst.size, 0) if tops else 0.0
    if len(ss) >= 2:
        a, b = ss[0], ss[-1]
        x0, y0, x1, y1 = a['cx'], a['rect'][1] - gap_ - CAGR_LIFT, b['cx'], b['rect'][1] - gap_ - CAGR_LIFT
        if ap:
            w = p['width_pt']
            C.line(job, [(x0, y0), (x1, y1)], p, 'arrow')
            ang = math.atan2(y1 - y0, x1 - x0); ca, sa = math.cos(ang), math.sin(ang)
            tip = (x1 + w * ca, y1 + w * sa)
            bx, by = tip[0] - 6 * w * ca, tip[1] - 6 * w * sa
            hw = 2.67 * w
            C.path(job, [dict(pts=[list(tip), [bx - hw * sa, by + hw * ca], [bx + hw * sa, by - hw * ca]], closed=True)],
                   p['color'], key='arrowhead')
        tx = x0 + 0.41 * (x1 - x0)
        ty = y0 + 0.41 * (y1 - y0)
    else:
        tx, ty = G['plot'][0] + G['plot'][2] / 2, G['plot'][1]
    lines = [l for r in cells for l in r['lines']]
    b_last = ty - (0.55 * st_.size + 5.0)
    ctext(job, lines, tx, b_last, st_, valign='bottom', key='cagr')
    for r in cells:
        used.add(id(r))


def cagr_side_column(job, G, ch, st, used, cells):
    """side column right of the chart (178): a header ('CAGR' over the years, underlined first line) above the plot top,
    one value per row at the centre of the segment (or bar) of the stack it is anchored to; values sharing a segment are
    stacked one line apart. The column is right-aligned to the chart box (centre = W - half the widest header line)."""
    px, py, pw, ph = G['plot']
    W = G['W']
    by_id = {s_['id']: s_ for s_ in G['stacks']}
    head = [r for r in cells if int((r.get('anchor') or {}).get('row') or 0) <= 1 and not re.search(r'%', r['lines'][0])]
    vals = [r for r in cells if r not in head]
    hs = [(_style(r, st), r) for r in head]
    wmax = max([C.text_width(r['lines'][0], s_) for s_, r in hs] + [30.0])
    cx = W - wmax / 2
    y = py - 7.2
    for s_, r in reversed(hs):
        ctext(job, r['lines'], cx, y, s_, valign='bottom', key='cagrh')
        y -= C.line_pitch(s_)
        used.add(id(r))
    seen = {}
    for r in vals:
        a = r.get('anchor') or {}
        s0 = by_id.get(a.get('stack')) or (G['stacks'][-1] if G['stacks'] else None)
        if s0 is None:
            continue
        s_ = _style(r, st)
        yc = s0['rect'][1] + s0['rect'][3] / 2
        k = seen.get(a.get('stack'), 0); seen[a.get('stack')] = k + 1
        ctext(job, r['lines'], cx, yc + (k - 0.5 * (sum(1 for q in vals if (q.get('anchor') or {}).get('stack') == a.get('stack')) - 1)) * 1.4 * C.line_pitch(s_), s_, valign='middle', key='cagrv')
        used.add(id(r))


def headings(job, G, ch, st, used):
    """a long text annotation on a chart without axis title is the sub-chart heading: left, at the axis-title row."""
    if any(id(r) not in used for r in _recs(ch, 'axis_title')):
        return
    for r in _recs(ch, 'annotation'):
        if id(r) in used or any(_num(l) is not None and len(l) < 12 for l in r['lines']):
            continue
        if sum(len(l) for l in r['lines']) < 15:
            continue
        st_ = _style(r, st)
        C.text_lines(job, r['lines'], st_.size / 6, TITLE_BASE_K * G['H'], st_, align='l', valign='bottom', key='heading')
        used.add(id(r))
        break


# ------------------------------------------------------------------------------------------------ leftovers
def leftovers(job, G, ch, st, used):
    """every label string not placed yet is drawn near its anchor (S1 matches text by content)."""
    px, py, pw, ph = G['plot']
    skip = {'blank'}
    k = 0
    for role, lst in (ch.get('labels') or {}).items():
        if role in skip:
            continue
        for r in lst:
            if id(r) in used or id(r) in G['used_extra']:
                continue
            if not r.get('lines'):
                continue
            st_ = _style(r, st)
            s = _anchor_stack(G, r)
            if role in ('series_end_label', 'series_start_label') and ch.get('chart_type') != 'combo_column_line' \
                    and not _is_num(r['lines'][0]):
                # a chart without line series has no series end / start labels: such a word is a piece of another
                # label the data split off (18: 'Pradesh' x2). It is left out, never printed over the bars.
                print('warning: slide label %r (%s) has no place in this chart and is left out' % (' '.join(r['lines']), role))
                used.add(id(r))
                continue
            if s is not None:
                ctext(job, r['lines'], s['cx'], s['rect'][1] - 18.0, st_, valign='bottom', key='extra')
            else:
                # no anchor: the label has no place on this chart. It is left out with a warning, never stacked in a
                # free column (188: eight orphan college names printed over the subtitle)
                print('warning: label %r (%s) has no anchor in the chart data and is left out' % (' '.join(r['lines']), role))
            used.add(id(r))


def float_lows(ch):
    """floating_column without values: {stack id: (low value, label record)} read from the printed low labels.
    The data files the low-end labels under several roles (stack_bottom with a target; stack_bottom / annotation /
    axis_tick / free anchored near a stack; a few anchored nowhere). A label belongs to a stack when it targets it,
    else when it is anchored near it and its number is below the stack's top label; the labels anchored nowhere fill
    the stacks still without a low in order (only numbers below that stack's top). Data, not positions: the numbers
    are the printed values the user gave."""
    tops = {r.get('target'): _num(r['lines'][0]) for r in _recs(ch, 'stack_top') if r.get('lines') and r.get('target')}
    out = {}
    taken = set()
    pool = []
    for role in ('stack_bottom', 'annotation', 'axis_tick', 'free'):
        for r in _recs(ch, role):
            ls = r.get('lines') or []
            if len(ls) != 1 or _num(ls[0]) is None:
                continue
            pool.append(r)
    for r in pool:                                     # 1) explicit targets
        t = r.get('target')
        if t and t in tops and t not in out:
            out[t] = (_num(r['lines'][0]), r); taken.add(id(r))
    for r in pool:                                     # 2) anchored near a stack, below its top
        if id(r) in taken:
            continue
        t = (r.get('anchor') or {}).get('near_stack')
        v = _num(r['lines'][0])
        if t and t in tops and t not in out and tops[t] is not None and v < tops[t]:
            out[t] = (v, r); taken.add(id(r))
    free = [r for r in pool if id(r) not in taken and not r.get('target') and not (r.get('anchor') or {}).get('near_stack')]
    for s in ch.get('stacks') or []:                   # 3) the unanchored ones, in order
        sid = s['id']
        if sid in out or tops.get(sid) is None:
            continue
        k = next((i for i, r in enumerate(free) if _num(r['lines'][0]) < tops[sid]), None)
        if k is not None:
            r = free.pop(k)
            out[sid] = (_num(r['lines'][0]), r)
    return out


def float_bottoms(ch, G, used):
    """floating_column: the data mis-roles some low-end labels (annotation / axis_tick / free). A numeric single-line
    record whose number equals the bar's low value, anchored on that stack (or anchored nowhere), is its bottom label."""
    rg = ch.get('ranges') or {}
    have = {r.get('target') for r in _recs(ch, 'stack_bottom') if r.get('target')}
    if not rg:
        return {sid: r for sid, (v, r) in float_lows(ch).items() if sid not in have and id(r) not in used}
    pool = [r for role in ('stack_bottom', 'annotation', 'axis_tick', 'free') for r in _recs(ch, role)
            if id(r) not in used and not r.get('target') and len(r.get('lines') or []) == 1 and _num(r['lines'][0]) is not None]
    out = {}
    for s in ch['stacks']:
        sid = s['id']
        if sid in have:
            continue
        lo = next((rg[g['id']][0] for g in s['segments'] if g['id'] in rg), None)
        if lo is None:
            continue
        cand = [r for r in pool if abs(_num(r['lines'][0]) - lo) < 0.5 and id(r) not in {id(x) for x in out.values()}]
        near = [r for r in cand if (r.get('anchor') or {}).get('near_stack') == sid]
        free = [r for r in cand if not (r.get('anchor') or {}).get('near_stack')]
        pick = (near or free or [None])[0]
        if pick is not None:
            out[sid] = pick
    return out
