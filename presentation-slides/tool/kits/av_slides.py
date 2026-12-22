"""Helpers shared by the group C designs. A page stage that measures in points of a 1400 wide page (105 to the inch),
rich words, fading line icons, neutral name plates, number pins, rings, block meters, and the page looks."""
import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [os.path.dirname(HERE)]
from avkit import *  # noqa: E402,F401,F403
from avkit import WARN, title as _title  # noqa: E402
from icons import outlines  # noqa: E402
from logos import place  # noqa: E402
from lxml import etree  # noqa: E402
from pptx.dml.color import RGBColor  # noqa: E402
from pptx.enum.text import MSO_ANCHOR, PP_ALIGN  # noqa: E402
from pptx.oxml.ns import qn  # noqa: E402
from pptx.util import Inches, Pt  # noqa: E402

K = 105.0
DARK = "14171B"
CARD = "E3E9F2"                       # the flat pale card
BLUE = MID


# ---- words ---------------------------------------------------------------------------------------------
def _split(t):
    """'plain **bold** [[lit]] ^(1)^' into runs of (text, bold, lit, raised)."""
    out, b, a, u, cur, i = [], False, False, False, "", 0
    def push():
        nonlocal cur
        if cur:
            out.append((cur, b, a, u))
        cur = ""
    while i < len(t):
        if t.startswith("**", i):
            push(); b = not b; i += 2
        elif t.startswith("[[", i) or t.startswith("]]", i):
            push(); a = t[i] == "["; i += 2
        elif t[i] == "^":
            push(); u = not u; i += 1
        else:
            cur += t[i]; i += 1
    push()
    return out or [("", False, False, False)]


def _carry(t):
    """Bold that is opened on one line and closed on a later one is closed and opened again at every line end."""
    out, on = [], False
    for p in t.split("\n"):
        k = 3 if p.startswith("-- ") else 2 if p.startswith("- ") else 0
        q = p[:k] + ("**" if on else "") + p[k:]
        if p.count("**") % 2:
            on = not on
        out.append(q + ("**" if on else ""))
    return "\n".join(out)


def plain(t):
    return "".join(q[0] for q in _split(t))


def lines(t, pt, w, bold=False):
    """How many lines a marked-up paragraph takes in w inches."""
    x, n = 0.0, 1
    sp = width(" ", pt)
    toks = []
    for tx, b, _, u in _split(t):
        parts = tx.split(" ")
        for k, p in enumerate(parts):
            ww = width(p, pt * (.66 if u else 1), b or bold)
            if k == 0 and toks:
                toks[-1] += ww
            else:
                toks.append(ww)
    for ww in toks:
        if x and x + ww > w:
            n, x = n + 1, 0
        x += ww + sp
    return n


_T, _C, _A, _B = HUE["teal"], HUE["coral"], HUE["amber"], HUE["blue"]
VIVID = [(NAVY, _B[2]), (_B[1], _B[2]), (_T[0], _T[2]), ("595E65", "B4B7BB"), (_B[0], _B[1]), (_A[0], _A[2]), (_C[1], _C[2]), (_B[1], WHITE), (_T[1], _T[2]), (NAVY, "8D9197"), (_C[0], _C[2]), (STEEL, "A3B7CC")]


