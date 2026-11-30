"""gen_marimekko.py - the first Generate builder (grill-3 Q9), geometry only.

build_geometry(data, plot, options) -> dict(stacks=[{rect, segments=[{rect, label_centre}], total_anchor, category_anchor}])

data    = {stacks: [{label, segments: [{series, value}], width?}]}    (B0 contract; width defaults to the stack total)
plot    = (x, y, w, h)  the plot box in pt. "layout given": taken from the spec. "layout computed": from plot_area().
options = {gaps: [pt between stack k-1 and k], seg_label_pos: 'centre'}

Rules (all from the deck, style-spec §5 and blueprint B0):
- column widths are proportional to `width` (marimekko: the stack total), and the stacks fill the plot width minus gaps;
- segments stack from the bottom in the order given, height = value / stack total x plot height (every stack is 100%);
- the segment label block is centred in its segment (Generate rule; the fit order inside -> leader is applied later);
- a total sits centred over its stack, its text-box bottom TOTAL_GAP pt above the plot top;
- a category label sits centred under its stack, its text-box top CAT_GAP pt below the plot bottom.
This module draws nothing: rebuild.py's primitives turn the geometry into shapes. Keeping the maths separate is what
lets the regression compare it with the spec's Primitives without rendering.
"""
# grill-4 Q12 / ADR-0015: the totals rule validated out of sample (src/total_gap.py). A total's DrawString origin sits
# ORIGIN_GAP[font] = a + b * size above the plot top, plus k_rows * PITCH * size when k_rows text rows (a callout for a
# thin top segment, or the lower line of a two-line total) lie between it and the plot. Fitted on the odd slides;
# 80/93 even-slide totals within 0.75 pt (the reverse split 90/132). Rebuild copies the y from the spec instead.
ORIGIN_GAP = {'ARIAL': (2.501, 1.1171), 'CENTURY GOTHIC': (2.499, 1.1915), 'CALIBRI': (3.02, 1.1098), 'VERDANA': (2.503, 1.215)}
PITCH = 1.117


def total_origin_gap(font, size, k_rows=0):
    a, b = ORIGIN_GAP.get((font or 'ARIAL').upper(), ORIGIN_GAP['ARIAL'])
    return a + b * size + k_rows * PITCH * size


TOTAL_GAP = 2.24  # (round 4, superseded for Generate by total_origin_gap; kept for the round-4 regression table) # text-box bottom above the plot top: median over 225 totals on the 54 generate_ok marimekkos (IQR 2.17-3.14);
                  # the same as style-spec §6's baseline 4.5 / 4.6 pt minus the descent
CAT_GAP = 2.0


def build_geometry(data, plot, options=None):
    options = options or {}
    x0, y0, W, H = plot
    st = data['stacks']
    gaps = options.get('gaps') or [0.0] * len(st)
    widths = [s.get('width') if s.get('width') is not None else sum(g['value'] for g in s['segments']) for s in st]
    tot_w = sum(widths)
    avail = W - sum(gaps[1:])
    out, x = [], x0
    for k, (s, wv) in enumerate(zip(st, widths)):
        if k:
            x += gaps[k]
        w = avail * wv / tot_w
        tot = sum(g['value'] for g in s['segments']) or 1.0
        yb, segs = y0 + H, []
        for g in s['segments']:
            h = H * g['value'] / tot
            r = (x, yb - h, w, h)
            segs.append(dict(rect=r, label_centre=(x + w / 2, yb - h / 2)))
            yb -= h
        out.append(dict(rect=(x, y0, w, H), segments=segs,
                        total_anchor=(x + w / 2, y0 - TOTAL_GAP), category_anchor=(x + w / 2, y0 + H + CAT_GAP)))
        x += w
    return dict(stacks=out)
