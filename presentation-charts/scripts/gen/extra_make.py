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

Every form is drawn on the one type scale and bar rule of chart_style.py, for the box it sits in:
    --box x0,y0,x1,y1      the chart box in inches on the 13.33 x 7.5 slide (deck.py passes its content band), so
                           the chart is drawn at its final size and never stretched later
    --brand-colors MAIN[,ACCENT[,DARK]]   hex colours: every hue of the form becomes a shade of the brand
    --check                run the geometry checker (presentation-slides/tool/geocheck.py) on the result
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


FORM_SECONDS = float(os.environ.get("FORM_SECONDS", 60))   # the wall-clock budget of one form's drawing


def recolour(slide, kind=''):
    """every colour the form drew, in the brand (chart_style.colour): greys stay, hues become brand shades. The main
    data colour becomes the brand colour itself. When the data marks carry three or more colours (a stack, a scale),
    they are spread over the brand's shades in the order of their brightness, so every series stays apart."""
    from pptx.oxml.ns import qn
    import re as _re
    H = slide.part.package.presentation_part.presentation.slide_height
    area, order = {}, []
    for sh in slide.shapes:                     # the main data colour: the most ink on bars, columns and other marks
        if _re.match(r'gen_(seg|fill)_(seg|bar|col|stack|bub|area|s\d|circle|step|cost|cell|tile)', sh.name or '')                 and sh.height < H * 0.8:
            sf = sh._element.find(qn('p:spPr') + '/' + qn('a:solidFill') + '/' + qn('a:srgbClr'))
            if sf is not None and not C.CS.is_neutral(sf.get('val')):
                v = sf.get('val').upper()
                area[v] = area.get(v, 0) + sh.width * sh.height
                if v not in order:
                    order.append(v)
    C.CS.anchor(max(area, key=area.get) if area else None)
    big = [h for h in order if area[h] > 0.004 * max(area.values())] if area else []
    # the form's declared order: a form that called chart_style.declare (or took series_colours / ordinal_colours)
    # is kept as it is; else the legend gives the order (series, or levels when its colours step light to dark)
    legend = []
    for sh in slide.shapes:
        if _re.match(r'gen_(fill|seg)_(leg|legend|lg|key)(_\d+)?$', sh.name or ''):
            sf = sh._element.find(qn('p:spPr') + '/' + qn('a:solidFill') + '/' + qn('a:srgbClr'))
            if sf is not None and not C.CS.is_neutral(sf.get('val')) and not C.CS.is_fixed(sf.get('val')):
                legend.append((sh.top, sh.left, sf.get('val').upper()))
    seen, lorder, labels = set(), [], []
    texts = [sh for sh in slide.shapes if (sh.name or '').startswith('gen_text') and sh.has_text_frame]
    for top, left, h in sorted(legend, key=lambda q: (round(q[0] / 12700 / 6), q[1])):
        if h not in seen:
            seen.add(h)
            lorder.append(h)
            near = [x for x in texts if abs((x.top + x.height / 2) - top) < 12 * 12700 and 0 <= x.left - left < 220 * 12700]
            labels.append(min(near, key=lambda x: x.left).text_frame.text if near else '')
    if C.CS.ACTIVE['brand'].get('declared'):
        pass
    elif len(lorder) >= 2:
        ls = [C.CS.lum(h) for h in lorder]
        steps = [b_ - a_ for a_, b_ in zip(ls, ls[1:])]
        kind_ = C.CS.scale_kind(labels) if any(labels) else 'series'
        if kind_ == 'series' and len(lorder) >= 3 and (all(d > 0.015 for d in steps) or all(d < -0.015 for d in steps)):
            kind_ = 'ordinal'                           # no words, but the form drew a light-to-dark ramp
        if kind_ == 'diverging':                        # two sides and a neutral, in the legend's order
            C.CS.declare(lorder, 'diverging')
        elif kind_ == 'ordinal':                        # levels: one hue, lightest = lowest, in the legend's order
            rising = any(w in (labels[0] or '').lower() for w in ('low', 'weak', 'none', 'little', 'not', 'few', 'least', '<'))
            if not rising and labels[0]:
                rising = not any(w in (labels[0] or '').lower() for w in ('high', 'strong', 'most', 'top', '>'))
            if not any(labels):
                rising = steps[0] < 0
            C.CS.declare(lorder if rising else lorder[::-1], 'ordinal')
        else:                                         # series: the one with most ink keeps the brand colour
            key = max(range(len(lorder)), key=lambda i: area.get(lorder[i], 0))
            C.CS.declare(lorder, 'series', key)
        rest = [h for h in big if h not in lorder]
        if rest:
            C.CS.declare(lorder + rest, 'series', max(range(len(lorder)), key=lambda i: area.get(lorder[i], 0)))
    elif len(big) >= 3:
        # series stacked bottom to top go dark to light in drawing order; any other scale keeps its brightness order
        C.CS.spread(big, by_order=any(k in kind for k in ('stack', 'column', 'braces', 'area', 'breakout')))
        got = [C.CS.colour(h) for h in big]
        close = any(C.CS.delta_e(a_, b_) < C.CS.MIN_DE for i, a_ in enumerate(got) for b_ in got[i + 1:])
        if close and not any(k in kind for k in ('heat', 'grid', 'table', 'map')):
            C.CS.declare(big, 'series', big.index(max(big, key=lambda h: area.get(h, 0))))
    for sh in slide.shapes:
        if not (sh.name or '').startswith('gen_'):
            continue
        for c in sh._element.iter(qn('a:srgbClr')):
            c.set('val', C.CS.colour(c.get('val')))
    # no two data colours may read as one (delta E under 12): the one with less ink moves lighter or darker
    ink = {}
    for sh in slide.shapes:
        nm = sh.name or ''
        if _re.match(r'gen_(seg|fill)_(seg|bar|col|stack|bub|area|s\d|circle|step|cost|slice|wedge|pie|band|gap)', nm)                 or _re.match(r'gen_line_(line|ser|series|s\d+|trend|curve|smooth|spline|data)', nm):
            for c in sh._element.iter(qn('a:srgbClr')):
                v = c.get('val').upper()
                if not C.CS.is_neutral(v):
                    ink[v] = ink.get(v, 0) + max(sh.width * sh.height, sh.width + sh.height)
    cols = sorted(ink, key=ink.get, reverse=True)
    scale = C.CS.ACTIVE['brand'].get('scale') or set()
    moved = {}
    for i, a_ in enumerate(cols):
        for b_ in cols[:i]:
            b2 = moved.get(b_, b_)
            if C.CS.delta_e(moved.get(a_, a_), b2) < 12:
                mv = a_                                    # the one with less ink moves ...
                if a_ in scale:                            # ... but a declared scale keeps its steps: the other moves
                    if b_ in scale:
                        continue
                    mv = b_
                base = moved.get(mv, mv)
                best, best_d = None, -1
                for d in (-0.10, 0.18, -0.16, 0.30, 0.45, 0.60):
                    lv = max(0.01, min(0.9, C.CS.lum(base) + d))
                    cand = C.CS.shift_to_lum(base, lv)
                    dmin = min(C.CS.delta_e(cand, moved.get(o, o)) for o in cols if o != mv)
                    if dmin > best_d:
                        best, best_d = cand, dmin
                    if dmin >= 15:
                        break
                moved[mv] = best                           # the farthest shade when none clears 15
    if moved:
        for sh in slide.shapes:
            if (sh.name or '').startswith('gen_'):
                for c in sh._element.iter(qn('a:srgbClr')):
                    if c.get('val').upper() in moved:
                        c.set('val', moved[c.get('val').upper()])


