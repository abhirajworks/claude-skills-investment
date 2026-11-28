"""src/gen/waterfall_horizontal.py - the horizontal waterfall (type waterfall_horizontal), drawn by waterfall.build.

Steps run top to bottom in stack order (s0 at the top). Category labels sit right-aligned left of the value axis line,
centred on the bar; value labels: up/total bars at the bar end (+2.5 pt), down-step values (annotations) before the
bar start (-2.5 pt); segment labels centred inside. Measured on the gallery's one horizontal waterfall (slide 60):
plot top 0.0704 h, bottom 0.886 h, bar = 0.741 of the row pitch, value scale end 0.8986 w.
"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import common as C            # noqa: E402
import waterfall as WF        # noqa: E402
import waterfall_layout as WL  # noqa: E402
import layout as LY            # noqa: E402

H_TOP, H_BOT, H_RATIO, H_RIGHT = 0.0704, 0.886, 0.741, 0.8986
LEFT_MARGIN = 3.78
END_GAP = 2.5


def build(prs, job):
    ch = job.chart
    st = job.font()
    opts = ch.get('options') or {}
    P = WF.pens(ch)
    steps, seq = WF.model(ch)
    if not steps:
        return
    WF.assign_annotations(ch, steps)
    # a horizontal waterfall often reads bottom-up (s0 = the end bar at the top), so the step kinds in s0-first order
    # do not say which bars are 'down' bars: an annotation anchored to a stack labels that stack's bar start
    sid = {s['id']: s for s in steps}
    for a in (ch.get('labels') or {}).get('annotation', []):
        s = sid.get((a.get('anchor') or {}).get('near_stack'))
        if s is not None and not a.get('_used') and not s['below'] and WF.is_num((a.get('lines') or [''])[-1]):
            s['below'] = a
            a['_used'] = True
    lv = WF.run_levels(steps)
    W, H = job.w_pt, job.h_pt
    user = dict(ch.get('layout') or {})
    cats = {l.get('target'): l for l in (ch.get('labels') or {}).get('category', []) if l.get('target')}
    wcat = 0.0
    for r in cats.values():
        ls = C.label_style(r, st)
        wcat = max([wcat] + [C.text_width(t, ls) + ls.size / 6.0 for t in r.get('lines') or []])
    if user.get('plot_pt'):
        pl, ptop, pw, ph = user['plot_pt']
    else:
        # the plot frame comes from the shared layout (ADR-0022): the user's plot_area when given, else the prediction
        lay = LY.compute(ch, page=job.page, box_pt=(W, H))
        pl, ptop, pw, ph = lay.plot
    vmax = user.get('vmax') or max(l[1] for l in lv) or 1.0
    vmin = user.get('vmin', min(0.0, min(l[0] for l in lv)))
    pad = 0.0
    if vmin < 0:
        # negative levels (a down step across zero, a negative total): the zero line moves right of the plot's left edge;
        # leave room for the value labels that sit before a bar's start so they do not run into the category names
        for s_ in steps:
            for rec in (s_['below'], s_['top'] if s_['neg'] else None):
                if rec:
                    ls_ = C.label_style(rec, st)
                    # one em clear of the names, so '-1,900' never reads as part of 'Restructuring'
                    pad = max(pad, max(C.text_width(t, ls_) for t in rec.get('lines') or ['']) + END_GAP + ls_.size)
    X = C.Scale(vmin, vmax, pl + pad, pl + pw)
    x_axis = X(0.0)
    n = len(steps)
    rp = ph / n
    bh = rp * user.get('bar_ratio', 1.0 / (1.0 + max(0.0, LY.gap_ratio(ch))))
    sep = (P.get('separator') or {}).get('width_pt') or C.separator_width(H)
    white = dict(color='FFFFFF', width_pt=sep)
    for s, (lo, hi, run) in zip(steps, lv):
        y = ptop + s['i'] * rp + (rp - bh) / 2.0
        s['by'], s['bh'], s['cy'] = y, bh, y + bh / 2.0
        tot = sum(g['value'] or 0 for g in s['segs']) or 1.0
        base = lo
        for g in s['segs']:
            v = (g['value'] or 0) * (hi - lo) / tot
            a, b = X(base), X(base + v)
            g['rect'] = (min(a, b), y, abs(b - a), bh)
            base += v
            if g['rect'][2] < 1.0:                       # a hairline step is a coloured line
                C.line(job, [(g['rect'][0], y), (g['rect'][0], y + bh)], dict(color=g['color'], width_pt=max(g['rect'][2], 0.75)), 'hair')
            else:
                C.rect(job, g['rect'], g['color'], g['id'])
        s['x_lo'], s['x_hi'] = X(lo), X(hi)
    for s in steps:
        for g in s['segs']:
            x, y, w, h = g['rect']
            if w < 1.0:
                continue
            for e in ([(x, y), (x + w, y)], [(x, y + h), (x + w, y + h)], [(x, y), (x, y + h)], [(x + w, y), (x + w, y + h)]):
                C.line(job, e, white, 'sep')
    cp = P.get('connector')
    if cp and 'connectors' in opts:
        for a, b, l in zip(steps, steps[1:], lv):
            x = X(l[2])
            C.line(job, [(x, a['by'] + a['bh']), (x, b['by'])], cp, 'conn')
    ap = P.get('axis')
    if ap:
        C.line(job, [(x_axis, ptop), (x_axis, ptop + ph)], ap, 'axis')
    for s in steps:
        if s['top']:
            ls = C.label_style(s['top'], st)
            before = s['neg']                                  # a negative total bar: its value before the bar start
            for k, t in enumerate(s['top'].get('lines') or []):
                if before:
                    WF.put_r(job, t, s['x_lo'] - END_GAP, s['cy'] - _mid(ls), ls, 'below')
                else:
                    WF.put(job, t, s['x_hi'] + END_GAP, s['cy'] - _mid(ls), ls, 'end')
        if s['below']:
            ls = C.label_style(s['below'], st)
            for k, t in enumerate(s['below'].get('lines') or []):
                WF.put_r(job, t, s['x_lo'] - END_GAP, s['cy'] - _mid(ls), ls, 'below')
        for g in s['segs']:
            if g['label']:
                ls = C.label_style(g['label'], st)
                lines = g['label'].get('lines') or []
                x, y, w, h = g['rect']
                y0 = s['cy'] - _mid(ls) - (len(lines) - 1) * C.line_pitch(ls) / 2.0
                for k, t in enumerate(lines):
                    WF.put_c(job, t, x + w / 2.0, y0 + k * C.line_pitch(ls), ls, 'seg')
        r = cats.get(s['id'])
        if r:
            ls = C.label_style(r, st)
            lines = r.get('lines') or []
            y0 = s['cy'] - _mid(ls) - (len(lines) - 1) * C.line_pitch(ls) / 2.0
            for k, t in enumerate(lines):
                # advance right end = axis - one space - 0.35 pt (the reference tool right-aligns 'label ' with a trailing blank)
                WF.put_r(job, t, pl - C.text_width(' ', ls) - 0.35 - ls.size / 6.0, y0 + k * C.line_pitch(ls), ls, 'cat')
    for r in (ch.get('labels') or {}).get('axis_title', []):
        ls = C.label_style(r, st)
        for k, t in enumerate(r.get('lines') or []):
            WF.put_c(job, t, pl + pw / 2.0, ptop + ph + 10.5 + k * C.line_pitch(ls), ls, 'atitle')


def _mid(st):
    return C.metrics(st)[1] - C.VK.get(st.face.upper(), 0.35) * st.size
