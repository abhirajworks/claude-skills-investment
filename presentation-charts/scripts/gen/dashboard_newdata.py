"""dashboard_newdata.py - new-data check of the dashboard layer (not the gallery).

  python src/gen/dashboard_newdata.py            build every case below into one deck each (PROTO/gen/dashboard_newdata/caseN.pptx)
  python src/gen/dashboard_newdata.py --render   also render each to PNG next to the deck (PowerPoint, one render at a time)

Each case is a spec as documented in gen_status/dashboard.md ("Make a dashboard from new data"). It prints one `ok` or `ERROR`
line per case and every warning. Nothing is written under C:/Users/example-user/tester.
"""
import os, sys, warnings

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import common as C          # noqa: E402
import dashboard as D       # noqa: E402

Q = [[36, 130, 324, 190], [372, 130, 324, 190], [36, 330, 324, 190], [372, 330, 324, 190]]

CASES = [
    ('four families in four quarters', dict(
        title='Four Views of the Business', subtitle='Each chart sits in its own quarter of the slide.', source='Source: Company data',
        panels=[
            dict(family='waterfall', box_pt=Q[0], spec=dict(steps=[dict(name='2022', value=120), dict(name='Price', value=30),
                                                                    dict(name='Volume', value=-15), dict(name='2023')],
                                                          number_format=dict(prefix='$', suffix='M'), label_pt=9)),
            dict(family='column', box_pt=Q[1], spec=dict(type='column', categories=['Q1', 'Q2', 'Q3', 'Q4'],
                                                         series=[dict(name='Sales', values=[12, 15, -3, 20])],
                                                         format=dict(prefix='$', suffix='M'))),
            dict(family='stacked_column', box_pt=Q[2], spec=dict(categories=['A', 'B', 'C'], series=['X', 'Y'],
                                                                 values=dict(X=[5, 6, 7], Y=[3, 4, 2]), fmt='$#,##0M', label_pt=9)),
            dict(family='stacked_column_100', box_pt=Q[3], spec=dict(categories=['A', 'B', 'C'], series=['X', 'Y'],
                                                                     values=dict(X=[60, 55, 70], Y=[40, 45, 30]), fmt='0%', label_pt=9))])),
    ('two waterfalls on one scale', dict(
        title='Two Regions, One Scale', subtitle='The same value is the same height in both charts.', source='Source: Company data',
        shared=dict(value_scale=[[0, 1]]),
        panels=[
            dict(family='waterfall', box_pt=[36, 150, 324, 330],
                 spec=dict(steps=[dict(name='2022', value=120), dict(name='Price', value=30), dict(name='Volume', value=-15), dict(name='2023')],
                           number_format=dict(prefix='$', suffix='M'))),
            dict(family='waterfall', box_pt=[372, 150, 324, 330],
                 spec=dict(steps=[dict(name='2022', value=40), dict(name='Price', value=10), dict(name='Volume', value=-5), dict(name='2023')],
                           number_format=dict(prefix='$', suffix='M')))])),
    ('bar_horizontal, bar_horizontal_stacked_100, stacked_column', dict(
        title='Regional Performance', subtitle='Revenue, mix and a stack side by side.', source='Source: Company data',
        panels=[
            dict(family='bar_horizontal', box_pt=Q[0], spec=dict(type='bar_horizontal', rows=[['North America', [120.5]], ['Europe', [85]],
                                                                                           ['Asia', [60]], ['Other', [18]]],
                                                                 series=['Revenue'], colors=['43C2D1'],
                                                                 fmt=dict(prefix='$', suffix='M', decimals=0))),
            dict(family='bar_horizontal_stacked_100', box_pt=Q[1], spec=dict(rows=[['2022', [50, 30, 20]], ['2023', [45, 35, 20]],
                                                                                   ['2024', [40, 35, 25]]], series=['Core', 'Services', 'New'])),
            dict(family='stacked_column', box_pt=Q[2], spec=dict(categories=['A', 'B', 'C'], series=['X', 'Y'],
                                                                 values=dict(X=[5, 6, 7], Y=[3, 4, 2]), fmt='$#,##0M'))])),
    ('pie, gantt, harvey table, donut as chart records', dict(
        title='Portfolio Overview', subtitle='Mix, schedule and vendor scores on one slide.', source='Source: example data',
        panels=[
            dict(box_pt=Q[0], chart=dict(chart_type='pie', style=dict(font='ARIAL', label_pt=10), user=dict(
                variant='pie', label_content=['name', 'pct'],
                slices=[dict(name='AWS', value=31, color='3B4254'), dict(name='Azure', value=24, color='43C2D1'),
                        dict(name='Google', value=11, color='A9CF41'), dict(name='Other', value=34, color='FF9C52')]))),
            dict(box_pt=Q[1], chart=dict(chart_type='gantt', style=dict(font='ARIAL', label_pt=10), user=dict(
                time=dict(start='2025-01-06', end='2025-04-07', tiers=['month', 'week']), columns=1,
                rows=[dict(label='Design', bars=[dict(start='2025-01-06', end='2025-02-03', color='3AA6B3')]),
                      dict(label='Build', bars=[dict(start='2025-02-03', end='2025-03-24', color='FF9C52', label='7 weeks')]),
                      dict(label='Launch', milestones=[dict(date='2025-04-01', color='EA4D34', label='4/1')])]))),
            dict(box_pt=Q[2], chart=dict(chart_type='harvey_ball_table', style=dict(font='ARIAL', label_pt=10), user=dict(
                columns=['Price', 'Quality', 'Support'],
                rows=[dict(label='Vendor A', cells=['full', 'half', 'quarter']),
                      dict(label='Vendor B', bullet=True, cells=['quarter', 'three_quarter', 'check'])]))),
            dict(box_pt=Q[3], chart=dict(chart_type='pie', style=dict(font='ARIAL', label_pt=10), user=dict(
                variant='donut', total=['Total', '100'], label_content=['name', 'value'],
                slices=[dict(name='A', value=50), dict(name='B', value=30), dict(name='C', value=20)])))])),
    # ---- the stress cases of round 2's critic, kept as a regression set
    ('stress: stacked_column, 6 long names, 6 series, a negative, an all-zero category', dict(
        title='Revenue by Region and Product', subtitle='Six regions, six product lines, one negative and one empty category.',
        source='Source: Company data',
        panels=[dict(family='stacked_column', box_pt=[36, 130, 648, 380], spec=dict(
            categories=['North America', 'Europe & Middle East', 'Asia Pacific region', 'Latin America', 'Africa', 'Antarctica'],
            series=['Software', 'Services', 'Hardware', 'Licences', 'Support', 'Other'],
            values=dict(Software=[40, 30, 25, 10, 5, 0], Services=[20, 22, 18, 8, 4, 0], Hardware=[10, 12, 9, 5, 2, 0],
                        Licences=[8, 9, 7, 3, 1, 0], Support=[6, 5, 4, 2, 1, 0], Other=[-8, 2, 1, 1, 1, 0]),
            fmt='$#,##0M', label_pt=10))])),
    ('stress: three columns on one scale, 100 x spread (200 / 20 / 3)', dict(
        title='Three Business Units', subtitle='One scale for all three, so heights compare.', source='Source: Company data',
        shared=dict(value_scale=[[0, 1, 2]]),
        panels=[dict(family='column', box_pt=[36, 140, 216, 360], spec=dict(type='column', categories=['2023', '2024'],
                                                                             series=[dict(name='Large', values=[180, 200])], format=dict(prefix='$', suffix='M'))),
                dict(family='column', box_pt=[252, 140, 216, 360], spec=dict(type='column', categories=['2023', '2024'],
                                                                              series=[dict(name='Mid', values=[18, 20])], format=dict(prefix='$', suffix='M'))),
                dict(family='column', box_pt=[468, 140, 216, 360], spec=dict(type='column', categories=['2023', '2024'],
                                                                              series=[dict(name='Small', values=[2.5, 3])], format=dict(prefix='$', suffix='M')))])),
    ('stress: waterfall, 8 steps, long names, a -130 step; a long slide title', dict(
        title='Operating Profit Bridge From the Prior Year to the Current Year, With Every Driver Shown Separately',
        subtitle='The restructuring charge is the single largest movement.', source='Source: Company data',
        panels=[dict(family='waterfall', box_pt=[36, 150, 648, 360], spec=dict(
            steps=[dict(name='FY23 operating profit', value=420), dict(name='Price increases', value=85), dict(name='Volume growth', value=60),
                   dict(name='Input cost inflation', value=-95), dict(name='Restructuring and one-offs', value=-130),
                   dict(name='Foreign exchange', value=-22), dict(name='Other', value=0), dict(name='FY24 operating profit')],
            number_format=dict(prefix='$', suffix='M'), label_pt=10))])),
]


def main(argv):
    out_dir = os.path.join(C.GEN_PROTO, 'dashboard_newdata')
    os.makedirs(out_dir, exist_ok=True)
    bad = 0
    for k, (name, spec) in enumerate(CASES, 1):
        out = os.path.join(out_dir, 'case%d.pptx' % k)
        with warnings.catch_warnings(record=True) as w:
            warnings.simplefilter('always')
            try:
                deck, pngs = D.make(spec, out, '--render' in argv)
                print('ok    case %d: %s -> %s %s' % (k, name, deck, pngs[0] if pngs else ''))
            except Exception as ex:                       # noqa: BLE001 - report every case
                bad += 1
                print('ERROR case %d: %s: %s: %s' % (k, name, type(ex).__name__, ex))
        for x in w:
            if 'unclosed file' not in str(x.message):
                print('    warning:', str(x.message)[:200])
    return 1 if bad else 0


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
