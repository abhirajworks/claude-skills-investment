"""src/gen/common.py - the shared Generate framework (read-only for the family builders).

Everything a family builder needs that is not specific to one chart type:
  * paths and style values           style(), TITLE_RGB, SUBTITLE_RGB, SOURCE_RGB, RAMPS, text_color(), separator_width()
  * the deck and slide furniture     new_deck(), add_slide(), furniture()      (title, subtitle, source box per style-spec 3-5)
  * the Job a builder receives       Job (slide, box_emu, chart, page) + Job.name()
  * primitives (native shapes)       rect(), line(), path(), oval()           (ADR-0001: drawn shapes, never native charts)
  * text with the font calibration   TextStyle, text(), text_lines(), text_width(), line_pitch()
  * number formatting (B1)           fmt_value(), fmt_pct(), compose(), infer_format()
  * value axes                       nice_ticks(), Scale, value_axis(), axis_width()
  * legends                          legend(), legend_size()
  * label placement (B1)             fits_inside(), segment_label(), total_label(), category_label(), plot_area()

Coordinates: every builder works in CHART POINTS relative to the slide box's top-left (1 pt = 12700 EMU), the same
frame as the Rebuild Spec, so results can be compared with the original Primitives without conversion.

Measured constants (all from the 290 full specs, PROTO/full/specs; script kept in gen_results/_framework_status.json):
  - a vertically centred string (tick label, segment label) has its baseline at centre + VK[face] x size
    (Arial 0.33, Century Gothic 0.396, Calibri 0.377, Verdana 0.43; IQR 0 over 13 face/size keys, 700+ tick labels)
  - tick label right end (pen + advance) sits AXIS_GAP = 3.1 pt left of the plot (median, 600+ labels; bimodal with tick marks)
  - first category row: the GDI+ layout top sits CAT_TOP_GAP = 2.5 pt below the plot bottom (baseline = 2.5 + ascent x size,
    exact on Arial 8-12, Calibri 10, Century Gothic 10)
  - legend: swatch 9.59 pt, text layout origin LEG_TEXT_GAP = 2.27 pt right of the swatch, baseline = swatch centre + 0.35 x size,
    pitch 13.42 pt (median over 192 swatches)
  - totals: gen_marimekko.total_origin_gap (ADR-0015); separator 1.27 x h / 384.2 (style-spec 6)
Line pitch of multi-line labels = PITCH_EM[face] x size (Arial 1.1172, Century Gothic 1.1914, Calibri 1.2207, Verdana 1.2153;
measured on the specs; Calibri is its GDI+ line spacing, not usWinAscent + usWinDescent).
Text calibration: every string goes through label_box() = rebuild.add_label + TEXT_RESID (ADR-0020 amendment).
"""
import os, sys, re, json, math, copy
from functools import lru_cache
from dataclasses import dataclass, field

HERE = os.path.dirname(os.path.abspath(__file__))
SRC_DIR = os.path.dirname(HERE)
if SRC_DIR not in sys.path:
    sys.path.insert(0, SRC_DIR)
from paths import PROTO                        # noqa: E402  user rule: decks and renders only under PROTO
import fonts as F                              # noqa: E402
import chart_style as CS                       # noqa: E402  the one type scale, bar rule and colour rule
import rebuild as RB                           # noqa: E402  (primitives and the calibrated text box: add_rect/add_path/add_label)
import gen_marimekko as GM                     # noqa: E402  (total_origin_gap)
from lxml import etree                         # noqa: E402
from pptx import Presentation                  # noqa: E402
from pptx.util import Emu, Pt                  # noqa: E402
from pptx.enum.shapes import MSO_SHAPE         # noqa: E402

W = os.path.dirname(SRC_DIR)                   # the skill folder
ROOT = os.path.dirname(W)                      # its parent folder
SRC_DECK = RB.SRC
GEN_DATA = os.path.join(W, 'gen_data')
GEN_RESULTS = os.path.join(W, 'gen_results')
GEN_PROTO = os.path.join(PROTO, 'gen')
SPECS = os.path.join(PROTO, 'full', 'specs')    # full Rebuild Specs (python src/full_run.py specs) - scoring only, never builder input
A = 'http://schemas.openxmlformats.org/drawingml/2006/main'
R_NS = 'http://schemas.openxmlformats.org/officeDocument/2006/relationships'
EMU_PT = 12700


def E(pt):
    return int(round(pt * EMU_PT))


# ----------------------------------------------------------------------------------------------------------- style
@lru_cache(None)
def style():
    """style.json (template values + per_slide). Large: loaded once per process."""
    return json.load(open(os.path.join(W, 'reference', 'style.json'), encoding='utf-8'))


TITLE_RGB, SUBTITLE_RGB, SOURCE_RGB = '5C697C', '57576E', '292934'      # style-spec 3, 4, 5
TITLE_PT, SUBTITLE_PT = 40.0, {'slideLayout11.xml': 16.0, 'slideLayout12.xml': 18.0}
SOURCE_PT, SOURCE_XFRM = 9.0, (408738, 6489709, None, 230832)          # typical source box (style-spec 5)
CHART_BOX = (455930, 1598930, 8232140, 4879340)                          # typical Chart Picture box (style-spec 6)
# gallery default ramps, light -> dark, base = index 1 (style-spec 7)
RAMPS = {
    'lime': ['C4EB5E', 'A9CF41', '7C9930', '586B22', '405019'],
    'cyan': ['69EAFA', '43C2D1', '3AA6B3', '27717A', '164145'],
    'slate': ['8695BD', '6E7A9C', '4E5870', '3B4254', '2B303D'],
    'orange': ['FFB885', 'FF9C52', 'D98545', 'B7703B', '844210'],
    'coral': ['FF8673', 'FF664D', 'EA4D34', '9E3423', '5E1F15'],
    'mint': ['45FFAA', '3DE097', '35C483', '248458', '13442E'],
    'grey': ['DDDDDD', 'CAC8C8', 'BDBBBB', '99999A', '77777A'],
}
DEFAULT_SERIES = [RAMPS[k][1] for k in ('lime', 'cyan', 'slate', 'orange', 'coral', 'mint')] + ['CAC8C8']

