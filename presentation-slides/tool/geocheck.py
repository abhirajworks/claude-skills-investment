"""geocheck.py - the geometry checker. Reads the shapes of a .pptx (not its picture) and blocks what a reader sees
as broken on a chart page.

  python geocheck.py deck.pptx [--slides 3,5] [--brand <brand folder> | --colors MAIN,ACCENT] [--band x0,y0,x1,y1]

It prints the exact faults of each slide and DECK CLEAN only when there are none. It blocks:
  TEXT OVERLAP     two strings whose ink overlaps
  TEXT ON EDGE     a string that half covers a bar or another data mark (inside it, or clear of it, is fine)
  LINE ON MARK     an arrow, bracket, connector or icon that crosses into a bar or another data mark
  LINE ON TEXT     an arrow, bracket or connector that runs through a string
  SMALL TEXT       any text under 9 pt
  VALUE NOT BOLD   a value label (a number on the chart) that is not bold
  OFF PALETTE      a fill, line or text colour that is not a grey or a shade of the brand
  LOW CONTRAST     text on a filled shape that does not read (contrast under 3 to 1)
  SMALL CHART      the chart uses less than 70% of its box, or its data less than 20% (a statement panel beside the
                   chart is taken out of the box first)
  FAT BAR / THIN BAR   a bar wider or thinner than the caps in presentation-charts/scripts/gen/chart_style.py
  OFF PAGE         text that runs off the slide
  VALUE TAGS NOT ALIGNED   value tags inside a column of sideways bars that do not share one x
  ORPHAN WRAP      a wrapped label whose last line is one short word
  TITLE NUMBER NOT ON SLIDE   a number in the action title that the slide does not show (roundings allowed)
  LABEL TOUCHES LINE   a bracket, arrow or pointer closer than 4 pt to a label
  TITLE WORD NOT ON SLIDE   a content word of the title that no text on the slide carries
  NO HEADING       a chart with no heading or unit line saying what it measures
  NO FORM TAG      chart shapes that do not say which form drew them (its own caps cannot be checked)
  MARKS OVERLAP    bubbles, dots or markers of one kind that cut into each other
  VALUE SCALE      a printed value that does not match its bar's length (3% after rounding)
  PAST AXIS        a bar or mark that runs past the top of its value axis
  BASELINE         bars of one series not on one base line (within 1 pt)
  ROW RHYTHM       bars of one group at uneven pitch (within 2 pt; bars in groups may have a second, wider gap)
  VALUE DETACHED   a value label more than 6 pt from its bar's end
  MARK SCALE       bubble areas not in proportion to their values (5%)
  LEGEND MATCH     a legend swatch in a colour no mark uses
  PANEL EDGES      panels side by side whose tops or bottoms differ by more than 1 pt
  TITLE SIZE       an action title under 1.5 times the largest chart label
  TEXT CLIPPED     a text covered by a shape drawn over it, or running out of the dark box it sits in
  TICK COLLISION   a tick or axis label touching another text
  SERIES TOO CLOSE two data colours that read as one (delta E under 10)
  LINE LOW CONTRAST  a coloured line or arrow under 3 to 1 on what it is drawn on
  EMPTY PANEL      a coloured panel with almost nothing in it
  ORDINAL NOT MONOTONIC  a legend of ordered levels whose colours do not step light to dark
  CATEGORIES TOO CLOSE   two category colours of a legend that read as one
Low contrast needs 4.5 to 1 for text under 14 pt bold or 18 pt; 3 to 1 for larger text.
Without --brand or --colors the colours cannot be checked: the run ends PALETTE NOT CHECKED and exits non-zero.
The caps and the type scale come from chart_style.py, so the drawing rule and the check are the same numbers.
"""
import argparse
import json
import math
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
for _p in (os.path.join(os.path.dirname(os.path.dirname(HERE)), "presentation-charts", "scripts", "gen"),
           os.path.join(os.path.dirname(HERE), "..", "presentation-charts", "scripts", "gen"),
           os.path.join(HERE, "vendor")):        # this skill installed alone: its own copy, kept equal by build_downloads.py
    if os.path.isfile(os.path.join(_p, "chart_style.py")):
        sys.path.insert(0, os.path.abspath(_p))
        break
import chart_style as CS                         # noqa: E402

from pptx import Presentation                    # noqa: E402
from pptx.oxml.ns import qn                      # noqa: E402

EMU_PT = 12700.0
BAND = (0.29, 1.22, 13.12, 6.78)                 # the deck's chart box (inches): under the title, over the source
FLOOR = CS.FLOOR

# shape roles, read from the names presentation-charts gives every shape: gen_<kind>_<key>
MARK = re.compile(r"gen_(seg|fill)_(seg|bar|bars|col|cols|stack|bub|bubble|area|wedge|slice|pie|circle|tile|step|block|"
                  r"cost|curve|track_?bar|hbar|vbar|colbar|s\d+)(_\d+)?$")
ANNOT_LINE = re.compile(r"gen_line_(arrow|growth|cagr|cagrh|brk|brace|bracket|elbow|callout|ptr|pointer|notearrow|"
                        r"delta|link|guide|conn|change|drop|jump|chg|up|down|curve)(_\d+)?$")
ANNOT_FILL = re.compile(r"gen_fill_(cross|icon|badge|tri|arrow|head|brk|glyph|captag|elbow|ring|pill|tag|mark|"
                        r"growth|cagr|delta|note)(_\d+)?$")
PLATE = re.compile(r"gen_(fill|seg|line)_(badge|captag|pill|tag|tagb|tagc|hl|plate|ring|delta|lbl|label)(_\d+)?$")   # a label's own plate or ring
LEADER = re.compile(r"gen_(line|fill)_(leader|ldot|lead|pin)")
BACKGROUND = re.compile(r"gen_(seg|fill)_(panel|field|bg|back|band|zone|card|plate|corner|shade|frame|box|side|sect)")


def _font_measure():
    try:
        from PIL import ImageFont
        cache = {}

        def width(s, pt, bold, face):
            f = "arialbd.ttf" if bold else "arial.ttf"
            if (face or "").lower().startswith("calibri"):
                f = "calibrib.ttf" if bold else "calibri.ttf"
            if f not in cache:
                cache[f] = ImageFont.truetype(os.path.join(os.environ.get("WINDIR", "C:/Windows"), "Fonts", f), 100)
            return cache[f].getlength(s) * pt / 100
        width("x", 10, False, "Arial")
        return width
    except Exception:
        return lambda s, pt, bold, face: len(s) * pt * (0.56 if bold else 0.52)


WIDTH = _font_measure()


# ------------------------------------------------------------------------------------------------ shapes, flattened
def _xfrm(el):
    for tag in ("p:spPr", "p:grpSpPr"):
        n = el.find(qn(tag))
        if n is not None and n.find(qn("a:xfrm")) is not None:
            return n.find(qn("a:xfrm"))
    return el.find(qn("p:xfrm"))


def _geom(xf):
    off, ext = xf.find(qn("a:off")), xf.find(qn("a:ext"))
    return (int(off.get("x")), int(off.get("y")), int(ext.get("cx")), int(ext.get("cy"))) if off is not None and ext is not None else None


def flatten(tree):
    """every drawn shape as (element, name, x, y, w, h, rot) in slide points, groups resolved."""
    out = []

    def walk(parent, tf):
        for el in parent.iterchildren():
            if el.tag not in (qn("p:sp"), qn("p:pic"), qn("p:grpSp"), qn("p:cxnSp"), qn("p:graphicFrame")):
                continue
            xf = _xfrm(el)
            if xf is None:
                continue
            g = _geom(xf)
            if g is None:
                continue
            x, y, w, h = tf(*g)
            cn = el.find(".//" + qn("p:cNvPr"))
            name = cn.get("name", "") if cn is not None else ""
            if el.tag == qn("p:grpSp"):
                ch_off, ch_ext = xf.find(qn("a:chOff")), xf.find(qn("a:chExt"))
                if ch_off is None or ch_ext is None:
                    continue
                cx, cy = int(ch_off.get("x")), int(ch_off.get("y"))
                cw, chh = max(int(ch_ext.get("cx")), 1), max(int(ch_ext.get("cy")), 1)
                sx, sy = (w / (cw / EMU_PT)), (h / (chh / EMU_PT))

                def tf2(a, b, c, d, x=x, y=y, cx=cx, cy=cy, sx=sx, sy=sy, tf=tf):
                    return x + (a - cx) / EMU_PT * sx, y + (b - cy) / EMU_PT * sy, c / EMU_PT * sx, d / EMU_PT * sy
                walk(el, lambda a, b, c, d, f=tf2: f(a, b, c, d))
                continue
            rot = float(xf.get("rot", "0")) / 60000
            if (el.find(qn("p:txBody")) is None or not name.startswith("gen_text")) and 45 < rot % 180 < 135:
                cx_, cy_ = x + w / 2, y + h / 2                # turned a quarter: width and height swap about the centre
                x, y, w, h = cx_ - h / 2, cy_ - w / 2, h, w
            out.append(dict(el=el, name=name, x=x, y=y, w=w, h=h, rot=rot,
                            flipH=xf.get("flipH") == "1", flipV=xf.get("flipV") == "1"))
    walk(tree, lambda a, b, c, d: (a / EMU_PT, b / EMU_PT, c / EMU_PT, d / EMU_PT))
    return out


def text_of(el):
    return "".join(t.text or "" for t in el.iter(qn("a:t"))).strip()


def runs(el):
    """(text, size pt or None, bold, face) of every run."""
    out = []
    for p in el.iter(qn("a:p")):
        dflt = p.find(qn("a:pPr") + "/" + qn("a:defRPr"))
        for r in p.findall(qn("a:r")):
            rp = r.find(qn("a:rPr"))
            sz = rp.get("sz") if rp is not None and rp.get("sz") else (dflt.get("sz") if dflt is not None else None)
            b = rp.get("b") if rp is not None and rp.get("b") is not None else (dflt.get("b") if dflt is not None else None)
            lat = rp.find(qn("a:latin")) if rp is not None else None
            out.append(((r.find(qn("a:t")).text or ""), int(sz) / 100 if sz else None, b in ("1", "true"),
                        lat.get("typeface") if lat is not None else "Arial"))
    return out


def _turned(s):
    """The same shape with width and height swapped about its centre."""
    cx, cy = s["x"] + s["w"] / 2, s["y"] + s["h"] / 2
    return dict(s, x=cx - s["h"] / 2, y=cy - s["w"] / 2, w=s["h"], h=s["w"])


def ink(s):
    """the box the letters of a text shape cover, in slide points (None if it has no text)."""
    el = s["el"]
    body = el.find(qn("p:txBody"))
    if body is None or not text_of(el):
        return None
    bp = body.find(qn("a:bodyPr"))
    turn = s["rot"]
    if 45 < turn % 180 < 135 and not s["name"].startswith("gen_text"):      # flatten() gave the turned box: lay the text out in the
        s = _turned(s)                                                       # upright one, and turn the result at the end
    vert = bp.get("vert") if bp is not None else None
    if vert in ("vert", "vert270"):                  # text that runs up or down inside its own box
        s, turn = _turned(s), turn + (90 if vert == "vert" else 270)
    g = lambda k, d: float(bp.get(k)) / EMU_PT if bp is not None and bp.get(k) is not None else d
    li, ri, ti, bi = g("lIns", 7.2), g("rIns", 7.2), g("tIns", 3.6), g("bIns", 3.6)
    wrap = bp is None or bp.get("wrap") != "none"
    anchor = bp.get("anchor", "t") if bp is not None else "t"
    avail = max(s["w"] - li - ri, 1)
    lines = []                                      # (width, height, align)
    for p in body.findall(qn("a:p")):
        ppr = p.find(qn("a:pPr"))
        algn = ppr.get("algn", "l") if ppr is not None else "l"
        rr = []
        dflt = ppr.find(qn("a:defRPr")) if ppr is not None else None
        for r in p.iter(qn("a:r")):
            rp = r.find(qn("a:rPr"))
            sz = (rp.get("sz") if rp is not None and rp.get("sz") else (dflt.get("sz") if dflt is not None else None))
            pt = int(sz) / 100 if sz else 18.0
            b = rp is not None and rp.get("b") in ("1", "true")
            lat = rp.find(qn("a:latin")) if rp is not None else None
            rr.append((r.find(qn("a:t")).text or "", pt, b, lat.get("typeface") if lat is not None else "Arial"))
        if not rr:
            end = p.find(qn("a:endParaRPr"))
            pt = int(end.get("sz")) / 100 if end is not None and end.get("sz") else 10.0
            lines.append((0, pt * 1.17, algn))
            continue
        pt = max(r[1] for r in rr)
        if not wrap:
            lines.append((sum(WIDTH(t, z, b, f) for t, z, b, f in rr), pt * 1.17, algn))
            continue
        cur, words = 0.0, []
        for t, z, b, f in rr:
            for w_ in re.split(r"(\s+)", t):
                if not w_:
                    continue
                ww = WIDTH(w_, z, b, f)
                if cur + ww > avail + 0.5 and cur > 0 and w_.strip():
                    lines.append((cur, pt * 1.17, algn))
                    cur = ww
                else:
                    cur += ww
        lines.append((cur, pt * 1.17, algn))
    tw = max((l[0] for l in lines), default=0)
    th = sum(l[1] for l in lines)
    if tw <= 0:
        return None
    top = s["y"] + ti if anchor == "t" else (s["y"] + s["h"] - bi - th if anchor == "b" else s["y"] + (s["h"] - th) / 2)
    algns = {l[2] for l in lines}
    al = algns.pop() if len(algns) == 1 else "l"
    left = s["x"] + li if al == "l" else (s["x"] + s["w"] - ri - tw if al == "r" else s["x"] + (s["w"] - tw) / 2)
    # the cap height sits inside the line box: trim a little at the top and bottom so stacked lines do not 'touch'
    fz = lines[0][1] / 1.17
    box = [left, top + fz * 0.12, left + tw, top + th - fz * 0.12]
    if abs(turn) > 1:                                # turned text: the box turns about the shape's centre
        cx, cy = s["x"] + s["w"] / 2, s["y"] + s["h"] / 2
        a = math.radians(turn)
        pts = [(box[i], box[j]) for i in (0, 2) for j in (1, 3)]
        pts = [(cx + (px - cx) * math.cos(a) - (py - cy) * math.sin(a), cy + (px - cx) * math.sin(a) + (py - cy) * math.cos(a)) for px, py in pts]
        box = [min(p[0] for p in pts), min(p[1] for p in pts), max(p[0] for p in pts), max(p[1] for p in pts)]
        if 5 < turn % 90 < 85:                       # slanted text: keep its true corners, the upright box around it is far too large
            _SLANT[tuple(box)] = [pts[0], pts[1], pts[3], pts[2]]
    return box


_SLANT = {}


def really_touch(a, b, pad=1.0):
    """Do two text boxes truly overlap by more than pad points? Only asked when one of them is slanted (separating axis test)."""
    qa, qb = (_SLANT.get(tuple(q)) or [(q[0], q[1]), (q[0], q[3]), (q[2], q[3]), (q[2], q[1])] for q in (a, b))
    for poly in (qa, qb):
        for (x0, y0), (x1, y1) in zip(poly, poly[1:] + poly[:1]):
            n = math.hypot(x1 - x0, y1 - y0) or 1
            ax, ay = (y1 - y0) / n, (x0 - x1) / n
            pa, pb = [p[0] * ax + p[1] * ay for p in qa], [p[0] * ax + p[1] * ay for p in qb]
            if min(max(pa), max(pb)) - max(min(pa), min(pb)) <= pad:
                return False
    return True