class Stage:
    """Draw on a slide in 1400 by 787.5 page points. Every method returns the shape."""
    vivid = False                                         # True: sample logo marks in four hues beside navy and grey

    def __init__(self, s):
        self.s = s

    def rect(self, x, y, w, h, **kw):
        return rect(self.s, x / K, y / K, w / K, h / K, **kw)

    def oval(self, x, y, w, h, **kw):
        return oval(self.s, x / K, y / K, w / K, h / K, **kw)

    def disc(self, cx, cy, r, **kw):
        return oval(self.s, (cx - r) / K, (cy - r) / K, 2 * r / K, 2 * r / K, **kw)

    def pill(self, x, y, w, h, r=10, **kw):
        return pill(self.s, x / K, y / K, w / K, h / K, r=min(.5, r / min(w, h)), **kw)

    def poly(self, pts, close=True, **kw):
        return poly(self.s, [(x / K, y / K) for x, y in pts], close=close, **kw)

    def multi(self, runs, close=True, **kw):
        return multi(self.s, [[(x / K, y / K) for x, y in r] for r in runs], close=close, **kw)

    def line(self, x0, y0, x1, y1, color, w=1.0, **kw):
        return line(self.s, x0 / K, y0 / K, x1 / K, y1 / K, color, w, **kw)

    def frame(self, x, y, w, h, r=20, corners="tl tr br bl", **kw):
        """A box with only the named corners round. r may be a dict per corner."""
        cs, pts = corners.split(), []
        for q, sx, sy, a in (("tl", 0, 0, 180), ("tr", 1, 0, 270), ("br", 1, 1, 0), ("bl", 0, 1, 90)):
            rr = r.get(q, 0) if isinstance(r, dict) else (r if q in cs else 0)
            cx, cy = x + (w - rr if sx else rr), y + (h - rr if sy else rr)
            pts += arc(cx, cy, rr, a, a + 90, 12) if rr else [(x + w * sx, y + h * sy)]
        return self.poly(pts, **kw)

    def text(self, x, y, w, h, t, pt=12, color=INK, bold=False, align="l", anchor="t", font=FONT, gap=1.0, after=0,
             lit=MID, mark="\u25AA", mark_color=None, ind=13, italic=False, name="Text", check=True, up=False):
        """Words in a box. '**' bold, '[[ ]]' lit colour, '^ ^' raised. A line that starts '- ' gets a hanging mark,
        '-- ' a second level one. Prints a FIT line when they do not fit."""
        tb = self.s.shapes.add_textbox(Inches(x / K), Inches(y / K), Inches(w / K), Inches(h / K))
        tf = tb.text_frame
        tf.word_wrap = True
        tf.margin_left = tf.margin_right = tf.margin_top = tf.margin_bottom = 0
        tf.vertical_anchor = {"t": MSO_ANCHOR.TOP, "m": MSO_ANCHOR.MIDDLE, "b": MSO_ANCHOR.BOTTOM}[anchor]
        need, paras = 0, _carry(str(t)).split("\n")
        for k, para in enumerate(paras):
            p = tf.paragraphs[0] if k == 0 else tf.add_paragraph()
            p.alignment = {"l": PP_ALIGN.LEFT, "c": PP_ALIGN.CENTER, "r": PP_ALIGN.RIGHT}[align]
            p.line_spacing = gap
            if after and k < len(paras) - 1:
                p.space_after = Pt(after)
            lvl = 2 if para.startswith("-- ") else 1 if para.startswith("- ") else 0
            para = para[lvl + 1:] if lvl else para
            if lvl:
                pp = p._p.get_or_add_pPr()
                pp.set("marL", str(Inches(ind * lvl / K)))
                pp.set("indent", str(-Inches(ind / K)))
                c = pp.makeelement(qn("a:buClr"), {})
                c.append(c.makeelement(qn("a:srgbClr"), {"val": mark_color or color}))
                pp.append(c)
                f = pp.makeelement(qn("a:buFont"), {"typeface": "Arial"})
                pp.append(f)
                pp.append(pp.makeelement(qn("a:buChar"), {"char": mark if lvl == 1 else "\u25CB"}))
            bits = []
            for tx, b, a, u in _split(para):              # '\v' is a line break inside a paragraph
                for j, piece in enumerate(tx.split("\v")):
                    if j:
                        bits.append(None)
                    if piece:
                        bits.append((piece, b, a, u))
            for bit in bits or [("", False, False, False)]:
                if bit is None:
                    p.add_line_break()
                    continue
                tx, b, a, u = bit
                r = p.add_run()
                r.text = tx
                r.font.size, r.font.bold, r.font.name = Pt(pt), bool(bold or b), font
                if italic:
                    r.font.italic = True
                r.font.color.rgb = RGBColor.from_string(lit if a else color)
                if u:
                    r._r.get_or_add_rPr().set("baseline", "30000")
            need += lines(para, pt, (w - ind * lvl) / K, bold) * pt * 1.2 * gap / 72 * K + (after / 72 * K if k < len(paras) - 1 else 0)
        if up:                                        # words that read upward
            tb._element.txBody.find(qn("a:bodyPr")).set("vert", "vert270")
            check = False
        if check and need > h + 4:
            WARN.append(f"FIT '{name}': needs {need:.0f}, has {h:.0f} (w {w:.0f}, {pt} pt): {plain(str(t))[:60]}")
        tb.name = name
        return tb

    def height(self, t, pt, w, gap=1.0, after=0, ind=13, bold=False):
        """Page points the words need."""
        ps = str(t).split("\n")
        n = 0
        for para in ps:
            lvl = 2 if para.startswith("-- ") else 1 if para.startswith("- ") else 0
            n += lines(para[lvl + 1:] if lvl else para, pt, (w - ind * lvl) / K, bold) * pt * 1.2 * gap / 72 * K
        return n + after / 72 * K * (len(ps) - 1)

    def icon(self, what, x, y, size, color=NAVY, lw=1.25, ang=315, name=None):
        """A line icon in one shape. what: an icon name, a list of (name, x, y, scale) parts in a unit box, or raw runs
        ('runs', [...]). color: a hex, or two hexes for a fade along the lines."""
        if isinstance(what, str) and "+" in what:                 # 'shield+coins': a main icon with a small one in front of its corner
            a, b = what.split("+")
            what = [(a, -.02, -.02, .86), ("clear", .77, .77, .30), (b, .54, .54, .46)]
        parts = [(what, 0, 0, 1)] if isinstance(what, str) and what not in COMBO else COMBO.get(what) if isinstance(what, str) else what
        runs = []
        for q in parts:
            if q[0] in ("clear", "clearbox"):         # rub out what is already drawn there, so a part can stand in front
                runs = _rub(runs, q[0], [x + q[1] * size, y + q[2] * size, *([q[3] * size] if q[0] == "clear" else [x + q[3] * size, y + q[4] * size])])
            elif q[0] == "runs":
                runs += [[(x + a * size, y + b * size) for a, b in r] for r in q[1]]
            else:
                n, dx, dy, sc = q
                for r in outlines(n):
                    pts = [(x + (dx + a / 24 * sc) * size, y + (dy + b / 24 * sc) * size) for a, b in r]
                    pts = [p for i, p in enumerate(pts) if i == 0 or p != pts[i - 1]]
                    if len(pts) < 2 or max(abs(p[0] - pts[0][0]) + abs(p[1] - pts[0][1]) for p in pts) < .4:
                        pts = [pts[0], (pts[0][0] + .5, pts[0][1])]
                    runs.append(pts)
        flat = color if isinstance(color, str) else color[0]
        sh = self.multi(runs, close=False, line=flat, lw=lw, name=name or f"Icon {what if isinstance(what, str) else what[0][0]}")
        if not isinstance(color, str):
            fade_line(sh, color, ang)
        sh._element.spPr.find(qn("a:ln")).set("cap", "rnd")
        return sh

    def tri(self, cx, cy, r, deg, color=NAVY, name="Pointer", long=False):
        """A small solid triangle that points toward deg (0 right, 90 down)."""
        a = math.radians(deg)
        c, z = math.cos(a), math.sin(a)
        P = [(r * 1.3, 0), (-r * .62, -r * .60), (-r * .62, r * .60)] if long else [(r * 1.1, 0), (-r * .52, -r * .74), (-r * .52, r * .74)]
        return self.poly([(cx + p * c - q * z, cy + p * z + q * c) for p, q in P], fill=color, name=name)

    def check(self, cx, cy, size, color=MID, lw=4.0, disc=True, name="Tick"):
        """A tick that breaks out of a white disc."""
        if disc:
            self.disc(cx, cy, size, fill=WHITE, name=name + " disc")
        sh = self.poly([(cx - size * .52, cy - size * .02), (cx - size * .10, cy + size * .44), (cx + size * 1.0, cy - size * .92)],
                       close=False, line=color, lw=lw, name=name)
        sh._element.spPr.find(qn("a:ln")).set("cap", "rnd")
        return sh

    # ---- a neutral mark and name, where a page shows a logo ----------------------------------------
    def logo(self, x, y, w, h, text, k=0, color=None, align="c", pt=None, mark=True, stack=False, ms=None, caps=True, note="", ground="FFFFFF"):
        """The real logo of the firm when the deck has one on file (see logos.py), else a made-up mark with a neutral name, centred in
        the box. k picks the mark, the tone and the letter style. ground: the colour behind the plate."""
        nw = width(note, (pt or 12) * .7) * K + 2 if note else 0
        if place(self.s, text, x / K, y / K, (w - nw) / K, h / K, align, ground):
            if note:
                self.text(x + w - nw, y, nw + 4, h * .6, note, (pt or 12) * .7, color or NAVY, anchor="m", name="Name note", check=False)
            return w
        tone = color or (NAVY, MID, STEEL, "595E65", "1E426A", "6E8DAE")[k % 6]
        two = (SKY, "8FAED2", "A3B7CC", "B4B7BB", MID, "CFDAE5")[k % 6]
        if self.vivid and color is None:                  # a wall of logos is colourful, so its sample marks are too
            tone, two = VIVID[k % 12]
        bold = k % 3 != 1
        t = text.upper() if caps and k % 4 == 2 else text
        m = ms or (min(h, 26) if not stack else h * .5)
        pt = pt or (12 if h >= 22 else 11)
        while pt > 9.5 and width(t, pt, bold) * K + (0 if stack or not mark else m + 5) > w:
            pt -= .5
        if text.strip() == "":
            self._mark(x + (w - m) / 2, y + (h - m) / 2, m, k, tone, two)
            return
        tw = width(t, pt, bold) * K * 1.05 + 2 + (width(note, pt * .7, bold) * K if note else 0)
        t = f"{t}^{note}^" if note else t
        if stack:
            self._mark(x + (w - m) / 2, y, m, k, tone, two)
            self.text(x, y + m, w, h - m, t, pt, tone, bold, "c", "m", name="Name plate", check=False)
            return
        tot = tw + (m + 5 if mark else 0)
        x0 = x + {"c": (w - tot) / 2, "l": 0, "r": w - tot}[align]
        if tot > w + 6:
            WARN.append(f"FIT name plate too long ({tot:.0f} in {w:.0f}): {text}")
        if mark:
            self._mark(x0, y + (h - m) / 2, m, k, tone, two)
        self.text(x0 + (m + 5 if mark else 0), y, tw + 6, h, t, pt, tone, bold, "l", "m", name="Name plate", check=False)
        return tot

    def plate_w(self, text, k, pt, ms):
        """The width a name plate takes in one row."""
        return ms + 5 + width(text, pt, k % 3 != 1) * K * 1.05 + 2

    def deal(self, x, y, a, b, ka, kb, pt=11, ms=20, align="l", color=MID, gap=7, aw=24, note=""):
        """Two name plates joined by an arrow, on the middle line y. x is the left edge, or the right edge with align 'r'."""
        wa, wb = ((ms + 5 + width(t, pt, k % 3 != 1) * K * 1.05 + 2) for t, k in ((a, ka), (b, kb)))
        wb += width(note, pt * .7, kb % 3 != 1) * K if note else 0
        tot = wa + wb + aw + 2 * gap
        x0 = x if align == "l" else x - tot
        self.logo(x0, y - 14, wa + 1, 28, a, ka, align="l", pt=pt, ms=ms, caps=False)
        end = x0 + ms + 5 + width(a, pt, ka % 3 != 1) * K         # centred between the real end of the first name and the second mark
        self.icon("arrow-right", (end + x0 + wa + aw + 2 * gap) / 2 - 13, y - 13, 26, color, 2.0, name="Deal arrow")
        self.logo(x0 + wa + aw + 2 * gap, y - 14, wb + 1, 28, b, kb, align="l", pt=pt, ms=ms, caps=False, note=note)
        return x0, x0 + tot

    def _mark(self, x, y, m, k, a, b):
        k = k % 12
        nm = "Name mark"
        P = lambda q: [(x + u * m, y + v * m) for u, v in q]  # noqa: E731
        if k == 0:
            self.disc(x + m / 2, y + m / 2, m * .40, line=a, lw=m * .15 * 72 / K, name=nm)
            self.disc(x + m * .5, y + m * .5, m * .14, fill=b, name=nm)
        elif k == 1:
            self.multi([P([(.08 + i * .3, 1 - hh), (.30 + i * .3, 1 - hh), (.30 + i * .3, .94), (.08 + i * .3, .94)]) for i, hh in enumerate((.45, .70, .95))],
                       fill=[(0, b), (100, a)], ang=0, name=nm)
        elif k == 2:
            self.poly(P([(.5, .02), (.94, .26), (.94, .74), (.5, .98), (.06, .74), (.06, .26)]), fill=a, name=nm)
            self.poly(P([(.5, .28), (.72, .40), (.72, .62), (.5, .74), (.28, .62), (.28, .40)]), fill=WHITE, name=nm)
        elif k == 3:
            self.disc(x + m * .36, y + m * .5, m * .33, fill=a, name=nm)
            self.disc(x + m * .66, y + m * .5, m * .33, fill=b, alpha=80, name=nm)
        elif k == 4:
            self.poly(P([(.5, .02), (.98, .5), (.5, .5)]), fill=a, name=nm)
            self.poly(P([(.5, .02), (.5, .5), (.02, .5)]), fill=b, name=nm)
            self.poly(P([(.02, .5), (.5, .5), (.5, .98)]), fill=a, name=nm)
            self.poly(P([(.5, .5), (.98, .5), (.5, .98)]), fill=b, name=nm)
        elif k == 5:
            self.poly(P([(.02, .92), (.38, .14), (.56, .52), (.70, .34), (.98, .92)]), fill=[(0, a), (100, b)], ang=0, name=nm)
        elif k == 6:
            self.multi([[(x + m * (.5 + r * math.cos(t)), y + m * (.5 + r * math.sin(t))) for r, t in
                         ((.18, i * math.pi / 4 - .28), (.48, i * math.pi / 4 - .16), (.48, i * math.pi / 4 + .16), (.18, i * math.pi / 4 + .28))] for i in range(8)],
                       fill=a, name=nm)
        elif k == 7:
            self.pill(x + m * .04, y + m * .04, m * .92, m * .92, r=m * .22, fill=a, name=nm)
            self.multi([P([(.24, .70), (.42, .28), (.56, .28), (.38, .70)]), P([(.48, .70), (.66, .28), (.80, .28), (.62, .70)])], fill=WHITE, name=nm)
        elif k == 8:
            for i, (r, c) in enumerate(((.48, a), (.34, b), (.20, a))):
                self.poly([(x + m * .5, y + m * .82)] + [(x + m * .5 + 1.02 * m * r * math.cos(t), y + m * .82 + 1.5 * m * r * math.sin(t)) for t in
                           [math.pi + math.pi * j / 16 for j in range(17)]], fill=c, name=nm)
        elif k == 9:
            self.poly(P([(.06, .06), (.94, .06), (.94, .36), (.36, .36), (.36, .94), (.06, .94)]), fill=a, name=nm)
            self.poly(P([(.50, .50), (.94, .50), (.94, .94), (.50, .94)]), fill=b, name=nm)
        elif k == 10:
            self.multi([[(x + m * u + m * .11 * math.cos(t), y + m * v + m * .11 * math.sin(t)) for t in [2 * math.pi * j / 12 for j in range(12)]]
                        for u in (.18, .5, .82) for v in (.18, .5, .82) if (u, v) != (.82, .82)], fill=a, name=nm)
        else:
            self.poly(P([(.5, .02), (.90, .20), (.82, .70), (.5, .98), (.18, .70), (.10, .20)]), fill=[(0, a), (50, a), (50, b), (100, b)], ang=0, name=nm)


