"""src/gen/column_make.py - make a reference-tool-style column chart deck from plain data.

    python src/gen/column_make.py spec.json [--out deck.pptx] [--render] [--png-dir DIR]

spec.json = one spec (see column_data.py) or {"slides": [spec, ...]} / a list of specs: one slide each.
Default output: <scratchpad proto>/gen/column_new.pptx (one deck, overwritten). --render exports PNGs next to it
(PowerPoint, one render at a time through the shared render lock). Prints the builder warnings.
Refuses to write under C:\\Users\\example-user\\tester (project rule: decks and renders live under the scratchpad proto folder).
"""
import os, sys, json, subprocess, glob
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE); sys.path.insert(0, os.path.dirname(HERE))
import common as C                   # noqa: E402
import column                        # noqa: E402
import column_data as D              # noqa: E402

FORBIDDEN = os.path.normcase(r'C:\Users\example-user\tester') + os.sep


def _guard(path):
    p = os.path.normcase(os.path.abspath(path))
    if p.startswith(FORBIDDEN):
        raise SystemExit('refusing to write %s: decks and renders must go under the scratchpad proto folder' % path)


def build_deck(specs, out):
    _guard(out)
    prs = C.new_deck()
    allw = []
    for n, spec in enumerate(specs, 1):
        page, chart, warn = D.make_page(spec)
        sl = C.add_slide(prs, page.get('layout') or 'slideLayout11.xml')
        C.furniture(sl, page)
        column.build(prs, C.Job(slide=sl, box_emu=C.chart_box(chart), chart=chart, page=page))
        allw.append((n, warn))
    os.makedirs(os.path.dirname(os.path.abspath(out)), exist_ok=True)
    prs.save(out)
    return allw


def render(deck, png_dir, lock_timeout=90.0):
    _guard(png_dir)
    from render_lock import RenderLock
    os.makedirs(png_dir, exist_ok=True)
    for f in glob.glob(os.path.join(png_dir, 'slide*.png')):
        os.remove(f)
    with RenderLock(owner='column_make', timeout=lock_timeout):
        subprocess.run(['powershell', '-NoProfile', '-ExecutionPolicy', 'Bypass', '-File',
                        os.path.join(C.W, 'scripts', 'render_pptx.ps1'), '-Pptx', deck, '-OutDir', png_dir],
                       stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, timeout=100)
    return sorted(glob.glob(os.path.join(png_dir, 'slide*.png')))


def main(argv):
    if not argv or argv[0].startswith('-'):
        print(__doc__); return 2
    spec = json.load(open(argv[0], encoding='utf-8-sig'))      # a file saved with a BOM (PowerShell 5.1) reads too
    specs = spec['slides'] if isinstance(spec, dict) and 'slides' in spec else (spec if isinstance(spec, list) else [spec])
    out = os.path.join(C.GEN_PROTO, 'column_new.pptx')
    if '--out' in argv:
        out = argv[argv.index('--out') + 1]
    try:
        warns = build_deck(specs, out)
    except D.SpecError as ex:
        print('SPEC ERROR:', ex); return 1
    for n, w in warns:
        for x in w:
            print('slide %d: %s' % (n, x))
    print('wrote', out)
    if '--render' in argv:
        pd = argv[argv.index('--png-dir') + 1] if '--png-dir' in argv else os.path.splitext(out)[0]
        pngs = render(out, pd)
        print('rendered %d png -> %s' % (len(pngs), pd))
    return 0


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
