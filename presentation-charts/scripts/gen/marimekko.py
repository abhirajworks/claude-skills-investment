"""src/gen/marimekko.py - Generate builder for the marimekko family (types: marimekko).

build(prs, job) draws one marimekko from a gen_data chart record (B0 stacks + B1 labels) with common.py primitives.
plan(chart, W, H, slide, k) does all the geometry and returns the op list, so positions can be checked without a render.

Placement rules, measured on the 66 gallery marimekkos with the true plot box (gen_status/marimekko.md, round 1):
  * plot box: plot_box(): the user's options.plot_area {L,T,R,B,unit:'pt'} (ADR-0022, resolved by layout.compute), the
    legacy {left,top,right,bottom} box fractions, else the shared frame prediction layout.compute (ADR-0021)
  * column widths proportional to stack width (value); segments bottom-up in the given order, height = share of the stack
  * separators: every segment edge in the separator pen (white), plus one stepped polyline along the stack tops and down
    the right edge (black when silhouette_outline is on, else the separator pen)
  * a centred label is centred by its GDI+ layout box: pen centre = anchor x + size/6
  * segment label: block centred in the segment, one-line baseline = centre + SEG_K[face] x size, pitch = line_pitch
    (rotated -90 labels: baseline column at centre + SEG_K x size along the text's down axis)
  * column total: last line's text box bottom 2.5 pt above the plot (ADR-0015 origin gap, k_rows 0)
  * category: first layout top 2.5 pt below the plot, one line per given line
  * tick label: pen right TICK_GAP[face,size] left of the plot, baseline = tick + VK x size; tick marks 3.36 pt outside
  * grand total: block centred in the right margin by its widest line, lines left-aligned, last box bottom on the plot top
  * axis title (top): pen at the box left edge, text bottom 23 pt above the plot (the gallery's mode)
  * data rows: last row baseline 11 pt above the box bottom, pitch 1.65 x size; cells centred under their stack,
    captions at the box left edge
  * side column: cells right-aligned in the right margin, baseline on their segment's centre line
"""
import os, sys
import copy as _copy
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import stacked_column_gdi as C            # noqa: E402
import layout as LY            # noqa: E402  (shared plot frame, ADR-0021)
import marimekko_palette as MP  # noqa: E402  (new-data series colours, no repeats up to 35 series)
import marimekko_nudge as MN    # noqa: E402  (crowded category blocks pushed apart)

FAMILY = 'marimekko'
TYPES = {'marimekko'}

SEG_K = {'ARIAL': 0.347, 'CALIBRI': 0.342, 'CENTURY GOTHIC': 0.376, 'VERDANA': 0.398}
TICK_GAP = {('ARIAL', 8): 3.0, ('ARIAL', 9): 3.74, ('ARIAL', 10): 3.25, ('ARIAL', 11): 2.9, ('ARIAL', 12): 2.87,
            ('CALIBRI', 9): 3.4, ('CALIBRI', 10): 3.06, ('CALIBRI', 11): 2.9,
            ('CENTURY GOTHIC', 9): 3.41, ('CENTURY GOTHIC', 10): 3.06, ('CENTURY GOTHIC', 11): 2.9,
            ('CENTURY GOTHIC', 12): 2.73, ('VERDANA', 9): 3.42, ('VERDANA', 10): 3.44}
TICK_LEN = 3.36
WHITE_TICKS = True
WHITE_TICK_LEN = 4.13     # tick marks drawn in the separator pen when the 'tick marks' setting is off (33, 52)
TICK_DY = 0.17         # tick labels/marks sit 0.17 pt below the nominal value position (all 45 charts with marks)


def tick_gap(st, marks, tlen=None):
    """pen right end of a tick label left of the plot.
    With marks: 1.42 x tick length - (0.16 x size + 0.1) (45 charts, residual <= 0.05 pt; tick length 3.35 pt unless
    the picture was scaled). Without marks: 2.4 - 0.25 x size (13 charts, +-1 pt: a per-chart setting)."""
    if marks:
        return 1.42 * (tlen or TICK_LEN) - 0.16 * st.size - 0.1
    return 2.4 - 0.25 * st.size
def tick_dy_face(st):
    """tick-label baseline correction per face (pt, upward), on top of common.VK (fitted on the 58 gallery charts with
    ticks: Calibri 0.52 @10 / 0.56 @11, Century Gothic 0.36..0.43 @9..12, Verdana 0.46 @9 / 0.49 @10, Arial 0)."""
    f, s = st.face.upper(), st.size
    return {'CALIBRI': 0.12 + 0.04 * s, 'CENTURY GOTHIC': 0.18 + 0.02 * s, 'VERDANA': 0.19 + 0.03 * s}.get(f, 0.0)


def tot_dy_face(st):
    """column-total baseline correction (pt, upward): Calibri sits 0.17 @9 / 0.19 @10 / 0.20 @11 higher (6 charts)."""
    return 0.019 * st.size if st.face.upper() == 'CALIBRI' else 0.0


XTICK_LEN = 3.64       # width axis (278): tick marks below the plot
XTICK_TOP = 5.13       # width axis labels: layout top below the plot (278)
XROW_GAP = 0.59        # extra gap between the width-axis labels and the category rows

TOT_GAP = 2.5          # column total text-box bottom above the plot
CAT_GAP = C.CAT_TOP_GAP
TITLE_GAP = 23.04      # axis title text-box bottom above the plot (gallery templates: 6 37 73 75 84 91 97 106 125 162)
TITLE_GAP_DEFAULT = 19.21  # Arial 10 / 12 templates (24 108 250 278; 164 20.1, 207 22.9)
ROW_GAP_K = 0.8        # first data-row text top 0.8 x size below the deepest category line (median of 16 gallery
                       # charts; the spread is 0 to 22 pt: the author drags the rows, so this is the default only)
ROW_PITCH_K = 1.65


# ------------------------------------------------------------------------------------------------ helpers
def sty(rec, default):
    st = C.label_style(rec, default)
    st.angle = float(((rec or {}).get('style') or {}).get('angle_deg') or 0.0)
    return st


def lp(st):
    """line pitch of a multi-line block: ascent + descent; Calibri blocks are 0.0185 x size wider (2-line labels on 6, 27,
    33, 37, 53 split +-0.2 pt symmetrically at 9-11 pt)."""
    return C.line_pitch(st) + (0.0185 * st.size if st.face.upper() == 'CALIBRI' else 0.0)


def pad(st):
    return C.metrics(st)[0]


def asc(st):
    return C.metrics(st)[1]


def desc(st):
    return C.metrics(st)[2]


def seg_k(st):
    return SEG_K.get(st.face.upper(), 0.35)


def wd(s, st):
    return C.text_width(s, st)


class Plan:
    def __init__(self, W=None, H=None):
        self.ops = []
        self.W, self.H = W, H

    def rect(self, r, fill, key):
        self.ops.append(('rect', r, fill, key))

    def line(self, pts, pen, key):
        self.ops.append(('line', [tuple(p) for p in pts], pen, key))

    def text(self, s, x, base, st, align='l', role='', target=None, key=None):
        """x: pen start (l), pen centre (c) or pen end (r); base: baseline (unrotated frame of the string)."""
        if s is None or not str(s).strip():
            return
        if self.H and align != 'rot':
            # never draw outside the chart box: below it sits the source box (S5), above it the subtitle
            base = min(base, self.H - desc(st))
            base = max(base, asc(st))
        self.ops.append(('text', s, x, base, st, align, getattr(st, 'angle', 0.0), key or role, role, target))

    def centred_lines(self, lines, cx, top_or_base, st, role, target=None, from_top=True, pitch=None):
        """lines centred on cx (layout-box centre); from_top: first layout top at top_or_base, else last baseline."""
        p = pitch or lp(st)
        n = len(lines)
        b0 = top_or_base + asc(st) if from_top else top_or_base - (n - 1) * p
        for i, l in enumerate(lines):
            self.text(l, cx + pad(st), b0 + i * p, st, 'c', role, target)


TITLE_ALIGN_MIN = 3.0   # a tick column that starts closer than this to the box edge: the title sits at the box edge


def title_x(P, ast):
    """pen start of the top axis title. Measured on the 22 gallery marimekkos with a top title and a value axis:
    Arial / Calibri templates left-align the title with the widest tick label (6, 24, 37, 59, 108, 125, 164, 250, 271:
    exact); when that label starts within 3 pt of the box edge the title sits on the edge (52, 215, 278). Century Gothic
    and Verdana templates put it on the box edge (75, 91, 97, 106, 114, 117, 121, 153, 162; one exception: 73)."""
    tl = getattr(P, 'tick_left', None)
    if tl is None or ast.face.upper() in ('CENTURY GOTHIC', 'VERDANA') or tl < TITLE_ALIGN_MIN:
        return pad(ast)
    return tl + pad(ast)


VTITLE_START_K = 0.6036


def vertical_title(P, rec, ast):
    """a value-axis title rotated -90 (reading upwards) left of the tick labels, centred on the plot height (159; the
    gallery types it as series_start_label or axis_title). Its glyph box ends 1.05 pt left of the widest tick label."""
    x0, y0, x1, y1 = P.plot
    right = (P.tick_left if P.tick_left is not None else x0) - 1.05
    lines = [l for l in rec['lines'] if str(l).strip()]
    p = lp(ast)
    n = len(lines)
    H = P.H or (y1 + 40.0)
    for j, l in enumerate(lines):
        bx = right - desc(ast) - (n - 1 - j) * p
        rs = _copy.copy(ast); rs.angle = -90.0
        w = wd(l, ast)
        # the gallery's two vertical titles (105, 159: plots of different heights) both start (bottom end of the text)
        # at 60.4 % of the chart box height; a title that would leave the plot height is centred on the plot instead
        start = VTITLE_START_K * H
        if start > y1 or start - w < y0 - 4.0:
            start = (y0 + y1) / 2 + w / 2
        P.text(l, bx, start - pad(ast), rs, 'rot', 'axis_title')


def pen_of(ch, role):
    for p in ch.get('pens') or []:
        if p.get('role') == role:
            return dict(color=p['color'], width_pt=p['width_pt'], dash=p.get('dash') or 'solid',
                        dash_pattern=p.get('dash_pattern'), count=p.get('count', 1))
    return None


# ------------------------------------------------------------------------------------------------ geometry
import re as _re
_NUMTXT = _re.compile(r'\s*\(?\s*[$â‚¬Â£]?\s*(\d[\d,]*(?:\.\d+)?)\s*[A-Za-z%]{0,4}\s*\)?\s*(?:\([^)]*\))?\s*')
_ABS = _re.compile(r'(?<![\d.])([$â‚¬Â£]?)(\d[\d,]*(?:\.\d+)?)\s*([KMBT]?)(?![\d.]*\s*%)')


def _abs_value(lines, unit=None):
    """first absolute (non-%) number in a label, e.g. 'Australia $11M (2%)' -> 11.0. unit = (prefix, suffix) the
    number must carry (the format of the chart's printed totals), so names like '3M Co.' are not read as values."""
    for l in lines or []:
        for m in _ABS.finditer(l):
            if unit is not None and (m.group(1), m.group(3)) != unit:
                continue
            if m.group(1) or m.group(3) or unit is not None:
                return float(m.group(2).replace(',', ''))
    return None


def _unit(text):
    m = _ABS.search(text or '')
    return (m.group(1), m.group(3)) if m else None


