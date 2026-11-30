"""src/gen/layout_fit.py - learn the constants of layout.py from all 290 gallery slides (ADR-0021).

    python src/gen/layout_fit.py            # fit on every sub-chart, write src/gen/layout_params.py

Model (per chart group g = gallery | column | bar | frame | line | gantt | pie, per edge e = L T R B), ADR-0021:
    inset_e = max(template_e x box side, need_e + margin_e)
    need_e  = intercept[type, or group when the type has < MIN_TYPE charts][e] + sum_i coef[g][e][i] * feature_i
The features are the measured furniture extents of layout.furniture() (pt, from the gen_data record only). need is fitted
(Huber IRLS, delta 3 pt, coefficients clipped to [0, 1.6], ridge prior at 1.0) on the room the furniture really takes:
the true inset minus the measured white space between the box edge and the outermost ink (layout_truth.ink_slack).
Then per type (or group) the template fraction (0 or a layout.TEMPLATES value) and the margin (0..80 pt, 0.5 pt grid)
that minimise the capped L1 error of the inset. Gap ratio per type: median of (median gap / median bar).
The truth (layout_truth.py) is read here only; layout.py never reads it.
"""
import os, sys, json, statistics, collections
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
if HERE not in sys.path:
    sys.path.insert(0, HERE)
import layout as LY  # noqa: E402
import layout_truth as LT  # noqa: E402

MIN_TYPE = 6
LOSS_CAP = float(os.environ.get("LAYOUT_LOSS_CAP", 80))
GRID = os.environ.get("LAYOUT_GRID") == "1"
PRIOR_W = 0.15      # weight of the coefficient prior (per unit deviation, in pt-equivalent residual / 10 pt feature)
OUT = os.path.join(HERE, 'layout_params.py')
# default template fractions the fit may choose per type and edge: 0 (fill) or a gallery template's value
FRAC_CANDIDATES = {e: sorted({0.0} | {v[e] for v in LY.TEMPLATES.values()} |
                             (set(round(0.01 * i, 3) for i in range(26)) if GRID else set())) for e in LY.EDGES}


def rows(T=None):
    """[(slide, k, type, group, truth insets {e: pt}, features {name: pt})]."""
    T = T if T is not None else LT.all_truth()
    out = []
    for n, k, tr, g, page in T:
        bw, bh = tr['box']
        x0, y0, x1, y1 = tr['plot']
        ins = {'L': x0, 'T': y0, 'R': bw - x1, 'B': bh - y1}
        sl = tr.get('slack') or {e: 0.0 for e in LY.EDGES}
        need = {e: max(0.0, ins[e] - sl[e]) for e in LY.EDGES}
        out.append(dict(slide=n, k=k, type=tr['type'], group=LY.group_of(tr['type']), ins=ins, need=need, slack=sl,
                        f=LY.furniture(g), truth=tr, chart=g))
    return out


def fit_edge(R, e, types, w=None):
    """fit the need model of one (group, edge) on rows R (weights w, 0 = ignore).
    IRLS with Huber weights (delta 3 pt) and a ridge prior pulling each coefficient to 1.0; coefficients clipped to
    [0, 1.6]. Returns (coef {feat: c}, icpt_type {t: v}, icpt_group v)."""
    w = np.ones(len(R)) if w is None else np.asarray(w, float)
    feats = sorted({k for r, wi in zip(R, w) if wi > 0 for k, v in LY.edge_features(r['f'], e).items() if v})
    feats = [k for k in feats if sum(1 for r, wi in zip(R, w) if wi > 0 and r['f'].get(k)) >= 2]
    tl = [t for t in types if sum(1 for r, wi in zip(R, w) if wi > 0 and r['type'] == t) >= MIN_TYPE]
    y = np.array([r['need'][e] for r in R])
    Xf = np.array([[r['f'].get(k, 0.0) for k in feats] for r in R]) if feats else np.zeros((len(R), 0))
    idx = np.array([tl.index(r['type']) if r['type'] in tl else len(tl) for r in R])
    nI = len(tl) + 1
    XI = np.zeros((len(R), nI)); XI[np.arange(len(R)), idx] = 1.0
    X = np.hstack([XI, Xf])
    nF = len(feats)
    scale = np.maximum(1.0, np.median(np.abs(Xf[w > 0]), axis=0)) if nF and (w > 0).any() else np.ones(nF)
    lam = (PRIOR_W * scale / 10.0) ** 2 * max(1.0, float((w > 0).sum()))
    prior_t = np.concatenate([np.zeros(nI), np.ones(nF)])
    Lam = np.diag(np.concatenate([np.full(nI, 1e-6), lam]))
    p = np.concatenate([np.full(nI, float(np.median(y[w > 0])) if (w > 0).any() else 4.0), np.ones(nF)])
    for _ in range(12):
        r = X @ p - y
        hw = w * np.minimum(1.0, 3.0 / np.maximum(1e-9, np.abs(r)))
        A = X.T @ (hw[:, None] * X) + Lam
        b = X.T @ (hw * y) + Lam @ prior_t
        try:
            p = np.linalg.solve(A, b)
        except np.linalg.LinAlgError:
            p = np.linalg.lstsq(A, b, rcond=None)[0]
        p[nI:] = np.clip(p[nI:], 0.0, 1.6)
        # re-solve the intercepts with the clipped coefficients
        for i in range(nI):
            m = (idx == i) & (hw > 0)
            if m.any():
                rr = y[m] - (Xf[m] @ p[nI:] if nF else 0.0)
                p[i] = float(np.sum(hw[m] * rr) / np.sum(hw[m]))
    coef = {k: round(float(c), 4) for k, c in zip(feats, p[nI:])}
    icpt_t = {t: round(float(p[i]), 3) for i, t in enumerate(tl)}
    rest = [(r, wi) for r, wi, i in zip(R, w, idx) if i == len(tl) and wi > 0]
    icpt_g = round(float(p[len(tl)]), 3) if rest else (round(float(np.median(list(icpt_t.values()))), 3)
                                                        if icpt_t else 4.0)
    return coef, icpt_t, icpt_g


