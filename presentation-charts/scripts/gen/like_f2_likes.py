"""LIKES specs for family F2 (round 3). Every number and sentence here is new and made up: it keeps the count, length
and story shape of the liked page's chart but shares no value, slot pattern or sentence with it."""
import copy
import math

S = 'Source: sample data to show the form'


def _sp(EX, kind, **over):
    sp = copy.deepcopy(EX[kind])
    sp.update(over)
    sp['type'] = kind
    sp.setdefault('source', S)
    return sp


def _lumpy(npos, nneg, pmax, nmax, q=16, seed=1):
    """sorted made-up values with plateaus: a few long leaders, a long shelf of similar bars, then a quick fall."""
    out = []
    for i in range(npos):
        t = i / float(max(1, npos - 1))
        f = 0.5 * (1 - t) ** 0.55 + 0.5 * (1 - t) ** 7
        v = pmax * f
        step = pmax / q
        v = max(step * 0.5, round(v / step) * step)
        out.append(round(v, 2))
    for i in range(nneg):
        t = (i + 1) / float(max(1, nneg))
        g = 0.55 * t ** 1.6 + 0.45 * t ** 9
        step = nmax / (q * 0.6)
        v = max(step * 0.5, round(nmax * g / step) * step)
        out.append(-round(v, 2))
    return sorted(out, reverse=True)


def _sorted_spread(n, hi, lo, k=1.6, q=None):
    out = []
    for i in range(n):
        t = i / float(max(1, n - 1))
        v = hi - (hi - lo) * (t ** (1.0 / k))
        if q:
            v = round(v / q) * q
        out.append(round(v, 2))
    return sorted(out, reverse=True)


