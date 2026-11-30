"""column_newdata.py - new-data check of the column builder (not the gallery): reference lines.

  python src/gen/column_newdata.py            build every case into PROTO/gen/column_newdata.pptx and check it
  python src/gen/column_newdata.py --render   also render it to PROTO/gen/column_newdata/slideNNN.png (render lock)

Checks, measured on what the builder draws (no render needed):
  R1 every reference line is drawn at its value on the scale the bars use (0.5 pt), across every bar
  R2 the label lines are printed once, as given (wrapped to a quarter of the chart width), with the value added only
     when the label does not show it
  R3 no two chart texts overlap (ink boxes, > 1 pt both ways, as picture_test S6); a label block keeps 1.5 pt from any
     other text; every text lies inside the chart box; no line runs through a text
  R4 the label blocks come in the order of their lines, top to bottom
  R5 a line the given axis cannot show, a value that is not a number, a word too long for the label column and a
     reference line in a dashboard panel are refused (SPEC ERROR / error)
Prints one ok / FAIL line per case; exit 1 when a case fails. Nothing is written under C:/Users/example-user/tester.

Regression (seen 2026-10-14/15 on new data): "axis": "none", values 430 / 142 / 700 and a line at 1,500 labelled
'2019 target for 2024: $1,500m' drew no line (the scale stopped at the data, and the label's '2019' was read as the
value) and stacked the label plus an extra '$1,500m' on the $700m bar's value label. Cases C7-C14 come from the
critic's report of the first repair (gen_status/refline_fix.check.md, F4, F5, F7, F8).
"""
import os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import common as C                   # noqa: E402
import column                        # noqa: E402
import column_data as D              # noqa: E402
import column_make as M              # noqa: E402

DECK = os.path.join(C.GEN_PROTO, 'column_newdata.pptx')
SRC = dict(source='Source: column_newdata')
TARGET = dict(value=1500, label='2019 target for 2024: $1,500m', color='C00000')
REV = dict(categories=['2022', '2023', '2024'], series=[dict(name='Revenue', values=[430, 142, 700])], format='$1,234m')
QTR = dict(categories=['Q1', 'Q2', 'Q3', 'Q4'],
           series=[dict(name='North', values=[10, 12, 14, 9]), dict(name='South', values=[8, 9, 11, 14])], format='$1.0M')
QTR3 = dict(QTR, series=QTR['series'] + [dict(name='East', values=[5, 6, 7, 8])])
EIGHT = [dict(value=300 + 10 * k, label=n) for k, n in enumerate(['Alpha', 'Beta', 'Gamma', 'Delta', 'Epsilon', 'Zeta', 'Eta', 'Theta'])]

