"""src/gen/bar_horizontal_demo.py - make a horizontal bar chart from NEW data (no gallery slide involved).

    python src/gen/bar_horizontal_demo.py              # builds the nine demo charts into PROTO/gen/bar_horizontal_demo.pptx
    python src/gen/bar_horizontal_demo.py --json my.json --render      # new data; also renders every slide to PNG
                                                       # (PROTO/gen/bar_horizontal_demo/slideNNN.png), one PowerPoint render at a time

From code:
    import bar_horizontal_demo as D
    page = D.simple_page('Title', 'Subtitle', 'Source: ...', D.simple_chart('bar_horizontal_stacked', rows, series=[...]))
    D.write_deck([page])                       # one deck, overwritten every run, under PROTO/gen only

The default deck is its own file (bar_horizontal_demo.pptx), so the gallery deck of picture_test is never touched.
Not a builder (no TYPES): picture_test skips it in the registry.
"""
import os, sys, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import common as C                                                       # noqa: E402
import bar_horizontal as B                                               # noqa: E402


def plain(text, pt):
    return {'paras': [{'pPr': {}, 'runs': [{'rPr': {'sz': str(int(pt * 100))}, 'text': text}]}], 'text': text}


def _rec(lines, font=None, pt=None, bold=False, **kw):
    """a label record; without font / size it takes the chart's label style (the builder's default for new data)."""
    r = dict(target=None, lines=list(lines), style=dict(font=font, size_pt=float(pt) if pt else None, bold=bold, italic=False,
                                                         underline=False, color='000000', angle_deg=0.0))
    r.update(kw)
    return r


def add_extras(ch, axis_title=None, ref_line=None, side_columns=None, label_pt=None, options=None):
    """new-data extras on a simple chart (user-level records, the same shapes gen_data uses):
    axis_title    text over the bars (left-aligned at the bar start)
    ref_line      {value, label, color}: a dashed vertical line at value; label printed centred over it (the value is
                  appended to the label unless the label already shows it); the value scale covers the value
    side_columns  [{header, values}]: text columns right of the bars, one value per row (numbers centred, words left)"""
    pt = float(label_pt) if label_pt else None
    if options:              # the user's gallery settings (ADR-0022): plot_area {L, T, R, B, unit 'pt'}, bar_gap, cluster_gap
        ch.setdefault('options', {}).update(options)
    labels = ch.setdefault('labels', {})
    pens = ch.setdefault('pens', [])
    first = ch['stacks'][0]['id'] if ch.get('stacks') else None
    if axis_title:
        labels.setdefault('axis_title', []).append(_rec([axis_title], pt=pt, anchor=dict(near_stack=first)))
    if ref_line:
        if not isinstance(ref_line, dict) or not _isnum(ref_line.get('value')):
            raise SystemExit('DATA ERROR: ref_line needs a numeric "value", got %r'
                             % (ref_line.get('value') if isinstance(ref_line, dict) else ref_line))
        v = float(ref_line['value'])
        pct = ch.get('chart_type') == 'bar_horizontal_stacked_100'
        if pct and not 0.0 <= v <= 100.0:
            raise SystemExit('DATA ERROR: ref_line on 100 %% bars is a percent from 0 to 100, got %r' % ref_line['value'])
        lab = str(ref_line.get('label') if ref_line.get('label') is not None else '')
        if not C.label_shows_value(lab, v):
            if pct:                       # a share in percent: '50%'
                fmt = dict(decimals=0 if abs(v - round(v)) < 1e-9 else 1, suffix='%')
            else:                         # the bars' own label format (bar_horizontal._prepare), so '6,000,000' not '6000000'
                fmt = (ch.get('formats') or {}).get('stack_end')
                if not fmt:
                    tot = []
                    for st_ in ch.get('stacks') or []:
                        a0 = float(st_.get('start') or 0)
                        tot += [a0, a0 + sum(abs(sg.get('value') or 0) for sg in st_.get('segments') or [])]
                    fmt = B._auto_fmt(tot)
                if abs(v) >= 1000 and not fmt.get('thousands'):
                    fmt = dict(fmt, thousands=',')
            lab = (lab + ' ' if lab else '') + C.fmt_value(v, fmt)
        # 'value' places the line (the builder never reads it back from the label, which may hold a year or '1,500');
        # the value scale is widened to it (bar_horizontal.build)
        labels.setdefault('annotation', []).append(_rec([lab], pt=pt, value=v))
        pens.append(dict(role='ref_line', color=(ref_line.get('color') or '6E7A9C').upper(), width_pt=1.5, dash='dash',
                         dash_pattern=None, count=1))
    if side_columns:
        hdr, cells, ocols = [], [], []
        for c in side_columns:
            if c.get('header'):
                hdr.append(_rec([c['header']], pt=pt))
            ocols.append(dict(kind='values', side='right', header=c.get('header'),
                              cells=[dict(text=str(t), anchor={}, bold=False) for t in c.get('values') or []], total=None))
            for i, t in enumerate(c.get('values') or []):
                if i < len(ch['stacks']):
                    cells.append(_rec([str(t)], pt=pt, anchor=dict(stack=ch['stacks'][i]['id'])))
        if hdr and len(hdr) == len(side_columns):
            labels['side_column_header'] = hdr
        if len(side_columns) == 1:
            labels['side_column_cell'] = cells
        else:                            # several columns: cells come from options.side_column (row order)
            pass
        ch.setdefault('options', {})['side_column'] = dict(n=len(ocols), columns=ocols)
    return ch