def stack_widths(ch):
    """Column widths. gen_data `width` is right when the stack total is known (total_label_value); otherwise it is the
    sum of the segment values, which on charts labelled in % is 100 for every stack (a gen_data gap, see
    gen_status/marimekko.md). Recovery, in order: the printed total ('64%' on slide 4), an absolute segment label over its
    share ('Australia $11M' on 256), the grand total minus the known stacks, else the given width."""
    stacks = ch.get('stacks') or []
    ws = ch.get('_width_share')
    if ws and len(ws) == len(stacks):
        return list(ws)
    if all(s.get('width_share') is not None for s in stacks) and stacks:
        return [float(s['width_share']) for s in stacks]
    known, unit = [], None
    for s in stacks:
        if s.get('total_label_value') is not None:
            known.append(float(s['total_label_value']))
            unit = unit or _unit(' '.join(s.get('total') or []))
            continue
        tt = ' '.join(s.get('total') or [])
        t = None
        m = _NUMTXT.fullmatch(tt)
        if m:
            t = float(m.group(1).replace(',', ''))
        if t is not None and t > 0:
            known.append(t)
            unit = unit or _unit(' '.join(s.get('total') or []))
            continue
        known.append(None)
    if all(k is None for k in known):
        # a %-of-total data row (pct_of_total_row: '33%' under each column, summing to ~100) gives the widths
        by_stack = {}
        for rec in (ch.get('labels') or {}).get('data_row_cell') or []:
            a = rec.get('anchor') or {}
            t = ' '.join(rec.get('lines') or [])
            sid = a.get('stack') or rec.get('target')
            if (a.get('row') or 0) == 0 and sid and t.strip().endswith('%') and sid not in by_stack:
                v = C.parse_value(t.strip().rstrip('%'))
                if v is not None:
                    by_stack[sid] = v
        vals = [by_stack.get(s['id']) for s in stacks]
        if all(v is not None and v > 0 for v in vals) and 90 <= sum(vals) <= 110:
            return vals
        return [s.get('width') for s in stacks]
    for i, s in enumerate(stacks):
        if known[i] is None and unit:
            for g in s.get('segments') or []:
                v = _abs_value(g.get('label'), unit)
                if v is not None and g.get('share'):
                    known[i] = v / g['share']; break
    miss = [i for i, k in enumerate(known) if k is None]
    if miss:
        gt = None
        for rec in (ch.get('labels') or {}).get('grand_total') or []:
            gt = _abs_value(rec.get('lines'), unit) if unit else C.parse_value(rec['lines'][-1])
        rest = (gt - sum(k for k in known if k is not None)) if gt else None
        for i in miss:
            known[i] = max(rest / len(miss), 0.0) if rest and rest > 0 else stacks[i].get('width')
    return known


def stack_geometry(ch, plot):
    """B0 -> rects. Width proportional to stack width (else total value), heights = share of the stack."""
    x0, y0, x1, y1 = plot
    stacks = ch.get('stacks') or []
    widths = stack_widths(ch)
    vals = []
    for s, w_given in zip(stacks, widths):
        segs = s.get('segments') or []
        w = w_given
        v = [g.get('value') for g in segs]
        if any(x is None for x in v):
            sh = [g.get('share') for g in segs]
            if all(x is not None for x in sh) and w:
                v = [x * w for x in sh]
            else:
                known = sum(x for x in v if x is not None)
                miss = [i for i, x in enumerate(v) if x is None]
                rest = max((w or known) - known, 0.0)
                v = [x if x is not None else rest / max(len(miss), 1) for x in v]
        if not w:
            w = sum(v) or 1.0
        vals.append((w, v))
    tot_w = sum(w for w, _ in vals) or 1.0
    # column x / width: the shared layout's slots (ADR-0022: the user's bar_gap / cluster_gap, a gap_columns break)
    # from the given stack widths; own proportional split when a width is missing (new data without `width`)
    slots = None
    if stacks and all((s.get('width') or 0) > 0 for s in stacks):
        sl, _g, _p = LY.compute_slots(ch, x0, x1 - x0)
        if len(sl) == len(stacks):
            slots = sl
    elif stacks:
        sl, _g, _p = LY.compute_slots(dict(ch, stacks=[dict(s, width=w) for s, (w, _) in zip(stacks, vals)]), x0, x1 - x0)
        if len(sl) == len(stacks):
            slots = sl
    out = []
    x = x0
    H = y1 - y0
    for k, (s, (w, v)) in enumerate(zip(stacks, vals)):
        sw = (x1 - x0) * w / tot_w
        if slots:
            x, sw = slots[k]
        tot = sum(v) or 1.0
        yb = y1
        segs = []
        for g, gv in zip(s.get('segments') or [], v):
            h = H * gv / tot
            segs.append(dict(id=g['id'], rect=(x, yb - h, sw, h), fill=(g.get('color') or 'CAC8C8').upper(), seg=g))
            yb -= h
        out.append(dict(id=s['id'], rect=(x, y0, sw, H), segs=segs, stack=s))
        x += sw
    return out


def furniture_needs(ch, W, H, st):
    L = ch.get('labels') or {}
    need = dict(left_pt=0.0, right_pt=0.0, top_pt=0.0, bottom_pt=0.0, face=st.face.upper(), size=st.size)
    ticks = [t for t in (ch.get('value_axis') or {}).get('ticks', []) if t.get('text')]
    tst = sty((L.get('axis_tick') or [None])[0], st)
    if ticks:
        need['left_pt'] = max(wd(t['text'], tst) for t in ticks) + tick_gap(tst, bool(pen_of(ch, 'tick'))) + pad(tst)
    tops = L.get('stack_top') or []
    if tops:
        s2 = sty(tops[0], st)
        n = max(len(r['lines']) for r in tops)
        need['top_pt'] = TOT_GAP + n * lp(s2) + 2
    gt = L.get('grand_total') or []
    if gt:
        g = gt[0]; s2 = sty(g, st)
        need['right_pt'] = max(wd(l, s2) for l in g['lines']) + 2 * pad(s2) + 6
        need['top_pt'] = max(need['top_pt'], len(g['lines']) * lp(s2) + 4)
    side = L.get('side_column_cell') or []
    if side:
        s2 = sty(side[0], st)
        need['right_pt'] = max(need['right_pt'], max(wd(' '.join(r['lines']), s2) for r in side) + 12)
    ends = L.get('series_end_label') or []
    if ends:
        s2 = sty(ends[0], st)
        need['right_pt'] = max(need['right_pt'], max(wd(l, s2) for r in ends for l in r['lines']) + 10)
    cats = L.get('category') or []
    need['cat_lines'] = max([len(r['lines']) for r in cats] or [1])
    need['cat_rotated'] = any(abs(sty(r, st).angle) > 0.5 for r in cats)
    if cats:
        s2 = sty(cats[0], st)
        need['bottom_pt'] = CAT_GAP + need['cat_lines'] * lp(s2) + 2
    need['rows_below'] = bool(L.get('data_row_cell'))
    need['axis_title_top'] = any(abs(sty(r, st).angle) < 0.5 and len(r['lines']) == 1 for r in L.get('axis_title') or [])
    return need


def plot_box(ch, W, H):
    """(x0, y0, x1, y1) of the plot in chart pt.
    1. options.plot_area = {left, top, right, bottom}: legacy form, edge positions as fractions of the chart box;
    2. else the shared frame layout.compute: the user's options.plot_area {L,T,R,B,unit:'pt'} (ADR-0022) used exactly,
       a template name ('mekko_default', 'compact', 'fill') or {L,T,R,B} inset fractions, or the prediction (ADR-0021)."""
    pa = (ch.get('options') or {}).get('plot_area')
    if isinstance(pa, dict) and all(pa.get(e) is not None for e in ('left', 'top', 'right', 'bottom')):
        return pa['left'] * W, pa['top'] * H, pa['right'] * W, pa['bottom'] * H
    lay = LY.compute(ch, box_pt=(W, H))
    x, y, w, h = lay.plot
    y1 = y + h
    opts = ch.get('options') or {}
    if ch.get('_cat_band') and not lay.given.get('plot_area'):
        # new data, predicted frame: the category band fit_categories needs (wrapped or rotated names, a bottom legend
        # under them) is kept free under the plot. A frame the user gave is never moved (ADR-0022).
        y1 = min(y1, H - ch['_cat_band'])
    # (round 3) the old workaround that lifted a MEASURED frame with a width axis (settings_source branch, critic F4)
    # is gone: a given plot_area is used exactly (ADR-0022); the frame of 112 / 278 is an extract_data request.
    return x, y, x + w, y1


# ------------------------------------------------------------------------------------------------ plan
_VALUE_LINE = _re.compile(r'^\(?[-+\u2212]?[$\u20ac\u00a3\ufffd]?\s*\d[\d,]*(\.\d+)?\s*[%MBKT]?\)?$')


def split_merged_tops(ch):
    """labels with the leader labels of thin top segments split out of their column total.
    A column-total record whose lines above the value line hold words ('Clone Wars' over '$10.8B' on 52; 'Charles Ergen
    $15B' over '$547B' on 69; 'Other 36,117' over '1,073,872' on 112; 'TNT' / 'Other' over a total on 156) is the
    gallery's stack of elbow-leader labels of the column's thin top segments, printed above the total: each word line
    becomes a `free` label tied to one UNLABELLED segment of that stack (the one whose series name starts the line,
    else the next unlabelled segment from the top), drawn with an elbow leader; the value line stays the total.
    A record with no value line whose text is the series name of an unlabelled segment (71 'Latin' / 'America') is that
    segment's leader label. Lines are matched top line -> top segment, and only when every word line finds a segment
    (critic r3 F2: leaders were missing on 37, 52, 69, 112, 153, 156, 164, 223)."""
    L = dict(ch.get('labels') or {})
    # a free value next to a column that has no total IS that column's total (19: '$140B' over C.I.S.)
    have_top = {r.get('target') for r in L.get('stack_top') or []}
    ids_ = {s.get('id') for s in ch.get('stacks') or []}
    moved = []
    for r in L.get('free') or []:
        ns = (r.get('anchor') or {}).get('near_stack')
        if ns in ids_ and ns not in have_top and len(r.get('lines') or []) == 1 and \
                _VALUE_LINE.match(' '.join(str(r['lines'][0]).split())) and not (r.get('anchor') or {}).get('segment'):
            moved.append(r)
            have_top.add(ns)
    if moved:
        L['free'] = [r for r in L.get('free') or [] if r not in moved]
        L['stack_top'] = list(L.get('stack_top') or []) + [dict(r, target=r['anchor']['near_stack']) for r in moved]
    tops = L.get('stack_top') or []
    if not tops:
        return L
    labelled = {r.get('target') for r in L.get('segment') or []}
    stacks = {s.get('id'): s for s in ch.get('stacks') or []}
    new_tops, extra = [], []
    norm = lambda t: ' '.join(str(t or '').split())
    for rec in tops:
        s = stacks.get(rec.get('target'))
        lines = list(rec.get('lines') or [])
        if not s or not lines:
            new_tops.append(rec)
            continue
        free_segs = [g for g in reversed(s.get('segments') or [])
                     if g.get('id') not in labelled and not g.get('label')]
        has_val = bool(_VALUE_LINE.match(norm(lines[-1])))
        words = lines[:-1] if has_val else []
        # no value line, every line a name with its number (223: 'West Virginia 0.4%' / 'Mississippi 0.5%' over a
        # column that prints no total): every line is a leader label
        label_like = lambda l: any(c.isalpha() for c in str(l)) and any(c.isdigit() for c in str(l))
        if not has_val and all(label_like(l) for l in lines) and len(lines) <= len(free_segs):
            words, has_val = list(lines), True
            lines = lines + ['']
        if not has_val:
            whole = norm(' '.join(lines))
            g = next((g for g in free_segs if norm(g.get('series')) == whole), None)
            if g is not None and any(c.isalpha() for c in whole):
                extra.append(dict(target=None, lines=lines, style=rec.get('style'),
                                  anchor=dict(near_stack=s['id'], segment=g['id'])))
                continue
            new_tops.append(rec)
            continue
        if not words or not all(any(c.isalpha() for c in str(l)) for l in words) or len(words) > len(free_segs):
            new_tops.append(rec)
            continue
        used, pairs = set(), []
        for l in words:
            t = norm(l)
            g = next((g for g in free_segs if g['id'] not in used and norm(g.get('series'))
                      and not str(g.get('series')).startswith('#') and (t + ' ').startswith(norm(g.get('series')) + ' ')), None)
            pairs.append([l, g])
            if g is not None:
                used.add(g['id'])
        rest = [g for g in free_segs if g['id'] not in used]
        for pr in pairs:
            if pr[1] is None:
                pr[1] = rest.pop(0) if rest else None
        if any(g is None for _, g in pairs):
            new_tops.append(rec)
            continue
        # top line first, like the other free labels (ends_plan plans free labels bottom-up, in reverse order)
        for l, g in pairs:
            extra.append(dict(target=None, lines=[l], style=rec.get('style'),
                              anchor=dict(near_stack=s['id'], segment=g['id'])))
        if norm(lines[-1]):
            new_tops.append(dict(rec, lines=lines[-1:]))
    if extra:
        L['stack_top'] = new_tops
        L['free'] = list(L.get('free') or []) + extra
    return L


