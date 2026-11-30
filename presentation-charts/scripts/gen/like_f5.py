"""Family F5: Diagrams, flows and org charts. Rebuilt kinds that copy the form of each liked page.

DRAW: {kind: draw(job, spec)}  EXAMPLES: {kind: sample spec}  LIKES: {like number: spec with type}.
Round 1: every kind rebuilt from its liked page (helpers in like_f5_util.py, kinds in like_f5_k1..k4.py,
sample specs in like_f5_data*.py).
"""
import importlib
import os

import extra_kinds as K     # noqa: F401  helpers you may reuse (st, pen, fmt, hgrid, _proj, _draw_world ...)
import extra_kinds3 as K3   # noqa: F401
import common as C          # noqa: F401

_HERE = os.path.dirname(os.path.abspath(__file__))
DRAW, EXAMPLES, LIKES = {}, {}, {}
for _m in ('like_f5_k1', 'like_f5_k2', 'like_f5_k3', 'like_f5_k4'):
    if os.path.exists(os.path.join(_HERE, _m + '.py')):
        DRAW.update(importlib.import_module(_m).DRAW)
for _m in ('like_f5_data', 'like_f5_data2', 'like_f5_data3', 'like_f5_data4'):
    if os.path.exists(os.path.join(_HERE, _m + '.py')):
        _d = importlib.import_module(_m)
        LIKES.update({n: s for n, s in _d.LIKES.items() if s.get('type') in DRAW})
        EXAMPLES.update({k: s for k, s in _d.EXAMPLES.items() if k in DRAW})
