"""gantt_pie_harvey_newdata.py - new-data check of the gantt / pie / harvey builder (not the gallery).

  python src/gen/gantt_pie_harvey_newdata.py errors      input validation and number formatting (no deck)
  python src/gen/gantt_pie_harvey_newdata.py build       the edge-case charts -> PROTO/gen/gantt_pie_harvey_newdata.pptx (the one
                                                         family deck; picture_test overwrites it again on its next build)
  python src/gen/gantt_pie_harvey_newdata.py render      -> PROTO/gen/gantt_pie_harvey_newdata/slideNN.png (render lock)

Each chart is a user record (job.chart['user']) as documented in skill-src/types/gantt_pie_harvey.md.
"""
import os, sys, json, warnings, subprocess, glob, time
import datetime as dt
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import common as C
import gantt_pie_harvey as B
import gantt_pie_harvey_data as D
import gantt_pie_harvey_gallery as G
import gantt_pie_harvey_title as T

DECK = os.path.join(C.GEN_PROTO, 'gantt_pie_harvey_newdata.pptx')
OUT = os.path.join(C.GEN_PROTO, 'gantt_pie_harvey_newdata')

SL = [
    ('F3 pie: 14 slices, long names', dict(chart_type='pie', style=dict(font='CENTURY GOTHIC', label_pt=10), user=dict(
        slices=[dict(name=n, value=v) for n, v in [
            ('North American Enterprise Software', 31), ('Europe', 18), ('Asia Pacific', 12), ('Latin America', 8),
            ('Middle East and Africa', 6), ('Canada', 5), ('Japan', 4), ('Korea', 3.5), ('Australia', 3), ('India', 2.5),
            ('Nordics', 2), ('Benelux', 1.6), ('Iberia', 1.2), ('Other emerging markets', 0.9)]]))),
    ('F4 pie: negative dropped', dict(chart_type='pie', style=dict(font='ARIAL', label_pt=12), user=dict(
        negatives='drop', label_content=['name', 'value', 'pct'], formats=dict(value=dict(prefix='$', suffix='M', decimals=1)),
        slices=[dict(name='Core', value=60.2), dict(name='Services', value=35.3), dict(name='Write-off', value=-4.5)]))),
    ('F5 pie: one slice of 100%', dict(chart_type='pie', style=dict(font='CENTURY GOTHIC', label_pt=12), user=dict(
        slices=[dict(name='Everything', value=42)]))),
    ('F6 donut: near-zero slice, $1,200B', dict(chart_type='pie', style=dict(font='ARIAL', label_pt=12), user=dict(
        variant='donut', label_content=['name', 'value'], formats=dict(value=dict(prefix='$', suffix='B')),
        total=['Total', '$2,050B'],
        slices=[dict(name='US', value=1200), dict(name='China', value=600), dict(name='EU', value=249.6),
                dict(name='Rounding', value=0.4)]))),
    ('F7 gantt: 2 years of months', dict(chart_type='gantt', style=dict(font='CENTURY GOTHIC', label_pt=12), user=dict(
        time=dict(start='2025-01-01', end='2027-01-01', tiers=['year', 'month']),
        rows=[dict(label='Discovery', bars=[dict(start='2025-01-15', end='2025-06-30', color='3AA6B3')]),
              dict(label='Build', bars=[dict(start='2025-06-01', end='2026-08-31', color='FF9C52', label='Build 15 months')]),
              dict(label='Launch', milestones=[dict(date='2026-10-01', color='EA4D34', label='Go live')])]))),
    ('F7 gantt: 45 days of days', dict(chart_type='gantt', style=dict(font='CENTURY GOTHIC', label_pt=12), user=dict(
        time=dict(start='2025-03-01', end='2025-04-15', tiers=['month', 'day']),
        rows=[dict(label='Sprint 1', bars=[dict(start='2025-03-03', end='2025-03-17', color='A9CF41')]),
              dict(label='Sprint 2', bars=[dict(start='2025-03-17', end='2025-03-31', color='A9CF41')]),
              dict(label='Sprint 3', bars=[dict(start='2025-03-31', end='2025-04-14', color='A9CF41')])]))),
    ('F8 F9 gantt: long label, out of range', dict(chart_type='gantt',
        style=dict(font='CENTURY GOTHIC', label_pt=12), user=dict(
        time=dict(start='2025-01-06', end='2025-04-07', tiers=['month', 'week']),
        rows=[dict(label='Requirements gathering with every regional stakeholder group and the steering committee',
                   bars=[dict(start='2024-12-01', end='2025-01-27', color='3B4254')]),
              dict(label='Design', bars=[dict(start='2025-01-27', end='2025-02-24', color='3AA6B3')]),
              dict(label='Build', bars=[dict(start='2025-02-17', end='2025-05-30', color='FF9C52', label='Build')]),
              dict(label='Zero', bars=[dict(start='2025-02-10', end='2025-02-10', color='EA4D34')]),
              dict(label='Outside', bars=[dict(start='2025-06-01', end='2025-07-01', color='EA4D34')]),
              dict(label='Sign-off', milestones=[dict(date='2025-04-07', color='EA4D34', label='4/7 final sign-off'),
                                                 dict(date='2025-05-01', color='EA4D34', label='after end')])]))),
    ('F10 harvey: 205 data, user path', dict(chart_type='harvey_ball_table', style=dict(font='CENTURY GOTHIC', label_pt=16),
        user=G.HARVEY[205])),
    ('F10 harvey: long headers, labels', dict(chart_type='harvey_ball_table', style=dict(font='CENTURY GOTHIC', label_pt=16), user=dict(
        columns=['Corporate Strategy Office', 'Product Marketing', 'FP&A'],
        rows=[dict(label='Uses marimekko charts in board presentations every quarter', bullet=True, cells=['full', 'half', 'empty']),
              dict(label='Cascade', bullet=True, cells=['three_quarter', 'quarter', 'check'])]))),
    ('N3 harvey: 15 rows', dict(chart_type='harvey_ball_table', style=dict(font='CENTURY GOTHIC', label_pt=16), user=dict(
        columns=['Price', 'Quality', 'Support'],
        rows=[dict(label='Vendor %d' % (i + 1), bullet=bool(i % 2), cells=[['full', 'half', 'quarter', 'three_quarter', 'empty'][(i + j) % 5]
                                                                         for j in range(3)]) for i in range(15)]))),
    ('N4 gantt: one row', dict(chart_type='gantt', style=dict(font='CENTURY GOTHIC', label_pt=12), user=dict(
        time=dict(start='2025-01-01', end='2025-07-01', tiers=['month']),
        rows=[dict(label='Only task', bars=[dict(start='2025-02-01', end='2025-05-01', color='3AA6B3')])]))),
    ('N5 pie: 25 slices', dict(chart_type='pie', style=dict(font='CENTURY GOTHIC', label_pt=10), user=dict(
        slices=[dict(name='Region %d' % (i + 1), value=30.0 / (i + 1)) for i in range(25)]))),
    ('R2 pie: 8 slices, tiny, zero, long', dict(chart_type='pie', style=dict(font='ARIAL', label_pt=12), user=dict(
        label_content=['name', 'value', 'pct'], formats=dict(value=dict(prefix='$', suffix='M', decimals=1)),
        slices=[dict(name='Enterprise subscriptions', value=412.5), dict(name='Consumer', value=233.1),
                dict(name='Public sector', value=96.0), dict(name='Partners', value=51.2), dict(name='Training', value=22.7),
                dict(name='Hardware', value=9.9), dict(name='Other', value=0.3), dict(name='Dormant', value=0)]))),
    ('R2 donut: total, 5 slices', dict(chart_type='pie', style=dict(font='CENTURY GOTHIC', label_pt=11), user=dict(
        variant='donut', total=['Total', '$1,820M'], label_content=['name', 'pct'],
        slices=[dict(name=n, value=v) for n, v in [('North', 700), ('South', 420), ('East', 350), ('West', 300), ('Online', 50)]]))),
    ('R2 pie: exploded, 4 slices', dict(chart_type='pie', style=dict(font='CENTURY GOTHIC', label_pt=12), user=dict(
        variant='exploded', label_content=['name', 'pct'],
        slices=[dict(name='A', value=50), dict(name='B', value=30, explode=True), dict(name='C', value=15),
                dict(name='D', value=5, explode=True)]))),
    ('R2 gantt: 12 rows, 3 columns, overlaps', dict(chart_type='gantt', style=dict(font='ARIAL', label_pt=11), user=dict(
        columns=3, header=dict(fills=[dict(cols=[0, 4], color='3B4254')], column_titles=['Workstream', 'Owner', 'Status']),
        time=dict(start='2025-01-01', end='2025-09-30', tiers=['quarter', 'month']),
        rows=[dict(label='Workstream %d' % (i + 1), bullet=bool(i % 2), columns=['Owner %d' % (i + 1), ['On track', 'At risk', 'Late'][i % 3]],
                   bars=[dict(start='2025-%02d-05' % (1 + i % 6), end='2025-%02d-20' % (3 + i % 6), color=['3AA6B3', 'FF9C52', 'A9CF41'][i % 3],
                              label='Phase %d' % (i + 1) if i % 4 == 0 else None)]
                   + ([dict(start='2025-%02d-01' % (2 + i % 6), end='2025-%02d-10' % (4 + i % 6), color='EA4D34')] if i == 3 else []),
                   milestones=[dict(date='2025-06-15', color='3B4254', label='Gate')] if i == 5 else (
                       [dict(date='2025-07-01', color='3B4254'), dict(date='2025-07-02', color='3B4254'),
                        dict(date='2025-07-03', color='3B4254')] if i == 6 else []))
              for i in range(12)]))),
    ('N6 gantt: milestones on one day, labelled; a title that is far too long for one line of the slide, with more words', dict(
        chart_type='gantt', style=dict(font='ARIAL', label_pt=12), user=dict(
            time=dict(start='2025-01-01', end='2025-06-30', tiers=['month']),
            rows=[dict(label='Release gates', milestones=[dict(date='2025-03-15', color='3B4254', label='Design freeze'),
                                                           dict(date='2025-03-15', color='EA4D34', label='Legal sign-off'),
                                                           dict(date='2025-03-15', color='3AA6B3', label='Budget lock')]),
                  dict(label='Build', bars=[dict(start='2025-01-10', end='2025-03-15', color='A9CF41', label='Core build and the first integration')]),
                  dict(label='Pilot', bars=[dict(start='2025-03-15', end='2025-04-10', color='FF9C52', label='Pilot in four countries')],
                       milestones=[dict(date='2025-04-12', color='3B4254', label='Go / no-go')])]))),
    ('N7 pie: 6 equal slices, long names', dict(chart_type='pie', style=dict(font='ARIAL', label_pt=12), user=dict(
        label_content=['name', 'value', 'pct'], formats=dict(value=dict(prefix='$', suffix='M')),
        slices=[dict(name=n, value=100) for n in ['Government and public sector', 'Financial services and insurance',
                                                  'Retail and consumer goods', 'Healthcare and life sciences',
                                                  'Energy and utilities', 'Telecommunications and media']]))),
    ('N8 pie: two slices, one tiny', dict(chart_type='pie', style=dict(font='CENTURY GOTHIC', label_pt=14), user=dict(
        slices=[dict(name='Everything else together', value=99.2), dict(name='Rounding error', value=0.8)]))),
    ('R2 harvey: 5 columns', dict(chart_type='harvey_ball_table', style=dict(font='CENTURY GOTHIC', label_pt=16), user=dict(
        columns=['Cost', 'Speed', 'Quality', 'Support', 'Fit'], rows=[dict(label=l, bullet=b, cells=c) for l, b, c in [
            ('Option one', False, ['full', 'half', 'quarter', 'empty', 'three_quarter']),
            ('Option two with a long descriptive name', True, ['check', '', 'check', 'half', 'full']),
            ('Option three', True, ['quarter', 'quarter', 'half', 'half', 'full']), ('Option four', False, ['empty'] * 5),
            ('Option five', True, ['full'] * 5), ('Option six', True, [''] * 5)]]))),
]