VK = {'ARIAL': 0.33, 'CENTURY GOTHIC': 0.396, 'CALIBRI': 0.377, 'VERDANA': 0.43}
AXIS_GAP = 3.1
CAT_TOP_GAP = 2.5
LEG_SWATCH, LEG_TEXT_GAP, LEG_BASE_K, LEG_PITCH = 9.59, 2.27, 0.35, 13.42


def _lum(h):
    def c(v):
        v /= 255.0
        return v / 12.92 if v <= 0.03928 else ((v + 0.055) / 1.055) ** 2.4
    r, g, b = (int(h[i:i + 2], 16) for i in (0, 2, 4))
    return 0.2126 * c(r) + 0.7152 * c(g) + 0.0722 * c(b)


def text_color(fill):
    """Generate text colour on a fill: the deck's majority colour on that hex (chart_text.colors.lookup_table, 0.27%
    error), else white iff WCAG luminance < 0.2752 (style-spec 6 'Text colour')."""
    fill = (fill or 'FFFFFF').upper()
    lt = style().get('chart_text', {}).get('colors', {}).get('lookup_table', {})
    v = lt.get(fill)
    if isinstance(v, dict):
        v = v.get('color') or v.get('text') or max(v, key=v.get)
    if isinstance(v, str) and re.fullmatch(r'[0-9A-Fa-f]{6}', v):
        return v.upper()
    return 'FFFFFF' if _lum(fill) < 0.2752 else '000000'


def separator_width(box_h_pt):
    return round(1.27 * box_h_pt / 384.2, 3)


# ----------------------------------------------------------------------------------------------------------- deck
def new_deck():
    """The gallery deck with every slide removed: master, layouts, theme and fonts are the original ones, so
    placeholders inherit the exact title/subtitle styles (style-spec 3-4). Only reachable parts are saved."""
    prs = Presentation(SRC_DECK)
    lst = prs.slides._sldIdLst
    for sid in list(lst):
        prs.part.drop_rel(sid.get('{%s}id' % R_NS))
        lst.remove(sid)
    return prs


def layout(prs, name='slideLayout11.xml'):
    for m in prs.slide_masters:
        for lo in m.slide_layouts:
            if lo.part.partname.endswith('/' + name):
                return lo
    raise KeyError(name)


def add_slide(prs, layout_name='slideLayout11.xml'):
    return prs.slides.add_slide(layout(prs, layout_name))


def _rpr(parent, r, tag='rPr'):
    """build a:rPr from a run record {rPr: {attr: val}, latin, color, hlink}."""
    rp = etree.SubElement(parent, '{%s}%s' % (A, tag))
    for k, v in (r.get('rPr') or {}).items():
        rp.set(k, str(v))
    col = r.get('color')
    if col:
        sf = etree.SubElement(rp, '{%s}solidFill' % A)
        if isinstance(col, str):
            etree.SubElement(sf, '{%s}srgbClr' % A, val=col)
        else:
            c = etree.SubElement(sf, '{%s}%s' % (A, col.get('kind', 'schemeClr')), val=col['val'])
            for mk in ('lumMod', 'lumOff', 'tint', 'shade', 'alpha'):
                if col.get(mk) is not None:
                    etree.SubElement(c, '{%s}%s' % (A, mk), val=str(col[mk]))
    for fk in ('latin', 'ea', 'cs'):
        if r.get(fk):
            etree.SubElement(rp, '{%s}%s' % (A, fk), typeface=r[fk])
    return rp


def fill_text(shape, block, slide=None):
    """Write a furniture text block {bodyPr_xml?, paras: [{pPr, runs: [{text|br, rPr, latin, color, hlink}], end_rPr}]}
    into a shape's txBody. Hyperlinks get a relationship on the slide."""
    tx = shape._element.find('.//{http://schemas.openxmlformats.org/presentationml/2006/main}txBody')
    if tx is None:
        tx = shape.text_frame._txBody
    for p in tx.findall('{%s}p' % A):
        tx.remove(p)
    if block.get('bodyPr_xml'):
        old = tx.find('{%s}bodyPr' % A)
        new = etree.fromstring(block['bodyPr_xml'])
        if old is not None:
            tx.replace(old, new)
        else:
            tx.insert(0, new)
    for para in block.get('paras') or [{'runs': [{'text': block.get('text', '')}]}]:
        p = etree.SubElement(tx, '{%s}p' % A)
        if para.get('pPr'):
            pp = etree.SubElement(p, '{%s}pPr' % A)
            for k, v in para['pPr'].items():
                pp.set(k, str(v))
        for r in para.get('runs', []):
            if r.get('br'):
                br = etree.SubElement(p, '{%s}br' % A)
                _rpr(br, r)
                continue
            rr = etree.SubElement(p, '{%s}r' % A)
            rp = _rpr(rr, r)
            if r.get('hlink') and slide is not None:
                rid = slide.part.relate_to(r['hlink'], 'http://schemas.openxmlformats.org/officeDocument/2006/relationships/hyperlink', is_external=True)
                h = etree.SubElement(rp, '{%s}hlinkClick' % A)
                h.set('{%s}id' % R_NS, rid)
            t = etree.SubElement(rr, '{%s}t' % A)
            t.text = r.get('text', '')
        if para.get('end_rPr') is not None:
            _rpr(p, {'rPr': para['end_rPr']}, 'endParaRPr')


