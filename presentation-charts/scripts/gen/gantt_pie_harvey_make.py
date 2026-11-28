"""gantt_pie_harvey_make.py - make one gantt, pie or harvey_ball_table chart from a JSON file of the user's data.

  python src/gen/gantt_pie_harvey_make.py data.json [--out deck.pptx] [--render]

--render also draws the slide to a PNG next to the deck (<deck without .pptx>/slide001.png; PowerPoint without a window,
one render at a time through the render lock) so the result can be looked at.

data.json:
  {"chart_type": "pie" | "gantt" | "harvey_ball_table",
   "title": "...", "subtitle": "...", "source": "Source: ...",
   "style": {"font": "CENTURY GOTHIC", "label_pt": 12},          (optional)
   "placement_emu": [x, y, w, h],                                 (optional: the chart box on the slide)
   "options": {"plot_area": {"L": 6, "T": 8, "R": 640, "B": 372, "unit": "pt"},     (optional: a gantt's table frame in pt, chart box origin)
               "label_col_share": [0.26, 0.14]},                                     (optional: a gantt's label column widths, shares of the table width)
   "user": { ...the record of that type, see gen_status/gantt_pie_harvey.md... }}

Writes one slide deck (default: PROTO/gen/gantt_pie_harvey_make.pptx, overwritten each run). Warnings (repairs the
builder made) are printed as "warning: ..." lines; invalid input prints "error: ..." and exits with 2.
It uses the same builder and the same deck master as the gallery picture test; it reads no gallery data.
"""
import os, sys, json, warnings
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import common as C
import gantt_pie_harvey as B
import gantt_pie_harvey_title as T


def _text(t, sz=None):
    rpr = {'sz': str(int(sz * 100))} if sz else {}
    return dict(text=t, paras=[dict(runs=[dict(text=t, rPr=rpr)], pPr={})])


def make(spec, out):
    ch = dict(chart_type=spec['chart_type'], style=spec.get('style') or dict(font='CENTURY GOTHIC', label_pt=12),
              user=spec['user'])
    ch['placement_emu'] = list(spec.get('placement_emu') or C.CHART_BOX)
    if spec.get('options'):
        ch['options'] = dict(spec['options'])      # plot_area {L,T,R,B,unit:'pt'} (a gantt's table frame), label_col_share [..] (a gantt's label columns)
    prs = C.new_deck()
    sl = C.add_slide(prs, 'slideLayout11.xml')
    page = dict(title=_text(spec.get('title', '')), subtitle=_text(spec.get('subtitle', '')),
                source=_text(spec.get('source', ''), 9))
    C.furniture(sl, page)
    for m in T.fit_title(sl):
        print('warning:', m)
    with warnings.catch_warnings(record=True) as w:
        warnings.simplefilter('always')
        B.build(prs, C.Job(slide=sl, box_emu=C.chart_box(ch), chart=ch, page=page))
    for x in w:
        if 'unclosed file' not in str(x.message):
            print('warning:', x.message)
    os.makedirs(os.path.dirname(os.path.abspath(out)), exist_ok=True)
    prs.save(out)
    print('wrote', out)


def render(deck):
    import subprocess, glob
    from render_lock import RenderLock
    out = os.path.splitext(deck)[0]
    os.makedirs(out, exist_ok=True)
    for f in glob.glob(os.path.join(out, 'slide*.png')):
        os.remove(f)
    with RenderLock(owner='gantt_pie_harvey_make', timeout=90):
        subprocess.run(['powershell', '-NoProfile', '-ExecutionPolicy', 'Bypass', '-File', os.path.join(C.W, 'scripts', 'render_pptx.ps1'),
                        '-Pptx', deck, '-OutDir', out], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, timeout=100)
    print('rendered ->', out)


def main():
    args = sys.argv[1:]
    do_render = '--render' in args
    args = [a for a in args if a != '--render']
    out = os.path.join(C.GEN_PROTO, 'gantt_pie_harvey_make.pptx')
    if '--out' in args:
        i = args.index('--out')
        out = args[i + 1]
        del args[i:i + 2]
    if len(args) != 1:
        print(__doc__)
        return 2
    spec = json.load(open(args[0], encoding='utf-8'))
    try:
        make(spec, out)
        if do_render:
            render(out)
    except ValueError as ex:
        print('error:', ex)
        return 2
    return 0


if __name__ == '__main__':
    sys.exit(main())