def plan(ch, W, H, slide=None, k=0):
    st = C.TextStyle(face=((ch.get('style') or {}).get('font') or 'ARIAL').upper(),
                     size=float((ch.get('style') or {}).get('label_pt') or 10))
    st.angle = 0.0
    L = split_merged_tops(ch)
    need = furniture_needs(ch, W, H, st)
    plot = plot_box(ch, W, H)
    x0, y0, x1, y1 = plot
    P = Plan(W, H)
    P.plot = plot
    P.slide, P.k = slide, k
    P.pens = ch.get('pens') or []
    P.tick_left = None
    geo = stack_geometry(ch, plot)
    segrect = {g['id']: g for s in geo for g in s['segs']}
    stackrect = {s['id']: s for s in geo}

    # ---- segments
    for s in geo:
        for g in s['segs']:
            x, y, w, h = g['rect']
            if g['seg'].get('hairline'):
                P.line([(x, y + h / 2), (x + w, y + h / 2)], dict(color=g['fill'], width_pt=1.0), 'hair')
            else:
                P.rect(g['rect'], g['fill'], g['id'])
    # ---- separators: every segment edge, then the stepped outline
    sep = pen_of(ch, 'separator') or dict(color='FFFFFF', width_pt=(ch.get('style') or {}).get('separator_width_pt')
                                          or C.separator_width(H), dash='solid')
    for s in geo:
        sx, sy, sw, sh = s['rect']
        P.line([(sx, y0), (sx, y1)], sep, 'sep')
        P.line([(sx + sw, y0), (sx + sw, y1)], sep, 'sep')
        for g in s['segs']:
            x, y, w, h = g['rect']
            P.line([(x, y), (x + w, y)], sep, 'sep')
        P.line([(sx, y1), (sx + sw, y1)], sep, 'sep')
    sil = pen_of(ch, 'silhouette_outline') or sep
    pts = []
    for s in geo:
        sx, sy, sw, sh = s['rect']
        pts += [(sx, sy), (sx + sw, sy)]
    if pts:
        pts.append((pts[-1][0], y1))
        P.line(pts, sil, 'silhouette')

    # ---- value axis
    va = ch.get('value_axis') or {}
    ticks = []
    for t in va.get('ticks', []):
        if not t.get('text'):
            continue
        v = t.get('value') if t.get('value') is not None else C.parse_value(t['text'].replace('%', ''))
        if v is not None:
            ticks.append(dict(text=t['text'], value=v))
    tick_recs = L.get('axis_tick') or []
    tst = sty(tick_recs[0] if tick_recs else None, st)
    axp = pen_of(ch, 'axis')
    tkp = pen_of(ch, 'tick')
    sep_pen = pen_of(ch, 'separator')
    if ticks:
        v0, v1 = min(t['value'] for t in ticks), max(t['value'] for t in ticks)
        sc = C.Scale(v0, v1, y1, y0)
        tlen = (((ch.get('options') or {}).get('value_axis_y') or [{}])[0] or {}).get('tick_len_pt') \
            or TICK_LEN
        gap = tick_gap(tst, bool(tkp), tlen)
        for t in ticks:
            py = sc(t['value'])
            P.text(t['text'], x0 - gap, py + TICK_DY + C.VK.get(tst.face, 0.35) * tst.size - tick_dy_face(tst), tst,
                   'r', 'axis_tick')
            if tkp:
                P.line([(x0, py), (x0 - tlen, py)], tkp, 'tick')
            elif WHITE_TICKS and sep_pen is not None and (((ch.get('options') or {}).get('value_axis_y') or [{}])[0] or {}).get('ticks') is False:
                # the chart setting 'tick marks: off' (value_axis_y.ticks False): gallery still draws the marks, in the
                # separator pen (white, so invisible on the page): 33, 52 (6 marks each)
                P.line([(x0, py), (x0 - WHITE_TICK_LEN, py)], sep_pen, 'tick')
        # layout-box left of the widest tick label (the axis title aligns to it, title_x)
        P.tick_left = min(x0 - gap - wd(t['text'], tst) - pad(tst) for t in ticks)
    # ---- cumulative-width axis along the bottom (value_axis_x, meaning column_width: 278)
    xrow = 0.0
    vax = ((ch.get('options') or {}).get('value_axis_x') or [None])[0]
    if isinstance(vax, dict) and vax.get('values'):
        xt = [(t, C.parse_value(str(t).replace('%', ''))) for t in vax['values']]
        xt = [(t, v) for t, v in xt if v is not None]
        if len(xt) >= 2:
            a, b = min(v for _, v in xt), max(v for _, v in xt)
            xst = tst
            for t, v in xt:
                px = x0 + (x1 - x0) * (v - a) / ((b - a) or 1)
                if tkp and vax.get('ticks', True):
                    P.line([(px, y1), (px, y1 + XTICK_LEN)], tkp, 'tick')
                P.text(t, px + pad(xst), y1 + XTICK_TOP + asc(xst), xst, 'c', 'axis_tick')
            xrow = XTICK_TOP + lp(xst) - CAT_GAP + XROW_GAP
    P.xrow = xrow
    ref_line_plan(P, ch, L, plot, ticks)
    if axp:
        # both axis lines (left and bottom) when the chart setting options.axis_line.count is 2 (a gallery chart setting,
        # filled by extract_data for gallery charts, default 2 for new data); never from a stroke count of the original
        if int(((ch.get('options') or {}).get('axis_line') or {}).get('count') or 1) >= 2:
            P.line([(x0, y1), (x1, y1)], axp, 'axis')
        P.line([(x0, y0), (x0, y1)], axp, 'axis')

    # ---- segment labels
    top_seg = {s['id']: s['segs'][-1] for s in geo if s['segs']}
    late_free = []
    for rec in L.get('segment') or []:
        g = segrect.get(rec.get('target'))
        if not g:
            continue
        lst = sty(rec, st)
        if rec.get('auto') and not C.fits_inside(g['rect'], rec['lines'], lst):
            # auto label (new data): name and % on two lines, else the bare %, else suppressed (ADR-0006)
            parts = rec['lines'][0].rsplit(' ', 1)
            pct = [C.fmt_pct(g['seg'].get('share') or 0)]
            if len(parts) == 2 and C.fits_inside(g['rect'], parts, lst):
                seg_label(P, g, parts, lst, plot)
            elif C.fits_inside(g['rect'], pct, lst):
                seg_label(P, g, pct, lst, plot)
                P.names_dropped = True       # the colour alone names this series now: build() adds a legend (F5)
            elif g is top_seg.get(g['id'].rsplit('_', 1)[0]) and g['rect'][3] > 0.2 and \
                    g['rect'][2] >= wd(rec['lines'][0], lst) + LEADER_RUN + 3.0:
                # a thin TOP segment: the gallery's elbow-leader label one row above the column total (37, 112, 278);
                # only over a column that holds it, and only where that row is free (else left out, B1)
                sid = g['id'].rsplit('_', 1)[0]
                # (printed on the white page: black, whatever colour the inside label had - critic r3: a white label
                # left an orphan-looking leader)
                late_free.append(dict(target=None, lines=[rec['lines'][0]], _late=True,
                                      style=dict(rec.get('style') or {}, color='000000'),
                                      anchor=dict(near_stack=sid, segment=g['id'])))
            continue
        seg_label(P, g, rec['lines'], lst, plot)

    # ---- column totals
    tot_keep, tot_size = None, None
    if ch.get('_auto_labels'):
        # NEW data (critic r3 F5: totals in two rows could not be matched to their columns): ONE row, every total
        # centred on its own column; the row is set 1 or 2 pt smaller (not under 8 pt) when that makes them all fit;
        # otherwise the totals of the widest columns are kept and a total that would touch a kept one is left out
        # with a note (its value stays in the grand total)
        recs_ = [(rec, stackrect[rec['target']]) for rec in L.get('stack_top') or [] if stackrect.get(rec.get('target'))]
        base_st = sty(recs_[0][0], st) if recs_ else st
        for sz in [base_st.size] + [v for v in (base_st.size - 1, base_st.size - 2) if v >= CAT_MIN_PT]:
            t_st = C.TextStyle(face=base_st.face, size=sz)
            iv = []
            for rec, s in recs_:
                half = max(wd(l, t_st) for l in rec['lines']) / 2.0
                tcx = min(s['rect'][0] + s['rect'][2] / 2, x1 - half - 6.0)
                iv.append((rec, s, tcx - half, tcx + half))
            keep, taken = set(), []
            for rec, s, a, b in sorted(iv, key=lambda t: -t[1]['rect'][2]):
                if all(b + 2.0 <= u or a >= v + 2.0 for u, v in taken):
                    taken.append((a, b)); keep.add(id(rec))
            if tot_keep is None or len(keep) > len(tot_keep):
                tot_keep, tot_size = keep, sz          # a smaller size only when it keeps more totals
            if len(keep) == len(recs_):
                break
        for rec, s in recs_:
            if id(rec) not in tot_keep:
                sys.stderr.write('marimekko: note: total %r of %s left out (no room over its narrow column)\n'
                                 % (' '.join(rec['lines']), s['id']))
    # gallery records: totals over narrow neighbouring columns are pushed apart on their one row (19: '$350B $170B
    # $140B' over Latin America, Africa, C.I.S.), the marimekko_nudge rule the category row uses; never moved more than
    # half their own width past their column
    nudged = {}
    if tot_keep is None:
        tl = [(rec, stackrect[rec['target']]) for rec in L.get('stack_top') or [] if stackrect.get(rec.get('target'))]
        tl.sort(key=lambda t: t[1]['rect'][0])
        if len(tl) >= 2:
            bl = []
            for rec, s in tl:
                ts_ = sty(rec, st)
                bl.append(dict(nat=s['rect'][0] + s['rect'][2] / 2, col=s['rect'][2],
                               rows=[(i * lp(ts_), wd(l, ts_)) for i, l in enumerate(rec['lines'][::-1])]))
            new = MN.nudge(bl, gap=2.0, lo=0.0, hi=W)
            if all(abs(c - b["nat"]) <= max(w for _, w in b["rows"]) + 2.0 for c, b in zip(new, bl)):
                for (rec, s), c in zip(tl, new):
                    nudged[id(rec)] = c
    for rec in L.get('stack_top') or []:
        s = stackrect.get(rec.get('target'))
        if not s:
            continue
        tst2 = sty(rec, st)
        sx, sy, sw, sh = s['rect']
        base = y0 - TOT_GAP - desc(tst2) - tot_dy_face(tst2)
        tcx = nudged.get(id(rec), sx + sw / 2)
        if tot_keep is not None:
            if id(rec) not in tot_keep:
                continue
            tst2 = C.TextStyle(face=tst2.face, size=tot_size, color=tst2.color)
            tst2.angle = 0.0
            half = max(wd(l, tst2) for l in rec['lines']) / 2.0
            # a total never runs past the plot's right edge into the grand total ('$52M' read as part of 'Total =')
            tcx = min(tcx, x1 - half - 6.0)
        P.centred_lines(rec['lines'], tcx, base, tst2, 'stack_top', s['id'], from_top=False)

    # ---- categories
    cats = L.get('category') or []
    # records without a target: first to the stacks that have no category label (35: rotated Hydropower,
    # Geothermal), then as extra rows under the stacks in turn (31: 'London (3)' under 'Paris (10)')
    have = {r.get('target') for r in cats if r.get('target') in stackrect}
    free_stacks = [sid for sid in stackrect if sid not in have]
    rows_used = {sid: max([len(r['lines']) for r in cats if r.get('target') == sid] or [0]) for sid in stackrect}
    todo = []
    cont_used = set()

    def cont_of(rec):
        """the targeted block a record continues: one whose last line ends in ',' / 'and' / '-' (278: 'Tangerines,' /
        'mandarins, and' + 'tangelos'); each block takes one continuation."""
        for r2 in cats:
            if r2.get('target') in stackrect and r2['target'] not in cont_used and r2['lines'] and \
                    _re.search(r'(,|\band|\bor|&|-)\s*$', r2['lines'][-1]):
                return r2['target']
        return None
    # records without a target and without a continuation mark go to the columns without a name ONLY when the counts
    # agree, in order (35: Hydropower, Geothermal); otherwise they are left out with a note: a name is never printed
    # under a column it may not belong to (critic r3 F3: 223 'Southeast Mountain', 'New Rocky England')
    loose = [r for r in cats if not stackrect.get(r.get('target'))]
    marked = {id(r) for r in loose if cont_of(r)}
    plain = [r for r in loose if id(r) not in marked]
    if plain and len(plain) != len(free_stacks):
        sys.stderr.write('marimekko: note: %d category string(s) without a column left out (%s): give each category '
                         'label a target\n' % (len(plain), ' / '.join(' '.join(r['lines']) for r in plain)[:80]))
    for rec in cats:
        s = stackrect.get(rec.get('target'))
        cst = sty(rec, st)
        extra_rows = 0
        if not s:
            cont = cont_of(rec)
            if cont:
                cont_used.add(cont)
                s = stackrect[cont]
                extra_rows = rows_used[cont]
                rows_used[cont] += len(rec['lines'])
            elif plain and len(plain) == len(free_stacks) and free_stacks:
                s = stackrect[free_stacks.pop(0)]
            else:
                continue
        todo.append([rec, s, cst, extra_rows, s['rect'][0] + s['rect'][2] / 2])
    # crowded unrotated blocks are pushed apart (marimekko_nudge: blocks that fit their column stay centred)
    flat = [t for t in todo if abs(t[2].angle) <= 0.5]
    by_stack = {}
    for t in flat:
        by_stack.setdefault(t[1]['id'], []).append(t)
    keys = sorted(by_stack, key=lambda sid: stackrect[sid]['rect'][0])
    blocks = []
    for sid in keys:
        rows = []
        for t in by_stack[sid]:
            for i, l in enumerate(t[0]['lines']):
                rows.append(((t[3] + i) * lp(t[2]), wd(l, t[2])))
        rows = rows or [(0.0, 0.0)]
        blocks.append(dict(nat=stackrect[sid]['rect'][0] + stackrect[sid]['rect'][2] / 2,
                           col=stackrect[sid]['rect'][2], rows=rows))
    if len(blocks) >= 2:
        for sid, c in zip(keys, MN.nudge(blocks, lo=0.0, hi=W)):
            for t in by_stack[sid]:
                t[4] = c
    for rec, s, cst, extra_rows, cx in todo:
        sx, sy, sw, sh = s['rect']
        if abs(cst.angle) > 0.5:
            rotated_category(P, rec['lines'], sx + sw / 2, y1, cst, s['id'])
        else:
            P.centred_lines(rec['lines'], cx, y1 + CAT_GAP + P.xrow + extra_rows * lp(cst), cst,
                            'category', s['id'])

    # ---- grand total (top right, centred in the right margin)
    for rec in (L.get('grand_total') or [])[:1]:
        gst = sty(rec, st)
        lines = rec['lines']
        mw = max(wd(l, gst) for l in lines)
        left = x1 + (W - x1) / 2 + pad(gst) - mw / 2
        p = lp(gst)
        b_last = y0 - desc(gst)
        # last box bottom on the plot top (31 of 43 charts); on 1, 57, 215, 256, 278 it shares the totals' row instead,
        # with no furniture rule that separates them (a per-chart gallery setting) - option grand_total.gap_pt
        gto = (ch.get('options') or {}).get('grand_total')
        gap_opt = gto.get('gap_pt') if isinstance(gto, dict) else None
        if gap_opt is None and L.get('stack_top') and st.face.upper() == 'ARIAL' and abs(st.size - 10) < 0.01:
            # gallery's default template (Arial 10): the last line shares the column-totals row (1, 13, 57, 250, 256,
            # 278; misses 31, 112 by 0.5-1.2 pt); every other template puts it on the plot top
            gap_opt = TOT_GAP
        if isinstance(gap_opt, (int, float)):
            b_last = y0 - float(gap_opt) - desc(gst)
        if L.get('side_column_header'):
            # the side-column header takes the totals row; the grand total sits above it (slide 37)
            hst = sty(L['side_column_header'][0], st)
            b_last = y0 - TOT_GAP - desc(hst) - lp(hst) - 4.0
        for i, l in enumerate(lines):
            P.text(l, left, b_last - (len(lines) - 1 - i) * p, gst, 'l', 'grand_total')

    # ---- data rows
    rows_plan(P, ch, L, st, stackrect, plot, W, H)
    # ---- axis titles
    for i, rec in enumerate(L.get('axis_title') or []):
        ast = sty(rec, st)
        if abs(abs(ast.angle) - 90.0) < 1.0:
            vertical_title(P, rec, ast)
            continue
        if len(rec['lines']) == 1 and abs(ast.angle) < 0.5 and i == 0:
            tg = TITLE_GAP_DEFAULT if (ast.face.upper() == 'ARIAL' and ast.size in (10.0, 12.0)) else TITLE_GAP
            P.text(rec['lines'][0], title_x(P, ast), y0 - tg - desc(ast), ast, 'l', 'axis_title')
        else:
            p = lp(ast)
            b0 = y1 + CAT_GAP + need.get('cat_lines', 1) * lp(st) + 8 + asc(ast)
            for j, l in enumerate(rec['lines']):
                P.text(l, pad(ast), b0 + j * p, ast, 'l', 'axis_title')
    # ---- side column
    side_plan(P, ch, L, st, stackrect, plot, W)
    # ---- legend (column right of the plot, from the plot top)
    legend_plan(P, ch, L, st, geo, plot, W, H)
    # ---- end labels and free strings near a stack
    if late_free:
        L['free'] = list(L.get('free') or []) + late_free
    ends_plan(P, L, st, stackrect, segrect, plot, W)
    return P