# ---- icons made of parts (unit box) ---------------------------------------------------------------------
def _ring(cx, cy, r, a0, a1, head=0):
    p = arc(cx, cy, r, a0, a1, 14)
    out = [p]
    if head:
        (x0, y0), (x1, y1) = p[-2], p[-1]
        t = math.atan2(y1 - y0, x1 - x0)
        out.append([(x1 - head * math.cos(t - .55), y1 - head * math.sin(t - .55)), (x1, y1),
                    (x1 - head * math.cos(t + .55), y1 - head * math.sin(t + .55))])
    return out


def _rub(runs, kind, m):
    """Cut the part of every run that lies in a circle (cx, cy, r) or a box (x0, y0, x1, y1)."""
    def inside(p):
        if kind == "clear":
            return math.hypot(p[0] - m[0], p[1] - m[1]) < m[2]
        return m[0] < p[0] < m[2] and m[1] < p[1] < m[3]
    out = []
    for r in runs:
        fine = [r[0]]
        for a, b in zip(r[:-1], r[1:]):
            n = max(1, int(math.hypot(b[0] - a[0], b[1] - a[1]) / 1.2))
            fine += [(a[0] + (b[0] - a[0]) * i / n, a[1] + (b[1] - a[1]) * i / n) for i in range(1, n + 1)]
        if not any(inside(p) for p in fine):
            out.append(r)
            continue
        cur = []
        for p in fine:
            if inside(p):
                if len(cur) > 2:
                    out.append(cur)
                cur = []
            else:
                cur.append(p)
        if len(cur) > 2:
            out.append(cur)
    return out


def _ell(cx, cy, rx, ry, a0=0, a1=360, n=24):
    return [(cx + rx * math.cos(math.radians(a0 + (a1 - a0) * i / n)), cy + ry * math.sin(math.radians(a0 + (a1 - a0) * i / n))) for i in range(n + 1)]


def _coins(cx, top, rx, n, dh=.085):
    """A stack of n coins seen from a little above."""
    ry = rx * .34
    out = [_ell(cx, top, rx, ry)]
    for i in range(1, n + 1):
        y = top + dh * i
        out.append([(cx - rx, y - dh)] + _ell(cx, y, rx, ry, 180, 0, 16) + [(cx + rx, y - dh)])
    return out


def _capsule(p0, p1, r, n=8):
    """The outline of a round ended strip."""
    a = math.degrees(math.atan2(p1[1] - p0[1], p1[0] - p0[0]))
    q = arc(p1[0], p1[1], r, a - 90, a + 90, n) + arc(p0[0], p0[1], r, a + 90, a + 270, n)
    return q + q[:1]


def _person(x, y, h):
    """A standing figure in a jacket with arms folded, as icon parts. x: the middle line, y: the top, h: the height."""
    P = lambda *q: [(x + (a - .3) * h, y + b * h) for a, b in q]  # noqa: E731
    parts = [("runs", [_ell(x, y + .115 * h, .095 * h, .112 * h), P((.23, .265), (.12, .31), (.085, .42), (.045, .60)), P((.37, .265), (.48, .31), (.515, .42), (.555, .60)),
                       P((.23, .265), (.30, .40), (.37, .265)), P((.30, .30), (.30, .44)), P((.15, .66), (.15, 1.0)), P((.45, .66), (.45, 1.0)), P((.15, .665), (.45, .665)), P((.30, .80), (.30, 1.0))])]
    (bx, by), (cx, cy) = P((.515, .60), (.19, .475))
    (ax, ay), (ex, ey) = P((.085, .60), (.41, .475))
    r = .042 * h
    rub = lambda p, q: [("clear", p[0] + (q[0] - p[0]) * k / 9, p[1] + (q[1] - p[1]) * k / 9, r) for k in range(10)]  # noqa: E731
    return parts + rub((bx, by), (cx, cy)) + [("runs", [_capsule((bx, by), (cx, cy), r)])] + rub((ax, ay), (ex, ey)) + [("runs", [_capsule((ax, ay), (ex, ey), r)])]


def _bulb(cx, cy, r):
    """A lamp with a filament, a base and seven rays."""
    k = r * .42
    out = [arc(cx, cy, r, 128, 412, 26), [(cx - k * 1.45, cy + r * .80), (cx - k * 1.1, cy + r * 1.35), (cx + k * 1.1, cy + r * 1.35), (cx + k * 1.45, cy + r * .80)],
           [(cx - k, cy + r * 1.62), (cx + k, cy + r * 1.62)], [(cx - k * .55, cy + r * 1.88), (cx + k * .55, cy + r * 1.88)],
           [(cx - k * .55, cy + r * 1.30), (cx - k * .9, cy), (cx, cy + r * .22), (cx + k * .9, cy), (cx + k * .55, cy + r * 1.30)]]
    for a in (180, 212, 241, 270, 299, 328, 360):
        q = math.radians(a)
        out.append([(cx + r * 1.38 * math.cos(q), cy + r * 1.38 * math.sin(q)), (cx + r * 1.80 * math.cos(q), cy + r * 1.80 * math.sin(q))])
    return out


def _bust(cx, top, r):
    """A head and shoulders."""
    return [_ell(cx, top + r * .62, r * .60, r * .62), arc(cx, top + r * 2.62, r * 1.12, 180, 360, 14)]


def _block_arrow(cx, top, foot, w=.055, h=.17, k=.125):
    """An outlined arrow that points up, open at the foot."""
    return [(cx - w, foot), (cx - w, top + h), (cx - k, top + h), (cx, top), (cx + k, top + h), (cx + w, top + h), (cx + w, foot)]


def _big_arrow(x, y, n, w=.055):
    """An outlined arrow that climbs to the right and ends at x, y. n: its length."""
    d, h = n * .7071, .17
    a, b = (x - d, y + d), (x, y)
    q = w * .7071
    return [(a[0] - q, a[1] - q), (x - h - q + .02, y + h - q + .02), (x - h - .075, y + .035 + .01), (x, y), (x - .035 - .01, y + h + .075),
            (x - h + q + .02, y + h + q + .02), (a[0] + q, a[1] + q)]


