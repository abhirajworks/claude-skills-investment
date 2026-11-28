"""Small text helpers shared by the Stacks group (mosaic, bar_mosaic, stacked_column, stacked_column_100).

fmt_nz(v, fmt)        a value printed with the user's format, but a NON-ZERO value never prints as zero: the decimals grow
                      (up to 3) until it shows ('$0.5B', not '$0B'; critic r3 bar_mosaic F4).
boxes_hit(a, b, g)    two layout boxes (x0, y0, x1, y1) closer than g pt in both axes.
plan_cat_row(...)     NEW DATA category names under the columns, the gallery's way (critic r3, all four families):
                      every name flat and wrapped to its own column slot (at most 3 lines, words never broken), at the
                      label size or 1-2 pt smaller (never under 8 pt), ONE size for the whole row; when that does not fit,
                      every name turns -45 deg (the gallery's rotated row, 66 / 129), long names wrapped to 2 lines and
                      cut with an ellipsis at ROT_MAX; names of the widest columns are kept first, a name that would
                      touch a kept one is left out (the caller notes it) and its column keeps its room.
draw_rot(...)         one -45 deg block whose first line ENDS just right of the column centre, below y.
"""
import copy
import math
import common as _C

ROT_MAX = 100.0          # a -45 deg name longer than this wraps to 2 lines, then is cut with an ellipsis
MIN_PT = 8.0             # flat names are never set under 8 pt (critic r3 s100: 6.5 pt names unreadable)
FLAT_GAP = 4.0           # least gap between two flat names on one line
ROT_DX = 0.118           # x size: a rotated name ends this far right of the column centre (bar_mosaic 66, 129)
ROT_DY = {'ARIAL': 0.132}  # x size: below the reference y (other faces 0.16)


def fmt_nz(v, fmt=None):
    fmt = dict(fmt or {})
    s = _C.fmt_value(v, fmt)
    if not v:
        return s
    dec = int(fmt.get('decimals', 0) or 0)
    while dec < 3 and abs(round(abs(v), dec)) == 0:
        dec += 1
        fmt['decimals'] = dec
        s = _C.fmt_value(v, fmt)
    return s


def boxes_hit(a, b, gap=0.0):
    return a[0] < b[2] + gap and b[0] < a[2] + gap and a[1] < b[3] + gap and b[1] < a[3] + gap


def pitch(st):
    return _C.line_pitch(st)


def _wrap_words(text, st, width, max_lines):
    """wrap at spaces only; None when a word is wider than `width` or more than max_lines lines are needed."""
    words = text.split()
    if not words or max(_C.text_width(w, st) for w in words) > width:
        return None
    lines = _C.wrap(text, st, width)
    return lines if len(lines) <= max_lines else None


def ellipsis(t, st, wmax):
    t = t.strip()
    if _C.text_width(t, st) <= wmax:
        return t
    while len(t) > 1 and _C.text_width(t + '…', st) > wmax:
        t = t[:-1]
    return t.rstrip() + '…'


def plan_cat_row(names, centres, slots, st, widths=None, max_lines=3):
    """names[k] (str or None), centres[k] (x of column k), slots[k] (room for a flat name: column pitch), st (label
    style), widths[k] (column widths: wider columns keep their rotated name first). Returns
    dict(mode='flat'|'rot', st=style used, items=[(k, lines)], dropped=[k], band=height under the reference y)."""
    n = len(names)
    widths = widths or slots
    ks = [k for k in range(n) if names[k] and str(names[k]).strip()]
    sizes = [st.size]
    for d in (1.0, 2.0):
        if st.size - d >= MIN_PT - 1e-9:
            sizes.append(st.size - d)
    for sz in sizes:
        s2 = st.but(size=sz)
        lines = {}
        ok = True
        for k in ks:
            text = ' '.join(str(names[k]).split())
            w = _wrap_words(text, s2, max(4.0, slots[k] - FLAT_GAP), max_lines)
            if w is None:
                ok = False
                break
            lines[k] = w
        if not ok:
            continue
        # neighbours: line by line, at least FLAT_GAP apart
        order = sorted(ks, key=lambda k: centres[k])
        for a, b in zip(order, order[1:]):
            la, lb = lines[a], lines[b]
            for i in range(min(len(la), len(lb))):
                ra = centres[a] + _C.text_width(la[i], s2) / 2
                lb_ = centres[b] - _C.text_width(lb[i], s2) / 2
                if lb_ - ra < FLAT_GAP:
                    ok = False
                    break
            if not ok:
                break
        if ok:
            band = max([len(v) for v in lines.values()] or [1]) * pitch(s2)
            return dict(mode='flat', st=s2, items=[(k, lines[k]) for k in ks], dropped=[], band=band)
    # rotated -45 deg
    rst = copy.copy(st)
    p_ = pitch(rst)
    kept, items, dropped = [], {}, []
    for k in sorted(ks, key=lambda k: -widths[k]):
        text = ' '.join(str(names[k]).split())
        tries = [[text]]
        if _C.text_width(text, rst) > ROT_MAX and len(text.split()) > 1:
            two = _C.wrap(text, rst, ROT_MAX)
            if len(two) > 2:
                two = [two[0], ellipsis(' '.join(two[1:]), rst, ROT_MAX)]
            tries = [two, [ellipsis(text, rst, ROT_MAX)]]
        else:
            tries = [[ellipsis(text, rst, ROT_MAX)]]
        got = None
        for t in tries:
            nl_ = len(t)
            # lines of a -45 deg block step down-right: the LEFT name's line count sets the gap (1 pitch for one line,
            # +1.41 pitch per extra line)
            if all(abs(centres[k] - c2) >= p_ + p_ * ((nl_ if centres[k] < c2 else n2) - 1) / 0.7071 for c2, n2 in kept):
                got = t
                break
        if got:
            items[k] = got
        else:
            dropped.append(k)
        kept.append((centres[k], len(got) if got else 1))
    band = 0.0
    for k, t in items.items():
        band = max(band, max(_C.text_width(l, rst) for l in t) * 0.7071 + len(t) * p_ * 0.7071 + 0.3 * p_)
    return dict(mode='rot', st=rst, items=sorted(items.items()), dropped=sorted(dropped), band=band)


def draw_rot(job, lines, cx, y, st, key='cat'):
    """a -45 deg block under the reference y: line i ends ROT_DX x size right of the column centre, stepped down-right
    by one pitch per line (bar_mosaic's measured rotated row, 66 / 129)."""
    a = -45.0
    th = math.radians(a)
    c, sn = math.cos(th), math.sin(th)
    pad = _C.metrics(st)[0]
    asc = _C.metrics(st)[1]
    p_ = pitch(st)
    dy = ROT_DY.get((st.face or 'ARIAL').upper(), 0.16) * st.size
    out = []
    for i, s in enumerate(lines):
        if not s:
            continue
        ex = cx + ROT_DX * st.size + i * p_ * 0.7071
        ey = y + dy + i * p_ * 0.7071
        w = _C.text_width(s, st)
        ox, oy = ex - c * (pad + w), ey - sn * (pad + w)
        pen_x = ox + c * pad - sn * asc
        base = oy + sn * pad + c * asc
        out.append(_C.text(job, s, pen_x, base - asc, st, align='l', valign='top', angle=a, key=key))
    return out
