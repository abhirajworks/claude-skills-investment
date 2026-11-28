"""label_roles.py - the full Label Role list (grill-2 Q5). Assigns a role to every string emf_to_spec left 'free'.

Roles already set by emf_to_spec: segment, stack_top, stack_end, category, axis_tick, legend, marker, slice_label,
point_label, series_point_label. This pass adds (rules in order, first match wins; P = plot box = union of the data
shapes; 'line height' = 1.25 x size):

  stack_bottom        a number just under a stack that reaches below the common baseline (negative bar, 131)
  grand_total         'Total = ...' / 'Total' / 'Total:' strings, and a number within 25 pt right of or below one (99, 162, 271)
  cagr_cell           a string starting 'CAGR', and numeric strings in the same column below a 'CAGR' header
  annotation          a string within 14 pt of a bracket, bracket_arrow, arrow_shaft or ref_line / crosshair pen
                      (+25%, -$0.79 (-32%), 'Average 60%')
  side_column_header  right of P (left edge > P right - 2), underlined or above the first cell of its column
  side_column_cell    right of P, in a column (left/right/centre aligned within 3 pt) of >= 2 strings that is data
                      (round 3: >= 60% numeric and no bare '0' tick, or >= 5 cells, or an underlined header)
  size_key_caption    (round 3, set first) a string centred inside the bubble size key circle (value + caption)
  right_note          (round 3) a column right of P that fails that data test and that no later rule claims
  data_row_caption    left of P (right edge < P left + 2) on a baseline shared with >= 2 strings under / over P
  data_row_cell       under (or over) P, on a baseline shared by >= 2 strings, centred within a stack's span
  series_end_label    v charts: right of P within 60 pt, centre inside the y-span of a segment of the last stack;
                      line charts: right of the last vertex of a series within 60 pt, within 12 pt of its y
  series_start_label  the same on the left of the first stack / first vertex
  point_label         bubble / scatter: a string inside a point or within 30 pt of its edge, or at a leader end
  category            v: under P, centre within a stack span (multi-line names); h: left of P, centre in a row
  group_label         under the category band, >= 2 strings on one baseline (v charts, not point charts)
  gantt_cell          gantt: every string that is not a header month/quarter (task, owner and duration columns)
  axis_title          above P (bottom edge <= P top + 2) and left-aligned with the chart (left <= P left + 15% W),
                      rotated strings left of P, or a centred string under the category/tick band
  chart_title         dashboards: bold string above P spanning its centre
  annotation          anything else inside P (or within 10 pt of it) that is not on a data shape
  free                the residual: outside P and matched by no rule (reported per type; target < 2%)
Multi-line continuation: a free string directly under (<= 1.6 line heights) a string with a role and aligned with it
(left, centre or right within 3 pt) takes that role.
"""
import math, re
from recover_values import centre, label_numbers


def bbox_of(l):
    from derive_features import text_box
    b = text_box(dict(text=l['text'], font=l['font'], size_pt=l['size_pt'], bold=l['bold'], italic=l['italic'],
                      x=l['x'], y=l['y'], angle_deg=l['angle_deg']))
    return b or (l['x'], l['y'], 1, l['size_pt'])


