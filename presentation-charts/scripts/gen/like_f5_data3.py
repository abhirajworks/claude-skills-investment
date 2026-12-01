"""F5 sample specs, part 3: impact_chain (16) and wheel (21). Made-up words and numbers."""
S = 'Source: sample data to show the form'
LIKES = {}
EXAMPLES = {}

_P1 = [('Monthly price', 34), ('Moved away', 27), ('Too busy', 22), ('Crowded at peak', 22), ('Injury/ health', 18),
       ('Lost interest', 15), ('Joined rival', 12), ('Few classes', 10), ('Other', 8), ('Rude staff', 6),
       ('Kit broken', 6), ('Parking', 4), ('Opening hours', 3), ('Locker issues', 1)]
LIKES[16] = dict(
    type='impact_chain', title='Keeping 1,900 more members',
    subtitle='Estimated effect of a member retention plan', source=S,
    assumptions=dict(title='Key inputs', rows=[dict(label='2024 club members', value='41,250'),
                                               dict(label='2024 % members leaving', value='18%'),
                                               dict(label='2024 members leaving', value='7,425')],
                     list_title='Club retention offers:',
                     items=[dict(tag=t, label=l) for t, l in (('i', 'Pause option'), ('ii', 'Off-peak price'),
                                                              ('iii', 'Free classes'), ('iv', 'Family plan'),
                                                              ('v', 'Personal coach'), ('vi', 'Club swap'),
                                                              ('vii', 'Waive join fee'))]),
    panels=[dict(tag='I', title='Stated reason for leaving the club', axis_label='% of members giving each reason',
                 kind='bars', max=40, step=10, format=dict(suffix='%'), note='Rough, but matches a sector poll',
                 items=[dict(name=n, value=v, grey=(n == 'Other')) for n, v in _P1]),
            dict(tag='II', title='Offer that would keep the member', axis_label='% of members naming each offer',
                 kind='tagged', max=60, step=20, format=dict(suffix='%'),
                 items=[dict(name='Would leave anyway', value=52, grey=True), dict(name='Off-peak price', value=16, tag='ii'),
                        dict(name='Other', value=11, grey=True), dict(name='Pause option', value=8, tag='i'),
                        dict(name='Club swap', value=6, tag='vi'), dict(name='Free classes', value=4, tag='iii'),
                        dict(name='Personal coach', value=2, tag='v'), dict(name='Family plan', value=2, tag='iv'),
                        dict(name='Waive join fee', value=1, tag='vii')]),
            dict(tag='III', title='Projected members kept', axis_label='Members kept a year', kind='waterfall', max=2500,
                 step=500, total='Total',
                 items=[dict(name='Off-peak price', value=760, tag='ii'), dict(name='Pause option', value=410, tag='i'),
                        dict(name='Club swap', value=285, tag='vi'), dict(name='Free classes', value=190, tag='iii'),
                        dict(name='Personal coach', value=120, tag='v'), dict(name='Family plan', value=95, tag='iv'),
                        dict(name='Waive join fee', value=40, tag='vii')])],
    logic=[dict(text='Reasons members leave (%)', tag='I'), dict(op='arrow'),
           dict(text='Offers that would make them stay (%)', tag='II'), dict(op='x'),
           dict(text='# members leaving', color='orange'), dict(op='='),
           dict(text='About 1,900 members "kept"', tag='III', result=True)])

EXAMPLES['impact_chain'] = dict(
    type='impact_chain', title='Two steps to the saving', subtitle='Estimated effect', source=S,
    panels=[dict(tag='I', title='Cost drivers', axis_label='% of cost', kind='bars', max=50, step=10,
                 format=dict(suffix='%'), items=[dict(name='Labour', value=42), dict(name='Energy', value=25),
                                                 dict(name='Other', value=12, grey=True), dict(name='Freight', value=9)]),
            dict(tag='II', title='Saving by lever', axis_label='$ k a year', kind='waterfall', max=800, step=200,
                 items=[dict(name='Shifts', value=310, tag='a'), dict(name='Lights', value=140, tag='b'),
                        dict(name='Routes', value=95, tag='c')])],
    logic=[dict(text='Cost share', tag='I'), dict(op='x'), dict(text='Lever effect', color='orange'), dict(op='='),
           dict(text='About $545k saved', tag='II', result=True)])

# ------------------------------------------------------------------------------------------------ 21 wheel
LIKES[21] = dict(
    type='wheel', title='Fast fixes and lasting fixes both keep homes dry',
    subtitle='Flood fixes for this season and for the years ahead', source=S, hub='drop',
    halves=[dict(name='Lasting fixes',
                 note='Lasting fixes that cut the source of street flooding need years of building work before they pay '
                      'back...',
                 segments=[dict(name='Green roofs and rain gardens', icon='leaf'),
                           dict(name='Resident flood drills', icon='cap'),
                           dict(name='Drain upkeep grants', icon='wrench')]),
            dict(name='Fast fixes',
                 note='...so the council also needs fast fixes this season that keep main roads open and homes dry '
                      'when storms hit',
                 segments=[dict(name='Pump out flooded streets', icon='pump'),
                           dict(name='Temporary homes and repairs', icon='house')])],
    callouts=[dict(text='Trains block leaders in flood drills', segment=1, slot='tr',
                   logo=dict(shape='shield', text='BW', color='1F4E79')),
              dict(text='Lends tools to clear blocked drains', segment=2, slot='r',
                   logo=dict(shape='square', text='DT', color='C55A11')),
              dict(text='Plants rain gardens at low cost', segment=0, slot='l',
                   logo=dict(shape='ring', text='GR', color='2E7D32')),
              dict(text='Pumps water off main roads overnight', segment=3, slot='bl',
                   logo=dict(shape='hex', text='RP', color='203864')),
              dict(text='Houses families until repairs end', segment=4, slot='br',
                   logo=dict(shape='circle', text='SH', color='2F75B5'))])

EXAMPLES['wheel'] = dict(
    type='wheel', title='Fixes now and later', subtitle='Levers', source=S,
    halves=[dict(name='Later', note='Slow but lasting', segments=[dict(name='Training', icon='cap'),
                                                                   dict(name='Tooling', icon='plus')]),
            dict(name='Now', note='Fast relief', segments=[dict(name='Overtime', icon='hand'),
                                                            dict(name='Agency staff', icon='person'),
                                                            dict(name='Triage', icon='loop')])],
    callouts=[dict(text='Vendor runs the course', segment=0, slot='l'),
              dict(text='Agency covers peaks', segment=3, slot='br')])
