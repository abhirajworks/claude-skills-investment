"""Studio: draw every page of a deck new, for its own content.

    from studio import *
    d = Deck(design, out="out/My deck.pptx", base=".")       # design: fonts, sizes and colours chosen for THIS deck
    p = d.page("growth", "Title as a full sentence", "Second line with one new fact", "Source: ...", close="**Lead.** Judgement", sec=1)
    p.head(x, y, w, "The answer that this chart gives", "what is measured, unit"); p.text(...); p.rect(...); p.chart(...); iso = p.iso(ox, oy, k) ...
    d.save()                                                  # pptx with fonts inside, pdf, page pictures, overview, checks

All places are inches on a 13.333 x 7.5 page. **Two stars** make words semibold. Numbers in words become semibold by themselves.
{p:name} becomes the page number of that page.
Text that does not fit is a fault. It is never made smaller by the script."""
import ctypes
import math
import os
import re
import subprocess
import sys

from lxml import etree
from PIL import Image, ImageFont
from pptx import Presentation
from pptx.chart.data import CategoryChartData
from pptx.dml.color import RGBColor
from pptx.enum.chart import XL_CHART_TYPE, XL_LABEL_POSITION, XL_MARKER_STYLE, XL_TICK_LABEL_POSITION, XL_TICK_MARK
from pptx.enum.shapes import MSO_CONNECTOR, MSO_SHAPE
from pptx.enum.text import MSO_ANCHOR, PP_ALIGN
from pptx.oxml.ns import qn
from pptx.util import Inches, Pt

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
FONTS = os.path.join(os.path.dirname(HERE), "fonts")
W, H, IN = 13.333, 7.5, 914400
AL = dict(l=PP_ALIGN.LEFT, c=PP_ALIGN.CENTER, r=PP_ALIGN.RIGHT)
AN = dict(t=MSO_ANCHOR.TOP, m=MSO_ANCHOR.MIDDLE, b=MSO_ANCHOR.BOTTOM)
A = "http://schemas.openxmlformats.org/drawingml/2006/main"

# A start, not a rule. Copy it, then change sizes, fonts and colours for the deck in hand.
DESIGN = dict(
    fonts=dict(title=("Georgia", "C:/Windows/Fonts/georgia.ttf"), body=("Inter Tight", FONTS + "/InterTight.ttf"),
               bold=("Inter Tight SemiBold", FONTS + "/InterTightSemiBold.ttf"), light=("Inter Tight Light", FONTS + "/InterTightLight.ttf"),
               num=("Inter Tight SemiBold", FONTS + "/InterTightSemiBold.ttf")),
    size=dict(title=24, sub=13.5, head=12.5, body=12, small=11, figure=22, source=9),
    colour=dict(main="13294B", ink="1B2A33", soft="566873", line="BCC8D0", lit="00A3EE", lit_ink="0077B3", tint="D3EEFB",
                s1="3F6780", s2="8398A5", s3="C3D0D8", s4="E6ECF0", s5="F4F7F9", white="FFFFFF"),
    left=.45, right=12.88, top=1.36, bottom=6.2, firm="")


# A value with its sign, currency and unit. Years, dates and page numbers are not values.
_N = r"(?:(?:INR|USD|Rs)[ \u00a0])?[+\u2212<>]?\d+(?:,\d+)*(?:\.\d+)?(?:%|x\b)?"
VALUE = re.compile(r"(?<![\w.,\-])" + _N + r"(?: (?:to|and) " + _N + r")?(?: (?:crore|lakh|billion|million|times)\b)?(?![\w\-]|[.,]\d)")
MONTH = r"(?:January|February|March|April|May|June|July|August|September|October|November|December|Jan|Feb|Mar|Apr|Jun|Jul|Aug|Sep|Oct|Nov|Dec)"


def strong(t):
    """Put two stars round each value that is not bold yet."""
    def one(part):
        def f(m):
            q = m.group(0)
            if re.fullmatch(r"(?:19|20)\d\d(?: (?:to|and) (?:19|20)\d\d)?", q) or re.search(r"(?:page|pages|part|step|\{p)[ \u00a0]$", part[:m.start()], re.I) \
                    or re.match(" " + MONTH, part[m.end():]) or re.search(MONTH + r"[ \u00a0]$", part[:m.start()]):
                return q
            return f"**{q}**"
        return VALUE.sub(f, part)
    return "**".join(q if i % 2 else one(q) for i, q in enumerate(t.split("**")))


# Openings that promise an answer and do not give it
NO_ANSWER = re.compile(r"^(?:why|how|what|who|where|when|which)\b|\?$", re.I)


def mix(a, b, t):
    return "".join(f"{round(int(a[i:i + 2], 16) * (1 - t) + int(b[i:i + 2], 16) * t):02X}" for i in (0, 2, 4))


def light(c, t):
    return mix(c, "FFFFFF", t)


def dark(c, t):
    return mix(c, "000000", t)


def arc(cx, cy, r, a0, a1, n=24, ry=None):
    return [(cx + r * math.cos(math.radians(a0 + (a1 - a0) * i / n)), cy + (ry or r) * math.sin(math.radians(a0 + (a1 - a0) * i / n)))
            for i in range(n + 1)]


