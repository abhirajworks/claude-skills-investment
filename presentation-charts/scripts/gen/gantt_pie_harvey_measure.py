import sys, json, os
sys.path.insert(0, os.path.dirname(__file__))
import gantt_pie_harvey_transcribe as T, common as C
src = open(T.__file__, encoding='utf-8').read()
# reuse gantt_from_spec internals: replicate E by calling it and reading its record? it drops E; recompute quickly
import types
code = src.split('def gantt_from_spec(n, ci=0):')[1].split('    ncol = len(E) - 2')[0]
for n in (45,135,165,187,199,253):
    ns = dict(T.__dict__)
    body = 'def f(n, ci=0):\n' + code + '    return E, L0, R0, T0, B0, xt0\n'
    exec(body, ns)
    E, L0, R0, T0, B0, xt0 = ns['f'](n)
    gd = json.load(open(os.path.join(C.GEN_DATA, 'slide%03d.json' % n), encoding='utf-8'))['charts'][0]
    pa = gd['options'].get('plot_area'); pl = gd['placement_emu']
    TW = R0 - L0
    sh = [round((E[i+1]-E[i])/TW, 4) for i in range(len(E)-2)]
    print(n, 'frame', round(L0,2), round(T0,2), round(R0,2), round(B0,2), 'plot_area', pa, 'shares', sh, 'xt0', round(xt0,2))
print('--- header')
import gantt_pie_harvey_gallery as G
code2 = src.split('def gantt_from_spec(n, ci=0):')[1].split('    ncol = len(E) - 2')[0]
for n in (45,135,165,187,199,253):
    ns = dict(T.__dict__)
    exec('def f(n, ci=0):\n' + code2 + '    return hb, T0, B0\n', ns)
    hb, T0, B0 = ns['f'](n)
    rec = G.GANTT[n]
    print(n, 'hdr', round(hb-T0,2), 'H', round(B0-T0,2), 'frac', round((hb-T0)/(B0-T0),4), 'tiers', len(rec['time']['tiers']), 'size', rec['size_pt'], 'rows', len(rec['rows']))