CASES = [
    ('U1 regression: no axis, line above the tallest bar', dict(SRC, **REV, type='column', title='Revenue vs target',
        subtitle='Target above every bar', axis='none', reference_lines=[TARGET])),
    ('C1 axis auto, line above the tallest bar', dict(SRC, **REV, type='column', title='C1', subtitle='Ticks reach the line',
        reference_lines=[TARGET])),
    ('C2 line below the lowest bar', dict(SRC, type='column', title='C2', subtitle='Floor -200',
        categories=['A', 'B', 'C', 'D'], series=[dict(name='Margin', values=[40, 25, -30, 60])], format='$1,234m',
        reference_lines=[dict(value=-200, label='Covenant floor', color='C00000')])),
    ('C3 clustered, legend, two lines close together', dict(SRC, **QTR, type='clustered_column', title='C3', subtitle='30 and 29',
        reference_lines=[dict(value=30, label='Stretch goal', color='C00000'), dict(value=29, label='Plan', color='6E7A9C')])),
    ('C4 combo with a right axis, line above the bars', dict(SRC, type='combo_column_line', title='C4', subtitle='Right axis',
        categories=['2021', '2022', '2023'],
        series=[dict(name='Revenue', values=[100, 120, 150]), dict(name='Margin', values=[12, 15, 18], kind='line', axis='right')],
        format='$1,234M', right_axis=dict(format='12%', title='Margin'),
        reference_lines=[dict(value=400, label='Target', color='C00000'), dict(value=380, label='Plan')])),
    ('C5 floating, no axis, line above', dict(SRC, type='floating_column', title='C5', subtitle='Cap 95', axis='none',
        categories=['Jan', 'Feb', 'Mar'], series=[dict(name='Range', values=[[45, 60], [55, 70], [40, 52]])], format='$1M',
        reference_lines=[dict(value=95, label='Cap', color='C00000')])),
    ('C6 line inside the range, value added to the label', dict(SRC, type='column', title='C6', subtitle='Average',
        categories=['A', 'B', 'C'], series=[dict(name='Score', values=[50, 80, 65])],
        reference_lines=[dict(value=65, label='Average')])),
    ('C7 legend on top, line on the top tick', dict(SRC, **QTR, type='clustered_column', title='C7', subtitle='Legend top',
        legend='top', reference_lines=[dict(value=30, label='Stretch goal', color='C00000')])),
    ('C8 line just above the tallest bar crosses its value label', dict(SRC, **REV, type='column', title='C8',
        subtitle='Line at 730', reference_lines=[dict(value=730, label='Plan', color='C00000')])),
    ('C9 long label wraps', dict(SRC, **REV, type='column', title='C9', subtitle='74 characters', reference_lines=[dict(value=1500,
        label='Target set by the board in the 2019 strategy review for the 2024 financial year', color='C00000')])),
    ('C10 eight lines close together keep their order', dict(SRC, **REV, type='column', title='C10', subtitle='300 to 370',
        reference_lines=EIGHT)),
    ('C11 two lines given low first', dict(SRC, **REV, type='column', title='C11', subtitle='Plan 400, Target 420',
        reference_lines=[dict(value=400, label='Plan'), dict(value=420, label='Target', color='C00000')])),
    ('C12 legend right, line at its height', dict(SRC, **QTR3, type='clustered_column', title='C12', subtitle='Line at 3',
        legend='right', reference_lines=[dict(value=3, label='Minimum order level', color='C00000')])),
    ('C15 legend right, line in the middle of it', dict(SRC, **QTR3, type='clustered_column', title='C15', subtitle='Line at 6',
        legend='right', reference_lines=[dict(value=6, label='Minimum order level', color='C00000')])),
    ('C13 digits inside a word are not the value', dict(SRC, **REV, type='column', title='C13', subtitle='Q4 target at 4',
        reference_lines=[dict(value=4, label='Q4 target')])),
    ('C14 three lines: above, inside, below, no axis', dict(SRC, **REV, type='column', title='C14', subtitle='1500, 400, -100',
        axis='none', reference_lines=[TARGET, dict(value=400, label='Mid'), dict(value=-100, label='Floor')])),
]

ERRORS = [
    ('E1 given axis leaves the line out', dict(type='column', categories=['A', 'B'], series=[dict(name='x', values=[1, 2])],
        axis=dict(min=0, max=10, step=5), reference_lines=[dict(value=15, label='Too high')]), 'outside the value axis'),
    ('E2 line value missing', dict(type='column', categories=['A'], series=[dict(name='x', values=[1])],
        reference_lines=[dict(label='No value')]), 'numeric "value"'),
    ('E3 line value is text', dict(type='column', categories=['A'], series=[dict(name='x', values=[1])],
        reference_lines=[dict(value='1,500', label='Text')]), 'numeric "value"'),
    ('E4 a word too long for the label column', dict(type='column', categories=['A'], series=[dict(name='x', values=[1])],
        reference_lines=[dict(value=1, label='Supercalifragilisticexpialidocious-and-even-longer-than-that')]), 'wider than'),
]


class Recorder:
    """records the texts (with their ink boxes, turned with the text), lines and bars the builder draws, in chart pt"""
    def __enter__(self):
        self.texts, self.lines, self.rects, self.swatches = [], [], [], []
        self._t, self._l, self._r = C.text, C.line, C.rect

        def text(job, s, x, y, st, align='l', valign='baseline', angle=0.0, key=None):
            n = len(job.ink)
            out = self._t(job, s, x, y, st, align, valign, angle, key)
            if len(job.ink) > n:
                self.texts.append((key, s, job.ink[-1]))
            return out

        def line(job, pts, pen, key=None):
            self.lines.append((key, [tuple(p) for p in pts]))
            return self._l(job, pts, pen, key)

        def rect(job, r, fill, key=None, kind='seg'):
            if kind == 'seg':
                self.rects.append((key, tuple(r)))
            elif key == 'legend':                 # legend squares: a line keeps clear of them too
                self.swatches.append(tuple(r))
            return self._r(job, r, fill, key, kind)
        C.text, C.line, C.rect = text, line, rect
        return self

    def __exit__(self, *a):
        C.text, C.line, C.rect = self._t, self._l, self._r