def ribbon(x0, a0, a1, x1, b0, b1, n=24):
    """A band that runs from the edge a0-a1 at x0 to the edge b0-b1 at x1."""
    f = lambda t: t * t * (3 - 2 * t)
    return ([(x0 + (x1 - x0) * i / n, a0 + (b0 - a0) * f(i / n)) for i in range(n + 1)]
            + [(x0 + (x1 - x0) * i / n, a1 + (b1 - a1) * f(i / n)) for i in range(n, -1, -1)])


def hull(pts):
    pts = sorted(set(pts))
    def half(ps):
        out = []
        for q in ps:
            while len(out) > 1 and (out[-1][0] - out[-2][0]) * (q[1] - out[-2][1]) - (out[-1][1] - out[-2][1]) * (q[0] - out[-2][0]) <= 0:
                out.pop()
            out.append(q)
        return out[:-1]
    return half(pts) + half(pts[::-1])


class Page:
    def __init__(self, deck, slide, name):
        self.d, self.s, self.name, self.boxes, self.strokes = deck, slide, name, [], []
        for k, v in deck.colour.items():
            setattr(self, k, v)

    # ------------------------------------------------------------ paint
    def paint(self, sh, fill=None, line=None, lw=.75, ang=90, alpha=None, dash=None, name=None):
        """fill: a colour, a list of (position 0-100, colour[, alpha]) for a smooth fade, or None."""
        st = sh._element.find(qn("p:style"))
        if st is not None:
            sh._element.remove(st)
        sp = sh._element.spPr
        for t in ("a:solidFill", "a:gradFill", "a:noFill", "a:ln", "a:effectLst"):
            for e in sp.findall(qn(t)):
                sp.remove(e)
        def clr(par, c, al=None):
            e = etree.SubElement(par, qn("a:srgbClr"), val=c)
            if al is not None and al < 100:
                etree.SubElement(e, qn("a:alpha"), val=str(int(al * 1000)))
        if fill is None:
            etree.SubElement(sp, qn("a:noFill"))
        elif isinstance(fill, str):
            clr(etree.SubElement(sp, qn("a:solidFill")), fill, alpha)
        else:
            g = etree.SubElement(sp, qn("a:gradFill"), rotWithShape="1")
            gs = etree.SubElement(g, qn("a:gsLst"))
            for st_ in fill:
                clr(etree.SubElement(gs, qn("a:gs"), pos=str(int(st_[0] * 1000))), st_[1], st_[2] if len(st_) > 2 else None)
            etree.SubElement(g, qn("a:lin"), ang=str(int(ang % 360 * 60000)), scaled="0")
        ln = etree.SubElement(sp, qn("a:ln"), w=str(int(lw * 12700)), cap="rnd")
        if line:
            clr(etree.SubElement(ln, qn("a:solidFill")), line)
            if dash:
                etree.SubElement(ln, qn("a:prstDash"), val=dash)
            etree.SubElement(ln, qn("a:round"))
        else:
            etree.SubElement(ln, qn("a:noFill"))
        etree.SubElement(sp, qn("a:effectLst"))
        if name:
            sh.name = name
        return sh

    def shadow(self, sh, blur=9, dist=3, ang=70, alpha=26, colour=None):
        """A soft drop shadow in points. For solids, cards on photos and drawn things. Never on a line or on text."""
        e = sh._element.spPr.find(qn("a:effectLst"))
        o = etree.SubElement(e, qn("a:outerShdw"), blurRad=str(int(blur * 12700)), dist=str(int(dist * 12700)), dir=str(int(ang * 60000)),
                             algn="ctr", rotWithShape="0")
        etree.SubElement(etree.SubElement(o, qn("a:srgbClr"), val=colour or dark(self.main, .3)), qn("a:alpha"), val=str(int(alpha * 1000)))
        return sh

    def soft_edge(self, sh, rad=8):
        etree.SubElement(sh._element.spPr.find(qn("a:effectLst")), qn("a:softEdge"), rad=str(int(rad * 12700)))
        return sh

    # ------------------------------------------------------------ shapes
    def rect(self, x, y, w, h, fill=None, name="Box", kind=MSO_SHAPE.RECTANGLE, r=None, **k):
        sh = self.s.shapes.add_shape(kind, Inches(x), Inches(y), Inches(w), Inches(h))
        if r is not None and len(sh.adjustments):
            sh.adjustments[0] = r
        return self.paint(sh, fill, name=name, **k)

    def bar(self, x, y, w, h, fill, name="Bar", **k):
        """A bar of a chart. The check says so when it is fat."""
        if min(w, h) > .62:
            self.d.warn.append((self.name, "FAT BAR", f"{min(w, h):.2f} in thick"))
        return self.rect(x, y, w, h, fill, name=name, **k)

    def oval(self, cx, cy, r, fill=None, name="Circle", ry=None, **k):
        ry = ry or r
        return self.rect(cx - r, cy - ry, 2 * r, 2 * ry, fill, name=name, kind=MSO_SHAPE.OVAL, **k)

    def poly(self, pts, fill=None, close=True, name="Shape", **k):
        fb = self.s.shapes.build_freeform(int(pts[0][0] * IN), int(pts[0][1] * IN), scale=1.0)
        fb.add_line_segments([(int(a * IN), int(b * IN)) for a, b in pts[1:]], close=close)
        return self.paint(fb.convert_to_shape(), fill, name=name, **k)

    def path(self, pts, colour, lw=2, dash=None, name="Line"):
        self.strokes += [(a, b, colour) for a, b in zip(pts, pts[1:])]
        return self.poly(pts, None, False, name, line=colour, lw=lw, dash=dash)

    def tube(self, pts, colour, lw=14, name="Tube"):
        """A round pipe: a dark rim, the body and a line of light."""
        self.path(pts, dark(colour, .25), lw, name=name)
        self.path([(a, b - lw * .05 / 72) for a, b in pts], colour, lw * .84, name=name + " body")
        self.path([(a, b - lw * .22 / 72) for a, b in pts], light(colour, .55), lw * .14, name=name + " light")

    def line(self, x0, y0, x1, y1, colour=None, lw=.75, dash=None, head=False, name="Rule"):
        self.strokes.append(((x0, y0), (x1, y1), colour or self.line_c))
        c = self.s.shapes.add_connector(MSO_CONNECTOR.STRAIGHT, Inches(x0), Inches(y0), Inches(x1), Inches(y1))
        c.name, c.line.color.rgb, c.line.width = name, RGBColor.from_string(colour or self.line_c), Pt(lw)
        ln = c.line._get_or_add_ln()
        if dash:
            etree.SubElement(ln, qn("a:prstDash")).set("val", dash)
        if head:
            etree.SubElement(ln, qn("a:tailEnd")).set("type", "triangle")
        st = c._element.find(qn("p:style"))
        if st is not None:
            c._element.remove(st)
        return c

    # ------------------------------------------------------------ words
    def text(self, x, y, w, h, t, pt=None, c=None, k="body", al="l", an="t", gap=0, sp=1.0, name="Text", check=True, nums=True):
        """t: a string, or a list of paragraphs. A paragraph may be (string, dict(pt=, c=, k=)). k: body, bold, light, title, or num (a key
        number: bold, with digits of one height). Values in body text become bold by themselves. nums=False stops that."""
        d, pt = self.d, pt or self.d.size["body"]
        b = self.s.shapes.add_textbox(Inches(x), Inches(y), Inches(w), Inches(h))
        b.name, f = name, b.text_frame
        f.word_wrap = True
        f.margin_left = f.margin_right = f.margin_top = f.margin_bottom = 0
        f.vertical_anchor = AN[an]
        tot, wide = 0, 0
        for i, z in enumerate(t if isinstance(t, list) else [t]):
            z, o = z if isinstance(z, tuple) else (z, {})
            z = re.sub(r"\b(INR|USD|Rs|page) (?=[\d*{])", "\\1\u00a0", z)
            ppt, cc, kk = o.get("pt", pt), o.get("c", c or self.ink), o.get("k", k)
            if nums and kk in ("body", "light"):
                z = strong(z)
            q = f.paragraphs[0] if i == 0 else f.add_paragraph()
            q.alignment, q.line_spacing = AL[al], sp
            if i:
                q.space_before = Pt(gap)
            for part, bold in d.runs(z):
                r = q.add_run()
                fam = d.fonts["bold" if bold else kk][0]
                r.text, r.font.size, r.font.color.rgb, r.font.name = part, Pt(ppt), RGBColor.from_string(cc), fam
                for tg in ("a:ea", "a:cs"):
                    etree.SubElement(r._r.get_or_add_rPr(), qn(tg)).set("typeface", fam)
            shown = re.sub(r"\{p:\w+\}", "88", z)
            n, long = d.rows(shown, ppt, w, kk)
            tot += n * ppt * 1.21 * sp / 72 + (gap / 72 if i else 0)
            wide = max(wide, long)
            if max([d.wide(v, ppt, kk) for v in shown.replace("**", "").split(" ")] or [0]) > w + .01:
                d.warn.append((self.name, "WIDE WORD", z[:50]))
        if check and tot > h + .04:
            d.warn.append((self.name, "DOES NOT FIT", f"{tot:.2f} > {h:.2f} in: {str(t)[:60]}"))
        x0 = x if al == "l" else x + w - wide if al == "r" else x + (w - wide) / 2
        y0 = y if an == "t" else y + h - tot if an == "b" else y + (h - tot) / 2
        self.boxes.append((x0, y0, x0 + wide, y0 + tot, re.sub(r"\W+", " ", str(t))[:34]))
        return b

    def head(self, x, y, w, answer, measure=""):
        """The heading of a chart. In bold, the answer that the chart gives, as a short sentence with its number. Under the hairline, in small
        grey words, what is measured, the unit and the year. It takes .56 in. A long answer takes a second line and .2 in more."""
        d = self.d
        if NO_ANSWER.search(answer):
            d.warn.append((self.name, "HEADING ASKS, IT MUST ANSWER", answer))
        elif len(answer.split()) < 4:
            d.warn.append((self.name, "HEADING IS A LABEL, SAY WHAT THE CHART SHOWS", answer))
        n = d.rows(answer, d.size["head"], w, "bold")[0]
        self.text(x, y, w, .27 + .2 * (n - 1), answer, d.size["head"], self.main, "bold", an="m", name="Exhibit heading")
        y += .2 * (n - 1)
        self.line(x, y + .31, x + w, y + .31, name="Heading rule")
        if measure:
            if d.rows(measure, d.size["small"], w * .95, "body")[0] > 1:
                d.warn.append((self.name, "MEASURE TAKES TWO LINES, CUT IT", measure))
            self.text(x, y + .35, w, .21, measure, d.size["small"], self.soft, an="m", name="Measure", nums=False)
        return y + (.62 if measure else .42)

    def logo(self, path, x, y, w, h, al="l", an="m", alt=""):
        """A company logo, whole and in its own colours, as large as the box allows. Always beside or above the name or the number of that
        company, never as decoration. Give all logos of a page boxes of one height."""
        f = os.path.join(self.d.base, path)
        a, b = Image.open(f).size
        k = min(w / a, h / b)
        if a / (a * k) < 140:
            self.d.warn.append((self.name, "LOGO NOT SHARP", f"{os.path.basename(path)}: {a / (a * k):.0f} dots an inch"))
        q = self.s.shapes.add_picture(f, Inches(x + dict(l=0, c=.5, r=1)[al] * (w - a * k)), Inches(y + dict(t=0, m=.5, b=1)[an] * (h - b * k)), Inches(a * k), Inches(b * k))
        q.name = "Logo " + (alt or os.path.splitext(os.path.basename(path))[0])
        q._element.nvPicPr.cNvPr.set("descr", q.name)
        return q

    def world(self, x, y, w, fills=None, view=(-20, 150, -8, 62), land=None, edge="FFFFFF"):
        """A map of countries. fills: {"India": colour, ...}. view: west, east, south, north in degrees. Gives (at, height). at(lon, lat) is a
        place on the page, for columns, labels and lines. Say with it where a thing is. A plain comparison does not need a map.
        India is drawn with the border that India's own maps use."""
        import engine
        import json
        root = engine.root()
        T = json.load(open(os.path.join(root, "presentation-slides", "library", "maps", "countries-110m.json"), encoding="utf-8"))
        W0, E0, S0, N0 = view
        sx = w / (E0 - W0)
        sy = sx * 1.18
        at = lambda lon, lat: (x + (lon - W0) * sx, y + (N0 - lat) * sy)
        (kx, ky), (tx, ty) = T["transform"]["scale"], T["transform"]["translate"]
        arcs = []
        for a in T["arcs"]:
            u = v = 0
            q = []
            for i, j in a:
                u, v = u + i, v + j
                q.append((u * kx + tx, v * ky + ty))
            arcs.append(q)
        def cut(r):
            """Keep the part of a ring that is inside the view."""
            for ax, lim, keep in ((0, W0, 1), (0, E0, -1), (1, S0, 1), (1, N0, -1)):
                out = []
                for i in range(len(r)):
                    p, q = r[i - 1], r[i]
                    ip, iq = (p[ax] - lim) * keep >= 0, (q[ax] - lim) * keep >= 0
                    if ip != iq:
                        t = (lim - p[ax]) / (q[ax] - p[ax])
                        m = [p[0] + (q[0] - p[0]) * t, p[1] + (q[1] - p[1]) * t]
                        m[ax] = lim
                        out.append(tuple(m))
                    if iq:
                        out.append(q)
                r = out
                if not r:
                    break
            return r
        def draw(rings, fill, name):
            rings = [[at(*q) for q in r] for r in map(cut, rings) if len(r) > 2]
            rings = [r for r in rings if (max(q[0] for q in r) - min(q[0] for q in r)) * (max(q[1] for q in r) - min(q[1] for q in r)) > .0006]
            if not rings:
                return
            fb = self.s.shapes.build_freeform(int(rings[0][0][0] * IN), int(rings[0][0][1] * IN), scale=1.0)
            for i, r in enumerate(rings):
                if i:
                    fb.move_to(int(r[0][0] * IN), int(r[0][1] * IN))
                fb.add_line_segments([(int(a * IN), int(b * IN)) for a, b in r[1:]], close=True)
            self.paint(fb.convert_to_shape(), fill, line=edge, lw=.4, name=name)
        fills = fills or {}
        for g in T["objects"]["countries"]["geometries"]:
            n = g["properties"]["name"]
            if n in ("Antarctica", "India") or not g.get("arcs"):
                continue
            polys = [g["arcs"]] if g["type"] == "Polygon" else g["arcs"]
            rings = []
            for pol in polys:
                r = []
                for k in pol[0]:
                    q = arcs[k] if k >= 0 else arcs[~k][::-1]
                    r += q[1:] if r else q
                if max(q[0] for q in r) - min(q[0] for q in r) < 180:
                    rings.append(r)
                elif n == "Russia":
                    rings.append([(q[0] if q[0] > 0 else q[0] + 360, q[1]) for q in r])
            draw(rings, fills.get(n, land or self.s4), "Map " + n)
        J = json.load(open(os.path.join(root, "presentation-charts", "scripts", "gen", "india_states.json"), encoding="utf-8"))
        c = fills.get("India", land or self.s4)
        fb = edge
        edge = c if isinstance(c, str) else fb
        draw([r for st in J.values() for r in st["rings"]], c, "Map India")
        return at, (N0 - S0) * sy

    def figure(self, x, y, w, big, words, pt=None, c=None, h=.62, al="l"):
        """A key number in bold, with its meaning under it."""
        pt = pt or self.d.size["figure"]
        a = pt * 1.25 / 72
        self.text(x, y, w, a, big, pt, c or self.main, "num", al, "m", name="Key number")
        self.text(x, y + a + .03, w, h, words, al=al)

    def note(self, x, y, w, t, to, h=.5, al="l", c=None, side="b"):
        """A callout: a reason in words, with a thin stem to the point that it explains. side: where the stem leaves the words:
        b under them, t above them, l or r beside the first line."""
        c = c or self.lit_ink
        self.text(x, y, w, h, t, self.d.size["small"], self.ink, al=al, name="Callout", an="b" if side == "b" else "t")
        sx = {"l": x - .06, "r": x + w + .06}.get(side, {"l": x, "c": x + w / 2, "r": x + w}[al])
        sy = y + h + .04 if side == "b" else y - .04 if side == "t" else y + .09
        self.path([(sx, sy), to], c, 1, name="Callout stem")
        self.oval(to[0], to[1], .035, c, name="Callout point")

    def icon(self, name, x, y, size=.32, c=None, lw=1.4):
        import engine
        tool = os.path.join(engine.root(), "presentation-slides", "tool")
        if tool not in sys.path:
            sys.path.append(tool)
        import icons
        icons.icon(self.s, name, x, y, size, color=c or self.main, weight=lw)

    def picture(self, path, x, y, w, h, at=(.5, .5), zoom=1.0, name="Photo", alt="", r=None):
        """A photo cut to the box. at: which part of the photo stays, 0 to 1. The cut happens in the file, at full sharpness."""
        im = Image.open(os.path.join(self.d.base, path)).convert("RGB")
        a, b = im.size
        cw = min(a, b * w / h) / zoom
        ch = cw * h / w
        l, t = (a - cw) * at[0], (b - ch) * at[1]
        im = im.crop((int(l), int(t), int(l + cw), int(t + ch)))
        im.thumbnail((3840, 3840))
        f = os.path.join(self.d.work, re.sub(r"\W", "_", f"{path[-24:]}_{x}_{y}_{w}_{at}") + ".jpg")
        im.save(f, quality=92)
        q = self.s.shapes.add_picture(f, Inches(x), Inches(y), Inches(w), Inches(h))
        q.name = name
        q._element.nvPicPr.cNvPr.set("descr", alt)
        return q

    def link(self, shape, page_name):
        self.d.links.append((shape, page_name))
        return shape

    def notes(self, t):
        self.s.notes_slide.notes_text_frame.text = t

    # ------------------------------------------------------------ charts that people can edit
    def chart(self, kind, x, y, w, h, cats, series, colours, gap=60, over=None, fmt="General", labels=True, lpt=None, cpt=None, lo=None, hi=None,
              points=None, lpos=None, lcol=None, name="Chart", plot=(0, .02, 1, .88), cat=True):
        """A native chart with no frame. kind: 'column', 'stack', 'bar', 'bar_stack', 'line'. colours None = see-through. plot: the plot box in shares."""
        X = XL_CHART_TYPE
        kd = dict(column=X.COLUMN_CLUSTERED, stack=X.COLUMN_STACKED, bar=X.BAR_CLUSTERED, bar_stack=X.BAR_STACKED, line=X.LINE_MARKERS)[kind]
        cd = CategoryChartData()
        cd.categories = cats
        for n, v in series:
            cd.add_series(n, v)
        g = self.s.shapes.add_chart(kd, Inches(x), Inches(y), Inches(w), Inches(h), cd)
        g.name, ch = name, g.chart
        ch.has_title = ch.has_legend = False
        def font(f, pt, c, k="body"):
            f.size, f.color.rgb, f.name = Pt(pt), RGBColor.from_string(c), self.d.fonts[k][0]
        font(ch.font, self.d.size["body"], self.ink)
        pl, va, ca = ch.plots[0], ch.value_axis, ch.category_axis
        if kind != "line":
            pl.gap_width = gap
            pl.overlap = over if over is not None else 100 if "stack" in kind else 0
        va.visible = va.has_major_gridlines = ca.has_major_gridlines = False
        if lo is not None:
            va.minimum_scale = lo
        if hi is not None:
            va.maximum_scale = hi
        ca.format.line.color.rgb, ca.major_tick_mark = RGBColor.from_string(self.s2), XL_TICK_MARK.NONE
        font(ca.tick_labels.font, cpt or self.d.size["body"], self.ink)
        ca.tick_label_position = XL_TICK_LABEL_POSITION.LOW if cat else XL_TICK_LABEL_POSITION.NONE
        ca.reverse_order = kind.startswith("bar")
        for i, se in enumerate(pl.series):
            if kind == "line":
                se.format.line.color.rgb, se.format.line.width, se.smooth = RGBColor.from_string(colours[i]), Pt(2.25), False
                se.marker.format.fill.solid()
                se.marker.format.fill.fore_color.rgb = RGBColor.from_string(colours[i])
                se.marker.format.line.color.rgb = RGBColor.from_string("FFFFFF")
                se.marker.size, se.marker.style = 9, XL_MARKER_STYLE.CIRCLE
            else:
                se.invert_if_negative = False
                if colours[i] is None:
                    se.format.fill.background()
                else:
                    se.format.fill.solid()
                    se.format.fill.fore_color.rgb = RGBColor.from_string(colours[i])
            if labels if isinstance(labels, bool) else labels[i]:
                dl = se.data_labels
                dl.show_value, dl.number_format, dl.number_format_is_linked = True, fmt, False
                font(dl.font, lpt or self.d.size["body"], lcol[i] if lcol else self.ink, "bold")
                if lpos:
                    dl.position = getattr(XL_LABEL_POSITION, lpos if isinstance(lpos, str) else lpos[i])
        for (i, j), c in (points or {}).items():
            q = pl.series[i].points[j]
            q.format.fill.solid()
            q.format.fill.fore_color.rgb = RGBColor.from_string(c)
        pa = ch._chartSpace.find(".//" + qn("c:plotArea"))
        o = pa.find(qn("c:layout"))
        if o is not None:
            pa.remove(o)
        v = "".join(f'<c:{t} val="{z}"/>' for t, z in zip("xywh", plot))
        pa.insert(0, etree.fromstring('<c:layout xmlns:c="http://schemas.openxmlformats.org/drawingml/2006/chart"><c:manualLayout><c:layoutTarget val="inner"/>'
                                      f'<c:xMode val="edge"/><c:yMode val="edge"/>{v}</c:manualLayout></c:layout>'))
        return ch

    def iso(self, ox, oy, k=1.0):
        return Iso(self, ox, oy, k)

    def drum(self, cx, top, w, h, colour, tilt=.16, name="Drum", shadow=False, dash=None, lid=None):
        """An upright cylinder seen from a little above. Its height carries the value. dash: only an outline, for a plan."""
        r, e = w / 2, w * tilt
        body = [(cx - r, top)] + arc(cx, top + h, r, 180, 0, 24, e) + [(cx + r, top)]
        body += arc(cx, top, r, 0, 180, 24, e)
        if dash:
            self.poly(body, light(colour, .82), name=name, line=colour, lw=1.25, dash="dash")
            return self.oval(cx, top, r, light(colour, .9), ry=e, name=name + " top", line=colour, lw=1.25, dash="dash")
        sh = self.poly(body, [(0, dark(colour, .12)), (28, light(colour, .38)), (60, colour), (100, dark(colour, .35))], ang=0, name=name)
        if shadow:
            self.shadow(sh, 10, 4, 60, 24)
        return self.oval(cx, top, r, lid or [(0, light(colour, .6)), (100, light(colour, .3))], ang=0, ry=e, name=name + " top")


