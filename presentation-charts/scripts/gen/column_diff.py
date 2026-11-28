"""src/gen/column_diff.py - the reference tool difference arrows on column charts, drawn from the data alone.

The reference tool has two difference annotations between two bars A (left) and B (right). The data says which kind the chart has
(options.arrows.kinds: 'bracket' or 'vertical'), the pen (bracket_arrow / series / arrow_shaft, colour arrows.colors)
and the printed difference as an annotation string ('-56%', '153%', '+2.2M' / '(+15%)'). The pair of bars is found from
the number: it is B - A, A - B, or the change in % of A (or of B), computed from the bars' values (or their printed
top labels) and rounded to the label's decimals. Pairs in the same cluster come first, then the pair the label is
anchored near, then the closest pair.

bracket (150, 252; 9 brackets, all within 0.05 pt):
  leg A from (cx_A, top_A - 4) up to the level, across to cx_B, down to (cx_B, top_B - 4), where top is the top of the
  bar's value label (or of the bar when it has none); level = min(start A, end B) - 15.96. Arrowhead: a triangle 4 w
  long and 4 w wide (w = pen width), its tip 1 w below the leg end. Label centred between the legs, baseline 0.524 em
  above the level.
vertical (level difference, 275): a dashed line at A's top from A's right edge to the arrow x, a dashed line at B's top
  from B's right edge to the arrow x, an arrow from A's level to B's level (tip on B's level, head 4 w), the label block
  left-aligned 3.11 pt right of the arrow, centred on the arrow's middle. The arrow x is B's right edge + 13.5 pt (the
  gallery's four arrows sit 9.6-16.8 pt right of B: hand-dragged; 13.5 is their mean).
"""
import re, math
import common as C

LEG_GAP = 4.0
LEVEL_UP = 15.96
LEVEL_X = 13.5
_NUM = re.compile(r'[-+−]?\d[\d,]*(?:\.\d+)?')


def _nums(lines):
    out = []
    for l in lines or []:
        for m in _NUM.finditer((l or '').replace('−', '-')):
            s = m.group(0)
            try:
                v = float(s.replace(',', ''))
            except ValueError:
                continue
            dec = len(s.split('.')[1]) if '.' in s else 0
            out.append((v, dec, '%' in l[m.end():m.end() + 2]))
    return out


def _bar_value(ch, G, i):
    st = G['stacks'][i]
    vals = []
    s = (ch.get('stacks') or [])[i] if i < len(ch.get('stacks') or []) else None
    if s:
        v = sum((g.get('value') or 0.0) for g in s.get('segments') or [] if g.get('value') is not None)
        if any(g.get('value') is not None for g in s.get('segments') or []):
            vals.append(v)
    for r in (ch.get('labels') or {}).get('stack_top') or []:
        if r.get('target') == st['id'] and r.get('lines'):
            n = _nums(r['lines'])
            if n:
                vals.append(n[0][0])
    return vals


def _formulas(a, b):
    out = [b - a, a - b]
    if abs(a) > 1e-9:
        out.append((b - a) / abs(a) * 100.0)
    if abs(b) > 1e-9:
        out.append((a - b) / abs(b) * 100.0)
    return out


def _match(target, dec, va, vb):
    tol = 0.5 * 10 ** (-dec) + 1e-6
    for a in va:
        for b in vb:
            for f in _formulas(a, b):
                if abs(f - target) <= tol:
                    return True
    return False


def _label_top(job, G, ch, st, i):
    """top y of bar i's value label (as column.py draws it), else the bar top."""
    s = G['stacks'][i]
    x, y, w, h = s['rect']
    for r in (ch.get('labels') or {}).get('stack_top') or []:
        if r.get('target') == s['id'] and r.get('lines'):
            ls = C.label_style(r, st)
            gap = C.GM.total_origin_gap(ls.face, ls.size, 0)
            return y - gap - (len(r['lines']) - 1) * C.line_pitch(ls)
    return y


