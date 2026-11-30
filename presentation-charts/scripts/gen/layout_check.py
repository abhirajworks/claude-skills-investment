"""src/gen/layout_check.py - score layout.py against the measured plot frames of the whole gallery (ADR-0021).

    python src/gen/layout_check.py [--cv K] [--json PATH] [--worst N]

For every sub-chart with a truth (layout_truth.py; 350 of the 351, slide 205 is a native table) it runs
layout.compute(gen_data chart) - which sees only the user-level record - and compares:
  * plot edges: |error| per edge L T R B in pt, and the worst edge per chart;
  * slots: worst |start| or |end| error over the stacks, with the computed plot ("slots") and with the true plot
    ("slots|plot", which isolates the slot and gap model from the plot model).
--cv K refits the constants K times, each time without a fold of slides (grouped by slide), and scores the held-out
fold: the honest generalisation error. Without --cv the shipped layout_params.py is scored (in-sample).
Exit code 0 always (this is a report; the pass bar lives in run_all_checks.py).
"""
import os, sys, json, argparse, statistics, collections

HERE = os.path.dirname(os.path.abspath(__file__))
if HERE not in sys.path:
    sys.path.insert(0, HERE)
import layout as LY  # noqa: E402
import layout_fit as LF  # noqa: E402


def _slot_err(pred, truth):
    m = 0.0
    k = 0
    for p, t in zip(pred, truth):
        if not t:
            continue
        m = max(m, abs(p[0] - t[0]), abs((p[0] + p[1]) - (t[0] + t[1])))
        k += 1
    return m if k else None


def score_row(r, P):
    ch_given = r['chart']                       # the record as extract_data wrote it (carries options.plot_area / bar_gap)
    ch = LY.strip_given(ch_given)               # what the model sees when the user sets nothing (ADR-0022)
    tr = r['truth']
    L = LY.compute(ch, params=P, box_pt=tr['box'])
    x, y, w, h = L.plot
    pe = {'L': x, 'T': y, 'R': tr['box'][0] - (x + w), 'B': tr['box'][1] - (y + h)}
    err = {e: pe[e] - r['ins'][e] for e in LY.EDGES}
    f = LY.furniture(ch)
    nerr = {e: LY.need(ch, e, f, P)[0] - r['need'][e] for e in LY.EDGES}
    out = dict(slide=r['slide'], k=r['k'], type=r['type'], group=r['group'], err=err,
               worst=max(abs(v) for v in err.values()), need_err=nerr,
               need_worst=max(abs(v) for v in nerr.values()),
               white_space=r['slack'])
    # ceiling of a one-word user option: the best plot_area template name for this chart
    best = out['worst']
    for name in LY.TEMPLATES:
        ch2 = dict(ch, options=dict(ch.get('options') or {}, plot_area=name))
        L2 = LY.compute(ch2, params=P, box_pt=tr['box'])
        x2, y2, w2, h2 = L2.plot
        pe2 = {'L': x2, 'T': y2, 'R': tr['box'][0] - (x2 + w2), 'B': tr['box'][1] - (y2 + h2)}
        best = min(best, max(abs(pe2[e] - r['ins'][e]) for e in LY.EDGES))
    out['worst_with_template'] = best
    if tr['slots'] and L.slots and len(L.slots) == len(tr['slots']):
        out['slots'] = _slot_err(L.slots, tr['slots'])
        x0, y0, x1, y1 = tr['plot']
        st, ex = (x0, x1 - x0) if L.orient == 'v' else (y0, y1 - y0)
        sl, _, _ = LY.compute_slots(ch, st, ex, P)
        out['slots_given_plot'] = _slot_err(sl, tr['slots'])
    # the given settings (user options) reproduce the original: plot used exactly, slots from the given bar_gap
    if LY.given_plot(ch_given) is not None:
        Lg = LY.compute(ch_given, params=P, box_pt=tr['box'])
        gx, gy, gw, gh = Lg.plot
        out['given_plot_err'] = max(abs(gx - tr['plot'][0]), abs(gy - tr['plot'][1]), abs(gx + gw - tr['plot'][2]),
                                    abs(gy + gh - tr['plot'][3]))
        if tr['slots'] and Lg.slots and len(Lg.slots) == len(tr['slots']):
            out['given_slots_err'] = _slot_err(Lg.slots, tr['slots'])
        if L.slots and Lg.slots:
            out['gap_err'] = abs(L.gap - Lg.gap)          # predicted gap vs given gap, pt
    return out


