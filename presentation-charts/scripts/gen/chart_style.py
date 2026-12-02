"""chart_style.py - the one type scale, bar rule and colour rule every chart form is drawn with.

A chart is drawn for the box it will sit in on a 13.33 x 7.5 in slide, never drawn small and stretched later. So the
sizes below are the sizes the reader sees. Every string goes through common.text, which takes its size from here;
every column and bar width comes from bar_width(); every fill and line colour goes through colour() when a brand
is set. The checker (presentation-slides/tool/geocheck.py) reads the same numbers, so the rule and the check agree.

Type scale (points, on the slide):
    heading of the chart     14 at least, bold as the form draws it (a bold heading and a plain unit)
    category and axis labels 11 to 12
    value labels             11 to 12, always bold
    notes and footnotes      9 to 10
    nothing on a chart below 9
Sizes a form asks for are snapped to the scale: below 7.5 -> 9, below 8.5 -> 10, below 10 -> 11, below 11.5 -> 12,
below 13.5 -> 14, below 17 -> 16. Big figures (17 pt and up) keep their size.
"""
import colorsys
import re

FLOOR = 9.0                       # no text on a chart below this
HEAD_PT = 15.0                    # the chart's own heading
VALUE_MIN = 11.0                  # value labels: at least this, always bold
LABEL_MIN = 11.0                  # category and axis labels
STEPS = ((7.5, 9.0), (8.5, 10.0), (10.0, 11.0), (11.5, 12.0), (13.5, 14.0), (17.0, 16.0))

ACTIVE = {'scale': False, 'brand': None}      # set by extra_make / deck: scale on, brand colours


def snap(size):
    """a size a form asks for, on the type scale."""
    if not ACTIVE['scale'] or size is None:
        return size
    s = float(size)
    for lim, to in STEPS:
        if s < lim:
            return to
    return s


# ---------------------------------------------------------------- text roles, read from the shape key
HEAD_KEYS = {'head', 'heading'}
NOTE_KEYS = {'note', 'footnote', 'cm', 'foot', 'src', 'fn'}
# keys whose numbers name a category or a position (an axis tick, a year, a rank): never forced bold
INDEX_KEYS = {'axis', 'axis2', 'tick', 'xl', 'xtick', 'xnum', 'bin', 'yaxis', 'icat', 'year', 'date', 'rank', 'num',
              'zn', 'nn', 'code', 'key', 'ph', 'cat', 'name', 'th', 'leg', 'legend', 'lg', 'period', 'era', 'mark',
              'tagb', 'tagc', 'ytitle', 'axt', 'axlab', 'unit', 'yt', 'clg', 'step', 'pbul', 'bul', 'tbul', 'sbul',
              'abul', 'lll', 'pdot', 'logo', 'phead', 'head', 'heading', 'ptitle', 'hd', 'chead', 'gname', 'ival',
              'ilv', 'q', 'kid', 'org', 'bname', 'rname', 'row', 'rowlab', 'col', 'cgroup', 'tierlab', 'corner',
              # labels and running text: a wrapped line that happens to be a number ('3.51)') stays as drawn
              'flab', 'lab', 'detail', 'note', 'paneltext', 'info', 'iname', 'ccap', 'desc', 'body', 'ptext', 'callout',
              'itext', 'atext', 'plab', 'slab', 'list', 'item', 'side', 'tile', 'stage', 'lane', 'grp', 'gname', 'chev'}
VALUE_KEYS = {'val', 'tot', 'bval', 'cval', 'fval', 'total', 'barv', 'sv', 'pv', 'lv', 'rv', 'aval', 'gshare',
              'badge', 'delta', 'td', 'seglab', 'amt', 'win', 'sbig', 'kpi', 'mkt', 'ratio', 'uplift', 'sum', 'o',
              'dm', 'info', 'value', 'growth', 'pct', 'share', 'cagr', 'gcagr', 'tcagr', 'chg', 'diff', 'bub_v'}