class Iso:
    """Solids in a true three-quarter view. x runs down to the right, y runs down to the left, z runs up. Draw what is behind first."""

    def __init__(self, p, ox, oy, k):
        self.p, self.ox, self.oy, self.k = p, ox, oy, k

    def at(self, x, y, z):
        return (self.ox + (x - y) * .866 * self.k, self.oy + ((x + y) * .5 - z) * self.k)

    def face(self, pts, fill, ang=90, name="Face"):
        return self.p.poly([self.at(*q) for q in pts], fill, ang=ang, name=name)

    def ground(self, x, y, dx, dy, alpha=30, blur=9, z=0):
        """A soft shadow on the floor."""
        sh = self.p.poly([self.at(*q) for q in ((x, y, z), (x + dx, y, z), (x + dx, y + dy, z), (x, y + dy, z))], dark(self.p.main, .4), alpha=alpha,
                         name="Floor shadow")
        return self.p.soft_edge(sh, blur)

    def box(self, x, y, z, dx, dy, dz, c, name="Block"):
        a, b, t = x + dx, y + dy, z + dz
        self.face([(x, b, z), (a, b, z), (a, b, t), (x, b, t)], [(0, c), (100, dark(c, .12))], 90, name + " left")
        self.face([(a, y, z), (a, b, z), (a, b, t), (a, y, t)], [(0, dark(c, .24)), (100, dark(c, .38))], 90, name + " right")
        self.face([(x, y, t), (a, y, t), (a, b, t), (x, b, t)], [(0, light(c, .55)), (100, light(c, .30))], 45, name + " top")

    def ring(self, x, y, z, r, axis="z", n=32):
        out = []
        for i in range(n):
            u, v = r * math.cos(2 * math.pi * i / n), r * math.sin(2 * math.pi * i / n)
            out.append(self.at(*dict(z=(x + u, y + v, z), x=(x, y + u, z + v), y=(x + u, y, z + v))[axis]))
        return out

    def rod(self, x, y, z, r, length, c, axis="z", name="Cylinder", r2=None, hole=0):
        """A round bar that starts at (x, y, z) and runs along an axis. r2: the radius at its far end. hole: radius of a bore."""
        r2 = r if r2 is None else r2
        far = dict(z=(x, y, z + length), x=(x + length, y, z), y=(x, y + length, z))[axis]
        a, b = self.ring(x, y, z, r, axis), self.ring(*far, r2, axis)
        sheen = [(0, light(c, .15)), (26, light(c, .62)), (58, c), (100, dark(c, .42))]
        self.p.poly(hull([(round(q[0], 4), round(q[1], 4)) for q in a + b]), sheen, ang=dict(z=0, x=120, y=60)[axis], name=name)
        self.p.poly(b, [(0, light(c, .58)), (100, light(c, .2))], ang=45, name=name + " end")
        if hole:
            self.p.poly(self.ring(*far, hole, axis), [(0, dark(c, .65)), (100, dark(c, .3))], ang=45, name=name + " bore")


