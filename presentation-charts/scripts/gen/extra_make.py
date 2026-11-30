r"""src/gen/extra_make.py - the added chart kinds and the 72 chart forms copied from consulting and bank decks.

    python src/gen/extra_make.py --list                                   every form: number, kind, title
    python src/gen/extra_make.py --form 17 --out <temp>\form17.json       writes form 17's sample spec to edit
    python src/gen/extra_make.py spec.json --out <temp>\chart.pptx --render    makes the slide(s) from your data
    python src/gen/extra_make.py --forms [17 32 ...] --out <temp>\forms.pptx --render    sample slides of those forms
    python src/gen/extra_make.py --example <kind> --out <temp>\kind.json  a sample spec of a kind (valuation kinds too)
    python src/gen/extra_make.py --examples [kinds] --out <temp>\kinds.pptx    one sample slide per kind
    python src/gen/extra_make.py --kinds <temp>\my_chart.py spec.json --out <temp>\chart.pptx --render
                                                    a NEW chart kind written for this job (types/custom_charts.md)

spec.json = {"type": <kind>, "title", "subtitle", "source", ...data} or {"slides": [spec, ...]}.
Slides are 16:9 (13.33 x 7.5 in); add --narrow for the 4:3 gallery page.
Sample numbers and words are made up to show the form; never put them on a deal slide.
"""
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE); sys.path.insert(0, os.path.dirname(HERE))
import common as C               # noqa: E402
import extra_kinds as K          # noqa: E402
from column_make import _guard, render          # noqa: E402  same output rule and PowerPoint render

S = 'Source: sample data to show the form'
EXAMPLES = {
    'football_field': dict(
        title='Valuation summary', subtitle='Implied value per share, $', source=S,
        format=dict(prefix='$', decimals=0),
        rows=[dict(name='52-week trading range', note='Low to high', low=31, high=48, group='Market'),
              dict(name='Analyst price targets', note='12 brokers', low=38, high=55, group='Market'),
              dict(name='Trading comparables', note='9.0x to 11.0x EBITDA', low=36, high=52, group='Intrinsic'),
              dict(name='Precedent transactions', note='10.5x to 13.0x EBITDA', low=44, high=61, group='Intrinsic'),
              dict(name='DCF', note='WACC 8 to 10%', low=41, high=58, group='Intrinsic'),
              dict(name='LBO', note='20 to 25% IRR', low=35, high=47, group='Intrinsic')],
        lines=[dict(name='Current', value=39), dict(name='Offer', value=50)]),
    'premiums_paid': dict(
        title='Premiums paid in comparable deals', subtitle='Median premium to unaffected price, %', source=S,
        windows=['1 day', '1 week', '4 weeks'],
        groups=[dict(name='All US deals > $1B', values=[28, 31, 34], median=31),
                dict(name='Technology deals', values=[33, 36, 40], median=36),
                dict(name='Cash deals', values=[30, 33, 37], median=33),
                dict(name='Stock deals', values=[22, 25, 27], median=25)]),
    'peer_multiples': dict(
        title='Peer trading multiples', subtitle='EV / NTM EBITDA', source=S,
        peers=[dict(name='Peer A', value=14.2), dict(name='Peer B', value=12.8), dict(name='Peer C', value=11.9),
               dict(name='Target', value=10.4, target=True), dict(name='Peer D', value=10.1), dict(name='Peer E', value=9.6),
               dict(name='Peer F', value=8.7), dict(name='Peer G', value=7.9)]),
    'sensitivity_table': dict(
        title='DCF sensitivity', subtitle='Implied value per share, $', source=S,
        row_label='WACC', col_label='Terminal EBITDA multiple',
        rows=[8.0, 8.5, 9.0, 9.5, 10.0], cols=[9.0, 10.0, 11.0, 12.0, 13.0],
        row_format=dict(suffix='%', decimals=1), col_format=dict(suffix='x', decimals=1),
        format=dict(prefix='$', decimals=1),
        values=[[46.2, 49.8, 53.4, 57.0, 60.6], [44.9, 48.4, 51.9, 55.4, 58.9], [43.7, 47.1, 50.5, 53.9, 57.3],
                [42.5, 45.8, 49.1, 52.4, 55.7], [41.4, 44.6, 47.8, 51.0, 54.2]],
        base=[2, 2]),
    'share_price_events': dict(
        title='Share price over the last two years', subtitle='Closing price, $', source=S,
        dates=['Jan 24', 'Feb', 'Mar', 'Apr', 'May', 'Jun', 'Jul', 'Aug', 'Sep', 'Oct', 'Nov', 'Dec', 'Jan 25', 'Feb', 'Mar',
               'Apr', 'May', 'Jun', 'Jul', 'Aug', 'Sep', 'Oct', 'Nov', 'Dec'],
        prices=[34, 36, 35, 38, 41, 40, 37, 33, 31, 32, 35, 36, 39, 42, 44, 43, 40, 38, 37, 39, 41, 40, 42, 39],
        events=[dict(index=4, text='Q1 results beat; guidance raised'), dict(index=8, text='CEO leaves; shares fall 9%'),
                dict(index=14, text='New product launch'), dict(index=23, text='Approach from bidder made public')],
        lines=[dict(name='Offer', value=50)], format=dict(prefix='$', decimals=0)),
    'multiple_over_time': dict(
        title='Valuation multiple over five years', subtitle='EV / NTM EBITDA', source=S,
        dates=['2020', 'Q2', 'Q3', 'Q4', '2021', 'Q2', 'Q3', 'Q4', '2022', 'Q2', 'Q3', 'Q4', '2023', 'Q2', 'Q3', 'Q4',
               '2024', 'Q2', 'Q3', 'Q4'],
        series=[dict(name='Target', values=[9.1, 8.4, 9.6, 10.8, 11.9, 12.4, 11.6, 10.9, 9.8, 8.9, 8.6, 9.3, 9.9, 10.2, 9.7,
                                            9.4, 10.1, 10.6, 10.3, 10.4]),
                dict(name='Peer median', values=[10.2, 9.5, 10.4, 11.3, 12.6, 13.0, 12.4, 11.8, 10.6, 9.9, 9.7, 10.1, 10.8,
                                                 11.1, 10.9, 10.6, 11.2, 11.5, 11.4, 11.6])],
        band=True),
}

