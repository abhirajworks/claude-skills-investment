"""src/gen/column.py - Generate builder for the column family:
column, clustered_column, combo_column_line, floating_column.

One geometry for all four types (ADR-0001: native shapes only, drawn through common.py):
  * plot frame = layout.compute (shared, ADR-0021/0022): the user's options.plot_area {L, T, R, B, unit pt} used exactly,
                 else the prediction. Bars sit in layout's slots (half a gap beyond the first and last bar); options.bar_gap
                 = gap / bar width (default 0.5); clustered charts: options.cluster_gap between groups, no gap inside a
                 group, the frame hugs the outer bars and the axes sit half a cluster gap outside it.
  * value scale = the left value_axis ticks (min..max over the plot height); bars rise from max(min, 0); without an
                 axis the scale is 0..nice max.
  * separators = a white pen (pens role separator) on the 4 edges of every bar, as the reference tool draws them.
Furniture: axis lines, tick marks (length 0.008725 x box height), tick labels (end 0.00755 x H - 0.2 x (size-11) left
of the axis), right axis (dual_axis), grid lines, axis titles (last baseline at 0.0947 x H), stack-top labels (ADR-0015
gap via common.total_label), category labels (CAT_TOP_GAP), segment labels (B1), legends (right / bottom / top / inside),
reference lines with their annotation (value read from the annotation's number), marker series (dashed marks + labels),
combo series lines (lines_data y values on the left scale), data rows, CAGR arrows and cells, other annotations.
Every label string of the data is drawn once (S1 matches text by content).
Helpers: column_layout.py (geometry, furniture), column_diff.py (difference arrows), column_supp.py (data repairs of the
gen_data record; no per-slide table: everything comes from gen_data and the rules).
"""
import os, sys, re, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import common as C            # noqa: E402
import column_layout as CL    # noqa: E402
import column_supp as CS      # noqa: E402
import column_diff as CD      # noqa: E402

FAMILY = 'column'
TYPES = {'column', 'clustered_column', 'combo_column_line', 'floating_column'}


# ------------------------------------------------------------------------------------------------ helpers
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


def pens(ch, role):
    out = []
    for p in ch.get('pens') or []:
        if p.get('role') == role:
            out.append(dict(color=p.get('color') or '000000', width_pt=float(p.get('width_pt') or 0.75),
                            dash=p.get('dash') or 'solid', dash_pattern=_dash_fit(p),
                            cap=0 if (p.get('dash') or 'solid') != 'solid' else None))
    return out


def pen(ch, role, default=None):
    p = pens(ch, role)
    return p[0] if p else default


def recs(ch, role):
    return list((ch.get('labels') or {}).get(role) or [])


def lst(ch, rec, st):
    return C.label_style(rec, st)


_NUMRE = re.compile(r'[-+]?\$?\d[\d,]*(?:\.\d+)?')


def num_in(s):
    """first number in a string ('Average 82%' -> 82, 'Guinesss £62' -> 62)."""
    m = _NUMRE.search((s or '').replace('−', '-'))
    if not m:
        return None
    try:
        return float(m.group(0).replace('$', '').replace(',', ''))
    except ValueError:
        return None


def vtext(job, text, cx, y_edge, s, below=False, key=None):
    """a value label printed vertically (-90 deg, reads upward) in the bar's column: it starts 3 pt above the bar top
    (or ends 2 pt below a bar bottom). Used when a horizontal label is wider than its bar (narrow clustered bars)."""
    wd = C.text_width(text, s)
    ex = cx + C.VK.get(s.face, 0.35) * s.size
    y0 = (y_edge + 2.0 + wd) if below else (y_edge - 3.0)
    C.text(job, text, ex, y0, s, align='l', valign='baseline', angle=-90.0, key=key)


def _axis_shift(ch, G, cx, lines, s, clear=2.0):
    """new data (avoid_collisions): x shift that keeps a horizontal value label centred at cx 2 pt clear of the
    value-axis lines (the left axis, and the right axis of a dual-axis chart). Gallery records are drawn as measured."""
    if not ch.get('avoid_collisions') or not G.get('ticks'):
        return 0.0
    px, py, pw, ph = G['plot']
    wd = max(C.text_width(l, s) for l in lines)
    dx = 0.0
    if cx - wd / 2 < px + clear:
        dx = px + clear - (cx - wd / 2)
    if G.get('rticks') and cx + wd / 2 > px + pw - clear:
        dx = (px + pw - clear) - (cx + wd / 2)
    return dx


