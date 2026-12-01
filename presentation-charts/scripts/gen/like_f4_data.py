"""Sample data for family F4 (made-up words and numbers that only show the form). LIKES: like number -> spec.
VARIANTS: one extra spec per kind with other counts, used as the kind's EXAMPLES entry.
Round 2: every sample is new (new topic, new names, new order, new highlight pattern); nothing is taken from the
liked pages except the count of rows, columns and items."""
import copy

S = 'Source: sample data to show the form'


def _rng(seed):
    st = [seed]

    def r():
        st[0] = (st[0] * 1103515245 + 12345) % 2147483648
        return st[0] / 2147483648.0
    return r


# ------------------------------------------------------------------------------------------------- like 5
_c5 = {'Room comfort': '1B2E9E', 'Price match': '4F72F2', 'Quiet floors': 'A592E8', 'Loyalty points': '8C9EF0',
       'Local food': 'F47C6A', 'Fast booking': '58C7C9', 'Free upgrades': 'D3D9F5',
       'Late checkout and early check-in': 'A9B5F5', 'City views': '1B2E9E', 'Airport ride': '1B2E9E',
       'Spa access': '9C9C9C', 'Eco pledge': '9CCF6B', 'Pet friendly': '4F72F2', 'Gym hours': 'DDE4F4',
       'Kids club': '1B2E9E', 'Flexible refunds and changes': 'C9D1F7'}
L5 = dict(
    title='Fast booking climbs to the top', subtitle='Rank of reasons to pick a hotel, by age band', source=S,
    panel_title='Main reasons to pick a hotel in each age band',
    periods=['Age 55+', 'Age 40-54', 'Age 30-39', 'Age 18-29'],
    ranks=[['Room comfort', 'Price match', 'Quiet floors', 'Loyalty points', 'Local food', 'Fast booking',
            'Free upgrades', 'Late checkout and early check-in', 'City views', 'Airport ride'],
           ['Price match', 'Room comfort', 'Loyalty points', 'Fast booking', 'Quiet floors', 'Local food',
            'Spa access', 'Free upgrades', 'Eco pledge', 'Airport ride'],
           ['Price match', 'Fast booking', 'Loyalty points', 'Room comfort', 'Eco pledge',
            'Flexible refunds and changes', 'Local food', 'Pet friendly', 'Spa access', 'Gym hours'],
           ['Fast booking', 'Eco pledge', 'Price match', 'Pet friendly', 'Loyalty points',
            'Flexible refunds and changes', 'Room comfort', 'Kids club', 'Spa access', 'Gym hours']],
    colors=_c5,
    notes_title='What the ranks show',
    notes=[[('Older guests ask more of a stay:', False, '2D55E6'),
            ('they gave higher scores to nearly every reason than guests under thirty.', False, '111111')],
           [('Price comes first in the middle bands:', False, '2D55E6'),
            ('guests aged 30 to 54 put a matched price above room comfort.', False, '111111')],
           [('Speed now wins the young:', False, '2D55E6'),
            ('for guests under thirty, a quick booking on the phone counts more than any perk in the room.', False,
             '111111')],
           [('Green choices are rising:', False, '2D55E6'),
            ('an eco pledge enters the top five for both younger bands and is absent for the oldest.', False,
             '111111')],
           [('Perks lose pull:', False, '2D55E6'),
            ('free upgrades and city views fall out of the list after the oldest band.', False, '111111')]],
    type='bump_chart')