from extra_examples import EXAMPLES2          # noqa: E402
from extra_examples3 import EXAMPLES3         # noqa: E402
import extra_kinds3 as K3                     # noqa: E402
EXAMPLES.update(EXAMPLES2)
EXAMPLES.update(EXAMPLES3)
K.DRAW.update(K3.DRAW3)

# Rebuilt kinds, one module per family (like_f1.py .. like_f5.py). Each has DRAW, EXAMPLES and LIKES
# ({like number 1..72: spec}). They override the older kinds of the same name.
import importlib                              # noqa: E402
LIKES = {}
for _f in ('like_f1', 'like_f2', 'like_f3', 'like_f4', 'like_f5'):
    if not os.path.exists(os.path.join(HERE, _f + '.py')):
        continue
    try:
        _m = importlib.import_module(_f)
    except Exception as _e:                   # one broken family must not stop the others
        sys.stderr.write('warning: %s did not load: %r' % (_f, _e) + chr(10))
        continue
    K.DRAW.update(getattr(_m, 'DRAW', {}))
    EXAMPLES.update(getattr(_m, 'EXAMPLES', {}))
    LIKES.update(getattr(_m, 'LIKES', {}))


def page_for(spec):
    blk = lambda t, size=None, color=None: dict(paras=[dict(pPr={}, runs=[dict(rPr=({'sz': str(int(size * 100))} if size else {}),
                                              text=t, **({'color': color} if color else {}))])], text=t)
    chart = dict(placement_emu=list(C.CHART_BOX), chart_type=spec['type'], style=dict(font='Arial', label_pt=10))
    page = dict(layout='slideLayout11.xml', charts=[chart],
                title=blk(spec['title']) if spec.get('title') else None,
                subtitle=blk(spec['subtitle']) if spec.get('subtitle') else None,
                source=blk(spec['source'], 9.0, C.SOURCE_RGB) if spec.get('source') else None)
    return page, chart


WIDE_X = 12192000 / 9144000                    # 16:9 slide (13.33 x 7.5 in) against the gallery's 4:3 (10 x 7.5 in)


def build_deck(specs, out, wide=False):
    """wide=True: a 16:9 slide. The gallery template is 4:3, so the slide is made wider and the title, subtitle,
    source and chart box are stretched across; the chart box becomes 864 x 384 pt (job.w_pt = 864)."""
    _guard(out)
    prs = C.new_deck()
    if wide:
        prs.slide_width = 12192000
    for spec in specs:
        if spec.get('type') not in K.DRAW:
            raise SystemExit('type must be one of %s, got %r' % (', '.join(sorted(K.DRAW)), spec.get('type')))
        page, chart = page_for(spec)
        if wide:
            x, y, w, h = chart['placement_emu']
            chart['placement_emu'] = [int(x * WIDE_X), y, int(w * WIDE_X), h]
        sl = C.add_slide(prs, page['layout'])
        C.furniture(sl, page)
        if wide:
            for shp in sl.shapes:              # read all four first: a placeholder inherits them from its layout
                l, t, w_, h_ = shp.left, shp.top, shp.width, shp.height
                if None not in (l, t, w_, h_):
                    shp.left, shp.top, shp.width, shp.height = int(l * WIDE_X), t, int(w_ * WIDE_X), h_
        K.DRAW[spec['type']](C.Job(slide=sl, box_emu=C.chart_box(chart), chart=chart, page=page), spec)
    os.makedirs(os.path.dirname(os.path.abspath(out)), exist_ok=True)
    prs.save(out)


