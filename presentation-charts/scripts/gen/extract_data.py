"""src/gen/extract_data.py - write gen_data/slideNNN.json: ONLY what a user would hand over for a gallery slide.

Usage:  python src/gen/extract_data.py              all 290 slides (about 1 minute; chunk with A B)
        python src/gen/extract_data.py 37 261 210   some slides
        python src/gen/extract_data.py 1 145 --range  slides 1..145
        python src/gen/extract_data.py --report     coverage per type -> gen_results/_extract_coverage.json

Contents of one file (no EMF coordinate or size anywhere; every chart number is a data value):
  slide, chart_type, variant, is_dashboard, layout (slide layout file)
  title / subtitle / source: {paras: [{pPr, runs: [{text, rPr, latin, color, hlink}], end_rPr}], bodyPr_xml, xfrm_emu?}
      text and formatting as typed in PowerPoint; xfrm_emu only when the slide moved the box away from the layout.
  extras: [{text}]          other native text shapes (not generated; listed so nothing is silently lost)
  charts[k]:
      placement_emu            where the chart sits on the slide (the slide XML picture box: a slide-layout choice, not
                               the EMF; the plot area, bars and labels inside it are computed by the builder)
      chart_type, variant, features, semantic, options (catalog feature_details with coordinates scrubbed), orientation
          options.plot_area  {L, T, R, B, unit: 'pt'}: the plot frame's edge positions in pt, chart box top-left origin
                             (ADR-0022: a chart SETTING the gallery author set by dragging the plot area)
          options.bar_gap    gap / bar size (the unit of layout.gap_ratio); options.cluster_gap for clustered charts
          options.settings_source  where those came from: 'measured' (the original's frame; the deck's chart settings,
                             MEKKOXML, are encrypted) | None when not fillable
      style: {font, label_pt, separator_width_pt}
      series: [{name, color}]
      stacks: [{id, category, total, width, segments: [{id, series, value, share, color, label, hairline}]}]
      points / slices / lines_data / items   (recovered values of non-stacked types; value domain only)
      value_axis: {orient, pct, scale, ticks: [{text, value}]}
      labels: {role: [{target, lines, style, anchor}]}   every printed string, grouped per target, line breaks kept
      formats: {role: B1 format inferred from its numeric labels}
      pens: [{role, color, width_pt, dash, dash_pattern, count}]
      extract: {status: full|partial, problems: [...]}
Sources: the full Rebuild Specs (PROTO/full/specs, written by `python src/full_run.py specs`; regenerated here if
missing), catalog.json and the slide XML of the original deck (furniture text). Coordinates are used internally only
to group lines and attach unattached strings to a stack / row, and are never written.
"""
import os, sys, json, re, collections, statistics
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE); sys.path.insert(0, os.path.dirname(HERE))
import common as C                                   # noqa: E402
from lxml import etree                               # noqa: E402

A = C.A
P_NS = 'http://schemas.openxmlformats.org/presentationml/2006/main'
SCRUB = {'x', 'y', 'cx', 'cy', 'r', 'r_in', 'rect', 'geom', 'pts', 'subpaths', 'pos', 'y_pt', 'x_pt', 'box', 'box_emu',
         'bbox', 'm', 'i', 'origin', 'area', 'emf', 'dup_i', 'label_ids', 'x0', 'x1', 'y0', 'y1', 'xs', 'ys', 'left',
         'right', 'top', 'bottom', 'baseline', 'baselines', 'positions', 'offset_pt', 'gap_pt', 'length_pt', 'extent'}
ASC = {'ARIAL': 0.9053, 'CENTURY GOTHIC': 0.9712, 'CALIBRI': 0.9521, 'VERDANA': 1.0054}
DROP_RPR = {'lang', 'dirty', 'err', 'noProof', 'smtClean', 'altLang', 'kumimoji'}


def scrub(o):
    if isinstance(o, dict):
        return {k: scrub(v) for k, v in o.items() if k not in SCRUB}
    if isinstance(o, list):
        return [scrub(v) for v in o]
    return o