def furniture(slide, page):
    """Title, subtitle and source box of one generated slide (style-spec 3, 4, 5), from the page record of
    gen_data/slideNNN.json: page['title'|'subtitle'|'source'] = {paras, bodyPr_xml?, xfrm_emu?} or None.
    Title and subtitle are the layout placeholders (so master/layout styles apply exactly); xfrm_emu is set only when
    the user moved the box. The source is a TextBox, wrap=square, spAutoFit, at the typical position unless given."""
    ph = {p.placeholder_format.type: p for p in slide.placeholders}
    from pptx.enum.shapes import PP_PLACEHOLDER as PH
    title = ph.get(PH.TITLE) or ph.get(PH.CENTER_TITLE)
    sub = ph.get(PH.SUBTITLE) or next((p for p in slide.placeholders if p.placeholder_format.idx == 1), None)
    for shp, key in ((title, 'title'), (sub, 'subtitle')):
        blk = page.get(key)
        if shp is None:
            continue
        if not blk:
            shp._element.getparent().remove(shp._element)
            continue
        if blk.get('xfrm_emu'):
            x, y, w, h = blk['xfrm_emu']
            shp.left, shp.top, shp.width, shp.height = x, y, w, h
        fill_text(shp, blk, slide)
        shp.name = 'gen_' + key
    src = page.get('source')
    if src:
        x, y, w, h = src.get('xfrm_emu') or (SOURCE_XFRM[0], SOURCE_XFRM[1], 8229600, SOURCE_XFRM[3])
        tb = slide.shapes.add_textbox(x, y, w, h)
        tb.name = 'gen_source'
        blk = dict(src)
        blk.setdefault('bodyPr_xml', '<a:bodyPr xmlns:a="%s" wrap="square" rtlCol="0"><a:spAutoFit/></a:bodyPr>' % A)
        fill_text(tb, blk, slide)
    return slide


# ----------------------------------------------------------------------------------------------------------- job
@dataclass
class Job:
    """What a family builder receives. build(prs, job) draws job.chart into job.box_emu on job.slide.
    chart = one entry of gen_data/slideNNN.json['charts'] (user data only); page = the whole slide record."""
    slide: object
    box_emu: tuple
    chart: dict
    page: dict
    _n: dict = field(default_factory=dict)
    ink: list = field(default_factory=list)      # (x0, y0, x1, y1) chart pt of every string text() drew (lines keep clear)

    @property
    def ox(self):
        return self.box_emu[0]

    @property
    def oy(self):
        return self.box_emu[1]

    @property
    def w_pt(self):
        return self.box_emu[2] / EMU_PT

    @property
    def h_pt(self):
        return self.box_emu[3] / EMU_PT

    def name(self, kind, key=None):
        """unique shape name gen_<kind>_<key>[_k]. kind in seg|fill|line|text (picture_test matches on these prefixes)."""
        base = 'gen_%s_%s' % (kind, key if key is not None else 'x')
        k = self._n.get(base, 0)
        self._n[base] = k + 1
        return base if k == 0 else '%s_%d' % (base, k)

    def font(self):
        """the chart's label TextStyle from chart['style'] (face, label_pt)."""
        s = self.chart.get('style') or {}
        return TextStyle(face=(s.get('font') or 'ARIAL').upper(), size=float(s.get('label_pt') or 10))


# ----------------------------------------------------------------------------------------------------------- primitives
def rect(job, r, fill, key=None, kind='seg'):
    """filled rectangle, no outline (separators are separate lines; blueprint 3 primitives). r = (x, y, w, h) chart pt."""
    if r[2] <= 0.005 or r[3] <= 0.005:
        return None
    return RB.add_rect(job.slide, job.ox, job.oy, r, fill, job.name(kind, key))


def line(job, pts, pen, key=None):
    """open polyline. pen = {color, width_pt, dash: solid|dash|dot|custom, dash_pattern?, cap?}."""
    return RB.add_path(job.slide, job.ox, job.oy, [dict(pts=[list(p) for p in pts], closed=False)], None,
                       dict(color=pen['color'], width_pt=pen['width_pt'], dash=pen.get('dash', 'solid'),
                            dash_pattern=pen.get('dash_pattern'), cap=pen.get('cap')), job.name('line', key))


def path(job, subpaths, fill, pen=None, key=None, kind='fill'):
    """custGeom: subpaths = [{pts, types?, closed}] (types: 0 start, 1 line, 3 Bezier, as EMF+)."""
    return RB.add_path(job.slide, job.ox, job.oy, subpaths, fill, pen, job.name(kind, key))


def oval(job, r, fill, key=None, kind='fill', pen=None):
    x, y, w, h = r
    sh = job.slide.shapes.add_shape(MSO_SHAPE.OVAL, job.ox + E(x), job.oy + E(y), E(w), E(h))
    sh.name = job.name(kind, key)
    RB._plain(sh)
    RB._fill(sh._element.spPr, fill)
    if pen:
        RB._ln(sh._element.spPr, pen['color'], pen['width_pt'], pen.get('dash', 'solid'), pen.get('dash_pattern'))
    else:
        RB._ln(sh._element.spPr, None, 0)
    return sh


