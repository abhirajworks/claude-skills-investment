"""src/gen/bar_mekko_given_test.py - DIAGNOSTIC only, never part of Generate and never imported by bar_mekko.py.

Answers one question: how many bar_mekko slides would pass the picture test if the plot frame were exactly the
gallery's (the layout the author dragged in the original charting tool)?  It runs picture_test in-process with bar_mekko.user_layout
and layout.compute patched to return the gallery layout table (bar_mekko_layouts.py, measured offline by
bar_mekko_calib.py from the original specs).  The result shows how much of the failure is the frame (not in the user's
data) and how much is the builder's own rules.

Usage (same phases as picture_test):  python src/gen/bar_mekko_given_test.py --phase build|render|score
It overwrites proto/gen/bar_mekko.pptx and gen_results/bar_mekko.json, so re-run the honest picture_test afterwards.
"""
import os, sys, json
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import common as C                       # noqa: E402
import layout as LY                      # noqa: E402
import bar_mekko as B                    # noqa: E402
import bar_mekko_layouts as T            # noqa: E402

KEY = {}
for n in range(1, 291):
    p = os.path.join(C.GEN_DATA, 'slide%03d.json' % n)
    if not os.path.exists(p):
        continue
    for k, ch in enumerate(json.load(open(p, encoding='utf-8')).get('charts', [])):
        if ch.get('chart_type') in B.TYPES and (n, k) in T.LAYOUTS:
            KEY[(json.dumps(ch['placement_emu']), len(ch.get('stacks') or []), ch['chart_type'])] = (n, k)


def _entry(chart):
    k = KEY.get((json.dumps(chart.get('placement_emu')), len(chart.get('stacks') or []), chart.get('chart_type')))
    return T.LAYOUTS.get(k) if k else None


_orig_compute = LY.compute


def compute(chart, page=None, box_pt=None, params=None):
    lo = _orig_compute(chart, page, box_pt, params)
    e = _entry(chart)
    if e:
        x0, yt, x1, yb = e['plot']
        lo.plot = (x0, yt, x1 - x0, yb - yt)
    return lo


def user_layout(job):
    e = _entry(job.chart)
    return {k: v for k, v in (e or {}).items() if k in B.GIVEN_KEYS}


LY.compute = compute
B.user_layout = user_layout

if __name__ == '__main__':
    import picture_test as PT
    sys.argv = [sys.argv[0], 'bar_mekko'] + sys.argv[1:]
    PT.main()
