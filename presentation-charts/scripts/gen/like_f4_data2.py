"""Sample data for family F4, likes 24 to 70 (made-up words and numbers that only show the form).
Round 2: new topics, names, numbers and highlight patterns; only the counts follow the liked pages."""
import copy

from like_f4_data import S, _rng

# ------------------------------------------------------------------------------------------------- like 24
L24 = dict(
    title='Top bands hold a third of spend', subtitle='Households and spend by wealth band', source=S,
    pyramid=[dict(label='40 k$', color='0B6B23', color2='3CCB52'), dict(label='18 k$', color='2BD14B'),
             dict(label='9 k$', color='6BF89A'), dict(label='4 k$', color='2EC2D8'), dict(label='1.5 k$', color='555555'),
             dict(color='9E9E9E', dotted=True)],
    header=dict(first='BAND', groups=[['2019', 0, 1], ['2026', 2, 3]], cols=['# (M)', 'Bn($)', '# (M)', 'Bn($)']),
    bands=[dict(colors=['23527C', '0A8F1E'],
                rows=[dict(name='Ultra wealth', cells=['0.3', '21', '0.5', '36']),
                      dict(name='Very high', cells=['1.1', '31', '1.7', '52']),
                      dict(name='High', cells=['3.8', '86', '5.1', '141']),
                      dict(name='Upper middle', cells=['8.6', '117', '11.4', '176']),
                      dict(name='Total high wealth', cells=['14', '255', '19', '405'], sep_above=True)]),
           dict(colors=['21608E', '2E8AA8'], rows=[dict(name='Rising middle', cells=['17', '48', '24', '81'])]),
           dict(colors=['2B5D88', '6EA9DC'], rows=[dict(name='Broad middle', cells=['290', '455', '352', '640'])])],
    badges=[dict(band=0, row=4, col=1), dict(band=0, row=4, col=3)],
    brackets=[dict(band=0, from_col=1, to_col=3),
              dict(band=2, from_col=1, to_col=3, start_band=1),
              dict(band='total', from_col=1, to_col=3)],
    total=dict(name='All households in scope', cells=[None, 'sum', None, 'sum'], auto=True),
    type='pyramid_table')

# ------------------------------------------------------------------------------------------------- like 42
L42 = dict(
    title='Face-to-face help tops branch visits', subtitle='Top 3 reasons to use a bank branch', source=S,
    panel_title='Top 3 reasons for visiting a branch',
    categories=[dict(name='Service', color='1F73E8'), dict(name='Product', color='18262E'),
                dict(name='Other', color='C8D3EE'), dict(name='Cost', color='02708F')],
    rows=['ALL-6', 'KA', 'LB', 'MC', 'ND', 'PE', 'QF'],
    cells=[['Face-to-face help', 'Feels safer', 'Home visits'],
           ['Feels safer', 'Fast answers', 'Face-to-face help'],
           ['Face-to-face help', 'Home visits', 'Feels safer'],
           ['Feels safer', 'Face-to-face help', 'Fast answers'],
           ['Better loan terms', 'Feels safer', 'Face-to-face help'],
           ['Face-to-face help', 'Feels safer', 'Better loan terms'],
           ['Fast answers', 'Face-to-face help', 'Home visits']],
    reasons={'Face-to-face help': dict(cat='Service', icon='hand'), 'Feels safer': dict(cat='Other', icon='smile'),
             'Fast answers': dict(cat='Cost', icon='clock'), 'Home visits': dict(cat='Cost', icon='truck'),
             'Better loan terms': dict(cat='Product', icon='star')},
    picture_panel={'from': 0.52, 'color': 'E3E3E3'},
    type='icon_matrix')

# ------------------------------------------------------------------------------------------------- like 46
_r = _rng(4613)
_rows46 = ['Invoice and payment desk', 'Payroll', 'Order entry', 'Stock control', 'Claims handling',
           'Shipping and returns', 'Customer helpdesk', 'Quality checks', 'Field service', 'Purchasing',
           'Credit control', 'Events and travel', 'Facilities', 'Internal audit', 'People and hiring',
           'Brand and media', 'Legal', 'Product design', 'Strategy office']
