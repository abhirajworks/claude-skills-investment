"""Drawing kit for a content page made of 2 to 4 linked exhibits. page.py uses it. Your own drawings use it too.

All sizes are in inches on the 13.33 x 7.5 page. A Page has the colours of the look:
  p.main dark colour   p.lit the one bright colour (only for the point of the page)   p.mid p.soft p.pale greys   p.tint pale bright
Text: **two stars** make words bold. Text that does not fit its box is a fault, never a smaller font."""
import math
import os
import re
import sys

from lxml import etree
from PIL import Image
from pptx.chart.data import CategoryChartData
from pptx.dml.color import RGBColor
from pptx.enum.chart import XL_CHART_TYPE, XL_LABEL_POSITION, XL_TICK_LABEL_POSITION, XL_TICK_MARK
from pptx.enum.shapes import MSO_SHAPE
from pptx.enum.text import MSO_ANCHOR, PP_ALIGN
from pptx.oxml.ns import qn
from pptx.util import Inches, Pt

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import engine
import flow as F

IN = 914400
AL = dict(l=PP_ALIGN.LEFT, c=PP_ALIGN.CENTER, r=PP_ALIGN.RIGHT)
AN = dict(t=MSO_ANCHOR.TOP, m=MSO_ANCHOR.MIDDLE, b=MSO_ANCHOR.BOTTOM)


def mix(a, b, t):
    """Colour a moved t of the way to colour b."""
    return "".join(f"{round(int(a[i:i + 2], 16) * (1 - t) + int(b[i:i + 2], 16) * t):02X}" for i in (0, 2, 4))


def num(v, dec=None):
    """1234.5 -> '1,234.5'. Whole numbers show no point."""
    if dec is None:
        dec = 0 if abs(v - round(v)) < 1e-9 else 1
    s = f"{v:,.{dec}f}"
    return "0" if s in ("-0", "-0.0") else s