_NUM = re.compile(r'^[\(\[]?[+\-−–]?\s?(?:[$€£₹]|Rs\.?\s?|US\$\s?)?\d[\d,]*(?:\.\d+)?\s?'
                  r'(?:%|x|pt|pts|pp|bn|mn|m|k|cr|cr\.|lakh|b|tr|gw|gwh|p\.a\.)?[\)\]]?$', re.I)


def key_of(name):
    """'gen_text_val_12' -> 'val'."""
    m = re.match(r'gen_text_([a-z0-9]+?)(?:_\d+)?$', name or '')
    return m.group(1) if m else ''


def is_number(text):
    t = (text or '').strip()
    if not t or not any(c.isdigit() for c in t):
        return False
    parts = [p for p in re.split(r'\s+(?=[\(\[])', t) if p]      # '-3.78 (-43%)' is two numbers
    return all(_NUM.match(p.strip()) for p in parts)


def is_value(key, text):
    """a value label: a value key, or a plain number under any key that does not name a category or a position."""
    if key in VALUE_KEYS:
        return is_number(text) or key in ('val', 'tot', 'bval', 'cval', 'fval', 'badge', 'delta')
    return key not in INDEX_KEYS and is_number(text)


def role(key, text=''):
    if key in HEAD_KEYS:
        return 'head'
    if key in NOTE_KEYS:
        return 'note'
    if is_value(key, text):
        return 'value'
    return 'label'


def text_style(key, text, size, bold):
    """(size, bold) a string is drawn with: the form's size on the scale, then the role's floor and weight."""
    if not ACTIVE['scale']:
        return size, bold
    r = role(key, text)
    s = max(FLOOR, snap(size))
    if r == 'head':                  # the chart's heading: at least 14 pt, weight as the form draws it
        return max(s, 14.0), bold
    if r == 'value':
        return max(s, VALUE_MIN), True
    if r == 'label' and key in ('cat', 'axis', 'tick', 'name', 'xl', 'xtick', 'yaxis'):
        return max(s, LABEL_MIN), bold
    return s, bold


# ---------------------------------------------------------------- bars
PT_IN = 72.0
COL = dict(share=0.62, min_in=0.30, max_in=1.40)       # upright bars: width = share of the slot, inside the caps
ROW = dict(share=0.60, min_in=0.18, max_in=0.30)       # sideways bars: thickness = share of the row
# what the checker accepts (a little wider than what the forms draw)
CHECK = dict(col_share=(0.35, 0.75), col_in=(0.25, 1.50), row_share=(0.40, 0.80), row_in=(0.14, 0.32))
# a form whose liked page draws its bars another way carries its own caps (measured on that page); the form's
# name travels with its shapes (descr="form:<kind>"), so the checker applies the same numbers the form drew with
FORM_CAPS = {
    'nested_circles': dict(row=dict(share=0.45, min_in=0.18, max_in=0.36), check=dict(row_in=(0.14, 0.38),
                                                                                      row_share=(0.30, 0.80))),
    'impact_chain': dict(check=dict(col_in=(0.08, 1.50))),  # the liked page: panels of 9 to 14 columns about 0.1 in wide
    'dot_timeline': dict(check=dict(data_min=0.06)),       # the liked page's dots cover about 8% of its chart
    'peer_multiples': dict(row=dict(share=0.45, min_in=0.18, max_in=0.45), check=dict(row_in=(0.14, 0.48))),
    'total_breakout_column': dict(col=dict(share=0.62, min_in=0.5, max_in=3.0), check=dict(col_in=(0.5, 3.1))),
}
KIND = {'name': ''}                                    # the form being drawn (set by extra_make)


def caps(kind='col'):
    """the bar caps for the form being drawn."""
    base = COL if kind == 'col' else ROW
    fc = FORM_CAPS.get(KIND['name'], {}).get(kind)
    return fc or base


def check_caps(form=''):
    c = dict(CHECK)
    c.update(FORM_CAPS.get(form, {}).get('check', {}))
    return c


def bar_width(pitch_pt, kind='col', share=None, n=1):
    """width (pt) of one bar in a slot of pitch_pt. n bars side by side in one slot share it."""
    r = caps(kind)
    w = pitch_pt * (share or r['share'])
    w = min(max(w, r['min_in'] * PT_IN * n), r['max_in'] * PT_IN * n, pitch_pt * 0.9)
    return w / n