def assign(ctype, orient, labels, stacks, lines, recovery, box_emu, det=None):
    Wc = box_emu[2] / 12700
    rects = [sg['rect'] for st in stacks for sg in st['segments']] + [st['rect'] for st in stacks]
    items = (recovery or {}).get('items') or []
    for it in items:
        if 'cx' in it and 'r' in it:
            rects.append([it['cx'] - it['r'], it['cy'] - it['r'], 2 * it['r'], 2 * it['r']])
    pl = [L for L in lines if L['role'] in ('series', 'plot_frame', 'axis')]
    for L in pl:
        xs = [p[0] for p in L['pts']]; ys = [p[1] for p in L['pts']]
        rects.append([min(xs), min(ys), max(xs) - min(xs), max(ys) - min(ys)])
    if not rects:
        return
    P = [min(r[0] for r in rects), min(r[1] for r in rects)]
    P += [max(r[0] + r[2] for r in rects) - P[0], max(r[1] + r[3] for r in rects) - P[1]]
    PR, PB = P[0] + P[2], P[1] + P[3]
    B = {l['i']: bbox_of(l) for l in labels}
    C = {l['i']: centre(l) for l in labels}
    free = lambda l: l['role'] == 'free'
    def setr(l, r):
        l['role'] = r
    # round 3 (grill-2 Q13): the bubble size key's value and caption sit INSIDE its outlined circle, centred
    # ('100M / Units Sold / in 2017', 3; '2019 US / Sales ($M)', 244). They are size_key_caption, whatever emf_to_spec said.
    for sk in [ln for ln in lines if ln.get('role') == 'size_key' and ln.get('pts')]:
        xs = [p[0] for p in sk['pts']]; ys = [p[1] for p in sk['pts']]
        for l in labels:
            if l['role'] != 'blank' and min(xs) <= C[l['i']][0] <= max(xs) and min(ys) <= C[l['i']][1] <= max(ys):
                setr(l, 'size_key_caption')
    # tick strings of BOTH value axes (the spec's tick ids cover only the axis along the stacks): 141, 244
    axv = set()
    for k in ('value_axis_x', 'value_axis_y'):
        for a in (det or {}).get(k) or []:
            axv |= set(a['values'])
    from recover_values import AXIS_IDS
    for l in labels:
        if free(l) and (l['i'] in AXIS_IDS or (l['text'] in axv and label_numbers(l['text']))):
            setr(l, 'axis_tick')

    anno_pens = [L for L in lines if L['role'] in ('bracket', 'bracket_arrow', 'arrow_shaft', 'ref_line', 'crosshair', 'dashed_mark')]
    def near_pen(l):
        b = B[l['i']]
        for L in anno_pens:
            xs = [p[0] for p in L['pts']]; ys = [p[1] for p in L['pts']]
            if b[0] - 14 <= max(xs) and min(xs) <= b[0] + b[2] + 14 and b[1] - 14 <= max(ys) and min(ys) <= b[1] + b[3] + 14:
                return True
        return False

    # negative bars: a number just under a stack that reaches below the common baseline is that stack's label (131 '-1%')
    if orient == 'v' and stacks:
        import collections as _c
        base = _c.Counter(round(st['rect'][1] + st['rect'][3]) for st in stacks).most_common(1)[0][0]
        for l in labels:
            if l['role'] in ('category', 'free') and label_numbers(l['text']):
                c = C[l['i']]
                for st in stacks:
                    r = st['rect']
                    if r[1] + r[3] > base + 1 and r[0] - 2 <= c[0] <= r[0] + r[2] + 2 and 0 <= B[l['i']][1] - (r[1] + r[3]) <= 18:
                        setr(l, 'stack_bottom'); break
    # grand total
    # 'Total =', 'Total:', 'Total' alone, 'Total = 747MMT'; not 'Total Online Users' (an axis title, 145) and never a
    # category bar named 'Total' (waterfall 85)
    # 'Total = 747MMT' or a caption carrying it ('Sales (Total=$31B)', 101; '... (Total = $107.5B)', 277) always;
    # 'Total' / 'Total:' / 'Total of' alone only with a number right of it (<= 25 pt) or under it (<= 6 pt),
    # otherwise it is a column header (9, 19)
    def adj_num(t):
        bt = B[t['i']]
        for l in labels:
            if l is not t and l['role'] in ('free', 'stack_top', 'side_column_cell') and label_numbers(l['text']):
                c = C[l['i']]
                if (0 <= c[0] - (bt[0] + bt[2]) <= 25 and abs(c[1] - (bt[1] + bt[3] / 2)) <= 4) or \
                        (0 <= B[l['i']][1] - (bt[1] + bt[3]) <= 6 and abs(c[0] - (bt[0] + bt[2] / 2)) <= max(bt[2], B[l['i']][2]) / 2 + 4):
                    return True
        if re.match(r'^\s*total\s+of', t['text'], re.I):   # 'Total of / average / costs = / $44,060' (33)
            for l in labels:
                if label_numbers(l['text']) and 0 <= B[l['i']][1] - bt[1] <= 60 and abs(C[l['i']][0] - (bt[0] + bt[2] / 2)) <= 30:
                    return True
        return False
    tot = [l for l in labels if re.search(r'\btotal\s*=', l['text'], re.I)
           or (re.match(r'^\s*total\s*(of\s*)?:?\s*$', l['text'], re.I) and adj_num(l))]
    # round 3 (grill-2 Q12): a bare 'Total' at the foot of a CAGR column ('Total 9%', slide 29) is the CAGR of the total,
    # not a grand total. It is left for the CAGR rule below.
    if any(l['text'].strip().upper().startswith('CAGR') for l in labels):
        tot = [l for l in tot if not re.match(r'^\s*total\s*:?\s*$', l['text'], re.I)]
    for l in tot:
        if l['role'] in ('free', 'stack_top', 'side_column_cell') or (l['role'] == 'category' and re.search(r'\btotal\s*=', l['text'], re.I)):
            setr(l, 'grand_total')
    for l in labels:
        if free(l) and label_numbers(l['text']):
            c = C[l['i']]
            for t in tot:
                bt = B[t['i']]
                if (0 <= c[0] - (bt[0] + bt[2]) <= 25 and abs(c[1] - (bt[1] + bt[3] / 2)) <= 4) or \
                        (0 <= B[l['i']][1] - (bt[1] + bt[3]) <= 6 and abs(c[0] - (bt[0] + bt[2] / 2)) <= max(bt[2], B[l['i']][2]) / 2 + 4):
                    setr(l, 'grand_total'); break
    # grill-3 Q7: 'Total <words> =' over up to 3 stacked, centred lines ('Total 2020 Coffee' / 'Production =' /
    # '169.6M 60-kg Bags', 210's donut centre). Joined text must match \btotal\b[^=]{0,40}=. Every line of the block
    # becomes grand_total; `placement` says where it sits: ring_centre (inside a pie/donut, within 0.5 r of the centre),
    # else top_right / top_left / inside_plot / outside_plot by its centre against the plot box P.
    def block_below(t):
        blk, cur = [t], t
        for _ in range(3):
            bc, nxt = B[cur['i']], None
            for l in labels:
                if l in blk:
                    continue
                bl = B[l['i']]
                if 0 <= bl[1] - bc[1] <= 1.8 * cur['size_pt'] and abs(C[l['i']][0] - C[cur['i']][0]) <= 8:
                    nxt = l; break
            if not nxt:
                break
            blk.append(nxt); cur = nxt
        return blk
    for t in labels:
        if not re.match(r'^\s*total\b', t['text'], re.I) or t['role'] == 'grand_total':
            continue
        blk = block_below(t)
        joined = ' '.join(l['text'] for l in blk)
        m = re.search(r'\btotal\b[^=]{0,40}=', joined, re.I)
        if not m:
            continue
        use = blk if re.search(r'=\s*\S', joined) else blk
        cx = sum(C[l['i']][0] for l in use) / len(use); cy = sum(C[l['i']][1] for l in use) / len(use)
        pl = None
        for it in items:
            if 'cx' in it and 'r' in it and math.hypot(cx - it['cx'], cy - it['cy']) <= 0.5 * it['r']:
                pl = 'ring_centre'; break
        if pl is None and ctype == 'pie':
            if abs(cx - (P[0] + P[2] / 2)) <= P[2] * 0.25 and abs(cy - (P[1] + P[3] / 2)) <= P[3] * 0.25:
                pl = 'ring_centre'
        if pl is None:
            inside_p = P[0] <= cx <= PR and P[1] <= cy <= PB
            pl = 'inside_plot' if inside_p else ('top_right' if cy < P[1] and cx > P[0] + P[2] / 2 else
                                                 'top_left' if cy < P[1] else 'outside_plot')
        for l in use:
            setr(l, 'grand_total'); l['placement'] = pl
    for l in labels:
        if l['role'] == 'grand_total' and 'placement' not in l:
            c = C[l['i']]
            l['placement'] = ('inside_plot' if P[0] <= c[0] <= PR and P[1] <= c[1] <= PB else
                              'top_right' if c[1] < P[1] and c[0] > P[0] + P[2] / 2 else
                              'top_left' if c[1] < P[1] else 'outside_plot')
    # CAGR
    cag = [l for l in labels if free(l) and l['text'].strip().upper().startswith('CAGR')]
    for l in cag:
        setr(l, 'cagr_cell')
    for h in cag:
        bh = B[h['i']]
        for l in labels:
            if free(l) and label_numbers(l['text']) and B[l['i']][1] > bh[1] and abs(C[l['i']][0] - (bh[0] + bh[2] / 2)) <= max(bh[2] / 2, 12):
                setr(l, 'cagr_cell')
    if cag:   # the 'Total' caption left of the CAGR-of-total cell (29)
        cells = [l for l in labels if l['role'] == 'cagr_cell']
        for l in labels:
            if free(l) and re.match(r'^\s*total\s*:?\s*$', l['text'], re.I) and any(
                    abs(C[c['i']][1] - C[l['i']][1]) <= 4 and 0 <= C[c['i']][0] - C[l['i']][0] <= 40 for c in cells):
                setr(l, 'cagr_cell')
    for l in labels:
        if free(l) and near_pen(l):
            setr(l, 'annotation')

    # side columns (right of P)
    right = [l for l in labels if free(l) and B[l['i']][0] >= PR - 2 and not l['angle_deg']]
    def columns(group):
        cols = []
        for l in sorted(group, key=lambda l: B[l['i']][1]):
            b = B[l['i']]
            for col in cols:
                cb = B[col[0]['i']]
                if abs(b[0] - cb[0]) <= 3 or abs(b[0] + b[2] - cb[0] - cb[2]) <= 3 or abs(b[0] + b[2] / 2 - cb[0] - cb[2] / 2) <= 3:
                    col.append(l); break
            else:
                cols.append([l])
        return cols
    def is_data_column(col, rest, has_header):
        """round 3 (grill-2 Q12): an aligned group right of P is a Side Column only if it is data: >= 60% numeric cells
        (not an axis: no bare '0' tick), or (horizontal charts only) >= 5 cells, one per bar (241's text column of investments), or an underlined header.
        Otherwise it is a Right Note: wrapped series labels beside the last stack (20, 22, 107), legend text (40),
        secondary-axis ticks (175), a Total caption (33)."""
        nums = [x for x in rest if label_numbers(x['text'])]
        if any(re.match(r'^\s*0\s*$', x['text']) for x in rest):
            return False
        return has_header or (len(rest) >= 5 and orient == 'h') or (len(rest) >= 2 and len(nums) >= 0.6 * len(rest))
    rejected = set()
    for col in columns(right):
        if len(col) >= 2:
            col.sort(key=lambda l: B[l['i']][1])
            top = col[0]
            hdr = bool(top['underline'] or not label_numbers(top['text']) and all(label_numbers(x['text']) for x in col[1:]))
            rest = col[1:] if hdr else col
            if not is_data_column(col, rest, bool(top['underline'])):
                rejected.update(x['i'] for x in col)   # left free for the later rules; leftovers become right_note
                continue
            if hdr:
                setr(top, 'side_column_header')
            for x in rest:
                setr(x, 'side_column_cell')
    for l in right:   # an underlined string right of P with no column under it is still a header
        if free(l) and l['underline']:
            setr(l, 'side_column_header')

    # data rows under / over P (v charts) or left/right of P on a row (h charts handled by side columns)
    def rows(group):
        out = []
        for l in sorted(group, key=lambda l: B[l['i']][1] + B[l['i']][3]):
            bl = B[l['i']][1] + B[l['i']][3]
            for r in out:
                if abs(B[r[0]['i']][1] + B[r[0]['i']][3] - bl) <= 1.5:
                    r.append(l); break
            else:
                out.append([l])
        return out
    under = [l for l in labels if l['role'] in ('free', 'category') and (B[l['i']][1] >= PB - 1 or B[l['i']][1] + B[l['i']][3] <= P[1] + 1)
             and not l['angle_deg']]
    spans = [(st['rect'][0], st['rect'][0] + st['rect'][2]) for st in stacks] if orient == 'v' else []
    # round 3 (grill-2 Q12): a clustered chart's data-row cell sits at the CLUSTER centre, which can fall in the gap
    # between two bars (18). Bars closer than 0.6 x the median bar width are merged into one span.
    if spans:
        ws = sorted(b - a for a, b in spans); mw = ws[len(ws) // 2]
        merged = []
        for a, b in sorted(spans):
            if merged and a - merged[-1][1] <= 0.6 * mw:
                merged[-1] = (merged[-1][0], max(b, merged[-1][1]))
            else:
                merged.append((a, b))
        spans = spans + [m for m in merged if m not in spans]
    cat_bottom = max((B[l['i']][1] + B[l['i']][3] for l in labels if l['role'] == 'category'), default=None)
    for r in rows(under):
        cells = [l for l in r if any(a - 3 <= C[l['i']][0] <= b + 3 for a, b in spans) and B[l['i']][0] >= P[0] - 2]
        cl = min((B[l['i']][0] for l in cells), default=PR)
        # caption: starts left of P and ends before the first cell (it may overhang the plot edge, 13)
        caps = [l for l in r if l not in cells and B[l['i']][0] <= P[0] + 2 and B[l['i']][0] + B[l['i']][2] <= cl - 2]
        if not caps:   # the leftmost string is the only non-number of a row of numbers (12: under the first column)
            srt = sorted(r, key=lambda l: B[l['i']][0])
            if len(srt) >= 3 and not label_numbers(srt[0]['text']) and all(label_numbers(l['text']) for l in srt[1:]):
                caps = [srt[0]]; cells = srt[1:]
        below_cats = cat_bottom is not None and min(B[l['i']][1] for l in r) >= cat_bottom - 1
        # a captioned row of TEXT cells under the category labels is a data row too ('Share Leader: Apple ...', 92)
        if caps and len(cells) >= 2 and (sum(1 for l in cells if label_numbers(l['text'])) >= 0.5 * len(cells) or below_cats):
            # a captioned row of numbers is a data row even when emf_to_spec called its cells 'category' (13)
            for l in caps:
                if free(l) or l['role'] == 'category':   # 12: the caption overlaps the first column's span
                    setr(l, 'data_row_caption')
            for l in cells:
                if free(l) or (l['role'] == 'category' and label_numbers(l['text'])):
                    setr(l, 'data_row_cell')
        elif len(cells) >= 2 and all(label_numbers(l['text']) for l in cells) and any(l['role'] == 'free' for l in cells):
            for l in cells:
                if free(l):
                    setr(l, 'data_row_cell')

    # series end / start labels
    if orient == 'v' and stacks:
        last = max(stacks, key=lambda s: s['rect'][0]); first = min(stacks, key=lambda s: s['rect'][0])
        for l in labels:
            if not free(l):
                continue
            b, c = B[l['i']], C[l['i']]
            for st, side in ((last, 'end'), (first, 'start')):
                r = st['rect']
                ok_x = 0 <= b[0] - (r[0] + r[2]) <= 60 if side == 'end' else 0 <= r[0] - (b[0] + b[2]) <= 60
                if ok_x and any(sg['rect'][1] - 2 <= c[1] <= sg['rect'][1] + sg['rect'][3] + 2 for sg in st['segments']):
                    setr(l, 'series_%s_label' % side); break
    for L in [L for L in lines if L['role'] == 'series' and len(L['pts']) >= 2]:
        pts = sorted(L['pts'])
        for l in labels:
            if free(l):
                b, c = B[l['i']], C[l['i']]
                if 0 <= b[0] - pts[-1][0] <= 60 and abs(c[1] - pts[-1][1]) <= 12:
                    setr(l, 'series_end_label')
                elif 0 <= pts[0][0] - (b[0] + b[2]) <= 60 and abs(c[1] - pts[0][1]) <= 12:
                    setr(l, 'series_start_label')

    # point labels (bubble / scatter): names next to a point
    pts_ = [it for it in items if 'cx' in it and 'r' in it]
    if pts_:
        for l in labels:
            if free(l):
                c = C[l['i']]
                d = min(math.hypot(c[0] - q['cx'], c[1] - q['cy']) - q['r'] for q in pts_)
                if d <= 30:
                    setr(l, 'point_label')
    # category (multi-line names, rotated category labels)
    for l in labels:
        if not free(l):
            continue
        b, c = B[l['i']], C[l['i']]
        if orient == 'v' and stacks and b[1] >= PB - 1 and b[1] - PB <= 70 and any(st['rect'][0] - 3 <= c[0] <= st['rect'][0] + st['rect'][2] + 3 for st in stacks):
            setr(l, 'category')
        elif orient == 'h' and stacks and b[0] + b[2] <= P[0] + 2 and any(st['rect'][1] - 2 <= c[1] <= st['rect'][1] + st['rect'][3] + 2 for st in stacks):
            setr(l, 'category')
        elif orient == 'v' and stacks and l['angle_deg'] and C[l['i']][1] >= PB - 1:
            setr(l, 'category')
    # group labels: under the category band, >= 2 on one baseline, each spanning several stacks or under a
    # bracket/rule (143: "Mother's Day Spending" / "Father's Day Spending"). A single centred string there is the
    # x-axis title (15, 123, 189), handled below. Not on point charts.
    cat_bottom = max((B[l['i']][1] + B[l['i']][3] for l in labels if l['role'] == 'category'), default=PB)
    if orient == 'v' and ctype not in ('bubble', 'scatter'):
        cand = [l for l in labels if free(l) and B[l['i']][1] >= cat_bottom - 2 and B[l['i']][0] >= P[0] - 2 and B[l['i']][0] + B[l['i']][2] <= PR + 2]
        for r in rows(cand):
            if len(r) >= 2:
                for l in r:
                    setr(l, 'group_label')
    # axis titles and chart titles
    for l in labels:
        if not free(l):
            continue
        b, c = B[l['i']], C[l['i']]
        if b[1] + b[3] <= P[1] + 2 and b[0] <= P[0] + 0.15 * Wc:
            setr(l, 'chart_title' if l['bold'] and not label_numbers(l['text']) and b[0] + b[2] >= P[0] + P[2] / 2 else 'axis_title')
        elif l['angle_deg'] and c[0] <= P[0]:
            setr(l, 'axis_title')
        elif b[1] >= max(cat_bottom, PB) - 2 and abs(c[0] - (P[0] + P[2] / 2)) <= 0.25 * P[2]:
            setr(l, 'axis_title')
        elif b[1] + b[3] <= P[1] + 2 and l['bold'] and not label_numbers(l['text']):
            setr(l, 'chart_title')
    # multi-line continuation (two passes; run again after the outside-P pass below, round 3)
    def continuation():
      for _ in range(2):
        for l in labels:
            if not free(l):
                continue
            b = B[l['i']]
            for m in labels:
                if m is l or m['role'] in ('free', 'blank'):
                    continue
                bm = B[m['i']]
                gap = b[1] - (bm[1] + bm[3])
                if -2 <= gap <= 0.6 * 1.25 * max(m['size_pt'], 1) + 2 and (abs(b[0] - bm[0]) <= 3 or abs(b[0] + b[2] / 2 - bm[0] - bm[2] / 2) <= 3
                                                                       or abs(b[0] + b[2] - bm[0] - bm[2]) <= 3):
                    setr(l, m['role']); l['continues'] = m['i']; break
    continuation()
    # second pass for strings outside P (bar_mosaic width-axis titles, combo right-axis titles, 'Low'/'High' axis ends)
    rest = [l for l in labels if free(l)]
    num_rest = [l for l in rest if label_numbers(l['text'])]
    for grp in (columns(num_rest), rows(num_rest)):
        for g in grp:
            if len(g) >= 3:
                for l in g:
                    if free(l):
                        setr(l, 'axis_tick')       # a secondary value axis the detector did not accept (244 1%..6%)
    for l in labels:
        if not free(l):
            continue
        b, c = B[l['i']], C[l['i']]
        if b[0] + b[2] <= P[0] + 2 or b[0] >= PR - 2 or b[1] >= PB - 2:
            if ctype in ('line', 'combo_column_line') and b[1] >= PB - 2 and label_numbers(l['text']) is not None and re.fullmatch(r"\s*(Q[1-4]\s*)?(19|20)\d\d\s*", l['text']):
                setr(l, 'category')        # first / last year under a line chart's x axis (46, 191, 251, 263)
            else:
                setr(l, 'axis_title')      # captions beside / under the plot: axis titles, axis-end words
    continuation()   # a line under a caption that only got its role in the pass above ('Units Sold' under '100M', 3)
    # gantt: every string that is not a header date is a table cell (task, owner, duration columns, 135, 253)
    if ctype == 'gantt':
        for l in labels:
            if l['role'] in ('free', 'annotation', 'category', 'segment', 'stack_end'):
                setr(l, 'gantt_cell')
    # what is left: inside / near P -> annotation, else stays free
    for l in labels:
        if free(l):
            c = C[l['i']]
            inside = P[0] - 10 <= c[0] <= PR + 10 and P[1] - 10 <= c[1] <= PB + 10
            if inside:
                setr(l, 'annotation')   # outside P and unmatched: stays 'free' (the honest residual)
    for l in labels:   # round 3: an aligned group right of P that is not a data column (is_data_column) and no later rule took
        if free(l) and l['i'] in rejected:
            setr(l, 'right_note')