ERRORS = [
    ('F11 gantt rows=[]', dict(chart_type='gantt', user=dict(time=dict(start='2025-01-01', end='2025-02-01'), rows=[]))),
    ('F12 pie all zero', dict(chart_type='pie', user=dict(slices=[dict(name='a', value=0), dict(name='b', value=0)]))),
    ('F4 pie negative', dict(chart_type='pie', user=dict(slices=[dict(name='a', value=10), dict(name='b', value=-4.5)]))),
    ('F9 reversed bar', dict(chart_type='gantt', user=dict(time=dict(start='2025-01-01', end='2025-03-01'),
                                                           rows=[dict(label='x', bars=[dict(start='2025-02-01', end='2025-01-15')])]))),
    ('F10 harvey bogus symbol', dict(chart_type='harvey_ball_table', user=dict(columns=['A'], rows=[dict(label='x', cells=['bogus'])]))),
    ('F10 harvey 0 rows', dict(chart_type='harvey_ball_table', user=dict(columns=['A'], rows=[]))),
    ('pie empty', dict(chart_type='pie', user=dict(slices=[]))),
]
ERRORS_BUILD = [
    ('N3 harvey 40 rows', dict(chart_type='harvey_ball_table', style=dict(font='CENTURY GOTHIC', label_pt=16), user=dict(
        columns=['A', 'B'], rows=[dict(label='Row %d' % i, cells=['full', 'half']) for i in range(40)]))),
]


