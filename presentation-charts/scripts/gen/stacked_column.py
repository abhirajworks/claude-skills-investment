"""src/gen/stacked_column.py - Generate builder for the stacked_column family.

Types: stacked_column, stacked_column_breakout (catalog.json; blueprint 4 rows 'stacked_column' / 'stacked_column_breakout').

Input: one gen_data chart record (job.chart). Only user-level data is read: stacks/segments (value, colour, label),
labels by role, value_axis ticks, pens by role, options (catalog features). Nothing is positioned from the original
EMF; the plot frame is the reference-tool default frame measured over the family's specs (see FRAME below and
skill-src/types/stacked_column.md).

Option handling (every feature catalog.json shows for these two types):
  stacks      negatives (signed values stack below 0; scale unsigned_mirrored = first series below 0),
              segment_order_varies (segments drawn in listed order per stack), fill_repeats_in_stack /
              color_by_category / one_hue_per_column / highlight_series (segment.color wins over the series colour)
  hairline    hairline_bar: a segment thinner than 1 pt is a line in its fill (pen 'hairline_bar')
  labels      labels_inside, seg_labels_* (literal label lines from the data; colour from the label style),
              leader_lines (pen 'leader': label right of the stack when it does not fit), labels_above /
              col_totals / value_labels_top (stack_top), stack_bottom (below the negative part),
              marker_series + marker_labels (dashed mark per stack at the marker value), rotated_text
  value_axis  value_axis_y, axis_line, tick marks (pens 'axis', 'tick'), axis_break (break marks)
  legend      legend (right column / bottom row / top row), legend_inline (beside the last stack)
  side_column cagr_column, side_column, side_total_value, table_columns_right (right-hand columns)
  rows_below  data_rows (data_row_cell / data_row_caption rows under the categories)
  annotations arrows / cagr arrows (pen 'arrow_shaft' / 'bracket_arrow'), diff_annotation, ref_line (goal line)
  connectors  connectors (mode edges | totals, pen 'connector')
  breakout    breakout_lines (stacked_column_breakout: dashed lines from the broken-out segment's corners)
  text        bold/underlined/white/colored text come with each label's style
  chart_titles / axis_title  top-left titles
"""
import os, sys, re, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import stacked_column_gdi as C            # noqa: E402
import layout as LY           # noqa: E402
from stacked_column_new import make_record, make_breakout, make_page, render_new, add_legend, parse_fmt   # noqa: E402,F401  (new-data entry points)

FAMILY = 'stacked_column'
TYPES = {'stacked_column', 'stacked_column_breakout'}

# ---------------------------------------------------------------------------------------------- measured frame
# the reference tool default frame on the standard 648.2 x 384.2 pt Chart Picture (slides 122 170 184 195 200 202, all exact):
# plot top 61.5, plot bottom 311.2 (= h - 73.0), plot left 87.5 with a value axis. Expressed as fractions of the box.
FRAME_TOP = 61.5 / 384.2
FRAME_BOTTOM = 73.0 / 384.2
FRAME_LEFT_AXIS = 87.5 / 648.2
FRAME_RIGHT = 123.2 / 648.2          # right margin with nothing to the right of the plot (170 197 200; 202 has 104.4, 184 84.9)
FRAME_SIDE_NOAXIS = 0.015            # no value axis and nothing to the right: ~1.5 % side margins (102 209 211 274 190)
BAR_RATIO = 2.0 / 3.0                # bar width / stack pitch (default; 26 of 41 family charts)
TICK_LEN = 3.3                       # tick mark length outward (40, 122, 170, 202: 3.3 pt)
INLINE_GAP = 24.0                    # legend_inline / side labels: layout x = plot right + 24.0 (231 248 251 265 279)
AXIS_TITLE_BASE = 25.5               # axis title baseline above the plot top (40 122 170 195 202)
DATA_ROW_GAP = 27.0                  # first data row layout top below the plot bottom (40: 27.0, 265: 27.2)
TOTAL_GAP_FIX = {'CALIBRI': 0.65}    # total_origin_gap is 0.6-0.7 pt short for Calibri (40: 7/7 +0.7, 265: 6/6 +0.6)
ROW_LEG_SPACE = 8.54                 # row legend: text end -> next swatch (122: 20.4 between texts = 8.54 + swatch + gap)
ROW_LEG_TOP = 9.2                    # row legend layout top below the last category row (122: 336.4 = 311.2 + 2.5 + 13.5 + 9.2)
MARKER_LABEL_K = 2.123               # marker label layout top = dash y - 2.123 x size (40: 23.35 pt at 11 pt, all 7)
REF_LABEL_DX = 5.9                   # goal-line label layout x = plot right + 5.9, block centred on the line (200)
REF_LABEL_TOP_K = 0.97               # goal-line label: first line layout top = line y - 0.97 x size (200: 9.7 at 10 pt)
INLINE_SWATCH_DY = 1.6                # inline legend with swatches: item centre this far above the segment centre (81: 1.6-1.8 pt)
END_LABEL_DX = 24.04                 # series_end_label layout x = plot right + 24.04: The reference tool default (217 229 231 279; 200 is hand-dragged)
SIDE_RIGHT = 4.8                     # side/CAGR column: centre = box right - 4.8 - widest cell / 2 (248 265 231)
ARROW_CLEAR = 31.0                   # two-arrow CAGR (peak): vertex above the total label's top (267: 31 pt; one arrow 265: 10 pt)
ONE_COL_MAX = 150.0                  # widest single column (pt)
MARKER_EXT = 0.125                   # marker dash extends this x bar width past each bar side (40: 5.7 / 45.4)


# ---------------------------------------------------------------------------------------------- text (the reference tool origin)
# the reference tool positions every string by its GDI+ LAYOUT origin: left = layout x, centred = layout x + advance/2,
# right = layout x + advance. common.text() treats x as the PEN (layout + pad), which put every generated string
# pad (= size/6) left of the original on all 18 labels of slide 202 (dx -1.8 pt at 11 pt). T()/TL() add the pad back.
# common.VK leaves centred strings 0.2 pt off: CG +0.20 (170 202 122, 49 labels), Arial -0.20 (81 102 139 226 231 248
# 258 281, 160 labels, 10-12 pt), Calibri +0.23 / +0.40 (40 at 11 pt, 265 at 10 pt). Baseline correction in pt:
VK_FIX = {'CENTURY GOTHIC': -0.20, 'ARIAL': 0.20, 'CALIBRI': -0.30}
TICK_LABEL_GAP = 2.9                 # with tick marks: tick label advance ends 2.9 + pad left of the plot (202, 40)


def T(job, s, x, y, st, align='l', valign='baseline', angle=0.0, key=None):
    return C.text(job, s, x + C.metrics(st)[0], y, st, align=align, valign=valign, angle=angle, key=key)


MOVE_UP = {'cagr'}                  # furniture that is moved clear of text already placed (collision pass, fault class "overlap")
MOVE_DOWN = {'side'}


def _boxes(job):
    b = getattr(job, '_sc_boxes', None)
    if b is None:
        b = []
        try:
            job._sc_boxes = b
        except Exception:
            pass
    return b


def _hit(a, b, frac=0.15):
    ix = min(a[0] + a[2], b[0] + b[2]) - max(a[0], b[0])
    iy = min(a[1] + a[3], b[1] + b[3]) - max(a[1], b[1])
    if ix <= 0 or iy <= 0:
        return False
    return ix * iy > frac * min(a[2] * a[3], b[2] * b[3])


def TL(job, lines, x, y, st, align='c', valign='middle', key=None, pitch=None):
    lines = [l for l in (lines or []) if l is not None]
    if not lines:
        return []
    p = pitch or C.line_pitch(st)
    n = len(lines)
    if valign == 'middle':
        b0 = y + C.VK.get(C._face(st), 0.35) * st.size + VK_FIX.get(C._face(st), 0.0) - (n - 1) * p / 2
    elif valign == 'top':
        b0 = y + C.metrics(st)[1]
    elif valign == 'bottom':
        b0 = y - (n - 1) * p
    else:
        b0 = y
    w = max(C.text_width(l, st) for l in lines)
    x0 = x if align == 'l' else (x - w / 2 if align == 'c' else x - w)
    top = b0 - C.metrics(st)[1]
    box = (x0, top, w, n * p)
    reg = _boxes(job)
    if key in MOVE_UP or key in MOVE_DOWN:
        sgn = -1 if key in MOVE_UP else 1
        for k in range(0, 7):
            cand = (box[0], box[1] + sgn * k * p, box[2], box[3])
            if not any(_hit(cand, o[1]) for o in reg):
                b0 += sgn * k * p
                box = cand
                break
    reg.append((key, box))
    return [T(job, l, x, b0 + k * p, st, align, 'baseline', key=key) for k, l in enumerate(lines)]


def total_label(job, stack_rect, lines, st, key='total', dy=0.0):
    """column total centred over the stack; last line's layout origin total_origin_gap above the stack top (ADR-0015).
    dy: extra lift (new data: a total that would touch its neighbour's goes up a row)."""
    x, y, w, h = stack_rect
    gap = C.GM.total_origin_gap(C._face(st), st.size, len(lines) - 1) + TOTAL_GAP_FIX.get(C._face(st), 0.0)
    return TL(job, lines, x + w / 2, y - gap + C.metrics(st)[1] - dy, st, align='c', valign='bottom', key=key)


def row_legend(job, x, y, items, st, key='legend'):
    cx = x
    for it in items:
        C.rect(job, (cx, y + C.metrics(st)[1] - 0.35 * st.size - C.LEG_SWATCH / 2, C.LEG_SWATCH, C.LEG_SWATCH), it['color'], key, kind='fill')
        T(job, it['name'], cx + C.LEG_SWATCH + C.LEG_TEXT_GAP, y, st, align='l', valign='top', key=key)
        cx += C.LEG_SWATCH + C.LEG_TEXT_GAP + C.text_width(it['name'], st) + ROW_LEG_SPACE