def _line_through_label(ch, G, tr, dx, lines, s):
    """new data: True when a combo series line passes through the value label printed above bar rect tr."""
    if not ch.get('avoid_collisions'):
        return False
    w_ = max(C.text_width(l, s) for l in lines) + 1.0
    gap_ = C.GM.total_origin_gap(s.face, s.size, 0)
    pad_, asc_, desc_ = C.metrics(s)
    y0 = tr[1] - gap_ - (len(lines) - 1) * C.line_pitch(s)
    y1 = tr[1] - gap_ + asc_ + desc_
    cx = tr[0] + tr[2] / 2 + dx + s.size / 6
    return any(CL._seg_hits(L.get('_pts') or [], cx - w_ / 2, cx + w_ / 2, y0, y1, m=1.0) for L in ch.get('lines_data') or [])


def _row_shift(job, st):
    """dashboard pages: when a panel without a value axis has a second title (the category-axis title printed under
    its category names, 247 '3 months ending'), the data rows of every panel on the page move down one title line so
    they stay level with each other and clear of that title (247: rows 10.4 pt under the default)."""
    for ch_ in (job.page or {}).get('charts') or []:
        if ch_.get('chart_type') not in ('column', 'clustered_column', 'combo_column_line', 'floating_column'):
            continue
        ats = ((ch_.get('labels') or {}).get('axis_title') or [])
        if len(ats) >= 2 and not ((ch_.get('value_axis') or {}).get('ticks')) and ((ch_.get('labels') or {}).get('data_row_cell')):
            return C.line_pitch(lst(ch_, ats[1], st))
    return 0.0


def _vertical(r):
    return abs(float(((r.get('style') or {}).get('angle_deg')) or 0.0)) > 45.0


# ------------------------------------------------------------------------------------------------ build
def _reroles(ch):
    """a bar's own value label filed as a line point label (the line runs through it, 167 '$0.52'): when its number
    is the bar's value and the bar has no stack-top label, it is the stack-top label (drawn above the bar)."""
    labs = ch.get('labels') or {}
    pts = labs.get('series_point_label') or []
    if not pts:
        return ch
    tops = labs.get('stack_top') or []
    have = {r.get('target') for r in tops}
    vals = {s['id']: sum((g.get('value') or 0.0) for g in s.get('segments') or []) for s in ch.get('stacks') or []}
    pref = {re.sub(r'[\d.,\s-]', '', ' '.join(r['lines']))[:1] for r in tops}
    keep, move = [], []
    for r in pts:
        t = r.get('target')
        v = num_in(' '.join(r.get('lines') or []))
        txt = ' '.join(r.get('lines') or [])
        dec = len(txt.split('.')[-1].rstrip('%MBK ')) if '.' in txt else 0
        if (t in vals and t not in have and v is not None and tops and len(r.get('lines') or []) == 1
                and abs(v - vals[t]) <= 0.51 * 10 ** (-dec) + 1e-9 and re.sub(r'[\d.,\s-]', '', txt)[:1] in pref):
            move.append(r)
            have.add(t)
        else:
            keep.append(r)
    if move:
        labs = dict(labs, series_point_label=keep, stack_top=tops + move)
        ch = dict(ch, labels=labs)
    return ch


def _split_growth_label(ch):
    """the data can merge a chart's title and its growth-arrow label into one annotation record (220 right:
    ['Average Time Spent ...', '+13%']). When the chart has a sloped arrow pen and no single-line growth label, the
    trailing '+13%' line becomes its own annotation (the arrow's label) and the rest stays the title."""
    kinds = (((ch.get('options') or {}).get('arrows') or {}).get('kinds') or {})
    if not kinds.get('sloped') or not any(p.get('role') == 'arrow_shaft' for p in ch.get('pens') or []):
        return ch
    labs = ch.get('labels') or {}
    ann = list(labs.get('annotation') or [])
    pct = re.compile(r'^\(?[-+]?\d[\d.,]*%\)?$')
    if any(len(r.get('lines') or []) == 1 and pct.match(r['lines'][0].strip()) for r in ann):
        return ch
    out = []
    for r in ann:
        ls = r.get('lines') or []
        if len(ls) >= 2 and pct.match(ls[-1].strip()):
            out.append(dict(r, lines=ls[:-1]))
            out.append(dict(r, lines=[ls[-1]]))
        else:
            out.append(r)
    return dict(ch, labels=dict(labs, annotation=out))


