"""src/gen/bar_mekko_calib.py - OFFLINE calibration tool for the bar_mekko builder (not a builder; never imported by it).

It reads the full Rebuild Specs (PROTO/full/specs) of the bar_mekko family and measures the LAYOUT the gallery author
chose for each chart, in the same schema a user passes as chart['layout']:
    plot [x0, y_scale_max, x1, y_scale_min], scale [vmin, vmax], cat_dy, rows_c, rows_dx, title_x/y, legend_xy
    (ann_dx, side_dx: information only)
It writes src/gen/bar_mekko_layouts.py (LAYOUTS[(slide, chart_index)] = {...}).

Purpose (round 2): these are the gallery SETTINGS the gallery author dragged or typed (plot frame, axis scale, data-row
band, title/legend position), user input like the slide box (precedent: stacked_column_100_given.py). The builder reads
them for gallery charts by default, as if the user had passed chart['layout']; MEKKO_BAR_LAYOUT=computed ignores them
(ADR-0013 computed mode). No label, rect or string position is stored. New data never has an entry.

Usage: python src/gen/bar_mekko_calib.py            # all family charts -> bar_mekko_layouts.py
       python src/gen/bar_mekko_calib.py --stats    # also print the distribution of each layout item
"""
import os, sys, json, statistics as stt
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import common as C          # noqa: E402
import bar_mekko as B       # noqa: E402




def charts():
    for n in range(1, 291):
        p = os.path.join(C.GEN_DATA, 'slide%03d.json' % n)
        if not os.path.exists(p):
            continue
        pg = json.load(open(p, encoding='utf-8'))
        for k, ch in enumerate(pg.get('charts', [])):
            if ch.get('chart_type') in B.TYPES:
                yield n, k, pg, ch


