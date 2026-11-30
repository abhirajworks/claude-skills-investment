"""bar_horizontal_newdata.py - new-data check of the horizontal bar builder (not the gallery): reference lines.

  python src/gen/bar_horizontal_newdata.py            build every case into PROTO/gen/bar_horizontal_newdata.pptx and check it
  python src/gen/bar_horizontal_newdata.py --render   also render it to PROTO/gen/bar_horizontal_newdata/slideNNN.png (render lock)

Checks, measured on what the builder draws (no render needed):
  R1 the reference line is drawn at its value on the scale the bars use (0.5 pt; 100 % bars: the value is a percent),
     from the top row to the bottom row
  R2 its label is printed once, starting with the label as given, with the value added only when the label does not
     show it (a value of 1,000 or more with its thousands separator)
  R3 no two chart texts overlap (ink boxes, > 1 pt both ways, as picture_test S6); every text lies inside the chart box;
     the line keeps 1.5 pt from every text and legend square it passes
  R4 a ref_line value that is not a number, a 100 % value outside 0..100 and a ref_line in a dashboard panel are refused
Prints one ok / FAIL line per case; exit 1 when a case fails. Nothing is written under C:/Users/example-user/tester.

Regression (seen 2026-10-14/15 on new data): rows 430 / 142 / 500 / 700 and ref_line 1,500 labelled
'2019 target for 2024: $1,500m' drew the line at 500 (the label's '1,500' was read as '1' and '500') and the value
scale stopped at the data maximum (700). Cases B6-B11 come from the critic's report of the first repair
(gen_status/refline_fix.check.md, F1, F2, F3, F7 and the notes).
"""
import os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import common as C                   # noqa: E402
import bar_horizontal as B           # noqa: E402
import bar_horizontal_demo as D      # noqa: E402

DECK = os.path.join(C.GEN_PROTO, 'bar_horizontal_newdata.pptx')
TARGET = dict(value=1500, label='2019 target for 2024: $1,500m', color='C00000')
QTR = [('2021', [10, 14]), ('2022', [12, 18]), ('2023', [15, 17])]

# (name, title, subtitle, simple_chart args, add_extras args)
CASES = [
    ('U2 regression: line beyond the longest bar', 'Revenue vs target', '',
     dict(kind='bar_horizontal', rows=[('A', 430), ('B', 142), ('C', 500), ('D', 700)], series=['Revenue'], fmt='$1,234m'),
     dict(ref_line=TARGET)),
    ('B1 line left of zero', 'B1', '',
     dict(kind='bar_horizontal', rows=[('A', 40), ('B', 25), ('C', -30), ('D', 60)], series=['Margin'], fmt='$1,234m'),
     dict(ref_line=dict(value=-200, label='Covenant floor', color='C00000'))),
    ('B2 floating, value axis reaches the line', 'B2', '',
     dict(kind='floating_bar', rows=[('DCF', 20), ('Comps', 15)], starts=[30, 28], fmt='$1'),
     dict(ref_line=dict(value=90, label='Offer $90', color='C00000'))),
    ('B3 line near the axis title', 'B3', '',
     dict(kind='bar_horizontal', rows=[('A', 400), ('B', 300), ('C', 500)], series=['Revenue']),
     dict(axis_title='Revenue by business unit ($m)', ref_line=dict(value=40, label='Minimum', color='C00000'))),
    ('B4 stacked with a legend, line beyond the bars', 'B4', '',
     dict(kind='bar_horizontal_stacked', rows=[('A', [3, 4]), ('B', [5, 2])], series=['X', 'Y']),
     dict(ref_line=dict(value=20, label='2019 target', color='C00000'))),
    ('B5 side column, line beyond the bars', 'B5', '',
     dict(kind='bar_horizontal', rows=[('A', 430), ('B', 142), ('C', 700)], series=['Revenue'], fmt='$1,234m'),
     dict(ref_line=TARGET, side_columns=[dict(header='Growth', values=['12%', '8%', '-3%'])])),
    ('B6 clustered with a legend, line beyond the bars', 'B6', '',
     dict(kind='bar_horizontal_clustered', rows=QTR, series=['Plan', 'Actual']),
     dict(ref_line=dict(value=30, label='Stretch goal', color='C00000'))),
    ('B7 100 % bars, line at 50 %', 'B7', '',
     dict(kind='bar_horizontal_stacked_100', rows=[('North', [30, 50, 20]), ('South', [10, 70, 20])], series=['A', 'B', 'C']),
     dict(ref_line=dict(value=50, label='Half', color='C00000'))),
    ('B8 diverging, long subtitle', 'B8', 'Shares of adults by answer, with the goal for the share answering very; the line '
     'must stay below this subtitle',
     dict(kind='bar_horizontal_stacked', variant='diverging', rows=[('Fast food worker', [6, 17, 39, 38]),
          ('Teacher', [26, 38, 26, 10])], series=['Not at all', 'Not very', 'Somewhat', 'Very']),
     dict(ref_line=dict(value=8, label='Goal', color='C00000'))),
    ('B9 line just past the longest bar crosses its end label', 'B9', '',
     dict(kind='bar_horizontal', rows=[('A', 430), ('B', 142), ('C', 700)], series=['Revenue'], fmt='$1,234m'),
     dict(ref_line=dict(value=730, label='Plan', color='C00000'))),
    ('B10 millions without a format', 'B10', '',
     dict(kind='bar_horizontal', rows=[('A', 4200000), ('B', 3100000)], series=['Revenue']),
     dict(ref_line=dict(value=6000000, label='Goal', color='C00000'))),
    ('B11 clustered with an axis title', 'B11', '',
     dict(kind='bar_horizontal_clustered', rows=QTR, series=['Plan', 'Actual']),
     dict(axis_title='Sales ($M)', ref_line=dict(value=25, label='Stretch goal', color='C00000'))),
]