def separators(job, rects, width_pt, color='FFFFFF', key='sep'):
    """white separator along every shared edge of stacked rects (style-spec 6: drawn edge to edge, then a white pen)."""
    out = []
    for r in rects:
        x, y, w, h = r
        out.append(line(job, [(x, y), (x + w, y)], dict(color=color, width_pt=width_pt), key))
    return out


# ----------------------------------------------------------------------------------------------------------- text
@dataclass
class TextStyle:
    face: str = 'ARIAL'
    size: float = 10.0
    bold: bool = False
    italic: bool = False
    underline: bool = False
    color: str = '000000'
    fixed: bool = False          # True: size is final (already on the type scale), never snapped again

    def but(self, **kw):
        s = copy.copy(self)
        for k, v in kw.items():
            setattr(s, k, v)
        return s


def _sz(st):
    """the size a string is measured and drawn at: the form's size on the type scale (chart_style.snap)."""
    return st.size if st.fixed else CS.snap(st.size)


def _face(st):
    return (st.face or 'ARIAL').upper()


DEADLINE = [None]                                  # a wall-clock limit for one form's build (set by extra_make)


class FormTimeout(Exception):
    pass


def _check_deadline():
    import time as _t
    if DEADLINE[0] is not None and _t.time() > DEADLINE[0]:
        import traceback as _tb
        frames = [f for f in _tb.extract_stack()[:-2] if 'common.py' not in f.filename]
        where = ' < '.join('%s:%s %s()' % (os.path.basename(f.filename), f.lineno, f.name) for f in reversed(frames[-3:]))
        DEADLINE[0] = None
        raise FormTimeout('stopped after its time budget in ' + (where or 'an unknown loop'))


def text_width(s, st):
    """GDI+ advance of s in pt (fonts.advance; the drawn PowerPoint width is corrected by the per-font spc fit).
    Every fit or placement loop measures text, so this is where a form's time budget is checked."""
    _check_deadline()
    try:
        return F.advance(s, _face(st), _sz(st), st.bold, st.italic)
    except Exception:
        return len(s) * _sz(st) * 0.55


def metrics(st):
    """(pad, ascent, descent) in pt for the style: GDI+ pad 1/6 em, usWinAscent/Descent."""
    z = _sz(st)
    pad, asc, _, _ = RB.text_anchor(_face(st), z)
    try:
        d = F.win_metrics(_face(st), (1 if st.bold else 0) | (2 if st.italic else 0))[1]
    except Exception:
        d = 0.212
    return pad * z, asc * z, d * z


# Line pitch of a wrapped / multi-line label in em, measured on the 290 full specs (consecutive lines of one block,
# same face/size, aligned left, centre or right; PASS-BAR job): the median is exact to 0.001 em on every key with
# n >= 10 (Arial 1.1172 over 1,569 pairs, Century Gothic 1.1914 over 353, Calibri 1.2207 over 442, Verdana 1.2153
# over 110). Calibri is NOT usWinAscent + usWinDescent (1.2021): GDI+ uses its line spacing 2500/2048 = 1.2207.
PITCH_EM = {'ARIAL': 1.1172, 'CENTURY GOTHIC': 1.1914, 'CALIBRI': 1.2207, 'VERDANA': 1.2153}


def line_pitch(st):
    p = PITCH_EM.get(_face(st))
    if p:
        return p * _sz(st)
    _, a, d = metrics(st)
    return a + d


# Residual text calibration on top of rebuild.add_label (FIT per face|size|bold), per face|size|bold|italic|rotation:
# (cx, cy, k) = shift along the text (pt), shift across it (pt, + = down in the text frame), extra tracking (pt per
# character gap). Fitted by the PASS-BAR job (docs/adr/0020, amendment) on the exact-copy render of all 289 slides,
# fit set = every slide except the validation set (75 117 145 159 173 215 229 244 271 285) and the frozen hold-out
# (47 35 11 49 86 58 27 97 148 133). Model: a side error is rendered in whole px (0.45 pt) and passes at |e| <= 0.75 pt;
# a correction is kept only when it raises the expected S2 share of its key by >= 1 point. Keys absent here: no residual.
# Two iterations (fit, re-render all 289, re-fit). Iteration 2 changed only Century Gothic 12 and 13 (cy 0.45 -> 0.9).
# Measured exact-copy numbers before/after: docs/adr/0020-generate-pass.md (amendment).
TEXT_RESID = {
    'ARIAL|11|0|0|0': (0, 0, 0.03),              # n=1024, fit-set expected S2 0.697 -> 0.714
    'CENTURY GOTHIC|12|0|0|0': (0, 0.9, 0),      # n=633, 0.281 -> 0.619 (iteration 1, cy 0.45), -> 0.847 (iteration 2, cy 0.9)
    'CALIBRI|11|0|0|0': (0, 0, 0.08),            # n=563, 0.616 -> 0.687
    'ARIAL|8|0|0|0': (0, 0.45, 0.2),             # n=478, 0.400 -> 0.801
    'VERDANA|11|0|0|0': (0.1, 0.45, 0.05),       # n=163, 0.577 -> 0.729
    'CENTURY GOTHIC|9|0|0|0': (0, -0.45, 0),     # n=143, 0.776 -> 0.790
    'CENTURY GOTHIC|8|0|0|0': (0, 0, 0.04),      # n=139, 0.662 -> 0.698
    'VERDANA|12|0|0|0': (0, 0.45, 0.01),         # n=114, 0.825 -> 0.870
    'VERDANA|10|0|0|0': (0.35, 0, 0.02),         # n=57, 0.614 -> 0.779
    'ARIAL|10|1|0|0': (0.4, 0, 0.01),            # n=48, 0.542 -> 0.875
    'VERDANA|8|0|0|0': (0.45, -0.45, 0.18),      # n=41, 0.146 -> 0.615
    'VERDANA|13|0|0|0': (0.1, -0.2, 0.05),       # n=34, 0.882 -> 0.915
    'ARIAL|8|1|0|0': (0, 0.45, 0.15),            # n=31, 0.516 -> 0.989
    'CENTURY GOTHIC|13|0|0|0': (0, 0.9, 0.12),   # n=26, 0.000 -> 0.849 (iteration 1), -> 0.923 (iteration 2, cy 0.9)
    'ARIAL|8|0|0|-45': (0, 0, 0.19),             # n=22, 0.131 -> 1.000
    'CENTURY GOTHIC|14|0|0|0': (-0.3, 0.45, 0.15),  # n=17, 0.824 -> 1.000
    'ARIAL|8|1|0|-45': (0, 0.15, 0.21),          # n=17, 0.034 -> 0.942
    'ARIAL|7|0|0|0': (0, 0, 0.17),               # n=15, 0.333 -> 0.600
}


