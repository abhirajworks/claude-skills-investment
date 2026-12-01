"""F5 sample specs, part 4: journey_matrix (28, 29), process_numbers (40), journey_line (41). Made-up words."""
S = 'Source: sample data to show the form'
LIKES = {}
EXAMPLES = {}

_STAGES = [dict(name='Awareness', icon='megaphone'), dict(name='Dialogue', icon='person'), dict(name='Choice', icon='head'),
           dict(name='Checkout', icon='cart'), dict(name='Repeat & rewards', icon='chart')]

LIKES[28] = dict(
    type='journey_matrix', title='Brand channels reach buyers from awareness to checkout', subtitle='Tools a brand can use at each step',
    source=S, stages=_STAGES, lanes=['Story ads', 'Brand channels', 'Click-to-store', 'Loyalty wallet', 'Trend tracker'],
    items=[dict(lane=0, text='*Lookalike push:* find new buyers who resemble fans', **{'from': 0, 'to': 0}),
           dict(lane=0, text='*Poll stickers:* invite viewers to vote and leave a reply', **{'from': 1, 'to': 1}),
           dict(lane=0, text='*Tap to buy:* checkout inside the story in two taps', **{'from': 2, 'to': 3}),
           dict(lane=1, text='*Creator tie-ups:* sponsored, brand-made clips', **{'from': 0, 'to': 0}),
           dict(lane=1, text='*Brand channel:* post updates fans can follow and share', **{'from': 1, 'to': 1}),
           dict(lane=2, text='*Store finder:* send viewers from a clip to the nearest branch, and back to the app '
                             'to reorder', **{'from': 2, 'to': 4}),
           dict(lane=3, text='*Card wallet:* holds points from shop and app in one place', **{'from': 2, 'to': 3}),
           dict(lane=3, text='*Birthday perks & points boosts*', **{'from': 4, 'to': 4}),
           dict(lane=4, text='*Search and viewing data* to show brands which clips land with which groups. Rising '
                             'tags, watch time, and share counts by city', **{'from': 1, 'to': 3})])

LIKES[29] = dict(
    type='journey_matrix', title='Event apps and podcasts run from awareness to repeat', subtitle='Content tools at each step',
    source=S, stages=_STAGES, lanes=['Morning news app', 'Live events', 'Podcast app', 'Game tie-ins', 'Smart TV'],
    items=[dict(lane=0, badge=0, text='*City Desk Studio/ Partner Newsrooms:* co-write and run sponsored, in-feed '
                                      'stories', **{'from': 0, 'to': 1}),
           dict(lane=1, text='*Event apps:* live concerts, sport and talk shows streamed with host and fan chat',
                **{'from': 0, 'to': 1}),
           dict(lane=1, text='Offer early tickets and pre-orders to viewers', **{'from': 2, 'to': 2}),
           dict(lane=2, text='*Podcast app:* host reads + audio ads for chosen audiences', **{'from': 0, 'to': 0}),
           dict(lane=3, badge=1, text='*Game tie-ins:* place brand items in hit games and shows, using players and '
                                      'storylines that suit each fan base', **{'from': 0, 'to': 1}),
           dict(lane=4, text='*Smart TV:* reach high-spend homes on the living-room screen, with shoppable ad breaks',
                **{'from': 0, 'to': 1})])

EXAMPLES['journey_matrix'] = dict(
    type='journey_matrix', title='Tools by step', subtitle='Coverage', source=S,
    stages=[dict(name='Find', icon='search'), dict(name='Choose', icon='compare'), dict(name='Pay', icon='cart')],
    lanes=['Search', 'Social', 'Wallet'],
    items=[dict(lane=0, text='*Paid search:* top slot', **{'from': 0, 'to': 0}),
           dict(lane=1, text='*Creators:* reviews and how-to clips', **{'from': 0, 'to': 1}),
           dict(lane=2, text='*One-tap pay*', **{'from': 2, 'to': 2})])

# ------------------------------------------------------------------------------------------------ 40 process_numbers
LIKES[40] = dict(
    type='process_numbers', title='Squads redesign each service', width=0.8, subtitle='How mixed squads shape and launch each service',
    source=S,
    groups=[dict(label='Service-by-service squads', **{'from': 0, 'to': 1}),
            dict(label='Ongoing squads', **{'from': 2, 'to': 2})],
    steps=[dict(num=1, title='Frame each service promise', kind='bullets', scene='desks',
                items=['*Survey* of staff and users', '*Shadowing* at front desks and call lines',
                       '*Lessons* from other sectors', '*Sketching* and *walk-through* maps of a visit', '*Mock-ups*']),
           dict(num=2, title='List the change needs', kind='stack', scene='board',
                items=['*Front desk* scripts and tone', '*Policy* changes', '*Staff* rota, training and tools',
                       '*Partner* duties and links', '*Workflow* redesign', '*Data* and systems']),
           dict(num=3, title='Set the release plan, build and launch', kind='flow', wide_last=True, scene='line',
                items=['*Release plan* and *launch rhythm* (fixed dates vs. on demand)', 'Weekly re-ranked *change lists*',
                       '*Two-week builds* and fixed/ on-demand *launches*'])],
    band='Squad operating model')