# ------------------------------------------------------------------------------------------------ furniture (slide XML)
def _color(sf):
    if sf is None:
        return None
    for c in sf:
        tag = etree.QName(c).localname
        if tag == 'srgbClr':
            return c.get('val')
        if tag in ('schemeClr', 'prstClr', 'sysClr'):
            d = dict(kind=tag, val=c.get('val'))
            for m in c:
                d[etree.QName(m).localname] = m.get('val')
            return d
    return None


def _run(rp, part):
    r = {}
    if rp is None:
        return r
    r['rPr'] = {k: v for k, v in rp.attrib.items() if k not in DROP_RPR}
    col = _color(rp.find('{%s}solidFill' % A))
    if col:
        r['color'] = col
    for fk in ('latin', 'ea', 'cs'):
        e = rp.find('{%s}%s' % (A, fk))
        if e is not None:
            r[fk] = e.get('typeface')
    h = rp.find('{%s}hlinkClick' % A)
    if h is not None:
        rid = h.get('{%s}id' % C.R_NS)
        try:
            r['hlink'] = part.rels[rid].target_ref if rid else None
        except Exception:
            r['hlink'] = None
    return r


def text_block(shape, xfrm_from_slide):
    tx = shape._element.find('.//{%s}txBody' % P_NS)
    if tx is None:
        return None
    bp = tx.find('{%s}bodyPr' % A)
    paras = []
    for p in tx.findall('{%s}p' % A):
        pp = p.find('{%s}pPr' % A)
        para = dict(pPr={k: v for k, v in pp.attrib.items()} if pp is not None and pp.attrib else {}, runs=[])
        for el in p:
            tag = etree.QName(el).localname
            if tag == 'r':
                rr = _run(el.find('{%s}rPr' % A), shape.part)
                rr['text'] = el.findtext('{%s}t' % A) or ''
                para['runs'].append(rr)
            elif tag == 'br':
                rr = _run(el.find('{%s}rPr' % A), shape.part); rr['br'] = True
                para['runs'].append(rr)
            elif tag == 'fld':
                rr = _run(el.find('{%s}rPr' % A), shape.part); rr['text'] = el.findtext('{%s}t' % A) or ''
                para['runs'].append(rr)
        ep = p.find('{%s}endParaRPr' % A)
        if ep is not None:
            para['end_rPr'] = {k: v for k, v in ep.attrib.items() if k not in DROP_RPR}
        paras.append(para)
    blk = dict(paras=paras, text='\n'.join(''.join(r.get('text', '') for r in p['runs']) for p in paras))
    if bp is not None:
        blk['bodyPr_xml'] = etree.tostring(bp).decode()
    if xfrm_from_slide:
        blk['xfrm_emu'] = [shape.left, shape.top, shape.width, shape.height]
    return blk


_PRS = {}


def src_slide(n):
    if 'p' not in _PRS:
        from pptx import Presentation
        _PRS['p'] = Presentation(C.SRC_DECK)
    return _PRS['p'].slides[n - 1]


def furniture_of(n, ps):
    sl = src_slide(n)
    out = dict(title=None, subtitle=None, source=None, extras=[])
    src_x = (ps.get('source') or {}).get('xfrm')
    chart_ids = set()
    for sh in sl.shapes:
        if sh._element.findall('.//{%s}blipFill' % A) and any(
                (b.get('{%s}embed' % C.R_NS) and sl.part.related_part(b.get('{%s}embed' % C.R_NS)).partname.endswith('.emf'))
                for b in sh._element.findall('.//{%s}blipFill/{%s}blip' % (A, A))):
            chart_ids.add(sh.shape_id)
    for sh in sl.shapes:
        if sh.shape_id in chart_ids:
            continue
        if sh.is_placeholder:
            t = str(sh.placeholder_format.type)
            if 'TITLE' in t and 'SUB' not in t:
                out['title'] = text_block(sh, (ps.get('title') or {}).get('xfrm_from') == 'slide'); continue
            if 'SUBTITLE' in t or sh.placeholder_format.idx == 1:
                if out['subtitle'] is None:
                    out['subtitle'] = text_block(sh, (ps.get('subtitle') or {}).get('xfrm_from') == 'slide'); continue
        if src_x and [sh.left, sh.top, sh.width, sh.height] == list(src_x):
            out['source'] = text_block(sh, True); continue
        if getattr(sh, 'has_text_frame', False) and sh.text_frame.text.strip() and sh.name != 'btfpLayoutConfig':
            out['extras'].append(dict(name=sh.name, text=sh.text_frame.text))
        elif getattr(sh, 'has_table', False) and sh.has_table:
            out['extras'].append(dict(name=sh.name, table=True))
    return out


