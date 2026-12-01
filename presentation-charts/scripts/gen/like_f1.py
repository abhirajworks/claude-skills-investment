"""Family F1: Stacked, 100% and breakout columns. Rebuilt kinds that copy the form of each liked page.

DRAW: {kind: draw(job, spec)}  EXAMPLES: {kind: sample spec}  LIKES: {like number: spec with type}.
Kinds live in like_f1_a.py, like_f1_b.py, like_f1_c.py (helpers in like_f1_base.py).
"""
import copy
import extra_kinds as K     # noqa: F401  helpers you may reuse (st, pen, fmt, hgrid, _proj, _draw_world ...)
import extra_kinds3 as K3   # noqa: F401
import common as C          # noqa: F401
import like_f1_a as FA
import like_f1_a2 as FA2
import like_f1_b as FB
import like_f1_c as FC

S = 'Source: sample data to show the form'

DRAW = {
    'profile_columns': FA.draw_profile_columns,
    'shift_split_columns': FA.draw_shift_split_columns,
    'stack_to_waterfall': FA.draw_stack_to_waterfall,
    'share_braces_columns': FA2.draw_share_braces_columns,
    'total_breakout_column': FA2.draw_total_breakout_column,
}
DRAW.update(FB.DRAW)
DRAW.update(FC.DRAW)

EXAMPLES = {
    'profile_columns': dict(
        title='Gen Y are the most loyal buyers', subtitle='Share of buyers by loyalty, %', source=S,
        ref=dict(name='All Premium Buyers', values=[64, 36]),
        categories=['Gen. Z', 'Gen. Y', 'Late Boomers', 'Gen. X', 'Elders'],
        segments=['Not loyal', 'Loyal'],
        values=[[78, 22], [59, 41], [66, 34], [82, 18], [89, 11]],
        lit=1,
        rings=dict(label='Will you spend more on one label next year?', ref=33, values=[36, 49, 31, 24, 15],
                   format={'suffix': '%'})),
    'shift_split_columns': dict(
        title='69% lean toward relaxed premium, up from 58%',
        subtitle='Share of buyers moving toward relaxed premium wear, %', source=S,
        left=dict(title='69% vs 58% a year ago lean toward relaxed premium', categories=['2022', '2023'],
                  values=[[58, 42], [69, 31]], labels=['Lean toward relaxed premium', 'No move toward relaxed premium'],
                  delta='+11pp'),
        right=dict(title='By Age Group', categories=['Gen. Z', 'Gen. Y', 'Gen. X', 'Late Boomers', 'Elders'],
                   values=[[62, 38], [68, 32], [66, 34], [81, 19], [77, 23]], lit=[3, 4],
                   bracket={'from': 3, 'to': 4, 'label': 'Ageless Buyers'})),
    'stack_to_waterfall': dict(
        heading='Last purchase route mix', title='Mixed routes gain a little this year', subtitle='Share of last purchases by route, %', source=S,
        segments=['Shop only', 'Browse web', 'Showroom', 'Web only'], years=['2020', '2023'],
        values=[[52, 33, 9, 6], [43, 38, 7, 12]],
        group={'from': 1, 'to': 2, 'label': 'Mixed route'}, year_tag='2023',
        steps=dict(names=['Shop-only', 'Browse', 'Showroom', 'Web-only'], values=[43, 37, 6, 14], total='Total'),
        letters=['a', 'b', 'c'],
        notes=['Shop-only sales fall again, most of all in big towns and with younger groups',
               'Mixed routes gain a little this year; more growth is expected as Gen Y habits spread',
               'Web-only climbs fastest, led by older groups in mature markets']),
    'share_braces_columns': dict(
        title='Booked visits grow while walk-in visits fall',
        subtitle='Clinic visits by type, number of visits', source=S,
        heading='Clinic Visits by Type', axis_title='All visits', since='since 2017',
        categories=['2017', '2018', '2019', '2020', '2021', 'Last 12 months to Mar 2023'],
        series=[dict(name='Booked - Repeat Patient', values=[3600, 4300, 5100, 5800, 6500, 7000]),
                dict(name='Booked - New Patient', values=[5000, 5200, 5000, 4800, 4600, 4400]),
                dict(name='Walk-in - Urgent Care', values=[6200, 5900, 5700, 5400, 5200, 4900]),
                dict(name='Walk-in - Routine Check', values=[3300, 3100, 2900, 2700, 2500, 2400]),
                dict(name='Walk-in - Same Day Return', values=[600, 500, 400, 500, 600, 500])],
        groups=[{'name': 'Booked', 'from': 0, 'to': 1, 'cagr': 5.8}, {'name': 'Walk-in', 'from': 2, 'to': 4, 'cagr': -5.0}],
        total_cagr=0.5),
    'total_breakout_column': dict(
        title='Five markets make 59% of spend',
        subtitle='Visitor spend by market, EUR B, 2022', source=S,
        heading='Visitor spend in the region by market (EUR B, 2022)',
        total=dict(name='Region', label='410-480'), breakout_label='410-480', breakout_name='By market',
        rest=dict(name='Rest of Region', value=41),
        parts=[dict(name='Market A', value=14), dict(name='Market B', value=13), dict(name='Market C', value=12),
               dict(name='Market D', value=11), dict(name='Market E', value=9)],
        sum_label='59%'),
}
EXAMPLES.update(FB.EXAMPLES)
EXAMPLES.update(FC.EXAMPLES)

# like number -> the kind whose sample copies that liked page
LIKE_KIND = {27: 'profile_columns', 25: 'shift_split_columns', 26: 'stack_to_waterfall', 17: 'share_braces_columns',
             44: 'total_breakout_column'}
LIKE_KIND.update(FB.LIKE_KIND)
LIKE_KIND.update(FC.LIKE_KIND)
import like_f1_base as FBASE   # noqa: E402


def _wide(fn):
    def draw(job, spec):
        return fn(FBASE.widen(job, spec), spec)
    draw.__name__ = getattr(fn, '__name__', 'draw')
    return draw


# every F1 kind takes page='wide': on a deck that is already 16:9 the chart runs to the right margin
DRAW = {k: _wide(f) for k, f in DRAW.items()}

LIKES = {n: dict(copy.deepcopy(EXAMPLES[k]), type=k) for n, k in LIKE_KIND.items()}
LIKES.update(getattr(FB, 'LIKES_EXTRA', {}))
LIKES.update(getattr(FC, 'LIKES_EXTRA', {}))