def segments(s):
    """the straight pieces of a line shape, in slide points (Bezier curves sampled)."""
    el, x, y, w, h = s["el"], s["x"], s["y"], s["w"], s["h"]
    segs = []
    if el.tag == qn("p:cxnSp") or (el.find(".//" + qn("a:prstGeom")) is not None and
                                   el.find(".//" + qn("a:prstGeom")).get("prst") in ("line", "straightConnector1")):
        a, b = (x, y), (x + w, y + h)
        if s["flipH"]:
            a, b = (x + w, y), (x, y + h)
        if s["flipV"]:
            a, b = (a[0], y + h), (b[0], y)
        return [(a, b)]
    for path in el.iter(qn("a:path")):
        pw, ph = float(path.get("w") or 0), float(path.get("h") or 0)
        if pw <= 0 and ph <= 0:
            continue
        P = lambda q: (x + (float(q.get("x")) / pw * w if pw else 0), y + (float(q.get("y")) / ph * h if ph else 0))
        cur = start = None
        for c in path:
            tag = c.tag.split("}")[1]
            pts = [P(q) for q in c.findall(qn("a:pt"))]
            if tag == "moveTo":
                cur = start = pts[0]
            elif tag == "lnTo" and cur:
                segs.append((cur, pts[0]))
                cur = pts[0]
            elif tag == "cubicBezTo" and cur and len(pts) == 3:
                p0 = cur
                prev = p0
                for k in range(1, 9):
                    t = k / 8
                    q = tuple((1 - t) ** 3 * p0[i] + 3 * t * (1 - t) ** 2 * pts[0][i] + 3 * t * t * (1 - t) * pts[1][i]
                              + t ** 3 * pts[2][i] for i in (0, 1))
                    segs.append((prev, q))
                    prev = q
                cur = pts[2]
            elif tag == "close" and cur and start:
                segs.append((cur, start))
                cur = start
    return segs


def seg_hits_rect(a, b, r):
    """does the segment a-b pass through the open rectangle r = [x0, y0, x1, y1]? (Liang-Barsky clip)"""
    x0, y0, x1, y1 = r
    if x1 <= x0 or y1 <= y0:
        return False
    dx, dy = b[0] - a[0], b[1] - a[1]
    t0, t1 = 0.0, 1.0
    for p, q in ((-dx, a[0] - x0), (dx, x1 - a[0]), (-dy, a[1] - y0), (dy, y1 - a[1])):
        if p == 0:
            if q <= 0:
                return False
        else:
            t = q / p
            if p < 0:
                t0 = max(t0, t)
            else:
                t1 = min(t1, t)
            if t0 >= t1:
                return False
    return t1 - t0 > 1e-6


_POLY = {}