ERRORS = [
    ('E1 ref_line value missing', 'bar_horizontal', dict(ref_line=dict(label='No value'))),
    ('E2 ref_line value is text', 'bar_horizontal', dict(ref_line=dict(value='1,500', label='Text'))),
    ('E3 100 % bars, value above 100', 'bar_horizontal_stacked_100', dict(ref_line=dict(value=150, label='Over'))),
    ('E4 100 % bars, value below 0', 'bar_horizontal_stacked_100', dict(ref_line=dict(value=-5, label='Under'))),
]


class Recorder:
    """records the texts (with their ink boxes), lines, bars and legend squares the builder draws, in chart pt"""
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
            elif key == 'legend':
                self.swatches.append(tuple(r))
            return self._r(job, r, fill, key, kind)
        C.text, C.line, C.rect = text, line, rect
        return self

    def __exit__(self, *a):
        C.text, C.line, C.rect = self._t, self._l, self._r


def _spans(args):
    """segment id -> (lo, hi) in value units as the builder lays the bars out (100 %: shares 0..1)"""
    kind = args['kind']
    out = {}
    for i, (cat, vals) in enumerate(args['rows']):
        vals = list(vals) if isinstance(vals, (list, tuple)) else [vals]
        a = float((args.get('starts') or [0.0] * len(args['rows']))[i])
        if kind == 'bar_horizontal_clustered':            # each series its own bar from zero
            for j, v in enumerate(vals):
                out['s%d_%d' % (i, j)] = (min(0.0, v), max(0.0, v))
        elif kind == 'bar_horizontal_stacked_100':
            tot, acc = sum(abs(v) for v in vals) or 1.0, 0.0
            for j, v in enumerate(vals):
                out['s%d_%d' % (i, j)] = (acc, acc + abs(v) / tot)
                acc += abs(v) / tot
        elif args.get('variant') == 'diverging':          # first half left of the centre line, the rest right
            kl = len(vals) // 2
            half = abs(vals[kl]) / 2.0 if len(vals) % 2 else 0.0
            acc = -half
            for j in range(kl - 1, -1, -1):
                out['s%d_%d' % (i, j)] = (acc - abs(vals[j]), acc)
                acc -= abs(vals[j])
            acc = half
            for j in range(kl + (1 if len(vals) % 2 else 0), len(vals)):
                out['s%d_%d' % (i, j)] = (acc, acc + abs(vals[j]))
                acc += abs(vals[j])
        else:                                             # stacked end to end from the start
            pos = neg = a
            for j, v in enumerate(vals):
                out['s%d_%d' % (i, j)] = (pos, pos + v) if v >= 0 else (neg + v, neg)
                if v >= 0:
                    pos += v
                else:
                    neg += v
    return out


def _scale(args, rects):
    """(value -> x) from the drawn bars: the bar of the largest value span gives the pt per value and its start"""
    span = _spans(args)
    best = None
    for key, (x, y, w, h) in rects:
        if key in span:
            lo, hi = span[key]
            if hi > lo and (best is None or hi - lo > best[0]):
                best = (hi - lo, x, w, lo)
    d, x, w, lo = best
    return lambda v: x + (v - lo) * w / d