class _J:
    def __init__(self, ch):
        self.chart, self.page = ch, dict(slide=None)


def errors():
    bad = 0
    for name, ch in ERRORS:
        try:
            D.user_record(_J(ch))
            print('NO ERROR (bad):', name); bad += 1
        except ValueError as ex:
            print('ok  %-26s ValueError: %s' % (name, ex))
    for name, ch in ERRORS_BUILD:
        prs = C.new_deck()
        sl = C.add_slide(prs, 'slideLayout11.xml')
        ch = dict(ch); ch.setdefault('placement_emu', list(C.CHART_BOX))
        try:
            B.build(prs, C.Job(slide=sl, box_emu=C.chart_box(ch), chart=ch, page=dict(slide=None)))
            print('NO ERROR (bad):', name); bad += 1
        except ValueError as ex:
            print('ok  %-26s ValueError: %s' % (name, ex))
    for v, dec, want in [(57.5, 0, '58'), (-12.5, 0, '-13'), (2.5, 0, '3'), (0.125, 2, '0.13'), (1200, 0, '1,200'),
                         (999.5, 0, '1,000'), (-0.4, 0, '0')]:
        got = D.fmt_value(v, dict(decimals=dec))
        print('%s fmt_value(%r, %d) = %r (want %r)' % ('ok ' if got == want else 'BAD', v, dec, got, want))
        bad += got != want
    print('F13 pct 57.5%% -> %s' % D.fmt_pct(0.575))
    bad += gallery_whole_days()
    return bad


