"""src/gen/stacked_column_100_values.py - make a 100% stacked column chart from PLAIN NUMBERS.

    python src/gen/stacked_column_100_values.py my_chart.json [--out deck.pptx] [--render]
    python src/gen/stacked_column_100_values.py --example            # prints a worked example JSON

from_values(spec) turns {categories, series, values, options} into the gen_data page record the builder reads
(src/gen/stacked_column_100.py): ids, shares, label lines with their style, number formats, pens, value axis ticks,
legend records. The plot frame, bar gap, label fitting (inside / elbow leader / right leader / suppress), category wrapping
and legend placement are the builder's computed defaults: there is no GIVEN entry for a new chart (that table only holds
the gallery's hand-moved layout).

Input JSON (every key but categories, series and values is optional):
  title, subtitle, source          furniture text (source without "Source: " is prefixed with it)
  categories   ["2019", "2020"]    one column each, left to right
  series       ["Mobile", {"name": "Desktop", "color": "A9CF41"}]    bottom of the stack first
  values       [[45, 60], [40, 68]]   values[series][category]; each column is shown as 100 %
  options      labels      "name_pct" (default) | "pct" | "value" | "value_pct" | "name" | "name_value" | "none"
               decimals    decimals of the percentages (default 0)
               value_fmt   {"prefix": "$", "suffix": "B", "decimals": 1, "thousands": ","}   (for value labels and totals)
               totals      false | true (column sums, default false) | ["554", "585"] (your own strings)
               legend      "right" (default for 3+ series) | "bottom" | "inline" (names beside the last column) | "none"
               axis        true | false (default false): the 0-100 % value axis with ticks
               connectors  true | false (default false): dashed lines joining the same series in neighbouring columns
               font, size  chart font ("ARIAL", "CENTURY GOTHIC", "CALIBRI", "VERDANA") and label size in pt (default ARIAL 10)
               box_pt      [x, y, w, h] of the chart on the slide in pt (default: the gallery's chart box)
               plot_area   the reference-tool plot-area setting, used exactly: {"L": 87.5, "T": 61.3, "R": 525.0, "B": 311.2, "unit": "pt"}
                           (edge POSITIONS in pt from the chart box top-left, ADR-0022). Also accepted: a template name
                           "ref_default" | "compact" | "fill", or {"L": .135, "T": .16, "R": .19, "B": .19} insets as
                           fractions of the box. Absent: the family default frame for the furniture class.
               bar_gap     gap between columns / column width (the reference tool "gap between bars"; default 0.5; 0.11 profile)
               min_label_pct   hide a segment label under this share (default none; the builder already suppresses what
                           cannot be placed without overlap)
"""
import os, sys, json, copy
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE); sys.path.insert(0, os.path.dirname(HERE))
import stacked_column_gdi as C                      # noqa: E402
import mosaic_palette as MP          # noqa: E402  (Stacks group: new-data series colours, no repeats up to 35)

EXAMPLE = {
    'title': 'Where Skiers Come From',
    'subtitle': 'Western Europe and North America supply most visits at every resort size.',
    'source': 'Company information',
    'categories': ['Small resorts (under 100k visits)', 'Medium resorts', 'Large resorts', 'Mega resorts (over 1M visits per year)'],
    'series': [{'name': 'Local', 'color': '3AA6B3'}, {'name': 'Regional', 'color': 'A9CF41'}, 'Domestic tourists',
               {'name': 'International', 'color': 'FF9C52'}, 'Other'],
    'values': [[62, 48, 35, 21], [20, 27, 30, 28], [12, 14, 20, 29], [5, 9, 12, 20], [1, 2, 3, 2]],
    'options': {'labels': 'pct', 'totals': ['120k', '1.4M', '5.8M', '31M'], 'legend': 'right', 'axis': True, 'connectors': True},
}


def _run(text, sz=None):
    return {'rPr': ({'sz': str(int(sz * 100))} if sz else {}), 'text': text}


def _block(text, sz=None, xfrm=None):
    d = {'paras': [{'pPr': {}, 'runs': [_run(text, sz)]}], 'text': text}
    return d


def _style(font, size, color='000000', bold=False):
    return dict(font=font, size_pt=float(size), bold=bold, italic=False, underline=False, color=color, angle_deg=0.0)