def check(name, args, extras, rec, W, H):
    faults = []
    r = extras['ref_line']
    v = float(r['value'])
    pct = args['kind'] == 'bar_horizontal_stacked_100'
    xs = _scale(args, rec.rects)
    want = xs(v / 100.0 if pct else v)
    groups = {}                       # the line may be drawn in pieces (gaps at text): grouped by its x
    for key, pts in rec.lines:
        if key == 'ref':
            groups.setdefault(round(pts[0][0], 1), []).append(pts)
    by0 = min(q[1] for _, q in rec.rects)
    by1 = max(q[1] + q[3] for _, q in rec.rects)
    if len(groups) != 1:
        faults.append('R1 %d reference lines drawn (x %s), 1 given' % (len(groups), sorted(groups)))
    for x, pieces in groups.items():
        if abs(x - want) > 0.5:
            faults.append('R1 line %s at x %.1f pt, its value is at %.1f pt' % (r['value'], x, want))
        ys = [p[1] for pts in pieces for p in pts]
        if min(ys) > by0 + 0.5 or max(ys) < by1 - 0.5:
            faults.append('R1 line spans %.1f..%.1f pt, the rows %.1f..%.1f' % (min(ys), max(ys), by0, by1))
    lab = str(r.get('label') if r.get('label') is not None else '')
    hits = [s for _, s, _ in rec.texts if s.startswith(lab) and C.label_shows_value(s, v)]
    if len(hits) != 1:
        faults.append('R2 label %r with its value printed %d times' % (lab, len(hits)))
    elif not C.label_shows_value(lab, v) and abs(v) >= 1000 and ',' not in hits[0][len(lab):]:
        faults.append('R2 label %r: the value has no thousands separator' % hits[0])
    tb = rec.texts
    for a in range(len(tb)):
        sa, A = tb[a][1], tb[a][2]
        if A[0] < -0.5 or A[2] > W + 0.5 or A[1] < -0.5 or A[3] > H + 0.5:
            faults.append('R3 %r outside the chart box (%.1f, %.1f, %.1f, %.1f)' % ((sa,) + tuple(A)))
        for b in range(a + 1, len(tb)):
            sb, Bx = tb[b][1], tb[b][2]
            if min(A[2], Bx[2]) - max(A[0], Bx[0]) > 1.0 and min(A[3], Bx[3]) - max(A[1], Bx[1]) > 1.0:
                faults.append('R3 %r overlaps %r' % (sa, sb))
    obst = [(s, b) for _, s, b in tb] + [('legend square', (x, y, x + w, y + h)) for x, y, w, h in rec.swatches]
    for x, pieces in groups.items():
        for pts in pieces:
            y0, y1 = min(p[1] for p in pts), max(p[1] for p in pts)
            for s, b in obst:
                if b[0] - 1.5 < x < b[2] + 1.5 and min(y1, b[3]) - max(y0, b[1]) > 0.5:
                    faults.append('R3 the line runs through or touches %r' % s)
    return faults


def main(argv):
    allok = True
    for name, kind, extras in ERRORS:
        try:
            D.add_extras(D.simple_chart(kind, [('A', [1, 2] if kind != 'bar_horizontal' else 1)],
                                        series=['x', 'y'] if kind != 'bar_horizontal' else None), **extras)
            print('FAIL %s: not refused' % name); allok = False
        except SystemExit as ex:
            ok = 'DATA ERROR' in str(ex)
            print('%s %s: %s' % ('ok  ' if ok else 'FAIL', name, ex))
            allok &= ok
        except Exception as ex:          # a crash is not a refusal
            print('FAIL %s: %s: %s' % (name, type(ex).__name__, ex)); allok = False
    try:
        import dashboard
        dashboard._expand(dict(family='bar_horizontal', box_pt=[36, 130, 324, 190],
                               spec=dict(rows=[['A', 1]], series=['x'], ref_line=dict(value=5, label='Goal'))))
        print('FAIL E5 ref_line in a dashboard panel: not refused'); allok = False
    except ValueError as ex:
        print('ok   E5 ref_line in a dashboard panel: error %s' % ex)
    except Exception as ex:
        print('FAIL E5 ref_line in a dashboard panel: %s: %s' % (type(ex).__name__, ex)); allok = False
    prs = C.new_deck()
    for name, title, sub, args, extras in CASES:
        try:
            a = dict(args)
            ch = D.add_extras(D.simple_chart(a.pop('kind'), a.pop('rows'), **a), **extras)
            pg = D.simple_page(title, sub or name, 'Source: bar_horizontal_newdata', ch)
            sl = C.add_slide(prs, pg.get('layout') or 'slideLayout11.xml')
            C.furniture(sl, pg)
            box = C.chart_box(ch)
            with Recorder() as rec:
                B.build(prs, C.Job(slide=sl, box_emu=box, chart=ch, page=pg))
            faults = check(name, args, extras, rec, box[2] / 12700.0, box[3] / 12700.0)
        except Exception as ex:
            faults = ['%s: %s' % (type(ex).__name__, ex)]
        print('%s %s%s' % ('ok  ' if not faults else 'FAIL', name, ''.join('\n       ' + f for f in faults)))
        allok &= not faults
    if os.path.normcase(os.path.abspath(DECK)).startswith(os.path.normcase(r'C:\Users\example-user\tester') + os.sep):
        raise SystemExit('refused: decks are never written under C:/Users/example-user/tester (project rule)')
    os.makedirs(os.path.dirname(DECK), exist_ok=True)
    prs.save(DECK)
    print('wrote', DECK)
    if '--render' in argv:
        D.render_deck(DECK)
    print('ALL OK' if allok else 'SOME CASES FAILED')
    return 0 if allok else 1


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