def _split_legend(ch, lg):
    """legend records that hold SEVERAL entries (102: one record 'Rest of World' / 'Latin America and' / 'the Caribbean' /
    ... for 6 series): split into one entry per name, a line that starts in lower case (or follows one ending in 'and',
    ',', '&', '-') continuing the entry above. Kept only when the entries then match the series count; the first entry
    keeps the record's swatch colour, the others take the series colours from the top series down (the legend reads top
    to bottom), skipping colours already used. Otherwise the records are returned unchanged."""
    ser = ch.get('series') or []
    if not lg or len(lg) >= len(ser) or not any(len(r.get('lines') or []) > 1 for r in lg):
        return lg
    out = []
    for r in lg:
        ents = []
        for l in r.get('lines') or []:
            t = (l or '').strip()
            if not t:
                continue
            if ents and (t[0].islower() or re.search(r'(\band|,|&|-)\s*$', ents[-1][-1])):
                ents[-1].append(l)
            else:
                ents.append([l])
        out.append((r, ents))
    total = sum(len(e) for _, e in out)
    if total != len(ser):
        return lg
    used = {((r.get('anchor') or {}).get('swatch_color') or '').upper() for r, _ in out}
    pool = [(s.get('color') or '').upper() for s in reversed(ser) if (s.get('color') or '').upper() not in used]
    res = []
    for r, ents in out:
        for j, e in enumerate(ents):
            a = dict(r.get('anchor') or {})
            if j > 0:
                a['swatch_color'] = pool.pop(0) if pool else 'CAC8C8'
            res.append(dict(r, lines=list(e), anchor=a))
    return res


def _inside_legend(job, lg, st, Lo, SR, px, py, pw, ph, ch=None):
    """options.legend.position = inside (gallery 8, 102, 238): one column of swatch + name INSIDE the plot, at the first
    free spot scanning from the top-left (left to right, then down): the block never covers a bar, a segment label, a
    total or any other text (critic r3 F1: on 8 the legend was set in the right column, over the next chart).
    Returns False when no spot is free (the caller then uses the right column)."""
    rows = []
    for r in lg:
        s = _sty(r, st)
        rows.append((r, s, len(r['lines']) * C.line_pitch(s) + 2.0,
                     C.LEG_SWATCH + C.LEG_TEXT_GAP + max(C.text_width(l, s) for l in r['lines'])))
    bw = max(w for _, _, _, w in rows) + 2.0
    bh = sum(h for _, _, h, _ in rows)
    obst = [rr for rs in SR for _, rr in rs] + [b for _, b in _boxes(job)]
    if ch is not None and _pens(ch).get('connector'):
        # dashed connectors run between neighbouring stacks from their tops down: the legend keeps out of those gaps
        for a, b in zip(SR, SR[1:]):
            if a and b:
                xa = max(rr[0] + rr[2] for _, rr in a)
                xb = min(rr[0] for _, rr in b)
                yt = min(min(rr[1] for _, rr in a), min(rr[1] for _, rr in b))
                obst.append((xa, yt, max(0.5, xb - xa), py + ph - yt))
    pad = 3.0
    step = 4.0
    y = py + pad
    while y + bh <= py + ph - pad:
        x = px + pad
        while x + bw <= px + pw - pad:
            cand = (x - 1.0, y - 1.0, bw + 2.0, bh + 2.0)
            if not any(cand[0] < o[0] + o[2] and o[0] < cand[0] + cand[2] and cand[1] < o[1] + o[3]
                       and o[1] < cand[1] + cand[3] for o in obst):
                yy = y
                Lo.legend_rows = []
                for r, s, h, _ in rows:
                    col = (r.get('anchor') or {}).get('swatch_color') or 'CAC8C8'
                    C.rect(job, (x, yy + 1.5, C.LEG_SWATCH, C.LEG_SWATCH), col, 'legend', kind='fill')
                    TL(job, r['lines'], x + C.LEG_SWATCH + C.LEG_TEXT_GAP, yy, s, align='l', valign='top', key='legend')
                    Lo.legend_rows.append(yy + 1.5 + C.LEG_SWATCH / 2)
                    yy += h
                Lo.legend_right = x + bw
                return True
            x += step
        y += step
    return False


NUM = re.compile(r'[-+]?\$?\d[\d,]*\.?\d*')


def _num(s):
    m = NUM.search(s or '')
    if not m:
        return None
    try:
        return float(m.group(0).replace('$', '').replace(',', ''))
    except ValueError:
        return None


def _pct_in(lines):
    for l in lines or []:
        m = re.search(r'\(?(-?\d+(?:\.\d+)?)%\)?', l)
        if m:
            return float(m.group(1))
    return None


def _pens(ch):
    out = {}
    for p in ch.get('pens') or []:
        out.setdefault(p['role'], []).append(p)
    return out


GIVEN_MIN_H = 0.3    # a label given in the record is drawn in a segment at least this x its block height (81)
FOOT_DX = 1.6        # footnote block: pen start this far right of the last column's left edge (211)
FOOT_GAP = 8.5       # footnote block: first layout top this far under the category row (211: 13 pt between the inks)


def _is_foot(line):
    s = (line or '').lstrip()
    return bool(s) and (s[0] in '¹²³⁴⁵⁶⁷⁸⁹⁰*†')


def _pen(p, default=None):
    if not p:
        return default
    return dict(color=p['color'], width_pt=p['width_pt'], dash=p.get('dash') or 'solid', dash_pattern=p.get('dash_pattern'))


def _sty(rec, default):
    return C.label_style(rec, default)


def _stack_index(stacks):
    return {s['id']: k for k, s in enumerate(stacks)}


# ---------------------------------------------------------------------------------------------- values (B0)
def segment_values(ch):
    """signed value per segment, per stack: [[v, ...], ...]. Missing values come from the label text
    ('(51%)' share, else the first number), else an equal share of the stack total."""
    stacks = ch.get('stacks') or []
    va = ch.get('value_axis') or {}
    mirrored = va.get('scale') == 'unsigned_mirrored'
    series0 = (ch.get('series') or [{}])[0].get('name')
    # a chart that can hold negatives: a value label read as a plain number cannot give the sign (critic F1: 228, 279,
    # 105 were drawn with costs and closings above the axis). Such a chart with a missing value is REFUSED.
    neg_possible = any((t.get('value') or 0) < 0 for t in va.get('ticks') or []) or \
        bool(C.labels_for(ch, 'stack_bottom')) or mirrored or 'negatives' in (ch.get('features') or []) or \
        any(str(l).strip().startswith(('-', '(', '−')) for s in stacks for g in s.get('segments') or []
            for l in (g.get('label') or [])[:1])
    out = []
    for s in stacks:
        vals = []
        tot = _num((s.get('total') or [''])[0]) if s.get('total') else None
        for g in s['segments']:
            v = g.get('value')
            if v is None and g.get('share') is not None:
                v = g['share'] * (tot or 100.0)
            if v is None:
                p = _pct_in(g.get('label'))
                if p is not None:
                    v = p * ((tot or 100.0) / 100.0) if tot else p
                else:
                    v = _num(' '.join(g.get('label') or []))
                    if v is not None and neg_possible:
                        raise ValueError('stacked_column: segment %s has no value and its label %r does not give the '
                                         'sign (the chart has negatives); give "value" for every segment'
                                         % (g.get('id'), ' '.join(g.get('label') or [])))
            vals.append(v)
        known = [abs(v) for v in vals if v is not None]
        if any(v is None for v in vals):
            # a missing value is only derived as the REMAINDER of a known whole: the printed stack total, or 100 for a
            # breakout column of percentages. Anything else is refused (critic F1: 105, 228 had no values at all).
            pct_whole = ch.get('chart_type') == 'stacked_column_breakout' and known and \
                all(_pct_in(g.get('label')) is not None for g, v in zip(s['segments'], vals) if v is not None)
            whole = tot if tot else (100.0 if pct_whole else None)
            if not whole or whole <= sum(known) or sum(1 for v in vals if v is None) > 1:
                miss = [g.get('id') for g, v in zip(s['segments'], vals) if v is None]
                raise ValueError('stacked_column: segment(s) %s of stack %s have no value (no value, share or numeric '
                                 'label, and no total to take the rest from); a chart is not drawn from guessed values'
                                 % (', '.join(miss), s.get('id')))
            if not tot:
                tot = whole
        fill = (tot - sum(known)) / max(1, sum(1 for v in vals if v is None)) if tot and tot > sum(known) else \
            (sum(known) / len(known) if known else 1.0)
        vals = [fill if v is None else v for v in vals]
        if mirrored and len(vals) > 1 and all(v >= 0 for v in vals):
            vals = [-v if (g.get('series') == series0 or (k == 0 and series0 is None)) else v
                    for k, (v, g) in enumerate(zip(vals, s['segments']))]
        out.append(vals)
    return out


def signed_ticks(ch):
    """[(value, text, label_record)] from axis_tick labels (top -> bottom order in the data) and value_axis.ticks.
    unsigned_mirrored: ticks listed below the 0 tick are negative."""
    va = ch.get('value_axis') or {}
    recs = C.labels_for(ch, 'axis_tick')
    tv = {}
    for t in va.get('ticks') or []:
        if t.get('value') is not None:
            tv.setdefault(t['text'].strip(), t['value'])
    out = []
    below_zero = False
    mirrored = va.get('scale') == 'unsigned_mirrored'
    for r in recs:
        txt = ' '.join(r['lines']).strip()
        v = tv.get(txt)
        if v is None:
            v = _num(txt)
        if v is None:
            continue
        if mirrored and below_zero and v > 0:
            v = -v
        if v == 0:
            below_zero = True
        out.append((v, txt, r))
    if not out:
        for t in va.get('ticks') or []:
            if t.get('value') is not None:
                out.append((t['value'], t['text'], None))
    return out


# ---------------------------------------------------------------------------------------------- layout
class Layout:
    pass


def _right_items(ch, st):
    """widths of the furniture right of the plot: inline legend, right legend column, side/cagr columns."""
    feats = set(ch.get('features') or [])
    opt = ch.get('options') or {}
    lg = C.labels_for(ch, 'legend')
    legpos = (opt.get('legend') or {}).get('position') if isinstance(opt.get('legend'), dict) else None
    leg_w = 0.0
    inline = 'legend_inline' in feats and legpos not in ('bottom', 'top')
    if lg and (inline or legpos in (None, 'right')):
        for r in lg:
            s = _sty(r, st)
            leg_w = max([leg_w] + [C.text_width(l, s) for l in r['lines']])
        if not inline:
            leg_w += C.LEG_SWATCH + C.LEG_TEXT_GAP
    side = C.labels_for(ch, 'cagr_cell') + C.labels_for(ch, 'side_column_cell') + C.labels_for(ch, 'side_column_header')
    stacks = ch.get('stacks') or []
    last = stacks[-1]['id'] if stacks else None
    side_w = 0.0
    for r in side:
        a = r.get('anchor') or {}
        if a.get('stack') not in (None, last) and r in C.labels_for(ch, 'cagr_cell'):
            continue                                  # a CAGR arrow label over the chart, not a column cell
        s = _sty(r, st)
        side_w = max([side_w] + [C.text_width(l, s) for l in r['lines']])
    return leg_w, side_w, inline, legpos