ACRONYMS = {'ONE', 'EUR', 'USD', 'INR', 'US', 'UK', 'KPI', 'GDP', 'CAGR', 'EBITDA', 'REIT', 'REITS', 'AIF', 'AIFS', 'PE', 'VC',
            'ETF', 'ETFS', 'IPO', 'YOY', 'HNI', 'UHNI', 'HNIS', 'UHNIS', 'FO', 'FOS', 'ESG', 'AI', 'IT', 'GL', 'EU', 'UAE',
            'SME', 'SMES', 'NBFC', 'RBI', 'SEBI', 'AUM', 'NAV', 'IRR', 'ROE', 'ROI', 'P&L', 'CEO', 'CFO'}


PROPER = {'INDIA', 'INDIAN', 'INDIANS', 'ASIA', 'ASIAN', 'EUROPE', 'EUROPEAN', 'AMERICA', 'AMERICAN', 'AFRICA',
          'CHINA', 'KOREA', 'JAPAN', 'MUMBAI', 'DELHI', 'LONDON', 'SINGAPORE', 'DUBAI', 'SWITZERLAND', 'GULF'}


def sentence_case(slide):
    """never-rule 20: no label with more than two words in capitals (typed caps or the all-caps font style); such
    labels are set in sentence case, keeping acronyms."""
    import re as _re
    from pptx.oxml.ns import qn
    groups = {}                                     # one label set on several lines counts as one label
    for sh in slide.shapes:
        if (sh.name or '').startswith('gen_text') and sh.has_text_frame:
            groups.setdefault(_re.sub(r'_\d+$', '', sh.name), []).append(sh)
    for key, members in groups.items():
        caps_style = any(r.get('cap') == 'all' for m in members for r in m._element.iter(qn('a:rPr')))
        txt = ' '.join(m.text_frame.text for m in members)
        if len(members) > 6 or (len(members) > 4 and len({round(m.top / 12700 / 4) for m in members}) <= 2):
            continue                                # a row of labels (ticks, names), not one label
        words = _re.findall(r"[A-Za-z][A-Za-z'&]*", txt)
        shown = [w.upper() if caps_style else w for w in words]
        if sum(1 for w in shown if w.isupper() and len(w) >= 3 and w not in ACRONYMS) <= 2:
            continue
        for r in [r for m in members for r in m._element.iter(qn('a:rPr'))]:
            if r.get('cap') == 'all':
                del r.attrib['cap']
        for t in [t for m in members for t in m._element.iter(qn('a:t'))]:
            first = [t is next(t.getparent().getparent().iter(qn('a:t')))]   # each paragraph starts with a capital
            def fix(m):
                w = m.group(0)
                if w.upper() in ACRONYMS:
                    out = w.upper()
                elif w.upper() in PROPER:
                    out = w[:1].upper() + w[1:].lower()
                elif first[0]:
                    out = w[:1].upper() + w[1:].lower()
                else:
                    out = w.lower()
                first[0] = False
                return out
            t.text = _re.sub(r"[A-Za-z][A-Za-z'&]*", fix, t.text or '')