def _isnum(v):
    return isinstance(v, (int, float)) and not isinstance(v, bool) and v == v and abs(v) != float('inf')


def _check_rows(kind, rows, series, starts):
    """refuse a chart with a missing or non-numeric value: it is never drawn wrong (DATA ERROR, exit 1, nothing written)."""
    if kind not in B.TYPES:
        raise SystemExit('DATA ERROR: unknown chart type %r (one of %s)' % (kind, ', '.join(sorted(B.TYPES))))
    if not rows:
        raise SystemExit('DATA ERROR: %s chart has no rows' % kind)
    n = len(series)
    if kind in ('bar_horizontal', 'floating_bar') and n != 1:
        raise SystemExit('DATA ERROR: %s takes one series, %d given (use bar_horizontal_clustered or _stacked)' % (kind, n))
    for i, row in enumerate(rows):
        if not isinstance(row, (list, tuple)) or len(row) != 2:
            raise SystemExit('DATA ERROR: row %d must be [category, value(s)], got %r' % (i + 1, row))
        cat, vals = row
        if cat is None or (isinstance(cat, str) and not cat.strip()):
            raise SystemExit('DATA ERROR: row %d has no category name' % (i + 1))
        vals = vals if isinstance(vals, (list, tuple)) else [vals]
        if len(vals) != n:
            raise SystemExit('DATA ERROR: row %d (%s) has %d value(s), the chart has %d series' % (i + 1, cat, len(vals), n))
        bad = [j for j, v in enumerate(vals) if not _isnum(v)]
        if bad:
            raise SystemExit('DATA ERROR: row %d (%s): value of series %s is missing or not a number (%r); give every value, '
                             'a chart with missing values is not drawn' % (i + 1, cat, ', '.join(str(series[j]) for j in bad), vals[bad[0]]))
    if kind == 'floating_bar':
        if not starts or len(starts) != len(rows) or not all(_isnum(s) for s in starts):
            raise SystemExit('DATA ERROR: floating_bar needs "starts": one number per row (%d rows)' % len(rows))


def simple_chart(kind, rows, series=None, colors=None, starts=None, fmt=None, features=None, label_pt=None,
                 variant=None, box_emu=None):
    """rows = [(category, [values per series])] top to bottom. kind = one of B.TYPES.
    bar_horizontal: one value per row. stacked / stacked_100: one value per series, segments end to end.
    clustered: one value per series, each series its own bar inside the category group.
    floating_bar: rows give one value (the length) and starts = [start per row]."""
    series = series or ['Value']
    colors = colors or [None] * len(series)
    _check_rows(kind, rows, series, starts)
    stacks = []
    for i, (cat, vals) in enumerate(rows):
        vals = vals if isinstance(vals, (list, tuple)) else [vals]
        segs = [dict(id='s%d_%d' % (i, j), series=series[j], value=float(v), share=None, color=colors[j], label=None, hairline=False)
                for j, v in enumerate(vals)]
        st = dict(id='s%d' % i, category=[cat], total=None, segments=segs)
        if starts:
            st['start'] = starts[i]
        stacks.append(st)
    ch = dict(chart_type=kind, variant=variant or '', features=list(features or []), style={'font': 'ARIAL'}, series=[dict(name=n, color=c) for n, c in zip(series, colors)],
              stacks=stacks, value_axis=None, labels={}, formats={}, pens=[], _new_data=True)
    if label_pt:
        ch['style']['label_pt'] = label_pt
    if fmt:
        if isinstance(fmt, str):              # an example string such as "$1,234.5M" or "12%"
            f_ = C.infer_format(fmt)
            if f_ is None:
                raise SystemExit('DATA ERROR: fmt %r is not a number example such as "$1,234.5M" or "12%%"' % fmt)
            fmt = f_
        fmt = dict(fmt)
        flat = [abs(v) for _, vs in rows for v in (vs if isinstance(vs, (list, tuple)) else [vs])] + [abs(s_) for s_ in starts or []]
        if not fmt.get('thousands') and any(v >= 1000 for v in flat):
            fmt['thousands'] = ','           # 1,500 not 1500 (the gallery prints '$1,270K')
        ch['formats'] = {'stack_end': fmt}
    if box_emu:
        ch['placement_emu'] = list(box_emu)
    return ch