def score(R, P):
    return [score_row(r, P) for r in R]


def cv_scores(R, K):
    slides = sorted({r['slide'] for r in R})
    out = []
    for i in range(K):
        hold = set(slides[i::K])
        P = LF.fit([r for r in R if r['slide'] not in hold])
        out += score([r for r in R if r['slide'] in hold], P)
    return out


def q(v, p):
    v = sorted(v)
    if not v:
        return None
    i = min(len(v) - 1, max(0, int(round(p * (len(v) - 1)))))
    return v[i]


def table(S):
    by = collections.defaultdict(list)
    for s in S:
        by[s['type']].append(s)
    rows = []
    for t, L in sorted(by.items(), key=lambda kv: -len(kv[1])) + [('ALL', S)]:
        w = [s['worst'] for s in L]
        sl = [s['slots'] for s in L if s.get('slots') is not None]
        sg = [s['slots_given_plot'] for s in L if s.get('slots_given_plot') is not None]
        nw = [s['need_worst'] for s in L]
        ge = [s['gap_err'] for s in L if s.get('gap_err') is not None]
        rows.append(dict(type=t, n=len(L), worst_med=q(w, .5), worst_p90=q(w, .9), need_worst_med=q(nw, .5),
                         worst_tmpl_med=q([s['worst_with_template'] for s in L], .5),
                         **{'%s_med' % e: q([abs(s['err'][e]) for s in L], .5) for e in LY.EDGES},
                         within_5=sum(1 for x in w if x <= 5) / len(w), within_10=sum(1 for x in w if x <= 10) / len(w),
                         slots_med=q(sl, .5), slots_given_plot_med=q(sg, .5), gap_err_med=q(ge, .5),
                         given_slots_med=q([s['given_slots_err'] for s in L if s.get('given_slots_err') is not None], .5)))
    return rows


def fmt(rows):
    h = '%-27s %4s %8s %8s %6s %6s %6s %6s %6s %6s %7s %7s %7s %7s' % (
        'type', 'n', 'worst50', 'worst90', 'L50', 'T50', 'R50', 'B50', '<=5pt', '<=10pt', 'slot50', 'slot|pl', 'need50', 'w|tmpl') + ' %7s %7s' % ('gap50', 'giv_sl')
    out = [h]
    f = lambda v: '-' if v is None else '%.1f' % v  # noqa: E731
    for r in rows:
        out.append('%-27s %4d %8s %8s %6s %6s %6s %6s %5.0f%% %5.0f%% %7s %7s %7s %7s' % (
            r['type'], r['n'], f(r['worst_med']), f(r['worst_p90']), f(r['L_med']), f(r['T_med']), f(r['R_med']),
            f(r['B_med']), 100 * r['within_5'], 100 * r['within_10'], f(r['slots_med']), f(r['slots_given_plot_med']),
            f(r['need_worst_med']), f(r['worst_tmpl_med'])) + ' %7s %7s' % (f(r.get('gap_err_med')), f(r.get('given_slots_med'))))
    return '\n'.join(out)


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument('--cv', type=int, default=0)
    ap.add_argument('--json')
    ap.add_argument('--worst', type=int, default=0)
    a = ap.parse_args(argv)
    R = LF.rows()
    if a.cv:
        S = cv_scores(R, a.cv)
        print('layout.py, %d-fold cross-validated by slide (held-out error), pt' % a.cv)
    else:
        S = score(R, LY._params())
        print('layout.py with the shipped layout_params.py (in-sample), pt')
    rows = table(S)
    print(fmt(rows))
    if a.worst:
        for s in sorted(S, key=lambda s: -s['worst'])[:a.worst]:
            print(s['slide'], s['k'], s['type'], {e: round(v, 1) for e, v in s['err'].items()})
    if a.json:
        json.dump(dict(rows=rows, charts=S), open(a.json, 'w'), indent=1)
    return rows


if __name__ == '__main__':
    main()
