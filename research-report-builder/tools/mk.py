"""Build each chart with the presentation-charts scripts, fix label alignment for LibreOffice, crop, export SVG.
usage: python3 mk.py specs.json outdir"""
import sys, os, json, subprocess, re
def _find_charts():
    """The presentation-charts skill draws every chart. Look for it in this order:
    1. the PC_CHARTS environment variable, 2. a sibling folder next to this skill (as in the repo),
    3. ~/.claude/skills/presentation-charts (Claude Code install)."""
    here = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    for c in (os.environ.get('PC_CHARTS'),
              os.path.join(os.path.dirname(here), 'presentation-charts'),
              os.path.join(os.path.expanduser('~'), '.claude', 'skills', 'presentation-charts')):
        if c and os.path.isdir(os.path.join(c, 'scripts', 'gen')):
            return c
    raise SystemExit('presentation-charts skill not found. Install it next to this skill or set PC_CHARTS.')
SK = _find_charts()
G = os.path.join(SK, 'scripts', 'gen'); sys.path[:0] = [G, os.path.dirname(G)]
os.environ.setdefault('PRESENTATION_CHARTS_OUT', os.path.join(os.path.dirname(os.path.abspath(__file__)), 'out'))
import common as C
from fixalign import fix
from PIL import Image

def emu(box): return [int(round(v * 12700)) for v in box]

def build(s, deck):
    fam, box = s['family'], s.get('box_pt', [36, 138, 648, 384])
    if fam == 'bar_horizontal':
        import bar_horizontal_demo as BH
        c = s['chart']
        ch = BH.simple_chart(c['type'], [tuple(r) for r in c['rows']], series=c.get('series'), colors=c.get('colors'), fmt=c.get('fmt'),
                             features=c.get('features'), label_pt=c.get('label_pt'), box_emu=emu(box))
        for st, ct in zip(ch['stacks'], c.get('cats') or []):          # multi-line category (name, sub-line)
            if ct: st['category'] = list(ct)
        for st, rc in zip(ch['stacks'], c.get('row_colors') or []):      # one colour per row (builder's own segment colour field)
            if rc:
                for sg in st['segments']: sg['color'] = rc
        _ls = BH.C.label_shows_value
        if (c.get('ref_line') or {}).get('label_exact'): BH.C.label_shows_value = lambda *a, **k: True   # opt-in: print the label as given
        try:
            ch = BH.add_extras(ch, axis_title=c.get('axis_title'), ref_line=c.get('ref_line'), side_columns=c.get('side_columns'), label_pt=c.get('label_pt'), options=c.get('options'))
        finally:
            BH.C.label_shows_value = _ls
        BH.write_deck([BH.simple_page('', '', '', ch)], out=deck)
    elif fam == 'line':
        import line_area_make as LM
        LM.make(dict(title='', source='', box_emu=emu(box), chart=s['chart']), out=deck)
    elif fam == 'column':
        spec = dict(s['chart'], box_emu=emu(box), title='', subtitle='', source='')
        json.dump(spec, open(deck + '.json', 'w'))
        subprocess.run([sys.executable, os.path.join(G, 'column_make.py'), deck + '.json', '--out', deck], check=True)
    elif fam == 'waterfall':
        spec = dict(s['chart'], box_pt=box, title='', subtitle='', source='')
        json.dump(spec, open(deck + '.json', 'w'))
        subprocess.run([sys.executable, os.path.join(G, 'waterfall.py'), deck + '.json', '--out', deck], check=True)
    else:
        raise SystemExit('unknown family ' + fam)

def swap_font(fx, face):
    import zipfile, shutil
    tmp = fx + '.tmp'
    with zipfile.ZipFile(fx) as zi, zipfile.ZipFile(tmp, 'w', zipfile.ZIP_DEFLATED) as zo:
        for it in zi.infolist():
            b = zi.read(it.filename)
            if it.filename.endswith('.xml'):
                b = re.sub(rb'typeface="(Arial|ARIAL|Century Gothic|CENTURY GOTHIC|Calibri|CALIBRI)"', b'typeface="' + face.encode() + b'"', b)
            zo.writestr(it, b)
    shutil.move(tmp, fx)

def export(deck, svg, pad=3, font_swap=None):
    d = os.path.dirname(deck); fx = deck.replace('.pptx', '_fx.pptx')
    fix(deck, fx)
    if font_swap: swap_font(fx, font_swap)
    subprocess.run(['soffice', '--headless', '--convert-to', 'pdf', '--outdir', d, fx], check=True, capture_output=True)
    pdf = fx.replace('.pptx', '.pdf'); png = fx.replace('.pptx', '')
    subprocess.run(['pdftoppm', '-r', '72', '-png', '-singlefile', pdf, png], check=True)
    im = Image.open(png + '.png').convert('L').point(lambda p: 255 if p > 245 else 0)
    x0, y0, x1, y1 = Image.eval(im, lambda p: 255 - p).getbbox()
    x0, y0 = max(0, x0 - pad), max(0, y0 - pad); W, H = x1 - x0 + 2 * pad, y1 - y0 + 2 * pad
    subprocess.run(['pdftocairo', '-svg', pdf, svg], check=True)
    t = open(svg).read()
    t = re.sub(r'width="[^"]*" height="[^"]*" viewBox="[^"]*"', f'width="{W}pt" height="{H}pt" viewBox="{x0} {y0} {W} {H}"', t, count=1)
    open(svg, 'w').write(t)
    return W, H

if __name__ == '__main__':
    specs, outd = json.load(open(sys.argv[1])), sys.argv[2]
    os.makedirs(outd, exist_ok=True)
    only = sys.argv[3:]
    for s in specs:
        if only and s['id'] not in only: continue
        deck = os.path.join(outd, s['id'] + '.pptx')
        build(s, deck)
        print(s['id'], export(deck, os.path.join(outd, s['id'] + '.svg'), font_swap=s.get('font_swap')))