def text_resid_key(L):
    a = L.get('angle_deg') or 0
    return '%s|%g|%d|%d|%d' % ((L.get('font') or 'ARIAL').upper(), L['size_pt'], bool(L.get('bold')), bool(L.get('italic')),
                               0 if abs(a) <= 0.5 else int(round(a)))


def label_box(slide, ox, oy, L, name):
    """THE calibrated text box (every generated string goes through here, and so does the exact-copy ceiling run in
    picture_test): L = {text, font, size_pt, bold, italic, underline, color, x, y (GDI+ layout origin, chart pt),
    angle_deg}. rebuild.add_label (per-family metrics + FIT) plus the TEXT_RESID residual. ox, oy: chart box in EMU."""
    cx, cy, k = TEXT_RESID.get(text_resid_key(L), (0.0, 0.0, 0.0))
    if cx or cy:
        th = math.radians(L.get('angle_deg') or 0); c, s_ = math.cos(th), math.sin(th)
        L = dict(L, x=L['x'] + c * cx - s_ * cy, y=L['y'] + s_ * cx + c * cy)
    tb = RB.add_label(slide, ox, oy, L, name)
    if k:
        for r in tb.text_frame.paragraphs[0].runs:
            rPr = r._r.get_or_add_rPr()
            rPr.set('spc', str(int(round(int(rPr.get('spc', '0')) + k * 100))))
    return tb


def text(job, s, x, y, st, align='l', valign='baseline', angle=0.0, key=None):
    """One string (never wrapped) placed like gallery's DrawString, through the calibrated Rebuild text box.
    x: pen start (align l), centre of the advance (c) or end of the advance (r).
    y: baseline (valign baseline), visual centre (middle: baseline = y + VK x size), or GDI+ layout top (top).
    angle: degrees (rotation about the layout origin, as GDI+). Returns the text box and its approximate ink extent
    (x0, y0, x1, y1) in chart pt (for collision tests)."""
    if not s:
        return None, None
    if CS.ACTIVE['scale'] and not st.fixed:      # the type scale: the size on the scale, then the role's floor and weight
        z, b = CS.text_style(key or '', str(s), st.size, st.bold)
        st = st.but(size=z, bold=b, fixed=True)
    pad, asc, desc = metrics(st)
    wd = text_width(s, st)
    pen_x = x if align == 'l' else (x - wd / 2 if align == 'c' else x - wd)
    if valign == 'baseline':
        base = y
    elif valign == 'middle':
        base = y + VK.get(_face(st), 0.35) * _sz(st)
    else:
        base = y + asc
    lx, ly = pen_x - pad, base - asc
    if angle:
        # rotate the (pad, asc) offset so the pen lands where asked for an unrotated string at (x, y)
        th = math.radians(angle); c, s_ = math.cos(th), math.sin(th)
        lx, ly = pen_x - (c * pad - s_ * asc), base - (s_ * pad + c * asc)
    L = dict(text=s, font=_face(st), size_pt=_sz(st), bold=st.bold, italic=st.italic, underline=st.underline,
             color=st.color or '000000', x=lx, y=ly, angle_deg=angle or 0.0)
    tb = label_box(job.slide, job.ox, job.oy, L, job.name('text', key))
    if angle:            # the ink box turns with the text about the layout origin
        th = math.radians(angle); c, s_ = math.cos(th), math.sin(th)
        cs = [(lx + c * dx - s_ * dy, ly + s_ * dx + c * dy) for dx in (pad, pad + wd) for dy in (0.0, asc + desc)]
        job.ink.append((min(p[0] for p in cs), min(p[1] for p in cs), max(p[0] for p in cs), max(p[1] for p in cs)))
    else:
        job.ink.append((pen_x, base - asc, pen_x + wd, base + desc))
    return tb, (pen_x, base - asc, pen_x + wd, base + desc)


def line_clear_of_text(job, a, b, pen, key=None, pad=2.0):
    """a horizontal or vertical line from a to b drawn in pieces that leave a gap of pad pt around every string drawn so
    far on this job (job.ink) that the line would cross: a reference line never runs through a value label."""
    horiz = abs(a[1] - b[1]) < 1e-6
    u0, u1 = sorted((a[0], b[0]) if horiz else (a[1], b[1]))
    w = a[1] if horiz else a[0]
    cuts = []
    for x0, y0, x1, y1 in job.ink:
        lo, hi, c0, c1 = (x0, x1, y0, y1) if horiz else (y0, y1, x0, x1)
        if c0 - pad < w < c1 + pad and hi + pad > u0 and lo - pad < u1:
            cuts.append((lo - pad, hi + pad))
    pieces, cur = [], u0
    for lo, hi in sorted(cuts):
        if lo > cur:
            pieces.append((cur, lo))
        cur = max(cur, hi)
    if cur < u1:
        pieces.append((cur, u1))
    for p0, p1 in pieces:
        if p1 - p0 >= 1.0:
            line(job, [(p0, w), (p1, w)] if horiz else [(w, p0), (w, p1)], pen, key)