def _scale(spec, rects):
    """(value -> y) from the drawn bars: the bar of the largest value span gives the pt per value and the zero line"""
    vals = {}
    floating = spec['type'] == 'floating_column'
    colser = [s for s in spec['series'] if (s.get('kind') or 'column') == 'column']
    n = 0
    for i in range(len(spec['categories'])):
        for s in colser:
            vals['s%d_0' % n] = s['values'][i]
            n += 1
    best = None
    for key, (x, y, w, h) in rects:
        v = vals.get(key)
        if v is None:
            continue
        lo, hi = (min(v), max(v)) if floating else (min(v, 0.0), max(v, 0.0))
        if hi > lo and (best is None or hi - lo > best[0]):
            best = (hi - lo, y, h, hi)
    span, y, h, hi = best
    return lambda v: y + (hi - v) * h / span


def _want_lines(spec, W):
    """the label lines column_data prints for each reference line (wrapped label, then the value unless shown)"""
    vals = [v for s in spec['series'] for v in (s['values'] if spec['type'] != 'floating_column' else [x for p in s['values'] for x in p])]
    fm = D._fmt_spec(spec, vals)
    st = C.TextStyle(face=(spec.get('font') or 'ARIAL').upper(), size=float(spec.get('label_pt') or 11.0))
    out = []
    for r in spec.get('reference_lines') or []:
        lab = str(r['label']) if r.get('label') not in (None, '') else ''
        ls = (C.wrap(lab, st, 0.25 * W) or [lab]) if lab and C.text_width(lab, st) > 0.25 * W else ([lab] if lab else [])
        if not C.label_shows_value(lab, r['value']):
            ls.append(D._fmt_hu(r['value'], fm))
        out.append(ls)
    return out


def check(name, spec, rec, W, H):
    faults = []
    refs = spec.get('reference_lines') or []
    ys = _scale(spec, rec.rects)
    groups = {}                       # one line may be drawn in pieces (gaps at text): grouped by its height
    for key, pts in rec.lines:
        if key == 'ref':
            groups.setdefault(round(pts[0][1], 1), []).append(pts)
    bx0 = min(r[0] for _, r in rec.rects)
    bx1 = max(r[0] + r[2] for _, r in rec.rects)
    for r in refs:
        want = ys(float(r['value']))
        g = [ps for y, ps in groups.items() if abs(y - want) <= 0.5]
        if not g:
            faults.append('R1 no line at %s (y %.1f pt); lines at %s' % (r['value'], want, sorted(groups)))
            continue
        xs = [p[0] for pts in g[0] for p in pts]
        if min(xs) > bx0 + 0.5 or max(xs) < bx1 - 0.5:
            faults.append('R1 line %s does not run across every bar (%.1f..%.1f, bars %.1f..%.1f)' % (r['value'], min(xs), max(xs), bx0, bx1))
    if len(groups) != len(set(round(ys(float(r['value'])), 1) for r in refs)):
        faults.append('R1 %d line heights drawn, %d given' % (len(groups), len(refs)))
    # R2: the label lines as given
    want_blocks = _want_lines(spec, W)
    got = sorted(s for key, s, _ in rec.texts if key == 'refann')
    if got != sorted(l for b in want_blocks for l in b):
        faults.append('R2 label lines %r, expected %r' % (got, want_blocks))
    # R3: no text on text, labels clear of other text, nothing outside the box, no line through text
    tb = rec.texts
    for a in range(len(tb)):
        ka, sa, A = tb[a]
        if A[0] < -0.5 or A[2] > W + 0.5 or A[1] < -0.5 or A[3] > H + 0.5:
            faults.append('R3 %r outside the chart box (%.1f, %.1f, %.1f, %.1f)' % ((sa,) + tuple(A)))
        for b in range(a + 1, len(tb)):
            kb, sb, B = tb[b]
            m = 1.0 if (ka == 'refann') == (kb == 'refann') else -1.5      # a label block keeps 1.5 pt from other text
            if min(A[2], B[2]) - max(A[0], B[0]) > m and min(A[3], B[3]) - max(A[1], B[1]) > m:
                faults.append('R3 %r touches %r' % (sa, sb))
    obst = [(s, b) for _, s, b in tb] + [('legend square', (x, y, x + w, y + h)) for x, y, w, h in rec.swatches]
    for y, pieces in groups.items():
        for pts in pieces:
            x0, x1 = min(p[0] for p in pts), max(p[0] for p in pts)
            for s, b in obst:              # a line keeps 1.5 pt from every text and legend square it passes
                if b[1] - 1.5 < y < b[3] + 1.5 and min(x1, b[2]) - max(x0, b[0]) > 0.5:
                    faults.append('R3 the line at y %.1f runs through or touches %r' % (y, s))
    for ka, sa, A in tb:                   # a legend item on a label's row reads as part of the label block
        if ka == 'refann':
            for kb, sb, B in tb:
                if kb == 'legend' and min(A[3], B[3]) - max(A[1], B[1]) > -2.0:
                    faults.append('R3 label %r shares a row with legend item %r' % (sa, sb))
    # R4: label blocks in line order (first line of each block, by its line's height)
    pos = {}
    for key, s, b in tb:
        if key == 'refann':
            pos.setdefault(s, b[1])
    order = [b[0] for _, b in sorted(zip([ys(float(r['value'])) for r in refs], want_blocks), key=lambda t: t[0]) if b]
    tops = [pos.get(s) for s in order]
    if None not in tops and tops != sorted(tops):
        faults.append('R4 label blocks out of line order: %r' % [s for _, s in sorted(zip(tops, order))])
    return faults