def user_layout(job, ch):
    """Generate takes no per-chart layout table: the plot frame comes from layout.compute (ADR-0021) and the user's own
    options (options.plot_area, options.bar_gap).  Kept as a hook so a caller can still pass chart['layout'] =
    {vmin, vmax} (a fixed value range, user level)."""
    lay = ch.get('layout')
    return lay if isinstance(lay, dict) and set(lay) <= {'vmin', 'vmax'} else {}


def layout(job, ch, st, vals, ticks):
    UL = user_layout(job, ch)
    Lo = Layout()
    stacks = ch['stacks']
    n = len(stacks)
    pens = _pens(ch)
    LAY = LY.compute(ch, job.page, box_pt=(job.w_pt, job.h_pt))
    Lo.lay = LAY
    left, top, pw, ph = LAY.plot
    right, bottom = left + pw, top + ph
    _, _, inline, legpos = _right_items(ch, st)
    # ---- value scale: ticks lo..hi map onto the frame when an axis is shown, else min(0, data min)..data max
    pos = [sum(v for v in vs if v > 0) for vs in vals]
    neg = [sum(v for v in vs if v < 0) for vs in vals]
    vmax = max(pos + [0.0]); vmin = min(neg + [0.0])
    if ticks:
        vmax = max(t[0] for t in ticks)
        vmin = min(t[0] for t in ticks)
        vmax = max(vmax, max(pos + [0.0])) if vmax <= vmin else vmax
    if UL.get('vmax') is not None:
        vmax = UL['vmax']
    if UL.get('vmin') is not None:
        vmin = UL['vmin']
    if vmax <= vmin:
        vmax = vmin + 1
    Lo.plot = (left, top, pw, ph)
    Lo.vmin, Lo.vmax = vmin, vmax
    Lo.scale = C.Scale(vmin, vmax, bottom, top)
    Lo.breakout = ch.get('chart_type') == 'stacked_column_breakout' and not ticks
    # ---- stack x: the shared slots (one per stack, half a gap inside the frame at both ends)
    if len(LAY.slots) == n:
        Lo.xs = [s for s, _ in LAY.slots]
        Lo.bw = LAY.slots[0][1] if n else pw
        Lo.pitch = LAY.pitch
    else:
        pitch = pw / max(1, n)
        Lo.bw = pitch * BAR_RATIO
        Lo.pitch = pitch
        Lo.xs = [left + pitch * k + (pitch - Lo.bw) / 2 for k in range(n)]
    if n == 1 and ch.get('chart_type') == 'stacked_column' and Lo.bw > ONE_COL_MAX:   # a lone column fills its slot: cap it, centred
        Lo.xs = [Lo.xs[0] + (Lo.bw - ONE_COL_MAX) / 2]
        Lo.bw = ONE_COL_MAX
    Lo.inline, Lo.legpos = inline, legpos
    return Lo


def page_fix(page):
    """Repair what extraction leaves when a shared legend straddles two Chart Pictures (246, 258): a one-segment stack with no
    category, total or label is a legend swatch; its name (an annotation) joins the legend of the sibling chart, and a stack
    without a category takes the annotation that equals a category of a sibling chart.  Runs once per page, on user-level data."""
    if not page or page.get('_sc_fixed'):
        return
    page['_sc_fixed'] = True
    chs = [c for c in page.get('charts') or [] if c.get('chart_type') in TYPES and c.get('stacks')]
    for ch in chs:
        L = ch.setdefault('labels', {})
        has_cat = {r.get('target') for r in L.get('category', [])}
        sw = []
        for s_ in ch['stacks']:
            sg = s_['segments']
            lab_t = {r.get('target') for r in L.get('stack_top', [])}
            if len(sg) == 1 and not s_.get('category') and not s_.get('total') and s_['id'] not in lab_t and not sg[0].get('label')                     and s_['id'] not in has_cat and len(ch['stacks']) > 2:
                sw.append(s_)
        for s_ in sw:
            ch['stacks'].remove(s_)
            col = s_['segments'][0].get('color')
            ann = [r for r in L.get('annotation', []) if (r.get('anchor') or {}).get('near_stack') == s_['id']]
            for r in ann:
                L['annotation'].remove(r)
                for o in chs:
                    if o is not ch and C.labels_for(o, 'legend') and not any(' '.join(x['lines']) == ' '.join(r['lines'])
                                                                             for x in C.labels_for(o, 'legend')):
                        lg = dict(r); lg['anchor'] = dict(swatch_color=col)
                        o['labels']['legend'].append(lg)
    cats = {' '.join(r['lines']) for o in chs for r in C.labels_for(o, 'category')}
    for ch in chs:
        L = ch.setdefault('labels', {})
        has_cat = {r.get('target') for r in L.get('category', [])}
        for s_ in ch['stacks']:
            if s_['id'] in has_cat:
                continue
            for r in list(L.get('annotation', [])):
                if (r.get('anchor') or {}).get('near_stack') == s_['id'] and ' '.join(r['lines']) in cats:
                    L['annotation'].remove(r)
                    L.setdefault('category', []).append(dict(r, target=s_['id']))
                    break


def auto_legend(ch, UL):
    """F6: a new-data chart with more than one series, no legend and no series names inside its segment labels gets a legend
    (bottom row when the names fit, else a right column).  Gallery records keep exactly what the data lists."""
    if UL.get('gallery') or C.labels_for(ch, 'legend') or (ch.get('options') or {}).get('legend') is False:
        return ch
    ser = [s for s in (ch.get('series') or []) if s.get('name') and not str(s['name']).startswith('#')]
    if len({s['name'] for s in ser}) < 2:
        return ch
    seg_txt = ' '.join(' '.join(r['lines']) for r in C.labels_for(ch, 'segment'))
    if all(s['name'] in seg_txt for s in ser):
        return ch
    import copy
    ch = copy.deepcopy(ch)
    st = ch.get('style') or {}
    sty = dict(font=st.get('font', 'ARIAL'), size_pt=st.get('label_pt', 10.0), bold=False, italic=False, underline=False,
               color='000000', angle_deg=0.0)
    ch.setdefault('labels', {})
    ch.setdefault('options', {})
    add_legend(ch['labels'], ch['options'], [dict(name=s['name'], color=s.get('color') or C.series_color(ch, s['name'], k))
                                             for k, s in enumerate(ser)], st.get('font', 'ARIAL'), st.get('label_pt', 10.0), None, sty)
    ch['features'] = list(ch.get('features') or []) + ['legend']
    return ch


# ---------------------------------------------------------------------------------------------- geometry
def stack_rects(ch, Lo, vals):
    """per stack: list of (segment, rect) bottom -> top for positives, top -> bottom for negatives."""
    out = []
    pb, ph = Lo.plot[1] + Lo.plot[3], Lo.plot[3]
    for k, (s, vs) in enumerate(zip(ch['stacks'], vals)):
        x = Lo.xs[k]
        rs = []
        if Lo.breakout and ch['chart_type'] == 'stacked_column_breakout':
            tot = sum(abs(v) for v in vs) or 1.0
            y = pb
            for g, v in zip(s['segments'], vs):
                h = abs(v) / tot * ph
                rs.append((g, (x, y - h, Lo.bw, h)))
                y -= h
        else:
            up = dn = 0.0
            for g, v in zip(s['segments'], vs):
                if v >= 0:
                    y0, y1 = Lo.scale(up), Lo.scale(up + v); up += v
                    rs.append((g, (x, y1, Lo.bw, y0 - y1)))
                else:
                    y0, y1 = Lo.scale(dn), Lo.scale(dn + v); dn += v
                    rs.append((g, (x, y0, Lo.bw, y1 - y0)))
        out.append(rs)
    return out


def _top_of(rs):
    return min([r[1] for _, r in rs] or [0])


def _bot_of(rs):
    return max([r[1] + r[3] for _, r in rs] or [0])


# ---------------------------------------------------------------------------------------------- build
FIT_H = 0.75                         # a label stays inside when its width fits and the segment is at least this x the block height


def _fits(r, lines, s, keep=False):
    """B1 with the gallery's habit: authors keep a label that fits the width when the segment is almost as tall as the text
    (ratio >= 0.75; the strict ADR-0006 rule is 1.2).  options.keep_labels keeps every label that fits the width."""
    bw, bh = C.block_size(lines, s)
    if bw > r[2] * 1.12:                  # the gallery lets a label overhang a narrow column by a few points
        return False
    return keep or r[3] >= FIT_H * bh


def _claim_headers(ch):
    """A short axis_title / free label anchored to the stack of a CAGR column is the first line of that column's header
    ("3 Year" over "CAGR", 272): move it out of the title roles into ch['_hdr_extra'][stack]."""
    if ch.get('_hdr_extra') is not None:
        return
    ch['_hdr_extra'] = {}
    heads = {(r.get('anchor') or {}).get('stack') for r in C.labels_for(ch, 'cagr_cell')
             if ' '.join(r['lines']).strip().upper() == 'CAGR'}
    heads.discard(None)
    for role in ('axis_title', 'free'):
        keep = []
        for r in (ch.get('labels') or {}).get(role, []):
            sk = (r.get('anchor') or {}).get('near_stack')
            if sk in heads and len(' '.join(r['lines'])) <= 14 and not re.search(r'\d{4}\s*[-–]', ' '.join(r['lines'])):
                ch['_hdr_extra'].setdefault(sk, []).append(r)
            else:
                keep.append(r)
        if role in (ch.get('labels') or {}):
            ch['labels'][role] = keep


CAT_MIN_PT = 8.0
CAT_BAND_MAX = 0.30