def make(EX):
    L = {}
    # ------------------------------------------------------------------ like 2: full page chevron panel, two pairs
    L[2] = _sp(EX, 'uplift_pairs', title=None, subtitle=None, bleed=True,
               heading='Sales lift forecast from the loyalty app', axis_label='% added sales per year',
               groups=[dict(name='Leading store group', bars=[dict(label='Today', value=8), dict(label='Planned', value=26)]),
                       dict(name='Lagging store group', bars=[dict(label='Today', value=3), dict(label='Planned', value=12)])],
               format=dict(suffix='%', decimals=0), lit=0,
               panel=dict(text='Leading retailers plan on a much bigger lift in yearly sales from their new loyalty app'))

    # ------------------------------------------------------------------ like 15: bridge with funnel into factors
    L[15] = _sp(EX, 'bridge_factors', title='The new routing saves 5,180 van hours', subtitle='Van hours',
                heading='Projected effect of the new routing on yearly van hours (2026)', y_title='Van hours',
                start=dict(label='Total van hours booked 2026', value=86240),
                steps=[dict(label='Estimated hours saved by the new routing plan', value=-5180,
                            factors=[dict(value='1,295', label='Trips moved to hubs'),
                                     dict(value='4.0', label='Hours saved per trip', sup='1')])],
                end=dict(label='Adjusted van hours net of the new routing'),
                note=dict(lead='Note', text='Assuming every van works a full shift in 2026',
                          detail='236 vans in the fleet x 350 shifts per year', under=0),
                footnote='1. Mean taken from the trip log; Note: assuming every van works a full shift in 2026 as base',
                plot_frac=0.5, format=dict(decimals=0))

    # ------------------------------------------------------------------ like 19: 100% column -> 100% column -> histogram
    L[19] = _sp(EX, 'drill_histogram', title='41% of tagged stock is sold', subtitle='Tagged stock and how long it waits',
                head_size=14.5, head_wrap=[0.9, 0.9, 0.82],
                headings=['12% of new stock is tagged...', '...83% find a buyer...',
                          '...91% of tagged sales happen inside the 8 week window'],
                stack1=dict(label='2025 new stock', total_label='14,560', drill=1,
                            segments=[dict(name='Not tagged', value=12815, lines=['12,815', '(88%)']),
                                      dict(name='Tagged', value=1745, lines=['1,745', '(12%)'])]),
                stack2=dict(label='Outcomes for 2025 tagged stock', total_label='1,745', drill=0, loop=0,
                            segments=[dict(name='Sold', value=41), dict(name='Swapped', value=24),
                                      dict(name='Marked down', value=15), dict(name='Written off', value=17),
                                      dict(name='Other', value=3)]),
                hist=dict(bins=['0', '1', '2', '3', '4', '5', '6', '7', '8', '9', '10', '11', '12', '13', '14', '16', '19',
                                '22', '26', '33'],
                          counts=[34, 71, 96, 58, 41, 27, 19, 14, 11, 6, 5, 3, 2, 2, 1, 1, 1, 1, 1, 1],
                          left_title='Tagged items by weeks on shelf', right_title='Cumulative % of tagged items sold',
                          x_title='Weeks on shelf', marker=8, marker_pct=91,
                          box1='Sales keep coming in over many weeks', box2='91% of tagged items sell in 8 weeks or less'),
                banner='A shorter shelf window is a trade-off, since a long tail of tagged items still sells after week eight')

    # ------------------------------------------------------------------ like 20: build-up, total, divider, compare
    L[20] = _sp(EX, 'step_compare', title='Hub B clears stock faster', subtitle='Mean days before sale',
                y_title='Mean days of stock in the network before sale, last 12 months',
                steps=[dict(label='Mean days at hub A before quality check', value=2.15),
                       dict(label='Mean days at hub A from check to dispatch', value=5.30),
                       dict(label='Mean days at hub B before sale', value=1.85)],
                total=dict(label='Mean days for stock sent to hub B and sold'),
                compare=dict(label='Mean days at hub A for stock kept there', value=9.42),
                callout=dict(text='Hub B turns stock over in about a third of the time hub A needs', targets=[2, 'compare']),
                ring=2, format=dict(decimals=2),
                banner='Should more stock go to hub B early, so hub A frees shelf space for new lines?')

    # ------------------------------------------------------------------ like 22: likert panels with hand loops
    L[22] = _sp(EX, 'likert_panels', title='Most would support clearing hire scooters off the pavements', subtitle='Answers by area',
                head_size=14.5, q_size=11, val_size=10, ax_size=11, leg_size=10,
                top_note='Answers come from an open web poll, so keen users may be over-represented. Repeat entries deleted.',
                panels=['Whole borough', 'East side', 'West side'],
                questions=['Q: I would support clearing all hire scooters off the pavements no matter where they end up.',
                           'Q: I would support clearing hire scooters if they are stored, not scrapped, or only broken ones go.',
                           'Q: If asked, I would let the council put a scooter parking bay outside my home.'],
                answers=['Strongly against', 'Against', 'Neutral', 'In favour', 'Strongly in favour', 'N/A'],
                values=[[[24, 19, 15, 25, 16, 1], [6, 9, 14, 42, 28, 1], [12, 17, 24, 31, 14, 2]],
                        [[29, 21, 12, 22, 14, 2], [5, 7, 11, 45, 31, 1], [16, 15, 21, 30, 16, 2]],
                        [[19, 25, 17, 20, 17, 2], [9, 5, 16, 38, 30, 2], [10, 20, 19, 27, 22, 2]]],
                rings=[dict(panel=p, question=q, **{'from': 3, 'to': 4}) for p in range(3) for q in (1, 2)],
                axis_title='% respondents')

    # ------------------------------------------------------------------ like 32 and 33: P&L bridges
    legend = ['Yearly building costs', 'Yearly staff costs', 'Yearly power and supplies costs', 'Shared overhead costs']
    L[32] = _sp(EX, 'pnl_bridge', title='Visit fees and board grants pay for the clinic hub', subtitle='Yearly P&L, $ million', bleed=True,
                chart_label='P&L per year ($ million)', legend=legend,
                cost=dict(name='Costs', segments=[17, 36, 19, 7]),
                steps=[dict(name='Clinic as a hub (visit fees)', value=58, extra=58),
                       dict(name='Clinic as a hub (shared costs)', value=9, extra=9),
                       dict(name='Health board lifts clinic budget', value=63, extra=27),
                       dict(name='One-off board grant', value=15)],
                surplus=dict(name='Surplus', value=84),
                rows=[dict(label='How the model works',
                           texts=['', 'Local clinic group runs the hub and patients pay a small fee per visit',
                                  'Clinic group shares rooms and staff with partner sites at a lower cost',
                                  'Health board grows its budget to pay running and building costs',
                                  'Board makes a single grant paid from the sale of old land', '']),
                      dict(label='Input ranges',
                           texts=['', 'Visit fee as share of pay (%): 1.5% to 2.5%',
                                  'Saving on buildings (%): 8% to 15%; on staff (%): 3% to 6%',
                                  'Rise in board budget (%): 0.6% to 1.1%', '', ''])])
    L[33] = _sp(EX, 'pnl_bridge', title='Patient groups and a sponsored app also pay for clinics', subtitle='Yearly P&L, $ million', bleed=True,
                chart_label='P&L per year ($ million)', legend=legend,
                cost=dict(name='Costs', segments=[23, 34, 6, 18]),
                steps=[dict(name='Sponsored health app', value=6, extra=2),
                       dict(name='Health board lifts clinic budget', value=47, extra=47),
                       dict(name='One-off board grant', value=18, extra=3),
                       dict(name='Patient groups chip in', value=29, extra=29)],
                surplus=dict(name='Surplus', value=31),
                rows=[dict(label='How the model works',
                           texts=['', 'Patients across the area use a sponsored app and the income goes to clinics with no hub yet',
                                  'Board raises its yearly budget to fund staff and buildings',
                                  'Board gives a one-time grant from the sale of old sites',
                                  'Local patient groups help run the hub and pay through member fees and gifts', '']),
                      dict(label='Input ranges',
                           texts=['', 'App sessions per patient each year: 40 to 75',
                                  'Rise in board budget (%): 1.2% to 1.8%', '',
                                  'Member spend on the hub (%): 0.2% to 0.5%', ''])])

    # ------------------------------------------------------------------ like 35: full bleed staircase with discs
    L[35] = _sp(EX, 'era_steps', title='Market size keeps growing', subtitle='Market size, $ billion', bleed=True,
                categories=["'%02d" % y for y in range(1, 22)] + ["'22E"],
                values=[71, 78, 87, 99, 114, 121, 119, 116, 123, 138, 149, 161, 156, 141, 158, 181, 199, 206, 215, 237,
                        239, 248],
                format=dict(prefix='$', suffix='B', decimals=0), val_size=8.5, year_size=8.5, era_y=34, top_gap=50,
                era_size=13, est_size=12,
                eras=[dict(name='Early growth', **{'from': 0, 'to': 4}), dict(name='Wider reach', **{'from': 5, 'to': 11}),
                      dict(name='Slump', **{'from': 12, 'to': 13}), dict(name='Asia boom', **{'from': 14, 'to': 18}),
                      dict(name='Reset', **{'from': 19, 'to': 20})],
                estimate=21, estimate_label='New phase',
                stats=[dict(title="'01 - '22E CAGR", rows=[dict(big='+7%')]),
                       dict(title="'21 - '22E YoY", dark=True, rows=[dict(big='+4%', note='Current exch. rate'),
                                                                      dict(big='+3%', note='Constant exch. rate')])])

    # ------------------------------------------------------------------ like 37: sorted bars by era with discs
    L[37] = _sp(EX, 'sorted_bars_by_era', title='Growth stays split by brand',
                subtitle='Sales growth of selected brands by era, %', heading='Sales growth of selected brands by era',
                bar_fill=0.9, disc_scale=1.0, wave='split',
                eras=[dict(name='Early expansion and wider reach', period='1993-2006', values=_lumpy(39, 11, 17, 5), market=6),
                      dict(name='Downturn', period='2007-2008', values=_lumpy(16, 22, 13, 9, seed=2), market=-6),
                      dict(name='Asia boom', period='2009-2013', values=_lumpy(42, 5, 21, 4, seed=3), market=12),
                      dict(name='Reset', period='2014-2015', values=_lumpy(23, 17, 10, 8, seed=4), market=-3),
                      dict(name='New phase', period='2015-2016E', values=_lumpy(30, 12, 12, 5, seed=5), market=4)],
                pos_label='Positive growth', neg_label='Negative growth', winners_label='% winners',
                market_label='Global market growth')

    # ------------------------------------------------------------------ like 38: era columns with brush arrows
    L[38] = _sp(EX, 'era_columns', title='Margins held in every era', subtitle='Operating margin of selected brands, %',
                heading='Operating margin of selected brands by era',
                categories=[str(y) for y in range(2004, 2021)] + ['2021E'],
                values=[14, 12, 9, 10, 12, 14, 15, 17, 16, 13, 16, 19, 21, 20, 17, 16, 17, 20],
                lit=[0, 2, 7, 9, 12, 16, 17], arrows=[[2, 7], [7, 9], [9, 12], [12, 16]], arrow_room=70,
                eras=[dict(name='Early growth and wider reach', **{'from': 0, 'to': 7}),
                      dict(name='Downturn', **{'from': 8, 'to': 9}),
                      dict(name='Asia boom', **{'from': 10, 'to': 14}),
                      dict(name='Reset and new phase', **{'from': 15, 'to': 17})],
                format=dict(suffix='%', decimals=0))

    # ------------------------------------------------------------------ like 39: two sorted panels tied by a band
    lneg = [-0.4, -0.9, -1.3, -1.8, -2.2, -2.5, -3.1, -3.4, -3.9, -4.6, -5.0, -5.5, -6.2, -6.8, -7.5, -8.1, -9.0, -10.4,
            -11.6, -13.2, -15.1, -19.4]
    rneg = [-0.1, -0.1, -0.2, -0.3, -0.3, -0.4, -0.5, -0.6, -0.8, -0.9, -1.0, -1.2, -1.3, -1.4, -1.6, -1.7, -1.9,
            -2.1, -2.4, -2.6, -2.9, -3.2, -3.6, -4.9]
    L[39] = _sp(EX, 'winners_link', title='Only sales winners gain profit', subtitle='Change by brand', link_size=19,
                left=dict(title='Sales change', subtitle='(selected brands | 2015-2019E yearly growth)',
                          values=_sorted_spread(38, 21.5, 0.6, 1.7, 0.4) + lneg),
                right=dict(title='Profit change', subtitle='(sales winners | 2015-2019E change in points)',
                           values=[10.6, 3.9, 3.1, 2.6, 2.0, 1.7, 1.3, 1.1, 0.8, 0.6, 0.5, 0.3, 0.2, 0.1] + rneg),
                link_text='Sales winners only', winners_label='% winners', pos_label='Positive change',
                neg_label='Negative change')

    # ------------------------------------------------------------------ like 45: columns on a strip of shares
    L[45] = _sp(EX, 'strip_columns', title='Highest risk tasks hold $3.1 trillion in pay',
                subtitle='Hours on tasks that tools in use today can automate, %',
                categories=['Coach', 'Judge', 'Negotiate', 'Field repair', 'Record entry', 'Sort and route', 'Line assembly'],
                values=[6, 13, 23, 31, 57, 72, 86], shares=[10, 11, 18, 13, 14, 19, 15], strip_h=44,
                tag=['Based on tools', 'in use today'],
                strip_label='Hours spent across all roles', strip_unit='%',
                row=dict(label='Total pay in the region, 2025', unit='$ billion',
                         values=[645, 1080, 958, 432, 1120, 874, 691], format=dict(decimals=0)),
                highlight={'from': 4, 'text': 'Highest risk tasks', 'stats': [dict(big='48%', small='of pay'),
                                                                              dict(big='$3.1 trillion', small='in pay')]},
                format=dict(decimals=0))

    # ------------------------------------------------------------------ like 50: cascading bars and a full height panel
    L[50] = _sp(EX, 'cascade_panels', title='A top exporter of metal', subtitle='Output and exports by country, kt',
                pill_legend='Share of total exports', legend_pill='xx%',
                left_title=[[('Grade A and B metal output by country,', True)], [('metal content,', True), (' kt, 2025', False)]],
                right_title=[[('Grade A metal exports by country,', True)], [('metal content,', True), (' kt, 2025', False)]],
                rows=[dict(name='Country A', left=915, right=18), dict(name='Country B', left=362, right=None),
                      dict(name='Country C', left=241, right=36), dict(name='Country D', left=156, right=131),
                      dict(name='Country E', left=104, right=88), dict(name='Others', left=597, right=255)],
                pills=['3%', '0%', '7%', '25%', '17%', '48%'], highlight=3, total_name='Total', format=dict(decimals=0),
                side_panel=dict(bleed=True, page_x=0.72, size=12,
                                bullets=[dict(text='Country D ships enough refined grade A metal to cover', big='25%',
                                              after='of all traded volume worldwide'),
                                         'Most of its shipments now land at ports in the north and west',
                                         'Country A and Country B mostly turn out the cheaper grade B form']))

    # ------------------------------------------------------------------ like 51: stacked cost curve
    L[51] = _sp(EX, 'stacked_cost_curve', title='A carbon charge moves the curve up', subtitle='Cash cost incl. royalty, USD/t metal',
                legend=['2025 base', '2025 with carbon charge'], tags=['2025 Q3', 'Sensitivity view'],
                heading='Refined metal cost curve, base vs 80 USD/t carbon charge, 2025',
                unit='Cash cost incl. royalty, USD/t metal',
                x_title='Cumulative output', x_unit='Mt metal content', demand=2.5, y_step=2500, aspect=2.45, seams=True,
                notes=['Carbon charge applies a flat 80 USD/t CO2e price to yearly site emissions and to the average '
                       'footprint of the input material bought in. Only CO2 is counted',
                       'Regional trading schemes', 'The highest national tax is taken as the upper end'])
    import like_f2_misc as FM
    L[51]['items'] = FM._curve_items(n=230, seed=11, wmin=0.004, wvar=0.016,
                                     base=[(0.0, 4100), (0.06, 8600), (0.25, 11900), (0.6, 12800), (0.85, 15400),
                                           (0.95, 18800), (1.0, 24500)],
                                     add=[(0.0, 1900), (0.3, 3100), (0.62, 3900), (0.86, 4600), (0.95, 5800), (1.0, 8800)],
                                     first=[[0.11, -2900, -1700], [0.06, 1200, 2100], [0.03, 2600, 3900]])

    # ------------------------------------------------------------------ like 67: framed bridge and notes panel
    L[67] = _sp(EX, 'reduction_bridge', title='Savings cut 2040 water use', subtitle='Water demand, million m3',
                header='Region water demand, 2040, million m3', share_label='Share of baseline',
                start=dict(label='2040 "no action" outlook', value=540),
                steps=[dict(label='Households', value=95, share='52%', sub=18), dict(label='Farms', value=61, share='33%'),
                       dict(label='Public sites', value=22, share='46%'), dict(label='Plants', value=70, share='29%')],
                result=dict(label='2040 demand if every saving is made'),
                final=dict(label='2040 central "action" case', value=418),
                note=dict(text='Saving from switching homes to low-flow fittings, which the new rules should deliver'),
                bracket='Possible water demand cut by user group', format=dict(decimals=0),
                side_panel=dict(size=11, bullet_gap=5, section_gap=8, sections=[
                    dict(header='Key insights', lead='The biggest savings in each group come from',
                         bullets=[[('Households:', 1), (' ', 0), ('Smart meters', 1), (', low-flow ', 0), ('fittings', 1),
                                   (' and fixing ', 0), ('leaks in older homes', 1)],
                                  [('Farms:', 1), (' ', 0), ('Drip watering', 1), (', soil sensors and ', 0),
                                   ('timed pumping', 1), (' at night', 0)],
                                  [('Public sites:', 1), (' ', 0), ('Rain capture', 1), (', regular ', 0), ('leak checks', 1),
                                   (' and ', 0), ('dry planting', 1), (' in parks', 0)],
                                  [('Plants:', 1), (' ', 0), ('Water reuse', 1), (' in cooling, ', 0), ('closed loops', 1),
                                   (' and ', 0), ('better cleaning steps', 1)]]),
                    dict(header='Comments',
                         bullets=[[('Figures show what the methods can save in theory, part of which present rules '
                                    'already target', 0)],
                                  [('Costs cover only the methods themselves; they leave out rates, grants, training, '
                                    'admin and wider effects such as higher use when bills fall', 0)],
                                  [('Timing assumes all groups start in 2026 and reach full use by 2035', 0)]])]))
    return L
