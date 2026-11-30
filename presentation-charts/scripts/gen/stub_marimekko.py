"""src/gen/stub_marimekko.py - STUB family builder that proves the framework end to end (not the marimekko family).

It wraps src/gen_marimekko.py (geometry only) and draws with src/gen/common.py: rects, white separators, segment
labels (B1 fit order), column totals, category labels and the y axis. The plot box comes from common.plot_area(),
which is not calibrated (blueprint 5.3: median 38 pt on 'layout computed'), so this stub is expected to FAIL most
elements; its job is to show that build -> one deck -> locked render -> score works.
The real marimekko family builder lives in src/gen/marimekko.py (written by its family builder, not here).
"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import common as C            # noqa: E402

FAMILY = 'stub_marimekko'
TYPES = {'marimekko'}


def build(prs, job):
    ch = job.chart
    st = job.font()
    stacks = ch.get('stacks') or []
    if not stacks:
        return
    # ---- furniture extents -> plot box
    va = ch.get('value_axis') or {}
    ticks = [(t['value'], t['text']) for t in va.get('ticks', []) if t.get('value') is not None]
    tick_st = C.label_style((C.labels_for(ch, 'axis_tick') or [None])[0], st)
    tot_rows = max([len(l['lines']) for l in C.labels_for(ch, 'stack_top')] or [0])
    cat_rows = max([len(l['lines']) for l in C.labels_for(ch, 'category')] or [0])
    side = C.labels_for(ch, 'side_column_cell')
    right = max([C.text_width(' '.join(l['lines']), C.label_style(l, st)) for l in side] or [0]) + (8 if side else 0)
    top_st = C.label_style((C.labels_for(ch, 'stack_top') or [None])[0], st)
    cat_st = C.label_style((C.labels_for(ch, 'category') or [None])[0], st)
    plot = C.plot_area(job, [t for _, t in ticks], tick_st, top_rows=tot_rows, bottom_rows=cat_rows, right_pt=right,
                       top_st=top_st, bottom_st=cat_st)
    # ---- geometry (B0 -> gen_marimekko)
    data = dict(stacks=[dict(label=s['id'], width=s.get('width'),
                             segments=[dict(series=g['series'],
                                            value=g['value'] if g.get('value') is not None else (g.get('share') or 0) * (s.get('width') or 1))
                                       for g in s['segments']]) for s in stacks])
    geo = C.GM.build_geometry(data, plot)
    sep = ch.get('style', {}).get('separator_width_pt') or C.separator_width(job.h_pt)
    white = dict(color='FFFFFF', width_pt=sep)
    for s, gs in zip(stacks, geo['stacks']):
        for g, gg in zip(s['segments'], gs['segments']):
            C.rect(job, gg['rect'], g.get('color') or C.series_color(ch, g['series']), g['id'])
        for gg in gs['segments'][:-1]:            # shared horizontal edges (segment tops below the stack top)
            x, y, w, h = gg['rect']
            C.line(job, [(x, y), (x + w, y)], white, 'sep')
    for a, b in zip(geo['stacks'], geo['stacks'][1:]):   # shared vertical edges between stacks
        x = b['rect'][0]
        C.line(job, [(x, plot[1]), (x, plot[1] + plot[3])], white, 'sep')
    # ---- labels (B1): segment (inside, else leader), totals, categories
    for s, gs in zip(stacks, geo['stacks']):
        for g, gg in zip(s['segments'], gs['segments']):
            recs = C.labels_for(ch, 'segment', g['id'])
            if recs:
                lst = C.label_style(recs[0], st)
                C.segment_label(job, gg['rect'], recs[0]['lines'], lst, fill=g.get('color'), key=g['id'])
        for rec in C.labels_for(ch, 'stack_top', s['id']):
            C.total_label(job, gs['rect'], rec['lines'], C.label_style(rec, st))
        for rec in C.labels_for(ch, 'category', s['id']):
            C.category_label(job, gs['rect'], rec['lines'], C.label_style(rec, st))
    # ---- y axis (pct marimekko: 0..100 over the plot height)
    if ticks:
        vmax = max(v for v, _ in ticks) or 1
        sc = C.Scale(0, vmax, plot[1] + plot[3], plot[1])
        ax = next((p for p in ch.get('pens', []) if p['role'] == 'axis'), None)
        C.value_axis(job, plot, sc, ticks, tick_st, axis_pen=ax)