def text_lines(job, lines, x, y, st, align='c', valign='middle', key=None, pitch=None):
    """a multi-line block (one text box per line, as the EMF draws them). y refers to the whole block:
    middle = block centre, top = top of the first line's layout box, baseline = first baseline, bottom = last baseline."""
    lines = [l for l in (lines or []) if l is not None]
    if not lines:
        return []
    p = pitch or line_pitch(st)
    n = len(lines)
    if valign == 'middle':
        b0 = y + VK.get(_face(st), 0.35) * _sz(st) - (n - 1) * p / 2
    elif valign == 'top':
        b0 = y + metrics(st)[1]
    elif valign == 'bottom':
        b0 = y - (n - 1) * p
    else:
        b0 = y
    return [text(job, l, x, b0 + k * p, st, align, 'baseline', key=key) for k, l in enumerate(lines)]


def block_size(lines, st, pitch=None):
    """(width, height) of a label block in pt: widest advance, n x pitch."""
    lines = [l for l in (lines or []) if l]
    if not lines:
        return 0.0, 0.0
    return max(text_width(l, st) for l in lines), len(lines) * (pitch or line_pitch(st))


def wrap(s, st, width_pt):
    """greedy word wrap to width_pt (B1 wrap_width_pt)."""
    out, cur = [], ''
    for w_ in s.split():
        t = (cur + ' ' + w_).strip()
        if cur and text_width(t, st) > width_pt:
            out.append(cur); cur = w_
        else:
            cur = t
    if cur:
        out.append(cur)
    if CS.ACTIVE['scale'] and len(out) >= 2 and ' ' not in out[-1] and ' ' in out[-2]:
        # no orphan: a last line of one word takes the word before it, when that still fits
        head, last = out[-2].rsplit(' ', 1)
        # balance both ends in one place: the line above keeps two words or more, so no lone first word appears
        if (' ' in head or len(out) > 2) and text_width(last + ' ' + out[-1], st) <= width_pt:
            out[-2], out[-1] = head, last + ' ' + out[-1]
    if CS.ACTIVE['scale'] and len(out) >= 2 and ' ' not in out[0] and len(out[0]) <= 3 and ' ' in out[1]:
        # no lone first word ('%' over 'of portfolio'): it takes the next word when that fits, else the width grows
        nxt, rest = out[1].split(' ', 1)
        if text_width(out[0] + ' ' + nxt, st) <= width_pt * 1.25:
            out[0], out[1] = out[0] + ' ' + nxt, rest
    return out


# ----------------------------------------------------------------------------------------------------------- numbers
_NUM = re.compile(r'^(?P<open>\()?(?P<pre>[^\d\-+.]*?)(?P<sign>[-+−])?(?P<pre2>[$€£]?)(?P<num>\d[\d,]*(?:\.\d+)?|\.\d+)(?P<suf>[^\d]*?)(?P<close>\))?$')


def infer_format(text):
    """B1 format of a printed number: {prefix, suffix, decimals, thousands, pct, wrap, sign} or None.
    '$47.80M' -> prefix $, suffix M, decimals 2; '(24%)' -> pct, wrap '(...)'; '1,132M' -> thousands ','."""
    t = (text or '').strip()
    m = _NUM.match(t)
    if not m:
        return None
    num = m.group('num')
    dec = len(num.split('.')[1]) if '.' in num else 0
    suf = m.group('suf') or ''
    f = dict(prefix=(m.group('pre') or '') + (m.group('pre2') or ''), suffix=suf, decimals=dec,
             thousands=',' if ',' in num else '', pct=suf.strip().startswith('%'),
             wrap='(...)' if (m.group('open') and m.group('close')) else '', sign=m.group('sign') or '')
    return f


def parse_value(text):
    t = (text or '').strip().replace('−', '-')
    m = _NUM.match(t)
    if not m:
        return None
    v = float(m.group('num').replace(',', ''))
    return -v if m.group('sign') == '-' else v


def label_shows_value(label, v):
    """True when a reference-line label already prints the line's value ('2019 target for 2024: $1,500m' shows 1500,
    '2019 target' does not): every number in the text, thousands separators read as part of the number, a '-' or '('
    before it (or before its currency sign) as its sign; digits inside a word ('Q4', 'H1') are not a number."""
    t = (label or '').replace('−', '-')
    v = float(v)
    for m in re.finditer(r'(?<![A-Za-z0-9.,])\d[\d,]*(?:\.\d+)?', t):
        try:
            x = float(m.group(0).rstrip(',').replace(',', ''))
        except ValueError:
            continue
        pre = t[:m.start()].rstrip('$€£ ')
        if pre.endswith('-') or pre.endswith('('):
            x = -x
        if abs(x - v) <= 1e-9 * max(1.0, abs(v)):
            return True
    return False