class Deck:
    def __init__(self, design=None, out="out/Deck.pptx", base=".", sections=()):
        z = {k: (dict(v) if isinstance(v, dict) else v) for k, v in DESIGN.items()}
        for k, v in (design or {}).items():
            z[k] = {**z[k], **v} if isinstance(z.get(k), dict) else v
        self.design, self.fonts, self.size, self.colour = z, z["fonts"], z["size"], dict(z["colour"])
        self.colour["line_c"] = self.colour.pop("line")
        self.L, self.R, self.top, self.bottom, self.firm = z["left"], z["right"], z["top"], z["bottom"], z["firm"]
        self.base, self.out, self.sections = os.path.abspath(base), os.path.abspath(os.path.join(base, out)), list(sections)
        self.work = os.path.join(os.path.dirname(self.out), "work")
        os.makedirs(self.work, exist_ok=True)
        self.prs = Presentation()
        self.prs.slide_width, self.prs.slide_height = Inches(W), Inches(H)
        self.pages, self.warn, self.links, self._f, self.no = [], [], [], {}, {}
        for _, f in self.fonts.values():
            if not os.path.isfile(f):
                raise SystemExit(f"STOP: font file not found: {f}")
            if os.name == "nt":
                ctypes.windll.gdi32.AddFontResourceW(os.path.abspath(f))

    # ------------------------------------------------------------ measuring
    def runs(self, t):
        return [(q, i % 2 == 1) for i, q in enumerate(t.split("**")) if q]

    def wide(self, t, pt, k="body"):
        q = (k, pt)
        if q not in self._f:
            self._f[q] = ImageFont.truetype(self.fonts[k][1], int(pt * 20))
        return self._f[q].getlength(t) / 1440

    def rows(self, t, pt, w, k="body"):
        x, n, long = 0, 1, 0
        for q, b in self.runs(t):
            for wd in re.findall(r"[^ ]+ *| +", q):
                a = self.wide(wd.rstrip(), pt, "bold" if b else k)
                if x and x + a > w + .005:
                    n, x = n + 1, 0
                long = max(long, x + a)
                x += self.wide(wd, pt, "bold" if b else k)
        return n, long

    # ------------------------------------------------------------ pages
    def blank(self, name):
        p = Page(self, self.prs.slides.add_slide(self.prs.slide_layouts[6]), name)
        self.pages.append(p)
        self.no[name] = len(self.pages)
        return p

    def foot(self, p, src="", c=None):
        """The source, the firm and the page number. Call it also for photo pages, with the colour of their words: every page shows its number."""
        z = self.size
        if src:
            p.text(self.L, 6.99, 10.6, .33, src, z["source"], c or p.soft, sp=.95, name="Source", nums=False)
            if self.rows(src, z["source"], 10.6)[0] > 2:
                self.warn.append((p.name, "SOURCE LINE TAKES MORE THAN TWO LINES, CUT IT", src))
        if self.firm:
            p.text(10.9, 6.99, 1.6, .2, self.firm, z["source"], c or p.main, "title", "r", "m", name="Firm")
        p.text(12.4, 6.97, .48, .24, str(self.no[p.name]), 11, c or p.main, "num", al="r", an="m", name="Page number")

    def page(self, name, title, sub="", src="", close="", sec=None):
        p, z = self.blank(name), self.size
        L, wd = self.L, self.R - self.L
        if sec is not None:
            p.text(8.2, .14, self.R - 8.2, .2, self.sections[sec]["short"], z["small"] - 1, p.soft, al="r", an="m", name="Section name")
        p.text(L, .34, wd, .48, title, z["title"], p.main, "title", an="m", name="Title")
        if self.rows(title, z["title"], wd, "title")[0] > 1:
            self.warn.append((name, "TITLE OVER ONE LINE", title))
        if NO_ANSWER.search(title):
            self.warn.append((name, "TITLE ASKS, IT MUST ANSWER", title))
        if sub:
            p.text(L, .84, wd, .27, sub, z["sub"], p.soft, an="m", name="Second line")
        p.line(L, 1.19, self.R, 1.19, p.main, 1, name="Title rule")
        if close:
            p.line(L, 6.36, self.R, 6.36, name="Closing rule")
            p.text(L, 6.43, wd, .46, close, z["head"], name="Closing line")
            if self.rows(close, z["head"], wd)[0] > 1:
                self.warn.append((name, "CLOSING LINE TAKES TWO LINES, CUT IT", close))
        self.foot(p, src)
        return p

    # ------------------------------------------------------------ save and check
    def _overlaps(self):
        for p in self.pages:
            b = p.boxes
            for i in range(len(b)):
                for j in range(i):
                    x = min(b[i][2], b[j][2]) - max(b[i][0], b[j][0])
                    y = min(b[i][3], b[j][3]) - max(b[i][1], b[j][1])
                    if x > .03 and y > .045:
                        self.warn.append((p.name, "WORDS ON WORDS", f"{b[j][4]} | {b[i][4]}"))
                for (x0, y0), (x1, y1), c in p.strokes:              # a strong line through the letters. A pale grid line behind a value is fine
                    if sum(int(c[k:k + 2], 16) for k in (0, 2, 4)) > 560:
                        continue
                    X0, Y0, X1, Y1 = b[i][0] + .03, b[i][1] + .06, b[i][2] - .03, b[i][3] - .05
                    if any(X0 < x0 + (x1 - x0) * t / 40 < X1 and Y0 < y0 + (y1 - y0) * t / 40 < Y1 for t in range(41)):
                        self.warn.append((p.name, "LINE THROUGH WORDS", b[i][4]))
                        break
                if b[i][0] < .2 or b[i][2] > W - .2 or b[i][3] > H - .1:
                    self.warn.append((p.name, "OFF THE PAGE", b[i][4]))

    def _holes(self, i, im):
        """The largest empty rectangle between the title rule and the foot. More than 16% of the body is a hole."""
        g = im.convert("L").resize((134, 75), Image.BOX).load()
        X0, X1, Y0, Y1 = 5, 129, 13, 68
        best, hi = (0, None), [0] * 134
        for y in range(Y0, Y1):
            for x in range(X0, X1):
                hi[x] = hi[x] + 1 if g[x, y] >= 253 else 0
            for x in range(X0, X1):
                m, k = hi[x], x
                while m and k < X1:
                    m = min(m, hi[k])
                    a = m * (k - x + 1)
                    if m >= 7 and k - x >= 12 and a > best[0]:
                        best = (a, (x / 10, (y - m + 1) / 10, (k - x + 1) / 10, m / 10))
                    k += 1
        if best[0] > .16 * (X1 - X0) * (Y1 - Y0):
            self.warn.append((self.pages[i].name, "HOLE", "empty area x %.1f y %.1f, %.1f wide %.1f high" % best[1]))

    def save(self, title="", author="", dpi=110):
        for p in self.pages:
            for q in (r for sh in p.s.shapes if sh.has_text_frame for pp in sh.text_frame.paragraphs for r in pp.runs):
                if "{p:" in q.text:
                    q.text = re.sub(r"\{p:(\w+)\}", lambda m: str(self.no[m.group(1)]), q.text)
            if p.s.has_notes_slide:
                t = p.s.notes_slide.notes_text_frame
                t.text = re.sub(r"\{p:(\w+)\}", lambda m: str(self.no.get(m.group(1), "?")), t.text)
        qa = [f"# Questions people may ask: {title}"]
        for p in self.pages:
            if p.s.has_notes_slide and p.s.notes_slide.notes_text_frame.text.strip():
                head = next((sh.text_frame.text for sh in p.s.shapes if sh.name == "Title" and sh.has_text_frame), "")
                qa.append(f"\n## Page {self.pages.index(p) + 1}: {head}\n\n{p.s.notes_slide.notes_text_frame.text}")
        open(os.path.splitext(self.out)[0] + "_questions.md", "w", encoding="utf-8").write("\n".join(qa) + "\n")
        S = list(self.prs.slides)
        for sh, n in self.links:
            sh.click_action.target_slide = S[self.no[n] - 1]
        for rel in self.prs.slide_master.part.rels.values():         # links in the deck's own dark colour, not in web blue
            if rel.reltype.endswith("/theme"):
                b = rel.target_part.blob
                for old in (b"0000FF", b"800080"):
                    b = b.replace(b'<a:srgbClr val="' + old + b'"/>', b'<a:srgbClr val="' + self.colour["main"].encode() + b'"/>')
                rel.target_part._blob = b
        c = self.prs.core_properties
        c.title, c.author, c.comments = title, author, ""
        self._overlaps()
        for p in self.pages[1:]:
            if not any(sh.name == "Page number" for sh in p.s.shapes):
                self.warn.append((p.name, "NO PAGE NUMBER", "call d.foot(p, c=colour of the words)"))
        raw = os.path.join(self.work, "raw.pptx")
        self.prs.save(raw)
        pdf = os.path.splitext(self.out)[0] + ".pdf"
        ps = ("$ErrorActionPreference='Stop';$a=New-Object -ComObject PowerPoint.Application;$p=$a.Presentations.Open('%s',0,0,0);"
              "$p.SaveAs('%s',24,-1);$p.SaveAs('%s',32);$p.Close();if($a.Presentations.Count -eq 0){$a.Quit()}") % tuple(
            q.replace("/", "\\").replace("'", "''") for q in (raw, self.out, pdf))
        r = subprocess.run(["powershell", "-NoProfile", "-ExecutionPolicy", "Bypass", "-Command", ps], capture_output=True, text=True)
        if r.returncode:
            print("STOP: PowerPoint could not save the deck (is it open?):", r.stderr[:400])
            sys.exit(3)
        import fitz
        doc, ims = fitz.open(pdf), []
        folder = os.path.splitext(self.out)[0] + "_pages"
        os.makedirs(folder, exist_ok=True)
        for i, q in enumerate(doc):
            px = q.get_pixmap(dpi=dpi * 960 // int(q.rect.width))
            im = Image.frombytes("RGB", (px.width, px.height), px.samples)
            im.save(os.path.join(folder, f"page_{i + 1:03d}.png"))
            ims.append(im)
            if any(b.name == "Title rule" for b in S[i].shapes):
                self._holes(i, im)
        w, h = 660, 372
        for k in range(0, len(ims), 12):
            sh = Image.new("RGB", (3 * w + 16, 4 * (h + 6)), "grey")
            for j, im in enumerate(ims[k:k + 12]):
                sh.paste(im.resize((w, h), Image.LANCZOS), ((j % 3) * (w + 8), (j // 3) * (h + 6)))
            sh.save(os.path.join(folder, f"overview_{k // 12 + 1}.jpg"), quality=88)
        print(f"saved {self.out}: {len(ims)} pages")
        for x in self.warn:
            print("FIX  page", self.no[x[0]], x[0], "|", x[1], "|", x[2])
        print("DRAWING CLEAN. Now open every page picture." if not self.warn else f"{len(self.warn)} to fix")
        return self.warn
