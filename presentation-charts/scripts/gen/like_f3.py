"""Family F3: Lines, areas, scatter, cost curves and maps. Rebuilt kinds that copy the form of each liked page.

DRAW: {kind: draw(job, spec)}  EXAMPLES: {kind: sample spec}  LIKES: {like number: spec with type}.
The drawing code lives in like_f3_maps.py, like_f3_lines.py and like_f3_macc.py (helpers in like_f3_util.py).
All words and numbers in the specs below are made up to show the form.
"""
import math

import extra_kinds as K     # noqa: F401
import extra_kinds3 as K3   # noqa: F401
import common as C          # noqa: F401
import like_f3_util as U
import like_f3_maps as M
import like_f3_lines as L
import like_f3_macc as Q

S = 'Source: sample data to show the form'

DRAW = {
    'shaded_map': M.draw_shaded_map,
    'map_donut': M.draw_map_donut,
    'callout_map': M.draw_callout_map,
    'map_tables': M.draw_map_tables,
    'bubble_map': M.draw_bubble_map,
    'route_map': M.draw_route_map,
    'bars_and_map': M.draw_bars_and_map,
    'twin_line_panels': L.draw_twin_line_panels,
    'indexed_line': L.draw_indexed_line,
    'trend_arrow_panels': L.draw_trend_arrow_panels,
    'peak_stacked_area': L.draw_peak_stacked_area,
    'scenario_lines': L.draw_scenario_lines,
    'stacked_area_legend': L.draw_stacked_area_legend,
    'labelled_scatter': L.draw_labelled_scatter,
    'cost_curve': Q.draw_cost_curve,
}


def _knots(n, pts, noise=0.0, seed=1):
    """piecewise linear series through (index, value) knots, with a little seeded wobble."""
    g = U.rng(seed)
    out = []
    for i in range(n):
        v = pts[-1][1]
        for (a, va), (b, vb) in zip(pts, pts[1:]):
            if a <= i <= b:
                v = va + (vb - va) * (i - a) / ((b - a) or 1)
                break
        out.append(round(v + (g.uniform(-noise, noise) if noise else 0), 1))
    return out


def _region_values(seed, by_region):
    g = U.rng(seed)
    out = {}
    for n in U.countries():
        r = U.region_of(n)
        if r is None:
            continue
        lo, hi, miss = by_region.get(r, (0, 0, 1.0))
        if g.random() < miss:
            continue
        out[n] = round(g.uniform(lo, hi), 1)
    return out


# ------------------------------------------------------------------------------------------------ like 8
SPEC_08 = dict(
    title='3,512 of the young firms are in the United States', subtitle='Number of young tech firms by country', source=S,
    type='shaded_map', legend_title='Count of young firms', list=True, list_n=27, tag='Market spread',
    format={'decimals': 0},
    values={'United States': 3512, 'Germany': 612, 'China': 598, 'Japan': 455, 'United Kingdom': 401, 'France': 377,
            'India': 310, 'South Korea': 254, 'Canada': 233, 'Israel': 176, 'Sweden': 142, 'Netherlands': 131,
            'Switzerland': 118, 'Australia': 96, 'Spain': 88, 'Italy': 74, 'Finland': 63, 'Denmark': 57, 'Brazil': 52,
            'Norway': 44, 'Ireland': 41, 'Belgium': 38, 'Austria': 35, 'Poland': 31, 'Russia': 29, 'New Zealand': 27,
            'Mexico': 24, 'Turkey': 22, 'Portugal': 19, 'Czechia': 17, 'Estonia': 15, 'South Africa': 14, 'Chile': 12,
            'Argentina': 11, 'United Arab Emirates': 10, 'Indonesia': 9, 'Colombia': 8, 'Egypt': 7, 'Kenya': 6,
            'Nigeria': 5, 'Vietnam': 5, 'Thailand': 4, 'Malaysia': 4, 'Philippines': 3, 'Morocco': 3, 'Peru': 2,
            'Kazakhstan': 2, 'Ukraine': 6, 'Greece': 5, 'Romania': 4, 'Singapore': 71, 'Bermuda': 4,
            'Cayman Islands': 3, 'Luxembourg': 6, 'Cyprus': 3},
    points={'Singapore': [103.8, 1.3], 'Bermuda': [-64.8, 32.3], 'Cayman Islands': [-81.2, 19.3],
            'Luxembourg': [6.1, 49.6], 'Cyprus': [33.2, 35.0]},
    short={'United States of America': 'United States', 'United Arab Emirates': 'UAE'},
    note='Note: Counts cover firms in 12 fields founded since 2016: new materials, smart software, life science, '
         'ledgers, robots, light and chips, and quantum tools. 141 firms with no known home market are left out. '
         'China here includes its special regions.')

