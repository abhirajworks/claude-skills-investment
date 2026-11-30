"""src/gen/stacked_column_100_geocheck.py - DIAGNOSTIC for the stacked_column_100 builder (not a builder: no build/TYPES).

Builds each chart IN MEMORY (nothing is saved, no deck, no render) and compares the positions the builder computes with
the original Rebuild Spec, string by string and fill by fill. Two modes:
  default   the builder exactly as picture_test runs it (gen_data only)
  --oracle  the same builder, but the two layout SETTINGS a user sets in gallery (plot frame, bar slots) are read from the
            spec and passed as `override`. Everything else still comes from gen_data. This separates "settings not in
            the data" from "a builder rule is wrong". It reads the spec on purpose, like _selftest_trace.py.
Usage: python src/gen/stacked_column_100_geocheck.py [--oracle] [--roles] [slides...]
"""
import os, sys, json, math
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE); sys.path.insert(0, os.path.dirname(HERE))
import common as C                      # noqa: E402
import extract_data as X                # noqa: E402
import rebuild as RB                    # noqa: E402
import importlib.util                   # noqa: E402
from collections import defaultdict     # noqa: E402

_spec = importlib.util.spec_from_file_location('sc100', os.path.join(HERE, 'stacked_column_100.py'))
B = importlib.util.module_from_spec(_spec); _spec.loader.exec_module(B)

REC = dict(text=[], rect=[], path=[])
_orig = (RB.add_label, RB.add_rect, RB.add_path)


def _lab(slide, ox, oy, L, name):
    REC['text'].append(dict(text=L['text'], x=L['x'], y=L['y'], name=name)); return _orig[0](slide, ox, oy, L, name)


def _rect(slide, ox, oy, r, fill, name):
    REC['rect'].append(dict(r=r, fill=fill, name=name)); return _orig[1](slide, ox, oy, r, fill, name)


def _path(slide, ox, oy, sub, fill, pen, name):
    REC['path'].append(dict(sub=sub, fill=fill, pen=pen, name=name)); return _orig[2](slide, ox, oy, sub, fill, pen, name)


RB.add_label, RB.add_rect, RB.add_path = _lab, _rect, _path


def oracle(ch_spec):
    bw, bh = ch_spec['box_emu'][2] / 12700, ch_spec['box_emu'][3] / 12700
    rs = [s['rect'] for s in ch_spec['stacks']]
    y0 = min(r[1] for r in rs); y1 = max(r[1] + r[3] for r in rs)
    x0 = min(r[0] for r in rs); x1 = max(r[0] + r[2] for r in rs)
    ax = [l for l in ch_spec['lines'] if l['role'] == 'axis' and abs(l['pts'][0][0] - l['pts'][-1][0]) < .1]
    hx = [l for l in ch_spec['lines'] if l['role'] == 'axis' and abs(l['pts'][0][1] - l['pts'][-1][1]) < .1]
    if len(rs) > 1:
        g = (rs[-1][0] - rs[0][0]) / (len(rs) - 1) - rs[0][2]
    else:
        g = 0
    L = ax[0]['pts'][0][0] if ax else x0 - g / 2
    R = max(max(p[0] for p in hx[0]['pts']), x1) if hx else x1 + g / 2
    return dict(plot_frac=[L / bw, y0 / bh, R / bw, y1 / bh], x_slots=[(r[0], r[2]) for r in rs])