def _poly(m):
    """the outline of a freeform mark (an area) as points, or None (read once per shape)."""
    k = id(m["el"])                                       # the element is held in the cache, so its id stays its own
    if k not in _POLY or _POLY[k][0] is not m["el"]:
        segs = segments(m) if m["el"].find(".//" + qn("a:custGeom")) is not None else []
        pts = [a for a, b in segs] if len(segs) >= 3 else None
        if pts and len(pts) > 400:                         # a long outline (a country): every k-th point is enough
            pts = pts[::max(1, len(pts) // 400)]
        _POLY[k] = (m["el"], pts)
    return _POLY[k][1]


def _inside_poly(pt, poly):
    x, y = pt
    c = False
    for (x1, y1), (x2, y2) in zip(poly, poly[1:] + poly[:1]):
        if (y1 > y) != (y2 > y) and x < (x2 - x1) * (y - y1) / (y2 - y1 + 1e-12) + x1:
            c = not c
    return c


def mark_has(pt, m, pad=2.0):
    """is the point inside the mark's real shape (by at least pad pt)? Circles and freeform areas use their outline."""
    x, y = pt
    g = m["el"].find(".//" + qn("a:prstGeom"))
    if g is not None and g.get("prst") == "ellipse":
        rx, ry = m["w"] / 2, m["h"] / 2
        if rx <= pad or ry <= pad:
            return False
        return ((x - m["x"] - rx) / (rx - pad)) ** 2 + ((y - m["y"] - ry) / (ry - pad)) ** 2 < 1
    poly = _poly(m)
    if poly:
        return all(_inside_poly((x + dx, y + dy), poly) for dx, dy in ((pad, 0), (-pad, 0), (0, pad), (0, -pad)))
    return m["x"] + pad < x < m["x"] + m["w"] - pad and m["y"] + pad < y < m["y"] + m["h"] - pad


def seg_hits_mark(a, b, m, pad=2.0):
    """does the segment a-b run into the mark's real shape? (boxes first: a segment that misses the box misses)"""
    if max(a[0], b[0]) < m["x"] or min(a[0], b[0]) > m["x"] + m["w"] or max(a[1], b[1]) < m["y"]             or min(a[1], b[1]) > m["y"] + m["h"]:
        return False
    g = m["el"].find(".//" + qn("a:prstGeom"))
    if (g is not None and g.get("prst") == "rect") or (g is None and not _poly(m)):
        return seg_hits_rect(a, b, shrink([m["x"], m["y"], m["x"] + m["w"], m["y"] + m["h"]], pad))
    n = min(60, max(4, int(((a[0] - b[0]) ** 2 + (a[1] - b[1]) ** 2) ** 0.5 / 2)))   # capped samples
    return any(mark_has((a[0] + (b[0] - a[0]) * k / n, a[1] + (b[1] - a[1]) * k / n), m, pad) for k in range(n + 1))


def shrink(r, d):
    return [r[0] + d, r[1] + d, r[2] - d, r[3] - d]


def overlap(a, b):
    return max(0.0, min(a[2], b[2]) - max(a[0], b[0])), max(0.0, min(a[3], b[3]) - max(a[1], b[1]))


_MEMO = {}                                          # per-slide caches of fills and is_filled (cleared by check_slide)


def fills(el):
    """every explicit colour of a shape: (where, hex)."""
    k = ("f", id(el))
    if k not in _MEMO:
        _MEMO[k] = (el, _fills(el))
    return list(_MEMO[k][1])


def _fills(el):
    out = []
    sp = el.find(qn("p:spPr"))
    if sp is not None:
        for c in sp.iterchildren():
            if c.tag == qn("a:solidFill"):
                v = c.find(qn("a:srgbClr"))
                if v is not None:
                    out.append(("fill", v.get("val")))
            elif c.tag == qn("a:gradFill"):
                out += [("fill", v.get("val")) for v in c.iter(qn("a:srgbClr"))]
            elif c.tag == qn("a:ln"):
                v = c.find(qn("a:solidFill") + "/" + qn("a:srgbClr"))
                if v is not None:
                    out.append(("line", v.get("val")))
    for r in el.iter(qn("a:rPr")):
        v = r.find(qn("a:solidFill") + "/" + qn("a:srgbClr"))
        if v is not None:
            out.append(("text", v.get("val")))
    return out


def is_filled(el):
    k = ("i", id(el))
    if k not in _MEMO:
        _MEMO[k] = (el, _is_filled(el))
    return _MEMO[k][1]


def _is_filled(el):
    sp = el.find(qn("p:spPr"))
    return sp is not None and (sp.find(qn("a:solidFill")) is not None or sp.find(qn("a:gradFill")) is not None)


# ------------------------------------------------------------------------------------------------ bars
def bar_faults(marks, slide_w, form=""):
    """FAT BAR / THIN BAR: a set of upright bars (one width, side by side) or sideways bars (one height, one left
    edge), measured against chart_style.CHECK. Bars that touch (a mekko, a cost curve) are not bars of a slot."""
    out = []
    rects = [m for m in marks if m["el"].find(".//" + qn("a:prstGeom")) is not None
             and m["el"].find(".//" + qn("a:prstGeom")).get("prst") == "rect" and m["w"] > 1 and m["h"] > 1
             and not re.search(r"circle|bub|wedge|slice|pie|area|curve|tile|cost|flag|stripe|icon", m["name"])]
    CK = CS.check_caps(form)
    lo, hi = CK["col_share"], CK["col_in"]
    # upright: columns = rects stacked at one x and width
    cols = {}
    for r in rects:
        cols.setdefault((round(r["x"]), round(r["w"])), []).append(r)
    units = sorted(((k[0], k[1], sum(q["h"] for q in v)) for k, v in cols.items()), key=lambda q: q[0])
    merged = []                                         # touching columns of one width: one cluster
    for u in units:
        if merged and abs(u[1] - merged[-1][3]) <= 0.12 * u[1] and 0 <= u[0] - merged[-1][1] < 1.5:
            m = merged[-1]
            merged[-1] = [m[0], u[0] + u[1], max(m[2], u[2]), u[1], m[4] + 1]
        else:
            merged.append([u[0], u[0] + u[1], u[2], u[1], 1])
    upright = [m for m in merged if m[2] >= (m[1] - m[0]) * 0.8 or m[2] > 36]
    groups = {}
    for m in upright:
        groups.setdefault(round((m[1] - m[0]) / 4), []).append(m)
    for m in merged:                                    # short steps of a bridge stand in the same slots: count them
        k = round((m[1] - m[0]) / 4)
        if m not in upright and k in groups and len(groups[k]) >= 2:
            groups[k].append(m)
    seen_up = False
    split = []
    for _, g0 in groups.items():
        for pnl in _panels([(q[0], q[1] - q[0], q) for q in g0]):
            split.append([q[2] for q in pnl])
    for g in split:
        g.sort(key=lambda q: q[0])
        if len(g) < 2:
            continue
        gaps = [b[0] - a[1] for a, b in zip(g, g[1:])]
        if min(gaps) < 2.0:
            continue                                    # touching: a mekko or a cost curve
        cen = [(q[0] + q[1]) / 2 for q in g]
        pitches = sorted(b - a for a, b in zip(cen, cen[1:]))
        pitch = pitches[len(pitches) // 2]
        w = sum(q[1] - q[0] for q in g) / len(g)
        if max(pitches) > 1.6 * pitch:                 # bars of several panels: measure each panel apart
            pitch = pitches[0]
        share, inch = w / pitch, w / 72
        seen_up = True
        if len(g) > 15 and inch <= hi[1]:
            continue                                    # a distribution of many bars: its own rhythm
        if inch > hi[1] or share > lo[1]:
            out.append(f"FAT BAR: {len(g)} columns {inch:.2f} in wide, {share:.0%} of their slot (caps {hi[1]} in, "
                       f"{lo[1]:.0%}); draw them with chart_style.slots")
        elif len(g) >= 3 and (inch < hi[0] or (share < lo[0] and pitch > 40)):
            out.append(f"THIN BAR: {len(g)} columns {inch:.2f} in wide, {share:.0%} of their slot (floors {hi[0]} in, "
                       f"{lo[0]:.0%}); draw them with chart_style.slots")
    base = []                                           # bars on one base line: none much wider than the rest
    bars_any = [m for m in marks if re.match(r"gen_(fill|seg)_(bar|bars|col|cols)(_\d+)?$", m["name"]) and m["w"] > 1]
    for r in sorted((r for r in bars_any if r["h"] >= r["w"]),            # upright bars only
                    key=lambda r: r["y"] + r["h"]):
        if base and abs(r["y"] + r["h"] - (base[-1][-1]["y"] + base[-1][-1]["h"])) <= 3:
            base[-1].append(r)
        else:
            base.append([r])
    for g in base:
        if len(g) < 3 or len(g) > 15:                   # over 15: a distribution with its own marks
            continue
        ws = sorted(q["w"] for q in g)
        med = ws[len(ws) // 2]
        odd = [q for q in g if q["w"] > 1.5 * med and med >= 7]   # slivers under 0.1 in are not bars to compare
        if odd:
            out.append(f"FAT BAR: {odd[0]['name']} is {odd[0]['w'] / 72:.2f} in wide beside bars of {med / 72:.2f} in; "
                       f"one width for bars of one chart")
    for m in upright:                                   # one lone column wider than the cap
        if (m[1] - m[0]) / 72 > hi[1] * 1.15 and m[2] > 72 and (not seen_up or not form):
            out.append(f"FAT BAR: a column {(m[1] - m[0]) / 72:.2f} in wide (cap {hi[1]} in)")
            break
    # sideways: bars of one height that start at one left edge
    rows = {}
    for r in _row_units(rects):
        if r["w"] > r["h"] * 1.5:
            rows.setdefault((round(r["x"] / 3), round(r["h"])), []).append(r)
    rlo, rhi = CK["row_share"], CK["row_in"]
    per_h = {}                                          # bars of one thickness across the chart (a distribution's
    for (_, hk), g in rows.items():                     # positive and negative sides start at different x)
        per_h[hk] = per_h.get(hk, 0) + len(g)
    for (xk, hh), g in rows.items():
        ys = sorted({round(q["y"]) for q in g})
        if len(ys) < 3 or per_h[hh] > 15:
            continue                                    # over 15 sideways bars: a distribution, drawn as fine lines
        g.sort(key=lambda q: q["y"])
        cen = sorted({round(q["y"] + q["h"] / 2, 1) for q in g})
        pitches = sorted(b - a for a, b in zip(cen, cen[1:]))
        pitch = pitches[len(pitches) // 2]
        if pitch <= hh + 1:
            continue                                    # touching rows: a table band
        share, inch = hh / pitch, hh / 72
        if inch > rhi[1] or share > rlo[1]:
            out.append(f"FAT BAR: {len(ys)} bars {inch:.2f} in thick, {share:.0%} of their row (caps {rhi[1]} in, {rlo[1]:.0%})")
        elif inch < rhi[0] or share < rlo[0]:
            out.append(f"THIN BAR: {len(ys)} bars {inch:.2f} in thick, {share:.0%} of their row (floors {rhi[0]} in, "
                       f"{rlo[0]:.0%}); make the bars thicker or the rows closer")
    return out


# ------------------------------------------------------------------------------------------------ reading faults
_NUMRE = re.compile(r"(?<![\w.])[-+]?\d[\d,]*(?:\.\d+)?")


def _nums(t):
    out = []
    for m in _NUMRE.finditer(t or ""):
        try:
            out.append((m.group(0).lstrip("+"), float(m.group(0).replace(",", ""))))
        except ValueError:
            pass
    return out


def title_number_faults(slide, texts):
    """TITLE NUMBER NOT ON SLIDE: each number in the action title must be on the slide, or be a rounding of one
    (25,000 for 25,217; 74% for 73.6%)."""
    title = None
    for sh in slide.shapes:
        if sh.is_placeholder and sh.placeholder_format.type in (1, 3) and sh.has_text_frame:
            title = sh
    if title is None:
        return []
    others = [v for s, b in texts if s["el"] is not title._element for _, v in _nums(text_of(s["el"]))]
    out = []
    for raw, v in _nums(title.text_frame.text):
        dec = len(raw.split(".")[1]) if "." in raw else 0
        ok = False
        for o in others:
            oo = abs(o)
            if abs(oo - abs(v)) < 1e-9 or round(oo, dec) == abs(v):
                ok = True
            elif dec == 0 and abs(v) >= 100:            # a round threshold: 25,000 for 25,217
                z = len(str(int(abs(v)))) - len(str(int(abs(v))).rstrip("0"))
                if z and round(oo, -z) == abs(v):
                    ok = True
        if not ok:
            out.append(f"TITLE NUMBER NOT ON SLIDE: '{raw}' in the title is not shown on the slide; show it or "
                       f"retitle from the slide's numbers")
    return out


HEADING_KEYS = {'rh', 'head', 'heading', 'unit', 'axt', 'ytitle', 'axlab', 'yt', 'bhead', 'hdr', 'leg', 'legend', 'lg',
                'ptitle', 'subtitle', 'units', 'mh', 'ct', 'cu', 'th', 'colhead', 'xt', 'xtitle', 'yaxis_t'}
# words an action title may use without the slide showing them: verbs, comparisons, links and common nouns of a claim
TITLE_FREE = set("""
a an the and or but nor of in on at to for from by with without into onto over under than then as is are was were be been
being has have had do does did not no yes it its this that these those their there here which who whom whose what when where
while why how all any each every both either neither more most less least much many few fewer one two three four five six
seven eight nine ten half third quarter fifth sixth tenth twice double triple times per about around nearly almost only
just still even also already yet again ever never always often rarely barely hardly mostly largely mainly partly well
far near high higher highest low lower lowest big bigger biggest small smaller smallest large larger largest strong
stronger strongest weak weaker weakest fast faster fastest slow slower slowest good better best bad worse worst top bottom
early earlier late later new old same other another own main key major minor real clear wide widely deep
rise rises rose risen rising grow grows grew grown growing growth fall falls fell fallen falling drop drops dropped
gain gains gained lose loses lost climb climbs climbed jump jumped slip slipped stay stays stayed remain remains remained
hold holds held keep keeps kept move moves moved moving shift shifts shifted lead leads led lag lags lagged beat beats
pass passes passed reach reaches reached hit hits match matches matched exceed exceeds exceeded double doubled doubles
halve halved cut cuts take takes took taken make makes made give gives gave show shows showed shown come comes came
run runs ran set sets go goes went gone get gets got put puts drive drives drove driven drawn draw draws pay pays paid
include includes included including depend depends depending vary varies varied flow flows flowing spend spends
change changes changed account accounts accounted matter matters mattered help helps helped need needs needed
year years month months quarter quarters decade decades since until through during against versus
share shares part parts amount amounts number numbers level levels rate rates size value values sum total totals
case cases way ways kind kinds point points pt pts percent bn billion million crore lakh trillion
interest money cash plan plans planned planning count counts list lists range ranges average averages
very them they among below above across within split manager managers matter matters asset assets class classes
now can could may might will would should different difference pattern patterns full long short most some such
own whole kind lot lots less more able need needs every each part parts other others
""".split())
# a title word the slide shows under another name
TITLE_SYNONYMS = {
    'property': ['real estate', 'reit', 'invit'], 'properties': ['real estate', 'reit'],
    'listed': ['sensex', 'index', 'listed'], 'private': ['pe ', 'vc ', 'pe/vc', 'aif', 'fund'],
    'shares': ['sensex', 'equit', 'index'], 'stocks': ['equit', 'sensex'], 'equities': ['equit'],
    'crypto': ['crypto', 'token'], 'offices': ['office'], 'firms': ['firm', 'compan'],
}


def _stem(w):
    w = re.sub(r"['\u2019]s$", "", w.lower()).strip("'\u2019")
    for suf in ("ies", "es", "s", "ed", "ing", "ly"):
        if len(w) > len(suf) + 2 and w.endswith(suf):       # hubs -> hub, fans -> fan
            return w[:-len(suf)][:5]
    return w[:5]


def title_word_faults(slide, texts):
    """TITLE WORD NOT ON SLIDE: a content word of the action title (not a verb, comparison or common word of a
    claim) that no text on the slide carries, such as 'crypto' over a chart of gold and commodities."""
    title = None
    for sh in slide.shapes:
        if sh.is_placeholder and sh.placeholder_format.type in (1, 3) and sh.has_text_frame:
            title = sh
    if title is None:
        return []
    body = " ".join(text_of(s["el"]) for s, b in texts if s["el"] is not title._element)
    have = {_stem(w) for w in re.findall(r"[A-Za-z][A-Za-z'\u2019-]+", body)}
    for w in re.findall(r"[A-Za-z][A-Za-z'\u2019-]+", body):
        for part in w.split("-"):
            if part:
                have.add(_stem(part))
    out = []
    for w in re.findall(r"[A-Za-z][A-Za-z'\u2019-]+", title.text_frame.text):
        for part in w.split("-"):
            lw = part.lower().strip("'\u2019")
            if len(lw) < 3 or lw in TITLE_FREE or _stem(lw) in have or lw.rstrip("s") in TITLE_FREE:
                continue
            if any(syn in body.lower() for syn in TITLE_SYNONYMS.get(lw, [])):
                continue
            out.append(f"TITLE WORD NOT ON SLIDE: '{part}' in the title is not on the chart; show it or retitle")
    return out


def _ellipse(s):
    g = s["el"].find(".//" + qn("a:prstGeom"))
    return g is not None and g.get("prst") == "ellipse" and abs(s["w"] - s["h"]) < 0.5 and is_filled(s["el"])


def overlap_mark_faults(gen):
    """MARKS OVERLAP: round marks of one kind (bubbles, dots, markers) that cut into each other. A circle drawn
    fully inside another (nested circles, a ring and its centre) is a design, not a collision."""
    out = []
    groups = {}
    for s in gen:
        m = re.match(r"gen_fill_(bub|bubble|dot|marker|pt|point|circle|disc)(_\d+)?$", s["name"])
        if m and _ellipse(s) and s["w"] > 6:
            groups.setdefault(m.group(1), []).append(s)
    if CS.check_caps(FORM_NOW[0]).get("overlap_ok"):
        return out                                         # the liked page lets these marks cross (a bubble grid)
    for k, g in groups.items():
        if len(g) > 25:
            continue                                       # a dense dot cloud (a scatter): dots may overlap
        hit = 0
        for i in range(len(g)):
            for j in range(i + 1, len(g)):
                a, b = g[i], g[j]
                ra, rb = a["w"] / 2, b["w"] / 2
                d = ((a["x"] + ra - b["x"] - rb) ** 2 + (a["y"] + ra - b["y"] - rb) ** 2) ** 0.5
                if abs(ra - rb) + 1 < d < ra + rb - 1:
                    hit += 1
                    if hit == 1:
                        out.append(f"MARKS OVERLAP: {a['name']} and {b['name']} cut into each other; move or size "
                                   f"them so every mark stands alone")
    return out


def _value_of(t):
    t = (t or "").strip()
    m = re.match(r"^[\(\[]?[+\-\u2212]?\s?(?:[$\u20ac\u00a3\u20b9]|Rs\.?\s?|US\$\s?)?(\d[\d,]*(?:\.\d+)?)", t)
    if not m or not CS.is_number(t):
        return None
    raw = m.group(1)
    dec = len(raw.split(".")[1]) if "." in raw else 0
    return float(raw.replace(",", "")), 10 ** -dec


SCALE_KEYS = {'val', 'tot', 'bval', 'cval', 'barv', 'value', 'sv', 'pv', 'lv', 'rv', 'amt', 'total', 'bvalue'}


def value_scale_faults(texts, marks):
    """VALUE SCALE: in one series of bars from one baseline, every printed value must match its bar's length to
    within 3% (after the printed rounding): a 71.1 on a bar drawn for 17.1 is caught."""
    out = []
    vals = [(s, b, _value_of(text_of(s["el"]))) for s, b in texts if s["name"].startswith("gen_text")]
    vals = [(s, b, v) for s, b, v in vals if v and CS.key_of(s["name"]) in SCALE_KEYS]
    rects = [m for m in marks if not _ellipse(m) and not re.search(r"circle|bub|wedge|slice|pie|area|curve|cost", m["name"])
             and (m["el"].find(".//" + qn("a:prstGeom")) is None
                  or m["el"].find(".//" + qn("a:prstGeom")).get("prst") == "rect")]
    # columns: one segment per x, bottoms on one line
    rowseg = _row_members(marks)
    xs = {}
    for r in rects:
        if id(r["el"]) not in rowseg:
            xs.setdefault(round(r["x"]), []).append(r)
    single = [g[0] for g in xs.values() if len(g) == 1]
    bases = {}
    for r in single:
        bases.setdefault(round(r["y"] + r["h"]), []).append(r)
    sets = []
    for g in bases.values():                              # one panel at a time: panels have their own axes
        for pnl in _panels([(r["x"], r["w"], r) for r in g]):
            if len(pnl) >= 3:
                sets.append(([q[2] for q in pnl], "col"))
    lefts = {}
    for r in rects:
        if r["w"] > r["h"]:
            lefts.setdefault(round(r["x"]), []).append(r)
    for g in lefts.values():
        g = [r for r in g if id(r["el"]) not in rowseg]
        ys = {}
        for r in g:
            ys.setdefault(round(r["y"]), []).append(r)
        one = sorted((v[0] for v in ys.values() if len(v) == 1), key=lambda r: r["y"])
        gaps_ok = all(b["y"] - (a["y"] + a["h"]) > 2 for a, b in zip(one, one[1:]))   # a stack is not a set of rows
        hs = [r["h"] for r in one]
        if len(one) >= 3 and gaps_ok and max(hs) <= 1.15 * min(hs):
            sets.append((one, "row"))
    for g, kind in sets:
        pairs = []
        for r in g:
            best = None
            for s, b, v in vals:
                cx, cy = (b[0] + b[2]) / 2, (b[1] + b[3]) / 2
                if kind == "col" and r["x"] - 1 <= cx <= r["x"] + r["w"] + 1 and r["y"] - 30 <= cy <= r["y"] + r["h"]:
                    d = abs(cy - r["y"])
                elif kind == "row" and r["y"] - 1 <= cy <= r["y"] + r["h"] + 1 and r["x"] <= cx <= r["x"] + r["w"] + 60:
                    d = 0
                else:
                    continue
                if best is None or d < best[0]:
                    best = (d, v, text_of(s["el"]))
            if best:
                ln_ = r["h"] if kind == "col" else r["w"]
                pairs.append((ln_, best[1], best[2]))
        good = [(l, v, u, t) for l, (v, u), t in pairs if v > u / 2 and l > 2]
        if len(good) < 3:
            continue
        hi = min(l / (v - u / 2) for l, v, u, t in good)
        lo = max(l / (v + u / 2) for l, v, u, t in good)
        if lo > hi * 1.03:
            med = sorted(q[0] / q[1] for q in good)[len(good) // 2]
            worst = max(good, key=lambda q: abs(q[0] / q[1] - med))
            out.append(f"VALUE SCALE: the label '{worst[3]}' does not match its bar's length (the other bars of the "
                       f"series are drawn to another scale)")
    return out


def past_axis_faults(gen, marks):
    """PAST AXIS: no bar or mark runs beyond the top tick (end) of its value axis."""
    out = []
    axes = []
    for s in gen:
        if re.match(r"gen_line_axis(_\d+)?$", s["name"]):
            for a, b in segments(s):
                if abs(a[0] - b[0]) < 0.5 and abs(a[1] - b[1]) > 20:
                    axes.append((a[0], min(a[1], b[1]), max(a[1], b[1])))
    for x, top, bot in axes:
        right = [ax for ax in axes if ax[0] > x + 40]
        x_end = min(ax[0] for ax in right) if right else 1e9
        for m in marks:
            if x < m["x"] < x_end and m["y"] + m["h"] <= bot + 2 and m["y"] + m["h"] > top and m["y"] < top - 2:
                out.append(f"PAST AXIS: {m['name']} runs {top - m['y']:.0f} pt past the top of its axis")
                break
    return out


def _rect_marks(marks):
    return [m for m in marks if not _ellipse(m) and not re.search(r"circle|bub|wedge|slice|pie|area|curve|cost|tile|flag|stripe|icon|strip|cell", m["name"])
            and (m["el"].find(".//" + qn("a:prstGeom")) is None
                 or m["el"].find(".//" + qn("a:prstGeom")).get("prst") == "rect")]


def _columns(marks):
    """upright bars as (left, width, top, bottom), one per column (stacked segments joined). Segments of a sideways
    stacked bar are not columns."""
    cols = {}
    rowseg = _row_members(marks)
    for m in sorted(_rect_marks(marks), key=lambda q: q["y"]):
        if id(m["el"]) in rowseg:
            continue
        if m["h"] >= 2 and m["w"] >= 4:
            k = (round(m["x"]), round(m["w"]))
            c = cols.get(k)
            if c is not None and m["y"] - c[3] > 2.0:     # not touching: a new bar at the same x, not a stack
                k = (k[0], k[1], round(m["y"]))
                c = None
            if c is None:
                c = cols.setdefault(k, [m["x"], m["w"], m["y"], m["y"] + m["h"], 0])
            c[2], c[3], c[4] = min(c[2], m["y"]), max(c[3], m["y"] + m["h"]), c[4] + 1
    # a single flat bar is a row (sideways bar), not a column
    return [c for c in cols.values() if not (c[4] == 1 and c[1] > 1.5 * (c[3] - c[2]))]


def _row_units(rects):
    """sideways bars as whole rows: segments of one row (one top, one height, end to end) joined into one bar."""
    rows = {}
    for r in rects:
        rows.setdefault((round(r["y"]), round(r["h"])), []).append(r)
    out = []
    for g in rows.values():
        g.sort(key=lambda q: q["x"])
        cur = None
        for r in g:
            if cur and r["x"] - (cur["x"] + cur["w"]) < 2.0:
                cur["w"] = max(cur["w"], r["x"] + r["w"] - cur["x"])
                cur["n"] += 1
            else:
                cur = dict(r, n=1)
                out.append(cur)
    return out


def _rows(marks):
    """sideways bars: whole rows (stacked segments joined) that are not segments of a stacked column."""
    rm = _rect_marks(marks)
    key = {}
    for m in rm:
        key.setdefault((round(m["x"]), round(m["w"])), []).append(m)
    flat = [m for m in rm if len(key[(round(m["x"]), round(m["w"]))]) == 1]
    return [u for u in _row_units(flat) if u["w"] > u["h"] * 1.5]


def _panels(cols):
    """columns (left, width, ...) split into panels where the gap between two columns is far wider than usual."""
    cols = sorted(cols, key=lambda c: c[0])
    if len(cols) < 3:
        return [cols]
    gaps = [b[0] - (a[0] + a[1]) for a, b in zip(cols, cols[1:])]
    med = sorted(gaps)[len(gaps) // 2]
    out, cur = [], [cols[0]]
    for g, c in zip(gaps, cols[1:]):
        if g > max(2.5 * med, med + 40):
            out.append(cur)
            cur = []
        cur.append(c)
    out.append(cur)
    return out


def _row_members(marks):
    """ids of rects that are segments of a sideways stacked bar (a 100% bar): they are not columns."""
    ids = set()
    rows = {}
    for r in _rect_marks(marks):
        rows.setdefault((round(r["y"]), round(r["h"])), []).append(r)
    for g in rows.values():
        g.sort(key=lambda q: q["x"])
        for a, b in zip(g, g[1:]):
            if 0 <= b["x"] - (a["x"] + a["w"]) < 2.0:
                ids.add(id(a["el"]))
                ids.add(id(b["el"]))
    return ids


def _series(items, key_w, tol=0.05):
    """group bars of one width (within tol) into series."""
    groups = []
    for it in sorted(items, key=lambda q: q[key_w]):
        if groups and abs(it[key_w] - groups[-1][0][key_w]) <= tol * groups[-1][0][key_w]:
            groups[-1].append(it)
        else:
            groups.append([it])
    return groups


def baseline_faults(marks):
    """BASELINE: bars of one series stand on one base line (within 1 pt). A bar a few points off its neighbours'
    base reads as an error; a waterfall's floating steps are far off and are not tested."""
    out = []
    for g in [p_ for g0 in _series(_columns(marks), 1) for p_ in _panels(g0)]:
        if len(g) < 3:
            continue
        bots = sorted(c[3] for c in g)
        base = bots[len(bots) // 2]
        on = [c for c in g if abs(c[3] - base) <= 1.0]
        off = [c for c in g if 1.0 < abs(c[3] - base) <= 14]
        if len(on) >= 2 and off:
            out.append(f"BASELINE: a column stands {abs(off[0][3] - base):.0f} pt off the base line of its series")
    rows = _rows(marks)
    for g in _series(rows, "h"):
        if len(g) < 3:
            continue
        lefts = sorted(m["x"] for m in g)
        base = lefts[len(lefts) // 2]
        on = [m for m in g if abs(m["x"] - base) <= 1.0 or abs(m["x"] + m["w"] - base) <= 1.0]
        off = [m for m in g if 1.0 < abs(m["x"] - base) <= 14 and abs(m["x"] + m["w"] - base) > 1.0]
        if len(on) >= 2 and off:
            out.append(f"BASELINE: a bar starts {abs(off[0]['x'] - base):.0f} pt off the base line of its series")
    return out


def _rhythm(centres):
    """None when the gaps are even, or form two even sizes (bars in groups); else the odd gap."""
    c = sorted(centres)
    gaps = [b - a for a, b in zip(c, c[1:])]
    if len(gaps) < 2:
        return None
    clusters = []
    for g in sorted(gaps):
        if clusters and g - clusters[-1][-1] <= 2.0:
            clusters[-1].append(g)
        else:
            clusters.append([g])
    if len(clusters) == 1:
        return None
    if len(clusters) == 2 and min(clusters[1]) >= 1.1 * max(clusters[0]) and len(clusters[0]) >= len(clusters[1]):
        return None                                    # bars in groups: one gap inside a group, one between
    return max(gaps) - min(gaps)


def rhythm_faults(marks):
    """ROW RHYTHM: the bars of one group sit at an even pitch (within 2 pt)."""
    out = []
    rows = _rows(marks)
    for g in _series(rows, "h"):
        lefts = {}
        for m in g:
            lefts.setdefault(round(m["x"] / 2), []).append(m)
        for gg in lefts.values():
            ys = sorted({round(m["y"] + m["h"] / 2, 1) for m in gg})
            if len(ys) >= 3:
                d = _rhythm(ys)
                if d is not None:
                    out.append(f"ROW RHYTHM: rows of one group sit at uneven gaps ({d:.0f} pt apart); keep one pitch")
                    break
    for g in [p_ for g0 in _series(_columns(marks), 1) for p_ in _panels(g0)]:
        bots = {}
        for c in g:
            bots.setdefault(round(c[3]), []).append(c)
        for gg in bots.values():
            if len(gg) >= 3:
                d = _rhythm([c[0] + c[1] / 2 for c in gg])
                if d is not None:
                    out.append(f"ROW RHYTHM: columns of one group sit at uneven gaps ({d:.0f} pt apart); keep one pitch")
                    break
    return out


def detached_faults(texts, marks, gen_all=()):
    """VALUE DETACHED: a value label sits inside its bar or within 6 pt of it. The label's bar is the nearest bar
    below it or to its left; a label that belongs to a line (a data line or marker between) is not a bar's label."""
    out = []
    rects = [m for m in _rect_marks(marks) if m["w"] >= 0.5 and m["h"] >= 0.5]
    datal = [o for o in gen_all if re.match(r"gen_line_(line|ser|series|s\d+|trend|curve|path|smooth|spline|l\d*|data)"
                                             r"(_\d+)?$", o["name"]) or _ellipse(o)]
    for s, b in texts:
        if CS.key_of(s["name"]) not in SCALE_KEYS or not CS.is_number(text_of(s["el"])):
            continue
        cx, cy = (b[0] + b[2]) / 2, (b[1] + b[3]) / 2
        if any(m["x"] - 1 <= cx <= m["x"] + m["w"] + 1 and m["y"] - 1 <= cy <= m["y"] + m["h"] + 1
               for m in rects + _row_units(rects)):
            continue                                      # inside a bar or a stacked row
        if any(o is not s and not o["name"].startswith(("gen_text", "gen_line")) and is_filled(o["el"])
               and not BACKGROUND.match(o["name"]) and not PLATE.match(o["name"])
               and o["x"] - 1 <= b[0] and b[2] <= o["x"] + o["w"] + 1 and o["y"] - 1 <= b[1] and b[3] <= o["y"] + o["h"] + 1
               for o in gen_all):
            continue                                      # inside a filled shape of any key (a final bar, a tag)
        if any(o["name"].startswith("gen_line") and (_poly(o) or o["w"] > 40 and o["h"] > 4)
               and any(_seg_dist((cx, cy), a_, c_) <= 16 for a_, c_ in segments(o)) for o in gen_all):
            continue                                      # a point label of a drawn line (a share-of-GDP line)
        below = [(m["y"] - b[3], m) for m in rects if m["x"] - 1 <= cx <= m["x"] + m["w"] + 1 and m["y"] >= b[3] - 2]
        left = [(b[0] - (m["x"] + m["w"]), m) for m in rects
                if m["y"] - 1 <= cy <= m["y"] + m["h"] + 1 and m["x"] + m["w"] <= b[0] + 2]
        right = [(m["x"] - b[2], m) for m in rects                      # a tag to the left of a floating bar
                 if m["y"] - 1 <= cy <= m["y"] + m["h"] + 1 and m["x"] >= b[2] - 2]
        above = [(b[1] - (m["y"] + m["h"]), m) for m in rects           # a tag under a bar (a negative step)
                 if m["x"] - 1 <= cx <= m["x"] + m["w"] + 1 and m["y"] + m["h"] <= b[1] + 2]
        left = left + right + above
        cand = [q for q in below + left if q[0] < 120]
        if not cand:
            continue
        gap, m = min(cand, key=lambda q: q[0])
        if gap <= 6:
            continue
        held = any(o is not s and (not o["name"].startswith("gen_text") or CS.is_number(text_of(o["el"])))
                   and o["x"] - 2 <= cx <= o["x"] + o["w"] + 2
                   and 0 <= o["y"] - b[3] <= 6 for o in gen_all)  # a zero-height bar, a baseline, or a stacked total
                                                                 # over the part values right under it
        if held:
            continue                                      # a zero-height bar or a baseline right under the value
        on_line = any(o["x"] - 4 <= cx <= o["x"] + o["w"] + 4 and o["y"] - 4 <= cy + gap and o["y"] + o["h"] + 4 >= b[1]
                      for o in datal)
        hatched = any((re.match(r"gen_line_hatch", o["name"]) or not o["name"].startswith(("gen_text", "gen_line"))
                       and o["el"].find(".//" + qn("a:ln")) is not None and not is_filled(o["el"]) and o["h"] > 4)
                      and o["x"] - 2 <= cx <= o["x"] + o["w"] + 2
                      and o["y"] <= b[3] + 6 and o["y"] + o["h"] >= b[3] for o in gen_all)
        if on_line or hatched:                            # a hatched part is part of the bar
            continue                                      # the label belongs to a line or marker near it
        where = "above" if (gap, m) in below else "past the end of"
        out.append(f"VALUE DETACHED: '{text_of(s['el'])}' sits {gap:.0f} pt {where} its bar (keep within 6 pt)")
    return out


def mark_scale_faults(gen, texts):
    """MARK SCALE: round marks of one series (bubbles) have areas in proportion to the values they carry, within
    5% after the printed rounding."""
    out = []
    groups = {}
    for s in gen:
        m = re.match(r"gen_fill_(bub|bubble|circle|disc|dot)(_\d+)?$", s["name"])
        if m and _ellipse(s) and s["w"] > 10:
            groups.setdefault(m.group(1), []).append(s)
    for k, g in groups.items():
        pairs = []
        for c in g:
            r = c["w"] / 2
            cx, cy = c["x"] + r, c["y"] + r
            inside = [(t, b) for t, b in texts if ((b[0] + b[2]) / 2 - cx) ** 2 + ((b[1] + b[3]) / 2 - cy) ** 2 < (r * 0.8) ** 2
                      and _value_of(text_of(t["el"]))]
            if len(inside) == 1:
                v, u = _value_of(text_of(inside[0][0]["el"]))
                inner = [o for o in g if o is not c and o["x"] >= c["x"] and o["x"] + o["w"] <= c["x"] + c["w"]]
                if v > u and not inner:
                    pairs.append((r * r, v, u, text_of(inside[0][0]["el"])))
        if len(pairs) < 3:
            continue
        hi = min(a / (v - u / 2) for a, v, u, t in pairs)
        lo = max(a / (v + u / 2) for a, v, u, t in pairs)
        if lo > hi * 1.05:
            med = sorted(a / v for a, v, u, t in pairs)[len(pairs) // 2]
            w = max(pairs, key=lambda q: abs(q[0] / q[1] / med - 1))
            out.append(f"MARK SCALE: the bubble for '{w[3]}' is not drawn to the same area scale as the others")
    return out


def legend_faults(gen):
    """LEGEND MATCH: every legend swatch has a fill that marks of its own shape use (a square swatch names bars,
    segments, cells or areas; a round swatch names bubbles or dots). A swatch recoloured to a colour that only some
    other kind of shape carries is caught."""
    sw, used = [], {True: set(), False: set()}
    for s in gen:
        if re.match(r"gen_(fill|seg)_(leg|legend|lg|key)(_\d+)?$", s["name"]):
            f = [h.upper() for where, h in fills(s["el"]) if where == "fill"]
            if f:
                sw.append((s, f[0]))
        elif not s["name"].startswith("gen_text") and not re.search(r"_(leg|legend|lg|key)(_\d+)?$", s["name"]) \
                and s["w"] * s["h"] > 4:
            g = s["el"].find(".//" + qn("a:prstGeom"))
            round_ = g is not None and g.get("prst") == "ellipse"
            for where, h in fills(s["el"]):
                if where == "fill" or where == "line" and not round_:
                    used[round_].add(h.upper())
                    if round_ and s["w"] <= 40:              # a small dot or marker: a square swatch may name it
                        used[False].add(h.upper())
    out = []
    for s, h in sw:
        g = s["el"].find(".//" + qn("a:prstGeom"))
        round_ = g is not None and g.get("prst") == "ellipse"
        if CS.is_neutral(h):
            continue                                       # a grey no-data key, a white frame: not a series colour
        if len(sw) >= 4 and sum(1 for _, hh in sw if hh in used[round_]) >= len(sw) - 2:
            continue                                       # a dot key for step colours; a scale key with an empty bin
        if h not in used[round_]:
            out.append(f"LEGEND MATCH: swatch {s['name']} is #{h}, a colour no {'round mark' if round_ else 'bar, cell or area'} "
                       f"on the chart uses")
    return out


def panel_edge_faults(gen, band):
    """PANEL EDGES: panels that stand side by side share their top and bottom edges (within 1 pt)."""
    out = []
    bh = (band[3] - band[1]) * 72
    ps = [s for s in gen if re.match(r"gen_(fill|seg)_(panel|field|side|band)(_\d+)?$", s["name"]) and s["h"] > 0.4 * bh]
    for i in range(len(ps)):
        for j in range(i + 1, len(ps)):
            a, b = ps[i], ps[j]
            xo = min(a["x"] + a["w"], b["x"] + b["w"]) - max(a["x"], b["x"])      # > 0 overlap, < 0 a gap
            yo = min(a["y"] + a["h"], b["y"] + b["h"]) - max(a["y"], b["y"])
            if xo > 0.5 * min(a["w"], b["w"]) or xo < -60 or yo < 0.5 * min(a["h"], b["h"]):
                continue                                   # one on top of the other, far apart, or not level
            dt, db = abs(a["y"] - b["y"]), abs((a["y"] + a["h"]) - (b["y"] + b["h"]))
            if dt > 1.0 or db > 1.0:
                out.append(f"PANEL EDGES: {a['name']} and {b['name']} stand side by side but their edges are "
                           f"{max(dt, db):.0f} pt apart")
    return out


def mark_off_page_faults(gen, sw, sh):
    """OFF PAGE for marks: no bar, panel or line runs past the slide's edge."""
    out = []
    for s in gen:
        if s["name"].startswith("gen_text"):
            continue
        if not fills(s["el"]):
            continue                                       # nothing visible
        if s["x"] < -1 or s["y"] < -1 or s["x"] + s["w"] > sw + 1 or s["y"] + s["h"] > sh + 1:
            out.append(f"OFF PAGE: {s['name']} runs past the edge of the slide")
            break
    return out


_PANELS = {}
FORM_NOW = [""]
TICK_KEYS = {'axis', 'axis2', 'tick', 'xl', 'xtick', 'xnum', 'yaxis', 'icat', 'bin', 'year', 'date', 'ival', 'ilv'}


def _seg_dist(p, a, c):
    (px, py), (ax, ay), (bx, by) = p, a, c
    dx, dy = bx - ax, by - ay
    L = dx * dx + dy * dy
    t = 0 if L == 0 else max(0.0, min(1.0, ((px - ax) * dx + (py - ay) * dy) / L))
    return ((px - ax - t * dx) ** 2 + (py - ay - t * dy) ** 2) ** 0.5


def _on_badge(b, m, shapes):
    """the text sits whole in a filled badge drawn over m (a number disc on a chevron, a ring tag on a fan)"""
    seen = False
    for q in shapes:
        if q is m:
            seen = True
            continue
        if seen and not q["name"].startswith(("gen_text", "gen_line")) and is_filled(q["el"])                 and q["w"] * q["h"] < m["w"] * m["h"]                 and q["x"] - 2 <= b[0] and b[2] <= q["x"] + q["w"] + 2 and q["y"] - 2 <= b[1] and b[3] <= q["y"] + q["h"] + 2:
            return True
    return False


def hidden_text_faults(shapes, texts):
    """TEXT CLIPPED: a text that a filled shape drawn on top of it covers (a row label under a grid), or that runs
    out of the box it sits in."""
    out = []
    order = {id(q["el"]): i for i, q in enumerate(shapes)}
    for t, b in texts:
        if not t["name"].startswith("gen_text"):
            continue
        it = order.get(id(t["el"]), -1)
        area = max((b[2] - b[0]) * (b[3] - b[1]), 1)
        for q in shapes:
            if order[id(q["el"])] <= it or q["name"].startswith("gen_text") or not is_filled(q["el"]) \
                    or not q["name"].startswith("gen_") or PLATE.match(q["name"]) \
                    or re.search(r"_(arrow|brush|tag|badge|ring)(_\d+)?$", q["name"]):
                continue
            ox, oy = overlap(b, [q["x"], q["y"], q["x"] + q["w"], q["y"] + q["h"]])
            if ox * oy > 0.5 * area and not _ellipse(q):
                out.append(f"TEXT CLIPPED: '{text_of(t['el'])[:24]}' is covered by {q['name']} drawn over it")
                break
    for t, b in texts:                                  # a text that starts in a dark box and runs out of it
        if not t["name"].startswith("gen_text"):
            continue
        cx, cy = (b[0] + b[2]) / 2, (b[1] + b[3]) / 2
        for q in shapes:
            if not q["name"].startswith(("gen_fill", "gen_seg")) or not is_filled(q["el"]) or q is t \
                    or MARK.match(q["name"]) or PLATE.match(q["name"]) or _ellipse(q) \
                    or re.search(r"_(brush|arrow|ribbon)(_\d+)?$", q["name"]) \
                    or re.search(r"_(country|cty|prov|region|state|land)(_\d+)?$", q["name"]) \
                    or q["w"] * q["h"] < 2 * (b[2] - b[0]) * (b[3] - b[1]):
                continue                                  # any box of any key big enough to hold the text
            f = [h for where, h in fills(q["el"]) if where == "fill"]
            if not f or CS.lum(f[0]) > 0.6:
                continue
            if q["x"] <= cx <= q["x"] + q["w"] and q["y"] <= cy <= q["y"] + q["h"] and \
                    (b[0] < q["x"] - 2 or b[2] > q["x"] + q["w"] + 2 or b[1] < q["y"] - 2 or b[3] > q["y"] + q["h"] + 2)                     and not _on_badge(b, q, shapes):
                out.append(f"TEXT CLIPPED: '{text_of(t['el'])[:24]}' runs out of {q['name']}")
                break
    return out[:8]


def tick_faults(texts):
    """TICK COLLISION: a tick or axis label touching another text (closer than 2 pt), or two tick labels in a row
    running together."""
    out = []
    ticks = [(t, b) for t, b in texts if CS.key_of(t["name"]) in TICK_KEYS]
    for t, b in ticks:
        for u, c in texts:
            if u is t:
                continue
            gx = max(c[0] - b[2], b[0] - c[2])
            gy = max(c[1] - b[3], b[1] - c[3])
            if max(gx, gy) < 1.0 and not (gx < -1.5 and gy < -1.5):
                out.append(f"TICK COLLISION: '{text_of(t['el'])[:12]}' touches '{text_of(u['el'])[:16]}'")
                return out
    return out


def series_close_faults(gen, marks):
    """SERIES TOO CLOSE: two different colours of data marks or data lines that read as one (delta E under 10)."""
    cols = set()
    for m in marks:
        for where, h in fills(m["el"]):
            if where == "fill" and not CS.is_neutral(h):
                cols.add(h.upper())
    for s in gen:
        if re.match(r"gen_line_(line|ser|series|s\d+|trend|curve|smooth|spline|data)(_\d+)?$", s["name"]):
            for where, h in fills(s["el"]):
                if where == "line" and not CS.is_neutral(h):
                    cols.add(h.upper())
    cols = sorted(cols)
    for i in range(len(cols)):
        for j in range(i + 1, len(cols)):
            if CS.delta_e(cols[i], cols[j]) < 10:
                return [f"SERIES TOO CLOSE: #{cols[i]} and #{cols[j]} read as one colour (delta E "
                        f"{CS.delta_e(cols[i], cols[j]):.0f}, keep 10 or more)"]
    return []


def line_contrast_faults(gen):
    """LINE LOW CONTRAST: a coloured line or arrow under 3 to 1 against what it is drawn on (a dark panel or the
    white page)."""
    out = []
    filled = []
    for s in gen:
        f = [h for where, h in fills(s["el"]) if where == "fill"]
        if s["name"].startswith("gen_line"):
            ln_ = [h for where, h in fills(s["el"]) if where == "line"]
            if not ln_:
                continue
            cx, cy = s["x"] + s["w"] / 2, s["y"] + s["h"] / 2
            under = [q for q in filled if q[0]["x"] <= cx <= q[0]["x"] + q[0]["w"] and q[0]["y"] <= cy <= q[0]["y"] + q[0]["h"]]
            bg = under[-1][1] if under else "FFFFFF"
            h = ln_[0]
            if (not CS.is_neutral(h) or CS.lum(bg) < 0.2) and CS.contrast(h, bg) < 3.0 \
                    and not re.match(r"gen_line_(hatch|sep|grid|seg|cell|leg|rule|prule|colrule|rrule|axis|era|fibre|icon|tick|base|frame|box|ring|div|track)", s["name"]):
                out.append(f"LINE LOW CONTRAST: {s['name']} #{h} on #{bg} ({CS.contrast(h, bg):.1f} to 1, needs 3)")
                if len(out) >= 4:
                    break
        elif f and not s["name"].startswith("gen_text"):
            filled.append((s, f[0]))
    return out


def scale_kind_faults(gen, texts):
    """each legend on its own: swatches split where the column breaks (a new x, or a gap over twice the pitch)."""
    sw = [s for s in gen if re.match(r"gen_(fill|seg)_(leg|legend|lg|key)(_\d+)?$", s["name"])]
    sw.sort(key=lambda q: (round(q["x"] / 6), q["y"]))
    groups, out = [], []
    for q in sw:
        if groups:
            g = groups[-1]
            gaps = [b["y"] - a["y"] for a, b in zip(g, g[1:])]
            pitch = sorted(gaps)[len(gaps) // 2] if gaps else q["h"] * 1.6
            if abs(q["x"] - g[-1]["x"]) < 6 and q["y"] - g[-1]["y"] <= max(2.2 * pitch, q["h"] * 2.5):
                g.append(q)
                continue
        groups.append([q])
    if len(groups) <= 1 or all(abs(g[0]["y"] - groups[0][0]["y"]) < 3 for g in groups):
        return _scale_kind_faults(gen, texts)            # one legend (or one row of swatches)
    for g in groups:
        ids = {id(q["el"]) for q in g}
        out += _scale_kind_faults([q for q in gen if not re.match(r"gen_(fill|seg)_(leg|legend|lg|key)(_\d+)?$", q["name"])
                                   or id(q["el"]) in ids], texts)
    return list(dict.fromkeys(out))


def _scale_kind_faults(gen, texts):
    """ORDINAL NOT MONOTONIC: a legend whose words give an order (low to high, weak to strong, bands of numbers)
    must step steadily in lightness. CATEGORIES TOO CLOSE: two swatches of a category legend that read as one."""
    sw = []
    for s in gen:
        if re.match(r"gen_(fill|seg)_(leg|legend|lg|key)(_\d+)?$", s["name"]):
            f = [h.upper() for where, h in fills(s["el"]) if where == "fill"]
            if f:
                sw.append((s, f[0]))
    if len(sw) < 3:
        return []
    sw.sort(key=lambda q: (round(q[0]["y"] / 6), q[0]["x"]))
    labels = []
    for s, h in sw:
        near = [(b[0], text_of(t["el"])) for t, b in texts if abs((b[1] + b[3]) / 2 - (s["y"] + s["h"] / 2)) < 12
                and 0 <= b[0] - s["x"] < 220]
        labels.append(min(near)[1] if near else "")
    if sum(CS.is_neutral(h) for s, h in sw) >= 2 and sum(not CS.is_neutral(h) for s, h in sw) >= 2:
        return []                                        # greys on one side, a hue on the other: a two-sided scale
    seen, rows = set(), []
    for (s, h), l in zip(sw, labels):
        if h not in seen and not CS.is_neutral(h):       # a grey 'does not apply' swatch or key box is not a level
            seen.add(h)
            rows.append((h, l))
    kind = CS.scale_kind([l for h, l in rows]) if any(l for h, l in rows) else "series"
    out = []
    ls = [CS.lum(h) for h, l in rows]
    if len(ls) >= 3:                                     # two-sided: darkest at both ends, lightest inside
        k_ = ls.index(max(ls))
        if 0 < k_ < len(ls) - 1 and all(b > a for a, b in zip(ls[:k_], ls[1:k_ + 1]))                 and all(b < a for a, b in zip(ls[k_:], ls[k_ + 1:])):
            kind = "diverging"
    ranks = [CS.level_rank(l) for h, l in rows]
    if kind == "ordinal" and sum(r is not None for r in ranks) >= 3:
        pairs = sorted((r, CS.lum(h)) for (h, l), r in zip(rows, ranks) if r is not None)
        lums = [q[1] for q in pairs]                     # weakest to strongest: darker each step, or lighter each step
        if not (all(b < a - 0.005 for a, b in zip(lums, lums[1:])) or all(b > a + 0.005 for a, b in zip(lums, lums[1:]))):
            out.append("ORDINAL NOT MONOTONIC: the legend's levels (by their words) do not get darker from the weakest "
                       "to the strongest")
    elif kind == "ordinal" and len(rows) >= 3:
        steps = [b - a for a, b in zip(ls, ls[1:])]
        if not (all(d > 0.005 for d in steps) or all(d < -0.005 for d in steps)):
            out.append("ORDINAL NOT MONOTONIC: the legend names ordered levels but its colours do not step light to "
                       "dark in that order")
    if kind == "series":
        hs = [h for h, l in rows if not CS.is_neutral(h)]
        for i in range(len(hs)):
            for j in range(i + 1, len(hs)):
                if CS.delta_e(hs[i], hs[j]) < 10:
                    return out + [f"CATEGORIES TOO CLOSE: legend colours #{hs[i]} and #{hs[j]} read as one"]
    return out


CLAIM_KEYS = {'badge', 'sum', 'uplift', 'growth', 'cagr', 'gcagr', 'tcagr', 'gshare', 'delta', 'pct', 'chg', 'diff'}


def _claim_values(texts, title_el):
    vals = []
    for t, b in texts:
        if t["el"] is title_el or CS.key_of(t["name"]) in TICK_KEYS | CLAIM_KEYS:
            continue
        for raw, v in _nums(text_of(t["el"])):
            vals.append(abs(v))
    return vals[:80]


def _derivable(c, dec, vals, tot_sets):
    """is c (printed with dec decimals) a value on the slide, or a sum, share, difference, ratio, change or CAGR of
    printed values (within the printed rounding)?"""
    tol = 0.5 * 10 ** (-dec) + 1e-9
    ok = lambda x: abs(abs(x) - c) <= tol or (dec == 0 and abs(abs(x) - c) <= 0.51)
    if any(ok(v) for v in vals):
        return True
    for tot in tot_sets:
        if ok(tot):
            return True
    for a in vals:
        for b_ in vals:
            if b_ == 0 or a is b_:
                continue
            if ok(a - b_) or ok(100.0 * a / b_) or ok(a / b_) or ok(100.0 * (a - b_) / b_):
                return True
            if a > 0 and b_ > 0:
                for n in range(1, 21):
                    if ok(100.0 * ((a / b_) ** (1.0 / n) - 1)):
                        return True
    for tot in tot_sets:
        for a in vals:
            if tot and ok(100.0 * a / tot):
                return True
    return False


def claim_faults(slide, texts):
    """CLAIM NOT FROM DATA: a percent, multiple or money figure in a change badge, a group share, a sum or a growth
    label must be a printed value, or a sum, share, difference, ratio, change or CAGR of printed values. (The title's
    numbers are checked the same way by TITLE NUMBER NOT ON SLIDE.)"""
    title = next((sh for sh in slide.shapes if sh.is_placeholder and sh.placeholder_format.type in (1, 3)
                  and sh.has_text_frame), None)
    vals = _claim_values(texts, title._element if title is not None else None)
    if len(vals) < 3:
        return []
    keys = {}
    for t, b in texts:
        k = CS.key_of(t["name"])
        if k in SCALE_KEYS:
            for raw, v in _nums(text_of(t["el"])):
                keys.setdefault(k, []).append(abs(v))
    tot_sets = [sum(v) for v in keys.values() if len(v) >= 2]
    out = []
    for t, b in texts:
        if CS.key_of(t["name"]) not in CLAIM_KEYS:
            continue
        txt = text_of(t["el"])
        if not re.search(r"%|\dx\b|[$\u20ac\u00a3\u20b9]|Rs", txt):
            continue
        for raw, v in _nums(txt):
            dec = len(raw.split(".")[1]) if "." in raw else 0
            if abs(v) < 1e-9:
                continue
            if not _derivable(abs(v), dec, vals, tot_sets):
                out.append(f"CLAIM NOT FROM DATA: '{txt[:24]}' is not a value on the slide or a sum, share, change or "
                           f"CAGR of the values drawn")
                break
    out += word_claim_faults(slide, texts, title, keys, tot_sets)
    return out[:4]


SHARE_WORDS = [(r"\btwo[- ]thirds\b", 2 / 3), (r"\bthree[- ]quarters\b", 0.75), (r"\bhalf\b", 0.5),
               (r"\b(a|one) third\b", 1 / 3), (r"\b(a|one) quarter\b", 0.25), (r"\b(a|one) fifth\b", 0.2),
               (r"\b(a|one) tenth\b", 0.1)]
MULT_WORDS = [(r"\bdoubl(e|es|ed|ing)\b", 2.0), (r"\btripl(e|es|ed|ing)\b", 3.0), (r"\bquadrupl(e|es|ed|ing)\b", 4.0),
              (r"\bhalv(e|es|ed|ing)\b", 0.5)]
GROW_RE = re.compile(r"\b(grow|grows|grew|growing|rise|rises|rose|up|climb|climbs|climbed|gain|gains|jump|jumps|"
                     r"increase|increases|fall|falls|fell|down|drop|drops|cut|shrink|shrinks)\b[^%]{0,24}?"
                     r"(\d+(?:\.\d+)?)\s?%", re.I)


def word_claim_faults(slide, texts, title, keys, tot_sets):
    """CLAIM NOT FROM DATA in words: "half", "a third", "a fifth", "double", "triple", and "grow N%" in the title or
    any sentence must match the values printed. A share word is checked against the printed percents (within 5
    points) or else a value over its series total; a multiple against each series' last over first value; a growth
    figure against each series' change from first to last (within 3 points, or its CAGR when the text says a year)."""
    sents = []
    if title is not None:
        sents.append(title.text_frame.text)
    for t, b in texts:
        tx = text_of(t["el"])
        if t["name"].startswith("gen_text") and 4 <= len(tx.split()) <= 14:   # a title-like line; long notes cite sources
            sents.append(tx)
    pcts = []
    for t, b in texts:
        tx = text_of(t["el"])
        if t["el"] is (title._element if title is not None else None):
            continue
        pcts += [float(m) for m in re.findall(r"(\d+(?:\.\d+)?)\s?%", tx) if len(tx.split()) <= 3]
    series = [v for v in keys.values() if len(v) >= 2]
    shares = [a / tot for v in series for a in v for tot in [sum(v), max(v)] if tot]
    shares += [a / tot for tot in tot_sets for v in series for a in v if tot]
    for v in series:                                   # one value against another in its series (1.85 vs 31.50)
        shares += [a / b_ for a in v for b_ in v if b_ and a <= b_]
    out = []
    for tx in sents:
        low = tx.lower()
        for rx, f in SHARE_WORDS:
            if re.search(rx, low) and not re.search(rx + r"\s+(of\s+)?(the\s+)?(year|decade|century|time)", low):
                ok = any(abs(p - 100 * f) <= 5 for p in pcts) if pcts else any(abs(x - f) <= 0.05 for x in shares)
                if not ok:
                    out.append(f"CLAIM NOT FROM DATA: '{tx[:30]}' says {re.search(rx, low).group(0)}, but no printed "
                               f"share is near {100 * f:.0f}%")
                break
        for rx, f in MULT_WORDS:
            if re.search(rx, low):
                ratios = [v[-1] / v[0] for v in series if v[0]] + [max(v) / min(v) for v in series if min(v)]
                if f < 1:
                    ratios = [1 / r for r in ratios if r]
                if ratios and not any(abs(r - f) <= 0.2 * f for r in ratios):
                    out.append(f"CLAIM NOT FROM DATA: '{tx[:30]}' says {re.search(rx, low).group(0)}, but no series "
                               f"changes about {f:g} times")
                break
        for m in GROW_RE.finditer(tx):
            if re.search(r"\b(above|below|over|under|than|least|most|to)\b", m.group(0), re.I):
                continue                                  # a threshold or a level ("gain above 5%", "fell to 3%")
            c = float(m.group(2))
            yearly = re.search(r"a year|per year|yearly|annual|cagr|p\.a\.", low)
            ch = []
            for v in series:
                a, z = v[0], v[-1]
                if a and z:
                    ch.append(abs(100 * (z - a) / a))
                    for n in range(1, 21):
                        if yearly:
                            ch.append(abs(100 * ((max(z, a) / min(z, a)) ** (1 / n) - 1)))
            if ch and not any(abs(x - c) <= 3 for x in ch) and not any(abs(p - c) <= 0.5 for p in pcts):
                out.append(f"CLAIM NOT FROM DATA: '{tx[:30]}' says {m.group(0)[-12:]}, but no series changes by that much")
            break
    return list(dict.fromkeys(out))[:3]


def invisible_faults(gen, texts, marks):
    """DATA MARK INVISIBLE (a bar or mark under 1.3 to 1 against what it sits on), ICON INVISIBLE and ZONE OUTLINE
    (icon strokes or a zone's outline under 1.5 to 1 against the tile or cells under them), EMPTY PLACEHOLDER PANEL
    (a grey picture slot with no picture)."""
    out = []
    filled = []
    icons = []
    for s_ in gen:
        f = [h for where, h in fills(s_["el"]) if where == "fill"]
        ln_ = [h for where, h in fills(s_["el"]) if where == "line"]
        cx, cy = s_["x"] + s_["w"] / 2, s_["y"] + s_["h"] / 2
        under = [q for q in filled if q[0]["x"] <= cx <= q[0]["x"] + q[0]["w"] and q[0]["y"] <= cy <= q[0]["y"] + q[0]["h"]]
        bg = under[-1][1] if under else "FFFFFF"
        nm = s_["name"]
        if s_ in marks and f and not _ellipse(s_) and not CS.is_neutral(f[0]) and not (under and under[-1][0] in marks) and CS.contrast(f[0], bg) < 1.3 and CS.delta_e(f[0], bg) < 20                 and s_["w"] * s_["h"] > 30:                 # neither lighter nor a different colour: it does not show
            out.append(f"DATA MARK INVISIBLE: {nm} #{f[0]} on #{bg} ({CS.contrast(f[0], bg):.2f} to 1)")
        if re.match(ICON_RE, nm):
            icons.append(s_)
        if re.match(r"gen_(line|fill|seg)_(zone|hl|highlight|outline|ring)(_\d+)?$", nm) and ln_ and under \
                and not f:                                 # an outline on cells; a filled tag with a border is a tag
            if CS.contrast(ln_[0], bg) < 1.5 and CS.delta_e(ln_[0], bg) < 20:
                out.append(f"ZONE OUTLINE: {nm} outline #{ln_[0]} does not show on #{bg}")
        if re.match(r"gen_(fill|seg)_(photo|pic|img|image|slot)(_\d+)?$", nm) and f and CS.is_neutral(f[0])                 and not any(o is not s_ and gen.index(o) > gen.index(s_) and not o["name"].startswith("gen_text")
                            and s_["x"] - 1 <= o["x"] and o["x"] + o["w"] <= s_["x"] + s_["w"] + 1
                            and s_["y"] - 1 <= o["y"] and o["y"] + o["h"] <= s_["y"] + s_["h"] + 1 for o in gen):
            out.append(f"EMPTY PLACEHOLDER PANEL: {nm} is a grey picture slot with no picture")
        if f and not nm.startswith("gen_text"):
            filled.append((s_, f[0]))
    out += icon_faults(icons, filled)
    return list(dict.fromkeys(out))[:6]


ICON_RE = r"gen_(fill|line)_(icon|glyph|sicon|go|disc|ring|hub)(_\d+)?$"


def icon_faults(icons, filled):
    """ICON INVISIBLE: one icon is all its touching parts (a glyph on its own disc, a child shape on the adult shape,
    a hub in a ring); the parts are never tested against each other. The icon is invisible only when no part of it
    shows against the ground under it (the top non-icon fill, or the white page)."""
    groups = []
    for s_ in icons:
        bx = (s_["x"] - 1, s_["y"] - 1, s_["x"] + s_["w"] + 1, s_["y"] + s_["h"] + 1)
        hit = [g for g in groups if any(bx[0] <= o["x"] + o["w"] and o["x"] <= bx[2] and bx[1] <= o["y"] + o["h"]
                                        and o["y"] <= bx[3] for o in g)]
        merged = [s_]
        for g in hit:
            merged += g
            groups.remove(g)
        groups.append(merged)
    out = []
    for g in groups:
        x0 = min(o["x"] for o in g); x1 = max(o["x"] + o["w"] for o in g)
        y0 = min(o["y"] for o in g); y1 = max(o["y"] + o["h"] for o in g)
        cx, cy = (x0 + x1) / 2, (y0 + y1) / 2
        ground = [h for q, h in filled if q not in g and not re.match(ICON_RE, q["name"])
                  and q["x"] <= cx <= q["x"] + q["w"] and q["y"] <= cy <= q["y"] + q["h"]]
        bg = ground[-1] if ground else "FFFFFF"
        cols = [h for o in g for where, h in fills(o["el"]) if where in ("fill", "line")]
        if cols and all(CS.contrast(h, bg) < 1.5 and CS.delta_e(h, bg) < 20 for h in cols):
            out.append(f"ICON INVISIBLE: {g[0]['name']} ({len(g)} parts) #{cols[0]} on #{bg}")
    return out[:3]


def tick_row_faults(texts):
    """TICK ROW: the tick labels of one category axis share one row; one that drops below or rises above the others
    (under a zero line) is a fault."""
    rows = {}
    for t, b in texts:
        if CS.key_of(t["name"]) in ("xl", "xtick", "xnum", "icat"):
            rows.setdefault(CS.key_of(t["name"]), []).append(((b[1] + b[3]) / 2, text_of(t["el"])))
    out = []
    for k, r in rows.items():
        if len(r) < 4:
            continue
        ys = sorted(y for y, _ in r)
        clusters = []
        for y in ys:
            if clusters and y - clusters[-1][-1] <= 3:
                clusters[-1].append(y)
            else:
                clusters.append([y])
        lone = [c for c in clusters if len(c) == 1 and len(clusters) > 1]
        off = [txt for y, txt in r if any(abs(y - c[0]) < 0.5 for c in lone) and
               min(abs(y - c2[0]) for c2 in clusters if c2 not in lone) < 30]
        if off:
            out.append(f"TICK ROW: tick label '{off[0][:10]}' sits off its axis row")
    return out


def legend_order_faults(gen):
    """LEGEND MATCH (order): when the legend's colours are exactly the colours of a stack, the legend must name them
    in the stack's order (top down or bottom up); a swapped pair means two names sit on the wrong colours."""
    sw = sorted([q for q in gen if re.match(r"gen_(fill|seg)_(leg|legend|lg|key)(_\d+)?$", q["name"])],
                key=lambda q: (round(q["y"] / 6), q["x"]))
    leg = []
    for q in sw:
        f = [h.upper() for where, h in fills(q["el"]) if where == "fill"]
        if f and f[0] not in leg:
            leg.append(f[0])
    one_line = len({round(q["y"] / 6) for q in sw}) == 1 or len({round(q["x"] / 6) for q in sw}) == 1
    if len(leg) < 3 or not one_line:
        return []                                        # a legend grid is read in rows, not in stack order
    stacks = {}
    for q in gen:
        if re.match(r"gen_(fill|seg)_(seg|stack|s\d+)(_\d+)?$", q["name"]):
            f = [h.upper() for where, h in fills(q["el"]) if where == "fill"]
            if f:
                stacks.setdefault(round(q["x"] / 3), []).append((q["y"], f[0]))
    for v in stacks.values():
        seq = [h for y, h in sorted(v, reverse=True)]   # bottom to top
        if sorted(set(seq)) == sorted(leg) and len(seq) == len(leg):
            if leg != seq and leg != seq[::-1]:
                return [f"LEGEND MATCH: the legend's colours are the stack's colours in another order; two names "
                        f"sit on the wrong colours"]
            return []
    return []


CAPS_WORDS_OK = {'ONE', 'PE', 'VC', 'US', 'UK', 'EU', 'DPI', 'TRI', 'UHNI', 'UHNIS', 'EUR', 'USD', 'INR', 'KPI', 'GDP', 'CAGR', 'EBITDA', 'REIT', 'REITS', 'AIF', 'AIFS', 'ETF', 'ETFS', 'IPO',
           'YOY', 'HNI', 'UHNI', 'HNIS', 'UHNIS', 'FOS', 'ESG', 'UAE', 'SME', 'SMES', 'NBFC', 'RBI', 'SEBI', 'AUM',
           'NAV', 'IRR', 'ROE', 'ROI', 'P&L', 'CEO', 'CFO'}


def caps_faults(texts):
    """CAPS (never-rule 20): a label with more than two words in capitals ("ALL REGIONS SURVEY 2025"); write it in
    sentence case. Short codes (EUR, US, KPI) are fine."""
    out = []
    grp = {}
    for t, b in texts:
        if t["name"].startswith("gen_text"):
            grp.setdefault(re.sub(r"_\d+$", "", t["name"]), []).append(t)
    for key, ms in grp.items():
        if len(ms) > 6 or (len(ms) > 4 and len({round(t["y"] / 4) for t in ms}) <= 2):
            continue                                     # a row of tick or name labels
        style = any(r.get("cap") == "all" for t in ms for r in t["el"].iter(qn("a:rPr")))
        whole = " ".join(text_of(t["el"]) for t in ms)
        t = ms[0]
        words = [w.upper() if style else w for w in re.findall(r"[A-Za-z][A-Za-z'&-]*", whole) if len(w) >= 2]
        caps = [w for w in words if w.isupper() and len(w) >= 3 and w not in CAPS_WORDS_OK]
        if len(caps) > 2:
            out.append(f"CAPS: '{whole[:30]}' has {len(caps)} words in capitals; use sentence case")
    return out[:3]


def legend_repeat_faults(gen):
    """LEGEND REPEATS: two or more swatches of one legend share a fill, so their names cannot be told apart (three
    grey swatches for four segment colours; two bins in one colour)."""
    sw = [q for q in gen if re.match(r"gen_(fill|seg)_(leg|legend|lg|key)(_\d+)?$", q["name"])]
    out = []
    groups = []                                          # one legend: swatches within reach of each other
    for q in sw:
        f = [h.upper() for where, h in fills(q["el"]) if where == "fill"]
        if not f or _ellipse(q):                         # round keys carry a glyph that tells them apart
            continue
        near = [g for g in groups if any(abs(q["x"] - o["x"]) <= 220 and abs(q["y"] - o["y"]) <= 30 for o, _ in g)]
        merged = [(q, f[0])]
        for g in near:
            merged += g
            groups.remove(g)
        groups.append(merged)
    for g in groups:
        hs = [h for _, h in g]
        dup = sorted({h for h in hs if hs.count(h) > 1})
        if len(hs) >= 2 and dup:
            out.append(f"LEGEND REPEATS: {sum(hs.count(h) for h in dup)} legend swatches share #{dup[0]}; "
                       f"each name needs its own colour")
    return out[:2]


def empty_half_faults(gen, texts, band):
    """EMPTY HALF: the left or right half (or top or bottom half) of the chart band holds no mark and no text."""
    x0, y0, x1, y1 = band[0] * 72, band[1] * 72, band[2] * 72, band[3] * 72
    items = [(q["x"], q["y"], q["x"] + q["w"], q["y"] + q["h"]) for q in gen
             if not BACKGROUND.match(q["name"]) and q["w"] * q["h"] < 0.5 * (x1 - x0) * (y1 - y0)]
    items += [tuple(b) for t, b in texts if t["name"].startswith("gen_text")]
    if len(items) < 4:
        return []
    out = []
    xm, ym = (x0 + x1) / 2, (y0 + y1) / 2
    for nm, r in (("left", (x0, y0, xm - 0.1 * (x1 - x0), y1)), ("right", (xm + 0.1 * (x1 - x0), y0, x1, y1))):
        if not any(i[0] < r[2] and i[2] > r[0] and i[1] < r[3] and i[3] > r[1] for i in items):
            out.append(f"EMPTY HALF: the {nm} part of the chart area holds nothing; spread the chart or add its pair")
    return out


def mixed_size_faults(texts):
    """MIXED SIZES: sibling boxes in one row (one key, one top) set in different type sizes (11 pt beside 12 pt)."""
    rows = {}
    for t, b in texts:
        if not t["name"].startswith("gen_text"):
            continue
        k = CS.key_of(t["name"])
        pts = [pt for tx, pt, bold, _ in runs(t["el"]) if tx.strip() and pt]
        if pts and len(text_of(t["el"]).split()) >= 2:
            rows.setdefault((k, round(b[1] / 4)), []).append(max(pts))
    out = []
    for (k, _), ps in rows.items():
        if len(ps) >= 3 and max(ps) - min(ps) >= 0.9:
            out.append(f"MIXED SIZES: '{k}' boxes in one row are set at {min(ps):g} and {max(ps):g} pt; use one size")
    return out[:2]


def dropped_faults(texts):
    """TEXT DROPPED: a wrapped text whose lines need more height than its box gives (its last line is cut or runs
    out under the box)."""
    out = []
    for t, b in texts:
        if not t["name"].startswith("gen_text"):
            continue
        bp = t["el"].find(qn("p:txBody") + "/" + qn("a:bodyPr"))
        if bp is None or bp.get("wrap") == "none" or bp.find(qn("a:spAutoFit")) is not None:
            continue
        if (b[3] - b[1]) > t["h"] * 1.25 + 4:
            out.append(f"TEXT DROPPED: '{text_of(t['el'])[:24]}' needs more height than its box; a line is lost")
    return out[:4]


def callout_faults(gen, marks):
    """CALLOUT FAR FROM TARGET: a leader or callout line that runs across the chart body (over three or more data
    marks) to reach its label."""
    out = []
    for s_ in gen:
        if not re.match(r"gen_line_(leader|lead|callout|ptr|pointer|pin)(_\d+)?$", s_["name"]):
            continue
        segs = segments(s_)
        if not segs:
            continue
        ends = [segs[0][0], segs[-1][1]]
        # the target, and the rings that hold it, contain an end of the leader: only marks it crosses on the way count
        hit = sum(1 for m in marks if any(seg_hits_mark(a, c, m) for a, c in segs)
                  and not any(mark_has(e, m, 0.0) for e in ends))
        if hit >= 3:
            out.append(f"CALLOUT FAR FROM TARGET: {s_['name']} crosses {hit} data marks to reach its label")
    return out[:3]


def line_legend_faults(gen):
    """LEGEND MATCH for lines: a line swatch in the legend has the colour of a series line drawn on the chart."""
    drawn = set()
    sw = []
    for s_ in gen:
        cols = [h.upper() for where, h in fills(s_["el"]) if where == "line"]
        if re.match(r"gen_line_(leg|legend|lg|key)(_\d+)?$", s_["name"]):
            if cols and not CS.is_neutral(cols[0]) and s_["h"] < 4:
                sw.append((s_["name"], cols[0]))
        elif re.match(r"gen_line_(line|ser|series|s\d+|trend|curve|smooth|spline|data)", s_["name"]):
            drawn.update(cols)
    if not drawn:
        return []
    return [f"LEGEND MATCH: line swatch {n} is #{h}, a colour no series line uses" for n, h in sw if h not in drawn]


def empty_panel_faults(gen, texts, band):
    """EMPTY PANEL: a coloured panel of real size that carries nothing (no text, no mark inside it)."""
    out = []
    area = (band[2] - band[0]) * (band[3] - band[1]) * 72 * 72
    for q in gen:
        if not re.match(r"gen_(fill|seg)_(panel|side|navy|kpanel|card)(_\d+)?$", q["name"]) or q["w"] * q["h"] < 0.08 * area:
            continue
        f = [h for where, h in fills(q["el"]) if where == "fill"]
        if not f or CS.lum(f[0]) > 0.9:
            continue
        inside = [t for t, b in texts if q["x"] <= (b[0] + b[2]) / 2 <= q["x"] + q["w"] and q["y"] <= (b[1] + b[3]) / 2 <= q["y"] + q["h"]]
        ink_h = sum(b[3] - b[1] for t, b in texts if t in [i for i in inside])
        if not inside or ink_h < 0.12 * q["h"]:
            out.append(f"EMPTY PANEL: {q['name']} is a coloured panel with almost nothing in it; fill it or drop it")
    return out


def title_size_faults(slide, texts):
    """TITLE SIZE: the action title is at least 1.5 times the largest chart label or heading (values, big
    call-out figures and statement panels are left out)."""
    title = None
    for sh in slide.shapes:
        if sh.is_placeholder and sh.placeholder_format.type in (1, 3) and sh.has_text_frame:
            title = sh
    if title is None:
        return []
    ts = [r.font.size.pt for p in title.text_frame.paragraphs for r in p.runs if r.font.size]
    if not ts:
        return []
    big = 0.0
    for s, b in texts:
        k = CS.key_of(s["name"])
        cx, cy = (b[0] + b[2]) / 2, (b[1] + b[3]) / 2
        if any(p_["x"] <= cx <= p_["x"] + p_["w"] and p_["y"] <= cy <= p_["y"] + p_["h"] for p_ in _PANELS.get(id(slide), [])):
            continue                                       # a figure in a side panel, drawn at title size as on the page
        if not s["name"].startswith("gen_text") or k in ("paneltext", "ptext", "sum", "cbig", "kpi", "sbig", "win",
                                                          "badge", "uplift", "phead", "pbul", "bub", "corner"):
            continue
        t = text_of(s["el"])
        caps_disp = (t.isupper() or len(t.split()) <= 4) and all(pt and pt >= 16 for tx_, pt, _, _ in runs(s["el"])
                                                                  if tx_.strip())   # a short display caption
        if CS.is_value(k, t) or CS.is_number(t.strip()) or caps_disp:
            continue                                       # a display number is not chart text
        big = max([big] + [pt for _, pt, _, _ in runs(s["el"]) if pt and pt < 20])   # 20 pt and up: display figures
    if big and min(ts) < 1.5 * big - 0.05:
        return [f"TITLE SIZE: the title is {min(ts):g} pt, under 1.5 times the largest chart text ({big:g} pt)"]
    return []


def tag_faults(texts, marks):
    """VALUE TAGS NOT ALIGNED: value labels inside a column of sideways bars must share one x (the bar start, or
    one centre), not wander with each bar's length."""
    out = []
    rows = {}
    for m in marks:
        if m["w"] > m["h"] * 1.5:
            rows.setdefault(round(m["x"] / 3), []).append(m)
    for _, g in rows.items():
        if len({round(m["y"]) for m in g}) < 3:
            continue
        lefts, cens = [], []
        for s, b in texts:
            if not CS.is_value(CS.key_of(s["name"]), text_of(s["el"])):
                continue
            cy = (b[1] + b[3]) / 2
            for m in g:
                if m["y"] <= cy <= m["y"] + m["h"] and m["x"] - 1 <= b[0] and b[2] <= m["x"] + m["w"] + 1:
                    lefts.append(b[0])
                    cens.append((b[0] + b[2]) / 2)
                    break
        if len(lefts) >= 3 and max(lefts) - min(lefts) > 3 and max(cens) - min(cens) > 3:
            out.append(f"VALUE TAGS NOT ALIGNED: {len(lefts)} value tags inside one column of bars start at "
                       f"{min(lefts):.0f} to {max(lefts):.0f} pt; put them at one x (the bar start)")
    return out


def orphan_faults(texts):
    """ORPHAN WRAP: a label wrapped over lines (one text box per line, as the forms draw them) whose last line is a
    single short word under a much longer line."""
    out = []
    lines = []
    for s, b in texts:
        if not s["name"].startswith("gen_text") or abs(s["rot"]) > 1:
            continue
        t = text_of(s["el"])
        szs = [pt for _, pt, _, _ in runs(s["el"]) if pt]
        lines.append((CS.key_of(s["name"]), b, t, max(szs) if szs else 10))

    def same_col(a, b):
        return abs((a[0] + a[2]) / 2 - (b[0] + b[2]) / 2) < 3 or abs(a[0] - b[0]) < 3 or abs(a[2] - b[2]) < 3
    for k, b, t, z in lines:
        if " " in t.strip() or CS.is_number(t) or len(t) > 18:
            continue
        for k2, b2, t2, z2 in lines:
            if k2 != k or abs(z2 - z) > 0.2 or b2 is b:
                continue
            pitch = b[1] - b2[1]
            if 0.9 * z < pitch < 1.6 * z and same_col(b, b2) and len(t2.split()) >= 2 \
                    and (b2[2] - b2[0]) > 2.2 * (b[2] - b[0]) and (len(t2.split()) >= 3 or len(t.strip()) < 4):
                below = [x for x in lines if x[0] == k and 0.9 * z < x[1][1] - b[1] < 1.6 * z and same_col(x[1], b)]
                if not below:
                    out.append(f"ORPHAN WRAP: '{t2[-20:]} / {t}' ends on one word; rewrap the label")
                break
            if len(t.strip()) <= 3 and 0.9 * z < -pitch < 1.6 * z and same_col(b, b2) and len(t2.split()) >= 2 \
                    and (b2[2] - b2[0]) > 2.2 * (b[2] - b[0]):
                above = [x for x in lines if x[0] == k and 0.9 * z < b[1] - x[1][1] < 1.6 * z and same_col(x[1], b)]
                if not above:
                    out.append(f"ORPHAN WRAP: '{t} / {t2[:20]}' starts on one word; rewrap the label")
                break
    return out


def _seg_rect_gap(a, b, r):
    """the gap (pt) between the segment a-b and the rectangle r (0 if they meet)."""
    if seg_hits_rect(a, b, r):
        return 0.0
    best = 1e9
    for k in range(41):
        t = k / 40
        x, y = a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t
        dx = max(r[0] - x, 0, x - r[2])
        dy = max(r[1] - y, 0, y - r[3])
        best = min(best, (dx * dx + dy * dy) ** 0.5)
    return best


def touch_faults(gen, texts):
    """LABEL TOUCHES LINE: a bracket, arrow or pointer passes closer than 4 pt to a label it does not cross."""
    out = []
    for s in gen:
        nm = s["name"]
        if not (ANNOT_LINE.match(nm) or re.match(r"gen_line_(brk|notearrow|elbow)", nm)) or PLATE.match(nm):
            continue
        segs = segments(s)
        for t, b in texts:
            if not t["name"].startswith("gen_text"):
                continue
            g = min((_seg_rect_gap(a, c, b) for a, c in segs), default=1e9)
            if g < 3.0 - 1e-6:
                out.append(f"LABEL TOUCHES LINE: '{text_of(t['el'])[:24]}' is {g:.1f} pt from {nm} (keep 4 pt)")
                break
    return out


# ------------------------------------------------------------------------------------------------ one slide
CHECK_SECONDS = 90                                       # one slide never holds a build up longer than this


def check_slide(slide, sw, sh, band=BAND, brand=None, chart=True):
    import time as _time
    _MEMO.clear()
    _POLY.clear()
    _SLANT.clear()
    t_end = _time.time() + CHECK_SECONDS
    faults = []
    shapes = flatten(slide.shapes._spTree)
    gen = [s for s in shapes if s["name"].startswith("gen_")]
    texts = []
    for s in shapes:
        b = ink(s)
        if b:
            texts.append((s, b))
    # SMALL TEXT, VALUE NOT BOLD
    for s, b in texts:
        key = CS.key_of(s["name"])
        for t, pt, bold, _ in runs(s["el"]):
            if not t.strip():
                continue
            if pt is not None and pt < FLOOR - 0.05:
                faults.append(f"SMALL TEXT: '{t.strip()[:30]}' at {pt:g} pt (floor {FLOOR:g})")
                break
        if s["name"].startswith("gen_text") and CS.is_value(key, text_of(s["el"])):
            if not all(bold for t, _, bold, _ in runs(s["el"]) if t.strip()):
                faults.append(f"VALUE NOT BOLD: '{text_of(s['el'])[:24]}' ({s['name']})")
        if b[0] < -1 or b[1] < -1 or b[2] > sw + 1 or b[3] > sh + 1:
            faults.append(f"OFF PAGE: '{text_of(s['el'])[:30]}' runs off the slide")
    # TEXT OVERLAP
    for i in range(len(texts)):
        for j in range(i + 1, len(texts)):
            (a, ba), (c, bc) = texts[i], texts[j]
            ox, oy = overlap(ba, bc)
            if ox > 1.5 and oy > 1.5:
                if (tuple(ba) in _SLANT or tuple(bc) in _SLANT) and not really_touch(ba, bc):
                    continue
                faults.append(f"TEXT OVERLAP: '{text_of(a['el'])[:24]}' and '{text_of(c['el'])[:24]}'")
    if chart:
        _PANELS[id(slide)] = [q for q in shapes if re.match(r"gen_(fill|seg)_(panel|side|kpanel|navy)(_\d+)?$", q["name"])
                              and q["w"] * q["h"] > 20000]
        faults += title_size_faults(slide, texts)
        faults += title_number_faults(slide, texts)
        faults += title_word_faults(slide, texts)
    if not chart or not gen:
        return faults
    form = ""
    for s in gen:
        cn = s["el"].find(".//" + qn("p:cNvPr"))
        if cn is not None and (cn.get("descr") or "").startswith("form:"):
            form = cn.get("descr")[5:]
            break
    if not form:
        faults.append("NO FORM TAG: the chart's shapes do not say which form drew them, so its own bar caps cannot be "
                      "checked; draw it with extra_make.py (deck.py \"spec\")")
    has_values = any(s["name"].startswith("gen_text") and any(ch.isdigit() for ch in text_of(s["el"])) for s in gen)
    if any(sh.is_placeholder and sh.placeholder_format.type in (4, 2) and sh.has_text_frame and sh.text_frame.text.strip()
           and sh.top > 0 for sh in slide.shapes if sh.is_placeholder and sh.placeholder_format.type != 1):
        has_values = False                                  # the page's subtitle line names the measure
    if has_values and not any(CS.key_of(s["name"]) in HEADING_KEYS and text_of(s["el"]) for s in gen):
        faults.append("NO HEADING: the chart has no heading or unit line saying what its numbers measure")
    FORM_NOW[0] = form
    marks = [s for s in gen if MARK.match(s["name"]) and s["w"] > 0.5 and s["h"] > 0.5 and is_filled(s["el"])]
    x0b, y0b, x1b, y1b = (v * 72 for v in band)
    solid = marks + [s for s in gen if s not in marks and not s["name"].startswith(("gen_text", "gen_line")) and is_filled(s["el"])
                     and s["w"] > 3 and s["h"] > 3 and not PLATE.match(s["name"]) and not LEADER.match(s["name"])
                     and not re.search(r"_(leg|legend|lg|key|icon|glyph|dot|ldot|head|arrow|tri|funnel|hatch|country|cty|prov|"
                                       r"region|state|land|chev|badge|ground|strip|brush)(_\d+)?$", s["name"])
                     and s["w"] * s["h"] < 0.20 * (x1b - x0b) * (y1b - y0b)]
    mrect = [(m, [m["x"], m["y"], m["x"] + m["w"], m["y"] + m["h"]]) for m in solid]
    drect = [(m, [m["x"], m["y"], m["x"] + m["w"], m["y"] + m["h"]]) for m in marks
             if not re.search(r"_(tile|block|cell)(_\d+)?$", m["name"])]
    # LOW CONTRAST: text against every fill under it (all shapes drawn below it, any key, any fill kind); a label
    # across two fills must read on both (LABEL ON MIXED FILL); text on the bare page reads on white
    below = []
    for s in shapes:
        if s["name"].startswith("gen_text") or (s["el"].find(qn("p:txBody")) is not None and not
                                                 s["name"].startswith("gen_")):
            below.append(("text", s))
            continue
        sp = s["el"].find(qn("p:spPr"))
        v = sp.find(qn("a:solidFill") + "/" + qn("a:srgbClr")) if sp is not None else None
        if v is None and sp is not None:
            v = sp.find(qn("a:gradFill") + "//" + qn("a:srgbClr"))
        if v is not None and s["w"] > 2 and s["h"] > 2:
            below.append(("fill", (s, v.get("val"))))
    seen_fill = []
    for kind_, item in below:
        if kind_ == "fill":
            seen_fill.append(item)
            continue
        s = item
        if not s["name"].startswith("gen_text"):
            continue
        b = ink(s)
        if not b:
            continue
        rr = runs(s["el"])
        big = any(pt and (pt >= 18 or (pt >= 14 and bold)) for t_, pt, bold, _ in rr if t_.strip())
        small = all(pt and pt < 12 for t_, pt, bold, _ in rr if t_.strip())
        need = 3.0 if big else 4.5
        bgs = []
        for i in range(5):
            for j in range(3):
                q = (b[0] + (b[2] - b[0]) * (0.1 + 0.2 * i), b[1] + (b[3] - b[1]) * (0.25 + 0.25 * j))
                top = None
                for f_, h_ in seen_fill:
                    if f_["x"] <= q[0] <= f_["x"] + f_["w"] and f_["y"] <= q[1] <= f_["y"] + f_["h"]:
                        g_ = f_["el"].find(".//" + qn("a:prstGeom"))
                        if (g_ is None and _poly(f_)) or (g_ is not None and g_.get("prst") == "ellipse"):
                            if not mark_has(q, f_, 0.0) and not mark_has(((b[0] + b[2]) / 2, (b[1] + b[3]) / 2), f_, 0.0):
                                continue
                        top = h_
                bgs.append(top or "FFFFFF")
        cols = [h for where, h in fills(s["el"]) if where == "text"]
        if not cols:
            continue
        h = cols[0]
        uniq = sorted(set(bgs), key=lambda c: CS.contrast(h, c))
        worst = uniq[0]
        on_page = all(c == "FFFFFF" for c in uniq)
        if on_page:
            caps = text_of(s["el"]).isupper()               # a caps tag (BASED ON TOOLS) reads at 3 to 1
            grey_small = CS.is_neutral(h) and small and CS.contrast(h, "FFFFFF") < (3.0 if caps else 4.5) - 1e-6
            if (not CS.is_neutral(h) and CS.contrast(h, "FFFFFF") < need - 1e-6) or grey_small:
                faults.append(f"LOW CONTRAST: '{text_of(s['el'])[:24]}' (#{h}) on the white page: "
                              f"{CS.contrast(h, 'FFFFFF'):.1f} to 1")
            continue
        if CS.contrast(h, worst) < need - 1e-6:
            tag = "LEAD TEXT INVISIBLE" if CS.contrast(h, worst) < 1.5 else (
                "LABEL ON MIXED FILL" if len(uniq) > 1 else "LOW CONTRAST")
            faults.append(f"{tag}: '{text_of(s['el'])[:24]}' (#{h}) on #{worst}: {CS.contrast(h, worst):.1f} to 1, "
                          f"needs {need:g} to 1")
    # TEXT ON EDGE: a string half on a data mark or a box. A pale background ground (a light disk or field behind a
    # call-out) may run under part of a text, as on the liked pages; a dark or coloured box may not.
    def _pale_ground(m):
        f = [h for where, h in fills(m["el"]) if where == "fill"]
        return BACKGROUND.match(m["name"]) and f and CS.lum(f[0]) > 0.6
    for s, b in texts:
        if _time.time() > t_end:
            faults.append(f"CHECK STOPPED: the slide is too complex to check in {CHECK_SECONDS} s; simplify it")
            break
        if not s["name"].startswith("gen_text"):
            continue
        for m, r in mrect:
            if _pale_ground(m):
                continue
            ox, oy = overlap(b, r)
            if ox < 1.5 or oy < 1.5:
                continue
            g_ = m["el"].find(".//" + qn("a:prstGeom"))
            if g_ is not None and g_.get("prst") in ("pie", "blockArc", "chord", "arc", "donut"):
                continue                                  # a slice: its label sits inside it, the box is not its shape
            if (g_ is not None and g_.get("prst") == "ellipse") or (g_ is None and _poly(m)):
                # a round or freeform mark: count how much of the label really sits on it
                pts = [(b[0] + (b[2] - b[0]) * i / 4, b[1] + (b[3] - b[1]) * j / 2) for i in range(5) for j in range(3)]
                share = sum(mark_has(q, m, 0.5) for q in pts) / len(pts)
                if 0.2 <= share <= 0.8 and not _on_badge(b, m, shapes):
                    faults.append(f"TEXT ON EDGE: '{text_of(s['el'])[:24]}' half covers {m['name']}")
                    break
                continue
            inside = b[0] >= r[0] - 1 and b[2] <= r[2] + 1 and b[1] >= r[1] - 1 and b[3] <= r[3] + 1
            if not inside and ox * oy > 0.15 * (b[2] - b[0]) * (b[3] - b[1]) and not _on_badge(b, m, shapes):
                faults.append(f"TEXT ON EDGE: '{text_of(s['el'])[:24]}' half covers {m['name']}")
                break
    # LINE ON MARK (annotations only), LINE ON TEXT (every line: an axis through a label is as broken as an arrow)
    for s in gen:
        if _time.time() > t_end:
            if not any(f.startswith("CHECK STOPPED") for f in faults):
                faults.append(f"CHECK STOPPED: the slide is too complex to check in {CHECK_SECONDS} s; simplify it")
            break
        nm = s["name"]
        if not nm.startswith("gen_line_") or re.match(r"gen_line_(sep|hatch|glyph|icon|seg|map|coast|dot|land|border|"
                                                     r"shade|pattern)", nm):
            if ANNOT_FILL.match(nm):
                pass
            else:
                continue
        if nm.startswith("gen_line_"):
            segs = segments(s)
            if not segs:
                continue
            structural = re.match(r"gen_line_(axis|base|grid|tick|rule|prule|div|frame|box|zero|ref|ref\d|leg|track|"
                                  r"outline|edge|cap|whisker|range|line|trend|series|s\d+|ser|area|band|bar|step|stem|"
                                  r"ln|l\d*|leader|lead|row|col|cell|ring|wire|route|link\d*)", nm) and not ANNOT_LINE.match(nm)
            if not structural:
                for m, r in drect:          # data marks only: a box, tile or panel is a container
                    if any(seg_hits_mark(a, b, m) for a, b in segs):
                        faults.append(f"LINE ON MARK: {nm} crosses {m['name']}")
                        break
            for t, b in texts:
                if t is s:
                    continue
                if PLATE.match(nm) and b[0] >= s["x"] - 2 and b[2] <= s["x"] + s["w"] + 2 and b[1] >= s["y"] - 2                         and b[3] <= s["y"] + s["h"] + 2 and not any(seg_hits_rect(a, c, shrink(b, 1.2)) for a, c in segs):
                    continue
                bb = shrink(b, 1.2)
                if any(seg_hits_rect(a, c, bb) for a, c in segs):
                    faults.append(f"LINE ON TEXT: {nm} runs through '{text_of(t['el'])[:24]}'")
                    break
        elif ANNOT_FILL.match(nm):
            r0 = shrink([s["x"], s["y"], s["x"] + s["w"], s["y"] + s["h"]], 1.5)
            r1 = [s["x"] - 2, s["y"] - 2, s["x"] + s["w"] + 2, s["y"] + s["h"] + 2]
            for m, r in drect:          # data marks only: a box, tile or panel is a container
                if m is s or PLATE.match(nm):
                    continue
                ox, oy = overlap(r0, shrink(r, 1.5))
                if ox > 1 and oy > 1:
                    faults.append(f"LINE ON MARK: {nm} sits on {m['name']}")
                    break
            for t, b in texts:
                ox, oy = overlap(r0, b)
                if ox > 1.5 and oy > 1.5 and not (b[0] >= r1[0] and b[2] <= r1[2] and b[1] >= r1[1] and b[3] <= r1[3]):
                    faults.append(f"LINE ON TEXT: {nm} covers '{text_of(t['el'])[:24]}'")
                    break
    # OFF PALETTE
    if brand:
        bad = {}
        for s in gen:
            for where, h in fills(s["el"]):
                if h and not CS.palette_ok(h, brand):
                    bad.setdefault(h.upper(), []).append(s["name"])
        for h, names in bad.items():
            faults.append(f"OFF PALETTE: #{h} on {len(names)} shape(s) ({names[0]}); use a shade of the brand")
    # SMALL CHART
    x0, y0, x1, y1 = (v * 72 for v in band)
    bleed = [s for s in gen if s["h"] > sh * 0.8 or BACKGROUND.match(s["name"]) and s["w"] * s["h"] > 0.25 * (x1 - x0) * (y1 - y0)]
    panel = [s for s in bleed if s["x"] > (x0 + x1) / 2 and s["x"] + s["w"] >= sw - 2      # a side panel, not the
             and not any(s["x"] <= m["x"] and m["x"] + m["w"] <= s["x"] + s["w"] + 1 for m in marks)]  # field under bars
    if panel:
        x1 = min(x1, min(s["x"] for s in panel) - 6)
    left = [s for s in bleed if s["x"] <= x0 + 2 and s["h"] >= (y1 - y0) * 0.8 and s["w"] < (x1 - x0) * 0.6
            and re.search(r"panel", s["name"])]
    if left:                                            # a statement panel at the left: the chart's box starts after it
        x0 = max(x0, max(s["x"] + s["w"] for s in left))
    body = [s for s in gen if s not in bleed and s["x"] < x1 and s["w"] * s["h"] > 0]
    area = max((x1 - x0) * (y1 - y0), 1)
    if body:
        bx0 = max(x0, min(s["x"] for s in body))
        by0 = max(y0, min(s["y"] for s in body))
        bx1 = min(x1, max(s["x"] + s["w"] for s in body))
        by1 = min(y1, max(s["y"] + s["h"] for s in body))
        use = max(0, bx1 - bx0) * max(0, by1 - by0) / area
        if use < 0.70:
            faults.append(f"SMALL CHART: the chart uses {use:.0%} of its box (at least 70%)")
    dm = [s for s in marks if s not in bleed and s["x"] < x1] + \
        [s for s in gen if re.match(r"gen_fill_(country|cty|prov|region|state|land)(_\d+)?$", s["name"]) and s["x"] < x1]
    if dm:
        mx0, my0 = min(s["x"] for s in dm), min(s["y"] for s in dm)
        mx1, my1 = max(s["x"] + s["w"] for s in dm), max(s["y"] + s["h"] for s in dm)
        duse = (mx1 - mx0) * (my1 - my0) / area
        if duse < CS.check_caps(form).get("data_min", 0.18) - 1e-6:
            faults.append(f"SMALL CHART: the data marks use {duse:.0%} of the box (at least 18%); the chart is lost in its page")
    faults += bar_faults([m for m in marks if m["x"] < x1], sw, form)
    faults += tag_faults(texts, marks)
    faults += overlap_mark_faults(gen)
    faults += baseline_faults(marks)
    faults += rhythm_faults(marks)
    faults += detached_faults(texts, marks, gen)
    faults += mark_scale_faults(gen, texts)
    faults += legend_faults(gen)
    faults += panel_edge_faults(gen, band)
    faults += mark_off_page_faults(gen, sw, sh)
    faults += hidden_text_faults(shapes, texts)
    faults += tick_faults(texts)
    faults += series_close_faults(gen, marks)
    faults += line_contrast_faults(gen)
    faults += empty_panel_faults(gen, texts, band)
    faults += scale_kind_faults(gen, texts)
    faults += claim_faults(slide, texts)
    faults += invisible_faults(gen, texts, marks)
    faults += tick_row_faults(texts)
    faults += line_legend_faults(gen)
    faults += dropped_faults(texts)
    faults += callout_faults(gen, marks)
    faults += legend_repeat_faults(gen)
    faults += legend_order_faults(gen)
    faults += caps_faults(texts)
    faults += empty_half_faults(gen, texts, band)
    faults += mixed_size_faults(texts)
    faults += value_scale_faults(texts, marks)
    faults += past_axis_faults(gen, marks)
    faults += orphan_faults(texts)
    faults += touch_faults(gen, texts)
    seen, out = set(), []
    for f in faults:                                    # one line per fault
        if f not in seen:
            seen.add(f)
            out.append(f)
    return out


def brand_colours(name):
    """main, accent and dark of a brand folder (brand.json), as chart_style expects them."""
    for root in (os.path.join(HERE, "vendor", "presentations", "brands"),):
        p = os.path.join(root, name, "brand.json")
        if os.path.isfile(p):
            b = json.load(open(p, encoding="utf-8"))
            pr = b.get("primary", {})
            return dict(main=pr.get("base", "1F4E79").upper(), accent=b.get("accent", {}).get("base", pr.get("base")).upper(),
                        dark=pr.get("900", pr.get("base")).upper())
    return None


def report(path, slides=None, box_in=None, brand=None, chart_only=True, quiet=False, palette=True):
    """check a deck; print the faults per slide and DECK CLEAN or DECK NOT CLEAN. Returns {slide number: faults}."""
    prs = Presentation(path)
    sw, sh = prs.slide_width / EMU_PT, prs.slide_height / EMU_PT
    band = tuple(box_in) if box_in else BAND
    out = {}
    for i, s in enumerate(prs.slides, 1):
        if slides and i not in slides:
            continue
        if chart_only and not any((x.name or "").startswith("gen_") for x in s.shapes):
            continue
        f = check_slide(s, sw, sh, band, brand)
        out[i] = f
        if not quiet:
            print(f"slide {i}: {'CLEAN' if not f else str(len(f)) + ' fault(s)'}")
            for x in f:
                print("   ", x)
    bad = {k: v for k, v in out.items() if v}
    if not quiet:
        if not palette:
            print("PALETTE NOT CHECKED: give --brand <folder> or --colors MAIN,ACCENT so the brand colours are checked")
        print("DECK CLEAN" if not bad and palette else ("DECK NOT CLEAN: palette not checked" if not bad else
              f"DECK NOT CLEAN: {len(bad)} slide(s), {sum(len(v) for v in bad.values())} fault(s)"))
    return bad


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("pptx")
    ap.add_argument("--slides")
    ap.add_argument("--brand")
    ap.add_argument("--colors")
    ap.add_argument("--band")
    ap.add_argument("--all", action="store_true", help="check every slide, not only chart slides")
    a = ap.parse_args()
    br = brand_colours(a.brand) if a.brand else None
    if a.colors:
        c = a.colors.split(",")
        br = dict(main=c[0].upper(), accent=(c[1] if len(c) > 1 else c[0]).upper(), dark=(c[2] if len(c) > 2 else c[0]).upper())
    bad = report(a.pptx, [int(x) for x in a.slides.split(",")] if a.slides else None,
                 [float(v) for v in a.band.split(",")] if a.band else None, br, chart_only=not a.all,
                 palette=br is not None)
    if br is None:
        sys.exit(2)
    sys.exit(1 if bad else 0)



# ------------------------------------------------------------------------------------------------ the deck's house rules
CAPS_OK = {"PE", "VC", "AIF", "AIFS", "UHNI", "UHNIS", "US", "UK", "EU", "GDP", "CAGR", "DPI", "IRR", "TRI", "REIT",
           "REITS", "INVIT", "INVITS", "SEBI", "EBITDA", "FY", "H1", "H2", "Q1", "Q2", "Q3", "Q4", "CEO", "CFO"}


def house_faults(prs, kinds):
    """Rules a script can see on the whole deck (the 'Never do these' list). kinds: one per slide ('cover',
    'agenda', 'divider', 'form', 'chart', 'closing', 'disclaimer'). Returns {slide number: [faults]}."""
    out = {}
    sw, sh_ = prs.slide_width, prs.slide_height
    titles = []
    for n, (s, kind) in enumerate(zip(prs.slides, kinds), 1):
        f = []
        frame = kind in ("cover", "divider", "closing")
        pics = [x for x in s.shapes if x.shape_type == 13]
        for x in s.shapes:
            nm = x.name or ""
            if frame and nm in ("Photo shade", "Arrow", "Panel", "Stripe"):
                f.append(f"FRAME BANNED: '{nm}' on a photo page (no wash, arrow, panel or stripe on a cover or opener)")
            if frame and pics and x.shape_type == 1 and x.width * x.height > 0.03 * sw * sh_ and \
                    any(p.left <= x.left and p.top <= x.top for p in pics):
                try:
                    solid = x.fill.type == 1
                except Exception:
                    solid = False
                if solid:
                    f.append(f"FRAME BANNED: a filled box '{nm}' on the photo (no box behind words on a photo)")
        for p_ in pics:
            if p_.width * p_.height > 0.4 * sw * sh_:
                try:
                    from PIL import Image
                    import io as _io
                    w_, h_ = Image.open(_io.BytesIO(p_.image.blob)).size
                    if max(w_, h_) < 3840:
                        f.append(f"PHOTO UNDER 4K: a page photo is {w_} x {h_} px (3840 px or more on its long edge)")
                except Exception:
                    pass
        texts = [x for x in s.shapes if x.has_text_frame and x.text_frame.text.strip()]
        for x in texts:
            t = x.text_frame.text
            for r in x._element.iter(qn("a:rPr")):
                if r.get("spc") and r.get("spc") != "0":
                    f.append(f"LETTER SPACING: '{t[:24]}'")
                    break
            if re.search(r"[\u2014~;]", t):
                f.append(f"BANNED PUNCTUATION: '{t[:40]}' (no em dash, tilde or semicolon on a slide)")
            if re.search(r"(Rs\.?|US\$|\$|€|£|₹) \d", t):
                f.append(f"RS SPLIT: '{t[:30]}' (keep the currency with its number: a non-breaking space)")
            run = 0
            for w in re.findall(r"[A-Za-z][A-Za-z'.&/-]*", t):
                if w.isupper() and len(w) >= 2 and w.strip(".").upper() not in CAPS_OK:
                    run += 1
                    if run > 2:
                        f.append(f"CAPS: '{t[:30]}' (no more than two words in capitals)")
                        break
                else:
                    run = 0
        if kind in ("form", "chart"):
            title = next((x for x in s.shapes if x.is_placeholder and x.placeholder_format.type == 1), None)
            if title is not None:
                titles.append((n, title.left, title.top, title.height))
                for x in texts:
                    if x is title or x.is_placeholder:
                        continue
                    if x.top + x.height <= title.top + Pt_(2) and x.top < title.top:
                        f.append(f"HEADER LABEL: '{x.text_frame.text[:24]}' above the title (no small labels above titles)")
                        break
                rules = [x for x in s.shapes if (x.name or "") == "Title rule" or (
                    x.height < Pt_(2.5) and x.width > title.width * 0.5 and 0 <= x.top - (title.top + title.height) < Pt_(14))]
                if not rules:
                    f.append("NO TITLE RULE: every content title needs one thin rule under it")
            if kind == "form":
                for x in texts:
                    if (x.name or "") in ("Page number", "Report name", "Section name", "Section number", "Firm name", "Source line"):
                        continue
                    if x.is_placeholder or (x.name or "").startswith("gen_") or x.text_frame.text.strip().lower().startswith("source"):
                        continue
                    szs = [r.font.size.pt for p in x.text_frame.paragraphs for r in p.runs if r.font.size]
                    if szs and min(szs) < 11.95:
                        f.append(f"SMALL BODY TEXT: '{x.text_frame.text[:24]}' at {min(szs):g} pt (body text 12 pt or more)")
                        break
            num = next((x for x in s.shapes if x.is_placeholder and x.placeholder_format.type == 13), None)
            if num is not None:
                for x in s.shapes:
                    if x is num or x.is_placeholder:
                        continue
                    if x.left < num.left + num.width and x.left + x.width > num.left and \
                            x.top < num.top + num.height and x.top + x.height > num.top and x.width * x.height > 0:
                        if not (x.has_text_frame and x.text_frame.text.strip().lower().startswith("source")):
                            f.append(f"PAGE NUMBER COVERED: '{x.name}' lies over the page number")
                            break
        if f:
            out[n] = list(dict.fromkeys(f))
    if titles:                                           # one title height and one left edge on every content slide
        tops = sorted({round(t[2] / 12700) for t in titles})
        lefts = sorted({round(t[1] / 12700) for t in titles})
        if len(tops) > 1 or len(lefts) > 1:
            base = titles[0]
            for n, l_, t_, h_ in titles:
                if abs(t_ - base[2]) > 12700 or abs(l_ - base[1]) > 12700:
                    out.setdefault(n, []).append("TITLE POSITION: the title sits at another height or left edge than "
                                                 "on the other content slides")
    return out


def Pt_(v):
    return int(v * 12700)