# ------------------------------------------------------------------------------------------------- like 6
L6 = dict(
    title='Smart watch reach is highest among users aged 30+', subtitle='Reach by device type', source=S,
    panel_title='Device reach by user group',
    cols=['Average', 'Light users aged 18-29', 'Regular users aged 18-29', 'Aged 18-29', 'Aged 30+'],
    groups=[dict(name='Group 1: light and regular users aged 18-29', **{'from': 1, 'to': 2}),
            dict(name='Group 2: high-use buyers', **{'from': 3, 'to': 4})],
    rows=[dict(name='Phones', icon='battery', values=[58, 41, 63, 77, 70], up=[2, 3]),
          dict(name='Smart watches', icon='clock', values=[39, 44, 36, 52, 61], up=[1, 4]),
          dict(name='Tablets', icon='grid', values=[51, 33, 55, 49, 66], up=[2]),
          dict(name='Headsets', icon='smile', values=[42, 29, 51, 68, 47], up=[3]),
          dict(name='Home speakers', icon='star', values=[36, 38, 44, 57, 73], up=[4])],
    top_k=3,
    callout=dict(row=2, cols=[0, 1], text='Urban (22%) vs. rural (35%)'),
    legend=dict(shade='Top 3 devices by reach', up='Reach gain above 5%'),
    notes=[['Phones are the first device bought by every group.',
            'Regular users aged 18-29 replace theirs more often than any other group.'],
           ['Watch reach is highest among users aged 30 and over, who buy them for health tracking.'],
           ['Rural light users reach tablets more than urban ones do.',
            'Tablet reach is highest among older buyers, where a shared family device is common'],
           ['Headsets peak with high-use buyers aged 18-29, who use them for games and calls.'],
           ['Home speakers grow with age and with home ownership, and lead the add-ons for high-use buyers.']],
    type='trend_line_table')

# ------------------------------------------------------------------------------------------------- like 12
L12 = dict(
    title='Every hurdle has at least one tool', subtitle='Hurdles and the tools set up to clear them', source=S,
    band='Hurdles to clear', row_header='Tools and bodies',
    cols=['Clear goals and enough budget', 'Data sharing and trust', 'Decision rights', 'Progress tracking tools',
          'Skill gaps in key teams', 'Support from the board'],
    rows=['Steering group', 'Project office', 'Weekly dashboards', 'Quarterly review cycle', 'Issue escalation path',
          'Joint field and office working team'],
    checks=[[0, 1, 1, 0, 0, 1], [1, 1, 0, 1, 1, 1], [1, 0, 0, 1, 0, 0], [0, 0, 1, 1, 1, 0], [0, 1, 1, 0, 1, 0],
            [1, 0, 0, 0, 1, 1]],
    footer='Lasting backing from the top matters',
    type='check_table')

# ------------------------------------------------------------------------------------------------- like 13
_r = _rng(731)
_cols13 = ['Front Desk or Guest Care', 'Rented Units', 'Harbor Site - Admin', 'Harbor Site - Field',
           'Ridge Site - Admin', 'Ridge Site - Field', 'Lake Site - Admin', 'Lake Site - Field', 'Mill Site - Admin',
           'Mill Site - Field', 'Data Team', 'Main Office', 'Night Shift Crew', 'All Sites']


def _v(base, spread=0.6):
    return round(base + (_r() - 0.5) * spread, 1)


_groups13 = []
for _name, _b in (('Goals and direction', 3.62), ('Teamwork and trust', 3.52),
                  ('Feedback and reward', 3.82), ('Manager support and coaching', 3.58)):
    ov = [_v(_b) for _ in _cols13]
    _groups13.append(dict(name=_name, overall=ov, parts=[[_v(o, 0.5), _v(o, 0.5)] for o in ov]))
_rep13 = [str(int(40 + _r() * 420)) for _ in _cols13[:-1]]
_pct13 = ['%d%%' % int(15 + _r() * 50) for _ in _cols13]
_fin13 = [_v(3.66) for _ in _cols13]
_w13 = [int(v) for v in _rep13]


def _wavg(vs):
    return round(sum(v * w for v, w in zip(vs, _w13)) / sum(_w13), 1)


for _g in _groups13:      # the All Sites column is the reply-weighted mean of the sites
    _g['overall'][-1] = _wavg(_g['overall'][:-1])
    _g['parts'][-1] = [_wavg([p[k] for p in _g['parts'][:-1]]) for k in range(2)]
L13 = dict(
    title='Feedback and reward score highest across sites', subtitle='Theme and topic scores by site for one region', source=S,
    cols=_cols13,
    info_rows=[dict(name='No. replies', values=_rep13 + ['{:,}'.format(sum(int(v) for v in _rep13))]),
               dict(name='% replies', values=_pct13)],
    groups=_groups13,
    final=dict(name='Total score', values=_fin13[:-1] + [_wavg(_fin13[:-1])]),
    breaks=[3.45, 3.75, 3.95],
    banner='Site heads will sit with each team to find the causes and agree next steps',
    key=dict(o='T', d='A', m='B', text='T = total; A = topic one; B = topic two'),
    legend=['Lowest band', 'Low-mid band', 'High-mid band', 'Highest band'],
    legend_note='Bands set across all regions',
    type='quartile_heat_table')