def fit_labels(slide):
    """value labels that do not fit inside their bar or segment: moved just beside it (right, then left) when that
    room is free, else left out, the way a consulting chart drops the label of a sliver. Returns the labels moved
    and dropped."""
    import re as _re
    from pptx.oxml.ns import qn
    E = 12700.0

    def box(sh):
        return [sh.left / E, sh.top / E, (sh.left + sh.width) / E, (sh.top + sh.height) / E]

    def ink(sh):
        x0, y0, x1, y1 = box(sh)
        szs = [int(r.get('sz')) / 100 for r in sh._element.iter(qn('a:rPr')) if r.get('sz')]
        z = max(szs) if szs else 10
        return [x0 + 0.3 * z, y0 + 0.15 * z, x1 - 0.3 * z, y1 - 0.15 * z]

    def hit(a, b, pad=1.0):
        return min(a[2], b[2]) - max(a[0], b[0]) > pad and min(a[3], b[3]) - max(a[1], b[1]) > pad
    marks, texts, tops = [], [], []
    for sh in slide.shapes:
        nm = sh.name or ''
        if nm.startswith(('gen_fill', 'gen_seg')) and sh._element.find(qn('p:spPr') + '/' + qn('a:solidFill')) is not None:
            tops.append((box(sh), sh))                   # every filled shape, in drawing order
        if _re.match(r'gen_(seg|fill)_(seg|bar|col|stack|step|cost|s\d)', nm) and                 sh._element.find(qn('p:spPr') + '/' + qn('a:solidFill')) is not None:
            marks.append((box(sh), sh))
        elif nm.startswith('gen_text') and sh.has_text_frame and sh.rotation == 0:
            texts.append(sh)
    moved, dropped = [], []
    for t in texts:
        if not C.CS.is_value(C.CS.key_of(t.name), t.text_frame.text):
            continue
        b = ink(t)
        cx, cy = (b[0] + b[2]) / 2, (b[1] + b[3]) / 2
        own = [m for m, sh in marks if m[0] <= cx <= m[2] and m[1] <= cy <= m[3]]
        if not own:
            continue
        top = [sh for m_, sh in tops if m_[0] <= cx <= m_[2] and m_[1] <= cy <= m_[3]]
        if top and not any(top[-1] is sh for m_, sh in marks):
            continue                                  # it sits on a disc or tag drawn over the bars: that is its shape
        m = own[-1]
        if b[0] >= m[0] - 0.5 and b[2] <= m[2] + 0.5 and b[1] >= m[1] - 0.5 and b[3] <= m[3] + 0.5:
            continue                                  # it fits
        w, h = b[2] - b[0], b[3] - b[1]
        others = [ink(o) for o in texts if o is not t] + [mm for mm, _ in marks]
        placed = False
        for nx in (m[2] + 3, m[0] - 3 - w):
            cand = [nx, cy - h / 2, nx + w, cy + h / 2]
            if not any(hit(cand, o) for o in others):
                t.left = int(t.left + (nx - b[0]) * E)
                for c in t._element.iter(qn('a:srgbClr')):
                    if c.getparent().getparent().tag == qn('a:rPr'):
                        c.set('val', '262626')
                moved.append(t.text_frame.text)
                placed = True
                break
        if not placed:
            dropped.append(t.text_frame.text)
            t._element.getparent().remove(t._element)
            texts = [o for o in texts if o is not t]
    return moved, dropped