def from_values(spec):
    """plain numbers -> page record (the gen_data slideNNN.json shape, one stacked_column_100 chart)."""
    cats = [str(c) for c in spec['categories']]
    ser = []
    for i, s in enumerate(spec['series']):
        d = dict(s) if isinstance(s, dict) else {'name': str(s)}
        d['name'] = str(d['name'])
        d['color'] = (d.get('color') or MP.color(i)).upper().lstrip('#')     # 35 distinct colours (critic F3)
        ser.append(d)
    miss = [(ser[si]['name'] if si < len(ser) else si, cats[ci] if ci < len(cats) else ci)
            for si, row in enumerate(spec['values']) for ci, v in enumerate(row)
            if v is None or (isinstance(v, str) and not v.strip())]
    if miss:
        # rule 2: a chart with missing values is refused, never drawn with a guess (0 would be a real value)
        raise ValueError('missing value(s) (series / category): %s; give a number (0 for none) for every cell'
                         % ', '.join('%s / %s' % m for m in miss[:6]))
    vals = [[float(v) for v in row] for row in spec['values']]
    if len(vals) != len(ser) or any(len(r) != len(cats) for r in vals):
        raise ValueError('values must be %d series x %d categories' % (len(ser), len(cats)))
    if any(v < 0 for r in vals for v in r):
        raise ValueError('a 100% stacked column cannot show negative values (use stacked_column)')
    zero = [cats[ci] for ci in range(len(cats)) if not any(vals[si][ci] for si in range(len(ser)))]
    if zero:
        # a column whose values are all 0 has no shares (0 / 0): refused, never drawn as an empty 100 % column (critic r3)
        raise ValueError('category %s has only zero values: a 100%% column needs a total above 0 (leave the category '
                         'out)' % ', '.join(repr(z) for z in zero[:4]))
    o = dict(spec.get('options') or {})
    font = (o.get('font') or 'ARIAL').upper()
    size = float(o.get('size') or 10)
    dec = int(o.get('decimals') or 0)
    vfmt = dict(o.get('value_fmt') or {})
    lab = o.get('labels', 'name_pct')
    legend = o.get('legend') or ('right' if len(ser) >= 3 else 'bottom')
    if lab == 'name_pct' and legend == 'inline':
        pass
    box = o.get('box_pt')
    placement = [int(round(v * 12700)) for v in box] if box else list(C.CHART_BOX)
    bh = placement[3] / 12700.0
    st = lambda color='000000', bold=False: _style(font, size, color, bold)

    stacks, seg_labels, cat_labels, tops = [], [], [], []
    for ci, c in enumerate(cats):
        tot = sum(vals[si][ci] for si in range(len(ser))) or 1.0
        segs = []
        for si, s in enumerate(ser):
            v = vals[si][ci]
            share = v / tot
            sid = 's%d_%d' % (ci, si)
            segs.append(dict(id=sid, series=s['name'], value=v, share=share, color=s['color'], label=[], hairline=False))
            # a share that rounds to 0 % gets no label (the gallery never prints '0%'; critic F2)
            if lab != 'none' and v > 0 and round(share * 100, dec) > 0 and \
                    not (o.get('min_label_pct') and share * 100 < o['min_label_pct']):
                fields = dict(name=s['name'], value=v, share=share)
                content = {'name_pct': ['name', 'pct'], 'pct': ['pct'], 'value': ['value'], 'value_pct': ['value', 'pct'],
                           'name': ['name'], 'name_value': ['name', 'value']}[lab]
                lines = C.compose(content, fields, dict(value=vfmt, pct=dict(decimals=dec)), ' ')
                if lines:
                    segs[-1]['label'] = lines
                    seg_labels.append(dict(target=sid, lines=lines, style=st(C.text_color(s['color']))))
        stacks.append(dict(id='s%d' % ci, segments=segs))
        cat_labels.append(dict(target='s%d' % ci, lines=[c], style=st()))
        t = o.get('totals')
        if t:
            txt = t[ci] if isinstance(t, (list, tuple)) else C.fmt_value(tot, vfmt)
            tops.append(dict(target='s%d' % ci, lines=[str(txt)], style=st()))
    labels = dict(segment=seg_labels, category=cat_labels)
    if tops:
        labels['stack_top'] = tops
    pens = [dict(role='separator', color='FFFFFF', width_pt=C.separator_width(bh), dash='solid', dash_pattern=None, count=0)]
    chart_opts = {k: o[k] for k in ('plot_area', 'bar_gap') if k in o}     # the user's plot-area / bar-gap settings
    features = ['labels_inside']
    value_axis = None
    if o.get('axis'):
        ticks = [dict(text=('%d%%' % v if v == 100 else str(v)), value=float(v)) for v in (0, 20, 40, 60, 80, 100)]
        value_axis = dict(orient='y', pct=True, scale='linear', ticks=ticks)
        labels['axis_tick'] = [dict(target=None, lines=[t['text']], style=st()) for t in ticks]
        pens += [dict(role='tick', color='000000', width_pt=1.0, dash='solid', dash_pattern=None, count=6),
                 dict(role='axis', color='000000', width_pt=1.0, dash='solid', dash_pattern=None, count=2)]
        features += ['axis_line', 'value_axis_y']
        chart_opts['axis_line'] = dict(count=2, width_pt=[1.0])
    else:
        pens.append(dict(role='axis', color='000000', width_pt=1.0, dash='solid', dash_pattern=None, count=1))
        chart_opts['axis_line'] = dict(count=1, width_pt=[1.0])
    if o.get('connectors'):
        pens.append(dict(role='connector', color='000000', width_pt=0.5, dash='dash', dash_pattern=None, count=0))
        features.append('connectors')
        cv = o['connectors']
        chart_opts['connectors'] = dict(baseline=bool(cv.get('baseline')) if isinstance(cv, dict) else False)
    if tops:
        features += ['col_totals', 'labels_above']
    if legend != 'none':
        features.append('legend')
        leg_recs = [dict(target=None, lines=[s['name']], style=st(), anchor=dict(swatch_color=s['color'])) for s in reversed(ser)]
        if legend == 'inline':
            names = [dict(text=s['name'], anchor=dict(stack=stacks[-1]['id'], segment='%s_%d' % (stacks[-1]['id'], i)), multiline=False)
                     for i, s in enumerate(ser)]
            chart_opts['legend_inline'] = dict(side='right', names=names[::-1], swatches=True, derived=False)
            labels['legend'] = leg_recs
            chart_opts['legend'] = dict(position='right')
            features.append('legend_inline')
        else:
            labels['legend'] = leg_recs
            chart_opts['legend'] = dict(position=legend)
    chart_opts['labels_inside'] = dict(n=len(seg_labels), share=1.0)
    chart = dict(placement_emu=placement, chart_type='stacked_column_100', variant='from_values', features=features, semantic=[],
                 options=chart_opts, orientation='v',
                 style=dict(font=font, label_pt=size, separator_width_pt=pens[0]['width_pt']),
                 series=[dict(name=s['name'], color=s['color']) for s in ser], stacks=stacks, value_axis=value_axis,
                 labels=labels, formats={}, pens=pens, extract=dict(status='full', problems=[]), _auto_labels=True)
    src = spec.get('source')
    if src and not str(src).lower().startswith('source'):
        src = 'Source: ' + str(src)
    page = dict(slide=None, chart_type='stacked_column_100', variant='from_values', is_dashboard=False, layout='slideLayout11.xml',
                title=_block(spec['title'], _title_pt(spec['title'])) if spec.get('title') else None,
                subtitle=_block(spec['subtitle'], 16) if spec.get('subtitle') else None,
                source=_block(src, 12) if src else None, extras=[], charts=[chart],
                extract=dict(status='full', problems=[]))
    return page