def fmt_value(v, fmt=None):
    """format a number per B1 format.value {prefix, suffix, decimals, thousands, sign, wrap, neg: '-'|'()'}."""
    fmt = fmt or {}
    dec = int(fmt.get('decimals', 0) or 0)
    neg = v < 0
    s = ('{:,.%df}' % dec).format(abs(v)) if fmt.get('thousands') else ('{:.%df}' % dec).format(abs(v))
    s = (fmt.get('prefix') or '') + s + (fmt.get('suffix') or '')
    if neg:
        s = '(' + s + ')' if fmt.get('neg') == '()' else '-' + s
    elif fmt.get('sign') == '+':
        s = '+' + s
    if fmt.get('wrap') == '(...)':
        s = '(' + s + ')'
    return s


def fmt_pct(share, fmt=None):
    """share 0..1 -> '24%' per B1 format.pct {decimals, wrap: '' | '(...)'}."""
    fmt = dict(fmt or {})
    f = dict(decimals=fmt.get('decimals', 0), suffix='%', wrap=fmt.get('wrap', ''), sign=fmt.get('sign', ''))
    return fmt_value(share * 100.0, f)


def compose(content, fields, fmt=None, join=' '):
    """B1 label text: content = [name|value|pct, ...]; fields = {name, value, share}; fmt = {value: {...}, pct: {...}}.
    Returns a list of lines (join '\\n' stacks items)."""
    fmt = fmt or {}
    parts = []
    for c in content:
        if c == 'name' and fields.get('name'):
            parts.append(str(fields['name']))
        elif c == 'value' and fields.get('value') is not None:
            parts.append(fmt_value(fields['value'], fmt.get('value')))
        elif c == 'pct' and fields.get('share') is not None:
            parts.append(fmt_pct(fields['share'], fmt.get('pct')))
    if join == '\n':
        return parts
    return [join.join(parts)] if parts else []


# ----------------------------------------------------------------------------------------------------------- axes
def nice_ticks(lo, hi, max_ticks=6):
    """0-based 'nice' ticks (1, 2, 2.5, 5 x 10^k) covering [lo, hi] with at most max_ticks+1 values."""
    if hi <= lo:
        hi = lo + 1
    span = hi - lo
    for m in (1, 2, 2.5, 5, 10):
        step = m * 10 ** math.floor(math.log10(span / max_ticks))
        if span / step <= max_ticks:
            break
    a = math.floor(lo / step) * step
    b = math.ceil(hi / step - 1e-9) * step
    n = int(round((b - a) / step))
    return [round(a + k * step, 10) for k in range(n + 1)]


class Scale:
    """value -> pt along one axis. linear only (log/broken: family builders subclass). y axes grow upward."""
    def __init__(self, vmin, vmax, p0, p1):
        self.vmin, self.vmax, self.p0, self.p1 = float(vmin), float(vmax), float(p0), float(p1)

    def __call__(self, v):
        if self.vmax == self.vmin:
            return self.p0
        return self.p0 + (v - self.vmin) * (self.p1 - self.p0) / (self.vmax - self.vmin)


def axis_width(tick_texts, st):
    """horizontal room a left value axis needs: widest tick string + AXIS_GAP (+ the GDI+ pad)."""
    if not tick_texts:
        return 0.0
    return max(text_width(t, st) for t in tick_texts) + AXIS_GAP + metrics(st)[0]


def value_axis(job, plot, scale, ticks, st, side='left', axis_pen=None, tick_pen=None, tick_len=0.0, key='axis'):
    """y value axis. ticks = [(value, text)]; plot = (x, y, w, h). Tick labels are right-aligned AXIS_GAP left of the
    plot (left side) and vertically centred on the tick (baseline = pos + VK x size). axis_pen draws the axis line,
    tick_pen + tick_len short tick marks outward."""
    x, y, w, h = plot
    ax = x if side == 'left' else x + w
    for v, t in ticks:
        py = scale(v)
        if side == 'left':
            text(job, t, ax - AXIS_GAP - tick_len, py, st, align='r', valign='middle', key=key)
        else:
            text(job, t, ax + AXIS_GAP + tick_len, py, st, align='l', valign='middle', key=key)
        if tick_pen and tick_len:
            d = -tick_len if side == 'left' else tick_len
            line(job, [(ax, py), (ax + d, py)], tick_pen, 'tick')
    if axis_pen:
        line(job, [(ax, y), (ax, y + h)], axis_pen, key)


def category_axis_labels(job, centres, labels, plot_bottom, st, wrap_width=None, key='cat'):
    """category labels centred under each x centre, first layout top CAT_TOP_GAP below the plot. labels: str or lines."""
    for cx, lab in zip(centres, labels):
        lines = lab if isinstance(lab, list) else (wrap(lab, st, wrap_width) if wrap_width else [lab])
        text_lines(job, lines, cx, plot_bottom + CAT_TOP_GAP, st, align='c', valign='top', key=key)


# ----------------------------------------------------------------------------------------------------------- legend
def legend_size(items, st, direction='column'):
    if not items:
        return 0.0, 0.0
    wmax = max(text_width(i['name'], st) for i in items)
    if direction == 'column':
        return LEG_SWATCH + LEG_TEXT_GAP + metrics(st)[0] + wmax, len(items) * LEG_PITCH
    return sum(LEG_SWATCH + LEG_TEXT_GAP + text_width(i['name'], st) + 12 for i in items), LEG_PITCH