# ------------------------------------------------------------------------------------------------ chart data
def load_spec(n):
    p = os.path.join(C.SPECS, 'slide%03d.json' % n)
    if not os.path.exists(p):
        import emf_to_spec as ES
        os.makedirs(C.SPECS, exist_ok=True)
        cat, sty, der = ES.load('catalog.json'), ES.load('style.json'), ES.load('_derived_features.json')
        json.dump(ES.slide_spec(n, cat, sty, der), open(p, 'w', encoding='utf-8'), ensure_ascii=False)
    return json.load(open(p, encoding='utf-8'))


def _base(L):
    return L['y'] + ASC.get((L['font'] or 'ARIAL').upper(), 0.92) * L['size_pt']


def _xc(L):
    return L['x'] + L['size_pt'] / 6 + C.text_width(L['text'], C.TextStyle(face=(L['font'] or 'ARIAL').upper(), size=L['size_pt'],
                                                                            bold=L['bold'], italic=L['italic'])) / 2


def _style(L):
    return dict(font=(L['font'] or 'ARIAL').upper(), size_pt=L['size_pt'], bold=bool(L['bold']), italic=bool(L['italic']),
                underline=bool(L['underline']), color=L['color'] or '000000', angle_deg=round(L.get('angle_deg') or 0.0, 1))


def group_blocks(labels):
    """split a list of labels (one role) into multi-line blocks: same style, centres within 0.6 em (or same left
    edge), consecutive baselines <= 1.35 x size apart. Returns blocks in reading order."""
    ls = sorted(labels, key=lambda L: (_base(L), L['x']))
    blocks = []
    for L in ls:
        s = L['size_pt']
        put = None
        for b in blocks:
            last = b[-1]
            if _style(last) != _style(L) or abs(L.get('angle_deg') or 0) > 0.5:
                continue
            db = _base(L) - _base(last)
            if 0 < db <= 1.35 * s and (abs(_xc(L) - _xc(last)) < 0.6 * s * 3 or abs(L['x'] - last['x']) < 0.6 * s):
                put = b
        if put is not None:
            put.append(L)
        else:
            blocks.append([L])
    return sorted(blocks, key=lambda b: (_base(b[0]), b[0]['x']))


def series_name_from(text):
    t = re.sub(r'\(?[-+−]?[$€£]?\d[\d,]*(\.\d+)?\s*[%A-Za-z]{0,2}\)?', ' ', text or '')
    t = re.sub(r'\s+', ' ', t).strip(' :=-')
    return t or None


