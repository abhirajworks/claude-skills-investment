"""src/gen/column_supp.py - data repairs the column builder applies to a gen_data chart record (reclass_rows: a data
row merged into the category records), and the drawing of user-given polyline overlays (new data only: column_data.py
writes them from a spec). No per-slide table: the old family supplement (column_supplement.json) was retired in round 4
because ADR-0022 allows per-slide settings only through gen_data."""
import re, math
import common as C


def merge(job):
    """the chart record with the data repairs applied (nothing is read from outside gen_data)."""
    return reclass_rows(dict(job.chart))


_NUMLIKE = re.compile(r'^[-+(]?[$£€]?\d[\d,]*(?:\.\d+)?[%KMBkmb)]*$')


def _is_numlike(s):
    return bool(_NUMLIKE.match((s or '').strip()))


def _is_rowish(s):
    """a number that cannot be a category name: thousands separators, decimals, a unit or a percent."""
    s = (s or '').strip()
    return _is_numlike(s) and (',' in s or '.' in s or s[-1:] in '%KMBkmb)' or s[:1] in '$£€(+-')


def reclass_rows(ch):
    """The data merges a data row printed under the category labels into the category records (18: '4,895,859' joined
    to '2014-15', the other cells as category records of their own, the row total as an axis title). Re-role them:
    category records whose text is a row-like number while the other categories are words become data_row_cell
    records (row 0), extra numeric lines of a category record become the cells of rows 1..n, and the single-line
    numeric axis title anchored on the last stack becomes the row total (drawn right of the plot by column_layout)."""
    labs = ch.get('labels') or {}
    cats = list(labs.get('category') or [])
    if not cats or labs.get('data_row_cell'):
        return ch
    words = [r for r in cats if r.get('lines') and not _is_numlike(r['lines'][0])]
    nums = [r for r in cats if r.get('lines') and len(r['lines']) == 1 and _is_rowish(r['lines'][0])]
    merged = [r for r in words if len(r['lines']) > 1 and all(_is_rowish(l) for l in r['lines'][1:])]
    if not words or not (nums or merged):
        return ch
    out = dict(ch)
    labs = dict(labs)
    new_cat, cells = [], []
    for r in cats:
        if r in nums:
            cells.append(dict(r, anchor=dict(row=0, stack=r.get('target'))))
        elif r in merged:
            new_cat.append(dict(r, lines=r['lines'][:1]))
            for k, l in enumerate(r['lines'][1:]):
                cells.append(dict(r, lines=[l], anchor=dict(row=k, stack=r.get('target'))))
        else:
            new_cat.append(r)
    labs['category'] = new_cat
    labs['data_row_cell'] = cells
    out['labels'] = labs
    return out


def overlays(job, G, ch):
    """polyline overlays in (stack index, value) units: x interpolated between bar centres, y on the left scale."""
    ovs = ch.get('overlays') or []
    if not ovs:
        return
    st = G['stacks']
    if not st:
        return
    w = G['w']
    for o in ovs:
        pts = [(st[min(int(i), len(st) - 1)]['cx'] + off * w, G['scale'](v)) for i, off, v in o['path']]
        pen = dict(color=o.get('color') or '000000', width_pt=float(o.get('width_pt') or 1.0), dash=o.get('dash') or 'solid',
                   dash_pattern=o.get('dash_pattern') or ([3.0, 1.0] if o.get('dash') == 'dash' else None))
        C.line(job, pts, pen, 'overlay')
        if o.get('head') and len(pts) >= 2:
            w = pen['width_pt']
            a, b = (pts[-2], pts[-1]) if o['head'] == 'end' else (pts[1], pts[0])
            ang = math.atan2(b[1] - a[1], b[0] - a[0]); ca, sa = math.cos(ang), math.sin(ang)
            tip = (b[0] + w * ca, b[1] + w * sa)
            bx, by = tip[0] - 6 * w * ca, tip[1] - 6 * w * sa
            hw = 2.67 * w
            C.path(job, [dict(pts=[list(tip), [bx - hw * sa, by + hw * ca], [bx + hw * sa, by - hw * ca]], closed=True)],
                   pen['color'], key='overlayhead')
        lab = o.get('label')
        if lab:
            xs = pts[0][0]
            ym = (pts[0][1] + pts[1][1]) / 2
            ls = C.label_style(dict(style=lab.get('style') or {}), job.font())
            C.text_lines(job, lab['lines'], xs + 3.0, ym, ls, align='l', valign='middle', key='ovlabel')
            ch['_ov_used'] = list(ch.get('_ov_used') or []) + [lab['lines']]