LEG_RIGHT_GAP = 14.7    # right legend: swatch left edge right of the plot (19, 84, 207: 12.2..15.2)
LEG_ITEM_GAP = 8.4      # horizontal legend: next swatch 8.4 pt after the previous text advance + GAP (16, 227, 261, 271)
LEG_RIGHT_BOTTOM = 8.7  # right legend: last swatch bottom above the plot bottom (108, 125; 84: 10.1)
LEG_BOTTOM = 10.5       # bottom legend: text box bottom above the chart-box bottom (24, 261, 271)
LEG_TOP = 14.0          # top legend: text box top below the chart-box top (16, 227)


def legend_plan(P, ch, L, st, geo, plot, W, H):
    """Legend per options.legend.position (top / bottom: one centred row; right: one column).
    Right column: each item centred on its series' segment in the last column, then pushed apart to at least one
    legend pitch (19, 207 sit on their segments; 84 is packed)."""
    leg = L.get('legend') or []
    if not leg:
        return
    x0, y0, x1, y1 = plot
    lst = sty(leg[0], st)
    pos = (((ch.get('options') or {}).get('legend') or {}).get('position') or 'right').lower()
    SW, GAP = C.LEG_SWATCH, C.LEG_TEXT_GAP
    items = []
    for i, rec in enumerate(leg):
        col = ((rec.get('anchor') or {}).get('swatch_color') or C.DEFAULT_SERIES[i % 7]).upper()
        items.append((list(rec['lines']), col))
    # a wrapped legend name whose second line was read as a series_end_label ('Large' + 'widebody' on 19): join it back
    # when legend text + ' ' + that line is a series name (or a legend_inline name)
    names = {str(x.get('name') or '').strip() for x in ch.get('series') or []}
    inline = {str(x.get('text') or '').strip() for x in (((ch.get('options') or {}).get('legend_inline') or {})
                                                         .get('names') or [])}
    used = set()
    for it in items:
        for j, rec in enumerate(L.get('series_end_label') or []):
            if j in used:
                continue
            cand = ' '.join(it[0] + rec['lines']).strip()
            if cand in inline or (cand in names and ' '.join(it[0]).strip() not in names):
                it[0].extend(rec['lines']); used.add(j); break
    P.legend_used_ends = used

    def item(lines, col, sx, sy):
        P.ops.append(('legend_swatch', (sx, sy, SW, SW), col, 'legend'))
        p = lp(lst)
        b0 = sy + SW / 2 + C.LEG_BASE_K * lst.size - (len(lines) - 1) * p / 2
        for j, l in enumerate(lines):
            P.text(l, sx + SW + GAP + pad(lst), b0 + j * p, lst, 'l', 'legend')

    if pos in ('top', 'bottom'):
        ws = [SW + GAP + max(wd(l, lst) for l in lines) for lines, _ in items]
        tot = sum(ws) + LEG_ITEM_GAP * (len(ws) - 1)
        sx = (x0 + x1) / 2 - tot / 2
        p = lp(lst)
        ty = LEG_TOP if pos == 'top' else H - LEG_BOTTOM - p
        sy = ty + asc(lst) - C.LEG_BASE_K * lst.size - SW / 2
        for (lines, col), w_ in zip(items, ws):
            item(lines, col, sx, sy)
            sx += w_ + LEG_ITEM_GAP
        return
    # right: one column packed at the plot bottom, data order top to bottom (84, 108, 125). Two other gallery styles
    # exist (19: spread evenly over the plot height; 207: each item on its series' segment), option legend.align
    align = (((ch.get('options') or {}).get('legend') or {}).get('align') or 'bottom').lower()
    pitch = max(13.11, lp(lst) + 0.77)
    n = len(items)
    sx = x1 + LEG_RIGHT_GAP
    last = geo[-1]['segs'] if geo else []
    # a side column with one row per legend item (19: Total / % per aircraft class): each item sits on its row, the
    # legend and the side column read as one table (critic r3 F1: the packed legend lost 'Single aisle' and 'Regional
    # jets' to the overlap pass)
    srows = getattr(P, 'side_rows', {}) or {}
    on_rows = sorted(srows) == list(range(n)) and n >= 2 and all(srows[i + 1] - srows[i] >= pitch for i in range(n - 1))
    for i, (lines, col) in enumerate(items):
        sy = y1 - LEG_RIGHT_BOTTOM - SW - (n - 1 - i) * pitch
        if on_rows:
            sy = srows[i] - SW / 2
            item(lines, col, sx, sy)
            continue
        if align == 'segment':
            for g in last:
                if g['fill'] == col:
                    sy = g['rect'][1] + g['rect'][3] / 2 - SW / 2
        elif align == 'spread' and n > 1:
            sy = y0 + (y1 - y0 - SW) * i / (n - 1)
        item(lines, col, sx, sy)


