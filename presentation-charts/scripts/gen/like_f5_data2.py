"""F5 sample specs, part 2: org_chart (11), team_of_teams (62), flow_hierarchy (72). Made-up words and numbers."""
S = 'Source: sample data to show the form'
LIKES = {}
EXAMPLES = {}


def _m(i, p, g=False):
    return dict(id=i, name='P*' if g else 'P', parent=p, style='mark_grey' if g else 'mark', w=0.42)


# ------------------------------------------------------------------------------------------------ 11 org_chart
def _m(i, p, g=False):
    return dict(id=i, name='S*' if g else 'S', parent=p, style='mark_grey' if g else 'mark', w=0.26)


LIKES[11] = dict(
    type='org_chart', title='Both options cut two levels between the MD and the stores',
    subtitle='Both options cut layers and make each store owner clear', source=S, divider=0.375, gap=0.08,
    headers=[dict(text='Today', span=(0.0, 0.345)), dict(text='Option A\n(own stores)', span=(0.373, 0.676)),
             dict(text='Option B\n(franchise stores)', span=(0.696, 1.0))],
    trees=[dict(span=(0.0, 0.335), nodes=[
        dict(id='a', name='MD', style='dark', w=2.3),
        dict(id='b', name='Deputy MD', style='dark', parent='a', stack=True),
        dict(id='c', name='Region director', style='dark', parent='b', stack=True,
             side=dict(name='+ 2 other region directors', style='dark', w=1.0, rows=2)),
        dict(id='d', name='District manager', style='mid', parent='c', w=1.1),
        dict(id='e', name='District manager', style='mid', parent='c', w=1.1,
             side=dict(name='+ 4 other district managers', style='mid', w=1.0))] +
        [dict(id='d%d' % k, name='Store mgr. (city)', style='light', small=True, parent='d', w=0.6) for k in range(3)] +
        [dict(id='e%d' % k, name='Store mgr. (town)', style='light', small=True, parent='e', w=0.6) for k in range(3)] +
        [dict(id='f', name='Ops lead (stores)', style='light', big=True, tier=3, at=0.12, w=0.85),
         dict(id='g', name='Visual merch lead', style='light', big=True, tier=3, w=0.85, gap_before=0.04)] +
        [dict(id='h%d' % k, name='Shift sup.', style='light', big=True, tier=4, w=0.78, kid_gap=0.03,
              **({'at': 0.12} if k == 0 else {'gap_before': 0.12})) for k in range(4)] +
        [_m('h%d%s' % (k, j), 'h%d' % k, j == 'z') for k in range(4) for j in 'xyz'],
        groups=[dict(nodes=['f', 'g', 'h0', 'h1', 'h2', 'h3'], x0=0.0, x1=0.322)], tier_gaps={3: 10, 4: 8, 5: 6}, center=False),
        dict(span=(0.375, 0.99), nodes=[
            dict(id='p', name='MD', style='dark', w=2.4),
            dict(id='q', name='Director of store operations', style='dashed', parent='p', stack=True),
            dict(id='r', name='Cluster operations director', style='dark', parent='q', w=2.1, pack=4,
                 side=dict(name='+ 6 other clusters', style='dark', w=1.05))] +
            [dict(id='r%d' % k, name='Store mgr.', style='mid', small=True, parent='r', w=0.48,
                  note=dict(text='Own-run stores', side='l', w=46) if k == 0 else None) for k in range(4)] +
            [dict(id='r4', name='Store mgr.', style='green', small=True, parent='r', w=0.62, gap_before=0.9,
                  note=dict(text='Franchise stores', side='r', w=46))] +
            [_m('r0%s' % j, 'r0', True) for j in 'xyz'] +
            [dict(id='j1', name='Floor coach (relief)', style='dashed', parent='r1', w=1.2, small=True,
                  note=dict(text='Backs up the busiest stores', w=74)),
             dict(id='t1', name='Shift sup.', style='light', big=True, parent='r2', w=0.8),
             dict(id='t2', name='Shift sup.', style='light', big=True, parent='r3', w=0.8)] +
            [_m('t1x', 't1'), _m('t2x', 't2'), _m('t2y', 't2')] +
            [_m('r4%d' % k, 'r4', k < 3) for k in range(6)] +
            [dict(id='j2', name='Floor coach (relief)', style='gdash', parent='r4', w=1.2, small=True,
                  note=dict(text='Backs up the busiest stores', w=110))],
            groups=[dict(under=['r0', 'r1', 'r2', 'r3']), dict(under=['r4'])])],
    banner='What changes: two fewer levels between the MD and the stores; more store managers so no one runs too many',
    legend=[dict(text='S: Stores trading'), dict(text='S*: Stores in refit or closing', grey=True)])