def slots(x, w, n, kind='col', share=None, n_in=1):
    """n slots across [x, x + w]: (left edges, bar width, pitch). Bars follow bar_width; if the cap stops a bar from
    filling its slot, the bars move closer together and the group stays centred, so few bars never look fat or lost."""
    p = w / max(n, 1)
    bw = bar_width(p, kind, share, n_in) * n_in
    p_use = min(p, bw / (share or caps(kind)['share']))
    x0 = x + (w - p_use * n) / 2
    return [x0 + p_use * i + (p_use - bw) / 2 for i in range(n)], bw, p_use


# ---------------------------------------------------------------- colour
def _rgb(h):
    return tuple(int(h[i:i + 2], 16) / 255 for i in (0, 2, 4))


def _hex(r, g, b):
    return ''.join('%02X' % max(0, min(255, round(x * 255))) for x in (r, g, b))


def lum(h):
    c = [x / 12.92 if x <= .03928 else ((x + .055) / 1.055) ** 2.4 for x in _rgb(h)]
    return .2126 * c[0] + .7152 * c[1] + .0722 * c[2]


def is_neutral(h):
    h = h.upper()
    r, g, b = _rgb(h)
    _, l, s = colorsys.rgb_to_hls(r, g, b)
    return s < 0.14 or l > 0.965 or l < 0.06 or max(r, g, b) - min(r, g, b) < 0.045


def shift(h, target, keep_sat=False):
    """h moved to the hue (and saturation) of target, at h's own luminance: light stays light, dark stays dark."""
    th, _, ts = colorsys.rgb_to_hls(*_rgb(target))
    _, _, s = colorsys.rgb_to_hls(*_rgb(h))
    sat = s if keep_sat else max(0.25, min(ts, 0.9))
    want = lum(h)
    lo, hi = 0.0, 1.0
    for _ in range(30):
        mid = (lo + hi) / 2
        if lum(_hex(*colorsys.hls_to_rgb(th, mid, sat))) < want:
            lo = mid
        else:
            hi = mid
    return _hex(*colorsys.hls_to_rgb(th, (lo + hi) / 2, sat))


def shift_to_lum(target, want):
    """the hue and saturation of target at the luminance want."""
    th, _, ts = colorsys.rgb_to_hls(*_rgb(target))
    sat = max(0.25, min(ts, 0.9))
    lo, hi = 0.0, 1.0
    for _ in range(30):
        mid = (lo + hi) / 2
        if lum(_hex(*colorsys.hls_to_rgb(th, mid, sat))) < want:
            lo = mid
        else:
            hi = mid
    return _hex(*colorsys.hls_to_rgb(th, (lo + hi) / 2, sat))


def set_brand(main, accent=None, dark=None):
    ACTIVE['brand'] = dict(main=main.upper(), accent=(accent or main).upper(), dark=(dark or main).upper(), cache={})


def anchor(h):
    """the form's main data colour: it becomes the brand's main colour exactly, and every other hue keeps its
    brightness relative to it (lighter stays lighter, darker stays darker)."""
    if ACTIVE['brand'] and h:
        ACTIVE['brand']['anchor'] = h.upper()
        ACTIVE['brand']['cache'] = {}


def spread(cols, by_order=False):
    """data colours of one chart, three or more: each takes a brand shade, darkest to lightest in the order of its
    own brightness, evenly apart (so two series never come out as the same purple)."""
    b = ACTIVE['brand']
    if not b:
        return
    seen = []
    for c in cols:
        if c.upper() not in seen:
            seen.append(c.upper())
    cols = seen if by_order else sorted(seen, key=lum)
    lo, hi = min(lum(b['dark']), lum(b['main'])) if lum(b['dark']) > 0.02 else 0.03, 0.72
    n = len(cols)
    for i, c in enumerate(cols):
        want = lo + (hi - lo) * (i / (n - 1))
        b['cache'][c] = shift_to_lum(b['main'], want)
    a = b.get('anchor')
    if a in b['cache']:                     # the main data colour is the brand colour itself; its neighbours move off it
        i = cols.index(a)
        lm = lum(b['main'])
        lo_n = lum(b['cache'][cols[i - 1]]) if i > 0 else -1
        hi_n = lum(b['cache'][cols[i + 1]]) if i + 1 < len(cols) else 2
        if not (lo_n < lm < hi_n):          # forcing it would break the order of an ordered scale: keep the ramp
            return
        b['cache'][a] = b['main']
        lm = lum(b['main'])
        for c in cols:
            if c != a and abs(lum(b['cache'][c]) - lm) < 0.035:
                b['cache'][c] = shift_to_lum(b['main'], lm + (0.06 if lum(c) > lum(a) else -0.03))