_base46 = [12, 22, 30, 44, 64, 70, 86]
_vals46, _siz46 = [], []
for _i in range(19):
    _vals46.append([max(1, min(99, int(b - _i * 1.1 + (_r() - 0.5) * 18))) for b in _base46])
    _siz46.append([round(w * (1.2 + _r() * 2.6), 1) for w in (0.55, 1.25, 0.95, 1.15, 1.45, 1.4, 1.5)])
for (_i, _j), _v in {(2, 6): 16, (5, 3): 14, (10, 5): 13, (3, 2): 11, (17, 1): 14, (18, 0): 9, (15, 1): 10,
                     (12, 3): 12, (7, 4): 9}.items():
    _siz46[_i][_j] = _v
L46 = dict(
    title='Invoice and payment desk tops automation share', subtitle='Share of hours by task type and function',
    source=S,
    row_header='Functions by task type',
    cols=['Plan', 'Advise', 'Liaise', 'Varied manual', 'Collect data', 'Process data', 'Repeat manual'],
    rows=_rows46, values=_vals46, sizes=_siz46,
    groups=[['Top group', 0, 5], ['Middle group', 6, 12], ['Bottom group', 13, 18]],
    bar=dict(name='Share that can be automated', unit='%', values=[69, 65, 61, 58, 55, 52, 48, 45, 43, 40, 39, 37,
                                                                   34, 32, 30, 28, 26, 25, 21]),
    color_legend=dict(title='Share a machine can do (%)', labels=['0', '50', '100']),
    size_legend='Bubble size is the % of hours spent in sample roles',
    type='bubble_grid')

# ------------------------------------------------------------------------------------------------- like 48
_r = _rng(4821)
_codes = [a + b for a in 'JQVWXZ' for b in 'abdefgijklmnpqrtuvwxyz' if a + b not in ('Xe', 'Zn', 'Zr')]
# rows of the grid: (row, [columns]); a placeholder cell in rows 5 and 6 stands for a whole lower row
_layout48 = [(0, [0, 17]), (1, [0, 1] + list(range(12, 18))), (2, [0, 1] + list(range(12, 18))),
             (3, list(range(18))), (4, list(range(18))), (5, [0, 1] + list(range(3, 18))), (6, [0, 1])]
_lower48 = {5: (7, list(range(2, 17))), 6: (8, list(range(2, 10)))}      # placeholder row -> (lower row, columns)
_tiles48, _ph48 = [], []
_num = 0


def _cls48(r, c):
    u = _r()
    if (c == 17 and 1 <= r <= 6) or (r >= 7 and u < 0.7):
        return 'none'
    for lim, name in ((0.25, 'none'), (0.55, 'low'), (0.78, 'mid'), (0.85, 'high'), (0.93, 'midlow')):
        if u < lim:
            return name
    return 'midhigh'


for _row, _cs in _layout48:
    for _c in _cs:
        if _row in _lower48 and _c == 3:
            # the placeholder at column 2 takes the next run of numbers; that run is drawn in the lower row
            lr, lcs = _lower48[_row]
            _ph48.append(dict(r=_row, c=2, num='%d-%d' % (_num + 1, _num + len(lcs) + (15 - len(lcs))),
                              text='Group F%d' % (1 if _row == 5 else 2), first=_num + 1))
            _num += 15
        _num += 1
        _tiles48.append(dict(r=_row, c=_c, code=_codes[_num % len(_codes)], num=_num, cls=_cls48(_row, _c)))
    if _row in _lower48 and _cs[-1] < 3:
        lr, lcs = _lower48[_row]
        _ph48.append(dict(r=_row, c=2, num='%d-%d' % (_num + 1, _num + 15), text='Group F%d' % (1 if _row == 5 else 2),
                          first=_num + 1))
        _num += 15
for _p in _ph48:
    lr, lcs = _lower48[_p['r']]
    for _k, _c in enumerate(lcs):
        n_ = _p['first'] + _k
        _tiles48.append(dict(r=lr, c=_c, code=_codes[n_ % len(_codes)], num=n_, cls=_cls48(lr, _c)))
    del _p['first']
for _t in _tiles48:
    if (_t['r'], _t['c']) == (2, 1):
        _t['cls'] = 'midhigh'
    if (_t['r'], _t['c']) in ((4, 4), (4, 5), (4, 6)):
        _t['cls'] = 'high'