class Page:
    def __init__(self, s, k, name, lit=None, logos=None, base="."):
        self.s, self.k, self.name, self.logos, self.base, self.faults = s, k, name, logos or {}, base, []
        self.main, self.ink, self.grey, self.line = k["main"], k["ink"], k["grey"], k["line"]
        self.lit = lit or mix(k["main"], "FFFFFF", 0.35)
        self.mid, self.soft, self.pale = "5B6F80", "9AA9B5", "E3E8EC"
        self.tint = mix(self.lit, "FFFFFF", 0.72)
        # words in the bright colour need enough contrast on white
        self.lit_ink = self.lit
        while F.contrast(self._rgb(self.lit_ink), (255, 255, 255)) < 4.6:
            self.lit_ink = mix(self.lit_ink, "000000", 0.08)

    @staticmethod
    def _rgb(h):
        return tuple(int(h[i:i + 2], 16) for i in (0, 2, 4))

    def on(self, fill):
        """The word colour that reads on this fill."""
        w, d = F.contrast((255, 255, 255), self._rgb(fill)), F.contrast(self._rgb(self.ink), self._rgb(fill))
        return "FFFFFF" if w >= 4.5 or w > d else self.ink

    def fault(self, t):
        self.faults.append(t)

    # -------------------------------------------------------------- words
    def _runs(self, t):
        return [(x, i % 2 == 1) for i, x in enumerate(t.split("**")) if x]

    def wide(self, t, pt, bold=False, serif=False):
        f = self.k["title"] if serif else self.k["body"]
        return sum(F.width(x, f, pt, b or bold) for x, b in self._runs(t))

    def rows(self, t, pt, w, bold=False, serif=False):
        """How many lines the text takes in width w."""
        n, x = 1, 0
        f = self.k["title"] if serif else self.k["body"]
        for part, b in self._runs(t):
            for word in re.findall(r"[^ ]+ *| +", part):
                a = F.width(word.rstrip(), f, pt, b or bold)
                if x and x + a > w * 0.985:
                    n, x = n + 1, 0
                x += F.width(word, f, pt, b or bold)
        return n

    def high(self, t, pt, w, bold=False, serif=False):
        return self.rows(t, pt, w, bold, serif) * pt * 1.2 / 72

    def text(self, x, y, w, h, t, pt=12, c=None, bold=False, al="l", an="t", serif=False, name="Text", check=True):
        paras = t if isinstance(t, list) else str(t).split("\n")
        paras = [re.sub(r"\b(Rs|INR|USD) (?=[\d*])", "\\1\u00a0", z) for z in paras]
        if not bold and pt >= 11 and not str(paras[0]).startswith("Source"):
            from studio import strong
            paras = [strong(z) for z in paras]
        b = self.s.shapes.add_textbox(Inches(x), Inches(y), Inches(w), Inches(h))
        b.name, f = name, b.text_frame
        f.word_wrap = True
        f.margin_left = f.margin_right = f.margin_top = f.margin_bottom = 0
        f.vertical_anchor = AN[an]
        for i, z in enumerate(paras):
            q = f.paragraphs[0] if i == 0 else f.add_paragraph()
            q.alignment = AL[al]
            for part, st in self._runs(z):
                r = q.add_run()
                r.text = part
                r.font.name, r.font.size = self.k["title"] if serif else self.k["body"], Pt(pt)
                r.font.bold, r.font.color.rgb = bool(bold or st), RGBColor.from_string(c or self.ink)
        if check:
            need = sum(self.high(z, pt, w, bold, serif) for z in paras)
            if need > h + 0.06:
                self.fault(f"does not fit, needs {need:.2f} in and has {h:.2f}: {paras[0][:60]}")
            for word in " ".join(paras).replace("**", "").split():
                if F.width(word, self.k["title"] if serif else self.k["body"], pt, bold) > w + 0.02:
                    self.fault(f"the word '{word}' is wider than its box")
        return b

    def who(self, name, x, y, w, h, al="l", pt=13, c=None, bold=True):
        """A company as its logo when the plan has one ("logos": {name: file}), else its name."""
        f = self.logos.get(name)
        if not f:
            return self.text(x, y, w, h, name, pt, c or self.main, bold, al, "m", name="Name")
        f = os.path.join(self.base, f)
        iw, ih = Image.open(f).size
        z = min(w / iw, h / ih)
        a, b = iw * z, ih * z
        px = x + (0 if al == "l" else (w - a) / 2 if al == "c" else w - a)
        pic = self.s.shapes.add_picture(f, Inches(px), Inches(y + (h - b) / 2), Inches(a), Inches(b))
        pic.name = f"Logo {name}"
        pic._element.nvPicPr.cNvPr.set("descr", f"{name} logo")
        return pic

    # -------------------------------------------------------------- shapes
    def _dress(self, sh, fill, line, lw, dash=None):
        if fill:
            sh.fill.solid()
            sh.fill.fore_color.rgb = RGBColor.from_string(fill)
        else:
            sh.fill.background()
        if line:
            sh.line.color.rgb, sh.line.width = RGBColor.from_string(line), Pt(lw)
            if dash:
                ln = sh.line._get_or_add_ln()
                for e in ln.findall(qn("a:prstDash")):
                    ln.remove(e)
                e = etree.SubElement(ln, qn("a:prstDash"))
                e.set("val", dash)
        else:
            sh.line.fill.background()
        st = sh._element.find(qn("p:style"))
        if st is not None:                    # the theme style can carry a shadow
            sh._element.remove(st)
        return sh

    def box(self, x, y, w, h, fill=None, line=None, lw=0.75, dash=None, name="Block", kind=MSO_SHAPE.RECTANGLE):
        sh = self.s.shapes.add_shape(kind, Inches(x), Inches(y), Inches(max(w, 0.005)), Inches(max(h, 0.005)))
        sh.name = name
        return self._dress(sh, fill, line, lw, dash)

    def dot(self, cx, cy, r, fill="FFFFFF", line=None, lw=1.5, dash=None, name="Dot"):
        return self.box(cx - r, cy - r, 2 * r, 2 * r, fill, line, lw, dash, name, MSO_SHAPE.OVAL)

    def rule(self, x0, y0, x1, y1, c=None, w=0.75, dash=None, head=False, name="Line"):
        ln = self.s.shapes.add_connector(1, Inches(x0), Inches(y0), Inches(x1), Inches(y1))
        ln.name = name
        ln.line.color.rgb, ln.line.width = RGBColor.from_string(c or self.line), Pt(w)
        e = ln.line._get_or_add_ln()
        if dash:
            etree.SubElement(e, qn("a:prstDash")).set("val", dash)
        if head:
            etree.SubElement(e, qn("a:tailEnd")).set("type", "triangle")
        st = ln._element.find(qn("p:style"))
        if st is not None:
            ln._element.remove(st)
        return ln

    def shape(self, pts, fill=None, line=None, lw=0.75, dash=None, close=True, name="Shape"):
        b = self.s.shapes.build_freeform(int(pts[0][0] * IN), int(pts[0][1] * IN), scale=1.0)
        b.add_line_segments([(int(a * IN), int(c * IN)) for a, c in pts[1:]], close=close)
        sh = b.convert_to_shape()
        sh.name = name
        return self._dress(sh, fill, line, lw, dash)

    def path(self, pts, c=None, w=2, dash=None, name="Path"):
        sh = self.shape(pts, None, c or self.main, w, dash, close=False, name=name)
        ln = sh.line._get_or_add_ln()
        ln.set("cap", "flat" if dash else "rnd")
        etree.SubElement(ln, qn("a:round"))
        return sh

    def ribbon(self, x0, a0, a1, x1, b0, b1, fill, name="Flow band"):
        """A band from the height a0..a1 at x0 to b0..b1 at x1."""
        n = 24

        def f(t):
            return t * t * (3 - 2 * t)
        up = [(x0 + (x1 - x0) * i / n, a0 + (b0 - a0) * f(i / n)) for i in range(n + 1)]
        dn = [(x0 + (x1 - x0) * i / n, a1 + (b1 - a1) * f(i / n)) for i in range(n, -1, -1)]
        return self.shape(up + dn, fill, name=name)

    def icon(self, name, x, y, size, c=None, weight=1.5):
        """A line icon of presentation-slides."""
        d = os.path.join(engine.root(), "presentation-slides", "tool")
        if d not in sys.path:
            sys.path.append(d)
        import icons
        icons.icon(self.s, name, x, y, size, color=c or self.main, weight=weight)

    def number(self, cx, cy, t, r=0.15, fill=None):
        self.dot(cx, cy, r, fill or self.main, None, name="Number")
        self.text(cx - r, cy - r, 2 * r, 2 * r, str(t), 12, self.on(fill or self.main), True, "c", "m", name="Number", check=False)

    # -------------------------------------------------------------- native charts (the reader can open the numbers)
    def chart(self, kind, x, y, w, h, cats, series, colours, vmin, vmax, plot=(0, 0, 1, 1), gap=55, overlap=None):
        """A real PowerPoint chart with no furniture. The caller writes the labels, so they sit where they read best."""
        d = CategoryChartData()
        d.categories = cats
        for n, v in series:
            d.add_series(n, v)
        g = self.s.shapes.add_chart(getattr(XL_CHART_TYPE, kind), Inches(x), Inches(y), Inches(w), Inches(h), d)
        g.name = "Chart"
        ch = g.chart
        ch.has_legend = ch.has_title = False
        ch.font.name, ch.font.size = self.k["body"], Pt(12)
        va, ca = ch.value_axis, ch.category_axis
        va.minimum_scale, va.maximum_scale, va.visible, va.has_major_gridlines = vmin, vmax, False, False
        ca.has_major_gridlines, ca.major_tick_mark = False, XL_TICK_MARK.NONE
        ca.tick_label_position = XL_TICK_LABEL_POSITION.NONE
        ca.format.line.color.rgb = RGBColor.from_string(self.soft)
        pl = ch.plots[0]
        if "LINE" not in kind:
            pl.gap_width = gap
            if overlap is not None:
                pl.overlap = overlap
        for se, c in zip(pl.series, colours):
            if "LINE" in kind:
                se.smooth = False
                se.format.line.color.rgb, se.format.line.width = RGBColor.from_string(c), Pt(2.5)
                m = se._element.find(qn("c:marker"))
                if m is None:
                    m = etree.Element(qn("c:marker"))
                    pr = se._element.find(qn("c:spPr"))
                    pr.addnext(m)
                for z in list(m):
                    m.remove(z)
                etree.SubElement(m, qn("c:symbol")).set("val", "none")
            else:
                se.invert_if_negative = False
                se.format.fill.solid()
                se.format.fill.fore_color.rgb = RGBColor.from_string(c)
        pa = ch._chartSpace.find(".//" + qn("c:plotArea"))
        o = pa.find(qn("c:layout"))
        if o is not None:
            pa.remove(o)
        ns = 'xmlns:c="http://schemas.openxmlformats.org/drawingml/2006/chart"'
        pa.insert(0, etree.fromstring(
            f'<c:layout {ns}><c:manualLayout><c:layoutTarget val="inner"/><c:xMode val="edge"/><c:yMode val="edge"/>'
            + "".join(f'<c:{a} val="{v}"/>' for a, v in zip("xywh", plot)) + "</c:manualLayout></c:layout>"))
        return ch

    @staticmethod
    def paint_point(ch, series, point, c):
        f = ch.plots[0].series[series].points[point].format.fill
        f.solid()
        f.fore_color.rgb = RGBColor.from_string(c)
        for dp in ch._chartSpace.iter(qn("c:dPt")):        # else a negative column turns white
            e = dp.find(qn("c:invertIfNegative"))
            if e is None:
                e = etree.Element(qn("c:invertIfNegative"))
                dp.find(qn("c:idx")).addnext(e)
            e.set("val", "0")
