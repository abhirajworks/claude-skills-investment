"""rebuild.py - Rebuild mode (ADR-0006): draw a gallery slide from its spec examples/slideNNN.json as native shapes.

Usage: python work/src/rebuild.py 13 [6 2 ...]      -> work/proto/rebuild/slideNNN.pptx

What it does:
  * opens the original deck, keeps only slide N, so title, subtitle, source box and native extras are the
    original XML, verbatim (fontScale, bodyPr and runs included; grill Q9/Q10)
  * removes each Chart Picture (any shape whose blipFill targets the chart's .emf; grill Q14)
  * redraws every Primitive of the spec in EMF drawing order (z-order = Primitive index i):
      segments / other fills  -> rectangle autoshape (rect) or custGeom (polygon / path, Beziers kept as cubicBezTo)
      lines / drawpaths       -> custGeom with no fill, exact width, colour, dash (custDash from the EMF pattern), cap
      labels                  -> zero-inset, no-wrap text box placed by text_anchor() (per-font calibration)
Coordinates: Chart Picture points (1 world unit = 1 pt exactly) + the picture's offset in EMU.
"""
import os, sys, json, math, copy
import os as _os, sys as _sys; _sys.path.insert(0, _os.path.dirname(_os.path.abspath(__file__))); from paths import PROTO  # user rule: decks/renders live in the scratchpad
from lxml import etree
from pptx import Presentation
from pptx.util import Emu, Pt
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_SHAPE
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from fonts import PPT_NAME, advance

W = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
import unpack_data as _UD  # noqa: E402
SRC = _UD.template_path(W)  # upload version: rebuilt from reference/template_parts.json
A = 'http://schemas.openxmlformats.org/drawingml/2006/main'
R = 'http://schemas.openxmlformats.org/officeDocument/2006/relationships'
FIT = {}
STRIKE_PT = float(os.environ.get('MK_STRIKE_PT', '0'))   # grill-4 Q8 / ADR-0012: no emulation by default (the 0.1 pt outline cost S2 on 70)
STRIKE_ALPHA = float(os.environ.get('MK_STRIKE_ALPHA', '0.4'))
SPC_MAP = json.load(open(os.environ['MK_SPC_MAP'], encoding='utf-8')) if os.environ.get('MK_SPC_MAP') else None
SPC_MIN_LEN = int(os.environ.get('MK_SPC_MIN_LEN', '2'))
_fp = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'text_anchor_fit.json')
if os.path.exists(_fp):
    FIT = json.load(open(_fp))   # per 'FACE|size|bold' dx, dy (pt), spc (pt per char gap) from fit_text_anchor.py
CAL = json.load(open(os.path.join(W, 'scripts', 'text_anchor.json'))) if os.path.exists(os.path.join(W, 'scripts', 'text_anchor.json')) else {}


def keep_only(prs, n):
    lst = prs.slides._sldIdLst
    for i, sid in enumerate(list(lst), 1):
        if i != n:
            prs.part.drop_rel(sid.get('{%s}id' % R))
            lst.remove(sid)


def remove_picture(slide, emf):
    for sh in list(slide.shapes):
        for rid in sh._element.xpath('.//a:blip/@r:embed'):
            try:
                if slide.part.related_part(rid).partname.endswith('/' + emf):
                    sh._element.getparent().remove(sh._element)
                    break
            except KeyError:
                pass


def E(v):
    return int(round(v * 12700))


def _ln(spPr, color, width_pt, dash='solid', pattern=None, cap=None):
    for old in spPr.findall('{%s}ln' % A):
        spPr.remove(old)
    ln = etree.SubElement(spPr, '{%s}ln' % A, w=str(E(width_pt)))
    if cap is not None:
        ln.set('cap', {0: 'flat', 1: 'sq', 2: 'rnd'}.get(cap, 'flat'))
    if color is None:
        etree.SubElement(ln, '{%s}noFill' % A)
        return
    sf = etree.SubElement(ln, '{%s}solidFill' % A)
    etree.SubElement(sf, '{%s}srgbClr' % A, val=color)
    if dash != 'solid':
        if pattern:
            cd = etree.SubElement(ln, '{%s}custDash' % A)
            for d, s in zip(pattern[0::2], pattern[1::2]):
                etree.SubElement(cd, '{%s}ds' % A, d=str(int(round(d * 100000))), sp=str(int(round(s * 100000))))
        else:
            etree.SubElement(ln, '{%s}prstDash' % A, val={'dash': 'dash', 'dot': 'sysDot', 'dashdot': 'dashDot',
                                                          'dashdotdot': 'lgDashDotDot'}.get(dash, 'dash'))
    if cap is None:
        pass