COMBO = {
    "arrows-climb": [("runs", [_big_arrow(.95, .0, .60)]), ("clear", .42, .30, .22), ("runs", [_big_arrow(.56, .15, .78), _big_arrow(1.0, .30, 1.0)])],
    "leader": _person(.27, .0, 1.0) + [("runs", [
        [(.64, .28), (.79, .10)], [(.67, .08), (.80, .08), (.80, .22)], [(.75, .42), (1.0, .14)], [(.88, .12), (1.02, .12), (1.02, .27)],
        [(.70, .66), (.81, .53), (.86, .59), (1.04, .40)], [(.92, .38), (1.06, .38), (1.06, .53)]])],
    "cycle": [("runs", _bulb(.50, .115, .105)), ("briefcase", -.05, .56, .37), ("settings", .68, .55, .39), ("circle-dollar-sign", .355, .40, .29),
              ("runs", _ring(.50, .54, .43, 228, 184, .075) + _ring(.50, .54, .43, 122, 58, .075) + _ring(.50, .54, .43, -4, -48, .075))],
    "world": [("globe", .16, .10, .68), ("shopping-bag", -.02, -.02, .27), ("runs", [
        [(.64, 1.0), (.64, .80), (.72, .80), (.72, 1.0), (.64, 1.0)], [(.77, 1.0), (.77, .69), (.85, .69), (.85, 1.0), (.77, 1.0)],
        [(.90, 1.0), (.90, .56), (.98, .56), (.98, 1.0), (.90, 1.0)]]), ("badge-dollar-sign", -.02, .72, .30)],
    "coin-rise": [("runs", [_block_arrow(.09, .20, .95), _block_arrow(.40, .02, .58)]),
                  ("percent", .64, -.03, .30), ("clearbox", .56, .33, .98, .44), ("runs", _coins(.77, .40, .20, 6, .093)), ("clear", .43, .60, .225),
                  ("clearbox", .22, .60, .64, 1.1), ("runs", _coins(.43, .80, .205, 2, .085)[1:]), ("circle-dollar-sign", .185, .355, .49)],
    "hand-coin": [("circle-dollar-sign", .30, .06, .46), ("hand-helping", .02, .235, .86), ("runs", [
        [(.53, .06), (.53, -.08)], [(.47, -.02), (.53, -.08), (.59, -.02)], [(.34, .13), (.24, .01)], [(.23, .10), (.24, .01), (.33, .02)],
        [(.72, .13), (.82, .01)], [(.73, .02), (.82, .01), (.83, .10)]])],
    "cash-hand": [("runs", [[(.02, .06), (.56, .06), (.56, .36), (.02, .36), (.02, .06)], _ell(.29, .21, .075, .085), [(.09, .13), (.09, .131)], [(.49, .29), (.49, .291)],
                            [(.02, .42), (.52, .42)], [(.06, .48), (.50, .48)]]), ("runs", _coins(.79, .08, .17, 5, .088)), ("hand-helping", .02, .33, .92)],
    "three-people": [("badge-plus", .33, -.07, .34), ("runs", _bust(.17, .36, .145) + _bust(.83, .36, .145)), ("clear", .50, .52, .13), ("clearbox", .28, .62, .72, 1.02),
                     ("runs", _bust(.50, .37, .19) + [[(.0, .895), (1.0, .895)]])],
    "phone-app": [("runs", [[(.24, .0), (.76, .0), (.82, .06), (.82, .94), (.76, 1.0), (.24, 1.0), (.18, .94), (.18, .06), (.24, .0)], [(.18, .13), (.82, .13)], [(.18, .85), (.82, .85)],
                            [(.46, .925), (.54, .925)], [(.44, .065), (.56, .065)], [(.29, .23), (.45, .23), (.45, .39), (.29, .39), (.29, .23)], [(.54, .27), (.72, .27)], [(.54, .36), (.66, .36)],
                            [(.30, .56), (.40, .66), (.58, .48)], [(.30, .76), (.72, .76)]])],
    "plan-size": [("runs", [[(.0, .0), (.68, .0), (.68, .68), (.0, .68), (.0, .0)], [(.09, .09), (.59, .09), (.59, .59), (.09, .59), (.09, .09)],
                            [(.09, .09), (.59, .59)], [(.59, .09), (.09, .59)], [(.82, .0), (.98, .0)], [(.82, .68), (.98, .68)], [(.90, .06), (.90, .62)],
                            [(.85, .12), (.90, .06), (.95, .12)], [(.85, .56), (.90, .62), (.95, .56)], [(.0, .82), (.0, .98)], [(.68, .82), (.68, .98)],
                            [(.06, .90), (.62, .90)], [(.12, .85), (.06, .90), (.12, .95)], [(.56, .85), (.62, .90), (.56, .95)]])],
    "team-gear": [("settings", .10, .20, .80), ("clearbox", -.1, -.1, 1.1, .555), ("runs", _bust(.17, .16, .148) + _bust(.83, .16, .148)), ("clear", .5, .30, .16),
                  ("runs", _bust(.50, .02, .175)), ("runs", [arc(.5, .56, .16, 12, 168, 12)])],
    "scale-pay": [("circle-dollar-sign", .30, .14, .40), ("user-round", -.02, .26, .32), ("user-round", .70, .26, .32), ("runs", [
        [(.0, .68), (1.0, .68)], [(.40, .90), (.50, .72), (.60, .90), (.40, .90)]] + _ring(.5, .42, .42, 205, 335))],
    "grow-coin": [("circle-dollar-sign", .02, .48, .36), ("runs", [[(.0, .94), (1.0, .94)], [(.48, .86), (.48, .62)], [(.66, .86), (.66, .50)], [(.84, .86), (.84, .36)],
                  [(.42, .40), (.62, .34), (.80, .12)], [(.67, .10), (.81, .11), (.82, .25)], [(.20, .50), (.20, .30)], [(.20, .34), (.06, .28), (.03, .12), (.18, .18), (.20, .34)],
                  [(.20, .34), (.22, .16), (.38, .10), (.36, .26), (.20, .34)]])],
    "laser": [("runs", [[(.30, .0), (.70, .0), (.70, .17), (.30, .17), (.30, .0)], [(.37, .17), (.43, .31), (.57, .31), (.63, .17)], [(.38, .085), (.62, .085)],
                        [(.50, .37), (.50, .43)], [(.50, .49), (.50, .55)], [(.50, .61), (.50, .66)], [(.34, .52), (.41, .60)], [(.66, .52), (.59, .60)],
                        _ell(.50, .76, .46, .135), _ell(.50, .755, .20, .055), [(.04, .76), (.04, .85)] + _ell(.50, .85, .46, .135, 180, 0, 18) + [(.96, .76)]])],
    "tag-wave": [("runs", [[(.06, .34), (.58, .34), (.64, .40), (.64, .94), (.58, 1.0), (.06, 1.0), (.0, .94), (.0, .40), (.06, .34)], [(.12, .46), (.52, .46), (.52, .88), (.12, .88), (.12, .56), (.42, .56), (.42, .78), (.22, .78), (.22, .67)],
                           arc(.62, .34, .16, 285, 345, 8), arc(.62, .34, .27, 280, 350, 10), arc(.62, .34, .38, 278, 352, 12)])],
    "cash-cycle": [("dollar-sign", .37, .465, .26), ("runs", [[(.565, .355)] + [(.5 + .245 * math.cos(math.radians(a)), .59 + .235 * math.sin(math.radians(a))) for a in range(-62, 243, 8)] + [(.435, .355)], [(.42, .355), (.58, .355)], [(.43, .355), (.44, .295), (.375, .18), (.45, .205), (.5, .175), (.55, .205), (.625, .18), (.56, .295), (.57, .355)], [(.44, .295), (.56, .295)]] + _ring(.5, .5, .52, 150, 262, .10) + _ring(.5, .5, .52, 330, 442, .10))],
}


def fade_line(sh, colors, ang=315):
    """Turn the solid line of a shape into a fade between two hexes (or stops of (position, hex, alpha))."""
    ln = sh._element.spPr.find(qn("a:ln"))
    old = ln.find(qn("a:solidFill"))
    if old is not None:
        ln.remove(old)
    g = ln.makeelement(qn("a:gradFill"), {"rotWithShape": "1"})
    gl = etree.SubElement(g, qn("a:gsLst"))
    st = colors if isinstance(colors[0], (tuple, list)) else [(0, colors[0]), (100, colors[1])]
    for q in st:
        e = etree.SubElement(gl, qn("a:gs"), pos=str(int(q[0] * 1000)))
        c = etree.SubElement(e, qn("a:srgbClr"), val=q[1])
        if len(q) > 2:
            etree.SubElement(c, qn("a:alpha"), val=str(int(q[2] * 1000)))
    etree.SubElement(g, qn("a:lin"), ang=str(int(ang * 60000)), scaled="0")
    ln.insert(0, g)
    return sh


# ---- small parts ----------------------------------------------------------------------------------------
def ring_icon(g, cx, cy, r, what, a=NAVY, b=SKY, lw=3.0, size=1.46, ilw=1.4, fill=WHITE, ang=45, icolor=None):
    """An icon in a ring; ring and icon fade from a to b."""
    o = g.disc(cx, cy, r, fill=fill, line=a, lw=lw, name="Icon ring")
    fade_line(o, [a, b], ang)
    z = r * size * (.90 if "+" in what else 1)
    g.icon(what, cx - z / 2, cy - z / 2, z, icolor or [a, mix(a, b, .45)], ilw, ang)
    return o


def harvey(g, cx, cy, r, q, color=NAVY, lw=1.0, name="Harvey ball"):
    """q quarters filled, 0 to 4."""
    g.disc(cx, cy, r, fill=color if q >= 4 else WHITE, line=color, lw=lw, name=name)
    if 0 < q < 4:
        g.poly([(cx, cy)] + arc(cx, cy, r, -90, -90 + 90 * q, 10 * q), fill=color, name=name + " fill")