def fix_contrast(slide):
    """text that sits on a filled shape takes white or near-black when its own colour does not read on that fill
    (after recolouring, a dark bar can carry text drawn for a pale one). Lines read on what they sit on (3 to 1);
    a series line that must change keeps clear (delta E 12) of the other series lines."""
    import re as _re
    from pptx.oxml.ns import qn as _qn
    series_ink = []
    moved_ink = {}
    for sh_ in slide.shapes:
        if _re.match(r'gen_line_(line|ser|series|s\d+|trend|curve|smooth|spline|data)', sh_.name or '') or                 _re.match(r'gen_(seg|fill)_(seg|bar|col|stack|area|band|gap|cost)', sh_.name or ''):
            for c_ in sh_._element.iter(_qn('a:srgbClr')):
                series_ink.append(c_.get('val'))
    from pptx.oxml.ns import qn
    filled = []
    for sh in slide.shapes:
        nm = sh.name or ''
        if nm.startswith('gen_') and not nm.startswith(('gen_text', 'gen_line')):
            sf = sh._element.find(qn('p:spPr') + '/' + qn('a:solidFill') + '/' + qn('a:srgbClr'))
            if sf is None:                          # a gradient panel: its first stop is what lines sit on
                sf = sh._element.find(qn('p:spPr') + '/' + qn('a:gradFill') + '//' + qn('a:srgbClr'))
            if sf is not None:
                filled.append((sh.left, sh.top, sh.left + sh.width, sh.top + sh.height, sf.get('val'), sh))
        elif nm.startswith('gen_line') and C.CS.ACTIVE['scale']:
            cx, cy = sh.left + sh.width / 2, sh.top + sh.height / 2
            under = [f for f in filled if f[0] <= cx <= f[2] and f[1] <= cy <= f[3] and f[5] is not sh]
            bg = under[-1][4] if under else 'FFFFFF'
            for c in sh._element.iter(qn('a:srgbClr')):
                if c.getparent().getparent().tag == qn('a:ln'):
                    v = c.get('val')
                    if _re.match(r'gen_line_(line|ser|series|s\d+|trend|curve|smooth|spline|data|gap|lead)', nm) \
                            or C.CS.is_fixed(v):
                        if C.CS.contrast(v, bg) >= 3.0:
                            continue                # a series line keeps the colour that sets it apart
                        others = [o for o in series_ink if o != v]
                        cand = v
                        for need in (3.0, 3.6, 4.5, 6.0, 8.0):   # readable, and still apart from the other series
                            cand = C.CS.readable_on(v, bg, need)
                            if all(C.CS.delta_e(cand, o) >= 12 for o in others):
                                break
                        c.set('val', cand)
                        series_ink.append(cand)
                        moved_ink[v.upper()] = cand          # its legend swatch follows it
                        continue
                    if C.CS.contrast(v, bg) < 3.0 and (not C.CS.is_neutral(v) or C.CS.lum(bg) < 0.2):
                        c.set('val', C.CS.readable_on(v, bg, 3.0))      # an arrow on a dark panel, a pale line
        elif nm.startswith('gen_text') and sh.has_text_frame:
            cx, cy = sh.left + sh.width / 2, sh.top + sh.height / 2
            under = [f for f in filled if f[0] <= cx <= f[2] and f[1] <= cy <= f[3]]
            if not under:
                if C.CS.ACTIVE['scale']:                # coloured text on the white page reads at 4.5 to 1
                    for c in sh._element.iter(qn('a:srgbClr')):
                        rp = c.getparent().getparent()
                        if c.getparent().tag == qn('a:solidFill') and rp.tag == qn('a:rPr') \
                                and not C.CS.is_neutral(c.get('val')):
                            z = int(rp.get('sz', '1000')) / 100.0
                            need = 3.0 if (z >= 18 or (z >= 14 and rp.get('b') in ('1', 'true'))) else 4.5
                            c.set('val', C.CS.readable_on(c.get('val'), 'FFFFFF', need))
                continue
            fill = under[-1][4]
            for c in sh._element.iter(qn('a:srgbClr')):
                rp = c.getparent().getparent()
                if c.getparent().tag == qn('a:solidFill') and rp.tag == qn('a:rPr'):
                    z = int(rp.get('sz', '1000')) / 100.0       # large text needs 3 to 1, small text 4.5 to 1
                    c.set('val', C.CS.ink_for(fill, c.get('val'), z, rp.get('b') in ('1', 'true')))
    if moved_ink:                                   # a legend line or swatch keeps the colour of the series it names
        for sh in slide.shapes:
            if _re.search(r'_(leg|legend|lg|key)(_\d+)?$', sh.name or ''):
                for c in sh._element.iter(qn('a:srgbClr')):
                    if c.get('val').upper() in moved_ink:
                        c.set('val', moved_ink[c.get('val').upper()])


