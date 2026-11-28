"""Draw a Lucide icon as editable PowerPoint line shapes, grouped. No pictures.

    from icons import icon, find_icons
    icon(slide, "factory", x, y, size, color="005A84", weight=1.5)   # x, y, size in inches, weight in points
    find_icons("truck")                                             # list icon names that hold a word

Icons live in library/icons/lucide (ISC licence, see library/icons/LICENSE_lucide.txt).
"""
import glob
import math
import os
import re
import xml.etree.ElementTree as ET

from pptx.dml.color import RGBColor
from pptx.oxml.ns import qn
from pptx.util import Emu, Inches, Pt

DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "library", "icons", "lucide")
N = 14  # points per curve
K = 0.5522847498


PACK = os.path.join(os.path.dirname(DIR), "icons.json")     # all icons in one file, for a small shared copy of the skill
_PACK = None


def _pack():
    global _PACK
    if _PACK is None:
        import json
        _PACK = json.load(open(PACK, encoding="utf-8")) if os.path.isfile(PACK) else {}
    return _PACK


def find_icons(word):
    if not os.path.isdir(DIR):
        return sorted(k for k in _pack() if word in k)
    return sorted(os.path.basename(f)[:-4] for f in glob.glob(os.path.join(DIR, f"*{word}*.svg")))


def _cubic(p0, p1, p2, p3):
    out = []
    for i in range(1, N + 1):
        t = i / N
        a, b, c, d = (1 - t) ** 3, 3 * (1 - t) ** 2 * t, 3 * (1 - t) * t * t, t ** 3
        out.append((a * p0[0] + b * p1[0] + c * p2[0] + d * p3[0], a * p0[1] + b * p1[1] + c * p2[1] + d * p3[1]))
    return out


def _arc(p0, rx, ry, phi, large, sweep, p1):
    if rx == 0 or ry == 0 or p0 == p1:
        return [p1]
    rx, ry = abs(rx), abs(ry)
    ph = math.radians(phi)
    c, s = math.cos(ph), math.sin(ph)
    dx, dy = (p0[0] - p1[0]) / 2, (p0[1] - p1[1]) / 2
    x1, y1 = c * dx + s * dy, -s * dx + c * dy
    lam = x1 * x1 / (rx * rx) + y1 * y1 / (ry * ry)
    if lam > 1:
        rx, ry = rx * math.sqrt(lam), ry * math.sqrt(lam)
    num = rx * rx * ry * ry - rx * rx * y1 * y1 - ry * ry * x1 * x1
    den = rx * rx * y1 * y1 + ry * ry * x1 * x1
    co = math.sqrt(max(0, num / den)) if den else 0
    if large == sweep:
        co = -co
    cx1, cy1 = co * rx * y1 / ry, -co * ry * x1 / rx
    cx = c * cx1 - s * cy1 + (p0[0] + p1[0]) / 2
    cy = s * cx1 + c * cy1 + (p0[1] + p1[1]) / 2
    a0 = math.atan2((y1 - cy1) / ry, (x1 - cx1) / rx)
    a1 = math.atan2((-y1 - cy1) / ry, (-x1 - cx1) / rx)
    d = a1 - a0
    if sweep and d < 0:
        d += 2 * math.pi
    if not sweep and d > 0:
        d -= 2 * math.pi
    n = max(4, int(abs(d) / (math.pi / 12)))
    out = []
    for i in range(1, n + 1):
        a = a0 + d * i / n
        x, y = rx * math.cos(a), ry * math.sin(a)
        out.append((c * x - s * y + cx, s * x + c * y + cy))
    return out


def _nums(cmd, txt):
    if cmd in "aA":
        # flags may run together, as in a1 1 0 01.5.5
        out, i = [], 0
        pat = re.compile(r"\s*,?\s*([-+]?(?:\d*\.\d+|\d+\.?)(?:[eE][-+]?\d+)?)")
        flag = re.compile(r"\s*,?\s*([01])")
        while i < len(txt):
            if not txt[i:].strip(" ,\n\t"):
                break
            for k in range(7):
                m = (flag if k in (3, 4) else pat).match(txt, i)
                out.append(float(m.group(1)))
                i = m.end()
        return out
    return [float(v) for v in re.findall(r"[-+]?(?:\d*\.\d+|\d+\.?)(?:[eE][-+]?\d+)?", txt)]