def donut(g, cx, cy, r, share, color=NAVY, rest=FOG, t=.30, name="Donut"):
    """A ring with one lit share (0 to 1), clockwise from the top."""
    def seg(a0, a1, f, nm):
        n = max(4, int((a1 - a0) / 6))
        g.poly(arc(cx, cy, r, a0, a1, n) + arc(cx, cy, r * (1 - t), a1, a0, n), fill=f, name=nm)
    if share < 1:
        seg(-90 + 360 * share, 270, rest, name + " rest")
    if share > 0:
        seg(-90, -90 + min(359.9, 360 * share), color, name + " lit")


def blocks(g, x, y, n, of=5, w=16, h=9, gap=3, color=NAVY, rest=FOG, name="Block meter"):
    lit = [[(x + i * (w + gap), y), (x + i * (w + gap) + w, y), (x + i * (w + gap) + w, y + h), (x + i * (w + gap), y + h)] for i in range(of)]
    if n:
        g.multi(lit[:n], fill=color, name=name + " lit")
    if n < of:
        g.multi(lit[n:], fill=rest, name=name + " rest")


def pin(g, cx, cy, r, text, a=NAVY, b=MID, pt=18, name="Pin"):
    """A map pin with a number in its white eye. cy is the centre of the eye."""
    pts = arc(cx, cy, r, 150, 390, 26) + [(cx + r * .16, cy + r * 1.60), (cx + r * .07, cy + r * 1.70), (cx - r * .07, cy + r * 1.70), (cx - r * .16, cy + r * 1.60)]
    g.poly(pts, fill=[(0, a), (100, b)], ang=90, name=name)
    g.disc(cx, cy, r * .74, fill=WHITE, name=name + " eye")
    g.text(cx - r, cy - r, 2 * r, 2 * r, text, pt, a, True, "c", "m", name=name + " number")


# ---- the page looks --------------------------------------------------------------------------------------
def page_tab(g, c, icon_name="building-2", no=1, side="r", tab=NAVY, sub_color=MID):
    """The tab page: a dark icon tab, a bold title, a lit subtitle, and a page tab at the foot, left or right."""
    s = g.s
    g.rect(62, 0, 63.5, 108, fill=tab, name="Section tab")
    g.disc(93.7, 78, 25, line=WHITE, lw=1.1, name="Section tab ring")
    g.icon(icon_name, 75.7, 60, 36, WHITE, 1.15)
    _title(s, c["title"], 137.5 / K, 44 / K, 1180 / K, 42 / K, 26, DARK, True, FONT)
    if c.get("sub"):
        g.text(137.5, 90, 1180, 26, c["sub"], 15, sub_color, True, name="Subtitle")
    src = c.get("source", "")
    if side == "l":
        g.rect(62, 746, 21, 42, fill=tab, name="Page tab")
        g.text(62, 751, 21, 16, str(no), 8, WHITE, align="c", anchor="m", name="Page number")
        g.text(93, 743, 900, 40, src, 8, INK, italic=True, name="Source line")
        _report(g, c, 1338)
    else:
        g.rect(1317, 746, 21, 42, fill=tab, name="Page tab")
        g.text(1317, 751, 21, 16, str(no), 8, WHITE, align="c", anchor="m", name="Page number")
        g.text(62, 743, 960, 40, src, 8, INK, italic=True, name="Source line")
        _report(g, c, 1308)


def _report(g, c, x1):
    g.text(x1 - 330, 750, 330, 18, c.get("report", "Report Name [[|]] Month Year"), 9.5, "5E636A", align="r", anchor="m", name="Report name")


def panel_open(g, x, y, x1, y1, r=34, color="A9B0B9", lw=2.0):
    """The open frame: a line down the left, a round corner, a foot line that melts away to the right."""
    return open_panel(g.s, x / K, y / K, (x1 - x) / K, (y1 - y) / K, color=color, lw=lw, r=r / K)


def skyline(g):
    """A small made-up city at the foot of the page, right side."""
    base = 777
    o = 15                                         # the tower and the sun stand clear of a card that ends near x 1335
    g.disc(1338 + o, 700, 12.5, fill=SKY, name="City sun")
    half = lambda y: math.sqrt(max(0, 12.5 ** 2 - (y + .5 - 700) ** 2))  # noqa: E731
    g.multi([[(1338 + o - half(y), y), (1338 + o + half(y), y), (1338 + o + half(y), y + 1.1), (1338 + o - half(y), y + 1.1)] for y in (692, 697, 702, 707)], fill=WHITE, name="City sun lines")
    deck = [(1078 + i * 9, base - 3 - 17 * math.sin(math.pi * i / 14)) for i in range(15)]
    g.multi([deck, [(1078, base - 3), (1204, base - 3)]] + [[p, (p[0], base - 3)] for p in deck[1:-1]], close=False, line=SILVER, lw=.6, name="City bridge")
    def up(x, w, h, c, step=4, body="E9EBEE"):
        g.rect(x, base - h, w, h, fill=body, name="City block")
        g.multi([[(x + i, base - h), (x + i + step * .5, base - h), (x + i + step * .5, base), (x + i, base)] for i in [j * step for j in range(int(w / step))]], fill=c, name="City block lines")
    def flat(x, w, h, c, step=4, body="E9EBEE"):
        g.rect(x, base - h, w, h, fill=body, name="City block")
        g.multi([[(x, base - h + i), (x + w, base - h + i), (x + w, base - h + i + step * .5), (x, base - h + i + step * .5)] for i in [j * step for j in range(int(h / step))]], fill=c, name="City block lines")
    flat(1232 + o, 13, 14, "9AA0A8"); up(1247 + o, 10, 22, NAVY); up(1259 + o, 13, 33, STEEL); flat(1274 + o, 12, 26, SILVER)
    up(1288 + o, 9, 48, "74797F"); flat(1299 + o, 13, 60, NAVY); flat(1314 + o, 7, 20, SILVER); up(1322 + o, 15, 78, STEEL); flat(1339 + o, 11, 44, "9AA0A8"); up(1352 + o, 12, 34, SILVER)


def page_rule(g, c, no=1, city=True, sub=True):
    """The rule page: a light title, a thin accent rule that runs off the right edge, a foot line that steps up round the page number."""
    s = g.s
    has = bool(c.get("sub"))
    if city:
        m = g.rect(1010, 640, 390, 138, fill=[(0, "EDF0F4"), (55, "F5F7F9"), (100, "FFFFFF", 0)], ang=0, name="City mist")
        gr = m._element.spPr.find(qn("a:gradFill"))         # the mist is thickest in the corner and has no edge
        gr.remove(gr.find(qn("a:lin")))
        etree.SubElement(etree.SubElement(gr, qn("a:path"), path="rect"), qn("a:fillToRect"), l="100000", t="100000", r="0", b="0")
        skyline(g)
    step = [(0, 777), (1322, 777)] + [(1322 + 46 * t, 777 - 33 * (3 * t * t - 2 * t ** 3)) for t in [i / 14 for i in range(1, 15)]] + [(1400, 744)]
    g.poly(step + [(1400, 787.5), (0, 787.5)], fill=WHITE, name="Foot ground")
    g.poly(step, close=False, line="A3A7AC", lw=1.1, name="Foot rule")
    g.text(1362, 757, 30, 20, str(no), 9.5, GREY, align="c", anchor="m", name="Page number")
    _title(s, c["title"], 39 / K, (28 if has else 46) / K, 1235 / K, 40 / K, 26, "33415A", False, LIGHT)
    if has:
        g.text(39, 78, 1235, 28, c["sub"], 16, SLATE, font=LIGHT, name="Subtitle")
    g.line(40, 116.5, 1400, 116.5, MID, .9, name="Title rule")
    if c.get("source"):
        g.text(46, 757, 960, 16, c["source"], 8, GREY, name="Source line")


def page_glow(g, c, no=1):
    """The glow page: soft blue light in two corners, a field of pale dots, a light title, a foot rule."""
    s = g.s
    glow_look(s)
    _title(s, c["title"], 39 / K, 26 / K, 1235 / K, 42 / K, 26, SLATE, False, LIGHT)
    if c.get("sub"):
        g.text(39, 75, 1235, 28, c["sub"], 16, "6B7785", font=LIGHT, name="Subtitle")
    g.line(38, 115, 1361, 115, MID, 1.0, name="Title rule")
    if c.get("source"):
        g.text(42, 717, 1240, 15, c["source"], 8, GREY, name="Source line")
    g.line(38, 741.5, 1361, 741.5, "8E959E", 1.0, name="Foot rule")
    g.text(38, 755, 600, 18, c.get("report", "Report Name | Month Year"), 9.5, SLATE, anchor="m", name="Report name")
    g.text(1270, 755, 42, 18, str(no), 9.5, MID, align="r", anchor="m", name="Page number")