L48 = dict(
    title='Qx, Qy and Qz are high risk', subtitle='Supply risk by material', source=S,
    tiles=_tiles48,
    legend=[['high', 'High risk'], ['mid', 'Medium risk'], ['low', 'Low risk'], ['none', 'Not rated']],
    classes={'none': 'FFFFFF', 'low': 'A9D18E', 'mid': 'F4A300', 'high': 'FF0000', 'midlow': ['F4A300', 'A9D18E'],
             'midhigh': ['FF0000', 'F4A300']},   # brightness rises from high to low risk, so a brand's shades keep the order
    placeholders=_ph48,
    row_labels={7: 'Group F1 :', 8: 'Group F2 :'},
    highlight=[[[2, 1]], [[4, 4], [4, 5], [4, 6]]],
    gap_before_row=7,
    type='element_tile_grid')


# ------------------------------------------------------------------------------------------------- like 55
def _f(*c, **kw):
    return dict(colors=list(c), **kw)


def _e(year, glyph, vs):
    return dict(year=year, glyph=glyph, vs=vs)


L55 = dict(
    title='Electric fleets beat old ones on cost', subtitle='Year new electric fleets cost less than old ones',
    source=S,
    header=dict(country='Market', bar='Share of diesel and gas trucks in fleet 2022,', bar_unit='%',
                timeline_bold='Break-even years',
                timeline_rest='show when new electric vans or trucks first cost less to run than the old fleet'),
    legend=dict(bars=[dict(name='Diesel', color='0B1E33'), dict(name='Gas', color='1CA4E9')],
                glyphs=[dict(name='Battery van', glyph='battery'), dict(name='Battery truck', glyph='truck'),
                        dict(name='Hydrogen truck', glyph='star')]),
    years=[2022, 2042], ticks=[2022, 2027, 2032, 2037, 2042], tick_labels=['2022', '27', '32', '37', '2042'],
    band=[2022, 2032],
    rows=[dict(name='Arland', flag=_f('0033A0', 'FFFFFF', '0033A0'), bars=[61, 8],
               events=[_e(2023, 'battery', 2), _e(2026, 'truck', 0), _e(2028.5, 'truck', 1), _e(2036, 'star', 0),
                       _e(2038, 'star', 1)]),
          dict(name='Bresca', flag=_f('008C45', 'F4F5F0', 'CD212A', dir='v'), bars=[12, 41],
               events=[_e(2022.5, 'battery', 1), _e(2025, 'battery', 0), _e(2030, 'truck', 2), _e(2040, 'star', 2)]),
          dict(name='Cordova (East)', flag=_f('FFC72C', 'DA291C', 'FFC72C'), bars=[74, 3],
               events=[_e(2025, 'battery', 0), _e(2031, 'truck', 0), _e(2034, 'star', 0)]),
          dict(name='Cordova (West)', flag=_f('DA291C', 'FFFFFF', 'DA291C'), bars=[52, 6],
               events=[_e(2024, 'battery', 0), _e(2027.5, 'truck', 0), _e(2033, 'star', 0)]),
          dict(name='Delvia', flag=_f('5B2C6F', 'FFFFFF', '5B2C6F'), bars=[33, 19],
               events=[_e(2023, 'battery', 2), _e(2029, 'truck', 1), _e(2031.5, 'truck', 0)]),
          dict(name='Esmar', flag=_f('1E5631', 'FFFFFF', '1E5631', dir='v'), bars=[4, 70],
               events=[_e(2023.5, 'battery', 1), _e(2041.5, 'star', 1)]),
          dict(name='Falkre', flag=_f('F28C28', '1E3A8A', 'F28C28'), bars=[81, 2],
               events=[_e(2024, 'battery', 0), _e(2028, 'truck', 2), _e(2035, 'star', 0)]),
          dict(name='Gisborne', flag=_f('0B6E4F', 'FFD100', '0B6E4F', dir='v'), bars=[6, 28],
               events=[_e(2022, 'battery', 2), _e(2024.5, 'truck', 1), _e(2026, 'truck', 0), _e(2030, 'star', 1)]),
          dict(name='Hadley (North)', flag=_f('8B1E3F', 'FFFFFF', '8B1E3F', 'FFFFFF', '1C2E5C'), bars=[5, 44],
               events=[_e(2022, 'battery', 0), _e(2025, 'battery', 1), _e(2033, 'truck', 2), _e(2037, 'star', 1)]),
          dict(name='Hadley (South)', flag=_f('1C2E5C', 'FFFFFF', '8B1E3F', 'FFFFFF', '8B1E3F'), bars=[21, 16],
               events=[_e(2027, 'battery', 2), _e(2029, 'truck', 0)])],
    bar_ticks=[0, 50, 100],
    panel={'from': 0.72, 'blocks': [
        dict(text='Running a new electric fleet costs less than keeping the old diesel and gas fleet', size=12,
             gap=8),
        dict(text='by early 2030s', size=23, bold=True, gap=6),
        dict(text='in most markets', size=12, gap=16),
        dict(text='Vans', size=25, bold=True, gap=7, face='Georgia'),
        dict(text='break even first in every market, as their small battery packs cost the least', size=12,
             gap=0)]},
    type='dot_timeline')