def simple_page(title, subtitle, source, *charts, layout='slideLayout11.xml'):
    return dict(slide=0, layout=layout, title=plain(title, 44), subtitle=plain(subtitle, 20), source=plain(source, 10),
                charts=list(charts), is_dashboard=len(charts) > 1)


def write_deck(pages, fid='bar_horizontal_demo', out=None):
    import picture_test as PT
    P = PT.paths(fid)
    if out:
        if os.path.abspath(out).lower().replace('/', os.sep).startswith(os.path.join('c:', os.sep, 'users', 'example-user', 'tester')):
            raise SystemExit('refused: decks are never written under C:/Users/example-user/tester (project rule); choose another folder')
        P = dict(P, deck=out)
    prs = C.new_deck()
    for n, pg in enumerate(pages, 1):
        sl = C.add_slide(prs, pg.get('layout') or 'slideLayout11.xml')
        C.furniture(sl, pg)
        for ch in pg['charts']:
            B.build(prs, C.Job(slide=sl, box_emu=C.chart_box(ch), chart=ch, page=pg))
    os.makedirs(C.GEN_PROTO, exist_ok=True)
    prs.save(P['deck'])
    json.dump(dict(family=fid, slides=list(range(1, len(pages) + 1)), errors={}), open(P['manifest'], 'w'))
    return P['deck']


def render_deck(deck, out_dir=None, lock_timeout=90.0):
    """render any deck of ours to slideNNN.png (1600x1200) with PowerPoint, one render at a time (render lock).
    Returns the PNG folder. Exit code 3 = lock busy, 4 = render blocked (the the original charting tool Welcome dialog: a person closes it)."""
    import glob, subprocess
    from render_lock import RenderLock, LockBusy
    out_dir = out_dir or os.path.splitext(os.path.abspath(deck))[0]      # the PNG folder sits next to the deck
    os.makedirs(out_dir, exist_ok=True)
    for f in glob.glob(os.path.join(out_dir, 'slide*.png')):
        os.remove(f)
    try:
        with RenderLock(owner='bar_horizontal_demo', timeout=lock_timeout):
            try:
                subprocess.run(['powershell', '-NoProfile', '-ExecutionPolicy', 'Bypass', '-File', os.path.join(C.W, 'scripts', 'render_pptx.ps1'),
                                '-Pptx', deck, '-OutDir', out_dir], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, timeout=100)
            except subprocess.TimeoutExpired:
                pass
    except LockBusy as ex:
        print('RENDER BUSY:', ex, '-> run the command again'); sys.exit(3)
    n = len(glob.glob(os.path.join(out_dir, 'slide*.png')))
    if not n:
        print('RENDER FAILED (PowerPoint may show the the original charting tool Welcome dialog; a person closes it, never a script)'); sys.exit(4)
    print('rendered %d slides -> %s' % (n, out_dir))
    return out_dir


