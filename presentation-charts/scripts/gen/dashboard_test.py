"""src/gen/dashboard_test.py - the picture test for the 43 dashboard slides (picture_test.py has no 'dashboard' slide list:
it selects slides by the primary chart_type, and a dashboard's panels are of several types).

  python src/gen/dashboard_test.py [slides...] [--phase all|build|render|score] [--budget 95] [--no-overlay]
  = python src/gen/picture_test.py dashboard <every is_dashboard slide of gen_data> ...   (same phases, outputs, bar)

Outputs: PROTO/gen/dashboard.pptx (one deck, overwritten), PROTO/gen/dashboard/slideNNN.png, gen_results/dashboard.json.
Nothing of picture_test, its thresholds or ADR-0020 is changed. `--list` prints the dashboard slides."""
import os, sys, json, glob
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import common as C   # noqa: E402


def dashboard_slides():
    out = []
    for p in sorted(glob.glob(os.path.join(C.GEN_DATA, 'slide*.json'))):
        d = json.load(open(p, encoding='utf-8'))
        if d.get('is_dashboard'):
            out.append(d['slide'])
    return out


def main():
    a = sys.argv[1:]
    if '--list' in a:
        print(dashboard_slides()); return
    skip = {a.index(k) + 1 for k in ('--phase', '--lock-timeout', '--budget') if k in a}
    nums = [x for i, x in enumerate(a) if not x.startswith('-') and i not in skip]
    rest = [x for i, x in enumerate(a) if x.startswith('-') or i in skip]
    phase = a[a.index('--phase') + 1] if '--phase' in a else 'all'
    if not nums and phase in ('all', 'build'):        # score without numbers = every slide not scored yet (picture_test rule)
        nums = [str(n) for n in dashboard_slides()]
    sys.argv = [sys.argv[0], 'dashboard'] + nums + rest
    import picture_test as PT
    PT.main()


if __name__ == '__main__':
    main()
