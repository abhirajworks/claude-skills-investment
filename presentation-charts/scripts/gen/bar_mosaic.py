"""src/gen/bar_mosaic.py - Generate builder for the bar_mosaic family: types bar_mosaic and stacked_bar_mosaic.

A bar mosaic is a column chart whose column WIDTH is a second measure (stack.width) and whose HEIGHT is the value.
Columns touch, are drawn left to right in the given order, and are outlined by white separator pens.
stacked_bar_mosaic stacks several segments per column (value axis not normalised).

build(prs, job) reads only gen_data (job.chart). Pipeline:
  model(chart)       -> normalised data: stacks, labels per role, data rows, captions, axis, ref lines, legend, notes
  layout(job, M)     -> plot frame, category placement, row centres, furniture positions (chart pt)
  draw(job, M, L)    -> native shapes through common.py

Layout (Generate: nothing is read from the original slide):
  1. the plot frame and the column slots come from the shared layout (layout.compute / compute_slots, ADR-0021/0022):
     the user's settings options.plot_area {L,T,R,B,unit:'pt'} (edge positions in pt from the chart-box top-left) and
     options.bar_gap / cluster_gap are used exactly when given (gallery gen_data carries them); otherwise predicted
     from the user's own strings. The older fraction form {L,T,R,B} / {left,top,right,bottom} still works;
  2. around that frame every string is placed by the measured rules below (computed_layout): the title, legend, labels
     above the tallest bar, negative-bar labels, categories (collision rule in bar_mosaic_place.py), data rows, notes;
  3. if the rows, categories and notes need more room than the frame left under it, the frame bottom rises by the
     shortfall (never past 0.25 h of height) so nothing crosses the chart box.
bar_mosaic_calib.py / bar_mosaic_layouts.py / bar_mosaic_given_test.py are OFFLINE diagnostics (they read the original
specs to measure how good the builder is when the frame is exact). They are never imported by this module.

Measured rules (from the 35 bar_mosaic sub-chart specs):
  * a label centred on x has its GDI+ layout origin at x - advance/2;
  * a label vertically centred on y has its layout top at y - pitch/2, pitch = usWinAscent + usWinDescent;
  * stack-top label: last line layout top = bar top - (2.5 + pitch) (ADR-0015 R4 with k_rows = 0, exact on 30/33);
  * stack-bottom label (negative bar): layout top = bar bottom + 2.5;
  * category labels: first layout top 2.5 pt below the plot bottom (the scale minimum); collisions per
    bar_mosaic_place.py; the category row starts below the deepest bottom label of a negative bar;
  * value-axis tick label: advance ends 4.73 x s - pad left of the axis (s = box h / 384.2), tick mark 3.35 x s;
  * ref-line annotation: layout origin 2.5 pt right of the plot, block centred on the line; side total 7.5 pt right;
  * row caption: x = 0, or the plot left + 1.2 when the plot sits at the default left preset (0.01 .. 0.06 w);
  * default plot frame: scale max at 0.16 h, scale min at 0.81 h (exact on 21 of 33 charts); data rows centred in
    the band 0.90 h .. 1.00 h (1 row: 0.95 h on 8 charts, 2 rows: 0.925 / 0.975 h on 222 and 280).
"""
import os, sys, re, math, copy
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import stacked_column_gdi as C            # noqa: E402
import bar_mosaic_place as P   # noqa: E402
import layout as LY           # noqa: E402  the shared plot frame (ADR-0021)
import mosaic_nudge as MN  # noqa: E402  crowded category blocks pushed apart on one row (Stacks group helper)
import mosaic_palette as MP  # noqa: E402  new-data colours (no repeats up to 35)
import mosaic_text as MT     # noqa: E402  fmt_nz: a non-zero value never prints as zero

# new data (the CLI) refuses category names that cannot be matched to the columns; a gallery copy (picture test) draws
# the chart without them instead of a blank box (critic r3 F2). main() sets this.
STRICT_NAMES = False
_NOTES_SEEN = set()


def _note(msg):
    """one stderr note per message (the layout pass and the draw pass both meet the same label)."""
    if msg not in _NOTES_SEEN:
        _NOTES_SEEN.add(msg)
        sys.stderr.write(msg)

FAMILY = 'bar_mosaic'
TYPES = {'bar_mosaic', 'stacked_bar_mosaic'}

PITCH = {'ARIAL': 1.1173, 'CENTURY GOTHIC': 1.1912, 'CALIBRI': 1.2207, 'VERDANA': 1.2154}
TOP_FRAC, BOT_FRAC = 0.16, 0.81
TICK_LEN, TICK_GAP = 3.35, 4.73          # x s
ROW_GAP = 2.5
SIDE_GAP = 4.5          # a top label slid off a taller neighbour clears it by this (92: ink 5.4 pt right of the Cisco bar)
ANN_DX, SIDE_DX = 2.5, 7.5
TITLE_K = 0.068
TITLE_GAP, TITLE_GAP_A10 = 22.85, 19.6   # title text bottom above the plot top (see computed_layout)
GIVEN_KEYS = ('plot', 'scale', 'rows_c', 'rows_dx', 'title_x', 'title_y', 'legend_xy', 'cat_dy')


# ============================================================================================== text helpers
def pitch(st):
    return PITCH.get(st.face.upper(), 1.15) * st.size


def adv(s, st):
    return C.text_width(s, st)


def pad(st):
    return C.metrics(st)[0]


def put(job, s, ox, oy, st, key):
    """one string at its GDI+ layout origin (ox, oy) = the Rebuild Spec's (x, y)."""
    if s is None or not str(s).strip():
        return None
    return C.text(job, s, ox + pad(st), oy, st, align='l', valign='top', key=key)


def put_c(job, s, cx, oy, st, key):
    return put(job, s, cx - adv(s, st) / 2, oy, st, key)


def put_block(job, lines, cx, cy, st, key, align='c', x=None):
    """block of lines centred vertically on cy; align c (on cx) or l (layout origin x)."""
    lines = [l for l in lines if l is not None]
    p = pitch(st)
    top = cy - len(lines) * p / 2
    for k, l in enumerate(lines):
        if align == 'c':
            put_c(job, l, cx, top + k * p, st, key)
        else:
            put(job, l, x, top + k * p, st, key)


SPACED = re.compile(r'\S\s{3,}')


def anchor_w(l, st):
    """the width the reference tool centres a category line on: the advance, or for 'Other            Total     ' (a label and the
    side header in one string) its first part (68: 0.07 pt)."""
    m = SPACED.search(l)
    return adv(l[:m.start() + 1], st) if m else adv(l, st)


def bw(lines, st):
    return max([adv(l, st) for l in lines if l] or [0.0])


def cat_w(lines, st):
    return max([anchor_w(l, st) for l in lines if l] or [0.0])


def lstyle(rec, st):
    """C.label_style plus the record's rotation (attribute .angle, degrees; GDI+ sign)."""
    t = C.label_style(rec, st)
    t.angle = float(((rec or {}).get('style') or {}).get('angle_deg') or 0.0)
    return t


def put_rot(job, s, ex, ey, st, key):
    """rotated string whose top-right layout corner (origin + advance along the baseline direction) is (ex, ey)."""
    a = math.radians(st.angle)
    c, sn = math.cos(a), math.sin(a)
    p_, asc = pad(st), C.metrics(st)[1]
    w = adv(s, st)
    ox, oy = ex - c * (p_ + w), ey - sn * (p_ + w)
    pen_x = ox + c * p_ - sn * asc
    base = oy + sn * p_ + c * asc
    return C.text(job, s, pen_x, base - asc, st, align='l', valign='top', angle=st.angle, key=key)


_NUMRE = re.compile(r'(\()?\s*([-+−]?)[$€£]?(\d+(?:\.\d+)?|\.\d+)')


def num(s):
    """first number in a string ('Average 60%' -> 60, '(1.2)' -> -1.2, '€13' -> 13)."""
    if s is None:
        return None
    t = str(s).replace('−', '-').replace(',', '')
    m = _NUMRE.search(t)
    if not m:
        return None
    v = float(m.group(3))
    return -v if (m.group(2) in ('-', '−') or m.group(1)) else v


_FREE_NUM = re.compile(r'(?<![\w.])\(?([-+−]?)[$€£]?(\d[\d,]*(?:\.\d+)?|\.\d+)\s*[%MBKT]?\)?(?![\w])')


def free_num(s):
    """first free-standing number of a string: 'Total 55%' -> 55, 'Average $8.2B' -> 8.2; '1Q21' -> None."""
    if s is None:
        return None
    t = str(s).replace('−', '-')
    m = _FREE_NUM.search(t)
    if not m:
        return None
    v = float(m.group(2).replace(',', ''))
    return -v if m.group(1) == '-' else v


def is_number(lines):
    """a label that is only a value ('$218B', '34,946', '-3%')."""
    t = ' '.join(lines).strip()
    return bool(re.fullmatch(r'\(?[-+−]?[$€£]?\d[\d,]*(?:\.\d+)?\s*[%MBKTx]?\)?', t))


def dash_of(opt):
    """'custom[7.0, 4.0, 7.0, 4.0]' -> ('custom', [7,4,7,4])."""
    if isinstance(opt, str) and opt.startswith('custom'):
        try:
            return 'custom', [float(x) for x in opt[opt.index('[') + 1:opt.index(']')].split(',')]
        except ValueError:
            return 'dash', None
    return (opt or 'solid'), None


# ============================================================================================== model
def _style(ch, role, st):
    recs = C.labels_for(ch, role)
    return C.label_style(recs[0], st) if recs else st