# ------------------------------------------------------------------------------------------------- like 63
L63 = dict(
    title='How far clean power reaches', subtitle='Share of the region touched by clean power', source=S,
    heading='Share of the sample region touched by clean power',
    circles=[dict(value=96), dict(value=15, label='15%', caption='Clean power share of all energy used, after losses'),
             dict(value=7, label='7%', caption='Clean power firms as a share of output in official data')],
    bars_heading=['Up to 96%', 'Cases'],
    bars=[dict(name='Homes with roof panels', value=8, hl=True),
          dict(name='Spend on clean power as a share of all energy spend', value=19, hl=True),
          dict(name='Firms that buy green power contracts', value=26),
          dict(name='Buses that run on batteries', value=33),
          dict(name='Homes with a heat pump or a smart heater fitted', value=45),
          dict(name='New cars sold that plug in', value=53),
          dict(name='Towns with a clean power target', value=61),
          dict(name='Offices with smart meters', value=68),
          dict(name='Street lights on low-energy lamps', value=77),
          dict(name='New homes built to the low-energy code', value=83),
          dict(name='Schools with energy reports each term', value=92),
          dict(name='People within easy reach of a fast charger', value=96)],
    type='nested_circles')

# ------------------------------------------------------------------------------------------------- like 64
_r = _rng(6427)
_rows64 = ['Radiology', 'Labs', 'Pharmacy', 'Billing office', 'Cardiology', 'Oncology', 'Imaging support', 'Surgery',
           'Outpatients', 'Records', 'Day care', 'Physio', 'Transport', 'Teaching', 'Kitchens', 'Maternity',
           'Home care', 'Estates', 'Clinics', 'Emergency', 'Mental health', 'Long-stay wards']
_vals64 = [[max(0.0, min(0.99, 0.97 - _i * 0.043 + (_r() - 0.5) * 0.6)) for _ in range(11)] for _i in range(22)]
L64 = dict(
    title='Departments vary in data use', subtitle='Data use index by department', source=S,
    index_title='Sample Ward Data Index', index_note='2023 or latest sample data',
    row_header='Department',
    cols=['Overall data score', 'System spend', 'Device stock', 'Bookings', 'Patient contact', 'Care steps',
          'Billing', 'Spend per nurse', 'Device growth', 'Digital shift share', 'Remote care'],
    col_groups=[dict(name='Systems', **{'from': 1, 'to': 2}), dict(name='Process', **{'from': 3, 'to': 6}),
                dict(name='People', **{'from': 7, 'to': 10})],
    rows=_rows64, values=_vals64,
    dots=[10, 13, 15, 16, 19],
    zones=[dict(rows=[0, 2], cols=[1, 10], n=1, at=[1, 4]), dict(rows=[5, 10], cols=[1, 1], n=2, at=[6, 1]),
           dict(rows=[13, 20], cols=[3, 4], n=3, at=[15, 3]), dict(rows=[3, 8], cols=[5, 5], n=4, at=[4, 5]),
           dict(rows=[8, 15], cols=[8, 10], n=5, at=[11, 9]), dict(rows=[18, 21], cols=[1, 10], n=6, at=[20, 7])],
    notes=[dict(n=1, text='Departments where almost every step is already logged online'),
           dict(n=2, text='Device-heavy teams that still run most kit offline'),
           dict(n=3, text='Busy front-line teams where bookings and contact lag'),
           dict(n=4, text='Records could move between teams with little new spend'),
           dict(n=5, text='Training, not tools, holds back the staff-heavy teams'),
           dict(n=6, text='Small, scattered units with low volume and paper habits')],
    legend=dict(low='Low data use', high='High data use', dot='Leading teams inside slow departments'),
    type='heat_grid')

