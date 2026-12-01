"""F5 sample specs: LIKES (one per liked page, made-up words and numbers of the same length and count) and EXAMPLES
(one per kind, with other counts to show each kind takes new data)."""
S = 'Source: sample data to show the form'

LIKES = {}
EXAMPLES = {}

# ------------------------------------------------------------------------------------------------ 9 ecosystem
def _l(f, t, **k):
    return dict(k, **{'from': f, 'to': t})


LIKES[9] = dict(
    type='ecosystem', title='Food processors and agri-tech firms both reach the shopper',
    subtitle='Who takes part in the food supply web, and how they connect', source=S,
    nodes=[dict(id='coop', name='Farm co-ops\n& grower groups', note='land, harvest data', italic=True, col=0, row=0.46),
           dict(id='proc', name='Food processors', note='cold storage, packing lines & national retail contracts',
                italic=True, col=1, row=0),
           dict(id='tech', name='Agri-tech firms', note='low-cost sensors & fast field trials to lift crop yields',
                col=1, row=1),
           dict(id='reg', name='Regulators', note='checking food safety, setting water & land '
                'rules for growers', col=0, row=2),
           dict(id='lend', name='Lenders', note='seasonal credit, crop insurance, advice', col=1, row=2),
           dict(id='hub', name='Service hubs', note='seed banks & testing labs, field schools, shared machinery',
                col=2, row=2),
           dict(id='shop', name='Shopper', plain=True, col=2, row=0.53, w=0.75, h=0.69, align='r')],
    links=[_l('coop', 'proc', a=('r', 0.40), b=('l', 0.48), ma=7, mb=2.5),
           _l('coop', 'tech', a=('r', 0.67), b=('l', 0.47), ma=7, mb=2.5),
           _l('proc', 'tech', style='pair', dir='up'), _l('tech', 'lend', style='pair', dir='down'),
           _l('proc', 'shop', style='thin', a=('r', 0.54), b=('l', 0.2), ma=9, mb=8),
           _l('tech', 'shop', style='thin', a=('r', 0.55), b=('l', 0.81), ma=9, mb=8)],
    stubs=[dict(node='reg', side='t', frac=0.83, angle=-90, len=26.5, m=4.4),
           dict(node='reg', side='tr', angle=-35, len=27, m=5),
           dict(node='reg', side='r', frac=0.5, angle=0, len=27, m=4.4),
           dict(node='hub', side='l', frac=0.5, angle=180, len=26.5, m=3.5),
           dict(node='hub', side='tl', angle=-144, len=27, m=5),
           dict(node='hub', side='t', frac=0.16, angle=-90, len=26.5, m=4.4)],
    loops=[dict(node='proc', corner='tl'), dict(node='tech', corner='br')])

EXAMPLES['ecosystem'] = dict(
    type='ecosystem', title='Four players feed one buyer', subtitle='Players and links', source=S,
    nodes=[dict(id='a', name='Growers', note='land and crops', col=0, row=0),
           dict(id='b', name='Mills', note='milling and packing at scale', italic=True, col=1, row=0),
           dict(id='c', name='Traders', note='stock, credit and logistics', col=1, row=1),
           dict(id='d', name='Banks', note='working capital', col=0, row=1),
           dict(id='e', name='Retail buyer', plain=True, col=2, row=0.5, w=0.8, align='r')],
    links=[_l('a', 'b'), _l('b', 'c', style='pair'), _l('b', 'e', style='thin', b=('l', 0.3)),
           _l('c', 'e', style='thin', b=('l', 0.7)), _l('d', 'c', a=('r', 0.5), b=('l', 0.5))],
    stubs=[dict(node='d', side='t', frac=0.5, angle=-90, len=22)],
    loops=[dict(node='c', corner='br')])

# ------------------------------------------------------------------------------------------------ 10 funnel_steps
_q = ['Do you *plan* to sell to buyers in another country?', 'Have you *pitched* yet?',
      'Have you *closed* one export order?']
LIKES[10] = dict(
    type='funnel_steps', title='Brazil closes fewer export orders', subtitle='Share of makers at each step to a first export order',
    source=S, yes_word='Sim',
    groups=[dict(name='Brazil', flag=dict(type='diamond', colors=['229E45', 'F8E509', '2B49A3']),
                 steps=[dict(label=_q[0], value=91), dict(label=_q[1], value=76, big=True),
                        dict(label=_q[2], value=52, big=True)]),
            dict(name='Japan', flag=dict(type='disc', colors=['F2F2F2', 'BC002D']),
                 steps=[dict(label=_q[0], value=98), dict(label=_q[1], value=81), dict(label=_q[2], value=60)]),
            dict(name='All other markets', flag=dict(type='globe', color='404040'),
                 steps=[dict(label=_q[0], value=94), dict(label=_q[1], value=79), dict(label=_q[2], value=55)])],
    legend=dict(yes='Yes', no='NO', ratio='planning/ pitched and pitched/ closed ratio'))

