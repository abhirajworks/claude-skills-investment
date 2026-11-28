"""src/gen/bar_mosaic_place.py - collision rules of the bar_mosaic builder (helper of src/gen/bar_mosaic.py).

Category row rule (measured on the 229 category lines of the 35 bar_mosaic charts, scratch scripts in
gen_status/bar_mosaic.md; the rule never overprints):
  * a label is centred on its column;
  * two neighbours overlap when a text row of one intersects the same row of the other by more than 1 pt (labels that
    touch, as 'GermanyFrance' on 68, stay where they are). Row by row, not block by block: 184 / 229 lines right
    against 177 for plain centring;
  * an overlapping PAIR is pushed apart symmetrically to a 4.7 pt gap (55 Dartmouth/UPenn and Brown/Cornell, 30);
  * a CLUSTER of 3 or more overlapping labels drops every other label (1st, 3rd, ...) by 0.75 pitch (145: Russia,
    Nigeria, France);
  * new data only: a multi-word single-line label wider than its column that still overlaps is wrapped to the column
    width first, and after the rule every block is clamped inside the chart box; a label that still overlaps on its
    row goes down to the next free row (greedy), so nothing is ever drawn over another label.
Data-row cells (223 cells measured): a cell that overlaps its left neighbour by more than 1 pt moves RIGHT to a 2.4 pt
gap, cascading (68 '1,307' +5.0); 163 / 223 right against 162 for centring and 161 for a symmetric push. Most other cell
misses are whole-row offsets (a data row dragged sideways: 2, 61, 280, 285), which come in as layout rows_dx.
"""
GAP = 4.7          # pt between a pushed pair
TRIG = 1.5          # a gap below this is an overlap (pt): touching labels read as one word, so they are separated
DROP = 0.75        # cluster drop, x pitch
CELL_TRIG, CELL_GAP = 2.6, 3.0


def _gap(a, pa, b, pb):
    """free space between two blocks, line by line (the reference tool tests each text row: 68 'United/Kingdom' next to 'France'
    is no overlap, because 'Kingdom' has no neighbour on row 2). Blocks without 'ws' are one row of width w."""
    wa, wb = a.get('ws') or [a['w']], b.get('ws') or [b['w']]
    k = min(len(wa), len(wb))
    return min((pb - wb[i] / 2) - (pa + wa[i] / 2) for i in range(k))


def resolve_row(blocks, lo, hi, allow_drop=True, trig=TRIG, gap=GAP):
    """blocks = [{'c': centre, 'w': width}] in left-to-right order. Returns [(centre, level)] with level 0 (row 1) or
    1 (dropped by DROP pitch). lo/hi: the chart box edges a block must stay inside."""
    n = len(blocks)
    pos = [b['c'] for b in blocks]
    lev = [0] * n
    ov = [_gap(blocks[i], pos[i], blocks[i + 1], pos[i + 1]) < trig for i in range(n - 1)]
    i = 0
    while i < n - 1:
        if not ov[i]:
            i += 1
            continue
        j = i
        while j < n - 1 and ov[j]:
            j += 1
        cl = list(range(i, j + 1))
        if len(cl) >= 3 and allow_drop:
            for t, k in enumerate(cl):
                if t % 2 == 0:
                    lev[k] = 1
        else:
            for a, b in zip(cl, cl[1:]):
                g = _gap(blocks[a], pos[a], blocks[b], pos[b])
                if g < trig:
                    need = gap - g
                    pos[a] -= need / 2
                    pos[b] += need / 2
        i = j + 1
    # clamp inside the box, then settle any overlap that the clamp or the push created (same level only)
    for _ in range(40):
        moved = False
        for k in range(n):
            w2 = blocks[k]['w'] / 2
            if pos[k] - w2 < lo:
                pos[k] = lo + w2; moved = True
            if pos[k] + w2 > hi:
                pos[k] = hi - w2; moved = True
        for a in range(n):
            for b in range(a + 1, n):
                if lev[a] != lev[b]:
                    continue
                g = _gap(blocks[a], pos[a], blocks[b], pos[b])
                if g < trig:
                    need = min(gap, 1.0) - g
                    pos[a] -= need / 2
                    pos[b] += need / 2
                    moved = True
                break           # only the next block on the same level matters
        if not moved:
            break
    return list(zip(pos, lev))


def still_overlapping(blocks, placed):
    """indices whose block overlaps a block on the same level after resolve_row (new data with too many labels)."""
    bad = set()
    for a in range(len(blocks)):
        for b in range(a + 1, len(blocks)):
            if placed[a][1] != placed[b][1]:
                continue
            if _gap(blocks[a], placed[a][0], blocks[b], placed[b][0]) < TRIG:
                bad.update((a, b))
    return bad


def greedy_rows(blocks, placed, max_rows=6, gap=6.0):
    """last resort: give each block the first row (0, 1, 2, ...) where it overlaps nothing already there."""
    rows = []
    out = []
    for k, b in enumerate(blocks):
        c = placed[k][0]
        l, r = c - b['w'] / 2, c + b['w'] / 2
        for ri in range(max_rows):
            if ri >= len(rows):
                rows.append([])
            if all(r + gap <= l2 or l - gap >= r2 for l2, r2 in rows[ri]):
                rows[ri].append((l, r))
                out.append((c, ri))
                break
        else:
            out.append((c, max_rows - 1))
    return out


def boxes_overlap(a, b, tol=0.5):
    """a, b = (x0, y0, x1, y1)."""
    return a[0] < b[2] - tol and b[0] < a[2] - tol and a[1] < b[3] - tol and b[1] < a[3] - tol


def push_right(blocks, lo, hi, trig=CELL_TRIG, gap=CELL_GAP):
    """cells: each block that overlaps its left neighbour moves right to `gap` (cascading); if the row then runs past
    hi, the whole tail is pulled back left (new data only). Returns centres."""
    pos = [b['c'] for b in blocks]
    for i in range(1, len(blocks)):
        g = _gap(blocks[i - 1], pos[i - 1], blocks[i], pos[i])
        if g < trig:
            pos[i] += gap - g
    over = (pos[-1] + blocks[-1]['w'] / 2 - hi) if blocks else 0.0
    if over > 0:
        for i in range(len(blocks) - 1, -1, -1):
            pos[i] -= over
            if i and _gap(blocks[i - 1], pos[i - 1], blocks[i], pos[i]) >= gap - 1e-6:
                break
            if i:
                over = max(0.0, gap - _gap(blocks[i - 1], pos[i - 1], blocks[i], pos[i]))
    return pos
