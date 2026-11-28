"""emf_to_spec.py - turn a gallery slide into a Rebuild spec, examples/slideNNN.json (grill Q22, ADR-0006).

Usage:  python work/src/emf_to_spec.py 13 6 2 ...      (slide numbers; 'rep' = representative slides of the top 6 types)

Inputs:
  _prims/<emf>.json        EMF+ Primitives (src/extract_all.py)
  _derived_features.json   feature detectors; their 'idx' lists name the Primitives of connectors, axis lines, arrows, legend...
  catalog.json             chart_type / variant / features per Sub-chart
  style.json               per-slide title / subtitle / source / native_extras (verbatim bodyPr + runs)

Spec contract (Rebuild mode; every coordinate is in Chart Picture points, origin = picture top-left; 1 world unit = 1 pt):
  slide, layout, title, subtitle, source, native_extras        copied from style.json.per_slide
  charts[]: emf, box_emu, chart_type, variant, features
    orientation         'v' (stacks are columns) | 'h' (stacks are rows)
    stacks[]            {id, rect:[x,y,w,h] (union), segments:[{id, fill, rect, hairline?, value?, share?}],
                         label_ids:{category:[], top:[], end:[]}, width_share?}
    value_axis          {orient, pct, ticks:[{text, pos, value}], fit:{a,b} (value = a*pos + b), residual_pt} | null
    labels[]            {id, text, font, size_pt, bold, italic, underline, color, x, y, angle_deg, m, role, attach}
                        role in segment | stack_top | stack_end | category | axis_tick | legend | free
                        x,y = GDI+ layout origin (top-left of the layout box, flags 0x6004, Near/Near)
    lines[]             {i, role, color, width_pt, dash, dash_pattern, pts}   role in separator | connector | axis | tick |
                        ref_line | leader | arrow_shaft | series | grid | crosshair | dashed_mark | other
    other_fills[]       {i, role, fill, kind, geom}   role in legend_swatch | arrowhead | marker | mask | band | other
    validation          strings_total / strings_in_labels / strings_free, fills_total / fills_in_segments /
                        fills_other_by_role / fills_unassigned, segments_with_value
Every DrawString becomes exactly one label (role 'free' = positioned literal text that belongs to no stack, e.g. headers,
axis titles, side-table cells). Every fill becomes either a segment or an other_fill with a named role; the validator
fails if any fill is unassigned or any string is missing.
"""
import os, sys, json, math, collections, re
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from derive_features import parse_num, parse_value, text_box, bbox_pts, is_grey
import recover_values as RV
import label_roles as LR
from dedupe import dedupe_texts

W = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(W, 'examples')
HORIZONTAL = ('bar_horizontal', 'bar_horizontal_stacked', 'bar_horizontal_stacked_100', 'bar_horizontal_clustered',
              'waterfall_horizontal', 'floating_bar', 'gantt')  # stacked_bar_mosaic (12) is vertical
PCT_TYPES = ('mosaic', 'stacked_column_100', 'bar_horizontal_stacked_100')
RV_TYPES = ('pie', 'bubble', 'scatter', 'line', 'combo_column_line', 'area_stacked', 'area_100', 'gantt')
REP = [13, 6, 16, 112, 2, 66, 280, 20, 38, 26, 221, 238, 40, 202, 5, 54, 42, 7, 36, 259]


def load(name):
    return json.load(open(os.path.join(W, name), encoding='utf-8'))


def label_numbers(text):
    """numbers in a label: 'X', 'X (Y%)', '(Y%)'. Each -> parse_value dict. Non-numeric labels -> []."""
    t = text.strip()
    v = parse_value(t)
    if v:
        return [v]
    m = re.match(r'^(.*?)\s*\(([^()]*)\)\s*$', t)
    out = []
    if m:
        for part in (m.group(1), m.group(2)):
            pv = parse_value(part) if part.strip() else None
            if pv:
                out.append(pv)
        if len(out) == (2 if m.group(1).strip() else 1):
            return out
    return []


def tri_or_diamond(pts):
    d = []
    for q in pts:
        if not any(abs(q[0] - r[0]) < 0.05 and abs(q[1] - r[1]) < 0.05 for r in d):
            d.append(q)
    return len(d)


def text_geom(t):
    """approximate box (x, y, w, h) and centre of a string; rotated strings use the transformed origin."""
    b = text_box(t)
    if b is None:
        return (t['x'], t['y'], 1, 1), (t['x'], t['y'])
    return b, (b[0] + b[2] / 2, b[1] + b[3] / 2)


def inside(pt, r, tol=0.0):
    return r[0] - tol <= pt[0] <= r[0] + r[2] + tol and r[1] - tol <= pt[1] <= r[1] + r[3] + tol


