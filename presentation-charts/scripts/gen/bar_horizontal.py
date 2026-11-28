"""src/gen/bar_horizontal.py - Generate builder for the horizontal bar family.

TYPES: bar_horizontal, bar_horizontal_stacked, bar_horizontal_stacked_100, bar_horizontal_clustered, floating_bar.

One layout engine for all five types (rows of bars, top to bottom in stack order):

  top band      chart title, axis titles / annotations that belong above, side-column headers, legend (position top)
  left band     category column(s): a name column (right-aligned to the bars) plus table columns (numbers, symbols)
  bars          value scale fitted so every bar plus its end label fits; zero line (axis) where pens has 'axis'
  right band    side columns (values, CAGR) right-aligned to the box, headers centred over them
  bottom band   value axis ticks (value_axis orient x), x axis title, legend row

Row geometry (measured on the 351 gallery sub-charts of these types): bars are 2/3 of the row pitch (gap = half a bar),
clustered bars touch inside a group and groups are separated by half a bar, track bars use a full-bar gap. End labels
start 2.5 pt (+ the GDI+ pad) after the bar end. Category labels end ~4.5 pt before the bars.

Everything is computed from the gen_data record (user data only); nothing reads specs, EMFs or examples.
Data contract and options: skill-src/types/bar_horizontal.md.
"""
import os, sys, re, math, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import common as C                                                       # noqa: E402
import layout as LY                                                      # noqa: E402

FAMILY = 'bar_horizontal'
TYPES = {'bar_horizontal', 'bar_horizontal_stacked', 'bar_horizontal_stacked_100', 'bar_horizontal_clustered',
         'floating_bar'}

# ---------------------------------------------------------------------------------------------- measured constants
END_GAP = 2.5            # layout origin of an end label after the bar end (pen = +pad)            [26 charts, IQR 0]
CAT_GAP = 4.5            # category text right end -> bar start                                    [median of 24 charts]
LEFT_MARGIN = 4.5        # left-most category pen from the box left                                [median]
RIGHT_MARGIN = 9.0       # right-most text end from the box right                                  [median]
TOP_TEXT = 8.0           # first top-band text layout top     [median over 15 charts; spread 2.1 .. 22.6, user-placed]
TOP_GAP = 0.0            # last top-band row layout bottom -> plot frame top [given frames: exactly 0 on 10 of 22 charts (25, 36,
                         # 118, 208, 213, 218, 241, 245, 270, 289), 1.4-2.4 on 7, user-dragged titles on the rest]
SUB_TITLE_GAP = 7.0      # dashboard sub-chart: title block bottom -> plot frame top [193: 6.75, 198: 7.2, 154: 7.2]
TOP_MIN = 2.0            # first top-band text from the box top (lower bound)
DEFAULT_TOP_K = 29.0 / 384.0   # first row slot top / box height when the content above needs less [family median]
SUB_TOP_K = 38.5 / 370.0       # dashboard sub-charts: first row slot top / box height [154, 193, 198]
SUB_BOTTOM_EMPTY = 17.8        # dashboard sub-charts: last row slot bottom -> box bottom [154, 193, 198, 14]
SUB_TITLE_TOP = 11.5     # dashboard sub-chart: chart title top -> box top, incl. the gap measured on 154, 198, 218, 14
TOP_EMPTY = 8.0          # first row slot top when nothing is above
BOTTOM_EMPTY = 23.0      # last row slot bottom -> box bottom when nothing is below                 [median of 14]
LEG_ROW_GAP = 8.1        # last row slot bottom -> legend row swatch top                           [212, 213]
LEG_ROW_MARGIN = 13.1    # legend row swatch bottom -> box bottom                                  [212, 213]
BR_GAP = 2.33            # bracket arrow: end label ink end -> line start / shaft end                  [206, 14 brackets]
BR_OUT = 18.32           # bracket arrow: longer end label ink end -> the bracket's vertical             [206]
BR_LABEL = 3.12          # bracket arrow: bracket -> difference label layout origin                       [206]
DIV_CAT_X = 2.31         # diverging bars: category names' layout origin from the box left           [34, 8 rows]
TOP_LEG_GAP = 2.89       # top legend row: swatch bottom -> plot frame top                           [34]
COL_GAP = 6.0            # gap between table / side columns                          [7: 5.6, 270, 224]
BAR_RATIO = 2.0 / 3.0    # bar thickness / row pitch (gap = half a bar)
T_MAX = 52.3             # thickest gallery bar (193, 198): a chart with few rows keeps its rows this thick, top aligned
X0_CAP = 0.3312          # category area cap, share of the chart width
LAST = {}                # debug: last computed plot area


_RAMP_KEYS = ('lime', 'cyan', 'slate', 'orange', 'coral', 'mint', 'grey')
# series colours: the seven the reference tool base colours, then the same seven ramps at their darker / lighter steps (35 distinct colours)
SERIES_COLORS = [C.RAMPS[k][i] for i in (1, 3, 0, 4, 2) for k in _RAMP_KEYS]


def _series_color(k):
    return SERIES_COLORS[k % len(SERIES_COLORS)]


def _num(s):
    """a printed number. Text with words in front of the digits ('OECD Average Public  66%') is a caption, not a number."""
    t = (s or '').replace('\xa0', ' ').strip().replace('−', '-')
    m = C._NUM.match(t)
    if m and re.search(r'[A-Za-z]{3,}', m.group('pre') or ''):
        return None
    return C.parse_value(t)


def _dense(job, n):
    """rows too tight for a two-line label: long names are not wrapped (the category area widens instead)."""
    return (job.h_pt - 55.0) / max(1, n) < 2.1 * C.line_pitch(job.font())


def _numeric_like(s):
    """a table cell rather than a wrapped word: a number, a percentage, a symbol (arrow, triangle)."""
    t = (s or '').strip()
    if not t:
        return False
    if _num(t) is not None:
        return True
    return len(t) <= 2 and not t.isalpha()


class Row:
    def __init__(self, st, idx):
        self.st, self.idx, self.id = st, idx, st['id']
        self.segs = st.get('segments') or []
        self.cat = []          # table cells left of the bars (strings), last = nearest the bars
        self.cat_style = None
        self.cat_lines = None  # wrapped (multi-line) category label
        self.end = []          # end label lines
        self.end_style = None
        self.left = []         # label before the bar start (floating bars, negative bars)
        self.left_style = None
        self.side = {}         # side column index -> (text, style)
        self.group = 0
        self.gname = None      # (lines, style): the name of the group this row opens
        self.start = 0.0       # bar start value (floating bars)
        self.sign = 1.0


# ---------------------------------------------------------------------------------------------- data model
def _fmt_hu(v, fmt):
    """common.fmt_value with half-away-from-zero rounding (the reference tool / PowerPoint print 55.25 as 55.3 at one decimal)."""
    d = (fmt or {}).get('decimals') if isinstance(fmt, dict) else None
    if d is not None and v is not None:
        from decimal import Decimal, ROUND_HALF_UP
        try:
            v = float(Decimal(repr(float(v))).quantize(Decimal(1).scaleb(-int(d)), rounding=ROUND_HALF_UP))
        except Exception:
            pass
    return C.fmt_value(v, fmt)


