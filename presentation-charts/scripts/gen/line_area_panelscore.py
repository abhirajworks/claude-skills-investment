"""src/gen/line_area_panelscore.py - score only the line / area PANELS of the family's slides (dashboards 239, 251, 263).

picture_test scores a dashboard slide as a whole, so a wrong column or waterfall panel fails the slide for the line
family. This script reads the result file picture_test already wrote (gen_results/line_area.json, ceiling-relative
verdicts per element, each element carries `ch` = the chart index on the slide) and counts only the elements of the
line / area charts. It builds, renders and scores nothing and writes no deck; it changes no threshold.
S1 (missing elements) is not attributed to a chart by picture_test, so it is shown for the whole slide.

    python src/gen/picture_test.py line_area --phase score     # first
    python src/gen/line_area_panelscore.py [slides...]
"""
import os, sys, json
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import common as C                    # noqa: E402

TYPES = {'line', 'area_stacked', 'area_100'}


def main(argv):
    res = json.load(open(os.path.join(C.W, 'gen_results', 'line_area.json'), encoding='utf-8'))
    only = {int(a) for a in argv if a.isdigit()}
    print('slide panels   PASS  S1mis(slide)       S2      S2w       S3        S4   not ok (panel)')
    npass = 0
    n_ = 0
    slides = res['slides'].values() if isinstance(res['slides'], dict) else res['slides']
    for s in slides:
        n = s['slide']
        if only and n not in only:
            continue
        pg = json.load(open(os.path.join(C.GEN_DATA, 'slide%03d.json' % n), encoding='utf-8'))
        mine = {i for i, ch in enumerate(pg.get('charts', [])) if ch.get('chart_type') in TYPES}
        cnt = {}
        bad = []
        for k in ('S2', 'S2r', 'S2w', 'S3', 'S4'):
            es = [e for e in s.get(k) or [] if isinstance(e, dict) and e.get('ch') in mine]
            ok = [e for e in es if e.get('ok')]
            cnt[k] = (len(ok), len(es))
            bad += ['%s %s' % (k, (e.get('text') or e.get('role') or e.get('kind') or '')) for e in es if not e.get('ok')][:4]
        ok_all = all(a == b for a, b in cnt.values())
        n_ += 1
        npass += ok_all
        print('%-5d %-8d %-5s %-18d %8s %8s %8s %9s   %s' % (
            n, len(mine), 'PASS' if ok_all else 'FAIL', len(s.get('S1_missing') or []),
            '%d/%d' % cnt['S2'], '%d/%d' % cnt['S2w'], '%d/%d' % cnt['S3'], '%d/%d' % cnt['S4'], '; '.join(bad)))
    print('panel verdict (S2, S2r, S2w, S3, S4 of the line / area charts only): %d / %d slides pass' % (npass, n_))


if __name__ == '__main__':
    main(sys.argv[1:])
