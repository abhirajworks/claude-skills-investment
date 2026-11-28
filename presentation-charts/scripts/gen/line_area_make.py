"""src/gen/line_area_make.py - make a line / area chart from NEW data (one JSON file in, one deck out).

    python src/gen/line_area_make.py my_chart.json [--render]

my_chart.json = {"title": "...", "subtitle": "...", "source": "Source: ...",
                 "box_emu": [x, y, w, h]            (optional, default the gallery chart box 457200 1902460 8232140 4879340),
                 "plot_area": {"L": 87.5, "T": 61.2, "R": 551, "B": 311.2}   (optional: the plot frame in pt from the box top-left),
                 "chart": <simple spec or full record, see src/gen/line_area_expand.py and gen_status/line_area.md>}
Writes ONE deck, PROTO/gen/line_area_new.pptx (overwritten each run, never under the repo); --render also renders it
(one PowerPoint render at a time through render_lock) to PROTO/gen/line_area_new/slide001.png.
"""
import os, sys, json, subprocess
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE); sys.path.insert(0, os.path.dirname(HERE))
import common as C                    # noqa: E402
import line_area as LA                # noqa: E402
import line_area_expand as XP         # noqa: E402
import line_area_furniture as FU      # noqa: E402


def para(text, sz=None):
    rpr = {'sz': str(sz)} if sz else {}
    return {'paras': [{'pPr': {}, 'runs': [{'rPr': rpr, 'text': text}]}], 'text': text}


def make(spec, out=None, warn=None):
    """one deck from one spec. `warn(msg)` receives every note (default: print); the notes are also returned in make.last_notes."""
    notes = []

    def say(m):
        notes.append(m)
        (warn or (lambda x: print('NOTE:', x)))(m)
    make.last_notes = notes
    rec = dict(spec['chart'])
    title, tsz = FU.fit_title(spec.get('title'), say)
    sub, ssz = FU.fit_subtitle(spec.get('subtitle'), say)
    page = {'slide': 0, 'layout': 'slideLayout11.xml', 'title': para(title, FU.sz_attr(tsz) if tsz else None) if title else None,
            'subtitle': para(sub, FU.sz_attr(ssz) if ssz else None) if sub else None,
            'source': para(spec['source'], 900) if spec.get('source') else None}
    ch = {'chart_type': rec['chart_type'], 'la': rec, 'style': {'font': (rec.get('style') or {}).get('font', 'ARIAL'),
          'label_pt': (rec.get('style') or {}).get('label_pt', 10.0)}}
    if spec.get('plot_area'):                       # optional user setting (ADR-0022): {L, T, R, B} edge positions in pt, box top-left origin
        pa = spec['plot_area']
        if not all(isinstance(pa.get(e), (int, float)) for e in 'LTRB') or not (pa['R'] > pa['L'] and pa['B'] > pa['T']):
            raise ValueError('plot_area needs numbers L, T, R, B with R > L and B > T (pt, from the chart box top-left)')
        ch['options'] = {'plot_area': dict(L=pa['L'], T=pa['T'], R=pa['R'], B=pa['B'], unit='pt')}
    page['charts'] = [ch]
    box = tuple(spec.get('box_emu') or (457200, 1902460, 8232140, 4879340))
    for note in XP.normalize(rec, box[2] / 12700.0, box[3] / 12700.0).get('notes', []):      # also raises ValueError on bad data, before any file is written
        say(note)

    def one(rec_):
        ch_ = dict(ch, la=rec_)
        prs_ = C.new_deck()
        sl_ = C.add_slide(prs_, page['layout'])
        C.furniture(sl_, page)
        LA.build(prs_, C.Job(slide=sl_, box_emu=box, chart=ch_, page=page))
        return prs_, sl_, ch_
    prs, sl, ch2 = one(rec)
    if ch2.get('_dropped_names'):
        # an area band too thin for its name loses the name: never leave a series unnamed, name every band in a legend instead
        say('%d area band(s) are too thin for their name inside (%s): all names moved to a legend' % (
            len(ch2['_dropped_names']), ', '.join(ch2['_dropped_names'][:3]) + ('...' if len(ch2['_dropped_names']) > 3 else '')))
        rec2 = dict(rec, labels='legend_right')
        for k_ in ('series_labels',):
            rec2.pop(k_, None)
        rec2['series'] = [{k_: v_ for k_, v_ in s_.items() if k_ != 'inside_label'} for s_ in rec['series']]
        prs, sl, ch2 = one(rec2)
    for w_ in ch2.get('_warnings') or []:
        say(w_)
    out = out or os.path.join(C.GEN_PROTO, 'line_area_new.pptx')
    os.makedirs(os.path.dirname(os.path.abspath(out)), exist_ok=True)
    prs.save(out)
    return out


def main(argv):
    if argv and argv[0] == '--example':
        import line_area_examples as EX
        name = argv[1] if len(argv) > 1 else ''
        if name not in EX.EXAMPLES:
            print('ERROR: --example one of', ', '.join(EX.EXAMPLES))
            sys.exit(2)
        txt = json.dumps(EX.EXAMPLES[name], indent=1)
        if '--out' in argv:
            outp = os.path.abspath(argv[argv.index('--out') + 1])
            if outp.lower().startswith(os.path.dirname(os.path.dirname(C.W)).lower()):      # the repo root (tester): no files there
                print('ERROR: write the example outside the repo, for example into the scratchpad folder')
                sys.exit(2)
            open(outp, 'w', encoding='utf-8').write(txt)
            print('example ->', outp)
        else:
            print(txt)
        return
    spec = json.load(open(argv[0], encoding='utf-8'))
    try:
        out = make(spec)
    except ValueError as ex:
        print('ERROR:', ex)
        sys.exit(2)
    print('deck ->', out)
    if '--render' in argv:
        from render_lock import RenderLock
        d = os.path.splitext(out)[0]
        os.makedirs(d, exist_ok=True)
        with RenderLock(owner='line_area_make', timeout=90.0):
            subprocess.run(['powershell', '-NoProfile', '-ExecutionPolicy', 'Bypass', '-File',
                            os.path.join(C.W, 'scripts', 'render_pptx.ps1'), '-Pptx', out, '-OutDir', d],
                           stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, timeout=100)
        print('render ->', d)


if __name__ == '__main__':
    main(sys.argv[1:])