EXAMPLES['funnel_steps'] = dict(
    type='funnel_steps', title='Fewer trials turn into orders', subtitle='', source=S, yes_word='Yes',
    groups=[dict(name='North', flag=dict(type='tri_h', colors=['000000', 'DD0000', 'FFCE00']),
                 steps=[dict(label='*Aware* of the brand?', value=88), dict(label='Ever *tried* it?', value=61, big=True),
                        dict(label='*Bought* it twice?', value=40), dict(label='*Bought* it every month?', value=22, big=True)]),
            dict(name='South', steps=[dict(label='*Aware* of the brand?', value=92), dict(label='Ever *tried* it?', value=70),
                                      dict(label='*Bought* it twice?', value=51),
                                      dict(label='*Bought* it every month?', value=33)])],
    legend=dict(yes='Yes', no='No', ratio='step ratio'))

# ------------------------------------------------------------------------------------------------ 14 value_chain
LIKES[14] = dict(
    type='value_chain', title='Sublet rents nearly match first lets', subtitle='Office space market by tier, rent a year',
    source=S,
    columns=[dict(name='Freehold market', color='2D2D2D', tint='E8E8E8', ring='595959', value='$1.5B',
                  value_label='Rent roll by market tier', box_line='2D2D2D', strip='2D2D2D',
                  actors=[dict(name='Freeholder', icon='building', lines=[
                      'Body that holds the land titles for the district and runs the title register', 'Bound by:',
                      ['City Land Charter between the land office and the freeholder',
                       '"Use Deed" between the freeholder and the Ministry of Works'],
                      'Ground rent set by the Ministry of Works with a ceiling on yearly changes'])]),
             dict(name='Primary lease market', color='03512D', tint='DFE9E4', ring='03512D', value='$2.4B',
                  value_color='0B6B3F', box_line='03512D', box_fill='E9F0EC',
                  actors=[dict(name='Lease agents', icon='globe', lines=[
                      'Firms that grant new leases to occupiers (end tenants or sub-letters)', '', 'Bound by:',
                      ['Land Office Agent Licence Deed (ALD)', 'Agent-Freeholder Deed (AFD) with the title holder'],
                      '', 'Rents set freely by agents with no ceiling on increases'])]),
             dict(name='Sublet market', color='3EAD91', tint='E6F4F1', ring='3EAD91', value='$2.2B',
                  value_color='3EAD91', box_line='3EAD91', box_fill='E6F4F1',
                  actors=[dict(name='Sub-letters', icon='people', h=0.54, lines=[
                      'Firms that hold leased floor space and/or re-let it to occupiers at a margin', '',
                      'No formal rules or oversight; rent set freely by sub-letters with no ceiling on rises']),
                          dict(name='Occupiers', icon='bag', lines=[
                              'Shops and offices that take floor space to trade, store goods and serve their own '
                              'clients'])])],
    flows=[dict(at=0.495, label=['Rent: $1.5B', 'Rent/sq m: $6.90'], color='262626', **{'from': 0, 'to': 1}),
           dict(at=0.31, label=['Rent: $0.3B', 'Rent/sq m: $9.60'], **{'from': 1, 'to': 2}),
           dict(at=0.74, label=['Rent: $0.6B', 'Rent/sq m: $12.10'], note='First lets', **{'from': 1, 'to': 2}),
           dict(at=0.95, label=['Rent: $1.5B', 'Rent/sq m: $16.40'], note='Re-lets', **{'from': 1, 'to': 2})],
    down=[dict(col=2, label=['Rent: $2.2B', 'Rent/sq m: $1,240'])])

EXAMPLES['value_chain'] = dict(
    type='value_chain', title='Two tiers carry the value', subtitle='', source=S,
    columns=[dict(name='Makers', color='2D2D2D', tint='E8E8E8', ring='595959', value='$0.8B',
                  actors=[dict(name='Plants', icon='building', lines=['Six plants make the base product', 'Ruled by:',
                                                                      ['Plant licence', 'Safety code']])]),
             dict(name='Buyers', color='3EAD91', tint='E6F4F1', value='$1.1B',
                  actors=[dict(name='Shops', icon='bag', lines=['Shops sell to the public with free pricing'])])],
    flows=[dict(at=0.5, label=['Revenue: $0.8B'], **{'from': 0, 'to': 1})])