EXAMPLES['org_chart'] = dict(
    type='org_chart', title='One layer goes', subtitle='Old and new team set-up', source=S, divider=0.5,
    headers=[dict(text='Old', span=(0, 0.47)), dict(text='New', span=(0.53, 1))],
    trees=[dict(span=(0, 0.47), nodes=[dict(id='a', name='Head', style='dark', w=2),
                                       dict(id='b', name='Lead', style='mid', parent='a'),
                                       dict(id='c', name='Lead', style='mid', parent='a'),
                                       dict(id='b1', name='Analyst', style='light', parent='b'),
                                       dict(id='c1', name='Analyst', style='light', parent='c')]),
           dict(span=(0.53, 1), nodes=[dict(id='a', name='Head', style='dark', w=2),
                                       dict(id='b', name='New lead', style='dashed', parent='a', w=1.4)] +
                [dict(id='b%d' % k, name='Analyst', style='light', parent='b') for k in range(3)],
                groups=[dict(under=['b'])])],
    banner='One layer less, one more analyst', legend=[dict(text='Dashed: new role')])

# ------------------------------------------------------------------------------------------------ 62 team_of_teams
LIKES[62] = dict(
    type='team_of_teams', title='One desk runs the plant restart',
    subtitle='"Hub and spokes" with set roles, tasks and sign-off rights', source=S,
    top=['Group restart steering board', 'Restart command team'],
    side=dict(title='Joint control desk', label='Steer',
              bullets=['Fast sign-off rights', 'Daily stand-up rhythm', 'Hazard boards', 'Shift reports']),
    advisory=dict(title='Specialist panel', cols=2, bullets=['Engineering', 'Supplier/ market outlook', 'Safety',
                                                             'Unions']),
    teams=[dict(title='Restart scenarios', bullets=['Restart cases', 'Hazard maps']),
           dict(title='Big choices', bullets=['Set of options (incl. plant sales; this quarter, next year, later)',
                                              'Early warnings (trigger points)']),
           dict(title='Crew safety and output', bullets=['Site rules and checks', 'Shift briefings', 'Agency crews',
                                                         'Plant upkeep', 'Control systems and cyber cover',
                                                         'Union and regulator links', 'Crew morale + output']),
           dict(title='Parts and supply', bullets=['Vendor calls', 'Spare parts stock', 'Line restart and timing',
                                                   'Order planning', 'Haulage']),
           dict(title='Client contact and service', bullets=['Key client calls', 'Contract client updates',
                                                             'Site visit safety']),
           dict(title='Cash and balance sheet', bullets=['Weekly cash plan', 'Money owed in & out', 'Stock', 'Buying',
                                                         'Group structure', 'Debt terms/ new outside funding'])],
    phases=[dict(name='Scan', **{'from': 0, 'to': 0}), dict(name='Choose', **{'from': 1, 'to': 1}),
            dict(name='Run', **{'from': 2, 'to': 5})])

EXAMPLES['team_of_teams'] = dict(
    type='team_of_teams', title='Four teams report to one lead', subtitle='Team set-up', source=S,
    top=['Steering group'], side=dict(title='Programme office', bullets=['Plan', 'Risks'], label='Steer'),
    teams=[dict(title='Sales', bullets=['Pipeline', 'Pricing']), dict(title='Ops', bullets=['Plants', 'Freight']),
           dict(title='People', bullets=['Hiring']), dict(title='Finance', bullets=['Cash', 'Debt'])],
    phases=[dict(name='Plan', **{'from': 0, 'to': 1}), dict(name='Run', **{'from': 2, 'to': 3})])

# ------------------------------------------------------------------------------------------------ 72 flow_hierarchy
LIKES[72] = dict(
    type='flow_hierarchy', title='How the screening scheme works',
    subtitle='Who sets targets, who pays and who chooses', source=S,
    steps=[dict(name='Health ministry', style='cyan'),
           dict(name='Regional health trusts', style='navy', label='Set screening targets in law for ...'),
           dict(name='Screening providers', style='light', label='Pays clinics and outreach for ...', label_side='l'),
           dict(name='Patients', style='grey')],
    branch=dict(after=1, items=['Mobile screening fund', 'Clinic screening fund'], style='blue'),
    examples=dict(at=2, label='Such as', items=['Pharmacies', 'Family doctor practices', 'Mobile van operators',
                                                'Diagnostic labs', 'Large employers', 'Community groups']),
    last_links=[dict(dir='down', label='Run tests and checks for ...', side='l', w=62),
                dict(dir='both', label='Agree on slot, travel, etc.', side='r', w=46), dict(dir='up')],
    notes=['Pick which provider to see', 'Pick which test to take'])

EXAMPLES['flow_hierarchy'] = dict(
    type='flow_hierarchy', title='How the grant flows', subtitle='Process', source=S,
    steps=[dict(name='Ministry', style='cyan'), dict(name='Agency', style='navy', label='Sets rules for ...'),
           dict(name='Councils', style='light', label='Funds ...', label_side='l'),
           dict(name='Local firms', style='light', label='Hire ...'), dict(name='Residents', style='grey')],
    branch=dict(after=1, items=['Pilot fund', 'Main fund', 'Small grants']),
    examples=dict(at=2, label='Such as', items=['City councils', 'Town councils', 'Rural councils']),
    last_links=[dict(dir='down', label='Serve', side='l'), dict(dir='up', label='Rate', side='r')])