def _path(d):
    subs, cur, pos, start, last_c, last_q, prev = [], [], (0, 0), (0, 0), None, None, ""
    for cmd, txt in re.findall(r"([MmLlHhVvCcSsQqTtAaZz])([^MmLlHhVvCcSsQqTtAaZz]*)", d):
        v = _nums(cmd, txt)
        rel = cmd.islower()
        C = cmd.upper()
        if C == "Z":
            if cur:
                cur.append(start)
                subs.append(cur)
            cur, pos = [start], start
            prev = "Z"
            continue
        step = {"M": 2, "L": 2, "H": 1, "V": 1, "C": 6, "S": 4, "Q": 4, "T": 2, "A": 7}[C]
        for i in range(0, len(v), step):
            a = v[i:i + step]
            ox, oy = pos if rel else (0, 0)
            if C == "M":
                if len(cur) > 1:
                    subs.append(cur)
                pos = (a[0] + ox, a[1] + oy)
                start, cur = pos, [pos]
                C = "L"
            elif C == "L":
                pos = (a[0] + ox, a[1] + oy)
                cur.append(pos)
            elif C == "H":
                pos = (a[0] + ox, pos[1])
                cur.append(pos)
            elif C == "V":
                pos = (pos[0], a[0] + oy)
                cur.append(pos)
            elif C == "C":
                p1, p2, p3 = (a[0] + ox, a[1] + oy), (a[2] + ox, a[3] + oy), (a[4] + ox, a[5] + oy)
                cur += _cubic(pos, p1, p2, p3)
                last_c, pos = p2, p3
            elif C == "S":
                p1 = (2 * pos[0] - last_c[0], 2 * pos[1] - last_c[1]) if prev in "CS" and last_c else pos
                p2, p3 = (a[0] + ox, a[1] + oy), (a[2] + ox, a[3] + oy)
                cur += _cubic(pos, p1, p2, p3)
                last_c, pos = p2, p3
            elif C in "QT":
                if C == "Q":
                    q, p3 = (a[0] + ox, a[1] + oy), (a[2] + ox, a[3] + oy)
                else:
                    q = (2 * pos[0] - last_q[0], 2 * pos[1] - last_q[1]) if prev in "QT" and last_q else pos
                    p3 = (a[0] + ox, a[1] + oy)
                p1 = (pos[0] + 2 / 3 * (q[0] - pos[0]), pos[1] + 2 / 3 * (q[1] - pos[1]))
                p2 = (p3[0] + 2 / 3 * (q[0] - p3[0]), p3[1] + 2 / 3 * (q[1] - p3[1]))
                cur += _cubic(pos, p1, p2, p3)
                last_q, pos = q, p3
            elif C == "A":
                p3 = (a[5] + ox, a[6] + oy)
                cur += _arc(pos, a[0], a[1], a[2], int(a[3]), int(a[4]), p3)
                pos = p3
            prev = C
    if len(cur) > 1:
        subs.append(cur)
    return subs


def _ellipse(cx, cy, rx, ry):
    n = 32
    return [(cx + rx * math.cos(2 * math.pi * i / n), cy + ry * math.sin(2 * math.pi * i / n)) for i in range(n + 1)]


def _rect(x, y, w, h, r):
    if not r:
        return [(x, y), (x + w, y), (x + w, y + h), (x, y + h), (x, y)]
    d = f"M{x + r} {y}H{x + w - r}A{r} {r} 0 0 1 {x + w} {y + r}V{y + h - r}A{r} {r} 0 0 1 {x + w - r} {y + h}H{x + r}A{r} {r} 0 0 1 {x} {y + h - r}V{y + r}A{r} {r} 0 0 1 {x + r} {y}Z"
    return _path(d)[0]


def outlines(name):
    """All line runs of one icon, in the 24 by 24 icon grid."""
    if os.path.isdir(DIR):
        root = ET.parse(os.path.join(DIR, name + ".svg")).getroot()
    else:
        root = ET.fromstring(_pack()[name])
    out = []
    for e in root.iter():
        t = e.tag.split("}")[-1]
        g = lambda k, dflt=0.0: float(e.get(k, dflt))  # noqa: E731
        if t == "path":
            out += _path(e.get("d"))
        elif t == "circle":
            out.append(_ellipse(g("cx"), g("cy"), g("r"), g("r")))
        elif t == "ellipse":
            out.append(_ellipse(g("cx"), g("cy"), g("rx"), g("ry")))
        elif t == "rect":
            out.append(_rect(g("x"), g("y"), g("width"), g("height"), g("rx", g("ry"))))
        elif t == "line":
            out.append([(g("x1"), g("y1")), (g("x2"), g("y2"))])
        elif t in ("polyline", "polygon"):
            v = [float(n) for n in re.findall(r"[-+.\d]+", e.get("points"))]
            pts = list(zip(v[0::2], v[1::2]))
            out.append(pts + pts[:1] if t == "polygon" else pts)
    return out


def icon(slide, name, x, y, size, color="005A84", weight=1.5):
    """Draw the icon in a square of `size` inches with its top left at x, y. Returns the group shape."""
    grp = slide.shapes.add_group_shape()
    grp.name = f"Icon {name}"
    u = Inches(size) / 24
    ox, oy = Inches(x), Inches(y)
    for run in outlines(name):
        pts = [(int(ox + a * u), int(oy + b * u)) for a, b in run]
        pts = [p for i, p in enumerate(pts) if i == 0 or p != pts[i - 1]]
        if len(pts) < 2:
            a = pts[0]
            pts = [a, (a[0] + 1, a[1])]
        closed = len(pts) > 2 and pts[0] == pts[-1]
        fb = grp.shapes.build_freeform(pts[0][0], pts[0][1], scale=1.0)
        fb.add_line_segments(pts[1:-1] if closed else pts[1:], close=closed)
        sh = fb.convert_to_shape()
        sh.fill.background()
        sh.line.color.rgb = RGBColor.from_string(color)
        sh.line.width = Pt(weight)
        ln = sh._element.spPr.find(qn("a:ln"))
        ln.set("cap", "rnd")
        for tag in ("a:round",):
            ln.append(ln.makeelement(qn(tag), {}))
        sh._element.spPr.append(sh._element.spPr.makeelement(qn("a:effectLst"), {}))
        st = sh._element.find(qn("p:style"))
        if st is not None:
            sh._element.remove(st)
    grp.shapes._recalculate_extents()
    return grp