# ------------------------------------------------------------------------------------------------- like 23
_g23 = {'Corvex': 'West', 'Arvel': 'East', 'Dalmar': 'East', 'Bastion': 'West', 'Enzo Labs': 'North',
        'Fennick': 'East', 'Grayline': 'West', 'Hollis': 'North', 'Isomark': 'North', 'Jettison': 'East',
        'Kavari': 'South', 'Lorne': 'West', 'Norvale': 'South', 'Ostra': 'West', 'Marsh Devices': 'Central',
        'Pykon': 'West', 'Sennet Systems': 'West', 'Quillon': 'West', 'Rastor': 'South', 'Tavon': 'South'}
L23 = dict(
    title='Kavari moves to the top by 2022', subtitle='Top 10 firms by sales', source=S,
    panel_title='Top 10 sample firms by sales',
    periods=['1992', '2002', '2012', '2022'], future='2032', future_note='Order still open',
    table=[['Corvex', 'Corvex', 'Bastion', 'Kavari'],
           ['Arvel', 'Bastion', 'Kavari', 'Bastion'],
           ['Dalmar', 'Arvel', 'Corvex', 'Norvale'],
           ['Bastion', 'Kavari', 'Norvale', 'Corvex'],
           ['Enzo Labs', 'Dalmar', 'Arvel', 'Pykon'],
           ['Fennick', 'Grayline', 'Ostra', 'Sennet Systems'],
           ['Grayline', 'Enzo Labs', 'Grayline', 'Ostra'],
           ['Hollis', 'Lorne', 'Marsh Devices', 'Quillon'],
           ['Isomark', 'Fennick', 'Lorne', 'Marsh Devices'],
           ['Jettison', 'Hollis', 'Rastor', 'Tavon']],
    groups=_g23,
    group_colors={'West': '1B3F5A', 'South': 'C9DFEE', 'East': 'EEF3A8', 'Central': 'A8EBCF', 'North': 'CDCBFA'},
    legend_order=['West', 'East', 'North', 'South', 'Central'],
    new_label='Joined the top 10', dropped_label='Fell out'+chr(10)+'of the top 10:',
    type='rank_table')

LIKES = {5: L5, 6: L6, 12: L12, 13: L13, 23: L23}

# ------------------------------------------------------------------------------------------------- variants
VARIANTS = {}
_v5 = copy.deepcopy(L5)
_v5['periods'] = _v5['periods'][:3]
_v5['ranks'] = [r[:8] for r in _v5['ranks'][:3]]
_v5['notes'] = _v5['notes'][:3]
VARIANTS['bump_chart'] = _v5
_v6 = copy.deepcopy(L6)
_v6['rows'] = _v6['rows'][:4]
_v6['notes'] = _v6['notes'][:4]
VARIANTS['trend_line_table'] = _v6
_v12 = copy.deepcopy(L12)
_v12['cols'] = _v12['cols'][:4]
_v12['checks'] = [r[:4] for r in _v12['checks']]
VARIANTS['check_table'] = _v12
_v13 = copy.deepcopy(L13)
_v13['cols'] = _v13['cols'][:9]
for _g in _v13['groups']:
    _g['overall'] = _g['overall'][:9]; _g['parts'] = _g['parts'][:9]
_v13['groups'] = _v13['groups'][:3]
_v13['info_rows'] = [dict(name=r['name'], values=r['values'][:9]) for r in _v13['info_rows']]
_v13['final']['values'] = _v13['final']['values'][:9]
VARIANTS['quartile_heat_table'] = _v13
_v23 = copy.deepcopy(L23)
_v23['periods'] = _v23['periods'][:3]
_v23['table'] = [r[:3] for r in _v23['table'][:8]]
VARIANTS['rank_table'] = _v23