def _fit_new_categories(job, ch, st, Lo):
    """NEW data only (records from make_record): category names fit their column slot in the gallery's order
    1. wrapped to the slot (column pitch - 2 pt) on at most 3 lines, at the label size, then 1 and 2 pt smaller (>= 8 pt);
    2. else rotated -45 degrees at the smaller size, wrapped to 2 lines or cut with an ellipsis so they stay inside the
       chart box (left edge, at most 30 % of its height); a predicted plot frame then gives up the room under it (a
       plot_area the user gave is never moved: the names are cut to the room it leaves).
    Critic F4: 15 names of 30 characters printed on one line into each other."""
    import copy as _cp
    cats = C.labels_for(ch, 'category')
    if not cats:
        return ch
    ch = dict(ch)
    ch['labels'] = dict(ch.get('labels') or {})
    ch['labels']['category'] = [dict(r, style=dict(r.get('style') or {})) for r in cats]
    cats = ch['labels']['category']
    slot = max((Lo.pitch if getattr(Lo, 'pitch', None) else Lo.bw) - 2.0, Lo.bw)
    base = C.label_style(cats[0], st)
    texts = [' '.join(r['lines']) for r in cats]
    sizes = [base.size] + [s_ for s_ in (base.size - 1, base.size - 2) if s_ >= CAT_MIN_PT]
    sidx0 = _stack_index(ch['stacks'])
    cxs = [Lo.xs[sidx0.get(r.get('target'), 0)] + Lo.bw / 2 for r in cats]
    for size in sizes:
        s = _cp.copy(base); s.size = size
        out = []
        for t in texts:
            words = t.split()
            wmax = max([C.text_width(w_, s) for w_ in words] or [0.0])
            # a word wider than the slot keeps its own line; the block is accepted when it does not come within 4 pt
            # of a neighbour, line by line (critic r3 F5: ONE long name turned every name -45 deg)
            ls = [t] if C.text_width(t, s) <= slot else C.wrap(t, s, max(slot, wmax))
            if len(ls) > 4:              # (the gallery stacks up to 4 lines under a column: 44 'Public / Health ...')
                out = None
                break
            out.append(ls)
        if out is not None:
            order = sorted(range(len(cats)), key=lambda i: cxs[i])
            for a, b in zip(order, order[1:]):
                for li in range(min(len(out[a]), len(out[b]))):
                    if cxs[b] - C.text_width(out[b][li], s) / 2 - (cxs[a] + C.text_width(out[a][li], s) / 2) < 4.0:
                        out = None
                        break
                if out is None:
                    break
        if out is not None:
            for r, ls in zip(cats, out):
                r['lines'] = ls
                r['style']['size_pt'] = size
            _make_room(job, ch, st, Lo, max(len(ls) for ls in out) * C.line_pitch(s) + 2.5)
            return ch
    # rotated
    size = max(CAT_MIN_PT, base.size - 1)
    s = _cp.copy(base); s.size = size
    p = C.line_pitch(s)
    px, py, pw, ph = Lo.plot
    H = job.h_pt
    given = bool((getattr(Lo, 'lay', None) and Lo.lay.given or {}).get('plot_area'))
    room = (H - (py + ph) - 4.0) if given else CAT_BAND_MAX * H
    lmax = max(room / 0.7071 - p, 3 * p)
    band = 0.0
    sidx = _stack_index(ch['stacks'])
    for r, t in zip(cats, texts):
        k = sidx.get(r.get('target'), 0)
        cx = Lo.xs[k] + Lo.bw / 2
        lm = min(lmax, (cx + 0.83 * size) / 0.7071)
        ls = [t] if C.text_width(t, s) <= lm else C.wrap(t, s, lm)
        if len(ls) > 2:
            ls = [ls[0], ' '.join(ls[1:])]
        ls = [_ellipsize(l, s, lm) for l in ls]
        r['lines'] = ls
        r['style']['size_pt'] = size
        r['style']['angle_deg'] = -45.0
        band = max(band, max(C.text_width(l, s) for l in ls) * 0.7071 + len(ls) * p * 0.7071 + 0.85 * size)
    _make_room(job, ch, st, Lo, band)
    return ch


def _make_room(job, ch, st, Lo, band):
    """a PREDICTED frame gives up the room the category band, the bottom legend and the data rows need under it, so
    nothing runs into the source line (critic r3: a bottom legend 3 pt over the source); a given plot_area never moves."""
    px, py, pw, ph = Lo.plot
    H = job.h_pt
    if bool((getattr(Lo, 'lay', None) and Lo.lay.given or {}).get('plot_area')):
        return
    rows = len({(r.get('anchor') or {}).get('row', 0) for r in C.labels_for(ch, 'data_row_cell')})
    need = band + 4.0 + (rows * C.line_pitch(st) * 1.05 + 4.0 if rows else 0.0)
    if C.labels_for(ch, 'legend') and Lo.legpos == 'bottom':
        need += C.line_pitch(st) + ROW_LEG_TOP + 9.0
    free = H - (py + ph)
    if need > free:
        nh = max(ph - (need - free), 0.4 * ph)
        Lo.plot = (px, py, pw, nh)
        Lo.scale = C.Scale(Lo.vmin, Lo.vmax, py + nh, py)


def _ellipsize(t, s, w):
    if C.text_width(t, s) <= w:
        return t
    while t and C.text_width(t + '…', s) > w:
        t = t[:-1]
    return t.rstrip() + '…'


def _rotated_category(job, lines, cx, pb, s, ang):
    """-45 degree category name under its column (gallery 133, 271 rule shared with mosaic): the first line's pen end
    at (column centre + 0.83 x size, plot bottom + 0.85 x size); later lines one pitch further along the text's down
    axis. Returns the lowest y it reaches."""
    a = math.radians(ang)
    u = (math.cos(a), math.sin(a)); v = (-math.sin(a), math.cos(a))
    p = C.line_pitch(s)
    low = pb
    for i, l in enumerate(lines):
        w = C.text_width(l, s)
        ex, ey = cx + 0.83 * s.size + i * p * v[0], pb + 0.85 * s.size + i * p * v[1]
        C.text(job, l, ex - w * u[0], ey - w * u[1], s, align='l', valign='baseline', angle=ang, key='cat')
        low = max(low, ey - w * u[1] + C.metrics(s)[2])       # the text's start is its lowest point
    return low + 2.0


