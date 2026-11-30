"""Family F4: Tables, grids and matrices. Rebuilt kinds that copy the form of each liked page.

DRAW: {kind: draw(job, spec)}  EXAMPLES: {kind: sample spec}  LIKES: {like number: spec with type}.
Round 1: every kind rebuilt from the liked page itself. Drawing code lives in like_f4_a.py, like_f4_b.py, like_f4_c.py
(helpers in like_f4_util.py); the sample data is in like_f4_data.py. All words and numbers are made up.
"""
import copy

import extra_kinds as K     # noqa: F401
import extra_kinds3 as K3   # noqa: F401
import common as C          # noqa: F401
import like_f4_a as FA
import like_f4_b as FB
import like_f4_c as FC
from like_f4_data import LIKES, VARIANTS
from like_f4_data2 import LIKES2, VARIANTS2

LIKES = dict(LIKES)
LIKES.update(LIKES2)
VARIANTS = dict(VARIANTS, **VARIANTS2)

_KINDS = {
    'bump_chart': (FA, 'draw_bump_chart'),                    # like 5
    'trend_line_table': (FA, 'draw_trend_line_table'),        # like 6
    'check_table': (FA, 'draw_check_table'),                  # like 12
    'quartile_heat_table': (FA, 'draw_quartile_heat_table'),  # like 13
    'rank_table': (FA, 'draw_rank_table'),                    # like 23
    'pyramid_table': (FB, 'draw_pyramid_table'),              # like 24
    'icon_matrix': (FB, 'draw_icon_matrix'),                  # like 42
    'bubble_grid': (FB, 'draw_bubble_grid'),                  # like 46
    'element_tile_grid': (FB, 'draw_element_tile_grid'),      # like 48
    'dot_timeline': (FB, 'draw_dot_timeline'),                # like 55
    'nested_circles': (FC, 'draw_nested_circles'),            # like 63
    'heat_grid': (FC, 'draw_heat_grid'),                      # like 64
    'barrier_matrix': (FC, 'draw_barrier_matrix'),            # like 69
    'bar_table': (FC, 'draw_bar_table'),                      # like 70
}
DRAW = {k: getattr(m, f) for k, (m, f) in _KINDS.items() if hasattr(m, f)}

EXAMPLES = {}
for _n, _sp in sorted(LIKES.items()):
    _t = _sp['type']
    if _t in DRAW and _t not in EXAMPLES:
        EXAMPLES[_t] = {k: copy.deepcopy(v) for k, v in _sp.items() if k != 'type'}
for _t, _sp in VARIANTS.items():          # other counts of rows / columns, to prove each kind takes new data
    if _t in DRAW:
        EXAMPLES[_t] = {k: copy.deepcopy(v) for k, v in _sp.items() if k != 'type'}
LIKES = {n: sp for n, sp in LIKES.items() if sp['type'] in DRAW}
