"""src/gen/layout_truth.py - the measured plot frame of every gallery sub-chart (FIT and CHECK time only).

This module reads the full Rebuild Specs (PROTO/full/specs), which hold the answer. It is used by layout_fit.py to
learn the constants of layout.py and by layout_check.py to score it. layout.py itself never imports it: at generate
time the plot frame is computed from the gen_data record alone (ADR-0021).

Truth definition per sub-chart (chart pt, relative to the chart box top-left; see ADR-0021 "plot frame"):
  * kind 'stack'  (every type drawn from stacks: mosaic, bar_mosaic, columns, bars, waterfall, area, gantt, pie):
      plot = union of the stack rects (non-degenerate), widened in the value direction to the first and last value-axis
      tick when the chart shows a value axis on that direction (the scale frame).
  * kind 'frame'  (bubble, scatter): the plot_frame / axis line bounding box when drawn, else the tick extent on both
      axes, else the union of the stacks.
  * kind 'line'   (line, without stacks): the bounding box of the series polylines, widened to the ticks.
  slots (stack types): one (start, size) per stack along the category direction (x for orientation v, y for h), in
  data order, and gaps = start[k+1] - end[k].
"""
import os, sys, json, glob

HERE = os.path.dirname(os.path.abspath(__file__))
SRC = os.path.dirname(HERE)
W = os.path.dirname(SRC)
sys.path.insert(0, SRC)
if HERE not in sys.path:
    sys.path.insert(0, HERE)
from paths import PROTO  # noqa: E402

SPECS = os.path.join(PROTO, 'full', 'specs')
GEN_DATA = os.path.join(W, 'gen_data')
EMU_PT = 12700.0
FRAME_TYPES = {'bubble', 'scatter'}
WIDTH_TYPES = {'mosaic', 'bar_mosaic', 'stacked_bar_mosaic'}


def _union(rects):
    rs = [r for r in rects if r and r[2] > 0.05 and r[3] > 0.05]
    if not rs:
        return None
    x0 = min(r[0] for r in rs); y0 = min(r[1] for r in rs)
    x1 = max(r[0] + r[2] for r in rs); y1 = max(r[1] + r[3] for r in rs)
    return [x0, y0, x1, y1]


def _tick_extent(va):
    """(axis orient, lo_pos, hi_pos) of a value axis with positioned ticks, else None."""
    if not va or not va.get('ticks'):
        return None
    ps = [t['pos'] for t in va['ticks'] if t.get('pos') is not None]
    if len(ps) < 2:
        return None
    return va.get('orient', 'y'), min(ps), max(ps)


def ink_slack(c, bw, bh, plot):
    """{edge: pt} white space between each box edge and the outermost ink (labels and stacks) - the author's margin.
    inset - slack = the room the furniture really takes on that edge (the 'need' layout_fit.py fits)."""
    try:
        import common as C
    except Exception:
        return None
    ink = [list(plot)]
    for l in c.get('labels') or []:
        if not (l.get('text') or '').strip():
            continue
        st = C.TextStyle(face=(l.get('font') or 'ARIAL').upper(), size=float(l.get('size_pt') or 10),
                         bold=bool(l.get('bold')))
        w = C.text_width(l['text'], st)
        pad, a, d = C.metrics(st)
        ang = l.get('angle_deg') or 0.0
        if abs(ang) > 45:
            bx = [l['x'] - a - d, l['y'] - w, l['x'], l['y']] if ang < 0 else [l['x'], l['y'], l['x'] + a + d, l['y'] + w]
        else:
            bx = [l['x'] + pad, l['y'], l['x'] + pad + w, l['y'] + a + d]
        ink.append(bx)
    for s in c.get('stacks') or []:
        r = s.get('rect')
        if r:
            ink.append([r[0], r[1], r[0] + r[2], r[1] + r[3]])
    return {'L': round(max(0.0, min(b[0] for b in ink)), 2), 'T': round(max(0.0, min(b[1] for b in ink)), 2),
            'R': round(max(0.0, bw - max(b[2] for b in ink)), 2), 'B': round(max(0.0, bh - max(b[3] for b in ink)), 2)}