def pairs(job, G, ch, st, used):
    """[(record, i, j, kind)] for the annotations that are difference labels."""
    opt = (ch.get('options') or {}).get('arrows') or {}
    kinds = opt.get('kinds') or {}
    kind = 'bracket' if kinds.get('bracket') else ('vertical' if kinds.get('vertical') else None)
    if not kind or len(G['stacks']) < 2:
        return []
    n_max = int(opt.get('count') or 0) or 99
    grp = {}
    for gi, g in enumerate(G['groups']):
        for i in g:
            grp[i] = gi
    vals = [_bar_value(ch, G, i) for i in range(len(G['stacks']))]
    ids = {s['id']: k for k, s in enumerate(G['stacks'])}
    out, taken = [], set()
    recs = [r for role in ('annotation', 'free', 'axis_title') for r in (ch.get('labels') or {}).get(role) or []]
    for r in recs:
        if len(out) >= n_max or id(r) in used:
            continue
        ns = _nums(r.get('lines'))
        if not ns or len(r['lines']) > 2 or any(re.search(r'[A-Za-z]{3,}', l) for l in r['lines']):
            continue
        near = ids.get((r.get('anchor') or {}).get('near_stack'))
        cands = []
        for i in range(len(G['stacks'])):
            for j in range(i + 1, len(G['stacks'])):
                if kind == 'vertical' and (j != i + 1 or grp.get(i) != grp.get(j)):
                    continue
                if (i, j) in taken or not vals[i] or not vals[j]:
                    continue
                if any(_match(v, d, vals[i], vals[j]) for v, d, _ in ns):
                    same = grp.get(i) == grp.get(j)
                    cands.append(((0 if same else 1), (0 if near in (i, j) else 1), j - i, i, j))
        if not cands:
            continue
        c = min(cands)
        taken.add((c[3], c[4]))
        out.append((r, c[3], c[4], kind))
    return out


def _pen(ch, opt):
    col = ((opt.get('colors') or [None])[0] or '').upper()
    best = None
    for p in ch.get('pens') or []:
        if p.get('role') in ('bracket_arrow', 'series', 'arrow_shaft') and (not col or (p.get('color') or '').upper() == col):
            best = p
            if p.get('role') in ('bracket_arrow', 'arrow_shaft'):
                break
    if best is None:
        return dict(color=col or '000000', width_pt=1.5, dash='solid')
    return dict(color=best.get('color') or '000000', width_pt=float(best.get('width_pt') or 1.5), dash='solid')


def _head(job, x, y_end, w, color, down=True):
    sgn = 1.0 if down else -1.0
    tip = y_end + sgn * w
    base = tip - sgn * 4 * w
    C.path(job, [dict(pts=[[x - 2 * w, base], [x, tip], [x + 2 * w, base]], closed=True)], color, key='diffhead')


def draw(job, G, ch, st, used):
    found = pairs(job, G, ch, st, used)
    if not found:
        return []
    opt = (ch.get('options') or {}).get('arrows') or {}
    p = _pen(ch, opt)
    w = p['width_pt']
    dm = next((q for q in ch.get('pens') or [] if q.get('role') == 'dashed_mark'), None)
    for r, i, j, kind in found:
        A, B = G['stacks'][i], G['stacks'][j]
        s_ = C.label_style(r, st)
        if kind == 'bracket':
            ya = _label_top(job, G, ch, st, i) - LEG_GAP
            yb = _label_top(job, G, ch, st, j) - LEG_GAP
            lvl = min(ya, yb) - LEVEL_UP
            C.line(job, [(A['cx'], ya), (A['cx'], lvl), (B['cx'], lvl), (B['cx'], yb)], p, 'diff')
            _head(job, B['cx'], yb, w, p['color'], down=True)
            base = lvl - 0.524 * s_.size
            for k, l in enumerate(reversed(r['lines'])):
                C.text(job, l, (A['cx'] + B['cx']) / 2 + s_.size / 6, base - k * C.line_pitch(s_), s_, align='c', valign='baseline', key='diff')
        else:
            ya, yb = A['rect'][1], B['rect'][1]
            xr = B['rect'][0] + B['rect'][2]
            xa = xr + LEVEL_X
            pd = dict(color=(dm or {}).get('color') or '000000', width_pt=float((dm or {}).get('width_pt') or 0.75),
                      dash=(dm or {}).get('dash') or 'dash', cap=0)
            pd['dash_pattern'] = (dm or {}).get('dash_pattern') or ([3.0, 1.0] if pd['dash'] == 'dash' else None)
            C.line(job, [(A['rect'][0] + A['rect'][2], ya), (xa, ya)], pd, 'difflvl')
            C.line(job, [(xr, yb), (xa, yb)], pd, 'difflvl')
            down = yb > ya
            C.line(job, [(xa, ya), (xa, yb - (w if down else -w))], p, 'diff')
            _head(job, xa, yb - (w if down else -w), w, p['color'], down=down)
            lp = C.line_pitch(s_)
            n = len(r['lines'])
            ym = (ya + yb) / 2
            x0 = xa + 3.11
            wmax = max(C.text_width(l, s_) for l in r['lines'])
            for k, l in enumerate(r['lines']):
                C.text_lines(job, [l], x0 + s_.size / 6 + wmax / 2, ym - (n - 1) * lp / 2 + k * lp, s_, align='c', valign='middle', key='diff')
        used.add(id(r))
    return found