# ------------------------------------------------------------------------------------------------ like 18
_xl1 = [('Jan-\n%02d' % (18 + i // 12) if i % 12 == 0 else '') for i in range(70)]
_xl2 = [('Jan-\n%02d' % (19 + i // 12) if i % 12 == 0 else '') for i in range(58)]
SPEC_18 = dict(
    title='Rolling volumes swing widely', subtitle='Channel A passed Channel B in 2020; Channel A swings more',
    source=S, type='twin_line_panels', top=40, aspect=1.2,
    panels=[
        dict(heading='Channel A passed Channel B in mid 2020 and keeps a lead despite two dips',
             axis_title='Rolling volume, units', ticks=[7500, 8000, 8500, 9000, 9500, 10000, 10500], break_label='5,000',
             format={'decimals': 0}, end_labels=True, right_pad=40,
             series=[dict(name='Line B', color='3E6A8A', width=0.75,
                          values=_knots(70, [(0, 9650), (8, 9420), (16, 9480), (24, 9050), (30, 8820), (38, 8930),
                                             (46, 8460), (52, 8610), (60, 8250), (66, 8380), (69, 8120)], 45, 3)),
                     dict(name='Line A', color='1F7A4D', width=1.0, marker='tri',
                          values=_knots(70, [(0, 7820), (6, 7700), (12, 8150), (20, 8900), (28, 9520), (33, 9230),
                                             (37, 8740), (42, 9310), (48, 9860), (53, 9610), (58, 9080), (64, 9550),
                                             (69, 9470)], 40, 4))],
             x_labels=_xl1, callout=dict(lines=['Channel A volume over', 'the rolling twelve months', 'to March 2023'],
                                         index=48, series=1, box=[0.52, 0.0])),
        dict(heading='Channel A swings far more than Channel B, and has turned up again',
             axis_title='Year on year change, %', ticks=[-20, -10, 0, 10, 20, 30], format={'suffix': '%'},
             zero_line=True, legend=[0.62, 0.86],
             series=[dict(name='Line A', color='1F7A4D', width=1.0, marker='tri',
                          values=_knots(58, [(0, 4), (5, 13), (10, 24), (14, 19), (20, 2), (24, -14), (28, -9),
                                             (33, 8), (38, 15), (42, 6), (47, -6), (52, 3), (57, 11)], 0.7, 5)),
                     dict(name='Line B', color='3E6A8A', width=0.75,
                          values=_knots(58, [(0, -3), (6, 1), (11, -4), (17, -6), (22, -2), (27, -5), (32, -1),
                                             (37, -4), (42, -2), (47, -6), (52, -3), (57, -5)], 0.8, 6))],
             x_labels=_xl2, callout=dict(lines=['% change in rolling Channel A volume', 'from March 2020 to March 2021'],
                                         index=10, series=0, box=[0.30, -0.06]))],
    note=dict(text='Swings are not seasonal: each rolling year holds the same mix of busy and quiet months', panel=0))

# ------------------------------------------------------------------------------------------------ like 30
SPEC_30 = dict(
    title='Links follow the people, so the far east is thin', subtitle='Land and network', source=S,
    type='route_map', country='Indonesia', ys=1.5, neighbours=['Malaysia', 'Papua New Guinea', 'Timor-Leste', 'Brunei'],
    panels=[
        dict(header='Spread over thousands of islands, the land splits into plains, hills and a few high ranges ...',
             body='Most homes sit on the low coastal plains of the two western islands, while the central ranges stay '
                  'thinly settled. Roads and power follow the coasts, so inland towns sit far from the main grid and '
                  'cost much more to reach.',
             mode='bands', marker=dict(name='Capital', lon=106.8, lat=-6.2),
             legend=dict(title='Relief', swatches=['C5DCF0', '8DB9F5', '2F7BF5', '0A3B8F'], ends=['Plains', 'Peaks'],
                         ring='5FBF6A')),
        dict(header='... and links follow the people, so the west is dense while the far east is thin',
             body='Cable runs hug the busy coasts and cross the narrow straits in the west. In the east, long sea gaps '
                  'and small towns make each new link costly, so many islands still use radio hops or have none.',
             mode='network',
             legend=dict(title='Links', lines=[['Land cable', '2F7BF5'], ['Sea cable', '8C8C8C'],
                                              ['Radio link', '0B3A8C']]))])

# ------------------------------------------------------------------------------------------------ like 31
_R = ['Hill Coast', 'Red Plains', 'Far Banks', 'Salt Bay', 'Iron Ridge', 'Palm Delta', 'Cape Lowa', 'High Moor',
      'Lake Basin', 'Stone Isles', 'Reed Coast', 'Pine Hills', 'Sun Isles', 'Mist Valley', 'Coral Bay', 'Wind Cape',
      'Ash Isles']
_R2 = ['Coral Bay', 'Lake Basin', 'High Moor', 'Hill Coast', 'Salt Bay', 'Iron Ridge', 'Wind Cape', 'Red Plains',
       'Palm Delta', 'Reed Coast', 'Pine Hills', 'Cape Lowa', 'Mist Valley', 'Far Banks', 'Stone Isles', 'Sun Isles',
       'Ash Isles']
SPEC_31 = dict(
    title='Far islands have fewer homes and less output per head', subtitle='Regions ranked', source=S,
    type='bars_and_map',
    bars=[dict(header='Fewer homes on the far islands ...', unit='Homes (m)',
               items=list(zip(_R, [7.6, 6.9, 6.1, 5.5, 4.8, 4.0, 3.7, 3.3, 2.9, 2.2, 2.0, 1.7, 1.6, 1.3, 1.0, 0.8, 0.5]))),
          dict(header='... and less output per head ...', unit='Output per head ($ thousands)',
               items=list(zip(_R2, [14.8, 13.1, 12.6, 12.0, 11.2, 10.7, 9.9, 9.5, 9.1, 8.3, 8.0, 7.6, 7.1, 6.8, 6.2,
                                    5.9, 5.1])))],
    map=dict(country='Indonesia', neighbours=['Malaysia', 'Papua New Guinea', 'Timor-Leste', 'Brunei'],
             header='... so clinics there are few and thinly linked, worst where homes are fewest',
             title1='Clinics per region map',
             legend1=[['0 to 2,200', 'B4C7E7'], ['2,201 to 5,800', '5B9BD5'], ['5,801 to 11,500', '2F7BF5'],
                      ['Over 11,500', '000000']],
             regions=[None, None, None, None, None, None, None, None, None, None, None, 1, 0, 1, 2, 1, 0, 1, 1,
                      3, 1, 1, 1, 0, 0, 0, 1, 1, 2, 2, 0, 0, 1, 1],
             title2='Clinic links map', legend2_title='Clinic link score',
             legend2=[['0 to 15', 'ED7D31'], ['15 to 32', 'C55A11'], ['32 to 48', 'F8CBAD'],
                      ['48 to 64', 'C5E0B4'], ['64 to 80', '8FAADC'], ['80 to 100', '4472C4']]))

# ------------------------------------------------------------------------------------------------ like 34
SPEC_34 = dict(
    title='Trips keep the largest gain since 2017', subtitle='Spend per guest, indexed', source=S,
    type='indexed_line', heading='SPEND PER GUEST BY PRODUCT LINE (FIRST YEAR = 100)',
    dates=['2017', '2018', '2019', '2020', '2021', '2022', '2023', '2024E'],
    series=[dict(name='Trips', color='CC0000', dash='dash', width=1.75,
                 values=[100, 104, 113, 109, 121, 134, 141, 149]),
            dict(name='Trip goods', color='D46A6A', dash='dashdot', width=1.75,
                 values=[100, 103, 108, 106, 115, 121, 130, 138]),
            dict(name='Home goods', color='7A7A7A', width=1.75, marker='square',
                 values=[100, 102, 104, 107, 112, 113, 118, 126])],
    table=dict(headers=[['CAGR', "'17-'23"], ['YOY', "'23-'24E"]], values=[['6%', '5%', '3%'], ['6%', '6%', '7%']]),
    banner='HOME GOODS SELLERS LEAD 2024 GROWTH, WHILE TRIPS KEEP THE LARGEST GAIN SINCE 2017')

# ------------------------------------------------------------------------------------------------ like 36
SPEC_36 = dict(
    title='Visitor spend grows faster than home buyer spend', subtitle='Trend by region', source=S, type='bubble_map',
    legend=['TREND 24-25E', 'HOMES', 'VISITORS'],
    bubbles=[dict(name='N. AMERICA', x=0.29, y=0.53, r=64, top=['eq'], bottom=['up', 'up']),
             dict(name='EUROPE', x=0.47, y=0.29, r=56, top=['eq', 'up'], bottom=['up']),
             dict(name='CHINA', x=0.665, y=0.37, r=64, top=['up', 'up'], bottom=['down']),
             dict(name='KOREA', x=0.86, y=0.25, r=56, top=['up', 'up', 'up'], bottom=['up', 'up']),
             dict(name='AFRICA', x=0.52, y=0.75, r=52, top=['up'], bottom=['eq', 'eq']),
             dict(name='S. ASIA', sub='(ex. China and Korea)', x=0.755, y=0.70, r=52, top=['eq'],
                  bottom=['up', 'up', 'up'])],
    corner=dict(head=['24-25E', 'CORE PRODUCT', 'SALES GROWTH'],
                rows=[dict(big='+5%', color='000000', bold='HOME', rest=['BUYER', 'SPEND']),
                      dict(big='+9%', color='CC0000', bold='VISITOR', rest=['SPEND'])]))

# ------------------------------------------------------------------------------------------------ like 47
SPEC_47 = dict(
    title='Tools take on a share of tasks in every economy', subtitle='Share of tasks that tools can take on', source=S,
    type='map_donut', heading='Share of work tools can take on, by economy',
    subheading='Staff weighted share of tasks that current tools can take on, %',
    legend_caption='Staff weighted share of tasks that can be taken on by adapting tools shown today',
    map=dict(values=_region_values(147, {'North America': (40.5, 42.8, 0.0), 'South America': (43, 49.5, 0.2),
                                         'Europe': (39, 45, 0.35), 'Africa': (41, 48, 0.8), 'Middle East': (42, 47, 0.4),
                                         'Asia': (44, 50.5, 0.2), 'Oceania': (37, 41, 0.3)}),
             bins=[40, 43, 46, 49], colors=['D3EEFB', '9DDAF7', '00ABEA', '0062BB', '002A5E'],
             labels=['<40', '40-43', '43-46', '46-49', '>49'], nodata='DEDEDE', nodata_label='No data'),
    donut=dict(series=[['Million staff', '00ABEA', '9DDCF7'], ['$ trillion', '2F8F46', 'A8D8A8']],
               items=[dict(name='Brazil', a=210, b=18), dict(name='Indonesia', a=160, b=14),
                      dict(name='Mexico', a=95, b=9), dict(name='Big 4 in Asia', a=120, b=22),
                      dict(name='Canada', a=45, b=6), dict(name='Other countries', a=470, b=41)],
               centre=['100% =', '{a:,.0f}M staff', '${b10:.1f} trillion']))

# ------------------------------------------------------------------------------------------------ like 52
SPEC_52 = dict(
    title='New screens drove input demand', subtitle='Output indexed', source=S,
    type='trend_arrow_panels',
    side=dict(bullets=['Until 2004 most demand for both inputs came from glass and paint makers',
                       'In 2004 a firm brought a thin screen to market',
                       'Screen sales then lifted demand for both inputs year after year']),
    panels=[dict(title='Input A output', unit='tonnes indexed to 100 in 1990', start=1990,
                 ticks=[0, 100, 200, 300, 400],
                 values=_knots(35, [(0, 100), (3, 112), (6, 131), (8, 140), (10, 118), (12, 96), (14, 88), (16, 92),
                                    (18, 110), (21, 146), (23, 171), (25, 160), (27, 205), (29, 236), (31, 262),
                                    (32, 248), (34, 291)], 3, 17),
                 trends=[dict(i0=0, v0=200, i1=14, v1=225, label='+1% p.a.', at=0.45),
                         dict(i0=14, v0=225, i1=34, v1=390, label='+11% p.a.', at=0.62)],
                 event=dict(index=14, lines=['A firm brings a thin', 'screen to market'])),
            dict(title='Input B output', unit='tonnes indexed to 100 in 1990', start=1990,
                 ticks=[0, 300, 600, 900, 1200], format={'decimals': 0},
                 values=_knots(35, [(0, 100), (4, 82), (7, 74), (10, 86), (14, 70), (16, 118), (19, 205), (22, 260),
                                    (24, 330), (26, 300), (28, 460), (30, 610), (31, 540), (33, 790), (34, 860)], 8, 18),
                 trends=[dict(i0=0, v0=420, i1=14, v1=330, label='-3% p.a.', at=0.45),
                         dict(i0=14, v0=330, i1=34, v1=1150, label='+6% p.a.', at=0.62)],
                 event=dict(index=14, lines=['A firm brings a thin', 'screen to market']))])

# ------------------------------------------------------------------------------------------------ like 56
_n56 = 61
_c56 = _knots(_n56, [(0, 70), (6, 88), (8, 101), (9, 96), (10, 104), (15, 124), (21, 136), (26, 128), (34, 108),
                     (44, 84), (52, 70), (60, 61)], 0.9, 31)
_b56 = _knots(_n56, [(0, 148), (8, 166), (9, 158), (10, 168), (18, 186), (26, 199), (33, 206), (40, 201), (48, 190),
                     (60, 176)], 0.8, 32)
_a56 = _knots(_n56, [(0, 54), (8, 63), (9, 61), (10, 66), (20, 86), (30, 108), (38, 126), (44, 138), (50, 136),
                     (60, 131)], 0.7, 33)
_tot = [a + b + c for a, b, c in zip(_c56, _b56, _a56)]
_cb = [a + b for a, b in zip(_c56, _b56)]
_pk = lambda v, a=0: a + v[a:].index(max(v[a:]))
SPEC_56 = dict(
    title='Old fuels stay large to 2060', subtitle='Use per fuel', source=S,
    type='peak_stacked_area', heading='Yearly use of each fuel, base case', unit='million units', start=2000,
    ticks=[0, 100, 200, 300, 400, 500], footnote='1. Against 2024 levels',
    series=[dict(name='Fuel C', values=_c56, color='0A1F33', pill='0A1F33'),
            dict(name='Fuel B', values=_b56, color='00A9F4', pill='1EA0F0'),
            dict(name='Fuel A', values=_a56, color='2440E0', pill='2440E0')],
    peaks=[dict(series=0, index=_pk(_c56), label='%d: Fuel C peak' % (2000 + _pk(_c56))),
           dict(series=1, index=_pk(_b56), label='%d: Fuel B peak' % (2000 + _pk(_b56))),
           dict(series=2, index=_pk(_a56), label='%d: Fuel A peak' % (2000 + _pk(_a56)), dx=-6)],
    total_peak=dict(index=_pk(_tot), label='%d: Total peak' % (2000 + _pk(_tot)), dip=dict(index=9, label='-4%')),
    cagr=dict(headers=[['CAGR', '2024-40'], ['CAGR', '2040-60']], values=[['-2.3%', '0.6%', '1.8%'],
                                                                          ['-1.1%', '-0.9%', '0.3%']]),
    side=dict(intro='What changes most between now and 2060:',
              items=[['1 in 3', 'units of Fuel C use ends as old plants close'],
                     ['+21m', 'units more Fuel A, most of it in new plants'],
                     ['2033', 'the year Fuel B use stops growing']]))

# ------------------------------------------------------------------------------------------------ like 57
_hist = _knots(37, [(0, 13.6), (2, 14.2), (8, 15.6), (14, 18.9), (18, 21.0), (19, 19.6), (20, 21.4), (26, 24.2),
                    (31, 25.6), (35, 26.9), (36, 27.1)], 0.12, 41)
_d = _knots(30, [(0, 27.1), (6, 27.9), (10, 27.4), (20, 25.8), (29, 24.5)], 0.08, 42)
_r = _knots(30, [(0, 27.1), (5, 27.3), (10, 26.0), (20, 23.2), (29, 21.0)], 0.08, 43)
_a = _knots(30, [(0, 27.1), (2, 26.8), (10, 23.9), (20, 20.2), (29, 17.4)], 0.08, 44)
_p = _knots(30, [(0, 27.1), (10, 11.8), (20, 7.0), (29, 4.5)], 0, 45)
SPEC_57 = dict(
    title='Output peaks far under target', subtitle='Paths to 2055', source=S,
    type='scenario_lines', heading='Yearly output of the sector,', unit='units per year', start=1990,
    ticks=[0, 5, 10, 15, 20, 25, 30], history=dict(values=_hist, color='4A5562'),
    scenarios=[dict(name='Slow Shift', values=_d, color='7F4FC9', **{'from': 36}),
               dict(name='Base Case', values=_r, color='2A3FE0', **{'from': 36}),
               dict(name='Fast Shift', values=_a, color='1EA7E8', **{'from': 36}),
               dict(name='Target Path', values=_p, color='3A9FB5', dash='dash', **{'from': 36})],
    events=[dict(index=36, lines=['2026:', 'Output peak'], side='l'),
            dict(index=46, lines=['2036: Target budget', 'used up'], side='r')],
    brackets=[dict(a=1, b=2, label='-17%', dx=4), dict(a=1, b=3, label='79%', dx=-1, dy=8)],
    side=dict(intro='Even under the Fast Shift case,', intro_at=0.33, items_at=0.38, items_end=0.82,
              items=[['-17%', 'is the whole gap to the Base Case by 2055, as old plants keep running'],
                     ['4 of 5', 'units of yearly output must go to stay on the Target Path']]))

# ------------------------------------------------------------------------------------------------ like 61
_names61 = ['Group H', 'Rest of set', 'Group K', 'Group J', 'Group F', 'Group E', 'Group D', 'Group C', 'Group B',
            'Group A', 'Group G']
_cols61 = ['061A2C', '00A9F4', '1D3FE0', 'A9E8F2', '3A93B0', 'B0C4FF', 'D0D0D0', '8A5CC8', 'E8A2C8', 'E4566E', 'F7A383']
_start61 = [0, 0, 3, 9, 6, 11, 4, 8, 13, 5, 10]
_end61 = [0, 44, 4, 7, 12, 9, 16, 31, 28, 46, 38]
_g61 = [(1.07 ** i if i <= 17 else 1.07 ** 17 * 1.24 ** (i - 17)) for i in range(24)]
_ser61 = []
for _k, (_nm, _c, _s, _e) in enumerate(zip(_names61, _cols61, _start61, _end61)):
    if _k == 0:
        _vals = [round(58 + 9 * min(i, 12) / 12, 1) for i in range(24)]
    else:
        _vals = [0.0 if i < _s else round(_e * ((_g61[i] - _g61[_s] * 0.9) / (_g61[-1] - _g61[_s] * 0.9)), 1)
                 for i in range(24)]
    _ser61.append(dict(name=_nm, values=_vals, color=_c))
SPEC_61 = dict(
    title='Group A leads, Group B grows faster', subtitle='Running total', source=S, type='stacked_area_legend',
    heading='Running total of cases from day 1 to day 24', unit='Thousands',
    dates=['%02d' % (i + 1) for i in range(24)], series=_ser61, ticks=list(range(0, 326, 25)), x_title='Day',
    footnote='1. Group A count for day 24 is an early figure',
    side=dict(fill='061A2C', stamp='Count as of day 24', sections=[
        ['Group H:', 'Daily new cases fell below 200 in the second week and have stayed low, as most new cases now '
                     'come from travel.'],
        ['Group A and Group C:', 'Both doubled in the last six days. Group A alone added 41,000 cases since day 18, '
                                 'more than all other groups bar Group C. Testing grew in both, so part of the rise may '
                                 'be wider testing rather than faster spread. Totals over the next week will show which.'],
        ['Group B:', 'Cases rose from about 2,000 on day 15 to 28,000 on day 24, the fastest rise of any group, with '
                     'growth near 30% a day. Group B is now the fourth largest group and could pass Group C '
                     'within a week at this pace.']]))

# ------------------------------------------------------------------------------------------------ like 65
def _comet(seed=65, n=620):
    """a skewed cloud: dense at low pay with a wide spread of reach, thinning out and drifting down as pay rises, with a
    band of low reach points that thickens between mid and upper pay. No hard walls, no flat rows."""
    g = U.rng(seed)
    out = []
    for _ in range(n):
        if g.random() < 0.78:
            x = 8.6 + g.lognormvariate(2.35, 0.55)
            m = 64 - 44 * (1 - math.exp(-(x - 8.6) / 17.0))
            sd = 25 - 12 * (1 - math.exp(-(x - 8.6) / 22.0))
            y = g.gauss(m, sd)
        else:
            x = 22 + g.betavariate(1.6, 2.6) * 38
            y = abs(g.gauss(0, 9)) + 3 + max(0.0, (x - 30) * 0.08)
        if x > 92:
            continue
        while y > 99 or y < 1:
            y = 198 - y if y > 99 else 2 - y
        out.append((round(x, 1), round(y, 1)))
    return out


SPEC_65 = dict(
    title='Tools reach high and low pay jobs', subtitle='Pay and tool reach',
    source=S, type='labelled_scatter', heading='Pay against tool reach for local jobs', aspect=2.45,
    y_title='Share of tasks tools can do', y_sub='Share of time on tasks that tools shown today can take on',
    x_title='Pay per hour', x_sub='$ per hour', points=_comet(), xticks=[0, 20, 40, 60, 80, 100, 120],
    yticks=[0, 20, 40, 60, 80, 100],
    highlights=[dict(x=13.0, y=83, lines=['Order clerks'], box=[8.5, 94]),
                dict(x=12.0, y=7, lines=['Cleaning and', 'upkeep workers'], box=[4.5, 37]),
                dict(x=79.5, y=27)],
    note=dict(title='Within ten years',
              bullets=['Tools could take on 38% of paid hours, about $1.7 trillion of pay a year ...',
                       '+... yet only 1 job in 20 could be handed over in full',
                       'In 6 of 10 jobs a third or more of the hours could change, so most staff will work next '
                       'to tools']))

# ------------------------------------------------------------------------------------------------ likes 68 and 71
_SUBJ = ['Wall Pack', 'Roof Pack', 'Tube Lamps', 'Boiler Swap', 'Heat Pump', 'Smart Meters', 'Motors', 'Steam Traps',
         'Kiln Seals', 'Glass Line', 'Pumps', 'Fans', 'Chillers', 'Air Leaks', 'Window Film', 'Cold Store', 'Data Room',
         'Plug Loads', 'Street Lamps', 'Hot Water', 'Ovens', 'Paper Line', 'Cement Mill', 'Steel Line', 'Fridges']
_ACT = ['Retrofit', 'New Build', 'to LED', 'Speed Drives', 'Repair Plan', 'Waste Heat Reuse', 'Better Controls',
        'Right Sized', 'High Grade', 'Timers', 'Sensors', 'Swap Out']


def _curve(seed, n, start, end, total, deep=3):
    """a cost curve: a few deep narrow steps on the left, then a long rise with uneven step widths and thin slivers."""
    g = U.rng(seed)
    vols = []
    for k in range(n):
        r = g.random()
        vols.append(g.uniform(4.0, 9.5) if r < 0.12 else (g.uniform(1.6, 3.6) if r < 0.4 else g.uniform(0.35, 1.3)))
    sc = total / sum(vols)
    vols = [round(v * sc, 2) for v in vols]
    costs = []
    for k in range(n):
        t = k / (n - 1)
        base = start + (end - start) * (t ** 0.42) if k >= deep else start + (end - start) * 0.18 * k / deep
        costs.append(round(base + g.uniform(-12, 12)))
    costs.sort()
    names, seen = [], set()
    while len(names) < n:
        nm = '%s, %s' % (g.choice(_SUBJ), g.choice(_ACT))
        if nm not in seen:
            seen.add(nm); names.append(nm)
    return list(zip(names, vols, costs))


_m68 = _curve(68, 66, -760, 45, 146, deep=4)
_grp68 = [['Plants', '002A5C'], ['Shops', '00B0F0'], ['Public', '0A6CCF'], ['Homes', 'A7E3F8']]
_gseq68 = 'HHPHSSHPHHSSPIIHSIPSSIIHPIISSIPIIPSHIIPSSIIIPHSIIPSIISPIIHSPIIISIS'
_gname = dict(H='Homes', S='Shops', P='Public', I='Plants')
_cm = dict(title='Comments', bullets=['Step width shows the full saving, including the part that rules in force '
                                      'already reach',
                                      'Costs are direct only: no tax, grants, set up costs, knock on costs for other '
                                      'fuels or lost output'])
SPEC_68 = dict(
    title='Firms get the same saving costs', subtitle='Cost of each step, 2030',
    source=S, type='cost_curve', legend='squares', legend_title='2030, PRIVATE FIRMS', groups=_grp68,
    items=[dict(name=n, volume=v, cost=c, group=_gname[_gseq68[k]]) for k, (n, v, c) in enumerate(_m68)],
    up_bands=[[47, 56], [90, 99], [124, 134]], up_max=5,
    y_title='Saving cost', y_unit='$/unit, 2030', ticks=list(range(-800, 101, 100)), x_step=5, x_max=150,
    plot_top=66, plot_bottom=214, label_pt=5.6, up_wrap=110,
    right_label=['Total yearly', 'saving', 'potential,', '2030'], comments=_cm)

_m71 = _curve(71, 68, -580, 40, 146, deep=3)
_st71 = ['Most captured (>50%)', 'Some captured (25-50%)', 'Little captured (<25%)', 'Not modelled']
_grp71 = [['Most captured (>50%)', '2EE02E'], ['Some captured (25-50%)', 'FF9900'],
          ['Little captured (<25%)', 'FF0000'], ['Not modelled', 'BFBFBF']]
_runs71 = [(1, 2), (2, 4), (3, 3), (0, 4), (2, 3), (3, 5), (0, 3), (2, 6), (0, 2), (3, 3), (2, 5), (0, 6), (2, 4),
           (3, 4), (2, 3), (0, 3), (2, 8)]
_g71 = [g for g, n in _runs71 for _ in range(n)]
_tags = ['H', 'S', 'P', 'I']
_it71 = [dict(name=n, volume=v, cost=c, group=_st71[_g71[k % len(_g71)]], tag='(%s)' % _tags[(k * 7 + k // 3) % 4],
              ) for k, (n, v, c) in enumerate(_m71)]
SPEC_71 = dict(
    title='Rules reach homes, not plants', subtitle='Cost of each step',
    source=S, type='cost_curve', legend='dots', groups=_grp71, items=_it71, corner='2030',
    group_scale=dict(kind='ordinal', order=['Most captured (>50%)', 'Some captured (25-50%)', 'Little captured (<25%)']),
    up_bands=[[42, 50], [80, 90], [112, 122]], up_max=6,
    y_title='Saving cost', y_unit='$/unit, 2030', ticks=list(range(-600, 51, 50)), x_step=5, x_max=150,
    plot_top=66, plot_bottom=214, label_pt=5.6, up_wrap=120,
    key=['(H) - Homes', '(S) - Shops', '(P) - Public', '(I) - Plants'],
    right_label=['Total yearly saving', 'potential,', '2030'], right_label_dy=74, comments=_cm)

# ------------------------------------------------------------------------------------------------ like 53
_rows53 = lambda a: [['Homes, m', a[0], a[1]], ['Output, $b', a[2], a[3]], ['Pay / head, $', a[4], a[5]],
                     ['Mean age', a[6], a[7]], ['Kids / home', a[8], a[9]]]
SPEC_53 = dict(
    title='City growth and smaller homes lead', subtitle='Five forces', source=S,
    type='map_tables', key=['Measure', "'19", "'24"],
    items=[dict(title='Growing middle class', icon='group',
                text='Led by South and East Asia, where 1.2 billion more people join the middle class by 2035'),
           dict(title='Older population', icon='elder',
                text='One in six people will be over 65 by 2035, so care, health and comfort goods grow'),
           dict(title='Young adults take over', icon='laptop',
                text='Raised online, young adults become the top spending age group within 6 years and expect fast, '
                     'tailored service'),
           dict(title='Smaller homes', icon='family',
                text='More people live alone, above all in rich markets, where the mean home fell from 3.1 to 2.4 '
                     'people in 50 years'),
           dict(title='City growth', icon='globe',
                text='Two in three people will live in cities by 2040, against just over half today')],
    tables=[dict(name='Northern America', at=[-100, 50], x=196, pos='top',
                 rows=_rows53(['128', '134', '24,600', '27,900', '61,300', '66,800', '39.4', '40.1', '1.6', '1.6'])),
            dict(name='Europe', at=[15, 56], x=356, pos='top',
                 rows=_rows53(['296', '302', '19,700', '21,400', '38,200', '41,900', '43.8', '44.6', '1.4', '1.4'])),
            dict(name='Asia and Pacific', at=[95, 60], x=518, pos='top',
                 rows=_rows53(['1,385', '1,512', '28,300', '35,600', '9,100', '11,800', '33.5', '35.2', '1.8', '1.7'])),
            dict(name='South America', at=[-60, -12], x=262, pos='bottom',
                 rows=_rows53(['138', '147', '3,900', '4,600', '11,200', '12,400', '31.6', '33.0', '1.8', '1.7'])),
            dict(name='Africa and Middle East', at=[30, 12], x=452, pos='bottom',
                 rows=_rows53(['402', '461', '3,300', '3,900', '2,400', '2,700', '20.8', '21.5', '4.1', '3.8']))])

# ------------------------------------------------------------------------------------------------ like 60
_v60 = _region_values(160, {'North America': (30, 60000, 0.0), 'South America': (10, 6000, 0.0),
                            'Europe': (200, 40000, 0.0), 'Africa': (2, 400, 0.05), 'Middle East': (10, 20000, 0.0),
                            'Asia': (2, 3000, 0.03), 'Oceania': (100, 2500, 0.0)})
_v60.update({'United States of America': 44000, 'Canada': 4100, 'China': 88000, 'Italy': 23000, 'Spain': 19500,
             'Germany': 41000, 'France': 17000, 'Iran': 26000, 'United Kingdom': 12500, 'Australia': 2600,
             'Brazil': 4400, 'Russia': 1900, 'India': 8400, 'Greenland': 20, 'Mexico': 900, 'Argentina': 610,
             'Kazakhstan': 140, 'Mongolia': 12, 'Egypt': 1300, 'Algeria': 180, 'South Africa': 950, 'Saudi Arabia': 2100,
             'Turkey': 16500, 'Japan': 3100, 'Indonesia': 1200, 'Peru': 2800, 'Chile': 3300, 'Pakistan': 2200})
SPEC_60 = dict(
    title='Reported cases spread far', subtitle='Reported cases', source=S,
    type='callout_map', bins=[25, 75, 200, 500, 2500, 15000],
    colors=['184E78', '1F6FA8', '0A9FE3', '6CC5EE', 'BDE6F2', 'FFFFFF', 'F3C3CB'],
    bin_labels=['<25', '25-74', '75-199', '200-499', '500-2,499', '2,500-14,999 reported cases',
                '>15,000 reported cases'],
    values=_v60, trend_label='Spread trend', stamp='As of 9 June 2024',
    regions=[dict(name='Europe', rows=[['All cases', '>142,000'], ['All deaths', '>6,300']], at=[12, 50],
                  off=[-14, -124], trend='up'),
             dict(name='Far East', rows=[['All cases', '>91,200'], ['All deaths', '>2,400']], at=[112, 34],
                  off=[-30, -110], trend='down', icon='r'),
             dict(name='Africa', rows=[['All cases', '>2,700'], ['All deaths', '>60']], at=[18, 8], off=[-140, -110]),
             dict(name='North America', rows=[['All cases', '>48,500'], ['All deaths', '>1,100']], at=[-98, 40],
                  off=[-116, -40], w=108),
             dict(name='South America', rows=[['All cases', '>5,200'], ['All deaths', '>90']], at=[-58, -12],
                  off=[-152, -78], w=108),
             dict(name='Oceania', rows=[['All cases', '>3,100'], ['All deaths', '<30']], at=[134, -24], off=[-14, -79]),
             dict(name='Gulf and Levant', rows=[['All cases', '>31,000'], ['All deaths', '>2,200']], at=[46, 28],
                  off=[-78, 116], w=108),
             dict(name='South Asia', rows=[['All cases', '>9,800'], ['All deaths', '>410']], at=[80, 20],
                  off=[-22, 104])])

LIKES = {8: SPEC_08, 18: SPEC_18, 30: SPEC_30, 31: SPEC_31, 34: SPEC_34, 36: SPEC_36, 47: SPEC_47, 52: SPEC_52,
         53: SPEC_53, 56: SPEC_56, 57: SPEC_57, 60: SPEC_60, 61: SPEC_61, 65: SPEC_65, 68: SPEC_68, 71: SPEC_71}

# one sample spec per kind (the first like spec of that kind, minus the type key)
_KIND_OF = {}
for _n, _sp in sorted(LIKES.items()):
    _KIND_OF.setdefault(_sp['type'], _sp)
EXAMPLES = {k: {kk: vv for kk, vv in s.items() if kk != 'type'} for k, s in _KIND_OF.items()}