def _fill(spPr, color):
    # replace whatever fill python-pptx put there; keep element order: xfrm, geom, fill, ln
    for tag in ('solidFill', 'noFill', 'gradFill'):
        for old in spPr.findall('{%s}%s' % (A, tag)):
            spPr.remove(old)
    geom = spPr.find('{%s}custGeom' % A)
    if geom is None:
        geom = spPr.find('{%s}prstGeom' % A)
    idx = list(spPr).index(geom) + 1
    if color is None:
        spPr.insert(idx, etree.Element('{%s}noFill' % A))
    else:
        sf = etree.Element('{%s}solidFill' % A)
        etree.SubElement(sf, '{%s}srgbClr' % A, val=color)
        spPr.insert(idx, sf)


def _plain(sh):
    """strip style (theme line/fill/effects/shadow) so only explicit spPr counts."""
    st = sh._element.find('{http://schemas.openxmlformats.org/presentationml/2006/main}style')
    if st is not None:
        sh._element.remove(st)


def add_rect(slide, ox, oy, r, color, name):
    x, y, w, h = r
    sh = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, ox + E(x), oy + E(y), max(E(w), 1), max(E(h), 1))
    sh.name = name
    _plain(sh)
    spPr = sh._element.spPr
    _fill(spPr, color)
    _ln(spPr, None, 0)
    return sh


def add_path(slide, ox, oy, subpaths, fill, pen, name):
    """custGeom from EMF+ path points/types (0 start, 1 line, 3 Bezier; closed flag) or a plain point list."""
    pts = [q for sp in subpaths for q in sp['pts']]
    if not pts:
        return None
    x0 = min(p[0] for p in pts); y0 = min(p[1] for p in pts)
    x1 = max(p[0] for p in pts); y1 = max(p[1] for p in pts)
    w, h = max(E(x1 - x0), 1), max(E(y1 - y0), 1)
    sh = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, ox + E(x0), oy + E(y0), w, h)
    sh.name = name
    _plain(sh)
    spPr = sh._element.spPr
    prst = spPr.find('{%s}prstGeom' % A)
    cg = etree.Element('{%s}custGeom' % A)
    for t in ('avLst', 'gdLst', 'ahLst', 'cxnLst'):
        etree.SubElement(cg, '{%s}%s' % (A, t))
    etree.SubElement(cg, '{%s}rect' % A, l='0', t='0', r='r', b='b')
    pl = etree.SubElement(cg, '{%s}pathLst' % A)
    path = etree.SubElement(pl, '{%s}path' % A, w=str(w), h=str(h))
    if fill is None:
        path.set('fill', 'none')
    P = lambda q: dict(x=str(E(q[0] - x0)), y=str(E(q[1] - y0)))
    for sp in subpaths:
        types = sp.get('types') or [0] + [1] * (len(sp['pts']) - 1)
        k = 0
        while k < len(sp['pts']):
            t = types[k] & 7
            if k == 0 or t == 0:
                mv = etree.SubElement(path, '{%s}moveTo' % A); etree.SubElement(mv, '{%s}pt' % A, **P(sp['pts'][k])); k += 1
            elif t == 3 and k + 2 < len(sp['pts']):
                cb = etree.SubElement(path, '{%s}cubicBezTo' % A)
                for q in sp['pts'][k:k + 3]:
                    etree.SubElement(cb, '{%s}pt' % A, **P(q))
                k += 3
            else:
                ln = etree.SubElement(path, '{%s}lnTo' % A); etree.SubElement(ln, '{%s}pt' % A, **P(sp['pts'][k])); k += 1
        if sp.get('closed'):
            etree.SubElement(path, '{%s}close' % A)
    spPr.replace(prst, cg)
    _fill(spPr, fill)
    if pen:
        _ln(spPr, pen['color'], pen['width_pt'], pen.get('dash', 'solid'), pen.get('dash_pattern'), pen.get('cap'))
    else:
        _ln(spPr, None, 0)
    return sh


def text_anchor(face, size):
    """(gdi_pad_em, gdi_ascent_em, ppt_left_em, ppt_base_em) for a family; text_anchor.json overrides the defaults.
    GDI+ puts the pen at layout_x + pad*size and the baseline at layout_y + ascent*size (ascent = OS/2 usWinAscent);
    PowerPoint puts them at box_left + left*size and box_top + base*size (measured, proto/calib)."""
    f = face.upper()
    d = {'ARIAL': (1 / 6, 0.9053, 0.0788, 0.9675), 'CENTURY GOTHIC': (1 / 6, 0.9712, 0.09, 0.9787),
         'CALIBRI': (1 / 6, 0.9521, 0.0788, 0.945), 'VERDANA': (1 / 6, 1.0054, 0.1013, 0.99)}.get(f, (1 / 6, 0.9053, 0.0788, 0.9675))
    c = CAL.get(f)
    if c:
        d = (c['pad'], c['ascent'], c['left'], c['base'])
    return d