def seg_label(P, g, lines, st, plot):
    x, y, w, h = g['rect']
    cx, cy = x + w / 2, y + h / 2
    p = lp(st)
    n = len(lines)
    if abs(st.angle) > 0.5:
        # rotated -90: text runs upward; the first line is the right-most (measured: 2-line labels sit at +-pitch/2)
        bx0 = cx + seg_k(st) * st.size + (n - 1) * p / 2
        for i, l in enumerate(lines):
            P.text(l, bx0 - i * p, cy - pad(st) + wd(l, st) / 2, st, 'rot', 'segment', g['id'])
        return
    bw = max(wd(l, st) for l in lines)
    b0 = cy + seg_k(st) * st.size - (n - 1) * p / 2
    if bw > w + 0.5:
        # a label wider than its (narrow) column overhangs its neighbours; when it would print on a label already
        # planned, it moves up or down inside its own segment to the nearest free height (133: the gallery staggers
        # the names over the narrow 100 % columns); text never prints on text (ADR-0023 S6)
        def box_at(b):
            return (cx - bw / 2, b - asc(st), cx + bw / 2, b + (n - 1) * p + desc(st))
        if _hits(P, box_at(b0)):
            lo_b = y + asc(st) + 1.0                         # block top stays inside the segment
            hi_b = y + h - (n - 1) * p - desc(st) - 1.0      # block bottom stays inside the segment
            for d in [s_ * k_ * 2.0 for k_ in range(1, 200) for s_ in (-1, 1)]:
                b = b0 + d
                if lo_b <= b <= hi_b and not _hits(P, box_at(b)):
                    b0 = b
                    break
    for i, l in enumerate(lines):
        P.text(l, cx + pad(st), b0 + i * p, st, 'c', 'segment', g['id'])


def rotated_category(P, lines, cx, y1, st, sid):
    """-45 degree category labels (reading up to the right): the first line's pen end sits at
    (column centre + 0.83 x size, plot bottom + 0.85 x size) (slides 133, 271, 35); later lines one pitch along the
    text's down axis."""
    import math
    p = lp(st)
    a = math.radians(st.angle)
    u = (math.cos(a), math.sin(a)); v = (-math.sin(a), math.cos(a))
    upright = abs(abs(st.angle) - 90.0) < 0.5
    for i, l in enumerate(lines):
        w_ = wd(l, st)
        if upright:      # new data only (-90, reading upwards): the line's end 3 pt under the plot, centred on the column
            ex, ey = cx + 0.35 * st.size + (i - (len(lines) - 1) / 2) * p, y1 + CAT_GAP + 1.0
        else:
            ex, ey = cx + 0.83 * st.size + i * p * v[0], y1 + 0.85 * st.size + i * p * v[1]
        P.text(l, ex - w_ * u[0], ey - w_ * u[1], st, 'rot', 'category', sid)


def rows_plan(P, ch, L, st, stackrect, plot, W, H):
    cells = L.get('data_row_cell') or []
    caps = L.get('data_row_caption') or []
    if not cells and not caps:
        return
    def row_of(r):
        a = r.get('anchor') or {}
        return a.get('row') if a.get('row') is not None else 0
    nrows = max([row_of(r) for r in cells + caps] or [0]) + 1
    rst = sty((cells or caps)[0], st)
    pitch = ROW_PITCH_K * rst.size
    x0, y0, x1, y1 = plot
    opt = ((ch.get('options') or {}).get('data_rows') or {})
    # the band starts under the deepest category block actually drawn (wrapped names push it down)
    cats = L.get('category') or []
    cst = sty(cats[0], st) if cats else st
    ncat = max([len(r['lines']) for r in cats] or [1])
    # each category block is as deep as ITS lines at ITS size (37: a 3-line 9 pt name next to 11 pt one-liners)
    catbot = y1 + CAT_GAP + P.xrow + max([len(r['lines']) * lp(sty(r, st)) for r in cats] or [lp(cst)])
    for op in P.ops:
        if op[0] == 'text' and op[8] == 'category' and op[5] != 'rot':
            catbot = max(catbot, op[3] + desc(op[4]))
    # rows as a table: a cell or caption of k lines makes its row k lines deep; the next row starts one row pitch
    # under the last line of the deepest cell (no two rows share a line, 6, 99, 242)
    depth = [1] * nrows
    for rec in cells + caps:
        depth[row_of(rec)] = max(depth[row_of(rec)], len([l for l in rec['lines'] if str(l).strip()]) or 1)
    if os.environ.get('MM_DEBUG'):
        sys.stderr.write('rows: y1=%.1f catbot=%.1f ncat=%d xrow=%.1f H=%.1f depth=%s'%(y1,catbot,ncat,P.xrow,H,depth)+chr(10))
    bases = []
    b = catbot + ROW_GAP_K * rst.size + asc(rst)
    for r in range(nrows):
        bases.append(b)
        b += (depth[r] - 1) * lp(rst) + pitch
    # the band must stay inside the chart box (the source line sits under it): move it up, never into the categories
    over = bases[-1] + (depth[-1] - 1) * lp(rst) + desc(rst) - (H - 0.5)
    if over > 0:
        room = max(bases[0] - asc(rst) - (catbot + 1.0), 0.0)
        bases = [x - min(over, room) for x in bases]
    def base(r):
        if isinstance(opt.get('baselines_pt'), list) and r < len(opt['baselines_pt']):
            return y1 + float(opt['baselines_pt'][r])
        return bases[r]
    for rec in cells:
        a = rec.get('anchor') or {}
        sid = a.get('stack') or rec.get('target')
        s = stackrect.get(sid)
        if not s:
            continue
        cst = sty(rec, st)
        sx, sy, sw, sh = s['rect']
        for j, l in enumerate(rec['lines']):
            P.text(l, sx + sw / 2 + pad(cst), base(row_of(rec)) + j * lp(cst), cst, 'c', 'data_row_cell', sid)
    for rec in caps:
        cst = sty(rec, st)
        for j, l in enumerate(rec['lines']):
            P.text(l, pad(cst), base(row_of(rec)) + j * lp(cst), cst, 'l', 'data_row_caption')


def side_plan(P, ch, L, st, stackrect, plot, W):
    cells = L.get('side_column_cell') or []
    heads = L.get('side_column_header') or []
    if not cells and not heads:
        return
    x0, y0, x1, y1 = plot
    cols = ((ch.get('options') or {}).get('side_column') or {}).get('columns') or []
    # column index of each cell: by text in the options' column lists, else 0
    def col_of(text, used):
        for ci, c in enumerate(cols):
            for j, cell in enumerate(c.get('cells') or []):
                if cell.get('text') == text and (ci, j) not in used:
                    used.add((ci, j))
                    return ci, cell.get('anchor') or {}
        return 0, {}
    used = set()
    placed = []
    for rec in cells:
        txt = ' '.join(rec['lines'])
        ci, anc = col_of(txt, used)
        placed.append((rec, txt, ci, anc))
    ncol = max([c for _, _, c, _ in placed] or [0]) + 1
    sst = sty((cells or heads)[0], st)
    colw = [max([wd(t, sst) for _, t, c, _ in placed if c == ci] or [0]) for ci in range(ncol)]
    span = sum(colw) + 8.0 * (ncol - 1)
    start = x1 + (W - x1) / 2 - span / 2
    leg = L.get('legend') or []
    lpos = (((ch.get('options') or {}).get('legend') or {}).get('position') or 'right').lower()
    if leg and lpos == 'right':
        # a right legend sits between the plot and the side column: the column starts after the longest legend line
        # (19: the cells printed into 'Large widebody')
        lst_ = sty(leg[0], st)
        lw = max(wd(l, lst_) for r in leg + list(L.get('series_end_label') or []) for l in r['lines'])
        start = max(start, x1 + LEG_RIGHT_GAP + C.LEG_SWATCH + C.LEG_TEXT_GAP + lw + 10.0)
    rights = []
    acc = start
    for ci in range(ncol):
        acc += colw[ci]
        rights.append(acc + pad(sst))
        acc += 8.0
    segs = {g['id']: g for s in stackrect.values() for g in s['segs']}
    # anchors that two cells of one column share are not trusted (19: $1,350B and $3,000B both on s6_1): that column
    # falls back to the row order (row 0 = top segment of the anchor stack)
    claim = {}
    for rec, txt, ci, anc in placed:
        if anc.get('segment'):
            claim.setdefault((ci, anc['segment']), []).append(txt)
    bad_cols = {ci for (ci, _), v in claim.items() if len(v) > 1}
    totals = {str(t.get('text')): t for t in (((ch.get('options') or {}).get('side_total_value') or {})
                                              .get('totals') or [])}
    for rec, txt, ci, anc in placed:
        cst = sty(rec, st)
        a = rec.get('anchor') or {}
        if txt in totals:
            # column total under the side column: one row below the plot bottom, rule above it when the user set one
            tb = y1 + CAT_GAP + asc(cst)
            if totals[txt].get('rule'):
                P.line([(rights[ci] - pad(sst) - colw[ci] - 4, y1 + 1.0), (rights[ci] - pad(sst) + 2, y1 + 1.0)],
                       dict(color='000000', width_pt=0.75), 'side_rule')
            P.text(txt, rights[ci], tb, cst, 'r', 'side_column_cell')
            continue
        g = None if ci in bad_cols else segs.get(anc.get('segment'))
        if g is None and a.get('stack') in stackrect and a.get('row') is not None:
            ss = stackrect[a['stack']]['segs']
            r = a['row']
            g = ss[len(ss) - 1 - r] if 0 <= r < len(ss) else None
        if g is None:
            continue
        x, y, w, h = g['rect']
        P.text(txt, rights[ci], y + h / 2 + seg_k(cst) * cst.size, cst, 'r', 'side_column_cell')
        if a.get('row') is not None:
            P.side_rows = getattr(P, 'side_rows', {})
            P.side_rows.setdefault(a['row'], y + h / 2)
    for i, rec in enumerate(heads):
        hst = sty(rec, st)
        ci = min(i, ncol - 1)
        cx = rights[ci] - pad(sst) - colw[ci] / 2
        P.centred_lines(rec['lines'], cx, y0 - TOT_GAP - desc(hst), hst, 'side_column_header', from_top=False)


REF_EXT = 4.0          # reference line runs this far right of the plot, its caption starts 2 pt after it (16)