# ------------------------------------------------------------------------------------------------- like 69
L69 = dict(
    title='Hurdles vary little by group', subtitle='Hurdles to each water saving step', source=S,
    row_header='Grouped steps',
    bar=dict(title='Impact by 2035', unit='GL saved', format=dict(decimals=1)),
    cols=['Owner and user split', 'Set-up costs', 'Little awareness', 'Not a priority', 'Risk and doubt',
          'Slow payback', 'Credit limits', 'Parts shortage', 'Install and upkeep'],
    col_groups=[dict(name='Interest', **{'from': 0, 'to': 5}), dict(name='Money', **{'from': 6, 'to': 6}),
                dict(name='Delivery', **{'from': 7, 'to': 8})],
    groups=[dict(name='Farms', rows=[
                dict(name='Drip lines on fields', a=8.3, b=1.2, cells=list('NHNNMMNHN')),
                dict(name='Soil moisture sensors', a=4.1, b=12.6, cells=list('NMHNNMNMM')),
                dict(name='Lined canals', a=2.2, b=15.9, cells=list('HNMNNHHNM'))]),
            dict(name='Towns', rows=[
                dict(name='Leak repair in mains', a=0.7, b=17.4, cells=list('MNNHMMHNN')),
                dict(name='Smart water meters', a=1.9, b=9.8, cells=list('HMNNHNMNM')),
                dict(name='Low-flow fittings', a=5.2, b=2.1, cells=list('NNHMNNNMN'))]),
            dict(name='Mills', rows=[
                dict(name='Water reuse loops', a=0.4, b=13.3, cells=list('NNMMNHNHM')),
                dict(name='Cooling tower tuning', a=1.1, b=5.6, cells=list('MNNHNMNNN')),
                dict(name='Dry cleaning of floors', a=0.0, b=3.4, cells=list('NNHNNNMNH'))])],
    levels={'H': ['1F4E9A', 'Blocks the step in most cases'], 'M': ['8DB4E2', 'Blocks the step in a few cases'],
            'N': ['EDEDED', 'No hurdle']},
    legend=dict(bar=['Saving already captured', 'Saving still open'], title='Hurdle strength for each step'),
    type='barrier_matrix')

# ------------------------------------------------------------------------------------------------- like 70
L70 = dict(
    title='Farms hold most open saving potential', subtitle='Water savings captured by rules', source=S,
    row_header='Step group',
    heads=dict(total=['Total saving potential, 2035', 'GL'], a=['Saving captured by rules', 'GL'],
               b=['Open saving potential', 'GL'], merged=['Wide-reach rules', 'Water levy, permits']),
    cell_groups=[dict(name='Direct rules', **{'from': 0, 'to': 1}),
                 dict(name='Broad saving schemes', **{'from': 2, 'to': 2})],
    cell_cols=['Meter rules', 'Pricing tiers', 'Reuse grants'],
    groups=[dict(name='Farms', merged='3', rows=[
                dict(name='Drip lines on fields', total=9.5, a=7.4, split=[5.1, 2.3], b=2.1,
                     cells=[[6.8, 'G'], [0.6, 'R'], [0.0, 'X']]),
                dict(name='Soil moisture sensors', total=16.7, a=3.2, b=13.5,
                     cells=[[0.0, 'X'], [2.9, 'R'], [0.3, 'R']]),
                dict(name='Lined canals', total=18.1, a=1.4, b=16.7, cells=[[0.0, 'X'], [0.0, 'X'], [1.4, 'R']])]),
            dict(name='Towns', merged='6', rows=[
                dict(name='Leak repair in mains', total=18.1, a=0.9, b=17.2,
                     cells=[[0.6, 'R'], [0.3, 'R'], [0.0, 'X']]),
                dict(name='Smart water meters', total=11.7, a=6.3, b=5.4, cells=[[6.3, 'G'], [0.0, 'X'], [0.0, 'X']]),
                dict(name='Low-flow fittings', total=7.3, a=2.8, b=4.5, cells=[[0.0, 'X'], [2.0, 'O'], [0.8, 'R']])]),
            dict(name='Mills', merged='2', rows=[
                dict(name='Water reuse loops', total=13.7, a=0.5, b=13.2, cells=[[0.0, 'X'], [0.0, 'X'], [0.5, 'R']]),
                dict(name='Cooling tower tuning', total=6.7, a=1.6, b=5.1, cells=[[1.1, 'R'], [0.5, 'R'], [0.0, 'X']]),
                dict(name='Dry cleaning of floors', total=3.4, a=0.0, b=3.4,
                     cells=[[0.0, 'X'], [0.0, 'X'], [0.0, 'X']])])],
    totals=dict(name='Total', merged='11'),
    levels={'G': ['33CC33', 'Most saving captured (>50%)'], 'O': ['FF9900', 'Some saving captured (25-50%)'],
            'R': ['FF0000', 'Little saving captured (<25%)'], 'X': ['D9D9D9', 'Rule does not apply']},
    type='bar_table')