def build(prs, job):
    C.set_box_height(job.h_pt)      # legend swatch size scales with the chart box height
    page_fix(job.page)
    ch = job.chart
    stacks = ch.get('stacks') or []
    if not stacks:
        return
    st = job.font()
    pens = _pens(ch)
    feats = set(ch.get('features') or [])
    vals = segment_values(ch)
    ticks = signed_ticks(ch)
    page_fix(job.page)
    ch = job.chart
    _claim_headers(ch)
    UL = user_layout(job, ch)
    ch = auto_legend(ch, UL)
    Lo = layout(job, ch, st, vals, ticks)
    if ch.get('_auto_labels'):
        ch = _fit_new_categories(job, ch, st, Lo)
    px, py, pw, ph = Lo.plot
    SR = stack_rects(ch, Lo, vals)
    sidx = _stack_index(stacks)
    sep_w = (ch.get('style') or {}).get('separator_width_pt') or C.separator_width(job.h_pt)
    sep_pen = _pen((pens.get('separator') or [None])[0], dict(color='FFFFFF', width_pt=sep_w))
    hair = {p['color']: _pen(p) for p in pens.get('hairline_bar') or []}

    # ---- segments + separators (every segment outlined by the white pen, style-spec 6)
    for rs in SR:
        for g, r in rs:
            fill = g.get('color') or C.series_color(ch, g.get('series'))
            if r[3] <= 1e-6:
                continue                                   # a zero-height segment draws nothing, and gets no label (F5)
            if r[3] < 1.0 and (g.get('hairline') or fill in hair or r[3] < 0.5):
                y = r[1] + r[3] / 2
                C.line(job, [(r[0], y), (r[0] + r[2], y)], hair.get(fill) or dict(color=fill, width_pt=1.0), 'hair')
                continue
            C.rect(job, r, fill, g['id'])
        for g, r in rs:
            if r[3] < 1.0:
                continue
            x, y, w, h = r
            C.line(job, [(x, y), (x + w, y)], sep_pen, 'sep')
            C.line(job, [(x, y + h), (x + w, y + h)], sep_pen, 'sep')
            C.line(job, [(x, y), (x, y + h)], sep_pen, 'sep')
            C.line(job, [(x + w, y), (x + w, y + h)], sep_pen, 'sep')

    # ---- value axis, axis lines
    axis_pen = _pen((pens.get('axis') or [None])[0])
    tick_pen = _pen((pens.get('tick') or [None])[0])
    y0 = Lo.scale(0.0) if Lo.vmin < 0 <= Lo.vmax else py + ph
    if ticks:
        for v, t, r in ticks:
            yy = Lo.scale(v)
            s = _sty(r, st)
            TL(job, [t], px - (TICK_LABEL_GAP + C.metrics(s)[0] if tick_pen else C.AXIS_GAP), yy, s, align='r', valign='middle', key='axis')
            if tick_pen:
                C.line(job, [(px, yy), (px - TICK_LEN, yy)], tick_pen, 'tick')
    if axis_pen:
        n_axis = (pens.get('axis') or [{}])[0].get('count', 1)
        C.line(job, [(px, y0), (px + pw, y0)], axis_pen, 'axis')
        if ticks or n_axis >= 2:
            C.line(job, [(px, Lo.scale(Lo.vmax)), (px, Lo.scale(Lo.vmin))], axis_pen, 'axis')
    for p in pens.get('break_mark') or []:
        bp = _pen(p)
        for xb in (px - 2.3, px + pw - 16.6):
            yb = y0 - 16.0
            C.line(job, [(xb, yb), (xb + 4.6, yb - 1.5), (xb + 9.1, yb), (xb + 13.7, yb - 1.5)], bp, 'break')

    # ---- segment labels (B1: inside, else leader when the chart has leader pens, else inside anyway)
    leader_pen = _pen((pens.get('leader') or [None])[0])
    keep_labels = bool((ch.get('options') or {}).get('keep_labels'))
    # new data (critic r3 F5: no segment label at all on 25 pt columns): ONE size for every generated label, the largest
    # (label size down to 8 pt) at which each one-line value fits its column width; a label that needs less than 8 pt
    # is left to B1 (wrap / drop) as before
    auto_size = None
    if ch.get('_auto_labels'):
        need = []
        for rs in SR:
            for g, r in rs:
                for rec in C.labels_for(ch, 'segment', g['id'])[:1]:
                    if rec.get('auto') and r[3] > 1e-6 and len(rec['lines']) == 1:
                        s_ = _sty(rec, st)
                        tw = C.text_width(rec['lines'][0], s_)
                        sz = s_.size if tw <= r[2] - 2.0 else s_.size * (r[2] - 2.0) / max(tw, 1e-6)
                        sz = math.floor(sz * 2.0) / 2.0
                        if sz >= 8.0:
                            need.append(sz)
        if need:
            auto_size = min(need)
    for rs in SR:
        for g, r in rs:
            recs = C.labels_for(ch, 'segment', g['id'])
            if not recs:
                continue
            rec = recs[0]
            s = _sty(rec, st)
            if auto_size is not None and rec.get('auto'):
                s = s.but(size=min(s.size, auto_size))
            lines = rec['lines']
            if r[3] <= 1e-6:
                continue
            if rec.get('auto') and C.block_size(lines, s)[0] > r[2] - 2.0 and r[2] > 12.0:
                # a generated label wider than its column wraps to the column (<= 3 lines) before B1 drops it; a word
                # wider than the column keeps the label out (critic F2: 'ield sales compensation 58%' cut at the edges)
                wl = C.wrap(' '.join(lines), s, r[2] - 4.0)
                if len(wl) <= 3 and max(C.text_width(l, s) for l in wl) <= r[2] - 2.0:
                    lines = wl
                else:
                    continue
            # a label the user gave for this segment (not one make_record generated: auto=True) is drawn when its width
            # fits, however short the segment (81: '36' on a 4.5 pt sliver, as the gallery author kept it); a generated
            # label obeys B1: inside, else leader line, else suppressed (F4)
            bs_ = C.block_size(lines, s)
            # (round 3) ... down to a segment 0.3 x the text height (81: 4.5 pt for 11 pt text); a sliver thinner than that
            # would print the label across its neighbours (22, 102: S6)
            given = not rec.get('auto') and bs_[0] <= r[2] * 1.12 and r[3] >= GIVEN_MIN_H * bs_[1]
            if not given and not _fits(r, lines, s, keep_labels) and not leader_pen:
                continue
            if leader_pen and not _fits(r, lines, s, keep_labels) and (r[3] < 0.9 * C.block_size(lines, s)[1] or not UL.get('gallery')):
                x, y, w, h = r
                tx = x + w + 8.0
                TL(job, lines, tx, y + h / 2, s.but(color='000000' if s.color == 'FFFFFF' else s.color),
                             align='l', valign='middle', key=g['id'])
                C.line(job, [(x + w, y + h / 2), (tx - 1.5, y + h / 2)], leader_pen, 'leader')
            else:
                TL(job, lines, r[0] + r[2] / 2, r[1] + r[3] / 2, s, align='c', valign='middle', key=g['id'])

    # ---- totals above, bottom labels below
    def stack_of(rec, k_default=None):
        t = rec.get('target') or (rec.get('anchor') or {}).get('near_stack') or (rec.get('anchor') or {}).get('stack')
        return sidx.get(t, k_default)

    top_used = {}
    tot_boxes = []
    for k_rec, rec in enumerate(C.labels_for(ch, 'stack_top')):
        k = stack_of(rec, k_rec if k_rec < len(SR) else None)
        if k is None:
            continue
        s = _sty(rec, st)
        rs = SR[k]
        tr = (Lo.xs[k], _top_of(rs), Lo.bw, 0)
        dy = 0.0
        if ch.get('_auto_labels'):
            # new data: totals of narrow neighbouring columns would print into each other ('$178.2M$182.1M'): a total
            # whose box touches an earlier one goes up one line at a time (the gallery's two-row totals, 69, 284)
            wt = max(C.text_width(l, s) for l in rec['lines'])
            cxk = Lo.xs[k] + Lo.bw / 2
            if cxk - wt / 2 < px + 2.0:
                # a total never crosses the value axis line (critic F2: '$349.2M' on the axis): it slides right
                cxk = px + 2.0 + wt / 2
                tr = (cxk - Lo.bw / 2, _top_of(rs), Lo.bw, 0)
            gap0 = C.GM.total_origin_gap(C._face(s), s.size, len(rec['lines']) - 1)
            for _ in range(4):
                bot = _top_of(rs) - gap0 + C.metrics(s)[1] + C.metrics(s)[2] - dy
                top = bot - len(rec['lines']) * C.line_pitch(s)
                hit = [b for b in tot_boxes if b[0] < cxk + wt / 2 + 3 and cxk - wt / 2 - 3 < b[2] and b[1] < bot and top < b[3]]
                if not hit:
                    break
                dy += C.line_pitch(s)
            tot_boxes.append((cxk - wt / 2, top, cxk + wt / 2, bot))
        total_label(job, tr, rec['lines'], s, dy=dy)
        top_used[k] = _top_of(rs) - dy - C.GM.total_origin_gap(C._face(s), s.size, len(rec['lines']) - 1) - (len(rec['lines']) - 1) * C.line_pitch(s)
    bot_boxes = []
    for k_rec, rec in enumerate(C.labels_for(ch, 'stack_bottom')):
        k = stack_of(rec, k_rec if k_rec < len(SR) else None)
        if k is None:
            continue
        s = _sty(rec, st)
        b = _bot_of(SR[k])
        cxk, dyb = Lo.xs[k] + Lo.bw / 2, 0.0
        if ch.get('_auto_labels'):
            cxk = max(cxk, px + 2.0 + max(C.text_width(l, s) for l in rec['lines']) / 2)     # never across the axis line
            # new data: negative totals of neighbouring columns would touch ('-$12.5M-$12.5M'): one that touches an
            # earlier one goes down one line at a time
            wt = max(C.text_width(l, s) for l in rec['lines'])
            for _ in range(4):
                top = b + 2.4 + dyb
                bot = top + len(rec['lines']) * C.line_pitch(s)
                if not [q for q in bot_boxes if q[0] < cxk + wt / 2 + 3 and cxk - wt / 2 - 3 < q[2] and q[1] < bot and top < q[3]]:
                    break
                dyb += C.line_pitch(s)
            bot_boxes.append((cxk - wt / 2, b + 2.4 + dyb, cxk + wt / 2, b + 2.4 + dyb + len(rec['lines']) * C.line_pitch(s)))
        TL(job, rec['lines'], cxk, b + 2.4 + dyb, s, align='c', valign='top', key='bottom')

    # ---- categories (target, else data order), first layout top CAT_TOP_GAP below the plot bottom
    pb = py + ph
    # footnotes ('¹YouTube includes YouTubeTV'): a category line that starts with a superscript digit or '*' is a note,
    # not part of a column name (211: merged into the last name upstream). They are taken out of the names and set as
    # a left-aligned block under the category row, at the last column's left edge (FOOT_DX, FOOT_GAP measured on 211)
    foots = []
    cats = []
    for r in C.labels_for(ch, 'category'):
        ls = [l for l in r.get('lines') or []]
        fl = [l for l in ls if _is_foot(l)]
        if fl:
            foots.append((fl, r))
            ls = [l for l in ls if not _is_foot(l)]
            if not ls:
                continue
            r = dict(r, lines=ls)
        cats.append(r)
    targeted = [r for r in cats if r.get('target') in sidx]
    untargeted = [r for r in cats if r.get('target') not in sidx]
    free_k = [k for k in range(len(stacks)) if k not in {sidx[r['target']] for r in targeted}]
    cat_bottom = pb
    row_y = pb + C.CAT_TOP_GAP
    extra = []
    for r in targeted + untargeted:
        if r in targeted:
            k = sidx[r['target']]
        elif free_k:
            k = free_k.pop(0)
        else:
            extra.append(r)                      # more category strings than stacks: a second row (105, 234)
            continue
        s = _sty(r, st)
        ang = float((r.get('style') or {}).get('angle_deg') or 0.0)
        if abs(ang) > 0.5:
            cat_bottom = max(cat_bottom, _rotated_category(job, r['lines'], Lo.xs[k] + Lo.bw / 2, pb, s, ang))
            continue
        TL(job, r['lines'], Lo.xs[k] + Lo.bw / 2, row_y, s, align='c', valign='top', key='cat')
        cat_bottom = max(cat_bottom, row_y + len(r['lines']) * C.line_pitch(s))
    while extra:
        row_y = cat_bottom
        chunk, extra = extra[:len(stacks)], extra[len(stacks):]
        for k, r in enumerate(chunk):
            s = _sty(r, st)
            TL(job, r['lines'], Lo.xs[k] + Lo.bw / 2, row_y, s, align='c', valign='top', key='cat')
            cat_bottom = max(cat_bottom, row_y + len(r['lines']) * C.line_pitch(s))

    if foots:
        fst = next((_sty(r, st) for fl, r in foots if len(r.get('lines') or []) == len(fl)), None)   # a note's own style
        yy = cat_bottom + FOOT_GAP
        xk = Lo.xs[-1] + FOOT_DX
        for fl, r in foots:
            s = fst or _sty(r, st).but(size=max(8.0, _sty(r, st).size - 2.0))
            for l in fl:
                TL(job, [l], xk, yy, s, align='l', valign='top', key='foot')
                yy += C.line_pitch(s)
        cat_bottom = yy

    # ---- data rows below the categories
    drows = {}
    cells = list(C.labels_for(ch, 'data_row_cell'))
    caps0 = C.labels_for(ch, 'data_row_caption')
    n_rows = sum(len(c['lines']) for c in caps0)
    if n_rows > 1:   # extract tags later data rows as cagr_cell: numbers on a stack, not 'CAGR'
        hdr_cagr = any(' '.join(r['lines']).strip().upper() == 'CAGR' for r in C.labels_for(ch, 'cagr_cell'))
        conv = [r for r in C.labels_for(ch, 'cagr_cell') if (r.get('anchor') or {}).get('stack') in sidx
                and not (r.get('anchor') or {}).get('arrow')
                and 'CAGR' not in ' '.join(r['lines']).upper()
                and re.fullmatch(r'[-+]?[$€£]?\d[\d,.]*[MBK]' if hdr_cagr else r'[-+]?[$€£]?\d[\d,.]*[MBK%]?', ' '.join(r['lines']).strip())]
        for r in conv:
            r['_drow'] = True
        cells += conv
    seen = {}
    for r in cells:
        a = r.get('anchor') or {}
        sk = r.get('target') or a.get('stack')
        if sk in sidx and n_rows > 1:
            row = seen.get(sk, 0); seen[sk] = row + 1
        else:
            row = a.get('row', 0) or 0
        drows.setdefault(row, []).append(r)
    caps = C.labels_for(ch, 'data_row_caption')
    row_keys = sorted(set(drows) | {(c.get('anchor') or {}).get('row', 0) or 0 for c in caps})
    at0 = C.labels_for(ch, 'axis_title')
    hdr = bool(row_keys) and n_rows > 1 and len(caps) == 1 and len(at0) == 1 and len(at0[0]['lines']) == 1         and bool((at0[0].get('style') or {}).get('bold'))       # one bold title + one multi-line caption: a header row (267)
    shift = 1 if hdr else 0
    RP = C.line_pitch(st) * 1.05
    first_top = max(pb + DATA_ROW_GAP, cat_bottom + 2.0) - (DATA_ROW_GAP - 14.0 if hdr else 0.0)
    if hdr:
        TL(job, at0[0]['lines'], 0.0, first_top, _sty(at0[0], st), align='l', valign='top', key='dcap')
    for ri, row in enumerate(row_keys):
        ytop = first_top + (ri + shift) * RP
        free = list(range(len(stacks)))
        for r in drows.get(row, []):
            a = r.get('anchor') or {}
            k = sidx.get(r.get('target') or a.get('stack'))
            if k is None:
                k = free.pop(0) if free else None
            elif k in free:
                free.remove(k)
            if k is None:
                continue
            TL(job, r['lines'], Lo.xs[k] + Lo.bw / 2, ytop, _sty(r, st), align='c', valign='top', key='drow')
        for c in caps:
            if len(c['lines']) > 1 and ri == 0:
                for j, l in enumerate(c['lines']):
                    TL(job, [l], 0.0, first_top + (j + shift) * RP, _sty(c, st), align='l', valign='top', key='dcap')
            elif len(c['lines']) == 1 and ((c.get('anchor') or {}).get('row', 0) or 0) == row:
                TL(job, c['lines'], 0.0, ytop, _sty(c, st), align='l', valign='top', key='dcap')
    nrow = max(len(row_keys), n_rows)
    Lo.row_mids = [first_top + (i + shift) * RP + C.metrics(st)[1] - C.VK.get(C._face(st), 0.35) * st.size + 0.0 for i in range(nrow)]
    below_y = max(cat_bottom, first_top + (nrow + shift) * RP) if row_keys else cat_bottom

    # ---- axis titles / chart titles (top-left; extra ones under the plot at the left)
    at = C.labels_for(ch, 'axis_title')
    for i, r in enumerate(at):
        s = _sty(r, st)
        if hdr:
            continue
        if i == 0:
            n_l = len(r['lines'])
            base_t = py - AXIS_TITLE_BASE - (n_l - 1) * C.line_pitch(s)
            if pens.get('bracket_arrow') and len(SR) >= 2:
                # a bracket arrow over the columns: the title sits above its bar (246: the gallery author lifted
                # 'Number of IPOs' over the -39% bracket; critic r3 F1: the bar cut the title)
                tu = lambda k: top_used.get(k, _top_of(SR[k]) - 6.0)
                yh_ = min([tu(0) - 3.3, tu(len(SR) - 1) - 2.4] + [tu(k) - 3.3 for k in range(len(SR))]) - 17.1
                base_t = min(base_t, yh_ - 3.0 - C.metrics(s)[2] - (n_l - 1) * C.line_pitch(s))
            TL(job, r['lines'], 0.0, base_t, s, align='l', valign='baseline', key='atitle')
        else:
            TL(job, r['lines'], 2.0, below_y + 4.0, s, align='l', valign='top', key='atitle')
            below_y += len(r['lines']) * C.line_pitch(s) + 2

    # ---- legend
    lg = C.labels_for(ch, 'legend')
    last_rs = SR[-1]
    # a series_end_label that starts in lower case is the wrapped second line of a legend name ('Other' / 'technologies',
    # 231): it joins the legend item (the first one when there is no better match) instead of floating on its own
    for r in C.labels_for(ch, 'series_end_label'):
        txt = ' '.join(r.get('lines') or []).strip()
        if lg and txt and txt[0].islower() and not r.get('_used'):
            names = {_norm(x.get('name')) for x in ch.get('series') or []}
            tgt = next((x for x in lg if _norm(' '.join(x['lines']) + ' ' + txt) in names), lg[0])
            tgt['lines'] = list(tgt['lines']) + list(r['lines'])
            r['_used'] = True
    lg = _split_legend(ch, lg)
    if lg:
        if Lo.inline:
            # beside the last stack, vertically centred on the segment of the same colour
            used = []
            for r in lg:
                col = ((r.get('anchor') or {}).get('swatch_color') or '').upper()
                cand = [rr for g, rr in last_rs if (g.get('color') or '').upper() == col]
                if not cand:
                    cand = [rr for rs in SR for g, rr in rs if (g.get('color') or '').upper() == col][-1:]
                s = _sty(r, st)
                cy = (cand[0][1] + cand[0][3] / 2) if cand else py + ph / 2
                if (ch.get('options') or {}).get('legend_inline', {}).get('swatches') and col:
                    cy -= INLINE_SWATCH_DY       # a swatch row sits a little above its segment's centre (81)
                    sc = cy + (C.VK.get(C._face(s), 0.35) - C.LEG_BASE_K) * s.size
                    C.rect(job, (px + pw + INLINE_GAP - C.LEG_SWATCH - C.LEG_TEXT_GAP, sc - C.LEG_SWATCH / 2, C.LEG_SWATCH, C.LEG_SWATCH),
                           col, 'legend', kind='fill')
                # the first line is centred on the segment; a wrapped continuation hangs below it (231)
                TL(job, r['lines'], px + pw + INLINE_GAP, cy + (len(r['lines']) - 1) * C.line_pitch(s) / 2, s,
                   align='l', valign='middle', key='legend')
                used.append(cy)
        elif Lo.legpos == 'inside' and _inside_legend(job, lg, st, Lo, SR, px, py, pw, ph, ch):
            pass
        elif Lo.legpos in ('bottom', 'top'):
            s0 = _sty(lg[0], st)
            items = [dict(name=' '.join(r['lines']), color=(r.get('anchor') or {}).get('swatch_color') or 'CAC8C8') for r in lg]
            wtot = sum(C.LEG_SWATCH + C.LEG_TEXT_GAP + C.text_width(i['name'], s0) + ROW_LEG_SPACE for i in items) - ROW_LEG_SPACE
            yl = ((below_y if row_keys else cat_bottom) + ROW_LEG_TOP - (4.0 if row_keys else 0.0)) if Lo.legpos == 'bottom' else max(2.0, py - 30.0)
            if Lo.legpos == 'bottom' and not _pens(ch).get('bracket_arrow'):
                # the reference tool's bottom legend stands at the foot of the chart box (swatch top 21.9 pt above the box bottom on 9 of 12
                # gallery charts, 384.2 pt high); it rises only when the rows above need the room (round-3 pass 2)
                yl = max(yl, job.h_pt - 21.9 * job.h_pt / 384.2 - (C.metrics(s0)[1] - 0.35 * s0.size - C.LEG_SWATCH / 2))
            row_legend(job, px + pw / 2 - wtot / 2, yl, items, s0)
        else:
            # right column, bottom-aligned with the plot (40: legend block ends near the plot bottom)
            s0 = _sty(lg[0], st)
            lines_tot = sum(len(r['lines']) for r in lg)
            yy = py + ph - lines_tot * C.line_pitch(s0) - 6.0
            xl = px + pw + INLINE_GAP                  # 40: legend text layout x = plot right + 23.9
            Lo.legend_rows = []
            for r in lg:
                s = _sty(r, st)
                col = (r.get('anchor') or {}).get('swatch_color') or 'CAC8C8'
                C.rect(job, (xl - C.LEG_SWATCH - C.LEG_TEXT_GAP, yy + 1.5, C.LEG_SWATCH, C.LEG_SWATCH), col, 'legend', kind='fill')
                TL(job, r['lines'], xl, yy, s, align='l', valign='top', key='legend')
                Lo.legend_rows.append(yy + 1.5 + C.LEG_SWATCH / 2)
                Lo.legend_right = max(getattr(Lo, 'legend_right', 0.0), xl + max(C.text_width(l, s) for l in r['lines']))
                yy += len(r['lines']) * C.line_pitch(s) + 2.0

    # ---- side / CAGR columns (right): header rows above the plot top, cells beside the last stack's segments
    title_top = None
    if at:
        s_at = _sty(at[0], st)
        title_top = py - AXIS_TITLE_BASE - (len(at[0]['lines']) - 1) * C.line_pitch(s_at) - C.metrics(s_at)[1]

    # ---- markers (marker series: dashed mark per stack at the marker value, label above it)
    mpen = _pen((pens.get('dashed_mark') or [None])[0])
    for r in C.labels_for(ch, 'marker'):
        k = stack_of(r)
        v = _num(' '.join(r['lines']))
        if k is None or v is None:
            continue
        yy = Lo.scale(v) if not Lo.breakout else py + ph / 2
        x = Lo.xs[k]
        if mpen:
            C.line(job, [(x - MARKER_EXT * Lo.bw, yy), (x + Lo.bw * (1 + MARKER_EXT), yy)], mpen, 'marker')
        s = _sty(r, st)
        TL(job, r['lines'], x + Lo.bw / 2, yy - MARKER_LABEL_K * s.size, s, align='c', valign='top', key='marker')

    # ---- connectors (stacked_column) / breakout lines (stacked_column_breakout)
    if ch['chart_type'] == 'stacked_column_breakout':
        _breakout_lines(job, ch, Lo, SR, pens)
    elif pens.get('connector'):
        _connectors(job, ch, Lo, SR, pens)

    # ---- goal / reference line (its annotation lines are the label at the right end)
    ref_done = False
    for p in pens.get('ref_line') or []:
        ann = [r for r in C.labels_for(ch, 'annotation') if not (r.get('anchor') or {}).get('bracket')]   # not the bracket's rate
        v = (ch.get('options') or {}).get('ref_line', {}).get('value')        # user option: the goal value
        for r in ann:
            v = v if v is not None else _num(' '.join(r['lines']).replace('Goal', ''))
        yy = Lo.scale(v) if v is not None else py
        # the dashed line stops short of every value label it would cross: totals (gallery 200) and, on new data, the
        # segment labels inside the columns (critic F5: '99%' printed on the dashes)
        keep_keys = ('total',) if not ch.get('_auto_labels') else None
        spans = sorted((b[0] - 3.0, b[0] + b[2] + 3.0) for kk, b in _boxes(job)
                       if (kk in keep_keys if keep_keys else kk not in ('ref', 'axis', 'cat', 'legend', 'atitle', 'dcap', 'drow'))
                       and b[1] - 1.0 <= yy <= b[1] + b[3] + 1.0)
        xa = px
        for a0, a1 in spans + [(px + pw, px + pw)]:      # the dashed line stops short of a total label it would cross
            if a0 > xa + 2.0:
                C.line(job, [(xa, yy), (min(a0, px + pw), yy)], _pen(p), 'ref')
            xa = max(xa, a1)
        lines = [l for r in ann for l in r['lines']]
        s = _sty(ann[0], st) if ann else st
        TL(job, lines, px + pw + REF_LABEL_DX, yy - REF_LABEL_TOP_K * s.size, s, align='l', valign='top', key='ref')
        ref_done = True

    # ---- CAGR / difference arrows: vertices sit ARROW_CLEAR above the stack's total label (267: first -> peak -> last)
    bracket_y = {}
    Lo.arrows = []
    def lab_top(k):
        return top_used.get(k, _top_of(SR[k]) - 6.0)

    def head(tip, frm, pen, size=9.0, half=4.0):
        dx, dy = tip[0] - frm[0], tip[1] - frm[1]
        L = math.hypot(dx, dy) or 1.0
        ux, uy = dx / L, dy / L
        bx, by = tip[0] - ux * size, tip[1] - uy * size
        C.path(job, [dict(pts=[list(tip), [bx - uy * half, by + ux * half], [bx + uy * half, by - ux * half]], closed=True)],
               pen['color'], None, 'arrowhead', kind='fill')

    nstk = len(SR)
    for p in pens.get('arrow_shaft') or []:
        ap = _pen(p)
        peak = min(range(nstk), key=lambda k: _top_of(SR[k]))
        pairs = [(0, peak), (peak, nstk - 1)] if (p.get('count', 1) >= 2 and 0 < peak < nstk - 1) else [(0, nstk - 1)]
        clear = ARROW_CLEAR if len(pairs) == 2 else 10.0
        for k0, k1 in pairs:
            q0 = (Lo.xs[k0] + Lo.bw / 2, lab_top(k0) - clear)
            q1 = (Lo.xs[k1] + Lo.bw / 2, lab_top(k1) - clear)
            C.line(job, [q0, q1], ap, 'arrow')
            head(q1, q0, ap)
            Lo.arrows.append((q0, q1))
    for p in pens.get('bracket_arrow') or []:
        ap = _pen(p)
        k0, k1 = 0, nstk - 1
        # the reference tool bracket (122, measured on the render): the open leg ends 3.3 pt above the total's layout top, the arrow
        # tip 2.4 pt above it (ink gaps 7.2 / 6.3 pt), the bar 17.1 pt above the higher end; head 5.85 pt long, 3.15 half
        y0_, y1_ = lab_top(k0) - 3.3, lab_top(k1) - 2.4
        # the bar clears every label of the span (new data: a taller middle column; the gallery's 122 is unchanged)
        yh = min([y0_, y1_] + [lab_top(k) - 3.3 for k in range(nstk)]) - 17.1
        x0_, x1_ = Lo.xs[k0] + Lo.bw / 2, Lo.xs[k1] + Lo.bw / 2
        # the bar never runs through a title or caption above the plot (critic r3 F1: 246 'Number of IPOs' cut by the
        # bracket): it drops just under that text when the labels of the span leave room, else rises above it
        for kk, b in _boxes(job):
            if kk in ('atitle', 'side', 'cagr') and b[0] < x1_ + 2.0 and b[0] + b[2] > x0_ - 2.0 \
                    and b[1] - 2.0 < yh < b[1] + b[3] + 2.0:
                below = b[1] + b[3] + 3.0
                yh = below if below <= min(y0_, y1_) - 6.0 else b[1] - 3.0
        C.line(job, [(x0_, y0_), (x0_, yh), (x1_, yh), (x1_, y1_ - 5.85)], ap, 'arrow')
        head((x1_, y1_), (x1_, y1_ - 5.85), ap, size=5.85, half=3.15)
        bracket_y = dict(y=yh, x=(x0_ + x1_) / 2)

    _side_columns(job, ch, st, Lo, SR, sidx, title_top)

    # ---- annotations, series start/end labels, free strings
    _annotations(job, ch, st, Lo, SR, sidx, top_used, skip_annotation=ref_done, bracket=bracket_y)