EXAMPLES['process_numbers'] = dict(
    type='process_numbers', title='Four steps to launch', subtitle='Approach', source=S,
    groups=[dict(label='Design', **{'from': 0, 'to': 1}), dict(label='Run', **{'from': 2, 'to': 3})],
    steps=[dict(num=1, title='Frame', kind='bullets', items=['*Goals*', '*Users*']),
           dict(num=2, title='Shape', kind='stack', items=['*Scope*', '*Rules*', '*Data*']),
           dict(num=3, title='Build', kind='stack', items=['*Code*', '*Tests*']),
           dict(num=4, title='Launch', kind='flow', items=['*Pilot*', '*Scale*'])],
    band='One team')

# ------------------------------------------------------------------------------------------------ 41 journey_line
LIKES[41] = dict(
    type='journey_line', title='Home insurance: price sites, then a broker over the phone', subtitle='One home insurance buyer, step by step',
    source=S, heading='Home insurance',
    stages=[dict(name='Learn', icon='search'), dict(name='Weigh up', icon='compare'), dict(name='Buy', icon='basket'),
            dict(name='Claim', icon='headset'), dict(name='Renew', icon='loop')],
    lanes=['Digital', 'In person'],
    path=[dict(x=0.17, y=1.36, a=-52), dict(x=0.87, y=0.37, a=0), dict(x=1.25, y=1.63, a=0), dict(x=1.94, y=0.635, a=0),
          dict(x=2.73, y=1.85, a=0), dict(x=4.04, y=0.38, a=0), dict(x=4.89, y=1.0, a=90), dict(x=4.27, y=1.63, a=160)],
    dots=[dict(seg=0, t=0.0, start=True, text='Sees a poster at the train station', pos='b', w=64, dx=-3),
          dict(seg=0, x=0.6, text='Spots the same offer on a news site', pos='l', w=38, dx=-3),
          dict(seg=0, x=0.79, text='Opens a price site to read about cover levels', pos='tl', w=82),
          dict(seg=1, x=1.09, text='Asks friends which insurer paid out fast', pos='r', w=54, dy=7),
          dict(seg=2, x=1.31, text='Told to call a broker for a second view first', pos='b', w=82, dx=12),
          dict(seg=2, x=1.63, text='Calls a broker to check terms', pos='r', w=38, dx=5, dy=10),
          dict(seg=2, x=1.81, text='Uses price sites to set online quotes against broker quotes', pos='tl', w=62, dx=4),
          dict(seg=3, x=2.22, text='Buys the policy over the phone', pos='r', w=110),
          dict(seg=4, x=3.25, text='Files a claim after a pipe bursts at home', pos='br', w=60, dx=6, dy=-6),
          dict(seg=4, x=3.35, text='Visits branch for help, long queue', pos='r', w=70),
          dict(seg=4, x=3.56, text='Uploads photos through the insurer app', pos='br', w=52, dx=7, dy=3),
          dict(seg=5, x=4.27, text='Gets an app note to accept payout and renew', pos='tr', w=68),
          dict(seg=6, t=1.0, text='Signs renewal at the branch with a loyalty discount', pos='br', w=86, dy=2)])

EXAMPLES['journey_line'] = dict(
    type='journey_line', title='Three channels in one path', subtitle='Buyer path', source=S,
    stages=[dict(name='Learn', icon='search'), dict(name='Try', icon='compare'), dict(name='Buy', icon='basket')],
    lanes=['App', 'Phone', 'Shop'],
    path=[dict(x=0.2, y=2.5, a=-60), dict(x=0.9, y=0.4, a=0), dict(x=1.6, y=1.5, a=0), dict(x=2.5, y=0.5, a=0)],
    dots=[dict(seg=0, t=0.0, start=True, text='Walks past the shop', pos='r'),
          dict(seg=0, t=1.0, text='Downloads the app', pos='t'),
          dict(seg=1, t=1.0, text='Calls for advice', pos='b'),
          dict(seg=2, t=1.0, text='Pays in the app', pos='l')])
