"""custom_example_dumbbell.py - a worked example of a NEW chart kind (types/custom_charts.md).

A dumbbell chart: one row per item, a dot for the start value and a dot for the end value, joined by a line, with the
change printed at the right. It is not in the library: it is built from the same primitives, colours and text rules.

    python scripts/gen/extra_make.py --kinds scripts/gen/custom_example_dumbbell.py --example dumbbell --out <temp>/d.json
    python scripts/gen/extra_make.py --kinds scripts/gen/custom_example_dumbbell.py <temp>/d.json --out <temp>/d.pptx --render

Copy this file to a temp folder, rename the kind, and change draw_dumbbell to draw the new chart.
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import common as C                                     # noqa: E402  the shared primitives
from extra_kinds import st, pen, fmt, vgrid, MAIN, MAIN_D, ACCENT, GREY, LIGHT   # noqa: E402  library style


def draw_dumbbell(job, spec):
    """rows: [{name, start, end}], labels: [start label, end label], format: {prefix, suffix, decimals}."""
    rows, f = spec['rows'], spec.get('format', {'decimals': 0})
    s, sb, sg = st(job), st(job, bold=True), st(job, color=GREY)
    lo = min(min(r['start'], r['end']) for r in rows)
    hi = max(max(r['start'], r['end']) for r in rows)
    ticks = C.nice_ticks(min(0, lo), hi)                       # the library's tick rule
    namew = max(C.text_width(r['name'], s) for r in rows) + 12
    plot = (namew, 40, job.w_pt - namew - 70, job.h_pt - 62)   # room for the legend above, axis below, change at right
    x, y, w, h = plot
    sc = C.Scale(ticks[0], ticks[-1], x, x + w)
    vgrid(job, plot, sc, ticks, sg, f)
    pitch = h / len(rows)
    dot = min(pitch * 0.42, 11)
    start_c, end_c = MAIN, ACCENT
    for i, r in enumerate(rows):
        cy = y + pitch * (i + 0.5)
        x0, x1 = sc(r['start']), sc(r['end'])
        C.text(job, r['name'], x - 8, cy, s, align='r', valign='middle', key='name')
        C.line(job, [(x0, cy), (x1, cy)], pen(MAIN_D, 2.0), 'link')
        C.oval(job, (x0 - dot / 2, cy - dot / 2, dot, dot), start_c, 'start')
        C.oval(job, (x1 - dot / 2, cy - dot / 2, dot, dot), end_c, 'end')
        d = r['end'] - r['start']
        C.text(job, ('+' if d > 0 else '') + fmt(d, f), x + w + 14, cy, sb, align='l', valign='middle', key='chg')
    a, b = spec.get('labels', ['Start', 'End'])
    C.legend(job, x, y - 26, [dict(name=a, color=start_c), dict(name=b, color=end_c)], s, marker='circle', direction='row')
    C.text(job, 'Change', x + w + 14, y - 14, sg, align='l', valign='baseline', key='chg_head')


DRAW = {'dumbbell': draw_dumbbell}
EXAMPLES = {'dumbbell': dict(
    title='Margins widened at four of five units', subtitle='EBITDA margin, %, FY22 and FY25',
    source='Source: sample data to show the form', labels=['FY22', 'FY25'], format=dict(suffix='%', decimals=0),
    rows=[dict(name='Unit A', start=12, end=19), dict(name='Unit B', start=18, end=22),
          dict(name='Unit C', start=9, end=15), dict(name='Unit D', start=21, end=17),
          dict(name='Unit E', start=14, end=20)])}