def page_bold(g, c, no=1):
    """The bold page: a heavy title, a light second line, a grey rule, the page number beside a short lit bar at the foot."""
    s = g.s
    b = c.get("badge")                                    # a letter in a disc before the title
    x = 93 if b else 39
    for i, (t, on) in enumerate(c.get("tabs", [])):       # small section tabs at the top right edge
        x0 = 1400 - 168.5 * (len(c["tabs"]) - i)
        g.rect(x0 + 2, 0, 166.5, 20, fill=MID if on else "D9DCE0", name="Section tab")
        g.text(x0 + 2, 0, 166.5, 20, t, 9.5, WHITE if on else "2B3138", True, "c", "m", name="Section tab words")
    if b:
        g.disc(62, 50, 22.8, fill=NAVY, name="Title badge")
        g.text(40, 28, 44, 44, b, 17, WHITE, True, "c", "m", name="Title badge letter")
    _title(s, c["title"], x / K, 31 / K, (1361 - x) / K, 42 / K, 26, "33383F", True, FONT)
    if c.get("sub"):
        g.text(39, 85, 1320, 32, c["sub"], 17, "4A4F57", font=LIGHT, name="Subtitle")
    g.line(38, 126.5, 1361, 126.5, "8D9197", 1.0, name="Title rule")
    g.text(12, 754, 22, 16, str(no), 8.5, GREY, align="r", anchor="m", name="Page number")
    g.line(39, 751, 39, 771, MID, 1.5, name="Page mark")
    if c.get("source"):
        g.text(52, 743, 1000, 32, c["source"], 8, "5E636A", italic=True, name="Source line")
    g.text(1382, 664, 14, 116, "Private and confidential", 8, SILVER, align="l", anchor="m", italic=True, up=True, name="Side note")


def page_plain(g, c, no=1):
    """The plain page: a light lit title over one dark rule, the page number at the foot left."""
    _title(g.s, c["title"], 39 / K, 58 / K, 1320 / K, 44 / K, 26, MID, False, LIGHT)
    g.line(38, 115, 1361, 115, "1E2227", 1.4, name="Title rule")
    g.text(8, 756, 22, 18, str(no), 9, MID, align="r", anchor="m", name="Page number")
    g.line(36, 758, 36, 772, MID, 1.0, name="Page mark")
    if c.get("source"):
        g.text(52, 757, 1000, 16, c["source"], 8, GREY, name="Source line")


# ---- parts of the rule page -------------------------------------------------------------------------------
def closing_bar(g, words, icon=None, label=None, y=671, h=70, pt=14):
    """The dark bar at the foot: an icon in a ring or two short words, a lit rule, and the line to remember. A slow curve cuts its right end."""
    pts = [(45, y), (1327, y)] + [(1327 - 96 * t, y + h * (3 * t * t - 2 * t ** 3)) for t in [i / 16 for i in range(1, 17)]] + [(45, y + h)]
    g.poly(pts, fill=NAVY, name="Closing bar")
    cy = y + h / 2
    if label:
        g.text(61, y + 4, 80, h - 8, label, 13.5, WHITE, anchor="m", gap=.92, name="Bar label")
    else:
        g.disc(97, cy, 24, line=SKY, lw=1.4, name="Bar ring")
        g.icon(icon, 81, cy - 16, 32, SKY, 1.25)
    g.line(147.5, cy - 24, 147.5, cy + 24, MID, 1.25, name="Bar rule")
    g.text(168, y + 3, 1040, h - 6, words, pt, WHITE, anchor="m", name="Bar words")


def bar_head(g, x, y, w, h, text, pt=13, r=4, fill=NAVY):
    """A slim dark head with small round corners."""
    g.pill(x, y, w, h, r=r, fill=fill, name="Block head")
    g.text(x + 8, y, w - 16, h, text, pt, WHITE, align="c", anchor="m", name="Block head words")


def dashes(g, x0, x1, y, color="56616F", w=.9, vert=False):
    """A fine dashed rule, across or down."""
    (g.line(y, x0, y, x1, color, w, dash="dash", name="Dashed rule") if vert else g.line(x0, y, x1, y, color, w, dash="dash", name="Dashed rule"))


def chevron(g, x, cy, w, h, fill=MID, t=.5, name="Chevron mark"):
    """A flat arrow head with a notch. t: how thick it is, as a share of w."""
    k = w * (1 - t)
    g.poly([(x, cy - h / 2), (x + w - k, cy - h / 2), (x + w, cy), (x + w - k, cy + h / 2), (x, cy + h / 2), (x + k, cy)], fill=fill, name=name)


def flow_arrow(g, x0, x1, cy, h, st=None, marks=3, name="Flow arrow"):
    """A fat arrow that comes out of nothing, with light chevrons in its middle. h: the height of its head."""
    st = st or [(0, "8B95A3", 0), (45, "7A8593", 55), (100, "2C3A4C")]
    b, hd = h * .25, h * .62
    g.poly([(x0, cy - b), (x1 - hd, cy - b), (x1 - hd, cy - h / 2), (x1, cy), (x1 - hd, cy + h / 2), (x1 - hd, cy + b), (x0, cy + b)], fill=st, ang=0, name=name)
    m = h * .30
    for i in range(marks):
        x = (x0 + x1) / 2 - m + i * m * .95
        g.poly([(x, cy - m / 2), (x + m * .45, cy - m / 2), (x + m * .95, cy), (x + m * .45, cy + m / 2), (x, cy + m / 2), (x + m * .5, cy)], fill=WHITE, alpha=(45, 75, 100)[i + 3 - marks], name=name + " mark")


def duo_icon(g, x, y, size, a, b, ink="2B3138", accent=MID, lw=1.7, spot=(.56, .54, .46)):
    """A line icon with a small lit second icon that stands in front of its corner. spot: left, top and size of the small one, as shares."""
    bx, by, bz = spot
    g.icon([(a, 0, 0, .86), ("clear", bx + bz / 2, by + bz / 2, bz * .60)], x, y, size, ink, lw, name=f"Icon {a}")
    g.icon([(b, bx, by, bz)], x, y, size, accent, lw, name=f"Icon {b}")


def ring(g, cx, cy, r, what, color=NAVY, lw=1.4, size=1.22, ilw=1.2, fill=None, name="Icon ring"):
    """A line icon in a plain thin ring."""
    g.disc(cx, cy, r, line=color, lw=lw, fill=fill, name=name)
    z = r * (size * (.92 if isinstance(what, str) and what in COMBO else 1.08 if "+" in what else 1))
    g.icon(what, cx - z / 2, cy - z / 2, z, color, ilw)


HEAD_FADE = [(0, "6FA6E6"), (45, "2F6FB3"), (100, "0B2F5E")]


def glow_head(g, x, y, w, h, name="Table head"):
    """The head of a table on the glow page: light at the top, dark at the foot."""
    return g.rect(x, y, w, h, fill=HEAD_FADE, ang=90, name=name)


def fade_rule(g, x0, x1, y, color=MID, h=1.4, name="Fading rule"):
    """A thin rule that is solid in its middle and melts away at both ends."""
    g.rect(x0, y - h / 2, x1 - x0, h, fill=[(0, color, 0), (30, color), (70, color), (100, color, 0)], ang=0, name=name)


def _cup(star=False):
    """A prize cup on a two step base."""
    side = [(.27, .03), (.27, .20), (.30, .36), (.37, .48), (.46, .56)]
    ear = [(.27, .10), (.05, .10), (.055, .20), (.10, .31), (.19, .39), (.32, .42)]
    m = lambda p: [(1 - x, y) for x, y in p]  # noqa: E731
    out = [[(.20, .03), (.80, .03)], side, m(side), ear, m(ear), [(.46, .56), (.45, .74)], [(.54, .56), (.55, .74)],
           [(.36, .74), (.64, .74), (.67, .85), (.33, .85), (.36, .74)], [(.24, .85), (.76, .85), (.76, .97), (.24, .97), (.24, .85)]]
    if star:
        out.append([(.5 + (.125 if i % 2 == 0 else .055) * math.cos(math.radians(-90 + 36 * i)), .25 + (.125 if i % 2 == 0 else .055) * math.sin(math.radians(-90 + 36 * i))) for i in range(11)])
    return [("runs", out)]


def _field_glass():
    """Field glasses seen from the front: two round lenses, a bridge and two short tubes."""
    def tube(m):
        X = lambda x: 1 - x if m else x  # noqa: E731
        out = [_ell(X(.235), .62, .225, .225), _ell(X(.235), .62, .145, .145)]
        out.append([(X(x), y) for x, y in [(.085, .452), (.27, .285), (.31, .262), (.36, .262), (.405, .30), (.415, .345), (.395, .40), (.375, .44)]])
        return out
    return [("runs", tube(0) + tube(1) + [[(.46, .62), (.54, .62)], [(.408, .375), (.45, .375), (.465, .325), (.535, .325), (.55, .375), (.592, .375)], [(.5, .43), (.5, .455)]])]