def ref_line_plan(P, ch, L, plot, ticks):
    """options.ref_line (avg_line variant): one dashed horizontal line across the plot at the value in its caption
    ('WW Average 53%'), or options.ref_line.value when the user gives it. Scale: the value-axis ticks, else 0..100."""
    P.ref_y = None
    pen = pen_of(ch, 'ref_line')
    o = (ch.get('options') or {}).get('ref_line')
    if not pen and not o:
        return
    if not pen:
        w = (o.get('width_pt') or [1.0])[0] if isinstance(o, dict) else 1.0
        pen = dict(color='000000', width_pt=w, dash='custom', dash_pattern=[7.0, 4.0, 7.0, 4.0])
    v = o.get('value') if isinstance(o, dict) else None
    if v is None:
        for rec in L.get('annotation') or []:
            for l in reversed(rec['lines']):
                m = _re.search(r'(-?\d+(?:\.\d+)?)\s*%', l)
                if m:
                    v = float(m.group(1)); break
            if v is not None:
                break
    if v is None:
        return
    x0, y0, x1, y1 = plot
    lo, hi = (min(t['value'] for t in ticks), max(t['value'] for t in ticks)) if ticks else (0.0, 100.0)
    y = y1 - (y1 - y0) * (v - lo) / ((hi - lo) or 1.0)
    P.ref_y = y
    P.ops.append(('line', [(x0, y), (x1 + REF_EXT, y)], {k: v_ for k, v_ in pen.items() if k != 'count'}, 'ref_line'))


def text_box(op):
    """(l, t, r, b) of a planned unrotated text op, else None."""
    if op[0] != 'text' or op[5] == 'rot' or abs(op[6] or 0) > 0.5:
        return None
    _, s, x, base, st, align = op[:6]
    w = wd(s, st)
    l = x - pad(st) if align == 'l' else (x - pad(st) - w / 2 if align == 'c' else x + pad(st) - w)
    return (l, base - asc(st), l + w, base + desc(st))


def _hits(P, box, gap=1.0):
    for op in P.ops:
        b = text_box(op)
        if b and box[0] < b[2] + gap and b[0] < box[2] + gap and box[1] < b[3] - 0.5 and b[1] < box[3] - 0.5:
            return True
    return False


def free_spot(P, lines, st, lx, last_base, lo, hi, W):
    """first position at or near (lx, last_base) where a left-aligned block of `lines` touches no planned text:
    x from lx to the right up to hi, then to the left down to lo (2 pt steps), then the same one row higher."""
    n = len(lines)
    p = lp(st)
    bw = max(wd(l, st) for l in lines)
    for up in range(4):
        b = last_base - up * p
        top = b - (n - 1) * p - asc(st)
        xs = [lx] + [lx + d for d in range(2, int(max(hi - lx, 0)) + 1, 2)] + \
             [lx - d for d in range(2, int(max(lx - lo, 0)) + 1, 2)]
        for x in xs:
            box = (x, top, min(x + bw, W), b + desc(st))
            if not _hits(P, box):
                return x, b
    return lx, last_base


LEAD_X = 11.3          # leader label of a wide column: layout left this far right of the column left (gallery median)
LEADER_RUN = 5.67      # elbow leader: horizontal run left of the label's layout box (278, 50, 52, 223)
LEADER_IN = 3.4        # elbow leader ends 3.4 pt inside the segment top (segments under 6.8 pt: at the top)


def leader_for(P, pens, rec, st, lt, segrect, labelled, plot):
    """Elbow leader for a label placed outside its segment: the label's text equals the segment's own label and no
    label is drawn inside it. From the layout box left at the first line's visual centre, LEADER_RUN to the left, then
    vertically to LEADER_IN inside the segment top (or bottom when the label is below)."""
    pen = None
    for p in pens:
        if p.get('role') == 'leader':
            pen = dict(color=p['color'], width_pt=p['width_pt'], dash=p.get('dash') or 'solid')
    if pen is None:
        return
    txt = ' '.join(rec['lines']).strip()
    near = (rec.get('anchor') or {}).get('near_stack')
    g = segrect.get((rec.get('anchor') or {}).get('segment'))
    for gid, gg in ([] if g else segrect.items()):
        if gid in labelled:
            continue
        lab = ' '.join(gg['seg'].get('label') or []).strip()
        ser = str(gg['seg'].get('series') or '').strip()
        if (lab and lab == txt) or (not lab and ser and txt.startswith(ser) and near and gid.startswith(near + '_')):
            g = gg
    claimed = P.__dict__.setdefault('leader_claimed', set())
    if g is None and near and rec.get('_role') == 'free':
        # a free label over a column whose text names no segment (69 'Dilip Shangvi $16B'): the top-most unlabelled
        # segment of that column that no other leader label has taken
        cand = [gg for gid, gg in segrect.items() if gid.startswith(near + '_') and gid not in labelled
                and gid not in claimed and not (gg['seg'].get('label'))]
        if cand:
            g = min(cand, key=lambda gg: gg['rect'][1])
    if g is None:
        return
    gid_ = next((k for k, v in segrect.items() if v is g), None)
    if gid_ in claimed:
        return
    claimed.add(gid_)
    lx, ly = lt
    x, y, w, h = g['rect']
    yc = ly + asc(st) - C.VK.get(st.face, 0.35) * st.size
    xl = lx - LEADER_RUN
    if not (x - 1 <= xl <= x + w + 1):
        return
    if yc < y:
        ye = y + (LEADER_IN if h >= 2 * LEADER_IN else 0.0)
    elif yc > y + h:
        ye = y + h - (LEADER_IN if h >= 2 * LEADER_IN else 0.0)
    else:
        return
    P.line([(lx, yc), (xl, yc), (xl, ye)], pen, 'leader')


def ends_plan(P, L, st, stackrect, segrect, plot, W):
    x0, y0, x1, y1 = plot
    placed = {}
    ch_pens = getattr(P, 'pens', [])
    labelled = {r.get('target') for r in L.get('segment') or []}
    above_count = {}
    ref_y = getattr(P, 'ref_y', None)
    for role in ('series_end_label', 'free', 'annotation', 'group_label', 'series_start_label'):
        recs = L.get(role) or []
        seq = list(enumerate(recs))
        if role == 'free':
            # free labels arrive in reading order (top first); labels over one column stack upwards from the totals row
            # in planning order, so the last is planned first (37: 'Hydro 1%' over 'Coal 1%')
            seq = seq[::-1]
        for i, rec in seq:
            if role == 'series_end_label' and i in getattr(P, 'legend_used_ends', set()):
                continue
            est = sty(rec, st)
            rec = dict(rec, _role=role)
            sid = (rec.get('anchor') or {}).get('near_stack')
            s = stackrect.get(sid)
            p = lp(est)
            if abs(abs(est.angle) - 90.0) < 1.0 and s is not None and s['rect'][0] <= x0 + 1.0 \
                    and role in ('series_start_label', 'free', 'annotation'):
                vertical_title(P, rec, est)      # a rotated label at the first column = the value-axis title (159)
                continue
            at = (rec.get('anchor') or {}).get('at')       # user position: [fx, fy] of the plot box, first line
            if isinstance(at, (list, tuple)) and len(at) == 2:
                lx, ly = x0 + at[0] * (x1 - x0), y0 + at[1] * (y1 - y0)
                for j, l in enumerate(rec['lines']):
                    P.text(l, lx + pad(est), ly + asc(est) + j * p, est, 'l', role)
                leader_for(P, ch_pens, rec, est, (lx, ly), segrect, labelled, plot)
                continue
            if placed and all(placed.get(l.strip()) for l in rec['lines'] if l.strip()):
                first = None
                for l in rec['lines']:
                    if not l.strip():
                        continue
                    fx, fy = placed[l.strip()].pop(0)
                    lx, ly = x0 + fx * (x1 - x0), y0 + fy * (y1 - y0)
                    first = first or (lx, ly)
                    P.text(l, lx + pad(est), ly + asc(est), est, 'l', role)
                if first:
                    leader_for(P, ch_pens, rec, est, first, segrect, labelled, plot)
                continue
            if role == 'series_end_label':
                # right of the plot, next to the segment whose series name starts the label, else stacked from the top
                g = None
                head = rec['lines'][0].split()[0] if rec['lines'] and rec['lines'][0].split() else ''
                last = list(stackrect.values())[-1] if stackrect else None
                for gg in (last['segs'] if last else []):
                    if head and str(gg['seg'].get('series', '')).startswith(head):
                        g = gg
                cy = (g['rect'][1] + g['rect'][3] / 2) if g else y0 + 20 + i * 3 * p
                b0 = cy + seg_k(est) * est.size - (len(rec['lines']) - 1) * p / 2
                for j, l in enumerate(rec['lines']):
                    P.text(l, x1 + 6.0 + pad(est), b0 + j * p, est, 'l', role)
            elif role == 'group_label' and s:
                sx, sy, sw, sh = s['rect']
                P.centred_lines(rec['lines'], sx + sw / 2, y1 + CAT_GAP + 2 * lp(st), est, role)
            elif role == 'annotation' and ref_y is not None:
                # reference-line caption: right of the plot, block centred on the line (16, 44, 271)
                n = len(rec['lines'])
                b0 = ref_y + seg_k(est) * est.size - (n - 1) * p / 2
                for j, l in enumerate(rec['lines']):
                    P.text(l, x1 + REF_EXT + 2.0 + pad(est), b0 + j * p, est, 'l', role)
            else:
                # a label of a segment too small to hold it: above the column, over the totals row, stacked one line
                # per label, with an elbow leader down into its segment when the chart has a leader pen (37)
                cx = (s['rect'][0] + s['rect'][2] / 2) if s else (x0 + x1) / 2
                ntop = max([len(r['lines']) for r in L.get('stack_top') or []] or [0])
                k_above = above_count.get(sid, 0)
                above_count[sid] = k_above + len(rec['lines'])
                n = len(rec['lines'])
                last_base = y0 - TOT_GAP - desc(est) - lp(est) * (ntop + k_above)
                lx = cx + LEADER_RUN
                bw = max(wd(l, est) for l in rec['lines'])
                if s and s['rect'][2] >= bw + LEAD_X and (rec.get('anchor') or {}).get('segment'):
                    # a leader label of a column wide enough to hold it starts LEAD_X right of the column's left edge
                    # (gallery median 11.3 pt: 223, 52, 69, 153, 37), its leg 5.7 pt in from that edge
                    lx = s['rect'][0] + LEAD_X
                elif s:
                    # the elbow drops through the totals row: keep it left of this column's total (112, 242)
                    tl = [text_box(op)[0] for op in P.ops if op[0] == 'text' and op[8] == 'stack_top'
                          and op[9] == sid and text_box(op)]
                    if tl:
                        lx = max(s['rect'][0] + 3.0, min(cx, min(tl) - 4.0)) + LEADER_RUN
                # keep clear of every label already placed (axis title, totals, a neighbour's leader label: 278, 242):
                # slide right inside the column, then left, then one row up
                if s:
                    lo, hi = s['rect'][0] + LEADER_RUN + 1.0, max(s['rect'][0] + s['rect'][2] - bw, s['rect'][0] + LEADER_RUN + 1.0)
                else:
                    lo, hi = lx, lx
                b_want = last_base
                lx, last_base = free_spot(P, rec['lines'], est, lx, last_base, lo, hi, W)
                if rec.get('_late') and (abs(last_base - b_want) > 0.01 or
                                         _hits(P, (lx, last_base - asc(est), lx + bw, last_base + desc(est)))):
                    continue
                for j, l in enumerate(rec['lines']):
                    P.text(l, lx + pad(est), last_base - (n - 1 - j) * p, est, 'l', role)
                leader_for(P, ch_pens, rec, est, (lx, last_base - (n - 1) * p - asc(est)), segrect, labelled, plot)