def chart_data(ch, sub):
    labels = [L for L in ch['labels'] if L['role'] != 'blank' and L['text'].strip()]
    problems = []
    seg_by_id = {g['id']: g for s in ch['stacks'] for g in s['segments']}
    st_by_id = {s['id']: s for s in ch['stacks']}
    # ---- labels grouped by (role, target)
    by_rt = collections.defaultdict(list)
    loose = collections.defaultdict(list)
    for L in labels:
        (by_rt[(L['role'], L['attach'])] if L['attach'] else loose[L['role']]).append(L)
    out_labels = collections.defaultdict(list)
    for (role, tgt), ls in by_rt.items():
        ls = sorted(ls, key=lambda L: (round(_base(L), 1), L['x']))
        out_labels[role].append(dict(target=tgt, lines=[L['text'] for L in ls], style=_style(ls[0])))
    # loose strings: blocks, anchored to the nearest stack (and a row index for row cells)
    ori = ch.get('orientation') or 'v'
    def nearest_stack(L):
        if not ch['stacks']:
            return None
        c = _xc(L) if ori == 'v' else _base(L) - 0.35 * L['size_pt']
        k = 0 if ori == 'v' else 1
        return min(ch['stacks'], key=lambda s: abs(s['rect'][k] + s['rect'][k + 2] / 2 - c))['id']
    swatches = [o for o in ch['other_fills'] if o.get('role') == 'legend_swatch']
    for role, ls in loose.items():
        blocks = group_blocks(ls)
        rows = sorted({round(_base(b[0]) / 3) for b in blocks})
        for b in blocks:
            rec = dict(target=None, lines=[L['text'] for L in b], style=_style(b[0]))
            if role in ('data_row_cell', 'side_column_cell', 'cagr_cell', 'gantt_cell', 'data_row_caption'):
                rec['anchor'] = dict(row=rows.index(round(_base(b[0]) / 3)), stack=nearest_stack(b[0]) if role != 'data_row_caption' else None)
            elif role == 'legend' and swatches:
                L = b[0]
                sw = min(swatches, key=lambda o: abs(o['geom'][1] + o['geom'][3] / 2 - (_base(L) - 0.35 * L['size_pt'])) +
                         abs(o['geom'][0] + o['geom'][2] - L['x']) * 0.5)
                rec['anchor'] = dict(swatch_color=sw['fill'])
            elif role in ('annotation', 'free', 'point_label', 'axis_title', 'group_label', 'marker', 'series_end_label',
                          'series_start_label', 'series_point_label', 'stack_bottom'):
                rec['anchor'] = dict(near_stack=nearest_stack(b[0]))
            out_labels[role].append(rec)
    nfree = len(loose.get('free', []))
    if nfree:
        problems.append('%d free strings (no role)' % nfree)
    # ---- series names and colours
    legend_by_fill = {}
    for rec in out_labels.get('legend', []):
        c = (rec.get('anchor') or {}).get('swatch_color')
        if c and c not in legend_by_fill:
            legend_by_fill[c] = ' '.join(rec['lines'])
    seg_label = {rec['target']: rec for rec in out_labels.get('segment', []) if rec['target'] in seg_by_id}
    stacks = []
    series_fill = collections.defaultdict(collections.Counter)
    for s in ch['stacks']:
        cat = [r for r in out_labels.get('category', []) if r['target'] == s['id']]
        top = [r for r in out_labels.get('stack_top', []) + out_labels.get('stack_end', []) if r['target'] == s['id']]
        segs = []
        for g in s['segments']:
            lab = seg_label.get(g['id'])
            txt = ' '.join(lab['lines']) if lab else None
            name = series_name_from(txt) if txt else None
            name = name or legend_by_fill.get(g['fill']) or ('#' + g['fill'])
            series_fill[name][g['fill']] += 1
            segs.append(dict(id=g['id'], series=name, value=g.get('value'), share=g.get('share'), color=g['fill'],
                             label=lab['lines'] if lab else None, hairline=bool(g.get('hairline'))))
            if g.get('value') is None and g.get('share') is None and not (ch.get('recovery') or {}).get('items')                     and ch['chart_type'] not in ('pie', 'harvey_ball_table', 'gantt'):
                problems.append('segment %s has no value' % g['id'])
        vals = [x['value'] for x in segs if x['value'] is not None]
        width = (sum(vals) if ch['chart_type'] == 'marimekko' and len(vals) == len(segs) else None)
        stacks.append(dict(id=s['id'], category=[' '.join(r['lines']) for r in cat] or None,
                           total=[' '.join(r['lines']) for r in top] or None,
                           width=width if width is not None else s.get('width_share'),
                           width_kind='value' if width is not None else 'relative',
                           total_label_value=s.get('total_label_value'), segments=segs))
    # an unlabelled segment takes the name its fill carries elsewhere in the chart (legend, else labelled segments)
    named_by_fill = collections.defaultdict(collections.Counter)
    for nm, cnt in series_fill.items():
        if not nm.startswith('#'):
            for f, k in cnt.items():
                named_by_fill[f][nm] += k
    for s in stacks:
        for g in s['segments']:
            if g['series'].startswith('#') and named_by_fill.get(g['color']):
                old = g['series']
                g['series'] = named_by_fill[g['color']].most_common(1)[0][0]
                series_fill[g['series']][g['color']] += 1
                series_fill[old][g['color']] -= 1
    series = [dict(name=n, color=c.most_common(1)[0][0]) for n, c in series_fill.items() if sum(c.values()) > 0]
    # a gallery column's width is its own data value. Where the segment values of a column are shares (each column sums to
    # about 100) or do not add up to the column's width, the width the user typed is not their sum: take the width from the
    # original column width share (a value-domain number, relative: width_kind 'relative'; ADR-0022)
    if ch['chart_type'] in ('marimekko', 'bar_mekko', 'stacked_bar_mekko') and len(stacks) > 1:
        ws_ = [s_.get('width') for s_ in stacks]
        sh_ = [st_.get('width_share') for st_ in ch['stacks']]
        if all(isinstance(w_, (int, float)) and w_ > 0 for w_ in ws_) and all(isinstance(v_, (int, float)) and v_ > 0 for v_ in sh_):
            a_ = [w_ / sum(ws_) for w_ in ws_]
            b_ = [v_ / sum(sh_) for v_ in sh_]
            if any(abs(x_ - y_) > max(0.004, 0.1 * y_) for x_, y_ in zip(a_, b_)):
                pct = all(abs(w_ - 100.0) < 1.0 for w_ in ws_)
                if pct:
                    k_ = 100.0
                else:
                    ks_ = sorted(w_ / v_ for w_, v_, x_, y_ in zip(ws_, b_, a_, b_) if abs(x_ - y_) <= max(0.004, 0.1 * y_))
                    k_ = ks_[len(ks_) // 2] if ks_ else sum(ws_)
                for s_, v_ in zip(stacks, b_):
                    s_['width'] = round(v_ * k_, 4)
                    s_['width_kind'] = 'relative'
    # ---- value axis (no positions)
    va = ch.get('value_axis')
    vax = None
    if va:
        vax = dict(orient=va.get('orient'), pct=va.get('pct'), scale=va.get('scale'),
                   ticks=[dict(text=t['text'], value=t.get('value')) for t in va.get('ticks', [])])
    # ---- recovered values of non-stacked types (value domain only)
    rec = ch.get('recovery') or {}
    extra = {}
    if rec.get('items'):
        key = {'points': 'points', 'pie': 'slices', 'polyline': 'lines_data', 'area': 'areas'}.get(rec.get('kind'), 'items')
        extra[key] = scrub(rec['items'])
    # ---- formats per role (from numeric labels)
    formats = {}
    for role in ('segment', 'stack_top', 'stack_end', 'axis_tick', 'data_row_cell', 'point_label', 'slice_label', 'cagr_cell'):
        fs = [C.infer_format(l) for r in out_labels.get(role, []) for l in r['lines']]
        fs = [json.dumps(f, sort_keys=True) for f in fs if f]
        if fs:
            formats[role] = json.loads(collections.Counter(fs).most_common(1)[0][0])
    # ---- pens by role (no coordinates)
    pens = collections.Counter()
    for l in ch['lines']:
        pens[(l['role'], l['color'], round(l['width_pt'], 3), l['dash'], json.dumps(l.get('dash_pattern')))] += 1
    pens = [dict(role=k[0], color=k[1], width_pt=k[2], dash=k[3], dash_pattern=json.loads(k[4]), count=v)
            for k, v in sorted(pens.items(), key=lambda kv: -kv[1])]
    # ---- style
    sz = collections.Counter((L['font'] or 'ARIAL').upper() for L in labels)
    lp = collections.Counter(L['size_pt'] for L in labels if L['role'] in ('segment', 'category', 'stack_top', 'stack_end'))
    sep = [p for p in pens if p['role'] == 'separator']
    v = ch.get('validation') or {}
    if v.get('items_total') and v.get('items_valued', 0) < v['items_total']:
        problems.append('values recovered for %d of %d items' % (v.get('items_valued', 0), v['items_total']))
    if not v.get('generate_ok'):
        problems.append('spec generate_ok is False')
    out = dict(placement_emu=list(ch['box_emu']), chart_type=ch['chart_type'], variant=ch.get('variant'),
               features=ch.get('features') or (sub or {}).get('features'), semantic=(sub or {}).get('semantic'),
               options=scrub((sub or {}).get('feature_details') or {}), orientation=ori,
               style=dict(font=sz.most_common(1)[0][0] if sz else 'ARIAL',
                          label_pt=lp.most_common(1)[0][0] if lp else (statistics.median([L['size_pt'] for L in labels]) if labels else 10),
                          separator_width_pt=sep[0]['width_pt'] if sep else None),
               series=series, stacks=stacks, value_axis=vax, labels=dict(out_labels), formats=formats, pens=pens)
    out.update(extra)
    # a chart with no data at all
    if not stacks and not extra and ch['chart_type'] != 'harvey_ball_table':
        problems.append('no data items')
    # dedupe problem list
    pr = list(dict.fromkeys(problems))
    out['extract'] = dict(status='full' if not pr else 'partial', problems=pr[:12])
    return out


COV = {}      # slide -> [coverage record per chart] of this run (written to gen_results/_settings_coverage.json)


# ------------------------------------------------------------------------------------------------ chart settings (ADR-0022)
def chart_settings(spec_chart, out):
    """{'plot_area': {...}, 'bar_gap': r, 'cluster_gap': r?} for one chart, or ({}, reason) when it cannot be filled.
    Source: the deck's own chart settings are encrypted (MEKKOXML tag), so the settings are taken from the measured plot
    frame of the original chart (layout_truth.chart_truth: the same frame layout.py returns) and the measured bar gap.
    The gap is refined so that layout.compute_slots reproduces the measured bars within the 0.5 pt bar."""
    import layout_truth as LT
    import layout as LY
    tr = LT.chart_truth(spec_chart)
    if tr is None:
        return {}, 'no plot frame (no stacks, lines or points to measure)'
    x0, y0, x1, y1 = tr['plot']
    st = {'plot_area': {'L': round(x0, 2), 'T': round(y0, 2), 'R': round(x1, 2), 'B': round(y1, 2), 'unit': 'pt'}}
    t = out.get('chart_type')
    slots = [s for s in tr['slots'] if s]
    if tr['kind'] != 'stack' or t in LY.NO_SLOT_TYPES:
        return st, None                      # no bar slots on this type: bar_gap does not apply
    if len(slots) != len(out.get('stacks') or []):
        return st, 'bar_gap: %d of %d bars measured' % (len(slots), len(out.get('stacks') or []))
    if len(slots) < 2:
        st['bar_gap'] = 0.0                  # one bar: the gap cannot be measured; 0 makes the bar fill the plot frame
        return st, 'bar_gap: one bar, gap not measurable; 0 used so the bar fills the plot frame'
    o = dict(out.get('options') or {})
    orient = out.get('orientation') or 'v'
    start, ext = (x0, x1 - x0) if orient == 'v' else (y0, y1 - y0)
    clustered = bool((o.get('gap_columns') or {}).get('at')) and t in LY.CLUSTER_TYPES
    key = 'cluster_gap' if clustered else 'bar_gap'
    order = sorted(range(len(slots)), key=lambda i: slots[i][0])
    brk = set((o.get('gap_columns') or {}).get('at') or [])
    gaps, sizes = [], []
    for a, b in zip(order, order[1:]):
        g = slots[b][0] - (slots[a][0] + slots[a][1])
        sizes.append(slots[a][1])
        if min(a, b) in brk:
            continue
        gaps.append(g)
    sizes = sorted(s[1] for s in slots)
    med = lambda v: sorted(v)[len(v) // 2] if v else 0.0       # noqa: E731
    base = [g for g in gaps if g > 0.2]
    if clustered:
        bg = [slots[b][0] - (slots[a][0] + slots[a][1]) for a, b in zip(order, order[1:]) if min(a, b) in brk]
        r0 = med(bg) / max(med(sizes), 1e-6)
    else:
        r0 = med(base) / max(med(sizes), 1e-6) if base else 0.0

    if t in LY.WIDTH_TYPES:
        # gallery widths: the stack width in gen_data is not always the original's (a width-encoded chart whose widths are
        # not the sum of its values), so the gap is measured directly (bars normally touch: 0), not fitted to the slots
        mean_size = sum(s_[1] for s_ in slots) / len(slots)
        gg = [g for g in base if g > 0.05]            # base: the gaps between neighbours, breaks excluded
        st['bar_gap'] = round(med(gg) / mean_size, 4) if gg and med(gg) / mean_size >= 0.005 else 0.0
        bg_ = [slots[b_][0] - (slots[a_][0] + slots[a_][1]) for a_, b_ in zip(order, order[1:]) if min(a_, b_) in brk]
        if bg_:                                  # a gap_columns break in a gallery: a plain gap (layout.compute_slots)
            st['cluster_gap'] = round(max(med(bg_), 0.0) / mean_size, 4)
        c = dict(out, options=dict(o, bar_gap=st['bar_gap'], **({'cluster_gap': st['cluster_gap']} if 'cluster_gap' in st else {})))
        sl, _, _ = LY.compute_slots(c, start, ext)
        st['_slot_err_pt'] = round(max(max(abs(p[0] - q[0]), abs(p[0] + p[1] - q[0] - q[1])) for p, q in zip(sl, slots)), 2)             if len(sl) == len(slots) else None
        return st, None

    def err(r):
        c = dict(out, options=dict(o, **{key: r}))
        sl, _, _ = LY.compute_slots(c, start, ext)
        if len(sl) != len(slots):
            return 1e9
        return max(max(abs(p[0] - q[0]), abs(p[0] + p[1] - q[0] - q[1])) for p, q in zip(sl, slots))

    best_r, best_e = r0, err(r0)
    for k in range(-60, 61):
        r = max(0.0, r0 + k * 0.001)
        e = err(r)
        if e < best_e - 1e-9:
            best_r, best_e = r, e
    if best_r < 0.005 and err(0.0) <= best_e + 0.05:
        best_r = 0.0
    st[key] = round(best_r, 4)
    if clustered:
        st['bar_gap'] = 0.0
    st['_slot_err_pt'] = round(best_e, 2)
    return st, None


def extract(n, cat, sty):
    spec = load_spec(n)
    ps = sty['per_slide'][str(n)]
    ce = cat[n]
    subs = {s['emf']: s for s in ce.get('sub_charts', [])}
    fur = furniture_of(n, ps)
    page = dict(slide=n, chart_type=ce['chart_type'], variant=ce.get('variant'), is_dashboard=ce.get('is_dashboard'),
                layout=ps.get('layout'), title=fur['title'], subtitle=fur['subtitle'], source=fur['source'],
                extras=fur['extras'], charts=[])
    for ch in spec['charts']:
        try:
            cd = chart_data(ch, subs.get(ch['emf']))
            try:
                st, why = chart_settings(ch, cd)
            except Exception as ex2:       # noqa: BLE001
                st, why = {}, 'exception: %r' % ex2
            err = st.pop('_slot_err_pt', None)
            cd['options'] = dict(cd.get('options') or {}, **st)
            if st:
                cd['options']['settings_source'] = 'measured'      # provenance only; the diagnostics stay out of gen_data
            COV.setdefault(n, []).append(dict(k=len(page['charts']), type=cd.get('chart_type'), plot_area='plot_area' in st,
                                              bar_gap='bar_gap' in st, cluster_gap='cluster_gap' in st, slot_err_pt=err,
                                              problem=why))
            page['charts'].append(cd)
        except Exception as ex:
            page['charts'].append(dict(chart_type=ch.get('chart_type'), placement_emu=list(ch['box_emu']),
                                       extract=dict(status='failed', problems=['exception: %r' % ex])))
    if not page['charts']:
        page['extract'] = dict(status='failed', problems=['no Chart Picture on the slide'])
    else:
        sts = [c['extract']['status'] for c in page['charts']]
        page['extract'] = dict(status='full' if all(s == 'full' for s in sts) else ('failed' if 'failed' in sts else 'partial'),
                               problems=[p for c in page['charts'] for p in c['extract']['problems']][:20])
    os.makedirs(C.GEN_DATA, exist_ok=True)
    json.dump(page, open(os.path.join(C.GEN_DATA, 'slide%03d.json' % n), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    return page


def report():
    rows = []
    for n in range(1, 291):
        p = os.path.join(C.GEN_DATA, 'slide%03d.json' % n)
        if not os.path.exists(p):
            rows.append(dict(slide=n, status='missing')); continue
        d = json.load(open(p, encoding='utf-8'))
        rows.append(dict(slide=n, type=d['chart_type'], status=d['extract']['status'], problems=d['extract']['problems']))
    by = collections.defaultdict(collections.Counter)
    for r in rows:
        by[r.get('type', '?')][r['status']] += 1
    out = dict(per_type={t: dict(c) for t, c in sorted(by.items(), key=lambda kv: -sum(kv[1].values()))},
               totals=dict(collections.Counter(r['status'] for r in rows)),
               not_full=[r for r in rows if r['status'] != 'full'])
    json.dump(out, open(os.path.join(C.GEN_RESULTS, '_extract_coverage.json'), 'w', encoding='utf-8'), indent=1, ensure_ascii=False)
    print('%-28s %5s %5s %7s %6s' % ('type', 'n', 'full', 'partial', 'failed'))
    for t, c in out['per_type'].items():
        print('%-28s %5d %5d %7d %6d' % (t, sum(c.values()), c.get('full', 0), c.get('partial', 0), c.get('failed', 0)))
    print('totals', out['totals'])
    for r in out['not_full']:
        print('  %3d %-24s %-8s %s' % (r['slide'], r.get('type', ''), r['status'], '; '.join(r.get('problems', [])[:3])))
    return out


if __name__ == '__main__':
    args = [a for a in sys.argv[1:] if not a.startswith('--')]
    if '--report' in sys.argv:
        report(); sys.exit(0)
    cat = {e['slide']: e for e in json.load(open(os.path.join(C.W, 'reference', 'catalog.json'), encoding='utf-8'))}
    sty = C.style()
    if '--range' in sys.argv:
        ns = list(range(int(args[0]), int(args[1]) + 1))
    else:
        ns = [int(a) for a in args] or list(range(1, 291))
    import time
    t = time.time()
    for n in ns:
        p = extract(n, cat, sty)
        print(n, p['chart_type'], p['extract']['status'], '; '.join(p['extract']['problems'][:2]))
    print('extracted', len(ns), 'slides in', round(time.time() - t, 1), 's')
    cp = os.path.join(C.GEN_RESULTS, '_settings_coverage.json')
    try:
        old = json.load(open(cp, encoding='utf-8'))
    except Exception:
        old = {}
    old.update({str(k): v for k, v in COV.items()})
    json.dump(dict(sorted(old.items(), key=lambda kv: int(kv[0]))), open(cp, 'w', encoding='utf-8'), indent=1)