def _side_columns(job, ch, st, Lo, SR, sidx, title_top=None):
    px, py, pw, ph = Lo.plot
    last = ch['stacks'][-1]['id']
    W = job.w_pt
    cells = []
    for role in ('cagr_cell', 'side_column_header', 'side_column_cell'):
        for r in C.labels_for(ch, role):
            if not r.get('_drow'):
                cells.append((role, r))
    if not cells:
        return
    last_rs = sorted([gr for gr in SR[-1] if gr[1][3] >= 1.0], key=lambda gr: gr[1][1])   # top -> bottom
    seg_centres = [rr[1] + rr[3] / 2 for g, rr in last_rs]
    header, body, arrows = [], [], []
    groups = {}
    pn = _pens(ch)
    has_arrow = bool(pn.get('arrow_shaft') or pn.get('bracket_arrow'))
    for role, r in cells:
        a = r.get('anchor') or {}
        txt = ' '.join(r['lines'])
        if role == 'cagr_cell' and (a.get('stack') not in (None, last) or (has_arrow and re.match(r'CAGR\s*[-+]?\d', txt.strip(), re.I))):
            if a.get('stack') in sidx and not has_arrow and not a.get('arrow'):
                groups.setdefault(a['stack'], []).append(r)        # a CAGR column right of an earlier stack (272)
            else:
                arrows.append(r)
            continue
        if role == 'side_column_header' or (not re.search(r'\d%|^[-+]?\d', txt.strip()) or re.match(r'^\d{4}\s*[-–]\s*\d{4}$', txt.strip())
                                             or txt.strip().upper().startswith('CAGR')):
            header.append(r)
        else:
            body.append(r)
    body.sort(key=lambda r: (r.get('anchor') or {}).get('row', 0) or 0)
    widest = max(C.text_width(l, _sty(r, st)) for r in header + body for l in r['lines']) if header + body else 0
    cx = W - SIDE_RIGHT - widest / 2                       # cells and headers centred on the column (248 265 231)
    top_cell = None
    if len(body) == len(seg_centres) + 1:
        # one more cell than segments: the first cell is the change of the stack total, on the total label row (144)
        tops = C.labels_for(ch, 'stack_top', last)
        s_t = _sty(tops[0], st) if tops else st
        gap = C.GM.total_origin_gap(C._face(s_t), s_t.size, 0) + TOTAL_GAP_FIX.get(C._face(s_t), 0.0)
        seg_centres = [_top_of(SR[-1]) - gap + C.metrics(s_t)[1] - C.VK.get(C._face(s_t), 0.35) * s_t.size] + seg_centres
    rm = list(getattr(Lo, 'row_mids', []) or [])
    if rm and len(body) > len(seg_centres) + 1 and len(body) - len(seg_centres) <= len(rm):
        seg_centres = seg_centres + rm[:len(body) - len(seg_centres)]       # cells beyond the segments sit on the data rows (265)
    # cells that are rows of the legend (anchor.row 0..n-1, n = legend entries: 102, as stacked_column_100 43) sit
    # level with the legend rows; the next rows continue one legend pitch apart below them (critic r3 F1/F2)
    lrows = list(getattr(Lo, 'legend_rows', []) or [])
    rows_of = [(r.get('anchor') or {}).get('row') for r in body]
    if lrows and len(body) >= len(lrows) and rows_of[:len(lrows)] == list(range(len(lrows))):
        pitch_l = (lrows[-1] - lrows[0]) / max(1, len(lrows) - 1) if len(lrows) > 1 else C.LEG_PITCH
        seg_centres = lrows + [lrows[-1] + pitch_l * (k + 1) for k in range(len(body) - len(lrows))]
        if getattr(Lo, 'legend_right', None):
            cx = max(cx, Lo.legend_right + 4.0 + widest / 2)
    for i, r in enumerate(body):
        s = _sty(r, st)
        cy = seg_centres[i] if i < len(seg_centres) else py + ph * (i + 0.5) / max(1, len(body))
        TL(job, r['lines'], cx, cy, s, align='c', valign='middle', key='side')
        t = cy + C.VK.get(C._face(s), 0.35) * s.size - C.metrics(s)[1]
        top_cell = t if top_cell is None else min(top_cell, t)
    sch = [r for r in header if r in C.labels_for(ch, 'side_column_header')]
    cag = [r for r in header if r not in sch]
    # CAGR header: first line on the chart title row (231 251), else stacked above the plot top
    n_lines = sum(len(r['lines']) for r in cag)
    if cag:
        s0 = _sty(cag[0], st)
        yt = title_top if title_top is not None else py - 6.0 - n_lines * C.line_pitch(s0)
        ex = list(ch.get('_hdr_extra', {}).get(last, []))
        if ex:
            yt -= sum(len(r['lines']) for r in ex) * C.line_pitch(s0)
        if top_cell is not None:
            # the header stays above the first body cell (the change of the stack total): never pushed below it (226)
            yt = min(yt, top_cell - sum(len(r['lines']) * C.line_pitch(_sty(r, st)) for r in ex + cag))
        for r in ex + cag:
            s = _sty(r, st)
            TL(job, r['lines'], cx, yt, s, align='c', valign='top', key='side')
            yt += len(r['lines']) * C.line_pitch(s)
    # side column header: directly above the top cell (144: one line pitch)
    if sch:
        yb = (top_cell if top_cell is not None else py)
        for r in reversed(sch):
            s = _sty(r, st)
            yb -= len(r['lines']) * C.line_pitch(s)
            TL(job, r['lines'], cx, yb, s, align='c', valign='top', key='side')
    for sk, rs_ in groups.items():
        _stack_column(job, ch, st, Lo, SR, sidx, sk, rs_, title_top)
    for r in arrows:
        a = r.get('anchor') or {}
        k = sidx.get(a.get('stack'), len(SR) // 2)
        s = _sty(r, st)
        xc = Lo.xs[k] + Lo.bw / 2
        geo = [g for g in getattr(Lo, 'arrows', []) if min(g[0][0], g[1][0]) - 1 <= xc <= max(g[0][0], g[1][0]) + 1]
        if geo:
            (x0, y0), (x1, y1) = geo[0]
            dx, dy = x1 - x0, y1 - y0
            L = math.hypot(dx, dy) or 1.0
            t = (xc - x0) / (dx or 1.0)
            if t > 0.9 or t < 0.1:
                t = 0.42                                       # a label anchored at an arrow end sits along the shaft
            px_, py_ = x0 + dx * t, y0 + dy * t
            nx, ny = dy / L, -dx / L                           # normal pointing up (right of a descending, left of a rising arrow)
            w_, h_ = max(C.text_width(l, s) for l in r['lines']), len(r['lines']) * C.line_pitch(s)
            d = abs(nx) * w_ / 2 + abs(ny) * h_ / 2 + 3.0
            TL(job, r['lines'], px_ + nx * d, py_ + ny * d, s, align='c', valign='middle', key='cagr')
            continue
        ytop = min(_top_of(rs) for rs in SR) - 26.0
        TL(job, r['lines'], xc, ytop, s, align='c', valign='bottom', key='cagr')


def _stack_column(job, ch, st, Lo, SR, sidx, sk, rs_, title_top):
    """cells of one stack that sit in a column right of that stack (between it and the next stack): header cells above the
    plot, one body cell per segment from the top (fewer cells than segments: aligned to the bottom segments)."""
    px, py, pw, ph = Lo.plot
    k = sidx[sk]
    xc = (Lo.xs[k] + Lo.bw + Lo.xs[k + 1]) / 2 if k + 1 < len(SR) else Lo.xs[k] + Lo.bw + 30.0
    segs = sorted([gr for gr in SR[k] if gr[1][3] >= 1.0], key=lambda gr: gr[1][1])
    centres = [rr[1] + rr[3] / 2 for g, rr in segs]
    hdr, body = [], []
    for r in rs_:
        t = ' '.join(r['lines']).strip()
        (body if re.search(r'\d', t) and not t.upper().startswith('CAGR') else hdr).append(r)
    body.sort(key=lambda r: (r.get('anchor') or {}).get('row', 0) or 0)
    items = []
    for r in body:
        if len(r['lines']) > 1 and len(r['lines']) <= max(1, len(centres) - len(items)):
            items += [(r, [l]) for l in r['lines']]            # one extracted label holds several cells: one line per segment
        else:
            items.append((r, r['lines']))
    off = max(0, len(centres) - len(items))
    for i, (r, ls) in enumerate(items):
        j = i + off
        cy = centres[j] if j < len(centres) else (centres[-1] if centres else py + ph / 2)
        TL(job, ls, xc, cy, _sty(r, st), align='c', valign='middle', key='side')
    if hdr:
        extra = list(ch.get('_hdr_extra', {}).get(sk, []))
        lines = [(f, f['lines']) for f in extra] + [(r, r['lines']) for r in hdr]
        n_l = sum(len(l) for _, l in lines)
        s0 = _sty(hdr[0], st)
        yt = (title_top if title_top is not None else py - 6.0) - 0.0
        yt = min(yt, py - 6.0 - n_l * C.line_pitch(s0)) if title_top is None else yt
        for r, l in lines:
            TL(job, l, xc, yt, _sty(r, st), align='c', valign='top', key='side')
            yt += len(l) * C.line_pitch(_sty(r, st))


def _segment_boundaries(rs):
    """y of every segment top (positive part), top first."""
    return sorted({rr[1] for g, rr in rs})


def _connectors(job, ch, Lo, SR, pens):
    pen = _pen(pens['connector'][0])
    count = sum(p.get('count', 1) for p in pens['connector'])
    gaps = max(1, len(SR) - 1)
    totals_mode = count <= gaps
    for k in range(len(SR) - 1):
        a, b = SR[k], SR[k + 1]
        xa, xb = Lo.xs[k] + Lo.bw, Lo.xs[k + 1]
        if totals_mode:
            C.line(job, [(xa, _top_of(a)), (xb, _top_of(b))], pen, 'conn')
            continue
        ya, yb = _segment_boundaries(a), _segment_boundaries(b)
        for p, q in zip(ya, yb):
            C.line(job, [(xa, p), (xb, q)], pen, 'conn')


def _norm(s):
    return re.sub(r'[^a-z0-9]', '', (s or '').lower())


def _breakout_lines(job, ch, Lo, SR, pens):
    pc = pens.get('connector') or []
    pd = pens.get('dashed_mark') or []
    top_pen = _pen(pc[0]) if pc else (_pen(pd[0]) if pd else dict(color='000000', width_pt=1.27, dash='dash'))
    bot_pen = _pen(pd[0]) if pd else top_pen
    stacks = ch['stacks']
    cand = []          # (kind 'chain' | 'link', pts, pen)
    for k in range(len(SR) - 1):
        nxt = stacks[k + 1]
        ser_a = [g.get('series') for g in stacks[k]['segments']]
        ser_b = [g.get('series') for g in nxt['segments']]
        if ser_a == ser_b:
            # chained breakout of the same series: connectors between matching segment edges (184 s1 -> s2)
            ya, yb = _segment_boundaries(SR[k]), _segment_boundaries(SR[k + 1])
            for p_, q_ in zip(ya, yb):
                cand.append(('chain', [(Lo.xs[k] + Lo.bw, p_), (Lo.xs[k + 1], q_)], top_pen))
            continue
        cat = _words(' '.join(nxt.get('category') or []))
        best, best_j = None, 0.0
        frm = ((ch.get('options') or {}).get('breakout') or {}).get('from')   # user option: the broken-out segment's name
        frm = (frm if isinstance(frm, list) else [frm])[k:k + 1]
        if frm and frm[0]:
            for g, rr in SR[k]:
                if g.get('series') == frm[0]:
                    best, best_j = (g, rr), 9.0
        for g, rr in SR[k]:
            if best_j >= 9.0:
                break
            for nm in (g.get('series'), ' '.join(g.get('label') or [])):
                w = _words(nm)
                j = len(w & cat) / len(w | cat) if (w and cat) else 0.0
                if j > best_j:
                    best, best_j = (g, rr), j
        if best is None:
            best = min(SR[k], key=lambda gr: gr[1][1])                  # top segment
        g, (x, y, w, h) = best
        tb = SR[k + 1]
        xb = Lo.xs[k + 1]
        cand.append(('link', [(x + w, y), (xb, _top_of(tb))], top_pen))
        cand.append(('link', [(x + w, y + h), (xb, _bot_of(tb))], bot_pen))
    # which connectors are drawn (critic F2, 184 drew one the reference tool does not):
    #  * never a connector that runs along the plot bottom (it would lie on the baseline);
    #  * options.breakout_lines.geometry = {"h": n, "sloped": m} (how many level and sloped connectors the chart shows,
    #    a user setting of the gallery record) caps the level ones: breakout links' level lines go first (right to
    #    left), then chain lines. Without it every remaining connector is drawn (197, 264, 272, 143: one level + one sloped per link).
    pb = Lo.plot[1] + Lo.plot[3]
    flat = lambda pts: abs(pts[0][1] - pts[1][1]) < 0.5
    cand = [c for c in cand if not (flat(c[1]) and abs(c[1][0][1] - pb) < 0.5)]
    geo = ((ch.get('options') or {}).get('breakout_lines') or {}).get('geometry') or {}
    nh = geo.get('h', 0) if isinstance(geo, dict) and geo else None
    if nh is not None:
        flats = [i for i, c in enumerate(cand) if flat(c[1])]
        drop = len(flats) - int(nh)
        order = [i for i in reversed(flats) if cand[i][0] == 'link'] + [i for i in reversed(flats) if cand[i][0] == 'chain']
        gone = set(order[:max(0, drop)])
        cand = [c for i, c in enumerate(cand) if i not in gone]
    for _, pts, pen in cand:
        C.line(job, pts, pen, 'breakout')


STOP = {'and', 'the', 'of', 'a', 'an', 'in', 'for', 'only'}


def _words(s):
    """content words of a name, for matching a broken-out segment with the next stack's category ('Food & Beverage'
    ~ 'Food and Beverage' (170), 'Use Data' ~ 'Data Customers' (197))."""
    return {w for w in re.findall(r'[a-z0-9]+', (s or '').lower()) if w not in STOP and not re.fullmatch(r'\d+', w)}


def _common(a, b):
    """length of the longest common prefix-word overlap (cheap similarity)."""
    n = 0
    for x, y in zip(a, b):
        if x != y:
            break
        n += 1
    return n


def _annotations(job, ch, st, Lo, SR, sidx, top_used, skip_annotation=False, bracket=None):
    px, py, pw, ph = Lo.plot
    stacked_above = {}
    for role in ('annotation', 'free', 'series_start_label', 'series_end_label'):
        for r in C.labels_for(ch, role):
            if r.get('_used'):
                continue
            if role == 'annotation' and skip_annotation and not (r.get('anchor') or {}).get('bracket'):
                continue                         # the ref line drew its caption; a bracket's rate is still drawn here
            a = r.get('anchor') or {}
            k = sidx.get(a.get('near_stack'))
            s = _sty(r, st)
            txt = ' '.join(r['lines'])
            if role == 'series_end_label':
                rs = sorted(SR[-1], key=lambda gr: gr[1][1])          # top -> bottom
                k_end = C.labels_for(ch, 'series_end_label').index(r)
                m = [rr for g, rr in rs if _norm(g.get('series')) == _norm(txt)] or                     [rr for g, rr in rs if _norm(txt) and (_norm(txt) in _norm(g.get('series')) or _norm(g.get('series')) in _norm(txt))]
                rr = m[0] if m else (rs[min(k_end, len(rs) - 1)][1] if rs else (0, py, 0, 0))   # listed top first (200)
                TL(job, r['lines'], px + pw + END_LABEL_DX, rr[1] + rr[3] / 2, s, align='l', valign='middle', key=role)
                continue
            if role == 'series_start_label':
                rs = SR[0]
                cy = (rs[0][1][1] + rs[0][1][3] / 2) if rs else py
                TL(job, r['lines'], 2.0, cy, s, align='l', valign='middle', key=role)
                continue
            if bracket and (a.get('bracket') or re.fullmatch(r'[-+]?\d+%', txt.strip())):
                TL(job, r['lines'], bracket['x'], bracket['y'] - 4.0, s, align='c', valign='bottom', key=role)
                continue
            if k == 0 and role == 'annotation' and not stacked_above.get('title') and len(txt) <= 40 and                     not re.search(r'\d', txt) and not C.labels_for(ch, 'axis_title'):
                stacked_above['title'] = 1                  # chart title (246: left of the first stack; 265: near the box left)
                # with a bracket arrow the title sits above its bar (critic r3 F1: 246 'Number of IPOs' cut by it)
                yb_t = py - 28.0
                if bracket and bracket.get('y') is not None:
                    yb_t = min(yb_t, bracket['y'] - 4.0 - C.metrics(s)[2])
                TL(job, r['lines'], (Lo.xs[0] - 14.0) if bracket else 7.0, yb_t, s, align='l', valign='baseline', key=role)
                continue
            if len(txt) > 40 or k is None:
                # a long caption: top-left above the plot
                TL(job, r['lines'], 0.0, max(2.0, py - 40.0), s, align='l', valign='top', key=role)
                continue
            rs = SR[k]
            if Lo.vmin < 0 and _bot_of(rs) > Lo.scale(0) + 1:
                yb = _bot_of(rs) + 2.4 + stacked_above.get(('b', k), 0)
                TL(job, r['lines'], Lo.xs[k] + Lo.bw / 2, yb, s, align='c', valign='top', key=role)
                stacked_above[('b', k)] = stacked_above.get(('b', k), 0) + len(r['lines']) * C.line_pitch(s)
            else:
                base = top_used.get(k, _top_of(rs)) - 4.0 - stacked_above.get(k, 0)
                TL(job, r['lines'], Lo.xs[k] + Lo.bw / 2, base, s, align='c', valign='bottom', key=role)
                stacked_above[k] = stacked_above.get(k, 0) + len(r['lines']) * C.line_pitch(s)
