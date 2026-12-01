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
           os.path.join(os.path.dirname(HERE), "..", "presentation-charts", "scripts", "gen")):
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
            out.append(dict(el=el, name=name, x=x, y=y, w=w, h=h, rot=float(xf.get("rot", "0")) / 60000,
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


def ink(s):
    """the box the letters of a text shape cover, in slide points (None if it has no text)."""
    el = s["el"]
    body = el.find(qn("p:txBody"))
    if body is None or not text_of(el):
        return None
    bp = body.find(qn("a:bodyPr"))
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
    if abs(s["rot"]) > 1:                            # turned text: the box turns about the shape's centre
        cx, cy = s["x"] + s["w"] / 2, s["y"] + s["h"] / 2
        a = math.radians(s["rot"])
        pts = [(box[i], box[j]) for i in (0, 2) for j in (1, 3)]
        pts = [(cx + (px - cx) * math.cos(a) - (py - cy) * math.sin(a), cy + (px - cx) * math.sin(a) + (py - cy) * math.cos(a)) for px, py in pts]
        box = [min(p[0] for p in pts), min(p[1] for p in pts), max(p[0] for p in pts), max(p[1] for p in pts)]
    return box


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


def shrink(r, d):
    return [r[0] + d, r[1] + d, r[2] - d, r[3] - d]


def overlap(a, b):
    return max(0.0, min(a[2], b[2]) - max(a[0], b[0])), max(0.0, min(a[3], b[3]) - max(a[1], b[1]))


def fills(el):
    """every explicit colour of a shape: (where, hex)."""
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
    sp = el.find(qn("p:spPr"))
    return sp is not None and (sp.find(qn("a:solidFill")) is not None or sp.find(qn("a:gradFill")) is not None)


# ------------------------------------------------------------------------------------------------ bars
def bar_faults(marks, slide_w, form=""):
    """FAT BAR / THIN BAR: a set of upright bars (one width, side by side) or sideways bars (one height, one left
    edge), measured against chart_style.CHECK. Bars that touch (a mekko, a cost curve) are not bars of a slot."""
    out = []
    rects = [m for m in marks if m["el"].find(".//" + qn("a:prstGeom")) is not None
             and m["el"].find(".//" + qn("a:prstGeom")).get("prst") == "rect" and m["w"] > 1 and m["h"] > 1
             and not re.search(r"circle|bub|wedge|slice|pie|area|curve|tile|cost", m["name"])]
    if not rects:
        return out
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
    seen_up = False
    for _, g in groups.items():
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
    for m in upright:                                   # one lone column wider than the cap
        if (m[1] - m[0]) / 72 > hi[1] * 1.15 and m[2] > 72 and not seen_up:
            out.append(f"FAT BAR: a column {(m[1] - m[0]) / 72:.2f} in wide (cap {hi[1]} in)")
            break
    # sideways: bars of one height that start at one left edge
    rows = {}
    for r in rects:
        if r["w"] > r["h"] * 1.5:
            rows.setdefault((round(r["x"] / 3), round(r["h"])), []).append(r)
    rlo, rhi = CK["row_share"], CK["row_in"]
    for (_, hh), g in rows.items():
        ys = sorted({round(q["y"]) for q in g})
        if len(ys) < 3:
            continue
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


HEADING_KEYS = {'head', 'heading', 'unit', 'axt', 'ytitle', 'axlab', 'yt', 'bhead', 'hdr', 'leg', 'legend', 'lg',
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
        if len(w) > len(suf) + 3 and w.endswith(suf):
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
    for k, g in groups.items():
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
    xs = {}
    for r in rects:
        xs.setdefault(round(r["x"]), []).append(r)
    single = [g[0] for g in xs.values() if len(g) == 1]
    bases = {}
    for r in single:
        bases.setdefault(round(r["y"] + r["h"]), []).append(r)
    sets = [(g, "col") for g in bases.values() if len(g) >= 3]
    lefts = {}
    for r in rects:
        if r["w"] > r["h"]:
            lefts.setdefault(round(r["x"]), []).append(r)
    for g in lefts.values():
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
                    and (b2[2] - b2[0]) > 2.2 * (b[2] - b[0]):
                below = [x for x in lines if x[0] == k and 0.9 * z < x[1][1] - b[1] < 1.6 * z and same_col(x[1], b)]
                if not below:
                    out.append(f"ORPHAN WRAP: '{t2[-20:]} / {t}' ends on one word; rewrap the label")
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
            if g < 4.0 - 1e-6:
                out.append(f"LABEL TOUCHES LINE: '{text_of(t['el'])[:24]}' is {g:.1f} pt from {nm} (keep 4 pt)")
                break
    return out


# ------------------------------------------------------------------------------------------------ one slide
def check_slide(slide, sw, sh, band=BAND, brand=None, chart=True):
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
                faults.append(f"TEXT OVERLAP: '{text_of(a['el'])[:24]}' and '{text_of(c['el'])[:24]}'")
    if chart:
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
    if not any(CS.key_of(s["name"]) in HEADING_KEYS and text_of(s["el"]) for s in gen):
        faults.append("NO HEADING: the chart has no heading or unit line saying what its numbers measure")
    marks = [s for s in gen if MARK.match(s["name"]) and s["w"] > 0.5 and s["h"] > 0.5 and is_filled(s["el"])]
    mrect = [(m, [m["x"], m["y"], m["x"] + m["w"], m["y"] + m["h"]]) for m in marks]
    # LOW CONTRAST: text on a filled chart shape
    filled = []
    for s in gen:
        if s["name"].startswith("gen_text"):
            b = ink(s)
            if not b:
                continue
            cx, cy = (b[0] + b[2]) / 2, (b[1] + b[3]) / 2
            under = [f for f in filled if f[0] <= cx <= f[2] and f[1] <= cy <= f[3]]
            if under:
                rr = runs(s["el"])
                big = any(pt and (pt >= 18 or (pt >= 14 and bold)) for _, pt, bold, _ in rr if _.strip())
                need = 3.0 if big else 4.5
                for where, h in fills(s["el"]):
                    if where == "text" and CS.contrast(h, under[-1][4]) < need - 1e-6:
                        faults.append(f"LOW CONTRAST: '{text_of(s['el'])[:24]}' (#{h}) on #{under[-1][4]}: "
                                      f"{CS.contrast(h, under[-1][4]):.1f} to 1, needs {need:g} to 1")
                        break
            continue
        sp = s["el"].find(qn("p:spPr"))
        v = sp.find(qn("a:solidFill") + "/" + qn("a:srgbClr")) if sp is not None else None
        if v is not None and s["w"] > 2 and s["h"] > 2:
            filled.append((s["x"], s["y"], s["x"] + s["w"], s["y"] + s["h"], v.get("val")))
    # TEXT ON EDGE: a string half on a data mark
    for s, b in texts:
        if not s["name"].startswith("gen_text"):
            continue
        for m, r in mrect:
            ox, oy = overlap(b, r)
            if ox < 1.5 or oy < 1.5:
                continue
            inside = b[0] >= r[0] - 1 and b[2] <= r[2] + 1 and b[1] >= r[1] - 1 and b[3] <= r[3] + 1
            if not inside and ox * oy > 0.15 * (b[2] - b[0]) * (b[3] - b[1]):
                faults.append(f"TEXT ON EDGE: '{text_of(s['el'])[:24]}' half covers {m['name']}")
                break
    # LINE ON MARK (annotations only), LINE ON TEXT (every line: an axis through a label is as broken as an arrow)
    for s in gen:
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
                for m, r in mrect:
                    rr = shrink(r, 2.0)
                    if any(seg_hits_rect(a, b, rr) for a, b in segs):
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
            for m, r in mrect:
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
    panel = [s for s in bleed if s["x"] > (x0 + x1) / 2 and s["x"] + s["w"] >= sw - 2]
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
    dm = [s for s in marks if s not in bleed and s["x"] < x1]
    if dm:
        mx0, my0 = min(s["x"] for s in dm), min(s["y"] for s in dm)
        mx1, my1 = max(s["x"] + s["w"] for s in dm), max(s["y"] + s["h"] for s in dm)
        duse = (mx1 - mx0) * (my1 - my0) / area
        if duse < 0.20:
            faults.append(f"SMALL CHART: the data marks use {duse:.0%} of the box (at least 20%); the chart is lost in its page")
    faults += bar_faults([m for m in marks if m["x"] < x1], sw, form)
    faults += tag_faults(texts, marks)
    faults += overlap_mark_faults(gen)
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