def legend(job, x, y, items, st, marker='square', direction='column', key='legend'):
    """legend at top-left (x, y). items = [{name, color, pen?}]. marker square|circle|line (blueprint 3 legend)."""
    cx, cy = x, y
    for it in items:
        sy = cy
        if marker == 'square':
            rect(job, (cx, sy, LEG_SWATCH, LEG_SWATCH), it['color'], key, kind='fill')
        elif marker == 'circle':
            oval(job, (cx, sy, LEG_SWATCH, LEG_SWATCH), it['color'], key)
        else:
            pen = it.get('pen') or dict(color=it['color'], width_pt=2.0)
            line(job, [(cx, sy + LEG_SWATCH / 2), (cx + 13.8, sy + LEG_SWATCH / 2)], pen, key)
        sw = LEG_SWATCH if marker != 'line' else 13.8
        text(job, it['name'], cx + sw + LEG_TEXT_GAP + metrics(st)[0], sy + LEG_SWATCH / 2 + LEG_BASE_K * st.size, st,
             align='l', valign='baseline', key=key)
        if direction == 'column':
            cy += LEG_PITCH
        else:
            cx += sw + LEG_TEXT_GAP + text_width(it['name'], st) + 12


# ----------------------------------------------------------------------------------------------------------- B1 labels
def fits_inside(rect_, lines, st, margin=1.0):
    """ADR-0006 suppression rule: a label fits inside if its block is narrower than the rect minus 2 x margin and the
    rect is at least 1.2 x the block height."""
    bw, bh = block_size(lines, st)
    return bw <= rect_[2] - 2 * margin and rect_[3] >= 1.2 * bh


def segment_label(job, rect_, lines, st, fill=None, leader='auto', position='inside', key=None, outside_side='right',
                  leader_pen=None):
    """B1 segment label. Fit order: inside (centred, colour from the fill) -> leader (outside, a short pen to the
    segment) -> suppress. Returns 'inside' | 'leader' | 'suppressed'."""
    x, y, w, h = rect_
    s = st.but(color=text_color(fill)) if fill else st
    if position == 'inside' and (leader == 'never' or fits_inside(rect_, lines, st)) and leader != 'always':
        if leader == 'never' and not fits_inside(rect_, lines, st):
            return 'suppressed'
        text_lines(job, lines, x + w / 2, y + h / 2, s, align='c', valign='middle', key=key)
        return 'inside'
    if leader == 'never':
        return 'suppressed'
    gap = 6.0
    tx = x + w + gap if outside_side == 'right' else x - gap
    text_lines(job, lines, tx + (2 if outside_side == 'right' else -2), y + h / 2, st,
               align='l' if outside_side == 'right' else 'r', valign='middle', key=key)
    line(job, [(x + w / 2, y + h / 2), (tx, y + h / 2)], leader_pen or dict(color='000000', width_pt=0.75), 'leader')
    return 'leader'


def total_label(job, stack_rect, lines, st, k_rows=0, key='total'):
    """column total centred over the stack; the last line's GDI+ layout origin sits total_origin_gap(face, size,
    k_rows) above the plot top (ADR-0015)."""
    x, y, w, h = stack_rect
    gap = GM.total_origin_gap(_face(st), st.size, k_rows)
    asc = metrics(st)[1]
    last_base = y - gap + asc
    return text_lines(job, lines, x + w / 2, last_base, st, align='c', valign='bottom', key=key)


def category_label(job, stack_rect, lines, st, plot_bottom=None, key='cat'):
    x, y, w, h = stack_rect
    pb = plot_bottom if plot_bottom is not None else y + h
    return text_lines(job, lines, x + w / 2, pb + CAT_TOP_GAP, st, align='c', valign='top', key=key)


def plot_area(job, left_axis_texts=None, st=None, top_rows=0, bottom_rows=0, right_pt=0.0, left_pt=0.0, pad=2.0,
              top_st=None, bottom_st=None):
    """PlotArea (ADR-0010): chart box minus the measured extent of each furniture item present.
    left: widest tick (style st) + AXIS_GAP (+ left_pt); top: top_rows label rows (totals, style top_st) + the totals gap;
    bottom: CAT_TOP_GAP + bottom_rows x pitch (style bottom_st); right: right_pt (legend / side column width).
    Returns (x, y, w, h) in chart pt.
    Status: blueprint 5.3 'layout computed' is not calibrated (median 38 pt worst-edge error on marimekko)."""
    st = st or job.font()
    ts, bs = top_st or job.font(), bottom_st or job.font()
    L = pad + left_pt + axis_width(left_axis_texts or [], st)
    T = pad + (top_rows * line_pitch(ts) + GM.total_origin_gap(_face(ts), ts.size) - metrics(ts)[1] if top_rows else 0.0)
    B = pad + (CAT_TOP_GAP + bottom_rows * line_pitch(bs) if bottom_rows else 0.0)
    Rr = pad + right_pt
    return (L, T, job.w_pt - L - Rr, job.h_pt - T - B)


# ----------------------------------------------------------------------------------------------------------- data helpers
def chart_box(chart):
    """slide box of a chart in EMU (gen_data placement_emu, else the typical Chart Picture box)."""
    return tuple(chart.get('placement_emu') or CHART_BOX)


def series_color(chart, name, k=0):
    for s in chart.get('series') or []:
        if s.get('name') == name and s.get('color'):
            return s['color']
    return DEFAULT_SERIES[k % len(DEFAULT_SERIES)]


def labels_for(chart, role, target=None):
    """label records of a role (and target id) from gen_data: [{target, lines, style}]."""
    return [l for l in (chart.get('labels') or {}).get(role, []) if target is None or l.get('target') == target]


def label_style(lbl, default):
    """TextStyle of a gen_data label record (its own style when given, else the default)."""
    s = (lbl or {}).get('style') or {}
    return default.but(face=(s.get('font') or default.face).upper(), size=float(s.get('size_pt') or default.size),
                       bold=bool(s.get('bold', default.bold)), italic=bool(s.get('italic', default.italic)),
                       underline=bool(s.get('underline', default.underline)), color=s.get('color') or default.color)