def chart_truth(c):
    t = c['chart_type']
    bw, bh = c['box_emu'][2] / EMU_PT, c['box_emu'][3] / EMU_PT
    orient = c.get('orientation') or 'v'
    stacks = c.get('stacks') or []
    srects = [s.get('rect') for s in stacks]
    plot, kind = None, 'stack'
    te = _tick_extent(c.get('value_axis'))
    if t in FRAME_TYPES:
        kind = 'frame'
        pts = [p for l in c.get('lines') or [] if l.get('role') in ('plot_frame', 'axis') for p in (l.get('pts') or [])]
        if len(pts) >= 2:
            xs = [p[0] for p in pts]; ys = [p[1] for p in pts]
            if max(xs) - min(xs) > 20 and max(ys) - min(ys) > 20:
                plot = [min(xs), min(ys), max(xs), max(ys)]
    if plot is None and not stacks:
        kind = 'line' if t not in FRAME_TYPES else kind
        pts = [p for l in c.get('lines') or [] if l.get('role') == 'series' for p in (l.get('pts') or [])]
        if pts:
            plot = [min(p[0] for p in pts), min(p[1] for p in pts), max(p[0] for p in pts), max(p[1] for p in pts)]
    if plot is None:
        plot = _union(srects)
    if plot is None:
        return None
    if te and kind != 'frame':
        o, lo, hi = te
        if o == 'y':
            plot[1] = min(plot[1], lo); plot[3] = max(plot[3], hi)
        else:
            plot[0] = min(plot[0], lo); plot[2] = max(plot[2], hi)
    slots = []
    if kind == 'stack' and t not in ('pie',):
        for s in stacks:
            r = s.get('rect')
            if not r:
                slots.append(None); continue
            slots.append([r[0], r[2]] if orient == 'v' else [r[1], r[3]])
        # category frame: The reference tool centres each bar in its category slot, so the frame runs half a gap beyond the first
        # and last bar (checked against the category axis line on 60+ column and waterfall charts: margin = gap / 2)
        sl = sorted(s for s in slots if s and s[1] > 0.05)
        if len(sl) >= 2 and t not in WIDTH_TYPES and t != 'gantt':
            gs = sorted(sl[i + 1][0] - (sl[i][0] + sl[i][1]) for i in range(len(sl) - 1))
            pos = [g for g in gs if g > 0.2]
            half = (pos[len(pos) // 2] / 2.0) if pos and len(pos) * 2 > len(gs) else 0.0
            if half:
                a, b = (0, 2) if orient == 'v' else (1, 3)
                plot[a] = min(plot[a], sl[0][0] - half)
                plot[b] = max(plot[b], sl[-1][0] + sl[-1][1] + half)
    return dict(type=t, kind=kind, orient=orient, box=[bw, bh], plot=[round(v, 2) for v in plot],
                slack=ink_slack(c, bw, bh, plot),
                slots=[[round(a, 2), round(b, 2)] if a is not None else None for a, b in
                       [(s if s else (None, None)) for s in slots]],
                axis=bool(te), axis_orient=te[0] if te else None)


def all_truth():
    """[(slide, k, truth, gen_data chart, gen_data page)] for every sub-chart that has a truth and a gen_data record."""
    out = []
    for f in sorted(glob.glob(os.path.join(SPECS, 'slide*.json'))):
        n = int(os.path.basename(f)[5:8])
        spec = json.load(open(f, encoding='utf-8'))
        gp = os.path.join(GEN_DATA, 'slide%03d.json' % n)
        if not os.path.exists(gp):
            continue
        page = json.load(open(gp, encoding='utf-8'))
        gch = page.get('charts') or []
        for k, c in enumerate(spec.get('charts') or []):
            tr = chart_truth(c)
            if tr is None:
                continue
            g = None
            for gc in gch:  # match by slide box
                if list(gc.get('placement_emu') or []) == list(c.get('box_emu') or []):
                    g = gc; break
            if g is None and k < len(gch):
                g = gch[k]
            if g is None:
                continue
            out.append((n, k, tr, g, page))
    return out


if __name__ == '__main__':
    T = all_truth()
    print(len(T), 'sub-charts with truth')