def build(prs, job):
    job.chart = _split_growth_label(_reroles(CS.merge(job)))
    ch = job.chart
    st = job.font()
    G = CL.geometry(job)
    if G is None:
        return
    H = job.h_pt
    G['row_shift'] = _row_shift(job, st)
    plot = G['plot']
    px, py, pw, ph = plot
    pb = py + ph
    used = set()          # label records drawn (id())

    # ---- grid lines first (behind the bars)
    gp = pen(ch, 'grid')
    if gp and any((L.get('color') or '').upper() == gp['color'].upper() for L in list(ch.get('lines_data') or []) + list(ch.get('overlays') or [])):
        gp = None            # that pen is the combo line, not a grid line
    graw = next((q for q in ch.get('pens') or [] if q.get('role') == 'grid'), None)
    if gp and graw and graw.get('count') and int(graw['count']) < max(1, len(G['ticks']) - 1):
        gp = None            # a 'grid' pen drawn once or twice is a single line (175: a grey series line), not a grid
    if gp and G['ticks']:
        for v, _ in G['ticks']:
            y = G['scale'](v)
            if abs(y - G['base_y']) > 0.5:
                C.line(job, [(px, y), (px + pw, y)], gp, 'grid')

    # ---- bars + separators
    sep = pen(ch, 'separator')
    for b in G['bars']:
        x, y, w, h = b['rect']
        if (h < 1.0 and h > 0) or (h == 0 and ch.get('chart_type') == 'floating_column'):
            # hairline rule (B0); a zero-length floating range [v, v] gets the same hairline so it has a mark
            C.line(job, [(x, y + h / 2), (x + w, y + h / 2)], dict(color=b['color'], width_pt=1.0), 'hair')
            continue
        C.rect(job, b['rect'], b['color'], b['id'])
    if sep:
        for b in G['bars']:
            x, y, w, h = b['rect']
            if h <= 0:
                continue
            for pts in (((x, y), (x + w, y)), ((x, y + h), (x + w, y + h)), ((x, y), (x, y + h)), ((x + w, y), (x + w, y + h))):
                C.line(job, pts, sep, 'sep')

    # ---- reference lines (+ their annotation)
    ann = recs(ch, 'annotation')
    refp = pens(ch, 'ref_line')
    # new data (the records carry the line's value): drawn last, so that the lines leave a gap at every value label, tick
    # and legend text and the label blocks keep clear of the text already drawn right of the plot
    late = bool(refp) and any(r.get('value') is not None for r in ann)
    if late:
        used.update(id(r) for r in ann if r.get('value') is not None)
    elif refp:
        CL.ref_lines(job, G, refp, ann, st, used)

    # ---- axes
    ap = pen(ch, 'axis')
    tp = pen(ch, 'tick')
    tick_len = 0.008725 * H
    if ap:
        C.line(job, [(px, G['base_y']), (px + pw, G['base_y'])], ap, 'axis')
        if G['ticks']:
            C.line(job, [(px, py), (px, pb)], ap, 'axis')
        if G['rticks']:
            C.line(job, [(px + pw, py), (px + pw, pb)], ap, 'axis')
    tick_recs = recs(ch, 'axis_tick')
    tick_style = lst(ch, tick_recs[0], st) if tick_recs else st
    gap = max(0.4, 0.00755 * H - 0.2 * (tick_style.size - 11))
    pool = {}
    for r in tick_recs:
        for l in r['lines']:
            pool.setdefault(l.strip(), []).append(r)
    def take(text):
        lstp = pool.get(text.strip())
        if lstp:
            r = lstp.pop(0)
            used.add(id(r))
            return lst(ch, r, st)
        return tick_style
    for v, t in G['ticks']:
        y = G['scale'](v)
        if tp:
            C.line(job, [(px, y), (px - tick_len, y)], tp, 'tick')
        C.text(job, t, px - gap, y, take(t), align='r', valign='middle', key='tick')
    for v, t in G['rticks']:
        y = G['rscale'](v)
        if tp:
            C.line(job, [(px + pw, y), (px + pw + tick_len, y)], tp, 'tick')
        s = take(t)
        C.text(job, t, px + pw + tick_len + 3.21 + 0.143 * (s.size - 11), y, s, align='l', valign='middle', key='rtick')

    CS.overlays(job, G, ch)
    CD.draw(job, G, ch, st, used)          # difference arrows (bracket / level) from the printed differences
    for lines in ch.get('_ov_used') or []:
        for role in ('annotation', 'free', 'cagr_cell', 'point_label'):
            for r in recs(ch, role):
                if r.get('lines') == lines and id(r) not in used:
                    used.add(id(r)); break
    # ---- combo series lines
    CL.series_lines(job, G, ch, st, used)
    # ---- marker series
    CL.markers(job, G, ch, st, used)

    # ---- stack-top / stack-bottom / segment labels
    bottoms = CL.float_bottoms(ch, G, used) if ch.get('chart_type') == 'floating_column' else {}
    for b in G['stacks']:
        for r in recs(ch, 'stack_top'):
            if r.get('target') == b['id'] and id(r) not in used:
                used.add(id(r))
                s = lst(ch, r, st)
                if _vertical(r):
                    x, y, w, h = b['rect']
                    if b.get('neg'):
                        vtext(job, r['lines'][0], b['cx'], y + h, s, below=True, key='top')
                    elif (ch.get('avoid_collisions') and b['top_rect'][1] - 3.0 - C.text_width(r['lines'][0], s) < py - 2.0
                          and h >= C.text_width(r['lines'][0], s) + 6.0):
                        # new data: a vertical label that would rise above the plot top goes inside its bar, reading
                        # upward from 3 pt under the bar top, in the bar's text colour
                        wd = C.text_width(r['lines'][0], s)
                        vtext(job, r['lines'][0], b['cx'], b['top_rect'][1] + 6.0 + wd, s.but(color=C.text_color(b.get('color') or '000000')), key='top')
                    else:
                        vtext(job, r['lines'][0], b['cx'], b['top_rect'][1], s, key='top')
                elif b.get('neg'):
                    x, y, w, h = b['rect']
                    CL.ctext(job, r['lines'], x + w / 2 + _axis_shift(ch, G, x + w / 2, r['lines'], s), y + h + 2.0, s, valign='top', key='top')
                else:
                    tr = b['top_rect']
                    dx = _axis_shift(ch, G, tr[0] + tr[2] / 2, r['lines'], s)
                    if ch.get('avoid_collisions') and tr[1] > G['base_y'] + 0.5:
                        # new data: a bar that ends below the zero line (floating [-12, -2]): its top label would sit on
                        # the zero line, so it goes just above that line (2 pt clear)
                        gap_ = C.GM.total_origin_gap(s.face, s.size, 0)
                        if tr[1] - gap_ - len(r['lines']) * C.line_pitch(s) < G['base_y'] + 2.0:
                            CL.ctext(job, r['lines'], tr[0] + tr[2] / 2 + dx + s.size / 6, G['base_y'] - 2.0, s, valign='bottom', key='top')
                            continue
                    if _line_through_label(ch, G, tr, dx, r['lines'], s):
                        # new data: a combo line runs through the label above the bar; the label goes inside the bar top
                        # (bar text colour) when the bar is tall enough, never under the line
                        hh = len(r['lines']) * C.line_pitch(s)
                        if tr[3] >= hh + 6.0:
                            CL.ctext(job, r['lines'], tr[0] + tr[2] / 2 + dx + s.size / 6, tr[1] + 3.0,
                                     s.but(color=C.text_color(b.get('color') or '000000')), valign='top', key='top')
                            continue
                    C.total_label(job, (tr[0] + dx + s.size / 6, tr[1], tr[2], tr[3]), r['lines'], s, key='top')
        for r in recs(ch, 'stack_bottom') + ([bottoms[b['id']]] if b['id'] in bottoms else []):
            if (r.get('target') == b['id'] or r is bottoms.get(b['id'])) and id(r) not in used:
                used.add(id(r))
                x, y, w, h = b['rect']
                if _vertical(r):
                    vtext(job, r['lines'][0], x + w / 2, y + h, lst(ch, r, st), below=True, key='bottom')
                else:
                    yb = y + h + 2.0
                    s_ = lst(ch, r, st)
                    hb = len(r['lines']) * C.line_pitch(s_)
                    if y + h < G['base_y'] - 0.5 and yb - 1.0 < G['base_y'] < yb + hb + 1.0:
                        yb = G['base_y'] + 2.0       # the low label would sit on the zero line: it goes under the line
                    CL.ctext(job, r['lines'], x + w / 2, yb, s_, valign='top', key='bottom')
    segs = {sg['id']: sg for sg in G['bars']}
    for r in recs(ch, 'segment'):
        sg = segs.get(r.get('target'))
        if sg is None:
            continue
        used.add(id(r))
        s = lst(ch, r, st)
        rr = sg['rect']
        # the reference tool centres an in-bar name in its bar when the block's HEIGHT fits, even when the text is a little wider
        # than the bar (171: 'Operating' / 'Income' 8 pt in a 36.8 pt bar); only a block that would reach past the
        # neighbouring slot (wider than bar + gap) or is taller than the bar goes out on a leader.
        wd = max(C.text_width(l, s) for l in r['lines'])
        hh = len(r['lines']) * C.line_pitch(s)
        room = rr[2] + 2 * max(0.0, G.get('gap_pt', 0.0))
        if hh <= rr[3] + 0.5 and wd <= max(room, rr[2] * 1.35):
            C.text_lines(job, r['lines'], rr[0] + rr[2] / 2 + s.size / 6, rr[1] + rr[3] / 2, s.but(color=((r.get('style') or {}).get('color') or C.text_color(sg['color']))),
                         align='c', valign='middle', key='seg')
            continue
        C.segment_label(job, (rr[0] + s.size / 6, rr[1], rr[2], rr[3]), r['lines'], s, fill=sg['color'], leader='auto', key='seg')

    # ---- category labels (centre of the stack, or of its group for clustered charts); under the baseline when the
    # baseline sits below the frame (floating columns without an axis)
    pb = max(pb, G['base_y'])
    for r in recs(ch, 'category'):
        c = G['cat_x'].get(r.get('target'), r.get('_cx'))
        if c is None:
            continue
        used.add(id(r))
        cs = lst(ch, r, st)
        ang = float(((r.get('style') or {}).get('angle_deg')) or 0.0)
        if abs(ang) > 0.5:          # rotated_text: -90 deg, the string ends CAT_TOP_GAP below the plot, centred on c
            pitch = C.line_pitch(cs)
            n_l = len(r['lines'])
            th = math.radians(ang); u = (math.cos(th), math.sin(th)); v = (-math.sin(th), math.cos(th))
            for k, l in enumerate(r['lines']):
                wd = C.text_width(l, cs)
                off = C.VK.get(cs.face, 0.35) * cs.size - (n_l - 1) * pitch / 2 + k * pitch
                ex, ey = c + off * v[0], pb + C.CAT_TOP_GAP + off * v[1]
                C.text(job, l, ex - wd * u[0], ey - wd * u[1], cs, align='l', valign='baseline', angle=ang, key='cat')
            continue
        CL.ctext(job, r['lines'], c, pb + C.CAT_TOP_GAP, cs, valign='top', key='cat')

    # ---- axis titles
    CL.axis_titles(job, G, ch, st, used)
    # ---- legend
    CL.legend(job, G, ch, st, used)
    # ---- data rows, CAGR, annotations, anything left
    CL.data_rows(job, G, ch, st, used)
    CL.cagr(job, G, ch, st, used)
    CL.headings(job, G, ch, st, used)
    CL.leftovers(job, G, ch, st, used)
    if late:
        CL.ref_lines(job, G, refp, ann, st, used)