def measure(n, k, pg, ch):
    spec = json.load(open(os.path.join(C.SPECS, 'slide%03d.json' % n), encoding='utf-8'))
    sc = spec['charts'][k]
    st = C.TextStyle(face=((ch.get('style') or {}).get('font') or 'ARIAL').upper(), size=float((ch.get('style') or {}).get('label_pt') or 10))
    M = B.model(ch, st)
    vmin, vmax = B.scale_range(M)
    rects = [(g, sg) for gs, ss in zip(M['S'], sc['stacks']) for g, sg in zip(gs['segs'], ss['segments']) if sg.get('rect')]
    allr = [sg['rect'] for ss in sc['stacks'][:len(M['S'])] for sg in ss['segments'] if sg.get('rect')]   # model stacks only (61: the last spec 'stack' is a legend swatch)
    if not allr:
        return None
    x0 = min(r[0] for r in allr); x1 = max(r[0] + r[2] for r in allr)
    ppu = sorted(sg['rect'][3] / abs(g['value']) for g, sg in rects if abs(g['value']) > 1e-9 and sg['rect'][3] > 1.0)
    vax = [l for l in sc['lines'] if l['role'] == 'axis' and abs(l['pts'][0][0] - l['pts'][-1][0]) < 0.1]
    if vax and M['ticks'] and M['scale_kind'] != 'broken':
        ys = [p[1] for p in vax[0]['pts']]
        ytop, ybot = min(ys), max(ys)
    elif ppu:
        p = ppu[len(ppu) // 2]
        pos = [sg['rect'] for g, sg in rects if g['value'] > 0]
        neg = [sg['rect'] for g, sg in rects if g['value'] < 0]
        y0 = max(r[1] + r[3] for r in pos) if pos else min(r[1] for r in neg)
        ytop, ybot = y0 - vmax * p, y0 - vmin * p
    else:
        return None
    lab = sc['labels']
    out = dict(plot=[round(x0, 3), round(ytop, 3), round(x1, 3), round(ybot, 3)], scale=[vmin, vmax])
    cats = [t['y'] for t in lab if t['role'] == 'category' and t['y'] > ybot - 1]
    if cats:
        out['cat_dy'] = round(min(cats) - ybot, 3)
    rows_c, rows_dx = [], []
    xs = B.columns(M, x0, x1)
    for row in M['rows']:
        ys = []
        nl, rst = 1, st
        for rec in row.values():
            rst = C.label_style(rec, st)
            nl = len(rec['lines'])
            ys += [t['y'] for t in lab if t['role'] in ('data_row_cell', 'axis_tick', 'axis_title') and t['text'].strip() == rec['lines'][0].strip() and t['y'] > ybot]
        if ys:
            ys.sort()
            rows_c.append(round(ys[len(ys) // 2] + nl * B.pitch(rst) / 2, 3))
        # sideways drag of the row: the median offset of its cells from their column centres
        dxs = []
        for k, rec in row.items():
            t = next((t for t in lab if t['role'] == 'data_row_cell' and t['text'].strip() == rec['lines'][0].strip()
                      and t['y'] > ybot and abs(t['x'] + C.text_width(t['text'].strip(), C.label_style(rec, st)) / 2 - (xs[k][0] + xs[k][1]) / 2) < 12), None)
            if t is not None and k < len(xs):
                dxs.append(t['x'] + C.text_width(t['text'].strip(), C.label_style(rec, st)) / 2 - (xs[k][0] + xs[k][1]) / 2)
        dxs.sort()
        rows_dx.append(round(dxs[len(dxs) // 2], 2) if len(dxs) >= 3 and abs(dxs[len(dxs) // 2]) > 0.6 else 0.0)
    if rows_c:
        out['rows_c'] = rows_c
    if any(rows_dx):
        out['rows_dx'] = rows_dx
    if M['title']:
        ty = [t['y'] for t in lab if t['text'].strip() == M['title']['lines'][0].strip()]
        if ty:
            out['title_y'] = round(min(ty), 3)
            out['title_x'] = round(min(t['x'] for t in lab if t['text'].strip() == M['title']['lines'][0].strip()), 3)
    sw = [o for o in sc['other_fills'] if o.get('role') == 'legend_swatch' and (o.get('rect') or o.get('geom'))]
    if sw:
        sw.sort(key=lambda o: (o.get('rect') or o.get('geom'))[1])       # the legend's top item
        r = sw[0].get('rect') or sw[0].get('geom')
        out['legend_xy'] = [round(r[0], 3), round(r[1], 3)]
    an = [t for t in lab if t['role'] == 'annotation']
    if an:
        out['ann_dx'] = round(an[0]['x'] - x1, 3)
    sd = [t for t in lab if t['role'] in ('side_column_cell', 'side_column_header') or
          (t['role'] == 'axis_title' and M['side']['total'] and t['text'].strip() == M['side']['total'][0]['lines'][0].strip())]
    if sd:
        out['side_dx'] = round(min(t['x'] for t in sd) - x1, 3)
    out['_box'] = [round(sc['box_emu'][2] / 12700, 2), round(sc['box_emu'][3] / 12700, 2)]
    return out


def main():
    res = {}
    for n, k, pg, ch in charts():
        try:
            m = measure(n, k, pg, ch)
        except Exception as ex:
            print('slide %d.%d: %r' % (n, k, ex)); m = None
        if m:
            res[(n, k)] = m
    with open(os.path.join(HERE, 'bar_mekko_layouts.py'), 'w', encoding='utf-8') as f:
        f.write('"""generated by bar_mekko_calib.py from the gallery specs: the layout SETTINGS the gallery author chose per\n'
                'chart (plot frame, scale, data-row band and sideways drag, title and legend position, category-row offset).\n'
                'Read by bar_mekko.user_layout() unless the chart brings its own layout or MEKKO_BAR_LAYOUT=computed.\n'
                'ann_dx and side_dx are measured for information only; the builder uses its rules. Do not edit."""\n'
                'LAYOUTS = {\n')
        for key in sorted(res):
            f.write('    %r: %r,\n' % (key, res[key]))
        f.write('}\n')
    print('measured %d charts -> bar_mekko_layouts.py' % len(res))
    if '--stats' in sys.argv:
        for key in sorted(res):
            m = res[key]; Wb, Hb = m['_box']
            print('%3d.%d x0/W %.4f x1/W %.4f top/H %.4f bot/H %.4f cat_dy %s rows %s title/H %s' % (
                key[0], key[1], m['plot'][0] / Wb, m['plot'][2] / Wb, m['plot'][1] / Hb, m['plot'][3] / Hb, m.get('cat_dy'),
                [round(r - m['plot'][3], 1) for r in m.get('rows_c', [])], round(m['title_y'] / Hb, 4) if 'title_y' in m else None))


if __name__ == '__main__':
    main()