def demo_pages():
    pages = []
    pages.append(simple_page('Cloud revenue by company', 'Three rows, one series', 'Source: demo',
                             simple_chart('bar_horizontal', [('Alpha', 120.5), ('Beta', 85), ('Gamma', 40.25)], colors=['43C2D1'],
                                          fmt=dict(prefix='$', suffix='M', decimals=0))))
    names = ['Company %02d long name for the label' % i for i in range(30)]
    names[3] = 'International Business Machines Corporation Holdings'
    pages.append(simple_page('Thirty rows with long labels', 'Wrapped, not shrunk', 'Source: demo',
                             simple_chart('bar_horizontal', [(n, 100 - 3 * i) for i, n in enumerate(names)], colors=['8695BD'])))
    pages.append(simple_page('Zeros, negatives and tiny values', 'Deviation bars', 'Source: demo',
                             simple_chart('bar_horizontal', [('Up', 12.0), ('Down', -8.0), ('Zero', 0.0), ('Tiny', 0.2), ('Small down', -0.5)],
                                          colors=['A9CF41'])))
    pages.append(simple_page('One row', 'A single bar', 'Source: demo', simple_chart('bar_horizontal', [('Only', 7)], colors=['FF9C52'])))
    pages.append(simple_page('Six series stacked', 'Legend from the series', 'Source: demo',
                             simple_chart('bar_horizontal_stacked', [('2019', [5, 4, 3, 2, 2, 1]), ('2020', [6, 5, 3, 3, 2, 2]), ('2021', [7, 5, 4, 3, 3, 2]),
                                                                    ('2022', [8, 6, 5, 3, 2, 2])],
                                          series=['One', 'Two', 'Three', 'Four', 'Five', 'Six'])))
    pages.append(simple_page('Share of spend', '100 % bars print their shares', 'Source: demo',
                             simple_chart('bar_horizontal_stacked_100', [('North', [30, 50, 20]), ('South', [10, 70, 20]), ('East', [45, 35, 20])],
                                          series=['Products', 'Services', 'Other'])))
    pages.append(simple_page('Clustered', 'Two bars per category', 'Source: demo',
                             simple_chart('bar_horizontal_clustered', [('2020', [10, 14]), ('2021', [12, 18]), ('2022', [15, 17])],
                                          series=['Plan', 'Actual'])))
    pages.append(simple_page('Floating bars', 'Start to end ranges', 'Source: demo',
                             simple_chart('floating_bar', [('DCF', 20), ('Comps', 15), ('Precedents', 25), ('52-week range', 12)],
                                          starts=[30, 28, 35, 22], colors=['3AA6B3'], fmt=dict(prefix='$', suffix='', decimals=0))))
    pages.append(simple_page('Mixed-sign stacks', 'Negative segments go left of zero', 'Source: demo',
                             simple_chart('bar_horizontal_stacked', [('A', [5, -3]), ('B', [-2, 4])], series=['Gain', 'Loss'])))
    return pages


def pages_from_json(path):
    """new-data file -> pages. JSON: {"title","subtitle","source","charts":[{"type","rows":[[category,[values]]],"series","colors",
    "starts","fmt","features","label_pt","variant"}]} or a list of such objects (one slide each)."""
    d = json.load(open(path, encoding='utf-8-sig'))       # utf-8-sig: a file saved with a BOM (PowerShell 5.1) reads too
    if isinstance(d, dict) and isinstance(d.get('slides'), list):
        d = d['slides']
    d = d if isinstance(d, list) else [d]
    if not d or not all(isinstance(p, dict) and p.get('charts') for p in d):
        raise SystemExit('DATA ERROR: %s holds no slide with a non-empty "charts" list' % path)
    pages = []
    for p in d:
        for c in p['charts']:
            if not isinstance(c, dict) or 'type' not in c or not isinstance(c.get('rows'), list):
                raise SystemExit('DATA ERROR: every chart needs "type" and a "rows" list ([[category, value or [values]], ...])')
        chs = [add_extras(simple_chart(c['type'], [tuple(r) for r in c['rows']], series=c.get('series'), colors=c.get('colors'),
                                       starts=c.get('starts'), fmt=c.get('fmt'), features=c.get('features'), label_pt=c.get('label_pt'),
                                       variant=c.get('variant')),
                          axis_title=c.get('axis_title'), ref_line=c.get('ref_line'), side_columns=c.get('side_columns'),
                          label_pt=c.get('label_pt'), options=c.get('options'))
               for c in p['charts']]
        pages.append(simple_page(p.get('title', ''), p.get('subtitle', ''), p.get('source', ''), *chs))
    return pages


if __name__ == '__main__':
    import argparse
    ap = argparse.ArgumentParser(description='horizontal bar charts from new data')
    ap.add_argument('--json', help='data file (see pages_from_json); without it the nine demo charts are built')
    ap.add_argument('--out', help='deck path (default: PROTO/gen/bar_horizontal_demo.pptx; never under C:/Users/example-user/tester)')
    ap.add_argument('--render', action='store_true', help='also render every slide to PNG next to the deck (PowerPoint, one at a time)')
    a = ap.parse_args()
    deck = write_deck(pages_from_json(a.json) if a.json else demo_pages(), out=a.out)
    print(deck)
    if a.render:
        render_deck(deck)
