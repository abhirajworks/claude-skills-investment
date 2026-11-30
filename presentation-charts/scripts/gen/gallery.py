"""gallery.py - the 290 chart gallery slides as examples: list them, see one, copy one, or start new data from one.

    python scripts/gen/gallery.py list [chart_type]       # slide number, chart type(s), title
    python scripts/gen/gallery.py show N                  # where the picture and the data record of slide N are
    python scripts/gen/gallery.py copy N [N ...] [--out deck.pptx] [--render]
                                                          # rebuild gallery slides from their data (editable shapes)
    python scripts/gen/gallery.py data N [--out file.json]
                                                          # slide N's data record: a template for new numbers

Pictures: reference/gallery/slideNNN.jpg (or ../slides/slideNNN.png in the build project).
Data: gen_data/slideNNN.json (what a user would hand over: text, values, colours, options; no drawn positions except the
gallery chart settings plot_area / bar_gap / cluster_gap, ADR-0022).
A copy is close to the original, not a pixel copy (pass rates per family: types/<family>.md, "Known limits").
To make a chart like slide N with new numbers: `data N --out x.json`, change the values and texts in x.json, then
`copy` cannot take a file - use the family command in types/<family>.md with the full record (its "Full record" section),
or simply describe the wanted chart and use the family's short form.
"""
import os, sys, json, glob, importlib.util

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.dirname(HERE))
import common as C  # noqa: E402

FRAMEWORK = {'common', 'layout', 'extract_data', 'picture_test', 'render_lock', 'gallery', 'dashboard_test'}


PACK_RANGES = [(1, 58), (59, 116), (117, 174), (175, 232), (233, 290)]   # gallery picture packs (src/build_portable.py)


def pack_of(n):
    return next(k + 1 for k, (lo, hi) in enumerate(PACK_RANGES) if lo <= n <= hi)


def picture(n):
    for p in (os.path.join(C.W, 'reference', 'gallery', 'slide%03d.jpg' % n),
              os.path.join(C.ROOT, 'slides', 'slide%03d.png' % n)):
        if os.path.exists(p):
            return p
    idx = os.path.join(C.W, 'reference', 'chart-library-index.json')   # upload version: the chart library PDF
    if os.path.exists(idx):
        page = json.load(open(idx, encoding='utf-8'))['slide_to_page'].get(str(n))
        pdf = os.path.join(C.W, 'reference', 'chart-library.pdf')
        if page:
            return '%s  (page %d: Read it with pages "%d"; the slide is one of the pictures on that page)' % (pdf, page, page)
    return None


def page(n):
    p = os.path.join(C.GEN_DATA, 'slide%03d.json' % n)
    if not os.path.exists(p):
        raise SystemExit('no data for gallery slide %d (%s)' % (n, p))
    return json.load(open(p, encoding='utf-8'))


_REG = {}


def registry():
    """chart_type -> family module (every builder in this folder)."""
    if not _REG:
        for p in sorted(glob.glob(os.path.join(HERE, '*.py'))):
            fid = os.path.splitext(os.path.basename(p))[0]
            if fid in FRAMEWORK or fid.startswith(('_', 'stub_')):
                continue
            try:
                spec = importlib.util.spec_from_file_location('gal_family_' + fid, p)
                m = importlib.util.module_from_spec(spec)
                spec.loader.exec_module(m)
            except BaseException:
                continue
            if hasattr(m, 'TYPES') and hasattr(m, 'build'):
                for t in m.TYPES:
                    _REG.setdefault(t, m)
    return _REG


def clean(pg):
    """keep only user-level input: drop any drawn-position field the extractor may have left (as the test harness does)."""
    try:
        import picture_test as PT
        return PT.clean_page(pg)[0]
    except Exception:
        return pg