def model(ch, st):
    stacks_in = ch.get('stacks') or []
    ids = [s['id'] for s in stacks_in]
    idx = {s: k for k, s in enumerate(ids)}
    n = len(ids)
    opts = ch.get('options') or {}
    labels = ch.get('labels') or {}
    notes = []                      # strings that belong to no column: drawn as a caption under the chart
    drop_names = []                 # set when the category names cannot be matched to the columns (gallery copy only)

    def per_stack(role):
        """role records -> {stack index: (lines, style)}: targeted by id, untargeted in source order to the free
        stacks. A category record of 4+ words with no target matches no column: it is a note, not a category."""
        out, free = {}, []
        for r in labels.get(role, []):
            t = r.get('target')
            if t in idx and idx[t] not in out:
                out[idx[t]] = (list(r['lines']), lstyle(r, st))
            elif t and t.split('_')[0] in idx and role == 'segment':
                continue
            elif role == 'category' and not t and len(' '.join(r['lines']).split()) >= 4:
                notes.append((list(r['lines']), lstyle(r, st)))
            else:
                free.append(r)
        if role == 'category' and free:
            # untargeted category names are matched to the columns without one ONLY when the counts agree; otherwise
            # the names would land under the wrong bars (critic F1: 66, 131), and a wrong chart is never drawn
            open_k = [k_ for k_ in range(n) if k_ not in out and not stacks_in[k_].get('category')]
            if open_k and len(free) != len(open_k) and not STRICT_NAMES:
                # gallery copy (picture test): the names cannot be matched, and the targeted ones are then not trusted
                # either (66: 'Belgium' targets Norway's bar). The bars, values and furniture are drawn; NO category name
                # is drawn (never a name under the wrong bar) and the reason goes to stderr.
                drop_names.append('%d name(s) for %d unnamed column(s)' % (len(free), len(open_k)))
                return {}
            if open_k and len(free) != len(open_k):      # (no open column: the strings are fragments, as before)
                raise ValueError('bar_mosaic: %d category name(s) without a column (%s) for %d column(s) without a name; '
                                 'give each category label a target (stack id) - the chart is not drawn from a guess'
                                 % (len(free), ', '.join(' '.join(r_['lines']) for r_ in free[:4]), len(open_k)))
        k = 0
        for r in free:
            while k < n and k in out:
                k += 1
            if k >= n:
                break
            out[k] = (list(r['lines']), lstyle(r, st))
        return out

    cats, tops = per_stack('category'), per_stack('stack_top')
    if drop_names:
        _note('bar_mosaic: note: category names left out (%s; the targets cannot be trusted): give each '
                         'category label a target\n' % drop_names[0])
    # category strings are drawn exactly as given (' hospitality' keeps its space: S1 matches the exact string);
    # 'Other            Total     ' (68) is centred on its first part (see anchor_w)
    # an even, 4+ line category over a column whose right neighbour has none: two labels interleaved upstream
    # (61 'Luxury', 'Private', ' hospitality', 'jets'); the wider block goes to the wider column
    for k in sorted(cats):
        lines, cst = cats[k]
        if len(lines) >= 4 and len(lines) % 2 == 0 and k + 1 < n and (k + 1) not in cats:
            a_, b_ = lines[0::2], lines[1::2]
            wide_first = float(stacks_in[k].get('width') or 0) >= float(stacks_in[k + 1].get('width') or 0)
            big, small = (a_, b_) if bw(a_, cst) >= bw(b_, cst) else (b_, a_)
            cats[k], cats[k + 1] = ((big, cst), (small, cst)) if wide_first else ((small, cst), (big, cst))
    # a two-line category over a column whose right neighbour has no category, when no free record is left: the last
    # line is the neighbour's own label merged upstream (280 'Product Costs' + 'Other')
    # (not when another text names that neighbour: 43 'African' / 'American' is one name, 'Asian/Other' sits at s3)
    named_near = {(r.get('anchor') or {}).get('near_stack') for r in labels.get('axis_title', [])[1:]}
    if not [r for r in labels.get('category', []) if not r.get('target')]:
        for k in sorted(cats):
            lines, cst = cats[k]
            if len(lines) == 2 and k + 1 < n and (k + 1) not in cats and not stacks_in[k + 1].get('category') \
                    and len(lines[1].split()) == 1 and ids[k + 1] not in named_near:
                cats[k] = ([lines[0]], cst)
                cats[k + 1] = ([lines[1]], cst)
    # stack-bottom labels (negative bars): untargeted ones go, in order, to the stacks that have no top label
    bots, free = {}, []
    for r in labels.get('stack_bottom', []):
        t = r.get('target')
        if t in idx and idx[t] not in bots:
            bots[idx[t]] = (list(r['lines']), C.label_style(r, st))
        else:
            free.append(r)
    for r in free:
        k = next((k for k in range(n) if k not in tops and k not in bots), None)
        if k is None:
            k = next((k for k in range(n) if k not in bots), None)
        if k is None:
            break
        bots[k] = (list(r['lines']), C.label_style(r, st))
    seg_lbl = {}
    for r in labels.get('segment', []):
        if r.get('target'):
            seg_lbl[r['target']] = (list(r['lines']), C.label_style(r, st))

    # a last stack with no category, no value label and no cell, next to a series_end_label, is a legend swatch drawn
    # upstream as a column (61: 'Market Growth'): it becomes a one-item legend right of the plot
    end_legend = []
    sel = labels.get('series_end_label', [])
    n_cells = len(labels.get('data_row_cell', []))
    if sel and n > 1 and (n - 1) not in cats and (n - 1) not in tops and (n - 1) not in bots and             not stacks_in[-1].get('category') and all(k in tops for k in range(n - 1)) and n_cells % n != 0:
        g_ = (stacks_in[-1].get('segments') or [{}])[0]
        end_legend.append(dict(name=' '.join(sel[0]['lines']), lines=list(sel[0]['lines']), color=(g_.get('color') or '000000').upper(),
                               st=C.label_style(sel[0], st)))
        stacks_in = stacks_in[:-1]
        ids = ids[:-1]
        n -= 1

    # ---- stacks
    widths = [float(s.get('width') or 0) for s in stacks_in]
    if not any(widths):
        widths = [1.0] * n
    tw = sum(widths) or 1.0
    S = []
    for k, s in enumerate(stacks_in):
        segs = []
        for g in s.get('segments') or []:
            v = g.get('value')
            one = len(s.get('segments') or []) == 1
            # a missing value is read ONLY from a label that is a pure value in the axis unit: for a one-segment bar the
            # column total first ('87%'); a segment label counts only when it is a bare number ('12%', '$3B'), never a
            # number inside words ('131 Wins' is another measure: critic F1, 119). Total and label that disagree: refused.
            v_top = None
            if v is None and one:
                t_lines = tops[k][0] if tops.get(k) else (s.get('total') or [])
                if t_lines and is_number([t_lines[0]]):
                    v_top = num(t_lines[0])
            v_lab = num(g['label'][0]) if (v is None and g.get('label') and is_number([g['label'][0]])) else None
            if v is None:
                if v_top is not None and v_lab is not None and abs(v_top - v_lab) > max(0.51, 0.02 * abs(v_top)):
                    raise ValueError('bar_mosaic: bar %s has no value; its label %r and its column total %r disagree - '
                                     'the chart is not drawn from a guess' % (g['id'], g['label'][0], t_lines[0]))
                v = v_top if v_top is not None else v_lab
            if v is None:
                # no value, no numeric label and no column total to take it from: refused (rule 2, as stacked_column)
                raise ValueError('bar_mosaic: bar %s has no value (no value, numeric label or column total); a chart is '
                                 'not drawn from guessed values' % g['id'])
            lab = seg_lbl.get(g['id']) or ((list(g['label']), st) if g.get('label') else None)
            segs.append(dict(id=g['id'], value=float(v), color=(g.get('color') or C.series_color(ch, g.get('series'), k)).upper(),
                             label=lab, hairline=bool(g.get('hairline'))))
        # negatives may arrive unsigned: a bar labelled only below (stack_bottom, '-3%') is negative
        if k in bots and k not in tops and len(segs) == 1:
            bv = num(bots[k][0][0])
            if bv is not None and bv < 0 and segs[0]['value'] > 0:
                segs[0]['value'] = -segs[0]['value']
        cat = None if drop_names else (cats.get(k) or ((list(s['category']), st) if s.get('category') else None))
        S.append(dict(id=s['id'], w=widths[k] / tw, raw_w=widths[k], segs=segs, cat=cat, top=tops.get(k), bot=bots.get(k)))

    # ---- axis titles: the first = the title over the axis; a later pure number = side total of the last data row;
    #      a later text = a row caption, or (rows all captioned, a column without category) that column's category
    nrows_opt = int((opts.get('data_rows') or {}).get('n') or 0)
    side_texts = {t.get('text') for t in (opts.get('side_total_value') or {}).get('totals', [])}
    ats = list(labels.get('axis_title', []))
    title = ats[0] if ats and not is_number(ats[0]['lines']) else None
    rest = ats[1:] if title else ats
    # a title that ends in a hyphen continues in a series_start_label record (163: 'Mobile-' + 'cellular usage ...')
    ssl = labels.get('series_start_label', [])
    if title and ssl and title['lines'][-1].rstrip().endswith('-') and not title.get('target'):
        title = dict(title, lines=list(title['lines']) + [l_ for r_ in ssl for l_ in r_['lines']])
    side_total, cap_recs = [], []
    for r in rest:
        if is_number(r['lines']) or ' '.join(r['lines']) in side_texts:
            side_total.append(r)
        else:
            cap_recs.append(r)
    row_cap_recs = list(labels.get('data_row_caption', []))
    free_cols = [] if drop_names else [k for k in range(n) if not S[k]['cat']]
    captions = []
    for r in cap_recs:
        ns = (r.get('anchor') or {}).get('near_stack')
        if ns in idx and idx[ns] in free_cols and not drop_names:
            # a text next to a column that has no name is that column's name (43: 'Asian/Other' at s3)
            k = idx[ns]
            free_cols.remove(k)
            S[k]['cat'] = (list(r['lines']), C.label_style(r, st))
        elif nrows_opt and len(row_cap_recs) >= nrows_opt and free_cols:
            k = free_cols.pop()
            S[k]['cat'] = (list(r['lines']), C.label_style(r, st))
        else:
            captions.append(dict(r, _src='axis_title'))
    captions += [dict(r, _src='data_row_caption') for r in row_cap_recs]

    # ---- annotations: a ref line takes the next annotation that holds a number; a numberless annotation is the axis
    #      title when there is none; every other annotation is kept (drawn as a stack label or a note)
    anns = list(labels.get('annotation', []))
    # a ref-line caption holds a free-standing number ('Total 55%', 'Average 8%'); digits inside a word ('1Q21') are
    # not a value (222: 'Growth rate 1Q21/1Q20' is the axis title, not the caption of a line at 1)
    numbered = [a for a in anns if any(free_num(l) is not None for l in a['lines'])]
    # captions that name a reference (Total / Average / Market ...) are paired with the ref lines first
    numbered.sort(key=lambda a: 0 if re.search(r'(?i)\b(total|aver|avg|mean|market|overall|median|target|goal)',
                                               ' '.join(a['lines'])) else 1)
    plain = [a for a in anns if a not in numbered]
    if title is None and plain:
        title = plain.pop(0)

    # ---- data rows
    nrows = nrows_opt
    cells = labels.get('data_row_cell', [])
    rows = []
    tgt = [r for r in cells if r.get('target') in idx]
    unt = [r for r in cells if r.get('target') not in idx]
    for r in tgt:
        k = idx[r['target']]
        for row in rows:
            if k not in row:
                row[k] = r; break
        else:
            rows.append({k: r})
    for i in range(0, len(unt), max(n, 1)):
        chunk = unt[i:i + n]
        rows.append({k: r for k, r in enumerate(chunk)})
    nrows = max(nrows, len(rows))
    while len(rows) < nrows:
        rows.append({})
    # a size row with one cell missing (role lost upstream): print width x scale with the row's format
    fmt_cells = (ch.get('formats') or {}).get('data_row_cell')
    for row in rows:
        miss = [k for k in range(n) if k not in row]
        if row and miss and len(miss) <= max(1, n // 4):
            ks = [num(row[k]['lines'][0]) / S[k]['raw_w'] for k in row if num(row[k]['lines'][0]) and S[k]['raw_w']]
            if ks:
                ks.sort(); kk = ks[len(ks) // 2]
                vals = [num(row[k]['lines'][0]) for k in row]
                if all(v and abs(v - kk * S[k]['raw_w']) <= max(0.6, 0.02 * v) for v, k in zip(vals, row)):
                    proto = next(iter(row.values()))
                    for k in miss:
                        row[k] = dict(target=S[k]['id'], lines=[C.fmt_value(kk * S[k]['raw_w'], fmt_cells)], style=proto.get('style'))
    # captions -> rows (extra captions merge into the last row's caption)
    row_caps = [None] * len(rows)
    loose_caps = []
    for i, c in enumerate(captions):
        cst = C.label_style(c, st)
        if not rows:
            loose_caps.append((list(c['lines']), cst)); continue
        j = min(i, len(rows) - 1)
        row_caps[j] = (list(c['lines']), cst, c['_src']) if row_caps[j] is None else (row_caps[j][0] + list(c['lines']), row_caps[j][1], row_caps[j][2])

    # ---- value axis
    va = ch.get('value_axis') or {}
    ticks = [(float(t['value']), t['text']) for t in va.get('ticks', []) if t.get('value') is not None]
    # a scale that starts above 0 (axis_min_nonzero): values may arrive as bar lengths from the axis minimum
    if ticks and min(v for v, _ in ticks) > 0:
        lo = min(v for v, _ in ticks)
        d0, d1 = [], []
        for k, sk in enumerate(S):
            if k in tops and len(sk['segs']) == 1:
                tv = num(tops[k][0][0])
                if tv is not None:
                    d0.append(abs(tv - sk['segs'][0]['value'])); d1.append(abs(tv - sk['segs'][0]['value'] - lo))
        if d1 and sum(d1) < sum(d0):
            for sk in S:
                for g in sk['segs']:
                    g['value'] += lo
    pens = {}
    for p in ch.get('pens') or []:
        pens.setdefault(p['role'], p)
    axis_n = int((opts.get('axis_line') or {}).get('count') or (pens.get('axis') or {}).get('count') or 0)
    if not axis_n and pens.get('axis') and 'count' not in pens['axis'] and not opts.get('axis_line'):
        axis_n = 2      # new data: an axis pen without a count draws the value axis and the baseline (gallery default)

    # ---- ref lines: value from the paired annotation ('Average 60%'), pen from pens + options dash
    refs = []
    ro = opts.get('ref_line') or {}
    for i in range(int(ro.get('count') or 0)):
        ann = numbered.pop(0) if numbered else None
        v = next((free_num(l) for l in reversed(ann['lines']) if free_num(l) is not None), None) if ann else None
        v = ref_value(ro, i, v, ann, S)
        p = dict(pens.get('ref_line') or dict(color='000000', width_pt=1.27))
        dsh = (ro.get('dash') or [None])[min(i, len(ro.get('dash') or [None]) - 1)]
        d, pat = dash_of(dsh)
        if (ro.get('width_pt') or []):
            p['width_pt'] = ro['width_pt'][min(i, len(ro['width_pt']) - 1)]
        p['dash'], p['dash_pattern'] = (d, pat) if d != 'solid' else (p.get('dash', 'solid'), p.get('dash_pattern'))
        refs.append(dict(value=v, pen=p, ann=(list(ann['lines']), C.label_style(ann, st)) if ann else None))
    # leftover numbered annotations: a value label of the column without a top label whose value matches best
    other_ann = []
    for a in numbered:
        v = next((free_num(l) for l in a['lines'] if free_num(l) is not None), None)
        cand = [k for k in range(n) if not S[k]['top']]
        k = min(cand, key=lambda k: abs(sum(g['value'] for g in S[k]['segs']) - v)) if (cand and v is not None) else None
        if k is not None and abs(sum(g['value'] for g in S[k]['segs']) - v) <= max(1.0, 0.1 * abs(v)):
            S[k]['top'] = (list(a['lines']), C.label_style(a, st))
        else:
            other_ann.append((list(a['lines']), C.label_style(a, st)))
    for a in plain:
        other_ann.append((list(a['lines']), C.label_style(a, st)))

    # ---- legend
    leg = []
    lrecs = labels.get('legend', [])
    ser = ch.get('series') or []
    order = []
    for s_ in S:
        for g in s_['segs']:
            if g['color'] not in order:
                order.append(g['color'])
    for i, r in enumerate(lrecs):
        name = ' '.join(r['lines'])
        col = next((s['color'] for s in ser if s.get('name') == name), None)
        if col is None:
            col = order[i] if i < len(order) else C.DEFAULT_SERIES[i % 7]
        leg.append(dict(name=name, color=col.upper(), st=C.label_style(r, st)))

    side = dict(header=labels.get('side_column_header', []), cells=labels.get('side_column_cell', []), total=side_total)
    return dict(S=S, n=n, rows=rows, row_caps=row_caps, loose_caps=loose_caps, title=title, ticks=ticks,
                scale_kind=va.get('scale', 'linear'), pens=pens, axis_n=axis_n, refs=refs, other_ann=other_ann,
                legend=leg, side=side, opts=opts, st=st, grand=labels.get('grand_total', []), notes=notes, end_legend=end_legend,
                sil=opts.get('silhouette_outline'), brk=opts.get('axis_break'),
                styles={r: _style(ch, r, st) for r in ('category', 'stack_top', 'axis_tick', 'data_row_cell', 'segment')})


# ============================================================================================== scale
def scale_range(M):
    """(vmin, vmax) of the value scale. Value axis: its ticks (broken axis: the top tick sits at the tallest bar).
    No axis: 0 .. the tallest stack (and the deepest negative)."""
    tops = [sum(g['value'] for g in s['segs'] if g['value'] > 0) for s in M['S']] or [1.0]
    bots = [sum(g['value'] for g in s['segs'] if g['value'] < 0) for s in M['S']] or [0.0]
    if M['ticks']:
        vals = [v for v, _ in M['ticks']]
        lo, hi = min(vals), max(vals)          # axis_min_nonzero: the scale starts at the lowest tick
        if M['scale_kind'] == 'broken':
            hi = max(tops)
        return lo, hi
    hi = max(tops)
    if hi <= 0:
        hi = 1.0 if min(bots) >= 0 else 0.0     # all zero: an empty frame with a baseline; all negative: top at 0
    return min(0.0, min(bots)), hi


def ref_value(ro, i, v, ann, S):
    """value of reference line i. options.ref_line.value (a number, or a list per line) wins. Else an 'Average' line is
    the reference tool's plain mean of the column values (100, 137, 145, 179: the line sits at the unrounded mean, the annotation shows
    it rounded) when the annotation's printed number equals that mean at the printed precision; else the printed number."""
    uv = ro.get('value')
    if isinstance(uv, (list, tuple)):
        uv = uv[i] if i < len(uv) else None
    if isinstance(uv, (int, float)) and not isinstance(uv, bool):
        return float(uv)
    txt = ' '.join(ann[0] if isinstance(ann, tuple) else (ann or {}).get('lines') or []) if ann else ''
    if v is None or not re.search(r'(?i)aver|avg|mean', txt) or not S:
        return v
    tots = [sum(g['value'] for g in sk['segs']) for sk in S]
    mean = sum(tots) / len(tots)
    m = re.search(r'[-+]?\d[\d,]*(?:\.(\d+))?', txt)
    dec = len(m.group(1)) if (m and m.group(1)) else 0
    return mean if abs(round(mean, dec) - v) < 0.5 * 10 ** -dec + 1e-9 else v


# ============================================================================================== layout
def user_layout(job):
    """the user's own layout inputs. Only options.plot_area (a template name or L/T/R/B fractions) is read, by the
    shared layout; nothing else is positioned from the user's record."""
    return {}


def columns(M, x0, x1):
    sl = M.get('slots')
    if sl and len(sl) == len(M['S']):
        # slots of the shared layout (user bar_gap / cluster_gap, ADR-0022) on the frame [f0, f1], mapped onto [x0, x1]
        f0, f1 = M['slot_frame']
        k = (x1 - x0) / ((f1 - f0) or 1.0)
        return [(x0 + (a - f0) * k, x0 + (a + w - f0) * k) for a, w in sl]
    xs, x = [], x0
    for sk in M['S']:
        xs.append((x, x + sk['w'] * (x1 - x0))); x += sk['w'] * (x1 - x0)
    return xs


def place_categories(M, xs, W, fixed_lines=False):
    """category blocks for every column: [(k, lines, style, cx, level)] + the row height (pt) under the plot."""
    items = []
    for k, sk in enumerate(M['S']):
        if sk['cat'] and abs(getattr(sk['cat'][1], 'angle', 0.0)) <= 0.5:
            items.append([k, list(sk['cat'][0]), sk['cat'][1]])
    if not items:
        return [], 0.0, False
    cent = lambda k: (xs[k][0] + xs[k][1]) / 2
    if M.get('auto'):
        # new data, the gallery's order: a name wider than its column is first wrapped to the column width (at most 3
        # lines; a single word wider than the column keeps its own width), then nudged, dropped half a row or rotated
        for it in items:
            k, lines, lst = it
            colw = xs[k][1] - xs[k][0]
            text = ' '.join(lines)
            if len(lines) == 1 and adv(text, lst) > colw + 2.0 and len(text.split()) > 1:
                widest = max(adv(w_, lst) for w_ in text.split())
                wl = C.wrap(text, lst, max(colw - 1.0, widest))
                if len(wl) <= 3:
                    it[1] = wl

    def blocks():
        return [dict(c=cent(k), w=cat_w(lines, lst), ws=[anchor_w(l, lst) for l in lines]) for k, lines, lst in items]
    # new data keeps neighbouring names at least 4 pt apart (touching names read as one: Retail Other)
    placed = P.resolve_row(blocks(), 0.0, W, trig=4.0) if M.get('auto') else P.resolve_row(blocks(), 0.0, W)
    bad = P.still_overlapping(blocks(), placed)
    if bad and not fixed_lines:
        # new data: wrap a multi-word single-line label that is wider than its column
        changed = False
        for i in sorted(bad):
            k, lines, lst = items[i]
            colw = xs[k][1] - xs[k][0]
            if len(lines) == 1 and len(lines[0].split()) > 1 and adv(lines[0], lst) > colw:
                widest = max(adv(w, lst) for w in lines[0].split())
                items[i][1] = C.wrap(lines[0], lst, max(colw, widest))
                changed = True
        if changed:
            placed = P.resolve_row(blocks(), 0.0, W)
            bad = P.still_overlapping(blocks(), placed)
    if bad:
        # before dropping labels to a second row: push the crowded blocks apart on ONE row, blocks that fit their
        # column staying centred (mosaic_nudge; 285: 'Private jets' / 'Fine wines & spirits' / 'Fine food' stay on
        # one row in the gallery). Kept when no block overlaps another and none moves more than its own half width.
        nb = [dict(nat=cent(k), col=xs[k][1] - xs[k][0],
                   rows=[(i * pitch(lst), anchor_w(l, lst)) for i, l in enumerate(lines)]) for k, lines, lst in items]
        pos = MN.nudge(nb, gap=P.TRIG, lo=0.0, hi=W)
        trial = [(c, 0) for c in pos]
        far = any(abs(c - b['nat']) > max(w for _, w in b['rows']) / 2 + 2.0 for c, b in zip(pos, nb))
        if not far and not P.still_overlapping(blocks(), trial):
            placed, bad = trial, set()
    lev_pitch = {}
    if bad:
        placed = P.greedy_rows(blocks(), placed)
        if not fixed_lines and max(lv for _, lv in placed) >= 2:
            # more than two rows of labels would cover the bars: rotate every category -45 deg (B1: those that still
            # touch their neighbour are not drawn, see draw_rotated)
            pm = max(pitch(lst) for _, _, lst in items)
            nl = max(len(l_) for _, l_, _ in items)
            wmax = min(ROT_MAX, max(bw(l_, lst) for _, l_, lst in items))
            return [], wmax * 0.7071 + nl * pm * 0.7071 + 0.3 * pm + 14.0, True    # 14 pt: the source line under the chart
    out, height = [], 0.0
    multi = any(lv > 0 for _, lv in placed) and bad
    for (k, lines, lst), (cx, lv) in zip(items, placed):
        p = pitch(lst)
        if multi:          # greedy rows: a full block height per row
            hb = max(len(l2) for _, l2, _ in items) * max(pitch(s2) for _, _, s2 in items)
            dy = lv * hb
        else:
            dy = lv * P.DROP * p
        out.append((k, lines, lst, cx, dy))
        height = max(height, dy + len(lines) * p)
    return out, height, False


ROT_MAX = 100.0         # new data: a -45 deg category name is wrapped (2 lines) and cut with an ellipsis at this length


def rot_keep(M, xs):
    """new data, names rotated -45 deg: which columns keep their name, and the lines of each. The names of the WIDEST
    columns are placed first; a long name wraps to 2 lines (ROT_MAX), and when that block would touch a kept name it is
    tried as one line. A name that still touches is left out with a note, and its column keeps its room, so a narrower
    neighbour's name is never printed under it (critic r3 F4: names vanished silently, 'Retail' under the wrong bar).
    Two -45 deg names whose column centres are d apart sit 0.71 d apart across the text; the lines of a block step
    down-right, so the LEFT name's line count sets the gap: one pitch for a one-line left name (as packed in 66), plus
    1.41 pitches per extra line."""
    keep, lines_of, kept_c = set(), {}, []
    for k in sorted(range(len(xs)), key=lambda k: -(xs[k][1] - xs[k][0])):
        sk = M['S'][k]
        if not sk['cat'] or abs(getattr(sk['cat'][1], 'angle', 0.0)) > 0.5:
            continue
        lst = sk['cat'][1]
        c_ = (xs[k][0] + xs[k][1]) / 2
        p_ = pitch(lst)
        full = list(sk['cat'][0])
        tries = [full]
        if len(full) == 1 and adv(full[0], lst) > ROT_MAX and len(full[0].split()) > 1:
            tries = [C.wrap(full[0], lst, ROT_MAX)[:2], [' '.join(full)]]
        elif len(full) > 1:
            tries = [full[:2], [' '.join(full)]]
        ok = None
        for t in tries:
            nl_ = min(2, len(t))
            if all(abs(c_ - c2) >= p_ + p_ * ((nl_ if c_ < c2 else n2) - 1) / 0.7071 for c2, n2 in kept_c):
                ok = (t, nl_); break
        if ok:
            keep.add(k); lines_of[k] = ok[0]
        else:
            _note('bar_mosaic: note: category name %r left out (its column is too narrow to name)\n' % ' '.join(full))
        kept_c.append((c_, ok[1] if ok else 1))       # a left-out name keeps its room
    return keep, lines_of


def _ellipsis(t, st, wmax):
    t = t.strip()
    if adv(t, st) <= wmax:
        return t
    while len(t) > 1 and adv(t + '…', st) > wmax:
        t = t[:-1]
    return t.rstrip() + '…'


CELL_GAP = 4.0          # new data: least gap between two cells on one line of a data row


def stagger_cells(blocks, cap=None, nlines=2):
    """new data (critic r3 F4): each cell stays centred on its own column. Cells are placed widest column first, each on
    the first of `nlines` lines where it keeps CELL_GAP from every cell already on that line and from the caption box
    `cap` = (x0, x1, lines it spans); a cell with no free line is left out (None). Returns {index: line or None}."""
    order = sorted(range(len(blocks)), key=lambda j: -blocks[j].get('cw', 0.0))
    taken = {q: [] for q in range(nlines)}
    if cap:
        for q in range(min(nlines, cap[2])):
            taken[q].append((cap[0], cap[1]))
    out = {}
    for j in order:
        a, b = blocks[j]['c'] - blocks[j]['w'] / 2, blocks[j]['c'] + blocks[j]['w'] / 2
        out[j] = None
        for q in range(nlines):
            if all(b + CELL_GAP <= u or a >= v + CELL_GAP for u, v in taken[q]):
                taken[q].append((a, b)); out[j] = q; break
    return out


def caption_x(src, x0, W):
    """layout origin x of a data-row caption: 0, except a data_row_caption on a plot at the default left preset (12, 63:
    plot left + 1.2); captions that arrive as axis_title stay at 0 (61, 285, 47)."""
    return (x0 + 1.2) if (src == 'data_row_caption' and 0.01 * W < x0 < 0.06 * W) else 0.0


def place_bottoms(M, geo, H):
    """labels under negative bars (B1): [(k, lines, style, cx, top_y, leader_from_y or None)] and the deepest y they reach.
    A label that touches another bottom label or a deeper neighbouring bar is lowered below it on a leader; one that
    would leave the chart box, or sit more than 5 label heights from its bar, is not drawn."""
    out, boxes, extent = [], [], None
    for k, (sk, gm) in enumerate(zip(M['S'], geo)):
        if not sk['bot']:
            continue
        lines, lst = sk['bot']
        p = pitch(lst)
        cx = (gm['a'] + gm['b']) / 2
        top_y = gm['bot'] + ROW_GAP
        wd = bw(lines, lst)
        box = (cx - wd / 2, top_y, cx + wd / 2, top_y + len(lines) * p)
        lowered = False
        for _ in range(2 * len(geo) + 4):
            hit_l = [b[3] for b in boxes if P.boxes_overlap(box, b, tol=-0.5)]
            hit_b = [g2['bot'] for j, g2 in enumerate(geo) if j != k and g2['a'] < box[2] - 1.0 and g2['b'] > box[0] + 1.0
                     and g2['bot'] > box[1] + 1.0 and g2['bot'] > g2['top'] + 0.01]
            if not hit_l and not hit_b:
                break
            top_y = max(hit_l + [t + ROW_GAP for t in hit_b]) + 1.0
            box = (box[0], top_y, box[2], top_y + len(lines) * p)
            lowered = True
        if box[3] > H - 1.0 or (box[1] - gm['bot'] - ROW_GAP) > 5.0 * p:
            continue
        if lowered and M.get('auto') and any(b[0] - 1.0 < cx < b[2] + 1.0 and b[1] < top_y and b[3] > gm['bot'] for b in boxes):
            # new data: the leader would run through another label (critic r3 F4: '-12|5%'): left out, and said so
            _note('bar_mosaic: note: label %r of column %s left out (its leader would cross another label)\n'
                             % (' '.join(lines), sk['id']))
            continue
        out.append((k, lines, lst, cx, top_y, (gm['bot'] + ROW_GAP) if lowered else None))
        boxes.append(box)
        extent = box[3] if extent is None else max(extent, box[3])
    return out, extent


def computed_layout(job, M, lay, plot):
    """furniture positions around the shared plot frame `plot` = (x, y, w, h) from layout.compute (ADR-0021).
    The frame is never moved here; every string is placed relative to it and wrapped to the room it has."""
    W, H = job.w_pt, job.h_pt
    s = H / 384.2
    st = M['st']
    tst = M['styles']['axis_tick']
    x0, ytop, x1, ybot = plot[0], plot[1], plot[0] + plot[2], plot[1] + plot[3]
    xs = columns(M, x0, x1)
    # captions: the first cell of each row starts right of its caption: wrap the caption to the room it has
    for i, row in enumerate(M['rows']):
        cap = M['row_caps'][i]
        if not cap or 0 not in row:
            continue
        cst = C.label_style(row[0], st)
        c0 = (xs[0][0] + xs[0][1]) / 2 - bw(row[0]['lines'], cst) / 2
        # wrap a caption only when it would overprint the first cell: it runs from its own x up to 4 pt short of the cell
        room = c0 - 2.0 - caption_x(cap[2], x0, W)       # 222: the caption ends 3 pt (ink) short of the first cell
        if room > 20 and bw(cap[0], cap[1]) > room:
            M['row_caps'][i] = (C.wrap(' '.join(cap[0]), cap[1], room), cap[1], cap[2])
    xs = columns(M, x0, x1)
    cats, cat_h, rot_all = place_categories(M, xs, W)
    M['rot_keep'], M['rot_lines'] = rot_keep(M, xs) if (rot_all and M.get('auto')) else (None, {})
    # ---- vertical, top: title, legend, labels above the tallest bar
    title_y = lay.get('title_y')
    tl = 0.0
    if M['title']:
        tst_ = C.label_style(M['title'], st)
        tl = len(M['title']['lines']) * pitch(tst_)
    if title_y is None:
        title_y = TITLE_K * H if tl else 0.0
        if tl and not M['legend']:
            # the title's last line ends TITLE_GAP above the plot top (the gallery mode over the Stacks families: 22.8 to
            # 23.1 pt on 40 charts in Century Gothic, Calibri, Verdana and Arial 11 / 12; Arial 10: 19.2 to 20.0 pt)
            tgap = TITLE_GAP_A10 if (tst_.face.upper() == 'ARIAL' and abs(tst_.size - 10) < 0.01) else TITLE_GAP
            title_y = max(0.0, ytop - tgap - tl)
    y = title_y + tl + (4.0 if tl else 2.0)
    leg_rows = []
    leg_bottom = ((M['opts'].get('legend') or {}).get('position') == 'bottom')
    if M['legend'] and leg_bottom:
        # options.legend.position = bottom (119): one centred row whose text box ends LEG_BOTTOM above the chart-box
        # bottom (the mosaic measure, 24 / 261 / 271; 119: 9-11 pt); nothing reserved over the plot
        lst = M['legend'][0]['st']
        leg_rows = [list(M['legend'])]
        leg_y = H - LEG_BOTTOM - pitch(lst) / 2 - LEG_SW * s / 2
    elif M['legend']:
        lst = M['legend'][0]['st']
        avail = x1 - x0
        cur, cw = [], 0.0
        for it in M['legend']:
            iw = leg_item_w(it, lst, s)
            if cur and cw + iw > avail:
                leg_rows.append(cur); cur, cw = [], 0.0
            cur.append(it); cw += iw
        if cur:
            leg_rows.append(cur)
        leg_y = y
        y += len(leg_rows) * leg_pitch(lst) + 3.0
    else:
        leg_y = None
    top_lab = max([len(sk['top'][0]) * pitch(sk['top'][1]) for sk in M['S'] if sk['top']] or [0.0])
    # ---- vertical, bottom: negative-bar labels, categories, data rows
    vmin, vmax = lay.get('scale') or scale_range(M)
    bot_lab = max([len(sk['bot'][0]) * pitch(sk['bot'][1]) for sk in M['S'] if sk['bot']] or [0.0])
    if bot_lab:
        # labels lowered below neighbours (B1) reach deeper than one label: size the room from a provisional geometry
        prov = dict(x0=x0, x1=x1, ytop=ytop, ybot=ybot, vmin=vmin, vmax=vmax)
        _, geo_p = _geometry(M, prov)
        _, ext = place_bottoms(M, geo_p, H)
        if ext is not None:
            bot_lab = max(bot_lab, ext - ybot - ROW_GAP)
    hs = []
    M['stag'] = {}
    for i, row in enumerate(M['rows']):
        nl = max([len(r['lines']) for r in row.values()] or [1])
        cst_ = C.label_style(next(iter(row.values())), st) if row else st
        if M.get('auto') and row:
            ks_ = sorted(k for k in row if k < len(xs) and (M.get('rot_keep') is None or k in M['rot_keep']
                                                             or not M['S'][k]['cat']))
            blocks_ = [dict(c=(xs[k][0] + xs[k][1]) / 2, cw=xs[k][1] - xs[k][0],
                            w=bw([l.strip() for l in row[k]['lines']], C.label_style(row[k], st))) for k in ks_]
            capb = None
            if M['row_caps'][i]:
                cx_ = caption_x(M['row_caps'][i][2], x0, W)
                capb = (cx_, cx_ + bw(M['row_caps'][i][0], M['row_caps'][i][1]), len(M['row_caps'][i][0]))
            stg = stagger_cells(blocks_, capb)
            M['stag'][i] = {ks_[j]: q for j, q in stg.items()}
            nl = nl * (1 + max([q for q in stg.values() if q is not None] or [0]))
        h = nl * pitch(cst_)
        if M['row_caps'][i]:
            h = max(h, len(M['row_caps'][i][0]) * pitch(M['row_caps'][i][1]))
        hs.append(h)
    notes_h = sum(len(nl_[0]) * pitch(nl_[1]) + 2 for nl_ in M['notes'] + M['loose_caps'])
    if M['legend'] and leg_bottom:
        notes_h += LEG_BOTTOM + pitch(M['legend'][0]['st']) + 4.0
    cat_dy = ROW_GAP + ((bot_lab + ROW_GAP) if bot_lab else 0.0)
    rows_h = sum(hs) + 4.0 * len(hs)
    below = cat_dy + cat_h + (4.0 if hs else 0.0) + rows_h + notes_h + 2.0
    # the PREDICTED frame was sized for one line per data row; when this chart's rows, captions and categories need more
    # room than it left under it, the predicted bottom rises by the shortfall so nothing crosses the chart box.
    # A frame the user gave (options.plot_area, ADR-0022) is never moved: the furniture is fitted under it, and a
    # clash is reported (critic F1: 61, 285 lost 40 pt of bar height to this rule).
    if ybot + below > H - 1.0:
        if lay.get('frame_given'):
            _note('bar_mosaic: note: the furniture under the given plot_area needs %.1f pt more than the chart '
                             'box has; the frame is kept as given\n' % (ybot + below - (H - 1.0)))
        else:
            ybot = max(ytop + 0.25 * H, H - 1.0 - below)
    # data rows: the default band 0.90 .. 1.00 h when it clears the categories, else stacked below them
    rows_c = lay.get('rows_c')
    if rows_c is None and hs:
        band = [0.90 * H + 0.10 * H * (i + 0.5) / len(hs) for i in range(len(hs))]
        first_top = band[0] - hs[0] / 2
        last_bot = band[-1] + hs[-1] / 2
        cat_bottom = ybot + cat_dy + cat_h
        ok = first_top >= cat_bottom + 3.0 and last_bot <= H - notes_h and \
            all(band[i + 1] - hs[i + 1] / 2 >= band[i] + hs[i] / 2 + 1.0 for i in range(len(hs) - 1))
        if ok:
            rows_c = band
        else:
            rows_c, yy = [], cat_bottom + 4.0
            for h in hs:
                rows_c.append(yy + h / 2); yy += h + 4.0
    return dict(x0=x0, x1=x1, ytop=ytop, ybot=ybot, vmin=vmin, vmax=vmax, cat_dy=cat_dy, cats=cats,
                rows_c=rows_c or [], rot_all=rot_all, title_y=title_y, title_x=lay.get('title_x', 0.0), leg_rows=leg_rows, leg_y=leg_y)


def layout(job, M):
    W, H = job.w_pt, job.h_pt
    s = H / 384.2
    lay = user_layout(job)
    LO = LY.compute(job.chart, box_pt=(W, H))
    plot = LO.plot
    pa = (job.chart.get('options') or {}).get('plot_area')
    if LY.given_plot(job.chart) is not None:
        pa = None          # the pt form (ADR-0022) is resolved by layout.compute into LO.plot
    if (LO.given or {}).get('plot_area'):
        lay = dict(lay, frame_given=True)
    ids = [sk['id'] for sk in M['S']]
    all_st = job.chart.get('stacks') or []
    pos = {s.get('id'): k for k, s in enumerate(all_st)}
    if all(i in pos for i in ids):
        # slots over ALL the user's stacks (a trailing legend swatch the model drops still takes its slot in the
        # plot area: 61), then the kept ones by id
        sl, _g, _p = LY.compute_slots(job.chart, plot[0], plot[2])
        if len(sl) == len(all_st):
            M['slots'], M['slot_frame'] = [sl[pos[i]] for i in ids], (plot[0], plot[0] + plot[2])
    keys = next((ks for ks in (('L', 'T', 'R', 'B'), ('left', 'top', 'right', 'bottom'))
                 if isinstance(pa, dict) and all(k in pa for k in ks)), None)
    if keys:
        # the user fixes the plot frame as fractions of the chart box (the reference tool: dragging the plot area): exact frame
        l_, t_, r_, b_ = (float(pa[k]) for k in keys)
        plot = (l_ * W, t_ * H, max(1.0, W - (l_ + r_) * W), max(1.0, H - (t_ + b_) * H))
        M.pop('slots', None)
        lay = dict(lay, frame_given=True)
    L = computed_layout(job, M, lay, plot)
    L['mode'] = 'shared'
    L.update(W=W, H=H, s=s, legend_xy=lay.get('legend_xy'), rows_dx=lay.get('rows_dx'))
    return L


# ============================================================================================== new data
def _fmt_of(o, key='value_format'):
    f = o.get(key)
    if isinstance(f, str):
        f = C.infer_format(f) or {}
    return dict(f or {'thousands': ','})


def normalize(ch):
    """Fill what a MINIMAL user record leaves out (new data); a record that carries `labels` (the gen_data shape, every
    gallery record) is returned unchanged except for missing ids.
    Minimal input: {"chart_type": "bar_mosaic", "stacks": [{"category": "Cars", "width": 351, "value": 10}, ...]}
      bar_mosaic:          stack = {category, width, value} (or segments: [{value}]);
      stacked_bar_mosaic:  stack = {category, width, segments: [{series, value}, ...]} (or "values": {series: v}).
    Required: stacks; each stack a positive `width` (the second measure) and a value per segment: a missing one stops
    with a clear error (ValueError). Filled: ids, colours (series colour; one colour per column for a one-series bar
    mosaic, options.color_by = "series" for one colour), white separators, the baseline, labels: category under each
    column, the column total above it (options.value_format, e.g. {"suffix": "%"} or "$1.2B"), segment values inside
    (stacked; options.segment_label = "value" | "pct" | "none"), a legend row for 2+ series, a width data row when
    options.width_row = {"caption": "Market Size", "format": "$351B"} is given, an axis title (options.axis_title)."""
    ch = dict(ch)
    t = ch.get('chart_type') or 'bar_mosaic'
    ch['chart_type'] = t
    stacks = []
    for i, s0 in enumerate(ch.get('stacks') or []):
        s = dict(s0)
        s.setdefault('id', 's%d' % i)
        segs = s.get('segments')
        if segs is None and isinstance(s.get('values'), dict):
            segs = [dict(series=k, value=v) for k, v in s['values'].items()]
        if segs is None and 'value' in s:
            segs = [dict(value=s['value'])]
        if not segs:
            raise ValueError('bar_mosaic: stack %r has no value (give "value" or "segments")' % s.get('category', s['id']))
        out = []
        for j, g0 in enumerate(segs):
            g = dict(g0)
            g.setdefault('id', '%s_%d' % (s['id'], j))
            out.append(g)
        s['segments'] = out
        if isinstance(s.get('category'), str):
            s['category'] = [s['category']]
        stacks.append(s)
    ch['stacks'] = stacks
    if ch.get('labels') is not None:
        return ch
    if not stacks:
        raise ValueError('bar_mosaic: no stacks')
    o = dict(ch.get('options') or {})
    for s in stacks:
        w = s.get('width')
        if not isinstance(w, (int, float)) or isinstance(w, bool) or w <= 0:
            raise ValueError('bar_mosaic: stack %r needs a positive "width" (the measure that sets the column width)'
                             % (s.get('category') or [s['id']])[0])
        for g in s['segments']:
            if not isinstance(g.get('value'), (int, float)) or isinstance(g.get('value'), bool):
                raise ValueError('bar_mosaic: stack %r segment %r has no numeric "value"'
                                 % ((s.get('category') or [s['id']])[0], g.get('series') or g['id']))
    names = []
    for x in ch.get('series') or []:
        names.append(x.get('name') if isinstance(x, dict) else str(x))
    for s in stacks:
        for g in s['segments']:
            if g.get('series') and g['series'] not in names:
                names.append(g['series'])
    given_col = {x.get('name'): x.get('color') for x in ch.get('series') or [] if isinstance(x, dict)}
    one_series = all(len(s['segments']) == 1 for s in stacks)
    by_cat = one_series and o.get('color_by', 'category') == 'category'
    for k, s in enumerate(stacks):
        for g in s['segments']:
            if not g.get('color'):
                nm = g.get('series')
                g['color'] = given_col.get(nm) or (MP.color(k) if by_cat else MP.color(names.index(nm) if nm in names else 0))
    ch['series'] = [dict(name=n_, color=given_col.get(n_) or next((g['color'] for s in stacks for g in s['segments']
                                                                     if g.get('series') == n_), MP.color(i)))
                    for i, n_ in enumerate(names)]
    sty0 = dict(ch.get('style') or {})
    sty0.setdefault('font', 'ARIAL')
    sty0.setdefault('label_pt', 10.0)
    ch['style'] = sty0
    st = C.TextStyle(face=sty0['font'].upper(), size=float(sty0['label_pt']))
    rs = lambda color='000000': dict(font=st.face, size_pt=st.size, bold=False, italic=False, underline=False,
                                     color=color, angle_deg=0.0)
    if ch.get('pens') is None:
        ch['pens'] = [dict(role='separator', color='FFFFFF', width_pt=1.25),
                      dict(role='axis', color='000000', width_pt=1.25, count=1),
                      dict(role='leader', color='000000', width_pt=0.75)]
    o.setdefault('axis_line', {'count': 1, 'width_pt': [1.25]})
    vf = _fmt_of(o)
    L = dict(category=[], stack_top=[], stack_bottom=[], segment=[])
    seg_mode = o.get('segment_label', 'value')
    for s in stacks:
        if s.get('category'):
            L['category'].append(dict(target=s['id'], lines=list(s['category']), style=rs()))
        tot = sum(float(g['value']) for g in s['segments'])
        pos = sum(float(g['value']) for g in s['segments'] if g['value'] > 0)
        neg = sum(float(g['value']) for g in s['segments'] if g['value'] < 0)
        tl = s.get('total')
        if tl is not None:
            lines = list(tl) if isinstance(tl, list) else [str(tl)]
        else:
            lines = [MT.fmt_nz(tot if one_series else pos, vf)]
        if o.get('totals', True):
            if pos > 0 or tot >= 0:
                L['stack_top'].append(dict(target=s['id'], lines=lines, style=rs()))
            if neg < 0 and (pos <= 0 or not one_series):
                L['stack_bottom'].append(dict(target=s['id'], lines=[MT.fmt_nz(tot if one_series else neg, vf)],
                                              style=rs()))
                if pos <= 0:
                    L['stack_top'] = [r for r in L['stack_top'] if r['target'] != s['id']]
        if not one_series and seg_mode != 'none':
            for g in s['segments']:
                v = float(g['value'])
                lab = C.fmt_pct(v / pos) if (seg_mode == 'pct' and pos) else C.fmt_value(v, vf)
                L['segment'].append(dict(target=g['id'], lines=[lab], style=rs(C.text_color(g['color']))))
    if not one_series and len(names) >= 2 and o.get('legend', 'top') not in (None, False, 'none'):
        L['legend'] = [dict(target=None, lines=[n_], style=rs()) for n_ in names]
    if o.get('axis_title'):
        L['axis_title'] = [dict(target=None, lines=[str(o['axis_title'])], style=rs())]
    wr = o.get('width_row')
    if wr:
        wr = wr if isinstance(wr, dict) else {'caption': str(wr)}
        wf = _fmt_of(wr, 'format')
        L['data_row_caption'] = [dict(target=None, lines=[str(wr.get('caption') or '')], style=rs(),
                                      anchor=dict(row=0, stack=None))]
        L['data_row_cell'] = [dict(target=s['id'], lines=[MT.fmt_nz(float(s['width']), wf)], style=rs(),
                                   anchor=dict(row=0, stack=s['id'])) for s in stacks]
        o['data_rows'] = {'n': 1}
    if o.get('axis'):
        lo = min(0.0, min(sum(float(g['value']) for g in s['segments'] if g['value'] < 0) for s in stacks))
        hi = max(sum(float(g['value']) for g in s['segments'] if g['value'] > 0) for s in stacks)
        ch['value_axis'] = dict(orient='y', ticks=[dict(value=v, text=C.fmt_value(v, vf)) for v in C.nice_ticks(lo, hi)])
        ch['pens'].append(dict(role='tick', color='000000', width_pt=1.25))
        o['axis_line'] = {'count': 2, 'width_pt': [1.25]}
    if o.get('ref_line') is not None and not isinstance(o['ref_line'], dict):
        o['ref_line'] = {'value': o['ref_line']}
    if isinstance(o.get('ref_line'), dict) and o['ref_line'].get('value') is not None:
        rl = dict(o['ref_line'])
        rl.setdefault('count', 1)
        rl.setdefault('dash', ['custom[7.0, 4.0, 7.0, 4.0]'])
        rl.setdefault('width_pt', [1.25])
        o['ref_line'] = rl
        L['annotation'] = [dict(target=None, lines=[str(rl.get('label') or C.fmt_value(float(rl['value']), vf))],
                                style=rs())]
        ch['pens'].append(dict(role='ref_line', color='000000', width_pt=rl['width_pt'][0]))
    ch['options'] = o
    ch['labels'] = L
    ch['_auto_labels'] = True
    return ch


# ============================================================================================== build
def build(prs, job):
    job.chart = normalize(job.chart)
    st = job.font()
    M = model(job.chart, st)
    M['auto'] = bool(job.chart.get('_auto_labels'))
    if not M['S']:
        return
    L = layout(job, M)
    draw(job, M, L)


def _geometry(M, L):
    x0, x1, ytop, ybot, vmin, vmax = L['x0'], L['x1'], L['ytop'], L['ybot'], L['vmin'], L['vmax']
    span = (vmax - vmin) or 1.0
    Y0 = lambda v: ybot - (v - vmin) * (ybot - ytop) / span
    Y = lambda v: Y0(min(max(v, vmin), max(vmax, v)))      # bars start at the scale minimum when it is above 0
    xs = columns(M, x0, x1)
    geo = []
    for sk, (a, b) in zip(M['S'], xs):
        up, dn = 0.0, 0.0
        segs = []
        for g in sk['segs']:
            v = g['value']
            if v >= 0:
                y_hi, y_lo = Y(up + v), Y(up); up += v
            else:
                y_hi, y_lo = Y(dn), Y(dn + v); dn += v
            segs.append((g, (a, y_hi, b - a, y_lo - y_hi)))
        geo.append(dict(a=a, b=b, segs=segs, top=Y(up), bot=Y(dn)))
    return Y, geo


def _unoutlined_colors(ch, geo):
    """the highlight fills drawn without a white outline: only when the user asks for it with
    options.highlight_bar = {"highlight": [hex, ...], "outline": false} (a reference-tool series setting). The gallery's
    default, every highlight chart but slide 100, outlines all bars. (Round 1 read this switch from the stroke count of
    the original picture; that count is not a user input, so the rule was removed: critic F2.)"""
    hb = (ch.get('options') or {}).get('highlight_bar') or {}
    if not isinstance(hb, dict) or hb.get('outline', True) is not False:
        return set()
    return {str(c).upper() for c in (hb.get('highlight') or [])}


def draw(job, M, L):
    x0, x1, ytop, ybot = L['x0'], L['x1'], L['ytop'], L['ybot']
    s = L['s']
    W = L['W']
    Y, geo = _geometry(M, L)
    y0 = Y(0.0)
    sep_w = (job.chart.get('style') or {}).get('separator_width_pt') or (M['pens'].get('separator') or {}).get('width_pt') or C.separator_width(L['H'])
    white = dict(color=(M['pens'].get('separator') or {}).get('color', 'FFFFFF'), width_pt=sep_w)
    hair_pen = M['pens'].get('hairline_bar')
    no_outline = _unoutlined_colors(job.chart, geo)
    # ---- fills, then white separators around every segment
    for gm in geo:
        for g, r in gm['segs']:
            if g['hairline'] or abs(r[3]) < 1.0:
                if hair_pen or g['hairline']:
                    pen = dict(color=g['color'], width_pt=(hair_pen or {}).get('width_pt', 1.0))
                    yy = r[1] + r[3] / 2 if abs(r[3]) >= 0.01 else y0
                    C.line(job, [(r[0], yy), (r[0] + r[2], yy)], pen, 'hair')
                    continue
                if abs(r[3]) < 0.01:
                    continue
            if (g['color'] or '').upper() in no_outline and abs(r[3]) >= 1.0:
                continue                                   # drawn in the outline pass (below)
            C.rect(job, r, g['color'], g['id'])
    for gm in geo:
        for g, r in gm['segs']:
            if g['hairline'] or abs(r[3]) < 1.0:
                continue
            xa, ya, w, h = r
            if (g['color'] or '').upper() in no_outline:
                # a highlight series drawn without its own outline (a reference-tool series setting, 100): The reference tool paints each
                # column's fill and outline in order, so this fill covers the left neighbour's separator and the
                # right neighbour's separator is drawn over it afterwards
                C.rect(job, r, g['color'], g['id'])
                continue
            for p in ([(xa, ya), (xa, ya + h)], [(xa + w, ya), (xa + w, ya + h)], [(xa, ya), (xa + w, ya)], [(xa, ya + h), (xa + w, ya + h)]):
                C.line(job, p, white, 'sep')
    # ---- silhouette outline (step line over the bar tops; edges top / right / bottom)
    if M['sil']:
        so = M['sil']
        pen = dict(color=so.get('color', '000000'), width_pt=so.get('width_pt', sep_w))
        pts = []
        for gm in geo:
            pts += [(gm['a'], gm['top']), (gm['b'], gm['top'])]
        edges = so.get('edges') or 'top_right'
        if 'right' in edges:
            pts.append((x1, y0))
        if 'bottom' in edges:
            pts.append((x0, y0))
        C.line(job, pts, pen, 'silhouette')
    # ---- axes (a chart whose values are all 0 still gets its baseline)
    axp = M['pens'].get('axis')
    tick_len = TICK_LEN * s
    if axp and M['axis_n'] >= 2:
        C.line(job, [(x0, y0), (x1, y0)], axp, 'axis')
        C.line(job, [(x0, ytop), (x0, ybot)], axp, 'axis')
    elif axp and M['axis_n'] == 1:
        # one axis line: the value axis when there are ticks (151), else the baseline (66, 280)
        C.line(job, [(x0, ytop), (x0, ybot)] if M['ticks'] else [(x0, y0), (x1, y0)], axp, 'axis')
    elif all(abs(g['value']) < 1e-12 for sk in M['S'] for g in sk['segs']):
        C.line(job, [(x0, y0), (x1, y0)], dict(color='000000', width_pt=sep_w), 'axis')
        if M['ticks']:
            C.line(job, [(x0, ytop), (x0, ybot)], dict(color='000000', width_pt=sep_w), 'axis')
    tst = M['styles']['axis_tick']
    tkp = M['pens'].get('tick')
    if M['ticks']:
        for v, t in M['ticks']:
            vv = L['vmax'] if (M['scale_kind'] == 'broken' and v > L['vmax']) else v
            yy = Y(vv)
            if tkp:
                C.line(job, [(x0, yy), (x0 - tick_len, yy)], tkp, 'tick')
            put(job, t, x0 - TICK_GAP * s - adv(t, tst), yy - pitch(tst) / 2, tst, 'tick')
        if M['scale_kind'] == 'broken' and M['brk']:
            _breaks(job, M, L, geo, Y, axp or dict(color='000000', width_pt=sep_w))
    # ---- ref lines and their annotation (right of the plot, centred on the line)
    newdata = bool(job.chart.get('_auto_labels'))
    for r in M['refs']:
        if r['value'] is None:
            continue
        yy = Y(r['value'])
        if not newdata:
            C.line(job, [(x0, yy), (x1, yy)], r['pen'], 'ref')
        if r['ann']:
            lines, ast = r['ann']
            put_block(job, lines, None, yy, ast, 'ann', align='l', x=x1 + ANN_DX)
    # ---- labels: segments (B1: inside, else suppress), stack tops (raised with a leader on collision), bottoms
    placed_tops = []
    lead_pen = M['pens'].get('leader') or dict(color='000000', width_pt=0.75)
    bot_extent = ybot
    for k, (sk, gm) in enumerate(zip(M['S'], geo)):
        cx = (gm['a'] + gm['b']) / 2
        for g, r in gm['segs']:
            if g['label'] and (len(sk['segs']) > 1 or M['opts'].get('labels_inside')):
                lines, lst = g['label']
                lst = lst.but(color=C.text_color(g['color'])) if lst.color in (None, '000000', 'FFFFFF') else lst
                rr = (r[0], min(r[1], r[1] + r[3]), r[2], abs(r[3]))
                if C.fits_inside(rr, lines, lst, margin=0.0) or (bw(lines, lst) <= r[2] + 2.0 and rr[3] >= pitch(lst) * len(lines)):
                    put_block(job, lines, cx, rr[1] + rr[3] / 2, lst, g['id'])
                # else suppressed (B1): a label wider or taller than its segment is not drawn
        if sk['top']:
            lines, lst = sk['top']
            p = pitch(lst)
            last = gm['top'] - (ROW_GAP + p)
            wd = bw(lines, lst)
            box = (cx - wd / 2, last - (len(lines) - 1) * p, cx + wd / 2, last + p)
            # B1 for tops: a label that touches another label or a neighbouring (taller) bar is raised above it on a
            # leader; if it would leave the chart box it is not drawn
            raised = False
            # the reference tool first slides a top label that runs into ONE taller neighbouring bar sideways, away from it, until its
            # box clears that bar by SIDE_GAP (92: '17%' over the narrow SAP column beside the taller Cisco column); it is
            # raised on a leader only when that is not enough (other labels, both neighbours, the chart box edge)
            hit_b0 = [j for j, g2 in enumerate(geo) if j != k and g2['a'] < box[2] - 1.0 and g2['b'] > box[0] + 1.0
                      and g2['top'] < box[3] - 1.0 and g2['bot'] > g2['top'] + 0.01]
            if len(hit_b0) == 1:
                g2 = geo[hit_b0[0]]
                sh = (g2['b'] + SIDE_GAP - box[0]) if g2['a'] < gm['a'] else (g2['a'] - SIDE_GAP - box[2])
                nb = (box[0] + sh, box[1], box[2] + sh, box[3])
                ok = (abs(sh) <= 0.6 * wd and nb[0] >= 0.0 and nb[2] <= L['W']
                      and not any(P.boxes_overlap(nb, b, tol=-0.5) for b in placed_tops)
                      and not any(j != k and g3['a'] < nb[2] - 1.0 and g3['b'] > nb[0] + 1.0 and g3['top'] < nb[3] - 1.0
                                  and g3['bot'] > g3['top'] + 0.01 for j, g3 in enumerate(geo)))
                if ok:
                    box, cx = nb, cx + sh
            for _ in range(2 * len(geo) + 4):
                hit_l = [b[1] for b in placed_tops if P.boxes_overlap(box, b, tol=-0.5)]
                hit_b = [g2['top'] for j, g2 in enumerate(geo) if j != k and g2['a'] < box[2] - 1.0 and g2['b'] > box[0] + 1.0
                         and g2['top'] < box[3] - 1.0 and g2['bot'] > g2['top'] + 0.01]
                if not hit_l and not hit_b:
                    break
                bottom = min(hit_l + [t - ROW_GAP for t in hit_b]) - 1.0
                last = bottom - p
                box = (box[0], last - (len(lines) - 1) * p, box[2], bottom)
                raised = True
            # B1: no room above the bars, or the leader would run more than 5 label heights: not drawn
            if box[1] >= 0.0 and (gm['top'] - ROW_GAP - box[3]) <= 5.0 * p:
                if raised:
                    C.line(job, [(cx, box[3]), (cx, gm['top'] - ROW_GAP)], lead_pen, 'leader')
                for i, l in enumerate(lines):
                    put_c(job, l, cx, last - (len(lines) - 1 - i) * p, lst, 'top')
                placed_tops.append(box)
            else:
                _note('bar_mosaic: note: label %r of column %s left out (no room above the bars, B1)\n'
                                 % (' '.join(lines), sk['id']))
    bots, bot_ext = place_bottoms(M, geo, L['H'])
    for k, lines, lst, cx, top_y, lead in bots:
        if lead is not None:
            C.line(job, [(cx, lead), (cx, top_y)], lead_pen, 'leader')
        for i, l in enumerate(lines):
            put_c(job, l, cx, top_y + i * pitch(lst), lst, 'bot')
    if newdata:
        # new data: a reference line stops 2 pt short of every value label it would cross (the gallery breaks its
        # lines behind labels; critic F5 of stacked_column: '99%' on the goal-line dashes)
        boxes = list(placed_tops) + [(cx - bw(ls_, st_) / 2, ty, cx + bw(ls_, st_) / 2, ty + len(ls_) * pitch(st_))
                                     for _, ls_, st_, cx, ty, _ in bots]
        for r in M['refs']:
            if r['value'] is None:
                continue
            yy = Y(r['value'])
            cuts = sorted((b[0] - 2.0, b[2] + 2.0) for b in boxes if b[1] - 0.5 <= yy <= b[3] + 0.5)
            xa = x0
            for a, b in cuts:
                if a > xa:
                    C.line(job, [(xa, yy), (min(a, x1), yy)], r['pen'], 'ref')
                xa = max(xa, b)
            if xa < x1:
                C.line(job, [(xa, yy), (x1, yy)], r['pen'], 'ref')
    if bot_ext is not None:
        bot_extent = max(bot_extent, bot_ext)
    # ---- categories: below the plot, and below the deepest bottom label of a negative bar
    cat_dy = L.get('cat_dy')
    if cat_dy is None:
        cat_dy = max(ROW_GAP, bot_extent - ybot + (ROW_GAP if bot_extent > ybot else 0.0))
    elif bot_extent > ybot:
        cat_dy = max(cat_dy, bot_extent - ybot + ROW_GAP)       # bottom labels lowered below neighbours (B1)
    cat_top = ybot + cat_dy
    for k, lines, lst, cx, dy in L['cats']:
        for i, l in enumerate(lines):
            put(job, l, cx - anchor_w(l, lst) / 2, cat_top + dy + i * pitch(lst), lst, 'cat')
    # rotated names (new data): the names of the WIDEST columns are kept first; a name whose column centre is closer than
    # one line pitch per line to a kept one would touch it and is left out, with a note (critic r3 F4: names vanished
    # silently, and left-to-right order dropped wide columns' names)
    keep_rot, rot_lines = (M.get('rot_keep'), M.get('rot_lines') or {}) if L.get('rot_all') else (None, {})
    if L.get('rot_all') and keep_rot is None:
        keep_rot, rot_lines = rot_keep(M, [(g['a'], g['b']) for g in geo])
    for k, (sk, gm) in enumerate(zip(M['S'], geo)):
        if not sk['cat']:
            continue
        auto = L.get('rot_all') and abs(getattr(sk['cat'][1], 'angle', 0.0)) <= 0.5
        if abs(getattr(sk['cat'][1], 'angle', 0.0)) > 0.5 or auto:
            lines, lst = sk['cat']
            if auto:
                lst = copy.copy(lst); lst.angle = -45.0
                if k not in keep_rot:
                    continue
                lines = rot_lines.get(k, lines)
            cx = (gm['a'] + gm['b']) / 2
            # rotated (gallery: -45 deg): the string ends just right of the bar centre, below the plot
            dy = (0.132 if lst.face.upper() == 'ARIAL' else 0.16) * lst.size
            if auto:                         # B1: a label that would leave the chart box is shortened with an ellipsis
                room_l = (cx + 0.118 * lst.size) / 0.7071 - pad(lst) - 2.0
                room_v = (L['H'] - 16.0 - (ybot + cat_dy + dy) - (len(lines) - 1) * pitch(lst) * 0.7071) / 0.7071 - pad(lst)
                wmax = max(8.0, min(room_l, room_v, ROT_MAX))
                lines = [_ellipsis(l_, lst, wmax) for l_ in lines]
            for i, l in enumerate(lines):
                put_rot(job, l.strip(), cx + 0.118 * lst.size + i * pitch(lst) * 0.7071, ybot + (cat_dy if auto else 0.0) + dy + i * pitch(lst) * 0.7071, lst, 'cat')
    # ---- data rows (cells centred on their column; overlapping cells pushed apart) and captions
    st = M['st']
    # caption x: 0, except a data_row_caption on a plot at the default left preset (12, 63: plot left + 1.2); captions
    # that arrive as axis_title stay at 0 (61, 285, 47)
    for i, row in enumerate(M['rows']):
        if i >= len(L['rows_c']):
            break
        yc = L['rows_c'][i]
        ks = sorted(k for k in row if k < len(geo))
        blocks = []
        for k in ks:
            rst = C.label_style(row[k], st)
            blocks.append(dict(c=(geo[k]['a'] + geo[k]['b']) / 2, w=bw([l.strip() for l in row[k]['lines']], rst)))
        dx = (L.get('rows_dx') or [0.0] * (i + 1))[i] if i < len(L.get('rows_dx') or []) else 0.0
        for b_ in blocks:
            b_['c'] += dx
        # new data: cells that touch are pushed apart too ('$8B$30B' read as one number); the gallery pushes only
        # overlaps of more than 1 pt (P.CELL_TRIG)
        stag = {}
        if newdata:
            # new data (critic F4): every cell stays centred on its own column, on one of two lines (stagger_cells,
            # planned with the layout so the row's room is reserved); a cell with no free line is left out and said so
            placed = [b_['c'] for b_ in blocks]
            plan = (M.get('stag') or {}).get(i) or {}
            for j_, k in enumerate(ks):
                stag[j_] = plan.get(k, 0) if (k in plan or not plan) else None
                if stag[j_] is None:
                    _note('bar_mosaic: note: data-row cell %r left out (no room under its narrow column)\n'
                                     % ' '.join(row[k]['lines']))
        else:
            placed = P.push_right(blocks, 0.0, W) if blocks else []
        for j_, (k, cx) in enumerate(zip(ks, placed)):
            if j_ in stag and stag[j_] is None:
                continue
            rec = row[k]
            rst = C.label_style(rec, st)
            lines = rec['lines']
            nused = 1 + max([q for q in stag.values() if q is not None] or [0])
            top = yc - nused * len(lines) * pitch(rst) / 2 + stag.get(j_, 0) * len(lines) * pitch(rst)
            for j, l in enumerate(lines):
                put_c(job, l.strip(), cx, top + j * pitch(rst), rst, 'cell')
        if M['row_caps'][i]:
            lines, cst, src = M['row_caps'][i]
            put_block(job, lines, None, yc, cst, 'caption', align='l', x=caption_x(src, x0, W))
    # side total of the last data row / side column (right of the plot)
    side_x = x1 + SIDE_DX
    for rec in M['side']['total']:
        sst = C.label_style(rec, st)
        yc = L['rows_c'][-1] if L['rows_c'] else cat_top + 20
        put_block(job, rec['lines'], None, yc, sst, 'side', align='l', x=side_x)
    for rec in M['side']['header']:
        sst = C.label_style(rec, st)
        put_block(job, rec['lines'], None, ytop - 10, sst, 'side', align='l', x=side_x)
    for j, rec in enumerate(M['side']['cells']):
        sst = C.label_style(rec, st)
        yc = L['rows_c'][j - 1] if (j >= 1 and len(L['rows_c']) >= j) else (geo[-1]['top'] + y0) / 2
        put_block(job, rec['lines'], None, yc, sst, 'side', align='l', x=side_x)
    # ---- title over the axis (top left)
    if M['title']:
        tst_ = C.label_style(M['title'], st)
        for i, l in enumerate(M['title']['lines']):
            put(job, l, L['title_x'], L['title_y'] + i * pitch(tst_), tst_, 'title')
    # ---- notes and loose captions (below everything), other annotations (right of the plot, top)
    yb = max([L['rows_c'][-1] + 8] if L['rows_c'] else [cat_top + 14])
    for lines, nst in M['notes']:
        # a 4+ word untargeted category string is the width-axis caption ('% of Units Sold', 66 / 129): centred under
        # the plot, its text box ending NOTE_BOTTOM above the chart-box bottom (129: 13 pt), never over the names
        hh = len(lines) * pitch(nst)
        ty = max(yb, L['H'] - NOTE_BOTTOM - hh)
        for i, l in enumerate(lines):
            put(job, l, (x0 + x1) / 2 - adv(l, nst) / 2, min(ty, L['H'] - hh) + i * pitch(nst), nst, 'note')
        yb = ty + hh + 2
    for lines, nst in M['loose_caps']:
        for i, l in enumerate(lines):
            put(job, l, 0.0, min(yb, L['H'] - len(lines) * pitch(nst)) + i * pitch(nst), nst, 'note')
        yb += len(lines) * pitch(nst) + 2
    ya = ytop
    for lines, ast in M['other_ann']:
        put_block(job, lines, None, ya + len(lines) * pitch(ast) / 2, ast, 'ann', align='l', x=x1 + ANN_DX)
        ya += len(lines) * pitch(ast) + 2
    # ---- grand total (top right)
    for rec in M['grand']:
        gst = C.label_style(rec, st)
        for i, l in enumerate(rec['lines']):
            put(job, l, x1 - adv(l, gst), L['title_y'] + i * pitch(gst), gst, 'grand')
    # ---- end-of-series legend (61): swatch 10.1 pt right of the plot, name LEG_TXT right of it, first line centred on it
    for it in M['end_legend']:
        sw = 9.294 * s
        sx, sy = x1 + 10.1 * s, ybot - 24.7 * s
        if sx + sw + LEG_TXT + max(adv(l_, it['st']) for l_ in it['lines']) > L['W'] + 0.5:
            # the chart box ends before the legend does (61: the gallery clips it away): never draw a legend half off the slide
            _note('bar_mosaic: note: legend %r left out (it would run past the chart box)\n' % ' '.join(it['lines']))
            continue
        C.rect(job, (sx, sy, sw, sw), it['color'], 'legend', kind='fill')
        for i, l in enumerate(it['lines']):
            put(job, l, sx + sw + LEG_TXT, sy + sw / 2 - pitch(it['st']) / 2 + i * pitch(it['st']), it['st'], 'legend')
    # ---- legend: given position, else the rows reserved by the computed layout, else inside the plot top left
    if M['legend']:
        lst = M['legend'][0]['st']
        direction = 'column' if (M['opts'].get('legend') or {}).get('position', 'top') == 'inside' else 'row'
        if L.get('legend_xy'):
            legend(job, L['legend_xy'][0], L['legend_xy'][1], M['legend'], lst, s, direction)
        elif (M['opts'].get('legend') or {}).get('position') == 'bottom' and L.get('leg_y') is not None:
            tot = sum(leg_item_w(it, lst, s) for it in M['legend']) - LEG_ROW_GAP
            legend(job, (L['x0'] + L['x1']) / 2 - tot / 2, L['leg_y'], M['legend'], lst, s, 'row')
        elif L.get('leg_rows'):
            for r_i, row in enumerate(L['leg_rows']):
                legend(job, x0, L['leg_y'] + r_i * leg_pitch(lst), row, lst, s, 'row')
        else:
            legend(job, x0 + 3.0, ytop + 3.0, M['legend'], lst, s, 'column')


LEG_SW, LEG_TXT, LEG_ROW_GAP, LEG_COL_K = 9.585, 2.27, 8.5, 1.74
NOTE_BOTTOM = 13.0      # width-axis caption: text box bottom above the chart-box bottom (129)
LEG_BOTTOM = 10.5       # bottom legend: text box bottom above the chart-box bottom (mosaic 24, 261, 271; 119)


def leg_pitch(st):
    """column legend pitch (12: 17.4 pt at 10 pt)."""
    return LEG_COL_K * st.size


def leg_item_w(it, st, s):
    return LEG_SW * s + LEG_TXT + adv(it['name'], st) + LEG_ROW_GAP


def legend(job, x, y, items, st, s, direction='row'):
    """the reference tool legend (12, 119, 129): square swatch LEG_SW x s at (x, y); the name's layout origin LEG_TXT right of the
    swatch, vertically centred on it; a row legend puts the next swatch LEG_ROW_GAP after the name's advance, a column
    legend steps down leg_pitch."""
    sw = LEG_SW * s
    cx, cy = x, y
    for it in items:
        C.rect(job, (cx, cy, sw, sw), it['color'], 'legend', kind='fill')
        tx = cx + sw + LEG_TXT
        put(job, it['name'], tx, cy + sw / 2 - pitch(st) / 2, st, 'legend')
        if direction == 'column':
            cy += leg_pitch(st)
        else:
            cx = tx + adv(it['name'], st) + LEG_ROW_GAP


BRK_DY = 7.6            # axis break: band centre below the plot top (126: 7.6 pt; 157 sits lower, an author setting)
BRK_HALF = 2.25         # half the distance between the two break lines (126, 157: 4.5 pt centre to centre)
BRK_AMP = 1.35          # zigzag: half the peak-to-valley height (157: 2.7 pt)
BRK_PERIOD = 17.4       # zigzag: one tooth (157: 38.7 px = 17.4 pt)
BRK_OVER = 4.5          # zigzag: runs this far past each side of the bar (126, 157: 4-5 pt)
BRK_AX_L, BRK_AX_R, BRK_AX_RISE = 6.8, 5.8, 1.8     # axis mark: slanted strokes from axis-6.8 to axis+5.8, rising 1.8 pt


def _breaks(job, M, L, geo, Y, pen):
    """axis break, measured on the gallery (126, 157): on the value axis two parallel strokes rising to the right,
    4.5 pt apart, with the axis cut between them (a white parallelogram); across every bar that reaches the top a white
    zigzag band between two black zigzag lines (teeth 17.4 pt, 2.7 pt high), running 4.5 pt past each side of the bar."""
    s = L['s']
    x0 = L['x0']
    yc = L['ytop'] + BRK_DY * s
    h = BRK_HALF * s
    xl, xr, rise = x0 - BRK_AX_L * s, x0 + BRK_AX_R * s, BRK_AX_RISE * s
    C.path(job, [dict(pts=[(xl, yc - h), (xr, yc - h - rise), (xr, yc + h - rise), (xl, yc + h)], closed=True)],
           'FFFFFF', None, 'brk', kind='fill')
    C.line(job, [(xl, yc - h + rise / 2), (xr, yc - h - rise / 2)], pen, 'brk')
    C.line(job, [(xl, yc + h + rise / 2), (xr, yc + h - rise / 2)], pen, 'brk')
    amp, per = BRK_AMP * s, BRK_PERIOD * s
    for gm in geo:
        if gm['top'] <= L['ytop'] + 0.5:
            a, b = gm['a'] - BRK_OVER * s, gm['b'] + BRK_OVER * s
            xs_ = [a]
            while xs_[-1] + per / 2 < b:
                xs_.append(xs_[-1] + per / 2)
            xs_.append(b)
            # valley (lower) at the start, peaks every half period after
            off = [(amp if i % 2 == 0 else -amp) for i in range(len(xs_))]
            if len(xs_) >= 2:              # the last point lies on the line between its neighbours' extremes
                t = (xs_[-1] - xs_[-2]) / (per / 2)
                off[-1] = off[-2] + (-off[-2] - off[-2]) * t
            up = [(x, yc - h + o) for x, o in zip(xs_, off)]
            dn = [(x, yc + h + o) for x, o in zip(xs_, off)]
            C.path(job, [dict(pts=up + dn[::-1], closed=True)], 'FFFFFF', None, 'brk', kind='fill')
            C.line(job, up, pen, 'brk')
            C.line(job, dn, pen, 'brk')


# ============================================================================================== CLI (new data)
def main(argv):
    """python src/gen/bar_mosaic.py <page.json> [<page2.json> ...] [--render]
    Each page.json = one slide record in the gen_data shape (title/subtitle/source + charts[]); several files make
    several slides of ONE deck. Builds PROTO/gen/bar_mosaic_cli.pptx (overwritten each run; the picture-test deck
    bar_mosaic.pptx is left alone) and, with --render, renders it under the shared render lock to
    PROTO/gen/bar_mosaic_cli/slide001.png, slide002.png ... (its own folder, so the picture-test renders stay intact)."""
    import json, subprocess, glob
    global STRICT_NAMES
    STRICT_NAMES = True
    files = [a for a in argv if not a.startswith('--')]
    if not files:
        print(main.__doc__)
        return 1
    prs = C.new_deck()
    for f in files:
        pg = json.load(open(f, encoding='utf-8'))
        import mosaic_furniture as MF               # plain-string furniture; a long title is set smaller (one line)
        MF.fit_page(pg)
        for note in pg.get('_furniture_notes') or []:
            print('note:', os.path.basename(f), note)
        sl = C.add_slide(prs, pg.get('layout') or 'slideLayout11.xml')
        C.furniture(sl, pg)
        for ch in pg.get('charts', []):
            try:
                build(prs, C.Job(slide=sl, box_emu=C.chart_box(ch), chart=ch, page=pg))
            except (ValueError, KeyError, TypeError) as e:
                print('error: %s: %s' % (os.path.basename(f), e))
                return 2
    os.makedirs(C.GEN_PROTO, exist_ok=True)
    deck = os.path.join(C.GEN_PROTO, FAMILY + '_cli.pptx')
    prs.save(deck)
    print('built ->', deck)
    if '--render' in argv:
        from render_lock import RenderLock
        out = os.path.join(C.GEN_PROTO, FAMILY + '_cli')
        os.makedirs(out, exist_ok=True)
        for f in glob.glob(os.path.join(out, 'slide*.png')):
            os.remove(f)
        with RenderLock(owner=FAMILY + '_cli', timeout=90):
            subprocess.run(['powershell', '-NoProfile', '-ExecutionPolicy', 'Bypass', '-File',
                            os.path.join(C.W, 'scripts', 'render_pptx.ps1'), '-Pptx', deck, '-OutDir', out],
                           stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, timeout=100)
        print('rendered ->', out, sorted(os.path.basename(x) for x in glob.glob(os.path.join(out, 'slide*.png'))))
    return 0


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