def chart_spec(emf, sub, derived):
    # round 5 bug fix: recover_values.AXIS_IDS (tick-label ids) was cleared only for point/line types, so a stack chart
    # inherited the PREVIOUS chart's ids and label_roles turned its labels into axis_tick (247 after a 1..246 run).
    # A spec now depends only on its own chart, whatever ran before.
    RV.AXIS_IDS.clear()
    prims = dedupe_texts(load('_prims/%s.json' % emf)['prims'])  # grill-3 Q3: one label per overdrawn string
    ctype = sub['chart_type']
    orient = 'h' if ctype in HORIZONTAL else 'v'
    det = derived.get('details', {})
    idx_role = {}
    for feat, role in (('connectors', 'connector'), ('ref_line', 'ref_line'), ('dashed_marks', 'dashed_mark'),
                       ('axis_line', 'axis'), ('trend_line', 'series'), ('leader_lines', 'leader'),
                       ('crosshair_lines', 'crosshair'), ('quadrant_dividers', 'crosshair'), ('axis_break', 'mask'),
                       ('arrows', 'arrowhead'), ('legend', 'legend_swatch'), ('indicator_triangles', 'marker'),
                       ('silhouette_outline', 'silhouette_outline')):
        d = det.get(feat)
        for x in (d if isinstance(d, list) else [d] if d else []):
            if isinstance(x, dict):
                for i in x.get('idx', []):
                    idx_role.setdefault(i, role)

    # ---- fills: data segments vs named other roles
    segs, other_fills = [], []
    for p in prims:
        if p['k'] in ('rect', 'poly', 'fillpath', 'fillellipse'):
            fill = p.get('fill')
            if p['k'] == 'rect':
                geom = [p['x'], p['y'], p['w'], p['h']]
            elif p['k'] == 'fillellipse':
                geom = [p['x'], p['y'], p['w'], p['h']]
            else:
                pts = p['pts'] if p['k'] == 'poly' else [q for s in p['subpaths'] for q in s['pts']]
                geom = list(bbox_pts(pts)) if pts else [0, 0, 0, 0]
            role = idx_role.get(p['i'])
            if role is None:
                if fill in (None, 'FFFFFF') or p.get('alpha', 255) == 0:
                    role = 'mask'
                elif p['k'] in ('poly', 'fillpath') and geom[2] <= 14 and geom[3] <= 14:
                    n = tri_or_diamond(p['pts'] if p['k'] == 'poly' else [q for s in p['subpaths'] for q in s['pts']])
                    role = 'arrowhead' if n == 3 else 'marker'
                elif p['k'] == 'fillellipse':
                    role = 'marker'
                elif p['k'] == 'rect' and max(geom[2], geom[3]) > 0.3:
                    role = 'segment'  # includes zero-extent rects (w or h == 0): a zero value still occupies its slot (7)
                elif p['k'] in ('poly', 'fillpath'):
                    role = 'segment'  # polygon data shapes (area charts, profile steps) are kept as polygons
                else:
                    role = 'other'
            if role == 'segment':
                segs.append(dict(i=p['i'], fill=fill, rect=[round(v, 3) for v in geom], kind=p['k'],
                                 pts=p.get('pts') if p['k'] == 'poly' else None,
                                 subpaths=p.get('subpaths') if p['k'] == 'fillpath' else None))
            else:
                other_fills.append(dict(i=p['i'], role=role, fill=fill, kind=p['k'], geom=[round(v, 3) for v in geom],
                                        pts=p.get('pts') if p['k'] == 'poly' else None,
                                        subpaths=p.get('subpaths') if p['k'] == 'fillpath' else None))

    # hairline bars (grill Q3): 1 pt solid line in a series colour stands for a too-small segment
    lines = []
    for p in prims:
        if p['k'] not in ('line', 'drawpath'):
            continue
        pts = p['pts'] if p['k'] == 'line' else [q for s in p['subpaths'] for q in s['pts']]
        role = idx_role.get(p['i'])
        if role is None:
            c = p.get('color')
            if c == 'FFFFFF' and p['dash'] == 'solid':
                role = 'separator'
            elif c not in ('000000', 'FFFFFF') and not is_grey(c) and p['dash'] == 'solid' and abs(p['width_pt'] - 1) < 0.05 \
                    and len(pts) == 2 and (abs(pts[0][0] - pts[1][0]) < 0.01 or abs(pts[0][1] - pts[1][1]) < 0.01):
                role = 'hairline_bar'
            elif is_grey(c):
                role = 'grid'
            elif c not in ('000000', 'FFFFFF'):
                role = 'series'
            elif len(pts) == 2 and math.dist(*pts) <= 6:
                role = 'tick'
            elif p['dash'] != 'solid':
                role = 'dashed_mark'
            else:
                role = 'other'
        L = dict(i=p['i'], role=role, kind=p['k'], color=p.get('color'), width_pt=round(p['width_pt'], 3),
                 dash=p['dash'], dash_pattern=p.get('dash_pattern'), pts=[[round(a, 3), round(b, 3)] for a, b in pts])
        if p['k'] == 'drawpath':
            L['subpaths'] = p['subpaths']
            L['curved'] = bool(p.get('curved'))
        lines.append(L)
        if role == 'hairline_bar':
            x0, y0 = pts[0]; x1, y1 = pts[1]
            segs.append(dict(i=p['i'], fill=p['color'], rect=[min(x0, x1), min(y0, y1), abs(x1 - x0), abs(y1 - y0)],
                             kind='line', hairline=True))

    # ---- round 3 (grill-2 Q2): name every remaining 'other' pen by geometry. Rules, first match wins:
    #   arrow_shaft    an arrowhead/marker fill lies within 3 pt of one end
    #   break_mark     zig-zag (>= 5 pts with sloped segments), or a sloped 2-pt line with a parallel twin
    #                  (same slope +-3%, same length +-1.5 pt, offset <= 10 pt): the // axis- or bar-break strokes
    #   shape_outline  every vertex on the outline of one data rect (thin black bar outlines, 219)
    #   connector      axis-parallel, at the top/bottom (v) or left/right (h) edge level (+-1 pt) of a data rect it
    #                  does not cross (solid connectors and connector pieces split around a label)
    #   bracket        3-4 vertex axis-parallel open path whose first and last segments point the same way (U/C shape)
    #   plot_frame     a path whose bbox covers >= 50% of the chart in both directions (bubble/scatter frame)
    #   size_key       a curved open/closed path with no fill on a bubble chart (the bubble size key circle)
    #   grid           gantt table rules
    #   rule           an axis-parallel line with a string 0-8 pt above it over its span (header / total underline)
    #   series         a black polyline of >= 6 vertices (line charts in black, curly/wavy lines)
    Wc, Hc = sub['box_emu'][2] / 12700, sub['box_emu'][3] / 12700
    data_rects = [sg['rect'] for sg in segs if sg['kind'] == 'rect']
    heads = [o for o in other_fills if o['role'] in ('arrowhead', 'marker')]
    texts0 = [p for p in prims if p['k'] == 'text' and p['text'].strip()]
    def axp(a, b):
        return abs(a[0] - b[0]) < 0.05 or abs(a[1] - b[1]) < 0.05
    def slope(l):
        (ax, ay), (bx, by) = l['pts'][0], l['pts'][-1]
        return math.atan2(by - ay, bx - ax) % math.pi, math.dist((ax, ay), (bx, by))
    for L in lines:
        if L['role'] != 'other':
            continue
        pts = L['pts']; r = None
        bb = bbox_pts(pts)
        if any(any(o['geom'][0] - 3 <= q[0] <= o['geom'][0] + o['geom'][2] + 3 and o['geom'][1] - 3 <= q[1] <= o['geom'][1] + o['geom'][3] + 3
                   for o in heads) for q in (pts[0], pts[-1])):
            r = 'bracket_arrow' if len(pts) >= 3 and all(axp(a, b) for a, b in zip(pts, pts[1:])) else 'arrow_shaft'
        elif L.get('curved') and ctype in ('bubble', 'scatter'):
            r = 'size_key'
        elif not L.get('curved') and len(pts) >= 5 and sum(1 for a, b in zip(pts, pts[1:]) if not axp(a, b)) >= 3:
            r = 'break_mark'
        elif len(pts) == 2 and not axp(*pts):
            a0, l0 = slope(L)
            for M in lines:
                if M is L or len(M['pts']) != 2 or axp(*M['pts']):
                    continue
                a1, l1 = slope(M)
                if abs(a0 - a1) < 0.03 * max(a0, 0.1) + 0.01 and abs(l0 - l1) <= 1.5 and math.dist(M['pts'][0], pts[0]) <= 10:
                    r = 'break_mark'; break
        if r is None and data_rects and any(all(min(abs(q[0] - x), abs(q[0] - x - w), abs(q[1] - y), abs(q[1] - y - h)) <= 0.8
                                                and x - 0.8 <= q[0] <= x + w + 0.8 and y - 0.8 <= q[1] <= y + h + 0.8 for q in pts)
                                            for x, y, w, h in data_rects):
            r = 'shape_outline'
        if r is None and len(pts) == 2 and axp(*pts):
            hz = abs(pts[0][1] - pts[1][1]) < 0.05
            for x, y, w, h in data_rects:
                if hz and any(abs(pts[0][1] - e) <= 1.0 for e in (y, y + h)) and (bb[0] >= x + w - 1 or bb[0] + bb[2] <= x + 1)                         and min(abs(bb[0] - x - w), abs(bb[0] + bb[2] - x)) <= 3:
                    r = 'connector'; break
                if not hz and any(abs(pts[0][0] - e) <= 1.0 for e in (x, x + w)) and (bb[1] >= y + h - 1 or bb[1] + bb[3] <= y + 1)                         and min(abs(bb[1] - y - h), abs(bb[1] + bb[3] - y)) <= 3 and ctype in HORIZONTAL:
                    r = 'connector'; break
        if r is None and 3 <= len(pts) <= 4 and all(axp(a, b) for a, b in zip(pts, pts[1:])):
            d0 = (pts[1][0] - pts[0][0], pts[1][1] - pts[0][1]); d1 = (pts[-1][0] - pts[-2][0], pts[-1][1] - pts[-2][1])
            if d0[0] * d1[0] + d0[1] * d1[1] < 0 or len(pts) == 3:
                r = 'bracket'
        if r is None and bb[2] >= 0.5 * Wc and bb[3] >= 0.5 * Hc:
            r = 'plot_frame'
        if r is None and L['kind'] == 'drawpath' and ctype in ('bubble', 'scatter') and any(
                any(c == 3 for c in sp.get('types', [])) or sp.get('curved') for sp in L.get('subpaths', [])):
            r = 'size_key'
        if r is None and L['kind'] == 'drawpath' and ctype in ('bubble', 'scatter') and len(pts) >= 9:
            r = 'size_key'
        if r is None and ctype == 'gantt' and all(axp(a, b) for a, b in zip(pts, pts[1:])):
            r = 'grid'
        if r is None and all(axp(a, b) for a, b in zip(pts, pts[1:])):
            for t in texts0:
                tb = text_box(t)
                if tb and bb[0] - 4 <= tb[0] + tb[2] / 2 <= bb[0] + bb[2] + 4 and -1 <= bb[1] - (tb[1] + tb[3]) <= 8:
                    r = 'rule'; break
        if r is None and len(pts) >= 6:
            r = 'series'
        if r is None and len(pts) == 2 and not axp(*pts) and math.dist(*pts) <= 15:
            # mirrored pair of short strokes meeting on an axis ('<' break mark, 126, 157, 169)
            for M in lines:
                if M is not L and len(M['pts']) == 2 and not axp(*M['pts']) and abs(math.dist(*M['pts']) - math.dist(*pts)) <= 1.5                         and min(math.dist(a, b) for a in M['pts'] for b in pts) <= 6:
                    r = 'break_mark'; break
        if r is None and math.dist(pts[0], pts[-1]) <= 25:
            # short stroke with a string within 6 pt of one end: leader (66, 82, 101, 227, 23)
            for t in texts0:
                tb = text_box(t)
                if tb and any(tb[0] - 6 <= q[0] <= tb[0] + tb[2] + 6 and tb[1] - 6 <= q[1] <= tb[1] + tb[3] + 6 for q in (pts[0], pts[-1])):
                    r = 'leader'; break
        if r is None and all(axp(a, b) for a, b in zip(pts, pts[1:])):
            for t in texts0:   # rule with the string just below it (total / footer rule, 139, 242)
                tb = text_box(t)
                if tb and bb[0] - 4 <= tb[0] + tb[2] / 2 <= bb[0] + bb[2] + 4 and -1 <= tb[1] - (bb[1] + bb[3]) <= 8:
                    r = 'rule'; break
        if r:
            L['role'] = r

    # ---- stacks: segments sharing the same span on the category axis
    key = (lambda s: (round(s['rect'][0], 1), round(s['rect'][2], 1))) if orient == 'v' else \
          (lambda s: (round(s['rect'][1], 1), round(s['rect'][3], 1)))
    groups = collections.OrderedDict()
    for s in sorted(segs, key=lambda s: (s['rect'][0], -s['rect'][1]) if orient == 'v' else (s['rect'][1], s['rect'][0])):
        if s.get('hairline'):  # a hairline joins the stack whose span contains it
            hit = None
            for k in groups:
                a, w = k
                c = s['rect'][0] if orient == 'v' else s['rect'][1]
                if a - 0.6 <= c <= a + w + 0.6:
                    hit = k; break
            groups.setdefault(hit or key(s), []).append(s)
        else:
            groups.setdefault(key(s), []).append(s)
    stacks = []
    for n, (k, g) in enumerate(groups.items()):
        xs = [s['rect'][0] for s in g] + [s['rect'][0] + s['rect'][2] for s in g]
        ys = [s['rect'][1] for s in g] + [s['rect'][1] + s['rect'][3] for s in g]
        g.sort(key=(lambda s: -s['rect'][1]) if orient == 'v' else (lambda s: s['rect'][0]))
        for m, s in enumerate(g):
            s['id'] = 's%d_%d' % (n, m)
        stacks.append(dict(id='s%d' % n, rect=[min(xs), min(ys), max(xs) - min(xs), max(ys) - min(ys)], segments=g,
                           label_ids=dict(category=[], top=[], end=[])))
    if orient == 'v':
        stacks.sort(key=lambda s: s['rect'][0])
    else:
        stacks.sort(key=lambda s: s['rect'][1])

    # ---- value axis fit (from the derived value-axis tick strings)
    texts = [p for p in prims if p['k'] == 'text']
    value_axis = None
    vax = det.get('value_axis_y' if orient == 'v' else 'value_axis_x') or []
    if vax:
        want = vax[0]['values']
        ticks = []
        for t in texts:
            if t['text'] in want and parse_num(t['text']):
                b, c = text_geom(t)
                ticks.append(dict(i=t['i'], text=t['text'], pos=c[1] if orient == 'v' else c[0], value=parse_num(t['text'])[0]))
        # keep one tick per value (the axis column), nearest to the chart edge
        byv = {}
        for tk in ticks:
            byv.setdefault(tk['value'], []).append(tk)
        ticks = [min(v, key=lambda d: d['i']) for v in byv.values()]
        if len(ticks) >= 2:
            n = len(ticks); mx = sum(d['pos'] for d in ticks) / n; my = sum(d['value'] for d in ticks) / n
            sxx = sum((d['pos'] - mx) ** 2 for d in ticks)
            a = sum((d['pos'] - mx) * (d['value'] - my) for d in ticks) / sxx if sxx else 0
            b = my - a * mx
            res = max(abs(d['value'] - (a * d['pos'] + b)) / abs(a) for d in ticks) if a else None
            value_axis = dict(orient='y' if orient == 'v' else 'x', pct=vax[0]['pct'], scale=vax[0].get('scale', 'linear'), ticks=ticks,
                              fit=dict(a=a, b=b), residual_pt=round(res, 3) if res is not None else None)
            # grill-2 Q3: broken / log / mirrored / rounded axes are fitted by recover_values.axis_fit (longest linear
            # run, log10, sign flip below 0; rounded labels are fitted on positions and kept literally)
            if value_axis['scale'] != 'linear':
                f2 = RV.axis_fit(prims, vax[0], 'y' if orient == 'v' else 'x')
                if f2:
                    value_axis['fit'] = dict(a=f2['a'], b=f2['b']); value_axis['residual_pt'] = f2['residual_pt']
                    value_axis['fit_space'] = 'log10' if f2['scale'] == 'log' else 'linear'
                    value_axis['fit_ticks'] = f2['n']

    # fallback (slide 40): a tick-anchored numeric column the derived detector rejects because the reference tool prints negative
    # values without a sign (an 'unsigned mirrored' axis: 80 60 40 20 0 20 40). Strings whose centre sits within 3 pt
    # of a short black tick, left of it (v) / below it (h); values beyond the '0' tick are negated.
    if value_axis is None:
        tk_lines = [p for p in prims if p['k'] == 'line' and p['color'] == '000000' and len(p['pts']) == 2
                    and math.dist(*p['pts']) <= 6 and (abs(p['pts'][0][1] - p['pts'][1][1]) < 0.3 if orient == 'v'
                                                     else abs(p['pts'][0][0] - p['pts'][1][0]) < 0.3)]
        cand = []
        for t in texts:
            v = parse_num(t['text'])
            if not v:
                continue
            b, c = text_geom(t)
            for l in tk_lines:
                lp = l['pts'][0][1] if orient == 'v' else l['pts'][0][0]
                cp = c[1] if orient == 'v' else c[0]
                side = (b[0] + b[2] <= min(l['pts'][0][0], l['pts'][1][0]) + 2) if orient == 'v' else (b[1] >= max(l['pts'][0][1], l['pts'][1][1]) - 2)
                if abs(cp - lp) <= 3 and side:
                    cand.append(dict(i=t['i'], text=t['text'], pos=lp, value=v[0], pct='%' in t['text']))
                    break
        zero = [d for d in cand if d['value'] == 0]
        if len(cand) >= 3 and zero:
            z = zero[0]['pos']
            mirrored = False
            for d in cand:  # beyond zero (below for v, left for h) with a positive printed value -> negative
                if (d['pos'] > z + 0.5 if orient == 'v' else d['pos'] < z - 0.5) and d['value'] > 0:
                    d['value'] = -d['value']; mirrored = True
            n = len(cand); mx = sum(d['pos'] for d in cand) / n; my = sum(d['value'] for d in cand) / n
            sxx = sum((d['pos'] - mx) ** 2 for d in cand)
            a = sum((d['pos'] - mx) * (d['value'] - my) for d in cand) / sxx if sxx else 0
            if a:
                b0 = my - a * mx
                res = max(abs(d['value'] - (a * d['pos'] + b0)) / abs(a) for d in cand)
                value_axis = dict(orient='y' if orient == 'v' else 'x', pct=any(d['pct'] for d in cand), ticks=cand,
                                  fit=dict(a=a, b=b0), residual_pt=round(res, 3), source='tick_fallback',
                                  unsigned_negatives=mirrored)

    # ---- values per segment
    total_span = sum(s['rect'][2] if orient == 'v' else s['rect'][3] for s in stacks) or 1
    for st in stacks:
        span = st['rect'][3] if orient == 'v' else st['rect'][2]
        st['width_share'] = round((st['rect'][2] if orient == 'v' else st['rect'][3]) / total_span, 5)
        for s in st['segments']:
            ext = s['rect'][3] if orient == 'v' else s['rect'][2]
            if ctype in PCT_TYPES and span:
                s['share'] = round(ext / span, 5)
            if value_axis and value_axis['fit']['a']:
                a = value_axis['fit']['a']
                if orient == 'v':
                    s['value'] = round(abs(a) * s['rect'][3], 4)
                    s['value_range'] = sorted([round(a * (s['rect'][1] + s['rect'][3]) + value_axis['fit']['b'], 4),
                                               round(a * s['rect'][1] + value_axis['fit']['b'], 4)])
                else:
                    s['value'] = round(abs(a) * s['rect'][2], 4)

    # ---- values from labels when there is no value axis: value = k * extent, k fitted from numeric labels
    # attached to segments (segment extent) or to stacks (top/end label -> stack extent). Literal labels stay literal.
    def fit_from_labels(labels_):
        """k = value per pt. A label agrees with k when |k*extent - value| <= half a unit of its last digit + 2%.
        Non-% labels are used first; % labels only when a chart has no other numeric labels (280, 259)."""
        segs_by_id = {s['id']: s for st in stacks for s in st['segments']}
        st_by_id = {st['id']: st for st in stacks}
        obs = {False: [], True: []}
        for l in labels_:
            v = parse_num(l['text']) if l['attach'] else None
            if not v or v[0] == 0 or l['text'].strip().startswith('(') and '%' in l['text']:
                continue  # '(58%)' = share-of-stack annotation, not a value (parse_num misses its % flag)
            if l['role'] == 'segment':
                r = segs_by_id[l['attach']]['rect']
            elif l['role'] in ('stack_top', 'stack_end'):
                r = st_by_id[l['attach']]['rect']
            else:
                continue
            ext = r[3] if orient == 'v' else r[2]
            txt = l['text'].replace(',', '')
            dec = len(txt.split('.')[1].rstrip('%MBK)$ ')) if '.' in txt else 0
            if ext > 0.5:
                obs['%' in l['text']].append((abs(v[0]), ext, 0.5 * 10 ** -dec))
        o = obs[False] if len(obs[False]) >= 2 else obs[True]
        if len(o) < 2:
            return None
        best = None
        for v0, e0, _ in o:
            k = v0 / e0
            ok = [(v, e) for v, e, u in o if abs(k * e - v) <= u + 0.02 * v]
            if best is None or len(ok) > len(best[1]):
                best = (k, ok)
        k = sum(v for v, e in best[1]) / sum(e for v, e in best[1])  # least squares through 0 on the agreeing labels
        return dict(k=k, n=len(o), agree=round(len(best[1]) / len(o), 3), pct_labels=o is obs[True])

    # ---- labels: every string, with a role
    tick_ids = {tk['i'] for tk in (value_axis or {}).get('ticks', [])} if value_axis else set()
    for d in (vax or []):
        for t in texts:
            if t['text'] in d['values'] and t['i'] not in tick_ids:
                b, c = text_geom(t)
                # same column/row as an accepted tick -> also a tick (duplicate axes on dual-axis charts)
                if value_axis and any(abs((c[1] if orient == 'v' else c[0]) - tk['pos']) < 1.5 for tk in value_axis['ticks']):
                    tick_ids.add(t['i'])
    legend_sw = [o for o in other_fills if o['role'] == 'legend_swatch']
    base = max((st['rect'][1] + st['rect'][3] for st in stacks), default=0) if orient == 'v' else \
        min((st['rect'][0] for st in stacks), default=0)
    labels = []
    for t in texts:
        b, c = text_geom(t)
        role, attach = 'free', None
        if not t['text'].strip():
            role = 'blank'
        elif t['i'] in tick_ids:
            role = 'axis_tick'
        elif any(0 <= b[0] - (o['geom'][0] + o['geom'][2]) <= 12 and abs(c[1] - (o['geom'][1] + o['geom'][3] / 2)) <= 5
                 for o in legend_sw):
            role = 'legend'
        elif any(l['role'] in ('dashed_mark', 'series') and len(l['pts']) == 2 and abs(l['pts'][0][1] - l['pts'][1][1]) < 0.3
                 and min(l['pts'][0][0], l['pts'][1][0]) - 2 <= c[0] <= max(l['pts'][0][0], l['pts'][1][0]) + 2
                 and 0 <= l['pts'][0][1] - (b[1] + b[3]) <= 14 for l in lines):
            role = 'marker'  # value label sitting just above a horizontal marker line (NPS dashes on 40)
        else:
            for st in stacks:
                for s in st['segments']:
                    if not s.get('hairline') and inside(c, s['rect']):
                        role, attach = 'segment', s['id']
                        break
                if attach:
                    break
            if not attach:
                for st in stacks:
                    r = st['rect']
                    if orient == 'v':
                        if r[0] - 2 <= c[0] <= r[0] + r[2] + 2:
                            if -2 <= r[1] - (b[1] + b[3]) <= 18:
                                role, attach = 'stack_top', st['id']; st['label_ids']['top'].append(t['i'])
                            elif 0 <= b[1] - base <= 30 and abs(c[0] - (r[0] + r[2] / 2)) <= max(r[2] / 2, 4) + 2:
                                role, attach = 'category', st['id']; st['label_ids']['category'].append(t['i'])
                    else:
                        if r[1] - 2 <= c[1] <= r[1] + r[3] + 2:
                            if 0 <= b[0] - (r[0] + r[2]) <= 15:
                                role, attach = 'stack_end', st['id']; st['label_ids']['end'].append(t['i'])
                            elif 0 <= base - (b[0] + b[2]) <= 60:
                                role, attach = 'category', st['id']; st['label_ids']['category'].append(t['i'])
                    if attach:
                        break
        labels.append(dict(i=t['i'], text=t['text'], font=t['font'], size_pt=t['size_pt'], bold=t['bold'],
                           italic=t['italic'], underline=t['underline'], color=t['color'], x=round(t['x'], 3),
                           y=round(t['y'], 3), angle_deg=t['angle_deg'], m=t['m'], role=role, attach=attach,
                           strike_count=t.get('strike_count', 1), dup_i=t.get('dup_i', [])))

    label_fit = None
    if not value_axis:
        label_fit = fit_from_labels(labels)
        if label_fit and label_fit['agree'] >= 0.6:
            for st in stacks:
                for sg in st['segments']:
                    ext = sg['rect'][3] if orient == 'v' else sg['rect'][2]
                    sg['value'] = round(label_fit['k'] * ext, 4)
                    sg['value_source'] = 'label_fit'

    # 100% types: absolute value = share x the numeric label on top of the stack (column total), when there is one
    if ctype in PCT_TYPES:
        for st in stacks:
            # the column total is the first non-% number of the top label ('$50B (13%)' -> 50, 284); the nearest
            # top label to the stack wins when several strings sit above it
            tops = [l for l in labels if l['i'] in st['label_ids']['top'] + st['label_ids']['end']
                    and any(not n['pct'] for n in label_numbers(l['text']))]
            tops.sort(key=lambda l: -l['y'] if orient == 'v' else l['x'])
            if tops:
                tot = next(n['value'] for n in label_numbers(tops[0]['text']) if not n['pct'])
                st['total_label_value'] = tot
                for sg in st['segments']:
                    if 'share' in sg:
                        sg['value'] = round(sg['share'] * tot, 4); sg['value_source'] = 'share_x_total_label'

    # ---- round 3 (grill-2 Q4): cross-check every numeric label attached to a segment or a stack.
    # A label may carry two numbers ("3.0B (38%)", "$50B (13%)"); each is checked. For each label the candidate
    # meanings are computed, and ONE meaning per (chart, role, is_pct) is chosen by majority (the reference tool sets the label
    # content per chart: value | % of column | % of total | end position):
    #   value        segment value (extent x |a|, or label_fit k x extent); stack: sum of segment values
    #   end_value    the axis value at the far edge (top / right end) - floating bars and axes whose baseline != 0 (179, 289)
    #   share_stack  100 x segment extent / stack extent
    #   share_total  100 x segment area / all segments area (mosaic '% of total', 4, 53); stack: 100 x stack area / total
    #   share_width  stack only: 100 x stack width / total width (mosaic column % on top, 4)
    #   share_max    segment: 100 x extent / the largest stack extent (waterfall % of the start bar, 60, 74)
    # Agreement: |got - label| <= half a unit of the label's last digit + 2% of the label.
    segs_by_id = {sg['id']: sg for st in stacks for sg in st['segments']}
    st_by_id = {st['id']: st for st in stacks}
    area = lambda r: max(r[2], 0) * max(r[3], 0)
    tot_area = sum(area(sg['rect']) for st in stacks for sg in st['segments'] if not sg.get('hairline')) or 1
    tot_w = sum(st['rect'][2] if orient == 'v' else st['rect'][3] for st in stacks) or 1
    has_break_mark = any(L['role'] == 'break_mark' for L in lines)
    max_ext = max((st['rect'][3] if orient == 'v' else st['rect'][2] for st in stacks), default=0)
    fit_ = (value_axis or {}).get('fit') if value_axis and value_axis.get('scale', 'linear') != 'log' else None
    def end_val(r):
        if not fit_ or not fit_['a']:
            return None
        pos = r[1] if orient == 'v' else r[0] + r[2]
        return fit_['a'] * pos + fit_['b']
    def cands(l):
        out = {}
        if l['attach'] in segs_by_id:
            sg = segs_by_id[l['attach']]
            st = next(x for x in stacks if sg in x['segments'])
            out['value'] = sg.get('value')
            out['end_value'] = end_val(sg['rect'])
            span = st['rect'][3] if orient == 'v' else st['rect'][2]
            ext = sg['rect'][3] if orient == 'v' else sg['rect'][2]
            out['share_stack'] = 100 * ext / span if span else None
            out['share_total'] = 100 * area(sg['rect']) / tot_area
            out['share_max'] = 100 * ext / max_ext if max_ext else None   # % of the largest bar (waterfall 60, 74)
        else:
            st = st_by_id[l['attach']]
            sv = [sg.get('value') for sg in st['segments']]
            v = sum(sv) if sv and None not in sv else None
            if v is not None and any(sg.get('value_range') for sg in st['segments']):
                v = sum(sg['value'] for sg in st['segments'] if sum(sg.get('value_range') or [1, 1]) > 0)
            out['value'] = v
            out['end_value'] = end_val(st['rect'])
            if fit_ and fit_['a']:
                r_ = st['rect']; out['start_value'] = fit_['a'] * ((r_[1] + r_[3]) if orient == 'v' else r_[0]) + fit_['b']
                # a bar standing on a baseline whose axis value is not 0 (truncated axis: 95 starts at 2,000; 179 at
                # 3,000) shows its end value, not its drawn extent
                if abs(out['start_value']) > 0.01 * abs(out['end_value'] or 1) and                         abs(((r_[1] + r_[3]) if orient == 'v' else r_[0]) - base) <= 1.0:
                    out['value'] = out['end_value']
            out['share_total'] = 100 * sum(area(sg['rect']) for sg in st['segments']) / tot_area
            out['share_width'] = 100 * (st['rect'][2] if orient == 'v' else st['rect'][3]) / tot_w
        return {k: v for k, v in out.items() if v is not None}
    def agree(got, v, dec):
        return abs(abs(got) - abs(v)) <= 0.5 * 10 ** -dec + 0.02 * abs(v) + 1e-9
    obs = []
    for l in labels:
        if not l['attach'] or l['role'] not in ('segment', 'stack_top', 'stack_end'):
            continue
        for num in label_numbers(l['text']):
            obs.append((l, num, cands(l)))
    # two label-fitted meanings for charts with no value axis (round 3):
    #   affine_extent  value = k * extent + c  (every bar cut by a break mark: 188, 22 - the cut-off is c)
    #   position       value = a * far-edge position + b (floating columns labelled at both ends with no axis, 290;
    #                  a label under a bar uses the near edge)
    # each is a robust fit (every pair of non-% labels proposes one; the one most labels agree with is refitted on
    # its inliers) and is offered only if >= 60% of the labels agree with it.
    def geo(l):
        r = segs_by_id[l['attach']]['rect'] if l['attach'] in segs_by_id else st_by_id[l['attach']]['rect']
        ext = r[3] if orient == 'v' else r[2]
        far = r[1] if orient == 'v' else r[0] + r[2]
        near = r[1] + r[3] if orient == 'v' else r[0]
        c_ = RV.centre(l)
        below = (c_[1] > r[1] + r[3]) if orient == 'v' else (c_[0] < r[0])
        return ext, (near if below else far)
    if not value_axis:
        use_pct = sum(1 for l, num, c in obs if not num['pct']) < 3   # % values on a truncated bar chart (119)
        bb_ = [bbox_pts(L['pts']) for L in lines if L['role'] == 'break_mark']
        def on_broken(l):   # labels on a stack crossed by a break mark never feed a fit (85)
            sid = l['attach'] if l['attach'] in st_by_id else next(st['id'] for st in stacks if segs_by_id[l['attach']] in st['segments'])
            r = st_by_id[sid]['rect']
            return any(b[0] < r[0] + r[2] and r[0] < b[0] + b[2] and b[1] < r[1] + r[3] and r[1] < b[1] + b[3] for b in bb_)
        def st_broken(st):
            r = st['rect']
            return any(b[0] < r[0] + r[2] and r[0] < b[0] + b[2] and b[1] < r[1] + r[3] and r[1] < b[1] + b[3] for b in bb_)
        all_cut = stacks and all(st_broken(st) for st in stacks)   # one cut through every bar (188, 22): c = the cut
        pts_ = [(geo(l), num) for l, num, c in obs if num['pct'] == use_pct and (all_cut or not on_broken(l))]
        for nm, ix in (('affine_extent', 0), ('position', 1)):
            best = None
            for i1 in range(len(pts_)):
                for i2 in range(i1 + 1, min(len(pts_), i1 + 40)):
                    x1, n1 = pts_[i1][0][ix], pts_[i1][1]; x2, n2 = pts_[i2][0][ix], pts_[i2][1]
                    if abs(x1 - x2) < 2:
                        continue
                    a_ = (n2['value'] - n1['value']) / (x2 - x1); b_ = n1['value'] - a_ * x1
                    inl = [(g, n) for g, n in pts_ if agree(a_ * g[ix] + b_, n['value'], n['decimals'])]
                    if best is None or len(inl) > len(best):
                        best = inl
            if best and len(best) >= max(3, 0.6 * len(pts_)):
                f = RV.lsq([g[ix] for g, _ in best], [n['value'] for _, n in best])
                if f:
                    for l, num, c in obs:
                        if num['pct'] == use_pct:
                            c[nm] = f[0] * geo(l)[ix] + f[1]
                    label_fit_extra = dict(meaning=nm, a=f[0], b=f[1], inliers=len(best), n=len(pts_))
    chosen = {}
    for key in {(l['role'] == 'segment', num['pct']) for l, num, _ in obs}:
        grp = [(l, num, c) for l, num, c in obs if (l['role'] == 'segment', num['pct']) == key]
        names = ('share_stack', 'share_total', 'share_width', 'share_max', 'value', 'affine_extent', 'position') if key[1] else ('value', 'end_value', 'start_value', 'affine_extent', 'position')
        best = max(names, key=lambda nm: (sum(1 for l, num, c in grp if nm in c and agree(c[nm], num['value'], num['decimals'])),
                                          sum(1 for l, num, c in grp if nm in c), -names.index(nm)))
        chosen[key] = best
    checked = agree_n = 0; bad = []; meanings = collections.Counter(); unverifiable = []
    # a stack crossed by a break mark (// strokes, zig-zag, white break polygon) is drawn shorter than its value: its
    # labels cannot be verified from the geometry and are counted as unverifiable_broken, not as agree / disagree
    brk_boxes = [bbox_pts(L['pts']) for L in lines if L['role'] == 'break_mark'] +                 [o['geom'] for o in other_fills if o['role'] == 'mask' and o['kind'] == 'poly']
    def broken(stid):
        r = st_by_id[stid]['rect']
        return any(b[0] < r[0] + r[2] and r[0] < b[0] + b[2] and b[1] < r[1] + r[3] and r[1] < b[1] + b[3] for b in brk_boxes)
    for l, num, c in obs:
        nm = chosen[(l['role'] == 'segment', num['pct'])]
        got = c.get(nm)
        if got is None:
            # no geometric meaning available for this label (e.g. % labels over one-segment bars with no axis, 119):
            # it is counted as checked and NOT agreeing (it used to be skipped silently)
            checked += 1; meanings['unexplained'] += 1
            bad.append(dict(text=l['text'], attach=l['attach'], meaning='unexplained', recovered=None))
            continue
        stid = l['attach'] if l['attach'] in st_by_id else next(st['id'] for st in stacks if segs_by_id[l['attach']] in st['segments'])
        if broken(stid) and not agree(got, num['value'], num['decimals']) and nm != 'affine_extent':
            unverifiable.append(l['text'])
            continue
        checked += 1; meanings[nm] += 1
        if agree(got, num['value'], num['decimals']):
            agree_n += 1
        else:
            bad.append(dict(text=l['text'], attach=l['attach'], meaning=nm, recovered=round(got, 3)))
            if 'axis_break' in det and l['attach'] in st_by_id and len(st_by_id[l['attach']]['segments']) == 1 and not num['pct']:
                sg = st_by_id[l['attach']]['segments'][0]
                sg['value'] = abs(num['value']); sg['value_source'] = 'label (axis break)'
    label_meanings = {('segment' if k[0] else 'stack') + ('_pct' if k[1] else '_value'): v for k, v in chosen.items()}

    # non-stack types (grill-2 Q4): points, angles, polylines, area bands, gantt dates (src/recover_values.py)
    recovery = None
    if ctype in RV_TYPES:
        recovery = RV.recover(ctype, prims, labels, lines, det, sub['box_emu'])
        if ctype != 'combo_column_line':
            checked = agree_n = 0; bad = []; meanings = collections.Counter(); label_meanings = {}; unverifiable = []
        role_of = dict(pie='slice_label', points='point_label', polyline='series_point_label', area='segment')
        by_i = {l['i']: l for l in labels}
        for c in recovery['checks']:
            checked += 1; meanings[c['meaning']] += 1
            if c['ok']:
                agree_n += 1
            else:
                bad.append(dict(text=c['text'], meaning=c['meaning'], recovered=round(c['got'], 3) if c['got'] is not None else None))
            l = by_i.get(c['i'])
            if l is not None and l['role'] in ('free', 'segment', 'stack_top', 'stack_end', 'category'):
                l['role'] = role_of.get(recovery['kind'], l['role'])
        label_meanings.update({k: k for k in meanings})

    # ---- the full Label Role list (grill-2 Q5): every remaining 'free' string gets a role by geometry
    LR.assign(ctype, orient, labels, stacks, lines, recovery, sub['box_emu'], det)

    # ---- validation
    fills_total = sum(1 for p in prims if p['k'] in ('rect', 'poly', 'fillpath', 'fillellipse'))
    nonblank = [p for p in texts if p['text'].strip()]
    seg_fill = sum(1 for st in stacks for s in st['segments'] if not s.get('hairline'))
    roles = collections.Counter(o['role'] for o in other_fills)
    lab_roles = collections.Counter(l['role'] for l in labels)
    val = dict(strings_total=len(nonblank), strings_in_labels=sum(1 for l in labels if l['role'] != 'blank'),
               strings_by_role=dict(lab_roles), strings_attached=sum(1 for l in labels if l['attach']),
               fills_total=fills_total, fills_in_segments=seg_fill, fills_other_by_role=dict(roles),
               fills_unassigned=roles.get('other', 0) + (fills_total - seg_fill - sum(roles.values())),
               hairline_segments=sum(1 for st in stacks for s in st['segments'] if s.get('hairline')),
               segments_with_value=sum(1 for st in stacks for s in st['segments'] if 'value' in s or 'share' in s),
               segments_total=sum(len(st['segments']) for st in stacks),
               lines_by_role=dict(collections.Counter(l['role'] for l in lines)),
               numeric_labels_checked=checked, numeric_labels_agree=agree_n, numeric_label_mismatches=bad[:10],
               label_meanings=label_meanings, label_meaning_counts=dict(meanings),
               numeric_labels_unverifiable_broken=len(unverifiable))
    # grill-2 Q6: two flags. rebuild_ok = every Primitive is accounted for (the Trace Rebuild can draw the chart);
    # generate_ok = a Generate builder can learn from the spec: 0 free strings, 0 'other' pens, every data item valued,
    # every checkable numeric label agreeing (labels on broken bars are unverifiable and do not block).
    val['rebuild_ok'] = val['strings_in_labels'] == val['strings_total'] and val['fills_unassigned'] == 0
    if recovery and ctype in RV_TYPES and ctype != 'combo_column_line':
        it = recovery.get('items') or []
        keyv = {'pie': 'share', 'points': 'x', 'polyline': 'y_values', 'gantt': 'start', 'area': None}.get(recovery.get('kind'))
        if recovery.get('kind') == 'area':
            valued = all('value' in sg or 'share' in sg for st in stacks for sg in st['segments']) or bool(recovery.get('checks_n'))
            val['items_total'] = len(segs); val['items_valued'] = len(segs) if valued else 0
        else:
            val['items_total'] = len(it)
            val['items_valued'] = sum(1 for x in it if keyv and x.get(keyv) is not None and (keyv != 'y_values' or None not in x[keyv])
                                      and (recovery.get('kind') != 'points' or x.get('y') is not None))
    else:
        val['items_total'] = val['segments_total']; val['items_valued'] = val['segments_with_value']
    val['generate_ok'] = (val['strings_by_role'].get('free', 0) == 0 and val['lines_by_role'].get('other', 0) == 0
                          and val['items_total'] > 0 and val['items_valued'] == val['items_total']
                          and val['numeric_labels_agree'] == val['numeric_labels_checked'])
    val['ok'] = val['rebuild_ok']
    return dict(emf=emf, box_emu=sub['box_emu'], chart_type=ctype, variant=sub['variant'], features=sub['features'],
                orientation=orient, stacks=stacks, value_axis=value_axis, label_fit=label_fit,
                recovery=({k: v for k, v in recovery.items() if k != 'checks'} if recovery else None), labels=labels, lines=lines,
                other_fills=other_fills, validation=val)