def add_label(slide, ox, oy, L, name):
    face = (L['font'] or 'Arial').upper()
    size = L['size_pt']
    pad, asc, left, base = text_anchor(face, size)
    try:
        wd = advance(L['text'], face, size, L['bold'], L['italic'])
    except Exception:
        wd = len(L['text']) * size * 0.55
    bw, bh = wd + size * 0.6, size * 1.25
    th = math.radians(L.get('angle_deg') or 0)
    c, s = math.cos(th), math.sin(th)
    fit = FIT.get('%s|%g|%d' % (face, size, 1 if L['bold'] else 0))
    if fit is None and os.environ.get('MK_NOFIT') != '1':
        # unseen size: GDI+ realises the font at an integer ppem (floor of pt*96/72); tracking = scale error x mean advance
        ppem = size * 96 / 72.0
        fit = dict(dx=-0.8, dy=0.0, spc=round((math.floor(ppem) / ppem - 1.0) * 0.8 * size * 0.5, 3))
    if os.environ.get('MK_NOFIT') == '1':
        fit = None
    fdx, fdy, fspc = (fit['dx'], fit['dy'], fit['spc']) if fit else (0.0, 0.0, 0.0)
    if SPC_MAP is not None:   # grill-3 Q8 step 2: one spc per string from GDI+ (q8_hint.py); per-face spc otherwise
        k = '%s|%s|%g|%d|%d' % (L['text'], face, size, bool(L['bold']), bool(L['italic']))
        if k in SPC_MAP and len(L['text']) >= SPC_MIN_LEN:
            fspc = SPC_MAP[k]
    # pen origin in the chart: layout origin + rotated (pad, ascent)
    px = L['x'] + c * pad * size - s * asc * size + c * fdx - s * fdy
    py = L['y'] + s * pad * size + c * asc * size + s * fdx + c * fdy
    # pen origin in the unrotated box, relative to the box centre
    lx, ly = left * size - bw / 2, base * size - bh / 2
    cx = px - (c * lx - s * ly)
    cy = py - (s * lx + c * ly)
    tb = slide.shapes.add_textbox(ox + E(cx - bw / 2), oy + E(cy - bh / 2), E(bw), E(bh))
    tb.name = name
    if L.get('angle_deg'):
        tb.rotation = L['angle_deg']
    tf = tb.text_frame
    tf.margin_left = tf.margin_right = tf.margin_top = tf.margin_bottom = 0
    tf.word_wrap = False
    tf.auto_size = None
    r = tf.paragraphs[0].add_run()
    r.text = L['text']
    r.font.size = Pt(size)
    r.font.name = PPT_NAME.get(face, L['font'].title())
    r.font.bold = bool(L['bold']); r.font.italic = bool(L['italic']); r.font.underline = bool(L['underline'])
    r.font.color.rgb = RGBColor.from_string(L['color'] or '000000')
    if abs(fspc) >= 0.01:
        r._r.get_or_add_rPr().set('spc', str(int(round(fspc * 100))))
    # grill-3 Q3: The reference tool draws some strings 2-3 times at one origin (strike_count). One text box is drawn, and the darker
    # overdrawn ink is emulated by a thin same-colour glyph outline: STRIKE_PT per extra strike (src/overdraw_ink.py)
    sc = L.get('strike_count', 1)
    if sc > 1 and STRIKE_PT > 0:
        rPr = r._r.get_or_add_rPr()
        ln = etree.SubElement(rPr, '{%s}ln' % A); ln.set('w', str(int(round(STRIKE_PT * 12700))))
        sf = etree.SubElement(ln, '{%s}solidFill' % A); clr = etree.SubElement(sf, '{%s}srgbClr' % A)
        clr.set('val', L['color'] or '000000')
        if STRIKE_ALPHA < 1:   # PowerPoint draws any glyph outline >= 1 device px, so darkness is set by alpha
            etree.SubElement(clr, '{%s}alpha' % A).set('val', str(int(round(STRIKE_ALPHA * 100000))))
        rPr.remove(ln); rPr.insert(0, ln)
    return tb


def frame_scale(ch):
    """(sx, sy) = picture box / EMF header frame, both in reference-device pixels (= world units). PowerPoint stretches the
    frame to the picture's extent, so every world coordinate is scaled by it (measured 1.0016 x 1.0026 on 648 x 384 charts)."""
    import struct
    d = open(os.path.join(os.path.dirname(SRC), 'unpacked', 'ppt', 'media', ch['emf']), 'rb').read(100)
    fr = struct.unpack('<4i', d[24:40]); dev = struct.unpack('<2i', d[72:80]); mm = struct.unpack('<2i', d[80:88])
    fw = fr[2] / 100.0 * dev[0] / mm[0]; fh = fr[3] / 100.0 * dev[1] / mm[1]
    return (ch['box_emu'][2] / 12700.0) / fw, (ch['box_emu'][3] / 12700.0) / fh