def _line_inks(slide):
    """{shape element id: line colour as drawn} for every line of the chart."""
    from pptx.oxml.ns import qn
    out = {}
    for sh in slide.shapes:
        if (sh.name or '').startswith('gen_line'):
            c = sh._element.find('.//' + qn('a:ln') + '//' + qn('a:srgbClr'))
            if c is not None:
                out[sh.name] = c.get('val').upper()
    return out


def sync_legend_lines(slide, orig):
    """a legend line swatch ends in the final colour of the series line it was drawn to match (same colour when
    drawn), whatever recolouring or contrast step moved that line afterwards."""
    import re as _re
    from pptx.oxml.ns import qn
    final = {}
    for sh in slide.shapes:
        nm = sh.name or ''
        if nm.startswith('gen_line') and not _re.search(r'_(leg|legend|lg|key)(_\d+)?$', nm):
            c = sh._element.find('.//' + qn('a:ln') + '//' + qn('a:srgbClr'))
            o = orig.get(sh.name)
            if c is not None and o and _re.match(r'gen_line_(line|ser|series|s\d+|trend|curve|smooth|spline|data)', nm):
                final.setdefault(o, c.get('val'))
    for sh in slide.shapes:
        if _re.match(r'gen_line_(leg|legend|lg|key)(_\d+)?$', sh.name or ''):
            o = orig.get(sh.name)
            c = sh._element.find('.//' + qn('a:ln') + '//' + qn('a:srgbClr'))
            if o in final and c is not None:
                c.set('val', final[o])