def slide_spec(n, cat, style, derived):
    e = cat[n - 1]
    ps = style['per_slide'][str(n)]
    charts = [chart_spec(sc['emf'], sc, derived.get(sc['emf'], {})) for sc in e['sub_charts'] if sc.get('emf')]
    return dict(slide=n, mode='rebuild', contract='ADR-0006', title_text=e['title'], chart_type=e['chart_type'],
                variant=e['variant'], is_dashboard=e['is_dashboard'], layout=ps.get('layout'), title=ps.get('title'),
                subtitle=ps.get('subtitle'), source=ps.get('source'), native_extras=ps.get('native_extras'), charts=charts)


if __name__ == '__main__':
    args = sys.argv[1:] or ['rep']
    slides = REP if args == ['rep'] else [int(a) for a in args]
    cat, style, derived = load('catalog.json'), load('style.json'), load('_derived_features.json')
    os.makedirs(OUT, exist_ok=True)
    for n in slides:
        sp = slide_spec(n, cat, style, derived)
        json.dump(sp, open(os.path.join(OUT, 'slide%03d.json' % n), 'w', encoding='utf-8'), indent=1, ensure_ascii=False)
        for c in sp['charts']:
            v = c['validation']
            print('%3d %-24s %s ok=%s strings %d/%d attached %d free %d | fills %d seg %d other %s unassigned %d | stacks %d segs %d valued %d axis_res %s' % (
                n, c['chart_type'], c['emf'], v['ok'], v['strings_in_labels'], v['strings_total'], v['strings_attached'],
                v['strings_by_role'].get('free', 0), v['fills_total'], v['fills_in_segments'], v['fills_other_by_role'],
                v['fills_unassigned'], len(c['stacks']), v['segments_total'], v['segments_with_value'],
                c['value_axis']['residual_pt'] if c['value_axis'] else (c['label_fit'] or {}).get('agree')) + ' labels %d/%d' % (v['numeric_labels_agree'], v['numeric_labels_checked']))