def main(argv):
    allok = True
    for name, spec, msg in ERRORS:
        try:
            D.make_page(spec)
            print('FAIL %s: not refused' % name); allok = False
        except D.SpecError as ex:
            ok = msg in str(ex)
            print('%s %s: SPEC ERROR %s' % ('ok  ' if ok else 'FAIL', name, ex))
            allok &= ok
        except Exception as ex:          # a crash is not a refusal
            print('FAIL %s: %s: %s' % (name, type(ex).__name__, ex)); allok = False
    try:
        import dashboard
        dashboard._expand(dict(family='column', box_pt=[36, 130, 324, 190], spec=dict(REV, type='column', reference_lines=[TARGET])))
        print('FAIL E5 reference line in a dashboard panel: not refused'); allok = False
    except ValueError as ex:
        print('ok   E5 reference line in a dashboard panel: error %s' % ex)
    except Exception as ex:
        print('FAIL E5 reference line in a dashboard panel: %s: %s' % (type(ex).__name__, ex)); allok = False
    prs = C.new_deck()
    for name, spec in CASES:
        try:
            page, chart, warn = D.make_page(spec)
            sl = C.add_slide(prs, page.get('layout') or 'slideLayout11.xml')
            C.furniture(sl, page)
            box = C.chart_box(chart)
            with Recorder() as rec:
                column.build(prs, C.Job(slide=sl, box_emu=box, chart=chart, page=page))
            faults = check(name, spec, rec, box[2] / 12700.0, box[3] / 12700.0)
        except Exception as ex:
            faults, warn = ['%s: %s' % (type(ex).__name__, ex)], []
        print('%s %s%s' % ('ok  ' if not faults else 'FAIL', name, ''.join('\n       ' + f for f in faults)))
        for w in warn:
            print('       warning: %s' % w)
        allok &= not faults
    M._guard(DECK)
    os.makedirs(os.path.dirname(DECK), exist_ok=True)
    prs.save(DECK)
    print('wrote', DECK)
    if '--render' in argv:
        pngs = M.render(DECK, os.path.splitext(DECK)[0])
        print('rendered %d png -> %s' % (len(pngs), os.path.splitext(DECK)[0]))
    print('ALL OK' if allok else 'SOME CASES FAILED')
    return 0 if allok else 1


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