def _sum70(spec):
    """the Total row is the sum of the rows, so every column adds up."""
    rs = [r for g in spec['groups'] for r in g['rows']]
    t = spec['totals']
    for k in ('total', 'a', 'b'):
        t[k] = round(sum(r[k] for r in rs), 1)
    t['cells'] = [round(sum(r['cells'][j][0] for r in rs), 1) for j in range(len(spec['cell_cols']))]
    t['merged'] = str(sum(int(g['merged']) for g in spec['groups']))
    return spec


_sum70(L70)
LIKES2 = {24: L24, 42: L42, 46: L46, 48: L48, 55: L55, 63: L63, 64: L64, 69: L69, 70: L70}

# ------------------------------------------------------------------------------------------------- variants
VARIANTS2 = {}
_v = copy.deepcopy(L24)
_v['bands'][0]['rows'] = _v['bands'][0]['rows'][1:]
_v['pyramid'] = _v['pyramid'][1:]
_v['badges'] = [dict(band=0, row=3, col=1)]
VARIANTS2['pyramid_table'] = _v
_v = copy.deepcopy(L42)
_v['rows'] = _v['rows'][:5]
_v['cells'] = [r[:2] for r in _v['cells'][:5]]
_v.pop('picture_panel')
VARIANTS2['icon_matrix'] = _v
_v = copy.deepcopy(L46)
_v['rows'] = _v['rows'][:12]
_v['values'] = [r[:5] for r in _v['values'][:12]]
_v['sizes'] = [r[:5] for r in _v['sizes'][:12]]
_v['cols'] = _v['cols'][:5]
_v['groups'] = [['Top group', 0, 5], ['Bottom group', 6, 11]]
_v['bar']['values'] = _v['bar']['values'][:12]
VARIANTS2['bubble_grid'] = _v
_v = copy.deepcopy(L48)
_v['tiles'] = [t for t in _v['tiles'] if t['r'] < 5]
_v['placeholders'] = []
_v['row_labels'] = {}
_v['gap_before_row'] = None
_v['highlight'] = [[[4, 4], [4, 5], [4, 6]]]
VARIANTS2['element_tile_grid'] = _v
_v = copy.deepcopy(L55)
_v['rows'] = _v['rows'][:6]
VARIANTS2['dot_timeline'] = _v
_v = copy.deepcopy(L63)
_v['bars'] = _v['bars'][:8]
_v['circles'] = _v['circles'][:2]
VARIANTS2['nested_circles'] = _v
_v = copy.deepcopy(L64)
_v['rows'] = _v['rows'][:14]
_v['values'] = [r[:8] for r in _v['values'][:14]]
_v['cols'] = _v['cols'][:8]
_v['col_groups'] = _v['col_groups'][:2]
_v['dots'] = [10, 13]
_v['zones'] = [dict(rows=[0, 2], cols=[1, 7], n=1), dict(rows=[5, 10], cols=[1, 1], n=2)]
_v['notes'] = _v['notes'][:2]
VARIANTS2['heat_grid'] = _v
_v = copy.deepcopy(L69)
_v['groups'] = _v['groups'][:2]
_v['cols'] = _v['cols'][:6]
for _g in _v['groups']:
    for _rr in _g['rows']:
        _rr['cells'] = _rr['cells'][:6]
_v['col_groups'] = [dict(name='Interest', **{'from': 0, 'to': 5})]
VARIANTS2['barrier_matrix'] = _v
_v = copy.deepcopy(L70)
_v['groups'] = _v['groups'][:2]
VARIANTS2['bar_table'] = _sum70(_v)