COMBO["field-glass"] = _field_glass()
COMBO["case-file"] = [("book-open-text", .0, .02, .88), ("clear", .72, .66, .25), ("search", .50, .44, .52)]
COMBO["hand-hold"] = [("circle-dollar-sign", .30, -.03, .50), ("hand-helping", .0, .16, 1.0)]
COMBO["loan-base"] = COMBO["key-base"] = [("hand-helping", .0, .16, 1.0)]
COMBO["loan-lit"] = [("circle-dollar-sign", .30, -.03, .50)]
COMBO["key-lit"] = [("key-round", .30, -.06, .52)]
# pairs for a summary page: two full objects each. The lit one stands in front and rubs out the lines behind it
for _n, _a, _at, _b, _bt, _r in (("train", "train-front", (-.04, .10, .90), "moon", (.60, -.08, .46), .27), ("tracks", "hand-helping", (.0, .20, .96), "circle-dollar-sign", (.30, .0, .48), 0),
                                 ("chart-ok", "map", (-.05, .14, .90), "circle-check", (.56, -.06, .50), .29), ("cook", "chef-hat", (-.05, .12, .90), "trending-down", (.54, -.04, .50), .25),
                                 ("paper", "file-check", (-.06, .08, .94), "leaf", (.55, -.06, .50), .29), ("staff", "users-round", (-.05, .16, .92), "clock", (.57, -.07, .48), .28), ("look", "file-text", (-.06, .08, .94), "search", (.46, .42, .60), .32)):
    COMBO[_n + "-base"] = [(_a, *_at)] + ([("clear", _bt[0] + _bt[2] / 2, _bt[1] + _bt[2] / 2, _r)] if _r else [])
    COMBO[_n + "-lit"] = [(_b, *_bt)]


def _box(x0, y0, x1, y1, r=.05):
    return arc(x1 - r, y0 + r, r, 270, 360, 5) + arc(x1 - r, y1 - r, r, 0, 90, 5) + arc(x0 + r, y1 - r, r, 90, 180, 5) + arc(x0 + r, y0 + r, r, 180, 270, 5) + [(x1 - r, y0)]


def phone_app(inner, side):
    """A whole phone with a picture on its screen, joined by three links to a small picture beside it."""
    links = []
    for y0, y1, x in ((.40, .54, .90), (.56, .66, .98), (.72, .82, .90)):
        links += [[(.58, y0 + .02), (.68, y0 + .02), (.72, y1), (x - .035, y1)], _ell(x, y1, .035, .035)]
    return [("runs", [_box(.0, .02, .52, 1.0, .07), [(.0, .15), (.52, .15)], [(.0, .85), (.52, .85)], [(.20, .085), (.32, .085)], _ell(.26, .925, .03, .03), [(.10, .70), (.42, .70)], [(.10, .77), (.32, .77)]]),
            (inner, .07, .22, .38), ("runs", links), (side, .62, .0, .38)]


COMBO["phone-pin"] = phone_app("map-pin", "car-front")
COMBO["phone-bag"] = phone_app("shopping-bag", "phone")
COMBO["battery-sun"] = [("runs", [_box(.0, .42, .88, 1.0, .06), [(.88, .60), (.96, .60), (.96, .82), (.88, .82)]] + [_box(.08 + .19 * i, .51, .21 + .19 * i, .91, .02) for i in range(4)] + [_ell(.44, .16, .085, .085)]
                         + [[(.44 + .13 * math.cos(i * math.pi / 4), .16 + .13 * math.sin(i * math.pi / 4)), (.44 + .185 * math.cos(i * math.pi / 4), .16 + .185 * math.sin(i * math.pi / 4))] for i in range(8)])]
COMBO["fridge-cold"] = [("runs", [_box(.02, .0, .58, .95, .05), [(.02, .34), (.58, .34)], [(.12, .13), (.12, .25)], [(.12, .43), (.12, .62)], [(.12, .95), (.12, 1.0)], [(.48, .95), (.48, 1.0)], [(.24, .52), (.48, .52)], [(.24, .66), (.48, .66)], [(.24, .80), (.48, .80)]]),
                        ("snowflake", .67, .0, .34), ("thermometer", .62, .46, .50)]
COMBO["hob"] = [("runs", [_box(.0, .0, 1.0, 1.0, .10), [(.0, .80), (1.0, .80)]] + [_ell(x, y, r, r) for x, y in ((.27, .24), (.73, .24), (.27, .59), (.73, .59)) for r in (.135, .065)] + [_ell(x, .90, .035, .035) for x in (.23, .41, .59, .77)])]
COMBO["fryer"] = [("runs", [_box(.0, .34, .82, 1.0, .08), [(.0, .80), (.82, .80)], _ell(.20, .90, .035, .035), [(.36, .90), (.64, .90)], [(.12, .44), (.70, .44), (.64, .72), (.18, .72), (.12, .44)], [(.29, .44), (.32, .72)], [(.41, .44), (.41, .72)], [(.53, .44), (.50, .72)], [(.15, .58), (.67, .58)],
                            [(.70, .44), (.84, .24), (1.0, .24)]] + [[(x + .03 * math.sin(t * 1.6), .28 - .04 * t) for t in [i / 2 for i in range(13)]] for x in (.22, .41, .60)])]
COMBO["glass-base"] = [("hourglass", .14, .24, .76), ("runs", [[(.10, .60), (.03, .66), (.05, .82), (.16, .90)], [(.94, .60), (1.01, .66), (.99, .82), (.88, .90)], [(.12, .72), (.18, .80)], [(.92, .72), (.86, .80)]])]
_star = lambda x, y, r: [(x + (r if i % 2 == 0 else r * .36) * math.sin(i * math.pi / 4), y - (r if i % 2 == 0 else r * .36) * math.cos(i * math.pi / 4)) for i in range(9)]
COMBO["glass-stars"] = [("runs", [_star(.18, .20, .10), _star(.52, .08, .10), _star(.86, .20, .10)])]
_can = lambda x, a, b, t, u: [[(x - .06, a), (x + .06, a), (x + .06, b), (x - .06, b), (x - .06, a)], [(x, t), (x, a)], [(x, b), (x, u)]]
COMBO["candle-base"] = [("runs", [[(.05, .06), (.05, .95), (1.0, .95)]] + _can(.24, .42, .70, .28, .82) + _can(.86, .40, .72, .26, .84))]
COMBO["candle-lit"] = [("runs", _can(.45, .24, .62, .10, .74) + _can(.66, .14, .50, .02, .64))]
_dol = lambda x, y, r: [("circle-dollar-sign", x - r, y - r, 2 * r)]
COMBO["money-base"] = [("runs", [_box(.0, .04, .40, .66, .03), _box(.07, .11, .33, .59, .02), _box(.0, .74, .40, .84, .02), _box(.0, .89, .40, .99, .02)]), ("settings", .44, .42, .58), ("sprout", .52, .0, .40)]
COMBO["money-lit"] = _dol(.20, .35, .115) + [("runs", [_ell(.73, .71, .045, .045), _star(.97, .10, .06), _star(.47, .06, .05)])]
COMBO["count-base"] = [("calculator", -.06, .22, .78), ("circle-dollar-sign", .14, -.04, .36)]
COMBO["count-lit"] = [("runs", [_box(.66 + .125 * i, .84 - .11 * i, .745 + .125 * i, 1.0, .015) for i in range(3)] + [[(.62, .66), (.74, .56), (.82, .59), (1.0, .38)], [(.90, .37), (1.0, .38), (1.0, .48)]])]
COMBO["burst-base"] = [("badge", .19, .19, .62), ("runs", [[(.5 + r0 * math.cos(i * math.pi / 12), .5 + r0 * math.sin(i * math.pi / 12)), (.5 + r1 * math.cos(i * math.pi / 12), .5 + r1 * math.sin(i * math.pi / 12))] for i in range(24) for r0, r1 in [(.36, .43 if i % 2 else .50)]])]
COMBO["burst-lit"] = [("runs", [[(.5, .355), (.5, .5), (.60, .56)], _ell(.5, .5, .018, .018)])]
COMBO["carriage-base"] = [("runs", [_box(.0, .40, 1.02, .82, .09), [(.0, .69), (1.02, .69)], _ell(.24, .90, .075, .075), _ell(.78, .90, .075, .075), [(.35, .90), (.67, .90)], _box(.44, .48, .58, .82, .02)]
                                   + [_box(.09 + .57 * i, .48, .34 + .57 * i, .60, .02) for i in range(2)]), ("clear", .78, .20, .27)]
COMBO["carriage-lit"] = [("wrench", .54, -.05, .48)]
COMBO["cup"] = _cup()
COMBO["cup-star"] = _cup(True)