def _need_pred(R, e, coef, it, ig):
    out = []
    for r in R:
        v = it.get(r['type'], ig) + sum(c * r['f'].get(k, 0.0) for k, c in coef.items())
        out.append(v)
    return np.array(out)


def _dim(r, e):
    return r['truth']['box'][0] if e in 'LR' else r['truth']['box'][1]


def _loss(err):
    return float(np.sum(np.minimum(np.abs(err), LOSS_CAP)))


def choose_frac(R, e, needv):
    """best default template fraction for rows R on edge e: argmin of the truncated L1 error of max(frac x side, need)."""
    y = np.array([r['ins'][e] for r in R]); d = np.array([_dim(r, e) for r in R])
    best = (None, 1e18)
    for fr in FRAC_CANDIDATES[e]:
        pred = np.maximum(fr * d, needv)
        l = _loss(pred - y)
        if l < best[1] - 1e-9:
            best = (fr, l)
    return best[0]


def gaps(Rall):
    """gap ratio (gap / bar) per type, from charts without cluster breaks; and the cluster gap of clustered charts."""
    by = collections.defaultdict(list)
    cl = []
    for r in Rall:
        sl = sorted([s for s in r['truth']['slots'] if s])
        if len(sl) < 2 or r['type'] in LY.WIDTH_TYPES or r['type'] == 'gantt':
            continue
        gs = [sl[i + 1][0] - (sl[i][0] + sl[i][1]) for i in range(len(sl) - 1)]
        bar = statistics.median([s[1] for s in sl])
        brk = (r['chart'].get('options') or {}).get('gap_columns')
        if brk and r['type'] in LY.CLUSTER_TYPES:
            pos = [g for g in gs if g > 0.2]
            if pos:
                cl.append(statistics.median(pos) / bar)
            continue
        by[r['type']].append(statistics.median(gs) / bar)
    allv = [x for v in by.values() for x in v]
    out = {t: round(statistics.median(v), 3) for t, v in by.items() if len(v) >= 3}
    for g, ts in LY.GROUPS.items():
        v = [x for t in ts for x in by.get(t, [])]
        if v:
            out['group:' + g] = round(statistics.median(v), 3)
    out['_all'] = round(statistics.median(allv), 3)
    for t in LY.WIDTH_TYPES:
        out[t] = 0.0
    return out, (round(statistics.median(cl), 3) if cl else 0.6)


SLACK_GRID = [0.5 * i for i in range(0, 161)]


def choose_margin(R, e, needv):
    """(template fraction, margin) for rows R on edge e minimising the capped L1 error of max(frac x side, need + m)."""
    y = np.array([r['ins'][e] for r in R]); d = np.array([_dim(r, e) for r in R])
    best = (0.0, 0.0, 1e18)
    for fr in FRAC_CANDIDATES[e]:
        for m in SLACK_GRID:
            l = _loss(np.maximum(fr * d, needv + m) - y)
            if l < best[2] - 1e-9:
                best = (fr, m, l)
    return best[0], best[1]


def fit(Rall):
    """need model on the room the furniture really takes (inset - author white space, measured per chart), then the
    template fraction and margin per type (or group) that minimise the error of max(template, need + margin)."""
    gp, cg = gaps(Rall)
    P = {'coef': {}, 'icpt_type': {}, 'icpt_group': {}, 'frac_type': {}, 'frac_group': {}, 'slack_type': {},
         'slack_group': {}, 'gap': gp, 'cluster_gap': cg}
    for g in LY.GROUPS:
        R = [r for r in Rall if r['group'] == g]
        if not R:
            continue
        types = sorted({r['type'] for r in R})
        big = [t for t in types if sum(1 for r in R if r['type'] == t) >= MIN_TYPE]
        for k in ('coef', 'icpt_group', 'frac_group', 'slack_group'):
            P[k][g] = {}
        for e in LY.EDGES:
            coef, it, ig = fit_edge(R, e, types)
            nv = _need_pred(R, e, coef, it, ig)
            fg, mg = choose_margin(R, e, nv)
            P['coef'][g][e] = coef
            P['icpt_group'][g][e] = ig
            P['frac_group'][g][e] = fg
            P['slack_group'][g][e] = mg
            for t, v in it.items():
                P['icpt_type'].setdefault(t, {})[e] = v
            for t in big:
                ix = [i for i, r in enumerate(R) if r['type'] == t]
                ft, mt = choose_margin([R[i] for i in ix], e, nv[ix])
                P['frac_type'].setdefault(t, {})[e] = ft
                P['slack_type'].setdefault(t, {})[e] = mt
    return P


def write(P, n):
    s = ('"""src/gen/layout_params.py - GENERATED by layout_fit.py from %d gallery sub-charts. Do not edit by hand.\n'
         'Read by layout.py (ADR-0021)."""\nPARAMS = %s\n') % (n, json.dumps(P, indent=1, sort_keys=True))
    open(OUT, 'w', encoding='utf-8').write(s)


if __name__ == '__main__':
    R = rows()
    P = fit(R)
    write(P, len(R))
    print('fitted on', len(R), 'sub-charts ->', OUT)
    for g, d in P['coef'].items():
        for e, c in d.items():
            print(g, e, 'icpt', P['icpt_group'][g][e], c)
    print('gap', P['gap'])
