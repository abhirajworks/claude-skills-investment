"""src/gen/marimekko_furniture.py - slide furniture for NEW data (title, subtitle, source given as plain strings).

Used by the command lines of the Stacks group (marimekko, bar_mekko, stacked_column, stacked_column_100). Not a builder
(no TYPES). Gallery slides never come through here: their furniture is already in gen_data.

fit_page(page) turns plain strings into the paragraph blocks common.furniture() reads and keeps the title on ONE line,
like every gallery title: the layout title box is 648 pt wide (Arial 40 pt, character spacing -1 pt, insets 7.2 pt each
side); a longer title is set smaller (down to 28 pt) so it does not wrap into the subtitle. A title that is still too long
at 28 pt is left at 28 pt and reported in page['_furniture_notes'].
"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import stacked_column_gdi as C          # noqa: E402

TITLE_ROOM = 648.0 - 2 * 7.2 - 4.0     # pt: title box width minus insets, minus a small safety margin
TITLE_PT, TITLE_MIN_PT = 40.0, 28.0
TITLE_SPC = -1.0                         # pt per character (style.json title spc -100)
SUB_ROOM = 648.0 - 2 * 7.2 - 4.0


def title_width(text, size):
    return C.text_width(text, C.TextStyle(face='ARIAL', size=size)) + TITLE_SPC * size / TITLE_PT * max(0, len(text) - 1)


def title_size(text):
    """the largest size (0.5 pt steps, 40 down to 28) at which the title fits one line."""
    s = TITLE_PT
    while s > TITLE_MIN_PT and title_width(text, s) > TITLE_ROOM:
        s -= 0.5
    return s


def _block(text, sz=None, extra=None):
    rpr = dict(extra or {})
    if sz:
        rpr['sz'] = str(int(round(sz * 100)))
    return dict(paras=[dict(runs=[dict(text=text, rPr=rpr)])], text=text)


def fit_page(pg):
    """in place: plain-string title / subtitle / source -> blocks; a long title gets a smaller size."""
    notes = pg.setdefault('_furniture_notes', [])
    t = pg.get('title')
    if isinstance(t, str):
        s = title_size(t)
        if title_width(t, s) > TITLE_ROOM:
            notes.append('title longer than one line even at %.0f pt: shorten it' % TITLE_MIN_PT)
        pg['title'] = _block(t, s if s < TITLE_PT else None)
    sub = pg.get('subtitle')
    if isinstance(sub, str):
        # the subtitle box holds two lines of 16 pt italic Arial (gallery: one or two lines)
        w = C.text_width(sub, C.TextStyle(face='ARIAL', size=16.0, italic=True)) if hasattr(C.TextStyle, 'italic') else \
            C.text_width(sub, C.TextStyle(face='ARIAL', size=16.0))
        if w > 2 * SUB_ROOM:
            notes.append('subtitle longer than two lines: shorten it')
        pg['subtitle'] = _block(sub)
    src = pg.get('source')
    if isinstance(src, str):
        if not src.lower().startswith('source'):
            src = 'Source: ' + src
        pg['source'] = dict(paras=[dict(runs=[dict(text=src, rPr={'sz': '900'}, latin='Century Gothic')])], text=src)
    pg.setdefault('slide', 0)
    return pg


def refuse_tester_path(path):
    """True when `path` lies under C:\\Users\\example-user\\tester (user rule: no deck or render there)."""
    p = os.path.normcase(os.path.abspath(path))
    root = os.path.normcase(os.path.abspath(r'C:\Users\example-user\tester'))
    return p == root or p.startswith(root + os.sep)