def _target_lum(h, b):
    a = b.get('anchor')
    if not a or is_neutral(a):
        return lum(h)
    la, lm, lh = lum(a), lum(b['main']), lum(h)
    if lh >= la:                       # lighter than the anchor: the same share of the way to white
        t = (lh - la) / max(1 - la, 1e-6)
        return lm + t * (1 - lm)
    return lm * lh / max(la, 1e-6)     # darker: the same ratio towards black


def colour(h):
    """a colour of the form, in the brand: greys stay; warm reds and oranges take the accent; every other hue takes
    the main hue. Each keeps its brightness, so an ordered scale stays ordered."""
    b = ACTIVE['brand']
    if not b or not h or not re.fullmatch(r'[0-9A-Fa-f]{6}', h):
        return h
    h = h.upper()
    if h in b['cache']:
        return b['cache'][h]
    if is_neutral(h):
        out = h
    else:
        hue = colorsys.rgb_to_hls(*_rgb(h))[0] * 360
        warm = hue < 40 or hue > 330
        if h == b.get('anchor'):
            out = b['main']
        elif warm and b['accent'] != b['main']:
            # a pale warm tint stays a tint; any other warm mark stays visible on white (3 to 1 at least)
            out = b['accent'] if lum(h) < 0.30 else (shift_to_lum(b['accent'], max(lum(h), 0.6)) if lum(h) > 0.75
                                                     else shift_to_lum(b['accent'], 0.30))
        else:
            out = shift_to_lum(b['main'], _target_lum(h, b))
    b['cache'][h] = out
    return out


def ramp(n, light=0.85, dark=0.12):
    """n shades of the brand's main hue, light to dark: an ordered scale (a heat map, weak to strong)."""
    b = ACTIVE['brand'] or dict(main='1F4E79')
    th, _, ts = colorsys.rgb_to_hls(*_rgb(b['main']))
    out = []
    for i in range(n):
        l_ = light - (light - dark) * (i / max(n - 1, 1))
        out.append(_hex(*colorsys.hls_to_rgb(th, l_, max(0.3, min(ts, 0.8)))))
    return out


def palette_ok(h, brand=None):
    """True when h is a grey or a shade of the brand's main or accent hue (what the checker accepts)."""
    b = brand or ACTIVE['brand']
    if not b or is_neutral(h):
        return True
    hh = colorsys.rgb_to_hls(*_rgb(h))[0] * 360
    for c in {b['main'], b['accent'], b.get('dark', b['main'])}:
        hc = colorsys.rgb_to_hls(*_rgb(c))[0] * 360
        if min(abs(hh - hc), 360 - abs(hh - hc)) <= 14:
            return True
    return False


def contrast(a, b):
    """WCAG contrast ratio of two hex colours (1 to 21)."""
    la, lb = sorted((lum(a), lum(b)))
    return (lb + 0.05) / (la + 0.05)


def ink_for(fill, want='000000', size=10.0, bold=False):
    """the text colour to use on fill: the drawn one when it reads (4.5:1, or 3:1 for 18 pt, or 14 pt bold, and up),
    else white or near-black."""
    need = 3.0 if (size >= 18 or (size >= 14 and bold)) else 4.5
    if contrast(want, fill) >= need:
        return want
    return 'FFFFFF' if contrast('FFFFFF', fill) >= contrast('000000', fill) else '000000'