def check(n, use_oracle=False, prs=None):
    pg = json.load(open(os.path.join(C.GEN_DATA, 'slide%03d.json' % n), encoding='utf-8'))
    sp = X.load_spec(n)
    prs = prs or C.new_deck()
    res = []
    for k, (ch, chs) in enumerate(zip(pg['charts'], sp['charts'])):
        if ch.get('chart_type') not in B.TYPES:
            continue
        for v in REC.values():
            v.clear()
        sl = C.add_slide(prs)
        job = C.Job(slide=sl, box_emu=C.chart_box(ch), chart=ch, page=pg)
        B.build(prs, job, oracle(chs) if use_oracle else None)
        gen = [dict(t) for t in REC['text']]
        for L in chs['labels']:
            if L['role'] == 'blank' or not L['text'].strip():
                continue
            c = [t for t in gen if not t.get('u') and t['text'] == L['text']]
            if not c:
                res.append(dict(n=n, k=k, role=L['role'], text=L['text'], miss=True)); continue
            b = min(c, key=lambda t: (t['x'] - L['x']) ** 2 + (t['y'] - L['y']) ** 2)
            b['u'] = True
            res.append(dict(n=n, k=k, role=L['role'], text=L['text'], dx=round(b['x'] - L['x'], 2), dy=round(b['y'] - L['y'], 2)))
        for s in chs['stacks']:
            for g in s['segments']:
                r = g['rect']
                c = [q for q in REC['rect'] if q['fill'].upper() == g['fill'].upper()]
                if not c:
                    res.append(dict(n=n, k=k, role='FILL', text=g['fill'], miss=True)); continue
                b = min(c, key=lambda q: sum(abs(q['r'][i] - r[i]) for i in range(4)))
                res.append(dict(n=n, k=k, role='FILL', text=g['id'], dx=round(max(abs(b['r'][i] - r[i]) for i in range(4)), 2), dy=0))
        for o in chs['other_fills']:
            gm = o.get('geom')
            c = [q for q in REC['rect'] if q['fill'].upper() == o['fill'].upper()]
            if not c or not gm or o['kind'] != 'rect':
                res.append(dict(n=n, k=k, role='OFILL:' + str(o.get('role')), text=o['fill'], miss=not c)); continue
            b = min(c, key=lambda q: sum(abs(q['r'][i] - gm[i]) for i in range(4)))
            res.append(dict(n=n, k=k, role='OFILL:' + str(o.get('role')), text=o['fill'], dx=round(b['r'][0] - gm[0], 2), dy=round(b['r'][1] - gm[1], 2)))
    return res


def main():
    a = sys.argv[1:]
    orc = '--oracle' in a
    roles = '--roles' in a
    slides = [int(x) for x in a if x.isdigit()]
    if not slides:
        cat = json.load(open(os.path.join(C.W, 'reference', 'catalog.json'), encoding='utf-8'))
        slides = sorted({s['slide'] for s in cat for sc in s['sub_charts'] if sc['chart_type'] in B.TYPES})
    prs = C.new_deck()
    agg = defaultdict(lambda: [0, 0, 0])
    per = {}
    for n in slides:
        try:
            r = check(n, orc, prs)
        except Exception as ex:
            import traceback
            print(n, 'ERROR', repr(ex), traceback.format_exc().splitlines()[-3]); continue
        ok = sum(1 for e in r if not e.get('miss') and abs(e['dx']) <= 0.75 and abs(e['dy']) <= 0.75)
        per[n] = (ok, len(r))
        for e in r:
            a_ = agg[e['role']]
            a_[1] += 1
            if e.get('miss'):
                a_[2] += 1
            elif abs(e['dx']) <= 0.75 and abs(e['dy']) <= 0.75:
                a_[0] += 1
        if not roles:
            bad = [e for e in r if e.get('miss') or abs(e['dx']) > 0.75 or abs(e['dy']) > 0.75]
            print('%3d  %d/%d within 0.75 pt' % (n, ok, len(r)))
            for e in bad[:int(os.environ.get('GEO_SHOW', '12'))]:
                print('      %-18s %-26r %s' % (e['role'], e['text'][:26], 'MISSING' if e.get('miss') else 'd=(%.2f, %.2f)' % (e['dx'], e['dy'])))
    print('\nper role (ok / total / missing):')
    for k, (o, t, m) in sorted(agg.items(), key=lambda kv: -kv[1][1]):
        print('  %-24s %4d / %4d  missing %d' % (k, o, t, m))
    tot = [sum(v[i] for v in agg.values()) for i in range(3)]
    print('ALL %d / %d (missing %d)  mode=%s' % (tot[0], tot[1], tot[2], 'oracle settings' if orc else 'builder defaults'))


if __name__ == '__main__':
    main()