def _rows(job):
    ch = job.chart
    st0 = job.font()
    rows = [Row(s, k) for k, s in enumerate(ch.get('stacks') or [])]
    by_id = {r.id: r for r in rows}
    labels = ch.get('labels') or {}
    have = lambda role: role in labels
    ctype = ch.get('chart_type')
    opts = ch.get('options') or {}

    # --- category labels: group records per target row
    cats = {}
    loose = []
    for rec in labels.get('category', []):
        t = rec.get('target')
        if t in by_id:
            cats.setdefault(t, []).append(rec)
        else:
            loose.append(rec)
    for rec in labels.get('free', []):
        ns = (rec.get('anchor') or {}).get('near_stack')
        if ctype == 'bar_horizontal_stacked_100' and labels.get('stack_end') and (rec.get('style') or {}).get('underline'):
            # an underlined text over the first row of a 100% chart with end labels heads the end-label column
            # ('Total Sin' / 'Tax Revenue' over the totals, 124)
            ch['_end_hdr'] = rec
            continue
        if ns in by_id and ns not in cats:
            cats.setdefault(ns, []).append(rec)
        else:
            loose.append(rec)
    # a table cell record that swallowed the negative end label of a deviation bar ('18', '-0.37'): split it off
    for t, recs in list(cats.items()):
        r_ = by_id.get(t)
        if not r_ or not r_.segs:
            continue
        v0 = abs(r_.segs[0].get('value') or 0)
        for k_, rec in enumerate(recs):
            if len(rec['lines']) > 1:
                for j_ in range(1, len(rec['lines'])):
                    v_ = _num(rec['lines'][j_])
                    if v_ is not None and v_ < 0 and abs(abs(v_) - v0) < 0.011 * max(1, abs(v_)):
                        r_.sign = -1.0
                        r_.left = [rec['lines'][j_]]; r_.left_style = C.label_style(rec, st0)
                        recs[k_] = dict(rec, lines=[l for i_, l in enumerate(rec['lines']) if i_ != j_])
                        break
    # rows without a category record take the loose (target-less) text records in order
    if ctype == 'floating_bar':
        # floating bars: a numeric category is the start label of that row; names are target-less records in order
        for t, recs in list(cats.items()):
            keep = []
            for rec in recs:
                if all(_num(l) is not None for l in rec['lines']):
                    by_id[t].left = rec['lines']; by_id[t].left_style = C.label_style(rec, st0)
                else:
                    keep.append(rec)
            if keep:
                cats[t] = keep
            else:
                del cats[t]
    lead = {}
    if loose and len(loose) % len(rows) == 0 and len(loose) >= len(rows) and ctype != 'floating_bar':
        # table: the target-less records come row by row (name, number, ...) -> leading cells of each row
        m = len(loose) // len(rows)
        for k, r in enumerate(rows):
            lead[r.id] = loose[k * m:(k + 1) * m]
        loose = []
    free_rows = [r for r in rows if r.id not in cats and not (ctype == 'bar_horizontal_clustered' and r.st.get('category') is None)]
    gnames = []             # target-less text records left over once every row has a name: group names (259)
    for rec in [x for x in loose if not all(_numeric_like(l) for l in x['lines'])]:
        if not free_rows:
            gnames.append(rec)
            continue
        cats[free_rows.pop(0).id] = [rec]
    for rid, recs in lead.items():
        cats[rid] = recs + cats.get(rid, [])
    for r in rows:
        recs = cats.get(r.id)
        if recs:
            r.cat_style = C.label_style(recs[0], st0)
            lines = [l for rec in recs for l in rec['lines']]
            if len(lines) > 1 and any(_numeric_like(l) for l in lines[1:]) or len(recs) > 1:
                r.cat = lines                      # table columns on one row
            elif len(lines) > 1:
                r.cat_lines = lines                # one wrapped label
            else:
                r.cat = lines
        elif r.st.get('category'):      # no record for this row: the stack's own category (new data, rows the extraction lost)
            r.cat_style = (C.label_style(labels['category'][0], st0) if have('category') else st0)
            cl = [l for l in (r.st.get('category') or []) if l]
            capw = X0_CAP * job.w_pt - CAT_GAP - LEFT_MARGIN
            if len(cl) == 1 and C.text_width(cl[0], st0) > capw and not _dense(job, len(rows)):
                cl = C.wrap(cl[0], st0, capw)          # long names wrap at the category-area cap, never shrink
            if len(cl) > 1:
                r.cat_lines = cl
            else:
                r.cat = cl
    # table rows: the name is the text cell; put numeric cells after it (the reference tool draws name, then the columns)
    _repair_table_cells(rows)
    # --- end labels
    for rec in labels.get('stack_end', []):
        t = rec.get('target')
        if t in by_id:
            by_id[t].end = rec['lines']; by_id[t].end_style = C.label_style(rec, st0)
    if labels.get('stack_end'):
        # a stack the extraction left without an end label record (rows added from the stack's own total)
        sty_e = C.label_style(labels['stack_end'][0], st0)
        for r in rows:
            if not r.end and r.st.get('total') and not r.st.get('_no_total'):
                r.end = list(r.st['total']); r.end_style = sty_e
    if not have('stack_end') and 'value_labels_end' in (ch.get('features') or []):
        fmt = (ch.get('formats') or {}).get('stack_end') or {}
        for r in rows:
            if r.st.get('total'):
                r.end = list(r.st['total'])
            elif r.segs and all(s.get('value') is not None for s in r.segs):
                r.end = [_fmt_hu(sum(s.get('value') or 0 for s in r.segs), fmt)]
            else:
                continue          # no value to add up: no made-up '0' end label (262)
            r.end_style = st0
    # --- annotations near a row: numeric ones are left labels (floating start, negative value) or bracket labels
    ann_rows = []
    for rec in labels.get('annotation', []):
        ns = (rec.get('anchor') or {}).get('near_stack')
        if ns in by_id and all(_num(l) is not None for l in rec['lines']):
            ann_rows.append((by_id[ns], rec))
    # --- signs (deviation charts lose the sign of a value: a negative annotation on the row restores it)
    neg_txt = set((opts.get('negatives') or {}).get('labels') or [])
    for r, rec in ann_rows:
        if ctype == 'floating_bar':
            continue
        txt = rec['lines'][0].strip()
        v = _num(txt)
        if v is not None and v < 0 and r.segs and abs(abs(v) - abs(r.segs[0].get('value') or 0)) < 0.011 * max(1, abs(v)):
            r.sign = -1.0
            r.left = rec['lines']; r.left_style = C.label_style(rec, st0)
            rec['_used'] = True
    # a negative end label on a one-segment bar whose value lost its sign (14: '-10%' on a bar of 10): the bar goes left
    # of zero; its label stays an end label, printed right of the zero line (the reference tool, 14 middle panel)
    if ctype in ('bar_horizontal', 'bar_horizontal_clustered'):
        for r in rows:
            if r.sign > 0 and r.end and len(r.segs) == 1 and not r.left:
                v = _num(r.end[0].strip())
                sv = r.segs[0].get('value') or 0
                if v is not None and v < 0 and sv > 0 and abs(abs(v) - sv) < 0.011 * max(1, abs(v)):
                    r.sign = -1.0
                    r.end_at_zero = True
    # --- floating bars: start = end label value - length
    if ctype == 'floating_bar':
        for r in rows:
            ln = r.segs[0].get('value') if r.segs else 0
            ev = _num(r.end[0]) if r.end else None
            if r.st.get('start') is not None:          # new data: give the start explicitly
                r.start = float(r.st['start'])
                if not have('stack_end') and not r.st.get('total'):
                    r.end = [_fmt_hu(r.start + (ln or 0), (ch.get('formats') or {}).get('stack_end'))]
                    r.end_style = st0
                if not have('annotation') and not r.left and not (r.end and r.end[0] == _fmt_hu(r.start, (ch.get('formats') or {}).get('stack_end'))):
                    # (a zero-length range [28, 28] prints its value once, at the end)
                    r.left = [_fmt_hu(r.start, (ch.get('formats') or {}).get('stack_end'))]
                    r.left_style = st0
            elif ev is not None and ln is not None:
                r.start = ev - ln
        for r, rec in ann_rows:
            if not r.left:
                r.left = rec['lines']; r.left_style = C.label_style(rec, st0); rec['_used'] = True
    # --- groups (clustered: a row without a category continues the previous group; track bars: pairs)
    g = -1
    gap_at = set(((ch.get('options') or {}).get('gap_columns') or {}).get('at') or []) if ch.get('variant') == 'track_bars' else set()
    for ri, r in enumerate(rows):
        if gap_at:
            r.group = g + 1 if (ri == 0 or (ri - 1) in gap_at) else g
            g = r.group
            continue
        if ctype == 'bar_horizontal_clustered' or (ch.get('variant') == 'track_bars'):
            if r.cat or r.cat_lines or g < 0:
                g += 1
        else:
            g += 1
        r.group = g
    # group names: one per group, in order; with one name fewer than groups the first group (a 'total' row) has none
    rows_gn = []
    ng_ = (rows[-1].group + 1) if rows else 0
    if gnames and ng_ > 1 and not (ctype == 'bar_horizontal_clustered'):
        first_of = {}
        for r in rows:
            first_of.setdefault(r.group, r)
        start = 0 if len(gnames) == ng_ else 1 if len(gnames) == ng_ - 1 else None
        if start is not None:
            for k_, rec in enumerate(gnames):
                rows_gn.append((first_of[start + k_].group, rec))
    for r in rows:
        r.gname = None
    for g_, rec in rows_gn:
        for r in rows:
            if r.group == g_:
                r.gname = (rec['lines'], C.label_style(rec, st0))
                break
    # new data, clustered: a group whose bars are all zero prints ONE '0' (on its middle bar), not a column of '0's
    if ch.get('_new') and ctype == 'bar_horizontal_clustered' and not have('stack_end'):
        by_g = {}
        for r in rows:
            by_g.setdefault(r.group, []).append(r)
        for g_, rs in by_g.items():
            if len(rs) > 1 and all(r.segs and all(abs(sg.get('value') or 0) < 1e-12 for sg in r.segs) for r in rs):
                keep = rs[(len(rs) - 1) // 2]
                for r in rs:
                    if r is not keep:
                        r.end = []
    return rows, ann_rows


def _side_columns(job, rows):
    """side columns from labels side_column_cell / cagr_cell / side_column_header + options.side_column.
    Returns [{cells: {row_idx: (text, style)}, header: [(text, style)]}] left to right."""
    ch = job.chart
    st0 = job.font()
    labels = ch.get('labels') or {}
    ocols = ((ch.get('options') or {}).get('side_column') or {}).get('columns') or []
    hdr_recs = labels.get('side_column_header', [])
    ncols = max(1, len(hdr_recs)) if (labels.get('side_column_cell') or labels.get('cagr_cell') or hdr_recs) else 0
    if not ncols:
        return []
    by_id = {r.id: r for r in rows}
    col_of = {}
    for k, oc in enumerate(ocols):
        for c in oc.get('cells') or []:
            col_of.setdefault(c['text'], min(k, ncols - 1))
    cols = [dict(cells={}, header=[]) for _ in range(ncols)]
    for k, rec in enumerate(hdr_recs):
        for l in rec['lines']:
            cols[min(k, ncols - 1)]['header'].append((l, C.label_style(rec, st0)))
    extra_hdr = []
    first = rows[0].id if rows else None
    for role in ('side_column_cell', 'cagr_cell'):
        recs = labels.get(role, [])
        # anchor.row counts the column's visual rows (header lines first): a record on the first stack that has another
        # record of the first stack below it is a header line (212 'Off-The-Field', 86 'CAGR 2012-2016')
        r0 = [(rec.get('anchor') or {}).get('row', 0) for rec in recs if (rec.get('anchor') or {}).get('stack') == first]
        maxr0 = max(r0) if r0 else -1
        for rec in recs:
            anc = rec.get('anchor') or {}
            if len(rec['lines']) == 1 and anc.get('stack') == first and anc.get('row', 0) < maxr0:
                extra_hdr.append((rec['lines'][0], C.label_style(rec, st0)))
                continue
            sty = C.label_style(rec, st0)
            anc = rec.get('anchor') or {}
            lines = rec['lines']
            cellish = [l for l in lines if l in col_of or _numeric_like(l)]
            if len(lines) >= 3 and len(cellish) >= 0.8 * len(lines):
                # one record holding the whole column: line k -> row k
                for k, l in enumerate(lines):
                    if k < len(rows):
                        cols[col_of.get(l, 0)]['cells'][k] = (l, sty)
                continue
            if len(lines) == 1 and anc.get('stack') in by_id:
                ci = col_of.get(lines[0], 0)
                ri = by_id[anc['stack']].idx
                # first free row at or after the anchor (several cells may claim the same anchor)
                while ri in cols[ci]['cells'] and ri < len(rows) - 1:
                    ri += 1
                cols[ci]['cells'][ri] = (lines[0], sty)
                continue
            for l in lines:
                extra_hdr.append((l, sty))
    if extra_hdr:
        cols[-1]['header'] += extra_hdr if cols[-1]['header'] and not hdr_recs else []
        if hdr_recs:
            cols[0]['header'] += extra_hdr
        elif not cols[-1]['header']:
            cols[-1]['header'] = extra_hdr
    # cells without an anchor row: fill by options order
    for k, col in enumerate(cols):
        if not col['cells'] and k < len(ocols):
            for i, c in enumerate(ocols[k].get('cells') or []):
                if i < len(rows):
                    col['cells'][i] = (c['text'], st0)
    return [c for c in cols if c['cells'] or c['header']]


def _legend_items(job):
    ch = job.chart
    st0 = job.font()
    recs = (ch.get('labels') or {}).get('legend')
    items = []
    if ch.get('legend_items'):
        its = ch['legend_items']
        return ([dict(name=' '.join(i['lines']), color=i['color'], lines=i['lines']) for i in its],
                C.label_style(dict(style=its[0]['style']), st0))
    if recs is None:
        if 'legend' not in (ch.get('features') or []):
            return [], st0
        for k, s in enumerate(ch.get('series') or []):
            items.append(dict(name=s['name'], color=s.get('color') or _series_color(k)))
        return items, st0
    seg_cols = []
    for s in ch.get('stacks') or []:
        for sg in s.get('segments') or []:
            c = (sg.get('color') or '').upper()
            if c and c not in seg_cols:
                seg_cols.append(c)
    used = set()
    sty = st0
    pending = []
    for rec in recs:
        sty = C.label_style(rec, st0)
        sw = ((rec.get('anchor') or {}).get('swatch_color') or '').upper()
        for j, l in enumerate(rec['lines']):
            col = None
            if j == 0 and sw:
                col = sw
            elif j > 0 and ch.get('_legend_more') and j - 1 < len(ch['_legend_more']):
                col = ch['_legend_more'][j - 1]
            else:
                col = next((s.get('color') for s in ch.get('series') or [] if s.get('name') == l and s.get('color')), None)
            it = dict(name=l, color=col.upper() if col else None)
            items.append(it)
            if col:
                used.add(col.upper())
    free = _legend_free_colors(ch, seg_cols, used, sum(1 for it in items if not it['color']))
    for it in items:
        if not it['color']:
            it['color'] = free.pop(0) if free else 'CAC8C8'
    return items, sty


def _ramp_index(c):
    """position of a colour's hue in the reference-tool series palette (lime, cyan, slate, orange, coral, mint, grey); an
    unlisted colour goes to the nearest ramp entry."""
    c = (c or '').upper()
    best, bi = None, len(_RAMP_KEYS)
    rgb = lambda h: tuple(int(h[i:i + 2], 16) for i in (0, 2, 4))
    try:
        x = rgb(c)
    except ValueError:
        return bi
    for k_, key in enumerate(_RAMP_KEYS):
        for h in C.RAMPS[key]:
            d = sum((a - b) ** 2 for a, b in zip(x, rgb(h)))
            if best is None or d < best:
                best, bi = d, k_
    return bi


def _legend_free_colors(ch, seg_cols, used, n_need):
    """colours for legend names the data gave no swatch colour for (7: one record 'Europe / Asia / Middle East Africa /
    Americas' with only Europe's swatch). The swatches show the colours the bars use most (a colour on one bar only is
    a variant, not a legend entry: 7 Zurich 2B303D), listed in the reference tool's series palette order, the order the reference tool assigns
    series colours (7: Asia lime, Middle East Africa teal, Americas orange). Taking them in first-bar order put teal on
    Asia while the Asian bars are lime (critic round 3). A warning says when the guess cannot be checked."""
    cnt = {}
    for s in ch.get('stacks') or []:
        for sg in s.get('segments') or []:
            c = (sg.get('color') or '').upper()
            if c:
                cnt[c] = cnt.get(c, 0) + 1
    free = [c for c in seg_cols if c not in used]
    if n_need <= 0 or len(free) <= 1:
        return free
    pick = sorted(free, key=lambda c: (-cnt.get(c, 0), seg_cols.index(c)))[:n_need]
    rest = [c for c in free if c not in pick]
    if len(free) > n_need:
        print('warning: legend colours chosen from the %d most used bar colours (%s); %s left out' % (n_need, ', '.join(pick), ', '.join(rest)))
    return sorted(pick, key=lambda c: (_ramp_index(c), seg_cols.index(c))) + rest


# ---------------------------------------------------------------------------------------------- layout helpers
def _w(s, st):
    return C.text_width(s, st)


def _pad(st):
    return C.metrics(st)[0]


def _pitch(st):
    return C.line_pitch(st)


def _ref_value(labels, ann_rows, ctype):
    """(value, record) of the reference line: the record's own 'value' (new data, bar_horizontal_demo), else the last
    number printed in the first annotation that is not a row label (gallery 25: 'OECD Average Public  66%'). A thousands
    separator belongs to the number ('$1,500m' is 1500, not 500). A stacked chart without one: the zero line."""
    for rec in labels.get('annotation', []):
        if any(rec is r2 for _, r2 in ann_rows):
            continue
        if rec.get('value') is not None:
            return float(rec['value']), rec
        m = [x.rstrip(',').replace(',', '') for x in re.findall(r'-?\d[\d,]*(?:\.\d+)?', ' '.join(rec['lines']))]
        if m:
            return float(m[-1]), rec
    return (0.0, None) if ctype == 'bar_horizontal_stacked' else (None, None)


LEG_ITEM_GAP = 8.5       # row legend: next swatch = previous text end + 8.5 - pad                 [212, 213: 8.50, 8.53]


_LEG_H = [384.2]          # box height of the chart being drawn (the legend scales with the chart picture)


def _leg_sw():
    return 9.585 * _LEG_H[0] / 384.2


def _leg_pitch(st):
    """entry pitch of a column legend: the larger of 13.11 pt (scaled with the box height) and the text line pitch +
    1.13 pt (gallery: Arial 8-10 13.11, Arial 11 13.42, Century Gothic 11 14.24). See column_layout.leg_metrics."""
    return max(13.11 * _LEG_H[0] / 384.2, C.line_pitch(st) + 1.13)


def _legend_col(job, x, y, items, st):
    """a column legend (common.legend with the swatch and pitch scaled like the reference tool's)."""
    sw = _leg_sw()
    for it in items:
        C.rect(job, (x, y, sw, sw), it['color'], 'legend', kind='fill')
        C.text(job, it['name'], x + sw + C.LEG_TEXT_GAP + _pad(st), y + sw / 2 + C.LEG_BASE_K * st.size, st,
               align='l', valign='baseline', key='legend')
        y += _leg_pitch(st)


def _legend_size(items, st):
    sw = _leg_sw()
    w = max([sw + C.LEG_TEXT_GAP + _pad(st) + _w(i['name'], st) for i in items] + [0.0])
    return w, (len(items) - 1) * _leg_pitch(st) + sw


def _legend_row_width(items, st):
    pad = _pad(st)
    return sum(_leg_sw() + C.LEG_TEXT_GAP + pad + _w(i['name'], st) for i in items) + (len(items) - 1) * (LEG_ITEM_GAP - pad)


def _legend_row(job, x, y, items, st):
    """horizontal legend (the reference tool spacing; common.legend's row step is not the measured one)."""
    pad = _pad(st)
    for it in items:
        _legend_col(job, x, y, [it], st)
        x += _leg_sw() + C.LEG_TEXT_GAP + pad + _w(it['name'], st) + LEG_ITEM_GAP - pad


# ---------------------------------------------------------------------------------------------- new-data defaults
def _auto_fmt(vals):
    """decimals so the smallest non-zero value keeps two significant digits; thousands separator from 1,000."""
    nz = [abs(v) for v in vals if v]
    dec = 0
    if nz and not all(abs(v - round(v)) < 1e-9 for v in nz):
        for dec in range(0, 4):
            if all(abs(v - round(v, dec)) <= 0.05 * abs(v) + 1e-12 for v in nz if v >= 1e-9):
                break
    return dict(prefix='', suffix='', decimals=dec, thousands=',' if nz and max(nz) >= 1000 else '', pct=False,
                wrap='', sign='')


def _recover_lost_rows(ch):
    """Rows the extraction lost (233: the four shortest bars, 206: the last cluster's second bar) were filed as legend
    swatches: the data then holds a legend record whose lines are all NUMBERS ('$14B', '$14B', '$13B', '$13B' / '0.7%',
    the lost bars' printed end labels) with the first lost bar's colour as its swatch colour, and the lost rows' names as
    target-less records (a category record without a target, an axis-title record anchored on the last stack). This puts
    the rows back from those printed strings (values = the printed numbers, names = the orphan strings in order), so the
    row grid has every row and the user's plot area holds the right pitch. Data the user gave, no position."""
    labs = ch.get('labels') or {}
    stacks = list(ch.get('stacks') or [])
    if not stacks or not labs.get('legend'):
        return ch
    lost = [r for r in labs['legend'] if r.get('lines') and all(_numeric_like(l) and _num(l) is not None for l in r['lines'])]
    if not lost:
        return ch
    vals = [l for r in lost for l in r['lines']]
    col0 = ((lost[0].get('anchor') or {}).get('swatch_color') or '').upper() or None
    last = stacks[-1]
    ctype = ch.get('chart_type')
    new_labs = {k: list(v) for k, v in labs.items()}
    new_labs['legend'] = [r for r in labs['legend'] if r not in lost]
    proto = dict(last.get('segments')[0]) if last.get('segments') else dict(series=None, color=None)
    add = []
    if ctype == 'bar_horizontal_clustered':
        # clusters start at a stack with a category; a cluster shorter than the others misses its last bars
        starts = [k for k, st in enumerate(stacks) if st.get('category')]
        sizes = [(starts[i + 1] if i + 1 < len(starts) else len(stacks)) - starts[i] for i in range(len(starts))]
        if not sizes or sizes[-1] >= max(sizes):
            return ch
        full = next(i for i, z in enumerate(sizes) if z == max(sizes))
        for j, v in enumerate(vals[:max(sizes) - sizes[-1]]):
            pos = sizes[-1] + j
            ref = stacks[starts[full] + pos]
            seg = dict(ref['segments'][0], id='%s_r%d_0' % (last['id'], j), value=float(_num(v)), label=None, hairline=False)
            if j == 0 and col0:
                seg['color'] = col0
            add.append(dict(ref, id='%s_r%d' % (last['id'], j), category=None, total=[v], segments=[seg], _recovered=True))
    else:
        orphans = []
        for r in labs.get('category') or []:
            if not r.get('target') and r.get('lines') and not any(_numeric_like(l) for l in r['lines']):
                orphans.append(r)
        for r in labs.get('axis_title') or []:
            if (r.get('anchor') or {}).get('near_stack') == last['id'] and r.get('lines') and not any(_numeric_like(l) for l in r['lines']):
                orphans.append(r)
        names = [l for r in orphans for l in r['lines']]
        if len(names) != len(vals):
            return ch
        for j, (nm, v) in enumerate(zip(names, vals)):
            seg = dict(proto, id='%s_r%d_0' % (last['id'], j), value=float(_num(v)), label=None, hairline=False,
                       color=col0 or proto.get('color'))
            add.append(dict(last, id='%s_r%d' % (last['id'], j), category=[nm], total=[v], segments=[seg], _recovered=True))
        ids = {id(r) for r in orphans}
        for role in ('category', 'axis_title'):
            new_labs[role] = [r for r in new_labs.get(role) or [] if id(r) not in ids]
    if not add:
        return ch
    out = dict(ch, stacks=stacks + add, labels=new_labs)
    if col0 and len(new_labs['legend']) == 1 and len(new_labs['legend'][0]['lines']) > 1:
        # the remaining legend record lists every entry; the lost record's swatch was the next entry's colour
        out['_legend_more'] = [col0]
    return out


def _values_from_end_labels(ch, page=None):
    """A one-series bar chart whose bars carry no value (a partial extract, 262's 'Average Broadcast Time' panel): the
    printed end labels ARE the values the user gave ('209 Min.' -> 209). The last stack whose end label is text, not a
    number, is the legend swatch the extraction filed as a bar: it becomes a legend entry under the bars. A bar that still
    has no value is refused with a clear error (round-3 rule: a chart with missing values is never drawn wrong)."""
    stacks = ch.get('stacks') or []
    if ch.get('chart_type') != 'bar_horizontal' or not stacks:
        return ch
    if not all(len(st.get('segments') or []) == 1 and st['segments'][0].get('value') is None for st in stacks):
        return ch
    labs = dict(ch.get('labels') or {})
    ends = {r.get('target'): r for r in labs.get('stack_end') or [] if r.get('target')}
    if not ends:
        raise ValueError('bar_horizontal: no bar has a value and no end label gives one (%d bars); the chart is not drawn'
                         % len(stacks))
    new, leg = [], []
    for k, st in enumerate(stacks):
        r = ends.get(st['id'])
        v = _num(r['lines'][0]) if r and r.get('lines') else None
        if v is not None:
            new.append(dict(st, segments=[dict(st['segments'][0], value=v)]))
        elif k == len(stacks) - 1 and r and r.get('lines') and len(new) == len(stacks) - 1:
            leg.append(dict(r, target=None, anchor={'swatch_color': (st['segments'][0].get('color') or 'CAC8C8').upper()}))
        else:
            raise ValueError('bar_horizontal: bar %s has no value and its end label %r is not a number; the chart is not '
                             'drawn' % (st['id'], (r or {}).get('lines')))
    out = dict(ch, stacks=new)
    if leg:
        labs['stack_end'] = [r for r in labs.get('stack_end') or [] if r is not ends[stacks[-1]['id']]]
        labs['legend'] = list(labs.get('legend') or []) + leg
        out['labels'] = labs
        o = dict(out.get('options') or {})
        o['legend'] = dict(o.get('legend') or {}, position='bottom')
        pa = o.get('plot_area')
        if isinstance(pa, dict) and all(isinstance(pa.get(e), (int, float)) for e in 'TB'):
            # the frame held the swatch's row too. A panel next to it with as many rows shares its rows (262): take its
            # frame top and bottom; else keep the row pitch and end the frame one row higher
            sib = [c_ for c_ in (page or {}).get('charts') or [] if c_ is not ch and len(c_.get('stacks') or []) == len(new)
                   and isinstance(((c_.get('options') or {}).get('plot_area') or {}).get('B'), (int, float))
                   and (c_.get('placement_emu') or [0, 0])[1] == (ch.get('placement_emu') or [0, -1])[1]]
            if sib:
                spa = sib[0]['options']['plot_area']
                o['plot_area'] = dict(pa, T=spa['T'], B=spa['B'])
            else:
                o['plot_area'] = dict(pa, B=pa['T'] + (pa['B'] - pa['T']) * len(new) / float(len(stacks)))
        out['options'] = o
        feats = list(out.get('features') or [])
        if 'legend' not in feats:
            out['features'] = feats + ['legend']
    return out


def _sibling_title_heights(job, st0):
    """heights of the title blocks (axis / chart titles) of the plain-bar panels on the same dashboard page."""
    out = []
    for c in (job.page or {}).get('charts') or []:
        if c.get('chart_type') != 'bar_horizontal':
            continue
        for role in ('axis_title', 'chart_title'):
            for rec in (c.get('labels') or {}).get(role) or []:
                if rec.get('lines'):
                    s_ = C.label_style(rec, st0)
                    out.append(len(rec['lines']) * _pitch(s_))
    return out


def _cell_col(r, j, ncol):
    """table column of cell j of row r: cells align to the right (the last cell in the last column), except a
    name-only row of a table, whose name stays in the name column (see _repair_table_cells)."""
    cc = getattr(r, 'cat_cols_from_right', None)
    if cc and j < len(cc) and ncol - 1 - cc[j] >= 0:
        return ncol - 1 - cc[j]
    return ncol - len(r.cat) + j


def _repair_table_cells(rows):
    """table rows (name + symbol / number cells) that the extraction stored in another cell order or with one colour
    for the whole row (7: most rows ['Manila', '▼', '74%'] in black, the highlighted rows ['▲', '111%', 'Dubai'] all
    red). The reference tool keeps one column order for every row and colours cells, not rows:
      - a row whose cells are the same kinds (text / number-or-symbol) in another order takes the order most rows use;
      - a row coloured unlike most rows gives its colour to its number / symbol cells only, the name keeps the
        common colour (7: the red / green goes on the arrow and the %, never on the city);
      - a symbol seen with a colour on one row has that colour on every row (7: every '▲' red, every '▼' green; the
        black rows lost their run colours in the extraction)."""
    from collections import Counter
    tab = [r for r in rows if r.cat and len(r.cat) > 1 and r.cat_style is not None]
    if len(tab) < 3:
        return
    kind = lambda s: 'n' if _numeric_like(s) else 't'
    pat = lambda r: tuple(kind(x) for x in r.cat)
    major, cnt = Counter(pat(r) for r in tab).most_common(1)[0]
    if cnt * 2 <= len(tab) or 't' not in major or 'n' not in major:
        return
    base = Counter(r.cat_style.color for r in tab if pat(r) == major).most_common(1)[0][0]
    for r in tab:
        p = pat(r)
        if p != major and sorted(p) == sorted(major):
            tc, nc = [x for x in r.cat if kind(x) == 't'], [x for x in r.cat if kind(x) == 'n']
            r.cat = [(tc if k == 't' else nc).pop(0) for k in major]
        if r.cat_style.color != base and pat(r) == major:
            c = r.cat_style.color
            r.cat_colors = [c if kind(x) == 'n' else None for x in r.cat]
            r.cat_style = r.cat_style.but(color=base)
    # a row with only its name (7: 'Chicago', the median, no change cell) keeps the name in the name column
    tpos = [k for k, x in enumerate(major) if x == 't']
    for r in rows:
        if r.cat and len(r.cat) < len(major) and len(r.cat) == len(tpos) and all(kind(x) == 't' for x in r.cat):
            r.cat_cols_from_right = [len(major) - 1 - k for k in tpos]
    sym = {}
    for r in tab:
        for x, c in zip(r.cat, getattr(r, 'cat_colors', None) or []):
            if c and kind(x) == 'n' and _num(x) is None:
                sym.setdefault(x.strip(), c)
    for r in tab:
        if getattr(r, 'cat_colors', None) or pat(r) != major:
            continue
        hit = [sym[x.strip()] for x in r.cat if x.strip() in sym]
        if hit:
            r.cat_colors = [hit[0] if kind(x) == 'n' else None for x in r.cat]


def _prepare(job):
    """Fill in what a user of new data does not give (gallery records are complete and pass through unchanged):
    clustered stacks with several series become clusters, series list / colours, label size from the row density,
    end-label format, legend for 2+ series, pens, and an x axis for floating bars."""
    ch0 = job.chart
    ch = dict(ch0)
    # (the per-slide supplement bar_horizontal_data.json was retired in round 4: ADR-0022 allows per-slide settings
    # only through gen_data; without it the family scores better: S1 438 -> 307 missing)
    if ch0.get('labels'):
        ch = _recover_lost_rows(ch)
        ch0 = ch
        ch = _values_from_end_labels(ch, job.page)
        ch0 = ch
    ctype = ch.get('chart_type')
    # role mix-up in the extraction: on a chart with a side column, a text (non-number) 'stack_end' record is the
    # first row's side cell, not an end label
    labs0 = ch0.get('labels') or {}
    if labs0.get('side_column_cell') and labs0.get('stack_end'):
        mv = [r_ for r_ in labs0['stack_end'] if r_.get('target') and not any(_num(l) is not None for l in r_['lines'])]
        if mv:
            labs = dict(labs0)
            labs['stack_end'] = [r_ for r_ in labs0['stack_end'] if r_ not in mv]
            labs['side_column_cell'] = [dict(r_, anchor=dict(row=0, stack=r_['target'])) for r_ in mv] + list(labs0['side_column_cell'])
            ch['labels'] = labs
            ch0 = ch
    new = not ch0.get('labels') or bool(ch0.get('_new_data'))     # new data (bar_horizontal_demo): defaults apply even
    stacks = ch0.get('stacks') or []                                # when the user added a title, ref line or side column
    if ctype == 'bar_horizontal_clustered' and any(len(st.get('segments') or []) > 1 for st in stacks):
        out = []
        for st in stacks:
            segs = st.get('segments') or []
            if len(segs) <= 1:
                out.append(st); continue
            for k, sg in enumerate(segs):
                out.append(dict(st, id=st['id'] if k == 0 else '%s_c%d' % (st['id'], k), category=st.get('category') if k == 0 else None,
                                total=None, segments=[dict(sg, id=sg.get('id') or '%s_%d' % (st['id'], k))]))
        stacks = out
        ch['stacks'] = stacks
    # series and colours
    names = []
    for st in stacks:
        for sg in st.get('segments') or []:
            nm = sg.get('series')
            if nm is not None and nm not in names:
                names.append(nm)
    if not ch.get('series'):
        ch['series'] = [dict(name=n, color=None) for n in names]
    ser = [dict(x) for x in ch['series']]
    for k, x in enumerate(ser):
        if not x.get('color'):
            x['color'] = _series_color(k)
    ch['series'] = ser
    col = {x['name']: x['color'] for x in ser}
    if any(not sg.get('color') for st in stacks for sg in st.get('segments') or []):
        ch['stacks'] = [dict(st, segments=[dict(sg, color=sg.get('color') or col.get(sg.get('series')) or C.DEFAULT_SERIES[0])
                                           for sg in st.get('segments') or []]) for st in stacks]
        stacks = ch['stacks']
    sty = dict(ch.get('style') or {})
    n = max(1, len(stacks))
    if not sty.get('label_pt'):
        pitch = (job.h_pt - 55.0) / n
        sty['label_pt'] = 12.0 if pitch >= 20 else 10.0 if pitch >= 14 else 9.0
    ch['style'] = sty
    if not new:
        ch['_new'] = False
        return C.Job(slide=job.slide, box_emu=job.box_emu, chart=ch, page=job.page, _n=job._n)
    ch['_new'] = True
    feats = list(ch.get('features') or [])
    div = ch.get('variant') == 'diverging'
    if ctype != 'bar_horizontal_stacked_100' and not div and 'value_labels_end' not in feats and 'no_end_labels' not in feats:
        feats.append('value_labels_end')          # a diverging bar's total means nothing: no end label by default
    if div:
        o_ = dict(ch.get('options') or {})
        o_.setdefault('legend', {'position': 'top'})          # gallery 34: the legend row sits on top of the plot
        ch['options'] = o_
    if len(names) >= 2 and 'legend' not in feats and 'no_legend' not in feats:
        feats.append('legend')
    if ctype == 'floating_bar' and 'value_axis_x' not in feats:
        feats.append('value_axis_x')
    ch['features'] = feats
    fm = dict(ch.get('formats') or {})
    if 'stack_end' not in fm:
        tot = []
        for st in stacks:
            segs = st.get('segments') or []
            st0_ = float(st.get('start') or 0)
            tot += [st0_, st0_ + sum(abs(sg.get('value') or 0) for sg in segs)]
        fm['stack_end'] = _auto_fmt(tot)
    ch['formats'] = fm
    pens = list(ch.get('pens') or [])
    have = {p_['role'] for p_ in pens}
    if 'separator' not in have:
        pens.append(dict(role='separator', color='FFFFFF', width_pt=sty.get('separator_width_pt') or C.separator_width(job.h_pt), dash='solid'))
    if 'axis' not in have:
        pens.append(dict(role='axis', color='000000', width_pt=1.0, dash='solid'))
    if 'value_axis_x' in feats and not ch.get('value_axis'):
        vals = []
        for st in stacks:
            segs = st.get('segments') or []
            a0 = float(st.get('start') or 0)
            vals += [a0, a0 + sum(sg.get('value') or 0 for sg in segs)]
        if 'ref_line' in have and ctype != 'bar_horizontal_stacked_100':      # the ticks reach the reference line
            vals += [float(r_['value']) for r_ in (ch.get('labels') or {}).get('annotation') or [] if r_.get('value') is not None]
        lo, hi = min([0.0] + vals), max(vals + [1.0])
        tv = C.nice_ticks(lo, hi)
        tf = dict(fm['stack_end']); tf['decimals'] = 0 if all(abs(v - round(v)) < 1e-9 for v in tv) else max(1, fm['stack_end']['decimals'])
        ch['value_axis'] = dict(orient='x', pct=False, scale='linear', ticks=[dict(text=C.fmt_value(v, tf), value=v) for v in tv])
        if 'tick' not in have:
            pens.append(dict(role='tick', color='000000', width_pt=0.75, dash='solid'))
        if 'grid' in feats and 'grid' not in have:
            pens.append(dict(role='grid', color='D3D3D3', width_pt=1.27, dash='solid'))
    # the gallery's named dashes are GDI+ patterns (dash 3:1, dashdot 3:1:1:1); PowerPoint's 'dash' preset is 4:3 (ADR-0023 S4)
    pens = [dict(p_, dash_pattern=list(GDI_FIX[p_['dash']])) if (p_.get('dash') in GDI_FIX and not p_.get('dash_pattern'))
            else p_ for p_ in pens]
    ch['pens'] = pens
    return C.Job(slide=job.slide, box_emu=job.box_emu, chart=ch, page=job.page, _n=job._n)


GDI_FIX = {'dash': (3.0, 1.0), 'dashdot': (3.0, 1.0, 1.0, 1.0), 'dashdotdot': (3.0, 1.0, 1.0, 1.0, 1.0, 1.0)}


def _cats_of(chart):
    """category tuples per stack of another chart record of this family (for the shared-category test)."""
    try:
        rows_, _ = _rows(C.Job(slide=None, box_emu=C.chart_box(chart), chart=chart, page={}))
    except Exception:
        return None
    return [tuple(r.cat or r.cat_lines or ()) for r in rows_]


def build(prs, job, plan_only=False):
    orig = job.chart
    job = _prepare(job)
    ch = job.chart
    ctype = ch.get('chart_type')
    variant = ch.get('variant') or ''
    opts = ch.get('options') or {}
    feats = set(ch.get('features') or [])
    st0 = job.font()
    W, H = job.w_pt, job.h_pt
    _LEG_H[0] = H
    labels = ch.get('labels') or {}
    pens = {}
    for p in ch.get('pens') or []:
        if p.get('dash') in GDI_FIX and not p.get('dash_pattern'):
            p = dict(p, dash_pattern=list(GDI_FIX[p['dash']]))     # gallery dash = GDI+ 3:1 (ADR-0023 S4)
        pens.setdefault(p['role'], p)

    rows, ann_rows = _rows(job)
    if not rows:
        return
    shared_cats = False
    pg_charts = job.page.get('charts') or []
    if len(pg_charts) > 1 and any(r.cat or r.cat_lines for r in rows):
        mine = [tuple(r.cat or r.cat_lines or ()) for r in rows]
        for c_ in pg_charts:
            if c_ is orig:
                break
            if c_.get('chart_type') in TYPES and _cats_of(c_) == mine:
                shared_cats = True
                break
        if shared_cats and LY.given_plot(ch) is not None:
            # the user's frame says whether this chart prints its own names: it does when the frame leaves room for
            # them on the left (193, 14: every panel prints its names; 218's second panel starts at 2.9 pt: shared)
            wmax = max([_w(l, r.cat_style or st0) for r in rows for l in (r.cat or r.cat_lines or [])] + [0.0])
            if LY.given_plot(ch)[0] >= wmax + CAT_GAP:
                shared_cats = False
        if shared_cats:                        # the neighbour already prints these names: drawn once, left of the first chart
            for r in rows:
                r.cat, r.cat_lines, r.cat_style = [], None, None
    side = _side_columns(job, rows)
    leg_items, leg_st = _legend_items(job)
    leg_pos = (opts.get('legend') or {}).get('position') or 'inside'
    multi_leg = any(len(r['lines']) > 1 for r in labels.get('legend', []))
    if leg_items:
        # measured on 19 gallery legends: top/bottom -> a row there; inside -> a column inside the plot (bottom
        # right, where sorted bars are short), except 5+ single-line items -> a row under the plot
        if leg_pos == 'top':
            leg_mode = 'top'
        elif leg_pos == 'bottom':
            leg_mode = 'row'
        elif ctype == 'bar_horizontal_stacked_100' and (ch.get('_new_data') or ch.get('_new')) \
                and not (opts.get('legend') or {}).get('position'):
            # new data: full-length bars leave no free corner; a legend row under the bars (gallery 124) keeps clear
            # of them (a column at the right edge crowded the bar ends)
            leg_mode = 'row'
        else:
            leg_mode = 'inside' if ctype != 'bar_horizontal_stacked_100' else 'column_100'
    else:
        leg_mode = None

    # ---------------- top band: chart title, axis titles / text annotations near the first row, side headers
    top_lines = []          # list of (text, style, where) where = 'left'|'center'|'right'|('col', k)
    bottom_titles = []
    bottom_titles_noaxis = []
    first_id, last_id = rows[0].id, rows[-1].id
    used_ann = {id(rec) for _, rec in ann_rows if rec.get('_used')}
    col_headers = []        # table column headers: (record, column index, header row)
    ncat_cols = max((len(r.cat) for r in rows), default=0)
    at_recs = labels.get('axis_title', [])
    single_at = [r for r in at_recs if len(r['lines']) == 1 and (r.get('anchor') or {}).get('near_stack') == first_id]
    hdr_rows = 0
    if ncat_cols >= 2 and len(single_at) >= 2:
        # header slots: the table columns except a leading text (name) column; the bars take the last header when
        # the count says so. Several header rows fill the slots row by row (270: '# of ad' / 'posts').
        def numeric_col(j):
            cells = [r.cat[j - (ncat_cols - len(r.cat))] for r in rows if j - (ncat_cols - len(r.cat)) >= 0]
            return cells and sum(_numeric_like(c) for c in cells) >= 0.6 * len(cells)
        slots = [j for j in range(ncat_cols) if j > 0 or numeric_col(j)]
        nh = len(single_at)
        bars_hdr = None
        if slots and nh % len(slots) == 0:
            use = single_at
        elif slots and (nh - 1) % len(slots) == 0:
            use, bars_hdr = single_at[:-1], single_at[-1]
        elif nh % (len(slots) + 1) == 0:
            slots = slots + [None]
            use = single_at
        else:
            use = []
        if use:
            hdr_rows = len(use) // len(slots)
            for k_, rec in enumerate(use):
                col_headers.append((rec, slots[k_ % len(slots)], k_ // len(slots)))
            ids = {id(r) for r, _, _ in col_headers}
            at_recs = [r for r in at_recs if id(r) not in ids]
    title_blocks = []       # (lines, style, anchor) above
    for rec in labels.get('chart_title', []):
        title_blocks.append((rec['lines'], C.label_style(rec, st0), 'chart_title'))
    for rec in at_recs:
        ns = (rec.get('anchor') or {}).get('near_stack')
        if ns == last_id and len(rows) > 1 and (ch.get('value_axis') or {}).get('orient') == 'x':
            bottom_titles.append((rec['lines'], C.label_style(rec, st0)))
        elif ns == last_id and len(rows) > 1 and any((r_.get('anchor') or {}).get('near_stack') == first_id
                                                     for r_ in at_recs if r_ is not rec):
            # two axis titles, one on the first row and one on the last, no value axis: the last one is the x-axis
            # title under the bars (193: 'Average Importance Rating(1-10)' was printed over the panel title)
            bottom_titles_noaxis.append((rec['lines'], C.label_style(rec, st0)))
        else:
            title_blocks.append((rec['lines'], C.label_style(rec, st0), 'axis_title'))
    for rec in labels.get('annotation', []):
        if id(rec) in used_ann or any(rec is r2 for _, r2 in ann_rows):
            continue
        title_blocks.append((rec['lines'], C.label_style(rec, st0), 'annotation'))

    # the plot frame comes from the shared layout (ADR-0021): user data only, no measured position
    ch_l = ch
    if shared_cats:                        # the names are printed by the neighbour: this frame does not reserve a category area
        ch_l = dict(ch, labels={k_: v_ for k_, v_ in labels.items() if k_ != 'category'},
                    stacks=[dict(s_, category=None) for s_ in ch.get('stacks') or []])
    # rows recovered from the data (_recover_lost_rows) were not in the measured frame: the frame and the slots are those
    # of the rows the frame was measured on, and the recovered rows continue the grid below it
    n_rec = sum(1 for s_ in ch_l.get('stacks') or [] if s_.get('_recovered'))
    if n_rec:
        ch_l = dict(ch_l, stacks=[s_ for s_ in ch_l.get('stacks') or [] if not s_.get('_recovered')])
    LYO = LY.compute(ch_l)
    fx, fy, fw, fh = LYO.plot
    # the user's plot area (ADR-0022) is used exactly; only a PREDICTED frame is repaired below for the category
    # area, the end labels and the dashboard row grid (the prediction does not see those widths)
    given = bool(LYO.given.get('plot_area'))
    lay = dict(bars_left_pt=fx, bars_right_pt=fx + fw, rows_top_pt=fy, rows_bottom_pt=fy + fh,
               bar_ratio=1.0 / (1.0 + LY.gap_ratio(ch)))
    va = ch.get('value_axis') or {}
    has_xaxis = va.get('orient') == 'x' and va.get('ticks')

    # ---------------- left band: category columns
    ncol = max((len(r.cat) for r in rows), default=0)
    colw = [0.0] * ncol
    for r in rows:
        for j, s in enumerate(r.cat):
            # align cells to the right: the last cell of a row sits in the last column
            jj = _cell_col(r, j, ncol)
            colw[jj] = max(colw[jj], _w(s, r.cat_style or st0))
    for rec, jj, _hr in col_headers:
        if jj is not None and jj < ncol:
            colw[jj] = max(colw[jj], _w(rec['lines'][0], C.label_style(rec, st0)))
    wrapw = max([max(_w(l, r.cat_style or st0) for l in r.cat_lines) for r in rows if r.cat_lines] + [0])
    if ncol:
        # name column(s) first (text), the nearest-to-bar columns hold numbers / symbols
        cat_total = sum(colw) + COL_GAP * (ncol - 1)
        cat_total = max(cat_total, wrapw)
    else:
        cat_total = wrapw
    left_labels_w = max([_w(r.left[0], r.left_style or st0) for r in rows if r.left] + [0])
    x0 = LEFT_MARGIN + cat_total + CAT_GAP if cat_total > 0 else 2.0
    # the reference tool caps the category area at a third of the chart width [154, 193, 198: x0 = 0.3312 W]
    if ncol <= 1:
        x0 = min(x0, (0.5 if _dense(job, len(rows)) else X0_CAP) * W)
    gw = max([_w(l_, g_[1]) for r in rows if r.gname for g_ in [r.gname] for l_ in g_[0]] + [0.0])
    if gw:                                   # group names stand in their own column left of the names
        x0 += gw + COL_GAP
    if shared_cats:
        x0 = 3.0
    elif cat_total == 0 and (ch.get('variant') == 'sub_chart' or job.page.get('is_dashboard')) and len(job.page.get('charts') or []) > 1:
        # dashboard sub-chart sharing its neighbour's categories: the category area stays reserved [154.1, 198.1/2]
        x0 = X0_CAP * W
    # the shared frame is a model; a category area that does not fit left of it (table columns) pushes the bars right
    x0 = max(float(lay.get('bars_left_pt', x0)), x0)
    if given:
        x0 = fx

    # ---------------- right band: side columns
    side_w = []
    for c in side:
        cw = max([_w(t_, s) for t_, s in c['cells'].values()] + [_w(t_, s) for t_, s in c['header']] + [0])
        side_w.append(cw)
    right_edge = W - RIGHT_MARGIN
    side_x = []
    xr = right_edge
    for cw in reversed(side_w):
        side_x.insert(0, (xr - cw, xr))
        xr -= cw + COL_GAP
    bars_right = (side_x[0][0] - 4.0) if side_x else right_edge
    leg_right = None
    if leg_mode == 'column_100':
        # full-length bars leave no room inside: the column legend sits right of the bars, top aligned [25]
        lw_, _ = _legend_size(leg_items, leg_st)
        leg_right = W - 2.6 - lw_
        bars_right = min(bars_right, leg_right - 12.2)
    bars_right = min(float(lay.get('bars_right_pt', bars_right)), bars_right)
    # nothing may leave the box: the longest bar's end label (and a bracket arrow with its difference label) need room
    _ends = [(_w(l, r.end_style or st0) if r.end else 0.0) for r in rows for l in (r.end or [''])]
    _room = (END_GAP + _pad(st0) + max(_ends + [0.0])) if any(r.end for r in rows) else 0.0
    if 'bracket_arrow' in pens:
        _room += BR_OUT + BR_LABEL + 2.0 + max([_w(l_, C.label_style(rc_, st0)) for _, rc_ in ann_rows for l_ in rc_['lines']] + [0.0])
    if ctype != 'bar_horizontal_stacked_100' or _room > 0:
        bars_right = min(bars_right, ((side_x[0][0] - 4.0) if side_x else W - 3.0) - _room)
    if given:
        bars_right = fx + fw

    # legend column inside the plot: keep it out of the bars' way (bottom right)
    # ---------------- value scale
    diverging = variant == 'diverging' and ctype in ('bar_horizontal_stacked', 'bar_horizontal_stacked_100')
    if ctype == 'bar_horizontal_stacked_100' and not diverging:
        tot = lambda r: sum(abs(s.get('value') or 0) for s in r.segs) or 1.0
        for r in rows:
            T = tot(r)
            acc = 0.0
            r.parts = []
            for s in r.segs:
                sh = s.get('share')
                if sh is None:
                    sh = abs(s.get('value') or 0) / T
                r.parts.append((acc, acc + sh, s))
                acc += sh
        vmin, vmax = 0.0, 1.0
        if has_xaxis:
            tv = [tk['value'] for tk in va['ticks']]
            vmax = max(tv) / (100.0 if max(tv) > 1.5 else 1.0)
    elif diverging:
        # diverging stacked bars (34): the first half of the series (the 'negative' answers) stack LEFT of the centre
        # line, the series nearest the middle next to it; the rest stack right. An odd middle series straddles the line.
        for r in rows:
            segs = list(r.segs)
            ns_ = len(segs)
            kl = ns_ // 2
            r.parts = []
            mid_ = segs[kl] if ns_ % 2 else None
            half = abs(mid_.get('value') or 0.0) / 2.0 if mid_ is not None else 0.0
            acc = -half
            for s_ in reversed(segs[:kl]):
                v_ = abs(s_.get('value') or 0.0)
                r.parts.insert(0, (acc - v_, acc, s_)); acc -= v_
            if mid_ is not None:
                r.parts.append((-half, half, mid_))
            acc = half
            for s_ in segs[kl + (1 if ns_ % 2 else 0):]:
                v_ = abs(s_.get('value') or 0.0)
                r.parts.append((acc, acc + v_, s_)); acc += v_
        vmin = min([0.0] + [min(p[0] for p in r.parts) for r in rows if r.parts])
        vmax = max([0.0] + [max(p[1] for p in r.parts) for r in rows if r.parts])
    else:
        for r in rows:
            pa = na = r.start            # positive segments grow right of the start, negative ones left of it
            r.parts = []
            for s in r.segs:
                v = (s.get('value') or 0.0) * r.sign
                if v >= 0:
                    r.parts.append((pa, pa + v, s)); pa += v
                else:
                    r.parts.append((na + v, na, s)); na += v
        vmin = min([0.0] + [min(p[0] for p in r.parts) for r in rows if r.parts])
        vmax = max([0.0] + [max(p[1] for p in r.parts) for r in rows if r.parts])
        if ctype == 'floating_bar':
            vmin = 0.0
        if has_xaxis:
            tv = [tk['value'] for tk in va['ticks']]
            vmin, vmax = min(tv + [vmin]), max(tv + [vmax])
    if 'ref_line' in pens and ctype != 'bar_horizontal_stacked_100':
        # the scale covers the reference line's value: a target beyond the longest bar is drawn at its value (it was
        # clipped to the data, and '$1,500m' was read as 500); 100 % bars put the line on the share scale instead
        rv_, _ = _ref_value(labels, ann_rows, ctype)
        if rv_ is not None:
            span0 = vmax - vmin
            vmin, vmax = min(vmin, rv_), max(vmax, rv_)
            if ch.get('_new') and span0 > 0 and vmax - vmin > 3 * span0:
                print('warning: the reference line widens the value scale %.0f times: the bars are short' % ((vmax - vmin) / span0))
    if vmax <= vmin:
        vmax = vmin + 1.0

    # left labels (floating start / negative values) need room before the smallest bar start
    # fit: x(v) = x0z + k*v ; every bar end + its end label <= bars_right ; every bar start - left label >= x0
    # a bar that starts left of the frame's value range (negative bar, floating start) prints its label there: keep it
    # clear of the category names
    lefts = []                          # (bar start - vmin, label width incl. its gap) of every label that sits left of its bar
    for r in rows:
        if not r.parts:
            continue
        lo_ = min(p_[0] for p_ in r.parts)
        hi_ = max(p_[1] for p_ in r.parts)
        if r.left or (r.end and not getattr(r, 'end_at_zero', False) and (r.sign < 0 or (hi_ <= 0 and lo_ < -1e-9))):
            lab = r.left or r.end
            sty_ = r.left_style or r.end_style or st0
            lefts.append((lo_ - vmin, END_GAP + _pad(sty_) + max(_w(l_, sty_) for l_ in lab)))
    LEFT_CLEAR = 4.0 if not ch.get('_new') else 6.0   # category names end CAT_GAP left of x0; a left label keeps another
    #                                                    4 pt (new data: 6 pt) clear of x0

    def fit():
        # the value range (axis ticks when shown, else min(0, data min)..data max) fills the frame left..right;
        # the frame's left edge moves right until every left label clears the category names (fixed point: k depends on it)
        xl = x0
        for _ in range(0 if given else 8):
            k_ = (bars_right - xl) / (vmax - vmin)
            need = max([x0 + LEFT_CLEAR + w_ - off_ * k_ for off_, w_ in lefts] + [x0])
            if abs(need - xl) < 0.01:
                break
            xl = need
        k = (bars_right - xl) / (vmax - vmin)
        # dashboard hook (ADR-0018, src/gen/dashboard.py): publish the measured value scale; a shared scale (layout.vpp,
        # value per pt, the largest any panel of the group needs) replaces this panel's own fit
        if isinstance(ch.get('_sink'), list):
            ch['_sink'].append(dict(vmin=vmin, vmax=vmax, p0=xl, p1=bars_right))
        vpp_ = (ch.get('layout') or {}).get('vpp') if isinstance(ch.get('layout'), dict) else None
        if vpp_:
            k = 1.0 / float(vpp_)
        return xl - vmin * k, k
    xz, k = fit()
    X = lambda v: xz + v * k
    if ctype == 'bar_horizontal_stacked_100' and has_xaxis and max(tk['value'] for tk in va['ticks']) > 1.5:
        Xt = lambda v: xz + v / 100.0 * k
    else:
        Xt = X

    sep_pen = pens.get('separator')
    sep_w = sep_pen['width_pt'] if sep_pen else ch.get('style', {}).get('separator_width_pt') or C.separator_width(H)

    sub = variant == 'sub_chart' or bool(job.page.get('is_dashboard'))
    dtop = SUB_TOP_K if sub else DEFAULT_TOP_K
    bempty = SUB_BOTTOM_EMPTY if sub else BOTTOM_EMPTY
    # ---------------- 'inside' legend: a column in the free corner if it fits there, else a row under the plot
    if leg_mode == 'inside':
        lw_, lh_ = _legend_size(leg_items, leg_st)
        e_top = dtop * H
        e_bot = H - bempty
        pit_ = (e_bot - e_top) / len(rows)
        ly_ = e_bot - lh_ - 2.0
        cov = [r for k_, r in enumerate(rows) if e_top + (k_ + 1) * pit_ > ly_ and r.parts]
        need_ = max([X(max(p[1] for p in r.parts)) + END_GAP + _pad(st0) + max([_w(l, st0) for l in r.end] + [0]) + 12
                     for r in cov] + [0])
        leg_mode = 'column' if (len(leg_items) <= 5 and need_ <= bars_right - lw_ and lw_ <= 0.45 * (bars_right - x0)) else 'row'
    elif leg_mode == 'column_100':
        leg_mode = 'column'

    # band heights
    def block_h(lines, st):
        return len(lines) * _pitch(st)
    hdr_h = max([sum(_pitch(s) for _, s in c['header']) for c in side] + [0])
    colhdr_h = hdr_rows * _pitch(st0) if col_headers else 0.0
    ct_h = sum(block_h(l, s) for l, s, k in title_blocks if k == 'chart_title')
    at_h = max([block_h(l, s) for l, s, k in title_blocks if k != 'chart_title'] + [0])
    leg_top_h = C.LEG_PITCH if leg_mode == 'top' else 0.0
    band = ct_h + max(hdr_h, at_h, colhdr_h, leg_top_h)
    # the plot area is the box minus what the content needs; the default top margin is the family median
    slot_top = lay['rows_top_pt']
    if ch.get('_new') and 'ref_line' in pens and not given:
        # new data: the reference-line label sits in the top band over its line; the predicted frame leaves it no row
        # when the chart has a value axis or a legend (1.2 pt above the box): the rows start below a full row
        ra_ = _ref_value(labels, ann_rows, ctype)[1]
        if ra_ is not None and ra_.get('value') is not None:
            bh_ = block_h(ra_['lines'], C.label_style(ra_, st0)) + 2.0      # the label ends 2 pt above the rows
            slot_top = max(slot_top, TOP_GAP + bh_)
            if leg_mode == 'top':
                # a top legend row (diverging bars) sits between the label and the rows: the label ends 4.25 pt above
                # the legend text (title band, below), so the rows start low enough for both inside the box
                slot_top = max(slot_top, TOP_LEG_GAP + _leg_sw() / 2 - C.LEG_BASE_K * leg_st.size + C.metrics(leg_st)[1]
                               + 4.25 + bh_)

    bot = 0.0
    if has_xaxis:
        bot += C.CAT_TOP_GAP + _pitch(st0)
    for l, s in bottom_titles:
        bot += block_h(l, s)
    slot_bottom = lay['rows_bottom_pt']
    # explicit plot area (a user setting in the reference tool; never needed for a generated chart)
    ratio = float(lay.get('bar_ratio', opts.get('bar_ratio', BAR_RATIO)) or BAR_RATIO)
    if plan_only:
        return dict(top=job.oy / 12700.0 + slot_top, bottom=job.oy / 12700.0 + slot_bottom)
    sibs = [c for c in (job.page.get('charts') or []) if c.get('chart_type') in TYPES and c is not orig]
    if sibs and not given:
        # sub-charts of one slide share the row grid: the deepest top and the highest bottom of the group
        plans = [build(prs, C.Job(slide=job.slide, box_emu=C.chart_box(c), chart=c, page=job.page), plan_only=True)
                 for c in sibs]
        plans = [q for q in plans if q]
        mt = max([job.oy / 12700.0 + slot_top] + [q['top'] for q in plans])
        mb = min([job.oy / 12700.0 + slot_bottom] + [q['bottom'] for q in plans])
        slot_top, slot_bottom = mt - job.oy / 12700.0, mb - job.oy / 12700.0

    # ---------------- rows: thickness from the group structure
    ngroups = max(r.group for r in rows) + 1
    gap_k = 1.0 if variant == 'track_bars' else 0.5
    hug = False
    if ctype == 'bar_horizontal_clustered':
        # clusters: no gap inside a cluster, half a bar between clusters, and the frame hugs the outer bars (206: 29
        # bars 9.873 pt thick, cluster gap 4.94 pt = 0.50 bar, first bar on the frame top; layout.compute_slots puts no
        # margin on a clustered frame either). Rows recovered below the frame do not count.
        gap_k = 0.5
        n_in = len(rows) - n_rec
        g_in = len(set(r.group for r in rows[:n_in]))
        t = (slot_bottom - slot_top) / (n_in + gap_k * max(0, g_in - 1))
        hug = True
    elif variant == 'track_bars':
        t = (slot_bottom - slot_top) / (len(rows) - n_rec + gap_k * ngroups)
    else:
        t = (slot_bottom - slot_top) / len(rows) * ratio
        gap_k = (1.0 / ratio - 1.0)
    if not given and t > T_MAX:
        # few rows: the bars keep the gallery's thickest bar (T_MAX) and the gaps grow so the rows still fill the plot
        # height (the gallery's charts fill their box; a top-aligned block left 30-40 % of the box empty)
        n_gaps = (len(rows) + gap_k * ngroups) if (ctype == 'bar_horizontal_clustered' or variant == 'track_bars') else len(rows)
        span = slot_bottom - slot_top
        t = T_MAX
        if ctype == 'bar_horizontal_clustered' or variant == 'track_bars':
            gap_k = max(gap_k, (span - len(rows) * t) / (ngroups * t)) if ngroups else gap_k
        else:
            gap_k = max(gap_k, span / len(rows) / t - 1.0)
    y = slot_top + (0.0 if hug else gap_k * t / 2)
    prev_g = rows[0].group
    for r in rows:
        if r.group != prev_g:
            y += gap_k * t
            prev_g = r.group
        r.y, r.h = y, t
        y += t
    plot_top, plot_bottom = rows[0].y - gap_k * t / 2, rows[-1].y + t + gap_k * t / 2
    if given and len(LYO.slots) == len(rows) - n_rec and ctype != 'bar_horizontal_clustered':
        # the shared slots: the user's bar gap and gap_columns breaks (clusters, track groups) inside the user's frame
        # (259 track bars: every row exact; before, the track branch spread the rows itself and drifted 6 pt)
        for r, (a_, sz_) in zip(rows, LYO.slots):
            r.y, r.h = a_, sz_
        if n_rec and len(LYO.slots) >= 2:
            pit = LYO.slots[-1][0] - LYO.slots[-2][0]
            for j, r in enumerate(rows[len(LYO.slots):]):
                r.y, r.h = LYO.slots[-1][0] + (j + 1) * pit, LYO.slots[-1][1]
            # the furniture under the plot (legend row, axis) follows the last recovered row
            slot_bottom = slot_bottom + n_rec * pit
        plot_top, plot_bottom = fy, fy + fh
    LAST.update(slot_top=slot_top, slot_bottom=slot_bottom, x0=x0, bars_right=bars_right, ratio=ratio, xz=xz, k=k)

    # ---------------- grid lines (behind bars)
    if 'grid' in pens and has_xaxis:
        gp = pens['grid']
        for tk in va['ticks']:
            C.line(job, [(Xt(tk['value']), plot_top), (Xt(tk['value']), plot_bottom)], gp, 'grid')

    # ---------------- bars
    hair_pen = pens.get('hairline_bar')
    for r in rows:
        for (a, b, s) in r.parts:
            xa, xb = X(a), X(b)
            rr = (xa, r.y, xb - xa, r.h)
            if hair_pen and (s.get('hairline') or xb - xa < 0.75):
                # a bar thinner than its pen is the pen: a vertical hairline across the row (the reference tool 'hairline bar')
                C.line(job, [(xa, r.y), (xa, r.y + r.h)], hair_pen, 'hair')
                continue
            if rr[2] <= 0.005:
                if ctype == 'floating_bar' and r.start is not None and abs(b - a) < 1e-12:
                    # a zero-length range [v, v] still gets a mark: a 1 pt hairline across the row in the bar colour
                    C.line(job, [(xa, r.y), (xa, r.y + r.h)], dict(color=s.get('color') or 'CAC8C8', width_pt=1.0), 'hair')
                continue
            C.rect(job, rr, s.get('color') or 'CAC8C8', key=s.get('id') or r.id)
    # separators: a white outline around every segment (the reference tool draws the four edges with the separator pen)
    if sep_pen:
        for r in rows:
            for (a, b, s) in r.parts:
                xa, xb = X(a), X(b)
                if xb - xa <= 0.005 or s.get('hairline'):
                    continue
                C.line(job, [(xa, r.y), (xb, r.y), (xb, r.y + r.h), (xa, r.y + r.h), (xa, r.y)],
                       dict(color=sep_pen['color'], width_pt=sep_w), 'sep')

    # ---------------- connectors between consecutive bars (100% stacked)
    n_conn = sum(max(0, min(len(r1.parts), len(r2.parts)) - 1) for r1, r2 in zip(rows, rows[1:]))
    if 'connector' in pens and ctype in ('bar_horizontal_stacked_100', 'bar_horizontal_stacked')             and (pens['connector'].get('count') is None or pens['connector']['count'] >= 0.5 * n_conn):
        # the user's connectors; a pen with far fewer lines than segment boundaries is not a connector set (124: three
        # zero-length dashes on the axis), so nothing is drawn
        cp = pens['connector']
        for r1, r2 in zip(rows, rows[1:]):
            n_ = min(len(r1.parts), len(r2.parts))
            for j in range(n_ - 1):
                C.line(job, [(X(r1.parts[j][1]), r1.y + r1.h), (X(r2.parts[j][1]), r2.y)], cp, 'conn')

    # ---------------- axis (zero line) and x value axis
    ax_pen = pens.get('axis')
    if ax_pen:
        a_top, a_bot = plot_top, plot_bottom
        if ch.get('_new') and diverging and rows:
            # new data: the centre line ends a little past the outer bars, so it never runs into the top legend row
            ext = min(6.0, 0.5 * gap_k * rows[0].h)
            a_top, a_bot = rows[0].y - ext, rows[-1].y + rows[-1].h + ext
        C.line(job, [(X(0.0) if vmin < 0 else X(vmin), a_top), (X(0.0) if vmin < 0 else X(vmin), a_bot)], ax_pen, 'axis')
    if has_xaxis:
        tick_pen = pens.get('tick')
        # the value axis sits under the plot, or above it when the user chose a top axis (options.value_axis_x
        # position 'top', 118). Measured: tick marks 0.01 x box height long [289: 3.85 pt]; tick label layout top
        # 1.6 pt below a tick mark [289], 6.28 pt below the frame without tick marks [25]; a top axis label ends
        # 0.27 pt above the frame [118]
        top_axis = any((a.get('position') == 'top') for a in (opts.get('value_axis_x') or []) if isinstance(a, dict))
        yb = plot_top if top_axis else plot_bottom
        if ax_pen and ctype == 'floating_bar':
            C.line(job, [(Xt(va['ticks'][0]['value']), yb), (Xt(va['ticks'][-1]['value']), yb)], ax_pen, 'axis')
        tick_recs = labels.get('axis_tick')
        tl = 0.01 * H if tick_pen else 0.0
        for j, tk in enumerate(va['ticks']):
            xt = Xt(tk['value'])
            txt = tk['text']
            sty = C.label_style(tick_recs[j], st0) if tick_recs and j < len(tick_recs) else st0
            if top_axis:
                ty = yb - tl - 0.27 - _pitch(sty)
            else:
                ty = yb + (tl + 1.6 if tick_pen else 6.28)
            C.text(job, txt, xt + _pad(sty), ty, sty, align='c', valign='top', key='tick')
            if tick_pen:
                C.line(job, [(xt, yb), (xt, yb - tl if top_axis else yb + tl)], tick_pen, 'tick')
        # an axis title under the ticks: its layout top is one title line pitch below the tick labels' top [25: 0.04 pt]
        yy = yb + (tl + 1.6 if tick_pen else 6.28) + (_pitch(bottom_titles[0][1]) if bottom_titles else _pitch(st0))
        for lines, sty in bottom_titles:
            C.text_lines(job, lines, (X(vmin) + X(vmax)) / 2 + _pad(sty), yy, sty, align='c', valign='top', key='axis_title')
            yy += len(lines) * _pitch(sty)
    # x-axis title of a chart without a value axis: under the last row, starting 4.5 pt left of the bar start (193)
    yy = slot_bottom + 3.0
    for lines, sty in bottom_titles_noaxis:
        C.text_lines(job, lines, x0 - 4.5 + _pad(sty), yy, sty, align='l', valign='top', key='axis_title')
        yy += len(lines) * _pitch(sty)
    # ref line: a vertical dashed line at a value given in an annotation ("... 66%")
    ref_ann, ref_x, ref_late = None, None, None
    if 'ref_line' in pens:
        rp = pens['ref_line']
        rv, ref_ann = _ref_value(labels, ann_rows, ctype)
        new_ref = ref_ann is not None and ref_ann.get('value') is not None
        if rv is not None and new_ref:
            # new data: 100 % bars take the line as a percent (bar_horizontal_demo checks 0..100); the line is drawn
            # last (below), from the top of the rows (its label ends 2 pt above them), with a gap at every string it
            # would cross; a line off the value scale is never drawn
            xv = X(rv / 100.0) if ctype == 'bar_horizontal_stacked_100' else X(rv)
            if min(X(vmin), X(vmax)) - 0.5 <= xv <= max(X(vmin), X(vmax)) + 0.5:
                ref_x = xv
                ref_late = (xv, max(plot_top, slot_top), plot_bottom, rp)
            else:
                print('warning: reference line at %g is outside the value scale: not drawn' % rv)
        elif rv is not None:
            xv = Xt(rv) if (ctype == 'bar_horizontal_stacked_100') else X(rv)
            C.line(job, [(xv, plot_top), (xv, plot_bottom)], rp, 'ref')
            ref_x = xv

    # ---------------- labels: categories
    hdr_cols = {jj for _, jj, _ in col_headers if jj is not None}
    # the table / name columns end left of every label printed left of a bar (negative end labels, start labels), so no
    # cell is printed over such a label (36: '-0.37' over the Rank column)
    tab_r = x0 - CAT_GAP
    for r in rows:
        if not r.parts:
            continue
        lo_ = min(p[0] for p in r.parts); hi_ = max(p[1] for p in r.parts)
        lab_ = r.left or (r.end if (r.end and not getattr(r, 'end_at_zero', False)
                                    and (r.sign < 0 or (hi_ <= 0 and lo_ < -1e-9))) else None)
        if lab_:
            s_ = (r.left_style if r.left else r.end_style) or st0
            tab_r = min(tab_r, X(lo_) - END_GAP - max(_w(l_, s_) for l_ in lab_) - CAT_GAP)
    if ncol:     # never off the box's left edge, never further right than the default
        tab_r = min(x0 - CAT_GAP, max(tab_r, LEFT_MARGIN + sum(colw) + COL_GAP * max(0, ncol - 1)))
    for r in rows:
        cy = r.y + r.h / 2
        if ctype == 'bar_horizontal_clustered':
            grp = [q for q in rows if q.group == r.group]
            cy = (grp[0].y + grp[-1].y + grp[-1].h) / 2
        sty = r.cat_style or st0
        if diverging and (r.cat or r.cat_lines):
            # diverging bars: the names are left-aligned at the box's left edge (34: layout origin 2.31 pt, all rows)
            C.text_lines(job, r.cat_lines or [' '.join(r.cat)], DIV_CAT_X + _pad(sty), cy, sty, align='l', valign='middle', key='cat')
            continue
        if r.cat_lines:
            # a wrapped name: every line right-aligned at the category edge (gallery: 14, 52, 154, 193, 218 right-aligned;
            # 237 and 218's second panel centre the lines, which the data does not distinguish)
            C.text_lines(job, r.cat_lines, x0 - CAT_GAP, cy, sty, align='r', valign='middle', key='cat')
        if r.cat:
            xr = tab_r
            # columns right to left
            xs = []
            acc = xr
            for jj in range(ncol - 1, -1, -1):
                xs.insert(0, (acc - colw[jj], acc))
                acc -= colw[jj] + COL_GAP
            for j, s in enumerate(r.cat):
                jj = _cell_col(r, j, ncol)
                a_, b_ = xs[jj]
                # every table column is right-aligned to its right edge (names too) [36: 6 columns, spread 0]
                cc = (getattr(r, 'cat_colors', None) or [None] * len(r.cat))[j]
                C.text(job, s, b_, cy, sty.but(color=cc) if cc else sty, align='r', valign='middle', key='cat')
    # group names: left-aligned in the first column, centred on the rows of their group
    for r in rows:
        if r.gname:
            grp = [q for q in rows if q.group == r.group]
            C.text_lines(job, r.gname[0], LEFT_MARGIN + _pad(r.gname[1]), (grp[0].y + grp[-1].y + grp[-1].h) / 2, r.gname[1],
                         align='l', valign='middle', key='group')
    # table column headers
    if col_headers:
        acc = tab_r
        xs = []
        for jj in range(ncol - 1, -1, -1):
            xs.insert(0, (acc - colw[jj], acc))
            acc -= colw[jj] + COL_GAP
        for rec, jj, hr in col_headers:
            sty = C.label_style(rec, st0)
            yt = slot_top - TOP_GAP - (hdr_rows - hr) * _pitch(st0)
            if jj is None:      # header over the bars: left-aligned like an axis title
                C.text(job, rec['lines'][0], x0 + 0.6 + _pad(sty), yt, sty, align='l', valign='top', key='colhdr')
            else:               # centred over its column
                a_, b_ = xs[jj]
                C.text(job, rec['lines'][0], (a_ + b_) / 2 + _pad(sty), yt, sty, align='c', valign='top', key='colhdr')

    # ---------------- end labels, left labels, segment labels
    for r in rows:
        if not r.parts:
            continue
        cy = r.y + r.h / 2
        hi = max(p[1] for p in r.parts)
        lo = min(p[0] for p in r.parts)
        if r.end:
            sty = r.end_style or st0
            if getattr(r, 'end_at_zero', False):
                C.text_lines(job, r.end, X(0.0) + END_GAP + _pad(sty), cy, sty, align='l', valign='middle', key='end')
            elif r.sign < 0 or hi <= 0 and lo < -1e-9 and not r.left:
                C.text_lines(job, r.end, X(lo) - END_GAP - _pad(sty), cy, sty, align='r', valign='middle', key='end')
            elif ch.get('_end_hdr'):
                # a headed end-label column (124): right-aligned at the widest label's end
                xr_e = max(X(max(p[1] for p in q.parts)) + END_GAP + _pad(q.end_style or st0)
                           + max(_w(l, q.end_style or st0) for l in q.end) for q in rows if q.end and q.parts)
                C.text_lines(job, r.end, xr_e, cy, sty, align='r', valign='middle', key='end')
            else:
                C.text_lines(job, r.end, X(hi) + END_GAP + _pad(sty), cy, sty, align='l', valign='middle', key='end')
        if r.left:
            sty = r.left_style or st0
            if r.sign < 0:
                C.text(job, r.left[0], X(lo) - END_GAP - _pad(sty), cy, sty, align='r', valign='middle', key='left')
            else:
                C.text(job, r.left[0], X(lo) - END_GAP - _pad(sty), cy, sty, align='r', valign='middle', key='left')
    seg_recs = {rec.get('target'): rec for rec in labels.get('segment', [])}
    if ch.get('_end_hdr'):
        # end labels with a column header: a right-aligned column whose widest label starts END_GAP after the bars
        # (124: '$32.6B' at the bar end, '$2.7B' ... right-aligned under it); the header is centred over the column, its
        # last line level with the side-column headers' last line
        ends = [(r, X(max(p[1] for p in r.parts)) + END_GAP + _pad(r.end_style or st0), r.end_style or st0)
                for r in rows if r.end and r.parts]
        if ends:
            xl_ = min(x_ for _, x_, _ in ends)
            xr_ = max(x_ + max(_w(l, s_) for l in r.end) for r, x_, s_ in ends)
            hrec = ch['_end_hdr']
            hs = C.label_style(hrec, st0)
            hl = [l.strip() for l in hrec['lines']]
            hy = slot_top - TOP_GAP - len(hl) * _pitch(hs)
            hcx = (xl_ + xr_) / 2
            if side_x:      # the header ends a column gap before the first side column's header (124)
                hcx = min(hcx, side_x[0][0] - COL_GAP - max(_w(l, hs) for l in hl) / 2)
            for l in hl:
                C.text(job, l, hcx, hy, hs, align='c', valign='top', key='endhdr')
                hy += _pitch(hs)
    for r in rows:
        for (a, b, s) in r.parts:
            rec = seg_recs.get(s.get('id'))
            lines = rec['lines'] if rec else (s.get('label') if 'segment' not in labels else None)
            composed = False
            if not lines and not rec and ch.get('_new') and 'segment' not in labels and 'no_segment_labels' not in feats                     and (b - a) > 0 and ctype in ('bar_horizontal_stacked_100', 'bar_horizontal_stacked') and len(r.parts) > 1:
                if ctype == 'bar_horizontal_stacked_100':
                    lines = [C.fmt_pct(b - a, (ch.get('formats') or {}).get('pct'))]      # the share, as the gallery prints
                else:
                    lines = [_fmt_hu(s.get('value') or (b - a), (ch.get('formats') or {}).get('stack_end'))]
                composed = True
            if not lines:
                continue
            if composed and C.block_size(lines, st0)[0] > (X(b) - X(a)) - 2:
                continue                                   # B1: a composed label that does not fit is suppressed
            sty = C.label_style(rec, st0) if rec else st0.but(color=C.text_color(s.get('color')))
            xa, xb = X(a), X(b)
            bw_, bh_ = C.block_size(lines, sty)
            # a label the user gave stays centred in its segment unless it is clearly wider (gallery: 34 '6%' 17.3 pt in an
            # 18.6 pt segment, 76 '$41.4B' 31.7 in 32.0, both inside)
            if bw_ <= (xb - xa) + 2 or not rec:
                C.text_lines(job, lines, (xa + xb) / 2 + _pad(sty), r.y + r.h / 2, sty, align='c', valign='middle', key='seg')
            else:
                # does not fit: right of the bar (the reference tool moves it outside)
                C.text_lines(job, lines, X(max(p[1] for p in r.parts)) + END_GAP + _pad(sty), r.y + r.h / 2,
                             sty.but(color='000000') if sty.color.upper() == 'FFFFFF' else sty, align='l', valign='middle', key='seg')

    # bracket arrows (clustered diff_arrows). Measured on 206 (14 brackets, all within 0.01 pt): the line starts 2.33 pt
    # after the first bar's end label (its ink end = layout origin + pad + advance), runs right to the bracket 18.32 pt
    # after the longer end label, drops to the second bar and comes back to 2.33 pt after that bar's end label, where the
    # arrowhead's tip is 1 w further left; the difference label's layout origin is 3.12 pt right of the bracket.
    if 'bracket_arrow' in pens:
        bp = pens['bracket_arrow']
        groups = {}
        for r in rows:
            groups.setdefault(r.group, []).append(r)

        def end_x(q):
            if not q.parts:
                return X(0.0)
            return X(max(p_[1] for p_ in q.parts)) + END_GAP + _pad(q.end_style or st0) +                 max([_w(l, q.end_style or st0) for l in q.end] + [0])
        for gi, grp in groups.items():
            if len(grp) < 2:
                continue
            a_, b_ = grp[0], grp[-1]
            xa_, xb_ = end_x(a_), end_x(b_)
            xr_ = max(xa_, xb_) + BR_OUT
            ya, yb_ = a_.y + a_.h / 2, b_.y + b_.h / 2
            tip = xb_ + BR_GAP - bp['width_pt']
            # the reference tool arrowhead (as on the column family's difference arrows): 4 w long, 2 w half-width, the shaft ending
            # 1 w behind the tip (206: tip 590.63, base 596.63, half 3.0, shaft end 592.13 for w = 1.5)
            w_ = bp['width_pt']
            C.line(job, [(xa_ + BR_GAP, ya), (xr_, ya), (xr_, yb_), (tip + w_, yb_)], bp, 'bracket')
            C.path(job, [dict(pts=[(tip + 4 * w_, yb_ - 2 * w_), (tip, yb_), (tip + 4 * w_, yb_ + 2 * w_)], closed=True)], bp['color'], key='arrowhead')
        for r, rec in ann_rows:
            if rec.get('_used'):
                continue
            grp = groups.get(r.group) or [r]
            xr_ = max(end_x(q) for q in grp) + BR_OUT
            sa_ = C.label_style(rec, st0)
            C.text(job, rec['lines'][0], xr_ + BR_LABEL + _pad(sa_), (grp[0].y + grp[-1].y + grp[-1].h) / 2,
                   sa_, align='l', valign='middle', key='ann')

    # ---------------- side columns
    for c, (xa, xb) in zip(side, side_x):
        cxm = (xa + xb) / 2
        # numeric cells are centred on the column centre (= header centre) [213, 140, 208]; a column of words
        # (notes, names) is left-aligned with its header [241]
        words = not any(_numeric_like(t_) for t_, _s in c['cells'].values())
        # the reference tool centres the advance on the column centre: the pen lands one pad (1/6 em) right of the advance centre
        ax_, al_ = (xa, 'l') if words else (cxm, 'c')
        for ri, (t_, s) in c['cells'].items():
            if ri < len(rows):
                rr = rows[ri]
                C.text(job, t_, ax_ + (_pad(s) if al_ == 'c' else 0.0), rr.y + rr.h / 2, s, align=al_, valign='middle', key='side')
        hy = slot_top - TOP_GAP - sum(_pitch(s) for _, s in c['header'])
        for t_, s in c['header']:
            C.text(job, t_, ax_ + (_pad(s) if al_ == 'c' else 0.0), hy, s, align=al_, valign='top', key='sidehdr')
            hy += _pitch(s)

    def top_leg_y():
        # top legend row: swatch bottom 2.89 pt above the plot frame (34)
        return slot_top - TOP_LEG_GAP - _leg_sw()

    # ---------------- top band titles
    yy = TOP_TEXT
    plot_mid = (x0 + bars_right) / 2
    title_boxes = []        # (x0, x1, y0, y1) of the axis / chart titles drawn in this band (the ref label keeps clear)
    for lines, sty, kind in title_blocks:
        if kind == 'chart_title' and sub:
            C.text_lines(job, lines, W / 2 + _pad(sty), yy, sty, align='c', valign='top', key='ctitle')
            yy += block_h(lines, sty)
    for lines, sty, kind in title_blocks:
        if kind == 'chart_title' and sub:
            continue
        ytop = slot_top - TOP_GAP - block_h(lines, sty)
        if sub and ctype == 'bar_horizontal' and kind in ('axis_title', 'chart_title') and not diverging:
            # dashboard panels of plain bars: the panel titles are top-aligned with each other and the tallest block
            # ends SUB_TITLE_GAP above the plot (193: 6.75, 198: 7.2, 154: 7.2 pt; the stacked 100 % panels of 218 keep
            # their titles on the plot, gap 0)
            ytop = slot_top - SUB_TITLE_GAP - max([block_h(lines, sty)] + _sibling_title_heights(job, st0))
        if leg_items and leg_mode == 'top':
            # a top legend row sits on the plot; the titles end 4.25 pt above its text (34)
            ytop = min(ytop, top_leg_y() + _leg_sw() / 2 + C.LEG_BASE_K * leg_st.size - C.metrics(leg_st)[1] - 4.25 - block_h(lines, sty))
        if kind in ('axis_title', 'chart_title') and diverging:
            C.text_lines(job, lines, _pad(sty), max(0.0, ytop), sty, align='l', valign='top', key='atitle')
            title_boxes.append((0.0, max([_w(l, sty) for l in lines] + [0.0]), max(0.0, ytop), max(0.0, ytop) + block_h(lines, sty)))
        elif kind in ('axis_title', 'chart_title'):
            # axis title above the bars: left-aligned, layout origin 0.6 pt right of the bar start [8 charts]
            C.text_lines(job, lines, x0 + 0.6 + _pad(sty), ytop, sty, align='l', valign='top', key='atitle')
            title_boxes.append((x0 + 0.6, x0 + 0.6 + max([_w(l, sty) for l in lines] + [0.0]), ytop, ytop + block_h(lines, sty)))
        elif ref_ann is not None and ref_x is not None and lines is ref_ann['lines']:
            cx = ref_x
            if ref_ann.get('value') is not None:
                # new data: the label stays inside the chart box (left of a side column) and clear of the axis title:
                # centred over the line when there is room, else moved in from the edge; on the axis title's row it
                # goes one row up (still over the line), or right of the title when the box has no room above
                hw = max([_w(l, sty) for l in lines] + [0.0]) / 2.0
                bh_ = block_h(lines, sty)
                right_lim = (side_x[0][0] - 12.0) if side_x else W - 2.0
                cx = max(hw + 2.0, min(cx, right_lim - hw))
                ytop = max(0.0, ytop - 2.0)    # 2 pt clear of its line's top; never above the chart box (slot_top)
                for bx0, bx1, by0, by1 in title_boxes:
                    if cx - hw < bx1 + 6.0 and bx0 - 6.0 < cx + hw and ytop < by1 and by0 < ytop + bh_:
                        if by0 - bh_ >= 0.0:
                            ytop = by0 - bh_
                        else:
                            cx = min(bx1 + 6.0 + hw, right_lim - hw)
            C.text_lines(job, lines, cx + _pad(sty), ytop, sty, align='c', valign='top', key='atitle')
        elif ref_ann is not None and lines is ref_ann['lines'] and ref_ann.get('value') is not None:
            continue                  # new data: its line is off the value scale and not drawn, so no label either
        else:
            C.text_lines(job, lines, plot_mid + _pad(sty), ytop, sty, align='c', valign='top', key='atitle')

    # ---------------- legend
    if leg_items:
        if leg_mode in ('top', 'row'):
            lw = _legend_row_width(leg_items, leg_st)
            # centred over the plot (x0 .. plot right); with a side column the plot right is ~88.5 pt from the box
            # right [212, 213: centres 332.7 / 326.1 = (x0 + W - 88.5) / 2 within 0.5 pt]
            pr = (W - 88.5) if side else bars_right
            ly = top_leg_y() if leg_mode == 'top' else slot_bottom + LEG_ROW_GAP + bot
            lx0 = max(0.0, (x0 + pr) / 2 - lw / 2)
            if diverging:              # centred on the centre line
                lx0 = max(0.0, min(W - lw - 2.0, X(0.0) - lw / 2))
            if sub:       # dashboard sub-charts: the legend row starts at the bar start [218: 57.0 / 5.0, 262]
                lx0 = max(3.0, min(x0 + 0.6, W - 3.0 - lw))
            _legend_row(job, lx0, ly, leg_items, leg_st)
        elif leg_right is not None:
            _legend_col(job, leg_right, slot_top + 7.0, leg_items, leg_st)
        else:
            lw, lh = _legend_size(leg_items, leg_st)
            # bottom right inside the plot, clear of the bars in the rows it covers
            lx = bars_right - lw
            ly = slot_bottom - lh - 2.0
            covered = [r for r in rows if r.y + r.h > ly]
            need = max([X(max(p[1] for p in r.parts)) + END_GAP + _pad(st0) + max([_w(l, st0) for l in r.end] + [0]) + 12
                        for r in covered if r.parts] + [0])
            lx = max(lx, min(need, W - lw - 2))
            if ref_ann is not None and ref_ann.get('value') is not None and ref_x is not None and lx - 6.0 < ref_x < lx + lw + 6.0:
                # new data: the reference line would run through the legend: the legend moves left of the line when
                # the bars leave room, else right of it
                lx = ref_x - 6.0 - lw if ref_x - 6.0 - lw >= need else min(ref_x + 6.0, W - lw - 2)
            _legend_col(job, lx, ly, leg_items, leg_st)

    # ---------------- new data: the reference line last, with a gap at every string it would cross (end labels, the legend)
    if ref_late:
        xv_, y0_, y1_, rp_ = ref_late
        C.line_clear_of_text(job, (xv_, y0_), (xv_, y1_), rp_, 'ref')