def scale_item(o, sx, sy):
    o = copy.deepcopy(o)
    P = lambda q: [q[0] * sx, q[1] * sy]
    for k in ('rect', 'geom'):
        if o.get(k):
            x, y, w, h = o[k]; o[k] = [x * sx, y * sy, w * sx, h * sy]
    if o.get('pts'):
        o['pts'] = [P(q) for q in o['pts']]
    if o.get('subpaths'):
        for sp in o['subpaths']:
            sp['pts'] = [P(q) for q in sp['pts']]
    if 'x' in o and 'y' in o and 'text' in o:
        o['x'] *= sx; o['y'] *= sy
    return o


def draw_slide(slide, n):
    spec = json.load(open(os.path.join(os.environ.get('MK_SPECS') or os.path.join(W, 'examples'), 'slide%03d.json' % n), encoding='utf-8'))  # MK_SPECS: full-deck run (grill-4 Q7)
    for ch in spec['charts']:
        remove_picture(slide, ch['emf'])
        ox, oy = ch['box_emu'][0], ch['box_emu'][1]
        sx, sy = frame_scale(ch) if os.environ.get('MK_FRAMESCALE') == '1' else (1.0, 1.0)  # tested: worse (grill Q17 notes)
        items = []
        for st in ch['stacks']:
            for sg in st['segments']:
                if not sg.get('hairline'):
                    items.append((sg['i'], 'seg', scale_item(sg, sx, sy)))
        for o in ch['other_fills']:
            items.append((o['i'], 'fill', scale_item(o, sx, sy)))
        for l in ch['lines']:
            items.append((l['i'], 'line', scale_item(l, sx, sy)))
        for t in ch['labels']:
            if t['role'] != 'blank':
                items.append((t['i'], 'text', scale_item(t, sx, sy)))
        for i, kind, o in sorted(items, key=lambda x: x[0]):
            nm = 'mk_%s_%d' % (kind, i)
            if kind in ('seg', 'fill'):
                if o['kind'] in ('rect',):
                    if o.get('rect', o.get('geom'))[2] > 0.005 and o.get('rect', o.get('geom'))[3] > 0.005:
                        add_rect(slide, ox, oy, o.get('rect') or o.get('geom'), o['fill'], nm)
                elif o['kind'] == 'poly' and o.get('pts'):
                    add_path(slide, ox, oy, [dict(pts=o['pts'], closed=True)], o['fill'], None, nm)
                elif o['kind'] == 'fillpath' and o.get('subpaths'):
                    sps = [dict(sp, closed=True) for sp in o['subpaths']]
                    add_path(slide, ox, oy, sps, o['fill'], None, nm)
                elif o['kind'] == 'fillellipse':
                    x, y, w, h = o['geom']
                    sh = slide.shapes.add_shape(MSO_SHAPE.OVAL, ox + E(x), oy + E(y), E(w), E(h)); sh.name = nm
                    _plain(sh); _fill(sh._element.spPr, o['fill']); _ln(sh._element.spPr, None, 0)
            elif kind == 'line':
                pen = dict(color=o['color'], width_pt=o['width_pt'], dash=o['dash'], dash_pattern=o.get('dash_pattern'))
                sps = o.get('subpaths') or [dict(pts=o['pts'], closed=False)]
                add_path(slide, ox, oy, sps, None, pen, nm)
            else:
                add_label(slide, ox, oy, o, nm)


def keep_many(prs, ns):
    lst = prs.slides._sldIdLst
    for i, sid in enumerate(list(lst), 1):
        if i not in ns:
            prs.part.drop_rel(sid.get('{%s}id' % R))
            lst.remove(sid)


def rebuild_deck(ns, out):
    """One deck holding every slide in ns (original order). One PowerPoint open renders them all (the reference-tool add-in's welcome
    dialog appears once per Presentations.Open, so batching removes N-1 blocking dialogs)."""
    ns = sorted(ns)
    prs = Presentation(SRC)
    keep_many(prs, set(ns))
    for sl, n in zip(prs.slides, ns):
        draw_slide(sl, n)
    os.makedirs(os.path.dirname(out), exist_ok=True)
    prs.save(out)
    return out


def rebuild(n, out_dir=None):
    prs = Presentation(SRC)
    keep_only(prs, n)
    draw_slide(prs.slides[0], n)
    out_dir = out_dir or os.path.join(PROTO, 'rebuild')
    os.makedirs(out_dir, exist_ok=True)
    out = os.path.join(out_dir, 'slide%03d.pptx' % n)
    prs.save(out)
    return out


if __name__ == '__main__':
    for a in sys.argv[1:]:
        print(rebuild(int(a)))