def build_deck(specs, out, wide=False, box_in=None):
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
        if box_in:                             # drawn for the box it will sit in: no stretching later
            x0, y0, x1, y1 = box_in
            chart['placement_emu'] = [int(x0 * 914400), int(y0 * 914400), int((x1 - x0) * 914400), int((y1 - y0) * 914400)]
        sl = C.add_slide(prs, page['layout'])
        C.furniture(sl, page)
        if wide:
            for shp in sl.shapes:              # read all four first: a placeholder inherits them from its layout
                l, t, w_, h_ = shp.left, shp.top, shp.width, shp.height
                if None not in (l, t, w_, h_):
                    shp.left, shp.top, shp.width, shp.height = int(l * WIDE_X), t, int(w_ * WIDE_X), h_
        if box_in:                             # the page around the box as a deck page has it: title above, source below
            from pptx.util import Inches, Pt
            for shp in list(sl.shapes):
                if not shp.is_placeholder:
                    continue
                t = shp.text_frame.text.strip() if shp.has_text_frame else ''
                if shp.placeholder_format.type == 1:
                    shp.left, shp.top, shp.width, shp.height = Inches(0.29), Inches(0.22), Inches(12.8), Inches(0.9)
                    for para in shp.text_frame.paragraphs:
                        for r in para.runs:
                            r.font.size = Pt(26)
                elif t.lower().startswith('source'):
                    shp.left, shp.top, shp.width, shp.height = Inches(0.29), Inches(box_in[3] + 0.08), Inches(12.8), Inches(0.3)
                else:
                    shp._element.getparent().remove(shp._element)
        import time as _time
        C.DEADLINE[0] = _time.time() + FORM_SECONDS        # no form may run past its budget
        C.CS.KIND['name'] = spec['type']
        if C.CS.ACTIVE['brand']:                  # each slide starts with no declared colours
            C.CS.ACTIVE['brand'].update(cache={}, declared=False, scale=set())
        C.CS.ACTIVE['fixed'] = set()
        n0 = len(sl.shapes)
        try:
            K.DRAW[spec['type']](C.Job(slide=sl, box_emu=C.chart_box(chart), chart=chart, page=page), spec)
        except C.FormTimeout as e:
            raise SystemExit('FORM TIMEOUT: %s %s (limit %g s); a fit or placement loop did not finish'
                             % (spec['type'], e, FORM_SECONDS))
        finally:
            C.DEADLINE[0] = None
        for shp in list(sl.shapes)[n0:]:       # the form's name travels with its shapes, for the checker's caps
            cn = shp._element.find('.//{http://schemas.openxmlformats.org/presentationml/2006/main}cNvPr')
            if cn is not None and (shp.name or '').startswith('gen_'):
                cn.set('descr', 'form:' + spec['type'])
        if C.CS.ACTIVE['scale']:
            mv, dr = fit_labels(sl)
            if dr:
                print('note: %s: %d value label(s) too big for their sliver were left out: %s'
                      % (spec['type'], len(dr), ', '.join(dr[:6])))
        orig = _line_inks(sl)                     # each line's colour as the form drew it
        if C.CS.ACTIVE['brand']:
            recolour(sl, spec['type'])
        fix_contrast(sl)
        sync_legend_lines(sl, orig)
        sentence_case(sl)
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
    C.CS.ACTIVE['scale'] = True                  # every chart form is drawn on the one type scale and bar rule
    box_in = None
    if '--box' in argv:
        i = argv.index('--box')
        box_in = [float(v) for v in argv[i + 1].split(',')]
        argv = argv[:i] + argv[i + 2:]
    if '--brand-colors' in argv:
        i = argv.index('--brand-colors')
        C.CS.set_brand(*argv[i + 1].split(','))
        argv = argv[:i] + argv[i + 2:]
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
    build_deck(specs, out, wide='--narrow' not in argv, box_in=box_in)
    print('wrote', out, '|', len(specs), 'slides')
    if '--render' in argv:                      # pictures first, so a failing check still leaves them
        pngs = render_any(out, os.path.splitext(out)[0], wide='--narrow' not in argv)
        print('rendered %d png -> %s' % (len(pngs), os.path.splitext(out)[0]))
        argv = [a for a in argv if a != '--render']
    if '--check' in argv:
        gc = os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(HERE))), 'presentation-slides', 'tool')
        sys.path.insert(0, gc)
        import geocheck
        bad = geocheck.report(out, box_in=box_in, brand=C.CS.ACTIVE['brand'])
        if bad:
            return 3
    if '--render' in argv:
        pngs = render_any(out, os.path.splitext(out)[0], wide='--narrow' not in argv)
        print('rendered %d png -> %s' % (len(pngs), os.path.splitext(out)[0]))
    return 0


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