def cmd_list(t=None):
    for n in range(1, 291):
        p = os.path.join(C.GEN_DATA, 'slide%03d.json' % n)
        if not os.path.exists(p):
            continue
        pg = json.load(open(p, encoding='utf-8'))
        types = sorted({c.get('chart_type', '?') for c in pg.get('charts', [])}) or [pg.get('chart_type', '?')]
        if t and t not in types and t != pg.get('chart_type'):
            continue
        title = pg.get('title') or ''
        if isinstance(title, dict):
            title = title.get('text', '')
        print('%3d  %-40s %s' % (n, ', '.join(types)[:40], str(title)[:70]))


def cmd_show(n):
    pg = page(n)
    t = pg.get('title') or ''
    print('slide %d: %s' % (n, t.get('text', '') if isinstance(t, dict) else t))
    print('chart types: %s' % ', '.join(c.get('chart_type', '?') for c in pg.get('charts', [])))
    print('picture: %s' % (picture(n) or 'not installed: get presentation-charts-gallery-%d.zip (see INSTALL.md) and unzip it '
                                          'into the skills folder' % pack_of(n)))
    print('data:    %s' % os.path.join(C.GEN_DATA, 'slide%03d.json' % n))


def cmd_data(n, out=None):
    s = json.dumps(page(n), indent=1, ensure_ascii=False)
    if out:
        open(out, 'w', encoding='utf-8').write(s)
        print('wrote %s' % out)
    else:
        print(s)


def cmd_copy(slides, out=None, render=False):
    out = out or os.path.join(C.GEN_PROTO, 'gallery_copy.pptx')
    prs = C.new_deck()
    errors = []
    for n in slides:
        pg = clean(page(n))
        sl = C.add_slide(prs, pg.get('layout') or 'slideLayout11.xml')
        C.furniture(sl, pg)
        for k, ch in enumerate(pg.get('charts', [])):
            m = registry().get(ch.get('chart_type'))
            if m is None:
                errors.append('slide %d chart %d: no builder for %s' % (n, k, ch.get('chart_type')))
                continue
            try:
                m.build(prs, C.Job(slide=sl, box_emu=C.chart_box(ch), chart=ch, page=pg))
            except Exception as ex:
                errors.append('slide %d chart %d: %s refused or failed: %s' % (n, k, ch.get('chart_type'), ex))
    os.makedirs(os.path.dirname(os.path.abspath(out)), exist_ok=True)
    prs.save(out)
    print('built %d slide(s) -> %s' % (len(slides), out))
    for e in errors:
        print('warning: ' + e)
    if render:
        ps1 = os.path.join(C.W, 'scripts', 'render_pptx.ps1')
        if not os.path.exists(ps1):
            ps1 = os.path.join(C.W, 'scripts', 'render_pptx.ps1')
        png = os.path.splitext(out)[0]
        os.makedirs(png, exist_ok=True)
        import subprocess
        r = subprocess.run(['powershell', '-NoProfile', '-ExecutionPolicy', 'Bypass', '-File', ps1, '-Pptx', out, '-OutDir', png],
                           capture_output=True, text=True, timeout=170)
        print('rendered -> %s' % png if r.returncode == 0 else 'render failed (exit %d): %s' % (r.returncode, (r.stderr or r.stdout)[-300:]))
    return 0


def main(a):
    if not a or a[0] not in ('list', 'show', 'copy', 'data'):
        print(__doc__)
        return 1
    opt = lambda k: a[a.index(k) + 1] if k in a and a.index(k) + 1 < len(a) else None
    nums = [int(x) for x in a[1:] if x.isdigit()]
    if a[0] == 'list':
        cmd_list(a[1] if len(a) > 1 and not a[1].isdigit() else None)
    elif not nums:
        print('give a slide number (1-290)')
        return 1
    elif a[0] == 'show':
        cmd_show(nums[0])
    elif a[0] == 'data':
        cmd_data(nums[0], opt('--out'))
    else:
        return cmd_copy(nums, opt('--out'), '--render' in a)
    return 0


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