def soft_head(g, x, x1, y, y1, text, rule=NAVY, pt=13.5, lw=2.2, color="33383F"):
    """A dark block head in a box whose thin sides melt away upward, over a firm rule. y1: the rule."""
    for a in (x, x1):
        g.rect(a - .5, y, 1, y1 - y, fill=[(0, "9AA6B4", 0), (100, "9AA6B4")], ang=90, name="Head side line")
    g.text(x + 4, y, x1 - x - 8, y1 - y - 2, text, pt, color, True, "c", "m", name="Block head")
    g.line(x, y1, x1, y1, rule, lw, name="Head rule")


def wedge(g, x0, x1, y0, y1, ym=None, dark="8D959F"):
    """A tall pointer that comes out of the page: clear at its left, dark at its tip."""
    g.poly([(x0, y0), (x1, ym or (y0 + y1) / 2), (x0, y1)], fill=[(0, "DDE1E6", 0), (100, dark)], ang=0, name="Page pointer")


def drop(g, cx, y, w=125, h=22, color="2F6FB3", dark="10305E", name="Drop pointer"):
    """A flat wide pointer that comes out of the page and points down."""
    g.poly([(cx - w / 2, y), (cx + w / 2, y), (cx + w * .06, y + h * .92), (cx, y + h), (cx - w * .06, y + h * .92)], fill=[(0, color, 0), (55, color, 55), (100, dark)], ang=90, name=name)


def lit_head(g, x, x1, y, text, pt=13.5, color=MID, rule="1E2A3A"):
    """A lit block head over a thin dark rule. y: the rule."""
    g.text(x, y - 27, x1 - x, 24, text, pt, color, anchor="m", name="Block head")
    if rule:
        g.line(x, y, x1, y, rule, .9, name="Block rule")


def plates(g, x, y, w, h, firms, pt=11, ms=20, ground="FFFFFF", per=2):
    """One to six firm plates that share a cell, in rows of up to `per`."""
    n = len(firms)
    if n > per and n <= 3 and h < 40 and per == 2:
        per = 3 if n == 3 and w > 180 else 2
    rows = [firms[i:i + per] for i in range(0, n, per)]
    hh = h / len(rows)
    for i, R in enumerate(rows):
        ww = [g.plate_w(t, k, pt, ms) for t, k in R]
        if len(R) == 1:
            g.logo(x, y + i * hh, w, hh, *R[0], pt=pt, ms=ms, caps=False, ground=ground)
            continue
        gap = min(16, (w - sum(ww)) / (len(R) - 1)) if sum(ww) < w else 2
        xx = x + (w - sum(ww) - gap * (len(R) - 1)) / 2
        for (t, k), q in zip(R, ww):
            g.logo(xx, y + i * hh, q + 1, hh, t, k, pt=pt, ms=ms, align="l", caps=False, ground=ground)
            xx += q + gap


# ---- small people, for pictures where a figure stands for a number ------------------------------------------
SKIN, HAIR = ("EDBE9C", "C98F68", "F3CBAE", "A9714B"), ("2B3138", "4A3328", "1E2227", "6B4A33")
TOPS = ("2F6FB3", "D65A44", "159083", "E8A02C", "6B5BB8", "8DB4DF")
POSE = {  # legs, arms: runs of points on a figure 60 high, feet at 0, nose side to the right
    "stand": ([[(-3, -23), (-3.2, -1.5)], [(3, -23), (3.4, -1.5)]], [[(-6.4, -39), (-8.6, -31), (-6.4, -24)], [(6.4, -39), (8.6, -31), (6.4, -24)]]),
    "walk": ([[(-1, -23), (-6, -12), (-9, -2)], [(1, -23), (5, -12), (7, -1.5)]], [[(-6, -39), (-9.5, -32), (-6, -25)], [(6, -39), (10, -32), (14, -28)]]),
    "reach": ([[(-3, -23), (-3.2, -1.5)], [(3, -23), (3.4, -1.5)]], [[(-6.4, -39), (-8.6, -31), (-6.4, -24)], [(6.4, -39), (11, -34), (17, -36)]]),
    "sit": ([[(-2, -18), (8, -17), (8.6, -2)], [(1, -18), (12, -16), (12.8, -1)]], [[(-6, -34), (-6, -26), (2, -22)], [(6, -34), (9, -27), (15, -25)]]),
    "climb": ([[(-3, -23), (-10, -16), (-8, -5)], [(3, -23), (9, -14), (5, -2)]], [[(-6, -39), (-11, -46), (-8, -57)], [(6, -39), (13, -42), (15, -51)]]),
    "cheer": ([[(-3, -23), (-3.2, -1.5)], [(3, -23), (3.4, -1.5)]], [[(-6.4, -39), (-12, -46), (-13, -55)], [(6.4, -39), (12, -46), (13, -55)]]),
    "yoga": ([[(-1, -8), (-13, -6), (-3, -2)], [(1, -8), (13, -6), (3, -2)]], [[(-6, -23), (-11, -15), (-13, -8)], [(6, -23), (11, -15), (13, -8)]]),
}


def limbs(g, runs, w, color, name="Figure"):
    sh = g.multi(runs, close=False, line=color, lw=w * 72 / K, name=name)
    sh._element.spPr.find(qn("a:ln")).set("cap", "rnd")
    return sh


def figure(g, x, y, h, k=0, pose="stand", side=1, long=None, top=None, legs=None):
    """A small person of height h whose feet stand at (x, y). k picks the clothes, skin and hair, so a row of them looks mixed."""
    z = h / 58
    lg, ar = POSE[pose]
    P = lambda r: [(x + a * z * side, y + b * z) for a, b in r]  # noqa: E731
    d = {"sit": 5, "yoga": 16}.get(pose, 0)                 # how much lower the body sits
    top, legs = top or TOPS[k % len(TOPS)], legs or ("24405F", "2B3A4D", "3E648C")[(k // 2) % 3]
    skin, hair = SKIN[(k * 3 + k // 4) % 4], HAIR[(k * 2 + 1) % 4]
    long = k % 3 == 1 if long is None else long
    limbs(g, [P(r) for r in lg], 5.2 * z, legs, "Figure legs")
    if long:
        g.pill(x - 6 * z, y - (56 - d) * z, 12 * z, 16 * z, r=5.6 * z, fill=hair, name="Figure hair")
    g.poly(P([(-5.6, -19 + d), (-7, -36 + d), (-4.6, -41 + d), (0, -42.4 + d), (4.6, -41 + d), (7, -36 + d), (5.8, -19 + d)]), fill=top, name="Figure body")
    limbs(g, [P(r) for r in ar], 3.7 * z, shade(top, .14), "Figure arms")
    cy = y - (49 - d) * z
    g.disc(x, cy, 5.4 * z, fill=skin, name="Figure head")
    g.poly(arc(x, cy, 6 * z, 186, 354, 12) + [(x + 4.2 * z * side, cy - 2.6 * z), (x - 3 * z * side, cy - 1.6 * z)][::side], fill=hair, name="Figure hair")


def coins(g, x, foot, n, w=26, t=6.2, most=9, gap=5, name="Coin"):
    """n coins in stacks of up to `most`, centred on x. Returns the top of the highest stack."""
    st = max(1, math.ceil(n / most))
    top = foot
    for j in range(st):
        cx = x + (j - (st - 1) / 2) * (w + gap)
        m = min(most, n - j * most)
        for i in range(m):
            y = foot - i * t
            g.poly([(cx - w / 2, y - t), (cx - w / 2, y)] + [(cx + w / 2 * math.cos(math.radians(a)), y + w * .15 * math.sin(math.radians(a))) for a in range(180, -1, -15)] + [(cx + w / 2, y - t)],
                   fill=[(0, "B9790F"), (35, "F5CB80"), (70, "E8A02C"), (100, "A96C0A")], ang=0, line="FFF4DD", lw=.4, name=name)
        g.oval(cx - w / 2, foot - m * t - w * .15, w, w * .30, fill=[(0, "FBE3B8"), (100, "EDB04A")], ang=30, line="B9790F", lw=.5, name=name + " top")
        top = min(top, foot - m * t - w * .15)
    return top


def dark_bar(g, x0, x1, y, h, words, icon=None, pt=13.5, cut=78):
    """A dark closing band between x0 and x1 with an icon in a ring; its right end falls away in a slow curve."""
    pts = [(x0, y), (x1, y)] + [(x1 - cut * t, y + h * (3 * t * t - 2 * t ** 3)) for t in [i / 14 for i in range(1, 15)]] + [(x0, y + h)]
    g.poly(pts, fill=[(0, NAVY), (100, "1B4A7E")], ang=0, name="Closing bar")
    cy = y + h / 2
    g.disc(x0 + 29, cy, 16, line=SKY, lw=1.2, name="Bar ring")
    g.icon(icon or "arrow-right", x0 + 18, cy - 11, 22, SKY, 1.2)
    g.line(x0 + 60, cy - 15, x0 + 60, cy + 15, MID, 1.0, name="Bar rule")
    g.text(x0 + 76, y, x1 - x0 - 76 - cut * .9, h, words, pt, WHITE, anchor="m", name="Bar words")