def render_any(deck, png_dir, wide=True):
    """PNG of every slide: 1600 x 900 for a 16:9 deck, 1600 x 1200 for 4:3."""
    if not wide:
        return render(deck, png_dir)
    import glob, subprocess
    from render_lock import RenderLock
    _guard(png_dir)
    os.makedirs(png_dir, exist_ok=True)
    for f in glob.glob(os.path.join(png_dir, 'slide*.png')):
        os.remove(f)
    with RenderLock(owner='extra_make', timeout=300):
        subprocess.run(['powershell', '-NoProfile', '-ExecutionPolicy', 'Bypass', '-File',
                        os.path.join(C.W, 'scripts', 'render_pptx.ps1'), '-Pptx', deck, '-OutDir', png_dir,
                        '-Width', '1600', '-Height', '900'],
                       stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, timeout=300)
    return sorted(glob.glob(os.path.join(png_dir, 'slide*.png')))


def load_kinds(path):
    """a new chart kind written for one job (types/custom_charts.md): a .py file with DRAW = {kind: draw_fn} and,
    optionally, EXAMPLES = {kind: sample spec}. Its kinds join the library's for this run."""
    import importlib.util
    name = 'custom_' + os.path.splitext(os.path.basename(path))[0]
    sp = importlib.util.spec_from_file_location(name, os.path.abspath(path))
    m = importlib.util.module_from_spec(sp)
    sys.modules[name] = m
    sp.loader.exec_module(m)
    if not getattr(m, 'DRAW', None):
        raise SystemExit('error: %s has no DRAW = {kind: draw_function}' % path)
    K.DRAW.update(m.DRAW)
    EXAMPLES.update(getattr(m, 'EXAMPLES', {}))
    return sorted(m.DRAW)


def main(argv):
    while '--kinds' in argv:                     # --kinds my_chart.py [--kinds other.py]: load new kinds first
        i = argv.index('--kinds')
        print('kinds loaded:', ', '.join(load_kinds(argv[i + 1])))
        argv = argv[:i] + argv[i + 2:]
    out = argv[argv.index('--out') + 1] if '--out' in argv else os.path.join(C.GEN_PROTO, 'extra_new.pptx')
    if '--example' in argv:
        t = argv[argv.index('--example') + 1]
        _guard(out)
        json.dump(dict(EXAMPLES[t], type=t), open(out, 'w', encoding='utf-8'), indent=1)
        print('wrote', out); return 0
    if '--list' in argv:
        for n in sorted(LIKES):
            print('form %2d  %-24s %s' % (n, LIKES[n]['type'], LIKES[n].get('title') or ''))
        return 0
    if '--form' in argv:
        n = int(argv[argv.index('--form') + 1])
        if n not in LIKES:
            raise SystemExit('form must be 1 to 72, got %d' % n)
        _guard(out)
        json.dump(LIKES[n], open(out, 'w', encoding='utf-8'), indent=1, ensure_ascii=False)
        print('wrote', out, '| form', n, '| kind', LIKES[n]['type']); return 0
    if '--forms' in argv:
        nums = [int(x) for x in argv[argv.index('--forms') + 1:] if x.isdigit()] or sorted(LIKES)
        specs = [LIKES[n] for n in nums]
    elif '--examples' in argv:
        types = [a for a in argv[argv.index('--examples') + 1:] if not a.startswith('--') and a in EXAMPLES] or list(EXAMPLES)
        specs = [dict(EXAMPLES[t], type=t) for t in types]
    elif argv and not argv[0].startswith('-'):
        sp = json.load(open(argv[0], encoding='utf-8-sig'))
        specs = sp['slides'] if isinstance(sp, dict) and 'slides' in sp else (sp if isinstance(sp, list) else [sp])
    else:
        print(__doc__); return 2
    build_deck(specs, out, wide='--narrow' not in argv)
    print('wrote', out, '|', len(specs), 'slides')
    if '--render' in argv:
        pngs = render_any(out, os.path.splitext(out)[0], wide='--narrow' not in argv)
        print('rendered %d png -> %s' % (len(pngs), os.path.splitext(out)[0]))
    return 0


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
