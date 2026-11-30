"""Family F2: Column stories, bars and waterfalls. Rebuilt kinds that copy the form of each liked page.

DRAW: {kind: draw(job, spec)}  EXAMPLES: {kind: sample spec}  LIKES: {like number: spec with type}.
The drawing code lives in like_f2_cols.py (column stories and waterfalls), like_f2_bars.py (bar panels) and
like_f2_misc.py (histogram, era columns, strips, cost curve); like_f2_util.py holds the shared helpers and
like_f2_likes.py the LIKES specs. All numbers and words in LIKES are new, made up to show the form only.
"""
import copy
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
if HERE not in sys.path:
    sys.path.insert(0, HERE)
import extra_kinds as K     # noqa: F401,E402
import extra_kinds3 as K3   # noqa: F401,E402
import common as C          # noqa: F401,E402
import like_f2_cols as FC   # noqa: E402

DRAW, EXAMPLES = {}, {}
_MODS = [FC]
try:
    import like_f2_bars as FB   # noqa: E402
    _MODS.append(FB)
except ImportError:
    FB = None
try:
    import like_f2_misc as FM   # noqa: E402
    _MODS.append(FM)
except ImportError:
    FM = None
for _m in _MODS:
    DRAW.update(_m.DRAW)
    EXAMPLES.update(_m.EXAMPLES)

import like_f2_likes as FL  # noqa: E402
LIKES = FL.make(EXAMPLES)


def _like(kind, **over):
    sp = copy.deepcopy(EXAMPLES[kind])
    sp.update(over)
    sp['type'] = kind
    return sp


for _n, _k in {2: 'uplift_pairs', 15: 'bridge_factors', 20: 'step_compare', 32: 'pnl_bridge', 67: 'reduction_bridge',
               19: 'drill_histogram', 35: 'era_steps', 38: 'era_columns', 45: 'strip_columns',
               51: 'stacked_cost_curve', 22: 'likert_panels', 37: 'sorted_bars_by_era', 39: 'winners_link',
               50: 'cascade_panels', 33: 'pnl_bridge'}.items():
    if _n not in LIKES and _k in EXAMPLES:
        LIKES[_n] = _like(_k)
