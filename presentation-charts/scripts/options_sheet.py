r"""options_sheet.py - put 5 chart options from the library on one picture, labelled A to E, for the user to pick from.

    python scripts/options_sheet.py g186 g52 f17 f64 v:football_field --out <temp>\options.png [--note "A: ..." ...]

Each option is one of:
    gN               gallery slide N (1 to 290): reference/gallery/slideNNN.jpg, or its library page if the picture is absent
    fN               chart form N (see `python scripts/gen/extra_make.py --list`): its page of reference/chart-library.pdf
    v:<kind>         valuation chart (football_field, premiums_paid, peer_multiples, sensitivity_table,
                     share_price_events, multiple_over_time): its page of reference/chart-library.pdf
--note adds one short line under an option, in order (A first). Use it to say how the user's data fills that chart.
Works on any device: it reads the shipped pictures and the library PDF (Pillow, PyMuPDF), no PowerPoint needed.
"""
import os
import sys
from PIL import Image, ImageDraw, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
REF = os.path.join(os.path.dirname(HERE), 'reference')
LETTERS = 'ABCDE'


VALUATION = ['football_field', 'premiums_paid', 'peer_multiples', 'sensitivity_table', 'share_price_events',
             'multiple_over_time']                     # library pages 121 to 126, in this order


def _index():
    import json
    return json.load(open(os.path.join(REF, 'chart-library-index.json'), encoding='utf-8'))


def _page(page, crop):
    """one page of the chart library as a picture; crop = the slide box of a form page (header and footer cut)."""
    import fitz                                     # PyMuPDF
    doc = fitz.open(os.path.join(REF, 'chart-library.pdf'))
    pg = doc[page - 1]
    r = pg.rect
    clip = fitz.Rect(r.width * 0.043, r.height * 0.205, r.width * 0.958, r.height * 0.935) if crop else r
    pix = pg.get_pixmap(clip=clip, dpi=110)
    return Image.frombytes('RGB', (pix.width, pix.height), pix.samples)


def _thumb(page, n):
    """gallery slide n cut out of its library page: the picture just above the caption "Slide n"."""
    import fitz
    doc = fitz.open(os.path.join(REF, 'chart-library.pdf'))
    pg = doc[page - 1]
    words = pg.get_text('words')
    cap = next((a for a, b in zip(words, words[1:]) if a[4] == 'Slide' and b[4] == str(n)), None)
    if cap is None:
        return _page(page, False)                      # caption not found: the whole page
    best = None
    for info in pg.get_image_info():
        x0, y0, x1, y1 = info['bbox']
        if x0 - 4 <= cap[0] <= x1 and 0 <= cap[1] - y1 <= 30:
            if best is None or y1 > best[3]:
                best = (x0, y0, x1, y1)
    if best is None:
        return _page(page, False)
    pix = pg.get_pixmap(clip=fitz.Rect(*best), dpi=220)
    return Image.frombytes('RGB', (pix.width, pix.height), pix.samples)


def picture(opt):
    if opt.startswith('g'):
        n = int(opt[1:])
        p = os.path.join(REF, 'gallery', 'slide%03d.jpg' % n)
        if os.path.isfile(p):
            return Image.open(p).convert('RGB'), 'Gallery slide %d' % n
        return _thumb(_index()['slide_to_page'][str(n)], n), 'Gallery slide %d' % n
    if opt.startswith('f'):
        n = int(opt[1:])
        pg = _index()['form_to_page'].get(str(n))
        if pg is None:
            raise SystemExit('error: no chart form %d (python scripts/gen/extra_make.py --list)' % n)
        return _page(pg, True), 'Chart form %d' % n
    if opt.startswith('v:'):
        k = opt[2:]
        if k not in VALUATION:
            raise SystemExit('error: valuation kind must be one of ' + ', '.join(VALUATION))
        return _page(121 + VALUATION.index(k), True), 'Valuation: ' + k.replace('_', ' ')
    raise SystemExit('error: unknown option %r (use gN, fN or v:<kind>)' % opt)


def font(size, bold=False):
    for f in (('arialbd.ttf' if bold else 'arial.ttf'), ('DejaVuSans-Bold.ttf' if bold else 'DejaVuSans.ttf'),
              ('LiberationSans-Bold.ttf' if bold else 'LiberationSans-Regular.ttf')):
        try:
            return ImageFont.truetype(f, size)
        except OSError:
            pass
    return ImageFont.load_default()


def main(argv):
    if '--out' not in argv:
        print(__doc__); return 2
    out = argv[argv.index('--out') + 1]
    notes = [argv[i + 1] for i, a in enumerate(argv) if a == '--note']
    skip = {i + 1 for i, a in enumerate(argv) if a in ('--out', '--note')}
    opts = [a for i, a in enumerate(argv) if not a.startswith('--') and i not in skip]
    if not 1 <= len(opts) <= 5:
        raise SystemExit('error: give 1 to 5 options')
    W, H, PAD, CAP = 760, 520, 24, 74            # one cell: picture box W x H, caption below
    cols = 3 if len(opts) > 2 else len(opts)
    rows = (len(opts) + cols - 1) // cols
    sheet = Image.new('RGB', (PAD + cols * (W + PAD), PAD + rows * (H + CAP + PAD)), 'white')
    d = ImageDraw.Draw(sheet)
    fb, fr = font(30, True), font(20)
    for i, o in enumerate(opts):
        im, label = picture(o)
        im.thumbnail((W, H))
        x = PAD + (i % cols) * (W + PAD); y = PAD + (i // cols) * (H + CAP + PAD)
        d.rectangle([x - 1, y - 1, x + W, y + H], outline='#c8ccd2')
        sheet.paste(im, (x + (W - im.width) // 2, y + (H - im.height) // 2))
        d.text((x, y + H + 8), '%s   %s' % (LETTERS[i], label), fill='#1f3864', font=fb)
        if i < len(notes):
            d.text((x, y + H + 44), notes[i][:80], fill='#5c6670', font=fr)
    os.makedirs(os.path.dirname(os.path.abspath(out)), exist_ok=True)
    sheet.save(out)
    print(out)
    return 0


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
