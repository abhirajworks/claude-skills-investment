"""Helpers shared by builder A's batch 7 forms: a clean page over the faint master art, gradient fills, smooth arc shapes,
curved freeforms. All native PowerPoint. Used with qkit.py."""
import math
from qkit import WHITE, box, named, qn


def clean_page(s):
    """White patches at the very back of the slide hide the faint master art, so no art shows behind the content.
    The title, tracker, logo and the master rule stay in view."""
    tree = s.shapes._spTree
    made = [named(box(s, x, y, w, h, fill=WHITE), f"Page field {i + 1}") for i, (x, y, w, h) in
            enumerate(((0, 0, 4.72, 0.962), (0, 0.978, 4.72, 2.30), (8.25, 3.45, 5.09, 4.05)))]
    for i, sh in enumerate(made):
        tree.remove(sh._element)
        tree.insert(2 + i, sh._element)


def grad(sh, stops, angle=0):
    """Replace a shape's fill by a linear gradient. stops: [(pos 0-100, hex)]; angle in degrees, 0 runs left to right."""
    sp = sh._element.spPr
    for t in ("a:solidFill", "a:noFill", "a:gradFill"):
        for e in sp.findall(qn(t)):
            sp.remove(e)
    g = sp.makeelement(qn("a:gradFill"), {"rotWithShape": "1"})
    lst = g.makeelement(qn("a:gsLst"), {})
    for pos, col in stops:
        gs = lst.makeelement(qn("a:gs"), {"pos": str(int(pos * 1000))})
        gs.append(gs.makeelement(qn("a:srgbClr"), {"val": col}))
        lst.append(gs)
    g.append(lst)
    g.append(g.makeelement(qn("a:lin"), {"ang": str(int(angle * 60000)), "scaled": "0"}))
    geom = sp.find(qn("a:custGeom"))
    if geom is None:
        geom = sp.find(qn("a:prstGeom"))
    geom.addnext(g)
    return sh


def ring_seg(cx, cy, r0, r1, a0, a1, n=28):
    """Outline of a block arc from angle a0 to a1 (degrees, clockwise on the page), between radii r0 and r1."""
    def p(r, a):
        return (cx + r * math.cos(math.radians(a)), cy + r * math.sin(math.radians(a)))
    return [p(r1, a0 + (a1 - a0) * i / n) for i in range(n + 1)] + [p(r0, a1 - (a1 - a0) * i / n) for i in range(n + 1)]


def bez(p0, p1, p2, p3, n=24):
    """Points on a cubic curve."""
    out = []
    for i in range(n + 1):
        t = i / n
        u = 1 - t
        out.append((u**3 * p0[0] + 3 * u * u * t * p1[0] + 3 * u * t * t * p2[0] + t**3 * p3[0],
                    u**3 * p0[1] + 3 * u * u * t * p1[1] + 3 * u * t * t * p2[1] + t**3 * p3[1]))
    return out


def rich(tb, i, text, italic=True):
    """Rewrite paragraph i of a text box from text with *bold words* in stars, in italics if asked. Keeps size and colour."""
    p = tb.text_frame.paragraphs[i]
    r0 = p.runs[0]
    size, color, name = r0.font.size, r0.font.color.rgb, r0.font.name
    for r in list(p.runs)[1:]:
        p._p.remove(r._r)
    parts = text.split("*")
    r0.text = parts[0]
    r0.font.italic = italic
    r0.font.bold = False
    for k, part in enumerate(parts[1:], 1):
        if not part:
            continue
        r = p.add_run()
        r.text = part
        r.font.name, r.font.size, r.font.bold, r.font.italic = name, size, k % 2 == 1, italic
        r.font.color.rgb = color
