"""src/gen/marimekko_nudge.py - push crowded category blocks apart along the category axis (Stacks group helper).

Model, fitted on the 289 unrotated category blocks of the gallery marimekkos (full specs, analysis only):
  * a block that fits its column (widest line <= column width) is FIXED at the column centre;
  * a block wider than its column is movable;
  * neighbouring blocks whose lines on the same row come closer than GAP are merged into a cluster; the cluster is
    packed tight (GAP between lines of one row) and anchored on its first fixed member, else centred on the mean of
    its members' column centres; repeat until no two clusters touch.
It reproduces 249 / 289 gallery blocks within 0.5 pt (no nudge at all: 245); the rest are author drags (whole-pt
shifts of 2 to 19 pt). Its main job is new data: no two category labels ever print into each other."""

GAP = 1.0


def _sep(a, b, gap):
    """least centre distance of blocks a, b: widest pair of lines on a shared row + gap (0 when no row is shared)."""
    need = 0.0
    for (ya, wa) in a['rows']:
        for (yb, wb) in b['rows']:
            if abs(ya - yb) < 2.0:
                need = max(need, wa / 2.0 + wb / 2.0 + gap)
    return need


def nudge(blocks, gap=GAP, lo=None, hi=None):
    """blocks: [{'nat': column centre, 'col': column width, 'rows': [(line top offset, line width), ...]}] in axis order.
    Returns the new centres. lo / hi: optional limits for the outermost line edges (the chart box)."""
    n = len(blocks)
    if n == 0:
        return []
    fixed = [max(w for _, w in b['rows']) <= b['col'] for b in blocks]
    cl = [[i] for i in range(n)]

    def place(c):
        rel = [0.0]
        for a, b in zip(c, c[1:]):
            rel.append(rel[-1] + _sep(blocks[a], blocks[b], gap))
        fx = [i for i in c if fixed[i]]
        if fx:
            start = blocks[fx[0]]['nat'] - rel[c.index(fx[0])]
        else:
            start = sum(blocks[i]['nat'] for i in c) / len(c) - sum(rel) / len(c)
        return [start + r for r in rel]

    for _ in range(4 * n + 4):
        pos = [place(c) for c in cl]
        merged = False
        for k in range(len(cl) - 1):
            if pos[k + 1][0] - pos[k][-1] < _sep(blocks[cl[k][-1]], blocks[cl[k + 1][0]], gap) - 1e-6:
                cl[k] = cl[k] + cl[k + 1]
                del cl[k + 1]
                merged = True
                break
        if not merged:
            break
    out = []
    for c in cl:
        out += place(c)
    # keep the outermost blocks inside the limits (shift the whole row of blocks, never squeeze)
    if lo is not None and out:
        over = lo - (out[0] - max(w for _, w in blocks[0]['rows']) / 2.0)
        if over > 0:
            out = [x + over for x in out]
    if hi is not None and out:
        over = (out[-1] + max(w for _, w in blocks[-1]['rows']) / 2.0) - hi
        if over > 0:
            out = [x - over for x in out]
    return out