# ------------------------------------------------------------------------------------------------ draw
def draw(job, P):
    import math
    for op in P.ops:
        kind = op[0]
        if kind == 'rect':
            C.rect(job, op[1], op[2], op[3])
        elif kind == 'legend_swatch':
            C.rect(job, op[1], op[2], op[3], kind='fill')
        elif kind == 'line':
            pen = {k: v for k, v in op[2].items() if k != 'count'}
            C.line(job, op[1], pen, op[3])
        elif kind == 'text':
            _, s, x, base, st, align, angle, key, role, target = op
            if align == 'rot':
                C.text(job, s, x, base, st, align='l', valign='baseline', angle=angle, key=role)
            else:
                C.text(job, s, x, base, st, align=align, valign='baseline', key=role)


def _style_rec(st, color='000000', bold=False):
    return dict(font=st.face, size_pt=st.size, bold=bold, italic=False, underline=False, color=color, angle_deg=0.0)


def normalize(ch):
    """Fill what a minimal user record leaves out (new data; a gallery gen_data record passes through unchanged).
    Minimal input: {"chart_type": "marimekko", "stacks": [{"category": "Asia", "segments": [{"series": "Oil",
    "value": 1643}, ...]}, ...]} plus optional series [{name, color}], style {font, label_pt}, options, placement_emu.
    Filled: ids, shares, widths (stack width or sum of values), colours (series colour, else the gallery ramp in
    series order), pens (white separator, black axis/ticks/silhouette), value axis 0..100%, and, only when the record
    has no `labels` at all: category, segment ('Name 29%' or '29%', options.segment_label = 'pct' | 'name_pct' |
    'value' | 'none'), column totals and the grand total ('Total =' / sum)."""
    ch = dict(ch)
    ch.setdefault('chart_type', 'marimekko')
    minimal = ch.get('labels') is None
    stacks = []
    names = [x.get('name') if isinstance(x, dict) else str(x) for x in ch.get('series') or []]
    for i, s0 in enumerate(ch.get('stacks') or []):
        s = dict(s0)
        s.setdefault('id', 's%d' % i)
        if isinstance(s.get('category'), str):
            s['category'] = [s['category']]
        segs = []
        if minimal:
            # a marimekko shows shares of a positive whole: gallery takes no negatives (column widths and heights would
            # leave the plot). Refuse with a clear message instead of drawing over the title.
            for g in s.get('segments') or []:
                v = g.get('value')
                if v is not None and float(v) < 0:
                    raise ValueError('marimekko: negative value %s in stack %r (series %r); a marimekko takes only '
                                     'values >= 0. Use a stacked column or variable-width bar for negatives.'
                                     % (v, (s.get('category') or [s['id']])[0], g.get('series')))
            if s.get('width') is not None and float(s['width']) < 0:
                raise ValueError('marimekko: negative width %s in stack %r' % (s['width'], s['id']))
            # a missing value is refused, never drawn as 0 (rule 2); a column whose values are all 0 has no width and no
            # shares (0 / 0): refused, never drawn as an empty slot (critic r3 F5)
            for g in s.get('segments') or []:
                v = g.get('value')
                if v is None or isinstance(v, bool) or not isinstance(v, (int, float)):
                    raise ValueError('marimekko: stack %r series %r has no numeric value (give a number, 0 for none)'
                                     % ((s.get('category') or [s['id']])[0], g.get('series')))
            if not any(float(g.get('value') or 0) > 0 for g in s.get('segments') or []):
                raise ValueError('marimekko: stack %r has only zero values: a marimekko column needs a total above 0 '
                                 '(leave the category out)' % (s.get('category') or [s['id']])[0])
        tot = sum(float(g.get('value') or 0) for g in s.get('segments') or [])
        for j, g0 in enumerate(s.get('segments') or []):
            g = dict(g0)
            g.setdefault('id', '%s_%d' % (s['id'], j))
            if g.get('share') is None:
                g['share'] = (float(g.get('value') or 0) / tot) if tot else 0.0
            if not g.get('color'):
                nm = g.get('series')
                if nm and nm not in names:
                    names.append(nm)
                k = names.index(nm) if nm in names else j
                given = [x.get('color') for x in ch.get('series') or [] if isinstance(x, dict) and x.get('name') == nm]
                g['color'] = (given[0] if given and given[0] else MP.color(k))
            if isinstance(g.get('label'), str):
                g['label'] = [g['label']]
            g.setdefault('hairline', False)
            segs.append(g)
        s['segments'] = segs
        if s.get('width') is None:
            s['width'] = tot
        stacks.append(s)
    ch['stacks'] = stacks
    if not ch.get('series'):
        cols = {}
        for s in stacks:
            for g in s['segments']:
                if g.get('series'):
                    cols.setdefault(g['series'], g['color'])
        ch['series'] = [dict(name=k, color=v) for k, v in cols.items()]
    else:
        # series given by name only (new data): take the colour the segments of that series got
        seg_col = {}
        for s in stacks:
            for g in s['segments']:
                if g.get('series'):
                    seg_col.setdefault(g['series'], g['color'])
        ch['series'] = [dict(x, color=x.get('color') or seg_col.get(x.get('name')) or MP.color(k))
                        if isinstance(x, dict) else dict(name=str(x), color=seg_col.get(str(x)) or MP.color(k))
                        for k, x in enumerate(ch['series'])]
    sty0 = dict(ch.get('style') or {})
    sty0.setdefault('font', 'ARIAL')
    sty0.setdefault('label_pt', 10.0)
    ch['style'] = sty0
    ch['options'] = dict(ch.get('options') or {})
    if ch.get('pens') is None:
        ch['options'].setdefault('axis_line', {'count': 2})
        sep_w = sty0.get('separator_width_pt') or 1.5
        ch['pens'] = [dict(role='separator', color='FFFFFF', width_pt=sep_w, dash='solid', dash_pattern=None),
                      dict(role='axis', color='000000', width_pt=1.5, dash='solid', dash_pattern=None, count=2),
                      dict(role='tick', color='000000', width_pt=1.5, dash='solid', dash_pattern=None),
                      dict(role='silhouette_outline', color='000000', width_pt=1.5, dash='solid', dash_pattern=None),
                      dict(role='leader', color='000000', width_pt=0.8, dash='solid', dash_pattern=None)]
    va_opt = ch['options'].get('axis', ch['options'].get('value_axis', True))
    if ch.get('value_axis') in (False, 'none') or va_opt in (False, 'none'):
        ch['value_axis'] = None
        ch['pens'] = [p for p in ch['pens'] if p.get('role') != 'tick']
    elif ch.get('value_axis') is None and minimal:
        # the default 0-100 % axis is for a minimal (new-data) record only; a gallery record without an axis keeps none
        ch['value_axis'] = dict(orient='y', pct=True, ticks=[dict(text=t, value=v) for t, v in
                                                            (('0', 0), ('20', 20), ('40', 40), ('60', 60),
                                                             ('80', 80), ('100%', 100))])
    gto = ch['options'].get('grand_total', True)
    if not isinstance(gto, (bool, dict)) or (isinstance(gto, dict) and not gto.get('show', True)):
        gto = bool(gto) if not isinstance(gto, dict) else False
    ch['options']['grand_total'] = gto
    if ch.get('labels') is None:
        st = C.TextStyle(face=sty0['font'].upper(), size=float(sty0['label_pt']))
        mode = ch['options'].get('segment_label', 'name_pct')
        vfmt = dict({'thousands': ','}, **(ch['options'].get('value_format') or {}))   # ',' unless thousands: '' (F5)
        L = dict(category=[], segment=[], stack_top=[], axis_tick=[])
        for t in (ch['value_axis'] or {}).get('ticks') or []:
            L['axis_tick'].append(dict(target=None, lines=[t['text']], style=_style_rec(st)))
        for s in stacks:
            if s.get('category'):
                L['category'].append(dict(target=s['id'], lines=list(s['category']), style=_style_rec(st)))
            for g in s['segments']:
                if mode == 'none':
                    break
                if g.get('label'):
                    lines = list(g['label'])
                elif mode == 'pct':
                    lines = [C.fmt_pct(g['share'])]
                elif mode == 'value':
                    lines = [C.fmt_value(float(g.get('value') or 0), vfmt)]
                else:
                    lines = [((g.get('series') or '') + ' ' + C.fmt_pct(g['share'])).strip()]
                L['segment'].append(dict(target=g['id'], lines=lines, auto=True,
                                         style=_style_rec(st, C.text_color(g['color']))))
            tl = s.get('total') or [C.fmt_value(float(s['width'] or 0), vfmt)]
            L['stack_top'].append(dict(target=s['id'], lines=list(tl) if isinstance(tl, list) else [str(tl)],
                                       style=_style_rec(st)))
        if ch['options'].get('grand_total', True):
            gt = sum(float(s['width'] or 0) for s in stacks)
            L['grand_total'] = [dict(target=None, lines=['Total =', C.fmt_value(gt, vfmt)], style=_style_rec(st))]
        if ch['options'].get('axis_title'):
            L['axis_title'] = [dict(target=None, lines=[ch['options']['axis_title']], style=_style_rec(st))]
        # a legend when the segment labels do not name the series (gallery 24, 261, 271: one centred row at the bottom)
        legopt = ch['options'].get('legend')
        ch['_legend_user'] = legopt is not None
        legpos = legopt.get('position') if isinstance(legopt, dict) else legopt
        if legpos is None:
            legpos = 'bottom' if mode in ('pct', 'value', 'none') else 'none'
        if legpos in ('bottom', 'top', 'right') and len(ch['series']) >= 2:
            L['legend'] = [dict(target=None, lines=[x['name']], style=_style_rec(st), anchor=dict(swatch_color=x['color']))
                           for x in ch['series']]
            ch['options']['legend'] = dict(position=legpos)
        ch['labels'] = L
        ch['_auto_labels'] = True
    return ch


CAT_SLACK = 2.0      # a category line may overhang its column by this much before it is wrapped / rotated
CAT_MIN_GAP = 3.0    # neighbouring category blocks keep at least this gap (else the narrower one is rotated)


CAT_MIN_PT = 8.0     # new data: category names shrink to this size before they are rotated
CAT_BAND_MAX = 0.30  # new data: rotated names take at most this share of the chart box height
ROT_K = 0.7071