def gallery_whole_days():
    """F2 (round 2): the gallery gantt records are written as a user would type them. Every time in them is an ISO date (a whole
    day); no number may stand for a time (that was an original position rescaled into time units)."""
    bad = []

    def walk(o, path):
        if isinstance(o, dict):
            for k, v in o.items():
                if k in ('t', 't0', 't1', 'T') and isinstance(v, (int, float)):
                    bad.append('%s/%s = %r' % (path, k, v))
                elif k in ('start', 'end', 'date', 't0', 't1') and isinstance(v, str):
                    try:
                        dt.date.fromisoformat(v)
                    except ValueError:
                        bad.append('%s/%s = %r is not an ISO date' % (path, k, v))
                walk(v, path + '/' + str(k))
        elif isinstance(o, list):
            for i, v in enumerate(o):
                walk(v, path + '[%d]' % i)
    for n, rec in G.GANTT.items():
        walk(rec, 'gantt %d' % n)
    for b in bad[:10]:
        print('BAD gallery time:', b)
    print('%s gallery gantt records: %d time fields that are not whole-day dates' % ('ok ' if not bad else 'BAD', len(bad)))
    return len(bad)


def build():
    prs = C.new_deck()
    log = []
    for title, ch in SL:
        sl = C.add_slide(prs, 'slideLayout11.xml')
        C.furniture(sl, dict(title=dict(text=title, paras=[dict(runs=[dict(text=title, rPr={})], pPr={})]),
                             subtitle=dict(text='New data, not the gallery', paras=[dict(runs=[dict(text='New data, not the gallery', rPr={})], pPr={})]),
                             source=dict(text='Source: gantt_pie_harvey_newdata.py', paras=[dict(runs=[dict(text='Source: gantt_pie_harvey_newdata.py', rPr={'sz': '900'})], pPr={})])))
        ch = dict(ch)
        ch.setdefault('placement_emu', list(C.CHART_BOX))
        tw = T.fit_title(sl)
        with warnings.catch_warnings(record=True) as w:
            warnings.simplefilter('always')
            B.build(prs, C.Job(slide=sl, box_emu=C.chart_box(ch), chart=ch, page=dict(slide=None)))
        log.append((title, tw + [str(x.message) for x in w if 'unclosed file' not in str(x.message)]))
    os.makedirs(C.GEN_PROTO, exist_ok=True)
    prs.save(DECK)
    for t, w in log:
        print(t)
        for m in w:
            print('    warning:', m)
    print('built', len(SL), '->', DECK)


def render():
    from render_lock import RenderLock
    os.makedirs(OUT, exist_ok=True)
    for f in glob.glob(os.path.join(OUT, 'slide*.png')):
        os.remove(f)
    with RenderLock(owner='gantt_pie_harvey_newdata', timeout=90):
        subprocess.run(['powershell', '-NoProfile', '-ExecutionPolicy', 'Bypass', '-File',
                        os.path.join(C.W, 'scripts', 'render_pptx.ps1'), '-Pptx', DECK, '-OutDir', OUT],
                       stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, timeout=100)
    print('rendered', len(glob.glob(os.path.join(OUT, 'slide*.png'))), '->', OUT)


if __name__ == '__main__':
    a = sys.argv[1] if len(sys.argv) > 1 else 'errors'
    if a == 'errors':
        sys.exit(1 if errors() else 0)
    elif a == 'build':
        build()
    elif a == 'render':
        render()
