"""src/gen/bubble_scatter_furniture.py - fit a long NEW-data title / subtitle into the gallery placeholders.

The gallery layout (slideLayout11) holds a one-line title (Arial 40 pt, tracking -1 pt, box 648 pt wide, centred in a 78 pt
tall box) and a subtitle of up to two lines (Arial italic 16 pt, box 54 pt tall) directly below it. A longer text wraps, grows
out of its box and prints over the next item. A person fixes this by making the text smaller; this module does the same:
  * title: one line; the size shrinks from 40 pt down to MIN_TITLE_PT, then the text is cut with an ellipsis (warning);
  * subtitle: at most two lines; the size shrinks from 16 pt down to MIN_SUB_PT, then the text is cut (warning).
It only touches NEW data (the callers are the new-data entry points); gallery slides keep their own text and size.
A copy of this module lives in line_area_furniture.py (each family owns its files).
"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import common as C                           # noqa: E402

BOX_W = 8229600 / 12700.0 - 14.4             # placeholder width less the two 7.2 pt insets
TITLE_PT, MIN_TITLE_PT = 40.0, 24.0
SUB_PT, MIN_SUB_PT = 16.0, 12.0
TITLE_SPC = -1.0                             # a:defRPr spc="-100" of the master title style (pt per character)


def _title_w(txt, size):
    return C.text_width(txt, C.TextStyle(face='ARIAL', size=size)) + TITLE_SPC * len(txt) * size / TITLE_PT


def _cut(txt, fits):
    """longest prefix (cut at a word end when there is one) that fits with an ellipsis."""
    t = txt
    while len(t) > 1 and not fits(t + '…'):
        t = t[:-1].rstrip()
    if ' ' in t and len(t) < len(txt) and txt[len(t)] != ' ':
        t = t[:t.rindex(' ')].rstrip(' ,;:-')
    return t + '…'


def fit_title(txt, warn=None):
    """-> (text, size_pt or None): size None = the placeholder's own 40 pt."""
    if not txt or _title_w(txt, TITLE_PT) <= BOX_W:
        return txt, None
    size = TITLE_PT
    while size > MIN_TITLE_PT and _title_w(txt, size) > BOX_W:
        size -= 1.0
    if _title_w(txt, size) <= BOX_W:
        if warn:
            warn('title too long for one line at 40 pt: set at %d pt' % size)
        return txt, size
    out = _cut(txt, lambda t: _title_w(t, MIN_TITLE_PT) <= BOX_W)
    if warn:
        warn('title too long even at %d pt: cut to "%s"' % (MIN_TITLE_PT, out))
    return out, MIN_TITLE_PT


def fit_subtitle(txt, warn=None):
    if not txt:
        return txt, None
    def lines(t, size):
        return len(C.wrap(t, C.TextStyle(face='ARIAL', size=size, italic=True), BOX_W))
    if lines(txt, SUB_PT) <= 2:
        return txt, None
    size = SUB_PT
    while size > MIN_SUB_PT and lines(txt, size) > 2:
        size -= 0.5
    if lines(txt, size) <= 2:
        if warn:
            warn('subtitle too long for two lines at 16 pt: set at %g pt' % size)
        return txt, size
    out = _cut(txt, lambda t: lines(t, MIN_SUB_PT) <= 2)
    if warn:
        warn('subtitle too long even at %g pt: cut' % MIN_SUB_PT)
    return out, MIN_SUB_PT


def sz_attr(pt):
    return str(int(round(pt * 100)))