def _title_pt(t):
    """one-line title like the gallery: a long title is set smaller (mosaic_furniture.title_size); None = 40 pt."""
    import mosaic_furniture as MF
    sz = MF.title_size(t)
    return sz if sz < MF.TITLE_PT else None


def build_deck(spec, out, render=False):
    """build the one-slide deck at `out` (never inside the skill work tree) and optionally render it to PNG."""
    import importlib.util
    sp = importlib.util.spec_from_file_location('sc100', os.path.join(HERE, 'stacked_column_100.py'))
    B = importlib.util.module_from_spec(sp); sp.loader.exec_module(B)
    out = os.path.abspath(out)
    for guard in (C.ROOT, 'C:/Users/example-user/tester'):
        if os.path.normcase(out).startswith(os.path.normcase(os.path.abspath(guard)) + os.sep):
            raise SystemExit('refusing to write a deck inside %s: pass --out outside it (for example the scratchpad)' % guard)
    page = from_values(spec)
    prs = C.new_deck()
    sl = C.add_slide(prs, page.get('layout') or 'slideLayout11.xml')
    C.furniture(sl, page)
    ch = page['charts'][0]
    B.build(prs, C.Job(slide=sl, box_emu=C.chart_box(ch), chart=ch, page=page))
    os.makedirs(os.path.dirname(out), exist_ok=True)
    prs.save(out)
    print('saved', out)
    if render:
        import subprocess
        from render_lock import RenderLock
        d = os.path.splitext(out)[0] + '_png'
        os.makedirs(d, exist_ok=True)
        with RenderLock(owner='sc100_values', timeout=90.0):
            subprocess.run(['powershell', '-NoProfile', '-ExecutionPolicy', 'Bypass', '-File',
                            os.path.join(C.W, 'scripts', 'render_pptx.ps1'), '-Pptx', out, '-OutDir', d],
                           stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, timeout=100)
        print('rendered ->', d)
    return out


def main():
    a = sys.argv[1:]
    if '--example' in a:
        print(json.dumps(EXAMPLE, indent=1)); return
    if not a:
        print(__doc__); return
    out = a[a.index('--out') + 1] if '--out' in a else os.path.join(C.GEN_PROTO, 'stacked_column_100_values.pptx')
    spec = json.load(open(a[0], encoding='utf-8'))
    try:
        build_deck(spec, out, render='--render' in a)
    except (ValueError, KeyError, TypeError) as e:
        print('error: %s: %s' % (os.path.basename(a[0]), e))       # one line, no traceback (critic: negative input)
        return 2
    return 0


if __name__ == '__main__':
    sys.exit(main())