def fit_categories(ch, W, H):
    """NEW data only (labels made by normalize). In the gallery's order of preference:
    1. every name fits its column on at most 3 lines (wrapped to the column width), at the label size, then 1 pt and
       2 pt smaller (not under 8 pt): the names stay horizontal (crowded ones are nudged apart, marimekko_nudge);
    2. else every name is rotated -45 degrees at the smaller size (133, 271), wrapped to 2 lines or cut with an
       ellipsis so that it stays inside the chart box (left edge, at most 30 % of the box height) and above a bottom
       legend; when the user gave no plot_area the predicted plot bottom moves up to make room (_cat_band).
    Columns closer than 1.42 line pitches stand the names upright (-90) and leave out names that would touch."""
    L = ch.get('labels') or {}
    cats = L.get('category') or []
    if not cats:
        return
    st0 = C.TextStyle(face=((ch.get('style') or {}).get('font') or 'ARIAL').upper(),
                      size=float((ch.get('style') or {}).get('label_pt') or 10))
    plot = plot_box(ch, W, H)
    rect = {s['id']: s['rect'] for s in stack_geometry(ch, plot)}
    mine = [r for r in cats if r.get('target') in rect and ' '.join(r.get('lines') or []).strip()]
    for r in mine:
        r['_text'] = ' '.join(r['lines'])
    # 1. horizontal, wrapped, possibly smaller
    sizes = [st0.size] + [s for s in (st0.size - 1, st0.size - 2) if s >= CAT_MIN_PT]
    for size in sizes:
        res = []
        ok = True
        blocks = []
        for r in sorted(mine, key=lambda r: rect[r['target']][0]):
            x, _, w, _ = rect[r['target']]
            cst = sty(r, st0); cst.size = size
            word = max(wd(t, cst) for t in r['_text'].split()) if r['_text'].split() else 0.0
            lines = [r['_text']] if wd(r['_text'], cst) <= w + CAT_SLACK else \
                C.wrap(r['_text'], cst, max(w - 1.0, word, 1.0))
            if len(lines) > 3:
                ok = False
                break
            res.append((r, lines))
            blocks.append(dict(nat=x + w / 2, col=w + CAT_SLACK,
                               rows=[(i * lp(cst), wd(l, cst)) for i, l in enumerate(lines)]))
        if ok and len(blocks) >= 2:
            # names wider than their column are nudged apart (gallery 16: 'Korea', 'Middle East'); accept when no
            # name moves more than half its own width + 2 pt from its column centre and all stay in the box
            new = MN.nudge(blocks)
            for b, c in zip(blocks, new):
                bw = max(w_ for _, w_ in b['rows'])
                if abs(c - b['nat']) > bw / 2 + 2.0 or c - bw / 2 < 0 or c + bw / 2 > W:
                    ok = False
                    break
        if ok:
            for r, lines in res:
                st_ = dict(r.get('style') or {}); st_['size_pt'] = size; st_['angle_deg'] = 0.0
                r['style'] = st_; r['lines'] = lines
            ch['_cat_band'] = CAT_GAP + max(len(x[1]) for x in res) * lp(C.TextStyle(face=st0.face, size=size)) + 2.0
            for r in cats:
                r.pop('_text', None)
            return
    # 1b. per column (critic r3 F4: one crowded column turned EVERY name upright): a name that fits its own column
    #     (wrapped, <= 3 lines, at one size for the row) stays flat; a name of a narrow column stands upright (-90,
    #     reading up, centred on its column) when it keeps one pitch from the next upright name, else it is left out
    #     with a note (gallery 35: flat names, upright Hydropower / Geothermal). Used when the columns whose names stay
    #     flat hold at least half the plot width; otherwise every name turns (step 2, the gallery's -45 deg row).
    size = max(CAT_MIN_PT, st0.size - 1)
    rst = C.TextStyle(face=st0.face, size=size)
    p = lp(rst)
    legend_b = 0.0
    if (((ch.get('options') or {}).get('legend') or {}).get('position') == 'bottom') and L.get('legend'):
        legend_b = LEG_BOTTOM + p + 4.0
    band_max = CAT_BAND_MAX * H
    flat, up = {}, []
    for r in mine:
        x, _, w, _ = rect[r['target']]
        words = r['_text'].split()
        if words and max(wd(t, rst) for t in words) <= w - 2.0:
            lines = C.wrap(r['_text'], rst, max(w - 2.0, 1.0))
            if len(lines) <= 3:
                flat[id(r)] = lines
                continue
        up.append(r)
    flat_w = sum(rect[r['target']][2] for r in mine if id(r) in flat)
    if mine and flat and up and flat_w >= 0.5 * (plot[2] - plot[0]):
        last = None
        rband = 0.0
        for r in sorted(up, key=lambda r: rect[r['target']][0]):
            x, _, w, _ = rect[r['target']]
            cx = x + w / 2
            if last is not None and cx - last < 1.05 * p:
                sys.stderr.write('marimekko: note: category name %r left out (its column is too narrow to name)\n'
                                 % r['_text'])
                r['lines'] = []
                continue
            last = cx
            lmax = max(3 * p, band_max - p)
            r['lines'] = [_ellipsize(r['_text'], rst, lmax)]
            st_ = dict(r.get('style') or {}); st_['size_pt'] = size; st_['angle_deg'] = -90.0
            r['style'] = st_
            rband = max(rband, wd(r['lines'][0], rst) + 3.0)
        for r in mine:
            if id(r) in flat:
                st_ = dict(r.get('style') or {}); st_['size_pt'] = size; st_['angle_deg'] = 0.0
                r['style'] = st_; r['lines'] = flat[id(r)]
        fband = max([len(v) for v in flat.values()] or [1]) * p
        ch['_cat_band'] = CAT_GAP + max(fband, rband) + legend_b + 2.0
        for r in cats:
            r.pop('_text', None)
        return
    # 2. rotated
    centres = sorted((rect[r['target']][0] + rect[r['target']][2] / 2, r) for r in mine)
    gaps = [b[0] - a[0] for a, b in zip(centres, centres[1:])]
    angle = -45.0 if not gaps or min(gaps) >= 1.42 * p else -90.0
    k = ROT_K if angle == -45.0 else 1.0
    band = 0.0
    last = None
    for cx, r in centres:
        st_ = dict(r.get('style') or {}); st_['size_pt'] = size; st_['angle_deg'] = angle
        r['style'] = st_
        if angle == -90.0 and last is not None and cx - last < 1.05 * p:
            r['lines'] = []          # would touch its neighbour: left out (B1)
            continue
        last = cx
        # longest line that stays in the box: band height and (at -45) the left edge of the slide box
        lmax = band_max / k - p
        if angle == -45.0:
            lmax = min(lmax, (cx + 0.83 * size) / k)
        lmax = max(lmax, 3 * p)
        lines = [r['_text']]
        if wd(r['_text'], rst) > lmax:
            lines = C.wrap(r['_text'], rst, lmax)
            if len(lines) > 2:
                lines = lines[:2]
                lines[1] = _ellipsize(' '.join(C.wrap(r['_text'], rst, lmax)[1:]), rst, lmax)
        lines = [_ellipsize(l, rst, lmax) for l in lines]
        r['lines'] = lines
        ext = max(wd(l, rst) for l in lines) * k + len(lines) * p * (ROT_K if angle == -45.0 else 0.0) + 0.85 * size
        band = max(band, ext)
    ch['_cat_band'] = CAT_GAP + band + legend_b + 2.0
    for r in cats:
        r.pop('_text', None)


def _ellipsize(s, st, w):
    if wd(s, st) <= w:
        return s
    while s and wd(s + '…', st) > w:
        s = s[:-1]
    return s.rstrip() + '…'


def build(prs, job):
    C.set_box_height(job.h_pt)      # legend swatch size scales with the chart box height
    ch = normalize(job.chart)
    if not ch.get('stacks'):
        return
    if ch.get('_auto_labels'):
        fit_categories(ch, job.w_pt, job.h_pt)
    n = (job.page or {}).get('slide')
    k = 0
    for i, c in enumerate((job.page or {}).get('charts') or []):
        if c is ch:
            k = i
    P = plan(ch, job.w_pt, job.h_pt, n, k)
    L = ch.get('labels') or {}
    lo = (ch.get('options') or {}).get('legend')
    if getattr(P, 'names_dropped', False) and ch.get('_auto_labels') and not L.get('legend') and lo in (None, 'none')             and not ch.get('_legend_user') and len(ch.get('series') or []) >= 2:
        # new data, name_pct labels: some segments show only their % (the name did not fit), so the colours need a
        # legend (critic F5); plan again with a bottom legend
        st0 = sty((L.get('segment') or [{}])[0], C.TextStyle(face='ARIAL', size=10.0))
        L['legend'] = [dict(target=None, lines=[x['name']], style=_style_rec(st0), anchor=dict(swatch_color=x['color']))
                       for x in ch['series']]
        ch['options']['legend'] = dict(position='bottom')
        if ch.get('_auto_labels'):
            fit_categories(ch, job.w_pt, job.h_pt)
        P = plan(ch, job.w_pt, job.h_pt, n, k)
    resolve_overlaps(P)
    draw(job, P)


OVERLAP_MIN = 2.0      # two planned layout boxes that share more than this in both axes would print text on text


def resolve_overlaps(P):
    """final overlap pass over the planned text (ADR-0023 S6, critic F1): a label whose layout box shares more than
    OVERLAP_MIN pt in both axes with an earlier label moves one or two rows up, else one row down; when no row is free it
    is left out and a note goes to stderr. Segment labels (inside their segment, staggered by seg_label) are not moved,
    but a later label never prints on them."""
    def ov(a, b):
        return min(a[2], b[2]) - max(a[0], b[0]) > OVERLAP_MIN and min(a[3], b[3]) - max(a[1], b[1]) > OVERLAP_MIN
    placed, keep, changes = [], [], []
    for op in P.ops:
        b = text_box(op)
        if b is None:
            keep.append(op)
            continue
        if not any(ov(b, q) for q in placed):
            placed.append(b); keep.append(op)
            continue
        role = op[8]
        if role in ('segment', 'axis_tick'):
            placed.append(b); keep.append(op)
            continue
        st = op[4]
        p = lp(st)
        done = False
        for d in (-p, -2 * p, p):
            nb = (b[0], b[1] + d, b[2], b[3] + d)
            if nb[1] < 0 or (P.H and nb[3] > P.H):
                continue
            if not any(ov(nb, q) for q in placed):
                op = op[:3] + (op[3] + d,) + op[4:]
                placed.append(nb); keep.append(op); done = True
                break
        if done:
            changes.append((b, d))
        else:
            changes.append((b, None))
            sys.stderr.write('marimekko: note: %r (%s) left out: it would print on another label\n' %(op[1], role))
    # a leader starts at the left edge of its label, at the first line's centre: it follows a moved label (the run and
    # the leg end move, the leg's foot stays in the segment) and goes with a left-out one (critic r3 F2: orphan leaders)
    out = []
    for op in keep:
        if op[0] == 'line' and op[3] == 'leader' and len(op[1]) >= 3:
            pts = op[1]
            hit = next(((b, d) for b, d in changes if abs(pts[0][0] - b[0]) < 1.5 and b[1] - 1.0 <= pts[0][1] <= b[3] + 1.0),
                       None)
            if hit is not None:
                if hit[1] is None:
                    continue
                d = hit[1]
                pts = [(pts[0][0], pts[0][1] + d), (pts[1][0], pts[1][1] + d)] + list(pts[2:])
                op = (op[0], pts) + op[2:]
        out.append(op)
    P.ops = out


def main(argv):
    """python src/gen/marimekko.py <page.json> [<page2.json> ...] [--render]
    Each page.json = one slide: {"title": str, "subtitle": str, "source": str, "charts": [<chart record>]}, the chart
    record in the gen_data shape or the minimal shape of normalize(). Several files make several slides of ONE deck.
    Writes PROTO/gen/marimekko_cli.pptx (overwritten each run; the picture-test deck is left alone) and, with --render,
    PNGs in PROTO/gen/marimekko_cli/ under the shared render lock."""
    import json, subprocess, glob
    files = [a for a in argv if not a.startswith('--')]
    if not files:
        print(main.__doc__)
        return 1
    prs = C.new_deck()
    import marimekko_furniture as MF
    for f in files:
        pg = json.load(open(f, encoding='utf-8'))
        if isinstance(pg, dict) and 'charts' not in pg and pg.get('stacks'):
            pg = {'charts': [pg]}          # a bare chart record is a page with that one chart (critic F6)
        if not isinstance(pg, dict) or not isinstance(pg.get('charts'), list) or not pg['charts']:
            print('error: %s: a page needs "charts": [<chart record>] (or give one chart record with "stacks")' % os.path.basename(f))
            return 2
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
