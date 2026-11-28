"""Font metrics for the four chart families (Arial, Century Gothic, Calibri, Verdana), read from the
installed TrueType files, used to (a) estimate a string's ink box for the structural checker and
(b) place PowerPoint text boxes so their glyphs land where GDI+ DrawString put them.
"""
import os
from functools import lru_cache
from PIL import ImageFont
FILES = {('ARIAL', 0): 'arial.ttf', ('ARIAL', 1): 'arialbd.ttf', ('ARIAL', 2): 'ariali.ttf', ('ARIAL', 3): 'arialbi.ttf',
         ('CENTURY GOTHIC', 0): 'GOTHIC.TTF', ('CENTURY GOTHIC', 1): 'GOTHICB.TTF', ('CENTURY GOTHIC', 2): 'GOTHICI.TTF',
         ('CENTURY GOTHIC', 3): 'GOTHICBI.TTF',
         ('CALIBRI', 0): 'calibri.ttf', ('CALIBRI', 1): 'calibrib.ttf', ('CALIBRI', 2): 'calibrii.ttf', ('CALIBRI', 3): 'calibriz.ttf',
         ('VERDANA', 0): 'verdana.ttf', ('VERDANA', 1): 'verdanab.ttf', ('VERDANA', 2): 'verdanai.ttf', ('VERDANA', 3): 'verdanaz.ttf'}
PPT_NAME = {'ARIAL': 'Arial', 'CENTURY GOTHIC': 'Century Gothic', 'CALIBRI': 'Calibri', 'VERDANA': 'Verdana'}
REF = 1000  # render metrics at 1000 px/em


FONT_DIRS = [d for d in (r'C:\Windows\Fonts', os.path.join(os.environ.get('LOCALAPPDATA', ''), 'Microsoft', 'Windows', 'Fonts'),
             '/usr/share/fonts', '/usr/local/share/fonts', os.path.expanduser('~/.fonts'), os.path.expanduser('~/Library/Fonts'),
             '/Library/Fonts', '/System/Library/Fonts') if d and os.path.isdir(d)]
FONT_DIR = FONT_DIRS[0] if FONT_DIRS else ''
# metric-compatible stand-ins when the Microsoft fonts are missing (Linux, macOS): label widths stay close
FALLBACK = {'ARIAL': ('liberationsans', 'arimo'), 'CALIBRI': ('carlito',), 'CENTURY GOTHIC': ('urwgothic', 'texgyreadventor', 'liberationsans'),
            'VERDANA': ('dejavusans',)}
STYLE_TAGS = {0: ('regular', ''), 1: ('bold',), 2: ('italic', 'oblique'), 3: ('bolditalic', 'boldoblique')}


@lru_cache(None)
def _index():
    out = {}
    for d in FONT_DIRS:
        for r, _, fs in os.walk(d):
            for f in fs:
                if f.lower().endswith(('.ttf', '.otf')):
                    out.setdefault(f.lower(), os.path.join(r, f))
    return out


@lru_cache(None)
def _font_path(face, style):
    idx = _index()
    p = idx.get(FILES[(face.upper(), style & 3)].lower())
    if p:
        return p
    for stem in FALLBACK.get(face.upper(), ()) + ('liberationsans', 'dejavusans'):
        for tag in STYLE_TAGS[style & 3]:
            for name, path in idx.items():
                base = name.rsplit('.', 1)[0].replace('-', '').replace('_', '')
                if base == stem + tag:
                    return path
    return None


_WARNED = []


@lru_cache(None)
def _font(face, style):
    p = _font_path(face, style)
    if p:
        return ImageFont.truetype(p, REF)
    if not _WARNED:
        import sys
        _WARNED.append(1)
        print('warning: font %s not found on this computer; label widths are estimates' % face, file=sys.stderr)
    return ImageFont.load_default(REF)


@lru_cache(None)
def win_metrics(face, style=0):
    """(ascent, descent) as fraction of em, from the font's OS/2 win metrics as PIL reports them."""
    a, d = _font(face, style).getmetrics()
    return a / REF, d / REF


def advance(text, face, size_pt, bold=False, italic=False):
    st = (1 if bold else 0) | (2 if italic else 0)
    return _font(face, st).getlength(text) / REF * size_pt


def ink_bbox(text, face, size_pt, bold=False, italic=False):
    """ink box relative to the pen origin at the baseline: (x0, y0, x1, y1) in pt, y down, baseline at 0."""
    st = (1 if bold else 0) | (2 if italic else 0)
    f = _font(face, st)
    asc = f.getmetrics()[0]
    b = f.getbbox(text, anchor='ls')
    k = size_pt / REF
    return b[0] * k, b[1] * k, b[2] * k, b[3] * k
