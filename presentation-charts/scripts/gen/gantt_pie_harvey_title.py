"""gantt_pie_harvey_title.py - keep a long slide title from printing over the subtitle (new data; used by the make script and the dashboard).

The title is the layout's placeholder: 40 pt, Arial, 648 pt wide, 78 pt high, anchored at the bottom, with one pt less advance per character
(spc -100). A title that needs two lines at 40 pt grows past the box and prints over the subtitle. `fit_title(slide)` sets the title
runs smaller, in 2 pt steps: one line from 40 pt down to 28 pt; else two lines (wrapped by PowerPoint) from 24 pt down to 20 pt, which
fit above the subtitle (the title text ends about 92 pt from the top of the slide); else it leaves the size at 20 pt and returns a warning ("shorten the title"). The subtitle (16 pt, box 54 pt) holds
two lines; a longer one returns a warning too. A title that fits at 40 pt is not touched (gallery slides are never changed).
Returns a list of warning strings.
"""
import os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import common as C
from pptx.util import Pt

TITLE_W = 648.0 - 14.4          # box width less the default 7.2 pt insets
SPC = -1.0                      # pt per character (spc -100 in the master title style)


def _width(text, size, bold=False):
    st = C.TextStyle(face='ARIAL', size=size, bold=bold)
    return C.text_width(text, st) + SPC * len(text)


def _lines(text, size):
    """number of lines PowerPoint sets the text in at that size (greedy word wrap)."""
    n, cur = 1, ''
    for w in text.split():
        t = (cur + ' ' + w).strip()
        if _width(t, size) <= TITLE_W or not cur:
            cur = t
        else:
            n += 1
            cur = w
    return n


def _set_size(shape, size):
    for p in shape.text_frame.paragraphs:
        for r in p.runs:
            r.font.size = Pt(size)


def fit_title(slide):
    out = []
    ph = {s.name: s for s in slide.shapes}
    t = ph.get('gen_title')
    if t is not None and t.has_text_frame:
        text = ' '.join(p.text for p in t.text_frame.paragraphs).strip()
        if text and _lines(text, 40) > 1:
            done = False
            for size in range(38, 26, -2):
                if _lines(text, size) == 1:
                    _set_size(t, size)
                    out.append('title: %d characters do not fit one line at 40 pt; set at %d pt (a shorter title keeps the 40 pt)' % (len(text), size))
                    done = True
                    break
            if not done:
                for size in range(24, 18, -2):
                    if _lines(text, size) <= 2:
                        _set_size(t, size)
                        t.text_frame.margin_bottom = Pt(18)         # the lines rise off off the subtitle (the box is anchored at the bottom)
                        out.append('title: set in two lines at %d pt; a title of one line is clearer (shorten it)' % size)
                        done = True
                        break
            if not done:
                _set_size(t, 20)
                out.append('title: %d characters are too long even in two lines at 20 pt; shorten the title' % len(text))
    s = ph.get('gen_subtitle')
    if s is not None and s.has_text_frame:
        text = ' '.join(p.text for p in s.text_frame.paragraphs).strip()
        n, cur = 1, ''
        for w in text.split():
            tt = (cur + ' ' + w).strip()
            if C.text_width(tt, C.TextStyle(face='ARIAL', size=16, italic=True)) <= TITLE_W or not cur:
                cur = tt
            else:
                n += 1
                cur = w
        if n > 2:
            out.append('subtitle: %d lines at 16 pt; more than two lines run into the chart (shorten it)' % n)
    return out
